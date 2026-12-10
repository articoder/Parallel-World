# Reading Bench version 3: plain-language summary of results

This note summarises the main locked benchmark (version 3, completed on 5 November 2026) and what it means for future drone survey collection and annotation. For the full team report including November follow-up checks and practical survey checklists, see [the technical results draft](../../report/technical-results-draft.md).

## What was tested

Version 3 tested two questions on the same 58 Whitehawk Camp feature images (covering 10 mapped features) and 8 background images used in version 2:

1. Does a longer guided prompt (adding site context, image-type notes, two non-overlapping examples from other features and stronger advice to abstain) improve feature localisation for three general AI assistants (GPT-6.1-Sol, Claude Opus 5.5 and GPT-6-Astra, all at Extra High)?
2. Do three newer pre-trained visual models (DINOv3 backbones) outperform the original ImageNet-22k ConvNeXt image-matching baseline?

All 1,584 replies from the 12 originally planned readers were valid and remain unchanged. Gemini 3.8 Flash (High reasoning, original prompt) was added on 6 November after the plan was locked as a supplementary partial run (`80` valid replies of `198` planned).

## Headline scores

Read **Score beyond favourite squares** alongside **Background false alarms**. Half of all mapped reference squares sit in the four central squares of the 4 by 4 grid, where picking those four squares blindly scores `0.188` (`+18.8` percentage points, 95% range `0.087` to `0.281`) above random. Our main score subtracts what each reader's chosen squares earn by coincidence on the other features and counts blank answers as zero.

| Reader | Raw score above random, uncorrected [95% range] | Score beyond favourite squares, blanks zero [95% range] | Position check p (answered runs) | Left feature blank | Background false alarms |
|---|---:|---:|---:|---:|---:|
| GPT-6.1-Sol, original prompt | `0.111 [-0.019, 0.233]` | `0.040 [-0.066, 0.136]` | `0.165` | `4.6%` | `87.5%` |
| GPT-6.1-Sol, guided prompt | `0.109 [-0.024, 0.240]` | `0.040 [-0.075, 0.155]` | `0.098` | `0.6%` | `87.5%` |
| Claude Opus 5.5, original prompt | `0.067 [-0.050, 0.175]` | `0.023 [-0.076, 0.114]` | `0.360` | `2.3%` | `95.8%` |
| Claude Opus 5.5, guided prompt | `0.078 [-0.056, 0.205]` | `0.039 [-0.074, 0.143]` | `0.218` | `2.3%` | `87.5%` |
| GPT-6-Astra, original prompt | `0.210 [0.050, 0.354]` | `0.075 [-0.066, 0.190]` | `0.103` | `9.2%` | `70.8%` |
| GPT-6-Astra, guided prompt | `0.206 [0.044, 0.351]` | `0.054 [-0.081, 0.173]` | `0.083` | `4.0%` | `79.2%` |
| ConvNeXt, at least 3 other features | `0.161 [0.052, 0.267]` | `0.063 [0.009, 0.126]` | `0.003` | `63.8%` | `12.5%` |
| ConvNeXt, at least 1 other feature | `0.125 [0.054, 0.199]` | `0.082 [0.034, 0.141]` | `0.013` | `43.1%` | `50.0%` |
| DINOv3 ConvNeXt-B | `0.175 [0.075, 0.277]` | `0.101 [0.026, 0.200]` | `0.008` | `43.1%` | `37.5%` |
| DINOv3 ViT-L, web | `0.138 [0.052, 0.230]` | `0.082 [0.007, 0.179]` | `0.025` | `34.5%` | `50.0%` |
| DINOv3 ViT-L, satellite | `0.188 [0.051, 0.331]` | `0.097 [0.022, 0.197]` | `0.004` | `53.4%` | `25.0%` |
| Simple brightness rule | `-0.143 [-0.188, -0.089]` | `-0.050 [-0.084, -0.022]` | `0.970` | `51.7%` | `50.0%` |
| Gemini 3.8 Flash, original prompt (added later; partial) | `0.093 [-0.054, 0.241]` | `0.032 [-0.119, 0.156]` | `0.436` | `26.8%` | `77.8%` |

Across the 12 originally planned readers, the strict multiple-test position threshold is `0.004167`. Original ConvNeXt (`p = 0.002900`) and satellite DINOv3 (`p = 0.003600`) passed this threshold on answered runs.

## Key findings and practical takeaways

**General AI assistants write grounded visual descriptions, with modern traces as the main error source.** An AI review (Codex, awaiting independent human verification) coded all 264 first-repeat descriptions across Sol, Opus, Astra and Gemini (66 each, including blank answers). Invented shapes were `0.0%` for Sol, Opus and Astra and `3.0%` for Gemini, and generic filler was `0.0%` for all four. Modern confusion (mistaking visible footpaths, tracks or fences for buried archaeology) occurred in `7.6%` of Astra replies, `24.2%` of Sol, `30.3%` of Gemini and `53.0%` of Opus. Simply noticing and ruling out a modern object did not count as confusion.

**Grid-position bias explains much of the raw accuracy, pointing to balanced window design.** Square B3 appears in 7 of the 10 mapped features (`0.512` raw lift for picking B3 alone; `0.279` for B3, C3 and B4). Each assistant's pooled square-picking habit correlated closely with its per-feature scores (`0.69` for Sol, `0.85` for Opus, `0.83` for Astra and `0.84` for partial Gemini), exposed clearly on Feature 4 near the upper-left corner. Randomising target placement in future benchmarks avoids this shortcut. See [the detailed exploratory checks](posthoc.md).

**Pre-trained vision models detect real visual cues in grass, while sparse specialist layers explain their silence on visible images.** Compared with one-reference ImageNet-22k ConvNeXt, the three DINOv3 models differed by `+0.019 [-0.050, 0.107]` (ConvNeXt-B), `+0.000 [-0.077, 0.092]` (web ViT-L) and `+0.015 [-0.083, 0.121]` (satellite ViT-L): all **no clear difference**. Relaxing the reference requirement from three features to one cut blank answers from `63.8%` to `43.1%` with a change of `+0.019 [-0.005, 0.049]`. Under the locked rule, **ImageNet-22k ConvNeXt is retained** for deliverable D07. Across 10 April colour windows, all five vision models beat AI-labelled random open-grass selection (for one-reference ConvNeXt, `+0.080 [0.031, 0.141]`). At the same time, one-reference ConvNeXt answered only once across the 14 report-visible images because individual specialist layers lacked enough non-overlapping companion features, and its average drew strongly on two December grass photos (`item_032` and `item_007`, dropping from `0.082` to `0.058` without Feature 6 and `0.046` without Features 6 and 7; DINOv3 models drop to `0.062`, `0.041` and `0.053` without Feature 4). Future datasets need consistent multi-feature coverage on every specialist sensor layer.

**Prompt wording and higher reasoning effort made no clear difference, pointing upstream to data and input design.** Combining Sol, Opus and Astra, the guided prompt changed score beyond favourite squares by `-0.002 [-0.033, 0.028]` (sign-flip p = `0.552`; Sol `+0.000 [-0.035, 0.037]`, Opus `+0.015 [-0.027, 0.053]`, Astra `-0.021 [-0.052, 0.008]`), leaving background marks at `84.7%` (`61/72`), central picks at `56.3%` versus `55.8%`, feature abstentions at `2.3%` versus `5.4%`, and example-copying at `4.2%` (`24/571`). Under the locked rule, **the concise original prompt is retained** for deliverable D10. Moving from version 2 medium effort to version 3 Extra High changed scores by `+0.003 [-0.042, 0.056]` for Sol and `+0.006 [-0.009, 0.024]` for Opus, matching same-setting retests (`+0.000 [-0.027, 0.031]` for Astra and `+0.013 [-0.007, 0.034]` for partial Gemini).

**Supplementary Gemini 3.8 Flash run.** Added on 6 November at High reasoning (outside the locked prompt comparison and multiple-test family), Gemini scored `0.093 [-0.054, 0.241]` raw and `0.032 [-0.119, 0.156]` beyond favourite squares, left `26.8%` of feature runs blank and marked `77.8%` of background runs. The runner halted at 06:27 UTC after one disallowed `run_command` attempt (`80` valid records of `198` planned: all 66 first repeats plus 14 second repeats, 1 excluded, 117 not run).

**What this means for next steps.** On 10 single-site features, neither family works as a standalone detector, yet the assistants' grounded visual observations are ready for facilitated workshops alongside archaeologists. Future multi-site work should prioritise 30 to 50 or more independent features, explicit per-layer visibility labels, verified negative and modern-distractor annotations, balanced target placement, and aligned RGB paired with specialist layers (see Section 7 of the [technical results draft](../../report/technical-results-draft.md)). External sharing of survey imagery and ASE report figures awaits team and ASE permission; description and open-grass coding await independent archaeological review.
