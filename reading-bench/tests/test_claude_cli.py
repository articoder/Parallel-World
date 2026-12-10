import base64
import json
from pathlib import Path
import subprocess

from readbench.config import select_readers
from readbench.readers.claude_cli import ClaudeReader


def test_claude_argv_stdin_and_events(tmp_path, monkeypatch):
    image = tmp_path / "image.png"
    image.write_bytes(b"test PNG bytes")
    seen = []
    events = [{"type": "system", "subtype": "init", "tools": []},
              {"type": "result", "result": '{"cell":"C2"}', "is_error": False}]

    def run(argv, **kwargs):
        seen.append((argv, kwargs))
        return subprocess.CompletedProcess(argv, 0, "\n".join(map(json.dumps, events)), "")

    monkeypatch.setattr(subprocess, "run", run)
    spec = select_readers("opus55")[0]
    spec.settings = {**spec.settings, "json_schema": True}
    reader = ClaudeReader(spec)
    raw = reader.read(image, "The image is provided as image.png.", {"type": "object"}, tmp_path)
    argv, kwargs = seen[0]
    assert argv[:4] == ["claude", "-p", "--model", "claude-opus-5-5"]
    assert argv[argv.index("--effort") + 1] == "medium"
    assert argv[argv.index("--tools") + 1] == ""
    assert {"--strict-mcp-config", "--no-session-persistence", "--json-schema"} <= set(argv)
    assert kwargs["cwd"] == tmp_path and kwargs["timeout"] == 600
    assert kwargs["env"]["CLAUDE_CONFIG_DIR"] == str(Path("~/.readbench/claude").expanduser())
    assert len(kwargs["input"].splitlines()) == 1
    blocks = json.loads(kwargs["input"])["message"]["content"]
    assert base64.b64decode(blocks[0]["source"]["data"]) == image.read_bytes()
    assert blocks[1]["type"] == "text"
    assert raw.text == '{"cell":"C2"}' and not raw.tool_used
    assert raw.meta["init_tools"] == []


def test_claude_any_tool_use_rejected(tmp_path, monkeypatch):
    image = tmp_path / "image.png"
    image.write_bytes(b"png")
    events = [{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read"}]}},
              {"type": "result", "result": "{}", "is_error": False}]
    monkeypatch.setattr(subprocess, "run", lambda argv, **kw: subprocess.CompletedProcess(
        argv, 0, "\n".join(map(json.dumps, events)), ""))
    raw = ClaudeReader(select_readers("opus55")[0]).read(image, "prompt", {}, tmp_path)
    assert raw.tool_used and raw.tool_events[0]["name"] == "Read"


def test_claude_schema_fallback_configuration(tmp_path, monkeypatch):
    image = tmp_path / "image.png"
    image.write_bytes(b"png")
    seen = []

    def run(argv, **kwargs):
        seen.append(argv)
        return subprocess.CompletedProcess(argv, 0, '{"type":"result","result":"{}","is_error":false}', "")

    monkeypatch.setattr(subprocess, "run", run)
    ClaudeReader(select_readers("opus55")[0]).read(image, "prompt", {}, tmp_path)
    assert "--json-schema" not in seen[0]
