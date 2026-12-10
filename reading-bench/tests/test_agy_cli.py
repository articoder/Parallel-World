import json
from pathlib import Path
import subprocess

import pytest

from readbench.config import load_readers
from readbench.readers.agy_cli import AntigravityReader


@pytest.mark.parametrize(("tool", "other_file", "tool_used"), [("read_file", False, False),
                         ("read_file", True, True), ("run_command", False, True)])
def test_agy_path_argv_and_tools(tmp_path, monkeypatch, tool, other_file, tool_used):
    image = tmp_path / "image.png"
    image.write_bytes(b"png")
    seen = []
    path = tmp_path / "other.txt" if other_file else image.resolve()
    events = [{"event": "step_update", "step_update": {"step_type": "tool", "tool_name": tool,
                "tool_info": {"name": tool, "parameters": {"Path": str(path)}}}},
              {"event": "result", "result": {"status": "SUCCESS", "response": '{"cell":"C2"}'}}]

    def run(argv, **kwargs):
        seen.append((argv, kwargs))
        assert Path(argv[argv.index("--json-schema") + 1]).parent != tmp_path
        return subprocess.CompletedProcess(argv, 0, "\n".join(map(json.dumps, events)), "")

    monkeypatch.setattr(subprocess, "run", run)
    spec = next(reader for reader in load_readers() if reader.id == "gemini38_flash")
    raw = AntigravityReader(spec).read(image, "prompt", {}, tmp_path)
    argv, kwargs = seen[0]
    assert argv[:3] == ["agy", "--model", "gemini-3.8-flash-high"]
    assert argv[argv.index("--effort") + 1] == "high"
    assert "--sandbox" in argv and argv[-1] == "-p=prompt"
    assert "--continue" not in argv
    assert "--agent" not in argv
    assert kwargs["stdin"] == subprocess.DEVNULL and kwargs["timeout"] == 660
    assert raw.text == '{"cell":"C2"}'
    assert raw.tool_used is tool_used


@pytest.mark.parametrize("case", [
    "valid", "fenced", "fenced_duplicate", "fenced_mismatch", "fenced_extra_text",
    "fenced_command", "command", "invalid", "response", "schema", "missing", "failure",
])
def test_agy_finish_is_output_only_with_matching_validated_envelope(tmp_path, monkeypatch, case):
    image = tmp_path / "image.png"
    image.write_bytes(b"png")
    schema = {"type": "object", "properties": {"cell": {"enum": ["C2", "D3"]}},
              "required": ["cell"], "additionalProperties": False}
    output = {"cell": "D3"}
    parameters = {"cell": "outside"} if case == "invalid" else output
    result = {"status": "ERROR" if case == "failure" else "SUCCESS",
              "response": json.dumps({"cell": "C2"} if case == "response" else output),
              "structured_output": output, "json_schema": {} if case == "schema" else schema}
    if case == "missing":
        del result["structured_output"]
    if case.startswith("fenced"):
        duplicate = {"fenced_duplicate": json.dumps(output),
                     "fenced_mismatch": '{"cell":"C2"}',
                     "fenced_extra_text": "extra text"}.get(case, "")
        result["response"] = f"```json\n{json.dumps(output)}\n```{duplicate}"
    events = [{"event": "step_update", "step_update": {"step_type": "tool", "tool_name": "read_file",
                "tool_info": {"parameters": {"Path": str(image)}}}},
              {"event": "step_update", "step_update": {"step_type": "tool", "tool_name": "finish",
                "tool_info": {"parameters": parameters}}}]
    if case in {"command", "fenced_command"}:
        events.append({"event": "step_update", "step_update": {"step_type": "tool", "tool_name": "run_command",
                       "tool_info": {"parameters": {"CommandLine": "ls -la"}}}})
    events.append({"event": "result", "result": result})
    monkeypatch.setattr(subprocess, "run", lambda *a, **kw: subprocess.CompletedProcess(
        a[0], 0, "\n".join(map(json.dumps, events)), ""))
    spec = next(r for r in load_readers() if r.id == "gemini38_flash")
    raw = AntigravityReader(spec).read(image, "prompt", schema, tmp_path)
    accepted = case in {"valid", "fenced", "fenced_duplicate"}
    assert raw.tool_used is not accepted
    if accepted:
        assert [s["tool_name"] for s in raw.meta["structured_output_events"]] == ["finish"]
        assert all(s["tool_name"] == "read_file" for s in raw.tool_events)
