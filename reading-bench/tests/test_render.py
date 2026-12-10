"""T1.2: positional correctness and validity on synthetic GeoTIFFs."""

import json

import numpy as np
from pyproj import Transformer
import pytest

from readbench.config import Layer
from readbench.geo import render
from readbench.geo.render import Bounds, compute_stretch, render_window, valid_fraction


@pytest.fixture(autouse=True)
def isolated_stretch_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(render, "STRETCH_PATH", tmp_path / "stretch.json")


def layer(path, kind="band_grey", **kwargs):
    return Layer(id=path.stem, path=path, kind=kind, index="NIR", month="apr", survey="Synthetic", **kwargs)


def test_bng_bright_block_position(make_tiff):
    pixels = np.zeros((200, 200), dtype=np.uint8)
    pixels[90:100, 50:60] = 255
    path = make_tiff("bng.tif", pixels)
    result = render_window(layer(path), Bounds(533000, 104680, 533020, 104700), px=200)
    rows, cols = np.where(result.rgb[:, :, 0] > 200)
    assert (rows.min(), rows.max()) == (90, 99)
    assert (cols.min(), cols.max()) == (50, 59)
    assert result.rgb.dtype == np.uint8
    assert result.valid.all()


def test_wgs84_bright_block_centred(make_tiff):
    pixels = np.zeros((200, 200), dtype=np.uint8)
    pixels[98:103, 98:103] = 255
    transform = (-0.1144, 3e-7, 0, 50.8292, 0, -2e-7)
    path = make_tiff("wgs.tif", pixels, transform=transform, epsg=4326)
    east, north = Transformer.from_crs(4326, 27700, always_xy=True).transform(
        transform[0] + 100.5 * transform[1], transform[3] + 100.5 * transform[5]
    )
    result = render_window(layer(path), Bounds(east - 1, north - 1, east + 1, north + 1), px=100)
    yy, xx = np.where(result.rgb[:, :, 0] > 200)
    assert abs(xx.mean() - 49.5) <= 2
    assert abs(yy.mean() - 49.5) <= 2


def test_half_outside_source(make_tiff):
    path = make_tiff("half.tif", np.full((200, 200), 100, dtype=np.uint8))
    bounds = Bounds(533010, 104680, 533030, 104700)
    result = render_window(layer(path), bounds, px=200)
    assert 0.45 <= result.valid.mean() <= 0.55
    assert 0.45 <= valid_fraction(layer(path), bounds) <= 0.55


def test_alpha_and_nodata_masks(make_tiff):
    rgba = np.full((4, 200, 200), 255, dtype=np.uint8)
    rgba[3, :, :100] = 0
    path = make_tiff("alpha.tif", rgba)
    bounds = Bounds(533000, 104680, 533020, 104700)
    result = render_window(layer(path, kind="rgb"), bounds, px=200)
    assert not result.valid[:, :100].any()
    assert result.valid[:, 100:].all()
    values = np.full((200, 200), 100, dtype=np.uint8)
    values[:, :100] = 0
    result = render_window(layer(make_tiff("nodata.tif", values, nodata=0)), bounds, px=200)
    assert not result.valid[:, :100].any()
    assert result.valid[:, 100:].all()


def test_stretch_is_layer_wide_and_cached(make_tiff):
    values = np.tile(np.arange(200, dtype=np.uint8), (200, 1))
    spec = layer(make_tiff("stretch.tif", values))
    low, high = compute_stretch(spec)
    assert np.allclose((low, high), np.percentile(values, [2, 98]))
    assert compute_stretch(spec) == (low, high)
    assert json.loads(render.STRETCH_PATH.read_text())


def test_dem_ditch_visible(make_tiff):
    x = np.arange(200, dtype=np.float32)
    slope = np.tile(10 + 0.02 * x, (200, 1))
    slope[:, 90:110] -= 1.5
    path = make_tiff("dem.tif", slope)
    result = render_window(layer(path, kind="dem"), Bounds(533000, 104680, 533020, 104700), px=200)
    profile = result.rgb[20:-20, :, 0].mean(axis=0)
    background = np.mean(np.r_[profile[30:70], profile[130:170]])
    assert np.max(np.abs(profile[85:115] - background)) > 10
    assert result.valid.all()


def test_one_metre_coverage_grid(make_tiff):
    rgba = np.full((4, 200, 200), 255, dtype=np.uint8)
    rgba[3, :, :100] = 0
    spec = layer(make_tiff("coverage.tif", rgba), kind="rgb")
    grid = render.coverage_grid(spec, Bounds(533000, 104680, 533020, 104700))
    assert grid.fraction(Bounds(533000, 104680, 533020, 104700)) == pytest.approx(0.5)
    assert grid.fraction(Bounds(533010, 104680, 533020, 104700)) == 1.0


def test_hillshade_uses_the_original_grey_and_alpha(make_tiff):
    shade = np.full((200, 200), 90, dtype=np.uint8)
    shade[:, 100:] = 140
    alpha = np.full_like(shade, 255)
    alpha[:30] = 0
    path = make_tiff("hillshade.tif", np.stack([shade, shade, shade, alpha]))
    rendered = render_window(layer(path, kind="hillshade"), Bounds(533000, 104680, 533020, 104700), px=200)
    assert np.array_equal(rendered.valid, alpha > 0)
    assert np.array_equal(rendered.rgb, np.repeat(np.where(alpha, shade, 0)[:, :, None], 3, axis=2))
    assert not render.STRETCH_PATH.exists()
