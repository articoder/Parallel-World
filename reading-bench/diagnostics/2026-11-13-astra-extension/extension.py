"""Run the separately authorised Astra extension using frozen diagnostic inputs."""

import argparse
from collections import Counter
from datetime import datetime, UTC
import fcntl
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / '2026-11-13'
sys.path.insert(0, str(ORIGINAL))

import common
import runner as engine
# Import scoring before the optional image-preparation dependencies in mechanics.
from scoring import make_frame, promotion
from mechanics import assess, jobs_for
from readbench.lock import verify_lock


def read(name):
    return json.loads((HERE / name).read_text())


def files_in(folder):
    return sorted(path for path in folder.rglob('*')
                  if path.is_file() and '__pycache__' not in path.parts)


def verify_preserved():
    count = common.verify_protected()
    saved = read('preserved.json')
    for path, expected in saved['files'].items():
        if not Path(path).is_file() or common.digest(path) != expected:
            raise RuntimeError('Preserved diagnostic file changed: ' + path)
    for folder, expected in saved['inventories'].items():
        if [str(path) for path in files_in(Path(folder))] != expected:
            raise RuntimeError('Preserved diagnostic inventory changed: ' + folder)
    for lock in ['protocol_1', 'protocol_2']:
        if not verify_lock(lock)[0]:
            raise RuntimeError('Protocol lock changed: ' + lock)
    return count + len(saved['files'])


def configure():
    """Redirect only this process's runner paths; never edit the original module."""
    engine.HERE = HERE
    engine.verify_protected = verify_preserved


def state(status, **values):
    common.write_json(HERE / 'status.json', {
        'status': status, 'updated_at': datetime.now(UTC).isoformat(), **values})


def prepare():
    if (HERE / 'frozen.json').exists():
        raise RuntimeError('Extension already frozen; verify or resume it')
    assert engine.HERE == ORIGINAL
    engine.verify_freeze()
    assert json.loads((ORIGINAL / 'status.json').read_text())['status'] == 'complete'
    assert not json.loads((ORIGINAL / 'results/sol_repeats.json').read_text())['passed']
    inventories = {str(folder): [str(path) for path in files_in(folder)]
                   for folder in [ORIGINAL, common.ASSETS]}
    preserved = {path: common.digest(path) for paths in inventories.values() for path in paths}
    common.write_json(HERE / 'preserved.json', {'files': preserved, 'inventories': inventories})
    settings = json.loads((ORIGINAL / 'model_settings.json').read_text())
    common.write_json(HERE / 'model_settings.json', {'astra': settings['astra']})
    source = json.loads((ORIGINAL / 'requests.json').read_text())
    requests = {name: [row for row in source if row['condition'] == 'original'
                       and row['presentation'] == view]
                for name, view in [('baseline', 'original'), ('candidate', 'contrast')]}
    assert all(len(rows) == 66 and all(not row['attachments'] for row in rows)
               for rows in requests.values())
    for baseline, candidate in zip(requests['baseline'], requests['candidate']):
        assert baseline['item_id'] == candidate['item_id']
        assert baseline['prompt'] == candidate['prompt']
    common.write_json(HERE / 'requests.json', requests)
    template = json.loads((ORIGINAL / 'order_templates.json').read_text())['repeats']
    common.write_json(HERE / 'order_templates.json', {'repeats': template})
    mechanical = jobs_for('astra')
    configure()
    repeated = engine.schedule('astra', 'repeats', requests, ['baseline', 'candidate'], 3)
    assert len(mechanical) == 26 and len(repeated) == 387
    assert sum(len(job['conditions']) for job in repeated) == 396
    common.write_json(HERE / 'jobs.json', {'mechanics': mechanical, 'repeats': repeated})
    input_hashes = {}
    for job in [*mechanical, *repeated]:
        for path, expected in zip([*job['attachments'], job['target']], job['input_sha256']):
            assert path not in input_hashes or input_hashes[path] == expected
            assert common.digest(path) == expected
            input_hashes[path] = expected
    common.write_json(HERE / 'input_hashes.json', input_hashes)
    paths = [HERE / name for name in ['PLAN.md', 'extension.py', 'test_extension.py', 'launch.sh',
             'preserved.json', 'model_settings.json', 'requests.json', 'order_templates.json',
             'jobs.json', 'input_hashes.json']]
    common.write_json(HERE / 'frozen.json', {
        'frozen_at': datetime.now(UTC).isoformat(),
        'files': {path.name: common.digest(path) for path in paths},
        'model': 'gpt-6-astra', 'reasoning_effort': 'xhigh', 'new_calls_before_freeze': 0,
        'attempt_cap': 480, 'logical_scored_records': 396, 'unique_scored_requests': 387,
        'mechanical_requests': 26, 'automatic_follow_on_models': []})
    engine.verify_freeze()
    state('ready', model='astra', reason='Separately authorised extension; original Sol failure retained')
    print(json.dumps({'preserved_diagnostic_files': len(preserved), 'input_images': len(input_hashes),
                      'mechanics': 26, 'scored_requests': 387, 'logical_records': 396}))


def execute():
    configure()
    engine.verify_freeze()
    if (HERE / 'status.json').exists() and read('status.json')['status'] == 'complete':
        print('Astra extension is complete; no new calls')
        return
    for path, expected in read('input_hashes.json').items():
        if common.digest(path) != expected:
            raise RuntimeError('Frozen attachment changed: ' + path)
    jobs = read('jobs.json')
    reader = engine.Runner('astra')
    state('running', model='astra', stage='mechanics', expected_jobs=26)
    mechanical = reader.stage(jobs['mechanics'])
    check = assess(mechanical)
    common.write_json(HERE / 'results/mechanics.json', check)
    if not check['passed']:
        raise RuntimeError('Astra mechanical checks did not pass; no scored calls')
    state('running', model='astra', stage='repeats', expected_jobs=387, logical_records=396)
    records = reader.stage(jobs['repeats'])
    result = promotion(make_frame(engine.expand(records)))
    common.write_json(HERE / 'results/comparison.json', result)
    engine.verify_freeze()
    state('complete', model='astra', joint_conditions_met=result['passed'],
          failed_conditions=result['failed'], follow_on_models=[],
          reason='Separately authorised Astra comparison finished; original Sol conclusion unchanged')


def progress():
    result = {'checked_at': datetime.now(UTC).isoformat(), 'state': read('status.json')}
    path = HERE / 'runs/astra/records.jsonl'
    if path.exists():
        rows = common.read_jsonl(path)
        attempts = common.read_jsonl(HERE / 'runs/astra/attempts.jsonl')
        finished = [row for row in attempts if row['event'] == 'finished']
        result.update(completed=len(rows), valid=sum(row['valid'] for row in rows),
                      stages=dict(Counter(row['stage'] for row in rows)),
                      attempts=sum(row['event'] == 'started' for row in attempts),
                      errors=sum(bool(row.get('error')) for row in finished),
                      tool_events=sum(bool(row.get('tool_used')) for row in finished),
                      call_seconds=round(sum(row['latency_s'] for row in finished)),
                      wait_seconds=sum(row.get('wait_s', 0) for row in attempts),
                      last_finished=rows[-1]['finished_at'] if rows else None)
    print(json.dumps(result))


def report():
    status = read('status.json')
    result_path = HERE / 'results/comparison.json'
    lines = ['Astra exploratory extension: original and locally enhanced images', '']
    if result_path.exists():
        result = json.loads(result_path.read_text())
        if 'comparison' in result:
            c = result['comparison']
            baseline, candidate = (result['summaries'][name] for name in ['baseline', 'candidate'])
            lo, hi = c['ci95_descriptive']
            verdict = 'met all' if result['passed'] else 'did not meet all'
            lines += [f'Astra {verdict} of the existing joint practical conditions in this separately authorised '
                      f'extension. Local enhancement changed its score beyond position by '
                      f"{c['localisation_delta']:+.4f}, with a descriptive 95% interval of [{lo:.4f}, {hi:.4f}]. "
                      f"Background selection changed from {baseline['background_selection']:.1%} to "
                      f"{candidate['background_selection']:.1%}, while hit on the 14 images reported as visible "
                      f"changed from {baseline['visible_hit']:.1%} to {candidate['visible_hit']:.1%}, averaged "
                      'across three repeats. These are results on known development images, with no independent '
                      'test of archaeological detection or generalisation.', '',
                      '| Condition | Valid records | Score beyond position | Background selection | Hit on visible items |',
                      '|---|---:|---:|---:|---:|']
            for label, row in [('Original image', baseline), ('Fixed local enhancement', candidate)]:
                lines += [f"| {label} | {row['valid']}/{row['expected']} | {row['beyond_position_zero']:.4f} | "
                          f"{row['background_selection']:.1%} | {row['visible_hit']:.1%} |"]
            labels = {'localisation_at_least_0.010': 'localisation gain of at least 0.010',
                      'background_reduction_at_least_1_of_24': 'at least one fewer background selection out of 24',
                      'two_background_windows_improve': 'improvement in at least two background windows',
                      'visible_hit_does_not_fall': 'no decrease in hit on visible items',
                      'two_repeats_improve': 'positive localisation change in at least two repeats',
                      'eight_omission_checks_improve': 'positive change in at least eight feature omission checks'}
            failed = [labels.get(key, key) for key in result['failed']]
            lines += ['', 'Conditions not met: ' + ('; '.join(failed) if failed else 'none') + '.', '',
                      'The localisation changes in repeats one, two and three were '
                      + ', '.join(f"{result['repeats'][str(i)]['localisation_delta']:+.4f}" for i in [1, 2, 3]) + '. '
                      + f"{sum(x > 1e-12 for x in result['background_window_reductions'].values())} of four background "
                      'windows improved. '
                      + f"{sum(x > 0 for x in result['leave_one_feature_out_deltas'].values())} of ten feature omission "
                      'checks remained positive. The position reference stayed fixed in those checks. '
                      'The [complete comparison](results/comparison.json) retains feature and layer summaries, '
                      'all visibility groups, abstentions, numbers of selected cells and selections outside the strict keys.', '']
            records = common.read_jsonl(HERE / 'runs/astra/records.jsonl')
            frame = make_frame(engine.expand([row for row in records if row['stage'] == 'repeats']))
            first = frame[frame['reader_id'].eq('candidate') & frame['eligible'] & frame['repeat'].eq(1)].sort_values('item_id')
            groups = [('Background selection', first[first['kind'].eq('background') & first['n_selected'].gt(0)].head(2)),
                      ('Missed visible item', first[first['expectation'].eq('visible') & first['hit'].eq(0)].head(2))]
            lines += ['The following failures use the fixed rule of taking the first two eligible items in item '
                      'order from the enhanced condition’s first repeat. Descriptions are retained model outputs, '
                      'not archaeological adjudications.', '']
            for label, group in groups:
                for row in group.itertuples():
                    cells = ', '.join(row.picks) if row.picks else 'none'
                    lines += [f'{label}, [{row.item_id}]({row.target}): selected cells {cells}. '
                              f"Retained description: {row.answer.get('description', '')}", '']
        else:
            lines += ['The comparison has incomplete valid coverage. It cannot support the joint interpretation; '
                      'all available and invalid records are retained in [the result file](results/comparison.json).', '']
    else:
        lines += [f"Current state: {status['status']}. {status.get('reason', '')}", '']
    lines += ['Jiajie authorised this extension on 13 November 2026 after reviewing the completed Sol diagnostic. '
              'Sol had failed the original joint conditions, with a localisation gain of 0.0073 and background '
              'improvement in only one window. That conclusion and all original results remain unchanged. '
              'This is a separate authorised comparison, not an automatic promotion or a retrospective change '
              'to the threshold. The scope ends with Astra; Hydrogen is not started by this extension. '
              'See [the dated authorisation and fixed procedure](PLAN.md) and '
              '[the original diagnostic](../2026-11-13/diagnostic-results.md).', '',
              'Astra was requested as gpt-6-astra with reasoning effort xhigh through the existing subscription CLI. '
              'Both conditions used the exact original v1 prompt, without examples or extra context images. '
              'The enhanced condition reused the frozen CLAHE images, with clipLimit 2.0 and an 8 by 8 tile grid. '
              'Enhancement applied to 63 of the same 66 targets; three inapplicable targets retained the original '
              'image. Identical fallback requests were shared only within the same target and repeat. '
              'All remaining requests were fresh Astra calls, including its own contemporaneous original-image '
              'reference. The design has 396 condition records represented by 387 distinct scored requests, '
              'preceded by 26 fresh mechanical checks.', '',
              'The primary metric is the frozen v3 score against strict cells beyond position preference, with '
              'abstentions scored as zero. Repeats are averaged within images, images within features, and the '
              'ten features are equally weighted. Resampling used seed 20261102 and 10,000 replicates. '
              'Background selection describes eight images from four windows and is not a verified false '
              'positive rate. The 14 visible, 15 not visible and 29 visibility-unreported feature images retain '
              'their existing labels. Overlapping windows, known answers and repeat calls do not create '
              'independent archaeological evidence. No result here establishes superiority over Sol or other models.', '']
    path = HERE / 'runs/astra/attempts.jsonl'
    if path.exists():
        attempts = common.read_jsonl(path)
        finished = [row for row in attempts if row['event'] == 'finished']
        lines += [f"Execution retained {sum(row['event']=='started' for row in attempts)} actual attempts, "
                  f"{len(finished)} durable outcomes, {sum(bool(row.get('error')) for row in finished)} service errors "
                  f"and {sum(bool(row.get('tool_used')) for row in finished)} forbidden tool events. "
                  f"Returned server model identity was exposed for {sum(bool(row.get('returned_model_identity')) for row in finished)} "
                  'completed attempts. Requested settings, CLI version, full prompts, attachment order, input '
                  'hashes, raw replies and any retry relationships are retained. Requested identity is not '
                  'presented as independent verification of an unreported server identity.', '']
    lines += ['This report is local exploratory evidence awaiting Jiajie’s review, not partner acceptance. '
              'The original diagnostic directory, external assets, historical experiment files and protocol '
              'locks are protected by the extension’s frozen manifest. Final checks are recorded in '
              '[the verification file](verification.json).', '']
    (HERE / 'astra-results.md').write_text('\n'.join(lines))
    print(HERE / 'astra-results.md')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['prepare', 'run', 'progress', 'report', 'verify'])
    action = parser.parse_args().action
    if action == 'prepare':
        prepare()
    elif action == 'progress':
        progress()
    elif action == 'report':
        report()
    elif action == 'verify':
        configure()
        engine.verify_freeze()
        print('Frozen extension and all preserved files verified')
    else:
        with (HERE / 'execution.lock').open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise SystemExit('Another Astra extension runner is active')
            try:
                execute()
            except Exception as exc:
                state('halted', model='astra', reason=str(exc), traceback=traceback.format_exc())
                raise
