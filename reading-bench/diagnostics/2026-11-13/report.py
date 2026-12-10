"""Generate the single exploratory diagnostic report from retained evidence."""

import json
from collections import Counter

from common import HERE, read_jsonl, write_json
from scoring import make_frame, paired
from runner import expand

NAMES = {'original': 'Original prompt or image', 'observe': 'Visible observation',
         'modern': 'Modern explanation check', 'positive': 'Eligible positive example',
         'contrast': 'Positive and modern examples', 'metadata': 'Conservative layer metadata',
         'quadrants': 'Full target and four quadrants', 'context': 'RGB for the same window',
         'baseline': 'Fresh original reference', 'candidate': 'Selected candidate',
         'centre_crop': 'Original centre crop', 'full_cell': 'Whole cell resized to 224'}


def read(name):
    path = HERE / name
    return json.loads(path.read_text()) if path.exists() else None


def number(value):
    return 'not available' if value is None else f'{value:.3f}'


def name(condition, stage=None):
    if stage == 'images' and condition == 'contrast':
        return 'Mild local contrast'
    return NAMES.get(condition, condition)


def table(result, stage=None):
    lines = ['', '| Condition | Valid / expected | Score beyond position | Background selection | Hit on visible items |',
             '|---|---:|---:|---:|---:|']
    for condition, row in result['summaries'].items():
        lines.append(f"| {name(condition, stage)} | {row['valid']} / {row['expected']} | "
                     f"{number(row['beyond_position_zero'])} | {number(row['background_selection'])} | {number(row['visible_hit'])} |")
    return lines + ['']


def generate():
    audit = read('example_audit.json')
    inputs = read('input_audit.json')
    status = read('status.json') or {'status': 'awaiting visual confirmation', 'reason': 'No scored model calls have started.'}
    lines = ['Reading Bench exploratory diagnostic, 13 November 2026', '',
             f"Current state: {status['status']}. {status.get('reason', '')}", '',
             'This diagnostic uses the existing 66 items as known development material. It aims to improve localisation '
             'and reduce selection on background images, with workshop explanation as a secondary purpose. '
             'It provides no independent test of archaeological detection or generalisation. The earlier v1, v2 and v3 '
             'results and reports remain separate historical records.', '',
             f"AI review covered {audit['reviewed']} images: 39 previously used example sources, three further images "
             'reported as visible, and eight background images. '
             f"{audit['eligible_positive_images']} sources met the fixed positive example rule and {audit['eligible_modern_images']} "
             'supported a concrete modern-object explanation. '
             f"After excluding the target feature, overlapping windows and different image types, {audit['targets_with_positive']} "
             f"of 66 targets can receive a positive example and {audit['targets_with_modern']} can receive a modern distractor example. "
             'Unavailable examples use the specified fallback. A modern example teaches only the named visible object; '
             'it does not certify archaeological absence in that window. The seven positive images come from only '
             'three features, numbered 5, 6 and 8 in the source inventory. They are not seven independent archaeological instances.', '',
             'The review was performed by Codex on Jiajie’s instruction. The reviewer had access to feature summaries, '
             'strict keys and reported visibility. This was neither a blind review nor independent human validation. '
             'Several hillshade and index images reported as visible were unsuitable as teaching positives because the '
             'mapped pattern could not be separated confidently from display texture or intersecting surface features. '
             'The original visibility and archaeological keys were not relabelled. See [the individual review records](example_review.jsonl) '
             'and [the target-to-example mapping](examples.json).', '']
    if inputs:
        lines += [f"All {inputs['scored_items']} scored images and {inputs['development_items']} development images were "
                  'reconstructed exactly from the existing source windows, shifts and display stretch. Their grid renderings '
                  f"also matched exactly. The input check found {inputs['protected_files_unchanged']:,} protected files unchanged. "
                  'Valid black pixels are distinguished from missing coverage through the source alpha mask. '
                  'The representative comparison shows that contrast limited adaptive histogram equalisation, or CLAHE, '
                  'can also strengthen grass texture; perceived clarity '
                  'is not evidence of better localisation. See [the input audit](input_audit.json) and '
                  '[the representative-image manifest](representative.json).', '']
    for stage, label in [('prompts', 'Sol prompt screening'), ('images', 'Sol image screening')]:
        result = read(f'results/sol_{stage}.json')
        if result:
            winner = result['winner']
            lines += [f"{label}: " + (f"the fixed rule selected {name(winner, stage)}." if winner else 'no candidate met the screening rule.')]
            lines += table(result, stage)
            for condition, subset in result.get('actual_example_subsets', {}).items():
                comparison = subset['comparison']
                if comparison:
                    lines += [f"Among the {subset['n_items']} items that actually received the relevant example, "
                              f"{NAMES[condition]} changed the score beyond position by "
                              f"{comparison['localisation_delta']:+.3f} relative to {NAMES[subset['baseline']]}. "
                              'This subgroup describes example exposure. Candidate selection uses the complete set of items.', '']
    for model in ['sol', 'astra', 'hydrogen']:
        result = read(f'results/{model}_repeats.json')
        if not result:
            continue
        lines += [f"{model.title()} fresh comparison with three repeats: " +
                  ('all fixed continuation conditions passed.' if result['passed'] else
                   'the continuation conditions failed: ' + ', '.join(result['failed']) + '.')]
        if 'comparison' in result:
            c = result['comparison']
            lo, hi = c['ci95_descriptive']
            lines += [f"The score beyond position changed by {c['localisation_delta']:+.3f}, with a descriptive "
                      f"interval from resampling features of [{lo:.3f}, {hi:.3f}]. Background selection fell by "
                      f"{100*c['background_reduction']:.2f} percentage points, and hit on visible items changed by "
                      f"{100*c['visible_hit_change']:+.2f} percentage points."]
        lines += table(result)
        path = HERE / 'runs' / model / 'records.jsonl'
        if path.exists():
            records = [r for r in read_jsonl(path) if r['stage'] == 'repeats']
            frame = make_frame(expand(records))
            selected = frame[frame['reader_id'].eq('candidate') & frame['eligible'] & frame['repeat'].eq(1)].sort_values('item_id')
            background = selected[selected['kind'].eq('background') & selected['n_selected'].gt(0)].head(2)
            missed = selected[selected['expectation'].eq('visible') & selected['hit'].eq(0)].head(2)
            for label, rows in [('Background selection example', background), ('Missed visible item', missed)]:
                for row in rows.itertuples():
                    cells = ', '.join(row.picks) if row.picks else 'none'
                    lines += [f"{label}, [{row.item_id}]({row.target}), first repeat: selected cells {cells}. "
                              f"The retained description was: {row.answer.get('description', '')}", '']
    cnn = read('results/cnn.json')
    if cnn:
        c = cnn['comparison']
        lines += [f"The independent ConvNeXt input check changed the score beyond position by {c['localisation_delta']:+.3f} "
                  'when the complete cell was resized to 224 instead of using the original centre crop. '
                  'Weights, normalisation, the minimum of one other reference feature and the prototype threshold were held fixed. '
                  'Items with no eligible prototype remained abstentions.']
        lines += table(cnn)
    paths = sorted((HERE / 'runs').glob('*/attempts.jsonl'))
    if paths:
        lines += ['Recorded model execution:', '', '| Model | Actual calls | Tool events that stopped execution |', '|---|---:|---:|']
        for path in paths:
            records = read_jsonl(path)
            lines.append(f"| {path.parent.name} | {sum(r['event']=='started' for r in records)} | {sum(bool(r.get('tool_used')) for r in records)} |")
        lines += ['', 'Every attempt retains the full prompt, attachment order, input hashes, CLI version and response. '
                  'Requested model and reasoning settings are recorded. A returned identity is retained when the CLI exposes it; '
                  'the Codex JSON event stream may omit that identity, so a requested setting is not described as a returned server identity.', '']
    lines += ['The primary score is the original v3 lift against strict reference cells, beyond preference for cell positions, with abstentions '
              'scored as zero and features weighted equally. The new entry point reproduced the saved values for all '
              '13 historical readers, without writing old results. Hit on visible items weights each of '
              'the 14 images reported as visible equally. Background selection is a proxy over eight images from four windows, '
              'not a verified false positive rate. Repeated calls do not create new independent windows. '
              'Feature windows also overlap, so resampling intervals are descriptive and support no superiority claim.', '',
              'The approved continuation rule requires a localisation gain of at least 0.010, at least one fewer '
              'answer selecting background cells out of 24 calls, improvements in at least two background windows, no fall '
              'in hit on visible items, positive localisation changes in two of three repeats and in eight of ten '
              'checks that omit one feature. The omission check holds the original position reference fixed. '
              'A failed final comparison ends the search without trying another runner-up.', '',
              'This is local exploratory work awaiting Jiajie’s review. It does not establish partner acceptance, '
              'authorise external image use or replace the historical D07 and D10 results. '
              'The governing decisions are in [the approved diagnostic plan](../../PLAN-DIAGNOSTIC.md). '
              'Machine-readable checks, fixed inputs and retained execution records are in this directory.', '']
    path = HERE / 'diagnostic-results.md'
    path.write_text('\n'.join(lines))
    print(path)


if __name__ == '__main__':
    generate()
