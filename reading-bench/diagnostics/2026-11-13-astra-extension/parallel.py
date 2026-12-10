"""Two concurrent requests per frozen target block, with one durable coordinator."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, UTC
import fcntl
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import threading
import time
import traceback
import uuid

import extension as ext

engine, common, HERE = ext.engine, ext.common, ext.HERE


class ParallelRunner(engine.Runner):
    def __init__(self):
        super().__init__('astra')
        self.guard = threading.RLock()
        self.stopped = threading.Event()
        self.started_events = {}

    def call(self, job, prompt, schema, kind, previous=None):
        paths = [*job['attachments'], job['target']]
        if [common.digest(path) for path in paths] != job['input_sha256']:
            raise RuntimeError('Input changed before parallel call')
        with self.guard:
            if self.stopped.is_set():
                raise RuntimeError('New calls stopped after an earlier worker failure')
            self.budget()
            attempt_id = str(uuid.uuid4())
            start = {'event': 'started', 'attempt_id': attempt_id, 'job_id': job['job_id'],
                     'stage': job['stage'], 'started_at': engine.now(), 'attempt_kind': kind,
                     'retry_of': previous, 'model': self.spec.model, 'settings': self.spec.settings,
                     'cli_version': self.version, 'prompt': prompt, 'schema': schema,
                     'images_in_order': paths, 'input_sha256': job['input_sha256'],
                     'execution_mode': 'two concurrent requests within one target block',
                     'block': {'item_id': job['item_id'], 'repeat': job['repeat']}}
            engine.append_record(self.attempt_path, start)
            self.count += 1
            self.started_events[job['job_id']].set()
        raw = engine.invoke(self.reader, Path(job['target']), prompt, schema,
                            examples=[Path(path) for path in job['attachments']])
        with self.guard:
            self.elapsed += raw.latency_s
            engine.append_record(self.attempt_path, {
                **start, 'event': 'finished', 'finished_at': engine.now(), 'raw_output': raw.text,
                'error': raw.error, 'latency_s': raw.latency_s, 'tool_used': raw.tool_used,
                'tool_events': raw.tool_events, 'meta': raw.meta,
                'returned_model_identity': raw.meta.get('model'),
                'returned_reasoning_effort': raw.meta.get('reasoning_effort')})
            if raw.tool_used:
                self.stopped.set()
                raise RuntimeError('Forbidden tool use; no new calls; retain the other in-flight outcome')
            if raw.meta.get('model') and raw.meta['model'] != self.spec.model:
                self.stopped.set()
                raise RuntimeError('Returned model identity differs from the requested model')
            if raw.meta.get('reasoning_effort') and raw.meta['reasoning_effort'] != 'xhigh':
                self.stopped.set()
                raise RuntimeError('Returned reasoning effort differs from xhigh')
        return raw, attempt_id

    def wait_before_retry(self, job, attempt_id, limited):
        delay = 300 if limited else 10
        stage = job['stage']
        with self.guard:
            used = self.wait_by_stage.get(stage, 0)
            if limited and used + delay > 7200:
                raise RuntimeError('Stage rate-limit waiting budget reached')
            self.wait_by_stage[stage] = used + delay
        started = time.monotonic()
        stopped = self.stopped.wait(delay)
        actual = min(delay, time.monotonic() - started)
        with self.guard:
            self.wait_by_stage[stage] -= delay - actual
            self.elapsed += actual
            engine.append_record(self.attempt_path, {
                'event': 'wait', 'attempt_id': attempt_id, 'stage': stage,
                'wait_s': actual, 'scheduled_wait_s': delay, 'finished_at': engine.now()})
        if stopped:
            raise RuntimeError('Retry cancelled after another worker stopped the model')

    def run_job(self, job):
        try:
            if job['job_id'] in self.existing:
                return self.existing[job['job_id']]
            attempt_ids, elapsed, previous = [], 0, None
            for retry in range(3):
                raw, previous = self.call(job, job['prompt'], job['schema'],
                                          'initial' if retry == 0 else 'transport_retry', previous)
                attempt_ids.append(previous)
                elapsed += raw.latency_s
                if not raw.error:
                    break
                error = raw.error.lower()
                if any(token in error for token in ['unauthorised', 'unauthorized', 'authentication',
                                                    'sign in', 'permission denied']):
                    raise RuntimeError('Authentication or authorisation failed: ' + raw.error)
                limited = any(token in error for token in ['rate limit', 'quota', '429', 'resource_exhausted'])
                retryable = raw.meta.get('retryable') or limited or any(token in error for token in
                    ['timeout', 'timed out', 'connection', 'temporarily unavailable', '503', '502', 'stream disconnected'])
                if retry == 2 or not retryable:
                    break
                self.wait_before_retry(job, previous, limited)

            def parse(text):
                if job.get('qa_kind') == 'grid':
                    answer = engine.first_json_object(text)
                    return answer, answer is not None and engine.Draft202012Validator(job['schema']).is_valid(answer), []
                result = engine.parse_answer(text, job['schema'])
                return result.answer.model_dump() if result.answer else None, result.valid, result.violations

            answer, valid, violations = parse(raw.text)
            if not raw.error and not valid:
                prompt = job['prompt'] + '\nPrevious reply:\n' + raw.text + '\n' + engine.REPAIR_MESSAGE
                raw, previous = self.call(job, prompt, job['schema'], 'format_repair', previous)
                attempt_ids.append(previous)
                elapsed += raw.latency_s
                answer, valid, violations = parse(raw.text)
            record = {**{key: value for key, value in job.items() if key not in {'schema', 'prompt'}},
                      'run_id': str(uuid.uuid4()), 'model': 'astra', 'finished_at': engine.now(),
                      'answer': answer, 'valid': bool(valid and not raw.error), 'violations': violations,
                      'error': raw.error, 'tool_used': False, 'attempt_ids': attempt_ids, 'latency_s': elapsed,
                      'execution_mode': 'two concurrent requests within one target block'}
            if job.get('qa_kind') == 'grid':
                record['correct'] = bool(record['valid'] and answer['cell'] == job['expected_cell'])
            with self.guard:
                engine.append_record(self.record_path, record)
                self.existing[job['job_id']] = record
                self.records.append(record)
                print(f"astra parallel {job['item_id']} repeat={job['repeat']} "
                      f"conditions={','.join(job['conditions'])} valid={record['valid']} attempts={self.count}", flush=True)
            return record
        except Exception:
            self.stopped.set()
            raise
        finally:
            self.started_events[job['job_id']].set()

    def stage(self, jobs):
        verify()
        with ThreadPoolExecutor(max_workers=2) as pool:
            for _, block in groupby(jobs, key=lambda job: (job['repeat'], job['item_id'])):
                pending = [job for job in block if job['job_id'] not in self.existing]
                assert len(pending) <= 2
                futures = []
                for job in pending:
                    if self.stopped.is_set():
                        break
                    self.started_events[job['job_id']] = threading.Event()
                    futures.append(pool.submit(self.run_job, job))
                    self.started_events[job['job_id']].wait()
                errors = []
                for future in futures:
                    try:
                        future.result()
                    except Exception as exc:
                        errors.append(exc)
                if errors:
                    raise errors[0]
                if self.stopped.is_set():
                    raise RuntimeError('Parallel model execution stopped')
        verify()
        return [self.existing[job['job_id']] for job in jobs]


def verify():
    ext.configure()
    engine.verify_freeze()
    for path, expected in ext.read('parallel-frozen.json')['files'].items():
        if common.digest(HERE / path) != expected:
            raise RuntimeError('Parallel amendment file changed: ' + path)
    for name, row in ext.read('serial-prefix.json').items():
        with (HERE / name).open('rb') as stream:
            if sha256(stream.read(row['bytes'])).hexdigest() != row['sha256']:
                raise RuntimeError('Preserved serial records changed: ' + name)


def prepare():
    ext.configure()
    engine.verify_freeze()
    if (HERE / 'parallel-frozen.json').exists():
        raise RuntimeError('Parallel amendment already frozen')
    boundary = ext.read('serial-boundary.json')
    assert boundary['no_cli_child_process'] and boundary['all_attempts_have_durable_outcomes_and_records']
    prefixes = {}
    for name in ['runs/astra/attempts.jsonl', 'runs/astra/records.jsonl']:
        data = (HERE / name).read_bytes()
        prefixes[name] = {'bytes': len(data), 'sha256': sha256(data).hexdigest()}
    common.write_json(HERE / 'serial-prefix.json', prefixes)
    paths = ['PARALLEL-ADDENDUM.md', 'parallel.py', 'test_parallel.py', 'launch-parallel.sh',
             'switch_boundary.py', 'serial-boundary.json', 'serial-prefix.json']
    common.write_json(HERE / 'parallel-frozen.json', {
        'frozen_at': engine.now(), 'maximum_concurrent_calls': 2,
        'files': {name: common.digest(HERE / name) for name in paths},
        'attempt_cap_unchanged': 480, 'original_frozen_manifest_sha256': common.digest(HERE / 'frozen.json')})
    verify()
    ext.state('ready for parallel continuation', model='astra', serial_records=boundary['logical_records'])
    print('Parallel amendment frozen; serial byte prefixes preserved')


def execute():
    verify()
    jobs = ext.read('jobs.json')
    reader = ParallelRunner()
    mechanical = [reader.existing[job['job_id']] for job in jobs['mechanics']]
    assert ext.assess(mechanical)['passed']
    pending = [job for job in jobs['repeats'] if job['job_id'] not in reader.existing]
    if not (HERE / 'parallel-start.json').exists():
        common.write_json(HERE / 'parallel-start.json', {
            'started_at': engine.now(), 'already_completed': len(reader.records),
            'already_attempted': reader.count, 'pending_scored_jobs': len(pending),
            'first_pending': {key: pending[0][key] for key in ['item_id', 'repeat', 'conditions', 'job_id']} if pending else None})
    ext.state('running', model='astra', stage='repeats', concurrency=2,
              expected_jobs=387, logical_records=396, serial_boundary='serial-boundary.json')
    records = reader.stage(jobs['repeats'])
    result = ext.promotion(ext.make_frame(engine.expand(records)))
    common.write_json(HERE / 'results/comparison.json', result)
    verify()
    ext.state('complete', model='astra', concurrency=2, joint_conditions_met=result['passed'],
              failed_conditions=result['failed'], follow_on_models=[],
              reason='Separately authorised Astra comparison finished; serial and parallel records retained')


def report():
    ext.report()
    boundary = ext.read('serial-boundary.json')
    last = boundary['last_record']
    p = HERE / 'astra-results.md'
    text = p.read_text()
    note = (f"On 13 November 2026, Jiajie separately authorised two concurrent calls within each target and repeat. "
            f"The switch preserved {boundary['logical_records']} completed serial records and all corresponding "
            f"attempts. The last serial record was {last['item_id']}, repeat {last['repeat']}, "
            f"condition {', '.join(last['conditions'])}. The coordinator was stopped only after all its calls "
            'had durable outcomes and no CLI child remained. Subsequent target blocks retained their frozen '
            'order and used at most two calls at once, with one shared attempt budget and serialised writes. '
            'Both conditions completed before the next target began. The service’s arrival order and throughput '
            'were not independently verified. See [the execution amendment](PARALLEL-ADDENDUM.md), '
            '[the exact switch boundary](serial-boundary.json) and [the first pending block](parallel-start.json).\n\n')
    text = text.replace('Jiajie authorised this extension on 13 November 2026', note + 'Jiajie authorised this extension on 13 November 2026')
    p.write_text(text)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['prepare', 'run', 'verify', 'report'])
    action = parser.parse_args().action
    if action == 'prepare':
        prepare()
    elif action == 'verify':
        verify()
        print('Both freezes and preserved serial prefixes verified')
    elif action == 'report':
        report()
    else:
        with (HERE / 'execution.lock').open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise SystemExit('Another Astra coordinator is active')
            try:
                execute()
            except Exception as exc:
                ext.state('halted', model='astra', concurrency=2, reason=str(exc), traceback=traceback.format_exc())
                raise
