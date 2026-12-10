# Project progress: AI work for Parallel Worlds

This page summarises the AI work completed so far across Parallel Worlds in plain language. The work covers two connected strands: testing how current AI tools read drone imagery of Whitehawk Camp, and building an accessible ChatGPT workspace to support community, school and museum activities.

## How the work connects to the proposal

| Proposal aim | Work completed |
|---|---|
| Preparing drone survey layers | Audited the December 2023 and April 2024 Whitehawk Camp drone surveys from Archaeology South-East and prepared 21 aligned image layers covering colour photography, near-infrared, vegetation indices and shaded elevation (7 full-resolution rasters and 14 display plates from ASE Report 2024128). |
| Archaeological reference benchmark | Checked the pre-excavation interpretation layer (19 mapped polygons representing 10 candidate features) and built a blind test set of 58 feature windows and 8 background areas at least 10 metres outside the mapped outlines, plus 2 unscored practice windows. |
| AI aerial image analysis | Built Reading Bench and evaluated general AI assistants alongside a simple brightness baseline across three test rounds, measuring accuracy after removing each model's own favourite-square habits. |
| Vision model comparison | Evaluated five pre-trained visual matching models (ImageNet-22k ConvNeXt and three DINOv3 backbones) without custom fine-tuning, matching the scale of the 10-feature single-site dataset and retaining ImageNet-22k ConvNeXt as the project's image-matching baseline. |
| Seasonal comparison | Compared winter (December 2023) and spring (April 2024) imagery across shared features and documented practical lessons on coordinate alignment, layer coverage and archiving raw elevation rasters. |
| Participant exploration, creation and response workspace | Built a private ChatGPT workspace and browser tool connecting side-by-side image exploration, imaginative artwork creation and quote-linked participant response analysis, verified end to end on public photography and synthetic examples. |
| Detailed Report and Interactive Viewer | Prepared the full technical findings report and this self-contained Reading Bench site so everyone on the project can inspect the images, descriptions, scores and practical recommendations directly. |
| Privacy and ethics safeguards | Built owner-private access, on-device handling for large raw survey TIFF files, clear imagination labels on generated artwork, preserved original quotes across edits and verified archive exports. |
| Guidance for future surveys and follow-on work | Translated the Whitehawk experiments into practical checklists for future drone flights, GIS export, archaeological annotation and paired multi-image AI workflows. |

## What the Whitehawk drone image evaluation showed

**General AI assistants write grounded visual descriptions, while mistaking modern traces for archaeology.** Across an AI review of 264 descriptions (awaiting archaeological spot-checking), the assistants almost never invented shapes (0% to 3%) and wrote specific observations rather than vague filler. They also responded much more strongly on the 14 images where the survey report marks a feature as visible. Their main difficulty was interpretive: without site context, they routinely treated real worn footpaths, vehicle tracks and fence lines as possible ditches or banks, and marked most background areas (70.8% to 95.8%). Testing longer instructions, contrast adjustments and a newer reasoning model did not remove that bottleneck. In practice, these tools work well today as transparent conversation starters alongside archaeologists, rather than standalone detectors.

**Pre-trained vision models detect subtle grass textures, while sparse specialist layers left visible images blank.** All five ConvNeXt and DINOv3 configurations scored cleanly above both favourite-square habits (+6.3 to +10.1 percentage points) and random picking within open grass (+6.0 to +9.8 percentage points). At the same time, they left 13 or all 14 report-visible images unanswered because individual specialist layers contained too few separate mapped features to provide non-overlapping comparison examples. Rather than showing a dead end for vision models, this pattern diagnoses what larger datasets need: more independent mapped features spread consistently across every sensor layer before custom fine-tuning makes sense.

**Pairing specialist layers with normal colour photos is the clearest technical lead for future work.** Comparing December and April layers showed no clear overall seasonal gap for general AI assistants, while highlighting straightforward survey-export improvements such as consistent British National Grid alignment (OSTN15) and archiving raw elevation rasters alongside report plates. In a single-pass exploratory check on one assistant (GPT-6.1-Sol), showing a specialist layer side by side with a matching same-date colour photograph was the only tested change that noticeably reduced background false alarms (from 7 of 8 down to 3 of 8 overall, and 6 of 7 down to 2 of 7 on paired images) while keeping hits on visible features steady (64.3%). Although this single-pass result still requires repeat testing across more sites, pairing colour context with multi-site data and labelled modern distractors provides a clear, evidence-backed direction for future heritage bids.

You can browse individual model selections in [Compare readings](#/compare), explore the headline charts in [Results summary](#/scores), or read the complete findings and survey checklists in the [Report](#/report).

## Participant workspace for workshops and community activities

Following an early local desktop prototype that verified offline audio transcription and the core workflows, the participant tools were built into a private ChatGPT plugin and browser workspace so volunteers, schools, museums and facilitators can use them without installing specialist software.

The workspace brings three connected activities into one place:

- **Explore images:** compare matched survey dates side by side, pin observations directly onto the landscape and request a whole-image AI review inside ChatGPT.
- **Create:** develop imaginative visual interpretations alongside prompts and version history, with every generated image clearly labelled as imaginative artwork rather than historical evidence.
- **Responses:** collect written reflections as the default path (with opt-in recording transcription where needed), edit drafts while keeping original wording intact, and review AI-suggested themes that link straight back to the exact supporting quotes.

Every session exports a printable HTML report and a verified archive bundle keeping imagery, notes, artwork prompts and themes together. All three flows have been verified end to end on public Whitehawk photography and synthetic workshop material, supported by a starter demonstration and an illustrated English and Chinese guide. Large raw survey TIFFs are tiled locally on the user's own computer rather than uploaded, and real participant records remain strictly outside source code and demonstrations.

## Moving into workshops and next steps

Together, Reading Bench and the participant workspace provide ready-to-use tools for upcoming community, school and professional sessions alongside archaeologists and facilitators. At the same time, the Whitehawk evaluation gives the project grounded evidence on where current AI helps, where human archaeological judgement stays essential, and how future drone surveys and annotation can be structured to support follow-on research.
