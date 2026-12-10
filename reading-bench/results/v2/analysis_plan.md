# Reading Bench v2: pre-registered analysis

This file was written before any scored v2 run. Protocol lock: protocol_1. The strict key gives the primary results; the lenient key is reported alongside them when it is available.

## Layer groups

- Figure layers (source = report_figure), taken from the figures of report 2024128: fig_rgb_apr, fig_rgb_dec, fig_nir_apr, fig_nir_dec, fig_ndvi_apr, fig_ndvi_dec, fig_arvi_apr, fig_arvi_dec, fig_re_apr, fig_re_dec, fig_ndre_apr, fig_bgndre_apr, fig_bgndre_dec, fig_dem
- Survey layers (source = survey_product), the survey products at full resolution: apr_rgb, dec_rgb, nir_apr, nir_dec, arvi_apr, ndre_apr, ndre_dec
- Visibility categories follow config/features.yaml: visible, not_visible and not_reported.

## Units

- Item lift: the mean lift over the valid runs of an item that did not abstain, as in v1.
- Feature value L_f(G): the mean item lift over the items of feature f whose layer belongs to group G.
- Paired contrast Δ(G1, G2): the mean of L_f(G1) − L_f(G2) over the features that have both values. Its 95% interval comes from a bootstrap that resamples features (10,000 resamples, seed 20261102). Each contrast reports its number of features. Contrasts are descriptive: they carry no p values and no correction for multiple comparisons.

## Primary contrast

- C1, figure layers: the layers on which the report saw each feature, against the figure RGB layers of both seasons, over all features that have both.

## Secondary contrasts

- C2, figure layers: visible against not_visible layers (features 5, 6 and 7 only).
- C3, survey layers: visible layers against the survey RGB layers (features 5 and 8 only), read as two separate cases.
- C4, survey layers: December RGB against April RGB.
- C5, figure layers: December RGB against April RGB.
- C6, resolution: survey layer against figure layer for the same index, month and window, pooled over the available pairs.

## Descriptive outputs

- For each reader, as in v1: L with its 95% interval, permutation p, abstention rate and false alarm rate, for the strict and lenient keys, broken down by source and visibility category.
- One feature by layer matrix for each source.
- The abstention rate of each group used in C1 to C6.

## Interpretation rules, fixed in advance

- A contrast is described as higher or lower only when its 95% interval excludes 0. Otherwise it is described as showing no clear difference.
- Figure items test the images that the expert displayed in report 2024128. These images were processed for display and have pixels of about 0.3 m. Conclusions about the survey products themselves come only from the survey layers.
- The DEM image comes from a single flight and has no seasonal pair. When the flight cannot be identified, its month label is a placeholder.
- Feature 8: picks on its eastern end may follow a fence line that was removed recently. This is reported and not corrected.
- Feature 4 lies at the northern edge of the index coverage. Any skipped layers are listed.
- The December Blue/Green NDRE figure panel is identified by its caption and because it matches no other December raster. The December NDRE panel duplicates it in the report and is excluded.
- CNN prototypes need at least three other features on the same layer. Most figure index layers carry fewer features, so the CNN abstains on them by design.
- Selections outside the key count only as candidates for further checking.
- v2 descriptions are not coded.
