"""The preregistered effects use paired features, with matching for C6."""

import pandas as pd
import pytest

from readbench.scoring.contrasts import _effect, analyse_contrasts


def dataset():
    rows = []

    def item(f, source, index, month, exp, lifts, window=None):
        id = f"i{len(rows)}"
        for lift in lifts:
            rows.append(dict(feature=f, source=source, layer_kind="rgb" if index=="RGB" else "index_grey",
                             item_id=id, index=index, month=month, expectation=exp, lift=lift,
                             valid=True, abstain=lift is None, window_id=window or f"w{f}"))

    f,s = "report_figure","survey_product"
    item(5,f,"RGB","apr","not_reported",[.1,.3])
    item(5,f,"RGB","dec","not_visible",[0])
    item(5,f,"NIR","apr","visible",[.6,None])
    item(5,f,"NIR","dec","not_visible",[.2])
    item(6,f,"RE","dec","visible",[.1])
    item(6,f,"RGB","apr","not_visible",[.2])
    item(5,s,"RGB","apr","not_reported",[0])
    item(5,s,"RGB","dec","not_visible",[.2])
    item(5,s,"NIR","apr","visible",[.5])
    item(8,s,"RGB","apr","not_reported",[.1])
    item(8,s,"NDRE","apr","visible",[.3])
    item(8,f,"RGB","apr","not_reported",[.5],window="another_window")
    return pd.DataFrame(rows)


def test_preregistered_contrasts_resample_paired_features():
    result = analyse_contrasts(dataset())
    assert result["C1"]["delta"] == pytest.approx(.2)
    assert result["C1"]["n_features"] == 2
    assert result["C1"]["ci95"] == pytest.approx([-.1,.5])
    assert result["C1"]["status"] == "no clear difference"
    assert result["C1"]["group1"]["abstention_rate"] == pytest.approx(1/3)
    assert result["C2"]["delta"] == pytest.approx(.2)
    assert result["C3"]["F5"]["delta"] == pytest.approx(.4)
    assert result["C3"]["F8"]["delta"] == pytest.approx(.2)
    assert result["C4"]["delta"] == pytest.approx(.2)
    assert result["C4"]["status"] == "direction only; no interval"
    assert result["C5"]["delta"] == pytest.approx(-.2)
    assert result["C5"]["status"] == "direction only; no interval"
    assert result["C6"]["delta"] == pytest.approx((-.2 + .2 - .1)/3)
    assert result["C6"]["n_features"] == 1


def test_missing_group_and_all_abstaining_groups_are_not_available():
    df = dataset()
    result = analyse_contrasts(df[df.source == "survey_product"])
    for cid in ("C1","C2","C5","C6"):
        assert result[cid]["status"] == "not available"
        assert result[cid]["n_features"] == 0
        assert result[cid]["ci95"] == [None, None]
    df.loc[df.expectation.eq("visible"),["lift","abstain"]] = [None,True]
    assert analyse_contrasts(df)["C3"]["F5"]["status"] == "not available"


def test_interval_rounding_near_zero_does_not_give_direction():
    empty = pd.DataFrame()
    result = _effect(empty, empty, pd.Series([2.8e-17, 0.2]), 10_000, 20261102)
    assert result["ci95"][0] == 2.8e-17
    assert result["status"] == "no clear difference"


def test_single_feature_keeps_delta_without_interval():
    result = analyse_contrasts(dataset())["C3"]["F5"]
    assert result["delta"] == pytest.approx(.4)
    assert result["ci95"] == [None, None]
    assert result["status"] == "direction only; no interval"
