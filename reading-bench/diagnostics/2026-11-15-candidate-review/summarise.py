"""Summarise retained replies and verify the provenance of this AI review.

This script reads saved replies and images. It makes no model calls.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main():
    units = read(HERE / "review-inputs.json")
    notes = read(HERE / "visual-review.json")
    items = {x["item_id"]: x for x in jsonl(ROOT / "data/items/v3/items.jsonl")}
    keys = {x["item_id"]: x for x in jsonl(ROOT / "data/keys/v3/keys.jsonl")}
    expected = {i for i, x in items.items() if x["kind"] == "background"
                or (x["kind"] == "feature" and keys[i]["expectation"] == "visible")}
    assert len(expected) == 22
    assert {x["item"]["item_id"] for x in units} == expected
    assert len(units) == len(notes) == len({x["item_id"] for x in notes}) == 22
    assert {x["item_id"] for x in notes} == expected
    sources, distinct, image_hashes = {}, set(), {}
    summaries = {}
    for unit in units:
        item_id = unit["item"]["item_id"]
        assert unit["item"] == items[item_id] and unit["key"] == keys[item_id]
        assert len(unit["responses"]) == 12
        assert {(r["model"], r["condition"], r["repeat"]) for r in unit["responses"]} == {
            (m, c, n) for m in ("sol", "astra") for c in ("baseline", "candidate") for n in (1, 2, 3)}
        for view in ("original", "contrast"):
            path = Path(unit["views"][view])
            image_hashes[str(path)] = digest(path)
        assert image_hashes[unit["views"]["original"]] == unit["item"]["image_sha256"]
        if not unit["views"]["contrast_applied"]:
            assert unit["views"]["original"] == unit["views"]["contrast"]
        for row in unit["responses"]:
            source = row["source_path"]
            if source not in sources:
                sources[source] = [json.loads(line) for line in (ROOT / source).read_text().splitlines()]
            original = sources[source][row["source_line"] - 1]
            assert original["valid"] and not original["tool_used"] and not original["error"]
            assert original["answer"] == row["answer"]
            assert original["run_id"] == row["run_id"] and original["job_id"] == row["job_id"]
            assert original["item_id"] == item_id and original["repeat"] == row["repeat"]
            assert row["condition"] in original["conditions"]
            assert row["selected_cells"] == [x["cell"] for x in row["answer"]["cells"]]
            hit_cells = set(row["selected_cells"]) & set(unit["key"]["key_strict"])
            assert set(row["strict_key_cells_selected"]) == hit_cells
            assert row["strict_key_hit"] == bool(hit_cells)
            distinct.add((source, row["source_line"]))
    for model in ("sol", "astra"):
        for condition in ("baseline", "candidate"):
            visible, background, stable = [], [], []
            for unit in units:
                rows = [r for r in unit["responses"] if r["model"] == model and r["condition"] == condition]
                if unit["item"]["kind"] == "background":
                    background.extend(rows)
                    if set.intersection(*(set(r["selected_cells"]) for r in rows)):
                        stable.append(unit["item"]["item_id"])
                else:
                    visible.extend((unit, r) for r in rows)
            summaries[model + "_" + condition] = {
                "visible_records": len(visible),
                "visible_hits": sum(r["strict_key_hit"] for _, r in visible),
                "visible_misses_with_selection": sum(not r["strict_key_hit"] and bool(r["selected_cells"]) for _, r in visible),
                "visible_empty": sum(not r["selected_cells"] for _, r in visible),
                "visible_hits_by_maximum_rank": {
                    str(k): sum(bool(set(r["selected_cells"][:k]) & set(u["key"]["key_strict"])) for u, r in visible)
                    for k in (1, 2, 3)},
                "background_records": len(background),
                "background_with_selection": sum(bool(r["selected_cells"]) for r in background),
                "background_same_cell_all_three": stable,
                "confidence": dict(sorted(Counter(r["answer"]["confidence"] for r in
                                                [r for _, r in visible] + background).items()))
            }
    assert len(distinct) == 246 and len(image_hashes) == 41
    preserved = read(HERE / "preserved.json")
    for folder, saved in preserved.items():
        actual = {str(p.relative_to(ROOT)): digest(p) for p in sorted((ROOT / folder).rglob("*"))
                  if p.is_file() and "__pycache__" not in p.parts}
        assert actual == saved, folder
    result = {
        "scope": "All background images and all feature images recorded as visible, both models, both presentations, three repeats.",
        "reviewer": "Current Codex session, GPT-6-Astra; AI visual interpretation with known reference cells and scores.",
        "visual_review_complete": len(notes),
        "condition_records": sum(len(u["responses"]) for u in units),
        "distinct_saved_replies": len(distinct),
        "distinct_image_files": len(image_hashes),
        "historical_diagnostic_files_unchanged": sum(len(x) for x in preserved.values()),
        "source_replies_verified": True,
        "image_sha256": dict(sorted(image_hashes.items())),
        "source_sha256": {s: digest(ROOT / s) for s in sorted(sources)},
        "summaries": summaries,
        "new_reader_calls": 0
    }
    (HERE / "review-summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("summaries", "image_sha256", "source_sha256")}))


if __name__ == "__main__":
    main()
