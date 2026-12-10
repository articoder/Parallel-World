"""T3.1: exact per-run scores, including abstention and background items."""

import pytest

from readbench.scoring.metrics import run_metrics


@pytest.mark.parametrize(
    ("picks", "key", "precision", "chance", "lift", "top1"),
    [
        (["B2", "D4"], ["B1", "B2", "C1", "C2"], 0.5, 0.25, 0.25, 1),
        (["A1", "A2", "A3"], ["A1"], 1 / 3, 1 / 16, 13 / 48, 1),
        (["A2"], ["A1"], 0, 1 / 16, -1 / 16, 0),
    ],
)
def test_exact_metrics(picks, key, precision, chance, lift, top1):
    result = run_metrics(picks, key)
    assert result["precision"] == pytest.approx(precision)
    assert result["chance"] == pytest.approx(chance)
    assert result["lift"] == pytest.approx(lift)
    assert result["top1"] == top1
    assert result["abstain"] is False
    assert result["false_alarm"] is None


def test_abstention_has_no_localisation_score():
    result = run_metrics([], ["B1", "B2", "C1", "C2"])
    assert result["abstain"] is True
    assert result["chance"] == 0.25
    assert result["precision"] is result["lift"] is result["top1"] is None


@pytest.mark.parametrize(("picks", "false_alarm"), [(["C3"], True), ([], False)])
def test_background_false_alarm(picks, false_alarm):
    result = run_metrics(picks, [])
    assert result["false_alarm"] is false_alarm
    assert result["chance"] == 0


def test_lenient_background_false_alarm_checks_outside_cells():
    from readbench.scoring.metrics import lenient_metrics

    assert not lenient_metrics(["B2"], ["A1", "B2"], background=True)["false_alarm"]
    assert lenient_metrics(["B2", "D4"], ["A1", "B2"], background=True)["false_alarm"]
    assert lenient_metrics(["D4"], [], background=True)["false_alarm"]
    assert not lenient_metrics([], [], background=True)["false_alarm"]
