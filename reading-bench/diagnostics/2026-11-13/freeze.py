"""Freeze all diagnostic candidates and checks before any scored model call."""

from datetime import datetime, UTC
import json

from common import HERE, ROOT, digest, inputs, read_jsonl, verify_protected, write_json
from candidates import freeze_requests
from mechanics import prepare
from runner import order_blocks


def freeze():
    if (HERE / 'frozen.json').exists():
        raise RuntimeError('A diagnostic freeze already exists; verify it rather than replacing it')
    approval = json.loads((HERE / 'visual_approval.json').read_text())
    assert approval['approved'] is True
    audit = json.loads((HERE / 'input_audit.json').read_text())
    assert audit['scored_items'] == 66 and audit['development_items'] == 2
    assert all(r['source_render_exact'] and r['grid_render_exact'] for r in audit['items'])
    images = json.loads((HERE / 'image_manifest.json').read_text())
    assert len(images) == 68
    for row in images:
        for path, expected in row['sha256'].items():
            assert digest(path) == expected
    freeze_requests()
    prepare()
    items, _ = inputs()
    ids = [i for i, item in items.items() if item['kind'] != 'dev']
    write_json(HERE / 'order_templates.json', {'prompts': order_blocks(ids, 6, 1),
                                              'images': order_blocks(ids, 4, 1),
                                              'repeats': order_blocks(ids, 2, 3)})
    write_json(HERE / 'rules.json', {
        'metric': 'v3 strict beyond-position lift, abstentions zero, repeats to items to features',
        'localisation_gain': .010, 'background_reduction': 1/24, 'improving_background_windows': 2,
        'visible_hit_change_minimum': 0, 'positive_repeats': 2, 'positive_feature_omissions': 8,
        'omission_definition': 'Omit a feature contribution while keeping the full original position reference.',
        'screen_delta_minimum_exclusive': 0, 'screen_practical_tie': .005,
        'screen_ties': ['background selection', 'mean image count', 'mean prompt characters', 'table order'],
        'attempt_caps': {'sol': 1250, 'astra': 480, 'hydrogen': 480},
        'valid_scored_caps': {'sol': 1056, 'astra': 396, 'hydrogen': 396},
        'mechanical_checks_per_model': 26, 'transport_retries': 2, 'format_repairs': 1,
        'sol_cumulative_hours': 12, 'stage_rate_limit_wait_hours': 2,
        'order_seed': 20261113, 'bootstrap_seed': 20261102, 'bootstrap_replicates': 10000,
        'model_identity': 'Preserve returned identity when exposed; otherwise record null and retain requested CLI model and effort.'})
    protected = verify_protected()
    paths = [*HERE.glob('*.py'), HERE / 'launch.sh', *(HERE / name for name in [
        'examples.json', 'example_review.jsonl', 'example_audit.json', 'review_manifest.json',
        'input_audit.json', 'image_manifest.json', 'representative.json', 'visual_approval.json',
        'requests.json', 'model_settings.json', 'mechanics_jobs.json', 'order_templates.json',
        'rules.json', 'historical_formula_check.json', 'protected.json'])]
    paths.append(ROOT / 'PLAN-DIAGNOSTIC.md')
    files = {str(path.relative_to(HERE)) if path.is_relative_to(HERE) else '../../PLAN-DIAGNOSTIC.md': digest(path)
             for path in paths}
    write_json(HERE / 'frozen.json', {'frozen_at': datetime.now(UTC).isoformat(), 'files': files,
                                     'protected_files': protected, 'new_scored_calls_before_freeze': 0})
    print('Frozen inputs:', len(files))


if __name__ == '__main__':
    freeze()
