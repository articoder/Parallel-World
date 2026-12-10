"""T2.1: normalise bounded grid choices, then validate the locked schema."""

import json

import pytest

from readbench.answer import parse_answer
from readbench.config import CONFIG_DIR


@pytest.fixture
def schema():
    return json.loads((CONFIG_DIR / "prompts/locate_describe_v1.schema.json").read_text())


def answer(cells):
    return json.dumps({"cells": [{"cell": cell, "shape": "ring or curve"} for cell in cells],
                       "description": "A subtle curve.", "confidence": "low"})


def test_valid_and_markdown(schema):
    for text in [answer(["B2"]), "```json\n" + answer(["B2"]) + "\n```"]:
        result = parse_answer(text, schema)
        assert result.valid and result.violations == []
        assert result.answer.cells[0].cell == "B2"


def test_first_object_and_quoted_braces(schema):
    data = json.loads(answer([]))
    data["description"] = 'A patch labelled "{grass}".'
    result = parse_answer("Here: " + json.dumps(data) + "\n" + answer(["B2"]), schema)
    assert result.valid and result.answer.cells == []


def test_too_many_cells(schema):
    result = parse_answer(answer(["A1", "B2", "C3", "D4"]), schema)
    assert result.valid
    assert [cell.cell for cell in result.answer.cells] == ["A1", "B2", "C3"]
    assert result.violations == ["too_many_cells"]


def test_illegal_and_duplicate_cells(schema):
    result = parse_answer(answer(["B2", "E5", "B2"]), schema)
    assert result.valid
    assert [cell.cell for cell in result.answer.cells] == ["B2"]
    assert set(result.violations) == {"invalid_cell", "duplicate_cell"}


def test_invalid_and_abstain(schema):
    assert not parse_answer("Not JSON", schema).valid
    assert parse_answer(answer([]), schema).valid
    bad = json.loads(answer(["B2"]))
    bad["cells"][0]["shape"] = "buried temple"
    assert not parse_answer(json.dumps(bad), schema).valid
