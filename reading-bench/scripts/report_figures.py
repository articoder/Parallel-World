#!/usr/bin/env python3
"""Generate the six survey-only figures specified in PLAN-CLOSE, without changing inputs."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from readbench.scoring.report import load_scored_runs

OUT = ROOT / "report/figures"
KEY = "#d000d0"
PICK = "#00e5ff"
D10 = ("gpt61_sol_xhigh", "opus55_xhigh", "gpt6_astra", "gemini38_flash")
LABELS = {
    "gpt61_sol_xhigh": "Sol / v1", "opus55_xhigh": "Opus / v1", "gpt6_astra": "Astra / v1",
    "gemini38_flash": "Gemini / added later (partial)",
    "gpt61_sol_xhigh_tuned": "Sol / tuned", "opus55_xhigh_tuned": "Opus / tuned", "gpt6_astra_tuned": "Astra / tuned",
    "cnn_convnext": "ConvNeXt / min 3", "cnn_convnext_min1": "ConvNeXt / min 1",
    "cnn_dinov3_convnext": "DINOv3 ConvNeXt", "cnn_dinov3_vitl": "DINOv3 ViT-L", "cnn_dinov3_sat": "DINOv3 satellite ViT-L",
    "brightness": "Brightness rule",
}
plt.rcParams.update({"font.size": 11, "axes.titlesize": 12, "figure.facecolor": "white", "savefig.facecolor": "white"})


def save(fig, name, metadata):
    path = OUT / name
    fig.savefig(path, dpi=100)
    plt.close(fig)
    with Image.open(path) as image:
        assert image.width <= 1600
        image.save(path, optimize=True)
    # Compact publication draft PNGs, retaining distinct annotation colours.
    if path.stat().st_size > 1_000_000:
        with Image.open(path) as image:
            image.convert("RGB").quantize(colors=256).save(path, optimize=True)
    assert path.stat().st_size <= 1_000_000, path
    with Image.open(path) as image:
        metadata.update(width=image.width, height=image.height)
    metadata.update(bytes=path.stat().st_size, sha256=sha256(path.read_bytes()).hexdigest())
    return metadata


def panel(ax, item_id, reader, frame, context):
    item = context["items"][item_id]
    assert not item["layer_id"].startswith("fig_"), "Report-figure imagery prohibited in this draft"
    rows = frame[frame["reader_id"].eq(reader) & frame["item_id"].eq(item_id) & frame["repeat"].eq(1)]
    valid = rows[rows["eligible"].eq(True)]
    picks = valid.iloc[0]["picks"] if len(valid) else []
    key = context["keys"][item_id]["key_strict"]
    with Image.open(ROOT / item["image"]) as image:
        margin = (image.width - item["px"]) / 2
        # The stored reading image includes an outer grid-label margin. Only its square
        # image interior maps to the four-by-four cell coordinates used for overlays.
        ax.imshow(image.crop((margin, margin, margin + item["px"], margin + item["px"])), extent=(0, 4, 4, 0))
    for cells, colour, inset in ((key, KEY, .045), (picks, PICK, .115)):
        for cell in cells:
            x, y = ord(cell[0]) - ord("A"), int(cell[1:]) - 1
            ax.add_patch(Rectangle((x + inset, y + inset), 1 - 2 * inset, 1 - 2 * inset,
                                   edgecolor=colour, facecolor="none", linewidth=2.5))
    ax.set_xticks(np.arange(4) + .5, list("ABCD"))
    ax.set_yticks(np.arange(4) + .5, list("1234"))
    ax.tick_params(length=0)
    ax.set_xlim(0, 4)
    ax.set_ylim(4, 0)
    label = "abstained" if len(valid) and not picks else ", ".join(picks) if len(valid) else "no valid first-repeat record"
    ax.set_title(f"{LABELS[reader]}\n{label}")
    return dict(item_id=item_id, reader=reader, layer_id=item["layer_id"], key=key, picks=picks,
                run_id=valid.iloc[0]["run_id"] if len(valid) else None)


def figure_panels(name, pairs, title, frame, context, columns):
    rows = (len(pairs) + columns - 1) // columns
    fig, axes = plt.subplots(rows, columns, figsize=(min(16, 5.1 * columns), 5.3 * rows + .7), squeeze=False)
    details = [panel(ax, item, reader, frame, context) for ax, (item, reader) in zip(axes.flat, pairs)]
    for ax in list(axes.flat)[len(pairs):]:
        ax.axis("off")
    fig.suptitle(title, fontsize=14, y=.985)
    fig.legend(handles=[Patch(facecolor="none", edgecolor=KEY, label="Strict answer key", linewidth=2),
                        Patch(facecolor="none", edgecolor=PICK, label="Reader selection", linewidth=2)],
               loc="lower center", ncol=2, frameon=False)
    fig.tight_layout(rect=(.01, .055, .99, .94), h_pad=3.0)
    return save(fig, name, dict(panels=details, title=title))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frame, context = load_scored_runs("v3")
    score = json.loads((ROOT / "results/v3/scorecard.json").read_text())
    posthoc = json.loads((ROOT / "results/v3/posthoc.json").read_text())
    assert "gemini38_flash" in score["readers"] and "gemini38_flash" in posthoc["readers"], "Run after final Gemini scoring"
    manifest = {}
    counts = posthoc["A_position"]["cell_counts"]
    grid = np.array([[counts[c + str(r)] for c in "ABCD"] for r in range(1, 5)])
    fig, ax = plt.subplots(figsize=(6.4, 6.0))
    view = ax.imshow(grid, cmap="Purples", vmin=0, vmax=10)
    for (row, col), n in np.ndenumerate(grid):
        ax.text(col, row, str(n), ha="center", va="center", fontsize=20, color="white" if n > 5 else "#27232d")
    ax.set_xticks(range(4), list("ABCD")); ax.set_yticks(range(4), list("1234"))
    ax.set_title("Strict-key locations across ten features")
    fig.colorbar(view, ax=ax, label="Number of features", shrink=.8)
    fig.tight_layout()
    manifest["fig1_key_cells.png"] = save(fig, "fig1_key_cells.png", dict(cell_counts=counts))
    manifest["fig2_f4_item_016.png"] = figure_panels("fig2_f4_item_016.png", [("item_016", r) for r in D10],
        "F4 · April RGB · first repeat", frame, context, 2)
    manifest["fig3_cnn_f6_f7.png"] = figure_panels("fig3_cnn_f6_f7.png",
        [("item_032", "cnn_convnext_min1"), ("item_007", "cnn_convnext_min1")],
        "F6 (left) and F7 (right) · December RGB · same grass field", frame, context, 2)
    manifest["fig4_cnn_failure_item_009.png"] = figure_panels("fig4_cnn_failure_item_009.png",
        [("item_009", "cnn_convnext_min1")], "F8 · item_009 · April RGB\nSelected cell outside strict key", frame, context, 1)
    background = frame[frame["kind"].eq("background") & frame["eligible"].eq(True) & frame["repeat"].eq(1)
                       & frame["reader_id"].isin(D10[:3]) & ~frame["layer_id"].str.startswith("fig_")]
    counts_bg = background.assign(answered=background["picks"].map(bool)).groupby("item_id")["answered"].sum()
    candidates = sorted(counts_bg[counts_bg == 3].index)
    fallback = not candidates
    if fallback:
        candidates = sorted(counts_bg[counts_bg >= 2].index)
    assert candidates, "No background item meets the fixed figure-selection rule"
    chosen = candidates[0]
    manifest["fig5_background.png"] = figure_panels("fig5_background.png", [(chosen, r) for r in D10[:3]],
        f"Background · {chosen} · {context['items'][chosen]['layer_id']} · first repeat", frame, context, 3)
    manifest["fig5_background.png"]["fallback_at_least_two"] = fallback
    reader_ids = list(score["readers"])
    fig, ax = plt.subplots(figsize=(11.5, 7.0))
    for i, reader in enumerate(reader_ids):
        v = score["readers"][reader]["beyond_zero"]
        if v["value"] is None:
            continue
        colour = "#9b477b" if reader == "gemini38_flash" else "#28766b" if reader.startswith("cnn_") else "#395a88"
        ax.errorbar(v["value"], i, xerr=[[max(0, v['value'] - v['ci95'][0])], [max(0, v['ci95'][1] - v['value'])]],
                    fmt="o", capsize=4, color=colour, markersize=6)
    ax.axvline(0, color="#777777", linewidth=1, linestyle="--")
    ax.set_yticks(range(len(reader_ids)), [LABELS[r] for r in reader_ids])
    ax.invert_yaxis()
    ax.set_xlabel("Lift beyond position; abstentions scored as zero (95% feature-bootstrap interval)")
    ax.set_title("v3 readers: main measure")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=.15)
    fig.tight_layout()
    manifest["fig6_beyond_position.png"] = save(fig, "fig6_beyond_position.png", dict(readers=reader_ids))
    # Fixed description example rule; deterministic reader/run tie-break only within the lowest item.
    coded = frame[frame["eligible"].eq(True) & frame["repeat"].eq(1) & frame["reader_id"].isin(D10)
                  & ~frame["layer_id"].str.startswith("fig_")]
    code_field = "modern_confusion"
    examples = coded[coded[code_field].eq(1)]
    if examples.empty:
        code_field = "specific_false"
        examples = coded[coded[code_field].eq(1)]
    assert not examples.empty, "No coded example meets the fixed rule"
    example = examples.sort_values(["item_id", "reader_id", "run_id"]).iloc[0]
    manifest["description_example"] = {k: example[k] for k in ("run_id", "reader_id", "item_id", "layer_id", "description")}
    manifest["description_example"].update(code=code_field, tie_break="item_id, reader_id, run_id")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"figures": sum(k.endswith('.png') for k in manifest), "background_item": chosen,
                      "background_fallback": fallback, "example_item": example['item_id']}, indent=2))


if __name__ == "__main__":
    main()
