# Methods: v2

Data through: 2026-11-04T06:14:16.391852Z.
Lock: `protocol_1`. Seed: 20261102.

Item and key manifest:
```json
{
  "counts": {
    "background": 8,
    "dev": 2,
    "feature": 58
  },
  "items_sha256": "cf6abfe20c63691dc246de0dcbeffc85773024145f2ccf4fa7743d78dcf3af0b",
  "keys_sha256": "dfb872ddc7bee2838b7ba138663f455f3503b38c93d07d65cd9a2d869480e320",
  "seed": 20261102,
  "set": "v2",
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
v2 descriptions were not coded.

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
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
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
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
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
  "n_expected": 198,
  "n_features": 10,
  "n_features_with_lift": 10,
  "n_records": 198,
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
  "dev": 28
}
```

## Limits

Only a small number of known features is available; intervals can be wide. Background windows are 60 m, smaller than many feature windows, and may overlap feature windows.
An unkeyed selection is an archaeological candidate, not a discovery. A score near chance is a valid pilot result.
Strict keys may undercount visible known earthworks. The lenient results are shown alongside the primary strict results.
The multi-layer v2 results are the current results and the tuning baseline. The D10 figures will be decided after tuning.
Qwen and Gemma are deferred to Phase L; no local-model comparison is claimed.
Examples show up to three distinct hit items and three failure items per reader; fewer are shown when unavailable.
Gemini 3.8 Flash uses high reasoning effort. Its CLI finish submission is recorded as structured output only when the original schema, parameters, structured_output and successful JSON response agree and validate; image-path checks and all other resource-tool checks remain enforced. Earlier diagnostics are retained. Gemini high, Astra xhigh and the medium settings of Sol and Claude differ in reasoning effort, so differences cannot be attributed to model identity alone.
GPT-6-Astra was added after the original v1 run at Jiajie's request. Its xhigh (Extra High) reasoning differs from the medium setting of GPT-6.1-Sol and Claude; differences cannot be attributed to model identity alone. Existing readers' scored outputs were reused under the same lock.

## v2 inputs and registered analysis

Analysis plan SHA-256: `3c0a019809a8f5e2a6cfd1224c1a8e6c84721babe4d62f037d463b180507b193`.
ASE Report 2024128, Figures 3–7, PDF SHA-256: `694e3a1537afe05d3457a1029d1dc5ac7f526944056cd4067a5b6d5bacd6ccec`.
Image XRefs and soft masks were decoded separately from the report's vector annotations. Racetrack strips were composited by mask. GeoTIFFs share the Figure 5(a) pixel size.
Reference registration uses the report grid as a seed, gradient template matching against BNG survey products, a similarity fit and separate held-out blocks. No score inputs or reader selections were used to adjust registration.
Grey figure panels use the prompt's default lighter-means-higher assumption. The direction cannot be verified from the panels themselves.
Figure 7(c) and (e) use identical raster and mask data. The selected identity is bgndre_dec; same-product threshold 0.978; D9 correlation 0.111. Same decoded RGB and mask hashes; caption and ASE 2024128 §4.3.11 identify Fig. 7(e); compare all December rasters against the same-product threshold.
DEM: December 2023 or April 2024 (flight not stated). Mask IoU not discriminating; Figure 3 title and legend do not identify a flight. Month is a technical placeholder. IoU: December 0.9961, April 0.9785. Best lighting fit 55°, r=0.294; opposite r=-0.062. Lighting label: unconfirmed.
December RGB display: VRT RGBA Byte, round to nearest. The VRT vs F8 QA crop maximum absolute difference was 1 grey level(s).
See data_sources/report_figures/manifest.json for full registration evidence and data/qa/v2/registration_review.md for common-window checks.

| Layer | Preparation gate | Applied shift (east, north; m) | Evidence |
|---|---|---|---|
| apr_rgb | used | (0.0, 0.0) | Expansion QA / PLAN-V2 §1.1 |
| dec_rgb | used | (0.0, 0.0) | Expansion QA / PLAN-V2 §1.1 |
| nir_apr | used | (1.998, -0.648) | Expansion QA / PLAN-V2 §1.1 |
| nir_dec | used | (0.0, 0.0) | Expansion QA / PLAN-V2 §1.1 |
| arvi_apr | used | (2.015, -0.588) | Expansion QA / PLAN-V2 §1.1 |
| ndre_apr | used | (1.997, -0.612) | Expansion QA / PLAN-V2 §1.1 |
| ndre_dec | used | (0.0, 0.0) | Expansion QA / PLAN-V2 §1.1 |
| fig_rgb_dec | pass | (0.0, 0.0) | 14 independent blocks; inherited fit RMS 0.188 px; figure phase correlation or RGB/DEM reference |
| fig_rgb_apr | pass | (0.0, 0.0) | 14 independent blocks; inherited fit RMS 0.151 px; figure phase correlation or RGB/DEM reference |
| fig_nir_dec | pass | (0.0, 0.0) | 14 independent blocks; inherited fit RMS 0.188 px; figure phase correlation or RGB/DEM reference |
| fig_nir_apr | pass | (2.0974092460602485, -0.549855930636419) | 14 independent blocks; inherited fit RMS 0.151 px; figure phase correlation or RGB/DEM reference |
| fig_ndvi_dec | pass | (0.0, 0.0) | 14 independent blocks; inherited fit RMS 0.188 px; figure phase correlation or RGB/DEM reference; no final test items |
| fig_ndvi_apr | pass | (2.063026631300415, -0.5567341972311459) | 14 independent blocks; inherited fit RMS 0.151 px; figure phase correlation or RGB/DEM reference |
| fig_gndvi_dec | drop | — | Excluded by design: no feature reported visible on this index |
| fig_gndvi_apr | drop | — | Excluded by design: no feature reported visible on this index |
| fig_osavi_dec | drop | — | Excluded by design: no feature reported visible on this index |
| fig_osavi_apr | drop | — | Excluded by design: no feature reported visible on this index |
| fig_arvi_dec | pass | (0.0, 0.0) | 14 independent blocks; inherited fit RMS 0.188 px; figure phase correlation or RGB/DEM reference |
| fig_arvi_apr | pass | (2.0698996669668612, -0.5429794076844524) | 14 independent blocks; inherited fit RMS 0.151 px; figure phase correlation or RGB/DEM reference |
| fig_re_dec | pass | (0.0, 0.0) | 14 independent blocks; inherited fit RMS 0.188 px; figure phase correlation or RGB/DEM reference |
| fig_re_apr | pass | (2.097417964274049, -0.5773750997649867) | 14 independent blocks; inherited fit RMS 0.151 px; figure phase correlation or RGB/DEM reference |
| fig_ndre_dec | drop | — | Figure 7(c) and (e) duplicate one raster; this index is unavailable |
| fig_ndre_apr | pass | (2.090530979465522, -0.5636063610762123) | 14 independent blocks; inherited fit RMS 0.151 px; figure phase correlation or RGB/DEM reference |
| fig_bgndre_dec | pass | (0.0, 0.0) | 14 independent blocks; inherited fit RMS 0.188 px; figure phase correlation or RGB/DEM reference |
| fig_bgndre_apr | pass | (2.104288384476355, -0.5704872431350794) | 14 independent blocks; inherited fit RMS 0.151 px; figure phase correlation or RGB/DEM reference |
| fig_dem | pass | (0.0, 0.0) | 26 independent blocks; inherited fit RMS 0.270 px; figure phase correlation or RGB/DEM reference |

## Reference geometry and run policy

The Figure 8 lenient key uses top and base of slope lines buffered by 2 m and previous excavation feature polygons without buffering. It excludes trenches, geophysics, Curwen projections and RCHME hachures. Known features enter the lenient key at the same minimum cell area fraction as the strict key. A background false alarm requires a selection outside the lenient key.
Figure index layers often have fewer than three other features. CNN abstentions from insufficient prototypes are structural; they do not show that the target was invisible.
After service errors the run script waits 5, 30 and then 60 minutes for successive restarts without progress, stopping that reader after 20 restarts without progress. It retries unresolved error records individually for up to three rounds, with 30 minutes between rounds. Tool use and invalid-output stops halt the affected reader.
v2 descriptions were not coded. Report-derived images are limited to this local test and authorised reading services; external report or public demonstration use requires separate ASE agreement.

Run log:
```text
brightness finished; unresolved errors: 0 2026-11-03T20:36:17Z
cnn_convnext finished; unresolved errors: 0 2026-11-03T20:36:22Z
opus55 finished; unresolved errors: 0 2026-11-03T20:53:34Z
gpt61_sol finished; unresolved errors: 0 2026-11-03T20:59:30Z
gpt6_astra finished; unresolved errors: 0 2026-11-03T23:06:26Z
gemini38_flash halted: Run stopped: Reader gemini38_flash: disallowed tool use; record retained 2026-11-03T23:11:52Z
all done 2026-11-03T23:11:52Z
gemini38_flash continuation started 2026-11-03T23:57:50Z
gemini38_flash finished; unresolved errors: 0 2026-11-04T06:14:16Z
all done 2026-11-04T06:14:16Z
```

## Post-registration clarifications

These clarifications were made on 2026-11-04, after all scored runs. They change no registered contrast, reader record, key or image.

- **Interval rule.** "Excludes 0" is applied with the tolerance of 1e-12 that the permutation test already uses. The strict C2 label for Opus changes from higher to no clear difference, because its lower bound of 2.8 × 10⁻¹⁷ is a rounding artefact.
- **Contrasts with one feature.** A bootstrap over one feature returns the same value in every resample, so its interval has zero width. C3 F5 and C3 F8 therefore report the direction of Δ without an interval.
- **Lenient key coverage.** Lenient keys cover 13 to 16 of the 16 cells on feature items (mean 14.60) and 9 to 15 on background items (mean 12.75). F2, F4, F9 and F10 cover all 16 cells, so their lenient lift is 0 whatever the selection. Lenient results cannot separate readers and are reported for reference only; the strict key is primary. The strict key remains primary, as registered.
- **Gemini continuation.** After the first stop, the Antigravity adapter was changed on 2026-11-03 at 23:56 UTC. It accepts a successful reply that renders one structured answer as both fenced and plain JSON only when the schema, tool arguments, structured output and every rendered JSON object agree. Run `1cdf4f27-5607-446f-be3f-bbb204b9acc6` was admitted after offline revalidation; its original JSONL record is unchanged. A code fence appeared in 1 of 289 Gemini records across v1 and v2.
- **Position checks.** Added after scoring because key cells cluster near the centre of the grid; see Position checks (post hoc). They use the strict key only and sit alongside the registered L, intervals and p values.

## Position checks (post hoc)

Added on 2026-11-04 after scoring; not part of the analysis fixed before scoring. Strict keys only. In this set each feature has one window and one strict key.

- **Centre reference.** The expected lift of selections drawn at random from the four central cells C = {B2, C2, B3, C3}: |C ∩ K|/4 − |K|/16 for each item, averaged like L, with a bootstrap over features.
- **L from position alone.** Each run's selections are scored against the strict keys of the other features in the set, each feature weighted equally, and averaged like L.
- **Lift beyond position.** L minus L from position alone within each feature, averaged over features, with a bootstrap over features (10,000 resamples, seed 20261102).
- **p, positions kept.** Each reader's selections are reassigned at random among its own feature runs that made selections, with keys fixed (10,000 permutations, seed 20261102). This keeps the reader's preference for particular cells. The p in the main table instead compares with uniformly random cells.
- **Several readers.** With k readers, p below 0.05/k is treated as clear evidence (a Bonferroni correction).
