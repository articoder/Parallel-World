"""Exploratory paired summaries using the frozen v3 position formula."""

import json
import numpy as np
import pandas as pd

from common import HERE, ROOT, inputs, read_jsonl, write_json
from readbench.scoring.compare import feature_values, interval


def make_frame(records):
    items, keys = inputs()
    rows = []
    for record in records:
        item_id = record['item_id']
        item, key = items[item_id], keys[item_id]
        answer = record.get('answer') or {}
        picks = [p['cell'] for p in answer.get('cells', [])]
        rows.append({**record, **item, 'reader_id': record['condition_id'],
                     'feature': key['feature'], 'expectation': key['expectation'],
                     'key': key['key_strict'], 'picks': picks,
                     'eligible': bool(record['valid'] and not record.get('tool_used') and not record.get('error')),
                     'hit': int(bool(set(picks) & set(key['key_strict']))),
                     'n_selected': len(picks), 'n_outside': len(set(picks) - set(key['key_strict']))})
    return pd.DataFrame(rows)


def with_reference_keys(frame):
    """Keep the position reference fixed even when describing a small subgroup."""
    items, keys = inputs()
    reference = [{'reader_id': '__key_reference__', 'item_id': i, 'kind': 'feature',
                  'eligible': True, 'feature': k['feature'], 'key': k['key_strict'],
                  'picks': [], 'repeat': 1}
                 for i, k in keys.items() if items[i]['kind'] == 'feature']
    return pd.concat([frame, pd.DataFrame(reference)], ignore_index=True)


def values(frame, condition):
    return feature_values(with_reference_keys(frame), condition)['beyond']


def behaviour(rows):
    background = rows[rows['kind'].eq('background')]
    features = rows[rows['kind'].eq('feature')]
    visible = features[features['expectation'].eq('visible')]
    return {'background_selection': float(background['n_selected'].gt(0).mean()) if len(background) else None,
            'feature_hit': float(features.groupby('item_id')['hit'].mean().mean()) if len(features) else None,
            'visible_hit': float(visible.groupby('item_id')['hit'].mean().mean()) if len(visible) else None,
            'abstention': float(rows['n_selected'].eq(0).mean()) if len(rows) else None,
            'mean_selected': float(rows['n_selected'].mean()) if len(rows) else None,
            'mean_outside': float(features['n_outside'].mean()) if len(features) else None}


def summarise(frame, condition, repeats):
    rows = frame[frame['reader_id'].eq(condition)]
    valid = rows[rows['eligible']]
    items, _ = inputs()
    expected = {(i, r) for i, item in items.items() if item['kind'] != 'dev' for r in range(1, repeats+1)}
    actual = list(zip(valid['item_id'], valid['repeat']))
    complete = set(actual) == expected and len(actual) == len(expected)
    v = values(frame, condition)
    out = {'valid': len(valid), 'expected': len(expected), 'complete': complete,
           'beyond_position_zero': float(v.mean()) if len(v) else None,
           'feature_values': {str(int(k)): float(x) for k, x in v.items()},
           'ci95_descriptive': interval(v), **behaviour(valid)}
    out['visibility'] = {str(name): {'n_items': group['item_id'].nunique(), **behaviour(group)}
                         for name, group in valid[valid['kind'].eq('feature')].groupby('expectation')}
    out['layers'] = {str(name): {'n_items': group['item_id'].nunique(), **behaviour(group)}
                     for name, group in valid.groupby('layer_id')}
    out['background_windows'] = {str(name): float(group['n_selected'].gt(0).mean())
                                  for name, group in valid[valid['kind'].eq('background')].groupby('window_id')}
    return out


def paired(frame, baseline, candidate):
    delta = values(frame, candidate) - values(frame, baseline)
    left = behaviour(frame[frame['reader_id'].eq(baseline) & frame['eligible']])
    right = behaviour(frame[frame['reader_id'].eq(candidate) & frame['eligible']])
    return {'localisation_delta': float(delta.mean()) if len(delta) else None, 'ci95_descriptive': interval(delta),
            'feature_deltas': {str(int(k)): float(v) for k, v in delta.items()},
            'background_reduction': (left['background_selection'] - right['background_selection']
                                     if left['background_selection'] is not None and right['background_selection'] is not None else None),
            'visible_hit_change': (right['visible_hit'] - left['visible_hit']
                                   if right['visible_hit'] is not None and left['visible_hit'] is not None else None)}


def example_subsets(frame, requests):
    out = {}
    for candidate, baseline, role in [('positive', 'modern', 'positive_source'),
                                       ('contrast', 'positive', 'modern_source')]:
        ids = {r['item_id'] for r in requests[candidate] if r[role]}
        rows = frame[frame['item_id'].isin(ids) & frame['reader_id'].isin([baseline, candidate])]
        expected = len(ids) * 2
        complete = len(rows) == expected and rows['eligible'].all()
        out[candidate] = {'baseline': baseline, 'n_items': len(ids), 'item_ids': sorted(ids),
                           'n_features': int(rows['feature'].nunique()), 'complete': bool(complete),
                           'comparison': paired(rows, baseline, candidate) if complete and ids else None}
    return out


def screen(frame, baseline, conditions, costs):
    summaries = {c: summarise(frame, c, 1) for c in conditions}
    comparisons, eligible = {}, []
    if summaries[baseline]['complete']:
        for c in conditions:
            if c == baseline or not summaries[c]['complete']:
                continue
            comparison = paired(frame, baseline, c)
            comparisons[c] = comparison
            if (comparison['localisation_delta'] > 0 and comparison['background_reduction'] >= -1e-12
                    and comparison['visible_hit_change'] >= -1e-12):
                eligible.append(c)
    winner = None
    if eligible:
        best = max(comparisons[c]['localisation_delta'] for c in eligible)
        tied = [c for c in eligible if best - comparisons[c]['localisation_delta'] <= .005 + 1e-12]
        winner = min(tied, key=lambda c: (summaries[c]['background_selection'], costs[c]['images'],
                                         costs[c]['prompt_chars'], conditions.index(c)))
    return {'baseline': baseline, 'summaries': summaries, 'comparisons': comparisons, 'winner': winner}


def promotion(frame, baseline='baseline', candidate='candidate'):
    summaries = {c: summarise(frame, c, 3) for c in [baseline, candidate]}
    if not all(r['complete'] for r in summaries.values()):
        return {'passed': False, 'summaries': summaries, 'failed': ['incomplete coverage']}
    comparison = paired(frame, baseline, candidate)
    repeats = {str(r): paired(frame[frame['repeat'].eq(r)], baseline, candidate) for r in range(1, 4)}
    deltas = pd.Series(comparison['feature_deltas'])
    # Match the existing post hoc convention: omit one feature's contribution,
    # keeping the original position reference fixed.
    leave_one = {f: float(deltas.drop(f).mean()) for f in deltas.index}
    windows = {w: summaries[baseline]['background_windows'][w] - summaries[candidate]['background_windows'][w]
               for w in summaries[baseline]['background_windows']}
    checks = {'localisation_at_least_0.010': comparison['localisation_delta'] >= .010 - 1e-12,
              'background_reduction_at_least_1_of_24': comparison['background_reduction'] >= 1/24 - 1e-12,
              'two_background_windows_improve': sum(v > 1e-12 for v in windows.values()) >= 2,
              'visible_hit_does_not_fall': comparison['visible_hit_change'] >= -1e-12,
              'two_repeats_improve': sum(r['localisation_delta'] > 0 for r in repeats.values()) >= 2,
              'eight_omission_checks_improve': sum(v > 0 for v in leave_one.values()) >= 8}
    return {'passed': all(checks.values()), 'checks': checks, 'failed': [c for c, ok in checks.items() if not ok],
            'summaries': summaries, 'comparison': comparison, 'repeats': repeats,
            'leave_one_feature_out_deltas': leave_one, 'background_window_reductions': windows}


def verify_historical_formula():
    from readbench.scoring.report import load_scored_runs
    frame, _ = load_scored_runs('v3')
    saved = json.loads((ROOT / 'results/v3/scorecard.json').read_text())
    checks = {}
    for reader, result in saved['readers'].items():
        if 'beyond_zero' not in result:
            continue
        actual = float(feature_values(frame, reader)['beyond'].mean())
        expected = result['beyond_zero']['value']
        assert abs(actual - expected) < 1e-12, reader
        checks[reader] = {'saved': expected, 'recomputed': actual, 'equal': True}
    write_json(HERE / 'historical_formula_check.json', checks)
    return checks


if __name__ == '__main__':
    print('Verified historical readers:', len(verify_historical_formula()))
