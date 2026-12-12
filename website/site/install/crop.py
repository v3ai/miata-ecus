#!/usr/bin/env python3
"""usage: crop.py <folder of renders from render_boards.py>: makes install-*.jpg and boards.json next to this script"""
import json, os, sys
import numpy as np
from PIL import Image
SRC, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
IDS = {'8993': '1989-93', '9495': '1994-95', '9697': '1996-97', '9900': '1999-2000', '0105': '2001-05'}
WANT = ['J1', 'J2', 'J3', 'J4', 'J5', 'JP1', 'U2', 'd:D3']
out = {}


def load(k, shot):
    return Image.open(f'{SRC}/{k}_{shot}.png').convert('RGB'), json.load(open(f'{SRC}/{k}_{shot}.json'))


def bbox(im):
    a = np.asarray(im).min(axis=2) < 200
    r, c = np.where(a.sum(1) > 8)[0], np.where(a.sum(0) > 8)[0]
    return c[0], r[0], c[-1] + 1, r[-1] + 1


def save(im, name, q=84):
    im.save(f'{HERE}/install-{name}.jpg', quality=q, optimize=True, progressive=True)
    return {'w': im.width, 'h': im.height}


for k, y in IDS.items():
    im, at = load(k, 'whole'); x0, y0, x1, y1 = bbox(im); m = 24
    box = (max(0, x0 - m), max(0, y0 - m), min(im.width, x1 + m), min(im.height, y1 + m)); c = im.crop(box); f = 1100 / c.width
    put = lambda p: [round((p[0] - box[0]) * f), round((p[1] - box[1]) * f)]
    out[k] = {**save(c.resize((1100, round(c.height * f)), Image.LANCZOS), y), 'at': {r: put(at[r]) for r in WANT}, 'holes': [put(p) for p in at['holes']]}
for shot in ('map', 'jumper', 'plugs'):
    im, _ = load('9697', shot); out[shot] = save(im.resize((1200, 900), Image.LANCZOS), shot)
# the bottom edge: the last 40 mm of the board; mm are counted from the board's left edge
im, at = load('9697', 'edge'); x0, y0, x1, y1 = bbox(im); meta = at['mm']
px = meta['px']; top = int(y1 - 40 * px); L = int(meta['left'] - 5 * px); R = int(meta['left'] + 160 * px)
c = im.crop((L, top, R, y1 + 4)); f = 1100 / c.width
out['edge'] = {**save(c.resize((1100, round(c.height * f)), Image.LANCZOS), 'edge'), 'x0': round((meta['left'] - L) * f, 1), 'mm': round(px * f, 3), 'bottom': round((y1 - top) * f)}
json.dump(out, open(f'{HERE}/boards.json', 'w'), indent=1); print(json.dumps(out)[:900])
