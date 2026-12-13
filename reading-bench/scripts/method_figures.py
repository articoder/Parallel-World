#!/usr/bin/env python3
"""Draw the Section 9 method figures of the technical report as schematic SVGs, in English and Chinese.

fig_visual_matching(.zh).svg walks one visual matching model through item_016. It recomputes all 16
prototype scores from the cached DINOv3 web ViT-L vectors and stops if the three it selects differ
from the saved run record. fig_main_score(.zh).svg scores that answer, and the four centre squares,
on the same image with the benchmark's own scoring functions, and stops if the model's main score
differs from the post hoc results file. The figures carry no survey pixels and no outline shapes:
tiles are plain grey squares, and the answer key is shown as the share of each square inside it.

    conda run -n readbench python scripts/method_figures.py
"""

from decimal import Decimal, ROUND_HALF_UP
from html import escape
import json
from pathlib import Path
import sys

import numpy as np
from shapely import box

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from readbench.geo.grid import CELLS
from readbench.readers.cnn import _normalise, prototype_answer
from readbench.scoring.position import CENTRE, _lift, _position_only_lift

OUT = ROOT / "report/figures"
SET_ID, TARGET, READER = "v3", "item_016", "cnn_dinov3_vitl"
CENTRE_PICKS = [cell for cell in CELLS if cell in CENTRE]

# Colours follow Figure 1 (greys, blue flow arrows) and Figures 3, 6 and 7
# (magenta for squares inside a mapped outline, cyan for a tool's selection).
# The cyan is darkened from #00e5ff so that it keeps 3:1 contrast on white.
INK, MUTED, RULE, FILL, FAINT = "#202124", "#62636b", "#b9bac1", "#e6e6e9", "#8b8c94"
KEY, PICK = "#d000d0", "#0097a7"
FONTS = {
    "en": '-apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif',
    "zh": '-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", system-ui, sans-serif',
}
STYLE = """
    text { font-family: FONTS; fill: #62636b; letter-spacing: SPACING; }
    .k { font-size: 13px; font-weight: 600; }
    .t { font-size: 17px; font-weight: 600; fill: #202124; }
    .f { font-size: 15.5px; }
    .num { font-weight: 600; fill: #202124; }
    .dot { fill: #8b8c94; }
    .lab { font-size: 12px; font-weight: 600; fill: #202124; }
    .sub { font-size: 11.5px; }
    .g { font-size: 12px; font-weight: 600; text-anchor: middle; }
    .v { font-size: 11px; text-anchor: middle; font-variant-numeric: tabular-nums; letter-spacing: -0.01em; }
    .vs { font-size: 10px; text-anchor: middle; font-variant-numeric: tabular-nums; letter-spacing: -0.01em; }
    .vp { font-weight: 600; fill: #202124; }
    .mid { font-size: 13px; fill: #202124; font-variant-numeric: tabular-nums; }
    .big { font-size: 21px; font-weight: 600; fill: #202124; font-variant-numeric: tabular-nums; }
    .panel { fill: #f7f7f8; stroke: #e6e6e9; stroke-width: 1; }
    .arrow { fill: none; stroke: #345fcc; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
    .link { fill: none; stroke: #8b8c94; stroke-width: 1.3; stroke-dasharray: 2 3; }
    .ct { font-size: 34px; font-weight: 600; fill: #202124; }
    .ct .sn { fill: #62636b; }
    .cf { font-size: 30px; }
    .compact { display: none; }
    @media (max-width: 559px) {
      .full, .fine, .lab, .sub, .g, .mid, .big { display: none; }
      .compact { display: inline; }
      .arrow { stroke-width: 4.5; }
    }
"""


def load_records():
    keys = {row["item_id"]: row for row in map(json.loads, (ROOT / "data/keys" / SET_ID / "keys.jsonl").read_text().splitlines())}
    rows = list(map(json.loads, (ROOT / "data/items" / SET_ID / "items.jsonl").read_text().splitlines()))
    return {row["item_id"]: {**row, **keys[row["item_id"]]} for row in rows}


def walkthrough_data(items):
    """Recompute the prototype walkthrough for TARGET exactly as readbench.readers.cnn does."""
    target = dict(items[TARGET])
    folder = ROOT / "data/embeddings" / SET_ID / READER
    scored = [dict(row) for row in items.values() if row["kind"] != "dev"]
    same_layer = [row for row in scored if row["layer_id"] == target["layer_id"] and row["item_id"] != TARGET]
    target_box = box(*target["bounds_bng"])
    kept = [row for row in same_layer if row.get("feature") != target["feature"]
            and target_box.intersection(box(*row["bounds_bng"])).area == 0]
    dropped = [row for row in same_layer if row not in kept]
    for row in kept + [target]:
        row["embeddings"] = np.load(folder / f"{row['item_id']}.npy", allow_pickle=False)
    foreground = [e for row in kept for cell, e in zip(CELLS, row["embeddings"]) if cell in row["key_strict"]]
    background = [e for row in kept for cell, e in zip(CELLS, row["embeddings"]) if cell not in row["key_strict"]]
    query = _normalise(target["embeddings"])
    scores = query @ _normalise(np.mean(foreground, axis=0)) - query @ _normalise(np.mean(background, axis=0))
    answer, _ = prototype_answer(target["embeddings"], target, kept, min_other_features=1)
    picks = [pick.cell for pick in answer.cells]

    saved = next(json.loads(line) for line in (ROOT / "runs" / SET_ID / f"{READER}.jsonl").read_text().splitlines()
                 if json.loads(line)["item_id"] == TARGET)
    if [pick["cell"] for pick in saved["answer"]["cells"]] != picks or answer.description != saved["answer"]["description"]:
        raise SystemExit("Recomputed selection differs from the saved run record")
    return dict(target=target, kept=kept, dropped=dropped, scores=dict(zip(CELLS, map(float, scores))),
                picks=picks, n_fg=len(foreground), n_bg=len(background), run_id=saved["run_id"])


def scoring_data(items, picks):
    """Score two answers on TARGET with the benchmark's own lift and position functions."""
    target = items[TARGET]
    features = [row for row in items.values() if row["kind"] == "feature"]
    keys_by_feature = {}
    for row in sorted(features, key=lambda r: (r["feature"], r["item_id"])):
        keys_by_feature.setdefault(row["feature"], {})[frozenset(row["key_strict"])] = None
    keys_by_feature = {feature: tuple(keys) for feature, keys in sorted(keys_by_feature.items())}
    if any(len(keys) != 1 for keys in keys_by_feature.values()):
        raise SystemExit("A feature has more than one answer key; the small grids would need one per key")
    key = frozenset(target["key_strict"])
    answers = []
    for name, chosen in (("model", picks), ("centre", CENTRE_PICKS)):
        others = {feature: _lift(chosen, keys[0]) for feature, keys in keys_by_feature.items() if feature != target["feature"]}
        position = _position_only_lift(chosen, target["feature"], keys_by_feature)
        if abs(position - sum(others.values()) / len(others)) > 1e-12:
            raise SystemExit("Position score differs from the mean of the per-feature scores")
        raw = _lift(chosen, key)
        answers.append(dict(name=name, picks=list(chosen), hits=len(key.intersection(chosen)), raw=raw,
                            others=others, position=position, main=raw - position))
    posthoc = json.loads((ROOT / "results" / SET_ID / "posthoc.json").read_text())["C_feature_values"][READER]
    if abs(answers[0]["main"] - posthoc[str(target["feature"])]) > 1e-9:
        raise SystemExit("Main score differs from results/v3/posthoc.json")
    return dict(target=target, key=sorted(key, key=CELLS.index), overlap=target["overlap_frac"],
                keys_by_feature={f: sorted(k[0], key=CELLS.index) for f, k in keys_by_feature.items()}, answers=answers)


def text_lines(x, y, lines, cls="f", step=20.5, dot=True):
    """Bulleted fact blocks in the manner of Figure 1. lines: list of bullets, each a list of lines."""
    out = []
    for bullet in lines:
        if dot:
            out.append(f'<circle class="dot" cx="{x - 9}" cy="{y - 5}" r="1.9"/>')
        for line in bullet:
            out.append(f'<text class="{cls}" x="{x}" y="{y}">{line}</text>')
            y += step
    return "\n".join(out), y


def n(value):
    return f'<tspan class="num">{value}</tspan>'


def barcode(x, y, width, height, seed):
    """A short row of bars standing for one vector of numbers."""
    rng = np.random.default_rng(seed)
    bars, step = [], 3
    for index in range(int(width // step)):
        h = height * (0.25 + 0.75 * rng.random())
        bars.append(f'<rect x="{x + index * step:.1f}" y="{y + height - h:.1f}" width="1.8" height="{h:.1f}" fill="{FAINT}"/>')
    return "".join(bars)


def fmt(value):
    """Four decimals as in the saved run record; negatives carry a true minus sign."""
    return f"{value:.4f}" if value > 0 else "−" + f"{abs(value):.4f}"


def pp(value, sign=True):
    """A share as percentage points, one decimal rounded half up, true minus sign, plus sign when asked."""
    text = str(Decimal(repr(abs(value) * 100)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    if text == "0.0":
        return text
    return ("−" if value < 0 else "+" if sign else "") + text


def grid(x, y, c, key=(), picks=(), key_width=2.2, pick_width=2.6, fills=None):
    """A 4 by 4 grid with magenta answer key outlines and cyan selection outlines."""
    out = []
    for index, cell in enumerate(CELLS):
        X, Y = x + (index % 4) * c, y + (index // 4) * c
        out.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{c}" height="{c}" fill="{(fills or {}).get(cell, "#ffffff")}" stroke="{RULE}" stroke-width="1"/>')
    for index, cell in enumerate(CELLS):
        X, Y = x + (index % 4) * c, y + (index // 4) * c
        if cell in key:
            i = key_width
            out.append(f'<rect x="{X + i:.1f}" y="{Y + i:.1f}" width="{c - 2 * i:.1f}" height="{c - 2 * i:.1f}" fill="none" stroke="{KEY}" stroke-width="{key_width}"/>')
        if cell in picks:
            i = key_width * 2 + pick_width * 0.6
            out.append(f'<rect x="{X + i:.1f}" y="{Y + i:.1f}" width="{c - 2 * i:.1f}" height="{c - 2 * i:.1f}" fill="none" stroke="{PICK}" stroke-width="{pick_width}"/>')
    return "".join(out)


def grid_labels(x, y, c, cls="g", dy=8, dx=14):
    return "".join(f'<text class="{cls}" x="{x + i * c + c / 2:.1f}" y="{y - dy}">{letter}</text>'
                   f'<text class="{cls}" x="{x - dx}" y="{y + i * c + c / 2 + 4:.1f}">{i + 1}</text>' for i, letter in enumerate("ABCD"))


def arrows(xs, ws, y):
    out = []
    for x, w in zip(xs[:-1], ws[:-1]):
        a, b = x + w + 9, x + w + 31
        out.append(f'<g class="arrow"><line x1="{a}" y1="{y}" x2="{b}" y2="{y}"/><polyline points="{b - 6},{y - 6} {b},{y} {b - 6},{y + 6}"/></g>')
    return "".join(out)


def step_text(xs, PY, PH, T, facts):
    """Step label, two-line title and bulleted facts under each panel; returns the elements and the last baseline."""
    out, ends = [], []
    for i, x in enumerate(xs):
        out.append(f'<text class="k" x="{x}" y="{PY + PH + 28}">{T["steps"][i]}</text>')
        out.extend(f'<text class="t" x="{x}" y="{PY + PH + 51 + j * 21}">{line}</text>' for j, line in enumerate(T["titles"][i]))
        body, end = text_lines(x, PY + PH + 99, facts[i])
        out.append(body)
        ends.append(end)
    return out, ends


def document(lang, W, H, title, desc, note, parts, full, compact):
    style = STYLE.replace("FONTS", FONTS[lang]).replace("SPACING", "-0.005em" if lang == "en" else "0")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="fig-title fig-desc" lang="{'en-GB' if lang == 'en' else 'zh-Hans'}">
  <title id="fig-title">{escape(title)}</title>
  <desc id="fig-desc">{escape(desc)}</desc>
  <!-- Generated by scripts/method_figures.py {note}; schematic shapes only, no survey imagery or outline shapes. -->
  <!-- Below 560 px of rendered width (phones) the style switches to the compact labels. -->
  <style>{style}  </style>
  <rect width="{W}" height="{H}" fill="#ffffff"/>
  {chr(10).join(parts)}
  <g class="full">
  {chr(10).join(full)}
  </g>
  <g class="compact">
  {chr(10).join(compact)}
  </g>
</svg>
"""


VISUAL = {
    "en": dict(
        encoder="DINOv3 web ViT-L", target="Target", feature="Feature {}", background="Background",
        fg_title="Feature prototype", fg_sub="mean of {} squares", bg_title="Background prototype", bg_sub="mean of {} squares",
        steps=["Step 1", "Step 2", "Step 3", "Step 4"],
        titles=[["Cut a clean tile", "into 16 squares"], ["Use other features", "as examples"],
                ["Average them into", "two prototypes"], ["Score each square,", "keep the top 3"]],
        compact=["Squares", "Examples", "Average", "Select"],
        title="How a visual matching model chooses squares, step by step, on one April colour photograph",
        facts=lambda d: [
            [[f"{n(1000)} × {n(1000)} px tile,", "no grid or labels"], [f"{n(16)} squares of", f"{n(250)} × {n(250)} px"],
             ["Each becomes", f"{n('1,024')} numbers"]],
            [["Same map layer:", "April colour photo"], [f"{n(d['n_drop'])} of {n(d['n_other'])} other patches", "overlap it: dropped"],
             [f"{n(d['n_keep'])} kept; never the", "target’s own feature"]],
            [[f"{n(d['n_fg'])} mapped squares", "make the feature", "prototype"], [f"The other {n(d['n_bg'])}", "make the background", "prototype"]],
            [["Score = similarity to feature prototype", "minus similarity to background prototype"],
             [f"Top {n(3)} above zero: {', '.join(d['picks'])} (A4 is {n('4th')})"]],
        ],
        legend=lambda d: [("Mapped squares; the target’s are", "used only to score the answer"),
                          (f"Selected: {n(d['hits'])} of {n(len(d['picks']))} are mapped",)],
        compact_facts=lambda d: [f"{n(16)} squares", f"{n(d['n_keep'])} patches", f"{n(d['n_fg'])} + {n(d['n_bg'])}", ", ".join(d["picks"])],
        desc=lambda d: (
            f"Four numbered steps, one for each numbered step in the text, using {TARGET} (Feature 4, April 2024 colour photograph) "
            f"and the DINOv3 web ViT-L model. Step 1: the clean 1000 by 1000 pixel tile, with no grid or labels, is cut into 16 squares "
            f"of 250 by 250 pixels, and the frozen model turns each square into 1,024 numbers. Step 2: examples come from other scored "
            f"patches on the same April colour layer, drawn to scale as footprints; {d['n_drop']} of the {d['n_other']} other patches overlap "
            f"the target on the ground and are dropped, leaving {d['n_keep']}: Feature 8, Feature 1 and one background area, with their mapped "
            f"squares in magenta. Step 3: the {d['n_fg']} mapped squares are averaged into a feature prototype and the other {d['n_bg']} "
            f"squares into a background prototype. Step 4: each target square scores its similarity to the feature prototype minus its "
            f"similarity to the background prototype: " + "; ".join(f"{c} {fmt(d['scores'][c])}" for c in CELLS)
            + f". The top three above zero are selected: {', '.join(d['picks'])}. A4 is also above zero but ranks fourth. The target's own "
            f"mapped squares, used only for scoring, are {', '.join(d['key'])}, so {d['hits']} of the {len(d['picks'])} selected squares are mapped."),
    ),
    "zh": dict(
        encoder="DINOv3 ViT-L", target="待测图", feature="遗迹 {}", background="背景区域",
        fg_title="遗迹原型", fg_sub="{} 个方格的平均", bg_title="背景原型", bg_sub="{} 个方格的平均",
        steps=["第 1 步", "第 2 步", "第 3 步", "第 4 步"],
        titles=[["干净图块", "切成 16 个方格"], ["取其他遗迹", "作为样例"], ["平均成", "两个原型"], ["给每格打分，", "保留前 3 名"]],
        compact=["方格", "样例", "平均", "选格"],
        title="视觉匹配模型如何在一张 4 月彩色照片上逐步选出方格",
        facts=lambda d: [
            [[f"{n(1000)} × {n(1000)} 像素", "图块，无网格和坐标"], [f"{n(16)} 个方格，", f"每格 {n(250)} × {n(250)} 像素"],
             ["每格变成", f"{n(1024)} 个数字"]],
            [["同一图层：", "4 月彩色照片"], [f"其余 {n(d['n_other'])} 块中 {n(d['n_drop'])} 块", "与待测图重叠，剔除"],
             [f"保留 {n(d['n_keep'])} 块，且不含", "待测遗迹本身"]],
            [[f"{n(d['n_fg'])} 个遗迹方格", "组成遗迹原型"], [f"其余 {n(d['n_bg'])} 个方格", "组成背景原型"]],
            [["得分 = 与遗迹原型的相似度", "减去与背景原型的相似度"],
             [f"高于零的前 {n(3)} 名：{'、'.join(d['picks'])}", f"（A4 也高于零，但排第 {n(4)}）"]],
        ],
        legend=lambda d: [("已测绘方格；待测图自身的", "只用于给答案计分"),
                          (f"选中：{n(len(d['picks']))} 格中 {n(d['hits'])} 格已测绘",)],
        compact_facts=lambda d: [f"{n(16)} 格", f"{n(d['n_keep'])} 块", f"{n(d['n_fg'])} + {n(d['n_bg'])}", "、".join(d["picks"])],
        desc=lambda d: (
            f"四个编号步骤，与正文的四个编号步骤一一对应，示例为 {TARGET}（遗迹 4，2024 年 4 月彩色照片）和 DINOv3 通用图像版 ViT-L 模型。"
            f"第 1 步：把无网格、无坐标的 1000 × 1000 像素干净图块切成 16 个 250 × 250 像素的方格，冻结模型把每格变成 1024 个数字。"
            f"第 2 步：样例取自同一 4 月彩色图层上的其他计分局部图，按实际范围和比例画出；其余 {d['n_other']} 块中有 {d['n_drop']} 块与待测图地面重叠而被剔除，"
            f"剩下 {d['n_keep']} 块：遗迹 8、遗迹 1 和一块背景区域，其中已测绘方格用品红色表示。"
            f"第 3 步：{d['n_fg']} 个已测绘方格平均成遗迹原型，其余 {d['n_bg']} 个方格平均成背景原型。"
            f"第 4 步：每个待测方格的得分等于它与遗迹原型的相似度减去与背景原型的相似度："
            + "；".join(f"{c} {fmt(d['scores'][c])}" for c in CELLS)
            + f"。高于零的前三名被选中：{'、'.join(d['picks'])}。A4 也高于零，但排第四。"
            f"待测图自身的已测绘方格只用于计分，为 {'、'.join(d['key'])}，因此选中的 {len(d['picks'])} 格中有 {d['hits']} 格已测绘。"),
    ),
}


def visual_matching_svg(data, lang):
    T = VISUAL[lang]
    W, PY, PH = 960, 22, 276
    xs, ws = [24, 228, 432, 636], [164, 164, 164, 300]
    target, scores, picks = data["target"], data["scores"], data["picks"]
    key = [c for c in CELLS if c in target["key_strict"]]
    d = dict(data, key=key, hits=len(set(key).intersection(picks)), n_drop=len(data["dropped"]), n_keep=len(data["kept"]),
             n_other=len(data["dropped"]) + len(data["kept"]))
    parts = [f'<rect class="panel" x="{x}" y="{PY}" width="{w}" height="{PH}" rx="10"/>' for x, w in zip(xs, ws)]

    # Step 1: the clean tile, the same tile cut into 16 squares, the frozen encoder, one vector per square.
    s = 64
    ox, oy = xs[0] + ws[0] / 2 - s / 2, PY + 18

    def tile(X, Y):
        return (f'<rect x="{X}" y="{Y}" width="{s}" height="{s}" fill="{FILL}"/>'
                f'<path d="M{X + 6} {Y + s - 14} C{X + 20} {Y + 22} {X + 40} {Y + 16} {X + s - 4} {Y + 26}" fill="none" stroke="{RULE}" stroke-width="1.5"/>'
                f'<path d="M{X + 10} {Y + s - 4} C{X + 24} {Y + 44} {X + 42} {Y + 42} {X + s - 6} {Y + 50}" fill="none" stroke="{RULE}" stroke-width="1.5"/>')

    parts.append(tile(ox, oy) + f'<rect x="{ox}" y="{oy}" width="{s}" height="{s}" fill="none" stroke="{INK}" stroke-width="1.3"/>')
    parts.append(f'<path class="link" d="M{ox + s / 2} {oy + s + 5} V{oy + s + 17}"/>')
    cy = oy + s + 22
    gaps = "".join(f'<line x1="{ox + g}" y1="{cy - 1}" x2="{ox + g}" y2="{cy + s + 1}"/><line x1="{ox - 1}" y1="{cy + g}" x2="{ox + s + 1}" y2="{cy + g}"/>'
                   for g in (s / 4, s / 2, 3 * s / 4))
    parts.append(tile(ox, cy) + f'<g stroke="#f7f7f8" stroke-width="4">{gaps}</g>')
    parts.append(f'<path class="link" d="M{ox + s / 2} {cy + s + 5} V{cy + s + 17}"/>')
    by = cy + s + 21
    parts.append(f'<rect x="{xs[0] + 12}" y="{by}" width="{ws[0] - 24}" height="28" rx="6" fill="#ffffff" stroke="{MUTED}" stroke-width="1.2"/>'
                 f'<text class="lab" x="{xs[0] + ws[0] / 2}" y="{by + 18.5}" text-anchor="middle">{T["encoder"]}</text>')
    parts.append(f'<path class="link" d="M{ox + s / 2} {by + 33} V{by + 43}"/>')
    parts.append(barcode(ox, by + 46, s, 16, 1) + f'<text class="lab fine" x="{ox + s + 8}" y="{by + 60}">×16</text>')

    # Step 2: footprints of every scored patch on the target's layer, to scale, north up.
    rows = data["dropped"] + data["kept"] + [target]
    xmin = min(r["bounds_bng"][0] for r in rows) - 3
    xmax = max(r["bounds_bng"][2] for r in rows) + 3
    ymin = min(r["bounds_bng"][1] for r in rows) - 3
    ymax = max(r["bounds_bng"][3] for r in rows) + 3
    mx, my, mw, mh = xs[1] + 14, PY + 16, ws[1] - 28, PH - 32
    scale = min(mw / (xmax - xmin), mh / (ymax - ymin))
    mx += (mw - (xmax - xmin) * scale) / 2

    def rect_of(row):
        x0, y0, x1, y1 = row["bounds_bng"]
        return mx + (x0 - xmin) * scale, my + (ymax - y1) * scale, (x1 - x0) * scale, (y1 - y0) * scale

    for row in data["dropped"]:
        X, Y, Wd, Ht = rect_of(row)
        parts.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}" fill="none" stroke="{RULE}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    labels = []
    for row in sorted(data["kept"], key=lambda r: r["bounds_bng"][0] - r["bounds_bng"][2]):
        X, Y, Wd, Ht = rect_of(row)
        cells = "".join(
            f'<rect x="{X + (ord(c[0]) - 65) * Wd / 4:.1f}" y="{Y + (int(c[1]) - 1) * Ht / 4:.1f}" width="{Wd / 4:.1f}" height="{Ht / 4:.1f}" fill="{KEY}" fill-opacity="0.85"/>'
            for c in row["key_strict"])
        parts.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}" fill="#ffffff"/>{cells}'
                     f'<rect x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}" fill="none" stroke="{MUTED}" stroke-width="1.3"/>')
        if row.get("feature") is None:
            labels.append(f'<text class="sub fine" x="{X + Wd / 2:.1f}" y="{Y + Ht + 14:.1f}" text-anchor="middle">{T["background"]}</text>')
        elif Wd > 70:
            labels.append(f'<text class="sub fine" x="{X + Wd - 5:.1f}" y="{Y + 16:.1f}" text-anchor="end">{T["feature"].format(row["feature"])}</text>')
        else:
            labels.append(f'<text class="sub fine" x="{X:.1f}" y="{Y - 5:.1f}">{T["feature"].format(row["feature"])}</text>')
    X, Y, Wd, Ht = rect_of(target)
    parts.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}" fill="none" stroke="{INK}" stroke-width="2.2"/>'
                 f'<text class="lab fine" x="{X + 5:.1f}" y="{Y + 15:.1f}">{T["target"]}</text>')
    parts.extend(labels)

    # Step 3: unit squares averaged into two vectors.
    x3, y3 = xs[2] + 14, PY + 18
    units = "".join(f'<rect x="{x3 + (i % 4) * 13}" y="{y3 + 38 + (i // 4) * 13}" width="10" height="10" fill="{KEY}" fill-opacity="0.85"/>'
                    for i in range(data["n_fg"]))
    parts.append(f'<text class="lab" x="{x3}" y="{y3 + 12}">{T["fg_title"]}</text>'
                 f'<text class="sub" x="{x3}" y="{y3 + 28}">{T["fg_sub"].format(data["n_fg"])}</text>' + units
                 + f'<path class="link" d="M{x3 + 58} {y3 + 50} H{x3 + 72}"/>' + barcode(x3 + 78, y3 + 40, 57, 20, 2))
    y3b = y3 + 118
    units = "".join(f'<rect x="{x3 + (i % 6) * 9}" y="{y3b + 38 + (i // 6) * 9}" width="7" height="7" fill="{RULE}"/>'
                    for i in range(data["n_bg"]))
    mid = y3b + 38 + -(-data["n_bg"] // 6) * 9 / 2
    parts.append(f'<text class="lab" x="{x3}" y="{y3b + 12}">{T["bg_title"]}</text>'
                 f'<text class="sub" x="{x3}" y="{y3b + 28}">{T["bg_sub"].format(data["n_bg"])}</text>' + units
                 + f'<path class="link" d="M{x3 + 58} {mid} H{x3 + 72}"/>' + barcode(x3 + 78, mid - 10, 57, 20, 3))

    # Step 4: the 16 scores on the target grid, the answer key (magenta) and the selection (cyan).
    c, gx, gy = 60, xs[3] + 40, PY + 26
    parts.append(grid(gx, gy, c, key, picks, fills={cell: FILL for cell in CELLS if scores[cell] > 0}))
    for index, cell in enumerate(CELLS):
        X, Y = gx + (index % 4) * c, gy + (index // 4) * c
        parts.append(f'<text class="v fine{" vp" if scores[cell] > 0 else ""}" x="{X + c / 2}" y="{Y + c / 2 + 4}">{fmt(scores[cell])}</text>')
    parts.append(grid_labels(gx, gy, c))
    parts.append(arrows(xs, ws, PY + PH / 2))

    full, ends = step_text(xs, PY, PH, T, T["facts"](d))
    y = ends[3]
    for lines, colour, width in zip(T["legend"](d), (KEY, PICK), (2.2, 2.6)):
        full.append(f'<rect x="{xs[3] - 14}" y="{y - 11}" width="10" height="10" fill="none" stroke="{colour}" stroke-width="{width}"/>')
        for line in lines:
            full.append(f'<text class="f" x="{xs[3]}" y="{y}">{line}</text>')
            y += 20.5
    H = int(max([y] + ends) - 20.5 + 14)
    compact = [f'<text class="ct" x="{x}" y="{PY + PH + 48}"><tspan class="sn">{i + 1}</tspan> {T["compact"][i]}</text>'
               f'<text class="cf" x="{x}" y="{PY + PH + 90}">{T["compact_facts"](d)[i]}</text>' for i, x in enumerate(xs)]
    return document(lang, W, H, T["title"], T["desc"](d), f"from saved run {data['run_id']}", parts, full, compact)


SCORING = {
    "en": dict(
        steps=["Step 1", "Step 2", "Step 3", "Step 4"],
        titles=[["Mark the", "answer key"], ["Score hits", "above chance"], ["Score the same squares", "by position alone"],
                ["Subtract to get", "the main score"]],
        key_note=["% of each square inside", "the mapped outline"], key_rule="≥ 0.5%: answer key",
        rows={"model": "DINOv3 web ViT-L", "centre": "Four centre squares"},
        raw_head="hits − chance", other_head="Same squares on each other feature", mean="average", main_head="raw − position",
        compact=["Key", "Raw", "Position", "Main"],
        title="How the main score is worked out on one image, for the model's answer and for the four centre squares",
        facts=lambda d: [
            [["Squares with 0.5% or", "more of their ground", "inside the outline"], ["Never shown to", "any tool"]],
            [["Share of chosen squares", "that hit, minus the", "share that is mapped"], ["Percentage points;", "blank answers score 0"]],
            [[f"The same squares scored against the other {n(9)}", "features’ answer keys, then averaged"],
             ["Centre squares are mapped on most features,", "so they score well without looking"]],
            [["Raw score minus", "position score"], ["Scores are then", "averaged over", "images and features"]],
        ],
        compact_facts=lambda d: [f"{n(len(d['key']))} squares", "hits − chance", "other features", "difference"],
        desc=lambda d: (
            f"Four numbered steps on {TARGET} (Feature 4, April 2024 colour photograph), shown for two answers: the three squares chosen "
            f"by DINOv3 web ViT-L and a fixed choice of the four centre squares. Step 1, the answer key: the share of each square inside the "
            f"mapped outline, " + "; ".join(f"{c} {d['overlap'][c] * 100:.1f}%" for c in d["key"]) + ", 0 elsewhere; squares with 0.5% or more "
            f"form the key, {', '.join(d['key'])}. " + " ".join(
                f"{d['label'][a['name']]} ({', '.join(a['picks'])}): {a['hits']} of {len(a['picks'])} squares hit, so the raw score is "
                f"{a['hits']}/{len(a['picks'])} minus {len(d['key'])}/16, {pp(a['raw'])} percentage points; on the other nine features' keys the "
                f"same squares score " + ", ".join(f"Feature {f} {pp(v)}" for f, v in a["others"].items())
                + f", average {pp(a['position'])}; main score {pp(a['raw'])} minus {pp(a['position'])}, {pp(a['main'])}."
                for a in d["answers"])),
    ),
    "zh": dict(
        steps=["第 1 步", "第 2 步", "第 3 步", "第 4 步"],
        titles=[["标出", "参照方格"], ["计算命中率", "高出盲猜多少"], ["同一组方格", "只凭位置能得几分"], ["两者相减", "得到主得分"]],
        key_note=["每格落在已测绘轮廓内", "的面积占比（%）"], key_rule="≥ 0.5% 即为参照方格",
        rows={"model": "DINOv3 ViT-L 通用图像版", "centre": "只选中间 4 格"},
        raw_head="命中 − 盲猜", other_head="同一组方格在其余各遗迹上", mean="平均", main_head="未校正 − 位置分",
        compact=["参照", "未校正", "位置", "主得分"],
        title="一张图像上主得分如何算出：模型的答案与只选中间 4 格的对比",
        facts=lambda d: [
            [["地面至少 0.5% 落在", "已测绘轮廓内的方格"], ["轮廓从不展示给", "任何工具"]],
            [["所选方格的命中比例，", "减去已测绘方格占比"], ["单位为百分点；", "留空计 0 分"]],
            [[f"同一组方格逐一对照其余 {n(9)} 处遗迹的", "参照方格计分，再取平均"],
             ["中间方格在多数遗迹中都被测绘，", "不看图也能得分"]],
            [["未校正得分减去", "位置得分"], ["之后再对图像和", "遗迹取平均"]],
        ],
        compact_facts=lambda d: [f"{n(len(d['key']))} 格", "命中 − 盲猜", "其余遗迹", "相减"],
        desc=lambda d: (
            f"在 {TARGET}（遗迹 4，2024 年 4 月彩色照片）上的四个编号步骤，对比两种答案：DINOv3 通用图像版 ViT-L 选出的 3 个方格，以及固定只选中间 4 格。"
            f"第 1 步，参照方格：各方格落在已测绘轮廓内的面积占比为 " + "；".join(f"{c} {d['overlap'][c] * 100:.1f}%" for c in d["key"])
            + f"，其余为 0；不低于 0.5% 的方格组成参照方格 {'、'.join(d['key'])}。" + "".join(
                f"{d['label'][a['name']]}（{'、'.join(a['picks'])}）：{len(a['picks'])} 格中命中 {a['hits']} 格，未校正得分为 "
                f"{a['hits']}/{len(a['picks'])} 减 {len(d['key'])}/16，即 {pp(a['raw'])} 个百分点；同一组方格在其余 9 处遗迹的参照方格上得分为 "
                + "，".join(f"遗迹 {f} {pp(v)}" for f, v in a["others"].items())
                + f"，平均 {pp(a['position'])}；主得分 {pp(a['raw'])} 减 {pp(a['position'])}，为 {pp(a['main'])}。"
                for a in d["answers"])),
    ),
}


def main_score_svg(data, lang):
    T = SCORING[lang]
    W, PY, PH = 960, 22, 250
    xs, ws = [24, 228, 444, 804], [164, 176, 320, 132]
    key, overlap, answers = data["key"], data["overlap"], data["answers"]
    d = dict(data, label=T["rows"])
    parts = [f'<rect class="panel" x="{x}" y="{PY}" width="{w}" height="{PH}" rx="10"/>' for x, w in zip(xs, ws)]

    # Step 1: share of each square inside the outline, and the squares that form the key.
    c, gx, gy = 33, xs[0] + 24, PY + 30
    parts.append(grid(gx, gy, c, key))
    for index, cell in enumerate(CELLS):
        X, Y = gx + (index % 4) * c, gy + (index // 4) * c
        share = overlap.get(cell, 0.0)
        label = f"{share * 100:.1f}" if share else "0"
        parts.append(f'<text class="v fine{" vp" if cell in key else ""}" x="{X + c / 2}" y="{Y + c / 2 + 4}">{label}</text>')
    parts.append(grid_labels(gx, gy, c, dx=12))
    ny = gy + 4 * c + 22
    parts.extend(f'<text class="sub" x="{xs[0] + 14}" y="{ny + i * 15}">{line}</text>' for i, line in enumerate(T["key_note"]))
    parts.append(f'<rect class="fine" x="{xs[0] + 14}" y="{ny + 25}" width="10" height="10" fill="none" stroke="{KEY}" stroke-width="2.2"/>'
                 f'<text class="sub" x="{xs[0] + 30}" y="{ny + 34}">{T["key_rule"]}</text>')

    # Steps 2 to 4: one row per answer.
    for r, a in enumerate(answers):
        ry = PY + 14 + r * 120
        if r:
            parts.extend(f'<line x1="{x + 12}" y1="{ry - 8}" x2="{x + w - 12}" y2="{ry - 8}" stroke="{FILL}" stroke-width="1"/>'
                         for x, w in zip(xs[1:], ws[1:]))
        x2 = xs[1] + 14
        parts.append(f'<text class="lab" x="{x2}" y="{ry + 12}">{T["rows"][a["name"]]}</text>')
        parts.append(grid(x2, ry + 24, 18, key, a["picks"], key_width=1.6, pick_width=2))
        tx = x2 + 84
        parts.append(f'<text class="sub" x="{tx}" y="{ry + 42}">{T["raw_head"]}</text>'
                     f'<text class="mid" x="{tx}" y="{ry + 66}">{a["hits"]}/{len(a["picks"])} − {len(key)}/16</text>'
                     f'<text class="big" x="{tx}" y="{ry + 96}">{pp(a["raw"])}</text>')

        slot, size = 33, 26
        x3 = xs[2] + (ws[2] - (8 * slot + size)) / 2
        for i, (feature, value) in enumerate(a["others"].items()):
            X = x3 + i * slot
            other_key = data["keys_by_feature"][feature]
            cells = []
            for index, cell in enumerate(CELLS):
                cx, cy_ = X + (index % 4) * size / 4, ry + 36 + (index // 4) * size / 4
                cells.append(f'<rect x="{cx:.2f}" y="{cy_:.2f}" width="{size / 4:.2f}" height="{size / 4:.2f}" '
                             f'fill="{KEY if cell in other_key else "#ffffff"}" fill-opacity="{0.85 if cell in other_key else 1}" stroke="{RULE}" stroke-width="0.5"/>')
            for index, cell in enumerate(CELLS):
                if cell in a["picks"]:
                    cx, cy_ = X + (index % 4) * size / 4, ry + 36 + (index // 4) * size / 4
                    cells.append(f'<rect x="{cx + 0.8:.2f}" y="{cy_ + 0.8:.2f}" width="{size / 4 - 1.6:.2f}" height="{size / 4 - 1.6:.2f}" fill="none" stroke="{PICK}" stroke-width="1.6"/>')
            parts.append("".join(cells))
            parts.append(f'<text class="vs fine" x="{X + size / 2:.1f}" y="{ry + 30}">{feature}</text>'
                         f'<text class="vs fine" x="{X + size / 2:.1f}" y="{ry + 77}">{pp(value)}</text>')
        parts.append(f'<text class="sub" x="{x3}" y="{ry + 12}">{T["other_head"]}</text>')
        parts.append(f'<text class="sub" x="{x3}" y="{ry + 96}">{T["mean"]}</text>'
                     f'<text class="big" x="{x3 + 8 * slot + size}" y="{ry + 96}" text-anchor="end">{pp(a["position"])}</text>')

        x4 = xs[3] + 14
        parts.append(f'<text class="sub" x="{x4}" y="{ry + 42}">{T["main_head"]}</text>'
                     f'<text class="mid" x="{x4}" y="{ry + 66}">{pp(a["raw"], sign=False)} − ({pp(a["position"])})</text>'
                     f'<text class="big" x="{x4}" y="{ry + 96}">{pp(a["main"])}</text>')
    parts.append(arrows(xs, ws, PY + PH / 2))

    full, ends = step_text(xs, PY, PH, T, T["facts"](d))
    H = int(max(ends) - 20.5 + 14)
    compact = [f'<text class="ct" x="{x}" y="{PY + PH + 48}"><tspan class="sn">{i + 1}</tspan> {T["compact"][i]}</text>'
               f'<text class="cf" x="{x}" y="{PY + PH + 90}">{T["compact_facts"](d)[i]}</text>' for i, x in enumerate(xs)]
    return document(lang, W, H, T["title"], T["desc"](d), "from the v3 answer keys and saved runs", parts, full, compact)


def main():
    items = load_records()
    walk = walkthrough_data(items)
    score = scoring_data(items, walk["picks"])
    for lang, suffix in (("en", ""), ("zh", ".zh")):
        (OUT / f"fig_visual_matching{suffix}.svg").write_text(visual_matching_svg(walk, lang))
        (OUT / f"fig_main_score{suffix}.svg").write_text(main_score_svg(score, lang))
    print("visual matching: picks", walk["picks"], "pool", walk["n_fg"], walk["n_bg"])
    for a in score["answers"]:
        print(a["name"], a["picks"], "raw", pp(a["raw"]), "position", pp(a["position"]), "main", pp(a["main"]),
              {f: pp(v) for f, v in a["others"].items()})


if __name__ == "__main__":
    main()
