"""T3.2: weighting, fixed-seed uncertainty and random-reader calibration."""

import numpy as np
import pandas as pd
import pytest

from readbench.geo.grid import CELLS
from readbench.scoring.aggregate import (
    cluster_bootstrap_ci, feature_averaged_lift, permutation_p,
    shape_match, stability, visibility_breakdown,
)
from readbench.scoring.metrics import run_metrics


def row(item, feature, picks, key, **extra):
    return {"item_id": item, "feature": feature, "picks": picks, "key": key,
            "shapes": ["ring or curve"] * len(picks), "shape_ok": ["ring or curve"],
            "expectation": "not_reported", "valid": True, "tool_used": False, "error": None,
            **run_metrics(picks, key), **extra}


def test_average_repeats_then_items_then_features():
    df = pd.DataFrame([
        {"feature": 1, "item_id": "a", "lift": 0.2},
        {"feature": 1, "item_id": "a", "lift": 0.4},
        {"feature": 1, "item_id": "b", "lift": 0.1},
        {"feature": 2, "item_id": "c", "lift": 0.9},
        {"feature": 3, "item_id": "d", "lift": None},
        {"feature": None, "item_id": "background", "lift": 0},
    ])
    assert feature_averaged_lift(df) == pytest.approx(0.55)
    assert cluster_bootstrap_ci(df, 500, 17) == pytest.approx((0.2, 0.9))


def test_perfect_reader_and_excluded_records():
    df = pd.DataFrame([row(f"item_{f}_{i}", f, list(CELLS[:3]), list(CELLS[:3 + i]))
                       for f in range(10) for i in range(4) for _ in range(3)])
    expected = 1 - np.mean([len(key) / 16 for key in df["key"]])
    assert feature_averaged_lift(df) == pytest.approx(expected)
    assert permutation_p(df, 500, 42) < 0.01
    assert cluster_bootstrap_ci(df, 500, 42) == cluster_bootstrap_ci(df, 500, 42)
    excluded = pd.DataFrame([row("bad", 99, ["D4"], ["A1"], **flags) for flags in
                             ({"valid": False}, {"tool_used": True}, {"error": "failure"})])
    assert feature_averaged_lift(pd.concat([df, excluded])) == pytest.approx(expected)


def test_random_reader_calibration():
    rng = np.random.default_rng(20261102)
    lifts, p_values = [], []
    for simulation in range(200):
        rows = []
        for f in range(10):
            for i in range(4):
                key = rng.choice(CELLS, int(rng.integers(1, 7)), replace=False).tolist()
                for _ in range(3):
                    picks = rng.choice(CELLS, 3, replace=False).tolist()
                    rows.append(row(f"{f}_{i}", f, picks, key))
        df = pd.DataFrame(rows)
        lifts.append(feature_averaged_lift(df))
        p_values.append(permutation_p(df, 500, 1000 + simulation))
    assert abs(np.mean(lifts)) < 0.02
    assert 0.02 <= np.mean(np.array(p_values) < 0.05) <= 0.09


@pytest.mark.parametrize(("picks", "expected"), [
    ([["A1", "B1"]] * 3, 1.0),
    ([["A1"], ["B1"]], 0.0),
    ([[], []], 1.0),
    ([[], ["A1"]], 0.0),
])
def test_stability(picks, expected):
    df = pd.DataFrame([row("a", 1, pick, ["A1"]) for pick in picks])
    assert stability(df) == expected
    assert stability(df.iloc[:1]) is None


def test_shape_match_counts_only_selected_answer_cells():
    df = pd.DataFrame([
        row("a", 1, ["A1", "B1", "D4"], ["A1", "B1"],
            shapes=["ring or curve", "straight line", "ring or curve"]),
        row("bg", None, ["D4"], []),
    ])
    assert shape_match(df) == 0.5


def test_visibility_delta_uses_feature_clusters():
    df = pd.DataFrame([
        row(f"{f}_visible", f, ["A1"], ["A1"], expectation="visible") for f in range(4)
    ] + [row(f"{f}_hidden", f, ["D4"], ["A1"], expectation="not_visible") for f in range(4)])
    result = visibility_breakdown(df, reps=500, seed=17)
    assert result["visible"]["L"] == 15 / 16
    assert result["visible"]["n_features"] == 4
    assert result["not_visible"]["L"] == -1 / 16
    assert result["not_reported"]["L"] is None
    assert result["delta_L"] == 1
    assert result["delta_ci95"] == pytest.approx((1, 1))


def test_all_abstentions_are_missing_scores():
    df = pd.DataFrame([row("a", 1, [], ["A1"])])
    assert feature_averaged_lift(df) is None
    assert cluster_bootstrap_ci(df, 500, 1) == (None, None)
    assert permutation_p(df, 500, 1) is None
    assert shape_match(df) is None
    assert visibility_breakdown(df, reps=500, seed=1)["delta_L"] is None
