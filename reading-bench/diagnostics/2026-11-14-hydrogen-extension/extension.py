"""Run and audit the authorised Hydrogen comparison with the frozen diagnostic."""

import argparse
from collections import Counter
from contextlib import ExitStack
import fcntl
import json
from pathlib import Path
import statistics
import sys

HERE = Path(__file__).resolve().parent
SOL = HERE.parent / '2026-11-13'
ASTRA = HERE.parent / '2026-11-13-astra-extension'
sys.path.insert(0, str(SOL))

import common
import runner as engine
from scoring import make_frame, promotion
from mechanics import assess, jobs_for
from readbench.lock import verify_lock

MODEL = 'hydrogen'
MODEL_ID = 'gemini-4-hydrogen-xhigh'


def read(path, directory=HERE):
    return json.loads((directory / path).read_text())


def write(path, value):
    common.write_json(HERE / path, value)


def inventory(folder):
    return {str(path): common.digest(path) for path in sorted(folder.rglob('*'))
            if path.is_file() and '__pycache__' not in path.parts}


def state(status, **details):
    temporary = HERE / 'status.tmp'
    common.write_json(temporary, {'status': status, 'model': MODEL_ID,
                                 'updated_at': engine.now(), **details})
    temporary.replace(HERE / 'status.json')


def verify():
    old_count = common.verify_protected()
    for directory, name in [(SOL, 'frozen.json'), (ASTRA, 'frozen.json'),
                            (ASTRA, 'parallel-frozen.json'), (HERE, 'frozen.json')]:
        for path, expected in read(name, directory)['files'].items():
            if common.digest(directory / path) != expected:
                raise RuntimeError(f'Frozen file changed: {directory / path}')
    for folder, expected in read('preserved.json').items():
        if inventory(Path(folder)) != expected:
            raise RuntimeError(f'Preserved directory changed: {folder}')
    for name in ['protocol_1', 'protocol_2']:
        if not verify_lock(name)[0]:
            raise RuntimeError(f'Protocol lock changed: {name}')
    return old_count


def prepare():
    if (HERE / 'frozen.json').exists():
        raise RuntimeError('Existing Hydrogen freeze must be retained')
    for directory, result in [(SOL, 'results/sol_repeats.json'), (ASTRA, 'results/comparison.json')]:
        assert read('status.json', directory)['status'] == 'complete'
        assert not read(result, directory)['passed']
    preserved = {str(folder): inventory(folder) for folder in (SOL, ASTRA, common.ASSETS)}
    write('preserved.json', preserved)
    settings = read('model_settings.json', SOL)[MODEL]
    assert settings['model'] == MODEL_ID and settings['settings']['effort'] == 'xhigh'
    write('model_settings.json', {MODEL: settings})
    requests = read('requests.json', ASTRA)
    for original, enhanced in zip(requests['baseline'], requests['candidate'], strict=True):
        assert original['item_id'] == enhanced['item_id']
        assert original['prompt'] == enhanced['prompt']
        assert not original['attachments'] and not enhanced['attachments']
    repeated = engine.schedule(MODEL, 'repeats', requests, ['baseline', 'candidate'], 3)
    astra = read('jobs.json', ASTRA)['repeats']
    assert all({k: v for k, v in left.items() if k not in {'model', 'job_id'}} ==
               {k: v for k, v in right.items() if k not in {'model', 'job_id'}}
               for left, right in zip(repeated, astra, strict=True))
    mechanical = jobs_for(MODEL)
    assert len(mechanical) == 26 and len(repeated) == 387
    assert sum(len(job['conditions']) for job in repeated) == 396
    paths = {}
    for job in mechanical + repeated:
        for path, expected in zip([*job['attachments'], job['target']], job['input_sha256'], strict=True):
            assert paths.setdefault(path, expected) == expected
    for path, expected in paths.items():
        assert common.digest(path) == expected, path
    assert paths == read('input_hashes.json', ASTRA)
    write('jobs.json', {'mechanics': mechanical, 'repeats': repeated})
    write('input_hashes.json', paths)
    files = ['PLAN.md', 'extension.py', 'launch.sh', 'preserved.json', 'model_settings.json',
             'jobs.json', 'input_hashes.json']
    write('frozen.json', {'files': {name: common.digest(HERE / name) for name in files},
                          'prepared_at': engine.now(), 'attempt_cap': engine.CAPS[MODEL]})
    old_count = verify()
    state('ready')
    print(f'Frozen 26 mechanical and 387 scored requests, {len(paths)} images, '
          f'{sum(map(len, preserved.values()))} prior diagnostic files and assets, {old_count} historical files.')


class HydrogenRun(engine.Runner):
    def call(self, job, prompt, schema, attempt_kind, previous=None):
        raw, attempt_id = super().call(job, prompt, schema, attempt_kind, previous)
        # The descriptor and ordered successful reads must be present on a completed reply.
        if not raw.meta.get('model') and raw.text:
            raise RuntimeError('Hydrogen returned a reply without a model identity')
        if raw.meta.get('model') and len(raw.meta.get('loaded_images', [])) != 1 + len(job['attachments']):
            if not raw.error or raw.text:
                raise RuntimeError('Hydrogen did not load the declared image sequence')
        return raw, attempt_id


def run():
    with ExitStack() as stack:
        for path in [SOL / 'execution.lock', ASTRA / 'execution.lock', HERE / 'execution.lock']:
            stream = stack.enter_context(path.open('a' if path.parent == HERE else 'r'))
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if read('status.json')['status'] != 'ready':
            raise RuntimeError('Inspect the recorded status and attempts before any continuation')
        stage = 'mechanics'
        try:
            verify()
            engine.HERE = HERE
            reader = HydrogenRun(MODEL)
            jobs = read('jobs.json')
            state('running', stage=stage, planned=26)
            checked = assess(reader.stage(jobs['mechanics']))
            write('results/mechanics.json', checked)
            verify()
            if not checked['passed']:
                raise RuntimeError('Hydrogen mechanical checks did not pass')
            stage = 'repeats'
            state('running', stage=stage, planned=387,
                  mechanical_median_seconds=statistics.median(
                      row['latency_s'] for row in reader.records if row['conditions'] == ['single']))
            records = reader.stage(jobs['repeats'])
            write('results/comparison.json', promotion(make_frame(engine.expand(records))))
            verify()
            state('complete', stage=stage)
        except Exception as error:
            state('halted', stage=stage, reason=str(error))
            raise


def records(path):
    file = HERE / 'runs' / MODEL / path
    if not file.exists():
        return []
    return [json.loads(line) for line in file.read_bytes().splitlines(keepends=True)
            if line.endswith(b'\n') and line.strip()]


def progress():
    rows = records('records.jsonl')
    events = records('attempts.jsonl')
    starts = [row for row in events if row['event'] == 'started']
    ends = [row for row in events if row['event'] == 'finished']
    return {'state': read('status.json'), 'attempts': len(starts), 'finished': len(ends),
            'jobs': dict(Counter(row['stage'] for row in rows)),
            'valid': dict(Counter(row['stage'] for row in rows if row['valid'])),
            'errors': sum(bool(row.get('error')) for row in ends),
            'tools': sum(bool(row.get('tool_used')) for row in ends),
            'wait_seconds': sum(row.get('wait_s', 0) for row in events),
            'retries_or_repairs': sum(row['attempt_kind'] != 'initial' for row in starts)}


def audit_and_report():
    summary = progress()
    status = summary['state']
    assert status['status'] in {'complete', 'halted'}
    history_count = verify()
    images = read('input_hashes.json')
    for path, expected in images.items():
        assert common.digest(path) == expected, path
    jobs = read('jobs.json')
    schedule = jobs['mechanics'] + jobs['repeats']
    by_id = {job['job_id']: job for job in schedule}
    rows = records('records.jsonl')
    by_record = {row['job_id']: row for row in rows}
    assert len(by_record) == len(rows)
    events = records('attempts.jsonl')
    starts = [row for row in events if row['event'] == 'started']
    ends = [row for row in events if row['event'] == 'finished']
    end_by_id = {row['attempt_id']: row for row in ends}
    assert len({row['attempt_id'] for row in starts}) == len(starts) <= 480
    assert len(end_by_id) == len(ends)
    assert [row['attempt_id'] for row in starts] == [row['attempt_id'] for row in ends]
    initial = [row['job_id'] for row in starts if row['attempt_kind'] == 'initial']
    assert initial == [job['job_id'] for job in schedule[:len(initial)]]
    for start in starts:
        job = by_id[start['job_id']]
        end = end_by_id[start['attempt_id']]
        assert all(key == 'event' or end[key] == value for key, value in start.items())
        assert start['model'] == MODEL_ID and start['settings']['effort'] == 'xhigh'
        assert start['images_in_order'] == [*job['attachments'], job['target']]
        assert start['input_sha256'] == job['input_sha256'] and start['schema'] == job['schema']
        prompt = job['prompt']
        if start['attempt_kind'] == 'format_repair':
            prompt += '\nPrevious reply:\n' + end_by_id[start['retry_of']]['raw_output'] + '\n' + engine.REPAIR_MESSAGE
        assert start['prompt'] == prompt
    valid = [row for row in rows if row['valid']]
    for row in valid:
        job = by_id[row['job_id']]
        assert all(key in {'prompt', 'schema'} or row[key] == value for key, value in job.items())
        end = end_by_id[row['attempt_ids'][-1]]
        expected_names = [f'example_{i+1}.png' for i in range(len(job['attachments']))] + ['image.png']
        assert [Path(path).name for path in end['meta']['loaded_images']] == expected_names
        assert end['returned_model_identity'] == MODEL_ID and not end['tool_used'] and not end['error']
        assert end['returned_reasoning_effort'] in {None, 'xhigh'}
        if job.get('qa_kind') == 'grid':
            answer = engine.first_json_object(end['raw_output'])
            assert row['correct'] == (answer['cell'] == job['expected_cell'])
        else:
            parsed = engine.parse_answer(end['raw_output'], job['schema'])
            assert parsed.valid and parsed.violations == row['violations']
            answer = parsed.answer.model_dump()
        assert answer == row['answer']
    result = None
    recomputations = 0
    if status['status'] == 'complete':
        assert len(by_record) == len(schedule)
        repeat_rows = [by_record[job['job_id']] for job in jobs['repeats']]
        result = read('results/comparison.json')
        for _ in range(2):
            assert promotion(make_frame(engine.expand(repeat_rows))) == result
            recomputations += 1
    summary.update(historical_files_verified=history_count, input_files_verified=len(images),
                   preserved_diagnostic_files_verified=sum(map(len, read('preserved.json').values())),
                   protocol_locks_verified=['protocol_1', 'protocol_2'],
                   numerical_recomputations_identical=recomputations,
                   verified_at=engine.now())
    write('verification.json', summary)
    report(summary, result, rows)
    print(json.dumps(summary))


def report(summary, result, rows):
    status = summary['state']
    scored = summary['jobs'].get('repeats', 0)
    lines = ['# Hydrogen exploratory comparison of original and enhanced images', '']
    if not result or 'comparison' not in result:
        lines += [f"The comparison has {scored} of 387 distinct scored records. "
                  f"State recorded by the runner: {status['status']}. "
                  f"{status.get('reason', 'Incomplete valid coverage prevents a paired interpretation.')}", '']
    else:
        baseline, enhanced = (result['summaries'][name] for name in ['baseline', 'candidate'])
        comparison = result['comparison']
        lo, hi = comparison['ci95_descriptive']
        verdict = 'met' if result['passed'] else 'fell short of'
        lines += [f"Hydrogen {verdict} the joint conditions. Local enhancement changed the "
                  f"position adjusted localisation score by {comparison['localisation_delta']:+.4f} "
                  f"(descriptive 95% interval [{lo:.4f}, {hi:.4f}]).", '',
                  '| Measure | Original | Enhanced |', '|---|---:|---:|',
                  f"| Position adjusted localisation | {baseline['beyond_position_zero']:.4f} | {enhanced['beyond_position_zero']:.4f} |",
                  f"| Background images with a selection | {baseline['background_selection']:.1%} | {enhanced['background_selection']:.1%} |",
                  f"| Hit on images reported as visible | {baseline['visible_hit']:.1%} | {enhanced['visible_hit']:.1%} |", '']
        labels = ['localisation gain of at least 0.010', 'one fewer background selection out of 24',
                  'improvement in at least two background windows', 'no decrease in visible item hit',
                  'positive localisation change in at least two repeats',
                  'positive localisation change in at least eight feature omission checks']
        keys = ['localisation_at_least_0.010', 'background_reduction_at_least_1_of_24',
                'two_background_windows_improve', 'visible_hit_does_not_fall',
                'two_repeats_improve', 'eight_omission_checks_improve']
        failed = [label for key, label in zip(keys, labels, strict=True) if key in result['failed']]
        if failed:
            lines += ['The comparison fell short on ' + ', '.join(failed) + '.', '']
        changes = ', '.join(f"{result['repeats'][str(i)]['localisation_delta']:+.4f}" for i in (1, 2, 3))
        windows = sum(x > 1e-12 for x in result['background_window_reductions'].values())
        omissions = sum(x > 0 for x in result['leave_one_feature_out_deltas'].values())
        lines += [f'Localisation changes across the three repeats were {changes}. Background selection '
                  f'decreased in {windows} of four windows. The localisation difference remained positive in '
                  f'{omissions} of ten feature omission checks. The full comparison records feature and layer '
                  'summaries, the three visibility groups, abstentions and cells selected outside the keys. '
                  '[Full comparison](results/comparison.json).', '']
        frame = make_frame(engine.expand([row for row in rows if row['stage'] == 'repeats']))
        first = frame[frame['reader_id'].eq('candidate') & frame['eligible'] & frame['repeat'].eq(1)].sort_values('item_id')
        groups = [('Background selection', first[first['kind'].eq('background') & first['n_selected'].gt(0)]),
                  ('Missed visible item', first[first['expectation'].eq('visible') & first['hit'].eq(0)])]
        for label, group in groups:
            for row in group.head(2).itertuples():
                lines += [f"{label} on {row.item_id}. Selected cells {', '.join(row.picks) or 'none'}. "
                          f"Retained description: {row.answer['description']} [Input image]({row.target}).", '']
    lines += ['The same 66 original and locally enhanced images and the same v1 task prompt were '
              'scheduled in three repeats per condition. Three images retained the original in the '
              'enhanced condition. Each identical pair shared one reply within its repeat. The Hydrogen '
              'adapter asks the model to load the supplied files before it answers the task. The requested '
              'model was Gemini 4 Hydrogen XHigh with effort xhigh. The audit checks the returned model '
              'identifier and attachment sequence for each valid reply.', '',
              f"Execution retained {summary['attempts']} attempts and {summary['finished']} durable outcomes, "
              f"with {summary['errors']} errors and {summary['tools']} forbidden tool events. "
              '[Verification](verification.json).', '',
              'The four background windows measure selection behaviour on known images. The localisation '
              'interval and repeats describe this collection of overlapping development windows. Sol and '
              'Astra fell short of their joint conditions in the preceding diagnostics. '
              '[Sol results](../2026-11-13/diagnostic-results.md). '
              '[Astra results](../2026-11-13-astra-extension/astra-results.md).', '']
    if (HERE / 'results/mechanics.json').exists():
        lines += ['The mechanical check results are available in the execution record. '
                  '[Mechanical checks](results/mechanics.json).', '']
    (HERE / 'hydrogen-results.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['prepare', 'run', 'progress', 'verify', 'report'])
    action = parser.parse_args().action
    if action == 'progress':
        print(json.dumps(progress()))
    else:
        {'prepare': prepare, 'run': run, 'verify': verify, 'report': audit_and_report}[action]()
