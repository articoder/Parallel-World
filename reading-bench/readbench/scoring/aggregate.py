"""Feature-weighted estimates and fixed-seed statistics from PLAN §5.2."""

from itertools import combinations

import numpy as np
import pandas as pd


def valid_runs(df):
    rows = df.copy()
    if "valid" in rows:
        rows = rows[rows["valid"].eq(True)]
    if "tool_used" in rows:
        rows = rows[~rows["tool_used"].fillna(False).astype(bool)]
    if "error" in rows:
        rows = rows[rows["error"].isna() | rows["error"].eq("")]
    return rows.reset_index(drop=True)


def _feature_values(df):
    rows = valid_runs(df)
    if rows.empty:
        return pd.Series(dtype=float)
    rows = rows.dropna(subset=["feature", "lift"])
    return rows.groupby(["feature", "item_id"], sort=True)["lift"].mean().groupby(level="feature").mean()


def feature_averaged_lift(df):
    values = _feature_values(df)
    return float(values.mean()) if len(values) else None


def cluster_bootstrap_ci(df, reps, seed):
    values = _feature_values(df).to_numpy(float)
    if not len(values):
        return None, None
    samples = np.random.default_rng(seed).integers(len(values), size=(reps, len(values)))
    means = values[samples].mean(axis=1)
    return tuple(map(float, np.quantile(means, [0.025, 0.975])))


def permutation_p(df, reps, seed):
    rows = valid_runs(df)
    if rows.empty:
        return None
    rows = rows.dropna(subset=["feature", "lift"])
    rows = rows[rows["picks"].map(len) > 0]
    if rows.empty:
        return None
    n_picks = rows["picks"].map(len).to_numpy(int)
    n_key = rows["key"].map(len).to_numpy(int)
    # Hypergeometric draws are exactly the overlap counts of uniformly drawn,
    # equally sized subsets of the sixteen cells, sampled without replacement.
    overlap = np.random.default_rng(seed).hypergeometric(n_key, 16 - n_key, n_picks,
                                                        size=(reps, len(rows)))
    repeats = rows.groupby(["feature", "item_id"])["item_id"].transform("size").to_numpy()
    items = rows["feature"].map(rows.groupby("feature")["item_id"].nunique()).to_numpy()
    weights = 1 / (rows["feature"].nunique() * items * repeats)
    null_lifts = (overlap / n_picks - rows["chance"].to_numpy(float)) @ weights
    observed = feature_averaged_lift(rows)
    # Preserve equality when the two equivalent averaging orders round apart.
    return float((1 + np.count_nonzero(null_lifts >= observed - 1e-12)) / (reps + 1))


def visibility_breakdown(df, reps=10000, seed=20261102):
    rows = valid_runs(df)
    result, columns = {}, {}
    categories = ("visible", "not_visible", "not_reported")
    for category in categories:
        selected = rows[rows["expectation"].eq(category)] if not rows.empty else rows
        values = _feature_values(selected)
        contributing = selected.dropna(subset=["feature", "lift"]) if not selected.empty else selected
        result[category] = {
            "L": feature_averaged_lift(selected),
            "ci95": cluster_bootstrap_ci(selected, reps, seed),
            "n_features": len(values),
            "n_items": int(contributing["item_id"].nunique()) if not contributing.empty else 0,
            "n_runs": len(contributing),
            "n_valid_runs": len(selected),
        }
        columns[category] = values
    visible, hidden = result["visible"]["L"], result["not_visible"]["L"]
    result["delta_L"] = visible - hidden if visible is not None and hidden is not None else None
    result["delta_ci95"] = (None, None)
    if result["delta_L"] is not None:
        # Resample the same feature clusters for both categories, retaining
        # their within-feature dependence and their missing categories.
        matrix = pd.DataFrame(columns).to_numpy(float)[:, :2]
        indices = np.random.default_rng(seed).integers(len(matrix), size=(reps, len(matrix)))
        sampled = matrix[indices]
        counts = np.isfinite(sampled).sum(axis=1)
        means = np.divide(np.nansum(sampled, axis=1), counts,
                          out=np.full((reps, 2), np.nan), where=counts > 0)
        delta = means[:, 0] - means[:, 1]
        delta = delta[np.isfinite(delta)]
        if len(delta):
            result["delta_ci95"] = tuple(map(float, np.quantile(delta, [0.025, 0.975])))
    return result


def stability(df):
    rows = valid_runs(df)
    scores = []
    if not rows.empty:
        for _, item in rows.groupby("item_id", sort=True):
            for left, right in combinations(map(set, item["picks"]), 2):
                union = left | right
                scores.append(len(left & right) / len(union) if union else 1.0)
    return float(np.mean(scores)) if scores else None


def shape_match(df):
    hits, matched = 0, 0
    for _, row in valid_runs(df).iterrows():
        for index, cell in enumerate(row["picks"]):
            if cell in row["key"]:
                hits += 1
                matched += row["shapes"][index] in row["shape_ok"]
    return matched / hits if hits else None
