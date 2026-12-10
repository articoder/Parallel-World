"""Check the extension's path isolation and exact reuse without model calls."""

import json

import extension


def test_runner_writes_only_to_extension(monkeypatch, tmp_path):
    old_directory = extension.common.HERE
    target = tmp_path / 'astra-extension'
    target.mkdir()
    settings = json.loads((extension.ORIGINAL / 'model_settings.json').read_text())
    (target / 'model_settings.json').write_text(json.dumps({'astra': settings['astra']}))
    monkeypatch.setattr(extension, 'HERE', target)
    monkeypatch.setattr(extension.engine, 'HERE', old_directory)
    monkeypatch.setattr(extension.engine, 'verify_protected', extension.common.verify_protected)
    monkeypatch.setattr(extension.engine.CodexReader, 'version', lambda self: 'test without CLI')
    extension.configure()
    reader = extension.engine.Runner('astra')
    assert reader.folder == target / 'runs/astra'
    assert extension.common.HERE == old_directory
    assert reader.spec.model == 'gpt-6-astra'
    assert reader.spec.settings['reasoning_effort'] == 'xhigh'
    assert extension.engine.CAPS['astra'] == 480


def test_exact_inputs_and_only_inapplicable_images_shared():
    source = json.loads((extension.ORIGINAL / 'requests.json').read_text())
    requests = {name: [row for row in source if row['condition'] == 'original' and row['presentation'] == view]
                for name, view in [('baseline', 'original'), ('candidate', 'contrast')]}
    old = json.loads((extension.ORIGINAL / 'schedules/sol_repeats.json').read_text())
    jobs = extension.engine.schedule('astra', 'repeats', requests, ['baseline', 'candidate'], 3)
    assert len(jobs) == len(old) == 387
    assert sum(len(job['conditions']) for job in jobs) == 396
    for actual, previous in zip(jobs, old):
        for key in ['item_id', 'repeat', 'conditions', 'prompt', 'target', 'attachments',
                    'input_sha256', 'schema', 'request_sha256']:
            assert actual[key] == previous[key]
        if len(actual['conditions']) > 1:
            assert not actual['condition_inputs']['candidate']['presentation_applied']
    assert len(extension.jobs_for('astra')) == 26
