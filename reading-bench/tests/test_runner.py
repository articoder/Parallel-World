"""T2.2: isolated fake calls, bounded repair, records and deduplication."""

import hashlib
import json
from pathlib import Path

from PIL import Image
import pytest

from readbench import runner
from readbench.config import Layer, ReaderSpec, Site
from readbench.readers.base import RawResult


@pytest.fixture
def fake_run(tmp_path, monkeypatch):
    root = tmp_path / "bench"
    folder = root / "data/items/test"
    folder.mkdir(parents=True)
    rows = []
    for i in range(3):
        image = folder / f"item_{i}.png"
        Image.new("RGB", (1080, 1080), (i * 50, 80, 90)).save(image)
        rows.append({"item_id": image.stem, "set": "test", "kind": "dev", "layer_id": "apr_rgb",
                     "image": str(image.relative_to(root)), "image_sha256": hashlib.sha256(image.read_bytes()).hexdigest(), "size_m": 60})
    (folder / "items.jsonl").write_text("\n".join(map(json.dumps, rows)) + "\n")
    spec = ReaderSpec(id="fake", route="codex_cli", model="fake", settings={})
    site = Site(site_id="test", crs="EPSG:27700", features_path="unused.shp", layers=[
        Layer(id="apr_rgb", path="unused.tif", kind="rgb", index="RGB", month="apr", survey="April 2024")])
    monkeypatch.setattr(runner, "ROOT_DIR", root)
    monkeypatch.setattr(runner, "set_readers", lambda arg, **kwargs: [spec])
    monkeypatch.setattr(runner, "load_site", lambda: site)
    calls = []

    class FakeReader:
        id = "fake"

        def version(self):
            return "fake 1.0"

        def read(self, image, prompt, schema, workdir):
            assert sorted(path.name for path in workdir.iterdir()) == ["image.png"]
            assert image.name == "image.png"
            assert "key_strict" not in prompt
            calls.append(workdir)
            return RawResult(text='{"cells":[],"description":"Grassland.","confidence":"low"}', latency_s=0.1)

    reader = FakeReader()
    monkeypatch.setattr(runner, "make_reader", lambda spec: reader)
    return root, reader, calls


def test_records_dedupe_and_temp_cleanup(fake_run):
    root, _, calls = fake_run
    records = runner.run_items("test", "fake", repeats=2, scored=False, dev=True)
    assert len(records) == len(calls) == 6
    assert all(not directory.exists() for directory in calls)
    assert all(record["valid"] and not record["scored"] and record["lock_id"] is None for record in records)
    for record in records:
        assert {"run_id", "settings_sha256", "tool_version", "started_at", "latency_s", "raw_output", "violations",
                "prompt_sha256", "schema_sha256", "tool_used", "tool_events", "error"} <= set(record)
        assert "key_strict" not in json.dumps(record)
    assert runner.run_items("test", "fake", repeats=2, scored=False, dev=True) == []
    assert len((root / "runs/test/fake.jsonl").read_text().splitlines()) == 6


def test_one_format_repair(fake_run):
    _, reader, _ = fake_run
    original = reader.read
    counter = 0

    def read(*args):
        nonlocal counter
        counter += 1
        return RawResult(text="not JSON", latency_s=0.1) if counter % 2 else original(*args)

    reader.read = read
    records = runner.run_items("test", "fake", repeats=1, scored=False, dev=True)
    assert len(records) == 3 and all(record["repaired"] and record["valid"] for record in records)


def test_tools_stop_further_calls(fake_run):
    root, reader, _ = fake_run
    reader.read = lambda *args: RawResult(text="", tool_used=True, tool_events=[{"type": "command_execution"}])
    with pytest.raises(runner.RunStopped, match="tool"):
        runner.run_items("test", "fake", repeats=1, scored=False, dev=True)
    assert len((root / "runs/test/fake.jsonl").read_text().splitlines()) == 1


def test_cli_retry_error_calls_only_target_and_preserves_original_log(fake_run):
    from readbench.cli import main

    root, _, calls = fake_run
    records = runner.run_items("test", "fake", repeats=2, dev=True)
    target = records[4]
    target.update(valid=False, error="Selected model is at capacity.", answer=None)
    path = root / "runs/test/fake.jsonl"
    original = "".join(json.dumps(row) + "\n" for row in records)
    path.write_text(original)
    assert main(["run", "--set", "test", "--reader", "fake", "--dev", "--repeats", "2",
                 "--retry-error", target["run_id"]]) == 0
    saved = list(map(json.loads, path.read_text().splitlines()))
    assert path.read_text().startswith(original)
    assert len(saved) == len(calls) == 7
    replacement = saved[-1]
    assert replacement["valid"] and replacement["retry_of"] == target["run_id"]
    assert replacement["run_id"] != target["run_id"]
    assert runner._dedupe(replacement) == runner._dedupe(target)
    assert replacement["prompt_sha256"] == target["prompt_sha256"]
    assert replacement["schema_sha256"] == target["schema_sha256"]
    assert runner.run_items("test", "fake", repeats=2, dev=True) == []


@pytest.mark.parametrize("case", ["success", "tools", "unknown", "prompt", "settings"])
def test_retry_error_refuses_non_service_or_stale_attempts(fake_run, case):
    root, _, calls = fake_run
    records = runner.run_items("test", "fake", repeats=1, dev=True)
    target = records[0]
    if case != "success":
        target.update(valid=False, error="capacity")
    if case == "tools":
        target["tool_used"] = True
    if case == "prompt":
        target["prompt_sha256"] = "old"
    if case == "settings":
        target["settings_sha256"] = "old"
    path = root / "runs/test/fake.jsonl"
    original = "".join(json.dumps(row) + "\n" for row in records)
    path.write_text(original)
    with pytest.raises(ValueError, match="[Rr]etry"):
        runner.run_items("test", "fake", repeats=1, dev=True,
                         retry_error="unknown" if case == "unknown" else target["run_id"])
    assert len(calls) == 3
    assert path.read_text() == original
