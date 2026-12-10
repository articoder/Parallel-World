# Reading Bench: v3

GPT-6.2-Astra · Max was added to the displayed results from the exploratory run on 21 November 2026. The table includes its 198 replies to the original images and the standard prompt. The registered comparisons and the group of readers used for the position test retain their original scope. The diagnostic source is `diagnostics/2026-11-21-astra62-max`.

Status: PARTIAL — missing runs.

| Reader | Features with lift | L | 95% CI | p | Abstention | False alarm | Excluded |
|---|---:|---:|---|---:|---:|---:|---:|
| brightness | 8/10 | -0.143 | [-0.188, -0.089] | 0.998 | 0.517 | 0.500 | 0 |
| cnn_convnext | 6/10 | 0.161 | [0.052, 0.267] | 0.006 | 0.638 | 0.125 | 0 |
| cnn_convnext_min1 | 10/10 | 0.125 | [0.054, 0.199] | 0.008 | 0.431 | 0.500 | 0 |
| cnn_dinov3_convnext | 10/10 | 0.175 | [0.075, 0.277] | <0.001 | 0.431 | 0.375 | 0 |
| cnn_dinov3_sat | 10/10 | 0.188 | [0.051, 0.331] | <0.001 | 0.534 | 0.250 | 0 |
| cnn_dinov3_vitl | 10/10 | 0.138 | [0.052, 0.230] | 0.001 | 0.345 | 0.500 | 0 |
| gemini38_flash | 10/10 | 0.093 | [-0.054, 0.241] | 0.087 | 0.268 | 0.778 | 1 |
| gpt61_sol_xhigh | 10/10 | 0.111 | [-0.019, 0.233] | <0.001 | 0.046 | 0.875 | 0 |
| gpt61_sol_xhigh_tuned | 10/10 | 0.109 | [-0.024, 0.240] | <0.001 | 0.006 | 0.875 | 0 |
| gpt6_astra | 10/10 | 0.210 | [0.050, 0.354] | <0.001 | 0.092 | 0.708 | 0 |
| gpt6_astra_tuned | 10/10 | 0.206 | [0.044, 0.351] | <0.001 | 0.040 | 0.792 | 0 |
| opus55_xhigh | 10/10 | 0.067 | [-0.050, 0.175] | <0.001 | 0.023 | 0.958 | 0 |
| opus55_xhigh_tuned | 10/10 | 0.078 | [-0.056, 0.205] | 0.002 | 0.023 | 0.875 | 0 |
| gpt62_astra_max | 10/10 | 0.106 | [-0.012, 0.210] | 0.001 | 0.184 | 0.875 | 0 |

gemini38_flash was added on 2026-11-06, after the analysis plan was fixed; it is outside the prompt comparison and the Bonferroni family.

Strict keys are used. L=0 is the random-cell baseline. Fully abstaining features are absent from L; coverage differs between readers. Uncoded descriptions remain unscored.
These results concern only the included features and layers; unkeyed selections are candidates, not discoveries.
The p column compares with uniformly random cells. Key cells cluster near the grid centre; see Position checks (post hoc).

## Position checks (post hoc)

Introduced after v2 scoring on 2026-11-04 and fixed before v3 scoring. Strict keys only.

Strict-key cell counts (row 1 is at the top of the image).

| Row | A | B | C | D |
|---|---:|---:|---:|---:|
| 1 | 2 | 3 | 0 | 0 |
| 2 | 2 | 3 | 1 | 0 |
| 3 | 2 | 7 | 4 | 0 |
| 4 | 1 | 3 | 2 | 0 |

Central share of key cells is 0.500 (0.25 if keys were spread evenly).
Selections drawn at random from the four central cells give L = 0.188 (95% interval [0.087, 0.281], 10 features).

| Reader | Runs | L | L from position alone | Lift beyond position | 95% interval | Features | p, positions kept | Central share of picks, feature / background |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| brightness | 28 | -0.143 | 0.009 | -0.152 | [-0.219, -0.080] | 8 | 0.970 | 0.167 / 0.600 |
| cnn_convnext | 21 | 0.161 | -0.015 | 0.176 | [0.054, 0.317] | 6 | 0.003 | 0.283 / 0.333 |
| cnn_convnext_min1 | 33 | 0.125 | -0.007 | 0.132 | [0.058, 0.223] | 10 | 0.013 | 0.309 / 0.333 |
| cnn_dinov3_convnext | 33 | 0.175 | 0.030 | 0.145 | [0.047, 0.254] | 10 | 0.008 | 0.344 / 0.125 |
| cnn_dinov3_sat | 27 | 0.188 | 0.035 | 0.152 | [0.046, 0.268] | 10 | 0.004 | 0.356 / 0.000 |
| cnn_dinov3_vitl | 38 | 0.138 | 0.039 | 0.099 | [0.009, 0.200] | 10 | 0.025 | 0.402 / 0.300 |
| gemini38_flash | 52 | 0.093 | 0.079 | 0.014 | [-0.144, 0.153] | 10 | 0.436 | 0.564 / 0.571 |
| gpt61_sol_xhigh | 166 | 0.111 | 0.069 | 0.042 | [-0.065, 0.140] | 10 | 0.165 | 0.485 / 0.435 |
| gpt61_sol_xhigh_tuned | 173 | 0.109 | 0.068 | 0.041 | [-0.074, 0.156] | 10 | 0.098 | 0.524 / 0.268 |
| gpt6_astra | 158 | 0.210 | 0.139 | 0.071 | [-0.071, 0.187] | 10 | 0.103 | 0.658 / 0.333 |
| gpt6_astra_tuned | 167 | 0.206 | 0.153 | 0.052 | [-0.086, 0.175] | 10 | 0.083 | 0.619 / 0.500 |
| opus55_xhigh | 170 | 0.067 | 0.043 | 0.023 | [-0.078, 0.114] | 10 | 0.360 | 0.548 / 0.369 |
| opus55_xhigh_tuned | 170 | 0.078 | 0.045 | 0.033 | [-0.083, 0.141] | 10 | 0.218 | 0.554 / 0.574 |
| gpt62_astra_max | 142 | 0.106 | 0.052 | 0.054 | [-0.036, 0.129] | 10 | 0.089 | 0.495 / 0.373 |

Bonferroni threshold is 0.0042 (0.05 / 12 readers named in the analysis plan). gemini38_flash, added later, is shown against the same threshold for reference only.

## Prompt comparison

lift beyond position, abstentions scored as zero.

| Model | Base | Tuned | Complete | Δ | 95% interval | Sign-flip p | Features | Status |
|---|---|---|---|---:|---|---:|---:|---|
| astra | gpt6_astra | gpt6_astra_tuned | True | -0.021 | [-0.052, 0.008] | 0.890 | 10 | no clear difference |
| opus | opus55_xhigh | opus55_xhigh_tuned | True | 0.015 | [-0.027, 0.053] | 0.241 | 10 | no clear difference |
| sol | gpt61_sol_xhigh | gpt61_sol_xhigh_tuned | True | 0.000 | [-0.035, 0.037] | 0.492 | 10 | no clear difference |
| Pooled (sol, opus, astra) | — | — | — | -0.002 | [-0.033, 0.028] | 0.552 | 10 | no clear difference |

Decision: v1 prompt kept.

| Model | Strict L (base / tuned; Δ [95% interval]) | Feature abstention (base / tuned) | Background false alarm (base / tuned) | Centre picks, feature (base / tuned) | Centre picks, background (base / tuned) | Copy rate (tuned) |
|---|---|---|---|---|---|---|
| astra | 0.210 / 0.206; -0.004 [-0.027, 0.017] | 0.092 / 0.040 | 0.708 (17/24) / 0.792 (19/24) | 0.658 / 0.619 | 0.333 / 0.500 | 0.054 (10/186) |
| opus | 0.067 / 0.078; 0.012 [-0.029, 0.056] | 0.023 / 0.023 | 0.958 (23/24) / 0.875 (21/24) | 0.548 / 0.554 | 0.369 / 0.574 | 0.031 (6/191) |
| sol | 0.111 / 0.109; -0.001 [-0.029, 0.031] | 0.046 / 0.006 | 0.875 (21/24) / 0.875 (21/24) | 0.485 / 0.524 | 0.435 / 0.268 | 0.041 (8/194) |

## CNN backbones

Reference: cnn_convnext_min1.

| Backbone or rule | Δ | 95% interval | Features | Status |
|---|---:|---|---:|---|
| cnn_dinov3_convnext | 0.019 | [-0.050, 0.107] | 10 | no clear difference |
| cnn_dinov3_sat | 0.015 | [-0.083, 0.121] | 10 | no clear difference |
| cnn_dinov3_vitl | 0.000 | [-0.077, 0.092] | 10 | no clear difference |
| Rule: three to one other feature | 0.019 | [-0.005, 0.049] | 10 | no clear difference |

Decision: ImageNet-22k ConvNeXt kept.

## Effort and retest (descriptive)

| Comparison | From | To | Δ | 95% interval | Features | Status |
|---|---|---|---:|---|---:|---|
| astra_retest | v2:gpt6_astra | gpt6_astra | 0.000 | [-0.027, 0.031] | 10 | no clear difference |
| gemini_retest | v2:gemini38_flash | gemini38_flash | 0.013 | [-0.007, 0.034] | 10 | no clear difference |
| opus_effort | v2:opus55 | opus55_xhigh | 0.006 | [-0.009, 0.024] | 10 | no clear difference |
| sol_effort | v2:gpt61_sol | gpt61_sol_xhigh | 0.003 | [-0.042, 0.056] | 10 | no clear difference |

## Run completion

- brightness finished; unresolved errors: 0 2026-11-04T18:09:39Z
- cnn_convnext finished; unresolved errors: 0 2026-11-04T18:10:05Z
- cnn_convnext_min1 finished; unresolved errors: 0 2026-11-04T18:10:09Z
- cnn_dinov3_convnext finished; unresolved errors: 0 2026-11-04T18:10:14Z
- cnn_dinov3_vitl finished; unresolved errors: 0 2026-11-04T18:10:22Z
- cnn_dinov3_sat finished; unresolved errors: 0 2026-11-04T18:10:30Z
- opus55_xhigh finished; unresolved errors: 0 2026-11-04T19:17:12Z
- opus55_xhigh_tuned finished; unresolved errors: 0 2026-11-04T19:17:12Z
- gpt61_sol_xhigh finished; unresolved errors: 0 2026-11-04T20:36:47Z
- gpt61_sol_xhigh_tuned finished; unresolved errors: 0 2026-11-04T20:36:47Z
- gpt6_astra finished; unresolved errors: 0 2026-11-05T03:35:18Z
- gpt6_astra_tuned finished; unresolved errors: 0 2026-11-05T03:35:18Z
- all done 2026-11-05T03:35:18Z
- gemini38_flash halted: Run stopped: Reader gemini38_flash: disallowed tool use; record retained 2026-11-06T06:27:46Z

## Lenient reference key

Lenient keys cover 13 to 16 of the 16 cells on feature items (mean 14.60) and 9 to 15 on background items (mean 12.75). F2, F4, F9 and F10 cover all 16 cells, so their lenient lift is 0 whatever the selection.
Known earthworks are included alongside the target. A background false alarm is a selection outside the lenient key.

| Reader | L | 95% CI | p | Abstention | False alarm |
|---|---:|---|---:|---:|---:|
| brightness | 0.006 | [-0.080, 0.078] | 0.506 | 0.517 | 0.000 |
| cnn_convnext | 0.083 | [0.042, 0.135] | 0.010 | 0.638 | 0.000 |
| cnn_convnext_min1 | 0.024 | [-0.052, 0.087] | 0.230 | 0.431 | 0.125 |
| cnn_dinov3_convnext | 0.044 | [0.012, 0.075] | 0.044 | 0.431 | 0.250 |
| cnn_dinov3_sat | 0.047 | [0.020, 0.073] | 0.048 | 0.534 | 0.000 |
| cnn_dinov3_vitl | 0.052 | [0.019, 0.092] | 0.008 | 0.345 | 0.125 |
| gemini38_flash | 0.055 | [0.025, 0.087] | 0.003 | 0.268 | 0.111 |
| gpt61_sol_xhigh | 0.002 | [-0.061, 0.050] | 0.463 | 0.046 | 0.250 |
| gpt61_sol_xhigh_tuned | 0.004 | [-0.064, 0.057] | 0.379 | 0.006 | 0.250 |
| gpt6_astra | 0.039 | [0.006, 0.077] | <0.001 | 0.092 | 0.125 |
| gpt6_astra_tuned | 0.044 | [0.005, 0.086] | <0.001 | 0.040 | 0.125 |
| opus55_xhigh | 0.005 | [-0.040, 0.042] | 0.328 | 0.023 | 0.458 |
| opus55_xhigh_tuned | 0.042 | [-0.003, 0.090] | <0.001 | 0.023 | 0.333 |
| gpt62_astra_max | 0.047 | [0.019, 0.076] | <0.001 | 0.184 | 0.250 |

## Description coding

AI visual coding: 264 descriptions are attributed to AI; 0 to human coders. No independent human validation is claimed for the AI annotations. The implementation chat had access to answer keys and some prior model replies; hiding reader labels in review packets does not make this an independent blind assessment. These binary labels are visual interpretations, not archaeological ground truth. Inter-coder agreement has not been measured. The AI coder and the Sol and Astra readers are from the same provider. The closing-session codes supplement the original analysis plan, which did not include description coding.

| Reader | Coded | AI-coded | Human-coded | Specific false | Generic | Modern confusion |
|---|---:|---:|---:|---:|---:|---:|
| gemini38_flash | 66/66 | 66 | 0 | 0.030 | 0.000 | 0.303 |
| gpt61_sol_xhigh | 66/66 | 66 | 0 | 0.000 | 0.000 | 0.242 |
| gpt61_sol_xhigh_tuned | 0/66 | 0 | 0 | — | — | — |
| gpt6_astra | 66/66 | 66 | 0 | 0.000 | 0.000 | 0.076 |
| gpt6_astra_tuned | 0/66 | 0 | 0 | — | — | — |
| opus55_xhigh | 66/66 | 66 | 0 | 0.000 | 0.000 | 0.530 |
| opus55_xhigh_tuned | 0/66 | 0 | 0 | — | — | — |
| gpt62_astra_max | 0/66 | 0 | 0 | — | — | — |
