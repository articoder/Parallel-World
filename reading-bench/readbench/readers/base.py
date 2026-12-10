from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol
import json
import subprocess
import time


@dataclass
class RawResult:
    text: str = ""
    latency_s: float = 0.0
    tool_events: list[dict] = field(default_factory=list)
    tool_used: bool = False
    meta: dict = field(default_factory=dict)
    error: str | None = None


class Reader(Protocol):
    id: str

    def read(self, image: Path, prompt: str, schema: dict, workdir: Path, examples=()) -> RawResult: ...

    def version(self) -> str: ...


def capture_process(argv, workdir, *, env=None, input_text=None, timeout=600) -> RawResult:
    started = time.perf_counter()
    kwargs = {"cwd": workdir, "env": env, "capture_output": True, "text": True, "timeout": timeout}
    kwargs.update({"stdin": subprocess.DEVNULL} if input_text is None else {"input": input_text})
    try:
        result = subprocess.run(argv, **kwargs)
        return RawResult(
            text=result.stdout, latency_s=time.perf_counter() - started,
            meta={"stdout": result.stdout, "stderr": result.stderr},
            error=f"CLI exit {result.returncode}: {(result.stderr or result.stdout)[-3000:]}" if result.returncode else None,
        )
    except subprocess.TimeoutExpired:
        return RawResult(latency_s=time.perf_counter() - started, error="CLI timeout", meta={"retryable": True})
    except OSError as exc:
        return RawResult(latency_s=time.perf_counter() - started, error=f"{type(exc).__name__}: {exc}")


def json_events(text):
    events = []
    for line in text.splitlines():
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            events.append(value)
    return events


def cli_version(binary: str) -> str:
    result = capture_process([binary, "--version"], None, timeout=30)
    return (result.text + "\n" + result.meta.get("stderr", "")).strip() if not result.error else result.error
