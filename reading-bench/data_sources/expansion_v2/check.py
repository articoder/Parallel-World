"""Check the expansion mirror and crop its F8 layers; never write to v1."""
import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from osgeo import gdal, osr
from PIL import Image, ImageDraw
from shapely.geometry import box
from skimage.filters import sobel
from skimage.registration import phase_cross_correlation

from readbench.config import Layer, ROOT_DIR, load_protocol, load_site
from readbench.geo import render
from readbench.geo.features import load_feature_geoms
from readbench.geo.placement import PlacementError, place_feature_window
from readbench.geo.render import Bounds, RenderResult, _warp, coverage_grid, render_window as bench_render
from readbench.items import layer_bounds

HERE = Path(__file__).resolve().parent
NEW_MIRROR = Path.home() / "Data/parallel-worlds/Shared_Data_ReadingBench_v2/Veg_indices"
OUTPUT = ROOT_DIR / "data/qa/expansion_v2"


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def metadata(path):
    ds = gdal.Open(str(path), gdal.GA_ReadOnly)
    sr = ds.GetSpatialRef()
    t = ds.GetGeoTransform()
    world = [float(x) for x in path.with_suffix(".tfw").read_text().split()]
    # World files encode the centre of the top-left pixel; GDAL uses the corner.
    tfw = [world[4] - (world[0] + world[2])/2, world[0], world[2],
           world[5] - (world[1] + world[3])/2, world[1], world[3]]
    colours = [gdal.GetColorInterpretationName(b.GetColorInterpretation()) for b in ds]
    equal_rgb = None
    if colours[:3] == ["Red", "Green", "Blue"]:
        rgb = [ds.GetRasterBand(i).ReadAsArray(buf_xsize=256, buf_ysize=256) for i in (1, 2, 3)]
        equal_rgb = bool(np.array_equal(rgb[0], rgb[1]) and np.array_equal(rgb[0], rgb[2]))
    return {
        "rgb_channels_equal_256px_sample": equal_rgb,
        "driver": ds.GetDriver().ShortName,
        "size_xy": [ds.RasterXSize, ds.RasterYSize],
        "crs_name": sr.GetName() if sr else None,
        "crs_code": sr.GetAuthorityCode(None) if sr else None,
        "transform": t,
        "tfw_max_difference_in_source_units": max(abs(a-b) for a, b in zip(t, tfw)),
        "bands": [{
            "type": gdal.GetDataTypeName(b.DataType),
            "colour": gdal.GetColorInterpretationName(b.GetColorInterpretation()),
            "nodata": str(b.GetNoDataValue()) if b.GetNoDataValue() is not None else None,
            "mask_flags": b.GetMaskFlags(),
            "overviews": b.GetOverviewCount(),
        } for b in ds],
    }


def source_check():
    site = load_site(check_paths=True)
    apr = next(x for x in site.layers if x.id == "apr_rgb")
    spec = json.loads((HERE / "sources.json").read_text())
    ready = {}
    manifest = []
    for row in spec["layers"]:
        p = apr.path if row.get("existing") else NEW_MIRROR / row["path"]
        checks = []
        for f, expected in zip((p, p.with_suffix(".tfw"), p.with_suffix(".tif.aux.xml")), row["bytes"]):
            actual = f.stat().st_size if f.is_file() else None
            digest = None
            if actual == expected:
                with f.open("rb") as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
            checks.append({"source": f"Veg_indices/{Path(row['path']).parent}/{f.name}",
                           "local_path": str(f), "expected_bytes": expected, "bytes": actual,
                           "sha256": digest, "status": "exact" if digest else "absent" if actual is None else "mismatch"})
        entry = {**row, "files": checks}
        manifest.append(entry)
        if not all(f["status"] == "exact" for f in checks):
            continue
        entry["raster"] = metadata(p)
        layer = Layer(id=row["id"], path=p, kind=row["kind"], index=row["index"], month=row["month"],
                      survey="April 2024" if row["month"] == "apr" else "December 2023")
        entry["bounds_bng"] = layer_bounds(layer).as_tuple()
        ready[layer.id] = layer
    dump(HERE / "manifest.json", {"source": spec["sharepoint_folder"], "layers": manifest})
    return site, ready


def render_window(layer, bounds, px):
    if layer.id != "dec_rgb":
        return bench_render(layer, bounds, px)
    # This source has explicit RGB in bands 1–3, four unlabelled bands
    # and alpha in band 8. Map the full UInt16 range to Byte for QA.
    source = gdal.Open(str(layer.path), gdal.GA_ReadOnly)
    assert source.GetRasterBand(1).DataType == gdal.GDT_UInt16
    assert [source.GetRasterBand(i).GetColorInterpretation() for i in (1, 2, 3)] == [
        gdal.GCI_RedBand, gdal.GCI_GreenBand, gdal.GCI_BlueBand]
    assert source.GetRasterBand(source.RasterCount).GetColorInterpretation() == gdal.GCI_AlphaBand
    ds = _warp(layer, bounds, px, px)
    valid = ds.GetRasterBand(ds.RasterCount).ReadAsArray() > 0
    rgb = np.stack([ds.GetRasterBand(i).ReadAsArray() for i in (1, 2, 3)], axis=-1)
    rgb = np.rint(rgb.astype(np.float32) / 257).astype(np.uint8)
    rgb[~valid] = 0
    return RenderResult(rgb=rgb, valid=valid)


def save_crop(path, result, bounds):
    px = result.valid.shape[0]
    ds = gdal.GetDriverByName("GTiff").Create(str(path), px, px, 4, gdal.GDT_Byte,
                                               options=["COMPRESS=DEFLATE", "PHOTOMETRIC=RGB", "ALPHA=YES"])
    ds.SetGeoTransform((bounds.xmin, bounds.width / px, 0, bounds.ymax, 0, -bounds.height / px))
    ref = osr.SpatialReference()
    ref.ImportFromEPSG(27700)
    ds.SetSpatialRef(ref)
    for i in range(3):
        ds.GetRasterBand(i+1).WriteArray(result.rgb[:, :, i])
    ds.GetRasterBand(4).WriteArray(result.valid.astype("uint8") * 255)
    ds = None
    check = gdal.Open(str(path), gdal.GA_ReadOnly)
    assert (check.RasterXSize, check.RasterYSize, check.GetSpatialRef().GetAuthorityCode(None)) == (px, px, "27700")
    assert np.allclose(check.GetGeoTransform(), (bounds.xmin, bounds.width/px, 0, bounds.ymax, 0, -bounds.height/px),
                       rtol=0, atol=1e-9)
    assert np.array_equal(check.GetRasterBand(4).ReadAsArray() > 0, result.valid)


def edge(result):
    return sobel(result.rgb @ np.array([0.299, 0.587, 0.114]))


def registration(a, b, bounds):
    # Whole-window diagnostic and four interior patches; no change to source shift.
    px = a.valid.shape[0]
    a_edge, b_edge = edge(a), edge(b)
    valid = a.valid & b.valid
    pairs = []
    slices = {"all": (slice(None), slice(None))}
    for i, ys in enumerate((slice(px//10, px//2), slice(px//2, 9*px//10))):
        for j, xs in enumerate((slice(px//10, px//2), slice(px//2, 9*px//10))):
            slices[f"{'south' if i else 'north'}_{'east' if j else 'west'}"] = (ys, xs)
    for name, s in slices.items():
        mask = valid[s]
        x, y = [np.where(mask, v[s], 0) for v in (a_edge, b_edge)]
        if not mask.any() or min(x[mask].std(), y[mask].std()) < 1e-8:
            continue
        shift, _, _ = phase_cross_correlation(x, y, upsample_factor=10)
        dy, dx = float(-shift[0]*bounds.height/px), float(shift[1]*bounds.width/px)
        pairs.append({"patch": name, "dx_m": dx, "dy_m": dy, "length_m": float(np.hypot(dx, dy)),
                      "zero_shift_gradient_correlation": float(np.corrcoef(x[mask], y[mask])[0, 1])})
    return pairs


def compare(ready, site, partial):
    protocol = load_protocol()
    px, threshold = protocol.render.image_px, protocol.render.min_valid_frac
    required = ("apr_rgb", "dec_rgb", "ndre_apr", "ndre_dec")
    missing = [k for k in required if k not in ready]
    geoms = load_feature_geoms(site.features_path)
    f8 = geoms[8]
    windows = json.loads((ROOT_DIR / "data/keys/v1/windows.json").read_text())["windows"]
    old = {row["feature"]: Bounds(*row["bounds_bng"]) for row in windows if row["kind"] == "feature"}
    relevant = {"nir_apr": [5], "nir_dec": [5], "arvi_apr": [4, 5]}
    stage = "f8_partial" if missing else "f8"
    out = OUTPUT / stage
    out.mkdir(parents=True, exist_ok=True)
    render.STRETCH_PATH = OUTPUT / "stretch.json"
    other = {}
    for key, features in relevant.items():
        if key not in ready:
            continue
        other[key] = {}
        for fid in features:
            b = old[fid]
            sample = render_window(ready[key], b, px)
            ref_id = "dec_rgb" if "dec_rgb" in ready else "apr_rgb"
            ref = render_window(ready[ref_id], b, px)
            other[key][str(fid)] = {
                "bounds_bng": b.as_tuple(), "valid_fraction": float(sample.valid.mean()),
                "reference_layer": ref_id, "reference_valid_fraction": float(ref.valid.mean()),
                "relative_offset_without_correction": registration(ref, sample, b)
                if min(ref.valid.mean(), sample.valid.mean()) >= threshold else [],
            }
            if ready[key].month == "apr" and ref_id != "apr_rgb":
                apr = render_window(ready["apr_rgb"], b, px)
                if min(apr.valid.mean(), sample.valid.mean()) >= threshold:
                    row = other[key][str(fid)]
                    row["same_flight_april_rgb_offset"] = registration(apr, sample, b)
                    if fid != 5:
                        continue
                    # Fit away from F5, then check F5 against both RGB images.
                    controls = {}
                    for w in windows:
                        if w["feature"] not in (1, 7) and w["window_id"] != "w_05":
                            continue
                        cb = Bounds(*w["bounds_bng"])
                        ca = render_window(ready["apr_rgb"], cb, px)
                        ci = render_window(ready[key], cb, px)
                        if min(ca.valid.mean(), ci.valid.mean()) >= threshold:
                            est = registration(ca, ci, cb)
                            if est:
                                controls[w["window_id"]] = [est[0]["dx_m"], est[0]["dy_m"]]
                    row["same_flight_control_shifts_m"] = controls
                    if len(controls) < 3:
                        continue
                    offsets = np.array(list(controls.values()))
                    shift = np.median(offsets, axis=0)
                    if np.max(np.linalg.norm(offsets-shift, axis=1)) > 0.5:
                        continue
                    trial = render_window(ready[key].model_copy(update={"shift_m": tuple(shift)}), b, px)
                    row["qa_shift_m"] = shift.tolist()
                    row["qa_shift_valid_fraction"] = float(trial.valid.mean())
                    row["qa_shift_against_apr_rgb"] = registration(apr, trial, b)
                    row["qa_shift_against_dec_rgb"] = registration(ref, trial, b)
    if other:
        dump(OUTPUT / "other_window_qa.json", other)
    if missing and not partial:
        print(f"Cannot test all four layers, missing: {missing}")
        return
    layers = [ready[k] for k in required if k in ready]
    reference_id = "dec_rgb" if "dec_rgb" in ready else "apr_rgb"
    selected = old[8]
    def test(bounds):
        return {x.id: render_window(x, bounds, px) for x in layers}

    def passes(crops):
        return all(crop.valid.mean() >= threshold for crop in crops.values())

    crops = test(selected)
    v1_fractions = {k: float(v.valid.mean()) for k, v in crops.items()}
    selection = "v1 F8 window"
    if not missing and not passes(crops):
        grids = [coverage_grid(x, layer_bounds(x)) for x in layers]

        def accepted(w):
            return all(g.fraction(w) >= threshold for g in grids) and passes(test(w))

        try:
            selected = place_feature_window(f8, old[8].width, np.random.default_rng([protocol.seed, 8]),
                                            accepted, margin_m=protocol.windows.placement_margin_m,
                                            max_tries=protocol.windows.max_tries)
            selection = "first alternative passing locked seed and coverage constraints"
            crops = test(selected)
        except PlacementError:
            selection = "no passing seeded window; v1 diagnostic only"

    summary = {"window_selection": selection, "bounds_bng": selected.as_tuple(), "size_m": selected.width,
               "size_px": px, "min_valid_fraction": threshold, "missing_layers": missing,
               "dec_rgb_qa_display": "bands 1–3; round(UInt16 / 257); source alpha" if "dec_rgb" in ready else None,
               "v1_window_valid_fraction": v1_fractions,
               "four_layers_pass_coverage": not missing and passes(crops), "reference_layer": reference_id,
               "F8_polygon_area_fraction_in_window": f8.intersection(box(*selected.as_tuple())).area/f8.area,
               "common_valid_fraction": float(np.logical_and.reduce([v.valid for v in crops.values()]).mean()),
               "layers": {}}
    def deliver(crops, dest):
        dest.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGB", (1040, 1090 if len(crops)>2 else 545), "white")
        draw = ImageDraw.Draw(sheet)
        rows = {}
        for i, (k, crop) in enumerate(crops.items()):
            save_crop(dest / f"{k}.tif", crop, selected)
            x, y = 10 + (i%2)*520, 10 + (i//2)*545
            sheet.paste(Image.fromarray(crop.rgb).resize((500, 500)), (x, y+25))
            draw.text((x, y), f"{k}: {crop.valid.mean():.2%} valid", fill="black")
            rows[k] = {"valid_fraction": float(crop.valid.mean()),
                       "registration_vs_reference": [] if k == reference_id else
                       registration(crops[reference_id], crop, selected)}
        sheet.save(dest / "contact-sheet.png")
        return rows

    summary["layers"] = deliver(crops, out)
    summary["additional_registration_pairs"] = {
        f"{a}__{b}": registration(crops[a], crops[b], selected)
        for a, b in combinations(crops, 2) if reference_id not in (a, b)
    }

    # Estimate optional translational corrections outside the F8 window.
    # Reproject and recheck F8 independently. Preserve the zero-shift results.
    controls = {w["window_id"]: Bounds(*w["bounds_bng"]) for w in windows
                if w["feature"] in (1, 5, 7) or w["window_id"] == "w_05"}
    refs = {wid: render_window(ready[reference_id], b, px) for wid, b in controls.items()}
    shifted, shifts = dict(crops), {}
    for layer in layers:
        if layer.id == reference_id:
            continue
        control_id, control_images = reference_id, refs
        # The same-flight RGB is a stronger tie for April NDRE than the
        # cross-season RGB. Only use it once its link to the reference is checked.
        if layer.id == "ndre_apr" and reference_id == "dec_rgb" and shifts["apr_rgb"]["shift_m"] is not None:
            control_id = "apr_rgb"
            bridge = ready[control_id].model_copy(update={"shift_m": tuple(shifts[control_id]["shift_m"])})
            control_images = {wid: render_window(bridge, b, px) for wid, b in controls.items()}
        samples = {}
        for wid, b in controls.items():
            cand = render_window(layer, b, px)
            if min(cand.valid.mean(), control_images[wid].valid.mean()) >= threshold:
                estimates = registration(control_images[wid], cand, b)
                if estimates:
                    samples[wid] = estimates[0]
        offsets = np.array([(e["dx_m"], e["dy_m"]) for e in samples.values()])
        row = {"control_reference": control_id, "control_estimates": samples,
               "shift_m": None, "status": "insufficient control windows"}
        shifts[layer.id] = row
        if len(offsets) < 3:
            continue
        median = np.median(offsets, axis=0)
        dispersion = float(np.max(np.linalg.norm(offsets-median, axis=1)))
        row.update(control_max_deviation_m=dispersion, status="inconsistent control offsets")
        if dispersion > 0.5:
            continue
        if np.linalg.norm(median) <= 0.5:
            baseline = summary["layers"][layer.id]["registration_vs_reference"]
            if baseline and baseline[0]["length_m"] <= 0.5:
                row.update(status="below correction threshold", shift_m=[0.0, 0.0])
            else:
                row["status"] = "F8 offset still needs review"
            continue
        trial = render_window(layer.model_copy(update={"shift_m": tuple(median)}), selected, px)
        residuals = registration(crops[reference_id], trial, selected)
        if residuals and residuals[0]["length_m"] <= 0.5 and trial.valid.mean() >= threshold:
            shifted[layer.id] = trial
            row.update(status="relative shift verified on F8", shift_m=median.tolist())
        else:
            row.update(status="candidate shift did not pass F8 verification", candidate_shift_m=median.tolist())
    summary["shift_checks"] = shifts
    summary["registration_requires_review"] = [
        k for k, v in shifts.items()
        if v["status"] not in {"relative shift verified on F8", "below correction threshold"}
    ]
    if any(v["status"] == "relative shift verified on F8" for v in shifts.values()):
        summary["after_qa_shifts"] = deliver(shifted, out / "relative_shift_qa")
        summary["after_qa_shift_common_valid_fraction"] = float(
            np.logical_and.reduce([v.valid for v in shifted.values()]).mean())
        summary["after_qa_shift_april_rgb_ndre_registration"] = (
            registration(shifted["apr_rgb"], shifted["ndre_apr"], selected)
            if "ndre_apr" in shifted else []
        )
    dump(out / "check.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--partial", action="store_true", help="Save a clearly labelled partial diagnostic")
    args = p.parse_args()
    site, ready = source_check()
    compare(ready, site, args.partial)
