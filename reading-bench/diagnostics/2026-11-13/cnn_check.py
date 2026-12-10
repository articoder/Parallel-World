"""Fixed ConvNeXt crop comparison using cached weights and isolated embeddings."""

import os
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'

import json
import numpy as np
from PIL import Image

from common import ASSETS, HERE, ROOT, digest, inputs, write_json
from runner import verify_freeze
from scoring import make_frame, paired, summarise
from readbench.config import load_protocol
from readbench.geo.grid import cell_pixel_boxes
from readbench.readers.cnn import get_backbone, _normalise, prototype_answer
from readbench.runner import append_record


def run():
    import torch
    from torchvision import transforms

    verify_freeze()
    model, original, metadata = get_backbone('convnext_base.fb_in22k', 'mps')
    operations = original.transforms
    if not (isinstance(operations[0], transforms.Resize) and isinstance(operations[1], transforms.CenterCrop)):
        raise RuntimeError('Unexpected ConvNeXt preprocessing pipeline')
    size = operations[1].size
    size = (size, size) if isinstance(size, int) else tuple(size)
    assert size == (224, 224)
    full = transforms.Compose([transforms.Resize(size, interpolation=operations[0].interpolation,
                                                 antialias=operations[0].antialias), *operations[2:]])
    write_json(HERE / 'cnn_settings.json', {**metadata, 'centre_crop': repr(original), 'full_cell': repr(full),
                                          'min_other_features': 1, 'score_threshold': load_protocol().baselines.cnn.score_threshold})
    items, keys = inputs()
    targets = [{**item, **keys[i]} for i, item in items.items() if item['kind'] != 'dev']
    output = HERE / 'runs/cnn/records.jsonl'
    if output.exists():
        raise RuntimeError('CNN output already exists; inspect it before any repeated prediction')
    records = []
    for name, transform in [('centre_crop', original), ('full_cell', full)]:
        folder = ASSETS / 'embeddings' / name
        folder.mkdir(parents=True, exist_ok=True)
        references = []
        for item in targets:
            source = ROOT / item['tile']
            tile = Image.open(source).convert('RGB')
            batch = torch.stack([transform(tile.crop(b)) for b in cell_pixel_boxes(tile.width).values()]).to('mps')
            with torch.inference_mode():
                embedding = _normalise(model(batch).float().cpu().numpy()).astype(np.float32)
            assert embedding.shape == (16, model.num_features) and np.isfinite(embedding).all()
            path = folder / f"{item['item_id']}.npy"
            np.save(path, embedding, allow_pickle=False)
            write_json(path.with_suffix('.json'), {**metadata, 'transform': repr(transform), 'tile_sha256': digest(source)})
            references.append({**item, 'embeddings': embedding})
        for item in references:
            answer, violations = prototype_answer(item['embeddings'], item, references, min_other_features=1,
                                                  score_threshold=load_protocol().baselines.cnn.score_threshold)
            record = {'item_id': item['item_id'], 'condition_id': name, 'repeat': 1, 'valid': True,
                      'answer': answer.model_dump(), 'violations': violations, 'tool_used': False, 'error': None}
            append_record(output, record)
            records.append(record)
        print('CNN completed:', name, len(references), flush=True)
    frame = make_frame(records)
    result = {'summaries': {name: summarise(frame, name, 1) for name in ['centre_crop', 'full_cell']},
              'comparison': paired(frame, 'centre_crop', 'full_cell'),
              'no_prototype': {name: sum('no_prototype' in r['violations'] for r in records if r['condition_id'] == name)
                               for name in ['centre_crop', 'full_cell']}}
    write_json(HERE / 'results/cnn.json', result)
    verify_freeze()


if __name__ == '__main__':
    run()
