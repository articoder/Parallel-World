import json
import os
from pathlib import Path
import subprocess
import pytest

from readbench.config import select_readers
from readbench.readers.codex_cli import CodexReader


@pytest.mark.parametrize(("reader_id", "model", "effort"), [
    ("gpt61_sol", "gpt-6.1-sol", "medium"),
    ("gpt6_astra", "gpt-6-astra", "xhigh"),
])
def test_codex_argv_final_and_tool_detection(tmp_path, monkeypatch, reader_id, model, effort):
    image = tmp_path / "image.png"
    image.write_bytes(b"png")
    seen = []

    def run(argv, **kwargs):
        seen.append((argv, kwargs))
        schema_path, final = Path(argv[argv.index("--output-schema") + 1]), Path(argv[argv.index("-o") + 1])
        assert schema_path.parent != tmp_path and final.parent == schema_path.parent
        assert json.loads(schema_path.read_text())["type"] == "object"
        final.write_text('{"cell":"C2"}')
        events = [{"type": "item.completed", "item": {"type": "agent_message", "text": "answer"}},
                  {"type": "item.completed", "item": {"type": "command_execution", "command": "ls"}}]
        return subprocess.CompletedProcess(argv, 0, "\n".join(map(json.dumps, events)), "")

    monkeypatch.setattr(subprocess, "run", run)
    raw = CodexReader(select_readers(reader_id)[0]).read(image, "prompt", {"type": "object"}, tmp_path)
    argv, kwargs = seen[0]
    assert argv[:3] == ["codex", "exec", "--json"]
    assert {"--ephemeral", "--ignore-user-config", "--skip-git-repo-check"} <= set(argv)
    assert argv[argv.index("-m") + 1] == model
    assert argv[argv.index("-s") + 1] == "read-only"
    assert f'model_reasoning_effort="{effort}"' in argv
    assert argv[argv.index("-i") + 1] == str(image)
    assert kwargs["stdin"] == subprocess.DEVNULL
    assert kwargs["env"]["CODEX_HOME"] == str(Path("~/.readbench/codex").expanduser())
    assert raw.text == '{"cell":"C2"}' and raw.tool_used
    assert not Path(argv[argv.index("--output-schema") + 1]).exists()


def test_codex_error_event(tmp_path, monkeypatch):
    image = tmp_path / "image.png"
    image.write_bytes(b"png")
    event = {"type": "turn.failed", "error": {"message": "model not supported"}}
    monkeypatch.setattr(subprocess, "run", lambda argv, **kw: subprocess.CompletedProcess(argv, 1, json.dumps(event), ""))
    raw = CodexReader(select_readers("gpt61_sol")[0]).read(image, "prompt", {}, tmp_path)
    assert "model not supported" in raw.error
