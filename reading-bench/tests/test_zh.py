"""Checks on the translation catalogue of the Chinese edition (readbench/zh.py)."""

import re
from collections import Counter

from readbench import zh

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def numbers(text, english):
    if english:  # "December 2023" becomes "2023 年 12 月" in Chinese
        text = re.sub(r"\b(" + "|".join(MONTHS) + r")\b", lambda m: str(MONTHS.index(m.group(1)) + 1), text)
    return Counter(re.findall(r"\d+(?:\.\d+)?", text))


def placeholders(text):
    return Counter(match.replace(".toLowerCase()", "") for match in re.findall(r"\$\{[^}]*\}|\{further\}", text))


def tags(text):
    return Counter(re.findall(r"</?[a-z][a-z0-9]*", text))


def test_each_translation_keeps_numbers_placeholders_and_tags():
    problems = []
    for english, chinese, *_ in zh.APP + zh.INDEX:
        if english.startswith("/^"):  # the patterns that recognise dates and figure captions in each language
            continue
        for name, measure in (("numbers", lambda t, e: numbers(t, e)), ("placeholders", lambda t, e: placeholders(t)),
                              ("tags", lambda t, e: tags(t))):
            if measure(english, True) != measure(chinese, False):
                problems.append(f"{name} differ: {english[:70]}")
    assert not problems, "\n".join(problems)


def test_catalogue_matches_the_english_page():
    from readbench.server import WEB_DIR
    assert "Hide mapped feature" not in zh.translate((WEB_DIR / "app.js").read_text(encoding="utf-8"), zh.APP, "web/app.js")
    assert 'lang="zh-Hans"' in zh.translate((WEB_DIR / "index.html").read_text(encoding="utf-8"), zh.INDEX, "web/index.html")


def test_data_labels_are_translated_in_place():
    sets = [{"readers": [{"label": "Brightness rule"}, {"label": "GPT-6-Astra · Extra High"}]}]
    responses = {"v3": {
        "/api/windows": [{"items": [{"layer": {"survey": "April 2024", "label": "April 2024 · RGB · Report figure"}}]}],
        "/api/runs?item_id=item_001": [{"label": "Brightness rule", "confidence": "low",
                                        "cells": [{"cell": "B2", "shape": "ring or curve"}]}],
    }}
    zh.translate_data(sets, responses)
    assert [r["label"] for r in sets[0]["readers"]] == ["亮度规则", "GPT-6-Astra · Extra High"]
    layer = responses["v3"]["/api/windows"][0]["items"][0]["layer"]
    assert (layer["survey"], layer["label"]) == ("2024 年 4 月", "2024 年 4 月 · RGB · 报告图版")
    run = responses["v3"]["/api/runs?item_id=item_001"][0]
    assert (run["label"], run["confidence"], run["cells"][0]["shape"]) == ("亮度规则", "低", "环形或弧线")
