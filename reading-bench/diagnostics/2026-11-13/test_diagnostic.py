"""Checks for leakage, input geometry, shared calls and promotion safeguards."""

import json
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import box

import runner
from candidates import LAYERS, example_map, request
from common import HERE, ROOT, digest, inputs, read_jsonl
from hydrogen import inspect_events
from images import enhance, quadrant_grid
from readbench.readers.base import RawResult
from readbench.runner import item_prompt
from scoring import make_frame, promotion, summarise, values


def test_examples_have_no_feature_window_or_type_leakage():
    items, keys = inputs()
    mapping = example_map()
    for target_id, roles in mapping.items():
        for role in ['positive', 'modern']:
            example = roles[role]
            if not example:
                continue
            source, target = items[example['item_id']], items[target_id]
            assert box(*source['bounds_bng']).intersection(box(*target['bounds_bng'])).area == 0
            assert keys[target_id]['feature'] is None or keys[target_id]['feature'] != keys[source['item_id']]['feature']
            assert LAYERS[source['layer_id']].kind == LAYERS[target['layer_id']].kind
            if role == 'positive':
                assert keys[source['item_id']]['expectation'] == 'visible'


def test_full_review_has_no_implicit_positive_for_unknown_visibility():
    reviews = read_jsonl(HERE / 'example_review.jsonl')
    assert len(reviews) == len({r['item_id'] for r in reviews}) == 50
    assert all(r['expectation'] == 'visible' for r in reviews if r['positive_eligible'])
    assert all(r['positive_note'] and r['modern_note'] and r['prior_knowledge'] for r in reviews)


def request_fixture():
    items, _ = inputs()
    item = items['item_001']
    original = str(ROOT / item['image'])
    variant = {'original': original, 'contrast': original, 'contrast_applied': False,
               'context': None, 'quadrants': [original]*4}
    return item, variant


def test_missing_examples_and_inapplicable_images_share_identical_requests():
    item, variant = request_fixture()
    empty = {'positive': None, 'modern': None, 'same_source': False}
    rows = [request(item, condition, view, empty, variant) for condition, view in
            [('modern', 'original'), ('positive', 'original'), ('contrast', 'original'),
             ('modern', 'context'), ('modern', 'contrast')]]
    assert len({r['request_sha256'] for r in rows}) == 1


def test_original_prompt_is_exactly_the_historical_v1_template():
    item, variant = request_fixture()
    row = request(item, 'original', 'original', {'positive': None, 'modern': None, 'same_source': False}, variant)
    assert row['prompt'] == item_prompt(item, LAYERS[item['layer_id']])
    assert not row['attachments']


def test_same_source_is_one_attachment_with_two_explanations():
    item, variant = request_fixture()
    source = {'image': variant['original'], 'item_id': 'synthetic', 'cells': ['B2'], 'text': 'Test cue.'}
    row = request(item, 'contrast', 'original', {'positive': source, 'modern': source, 'same_source': True}, variant)
    assert len(row['attachments']) == 1
    assert row['prompt'].count('Attachment 1, example_1.png') == 2
    assert 'not two independent examples' in row['prompt']


def test_valid_black_pixels_are_not_treated_as_missing():
    rgb = np.zeros((32, 32, 3), dtype=np.uint8)
    valid = np.ones((32, 32), dtype=bool)
    valid[0] = False
    out = enhance(rgb, valid, 'band_grey')
    assert np.all(out[0] == 0)
    assert np.all(out[1:] > 0)
    assert np.array_equal(enhance(rgb, valid, 'hillshade'), rgb)


def test_quadrant_content_is_not_reordered_or_cropped():
    rgb = np.zeros((1000, 1000, 3), dtype=np.uint8)
    rgb[:500, :500] = [1, 2, 3]
    rgb[:500, 500:] = [4, 5, 6]
    rgb[500:, :500] = [7, 8, 9]
    rgb[500:, 500:] = [10, 11, 12]
    out = np.asarray(quadrant_grid(rgb, 1, 1))
    assert out.shape == (1080, 1080, 3)
    assert np.array_equal(out[290, 290], [1, 2, 3])
    assert np.array_equal(out[790, 790], [10, 11, 12])
    assert np.array_equal(out[1040, 1040], [255, 255, 255])


def test_identical_requests_never_share_across_stages_or_repeats(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, 'HERE', tmp_path)
    item, variant = request_fixture()
    row = request(item, 'modern', 'original', {'positive': None, 'modern': None, 'same_source': False}, variant)
    requests = {'a': [row], 'b': [{**row, 'presentation': 'context', 'presentation_applied': False}]}
    first = runner.schedule('sol', 'prompts', requests, ['a', 'b'], 3)
    second = runner.schedule('sol', 'images', requests, ['a', 'b'], 3)
    assert len(first) == len(second) == 3
    assert all(set(job['conditions']) == {'a', 'b'} for job in first)
    assert len({r['job_id'] for r in first + second}) == 6
    expanded = runner.expand(first)
    assert all(r['presentation'] == 'context' and not r['presentation_applied'] for r in expanded if r['condition_id'] == 'b')
    assert all(r['presentation'] == 'original' for r in expanded if r['condition_id'] == 'a')


def synthetic_records(candidate='perfect', improve_windows=None):
    items, keys = inputs()
    records = []
    for condition in ['baseline', 'candidate']:
        for repeat in range(1, 4):
            for i, item in items.items():
                if item['kind'] == 'dev':
                    continue
                key = keys[i]
                if item['kind'] == 'background':
                    picks = ['A1']
                    if condition == 'candidate' and (improve_windows is None or item['window_id'] in improve_windows):
                        picks = []
                elif condition == 'candidate' and candidate == 'empty':
                    picks = []
                elif condition == 'candidate':
                    picks = key['key_strict'][:1]
                else:
                    picks = key['key_strict'][:1] if key['expectation'] == 'visible' else ['D1']
                records.append({'item_id': i, 'condition_id': condition, 'repeat': repeat, 'valid': True,
                                'answer': {'cells': [{'cell': p, 'shape': 'unsure'} for p in picks]},
                                'error': None, 'tool_used': False})
    return records


def test_empty_answers_cannot_pass_the_visible_hit_constraint():
    result = promotion(make_frame(synthetic_records('empty')))
    assert not result['passed']
    assert not result['checks']['visible_hit_does_not_fall']


def test_missing_or_duplicated_items_cannot_be_hidden_by_averages():
    records = synthetic_records()
    assert not promotion(make_frame(records[:-1]))['passed']
    assert not promotion(make_frame(records + [records[-1]]))['passed']


def test_improvement_in_only_one_background_window_cannot_promote():
    items, _ = inputs()
    window = next(i['window_id'] for i in items.values() if i['kind'] == 'background')
    result = promotion(make_frame(synthetic_records(improve_windows={window})))
    assert not result['checks']['two_background_windows_improve']
    assert result['checks']['background_reduction_at_least_1_of_24']


def test_all_abstentions_have_zero_position_adjusted_score():
    records = synthetic_records('empty')
    for r in records:
        r['answer']['cells'] = []
    frame = make_frame(records)
    assert np.all(values(frame, 'candidate').to_numpy() == 0)
    assert not promotion(frame)['passed']


def test_joint_improvement_can_pass_and_is_serialisable():
    result = promotion(make_frame(synthetic_records()))
    assert result['passed']
    json.dumps(result, allow_nan=False)


def fixture_runner(tmp_path, monkeypatch, responses):
    monkeypatch.setattr(runner, 'HERE', tmp_path)
    spec = {'id': 'test_sol', 'route': 'codex_cli', 'model': 'gpt-6.1-sol',
            'settings': {'reasoning_effort': 'xhigh', 'codex_home': '~/.readbench/codex'}}
    (tmp_path / 'model_settings.json').write_text(json.dumps({'sol': spec}))
    monkeypatch.setattr(runner.CodexReader, 'version', lambda self: 'test CLI')
    iterator = iter(responses)
    monkeypatch.setattr(runner, 'invoke', lambda *a, **kw: next(iterator))
    monkeypatch.setattr(runner.time, 'sleep', lambda seconds: None)
    image = tmp_path / 'image.png'
    image.write_bytes(b'synthetic input')
    job = {'job_id': 'job', 'stage': 'test', 'item_id': 'item_001', 'repeat': 1,
           'conditions': ['test'], 'prompt': 'test', 'target': str(image), 'attachments': [],
           'input_sha256': [digest(image)], 'schema': json.loads((ROOT / 'config/prompts/locate_describe_v1.schema.json').read_text())}
    return runner.Runner('sol'), job


def test_tool_use_is_durable_and_prohibits_restart(tmp_path, monkeypatch):
    reader, job = fixture_runner(tmp_path, monkeypatch, [RawResult(tool_used=True, tool_events=[{'tool': 'command'}])])
    with pytest.raises(RuntimeError, match='Forbidden tool'):
        reader.run_job(job)
    events = read_jsonl(reader.attempt_path)
    assert events[-1]['tool_used'] is True
    with pytest.raises(RuntimeError, match='previously attempted'):
        runner.Runner('sol')


def test_transport_retries_and_budget_are_counted(tmp_path, monkeypatch):
    answer = '{"cells": [], "description": "Grass.", "confidence": "low"}'
    reader, job = fixture_runner(tmp_path, monkeypatch, [RawResult(error='timeout', meta={'retryable': True}),
                                                      RawResult(error='timeout', meta={'retryable': True}), RawResult(text=answer)])
    result = reader.run_job(job)
    assert result['valid'] and len(result['attempt_ids']) == reader.count == 3
    reader.count = 1250
    with pytest.raises(RuntimeError, match='budget'):
        reader.call(job, job['prompt'], job['schema'], 'test')


def test_hydrogen_requires_every_image_and_forbids_other_files(tmp_path):
    paths = [tmp_path/'example_1.png', tmp_path/'image.png']
    def event(path):
        return {'event': 'step_update', 'step_update': {'step_type': 'tool', 'tool_name': 'read_file',
                'state': 'DONE', 'tool_info': {'parameters': {'Path': str(path)}}}}
    prefix = [{'event': 'init', 'init': {'model': 'gemini-4-hydrogen-xhigh'}}]
    suffix = [{'event': 'result', 'result': {'status': 'SUCCESS', 'response': '{}'}}]
    def inspect(middle):
        raw = RawResult(text='\n'.join(json.dumps(x) for x in prefix + middle + suffix))
        return inspect_events(raw, paths, {}, tmp_path, 'gemini-4-hydrogen-xhigh')
    assert inspect([event(paths[0]), event(paths[1])]).error is None
    assert inspect([event(paths[1])]).error
    assert inspect([event(paths[1]), event(paths[0])]).error
    assert inspect([event(tmp_path/'secret.txt')]).tool_used


def test_report_renders_retained_comparison_and_failure_records(tmp_path, monkeypatch):
    import report
    monkeypatch.setattr(report, 'HERE', tmp_path)
    for name in ['example_audit.json', 'input_audit.json']:
        (tmp_path/name).write_bytes((HERE/name).read_bytes())
    records = synthetic_records('empty')
    result = promotion(make_frame(records))
    (tmp_path/'results').mkdir()
    (tmp_path/'results/sol_repeats.json').write_text(json.dumps(result))
    folder = tmp_path/'runs/sol'
    folder.mkdir(parents=True)
    items, _ = inputs()
    for row in records:
        row.update(stage='repeats', conditions=[row['condition_id']], target=str(ROOT/items[row['item_id']]['image']))
    (folder/'records.jsonl').write_text('\n'.join(json.dumps(r) for r in records)+'\n')
    report.generate()
    text = (tmp_path/'diagnostic-results.md').read_text()
    assert 'the continuation conditions failed' in text
    assert 'Missed visible item' in text
    assert '7 sources met the fixed positive example rule' in text
    assert 'awaiting visual confirmation' in text
