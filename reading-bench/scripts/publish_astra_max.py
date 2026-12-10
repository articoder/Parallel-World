"""Prepare Reading Bench views from the existing Astra Max original-image replies."""

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import shutil

import pandas as pd

from readbench import server
from readbench.answer import parse_answer
from readbench.config import ROOT_DIR
from readbench.runner import item_prompt, sha256, snapshot_hash
from readbench.scoring import compare, report
from readbench.scoring.coding import coding_rates
from readbench.scoring.metrics import lenient_metrics, run_metrics
from readbench.scoring.position import position_checks

RUN = ROOT_DIR / "diagnostics/2026-11-21-astra62-max"
REGISTERED = ROOT_DIR / "results/v3"
READER_ID = "gpt62_astra_max"
LABEL = "GPT-6.2-Astra · Max"
COLOUR = "#7e22ce"
NOTE = "Exploratory result on the original images, using saved replies from 21 November 2026."


def jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def original_image_replies(context):
    if json.loads((RUN / "status.json").read_text())["status"] != "complete":
        raise ValueError("The Astra Max diagnostic is incomplete")
    frozen = json.loads((RUN / "frozen.json").read_text())
    for name in ("jobs.json", "model_settings.json"):
        if sha256((RUN / name).read_bytes()) != frozen["files"][name]:
            raise ValueError(f"The diagnostic input has changed: {name}")
    spec = json.loads((RUN / "model_settings.json").read_text())["astra62_max"]
    settings = {name: spec[name] for name in ("route", "model", "settings")}
    jobs = json.loads((RUN / "jobs.json").read_text())["repeats"]
    jobs = {job["job_id"]: job for job in jobs if "baseline" in job["conditions"]}
    record_dir = RUN / "runs/astra62_max"
    records = [row for row in jsonl(record_dir / "records.jsonl") if row["job_id"] in jobs]
    finished = {row["attempt_id"]: row for row in jsonl(record_dir / "attempts.jsonl") if row["event"] == "finished"}
    items, layers, keys = (context[name] for name in ("items", "layers", "keys"))
    expected = {(item_id, repeat) for item_id, item in items.items() if item["kind"] != "dev"
                for repeat in range(1, context["protocol"].runs.repeats_vlm + 1)}
    if len(records) != len(jobs) or len(records) != len(expected) or {
            (row["item_id"], row["repeat"]) for row in records} != expected:
        raise ValueError("The saved replies do not cover the v3 original images and repeats exactly")

    schema_bytes = (ROOT_DIR / "config/prompts/locate_describe_v1.schema.json").read_bytes()
    schema = json.loads(schema_bytes)
    rows = []
    for record in records:
        job = jobs[record["job_id"]]
        item, key = items[record["item_id"]], keys[record["item_id"]]
        layer = layers[item["layer_id"]]
        (attempt_id,) = record["attempt_ids"]
        attempt = finished[attempt_id]
        prompt = item_prompt(item, layer)
        if (job["item_id"] != item["item_id"] or job["repeat"] != record["repeat"]
                or job["attachments"] or job["input_sha256"] != [item["image_sha256"]]
                or job["prompt"] != prompt or job["schema"] != schema
                or attempt["job_id"] != job["job_id"] or attempt["attempt_kind"] != "initial"
                or attempt["prompt"] != prompt or attempt["schema"] != schema
                or attempt["input_sha256"] != job["input_sha256"]
                or attempt["images_in_order"] != [job["target"]]
                or attempt["model"] != spec["model"] or attempt["settings"] != spec["settings"]):
            raise ValueError(f"The saved request and v3 original-image inputs differ for {record['run_id']}")
        parsed = parse_answer(attempt["raw_output"], schema)
        if (not record["valid"] or record["error"] or record["tool_used"] or attempt["error"]
                or attempt["tool_used"] or not parsed.valid or parsed.answer.model_dump() != record["answer"]):
            raise ValueError(f"The saved reply could not be verified for {record['run_id']}")
        answer = record["answer"]
        picks = [pick["cell"] for pick in answer["cells"]]
        rows.append(dict(
            **settings, reader_id=READER_ID, set="v3", run_id=record["run_id"], item_id=item["item_id"],
            repeat=record["repeat"], scored=True, valid=True, eligible=True, tool_used=False, error=None,
            repaired=False, violations=record["violations"], latency_s=record["latency_s"],
            started_at=attempt["started_at"], tool_version=attempt["cli_version"],
            image_sha256=item["image_sha256"], prompt_sha256=sha256(prompt.encode()),
            schema_sha256=sha256(schema_bytes), settings_sha256=snapshot_hash(settings),
            prompt_template="locate_describe_v1", example_item_ids=[], example_sha256=[], lock_id=None,
            **{name: item[name] for name in ("window_id", "layer_id", "kind")},
            **{name: key[name] for name in ("feature", "expectation", "shape_ok", "confounds")},
            key=key["key_strict"], key_lenient=key["key_lenient"], picks=picks,
            shapes=[pick["shape"] for pick in answer["cells"]], answer=answer, description=answer["description"],
            source=layer.source, layer_kind=layer.kind, index=layer.index, month=layer.month,
            **run_metrics(picks, key["key_strict"])))
    if len({row["run_id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate run ids in the Astra Max replies")
    return rows, settings


def scores_for_reader(frame, settings, protocol):
    score = report._summary(frame, protocol)
    score.update(**settings, colour=COLOUR, result_note=NOTE, complete=True,
                 missing=[], n_expected=len(frame), n_records=len(frame),
                 excluded=dict(total=0, invalid_outputs=0, tool_calls=0, errors=0),
                 provenance=[{"diagnostic": str(RUN.relative_to(ROOT_DIR)), "condition": "baseline"}],
                 tool_versions=sorted(frame["tool_version"].unique()), coding=coding_rates(frame)[READER_ID])
    score["position"] = position_checks(frame, seed=protocol.seed, family=[],
                                       bootstrap_reps=protocol.scoring.bootstrap_reps,
                                       permutation_reps=protocol.scoring.permutation_reps)["readers"][READER_ID]
    score["beyond_zero"] = compare.beyond_zero(frame, READER_ID, seed=protocol.seed,
                                               reps=protocol.scoring.bootstrap_reps)
    score["by_source"] = report._source_breakdown(frame, protocol)
    lenient = frame[frame["key_lenient"].map(lambda value: isinstance(value, list))].copy()
    lenient["key"] = lenient["key_lenient"]
    for index, row in lenient.iterrows():
        for name, value in lenient_metrics(row["picks"], row["key"], background=row["kind"] == "background").items():
            lenient.at[index, name] = value
    score["lenient"] = report._summary(lenient, protocol) if not lenient.empty else None
    return report._jsonable(score)


def add_csv_rows(records, destination):
    source = REGISTERED / "runs_scored.csv"
    with source.open(newline="") as stream:
        columns = next(csv.reader(stream))
    shutil.copyfile(source, destination)
    with destination.open("a", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        for raw in records:
            row = report._jsonable({name: raw.get(name) for name in columns})
            writer.writerow({name: json.dumps(value, sort_keys=True) if isinstance(value, (list, dict)) else value
                             for name, value in row.items()})


def publish(destination):
    _, context = report.load_scored_runs("v3")
    records, settings = original_image_replies(context)
    frame = pd.DataFrame(records)
    score = scores_for_reader(frame, settings, context["protocol"])
    reader = dict(id=READER_ID, model=settings["model"], route=settings["route"], label=LABEL, colour=COLOUR)
    runs = defaultdict(list)
    for row in records:
        runs[row["item_id"]].append(server._run_summary(row, LABEL, COLOUR))

    destination.mkdir(parents=True, exist_ok=False)
    figures = destination / "figures"
    figures.mkdir()
    matrix = report._matrix(frame, context)
    matrix.to_csv(destination / f"matrix_{READER_ID}.csv", index=False)
    report_figures = matrix["layer_id"].map(lambda layer_id: context["layers"][layer_id].source == "report_figure")
    report._matrix_figure(matrix[~report_figures], READER_ID, figures / f"matrix_{READER_ID}.png", context["layers"])
    report._matrix_figure(matrix[report_figures], READER_ID, figures / f"matrix_{READER_ID}_figure.png",
                          context["layers"], report_figures=True)
    card = json.loads((REGISTERED / "scorecard.json").read_text())
    card["readers"][READER_ID] = score
    card["data_through"] = max(row["started_at"] for row in records)
    report._overview(card, figures / "lift_by_reader.png")
    add_csv_rows(records, destination / "runs_scored.csv")
    for name in ("analysis_plan.md", "analysis_plan.sha256"):
        shutil.copy2(REGISTERED / name, destination / name)
    report._text_reports(card, context, destination)
    for name in ("analysis_plan.md", "analysis_plan.sha256"):
        (destination / name).unlink()
    note = (f"{LABEL} was added to the displayed results from the exploratory run on 21 November 2026. "
            f"The table includes its {len(records)} replies to the original images and the standard prompt. "
            "The registered comparisons and the group of readers used for the position test retain their original scope. "
            f"The diagnostic source is `{RUN.relative_to(ROOT_DIR)}`.")
    for name in ("scorecard.md", "methods.md"):
        path = destination / name
        title, _, body = path.read_text().partition("\n")
        path.write_text(f"{title}\n\n{note}\n{body}")
    (destination / "reader.json").write_text(json.dumps(dict(reader=reader, score=score, runs=runs),
                                                       allow_nan=False, ensure_ascii=False) + "\n")
    print(f"Prepared {len(records)} existing replies for {LABEL} in {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New folder for the generated result files")
    publish(parser.parse_args().destination)
