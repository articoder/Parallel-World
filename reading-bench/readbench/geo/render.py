"""Render BNG windows from read-only GeoTIFF sources."""

from dataclasses import dataclass
import json
import math
from pathlib import Path

import numpy as np
from osgeo import gdal
from PIL import Image

from ..config import Layer, ROOT_DIR, load_protocol
from . import configure_local_proj

gdal.UseExceptions()
configure_local_proj()
STRETCH_PATH = ROOT_DIR / "data/qa/stretch.json"


@dataclass(frozen=True)
class Bounds:
    xmin: float
    ymin: float
    xmax: float
    ymax: float

    def __post_init__(self):
        if not all(math.isfinite(v) for v in self.as_tuple()) or self.width <= 0 or self.height <= 0:
            raise ValueError("Bounds must be finite and have positive width and height")

    @property
    def width(self) -> float:
        return self.xmax - self.xmin

    @property
    def height(self) -> float:
        return self.ymax - self.ymin

    def as_tuple(self) -> tuple[float, float, float, float]:
        return self.xmin, self.ymin, self.xmax, self.ymax


@dataclass
class RenderResult:
    rgb: np.ndarray
    valid: np.ndarray


@dataclass
class CoverageGrid:
    bounds: Bounds
    summed: np.ndarray

    def fraction(self, bounds: Bounds) -> float:
        x0, x1 = round(bounds.xmin - self.bounds.xmin), round(bounds.xmax - self.bounds.xmin)
        y0, y1 = round(self.bounds.ymax - bounds.ymax), round(self.bounds.ymax - bounds.ymin)
        area = (x1 - x0) * (y1 - y0)
        height, width = self.summed.shape[0] - 1, self.summed.shape[1] - 1
        x0, x1 = max(0, x0), min(width, x1)
        y0, y1 = max(0, y0), min(height, y1)
        if x1 <= x0 or y1 <= y0:
            return 0.0
        s = self.summed
        return float((s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0]) / area)


def coverage_grid(layer: Layer, bounds: Bounds) -> CoverageGrid:
    aligned = Bounds(math.floor(bounds.xmin), math.floor(bounds.ymin), math.ceil(bounds.xmax), math.ceil(bounds.ymax))
    ds = _warp(layer, aligned, int(aligned.width), int(aligned.height))
    valid = ds.GetRasterBand(ds.RasterCount).ReadAsArray() > 0
    summed = np.pad(valid.astype(np.int64), ((1, 0), (1, 0))).cumsum(axis=0).cumsum(axis=1)
    return CoverageGrid(aligned, summed)


def compute_stretch(layer: Layer) -> tuple[float, float]:
    percentiles = load_protocol().render.grey_stretch_percentiles
    stat = layer.path.stat()
    fingerprint = {"path": str(layer.path.resolve()), "size": stat.st_size, "mtime_ns": stat.st_mtime_ns,
                   "percentiles": list(percentiles)}
    cache = json.loads(STRETCH_PATH.read_text()) if STRETCH_PATH.exists() else {}
    entry = cache.get(layer.id)
    if entry and all(entry.get(k) == v for k, v in fingerprint.items()):
        return tuple(entry["range"])
    source = gdal.Open(str(layer.path), gdal.GA_ReadOnly)
    scale = min(1.0, 1024 / max(source.RasterXSize, source.RasterYSize))
    width, height = max(1, round(source.RasterXSize * scale)), max(1, round(source.RasterYSize * scale))
    band = source.GetRasterBand(1)
    values = band.ReadAsArray(buf_xsize=width, buf_ysize=height)
    valid = band.GetMaskBand().ReadAsArray(buf_xsize=width, buf_ysize=height) > 0
    valid &= np.isfinite(values)
    if not valid.any():
        raise ValueError(f"Layer {layer.id} has no valid pixels for stretch")
    limits = tuple(float(value) for value in np.percentile(values[valid], percentiles))
    source = None
    cache[layer.id] = {**fingerprint, "range": list(limits)}
    STRETCH_PATH.parent.mkdir(parents=True, exist_ok=True)
    STRETCH_PATH.write_text(json.dumps(cache, sort_keys=True, indent=2) + "\n")
    return limits


def _warp(layer: Layer, bounds: Bounds, width: int, height: int):
    dx, dy = layer.shift_m
    return gdal.Warp(
        "", str(layer.path), format="MEM", dstSRS="EPSG:27700",
        outputBounds=(bounds.xmin - dx, bounds.ymin - dy, bounds.xmax - dx, bounds.ymax - dy),
        width=width, height=height, resampleAlg="average", dstAlpha=True,
    )


def render_window(layer: Layer, bounds: Bounds, px: int = 1000) -> RenderResult:
    if px <= 0:
        raise ValueError("px must be positive")
    if layer.kind == "dem":
        resolution = load_protocol().render.dem_render_m
        ds = _warp(layer, bounds, math.ceil(bounds.width / resolution), math.ceil(bounds.height / resolution))
        valid = ds.GetRasterBand(ds.RasterCount).ReadAsArray() > 0
        hillshade = gdal.DEMProcessing(
            "", ds, "hillshade", format="MEM", azimuth=315, altitude=45, computeEdges=True
        )
        grey = np.asarray(Image.fromarray(hillshade.ReadAsArray()).resize((px, px), Image.Resampling.BILINEAR))
        valid = np.asarray(Image.fromarray(valid).resize((px, px), Image.Resampling.NEAREST), dtype=bool)
        rgb = np.repeat(grey[:, :, None], 3, axis=2)
    else:
        ds = _warp(layer, bounds, px, px)
        valid = ds.GetRasterBand(ds.RasterCount).ReadAsArray() > 0
        if layer.kind in {"rgb", "index_colour"}:
            rgb = np.stack([ds.GetRasterBand(i).ReadAsArray() for i in range(1, 4)], axis=-1)
            rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        elif layer.kind == "hillshade":
            rgb = np.repeat(ds.GetRasterBand(1).ReadAsArray()[:, :, None], 3, axis=2)
        else:
            values = ds.GetRasterBand(1).ReadAsArray()
            valid &= np.isfinite(values)
            low, high = compute_stretch(layer)
            if high > low:
                grey = np.clip((np.nan_to_num(values, nan=low) - low) / (high - low), 0, 1) * 255
            else:
                # A flat percentile range has no contrast; retain only above-range values.
                grey = np.where(values > low, 255, 0)
            rgb = np.repeat(grey.astype(np.uint8)[:, :, None], 3, axis=2)
    rgb = rgb.copy()
    rgb[~valid] = 0
    return RenderResult(rgb=rgb, valid=valid)


def valid_fraction(layer: Layer, bounds: Bounds) -> float:
    # Coverage does not require colour stretching or hillshade.
    ds = _warp(layer, bounds, 100, 100)
    return float(np.mean(ds.GetRasterBand(ds.RasterCount).ReadAsArray() > 0))
