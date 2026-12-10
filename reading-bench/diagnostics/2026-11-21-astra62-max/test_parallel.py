"""Exercise shared limits, block ordering and stop behaviour without model calls."""

from copy import deepcopy
import json
import threading
import time

import pytest

import parallel
from readbench.readers.base import RawResult


def setup_runner(monkeypatch, tmp_path, invoke):
    settings = parallel.exp.read('model_settings.json')
    (tmp_path / 'model_settings.json').write_text(json.dumps(settings))
    monkeypatch.setattr(parallel.engine, 'HERE', tmp_path)
    monkeypatch.setattr(parallel.engine.CodexReader, 'version', lambda self: 'local test')
    monkeypatch.setattr(parallel.engine, 'invoke', invoke)
    monkeypatch.setattr(parallel, 'verify', lambda: None)
    return parallel.ParallelRunner()


def sample_jobs():
    jobs = parallel.exp.read('jobs.json')['repeats']
    return deepcopy(jobs[:4])


def valid_raw():
    return RawResult(text='{"cells":[],"description":"No supported candidate.","confidence":"low"}', latency_s=.02)


def test_two_calls_overlap_with_serial_blocks_and_persistence(monkeypatch, tmp_path):
    lock, active, maximum = threading.Lock(), 0, 0
    def invoke(*args, **kwargs):
        nonlocal active, maximum
        with lock:
            active += 1
            maximum = max(maximum, active)
        time.sleep(.04)
        with lock:
            active -= 1
        return valid_raw()
    reader = setup_runner(monkeypatch, tmp_path, invoke)
    jobs = sample_jobs()
    records = reader.stage(jobs)
    attempts = parallel.common.read_jsonl(reader.attempt_path)
    starts = [row for row in attempts if row['event'] == 'started']
    assert maximum == 2 and len(records) == len(jobs)
    assert all(r['model'] == parallel.exp.READER for r in records)
    assert all(a['model'] == parallel.exp.MODEL and a['settings']['reasoning_effort'] == 'max' for a in starts)
    assert [row['job_id'] for row in starts] == [job['job_id'] for job in jobs]
    first_block_finished = max(row['finished_at'] for row in attempts
                               if row['event'] == 'finished' and row['job_id'] in {job['job_id'] for job in jobs[:2]})
    assert starts[2]['started_at'] >= first_block_finished
    assert len({row['attempt_id'] for row in starts}) == len(jobs)
    assert len(parallel.common.read_jsonl(reader.record_path)) == len(jobs)


def test_shared_attempt_cap_does_not_start_481(monkeypatch, tmp_path):
    reader = setup_runner(monkeypatch, tmp_path, lambda *a, **k: (time.sleep(.03) or valid_raw()))
    reader.count = 479
    with pytest.raises(RuntimeError, match='budget'):
        reader.stage(sample_jobs()[:2])
    starts = [row for row in parallel.common.read_jsonl(reader.attempt_path) if row['event'] == 'started']
    assert len(starts) == 1 and reader.count == 480


def test_forbidden_tool_drains_inflight_and_stops_next_block(monkeypatch, tmp_path):
    count, lock = 0, threading.Lock()
    def invoke(*args, **kwargs):
        nonlocal count
        with lock:
            count += 1
            own = count
        time.sleep(.04 if own == 1 else .08)
        return RawResult(tool_used=True, tool_events=[{'type':'test_tool'}]) if own == 1 else valid_raw()
    reader = setup_runner(monkeypatch, tmp_path, invoke)
    with pytest.raises(RuntimeError, match='Forbidden tool'):
        reader.stage(sample_jobs())
    attempts = parallel.common.read_jsonl(reader.attempt_path)
    assert sum(row['event'] == 'started' for row in attempts) == 2
    assert sum(row['event'] == 'finished' for row in attempts) == 2
    assert len(parallel.common.read_jsonl(reader.record_path)) == 1


def test_wrong_effort_stops_new_calls_and_retains_outcomes(monkeypatch, tmp_path):
    def invoke(*a, **k):
        time.sleep(.04)
        return RawResult(text='{}', meta={'reasoning_effort': 'xhigh'})
    reader = setup_runner(monkeypatch, tmp_path, invoke)
    with pytest.raises(RuntimeError, match='Max'):
        reader.stage(sample_jobs())
    attempts = parallel.common.read_jsonl(reader.attempt_path)
    assert sum(a['event'] == 'started' for a in attempts) <= 2
    assert sum(a['event'] == 'started' for a in attempts) == sum(a['event'] == 'finished' for a in attempts)
