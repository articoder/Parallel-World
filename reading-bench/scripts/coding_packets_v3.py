#!/usr/bin/env python3
"""Make masked review packets and append attributed visual judgements.

Generate base packets first and Gemini packets after its run finishes. Review
uses only packets.csv and the PNGs; the append command resolves opaque ids
internally and never displays the run mapping, keys or reader identities.
"""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from PIL import Image, ImageDraw

from readbench.config import ROOT_DIR
from readbench.geo.grid import CELLS
from readbench.scoring.aggregate import valid_runs
from readbench.scoring.coding import CSV_FIELDS, CODE_FIELDS
from readbench.scoring.report import load_scored_runs

PACKETS = Path('/Users/jiajiezhang/Data/parallel-worlds/reading-bench-close/packets')
MAP = ROOT_DIR / 'data/coding/v3_packet_map.csv'
CODES = ROOT_DIR / 'data/coding/description_codes.csv'
FIELDS = ('packet_id', 'layer_id', 'cells', 'shapes', 'confidence', 'description')
BASE = ('gpt61_sol_xhigh', 'opus55_xhigh', 'gpt6_astra')
CODER = 'AI: Codex (closing session)'


def read_csv(path):
    return list(csv.DictReader(path.open(newline=''))) if path.exists() else []


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def generate(batch):
    frame, context = load_scored_runs('v3')
    rows = valid_runs(frame)
    readers = BASE if batch == 'base' else ('gemini38_flash',)
    rows = rows[rows['repeat'].eq(1) & rows['reader_id'].isin(readers)]
    rows = rows.sort_values(['reader_id', 'item_id', 'run_id'])
    rows = rows.iloc[np.random.default_rng(20261106).permutation(len(rows))]
    mapping = read_csv(MAP)
    packets = read_csv(PACKETS / 'packets.csv')
    by_run = {row['run_id']: row['packet_id'] for row in mapping}
    by_packet = {row['packet_id']: row for row in packets}
    PACKETS.mkdir(parents=True, exist_ok=True)
    for row in rows.itertuples():
        if row.run_id in by_run:
            packet_id = by_run[row.run_id]
        else:
            packet_id = f'packet_{len(mapping) + 1:03d}'
            mapping.append(dict(packet_id=packet_id, run_id=row.run_id))
            by_run[row.run_id] = packet_id
        item = context['items'][row.item_id]
        image = Image.open(ROOT_DIR / 'data/items/v2' / f'{row.item_id}.png').convert('RGB')
        draw = ImageDraw.Draw(image)
        margin, step = (image.width - item['px']) / 2, item['px'] / 4
        for cell in row.picks:
            y, x = divmod(CELLS.index(cell), 4)
            draw.rectangle((margin+x*step+3, margin+y*step+3,
                margin+(x+1)*step-3, margin+(y+1)*step-3), outline='#00e5ff', width=6)
        image.resize((900, round(image.height*900/image.width)), Image.Resampling.LANCZOS).save(PACKETS / f'{packet_id}.png')
        packet = dict(packet_id=packet_id, layer_id=row.layer_id,
            cells=json.dumps(row.picks), shapes=json.dumps(row.shapes),
            confidence=row.answer.get('confidence', ''), description=row.description)
        if packet_id in by_packet:
            if by_packet[packet_id] != packet:
                raise ValueError('Existing packet content changed: ' + packet_id)
        else:
            packets.append(packet)
    write_csv(MAP, ('packet_id', 'run_id'), mapping)
    write_csv(PACKETS / 'packets.csv', FIELDS, packets)
    print(f'{len(rows)} {batch} review packets; {len(packets)} packets in total')


def append():
    judgements = json.load(sys.stdin)
    if not 1 <= len(judgements) <= 20:
        raise ValueError('Append one to twenty visual judgements at a time')
    mapping = {r['packet_id']: r['run_id'] for r in read_csv(MAP)}
    old = read_csv(CODES)
    seen = {r['run_id'] for r in old}
    if len(seen) != len(old):
        raise ValueError('Existing duplicate run_id')
    output = []
    for judgement in judgements:
        packet_id, sf, generic, modern, note = judgement
        run_id = mapping[packet_id]
        if run_id in seen:
            raise ValueError('Already coded packet: ' + packet_id)
        if any(type(v) is not int or v not in (0, 1) for v in (sf, generic, modern)):
            raise ValueError('Binary labels must be 0 or 1')
        if not note.startswith('AI visual review:'):
            raise ValueError('A visual reason is required')
        seen.add(run_id)
        output.append(dict(run_id=run_id, coder=CODER,
            coded_at=datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            **dict(zip(CODE_FIELDS, (sf, generic, modern))), note=note))
    # Append preserves all bytes of the existing 108 v1 rows and earlier batches.
    with CODES.open('a', newline='') as stream:
        csv.DictWriter(stream, fieldnames=CSV_FIELDS).writerows(output)
    print(f'Appended {len(output)} judgements; closing-session total '
          f'{sum(r["coder"] == CODER for r in old) + len(output)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['base', 'gemini', 'append'])
    args = parser.parse_args()
    append() if args.action == 'append' else generate(args.action)
