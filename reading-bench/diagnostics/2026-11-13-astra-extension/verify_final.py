"""Audit the completed extension without making model calls or editing old results."""

from collections import Counter
from datetime import datetime, UTC
import json
from pathlib import Path
import re
import subprocess
import sys

import parallel

ext, engine, common, HERE = parallel.ext, parallel.engine, parallel.common, parallel.HERE


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def main():
    status = ext.read('status.json')
    assert status['status'] == 'complete', 'Final audit requires a completed comparison'
    assert (HERE / 'logs/parallel-exit-code.txt').read_text().strip() == '0'
    parallel.verify()
    manifest = ext.read('parallel-frozen.json')
    assert common.digest(HERE / 'frozen.json') == manifest['original_frozen_manifest_sha256']
    for path, expected in ext.read('input_hashes.json').items():
        assert common.digest(path) == expected, path

    # Use a fresh process so the original runner retains its original directory.
    original_check = subprocess.run(
        [sys.executable, '-c', 'import runner; runner.verify_freeze(); print("Original freeze verified")'],
        cwd=ext.ORIGINAL, capture_output=True, text=True, check=True)
    assert original_check.stdout.strip() == 'Original freeze verified'

    jobs = ext.read('jobs.json')
    all_jobs = jobs['mechanics'] + jobs['repeats']
    by_job = {row['job_id']: row for row in all_jobs}
    records = common.read_jsonl(HERE / 'runs/astra/records.jsonl')
    by_record = {row['job_id']: row for row in records}
    assert len(records) == len(by_record) == len(by_job) == 413
    assert set(by_record) == set(by_job)
    assert all(row['valid'] and not row['error'] and not row['tool_used'] for row in records)
    assert ext.assess([by_record[job['job_id']] for job in jobs['mechanics']]) == ext.read('results/mechanics.json')

    ledger = common.read_jsonl(HERE / 'runs/astra/attempts.jsonl')
    starts = [row for row in ledger if row['event'] == 'started']
    finishes = [row for row in ledger if row['event'] == 'finished']
    start_by_id = {row['attempt_id']: row for row in starts}
    finish_by_id = {row['attempt_id']: row for row in finishes}
    assert len(starts) == len(start_by_id) == len(finishes) == len(finish_by_id) <= 480
    assert set(start_by_id) == set(finish_by_id)
    assert [row['job_id'] for row in starts if row['attempt_kind'] == 'initial'] == [row['job_id'] for row in all_jobs]
    used = [attempt_id for row in records for attempt_id in row['attempt_ids']]
    assert Counter(used) == Counter({attempt_id: 1 for attempt_id in start_by_id})

    active, peak, parallel_count = {}, 0, 0
    for row in ledger:
        if row['event'] == 'started':
            job = by_job[row['job_id']]
            block = (job['item_id'], job['repeat'])
            assert not active or set(active.values()) == {block}
            active[row['attempt_id']] = block
            peak = max(peak, len(active))
            assert len(active) <= 2
            assert row['model'] == 'gpt-6-astra'
            assert row['settings'] == ext.read('model_settings.json')['astra']['settings']
            assert row['schema'] == job['schema']
            assert row['images_in_order'] == [*job['attachments'], job['target']]
            assert row['input_sha256'] == job['input_sha256']
            if row['attempt_kind'] in {'initial', 'transport_retry'}:
                assert row['prompt'] == job['prompt']
            else:
                assert row['attempt_kind'] == 'format_repair'
                previous = finish_by_id[row['retry_of']]
                assert row['prompt'] == job['prompt'] + '\nPrevious reply:\n' + previous['raw_output'] + '\n' + engine.REPAIR_MESSAGE
            if row.get('execution_mode'):
                assert row['block'] == {'item_id': job['item_id'], 'repeat': job['repeat']}
                parallel_count += 1
            else:
                assert len(active) == 1
        elif row['event'] == 'finished':
            assert row['attempt_id'] in active
            for key, value in start_by_id[row['attempt_id']].items():
                if key != 'event':
                    assert row[key] == value
            assert not row['error'] and not row['tool_used']
            assert row.get('returned_model_identity') in {None, 'gpt-6-astra'}
            assert row.get('returned_reasoning_effort') in {None, 'xhigh'}
            del active[row['attempt_id']]
        else:
            assert row['event'] == 'wait'
    assert not active and peak == 2

    for record in records:
        job = by_job[record['job_id']]
        for key, value in job.items():
            if key not in {'prompt', 'schema'}:
                assert record[key] == value
        raw = finish_by_id[record['attempt_ids'][-1]]['raw_output']
        if job.get('qa_kind') == 'grid':
            answer = engine.first_json_object(raw)
            assert engine.Draft202012Validator(job['schema']).is_valid(answer)
            assert record['answer'] == answer
            assert record['correct'] == (answer['cell'] == job['expected_cell'])
        else:
            parsed = engine.parse_answer(raw, job['schema'])
            assert parsed.valid
            assert record['answer'] == parsed.answer.model_dump()
            assert record['violations'] == parsed.violations
    recovered = [row['job_id'] for row in records if row.get('recovered_from_durable_outcome_at_switch')]
    assert recovered == ext.read('serial-boundary.json')['logical_records_recovered_from_durable_valid_outcomes']

    scored = [by_record[job['job_id']] for job in jobs['repeats']]
    expanded = engine.expand(scored)
    assert Counter(row['condition_id'] for row in expanded) == {'baseline': 198, 'candidate': 198}
    assert sum(len(row['conditions']) > 1 for row in scored) == 9
    saved = canonical(ext.read('results/comparison.json'))
    for _ in range(2):
        assert canonical(ext.promotion(ext.make_frame(expanded))) == saved
    hashes = []
    for _ in range(2):
        parallel.report()
        hashes.append(common.digest(HERE / 'astra-results.md'))
    assert hashes[0] == hashes[1]
    report = (HERE / 'astra-results.md').read_text()
    local_links = re.findall(r'\]\(([^)]+)\)', report)
    for link in local_links:
        if '://' not in link:
            assert (HERE / link.split('#')[0]).exists(), link
    parallel.verify()

    first = datetime.fromisoformat(starts[0]['started_at'])
    last = datetime.fromisoformat(max(row['finished_at'] for row in finishes))
    verification = ext.read('verification.json')
    verification.update(
        checked_at=datetime.now(UTC).isoformat(), phase='complete',
        new_model_calls=len(starts), durable_outcomes=len(finishes),
        mechanical_calls=26, unique_scored_requests=len(scored),
        logical_condition_records=len(expanded), valid_logical_records=len(expanded),
        serial_actual_calls=len(starts) - parallel_count, parallel_actual_calls=parallel_count,
        maximum_observed_concurrency=peak, frozen_start_order_verified=True,
        target_block_isolation_verified=True, all_raw_answers_reparsed=True,
        service_errors=sum(bool(row['error']) for row in finishes),
        forbidden_tool_events=sum(bool(row['tool_used']) for row in finishes),
        retries=sum(row['attempt_kind'] != 'initial' for row in starts),
        wait_seconds=sum(row.get('wait_s', 0) for row in ledger),
        returned_model_identity_count=sum(bool(row.get('returned_model_identity')) for row in finishes),
        requested_model='gpt-6-astra', requested_reasoning_effort='xhigh',
        run_first_call_at=first.isoformat(), run_last_outcome_at=last.isoformat(),
        wall_seconds_first_call_to_last_outcome=(last-first).total_seconds(),
        parallel_exit_code=0, shared_fallback_requests=9,
        original_freeze_verified_in_fresh_process=True,
        numerical_recomputations_identical=2, report_generations_identical=2,
        report_sha256=hashes[0], local_report_links_verified=len(local_links),
        serial_byte_prefixes_unchanged=True, original_manifest_unchanged=True,
        all_frozen_extension_files_verified=True, protocol_locks_verified=['protocol_1', 'protocol_2'],
        joint_conditions_met=status['joint_conditions_met'], failed_conditions=status['failed_conditions'],
        final_audit_script_sha256=common.digest(Path(__file__)))
    common.write_json(HERE / 'verification.json', verification)
    print(json.dumps(verification, indent=2))


if __name__ == '__main__':
    main()
