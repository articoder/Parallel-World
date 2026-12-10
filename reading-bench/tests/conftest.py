from pathlib import Path

import numpy as np
from osgeo import gdal, osr
import pytest

gdal.UseExceptions()


@pytest.fixture
def make_tiff(tmp_path):
    def make(name, array, *, transform=(533000, 0.1, 0, 104700, 0, -0.1), epsg=27700, nodata=None):
        array = np.asarray(array)
        if array.ndim == 2:
            array = array[None, ...]
        path = tmp_path / name
        bands, height, width = array.shape
        dtype = gdal.GDT_Float32 if np.issubdtype(array.dtype, np.floating) else gdal.GDT_Byte
        ds = gdal.GetDriverByName("GTiff").Create(str(path), width, height, bands, dtype)
        ds.SetGeoTransform(transform)
        crs = osr.SpatialReference()
        crs.ImportFromEPSG(epsg)
        ds.SetProjection(crs.ExportToWkt())
        for i, data in enumerate(array, 1):
            band = ds.GetRasterBand(i)
            band.WriteArray(data)
            if nodata is not None:
                band.SetNoDataValue(nodata)
        if bands == 4:
            ds.GetRasterBand(4).SetColorInterpretation(gdal.GCI_AlphaBand)
        ds.FlushCache()
        ds = None
        return path

    return make


@pytest.fixture
def fake_bench(tmp_path, monkeypatch):
    """A complete, locked synthetic set; no real reader is called."""
    import json
    import shutil
    import yaml
    from PIL import Image
    from readbench import lock
    from readbench.config import CONFIG_DIR, load_site
    from readbench.geo.grid import draw_item
    from readbench.config import load_protocol
    from readbench.runner import item_prompt, sha256, snapshot_hash
    from readbench.scoring import report

    root = tmp_path / "bench"
    shutil.copytree(CONFIG_DIR, root / "config")
    specs = [dict(id="reader_a", route="codex_cli", model="synthetic", settings={}),
             dict(id="reader_b", route="brightness", model="rule", settings={})]
    (root / "config/readers.yaml").write_text(yaml.safe_dump({"readers": specs}))
    (root / "config/sets.yaml").write_text(yaml.safe_dump({"sets": {
        "test": dict(layers=["apr_rgb", "dec_ndre_ndvi_clr"], per_feature="all")}}))
    protocol = yaml.safe_load((root / "config/protocol.yaml").read_text())
    protocol["scoring"].update(bootstrap_reps=500, permutation_reps=500)
    (root / "config/protocol.yaml").write_text(yaml.safe_dump(protocol))
    protocol = load_protocol(path=root / "config/protocol.yaml")
    for name in ("items", "keys"):
        (root / "data" / name / "test").mkdir(parents=True)
    layers = {layer.id: layer for layer in load_site().layers}
    items, keys, polygons = [], [], []
    for i in range(8):
        item_id = f"item_{i:03d}"
        kind = "feature" if i < 6 else "background" if i == 6 else "dev"
        layer = "apr_rgb" if i % 2 == 0 or i >= 6 else "dec_ndre_ndvi_clr"
        image = root / f"data/items/test/{item_id}.png"
        draw_item(Image.new("RGB", (1000, 1000), (40 + i * 13, 110, 60)), protocol).save(image)
        x, y = 533000 + i * 80, 104000
        items.append(dict(item_id=item_id, set="test", kind=kind, window_id=f"w_{i}", layer_id=layer,
                          bounds_bng=[x, y, x + 60, y + 60], size_m=60, px=1000, m_per_px=0.06,
                          image=str(image.relative_to(root)), tile=str(image.relative_to(root)),
                          image_sha256=sha256(image.read_bytes())))
        keys.append(dict(item_id=item_id, feature=i + 1 if i < 6 else None,
                         key_strict=["A1"], key_lenient=None, shape_ok=["ring or curve"],
                         expectation="visible" if i < 3 else "not_visible" if i < 6 else "not_reported",
                         index=layers[layer].index, month=layers[layer].month, confounds=["synthetic"] ))
        if i < 6:
            polygons.append(dict(type="Feature", properties={"Ctx_id": i + 1}, geometry=dict(
                type="Polygon", coordinates=[[[x + 1, y + 46], [x + 14, y + 46],
                                                [x + 14, y + 59], [x + 1, y + 59], [x + 1, y + 46]]])))
    features = root / "features.geojson"
    features.write_text(json.dumps(dict(type="FeatureCollection", features=polygons,
        crs=dict(type="name", properties=dict(name="EPSG:27700")))))
    site = yaml.safe_load((root / "config/site.yaml").read_text())
    site["features_path"] = str(features)
    (root / "config/site.yaml").write_text(yaml.safe_dump(site))
    item_path, key_path = root / "data/items/test/items.jsonl", root / "data/keys/test/keys.jsonl"
    for path, rows in ((item_path, items), (key_path, keys)):
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    manifest = dict(set="test", seed=protocol.seed,
                    items_sha256=sha256(item_path.read_bytes()), keys_sha256=sha256(key_path.read_bytes()),
                    counts=dict(feature=6, background=1, dev=1), skipped=[])
    (item_path.parent / "manifest.json").write_text(json.dumps(manifest))
    lock_dir = root / "data/locks"
    lock_dir.mkdir()
    frozen = dict(lock_id="protocol_1", created_at="2026-11-02T00:00:00Z",
                  files={name: sha256((root / name).read_bytes()) for name in lock.LOCK_FILES})
    (lock_dir / "protocol_1.lock.json").write_text(json.dumps(frozen))
    run_dir = root / "runs/test"
    run_dir.mkdir(parents=True)
    for spec in specs:
        rows = []
        for i, item in enumerate(items):
            for repeat in range(1, 4 if spec["route"] == "codex_cli" else 2):
                picks = ["A1"] if i < 3 else ["D4"]
                answer = dict(cells=[dict(cell=cell, shape="ring or curve") for cell in picks],
                              description="Synthetic description.", confidence="low")
                rows.append(dict(run_id=f"{spec['id']}-{item['item_id']}-{repeat}", set="test",
                    item_id=item["item_id"], reader_id=spec["id"], route=spec["route"], model=spec["model"],
                    settings=spec["settings"], settings_sha256=snapshot_hash({k: spec[k] for k in ("route", "model", "settings")}), tool_version="synthetic 1",
                    repeat=repeat, scored=item["kind"] != "dev", lock_id="protocol_1" if item["kind"] != "dev" else None,
                    image_sha256=item["image_sha256"], prompt_sha256=sha256(item_prompt(item, layers[item["layer_id"]]).encode()),
                    schema_sha256=sha256((root / "config/prompts/locate_describe_v1.schema.json").read_bytes()),
                    started_at="2026-11-02T01:00:00Z", latency_s=1, raw_output=json.dumps(answer), answer=answer,
                    valid=True, tool_used=False, error=None, repaired=False, violations=[], tool_events=[], meta={}))
        (run_dir / f"{spec['id']}.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    monkeypatch.setattr(report, "ROOT_DIR", root)
    monkeypatch.setattr(lock, "ROOT_DIR", root)
    from readbench import runner
    monkeypatch.setattr(runner, "ROOT_DIR", root)
    monkeypatch.setattr(runner, "CONFIG_DIR", root / "config")
    return root
