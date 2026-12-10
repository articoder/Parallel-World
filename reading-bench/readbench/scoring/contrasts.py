"""Paired feature contrasts registered in PLAN-V2 §2.5."""

import numpy as np

from .aggregate import _feature_values, valid_runs


def _abstention(rows):
    valid = valid_runs(rows)
    return dict(n_valid_runs=len(valid), abstention_rate=float(valid["abstain"].mean()) if len(valid) else None)


def _effect(left, right, differences, reps, seed):
    n = len(differences)
    if n >= 2:
        d = differences.to_numpy(dtype=float)
        indices = np.random.default_rng(seed).integers(n, size=(reps, n))
        lo, hi = map(float, np.quantile(d[indices].mean(axis=1), [.025, .975]))
        delta = float(d.mean())
        status = "higher" if lo > 1e-12 else "lower" if hi < -1e-12 else "no clear difference"
    elif n == 1:
        lo = hi = None
        delta = float(differences.iloc[0])
        status = "direction only; no interval"
    else:
        lo = hi = delta = None
        status = "not available"
    return dict(delta=delta, ci95=[lo, hi], n_features=n, status=status,
                group1=_abstention(left), group2=_abstention(right))


def paired(left, right, reps, seed):
    return _effect(left, right, (_feature_values(left)-_feature_values(right)).dropna(), reps, seed)


def resolution(left, right, reps, seed):
    columns = ["feature", "window_id", "index", "month"]
    matched = left[columns].drop_duplicates().merge(right[columns].drop_duplicates(), on=columns)
    left, right = left.merge(matched, on=columns), right.merge(matched, on=columns)

    def values(group):
        scored = valid_runs(group).dropna(subset=["lift"])
        return scored.groupby([*columns, "item_id"])["lift"].mean().groupby(level=columns).mean()

    # Difference within same index/month/window, then give each feature equal weight.
    delta = (values(left) - values(right)).dropna().groupby(level="feature").mean()
    return _effect(left, right, delta, reps, seed)


def analyse_contrasts(frame, reps=10_000, seed=20261102):
    rows = frame[frame["feature"].notna()]
    figure = rows[rows["source"].eq("report_figure")]
    survey = rows[rows["source"].eq("survey_product")]
    figure_rgb = figure[figure["layer_kind"].eq("rgb")]
    survey_rgb = survey[survey["layer_kind"].eq("rgb")]
    figure_visible = figure[figure["expectation"].eq("visible")]
    survey_visible = survey[survey["expectation"].eq("visible")]
    f567 = figure[figure["feature"].isin([5, 6, 7])]
    return {
        "C1": paired(figure_visible, figure_rgb, reps, seed),
        "C2": paired(f567[f567["expectation"].eq("visible")], f567[f567["expectation"].eq("not_visible")], reps, seed),
        "C3": {f"F{f}": paired(survey_visible[survey_visible["feature"].eq(f)],
                              survey_rgb[survey_rgb["feature"].eq(f)], reps, seed) for f in (5, 8)},
        "C4": paired(survey_rgb[survey_rgb["month"].eq("dec")], survey_rgb[survey_rgb["month"].eq("apr")], reps, seed),
        "C5": paired(figure_rgb[figure_rgb["month"].eq("dec")], figure_rgb[figure_rgb["month"].eq("apr")], reps, seed),
        "C6": resolution(survey, figure, reps, seed),
    }
