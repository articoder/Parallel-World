"""Export neutral image/prompt pairs and import complete pasted replies."""

from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import uuid

from ..answer import parse_answer
from ..config import CONFIG_DIR, ROOT_DIR, load_site, select_readers
from ..runner import append_record, item_prompt, sha256, snapshot_hash


def _lock_state(set_id):
    try:
        from ..lock import lock_for_set, verify_lock
    except ModuleNotFoundError as exc:
        if exc.name != "readbench.lock":
            raise
        return None
    lock = lock_for_set(set_id)
    if lock and not verify_lock(lock["lock_id"])[0]:
        raise ValueError("Protocol files differ from the current lock")
    return lock


def export_manual(reader_id, set_id, repeat, out, examples=()):
    spec = select_readers(reader_id)[0]
    if examples or spec.settings.get("examples"):
        raise ValueError("Manual export does not accept examples")
    layers = {layer.id: layer for layer in load_site().layers}
    rows = [json.loads(line) for line in (ROOT_DIR / "data/items" / set_id / "items.jsonl").read_text().splitlines()]
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    entries = {}
    for row in rows:
        if row["kind"] == "dev":
            continue
        folder = out / row["item_id"]
        folder.mkdir(exist_ok=True)
        image = ROOT_DIR / row["image"]
        if sha256(image.read_bytes()) != row["image_sha256"]:
            raise ValueError(f"Changed image: {row['item_id']}")
        shutil.copyfile(image, folder / "image.png")
        prompt = item_prompt(row, layers[row["layer_id"]])
        (folder / "prompt.txt").write_text(prompt)
        entries[row["item_id"]] = {"image_sha256": row["image_sha256"], "prompt_sha256": sha256(prompt.encode())}
    lock = _lock_state(set_id)
    manifest = {"reader_id": spec.id, "set": set_id, "repeat": repeat, "items": entries,
                "lock_id": lock["lock_id"] if lock else None, "scored": bool(lock),
                "schema_sha256": sha256((CONFIG_DIR / "prompts/locate_describe_v1.schema.json").read_bytes())}
    (out / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    (out / "responses.jsonl").write_text("".join(json.dumps({"item_id": item_id, "reply": ""}) + "\n" for item_id in entries))
    return out


def import_manual(reader_id, file, interface):
    file = Path(file)
    manifest = json.loads((file.parent / "manifest.json").read_text())
    if manifest["reader_id"] != reader_id:
        raise ValueError("Reader differs from manual export")
    if manifest["scored"]:
        lock = _lock_state(manifest["set"])
        if not lock or lock["lock_id"] != manifest["lock_id"]:
            raise ValueError("Manual export lock is no longer current")
    spec = select_readers(reader_id)[0]
    schema_path = CONFIG_DIR / "prompts/locate_describe_v1.schema.json"
    if sha256(schema_path.read_bytes()) != manifest["schema_sha256"]:
        raise ValueError("Manual export schema changed")
    schema = json.loads(schema_path.read_text())
    imported_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    settings = {**spec.settings, "interface": interface, "manual_import_date": imported_at[:10]}
    records = []
    seen = set()
    for line in file.read_text().splitlines():
        response = json.loads(line)
        item_id = response["item_id"]
        if item_id in seen or item_id not in manifest["items"]:
            raise ValueError(f"Duplicate or unknown item id: {item_id}")
        seen.add(item_id)
        entry = manifest["items"][item_id]
        parsed = parse_answer(response["reply"], schema)
        record = {"run_id": str(uuid.uuid4()), "set": manifest["set"], "item_id": item_id,
                  "image_sha256": entry["image_sha256"], "reader_id": reader_id, "route": "manual", "model": spec.model,
                  "settings": settings, "settings_sha256": snapshot_hash({"route": "manual", "model": spec.model, "settings": settings}),
                  "tool_version": interface, "repeat": manifest["repeat"], "scored": manifest["scored"], "lock_id": manifest["lock_id"],
                  "prompt_sha256": entry["prompt_sha256"], "schema_sha256": manifest["schema_sha256"],
                  "started_at": imported_at, "latency_s": None, "raw_output": response["reply"],
                  "answer": parsed.answer.model_dump() if parsed.answer else None, "valid": parsed.valid,
                  "repaired": False, "violations": parsed.violations, "tool_used": False, "tool_events": [], "error": None,
                  "meta": {"timing": "Import time; inference latency and tool use cannot be verified through the manual interface"}}
        append_record(ROOT_DIR / "runs" / manifest["set"] / f"{reader_id}.jsonl", record)
        records.append(record)
    return records
