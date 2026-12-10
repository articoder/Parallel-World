import numpy as np
import pandas as pd
import pytest

from readbench.scoring import compare
from readbench.scoring.metrics import run_metrics
from readbench.scoring.position import position_checks


def frame():
    rows = []
    for feature, key in enumerate((["A1"], ["D4"], ["B2"], ["C3"], ["A4"], ["D1"]), 1):
        for reader in ("base", "tuned"):
            for item in range(1 + feature % 2):
                for repeat in range(1 + item):
                    picks = key if reader == "tuned" else ["A1"] if repeat == 0 else []
                    rows.append(dict(reader_id=reader, item_id=f"{feature}-{item}", feature=feature,
                                     repeat=repeat, key=key, picks=picks, kind="feature", eligible=True,
                                     valid=True, tool_used=False, error=None, **run_metrics(picks, key)))
    return pd.DataFrame(rows)


def test_answered_position_matches_t10_under_unequal_repeats_and_abstentions():
    data = frame()
    positions = position_checks(data, bootstrap_reps=100, permutation_reps=100)
    for reader in ("base", "tuned"):
        actual = compare.answered_position(data, reader)
        expected = positions["readers"][reader]
        for key in actual:
            assert actual[key] == pytest.approx(expected[key], abs=1e-12)


def test_zero_abstentions_and_exclusions_are_not_missing_or_zeroed_errors():
    data = frame()
    data.loc[data["reader_id"].eq("base"), "picks"] = pd.Series([[]] * len(data), index=data.index)
    values = compare.feature_values(data, "base")
    assert np.all(values["beyond"] == 0)
    data.loc[data["reader_id"].eq("base") & data["feature"].eq(1), "eligible"] = False
    assert 1 not in compare.feature_values(data, "base")["beyond"].index
    assert compare.answered_position(data, "base") == {"position_only_L": None, "beyond_L": None}


def test_effect_tolerance_exact_sign_flip_and_fixed_bootstrap():
    assert compare.effect([2.8e-17] * 3)["status"] == "no clear difference"
    result = compare.effect([1, 1, 1])
    assert result["status"] == "higher" and result["sign_flip_p"] == 1 / 8
    assert result["ci95"] == [1, 1]
    assert compare.effect([-1, -1])["status"] == "lower"
    assert compare.effect([])["delta"] is None
    values = np.array([0.1, -0.2, 0.4])
    draws = np.random.default_rng(20261102).integers(3, size=(10000, 3))
    assert compare.effect(values)["ci95"] == np.quantile(values[draws].mean(axis=1), [.025, .975]).tolist()


def test_pool_excludes_incomplete_models_and_uses_feature_means(monkeypatch):
    monkeypatch.setattr(compare, "PAIRS", {"a": ("base", "tuned"), "b": ("other", "missing")})
    data = frame()
    records = {r: dict(missing=[], L=0) for r in ("base", "tuned", "other")}
    records["missing"] = dict(missing=[("image", 1)], L=None)
    result = compare.prompt_comparison(data, records, {})
    assert result["pooled"]["models"] == ["a"]
    assert result["pooled"]["delta"] == result["models"]["a"]["delta"]
    assert result["decision"] == "tuned prompt adopted"
    assert result["models"]["b"]["complete"] is False


def test_copy_rate_uses_answered_runs_and_exact_cell_sets():
    data = frame()
    examples = {item: [{"key_cells": ["A1"]}] for item in data.item_id.unique()}
    behaviour = compare.behaviour(data, ["base"], examples)
    assert behaviour["copy_rate"]["rate"] == 1
    assert behaviour["copy_rate"]["n"] < len(data[data.reader_id.eq("base")])
    assert behaviour["false_alarm_background"] == dict(rate=None, k=0, n=0)


def test_cnn_choice_is_largest_higher_and_rule_is_descriptive(monkeypatch):
    monkeypatch.setattr(compare, "differences", lambda frame, base, tuned, **kwargs:
                        pd.Series([{"d1": .1, "d2": .2, "d3": -.1}.get(tuned, 0)] * 3))
    monkeypatch.setattr(compare, "DINOS", ("d1", "d2", "d3"))
    result = compare.cnn_comparison(None, {name: {} for name in compare.DINOS})
    assert result["decision"] == "d2 adopted for D07"
    assert result["rule"]["status"] == "no clear difference"


def test_effort_retest_keeps_same_reader_on_different_days_distinct():
    current = frame().replace({"reader_id": {"base": "gpt61_sol_xhigh", "tuned": "gpt6_astra"}})
    old = frame().replace({"reader_id": {"base": "gpt6_astra", "tuned": "gpt61_sol"}})
    result = compare.effort_retest(current, old)
    assert result["astra_retest"]["delta"] > 0
    assert result["sol_effort"]["delta"] < 0
    assert result["opus_effort"]["status"] == "not available"
