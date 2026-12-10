"""Compatibility and protocol isolation for the v3 execution plan."""
import base64
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from PIL import Image
import pytest
import yaml

from readbench import config, examples, gridcheck, items, lock, runner, server
from readbench.readers.base import RawResult
from readbench.scoring import report


def plan_text(section, language="text"):
    text = (Path(__file__).resolve().parents[1] / "PLAN-V3.md").read_text()
    return text.split(f"### {section} ", 1)[1].split(f"```{language}\n", 1)[1].split("\n```", 1)[0] + "\n"


def write_sets(root, sets):
    (root / "config/sets.yaml").write_text(yaml.safe_dump(dict(sets=sets)))


def test_set_readers_order_fallback_disabled_unknown(fake_bench):
    path = fake_bench / "config/sets.yaml"
    definition = dict(layers=["apr_rgb"], per_feature="all")
    write_sets(fake_bench, dict(test=definition, ordered={**definition, "readers": ["reader_b", "reader_a"]}))
    assert [s.id for s in config.set_readers("test", config_dir=path.parent)] == ["reader_a", "reader_b"]
    assert [s.id for s in config.set_readers("ordered", config_dir=path.parent)] == ["reader_b", "reader_a"]
    with pytest.raises(ValueError, match="Unknown set"):
        config.set_spec("absent", path=path)
    write_sets(fake_bench, dict(test={**definition, "readers": ["absent"]}))
    with pytest.raises(ValueError, match="Unknown or disabled"):
        config.set_readers("test", config_dir=path.parent)
    readers = yaml.safe_load((path.parent / "readers.yaml").read_text())
    readers["readers"][0]["enabled"] = False
    (path.parent / "readers.yaml").write_text(yaml.safe_dump(readers))
    write_sets(fake_bench, dict(test={**definition, "readers": ["reader_a"]}))
    with pytest.raises(ValueError, match="disabled"):
        config.set_readers("test", config_dir=path.parent)


def test_set_locks_coexist_and_cannot_be_rewritten(fake_bench, monkeypatch):
    definition = dict(layers=["apr_rgb"], per_feature="all")
    write_sets(fake_bench, dict(test={**definition, "lock": "protocol_1"},
                               v3={**definition, "lock": "protocol_2", "lock_files": ["extra.txt"]}))
    extra = fake_bench / "extra.txt"
    extra.write_text("fixed")
    monkeypatch.setattr(lock, "ensure_ready", lambda set_id="v1": None)
    original = (fake_bench / "data/locks/protocol_1.lock.json").read_bytes()
    created = lock.create_lock("v3")
    assert lock.latest_lock()["lock_id"] == "protocol_2"
    assert lock.lock_for_set("test")["lock_id"] == "protocol_1"
    assert lock.verify_lock("protocol_1") == lock.verify_lock("protocol_2") == (True, [])
    assert lock.create_lock("test").read_bytes() == original
    before = created.read_bytes()
    assert lock.create_lock("v3").read_bytes() == before
    extra.write_text("changed")
    with pytest.raises(ValueError, match="Frozen files changed"):
        lock.create_lock("v3")
    assert created.read_bytes() == before
    assert lock.verify_lock("protocol_1") == (True, [])
    assert lock.verify_lock("protocol_2") == (False, ["extra.txt"])
    assert len(report.load_scored_runs("test")[0]) == 28


def test_lock_number_cannot_skip(fake_bench, monkeypatch):
    write_sets(fake_bench, dict(test=dict(layers=["apr_rgb"], per_feature="all", lock="protocol_3")))
    monkeypatch.setattr(lock, "ensure_ready", lambda set_id="v1": None)
    with pytest.raises(ValueError, match="maximum"):
        lock.create_lock("test")


def test_derive_shares_images_and_keys_and_rejects_layer_changes(fake_bench, monkeypatch):
    definition = dict(layers=["apr_rgb", "dec_ndre_ndvi_clr"], per_feature="all")
    write_sets(fake_bench, dict(test=definition, derived={**definition, "derived_from": "test"}))
    monkeypatch.setattr(items, "ROOT_DIR", fake_bench)
    monkeypatch.setattr(items, "load_sets", lambda: config.load_sets(path=fake_bench / "config/sets.yaml"))
    (fake_bench / "data/keys/test/windows.json").write_text('{"windows":[]}\n')
    monkeypatch.setattr(items, "render_window", lambda *a, **kw: pytest.fail("Must not render"))
    items.build_set("derived")
    old = list(map(json.loads, (fake_bench / "data/items/test/items.jsonl").read_text().splitlines()))
    new = list(map(json.loads, (fake_bench / "data/items/derived/items.jsonl").read_text().splitlines()))
    assert new == [dict(row, set="derived") for row in old]
    assert not list((fake_bench / "data/items/derived").glob("*.png"))
    for name in ("keys.jsonl", "windows.json"):
        assert (fake_bench / "data/keys/test" / name).read_bytes() == (fake_bench / "data/keys/derived" / name).read_bytes()
    write_sets(fake_bench, dict(test=definition, derived={**definition, "layers": ["apr_rgb"], "derived_from": "test"}))
    with pytest.raises(ValueError, match="match"):
        items.build_set("derived")


def test_runner_isolates_ordered_examples_and_rejects_nonmember(fake_bench):
    files = [fake_bench / f"source_{i}.png" for i in range(3)]
    for index, path in enumerate(files):
        path.write_bytes(bytes([index]))
    class Reader:
        def read(self, image, prompt, schema, workdir, examples=()):
            assert [p.name for p in examples] == ["example_1.png", "example_2.png"]
            assert [p.read_bytes() for p in [*examples, image]] == [b"\x00", b"\x01", b"\x02"]
            assert sorted(p.name for p in workdir.iterdir()) == ["example_1.png", "example_2.png", "image.png"]
            return RawResult(text="ok")
    assert runner.invoke(Reader(), files[2], "prompt", {}, examples=files[:2]).text == "ok"
    with pytest.raises(ValueError, match="not part of set"):
        runner.run_items("test", "absent", dev=True)


def test_tuned_prompt_and_example_hash_guard(fake_bench, monkeypatch):
    monkeypatch.setattr(examples, "ROOT_DIR", fake_bench)
    manifest = examples.build_examples("test")
    (fake_bench / "config/prompts/locate_describe_v3.txt").write_text(plan_text("2.3"))
    spec = config.ReaderSpec(id="tuned", route="codex_cli", model="fake", settings={"prompt": "locate_describe_v3", "examples": {"k": 2, "policy": examples.POLICY}})
    item = json.loads((fake_bench / "data/items/test/items.jsonl").read_text().splitlines()[0])
    layer = next(layer for layer in config.load_site().layers if layer.id == item["layer_id"])
    selected = runner.load_examples("test")["examples"][item["item_id"]]
    prompt = runner.item_prompt(item, layer, spec, selected)
    assert prompt.count("Outlined cells:") == 2
    assert "{example_lines}" not in prompt and "{{" not in prompt and "}}" not in prompt
    assert "Report figure" not in prompt and "key_strict" not in prompt
    (fake_bench / selected[0]["image"]).write_bytes(b"changed")
    with pytest.raises(ValueError, match="hash changed"):
        runner.load_examples("test")


@pytest.mark.parametrize("route", ["codex_cli", "claude_cli"])
def test_three_image_adapter_order_and_single_image_compatibility(tmp_path, monkeypatch, route):
    from readbench.readers import make_reader
    paths = [tmp_path / f"{i}.png" for i in range(3)]
    for index, path in enumerate(paths):
        path.write_bytes(bytes([index]))
    calls = []
    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        if route == "codex_cli":
            Path(argv[argv.index("-o") + 1]).write_text('{}')
            return subprocess.CompletedProcess(argv, 0, "", "")
        return subprocess.CompletedProcess(argv, 0, '{"type":"result","result":"{}","is_error":false}', "")
    monkeypatch.setattr(subprocess, "run", run)
    spec = config.select_readers("gpt61_sol" if route == "codex_cli" else "opus55")[0]
    reader = make_reader(spec)
    reader.read(paths[2], "prompt", {}, tmp_path, examples=paths[:2])
    argv, kwargs = calls[-1]
    if route == "codex_cli":
        index = argv.index("-i")
        assert argv[index:index+7] == ["-i", str(paths[0]), "-i", str(paths[1]), "-i", str(paths[2]), "--output-schema"]
    else:
        content = json.loads(kwargs["input"])["message"]["content"]
        assert [base64.b64decode(b["source"]["data"]) for b in content[:3]] == [b"\x00", b"\x01", b"\x02"]
        assert content[3] == {"type": "text", "text": "prompt"}
    reader.read(paths[2], "prompt", {}, tmp_path)
    baseline = calls[-1]
    reader.read(paths[2], "prompt", {}, tmp_path, examples=[])
    if route == "claude_cli":
        assert baseline == calls[-1]
    else:
        def stable(argv):
            argv = argv.copy()
            for flag in ("--output-schema", "-o"):
                argv[argv.index(flag) + 1] = "TEMP"
            return argv
        assert stable(baseline[0]) == stable(calls[-1][0])


def test_gridcheck_examples_pass_cache_and_copy_fields(fake_bench, monkeypatch):
    monkeypatch.setattr(gridcheck, "ROOT_DIR", fake_bench)
    monkeypatch.setattr(gridcheck, "CONFIG_DIR", fake_bench / "config")
    (fake_bench / "config/prompts/gridcheck_examples_v1.txt").write_text(plan_text("2.5"))
    spec = config.ReaderSpec(id="tuned", route="claude_cli", model="fake", settings={"examples": {"k": 2, "policy": examples.POLICY}})
    monkeypatch.setattr(gridcheck, "select_readers", lambda arg: [spec])
    images = gridcheck.generate_images(fake_bench / "data/gridcheck", config.load_protocol())
    truth = {r["image_sha256"]: r["cell"] for r in images}
    calls = []
    class Reader:
        def version(self): return "fake"
        def read(self, image, prompt, schema, workdir, examples=()):
            assert len(examples) == 2
            calls.append(image)
            cell = truth[runner.sha256(image.read_bytes())]
            assert f"cell {cell} in Example" not in prompt
            return RawResult(text=json.dumps(dict(cell=cell)))
    monkeypatch.setattr(gridcheck, "make_reader", lambda spec: Reader())
    result = gridcheck.run_gridcheck("tuned")
    assert result["tuned"] == dict(correct=12, n=12, passed=True, copied=0)
    gridcheck.run_gridcheck("tuned")
    assert len(calls) == 12
    rows = [r for p in (fake_bench / "data/gridcheck").glob("records_*.jsonl") for r in map(json.loads, p.read_text().splitlines())]
    assert all(len(r["example_sha256"]) == len(r["example_ids"]) == 2 and not r["copied"] for r in rows)
    assert [r["image_sha256"] for r in images] == [r["image_sha256"] for r in gridcheck.generate_images(fake_bench / "data/gridcheck", config.load_protocol())]


def test_cnn_unknown_backbone_has_no_fallback(monkeypatch):
    import timm
    from readbench.readers import cnn
    monkeypatch.setattr(timm, "list_models", lambda **kw: ["valid"])
    monkeypatch.setattr(timm, "create_model", lambda *a, **kw: pytest.fail("No fallback allowed"))
    cnn.get_backbone.cache_clear()
    with pytest.raises(ValueError, match="Unknown pretrained"):
        cnn.get_backbone("unknown", "cpu")


def test_cnn_cache_separates_v3_readers(tmp_path, monkeypatch):
    from readbench.readers import cnn
    monkeypatch.setattr(cnn, "get_backbone", lambda *args: (None, None, {"backbone": args[0]}))
    monkeypatch.setattr(cnn, "embed_cells", lambda *args: np.ones((16, 4)))
    tile = tmp_path / "tile.png"
    Image.new("RGB", (1000, 1000)).save(tile)
    for reader_id in ("a", "b"):
        reader = cnn.CNNReader(config.ReaderSpec(id=reader_id, route="cnn_prototype", model="test", settings={"device": "cpu"}))
        reader.root, reader.set_id = tmp_path, "v3"
        reader._embedding({"tile": "tile.png", "item_id": "item_1"})
        assert (tmp_path / f"data/embeddings/v3/{reader_id}/item_1.npy").exists()
        reader.set_id = "v2"
        reader._embedding({"tile": "tile.png", "item_id": "item_1"})
    assert (tmp_path / "data/embeddings/v2/item_1.npy").exists()


def test_server_uses_set_reader_lists(fake_bench, monkeypatch):
    from fastapi.testclient import TestClient
    write_sets(fake_bench, dict(test=dict(layers=["apr_rgb"], per_feature="all", readers=["reader_b"])))
    monkeypatch.setattr(server, "ROOT_DIR", fake_bench)
    client = TestClient(server.create_app())
    assert [r["id"] for r in client.get("/api/sets").json()[0]["readers"]] == ["reader_b"]
    assert client.get("/").status_code == 200


@pytest.mark.parametrize("reader_id", ["brightness", "cnn_convnext", "gemini38_flash"])
def test_unsupported_readers_reject_examples(reader_id):
    from readbench.readers import make_reader
    reader = make_reader(config.select_readers(reader_id)[0])
    with pytest.raises(ValueError, match="does not accept examples"):
        reader.read(None, "", {}, None, examples=[Path("unused.png")])


def test_manual_uses_requested_set_lock(monkeypatch):
    from readbench.readers import manual
    calls = []
    monkeypatch.setattr(lock, "lock_for_set", lambda name: calls.append(name) or dict(lock_id="protocol_2"))
    monkeypatch.setattr(lock, "verify_lock", lambda name: (name == "protocol_2", []))
    assert manual._lock_state("v3") == dict(lock_id="protocol_2")
    assert calls == ["v3"]
    with pytest.raises(ValueError, match="does not accept examples"):
        manual.export_manual("gpt61_sol", "v3", 1, "unused", examples=["unused"])


@pytest.fixture
def tuned_bench(fake_bench, monkeypatch):
    root = fake_bench
    definition = dict(layers=["apr_rgb", "dec_ndre_ndvi_clr"], per_feature="all")
    for name in ("v2", "v3"):
        for kind in ("items", "keys"):
            shutil.copytree(root / "data" / kind / "test", root / "data" / kind / name)
        item_path = root / "data/items" / name / "items.jsonl"
        rows = [dict(json.loads(line), set=name) for line in item_path.read_text().splitlines()]
        item_path.write_text("\n".join(map(json.dumps, rows)) + "\n")
        path = item_path.parent / "manifest.json"
        manifest = json.loads(path.read_text())
        manifest.update(set=name, items_sha256=runner.sha256(item_path.read_bytes()))
        path.write_text(json.dumps(manifest))
    monkeypatch.setattr(examples, "ROOT_DIR", root)
    manifest = examples.build_examples("v3")
    for filename, section in (("locate_describe_v3.txt", "2.3"), ("gridcheck_examples_v1.txt", "2.5")):
        (root / "config/prompts" / filename).write_text(plan_text(section))
    output = root / "results/v3"
    output.mkdir(parents=True)
    (output / "analysis_plan.md").write_text(plan_text("2.10", "markdown"))
    (output / "analysis_plan.sha256").write_text(runner.sha256((output / "analysis_plan.md").read_bytes()))
    original = config.load_readers(path=root / "config/readers.yaml")
    base = original[0].model_copy(update={"id": "gpt61_sol_xhigh"})
    tuned = base.model_copy(update={"id": "gpt61_sol_xhigh_tuned", "settings": {
        "prompt": "locate_describe_v3", "examples": {"k": 2, "policy": examples.POLICY}}})
    (root / "config/readers.yaml").write_text(yaml.safe_dump(dict(readers=[s.model_dump() for s in [*original, base, tuned]])))
    files = ["config/prompts/locate_describe_v3.txt", "config/prompts/gridcheck_examples_v1.txt",
             "data/items/v3/manifest.json", "data/examples/v3/manifest.json", "results/v3/analysis_plan.md"]
    write_sets(root, dict(test=definition, v2={**definition, "readers": [s.id for s in original], "lock": "protocol_1"},
                         v3={**definition, "readers": [base.id, tuned.id], "lock": "protocol_2", "lock_files": files}))
    layers = {layer.id: layer for layer in config.load_site().layers}
    for name, specs in (("v2", original), ("v3", [base, tuned])):
        folder = root / "runs" / name
        folder.mkdir(parents=True)
        rows = {r["item_id"]: r for r in map(json.loads, (root / "data/items" / name / "items.jsonl").read_text().splitlines())}
        for spec in specs:
            source = "reader_b" if spec.id == "reader_b" else "reader_a"
            logs = list(map(json.loads, (root / f"runs/test/{source}.jsonl").read_text().splitlines()))
            for raw in logs:
                sample = manifest["examples"][raw["item_id"]] if spec.settings.get("examples") else []
                item = rows[raw["item_id"]]
                raw.update(set=name, reader_id=spec.id, run_id=name+spec.id+raw["run_id"],
                           settings=spec.settings, settings_sha256=report._spec_hash(spec),
                           prompt_sha256=runner.sha256(runner.item_prompt(item, layers[item["layer_id"]], spec, sample).encode()),
                           example_sha256=[e["image_sha256"] for e in sample], example_item_ids=[e["item_id"] for e in sample],
                           lock_id=("protocol_2" if name == "v3" else "protocol_1") if raw["scored"] else None,
                           started_at="2099-01-01T00:00:00Z")
            (folder / f"{spec.id}.jsonl").write_text("\n".join(map(json.dumps, logs)) + "\n")
    frozen = dict(lock_id="protocol_2", created_at="2098-01-01T00:00:00Z", files={
        name: runner.sha256((root / name).read_bytes()) for name in (*lock.LOCK_FILES, *files)})
    (root / "data/locks/protocol_2.lock.json").write_text(json.dumps(frozen))
    return root, manifest


def test_tuned_scoring_hash_exclusions_and_per_set_lock(tuned_bench):
    root, _ = tuned_bench
    frame, _ = report.load_scored_runs("v3")
    assert len(frame) == 42
    path = root / "runs/v3/gpt61_sol_xhigh_tuned.jsonl"
    logs = list(map(json.loads, path.read_text().splitlines()))
    logs[0]["example_sha256"] = ["wrong", "wrong"]
    logs[1]["prompt_sha256"] = "wrong"
    path.write_text("\n".join(map(json.dumps, logs)) + "\n")
    frame, context = report.load_scored_runs("v3")
    assert len(frame) == 40 and context["ignored"]["examples"] == 1 and context["ignored"]["prompt_schema"] == 1
    assert len(report.load_scored_runs("v2")[0]) == 28


def test_v3_report_has_comparisons_and_is_deterministic(tuned_bench, monkeypatch):
    root, _ = tuned_bench
    monkeypatch.setattr(report, "_grid_results", lambda *args: {})
    card = report.score_set("v3")
    assert card["prompt_comparison"]["pooled"]["models"] == ["sol"]
    assert card["prompt_comparison"]["decision"] == "v1 prompt kept"
    assert card["cnn_comparison"]["decision"] == "ImageNet-22k ConvNeXt kept"
    assert "effort_retest" in card
    assert all("beyond_zero" in row and "contrasts" not in row for row in card["readers"].values())
    paths = [root / "results/v3" / name for name in ("scorecard.json", "scorecard.md", "methods.md", "runs_scored.csv")]
    before = [path.read_bytes() for path in paths]
    report.score_set("v3")
    assert before == [path.read_bytes() for path in paths]
    assert "## Agreement with v2" in paths[2].read_text()
    assert "medium setting of GPT-6.1-Sol" not in paths[2].read_text()


def test_readiness_checks_set_specific_dev_examples_smoke_and_extra_files(tuned_bench, monkeypatch):
    root, _ = tuned_bench
    monkeypatch.setattr(gridcheck, "gridcheck_status", lambda: {
        name: {"passed": True} for name in ("gpt61_sol_xhigh", "gpt61_sol_xhigh_tuned")})
    folder = root / "data/qa/v1"
    folder.mkdir(parents=True)
    (folder / "registration.csv").write_text("synthetic QA")
    lock.ensure_ready("v3")
    path = root / "runs/v3/gpt61_sol_xhigh_tuned.jsonl"
    original = path.read_text()
    logs = list(map(json.loads, original.splitlines()))
    for raw in logs:
        if not raw["scored"]:
            raw["example_sha256"] = ["wrong"]
    path.write_text("\n".join(map(json.dumps, logs)))
    with pytest.raises(ValueError, match="Missing valid dev"):
        lock.ensure_ready("v3")
    path.write_text(original)
    (root / "results/v3/analysis_plan.md").unlink()
    with pytest.raises(ValueError, match="Missing lock file"):
        lock.ensure_ready("v3")
