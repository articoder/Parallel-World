#!/usr/bin/env python3
"""Check the exact v3 invariants fixed in PLAN-CLOSE §1.1.6."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATHS = ("prompt_comparison", "cnn_comparison", "agreement_with_v2",
         "effort_retest.sol_effort", "effort_retest.opus_effort",
         "effort_retest.astra_retest", "position_checks", "lenient_coverage",
         "manifest", "lock")


def differences(before, after):
    changed = []
    for path in PATHS:
        left, right = before, after
        for key in path.split("."):
            left = left.get(key) if isinstance(left, dict) else None
            right = right.get(key) if isinstance(right, dict) else None
        if left != right:
            changed.append(path)
    for reader, left in before["readers"].items():
        right = after["readers"].get(reader, {})
        if {k: v for k, v in left.items() if k != "coding"} != {
                k: v for k, v in right.items() if k != "coding"}:
            changed.append(f"readers.{reader} (excluding coding)")
    return changed


def main():
    before = json.loads((ROOT / "data/qa/close/before/v3/scorecard.json").read_text())
    after = json.loads((ROOT / "results/v3/scorecard.json").read_text())
    changed = differences(before, after)
    for path in changed:
        print("DIFF", path)
    if not changed:
        print("OK: all original v3 results are unchanged (except coding)")
    return bool(changed)


if __name__ == "__main__":
    raise SystemExit(main())
