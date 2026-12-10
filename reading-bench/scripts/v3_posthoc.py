#!/usr/bin/env python3
"""Locked closing-plan exploratory checks; never changes inputs or registered results."""

import argparse
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from readbench.geo.grid import CELLS
from readbench.scoring.compare import feature_values, interval
from readbench.scoring.position import _lift, _position_only_lift
from readbench.scoring.report import load_scored_runs

D10 = ("gpt61_sol_xhigh", "opus55_xhigh", "gpt6_astra", "gemini38_flash")
CNNS = ("cnn_convnext", "cnn_convnext_min1", "cnn_dinov3_convnext", "cnn_dinov3_vitl", "cnn_dinov3_sat")
WINDOW_IMAGES = dict(zip(
    ("w_01", "w_02", "w_03", "w_04", "w_07", "w_08", "w_12", "w_14", "w_15", "w_16"),
    ("item_061", "item_068", "item_016", "item_021", "item_011", "item_035", "item_038", "item_050", "item_010", "item_009")))
INTRO = ("Exploratory checks made after v3 scoring (2026-11-05 and 2026-11-06). "
         "They are not part of the analysis plan and change no registered decision.")


def read_landcover():
    """Refuse any calculation until the complete, pre-scoring label file is present."""
    path = ROOT / "data/coding/landcover_v3.csv"
    rows = list(csv.DictReader(path.open()))
    expected = {(window, cell) for window in WINDOW_IMAGES for cell in CELLS}
    assert len(rows) == 160 and {(r["window_id"], r["cell"]) for r in rows} == expected
    assert all(r["open_grass"] in ("0", "1") and r["item_id"] == WINDOW_IMAGES[r["window_id"]] for r in rows)
    assert all(r["note"] and r["coder"] and r["coded_at"] for r in rows)
    saved_hash = (ROOT / "data/qa/close/landcover.sha256").read_text().split()[0]
    assert sha256(path.read_bytes()).hexdigest() == saved_hash, "Landcover labels changed after completion"
    return {w: frozenset(r["cell"] for r in rows if r["window_id"] == w and r["open_grass"] == "1")
            for w in WINDOW_IMAGES}


def aggregate(rows, values):
    """Equal weights: repeats within item, items within feature, then features."""
    return (rows.assign(value=values).groupby(["feature", "item_id"], sort=True)["value"].mean()
            .groupby("feature", sort=True).mean())


def summary(values):
    values = np.asarray(values, dtype=float)
    return dict(value=float(values.mean()) if len(values) else None,
                ci95=interval(values), n_features=len(values))


def difference(values):
    out = summary(values)
    lo, hi = out["ci95"]
    out["status"] = ("higher" if lo is not None and lo > 1e-12 else
                     "lower" if hi is not None and hi < -1e-12 else "no clear difference")
    return out


def calculate(frame, context, grass, readers):
    eligible = frame[frame["eligible"].eq(True)]
    features = eligible[eligible["kind"].eq("feature")].copy()
    features["feature"] = features["feature"].astype(int)
    keys = {f: tuple(dict.fromkeys(map(frozenset, g["key"])))
            for f, g in features.groupby("feature", sort=True)}
    assert len(keys) == 10 and all(len(v) == 1 for v in keys.values())
    feature_ids = sorted(keys)
    feature_items = {i: item for i, item in context["items"].items() if item["kind"] == "feature"}
    feature_windows = {context["keys"][i]["feature"]: item["window_id"] for i, item in feature_items.items()}
    assert len(feature_items) == 58 and set(feature_windows.values()) == set(grass)

    def value(picks, feature):
        return (_lift(picks, keys[feature][0]) - _position_only_lift(picks, feature, keys)) if picks else 0.0

    @lru_cache(maxsize=None)
    def grass_value(window, feature, n):
        cells = tuple(c for c in CELLS if c in grass[window])
        n = min(n, len(cells))
        if n == 0:
            return 0.0
        enumerated = float(np.mean([value(selection, feature) for selection in combinations(cells, n)]))
        # Independent finite-population check: every grass cell has the same inclusion probability.
        # The expected precision is therefore the key/grass overlap divided by the grass pool size.
        analytical = value(cells, feature)
        assert abs(enumerated - analytical) < 1e-12
        return enumerated

    counts = {c: sum(c in keys[f][0] for f in feature_ids) for c in CELLS}
    singles = {c: float(np.mean([_lift((c,), keys[f][0]) for f in feature_ids])) for c in CELLS}
    single = max((v, c) for c, v in singles.items())
    triple = max((float(np.mean([_lift(p, keys[f][0]) for f in feature_ids])), p)
                 for p in combinations(CELLS, 3))
    main = {reader: summary(feature_values(frame, reader)["beyond"]) for reader in (*readers, "brightness")}
    a = dict(cell_counts=counts, n_features=len(keys), n_strict_key_cells=sum(counts.values()),
             fixed_single_L=singles, best_single=dict(cells=[single[1]], L=single[0]),
             best_three=dict(cells=list(triple[1]), L=triple[0]),
             selection="Maximised strict L after inspecting keys; illustrative rules, not baselines.",
             reader_primary=main)
    b, c, d, e, selection, paired = {}, {}, {}, {}, {}, {}
    for reader in readers:
        rows = features[features["reader_id"].eq(reader)].copy()
        actual = aggregate(rows, [value(r.picks, r.feature) for r in rows.itertuples()])
        official = feature_values(frame, reader)["beyond"]
        assert np.allclose(actual, official, atol=1e-12, rtol=0)
        pool = rows["picks"].tolist()  # Multiset of whole answers, including abstentions; reference definition.
        habit = {f: float(np.mean([value(p, f) for p in pool])) for f in feature_ids}
        common = [f for f in feature_ids if f in actual]
        observed, habitual = [actual[f] for f in common], [habit[f] for f in common]
        correlation = (float(np.corrcoef(observed, habitual)[0, 1])
                       if len(common) > 1 and np.std(observed) > 0 and np.std(habitual) > 0 else None)
        b[reader] = dict(correlation=correlation, n_pooled_runs=len(pool),
                         features={str(f): dict(actual=float(actual[f]), habit=habit[f],
                                               difference=float(actual[f] - habit[f])) for f in common})
        c[reader] = {str(f): float(v) for f, v in actual.items()}
        if reader in CNNS:
            n_items = rows.groupby("feature")["item_id"].nunique().to_dict()
            # CNN readers have one repeat by protocol. This guards the specified contribution formula.
            assert rows.groupby("item_id").size().max() == 1
            contributions = [dict(item_id=r.item_id, feature=int(r.feature), layer_id=r.layer_id,
                                  expectation=r.expectation, picks=r.picks, run_value=value(r.picks, r.feature),
                                  contribution=value(r.picks, r.feature) / (n_items[r.feature] * len(keys)))
                             for r in rows.itertuples()]
            contributions.sort(key=lambda r: (-r["contribution"], r["item_id"]))
            d[reader] = dict(all=float(actual.mean()),
                             without_feature={str(f): float(actual.drop(f).mean()) for f in actual.index},
                             without_F6_F7=float(actual.drop([6, 7]).mean()),
                             n_positive_features=int((actual > 0).sum()), n_features=len(actual),
                             top_contributions=contributions[:3])
        e[reader] = {}
        for expectation in ("visible", "not_visible", "not_reported"):
            group = rows[rows["expectation"].eq(expectation)]
            e[reader][expectation] = dict(n_items=int(group["item_id"].nunique()), n_runs=len(group),
                                          n_answered=int(group["picks"].map(bool).sum()),
                                          answer_fraction=float(group["picks"].map(bool).mean()) if len(group) else None,
                                          run_pooled_value=float(np.mean([value(r.picks, r.feature) for r in group.itertuples()])) if len(group) else None)
        answered = rows[rows["picks"].map(bool)]
        n_picks = int(answered["picks"].map(len).sum())
        n_grass = sum(len(set(r.picks) & grass[r.window_id]) for r in answered.itertuples())
        same_items = answered.drop_duplicates("item_id")
        selection[reader] = dict(n_answered_runs=len(answered), n_answered_items=len(same_items), n_picks=n_picks,
                                 n_grass_picks=n_grass, grass_pick_fraction=n_grass / n_picks if n_picks else None,
                                 same_item_grass_fraction=float(np.mean([len(grass[r.window_id]) / 16 for r in same_items.itertuples()])) if len(same_items) else None)
        if reader in CNNS:
            control = aggregate(rows, [grass_value(r.window_id, r.feature, len(r.picks)) for r in rows.itertuples()])
            paired[reader] = dict(cnn=summary(actual), grass_random=summary(control),
                                  cnn_minus_grass=difference(actual - control),
                                  features={str(f): dict(cnn=float(actual[f]), grass_random=float(control[f]),
                                                        difference=float(actual[f] - control[f])) for f in actual.index})
    unpaired_rows = pd.DataFrame([dict(item_id=i, feature=context["keys"][i]["feature"], window_id=it["window_id"])
                                  for i, it in feature_items.items()])
    unpaired = aggregate(unpaired_rows, [grass_value(r.window_id, r.feature, 3) for r in unpaired_rows.itertuples()])
    n_grass_keys = sum(len(keys[f][0] & grass[feature_windows[f]]) for f in feature_ids)
    landcover = dict(n_cells=160, n_open_grass=sum(map(len, grass.values())),
                     open_grass_fraction=sum(map(len, grass.values())) / 160,
                     n_strict_key_cells=sum(counts.values()), n_grass_key_cells=n_grass_keys,
                     strict_key_grass_fraction=n_grass_keys / sum(counts.values()),
                     selection=selection, paired=paired,
                     unpaired_three=dict(**summary(unpaired), features={str(f): float(v) for f, v in unpaired.items()}),
                     labels="AI visual judgements of ten April RGB windows; completed before these computations.",
                     selection_weighting="Grass fraction of selected cells pools picks; same-item grass fraction weights each distinct answered feature item equally.",
                     random_control="Exact uniform enumeration of all subsets of size min(number of picks, number of grass cells); no grass or CNN abstention gives zero.")
    coverage = {}
    for reader in (*readers, "brightness"):
        records = frame[frame["reader_id"].eq(reader)]
        valid = records[records["eligible"].eq(True)]
        expected = 66 * (3 if reader in D10 else 1)
        coverage[reader] = dict(n_expected=expected, n_records=len(records), n_valid=len(valid),
                                n_missing=expected - len(records), n_excluded=len(records) - len(valid),
                                valid_by_repeat={str(int(k)): int(v) for k, v in valid.groupby("repeat").size().items()})
    return dict(intro=INTRO, readers=list(readers),
                coverage=coverage,
                metric="Strict lift minus leave-other-feature-key position lift; abstentions zero; repeats to items to features to mean.",
                bootstrap=dict(seed=20261102, repetitions=10000, quantiles=[0.025, 0.975]),
                habit_definition="Pool complete answer sets, including empty answers and repeated selections, equally across eligible feature runs; score that fixed empirical habit on each feature (as in the retained reference script).",
                visibility_caution="Descriptive run-pooled values: visibility is confounded with feature and layer.",
                A_position=a, B_habit=b, C_feature_values=c, D_cnn_concentration=d,
                E_visibility=e, F_landcover=landcover)


def fmt(value):
    return "—" if value is None else f"{value:.3f}"


def pct(value):
    return "—" if value is None else f"{value * 100:.1f}%"


def estimate(result):
    return f"{fmt(result['value'])} [{fmt(result['ci95'][0])}, {fmt(result['ci95'][1])}]"


def markdown(result):
    a, b, c, d, e, f = (result[k] for k in ("A_position", "B_habit", "C_feature_values", "D_cnn_concentration", "E_visibility", "F_landcover"))
    lines = [INTRO, "", "# v3 closing exploratory checks", "", result["metric"], "",
             "Eligible records use the same validity, tool-use, error, manifest and identity checks as `load_scored_runs(\"v3\")`. "
             "Intervals resample features 10,000 times with seed 20261102. Gemini, when present, is a post-plan supplement.", "",
             "## A. Position alone", "", a["selection"], "", "| Cell | Features whose strict key includes cell | Fixed single-cell strict L |", "|---|---:|---:|"]
    incomplete = [(reader, v) for reader, v in result["coverage"].items() if v["n_valid"] < v["n_expected"]]
    if incomplete:
        notices = [f"**Partial coverage — {reader}:** {v['n_valid']}/{v['n_expected']} expected records are valid; "
                   f"{v['n_records']} recorded, {v['n_excluded']} excluded and {v['n_missing']} not run. "
                   f"Valid records by repeat: {v['valid_by_repeat']}. The run log records the stop reason; "
                   "these supplementary values use the available records, with unequal repeat coverage."
                   for reader, v in incomplete]
        lines[8:8] = ["\n\n".join(notices), ""]
    lines += [f"| {cell} | {a['cell_counts'][cell]} | {fmt(a['fixed_single_L'][cell])} |" for cell in CELLS]
    lines += ["", f"Best fixed single: {', '.join(a['best_single']['cells'])}, L {fmt(a['best_single']['L'])}. "
              f"Best fixed triple: {', '.join(a['best_three']['cells'])}, L {fmt(a['best_three']['L'])}.", "",
              "Primary measure, including the brightness rule:", "", "| Reader | Beyond position, abstentions zero [95% interval] |", "|---|---:|"]
    lines += [f"| {r} | {estimate(v)} |" for r, v in a["reader_primary"].items()]
    lines += ["", "## B. Pooled selection habit", "", result["habit_definition"], "",
              "These within-sample associations are exploratory; they do not measure independent predictive accuracy.", ""]
    for reader, row in b.items():
        lines += [f"### {reader}", "", f"Correlation: {fmt(row['correlation'])}; pooled feature runs: {row['n_pooled_runs']}.", "",
                  "| Feature | Actual | Habit | Actual minus habit |", "|---|---:|---:|---:|"]
        lines += [f"| F{feature} | {fmt(v['actual'])} | {fmt(v['habit'])} | {fmt(v['difference'])} |" for feature, v in row["features"].items()]
        lines += [""]
    feature_ids = list(next(iter(c.values())))
    lines += ["## C. Per-feature primary values", "", "| Reader | " + " | ".join("F" + x for x in feature_ids) + " |",
              "|---|" + "---:|" * len(feature_ids)]
    lines += ["| " + reader + " | " + " | ".join(fmt(values.get(x)) for x in feature_ids) + " |" for reader, values in c.items()]
    lines += ["", "## D. CNN concentration", "", "Leave-one-feature-out values recalculate the mean across the remaining features; they do not change the original position comparator.", ""]
    for reader, row in d.items():
        lines += [f"### {reader}", "", f"All features: {fmt(row['all'])}; without F6 and F7: {fmt(row['without_F6_F7'])}; positive features: {row['n_positive_features']}/{row['n_features']}.", "",
                  "| Removed feature | Remaining mean |", "|---|---:|"]
        lines += [f"| F{feature} | {fmt(v)} |" for feature, v in row["without_feature"].items()]
        lines += ["", "Largest run contributions (run value / feature item count / ten features):", "",
                  "| Item | Feature | Layer | Report visibility | Picks | Run value | Contribution |", "|---|---|---|---|---|---:|---:|"]
        lines += [f"| {r['item_id']} | F{r['feature']} | {r['layer_id']} | {r['expectation']} | {', '.join(r['picks']) or 'abstain'} | {fmt(r['run_value'])} | {fmt(r['contribution'])} |" for r in row["top_contributions"]]
        lines += [""]
    lines += ["## E. Reported visibility", "", result["visibility_caution"], "", "| Reader | Visibility | Items | Runs | Answered | Answer fraction | Run-pooled primary value |", "|---|---|---:|---:|---:|---:|---:|"]
    lines += [f"| {reader} | {category} | {row['n_items']} | {row['n_runs']} | {row['n_answered']} | {pct(row['answer_fraction'])} | {fmt(row['run_pooled_value'])} |" for reader, groups in e.items() for category, row in groups.items()]
    lines += ["", "## F. Open-grass control", "", f["labels"], "",
              f"Open grass: {f['n_open_grass']}/{f['n_cells']} cells ({pct(f['open_grass_fraction'])}); strict-key cells on open grass: {f['n_grass_key_cells']}/{f['n_strict_key_cells']} ({pct(f['strict_key_grass_fraction'])}).", "",
              f["selection_weighting"], "", "| Reader | Answered runs | Answered items | Grass picks / all picks | Grass pick share | Grass share in the same items |", "|---|---:|---:|---:|---:|---:|"]
    lines += [f"| {reader} | {v['n_answered_runs']} | {v['n_answered_items']} | {v['n_grass_picks']}/{v['n_picks']} | {pct(v['grass_pick_fraction'])} | {pct(v['same_item_grass_fraction'])} |" for reader, v in f["selection"].items()]
    lines += ["", f["random_control"], "", "| CNN | CNN value | Matched grass-random value | CNN minus grass [95% interval] | Label |", "|---|---:|---:|---:|---|"]
    for reader, v in f["paired"].items():
        lines += [f"| {reader} | {fmt(v['cnn']['value'])} | {fmt(v['grass_random']['value'])} | {estimate(v['cnn_minus_grass'])} | {v['cnn_minus_grass']['status']} |"]
    lines += ["", f"Unpaired grass-random rule (three cells on every feature item): {estimate(f['unpaired_three'])}.", ""]
    interpretations = {"no clear difference": "On these images, the CNN's score beyond position cannot be separated from random selection within open grass.",
                       "higher": "On these images, the CNN's selections within grass carry information beyond land cover.",
                       "lower": "On these images, the CNN's score beyond position is lower than random selection within open grass."}
    for reader, v in f["paired"].items():
        lines += [f"{reader}: {interpretations[v['cnn_minus_grass']['status']]} The labels were made by AI visual review and cover only ten windows.", ""]
    lines += ["## Reproduction", "", "Run `python scripts/v3_posthoc.py` with the readbench environment. During the unfinished Gemini run, `--without-gemini` excludes that reader entirely. The final deliverable uses the default command.", "",
              "The three scripts under `scripts/v3_posthoc_reference/` are retained unchanged. Source hashes:", "", "```json", json.dumps(result["source_sha256"], indent=2, sort_keys=True), "```", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--without-gemini", action="store_true")
    args = parser.parse_args()
    grass = read_landcover()
    frame, context = load_scored_runs("v3")
    readers = tuple(r for r in (*D10, *CNNS) if not (args.without_gemini and r == "gemini38_flash"))
    if args.without_gemini:
        frame = frame[~frame["reader_id"].eq("gemini38_flash")]
    result = calculate(frame, context, grass, readers)
    sources = ["data/coding/landcover_v3.csv", "data/items/v3/manifest.json", "data/keys/v3/keys.jsonl",
               "results/v3/analysis_plan.md", "PLAN-CLOSE.md", "scripts/v3_posthoc.py"]
    sources += [f"runs/v3/{reader}.jsonl" for reader in (*readers, "brightness")]
    result["source_sha256"] = {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in sources}
    out = ROOT / "results/v3"
    (out / "posthoc.json").write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    (out / "posthoc.md").write_text(markdown(result))
    print(f"Saved exploratory checks for {len(readers)} readers; labels validated before calculation.")


if __name__ == "__main__":
    main()
