"""Post hoc checks for position preferences in strict-key scored runs."""

import numpy as np

from ..geo.grid import CELLS
from .aggregate import _feature_values, cluster_bootstrap_ci, feature_averaged_lift

CENTRE = frozenset(("B2", "C2", "B3", "C3"))


def _lift(picks, key):
    return len(key.intersection(picks)) / len(picks) - len(key) / len(CELLS)


def _position_only_lift(picks, feature, keys_by_feature):
    other_lifts = [sum(_lift(picks, key) for key in keys) / len(keys)
                   for other, keys in keys_by_feature.items() if other != feature]
    return sum(other_lifts) / len(other_lifts) if other_lifts else None


def _position_permutation(rows, observed_lift, reps, seed):
    picks = rows["picks"].tolist()
    matrix = np.array([[_lift(selection, key) for selection in picks]
                       for key in map(frozenset, rows["key"])])
    repeats = rows.groupby(["feature", "item_id"])["item_id"].transform("size").to_numpy()
    items = rows["feature"].map(rows.groupby("feature")["item_id"].nunique()).to_numpy()
    weights = 1 / (rows["feature"].nunique() * items * repeats)
    observed = (weights * matrix.diagonal()).sum()
    assert abs(observed - observed_lift) < 1e-12

    rng = np.random.default_rng(seed)
    perms = np.argsort(rng.random((reps, len(rows))), axis=1)
    null = (matrix[np.arange(len(rows)), perms] * weights).sum(axis=1)
    return float((1 + np.count_nonzero(null >= observed - 1e-12)) / (reps + 1)), float(null.mean())


def _centre_pick_share(rows):
    n_picks = sum(map(len, rows["picks"]))
    return sum(len(CENTRE.intersection(picks)) for picks in rows["picks"]) / n_picks if n_picks else None


def _reader_position(rows, background, keys_by_feature, bootstrap_reps, permutation_reps, seed):
    answered = rows[rows["picks"].map(len) > 0]
    position_lifts = [_position_only_lift(picks, feature, keys_by_feature)
                      for picks, feature in zip(answered["picks"], answered["feature"])]
    position_values = _feature_values(answered.assign(lift=position_lifts))
    differences = (_feature_values(answered) - position_values).dropna().to_numpy(float)
    lift = feature_averaged_lift(answered)
    n_features = int(answered["feature"].nunique())
    p_value = null_mean = None
    interval = [None, None]
    if len(answered) >= 2 and n_features >= 2:
        p_value, null_mean = _position_permutation(answered, lift, permutation_reps, seed)
        m = len(differences)
        indices = np.random.default_rng(seed).integers(m, size=(bootstrap_reps, m))
        interval = np.quantile(differences[indices].mean(axis=1), [0.025, 0.975]).tolist()
    return dict(n_runs=len(answered), L=lift,
                position_only_L=float(position_values.mean()) if len(position_values) else None,
                beyond_L=float(differences.mean()) if len(differences) else None,
                beyond_ci95=interval, n_features=n_features, p_value=p_value, null_mean=null_mean,
                centre_share_feature=_centre_pick_share(rows),
                centre_share_background=_centre_pick_share(background))


def position_checks(frame, *, seed=20261102, bootstrap_reps=10_000, permutation_reps=10_000, reader_ids=None, family=None):
    """Return set-level checks and per-reader results from a strict scoring frame.

    Supply reader_ids to include configured readers with no records. Distinct
    keys within each feature receive equal weight in layout and cross-key lift.
    """
    if reader_ids is None:
        reader_ids = frame["reader_id"].unique()
    eligible = frame[frame["eligible"].eq(True)]
    features = eligible[eligible["kind"].eq("feature")]
    backgrounds = eligible[eligible["kind"].eq("background")]
    keys_by_feature = {feature: tuple(dict.fromkeys(map(frozenset, rows["key"])))
                       for feature, rows in features.groupby("feature", sort=True)}
    counts = dict.fromkeys(CELLS, 0.0)
    for keys in keys_by_feature.values():
        for key in keys:
            for cell in key:
                counts[cell] += 1 / len(keys)
    total = sum(counts.values())

    centre = features.assign(lift=[_lift(CENTRE, frozenset(key)) for key in features["key"]])
    readers = {reader: _reader_position(features[features["reader_id"].eq(reader)],
                                        backgrounds[backgrounds["reader_id"].eq(reader)],
                                        keys_by_feature, bootstrap_reps, permutation_reps, seed)
               for reader in reader_ids}
    family_size = len(readers) if family is None else len(set(family))
    return {
        "position_checks": {
            "post_hoc": True,
            "cell_counts": counts,
            "centre_share": sum(counts[cell] for cell in CELLS if cell in CENTRE) / total if total else None,
            "centre_reference": {"L": feature_averaged_lift(centre),
                                 "ci95": list(cluster_bootstrap_ci(centre, bootstrap_reps, seed)),
                                 "n_features": len(keys_by_feature)},
            "bonferroni_threshold": 0.05 / family_size if family_size else None,
        },
        "readers": readers,
    }
