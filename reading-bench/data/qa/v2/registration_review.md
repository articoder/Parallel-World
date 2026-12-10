# v2 共同窗口配准复核

同月全分辨率 RGB 为参照；两期全分辨率 RGB 互为参照。数值为各核查窗的 √(dx² + dy²) 中位数，单位 m。

| 图层 | 参照 | 窗数 | 中位数 | 门槛 | 结论 |
|---|---|---:|---:|---:|---|
| apr_rgb | dec_rgb | 3 | 0.032 | 0.5 | 通过 |
| dec_rgb | apr_rgb | 3 | 0.032 | 0.5 | 通过 |
| nir_apr | apr_rgb | 1 | 0.027 | 0.5 | 通过 |
| nir_dec | dec_rgb | 1 | 0.109 | 0.5 | 通过 |
| arvi_apr | apr_rgb | 1 | 0.077 | 0.5 | 通过 |
| ndre_apr | apr_rgb | 1 | 0.030 | 0.5 | 通过 |
| ndre_dec | dec_rgb | 1 | 0.114 | 0.5 | 通过 |
| fig_rgb_apr | apr_rgb | 3 | 0.014 | 1.0 | 通过 |
| fig_rgb_dec | dec_rgb | 3 | 0.101 | 1.0 | 通过 |
| fig_nir_apr | apr_rgb | 1 | 0.070 | 1.0 | 通过 |
| fig_nir_dec | dec_rgb | 1 | 0.224 | 1.0 | 通过 |
| fig_ndvi_apr | apr_rgb | 3 | 0.034 | 1.0 | 通过；无特征项，在 w_02、w_16、w_07 技术核查；1 个背景项 |
| fig_ndvi_dec | dec_rgb | 3 | 0.173 | 1.0 | 通过；无特征项，在 w_02、w_16、w_07 技术核查；无测试项 |
| fig_arvi_apr | apr_rgb | 1 | 0.017 | 1.0 | 通过 |
| fig_arvi_dec | dec_rgb | 1 | 0.200 | 1.0 | 通过 |
| fig_re_apr | apr_rgb | 2 | 0.056 | 1.0 | 通过 |
| fig_re_dec | dec_rgb | 2 | 0.208 | 1.0 | 通过 |
| fig_ndre_apr | apr_rgb | 1 | 0.075 | 1.0 | 通过 |
| fig_bgndre_apr | apr_rgb | 2 | 0.099 | 1.0 | 通过 |
| fig_bgndre_dec | dec_rgb | 2 | 0.283 | 1.0 | 通过 |
| fig_dem | dec_rgb | 3 | 0.014 | 不判定 | 依据 T1；与 RGB 梯度比较在 w_08 不稳定（15.12 m），不作为移位依据 |

[F5](f5_layers.png)、[F8](f8_layers.png)和[背景 w_09](background_layers.png)的全部实际测试图已目视核对：未见烧入标注，同窗道路、路径和地物对齐。未改图层位移或排除额外图层。

共 58 个特征项、8 个背景项、2 个 dev 项。F4 仅保留四月全分辨率 RGB；下列 8 个组合在 200 次候选中均未达到 98% 覆盖：

- F4 / dec_rgb：最大覆盖 96.80%
- F4 / arvi_apr：最大覆盖 96.18%
- F4 / fig_rgb_apr：最大覆盖 97.88%
- F4 / fig_rgb_dec：最大覆盖 96.83%
- F4 / fig_ndvi_apr：最大覆盖 96.22%
- F4 / fig_ndvi_dec：最大覆盖 97.76%
- F4 / fig_arvi_apr：最大覆盖 96.23%
- F4 / fig_arvi_dec：最大覆盖 96.78%
