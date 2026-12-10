"""Registration diagnostics and expert polygon overlays for human review."""

import csv
import json

import numpy as np
from PIL import Image, ImageDraw
from skimage.filters import sobel
from skimage.registration import phase_cross_correlation

from ..config import ROOT_DIR, load_sets, load_site
from .features import load_feature_geoms
from .render import Bounds, render_window


def measure_offset(layer_a, layer_b, bounds: Bounds, px: int = 1000) -> tuple[float, float, float]:
    a, b = render_window(layer_a, bounds, px), render_window(layer_b, bounds, px)
    valid = a.valid & b.valid
    gradients = []
    for result in (a, b):
        grey = result.rgb @ np.array([0.299, 0.587, 0.114])
        gradients.append(np.where(valid, sobel(grey), 0))
    if any(np.std(gradient) < 1e-8 for gradient in gradients):
        raise ValueError("Insufficient texture for registration")
    shift, error, _ = phase_cross_correlation(*gradients, upsample_factor=10)
    return float(shift[1] * bounds.width / px), float(-shift[0] * bounds.height / px), float(error)


def reference_layer(layer, available):
    same, other = ("apr_rgb", "dec_rgb") if layer.month == "apr" else ("dec_rgb", "apr_rgb")
    if layer.id != same and same in available:
        return same
    return other if other in available and layer.id != other else None


def run_qa(set_id: str):
    site = load_site(check_paths=True)
    layers = {layer.id: layer for layer in site.layers}
    root = ROOT_DIR / "data"
    windows = json.loads((root / "keys" / set_id / "windows.json").read_text())["windows"]
    items = [json.loads(line) for line in (root / "items" / set_id / "items.jsonl").read_text().splitlines()]
    keys = {row["item_id"]: row for row in map(json.loads, (root / "keys" / set_id / "keys.jsonl").read_text().splitlines())}
    available = set(load_sets()[set_id].layers)
    rows = []
    for layer_id in sorted({item["layer_id"] for item in items}):
        reference = reference_layer(layers[layer_id], available)
        if reference is None:
            continue
        selected = [window for window in windows if window["kind"] == "feature"
                    and {reference, layer_id} <= set(window["layers"])][:3]
        for window in selected:
            dx, dy, error = measure_offset(layers[reference], layers[layer_id], Bounds(*window["bounds_bng"]))
            rows.append({"reference_layer": reference, "layer_id": layer_id, "window_id": window["window_id"],
                         "dx_m": dx, "dy_m": dy, "error": error})
    output = root / "qa" / set_id
    output.mkdir(parents=True, exist_ok=True)
    path = output / "registration.csv"
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["reference_layer", "layer_id", "window_id", "dx_m", "dy_m", "error"])
        writer.writeheader()
        writer.writerows(rows)
    geoms = load_feature_geoms(site.features_path)
    for item in items:
        feature_id = keys[item["item_id"]]["feature"]
        if feature_id is None:
            continue
        image = Image.open(ROOT_DIR / item["image"]).convert("RGB")
        draw = ImageDraw.Draw(image)
        bounds, px = Bounds(*item["bounds_bng"]), item["px"]
        margin = (image.width - px) // 2
        geometry = geoms[feature_id]
        polygons = list(geometry.geoms) if geometry.geom_type == "MultiPolygon" else [geometry]
        for polygon in polygons:
            for ring in [polygon.exterior, *polygon.interiors]:
                points = [(margin + (x - bounds.xmin) / bounds.width * px,
                           margin + (bounds.ymax - y) / bounds.height * px) for x, y in ring.coords]
                draw.line(points, fill="white", width=5)
                draw.line(points, fill="red", width=3)
        image.save(output / f"overlay_{item['item_id']}.png")
    return path, rows
