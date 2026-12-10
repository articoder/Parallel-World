"""Prepare paired images and keys; publish only complete, validated sets."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import numpy as np
from osgeo import gdal
from PIL import Image

from .config import ROOT_DIR, expectation, load_features, load_protocol, load_sets, load_site
from .geo.features import feature_extent_m, load_feature_geoms
from .geo.grid import draw_item
from .geo.keys import lenient_cells, load_known_features, overlap_fractions
from .geo.placement import (
    PlacementError, place_background_windows, place_dev_windows, place_feature_window, window_size_m,
)
from .geo.render import Bounds, coverage_grid, render_window, valid_fraction


@dataclass
class BuildResult:
    counts: dict[str, int]
    skipped: list[dict]
    manifest: Path


def select_feature_layers(feature, layers, per_feature):
    if per_feature == "all":
        return list(layers)
    return [layer for layer in layers if layer.kind == "rgb" or any(
        expectation(feature, layer.model_copy(update={"month": month})) == "visible"
        for month in ("apr", "dec")
    )]


def layer_bounds(layer) -> Bounds:
    source = gdal.Open(str(layer.path), gdal.GA_ReadOnly)
    warped = gdal.AutoCreateWarpedVRT(source, None, "EPSG:27700")
    gt = warped.GetGeoTransform()
    dx, dy = layer.shift_m
    return Bounds(gt[0] + dx, gt[3] + warped.RasterYSize * gt[5] + dy,
                  gt[0] + warped.RasterXSize * gt[1] + dx, gt[3] + dy)


def _jsonl(rows) -> str:
    return "".join(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n" for row in rows)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _place_with_coverage(geom, size, rng, selected, protocol, feature_id):
    threshold = protocol.render.min_valid_frac
    maxima = {layer.id: 0.0 for layer in selected}
    skipped = []

    def acceptable(bounds):
        fractions = {layer.id: valid_fraction(layer, bounds) for layer in selected}
        for layer_id, fraction in fractions.items():
            maxima[layer_id] = max(maxima[layer_id], fraction)
        return all(fraction >= threshold for fraction in fractions.values())

    def place():
        return place_feature_window(geom, size, rng, acceptable,
                                    margin_m=protocol.windows.placement_margin_m,
                                    max_tries=protocol.windows.max_tries)

    try:
        return place(), selected, skipped
    except PlacementError:
        first_maxima = maxima.copy()

    def skip(layer):
        skipped.append({"feature": feature_id, "layer": layer.id, "reason": "insufficient_coverage",
                        "max_valid_frac": first_maxima[layer.id]})

    uncovered = [layer for layer in selected if first_maxima[layer.id] < threshold]
    for layer in uncovered:
        skip(layer)
    selected = [layer for layer in selected if layer not in uncovered]
    while selected:
        try:
            return place(), selected, skipped
        except PlacementError:
            # selected preserves sets.yaml order. Drop the later layer on a tie.
            drop = min(range(len(selected)), key=lambda i: (first_maxima[selected[i].id], -i))
            skip(selected.pop(drop))
    return None, [], skipped


def build_set(set_id: str) -> BuildResult:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", set_id):
        raise ValueError("Invalid set id")
    sets = load_sets()
    if set_id not in sets:
        raise ValueError(f"Unknown set: {set_id}")
    if sets[set_id].derived_from:
        return derive_set(set_id)
    spec, site, protocol = sets[set_id], load_site(check_paths=True), load_protocol()
    by_layer = {layer.id: layer for layer in site.layers}
    missing = [layer_id for layer_id in spec.layers if layer_id not in by_layer]
    if missing:
        raise ValueError(f"Missing configured layers for {set_id}: {', '.join(missing)}")
    layers = [by_layer[layer_id] for layer_id in spec.layers]
    features = {feature.id: feature for feature in load_features()}
    geoms = load_feature_geoms(site.features_path)
    known = load_known_features(site.known_features_paths, protocol.keys.lenient_line_buffer_m)
    if set(features) != set(geoms):
        raise ValueError("Feature configuration and geometry ids differ")
    threshold = protocol.render.min_valid_frac
    windows, skipped = [], []
    for feature_id, feature in features.items():
        geom = geoms[feature_id]
        selected = select_feature_layers(feature, layers, spec.per_feature)
        if not selected:
            continue
        size = window_size_m(feature_extent_m(geom), protocol.windows.size_factor,
                             protocol.windows.size_min_m, protocol.windows.size_max_m)
        rng = np.random.default_rng([protocol.seed, feature_id])
        bounds, selected, feature_skips = _place_with_coverage(geom, size, rng, selected, protocol, feature_id)
        skipped.extend(feature_skips)
        if bounds is None:
            continue
        windows.append({"kind": "feature", "feature": feature_id, "bounds": bounds, "layers": selected})

    footprints = [layer_bounds(layer) for layer in layers]
    site_bounds = Bounds(min(b.xmin for b in footprints), min(b.ymin for b in footprints),
                         max(b.xmax for b in footprints), max(b.ymax for b in footprints))
    feature_windows = [window["bounds"] for window in windows]

    def control_layers(count, start):
        return [[layers[int(i)] for i in np.random.default_rng([protocol.seed, start + k]).choice(
            len(layers), size=min(len(layers), protocol.windows.background.layers_per_window), replace=False
        )] for k in range(count)]

    grids = {layer.id: coverage_grid(layer, site_bounds) for layer in layers}

    def coverage(groups, *, exact=False):
        checks = {}
        result = []
        for group in groups:
            key = tuple(sorted(layer.id for layer in group))
            if key not in checks:
                checks[key] = lambda bounds, group=group: all(
                    (valid_fraction(layer, bounds) if exact else grids[layer.id].fraction(bounds)) >= threshold
                    for layer in group
                )
            result.append(checks[key])
        return result

    bg_layers = control_layers(protocol.windows.background.count, 100)
    bg = place_background_windows(geoms, feature_windows, site_bounds, protocol,
                                  np.random.default_rng([protocol.seed, 100]), is_ok=coverage(bg_layers),
                                  confirm_ok=coverage(bg_layers, exact=True))
    missing_dev = [layer_id for layer_id in protocol.windows.dev.layers if layer_id not in by_layer]
    if missing_dev:
        raise ValueError(f"Missing dev layers: {', '.join(missing_dev)}")
    dev_layers = [[by_layer[layer_id] for layer_id in protocol.windows.dev.layers]
                  for _ in range(protocol.windows.dev.count)]
    dev = place_dev_windows(geoms, feature_windows, site_bounds, protocol,
                            np.random.default_rng([protocol.seed, 200]), background_windows=bg,
                            is_ok=coverage(dev_layers), confirm_ok=coverage(dev_layers, exact=True))
    for kind, bounds_list, groups in (("background", bg, bg_layers), ("dev", dev, dev_layers)):
        windows.extend({"kind": kind, "feature": None, "bounds": bounds, "layers": selected}
                       for bounds, selected in zip(bounds_list, groups))
    window_order = np.random.default_rng([protocol.seed, 2000]).permutation(len(windows))
    for index, original in enumerate(window_order, 1):
        windows[int(original)]["window_id"] = f"w_{index:02d}"
    pairs = [(window, layer) for window in windows for layer in window["layers"]]
    order = np.random.default_rng([protocol.seed, 3000]).permutation(len(pairs))
    data_root = ROOT_DIR / "data"
    data_root.mkdir(parents=True, exist_ok=True)
    counts = {"feature": 0, "background": 0, "dev": 0}
    with tempfile.TemporaryDirectory(prefix=".build_", dir=data_root) as temporary:
        staging = Path(temporary)
        for kind in ("items", "tiles", "keys"):
            (staging / kind / set_id).mkdir(parents=True)
        item_rows, key_rows = [], []
        for number, pair_index in enumerate(order, 1):
            window, layer = pairs[int(pair_index)]
            bounds, feature_id = window["bounds"], window["feature"]
            feature = features.get(feature_id)
            item_id = f"item_{number:03d}"
            tile_rel = Path("data/tiles") / set_id / f"{item_id}.png"
            image_rel = Path("data/items") / set_id / f"{item_id}.png"
            rendered = render_window(layer, bounds, protocol.render.image_px)
            tile = Image.fromarray(rendered.rgb)
            clean = tile.copy()
            clean.putalpha(Image.fromarray((rendered.valid * 255).astype(np.uint8)))
            clean.save(staging / "tiles" / set_id / tile_rel.name)
            image_path = staging / "items" / set_id / image_rel.name
            draw_item(tile, protocol).save(image_path)
            item_rows.append({
                "item_id": item_id, "set": set_id, "kind": window["kind"], "window_id": window["window_id"],
                "layer_id": layer.id, "bounds_bng": list(bounds.as_tuple()), "size_m": bounds.width,
                "px": protocol.render.image_px, "m_per_px": bounds.width / protocol.render.image_px,
                "image": str(image_rel), "tile": str(tile_rel), "image_sha256": _sha(image_path),
            })
            fractions = overlap_fractions(bounds, geoms[feature_id]) if feature else {}
            strict = [cell for cell, fraction in fractions.items() if fraction >= protocol.keys.min_overlap_frac]
            key_rows.append({
                "item_id": item_id, "feature": feature_id, "index": layer.index, "month": layer.month,
                "expectation": expectation(feature, layer) if feature else "not_reported",
                "key_strict": strict,
                "key_lenient": lenient_cells(bounds, strict, known, protocol.render.grid_n,
                                             protocol.keys.min_overlap_frac),
                "overlap_frac": {cell: frac for cell, frac in fractions.items() if frac > 0},
                "shape_ok": feature.shape_ok if feature else [], "confounds": feature.confounds if feature else [],
            })
            counts[window["kind"]] += 1
        items_path, keys_path = staging / "items" / set_id / "items.jsonl", staging / "keys" / set_id / "keys.jsonl"
        items_path.write_text(_jsonl(item_rows))
        keys_path.write_text(_jsonl(key_rows))
        (staging / "keys" / set_id / "windows.json").write_text(json.dumps({"windows": [
            {"window_id": w["window_id"], "kind": w["kind"], "feature": w["feature"],
             "bounds_bng": list(w["bounds"].as_tuple()), "layers": [l.id for l in w["layers"]]}
            for w in windows
        ], "skipped": skipped}, sort_keys=True, indent=2) + "\n")
        manifest = {"set": set_id, "seed": protocol.seed, "counts": counts, "skipped": skipped,
                    "items_sha256": _sha(items_path), "keys_sha256": _sha(keys_path)}
        (staging / "items" / set_id / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
        for kind in ("items", "tiles", "keys"):
            destination = data_root / kind / set_id
            destination.parent.mkdir(parents=True, exist_ok=True)
            if set_id == "v1" and destination.exists():
                # Retain identical files and the existing directory. The v1
                # rebuild only needs to replace key files and their manifest.
                for file in (staging / kind / set_id).iterdir():
                    old = destination / file.name
                    if not old.exists() or _sha(old) != _sha(file):
                        file.replace(old)
                continue
            if destination.exists():
                shutil.rmtree(destination)
            shutil.move(str(staging / kind / set_id), destination)
    return BuildResult(counts, skipped, data_root / "items" / set_id / "manifest.json")


def derive_set(set_id: str) -> BuildResult:
    sets = load_sets()
    spec = sets[set_id]
    source = spec.derived_from
    if source == set_id or source not in sets:
        raise ValueError("Invalid source set")
    if spec.layers != sets[source].layers or spec.per_feature != sets[source].per_feature:
        raise ValueError("Derived set layers and per_feature must match its source")
    origin = ROOT_DIR / "data/items" / source
    manifest = json.loads((origin / "manifest.json").read_text())
    if _sha(origin / "items.jsonl") != manifest["items_sha256"]:
        raise ValueError("Source item manifest hash changed")
    keys = ROOT_DIR / "data/keys" / source
    if _sha(keys / "keys.jsonl") != manifest["keys_sha256"]:
        raise ValueError("Source key manifest hash changed")
    rows = [dict(json.loads(line), set=set_id) for line in (origin / "items.jsonl").read_text().splitlines()]
    destination = ROOT_DIR / "data/items" / set_id
    destination.mkdir(parents=True, exist_ok=True)
    item_path = destination / "items.jsonl"
    item_path.write_text(_jsonl(rows))
    key_destination = ROOT_DIR / "data/keys" / set_id
    key_destination.mkdir(parents=True, exist_ok=True)
    for name in ("keys.jsonl", "windows.json"):
        shutil.copyfile(keys / name, key_destination / name)
    manifest.update(set=set_id, derived_from=source, items_sha256=_sha(item_path))
    path = destination / "manifest.json"
    path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    return BuildResult(manifest["counts"], manifest["skipped"], path)
