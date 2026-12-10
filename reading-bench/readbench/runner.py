"""Durable JSONL runs with per-call isolation and bounded retries."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import uuid

from .answer import REPAIR_MESSAGE, parse_answer
from .config import CONFIG_DIR, ROOT_DIR, load_protocol, load_site, set_readers
from .readers import make_reader
from .readers.base import RawResult


class RunStopped(RuntimeError):
    pass


def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def snapshot_hash(value) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def layer_description(layer) -> str:
    if layer.kind == "hillshade":
        base = "a shaded relief image made from a digital elevation model"
        return f"{base}, lit from the {layer.lighting}" if layer.lighting else base
    index = {"BGNDRE": "Blue/Green NDRE"}.get(layer.index, layer.index)
    return {
        "rgb": "a true-colour (RGB) orthophoto",
        "index_grey": f"a greyscale image of the {index} vegetation index; lighter tones mean more vigorous vegetation and darker tones mean weaker or no vegetation",
        "band_grey": f"a greyscale image of the {'near-infrared (NIR)' if layer.index == 'NIR' else 'red-edge (RE)'} band; lighter tones mean higher reflectance",
        "index_colour": f"a false-colour image of the {index} vegetation index; the colour legend is not available",
        "dem": "a shaded relief image made from a digital elevation model, lit from the north-west",
    }[layer.kind]


def load_examples(set_id):
    manifest = json.loads((ROOT_DIR / "data/examples" / set_id / "manifest.json").read_text())
    checked = set()
    for examples in manifest["examples"].values():
        if len(examples) != manifest["k"]:
            raise ValueError("Example count differs from manifest k")
        for example in examples:
            identity = (example["image"], example["image_sha256"])
            if identity not in checked and sha256((ROOT_DIR / example["image"]).read_bytes()) != example["image_sha256"]:
                raise ValueError(f"Example image hash changed: {example['item_id']}")
            checked.add(identity)
    return manifest


def item_prompt(item, layer, spec=None, examples=None) -> str:
    name = spec.settings.get("prompt", "locate_describe_v1") if spec else "locate_describe_v1"
    template = (CONFIG_DIR / "prompts" / f"{name}.txt").read_text()
    lines = []
    if examples:
        layers = {value.id: value for value in load_site().layers}
        rows = {row["item_id"]: row for row in map(json.loads,
                (ROOT_DIR / "data/items" / item["set"] / "items.jsonl").read_text().splitlines())}
        for index, example in enumerate(examples, 1):
            source = rows[example["item_id"]]
            source_layer = layers[example["layer_id"]]
            cells = example["key_cells"]
            labels = cells[0] if len(cells) == 1 else ", ".join(cells[:-1]) + " and " + cells[-1]
            size = 5 * round(source["size_m"] / 5)
            lines.append(f"Example {index}: {layer_description(source_layer)}. Survey: {source_layer.survey}. "
                         f"About {size} by {size} metres. Outlined cells: {labels}.")
    return template.format(layer_description=layer_description(layer), survey=layer.survey,
                           size_m=5 * round(item["size_m"] / 5), example_lines="\n".join(lines))


def invoke(reader, image: Path, prompt: str, schema: dict, examples=()) -> RawResult:
    with tempfile.TemporaryDirectory(prefix="rb_") as directory:
        workdir = Path(directory)
        neutral = workdir / "image.png"
        shutil.copyfile(image, neutral)
        neutral_examples = []
        for index, source in enumerate(examples, 1):
            path = workdir / f"example_{index}.png"
            shutil.copyfile(source, path)
            neutral_examples.append(path)
        try:
            if neutral_examples:
                return reader.read(neutral, prompt, schema, workdir, examples=neutral_examples)
            return reader.read(neutral, prompt, schema, workdir)
        except (TimeoutError, ConnectionError) as exc:
            return RawResult(error=str(exc) or type(exc).__name__, meta={"retryable": True})
        except Exception as exc:
            return RawResult(error=f"{type(exc).__name__}: {exc}")


def append_record(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def _dedupe(record):
    return tuple(record[key] for key in ("reader_id", "settings_sha256", "image_sha256", "repeat", "lock_id"))


def run_items(set_id: str, reader_id: str, repeats: int | None = None, scored: bool = False, dev: bool = False,
              retry_error: str | None = None):
    if scored == dev:
        raise ValueError("Select exactly one of --dev and --scored")
    lock_id = None
    if scored:
        from .lock import lock_for_set, verify_lock

        lock = lock_for_set(set_id)
        ok, changed = verify_lock(lock["lock_id"]) if lock else (False, ["no protocol lock"])
        if not ok:
            raise RunStopped(f"Protocol lock verification failed: {', '.join(changed)}")
        lock_id = lock["lock_id"]
    protocol, site = load_protocol(), load_site()
    layers = {layer.id: layer for layer in site.layers}
    folder = ROOT_DIR / "data/items" / set_id
    all_items = [json.loads(line) for line in (folder / "items.jsonl").read_text().splitlines()]
    items = [item for item in all_items if (item["kind"] == "dev") == dev]
    if not items:
        raise ValueError("No items selected")
    import numpy as np

    schema_path = CONFIG_DIR / "prompts/locate_describe_v1.schema.json"
    schema = json.loads(schema_path.read_text())
    records = []
    specs = set_readers(set_id, config_dir=ROOT_DIR / "config")
    if reader_id != "all":
        specs = [spec for spec in specs if spec.id == reader_id]
        if not specs:
            raise ValueError(f"Reader {reader_id} is not part of set {set_id}")
    if retry_error and len(specs) != 1:
        raise ValueError("Retry requires exactly one reader")
    for spec in specs:
        example_map = load_examples(set_id)["examples"] if spec.settings.get("examples") else {}
        def examples_for(item):
            if spec.settings.get("examples") and item["item_id"] not in example_map:
                raise RunStopped(f"Missing examples for {item['item_id']}")
            return example_map.get(item["item_id"], [])
        settings_hash = snapshot_hash({"route": spec.route, "model": spec.model, "settings": spec.settings})
        output = ROOT_DIR / "runs" / set_id / f"{spec.id}.jsonl"
        existing = {}
        for path in sorted((ROOT_DIR / "runs").glob(f"*/{spec.id}.jsonl")):
            for line in path.read_text().splitlines():
                record = json.loads(line)
                existing[_dedupe(record)] = record
        n_repeats = 1 if spec.route in {"brightness", "cnn_prototype"} else (repeats or protocol.runs.repeats_vlm)
        retry_record = None
        if retry_error:
            retry_record = next((r for r in existing.values() if r["run_id"] == retry_error), None)
            if (retry_record is None or not retry_record["error"] or retry_record["valid"]
                    or retry_record["tool_used"] or retry_record["set"] != set_id
                    or retry_record["scored"] != scored):
                raise ValueError("Retry requires a current service-error record without tool use")
            target = next((i for i in items if i["item_id"] == retry_record["item_id"]), None)
            if (target is None or retry_record["settings_sha256"] != settings_hash
                    or retry_record["lock_id"] != lock_id
                    or retry_record["image_sha256"] != target["image_sha256"]
                    or retry_record["repeat"] not in range(1, n_repeats + 1)
                    or retry_record["schema_sha256"] != sha256(schema_path.read_bytes())
                    or retry_record["prompt_sha256"] != sha256(item_prompt(target, layers[target["layer_id"]], spec, examples_for(target)).encode())
                    or (spec.settings.get("examples") and retry_record.get("example_sha256") !=
                        [e["image_sha256"] for e in examples_for(target)])):
                raise ValueError("Retry target no longer matches current inputs, settings or lock")
        reader = make_reader(spec)
        version = reader.version()
        invalid, attempted = 0, 0
        for repeat in range(1, n_repeats + 1):
            order = np.random.default_rng([protocol.seed, repeat]).permutation(len(items))
            for index in order:
                item = items[int(index)]
                example_rows = examples_for(item)
                example_paths = [ROOT_DIR / e["image"] for e in example_rows]
                identity = (spec.id, settings_hash, item["image_sha256"], repeat, lock_id)
                if retry_record and identity != _dedupe(retry_record):
                    continue
                prior = existing.get(identity)
                if prior and prior["set"] == set_id and not retry_record:
                    continue
                image = ROOT_DIR / item["image"]
                if sha256(image.read_bytes()) != item["image_sha256"]:
                    raise RunStopped(f"Image hash changed: {item['item_id']}")
                if prior and not retry_record:
                    record = {**prior, "run_id": str(uuid.uuid4()), "set": set_id, "item_id": item["item_id"],
                              "reused_from": prior["run_id"],
                              "prompt_template": spec.settings.get("prompt", "locate_describe_v1"),
                              "example_item_ids": [e["item_id"] for e in example_rows],
                              "example_sha256": [e["image_sha256"] for e in example_rows]}
                    if set_id == "v2":
                        # Distinguish the original call from its admission to the
                        # preregistered v2 run; the original JSONL is untouched.
                        record["reused_started_at"] = prior.get("reused_started_at", prior["started_at"])
                        record["started_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
                    append_record(output, record)
                    records.append(record)
                    existing[identity] = record
                    continue
                prompt = item_prompt(item, layers[item["layer_id"]], spec, example_rows)
                source = ROOT_DIR / item["tile"] if spec.route in {"brightness", "cnn_prototype"} else image
                if spec.route == "cnn_prototype":
                    reader.prepare_item(set_id, item, ROOT_DIR)
                started = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
                attempts = []
                for _ in range(protocol.runs.max_transport_retries + 1):
                    raw = invoke(reader, source, prompt, schema, examples=example_paths) if example_paths else invoke(reader, source, prompt, schema)
                    attempts.append(raw)
                    if not raw.error or not raw.meta.get("retryable") or raw.tool_used:
                        break
                parsed = parse_answer(raw.text, schema)
                repaired = False
                if not parsed.valid and not raw.error and not raw.tool_used:
                    repaired = True
                    repair_prompt = prompt + "\n\nPrevious reply:\n" + raw.text + "\n\n" + REPAIR_MESSAGE
                    raw = invoke(reader, source, repair_prompt, schema, examples=example_paths) if example_paths else invoke(reader, source, repair_prompt, schema)
                    attempts.append(raw)
                    parsed = parse_answer(raw.text, schema)
                tool_used = any(result.tool_used for result in attempts)
                record = {
                    "run_id": str(uuid.uuid4()), "set": set_id, "item_id": item["item_id"],
                    "image_sha256": item["image_sha256"], "reader_id": spec.id, "route": spec.route, "model": spec.model,
                    "settings": spec.settings, "settings_sha256": settings_hash, "tool_version": version,
                    "repeat": repeat, "scored": scored, "lock_id": lock_id,
                    "prompt_sha256": sha256(prompt.encode()), "schema_sha256": sha256(schema_path.read_bytes()),
                    "prompt_template": spec.settings.get("prompt", "locate_describe_v1"),
                    "example_item_ids": [e["item_id"] for e in example_rows],
                    "example_sha256": [e["image_sha256"] for e in example_rows],
                    "started_at": started, "latency_s": sum(result.latency_s for result in attempts),
                    "raw_output": raw.text, "answer": parsed.answer.model_dump() if parsed.answer else None,
                    "valid": parsed.valid and not tool_used and not raw.error, "repaired": repaired,
                    "violations": parsed.violations + raw.meta.get("violations", []), "tool_used": tool_used,
                    "tool_events": [event for result in attempts for event in result.tool_events], "error": raw.error,
                    "meta": {**raw.meta, "attempts": [
                        {"text": result.text, "error": result.error, "meta": result.meta} for result in attempts]},
                }
                if retry_record:
                    record["retry_of"] = retry_record["run_id"]
                append_record(output, record)
                records.append(record)
                existing[identity] = record
                print(f"{spec.id} {item['item_id']} repeat={repeat} valid={record['valid']}", flush=True)
                attempted += 1
                if tool_used:
                    raise RunStopped(f"Reader {spec.id}: disallowed tool use; record retained")
                if raw.error:
                    raise RunStopped(f"Reader {spec.id}: {raw.error}; record retained")
                invalid += not parsed.valid
                if invalid / attempted > 0.1:
                    raise RunStopped(f"Reader {spec.id}: invalid output rate exceeds 10%; records retained")
    return records
