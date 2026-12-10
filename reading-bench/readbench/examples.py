"""Fixed, seeded examples from other features with disjoint windows (PLAN-V3)."""

from collections import Counter
import hashlib
import json

import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import box

from .config import ROOT_DIR, load_protocol, load_site
from .geo.grid import cell_pixel_boxes

K = 2
POLICY = "lofo_disjoint_v1"
OUTLINE = {"rgb": [255, 0, 255], "width_px": 6, "inset_px": 3}


def outlined_image(source, cells):
    image = Image.open(source).convert("RGB")
    if image.size != (1080, 1080):
        raise ValueError("Examples require 1080 x 1080 input images")
    draw = ImageDraw.Draw(image)
    boxes = cell_pixel_boxes(1000)
    for cell in cells:
        x0, y0, x1, y1 = boxes[cell]
        draw.rectangle([(40 + x0 + 3, 40 + y0 + 3), (40 + x1 - 4, 40 + y1 - 4)],
                       outline=tuple(OUTLINE["rgb"]), width=OUTLINE["width_px"])
    return image


def build_examples(set_id):
    protocol = load_protocol()
    layers = {layer.id: layer for layer in load_site().layers}
    items = sorted(map(json.loads, (ROOT_DIR / "data/items" / set_id / "items.jsonl").read_text().splitlines()),
                   key=lambda row: row["item_id"])
    keys = {row["item_id"]: row for row in map(json.loads,
            (ROOT_DIR / "data/keys" / set_id / "keys.jsonl").read_text().splitlines())}
    chosen = {}
    ranks, uses = Counter(), Counter()
    # Select every pair before writing any images, so insufficient candidates fail cleanly.
    for target in items:
        number = int(target["item_id"].split("_")[1])
        target_feature = keys[target["item_id"]]["feature"]
        candidates = []
        for candidate in items:
            feature = keys[candidate["item_id"]]["feature"]
            if (candidate["kind"] != "feature" or feature == target_feature
                    or box(*candidate["bounds_bng"]).intersection(box(*target["bounds_bng"])).area != 0):
                continue
            rank = (0 if candidate["layer_id"] == target["layer_id"] else
                    1 if layers[candidate["layer_id"]].kind == layers[target["layer_id"]].kind else 2)
            candidates.append((rank, feature, candidate))
        selected, used = [], set()
        for slot in range(1, K + 1):
            pool = [row for row in candidates if row[1] not in used]
            if not pool:
                raise ValueError(f"Fewer than two disjoint example features for {target['item_id']}")
            rank = min(row[0] for row in pool)
            pool = sorted((row for row in pool if row[0] == rank), key=lambda row: row[2]["item_id"])
            _, feature, item = pool[int(np.random.default_rng([protocol.seed, 4000, number, slot]).integers(len(pool)))]
            selected.append(dict(item_id=item["item_id"], feature=feature, layer_id=item["layer_id"], rank=rank,
                                 key_cells=keys[item["item_id"]]["key_strict"],
                                 image=f"data/examples/{set_id}/{item['item_id']}.png"))
            used.add(feature)
            ranks[str(rank)] += 1
            uses[str(feature)] += 1
        chosen[target["item_id"]] = selected
    folder = ROOT_DIR / "data/examples" / set_id
    folder.mkdir(parents=True, exist_ok=True)
    by_id, hashes = {item["item_id"]: item for item in items}, {}
    for examples in chosen.values():
        for example in examples:
            item_id = example["item_id"]
            if item_id not in hashes:
                source = ROOT_DIR / by_id[item_id]["image"]
                if hashlib.sha256(source.read_bytes()).hexdigest() != by_id[item_id]["image_sha256"]:
                    raise ValueError(f"Example source hash changed: {item_id}")
                path = ROOT_DIR / example["image"]
                outlined_image(source, example["key_cells"]).save(path)
                hashes[item_id] = hashlib.sha256(path.read_bytes()).hexdigest()
            example["image_sha256"] = hashes[item_id]
    manifest = dict(set=set_id, seed=protocol.seed, k=K, policy=POLICY, outline=OUTLINE, examples=chosen,
                    counts=dict(items=len(items), rank_counts={str(rank): ranks[str(rank)] for rank in range(3)},
                                uses_by_feature={str(feature): uses[str(feature)] for feature in sorted(
                                    {key["feature"] for key in keys.values() if key["feature"] is not None})}))
    path = folder / "manifest.json"
    data = json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    if not path.exists() or path.read_text() != data:
        path.write_text(data)
    return manifest
