"""Freeze the four protocol files only after grid checks and dev calls pass."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from .config import ROOT_DIR, set_readers, set_spec

LOCK_FILES = (
    "config/prompts/locate_describe_v1.txt", "config/prompts/locate_describe_v1.schema.json",
    "config/protocol.yaml", "config/features.yaml",
)


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _lock_paths():
    return sorted((ROOT_DIR / "data/locks").glob("protocol_*.lock.json"),
                  key=lambda path: int(path.name.split("_")[1].split(".")[0]))


def latest_lock() -> dict | None:
    paths = _lock_paths()
    return json.loads(paths[-1].read_text()) if paths else None


def load_lock(lock_id):
    import re
    if not re.fullmatch(r"protocol_[1-9][0-9]*", lock_id):
        raise ValueError(f"Invalid protocol lock id: {lock_id}")
    path = ROOT_DIR / "data/locks" / f"{lock_id}.lock.json"
    return json.loads(path.read_text()) if path.is_file() else None


def lock_for_set(set_id):
    spec = set_spec(set_id, path=ROOT_DIR / "config/sets.yaml")
    return load_lock(spec.lock) if spec.lock else latest_lock()


def verify_lock(lock_id=None) -> tuple[bool, list[str]]:
    lock = load_lock(lock_id) if lock_id else latest_lock()
    if lock is None:
        return False, ["no protocol lock"]
    changed = [name for name, digest in lock["files"].items()
               if not (ROOT_DIR / name).is_file() or _sha(ROOT_DIR / name) != digest]
    return not changed, changed


def ensure_ready(set_id="v1"):
    from .gridcheck import gridcheck_status
    from .runner import item_prompt, snapshot_hash, load_examples
    from .config import load_site

    summary = gridcheck_status()
    specs = set_readers(set_id, config_dir=ROOT_DIR / "config")
    set_config = set_spec(set_id, path=ROOT_DIR / "config/sets.yaml")
    vlms = [spec for spec in specs if spec.route in {"codex_cli", "claude_cli", "agy_cli", "ollama"}]
    missing = [spec.id for spec in vlms if not summary.get(spec.id, {}).get("passed")]
    if missing:
        raise ValueError("Missing or failed grid checks: " + ", ".join(missing))
    folder = ROOT_DIR / "data/items" / set_id
    manifest = json.loads((folder / "manifest.json").read_text())
    if _sha(folder / "items.jsonl") != manifest["items_sha256"] or _sha(ROOT_DIR / "data/keys" / set_id / "keys.jsonl") != manifest["keys_sha256"]:
        raise ValueError("Item/key manifest hash changed")
    items = list(map(json.loads, (folder / "items.jsonl").read_text().splitlines()))
    for item in items:
        if _sha(ROOT_DIR / item["image"]) != item["image_sha256"]:
            raise ValueError(f"Image hash changed: {item['item_id']}")
    dev = [item for item in items if item["kind"] == "dev"]
    if not dev:
        raise ValueError("No dev items")
    layers = {layer.id: layer for layer in load_site().layers}
    schema_sha = _sha(ROOT_DIR / "config/prompts/locate_describe_v1.schema.json")
    for spec in specs:
        examples = load_examples(set_id) if spec.settings.get("examples") else None
        if examples and any(spec.settings["examples"][name] != examples[name] for name in ("k", "policy")):
            raise ValueError(f"Example settings differ from manifest: {spec.id}")
        settings_sha = snapshot_hash({"route": spec.route, "model": spec.model, "settings": spec.settings})
        path = ROOT_DIR / "runs" / set_id / f"{spec.id}.jsonl"
        rows = list(map(json.loads, path.read_text().splitlines())) if path.exists() else []
        for item in dev:
            sample = examples["examples"][item["item_id"]] if examples else []
            prompt_sha = hashlib.sha256(item_prompt(item, layers[item["layer_id"]], spec, sample).encode()).hexdigest()
            if not any(row["item_id"] == item["item_id"] and row["image_sha256"] == item["image_sha256"]
                       and row["settings_sha256"] == settings_sha and row["prompt_sha256"] == prompt_sha
                       and row["schema_sha256"] == schema_sha and not row["scored"] and row["valid"]
                       and (not examples or row.get("example_sha256") == [e["image_sha256"] for e in sample])
                       and (not examples or row.get("example_item_ids") == [e["item_id"] for e in sample])
                       and not row["tool_used"] and not row["error"] for row in rows):
                raise ValueError(f"Missing valid dev record: {spec.id} / {item['item_id']}")
        if spec.route == "cnn_prototype":
            smoke = ROOT_DIR / "data/qa" / set_id / ("cnn_smoke.json" if set_id == "v1" else f"cnn_smoke_{spec.id}.json")
            if not smoke.exists() or not json.loads(smoke.read_text()).get("ok"):
                raise ValueError("CNN MPS smoke test is missing or failed")
    if not (ROOT_DIR / "data/qa/v1/registration.csv").exists():
        raise ValueError("Registration QA has not been generated")
    for name in set_config.lock_files:
        if not (ROOT_DIR / name).is_file():
            raise ValueError(f"Missing lock file: {name}")


def create_lock(set_id="v1") -> Path:
    ensure_ready(set_id)
    spec = set_spec(set_id, path=ROOT_DIR / "config/sets.yaml")
    files = {name: _sha(ROOT_DIR / name) for name in (*LOCK_FILES, *spec.lock_files)}
    paths = _lock_paths()
    target = spec.lock or (latest_lock()["lock_id"] if paths else "protocol_1")
    previous = load_lock(target)
    path = ROOT_DIR / "data/locks" / f"{target}.lock.json"
    if previous:
        if previous["files"] == files:
            return path
        raise ValueError("Frozen files changed; Jiajie must decide whether to create a new lock")
    number = int(target.split("_")[1])
    maximum = int(paths[-1].name.split("_")[1].split(".")[0]) if paths else 0
    if number != maximum + 1:
        raise ValueError("New lock number must follow the current maximum")
    lock = {"lock_id": target, "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), "files": files}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(lock, sort_keys=True, indent=2) + "\n")
    return path
