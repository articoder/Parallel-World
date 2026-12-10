# Methods: v3

GPT-6.2-Astra · Max was added to the displayed results from the exploratory run on 21 November 2026. The table includes its 198 replies to the original images and the standard prompt. The registered comparisons and the group of readers used for the position test retain their original scope. The diagnostic source is `diagnostics/2026-11-21-astra62-max`.

Data through: 2026-11-21T17:18:49.335606+00:00.
Lock: `protocol_2`. Seed: 20261102.

Item and key manifest:
```json
{
  "counts": {
    "background": 8,
    "dev": 2,
    "feature": 58
  },
  "derived_from": "v2",
  "items_sha256": "7317f1e89fcf378ac2fe88a79cf81ca3fc84783eb559d1562a561076b679ba84",
  "keys_sha256": "dfb872ddc7bee2838b7ba138663f455f3503b38c93d07d65cd9a2d869480e320",
  "seed": 20261102,
  "set": "v3",
  "skipped": [
    {
      "feature": 4,
      "layer": "dec_rgb",
      "max_valid_frac": 0.968,
      "reason": "insufficient_coverage"
    },
    {
      "feature": 4,
      "layer": "arvi_apr",
      "max_valid_frac": 0.9618,
      "reason": "insufficient_coverage"
    },
    {
      "feature": 4,
      "layer": "fig_rgb_apr",
      "max_valid_frac": 0.9788,
      "reason": "insufficient_coverage"
    },
    {
      "feature": 4,
      "layer": "fig_rgb_dec",
      "max_valid_frac": 0.9683,
      "reason": "insufficient_coverage"
    },
    {
      "feature": 4,
      "layer": "fig_ndvi_apr",
      "max_valid_frac": 0.9622,
      "reason": "insufficient_coverage"
    },
    {
      "feature": 4,
      "layer": "fig_ndvi_dec",
      "max_valid_frac": 0.9776,
      "reason": "insufficient_coverage"
    },
    {
      "feature": 4,
      "layer": "fig_arvi_apr",
      "max_valid_frac": 0.9623,
      "reason": "insufficient_coverage"
    },
    {
      "feature": 4,
      "layer": "fig_arvi_dec",
      "max_valid_frac": 0.9678,
      "reason": "insufficient_coverage"
    }
  ]
}
```

Frozen file hashes:
```json
{
  "config/features.yaml": "2a8dadbb13f6d442fec58c80ca88d9d7d82d0257b331c3152489fb6af8f48790",
  "config/prompts/gridcheck_examples_v1.txt": "605faa1e9c0303ca42e39a730d5114ada2429beea0020cac5b95418866f16906",
  "config/prompts/locate_describe_v1.schema.json": "102301b481d6bf51120f3073f3187f7328f530131bff1dac50696e8689dc8c14",
  "config/prompts/locate_describe_v1.txt": "2f0ca3a3d12e48e43c27da7472f259950e20b114af7d19b654344055c8a6faa3",
  "config/prompts/locate_describe_v3.txt": "6fdf4885d358ae9e5315a2cdb9a667f65953cdf0d3ecf1bfb211931021e8c4ba",
  "config/protocol.yaml": "2f290946c741d9c500d6c4052c2c4860409fc789cf7d2e1a36c4902655e588e3",
  "data/examples/v3/manifest.json": "4534163861987d04399ead302b70a70aa3aff4daf31b6396d2de92f041900d23",
  "data/items/v3/manifest.json": "cc464d84f79818eafea920657400e352caba9c01cd87fa7e194e526db1071826",
  "results/v3/analysis_plan.md": "eddac120050235e3ecc994136d066e5d8dfc54b41204bbf6886507421fada1f0"
}
```

## Calculation

Precision is selected-key overlap divided by selected cells; chance is the number of key cells divided by 16.
Lift and top-1 minus chance are averaged over non-abstaining repeats, then items, then features.
Fully abstaining features have no localisation score; their absence is reported in coverage counts.
The 95% interval resamples whole feature clusters (10,000 replicates).
The permutation test replaces each non-abstaining selection by an equally sized random cell subset (10,000 replicates); p=(1+exceedances)/(1+replicates).
Stability is mean pairwise set Jaccard; two abstentions score one, one abstention scores zero.
Abstention rates use valid feature runs; false alarm rates use valid background runs.
Invalid outputs, tool violations and errors receive no localisation score. Exclusion categories can overlap.
An explicit retry_of record replaces only its linked service-error attempt for the same run identity. The original error stays in the JSONL log and is counted under ignored.superseded_error. Other duplicates remain ignored; successful attempts and tool violations cannot be replaced through this path.
Description coding is limited to valid first-repeat multimodal runs. Missing codes are excluded from denominators.
AI visual coding: 264 descriptions are attributed to AI; 0 to human coders. No independent human validation is claimed for the AI annotations. The implementation chat had access to answer keys and some prior model replies; hiding reader labels in review packets does not make this an independent blind assessment. These binary labels are visual interpretations, not archaeological ground truth. Inter-coder agreement has not been measured. The AI coder and the Sol and Astra readers are from the same provider. The closing-session codes supplement the original analysis plan, which did not include description coding.

## Baselines and isolation

The brightness baseline uses Y=0.299R+0.587G+0.114B on colour tiles, fits a least-squares plane to 20,000 valid pixels, and compares cell-median residuals using robust z scores. It selects up to three cells with |z| >= 2.0. Flat images or no threshold crossings cause abstention.
The prototype readers use frozen pretrained backbones, not fine-tuned detectors. Clean cells use each backbone's own timm preprocessing and their embeddings are L2-normalised. Feature and background prototypes use the same layer, exclude the target feature and overlapping reference windows, and require at least three other features for cnn_convnext, one for the other v3 CNN readers. Cells are ranked by feature cosine similarity minus background cosine similarity; up to three positive-score cells are selected. Insufficient independent references cause abstention (no_prototype), not an invalid output.
Each multimodal call uses a new process and a neutral image.png in a fresh temporary directory. Tuned readers additionally receive example_1.png and example_2.png with other disjoint features' keys; the target's key is never supplied. Model identifiers, settings and CLI versions are recorded per run. Claude uses local JSON validation after its CLI rejected the original schema flag. Per-call prompt hashes are retained in runs_scored.csv; the template hash is in the lock above.
Source rasters are rendered in EPSG:27700 using the locally installed OSTN15 transformation. Registration diagnostics are relative checks and do not establish absolute positional accuracy.

## Readers and checks

### brightness
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "rule",
  "n_expected": 66,
  "n_features": 10,
  "n_features_with_lift": 8,
  "n_records": 66,
  "provenance": [],
  "route": "brightness",
  "settings": {
    "z_threshold": 2.0
  },
  "tool_versions": [
    "brightness v1; numpy 2.5.4"
  ]
}
```

### cnn_convnext
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "convnext_base.fb_in22k",
  "n_expected": 66,
  "n_features": 10,
  "n_features_with_lift": 6,
  "n_records": 66,
  "provenance": [
    {
      "backbone": "convnext_base.fb_in22k",
      "device": "mps",
      "torch_version": "2.15.0",
      "weights_sha256": "0f09df05894c7fd1e78569daaae9e839a7b3bc5666587a08ba1d8e8cea63a8a4"
    }
  ],
  "route": "cnn_prototype",
  "settings": {
    "device": "mps",
    "input_px": 224,
    "min_other_features": 3
  },
  "tool_versions": [
    "convnext_base.fb_in22k; torch 2.15.0"
  ]
}
```

### cnn_convnext_min1
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "convnext_base.fb_in22k",
  "n_expected": 66,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 66,
  "provenance": [
    {
      "backbone": "convnext_base.fb_in22k",
      "device": "mps",
      "torch_version": "2.15.0",
      "weights_sha256": "0f09df05894c7fd1e78569daaae9e839a7b3bc5666587a08ba1d8e8cea63a8a4"
    }
  ],
  "route": "cnn_prototype",
  "settings": {
    "device": "mps",
    "input_px": 224,
    "min_other_features": 1
  },
  "tool_versions": [
    "convnext_base.fb_in22k; torch 2.15.0"
  ]
}
```

### cnn_dinov3_convnext
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "convnext_base.dinov3_lvd1689m",
  "n_expected": 66,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 66,
  "provenance": [
    {
      "backbone": "convnext_base.dinov3_lvd1689m",
      "device": "mps",
      "torch_version": "2.15.0",
      "weights_sha256": "afa69ae6094b5b04a48810de78c52c92d4cbb6d9436462f07bf36defb09e26c1"
    }
  ],
  "route": "cnn_prototype",
  "settings": {
    "device": "mps",
    "min_other_features": 1
  },
  "tool_versions": [
    "convnext_base.dinov3_lvd1689m; torch 2.15.0"
  ]
}
```

### cnn_dinov3_sat
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "vit_large_patch16_dinov3.sat493m",
  "n_expected": 66,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 66,
  "provenance": [
    {
      "backbone": "vit_large_patch16_dinov3.sat493m",
      "device": "mps",
      "torch_version": "2.15.0",
      "weights_sha256": "8d18337f766102f951ac0ca543a22536f58caeb6b6c33cfef73326f866791286"
    }
  ],
  "route": "cnn_prototype",
  "settings": {
    "device": "mps",
    "min_other_features": 1
  },
  "tool_versions": [
    "vit_large_patch16_dinov3.sat493m; torch 2.15.0"
  ]
}
```

### cnn_dinov3_vitl
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "vit_large_patch16_dinov3.lvd1689m",
  "n_expected": 66,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 66,
  "provenance": [
    {
      "backbone": "vit_large_patch16_dinov3.lvd1689m",
      "device": "mps",
      "torch_version": "2.15.0",
      "weights_sha256": "45172f209c9583c40538afc26b60a07033e6fcc2e8c30228338e6b2e932e7941"
    }
  ],
  "route": "cnn_prototype",
  "settings": {
    "device": "mps",
    "min_other_features": 1
  },
  "tool_versions": [
    "vit_large_patch16_dinov3.lvd1689m; torch 2.15.0"
  ]
}
```

### gemini38_flash
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 1,
    "total": 1
  },
  "missing": [
    [
      "item_001",
      3
    ],
    [
      "item_002",
      2
    ],
    [
      "item_002",
      3
    ],
    [
      "item_003",
      2
    ],
    [
      "item_003",
      3
    ],
    [
      "item_004",
      2
    ],
    [
      "item_004",
      3
    ],
    [
      "item_005",
      2
    ],
    [
      "item_005",
      3
    ],
    [
      "item_006",
      2
    ],
    [
      "item_006",
      3
    ],
    [
      "item_007",
      2
    ],
    [
      "item_007",
      3
    ],
    [
      "item_008",
      3
    ],
    [
      "item_009",
      2
    ],
    [
      "item_009",
      3
    ],
    [
      "item_010",
      2
    ],
    [
      "item_010",
      3
    ],
    [
      "item_011",
      2
    ],
    [
      "item_011",
      3
    ],
    [
      "item_012",
      2
    ],
    [
      "item_012",
      3
    ],
    [
      "item_013",
      2
    ],
    [
      "item_013",
      3
    ],
    [
      "item_014",
      2
    ],
    [
      "item_014",
      3
    ],
    [
      "item_015",
      2
    ],
    [
      "item_015",
      3
    ],
    [
      "item_016",
      2
    ],
    [
      "item_016",
      3
    ],
    [
      "item_017",
      2
    ],
    [
      "item_017",
      3
    ],
    [
      "item_019",
      2
    ],
    [
      "item_019",
      3
    ],
    [
      "item_020",
      3
    ],
    [
      "item_021",
      2
    ],
    [
      "item_021",
      3
    ],
    [
      "item_022",
      2
    ],
    [
      "item_022",
      3
    ],
    [
      "item_023",
      2
    ],
    [
      "item_023",
      3
    ],
    [
      "item_024",
      2
    ],
    [
      "item_024",
      3
    ],
    [
      "item_025",
      3
    ],
    [
      "item_026",
      2
    ],
    [
      "item_026",
      3
    ],
    [
      "item_027",
      2
    ],
    [
      "item_027",
      3
    ],
    [
      "item_028",
      2
    ],
    [
      "item_028",
      3
    ],
    [
      "item_029",
      3
    ],
    [
      "item_030",
      2
    ],
    [
      "item_030",
      3
    ],
    [
      "item_031",
      3
    ],
    [
      "item_032",
      3
    ],
    [
      "item_033",
      3
    ],
    [
      "item_034",
      2
    ],
    [
      "item_034",
      3
    ],
    [
      "item_035",
      3
    ],
    [
      "item_036",
      2
    ],
    [
      "item_036",
      3
    ],
    [
      "item_037",
      2
    ],
    [
      "item_037",
      3
    ],
    [
      "item_038",
      2
    ],
    [
      "item_038",
      3
    ],
    [
      "item_039",
      2
    ],
    [
      "item_039",
      3
    ],
    [
      "item_040",
      2
    ],
    [
      "item_040",
      3
    ],
    [
      "item_041",
      2
    ],
    [
      "item_041",
      3
    ],
    [
      "item_042",
      2
    ],
    [
      "item_042",
      3
    ],
    [
      "item_043",
      2
    ],
    [
      "item_043",
      3
    ],
    [
      "item_044",
      2
    ],
    [
      "item_044",
      3
    ],
    [
      "item_045",
      2
    ],
    [
      "item_045",
      3
    ],
    [
      "item_046",
      2
    ],
    [
      "item_046",
      3
    ],
    [
      "item_047",
      2
    ],
    [
      "item_047",
      3
    ],
    [
      "item_048",
      3
    ],
    [
      "item_049",
      2
    ],
    [
      "item_049",
      3
    ],
    [
      "item_050",
      3
    ],
    [
      "item_051",
      3
    ],
    [
      "item_052",
      2
    ],
    [
      "item_052",
      3
    ],
    [
      "item_053",
      3
    ],
    [
      "item_054",
      2
    ],
    [
      "item_054",
      3
    ],
    [
      "item_055",
      2
    ],
    [
      "item_055",
      3
    ],
    [
      "item_056",
      2
    ],
    [
      "item_056",
      3
    ],
    [
      "item_057",
      2
    ],
    [
      "item_057",
      3
    ],
    [
      "item_058",
      2
    ],
    [
      "item_058",
      3
    ],
    [
      "item_059",
      2
    ],
    [
      "item_059",
      3
    ],
    [
      "item_060",
      3
    ],
    [
      "item_061",
      2
    ],
    [
      "item_061",
      3
    ],
    [
      "item_062",
      3
    ],
    [
      "item_063",
      2
    ],
    [
      "item_063",
      3
    ],
    [
      "item_065",
      2
    ],
    [
      "item_065",
      3
    ],
    [
      "item_066",
      2
    ],
    [
      "item_066",
      3
    ],
    [
      "item_067",
      2
    ],
    [
      "item_067",
      3
    ],
    [
      "item_068",
      2
    ],
    [
      "item_068",
      3
    ]
  ],
  "model": "gemini-3.8-flash-high",
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 81,
  "provenance": [],
  "route": "agy_cli",
  "settings": {
    "effort": "high"
  },
  "tool_versions": [
    "1.5.1"
  ]
}
```

### gpt61_sol_xhigh
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "gpt-6.1-sol",
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
  "provenance": [],
  "route": "codex_cli",
  "settings": {
    "codex_home": "~/.readbench/codex",
    "reasoning_effort": "xhigh"
  },
  "tool_versions": [
    "codex-cli 0.166.0"
  ]
}
```

### gpt61_sol_xhigh_tuned
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "gpt-6.1-sol",
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
  "provenance": [],
  "route": "codex_cli",
  "settings": {
    "codex_home": "~/.readbench/codex",
    "examples": {
      "k": 2,
      "policy": "lofo_disjoint_v1"
    },
    "prompt": "locate_describe_v3",
    "reasoning_effort": "xhigh"
  },
  "tool_versions": [
    "codex-cli 0.166.0"
  ]
}
```

### gpt6_astra
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "gpt-6-astra",
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
  "provenance": [],
  "route": "codex_cli",
  "settings": {
    "codex_home": "~/.readbench/codex",
    "reasoning_effort": "xhigh"
  },
  "tool_versions": [
    "codex-cli 0.166.0"
  ]
}
```

### gpt6_astra_tuned
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "gpt-6-astra",
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
  "provenance": [],
  "route": "codex_cli",
  "settings": {
    "codex_home": "~/.readbench/codex",
    "examples": {
      "k": 2,
      "policy": "lofo_disjoint_v1"
    },
    "prompt": "locate_describe_v3",
    "reasoning_effort": "xhigh"
  },
  "tool_versions": [
    "codex-cli 0.166.0"
  ]
}
```

### opus55_xhigh
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "claude-opus-5-5",
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
  "provenance": [],
  "route": "claude_cli",
  "settings": {
    "claude_config_dir": "~/.readbench/claude",
    "effort": "xhigh",
    "json_schema": false
  },
  "tool_versions": [
    "2.1.316 (Claude Code)"
  ]
}
```

### opus55_xhigh_tuned
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "claude-opus-5-5",
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
  "provenance": [],
  "route": "claude_cli",
  "settings": {
    "claude_config_dir": "~/.readbench/claude",
    "effort": "xhigh",
    "examples": {
      "k": 2,
      "policy": "lofo_disjoint_v1"
    },
    "json_schema": false,
    "prompt": "locate_describe_v3"
  },
  "tool_versions": [
    "2.1.316 (Claude Code)"
  ]
}
```

### gpt62_astra_max
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "gpt-6.2-astra",
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
  "provenance": [
    {
      "condition": "baseline",
      "diagnostic": "diagnostics/2026-11-21-astra62-max"
    }
  ],
  "route": "codex_cli",
  "settings": {
    "codex_home": "~/.readbench/codex",
    "reasoning_effort": "max"
  },
  "tool_versions": [
    "codex-cli 0.166.0"
  ]
}
```

Grid-check prompt SHA-256: `9143ec48c8ce8b446cd33038c70ab2dafc63550637e00bd2f680f26bf952a976`.

Grid checks:
```json
{
  "gemini38_flash": {
    "correct": 12,
    "n": 12,
    "passed": true
  },
  "gpt61_sol_xhigh": {
    "correct": 12,
    "n": 12,
    "passed": true
  },
  "gpt61_sol_xhigh_tuned": {
    "copied": 0,
    "correct": 12,
    "n": 12,
    "passed": true
  },
  "gpt6_astra": {
    "correct": 12,
    "n": 12,
    "passed": true
  },
  "gpt6_astra_tuned": {
    "copied": 0,
    "correct": 12,
    "n": 12,
    "passed": true
  },
  "opus55_xhigh": {
    "correct": 12,
    "n": 12,
    "passed": true
  },
  "opus55_xhigh_tuned": {
    "copied": 0,
    "correct": 12,
    "n": 12,
    "passed": true
  }
}
```

Ignored log records:
```json
{
  "dev": 54
}
```

## Limits

Only a small number of known features is available; intervals can be wide. Background windows are 60 m, smaller than many feature windows, and may overlap feature windows.
An unkeyed selection is an archaeological candidate, not a discovery. A score near chance is a valid pilot result.
Strict keys may undercount visible known earthworks. The lenient results are shown alongside the primary strict results.
v3 compares the two fixed prompts on the v2 images, with all three multimodal models at Extra High.
Local models (Qwen and Gemma) were not run; on 2026-11-06 Jiajie decided to close the experiment phase without them. No local-model comparison is claimed.
Examples show up to three distinct hit items and three failure items per reader; fewer are shown when unavailable.
Gemini 3.8 Flash was added to v3 on 2026-11-06, after the analysis plan was fixed and the other readers had been scored. It used high reasoning effort, as in v1 and v2, and the v1 prompt only: the Antigravity adapter reads a single image, so the tuned prompt with two examples was not run. Its CLI finish submission is recorded as structured output only when the original schema, parameters, structured_output and successful JSON response agree and validate; image-path checks and all other resource-tool checks remain enforced. Gemini high and the Extra High setting of the other three multimodal models differ in reasoning effort, so differences cannot be attributed to model identity alone.

## Lenient key coverage

Lenient keys cover 13 to 16 of the 16 cells on feature items (mean 14.60) and 9 to 15 on background items (mean 12.75). F2, F4, F9 and F10 cover all 16 cells, so their lenient lift is 0 whatever the selection.

## Position checks (post hoc)

Introduced after v2 scoring on 2026-11-04 and fixed before v3 scoring. Strict keys only.

- **Centre reference.** The expected lift of selections drawn at random from the four central cells C = {B2, C2, B3, C3}: |C ∩ K|/4 − |K|/16 for each item, averaged like L, with a bootstrap over features.
- **L from position alone.** Each run's selections are scored against the strict keys of the other features in the set, each feature weighted equally, and averaged like L.
- **Lift beyond position.** L minus L from position alone within each feature, averaged over features, with a bootstrap over features (10,000 resamples, seed 20261102).
- **p, positions kept.** Each reader's selections are reassigned at random among its own feature runs that made selections, with keys fixed (10,000 permutations, seed 20261102). This keeps the reader's preference for particular cells. The p in the main table instead compares with uniformly random cells.
- **Several readers.** With k readers, p below 0.05/k is treated as clear evidence (a Bonferroni correction).

## Tuned prompt and examples

Analysis plan SHA-256: `eddac120050235e3ecc994136d066e5d8dfc54b41204bbf6886507421fada1f0`. Written before the first scored v3 run.
Prompt: `config/prompts/locate_describe_v3.txt`; SHA-256: `6fdf4885d358ae9e5315a2cdb9a667f65953cdf0d3ecf1bfb211931021e8c4ba`.

Each image to read receives two example images, listed in data/examples/v3/manifest.json. Examples are feature images of other features in the same set whose windows do not overlap the image to read. An image of the same layer is preferred, then one of the same layer type, then any layer; the two examples come from different features; ties are broken by a seeded random draw. The key cells of each example are outlined in magenta on the image and listed in the prompt. Only F1 and F8 have windows clear of F2, F4, F5 and F9, so those four features always receive examples from F1 and F8.

Example counts:
```json
{
  "items": 68,
  "rank_counts": {
    "0": 87,
    "1": 21,
    "2": 28
  },
  "uses_by_feature": {
    "1": 35,
    "10": 19,
    "2": 4,
    "3": 14,
    "4": 0,
    "5": 6,
    "6": 8,
    "7": 5,
    "8": 35,
    "9": 10
  }
}
```

Outlines: magenta (RGB 255, 0, 255), 6 px wide, inset 3 px, on the existing 1080 × 1080 images.

## Primary measure

- Run value. For a valid feature run with selected cells P and strict key K, lift = |P ∩ K|/|P| − |K|/16, and L from position alone is the mean lift of the same cells on the strict keys of the other features, each feature weighted equally. A valid run that selects no cells scores 0 for both. The run value is lift minus L from position alone. Invalid runs, tool calls and service errors are excluded.
- Feature value. The mean run value over the runs of an image, then over the images of a feature.
- Paired difference from reader A to reader B. The mean, over features that have both values, of the feature value of B minus that of A. Its 95% interval comes from 10,000 bootstrap resamples of features (seed 20261102), using the 2.5 and 97.5 percentiles. A difference is higher when the lower bound exceeds 1e-12, lower when the upper bound is below −1e-12, and otherwise shows no clear difference.

Abstentions are scored as zero so that a prompt cannot improve the measure by declining hard images. The position term is subtracted because key cells cluster near the grid centre and the examples come from the same keys.

## Run order

The two prompts were interleaved by repeat, in base–tuned, tuned–base, base–tuned order. Codex readers ran sequentially, Sol then Astra; Opus ran in parallel. Local readers ran first. The fixed run script allows resumptions and retries after service errors.

## Agreement with v2

- brightness: 0 differing full answers out of 66 paired items.
- cnn_convnext: 6 differing full answers out of 66 paired items.
