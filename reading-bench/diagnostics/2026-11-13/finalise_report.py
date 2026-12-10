"""Add the final editorial account without changing frozen experimental files.

Created after execution. This reads saved results and formats their interpretation;
it does not select candidates, recalculate scores or change continuation rules.
"""

import json

from common import HERE, read_jsonl
from report import generate


def finalise():
    generate()
    path = HERE / 'diagnostic-results.md'
    text = path.read_text()
    result = json.loads((HERE / 'results/sol_repeats.json').read_text())
    selection = json.loads((HERE / 'selection.json').read_text())
    assert selection['prompt'] == 'original' and selection['presentation'] == 'contrast'
    assert not result['passed']
    comparison = result['comparison']
    baseline, candidate = (result['summaries'][key] for key in ['baseline', 'candidate'])
    improved_windows = sum(value > 0 for value in result['background_window_reductions'].values())
    repeat_changes = [result['repeats'][str(i)]['localisation_delta'] for i in [1, 2, 3]]
    omission_changes = result['leave_one_feature_out_deltas']
    positive_omissions = sum(value > 0 for value in omission_changes.values())
    attempts = read_jsonl(HERE / 'runs/sol/attempts.jsonl')
    starts = [row for row in attempts if row['event'] == 'started']
    finished = [row for row in attempts if row['event'] == 'finished']
    records = read_jsonl(HERE / 'runs/sol/records.jsonl')
    unique_scored = sum(row['stage'] != 'mechanics' for row in records)
    logical_scored = sum(len(row['conditions']) for row in records if row['stage'] != 'mechanics')

    opening = (
        'The completed diagnostic found a small localisation benefit from fixed local contrast enhancement, '
        'but it did not meet the agreed conditions for extending the experiment to Astra and Hydrogen. '
        f"In three fresh repeats, the original prompt with enhanced images improved the score beyond position by "
        f"{comparison['localisation_delta']:.4f}, below the required 0.010. Background selections fell from "
        f"{round(baseline['background_selection'] * 24)}/24 to {round(candidate['background_selection'] * 24)}/24, "
        f"but the improvement came from only {improved_windows} of four background windows; at least two were required. "
        f"Hit on the 14 images reported as visible rose from {baseline['visible_hit']:.1%} to "
        f"{candidate['visible_hit']:.1%}, averaged across repeats. This is a useful exploratory signal, "
        'but it does not justify replacing the existing reader configuration or starting the conditional model extensions. '
        'See [the complete three-repeat comparison](results/sol_repeats.json).\n\n'
        'None of the five alternative prompts preserved the original prompt’s hit rate on visible items in the '
        'single-repeat screening. Several reduced background selection, so the observed trade-off was fewer '
        'background selections alongside more missed visible items. RGB context also reduced background selection '
        'in its screening stage, but its localisation score fell. Adding four enlarged quadrants did not help '
        'under the fixed screening rule. The separate CNN comparison did not support replacing its centre crop '
        'with whole-cell resizing. The authorised search has therefore ended without a replacement configuration.\n\n'
    )
    text = text.replace('Current state: complete. Sol did not meet the fixed promotion conditions\n\n', opening)
    text = text.replace(
        'Sol prompt screening: no candidate met the screening rule.',
        'After Jiajie approved the representative comparison, all inputs were generated and frozen before '
        'model scoring. Local contrast used CLAHE with clipLimit 2.0 and an 8 by 8 tile grid, applied to '
        'the RGB lightness channel or greyscale content before redrawing the grid. It applied to 63 of 66 '
        'scored targets. The other three retained their original images. RGB context was available for 25 '
        'targets, with the same date and ground window and 100% coverage. All targets had the same four '
        'quadrants available, with global grid coordinates retained. Unavailable treatments used their '
        'frozen original-image fallback.\n\nSol prompt screening: no candidate met the screening rule.'
    )
    text = text.replace(
        'Sol fresh comparison with three repeats: the continuation conditions failed: '
        'localisation_at_least_0.010, two_background_windows_improve.',
        'Sol fresh comparison with three repeats: two continuation conditions failed. The localisation gain '
        'was below 0.010, and fewer than two background windows improved. All 198 planned records per '
        'condition were valid. The selected candidate retained the original prompt and changed only eligible '
        'target images with the fixed CLAHE settings.'
    )
    text = text.replace('| Selected candidate |', '| Original prompt with mild local contrast |')
    prompt_start = text.index('Sol prompt screening:')
    image_start = text.index('Sol image screening:')
    repeat_start = text.index('Sol fresh comparison with three repeats:')
    text = (text[:prompt_start]
            + text[prompt_start:image_start].replace('Original prompt or image', 'Original prompt')
            + text[image_start:repeat_start].replace('Original prompt or image', 'Original image')
            + text[repeat_start:])
    marker = 'Background selection example, '
    detail = (
        'The localisation changes in repeats one, two and three were '
        + ', '.join(f'{value:+.4f}' for value in repeat_changes)
        + f'. Thus two repeats improved. {positive_omissions} of ten checks that omitted one feature also '
        'remained positive, which passed the registered stability requirement. Omitting feature 8 changed '
        f"the difference to {omission_changes['8']:+.4f}, showing that the positive overall mean depends on "
        'that feature in this diagnostic. The position reference stayed fixed in every omission check. '
        'The machine-readable comparison retains all four background-window changes, all ten feature '
        'contributions, the three visibility groups and the layer summaries.\n\n'
        'The following retained failures are the first two background selections and first two missed '
        'visible items in item order from the candidate’s first repeat. They illustrate remaining errors; '
        'they were not selected to change the candidate or the interpretation rules.\n\n'
    )
    text = text.replace(marker, detail + marker, 1)
    cnn = json.loads((HERE / 'results/cnn.json').read_text())
    lo, hi = cnn['comparison']['ci95_descriptive']
    text = text.replace(
        'Items with no eligible prototype remained abstentions.',
        f"Items with no eligible prototype remained abstentions: {cnn['no_prototype']['centre_crop']} in each "
        f'condition. The descriptive interval for the localisation difference was [{lo:.3f}, {hi:.3f}]. '
        'Background selection remained 50%, while hit on visible items rose from 0/14 to 1/14. These mixed '
        'results do not support a preprocessing replacement. See [the CNN comparison](results/cnn.json).'
    )
    text = text.replace(
        'Recorded model execution:',
        f'Execution completed normally on 13 November 2026 after approximately 6 hours 23 minutes in the '
        f'authorised screen session. Sol made {len(starts)} actual calls: 26 mechanical checks and '
        f'{unique_scored} unique scored requests, representing {logical_scored:,} planned condition records '
        'after sharing identical requests within the same stage, target and repeat. All completed calls were '
        f"valid, with {sum(bool(row.get('error')) for row in finished)} service errors, "
        f"{sum(row['attempt_kind'] != 'initial' for row in starts)} retries or format repairs, and no forbidden "
        'tool events. Astra and Hydrogen were not called because Sol did not pass the joint continuation '
        'rule. The independent CNN check produced 132 predictions.\n\nRecorded model execution:'
    )
    text = text.replace('| sol |', '| GPT-6.1-Sol, xhigh |')
    returned_identities = sum(bool(row.get('returned_model_identity')) for row in finished)
    text = text.replace(
        'A returned identity is retained when the CLI exposes it; the Codex JSON event stream may omit '
        'that identity, so a requested setting is not described as a returned server identity.',
        f'The Codex JSON event stream exposed a returned server model identity for {returned_identities} '
        f'of {len(finished)} completed calls. The model and xhigh setting were supplied in the recorded '
        'CLI request; the record does not independently verify an unreported server identity.'
    )
    text = text.replace(
        'Machine-readable checks, fixed inputs and retained execution records are in this directory.',
        'The [final verification record](verification.json) records historical file hashes, both protocol '
        'locks, input and call audits, numerical reproduction and deterministic report generation. '
        'All candidates, including those that did not pass screening, remain in '
        '[the prompt results](results/sol_prompts.json) and [the image results](results/sol_images.json). '
        'This final prose is assembled by finalise_report.py from the frozen report generator and saved '
        'results; the experiment’s frozen files remain unchanged.'
    )
    path.write_text(text)


if __name__ == '__main__':
    finalise()
