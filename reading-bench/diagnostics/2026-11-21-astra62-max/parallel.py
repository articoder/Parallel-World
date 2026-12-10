"""Prepared two-request coordinator; execution requires a dated approved amendment."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import threading
import time
import uuid

import experiment as exp

engine, common, HERE = exp.engine, exp.common, exp.HERE


class ParallelRunner(engine.Runner):
    def __init__(self):
        super().__init__(exp.READER)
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
            if raw.meta.get('reasoning_effort') and raw.meta['reasoning_effort'] != exp.EFFORT:
                self.stopped.set()
                raise RuntimeError('Returned reasoning effort differs from Max')
        if raw.error and any(token in raw.error.lower() for token in
                             ['model is not supported', 'unsupported model', 'model_not_found',
                              'does not exist', 'not available for', 'invalid model']):
            self.stopped.set()
            raise RuntimeError('Requested model unavailable: ' + raw.error)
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
                      'run_id': str(uuid.uuid4()), 'model': exp.READER, 'finished_at': engine.now(),
                      'answer': answer, 'valid': bool(valid and not raw.error), 'violations': violations,
                      'error': raw.error, 'tool_used': False, 'attempt_ids': attempt_ids, 'latency_s': elapsed,
                      'execution_mode': 'two concurrent requests within one target block'}
            if job.get('qa_kind') == 'grid':
                record['correct'] = bool(record['valid'] and answer['cell'] == job['expected_cell'])
            with self.guard:
                engine.append_record(self.record_path, record)
                self.existing[job['job_id']] = record
                self.records.append(record)
                print(f"astra62_max parallel {job['item_id']} repeat={job['repeat']} "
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
    exp.verify()
    frozen = exp.read('parallel-frozen.json')
    for name, expected in frozen['files'].items():
        if common.digest(HERE / name) != expected:
            raise RuntimeError('Parallel amendment changed: ' + name)
    for name, row in frozen['serial_prefixes'].items():
        with (HERE / name).open('rb') as stream:
            if sha256(stream.read(row['bytes'])).hexdigest() != row['sha256']:
                raise RuntimeError('Serial byte prefix changed: ' + name)


def execute():
    verify()
    jobs = exp.read('jobs.json')
    reader = ParallelRunner()
    assert exp.assess([reader.existing[j['job_id']] for j in jobs['mechanics']])['passed']
    exp.state('running', stage='repeats', concurrency=2, expected_jobs=387,
              logical_condition_records=396, serial_boundary='serial-boundary.json')
    records = reader.stage(jobs['repeats'])
    result = exp.promotion(exp.make_frame(engine.expand(records)))
    common.write_json(HERE / 'results/comparison.json', result)
    verify()
    exp.state('complete', concurrency=2, joint_conditions_met=result['passed'],
              failed_conditions=result['failed'])


def audit():
    verify()
    ledger = common.read_jsonl(HERE / 'runs' / exp.READER / 'attempts.jsonl')
    active = {}
    peak = 0
    for row in ledger:
        if row['event'] == 'started':
            job = next(j for stage in exp.read('jobs.json').values() for j in stage if j['job_id'] == row['job_id'])
            block = (job['item_id'], job['repeat'])
            assert not active or set(active.values()) == {block}
            active[row['attempt_id']] = block
            peak = max(peak, len(active))
            assert len(active) <= 2
        elif row['event'] == 'finished':
            del active[row['attempt_id']]
    assert not active
    exp.audit()
    saved = exp.read('verification.json')
    saved.update(maximum_observed_concurrency=peak, target_block_isolation_verified=True,
                 serial_byte_prefixes_unchanged=True)
    common.write_json(HERE / 'verification.json', saved)


if __name__ == '__main__':
    import argparse
    import fcntl
    import traceback
    from contextlib import ExitStack
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['run', 'verify', 'audit'])
    action = parser.parse_args().action
    if action == 'verify':
        verify()
    elif action == 'audit':
        audit()
    else:
        with ExitStack() as stack:
            for p in sorted(HERE.parent.glob('*/execution.lock')):
                h = stack.enter_context(p.open('r'))
                fcntl.flock(h, fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                execute()
            except Exception as exc:
                exp.state('halted', concurrency=2, reason=str(exc), traceback=traceback.format_exc())
                raise
