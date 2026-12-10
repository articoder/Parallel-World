"""Extract, normalise and validate reader answers without adding content."""

from dataclasses import dataclass
import json
import re
from typing import Literal

from jsonschema import Draft202012Validator
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .config import Shape
from .geo.grid import CELLS

REPAIR_MESSAGE = "Your previous reply did not match the required JSON format. Reply again with only the JSON object in the required format."


class CellPick(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cell: str
    shape: Shape


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cells: list[CellPick] = Field(max_length=3)
    description: str = Field(min_length=1, max_length=600)
    confidence: Literal["low", "medium", "high"]


@dataclass
class ParseResult:
    answer: Answer | None
    valid: bool
    violations: list[str]


def first_json_object(text: str) -> dict | None:
    text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", text)
    decoder = json.JSONDecoder()
    for position, character in enumerate(text):
        if character == "{":
            try:
                value, _ = decoder.raw_decode(text[position:])
            except json.JSONDecodeError:
                continue
            if isinstance(value, dict):
                return value
    return None


def parse_answer(text: str, schema: dict) -> ParseResult:
    data = first_json_object(text)
    if data is None:
        return ParseResult(None, False, ["invalid_json"])
    violations = []
    if isinstance(data.get("cells"), list):
        picks, seen = [], set()
        for pick in data["cells"]:
            if not isinstance(pick, dict):
                picks.append(pick)
                continue
            cell = pick.get("cell")
            violation = "invalid_cell" if cell not in CELLS else "duplicate_cell" if cell in seen else None
            if violation:
                if violation not in violations:
                    violations.append(violation)
                continue
            seen.add(cell)
            picks.append(pick)
        if len(picks) > 3:
            picks = picks[:3]
            violations.append("too_many_cells")
        data["cells"] = picks
    errors = list(Draft202012Validator(schema).iter_errors(data))
    if errors:
        return ParseResult(None, False, violations + ["schema_validation: " + errors[0].message])
    try:
        return ParseResult(Answer.model_validate(data), True, violations)
    except ValidationError as exc:
        return ParseResult(None, False, violations + ["answer_validation: " + str(exc)])
