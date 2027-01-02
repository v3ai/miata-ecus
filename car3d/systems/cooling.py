"""System `cooling` (co_): radiator and fans, hoses, alternator, starter, steering pump, belts, air conditioning, heater and blower.
Sides (manual's belt drawing, seen from the front of the car): alternator on the car's RIGHT (-x, intake side); steering pump high and compressor low on
the car's LEFT (+x, exhaust side). The alternator/water pump belt runs next to the engine, the steering/air conditioning belt in front of it.

Where the hoses expect the necks of other systems (centre of the neck's end, way the neck points):
  thermostat cover   (block/head front, intake side)                           NECK_THERMO     hd_
  water inlet pipe   (up from the water pump, round behind the steering pump)  NECK_INLET      hd_
  heater outlet      (rear end of the head)                                    NECK_HEAT_OUT   hd_
  heater return pipe ends in the water inlet pipe, O-ring                      NECK_HEAT_RET   hd_
  heater pipes through the firewall                                            HEATER_PIPES    hard.py
  steering rack      pressure and return unions                                RACK_P, RACK_R  su_"""
import sys, os, bmesh; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import *
from lib import _frame as _fr
from engine_if import *
from susp_if import HOSE_PORTS
reset()
X_ = V((1, 0, 0)); S, C = math.sin, math.cos; Y = (0, 1, 0); X = (1, 0, 0); Z = (0, 0, 1)
NECK_THERMO = ((-.062, -.274, .600), (-.92, -.39, 0)); NECK_INLET = ((.232, -.116, .588), (.97, -.24, -.10)); NECK_HEAT_OUT = ((.052, .320, .600), (.98, .20, 0)); NECK_HEAT_RET = (.098, -.086, .488)
if B6: NECK_THERMO = ((-.032, -.262, .665), (-.757, -.653, .034)); NECK_INLET, NECK_HEAT_RET = ((.232, -.116 + SHORT, .588), NECK_INLET[1]), (.098, -.086 + SHORT, .488)          # 1990-93: other thermostat cover, the engine's front 21 mm further back
WP_R = .0640; RACK_P, RACK_R = HOSE_PORTS['pressure'], HOSE_PORTS['back']
# Everything bolted to the engine is written in the engine's own frame, y = 0 at 55 mm behind the front of the crank pulley, and moved by EY into the car.
EY = PULLEY_FRONT_Y + .055; FEET = .0305          # the drives stand this much further forward than the feet of their brackets were first written for: what is bolted to block, head and bell housing keeps its place
ALT_BELT_Y -= EY; PS_BELT_Y -= EY; F_PLATE = END_PLATE_Y[0] - EY - FEET; ALT_PIVOT = (*ALT_PIVOT[:2], ALT_PIVOT[2] - EY); _at = [None]; _part = part
# Radiator, fans, condenser and drier are written upright and then leant forward together, as Mazda's side elevation shows them (top y -.43, bottom -.36, z .25 to .67).
NB = YEAR >= 1999; EARLY = YEAR < 1994; LEAN = 8.5; TILT = Matrix.Translation((0, -.385, .455)) @ Matrix.Rotation(math.radians(LEAN), 4, 'X') @ Matrix.Translation((0, -RADIATOR_Y, -.422)); T = lambda x, y, z: TILT @ V((x, y, z)); RD = TILT.to_3x3() @ V(Y)
def outward(o):
    """Turns every closed skin outwards (by its volume), so that a cut shows it filled."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); seen = set()
    for f in bm.faces:
        if f in seen: continue
        seen.add(f); st, isl = [f], []
        while st:
            g = st.pop(); isl.append(g); new_ = {h for e in g.edges for h in e.link_faces} - seen; seen |= new_; st += new_
        c = f.verts[0].co.copy(); v = 0
        for g in isl:
            q = [w.co - c for w in g.verts]; v += sum(q[0].dot(q[i].cross(q[i + 1])) for i in range(1, len(q) - 1))
        if v < 0: bmesh.ops.reverse_faces(bm, faces=isl)
    bm.to_mesh(o.data); bm.free(); return o
def part(pid, *o):
    r = outward(_part(pid, *o))
    if pid.startswith('co_st_'):          # the starter's front end stops short of the engine mount's bracket and the oil pressure switch
        for v in r.data.vertices:
            if v.co.y < .346: v.co.y = .346 - (.346 - v.co.y) * .80
    if _at[0]: r.data.transform(_at[0])
    return r
ey = lambda y: y + EY + FEET          # engine frame -> car
if B6: ey = lambda y: y16(y - .141)          # the same place along the shorter engine

# ------------------------------------------------------------------ helpers
_box = box
def box(c, size, material='steel', bevel=.002, seg=None, name='box', rot=None): return _box(c, size, material, bevel, seg or (1 if bevel < .002 else 2), name, rot)          # small edges need no round
def boxes(L, material='steel', name='boxes'):
    """Many plain boxes in one mesh: [(centre, size[, 3x3 matrix])]."""
    vs, fs = [], []
    for c, s, *m in L:
        b = len(vs); m = m[0] if m else Matrix.Identity(3)
        for i in (-.5, .5):
            for j in (-.5, .5):
                for k in (-.5, .5): vs.append(V(c) + m @ V((i * s[0], j * s[1], k * s[2])))
        fs += [tuple(b + q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    return new(name, vs, fs, material)
def rotm(axis, deg): return Matrix.Rotation(math.radians(deg), 3, axis)
def ry(a): return rotm('Y', -math.degrees(a))          # turns +x towards +z by a
def basis(u, v): u, v = V(u).normalized(), V(v).normalized(); return Matrix((u, v, u.cross(v))).transposed()
def pol(c, r, a, y=0): return V((c[0] + r * C(a), y, c[1] + r * S(a)))          # polar point in the engine's front view, a in radians from +x to +z
def L(c, prof, material='steel', seg=48, closed=False, name='l'): return lathe(prof, (c[0], 0, c[1]), Y, seg, material, name, closed)          # profile [(y, r)] round an axis along the car
def rrect(w, h, r, n=5, cx=0, cy=0): return round_poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], r, n)
def vgroove(y, ro, n=4, p=RIB_PITCH, d=.0026):
    """Grooved rim [(y, r)] of a ribbed pulley, middle of the grooves at y."""
    o = []; w = n * p
    for k in range(n): a = y - w / 2 + k * p; o += [(a + .0003, ro), (a + p / 2 - .0002, ro - d), (a + p / 2 + .0002, ro - d), (a + p - .0003, ro)]
    return o
def lug(p0, p1, r, hole, material):
    p0, p1 = V(p0), V(p1); l = (p1 - p0).length; b = .0008
    return lathe([(0, hole), (0, r - b), (b, r), (l - b, r), (l, r - b), (l, hole)], p0, p1 - p0, 28, material, 'lug', True)
def label(c, u, v, w, h, material='wire_Y', lines=3, ink='black_plastic'):
    m = basis(u, v); n = m.col[2]; v = m.col[1]; u = m.col[0]
    return join([boxes([(c, (w, h, .0004), m)], material), boxes([(V(c) + n * .0003 + v * (h * (.5 - (k + .8) / (lines + .6))) - u * w * .03 * (k % 2), (w * (.86 - .1 * (k % 3)), h * .22 / lines, .0003), m) for k in range(lines)], ink)])
def ribbon(strips, material, name='fins', t=.00022):
    """Corrugated fins: strips [(start, along, length, across, width, depth way, depth, pitch)], each a folded foil of thickness t, closed all round."""
    vs, fs = [], []
    for p, a, l, c, w, d, dep, pitch in strips:
        p, a, c, d = V(p), V(a), V(c), V(d); n = max(2, round(l / pitch)); b = len(vs)
        for i in range(n + 1): q = p + a * (l - t) * i / n + c * (w if i % 2 else 0); vs += [q, q + d * dep, q + d * dep + a * t, q + a * t]
        fs += [tuple(b + 4 * i + j for j in (k, (k + 1) % 4)) + tuple(b + 4 * i + 4 + j for j in ((k + 1) % 4, k)) for i in range(n) for k in range(4)] + [(b, b + 1, b + 2, b + 3), tuple(b + 4 * n + j for j in (3, 2, 1, 0))]
    return new(name, vs, fs, material)
def springclamp(c, axis, r, turn=0, w=.0145):
    """Mazda's broad flat spring clamp: two bands joined by bridges, two squeeze ears."""
    a, u, v = _fr(axis); q = u * C(turn) + v * S(turn); t = a.cross(q); c = V(c); o = [ring(c + a * k * w * .33, axis, r + .0014, r - .0002, w * .34, 'zinc', 28, .0002) for k in (-1, 1)]
    for g in (.9, 2.2, 4.1, 5.4): m = q * C(g) + t * S(g); o.append(boxes([(c + m * (r + .0006), (.0014, .009, w * .5), basis(m, m.cross(a) * -1))], 'zinc'))
    for k in (-1, 1): o.append(boxes([(c + q * (r + .0050) + t * k * .0045, (.0100, .0014, w * .62), basis(q, t)), (c + q * (r + .0104) + t * k * .0062, (.0014, .0048, w * .62), basis(q, t))], 'zinc'))
    return join(o)
def rhose(pts, r, name='hose', clamp=True, ends=.018, wall=.004, n=6, turn=1.2, material='hose', seg=18):
    p = smooth_path(pts, n); o = [tube(p, r, material, seg, name, wall=wall)]
    if clamp:
        for a, b in ((p[0], p[1]), (p[-1], p[-2])): t = (V(b) - V(a)).normalized(); o.append(springclamp(V(a) + t * ends, t, r + .0002, turn))
    return join(o, name)
def bead(p, d, r, material): return ring(p, d, r + .0016, r - .002, .004, material, 28, .0009)
def ballbearing(c, y0, w, ri, ro, n=9, shield=False):
    """Ball bearing round an engine-wise axis: two races, balls, cage."""
    h = (ro - ri); rm = (ri + ro) / 2; rb = h * .29; ym = y0 + w / 2; o = []
    for bore, flat, g in ((ri, ri + h * .28, 1), (ro, ro - h * .28, -1)):
        deep = flat - g * h * .10; o.append(L(c, [(y0, bore), (y0, flat), (ym - rb * .7, flat), (ym - rb * .35, deep), (ym + rb * .35, deep), (ym + rb * .7, flat), (y0 + w, flat), (y0 + w, bore)], 'steel_polished', 40, True))
    for k in range(n): o.append(lathe([(rb * -C(math.pi * j / 6), rb * S(math.pi * j / 6)) for j in range(7)], pol(c, rm, TAU * k / n, ym), Y, 10, 'steel_polished'))
    o.append(L(c, [(ym - rb * .8, rm - h * .06), (ym - rb * .8, rm + h * .06), (ym - rb * .6, rm + h * .06), (ym - rb * .6, rm - h * .06)], 'brass', 40, True))
    if shield: o.append(L(c, [(y0 + w - .0009, ri + h * .3), (y0 + w - .0009, ro - h * .27), (y0 + w - .0004, ro - h * .27), (y0 + w - .0004, ri + h * .3)], 'steel_dark', 40, True))
    return join(o, 'bearing')
def belt_path(P, step=7):
    """Closed path round the outside of circles P [(x, z, r)] given counterclockwise in (x, z): points (x, z, r, angle) and the length."""
    n = len(P); T = []
    for i in range(n):
        (x0, z0, r0), (x1, z1, r1) = P[i], P[(i + 1) % n]; d = math.hypot(x1 - x0, z1 - z0); T.append((math.atan2(z1 - z0, x1 - x0) - math.acos((r0 - r1) / d), math.sqrt(d * d - (r0 - r1) ** 2)))
    out, ln = [], 0
    for i in range(n):
        a0, a1 = T[i - 1][0], T[i][0]; w = (a1 - a0) % TAU; ln += w * P[i][2] + T[i][1]; k = max(2, int(math.degrees(w) / step)); out += [(P[i][0], P[i][1], P[i][2], a0 + w * j / k) for j in range(k + 1)]
    return out, ln
def belt(P, y, name, n=4, p=RIB_PITCH):
    pts, ln = belt_path(P); w = n * p; pr = [(-w / 2, .0026), (w / 2, .0026), (w / 2, .0002)]
    for k in range(n - 1, -1, -1): a = -w / 2 + k * p; pr += [(a + p - .0004, .0002), (a + p / 2 + .0004, -.0019), (a + p / 2 - .0004, -.0019), (a + .0004, .0002)]
    pr.append((-w / 2, .0002)); return loft([[V((x + (r + h) * C(a), y + d, z + (r + h) * S(a))) for d, h in pr] for x, z, r, a in pts], 'rubber', name, closed=True), ln
def solve(f, lo, hi, target):
    s = f(hi) > f(lo)
    for _ in range(50):
        m = (lo + hi) / 2; lo, hi = (lo, m) if (f(m) > target) == s else (m, hi)
    return (lo + hi) / 2
def plug(c, way, up, w=.022, h=.014, l=.024, pins=2, material='black_plastic', name='plug'):
    """Fixed half of a connector: shroud open at the front, with its pins."""
    way = V(way).normalized(); up = V(up).normalized(); s = up.cross(way).normalized(); up = way.cross(s); M = Matrix((s, up, way)).transposed(); t = .0014; c = V(c) + way * l / 2
    o = [boxes([(c + up * (h / 2 - t / 2), (w, t, l), M), (c - up * (h / 2 - t / 2), (w, t, l), M), (c + s * (w / 2 - t / 2), (t, h, l), M), (c - s * (w / 2 - t / 2), (t, h, l), M), (c - way * (l / 2 - .001), (w, h, .002), M), (c + up * (h / 2 + .001), (w * .3, .002, l * .5), M)], material)]
    o.append(boxes([(c + s * ((k - (pins - 1) / 2) * w * .72 / max(1, pins)) - way * .002, (.0028, .0009, l - .008), M) for k in range(pins)], 'brass')); return join(o, name)
def coilring(c, y0, y1, ri, ro, material='copper', turns=9, name='coil'):
    """A wound ring: its surface shows the layers of wire."""
    o = [(y0, ri), (y0, ro)]; d = (y1 - y0) / turns
    for k in range(turns): o += [(y0 + d * (k + .15), ro + d * .02), (y0 + d * (k + .5), ro + d * .32), (y0 + d * (k + .85), ro + d * .02)]
    return L(c, o + [(y1, ro), (y1, ri)], material, 48, True, name)
def bar(a, b, w, h, up=Z, material='cast_alu', bevel_=.002):
    a, b = V(a), V(b); t = (b - a).normalized(); s = V(up).cross(t).normalized(); u = t.cross(s) * -1; m = Matrix((s, t, s.cross(t))).transposed(); return box((a + b) / 2, (w, (b - a).length, h), material, bevel_, 1, rot=m)
def extr(outline, y0, y1, material, holes=(), bevel_=.0012, name='extr'):
    """Outline in the front view (x, z) made solid from y0 to y1."""
    return plate(outline, y1 - y0, (0, (y0 + y1) / 2, 0), X, Z, holes, material, bevel_, name)
def hull(circles, n=20):
    """Convex outline round circles (x, z, r)."""
    p = sorted((x + r * C(TAU * k / n), z + r * S(TAU * k / n)) for x, z, r in circles for k in range(n)); q = []
    for s in (p, p[::-1]):
        h = []
        for a in s:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (a[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (a[0] - h[-2][0]) <= 1e-12: h.pop()
            h.append(a)
        q += h[:-1]
    return q
def thin(o, t): mod(o, 'SOLIDIFY', thickness=t, offset=-1); return apply(o)
def armature(c, y0, y1, r, shaft_r, slots, com, shaft):
    """Armature of a d.c. motor: slotted iron, windings with end turns, commutator with its bars, shaft."""
    n = slots; o = []; ol = []
    for k in range(n):
        for f, q in ((-.40, 1), (-.13, 1), (-.13, .93), (-.20, .72), (.20, .72), (.13, .93), (.13, 1), (.40, 1)): a = TAU * (k + .5 + f) / n; ol.append((c[0] + r * q * C(a), c[1] + r * q * S(a)))
    o.append(loft([[V((x, y, z)) for x, z in ol] for y in (y0, y1)], 'steel_dark'))
    o.append(boxes([(pol(c, r * .84, TAU * (k + .5) / n, (y0 + y1) / 2), (r * .18, y1 - y0 + .004, r * 1.75 / n), ry(TAU * (k + .5) / n)) for k in range(n)], 'copper'))
    for a, b in ((y0, -1), (y1, 1)):          # end turns: crossing hoops
        for k in range(n): t = TAU * (k + .5) / n; o.append(tube(smooth_path([pol(c, r * .86, t, a), pol(c, r * .80, t + .35, a + b * r * .22), pol(c, r * .62, t + .9, a + b * r * .30), pol(c, r * .45, t + 1.5, a + b * r * .12)], 4), r * .085, 'copper', 6))
        o.append(L(c, [(a, r * .36), (a, r * .72), (a + b * r * .2, r * .66), (a + b * r * .24, r * .36)], 'copper', 32, True))
    y2, y3, rc = com; m = max(16, n); o.append(L(c, [(y2, shaft_r), (y2, rc * .93), (y3, rc * .93), (y3, shaft_r)], 'black_plastic', 32, True)); g = .82
    o.append(loft([[pol(c, rc * e, TAU * (k + q) / m, y) for k in range(m) for q, e in ((0, .92), ((1 - g) / 2, 1), ((1 + g) / 2, 1), (.999, .92))] for y in (y2, y3)], 'copper'))
    o.append(boxes([(pol(c, rc * 1.03, TAU * (k + .5) / m, y2 + .0012), (rc * .16, .0024, rc * 2.6 / m), ry(TAU * (k + .5) / m)) for k in range(m)], 'copper'))
    o.append(L(c, [(shaft[0], 0), (shaft[0], shaft_r - .0004), (shaft[0] + .0004, shaft_r), (shaft[1] - .0004, shaft_r), (shaft[1], shaft_r - .0004), (shaft[1], 0)], 'steel', 20)); return o

# ================================================================== radiator
RY = RADIATOR_Y; CW, CD = .648, .025; CZ = (.262, .582)                              # core 25.5 x 12.6 x 1 in
def radiator():
    n = 61; px = CW / n; tubes = [((-CW / 2 + px * (k + .5), RY, sum(CZ) / 2), (.0021, CD - .003, CZ[1] - CZ[0] + .006)) for k in range(n)]
    part('co_rad_core', boxes(tubes, 'cast_alu'), ribbon([((-CW / 2 + px * (k + .5) + .0011, RY - CD / 2, CZ[0] + .001), Z, CZ[1] - CZ[0] - .002, X, px - .0022, Y, CD, .0032) for k in range(n - 1)], 'cast_alu'),
         *[box((0, RY, z), (CW + .024, .040, .0030), 'cast_alu', .001) for z in (CZ[0] - .0015, CZ[1] + .0015)],
         *[box((0, RY + s * .0195, z), (CW + .024, .0016, .010), 'cast_alu', .0006) for z in (CZ[0] - .006, CZ[1] + .006) for s in (-1, 1)],
         boxes([((-.327 + .0112 * k, RY + s * .0188, z), (.0065, .0034, .0024)) for k in range(59) for s in (-1, 1) for z in (CZ[0] - .0105, CZ[1] + .0105)], 'cast_alu'))
    for sd, s in (('l', 1), ('r', -1)):
        x = s * .3305; o = [box((x, RY, .422), (.0025, .040, .372), 'black_paint', .001)] + [box((x - s * .0055, RY + q * .0195, .422), (.011, .0018, .350), 'black_paint', .0008) for q in (-1, 1)]
        for z in (() if NB else (.560, .300)): o += [plate(rrect(.034, .036, .006, cx=x + s * .016, cy=z), .003, (0, RY - .016, 0), X, Z, [(x + s * .020, z, .0045)], 'black_paint'), bolt((x + s * .020, RY - .0145, z), Y, .008, .026)]
        part('co_rad_side_' + sd, *o)
    def tank(z, up):          # smooth half-round moulding, hollow and open towards the core
        g = 1 if up else -1; H = .0375; W = .0370
        def sec(x, k, t=0):
            w = (W / 2 - t) * (.45 + .55 * k); h = (H - t) * (.35 + .65 * k); return [V((x, RY - w, z - g * (.004 if t else 0)))] + [V((x, RY - w * C(q), z + g * (h - w * .92 + w * .92 * S(q)))) for q in [math.pi * j / 14 for j in range(15)]] + [V((x, RY + w, z - g * (.004 if t else 0)))]
        o = loft([sec(x, k) for x, k in ((-.336, .30), (-.3345, .62), (-.330, .86), (-.322, 1), (.322, 1), (.330, .86), (.3345, .62), (.336, .30))], 'black_plastic_gloss')
        return o, loft([sec(x, k, .0026) for x, k in ((-.3315, .60), (-.327, .86), (-.320, 1), (.320, 1), (.327, .86), (.3315, .60))], 'black_plastic_gloss')
    def neck(x, z):          # the branch stands out of the tank as wide as the tank itself, then steps down to the hose neck
        return lathe([(.010, .0128), (.010, .0190), (.030, .0190), (.036, .0172), (.040, .0158), (.0560, .0158), (.0575, .0172), (.0605, .0172), (.0620, .0150), (.0620, .0128)], (x, RY, z), Y, 28, 'black_plastic_gloss', closed=True)
    def foot(z, g): return [box((0, RY + s * .0192, z + g * .0030), (.668, .0030, .006), 'black_plastic_gloss', .0008) for s in (-1, 1)] + [boxes([((s * (.3375), RY, z + g * .010), (.003, .034, .020))], 'black_plastic') for s in (-1, 1)]
    P_ = 'black_plastic_gloss'; zt = CZ[1] + .003; body_, void = tank(zt, True); ix, iz = -.220, zt + .0175; cx = 0 if NB else -.122          # cap in the middle from 1999 on (photos of two 1999 cars)
    cut(body_, [void, cyl((ix, RY, iz), (ix, RY + .03, iz), .0128, P_, 28), cyl((cx, RY, zt + .016), (cx, RY, zt + .060), .0145, P_, 28)])
    o = [body_, neck(ix, iz), *foot(zt, 1), lathe([(-.0045, .0145), (-.0045, .0215), (.002, .0205), (.005, .0180), (.012, .0175), (.012, .021), (.0145, .021), (.0145, .0145)], (cx, RY, zt + .035), Z, 36, P_, closed=True), tube([(cx - .016, RY, zt + .042), (cx - .032, RY, zt + .042)], .0036, P_, 12, wall=.001)]
    for x in (-.2815, -.0515, .0515, .2815):          # forked brackets behind the tank; the fan shrouds are bolted between their two prongs
        o += [box((x + s * .0105, RY + .0275, zt + .0205), (.0026, .021, .026), 'black_plastic', .0008, rot=rotm('X', -12)) for s in (-1, 1)] + [box((x, RY + .0262, zt + .0140), (.022, .018, .0030), 'black_plastic', .0008), box((x, RY + .0215, zt + .0235), (.022, .0026, .018), 'black_plastic', .0008)]
    lb = lambda x, w, h, m, n, q=1.03: label((x, RY - (W2 := .0185) * C(q) * 1.012, zt + .0375 - W2 * .92 + W2 * .92 * S(q) + .0003), X, (0, S(q), C(q)), w, h, m, n)
    if not NB: o += [lb(.190, .052, .015, 'wire_Y', 3), lb(.088, .060, .017, 'label_white', 4)]          # from 1999 on they stick on the throat of the left fan frame
    part('co_rad_tank_top', *o)
    zb = CZ[0] - .003; ox, oz = .262, zb - .0175; body_, void = tank(zb, False); cut(body_, [void, cyl((ox, RY, oz), (ox, RY + .03, oz), .0128, P_, 28), cyl((0, RY, zb - .045), (0, RY, zb - .020), .0060, P_, 20)]); o = [body_, neck(ox, oz), *foot(zb, -1)]
    o += [cyl((x, RY, zb - .045), (x, RY, zb - .0355), .008, 'black_plastic', 20, bevel=.002) for x in (-.27, .30)]; o.append(lathe([(-.0365, .0060), (-.0365, .0098), (-.0300, .0110), (-.0240, .0110), (-.0240, .0060)], (0, RY, zb), Z, 28, 'black_plastic', closed=True)); part('co_rad_tank_bottom', *o)
    foam_t = box((0, RY - .0275, zt + .0230), (.632, .0160, .0150), 'rubber' if NB else 'gasket', .003, 2)
    if NB: foam_b = box((0, RY - .0235, zb - .0200), (.632, .0080, .0200), 'rubber', .003, 2)
    else:          # lies under the tank and goes round the plug in front (photo from below)
        fx = [-.245 + .520 * i / 52 for i in range(53)]; ft = lambda x: min(1, max(0, (.135 - abs(x)) / .105)); fy = lambda x: RY - .0265 * ft(x) ** 2 * (3 - 2 * ft(x)); q = round_poly([(-.0130, -.0440), (.0130, -.0440), (.0130, -.0300), (-.0130, -.0300)], .0035, 4)
        foam_b = loft([[V((x, fy(x) + a, zb + b)) for a, b in q] for x in fx], 'gasket')
    part('co_rad_foam', foam_t, foam_b)
    part('co_rad_feet', *[lathe([(0, .0085), (0, .016), (.003, .0185), (.012, .0185), (.012, .0085)], (x, RY, zb - .047), Z, 28, 'rubber', closed=True) for x in (-.27, .30)])
    d = V((0, RY, zb - .0365)); head = lathe([(-.0062, 0), (-.0062, .0088), (-.0048, .0092), (-.0048, .0104), (-.0062, .0108), (-.0055, .0117), (0, .0117), (0, 0)], d, Z, 36, 'black_plastic'); cut(head, [box(d - V((0, 0, .0062)), (.0110, .0018, .0050), 'black_plastic', 0), box(d - V((0, 0, .0062)), (.0018, .0110, .0050), 'black_plastic', 0)])
    part('co_rad_drain', head, cyl(d - V((0, 0, .0002)), d + V((0, 0, .0150)), .0057, 'black_plastic', 18), ring(d + V((0, 0, .0006)), Z, .0088, .006, .0020, 'rubber', 24, .0006))
    c = V((cx, RY, zt + .0482)); ears = [(.0215 + .0065 * abs(C(TAU * a / 48)) ** 14, TAU * a / 48) for a in range(48)]
    part('co_rad_cap', loft([[c + V((r * k * C(t), r * k * S(t), h)) for r, t in ears] for k, h in ((.96, -.004), (1, -.003), (1, .0045), (.95, .006), (.6, .0066))], 'zinc'), lathe([(-.0045, 0), (-.0045, .011), (-.018, .011), (-.018, .0125), (-.0205, .0125), (-.0205, 0)], c, Z, 28, 'brass'), ring(c - V((0, 0, .019)), Z, .0138, .006, .003, 'rubber', 28),
         lathe([(0, 0), (0, .0165), (.0007, .0165), (.0007, 0)], c + V((0, 0, .0062)), Z, 32, 'wire_Y'), text('CAUTION HOT', c + V((0, 0, .0070)), .0032, X, Y, .0002, 'black_plastic'))
    part('co_rad_cap_spring', spring(c + V((0, 0, -.017)), c + V((0, 0, -.0045)), .0088, .0014, 4.5, 'steel', 8))
    return zt, zb, V((ix, RY + .062, iz)), V((ox, RY + .062, oz)), V((cx - .032, RY, zt + .042))
_at[0] = TILT; ZT, ZB, RAD_IN, RAD_OUT, CAP_SPIGOT = radiator(); RAD_IN, RAD_OUT = TILT @ RAD_IN, TILT @ RAD_OUT

# ================================================================== fans
FAN_AT = {}
def fan_unit(sd, cx, additional):
    cz = .424; hw, hh = .1640, .1690; y0 = RY + CD / 2 + .0080; yr = y0 + .044; R = .1585; ym = y0 + .056; FAN_AT[sd] = (cx, cz); cc = (cx, cz); MP = 'zinc_yellow' if NB and sd == 'l' else 'black_paint'          # shroud: front rim on the core, round throat behind it
    n = 72; ang = [TAU * k / n for k in range(n)]
    def on(a, w, h, y, r=.03):
        c, s = C(a), S(a); m = min(w / max(1e-9, abs(c)), h / max(1e-9, abs(s))); x, z = m * c, m * s; ex, ez = abs(x) - w + r, abs(z) - h + r
        if ex > 0 and ez > 0: k = r / math.hypot(ex, ez) if math.hypot(ex, ez) > r else 1; x, z = math.copysign(w - r + ex * k, x), math.copysign(h - r + ez * k, z)
        return V((cx + x, y, cz + z))
    circ = lambda r, y: [V((cx + r * C(a), y, cz + r * S(a))) for a in ang]
    rows = [[on(a, hw, hh, y0) for a in ang], [on(a, hw, hh, y0 + .010) for a in ang], [on(a, hw - .0015, hh - .0015, y0 + .0125) for a in ang], circ(R + .0035, y0 + .022), circ(R + .0035, yr - .001), circ(R + .0025, yr), circ(R, yr), circ(R, y0 + .0205), [on(a, hw - .0024, hh - .0024, y0 + .0105) for a in ang], [on(a, hw - .0024, hh - .0024, y0) for a in ang]]
    sh = loft(rows, 'black_plastic', closed=True); hx, hz = (.262, ZB - .017) if sd == 'l' else (-.220, ZT + .019); cut(sh, cyl((hx, RY, hz), (hx, RY + .2, hz), .0245, 'black_plastic', 32)); o = [sh]          # room for the hose
    for k in range(4):          # arms to the motor
        a = math.radians(45 + 90 * k); q0, q1 = pol(cc, .040, a, ym - .005), pol(cc, R + .0025, a, ym - .008); o += [bar(q0, q1, .014, .008, Y, 'black_plastic', .0015), bar(q0 + V((0, .005, 0)), q1 + V((0, .003, 0)), .003, .008, Y, 'black_plastic', .0008)]
    o.append(L(cc, [(ym - .010, .0400), (ym - .010, .0520), (ym + .001, .0520), (ym + .001, .0400)], 'black_plastic', 48, True))
    for s in (-1, 1): o.append(join([box((cx + s * .1150, y0 + .006, cz + hh + .008), (.020, .0035, .030), 'black_plastic', .001), bolt((cx + s * .1150, y0 + .008, cz + hh + .016), Y, .006, .014)]))
    o += [box((cx + s * .12, y0 + .006, cz - hh - .003), (.018, .004, .012), 'black_plastic', .001) for s in (-1, 1)]
    def onthroat(x, w, h, m, n, ink='black_plastic'): a = math.acos((x - cx) / (R + .0037)); q = pol(cc, R + .0037, a, y0 + .0335); return label(q, (S(a), 0, -C(a)), (0, 1, 0), w, h, m, n, ink)
    o += [onthroat(cx - .030, .034, .019, 'label_white', 4), onthroat(cx + .006, .034, .013, 'wire_R', 2, 'label_white')] if additional else [onthroat(cx - .030, .032, .019, 'label_white', 4), onthroat(cx + .018, .055, .013, 'wire_Y', 2)]
    part('co_shroud_' + sd, *o); blades = []; nb = 7 if additional else 5; hubr = .036; yf = ym - .032; span = TAU / nb * .72
    for k in range(nb):
        g = []
        for i in range(9):
            f = i / 8; r = hubr - .002 + (R - .0045 - hubr) * f; tw = math.radians(38 - 16 * f); ch = min(r * span, .042 + (.050 if nb == 5 else .028) * f); a0 = TAU * k / nb + .30 * f * f
            g.append([pol(cc, r, a0 + t * ch * C(tw) / r, yf + t * ch * S(tw) * .8 + .004 * (1 - 4 * t * t)) for t in [j / 6 - .5 for j in range(7)]])
        blades.append(thin(sheet(g, 0, 'black_plastic', subdiv=1), .0022))
    blades += [L(cc, [(yf - .016, .0032), (yf - .016, hubr - .008), (yf - .013, hubr - .002), (yf - .010, hubr), (yf + .013, hubr), (yf + .013, hubr - .0025), (yf - .0105, hubr - .0035), (yf - .0135, hubr - .009), (yf - .0135, .008), (yf + .008, .008), (yf + .008, .0032)], 'black_plastic', 48, True)]
    blades.append(boxes([(pol(cc, .021, TAU * k / 6, yf - .003), (.025, .018, .0018), ry(TAU * k / 6)) for k in range(6)], 'black_plastic')); part('co_fan_' + sd, *blades)
    part('co_fan_nut_' + sd, nut((cx, yf - .016, cz), (0, -1, 0), .005, 'zinc'))
    my = ym - .010; can = L(cc, [(my + .0056, .0385), (my + .046, .0385), (my + .050, .0350), (my + .050, .016), (my + .057, .014), (my + .057, 0), (my + .0555, 0), (my + .0555, .0125), (my + .0485, .0145), (my + .0485, .0335), (my + .045, .0368), (my + .0056, .0368)], MP, 56, True)
    o = [can, L(cc, [(my + .0455, .0384), (my + .0455, .0402), (my + .047, .0402), (my + .047, .0384)], MP, 56, True)]
    ec = [L(cc, [(my, .0045), (my, .0350), (my + .003, .0385), (my + .0055, .0385), (my + .0055, .0368), (my + .004, .0368), (my + .0015, .0335), (my + .0015, .0045)], MP, 56, True)]          # the end plate on the fan's side carries the three lugs
    for a in (math.radians(q) for q in ((30, 150, 270) if NB and sd == 'l' else (90, 210, 330))): ec += [boxes([(pol(cc, .0425, a, my - .0009), (.020, .0018, .016), ry(a))], MP), bolt(pol(cc, .046, a, my + .0002), Y, .005, .012, 'zinc')]
    w = [(cx, my + .040, cz + .038), (cx + .006, my + .044, cz + .056), (cx + .014, my + .030, cz + .100), (cx + .022, my + .004, cz + .135), (cx + .024, my - .004, cz + .150)]
    if sd == 'l':          # the plug of the main fan stands upright on the shroud's corner, behind the tank
        w = [(cx, my + .040, cz + .038), (cx + .006, my + .044, cz + .056), (cx + .030, my + .034, cz + .092), (cx + .062, my + .016, cz + .122), (.2505, y0 + .036, cz + .138), (.2515, y0 + .034, cz + .152)]; pl_ = plug((.2515, y0 + .034, cz + .150), Z, (0, 1, 0))
        o += [box((.2515, y0 + .0245, cz + .158), (.018, .0030, .036), 'black_plastic', .0008), box((.2515, y0 + .0170, cz + .1735), (.018, .0150, .0030), 'black_plastic', .0008)]
    elif YEAR < 1994:          # white plug lying on top of the shroud beside the hose, its lead goes over the edge behind (photos of 1990 cars)
        w = [(cx, my + .040, cz + .038), (cx + .006, my + .040, cz + .056), (cx + .028, my + .024, cz + .090), (cx + .046, my + .006, cz + .126), (cx + .056, my + .003, cz + .152), (cx + .056, my - .004, cz + .168), (cx + .048, y0 + .036, cz + .173), (cx + .038, y0 + .034, cz + .1712)]
        pl_ = plug((cx + .036, y0 + .034, cz + .1712), (-1, 0, 0), Z, material='white_plastic')
    else: pl_ = plug((cx + .024, my - .006, cz + .150), (0, .25, 1), (0, 1, -.25))
    part('co_fan_motorcap_' + sd, *ec); part('co_fan_motor_' + sd, *o, tube(smooth_path(w, 6), .0034, 'black_plastic', 10), pl_)
    hw_ = .62; part('co_fan_magnets_' + sd, *[loft([[pol(cc, r, a0 + hw_ * s * (j / 6 * 2 - 1), y) for r, s in ((.0366, 1), (.0295, -1)) for j in range(7)] for y in (my + .008, my + .040)], 'steel_dark') for a0 in (0, math.pi)])
    part('co_fan_armature_' + sd, *armature(cc, my + .010, my + .034, .0280, .0025, 12, (my + .037, my + .046, .011), (yf - .021, my + .055)))
    bs = [(a, ry(a)) for a in (math.pi / 2, -math.pi / 2)]; part('co_fan_brushes_' + sd, boxes([(pol(cc, .0165, a, my + .0415), (.010, .006, .006), m) for a, m in bs], 'steel_dark'), boxes([(pol(cc, .0245, a, my + .0415), (.020, .009, .009), m) for a, m in bs], 'brass'))
fan_unit('l', .1665, False); fan_unit('r', -.1665, True); _at[0] = None

# ================================================================== belt drive layout
CR = (*CRANK, PULLEY_R); CA = (*CRANK, PULLEY_R_ALT); WP = (*WATER_PUMP, WP_R); ALT_R = .0335; AC_R = .0603; PS_R = .0610; AC = (.1840, .3400); ALT_ARM = .0790 if B6 else .0880
_alt = lambda t: (ALT_PIVOT[0] + ALT_ARM * C(t), ALT_PIVOT[1] + ALT_ARM * S(t)); _ps = lambda z: (.1640, z)          # clear of the water inlet pipe at x .084 to .114
AL = _alt(solve(lambda t: belt_path([CA, WP, (*_alt(t), ALT_R)])[1], math.radians(60), math.radians(170), .885))          # belt 4PK885
PS = _ps(solve(lambda d: belt_path([CR, (*AC, AC_R), (*_ps(d), PS_R)])[1], .44, .62, .945))                              # belt 4PK945
def vbelt(P, y, name, w=.0118, h=.0085):          # plain V belt, its top flush with the pulleys' edge
    pts, ln = belt_path(P); pr = [(-w / 2, .0004), (w / 2, .0004), (w / 2 - .0002, -.0012), (w / 2 - .0030, -h), (-w / 2 + .0030, -h), (-w / 2 + .0002, -.0012)]; return loft([[V((x + (r + d_) * C(a), y + d, z + (r + d_) * S(a))) for d, d_ in pr] for x, z, r, a in pts], 'rubber', name, closed=True), ln
b1, l1 = (vbelt if ALT_BELT_V else belt)([CA, WP, (*AL, ALT_R)], ALT_BELT_Y, 'b1'); _at[0] = Matrix.Translation((0, EY, 0)); b2, l2 = belt([CR, (*AC, AC_R), (*PS, PS_R)], PS_BELT_Y, 'b2'); part('co_belt_alt', b1); part('co_belt_ps_ac', b2)
print('alternator', [round(v, 4) for v in AL], 'pump', [round(v, 4) for v in PS], 'belts', round(l1, 4), round(l2, 4))

# ================================================================== alternator
def alternator():          # written with its pulley at y -.037 and moved into the belt's plane; K: back to where block and head hold it
    AD = ALT_BELT_Y + .037; K = FEET - AD; _at[0] = Matrix.Translation((0, EY + AD, 0)); ALT_PIVOT = (*globals()['ALT_PIVOT'][:2], globals()['ALT_PIVOT'][2] - AD)
    c = AL; yb = ALT_BELT_Y - AD; w = .0075
    part('co_alt_pulley', L(c, [(yb - w - .002, .0135), (yb - w - .002, ALT_R - .001), (yb - w - .001, ALT_R + .0012), (yb - w + .0008, ALT_R + .0012), *([(yb + u_, ALT_R + v_) for u_, v_ in V_GROOVE] if ALT_BELT_V else vgroove(yb, ALT_R)), (yb + w - .0008, ALT_R + .0012), (yb + w, ALT_R + .0012), (yb + w, .022), (yb - .001, .020), (yb - .001, .0135), (yb + w + .006, .0135), (yb + w + .006, .0088), (yb - w + .002, .0088), (yb - w + .002, .0135)], 'zinc', 64, True))
    yn = yb - w + .002; part('co_alt_nut', nut((c[0], yn - .0012, c[1]), (0, -1, 0), .015, 'zinc'), ring((c[0], yn - .0006, c[1]), Y, .0125, .0088, .0014, 'steel', 32, .0003))
    F0, F1, S0, S1, B1 = -.016, .024, .024, .050, .093          # front cover, stator, end of the rear cover
    fc = L(c, [(F0 - .002, .0185), (F0 - .002, .0225), (F0, .0245), (F0 + .004, .030), (F0 + .006, .048), (F0 + .013, .0585), (F0 + .020, .0620), (F1 - .002, .0635), (F1, .0635), (F1, .0590), (F0 + .021, .0585), (F0 + .015, .0555), (F0 + .010, .0470), (F0 + .008, .0300), (F0 + .015, .0230), (F0 + .015, .0180), (F0 + .001, .0180)], 'cast_alu', 96, True)
    n = 18; cut(fc, boxes([(pol(c, .0385, TAU * k / n, F0 + .005), (.018, .020, .0062), ry(TAU * k / n)) for k in range(n)] + [(pol(c, .0610, TAU * (k + .5) / 24, F0 + .025), (.014, .013, .0085), ry(TAU * (k + .5) / 24)) for k in range(24)]))
    ap = math.atan2(ALT_PIVOT[1] - c[1], ALT_PIVOT[0] - c[0]); top = math.radians(78 if B6 else 95); lp = lambda y: V((ALT_PIVOT[0], y, ALT_PIVOT[1])); tp = lambda y: pol(c, .0755, top, y)
    ears = [lug(lp(F0 + .0005), lp(ALT_PIVOT[2] - .0003), .0125, .0050, 'cast_alu'), bar(pol(c, .046, ap, F0 + .0070), pol(c, ALT_ARM - .010, ap, F0 + .0070), .022, .0125, Y), lug(tp(F0 + .012), tp(F0 + .026), .0110, .0042, 'cast_alu'), bar(pol(c, .057, top, F0 + .019), pol(c, .067, top, F0 + .019), .020, .013, Y)]
    TB = [math.radians(q) for q in (40, 130, 205, 350)]; ears += [lug(pol(c, .0665, a, F0 + .020), pol(c, .0665, a, F1), .0062, .0026, 'cast_alu') for a in TB]; part('co_alt_cover_front', fc, *ears)
    part('co_alt_bearing_front', ballbearing(c, F0 + .001, .013, .0086, .0178, 9))
    part('co_alt_retainer', plate([(c[0] + r * C(a), c[1] + r * S(a)) for a in [TAU * k / 24 for k in range(24)] for r in [.0215 + .0055 * abs(C(2 * a)) ** 4]], .0014, (0, F0 + .0162, 0), X, Z, [(*c, .0125)], 'steel', .0004), *[bolt(pol(c, .0235, TAU * k / 4, F0 + .0168), Y, .004, .008, 'zinc', False) for k in range(4)])
    part('co_alt_bolts', *[bolt(pol(c, .0665, a, F0 + .020), (0, -1, 0), .005, .064, 'zinc', True) for a in TB])
    R0, R1 = .0215, .0525; o = [L(c, [(yb - w - .009, 0), (yb - w - .009, .0070), (yb - w - .008, .0074), (yb + w + .006, .0086), (F0 + .016, .0086), (F0 + .016, .0105), (R1 + .010, .0105), (R1 + .010, .0075), (B1 - .0025, .0075), (B1 - .002, .0070), (B1 - .002, 0)], 'steel', 32)]
    for s, y0, ph in ((1, R0, 0), (-1, R1, .5)):          # two iron halves with six claws each
        o.append(L(c, [(y0, .0105), (y0, .030), (y0 + s * .0075, .030), (y0 + s * .0075, .0105)], 'steel_dark', 36, True))
        for k in range(6):
            a = TAU * (k + ph) / 6; secs = []
            for d, ri, ro, hw in ((0, .026, .0300, .25), (.0002, .028, .0420, .30), (.0012, .031, .0448, .31), (.0050, .0345, .0455, .30), (.0085, .0385, .0455, .27), (.0200, .0400, .0455, .185), (.0290, .0425, .0455, .125), (.0300, .0432, .0450, .110)):
                secs.append([pol(c, ro, a + hw * (1 - 2 * j / 4), y0 + s * d) for j in range(5)] + [pol(c, ri, a - hw * (1 - 2 * j / 4), y0 + s * d) for j in range(5)])
            o.append(loft(secs, 'steel_dark'))
    part('co_alt_rotor', *o); part('co_alt_field', coilring(c, R0 + .0085, R1 - .0085, .0112, .0372, 'copper', 8), *[L(c, [(y, .0106), (y, .0385), (y + .0008, .0385), (y + .0008, .0106)], 'white_plastic', 40, True) for y in (R0 + .0077, R1 - .0085)])
    fb = []; rnd = [0, .3, -.2, .1, -.3, .2, 0, -.1, .25, -.15]
    for y, s, nb in ((R0 - .0005, -1, 10), (R1 + .0005, 1, 8)):
        fb.append(L(c, [(y, .0108), (y, .032), (y + s * .0012, .032), (y + s * .0012, .0108)], 'steel_dark', 48, True))
        for k in range(nb): a = TAU * (k + .25 * rnd[k]) / nb; fb.append(boxes([(pol(c, .0375, a, y + s * .0006), (.012, .0012, .014), ry(a)), (pol(c, .0375, a, y + s * .0055) + V((-S(a), 0, C(a))) * .0068, (.013, .0105, .0012), ry(a + .14))], 'steel_dark'))
    part('co_alt_fan', *fb); ys = R1 + .016; part('co_alt_sliprings', L(c, [(R1 + .011, .0077), (R1 + .011, .0125), (ys + .0145, .0125), (ys + .0145, .0077)], 'black_plastic', 32, True), *[L(c, [(ys + k, .0120), (ys + k, .0136), (ys + k + .0045, .0136), (ys + k + .0045, .0120)], 'copper', 40, True) for k in (0, .0075)])
    n = 36; ri, ro = .0465, .0635; ins = []          # stator: 36 slots
    for k in range(n):
        a = lambda f: TAU * (k + f) / n
        ins += [(ri, a(0)), (ri, a(.30)), (ri + .0011, a(.30)), (ri + .0020, a(.18)), (ri + .0105, a(.22)), (ri + .0105, a(.78)), (ri + .0020, a(.82)), (ri + .0011, a(.70)), (ri, a(.70))]
    m = len(ins); mk = lambda y: [pol(c, r, t, y) for r, t in ins] + [pol(c, ro, TAU * k / m, y) for k in range(m)]; vs = mk(S0 + .0005) + mk(S1 - .0005); fs = []
    for k in range(m): j = (k + 1) % m; fs += [(k, j, m + j, m + k), (2 * m + k, 3 * m + k, 3 * m + j, 2 * m + j), (k, 2 * m + k, 2 * m + j, j), (m + k, m + j, 3 * m + j, 3 * m + k)]
    st = new('st', vs, fs, 'steel_dark'); fix_normals(st); part('co_alt_stator', st, *[L(c, [(S0 + .002 + .0028 * k, ro - .0002), (S0 + .0022 + .0028 * k, ro + .0002), (S0 + .0036 + .0028 * k, ro + .0002), (S0 + .0038 + .0028 * k, ro - .0002)], 'steel_dark', 72, True) for k in range(8)])
    wd = [boxes([(pol(c, ri + .0062, TAU * (k + .5) / n, (S0 + S1) / 2), (.0078, S1 - S0 + .004, .0040), ry(TAU * (k + .5) / n)) for k in range(n)], 'copper')]
    for s, y0 in ((-1, S0), (1, S1)):
        for k in range(n):
            for lay in (0, 1): t0, t1 = TAU * (k + .5) / n, TAU * (k + 3.5) / n; r = ri + .0038 + .0045 * lay; wd.append(tube(smooth_path([pol(c, r, t0, y0), pol(c, r + .0006, t0 + (t1 - t0) * .22, y0 + s * (.0065 + .0012 * lay)), pol(c, r + .0010, (t0 + t1) / 2, y0 + s * (.0085 + .0015 * lay)), pol(c, r + .0006, t0 + (t1 - t0) * .78, y0 + s * (.0065 + .0012 * lay)), pol(c, r, t1, y0)], 3), .0016, 'copper', 5))
    wd += [tube(smooth_path([pol(c, ri + .009, a, S1 + .006), pol(c, ri + .006, a, S1 + .014), pol(c, ri + .002, a, S1 + .019)], 4), .0014, 'copper', 8) for a in (math.radians(q) for q in (150, 170, 190))]; part('co_alt_windings', *wd)
    rc = L(c, [(S1, .0590), (S1, .0635), (S1 + .002, .0635), (S1 + .012, .0632), (B1 - .010, .0610), (B1 - .003, .0560), (B1, .0500), (B1, .0190), (B1 + .003, .0165), (B1 + .003, 0), (B1 + .0005, 0), (B1 + .0005, .0125), (B1 - .010, .0125), (B1 - .010, .0165), (B1 - .003, .0190), (B1 - .003, .0490), (B1 - .006, .0540), (B1 - .013, .0580), (S1 + .012, .0595)], 'cast_alu', 96, True)
    n = 24; cut(rc, boxes([(pol(c, .0360, TAU * (k + .5) / 16, B1 - .001), (.018, .014, .0066), ry(TAU * (k + .5) / 16)) for k in range(16)] + [(pol(c, .0615, TAU * k / n, S1 + .020), (.014, .018, .0085), ry(TAU * k / n)) for k in range(n)]))
    part('co_alt_cover_rear', rc, *[lug(pol(c, .0665, a, S1), pol(c, .0665, a, S1 + .012), .0062, .0022, 'cast_alu') for a in TB], lug(lp(S1 + .010), lp(S1 + .026), .0125, .0050, 'cast_alu'), bar(pol(c, .057, ap, S1 + .018), pol(c, ALT_ARM - .010, ap, S1 + .018), .022, .014, Y)); part('co_alt_bearing_rear', ballbearing(c, B1 - .0095, .0095, .0076, .0123, 8))
    hs = math.radians(170); a0, a1 = hs - .80, hs + .80; n = 14; seg = lambda r, y: [pol(c, r, a0 + (a1 - a0) * j / n, y) for j in range(n + 1)]; rf = [loft([seg(.052, y) + seg(.0275, y)[::-1] for y in ya], 'mach_alu') for ya in ((S1 + .019, S1 + .0215), (S1 + .030, S1 + .0325))]
    rf.append(boxes([(pol(c, .0435, a, S1 + .0352), (.017, .0056, .0010), ry(a)) for a in [a0 + (a1 - a0) * (j + .5) / 22 for j in range(22)]], 'mach_alu')); part('co_alt_rectifier', *rf, loft([seg(.0535, y) + seg(.050, y)[::-1] for y in (S1 + .0215, S1 + .030)], 'black_plastic')); di = []
    for j in range(3):
        a = a0 + (a1 - a0) * (j + .5) / 3
        for y, r in ((S1 + .0215, .0420), (S1 + .0255, .0335)): q = pol(c, r, a, y); di += [cyl(q, q + V((0, .0028, 0)), .0042, 'steel_dark', 20, bevel=.0006), cyl(q + V((0, .0028, 0)), q + V((0, .0045, 0)), .0008, 'copper', 8)]
        di.append(box(pol(c, .0300, a + .2, S1 + .0262), (.004, .006, .004), 'black_plastic', .0006))
    part('co_alt_diodes', *di); bh = math.radians(-12); M = ry(bh); at = lambda r, y, t=0: pol(c, r, bh, y) + V((-S(bh), 0, C(bh))) * t
    o = [box(at(.036, ys + .006), (.024, .021, .013), 'black_plastic', .001, rot=M), box(at(.046, ys + .0085), (.012, .022, .040), 'black_plastic', .0015, rot=M), box(at(.0530, ys + .0085), (.0026, .018, .034), 'mach_alu', .0005, rot=M), boxes([(at(.0445, ys + .0200, t), (.006, .001, .003), M) for t in (-.014, -.007, 0, .007, .014)], 'copper')]; part('co_alt_brushholder' if NB else 'co_alt_regulator', *(o[:2] if NB else o))
    part('co_alt_brushes', *[box(at(.0225, ys + k + .00225), (.0180, .0040, .0060), 'steel_dark', .0005, rot=M) for k in (0, .0075)], *[spring(at(.0318, ys + k + .00225), at(.044, ys + k + .00225), .0020, .0005, 7, 'steel', 6) for k in (0, .0075)])
    q = pol(c, .0445, math.radians(128), B1 - .001); t = pol(c, .050, math.radians(-12), B1 - .002)
    part('co_alt_terminals', cyl(q, q + V((0, .005, 0)), .0090, 'black_plastic', 24, bevel=.001), cyl(q, q + V((0, .021, 0)), .0030, 'brass', 16), nut(q + V((0, .009, 0)), Y, .006, 'zinc'), lathe([(0, .0105), (.012, .0095), (.016, .006), (.022, .0045), (.022, .0035), (.015, .0045), (.011, .008), (0, .0092)], q + V((0, .0045, 0)), Y, 24, 'rubber', closed=True), plug(t, Y, X, .020, .012, .018, 2, 'black_plastic'))
    part('co_alt_bolt_lower', bolt(lp(S1 + .026), Y, .010, .102), nut(lp(F0 + .0005), (0, -1, 0), .010)); ys_ = F0 + .009; u = tp(ys_); e = V((-.137, ys_, .5400)); d = (e - u).normalized(); nrm = V((-d.z, 0, d.x)); wv = lambda s, t: ((u + d * s + nrm * t).x, (u + d * s + nrm * t).z); ln = (e - u).length
    slot = [wv(-.012, .0042), wv(-.0135, 0), wv(-.012, -.0042), wv(.030, -.0042), wv(.0315, 0), wv(.030, .0042)]; ol = round_poly([wv(-.024, .0125), wv(-.024, -.0125), wv(.040, -.0125), wv(ln - .004, -.011), wv(ln + .012, -.009), wv(ln + .012, .009), wv(ln - .004, .011), wv(.040, .0125)], [.006, .006, 0, 0, .006, .006, 0, 0])
    part('co_alt_strap', cut(extr(ol, ys_ - .003, ys_ + .003, 'zinc_yellow', (), .0008), [extr(slot, ys_ - .009, ys_ + .009, 'zinc_yellow', (), 0), cyl((e.x, ys_ - .009, e.z), (e.x, ys_ + .009, e.z), .0045, 'zinc_yellow', 20)]), bolt(e + V((0, -.003, 0)), (0, -1, 0), .008, .018), bar(e + V((0, .003, 0)), V((-.137, .046 + K, .540)), .005, .020, Z, 'zinc_yellow', .001), bar(V((-.1395, .0435 + K, .528)), V((-.0820, .0435 + K, .528)), .005, .020, Z, 'zinc_yellow', .001), box((-.0828, .0520 + K, .528), (.0035, .020, .024), 'zinc_yellow', .0008), bolt((-.0846, .0545 + K, .528), (-1, 0, 0), .008, .024)); tab = u - d * .030; B = basis(d, Y)
    part('co_alt_adjuster', bolt(u + V((0, -.0055, 0)), (0, -1, 0), .008, .024), box(u + V((0, -.004, 0)), (.014, .0025, .014), 'zinc_yellow', .0006, rot=B), box(u - d * .018 + V((0, -.004, 0)), (.026, .0025, .014), 'zinc_yellow', .0006, rot=B), box(tab, (.003, .012, .018), 'zinc_yellow', .0006, rot=B), bolt(tab - d * .0015, -d, .006, .024))
alternator(); _at[0] = Matrix.Translation((0, EY, 0))
# ================================================================== starter: direct drive, 0.95 kW, on the intake side, pinion towards the rear
def starter():
    c = STARTER; F = F_PLATE; YA, YB, YC = .216, .252, .346; YR = .0375; seg = 56
    o = [L(c, [(YB, YR), (YB, YR - .0035), (YC, YR - .0035), (YC, YR)], 'black_paint', seg, True)]; o += [cyl(pol(c, YR - .001, a, .300), pol(c, YR + .0022, a, .300), .0055, 'steel', 18) for a in [math.pi / 4 + math.pi / 2 * k for k in range(4)]]; part('co_st_yoke', *o)
    po, fc = [], []
    for k in range(4):          # four iron poles, each with its field coil
        a = math.pi / 4 + math.pi / 2 * k; hw = .36; arc = lambda r, w, y, n=6: [pol(c, r, a + w * (1 - 2 * j / n), y) for j in range(n + 1)]
        po += [loft([arc(YR - .0036, .24, y) + arc(.0290, .26, y)[::-1] for y in (.264, .336)], 'steel_dark'), loft([arc(.0291, hw + .20, y) + arc(.0266, hw + .20, y)[::-1] for y in (.262, .338)], 'steel_dark')]
        for r in (.0312, .0328): fc.append(tube([pol(c, r, a + s * u, y) for s, u, y in ((1, .36, .262), (1, .36, .338), (1, .20, .3425), (-1, .20, .3425), (-1, .36, .338), (-1, .36, .262), (-1, .20, .2575), (1, .20, .2575))], .0013, 'copper', 8, closed=True))
        fc.append(tube(smooth_path([pol(c, .0305, a + .22, .2575), pol(c, .0288, a + .8, .2560), pol(c, .0305, a + math.pi / 2 - .22, .2575)], 5), .0012, 'copper', 8))
    part('co_st_poles', *po); part('co_st_field', *fc); part('co_st_armature', *armature(c, .268, .332, .0258, .0055, 21, (.2305, .2495, .0165), (YA + .003, .4640)), L(c, [(.3405, .0052), (.3405, .0068), (.372, .0068), (.372, .0052)], 'steel', 20, True))
    rc = [L(c, [(YA, 0), (YA, .0110), (YA + .003, .0140), (YA + .004, .0300), (YA + .008, .0365), (YA + .012, YR), (YB, YR), (YB, YR - .0018), (YA + .013, YR - .0018), (YA + .009, .0350), (YA + .0058, .0290), (YA + .0055, .0125), (YA + .013, .0095), (YA + .013, .0062), (YA + .0015, .0062), (YA + .0015, 0)], 'black_paint', seg)]
    ta = [math.radians(q) for q in (0, 180)]; part('co_st_cover', *rc); part('co_st_bolts', *[bolt(pol(c, .0330, a, YA + .0075), (0, -1, 0), .005, .135, 'zinc') for a in ta], *[bolt(pol(c, .020, a, YA + .0035), (0, -1, 0), .004, .006, 'zinc', False) for a in (.9, .9 + math.pi)])
    part('co_st_bushes', L(c, [(YA + .0025, .0056), (YA + .0025, .0064), (YA + .013, .0064), (YA + .013, .0056)], 'brass', 28, True), L(c, [(.4500, .0056), (.4500, .0070), (.4625, .0070), (.4625, .0056)], 'brass', 28, True))
    yb = .2400; bp = [L(c, [(.2495, .0185), (.2495, .0330), (.2508, .0330), (.2508, .0185)], 'zinc', 48, True)]; br, sp = [], []
    for k in range(4): a = math.pi / 2 * k + math.pi / 4; t = V((-S(a), 0, C(a))); bp.append(boxes([(pol(c, .0262, a, yb) + t * s * .0062, (.0125, .0170, .0012), ry(a)) for s in (-1, 1)] + [(pol(c, .0262, a, yb + .0095), (.0125, .0024, .0136), ry(a))], 'zinc' if k % 2 else 'black_plastic')); br.append(box(pol(c, .0248, a, yb), (.0168, .0130, .0108), 'steel_dark', .0005, rot=ry(a))); br.append(tube(smooth_path([pol(c, .031, a, yb), pol(c, .0335, a + .12, yb + .003), pol(c, .0335, a + .35, yb + .007), pol(c, .031, a + .5, yb + .0115)], 4), .0011, 'copper', 6)); sp.append(spring(pol(c, .0333, a, yb), pol(c, .0352, a, yb), .0040, .0008, 3, 'steel', 6))
    part('co_st_brushholder', *bp); part('co_st_brushes', *br); part('co_st_brush_springs', *sp)
    sa = math.radians(98); sc = pol(c, .0642, sa); sc = (sc.x, sc.z); e1 = (BELL_BOLTS_BLOCK[2][0], BELL_BOLTS_BLOCK[2][1]); e2 = (c[0] - .037, c[1] - .037)          # drive housing: flange on the end plate, open nose round the pinion
    fl = extr(hull([(*c, .0355), (*e1, .0125), (*e2, .0125)]), F - .012, F - .0002, 'cast_alu', [(*c, .0300), (*e1, .0052), (*e2, .0052)], .0015); mouth = math.atan2(CRANK[1] - c[1], CRANK[0] - c[0])
    cone = L(c, [(YC, .0330), (YC, YR), (YC + .006, YR), (YC + .012, .0365), (F - .010, .0350), (F - .010, .0302), (YC + .014, .0325)], 'cast_alu', seg, True)
    # flat on the side of the block, whose rear flange stands there, closed by a wall
    fa = math.atan2(-.777, .629); fy = .3735; tool = lambda: box(pol(c, .0267 + .020, fa, (fy + F + .010) / 2), (.040, F + .010 - fy, .090), 'cast_alu', 0, rot=ry(fa)); cut(cone, tool()); cut(fl, tool()); h_ = math.acos(.0254 / .0368)
    seg_ = [pol(c, .0368, fa - h_ + 2 * h_ * j / 12) for j in range(13)]; wall = [box(pol(c, .0256, fa, (fy + F) / 2 - .0002), (.0018, F - fy, .0500), 'cast_alu', .0003, rot=ry(fa)), extr([(p.x, p.z) for p in seg_], fy - .0020, fy - .0002, 'cast_alu', (), .0003)]
    ho = [cone, fl, *wall]; nose = L(c, [(F - .002, .0285), (F - .002, .0318), (F + .010, .0310), (F + .024, .0215), (F + .028, .0130), (F + .042, .0110), (F + .042, .0), (F + .0405, .0), (F + .0405, .0070), (F + .026, .0070), (F + .026, .0100), (F + .021, .0190), (F + .008, .0280)], 'cast_alu', seg, True)
    cut(nose, box(pol(c, .022, mouth, F + .012), (.032, .026, .060), 'cast_alu', 0, rot=ry(mouth))); ho.append(nose); ho += [bar(pol(c, .036, a, YC + .008), pol(c, .036, a, F - .010), .004, .006, (C(a), 0, S(a)), 'cast_alu', .001) for a in [TAU * k / 10 for k in range(10)] if abs((a - sa + math.pi) % TAU - math.pi) > .5 and abs((a - fa + math.pi) % TAU - math.pi) > .85]
    ho += [L(sc, [(YC + .004, .0215), (YC + .004, .0265), (YC + .012, .0265), (YC + .018, .0200), (YC + .036, .0170), (YC + .040, .0), (YC + .037, 0), (YC + .034, .0140), (YC + .016, .0170), (YC + .010, .0215)], 'cast_alu', 40, True), *[bar(pol(c, .035, sa + s, YC + .020), pol(c, .054, sa + s * .42, YC + .020), .006, .026, Y, 'cast_alu') for s in (-.42, .42)]]; part('co_st_housing', *ho)
    # solenoid
    q = (YC - .062, YC + .004); r = .0255; part('co_st_sol_case', L(sc, [(q[0], .0225), (q[0], r - .001), (q[0] + .001, r), (q[1], r), (q[1], .0080), (q[1] - .003, .0080), (q[1] - .003, r - .0022), (q[0], r - .0022)], 'zinc', 48, True), *[bolt(pol(sc, .0195, a, q[1] - .001), Y, .005, .006, 'zinc', False) for a in (sa + 1.57, sa - 1.57)])
    part('co_st_sol_coils', L(sc, [(q[0] + .014, .0088), (q[0] + .014, .0098), (q[1] - .005, .0098), (q[1] - .005, .0088)], 'black_plastic', 36, True), coilring(sc, q[0] + .016, q[1] - .006, .0099, .0152, 'copper', 10), coilring(sc, q[0] + .0165, q[1] - .0065, .0162, .0205, 'copper', 13))
    part('co_st_plunger', L(sc, [(q[0] + .030, 0), (q[0] + .030, .0035), (q[0] + .034, .0080), (q[1] + .012, .0080), (q[1] + .012, .0045), (q[1] + .018, .0045), (q[1] + .018, .0070), (q[1] + .021, .0070), (q[1] + .021, 0)], 'steel', 32)); part('co_st_sol_spring', spring((sc[0], q[1] - .002, sc[1]), (sc[0], q[1] + .0115, sc[1]), .0098, .0013, 4, 'steel', 8))
    t1, t2 = pol(sc, .0145, math.radians(150), q[0] - .008), pol(sc, .0145, math.radians(-30), q[0] - .008); part('co_st_contact', L(sc, [(q[0] + .0105, .0025), (q[0] + .0105, .0175), (q[0] + .0125, .0175), (q[0] + .0125, .0025)], 'copper', 36, True), cyl((sc[0], q[0] + .008, sc[1]), (sc[0], q[0] + .0245, sc[1]), .0025, 'steel', 14), spring((sc[0], q[0] + .001, sc[1]), (sc[0], q[0] + .0100, sc[1]), .0045, .0008, 5, 'steel', 6))
    cap = L(sc, [(q[0] - .008, 0), (q[0] - .008, .0190), (q[0] - .005, .0225), (q[0] + .002, .0232), (q[0] + .002, .0195), (q[0] - .003, .0185), (q[0] - .004, 0)], 'black_plastic', 40); part('co_st_sol_cap', cap, *[join([cyl(t, t + V((0, -.014, 0)), .0040, 'copper', 16), cyl(t, t + V((0, .0145, 0)), .0050, 'copper', 16), nut(t + V((0, -.003, 0)), (0, -1, 0), .008, 'zinc')]) for t in (t1, t2)], boxes([(pol(sc, .0150, math.radians(60), q[0] - .013), (.0008, .011, .0065), ry(math.radians(60)))], 'brass'))
    part('co_st_motor_lead', tube(smooth_path([t2 + V((0, -.004, 0)), t2 + V((.004, -.010, -.010)), pol(c, YR + .004, sa - .55, .262), pol(c, YR - .002, sa - .55, .2555)], 8), .0035, 'copper', 10), ring(t2 + V((0, -.0025, 0)), Y, .0075, .0041, .0018, 'copper', 20, .0003), ring(pol(c, YR - .001, sa - .55, .2570), (C(sa - .55), 0, S(sa - .55)), .0058, .0035, .004, 'rubber', 18))
    y0 = .3840; part('co_st_clutch', L(c, [(y0 - .004, .0070), (y0 - .004, .0145), (y0 - .001, .0145), (y0 - .001, .0110), (y0 + .004, .0110), (y0 + .004, .0145), (y0 + .007, .0145), (y0 + .008, .0225), (y0 + .010, .0235), (y0 + .024, .0235), (y0 + .026, .0220), (y0 + .026, .0070)], 'steel', 44, True))
    part('co_st_rollers', *[cyl(pol(c, .0170, TAU * k / 5, y0 + .0275), pol(c, .0170, TAU * k / 5, y0 + .0262), .0030, 'steel_polished', 14) for k in range(5)]); part('co_st_pinion', gear((c[0], y0 + .0365, c[1]), Y, 8, .0125, .020, .0062, 0, 'steel', seg=2), L(c, [(y0 + .0260, .0062), (y0 + .0260, .0110), (y0 + .0270, .0110), (y0 + .0270, .0062)], 'steel', 28, True))
    part('co_st_stop', L(c, [(.4450, .0060), (.4450, .0095), (.4500, .0095), (.4500, .0060)], 'steel', 28, True)); m = pol(c, .0275, sa, y0 + .003)
    fk = [V((sc[0], q[1] + .0165, sc[1] - .005)), V(m) + V((0, .004, .001)), V(pol(c, .016, sa, y0 + .0015))]; tx = V((-S(sa), 0, C(sa))); part('co_st_fork', tube(smooth_path(fk[:2], 4), .0045, 'black_plastic', 10), *[tube(smooth_path([fk[1], pol(c, .0205, sa + s * .55, y0 + .003), pol(c, .0155, sa + s * 1.25, y0 + .0015), pol(c, .0128, sa + s * 1.57, y0 + .0015)], 5), .0024, 'black_plastic', 10) for s in (-1, 1)], cyl(fk[1] - tx * .010, fk[1] + tx * .010, .0035, 'steel', 16))
    x0 = -.0950; part('co_st_bracket', extr(hull([(c[0] + .006, c[1] - .026, .010), (c[0] + .024, c[1] + .012, .010)]), YA - .004, YA - .0005, 'black_paint', (), .0008), extr(round_poly([(c[0] + .012, c[1] - .012), (c[0] + .012, c[1] + .010), (x0, c[1] + .014), (x0, c[1] - .009)], .003), YA - .004, YA - .0005, 'black_paint', (), .0008), box((x0 + .0015, YA + .012, c[1] + .003), (.003, .034, .022), 'black_paint', .001), bolt((x0, YA + .018, c[1] + .003), (-1, 0, 0), .008, .018), *[bolt(pol(c, .018, a, YA - .004), (0, -1, 0), .006, .010, 'zinc') for a in (-.4, -1.6)])
_at[0] = Matrix.Translation((0, EY + FEET, 0))
if B6: F_PLATE += SHORT; _at[0] = Matrix.Translation((0, EY + FEET - SHORT, 0))          # it hangs on the bell housing, which stays where it is
starter()
if B6: F_PLATE -= SHORT
_at[0] = Matrix.Translation((0, EY, 0))

# ================================================================== air conditioning compressor: rotary, two vanes through the rotor
def lugs_x(c, H1, H2):          # 2001-05: four eyes above and below the body, for bolts across the engine
    o = []; x0, x1 = c[0] - .0298, c[0] + .0340
    for y in (H1 + .010, H2 - .008):
        for z in (c[1] + .0610, c[1] - .0600): o += [lug((x0, y, z), (x1, y, z), .0095, .0045, 'cast_alu'), bar(V((c[0], y, z + math.copysign(.0060, c[1] - z))), V((c[0], y, c[1] + math.copysign(.0480, z - c[1]))), .0150, .044, X, 'cast_alu')]
    return o
def compressor():
    c = AC; yb = PS_BELT_Y; r = AC_R; w = .0092
    part('co_ac_pulley', L(c, [(yb - w, .0290), (yb - w, r + .0005), (yb - w + .0010, r + .0015), (yb - w + .0022, r + .0015), *vgroove(yb, r), (yb + w - .0022, r + .0015), (yb + w - .0010, r + .0015), (yb + w, r + .0005), (yb + w, .0545), (yb - .0055, .0545), (yb - .0055, .0330), (yb + w, .0330), (yb + w, .0262), (yb - w, .0262)], 'steel_dark', 80, True), *[boxes([(pol(c, .0438, a, yb - w - .0001), (.012, .0004, .0022), ry(a + .5)) for a in [TAU * k / 12 for k in range(12)]], 'black_plastic')])
    part('co_ac_clutch_bearing', ballbearing(c, yb - .0075, .0150, .0172, .0262, 12)); ya = yb - w - .0006          # 0.5 mm air gap in front of the pulley's face
    hub = [L(c, [(ya - .0045, .0335), (ya - .0045, .0550), (ya - .0038, .0560), (ya, .0560), (ya, .0335)], 'steel', 72, True), L(c, [(ya - .0068, .0058), (ya - .0068, .0145), (ya - .0062, .0330), (ya - .0048, .0330), (ya - .0048, .0135), (ya + .003, .0125), (ya + .003, .0058)], 'zinc', 56, True)]
    hub += [join([boxes([(pol(c, .0300, a, ya - .0072), (.034, .0008, .0125), ry(a + .8))], 'steel'), cyl(pol(c, .0445, a + .17, ya - .0045), pol(c, .0445, a + .17, ya - .0090), .0038, 'steel', 16, bevel=.0006), cyl(pol(c, .0190, a - .35, ya - .0060), pol(c, .0190, a - .35, ya - .0088), .0032, 'steel', 16, bevel=.0006)]) for a in [TAU * k / 3 for k in range(3)]]; part('co_ac_clutch_plate', *hub); part('co_ac_clutch_nut', nut((c[0], ya - .0066, c[1]), (0, -1, 0), .008, 'zinc'))
    part('co_ac_clutch_coil', L(c, [(yb - .0035, .0345), (yb - .0035, .0365), (yb + .0085, .0365), (yb + .0085, .0510), (yb - .0035, .0510), (yb - .0035, .0530), (yb + .0110, .0530), (yb + .0110, .0345)], 'steel_dark', 56, True), coilring(c, yb - .0025, yb + .0080, .0370, .0500, 'copper', 5), L(c, [(yb - .0038, .0368), (yb - .0038, .0508), (yb - .0026, .0508), (yb - .0026, .0368)], 'black_plastic', 56, True), L(c, [(yb + .0110, .0185), (yb + .0110, .0500), (yb + .0122, .0500), (yb + .0122, .0185)], 'zinc', 56, True))
    H0, H1, H2, H3 = yb + .0125, -.012, .052, .086; R0, e = .0360, .0070; ctr = lambda a, y, k=1: pol(c, (R0 + e * S(a)) * k, a, y)
    fh = L(c, [(yb - .006, .0078), (yb - .006, .0171), (H0 - .0004, .0171), (H0, .0420), (H0 + .003, .0480), (H1 - .006, .0520), (H1 - .0002, .0530), (H1 - .0002, .0200), (H1 - .006, .0200), (H1 - .010, .0135), (H0, .0135), (H0, .0078)], 'cast_alu', 64, True); lugs = [(c[0] - .050, c[1] + .050), (c[0] - .050, c[1] - .044), (c[0] + .046, c[1] + .040)]
    TB = [math.radians(q) for q in (20, 92, 164, 236, 308)]; bl = lambda y0, y1, h=.0026: [lug(pol(c, .0500, a, y0), pol(c, .0500, a, y1), .0078, h, 'cast_alu') for a in TB]
    part('co_ac_head_front', fh, *bl(H1 - .012, H1 - .0002)); part('co_ac_seal', L(c, [(H1 - .0155, .0082), (H1 - .0155, .0134), (H1 - .0110, .0134), (H1 - .0110, .0110), (H1 - .0140, .0100), (H1 - .0125, .0082)], 'rubber', 36, True))
    n = 72; inn = [TAU * k / n for k in range(n)]; vs = [ctr(a, y) for y in (H1, H2) for a in inn] + [pol(c, .0500 + .0012 * S(a), a, y) for y in (H1, H2) for a in inn]; fs = []
    for k in range(n): j = (k + 1) % n; fs += [(k, j, n + j, n + k), (2 * n + k, 3 * n + k, 3 * n + j, 2 * n + j), (k, 2 * n + k, 2 * n + j, j), (n + k, n + j, 3 * n + j, 3 * n + k)]
    body = new('cy', vs, fs, 'cast_alu'); fix_normals(body); ribs = [L(c, [(y, .0495), (y, .0522), (y + .003, .0522), (y + .003, .0495)], 'cast_alu', 64, True) for y in (H1 + .014, H1 + .032, H1 + .048)]
    lg = [join([lug((x, y0, z), (x, y1, z), .0095, .0043, 'cast_alu'), bar(V((x, (y0 + y1) / 2, z)) + (V((c[0], 0, c[1])) - V((x, 0, z))).normalized() * .008, pol(c, .047, math.atan2(z - c[1], x - c[0]), (y0 + y1) / 2), .014, y1 - y0 - .002, Y, 'cast_alu')]) for x, z in lugs[:2] for y0, y1 in ((H1 + .004, H1 + .018), (H2 - .018, H2 - .004))]; part('co_ac_cylinder', body, *ribs, *bl(H1, H2), *(lg if YEAR < 2001 else lugs_x(c, H1, H2)))
    rot = L(c, [(H1 + .0008, 0), (H1 + .0008, R0 - e - .0002), (H2 - .0008, R0 - e - .0002), (H2 - .0008, 0)], 'steel', 72); sl = []; va = [math.radians(35), math.radians(125)]
    for a in va: sl.append((pol(c, 0, 0, (H1 + H2) / 2), (.080, H2 - H1 - .012, .0052), ry(a)))
    cut(rot, [boxes([q]) for q in sl]); part('co_ac_rotor', rot, L(c, [(ya - .0085, 0), (ya - .0085, .0038), (ya - .0020, .0038), (ya - .0018, .0057), (H0 + .004, .0077), (H1 - .004, .0077), (H1 + .0008, .0110), (H1 + .0008, 0)], 'steel', 28), L(c, [(H2 - .0008, 0), (H2 - .0008, .0110), (H2 + .012, .0077), (H2 + .012, 0)], 'steel', 28))
    ym = (H1 + H2) / 2; hl = (H2 - H1 - .013) / 2
    for i, a in enumerate(va):          # each vane is one piece from wall to wall; the two are notched so that they cross
        lo, hi = -(R0 + e * S(a + math.pi)) + .0002, R0 + e * S(a) - .0002; s = 1 if i else -1; m = ry(a); mid = lambda t, y: pol(c, t, a, y); o = [box(mid((q0 + q1) / 2, ym), (q1 - q0, 2 * hl, .0048), 'mach_alu', .0008, rot=m) for q0, q1 in ((lo, -.012), (.012, hi))]; o.append(box(mid(0, ym + s * hl * .52), (.0250, hl * .94, .0047), 'mach_alu', .0004, rot=m)); part(f'co_ac_vane_{i + 1}', *o)
    part('co_ac_roller_bearings', *[L(c, [(y0, .0110), (y0, .0132), (y0 + .010, .0132), (y0 + .010, .0110)], 'steel_polished', 36, True) for y0 in (H1 - .0045 - .006, H2 + .0015)], *[cyl(pol(c, .0095, TAU * k / 14, y0 + .001), pol(c, .0095, TAU * k / 14, y0 + .009), .0014, 'steel_polished', 8) for y0 in (H1 - .0105, H2 + .0015) for k in range(14)])
    rh = L(c, [(H2 + .0002, .0133), (H2 + .0002, .0510), (H2 + .008, .0515), (H3 - .008, .0480), (H3, .0400), (H3 + .001, 0), (H3 - .003, 0), (H3 - .0035, .0380), (H3 - .010, .0445), (H2 + .010, .0470), (H2 + .005, .0440), (H2 + .005, .0290), (H2 + .013, .0170), (H2 + .013, .0133)], 'cast_alu', 64, True); top = c[1] + .052
    part('co_ac_head_rear', rh, *bl(H2 + .0002, H2 + .012), *[bar(pol(c, .012, a, H3 + .0005), pol(c, .040, a, H3 + .0005), .003, .003, Y, 'cast_alu', .0008) for a in [TAU * k / 8 for k in range(8)]], box((c[0] + .004, H2 + .016, top - .004), (.052, .026, .020), 'cast_alu', .003), *[cyl((c[0] + x, H2 + .016, top + .004), (c[0] + x, H2 + .016, top + .0065), .0105, 'mach_alu', 24) for x in (-.010, .016)])
    va_ = math.radians(-21); part('co_ac_valve', *[box(pol(c, .0525, va_, y), (.0009, .013, .020), 'steel_polished', .0003, rot=ry(va_)) for y in (H1 + .023, H1 + .041)], *[box(pol(c, .0545, va_, y), (.0022, .012, .022), 'steel', .0006, rot=ry(va_ + .06)) for y in (H1 + .023, H1 + .041)], box(pol(c, .0560, va_, ym), (.012, .048, .030), 'cast_alu', .003, rot=ry(va_)))
    part('co_ac_bolts', *[bolt(pol(c, .0500, a, H1 - .012), (0, -1, 0), .005, .088, 'zinc') for a in TB]); part('co_ac_mount_bolts', *[bolt((x, H1 + .004, z), (0, -1, 0), .008, .070) for x, z in lugs[:2]])
    w0 = [pol(c, .050, 0, yb + .0115), pol(c, .057, .02, yb + .0165), pol(c, .0615, .09, yb + .0215), pol(c, .0630, .18, yb + .0250)]; part('co_ac_clutch_lead', tube(smooth_path(w0, 6), .0028, 'black_plastic', 10), plug(w0[-1], (.05, .25, 1), X, .014, .012, .020, 1))
    # bracket on the block: ribbed iron plate
    bx0, bx1 = .1035, lugs[0][0] - .0098; z0, z1 = c[1] - .052, c[1] + .060; pl = plate([(.036 + FEET, z0), (.036 + FEET, z1), (.060 + FEET, z1), (.112 + FEET, z1 - .030), (.112 + FEET, z0 + .018), (.090 + FEET, z0)], .007, (bx0 + .0035, 0, 0), Y, Z, [(.066 + FEET, c[1] + .024, .008), (.080 + FEET, c[1] - .012, .010)], 'cast_iron', .001)
    part('co_ac_bracket', pl, *[bar((bx0 + .012, .038 + FEET, z), (bx0 + .012, .100 + FEET - .2 * abs(z - c[1]), z), .010, .005, Z, 'cast_iron') for z in (z0 + .012, c[1] - .012, c[1] + .036, z1 - .008)], *[box((bx0 + .006, (.0070 + .040 + FEET) / 2, z), (.012, .033 + FEET, .012), 'cast_iron', .0015) for _, z in lugs[:2]], *[join([lug((x, y0, z), (x, y1, z), .0095, .0043, 'cast_iron'), box(((bx0 + x) / 2, (y0 + y1) / 2, z), (x - bx0, y1 - y0 - .001, .012), 'cast_iron', .0015)]) for x, z in lugs[:2] for y0, y1 in ((H1 + .0182, H1 + .036), (H2 - .0002 - .002, H2 + .010))], *[bolt((bx0 + .007, y + FEET, z), X, .010, .024) for y, z in ((.046, z1 - .012), (.046, c[1] + .006), (.100, c[1] + .012))])
    return [V((c[0] + x, H2 + .016, top + .0065)) for x in (-.010, .016)]
AC_PORTS = compressor()

# ================================================================== power steering pump
def ps_pump():
    c = PS; yb = PS_BELT_Y; r = PS_R; w = .0078; P0, P1, P2, P3 = -.032, -.002, .018, .036
    pu = L(c, [(yb - w, r - .0010), (yb - w, r + .0012), (yb - w + .0012, r + .0016), *vgroove(yb, r), (yb + w - .0012, r + .0016), (yb + w, r + .0012), (yb + w, r - .0060), (yb + .0030, r - .0075), (yb + .0022, r - .012), (yb + .0022, .0180), (yb + .0045, .0150), (yb + .0045, .0060), (yb - .0090, .0060), (yb - .0090, .0140), (yb - .0005, .0165), (yb - .0005, r - .012), (yb - .0010, r - .0060)], 'black_paint', 80, True)
    cut(pu, boxes([(pol(c, .0330, TAU * k / 3 + .5, yb), (.020, .030, .024), ry(TAU * k / 3 + .5)) for k in range(3)])); part('co_ps_pulley', pu); part('co_ps_pulley_nut', nut((c[0], yb - .0092, c[1]), (0, -1, 0), .012, 'zinc')); part('co_ps_shaft', L(c, [(yb - .020, 0), (yb - .020, .0052), (yb + .004, .0059), (P0 + .001, .0084), (P1 - .010, .0084), (P1 - .010, .0068), (P2 + .010, .0068), (P2 + .0105, .0062), (P2 + .0105, 0)], 'steel', 28))
    part('co_ps_bearing', ballbearing(c, P0 + .0016, .011, .0085, .0175, 8)); part('co_ps_seal', L(c, [(P0 + .0145, .0087), (P0 + .0145, .0174), (P0 + .0200, .0174), (P0 + .0200, .0120), (P0 + .0160, .0110), (P0 + .0175, .0087)], 'rubber', 36, True))
    fb = L(c, [(P0, .0176), (P0, .0210), (P0 + .002, .0235), (P0 + .012, .0260), (P0 + .018, .0360), (P0 + .022, .0385), (P2 - .0002, .0385), (P2 - .0002, .0312), (P1 - .007, .0312), (P1 - .007, .0086), (P0 + .0205, .0086), (P0 + .0205, .0176)], 'cast_alu', 64, True); vx, vy, vz = c[0] + .0440, -.006, c[1] - .016; lw, up = (c[0] - .030, c[1] - .042), (c[0] - .020, c[1] + .043)
    PB = [math.radians(q) for q in (50, 130, 215, 320)]; lz = lambda y0, y1, h: [lug(pol(c, .0375, a, y0), pol(c, .0375, a, y1), .0078, h, 'cast_alu') for a in PB]
    vb = [lathe([(-.030, 0), (-.030, .0125), (-.028, .0140), (.028, .0140), (.030, .0130), (.030, .0080), (-.024, .0080), (-.024, 0)], (vx, vy, vz), Z, 36, 'cast_alu'), bar((c[0] + .022, vy, vz), (vx - .008, vy, vz), .024, .036, Z, 'cast_alu'), cyl((vx, vy, vz - .012), (vx + .017, vy, vz - .016), .0085, 'cast_alu', 24, bevel=.001)]
    part('co_ps_body', fb, *lz(P1, P2 - .0002, .0030), *vb, lug((lw[0], P0 + .016, lw[1]), (lw[0], P2, lw[1]), .0110, .0052, 'cast_alu'), bar(pol(c, .034, math.atan2(lw[1] - c[1], lw[0] - c[0]), 0), (lw[0], 0, lw[1]), .016, .028, Y, 'cast_alu'), cyl((c[0] + .006, .002, c[1] + .030), (c[0] + .006, .002, c[1] + .0440), .0105, 'cast_alu', 28, bevel=.001))
    part('co_ps_sideplate', plate([(c[0] + .0300 * C(a), c[1] + .0300 * S(a)) for a in [TAU * k / 48 for k in range(48)]], .0050, (0, P1 - .0031, 0), X, Z, [(*c, .0090)] + [[(q.x, q.z) for q in [pol(c, .0212, a0 + s * .30, 0) for s in (-1, -.5, 0, .5, 1)] + [pol(c, .0178, a0 + s * .30, 0) for s in (1, .5, 0, -.5, -1)]] for a0 in [math.pi / 2 * k for k in range(4)]], 'mach_alu', .0004), ring((c[0], P1 - .0031, c[1]), Y, .0312, .0295, .0018, 'rubber', 48, .0007))
    n = 72; cam = lambda a: .0216 + .0015 * C(2 * (a - .3)); inn = [TAU * k / n for k in range(n)]; vs = [pol(c, cam(a), a, y) for y in (P1, P2 - .0004) for a in inn] + [pol(c, .0306, a, y) for y in (P1, P2 - .0004) for a in inn]; fs = []
    for k in range(n): j = (k + 1) % n; fs += [(k, j, n + j, n + k), (2 * n + k, 3 * n + k, 3 * n + j, 2 * n + j), (k, 2 * n + k, 2 * n + j, j), (n + k, n + j, 3 * n + j, 3 * n + k)]
    cr = new('cam', vs, fs, 'steel_polished'); fix_normals(cr); part('co_ps_camring', cr, *[cyl(pol(c, .0268, a, P1 - .005), pol(c, .0268, a, P2 + .004), .0015, 'steel', 12) for a in (1.87, 1.87 + math.pi)]); rr = .0198; ol = []
    for k in range(10):
        a = TAU * k / 10; ha = .0008 / rr; ol += [(rr, a - .29), (rr, a - .15), (rr, a - ha), (.0128, a - .0008 / .0128), (.0120, a), (.0128, a + .0008 / .0128), (rr, a + ha), (rr, a + .15)]
    q = [(pol(c, r_, a).x, pol(c, r_, a).z) for r_, a in ol]; part('co_ps_rotor', plate(q, P2 - P1 - .0010, (0, (P1 + P2) / 2 - .0002, 0), X, Z, [(*c, .0070)], 'steel', .0002, seg=1)); part('co_ps_vanes', *[box(pol(c, cam(a) - .0043, a, (P1 + P2) / 2 - .0002), (.0084, P2 - P1 - .0012, .0014), 'steel_polished', .0003, rot=ry(a)) for a in [TAU * k / 10 for k in range(10)]])
    part('co_ps_cover', L(c, [(P2, .0072), (P2, .0375), (P2 + .008, .0375), (P2 + .012, .0330), (P3 - .002, .0290), (P3, .0250), (P3, 0), (P2 + .012, 0), (P2 + .012, .0072)], 'cast_alu', 56, True), *lz(P2, P2 + .010, .0030), *[bar(pol(c, .010, a, P3 - .001), pol(c, .030, a, P3 - .004), .004, .008, Y, 'cast_alu') for a in PB]); part('co_ps_cover_bolts', *[bolt(pol(c, .0375, a, P2 + .010), Y, .006, .026, 'zinc') for a in PB])
    part('co_ps_oring', tube([pol(c, .0332 + .0010 * C(4 * a), a, P2 - .0002) for a in [TAU * k / 48 for k in range(48)]], .0009, 'rubber', 8, closed=True))
    part('co_ps_valve', lathe([(-.016, 0), (-.016, .0050), (-.014, .0077), (-.008, .0077), (-.0075, .0060), (-.003, .0060), (-.0025, .0077), (.006, .0077), (.0065, .0055), (.012, .0050), (.018, .0020), (.022, .0018), (.022, 0)], (vx, vy, vz + .004), Z, 32, 'steel_polished')); part('co_ps_valve_spring', spring((vx, vy, vz - .0238), (vx, vy, vz - .0125), .0055, .0013, 5, 'steel', 8))
    pt = V((vx, vy, vz + .030)); hx = [pt + V((.0135 * C(TAU * k / 6), .0135 * S(TAU * k / 6), 0)) for k in range(6)]; part('co_ps_connector', loft([hx, [p + V((0, 0, .010)) for p in hx]], 'zinc'), lathe([(-.010, .0030), (-.010, .0078), (.0005, .0078), (.010, .0092), (.022, .0092), (.022, .0030)], pt, Z, 28, 'zinc', closed=True), ring(pt - V((0, 0, .004)), Z, .0084, .0070, .002, 'rubber', 24, .0008))
    sw = V((c[0] + .006, .002, c[1] + .0440)); hx = [sw + V((.0098 * C(TAU * k / 6), .0098 * S(TAU * k / 6), 0)) for k in range(6)]; part('co_ps_switch', loft([hx, [p + V((0, 0, .008)) for p in hx]], 'zinc'), lathe([(.008, 0), (.008, .0072), (.015, .0065), (.016, .0030), (.018, .0030), (.018, 0)], sw, Z, 24, 'black_plastic'), cyl(sw + V((0, 0, .018)), sw + V((0, 0, .026)), .0020, 'brass', 12))
    sp = V((vx + .017, vy, vz - .016)); part('co_ps_suction_pipe', cut(plate(hull([(0, 0, .0105), (.013, .008, .0055), (-.013, -.008, .0055)]), .004, sp + V((.002, 0, 0)), Y, Z, (), 'steel', .0004), [cyl(sp + V((-.004, y, z)), sp + V((.008, y, z)), .0030, 'steel', 18) for y, z in ((.013, .008), (-.013, -.008))]), tube(fillet_path([sp + V((.001, 0, 0)), sp + V((.012, 0, .000)), sp + V((.016, .030, .004)), sp + V((.018, .046, .006))], .010, 6), .0082, 'zinc_yellow', 24, wall=.0015), *[bolt(sp + V((.004, y, z)), X, .006, .012, 'zinc') for y, z in ((.013, .008), (-.013, -.008))]); suct = sp + V((.018, .046, .006))
    # pump bracket with slot and adjuster, main bracket on the engine
    m = (up[0] - .008, up[1] + .022); arm = extr(hull([(*up, .012), (*lw, .012), (c[0] - .035, c[1] + .003, .012)]), P2 + .0005, P2 + .0050, 'zinc_yellow', [(*lw, .0055)], .0008); cut(arm, cyl((c[0], 0, c[1]), (c[0], .1, c[1]), .0462, 'steel', 48)); part('co_ps_adjust_bracket', extr(hull([(*up, .012), (*m, .010)]), P2 + .0005, P2 + .0050, 'zinc_yellow', [round_poly([(m[0] - .004, m[1] - .004), (m[0] + .012, m[1] - .020), (m[0] + .018, m[1] - .014), (m[0] + .002, m[1] + .002)], .003)], .0008), arm, box((m[0] - .006, P2 + .012, m[1] + .012), (.018, .022, .003), 'zinc_yellow', .0008, rot=rotm('Y', -45)), bolt((m[0] - .008, P2 + .012, m[1] + .014), (-1, 0, 1), .008, .034))
    a1, a2 = V((.083, .030 + FEET, .4130)), V((.083, .040 + FEET, .5160)); b1_, b2_ = V((lw[0], P2 + .012, lw[1])), V((m[0] + .004, P2 + .012, m[1] - .006)); k = 'cast_iron'
    part('co_ps_bracket', *[lug(p + V((-.000, 0, 0)), p + V((.014, 0, 0)), .0125, .0053, k) for p in (a1, a2)], lug(b1_ + V((0, -.0065, 0)), b1_ + V((0, .013, 0)), .0120, .0053, k), lug(b2_ + V((0, -.0065, 0)), b2_ + V((0, .010, 0)), .0110, .0043, k), bar(a1 + V((.007, 0, 0)), b1_, .012, .012, Y, k), bar(a2 + V((.007, .002, 0)), b2_ + V((.002, FEET + .014, 0)), .012, .012, Y, k), bar(b2_ + V((.002, FEET + .019, 0)), b2_ + V((.002, 0, 0)), .012, .012, Z, k), *[bolt(p + V((.014, 0, 0)), X, .010, .034) for p in (a1, a2)])
    part('co_ps_mount_bolts', bolt((lw[0], P0 + .016, lw[1]), (0, -1, 0), .010, .066), nut(b1_ + V((0, .013, 0)), Y, .010), bolt(b2_ + V((0, -.0125, 0)), (0, -1, 0), .008, .030), box(b2_ + V((0, -.0118, 0)), (.014, .002, .014), 'zinc', .0004)); return pt + V((0, 0, .022)), suct
PS_OUT, PS_SUCT = ps_pump(); _at[0] = None; AC_PORTS, PS_OUT, PS_SUCT = [p + V((0, EY, 0)) for p in AC_PORTS], PS_OUT + V((0, EY, 0)), PS_SUCT + V((0, EY, 0))

# ================================================================== coolant hoses, bottle
def hoses():
    n = V(NECK_THERMO[0]); d = V(NECK_THERMO[1]).normalized(); r = .0195
    part('co_hose_upper', rhose([RAD_IN - RD * .034, RAD_IN + RD * .008, *([(-.214, -.322, .648), (-.180, -.314, .676), (-.120, -.306, .684)] if B6 else [(-.200, -.322, .621), (-.152, -.286, .604), (-.127, -.250, .601), (-.1200, -.224, .606)][:1 if NECK_THERMO[0][1] < -.23 else 4] + ([(-.152, -.303, .607)] if NECK_THERMO[0][1] < -.23 else []) if NB else [(-.216, -.336, .646), (-.187, -.307, .631), (-.1425, -.2865, .614), (-.100, -.2840, .604)]), n + d * .016, n - d * .024], r, turn=.6))          # 1990-93: in the open, over the air pipe
    i = V(NECK_INLET[0]); d = V(NECK_INLET[1]).normalized(); p1, p2 = V((.299, -.180, .490) if NB else (.306, -.166, .520)), V((.311, -.202, .350)); u = (p2 - p1).normalized()
    part('co_hose_lower_top', rhose([i - d * .024, i + d * .006, *([V((.2600, -.1260, .5700)), V((.2700, -.1470, .5400)), V((.2820, -.1660, .5190))] if NB else [i + d * .034 + V((0, -.008, -.010))]), p1 - u * .010, p1 + u * .024], r, turn=.6)); pp = [p1, p1 + u * .05, p2 - u * .05, p2]; md = p1.lerp(p2, .393) if NB else (p1 + p2) / 2
    part('co_pipe_lower', tube(pp, .0160, 'steel', 28, wall=.0015), bead(p1 + u * .004, u, .0160, 'steel'), bead(p2 - u * .004, u, .0160, 'steel'), box(md + V((-.022, 0, .004)), (.020, .016, .0025), 'steel', .0008), box(md + V((-.031, 0, .012)), (.0025, .016, .020), 'steel', .0008), bolt(md + V((-.030, 0, .016)), X, .006, .012))
    part('co_hose_lower', rhose([p2 - u * .024, p2 + u * .008, (.303, -.232, .306), RAD_OUT + RD * .032 + V((.004, 0, -.002)), RAD_OUT + RD * .004, RAD_OUT - RD * .034], r, turn=2.6))
    # overflow bottle beside the right front wing, place and outline from a view straight down on the 1995 bay
    # its outer side follows the inner wing; corners per height: front outer, front inner, rear inner, rear outer
    # it stays inboard of the hinge bracket of the lamp
    secs = [(.5300, (-.520, -.246), (-.468, -.246), (-.468, -.176), (-.481, -.176)), (.5330, (-.524, -.249), (-.466, -.249), (-.466, -.172), (-.483, -.172)), (.5600, (-.532, -.250), (-.466, -.250), (-.466, -.130), (-.484, -.130)), (.6000, (-.534, -.250), (-.466, -.250), (-.466, -.100), (-.491, -.100)),
            (.6460, (-.536, -.250), (-.466, -.250), (-.466, -.072), (-.500, -.072)), (.6540, (-.546, -.250), (-.466, -.250), (-.466, -.071), (-.508, -.071)), (.6660, (-.558, -.250), (-.466, -.250), (-.466, -.070), (-.526, -.070)), (.6850, (-.562, -.250), (-.466, -.250), (-.466, -.069), (-.546, -.069)), (.6920, (-.558, -.246), (-.470, -.246), (-.470, -.073), (-.544, -.073)), (.6950, (-.546, -.236), (-.480, -.236), (-.480, -.083), (-.537, -.083))]
    mid = lambda q: [sum(p[k] for p in q) / 4 for k in (0, 1)]
    def ring_(q, g=0, r=.016): m = mid(q); return round_poly([(x + math.copysign(g, m[0] - x), y + math.copysign(g, m[1] - y)) for x, y in q], r, 5)
    top = .695; body = [[V((x, y, z)) for x, y in ring_(q)] for z, *q in secs]
    vd = loft([[V((x, y, z)) for x, y in ring_(q, .0022, .0145)] for z, *q in ((secs[0][0] + .0022, *secs[1][1:]), *secs[1:-1], (secs[-1][0] - .0022, *secs[-1][1:]))], 'white_plastic'); bt = cut(loft(body, 'white_plastic'), [vd, cyl((-.508, -.128, top - .02), (-.508, -.128, top + .01), .0170, 'white_plastic', 32)])
    part('co_tank', bt, lathe([(-.001, .0170), (-.001, .0198), (.0080, .0198), (.0080, .0170)], (-.508, -.128, top), Z, 36, 'white_plastic', closed=True), box((-.500, -.262, .600), (.030, .024, .030), 'white_plastic', .002), bolt((-.500, -.274, .602), (0, -1, 0), .006, .014), box((-.546, -.258, .676), (.026, .018, .008), 'white_plastic', .001), bolt((-.546, -.262, .680), Z, .006, .014),
         label((-.510, -.200, top + .0002), X, Y, .050, .030, lines=5), text('FULL', (-.4657, -.150, .632), .010, Y, Z, .0003, 'black_plastic'), text('LOW', (-.4657, -.200, .566), .010, Y, Z, .0003, 'black_plastic'))
    part('co_tank_coolant', loft([[V((x, y, z + .002)) for x, y in ring_(q, .0032, .0135)] for z, *q in secs[:4]] + [[V((x, y, .622)) for x, y in ring_(((-.535, -.250), (-.466, -.250), (-.466, -.087), (-.495, -.087)), .0042, .0135)]], 'fluid_coolant'))
    c = V((-.508, -.128, top + .002)); part('co_tank_cap', lathe([(-.004, .0202), (-.004, .0232), (.0065, .0232), (.0085, .0222), (.0092, .0120), (.0110, .0100), (.0150, .0092), (.0155, .0045), (.0072, .0045), (.0072, .0200)], c, Z, 40, 'wire_Y', closed=True), tube([c + V((0, 0, .004)), c + V((0, 0, .026))], .0045, 'wire_Y', 16, wall=.0012), box(c + V((.0270, .004, .0030)), (.012, .014, .0030), 'wire_Y', .001), boxes([(c + V((.0236 * C(a), .0236 * S(a), .0015)), (.0016, .0024, .009), rotm('Z', math.degrees(a))) for a in [TAU * k / 20 for k in range(20)]], 'wire_Y'))
    t = c + V((0, 0, .010)); part('co_tank_hose', rhose([TILT @ (CAP_SPIGOT + V((.012, 0, 0))), TILT @ (CAP_SPIGOT + V((-.020, 0, .002))), T(-.225, -.418, .642), (-.300, -.360, .686), (-.365, -.262, .706), (-.455, -.165, .722), t + V((.028, -.020, .020)), t + V((.004, 0, .014)), t], .0062, clamp=False, wall=.0015, seg=14), tube([t + V((0, 0, -.012)), (-.500, -.150, .640), (-.486, -.200, .545)], .0040, 'hose', 10, wall=.001), ring(TILT @ (CAP_SPIGOT + V((.003, 0, 0))), X, .0074, .0060, .005, 'zinc', 20, .0005))
    # heater
    a, b = V(NECK_HEAT_OUT[0]), V(NECK_HEAT_OUT[1]).normalized(); (x1, z1), (x2, z2) = HEATER_PIPES; r = .0118; ye = FIREWALL_Y - .034
    part('co_hose_heater_in', rhose([a - b * .012, a + b * .006, a + b * .030 + V((0, .001, .002)), (x1 - .010, ye - .016, z1 - .012), (x1, ye + .004, z1), (x1, ye + .010, z1)], r, ends=.012, wall=.003, turn=.4)); q = V(NECK_HEAT_RET); j = V((.150, ey(.385), .528)); g = lambda x, y, z: (x, ey(y), z)
    part('co_pipe_heater_return', tube(fillet_path([q, q + V((0, .030, 0)), g(.0935, .080, .488), g(.0935, .290, .492), g(.112, .340, .505), j - V((.010, .010, .006)), j + V((.022, .020, .012))], .025, 7), .0085, 'steel', 20, wall=.001), ring(q + V((0, .003, 0)), Y, .0104, .0080, .0030, 'rubber', 28, .001), bead(j + V((.016, .0146, .0088)), (.022, .020, .012), .0085, 'steel'), box(g(.0850, .230, .5085), (.0025, .016, .044), 'steel', .0006), bolt(g(.0862, .230, .524), X, .006, .012), box(g(.0870, .230, .4990), (.008, .016, .0025), 'steel', .0006))
    d = V((.022, .020, .012)).normalized(); e = j + V((.022, .020, .012)); part('co_hose_heater_out', rhose([e - d * .022, e + d * .008, e + d * .036 + V((0, 0, .008)), (x2 + .003, ye - .044, z2 - .040), (x2, ye - .020, z2 - .008), (x2, ye - .002, z2), (x2, ye + .010, z2)], r, ends=.012, wall=.003, turn=.4))
hoses()

# ================================================================== steering fluid tank and lines
def ps_lines():
    # in front of and inboard of the left headlight motor, as on bay photos of 1996 and 1997; neck at its rear outer edge
    c = V((.339, -.268, .5270)); n = V((.3625, -.249, .5270)); NB and (c.__iadd__(V((.0350, -.0450, 0))), n.__iadd__(V((.0350, -.0450, 0)))); M = 'black_plastic'
    pr = [(0, 0), (0, .0350), (.003, .0380), (.0500, .0380), (.0560, .0350), (.0600, .0240), (.0610, .0), (.0592, 0), (.0582, .0235), (.0545, .0335), (.0490, .0362), (.0040, .0362), (.0018, .0340), (.0018, 0)]
    body = lathe(pr, c, Z, 56, M); cut(body, cyl(n + V((0, 0, .030)), n + V((0, 0, .080)), .0095, M, 28))
    a, b = c + V((-.034, .019, .015)), c + V((-.033, -.018, .035))
    part('co_ps_tank', body, lathe([(.0500, .0098), (.0500, .0112), (.1350, .0112), (.1350, .0098)], n, Z, 32, M, closed=True), lathe([(.0560, .0112), (.0560, .0150), (.0600, .0118), (.0620, .0112)], n, Z, 32, M, closed=True), *[ring(c + V((0, 0, z)), Z, .0392, .0378, .0025, M, 56, .0005) for z in (.0110, .0440)],
         tube([a + V((.006, 0, 0)), a + V((-.030, 0, 0))], .0085, M, 20, wall=.002), tube([b + V((.006, 0, 0)), b + V((-.024, 0, 0))], .0055, M, 16, wall=.0015),
         box(c + V((.0150, .0390, .0090)), (.022, .006, .016), M, .001), box(c + V((.0180, .0450, -.0025)), (.022, .020, .0025), M, .0006), bolt(c + V((.0180, .0460, -.0012)), Z, .006, .012))
    k = n + V((0, 0, .135)); part('co_ps_tank_cap', lathe([(-.012, 0), (-.012, .0085), (0, .0085), (.0004, .0132), (.0060, .0132), (.0075, .0120), (.0080, 0)], k, Z, 40, M), box(k + V((0, 0, .0125)), (.0050, .0180, .0110), M, .001), box(k + V((0, 0, .0200)), (.0100, .0300, .0060), M, .0025), boxes([(k + V((0, 0, -.068)), (.006, .0016, .114)), (k + V((0, 0, -.092)), (.0062, .0020, .0012)), (k + V((0, 0, -.108)), (.0062, .0020, .0012))], M))
    part('co_ps_fluid', lathe([(.0022, 0), (.0022, .0338), (.0045, .0359), (.0430, .0359), (.0430, 0)], c, Z, 40, 'fluid_oil'))
    ha, hb = c + V((-.0385, .019, .015)), c + V((-.0385, -.018, .035)); d = V((.002, .016, .002)).normalized(); part('co_ps_hose_suction', rhose([ha, ha + V((-.026, 0, 0)), *([(.283, -.272, .539)] if NB else []), (.262, -.243, .534), (.249, -.215, .512), (.246, -.180, .495), (.256, -.110, .492), PS_SUCT + V((.030, .032, -.006)), PS_SUCT + d * .010, PS_SUCT - d * .022], .0122, ends=.012, wall=.0035, turn=.8))
    o = PS_OUT; f = o + V((0, 0, -.008)); hx = [f + V((.0115 * C(TAU * k / 6), .0115 * S(TAU * k / 6), 0)) for k in range(6)]; m = o + V((.046, .030, -.004)); p = V(RACK_P)
    part('co_ps_hose_pressure', loft([hx, [q + V((0, 0, .010)) for q in hx]], 'zinc'), tube(fillet_path([o - V((0, 0, .004)), o + V((0, 0, .0075)), o + V((.030, .004, .0075)), m], .006, 7), .0055, 'zinc_yellow', 16, wall=.0010), tube(smooth_path([m - V((.002, .003, -.001)), m + V((.034, .026, -.010)), (.304, -.012, .440), (.296, .016, .370), p + V((.026, .012, .072)), p + V((.010, .006, .050))], 9), .0092, 'hose', 20, wall=.0034), tube(smooth_path([p + V((.011, .007, .056)), p + V((.003, .002, .024)), p], 6), .0055, 'zinc_yellow', 16, wall=.0010), ring(m + V((.001, .002, -.001)), (.016, .026, -.0115), .0108, .0055, .022, 'zinc', 28, .001), ring(p + V((.010, .006, .050)), (.2, .1, .9), .0108, .0055, .022, 'zinc', 28, .001), cyl(p, p + V((0, 0, .014)), .0090, 'zinc', 6))
    # return: forward past the compressor and up beside the fan to the tank
    r = V(RACK_R); lp = [r, r + V((.004, 0, .018)), (.286, -.035, .270), (.284, -.120, .285), (.256, -.200, .297), (.256, -.235, .310), (.256, -.235, .372), (.256, -.268, .415), (.256, -.268, .505)]
    part('co_ps_cooler_pipe', tube(fillet_path(lp, .011, 6), .0048, 'black_paint', 14, wall=.0009)); e = V(lp[-1]); part('co_ps_hose_return', rhose([e - V((0, 0, .022)), e + V((0, 0, .006)), *([(.2520, -.281, .530), (.2590, -.299, .548), (.285, -.313, .5600)] if NB else [(.2570, -.270, .540), (.268, -.2845, .5605)]), hb + V((-.016, 0, 0)), hb], .0085, ends=.010, wall=.0025))
ps_lines()

# ================================================================== condenser, drier, refrigerant lines
CY = RY - .050
FOIL, WALL = 'cast_iron', .0019          # the folded foil between the tubes: dull dark grey in the photos, 1.9 mm from wall to wall (.185 of the tubes' spacing, mouth of a 1996 car)
def ac_front():
    z0, z1, hx = .270, .565, .308; o = []
    if EARLY:          # R-12, 1990-93: one tube going to and fro between two end frames, both connections on the car's right (Mazda's drawings of 1990: about 16 passes; the spacing agrees with the view past the hood latch)
        n = 17; pz = (z1 - z0) / n; o = [boxes([((0, CY, z0 + pz * (k + .5)), (2 * hx - .010, .0190, .0042)) for k in range(n)], 'cast_alu'), ribbon([((-hx + .012, CY - .0094, z0 + pz * (k + .5) + .0021), X, 2 * hx - .024, Z, pz - .0042, Y, .0188, .0022) for k in range(n - 1)], FOIL)]
        o += [box((s * (hx + .0035), CY, (z0 + z1) / 2), (.0016, .0250, z1 - z0 + .008), 'cast_alu', .0005) for s in (-1, 1)] + [box((s * (hx - .0060), CY + t * .0118, (z0 + z1) / 2), (.0190, .0014, z1 - z0 + .008), 'cast_alu', .0005) for s in (-1, 1) for t in (-1, 1)]
        o += [bolt((s * (hx - .006), CY - .0125, z), (0, -1, 0), .005, .004, 'zinc') for s in (-1, 1) for z in (z0 + .030, (z0 + z1) / 2, z1 - .030)]
        o += [cyl((-hx + .002, CY, .5450), (-hx - .026, CY, .5450), .0085, 'mach_alu', 20, bevel=.001), tube(fillet_path([(-hx + .030, CY - .0160, .2760), (-hx + .004, CY - .0160, .2760), (-hx - .004, CY - .0160, .2850), (-hx - .016, CY - .0160, .2850)], .006, 6), .0062, 'mach_alu', 16, wall=.0010), cyl((-hx + .030, CY - .0160, .2760), (-hx + .046, CY - .0070, .2790), .0062, 'mach_alu', 16)]
    else:          # 1994-97: flat tubes between two end tanks; the inlet pipe runs along the foot and turns back into the tank on the car's left (mouth of 1996 cars, a 1997 car from below)
        n = 28; pz = (z1 - z0) / n; o = [boxes([((0, CY, z0 + pz * (k + .5)), (2 * hx, .0170, .0022)) for k in range(n)], 'cast_alu'), ribbon([((-hx + .012, CY - .0088, z0 + pz * (k + .5) + .0011), X, 2 * hx - .024, Z, pz - .0022, Y, .0176, WALL) for k in range(n - 1)], FOIL)]
        o += [lathe([(0, 0), (0, .0085), (.002, .0105), (z1 - z0 + .010, .0105), (z1 - z0 + .012, .0085), (z1 - z0 + .012, 0), (z1 - z0 + .0105, 0), (z1 - z0 + .0105, .0090), (.0015, .0090), (.0015, 0)], (s * hx, CY, z0 - .006), Z, 24, 'cast_alu') for s in (-1, 1)]; o += [box((0, CY, z), (2 * hx - .02, .018, .0022), 'cast_alu', .0006) for z in (z0 - .001, z1 + .001)]
        py_ = CY - .0210; foot = fillet_path([V(q) for q in ((-.2200, CY - .0290, .2500), (-.1700, CY - .0290, .2500), (-.1150, py_, .2560), (.1800, py_, .2580), (.2400, py_, .2800), (.3470, py_ + .004, .2820), (.3470, CY - .0050, .3250), (hx + .006, CY, .3250))], .013, 7); o += [tube(foot, .0060, 'mach_alu', 18, wall=.0010), cyl((hx + .007, CY, .3250), (hx + .012, CY, .3250), .0085, 'mach_alu', 20)]
        o += [ring((-.088, py_, .2564), X, .0078, .0061, .017, 'cast_alu', 28, .0004), box((-.088, CY - .0090, .2620), (.017, .0120, .0100), 'cast_alu', .0008)]          # clamp that holds the pipe to the foot
        o += [ring((.058, py_, .2572), V((.2950, 0, .0020)), .00625, .0060, .131, 'label_white', 32, 0)] + [ring((x, py_, .2572 + x * .0068 - .0004), V((.2950, 0, .0020)), .00632, .0061, w, 'black_plastic', 32, 0) for x, w in ((.006, .0022), (.0105, .0012), (.0140, .0030), (.0190, .0012), (.0225, .0022), (.0270, .0012), (.0305, .0012), (.0345, .0030), (.0395, .0012), (.0430, .0022), (.0480, .0012), (.0845, .0008), (.1060, .0008))]          # paper label with its bars
        o += [cyl((-hx, CY - .004, .2920), (-hx, CY - .0165, .2920), .0062, 'mach_alu', 20)]
    part('co_condenser', *o); br = []
    for s in (-1, 1):
        for z, q in ((z1 + .013, 1), (z0 - .013, -1)): br += [box((s * .150, CY + .004, z), (.028, .003, .030), 'black_paint', .001), box((s * .150, CY, z - q * .0135), (.028, .016, .002), 'black_paint', .0006), bolt((s * .150, CY + .0025, z + q * .003), (0, -1, 0), .006, .012), ring((s * .150, CY + .0075, z + q * .003), Y, .009, .004, .003, 'rubber', 20)]
    part('co_condenser_mounts', *br); d = V((-.296, CY - .046, .335)); part('co_drier', lathe([(0, 0), (0, .020), (.004, .0270), (.010, .0300), (.180, .0300), (.186, .0280), (.186, .0265), (.190, .0250), (.206, .0250), (.206, 0), (.2035, 0), (.2035, .0232), (.1895, .0232), (.1845, .0262), (.1800, .0280), (.0105, .0280), (.0055, .0255), (.0022, .0195), (.0022, 0)], d, Z, 48, 'black_paint'), box(d + V((0, 0, .214)), (.034, .024, .018), 'mach_alu', .002), lathe([(0, 0), (0, .0075), (.002, .0085), (.004, .0080), (.0045, 0)], d + V((0, 0, .223)), Z, 24, 'zinc'), lathe([(.0045, .0), (.0048, .0062), (.0052, 0)], d + V((0, 0, .2232)), Z, 20, 'glass_clear'), label(d + V((.0, -.0304, .11)), X, Z, .030, .050, 'label_white', 6))
    part('co_drier_bracket', *[join([ring(d + V((0, 0, z)), Z, .0318, .0301, .016, 'zinc', 40, .0004), box(d + V((-.036, .022, z)), (.003, .044, .016), 'zinc', .001), box(d + V((-.033, 0, z)), (.006, .010, .016), 'zinc', .001), bolt(d + V((-.0375, .034, z)), (-1, 0, 0), .006, .014)]) for z in (.050, .140)]); part('co_drier_core', cyl(d + V((0, 0, .030)), d + V((0, 0, .150)), .0260, 'white_plastic', 36, bevel=.003), tube([d + V((.004, 0, .012)), d + V((.004, 0, .205))], .0050, 'mach_alu', 14, wall=.001)); return d
_at[0] = TILT; DR = ac_front(); _at[0] = None
def fitting(p, d, r, material='mach_alu'):
    d = V(d).normalized(); p = V(p); a, u, v = _fr(d); af = (r + .0055) / C(math.pi / 6); hx = [p + (u * C(TAU * k / 6) + v * S(TAU * k / 6)) * af for k in range(6)]; return join([loft([hx, [q + d * .016 for q in hx]], material), cyl(p - d * .008, p, r + .0028, material, 24)])
def service_port(p, d, r, material='wire_L'):
    d = V(d).normalized(); p = V(p)
    if B6: return join([lathe([(0, 0), (0, r - .0006)] + [(.008 + .0010 * k, r + (.0004 if k % 2 else -.0006)) for k in range(13)] + [(.020, 0)], p, d, 20, 'mach_alu'), lathe([(.011, r + .0006), (.011, r + .0026), (.026, r + .0024), (.0275, r + .0010), (.0275, 0), (.0215, 0), (.0215, r + .0006)], p, d, 14, 'black_plastic', closed=True)])          # R-12: a threaded valve under a screw cap
    return join([cyl(p, p + d * .024, r, 'mach_alu', 18, bevel=.0008), lathe([(.018, 0), (.018, r + .003), (.034, r + .003), (.036, r + .001), (.036, 0)], p, d, 24, material)])
def ac_lines():
    s0, d0 = AC_PORTS; SZ = .5748 if NB else .5819; JD, JS = V((-.085, -.250, .254)), V((-.075, -.284, .250))
    def flange(p): return box(p + V((0, 0, .009)), (.022, .036, .018), 'mach_alu', .002), bolt(p + V((0, .012, .018)), Z, .006, .024, 'zinc')
    a = d0 + V((.055, -.012, -.030)); part('co_ac_hose_discharge', *flange(d0), tube(fillet_path([d0 + V((0, -.006, .012)), d0 + V((.044, -.006, .012)), a], .012, 7), .0062, 'mach_alu', 16, wall=.0010), tube(smooth_path([a + V((-.0005, 0, .004)), a + V((.002, -.006, -.040)), (.2365, -.104, .2825), (.226, -.117, .2635), (.190, -.155, .254), (.120, -.206, .252), (.030, -.240, .254), JD + V((.050, -.001, 0)), JD + V((.024, 0, 0))], 9), .0098, 'hose', 20, wall=.0034), *[ring(q, w, .0100, .0092, .012, 'wire_LB', 20, .0002) for q, w in ((V((.120, -.206, .252)), (-.75, -.42, 0)), (V((.030, -.240, .254)), (-1, -.25, 0)))], ring(a + V((.0010, -.001, -.006)), (.03, -.1, -1), .0112, .0062, .026, 'mach_alu', 28, .001), ring(JD + V((.032, 0, 0)), X, .0112, .0062, .026, 'mach_alu', 28, .001))
    a = s0 + V((.082, .030, -.034)); part('co_ac_hose_suction', *flange(s0), tube(fillet_path([s0 + V((0, .006, .012)), s0 + V((.004, .030, .014)), s0 + V((.070, .034, .004)), a], .014, 7), .0080, 'mach_alu', 16, wall=.0010), tube(smooth_path([a + V((-.001, 0, .004)), a + V((.008, -.002, -.046)), (.258, -.084, .270), (.248, -.115, .254), (.222, -.160, .249), (.150, -.226, .249), (.050, -.270, .250), JS + V((.050, -.002, 0)), JS + V((.024, 0, 0))], 9), .0120, 'hose', 20, wall=.0034), *[ring(q, w, .0122, .0114, .012, 'wire_LB', 20, .0002) for q, w in ((V((.150, -.226, .249)), (-.86, -.57, 0)), (V((.050, -.270, .250)), (-1, -.28, 0)))], ring(a + V((.0015, 0, -.006)), (.12, 0, -1), .0136, .0080, .026, 'mach_alu', 28, .001), ring(JS + V((.032, 0, 0)), X, .0136, .0080, .026, 'mach_alu', 28, .001))
    if EARLY: ci = V((-.334, CY, .545)); part('co_ac_pipe_discharge', fitting(JD + V((.018, 0, 0)), (-1, 0, 0), .0062), tube(fillet_path([JD + V((.016, 0, 0)), JD + V((-.060, 0, 0)), (-.200, -.274, .254), (-.3365, -.274, .250), T(-.3365, -.452, .220), T(-.3365, -.452, .545), TILT @ (ci - V((.003, 0, 0))), TILT @ (ci + V((.006, 0, 0)))], .012, 7), .0062, 'mach_alu', 16, wall=.0010), ring(TILT @ (ci + V((-.001, 0, 0))), X, .0115, .0062, .008, 'mach_alu', 6, .0004))
    else:          # round the radiator and forward to the joint at the foot of the condenser
        e = TILT @ V((-.2200, CY - .0290, .2500)); part('co_ac_pipe_discharge', fitting(JD + V((.018, 0, 0)), (-1, 0, 0), .0062), tube(fillet_path([JD + V((.016, 0, 0)), JD + V((-.060, 0, 0)), (-.200, -.274, .254), (-.3365, -.274, .250), T(-.3365, -.452, .222), T(-.3365, CY - .0290, .2500), e + V((.006, 0, 0))], .012, 7), .0062, 'mach_alu', 16, wall=.0010), fitting(e - V((.010, 0, 0)), X, .0062))
    t = DR + V((0, 0, .214)); _at[0] = TILT
    if EARLY: q = V((-.3240, CY - .0160, .2850)); part('co_ac_pipe_condenser_drier', fitting(q + V((-.004, 0, 0)), X, .0045), tube(fillet_path([q - V((.002, 0, 0)), q + V((-.022, 0, 0)), q + V((-.022, -.0240, .012)), (-.246, -.5050, .3000), (-.246, -.516, .549), t + V((.012, 0, 0))], .009, 7), .0048, 'mach_alu', 14, wall=.0010), fitting(t + V((.034, 0, 0)), (-1, 0, 0), .0045))          # from the lower right end up to the drier's head
    else: part('co_ac_pipe_condenser_drier', ring((-.308, CY - .0160, .2920), Y, .0100, .0045, .008, 'mach_alu', 6, .0004), tube(fillet_path([(-.308, CY - .0120, .2920), (-.308, CY - .0400, .2920), (-.262, CY - .0480, .2920), (-.172, CY - .0400, .4110), (-.160, CY - .0350, .4350), (-.160, CY - .0180, .5200), (-.160, CY - .0180, .5490), (-.224, CY - .0180, .5490), (-.250, CY - .0460, .5490), t + V((.012, 0, 0))], .009, 7), .0048, 'mach_alu', 14, wall=.0010), fitting(t + V((.034, 0, 0)), (-1, 0, 0), .0045), ring((-.2480, CY - .0468, .3105), V((.090, .008, .119)), .0085, .0049, .014, 'rubber', 20, .0006))          # slants up across the condenser, as seen in the mouth, and passes behind the horn's bracket; where it meets the drier is an estimate
    _at[0] = None; t = TILT @ t; lq = [t + V((-.012, 0, 0)), T(-.3400, -.516, .549), T(-.3400, -.505, .564), T(-.3400, -.400, .564), (-.339, -.330, .582), (-.3335, -.262, .5635), (-.3335, -.050, .5635), (-.337, .012, .5315), (-.337, .150, .5315), (-.337, .203, .5355), (-.3365, .213, .600), (-.330, .300, .690), (-.262, FIREWALL_Y - .065, .690), (-.245, FIREWALL_Y - .035, .690), (-.245, FIREWALL_Y + .051, .690)]; part('co_ac_pipe_liquid', fitting(t + V((-.034, 0, 0)), X, .0045), tube(fillet_path(lq, .025, 7), .0048, 'mach_alu', 14, wall=.0010), box((-.3395, -.368, .5860), (.018, .024, .018), 'mach_alu', .0015), service_port((-.3375, -.312, .5772), (-.1, 0, 1), .0055, 'lens_red'), box((-.3375, -.312, .5772), (.013, .018, .013), 'mach_alu', .001))
    q = V((-.3485, -.368, .5860)); W = V((-1, 0, 0)); hx = [q + V((0, .012 * C(TAU * k / 6), .012 * S(TAU * k / 6))) for k in range(6)]; part('co_ac_switch', loft([hx, [p + W * .008 for p in hx]], 'brass'), lathe([(.008, 0), (.008, .0110), (.024, .0110), (.027, .0070), (.027, 0)], q, W, 28, 'black_plastic'), tube(smooth_path([q + W * .026, q + W * .038 + V((0, -.008, 0)), q + W * .040 + V((0, -.032, 0))], 5), .0030, 'black_plastic', 10), plug(q + W * .040 + V((0, -.032, 0)), (0, -1, 0), Z, .018, .012, .020))
    sq = [JS + V((.016, 0, 0)), JS + V((-.060, 0, 0)), (-.190, -.302, .250), (-.318, -.302, .250), (-.318, -.302, .560), (-.3205, -.255, .568), (-.3205, -.195, .567), (-.3205, -.150, .551), *([(-.3205, .045, .551), (-.3220, .090, .574), (-.3220, .190, .574), (-.3220, .248, .580)] if NB else [(-.3205, -.045, .551), (-.324, .020, .576), (-.3220, .190, .583), (-.3220, .248, .586)]), (-.3220, .284, .636), (-.306, FIREWALL_Y - .065, .655), (-.285, FIREWALL_Y - .035, .660), (-.285, FIREWALL_Y + .051, .660)]; part('co_ac_pipe_suction', fitting(JS + V((.018, 0, 0)), (-1, 0, 0), .0080), tube(fillet_path(sq, .022, 7), .0080, 'mach_alu', 18, wall=.0010), service_port((-.3223, .165, SZ), (-.15, 0, 1), .0062), box((-.3223, .165, SZ), (.0165, .020, .017), 'mach_alu', .0015), tube([(-.3220, .186, .5742), (-.3220, .203, .5754), (-.3220, .221, .5772)] if NB else [(-.3220, .186, .5828), (-.3220, .203, .5837), (-.3220, .221, .5846)], .0108, 'rubber', 18, wall=.0026))
    rg = lambda s, a: ring(s, Y, a + .0025, a, .012, 'zinc', 24, .0004)
    part('co_ac_clips', rg((-.3205, -.100, .551), .0079), rg((-.3335, -.100, .5635), .0047), rg((-.3232 if not NB else -.3221, .140, SZ - .0008), .0079), rg((-.337, .140, .5315), .0047), box((-.3347, .140, .5580), (.0018, .012, .0420), 'zinc', .0003))
    part('co_ac_grommet', plate(rrect(.080, .072, .016, 5, -.265, .675), .010, (0, FIREWALL_Y, 0), X, Z, [(-.285, .660, .0078), (-.245, .690, .0046)], 'rubber', .002))
ac_lines()

HY, HZ = FIREWALL_Y - .530, .018; FW = FIREWALL_Y - HY; _at[0] = Matrix.Translation((0, HY, HZ))          # these units are written in a frame of their own and moved into the car, below the water box and above the tunnel
# ================================================================== under the dash: heater unit, cooling unit, blower
def bolt_flange(p, n, m='white_plastic'): return bolt(p, n, .005, .012, 'zinc')
def case(outline, x0, x1, t, material, solid, end=None, holes=()):
    """Moulded half case: walls along the outline (y, z) for the segments listed in `solid`, an end wall at x = end."""
    o = []; n = len(outline); cy, cz = [sum(p[i] for p in outline) / n for i in (0, 1)]
    for i in solid:
        a, b = outline[i], outline[(i + 1) % n]; d = V((0, b[0] - a[0], b[1] - a[1])).normalized(); up = V((1, 0, 0)).cross(d); up = up if up.dot(V((0, a[0] - cy, a[1] - cz))) > 0 else -up; xm = (x0 + x1) / 2
        A, B = V((xm, *a)) - up * t / 2, V((xm, *b)) - up * t / 2; o.append(bar(A - d * .0006, B + d * .0006, abs(x1 - x0), t, up, material, .0006))
        k = 1 if x0 == 0 or x1 == 0 else 0
        if k: xs = .003 if x1 > 0 else -.003; o.append(bar(V((xs, *a)) + up * .0025, V((xs, *b)) + up * .0025, .006, .005, up, material, .0008))
        for r in range(1, max(2, int((V((0, *b)) - V((0, *a))).length / .035))):
            f = r / max(2, int((V((0, *b)) - V((0, *a))).length / .035)); q = V((xm, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); o.append(bar(q - X_ * abs(x1 - x0) * .42 + up * .0012, q + X_ * abs(x1 - x0) * .42 + up * .0012, .0022, .003, up, material, .0005))
    if end is not None: o.append(plate(outline, t, (end - math.copysign(t / 2, end), 0, 0), Y, Z, holes, material, .0006))
    return o
HO = [(.628, .492), (.628, .735), (.664, .795), (.752, .795), (.812, .760), (.834, .615), (.806, .505), (.728, .488)]
def door(p, x0, x1, way, l, name, foam=True):
    way = V(way).normalized(); p = V(p); u = V(X); c = p + way * (l / 2 + .003); o = [cyl((x0 - .006, p.y, p.z), (x1 + .006, p.y, p.z), .0032, 'steel', 14), bar(V((x0 + .002, c.y, c.z)), V((x1 - .002, c.y, c.z)), l, .0024, u.cross(way), 'grey_plastic', .0006)]
    if foam: n = u.cross(way); o += [bar(V((x0 + .003, c.y, c.z)) + n * s * .0030, V((x1 - .003, c.y, c.z)) + n * s * .0030, l - .004, .0036, n, 'rubber', .0010) for s in (-1, 1)]
    o.append(cyl((x0 - .004, p.y, p.z), (x1 + .004, p.y, p.z), .0050, 'grey_plastic', 16)); part(name, *o)
def heater():
    xl, xr = .112, -.112; t = .0025; m = 'white_plastic'; core = [(.6400, .660), (.6400, .515), (.6750, .515), (.6750, .660)]; cv = [(q[0], q[1]) for q in core]
    lh = case(HO, 0, xl, t, m, (0, 1, 3, 5, 7), xl, [[(.636, .508), (.680, .508), (.680, .668), (.636, .668)]]); rh = case(HO, xr, 0, t, m, (0, 1, 3, 5, 7), xr, [round_poly([(.632, .545), (.715, .545), (.715, .705), (.632, .705)], .008)])
    for s, o in ((1, lh), (-1, rh)):
        X0 = xl if s > 0 else xr; o += [bar(V((X0 * .5, *a)), V((X0 * .5, *b)), abs(X0), .0022, up, m, .0005) for a, b, up in (((.683, .508), (.683, .640), Y), ((.683, .660), (.740, .690), Z))]          # inner walls: air past the core and through it
        o += [box((X0 * .98, .700, .803), (.026, .022, .010), m, .002), bolt((X0 * .98, .700, .808), Z, .006, .012), box((X0 * .9, .627, .640), (.030, .008, .030), m, .002)]
        o.append(join([box((s * .0085, y, z), (.004, .012, .012), 'steel', .0008) for y, z in ((.700, .7975), (.824, .690), (.6255, .600))]))
    fr = lambda zs, m_: [bar(V((xr + .004, *a)), V((xl - .004, *a)), .012, .010, up, m_, .002) for a, up in zs]; part('co_heater_case_l', *lh); part('co_heater_case_r', *rh); rim = []          # foam round the air outlets
    for a, b in ((HO[2], HO[3]), (HO[4], HO[5]), (HO[6], HO[7])):
        for p in (a, b): rim.append(cyl((xr + .002, *p), (xl - .002, *p), .0055, 'rubber', 12))
        for x in (xr + .004, xl - .004): rim.append(cyl((x, *a), (x, *b), .0055, 'rubber', 12))
    part('co_heater_seals', *rim); part('co_heater_clips', *[box((0, y, z), (.024, .009, .009), 'steel', .0015) for y, z in ((.6235, .560), (.6235, .700), (.784, .7825), (.823, .737), (.768, .4965))])
    n = 15; z0, z1 = .518, .657; pz = (z1 - z0) / n; ym = .6575; hx = .092; o = [boxes([((0, ym, z0 + pz * (k + .5)), (2 * hx, .028, .0022)) for k in range(n)], 'cast_alu'), ribbon([((-hx, ym - .0145, z0 + pz * (k + .5) + .0011), X, 2 * hx, Z, pz - .0022, Y, .029, .0026) for k in range(n - 1)], 'cast_alu')]
    o += [box((0, ym, z), (2 * hx, .030, .0018), 'cast_alu', .0005) for z in (z0 + .0005, z1 - .0005)]; o += [loft([[V((x, ym + a, (z0 + z1) / 2 + b)) for a, b in rrect(.034 * k, (z1 - z0 + .004) * k2, .009, 4)] for x, k, k2 in q], 'cast_alu') for q in (((-hx - .012, .6, .94), (-hx - .010, .9, .985), (-hx + .001, 1, 1)), ((hx - .001, 1, 1), (hx + .014, 1, 1), (hx + .020, .9, .985), (hx + .022, .6, .94)))]
    ports = [V((hx + .020, ym, z)) for z in (.625, .550)]; o += [cyl(p, p + V((.012, 0, 0)), .0110, 'cast_alu', 24, bevel=.001) for p in ports]; part('co_heater_core', *o)
    part('co_heater_core_foam', *[boxes([((x, ym + s * .0185, (z0 + z1) / 2), (.008, .004, z1 - z0 + .010)), ((x, ym, (z0 + z1) / 2 + s * (z1 - z0 + .008) / 2), (.008, .040, .004))], 'rubber') for x in (-hx + .004, hx - .006) for s in (-1, 1)])
    for i, (p, (hx_, hz_)) in enumerate(zip(ports, [(a, b - HZ) for a, b in HEATER_PIPES])):
        s = p + V((.004, 0, 0)); part(f'co_heater_pipe_{i + 1}', tube(fillet_path([s, V((hx_ + .010 + .012 * i, ym, p.z)), V((hx_, ym - .004, hz_ - .002)), V((hx_, FW - .034, hz_))], .016, 8), .0085, 'cast_alu', 20, wall=.001), bead((hx_, FW - .026, hz_), Y, .0085, 'cast_alu'), ring(p + V((.014, 0, 0)), X, .0125, .0085, .004, 'rubber', 28, .0012), box(p + V((.020, 0, .014)), (.012, .020, .003), 'zinc', .0006), bolt(p + V((.020, .0, .0155)), Z, .004, .010, 'zinc'))
    cx = .1310; part('co_heater_core_cover', plate(rrect(.050, .172, .008, 5, .659, .588), .0025, (.1140, 0, 0), Y, Z, [(ports[0].y, ports[0].z, .0150), (ports[1].y, ports[1].z, .0150)], m, .0006), *[bar((.119, y, .512), (.119, y, .664), .008, .003, Y, m, .0008) for y in (.6365, .6815)], *[bolt((.1155, .659, z), X, .004, .010, 'zinc') for z in (.508, .668)])
    a, b = xr + t + .002, xl - t - .002
    D = lambda name, y, z, w, l: door((0, y, z), a, b, w, l, name)
    D('co_door_mix_1', .7000, .6640, (0, -.62, .78), .060); D('co_door_mix_2', .7000, .5200, (0, .25, 1), .112); D('co_door_defrost', .6680, .7880, (0, 1, .03), .078); D('co_door_vent', .8080, .7520, (0, .16, -1), .066); D('co_door_foot_1', .8250, .6760, (0, .10, -1), .052); D('co_door_foot_2', .7980, .5080, (0, -1, -.16), .064)
    lv = lambda x, p, w, l: (V((x, *p)), V((x, *p)) + V((0, *w)) * l); o = []; x = xl + .0095          # levers on the left end: air direction
    P = {k: V((x, *p)) for k, p in dict(d=(.668, .788), v=(.808, .752), f1=(.825, .676), f2=(.798, .508), cam=(.742, .590)).items()}; pins = [P['cam'] + V((0, .030 * C(q), .030 * S(q))) for q in (1.9, .5, -1.0)]
    o += [plate([(P['cam'].y + r_ * C(q), P['cam'].z + r_ * S(q)) for q, r_ in [(TAU * k / 30, .024 + .014 * max(0, C(TAU * k / 30 * 1.5)) ** 2) for k in range(30)]], .0025, P['cam'] * 1 + V((-P['cam'].x * 0, -P['cam'].y, -P['cam'].z)), Y, Z, [(P['cam'].y + .016, P['cam'].z + .012, .003)], 'zinc', .0004), bolt(P['cam'] + V((.0013, 0, 0)), X, .006, .012, 'zinc')]
    for k, pn, w in (('d', pins[0], (.3, -1)), ('v', pins[1], (-1, -.3)), ('f2', pins[2], (-1, .5))):
        tip = P[k] + V((0, *w)).normalized() * .024; o += [bar(P[k], tip, .010, .0024, X, 'white_plastic', .0008), cyl(P[k] - V((.0025, 0, 0)), P[k] + V((.004, 0, 0)), .0058, 'white_plastic', 18), tube(smooth_path([tip + V((.0035, 0, 0)), (tip + pn) / 2 + V((.0045, .003, 0)), pn + V((.0035, 0, 0))], 6), .0015, 'zinc', 8)]
    tip = P['f1'] + V((0, -.020, -.006)); o += [bar(P['f1'], tip, .010, .0024, X, 'white_plastic', .0008), tube([tip + V((.003, 0, 0)), P['v'] + V((.003, -.020, -.010))], .0015, 'zinc', 8)]; part('co_heater_levers_mode', *o); o = []; x = xr - .0070
    m1, m2 = V((x, .700, .664)), V((x, .700, .520)); t1, t2 = m1 + V((0, .026, -.006)), m2 + V((0, .026, .010)); o = [bar(m1, t1, .010, .0024, X, 'white_plastic', .0008), bar(m2, t2, .010, .0024, X, 'white_plastic', .0008), tube([t1 - V((.003, 0, 0)), t2 - V((.003, 0, 0))], .0015, 'zinc', 8)] + [cyl(q - V((.004, 0, 0)), q + V((.0030, 0, 0)), .0058, 'white_plastic', 18) for q in (m1, m2)]; o.append(box(t1 + V((0, .010, .008)), (.004, .014, .010), 'steel', .0008)); part('co_heater_levers_mix', *o)
heater()
def cooling_unit():
    x0, x1 = -.408, -.120; m = 'black_plastic'; t = .0025; zc = .640; q = lambda z, dx, y0, y1: [V((x, y, z)) for x, y in round_poly([(x0 + dx, y0), (x1 - dx, y0), (x1 - dx, y1), (x0 + dx, y1)], .014, 4)]
    def shell(rows, inner): return loft(rows + inner[::-1], m, closed=False, cap=False)
    def tub(levels, flip):          # open box: outside levels, then the same moved in by the wall
        out = [q(z, dx, a, b) for z, dx, a, b in levels]; inn = [q(z + (t if i == len(levels) - 1 else 0) * flip, dx + t, a + t, b - t) for i, (z, dx, a, b) in enumerate(levels)]; rows = out + inn[::-1]; n = len(rows[0]); vs = [p for r in rows for p in r]; k = len(rows); fs = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + (j + 1) % n, ((i + 1) % k) * n + j) for i in range(k) if i != len(levels) - 1 for j in range(n)]; a, b = len(levels) - 1, len(levels); fs += [tuple(a * n + j for j in range(n)), tuple(b * n + j for j in range(n))[::-1]]; o = new('tub', vs, fs, m); fix_normals(o); return o
    up = tub([(zc + .0004, 0, .624, .806), (zc + .075, .002, .626, .804), (zc + .110, .014, .640, .770), (zc + .118, .024, .650, .758)], -1); lo = tub([(zc - .0004, 0, .624, .806), (zc - .080, .004, .628, .800), (zc - .112, .016, .650, .784), (zc - .116, .030, .668, .770)], 1)
    side = lambda x, z: box((x, .690, z), (.030, .088, .150), m, 0)
    for o in (up, lo): cut(o, [box((x0, .690, .6225), (.030, .088, .114), m, 0), side(x1, .660)])
    fl = lambda z: plate(round_poly([(x0 - .005, .619), (x1 + .005, .619), (x1 + .005, .811), (x0 - .005, .811)], .016, 4), .004, (0, 0, z), X, Y, [round_poly([(x0 + .0015, .6255), (x1 - .0015, .6255), (x1 - .0015, .8045), (x0 + .0015, .8045)], .013, 4)], m, .0008)
    ribs = lambda s: [box((x, .806 - .003, zc + s * .040), (.0025, .006, .070), m, .0006) for x in (-.36, -.31, -.26, -.21, -.16)]; part('co_evap_case_top', up, fl(zc + .0025), *ribs(1), box((-.262, .700, zc + .116), (.026, .003, .032), m, .001), bolt((-.262, .7015, zc + .124), Y, .006, .014)); part('co_evap_case_bottom', lo, fl(zc - .0025), *ribs(-1), box((-.262, .775, zc - .125), (.026, .003, .036), m, .001), bolt((-.262, .7765, zc - .134), Y, .006, .014), tube([(-.262, .690, zc - .114), (-.262, .690, zc - .136)], .0090, m, 20, wall=.0015)); part('co_evap_clips', *[box((x, y, zc), (.016, .006, .020), 'steel', .0015) for x in (-.34, -.20) for y in (.6165, .8135)])
    part('co_evap_drain', rhose([(-.262, .690, zc - .122), (-.262, .690, zc - .150), (-.262, .668, zc - .186), (-.262, .612, zc - .204), (-.262, .578, zc - .206)], .0112, clamp=False, wall=.002, material='rubber'))
    # evaporator: one flat tube folded back and forth, fins between
    ex0, ex1 = -.372, -.158; ez0, ez1 = .552, .738; ey, ed = .716, .070; n = 8; px = (ex1 - ex0) / n; flat = .0050; pth = []
    for k in range(n + 1):
        x = ex0 + px * k; a, b = (ez0, ez1) if k % 2 == 0 else (ez1, ez0); pth.append((x, a)); pth.append((x, b))
        if k < n: s = 1 if b > a else -1; pth += [(x + px / 2 * (1 - C(q)), b + s * px / 2 * S(q)) for q in [math.pi * j / 8 for j in range(1, 8)]]
    vs, fs = [], []; N = len(pth)
    for i, (x, z) in enumerate(pth):
        a, b = pth[max(0, i - 1)], pth[min(N - 1, i + 1)]; d = V((b[0] - a[0], 0, b[1] - a[1])).normalized(); nn = V((-d.z, 0, d.x)) * flat / 2; vs += [V((x, ey - ed / 2, z)) + nn, V((x, ey + ed / 2, z)) + nn, V((x, ey + ed / 2, z)) - nn, V((x, ey - ed / 2, z)) - nn]
    for i in range(N - 1): fs += [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for j in range(4)]
    fs += [(3, 2, 1, 0), tuple(4 * (N - 1) + j for j in range(4))]; tb = new('serp', vs, fs, 'cast_alu'); fix_normals(tb); inz, outz = pth[0], pth[-1]
    part('co_evaporator', tb, ribbon([((ex0 + px * k + flat / 2, ey - ed / 2 + .001, ez0 + .004), Z, ez1 - ez0 - .008, X, px - flat, Y, ed - .002, .0030) for k in range(n)], 'cast_alu'), *[cyl((x, ey - ed / 2 - .004, z), (x, ey + ed / 2 + .002, z), .0085, 'cast_alu', 20, bevel=.001) for x, z in (inz, outz)])
    oy = ey - ed / 2 - .004; ov = V((outz[0], oy, outz[1])); su = V((-.2796, .626, .688)); part('co_evap_pipe_out', tube(smooth_path([ov + V((0, .004, 0)), ov + V((0, -.012, 0)), V((-.200, .667, .716)), V((-.262, .667, .697)), su + V((0, .026, 0)), su + V((0, .004, 0))], 8), .0085, 'cast_alu', 18), tube(smooth_path([V((-.230, .667, .7068)), V((-.246, .667, .7020)), V((-.262, .667, .6970))], 8), .0125, 'rubber', 18, wall=.0035), fitting(su + V((0, .018, 0)), (0, -1, 0), .0080))
    v = V((inz[0] + .020, .650, inz[1] + .034)); part('co_expansion_valve', cyl(v - V((0, 0, .018)), v + V((0, 0, .012)), .0100, 'brass', 24, bevel=.001), lathe([(.012, 0), (.012, .0095), (.017, .0095), (.018, .0190), (.023, .0190), (.026, .0120), (.027, 0)], v, Z, 32, 'steel'), cyl(v, v + V((.020, 0, .0)), .0070, 'brass', 20), fitting(v + V((.034, 0, 0)), (-1, 0, 0), .0045, 'brass'), tube(smooth_path([v - V((0, 0, .016)), v - V((.004, 0, .034)), V((inz[0], .664, inz[1] - .002)), V((inz[0], oy + .004, inz[1]))], 6), .0062, 'cast_alu', 14), fitting(v - V((0, 0, .034)), Z, .0060, 'brass'))
    b0 = V((-.222, .6535, .7093)); part('co_expansion_bulb', tube(smooth_path([v + V((0, 0, .027)), v + V((.004, .0, .045)), v + V((.040, .002, .060)), v + V((.046, .003, .036)), v + V((.020, .002, .040)), v + V((.045, .001, .080)), b0 + V((-.020, .0, .006)), b0], 7), .0012, 'copper', 8), cyl(b0, b0 + V((.030, .001, .0092)), .0055, 'copper', 16, bevel=.001))
    li = V((-.2380, .626, .718)); part('co_evap_pipe_in', tube(smooth_path([li + V((0, .004, 0)), li + V((0, .010, 0)), V((-.255, .6405, .690)), V((-.290, .6410, .615)), v + V((.044, 0, .002)), v + V((.024, 0, 0))], 8), .0048, 'cast_alu', 14), fitting(li + V((0, .018, 0)), (0, -1, 0), .0045))
    s = V((-.318, .700, zc + .112)); part('co_thermoswitch', box(s + V((0, 0, .013)), (.040, .024, .016), m, .002), box(s + V((0, 0, .004)), (.052, .014, .002), 'zinc', .0004), *[bolt(s + V((x, 0, .005)), Z, .004, .010, 'zinc', False) for x in (-.023, .023)], plug(s + V((-.020, 0, .013)), (-1, 0, 0), Z, .016, .011, .016), tube(smooth_path([s + V((.012, .010, .008)), s + V((.012, .024, .004)), s + V((.010, .044, -.022)), V((-.300, ey + ed / 2 + .006, .725)), V((-.300, ey + ed / 2 + .002, .690)), V((-.300, ey + .010, .672))], 7), .0011, 'copper', 8))
    part('co_evap_foam', boxes([(((ex0 + ex1) / 2, ey, z), (ex1 - ex0 + .012, ed + .010, .006)) for z in (ez0 - .0165, ez1 + .0165)] + [((x, ey, (ez0 + ez1) / 2), (.006, ed + .010, ez1 - ez0 + .038)) for x in (ex0 - .008, ex1 + .008)], 'rubber'))
    for nm, x, y0, y1, z0, z1 in (('co_seal_plate_heater', -.1083, .642, .724, .572, .743), ('co_seal_plate_blower', -.4180, .642, .738, .566, .680)): part(nm, plate(round_poly([(y0 - .008, z0 - .008), (y1 + .008, z0 - .008), (y1 + .008, z1 + .008), (y0 - .008, z1 + .008)], .010), (.0150 if x > -.2 else .0170), (x, 0, 0), Y, Z, [round_poly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], .006)], 'black_plastic', .0008))
_at[0] = Matrix.Translation((-.414 * .04, FIREWALL_Y - .575, .0134)) @ Matrix.Diagonal((.96, 1, .94, 1)); cooling_unit(); _at[0] = Matrix.Translation((-.008, .532 - .720, -.035))
def blower():
    c = V((-.535, .715, 0)); z0, z1 = .545, .618; m = 'black_plastic'; t = .0025; rw = .0700; n = 60
    def sp(k, off=0):          # spiral casing: the way out widens towards the evaporator side (+x)
        a = TAU * k / n; return .0780 + .0300 * k / n + off, a
    pts = [(c.x + r * C(math.pi * .5 + a), c.y + r * S(math.pi * .5 + a)) for r, a in (sp(k) for k in range(n + 1))]; pts = [p for p in pts]          # starts at the rear, turns towards the outside, the front, and out to +x
    k_out = [i for i, p in enumerate(pts) if i > 40 and p[0] > c.x + .030][0]; outer = pts[:k_out + 1]; ex = -.4175; outline = outer + [(ex, outer[-1][1]), (ex, .738), (c.x + .074, .751), (c.x + .030, c.y + .082)]
    inn = [(p[0] + (c.x - p[0]) * t / .09, p[1] + (c.y - p[1]) * t / .09) for p in outer] + [(ex, outer[-1][1] + t), (ex, .738 - t), (c.x + .074 - t * .7, .751 - t * .7), (c.x + .030 - t * .5, c.y + .082 - t)]
    nn = len(outline); vs = [V((*p, z)) for z in (z0, z1) for p in outline] + [V((*p, z)) for z in (z0, z1) for p in inn]; fs = []
    for k in range(nn):
        j = (k + 1) % nn; op = outline[k][0] == ex and outline[j][0] == ex
        if op: continue
        fs += [(k, j, nn + j, nn + k), (2 * nn + k, 3 * nn + k, 3 * nn + j, 2 * nn + j), (k, 2 * nn + k, 2 * nn + j, j), (nn + k, nn + j, 3 * nn + j, 3 * nn + k)]
    ia, ib = [i for i in range(nn) if outline[i][0] == ex]; fs += [(q, nn + q, 3 * nn + q, 2 * nn + q) for q in (ia, ib)]
    wall = new('scroll', vs, fs, m); fix_normals(wall); mh = (c.x, c.y, .0470); part('co_blower_scroll', wall, plate(outline, t, (0, 0, z0 + t / 2), X, Y, [mh], m, .0006), *[cyl((c.x + .1 * C(a), c.y + .1 * S(a), z0 + .002), (c.x + .1 * C(a), c.y + .1 * S(a), z1 - .002), .0040, m, 12) for a in (1.9, 2.8, 3.7, 4.4)], *[box((c.x + .092 * C(a), c.y + .092 * S(a), (z0 + z1) / 2), (.010, .003, z1 - z0 - .006), m, .0006, rot=rotm('Z', math.degrees(a))) for a in [2.0 + .22 * k for k in range(12)]])
    part('co_blower_plate', plate(outline, t, (0, 0, z1 + t / 2 + .0002), X, Y, [(c.x, c.y, .0580)], m, .0006), lathe([(-.010, .0525), (-.010, .0545), (.002, .0600), (.002, .0580)], (c.x, c.y, z1), Z, 48, m, closed=True))
    zb, zt = z1 + t + .0006, .772; y0, y1 = .640, .800; xa, xb = c.x - .080, c.x + .080; o = [box((xa + t / 2, (y0 + y1) / 2, (zb + zt - .02) / 2), (t, y1 - y0, zt - .02 - zb), m, .0006), box((xb - t / 2, (y0 + y1) / 2, (zb + zt - .02) / 2), (t, y1 - y0, zt - .02 - zb), m, .0006), box((c.x, y0 + t / 2, (zb + zt - .02) / 2), (xb - xa, t, zt - .02 - zb), m, .0006)]
    gx = [xa + .006 + (xb - xa - .012) * k / 10 for k in range(11)]; gz = [zb + .003 + (zt - .030 - zb) * k / 8 for k in range(9)]; o += [boxes([((x, y1 - .002, (gz[0] + gz[-1]) / 2), (.0026, .004, gz[-1] - gz[0])) for x in gx] + [((c.x, y1 - .002, z), (xb - xa, .004, .0026)) for z in gz], m)]
    rows = [[V((c.x + x, (y0 + y1) / 2 + y, z)) for x, y in rrect(w, h, r_, 6)] for z, w, h, r_ in ((zt - .022, .160, .160, .004), (zt - .010, .154, .150, .020), (zt, .150, .136, .040), (zt, .144, .130, .037), (zt - .011, .148, .144, .018), (zt - .022, .155, .155, .002))]; o.append(loft(rows, m, closed=True)); o += [box((c.x + s * .070, y1 + .004, zt - .012), (.018, .010, .003), m, .0006) for s in (-1, 1)]; o += [box((c.x - .02, y1 + .003, zt - .016), (.022, .003, .034), m, .001), bolt((c.x - .02, y1 + .0045, zt - .008), Y, .006, .014)]; part('co_blower_intake', *o); rr_ = [V((c.x + x, (y0 + y1) / 2 + y, zt + .004)) for x, y in rrect(.147, .133, .038, 8)]; part('co_blower_seal', tube(rr_, .0055, 'rubber', 10, closed=True))
    p = V((0, .720, zt - .020)); d = V((0, .985, -.17)); L0 = .076; part('co_door_recirc', cyl((xa + .003, p.y, p.z), (xb + .012, p.y, p.z), .0032, 'steel', 14), bar(V((xa + .006, p.y + .038 * d.y, p.z + .038 * d.z)), V((xb - .006, p.y + .038 * d.y, p.z + .038 * d.z)), L0 - .006, .0060, V(X).cross(d), 'rubber', .0015), cyl((xa + .005, p.y, p.z), (xb - .005, p.y, p.z), .0052, 'grey_plastic', 16)); lx = V((xb + .010, p.y, p.z)); part('co_blower_lever', bar(lx, lx + V((0, .026, -.020)), .011, .0026, X, 'white_plastic', .0008), cyl(lx - V((.006, 0, 0)), lx + V((.004, 0, 0)), .0062, 'white_plastic', 18), cyl(lx + V((0, .024, -.0185)), lx + V((.007, .024, -.0185)), .0020, 'zinc', 10), box(lx + V((-.004, .040, -.034)), (.010, .014, .010), 'steel', .0008))
    w = []; nb = 43; zw0, zw1 = z0 + .008, z1 - .006          # squirrel-cage wheel
    for k in range(nb):
        a0 = TAU * k / nb; row = []
        for z in (zw0, zw1): row.append([V((c.x + r_ * C(a0 + b), c.y + r_ * S(a0 + b), z)) for r_, b in ((.0580, 0), (.0615, .030), (.0655, .078), (.0695, .150))])
        w.append(thin(sheet(row, 0, m, subdiv=0), .0010))
    w += [lathe([(zw1 - .003, .0570), (zw1 - .003, .0700), (zw1, .0700), (zw1, .0570)], (c.x, c.y, 0), Z, 64, m, closed=True), lathe([(zw0 - .001, .0480), (zw0 - .001, .0700), (zw0 + .002, .0700), (zw0 + .003, .0580), (zw0 + .022, .0300), (zw0 + .026, .0140), (zw0 + .034, .0130), (zw0 + .034, .0032), (zw0 + .018, .0032), (zw0 + .018, .0130), (zw0 + .020, .0290), (zw0 + .001, .0560)], (c.x, c.y, 0), Z, 64, m, closed=True)]; part('co_blower_wheel', *w); part('co_blower_nut', nut((c.x, c.y, zw0 + .034), Z, .005, 'zinc'))
    mz = z0 - .044; part('co_blower_motorcap', lathe([(.0541, .0332), (.0541, .0345), (.056, .0345), (.060, .0300), (.060, .0070), (.0585, .0070), (.0585, .0290), (.0555, .0332)], (c.x, c.y, mz), Z, 48, 'zinc', closed=True)); part('co_blower_motor', lathe([(0, 0), (0, .0100), (.004, .0120), (.005, .0300), (.009, .0345), (.0540, .0345), (.0540, .0332), (.0095, .0332), (.0065, .0290), (.0055, .0110), (.0015, .0090), (.0015, 0)], (c.x, c.y, mz), Z, 48, 'zinc'), plate([(c.x + r_ * C(a), c.y + r_ * S(a)) for a, r_ in [(TAU * k / 60, .0500 + .0110 * max(0, C(3 * TAU * k / 60)) ** 6) for k in range(60)]], .0030, (0, 0, z0 - .0018), X, Y, [(c.x, c.y, .0346)] + [(c.x + .0555 * C(a), c.y + .0555 * S(a), .0024) for a in (0, TAU / 3, 2 * TAU / 3)], m, .0006), tube(smooth_path([(c.x - .034, c.y, mz + .040), (c.x - .046, c.y + .004, mz + .030), (c.x - .046, c.y + .006, mz + .010)], 6), .0045, 'rubber', 12, wall=.001), plug((c.x + .012, c.y + .024, mz + .004), (0, .3, -1), Y, .022, .012, .020)); part('co_blower_screws', *[bolt((c.x + .0555 * C(a), c.y + .0555 * S(a), z0 - .0033), (0, 0, -1), .004, .010, 'zinc') for a in (0, TAU / 3, 2 * TAU / 3)])
    A = armature((0, 0), .016, .042, .0245, .0025, 12, (.0445, .053, .010), (.003, .102)); arm = join(A); M = Matrix.Translation((c.x, c.y, mz)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); arm.data.transform(M); part('co_blower_armature', arm); part('co_blower_magnets', *[loft([[V((c.x + r_ * C(a0 + b), c.y + r_ * S(a0 + b), z)) for r_, s in ((.0330, 1), (.0262, -1)) for b in [s * (-1.1 + 2.2 * j / 8) for j in range(9)]] for z in (mz + .014, mz + .044)], 'steel_dark') for a0 in (0, math.pi)]); part('co_blower_brushes', boxes([((c.x, c.y + s * .0150, mz + .0487), (.0055, .0095, .0060)) for s in (-1, 1)], 'steel_dark'), boxes([((c.x, c.y + s * .0225, mz + .0487), (.0080, .0140, .0085)) for s in (-1, 1)], 'brass'))
    r = V((c.x + .092, .672, z0)); o = [box(r + V((0, 0, -.0018)), (.046, .040, .0032), 'black_plastic', .001), box(r + V((0, 0, -.009)), (.040, .024, .014), 'black_plastic', .002)] + [bolt(r + V((s * .019, .016 * s, -.0032)), (0, 0, -1), .004, .010, 'zinc') for s in (-1, 1)]; o += [boxes([(r + V((-.014 + .0093 * k, 0, .012)), (.0014, .003, .028)) for k in range(4)], 'steel')]; o += [spring(r + V((-.014 + .0093 * k, 0, .022 - .003 * k)), r + V((-.0047 + .0093 * k, 0, .022 - .003 * k)), .0042 - .0004 * k, .0009, 5 - k, 'steel', 6) for k in range(3)]; o.append(cyl(r + V((-.012, .006, .010)), r + V((-.002, .006, .010)), .0018, 'white_plastic', 10)); o += [plug(r + V((-.010, 0, -.015)), (0, 0, -1), Y, .026, .016, .014, 4), plug(r + V((.013, 0, -.015)), (0, 0, -1), Y, .010, .012, .012, 1)]; part('co_blower_resistor', *o)
blower()
if NB: _at[0] = None; _f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cooling_nb.py'); exec(compile(open(_f).read(), _f, 'exec'))
export('cooling')
