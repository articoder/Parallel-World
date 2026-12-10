"""Claude subscription CLI: inline image, isolated configuration, no tools."""

import base64
import json
import os
from pathlib import Path

from .base import capture_process, cli_version, json_events


class ClaudeReader:
    def __init__(self, spec):
        self.spec, self.id = spec, spec.id

    def version(self):
        return cli_version("claude")

    def read(self, image, prompt, schema, workdir, examples=()):
        settings = self.spec.settings
        argv = ["claude", "-p", "--model", self.spec.model, "--effort", settings["effort"],
                "--tools", "", "--strict-mcp-config", "--no-session-persistence",
                "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
        if settings.get("json_schema", True):
            argv.extend(["--json-schema", json.dumps(schema)])
        env = {**os.environ, "CLAUDE_CONFIG_DIR": str(Path(settings["claude_config_dir"]).expanduser())}
        message = {"type": "user", "message": {"role": "user", "content": [
            *[{"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                           "data": base64.b64encode(source.read_bytes()).decode()}}
              for source in (*examples, image)],
            {"type": "text", "text": prompt}]}}
        raw = capture_process(argv, workdir, env=env, input_text=json.dumps(message) + "\n")
        result = None
        for event in json_events(raw.text):
            if event.get("type") == "system" and event.get("subtype") == "init":
                raw.meta["init_tools"] = event.get("tools", [])
            if event.get("type") == "assistant":
                for block in event.get("message", {}).get("content", []):
                    if block.get("type") == "tool_use":
                        raw.tool_events.append(block)
            if event.get("type") == "result":
                result = event
        raw.tool_used = bool(raw.tool_events)
        if result is not None:
            structured = result.get("structured_output")
            raw.text = json.dumps(structured) if isinstance(structured, dict) else str(result.get("result", ""))
            if result.get("is_error"):
                raw.error = raw.error or raw.text or result.get("subtype", "Claude error")
        else:
            raw.text = ""
            raw.error = raw.error or "Missing Claude result event"
        return raw
