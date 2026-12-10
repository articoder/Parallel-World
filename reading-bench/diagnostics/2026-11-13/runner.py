"""Isolated, resumable diagnostic calls with durable attempts and fixed budgets."""

from datetime import datetime, UTC
import json
import os
from pathlib import Path
import time
import uuid

import numpy as np
from jsonschema import Draft202012Validator

from common import HERE, ROOT, digest, read_jsonl, verify_protected, write_json
from readbench.answer import REPAIR_MESSAGE, first_json_object, parse_answer
from readbench.config import ReaderSpec
from readbench.readers.codex_cli import CodexReader
from readbench.runner import append_record, invoke, snapshot_hash

CAPS = {'sol': 1250, 'astra': 480, 'hydrogen': 480}


def now():
    return datetime.now(UTC).isoformat()


def verify_freeze():
    frozen = json.loads((HERE / 'frozen.json').read_text())
    for path, expected in frozen['files'].items():
        if digest(HERE / path) != expected:
            raise RuntimeError('Frozen diagnostic input changed: ' + path)
    verify_protected()
    return frozen


class Runner:
    def __init__(self, model):
        self.model = model
        self.folder = HERE / 'runs' / model
        self.folder.mkdir(parents=True, exist_ok=True)
        self.attempt_path = self.folder / 'attempts.jsonl'
        self.record_path = self.folder / 'records.jsonl'
        self.attempts = read_jsonl(self.attempt_path) if self.attempt_path.exists() else []
        self.records = read_jsonl(self.record_path) if self.record_path.exists() else []
        self.existing = {r['job_id']: r for r in self.records}
        starts = {a['attempt_id'] for a in self.attempts if a['event'] == 'started'}
        finishes = {a['attempt_id'] for a in self.attempts if a['event'] == 'finished'}
        if starts != finishes:
            raise RuntimeError('Unfinished call has no durable outcome; inspect before continuation')
        if any(a.get('tool_used') for a in self.attempts):
            raise RuntimeError('This model previously attempted a forbidden tool; do not restart it')
        self.count = len(starts)
        self.elapsed = sum(a.get('latency_s', 0) for a in self.attempts if a['event'] == 'finished')
        self.elapsed += sum(a.get('wait_s', 0) for a in self.attempts if a['event'] == 'wait')
        self.wait_by_stage = {}
        for a in self.attempts:
            self.wait_by_stage[a['stage']] = self.wait_by_stage.get(a['stage'], 0) + a.get('wait_s', 0)
        specs = json.loads((HERE / 'model_settings.json').read_text())
        self.spec = ReaderSpec.model_validate(specs[model])
        if model == 'hydrogen':
            from hydrogen import HydrogenReader
            self.reader = HydrogenReader(self.spec)
        else:
            self.reader = CodexReader(self.spec)
        self.version = self.reader.version()

    def budget(self):
        if self.count >= CAPS[self.model]:
            raise RuntimeError('Model attempt budget reached')
        if self.model == 'sol' and self.elapsed >= 12*3600:
            raise RuntimeError('Sol cumulative execution budget reached')

    def call(self, job, prompt, schema, attempt_kind, previous=None):
        self.budget()
        paths = [*job['attachments'], job['target']]
        if [digest(p) for p in paths] != job['input_sha256']:
            raise RuntimeError('Input changed before call')
        attempt_id = str(uuid.uuid4())
        start = {'event': 'started', 'attempt_id': attempt_id, 'job_id': job['job_id'],
                 'stage': job['stage'], 'started_at': now(), 'attempt_kind': attempt_kind,
                 'retry_of': previous, 'model': self.spec.model, 'settings': self.spec.settings,
                 'cli_version': self.version, 'prompt': prompt, 'schema': schema,
                 'images_in_order': paths, 'input_sha256': job['input_sha256']}
        append_record(self.attempt_path, start)
        self.count += 1
        raw = invoke(self.reader, Path(job['target']), prompt, schema,
                     examples=[Path(p) for p in job['attachments']])
        self.elapsed += raw.latency_s
        finished = {**start, 'event': 'finished', 'finished_at': now(), 'raw_output': raw.text,
                    'error': raw.error, 'latency_s': raw.latency_s, 'tool_used': raw.tool_used,
                    'tool_events': raw.tool_events, 'meta': raw.meta,
                    'returned_model_identity': raw.meta.get('model'),
                    'returned_reasoning_effort': raw.meta.get('reasoning_effort')}
        append_record(self.attempt_path, finished)
        if raw.tool_used:
            raise RuntimeError('Forbidden tool use; this model is stopped and its attempt retained')
        returned = raw.meta.get('model')
        if returned and returned != self.spec.model:
            raise RuntimeError('Returned model identity differs from the requested model')
        effort = raw.meta.get('reasoning_effort')
        if effort and effort != 'xhigh':
            raise RuntimeError('Returned reasoning effort differs from the requested setting')
        return raw, attempt_id

    def run_job(self, job):
        if job['job_id'] in self.existing:
            return self.existing[job['job_id']]
        schema = job['schema']
        grid = job.get('qa_kind') == 'grid'
        attempt_ids = []
        elapsed = 0
        prompt = job['prompt']
        previous = None
        for retry in range(3):
            raw, previous = self.call(job, prompt, schema, 'initial' if retry == 0 else 'transport_retry', previous)
            attempt_ids.append(previous)
            elapsed += raw.latency_s
            if not raw.error:
                break
            error = raw.error.lower()
            if any(token in error for token in ['unauthorised', 'unauthorized', 'authentication', 'sign in', 'permission denied']):
                raise RuntimeError('Authentication or authorisation failed: ' + raw.error)
            limited = any(token in error for token in ['rate limit', 'quota', '429', 'resource_exhausted'])
            retryable = raw.meta.get('retryable') or limited or any(token in error for token in
                ['timeout', 'timed out', 'connection', 'temporarily unavailable', '503', '502', 'stream disconnected'])
            if retry == 2 or not retryable:
                break
            delay = 300 if limited else 10
            used = self.wait_by_stage.get(job['stage'], 0)
            if limited and used + delay > 7200:
                raise RuntimeError('Stage rate-limit waiting budget reached')
            append_record(self.attempt_path, {'event': 'wait', 'attempt_id': previous,
                          'stage': job['stage'], 'wait_s': delay, 'started_at': now()})
            for _ in range(delay // 10):
                time.sleep(10)
            self.elapsed += delay
            self.wait_by_stage[job['stage']] = used + delay

        def parse(text):
            if grid:
                answer = first_json_object(text)
                return answer, answer is not None and Draft202012Validator(schema).is_valid(answer), []
            result = parse_answer(text, schema)
            return result.answer.model_dump() if result.answer else None, result.valid, result.violations

        answer, valid, violations = parse(raw.text)
        if not raw.error and not valid:
            prompt = job['prompt'] + '\nPrevious reply:\n' + raw.text + '\n' + REPAIR_MESSAGE
            raw, previous = self.call(job, prompt, schema, 'format_repair', previous)
            attempt_ids.append(previous)
            elapsed += raw.latency_s
            answer, valid, violations = parse(raw.text)
        record = {**{k: v for k, v in job.items() if k not in {'schema', 'prompt'}},
                  'run_id': str(uuid.uuid4()), 'model': self.model, 'finished_at': now(),
                  'answer': answer, 'valid': bool(valid and not raw.error), 'violations': violations,
                  'error': raw.error, 'tool_used': False, 'attempt_ids': attempt_ids, 'latency_s': elapsed}
        if grid:
            record['correct'] = bool(record['valid'] and answer['cell'] == job['expected_cell'])
        append_record(self.record_path, record)
        self.existing[job['job_id']] = record
        self.records.append(record)
        print(f"{self.model} {job['stage']} {job['item_id']} repeat={job['repeat']} "
              f"conditions={','.join(job['conditions'])} valid={record['valid']} attempts={self.count}", flush=True)
        return record

    def stage(self, jobs):
        verify_freeze()
        for job in jobs:
            self.run_job(job)
        verify_protected()
        return [self.existing[job['job_id']] for job in jobs]


def schedule(model, stage, requests, conditions, repeats):
    """Block randomise and share only identical same-item, same-repeat requests."""
    schema = json.loads((ROOT / 'config/prompts/locate_describe_v1.schema.json').read_text())
    by_item = {}
    for condition, rows in requests.items():
        for row in rows:
            by_item.setdefault(row['item_id'], {})[condition] = row
    blocks = order_blocks(sorted(by_item), len(conditions), repeats)
    saved = HERE / 'order_templates.json'
    if saved.exists() and json.loads(saved.read_text())[stage] != blocks:
        raise RuntimeError('Call order differs from its frozen template')
    jobs = []
    for block in blocks:
        repeat, item_id = block['repeat'], block['item_id']
        shared = {}
        for index in block['condition_indices']:
            condition = conditions[index]
            row = by_item[item_id][condition]
            h = row['request_sha256']
            metadata = {key: row[key] for key in ['condition', 'presentation', 'positive_source',
                                                  'modern_source', 'presentation_applied'] if key in row}
            if h in shared:
                shared[h]['conditions'].append(str(condition))
                shared[h]['condition_inputs'][str(condition)] = metadata
                continue
            job = {**row, 'stage': stage, 'model': model, 'repeat': repeat,
                   'conditions': [str(condition)], 'condition_inputs': {str(condition): metadata}, 'schema': schema}
            job['job_id'] = snapshot_hash([model, stage, str(item_id), repeat, h])
            shared[h] = job
            jobs.append(job)
    return jobs


def order_blocks(item_ids, n_conditions, repeats):
    rng = np.random.default_rng(20261113)
    result = []
    for repeat in range(1, repeats+1):
        for item_id in rng.permutation(sorted(item_ids)):
            result.append({'repeat': repeat, 'item_id': str(item_id),
                           'condition_indices': [int(x) for x in rng.permutation(n_conditions)]})
    return result


def expand(records):
    return [{**row, **row.get('condition_inputs', {}).get(condition, {}), 'condition_id': condition}
            for row in records for condition in row['conditions']]


def costs(requests):
    return {condition: {'images': sum(len(r['attachments'])+1 for r in rows)/len(rows),
                        'prompt_chars': sum(len(r['prompt']) for r in rows)/len(rows)}
            for condition, rows in requests.items()}
