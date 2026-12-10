"""Read-only planning check for PLAN-V3 §1.5 (2026-11-04).

Per v2 multimodal reader: call latency over all scored records, and the
repeat-to-repeat 95% half-width of lift beyond position with abstentions
scored as zero (PLAN-V3 §2.6), for repeats 1 v 2, 1 v 3 and 2 v 3.
Run from reading-bench: /opt/anaconda3/envs/readbench/bin/python scripts/v3_planning/repeat_noise.py
"""

import json
from pathlib import Path
import statistics

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261102


def lift(picks, key):
    return len(picks & key) / len(picks) - len(key) / 16


def main():
    items = {row["item_id"]: row for row in map(json.loads, (ROOT / "data/items/v2/items.jsonl").read_text().splitlines())}
    keys = {row["item_id"]: row for row in map(json.loads, (ROOT / "data/keys/v2/keys.jsonl").read_text().splitlines())}
    feature_keys = {}
    for item_id, row in keys.items():
        if items[item_id]["kind"] == "feature":
            feature_keys.setdefault(row["feature"], set()).add(tuple(row["key_strict"]))
    assert all(len(found) == 1 for found in feature_keys.values()), "a feature has more than one strict key"
    feature_keys = {feature: set(next(iter(found))) for feature, found in feature_keys.items()}
    for reader in ("gpt61_sol", "opus55", "gpt6_astra", "gemini38_flash"):
        rows = [json.loads(line) for line in (ROOT / f"runs/v2/{reader}.jsonl").read_text().splitlines() if line.strip()]
        scored = [row for row in rows if row.get("scored")]
        latency = [row["latency_s"] for row in scored if row.get("latency_s") is not None]
        print(f"{reader}: {len(scored)} scored records, latency median {statistics.median(latency):.1f} s, mean {statistics.mean(latency):.1f} s")
        values = {}
        for row in scored:
            if not row.get("valid") or row.get("tool_used") or row.get("error") or items[row["item_id"]]["kind"] != "feature":
                continue
            feature, key = keys[row["item_id"]]["feature"], set(keys[row["item_id"]]["key_strict"])
            picks = {cell["cell"] for cell in (row.get("answer") or {}).get("cells", [])}
            if picks:
                value = lift(picks, key) - np.mean([lift(picks, other) for g, other in feature_keys.items() if g != feature])
            else:
                value = 0.0
            values.setdefault(row["repeat"], {}).setdefault(feature, {}).setdefault(row["item_id"], []).append(value)
        def feature_values(repeat):
            return {feature: np.mean([np.mean(runs) for runs in by_item.values()]) for feature, by_item in values[repeat].items()}
        for a, b in ((1, 2), (1, 3), (2, 3)):
            first, second = feature_values(a), feature_values(b)
            features = sorted(set(first) & set(second))
            diff = np.array([second[f] - first[f] for f in features])
            boots = diff[np.random.default_rng(SEED).integers(len(diff), size=(10000, len(diff)))].mean(axis=1)
            lo, hi = np.percentile(boots, [2.5, 97.5])
            print(f"  repeat {a} v {b}: difference {diff.mean():.3f} [{lo:.3f}, {hi:.3f}], half-width {(hi - lo) / 2:.3f}, {len(features)} features")


if __name__ == "__main__":
    main()
