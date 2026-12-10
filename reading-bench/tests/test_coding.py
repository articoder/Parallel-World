"""T3.3: join human codes by run id without inventing uncoded labels."""

import pandas as pd
import pytest

from readbench.scoring.coding import coding_rates, merge_coding


def test_join_and_rates_exclude_uncoded_runs(tmp_path):
    runs = pd.DataFrame([
        {"run_id": "a", "reader_id": "reader_a"},
        {"run_id": "b", "reader_id": "reader_a"},
        {"run_id": "c", "reader_id": "reader_b"},
        {"run_id": "uncoded", "reader_id": "reader_b"},
    ])
    path = tmp_path / "codes.csv"
    pd.DataFrame([
        {"run_id": "a", "coder": "Jiajie", "coded_at": "2026-11-02", "specific_false": 1, "generic": 0, "modern_confusion": 0},
        {"run_id": "b", "coder": "Jiajie", "coded_at": "2026-11-02", "specific_false": 0, "generic": 1, "modern_confusion": 1},
        {"run_id": "c", "coder": "Jiajie", "coded_at": "2026-11-02", "specific_false": 0, "generic": 0, "modern_confusion": 1},
    ]).to_csv(path, index=False)
    merged = merge_coding(runs, path)
    assert len(merged) == 4
    assert pd.isna(merged.set_index("run_id").loc["uncoded", "modern_confusion"])
    rates = coding_rates(merged)
    assert rates["reader_a"]["specific_false"] == 0.5
    assert rates["reader_a"]["generic"] == 0.5
    assert rates["reader_b"]["modern_confusion"] == 1
    assert rates["reader_b"]["n_coded"] == 1


def test_missing_file_produces_no_inferred_codes(tmp_path):
    runs = pd.DataFrame([{"run_id": "a", "reader_id": "reader"}])
    merged = merge_coding(runs, tmp_path / "missing.csv")
    assert coding_rates(merged)["reader"]["n_coded"] == 0
    assert coding_rates(merged)["reader"]["generic"] is None


def test_duplicate_or_nonbinary_codes_are_rejected(tmp_path):
    runs = pd.DataFrame([{"run_id": "a", "reader_id": "reader"}])
    path = tmp_path / "codes.csv"
    for rows in ([{"run_id": "a", "generic": 1}] * 2, [{"run_id": "a", "generic": 2}]):
        pd.DataFrame(rows).to_csv(path, index=False)
        with pytest.raises(ValueError):
            merge_coding(runs, path)


def test_only_valid_first_vlm_repeats_contribute():
    runs = pd.DataFrame([
        {"reader_id": "r", "route": "codex_cli", "repeat": 1, "valid": True, "generic": 1},
        {"reader_id": "r", "route": "codex_cli", "repeat": 2, "valid": True, "generic": 0},
        {"reader_id": "r", "route": "codex_cli", "repeat": 1, "valid": False, "generic": 0},
        {"reader_id": "cnn", "route": "cnn_prototype", "repeat": 1, "valid": True, "generic": 1},
    ])
    rates = coding_rates(runs)
    assert rates["r"]["generic"] == 1
    assert rates["r"]["n_coded"] == 1
    assert "cnn" not in rates


def test_ai_codes_are_attributed_separately_from_human_review():
    runs = pd.DataFrame([
        {"reader_id": "r", "generic": 1, "coder": "AI: Codex (implementation chat)"},
        {"reader_id": "r", "generic": 0, "coder": "Jiajie"},
        {"reader_id": "r", "generic": 0, "coder": None},
    ])
    result = coding_rates(runs)["r"]
    assert result["generic"] == pytest.approx(1 / 3)
    assert result["n_ai_coded"] == 1
    assert result["n_human_coded"] == 1
    assert result["n_unattributed_coded"] == 1
    assert result["coders"] == ["AI: Codex (implementation chat)", "Jiajie"]
