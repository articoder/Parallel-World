"""Check enabled services without making model inference requests."""

from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import subprocess

import httpx
from pyproj.transformer import TransformerGroup

from .config import load_readers
from .geo import configure_local_proj


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    detail: str


def _command(argv: list[str], env: dict | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            argv, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return subprocess.CompletedProcess(argv, 1, "", type(exc).__name__)


def _output(result: subprocess.CompletedProcess) -> str:
    return f"{result.stdout}\n{result.stderr}".strip()


def _logged_in(result: subprocess.CompletedProcess) -> bool:
    if result.returncode:
        return False
    text = _output(result)
    try:
        status = json.loads(text)
    except json.JSONDecodeError:
        status = None
    if isinstance(status, dict):
        return status.get("loggedIn") is True
    return "logged in" in text.lower() and "not logged in" not in text.lower()


def check_environment() -> list[Check]:
    configure_local_proj()
    readers = [reader for reader in load_readers() if reader.enabled]
    checks = []
    for route, binary, config_key, env_key, auth_args in (
        ("claude_cli", "claude", "claude_config_dir", "CLAUDE_CONFIG_DIR", ["auth", "status"]),
        ("codex_cli", "codex", "codex_home", "CODEX_HOME", ["login", "status"]),
    ):
        specs = [reader for reader in readers if reader.route == route]
        if not specs:
            continue
        version = _command([binary, "--version"])
        text = _output(version)
        ok = version.returncode == 0
        if route == "codex_cli":
            match = re.search(r"\b(\d+)\.(\d+)\.(\d+)\b", text)
            ok = ok and match is not None and tuple(map(int, match.groups())) >= (0, 166, 0)
        checks.append(Check(f"{binary} version", ok, text if ok else "Unavailable or below required version"))
        for spec in specs:
            config_dir = str(Path(spec.settings[config_key]).expanduser())
            env = {**os.environ, env_key: config_dir}
            login = _command([binary, *auth_args], env)
            checks.append(Check(f"{spec.id} login", _logged_in(login), f"Isolated configuration: {config_dir}"))

    agy_specs = [reader for reader in readers if reader.route == "agy_cli"]
    if agy_specs:
        help_result = _command(["agy", "--help"])
        checks.append(Check("agy CLI", help_result.returncode == 0, "agy --help"))
        models = _command(["agy", "models"])
        for spec in agy_specs:
            checks.append(Check(
                f"{spec.id} model", models.returncode == 0 and spec.model in _output(models).split(),
                spec.model,
            ))

    local_specs = [reader for reader in readers if reader.route == "ollama"]
    if local_specs:
        try:
            response = httpx.get("http://localhost:11434/api/tags", timeout=10)
            response.raise_for_status()
            tags = {model["name"] for model in response.json()["models"]}
            for spec in local_specs:
                checks.append(Check(f"{spec.id} model", spec.model in tags, spec.model))
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            checks.append(Check("Ollama tags", False, type(exc).__name__))
    else:
        checks.append(Check("Ollama", True, "Skipped: no enabled local readers (Phase L)"))

    try:
        group = TransformerGroup("EPSG:4326", "EPSG:27700", always_xy=True)
        ok = group.best_available and bool(group.transformers) and "OSTN15" in group.transformers[0].definition
        checks.append(Check("OSTN15", ok, "Preferred EPSG:4326 to EPSG:27700 transformation"))
    except Exception as exc:
        checks.append(Check("OSTN15", False, type(exc).__name__))
    return checks


def run_doctor() -> int:
    checks = check_environment()
    for check in checks:
        print(f"{'OK' if check.ok else 'FAIL'}  {check.name}: {check.detail}")
    return 0 if all(check.ok for check in checks) else 1
