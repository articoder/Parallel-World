"""Run one frozen GPT-6.2-Astra Max comparison with the existing diagnostic engine."""

import argparse
from collections import Counter
from contextlib import ExitStack
import fcntl
import json
from pathlib import Path
import sys
import traceback
import uuid

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / '2026-11-13'
PREVIOUS = HERE.parent / '2026-11-13-astra-extension'
sys.path.insert(0, str(ORIGINAL))

import common
import runner as engine
from scoring import make_frame, promotion
from mechanics import assess
from readbench.lock import verify_lock

MODEL = 'gpt-6.2-astra'
EFFORT = 'max'
READER = 'astra62_max'
engine.CAPS[READER] = 480


def read(name):
    return json.loads((HERE / name).read_text())


def state(status, **values):
    common.write_json(HERE / 'status.json', {
        'status': status, 'updated_at': engine.now(),
        'requested_model': MODEL, 'requested_reasoning_effort': EFFORT, **values})


def inventory(folder):
    return sorted(str(p) for p in folder.rglob('*')
                  if p.is_file() and '__pycache__' not in p.parts)


def verify_preserved():
    saved = read('preserved.json')
    for path, expected in saved['files'].items():
        if not Path(path).is_file() or common.digest(path) != expected:
            raise RuntimeError('Preserved file changed: ' + path)
    for folder, expected in saved['inventories'].items():
        if inventory(Path(folder)) != expected:
            raise RuntimeError('Preserved inventory changed: ' + folder)
    current = [str(p) for p in common.protected_files()]
    if current != saved['protected_inventory']:
        raise RuntimeError('Historical experiment inventory changed')
    for lock in ['protocol_1', 'protocol_2']:
        if not verify_lock(lock)[0]:
            raise RuntimeError('Protocol lock changed: ' + lock)
    return len(saved['files'])


def configure():
    engine.HERE = HERE
    engine.verify_protected = verify_preserved


class MaxRunner(engine.Runner):
    """Keep durable calls and retry rules, checking the requested Max effort."""

    def __init__(self):
        super().__init__(READER)
        if self.spec.model != MODEL or self.spec.settings['reasoning_effort'] != EFFORT:
            raise RuntimeError('Frozen reader differs from the authorised model and effort')
        for attempt in self.attempts:
            if attempt['event'] == 'finished':
                self.check_identity(attempt.get('returned_model_identity'),
                                    attempt.get('returned_reasoning_effort'))

    @staticmethod
    def check_identity(model, effort):
        if model is not None and model != MODEL:
            raise RuntimeError('Returned model differs from GPT-6.2-Astra')
        if effort is not None and effort != EFFORT:
            raise RuntimeError('Returned effort differs from Max')

    def call(self, job, prompt, schema, attempt_kind, previous=None):
        self.budget()
        paths = [*job['attachments'], job['target']]
        if [common.digest(p) for p in paths] != job['input_sha256']:
            raise RuntimeError('Input changed before call')
        attempt_id = str(uuid.uuid4())
        start = {'event': 'started', 'attempt_id': attempt_id, 'job_id': job['job_id'],
                 'stage': job['stage'], 'started_at': engine.now(), 'attempt_kind': attempt_kind,
                 'retry_of': previous, 'model': self.spec.model, 'settings': self.spec.settings,
                 'cli_version': self.version, 'prompt': prompt, 'schema': schema,
                 'images_in_order': paths, 'input_sha256': job['input_sha256']}
        engine.append_record(self.attempt_path, start)
        self.count += 1
        raw = engine.invoke(self.reader, Path(job['target']), prompt, schema,
                            examples=[Path(p) for p in job['attachments']])
        self.elapsed += raw.latency_s
        engine.append_record(self.attempt_path, {
            **start, 'event': 'finished', 'finished_at': engine.now(), 'raw_output': raw.text,
            'error': raw.error, 'latency_s': raw.latency_s, 'tool_used': raw.tool_used,
            'tool_events': raw.tool_events, 'meta': raw.meta,
            'returned_model_identity': raw.meta.get('model'),
            'returned_reasoning_effort': raw.meta.get('reasoning_effort')})
        if raw.tool_used:
            raise RuntimeError('Forbidden tool use; retain the outcome and stop this model')
        self.check_identity(raw.meta.get('model'), raw.meta.get('reasoning_effort'))
        if raw.error and any(token in raw.error.lower() for token in
                             ['model is not supported', 'unsupported model', 'model_not_found',
                              'does not exist', 'not available for', 'invalid model']):
            raise RuntimeError('Requested model unavailable: ' + raw.error)
        return raw, attempt_id


def prepare():
    if (HERE / 'frozen.json').exists():
        raise RuntimeError('Already frozen; verify or resume without replacing inputs')
    original_frozen = json.loads((ORIGINAL / 'frozen.json').read_text())
    for name, expected in original_frozen['files'].items():
        if common.digest(ORIGINAL / name) != expected:
            raise RuntimeError('Original diagnostic freeze changed: ' + name)
    historical = json.loads((ORIGINAL / 'protected.json').read_text())
    changed = [name for name, expected in historical.items()
               if not (common.ROOT / name).is_file() or common.digest(common.ROOT / name) != expected]
    current = common.protected_files()
    current_names = {str(p.relative_to(common.ROOT)) if p.is_relative_to(common.ROOT)
                     else '../' + p.name for p in current}
    added = sorted(current_names - set(historical))
    if changed != ['readbench/server.py'] or added != ['readbench/export_web.py']:
        raise RuntimeError('Unexpected historical drift: ' + str((changed, added)))
    folders = [p for p in sorted(HERE.parent.iterdir()) if p.is_dir() and p != HERE]
    folders.append(common.ASSETS)
    inventories = {str(p): inventory(p) for p in folders}
    paths = {str(p) for p in current} | {p for rows in inventories.values() for p in rows}
    common.write_json(HERE / 'preserved.json', {
        'files': {p: common.digest(p) for p in sorted(paths)}, 'inventories': inventories,
        'protected_inventory': [str(p) for p in current],
        'historical_reconciliation': {'expected': len(historical),
            'unchanged': len(historical) - len(changed), 'changed': changed, 'added': added,
            'explanation': 'Subsequent authorised offline website work recorded in project STATUS on 17 November 2026',
            'original_freeze_contents_unchanged': True}})
    source = json.loads((PREVIOUS / 'jobs.json').read_text())
    jobs = {stage: [{**r, 'model': READER,
                    'job_id': engine.snapshot_hash([READER, r['job_id']])} for r in rows]
            for stage, rows in source.items()}
    assert len(jobs['mechanics']) == 26 and len(jobs['repeats']) == 387
    assert sum(len(j['conditions']) for j in jobs['repeats']) == 396
    common.write_json(HERE / 'jobs.json', jobs)
    settings = {'id': READER, 'model': MODEL, 'route': 'codex_cli',
                'settings': {'codex_home': '~/.readbench/codex', 'reasoning_effort': EFFORT}}
    common.write_json(HERE / 'model_settings.json', {READER: settings})
    hashes = {}
    for job in jobs['mechanics'] + jobs['repeats']:
        for p, expected in zip([*job['attachments'], job['target']], job['input_sha256']):
            if common.digest(p) != expected:
                raise RuntimeError('Attachment differs from original freeze: ' + p)
            hashes[p] = expected
    common.write_json(HERE / 'input_hashes.json', hashes)
    catalogue = json.loads((Path.home() / '.codex/models_cache.json').read_text())
    model = next(m for m in catalogue['models'] if m['slug'] == MODEL)
    assert EFFORT in {r['effort'] for r in model['supported_reasoning_levels']}
    common.write_json(HERE / 'model_availability.json', {
        'checked_at': engine.now(), 'catalogue_fetched_at': catalogue.get('fetched_at'),
        'slug': model['slug'], 'display_name': model['display_name'],
        'supported_reasoning_levels': model['supported_reasoning_levels'],
        'cli_version': engine.CodexReader(engine.ReaderSpec.model_validate(settings)).version()})
    names = ['PLAN.md', 'experiment.py', 'test_experiment.py', 'launch.sh', 'preserved.json',
             'jobs.json', 'model_settings.json', 'input_hashes.json', 'model_availability.json']
    common.write_json(HERE / 'frozen.json', {
        'frozen_at': engine.now(), 'model': MODEL, 'reasoning_effort': EFFORT,
        'files': {name: common.digest(HERE / name) for name in names},
        'attempt_cap': 480, 'mechanical_requests': 26, 'unique_scored_requests': 387,
        'logical_scored_records': 396, 'new_calls_before_freeze': 0,
        'execution_concurrency': 1, 'automatic_follow_on_models': []})
    configure()
    engine.verify_freeze()
    state('ready', stage='mechanics', model_calls=0)
    print(json.dumps({'protected_files': len(paths), 'input_files': len(hashes),
                      'mechanical_requests': 26, 'scored_requests': 387, 'logical_records': 396}))


def verify():
    configure()
    engine.verify_freeze()
    for path, expected in read('input_hashes.json').items():
        if common.digest(path) != expected:
            raise RuntimeError('Frozen image changed: ' + path)


def execute():
    verify()
    if read('status.json')['status'] == 'complete':
        print('Comparison complete; no further model calls')
        return
    jobs = read('jobs.json')
    reader = MaxRunner()
    state('running', stage='mechanics', expected_jobs=26)
    mechanical = reader.stage(jobs['mechanics'])
    check = assess(mechanical)
    common.write_json(HERE / 'results/mechanics.json', check)
    if not check['passed']:
        raise RuntimeError('Mechanical checks failed; no scored calls')
    state('running', stage='repeats', expected_jobs=387, logical_condition_records=396)
    records = reader.stage(jobs['repeats'])
    result = promotion(make_frame(engine.expand(records)))
    common.write_json(HERE / 'results/comparison.json', result)
    verify()
    state('complete', joint_conditions_met=result['passed'], failed_conditions=result['failed'])


def progress():
    rows_path = HERE / 'runs' / READER / 'records.jsonl'
    attempts_path = HERE / 'runs' / READER / 'attempts.jsonl'
    rows = common.read_jsonl(rows_path) if rows_path.exists() else []
    attempts = common.read_jsonl(attempts_path) if attempts_path.exists() else []
    finished = [a for a in attempts if a['event'] == 'finished']
    return {'state': read('status.json'), 'records': len(rows), 'valid': sum(r['valid'] for r in rows),
            'stages': dict(Counter(r['stage'] for r in rows)),
            'attempts': sum(a['event'] == 'started' for a in attempts), 'outcomes': len(finished),
            'errors': sum(bool(a['error']) for a in finished),
            'tool_events': sum(bool(a['tool_used']) for a in finished),
            'last_finished': finished[-1]['finished_at'] if finished else None}


def report():
    summary = progress()
    lines = ['# GPT-6.2-Astra Max: original and locally enhanced images', '']
    path = HERE / 'results/comparison.json'
    if path.exists():
        result = read('results/comparison.json')
        if 'comparison' in result:
            delta = result['comparison']['localisation_delta']
            lo, hi = result['comparison']['ci95_descriptive']
            verdict = 'met' if result['passed'] else 'did not meet'
            lines += [f'The fixed local enhancement {verdict} all existing joint practical conditions. '
                      f'Its change in score beyond position was {delta:+.4f}, with a descriptive 95% '
                      f'interval of [{lo:.4f}, {hi:.4f}]. This is exploratory evidence on known images.', '',
                      '| Image condition | Valid records | Score beyond position | Background selection | Hit on visible items |',
                      '|---|---:|---:|---:|---:|']
            for key, label in [('baseline', 'Original'), ('candidate', 'Fixed local enhancement')]:
                row = result['summaries'][key]
                lines += [f"| {label} | {row['valid']}/{row['expected']} | {row['beyond_position_zero']:.4f} | "
                          f"{row['background_selection']:.1%} | {row['visible_hit']:.1%} |"]
            lines += ['', 'Conditions not met: ' + (', '.join(result['failed']) or 'none') + '.', '',
                      'The [complete numerical result](results/comparison.json) records repeats, feature and layer '
                      'summaries, visibility groups and feature omission checks.', '']
            frame = make_frame(engine.expand([r for r in common.read_jsonl(HERE / 'runs' / READER / 'records.jsonl')
                                               if r['stage'] == 'repeats']))
            first = frame[frame['reader_id'].eq('candidate') & frame['eligible'] & frame['repeat'].eq(1)].sort_values('item_id')
            for label, group in [('Background selection', first[first['kind'].eq('background') & first['n_selected'].gt(0)].head(2)),
                                 ('Missed visible item', first[first['expectation'].eq('visible') & first['hit'].eq(0)].head(2))]:
                for row in group.itertuples():
                    lines += [f"{label}, [{row.item_id}]({row.target}): selected {', '.join(row.picks) or 'no cells'}. "
                              f"Retained model description: {row.answer.get('description', '')}", '']
        else:
            lines += ['Valid coverage is incomplete. The joint comparison cannot be interpreted as completed.', '']
    else:
        lines += [f"Current state: {summary['state']['status']}. {summary['state'].get('reason', '')}", '']
    lines += ['Jiajie authorised the additional GPT-6.2-Astra Max run on 21 November 2026. '
              'The requested settings are gpt-6.2-astra and reasoning effort max through the existing subscription CLI. '
              'Original images and frozen CLAHE images use the same original prompt and three fresh repeats. '
              'The design contains 396 condition records from 387 distinct scored requests, preceded by 26 new mechanical checks. '
              'See [the fixed procedure](PLAN.md).', '',
              'The position-adjusted strict-cell score counts abstentions as zero and weights ten features equally. '
              'Intervals use 10,000 resamples with seed 20261102. Background selection concerns eight images in four windows; '
              'it is not a verified false positive rate. Fourteen feature images were reported as visible, fifteen as not visible '
              'and twenty-nine had no reported visibility. Repeats and overlapping views do not add independent archaeological examples. '
              'The historical Astra used xhigh, so comparisons with that run combine model and effort changes. '
              'No result establishes generalisation or isolates the effect of a model upgrade.', '',
              f"Execution currently retains {summary['attempts']} attempts and {summary['outcomes']} durable outcomes, "
              f"with {summary['errors']} service errors and {summary['tool_events']} forbidden tool events. "
              'Raw replies and requested settings are retained in the call ledger. Unreported server identity or effort remains null. '
              'The original historical manifest has a documented website-code difference; the current preservation manifest '
              'records that reconciliation explicitly and protects the current files.', '',
              'This local output awaits Jiajie’s review and does not constitute partner acceptance. '
              'Final checks, when available, are recorded in verification.json.', '']
    (HERE / 'astra62-max-results.md').write_text('\n'.join(lines))


def audit():
    verify()
    summary = progress()
    path = HERE / 'runs' / READER
    records = common.read_jsonl(path / 'records.jsonl') if (path / 'records.jsonl').exists() else []
    ledger = common.read_jsonl(path / 'attempts.jsonl') if (path / 'attempts.jsonl').exists() else []
    starts = {a['attempt_id']: a for a in ledger if a['event'] == 'started'}
    finishes = {a['attempt_id']: a for a in ledger if a['event'] == 'finished'}
    assert len(starts) == sum(a['event'] == 'started' for a in ledger) <= 480
    assert len(finishes) == sum(a['event'] == 'finished' for a in ledger)
    assert starts.keys() == finishes.keys(), 'Unfinished call requires investigation'
    jobs = read('jobs.json')
    all_jobs = jobs['mechanics'] + jobs['repeats']
    by_id = {j['job_id']: j for j in all_jobs}
    assert len({r['job_id'] for r in records}) == len(records)
    for attempt_id, start in starts.items():
        finish = finishes[attempt_id]
        job = by_id[start['job_id']]
        assert start['model'] == MODEL and start['settings']['reasoning_effort'] == EFFORT
        assert start['images_in_order'] == [*job['attachments'], job['target']]
        assert start['input_sha256'] == job['input_sha256'] and start['schema'] == job['schema']
        for key, value in start.items():
            if key != 'event':
                assert finish[key] == value
        if start['attempt_kind'] in {'initial', 'transport_retry'}:
            assert start['prompt'] == job['prompt']
        else:
            previous = finishes[start['retry_of']]
            assert start['attempt_kind'] == 'format_repair'
            assert start['prompt'] == job['prompt'] + '\nPrevious reply:\n' + previous['raw_output'] + '\n' + engine.REPAIR_MESSAGE
    if summary['state']['status'] == 'complete':
        assert len(records) == len(by_id) == 413
        assert {r['job_id'] for r in records} == set(by_id)
        used = [a for r in records for a in r['attempt_ids']]
        assert Counter(used) == Counter({a: 1 for a in starts})
        initial = [a['job_id'] for a in ledger if a['event'] == 'started' and a['attempt_kind'] == 'initial']
        assert initial == [j['job_id'] for j in all_jobs]
        for row in records:
            job = by_id[row['job_id']]
            assert all(row[k] == v for k, v in job.items() if k not in {'prompt', 'schema'})
            final = finishes[row['attempt_ids'][-1]]
            assert not final['tool_used']
            MaxRunner.check_identity(final.get('returned_model_identity'), final.get('returned_reasoning_effort'))
            if job.get('qa_kind') == 'grid':
                answer = engine.first_json_object(final['raw_output'])
                assert row['answer'] == answer and row['valid'] == (answer is not None and engine.Draft202012Validator(job['schema']).is_valid(answer) and not final['error'])
            else:
                parsed = engine.parse_answer(final['raw_output'], job['schema'])
                assert row['valid'] == bool(parsed.valid and not final['error'])
                assert row['answer'] == (parsed.answer.model_dump() if parsed.answer else None)
        scored = [r for r in records if r['stage'] == 'repeats']
        expanded = engine.expand(scored)
        assert Counter(r['condition_id'] for r in expanded) == {'baseline': 198, 'candidate': 198}
        saved = json.dumps(read('results/comparison.json'), sort_keys=True)
        for _ in range(2):
            assert json.dumps(promotion(make_frame(expanded)), sort_keys=True) == saved
        summary['numerical_recomputations_identical'] = 2
    report()
    summary.update(checked_at=engine.now(), protected_files=verify_preserved(),
                   input_files=len(read('input_hashes.json')), protocol_locks_verified=['protocol_1', 'protocol_2'],
                   historical_reconciliation=read('preserved.json')['historical_reconciliation'])
    common.write_json(HERE / 'verification.json', summary)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['prepare', 'run', 'progress', 'verify', 'report', 'audit'])
    action = parser.parse_args().action
    if action == 'prepare':
        prepare()
    elif action == 'progress':
        print(json.dumps(progress(), indent=2))
    elif action == 'verify':
        verify()
        print('Current freeze, historical preservation and both protocol locks verified')
    elif action == 'report':
        report()
    elif action == 'audit':
        audit()
    else:
        with ExitStack() as stack:
            # Hold all diagnostic locks for the run to prevent competing writers.
            locks = sorted(HERE.parent.glob('*/execution.lock'))
            own = HERE / 'execution.lock'
            if own not in locks:
                locks.append(own)
            for p in locks:
                handle = stack.enter_context(p.open('a' if p == own else 'r'))
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    raise SystemExit('Another diagnostic writer is active: ' + str(p))
            configure()
            try:
                execute()
            except Exception as exc:
                state('halted', reason=str(exc), traceback=traceback.format_exc())
                raise
