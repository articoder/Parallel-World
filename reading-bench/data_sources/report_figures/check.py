"""Read-only check of the original report and all retained registration gates."""

import json
from pathlib import Path

import numpy as np
import pymupdf
from osgeo import gdal
from PIL import Image

from extract import MANIFEST, OUT, PDF, analyse, digest, pixels_sha


def main():
    saved = json.loads(MANIFEST.read_text())
    assert saved["pdf_sha256"] == digest(PDF), "Report PDF changed"
    with pymupdf.open(PDF) as doc:
        fresh, _, _, _ = analyse(doc)
    fresh = json.loads(json.dumps(fresh, allow_nan=False))
    for key in ("placements", "fits", "framework", "boundary_diagnostics", "duplicate"):
        assert saved[key] == fresh[key], f"Recomputed {key} differs from manifest"
    for row in saved["placements"]:
        stem = f"p{row['page']}_{row['panel']}_{row['role']}"
        for suffix, key in (("", "rgb_sha256"), ("_mask", "mask_sha256")):
            with Image.open(OUT / "raw" / f"{stem}{suffix}.png") as img:
                assert pixels_sha(np.asarray(img)) == row[key], stem
    assert saved["layers"].keys() == fresh["layers"].keys()
    count = 0
    for name, layer in saved["layers"].items():
        assert all(layer[k] == v for k, v in fresh["layers"][name].items()), name
        if layer["status"] == "drop":
            assert layer["drop_reasons"], name
            continue
        count += 1
        path = Path(layer["path"])
        assert layer["geotiff_sha256"] == digest(path), name
        ds = gdal.Open(str(path), gdal.GA_ReadOnly)
        assert ds.GetDriver().ShortName == "GTiff"
        assert ds.GetSpatialRef().GetAuthorityCode(None) == "27700", name
        assert ds.RasterCount == 4 and ds.GetMetadataItem("COMPRESSION", "IMAGE_STRUCTURE") == "DEFLATE", name
        for i, ci in enumerate((gdal.GCI_RedBand, gdal.GCI_GreenBand, gdal.GCI_BlueBand, gdal.GCI_AlphaBand), 1):
            band = ds.GetRasterBand(i)
            assert band.DataType == gdal.GDT_Byte and band.GetColorInterpretation() == ci, name
        tr = ds.GetGeoTransform()
        assert np.allclose([tr[1], tr[2], tr[4], tr[5]], [layer["pixel_m"], 0, 0, -layer["pixel_m"]]), name
        arr = ds.ReadAsArray()
        assert np.all(arr[:3, arr[3] == 0] == 0), name
        if layer["grey_fraction"] is not None:
            assert layer["grey_fraction"] >= .995 and np.all(np.ptp(arr[:3], axis=0) == 0), name
        else:
            assert layer["rgb_review"] == "No burnt-in annotations in full-panel preview", name
        print(f"{name}: pass")
    print(f"{count} GeoTIFFs verified; PDF, decoded raster/mask hashes and registration gates agree")


if __name__ == "__main__":
    main()
