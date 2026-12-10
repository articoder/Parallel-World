Exploratory checks made after v3 scoring (2026-11-05 and 2026-11-06). They are not part of the analysis plan and change no registered decision.

# v3 closing exploratory checks

Strict lift minus leave-other-feature-key position lift; abstentions zero; repeats to items to features to mean.

Eligible records use the same validity, tool-use, error, manifest and identity checks as `load_scored_runs("v3")`. Intervals resample features 10,000 times with seed 20261102. Gemini, when present, is a post-plan supplement.

**Partial coverage — gemini38_flash:** 80/198 expected records are valid; 81 recorded, 1 excluded and 117 not run. Valid records by repeat: {'1': 66, '2': 14}. The run log records the stop reason; these supplementary values use the available records, with unequal repeat coverage.

## A. Position alone

Maximised strict L after inspecting keys; illustrative rules, not baselines.

| Cell | Features whose strict key includes cell | Fixed single-cell strict L |
|---|---:|---:|
| A1 | 2 | 0.013 |
| B1 | 3 | 0.113 |
| C1 | 0 | -0.188 |
| D1 | 0 | -0.188 |
| A2 | 2 | 0.013 |
| B2 | 3 | 0.113 |
| C2 | 1 | -0.087 |
| D2 | 0 | -0.188 |
| A3 | 2 | 0.013 |
| B3 | 7 | 0.512 |
| C3 | 4 | 0.212 |
| D3 | 0 | -0.188 |
| A4 | 1 | -0.087 |
| B4 | 3 | 0.113 |
| C4 | 2 | 0.013 |
| D4 | 0 | -0.188 |

Best fixed single: B3, L 0.512. Best fixed triple: B3, C3, B4, L 0.279.

Primary measure, including the brightness rule:

| Reader | Beyond position, abstentions zero [95% interval] |
|---|---:|
| gpt61_sol_xhigh | 0.040 [-0.066, 0.136] |
| opus55_xhigh | 0.023 [-0.076, 0.114] |
| gpt6_astra | 0.075 [-0.066, 0.190] |
| gemini38_flash | 0.032 [-0.119, 0.156] |
| cnn_convnext | 0.063 [0.009, 0.126] |
| cnn_convnext_min1 | 0.082 [0.034, 0.141] |
| cnn_dinov3_convnext | 0.101 [0.026, 0.200] |
| cnn_dinov3_vitl | 0.082 [0.007, 0.179] |
| cnn_dinov3_sat | 0.097 [0.022, 0.197] |
| brightness | -0.050 [-0.084, -0.022] |

## B. Pooled selection habit

Pool complete answer sets, including empty answers and repeated selections, equally across eligible feature runs; score that fixed empirical habit on each feature (as in the retained reference script).

These within-sample associations are exploratory; they do not measure independent predictive accuracy.

### gpt61_sol_xhigh

Correlation: 0.687; pooled feature runs: 174.

| Feature | Actual | Habit | Actual minus habit |
|---|---:|---:|---:|
| F1 | -0.030 | 0.033 | -0.062 |
| F2 | 0.232 | 0.060 | 0.172 |
| F3 | -0.097 | -0.142 | 0.045 |
| F4 | -0.292 | -0.154 | -0.138 |
| F5 | 0.195 | 0.144 | 0.051 |
| F6 | -0.005 | -0.066 | 0.061 |
| F7 | 0.193 | -0.013 | 0.207 |
| F8 | -0.091 | 0.079 | -0.171 |
| F9 | 0.080 | -0.051 | 0.131 |
| F10 | 0.212 | 0.111 | 0.102 |

### opus55_xhigh

Correlation: 0.846; pooled feature runs: 174.

| Feature | Actual | Habit | Actual minus habit |
|---|---:|---:|---:|
| F1 | -0.086 | -0.037 | -0.049 |
| F2 | 0.170 | 0.079 | 0.091 |
| F3 | -0.054 | -0.158 | 0.104 |
| F4 | -0.304 | -0.141 | -0.163 |
| F5 | 0.175 | 0.063 | 0.112 |
| F6 | 0.010 | 0.048 | -0.038 |
| F7 | 0.103 | 0.026 | 0.077 |
| F8 | -0.013 | 0.031 | -0.044 |
| F9 | -0.019 | -0.021 | 0.002 |
| F10 | 0.253 | 0.110 | 0.143 |

### gpt6_astra

Correlation: 0.827; pooled feature runs: 174.

| Feature | Actual | Habit | Actual minus habit |
|---|---:|---:|---:|
| F1 | 0.022 | 0.041 | -0.019 |
| F2 | 0.111 | 0.091 | 0.020 |
| F3 | -0.055 | -0.267 | 0.212 |
| F4 | -0.440 | -0.232 | -0.208 |
| F5 | 0.293 | 0.164 | 0.128 |
| F6 | -0.002 | -0.116 | 0.114 |
| F7 | 0.240 | 0.067 | 0.173 |
| F8 | 0.151 | 0.130 | 0.021 |
| F9 | 0.126 | -0.032 | 0.158 |
| F10 | 0.309 | 0.154 | 0.155 |

### gemini38_flash

Correlation: 0.837; pooled feature runs: 71.

| Feature | Actual | Habit | Actual minus habit |
|---|---:|---:|---:|
| F1 | -0.037 | -0.020 | -0.017 |
| F2 | 0.178 | 0.067 | 0.111 |
| F3 | -0.017 | -0.117 | 0.101 |
| F4 | -0.514 | -0.151 | -0.363 |
| F5 | 0.168 | 0.107 | 0.061 |
| F6 | 0.127 | 0.046 | 0.081 |
| F7 | 0.034 | -0.048 | 0.082 |
| F8 | 0.036 | 0.065 | -0.029 |
| F9 | -0.042 | -0.060 | 0.018 |
| F10 | 0.384 | 0.112 | 0.272 |

### cnn_convnext

Correlation: 0.686; pooled feature runs: 58.

| Feature | Actual | Habit | Actual minus habit |
|---|---:|---:|---:|
| F1 | 0.144 | 0.025 | 0.120 |
| F2 | 0.000 | -0.011 | 0.011 |
| F3 | 0.026 | -0.021 | 0.046 |
| F4 | 0.000 | -0.020 | 0.020 |
| F5 | 0.000 | 0.012 | -0.012 |
| F6 | 0.296 | 0.028 | 0.269 |
| F7 | 0.148 | -0.004 | 0.152 |
| F8 | 0.028 | 0.006 | 0.023 |
| F9 | 0.000 | 0.002 | -0.002 |
| F10 | -0.015 | -0.017 | 0.002 |

### cnn_convnext_min1

Correlation: -0.030; pooled feature runs: 58.

| Feature | Actual | Habit | Actual minus habit |
|---|---:|---:|---:|
| F1 | 0.100 | 0.044 | 0.056 |
| F2 | 0.015 | -0.004 | 0.019 |
| F3 | 0.026 | -0.038 | 0.064 |
| F4 | 0.116 | -0.043 | 0.159 |
| F5 | 0.021 | 0.036 | -0.015 |
| F6 | 0.296 | -0.001 | 0.297 |
| F7 | 0.148 | -0.001 | 0.149 |
| F8 | 0.028 | 0.005 | 0.024 |
| F9 | 0.081 | 0.004 | 0.077 |
| F10 | -0.015 | -0.003 | -0.013 |

### cnn_dinov3_convnext

Correlation: -0.064; pooled feature runs: 58.

| Feature | Actual | Habit | Actual minus habit |
|---|---:|---:|---:|
| F1 | 0.007 | -0.005 | 0.012 |
| F2 | -0.011 | 0.011 | -0.022 |
| F3 | 0.152 | -0.016 | 0.168 |
| F4 | 0.449 | 0.000 | 0.449 |
| F5 | 0.089 | 0.020 | 0.070 |
| F6 | 0.228 | -0.005 | 0.233 |
| F7 | 0.083 | 0.002 | 0.082 |
| F8 | -0.032 | -0.003 | -0.029 |
| F9 | -0.014 | -0.013 | -0.001 |
| F10 | 0.052 | 0.009 | 0.043 |

### cnn_dinov3_vitl

Correlation: -0.510; pooled feature runs: 58.

| Feature | Actual | Habit | Actual minus habit |
|---|---:|---:|---:|
| F1 | 0.141 | -0.007 | 0.148 |
| F2 | -0.059 | 0.066 | -0.126 |
| F3 | 0.011 | -0.064 | 0.075 |
| F4 | 0.449 | -0.053 | 0.502 |
| F5 | 0.056 | 0.046 | 0.009 |
| F6 | 0.105 | -0.045 | 0.150 |
| F7 | 0.071 | -0.007 | 0.078 |
| F8 | -0.093 | 0.015 | -0.107 |
| F9 | 0.056 | 0.013 | 0.043 |
| F10 | 0.083 | 0.035 | 0.048 |

### cnn_dinov3_sat

Correlation: -0.383; pooled feature runs: 58.

| Feature | Actual | Habit | Actual minus habit |
|---|---:|---:|---:|
| F1 | 0.163 | 0.046 | 0.117 |
| F2 | -0.030 | -0.002 | -0.027 |
| F3 | 0.048 | -0.050 | 0.098 |
| F4 | 0.486 | -0.063 | 0.549 |
| F5 | -0.005 | 0.052 | -0.057 |
| F6 | 0.031 | -0.021 | 0.052 |
| F7 | 0.000 | -0.002 | 0.002 |
| F8 | 0.145 | 0.032 | 0.112 |
| F9 | 0.013 | -0.008 | 0.021 |
| F10 | 0.114 | 0.017 | 0.097 |

## C. Per-feature primary values

| Reader | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 | F10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| gpt61_sol_xhigh | -0.030 | 0.232 | -0.097 | -0.292 | 0.195 | -0.005 | 0.193 | -0.091 | 0.080 | 0.212 |
| opus55_xhigh | -0.086 | 0.170 | -0.054 | -0.304 | 0.175 | 0.010 | 0.103 | -0.013 | -0.019 | 0.253 |
| gpt6_astra | 0.022 | 0.111 | -0.055 | -0.440 | 0.293 | -0.002 | 0.240 | 0.151 | 0.126 | 0.309 |
| gemini38_flash | -0.037 | 0.178 | -0.017 | -0.514 | 0.168 | 0.127 | 0.034 | 0.036 | -0.042 | 0.384 |
| cnn_convnext | 0.144 | 0.000 | 0.026 | 0.000 | 0.000 | 0.296 | 0.148 | 0.028 | 0.000 | -0.015 |
| cnn_convnext_min1 | 0.100 | 0.015 | 0.026 | 0.116 | 0.021 | 0.296 | 0.148 | 0.028 | 0.081 | -0.015 |
| cnn_dinov3_convnext | 0.007 | -0.011 | 0.152 | 0.449 | 0.089 | 0.228 | 0.083 | -0.032 | -0.014 | 0.052 |
| cnn_dinov3_vitl | 0.141 | -0.059 | 0.011 | 0.449 | 0.056 | 0.105 | 0.071 | -0.093 | 0.056 | 0.083 |
| cnn_dinov3_sat | 0.163 | -0.030 | 0.048 | 0.486 | -0.005 | 0.031 | 0.000 | 0.145 | 0.013 | 0.114 |

## D. CNN concentration

Leave-one-feature-out values recalculate the mean across the remaining features; they do not change the original position comparator.

### cnn_convnext

All features: 0.063; without F6 and F7: 0.023; positive features: 5/10.

| Removed feature | Remaining mean |
|---|---:|
| F1 | 0.054 |
| F2 | 0.070 |
| F3 | 0.067 |
| F4 | 0.070 |
| F5 | 0.070 |
| F6 | 0.037 |
| F7 | 0.053 |
| F8 | 0.067 |
| F9 | 0.070 |
| F10 | 0.071 |

Largest run contributions (run value / feature item count / ten features):

| Item | Feature | Layer | Report visibility | Picks | Run value | Contribution |
|---|---|---|---|---|---:|---:|
| item_032 | F6 | dec_rgb | not_visible | C2 | 1.000 | 0.017 |
| item_007 | F7 | dec_rgb | not_visible | B2 | 0.778 | 0.013 |
| item_045 | F1 | dec_rgb | not_reported | B4, B3, C1 | 0.370 | 0.007 |

### cnn_convnext_min1

All features: 0.082; without F6 and F7: 0.046; positive features: 9/10.

| Removed feature | Remaining mean |
|---|---:|
| F1 | 0.080 |
| F2 | 0.089 |
| F3 | 0.088 |
| F4 | 0.078 |
| F5 | 0.088 |
| F6 | 0.058 |
| F7 | 0.074 |
| F8 | 0.088 |
| F9 | 0.082 |
| F10 | 0.092 |

Largest run contributions (run value / feature item count / ten features):

| Item | Feature | Layer | Report visibility | Picks | Run value | Contribution |
|---|---|---|---|---|---:|---:|
| item_032 | F6 | dec_rgb | not_visible | C2 | 1.000 | 0.017 |
| item_007 | F7 | dec_rgb | not_visible | B2 | 0.778 | 0.013 |
| item_016 | F4 | apr_rgb | not_reported | A3, A1, A4 | 0.116 | 0.012 |

### cnn_dinov3_convnext

All features: 0.101; without F6 and F7: 0.087; positive features: 7/10.

| Removed feature | Remaining mean |
|---|---:|
| F1 | 0.111 |
| F2 | 0.113 |
| F3 | 0.095 |
| F4 | 0.062 |
| F5 | 0.102 |
| F6 | 0.086 |
| F7 | 0.102 |
| F8 | 0.115 |
| F9 | 0.113 |
| F10 | 0.106 |

Largest run contributions (run value / feature item count / ten features):

| Item | Feature | Layer | Report visibility | Picks | Run value | Contribution |
|---|---|---|---|---|---:|---:|
| item_016 | F4 | apr_rgb | not_reported | A1, A2, A3 | 0.449 | 0.045 |
| item_028 | F3 | dec_rgb | not_reported | A1, B1, A2 | 0.551 | 0.011 |
| item_032 | F6 | dec_rgb | not_visible | B2, C2, C1 | 0.593 | 0.010 |

### cnn_dinov3_vitl

All features: 0.082; without F6 and F7: 0.080; positive features: 8/10.

| Removed feature | Remaining mean |
|---|---:|
| F1 | 0.075 |
| F2 | 0.098 |
| F3 | 0.090 |
| F4 | 0.041 |
| F5 | 0.085 |
| F6 | 0.079 |
| F7 | 0.083 |
| F8 | 0.101 |
| F9 | 0.085 |
| F10 | 0.082 |

Largest run contributions (run value / feature item count / ten features):

| Item | Feature | Layer | Report visibility | Picks | Run value | Contribution |
|---|---|---|---|---|---:|---:|
| item_016 | F4 | apr_rgb | not_reported | A3, A1, A2 | 0.449 | 0.045 |
| item_007 | F7 | dec_rgb | not_visible | B2 | 0.778 | 0.013 |
| item_022 | F10 | dec_rgb | not_reported | C3, C1, B3 | 0.403 | 0.007 |

### cnn_dinov3_sat

All features: 0.097; without F6 and F7: 0.117; positive features: 7/10.

| Removed feature | Remaining mean |
|---|---:|
| F1 | 0.089 |
| F2 | 0.111 |
| F3 | 0.102 |
| F4 | 0.053 |
| F5 | 0.108 |
| F6 | 0.104 |
| F7 | 0.107 |
| F8 | 0.091 |
| F9 | 0.106 |
| F10 | 0.095 |

Largest run contributions (run value / feature item count / ten features):

| Item | Feature | Layer | Report visibility | Picks | Run value | Contribution |
|---|---|---|---|---|---:|---:|
| item_016 | F4 | apr_rgb | not_reported | A1, A2, A4 | 0.486 | 0.049 |
| item_045 | F1 | dec_rgb | not_reported | B4, B3 | 0.556 | 0.011 |
| item_056 | F8 | dec_rgb | not_reported | A4, D4, B4 | 0.523 | 0.007 |

## E. Reported visibility

Descriptive run-pooled values: visibility is confounded with feature and layer.

| Reader | Visibility | Items | Runs | Answered | Answer fraction | Run-pooled primary value |
|---|---|---:|---:|---:|---:|---:|
| gpt61_sol_xhigh | visible | 14 | 42 | 40 | 95.2% | 0.133 |
| gpt61_sol_xhigh | not_visible | 15 | 45 | 44 | 97.8% | 0.023 |
| gpt61_sol_xhigh | not_reported | 29 | 87 | 82 | 94.3% | 0.084 |
| opus55_xhigh | visible | 14 | 42 | 42 | 100.0% | 0.091 |
| opus55_xhigh | not_visible | 15 | 45 | 44 | 97.8% | 0.016 |
| opus55_xhigh | not_reported | 29 | 87 | 84 | 96.6% | 0.077 |
| gpt6_astra | visible | 14 | 42 | 42 | 100.0% | 0.189 |
| gpt6_astra | not_visible | 15 | 45 | 45 | 100.0% | 0.103 |
| gpt6_astra | not_reported | 29 | 87 | 71 | 81.6% | 0.140 |
| gemini38_flash | visible | 14 | 16 | 14 | 87.5% | 0.134 |
| gemini38_flash | not_visible | 15 | 19 | 16 | 84.2% | -0.024 |
| gemini38_flash | not_reported | 29 | 36 | 22 | 61.1% | 0.131 |
| cnn_convnext | visible | 14 | 14 | 0 | 0.0% | 0.000 |
| cnn_convnext | not_visible | 15 | 15 | 7 | 46.7% | 0.178 |
| cnn_convnext | not_reported | 29 | 29 | 14 | 48.3% | 0.033 |
| cnn_convnext_min1 | visible | 14 | 14 | 1 | 7.1% | -0.016 |
| cnn_convnext_min1 | not_visible | 15 | 15 | 8 | 53.3% | 0.173 |
| cnn_convnext_min1 | not_reported | 29 | 29 | 24 | 82.8% | 0.067 |
| cnn_dinov3_convnext | visible | 14 | 14 | 0 | 0.0% | 0.000 |
| cnn_dinov3_convnext | not_visible | 15 | 15 | 8 | 53.3% | 0.152 |
| cnn_dinov3_convnext | not_reported | 29 | 29 | 25 | 86.2% | 0.061 |
| cnn_dinov3_vitl | visible | 14 | 14 | 1 | 7.1% | -0.021 |
| cnn_dinov3_vitl | not_visible | 15 | 15 | 10 | 66.7% | 0.073 |
| cnn_dinov3_vitl | not_reported | 29 | 29 | 27 | 93.1% | 0.068 |
| cnn_dinov3_sat | visible | 14 | 14 | 0 | 0.0% | 0.000 |
| cnn_dinov3_sat | not_visible | 15 | 15 | 4 | 26.7% | 0.027 |
| cnn_dinov3_sat | not_reported | 29 | 29 | 23 | 79.3% | 0.099 |

## F. Open-grass control

AI visual judgements of ten April RGB windows; completed before these computations.

Open grass: 148/160 cells (92.5%); strict-key cells on open grass: 29/30 (96.7%).

Grass fraction of selected cells pools picks; same-item grass fraction weights each distinct answered feature item equally.

| Reader | Answered runs | Answered items | Grass picks / all picks | Grass pick share | Grass share in the same items |
|---|---:|---:|---:|---:|---:|
| gpt61_sol_xhigh | 166 | 57 | 373/379 | 98.4% | 92.5% |
| opus55_xhigh | 170 | 57 | 502/504 | 99.6% | 92.5% |
| gpt6_astra | 158 | 55 | 316/322 | 98.1% | 92.4% |
| gemini38_flash | 52 | 44 | 110/110 | 100.0% | 92.9% |
| cnn_convnext | 21 | 21 | 53/53 | 100.0% | 93.2% |
| cnn_convnext_min1 | 33 | 33 | 81/81 | 100.0% | 93.0% |
| cnn_dinov3_convnext | 33 | 33 | 90/90 | 100.0% | 93.4% |
| cnn_dinov3_vitl | 38 | 38 | 102/102 | 100.0% | 92.6% |
| cnn_dinov3_sat | 27 | 27 | 73/73 | 100.0% | 92.4% |

Exact uniform enumeration of all subsets of size min(number of picks, number of grass cells); no grass or CNN abstention gives zero.

| CNN | CNN value | Matched grass-random value | CNN minus grass [95% interval] | Label |
|---|---:|---:|---:|---|
| cnn_convnext | 0.063 | 0.003 | 0.060 [0.005, 0.122] | higher |
| cnn_convnext_min1 | 0.082 | 0.001 | 0.080 [0.031, 0.141] | higher |
| cnn_dinov3_convnext | 0.101 | 0.002 | 0.098 [0.025, 0.196] | higher |
| cnn_dinov3_vitl | 0.082 | 0.001 | 0.081 [0.005, 0.178] | higher |
| cnn_dinov3_sat | 0.097 | 0.001 | 0.096 [0.023, 0.195] | higher |

Unpaired grass-random rule (three cells on every feature item): 0.001 [-0.014, 0.010].

cnn_convnext: On these images, the CNN's selections within grass carry information beyond land cover. The labels were made by AI visual review and cover only ten windows.

cnn_convnext_min1: On these images, the CNN's selections within grass carry information beyond land cover. The labels were made by AI visual review and cover only ten windows.

cnn_dinov3_convnext: On these images, the CNN's selections within grass carry information beyond land cover. The labels were made by AI visual review and cover only ten windows.

cnn_dinov3_vitl: On these images, the CNN's selections within grass carry information beyond land cover. The labels were made by AI visual review and cover only ten windows.

cnn_dinov3_sat: On these images, the CNN's selections within grass carry information beyond land cover. The labels were made by AI visual review and cover only ten windows.

## Reproduction

Run `python scripts/v3_posthoc.py` with the readbench environment. During the unfinished Gemini run, `--without-gemini` excludes that reader entirely. The final deliverable uses the default command.

The three scripts under `scripts/v3_posthoc_reference/` are retained unchanged. Source hashes:

```json
{
  "PLAN-CLOSE.md": "b8ed803fabd604dc3dcb08f35af2e0457823249368cde58b504e4bbb2c8079de",
  "data/coding/landcover_v3.csv": "ca95c838f0c18b3b8a784722e7bff3bf5ee1ad66ed954285cbb898aee9c6a7ed",
  "data/items/v3/manifest.json": "cc464d84f79818eafea920657400e352caba9c01cd87fa7e194e526db1071826",
  "data/keys/v3/keys.jsonl": "dfb872ddc7bee2838b7ba138663f455f3503b38c93d07d65cd9a2d869480e320",
  "results/v3/analysis_plan.md": "eddac120050235e3ecc994136d066e5d8dfc54b41204bbf6886507421fada1f0",
  "runs/v3/brightness.jsonl": "25baac308807fa72c63f98d86a04eaefbb95dea4995f592c054ca32b6b4e415e",
  "runs/v3/cnn_convnext.jsonl": "f1ea1e7696a7534ccebbe7a372ac8a0d03d1c4fb97d3e133aac4ab864984c067",
  "runs/v3/cnn_convnext_min1.jsonl": "d5ab1b76b575c0e3bf134cfe32920c7c8f59ec5dbaae6d87ab8954504a73e2d7",
  "runs/v3/cnn_dinov3_convnext.jsonl": "ba1629da27df02dedf8a9d76fe200638667d55c4368f7cdbaa0a31c4f5566213",
  "runs/v3/cnn_dinov3_sat.jsonl": "8da742d9d7fedeb24f011dcb4b862e732ddbb4d985c81eca7c1007ff6c7571f0",
  "runs/v3/cnn_dinov3_vitl.jsonl": "38a8c0bc118ad8678ecc8726bfab7d7ea896f0082d4c7f14ffc65ca30786c0b1",
  "runs/v3/gemini38_flash.jsonl": "1265233fd631a48a5c4c8fed00673fda04ec32ab89c109fcd339849c2273149c",
  "runs/v3/gpt61_sol_xhigh.jsonl": "d46c7aa3f5aeeef86e8ec61c7914b7ba5eec3b91dbb54eea0c77dea441eca850",
  "runs/v3/gpt6_astra.jsonl": "922df339249c2052b83a304af89cc6322bae394136cd692292a50d343ea6b4cd",
  "runs/v3/opus55_xhigh.jsonl": "aff44cee37ff0796a9917b08fcd63f164f7d3cda9d9f7b42d189f5df93d90d9b",
  "scripts/v3_posthoc.py": "689603c85e4e02196e081636b488712860b315767e63f61fc2a8983e57a75a83"
}
```
