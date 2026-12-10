"""Fixed diagnostic image variants, with no writes to historical caches."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt

from common import ASSETS, HERE, ROOT, digest, inputs, write_json
from readbench.config import load_protocol, load_site
from readbench.geo.grid import draw_item
from readbench.geo.render import Bounds, _warp, valid_fraction

# Reuse the installed OpenCV package; retain the diagnostic environment's NumPy.
sys.path.append('/opt/anaconda3/lib/python3.12/site-packages')
import cv2

LAYERS = {layer.id: layer for layer in load_site().layers}
PROTOCOL = load_protocol()
STRETCH = json.loads((ROOT / 'data/qa/stretch.json').read_text())


def render(layer, bounds, px=1000):
    ds = _warp(layer, bounds, px, px)
    valid = ds.GetRasterBand(ds.RasterCount).ReadAsArray() > 0
    if layer.kind in {'rgb', 'index_colour'}:
        rgb = np.stack([ds.GetRasterBand(i).ReadAsArray() for i in range(1, 4)], axis=-1)
        rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    elif layer.kind == 'hillshade':
        rgb = np.repeat(ds.GetRasterBand(1).ReadAsArray()[:, :, None], 3, axis=2)
    elif layer.kind in {'band_grey', 'index_grey'}:
        values = ds.GetRasterBand(1).ReadAsArray()
        valid &= np.isfinite(values)
        low, high = STRETCH[layer.id]['range']
        grey = (np.clip((np.nan_to_num(values, nan=low) - low) / (high - low), 0, 1) * 255
                if high > low else np.where(values > low, 255, 0))
        rgb = np.repeat(grey.astype(np.uint8)[:, :, None], 3, axis=2)
    else:
        raise ValueError(f'Unregistered source kind: {layer.kind}')
    rgb = rgb.copy()
    rgb[~valid] = 0
    return rgb, valid


def enhance(rgb, valid, kind):
    if kind not in {'rgb', 'band_grey', 'index_grey'}:
        return rgb.copy()
    if not valid.any():
        raise ValueError('No valid image pixels')
    filled = rgb.copy()
    if not valid.all():
        indices = distance_transform_edt(~valid, return_distances=False, return_indices=True)
        filled[~valid] = rgb[tuple(indices[:, ~valid])]
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    if kind == 'rgb':
        lab = cv2.cvtColor(filled, cv2.COLOR_RGB2LAB)
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        result = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    else:
        result = np.repeat(clahe.apply(filled[:, :, 0])[:, :, None], 3, axis=2)
    result[~valid] = rgb[~valid]
    return result


def quadrant_grid(rgb, row, column):
    """Two by two cells retain their labels in the original four by four grid."""
    config = PROTOCOL.render
    px, margin = config.image_px, config.margin_px
    out = Image.new('RGB', (px + 2 * margin, px + 2 * margin), 'white')
    overlay = Image.new('RGBA', (px, px))
    lines = ImageDraw.Draw(overlay)
    lines.line((px // 2, 0, px // 2, px - 1), fill=tuple(config.grid_line_rgba), width=config.grid_line_px)
    lines.line((0, px // 2, px - 1, px // 2), fill=tuple(config.grid_line_rgba), width=config.grid_line_px)
    out.paste(Image.alpha_composite(Image.fromarray(rgb).convert('RGBA'), overlay).convert('RGB'), (margin, margin))
    draw = ImageDraw.Draw(out)
    font = ImageFont.load_default(size=config.label_font_px)
    small = ImageFont.load_default(size=max(12, round(config.label_font_px * 0.7)))
    for i in range(2):
        centre = margin + (i + 0.5) * px / 2
        draw.text((centre, margin / 2), chr(65 + column * 2 + i), font=font, fill='black', anchor='mm')
        draw.text((margin / 2, centre), str(row * 2 + i + 1), font=font, fill='black', anchor='mm')
    if config.label_mode == 'cell':
        for r in range(2):
            for c in range(2):
                name = f'{chr(65 + column * 2 + c)}{row * 2 + r + 1}'
                x, y = margin + c * px // 2 + 6, margin + r * px // 2 + 6
                bbox = draw.textbbox((x, y), name, font=small, anchor='lt')
                draw.rectangle((bbox[0]-2, bbox[1]-2, bbox[2]+2, bbox[3]+2), fill='white')
                draw.text((x, y), name, font=small, fill='black', anchor='lt')
    return out


def variants(item):
    layer = LAYERS[item['layer_id']]
    bounds = Bounds(*item['bounds_bng'])
    rgb, valid = render(layer, bounds)
    clean = np.asarray(Image.open(ROOT / item['tile']).convert('RGB'))
    if not np.array_equal(rgb, clean):
        raise ValueError(f"Source render differs from the frozen clean tile: {item['item_id']}")
    original = ROOT / item['image']
    if not np.array_equal(np.asarray(draw_item(Image.fromarray(clean), PROTOCOL)), np.asarray(Image.open(original))):
        raise ValueError('Grid rendering differs from the frozen input')
    output = ASSETS / 'variants' / item['item_id']
    output.mkdir(parents=True, exist_ok=True)
    applicable = layer.kind in {'rgb', 'band_grey', 'index_grey'}
    contrast = output / 'contrast.png' if applicable else original
    if applicable:
        draw_item(Image.fromarray(enhance(clean, valid, layer.kind)), PROTOCOL).save(contrast)
    quadrants = []
    for row in range(2):
        for col in range(2):
            b = Bounds(bounds.xmin + col * bounds.width / 2, bounds.ymax - (row+1) * bounds.height / 2,
                       bounds.xmin + (col+1) * bounds.width / 2, bounds.ymax - row * bounds.height / 2)
            q, _ = render(layer, b)
            path = output / f'quadrant_{row*2+col+1}.png'
            quadrant_grid(q, row, col).save(path)
            quadrants.append(str(path))
    context = None
    coverage = None
    # Report hillshade has no confirmed flight date, so it cannot receive dated RGB.
    if layer.kind != 'rgb' and layer.kind != 'hillshade':
        reference = LAYERS.get(f'{layer.month}_rgb')
        if reference is not None and reference.survey == layer.survey:
            coverage = valid_fraction(reference, bounds)
            if coverage >= 0.98:
                ctx, _ = render(reference, bounds)
                context = output / 'rgb_context.png'
                draw_item(Image.fromarray(ctx), PROTOCOL).save(context)
    paths = [str(original), str(contrast), *quadrants] + ([str(context)] if context else [])
    return {'item_id': item['item_id'], 'original': str(original), 'contrast': str(contrast),
            'contrast_applied': applicable, 'quadrants': quadrants,
            'context': str(context) if context else None, 'context_coverage': coverage,
            'source_render_exact': True, 'valid_fraction': float(valid.mean()),
            'sha256': {p: digest(p) for p in sorted(set(paths))}}


def preview(item_id):
    items, _ = inputs()
    record = variants(items[item_id])
    panels = [('Original target', record['original']), ('Fixed mild CLAHE', record['contrast'])]
    if record['context']:
        panels.append(('Same-date RGB context', record['context']))
    panels += [(f'Quadrant {n+1}, global labels', p) for n, p in enumerate(record['quadrants'])]
    width = 540
    sheet = Image.new('RGB', (width * 3, 580 * ((len(panels)+2)//3)), 'white')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
    for n, (title, path) in enumerate(panels):
        x, y = n % 3 * width, n // 3 * 580
        draw.text((x+12, y+10), title, font=font, fill='black')
        sheet.paste(Image.open(path).resize((width, width)), (x, y+40))
    path = ASSETS / 'representative.png'
    sheet.save(path)
    write_json(HERE / 'representative.json', {'image': str(path), 'item': record, 'opencv': cv2.__version__})
    print(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['preview', 'all'])
    args = parser.parse_args()
    if args.action == 'preview':
        preview('item_001')
    else:
        approval = json.loads((HERE / 'visual_approval.json').read_text())
        if approval.get('approved') is not True:
            raise RuntimeError('Representative visual approval is required')
        items, _ = inputs()
        rows = [variants(item) for item in items.values()]
        write_json(HERE / 'image_manifest.json', rows)
        print('Prepared variants:', len(rows))
