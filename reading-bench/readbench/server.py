"""Local comparison and blind description-coding UI; no model calls."""

import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
import threading
from typing import Literal
from urllib.parse import quote

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import numpy as np
from pydantic import BaseModel, ConfigDict, Field
from PIL import Image
from shapely.geometry import box

from .config import ROOT_DIR, load_protocol, load_site, set_readers
from . import documents
from .geo.features import load_feature_geoms
from .runner import sha256
from .scoring import report
from .scoring.coding import CODE_FIELDS, CSV_FIELDS, VLM_ROUTES, coding_rates
from .scoring.metrics import run_metrics

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
CODING_LOCK = threading.Lock()
LABELS = {"gpt61_sol": "GPT-6.1-Sol", "opus55": "Claude Opus 5.5", "cnn_convnext": "Vision model ConvNeXt · 3+ examples",
          "gpt6_astra": "GPT-6-Astra · Extra High",
          "brightness": "Brightness rule", "gemini38_flash": "Gemini 3.8 Flash · High"}
LABELS.update(gpt61_sol_xhigh="GPT-6.1-Sol · Extra High",
              gpt61_sol_xhigh_tuned="GPT-6.1-Sol · Extra High · longer instructions",
              opus55_xhigh="Claude Opus 5.5 · Extra High",
              opus55_xhigh_tuned="Claude Opus 5.5 · Extra High · longer instructions",
              gpt6_astra_tuned="GPT-6-Astra · Extra High · longer instructions",
              cnn_convnext_min1="Vision model ConvNeXt · 1+ example",
              cnn_dinov3_convnext="Vision model DINOv3 ConvNeXt-B",
              cnn_dinov3_vitl="Vision model DINOv3 ViT-L · web",
              cnn_dinov3_sat="Vision model DINOv3 ViT-L · satellite")


class CodeSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")
    token: str
    coder: str = Field(min_length=1, max_length=80)
    specific_false: Literal[0, 1]
    generic: Literal[0, 1]
    modern_confusion: Literal[0, 1]
    note: str = Field(default="", max_length=2000)


def _sets():
    return sorted(path.name for path in (ROOT_DIR / "data/items").glob("*")
                  if path.is_dir() and (path / "items.jsonl").is_file() and (path / "manifest.json").is_file())


def _items(set_id):
    if set_id not in _sets():
        raise HTTPException(404, "Unknown set")
    path = ROOT_DIR / "data/items" / set_id / "items.jsonl"
    return {row["item_id"]: row for row in map(json.loads, path.read_text().splitlines())}


def _item(set_id, item_id):
    item = _items(set_id).get(item_id)
    if item is None:
        raise HTTPException(404, "Unknown item")
    return item


def _specs(set_id):
    return set_readers(set_id, config_dir=ROOT_DIR / "config")


def _published_folder(set_id):
    return ROOT_DIR / "exports/reader-results" / set_id


def _published_reader(set_id):
    path = _published_folder(set_id) / "reader.json"
    return json.loads(path.read_text()) if path.is_file() else None


def _readers(set_id):
    readers = [dict(id=spec.id, model=spec.model, route=spec.route, label=LABELS.get(spec.id, spec.id),
                    colour=report.READER_COLOURS.get(spec.id, "#346a91")) for spec in _specs(set_id)]
    if published := _published_reader(set_id):
        readers.append(published["reader"])
    return readers


def _public(item):
    result = {name: item[name] for name in ("item_id", "set", "kind", "window_id", "layer_id", "bounds_bng", "size_m", "px", "m_per_px")}
    result["image_url"] = f"/api/images/{quote(item['item_id'])}?set={quote(item['set'])}"
    layer = next(layer for layer in load_site(path=ROOT_DIR / "config/site.yaml").layers if layer.id == item["layer_id"])
    result["layer"] = {name: getattr(layer, name) for name in ("id", "kind", "index", "month", "survey", "source")}
    label = f"{layer.survey} · {layer.index}"
    result["layer"]["label"] = f"{label} · Report figure" if layer.source == "report_figure" else label
    return result


def _key(set_id, item):
    keys = {r["item_id"]: r for r in map(json.loads, (ROOT_DIR / "data/keys" / set_id / "keys.jsonl").read_text().splitlines())}
    key = keys[item["item_id"]]
    rings = []
    if key["feature"] is not None:
        site = load_site(path=ROOT_DIR / "config/site.yaml")
        geometry = load_feature_geoms(site.features_path)[key["feature"]].intersection(box(*item["bounds_bng"]))
        polygons = list(geometry.geoms) if geometry.geom_type == "MultiPolygon" else [geometry]
        xmin, ymin, xmax, ymax = item["bounds_bng"]
        with Image.open(ROOT_DIR / item["image"]) as image:
            margin = (image.width - item["px"]) / 2
        for polygon in polygons:
            if polygon.is_empty or polygon.geom_type != "Polygon":
                continue
            for ring in [polygon.exterior, *polygon.interiors]:
                rings.append([[margin + (x - xmin) / (xmax - xmin) * item["px"],
                               margin + (ymax - y) / (ymax - ymin) * item["px"]] for x, y in ring.coords])
    return {**key, "polygons": rings}


def _frame(set_id):
    _items(set_id)
    try:
        return report.load_scored_runs(set_id)[0]
    except (ValueError, OSError) as exc:
        raise HTTPException(409, str(exc)) from exc


def _run_summary(row, label, colour):
    answer = row.get("answer") or {}
    summary = {name: row.get(name) for name in ("run_id", "reader_id", "route", "model", "repeat", "scored", "valid",
               "tool_used", "error", "repaired", "latency_s", "precision", "chance", "abstain", "description")}
    summary.update(cells=answer.get("cells", []), confidence=answer.get("confidence"), label=label, colour=colour)
    return report._jsonable(summary)


def _summaries(set_id, item, frame=None):
    if item["kind"] == "dev":
        keys = {r["item_id"]: r for r in map(json.loads, (ROOT_DIR / "data/keys" / set_id / "keys.jsonl").read_text().splitlines())}
        rows = []
        for spec in _specs(set_id):
            path = ROOT_DIR / "runs" / set_id / f"{spec.id}.jsonl"
            if not path.exists():
                continue
            for raw in map(json.loads, path.read_text().splitlines()):
                if (raw["item_id"] != item["item_id"] or raw["scored"] or raw["settings_sha256"] != report._spec_hash(spec)
                        or raw["image_sha256"] != item["image_sha256"]):
                    continue
                answer = raw.get("answer") or {}
                picks = [p["cell"] for p in answer.get("cells", [])]
                metrics = run_metrics(picks, keys[item["item_id"]]["key_strict"])
                rows.append({**raw, **metrics, "description": answer.get("description", "")})
    else:
        if frame is None:
            frame = _frame(set_id)
        rows = frame[frame["item_id"].eq(item["item_id"])].to_dict("records")
    summaries = []
    for row in rows:
        reader_id = row["reader_id"]
        summaries.append(_run_summary(row, LABELS.get(reader_id, reader_id),
                                      report.READER_COLOURS.get(reader_id, "#346a91")))
    if published := _published_reader(set_id):
        summaries.extend(published["runs"].get(item["item_id"], []))
    return sorted(summaries, key=lambda r: (r["reader_id"], r["repeat"]))


def _codes():
    path = ROOT_DIR / "data/coding/description_codes.csv"
    if not path.exists():
        return []
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def _queue(set_id):
    frame = _frame(set_id)
    frame = frame[frame["eligible"] & frame["repeat"].eq(1) & frame["route"].isin(VLM_ROUTES)]
    rows = frame.sort_values("run_id").to_dict("records")
    seed = load_protocol(path=ROOT_DIR / "config/protocol.yaml").seed
    rows = [rows[int(i)] for i in np.random.default_rng(seed).permutation(len(rows))]
    for row in rows:
        row["token"] = sha256(f"{set_id}:{row['run_id']}".encode())
    return rows


def _windows(set_id):
    groups = {}
    for item in _items(set_id).values():
        window = groups.setdefault(item["window_id"], dict(window_id=item["window_id"], kind=item["kind"],
            size_m=item["size_m"], bounds_bng=item["bounds_bng"], items=[]))
        window["items"].append(_public(item))
    return sorted(groups.values(), key=lambda row: row["window_id"])


def _scorecard(set_id, frame=None):
    path = ROOT_DIR / "results" / set_id / "scorecard.json"
    if not path.is_file():
        raise HTTPException(404, "Scores have not been generated yet")
    card = json.loads(path.read_text())
    rates = coding_rates(_frame(set_id) if frame is None else frame)
    for reader, value in rates.items():
        if reader in card["readers"]:
            card["readers"][reader]["coding"] = value
    if published := _published_reader(set_id):
        card["readers"][published["reader"]["id"]] = published["score"]
    return card


def _result_path(set_id, name):
    for folder in (_published_folder(set_id), ROOT_DIR / "results" / set_id):
        folder = folder.resolve()
        path = (folder / name).resolve()
        if path.is_relative_to(folder) and path.suffix in {".png", ".csv", ".json", ".md"} and path.is_file():
            return path
    raise FileNotFoundError(name)


def create_app():
    app = FastAPI(title="Reading Bench", docs_url=None, redoc_url=None)
    app.mount("/web", StaticFiles(directory=WEB_DIR), name="web")

    @app.get("/")
    def index():
        return FileResponse(WEB_DIR / "index.html")

    @app.get("/api/sets")
    def sets():
        return [dict(id=name, counts=json.loads((ROOT_DIR / "data/items" / name / "manifest.json").read_text())["counts"],
                     readers=_readers(name)) for name in _sets()]

    @app.get("/api/windows")
    def windows(set_id: str = Query("v1", alias="set")):
        return _windows(set_id)

    @app.get("/api/images/{item_id}")
    def image(item_id: str, set_id: str = Query("v1", alias="set")):
        return FileResponse(ROOT_DIR / _item(set_id, item_id)["image"], media_type="image/png")

    @app.get("/api/items/{item_id}")
    def item(item_id: str, set_id: str = Query("v1", alias="set")):
        return _public(_item(set_id, item_id))

    @app.get("/api/items/{item_id}/key")
    def key(item_id: str, set_id: str = Query("v1", alias="set")):
        return _key(set_id, _item(set_id, item_id))

    @app.get("/api/runs")
    def runs(item_id: str, set_id: str = Query("v1", alias="set")):
        return _summaries(set_id, _item(set_id, item_id))

    @app.get("/api/scorecard")
    def scorecard(set_id: str = Query("v1", alias="set")):
        _items(set_id)
        return _scorecard(set_id)

    @app.get("/api/results/{set_id}/{name:path}")
    def result_file(set_id: str, name: str):
        _items(set_id)
        try:
            path = _result_path(set_id, name)
        except FileNotFoundError as exc:
            raise HTTPException(404, "Unknown result file") from exc
        return FileResponse(path)

    @app.get("/api/documents/{doc_id}")
    def document(doc_id: str):
        try:
            return documents.render_document(
                ROOT_DIR,
                doc_id,
                figure_base="/api/report/figures",
                result_base="/api/results",
            )
        except FileNotFoundError as exc:
            raise HTTPException(404, "Document not found") from exc

    @app.get("/api/report/figures/{name:path}")
    def report_figure(name: str):
        try:
            path = documents.figure_path(ROOT_DIR, name)
        except FileNotFoundError as exc:
            raise HTTPException(404, "Unknown report figure") from exc
        return FileResponse(path)

    @app.get("/api/coding/next")
    def next_code(set_id: str = Query("v1", alias="set")):
        queue = _queue(set_id)
        eligible = {row["run_id"] for row in queue}
        coded_rows = [row for row in _codes() if row["run_id"] in eligible and all(row.get(field) in {"0", "1"} for field in CODE_FIELDS)]
        coded = {row["run_id"] for row in coded_rows}
        ai = sum(row.get("coder", "").startswith("AI:") for row in coded_rows)
        unattributed = sum(not row.get("coder", "").strip() for row in coded_rows)
        source = dict(ai=ai, human=len(coded_rows) - ai - unattributed, unattributed=unattributed)
        done = sum(row["run_id"] in coded for row in queue)
        remaining = [row for row in queue if row["run_id"] not in coded]
        if not remaining:
            return dict(done=True, total=len(queue), coded=done, coding_source=source)
        row = remaining[0]
        item = _public(_item(set_id, row["item_id"]))
        return dict(done=False, total=len(queue), coded=done, coding_source=source, token=row["token"], item=item,
                    description=row["description"], cells=row["answer"]["cells"], confidence=row["answer"]["confidence"])

    @app.post("/api/coding")
    def save_code(body: CodeSubmission, set_id: str = Query("v1", alias="set")):
        row = next((row for row in _queue(set_id) if row["token"] == body.token), None)
        if row is None:
            raise HTTPException(404, "Unknown coding item")
        with CODING_LOCK:
            previous = {r["run_id"]: r for r in _codes()}
            previous[row["run_id"]] = dict(run_id=row["run_id"], coder=body.coder,
                coded_at=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                **{name: getattr(body, name) for name in CODE_FIELDS}, note=body.note)
            folder = ROOT_DIR / "data/coding"
            folder.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile("w", dir=folder, suffix=".csv", newline="", delete=False) as stream:
                writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
                writer.writeheader()
                writer.writerows({name: r.get(name, "") for name in CSV_FIELDS} for r in previous.values())
                temporary = stream.name
            os.replace(temporary, folder / "description_codes.csv")
        return {"saved": True}

    return app
