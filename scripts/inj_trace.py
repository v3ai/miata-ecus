#!/usr/bin/env python3
"""A port injector's working inductance, read off a published oscilloscope trace.

The page http://sonic.net/~mikebr/ecm_555/inj_inductance.html (2004) gives 32.8 mH (needle closed) and 23.5 mH (open) for
a high-impedance injector, "off of a Toyota I think". Its formula, L = V x dt / di, leaves out the voltage the coil's own
resistance takes, so both are too high. This reads the current trace from the same page, takes that voltage off, and
integrates the flux and the energy that went into the coil. The energy is what a clamp has to deal with at turn-off;
part of it is lost in the iron and in moving the needle, so the result is an upper limit for this injector.

usage: inj_trace.py hp_54504.gif       (from the page's images; not kept in this repository)
"""
import sys
import numpy as np
from PIL import Image

SHUNT = 0.0978                                          # ohm, from the page
X0, X1, Y0, YDIV = 16.5, 516.5, 417.5, 382 / 8          # plot box in pixels: 10 x 8 divisions
MARKERS = {.24e-3: 16.29, .54e-3: 28.83, 1.1e-3: 39.69, 1.43e-3: 53.89, 1.66e-3: 67.26}     # s: mV, the scope's readouts

a = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
green = (a[..., 1] > 150) & (a[..., 0] < 90) & (a[..., 2] < 90)
pts = []
for x in range(18, 516):
    c = np.where(green[185:418, x])[0] + 185
    c = c[c < 365] if x > 120 else c                    # the scope's own text sits below the trace
    if len(c):
        pts.append((x, c.min()))
xs, ys = np.array(pts, float).T
t = (xs - X0) / (X1 - X0) * 5e-3 - 0.5e-3               # 500 us per division, from -500 us
i = (Y0 - ys) / YDIV * 20e-3 / SHUNT                    # 20 mV per division
on = (t >= 0) & (t < 3.28e-3)
t, i = t[on], i[on]

worst = max(abs(np.interp(q, t, i) * SHUNT * 1e3 - mv) for q, mv in MARKERS.items())
print(f'trace against the scope\'s own readouts: within {worst:.1f} mV')
final = i[t > 2.9e-3].mean()
for volts in (14.0, 13.7):
    res = volts / final
    v = volts - i * res
    dflux = (v[1:] + v[:-1]) / 2 * np.diff(t)
    energy = np.sum((i[1:] + i[:-1]) / 2 * dflux)
    print(f'{volts} V: {final:.2f} A, {res:.1f} ohm in all; flux / I = {dflux.sum() / final * 1e3:.1f} mH; '
          f'energy {energy * 1e3:.1f} mJ, 2E / I^2 = {2 * energy / final ** 2 * 1e3:.1f} mH')
for name, t1, t2 in (('closed', .24e-3, .54e-3), ('open', 1.43e-3, 1.66e-3)):
    i1, i2 = MARKERS[t1] / SHUNT / 1e3, MARKERS[t2] / SHUNT / 1e3
    slope = (i2 - i1) / (t2 - t1)
    print(f'{name}: {14 / slope * 1e3:.1f} mH as published, {(14 - (i1 + i2) / 2 * 14 / final) / slope * 1e3:.1f} mH with the resistance taken off')
sys.exit(int(worst > 1.5))
