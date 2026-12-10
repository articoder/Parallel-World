"""T0.3: locked configuration, visibility rules and reader selection."""

import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator
from pydantic import ValidationError

from readbench.config import (
    CONFIG_DIR,
    Layer,
    ReaderSpec,
    expectation,
    load_features,
    load_protocol,
    load_readers,
    load_sets,
    load_site,
    select_readers,
)


@pytest.mark.parametrize(
    ("feature_id", "index", "month", "expected"),
    [
        (5, "NIR", "apr", "visible"),
        (5, "NIR", "dec", "not_visible"),
        (5, "RGB", "apr", "not_reported"),
        (6, "RE", "dec", "visible"),
        (6, "RE", "apr", "not_visible"),
        (1, "RGB", "apr", "not_reported"),
        (8, "NDRE", "dec", "visible"),
    ],
)
def test_expectation(feature_id, index, month, expected):
    feature = next(f for f in load_features() if f.id == feature_id)
    layer = Layer(
        id="synthetic", path="synthetic.tif", kind="band_grey" if index in {"NIR", "RE"} else "index_grey",
        index=index, month=month, survey="Synthetic test",
    )
    assert expectation(feature, layer) == expected


def test_features_and_shapes():
    features = load_features()
    shapes = yaml.safe_load((CONFIG_DIR / "features.yaml").read_text())["shapes"]
    assert len(features) == 10
    assert {feature.id for feature in features} == set(range(1, 11))
    for feature in features:
        assert feature.shape_ok
        assert set(feature.shape_ok) <= set(shapes)


def test_site_uses_mirror_and_real_paths_exist():
    site = load_site(check_paths=True)
    root = Path("/Users/jiajiezhang/Data/parallel-worlds")
    mirror = root / "Shared_Data"
    assert site.crs == "EPSG:27700"
    assert site.features_path == mirror / "Interpretation/Features_Pre_ex_poly.shp"
    v1 = load_sets()["v1"].layers
    for layer in site.layers:
        if layer.id in v1:
            assert layer.path.is_relative_to(mirror)
            assert layer.source == "survey_product"
        elif layer.source == "report_figure":
            assert layer.path.is_relative_to(root / "report_figures/geotiff")
        else:
            assert any(layer.path.is_relative_to(root / p) for p in ("Shared_Data_ReadingBench_v2", "derived"))
    assert all(path.is_relative_to(root / "report_figures/vectors") for path in site.known_features_paths)


def test_missing_paths_listed(tmp_path):
    data = yaml.safe_load((CONFIG_DIR / "site.yaml").read_text())
    missing = [tmp_path / name for name in ("features.shp", "apr.tif", "dec.tif", "known.gpkg")]
    data["features_path"] = str(missing[0])
    for layer, path in zip(data["layers"], missing[1:3]):
        layer["path"] = str(path)
    data["known_features_paths"] = [str(missing[3])]
    config_path = tmp_path / "site.yaml"
    config_path.write_text(yaml.safe_dump(data))
    assert load_site(path=config_path).features_path == missing[0]
    with pytest.raises(FileNotFoundError) as exc:
        load_site(check_paths=True, path=config_path)
    assert all(str(path) in str(exc.value) for path in missing)


def test_v1_reader_scope():
    from readbench.config import set_readers

    readers = {reader.id: reader for reader in load_readers()}
    assert readers["qwen38_27b"].enabled is False
    assert readers["gemma4_31b"].enabled is False
    assert readers["gemini38_flash"].enabled is True
    assert readers["gemini38_flash"].model == "gemini-3.8-flash-high"
    assert readers["gemini38_flash"].settings["effort"] == "high"
    selected = set_readers("v1")
    assert [reader.id for reader in selected] == [
        "gpt61_sol", "opus55", "gpt6_astra", "gemini38_flash", "cnn_convnext", "brightness"
    ]
    assert not any(reader.route == "ollama" for reader in selected)
    assert [reader.id for reader in select_readers("opus55")] == ["opus55"]
    astra = readers["gpt6_astra"]
    assert astra.model == "gpt-6-astra"
    assert astra.settings["reasoning_effort"] == "xhigh"


@pytest.mark.parametrize("reader_id", ["qwen38_27b", "gemma4_31b"])
def test_disabled_reader_rejected(reader_id):
    with pytest.raises(ValueError, match="Phase L"):
        select_readers(reader_id)


def test_repaired_subscription_reader_selected():
    selected = select_readers("gemini38_flash")
    assert len(selected) == 1
    assert selected[0].model == "gemini-3.8-flash-high"
    assert selected[0].settings["effort"] == "high"


def test_unknown_reader_rejected():
    with pytest.raises(ValueError, match="unknown_reader"):
        select_readers("unknown_reader")


def test_reader_defaults_and_notes():
    reader = ReaderSpec(id="test", route="codex_cli", model="test", settings={})
    assert reader.enabled is True
    assert reader.notes is None
    assert reader.model_copy(update={"notes": "Memory disabled by Jiajie."}).notes


def test_protocol_and_sets_load():
    protocol = load_protocol()
    assert protocol.render.image_px == 1000
    assert protocol.render.label_mode == "margin"
    assert protocol.runs.repeats_vlm == 3
    assert protocol.windows.control_grid_step_m == 2
    assert protocol.windows.background.count == 4
    assert protocol.windows.background.size_m == 60
    assert protocol.windows.dev.count == 2
    assert protocol.windows.dev.layers == ["apr_rgb"]
    sets = load_sets()
    assert sets["v1"].per_feature == "all"
    assert sets["v1"].layers == ["apr_rgb", "dec_ndre_ndvi_clr"]
    assert set(sets["v1"].layers) <= {layer.id for layer in load_site().layers}
    assert sets["v2"].per_feature == "report"


def test_invalid_layer_rejected():
    data = load_site().layers[0].model_dump()
    data["month"] = "nov"
    with pytest.raises(ValidationError):
        Layer.model_validate(data)


def test_prompt_and_schema_ready():
    prompt_dir = CONFIG_DIR / "prompts"
    prompt = (prompt_dir / "locate_describe_v1.txt").read_text().format(
        layer_description="a true-colour (RGB) orthophoto", survey="April 2024", size_m=90
    )
    assert "90 by 90 metres" in prompt
    assert '{"cells":' in prompt
    for name in ("locate_describe_v1", "gridcheck_v1"):
        schema = json.loads((prompt_dir / f"{name}.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        assert (prompt_dir / f"{name}.txt").read_text().strip()
    schema = json.loads((prompt_dir / "locate_describe_v1.schema.json").read_text())
    Draft202012Validator(schema).validate(
        {"cells": [], "description": "Grassland.", "confidence": "low"}
    )


def test_layer_source_and_hillshade_description():
    from readbench.config import Layer
    from readbench.runner import layer_description

    layer = Layer(id="dem", path="dem.tif", kind="hillshade", index="DEM", month="dec", survey="Survey")
    assert layer.source == "survey_product"
    assert layer.lighting is None
    assert layer_description(layer) == "a shaded relief image made from a digital elevation model"
    figure = layer.model_copy(update={"source": "report_figure", "lighting": "north-west"})
    assert layer_description(figure) == layer_description(layer.model_copy(update={"kind": "dem"}))
