"""Seeded BNG windows; failed constraints are reported, never relaxed."""

from collections.abc import Callable, Mapping, Sequence
import math

import numpy as np
from shapely import Point, box, union_all
import shapely
from shapely.geometry.base import BaseGeometry

from ..config import Protocol
from .render import Bounds


class PlacementError(ValueError):
    pass


def window_size_m(extent_m: float, factor: float = 3.0, lo: float = 60.0, hi: float = 150.0) -> float:
    return float(np.clip(factor * extent_m, lo, hi))


def _point_in_geometry(geom: BaseGeometry, rng: np.random.Generator) -> tuple[float, float]:
    xmin, ymin, xmax, ymax = geom.bounds
    for _ in range(10000):
        x, y = rng.uniform(xmin, xmax), rng.uniform(ymin, ymax)
        if geom.contains(Point(x, y)):
            return x, y
    raise PlacementError("Could not sample an interior point from the feature geometry")


def place_feature_window(
    geom: BaseGeometry, size_m: float, rng: np.random.Generator, is_ok: Callable[[Bounds], bool],
    *, margin_m: float = 2.0, max_tries: int = 200,
) -> Bounds:
    xmin, ymin, xmax, ymax = geom.bounds
    fits = max(xmax - xmin, ymax - ymin) + 2 * margin_m <= size_m
    for _ in range(max_tries):
        if fits:
            left = rng.uniform(xmax + margin_m - size_m, xmin - margin_m)
            bottom = rng.uniform(ymax + margin_m - size_m, ymin - margin_m)
        else:
            x, y = _point_in_geometry(geom, rng)
            x, y = x + rng.uniform(-size_m / 4, size_m / 4), y + rng.uniform(-size_m / 4, size_m / 4)
            left, bottom = x - size_m / 2, y - size_m / 2
        candidate = Bounds(left, bottom, left + size_m, bottom + size_m)
        if is_ok(candidate):
            return candidate
    raise PlacementError(f"No feature window passed coverage after {max_tries} tries")


def _values(values):
    return list(values.values()) if isinstance(values, Mapping) else list(values)


def _place_controls(
    geoms, excluded_windows, site_bounds: Bounds, *, count: int, size_m: float,
    buffer_m: float, step_m: float, rng: np.random.Generator,
    is_ok, confirm_ok, name: str,
) -> list[Bounds]:
    if site_bounds.width < size_m or site_bounds.height < size_m:
        raise PlacementError(f"Site is too small for {size_m:g} m {name} windows")
    targets = union_all(_values(geoms))
    xs = np.arange(math.ceil(site_bounds.xmin / step_m) * step_m, site_bounds.xmax - size_m + 1e-8, step_m)
    ys = np.arange(math.ceil(site_bounds.ymin / step_m) * step_m, site_bounds.ymax - size_m + 1e-8, step_m)
    xx, yy = np.meshgrid(xs, ys)
    xx, yy = xx.ravel(), yy.ravel()
    rectangles = shapely.box(xx, yy, xx + size_m, yy + size_m)
    keep = ~shapely.dwithin(rectangles, targets, buffer_m)
    candidates = [Bounds(float(x), float(y), float(x + size_m), float(y + size_m))
                  for x, y in zip(xx[keep], yy[keep])]
    excluded = [box(*window.as_tuple()) for window in _values(excluded_windows)]
    orders = {}
    windows = []
    for index in range(count):
        check = is_ok if callable(is_ok) else is_ok[index]
        confirm = confirm_ok if callable(confirm_ok) else confirm_ok[index]
        if check not in orders:
            valid = [candidate for candidate in candidates if check(candidate)]
            orders[check] = [valid[int(i)] for i in rng.permutation(len(valid))]
        for candidate in orders[check]:
            polygon = box(*candidate.as_tuple())
            if any(polygon.intersection(other).area > 0 for other in excluded):
                continue
            if not confirm(candidate):
                continue
            windows.append(candidate)
            excluded.append(polygon)
            break
        else:
            raise PlacementError(
                f"Insufficient candidates for {name} window {index + 1}/{count} on the {step_m:g} m grid; "
                "coverage and non-overlap constraints were retained"
            )
    return windows


def place_background_windows(
    geoms, feature_windows, site_bounds: Bounds, protocol: Protocol, rng: np.random.Generator,
    *, is_ok=lambda bounds: True, confirm_ok=lambda bounds: True,
) -> list[Bounds]:
    config = protocol.windows.background
    return _place_controls(
        geoms, [], site_bounds, count=config.count, size_m=config.size_m,
        buffer_m=config.buffer_m, step_m=protocol.windows.control_grid_step_m, rng=rng,
        is_ok=is_ok, confirm_ok=confirm_ok, name="background",
    )


def place_dev_windows(
    geoms, feature_windows, site_bounds: Bounds, protocol: Protocol, rng: np.random.Generator,
    *, background_windows: Sequence[Bounds] = (), is_ok=lambda bounds: True, confirm_ok=lambda bounds: True,
) -> list[Bounds]:
    config = protocol.windows.dev
    return _place_controls(
        geoms, background_windows, site_bounds,
        count=config.count, size_m=config.size_m, buffer_m=protocol.windows.background.buffer_m,
        step_m=protocol.windows.control_grid_step_m, rng=rng, is_ok=is_ok, confirm_ok=confirm_ok, name="dev",
    )
