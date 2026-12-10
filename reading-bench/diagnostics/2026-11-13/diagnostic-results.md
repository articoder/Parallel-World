Reading Bench exploratory diagnostic, 13 November 2026

The completed diagnostic found a small localisation benefit from fixed local contrast enhancement, but it did not meet the agreed conditions for extending the experiment to Astra and Hydrogen. In three fresh repeats, the original prompt with enhanced images improved the score beyond position by 0.0073, below the required 0.010. Background selections fell from 22/24 to 21/24, but the improvement came from only 1 of four background windows; at least two were required. Hit on the 14 images reported as visible rose from 61.9% to 76.2%, averaged across repeats. This is a useful exploratory signal, but it does not justify replacing the existing reader configuration or starting the conditional model extensions. See [the complete three-repeat comparison](results/sol_repeats.json).

None of the five alternative prompts preserved the original prompt’s hit rate on visible items in the single-repeat screening. Several reduced background selection, so the observed trade-off was fewer background selections alongside more missed visible items. RGB context also reduced background selection in its screening stage, but its localisation score fell. Adding four enlarged quadrants did not help under the fixed screening rule. The separate CNN comparison did not support replacing its centre crop with whole-cell resizing. The authorised search has therefore ended without a replacement configuration.

This diagnostic uses the existing 66 items as known development material. It aims to improve localisation and reduce selection on background images, with workshop explanation as a secondary purpose. It provides no independent test of archaeological detection or generalisation. The earlier v1, v2 and v3 results and reports remain separate historical records.

AI review covered 50 images: 39 previously used example sources, three further images reported as visible, and eight background images. 7 sources met the fixed positive example rule and 43 supported a concrete modern-object explanation. After excluding the target feature, overlapping windows and different image types, 15 of 66 targets can receive a positive example and 55 can receive a modern distractor example. Unavailable examples use the specified fallback. A modern example teaches only the named visible object; it does not certify archaeological absence in that window. The seven positive images come from only three features, numbered 5, 6 and 8 in the source inventory. They are not seven independent archaeological instances.

The review was performed by Codex on Jiajie’s instruction. The reviewer had access to feature summaries, strict keys and reported visibility. This was neither a blind review nor independent human validation. Several hillshade and index images reported as visible were unsuitable as teaching positives because the mapped pattern could not be separated confidently from display texture or intersecting surface features. The original visibility and archaeological keys were not relabelled. See [the individual review records](example_review.jsonl) and [the target-to-example mapping](examples.json).

All 66 scored images and 2 development images were reconstructed exactly from the existing source windows, shifts and display stretch. Their grid renderings also matched exactly. The input check found 1,498 protected files unchanged. Valid black pixels are distinguished from missing coverage through the source alpha mask. The representative comparison shows that contrast limited adaptive histogram equalisation, or CLAHE, can also strengthen grass texture; perceived clarity is not evidence of better localisation. See [the input audit](input_audit.json) and [the representative-image manifest](representative.json).

After Jiajie approved the representative comparison, all inputs were generated and frozen before model scoring. Local contrast used CLAHE with clipLimit 2.0 and an 8 by 8 tile grid, applied to the RGB lightness channel or greyscale content before redrawing the grid. It applied to 63 of 66 scored targets. The other three retained their original images. RGB context was available for 25 targets, with the same date and ground window and 100% coverage. All targets had the same four quadrants available, with global grid coordinates retained. Unavailable treatments used their frozen original-image fallback.

Sol prompt screening: no candidate met the screening rule.

| Condition | Valid / expected | Score beyond position | Background selection | Hit on visible items |
|---|---:|---:|---:|---:|
| Positive and modern examples | 66 / 66 | 0.063 | 0.625 | 0.500 |
| Conservative layer metadata | 66 / 66 | 0.042 | 0.500 | 0.429 |
| Modern explanation check | 66 / 66 | 0.063 | 0.500 | 0.429 |
| Visible observation | 66 / 66 | 0.034 | 0.875 | 0.643 |
| Original prompt | 66 / 66 | 0.022 | 0.875 | 0.714 |
| Eligible positive example | 66 / 66 | 0.068 | 0.500 | 0.500 |

Among the 55 items that actually received the relevant example, Positive and modern examples changed the score beyond position by +0.006 relative to Eligible positive example. This subgroup describes example exposure. Candidate selection uses the complete set of items.

Among the 15 items that actually received the relevant example, Eligible positive example changed the score beyond position by +0.034 relative to Modern explanation check. This subgroup describes example exposure. Candidate selection uses the complete set of items.

Sol image screening: the fixed rule selected Mild local contrast.

| Condition | Valid / expected | Score beyond position | Background selection | Hit on visible items |
|---|---:|---:|---:|---:|
| RGB for the same window | 66 / 66 | 0.034 | 0.375 | 0.643 |
| Mild local contrast | 66 / 66 | 0.049 | 0.875 | 0.714 |
| Original image | 66 / 66 | 0.043 | 0.875 | 0.643 |
| Full target and four quadrants | 66 / 66 | 0.012 | 1.000 | 0.500 |

Sol fresh comparison with three repeats: two continuation conditions failed. The localisation gain was below 0.010, and fewer than two background windows improved. All 198 planned records per condition were valid. The selected candidate retained the original prompt and changed only eligible target images with the fixed CLAHE settings.
The score beyond position changed by +0.007, with a descriptive interval from resampling features of [-0.027, 0.046]. Background selection fell by 4.17 percentage points, and hit on visible items changed by +14.29 percentage points.

| Condition | Valid / expected | Score beyond position | Background selection | Hit on visible items |
|---|---:|---:|---:|---:|
| Fresh original reference | 198 / 198 | 0.034 | 0.917 | 0.619 |
| Original prompt with mild local contrast | 198 / 198 | 0.042 | 0.875 | 0.762 |

The localisation changes in repeats one, two and three were +0.0071, +0.0153, -0.0006. Thus two repeats improved. 9 of ten checks that omitted one feature also remained positive, which passed the registered stability requirement. Omitting feature 8 changed the difference to -0.0083, showing that the positive overall mean depends on that feature in this diagnostic. The position reference stayed fixed in every omission check. The machine-readable comparison retains all four background-window changes, all ten feature contributions, the three visibility groups and the layer summaries.

The following retained failures are the first two background selections and first two missed visible items in item order from the candidate’s first repeat. They illustrate remaining errors; they were not selected to change the candidate or the interpretation rules.

Background selection example, [item_017](/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13/variants/item_017/contrast.png), first repeat: selected cells C3, D3. The retained description was: A broken, roughly horizontal band of darker grass crosses C3. A fainter trace appears to bend across D3 and may continue the same band.

Background selection example, [item_023](/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13/variants/item_023/contrast.png), first repeat: selected cells C2, C1. The retained description was: In C2, a pale arc partly encloses a darker oval area near the right edge of the cell. In C1, a narrow dark line runs diagonally upward to the right and fades into the mottled grass.

Missed visible item, [item_002](/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13/variants/item_002/contrast.png), first repeat: selected cells B1, C4. The retained description was: In the lower half of B1, a pale arc partly surrounds a darker interior. Near the top of C4, a compact, roughly circular dark spot has a pale rim.

Missed visible item, [item_025](/Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench/data/items/v2/item_025.png), first repeat: selected cells B4, C2, B3. The retained description was: Two faint edges in B4 appear to join in a rounded U, with a diagonal trace extending into B3. C2 contains two closely spaced diagonal traces.

The independent ConvNeXt input check changed the score beyond position by -0.029 when the complete cell was resized to 224 instead of using the original centre crop. Weights, normalisation, the minimum of one other reference feature and the prototype threshold were held fixed. Items with no eligible prototype remained abstentions: 22 in each condition. The descriptive interval for the localisation difference was [-0.083, 0.030]. Background selection remained 50%, while hit on visible items rose from 0/14 to 1/14. These mixed results do not support a preprocessing replacement. See [the CNN comparison](results/cnn.json).

| Condition | Valid / expected | Score beyond position | Background selection | Hit on visible items |
|---|---:|---:|---:|---:|
| Original centre crop | 66 / 66 | 0.082 | 0.500 | 0.000 |
| Whole cell resized to 224 | 66 / 66 | 0.053 | 0.500 | 0.071 |

Execution completed normally on 13 November 2026 after approximately 6 hours 23 minutes in the authorised screen session. Sol made 967 actual calls: 26 mechanical checks and 941 unique scored requests, representing 1,056 planned condition records after sharing identical requests within the same stage, target and repeat. All completed calls were valid, with 0 service errors, 0 retries or format repairs, and no forbidden tool events. Astra and Hydrogen were not called because Sol did not pass the joint continuation rule. The independent CNN check produced 132 predictions.

Recorded model execution:

| Model | Actual calls | Tool events that stopped execution |
|---|---:|---:|
| GPT-6.1-Sol, xhigh | 967 | 0 |

Every attempt retains the full prompt, attachment order, input hashes, CLI version and response. Requested model and reasoning settings are recorded. The Codex JSON event stream exposed a returned server model identity for 0 of 967 completed calls. The model and xhigh setting were supplied in the recorded CLI request; the record does not independently verify an unreported server identity.

The primary score is the original v3 lift against strict reference cells, beyond preference for cell positions, with abstentions scored as zero and features weighted equally. The new entry point reproduced the saved values for all 13 historical readers, without writing old results. Hit on visible items weights each of the 14 images reported as visible equally. Background selection is a proxy over eight images from four windows, not a verified false positive rate. Repeated calls do not create new independent windows. Feature windows also overlap, so resampling intervals are descriptive and support no superiority claim.

The approved continuation rule requires a localisation gain of at least 0.010, at least one fewer answer selecting background cells out of 24 calls, improvements in at least two background windows, no fall in hit on visible items, positive localisation changes in two of three repeats and in eight of ten checks that omit one feature. The omission check holds the original position reference fixed. A failed final comparison ends the search without trying another runner-up.

This is local exploratory work awaiting Jiajie’s review. It does not establish partner acceptance, authorise external image use or replace the historical D07 and D10 results. The governing decisions are in [the approved diagnostic plan](../../PLAN-DIAGNOSTIC.md). The [final verification record](verification.json) records historical file hashes, both protocol locks, input and call audits, numerical reproduction and deterministic report generation. All candidates, including those that did not pass screening, remain in [the prompt results](results/sol_prompts.json) and [the image results](results/sol_images.json). This final prose is assembled by finalise_report.py from the frozen report generator and saved results; the experiment’s frozen files remain unchanged.
