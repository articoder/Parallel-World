"""Convert expert geometry to ordered grid answers."""

import geopandas as gpd
from shapely import union_all
from shapely.geometry.base import BaseGeometry

from .grid import cell_polygons
from .render import Bounds


def overlap_fractions(bounds: Bounds, geom: BaseGeometry, n: int = 4) -> dict[str, float]:
    return {
        name: float(geom.intersection(cell).area / cell.area)
        for name, cell in cell_polygons(bounds, n).items()
    }


def key_cells(bounds: Bounds, geom: BaseGeometry, n: int = 4, min_frac: float = 0.005) -> list[str]:
    return [name for name, fraction in overlap_fractions(bounds, geom, n).items() if fraction >= min_frac]


def load_known_features(paths, line_buffer_m):
    if not paths:
        return None
    pieces = []
    for path in paths:
        data = gpd.read_file(path)
        if data.crs is None or data.crs.to_epsg() != 27700:
            raise ValueError("Known features must use EPSG:27700")
        for geom in data.geometry:
            if geom is None or geom.is_empty or not geom.is_valid:
                raise ValueError("Known features contain empty or invalid geometry")
            if geom.geom_type in {"LineString", "MultiLineString"}:
                pieces.append(geom.buffer(line_buffer_m))
            elif geom.geom_type in {"Polygon", "MultiPolygon"}:
                pieces.append(geom)
            else:
                raise ValueError(f"Unexpected known-feature geometry: {geom.geom_type}")
    return union_all(pieces)


def lenient_cells(bounds, strict, known, n=4, min_frac=0.005):
    if known is None:
        return None
    fractions = overlap_fractions(bounds, known, n)
    return [cell for cell, fraction in fractions.items() if cell in strict or fraction >= min_frac]
