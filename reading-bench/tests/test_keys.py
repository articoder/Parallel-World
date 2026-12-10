"""T1.4: ordered strict keys at the locked 0.5 per cent overlap threshold."""

import pytest
from shapely import GeometryCollection, box

from readbench.geo.keys import key_cells, overlap_fractions
from readbench.geo.render import Bounds


@pytest.mark.parametrize(
    ("geometry", "expected"),
    [(box(30, 55, 45, 70), ["B2"]), (box(45, 55, 55, 70), ["B2", "C2"]),
     (box(49.9, 55, 55, 70), ["C2"]), (GeometryCollection(), [])],
)
def test_key_cells(geometry, expected):
    assert key_cells(Bounds(0, 0, 100, 100), geometry) == expected


def test_overlap_fraction_and_threshold_boundary():
    bounds = Bounds(0, 0, 100, 100)
    fractions = overlap_fractions(bounds, box(49.9, 55, 55, 70))
    assert fractions["B2"] == pytest.approx(0.0024)
    assert fractions["C2"] == pytest.approx(0.12)
    assert key_cells(bounds, box(0, 75, 0.125, 100)) == ["A1"]


def test_lenient_key_buffers_only_lines_and_keeps_strict_cells(tmp_path):
    import geopandas as gpd
    from shapely import LineString
    from readbench.geo.keys import lenient_cells, load_known_features

    path = tmp_path / "known.gpkg"
    gpd.GeoDataFrame(geometry=[LineString([(26, 78), (26, 97)]), box(70, 26, 74, 48)], crs=27700).to_file(path)
    bounds = Bounds(0, 0, 100, 100)
    known = load_known_features([path], 2)
    assert lenient_cells(bounds, [], known) == ["A1", "B1", "C3"]
    assert lenient_cells(bounds, ["D4"], known) == ["A1", "B1", "C3", "D4"]
    assert lenient_cells(bounds, ["D4"], load_known_features([], 2)) is None
