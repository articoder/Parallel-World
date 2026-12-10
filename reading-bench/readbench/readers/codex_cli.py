"""Codex subscription CLI with neutral input and external schema/output files."""

import copy
import json
import os
from pathlib import Path
import tempfile

from .base import capture_process, cli_version, json_events


class CodexReader:
    def __init__(self, spec):
        self.spec, self.id = spec, spec.id

    def version(self):
        return cli_version("codex")

    def read(self, image, prompt, schema, workdir, examples=()):
        settings = self.spec.settings
        with tempfile.TemporaryDirectory(prefix="rb_schema_") as directory:
            schema_path, final_path = Path(directory) / "schema.json", Path(directory) / "final.json"
            request_schema = copy.deepcopy(schema)
            if settings.get("schema_max_items") is False:
                request_schema.get("properties", {}).get("cells", {}).pop("maxItems", None)
            schema_path.write_text(json.dumps(request_schema))
            argv = ["codex", "exec", "--json", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
                    "-s", "read-only", "-m", self.spec.model, "-c",
                    f'model_reasoning_effort="{settings["reasoning_effort"]}"',
                    *[arg for source in (*examples, image) for arg in ("-i", str(source))],
                    "--output-schema", str(schema_path), "-o", str(final_path), prompt]
            env = {**os.environ, "CODEX_HOME": str(Path(settings["codex_home"]).expanduser())}
            raw = capture_process(argv, workdir, env=env)
            raw.meta["request_schema"] = request_schema
            for event in json_events(raw.text):
                item = event.get("item", {})
                if item.get("type") in {"command_execution", "file_change", "mcp_tool_call", "web_search"}:
                    raw.tool_events.append(event)
                if event.get("type") in {"turn.failed", "error"}:
                    error = event.get("error", event)
                    raw.error = error.get("message", str(error)) if isinstance(error, dict) else str(error)
            raw.tool_used = bool(raw.tool_events)
            raw.text = final_path.read_text() if final_path.exists() else ""
            if not raw.text:
                raw.error = raw.error or "Codex did not write a final answer"
            return raw
