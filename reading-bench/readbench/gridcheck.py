"""Seeded synthetic grid checks using the same drawing and isolated readers."""

import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import uuid
from zoneinfo import ZoneInfo

from jsonschema import Draft202012Validator
import numpy as np
from PIL import Image, ImageDraw

from .answer import REPAIR_MESSAGE, first_json_object
from .config import CONFIG_DIR, ROOT_DIR, load_protocol, select_readers
from .geo.grid import CELLS, draw_item
from .readers import make_reader
from .runner import RunStopped, append_record, invoke, sha256, snapshot_hash

VLM_ROUTES = {"claude_cli", "codex_cli", "agy_cli", "ollama"}


def generate_images(folder: Path, protocol):
    folder = Path(folder)
    (folder / "images").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng([protocol.seed, 999])
    rows = []
    px, margin = protocol.render.image_px, protocol.render.margin_px
    colours = [(255, 0, 0), (0, 0, 255), (255, 255, 0)]
    for index in range(protocol.gridcheck.n_images):
        noise = np.clip(rng.normal(128, 3, (px, px)), 0, 255).astype(np.uint8)
        tile = Image.fromarray(noise).convert("RGB")
        cell_index = int(rng.integers(0, 16))
        row, col = divmod(cell_index, 4)
        x, y = round((col + 0.5) * px / 4), round((row + 0.5) * px / 4)
        colour = colours[int(rng.integers(0, len(colours)))]
        radius = protocol.gridcheck.circle_radius_px
        ImageDraw.Draw(tile).ellipse((x - radius, y - radius, x + radius, y + radius), fill=colour)
        buffer = io.BytesIO()
        draw_item(tile, protocol).save(buffer, format="PNG")
        data = buffer.getvalue()
        path = folder / "images" / f"grid_{index + 1:03d}.png"
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)
        rows.append({"image_id": path.stem, "image": str(path), "image_sha256": sha256(data),
                     "cell": CELLS[cell_index], "centre_px": [x + margin, y + margin], "colour": list(colour)})
    (folder / "keys.json").write_text(json.dumps(rows, sort_keys=True, indent=2) + "\n")
    return rows


def _identity(record):
    identity = tuple(record.get(key) for key in ("reader_id", "settings_sha256", "image_sha256", "prompt_sha256", "schema_sha256", "protocol_sha256"))
    return identity + (tuple(record["example_sha256"]),) if record.get("example_sha256") else identity


def _cache(folder):
    result = {}
    for path in sorted(folder.glob("records_*.jsonl")):
        for line in path.read_text().splitlines():
            record = json.loads(line)
            if record["valid"] and not record["tool_used"] and not record["error"]:
                result[_identity(record)] = record
    return result


def _fingerprint(spec):
    prompt = "gridcheck_examples_v1" if spec.settings.get("examples") else "gridcheck_v1"
    return {"reader_id": spec.id,
            "settings_sha256": snapshot_hash({"route": spec.route, "model": spec.model, "settings": spec.settings}),
            "prompt_sha256": sha256((CONFIG_DIR / "prompts" / f"{prompt}.txt").read_bytes()),
            "schema_sha256": sha256((CONFIG_DIR / "prompts/gridcheck_v1.schema.json").read_bytes()),
            "protocol_sha256": sha256((CONFIG_DIR / "protocol.yaml").read_bytes())}


def _example_inputs(images, index, folder, *, generate=False):
    from .examples import outlined_image

    target = images[index]
    selected = [images[(index + offset) % len(images)] for offset in range(1, len(images))
                if images[(index + offset) % len(images)]["cell"] != target["cell"]][:2]
    if len(selected) != 2:
        raise ValueError("Grid check needs two examples different from target")
    paths, hashes = [], []
    for source in selected:
        path = folder / "examples" / f"{source['image_id']}.png"
        if generate:
            path.parent.mkdir(parents=True, exist_ok=True)
            outlined_image(source["image"], [source["cell"]]).save(path)
        if not path.is_file():
            return None
        paths.append(path)
        hashes.append(sha256(path.read_bytes()))
    prompt = (CONFIG_DIR / "prompts/gridcheck_examples_v1.txt").read_text().format(
        cell_1=selected[0]["cell"], cell_2=selected[1]["cell"])
    return dict(paths=paths, prompt=prompt, cells=[row["cell"] for row in selected],
                example_ids=[row["image_id"] for row in selected], example_sha256=hashes)


def gridcheck_status():
    protocol = load_protocol()
    folder = ROOT_DIR / "data/gridcheck"
    if not (folder / "keys.json").exists():
        return {}
    images = json.loads((folder / "keys.json").read_text())
    cache = _cache(folder)
    summary = {}
    for spec in select_readers("all"):
        if spec.route not in VLM_ROUTES:
            continue
        records = []
        for index, image in enumerate(images):
            if not Path(image["image"]).is_file() or sha256(Path(image["image"]).read_bytes()) != image["image_sha256"]:
                continue
            extra = {}
            if spec.settings.get("examples"):
                inputs = _example_inputs(images, index, folder)
                if inputs is None:
                    continue
                extra = {"example_sha256": inputs["example_sha256"]}
            records.append(cache.get(_identity({**_fingerprint(spec), **extra, "image_sha256": image["image_sha256"]})))
        complete = [record for record in records if record]
        correct = sum(record["correct"] for record in complete)
        summary[spec.id] = {"correct": correct, "n": len(complete),
                            "passed": len(complete) == protocol.gridcheck.n_images and correct >= protocol.gridcheck.pass_min}
        if spec.settings.get("examples"):
            summary[spec.id]["copied"] = sum(record.get("copied", False) for record in complete)
    return summary


def run_gridcheck(reader_arg):
    protocol = load_protocol()
    folder = ROOT_DIR / "data/gridcheck"
    images = generate_images(folder, protocol)
    specs = select_readers(reader_arg)
    if reader_arg != "all" and any(spec.route not in VLM_ROUTES for spec in specs):
        raise ValueError("Grid checks apply only to multimodal readers")
    specs = [spec for spec in specs if spec.route in VLM_ROUTES]
    base_prompt = (CONFIG_DIR / "prompts/gridcheck_v1.txt").read_text()
    schema = json.loads((CONFIG_DIR / "prompts/gridcheck_v1.schema.json").read_text())
    validator = Draft202012Validator(schema)
    cache = _cache(folder)
    day = datetime.now(ZoneInfo("Europe/London")).date().isoformat()
    csv_path = folder / f"{day}.csv"
    fields = ["reader_id", "image_id", "expected", "response", "correct", "valid", "tool_used", "error", "run_id"]
    for spec in specs:
        reader = make_reader(spec)
        version = reader.version()
        fingerprint = _fingerprint(spec)
        for index, image in enumerate(images):
            inputs = _example_inputs(images, index, folder, generate=True) if spec.settings.get("examples") else None
            prompt = inputs["prompt"] if inputs else base_prompt
            extra = {key: inputs[key] for key in ("example_ids", "example_sha256")} if inputs else {}
            identity = _identity({**fingerprint, **extra, "image_sha256": image["image_sha256"]})
            if identity in cache:
                continue
            attempts = []
            for _ in range(protocol.runs.max_transport_retries + 1):
                raw = (invoke(reader, Path(image["image"]), prompt, schema, examples=inputs["paths"])
                       if inputs else invoke(reader, Path(image["image"]), prompt, schema))
                attempts.append(raw)
                if not raw.error or not raw.meta.get("retryable") or raw.tool_used:
                    break
            answer = first_json_object(raw.text)
            valid = answer is not None and validator.is_valid(answer)
            repaired = False
            if not valid and not raw.error and not raw.tool_used:
                repaired = True
                repair = prompt + "\nPrevious reply:\n" + raw.text + "\n" + REPAIR_MESSAGE
                raw = (invoke(reader, Path(image["image"]), repair, schema, examples=inputs["paths"])
                       if inputs else invoke(reader, Path(image["image"]), repair, schema))
                attempts.append(raw)
                answer = first_json_object(raw.text)
                valid = answer is not None and validator.is_valid(answer)
            tool_used = any(result.tool_used for result in attempts)
            record = {**fingerprint, **extra, "run_id": str(uuid.uuid4()), "image_id": image["image_id"],
                      "image_sha256": image["image_sha256"], "expected": image["cell"],
                      "response": answer.get("cell") if answer else None, "valid": valid and not raw.error and not tool_used,
                      "correct": valid and answer["cell"] == image["cell"] and not raw.error and not tool_used,
                      "tool_used": tool_used, "tool_events": [event for result in attempts for event in result.tool_events],
                      "error": raw.error, "tool_version": version, "model": spec.model, "settings": spec.settings,
                      "repaired": repaired, "raw_output": raw.text, "meta": raw.meta}
            if inputs:
                record["copied"] = bool(answer and answer.get("cell") in inputs["cells"])
            append_record(folder / f"records_{day}.jsonl", record)
            header = not csv_path.exists()
            with csv_path.open("a", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                if header:
                    writer.writeheader()
                writer.writerow({key: record[key] for key in fields})
            print(f"{spec.id} {image['image_id']} correct={record['correct']}", flush=True)
            if tool_used or raw.error or not valid:
                raise RunStopped(f"Grid check stopped for {spec.id}: {raw.error or ('tool use' if tool_used else 'invalid output')}")
            cache[identity] = record
        summary = gridcheck_status()[spec.id]
        print(f"{spec.id}: {summary['correct']}/{protocol.gridcheck.n_images} {'PASS' if summary['passed'] else 'FAIL'}", flush=True)
        if not summary["passed"]:
            raise RunStopped(f"Reader {spec.id} scored below {protocol.gridcheck.pass_min}/12; stop before locking")
    return {spec.id: gridcheck_status()[spec.id] for spec in specs}
