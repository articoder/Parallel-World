"""The position checks use the same feature weighting as strict lift."""

from itertools import combinations
import json

import pandas as pd
import pytest

from readbench.scoring.aggregate import feature_averaged_lift
from readbench.scoring.metrics import run_metrics
from readbench.scoring.position import CENTRE, _position_permutation, position_checks


def run(feature, item_id, key, picks, *, reader="reader", kind="feature", eligible=True):
    return dict(reader_id=reader, feature=feature, item_id=item_id, kind=kind, key=key, picks=picks,
                eligible=eligible, **run_metrics(picks, key))


def test_centre_reference_is_the_mean_of_all_central_triples():
    frame = pd.DataFrame([run(1, "a", ["B2", "C2", "D4"], ["B2"]),
                          run(2, "b", ["C3"], [])])
    triples = list(combinations(sorted(CENTRE), 3))
    expected = sum(feature_averaged_lift(frame.assign(lift=[run_metrics(picks, key)["lift"]
                                                           for key in frame["key"]]))
                   for picks in triples) / len(triples)
    result = position_checks(frame)
    assert result["position_checks"]["centre_reference"]["L"] == pytest.approx(expected)
    json.dumps(result, allow_nan=False)


def test_own_key_selections_have_lift_beyond_position():
    cells = ["A1", "A2", "B2", "C2", "C3", "D4"]
    frame = pd.DataFrame([run(i, str(i), [cell], [cell]) for i, cell in enumerate(cells)])
    result = position_checks(frame)["readers"]["reader"]
    assert result["beyond_L"] > 0
    assert result["p_value"] < .05


def test_same_selection_every_time_has_no_lift_beyond_position():
    cells = ["A1", "A2", "B2", "C2", "C3", "D4"]
    frame = pd.DataFrame([run(i, str(i), [cell], ["A1", "B2"]) for i, cell in enumerate(cells)])
    result = position_checks(frame)["readers"]["reader"]
    assert abs(result["beyond_L"]) < 1e-12
    assert result["p_value"] == 1


def test_permutation_observed_matches_feature_averaged_lift():
    frame = pd.DataFrame([run(1, "a", ["A1"], ["A1"]), run(2, "c", ["C2"], ["C2"]),
                          run(1, "a", ["A1"], ["C2"]), run(1, "b", ["B2"], ["B2"])])
    # Feature 1 has two keys and two repeats of its first item.
    lift = feature_averaged_lift(frame)
    assert lift == pytest.approx(.8125)
    _position_permutation(frame, lift, reps=100, seed=20261102)
    with pytest.raises(AssertionError):
        _position_permutation(frame, frame["lift"].mean(), reps=100, seed=20261102)

    excluded = run(2, "d", ["D4"], ["D4"], eligible=False)
    result = position_checks(pd.concat([frame, pd.DataFrame([excluded])]), permutation_reps=100)
    counts = result["position_checks"]["cell_counts"]
    assert (counts["A1"], counts["B2"], counts["C2"], counts["D4"]) == (.5, .5, 1, 0)
    reader = result["readers"]["reader"]
    assert reader["L"] == lift
    assert reader["position_only_L"] == pytest.approx(.0625)


def test_too_few_answered_runs_or_features_have_no_p_or_interval():
    frame = pd.DataFrame([run(1, "a", ["B2"], ["B2"], reader="one_run"),
                          run(2, "b", ["C2"], [], reader="one_run"),
                          run(1, "a", ["B2"], ["B2"], reader="one_feature"),
                          run(1, "a", ["B2"], ["B2"], reader="one_feature")])
    for result in position_checks(frame)["readers"].values():
        assert result["p_value"] is None
        assert result["null_mean"] is None
        assert result["beyond_ci95"] == [None, None]
        assert result["beyond_L"] == 1
        assert result["centre_share_background"] is None
