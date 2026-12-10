"""Read the original expert polygons without modifying them."""

from pathlib import Path

import geopandas as gpd
from shapely import union_all
from shapely.geometry.base import BaseGeometry


def load_feature_geoms(shp_path: Path | str) -> dict[int, BaseGeometry]:
    rows = gpd.read_file(shp_path)
    if rows.crs is None or rows.crs.to_epsg() != 27700:
        raise ValueError("Feature polygons must use EPSG:27700")
    geoms = {
        int(context): union_all(group.geometry)
        for context, group in rows.groupby(rows["Ctx_id"].astype(int))
    }
    if any(geom.is_empty or not geom.is_valid for geom in geoms.values()):
        raise ValueError("Feature polygons contain empty or invalid geometry")
    return geoms


def feature_extent_m(geom: BaseGeometry) -> float:
    xmin, ymin, xmax, ymax = geom.bounds
    return max(xmax - xmin, ymax - ymin)
