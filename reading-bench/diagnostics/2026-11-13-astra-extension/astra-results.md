Astra exploratory extension: original and locally enhanced images

Astra did not meet all of the existing joint practical conditions in this separately authorised extension. Local enhancement changed its score beyond position by +0.0254, with a descriptive 95% interval of [-0.0128, 0.0661]. Background selection changed from 70.8% to 79.2%, while hit on the 14 images reported as visible changed from 73.8% to 71.4%, averaged across three repeats. These are results on known development images, with no independent test of archaeological detection or generalisation.

| Condition | Valid records | Score beyond position | Background selection | Hit on visible items |
|---|---:|---:|---:|---:|
| Original image | 198/198 | 0.0582 | 70.8% | 73.8% |
| Fixed local enhancement | 198/198 | 0.0836 | 79.2% | 71.4% |

Conditions not met: at least one fewer background selection out of 24; improvement in at least two background windows; no decrease in hit on visible items.

The localisation changes in repeats one, two and three were +0.0180, +0.0187, +0.0394. 1 of four background windows improved. 10 of ten feature omission checks remained positive. The position reference stayed fixed in those checks. The [complete comparison](results/comparison.json) retains feature and layer summaries, all visibility groups, abstentions, numbers of selected cells and selections outside the strict keys.

The following failures use the fixed rule of taking the first two eligible items in item order from the enhanced condition’s first repeat. Descriptions are retained model outputs, not archaeological adjudications.

Background selection, [item_017](/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13/variants/item_017/contrast.png): selected cells C3. Retained description: C3 contains a faint curved band of paler grass with darker vegetation alongside it, suggesting a possible partial enclosure or eroded bank. The outline is incomplete and could also reflect ordinary vegetation variation.

Background selection, [item_023](/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13/variants/item_023/contrast.png): selected cells B4, A4, D3. Retained description: B4 shows an irregular dark arc around a lighter interior, while A4 contains a rounded dark patch with a curved edge. D3 contains two compact, roughly circular dark patches. These are tentative candidates and could reflect ordinary vegetation variation.

Missed visible item, [item_002](/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13/variants/item_002/contrast.png): selected cells D3. Retained description: D3 shows a faint, roughly circular dark arc enclosing lighter vegetation, below and left of the road. Its incomplete outline could indicate a buried enclosure, but ordinary vegetation variation is also plausible.

Missed visible item, [item_025](/Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench/data/items/v2/item_025.png): selected cells D2, C2, B4. Retained description: A broad curved bank or depression in D2 extends into C2, forming a partial enclosure-like outline. B4 contains a narrower elongated hollow with a rounded lower end. These could be eroded earthworks, but their origin is unclear.

On 13 November 2026, Jiajie separately authorised two concurrent calls within each target and repeat. The switch preserved 42 completed serial records and all corresponding attempts. The last serial record was item_061, repeat 1, condition candidate. The coordinator was stopped only after all its calls had durable outcomes and no CLI child remained. Subsequent target blocks retained their frozen order and used at most two calls at once, with one shared attempt budget and serialised writes. Both conditions completed before the next target began. The service’s arrival order and throughput were not independently verified. See [the execution amendment](PARALLEL-ADDENDUM.md), [the exact switch boundary](serial-boundary.json) and [the first pending block](parallel-start.json).

Jiajie authorised this extension on 13 November 2026 after reviewing the completed Sol diagnostic. Sol had failed the original joint conditions, with a localisation gain of 0.0073 and background improvement in only one window. That conclusion and all original results remain unchanged. This is a separate authorised comparison, not an automatic promotion or a retrospective change to the threshold. The scope ends with Astra; Hydrogen is not started by this extension. See [the dated authorisation and fixed procedure](PLAN.md) and [the original diagnostic](../2026-11-13/diagnostic-results.md).

Astra was requested as gpt-6-astra with reasoning effort xhigh through the existing subscription CLI. Both conditions used the exact original v1 prompt, without examples or extra context images. The enhanced condition reused the frozen CLAHE images, with clipLimit 2.0 and an 8 by 8 tile grid. Enhancement applied to 63 of the same 66 targets; three inapplicable targets retained the original image. Identical fallback requests were shared only within the same target and repeat. All remaining requests were fresh Astra calls, including its own contemporaneous original-image reference. The design has 396 condition records represented by 387 distinct scored requests, preceded by 26 fresh mechanical checks.

The primary metric is the frozen v3 score against strict cells beyond position preference, with abstentions scored as zero. Repeats are averaged within images, images within features, and the ten features are equally weighted. Resampling used seed 20261102 and 10,000 replicates. Background selection describes eight images from four windows and is not a verified false positive rate. The 14 visible, 15 not visible and 29 visibility-unreported feature images retain their existing labels. Overlapping windows, known answers and repeat calls do not create independent archaeological evidence. No result here establishes superiority over Sol or other models.

Execution retained 413 actual attempts, 413 durable outcomes, 0 service errors and 0 forbidden tool events. Returned server model identity was exposed for 0 completed attempts. Requested settings, CLI version, full prompts, attachment order, input hashes, raw replies and any retry relationships are retained. Requested identity is not presented as independent verification of an unreported server identity.

This report is local exploratory evidence awaiting Jiajie’s review, not partner acceptance. The original diagnostic directory, external assets, historical experiment files and protocol locks are protected by the extension’s frozen manifest. Final checks are recorded in [the verification file](verification.json).
