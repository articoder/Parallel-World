"""T1.6: synthetic complete sets, metadata hygiene and reproducibility."""

import hashlib
import json
import re

import numpy as np
from PIL import Image
import pytest
from shapely import box

from readbench import items
from readbench.config import ItemSetSpec, Layer, Site, load_features, load_protocol


@pytest.fixture
def synthetic_site(make_tiff, tmp_path, monkeypatch):
    values = np.tile(np.arange(1, 241, dtype=np.uint8), (600, 3))[:, :600]
    pixels = np.stack([values, values[::-1], values[:, ::-1]])
    path = make_tiff("large.tif", pixels, transform=(533000, 2, 0, 105400, 0, -2))
    layers = [Layer(id=f"{month}_rgb", path=path, kind="rgb", index="RGB", month=month, survey="Synthetic")
              for month in ("apr", "dec")]
    site = Site(site_id="synthetic", crs="EPSG:27700", features_path=tmp_path / "unused.shp", layers=layers)
    features = load_features()[:2]
    monkeypatch.setattr(items, "ROOT_DIR", tmp_path / "bench")
    monkeypatch.setattr(items, "load_site", lambda **kwargs: site)
    monkeypatch.setattr(items, "load_features", lambda: features)
    monkeypatch.setattr(items, "load_feature_geoms", lambda path: {
        1: box(533450, 104750, 533460, 104760), 2: box(533650, 104950, 533660, 104960)
    })
    monkeypatch.setattr(items, "load_sets", lambda: {"synthetic": ItemSetSpec(layers=[l.id for l in layers], per_feature="all")})
    return items.ROOT_DIR, site


def test_build_set_complete_reproducible_and_blind(synthetic_site):
    root, _ = synthetic_site
    result = items.build_set("synthetic")
    assert result.counts == {"feature": 4, "background": 8, "dev": 2}
    item_file = root / "data/items/synthetic/items.jsonl"
    key_file = root / "data/keys/synthetic/keys.jsonl"
    text = item_file.read_text()
    item_rows = [json.loads(line) for line in text.splitlines()]
    key_rows = [json.loads(line) for line in key_file.read_text().splitlines()]
    assert len(item_rows) == len(key_rows) == 14
    assert all(row["layer_id"] == "apr_rgb" for row in item_rows if row["kind"] == "dev")
    assert not re.search(r"\bF\d+\b", text)
    assert all("feature" not in row for row in item_rows)
    keys = {row["item_id"]: row for row in key_rows}
    image_hashes = []
    for row in item_rows:
        with Image.open(root / row["image"]) as image:
            assert image.size == (1080, 1080)
            assert image.info == {}
        digest = hashlib.sha256((root / row["image"]).read_bytes()).hexdigest()
        assert digest == row["image_sha256"]
        image_hashes.append(digest)
        if row["kind"] in {"background", "dev"}:
            assert keys[row["item_id"]]["key_strict"] == []
    manifest = json.loads((root / "data/items/synthetic/manifest.json").read_text())
    assert manifest["items_sha256"] == hashlib.sha256(item_file.read_bytes()).hexdigest()
    assert manifest["keys_sha256"] == hashlib.sha256(key_file.read_bytes()).hexdigest()
    items.build_set("synthetic")
    assert item_file.read_text() == text
    assert [hashlib.sha256((root / row["image"]).read_bytes()).hexdigest() for row in item_rows] == image_hashes


def test_report_layers_include_other_season_and_rgb():
    feature = next(f for f in load_features() if f.id == 5)
    layers = [Layer(id=name, path="unused.tif", kind="index_grey", index=index, month=month, survey="Synthetic")
              for name, index, month in [("nir_apr", "NIR", "apr"), ("nir_dec", "NIR", "dec"),
                                         ("ndre_apr", "NDRE", "apr"), ("rgb", "RGB", "apr")]]
    layers[-1].kind = "rgb"
    assert [l.id for l in items.select_feature_layers(feature, layers, "report")] == ["nir_apr", "nir_dec", "rgb"]


def test_coverage_skip_does_not_create_unpaired_items(synthetic_site, monkeypatch):
    _, site = synthetic_site
    real_fraction = items.valid_fraction
    monkeypatch.setattr(items, "valid_fraction", lambda layer, bounds: 0.0 if layer.id == "dec_rgb" else real_fraction(layer, bounds))
    # Feature placement can drop an uncovered layer; controls must still retain both required layers.
    with pytest.raises(items.PlacementError, match="background"):
        items.build_set("synthetic")
    assert not (items.ROOT_DIR / "data/items/synthetic/items.jsonl").exists()


def test_shared_window_fallback_drops_the_later_tied_layer(monkeypatch):
    spec = lambda id: Layer(id=id, path="unused.tif", kind="rgb", index="RGB", month="apr", survey="Synthetic")
    layers = [spec(i) for i in ("a", "b", "no_coverage")]
    protocol = load_protocol()
    attempts = [0]

    def placement(geom, size, rng, acceptable, **kwargs):
        attempts[0] += 1
        for window in ("left", "right"):
            if acceptable(window):
                return window
        raise items.PlacementError("No shared window")

    def cover(layer, window):
        return {"a": (1.0, .95), "b": (.95, 1.0), "no_coverage": (.8, .8)}[layer.id][window == "right"]

    monkeypatch.setattr(items, "place_feature_window", placement)
    monkeypatch.setattr(items, "valid_fraction", cover)
    window, remaining, skipped = items._place_with_coverage(None, 60, None, layers, protocol, 4)
    assert window == "left" and [l.id for l in remaining] == ["a"]
    assert attempts == [3]
    assert [(r["layer"], r["max_valid_frac"], r["reason"]) for r in skipped] == [
        ("no_coverage", .8, "insufficient_coverage"), ("b", 1.0, "insufficient_coverage")]
