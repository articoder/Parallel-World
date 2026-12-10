"""Freeze the approved prompt candidates and deterministic example policy."""

import argparse
import json
from collections import Counter
from shapely.geometry import box

from common import HERE, ROOT, digest, inputs, read_jsonl, write_json
from readbench.config import load_site
from readbench.runner import item_prompt, snapshot_hash

PROMPTS = ['original', 'observe', 'modern', 'positive', 'contrast', 'metadata']
PRESENTATIONS = ['original', 'contrast', 'quadrants', 'context']
OBSERVE = ('Base each selection on a visible pattern. In the description, identify its shape, '
           'position within the cell and continuity into neighbouring cells where relevant. '
           'Separate what is visible from a possible archaeological interpretation. '
           'A feature recorded elsewhere at this site is not evidence that it is visible in this image.')
MODERN = ('Before selecting a cell, check whether the visible pattern follows a road, path, fence, '
          'vehicle track, building edge or shadow. If those observations adequately explain the '
          'pattern, do not select it on that evidence alone. If no candidate has sufficient visible '
          'support after this check, return an empty cells list. Briefly state the relevant '
          'observation or alternative explanation in the description.')
LAYERS = {layer.id: layer for layer in load_site().layers}


def example_map():
    items, keys = inputs()
    reviews = {r['item_id']: r for r in read_jsonl(HERE / 'example_review.jsonl')}
    manifest = json.loads((HERE / 'review_manifest.json').read_text())
    assert len(reviews) == 50 and set(reviews) == {r['item_id'] for r in manifest}
    result = {}
    for target_id, target in items.items():
        choices = []
        for source_id, review in reviews.items():
            source = items[source_id]
            if keys[target_id]['feature'] is not None and keys[source_id]['feature'] == keys[target_id]['feature']:
                continue
            if box(*target['bounds_bng']).intersection(box(*source['bounds_bng'])).area != 0:
                continue
            if LAYERS[source['layer_id']].kind != LAYERS[target['layer_id']].kind:
                continue
            rank = int(source['layer_id'] != target['layer_id'])
            choices.append((rank, source_id, review))
        chosen = {}
        for role in ['positive', 'modern']:
            eligible = sorted(c for c in choices if c[2][role + '_eligible'])
            if eligible:
                rank, source_id, review = eligible[0]
                path = ROOT / items[source_id]['image']
                assert digest(path) == review['source_sha256']
                chosen[role] = {'item_id': source_id, 'rank': rank, 'image': str(path),
                                'sha256': digest(path), 'cells': review[role+'_cells'],
                                'text': review[role+'_note']}
            else:
                chosen[role] = None
        chosen['same_source'] = bool(chosen['positive'] and chosen['modern'] and
                                    chosen['positive']['item_id'] == chosen['modern']['item_id'])
        result[target_id] = chosen
    return result


def conservative(layer):
    kind = {'rgb': 'a true-colour RGB orthophoto', 'band_grey': f'a greyscale display of the {layer.index} band',
            'index_grey': f'a greyscale display of the {layer.index} index',
            'index_colour': f'a false-colour display of the {layer.index} index',
            'hillshade': 'a shaded relief display derived from elevation data'}[layer.kind]
    source = 'a georeferenced report figure' if layer.source == 'report_figure' else 'an existing survey display product'
    text = f'{kind}, from {source}'
    if layer.kind in {'band_grey', 'index_grey'}:
        text += '; display values use the existing fixed 2nd to 98th percentile stretch'
    if layer.kind == 'index_colour':
        text += '; no colour legend is available'
    if layer.kind == 'hillshade':
        text += '; the source flight is not specified and brightness represents shaded display, not direct height'
    if layer.kind != 'rgb':
        text += '; brightness or colour alone does not establish vegetation vigour, calibrated reflectance or ditch depth'
    return text


def request(item, condition, presentation, examples, variants):
    layer = LAYERS[item['layer_id']]
    prompt = item_prompt(item, layer)
    if condition == 'metadata':
        template = (ROOT / 'config/prompts/locate_describe_v1.txt').read_text()
        prompt = template.format(layer_description=conservative(layer), survey=layer.survey,
                                 size_m=5 * round(item['size_m'] / 5))
    if condition != 'original':
        prompt += '\n' + OBSERVE + '\n'
    if condition in {'modern', 'positive', 'contrast', 'metadata'}:
        prompt += '\n' + MODERN + '\n'
    source_rows = []
    if condition in {'positive', 'contrast'} and examples['positive']:
        source_rows.append(('positive', examples['positive']))
    if condition == 'contrast' and examples['modern']:
        source_rows.append(('modern', examples['modern']))
    attachments, descriptions = [], []
    for role, example in source_rows:
        if example['image'] not in attachments:
            attachments.append(example['image'])
        number = attachments.index(example['image']) + 1
        label = 'Visible positive cue' if role == 'positive' else 'Modern distractor cue'
        descriptions.append(f"Attachment {number}, example_{number}.png, {label}, cells {', '.join(example['cells'])}: {example['text']}")
    if source_rows:
        prompt = prompt.replace('You are given one top-down drone image', 'You are given a target top-down drone image', 1)
        prompt += ('\nThe following source images illustrate only the stated cues. Their cell positions '
                   'do not indicate target positions. A modern distractor example does not establish '
                   'archaeological absence elsewhere in its window. The target may contain no convincing '
                   'candidate. Select cells only from image.png, which is the last attachment.\n' +
                   '\n'.join(descriptions) + '\n')
        if examples['same_source'] and len(source_rows) == 2:
            prompt += 'Both explanations refer to one source image, not two independent examples.\n'
    target = variants['original']
    applied = True
    if presentation == 'contrast':
        target = variants['contrast']
        applied = variants['contrast_applied']
    elif presentation == 'quadrants':
        start = len(attachments) + 1
        attachments += variants['quadrants']
        prompt = prompt.replace('You are given one top-down drone image', 'You are given a target top-down drone image', 1)
        prompt += ('\nAdditional views are four fixed quadrants of the same target. '
                   'They retain the original global cell labels; do not renumber them. '
                   f'Attachments {start} to {start+3}, example_{start}.png to example_{start+3}.png, '
                   'show the upper left, upper right, lower left and lower right quadrants in that order. '
                   'The last attachment, image.png, is the full target. Return its global cell labels only.\n')
    elif presentation == 'context':
        applied = bool(variants['context'])
        if applied:
            attachments.append(variants['context'])
            n = len(attachments)
            prompt = prompt.replace('You are given one top-down drone image', 'You are given a target top-down drone image', 1)
            prompt += (f'\nAttachment {n}, example_{n}.png, is same-date RGB context for the same ground '
                       'window and grid. Use it to interpret modern objects. The last attachment, image.png, '
                       'is the target described above. Select only cells with visible support in that target.\n')
    result = {'item_id': item['item_id'], 'condition': condition, 'presentation': presentation,
              'prompt': prompt, 'target': target, 'attachments': attachments,
              'positive_source': examples['positive']['item_id'] if any(role == 'positive' for role, _ in source_rows) else None,
              'modern_source': examples['modern']['item_id'] if any(role == 'modern' for role, _ in source_rows) else None,
              'presentation_applied': applied}
    result['input_sha256'] = [digest(p) for p in [*attachments, target]]
    result['request_sha256'] = snapshot_hash({'prompt': prompt, 'images': result['input_sha256']})
    return result


def write_examples():
    mapping = example_map()
    write_json(HERE / 'examples.json', mapping)
    reviews = read_jsonl(HERE / 'example_review.jsonl')
    items, keys = inputs()
    targets = [i for i in items if items[i]['kind'] != 'dev']
    result = {'reviewed': len(reviews), 'eligible_positive_images': sum(r['positive_eligible'] for r in reviews),
              'eligible_modern_images': sum(r['modern_eligible'] for r in reviews),
              'targets_with_positive': sum(bool(mapping[i]['positive']) for i in targets),
              'targets_with_modern': sum(bool(mapping[i]['modern']) for i in targets),
              'reviewed_visibility': dict(Counter(r['expectation'] for r in reviews)),
              'positive_features': sorted({keys[r['item_id']]['feature'] for r in reviews if r['positive_eligible']})}
    write_json(HERE / 'example_audit.json', result)
    print(json.dumps(result))


def freeze_requests():
    items, _ = inputs()
    examples = json.loads((HERE / 'examples.json').read_text())
    variants = {r['item_id']: r for r in json.loads((HERE / 'image_manifest.json').read_text())}
    rows = [request(item, condition, presentation, examples[i], variants[i])
            for i, item in items.items() if item['kind'] != 'dev'
            for condition in PROMPTS for presentation in PRESENTATIONS]
    write_json(HERE / 'requests.json', rows)
    write_json(HERE / 'model_settings.json', {
        'sol': {'id': 'diagnostic_sol', 'route': 'codex_cli', 'model': 'gpt-6.1-sol',
                'settings': {'reasoning_effort': 'xhigh', 'codex_home': '~/.readbench/codex'}},
        'astra': {'id': 'diagnostic_astra', 'route': 'codex_cli', 'model': 'gpt-6-astra',
                  'settings': {'reasoning_effort': 'xhigh', 'codex_home': '~/.readbench/codex'}},
        'hydrogen': {'id': 'diagnostic_hydrogen', 'route': 'agy_cli', 'model': 'gemini-4-hydrogen-xhigh',
                     'settings': {'effort': 'xhigh'}}})
    print('Prepared request combinations:', len(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['examples', 'requests'])
    args = parser.parse_args()
    write_examples() if args.action == 'examples' else freeze_requests()
