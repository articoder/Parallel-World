# Reading Bench: v1

Status: complete.

| Reader | Features with lift | L | 95% CI | p | Abstention | False alarm | Excluded |
|---|---:|---:|---|---:|---:|---:|---:|
| gpt61_sol | 10/10 | 0.090 | [-0.058, 0.240] | 0.033 | 0.070 | 0.917 | 0 |
| opus55 | 10/10 | 0.051 | [-0.066, 0.165] | 0.047 | 0.000 | 1.000 | 0 |
| gpt6_astra | 10/10 | 0.215 | [0.053, 0.360] | <0.001 | 0.088 | 0.708 | 0 |
| gemini38_flash | 9/10 | 0.047 | [-0.096, 0.210] | 0.230 | 0.333 | 0.250 | 0 |
| cnn_convnext | 6/10 | 0.073 | [-0.108, 0.267] | 0.233 | 0.368 | 0.500 | 0 |
| brightness | 5/10 | -0.188 | [-0.225, -0.150] | 1.000 | 0.526 | 0.875 | 0 |

Strict keys are used. L=0 is the random-cell baseline. Fully abstaining features are absent from L; coverage differs between readers. Uncoded descriptions remain unscored.
These results concern only the included features and layers; unkeyed selections are candidates, not discoveries.
Retained history: 1 superseded service-error record(s), linked by retry_of in the original JSONL logs; active-run counts above use the explicit retry.
The p column compares with uniformly random cells. Key cells cluster near the grid centre; see Position checks (post hoc).

## Position checks (post hoc)

Added on 2026-11-04 after scoring; not part of the analysis fixed before scoring. Strict keys only. In this set each feature has one window and one strict key.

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
| gpt61_sol | 53 | 0.090 | 0.090 | 0.000 | [-0.139, 0.117] | 10 | 0.529 | 0.622 / 0.435 |
| opus55 | 57 | 0.051 | -0.002 | 0.054 | [-0.052, 0.147] | 10 | 0.022 | 0.439 / 0.366 |
| gpt6_astra | 52 | 0.215 | 0.092 | 0.123 | [-0.024, 0.255] | 10 | 0.005 | 0.613 / 0.710 |
| gemini38_flash | 38 | 0.047 | 0.123 | -0.076 | [-0.228, 0.060] | 9 | 0.920 | 0.595 / 0.333 |
| cnn_convnext | 12 | 0.073 | -0.019 | 0.092 | [-0.109, 0.262] | 6 | 0.148 | 0.321 / 0.375 |
| brightness | 9 | -0.188 | -0.073 | -0.115 | [-0.180, -0.047] | 5 | 1.000 | 0.077 / 0.235 |

Bonferroni threshold is 0.0083 (0.05 / 6 readers).

## Lenient reference key

Lenient keys cover 13 to 16 of the 16 cells on feature items (mean 14.84) and 0 to 16 on background items (mean 11.50). F2, F4, F9 and F10 cover all 16 cells, so their lenient lift is 0 whatever the selection. Lenient results cannot separate readers and are reported for reference only; the strict key is primary.
Known earthworks are included alongside the target. A background false alarm is a selection outside the lenient key.

| Reader | L | 95% CI | p | Abstention | False alarm |
|---|---:|---|---:|---:|---:|
| gpt61_sol | 0.052 | [0.019, 0.090] | 0.006 | 0.070 | 0.208 |
| opus55 | -0.037 | [-0.111, 0.025] | 0.988 | 0.000 | 0.458 |
| gpt6_astra | 0.063 | [0.025, 0.102] | <0.001 | 0.088 | 0.167 |
| gemini38_flash | 0.038 | [0.002, 0.083] | 0.096 | 0.333 | 0.042 |
| cnn_convnext | 0.083 | [0.042, 0.135] | 0.124 | 0.368 | 0.125 |
| brightness | -0.058 | [-0.263, 0.104] | 0.857 | 0.526 | 0.375 |

## Description coding

AI visual coding: 108 descriptions are attributed to AI; 0 to human coders. No independent human validation is claimed for the AI annotations. The implementation chat had access to answer keys and some prior model replies; hiding reader labels in review packets does not make this an independent blind assessment. These binary labels are visual interpretations, not archaeological ground truth. Inter-coder agreement has not been measured.

| Reader | Coded | AI-coded | Human-coded | Specific false | Generic | Modern confusion |
|---|---:|---:|---:|---:|---:|---:|
| gpt61_sol | 27/27 | 27 | 0 | 0.000 | 0.000 | 0.185 |
| opus55 | 27/27 | 27 | 0 | 0.111 | 0.000 | 0.556 |
| gpt6_astra | 27/27 | 27 | 0 | 0.074 | 0.000 | 0.037 |
| gemini38_flash | 27/27 | 27 | 0 | 0.037 | 0.000 | 0.074 |
