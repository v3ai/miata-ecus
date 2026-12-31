#!/usr/bin/env python3
"""Makes the small surface textures of the car page: viewer/car/tex/detail.webp, a column of square tiles that repeat without a seam.
   Red and green = the slope of the surface, blue = its height (128 = flat). All of it is computed here, nothing comes from a picture.
   The order of the tiles is LAYERS in viewer/car_gfx.js.   python3 car3d/textures.py"""
import os
import numpy as np
from PIL import Image
S = 512; R = np.random.default_rng(9697); Y, X = np.mgrid[0:S, 0:S] / S; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../viewer/car/tex')
f = np.fft.fftfreq(S) * S; FX, FY = np.meshgrid(f, f)

def band(lo, hi, sx=1, sy=1):                     # noise that repeats, with details between lo and hi per tile; sx, sy stretch it
    r = np.hypot(FX * sx, FY * sy); w = np.exp(-(r / hi) ** 2) * (1 - np.exp(-(r / max(lo, .01)) ** 2)); n = np.real(np.fft.ifft2(np.fft.fft2(R.standard_normal((S, S))) * w)); return n / n.std()
def cells(n, jitter=.9):                          # distance to the nearest and second nearest of n x n points
    p = (np.stack(np.meshgrid(range(n), range(n)), -1).reshape(-1, 2) + .5 + (R.random((n * n, 2)) - .5) * jitter) / n; a = np.full((S, S), 9.); b = a.copy()
    for q in p:
        d = np.hypot((X - q[0] + .5) % 1 - .5, (Y - q[1] + .5) % 1 - .5); m = d < a; b = np.where(m, a, np.minimum(b, d)); a = np.where(m, d, a)
    return a * n, b * n
def tile(h, slope, height=.18):
    h = h - h.mean(); h = h / max(h.std(), 1e-6); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)); k = slope / max(np.hypot(gx, gy).std(), 1e-6)
    return np.stack([.5 - gx * k * .5, .5 - gy * k * .5, .5 + np.clip(h * height, -.5, .5)], -1)
def weave(n, twill=False):
    u, v = X * n, Y * n; over = (np.floor(u) + np.floor(v)) % (4 if twill else 2) < (2 if twill else 1); a = np.sin(np.pi * (u % 1)); b = np.sin(np.pi * (v % 1)); return np.where(over, a * .7 + .3 * b + .35, b * .7 + .3 * a) + .12 * band(40, 160)

a, b = cells(26); g1 = np.clip((b - a) * 2.2, 0, 1) ** .6; a, b = cells(60); g2 = np.clip((b - a) * 2.2, 0, 1) ** .6; tufts, _ = cells(44)
fl = np.kron(R.random((S // 8, S // 8, 3)), np.ones((8, 8, 1)))
L = [
    tile(band(10, 60) + .7 * np.clip(band(30, 120), -1, 3), .30),                              # 0 cast metal: sand grain
    tile(band(2, 220, 1, .02) + .5 * band(2, 200, .02, 1) * (band(1, 4) > .8), .16, .2),         # 1 worked metal: fine lines
    tile(g2 + .15 * band(20, 90), .26, .15),                                                     # 2 moulded plastic: fine grain
    tile(g1 + .25 * band(8, 40), .34, .2),                                                      # 3 vinyl and leather: pebble grain with creases
    tile(weave(32), .5, .2),                                                                    # 4 woven cloth
    tile(1 - tufts + .5 * band(30, 160), .7, .28),                                              # 5 carpet
    tile(band(12, 140) + .5 * band(2, 10), .14, .16),                                            # 6 rubber
    tile(weave(48, True), .42, .2),                                                             # 7 canvas of the soft top
    np.clip(.5 + (fl - .5) * .9, 0, 1),                                                         # 8 paint: flakes
    tile(band(1, 5) + .5 * band(4, 20) + .35 * band(3, 200, 1, .03), .05, .22),                    # 9 smudges and wear, for large areas
]
os.makedirs(OUT, exist_ok=True); im = np.concatenate([np.clip(t, 0, 1) for t in L]); p = os.path.join(OUT, 'detail.webp'); Image.fromarray((im * 255 + .5).astype('uint8')).save(p, quality=52, method=6)
print('detail.webp', im.shape, os.path.getsize(p) // 1024, 'KB')
