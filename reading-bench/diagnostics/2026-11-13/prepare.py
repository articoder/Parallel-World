"""Create a frozen historical snapshot and neutral example-review packets."""

import argparse
import json
import textwrap
from PIL import Image, ImageDraw, ImageFont

from common import ASSETS, HERE, ROOT, digest, inputs, snapshot, verify_protected, write_json
from readbench.config import load_features, load_site


def review_packets():
    items, keys = inputs()
    examples = json.loads((ROOT / 'data/examples/v3/manifest.json').read_text())['examples']
    old = {e['item_id'] for t, es in examples.items() if items[t]['kind'] != 'dev' for e in es}
    visible = {i for i, k in keys.items() if items[i]['kind'] == 'feature' and k['expectation'] == 'visible'}
    background = {i for i, row in items.items() if row['kind'] == 'background'}
    pool = sorted(old | visible | background)
    assert len(pool) == 50
    features = {f.id: f for f in load_features()}
    layers = {layer.id: layer for layer in load_site().layers}
    output = ASSETS / 'review'
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 21)
    for item_id in pool:
        item, key = items[item_id], keys[item_id]
        feature = features.get(key.get('feature'))
        lines = [f"{item_id} | feature {key.get('feature')} | {item['layer_id']} | {layers[item['layer_id']].kind}",
                 f"Reported visibility: {key['expectation']} | Strict cells: {', '.join(key['key_strict']) or 'none'}"]
        if feature:
            lines += textwrap.wrap(feature.summary, width=100)
            lines += textwrap.wrap('Known confounds: ' + '; '.join(feature.confounds), width=100)
        else:
            lines += ['Background annotation does not establish archaeological absence.']
        image = Image.open(ROOT / item['image']).convert('RGB')
        packet = Image.new('RGB', (1080, 1080 + 32 * len(lines) + 24), 'white')
        packet.paste(image, (0, 0))
        draw = ImageDraw.Draw(packet)
        for n, line in enumerate(lines):
            draw.text((12, 1092 + 32 * n), line, fill='black', font=font)
        path = output / f'{item_id}.png'
        packet.save(path, optimize=True)
        rows.append({**item, **key, 'layer_kind': layers[item['layer_id']].kind,
                     'review_image': str(path), 'source_sha256': digest(ROOT / item['image']),
                     'previous_example': item_id in old})
    write_json(HERE / 'review_manifest.json', rows)
    print(json.dumps({'review_images': len(rows), 'path': str(output)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['snapshot', 'verify', 'review'])
    args = parser.parse_args()
    if args.action == 'snapshot':
        print('Protected files:', snapshot())
    elif args.action == 'verify':
        print('Unchanged protected files:', verify_protected())
    else:
        review_packets()
