# Reading Bench v3: analysis fixed before scoring

This file was written before any scored v3 run. Protocol lock: protocol_2. All results use the strict key.

## Purpose

v3 compares one tuned prompt with the prompt used in v1 and v2, on three multimodal readers at the Extra High reasoning setting, and compares pretrained backbones for the prototype reader. It is the only confirmatory test of prompt design on these ten features. A later prompt scored on the same features is exploratory.

## Images and keys

v3 reuses the v2 images: 58 feature images, 8 background images and 2 development images, with the same windows and keys. The set is accepted only if every item, image and key matches v2.

## Readers

| Reader | Model | Prompt or rule |
|---|---|---|
| gpt61_sol_xhigh | GPT-6.1-Sol, Extra High | v1 prompt |
| gpt61_sol_xhigh_tuned | GPT-6.1-Sol, Extra High | tuned prompt |
| opus55_xhigh | Claude Opus 5.5, Extra High | v1 prompt |
| opus55_xhigh_tuned | Claude Opus 5.5, Extra High | tuned prompt |
| gpt6_astra | GPT-6-Astra, Extra High | v1 prompt |
| gpt6_astra_tuned | GPT-6-Astra, Extra High | tuned prompt |
| cnn_convnext | ConvNeXt-B, ImageNet-22k | prototypes from at least three other features |
| cnn_convnext_min1 | ConvNeXt-B, ImageNet-22k | prototypes from at least one other feature |
| cnn_dinov3_convnext | ConvNeXt-B, DINOv3, web images | prototypes from at least one other feature |
| cnn_dinov3_vitl | ViT-L/16, DINOv3, web images | prototypes from at least one other feature |
| cnn_dinov3_sat | ViT-L/16, DINOv3, satellite images | prototypes from at least one other feature |
| brightness | rule | as in v1 and v2 |

The three DINOv3 readers run only if their weights were approved for download, downloaded and passed the smoke test before the lock; otherwise they are omitted and findings.md says why. Each multimodal reader reads every image three times; the other readers read it once. Within each model, the two prompts are run in alternating order, repeat by repeat.

## Tuned prompt

The tuned prompt (config/prompts/locate_describe_v3.txt) adds four things to the v1 prompt: the name of the site and a short description of it, taken from the general background of report 2024128; notes on how buried features can show on each kind of image; two worked examples; and a firmer instruction to choose no cells when nothing is convincing. The task, the limit of three cells, the shapes and the reply format are unchanged. The text was fixed before scoring. Development used only synthetic grid images and the two development images, and no score was used to change the prompt.

Each image to read receives two example images, listed in data/examples/v3/manifest.json. Examples are feature images of other features in the same set whose windows do not overlap the image to read. An image of the same layer is preferred, then one of the same layer type, then any layer; the two examples come from different features; ties are broken by a seeded random draw. The key cells of each example are outlined in magenta on the image and listed in the prompt. Only F1 and F8 have windows clear of F2, F4, F5 and F9, so those four features always receive examples from F1 and F8.

## Units

- Run value. For a valid feature run with selected cells P and strict key K, lift = |P ∩ K|/|P| − |K|/16, and L from position alone is the mean lift of the same cells on the strict keys of the other features, each feature weighted equally. A valid run that selects no cells scores 0 for both. The run value is lift minus L from position alone. Invalid runs, tool calls and service errors are excluded.
- Feature value. The mean run value over the runs of an image, then over the images of a feature.
- Paired difference from reader A to reader B. The mean, over features that have both values, of the feature value of B minus that of A. Its 95% interval comes from 10,000 bootstrap resamples of features (seed 20261102), using the 2.5 and 97.5 percentiles. A difference is higher when the lower bound exceeds 1e-12, lower when the upper bound is below −1e-12, and otherwise shows no clear difference.

Abstentions are scored as zero so that a prompt cannot improve the measure by declining hard images. The position term is subtracted because key cells cluster near the grid centre and the examples come from the same keys.

## Primary comparison and decision

P1. The tuned prompt against the v1 prompt, pooled over models. For each feature, take the mean over models of the paired difference from the v1 prompt reader to the tuned reader, then compute the mean, interval and label as above. A model enters the pool only if both of its readers have no missing runs, that is, a record exists for every image and repeat; the report names the models used.

If P1 is higher, the tuned prompt is adopted and the three tuned readers give the D10 figures. Otherwise the v1 prompt is kept and the three v1 prompt readers at Extra High give the D10 figures. v2, run at medium effort for Sol and Opus, remains as an earlier result.

## Secondary and descriptive results

- The paired difference for each model separately.
- For the pooled difference and for each model, an exact sign-flip test over features: every combination of signs for the feature differences is enumerated, and the one-sided p value is the share of combinations whose mean is at least the observed mean minus 1e-12. It shows how firm a higher result is, because a percentile bootstrap over ten features gives narrow intervals; it does not change the decision.
- For every reader, as in v2: L with its 95% interval, the permutation p against uniformly random cells, abstention rate and background false alarm rate; and the position checks added after v2 scoring: L from position alone, lift beyond position, p with positions kept and the central share of picks.
- For each tuned reader, the share of runs whose selected cells are exactly the outlined cells of one of their examples.
- CNN backbones. The paired difference from cnn_convnext_min1 to each DINOv3 reader. A DINOv3 backbone replaces the ImageNet-22k ConvNeXt for D07 if its difference is higher; if several are, the one with the largest difference is chosen. The difference from cnn_convnext to cnn_convnext_min1 is descriptive.
- Effort and retest, descriptive only. v2 gpt61_sol (medium) to gpt61_sol_xhigh and v2 opus55 (medium) to opus55_xhigh show the effect of the effort setting together with any change in the services between the two dates. v2 gpt6_astra to v3 gpt6_astra repeats the same settings on another day and shows how much repeated runs vary.

## Interpretation rules, fixed in advance

- No image is shown with its own key, and no example overlaps the image being read.
- Feature 8 may follow a removed fence at its eastern end. It is used as an example source without correction.
- Selections outside the key count only as candidates for further checking.
- Descriptions are not coded.
