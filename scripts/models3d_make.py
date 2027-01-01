#!/usr/bin/env python3
"""3D models (STEP) of the parts KiCad's own library has none for, for KiCad's 3D viewer: boards/3dmodels/*.step

  python scripts/models3d_make.py [name ...]      needs CadQuery (pip install cadquery)

Drawn for this project; no maker's CAD file is used. Sizes:
  TE 178780-1, 174917-6  TE customer drawings C-178780 and C-174917, as in viewer/connectors.py; pins and pegs from the footprint
  TE 353830-5            measured on TE's catalogue views, as in viewer/connectors.py; pins and pegs from the footprint
  JST PUD, lying         JST's drawing ePUD.pdf, as in viewer/connectors.py; latch details by eye
  MPX5700AP, case 867B   NXP's case drawing 867B-04; its notches, feet, barb, lead colour and marking measured on part photos
                         (viewer/pcb3d.py uses this same model)
  Molex 47219-2001       a part photo on a 1 mm grid and KiCad's footprint, as in viewer/connectors.py; 1.9 mm high
  XKB TS-1187A           5.1 x 5.1 x 1.5 mm (distributor's listing); plunger and terminals from KiCad's footprint
  fuses 1812, 2920       4.5 x 3.2 x 1.3 and 7.4 x 5.4 x 1.6 mm (listings of BSMD1812-110-33V, 2920L500/30GR); terminals by eye

Frame of a KiCad model: mm, x right, y UP the board (a footprint's y turned round), z up from the board's top face.
"""
import math, os, re, sys
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'boards', '3dmodels')
BLACK, DARK, TIN, STEEL, GOLD = (30, 30, 32), (16, 16, 17), (190, 188, 180), (200, 200, 196), (205, 160, 70)
NATURAL, IVORY, GREY, WHITE, GREEN = (206, 203, 194), (208, 200, 178), (134, 137, 139), (225, 225, 225), (28, 62, 44)
PLANES = {'x': 'YZ', 'y': 'XZ', 'z': 'XY'}


class Part:
    def __init__(self):
        self.items = []

    def add(self, name, col, *shapes):
        for s in shapes:
            for v in s.vals():
                self.items += [(name, col, o) for o in (v.Solids() if hasattr(v, 'Solids') and v.Solids() else [v])]

    def save(self, name):
        a = cq.Assembly(name=name)
        groups = {}
        for n, c, s in self.items:
            groups.setdefault((n, c), []).append(s)
        for (n, c), ss in groups.items():
            assert all(s.isValid() for s in ss), (name, n)
            a.add(cq.Compound.makeCompound(ss) if len(ss) > 1 else ss[0], name=n, color=cq.Color(*[linear(v) for v in c]))
        os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, name + '.step'); cq.exporters.assembly.exportAssembly(a, p, write_pcurves=False)
        s = open(p).read()                              # the same file every time it is made
        s = re.sub(r"(FILE_NAME\('[^']*',')[^']*'", r"\g<1>2026-12-28T00:00:00'", s); open(p, 'w').write(s)
        b = a.toCompound().BoundingBox()
        print(f'{name}: {len(self.items)} solids, x {b.xmin:.2f}..{b.xmax:.2f}, y {b.ymin:.2f}..{b.ymax:.2f}, z {b.zmin:.2f}..{b.zmax:.2f}, {len(s) // 1024} kB')


def linear(v):                                          # STEP holds linear colours; the tables above are what the screen shows
    v /= 255
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def box(x0, x1, y0, y1, z0, z1, r=0, along=None):
    (x0, x1), (y0, y1), (z0, z1) = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
    b = cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
    return b.edges('|' + along.upper()).fillet(r) if r else b


def poly(axis, pts, a, b):
    """a polygon pushed from a to b along an axis; its points are (x, y), (x, z) or (y, z)"""
    a, b = sorted((a, b)); w = cq.Workplane(PLANES[axis]).polyline(pts).close()
    return w.extrude(b - a).translate((0, 0, a)) if axis == 'z' else \
        w.extrude(b - a).translate((a, 0, 0)) if axis == 'x' else w.extrude(-(b - a)).translate((0, a, 0))


def cyl(x, y, z0, z1, r):
    return cq.Workplane('XY').circle(r).extrude(z1 - z0).translate((x, y, z0))


def cut(s, holes):
    tools = [v for h in holes for w in h.vals() for v in w.Solids()]
    out = cq.Workplane(obj=s.val().cut(*tools))         # one by one: they overlap, and a compound of them would cancel out
    for t in tools:                                     # nothing may be left where a hole was asked for
        assert out.val().intersect(t).Volume() < 1e-3, 'a hole stayed closed'
    return out


def bent(x, y0, y, z, zt, w, t, r=0.9):
    """a square pin lying at height z from y0 to y, then bent down to zt; w wide, t thick"""
    s = 1 if y > y0 else -1; h = t / 2
    p = (cq.Workplane('YZ').moveTo(y0, z + h).lineTo(y - s * r, z + h)
         .radiusArc((y + s * h, z - r), s * (r + h)).lineTo(y + s * h, zt + .3).lineTo(y + s * h * .4, zt).lineTo(y - s * h * .4, zt)
         .lineTo(y - s * h, zt + .3).lineTo(y - s * h, z - r).radiusArc((y - s * r, z - h), -s * (r - h)).lineTo(y0, z - h).close())
    return p.extrude(w).translate((x - w / 2, 0, 0))


# ------------------------------------------------------------------------------------------------ the harness header
def header_pads(name, count):
    fp = open(os.path.join(HERE, '..', 'mb', 'ecu_mb.pretty', name + '.kicad_mod')).read()
    pads = [(n.strip('"'), float(x), -float(y)) for n, x, y in re.findall(r'\(pad ("[^"]*"|\S+) \S+ \S+ \(at (\S+) ([^\s)]+)', fp)]
    pins = [p for p in pads if p[0]]; pegs = [p[1:] for p in pads if not p[0]]; assert (len(pins), len(pegs)) == count
    return pins, pegs


def te_two_row(name, count, colour):
    P = Part(); pins, pegs = header_pads(name, count)
    xs = [x for _, x, _ in pins]; X0, X1 = min(xs) - 3.85, max(xs) + 3.85
    FRONT, FLOOR, REAR, LO, HI = 25.5, 11.0, 7.0, 3.9, 21.9
    plugs = {}
    for n, x, _ in pins:
        plugs.setdefault(n[0], set()).add(round(x, 2))
    plugs = sorted((sorted(v) for v in plugs.values()), key=lambda v: v[0])
    body = box(X0, X1, REAR, FRONT, LO, HI, .5, 'y'); holes, ribs, spans = [], [], []
    for c in plugs:
        wide = {c[i] for i in range(len(c)) for g in [b - a for a, b in zip(c, c[1:])][max(0, i - 1):i + 1] if g > 3.2}
        wide |= {c[0], c[-1]} if wide else set()
        m = 2.35 if wide else 2.1; a, b = c[0] - m, c[-1] + m; mid = (a + b) / 2; spans.append((a, b, c, wide))
        holes.append(box(a, b, FLOOR, FRONT + 1, LO + 1.5, HI - 4.8, .35, 'y'))
        holes.append(box(mid - 2.6, mid + 2.6, FLOOR, FRONT + 1, HI - 5, HI - 1.5))                 # the plug's latch
        holes.append(box(mid - 1.7, mid + 1.7, FRONT - 6.5, FRONT - 3.5, HI - 2, HI + 1))           # and the window it snaps into
        x = a + .3
        while x + 2.7 < b:                                                                          # its keys
            if x + 2.7 < mid - 3.4 or x > mid + 3.4:
                holes.append(box(x, x + 2.7, FLOOR, FRONT + 1, HI - 5.2, HI - 1.5, .5, 'y'))
            x += 4.3
        x = a + 2.6
        while x < b - 1.5:
            ribs.append(box(x - .4, x + .4, FLOOR - .1, FRONT - 1.2, LO + 1.3, LO + 2.1)); x += 4.6
        n = max(1, round((b - a) / 14)); w = (b - a - 1.2) / n                                      # the back, cored out
        for k in range(n):
            u0, u1 = a + 1.1 + k * w, a + .1 + (k + 1) * w
            holes += [box(u0, u1, REAR - 1, REAR + 1.5, LO + p, LO + q, .6, 'y') for p, q in ((14.6, 16.4), (11.1, 13.0), (5.5, 7.2))]
    for p, q in zip(spans, spans[1:]):
        s = (p[1] + q[0]) / 2; holes.append(poly('y', [(s - .45, HI + .1), (s, HI - .55), (s + .45, HI + .1)], REAR - 1, FRONT + 1))
    body = cut(body, holes)
    for x, y in pegs:                                                                               # feet, with a locating peg in the board
        a, b = (x - 3.4, x + 6.0) if x < X0 + 8 else (x - 6.0, x + 3.4) if x > X1 - 8 else (x - 5.7, x + 5.7)
        if a < X0 - 1 or b > X1 + 1:                                                                # 174917: an ear past the end of the housing
            a, b = (x - 3.2, x + 6.2) if x < X0 + 8 else (x - 6.2, x + 3.2)
        ribs.append(box(a, b, REAR, REAR + 8.3, 0, LO + .1, .4, 'z'))
        ribs.append(cyl(x, y, -2.2, .1, 1.7).faces('<Z').chamfer(.4))
    P.add('housing', colour, body, *ribs)
    for a, b, c, wide in spans:
        for n, x, y in pins:
            if round(x, 2) in c:
                h = .9 if round(x, 2) in wide else .32; z = 12.9 if abs(y) < 1 else 7.7; tip = FLOOR + (8.0 if h > .5 else 7.1)
                P.add('pins', TIN, poly('z', [(x - h, FLOOR - .2), (x + h, FLOOR - .2), (x + h, tip - .7), (x + h / 2, tip), (x - h / 2, tip), (x - h, tip - .7)], z - .32, z + .32),
                      bent(x, REAR + 1.6, y, z, -4.0, .64, .64))
    return P


def te_353830():
    """three rows; its housing stands on the board"""
    P = Part(); pins, pegs = header_pads('TE_353830-5_72P', (72, 2))
    xs = [x for _, x, _ in pins]; X0, X1 = min(xs) - 3.5, max(xs) + 3.5; FRONT, FLOOR, REAR, HI = 31.4, 16.5, 12.1, 19.7
    plugs = {}
    for n, x, _ in pins:
        plugs.setdefault(n[0], set()).add(x)
    holes, posts = [], []
    for c in sorted((sorted(v) for v in plugs.values()), key=lambda v: v[0]):
        a, b = c[0] - 2.1, c[-1] + 2.2; w = b - a; mid = a + .5 * w
        holes.append(box(a, b, FLOOR, FRONT + 1, 1.5, 16.2))
        holes += [box(u, v, FLOOR, FRONT + 1, 16, 18.1) for u, v in ((a + .5, a + 2.0), (b - 2.0, b - .5), (mid - .17 * w, mid + .17 * w))]
        low, high = ((.45, .68), (.25,)) if w > 28 else ((.60,), (.31,)) if w > 18 else ((.59,), ())                 # keys from the floor and the roof
        posts += [box(a + k * w - .65, a + k * w + .65, FLOOR - .1, FRONT, 1.4, 6.0) for k in low]
        posts += [box(a + k * w - .65, a + k * w + .65, FLOOR - .1, FRONT, 11.6, 16.3) for k in high]
    body = cut(box(X0, X1, REAR, FRONT, 0, HI, .6, 'y'), holes)
    ends = [box(x - .15, x + 4.75, REAR, FRONT, HI - .7, HI + .2) for x in (X0, X1 - 4.6)]
    hooks = [poly('x', [(24.8, .05), (18.0, .05), (18.0, -2.1), (22.0, -2.1)], a, b) for a, b in ((X0, X0 + 1.6), (X1 - 1.6, X1))]
    plate = box(min(xs) - 2.0, max(xs) + 2.0, -2.0, REAR + .1, 0, 1.9)
    P.add('housing', IVORY, body, *posts, *ends, *hooks, plate, *[cyl(x, y, -2.0, .05, 1.45) for x, y in pegs])
    for _, x, y in pins:
        z = 12.35 if y < 1 else 7.85 if y < 6 else 3.35
        P.add('pins', TIN, poly('z', [(x - .5, FLOOR - .2), (x + .5, FLOOR - .2), (x + .5, FLOOR + 7), (x + .25, FLOOR + 7.6), (x - .25, FLOOR + 7.6), (x - .5, FLOOR + 7)], z - .32, z + .32),
              bent(x, REAR + .1, y, z, -4.0, .6, .6))
    return P


# ------------------------------------------------------------------------------------------------ JST PUD
def jst_pud(n):
    P = Part(); cols = [2.0 * i for i in range(n)]; U0, U1 = -2.0, cols[-1] + 2.0; W = 8.5; Y0, Y1 = -2.5, -12.1
    c = cols[-1] / 2; g = 6.05 if n >= 10 else 2.6
    body = box(U0, U1, Y1, Y0, 0, W, .3, 'y').cut(box(U0 + .8, U1 - .8, Y1 - 1, Y0 - 2.2, .8, W - .9, .25, 'y'))
    body = body.cut(box(c - g, c + g, Y1 - 1, Y1 + 2.6, W - 1.2, W + 1))                             # the latch wall is open in the middle
    walls = [box(a, b, Y0 - .1, .6, 0, W, .25, 'z') for a, b in ((U0, U0 + .9), (U1 - .9, U1))]
    keys = [box(x - .35, x + .35, Y0 - 2.3, Y1 + 1.0, .7, 1.3) for x in (U0 + 2.0, U1 - 2.0)]
    pegs = [cyl(x, -9.7, -1.3, .1, .75).faces('<Z').chamfer(.2) for x in (-.9, cols[-1] + .9)]
    P.add('housing', NATURAL, body, *walls, *keys, *pegs)
    for x in cols:
        for r, z in enumerate((W - 3.4, W - 5.4)):                                                  # the odd row is the upper one
            y = -2.0 * r
            P.add('contacts', TIN, box(x - .25, x + .25, Y0 - 7.6, Y0 - 2.1, z - .25, z + .25).faces('<Y').chamfer(.12),
                  bent(x, Y0 - .1, y, z, -3.1, .5, .5, .6) if r == 0 else bent(x, Y0 + .0, y, z, -3.1, .5, .5, .25 + .01))
    return P


# ------------------------------------------------------------------------------------------------ MPX5700AP
MOULD, GLOSS, LASER, LEAD = (26, 26, 29), (21, 21, 24), (122, 122, 118), (181, 129, 54)      # viewer/index.html gives each its finish
STROKE = {                                              # the laser's one-line letters, 0..1 wide, 0..1 high (several strokes each)
    'M': ['0,0 0,1 .5,.3 1,1 1,0'], 'X': ['0,0 1,1', '0,1 1,0'], '5': ['.9,1 .15,1 .08,.57 .3,.64 .6,.64 .88,.5 .97,.3 .85,.1 .6,0 .32,0 .05,.14'],
    '7': ['0,1 1,1 .4,0'], 'A': ['0,0 .5,1 1,0', '.18,.34 .82,.34'], 'P': ['0,0 0,1 .62,1 .9,.9 1,.73 .9,.55 .62,.46 0,.46'], '1': ['.2,.8 .55,1 .55,0'],
    '0': ['.5,0 .2,.08 .04,.3 0,.5 .04,.7 .2,.92 .5,1 .8,.92 .96,.7 1,.5 .96,.3 .8,.08 .5,0'], 'K': ['0,0 0,1', '.95,1 0,.38', '.3,.58 1,0'],
    'G': ['.95,.82 .72,.97 .45,1 .18,.88 .03,.65 0,.45 .06,.22 .25,.04 .55,0 .82,.06 1,.2 1,.45 .6,.45'],
    '3': ['.05,.9 .35,1 .65,1 .9,.86 .88,.66 .65,.55 .4,.54', '.65,.55 .92,.42 .97,.22 .8,.05 .5,0 .25,.02 0,.14'],
    '6': ['.85,1 .45,.8 .15,.5 .02,.28 .12,.08 .4,0 .68,.02 .93,.15 .97,.35 .82,.53 .55,.6 .3,.55 .08,.4'],
    # the maker's three letters, in outline
    'n': ['0,0 0,1 .38,1 1,.4 1,1 1.3,1 1.3,0 .92,0 .3,.6 .3,0 0,0'], 'x': ['0,0 .42,.5 0,1 .38,1 .68,.68 .98,1 1.36,1 .94,.5 1.36,0 .98,0 .68,.32 .38,0 0,0'],
    'p': ['0,0 0,1 .95,1 1.25,.85 1.3,.62 1.25,.4 .95,.25 .3,.25 .3,0 0,0', '.3,.48 .3,.77 .85,.77 .98,.62 .85,.48 .3,.48']}


def mpx5700():
    """NXP case 867B-04 (drawing 98ASB42796B, data sheet MPX5700 Rev 10, page 7), lying flat, marking up. What the drawing leaves out is
    measured on photos of the part: LCSC's two of C90152, which stand on a 1 mm grid (scripts/map_photo_check.py lays this model over
    them), and our own on the prototype. u to the right and v toward the barb from the middle between the holes, w up from the seat."""
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    P = Part(); YC, HX, H = -3.81, 23.11 / 2, 8.0
    R, r, hole = 8.89, 3.18, 1.985                                                                  # 17.40-18.16 across, 29.08-29.85 long, holes 3.89-4.04
    at = lambda s: s.translate((0, YC, 0))
    k = math.acos((R - r) / HX); T = lambda s, t, rr, x: (x + s * rr * math.cos(k), t * rr * math.sin(k))

    def wing(s, t, z0, z1):                                                                         # the straight side between the round middle and an ear
        a, b = T(s, t, R, 0), T(s, t, r, s * HX)
        return cq.Workplane('XY').polyline([(0, 0), a, b, (s * HX, 0)]).close().extrude(z1 - z0).translate((0, 0, z0))
    # the marked face: two straight sides, and between them, on the other two, a round notch of radius f beside each ear
    f = .45; cx = ((R + f) ** 2 - (r + f) ** 2 + HX ** 2) / (2 * HX); cy = math.sqrt((R + f) ** 2 - cx ** 2)
    on = lambda x, rad, a: (x + rad * math.cos(a), rad * math.sin(a))
    tn, td = math.atan2(cy, cx - HX), math.atan2(cy, cx); half = []                                 # where the notch meets the ear, and the middle
    half = [('line', on(HX, r, -k)), ('arc', on(HX, r, (tn - k) / 2), on(HX, r, tn)),
            ('arc', (cx * (1 - f / math.hypot(cx - HX / 2, cy)) + HX / 2 * f / math.hypot(cx - HX / 2, cy), cy - cy * f / math.hypot(cx - HX / 2, cy)), on(0, R, td)),
            ('arc', on(0, R, (td + math.pi - k) / 2), on(0, R, math.pi - k))]
    w = cq.Workplane('XY').moveTo(*on(0, R, -k))
    for s in (1, -1):
        for c, *pts in half:
            pts = [(s * u, s * v) for u, v in pts]; w = w.lineTo(*pts[0]) if c == 'line' else w.threePointArc(*pts)
    body = w.close().extrude(H - 5.9).translate((0, 0, 5.9)).faces('>Z').edges().fillet(.12)
    body = body.union(cyl(0, 0, 3.6, 5.95, R - .01)).union(wing(1, 1, 3.6, 5.1)).union(wing(-1, -1, 3.6, 5.1))
    for s in (-1, 1):
        feet = box(s * HX - 4, s * HX + 4, 0, s * 4, -1, 6)                                          # half a tube under each ear
        body = body.union(cyl(s * HX, 0, 0, 5.95, r - .01).intersect(feet))
    block = box(1.66, 6.35, 4.6, 8.93, 3.6, H)                                                      # the block the barb stands on
    body = body.union(block.faces('>Z').edges().fillet(.12).union(box(1.66, 5.5, 4.6, 8, 5, H)))
    body = cut(body, [cyl(s * HX, 0, -1, H + 1, hole) for s in (-1, 1)])
    # the sensing cell below: round, sloped, with a raised rim as its seat and a square vent
    cell = cq.Workplane('XZ').polyline([(0, 3.7), (8.36, 3.7), (8.36, 2.6), (6.29, .38), (5.92, .38), (5.92, 0), (5.35, 0), (5.35, .15), (0, .15)]).close().revolve(360, (0, 0, 0), (0, 1, 0))
    cell = cut(cell, [box(-.5, .5, -.5, .5, -1, 1.2)])
    P.add('body', MOULD, at(body.union(cell)))
    # barb: a smooth cone, 4.62-4.93 across its shoulder (drawing), 3.35 at the tip (photo), 10.67-11.18 long, its axis 5.84-6.35 up
    prof = [(0, .03), (2.3, .03), (2.3, .1), (1.95, .85), (1.95, 3.55), (2.28, 3.55), (2.36, 3.7), (1.8, 10.75), (1.65, 10.92), (.8, 10.92), (.8, 2), (0, 2)]
    P.add('barb', GLOSS, at(cq.Workplane('XY').polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((HX - 7.495, R, 6.25))))
    for i in range(6):                                                                              # leads: 1.43 wide, then .76; pin 1 has a nick at the step
        x = -6.35 + 2.54 * i; y0 = -math.sqrt(max(R * R - x * x, 0)) + 1.2
        flat = cq.Workplane('XY').polyline([(x - .715, y0), (x + .715, y0), (x + .715, -11.75), (x + .38, -12.0), (x + .38, -12.25), (x - .38, -12.25), (x - .38, -12.0), (x - .715, -11.75)]).close().extrude(.38).translate((0, 0, 2.85))
        if i == 0:
            flat = cut(flat, [cyl(x - .78, -11.3, 2, 4, .3)])
        P.add('leads', LEAD, at(flat), bent(x, YC - 12.2, -16.51, 3.04, -2.5, .76, .38, .45))
    # laser marking, read from the lead side toward the barb: the maker, the part, the lot (the lot of LCSC's photographed part)
    def line(text, u0, v0, high, wide, pitch, pen=.065):
        out = []
        for i, c in enumerate(text):
            for st in STROKE[c]:
                out.append(LineString([(u0 - float(b) * high, v0 + i * pitch + float(a) * wide) for a, b in (q.split(',') for q in st.split())]).buffer(pen, quad_segs=3))
        return out
    ink = unary_union(line('nxp', -2.9, -3.2, 1.9, 1.75, 2.35, .045) + line('MPX5700AP', 1.45, -5.7, 1.95, 1.0, 1.4) + line('KGM1736A', 5.05, -5.1, 1.95, 1.0, 1.35))
    for g in getattr(ink, 'geoms', [ink]):
        s = cq.Workplane('XY').polyline(list(g.exterior.coords)[:-1]).close().extrude(.035)
        for q in g.interiors:
            s = s.cut(cq.Workplane('XY').polyline(list(q.coords)[:-1]).close().extrude(.035))
        P.add('marking', LASER, at(s.translate((0, 0, H - .01))))
    return P


# ------------------------------------------------------------------------------------------------ Molex 47219-2001
def micro_sd():
    """a steel lid that slides 1 mm to lock, over a black base; the hinge is on the footprint's +y side"""
    P = Part(); px = [-3.205 + 1.1 * i for i in range(8)]; H = 1.9
    flip = lambda pts: [(x, -y) for x, y in pts]
    base = box(-6.75, 6.75, -3.7, 6.1, .05, .95).cut(box(-4.1, 5.4, 2.7, 7, 0, 2)).cut(box(-3.7, 5.0, -3.5, -.6, 0, 2))
    strip = poly('z', flip([(-6.8, 3.6), (6.8, 3.6), (6.8, 7.25), (5.95, 7.25), (4.9, 6.65), (-4.6, 6.65), (-4.2, 6.95), (-6.8, 6.95)]), .05, 1.3)
    strip = cut(strip, [box(x - .62, x + .32, -4.72, -3.95, .7, 2) for x in px] + [box(-5.85, -5.2, -5.25, -3.9, .7, 2)])
    P.add('base', BLACK, base.union(strip), *[box(a, b, -7.2, -4.2, 1.29, 1.62, .2, 'z') for a, b in ((-6.8, -5.95), (5.95, 6.8))])
    for x in px:
        P.add('contacts', TIN, poly('x', [(3.3, .75), (1.8, 1.25), (1.8, 1.4), (3.3, .9)], x - .2, x + .2), box(x - .2, x + .2, 1.6, 2.75, 0, .16))
        P.add('tips', GOLD, poly('x', [(-3.5, .95), (-4.45, 1.12), (-4.5, 1.28), (-3.5, 1.15)], x - .1, x + .24))
    lid = (cq.Workplane('XY').moveTo(-6.95, -3.85).lineTo(-6.95, 7.15).lineTo(-6.4, 7.15).lineTo(-5.75, 6.2).threePointArc((0, 5.72), (5.75, 6.2))
           .lineTo(6.4, 7.2).lineTo(6.95, 7.2).lineTo(6.95, -3.85).close().extrude(.2).translate((0, 0, H - .2)))
    lid = lid.cut(box(-4.15, 5.5, 1.9, 3.35, 0, 3, .28, 'z')).cut(box(-5.98, -4.98, .7, 3.35, 0, 3, .25, 'z'))
    beads = [box(a, b, c, d, H - .02, H + .12, .3, 'z').faces('>Z').chamfer(.08) for a, b, c, d in ((-4.0, 4.3, 3.75, 4.65), (-2.8, 4.5, -3.6, -2.8))]
    arrow = [(-.28, .85), (.28, .85), (.28, -.15), (.52, -.15), (0, -.9), (-.52, -.15), (-.28, -.15)]
    marks = [poly('z', [(x + cx, s * y + cy) for x, y in arrow], H - .02, H + .05) for cx, cy, s in ((-5.65, -1.05, 1), (6.1, -1.45, -1))]
    P.add('lid', STEEL, lid, *beads, *marks)
    for s in (-1, 1):
        P.add('lid', STEEL, poly('x', [(7.0, H - .15), (-3.8, H - .15), (-3.8, .55), (-2.6, .3), (6.4, .3), (7.0, .9)], s * 6.8, s * 7.0))
        for y in (4.7, -3.6):
            P.add('tabs', TIN, *[box(*sorted((s * 6.75, s * 7.45)), y + d - .25, y + d + .25, 0, .16) for d in (-.5, .5)], box(*sorted((s * 6.8, s * 7.0)), y - .75, y + .75, .16, .7))
    return P


# ------------------------------------------------------------------------------------------------ XKB TS-1187A
def ts1187():
    P = Part(); a, c = 2.55, .55
    o = [(-a, -a + c), (-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c)]
    P.add('base', BLACK, poly('z', o, .03, .85))
    k = .97; cover = poly('z', [(x * k, y * k) for x, y in o], .85, 1.05).faces('>Z').edges().fillet(.12)
    P.add('cover', STEEL, cover.cut(cyl(0, 0, 0, 3, 1.3)), *[cyl(x, y, 1.04, 1.12, .3) for x in (-1.75, 1.75) for y in (-1.75, 1.75)])
    P.add('plunger', GOLD, cyl(0, 0, .84, 1.5, 1.0).faces('>Z').edges().fillet(.15))
    for sx in (-1, 1):
        for y in (-1.875, 1.875):
            P.add('terminals', TIN, box(*sorted((sx * 2.3, sx * 3.35)), y - .35, y + .35, 0, .15), box(*sorted((sx * 2.55, sx * 2.7)), y - .35, y + .35, .1, .55))
    return P


# ------------------------------------------------------------------------------------------------ polymer fuses
def fuse(L, W, H, band):
    """a laminate with copper ends, a half-round plated notch in each, and solder mask over the middle"""
    P = Part(); t = .08; notch = [cyl(s * (L / 2 + .1), 0, -1, H + 1, W * .13) for s in (-1, 1)]
    P.add('laminate', DARK, cut(box(-L / 2 + t, L / 2 - t, -W / 2, W / 2, t, H - t), [cyl(s * (L / 2 + .1), 0, -1, H + 1, W * .13 + t) for s in (-1, 1)]))
    P.add('mask', GREEN, *[box(-L / 2 + band, L / 2 - band, -W / 2, W / 2, a, b) for a, b in ((H - t, H - .02), (.02, t))])
    for s in (-1, 1):
        x0, x1 = sorted((s * L / 2, s * (L / 2 - band)))
        end = box(x0, x1, -W / 2, W / 2, 0, H).cut(box(*sorted((s * (L / 2 - t), s * (L / 2 - band - 1))), -W, W, t, H - t))
        ring = cyl(s * (L / 2 + .1), 0, 0, H, W * .13 + t).intersect(box(x0, x1, -W, W, 0, H))
        P.add('terminals', TIN, cut(end.union(ring), notch))
    return P


ALL = {'TE_178780-1_76P': lambda: te_two_row('TE_178780-1_76P', (76, 4), IVORY),
       'TE_174917-6_48P': lambda: te_two_row('TE_174917-6_48P', (48, 3), GREY), 'TE_353830-5_72P': te_353830,
       'JST_PUD_S08B-PUDSS-1': lambda: jst_pud(4), 'JST_PUD_S20B-PUDSS-1': lambda: jst_pud(10), 'JST_PUD_S16B-PUDSS-1': lambda: jst_pud(8),
       'MPX5700AP_867B_Flat': mpx5700, 'Molex_47219-2001': micro_sd, 'XKB_TS-1187A': ts1187,
       'Fuse_1812': lambda: fuse(4.55, 3.2, 1.3, .75), 'Fuse_2920': lambda: fuse(7.4, 5.4, 1.6, 1.0)}
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL:
        ALL[n]().save(n)
