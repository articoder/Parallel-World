"""Read-only reconstruction and input provenance checks before scoring."""

import json
import numpy as np
from PIL import Image
from osgeo import gdal

from common import HERE, ROOT, digest, inputs, verify_protected, write_json
from images import LAYERS, PROTOCOL, render
from readbench.geo.grid import draw_item
from readbench.geo.render import Bounds


def audit():
    items, keys = inputs()
    rows = []
    for item_id, item in items.items():
        layer = LAYERS[item['layer_id']]
        rgb, valid = render(layer, Bounds(*item['bounds_bng']))
        tile = Image.open(ROOT / item['tile']).convert('RGB')
        image = Image.open(ROOT / item['image']).convert('RGB')
        assert np.array_equal(rgb, np.asarray(tile)), item_id
        assert np.array_equal(np.asarray(draw_item(tile, PROTOCOL)), np.asarray(image)), item_id
        assert digest(ROOT / item['image']) == item['image_sha256'], item_id
        rows.append({'item_id': item_id, 'kind': item['kind'], 'source_render_exact': True,
                     'grid_render_exact': True, 'valid_fraction_1000px': float(valid.mean()),
                     'valid_black_pixels': int(np.count_nonzero(valid & np.all(rgb == 0, axis=2))),
                     'image_sha256': item['image_sha256'], 'tile_sha256': digest(ROOT / item['tile']),
                     'layer_id': layer.id, 'layer_kind': layer.kind, 'source': layer.source})
    used = sorted({r['layer_id'] for r in rows})
    sources = {}
    for i in used:
        dataset = gdal.Open(str(LAYERS[i].path), gdal.GA_ReadOnly)
        dependencies = dataset.GetFileList()
        sources[i] = {'path': str(LAYERS[i].path), 'sha256': digest(LAYERS[i].path),
                      'shift_m': list(LAYERS[i].shift_m),
                      'source_files_sha256': {p: digest(p) for p in dependencies}}
    result = {'items': rows, 'sources': sources, 'scored_items': sum(r['kind'] != 'dev' for r in rows),
              'development_items': sum(r['kind'] == 'dev' for r in rows),
              'protected_files_unchanged': verify_protected()}
    write_json(HERE / 'input_audit.json', result)
    print(json.dumps({k: v for k, v in result.items() if k not in {'items', 'sources'}}))


if __name__ == '__main__':
    audit()
