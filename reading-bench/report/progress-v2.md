# Project progress: AI work for Parallel Worlds

10 December 2026  
Prepared by Jiajie Zhang with AI assistance

This page summarises the AI and data work completed so far for Parallel Worlds. It covers two connected strands:

1. testing how current AI tools read drone imagery of Whitehawk Camp;
2. building an accessible browser workspace connected to ChatGPT for community, school and museum workshops. The [illustrated tutorial](https://articoder.github.io/Parallel-World/tutorial/) explains how to use it.

Use the tabs above to view the headline charts in [Results summary](#/scores), read the full findings and practical checklists in [Report](#/report), inspect individual images and AI replies in [Compare readings](#/compare), or check the complete score tables in [Reference](#/reference).

## 1. How the AI work connects to the proposal

The table below maps the AI and data aims in the project proposal to the work completed so far.

| Proposal aim | Work completed |
|---|---|
| Preparing drone survey maps | Reviewed Archaeology South-East's December 2023 and April 2024 drone surveys of Whitehawk Camp and aligned 21 comparable map layers to the same UK map grid, covering ordinary colour photos, specialist plant health maps that highlight subtle grass differences, and shaded ground height maps (7 full-resolution survey files and 14 figures extracted from ASE Report 2024128). |
| Archaeological reference test set | Checked Archaeology South-East's pre-excavation map of 10 suspected archaeological features (drawn as 19 outlines) and created a blind test set where no answers or file names are shown: 58 cropped views of those 10 features, 8 views of nearby grass at least 10 metres away to check false alarms, and 2 unscored practice images used to check answer formatting. |
| AI aerial image testing | Built Reading Bench and tested everyday AI assistants across three rounds alongside a simple rule that picks unusually bright or dark squares, scoring performance only after removing what each tool would earn just by picking fixed grid positions (such as the middle). |
| Visual matching models | Because 10 features at one site are too few to train a custom detector without simply memorising Whitehawk Camp, we evaluated five existing visual matching models (ImageNet-22k ConvNeXt and three newer DINOv3 models) that compare squares against examples from other features on the site, keeping ImageNet-22k ConvNeXt as the project's visual baseline. |
| Winter and spring comparison | Compared winter (December 2023) and spring (April 2024) imagery across shared features and documented practical lessons on lining up maps across survey dates, covering site edges completely and saving original ground height data alongside report figures. |
| Participant workspace for workshops | Built a private browser workspace connected to ChatGPT that brings side by side image comparison, imaginative artwork creation and participant comment themes linked straight back to original quotes into one place, tested from start to finish on public historical photography and sample practice notes. |
| Detailed report and interactive viewer | Prepared the full findings report and this interactive Reading Bench website so everyone involved in the project can browse the test images, AI descriptions, scores and practical recommendations directly. |
| Technical privacy and data safeguards | Kept the workspace under private access, labelled every AI-generated image clearly as imaginative artwork rather than historical evidence, preserved participants' original words whenever drafts are edited, added file checks to exported backup packages, and built local handling on the user's own computer for very large original drone files (verified locally and ready for rollout to the hosted workspace). |
| Guidance for future surveys and follow-on work | Turned the Whitehawk experiments into concise checklists for future drone flights, map exports, archaeological labelling and workflows that show ordinary colour photos beside specialist maps. |

## 2. What the Whitehawk drone image evaluation showed

> **How the test and scores work.** Every test image shows one square patch of Whitehawk Camp divided into a 4×4 grid of 16 squares, with no labels or outlines shown. Each AI tool can pick up to three squares where it thinks an archaeological feature lies, or leave the image blank. Because half of the mapped feature squares fall in the middle four squares, our **main score** subtracts what a tool's chosen grid positions alone would earn on the other features: 0 means no better than guessing by position, positive scores are better (for example, +10 means 10 percentage points better) and negative scores are worse.

### Everyday AI assistants describe what they see accurately, but mistake modern ground marks for archaeology

Across all 58 mixed feature images, none of the everyday AI assistants showed a clear overall gain on the main score (+2.3 to +7.5 percentage points, with wide uncertainty ranges crossing zero), though the strongest assistants responded much more clearly on the 14 images where the survey report marks a feature as visible. In an AI-assisted review of 264 descriptions (not independently checked by an archaeologist), the assistants almost never invented shapes (0% to 3%) and wrote concrete observations with zero vague filler. Their main difficulty was interpretation: without local site context, they routinely treated real worn footpaths, vehicle tracks and fence lines as possible ditches or banks, and flagged 70.8% to 95.8% of background areas (roughly 7 to 10 out of every 10 background images). Longer instructions, gentle contrast adjustments and a newer, heavier AI model did not solve this problem. In practice, everyday AI assistants work well today as transparent conversation starters alongside archaeologists, not as standalone detectors.

### Visual matching models pick up subtle grass textures, but lacked enough examples on specialist maps

The five pre-trained visual matching models (ConvNeXt and DINOv3) look for squares that resemble known examples of other features on the same type of map. All five scored clearly above both guessing by position (+6.3 to +10.1 percentage points) and blind picking inside open grass (+6.0 to +9.8 percentage points). Two practical limits shape how to read those scores: first, those gains relied heavily on a few photos of the same grass field; second, the models left 13 or all 14 images marked visible in the survey report blank, because individual plant health and ground height layers held too few separate mapped features to compare against. Together, these findings point to a data coverage gap: training a custom detector only makes sense once larger datasets cover many independent features consistently across every map layer.

### Showing a normal colour photo beside a specialist map is the clearest lead for future work

Comparing winter (December 2023) and spring (April 2024) imagery showed no clear overall seasonal gap for everyday AI assistants, while highlighting practical survey export habits such as aligning all flights to one standard UK map grid and saving original ground height data alongside report figures. In a single exploratory check on one assistant (GPT-6.1-Sol), showing a specialist map side by side with a normal colour photo from the same flight was the only tested change that sharply reduced background false alarms (from 7 of 8 down to 3 of 8) while keeping hits on visible features unchanged (64.3%). Although this single check still needs repeat testing across more models and sites, pairing colour context with data from multiple sites and labelled examples of everyday modern traces (paths, tracks and fences) offers a clear direction grounded in evidence for future heritage funding bids.

To explore further, view the headline charts in [Results summary](#/scores), read the complete analysis and survey checklists in [Report](#/report), or inspect individual model selections and descriptions in [Compare readings](#/compare).

## 3. Participant workspace for workshops and community activities

To let volunteers, schools, museums and workshop facilitators take part without installing specialist software, we built a private browser workspace connected to ChatGPT. It brings three connected activities into one place:

- **Explore images:** compare drone photos from different dates side by side, pin observations directly onto the landscape and discuss selected areas with ChatGPT (a whole-image AI review button has also been verified locally and is ready to add to the hosted workspace).
- **Create:** develop imaginative visual interpretations alongside the written ideas (prompts) and version history behind them, with every generated image clearly labelled as imaginative artwork rather than historical evidence.
- **Responses:** collect written reflections first (with optional audio recording and transcription when needed), edit drafts while keeping original wording intact, and review themes suggested by AI that link straight back to the exact supporting quotes.

Every session exports a printable summary report and a verified backup package keeping images, notes, artwork ideas and themes together. All three core activities have been tested from start to finish in the private workspace using a public 1930 aerial photograph of Whitehawk Camp and sample practice notes, supported by a built-in starter demo and an illustrated guide in English and Chinese. Local browser handling for very large original drone files (splitting them into display tiles on the organiser's own computer so raw files are never uploaded) and folder imports have also been verified locally and are ready to roll out to the hosted workspace. The workspace remains under private project access, and real participant records stay strictly outside demonstrations and source code.

## 4. Supporting upcoming workshops and follow-on work

Together, Reading Bench and the participant workspace connect the technical testing at Whitehawk Camp directly to the project's next stage:

- **Community, school and museum workshops:** everyday AI assistants already provide concrete visual observations and clear examples of mistakes on modern ground marks that help spark discussion alongside archaeologists and facilitators, while the private participant workspace offers one place to explore images, create imaginative responses and keep quotes traceable.
- **Heritage professionals and future drone surveys:** the Whitehawk evaluation provides transparent evidence on what current AI can and cannot do on a small dataset from one site, alongside practical checklists in [Report](#/report) for map exports, elevation archiving and archaeological labelling.
- **Follow-on funding bids:** combining paired colour and specialist imagery, broader coverage across multiple sites and labelled examples of everyday modern traces gives future heritage proposals a grounded technical roadmap.
