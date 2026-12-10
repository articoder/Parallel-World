"""Antigravity subscription CLI; only the current image may be read."""

import json
from pathlib import Path
import re
import tempfile

from jsonschema import Draft202012Validator

from .base import capture_process, cli_version, json_events


def _fenced_finish_matches(response, parameters):
    if not isinstance(response, str):
        return False
    match = re.fullmatch(r"\s*```json[^\S\r\n]*\r?\n(.*?)\r?\n```(.*)", response, re.DOTALL)
    if match is None:
        return False
    body, duplicate = match.groups()
    try:
        return json.loads(body) == parameters and (not duplicate.strip() or json.loads(duplicate) == parameters)
    except ValueError:
        return False


def _structured_finish(step, result, schema):
    """Recognise schema-output submission, never an external capability call."""
    info = step.get("tool_info", {})
    if (step.get("tool_name") != "finish" or info.get("name", "finish") != "finish"
            or step.get("state") == "ERROR" or info.get("error")
            or not result or result.get("status") != "SUCCESS" or result.get("json_schema") != schema):
        return False
    parameters = info.get("parameters")
    if (not isinstance(parameters, dict) or parameters != result.get("structured_output")
            or not Draft202012Validator(schema).is_valid(parameters)):
        return False
    response = result.get("response", "")
    try:
        return json.loads(response) == parameters
    except (TypeError, ValueError):
        return _fenced_finish_matches(response, parameters)


def _reads_current_image(step, image, workdir):
    path = step.get("tool_info", {}).get("parameters", {}).get("Path")
    if step.get("tool_name") != "read_file" or not isinstance(path, str):
        return False
    return (workdir / path).resolve() == image.resolve()


def revalidate_fenced_finish(record, schema):
    """Check a single archived attempt that the old parser flagged as tool use."""
    meta = record["meta"]
    attempts = meta.get("attempts", [])
    if record["repaired"] or record["error"] or len(attempts) != 1:
        return False
    attempt = attempts[0]
    stdout = meta.get("stdout")
    if not isinstance(stdout, str) or attempt["error"] or attempt["meta"].get("stdout") != stdout:
        return False
    events = json_events(stdout)
    inits = [event["init"] for event in events if event.get("event") == "init"]
    results = [event["result"] for event in events if event.get("event") == "result"]
    if len(inits) != 1 or len(results) != 1:
        return False
    init, result = inits[0], results[0]
    workdir = Path(init.get("cwd", ""))
    if (not workdir.is_absolute() or not workdir.name.startswith("rb_")
            or init.get("model") != record["model"] or init.get("json_schema") != schema):
        return False
    response = result.get("response")
    if (response != record["raw_output"] or response != attempt["text"]
            or not _fenced_finish_matches(response, result.get("structured_output"))):
        return False
    steps = [event["step_update"] for event in events if event.get("event") == "step_update"
             and event.get("step_update", {}).get("step_type") == "tool"]
    if steps != record["tool_events"] or not any(_structured_finish(step, result, schema) for step in steps):
        return False
    return all(_structured_finish(step, result, schema)
               or _reads_current_image(step, workdir / "image.png", workdir) for step in steps)


class AntigravityReader:
    def __init__(self, spec):
        self.spec, self.id = spec, spec.id

    def version(self):
        return cli_version("agy")

    def read(self, image, prompt, schema, workdir, examples=()):
        if examples:
            raise ValueError("Antigravity reader does not accept examples")
        with tempfile.TemporaryDirectory(prefix="rb_schema_") as directory:
            schema_path = Path(directory) / "schema.json"
            schema_path.write_text(json.dumps(schema))
            argv = ["agy", "--model", self.spec.model]
            if self.spec.settings.get("effort"):
                argv += ["--effort", self.spec.settings["effort"]]
            argv += ["--sandbox", "--output-format", "stream-json", "--print-timeout", "600s",
                     "--json-schema", str(schema_path), f"-p={prompt}"]
            raw = capture_process(argv, workdir, timeout=660)
            events = json_events(raw.text)
            result = next((e.get("result", {}) for e in reversed(events) if e.get("event") == "result"), None)
            for event in events:
                step = event.get("step_update", {})
                if event.get("event") == "step_update" and step.get("step_type") == "tool":
                    if _structured_finish(step, result, schema):
                        raw.meta.setdefault("structured_output_events", []).append(step)
                        continue
                    raw.tool_events.append(step)
                    if not _reads_current_image(step, image, workdir):
                        raw.tool_used = True
            if result is not None:
                raw.text = result.get("response", "")
                if result.get("status") != "SUCCESS":
                    raw.error = raw.error or f"Antigravity status: {result.get('status')}"
            else:
                raw.text = ""
                raw.error = raw.error or "Missing Antigravity result event"
            return raw
