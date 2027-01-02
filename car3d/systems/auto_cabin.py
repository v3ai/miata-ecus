"""System `auto_cabin` (at_): what the cars with the automatic gearbox have in the cabin instead of, or on top of, the manual car's parts. US cars, 1990-97 and 1999-2005.
Gearbox, converter and the rod to the lever: auto_box.py. Engine side: auto_engine.py.

Fixed points: upper end of the lever rod ROD (auto_box.py), which slides 27.6 mm forward from P to the lowest position; bolt holes of the tunnel; opening of the console.
Modelled in P, button out, pedals up. The lower arm stands 13.8 mm behind the pivot in P and as far in front of it in the lowest position.
Sources: Mazda's drawings of the lever 1990-94 (guide plate on the driver's side with a stepped window, guide pin, push rod, lock nut and adjustment lever on the other side) and of the kickdown switch;
US parts catalogue 1992 (base, indicator, pedals, key cable); wiring and component places 1990, 1994, 1997, 1999, 2003, 2005; workshop manual 1999 (order of the lever's parts); photos of a loose selector of 2002.
Pivot under the middle of the console's opening, as the letters and the upright lever of the 2002 selector show. Swing: 33 +- 5 degrees from the drawing of the guide plate, about 40 from the letters of the 2002 selector; taken: 33, as the rod end has to stay under the battery loom.
Estimated: all other sizes, the outward bend of the lower arm, sizes and exact places of the control units behind the dash."""
import sys, os, ast; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import lib as _lib
from lib import *
from susp_if import _cut as cut
reset()
YEAR = int(os.environ.get('CAR_YEAR') or 1996); A, NB = YEAR < 1994, YEAR >= 1999
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); sin, cos, rad = math.sin, math.cos, math.radians
BP_, ST, BR_ = 'black_plastic', 'zinc', 'black_paint'

# ------------------------------------------------------------------ geometry of the selector
ROD = V((-.112, 1.1018, .4075)); TRAVEL = .0276; SWING = rad(33)                 # rod end in P, its way, angle of the lever from P to the lowest position
PY = ROD.y - TRAVEL / 2; PZ = ROD.z + TRAVEL / 2 / math.tan(SWING / 2)          # pivot
LX, GX, AX = -.016, .0052, -.0385                                               # middle of the lever, guide plate (driver's side), adjustment lever (passenger's side)
UP = rad(-9 if NB else -18)                                                     # angle of the lever in P, to the rear = plus; before 1999 from the drawing, later so that the slot lies in the middle of the console's opening
TH = [UP + SWING * k / 5 for k in range(6)]                                     # P R N D 2(S) 1(L)
RO = .0670 if NB else .0515; RG = .909 * RO; RPIN, RLOCK = .0012, .0014         # guide plate: outer radius, radius on which the guide pin runs (proportion from the drawing); guide pin, lock pin
RS = .0840 if NB else .0565                                                     # ribbed slide
pol = lambda r, t: (PY + r * sin(t), PZ + r * cos(t))                           # place in the plane along the car: radius from the pivot, angle to the rear
at_ = lambda x, r, t: V((x, *pol(r, t)))
U, N = V((0, sin(UP), cos(UP))), V((0, cos(UP), -sin(UP)))                      # along the lever in P, and square to it (to the rear)
ROOF = lambda y: .44676 + .01737 * (y - 1.006)                                  # top of the tunnel under the plate, measured on the built shell (flat plate from front to rear edge)
SOCK = {}                                                                       # where a plug goes in: place, way out of the part; printed for the electric side
def interp_(t, x):
    for (a, p), (b, q) in zip(t, t[1:]):
        if x <= b: return p + (q - p) * max(0, (x - a) / (b - a))
    return t[-1][1]
if NB:
    table = lambda y: interp_([(.9770, .5344), (.9950, .5334), (1.0100, .5325), (1.0600, .5315), (1.1810, .5290)], y) - .5310
    OPEN = lambda e: round_poly([(-.0620 - e, 1.0360 - e), (.0420 + e, 1.0360 - e), (.0342 + e, 1.1622 + e), (-.0552 - e, 1.1622 + e)], [.015 + max(0, e) * .5] * 2 + [.013 + max(0, e) * .5] * 2, 6)
    ZL, ZT, YC, LIP = .5188, .5435, 1.0990, .0105                               # lip under the console, highest point of the panel
else:
    table = lambda y: 0
    OPEN = lambda e: round_poly([(-.0612 - e, 1.0225 - e), (.0408 + e, 1.0225 - e), (.0330 + e, 1.1497 + e), (-.0508 - e, 1.1497 + e)], [.015, .015, .013, .013], 6)
    ZL, ZT, YC, LIP = .4945, .5165, 1.0860, .0070
def arch(o):
    """Bend a flat piece over the gentle hump of the panel: full at the top, nothing at the lip."""
    apply(o); bm = bmesh.new(); bm.from_mesh(o.data); ys = [v.co.y for v in bm.verts]; y = math.ceil(min(ys) / .008) * .008
    while y < max(ys): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y, 0), plane_no=(0, 1, 0), dist=1e-6); y += .008
    for v in bm.verts:
        w = min(1, max(0, (v.co.z - ZL) / (ZT - ZL - .004))); v.co.z += table(v.co.y) - w * (v.co.y - YC) ** 2 / .5
    bm.to_mesh(o.data); bm.free(); return o
def flat(outline, z0, z1, material, holes=(), b=.0004): return plate(outline, z1 - z0, (0, 0, (z0 + z1) / 2), X, Y, holes, material, b, seg=1)
def side(x, pts, th, material, holes=()): return plate(pts, th, (x, 0, 0), Y, Z, holes, material, .0004, seg=1)          # upright plate along the car
rr = lambda x0, y0, x1, y1, r, n=5: round_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, n)
def sweep(r, a, b, n=10): return [pol(r, a + (b - a) * k / n) for k in range(n + 1)]
def arc(x0, x1, r, th, a, b, material, n=16):                                   # strip on a circle round the pivot
    return loft([[at_(x0, r, t), at_(x1, r, t), at_(x1, r - th, t), at_(x0, r - th, t)] for t in [a + (b - a) * k / n for k in range(n + 1)]], material)
def wires(c, pts, cols, gap=.0036):                                             # short loose ends of a harness: c + pts, side by side along x
    m = (len(cols) - 1) / 2; return [tube(smooth_path([c + V(p) + V(((k - m) * gap, 0, 0)) for p in pts], 4), .0009, 'wire_' + w, 6) for k, w in enumerate(cols)]

# ------------------------------------------------------------------ base plate, guide plate, bearing cheeks
BOLTS = [(.0635, 1.021), (-.0635, 1.021), (-.0415, 1.178), (.0415, 1.178)]      # the weld nuts that hold the tunnel boot in the manual car
def window():
    """Window of the guide plate. The pin is pressed up against its stepped upper edge; the gaps beside the pin in P, N and D are Mazda's."""
    e, d = RG + RPIN + .0002, lambda m: (RPIN + m) / RG; lo = .79 * RG; bump, r_, two, one = (e - q * RG for q in (.098, .061, .033, .087))
    edge = [(TH[0] - d(.00094), lo, e), (TH[0] + d(.00056), e, bump), (TH[1] - d(.0006), bump, r_), (TH[2] - d(.00066), r_, e), (TH[3] + d(.00155), e, two), (TH[4] + d(.0012), two, one), (TH[5] + d(.0010), one, lo)]
    pts = []
    for (a, _, r), (b, _, _) in zip(edge, edge[1:]): pts += sweep(r, a, b, 4)
    return pts + sweep(lo, edge[-1][0], edge[0][0], 10)
def base():
    f = RO / .0435; z0 = .0014
    def slope(o):
        apply(o)
        for v in o.data.vertices: v.co.z += ROOF(v.co.y)
        return o
    out = lambda e: round_poly([(-.078 - e, 1.006 - e), (.078 + e, 1.006 - e), (.078 + e, 1.062), (.058 + e, 1.193 + e), (-.058 - e, 1.193 + e), (-.078 - e, 1.062)], .012, 5)
    win = rr(-.0580, PY - .0260, .0240, PY + .0260, .004)
    o = [slope(flat(out(.002), .0006, z0, 'rubber', [win] + [(x, y, .0060) for x, y in BOLTS])), slope(flat(out(0), z0, z0 + .0022, BR_, [win] + [(x, y, .0072) for x, y in BOLTS], .0006))]
    for x, y in BOLTS:          # rubber ring with a steel sleeve, hardly higher than the plate; bolt into the tunnel's nut
        z = ROOF(y); o += [lathe([(.0004, .0036), (.0004, .0071), (.0036, .0071), (.0042, .0090), (.0042, .0052), (.0036, .0036)], (x, y, z), Z, 20, 'rubber', closed=True), ring((x, y, z + .0022), Z, .0050, .0032, .0036, ST, 18), bolt((x, y, z + .0040), Z, .006, .012, ST)]
    zb = lambda y: ROOF(y) + .0033; ri = .625 * RO; L = lambda a: (PY + a * f, zb(PY + a * f))
    o.append(side(GX, [L(-.027), L(-.041)] + sweep(RO, rad(-52), rad(58), 22) + [L(.041), L(.027)] + sweep(ri, rad(74), rad(-74), 18), .0024, BR_, [window()]))
    for x, s in ((GX + .0078, 1), (-.0475, -1)):          # bearing cheeks of the spindle, both ends
        o.append(side(x, [(PY - .0270, zb(PY)), (PY - .0360, zb(PY)), (PY - .0360, zb(PY) + .0050), (PY - .0070, PZ + .0085), (PY + .0070, PZ + .0085), (PY + .0380, zb(PY) + .0050), (PY + .0380, zb(PY)), (PY + .0270, zb(PY)), (PY + .0120, PZ - .0055), (PY - .0120, PZ - .0055)], .0024, BR_, [(PY, PZ, .0042)]))
        for y in (PY - .0315, PY + .0325): o.append(box((x + s * .0055, y, ROOF(y) + .0045), (.0110, .0090, .0022), BR_, .0004, 1))
    part('at_lever_base', *o)

# ------------------------------------------------------------------ lever, push rod, adjustment lever, knob
LG = .1910 if NB else .1780; TOP = LG - .0230; NUT = .0180                      # pivot to the middle of the grip; end of the tube; pivot to the lock nut
def strap(pts, r):
    """Outline of a flat bar along a bent line, round at both ends."""
    P = [Vector(p) for p in pts]; d = [(b - a).normalized() for a, b in zip(P, P[1:])]; n = [Vector((-q.y, q.x)) for q in d]; m = [n[0]] + [(a + b).normalized() for a, b in zip(n, n[1:])] + [n[-1]]
    cap = lambda c, v, w, q: [c + (v * cos(t) + w * sin(t)) * q for t in [math.pi * k / 10 for k in range(11)]]
    return [tuple(p) for p in [c + v * q for c, v, q in zip(P, m, r)][1:-1] + cap(P[-1], n[-1], d[-1], r[-1]) + [c - v * q for c, v, q in zip(P, m, r)][-2:0:-1] + cap(P[0], -n[0], -d[0], r[0])]
def lever():
    p = V((LX, PY, PZ)); R = Matrix((V(X), N, U)).transposed(); t = lathe([(.0060, .0042), (.0060, .0062), (TOP, .0062), (TOP, .0042)], p, U, 32, ST, closed=True)
    cut(t, [box(p + U * (RG - .0025), (.0200, .0032, .0110), ST, .0002, 1, rot=R)])          # slot for the guide pin
    o = [t, ring(p, X, .0085, .0041, .0330, BR_, 28, .0005), cyl((-.0520, PY, PZ), (GX + .0115, PY, PZ), .0040, ST, 20), bolt((GX + .0095, PY, PZ), X, .007, 0, ST), cyl((-.0520, PY, PZ), (-.0490, PY, PZ), .0052, ST, 20, bevel=.0006)]
    o += [cyl(p + U * NUT + V((-.0055, 0, 0)), V((AX - .0085, 0, 0)) + V((0, *pol(NUT, UP))), .0030, ST, 16), nut(V((AX - .0021, *pol(NUT, UP))), (-1, 0, 0), .006, ST)]
    part('at_lever', *o)
    part('at_push_rod', cyl(p + U * (RG - .0030), p + U * (TOP + .0080), .0022, 'steel', 14), ring(p + U * RG, U, .0036, .0015, .0060, 'steel', 18, .0004), box(p + U * (TOP + .0130), (.0090, .0070, .0110), 'white_plastic', .0010, 1, rot=R), cyl(p + U * RG + V((-.0110, 0, 0)), p + U * RG + V((GX + .0030 - LX, 0, 0)), RPIN, 'steel_polished', 14, bevel=.0003))
    e = V((AX, ROD.y, ROD.z)); q = [(e.y, e.z), (PY, PZ), pol(NUT, UP)]; slot = strap([pol(NUT, UP - rad(13)), pol(NUT, UP + rad(13))], [.0033, .0033])
    o = [plate(strap(q, [.0078, .0095, .0098]), .0036, (AX, 0, 0), Y, Z, [(PY, PZ, .0042), slot], BR_, .0005, seg=1), cyl(e, (ROD.x - .0125, ROD.y, ROD.z), .0040, BR_, 18, bevel=.0006), ring(e + V((-.0050, 0, 0)), X, .0068, .0039, .0066, BR_, 20, .0005)]
    part('at_adjust_lever', *o, *[ring((ROD.x + k * .0098, ROD.y, ROD.z), X, .0072, .0041, .0014, ST, 18, .0002) for k in (1, -1)])
def knob():
    """Thick T-shaped grip with a neck that runs into it (photos of the 2002 selector; the 1990-93 drawing shows the same kind, its size is taken from there)."""
    p = V((LX, PY, PZ)); c = p + U * LG; S_ = [(-.0330, .0050, .0055, -.0010), (-.0315, .0115, .0125, -.0008), (-.0260, .0178, .0185, -.0004), (-.0150, .0226, .0226, 0), (0, .0240, .0234, 0), (.0200, .0232, .0222, .0004), (.0400, .0212, .0202, .0006), (.0560, .0188, .0178, .0004), (.0620, .0172, .0162, .0002), (.0640, .0150, .0140, 0)]
    sec = lambda x, n, h, o_: [c + V((x, 0, 0)) + N * (n * cos(t) * (1 + .04 * cos(2 * t))) + U * (o_ + h * sin(t)) for t in [TAU * k / 36 for k in range(36)]]; fine = []
    for a, b in zip(S_, S_[1:]): fine += [tuple(u + (v - u) * k / 2 for u, v in zip(a, b)) for k in range(2)]
    neck = lathe([(-.0520, .0066), (-.0520, .0126), (-.0505, .0134), (-.0340, .0150), (-.0220, .0176), (-.0120, .0208), (-.0040, .0216), (.0020, .0170), (.0020, .0066)], c, U, 36, 'vinyl_dash', closed=True)
    part('at_knob', loft([sec(*q) for q in fine + [S_[-1]]], 'vinyl_dash'), neck, *[bolt(c + U * -.0370 + V((s * .0070, 0, 0)) - N * .0128, -N, .0035, 0, ST, False) for s in (-1, 1)])          # two screws from the front (catalogue 1992)
    part('at_knob_button', lathe([(-.0060, 0), (-.0060, .0092), (.0078, .0092), (.0092, .0086), (.0100, .0068), (.0104, 0)], c + V((.0632, 0, 0)), X, 28, 'black_plastic_gloss'))
    d = (V(X) * .30 - U * .86 + N * .42).normalized(); s = c + V((.0430, 0, 0)) + d * .0196
    part('at_od_switch', ring(s, d, .0074, .0052, .0030, BP_, 24, .0006), lathe([(-.0060, 0), (-.0060, .0049), (.0022, .0049), (.0030, .0042), (.0032, 0)], s, d, 22, 'grey_plastic'))
    a, b = (ZT - PZ) / cos(UP) + .0030, LG - .0515
    part('at_lever_cover', lathe([(a, .0066), (a, .0092), (a + .0015, .0098), (b - .010, .0108), (b - .001, .0112), (b, .0106), (b, .0066)], p, U, 32, BP_, closed=True))

# ------------------------------------------------------------------ panel with slot and letters
LET = 'PRNDSL' if 1994 <= YEAR < 1999 else 'PRND21'; YK = [PY + RS * sin(t) for t in TH]          # the letters stand where the red mark comes to rest
H = ZT - PZ - .002; S0, S1 = PY + H * math.tan(TH[0]) - .0200, PY + H * math.tan(TH[5]) + .0160; W0, W1 = YK[0] - .0100, YK[5] + .0100
def panel():
    grow = lambda q, e: rr(q[0] - e, q[1] - e, q[2] + e, q[3] + e, .0040 + e); SL, WI, LD = (LX - .0120, S0, LX + .0120, S1), (.0066, W0, .0305, W1), (.0085, W0 - .0142, .0290, W0 - .0042)
    walls = []; o = [flat(OPEN(-.0012), ZT - .0030, ZT, BP_, [grow(q, 0) for q in (SL, WI, LD)], .0007), flat(OPEN(-.0012), ZL + .0008, ZT - .0020, BP_, [OPEN(-.0037)]), flat(OPEN(LIP), ZL - .0008, ZL + .0010, BP_, [OPEN(-.0037)])]
    o += [flat(grow(q, .0018), ZT - .0006, ZT + .0010, BP_, [grow(q, 0)], .0005) for q in (SL, WI)] + [flat(grow(LD, -.0004), ZT - .0024, ZT + .0006, BP_, (), .0005)]          # raised edges; lid over the emergency release of the shift lock
    under, bot = lambda y: ZT - .0026 - (y - YC) ** 2 / .5 + table(y), lambda y: PZ + math.sqrt((RS + .0030) ** 2 - (y - PY) ** 2); ys = [S0 - .0010 + (S1 - S0 + .0020) * k / 16 for k in range(17)]          # walls of the slot, down to the slide
    for x in (LX - .0128, LX + .0128):
        for run in ([y for y in ys if y <= PY], [y for y in ys if y >= PY]):
            run = [y for y in run if under(y) - bot(y) > .0006]
            if len(run) > 1: walls.append(side(x, [(y, under(y)) for y in run] + [(y, bot(y)) for y in run[::-1]], .0012, BP_))
    walls += [box((LX, y, (under(y) + bot(y)) / 2), (.0262, .0012, under(y) - bot(y)), BP_, .0002, 1) for y in (S0 - .0010, S1 + .0010)]
    c = ((-.0600, 1.1740), (.0395, 1.1740), (-.0660, 1.0320), (.0470, 1.0320)) if NB else ((-.0642, 1.0320), (.0440, 1.0320), (-.0544, 1.1420), (.0366, 1.1420))
    top = [arch(q) for q in o]
    if NB:          # the slide reaches forward under the panel in P: cut-out in the front of the skirt and the lip
        for q in top[1:3]: cut(q, [box((LX, 1.0355, .5197), (.0330, .0110, .0156), BP_, 0, 1)])
    part('at_gate', *top, *walls, *[bolt((x, y, ZL - .0009 + table(y)), (0, 0, -1), .0040, .0016, ST, False) for x, y in c])
    k = .0082 if NB else .0060; o = [flat(rr(.0166, W0 - .0015, .0322, W1 + .002, .0020), ZT - .0052, ZT - .0036, 'black_plastic_gloss', (), .0003), flat(rr(.0069, W0 + .0003, .0302, W1 - .0003, .0028), ZT - .0014, ZT - .0004, 'glass_clear', (), .0002)]
    part('at_indicator', *[arch(q) for q in o + [text(s, (.0228, y, ZT - .0036), k, (-1, 0, 0), (0, -1, 0), .00015, 'label_white') for s, y in zip(LET, YK)]], arc(.0062, .0168, RS - .0022, .0006, TH[0] - .0135 / RS, TH[5] + .0135 / RS, 'black_plastic_gloss', 20))          # dark strip under the red mark
    a, b = UP - rad(42 if NB else 38), UP + .0130 / RS; s = arc(LX - .0150, LX + .0150, RS, .0012, a, b, 'grey_plastic', 30); q = at_(LX, RS, UP); cut(s, [cyl(q - U * .006, q + U * .006, .0066, 'grey_plastic', 24)]); n = int((b - a) * RS / .0042)
    ribs = [arc(LX - .0140, LX + .0140, RS + .0007, .0009, t, t + .0011 / RS, 'grey_plastic', 1) for t in [a + (b - a) * (i + .5) / n for i in range(n)] if abs(t - UP) * RS > .0085]
    part('at_gate_slide', s, *ribs, arc(LX + .0140, .0155, RS, .0010, UP - .0012 / RS, UP + .0012 / RS, BP_, 2), arc(.0075, .0158, RS + .0008, .0010, UP - .0016 / RS, UP + .0016 / RS, 'mark_red', 2))
    bx = V((.0215, W1 + .0020, ZT - .0210)) if NB else V((.0215, W1 + .0095, ZT - .0170)); part('at_indicator_bulb', lathe([(0, 0), (.0005, .0022), (.0030, .0026), (.0070, .0024), (.0085, .0012), (.0088, 0)], bx, (0, -1, .35), 16, 'glass_clear'), cyl(bx - V((0, -.0120, .0042)), bx, .0042, BP_, 18, bevel=.0006), *(wires(bx, [(0, .0115, -.004), (0, .0170, -.010), (0, .0160, -.024)], ('R', 'R/B')) if 1994 <= YEAR < 1999 else bulb_lead(bx, ('R/B', 'GY/R') if NB else ('R', 'R/B'))))

# ------------------------------------------------------------------ shift lock and the switch for P
def lock_at():
    q = at_(0, RG - RPIN - RLOCK - .0002, TH[0]); return V((GX + .0096 + .0175 / 2, q.y - .0060, q.z - .0064))      # middle of the lock's box
def bulb_lead(bx, cols):
    """The bulb's two wires share the plug of the shift lock: they run forward beside the lock's box into the side of its socket."""
    c = lock_at(); o = []; xs = c.x + .00875
    for s, w in zip((-1, 1), cols):
        x = bx.x + s * .0018; o.append(tube(smooth_path([V(q) for q in ((x, bx.y + .0080, bx.z - .0055), (x + .0008, bx.y + .0082, bx.z - .0105), (x + .0065, bx.y + .0055, bx.z - .0165), (xs + .0062 + s * .0011, bx.y - .008, bx.z - .0185), (xs + .0052 + s * .0011, c.y + .004, c.z - .004 + s * .0010), (xs + .0040, c.y - .0120, c.z - .0035 + s * .0013), (xs - .0006, c.y - .0175, c.z - .0035 + s * .0013))], 4), .0009, 'wire_' + w, 6))
    return o
def shift_lock():
    """The lock pin lies under the guide pin in the window's pocket for P, so the button cannot push the guide pin down. How the pin works inside the box is not shown by Mazda: estimate."""
    q = at_(0, RG - RPIN - RLOCK - .0002, TH[0]); w = .0175; c = lock_at(); h = .0190; yf = PY - .0415; z0 = ROOF(yf) + .0033
    o = [box(c, (w, .0460, h), BP_, .0016, 2), box((c.x, c.y - .0260, c.z - .0030), (.0140, .0080, .0100), 'white_plastic', .0008, 1), box((c.x, yf, (z0 + c.z - h / 2) / 2), (w - .0020, .0100, c.z - h / 2 - z0 + .0004), BR_, .0004, 1)]
    part('at_shift_lock', *o); SOCK['at_shift_lock'] = ((c.x, c.y - .0300, c.z - .0030), (0, -1, 0))
    part('at_shift_lock_pin', cyl((c.x - w / 2 + .0030, q.y, q.z), (GX - .0028, q.y, q.z), RLOCK, 'steel', 14, bevel=.0004))
    t = TH[0] - rad(8); s = at_(GX + .0042, .917 * RG, t); u, n = V((0, sin(t), cos(t))), V((0, cos(t), -sin(t))); R = Matrix((V(X), n, u)).transposed(); w = .0052
    part('at_p_switch', box(s, (.0058, w, .0105), BP_, .0006, 1, rot=R), *[cyl(s + u * k + V((-.0030, 0, 0)), s + u * k + V((.0036, 0, 0)), .0011, ST, 10) for k in (-.0030, .0030)], *wires(s - n * w * .5, [(0, 0, 0), (0, -.0070, -.004), (0, -.0120, -.014), (.003, -.0130, -.026)], ('G', 'B') if 1994 <= YEAR < 1999 else ('B', 'B'), .0022))

# ------------------------------------------------------------------ key interlock
def key_lock():
    if A:
        q = [(.0300, 1.0180, .4620), (.0420, .998, .4630), (.0470, .976, .4645), (.0560, .956, .4660), (.0690, .942, .4680), (.0780, .930, .4790), (.0820, .923, .4830), (.0905, .9175, .4950), (.1020, .908, .5060), (.1060, .886, .5280), (.1260, .858, .5580), (.1500, .846, .5820), (.1980, .846, .6180), (.2340, .846, .6420), (.2700, .858, .6540), (.2950, .884, .6740)]; a, b = V(q[0]), V(q[-1])          # the one free way in our model: between carpet and centre stack, then behind the dash
        part('at_interlock_cable', tube(smooth_path(q, 3), .0030, BP_, 10), cyl(a + V((0, .004, 0)), a + V((0, .024, .004)), .0011, 'steel', 8), cyl(a - V((0, .006, 0)), a + V((0, .010, 0)), .0046, ST, 16, bevel=.0006), box((.0300, 1.0190, .4550), (.0140, .0140, .0090), ST, .0004, 1), cyl(b - V((.008, .010, .006)), b, .0046, ST, 16, bevel=.0006), *[box(q[k], (.0100, .0060, .0090), ST, .0004, 1) for k in (3, 11)], cyl(b, V((.2992, .8924, .6740)), .0030, 'steel', 12)); return
    c = V(KEY_SOL); up = V(Z) if NB else V(X); off = V((.0060, .0030, 0)) if NB else V((0, 0, 0)); way = [(0, -.014, 0), (.004, -.026, -.004), (.012, -.038, -.009), (.0135, -.0445, -.0135), (.009, -.045, -.019)] if NB else [(0, -.009, -.009), (0, -.011, -.016), (0, -.020, -.019), (0, -.030, -.019)]          # the pin locks the cylinder: from below (1999 on), from the right
    part('at_key_solenoid', box(c, (.0180, .0300, .0200), ST, .0012, 1), cyl(c + off, c + off + up * (.0170 if NB else .0145), .0028, 'steel', 14), *wires(c, way, ('W/G', 'L/W'))); SOCK['at_key_solenoid'] = (c + V(way[-1]), (-.7071, 0, -.7071) if NB else (0, -1, 0))
    c = V(KEY_UNIT); part('at_key_unit', box(c, (.0200, .0600, .0440), BP_, .0020, 2), box(c - V((0, 0, .0270)), (.0130, .0420, .0110), 'white_plastic', .0008, 1), box(c + V((.0112, 0, .0120)), (.0016, .0300, .0440), ST, .0004, 1), bolt(c + V((.0100, 0, .0290)), (-1, 0, 0), .006, .010, ST)); SOCK['at_key_unit'] = (c - V((0, 0, .0325)), (0, 0, -1))

# ------------------------------------------------------------------ transmission computer
def computer():
    c = V(COMPUTER); s = (.0260, .1200, .1000); o = [box(c, s, ST, .0016, 2)]; zs = c.z - s[2] / 2 - .0125
    for k, (d, w, t) in enumerate(((0, .0360, .0150),) if A else ((0, .0560, .0200),) if NB else ((-.0250, .0400, .0150), (.0250, .0480, .0150))): o.append(box((c.x, c.y + d, zs + .0065), (t, w, .0130), 'white_plastic', .0008, 1)); SOCK['at_computer %d' % (k + 1)] = ((c.x, c.y + d, zs), (0, 0, -1))          # 1990-93 one plug of 16 places, 1994-97 two (16 and 20), from 1999 one of 35 in three rows (printed for 2000)
    for y in (-1, 1): o += [plate(rr(c.y + y * .050 - .0100, c.z + .020, c.y + y * .050 + .0100, c.z + .064, .004), .0016, (c.x + .0138, 0, 0), Y, Z, [(c.y + y * .050, c.z + .0570, .0033)], ST, .0003, seg=1), bolt((c.x + .0130, c.y + y * .050, c.z + .0570), (-1, 0, 0), .006, .003, ST)]
    part('at_computer', *o)

# ------------------------------------------------------------------ pedals
def borrow(names):
    """Helpers of the manual car's pedals, taken from brakes.py so that both pads have one tread."""
    for n in ast.parse(open(os.path.join(HERE, 'brakes.py')).read()).body:
        if isinstance(n, ast.FunctionDef) and n.name in names: exec(compile(ast.Module([n], []), 'brakes.py', 'exec'), globals())
def brake_pedal():
    g = globals(); g['pi_'] = math.pi; X1 = g['X1'] = V(X); borrow({'bar', 'bent', 'padhalf', 'slab', 'clip2', 'tread_blocks', 'interp', 'lerp'})
    PH, PW = .068, (.0840, .0860); PB = V((.410, .478, .718)); CL = V((.410, .470, .640)); BX = .410; zp = PB.z; PAD = V((.3985, .584, .427)); nr = V((0, .890, .456)).normalized(); up = V((0, -.456, .890)).normalized()
    Q = bent(PAD, up, nr, .105); hw = lambda e: lambda y: padhalf(y, PH - e, PW[0] - e, PW[1] - e, max(.005, .011 - e / 3), max(.008, .015 - e / 3)); behind = lambda dx, y: bent(PAD + V((dx, 0, 0)), up, nr, .105)(0, y, -.0160)
    path = [PB + V((0, 0, .004)), (BX, .4765, .688), (BX, .4735, .640), (.4225, .4752, .6240), (.4285, .4765, .606), (.434, .483, .580), (.431, .498, .540), (.420, .515, .503), (.408, .536, .474), behind(.006, .026), behind(.005, -.004)]
    tb = cyl(PB - X1 * .029, PB + X1 * .029, .0115, BR_, 28); cut(tb, [cyl(PB - X1 * .030, PB + X1 * .030, .0085, BR_, 24)])
    arm = bar(path, [.034, .036, .036, .032, .028, .026, .024, .022, .016], .0075); cut(arm, [cyl(PB - X1 * .030, PB + X1 * .030, .0112, BR_, 24), cyl(CL - X1 * .02, CL + X1 * .02, .0042, BR_, 16)])
    o = [tb, arm, slab(Q, hw(.0066), PH - .0066, -.0072, -.0045, BR_, .0005, 14), box((BX, .507, zp - .054), (.022, .0028, .022), BR_, .0008, 1), box((BX, .494, zp - .054), (.007, .026, .014), BR_, .001, 1), lathe([(0, 0), (0, .0075), (.003, .0075), (.0045, .005), (.0045, 0)], (BX, .5084, zp - .054), Y, 18, 'rubber')]
    o += [ring(PB + X1 * k * .0225, X, .0085, .0052, .013, 'white_plastic', 24, .0003) for k in (1, -1)] + [ring(PB + X1 * k * .0305, X, .0135, .0052, .003, 'white_plastic', 24, .0006) for k in (1, -1)] + [ring(PB, X, .0084, .0051, .031, 'steel', 24, .0003)]
    part('at_brake_pedal', *o)
    b = slab(Q, hw(0), PH, -.0092, -.0016, 'rubber', .0016, 22); cut(b, [slab(Q, hw(.006), PH - .006, -.0074, -.0043, 'rubber', .0003, 16), slab(Q, hw(.016), PH - .016, -.012, -.0060, 'rubber', .0003, 12)])
    part('at_brake_pad', b, *tread_blocks(Q, hw(0), PH, -.0016))
def clutch_hole():
    y = .3921; c = (.545, .640); q = round_poly([(c[0] + a, c[1] + b) for a, b in ((-.021, -.038), (.021, -.038), (.021, .038), (-.021, .038))], .010, 5); h = [(c[0], c[1] + k * .030, .0043) for k in (-1, 1)]
    part('at_clutch_hole_cover', plate(q, .0020, (0, y, 0), X, Z, h, ST, .0004, seg=1), plate(q, .0010, (0, y + .0016, 0), X, Z, h, 'rubber', .0002, seg=1), *[bolt((c[0], y - .0011, c[1] + k * .030), (0, -1, 0), .008, .016, ST) for k in (-1, 1)])
def kickdown():
    """1990-93. Two contacts: the first closes 3.5-4.5 mm in, at 3/4 of the pedal's way, the second 6.0-6.5 mm in, at 7/8 (Mazda). With the pedal's 14 degrees that puts the switch 74 mm above the pedal's pivot,
    and the pedal arm meets its tip after 9.5 of 18 mm."""
    p = V((.2810, .4517, .6740)); b = p + V((0, .0420, 0)); f = p.y + .0200; z = p.z
    part('at_kickdown_tip', cyl(p, p + V((0, .0130, 0)), .0028, 'white_plastic', 14, bevel=.0008))
    o = [ring(p + V((0, .0200, 0)), Y, .0050, .0029, .0180, ST, 18), box(b, (.0190, .0270, .0230), BP_, .0016, 2), box(b + V((0, .0190, 0)), (.0180, .0130, .0160), 'white_plastic', .0010, 1)] + [cut(nut(p + V((0, d, 0)), Y, .009, ST), [cyl(p, b, .0030, ST, 12)]) for d in (.0125, .0212)]
    o += [plate(round_poly([(.2715, z - .0110), (.2974, z - .0110), (.2974, z + .0110), (.2715, z + .0110)], .003, 3), .0022, (0, f, 0), X, Z, [(p.x, z, .0052)], ST, .0004, seg=1), plate(round_poly([(.4030, .6030), (.4260, .6030), (.4320, .6260), (f + .0011, z - .0110), (f + .0011, z + .0110), (f - .0120, z + .0080), (.4160, .6400), (.4030, .6260)], .004, 3), .0022, (.2962, 0, 0), Y, Z, (), ST, .0004, seg=1)]
    part('at_kickdown_switch', *o); SOCK['at_kickdown_switch'] = (b + V((0, .0255, 0)), (0, 1, 0))
def relay(c, out):
    """1990-93: small four-pole relay on a tab; c = middle of its box, out = the way it looks."""
    c, n = V(c), V(out).normalized(); u = V(Z).cross(n).normalized(); R = Matrix((u, n, V(Z))).transposed(); P = lambda a, b, h: c + u * a + n * b + V((0, 0, h))
    o = [box(c, (.0240, .0250, .0320), BP_, .0016, 2, rot=R), box(P(0, 0, -.0215), (.0200, .0210, .0120), 'white_plastic', .0010, 1, rot=R), box(P(0, -.0134, .0150), (.0160, .0016, .0420), ST, .0003, 1, rot=R), bolt(P(0, -.0126, .0290), n, .006, .010, ST)]
    part('at_kickdown_relay', *o); SOCK['at_kickdown_relay'] = (P(0, 0, -.0275), (0, 0, -1))

KEY_SOL, KEY_UNIT, COMPUTER = (.2880, .8940, .6390) if NB else (.3040, .9200, .7150), (.5710, .4940, .6640), (.5960, .5200, .5700)
RELAY = ((.5755, .334, .758), (-1, 0, 0))                                       # behind the row of the left relays; Mazda's drawing gives only the area
base(); lever(); knob(); panel(); shift_lock(); key_lock(); computer(); clutch_hole()
if not NB: brake_pedal()
if A:
    kickdown()
    relay(*RELAY)

if __name__ == '__main__':
    print('selector: pivot', round(PY, 4), round(PZ, 4), 'swing %.1f deg, axis -x' % math.degrees(SWING), 'push rod goes', [round(v, 5) for v in U * -(.098 * RG + .0004)], 'slot', round(S0, 4), round(S1, 4), 'letters', round(W0, 4), round(W1, 4)); [print('SOCKET', k, [round(q, 4) for q in a], tuple(b)) for k, (a, b) in SOCK.items()]; export('auto_cabin')
