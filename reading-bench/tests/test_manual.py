import hashlib
import json

from PIL import Image

from readbench.readers import manual


def test_manual_export_import_two_replies(tmp_path, monkeypatch):
    monkeypatch.setattr(manual, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(manual, "_lock_state", lambda set_id: None)
    folder = tmp_path / "data/items/test"
    folder.mkdir(parents=True)
    rows = []
    for i in range(2):
        path = folder / f"item_{i}.png"
        Image.new("RGB", (1080, 1080)).save(path)
        rows.append({"item_id": path.stem, "image": str(path.relative_to(tmp_path)), "kind": "feature",
                     "layer_id": "apr_rgb", "size_m": 60, "image_sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    (folder / "items.jsonl").write_text("\n".join(map(json.dumps, rows)))
    output = tmp_path / "manual/test"
    manual.export_manual("gpt61_sol", "test", 1, output)
    for row in rows:
        assert sorted(p.name for p in (output / row["item_id"]).iterdir()) == ["image.png", "prompt.txt"]
    replies = [{"item_id": "item_0", "reply": '{"cells":[],"description":"Grass.","confidence":"low"}'},
               {"item_id": "item_1", "reply": "not JSON"}]
    path = output / "responses.jsonl"
    path.write_text("\n".join(map(json.dumps, replies)))
    records = manual.import_manual("gpt61_sol", path, "Codex desktop app")
    assert [row["valid"] for row in records] == [True, False]
    assert all(row["route"] == "manual" and row["settings"]["interface"] == "Codex desktop app" for row in records)
    assert len((tmp_path / "runs/test/gpt61_sol.jsonl").read_text().splitlines()) == 2
