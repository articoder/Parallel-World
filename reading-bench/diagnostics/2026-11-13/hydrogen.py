"""Diagnostic-only Hydrogen input loading, restricted to named attachments."""

import json
from pathlib import Path
import tempfile

from readbench.readers.agy_cli import _structured_finish
from readbench.readers.base import capture_process, cli_version, json_events


def inspect_events(raw, paths, schema, workdir, model):
    events = json_events(raw.text)
    result = next((e['result'] for e in reversed(events) if e.get('event') == 'result'), None)
    init = next((e['init'] for e in events if e.get('event') == 'init'), {})
    raw.meta['model'] = init.get('model')
    raw.meta['reasoning_effort'] = init.get('effort') or init.get('reasoning_effort')
    allowed = [Path(p).resolve() for p in paths]
    seen = []
    for event in events:
        step = event.get('step_update', {})
        if event.get('event') != 'step_update' or step.get('step_type') != 'tool':
            continue
        if _structured_finish(step, result, schema):
            raw.meta.setdefault('structured_output_events', []).append(step)
            continue
        raw.tool_events.append(step)
        value = step.get('tool_info', {}).get('parameters', {}).get('Path')
        path = (workdir / value).resolve() if isinstance(value, str) else None
        if step.get('tool_name') != 'read_file' or path not in allowed:
            raw.tool_used = True
        elif step.get('state') == 'DONE' and not step.get('tool_info', {}).get('error') and path not in seen:
            seen.append(path)
    raw.meta['loaded_images'] = [str(p) for p in seen]
    if init.get('model') != model:
        raw.error = raw.error or 'Hydrogen returned an absent or unexpected model identity'
    if seen != allowed:
        raw.error = raw.error or 'Hydrogen did not load every attachment in the declared order'
    if result is None:
        raw.text = ''
        raw.error = raw.error or 'Missing Hydrogen result event'
    else:
        raw.text = result.get('response', '')
        if result.get('status') != 'SUCCESS':
            raw.error = raw.error or 'Hydrogen did not return SUCCESS'
    return raw


class HydrogenReader:
    def __init__(self, spec):
        self.spec, self.id = spec, spec.id

    def version(self):
        return cli_version('agy')

    def read(self, image, prompt, schema, workdir, examples=()):
        paths = [*examples, image]
        transport = ('Input loading: read only the following supplied image files, in this order, '
                     'using read_file. Do not run commands, list directories or read any other file. '
                     'The last image is the target. After loading these images, follow the task below.\n' +
                     '\n'.join(p.name for p in paths) + '\n\n')
        with tempfile.TemporaryDirectory(prefix='rb_schema_') as directory:
            schema_path = Path(directory) / 'schema.json'
            schema_path.write_text(json.dumps(schema))
            argv = ['agy', '--model', self.spec.model, '--effort', 'xhigh', '--sandbox',
                    '--output-format', 'stream-json', '--print-timeout', '600s',
                    '--json-schema', str(schema_path), '-p=' + transport + prompt]
            raw = capture_process(argv, workdir, timeout=660)
            raw.meta['transport_prompt'] = transport + prompt
            return inspect_events(raw, paths, schema, workdir, self.spec.model)
