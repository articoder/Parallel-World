"""Closing-session additions preserve the registered comparison family."""
from copy import deepcopy

import pandas as pd
import pytest
import yaml

from readbench.config import ItemSetSpec, load_sets
from readbench.scoring import compare, report
from readbench.scoring.position import position_checks
from scripts.check_close_invariance import differences, PATHS
from test_compare import frame
from test_v3 import tuned_bench  # noqa: F401: shared synthetic fixture


def test_post_lock_readers_parse_and_default(tmp_path):
    path = tmp_path / "sets.yaml"
    path.write_text(yaml.safe_dump({"sets": {"test": dict(layers=["apr_rgb"],
        per_feature="all", readers=["base", "late"], post_lock_readers=["late"])}}))
    assert load_sets(path=path)["test"].post_lock_readers == ["late"]
    assert ItemSetSpec(layers=["apr_rgb"], per_feature="all").post_lock_readers == []


@pytest.mark.parametrize("readers", [None, ["base"]])
def test_post_lock_readers_require_explicit_membership(readers):
    with pytest.raises(ValueError, match="post_lock_readers"):
        ItemSetSpec(layers=["apr_rgb"], per_feature="all", readers=readers,
                    post_lock_readers=["late"])


def test_position_family_excludes_late_reader_without_changing_results():
    data = frame()
    kwargs = dict(bootstrap_reps=100, permutation_reps=100)
    default = position_checks(data, **kwargs)
    explicit = position_checks(data, family=["base", "tuned"], **kwargs)
    assert explicit == default
    late = data[data.reader_id.eq("base")].assign(reader_id="late")
    extended = position_checks(pd.concat([data, late]), family=["base", "tuned"], **kwargs)
    assert extended["position_checks"] == default["position_checks"]
    assert extended["position_checks"]["bonferroni_threshold"] == .05 / 2
    for reader in default["readers"]:
        assert extended["readers"][reader] == default["readers"][reader]


def test_gemini_retest_is_conditional_and_preserves_other_comparisons():
    data = frame()
    before = compare.effort_retest(data, data, reps=100)
    assert set(before) == {"sol_effort", "opus_effort", "astra_retest"}
    current = pd.concat([data, data[data.reader_id.eq("tuned")].assign(reader_id="gemini38_flash")])
    previous = pd.concat([data, data[data.reader_id.eq("base")].assign(reader_id="gemini38_flash")])
    after = compare.effort_retest(current, previous, reps=100)
    assert {k: after[k] for k in before} == before
    assert after["gemini_retest"]["delta"] > 0
    assert after["gemini_retest"]["base"] == "v2:gemini38_flash"


def test_closing_report_text_is_v3_only(tuned_bench, monkeypatch):
    root, _ = tuned_bench
    monkeypatch.setattr(report, "_grid_results", lambda *args: {})
    # Survey-registration appendices are outside this synthetic text test.
    monkeypatch.setattr(report, "_v2_methods", lambda *args: [])
    card = report.score_set("v2")
    _, context = report.load_scored_runs("v2")
    card["post_lock_readers"] = ["gemini38_flash"]
    for set_id in ("v1", "v2"):
        card["set"] = set_id
        output = root / "results" / set_id
        output.mkdir(exist_ok=True)
        report._text_reports(card, context, output)
        text = (output / "methods.md").read_text() + (output / "scorecard.md").read_text()
        assert "added on 2026-11-06" not in text
        assert "close the experiment phase" not in text
        assert "readers named in the analysis plan" not in text
    path = root / "config/sets.yaml"
    sets = yaml.safe_load(path.read_text())
    sets["sets"]["v3"]["post_lock_readers"] = ["gpt61_sol_xhigh_tuned"]
    path.write_text(yaml.safe_dump(sets))
    card = report.score_set("v3")
    assert card["position_checks"]["bonferroni_threshold"] == .05
    score = (root / "results/v3/scorecard.md").read_text()
    methods = (root / "results/v3/methods.md").read_text()
    assert "outside the prompt comparison and the Bonferroni family" in score
    assert "readers named in the analysis plan" in score
    assert "close the experiment phase" in methods
    assert "Gemini high, Astra xhigh and the medium settings" not in methods
    assert "the Extra High setting of the other three multimodal models" in methods


def test_invariance_checker_ignores_only_coding_and_new_reader():
    before = {path: {"value": 1} for path in PATHS if "." not in path}
    before["effort_retest"] = {name: {"delta": 0} for name in ("sol_effort", "opus_effort", "astra_retest")}
    before["readers"] = {"base": {"L": 1, "coding": {}}}
    after = deepcopy(before)
    after["readers"]["base"]["coding"] = {"n_coded": 66}
    after["readers"]["late"] = {"L": 0}
    after["effort_retest"]["gemini_retest"] = {"delta": 0}
    assert differences(before, after) == []
    after["readers"]["base"]["L"] = 2
    after["position_checks"] = {}
    assert differences(before, after) == ["position_checks", "readers.base (excluding coding)"]
