"""T4.1: public metadata, explicit answer reveal and blind coding persistence."""

import json
import re

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from readbench import server
from readbench.scoring import report


@pytest.fixture
def client(fake_bench, monkeypatch):
    monkeypatch.setattr(server, "ROOT_DIR", fake_bench)
    return TestClient(server.create_app())


def fields(value):
    if isinstance(value, dict):
        return set(value) | set().union(*(fields(v) for v in value.values()))
    if isinstance(value, list):
        return set().union(*(fields(v) for v in value))
    return set()


def test_windows_and_item_images_hide_answers(client):
    response = client.get("/api/windows?set=test")
    assert response.status_code == 200
    assert len(response.json()) == 8
    assert not fields(response.json()) & {"key", "key_strict", "key_lenient", "feature", "shape_ok", "overlap_frac"}
    metadata = client.get("/api/items/item_000?set=test").json()
    assert client.get(metadata["image_url"]).headers["content-type"] == "image/png"
    assert client.get("/api/sets").json()[0]["id"] == "test"


def test_reveal_key_and_runs(client):
    key = client.get("/api/items/item_000/key?set=test")
    assert key.status_code == 200
    assert key.json()["key_strict"] == ["A1"]
    assert key.json()["polygons"]
    assert all(40 <= x <= 1040 and 40 <= y <= 1040 for ring in key.json()["polygons"] for x, y in ring)
    runs = client.get("/api/runs?set=test&item_id=item_000")
    assert len(runs.json()) == 4
    assert {r["reader_id"] for r in runs.json()} == {"reader_a", "reader_b"}
    assert not fields(runs.json()) & {"key", "key_strict", "key_lenient", "meta", "raw_output"}


def test_blind_coding_queue_and_unique_csv_row(client, fake_bench):
    response = client.get("/api/coding/next?set=test")
    assert response.status_code == 200
    queued = response.json()
    assert queued["total"] == 7 and queued["coded"] == 0
    assert "reader_a" not in json.dumps(queued)
    assert "reader_id" not in fields(queued)
    body = dict(token=queued["token"], coder="Jiajie", specific_false=1, generic=0, modern_confusion=0, note="Test")
    assert client.post("/api/coding?set=test", json=body).status_code == 200
    body["specific_false"] = 0
    assert client.post("/api/coding?set=test", json=body).status_code == 200
    csv = pd.read_csv(fake_bench / "data/coding/description_codes.csv")
    assert len(csv) == 1
    assert csv.iloc[0]["specific_false"] == 0
    assert csv.iloc[0]["run_id"].startswith("reader_a")
    next_item = client.get("/api/coding/next?set=test").json()
    assert next_item["coded"] == 1 and next_item["token"] != queued["token"]
    assert next_item["coding_source"] == {"ai": 0, "human": 1, "unattributed": 0}
    assert client.post("/api/coding?set=test", json={**body, "generic": 2}).status_code == 422


def test_scorecard_and_static_assets(client, fake_bench):
    report.score_set("test")
    response = client.get("/api/scorecard?set=test")
    assert response.status_code == 200 and response.json()["complete"]
    assert client.get("/web/app.js").status_code == 200
    assert "Reading Bench" in client.get("/").text
    assert client.get("/api/results/test/figures/lift_by_reader.png").status_code == 200
    assert client.get("/api/items/missing?set=test").status_code == 404
    assert client.get("/api/windows?set=../config").status_code == 404
    assert client.get("/api/results/test/..%2F..%2Fconfig%2Freaders.yaml").status_code == 404


def test_survey_and_report_layers_have_distinct_tab_labels(client, fake_bench):
    import yaml

    original = client.get("/api/items/item_000?set=test").json()
    path = fake_bench / "config/site.yaml"
    site = yaml.safe_load(path.read_text())
    base = next(l for l in site["layers"] if l["id"] == "apr_rgb")
    site["layers"].append({**base, "id": "synthetic_figure_rgb_apr", "source": "report_figure"})
    path.write_text(yaml.safe_dump(site))
    items = fake_bench / "data/items/test/items.jsonl"
    rows = list(map(json.loads, items.read_text().splitlines()))
    rows[0]["layer_id"] = "synthetic_figure_rgb_apr"
    items.write_text("".join(json.dumps(r) + "\n" for r in rows))
    figure = client.get("/api/items/item_000?set=test").json()
    assert original["layer"]["label"] == "April 2024 · RGB"
    assert figure["layer"]["label"] == original["layer"]["label"] + " · Report figure"


def test_documents_endpoints_and_offline_export(client, fake_bench, monkeypatch, tmp_path):
    from readbench import export_web

    report_dir = fake_bench / "report"
    figures_dir = report_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)
    # Copy an existing PNG from the fake bench as a figure fixture.
    sample_png = next((fake_bench / "data/items/test").rglob("*.png"))
    (figures_dir / "fig1.png").write_bytes(sample_png.read_bytes())

    report.score_set("test")
    (report_dir / "progress-v2.md").write_text(
        "# Project progress\n\nPlain summary with <script>alert(1)</script> and [scores](#/scores).\n\n"
        "## Overview\n\n| Aim | Work |\n|---|---|\n| Layers | Prepared |\n",
        encoding="utf-8",
    )
    (report_dir / "technical-results-draft.md").write_text(
        "# Technical report\n\n## 1. Findings\n\nSee [methods](../results/test/methods.md) and "
        "[raw json](../results/test/scorecard.json).\n\n"
        "![Sample chart](figures/fig1.png)\n\n*Figure 1. Caption text.*\n",
        encoding="utf-8",
    )

    progress = client.get("/api/documents/progress")
    assert progress.status_code == 200
    prog_data = progress.json()
    assert prog_data["title"] == "Project progress"
    assert "&lt;script&gt;" in prog_data["html"]
    assert "<script>" not in prog_data["html"]
    assert 'href="#/scores"' in prog_data["html"]
    assert 'class="table-wrap doc-table-wrap"' in prog_data["html"]

    tech = client.get("/api/documents/report")
    assert tech.status_code == 200
    tech_data = tech.json()
    assert tech_data["title"] == "Technical report"
    assert '<figure class="doc-figure"><img src="/api/report/figures/fig1.png"' in tech_data["html"]
    assert "<figcaption>Figure 1. Caption text.</figcaption>" in tech_data["html"]
    assert 'href="/api/results/test/methods.md"' in tech_data["html"]
    assert '<code class="doc-source-path">results/test/scorecard.json</code>' in tech_data["html"]
    assert len(tech_data["toc"]) == 1

    assert client.get("/api/report/figures/fig1.png").headers["content-type"] == "image/png"
    assert client.get("/api/report/figures/missing.png").status_code == 404
    assert client.get("/api/report/figures/..%2F..%2Fconfig%2Freaders.yaml").status_code == 404
    assert client.get("/api/documents/unknown").status_code == 404

    monkeypatch.setattr(export_web, "ROOT_DIR", fake_bench)
    out = tmp_path / "offline-site"
    export_web.export_web(out)
    assert (out / "assets/report/figures/fig1.png").is_file()
    snapshot_text = (out / "assets/snapshot.js").read_text(encoding="utf-8")
    payload = json.loads(snapshot_text.removeprefix("window.readingBenchSnapshot = ").rstrip(";\n"))
    assert set(payload["documents"]) == {"progress", "report"}
    assert "assets/report/figures/fig1.png" in payload["documents"]["report"]["html"]
    assert "assets/results/test/methods.md" in payload["documents"]["report"]["html"]

    # The Chinese edition: translated page, documents and labels, built from the same results.
    from hashlib import sha256
    from readbench import zh

    (report_dir / "progress-v2.zh.md").write_text("# 项目进展\n\n概述。\n\n## 概况\n\n正文。\n", encoding="utf-8")
    (report_dir / "technical-results-draft.zh.md").write_text(
        "# 技术报告\n\n## 1. 发现\n\n![示例图](figures/fig1.png)\n\n*图 1 图注。*\n", encoding="utf-8")
    monkeypatch.setattr(zh, "DOCUMENT_SPECS", {
        doc_id: {**spec, "source_sha256": sha256((fake_bench / spec["translated_from"]).read_bytes()).hexdigest()}
        for doc_id, spec in zh.DOCUMENT_SPECS.items()})
    out_zh = tmp_path / "offline-site-zh"
    export_web.export_web(out_zh, "zh")
    index_zh = (out_zh / "index.html").read_text(encoding="utf-8")
    index_en = (out / "index.html").read_text(encoding="utf-8")
    assert '<html lang="zh-Hans">' in index_zh and "离线副本，仅供内部使用。</footer>" in index_zh
    assert "隐藏遗迹轮廓" in (out_zh / "assets/app.zh.js").read_text(encoding="utf-8")
    assert "/* Chinese edition */" in (out_zh / "assets/style.css").read_text(encoding="utf-8")
    snapshot_zh = (out_zh / "assets/snapshot.zh.js").read_text(encoding="utf-8")
    payload_zh = json.loads(snapshot_zh.removeprefix("window.readingBenchSnapshot = ").rstrip(";\n"))
    assert payload_zh["documents"]["progress"]["title"] == "项目进展"
    assert '<figcaption>图 1 图注。</figcaption>' in payload_zh["documents"]["report"]["html"]
    assert index_zh.count("Offline copy") == 1 and index_en.count("Offline copy") == 1

    # The Chinese edition is one page that also shows English. Each language's page body waits in a template
    # for assets/language.js to put on show, and each language's page script is wrapped in a function so that
    # both can load into the page. The English body is the English edition's with the language link added, and
    # the English page script and data file are the English edition's. The English edition has no link.
    assert not (out_zh / "en.html").exists() and not (out_zh / "assets/app.js").exists()
    assert index_zh.count("<template ") == 2 and index_zh.count("<script") == 1
    assert '<script src="assets/language.js"></script>\n</body>' in index_zh
    assert (out_zh / "assets/language.js").read_bytes() == (server.WEB_DIR / "language.js").read_bytes()
    assert 'data-snapshot="assets/snapshot.zh.js" data-script="assets/app.zh.js"' in index_zh
    assert 'data-snapshot="assets/snapshot.js" data-script="assets/app.en.js"' in index_zh
    assert '<a class="lang-switch" href="?lang=en" lang="en-GB" hreflang="en-GB">' in index_zh and "</svg>English</a>" in index_zh
    assert '<a class="lang-switch" href="?lang=zh" lang="zh-Hans" hreflang="zh-Hans">' in index_zh and "</svg>中文</a>" in index_zh
    assert "lang-switch" not in index_en
    template_en = re.search(r'<template data-lang="en"[^>]*>\n(.*?)\n  </template>', index_zh, re.S)[1]
    body_en = export_web.BODY.search(index_en)[2].replace(
        '  <script src="assets/snapshot.js"></script>\n  <script src="assets/app.js"></script>\n', "").rstrip()
    assert template_en == export_web.ROUND_TABS.sub(lambda tabs: f"{tabs[0]}\n      {export_web.language_switch('en')}", body_en)
    english_script = (out / "assets/app.js").read_text(encoding="utf-8")
    assert (out_zh / "assets/app.en.js").read_text(encoding="utf-8") == export_web.wrapped_script(english_script, "en")
    assert (out_zh / "assets/app.zh.js").read_text(encoding="utf-8").startswith(
        "window.readingBenchLanguages.apps.zh = function () {\n")
    for name in ("snapshot.js", "style.css"):
        english = (out / "assets" / name).read_bytes()
        assert (out_zh / "assets" / name).read_bytes() == english + (zh.CSS.encode() if name == "style.css" else b"")

    # An English document edited after translation stops the Chinese build.
    (report_dir / "progress-v2.md").write_text("# Project progress\n\nChanged.\n", encoding="utf-8")
    with pytest.raises(ValueError, match="has changed since it was translated"):
        export_web.export_web(tmp_path / "offline-site-zh-stale", "zh")
