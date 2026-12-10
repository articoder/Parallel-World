"""Join immutable inputs and scored logs, then export reproducible reports."""

from collections import Counter, defaultdict
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import FancyBboxPatch
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

from ..answer import parse_answer
from ..config import ROOT_DIR, load_protocol, load_site, set_readers, set_spec
from ..geo.grid import CELLS
from ..lock import lock_for_set, verify_lock
from ..readers.agy_cli import revalidate_fenced_finish
from ..runner import item_prompt, sha256, snapshot_hash, load_examples
from .aggregate import (cluster_bootstrap_ci, feature_averaged_lift, permutation_p,
                        shape_match, stability, valid_runs, visibility_breakdown)
from .coding import CODE_FIELDS, coding_rates, merge_coding
from .contrasts import analyse_contrasts
from .metrics import lenient_metrics, run_metrics
from .position import position_checks

READER_COLOURS = {"gpt61_sol": "#2563eb", "opus55": "#b45309", "cnn_convnext": "#138468",
                  "gpt6_astra": "#c02683",
                  "brightness": "#8b5cf6", "gemini38_flash": "#db2777",
                  "qwen38_27b": "#0891b2", "gemma4_31b": "#be123c"}
READER_COLOURS.update(gpt61_sol_xhigh="#1d4ed8", gpt61_sol_xhigh_tuned="#60a5fa",
                      opus55_xhigh="#92400e", opus55_xhigh_tuned="#f59e0b", gpt6_astra_tuned="#f472b6",
                      cnn_convnext_min1="#0f766e", cnn_dinov3_convnext="#4d7c0f",
                      cnn_dinov3_vitl="#65a30d", cnn_dinov3_sat="#a16207")

POSITION_INTRO = "Added on 2026-11-04 after scoring; not part of the analysis fixed before scoring. Strict keys only."


def _jsonable(value):
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if value is pd.NA or value is None:
        return None
    if isinstance(value, (float, np.floating)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    return value


def _spec_hash(spec):
    return snapshot_hash({"route": spec.route, "model": spec.model, "settings": spec.settings})


def load_scored_runs(set_id):
    lock = lock_for_set(set_id)
    ok, changed = verify_lock(lock["lock_id"]) if lock else (False, ["no protocol lock"])
    if not ok:
        raise ValueError("Protocol lock verification failed: " + ", ".join(changed))
    config = ROOT_DIR / "config"
    protocol = load_protocol(path=config / "protocol.yaml")
    site = load_site(path=config / "site.yaml")
    specs = set_readers(set_id, config_dir=config)
    folder = ROOT_DIR / "data/items" / set_id
    key_path = ROOT_DIR / "data/keys" / set_id / "keys.jsonl"
    manifest = json.loads((folder / "manifest.json").read_text())
    if (sha256((folder / "items.jsonl").read_bytes()) != manifest["items_sha256"]
            or sha256(key_path.read_bytes()) != manifest["keys_sha256"]):
        raise ValueError("Item/key manifest hash changed")
    items = {r["item_id"]: r for r in map(json.loads, (folder / "items.jsonl").read_text().splitlines())}
    keys = {r["item_id"]: r for r in map(json.loads, key_path.read_text().splitlines())}
    if items.keys() != keys.keys():
        raise ValueError("Item/key ids differ")
    for item in items.values():
        if sha256((ROOT_DIR / item["image"]).read_bytes()) != item["image_sha256"]:
            raise ValueError("Image hash changed: " + item["item_id"])
    layers = {layer.id: layer for layer in site.layers}
    examples = load_examples(set_id)["examples"] if any(spec.settings.get("examples") for spec in specs) else {}
    prompts = {(spec.id, i): sha256(item_prompt(item, layers[item["layer_id"]], spec,
                examples[i] if spec.settings.get("examples") else []).encode()) for spec in specs for i, item in items.items()}
    schema_bytes = (config / "prompts/locate_describe_v1.schema.json").read_bytes()
    schema_sha = sha256(schema_bytes)
    schema = json.loads(schema_bytes)
    spec_map = {spec.id: spec for spec in specs}
    ignored, seen, rows, scored_started_at, revalidated_finishes = Counter(), {}, [], [], []
    for path in sorted((ROOT_DIR / "runs" / set_id).glob("*.jsonl")):
        for raw in map(json.loads, path.read_text().splitlines()):
            if raw["scored"]:
                scored_started_at.append(raw["started_at"])
            item = items.get(raw["item_id"])
            spec = spec_map.get(raw["reader_id"])
            reason = None
            if not raw["scored"] or (item and item["kind"] == "dev"):
                reason = "dev"
            elif spec is None:
                reason = "disabled_reader"
            elif raw["set"] != set_id or item is None:
                reason = "unknown_item"
            elif raw["settings_sha256"] != _spec_hash(spec):
                reason = "settings"
            elif raw["lock_id"] != lock["lock_id"]:
                reason = "lock"
            elif raw["image_sha256"] != item["image_sha256"]:
                reason = "image"
            elif raw["prompt_sha256"] != prompts[spec.id, item["item_id"]] or raw["schema_sha256"] != schema_sha:
                reason = "prompt_schema"
            elif spec.settings.get("examples") and raw.get("example_sha256") != [e["image_sha256"] for e in examples[item["item_id"]]]:
                reason = "examples" if set_id == "v3" else "prompt_schema"
            elif raw["repeat"] not in range(1, (1 if spec.route in {"brightness", "cnn_prototype"} else protocol.runs.repeats_vlm) + 1):
                reason = "repeat"
            identity = tuple(raw[k] for k in ("reader_id", "settings_sha256", "image_sha256", "repeat", "lock_id"))
            replace_at = None
            if reason is None and identity in seen:
                previous = rows[seen[identity]]
                if (raw.get("retry_of") == previous["run_id"] and previous["error"]
                        and not previous["valid"] and not previous["tool_used"]):
                    replace_at = seen[identity]
                    ignored["superseded_error"] += 1
                else:
                    reason = "duplicate"
            if reason:
                ignored[reason] += 1
                continue
            if (set_id == "v2" and spec.route == "agy_cli" and raw["tool_used"] and not raw["valid"]
                    and revalidate_fenced_finish(raw, schema)):
                parsed = parse_answer(raw["raw_output"], schema)
                if parsed.valid and not parsed.violations and parsed.answer.model_dump() == raw["answer"]:
                    raw = {**raw, "valid": True, "tool_used": False, "revalidated_finish": True}
                    revalidated_finishes.append(raw["run_id"])
            key = keys[raw["item_id"]]
            layer = layers[item["layer_id"]]
            answer = raw.get("answer") or {}
            picks = [p["cell"] for p in answer.get("cells", [])]
            eligible = bool(raw["valid"] and not raw["tool_used"] and not raw["error"])
            metrics = run_metrics(picks, key["key_strict"])
            if not eligible:
                metrics = {name: None for name in metrics}
            row = {**raw, **{k: item[k] for k in ("kind", "layer_id", "window_id")},
                         **{k: key[k] for k in ("feature", "expectation", "shape_ok", "confounds")},
                         "key": key["key_strict"], "key_lenient": key.get("key_lenient"),
                         "picks": picks, "shapes": [p["shape"] for p in answer.get("cells", [])],
                         "description": answer.get("description", ""), "eligible": eligible, **metrics,
                         "source": layer.source, "layer_kind": layer.kind, "index": layer.index, "month": layer.month}
            if replace_at is None:
                seen[identity] = len(rows)
                rows.append(row)
            else:
                rows[replace_at] = row
    columns = ["run_id", "reader_id", "route", "repeat", "valid", "tool_used", "error", "eligible", "feature",
               "item_id", "kind", "lift", "top1", "chance", "abstain", "false_alarm", "expectation", "picks", "shapes", "key", "shape_ok"]
    frame = pd.DataFrame(rows) if rows else pd.DataFrame(columns=columns)
    frame = merge_coding(frame, ROOT_DIR / "data/coding/description_codes.csv")
    return frame, dict(protocol=protocol, specs=specs, items=items, keys=keys, layers=layers, manifest=manifest,
                       lock=lock, ignored=dict(ignored), scored_started_at=scored_started_at,
                       revalidated_finishes=revalidated_finishes, examples=examples)


def _summary(frame, protocol, *, include_visibility=True):
    valid = valid_runs(frame)
    features = valid[valid["feature"].notna()]
    background = valid[valid["kind"].eq("background")]
    top = features.assign(lift=features["top1"] - features["chance"])
    result = dict(
        L=feature_averaged_lift(frame),
        ci95=cluster_bootstrap_ci(frame, protocol.scoring.bootstrap_reps, protocol.seed),
        p_value=permutation_p(frame, protocol.scoring.permutation_reps, protocol.seed),
        top1_lift=feature_averaged_lift(top),
        abstention_rate=float(features["abstain"].mean()) if len(features) else None,
        false_alarm_rate=float(background["false_alarm"].mean()) if len(background) else None,
        stability=stability(frame), shape_match=shape_match(frame),
        n_valid=len(valid), n_feature_runs=len(features), n_background_runs=len(background),
        n_features=int(features["feature"].nunique()),
        n_features_with_lift=int(features.dropna(subset=["lift"])["feature"].nunique()),
    )
    if include_visibility:
        result["visibility"] = visibility_breakdown(frame, protocol.scoring.bootstrap_reps, protocol.seed)
    return result


def _source_breakdown(frame, protocol):
    result = {}
    for source in ("survey_product", "report_figure"):
        selected = frame[frame["source"].eq(source)]
        if selected.empty:
            continue
        summary = _summary(selected, protocol)
        for category in ("visible", "not_visible", "not_reported"):
            subset = selected[selected["expectation"].eq(category)]
            metrics = _summary(subset, protocol, include_visibility=False)
            summary["visibility"][category].update({k: metrics[k] for k in
                ("p_value", "abstention_rate", "false_alarm_rate", "n_feature_runs", "n_background_runs")})
        result[source] = summary
    return result


def _grid_results(specs, protocol):
    folder = ROOT_DIR / "data/gridcheck"
    if not (folder / "keys.json").exists():
        return {}
    config = ROOT_DIR / "config"
    expected = {r["image_sha256"] for r in json.loads((folder / "keys.json").read_text())
                if Path(r["image"]).is_file() and sha256(Path(r["image"]).read_bytes()) == r["image_sha256"]}
    hashes = {name: sha256((config / path).read_bytes()) for name, path in (
        ("prompt_sha256", "prompts/gridcheck_v1.txt"), ("schema_sha256", "prompts/gridcheck_v1.schema.json"),
        ("protocol_sha256", "protocol.yaml"))}
    records = [r for path in sorted(folder.glob("records_*.jsonl")) for r in map(json.loads, path.read_text().splitlines())]
    result = {}
    for spec in specs:
        if spec.route in {"brightness", "cnn_prototype"}:
            continue
        if spec.settings.get("examples"):
            from ..gridcheck import gridcheck_status
            result[spec.id] = gridcheck_status().get(spec.id, dict(correct=0, n=0, passed=False, copied=0))
            continue
        current = {r["image_sha256"]: r for r in records if r["reader_id"] == spec.id
                   and r["settings_sha256"] == _spec_hash(spec) and r["image_sha256"] in expected
                   and all(r[name] == digest for name, digest in hashes.items())
                   and r["valid"] and not r["tool_used"] and not r["error"]}
        correct = sum(r["correct"] for r in current.values())
        result[spec.id] = dict(correct=correct, n=len(current),
                               passed=len(current) == protocol.gridcheck.n_images and correct >= protocol.gridcheck.pass_min)
    return result


def _matrix(frame, context):
    rows = []
    valid = valid_runs(frame)
    for item_id, item in context["items"].items():
        if item["kind"] != "feature":
            continue
        key = context["keys"][item_id]
        selected = valid[valid["item_id"].eq(item_id)]
        rows.append(dict(feature=key["feature"], layer_id=item["layer_id"], expectation=key["expectation"],
                         confounds="; ".join(key["confounds"]), n_valid=len(selected),
                         n_nonabstaining=int(selected["lift"].notna().sum()),
                         L=float(selected["lift"].mean()) if selected["lift"].notna().any() else None))
    return pd.DataFrame(rows).sort_values(["feature", "layer_id"])


def _matrix_figure(matrix, reader_id, output, layers=None, *, report_figures=False):
    features = sorted(matrix["feature"].unique())
    layer_ids = sorted(matrix["layer_id"].unique())
    cells = {(row.feature, row.layer_id): row for row in matrix.itertuples(index=False)}
    visibility = {"visible": "Visible", "not_visible": "Not visible", "not_reported": "Not reported"}
    ink, muted, line = "#202124", "#535964", "#e4e6eb"
    cmap = LinearSegmentedColormap.from_list("lift", ["#efbc94", "#f7f8fa", "#8bb5f7"])
    norm = Normalize(-1, 1)
    width = max(4.7, 0.72 + 2.0 * len(layer_ids))
    height = 1.73 + 0.43 * len(features)
    fig, ax = plt.subplots(figsize=(width, height))
    fig.subplots_adjust(left=0.44 / width, right=1 - 0.12 / width,
                        top=1 - 1.01 / height, bottom=0.72 / height)
    ax.set(xlim=(0, len(layer_ids)), ylim=(len(features) - 0.5, -0.5))
    ax.set_axis_off()

    heading = "Lift by feature and layer · Report figures" if report_figures else "Lift by feature and layer"
    fig.text(0.14 / width, 1 - 0.13 / height, heading,
             fontsize=12, fontweight="bold", color=ink, va="top")
    fig.text(0.14 / width, 1 - 0.38 / height, f"{reader_id}  ·  Strict reference key",
             fontsize=8.5, color=muted, va="top")
    for x, layer_id in enumerate(layer_ids):
        layer = (layers or {}).get(layer_id)
        title = layer.index if layer else layer_id.replace("_", " ")
        if report_figures:
            title += " · Report figure"
        ax.text(x + 0.5, -1.07, title, ha="center", va="center", fontsize=10,
                fontweight="bold", color=ink)
        if layer:
            survey = layer.survey.replace(" or April 2024 (flight not stated)", "\n or April 2024 (flight not stated)") if report_figures else layer.survey
            ax.text(x + 0.5, -0.76, survey, ha="center", va="center", fontsize=8.5, color=muted)

    for y, feature in enumerate(features):
        ax.text(-0.07, y, f"F{int(feature)}", ha="right", va="center",
                fontsize=9, fontweight="bold", color=ink)
        for x, layer_id in enumerate(layer_ids):
            row = cells.get((feature, layer_id))
            scored = row is not None and pd.notna(row.L)
            if scored:
                value = float(row.L)
                label = (f"{value:+.2f}".replace("-", "−") if value else "0.00")
                fill = cmap(norm(value))
            elif row is None:
                label, fill = "No image", "white"
            else:
                label = "Abstained" if row.n_valid else "No valid runs"
                fill = "#f2f3f5"

            ax.add_patch(FancyBboxPatch(
                (x + 0.035, y - 0.43), 0.93, 0.86, boxstyle="round,pad=0,rounding_size=0.1",
                facecolor=fill, edgecolor=line if row is not None else "#a4a8b2",
                linewidth=0.65, linestyle="-" if row is not None else "--",
            ))
            ax.text(x + 0.5, y - 0.14 if row is not None else y, label, ha="center", va="center",
                    fontsize=11 if scored else 9, fontweight="bold" if scored else "normal",
                    color=ink if scored else muted)
            if row is not None:
                tag = visibility[row.expectation] + (" *" if row.confounds else "")
                ax.text(x + 0.5, y + 0.20, tag, ha="center", va="center", fontsize=8.5, color=muted)

    scale = fig.add_axes([0.70 / width, 0.48 / height, (width - 1.40) / width, 0.075 / height])
    legend = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), cax=scale, orientation="horizontal",
                          ticks=[-1, 0, 1])
    legend.outline.set_edgecolor(line)
    legend.set_ticklabels(["−1  Below chance", "0  Chance", "+1  Above chance"])
    legend.ax.tick_params(length=0, labelsize=8, colors=muted)
    fig.text(0.14 / width, 0.11 / height, "Small labels show survey visibility. * See CSV for possible confounds.",
             fontsize=8, color=muted)
    fig.savefig(output, dpi=175)
    plt.close(fig)


def _examples(frame, context, reader_id, folder):
    features = valid_runs(frame)
    features = features[features["feature"].notna()]
    files = []
    for kind, selected in (("hit", features[features["precision"].fillna(0) > 0]),
                           ("failure", features[features["precision"].fillna(0) == 0])):
        selected = selected.sort_values(["item_id", "repeat", "run_id"]).drop_duplicates("item_id").head(3)
        for number, (_, row) in enumerate(selected.iterrows(), 1):
            item = context["items"][row["item_id"]]
            image = Image.open(ROOT_DIR / item["image"]).convert("RGB")
            draw = ImageDraw.Draw(image)
            margin, step = (image.width - item["px"]) // 2, item["px"] / 4
            for cells, colour, inset in ((row["key"], "#ffb000", 5), (row["picks"], "#1464f4", 11)):
                for index, cell in enumerate(cells):
                    y, x = divmod(CELLS.index(cell), 4)
                    box = (margin + x * step + inset, margin + y * step + inset,
                           margin + (x + 1) * step - inset, margin + (y + 1) * step - inset)
                    draw.rectangle(box, outline=colour, width=7 if index == 0 else 4)
            draw.rectangle((0, 0, image.width, 30), fill="white")
            draw.text((8, 8), f"{reader_id} / {row['item_id']} / {kind}: blue picks; amber answer", fill="black")
            path = folder / f"{reader_id}_{kind}_{number}.png"
            image.save(path)
            files.append(str(path.relative_to(folder.parent.parent)))
    return files


def _lenient_coverage(items, keys):
    sizes = {"feature": [], "background": []}
    by_feature = defaultdict(list)
    for item in items:
        key = keys[item["item_id"]]
        cells = key.get("key_lenient")
        size = len(set(cells)) if cells is not None else None
        if size is not None:
            sizes[item["kind"]].append(size)
        if item["kind"] == "feature":
            by_feature[key["feature"]].append(size)
    return {**{kind: dict(n_items=len(values), mean=sum(values) / len(values) if values else None,
                          min=min(values, default=None), max=max(values, default=None))
               for kind, values in sizes.items()},
            "full_grid_features": sorted(feature for feature, values in by_feature.items()
                                         if all(size == len(CELLS) for size in values))}


def score_set(set_id):
    frame, context = load_scored_runs(set_id)
    if frame.empty:
        raise ValueError("No scored records; dev records are never scored")
    protocol = context["protocol"]
    output = ROOT_DIR / "results" / set_id
    figures, examples = output / "figures", output / "figures/examples"
    examples.mkdir(parents=True, exist_ok=True)
    coded = coding_rates(frame)
    card = dict(set=set_id, lock=context["lock"], manifest=context["manifest"], ignored=context["ignored"],
                gridcheck=_grid_results(context["specs"], protocol), readers={}, complete=True,
                data_through=max(frame["started_at"]),
                lenient_available=any(key.get("key_lenient") is not None for key in context["keys"].values()))
    scored_items = [i for i in context["items"].values() if i["kind"] != "dev"]
    card["lenient_coverage"] = _lenient_coverage(scored_items, context["keys"])
    post_lock = set_spec(set_id, path=ROOT_DIR / "config/sets.yaml").post_lock_readers
    if set_id == "v3" and post_lock:
        card["post_lock_readers"] = post_lock
    position = position_checks(frame, seed=protocol.seed, bootstrap_reps=protocol.scoring.bootstrap_reps,
                               permutation_reps=protocol.scoring.permutation_reps,
                               reader_ids=[spec.id for spec in context["specs"]],
                               family=[spec.id for spec in context["specs"] if spec.id not in post_lock]
                               if post_lock else None)
    card["position_checks"] = position["position_checks"]
    figure_ids = {layer.id for layer in context["layers"].values() if layer.source == "report_figure"}
    card["has_figure_layers"] = any(i["layer_id"] in figure_ids for i in scored_items)
    if set_id in {"v2", "v3"}:
        status = ROOT_DIR / "runs" / set_id / "logs/status.txt"
        card["run_status"] = status.read_text().splitlines() if status.is_file() else []
        if context["revalidated_finishes"]:
            card["revalidated_finishes"] = context["revalidated_finishes"]
    for spec in context["specs"]:
        selected = frame[frame["reader_id"].eq(spec.id)]
        repeats = 1 if spec.route in {"brightness", "cnn_prototype"} else protocol.runs.repeats_vlm
        expected = {(item["item_id"], repeat) for item in scored_items for repeat in range(1, repeats + 1)}
        observed = set(zip(selected["item_id"], selected["repeat"]))
        missing = sorted(expected - observed)
        result = _summary(selected, protocol)
        result["position"] = position["readers"][spec.id]
        provenance = sorted({json.dumps({name: meta[name] for name in
            ("backbone", "weights_sha256", "torch_version", "device") if name in meta}, sort_keys=True)
            for meta in selected["meta"]}) if len(selected) else []
        result.update(model=spec.model, route=spec.route, settings=spec.settings,
                      colour=READER_COLOURS.get(spec.id, "#346a91"),
                      provenance=[json.loads(value) for value in provenance if value != "{}"],
                      tool_versions=sorted(selected["tool_version"].unique().tolist()) if len(selected) else [],
                      n_expected=len(expected), n_records=len(selected), missing=missing, complete=not missing,
                      coding=coded.get(spec.id, {**dict.fromkeys(CODE_FIELDS), "n_coded": 0, "n_eligible": 0,
                            "n_ai_coded": 0, "n_human_coded": 0, "n_unattributed_coded": 0, "coders": []}),
                      excluded=dict(total=int((~selected["eligible"]).sum()),
                                    invalid_outputs=int((~selected["valid"] & ~selected["tool_used"] & selected["error"].isna()).sum()),
                                    tool_calls=int(selected["tool_used"].sum()), errors=int(selected["error"].notna().sum())))
        result["lenient"] = None
        result["by_source"] = _source_breakdown(selected, protocol)
        if set_id == "v2":
            result["contrasts"] = analyse_contrasts(selected, protocol.scoring.bootstrap_reps, protocol.seed)
        available = selected[selected["key_lenient"].map(lambda value: isinstance(value, list)).astype(bool)]
        if len(available):
            available = available.copy()
            available["key"] = available["key_lenient"]
            for index, row in available.iterrows():
                if row["eligible"]:
                    for name, value in lenient_metrics(row["picks"], row["key"], background=row["kind"]=="background").items():
                        available.at[index, name] = value
        if card["lenient_available"]:
            result["lenient"] = _summary(available, protocol)
            result["lenient"]["by_source"] = _source_breakdown(available, protocol)
            if set_id == "v2":
                result["lenient"]["contrasts"] = analyse_contrasts(available, protocol.scoring.bootstrap_reps, protocol.seed)
        matrix = _matrix(selected, context)
        matrix.to_csv(output / f"matrix_{spec.id}.csv", index=False)
        is_figure = matrix["layer_id"].isin(figure_ids)
        _matrix_figure(matrix[~is_figure], spec.id, figures / f"matrix_{spec.id}.png", context["layers"])
        if is_figure.any():
            _matrix_figure(matrix[is_figure], spec.id, figures / f"matrix_{spec.id}_figure.png",
                           context["layers"], report_figures=True)
        result["examples"] = _examples(selected, context, spec.id, examples)
        card["readers"][spec.id] = result
        if set_id == "v2" and result["excluded"]["total"]:
            result["complete"] = False
        card["complete"] = card["complete"] and result["complete"]
    if set_id == "v3":
        from . import compare
        kwargs = dict(seed=protocol.seed, reps=protocol.scoring.bootstrap_reps)
        for reader, result in card["readers"].items():
            result["beyond_zero"] = compare.beyond_zero(frame, reader, **kwargs)
        card["prompt_comparison"] = compare.prompt_comparison(frame, card["readers"], context["examples"], **kwargs)
        card["cnn_comparison"] = compare.cnn_comparison(frame, card["readers"], **kwargs)
        previous, _ = load_scored_runs("v2")
        card["effort_retest"] = compare.effort_retest(frame, previous, **kwargs)
        card["agreement_with_v2"] = compare.agreement_with_v2(frame, previous)
    card = _jsonable(card)
    (output / "scorecard.json").write_text(json.dumps(card, sort_keys=True, indent=2, allow_nan=False) + "\n")
    exported = frame.drop(columns=[name for name in ("meta", "raw_output", "answer", "tool_events") if name in frame]).copy()
    for name in exported:
        if exported[name].map(lambda value: isinstance(value, (dict, list))).any():
            exported[name] = exported[name].map(lambda value: json.dumps(_jsonable(value), sort_keys=True) if isinstance(value, (dict, list)) else value)
    exported.to_csv(output / "runs_scored.csv", index=False)
    _overview(card, figures / "lift_by_reader.png")
    _text_reports(card, context, output)
    return card


def _fmt(value):
    return f"{value:.3f}" if value is not None else "—"


def _fmt_p(value):
    return "<0.001" if value is not None and value < 0.001 else _fmt(value)


def _coverage_text(card):
    coverage = card["lenient_coverage"]
    ranges = []
    for kind in ("feature", "background"):
        row = coverage[kind]
        if row["n_items"]:
            cells = " of the 16 cells" if not ranges else ""
            ranges.append(f"{row['min']} to {row['max']}{cells} on {kind} items (mean {row['mean']:.2f})")
    if not ranges:
        return ""
    text = f"Lenient keys cover {' and '.join(ranges)}."
    features = [f"F{f}" for f in coverage["full_grid_features"]]
    if len(features) == 1:
        text += f" {features[0]} covers all 16 cells, so its lenient lift is 0 whatever the selection."
    elif features:
        text += f" {', '.join(features[:-1])} and {features[-1]} cover all 16 cells, so their lenient lift is 0 whatever the selection."
    if card["set"] in {"v1", "v2"}:
        text += " Lenient results cannot separate readers and are reported for reference only; the strict key is primary."
    return text


def _position_intro(card):
    if card["set"] in {"v1", "v2"}:
        return POSITION_INTRO + " In this set each feature has one window and one strict key."
    return ("Introduced after v2 scoring on 2026-11-04 and fixed before v3 scoring. Strict keys only."
            if card["set"] == "v3" else POSITION_INTRO)


def _position_section(card):
    checks = card["position_checks"]
    counts = checks["cell_counts"]
    centre = checks["centre_reference"]
    lines = ["", "## Position checks (post hoc)", "", _position_intro(card), "",
             "Strict-key cell counts (row 1 is at the top of the image).", "",
             "| Row | A | B | C | D |", "|---|---:|---:|---:|---:|"]
    for row in range(1, 5):
        lines.append(f"| {row} | " + " | ".join(f"{counts[f'{col}{row}']:g}" for col in "ABCD") + " |")
    lines += ["", f"Central share of key cells is {_fmt(checks['centre_share'])} (0.25 if keys were spread evenly).",
              f"Selections drawn at random from the four central cells give L = {_fmt(centre['L'])} "
              f"(95% interval {_interval(centre)}, {centre['n_features']} features).", "",
              "| Reader | Runs | L | L from position alone | Lift beyond position | 95% interval | Features | p, positions kept | Central share of picks, feature / background |",
              "|---|---:|---:|---:|---:|---|---:|---:|---:|"]
    for reader, result in card["readers"].items():
        pos = result["position"]
        lines.append(f"| {reader} | {pos['n_runs']} | {_fmt(pos['L'])} | {_fmt(pos['position_only_L'])} | "
                     f"{_fmt(pos['beyond_L'])} | {_interval(pos, 'beyond_ci95')} | {pos['n_features']} | "
                     f"{_fmt_p(pos['p_value'])} | {_fmt(pos['centre_share_feature'])} / {_fmt(pos['centre_share_background'])} |")
    threshold = checks["bonferroni_threshold"]
    if card["set"] == "v3" and card.get("post_lock_readers"):
        return lines + ["", "Bonferroni threshold is 0.0042 (0.05 / 12 readers named in the analysis plan). gemini38_flash, added later, is shown against the same threshold for reference only."]
    label = f"{threshold:.4f} (0.05 / {len(card['readers'])} readers)" if threshold is not None else "—"
    return lines + ["", f"Bonferroni threshold is {label}."]


def _position_methods(card, protocol):
    return ["", "## Position checks (post hoc)", "", _position_intro(card), "",
            "- **Centre reference.** The expected lift of selections drawn at random from the four central cells C = {B2, C2, B3, C3}: |C ∩ K|/4 − |K|/16 for each item, averaged like L, with a bootstrap over features.",
            "- **L from position alone.** Each run's selections are scored against the strict keys of the other features in the set, each feature weighted equally, and averaged like L.",
            f"- **Lift beyond position.** L minus L from position alone within each feature, averaged over features, with a bootstrap over features ({protocol.scoring.bootstrap_reps:,} resamples, seed {protocol.seed}).",
            f"- **p, positions kept.** Each reader's selections are reassigned at random among its own feature runs that made selections, with keys fixed ({protocol.scoring.permutation_reps:,} permutations, seed {protocol.seed}). This keeps the reader's preference for particular cells. The p in the main table instead compares with uniformly random cells.",
            "- **Several readers.** With k readers, p below 0.05/k is treated as clear evidence (a Bonferroni correction)."]


def _overview(card, path):
    fig, ax = plt.subplots(figsize=(max(6, len(card["readers"]) * 1.5), 4))
    for index, (reader, result) in enumerate(card["readers"].items()):
        if result["L"] is not None:
            lower, upper = result["ci95"]
            ax.vlines(index, lower, upper, color=result["colour"], linewidth=2)
            ax.plot(index, result["L"], "o", color=result["colour"])
    ax.axhline(0, color="#555555", linestyle="--", linewidth=1)
    ax.set_xticks(range(len(card["readers"])), card["readers"], rotation=15, ha="right")
    ax.set_ylabel("Feature-averaged lift (95% cluster bootstrap CI)")
    ax.set_title(f"Reading Bench / {card['set']} / {'complete' if card['complete'] else 'partial'}")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _text_reports(card, context, output):
    closing_v3 = card["set"] == "v3" and bool(card.get("post_lock_readers"))
    ai_count = sum(result["coding"]["n_ai_coded"] for result in card["readers"].values())
    human_count = sum(result["coding"]["n_human_coded"] for result in card["readers"].values())
    if ai_count:
        coding_method = (f"AI visual coding: {ai_count} descriptions are attributed to AI; {human_count} to human coders. "
            "No independent human validation is claimed for the AI annotations. The implementation chat had access to answer keys and some prior model replies; hiding reader labels in review packets does not make this an independent blind assessment. "
            "These binary labels are visual interpretations, not archaeological ground truth. Inter-coder agreement has not been measured.")
    elif human_count:
        coding_method = f"{human_count} descriptions have human-attributed codes. Inter-coder agreement has not been measured."
    elif card["set"] in {"v2", "v3"}:
        coding_method = f"{card['set']} descriptions were not coded."
    else:
        coding_method = "No description codes are available yet; coding rates remain missing."
    if closing_v3 and ai_count:
        coding_method += " The AI coder and the Sol and Astra readers are from the same provider. The closing-session codes supplement the original analysis plan, which did not include description coding."
    lines = [f"# Reading Bench: {card['set']}", "", f"Status: {'complete' if card['complete'] else 'PARTIAL — missing runs'}.", "",
             "| Reader | Features with lift | L | 95% CI | p | Abstention | False alarm | Excluded |",
             "|---|---:|---:|---|---:|---:|---:|---:|"]
    for reader, result in card["readers"].items():
        lo, hi = result["ci95"]
        lines.append(f"| {reader} | {result['n_features_with_lift']}/{result['n_features']} | {_fmt(result['L'])} | [{_fmt(lo)}, {_fmt(hi)}] | {_fmt_p(result['p_value'])} | {_fmt(result['abstention_rate'])} | {_fmt(result['false_alarm_rate'])} | {result['excluded']['total']} |")
    if closing_v3:
        lines += ["", "gemini38_flash was added on 2026-11-06, after the analysis plan was fixed; it is outside the prompt comparison and the Bonferroni family."]
    lines += ["", "Strict keys are used. L=0 is the random-cell baseline. Fully abstaining features are absent from L; coverage differs between readers. Uncoded descriptions remain unscored.",
              "These results concern only the included features and layers; unkeyed selections are candidates, not discoveries."]
    if card["ignored"].get("superseded_error"):
        lines += [f"Retained history: {card['ignored']['superseded_error']} superseded service-error record(s), linked by retry_of in the original JSONL logs; active-run counts above use the explicit retry."]
    lines += ["The p column compares with uniformly random cells. Key cells cluster near the grid centre; see Position checks (post hoc)."]
    lines += _position_section(card)
    if card["set"] == "v3":
        lines += _v3_score_sections(card)
    lines += _reference_key_sections(card)
    lines += ["", "## Description coding", "", coding_method, "",
              "| Reader | Coded | AI-coded | Human-coded | Specific false | Generic | Modern confusion |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for reader, result in card["readers"].items():
        coding = result["coding"]
        if coding["n_eligible"]:
            lines.append(f"| {reader} | {coding['n_coded']}/{coding['n_eligible']} | {coding['n_ai_coded']} | {coding['n_human_coded']} | {_fmt(coding['specific_false'])} | {_fmt(coding['generic'])} | {_fmt(coding['modern_confusion'])} |")
    (output / "scorecard.md").write_text("\n".join(lines) + "\n")
    protocol = context["protocol"]
    methods = [f"# Methods: {card['set']}", "", f"Data through: {card['data_through']}.",
               f"Lock: `{card['lock']['lock_id']}`. Seed: {protocol.seed}.", "",
               "Item and key manifest:", "```json", json.dumps(card["manifest"], sort_keys=True, indent=2), "```", "",
               "Frozen file hashes:", "```json", json.dumps(card["lock"]["files"], sort_keys=True, indent=2), "```", "",
               "## Calculation", "",
               "Precision is selected-key overlap divided by selected cells; chance is the number of key cells divided by 16.",
               "Lift and top-1 minus chance are averaged over non-abstaining repeats, then items, then features.",
               "Fully abstaining features have no localisation score; their absence is reported in coverage counts.",
               f"The 95% interval resamples whole feature clusters ({protocol.scoring.bootstrap_reps:,} replicates).",
               f"The permutation test replaces each non-abstaining selection by an equally sized random cell subset ({protocol.scoring.permutation_reps:,} replicates); p=(1+exceedances)/(1+replicates).",
               "Stability is mean pairwise set Jaccard; two abstentions score one, one abstention scores zero.",
               "Abstention rates use valid feature runs; false alarm rates use valid background runs.",
               "Invalid outputs, tool violations and errors receive no localisation score. Exclusion categories can overlap.",
               "An explicit retry_of record replaces only its linked service-error attempt for the same run identity. The original error stays in the JSONL log and is counted under ignored.superseded_error. Other duplicates remain ignored; successful attempts and tool violations cannot be replaced through this path.",
               "Description coding is limited to valid first-repeat multimodal runs. Missing codes are excluded from denominators.",
               coding_method, "", "## Baselines and isolation", "",
               "The brightness baseline uses Y=0.299R+0.587G+0.114B on colour tiles, fits a least-squares plane to 20,000 valid pixels, and compares cell-median residuals using robust z scores. It selects up to three cells with |z| >= 2.0. Flat images or no threshold crossings cause abstention.",
               "The CNN is a frozen pretrained ConvNeXt, not a fine-tuned detector. Clean cells are resized to 224 pixels and their embeddings L2-normalised. Feature and background prototypes use the same layer, exclude the target feature and overlapping reference windows, and require at least three other features. Cells are ranked by feature cosine similarity minus background cosine similarity; up to three positive-score cells are selected. Insufficient independent references cause abstention (no_prototype), not an invalid output.",
               "Each multimodal call uses a new process and a neutral image.png in a fresh temporary directory, with no keys or feature identifiers supplied. Model identifiers, settings and CLI versions are recorded per run. Claude uses local JSON validation after its CLI rejected the original schema flag. Per-call prompt hashes are retained in runs_scored.csv; the template hash is in the lock above.",
               "Source rasters are rendered in EPSG:27700 using the locally installed OSTN15 transformation. Registration diagnostics are relative checks and do not establish absolute positional accuracy.",
               "", "## Readers and checks", ""]
    for reader, result in card["readers"].items():
        methods += [f"### {reader}", "```json", json.dumps({k: result[k] for k in
                    ("model", "route", "settings", "tool_versions", "provenance", "n_expected", "n_records", "n_features", "n_features_with_lift", "excluded", "missing")}, sort_keys=True, indent=2), "```", ""]
    methods += [f"Grid-check prompt SHA-256: `{sha256((ROOT_DIR / 'config/prompts/gridcheck_v1.txt').read_bytes())}`.", "",
                "Grid checks:", "```json", json.dumps(card["gridcheck"], sort_keys=True, indent=2), "```", "",
                "Ignored log records:", "```json", json.dumps(card["ignored"], sort_keys=True, indent=2), "```", "",
                "## Limits", "",
                "Only a small number of known features is available; intervals can be wide. Background windows are 60 m, smaller than many feature windows, and may overlap feature windows.",
                "An unkeyed selection is an archaeological candidate, not a discovery. A score near chance is a valid pilot result.",
                ("Strict keys may undercount visible known earthworks. The lenient results are shown alongside the primary strict results."
                 if card["lenient_available"] else "Strict keys may undercount visible known earthworks. Lenient keys are unavailable."),
                ("The multi-layer v2 results are the current results and the tuning baseline. The D10 figures will be decided after tuning."
                 if card["set"] == "v2" else
                 "v1 is an early comparison using only April RGB and one December colour index, not the final multi-layer D10 result."),
                "Qwen and Gemma are deferred to Phase L; no local-model comparison is claimed.",
                "Examples show up to three distinct hit items and three failure items per reader; fewer are shown when unavailable."]
    if closing_v3:
        methods += ["Gemini 3.8 Flash was added to v3 on 2026-11-06, after the analysis plan was fixed and the other readers had been scored. It used high reasoning effort, as in v1 and v2, and the v1 prompt only: the Antigravity adapter reads a single image, so the tuned prompt with two examples was not run. Its CLI finish submission is recorded as structured output only when the original schema, parameters, structured_output and successful JSON response agree and validate; image-path checks and all other resource-tool checks remain enforced. Gemini high and the Extra High setting of the other three multimodal models differ in reasoning effort, so differences cannot be attributed to model identity alone."]
    elif "gemini38_flash" in card["readers"]:
        methods += ["Gemini 3.8 Flash uses high reasoning effort. Its CLI finish submission is recorded as structured output only when the original schema, parameters, structured_output and successful JSON response agree and validate; image-path checks and all other resource-tool checks remain enforced. Earlier diagnostics are retained. Gemini high, Astra xhigh and the medium settings of Sol and Claude differ in reasoning effort, so differences cannot be attributed to model identity alone."]
    else:
        methods += ["Gemini is temporarily disabled for this set; its earlier diagnostics are retained."]
    if "gpt6_astra" in card["readers"]:
        if card["set"] != "v3":
            methods += ["GPT-6-Astra was added after the original v1 run at Jiajie's request. Its xhigh (Extra High) reasoning differs from the medium setting of GPT-6.1-Sol and Claude; differences cannot be attributed to model identity alone. Existing readers' scored outputs were reused under the same lock."]
    if card["set"] == "v2":
        methods += _v2_methods(card, context, output)
    elif coverage := _coverage_text(card):
        methods += ["", "## Lenient key coverage", "", coverage]
    methods += _position_methods(card, protocol)
    if card["set"] == "v3":
        methods = [line.replace("v1 is an early comparison using only April RGB and one December colour index, not the final multi-layer D10 result.",
                    "v3 compares the two fixed prompts on the v2 images, with all three multimodal models at Extra High.")
                   .replace("Each multimodal call uses a new process and a neutral image.png in a fresh temporary directory, with no keys or feature identifiers supplied.",
                    "Each multimodal call uses a new process and a neutral image.png in a fresh temporary directory. Tuned readers additionally receive example_1.png and example_2.png with other disjoint features' keys; the target's key is never supplied.")
                   .replace("Clean cells are resized to 224 pixels and their embeddings L2-normalised.",
                    "Clean cells use each backbone's own timm preprocessing and their embeddings are L2-normalised.")
                   .replace("The CNN is a frozen pretrained ConvNeXt, not a fine-tuned detector.",
                    "The prototype readers use frozen pretrained backbones, not fine-tuned detectors.")
                   .replace("and require at least three other features.",
                    "and require at least three other features for cnn_convnext, one for the other v3 CNN readers.")
                   for line in methods]
        methods += _v3_methods(card, context, output)
    if closing_v3:
        methods = [line.replace("Qwen and Gemma are deferred to Phase L; no local-model comparison is claimed.",
            "Local models (Qwen and Gemma) were not run; on 2026-11-06 Jiajie decided to close the experiment phase without them. No local-model comparison is claimed.") for line in methods]
    (output / "methods.md").write_text("\n".join(methods) + "\n")


def _interval(row, key="ci95"):
    lo, hi = row[key]
    return "—" if lo is None and hi is None else f"[{_fmt(lo)}, {_fmt(hi)}]"


def _reference_key_sections(card):
    lines = ["", "## Lenient reference key", ""]
    if not card["lenient_available"]:
        lines.append("Unavailable: no verified known-feature geometry was configured.")
    else:
        lines += [_coverage_text(card), "Known earthworks are included alongside the target. A background false alarm is a selection outside the lenient key.",
                  "", "| Reader | L | 95% CI | p | Abstention | False alarm |", "|---|---:|---|---:|---:|---:|"]
        for name, result in card["readers"].items():
            m = result["lenient"]
            lines.append(f"| {name} | {_fmt(m['L'])} | {_interval(m)} | {_fmt_p(m['p_value'])} | {_fmt(m['abstention_rate'])} | {_fmt(m['false_alarm_rate'])} |")
    if card["set"] != "v2":
        return lines
    if card["run_status"]:
        lines += ["", "## Run completion", "", *[f"- {s}" for s in card["run_status"]
                 if any(word in s for word in ("finished", "halted", "skipped", "gave up", "all done"))]]
    if card.get("revalidated_finishes"):
        lines += ["", "Gemini's initial stop came from a duplicated rendering of the same structured JSON reply.",
                  "The following original run was admitted after offline validation of its output and tool trace. "
                  "The JSONL retains the original flag.",
                  *[f"- `{run_id}`" for run_id in card["revalidated_finishes"]]]
    for key in ("Strict", "Lenient"):
        if key == "Lenient" and not card["lenient_available"]:
            continue
        results = {name: result if key=="Strict" else result["lenient"] for name,result in card["readers"].items()}
        lines += ["", f"## {key}: paired contrasts", "",
                  "| Reader | Contrast | Δ | 95% CI | Features | Interpretation | Abstention (group 1 / 2) |",
                  "|---|---|---:|---|---:|---|---|"]
        for name,result in results.items():
            for cid,r in result["contrasts"].items():
                contrasts = {f"C3 {f}":m for f,m in r.items()} if cid=="C3" else {cid:r}
                for label,m in contrasts.items():
                    a,b = (_fmt(m[group]["abstention_rate"]) for group in ("group1","group2"))
                    lines.append(f"| {name} | {label} | {_fmt(m['delta'])} | {_interval(m)} | {m['n_features']} | {m['status']} | {a} / {b} |")
        lines += ["", f"## {key}: source and visibility", "",
                  "| Reader | Source | Visibility | Features | L | 95% CI | p | Abstention | False alarm |",
                  "|---|---|---|---:|---:|---|---:|---:|---:|"]
        for name,result in results.items():
            for source,summary in result["by_source"].items():
                for label,m in {"all":summary,**{k:v for k,v in summary["visibility"].items() if isinstance(v,dict)}}.items():
                    n=m["n_features_with_lift"] if label=="all" else m["n_features"]
                    lines.append(f"| {name} | {source} | {label} | {n} | {_fmt(m['L'])} | {_interval(m)} | {_fmt_p(m['p_value'])} | {_fmt(m['abstention_rate'])} | {_fmt(m['false_alarm_rate'])} |")
    return lines


def _v2_methods(card, context, output):
    report = json.loads((ROOT_DIR / "data_sources/report_figures/manifest.json").read_text())
    rgb = json.loads((ROOT_DIR / "data/qa/report_figures/dec_rgb_vrt_check.json").read_text())
    dem = report["dem_review"]
    dup = report["duplicate"]
    known = report.get("known_features", {})
    analysis_hash = sha256((output / "analysis_plan.md").read_bytes())
    assert analysis_hash == (output / "analysis_plan.sha256").read_text().split()[0]
    assert (output / "analysis_plan.md").stat().st_mtime < min(
        pd.Timestamp(row).timestamp() for row in context["scored_started_at"])
    active = {item["layer_id"] for item in context["items"].values()}
    lines = ["", "## v2 inputs and registered analysis", "",
             f"Analysis plan SHA-256: `{analysis_hash}`.",
             f"ASE Report 2024128, Figures 3–7, PDF SHA-256: `{report['pdf_sha256']}`.",
             "Image XRefs and soft masks were decoded separately from the report's vector annotations. Racetrack strips were composited by mask. GeoTIFFs share the Figure 5(a) pixel size.",
             "Reference registration uses the report grid as a seed, gradient template matching against BNG survey products, a similarity fit and separate held-out blocks. No score inputs or reader selections were used to adjust registration.",
             "Grey figure panels use the prompt's default lighter-means-higher assumption. The direction cannot be verified from the panels themselves.",
             f"Figure 7(c) and (e) use identical raster and mask data. The selected identity is {dup['selected']}; same-product threshold {_fmt(dup['threshold'])}; D9 correlation {_fmt(dup['other_december_comparisons'].get('ndre_dec'))}. {dup['basis']}.",
             f"DEM: {dem['survey']}. {dem['month_basis']} IoU: December {dem['mask_iou']['dec']:.4f}, April {dem['mask_iou']['apr']:.4f}. Best lighting fit {dem['lighting_best_azimuth_deg']}°, r={dem['lighting_best_r']:.3f}; opposite r={dem['lighting_opposite_r']:.3f}. Lighting label: {dem['lighting'] or 'unconfirmed'}.",
             f"December RGB display: {Path(rgb['selected_path']).suffix[1:].upper()} RGBA Byte, {rgb['vrt_rounding'] if rgb['pass_vrt'] else 'round to nearest with NumPy rint'}. The VRT vs F8 QA crop maximum absolute difference was {rgb['max_abs_difference']} grey level(s).",
             "See data_sources/report_figures/manifest.json for full registration evidence and data/qa/v2/registration_review.md for common-window checks.",
             "", "| Layer | Preparation gate | Applied shift (east, north; m) | Evidence |", "|---|---|---|---|"]
    for name, layer in context["layers"].items():
        if name in active and layer.source == "survey_product":
            lines.append(f"| {name} | used | {tuple(layer.shift_m)} | Expansion QA / PLAN-V2 §1.1 |")
    for name,row in report["layers"].items():
        layer=context["layers"].get(name)
        if row["status"]=="pass":
            e=report["fits"][row["fit"]]["independent"]
            detail=f"{e['n']} independent blocks; inherited fit RMS {e['rms_px']:.3f} px; figure phase correlation or RGB/DEM reference"
            if name not in active:
                detail += "; no final test items"
            shift=tuple(layer.shift_m) if layer else row["shift_m"]
            lines.append(f"| {name} | pass | {shift} | {detail} |")
        else:
            lines.append(f"| {name} | drop | — | {'; '.join(row['drop_reasons'])} |")
    lines += ["", "## Reference geometry and run policy", "",
              (f"The Figure 8 lenient key uses top and base of slope lines buffered by {context['protocol'].keys.lenient_line_buffer_m:g} m and previous excavation feature polygons without buffering. It excludes trenches, geophysics, Curwen projections and RCHME hachures. Known features enter the lenient key at the same minimum cell area fraction as the strict key. A background false alarm requires a selection outside the lenient key."
               if card["lenient_available"] else f"The lenient key is unavailable: {known.get('reason','no verified geometry')}."),
              "Figure index layers often have fewer than three other features. CNN abstentions from insufficient prototypes are structural; they do not show that the target was invisible.",
              "After service errors the run script waits 5, 30 and then 60 minutes for successive restarts without progress, stopping that reader after 20 restarts without progress. It retries unresolved error records individually for up to three rounds, with 30 minutes between rounds. Tool use and invalid-output stops halt the affected reader.",
              "v2 descriptions were not coded. Report-derived images are limited to this local test and authorised reading services; external report or public demonstration use requires separate ASE agreement.", "",
              "Run log:", "```text", *card["run_status"], "```"]
    lines += ["", "## Post-registration clarifications", "",
              "These clarifications were made on 2026-11-04, after all scored runs. They change no registered contrast, reader record, key or image.", "",
              '- **Interval rule.** "Excludes 0" is applied with the tolerance of 1e-12 that the permutation test already uses. The strict C2 label for Opus changes from higher to no clear difference, because its lower bound of 2.8 × 10⁻¹⁷ is a rounding artefact.',
              "- **Contrasts with one feature.** A bootstrap over one feature returns the same value in every resample, so its interval has zero width. C3 F5 and C3 F8 therefore report the direction of Δ without an interval."]
    if coverage := _coverage_text(card):
        lines.append(f"- **Lenient key coverage.** {coverage} The strict key remains primary, as registered.")
    if card.get("revalidated_finishes"):
        records = []
        for set_id in ("v1", "v2"):
            path = ROOT_DIR / "runs" / set_id / "gemini38_flash.jsonl"
            if path.is_file():
                records.extend(map(json.loads, path.read_text().splitlines()))
        fenced = sum("```" in (row["raw_output"] or "") for row in records)
        run_ids = ", ".join(f"`{run_id}`" for run_id in card["revalidated_finishes"])
        lines.append("- **Gemini continuation.** After the first stop, the Antigravity adapter was changed on 2026-11-03 at 23:56 UTC. "
                     "It accepts a successful reply that renders one structured answer as both fenced and plain JSON only when the schema, tool arguments, structured output and every rendered JSON object agree. "
                     f"Run {run_ids} was admitted after offline revalidation; its original JSONL record is unchanged. "
                     f"A code fence appeared in {fenced} of {len(records)} Gemini records across v1 and v2.")
    lines.append("- **Position checks.** Added after scoring because key cells cluster near the centre of the grid; see Position checks (post hoc). They use the strict key only and sit alongside the registered L, intervals and p values.")
    return lines


def _v3_score_sections(card):
    comparison = card["prompt_comparison"]
    lines = ["", "## Prompt comparison", "", comparison["metric"] + ".", "",
             "| Model | Base | Tuned | Complete | Δ | 95% interval | Sign-flip p | Features | Status |",
             "|---|---|---|---|---:|---|---:|---:|---|"]
    for model, row in comparison["models"].items():
        lines.append(f"| {model} | {row['base']} | {row['tuned']} | {row['complete']} | {_fmt(row['delta'])} | "
                     f"{_interval(row)} | {_fmt_p(row['sign_flip_p'])} | {row['n_features']} | {row['status']} |")
    row = comparison["pooled"]
    lines += [f"| Pooled ({', '.join(row['models']) or 'none'}) | — | — | — | {_fmt(row['delta'])} | "
              f"{_interval(row)} | {_fmt_p(row['sign_flip_p'])} | {row['n_features']} | {row['status']} |",
              "", f"Decision: {comparison['decision']}.", "",
              "| Model | Strict L (base / tuned; Δ [95% interval]) | Feature abstention (base / tuned) | Background false alarm (base / tuned) | Centre picks, feature (base / tuned) | Centre picks, background (base / tuned) | Copy rate (tuned) |",
              "|---|---|---|---|---|---|---|"]
    for model, row in comparison["models"].items():
        s = row["secondary"]
        def pair(name):
            return f"{_fmt(s[name]['base'])} / {_fmt(s[name]['tuned'])}"
        def rate(value):
            return f"{_fmt(value['rate'])} ({value['k']}/{value['n']})"
        lines.append(f"| {model} | {pair('L')}; {_fmt(s['L']['delta'])} {_interval(s['L'])} | "
                     f"{pair('abstention_feature')} | {rate(s['false_alarm_background']['base'])} / "
                     f"{rate(s['false_alarm_background']['tuned'])} | {pair('centre_share_feature')} | "
                     f"{pair('centre_share_background')} | {rate(s['copy_rate'])} |")
    cnn = card["cnn_comparison"]
    lines += ["", "## CNN backbones", "", f"Reference: {cnn['reference']}.", "",
              "| Backbone or rule | Δ | 95% interval | Features | Status |", "|---|---:|---|---:|---|"]
    for reader, row in {**cnn["backbones"], "Rule: three to one other feature": cnn["rule"]}.items():
        lines.append(f"| {reader} | {_fmt(row['delta'])} | {_interval(row)} | {row['n_features']} | {row['status']} |")
    if not cnn["backbones"]:
        lines.append("No DINOv3 reader ran; see findings for the recorded reason.")
    lines += ["", f"Decision: {cnn['decision']}.", "", "## Effort and retest (descriptive)", "",
              "| Comparison | From | To | Δ | 95% interval | Features | Status |", "|---|---|---|---:|---|---:|---|"]
    for name, row in card["effort_retest"].items():
        lines.append(f"| {name} | {row['base']} | {row['tuned']} | {_fmt(row['delta'])} | "
                     f"{_interval(row)} | {row['n_features']} | {row['status']} |")
    lines += ["", "## Run completion", "", *[f"- {status}" for status in card["run_status"]
              if any(word in status for word in ("finished", "halted", "not in set", "gave up", "all done"))]]
    return lines


def _v3_methods(card, context, output):
    analysis = output / "analysis_plan.md"
    digest = sha256(analysis.read_bytes())
    assert digest == (output / "analysis_plan.sha256").read_text().split()[0]
    assert digest == card["lock"]["files"]["results/v3/analysis_plan.md"]
    assert analysis.stat().st_mtime < min(pd.Timestamp(value).timestamp() for value in context["scored_started_at"])
    text = analysis.read_text()
    example_rule = text.split("## Tuned prompt\n\n", 1)[1].split("\n\n## Units", 1)[0].split("\n\n", 1)[1]
    units = text.split("## Units\n\n", 1)[1].split("\n\n## Primary comparison", 1)[0]
    manifest = load_examples("v3")
    lines = ["", "## Tuned prompt and examples", "",
             f"Analysis plan SHA-256: `{digest}`. Written before the first scored v3 run.",
             f"Prompt: `config/prompts/locate_describe_v3.txt`; SHA-256: `{card['lock']['files']['config/prompts/locate_describe_v3.txt']}`.",
             "", example_rule, "", "Example counts:", "```json",
             json.dumps(manifest["counts"], sort_keys=True, indent=2), "```", "",
             "Outlines: magenta (RGB 255, 0, 255), 6 px wide, inset 3 px, on the existing 1080 × 1080 images.",
             "", "## Primary measure", "", units, "", "## Run order", "",
             "The two prompts were interleaved by repeat, in base–tuned, tuned–base, base–tuned order. "
             "Codex readers ran sequentially, Sol then Astra; Opus ran in parallel. "
             "Local readers ran first. The fixed run script allows resumptions and retries after service errors.",
             "", "## Agreement with v2", ""]
    for reader, row in card["agreement_with_v2"].items():
        lines.append(f"- {reader}: {row['n_different']} differing full answers out of {row['n_compared']} paired items.")
    return lines
