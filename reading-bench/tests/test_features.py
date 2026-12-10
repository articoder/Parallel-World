"""T1.1: check the real polygons and union features by context number."""

import geopandas as gpd
import numpy as np
import pytest
from shapely import box, union_all

from readbench.config import load_site
from readbench.geo.features import feature_extent_m, load_feature_geoms


def test_real_feature_geometries():
    path = load_site().features_path
    rows = gpd.read_file(path)
    assert len(rows) == 19
    assert len(rows[rows.Ctx_id.astype(int) == 5]) == 6
    geoms = load_feature_geoms(path)
    assert set(geoms) == set(range(1, 11))
    assert all(geom.is_valid and not geom.is_empty for geom in geoms.values())
    assert geoms[5].equals(union_all(rows[rows.Ctx_id.astype(int) == 5].geometry))
    assert np.allclose(union_all(list(geoms.values())).bounds, (532919, 104600, 533114, 104928), atol=1)


def test_feature_extent():
    assert feature_extent_m(box(10, 20, 40, 100)) == 80


def test_rejects_wrong_crs(tmp_path):
    path = tmp_path / "wrong.gpkg"
    gpd.GeoDataFrame({"Ctx_id": [1]}, geometry=[box(0, 0, 1, 1)], crs=4326).to_file(path)
    with pytest.raises(ValueError, match="27700"):
        load_feature_geoms(path)
