#!/usr/bin/env python3
"""Check every figure quoted in the Round 3 findings of the web report against the scores the page loads.

The page's Round 3 scorecard adds GPT-6.2-Astra Max, published after the lock, to the locked results file.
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
R = card["readers"]
pp = lambda v: f"{'+' if round(v*100,1) > 0 else '−' if round(v*100,1) < 0 else '+'}{abs(round(v*100,1)):.1f}"
pc = lambda v: f"{v*100:.1f}%"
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
fa = [r["false_alarm_rate"] for r in ai.values()]
check("AI FA min", pc(min(fa)), "70.8%"); check("AI FA max", pc(max(fa)), "95.8%")

coded = {k: r["coding"] for k, r in R.items() if r["coding"].get("n_coded")}
check("coded models", len(coded), 4)
check("first descriptions per assistant", {c["n_coded"] for c in coded.values()}, {66})
check("coded assistants", sorted(coded), ["gemini38_flash", "gpt61_sol_xhigh", "gpt6_astra", "opus55_xhigh"])
check("modern Astra", pc(coded["gpt6_astra"]["modern_confusion"]), "7.6%")
others = {k: c["modern_confusion"] for k, c in coded.items() if k != "gpt6_astra"}
check("modern others min", pc(min(others.values())), "24.2%"); check("modern others max", pc(max(others.values())), "53.0%")
check("modern order Sol, Gemini, Opus", sorted(others, key=others.get), ["gpt61_sol_xhigh", "gemini38_flash", "opus55_xhigh"])

cnn = {k: r for k, r in R.items() if r["route"] == "cnn_prototype"}
check("CNN entries", len(cnn), 5)
cv = [r["beyond_zero"]["value"] for r in cnn.values()]
check("CNN beyond min", pp(min(cv)), "+6.3"); check("CNN beyond max", pp(max(cv)), "+10.1")
check("CNN ranges above zero", all(r["beyond_zero"]["ci95"][0] > 0 for r in cnn.values()), True)
vis = sorted(r["visibility"]["visible"]["n_runs"] for r in cnn.values())
check("CNN visible answered", vis, [0, 0, 0, 1, 1])
check("CNN visible valid", {r["visibility"]["visible"]["n_valid_runs"] for r in cnn.values()}, {14})
check("ConvNeXt one other feature full", pp(R["cnn_convnext_min1"]["beyond_zero"]["value"]), "+8.2")
d = post["D_cnn_concentration"]["cnn_convnext_min1"]
check("without Feature 6", pp(d["without_feature"]["6"]), "+5.8")

pool = card["prompt_comparison"]["pooled"]
check("prompt delta", pp(pool["delta"]), "−0.2")
check("prompt range", (pp(pool["ci95"][0]), pp(pool["ci95"][1])), ("−3.3", "+2.8"))
eff = card["effort_retest"]
check("Sol effort", pp(eff["sol_effort"]["delta"]), "+0.3"); check("Opus effort", pp(eff["opus_effort"]["delta"]), "+0.6")
check("effort ranges include zero", all(eff[k]["ci95"][0] < 0 < eff[k]["ci95"][1] for k in ("sol_effort", "opus_effort")), True)
bb = card["cnn_comparison"]["backbones"]
check("DINOv3 base", {b["base"] for b in bb.values()}, {"cnn_convnext_min1"})
dl = [b["delta"] for b in bb.values()]
check("DINOv3 min", pp(min(dl)), "+0.0"); check("DINOv3 max", pp(max(dl)), "+1.9")
check("DINOv3 ranges include zero", all(b["ci95"][0] < 0 < b["ci95"][1] for b in bb.values()), True)

js = open(f"{root}/web/app.js", encoding="utf-8").read()
for text in ["+2.3 to +7.5", "70.8% to 95.8%", "first description of the 66 test images", "24.2% to 53.0% of the time for GPT-6.1-Sol, Gemini 3.8 Flash and Claude Opus 5.5", "7.6% for GPT-6-Astra", "+6.3 to +10.1",
             "three models answered none and two answered one", "from +8.2 to +5.8", "by −0.2 (likely range −3.3 to +2.8)",
             "+0.3 for GPT-6.1-Sol and +0.6 for Claude Opus 5.5", "+0.0 to +1.9"]:
    check(f"page text has '{text}'", text in js, True)
print("FAILURES:", fails or "none")
sys.exit(1 if fails else 0)
