"""T0.5: offline tests for command, authentication and OSTN15 checks."""

import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from readbench import doctor
from readbench.cli import main
from readbench.config import ReaderSpec, load_readers


@pytest.fixture
def command_stubs(monkeypatch):
    calls = []
    responses = {
        ("claude", "--version"): (0, "2.1.314 (Claude Code)", ""),
        ("claude", "auth", "status"): (0, json.dumps({"loggedIn": True}), ""),
        ("codex", "--version"): (0, "codex-cli 0.166.0", ""),
        ("codex", "login", "status"): (0, "", "Logged in using ChatGPT"),
        ("agy", "--help"): (0, "Usage: agy", ""),
        ("agy", "models"): (0, "gemini-3.8-flash-high", ""),
    }

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        code, stdout, stderr = responses[tuple(argv)]
        return subprocess.CompletedProcess(argv, code, stdout, stderr)

    monkeypatch.setattr(doctor.subprocess, "run", run)
    monkeypatch.setattr(
        doctor, "TransformerGroup",
        lambda *a, **k: SimpleNamespace(
            best_available=True, transformers=[SimpleNamespace(definition="grids=uk_os_OSTN15.tif")]
        ),
    )
    return calls, responses


def test_success_and_isolated_auth_dirs(command_stubs, monkeypatch):
    monkeypatch.setattr(doctor.httpx, "get", lambda *a, **k: pytest.fail("Ollama must remain unused"))
    calls, _ = command_stubs
    checks = doctor.check_environment()
    assert checks and all(check.ok for check in checks)
    auth = {tuple(argv): kwargs for argv, kwargs in calls}
    assert auth[("claude", "auth", "status")]["env"]["CLAUDE_CONFIG_DIR"] == str(
        Path("~/.readbench/claude").expanduser()
    )
    assert auth[("codex", "login", "status")]["env"]["CODEX_HOME"] == str(
        Path("~/.readbench/codex").expanduser()
    )
    assert all(kwargs["stdin"] == subprocess.DEVNULL for _, kwargs in calls)
    assert ("agy", "--help") in auth and ("agy", "models") in auth
    assert any(check.name == "gemini38_flash model" and check.ok for check in checks)


@pytest.mark.parametrize(
    ("command", "response"),
    [
        (("codex", "--version"), (0, "codex-cli 0.144.4", "")),
        (("codex", "login", "status"), (0, "", "Not logged in")),
        (("claude", "auth", "status"), (0, '{"loggedIn": false}', "")),
        (("agy", "models"), (0, "gemini-3.8-flash-low", "")),
        (("agy", "--help"), (1, "", "unavailable")),
    ],
)
def test_failed_check_returns_nonzero(command_stubs, command, response, capsys, monkeypatch):
    if command[0] == "agy":
        readers = [reader.model_copy(update={"enabled": True}) if reader.route == "agy_cli" else reader
                   for reader in load_readers()]
        monkeypatch.setattr(doctor, "load_readers", lambda: readers)
    _, responses = command_stubs
    responses[command] = response
    assert main(["doctor"]) == 1
    assert "FAIL" in capsys.readouterr().out


def test_missing_binary_is_reported(command_stubs, monkeypatch):
    def missing(*args, **kwargs):
        raise FileNotFoundError("missing")

    monkeypatch.setattr(doctor.subprocess, "run", missing)
    assert not all(check.ok for check in doctor.check_environment())


def test_missing_ostn15_is_reported(command_stubs, monkeypatch):
    monkeypatch.setattr(
        doctor, "TransformerGroup", lambda *a, **k: SimpleNamespace(best_available=False, transformers=[])
    )
    checks = doctor.check_environment()
    assert any(check.name == "OSTN15" and not check.ok for check in checks)


def test_timeout_is_reported(command_stubs, monkeypatch):
    def timeout(argv, **kwargs):
        raise subprocess.TimeoutExpired(argv, 30)

    monkeypatch.setattr(doctor.subprocess, "run", timeout)
    assert not all(check.ok for check in doctor.check_environment())


def test_ollama_only_checked_when_enabled(command_stubs, monkeypatch):
    readers = load_readers() + [ReaderSpec(id="local_test", route="ollama", model="test:1")]
    monkeypatch.setattr(doctor, "load_readers", lambda: readers)
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        return httpx.Response(
            200, json={"models": [{"name": "test:1"}]}, request=httpx.Request("GET", url)
        )

    monkeypatch.setattr(doctor.httpx, "get", get)
    assert all(check.ok for check in doctor.check_environment())
    assert calls == ["http://localhost:11434/api/tags"]
