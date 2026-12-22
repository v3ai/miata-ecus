"""Detailed models of the connectors KiCad's 3D library does not have, built from real dimensions (used by pcb3d.py).

  TE 174917 / 176122 / 178780   Mazda ECU headers, two rows     TE customer drawings C-174917 (rev M9), C-178780 (rev P10)
  TE 353830-5                   2001-05 header, three rows      measured on TE's catalogue views (front, side, rear, top)
  Molex 43045 / 43650           Micro-Fit, horizontal, upright  KiCad's footprint outlines (from Molex's drawings), part photos
  JST PUD                       2 mm, two rows, both entries  JST's drawing ePUD.pdf, pages 2, 4 and 5 (heights, outline), details by eye
  Molex 47219-2001              hinged microSD holder           measured on a part photo taken on a 1 mm grid, KiCad's footprint

Everything is in the footprint's own frame, mm: x, y as in KiCad (y down the board), z up from the board's BOTTOM face (top at
1.6). The shapes are drawn for this project; no maker's CAD file is used.
"""
import math, re
import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

T = 1.6                                             # board thickness
BLACK, DARK, TIN, STEEL, GOLD = (24, 24, 26), (12, 12, 13), (165, 163, 146), (198, 196, 160), (181, 129, 54)
NATURAL = (226, 221, 205)                           # unpigmented nylon (JST)
IVORY, GREY = (238, 227, 198), (134, 137, 139)      # unfilled ("natural") and grey PBT: the headers' colours in TE's tables
HEADER_COLOUR = {'6': GREY}                          # by the part number's last digit: 174917-6 and 176122-6; 178780-1 and 353830-5 are natural


class Build:
    """collects meshes by colour; `to` maps the footprint's frame to the world"""

    def __init__(self, to):
        self.to, self.out = to, {}

    def add(self, col, m, via=None):
        g = (lambda p: self.to(*via(*p))) if via else (lambda p: self.to(*p))
        o = np.array(g((0., 0., 0.)))
        J = np.array([np.array(g(e)) - o for e in ((1., 0, 0), (0, 1., 0), (0, 0, 1.))])
        f = m.faces if np.linalg.det(J) > 0 else m.faces[:, ::-1]
        m = trimesh.Trimesh(np.array([g(p) for p in m.vertices]), f, process=True)
        self.out.setdefault(col, []).append(trimesh.graph.smooth_shade(m, angle=math.radians(32)))

    def prism(self, col, poly, axis, a, b, via=None, edit=None):
        """a polygon pushed from a to b: in (x, y) along z, in (x, z) along y, in (y, z) along x"""
        for p in getattr(poly, 'geoms', [poly]):
            if p.is_empty or p.area < 1e-4:
                continue
            m = trimesh.creation.extrude_polygon(p, abs(b - a)); u, v, w = m.vertices.T; w = w + min(a, b)
            V = {'z': (u, v, w), 'y': (u, w, v), 'x': (w, u, v)}[axis]; F = m.faces[:, ::-1] if axis == 'y' else m.faces
            V = np.column_stack(V)
            self.add(col, trimesh.Trimesh(edit(V) if edit else V, F, process=False), via)

    def box(self, col, x0, x1, y0, y1, z0, z1, via=None):
        self.prism(col, box(x0, y0, x1, y1), 'z', z0, z1, via)

    def wire(self, col, x, path, w, t, via=None):
        """a square pin: centre line in (y, z) with rounded bends, w wide (x), t thick"""
        self.prism(col, LineString(fillet(path, 0.9)).buffer(t / 2, cap_style=2, join_style=2), 'x', x - w / 2, x + w / 2, via)


def fillet(pts, r, n=6):
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = map(np.array, (a, b, c)); u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        k = min(r, 0.45 * np.linalg.norm(a - b), 0.45 * np.linalg.norm(c - b)); p, q = b + u * k, b + v * k
        out += [tuple((1 - s) ** 2 * p + 2 * s * (1 - s) * b + s * s * q) for s in np.linspace(0, 1, n)]
    return out + [pts[-1]]


def rnd(p, r):
    return p.buffer(-r).buffer(r, 6)


# ------------------------------------------------------------------------------------------------ TE, two rows
def te_two_row(B, pads, holes, col):
    """pads: (name, x, y) with the plug's number first in the name; holes: (x, y) of the screw holes under the feet"""
    xs = [x for _, x, _ in pads]; X0, X1 = min(xs) - 3.85, max(xs) + 3.85
    FRONT, FLOOR, REAR = -25.5, -11.0, -7.0          # mating face, floor of the cavities, back of the housing
    LO, HI = T + 3.9, T + 21.9                       # the housing stands on 3.9 mm feet
    plugs = {}
    for n, x, y in pads:
        plugs.setdefault(n[0], set()).add(round(x, 2))
    plugs = sorted((sorted(v) for v in plugs.values()), key=lambda v: v[0])
    outer = rnd(box(X0, LO, X1, HI), 0.45)
    cav, ribs, span = [], [], []
    for c in plugs:
        gaps = np.diff(c); wide = {c[i] for i in range(len(c)) for g in (gaps[max(0, i - 1):i + 1]) if g > 3.2}
        if wide:
            wide |= {c[0], c[-1]}                    # the 1.8 mm power blades sit at the ends of the hybrid plugs
        m = 2.35 if wide else 2.1
        a, b = c[0] - m, c[-1] + m; span.append((a, b, c, wide))
        hole = [rnd(box(a, LO + 1.5, b, HI - 4.8), 0.35)]
        mid = (a + b) / 2                            # the keying above: slots for the plug's ribs, a wide one for its latch
        hole.append(box(mid - 2.6, HI - 5, mid + 2.6, HI - 1.5))
        x = a + 0.3
        while x + 2.7 < b:
            if x + 2.7 < mid - 3.4 or x > mid + 3.4:
                hole.append(rnd(box(x, HI - 5.2, x + 2.7, HI - 1.5), 0.5))
            x += 4.3
        cav.append(unary_union(hole))
        ribs += [x for x in np.arange(a + 2.6, b - 1.5, 4.6)]
    seams = [Polygon([(s - 0.45, HI + .1), (s, HI - 0.55), (s + 0.45, HI + .1)]) for s in [(p[1] + q[0]) / 2 for p, q in zip(span, span[1:])]]
    B.prism(col, outer.difference(unary_union(cav + seams)), 'y', FRONT, FLOOR)
    B.prism(col, outer, 'y', FLOOR, REAR - 1.5)
    slots = []
    for a, b, c, _ in span:                          # the back is cored out between the rows of pins
        n = max(1, round((b - a) / 14)); w = (b - a - 1.2) / n
        for k in range(n):
            u0, u1 = a + 0.6 + k * w + 0.5, a + 0.6 + (k + 1) * w - 0.5
            slots += [rnd(box(u0, LO + 14.6, u1, LO + 16.4), 0.6), rnd(box(u0, LO + 11.1, u1, LO + 13.0), 0.6), rnd(box(u0, LO + 5.5, u1, LO + 7.2), 0.6)]
    B.prism(col, outer.difference(unary_union(slots)), 'y', REAR - 1.5, REAR)
    for x in ribs:
        B.box(col, x - 0.4, x + 0.4, FRONT + 1.2, FLOOR, LO + 1.4, LO + 2.1)
    for x, y in holes:                               # feet, with the screw's pilot hole
        a, b = (x - 3.4, x + 6.0) if x < X0 + 8 else (x - 6.0, x + 3.4) if x > X1 - 8 else (x - 5.7, x + 5.7)
        if a < X0 - 1 or b > X1 + 1:                 # 174917: an ear past the end of the housing
            a, b = (x - 3.2, x + 6.2) if x < X0 + 8 else (x - 6.2, x + 3.2)
        B.prism(col, box(a, REAR - 8.5 + 0.2, b, REAR).difference(Point(x, y).buffer(1.25, 16)), 'z', T, LO + 0.05)
    for a, b, c, wide in span:
        for n, x, y in pads:
            if round(x, 2) not in c:
                continue
            w = 1.8 if round(x, 2) in wide else 0.64
            z = T + (12.9 if abs(y) < 1 else 7.7); tip = FLOOR - (8.0 if w > 1 else 7.1)
            B.prism(TIN, Polygon([(x - w / 2, FLOOR), (x + w / 2, FLOOR), (x + w / 2, tip + 0.7), (x + w / 4, tip), (x - w / 4, tip), (x - w / 2, tip + 0.7)]),
                    'z', z - 0.32, z + 0.32)
            B.wire(TIN, x, [(REAR - 1.6, z), (y, z), (y, T - 4.0)], 0.64, 0.64)


# ------------------------------------------------------------------------------------------------ TE 353830, three rows
def te_three_row(B, pads, holes, col):
    xs = [x for _, x, _ in pads]; X0, X1 = min(xs) - 3.5, max(xs) + 3.5
    FRONT, FLOOR, REAR, HI = -31.4, -16.5, -12.1, T + 19.7
    plugs = {}
    for n, x, y in pads:
        plugs.setdefault(n[0], set()).add(x)
    plugs = sorted((sorted(v) for v in plugs.values()), key=lambda v: v[0])
    outer = rnd(box(X0, T, X1, HI), 0.6); cav = []
    for c in plugs:
        a, b = c[0] - 2.1, c[-1] + 2.2; w = b - a; mid = a + 0.5 * w
        hole = unary_union([box(a, T + 1.5, b, T + 16.2), box(a + 0.5, T + 16, a + 2.0, T + 18.1), box(b - 2.0, T + 16, b - 0.5, T + 18.1),
                            box(mid - 0.17 * w, T + 16, mid + 0.17 * w, T + 18.1)])
        low, high = {3: ((0.45, 0.68), (0.25,)), 2: ((0.60,), (0.31,)), 1: ((0.59,), ())}[3 if w > 28 else 2 if w > 18 else 1]
        post = [box(a + k * w - 0.65, T + 1.4, a + k * w + 0.65, T + 6.0) for k in low]                         # keys from the floor and the roof
        post += [box(a + k * w - 0.65, T + 11.6, a + k * w + 0.65, T + 16.3) for k in high]
        cav.append(hole.difference(unary_union(post)))
    B.prism(col, outer.difference(unary_union(cav)), 'y', FRONT, FLOOR)
    B.prism(col, outer, 'y', FLOOR, REAR)
    for x in (X0, X1 - 4.6):                                                                                       # end blocks, a step proud
        B.box(col, x - 0.15, x + 4.75, FRONT + 0.0, REAR, HI - 0.02, HI + 0.2)
    for x0, x1 in ((X0, X0 + 1.6), (X1 - 1.6, X1)):                                                                # hooks over the board's edge
        B.prism(col, Polygon([(-24.8, T + .05), (-18.0, T + .05), (-18.0, T - 2.1), (-22.0, T - 2.1)]), 'x', x0, x1)
    plate = box(min(xs) - 2.0, REAR + 0.02, max(xs) + 2.0, 2.0)                                                   # pin locator on the board
    B.prism(col, plate.difference(unary_union([box(x - .4, y - .4, x + .4, y + .4) for _, x, y in pads])), 'z', T, T + 1.9)
    for x, y in holes:
        B.prism(col, Point(x, y).buffer(1.45, 20), 'z', T - 2.0, T + .05)
    for n, x, y in pads:
        z = T + (12.35 if y > -1 else 7.85 if y > -6 else 3.35)
        B.prism(TIN, Polygon([(x - .5, FLOOR), (x + .5, FLOOR), (x + .5, FLOOR - 7), (x + .25, FLOOR - 7.6), (x - .25, FLOOR - 7.6), (x - .5, FLOOR - 7)]), 'z', z - .32, z + .32)
        B.wire(TIN, x, [(REAR - 0.1, z), (y, z), (y, T - 4.0)], 0.6, 0.6)


# ------------------------------------------------------------------------------------------------ Molex Micro-Fit 3.0
def micro_fit(B, cols, rows, upright, face=None, tails=None, pegs=()):
    """u along the contacts, w across the rows from the keyed wall to the latch wall, d in from the mating face.
    tails (horizontal): the pads' y of the lower and the upper row"""
    U0, U1 = cols[0] - 3.575, cols[-1] + 3.575; W = 3.87 + 3.0 * (rows - 1); rc = [1.97 + 3.0 * k for k in range(rows)]
    D = 9.9
    via = (lambda u, w, d: (u, w - 1.97, T + D - d)) if upright else (lambda u, w, d: (u, face + d, T + 0.5 + w))
    e = 1.2
    line = Polygon([(U0, 0.63), (U0 + e, 0), (U1 - e, 0), (U1, 0.63), (U1, W - 0.35), (U1 - 0.35, W), (U0 + 0.35, W), (U0, W - 0.35)])
    cells = []
    for i, u in enumerate(cols):
        for k, w in enumerate(rc):
            h, c = 1.275, 0.62
            q = box(u - h, w - h, u + h, w + h)
            if (i + k) % 2 == 0 or rows == 1:         # every other cell has two corners cut: the key
                q = Polygon([(u - h, w - h + c), (u - h + c, w - h), (u + h - c, w - h), (u + h, w - h + c), (u + h, w + h), (u - h, w + h)])
            cells.append(q)
    holes = unary_union(cells)

    def taper(V):                                     # the housing's ends slope in over the first millimetre
        V = V.copy(); f = V[:, 2] < 1e-6
        V[f & (V[:, 0] < U0 + e - .01), 0] += 1.0 * (1 - (V[f & (V[:, 0] < U0 + e - .01), 0] - U0) / e)
        V[f & (V[:, 0] > U1 - e + .01), 0] -= 1.0 * (1 - (U1 - V[f & (V[:, 0] > U1 - e + .01), 0]) / e)
        return V
    B.prism(BLACK, line.difference(holes), 'z', 0, 1.0, via, taper)
    B.prism(BLACK, line.difference(holes), 'z', 1.0, 3.4, via)
    mid = W / 2 + 0.1; g = 0.8
    notch = unary_union([box(U0 - 1, mid - g, U0 + 0.95, mid + g), box(U1 - 0.95, mid - g, U1 + 1, mid + g)])      # groove down each end
    body = line.difference(notch)
    B.prism(BLACK, body.difference(holes), 'z', 3.4, 7.2, via)
    for a, b in ((U0, U0 + e), (U1 - e, U1)):                                                                     # corner posts
        B.box(BLACK, a, b, -0.5, 0.64, 5.0, D, via)
    c = (cols[0] + cols[-1]) / 2                                                                                  # the latch's ramp
    B.prism(BLACK, Polygon([(W - .05, 2.0), (W + 1.4, 4.7), (W + 1.4, 5.3), (W - .05, 5.3)]), 'x', c - 1.5, c + 1.5, via)
    if upright:
        B.prism(BLACK, body, 'z', 7.2, D, via)
    else:
        B.prism(BLACK, body, 'z', 7.2, 7.9, via)
        wall = [(a + b) / 2 for a, b in zip(cols, cols[1:])]                                                      # comb between the tails
        for u in wall:
            B.prism(BLACK, Polygon([(0, 7.8), (W, 7.8), (W, D - 0.6), (W - 0.6, D), (0, D)]), 'x', u - 0.62, u + 0.62, via)
        for a, b in ((U0, cols[0] - 0.85), (cols[-1] + 0.85, U1)):
            B.prism(BLACK, Polygon([(0, 7.8), (W, 7.8), (W, D - 0.6), (W - 0.6, D), (0, D)]), 'x', a, b, via)
        B.prism(BLACK, box(U0 + .3, 0, U1 - .3, 1.1), 'z', 7.8, D - 1.2, via)
    for u in cols:
        for k, w in enumerate(rc):
            s = 0.32
            tip = Polygon([(u - s, 7.3), (u + s, 7.3), (u + s, 3.3), (u + s / 2, 2.8), (u - s / 2, 2.8), (u - s, 3.3)])
            m = lambda x, y, z: via(x, z, y)          # drawn in (u, d), thick in w
            B.prism(TIN, tip, 'z', w - s, w + s, m)
            if upright:
                B.box(TIN, u - s, u + s, w - 1.97 - s, w - 1.97 + s, T - 3.2, T + 0.1)
            else:
                B.wire(TIN, u, [(face + 7.8, T + .5 + w), (tails[k], T + .5 + w), (tails[k], T - 3.2)], 0.64, 0.64)
    for x, y in pegs:
        B.prism(BLACK, Point(x, y).buffer(1.1, 16), 'z', T - 1.9, T + .6)
        B.prism(BLACK, Point(x, y).buffer(0.6, 16), 'z', T - 2.7, T - 1.9)


# ------------------------------------------------------------------------------------------------ JST PUD
def jst_pud(B, cols, upright, holes):
    """u along the contacts, w across the rows from the latch wall, h up from the housing's closed end (its mouth at 9.6).
    Upright: 8.3 x 9.6 mm, latch wall on the odd row's side. Lying: 8.5 mm high, latch wall on top, mouth 12.1 mm from the odd row"""
    U0, U1 = cols[0] - 2.0, cols[-1] + 2.0; W = 8.3 if upright else 8.5; H = 9.6; rows = (3.9, 5.9) if upright else (3.4, 5.4)
    via = (lambda u, w, h: (u, w - 3.9, T + h)) if upright else (lambda u, w, h: (u, 2.5 + h, T + W - w))
    ring = box(U0, 0, U1, W); cave = box(U0 + .8, .9, U1 - .8, W - .8)
    B.prism(NATURAL, ring, 'z', 0, 2.2, via)
    c = (cols[0] + cols[-1]) / 2; n = 6.05 if len(cols) >= 10 else 2.6                                     # the latch wall is cut away in the middle
    B.prism(NATURAL, ring.difference(cave), 'z', 2.2, 7.0, via)
    B.prism(NATURAL, ring.difference(cave).difference(box(c - n, -1, c + n, 1)), 'z', 7.0, H, via)
    for u in cols:
        for r, w in enumerate(rows):
            B.box(TIN, u - .25, u + .25, w - .25, w + .25, 2.0, 7.6, via)
            if upright:
                B.box(TIN, u - .25, u + .25, w - 4.15, w - 3.65, T - 3.1, T + .1)
            else:
                y = 2.0 * r                                                                                # odd row: the upper contacts, bent down behind the lower
                B.wire(TIN, u, [(3.0, T + W - w), (y, T + W - w), (y, T - 3.1)], .5, .5)
    if not upright:
        for a, b in ((U0, U0 + .9), (U1 - .9, U1)):                                                        # side walls beside the bent pins
            B.box(NATURAL, a, b, -.6, 2.6, T, T + W)
    for x, y in holes:
        B.prism(NATURAL, Point(x, y).buffer(.6, 16), 'z', T - .8, T + .1)


# ------------------------------------------------------------------------------------------------ Molex 47219-2001
def micro_sd(B, pads):
    """hinged push-down microSD holder: a steel lid that slides 1 mm to lock, over a black base; open end at +y (the hinge)"""
    px = sorted(x for n, x, _ in pads if n.isdigit() and n != '9'); z = T
    strip = Polygon([(-6.8, 3.6), (6.8, 3.6), (6.8, 7.25), (5.95, 7.25), (4.9, 6.65), (-4.6, 6.65), (-4.2, 6.95), (-6.8, 6.95)])
    wells = unary_union([box(x - 0.62, 3.95, x + 0.32, 4.72) for x in px] + [box(-5.85, 3.9, -5.2, 5.25)])
    B.prism(BLACK, box(-6.75, -6.1, 6.75, 3.7).difference(box(-4.1, -6.2, 5.4, -2.7)).difference(box(-3.7, 0.6, 5.0, 3.5)), 'z', z + .05, z + 0.95)
    B.prism(BLACK, strip, 'z', z + .05, z + 0.7)
    B.prism(BLACK, strip.difference(wells), 'z', z + 0.7, z + 1.3)
    for a, b in ((-6.8, -5.95), (5.95, 6.8)):                                                     # hinge cheeks
        B.prism(BLACK, rnd(box(a, 4.2, b, 7.2), 0.2), 'z', z + 1.3, z + 1.62)
        B.prism(STEEL, LineString([(a + .15, 4.0), (a + .15, 6.6)] if a < 0 else [(b - .15, 4.0), (b - .15, 6.6)]).buffer(.11), 'z', z + 1.3, z + 1.72)
    for x in px:                                                                                  # contacts: springs, gold tips, tails
        B.prism(TIN, Polygon([(-3.3, z + .75), (-1.8, z + 1.25), (-1.8, z + 1.4), (-3.3, z + .9)]), 'x', x - .2, x + .2)
        B.prism(GOLD, Polygon([(3.5, z + .95), (4.45, z + 1.12), (4.5, z + 1.28), (3.5, z + 1.15)]), 'x', x - .1, x + .24)
        B.box(TIN, x - .2, x + .2, -2.75, -1.6, z, z + .16)
    lip = [(x, -5.72 - 0.5 * (x / 5.9) ** 2) for x in np.linspace(-5.75, 5.75, 23)]
    lid = Polygon([(-6.95, 3.85), (-6.95, -7.15), (-6.4, -7.15), (-6.1, -6.7)] + lip + [(6.1, -6.7), (6.4, -7.2), (6.95, -7.2), (6.95, 3.85)])
    lid = rnd(lid, 0.12).difference(unary_union([rnd(box(-4.15, -3.35, 5.5, -1.9), .28), rnd(box(-5.98, -3.35, -4.98, -0.7), .25)]))
    H = z + 1.9
    B.prism(STEEL, lid, 'z', H - .2, H)
    for x0, x1, y0, y1 in ((-4.0, 4.3, -4.65, -3.75), (-2.8, 4.5, 2.8, 3.6)):                     # stiffening beads
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

        def slope(V, fx=1 - .5 / (x1 - x0), fy=1 - .5 / (y1 - y0), cx=cx, cy=cy):
            V = V.copy(); t = V[:, 2] > H + .05
            V[t, 0] = cx + (V[t, 0] - cx) * fx; V[t, 1] = cy + (V[t, 1] - cy) * fy
            return V
        B.prism(STEEL, rnd(box(x0, y0, x1, y1), .3), 'z', H - .02, H + .13, edit=slope)
    arrow = Polygon([(-.28, -.85), (.28, -.85), (.28, .15), (.52, .15), (0, .9), (-.52, .15), (-.28, .15)])
    for cx, cy, s in ((-5.65, 1.05, 1), (6.1, 1.45, -1)):                                         # the LOCK / OPEN arrows, embossed outlines
        a = affinity.translate(affinity.scale(arrow, 1, s, origin=(0, 0)), cx, cy)
        B.prism(STEEL, a.buffer(.05).difference(a.buffer(-.07)), 'z', H - .02, H + .05)
    for s in (-1, 1):                                                                             # side walls and solder tabs
        x0, x1 = sorted((s * 6.8, s * 7.0))
        B.prism(STEEL, Polygon([(-7.0, H - .15), (3.8, H - .15), (3.8, z + .55), (2.6, z + .3), (-6.4, z + .3), (-7.0, z + .9)]), 'x', x0, x1)
        for n, x, y in pads:
            if n == '9' and x * s > 0:
                a, b = sorted((s * 6.75, s * 7.45))
                B.box(STEEL, a, b, y - .75, y - .25, z, z + .16); B.box(STEEL, a, b, y + .25, y + .75, z, z + .16)
                B.box(STEEL, x0, x1, y - .75, y + .75, z, z + .7)


# ------------------------------------------------------------------------------------------------ which model for a footprint
def model(name, pads, holes, fab, to):
    """name: the footprint's; pads: (number, x, y); holes: (x, y) without copper; fab: the F.Fab lines; to: frame -> world.
    Returns {colour: [meshes]}, or None for a footprint this file has no model of"""
    B = Build(to); num = [(n, x, y) for n, x, y in pads if n]
    m = re.search(r'TE_(\d+-\d+)_\d+P', name)
    if m:
        (te_three_row if m.group(1).startswith(('353830', '1123038')) else te_two_row)(B, num, holes, HEADER_COLOUR.get(m.group(1)[-1], IVORY))
        return B.out
    if 'Molex_Micro-Fit_3.0_43' in name and fab:
        cols = sorted({round(x, 2) for _, x, _ in num}); ys = sorted({round(y, 2) for _, _, y in num})
        if name.endswith('Vertical'):
            micro_fit(B, cols, len(ys), True)
        elif name.endswith('Horizontal'):
            micro_fit(B, cols, len(ys), False, face=min(min(a[1], a[3]) for a in fab), tails=ys, pegs=holes)
        else:
            return None
        return B.out
    if 'JST_PUD_' in name and num:
        jst_pud(B, sorted({round(x, 2) for _, x, _ in num}), name.endswith('Vertical'), holes)
        return B.out
    if name.endswith('microSD_HC_Molex_47219-2001'):
        micro_sd(B, num)
        return B.out
    return None
