#!/usr/bin/env python3
"""Audit the authorised Whitehawk v1 mirror; read TIFF tags, never pixels.

Run: /opt/anaconda3/bin/python -I reading-bench/data_sources/inspect_tiffs.py
Source rasters and downloads are read-only. Only local_manifest.csv is written.
"""

from PIL import Image

Image.MAX_IMAGE_PIXELS = None

import argparse
import csv
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
MIRROR = Path('/Users/jiajiezhang/Data/parallel-worlds/Shared_Data')
ARCHIVE = HERE.parents[1] / 'archive/discussions-2026-10-05/sources/shared-files/Interpretation'
BASES = (
    'Veg_indices/RGB/April ortho RGB clipped',
    'Veg_indices/December/D10-NDRE-NDVI clr',
)
SUFFIXES = ('.tfw', '.tif', '.tif.aux.xml')
FEATURE_SUFFIXES = ('.cpg', '.dbf', '.prj', '.qix', '.qmd', '.shp', '.shx')
COPIED_FROM = {
    BASES[0] + '.tif': '/Users/jiajiezhang/Downloads/April ortho RGB clipped.tif',
    BASES[1] + '.tif': '/Users/jiajiezhang/Downloads/December Partial/D10-NDRE-NDVI clr.tif',
}
FIELDS = (
    'sharepoint_path,local_path,bytes,size_check,sha256,width,height,pages,epsg,'
    'pixel_size_x,pixel_size_y,origin_x,origin_y,kind_guess,index_guess,month_guess,note'
).split(',')


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def size_check(size, source):
    if source['bytes_exact']:
        return 'exact' if size == int(source['bytes_exact']) else 'mismatch'
    amount, unit = source['size_display'].split()
    expected = float(amount) * {'bytes': 1, 'KB': 1024, 'MB': 1024**2, 'GB': 1024**3}[unit]
    if unit == 'bytes':
        return 'exact' if size == expected else 'mismatch'
    return 'within_1pct' if abs(size - expected) / expected <= 0.01 else 'mismatch'


def geokeys(directory):
    directory = tuple(directory or ())
    keys = {}
    if len(directory) >= 4:
        for i in range(4, min(len(directory), 4 + int(directory[3]) * 4), 4):
            key, location, count, value = directory[i:i + 4]
            if location == 0 and count == 1:
                keys[int(key)] = int(value)
    return keys


def tiff_tags(path):
    result = {}
    notes = []
    with Image.open(path) as im:
        result.update(width=im.width, height=im.height, pages=im.n_frames)
        tags = im.tag_v2
        scale = tuple(tags.get(33550, ()))
        tie = tuple(tags.get(33922, ()))
        keys = geokeys(tags.get(34735))
        if len(scale) >= 2:
            result.update(pixel_size_x=scale[0], pixel_size_y=scale[1])
        else:
            notes.append('GeoTIFF tag 33550 absent')
        if len(tie) >= 6:
            # Model coordinates of raster (0, 0), accounting for the tie point.
            result['origin_x'] = tie[3] - tie[0] * scale[0] if scale else tie[3]
            result['origin_y'] = tie[4] + tie[1] * scale[1] if scale else tie[4]
        else:
            notes.append('GeoTIFF tag 33922 absent')
        # A custom projected CRS must not be replaced with its geographic base CRS.
        code = keys.get(3072, keys.get(2048))
        if code not in (None, 0, 32767):
            result['epsg'] = code
            if code not in (4326, 27700):
                notes.append(f'CRS outside expected pair: EPSG:{code}')
        else:
            notes.append(f'EPSG unavailable/custom: GeoKeys 3072={keys.get(3072)}, 2048={keys.get(2048)}')
            aux = Path(str(path) + '.aux.xml')
            if aux.exists():
                srs = ET.parse(aux).getroot().findtext('.//SRS')
                notes.append('aux.xml SRS: ' + (srs or 'no SRS element'))
            else:
                notes.append('aux.xml missing; CRS text unavailable')
        notes.append(f'Pillow metadata only; mode={im.mode}; bands={len(im.getbands())}; pages=top-level IFDs')
        if tags.get(330):
            notes.append('SubIFDs present; pages excludes nested SubIFDs')
    return result, notes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mirror', type=Path, default=MIRROR)
    parser.add_argument('--inventory', type=Path, default=HERE / 'sharepoint_inventory.csv')
    parser.add_argument('--output', type=Path, default=HERE / 'local_manifest.csv')
    args = parser.parse_args()
    with args.inventory.open(newline='', encoding='utf-8') as f:
        inventory = {r['sharepoint_path']: r for r in csv.DictReader(f)}
    expected = {base + suffix for base in BASES for suffix in SUFFIXES}
    expected.update('Interpretation/Features_Pre_ex_poly' + s for s in FEATURE_SUFFIXES)
    actual = {p.relative_to(args.mirror).as_posix() for p in args.mirror.rglob('*') if p.is_file()}
    if actual != expected:
        raise SystemExit(json.dumps({'missing': sorted(expected - actual), 'unexpected': sorted(actual - expected)}))
    rows = []
    for relative in sorted(expected):
        path = args.mirror / relative
        row = dict.fromkeys(FIELDS, '')
        row.update(sharepoint_path=relative, local_path=str(path), bytes=path.stat().st_size)
        row['size_check'] = size_check(row['bytes'], inventory[relative])
        row['sha256'] = sha256(path)
        notes = []
        if relative in COPIED_FROM:
            original = Path(COPIED_FROM[relative])
            if original.stat().st_size != row['bytes'] or sha256(original) != row['sha256']:
                raise SystemExit(f'Copy differs from original: {relative}')
            notes.append('Copied (not moved) from ' + str(original) + '; source/copy SHA-256 equal')
        if path.suffix.lower() == '.tif':
            metadata, tag_notes = tiff_tags(path)
            row.update(metadata)
            notes.extend(tag_notes)
            if relative.startswith(BASES[0]):
                row.update(kind_guess='rgb', index_guess='RGB', month_guess='apr')
                notes.append('Guesses from filename April ortho RGB clipped')
            else:
                row.update(kind_guess='index_colour', index_guess='NDRE-NDVI', month_guess='dec')
                notes.append('Guesses from December directory and D10-NDRE-NDVI clr filename')
        if relative.startswith('Interpretation/'):
            archived = ARCHIVE / path.name
            if archived.exists():
                notes.append('Archive SHA-256 ' + ('equal' if sha256(archived) == row['sha256'] else 'DIFFERENT'))
            else:
                notes.append('Archive counterpart missing')
        row['note'] = '; '.join(notes)
        rows.append(row)
    with args.output.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({'files': len(rows), 'bytes': sum(r['bytes'] for r in rows),
                      'mismatches': [r['sharepoint_path'] for r in rows if r['size_check'] == 'mismatch'],
                      'tiffs': [r for r in rows if str(r['local_path']).lower().endswith('.tif')]}, indent=2))
    if any(r['size_check'] == 'mismatch' for r in rows):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
