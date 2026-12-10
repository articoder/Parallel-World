"""Stop the serial coordinator only at a durable boundary with no child call."""

import argparse
from datetime import datetime, UTC
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import time
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from readbench.answer import parse_answer
from readbench.runner import append_record


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def switch(pid):
    here = Path(__file__).resolve().parent
    command = subprocess.run(['ps', '-p', str(pid), '-o', 'command='], capture_output=True, text=True).stdout
    if 'python' not in command or '2026-11-21-astra62-max/experiment.py run' not in command:
        raise RuntimeError('PID is not the authorised serial GPT-6.2-Astra Max coordinator')
    destination = here / 'serial-boundary.json'
    if destination.exists():
        raise RuntimeError('A saved switch boundary already exists')
    record_path = here / 'runs/astra62_max/records.jsonl'
    attempt_path = here / 'runs/astra62_max/attempts.jsonl'
    descriptors = [os.open(path, os.O_RDONLY) for path in [record_path, attempt_path]]
    watcher = select.kqueue()
    watcher.control([select.kevent(fd, filter=select.KQ_FILTER_VNODE,
                    flags=select.KQ_EV_ADD | select.KQ_EV_CLEAR, fflags=select.KQ_NOTE_WRITE)
                     for fd in descriptors], 0, 0)
    jobs = {job['job_id']: job for group in json.loads((here / 'jobs.json').read_text()).values() for job in group}
    deadline = time.monotonic() + 600
    sizes = (record_path.stat().st_size, attempt_path.stat().st_size)
    suspended = False
    try:
        while time.monotonic() < deadline:
            current_sizes = (record_path.stat().st_size, attempt_path.stat().st_size)
            if current_sizes == sizes:
                time.sleep(.0002)
                continue
            sizes = current_sizes
            os.kill(pid, signal.SIGSTOP)
            suspended = True
            # The stop is temporary unless every persisted call has an outcome
            # and a complete logical record, and no CLI child remains.
            time.sleep(.005)
            try:
                attempts, records = rows(attempt_path), rows(record_path)
                starts = {row['attempt_id'] for row in attempts if row['event'] == 'started'}
                finishes = {row['attempt_id'] for row in attempts if row['event'] == 'finished'}
                recorded = {aid for row in records for aid in row['attempt_ids']}
                child_ids = subprocess.run(['pgrep', '-P', str(pid)], capture_output=True, text=True).stdout.split()
                children, keep_awake = [], []
                for child_id in child_ids:
                    child_command = subprocess.run(['ps', '-p', child_id, '-o', 'comm='],
                                                   capture_output=True, text=True).stdout.strip()
                    if child_command == '/usr/bin/caffeinate':
                        keep_awake.append(int(child_id))
                    elif child_command:
                        children.append({'pid': int(child_id), 'command': child_command})
                quiescent = starts == finishes and recorded <= finishes and not children
                recovered = []
                if quiescent:
                    finished_rows = [row for row in attempts if row['event'] == 'finished']
                    missing_jobs = {row['job_id'] for row in finished_rows if row['attempt_id'] not in recorded}
                    for job_id in missing_jobs:
                        outcomes = [row for row in finished_rows if row['job_id'] == job_id]
                        last = outcomes[-1]
                        job = jobs[job_id]
                        if (job['stage'] != 'repeats' or last.get('error') or last.get('tool_used')
                                or last.get('returned_model_identity') not in [None, 'gpt-6.2-astra']
                                or last.get('returned_reasoning_effort') not in [None, 'max']):
                            quiescent = False
                            break
                        parsed = parse_answer(last['raw_output'], job['schema'])
                        if not parsed.valid:
                            quiescent = False
                            break
                        recovered.append({**{key: value for key, value in job.items() if key not in {'schema', 'prompt'}},
                            'run_id': str(uuid.uuid4()), 'model': 'astra62_max', 'finished_at': last['finished_at'],
                            'answer': parsed.answer.model_dump(), 'valid': True, 'violations': parsed.violations,
                            'error': None, 'tool_used': False, 'attempt_ids': [row['attempt_id'] for row in outcomes],
                            'latency_s': sum(row['latency_s'] for row in outcomes),
                            'recovered_from_durable_outcome_at_switch': True})
            except (json.JSONDecodeError, KeyError):
                quiescent = False
            if not quiescent:
                os.kill(pid, signal.SIGCONT)
                suspended = False
                continue
            for record in recovered:
                append_record(record_path, record)
                records.append(record)
            recorded = {aid for row in records for aid in row['attempt_ids']}
            assert starts == finishes == recorded
            for path in [attempt_path, record_path]:
                with path.open('rb') as stream:
                    os.fsync(stream.fileno())
            boundary = {'captured_at': datetime.now(UTC).isoformat(), 'serial_pid': pid,
                        'serial_command': command.strip(), 'started': len(starts),
                        'finished': len(finishes), 'logical_records': len(records),
                        'last_record': {key: records[-1][key] for key in
                                        ['job_id', 'item_id', 'repeat', 'conditions', 'stage', 'finished_at']},
                        'state_before_switch': json.loads((here / 'status.json').read_text()),
                        'no_cli_child_process': True, 'keep_awake_child_pids': keep_awake,
                        'all_attempts_have_durable_outcomes_and_records': True,
                        'attempt_file_bytes': attempt_path.stat().st_size,
                        'record_file_bytes': record_path.stat().st_size}
            boundary['logical_records_recovered_from_durable_valid_outcomes'] = [row['job_id'] for row in recovered]
            destination.write_text(json.dumps(boundary, indent=2) + '\n')
            os.kill(pid, signal.SIGTERM)
            os.kill(pid, signal.SIGCONT)
            suspended = False
            time.sleep(.2)
            assert len(rows(attempt_path)) == len(attempts), 'Serial coordinator launched another attempt'
            print(json.dumps(boundary), flush=True)
            return
        raise RuntimeError('No durable idle boundary found within ten minutes; serial execution was left running')
    finally:
        if suspended:
            os.kill(pid, signal.SIGCONT)
        watcher.close()
        for fd in descriptors:
            os.close(fd)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pid', required=True, type=int)
    switch(parser.parse_args().pid)
