"""Reference (Claude, 2026-11-05), read-only: per-item CNN (min1) primary-measure values by feature and reported visibility."""
import json, collections, numpy as np
R = "/Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench/"
items = {r["item_id"]: r for r in map(json.loads, open(R + "data/items/v3/items.jsonl"))}
keys = {r["item_id"]: r for r in map(json.loads, open(R + "data/keys/v3/keys.jsonl"))}
K = {k["feature"]: set(k["key_strict"]) for i, k in keys.items() if items[i]["kind"] == "feature"}
F = sorted(K); lift = lambda P, k: len(P & k) / len(P) - len(k) / 16
val = lambda P, f: 0.0 if not P else lift(P, K[f]) - np.mean([lift(P, K[g]) for g in F if g != f])
tab = collections.defaultdict(lambda: collections.defaultdict(list))
for r in map(json.loads, open(R + "runs/v3/cnn_convnext_min1.jsonl")):
    it = items[r["item_id"]]
    if r.get("scored") and r.get("set") == "v3" and it["kind"] == "feature" and r["valid"]:
        k = keys[r["item_id"]]; P = {c["cell"] for c in r["answer"]["cells"]}
        tab[k["feature"]][k["expectation"]].append((r["item_id"], it["layer_id"], round(val(P, k["feature"]), 2), sorted(P)))
for f in F:
    print(f"F{f}: " + " | ".join(f"{e}: " + ", ".join(f"{i}/{l} {v:+.2f} {''.join(p) if p else '-'}" for i, l, v, p in rows) for e, rows in sorted(tab[f].items())))
