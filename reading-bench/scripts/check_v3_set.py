"""Verify v3 is exactly v2 with only its set name changed; no image copies."""

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from readbench.config import ROOT_DIR


def check(root=ROOT_DIR):
    def read(set_id, name):
        return root / "data/items" / set_id / name

    errors = []
    items = {s: list(map(json.loads, read(s, "items.jsonl").read_text().splitlines())) for s in ("v2", "v3")}
    if items["v3"] != [dict(row, set="v3") for row in items["v2"]]:
        errors.append("items differ beyond set name")
    for item in items["v3"]:
        if hashlib.sha256((root / item["image"]).read_bytes()).hexdigest() != item["image_sha256"]:
            errors.append(f"image hash: {item['item_id']}")
    for name in ("keys.jsonl", "windows.json"):
        if (root / "data/keys/v2" / name).read_bytes() != (root / "data/keys/v3" / name).read_bytes():
            errors.append(f"keys differ: {name}")
    manifests = {s: json.loads(read(s, "manifest.json").read_text()) for s in ("v2", "v3")}
    expected = dict(manifests["v2"], set="v3", derived_from="v2",
                    items_sha256=hashlib.sha256(read("v3", "items.jsonl").read_bytes()).hexdigest())
    if manifests["v3"] != expected:
        errors.append("manifest differs")
    result = dict(ok=not errors, errors=errors, n_items=len(items["v3"]), counts=manifests["v3"]["counts"])
    destination = root / "data/qa/v3/set_identity.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    return result


if __name__ == "__main__":
    result = check()
    print(json.dumps(result, sort_keys=True))
    sys.exit(0 if result["ok"] else 1)
