"""T3.4: complete synthetic exports, provenance exclusions and determinism."""

import json

import pytest
import pandas as pd

from readbench.cli import main
from readbench.scoring import report
from readbench.scoring.aggregate import feature_averaged_lift
from readbench.runner import sha256


def test_matrix_figure_distinguishes_zero_and_missing_scores(monkeypatch, tmp_path):
    from matplotlib.figure import Figure
    from matplotlib.text import Text

    labels = []

    def capture(figure, *args, **kwargs):
        labels.extend(text.get_text() for text in figure.findobj(Text))

    monkeypatch.setattr(Figure, "savefig", capture)
    rows = [
        (1, "apr_rgb", "visible", "fence", 3, 3, 0.0),
        (1, "dec_index", "not_visible", "", 3, 0, None),
        (2, "apr_rgb", "not_reported", "", 0, 0, None),
    ]
    matrix = pd.DataFrame(rows, columns=["feature", "layer_id", "expectation", "confounds",
                                        "n_valid", "n_nonabstaining", "L"])
    report._matrix_figure(matrix, "reader_a", tmp_path / "matrix.png")
    assert {"0.00", "Abstained", "No valid runs", "No image", "Visible *",
            "Not visible", "Not reported"} <= set(labels)


def test_report_exports_and_json_are_reproducible(fake_bench):
    frame, context = report.load_scored_runs("test")
    assert len(frame) == 28
    expected = feature_averaged_lift(frame[frame["reader_id"] == "reader_a"])
    assert main(["score", "--set", "test"]) == 0
    output = fake_bench / "results/test"
    first = (output / "scorecard.json").read_bytes()
    card = json.loads(first)
    assert card["complete"]
    assert card["readers"]["reader_a"]["L"] == pytest.approx(expected)
    assert card["readers"]["reader_a"]["coding"]["n_coded"] == 0
    for name in ("scorecard.md", "runs_scored.csv", "methods.md", "figures/lift_by_reader.png",
                 "matrix_reader_a.csv", "matrix_reader_b.csv", "figures/matrix_reader_a.png"):
        assert (output / name).is_file()
    assert len(list((output / "figures/examples").glob("*.png"))) == 12
    assert main(["score", "--set", "test"]) == 0
    assert (output / "scorecard.json").read_bytes() == first


def test_dev_old_settings_and_duplicates_do_not_enter_scores(fake_bench):
    path = fake_bench / "runs/test/reader_a.jsonl"
    record = json.loads(path.read_text().splitlines()[0])
    with path.open("a") as stream:
        stream.write(json.dumps(record) + "\n")
        stream.write(json.dumps({**record, "run_id": "old", "settings_sha256": "old"}) + "\n")
    frame, context = report.load_scored_runs("test")
    assert len(frame) == 28
    assert context["ignored"]["duplicate"] == 1
    assert context["ignored"]["settings"] == 1
    assert context["ignored"]["dev"] == 4


def test_invalid_tools_and_errors_have_no_metrics(fake_bench):
    path = fake_bench / "runs/test/reader_a.jsonl"
    records = list(map(json.loads, path.read_text().splitlines()))
    records[0].update(valid=False, tool_used=True)
    records[1].update(valid=False, error="synthetic failure")
    records[2].update(valid=False)
    path.write_text("".join(json.dumps(row) + "\n" for row in records))
    frame, _ = report.load_scored_runs("test")
    excluded = frame[~frame["eligible"]]
    assert len(excluded) == 3
    assert excluded["lift"].isna().all()
    card = report.score_set("test")
    counts = card["readers"]["reader_a"]["excluded"]
    assert counts == {"total": 3, "invalid_outputs": 1, "tool_calls": 1, "errors": 1}


def test_changed_lock_or_key_manifest_is_refused(fake_bench):
    key_path = fake_bench / "data/keys/test/keys.jsonl"
    original = key_path.read_bytes()
    key_path.write_bytes(original + b" ")
    with pytest.raises(ValueError, match="manifest"):
        report.load_scored_runs("test")
    key_path.write_bytes(original)
    prompt = fake_bench / "config/prompts/locate_describe_v1.txt"
    prompt.write_text(prompt.read_text() + "x")
    assert main(["score", "--set", "test"]) == 1


def test_partial_report_keeps_missing_reader_visible(fake_bench):
    (fake_bench / "runs/test/reader_b.jsonl").write_text("")
    card = report.score_set("test")
    assert card["complete"] is False
    assert card["readers"]["reader_b"]["n_records"] == 0
    assert card["readers"]["reader_b"]["L"] is None
    assert len(card["readers"]["reader_b"]["missing"]) == 7


def test_lenient_keys_are_reported_separately(fake_bench):
    path = fake_bench / "data/keys/test/keys.jsonl"
    keys = list(map(json.loads, path.read_text().splitlines()))
    for key in keys:
        key["key_lenient"] = ["A1", "D4"] if key["feature"] is not None else []
    path.write_text("".join(json.dumps(key) + "\n" for key in keys))
    manifest_path = fake_bench / "data/items/test/manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["keys_sha256"] = sha256(path.read_bytes())
    manifest_path.write_text(json.dumps(manifest))
    card = report.score_set("test")
    assert card["lenient_available"]
    assert card["readers"]["reader_a"]["L"] == pytest.approx(0.4375)
    assert card["readers"]["reader_a"]["lenient"]["L"] == pytest.approx(0.875)


def test_ai_coding_is_disclosed_in_report(fake_bench):
    path = fake_bench / "data/coding/description_codes.csv"
    path.parent.mkdir(parents=True)
    records = list(map(json.loads, (fake_bench / "runs/test/reader_a.jsonl").read_text().splitlines()))
    codes = [dict(run_id=r["run_id"], coder="AI: Codex (implementation chat)", coded_at="2026-11-02",
                  specific_false=0, generic=0, modern_confusion=0, note="Synthetic AI annotation")
             for r in records if r["scored"] and r["repeat"] == 1]
    pd.DataFrame(codes).to_csv(path, index=False)
    card = report.score_set("test")
    assert card["readers"]["reader_a"]["coding"]["n_ai_coded"] == 7
    assert card["readers"]["reader_a"]["coding"]["n_human_coded"] == 0
    methods = (fake_bench / "results/test/methods.md").read_text()
    assert "AI visual coding" in methods
    assert "No independent human validation" in methods
    assert "One person codes the descriptions" not in methods
    assert "AI-coded" in (fake_bench / "results/test/scorecard.md").read_text()


def test_small_permutation_p_is_not_displayed_as_zero(fake_bench, monkeypatch):
    monkeypatch.setattr(report, "permutation_p", lambda *args, **kwargs: 1 / 10001)
    card = report.score_set("test")
    assert card["readers"]["reader_a"]["p_value"] == pytest.approx(1 / 10001)
    scorecard = (fake_bench / "results/test/scorecard.md").read_text().split("## Position checks (post hoc)")[0]
    p_cells = [line.split("|")[5].strip() for line in scorecard.splitlines() if line.startswith("| reader_")]
    assert p_cells == ["<0.001", "<0.001"]


@pytest.mark.parametrize("retry_error", [None, "capacity again"])
def test_explicit_retry_replaces_linked_service_error_and_keeps_history(fake_bench, retry_error):
    path = fake_bench / "runs/test/reader_a.jsonl"
    records = list(map(json.loads, path.read_text().splitlines()))
    original = records[0].copy()
    records[0].update(valid=False, error="capacity", answer=None)
    replacement = {**original, "run_id": "replacement", "retry_of": original["run_id"],
                   "valid": retry_error is None, "error": retry_error}
    path.write_text("".join(json.dumps(row) + "\n" for row in [*records, replacement]))
    frame, context = report.load_scored_runs("test")
    assert len(frame) == 28
    assert original["run_id"] not in set(frame["run_id"])
    assert "replacement" in set(frame["run_id"])
    assert context["ignored"]["superseded_error"] == 1
    card = report.score_set("test")
    assert card["readers"]["reader_a"]["excluded"]["errors"] == int(retry_error is not None)
    assert "retry_of" in (fake_bench / "results/test/methods.md").read_text()
    assert "superseded" in (fake_bench / "results/test/scorecard.md").read_text()


@pytest.mark.parametrize("tool_used", [False, True])
def test_retry_link_cannot_replace_success_or_tool_violation(fake_bench, tool_used):
    path = fake_bench / "runs/test/reader_a.jsonl"
    records = list(map(json.loads, path.read_text().splitlines()))
    original = records[0]
    replacement = {**original, "run_id": "replacement", "retry_of": original["run_id"]}
    if tool_used:
        original.update(valid=False, tool_used=True, error="tool violation")
    path.write_text("".join(json.dumps(row) + "\n" for row in [*records, replacement]))
    frame, context = report.load_scored_runs("test")
    assert original["run_id"] in set(frame["run_id"])
    assert "replacement" not in set(frame["run_id"])
    assert context["ignored"]["duplicate"] == 1


def test_enabled_gemini_report_describes_high_and_structured_output(fake_bench):
    import yaml
    from readbench.runner import snapshot_hash

    path = fake_bench / "config/readers.yaml"
    config = yaml.safe_load(path.read_text())
    spec = config["readers"][0]
    spec.update(id="gemini38_flash", route="agy_cli", model="gemini-3.8-flash-high", settings={"effort": "high"})
    path.write_text(yaml.safe_dump(config))
    records = list(map(json.loads, (fake_bench / "runs/test/reader_a.jsonl").read_text().splitlines()))
    for row in records:
        row.update(reader_id=spec["id"], route=spec["route"], model=spec["model"], settings=spec["settings"],
                   settings_sha256=snapshot_hash({k: spec[k] for k in ("route", "model", "settings")}))
    (fake_bench / "runs/test/gemini38_flash.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
    card = report.score_set("test")
    assert card["readers"]["gemini38_flash"]["n_records"] == 21
    methods = (fake_bench / "results/test/methods.md").read_text()
    assert "Gemini is temporarily disabled" not in methods
    assert "finish" in methods and "high" in methods
