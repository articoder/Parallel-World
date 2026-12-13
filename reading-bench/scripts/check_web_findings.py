#!/usr/bin/env python3
"""Check every figure quoted in the Round 3 findings of the web report against the scores the page loads.

The page's Round 3 scorecard adds GPT-6.2-Astra Max, published after the lock, to the locked results file.
The paired colour photo figures come from the single-pass GPT-6.1-Sol check of 13 November, which the page does not load.
Run: conda run -n readbench python scripts/check_web_findings.py
"""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from readbench import server  # noqa: E402

root = str(ROOT)
card = server._scorecard("v3")
post = json.loads((ROOT / "results/v3/posthoc.json").read_text())
diag = {f: json.loads((ROOT / f"diagnostics/2026-11-13/results/{f}.json").read_text()) for f in ("sol_prompts", "sol_images")}
R = card["readers"]
pp = lambda v: f"{'+' if round(v*100,1) > 0 else '−' if round(v*100,1) < 0 else '+'}{abs(round(v*100,1)):.1f}"
pc = lambda v: f"{v*100:.1f}%"
p0 = lambda v: f"{v*100:.0f}%"
fails = []
def check(label, got, want):
    ok = got == want
    print(("OK  " if ok else "FAIL"), label, "| got", got, "| want", want)
    if not ok: fails.append(label)

ai = {k: r for k, r in R.items() if r["route"] in {"codex_cli", "claude_cli", "agy_cli"}}
check("AI entries", len(ai), 8)
vals = [r["beyond_zero"]["value"] for r in ai.values()]
check("AI beyond min", pp(min(vals)), "+2.3"); check("AI beyond max", pp(max(vals)), "+7.5")
check("AI ranges include zero", all(r["beyond_zero"]["ci95"][0] < 0 < r["beyond_zero"]["ci95"][1] for r in ai.values()), True)
check("feature photos", card["manifest"]["counts"]["feature"], 58)
ev = post["E_visibility"]
check("Astra on visible features", pp(ev["gpt6_astra"]["visible"]["run_pooled_value"]), "+18.9")
check("Sol on visible features", pp(ev["gpt61_sol_xhigh"]["visible"]["run_pooled_value"]), "+13.3")
fa =[r["false_alarm_rate"] for r in ai.values()]
check("AI FA min", pc(min(fa)), "70.8%"); check("AI FA max", pc(max(fa)), "95.8%")

coded = {k: r["coding"] for k, r in R.items() if r["coding"].get("n_coded")}
check("coded models", len(coded), 4)
check("first descriptions per assistant", {c["n_coded"] for c in coded.values()}, {66})
check("descriptions reviewed", sum(c["n_coded"] for c in coded.values()), 264)
check("coded assistants", sorted(coded), ["gemini38_flash", "gpt61_sol_xhigh", "gpt6_astra", "opus55_xhigh"])
sf = [c["specific_false"] for c in coded.values()]
check("invented shapes min", p0(min(sf)), "0%"); check("invented shapes max", p0(max(sf)), "3%")
check("vague filler never", max(c["generic"] for c in coded.values()), 0)
mc = [c["modern_confusion"] for c in coded.values()]
check("modern min", pc(min(mc)), "7.6%"); check("modern max", pc(max(mc)), "53.0%")

cnn = {k: r for k, r in R.items() if r["route"] == "cnn_prototype"}
check("CNN entries", len(cnn), 5)
cv = [r["beyond_zero"]["value"] for r in cnn.values()]
check("CNN beyond min", pp(min(cv)), "+6.3"); check("CNN beyond max", pp(max(cv)), "+10.1")
check("CNN ranges above zero", all(r["beyond_zero"]["ci95"][0] > 0 for r in cnn.values()), True)
grass = [post["F_landcover"]["paired"][k]["cnn_minus_grass"] for k in cnn]
check("open grass min", pp(min(g["value"] for g in grass)), "+6.0"); check("open grass max", pp(max(g["value"] for g in grass)), "+9.8")
check("open grass ranges above zero", all(g["ci95"][0] > 0 for g in grass), True)
check("CNN visible valid", {r["visibility"]["visible"]["n_valid_runs"] for r in cnn.values()}, {14})
check("CNN visible left blank", sorted({r["visibility"]["visible"]["n_valid_runs"] - r["visibility"]["visible"]["n_runs"] for r in cnn.values()}), [13, 14])

pool = card["prompt_comparison"]["pooled"]
check("prompt delta", pp(pool["delta"]), "−0.2")
check("prompt range includes zero", pool["ci95"][0] < 0 < pool["ci95"][1], True)
eff = card["effort_retest"]
check("Sol effort", pp(eff["sol_effort"]["delta"]), "+0.3"); check("Opus effort", pp(eff["opus_effort"]["delta"]), "+0.6")
check("effort ranges include zero", all(eff[k]["ci95"][0] < 0 < eff[k]["ci95"][1] for k in ("sol_effort", "opus_effort")), True)
bb = card["cnn_comparison"]["backbones"]
check("DINOv3 base", {b["base"] for b in bb.values()}, {"cnn_convnext_min1"})
dl = [b["delta"] for b in bb.values()]
check("DINOv3 min", pp(min(dl)), "+0.0"); check("DINOv3 max", pp(max(dl)), "+1.9")
check("DINOv3 ranges include zero", all(b["ci95"][0] < 0 < b["ci95"][1] for b in bb.values()), True)

img = diag["sol_images"]["summaries"]
check("paired check background photos", {s["expected"] - sum(v["n_items"] for v in s["visibility"].values()) for s in img.values()}, {8})
check("paired check background alarms", [img[k]["background_selection"] * 8 for k in ("original", "context")], [7, 3])
check("paired check visible hits", pc(img["context"]["visible_hit"]), "64.3%")
kept = [f"{f}:{k}" for f, d in diag.items() for k, c in d["comparisons"].items() if c["background_reduction"] > 0 and c["visible_hit_change"] >= 0]
check("only change cutting alarms without losing visible hits", kept, ["sol_images:context"])

js = open(f"{root}/web/app.js", encoding="utf-8").read()
for text in ["(+18.9 points for GPT-6-Astra and +13.3 points for GPT-6.1-Sol)", "Across all 58 mixed test images", "+2.3 to +7.5 points", "70.8% to 95.8%",
             "review of 264 descriptions", "invented shapes (0% to 3%)", "vague filler (0%)", "buried features in 7.6% to 53.0% of replies",
             "+6.3 to +10.1 points", "blind picks inside open grass (+6.0 to +9.8 points)", "leaving 13 or all 14 visible images blank",
             "longer instructions with examples (score change −0.2 points)", "more thinking time (+0.3 to +0.6 points)", "+0.0 to +1.9 points",
             "(from 7 of 8 down to 3 of 8)", "without losing hits on visible features (64.3%)"]:
    check(f"page text has '{text}'", text in js, True)
print("FAILURES:", fails or "none")
sys.exit(1 if fails else 0)
