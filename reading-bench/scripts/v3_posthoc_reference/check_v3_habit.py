"""Reference (Claude, 2026-11-05), read-only: constant-cell pickers, habit check, CNN leave-one-feature-out, visibility split."""
import json, collections, itertools, numpy as np
R = "/Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench/"
items = {r["item_id"]: r for r in map(json.loads, open(R + "data/items/v3/items.jsonl"))}
keys = {r["item_id"]: r for r in map(json.loads, open(R + "data/keys/v3/keys.jsonl"))}
K = {k["feature"]: set(k["key_strict"]) for i, k in keys.items() if items[i]["kind"] == "feature"}
F = sorted(K); CELLS = [c + str(r) for r in range(1, 5) for c in "ABCD"]
lift = lambda P, k: len(P & k) / len(P) - len(k) / 16
pos = lambda P, f: np.mean([lift(P, K[g]) for g in F if g != f])
val = lambda P, f: 0.0 if not P else lift(P, K[f]) - pos(P, f)
const = sorted(((np.mean([lift({c}, K[f]) for f in F]), c) for c in CELLS), reverse=True)
print("best constant single cells, strict L:", [(c, round(v, 3)) for v, c in const[:4]])
best3 = max(((np.mean([lift(set(s), K[f]) for f in F]), s) for s in itertools.combinations(CELLS, 3)))
print("best constant 3-cell answer:", best3[1], round(best3[0], 3))
def feat_runs(rid):
    out = []
    for r in map(json.loads, open(R + f"runs/v3/{rid}.jsonl")):
        it = items[r["item_id"]]
        if r.get("scored") and r.get("set") == "v3" and it["kind"] == "feature" and r["valid"] and not r["tool_used"] and not r["error"]:
            out.append((keys[r["item_id"]]["feature"], r["item_id"], frozenset(c["cell"] for c in r["answer"]["cells"])))
    return out
def feature_values(runs, fn):
    per_img = collections.defaultdict(list)
    for f, iid, P in runs: per_img[(f, iid)].append(fn(P, f))
    per_f = collections.defaultdict(list)
    for (f, _), v in per_img.items(): per_f[f].append(np.mean(v))
    return {f: np.mean(per_f[f]) for f in F if f in per_f}
print("habit check: observed per-feature value vs the reader's pooled picks scored on that feature")
for rid in ["gpt61_sol_xhigh", "opus55_xhigh", "gpt6_astra", "cnn_convnext_min1", "cnn_dinov3_sat"]:
    runs = feat_runs(rid); obs = feature_values(runs, val); pool = [P for _, _, P in runs]
    habit = {f: np.mean([val(P, f) for P in pool]) for f in F}
    o = np.array([obs[f] for f in F]); h = np.array([habit[f] for f in F])
    print(f"{rid:20s} corr={np.corrcoef(o, h)[0,1]:+.2f} mean obs={o.mean():+.3f} mean habit={h.mean():+.3f} residuals: " + " ".join(f"F{f}{o[i]-h[i]:+.2f}" for i, f in enumerate(F)))
print("CNN leave-one-feature-out (primary measure, abstentions = 0):")
for rid in ["cnn_convnext", "cnn_convnext_min1", "cnn_dinov3_convnext", "cnn_dinov3_vitl", "cnn_dinov3_sat"]:
    fv = feature_values(feat_runs(rid), val); vals = {f: fv.get(f, 0.0) for f in F}
    drops = {f: np.mean([vals[g] for g in F if g != f]) for f in F}; worst = min(drops, key=drops.get)
    print(f"  {rid:20s} all={np.mean(list(vals.values())):+.3f} without F6={drops[6]:+.3f} without F6,F7={np.mean([vals[g] for g in F if g not in (6, 7)]):+.3f} lowest single drop: F{worst} -> {drops[worst]:+.3f} features >0: {sum(v > 1e-9 for v in vals.values())}/10")
print("by reported visibility (primary measure, runs pooled, descriptive):")
for rid in ["gpt61_sol_xhigh", "opus55_xhigh", "gpt6_astra", "cnn_convnext_min1"]:
    g = collections.defaultdict(list)
    for f, iid, P in feat_runs(rid): g[keys[iid]["expectation"]].append(val(P, f))
    print(f"  {rid:20s} " + "  ".join(f"{e}={np.mean(v):+.3f} (n={len(v)})" for e, v in sorted(g.items())))
