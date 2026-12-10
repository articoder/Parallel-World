"""T1.5: seeded placement, coverage rejection and non-overlapping controls."""

import numpy as np
import pytest
from shapely import box

from readbench.config import load_protocol
from readbench.geo.placement import (
    PlacementError, place_background_windows, place_dev_windows, place_feature_window, window_size_m,
)
from readbench.geo.render import Bounds


@pytest.mark.parametrize(("extent", "size"), [(10, 60), (30, 90), (80, 150)])
def test_window_sizes(extent, size):
    assert window_size_m(extent) == size


def test_feature_placement_100_draws():
    rng = np.random.default_rng(20261102)
    small = box(30, 40, 55, 60)
    large = box(0, 0, 170, 10)
    for _ in range(100):
        fitted = place_feature_window(small, 90, rng, lambda b: True)
        assert box(*fitted.as_tuple()).covers(box(28, 38, 57, 62))
        oversized = place_feature_window(large, 150, rng, lambda b: True)
        assert box(*oversized.as_tuple()).intersects(large)


def test_background_and_dev_100_draws():
    protocol = load_protocol()
    geoms = {1: box(450, 450, 480, 480)}
    feature_windows = [Bounds(400, 400, 550, 550)]
    bounds = Bounds(300, 300, 800, 800)
    for seed in range(100):
        bg = place_background_windows(geoms, feature_windows, bounds, protocol, np.random.default_rng(seed))
        dev = place_dev_windows(
            geoms, feature_windows, bounds, protocol, np.random.default_rng([seed, 1]), background_windows=bg
        )
        assert len(bg) == 4 and len(dev) == 2
        occupied = []
        for window in bg + dev:
            polygon = box(*window.as_tuple())
            assert polygon.area == pytest.approx(60 * 60)
            assert window.xmin % 2 == 0 and window.ymin % 2 == 0
            assert not polygon.buffer(10).intersects(geoms[1])
            assert all(polygon.intersection(other).area == 0 for other in occupied)
            occupied.append(polygon)


def test_same_seed_same_windows():
    args = ({1: box(450, 450, 480, 480)}, [], Bounds(0, 0, 1000, 1000), load_protocol())
    assert place_background_windows(*args, np.random.default_rng(12)) == place_background_windows(
        *args, np.random.default_rng(12)
    )


def test_failed_coverage_and_no_space_are_errors():
    attempts = []
    with pytest.raises(PlacementError, match="5"):
        place_feature_window(box(30, 40, 55, 60), 90, np.random.default_rng(1),
                             lambda bounds: attempts.append(bounds) or False, max_tries=5)
    assert len(attempts) == 5
    with pytest.raises(PlacementError):
        place_background_windows({1: box(0, 0, 100, 100)}, [], Bounds(0, 0, 100, 100),
                                 load_protocol(), np.random.default_rng(1))


def test_feature_window_overlap_is_allowed():
    protocol = load_protocol()
    site = Bounds(0, 0, 300, 300)
    windows = place_background_windows({}, [site], site, protocol, np.random.default_rng(1))
    assert len(windows) == 4


def test_all_candidates_enumerated_and_insufficient_candidates_reported():
    protocol = load_protocol()
    protocol.windows.background.count = 1
    windows = place_background_windows(
        {}, [], Bounds(0, 0, 100, 100), protocol, np.random.default_rng(1),
        is_ok=lambda b: b.xmin == 40 and b.ymin == 40,
    )
    assert windows == [Bounds(40, 40, 100, 100)]
    protocol.windows.background.count = 2
    with pytest.raises(PlacementError, match="candidate"):
        place_background_windows({}, [], Bounds(0, 0, 60, 60), protocol, np.random.default_rng(1))


def test_rejected_exact_coverage_is_not_selected():
    protocol = load_protocol()
    protocol.windows.background.count = 1
    windows = place_background_windows(
        {}, [], Bounds(0, 0, 100, 100), protocol, np.random.default_rng(1),
        is_ok=lambda b: True, confirm_ok=lambda b: b.xmin == 40 and b.ymin == 40,
    )
    assert windows == [Bounds(40, 40, 100, 100)]
