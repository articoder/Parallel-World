# Reading Bench v2: findings

We measured how well each reader located a known feature on a 4 by 4 grid. Lift L is the share of selected cells that fall in the reference key, minus the share expected from random cells, averaged over runs, then images, then the 10 features. The set has 58 feature images and 8 background images, drawn from survey products at full resolution and from raster panels in ASE report 2024128, cut to the same windows. The strict key gives the primary results. All 198 Gemini records are included; one was admitted after offline validation of a duplicated rendering of its structured reply.

| Reader | Strict L [95% interval] | Lift beyond position [95% interval] | p, positions kept | Background false alarm |
|---|---:|---:|---:|---:|
| GPT-6.1-Sol | +0.144 [-0.007, +0.283] | +0.028 [-0.123, +0.161] | 0.183 | 0.917 |
| Claude Opus 5.5 | +0.059 [-0.065, +0.180] | +0.014 [-0.088, +0.112] | 0.521 | 0.958 |
| GPT-6-Astra | +0.207 [+0.056, +0.339] | +0.072 [-0.053, +0.181] | 0.074 | 0.708 |
| Gemini 3.8 Flash | +0.086 [-0.051, +0.226] | +0.007 [-0.144, +0.141] | 0.484 | 0.583 |
| ConvNeXt | +0.147 [+0.045, +0.248] | +0.167 [+0.058, +0.283] | 0.003 | 0.125 |
| Brightness rule | -0.143 [-0.188, -0.089] | -0.152 [-0.219, -0.080] | 0.970 | 0.500 |

**Key cells sit near the centre of the grid.** Half of the 30 key cells lie in the four central cells (B2, C2, B3 and C3), against a quarter if keys were spread evenly, and no key cell lies in column D. Selections drawn at random from the four central cells, with no use of the image, would score L = +0.188 [+0.087, +0.281]. Strict L above zero therefore does not show on its own that a reader used the image. After scoring, outside the analysis fixed in advance, we added two checks that keep each reader's own choice of cells. Lift beyond position subtracts the lift that the same selections earn on the keys of the other nine features. The p with positions kept comes from 10,000 random reassignments of each reader's selections among its own feature images, with keys fixed. With six readers, we treat p below 0.0083 as clear evidence (a Bonferroni correction).

**Only ConvNeXt showed lift beyond position in v2 under both checks.** It abstained on 63.8% of feature runs, so this result rests on 6 of the 10 features. Astra had the highest strict L, but +0.135 of its +0.207 matched what its cell positions alone would earn on other features. In v1, Astra passed the permutation check (p = 0.005), although its interval for lift beyond position included zero; Opus reached p = 0.022, above the corrected threshold. The p values in the scorecard's main table compare with uniformly random cells and do not account for this layout.

Sol, Astra and Opus chose central cells more often on feature images (53% to 66% of their selections) than on background images (27% to 38%), which suggests that their selections followed image content to some degree. Because half of the key cells are also central, this response cannot be separated from a habit of choosing central cells.

**Lenient key.** Lenient keys cover 13 to 16 of the 16 cells on feature images (mean 14.60) and 9 to 15 on background images (mean 12.75). F2, F4, F9 and F10 cover all 16 cells, so their lenient lift is 0 whatever the selection. Lenient results cannot separate readers and remain in the scorecard for reference only.

**Paired contrasts.** These use the registered 95% intervals; an interval that includes zero means no clear difference. Each contrast compares layers of the same windows with the same keys, so the central layout largely cancels, although readers may fall back on central cells more often on some layer types.

- C1, the primary contrast: figure layers marked visible against figure RGB showed no clear difference for any reader with data, under either key. ConvNeXt had no paired estimate.
- C2: figure layers marked visible against those marked not visible, for F5 to F7, showed no clear difference under either key. An earlier label of higher for Opus came from a lower bound of 2.8 × 10⁻¹⁷, a rounding artefact, and has been corrected. C2 rests on two or three features. ConvNeXt had no paired estimate.
- C3: F5 and F8 are single features, so only directions are reported. Under the strict key, visible survey layers scored above survey RGB on F5 for Sol, Opus, Astra and Gemini, and below it on F8 for Sol, Opus and Astra. The brightness rule scored above survey RGB on F8. Directions under the lenient key are in the scorecard.
- C4: ConvNeXt scored higher on December survey RGB than on April survey RGB under the strict key (+0.467 [+0.067, +0.867], 5 features); the lenient key showed no clear difference. The other readers showed no clear difference.
- C5 and C6: figure December against April RGB, and survey against figure layers matched by index, month and window, showed no clear difference under either key.

**Limitations.** Ten features limit inference: for the multimodal readers, intervals for lift beyond position extend about 0.10 to 0.14 either side of their estimates. The multimodal readers selected cells on 58% to 96% of background images under the strict key. F4 kept April survey RGB only, and F8 may follow a removed fence. Figure panels are processed display images, and C6 does not separate pixel size from processing. The DEM flight and lighting remain unconfirmed. Descriptions were not coded. External use of images derived from the report figures requires ASE agreement.
