import json

import numpy as np
from PIL import Image
import pytest
from shapely.geometry import box

from readbench import examples


def test_examples_disjoint_different_features_and_deterministic(fake_bench, monkeypatch):
    monkeypatch.setattr(examples, "ROOT_DIR", fake_bench)
    first = examples.build_examples("test")
    path = fake_bench / "data/examples/test/manifest.json"
    before = path.read_bytes()
    assert examples.build_examples("test") == first
    assert path.read_bytes() == before
    items = {r["item_id"]: r for r in map(json.loads, (fake_bench / "data/items/test/items.jsonl").read_text().splitlines())}
    keys = {r["item_id"]: r for r in map(json.loads, (fake_bench / "data/keys/test/keys.jsonl").read_text().splitlines())}
    for target, selected in first["examples"].items():
        assert len(selected) == len({e["feature"] for e in selected}) == 2
        for example in selected:
            assert example["feature"] != keys[target]["feature"]
            assert box(*items[target]["bounds_bng"]).intersection(box(*items[example["item_id"]]["bounds_bng"])).area == 0
            assert example["rank"] == 0
    assert sum(first["counts"]["uses_by_feature"].values()) == 16


def test_outline_only_occupies_registered_border_band(tmp_path):
    source = tmp_path / "source.png"
    Image.new("RGB", (1080, 1080), (20, 30, 40)).save(source)
    result = np.asarray(examples.outlined_image(source, ["B2", "C3"]))
    changed = np.any(result != (20, 30, 40), axis=2)
    expected = np.zeros((1080, 1080), dtype=bool)
    for cell in ("B2", "C3"):
        x0, y0, x1, y1 = examples.cell_pixel_boxes(1000)[cell]
        expected[40+y0+3:40+y1-3, 40+x0+3:40+x1-3] = True
        expected[40+y0+9:40+y1-9, 40+x0+9:40+x1-9] = False
        assert not changed[40+(y0+y1)//2, 40+(x0+x1)//2]
    assert np.array_equal(changed, expected)
    assert np.all(result[changed] == (255, 0, 255))


def test_examples_fail_before_output_if_two_features_unavailable(fake_bench, monkeypatch):
    monkeypatch.setattr(examples, "ROOT_DIR", fake_bench)
    path = fake_bench / "data/items/test/items.jsonl"
    items = list(map(json.loads, path.read_text().splitlines()))
    for item in items:
        item["bounds_bng"] = items[0]["bounds_bng"]
    path.write_text("\n".join(map(json.dumps, items)))
    with pytest.raises(ValueError, match="Fewer than two"):
        examples.build_examples("test")
    assert not (fake_bench / "data/examples/test").exists()
