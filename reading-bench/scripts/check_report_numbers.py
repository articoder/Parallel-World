#!/usr/bin/env python3
"""Check decimal, percentage and percentage-point tokens against authorised result JSON files."""

import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    "results/v2/scorecard.json",
    "results/v3/scorecard.json",
    "results/v3/posthoc.json",
    "diagnostics/2026-11-13/results/sol_prompts.json",
    "diagnostics/2026-11-13/results/sol_images.json",
    "diagnostics/2026-11-13/results/sol_repeats.json",
    "diagnostics/2026-11-13/results/cnn.json",
    "diagnostics/2026-11-13-astra-extension/results/comparison.json",
    "diagnostics/2026-11-14-hydrogen-extension/results/mechanics.json",
    "diagnostics/2026-11-15-candidate-review/review-summary.json",
    "diagnostics/2026-11-21-astra62-max/results/comparison.json",
    "exports/reader-results/v3/reader.json",
)
ALLOWLIST = {
    "3.8": "Gemini model version, not a measured result.",
    "5.5": "Opus model version, not a measured result.",
    "6.1": "Sol model version, not a measured result.",
    "6.2": "GPT-6.2-Astra Max model version, not a measured result.",
    "0.05": "Family-wise significance level fixed in the analysis plan.",
    "0.100": "Illustrative scale example explaining percentage-point conversion.",
    "1.0": "Pre-agreed diagnostic localisation threshold (0.010, or 1.0 percentage points).",
}
TOKEN = re.compile(
    r"(?<![\w.])[-+]?(?:\d+\.\d+|\d+(?=\s*%))(?:\s*(?:%|percentage\s+points?))?(?![\w%]|\.\d)",
    re.IGNORECASE,
)


def numbers(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from numbers(v)
    elif isinstance(value, list):
        for v in value:
            yield from numbers(v)
    elif isinstance(value, (float, int)) and not isinstance(value, bool):
        yield float(value)


def check(path):
    available = [
        n
        for source in SOURCES
        if (ROOT / source).is_file()
        for n in numbers(json.loads((ROOT / source).read_text()))
    ]
    text = path.read_text().replace("−", "-")
    failures, allowed, checked = [], {}, 0
    for match in TOKEN.finditer(text):
        token = match.group().strip()
        lower = token.lower()
        scaled = lower.endswith("%") or "percentage point" in lower
        raw = re.sub(r"\s*(?:%|percentage\s+points?)$", "", token, flags=re.IGNORECASE).strip()
        places = len(raw.rsplit(".", 1)[1]) if "." in raw else 0
        target = float(raw)
        rendered = f"{target:.{places}f}"
        candidates = [n * 100 if scaled else n for n in available]
        # Also allow percentage-point values written inside a range whose unit appears right before or after.
        if not scaled:
            window = text[max(0, match.start() - 45) : min(len(text), match.end() + 45)].lower()
            if "percentage point" in window or "range" in window:
                candidates = candidates + [n * 100 for n in available]
        checked += 1
        if any(f"{n:.{places}f}" == rendered or (target == 0 and round(n, places) == 0) for n in candidates):
            continue
        key = raw.lstrip("+-")
        if not lower.endswith("%") and key in ALLOWLIST:
            allowed[key] = ALLOWLIST[key]
        else:
            line = text.count("\n", 0, match.start()) + 1
            failures.append(dict(line=line, token=token))
    return dict(
        path=str(path),
        checked_tokens=checked,
        allowed_exceptions=allowed,
        unmatched=failures,
        note="This verifies numeric availability and rounding, not whether a number is attributed to the correct field; source attribution requires review.",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    result = check(args.path)
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["unmatched"]))


if __name__ == "__main__":
    main()
