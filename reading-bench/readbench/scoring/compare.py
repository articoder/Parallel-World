"""Pre-registered v3 comparisons, including abstentions as zero (PLAN-V3 §2.6)."""

from itertools import product

import numpy as np
import pandas as pd

from .aggregate import _feature_values
from .position import _lift, _position_only_lift, _centre_pick_share

PAIRS = {
    "sol": ("gpt61_sol_xhigh", "gpt61_sol_xhigh_tuned"),
    "opus": ("opus55_xhigh", "opus55_xhigh_tuned"),
    "astra": ("gpt6_astra", "gpt6_astra_tuned"),
}
DINOS = ("cnn_dinov3_convnext", "cnn_dinov3_vitl", "cnn_dinov3_sat")


def feature_values(frame, reader_id, *, zero=True):
    eligible = frame[frame["eligible"].eq(True) & frame["kind"].eq("feature")]
    keys = {feature: tuple(dict.fromkeys(map(frozenset, rows["key"])))
            for feature, rows in eligible.groupby("feature", sort=True)}
    rows = eligible[eligible["reader_id"].eq(reader_id)].copy()
    if not zero:
        rows = rows[rows["picks"].map(len) > 0]
    lifts, positions = [], []
    for row in rows.itertuples():
        lifts.append(_lift(row.picks, frozenset(row.key)) if row.picks else 0.0)
        positions.append(_position_only_lift(row.picks, row.feature, keys) if row.picks else 0.0)
    observed = _feature_values(rows.assign(lift=lifts))
    position = _feature_values(rows.assign(lift=positions))
    return dict(lift=observed, position=position, beyond=(observed - position).dropna())


def interval(values, *, seed=20261102, reps=10_000):
    values = np.asarray(values, dtype=float)
    if not len(values):
        return [None, None]
    indices = np.random.default_rng(seed).integers(len(values), size=(reps, len(values)))
    return np.quantile(values[indices].mean(axis=1), [0.025, 0.975]).tolist()


def effect(values, *, seed=20261102, reps=10_000):
    values = np.asarray(values, dtype=float)
    ci = interval(values, seed=seed, reps=reps)
    if not len(values):
        return dict(delta=None, ci95=ci, n_features=0, status="not available", sign_flip_p=None)
    delta = float(values.mean())
    label = "higher" if ci[0] > 1e-12 else "lower" if ci[1] < -1e-12 else "no clear difference"
    signs = np.asarray(list(product((-1, 1), repeat=len(values))))
    p = float(np.mean((signs * values).mean(axis=1) >= delta - 1e-12))
    return dict(delta=delta, ci95=ci, n_features=len(values), status=label, sign_flip_p=p)


def beyond_zero(frame, reader_id, **kwargs):
    values = feature_values(frame, reader_id)["beyond"]
    return dict(value=float(values.mean()) if len(values) else None,
                ci95=interval(values, **kwargs), n_features=len(values))


def answered_position(frame, reader_id):
    values = feature_values(frame, reader_id, zero=False)
    return dict(position_only_L=float(values["position"].mean()) if len(values["position"]) else None,
                beyond_L=float(values["beyond"].mean()) if len(values["beyond"]) else None)


def differences(frame, base, tuned, *, metric="beyond", zero=True):
    left = feature_values(frame, base, zero=zero)[metric]
    right = feature_values(frame, tuned, zero=zero)[metric]
    return (right - left).dropna()


def paired(frame, base, tuned, **kwargs):
    return dict(base=base, tuned=tuned, **effect(differences(frame, base, tuned), **kwargs))


def _rate(k, n):
    return dict(rate=k / n if n else None, k=int(k), n=int(n))


def behaviour(frame, readers, examples):
    rows = frame[frame["eligible"].eq(True) & frame["reader_id"].isin(readers)]
    features = rows[rows["kind"].eq("feature")]
    backgrounds = rows[rows["kind"].eq("background")]
    answered = rows[rows["picks"].map(len) > 0]
    copied = sum(any(set(row.picks) == set(example["key_cells"]) for example in examples.get(row.item_id, []))
                 for row in answered.itertuples())
    return dict(abstention_feature=float(features["picks"].map(lambda picks: not picks).mean()) if len(features) else None,
                false_alarm_background=_rate(sum(backgrounds["picks"].map(bool)), len(backgrounds)),
                centre_share_feature=_centre_pick_share(features), centre_share_background=_centre_pick_share(backgrounds),
                copy_rate=_rate(copied, len(answered)))


def secondary(frame, base, tuned, examples, **kwargs):
    left, right = behaviour(frame, base, examples), behaviour(frame, tuned, examples)
    return {**{name: dict(base=left[name], tuned=right[name]) for name in
              ("abstention_feature", "false_alarm_background", "centre_share_feature", "centre_share_background")},
            "copy_rate": right["copy_rate"]}


def prompt_comparison(frame, results, examples, **kwargs):
    models, complete = {}, []
    for model, (base, tuned) in PAIRS.items():
        is_complete = all(reader in results and not results[reader]["missing"] for reader in (base, tuned))
        row = dict(paired(frame, base, tuned, **kwargs), complete=is_complete)
        row["secondary"] = secondary(frame, [base], [tuned], examples)
        lift = effect(differences(frame, base, tuned, metric="lift", zero=False), **kwargs)
        row["secondary"]["L"] = dict(base=results.get(base, {}).get("L"), tuned=results.get(tuned, {}).get("L"),
                                      delta=lift["delta"], ci95=lift["ci95"])
        models[model] = row
        if is_complete:
            complete.append(model)
    columns = {name: differences(frame, *PAIRS[name]) for name in complete}
    pooled_values = pd.DataFrame(columns).mean(axis=1).dropna() if columns else []
    pooled = dict(models=complete, **effect(pooled_values, **kwargs))
    pooled["secondary"] = secondary(frame, [PAIRS[name][0] for name in complete],
                                     [PAIRS[name][1] for name in complete], examples)
    return dict(metric="lift beyond position, abstentions scored as zero", models=models, pooled=pooled,
                decision="tuned prompt adopted" if pooled["status"] == "higher" else "v1 prompt kept")


def cnn_comparison(frame, results, **kwargs):
    reference = "cnn_convnext_min1"
    backbones = {reader: paired(frame, reference, reader, **kwargs) for reader in DINOS if reader in results}
    winners = [reader for reader, result in backbones.items() if result["status"] == "higher"]
    winner = max(winners, key=lambda reader: backbones[reader]["delta"]) if winners else None
    rule = effect(differences(frame, "cnn_convnext", reference), **kwargs)
    return dict(reference=reference, backbones=backbones, rule={"from": "cnn_convnext", "to": reference, **rule},
                decision=f"{winner} adopted for D07" if winner else "ImageNet-22k ConvNeXt kept")


def effort_retest(frame, previous, **kwargs):
    previous = previous.copy()
    previous["reader_id"] = "v2:" + previous["reader_id"]
    combined = pd.concat([frame, previous], ignore_index=True)
    pairs = [
        ("sol_effort", "v2:gpt61_sol", "gpt61_sol_xhigh"),
        ("opus_effort", "v2:opus55", "opus55_xhigh"),
        ("astra_retest", "v2:gpt6_astra", "gpt6_astra")]
    if frame["reader_id"].eq("gemini38_flash").any():
        pairs.append(("gemini_retest", "v2:gemini38_flash", "gemini38_flash"))
    return {label: paired(combined, base, tuned, **kwargs) for label, base, tuned in pairs}


def agreement_with_v2(frame, previous):
    result = {}
    for reader in ("cnn_convnext", "brightness"):
        current = frame[frame["reader_id"].eq(reader) & frame["eligible"].eq(True)]
        old = previous[previous["reader_id"].eq(reader) & previous["eligible"].eq(True)]
        pairs = current.merge(old, on=["item_id", "repeat"], suffixes=("_v3", "_v2"))
        result[reader] = dict(n_compared=len(pairs), n_different=sum(a != b for a, b in zip(
            pairs["answer_v3"], pairs["answer_v2"])))
    return result
