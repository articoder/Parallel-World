"""Execute the approved stages and stop at the registered decision boundaries."""

import argparse
from datetime import datetime, UTC
import fcntl
import json
from pathlib import Path
import traceback

from candidates import PROMPTS, PRESENTATIONS
from common import HERE, read_jsonl, verify_protected, write_json
from mechanics import assess, jobs_for
from runner import Runner, costs, expand, schedule, verify_freeze
from scoring import example_subsets, make_frame, promotion, screen


def state(status, **kwargs):
    write_json(HERE / 'status.json', {'status': status, 'updated_at': datetime.now(UTC).isoformat(), **kwargs})


def run_stage(runner, stage, requests, conditions, repeats):
    jobs = schedule(runner.model, stage, requests, conditions, repeats)
    path = HERE / 'schedules' / f'{runner.model}_{stage}.json'
    if path.exists():
        if json.loads(path.read_text()) != jobs:
            raise RuntimeError('Saved execution schedule differs from the fixed requests')
    else:
        write_json(path, jobs)
    state('running', model=runner.model, stage=stage, unique_jobs=len(jobs), logical_jobs=66*len(conditions)*repeats)
    records = runner.stage(jobs)
    return make_frame(expand(records))


def mechanics(runner):
    state('running', model=runner.model, stage='mechanics')
    records = runner.stage(jobs_for(runner.model))
    result = assess(records)
    write_json(HERE / 'results' / f'{runner.model}_mechanics.json', result)
    if not result['passed']:
        raise RuntimeError('Mechanical checks did not pass; no scored calls for this model')


def execute():
    verify_freeze()
    all_requests = json.loads((HERE / 'requests.json').read_text())

    def subset(condition, presentation):
        return [r for r in all_requests if r['condition'] == condition and r['presentation'] == presentation]

    sol = Runner('sol')
    mechanics(sol)
    requests = {condition: subset(condition, 'original') for condition in PROMPTS}
    frame = run_stage(sol, 'prompts', requests, PROMPTS, 1)
    prompts = screen(frame, 'original', PROMPTS, costs(requests))
    prompts['actual_example_subsets'] = example_subsets(frame, requests)
    write_json(HERE / 'results/sol_prompts.json', prompts)
    # An incomplete baseline cannot support a paired selection at this stage.
    if not prompts['summaries']['original']['complete']:
        state('stopped', stage='prompts', reason='Incomplete contemporaneous baseline')
        return
    selected_prompt = prompts['winner'] or 'original'
    requests = {view: subset(selected_prompt, view) for view in PRESENTATIONS}
    frame = run_stage(sol, 'images', requests, PRESENTATIONS, 1)
    images = screen(frame, 'original', PRESENTATIONS, costs(requests))
    images['selected_prompt'] = selected_prompt
    write_json(HERE / 'results/sol_images.json', images)
    if not images['summaries']['original']['complete']:
        state('stopped', stage='images', reason='Incomplete contemporaneous baseline')
        return
    selected_view = images['winner'] or 'original'
    if prompts['winner'] is None and images['winner'] is None:
        state('complete', reason='No fixed prompt or image candidate met the screening conditions', expanded_models=[])
        return
    selection = {'prompt': selected_prompt, 'presentation': selected_view,
                 'prompt_screen_winner': prompts['winner'], 'image_screen_winner': images['winner']}
    write_json(HERE / 'selection.json', selection)
    requests = {'baseline': subset('original', 'original'), 'candidate': subset(selected_prompt, selected_view)}
    frame = run_stage(sol, 'repeats', requests, ['baseline', 'candidate'], 3)
    result = promotion(frame)
    write_json(HERE / 'results/sol_repeats.json', result)
    if not result['passed']:
        state('complete', reason='Sol did not meet the fixed promotion conditions', failed=result['failed'], expanded_models=[])
        return
    expanded = []
    for model in ['astra', 'hydrogen']:
        reader = Runner(model)
        mechanics(reader)
        frame = run_stage(reader, 'repeats', requests, ['baseline', 'candidate'], 3)
        result = promotion(frame)
        write_json(HERE / 'results' / f'{model}_repeats.json', result)
        expanded.append(model)
        if not result['passed']:
            state('complete', reason=f'{model.title()} did not meet the fixed promotion conditions',
                  failed=result['failed'], expanded_models=expanded)
            return
    state('complete', reason='All three models met the fixed exploratory conditions', expanded_models=expanded)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.parse_args()
    # The advisory lock prevents concurrent diagnostic runners and survives neither
    # a process exit nor a reboot. Historical runs are checked at launch by the agent.
    with (HERE / 'execution.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit('Another diagnostic runner is active')
        try:
            execute()
            verify_protected()
        except Exception as exc:
            state('halted', reason=str(exc), traceback=traceback.format_exc())
            raise
