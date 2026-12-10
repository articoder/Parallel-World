"""Check Max identity handling and durable stops without model calls."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import experiment as exp
from readbench.readers.base import RawResult


@pytest.mark.parametrize('model,effort,accepted', [
    (None, None, True), (exp.MODEL, 'max', True),
    ('gpt-6-astra', 'max', False), (exp.MODEL, 'xhigh', False)])
def test_requested_identity_is_checked(model, effort, accepted):
    if accepted:
        exp.MaxRunner.check_identity(model, effort)
    else:
        with pytest.raises(RuntimeError):
            exp.MaxRunner.check_identity(model, effort)


@pytest.mark.parametrize('raw,message', [
    (RawResult(text='{}', tool_used=True), 'Forbidden tool'),
    (RawResult(text='{}', meta={'reasoning_effort': 'xhigh'}), 'Returned effort'),
    (RawResult(error='This model is not supported'), 'unavailable')])
def test_stop_keeps_raw_outcome(monkeypatch, tmp_path, raw, message):
    image = tmp_path / 'image.png'
    image.write_bytes(b'fixed input')
    runner = exp.MaxRunner.__new__(exp.MaxRunner)
    runner.model = exp.READER
    runner.count, runner.elapsed = 0, 0
    runner.spec = SimpleNamespace(model=exp.MODEL, settings={'reasoning_effort': 'max'})
    runner.reader, runner.version = object(), 'mock CLI'
    runner.attempt_path = tmp_path / 'attempts.jsonl'
    job = {'target': str(image), 'attachments': [], 'input_sha256': [exp.common.digest(image)],
           'job_id': 'one', 'stage': 'mechanics'}
    monkeypatch.setattr(exp.engine, 'invoke', lambda *a, **k: raw)
    with pytest.raises(RuntimeError, match=message):
        runner.call(job, 'fixed prompt', {}, 'initial')
    ledger = exp.common.read_jsonl(runner.attempt_path)
    assert [r['event'] for r in ledger] == ['started', 'finished']
    assert ledger[1]['raw_output'] == raw.text and runner.count == 1


def test_frozen_jobs_reuse_previous_inputs():
    old = json.loads((exp.PREVIOUS / 'jobs.json').read_text())
    new = exp.read('jobs.json')
    for stage in ['mechanics', 'repeats']:
        assert len(old[stage]) == len(new[stage])
        for left, right in zip(old[stage], new[stage]):
            assert {k: v for k, v in left.items() if k not in {'model', 'job_id'}} == {
                k: v for k, v in right.items() if k not in {'model', 'job_id'}}
            assert right['model'] == exp.READER
            assert right['job_id'] != left['job_id']
    assert sum(len(r['conditions']) for r in new['repeats']) == 396
    assert sum(len(r['conditions']) > 1 for r in new['repeats']) == 9
