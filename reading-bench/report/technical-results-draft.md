# Reading Bench: Whitehawk Camp AI image results and guidance for future surveys

12 December 2026  
Prepared by Jiajie Zhang with AI assistance

This report summarises our AI image tests on Whitehawk Camp drone surveys, explains why current AI tools behaved as they did, and turns those lessons into practical guidance for future drone flights, archaeological labelling and workshop activities. Full numerical tables and feature-by-feature charts sit in [Reference](#/reference), and individual AI readings can be inspected in [Compare readings](#/compare).

## 1. Executive summary: what we found and what it unlocks

Reading Bench tested how well current AI tools can spot and describe known buried or eroded archaeological features on drone photographs and specialist vegetation maps of Whitehawk Camp. The headline takeaway is practical: **everyday AI assistants write accurate, grounded descriptions of visible ground marks that work well as discussion starters alongside archaeologists, while reliable automatic archaeological detection needs larger datasets from multiple sites, labelled modern ground marks and paired colour imagery.**

Three clear lessons stand out:

- **Everyday AI assistants** did not show a clear overall gain across all 58 mixed test images once centre-picking habits were removed, yet they responded strongly when a feature was clearly visible in the survey report, almost never invented shapes and wrote zero vague filler. Their main mistake was treating real worn footpaths, vehicle tracks and fence lines as possible ditches or banks, flagging most background areas and favouring the middle squares of the image.
- **Visual matching models** (ConvNeXt and DINOv3) picked up subtle texture differences inside open grass without custom training, beating both guessing by position and blind picks on open grass, though those gains relied heavily on a few photos of the same grass field. At the same time, they left nearly all report-visible images blank because specialist plant health and ground height layers held too few separate mapped features to compare against. That points to a data coverage gap rather than a dead end for visual models.
- **Strongest lead for future surveys:** in an exploratory single-pass test on one assistant, showing a specialist map side by side with a normal colour photograph from the same flight was the only tested change that sharply cut background false alarms without losing hits on visible features. Although it still needs repeat testing across more models and sites, pairing normal colour photos with specialist maps is the clearest technical direction for future heritage work.

Section 7 translates these results into concise checklists for future drone flights and map exports, archaeological labelling, and Parallel Worlds workshops and follow-on bids.

## 2. How the test worked and how to read the scores

### What images were tested

Archaeology South-East (ASE Report 2024128) recorded two drone surveys of Whitehawk Camp, in December 2023 and April 2024. From the available full-resolution survey maps and report plates, we assembled 21 comparable image layers covering ordinary colour photographs (RGB), specialist plant health maps that highlight subtle grass or crop differences (near-infrared, NDVI, NDRE, ARVI, red-edge and Blue/Green NDRE), and shaded ground height maps (DEM). Full-resolution survey files (7 layers) and display figures extracted from ASE Report 2024128 (14 layers) are kept separate in scoring and display.

ASE's pre-excavation map outlines 10 suspected archaeological features (drawn as 19 outlines). Each test image shows one square patch of the site under a 4×4 grid of 16 squares labelled A1 to D4. The scored benchmark contains **58 feature images** (views of the 10 mapped features across dates and layers) and **8 background images** (from 4 areas at least 10 metres outside the mapped outlines).

### How the survey files were prepared for AI testing

Drone surveys and archaeology reports are made for reading in specialist mapping software or print, rather than direct input to AI tools. Turning the Whitehawk Camp archive into a fair, comparable test set required four preparation steps (Figure 1), and each step directly informs the future survey guidance in Section 7:

1. **Auditing the shared archive and fixing display formats.** We catalogued all 142 files in the shared survey folder and kept the 7 full-resolution layers with confirmed versions and coverage. Different exports mixed global map coordinates (WGS84) with the UK grid; meanwhile, the December colour file stored raw sensor readings across 8 channels in 16-bit format, which shows as solid white unless rescaled, so it was converted to standard 8-bit colour using one fixed rule across the whole site.
2. **Filling missing layers without burning in archaeological labels.** Original ground height data files and several December plant health layers were missing from the shared folder. To test the layers where ASE Report 2024128 notes visible earthworks, we extracted the clean underlying map images directly from the report PDF, stripped away all drawn outlines and text labels, and aligned 14 display plates onto the UK map grid. Quality checks also spotted two identical underlying plates in Figure 7 of the ASE report and excluded the duplicate December NDRE panel.
3. **Aligning dates and sensors to one common map grid.** Every layer was aligned to the standard UK map grid (British National Grid, EPSG:27700) using Ordnance Survey's official conversion (OSTN15). Alignment checks showed that the April plant health layers sat roughly 2 metres west and slightly north of the April colour survey; measuring and correcting that shift on separate check areas brought all compared layers into close agreement, well under a metre.
4. **Cutting blind, standardised windows with a coverage gate.** Rather than feeding entire survey maps over a gigabyte in size to AI tools, we cut one square ground patch around each mapped feature (60 to 150 metres across, roughly three times the feature's length) and extracted that exact same ground square across every date and layer. Each patch had to keep at least 98 per cent valid ground coverage, which automatically excluded 8 incomplete layers on Feature 4 near the northern survey edge. Greyscale and plant health layers used one fixed contrast range across the entire site so individual patches were never brightened selectively, and every test image showed the ground as a 1000 by 1000 pixel map with a clean 4×4 grid and no file name or archaeological outline attached.

![How Whitehawk survey files were prepared for AI testing](figures/fig_data_preparation.svg)

*Figure 1. Four preparation steps turning mixed drone survey files and report plates into aligned, blind test windows for Reading Bench. Full alignment checks and file records sit in the version 2 methods record and registration review.*

### What AI tools were compared

Our main test (Round 3, completed on 5 November 2026) compared two families of AI tools alongside a simple brightness rule:

- **Everyday AI assistants** (general AI tools that look at an image and answer in plain English): GPT-6.1-Sol, Claude Opus 5.5 and GPT-6-Astra, each run three separate times with short instructions and again with longer guided instructions. Gemini 3.8 Flash was added on 6 November as a partial run (80 valid replies of 198 planned), and GPT-6.2-Astra Max was added to the offline web viewer on 21 November for reference.
- **Visual matching models:** five existing computer-vision models using ConvNeXt and three newer DINOv3 models. Without custom training, each model compares every square in an image against known example squares from other separate features on the same map layer, then marks up to three squares that resemble those examples more than the background.
- **Simple brightness rule:** a basic check that simply picks unusually bright or dark squares.

In every test, a tool could select up to three squares or leave the image blank if nothing stood out. Section 9 sets out the full technical mechanics of each tool family in plain terms, including why visual matching models take example squares rather than text prompts.

### How to read the scores fairly

Every score in this report compares how well a tool's chosen squares match the archaeologists' map against guessing: **0** means no better than guessing, **positive scores** are better (for example, `+10` means 10 percentage points better), and **negative scores** mean worse than guessing. Two choices stop raw scores from giving a misleading impression:

1. **Removing score earned from fixed grid positions (such as picking the middle).** Half of all mapped reference squares (`50.0%`) sit in the four central squares (B2, C2, B3 and C3), and square B3 appears in 7 of the 10 features (Figure 2). A shortcut that simply picks those four central squares earns `+18.8` percentage points above blind guessing without looking at the image. Our **main score** (position-adjusted) measures how much better chosen squares match the mapped feature than blind guessing, then subtracts what those exact grid positions alone would earn on the other features. Zero means no gain beyond guessing by position.
2. **Reading scores alongside blank replies and false alarms.** Each of the 10 features carries equal weight, and we report a 95% likely range showing how steady the average is across those 10 features. Because 10 features produce wide ranges, a range crossing zero means **no clear gain on this small dataset** rather than proof of zero ability. Every score is read alongside **background false alarms** (how often a tool marks background images) and **blank answers** (how often it leaves feature images unmarked).

![Strict-key cell frequencies](figures/fig1_key_cells.png)

*Figure 2. How often each grid square contains a mapped reference feature across the 10 Whitehawk features. Half of all mapped squares fall in the four central squares, which is why our main score removes each tool's grid-position habit.*

## 3. Everyday AI assistants: grounded visual reading, tripped up by modern traces

Across all 58 mixed feature images, none of the everyday AI assistants showed a clear gain on the position-adjusted main score, and all four marked background areas frequently. The table below summarises the main results using the concise original instructions (kept after longer guided instructions showed no clear advantage).

| AI assistant (original instructions) | Main score, position-adjusted (95% range) | Background false alarms | Left feature blank | Raw score, unadjusted (95% range) |
|---|---:|---:|---:|---:|
| GPT-6-Astra | `+7.5` percentage points (`-6.6` to `+19.0`) | 70.8% | 9.2% | `+21.0` percentage points (`+5.0` to `+35.4`) |
| GPT-6.1-Sol | `+4.0` percentage points (`-6.6` to `+13.6`) | 87.5% | 4.6% | `+11.1` percentage points (`-1.9` to `+23.3`) |
| Gemini 3.8 Flash (partial run) | `+3.2` percentage points (`-11.9` to `+15.6`) | 77.8% | 26.8% | `+9.3` percentage points (`-5.4` to `+24.1`) |
| Claude Opus 5.5 | `+2.3` percentage points (`-7.6` to `+11.4`) | 95.8% | 2.3% | `+6.7` percentage points (`-5.0` to `+17.5`) |

*Note: Gemini 3.8 Flash was added after the initial test plan and stopped after 80 valid replies of 198 planned (71 feature attempts and 9 background attempts, versus 174 and 24 for the complete runs).*

### Why centre guessing inflates raw scores

Comparing raw scores against the `+18.8` percentage point central-square shortcut shows how strongly grid position inflates unadjusted results. Each assistant's fixed habit of favouring central squares accounted for most of its raw score from feature to feature; when a mapped feature sat away from the middle, as on Feature 4 near the upper-left corner, all four missed it more often (Figure 3). Future test designs should vary where features sit inside each image patch rather than centring them consistently.

![Four readers on Feature 4](figures/fig2_f4_item_016.png)

*Figure 3. First-attempt selections by all four AI assistants on Feature 4 (April 2024 colour survey image, `item_016`). Magenta outlines mark the reference squares; cyan outlines mark the AI selections. Reference outlines were never shown to the models.*

### What the assistants read well, and what causes their false alarms

Looking beneath the overall averages explains why these assistants are already useful in facilitated workshops. First, they respond clearly when a mark is visibly present: on the same main-score scale across the 14 images where ASE Report 2024128 records a feature as visible, GPT-6-Astra scored `+18.9` percentage points and GPT-6.1-Sol scored `+13.3` percentage points, noticeably higher than on images marked not visible (`+10.3` and `+2.3` percentage points).

Second, an AI-assisted visual review of all 264 first-attempt descriptions (66 per assistant; not independently checked by an archaeologist) checked three specific issues: claiming a shape not actually present (**invented shape**), writing vague filler (**generic description**), or mistaking a visible modern path, track, fence, drain or building for buried archaeology (**modern confusion**).

| AI assistant (66 first replies) | Invented shape | Generic description | Modern confusion |
|---|---:|---:|---:|
| GPT-6-Astra | 0.0% | 0.0% | 7.6% |
| GPT-6.1-Sol | 0.0% | 0.0% | 24.2% |
| Gemini 3.8 Flash | 3.0% | 0.0% | 30.3% |
| Claude Opus 5.5 | 0.0% | 0.0% | 53.0% |

The pattern is clear and encouraging: **these assistants almost never invent shapes, and they write specific, grounded visual observations.** Their mistake is interpretive rather than perceptual. Without site context or examples of modern traces, they routinely treat worn footpaths, vehicle tracks and field boundaries as possible ditches or banks. On a December near-infrared image (`item_001`), for example, Astra wrote:

> B2 shows a faint, broad curved tonal band that may outline part of a ditch or enclosure. A1 contains a finer, incomplete dark arc; both patterns are subtle and could have non-archaeological origins.

In visual review, that curved band in B2 followed the visible worn footpath across the grass. Figure 4 shows a background area where all three main assistants marked real surface traces outside the mapped features.

![Background selections](figures/fig5_background.png)

*Figure 4. Background image (`item_023`, April 2024 plant health layer) where all three main AI assistants selected squares on their first attempt. Because Whitehawk Camp includes other earthworks and modern traces outside the 19 mapped outlines, marks on background areas show candidates outside the mapped set rather than proven empty ground.*

### Why longer instructions, heavier settings and contrast boosts did not help

Follow-up tests confirmed that the false-alarm problem sits in reading a single image layer without context, rather than in wording or model size:

- **Longer instructions and more thinking time:** adding site background, map layer notes, two example images and stronger advice to leave unclear images blank changed the main assistants' combined score by `-0.2` percentage points (range `-3.3` to `+2.8`), leaving background false alarms at `84.7%`. Raising thinking effort from standard (medium) to Extra High also showed no clear gain (`+0.3` percentage points for Sol; `+0.6` percentage points for Opus).
- **Stricter instructions, contrast boosting and a heavier model:** five stricter instruction variants on GPT-6.1-Sol lowered false alarms only by cutting hits on visible features from `71.4%` down to `42.9%` to `64.3%`. Gentle local contrast boosting failed to improve scores and false alarms together across GPT-6.1-Sol, GPT-6-Astra and the newer heavyweight model **GPT-6.2-Astra Max** (whose main score on original images was `+3.9` percentage points, with `87.5%` background false alarms). Full figures sit in [Reference](#/reference).

## 4. Visual matching models: real signal in open grass, limited by sparse map layers

The original proposal envisaged training a custom detection model (such as YOLO11) on roughly 100 to 200 labelled examples. Because the Whitehawk map covers 10 distinct features at one site with no second site for independent testing, custom training would simply memorise Whitehawk rather than learn general archaeological patterns. We therefore tested five existing **visual matching models** (ImageNet-22k ConvNeXt and three newer DINOv3 models), matching grid squares against other separate features on the same map layer.

| Visual matching model | Main score, position-adjusted (95% range) | Left feature blank | Background false alarms |
|---|---:|---:|---:|
| ImageNet-22k ConvNeXt (needs 3+ other examples) | `+6.3` percentage points (`+0.9` to `+12.6`) | 63.8% | 12.5% |
| ImageNet-22k ConvNeXt (needs 1+ other example) | `+8.2` percentage points (`+3.4` to `+14.1`) | 43.1% | 50.0% |
| DINOv3 ConvNeXt (needs 1+ other example) | `+10.1` percentage points (`+2.6` to `+20.0`) | 43.1% | 37.5% |
| DINOv3 web ViT-L (needs 1+ other example) | `+8.2` percentage points (`+0.7` to `+17.9`) | 34.5% | 50.0% |
| DINOv3 satellite ViT-L (needs 1+ other example) | `+9.7` percentage points (`+2.2` to `+19.7`) | 53.4% | 25.0% |

All five setups scored clearly above zero beyond grid-position habits. None of the three newer DINOv3 models clearly beat one-example ImageNet-22k ConvNeXt (differences of `+0.0` to `+1.9` percentage points, every range crossing zero), and relaxing the rule from three examples to one made no clear difference (`+1.9` percentage points, range `-0.5` to `+4.9`). Because the newer models did not clearly outperform it, **ImageNet-22k ConvNeXt is kept** as the project's simpler visual baseline (Figure 5).

![All readers' main scores](figures/fig6_beyond_position.png)

*Figure 5. Position-adjusted main scores and 95% likely ranges for all Round 3 tools. Gemini 3.8 Flash was added after the initial plan as a partial run (80 valid replies of 198 planned).*

### Did the visual models just avoid roads and trees?

To check whether the visual models simply steered clear of obvious non-grass squares such as roads, car parks and woodland, an AI-assisted visual check labelled all 160 squares across 10 April colour patches before scoring. Almost the entire area was open grass (`92.5%` of all squares and `96.7%` of mapped reference squares), and every square picked by all five models sat on open grass. Compared against blind picks strictly within open grass (`+0.1` percentage points), all five models still scored clearly higher (`+6.0` to `+9.8` percentage points), showing they picked up subtle texture or colour differences within grass beyond simple land cover.

### Why they stayed silent on visible specialist maps

Reading those positive scores alongside map-layer coverage diagnoses the exact data structure visual models need in future surveys:

1. **Too few separate features per specialist map layer.** Of the 58 feature images, ASE Report 2024128 marks 14 as visible, 15 as not visible and leaves 29 unreported. Visible marks often appear on specialist plant health or ground height layers where very few separate mapped features exist on the same layer, leaving visual matching with no separate companion features to compare against. As a result, three of the five visual models left **all 14 visible images blank (`0.0%`)**, and two answered only **1 of 14 (`7.1%`)**.
2. **Overall scores leaned heavily on a few photos of the same grass field.** Removing Feature 6 lowers one-example ConvNeXt from `+8.2` to `+5.8` percentage points, and removing both Features 6 and 7 drops it to `+4.6` percentage points. Its two biggest single gains came from two December colour photos of the exact same grass field (`item_032` and `item_007`), where ASE marks both features as not visible in ordinary colour photos (Figure 6). For the three DINOv3 models, removing one April photo of Feature 4 drops their averages to `+6.2`, `+4.1` and `+5.3` percentage points. Figure 7 shows a typical miss on April colour imagery.

The practical lesson is straightforward: **visual models cannot be tested fairly on specialist layers until each layer covers enough separate mapped features to provide genuine comparison examples.**

![ConvNeXt selections on Features 6 and 7](figures/fig3_cnn_f6_f7.png)

*Figure 6. One-example ConvNeXt on Feature 6 (`item_032`, left) and Feature 7 (`item_007`, right), both December 2023 colour photographs of the same grass field where ASE marks both features as not visible in ordinary colour photos.*

![ConvNeXt failure example](figures/fig4_cnn_failure_item_009.png)

*Figure 7. One-example ConvNeXt on Feature 8 (`item_009`, April 2024 colour photograph). The chosen square lies outside the mapped outline and illustrates a candidate miss for archaeological review.*

## 5. Comparing winter and spring surveys: alignment and export lessons

Comparing winter (December 2023) and spring (April 2024) colour photos, as well as full-resolution survey maps against report display plates, showed no clear difference for any everyday AI assistant across the shared features.

Original ConvNeXt scored higher on December full-resolution colour photos than April across five shared features (`+46.7` percentage points, range `+6.7` to `+86.7`), yet that gap dropped to `0.0` percentage points (**no clear difference**) once a lenient check also counted nearby known earthworks outside the primary outline as hits.

More useful for future fieldwork are four practical survey-data observations recorded during quality checks (detailed in the [version 2 methods record](../results/v2/methods.md#v2-inputs-and-registered-analysis) and [registration review](../data/qa/v2/registration_review.md)):

- **Two-metre coordinate shift in April:** April plant health maps sat roughly 2 metres west and slightly north of the April colour survey map (consistent with an approximate coordinate conversion rather than Ordnance Survey's official UK grid alignment, OSTN15), whereas December layers lined up closely.
- **Missing original ground height files:** no original ground height data files were present in the shared folder, so testing relied on the report's shaded elevation plate without a confirmed flight date or sun angle.
- **Incomplete edge coverage:** Feature 4 lost 8 layers because northern survey coverage stopped short, leaving only the April colour photo.
- **Complementary seasons:** winter's shorter grass revealed some earthwork edges while spring growth highlighted others, confirming that multi-season flights remain worthwhile when exported on one consistent grid.

## 6. Strongest technical lead: pairing specialist maps with normal colour photos

After finishing the main Round 3 benchmark, we ran exploratory checks on the same 66 images to see what actually reduces false alarms on modern ground marks. While stricter wording, gentle contrast boosting and upgrading to GPT-6.2-Astra Max failed to break the trade-off between scores and false alarms, **one presentation change stood out clearly: showing GPT-6.1-Sol a specialist plant health or near-infrared layer side by side with a normal colour photograph from the same flight.**

| Exploratory test (GPT-6.1-Sol unless noted) | Main score (position-adjusted) | Background false alarms | Hits on 14 visible images | Key pattern |
|---|---:|---:|---:|---|
| Unedited single-layer image (baseline, 1 pass) | `+4.3` percentage points | 87.5% (7/8) | 64.3% (9/14) | High background marks (instruction-test baseline scored `+2.2` percentage points, 87.5% background, 71.4% visible) |
| Four stricter instruction rewrites (1 pass each) | `+4.2` to `+6.8` percentage points | 50.0% to 62.5% | 42.9% to 50.0% | Fewer alarms, sharp drop in visible hits |
| Gentle contrast boost (3 repeats, 3 models) | `-2.1` to `+2.5` percentage points change | 79.2% to 87.5% | 61.9% to 76.2% | Did not improve scores and false alarms together |
| **Paired colour photo + specialist map (1 pass, 25 paired images)** | **`+3.4` percentage points** | **37.5% (3/8; 2/7 paired)** | **64.3% (9/14; 8/11 paired)** | **Only change cutting background marks without losing visible hits** |

This evidence should be read realistically: it comes from **one exploratory pass on one model (GPT-6.1-Sol)** across the 25 images that had a matching same-date colour photograph (the other 41 unpaired images kept the original single-layer replies), and it still needs repeat testing across more models and sites.

Even with that boundary, three details make paired colour context the clearest technical lead for the next funding stage:

1. **Selective restraint on background areas only:** across all eight instruction and image changes tested on Sol, paired colour context was the only one that cut background marks overall (from `7` of `8` down to `3` of `8`, improving three of the four background areas; on the `7` background images that had a matching colour photo, false alarms dropped from `6` to `2`). At the same time, hits on visible features stayed completely unchanged (`9` of `14` overall, and `8` of `11` on paired visible photos), with zero added blank answers on paired features (`0` of `18`). By contrast, unedited Sol flagged `87.5%` to `91.7%` of background images across four separate runs.
2. **The tiny score dip sat inside normal run-to-run variation:** the shift from `+4.3` to `+3.4` percentage points (`-0.9` percentage points) is smaller than the gap between two identical unedited runs on the same day (`+2.2` versus `+4.3` percentage points), matches the three-repeat unedited average (`+3.4` percentage points), and came mainly from Feature 6 (not visible in colour photos).
3. **Why a second AI filtering pass cannot replace colour context up front:** a visual review of 264 saved replies from Sol and Astra showed that in 48 of 49 replies that missed a visible feature, the assistant still marked other squares, while many background marks followed genuine curved grass patches. Adding an extra AI check afterwards cannot recover missed features; giving the assistant normal colour context up front directly helps it recognise modern paths, fences and shadows.

## 7. Practical guidance for future surveys, labelling and workshops

The clearest value of this pilot is a practical playbook for Archaeology South-East, UCL and heritage partners as Parallel Worlds moves into workshops and prepares a larger follow-on bid.

### For future drone surveys and map exports

1. **Export every map layer on one standard UK grid (OSTN15).** Deliver colour photos, plant health maps and ground height files on the standard UK map grid (British National Grid, EPSG:27700) using Ordnance Survey's official OSTN15 conversion. Mixing coordinate formats or using approximate conversions introduces slight rotation and roughly 2 metre shifts between layers.
2. **Keep one shared site boundary across all flights and layers.** Clip every map to a single boundary covering all mapped features plus a surrounding buffer, stopping edge features like Feature 4 from dropping out on specialist layers.
3. **Archive original survey data files alongside display figures.** Save the raw numerical survey files (unprocessed GeoTIFFs) for plant health indices and ground height, together with flight date, sun angle and calibration notes. Report figures are helpful for presentation, yet cannot replace original survey data in multi-date or AI analysis.
4. **Always pair every specialist map with a matching same-date colour photo.** Showing a normal colour photo beside a plant health or ground height map gives AI immediate visual reference for paths, tracks, fences and shadows, making paired workflows ready to use straight away.

### For future archaeological labelling and test design

1. **Build scale across multiple sites, independent features and consistent map layers.** Aim for at least 30 to 50 independent archaeological features across several sites rather than splitting one monument into overlapping outlines. Make sure every specialist sensor type (colour, near-infrared, plant health maps, ground height) covers multiple independent features so visual models have real examples to learn from.
2. **Note which map layer actually shows each feature.** Record separately whether a feature is visibly present on a given layer and flight date, versus known only from archives, geophysics or another sensor, so AI is trained and tested on patterns genuinely visible in the image.
3. **Label confirmed blank grass areas and everyday modern traces.** Mark verified non-archaeological grass areas alongside common modern distractions (worn footpaths, vehicle tracks, fence lines, tree shadows and recent ground disturbance). Giving future models explicit examples of these modern traces directly tackles the biggest source of false alarms at Whitehawk.
4. **Vary where features sit inside test patches.** Place targets in varied positions rather than centring them consistently, eliminating middle-square guessing shortcuts and making raw and adjusted scores agree cleanly.

### For Parallel Worlds workshops and the follow-on NHLF bid

1. **Use current AI tools as transparent conversation starters alongside archaeologists.** Both this interactive Reading Bench viewer and the private Parallel Worlds ChatGPT workspace are designed to sit alongside human judgement: AI provides concrete visual observations and clear examples of mistakes on modern ground marks that spark thoughtful discussion among curators, council officers, teachers and volunteers.
2. **Stage the follow-on technical work in two clear steps.** First, test paired colour plus specialist multi-date imagery across multiple sites with verified blank controls and varied target placement (covering both everyday AI assistants and visual matching models). Second, move into custom detector training only once 30 to 50 or more verified visible examples per sensor type are ready, avoiding wasted effort on small datasets from one site.

## 8. Limits to keep in mind

Three clear scope boundaries apply when reading this pilot: all score ranges rest on 10 mapped features at one site; the reference outlines are pre-excavation archaeological interpretations rather than excavated ground truth (so unmapped traces can exist outside them); and the description review and open-grass checks are AI-assisted classifications not independently checked by an archaeologist.

Whitehawk survey imagery remains for internal project use until external sharing permissions are cleared, and report plates from ASE Report 2024128 are not reproduced in this document. This report summarises the AI image testing strand and sits ready alongside the upcoming community and school findings as Parallel Worlds brings its full project results together.

## 9. Technical details: how each AI family was tested

This section explains in plain terms how the grid task works and what actually went into and came out of each family of tools. It is written so archaeological and technical partners can see why everyday AI assistants and visual matching models behave so differently on the same images.

### Why every tool answers on a 4×4 grid rather than drawing outlines

None of the tested AI tools draws polygons or traces pixel masks around buried features. Archaeology South-East's drawn outlines (19 polygons across 10 mapped features) are used only to build the answer key before scoring: every square of the 4×4 grid whose ground area overlaps a mapped outline by at least half a per cent counts as a reference square for that feature (Figure 9, step 1). On the [Compare readings](#/compare) page, those red outlines and amber reference squares are drawn on top afterwards so people can inspect the answers; they were never shown to any model.

Dividing each 60 to 150 metre square patch into 16 equal squares labelled A1 to D4 (each roughly 15 to 37 metres across) turns an open visual question into one shared format that every tool can answer: pick up to 3 squares where a feature may lie, or leave the image blank.

### How everyday AI assistants were tested

Each everyday AI assistant (GPT-6.1-Sol, Claude Opus 5.5, GPT-6-Astra, Gemini 3.8 Flash and GPT-6.2-Astra Max) receives the 1080 by 1080 pixel PNG showing the 1000 by 1000 pixel ground image, a faint white 4×4 grid and black A to D and 1 to 4 labels in the white margins. Alongside the image, it receives a fixed plain English prompt stating only the image type (for example, colour orthophoto or near-infrared greyscale map), the survey date and the approximate ground width in metres, with no file name, feature number or site coordinates. In the Round 3 longer instructions variant, the prompt also adds short site background, notes on how buried features appear on different map types and 2 non-overlapping example images from other features whose reference squares are outlined in magenta.

Every call runs in an isolated temporary folder with web search, code execution and file tools disabled so the assistant answers strictly from the image. Because language models vary slightly between runs, each assistant reads every test image 3 separate times in random order and returns structured JSON listing up to 3 square labels, a simple shape label (ring or curve, straight line, spot or pit, patch or area, or unsure), a short description in one to three sentences and a stated confidence level.

### How visual matching models (ConvNeXt and DINOv3) were tested

The five visual matching setups use four frozen pre-trained computer vision models: one convolutional neural network trained on ImageNet-22k (`convnext_base.fb_in22k`, run under two minimum example rules) and three Meta DINOv3 models covering both convolutional and Vision Transformer architectures (`convnext_base.dinov3_lvd1689m`, `vit_large_patch16_dinov3.lvd1689m` trained on web photographs and `vit_large_patch16_dinov3.sat493m` trained on satellite imagery). No weights were trained or adjusted on Whitehawk Camp, and none of these models reads text prompts or outputs polygons.

Each visual model plays the role of an image encoder (similar to a text embedding model in natural language processing), turning image patches into numeric vectors while a simple matching step outside the neural network picks the squares:

1. **Clean square inputs.** Instead of the gridded PNG, the evaluation code reads the clean 1000 by 1000 pixel ground tile with no grid lines or margin text, cuts it evenly into 16 separate 250 by 250 pixel RGB squares and feeds those squares through the frozen network. The network outputs one vector of 1024 numbers per square summarising its colour and texture.
2. **Example squares replace the text prompt.** Because a pure vision model cannot read words like "ditch" or "bank", the task is defined by visual examples taken from other features on the same map layer. For each target image, the code collects all other scored images (excluding practice images) that share the exact same map layer, belong to different features (never the target feature itself) and have zero geographic overlap with the target patch.
3. **Two average prototypes.** Every square from those eligible reference images passes through the same frozen network. All reference squares that overlap a mapped feature are averaged into one **feature prototype** vector, representing what mapped feature squares look like on average on that layer; all remaining reference squares are averaged into one **background prototype** vector, representing ordinary ground on that layer.
4. **Cosine comparison and selection.** For each of the 16 squares in the target image, the code computes its cosine similarity to the feature prototype minus its cosine similarity to the background prototype. A score above zero means that square sits closer in visual feature space to the feature examples than to ordinary background. Up to 3 squares with the highest positive scores are selected. If the layer holds fewer non-overlapping other features than the rule requires (3 for original ConvNeXt, 1 for the other four setups), or if no square scores above zero, the model leaves the image blank.

**A concrete walkthrough (`item_016`, Feature 4, April colour photo; Figure 8).** Across the April colour survey layer, 3 other patches do not overlap `item_016`: `item_009` (Feature 8, contributing 4 feature squares and 12 background squares), `item_035` (Feature 1, contributing 3 feature squares and 13 background squares) and `item_017` (a background area contributing 16 background squares). Together they form a reference pool of 7 positive squares and 41 ordinary background squares. DINOv3 web ViT-L encodes all 48 reference squares and the 16 target squares of `item_016` into vectors of 1024 numbers, computes the two average prototypes and selects the 3 target squares scoring highest above zero (`A3`, `A1` and `A2`). Because `item_016` has only 2 other non-overlapping features on that layer, the stricter ConvNeXt setup requiring 3 other features leaves `item_016` blank. The exact same rule explains why all five visual models stay mostly silent on specialist plant health and ground height layers that cover only one or two mapped features.

![How a visual matching model chooses squares on one April colour photograph](figures/fig_visual_matching.svg)

*Figure 8. DINOv3 web ViT-L on Feature 4 (`item_016`, April 2024 colour photograph), following the four numbered steps above. Step 2 draws every scored patch on that layer to scale with north at the top; dashed patches overlap the target on the ground and are left out. Two of its three selections fall on mapped squares, and this image is the model's strongest result: without it, the model's main score falls from `+8.2` to `+4.1` percentage points (Section 4). All 16 scores are recomputed from the saved image vectors; the three selected scores match the saved reply.*

Because frozen forward inference is deterministic, each visual matching model runs once per image rather than 3 times. On [Compare readings](#/compare), the label `unsure`, low confidence and the summary line starting `Prototype cosine differences:` are filled in automatically by the benchmark code so visual models display alongside the AI assistants in one shared layout.

### How the brightness rule and the main score work

The **brightness rule** is a simple rule without AI applied to the same clean 1000 by 1000 pixel ground tile. It converts the tile to greyscale, fits and removes a smooth overall lighting tilt across the patch, measures each square's median brightness against the rest of the patch and selects up to 3 squares standing out by at least two robust standard deviations above or below the patch median.

| Family | Image input | What defines the task | Direct model output | Final scored answer | Runs per image |
|---|---|---|---|---|---:|
| Everyday AI assistants | 1080 by 1080 pixel PNG with 4×4 grid and labels | Fixed plain English prompt (plus 2 examples in the longer variant) | Structured JSON with square labels, shape and short description | Up to 3 squares, or blank | 3 |
| Visual matching models (ConvNeXt and DINOv3 ViT) | Clean 1000 by 1000 pixel tile cut into 16 squares of 250 by 250 pixels | Reference squares from other non-overlapping features on the same map layer | One vector of 1024 numbers per square | Up to 3 squares, or blank | 1 |
| Brightness rule | Clean 1000 by 1000 pixel tile converted to greyscale | Fixed rule flagging unusually bright or dark squares after removing overall tilt | One brightness score per square | Up to 3 squares, or blank | 1 |

Every tool's final answer goes through the same scoring arithmetic. For each answered feature image, the raw score above blind guessing equals the share of chosen squares that hit the mapped feature minus the share of all 16 squares covered by that feature. To compute the **main score (position-adjusted)**, the benchmark then subtracts the average raw score those exact same square labels would earn across the answer keys of the other 9 features, removing any advantage gained simply by favouring central squares (Figure 9). Blank replies score 0 so a tool cannot raise its main score by refusing hard images. Scores are averaged across attempts on each image, then across images within each feature, and finally weighted equally across all 10 mapped features.

![How the main score is worked out on one image](figures/fig_main_score.svg)

*Figure 9. The scoring steps on Feature 4 (`item_016`, April 2024 colour photograph) for two answers: the three squares DINOv3 web ViT-L chose in Figure 8, and a fixed choice of the four centre squares. On raw scores alone the centre choice only matches chance; once the score those squares earn on the other nine features is subtracted, it falls below zero, while the model's choice away from the centre keeps its gain. This image is the model's strongest result (Figure 8), so its main score here is far above the model's average.*
