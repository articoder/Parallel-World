# Reading Bench

Reading Bench tests how well current AI tools find and describe known archaeological features on drone images of Whitehawk Camp. Each test image carries a four by four grid. A tool may pick up to three squares or none, and its picks are scored against the features mapped by Archaeology South-East, after removing each tool's habit of favouring particular squares. The tools are everyday AI assistants, example-matching vision models (ConvNeXt, a convolutional neural network, and three DINOv3 vision transformers) and a simple brightness rule. Three test rounds were run, and the reports rest on the third, completed on 5 November 2026.

This folder holds what is needed to read and check that work: the code, the scoring protocol, every saved reply, the scores and charts, the follow-up checks and the reports. Material from Archaeology South-East is handled separately (see [Data and permissions](#data-and-permissions)). The website built from this folder is published at [articoder.github.io/Parallel-World](https://articoder.github.io/Parallel-World/).

## Reports

| Report | File |
|---|---|
| Technical report, draft awaiting team review | [technical-results-draft.md](report/technical-results-draft.md) |
| Project progress | [progress-v2.md](report/progress-v2.md) |

GitHub displays these Markdown reports directly, with their tables and charts. Figures 3, 4, 6 and 7 of the technical report show survey images, so they appear only where the survey images are included.

## Interactive website

The website shows each tool's picks image by image, the score charts and both reports, in English or Chinese. It is built from this folder and opens straight from the file, with no server:

```bash
conda env create -f environment.yml
conda run -n readbench python -m readbench.export_web            # English, writes exports/local-web
conda run -n readbench python -m readbench.export_web --lang zh  # Chinese and English, writes exports/local-web-zh
```

The Chinese build is one page, `index.html`, that opens in Chinese and also shows the English build's content. A language link at the right of the header changes the language within the page, so the browser keeps its zoom, and the round, image layer, attempt and place on the page stay as they were. The address then carries `?lang=en`, so a reload stays in English.

The build reads the survey images in `data/items` and the mapped feature outlines named in `config/site.yaml`, so it runs only on a machine that holds the shared survey data. The output folder must not exist yet.

The scores, tables and charts of each round come from `conda run -n readbench python -m readbench score --set v3` (or `v1`, `v2`). It reads the saved replies and answer keys held here, and it also draws example figures on the survey images, so it too needs the shared survey data.

## What is where

| Path | Contents |
|---|---|
| `config/` | Survey layers, the tools and their settings, prompts and the scoring protocol |
| `readbench/` | The Python package: test images, tool runs, scoring, the local server and the website exporter; `zh.py` holds the Chinese translation of the website |
| `web/` | The page served by `python -m readbench serve` and copied into the offline website |
| `data/` | Item lists, answer keys, protocol locks, grid checks, alignment check records, description coding, and the vectors that the vision models computed for each square |
| `runs/` | Every saved reply from every tool, with run logs |
| `results/` | For each round: scorecard, methods note, every scored reply as CSV, and the charts; the analysis plan fixed before round 3 was scored is `results/v3/analysis_plan.md` |
| `diagnostics/` | Follow-up checks after the main round, one folder per check, named by date |
| `exports/reader-results/` | The saved replies and scores of GPT-6.2-Astra Max, shown on the website for reference |
| `report/` | The reports and their figures |
| `data_sources/` | Scripts used to inspect the shared survey files and to recover the layers of the report plates |
| `scripts/` | Checks of the numbers quoted in the reports and the website, run scripts, and `publish_github.py`, which copies this folder to the public repository |
| `tests/` | Automated tests: `conda run -n readbench python -m pytest` |

## Data and permissions

The two drone surveys (December 2023 and April 2024), the plates of ASE Report 2024128 and the pre-excavation interpretation layer come from Archaeology South-East. The test images cut from them, the report figures that show them, and the English website, which also draws the mapped outlines, are published only when `scripts/publish_github.py` runs with `--with-ase`; the public copy has included them since 10 December 2026 for the project team's review.

These are never published: the raw survey rasters and the interpretation layer, the intermediate images made from the surveys (tiles, alignment overlays, prompt examples and example figures), the inventory of the shared survey folder, the working plans for each stage and their addenda (in Chinese), the Chinese editions of the reports and of the website, and the vision model weights (the DINOv3 weights come under Meta's own licence). Notes that point to these files show missing images or links that do not open on GitHub.

The saved replies are the outputs of the services named in each run record, kept as returned. No licence is granted for reuse; ask the project team first.
