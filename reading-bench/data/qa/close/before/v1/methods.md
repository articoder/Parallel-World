# Methods: v1

Data through: 2026-11-03T04:21:22.426447Z.
Lock: `protocol_1`. Seed: 20261102.

Item and key manifest:
```json
{
  "counts": {
    "background": 8,
    "dev": 2,
    "feature": 19
  },
  "items_sha256": "d2148a006c5951ecc4a5c9d550b5b2b0d80ab414fa1c044cd2eaf825abf559b9",
  "keys_sha256": "785d0fdad321fc7ae82e36c3733d8d4f4ffd28dd235eadff629ac25aa0a90d36",
  "seed": 20261102,
  "set": "v1",
  "skipped": [
    {
      "feature": 4,
      "layer": "dec_ndre_ndvi_clr",
      "max_valid_frac": 0.9681,
      "reason": "insufficient_coverage"
    }
  ]
}
```

Frozen file hashes:
```json
{
  "config/features.yaml": "2a8dadbb13f6d442fec58c80ca88d9d7d82d0257b331c3152489fb6af8f48790",
  "config/prompts/locate_describe_v1.schema.json": "102301b481d6bf51120f3073f3187f7328f530131bff1dac50696e8689dc8c14",
  "config/prompts/locate_describe_v1.txt": "2f0ca3a3d12e48e43c27da7472f259950e20b114af7d19b654344055c8a6faa3",
  "config/protocol.yaml": "2f290946c741d9c500d6c4052c2c4860409fc789cf7d2e1a36c4902655e588e3"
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
AI visual coding: 108 descriptions are attributed to AI; 0 to human coders. No independent human validation is claimed for the AI annotations. The implementation chat had access to answer keys and some prior model replies; hiding reader labels in review packets does not make this an independent blind assessment. These binary labels are visual interpretations, not archaeological ground truth. Inter-coder agreement has not been measured.

## Baselines and isolation

The brightness baseline uses Y=0.299R+0.587G+0.114B on colour tiles, fits a least-squares plane to 20,000 valid pixels, and compares cell-median residuals using robust z scores. It selects up to three cells with |z| >= 2.0. Flat images or no threshold crossings cause abstention.
The CNN is a frozen pretrained ConvNeXt, not a fine-tuned detector. Clean cells are resized to 224 pixels and their embeddings L2-normalised. Feature and background prototypes use the same layer, exclude the target feature and overlapping reference windows, and require at least three other features. Cells are ranked by feature cosine similarity minus background cosine similarity; up to three positive-score cells are selected. Insufficient independent references cause abstention (no_prototype), not an invalid output.
Each multimodal call uses a new process and a neutral image.png in a fresh temporary directory, with no keys or feature identifiers supplied. Model identifiers, settings and CLI versions are recorded per run. Claude uses local JSON validation after its CLI rejected the original schema flag. Per-call prompt hashes are retained in runs_scored.csv; the template hash is in the lock above.
Source rasters are rendered in EPSG:27700 using the locally installed OSTN15 transformation. Registration diagnostics are relative checks and do not establish absolute positional accuracy.

## Readers and checks

### gpt61_sol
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
  "n_expected": 81,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 81,
  "provenance": [],
  "route": "codex_cli",
  "settings": {
    "codex_home": "~/.readbench/codex",
    "reasoning_effort": "medium"
  },
  "tool_versions": [
    "codex-cli 0.166.0"
  ]
}
```

### opus55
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
  "n_expected": 81,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 81,
  "provenance": [],
  "route": "claude_cli",
  "settings": {
    "claude_config_dir": "~/.readbench/claude",
    "effort": "medium",
    "json_schema": false
  },
  "tool_versions": [
    "2.1.316 (Claude Code)"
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
  "n_expected": 81,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 81,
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

### gemini38_flash
```json
{
  "excluded": {
    "errors": 0,
    "invalid_outputs": 0,
    "tool_calls": 0,
    "total": 0
  },
  "missing": [],
  "model": "gemini-3.8-flash-high",
  "n_expected": 81,
  "n_features": 10,
  "n_features_with_lift": 9,
  "n_records": 81,
  "provenance": [],
  "route": "agy_cli",
  "settings": {
    "effort": "high"
  },
  "tool_versions": [
    "1.4.12"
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
  "n_expected": 27,
  "n_features": 10,
  "n_features_with_lift": 6,
  "n_records": 27,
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
  "n_expected": 27,
  "n_features": 10,
  "n_features_with_lift": 5,
  "n_records": 27,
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

Grid-check prompt SHA-256: `9143ec48c8ce8b446cd33038c70ab2dafc63550637e00bd2f680f26bf952a976`.

Grid checks:
```json
{
  "gemini38_flash": {
    "correct": 12,
    "n": 12,
    "passed": true
  },
  "gpt61_sol": {
    "correct": 12,
    "n": 12,
    "passed": true
  },
  "gpt6_astra": {
    "correct": 12,
    "n": 12,
    "passed": true
  },
  "opus55": {
    "correct": 12,
    "n": 12,
    "passed": true
  }
}
```

Ignored log records:
```json
{
  "dev": 14,
  "superseded_error": 1
}
```

## Limits

Only a small number of known features is available; intervals can be wide. Background windows are 60 m, smaller than many feature windows, and may overlap feature windows.
An unkeyed selection is an archaeological candidate, not a discovery. A score near chance is a valid pilot result.
Strict keys may undercount visible known earthworks. The lenient results are shown alongside the primary strict results.
v1 is an early comparison using only April RGB and one December colour index, not the final multi-layer D10 result.
Qwen and Gemma are deferred to Phase L; no local-model comparison is claimed.
Examples show up to three distinct hit items and three failure items per reader; fewer are shown when unavailable.
Gemini 3.8 Flash uses high reasoning effort. Its CLI finish submission is recorded as structured output only when the original schema, parameters, structured_output and successful JSON response agree and validate; image-path checks and all other resource-tool checks remain enforced. Earlier diagnostics are retained. Gemini high, Astra xhigh and the medium settings of Sol and Claude differ in reasoning effort, so differences cannot be attributed to model identity alone.
GPT-6-Astra was added after the original v1 run at Jiajie's request. Its xhigh (Extra High) reasoning differs from the medium setting of GPT-6.1-Sol and Claude; differences cannot be attributed to model identity alone. Existing readers' scored outputs were reused under the same lock.

## Lenient key coverage

Lenient keys cover 13 to 16 of the 16 cells on feature items (mean 14.84) and 0 to 16 on background items (mean 11.50). F2, F4, F9 and F10 cover all 16 cells, so their lenient lift is 0 whatever the selection. Lenient results cannot separate readers and are reported for reference only; the strict key is primary.

## Position checks (post hoc)

Added on 2026-11-04 after scoring; not part of the analysis fixed before scoring. Strict keys only. In this set each feature has one window and one strict key.

- **Centre reference.** The expected lift of selections drawn at random from the four central cells C = {B2, C2, B3, C3}: |C ∩ K|/4 − |K|/16 for each item, averaged like L, with a bootstrap over features.
- **L from position alone.** Each run's selections are scored against the strict keys of the other features in the set, each feature weighted equally, and averaged like L.
- **Lift beyond position.** L minus L from position alone within each feature, averaged over features, with a bootstrap over features (10,000 resamples, seed 20261102).
- **p, positions kept.** Each reader's selections are reassigned at random among its own feature runs that made selections, with keys fixed (10,000 permutations, seed 20261102). This keeps the reader's preference for particular cells. The p in the main table instead compares with uniformly random cells.
- **Several readers.** With k readers, p below 0.05/k is treated as clear evidence (a Bonferroni correction).
