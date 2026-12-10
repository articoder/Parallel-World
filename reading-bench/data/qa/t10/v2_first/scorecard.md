# Reading Bench: v2

Status: complete.

| Reader | Features with lift | L | 95% CI | p | Abstention | False alarm | Excluded |
|---|---:|---:|---|---:|---:|---:|---:|
| gpt61_sol | 10/10 | 0.144 | [-0.007, 0.283] | <0.001 | 0.040 | 0.917 | 0 |
| opus55 | 10/10 | 0.059 | [-0.065, 0.180] | 0.004 | 0.023 | 0.958 | 0 |
| gpt6_astra | 10/10 | 0.207 | [0.056, 0.339] | <0.001 | 0.092 | 0.708 | 0 |
| gemini38_flash | 10/10 | 0.086 | [-0.051, 0.226] | 0.023 | 0.270 | 0.583 | 0 |
| cnn_convnext | 6/10 | 0.147 | [0.045, 0.248] | 0.013 | 0.638 | 0.125 | 0 |
| brightness | 8/10 | -0.143 | [-0.188, -0.089] | 0.998 | 0.517 | 0.500 | 0 |

Strict keys are used. L=0 is the random-cell baseline. Fully abstaining features are absent from L; coverage differs between readers. Uncoded descriptions remain unscored.
These results concern only the included features and layers; unkeyed selections are candidates, not discoveries.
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
| gpt61_sol | 167 | 0.144 | 0.116 | 0.028 | [-0.123, 0.161] | 10 | 0.183 | 0.569 / 0.367 |
| opus55 | 170 | 0.059 | 0.046 | 0.014 | [-0.088, 0.112] | 10 | 0.521 | 0.526 / 0.385 |
| gpt6_astra | 158 | 0.207 | 0.135 | 0.072 | [-0.053, 0.181] | 10 | 0.074 | 0.663 / 0.273 |
| gemini38_flash | 127 | 0.086 | 0.080 | 0.007 | [-0.144, 0.141] | 10 | 0.484 | 0.528 / 0.542 |
| cnn_convnext | 21 | 0.147 | -0.020 | 0.167 | [0.058, 0.283] | 6 | 0.003 | 0.255 / 0.333 |
| brightness | 28 | -0.143 | 0.009 | -0.152 | [-0.219, -0.080] | 8 | 0.970 | 0.167 / 0.600 |

Bonferroni threshold is 0.0083 (0.05 / 6 readers).

## Lenient reference key

Lenient keys cover 13 to 16 of the 16 cells on feature items (mean 14.60) and 9 to 15 on background items (mean 12.75). F2, F4, F9 and F10 cover all 16 cells, so their lenient lift is 0 whatever the selection. Lenient results cannot separate readers and are reported for reference only; the strict key is primary.
Known earthworks are included alongside the target. A background false alarm is a selection outside the lenient key.

| Reader | L | 95% CI | p | Abstention | False alarm |
|---|---:|---|---:|---:|---:|
| gpt61_sol | 0.027 | [-0.006, 0.059] | 0.012 | 0.040 | 0.292 |
| opus55 | -0.011 | [-0.060, 0.030] | 0.853 | 0.023 | 0.542 |
| gpt6_astra | 0.059 | [0.025, 0.095] | <0.001 | 0.092 | 0.167 |
| gemini38_flash | 0.056 | [0.025, 0.088] | <0.001 | 0.270 | 0.125 |
| cnn_convnext | 0.083 | [0.042, 0.135] | 0.010 | 0.638 | 0.000 |
| brightness | 0.006 | [-0.080, 0.078] | 0.506 | 0.517 | 0.000 |

## Run completion

- brightness finished; unresolved errors: 0 2026-11-03T20:36:17Z
- cnn_convnext finished; unresolved errors: 0 2026-11-03T20:36:22Z
- opus55 finished; unresolved errors: 0 2026-11-03T20:53:34Z
- gpt61_sol finished; unresolved errors: 0 2026-11-03T20:59:30Z
- gpt6_astra finished; unresolved errors: 0 2026-11-03T23:06:26Z
- gemini38_flash halted: Run stopped: Reader gemini38_flash: disallowed tool use; record retained 2026-11-03T23:11:52Z
- all done 2026-11-03T23:11:52Z
- gemini38_flash finished; unresolved errors: 0 2026-11-04T06:14:16Z
- all done 2026-11-04T06:14:16Z

Gemini's initial stop came from a duplicated rendering of the same structured JSON reply.
The following original run was admitted after offline validation of its output and tool trace. The JSONL retains the original flag.
- `1cdf4f27-5607-446f-be3f-bbb204b9acc6`

## Strict: paired contrasts

| Reader | Contrast | Δ | 95% CI | Features | Interpretation | Abstention (group 1 / 2) |
|---|---|---:|---|---:|---|---|
| gpt61_sol | C1 | -0.059 | [-0.296, 0.179] | 9 | no clear difference | 0.000 / 0.093 |
| gpt61_sol | C2 | 0.191 | [0.000, 0.444] | 3 | no clear difference | 0.000 / 0.000 |
| gpt61_sol | C3 F5 | 0.389 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gpt61_sol | C3 F8 | -0.472 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gpt61_sol | C4 | -0.056 | [-0.210, 0.086] | 9 | no clear difference | 0.000 / 0.067 |
| gpt61_sol | C5 | 0.118 | [-0.028, 0.299] | 8 | no clear difference | 0.148 / 0.037 |
| gpt61_sol | C6 | -0.118 | [-0.315, 0.015] | 9 | no clear difference | 0.030 / 0.076 |
| opus55 | C1 | 0.056 | [-0.142, 0.235] | 9 | no clear difference | 0.000 / 0.037 |
| opus55 | C2 | 0.247 | [0.000, 0.444] | 3 | no clear difference | 0.000 / 0.074 |
| opus55 | C3 F5 | 0.444 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| opus55 | C3 F8 | -0.167 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| opus55 | C4 | -0.173 | [-0.407, 0.049] | 9 | no clear difference | 0.000 / 0.000 |
| opus55 | C5 | -0.012 | [-0.173, 0.123] | 9 | no clear difference | 0.074 / 0.000 |
| opus55 | C6 | 0.026 | [-0.050, 0.091] | 9 | no clear difference | 0.000 / 0.030 |
| gpt6_astra | C1 | -0.050 | [-0.260, 0.160] | 8 | no clear difference | 0.000 / 0.185 |
| gpt6_astra | C2 | 0.102 | [-0.185, 0.454] | 3 | no clear difference | 0.000 / 0.000 |
| gpt6_astra | C3 F5 | 0.083 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gpt6_astra | C3 F8 | -0.639 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gpt6_astra | C4 | 0.042 | [-0.062, 0.146] | 8 | no clear difference | 0.111 / 0.100 |
| gpt6_astra | C5 | -0.179 | [-0.500, 0.115] | 7 | no clear difference | 0.259 / 0.111 |
| gpt6_astra | C6 | -0.091 | [-0.357, 0.099] | 8 | no clear difference | 0.091 / 0.152 |
| gemini38_flash | C1 | -0.161 | [-0.413, 0.111] | 8 | no clear difference | 0.133 / 0.315 |
| gemini38_flash | C2 | 0.216 | [-0.037, 0.519] | 3 | no clear difference | 0.000 / 0.111 |
| gemini38_flash | C3 F5 | 0.444 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gemini38_flash | C3 F8 | 0.000 | — | 1 | direction only; no interval | 0.167 / 0.500 |
| gemini38_flash | C4 | 0.000 | [-0.463, 0.463] | 6 | no clear difference | 0.519 / 0.267 |
| gemini38_flash | C5 | -0.060 | [-0.357, 0.222] | 7 | no clear difference | 0.333 / 0.296 |
| gemini38_flash | C6 | -0.046 | [-0.223, 0.100] | 7 | no clear difference | 0.333 / 0.258 |
| cnn_convnext | C1 | — | — | 0 | not available | 1.000 / 0.444 |
| cnn_convnext | C2 | — | — | 0 | not available | 1.000 / 0.667 |
| cnn_convnext | C3 F5 | — | — | 0 | not available | 1.000 / 1.000 |
| cnn_convnext | C3 F8 | — | — | 0 | not available | 1.000 / 0.500 |
| cnn_convnext | C4 | 0.467 | [0.067, 0.867] | 5 | higher | 0.444 / 0.400 |
| cnn_convnext | C5 | 0.000 | [-0.250, 0.250] | 4 | no clear difference | 0.556 / 0.333 |
| cnn_convnext | C6 | -0.139 | [-0.389, 0.111] | 6 | no clear difference | 0.500 / 0.545 |
| brightness | C1 | -0.056 | [-0.500, 0.333] | 3 | no clear difference | 0.500 / 0.500 |
| brightness | C2 | -0.167 | [-0.333, 0.000] | 2 | no clear difference | 0.500 / 0.222 |
| brightness | C3 F5 | — | — | 0 | not available | 1.000 / 1.000 |
| brightness | C3 F8 | 0.167 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| brightness | C4 | 0.000 | [0.000, 0.000] | 4 | no clear difference | 0.444 / 0.600 |
| brightness | C5 | -0.333 | [-1.000, 0.000] | 3 | no clear difference | 0.444 / 0.556 |
| brightness | C6 | 0.000 | [0.000, 0.000] | 5 | no clear difference | 0.545 / 0.545 |

## Strict: source and visibility

| Reader | Source | Visibility | Features | L | 95% CI | p | Abstention | False alarm |
|---|---|---|---:|---:|---|---:|---:|---:|
| gpt61_sol | survey_product | all | 10 | 0.067 | [-0.087, 0.229] | 0.061 | 0.028 | 1.000 |
| gpt61_sol | survey_product | visible | 2 | 0.278 | [-0.194, 0.750] | <0.001 | 0.000 | — |
| gpt61_sol | survey_product | not_visible | 3 | 0.014 | [-0.132, 0.257] | 0.420 | 0.000 | — |
| gpt61_sol | survey_product | not_reported | 8 | 0.128 | [-0.084, 0.353] | 0.012 | 0.048 | 1.000 |
| gpt61_sol | report_figure | all | 9 | 0.240 | [0.096, 0.367] | <0.001 | 0.049 | 0.867 |
| gpt61_sol | report_figure | visible | 9 | 0.196 | [0.056, 0.336] | <0.001 | 0.000 | — |
| gpt61_sol | report_figure | not_visible | 3 | 0.211 | [0.035, 0.350] | <0.001 | 0.000 | — |
| gpt61_sol | report_figure | not_reported | 7 | 0.286 | [0.058, 0.487] | <0.001 | 0.111 | 0.867 |
| opus55 | survey_product | all | 10 | 0.052 | [-0.074, 0.175] | 0.029 | 0.000 | 1.000 |
| opus55 | survey_product | visible | 2 | 0.306 | [0.028, 0.583] | <0.001 | 0.000 | — |
| opus55 | survey_product | not_visible | 3 | -0.023 | [-0.139, 0.146] | 0.737 | 0.000 | — |
| opus55 | survey_product | not_reported | 8 | 0.097 | [-0.078, 0.284] | 0.003 | 0.000 | 1.000 |
| opus55 | report_figure | all | 9 | 0.094 | [-0.022, 0.207] | <0.001 | 0.039 | 0.933 |
| opus55 | report_figure | visible | 9 | 0.153 | [-0.025, 0.331] | <0.001 | 0.000 | — |
| opus55 | report_figure | not_visible | 3 | 0.026 | [-0.188, 0.183] | 0.294 | 0.074 | — |
| opus55 | report_figure | not_reported | 7 | 0.160 | [-0.027, 0.363] | <0.001 | 0.044 | 0.933 |
| gpt6_astra | survey_product | all | 10 | 0.124 | [-0.043, 0.289] | 0.020 | 0.083 | 0.444 |
| gpt6_astra | survey_product | visible | 2 | 0.319 | [-0.111, 0.750] | <0.001 | 0.000 | — |
| gpt6_astra | survey_product | not_visible | 3 | 0.190 | [-0.021, 0.340] | 0.007 | 0.000 | — |
| gpt6_astra | survey_product | not_reported | 8 | 0.181 | [-0.055, 0.432] | 0.010 | 0.143 | 0.444 |
| gpt6_astra | report_figure | all | 9 | 0.329 | [0.185, 0.454] | <0.001 | 0.098 | 0.867 |
| gpt6_astra | report_figure | visible | 9 | 0.273 | [0.106, 0.432] | <0.001 | 0.000 | — |
| gpt6_astra | report_figure | not_visible | 3 | 0.199 | [0.157, 0.275] | <0.001 | 0.000 | — |
| gpt6_astra | report_figure | not_reported | 6 | 0.449 | [0.199, 0.647] | <0.001 | 0.222 | 0.867 |
| gemini38_flash | survey_product | all | 8 | 0.153 | [-0.035, 0.335] | 0.014 | 0.319 | 0.667 |
| gemini38_flash | survey_product | visible | 2 | 0.500 | [0.250, 0.750] | <0.001 | 0.083 | — |
| gemini38_flash | survey_product | not_visible | 3 | -0.069 | [-0.194, 0.062] | 0.804 | 0.111 | — |
| gemini38_flash | survey_product | not_reported | 6 | 0.270 | [-0.021, 0.546] | 0.002 | 0.476 | 0.667 |
| gemini38_flash | report_figure | all | 9 | 0.118 | [-0.002, 0.241] | 0.004 | 0.235 | 0.533 |
| gemini38_flash | report_figure | visible | 8 | 0.053 | [-0.090, 0.197] | 0.162 | 0.133 | — |
| gemini38_flash | report_figure | not_visible | 3 | 0.002 | [-0.157, 0.146] | 0.481 | 0.111 | — |
| gemini38_flash | report_figure | not_reported | 7 | 0.264 | [0.067, 0.445] | <0.001 | 0.378 | 0.533 |
| cnn_convnext | survey_product | all | 6 | 0.128 | [-0.059, 0.295] | 0.151 | 0.542 | 0.333 |
| cnn_convnext | survey_product | visible | 0 | — | — | — | 1.000 | — |
| cnn_convnext | survey_product | not_visible | 2 | 0.312 | [0.312, 0.312] | 0.097 | 0.333 | — |
| cnn_convnext | survey_product | not_reported | 4 | 0.036 | [-0.188, 0.260] | 0.324 | 0.500 | 0.333 |
| cnn_convnext | report_figure | all | 6 | 0.128 | [0.010, 0.236] | 0.078 | 0.706 | 0.000 |
| cnn_convnext | report_figure | visible | 0 | — | — | — | 1.000 | — |
| cnn_convnext | report_figure | not_visible | 2 | 0.146 | [0.146, 0.146] | 0.211 | 0.667 | — |
| cnn_convnext | report_figure | not_reported | 4 | 0.120 | [-0.042, 0.281] | 0.153 | 0.533 | 0.000 |
| brightness | survey_product | all | 5 | -0.171 | [-0.188, -0.146] | 0.978 | 0.542 | 0.667 |
| brightness | survey_product | visible | 1 | -0.083 | [-0.083, -0.083] | 0.712 | 0.500 | — |
| brightness | survey_product | not_visible | 2 | -0.188 | [-0.188, -0.188] | 1.000 | 0.500 | — |
| brightness | survey_product | not_reported | 3 | -0.188 | [-0.250, -0.125] | 1.000 | 0.571 | 0.667 |
| brightness | report_figure | all | 8 | -0.135 | [-0.188, -0.070] | 0.984 | 0.500 | 0.400 |
| brightness | report_figure | visible | 5 | -0.108 | [-0.175, -0.013] | 0.893 | 0.500 | — |
| brightness | report_figure | not_visible | 3 | -0.097 | [-0.250, 0.146] | 0.807 | 0.222 | — |
| brightness | report_figure | not_reported | 3 | -0.188 | [-0.250, -0.125] | 1.000 | 0.667 | 0.400 |

## Lenient: paired contrasts

| Reader | Contrast | Δ | 95% CI | Features | Interpretation | Abstention (group 1 / 2) |
|---|---|---:|---|---:|---|---|
| gpt61_sol | C1 | -0.000 | [-0.130, 0.148] | 9 | no clear difference | 0.000 / 0.093 |
| gpt61_sol | C2 | -0.056 | [-0.167, 0.000] | 3 | no clear difference | 0.000 / 0.000 |
| gpt61_sol | C3 F5 | 0.056 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gpt61_sol | C3 F8 | -0.083 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gpt61_sol | C4 | -0.074 | [-0.160, 0.000] | 9 | no clear difference | 0.000 / 0.067 |
| gpt61_sol | C5 | 0.000 | [0.000, 0.000] | 8 | no clear difference | 0.148 / 0.037 |
| gpt61_sol | C6 | 0.043 | [-0.031, 0.164] | 9 | no clear difference | 0.030 / 0.076 |
| opus55 | C1 | -0.105 | [-0.210, 0.000] | 9 | no clear difference | 0.000 / 0.037 |
| opus55 | C2 | 0.006 | [-0.315, 0.333] | 3 | no clear difference | 0.000 / 0.074 |
| opus55 | C3 F5 | 0.222 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| opus55 | C3 F8 | 0.056 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| opus55 | C4 | 0.000 | [-0.136, 0.111] | 9 | no clear difference | 0.000 / 0.000 |
| opus55 | C5 | 0.025 | [0.000, 0.074] | 9 | no clear difference | 0.074 / 0.000 |
| opus55 | C6 | -0.056 | [-0.150, 0.015] | 9 | no clear difference | 0.000 / 0.030 |
| gpt6_astra | C1 | -0.010 | [-0.031, 0.000] | 8 | no clear difference | 0.000 / 0.185 |
| gpt6_astra | C2 | -0.028 | [-0.083, 0.000] | 3 | no clear difference | 0.000 / 0.000 |
| gpt6_astra | C3 F5 | 0.000 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gpt6_astra | C3 F8 | -0.167 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gpt6_astra | C4 | -0.014 | [-0.042, 0.000] | 8 | no clear difference | 0.111 / 0.100 |
| gpt6_astra | C5 | 0.000 | [0.000, 0.000] | 7 | no clear difference | 0.259 / 0.111 |
| gpt6_astra | C6 | -0.019 | [-0.069, 0.013] | 8 | no clear difference | 0.091 / 0.152 |
| gemini38_flash | C1 | -0.056 | [-0.139, 0.000] | 8 | no clear difference | 0.133 / 0.315 |
| gemini38_flash | C2 | -0.037 | [-0.111, 0.000] | 3 | no clear difference | 0.000 / 0.111 |
| gemini38_flash | C3 F5 | 0.000 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| gemini38_flash | C3 F8 | 0.000 | — | 1 | direction only; no interval | 0.167 / 0.500 |
| gemini38_flash | C4 | 0.000 | [0.000, 0.000] | 6 | no clear difference | 0.519 / 0.267 |
| gemini38_flash | C5 | 0.000 | [0.000, 0.000] | 7 | no clear difference | 0.333 / 0.296 |
| gemini38_flash | C6 | 0.014 | [-0.029, 0.071] | 7 | no clear difference | 0.333 / 0.258 |
| cnn_convnext | C1 | — | — | 0 | not available | 1.000 / 0.444 |
| cnn_convnext | C2 | — | — | 0 | not available | 1.000 / 0.667 |
| cnn_convnext | C3 F5 | — | — | 0 | not available | 1.000 / 1.000 |
| cnn_convnext | C3 F8 | — | — | 0 | not available | 1.000 / 0.500 |
| cnn_convnext | C4 | 0.000 | [0.000, 0.000] | 5 | no clear difference | 0.444 / 0.400 |
| cnn_convnext | C5 | 0.000 | [0.000, 0.000] | 4 | no clear difference | 0.556 / 0.333 |
| cnn_convnext | C6 | 0.000 | [0.000, 0.000] | 6 | no clear difference | 0.500 / 0.545 |
| brightness | C1 | 0.111 | [-0.167, 0.500] | 3 | no clear difference | 0.500 / 0.500 |
| brightness | C2 | 0.250 | [0.000, 0.500] | 2 | no clear difference | 0.500 / 0.222 |
| brightness | C3 F5 | — | — | 0 | not available | 1.000 / 1.000 |
| brightness | C3 F8 | 0.083 | — | 1 | direction only; no interval | 0.000 / 0.000 |
| brightness | C4 | -0.250 | [-0.500, 0.000] | 4 | no clear difference | 0.444 / 0.600 |
| brightness | C5 | -0.111 | [-0.333, 0.000] | 3 | no clear difference | 0.444 / 0.556 |
| brightness | C6 | -0.011 | [-0.033, 0.000] | 5 | no clear difference | 0.545 / 0.545 |

## Lenient: source and visibility

| Reader | Source | Visibility | Features | L | 95% CI | p | Abstention | False alarm |
|---|---|---|---:|---:|---|---:|---:|---:|
| gpt61_sol | survey_product | all | 10 | 0.028 | [0.003, 0.054] | 0.060 | 0.028 | 0.444 |
| gpt61_sol | survey_product | visible | 2 | 0.090 | [-0.007, 0.188] | 0.092 | 0.000 | — |
| gpt61_sol | survey_product | not_visible | 3 | 0.030 | [-0.035, 0.062] | 0.283 | 0.000 | — |
| gpt61_sol | survey_product | not_reported | 8 | 0.036 | [-0.005, 0.088] | 0.116 | 0.048 | 0.444 |
| gpt61_sol | report_figure | all | 9 | 0.030 | [-0.018, 0.073] | 0.056 | 0.049 | 0.200 |
| gpt61_sol | report_figure | visible | 9 | 0.021 | [-0.030, 0.062] | 0.283 | 0.000 | — |
| gpt61_sol | report_figure | not_visible | 3 | 0.104 | [0.062, 0.188] | <0.001 | 0.000 | — |
| gpt61_sol | report_figure | not_reported | 7 | 0.009 | [-0.125, 0.116] | 0.448 | 0.111 | 0.200 |
| opus55 | survey_product | all | 10 | -0.015 | [-0.103, 0.045] | 0.862 | 0.000 | 0.667 |
| opus55 | survey_product | visible | 2 | 0.076 | [-0.035, 0.188] | 0.153 | 0.000 | — |
| opus55 | survey_product | not_visible | 3 | 0.030 | [-0.035, 0.062] | 0.302 | 0.000 | — |
| opus55 | survey_product | not_reported | 8 | -0.027 | [-0.141, 0.067] | 0.917 | 0.000 | 0.667 |
| opus55 | report_figure | all | 9 | -0.003 | [-0.058, 0.040] | 0.604 | 0.039 | 0.467 |
| opus55 | report_figure | visible | 9 | -0.041 | [-0.113, 0.025] | 0.956 | 0.000 | — |
| opus55 | report_figure | not_visible | 3 | -0.032 | [-0.271, 0.113] | 0.863 | 0.074 | — |
| opus55 | report_figure | not_reported | 7 | 0.064 | [0.011, 0.125] | 0.006 | 0.044 | 0.467 |
| gpt6_astra | survey_product | all | 10 | 0.055 | [0.022, 0.094] | <0.001 | 0.083 | 0.000 |
| gpt6_astra | survey_product | visible | 2 | 0.076 | [-0.035, 0.188] | 0.167 | 0.000 | — |
| gpt6_astra | survey_product | not_visible | 3 | 0.104 | [0.062, 0.188] | 0.015 | 0.000 | — |
| gpt6_astra | survey_product | not_reported | 8 | 0.063 | [0.016, 0.112] | 0.015 | 0.143 | 0.000 |
| gpt6_astra | report_figure | all | 9 | 0.073 | [0.032, 0.119] | <0.001 | 0.098 | 0.267 |
| gpt6_astra | report_figure | visible | 9 | 0.067 | [0.028, 0.109] | 0.004 | 0.000 | — |
| gpt6_astra | report_figure | not_visible | 3 | 0.104 | [0.062, 0.188] | 0.002 | 0.000 | — |
| gpt6_astra | report_figure | not_reported | 6 | 0.073 | [0.010, 0.146] | 0.017 | 0.222 | 0.267 |
| gemini38_flash | survey_product | all | 8 | 0.056 | [0.023, 0.102] | 0.004 | 0.319 | 0.000 |
| gemini38_flash | survey_product | visible | 2 | 0.188 | [0.188, 0.188] | 0.021 | 0.083 | — |
| gemini38_flash | survey_product | not_visible | 3 | 0.012 | [-0.090, 0.062] | 0.541 | 0.111 | — |
| gemini38_flash | survey_product | not_reported | 6 | 0.073 | [0.010, 0.135] | 0.051 | 0.476 | 0.000 |
| gemini38_flash | report_figure | all | 9 | 0.060 | [0.028, 0.093] | <0.001 | 0.235 | 0.200 |
| gemini38_flash | report_figure | visible | 8 | 0.015 | [-0.037, 0.056] | 0.399 | 0.133 | — |
| gemini38_flash | report_figure | not_visible | 3 | 0.104 | [0.062, 0.188] | 0.013 | 0.111 | — |
| gemini38_flash | report_figure | not_reported | 7 | 0.080 | [0.027, 0.143] | 0.011 | 0.378 | 0.200 |
| cnn_convnext | survey_product | all | 6 | 0.083 | [0.042, 0.135] | 0.156 | 0.542 | 0.000 |
| cnn_convnext | survey_product | visible | 0 | — | — | — | 1.000 | — |
| cnn_convnext | survey_product | not_visible | 2 | 0.062 | [0.062, 0.062] | 0.666 | 0.333 | — |
| cnn_convnext | survey_product | not_reported | 4 | 0.094 | [0.031, 0.156] | 0.232 | 0.500 | 0.000 |
| cnn_convnext | report_figure | all | 6 | 0.083 | [0.042, 0.135] | 0.075 | 0.706 | 0.000 |
| cnn_convnext | report_figure | visible | 0 | — | — | — | 1.000 | — |
| cnn_convnext | report_figure | not_visible | 2 | 0.062 | [0.062, 0.062] | 0.536 | 0.667 | — |
| cnn_convnext | report_figure | not_reported | 4 | 0.094 | [0.031, 0.156] | 0.144 | 0.533 | 0.000 |
| brightness | survey_product | all | 5 | -0.017 | [-0.104, 0.050] | 0.702 | 0.542 | 0.000 |
| brightness | survey_product | visible | 1 | 0.021 | [0.021, 0.021] | 0.755 | 0.500 | — |
| brightness | survey_product | not_visible | 2 | -0.062 | [-0.188, 0.062] | 0.877 | 0.500 | — |
| brightness | survey_product | not_reported | 3 | 0.000 | [-0.062, 0.062] | 0.698 | 0.571 | 0.000 |
| brightness | report_figure | all | 8 | 0.001 | [-0.094, 0.078] | 0.589 | 0.500 | 0.000 |
| brightness | report_figure | visible | 5 | -0.004 | [-0.075, 0.050] | 0.705 | 0.500 | — |
| brightness | report_figure | not_visible | 3 | -0.062 | [-0.438, 0.188] | 0.804 | 0.222 | — |
| brightness | report_figure | not_reported | 3 | 0.028 | [0.000, 0.062] | 0.709 | 0.667 | 0.000 |

## Description coding

v2 descriptions were not coded.

| Reader | Coded | AI-coded | Human-coded | Specific false | Generic | Modern confusion |
|---|---:|---:|---:|---:|---:|---:|
| gpt61_sol | 0/66 | 0 | 0 | — | — | — |
| opus55 | 0/66 | 0 | 0 | — | — | — |
| gpt6_astra | 0/66 | 0 | 0 | — | — | — |
| gemini38_flash | 0/66 | 0 | 0 | — | — | — |
