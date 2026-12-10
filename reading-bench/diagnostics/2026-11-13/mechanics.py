"""Fresh synthetic coordinates and two development-image mechanics checks."""

import json
from PIL import Image

from candidates import request
from common import ASSETS, HERE, ROOT, digest, inputs, write_json
from images import PROTOCOL, quadrant_grid
from readbench.gridcheck import generate_images
from readbench.runner import snapshot_hash


def prepare():
    import numpy as np
    rows = generate_images(ASSETS / 'mechanics', PROTOCOL)
    schema = json.loads((ROOT / 'config/prompts/gridcheck_v1.schema.json').read_text())
    base = (ROOT / 'config/prompts/gridcheck_v1.txt').read_text()
    jobs = []
    for n, row in enumerate(rows):
        other = [r for r in rows if r['cell'] != row['cell']][:2]
        tile = Image.open(row['image']).crop((40, 40, 1040, 1040))
        quadrants = []
        for r in range(2):
            for c in range(2):
                image = tile.crop((c*500, r*500, (c+1)*500, (r+1)*500)).resize((1000, 1000))
                path = ASSETS / 'mechanics' / f"{row['image_id']}_quadrant_{r*2+c+1}.png"
                quadrant_grid(np.asarray(image), r, c).save(path)
                quadrants.append(str(path))
        for condition in ['single', 'multiple']:
            attachments = []
            prompt = base
            if condition == 'multiple':
                attachments = [r['image'] for r in other] + quadrants
                prompt = ('Attachments 1 and 2, example_1.png and example_2.png, are unrelated examples. '
                          f"Their circles are in {other[0]['cell']} and {other[1]['cell']}; those positions do not answer the target. "
                          'Attachments 3 to 6 are the upper left, upper right, lower left and lower right '
                          'quadrants of the target, retaining its global cell labels. The last attachment '
                          'is image.png, the full target. Return only its circle cell.\n\n' + base)
            job = {'stage': 'mechanics', 'qa_kind': 'grid', 'item_id': row['image_id'],
                   'conditions': [condition], 'repeat': 1, 'target': row['image'],
                   'attachments': attachments, 'prompt': prompt, 'schema': schema,
                   'expected_cell': row['cell'], 'input_sha256': [digest(p) for p in [*attachments, row['image']]]}
            job['request_sha256'] = snapshot_hash({'prompt': prompt, 'images': job['input_sha256']})
            jobs.append(job)
    items, _ = inputs()
    examples = json.loads((HERE / 'examples.json').read_text())
    variants = {r['item_id']: r for r in json.loads((HERE / 'image_manifest.json').read_text())}
    schema = json.loads((ROOT / 'config/prompts/locate_describe_v1.schema.json').read_text())
    for i, item in items.items():
        if item['kind'] != 'dev':
            continue
        row = request(item, 'contrast', 'quadrants', examples[i], variants[i])
        jobs.append({**row, 'stage': 'mechanics', 'qa_kind': 'development', 'schema': schema,
                     'conditions': ['development'], 'repeat': 1})
    write_json(HERE / 'mechanics_jobs.json', jobs)
    print('Mechanical calls per model:', len(jobs))


def jobs_for(model):
    rows = json.loads((HERE / 'mechanics_jobs.json').read_text())
    return [{**r, 'model': model, 'job_id': snapshot_hash([model, 'mechanics', r['item_id'], r['request_sha256']])}
            for r in rows]


def assess(records):
    groups = {name: [r for r in records if r['conditions'] == [name]] for name in ['single', 'multiple', 'development']}
    result = {name: {'n': len(rows), 'valid': sum(r['valid'] for r in rows),
                     'correct': sum(r.get('correct', False) for r in rows)} for name, rows in groups.items()}
    result['passed'] = all(result[n]['n'] == 12 and result[n]['valid'] == 12 and result[n]['correct'] >= 11
                           for n in ['single', 'multiple']) and result['development']['n'] == 2 and result['development']['valid'] == 2
    return result


if __name__ == '__main__':
    prepare()
