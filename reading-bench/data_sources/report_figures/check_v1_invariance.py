"""Compare v1 with the immutable T0 backup, allowing only declared additions."""

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKUP = Path("/Users/jiajiezhang/Data/parallel-worlds/backup/reading-bench-v1-20261103")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def hashes(root, relative, suffixes=None):
    return {p.relative_to(root): sha(p) for p in (root / relative).rglob("*")
            if p.is_file() and (suffixes is None or p.suffix.lower() in suffixes)}


def compare_subset(old, new, label):
    if isinstance(old, dict):
        assert isinstance(new, dict) and old.keys() <= new.keys(), f"Missing keys: {label}"
        for key in old:
            compare_subset(old[key], new[key], f"{label}.{key}")
    elif isinstance(old, list):
        assert isinstance(new, list) and len(old) == len(new), f"List length changed: {label}"
        for i,(a,b) in enumerate(zip(old,new)):
            compare_subset(a,b,f"{label}[{i}]")
    else:
        assert type(new) is type(old) and old == new, f"Field changed: {label} ({old!r} vs {new!r})"


def compare_csv(path, exclude=()):
    with (BACKUP / path).open(newline="") as f, (ROOT / path).open(newline="") as g:
        old, new = csv.DictReader(f), csv.DictReader(g)
        cols = set(old.fieldnames) - set(exclude)
        assert cols <= set(new.fieldnames), f"Missing CSV columns: {path}"
        old_rows, new_rows = list(old), list(new)
        assert len(old_rows) == len(new_rows), f"CSV row count differs: {path}"
        for i, (a,b) in enumerate(zip(old_rows,new_rows), 1):
            assert all(a[k] == b[k] for k in cols), f"CSV value changed: {path} row {i}"


def main():
    assert (BACKUP / "SHA256SUMS").is_file(), "Missing verified T0 backup"
    image_count = 0
    for name in ("data/items/v1","data/tiles/v1"):
        ext = {".png", ".jpg", ".jpeg", ".tiff", ".tif", ".webp"}
        original = hashes(BACKUP,name,ext)
        assert original == hashes(ROOT,name,ext), f"Image paths or hashes changed: {name}"
        image_count += len(original)
    for name in ("data/items/v1/items.jsonl","data/keys/v1/windows.json"):
        assert (BACKUP/name).read_bytes() == (ROOT/name).read_bytes(), name
    def key_rows(root):
        return [{k:v for k,v in json.loads(line).items() if k!="key_lenient"}
                for line in (root/"data/keys/v1/keys.jsonl").read_text().splitlines()]
    assert key_rows(BACKUP) == key_rows(ROOT), "Strict key changed"
    def manifest(root):
        obj=json.loads((root/"data/items/v1/manifest.json").read_text())
        del obj["keys_sha256"]
        return obj
    assert manifest(BACKUP) == manifest(ROOT), "Item manifest changed"
    def card(root):
        obj=json.loads((root/"results/v1/scorecard.json").read_text())
        obj.pop("lenient_available",None)
        obj["manifest"].pop("keys_sha256",None)
        for reader in obj["readers"].values():
            reader.pop("lenient",None)
        return obj
    compare_subset(card(BACKUP),card(ROOT),"scorecard")
    for path in sorted((BACKUP/"results/v1").glob("matrix_*.csv")):
        compare_csv(path.relative_to(BACKUP))
    compare_csv(Path("results/v1/runs_scored.csv"), exclude=("key_lenient",))
    assert hashes(BACKUP,"runs/v1") == hashes(ROOT,"runs/v1"), "v1 run logs changed"
    print(f"{image_count} v1 images byte-identical; items, windows, strict keys, score fields, CSVs and run logs verified")


if __name__=="__main__":
    main()
