# Hydrogen exploratory comparison of original and enhanced images

Hydrogen stopped at the required mechanical checks at 01:43 UTC on 14 November 2026. No scored calls took place. Both development images produced descriptions longer than the 600 character limit, including after one format repair per image. The mechanical rule required two valid development replies.

| Mechanical check | Outcome |
|---|---|
| Single image grids | 12 of 12 valid replies and correct coordinates |
| Seven image grids | 12 of 12 valid replies and correct coordinates |
| Development image `item_018` | 769 characters initially and 729 after repair |
| Development image `item_064` | 625 characters initially and 648 after repair |

The log retains 28 attempts and outcomes, including two format repairs. The CLI reported the requested `gemini-4-hydrogen-xhigh` identifier and the declared image loading order. The request included `--effort xhigh`. The CLI did not expose a separate returned effort field. There were no service errors or forbidden tool events. [Mechanical results](results/mechanics.json) and [verification](verification.json).

The frozen comparison scheduled the original v1 task prompt with the original and fixed enhanced presentations of the same 66 targets, in the same order as Astra. Each condition had 198 planned records across three repeats. Three targets retain their original image under both conditions, giving nine identical pairs and 387 distinct planned requests. All are pending. The format failure occurred on the multi image development checks, so the run provides no localisation or background selection estimate for Hydrogen on the scored images. [Frozen protocol](PLAN.md).

The existing Sol and Astra analyses both fell short of the joint conditions and remain intact. The audit matched 1,498 historical files, 825 files in the preceding diagnostic directories and their assets, 199 input files and both protocol locks to the corresponding manifests. [Sol results](../2026-11-13/diagnostic-results.md) and [Astra results](../2026-11-13-astra-extension/astra-results.md).
