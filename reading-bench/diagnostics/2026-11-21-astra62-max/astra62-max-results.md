# GPT-6.2-Astra Max: original and locally enhanced images

The fixed local enhancement fell short of the agreed criteria. The localisation score after adjusting for cell position preferences fell by 0.0209. The descriptive 95% interval for the change was [−0.0433, 0.0039], which includes zero. On images with a reported visible feature, the model found a reference cell on four more occasions. It selected a cell on background images just as often. The comparison used the same 66 existing images in each of three repeats.

| Image condition | Valid records | Score beyond position | Background selection | Hit on visible items |
|---|---:|---:|---:|---:|
| Original | 198/198 | 0.0392 | 21/24 (87.5%) | 22/42 (52.4%) |
| Fixed local enhancement | 198/198 | 0.0183 | 21/24 (87.5%) | 26/42 (61.9%) |

Hits on images with a reported visible feature met the requirement to maintain or improve. The other five criteria fell short. The localisation score needed to improve by at least 0.010, but fell in all three repeats. Excluding each feature in turn left a negative change in all ten comparisons. The study required at least one fewer background selection overall and an improvement in at least two windows. Selections fell in one window, rose in another and stayed level in the other two.

The [complete numerical result](results/comparison.json) records repeats, feature and layer summaries, visibility groups and feature omission checks.

Background selection, [item_003](/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13/variants/item_003/contrast.png): selected A3. Retained model description: In the lower half of A3, a broken dark arc partly surrounds a lighter oval just left of the long dark band. The arc fades into the surrounding mottling.

Background selection, [item_017](/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13/variants/item_017/contrast.png): selected B3, B4, B2. Retained model description: A faint pale strip with a darker edge bends past the east side of the large tree in B2 and crosses the diagonal track in B3. It continues nearly north–south through B4 and could mark a low bank.

Missed visible item, [item_002](/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13/variants/item_002/contrast.png): selected B1, A2, D3. Retained model description: In the lower left of B1, a pale C-shaped band partly encloses a darker centre. In the upper right of A2, a dark crescent follows the lower edge of a lighter patch. A fainter oval outline appears near the left edge of D3, below the diagonal road.

Missed visible item, [item_025](/Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench/data/items/v2/item_025.png): selected D2, C2, B2. Retained model description: A broad dark band forms a rounded corner in D2, with a fainter ridge following the bend. One arm tapers northwest into C2 as a nearly straight strip, suggesting a possible enclosure bank. In B2, a small round dark spot near the edge of the rough ground could be a pit.

Jiajie authorised the additional GPT-6.2-Astra Max run on 21 November 2026. The requested settings are gpt-6.2-astra and reasoning effort max through the existing subscription CLI. Original images and frozen CLAHE images use the same original prompt and three fresh repeats. The design contains 396 condition records from 387 distinct scored requests, preceded by 26 new mechanical checks. See [the fixed procedure](PLAN.md).

The score uses the strict reference cells, counts abstentions as zero and weights ten features equally. Intervals use 10,000 resamples with seed 20261102. Background selection measures how often a model picks any cell in eight images from four windows. The archaeological status of those selections is unverified. Fourteen feature images were reported as visible, fifteen as not visible and twenty-nine had no reported visibility. Repeats and overlapping views describe behaviour on these particular images. Comparisons with the earlier Astra run combine a change in model version with a change from Extra High to Max.

The serial run completed at 17:22 London time on 21 November 2026, about 15 hours and 32 minutes after the first request. All 413 initial requests returned valid replies, with zero retries, service errors or tool calls. The [call ledger](runs/astra62_max/attempts.jsonl) records the requested model and effort for each request. The responses exposed neither field. The [verification record](verification.json) confirms that both recalculations matched and that all 199 input files, 2,351 protected files and both protocol locks passed their checks. The preservation record documents the website changes that predate this run.

This result awaits Jiajie’s review for the technical report.
