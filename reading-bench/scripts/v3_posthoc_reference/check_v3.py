"""Reference (Claude, 2026-11-05), read-only: recompute v3 headline measures from raw runs and keys."""
import json, collections, numpy as np
R = "/Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench/"
items = {r["item_id"]: r for r in map(json.loads, open(R + "data/items/v3/items.jsonl"))}
keys = {r["item_id"]: r for r in map(json.loads, open(R + "data/keys/v3/keys.jsonl"))}
fkeys = {}
for iid, k in keys.items():
    if items[iid]["kind"] == "feature": fkeys.setdefault(k["feature"], set(k["key_strict"]))
def lift(P, K): return len(P & K) / len(P) - len(K) / 16
def pos_alone(P, f): return np.mean([lift(P, fkeys[g]) for g in fkeys if g != f])
def load(rid):
    return [r for r in map(json.loads, open(R + f"runs/v3/{rid}.jsonl"))
            if r.get("scored") and r.get("set") == "v3" and items[r["item_id"]]["kind"] != "dev"]
def summary(rid):
    runs = load(rid); ok = [r for r in runs if r["valid"] and not r["tool_used"] and not r["error"]]
    feat = [r for r in ok if items[r["item_id"]]["kind"] == "feature"]
    bg = [r for r in ok if items[r["item_id"]]["kind"] == "background"]
    abst = np.mean([len(r["answer"]["cells"]) == 0 for r in feat]); fa = np.mean([len(r["answer"]["cells"]) > 0 for r in bg])
    per_img = collections.defaultdict(list)
    for r in feat:
        f = keys[r["item_id"]]["feature"]; P = {c["cell"] for c in r["answer"]["cells"]}
        per_img[(f, r["item_id"])].append(0.0 if not P else lift(P, fkeys[f]) - pos_alone(P, f))
    per_feat = collections.defaultdict(list)
    for (f, _), v in per_img.items(): per_feat[f].append(np.mean(v))
    return len(runs), len(ok), abst, fa, {f: np.mean(v) for f, v in per_feat.items()}
res = {}
for rid in ["gpt61_sol_xhigh", "gpt61_sol_xhigh_tuned", "opus55_xhigh", "opus55_xhigh_tuned", "gpt6_astra", "gpt6_astra_tuned", "cnn_convnext", "cnn_convnext_min1", "brightness"]:
    n, nok, a, fa, fv = summary(rid); res[rid] = fv
    print(f"{rid:24s} runs={n:4d} valid={nok:4d} abstain={a:.3f} bg_false_alarm={fa:.3f} beyond_pos(abst=0)={np.mean(list(fv.values())):.3f}")
pairs = [("gpt61_sol_xhigh", "gpt61_sol_xhigh_tuned"), ("opus55_xhigh", "opus55_xhigh_tuned"), ("gpt6_astra", "gpt6_astra_tuned")]
fs = sorted(res["gpt6_astra"]); arr = np.array([np.mean([res[b][f] - res[a][f] for a, b in pairs]) for f in fs])
rng = np.random.default_rng(20261102); boot = [arr[rng.integers(0, len(arr), len(arr))].mean() for _ in range(10000)]
print("pooled tuned - v1:", round(arr.mean(), 3), np.round(np.percentile(boot, [2.5, 97.5]), 3))
for f in fs:
    print(f"  F{f}: sol {res['gpt61_sol_xhigh'][f]:+.3f}  opus {res['opus55_xhigh'][f]:+.3f}  astra {res['gpt6_astra'][f]:+.3f}  cnn3 {res['cnn_convnext'].get(f, float('nan')):+.3f}  cnn1 {res['cnn_convnext_min1'][f]:+.3f}")
