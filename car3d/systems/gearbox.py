"""System `gearbox` (gb_): clutch, clutch hydraulics, 5-speed gearbox M15M-D with its whole gear train, shift linkage and lever.
Shapes are read off the section drawings in Mazda's manuals. Across the shafts the scale comes from the 6306 input bearing, the 15 mm shaft nose
and the 68.5 mm shaft distance; lengths are fitted to bell face and lever axis in hard.py (Mazda's side elevation).
P(x, d, z): millimetres, x to the car's left, d behind the bell housing face on the drawing's scale (lever axis = 860), z above the main shaft."""
from lib import *
from engine_if import BELL_BOLTS_BLOCK, BELL_BOLTS_PAN, BELL_DOWELS, FLYWHEEL_FACE_Y, CLUTCH_BOLT_R, STARTER
MM = .001; K = (SHIFT[1] - BELL_Y) / .860; AX = (0, 1, 0)
def P(x, d, z=0): return V((x * MM, BELL_Y + d * K * MM, MAIN_Z + z * MM))
def D(y): return (y - BELL_Y) / (K * MM)          # car y -> d
cos = lambda a: math.cos(math.radians(a)); sin = lambda a: math.sin(math.radians(a))
CZ = (COUNTER[1] - MAIN_Z) / MM; CD = -CZ           # countershaft below the main shaft
TEETH = {'in': (21, 38), '3': (25, 34), '2': (24, 23), '1': (26, 15), '5': (18, 40)}; REV = (27, 17, 13); REV_M = 3.1; HELIX = 26
# --- small builders, all along the car's y
def L(pr, x=0, z=0, mat='steel', seg=48, closed=False): return lathe([(d * K * MM, r * MM) for d, r in pr], P(x, 0, z), AX, seg, mat, 'l', closed)
def C(d0, d1, r, mat='steel', x=0, z=0, seg=32, b=.5, r2=None): return cyl(P(x, d0, z), P(x, d1, z), r * MM, mat, seg, 'c', b * MM, None if r2 is None else r2 * MM)
def R(d0, d1, ro, ri, mat='steel', x=0, z=0, seg=48, b=.4):
    b = min(b, (d1 - d0) / 3, (ro - ri) / 3); return L([(d0, ri + b), (d0, ro - b), (d0 + b, ro), (d1 - b, ro), (d1, ro - b), (d1, ri + b), (d1 - b, ri), (d0 + b, ri)], x, z, mat, seg, True)
def Bx(x, d, z, sx, sd, sz, mat='steel', b=1, rot=None): return box(P(x, d, z), (sx * MM, sd * K * MM, sz * MM), mat, b * MM, 2, 'b', rot)
def ry(a): return Matrix.Rotation(math.radians(a), 3, 'Y')     # turns z towards x
def ball(at, r, mat='steel_polished', seg=14): return lathe([(r * MM * math.sin(t), r * MM * math.cos(t)) for t in [math.radians(-90 + 30 * i) for i in range(7)]], at, (0, 1, 0), seg, mat, 'ball')
def zl(at, pr, mat, seg=40, closed=False, ax=(0, 0, 1)): return lathe([(a * MM, r * MM) for a, r in pr], at, ax, seg, mat, 'z', closed)
def turn(o, a, x=0, z=0): c = P(x, 0, z); apply(o); o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, 'Y') @ Matrix.Translation(-c)); return o
def rp(pair, k): return CD * TEETH[pair][k] / sum(TEETH[pair])
def lead(d_main, d0, d1, r): return -90 + math.degrees((d_main - (d0 + d1) / 2) * K * math.tan(math.radians(HELIX)) / r)      # keeps slanted teeth in mesh when the partner stands further along
def G(d0, d1, n, r, bore, hand, at, x=0, z=0, web=None, mat='steel', seg=5, gap=False, helix=HELIX):
    """gear with a tooth (or a gap) centred on angle `at`: 0 = car's left, 90 = down."""
    o = gear(P(x, (d0 + d1) / 2, z), AX, n, r * MM, (d1 - d0) * K * MM, bore * MM, hand * helix, mat, 'g', 3, None if not web else tuple(q * MM for q in web))
    return turn(o, at + (180 / n if gap else 0), x, z)
def teeth(d0, d1, n, rt, rr, ro, mat='steel', x=0, z=0, ph=0, slots=(), pt='', cham=.8):
    """toothed ring: tips rt, roots rr (rt < rr = teeth inside), smooth side ro. slots: (angle, half width, radius). pt: 'f' / 'r' = ends of the teeth pointed."""
    F = [(-.30, 0), (-.19, 1), (.19, 1), (.30, 0)]; N = n * 4; rows = [(d0, 'f'), (d0 + (1.8 if 'f' in pt else cham), ''), (d1 - (1.8 if 'r' in pt else cham), ''), (d1, 'r')]; A, B = [], []
    for d, e in rows:
        sharp = bool(e) and e in pt
        for k in range(n):
            for f, t in F:
                a = 360 * (k + (f * .15 if sharp and t else f) + ph) / n; r = rr + (rt - rr) * t * (.55 if e and not sharp else 1)
                for sa, hw, sr in slots:
                    if abs((a - sa + 180) % 360 - 180) < math.degrees(hw / abs(rr)): r = sr
                A.append(P(x + r * cos(a), d, z - r * sin(a))); B.append(P(x + ro * cos(a), d, z - ro * sin(a)))
    m = len(rows); q = m * N; B = B[:N] + B[-N:]; fs = [(q + k, q + N + k, q + N + (k + 1) % N, q + (k + 1) % N) for k in range(N)]
    for i in range(m - 1): fs += [(i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k) for k in range(N)]
    for i, b in ((0, q), (m - 1, q + N)): fs += [(i * N + k, i * N + (k + 1) % N, b + (k + 1) % N, b + k) for k in range(N)]
    return fix_normals(new('t', A + B, fs, mat))
def bearing(d0, d1, ro, ri, n, x=0, z=0, rollers=False):
    w = d1 - d0; t = ro - ri; m = (ro + ri) / 2; rb = t * .29; dm = (d0 + d1) / 2
    if rollers:
        o = [R(d0, d1, ro, ro - t * .2, 'steel_polished', x, z, 64), R(d0, d1, ri + t * .2, ri, 'steel_polished', x, z, 64)] + [C(d0 + 2, d1 - 2, rb, 'steel_polished', x + m * cos(360 * k / n), z + m * sin(360 * k / n), 12, .4) for k in range(n)]
        return join(o + [R(a, a + 1, m + rb * .7, m - rb * .7, 'steel_dark', x, z) for a in (d0 + .8, d1 - 1.8)])
    g = rb * .62; arc = [(dm + w * .5 * s / 4, rb * .55 * (1 - (s / 4) ** 2)) for s in (-3, -1.5, 0, 1.5, 3)][::-1]; o = []
    o.append(L([(d0 + .8, ro), (d1 - .8, ro), (d1, ro - .8), (d1, m + g)] + [(d, m + g + h) for d, h in arc] + [(d0, m + g), (d0, ro - .8)], x, z, 'steel_polished', 64, True))
    o.append(L([(d0 + .8, ri), (d1 - .8, ri), (d1, ri + .8), (d1, m - g)] + [(d, m - g - h) for d, h in arc] + [(d0, m - g), (d0, ri + .8)], x, z, 'steel_polished', 64, True))
    o += [ball(P(x + m * cos(360 * k / n), dm, z + m * sin(360 * k / n)), rb) for k in range(n)]
    return join(o + [R(dm + s * rb * .55 - .5, dm + s * rb * .55 + .5, m + rb * .45, m - rb * .45, 'brass', x, z, 48, .1) for s in (-1, 1)])
def needles(d0, d1, ri, ro, n, x=0, z=0):
    m = (ri + ro) / 2; r = (ro - ri) / 2 * .96; return join([C(d0 + 1, d1 - 1, r, 'steel_polished', x + m * cos(360 * k / n), z + m * sin(360 * k / n), 7, 0) for k in range(n)] + [R(a, a + 1, m + r * .8, m - r * .8, 'steel_dark', x, z, 48, .1) for a in (d0, d1 - 1)])
def snap(d, w, ro, ri, x=0, z=0, gap=24, mat='steel_dark'):
    A = [gap / 2 + (360 - gap) * k / 40 for k in range(41)]; return plate([(r * cos(a) * MM, r * sin(a) * MM) for r, q in ((ro, A), (ri, A[::-1])) for a in q], w * K * MM, P(x, d, z), material=mat, bevel=.0002, seg=1)
def bolts(L_, d, dia, length, out=1, mat='zinc_yellow'): return join([bolt(P(x, d, z), (0, out, 0), dia * MM, length * MM, mat) for x, z in L_])
def pinr(c, v, r=2.5): return tube([V(c) - V(v), V(c) + V(v)], r * MM, 'steel_dark', 14, wall=.0008)
# --- cast shells: a star shaped section (polar) at several stations, hollow
NP = 96
def pol(pts, c=(0, 0)):
    o = []
    for k in range(NP):
        a = TAU * k / NP; ux, uz = math.cos(a), math.sin(a); best = 0
        for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
            x0, z0, x1, z1 = x0 - c[0], z0 - c[1], x1 - c[0], z1 - c[1]; ex, ez = x1 - x0, z1 - z0; de = ux * ez - uz * ex
            if abs(de) < 1e-9: continue
            t = (x0 * ez - z0 * ex) / de; s = (x0 * uz - z0 * ux) / de
            if t > 0 and -1e-6 <= s <= 1 + 1e-6: best = max(best, t)
        o.append(best)
    return c, o
def oval(cx, cz, a, b, e=2.0, c=None):
    f = lambda v: math.copysign(abs(v) ** (2 / e), v); return pol([(cx + a * f(math.cos(t)), cz + b * f(math.sin(t))) for t in [TAU * k / 180 for k in range(180)]], c or (cx, cz))
class Cast:
    def __init__(s, secs, fn=P): s.q = secs; s.fn = fn
    def at(s, d):
        q = s.q
        if d <= q[0][0]: return q[0][1]
        for (a, A), (b, B) in zip(q, q[1:]):
            if a <= d <= b: t = (d - a) / (b - a) if b > a else 1; return tuple(A[0][i] + (B[0][i] - A[0][i]) * t for i in (0, 1)), [u + (w - u) * t for u, w in zip(A[1], B[1])]
        return q[-1][1]
    def pt(s, d, k, off=0): (cx, cz), r = s.at(d); a = TAU * k / NP; q = max(1, r[k % NP] + off); return s.fn(cx + q * math.cos(a), d, cz + q * math.sin(a))
    def shell(s, d0, d1, t=5, step=9, mat='cast_alu'):
        ds = sorted({d0, d1} | {q[0] for q in s.q if d0 < q[0] < d1}); fine = []
        for a, b in zip(ds, ds[1:]): m = max(1, round((b - a) / step)); fine += [a + (b - a) * i / m for i in range(m)]
        fine.append(d1); vs = [s.pt(d, k) for d in fine for k in range(NP)] + [s.pt(d, k, -t) for d in fine for k in range(NP)]; fs = []; m = len(fine); q = m * NP
        for i in range(m - 1):
            for k in range(NP): j = (k + 1) % NP; fs += [(i * NP + k, i * NP + j, (i + 1) * NP + j, (i + 1) * NP + k), (q + i * NP + k, q + (i + 1) * NP + k, q + (i + 1) * NP + j, q + i * NP + j)]
        for i in (0, m - 1):
            for k in range(NP): j = (k + 1) % NP; fs.append((i * NP + k, i * NP + j, q + i * NP + j, q + i * NP + k))
        return fix_normals(new('shell', vs, fs, mat))
    def hoop(s, d, h=5, w=5, sink=2):
        return loft([[s.pt(d - w / 2, k, -sink), s.pt(d - w * .28, k, h), s.pt(d + w * .28, k, h), s.pt(d + w / 2, k, -sink)] for k in range(NP)], 'cast_alu', closed=True)
    def rib(s, ang, d0, d1, h=5, w=5, sink=2, step=24):
        n = max(2, round((d1 - d0) / step)); secs = []; k = round(ang / 360 * NP) % NP
        for i in range(n + 1):
            d = d0 + (d1 - d0) * i / n; a = s.pt(d, k, -sink); b = s.pt(d, k, h); u = (b - a).normalized(); t = V((-u.z, 0, u.x)) if s.fn is P else V((-u.y, u.x, 0)); c = a + (b - a) * (1 if 0 < i < n else .55); f = a + (c - a) * .8
            secs.append([a - t * w * .6 * MM, f - t * w * .42 * MM, c - t * w * .3 * MM, c + t * w * .3 * MM, f + t * w * .42 * MM, a + t * w * .6 * MM])
        return loft(secs, 'cast_alu')
    def outline(s, d, off=0): (cx, cz), r = s.at(d); return [(cx + (q + off) * math.cos(TAU * k / NP), cz + (q + off) * math.sin(TAU * k / NP)) for k, q in enumerate(r)]
def slab(pts, d0, d1, holes=(), mat='cast_alu', b=1.2, rnd=3):
    """plate square to the shaft from an outline in mm; holes: (x, z, r) or outlines"""
    o = round_poly(pts, rnd, 3) if rnd else pts
    return plate([(x * MM, z * MM) for x, z in o], (d1 - d0) * K * MM, P(0, (d0 + d1) / 2, 0), holes=[tuple(q * MM for q in h) if not hasattr(h[0], '__len__') else [(x * MM, z * MM) for x, z in h] for h in holes], material=mat, bevel=b * MM, seg=1)
def dots(r, n, a0=0): return [(r * cos(a0 + 360 * k / n), r * sin(a0 + 360 * k / n)) for k in range(n)]

reset()
# =====================================================================================================================  clutch
FF = D(FLYWHEEL_FACE_Y); CB = CLUTCH_BOLT_R / MM                                        # flywheel's friction face; linings 3.5 (front) and 3.8 mm (Mazda)
def facing(d0, d1, side):
    n = 24; o = [R(d0, d1, 107.5, 75, 'friction', seg=96, b=.3)] + [Bx(91.2 * cos(a), side, 91.2 * sin(a), 32, .5, 1.6, 'black_plastic', 0, ry(-a)) for a in [360 * (k + .5) / n for k in range(n)]]
    return join(o + [R(side - .25, side + .25, 3.6, 1.6, 'brass', (84 if k % 2 else 99) * cos(360 * k / n), (84 if k % 2 else 99) * sin(360 * k / n), 14, .1) for k in range(n)])
part('gb_disc_lining_f', facing(FF, FF + 3.8, FF)); part('gb_disc_lining_r', facing(FF + 4.9, FF + 9.0, FF + 9.0))
sect = lambda q, a: (q * cos(a), q * sin(a))
cush = [slab([sect(q, 30 * k + a) for q, a in ((66, -9), (78, -13), (106, -13.5), (106, 13.5), (78, 13), (66, 9))], FF + 3.8, FF + 4.9, mat='steel_dark', b=.2, rnd=2) for k in range(12)]
WIN = [60 * k + 30 for k in range(6)]; dc = FF + 18                                     # springs; plane of the hub's flange
def window(a, r, h, w): return [(r * cos(a) - s * h * sin(a) + t * w * cos(a), r * sin(a) + s * h * cos(a) + t * w * sin(a)) for s, t in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
def dplate(d, ro): return slab(dots(ro, 72), d, d + 2, [window(a, 41, 14, 8.2) for a in WIN] + [(0, 0, 19)] + [(*sect(56, a + 30), 3.2) for a in WIN], 'steel_dark', .4, 0)
part('gb_disc_plate', L([(FF + 3.6, 72), (FF + 5.0, 72), (FF + 5.0, 66), (dc - 4.2, 62.5), (dc - 4.2, 59), (dc - 6, 59), (dc - 6, 62), (FF + 3.6, 66.8)], closed=True, mat='steel_dark', seg=72), dplate(dc - 6, 62.6), dplate(dc + 4, 60), *cush,
     *[C(dc - 7.4, dc + 7, 3, 'steel', *sect(56, a + 30), 12) for a in WIN], *[C(FF + 2.9, FF + 5.8, 2.4, 'steel', *q, 10) for q in dots(69, 12)])
part('gb_disc_hub', teeth(dc - 13, dc + 17, 22, 10.9, 12.3, 17, cham=1), slab(dots(52, 72), dc - 1.8, dc + 1.8, [window(a, 41, 13.6, 7.6) for a in WIN] + [(0, 0, 16.5)], 'steel', .4, 0), R(dc - 4, dc - 1.8, 27, 17.2, 'friction'), R(dc + 1.8, dc + 4, 27, 17.2, 'friction'))
for i, a in enumerate(WIN):
    c = V((-sin(a), 0, cos(a))) * .0136; o = P(41 * cos(a), dc, 41 * sin(a)); part(f'gb_disc_spring_{i + 1}', spring(o - c, o + c, .0055, .0029, 5.5, 'spring_paint' if i % 2 else 'steel_dark', 10), *([spring(o - c * .97, o + c * .97, .0027, .0014, 8, 'steel', 8)] if i % 2 else []))
PP = FF + 9.1; TRI = (30, 150, 270)                                                     # pressure plate face
part('gb_pressure_plate', L([(PP, 74.5), (PP, 108.5), (PP + 1, 109.5), (PP + 12, 109.5), (PP + 13, 108.5), (PP + 13, 100), (PP + 18, 98), (PP + 19.5, 96), (PP + 18, 93), (PP + 11, 91), (PP + 11, 76), (PP + 10, 74.5)], mat='cast_iron', seg=96, closed=True), *[R(PP + 3, PP + 14, 7, 3.2, 'cast_iron', *sect(113, a), 20) for a in TRI])
DS = PP + 19.6; NF = 18; vs = []; fs = []; rows = [(103, -2.2), (92, 0), (80, 2.4), (72, 4.0), (60, 6.2), (48, 8.6), (38, 10.6), (31, 10.4)]      # diaphragm: 18 fingers
for f in range(NF):
    b = len(vs)
    for i, (r, h) in enumerate(rows):
        half = 10 if i < 3 else 10 - math.degrees((1.0 if i > 3 else 2.2) / r)
        for s in (0, 2.4): vs += [P(r * cos(20 * f + half * j / 3), DS + h + s, r * sin(20 * f + half * j / 3)) for j in range(-3, 4)]
    for i in range(len(rows)):
        A = b + i * 14
        if i < len(rows) - 1:
            for j in range(6): fs += [(A + j, A + j + 1, A + 15 + j, A + 14 + j), (A + 7 + j, A + 21 + j, A + 22 + j, A + 8 + j)]
            if i >= 2: fs += [(A + j, A + 14 + j, A + 21 + j, A + 7 + j) for j in (0, 6)]
        if i in (0, len(rows) - 1): fs += [(A + j, A + j + 1, A + 8 + j, A + 7 + j) for j in range(6)]
part('gb_diaphragm', fix_normals(new('dia', vs, fs, 'steel_dark')), smooth=50)
part('gb_fulcrum_rings', *[lathe([((d + 1.7 * sin(t)) * K * MM, (88 + 1.7 * cos(t)) * MM) for t in range(0, 360, 36)], P(0, 0, 0), AX, 72, 'steel', 'f', True) for d in (DS - 1.6, DS + 5.4)], *[C(DS - 4, DS + 11, 2.2, 'steel', *q, 10) for q in dots(88, 9, 10)])
cov = L([(FF + .1, 124), (FF + .1, 112.8), (PP + 20, 111.5), (DS + 6.5, 104), (DS + 7.4, 99), (DS + 7.4, 77), (DS + 5.6, 74.5), (DS + 7.6, 74), (DS + 9.4, 76), (DS + 9.4, 100), (DS + 8.4, 105), (PP + 22, 113.6), (FF + 2.4, 115.2), (FF + 2.4, 124)], mat='black_paint', seg=96, closed=True)
cut(cov, [Bx(*[sect(116, a)[0], PP + 8, sect(116, a)[1]], 26, 13, 34, b=3, rot=ry(-a)) for a in TRI] + [Bx(sect(132, a)[0], FF, sect(132, a)[1], 22, 20, 38, b=0, rot=ry(-a)) for a in range(0, 360, 60)])
cut(cov, [cyl(P(CB * cos(a), FF - 4, CB * sin(a)), P(CB * cos(a), FF + 9, CB * sin(a)), .0034, seg=20) for a in (105, -15, -135)])      # the flywheel's three dowels
CBO = dots(CB, 6, 30); part('gb_clutch_cover', cov, *[R(FF + 2.3, FF + 3.6, 7, 4.2, 'black_paint', *q, 20) for q in CBO])
part('gb_clutch_straps', *[Bx(sect(113, a)[0], PP + 15.2 + i * .8, sect(113, a)[1], 9, .7, 40, 'steel', .2, ry(-a)) for a in TRI for i in range(3)], *[C(PP + 2.5, PP + 18.5, 3, 'steel', *sect(113, a), 12) for a in TRI]); part('gb_clutch_bolts', bolts(CBO, FF + 3.6, 8, 18))
SL = 19.4; TB = DS + 13.1                                                       # radius of the guide sleeve; front face of the release bearing
part('gb_release_race', L([(TB, 27.5), (TB, 33), (TB + 1.5, 34.5), (TB + 12, 34.5), (TB + 12, 32.5), (TB + 4, 32.5), (TB + 3, 31), (TB + 2.2, 26)], mat='steel_polished', seg=64, closed=True), *[ball(P(29.2 * cos(30 * k), TB + 8.5, 29.2 * sin(30 * k)), 3.2) for k in range(12)])
part('gb_release_collar', L([(TB + 5, 23.4), (TB + 5, 26), (TB + 13, 26), (TB + 14, 36.5), (TB + 19, 36.5), (TB + 19.5, 27), (TB + 28, 25), (TB + 28, SL + .3), (TB + 9, SL + .3)], mat='steel_dark', seg=64, closed=True), *[Bx(0, TB + 20, s * 31, 14, 9, 7, 'steel_dark', 1.5) for s in (-1, 1)])
# fork: steel stamping on a ball stud, its outer end passes the window on the right side of the bell
PV = (-60., -14.); FD = TB + 25; u = V((-108, 0, -30)).normalized(); n_ = V((-u.z, 0, u.x)); ax2 = V((PV[0], 0, PV[1]))
def fk(s, t, h): q = ax2 + u * s + n_ * t; return P(q.x, FD + h, q.z)
arm = [loft([[fk(s, -w, h), fk(s, -w, h - e), fk(s, -w + 2.4, h - e - 1.6), fk(s, w - 2.4, h - e - 1.6), fk(s, w, h - e), fk(s, w, h), fk(s, w - 2.4, h), fk(s, w - 2.6, h - e + 1), fk(s, -w + 2.6, h - e + 1), fk(s, -w + 2.4, h)] for s, w, h, e in ((-26, 16, 3, 7), (-12, 17, 3, 9), (0, 16, 3, 10), (20, 14, 3, 11), (50, 12.5, 2, 11), (96, 11, 1, 10), (130, 9.5, 0, 8), (144, 8, 0, 6))], 'steel_dark')]
arm += [tube(smooth_path([fk(-22, s * 11, -2), fk(-34, s * 24, -2), fk(-50, s * 33, -3), fk(-66, s * 32, -4), fk(-72, s * 27, -4)], 6), lambda t: .0058 - .0014 * t, 'steel_dark', 12) for s in (-1, 1)]
part('gb_fork', *arm); part('gb_fork_spring', tube(smooth_path([fk(-58, -33, -10), fk(-40, -30, -11), fk(-20, -14, -12), fk(-9, -9, -11.5), fk(6, -7.5, -10.5), fk(9, 0, -10.5), fk(6, 7.5, -10.5), fk(-9, 9, -11.5), fk(-20, 14, -12), fk(-40, 30, -11), fk(-58, 33, -10)], 6), .0009, 'steel', 8))
part('gb_fork_stud', ball(P(PV[0], FD + .5, PV[1]), 7.4, seg=24), L([(FD + 4, 5), (FD + 9, 5), (FD + 9, 9.5), (FD + 14, 9.5), (FD + 14, 6), (147, 6), (148, 5), (148, 0)], *PV, 'steel', 24))
# =====================================================================================================================  cases
CORE = (0, -20)
bell0 = [(-105, 183), (74, 183), (86, 179), (92, 168), (98, 122), (128, 80), (152, 40), (173, 12), (174, -20), (164, -62), (141, -104), (112, -120), (66, -156), (-82, -156), (-118, -128), (-150, -88), (-172, -52), (-182, -20), (-184, 30), (-200, 72), (-200, 100), (-186, 106), (-116, 110), (-108, 124)]
bell1 = [(-95, 176), (72, 176), (88, 122), (118, 82), (142, 42), (156, 0), (148, -60), (124, -100), (92, -128), (50, -146), (-76, -146), (-112, -122), (-142, -84), (-158, -40), (-158, 10), (-150, 60), (-128, 92), (-100, 108)]
def octo(o=0, top=84, bot=-131): return [(-52 - o, top + o), (40 + o, top + o), (74 + o, 50), (90 + o, 14), (90 + o, -62), (76 + o, -88), (52 + o, bot + 9 - o), (44, bot - o), (-44, bot - o), (-54 - o, bot + 9 - o), (-76 - o, -92), (-76 - o, 14), (-66 - o, 58)]
BELL = Cast([(-.01, pol(bell0, CORE)), (14, pol(bell0, CORE)), (46, pol(bell1, CORE)), (78, oval(-4, 0, 148, 147, 2.1, CORE)), (112, oval(-1, -3, 130, 128, 2.1, CORE)), (150, oval(1, -5, 115, 121, 2.15, CORE)), (200, oval(4, -14, 101, 113, 2.3, CORE)), (258, oval(6, -21, 91, 106, 2.5, CORE)), (300, pol(octo(), CORE)), (343, pol(octo(), CORE))])
case = BELL.shell(1.2, 342.4, 5.5, 15); cut(case, Bx(-150, FD - 4, -42, 90, 46, 46, b=6))     # window for the fork
bb = [(x / MM, (z - MAIN_Z) / MM) for x, z in BELL_BOLTS_BLOCK]; bp = [(x / MM, (z - MAIN_Z) / MM) for x, z in BELL_BOLTS_PAN]; sx, sz = STARTER[0] / MM, (STARTER[1] - MAIN_Z) / MM
def rim(base, circles, far):
    """outline (polar radii about CORE) that swells round every bolt (far) or, for the inside of a joint, steps back from it"""
    out = []; n = 240
    for i in range(n):
        t = i / n * NP; k = int(t) % NP; q = base[k] + (base[(k + 1) % NP] - base[k]) * (t - int(t)); ux, uz = math.cos(TAU * i / n), math.sin(TAU * i / n)
        for x, z, r in circles:
            m = x * ux + (z - CORE[1]) * uz; h = r * r - (x * uz - (z - CORE[1]) * ux) ** 2
            if m > 0 and h > 0: q = max(q, m + math.sqrt(h)) if far else min(q, m - math.sqrt(h))
        out.append((q * ux, q * uz + CORE[1]))
    return out
free = [(x * max(1, 148 / math.hypot(x, z)), z * max(1, 148 / math.hypot(x, z))) for x, z in BELL.outline(0, -19)]        # the ring gear stays free
inn = rim(pol(free, CORE)[1], [(x, z, 9) for x, z in bb + bp], False)
inn2 = rim(pol(free, CORE)[1], [(x, z, 9) for x, z in bb], False)        # behind y .312 the ring gear turns: no lands of the pan bolts there
BRK = .334; (bxx, bzz) = BELL_BOLTS_BLOCK[3]; DB = D(BRK)        # the front pipe's bracket (4 mm) lies on this bolt's land at y .334 and needs a pocket in the wall
span = lambda x0, x1, y0, y1, z0, z1: box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), 'cast_alu', 0)
cut(case, span(.139, .21, BRK, .353, .278, .377)); liner = span(.1345, .151, BRK - .001, .3575, .2735, .3815); cut(liner, span(.139, .21, BRK - .01, .353, .278, .377))
front = span(.1345, .160, .3302, BRK, .2735, .3815); cut(front, cyl((bxx, .32, bzz), (bxx, .35, bzz), .0054, seg=28))
cs = [case, liner, front, slab(BELL.outline(0), 0, 7.5, [inn] + [(x, z, 5.4) for x, z in bb + bp], b=.6, rnd=0), slab(BELL.outline(0), 7, 13, [inn2] + [(x, z, 5.4) for x, z in bb], b=.6, rnd=0), *[R(12, DB if i == 3 else 16, 12.5, 5.4, 'cast_alu', x, z, 28, 1) for i, (x, z) in enumerate(bb)]]
dome = L([(12, 37), (12, 43), (40, 43), (50, 38), (56, 26), (58, 0), (54, 0), (52, 24), (47, 34), (38, 38)], sx, sz, 'cast_alu', 48, closed=True); cut(dome, cyl((0, BELL_Y - .01, MAIN_Z), (0, .3325, MAIN_Z), .1465, seg=96)); cs.append(dome)        # over the starter's pinion, open towards the ring gear
cs += [slab(BELL.outline(160, -2), 152, 168, [(0, 0, 36), (0, CZ, 26)] + [window(a, 84, 13, 9) for a in (20, 160)], b=1, rnd=0), R(148.5, 170, 43, 36, 'cast_alu', seg=64), R(153, 170, 32.5, 26, 'cast_alu', 0, CZ, 48)]
for a in range(-60, 241, 30): cs.append(loft([[P(r * cos(a) - s * 2.5 * sin(a), d, r * sin(a) + s * 2.5 * cos(a)) for s, d in ((-1, 153), (1, 153), (1, f), (-1, f))] for r, f in ((48, 141), (80, 133), (107, 130))], 'cast_alu'))
cs += [BELL.hoop(d, 5.5, 5) for d in (108, 146, 262)] + [BELL.rib(a, 20, 106, 5, 5) for a in (90, 62, 118, 200, 240, 300, 340)] + [BELL.rib(a, 108, 335, 4, 4.5) for a in (90, 180, 0, 270)]
LUG6 = [(55.1, 75.2), (-36.9, 75.6), (-68.0, 11.7), (94.6, -60.5), (39.6, -123.0), (-41.7, -123.0)]; LUG2 = [(-56.3, 55.1), (80.6, -79.9)]; DOW = [(95.0, 10.9), (-69.4, -60.1)]; LUGS = LUG6 + LUG2
around = lambda a, b: [(x, z, a) for x, z in LUGS] + [(x, z, b) for x, z in DOW]; OUTL, INL = rim(pol(octo(3), CORE)[1], around(9.5, 6.8), True), rim(pol(octo(-7), CORE)[1], around(7.6, 5.6), False); FH = [(x, z, 4.6) for x, z in LUGS] + [(x, z, 3.2) for x, z in DOW]
def flange(d0, d1, extra=(), mat='cast_alu', inner=True, b=.8): return [slab(OUTL, d0, d1, ([INL] if inner else []) + FH + list(extra), mat, b, 0)]
cs += flange(331, 342.4) + [R(314, 335, 8.5, 4, 'cast_alu', x, z, 20, 2) for x, z in LUGS]
FP = P(97, 226, -36); cs += [lathe([(-.009, .0145), (.006, .0135), (.0065, .0095), (-.009, .0095)], FP, (1, 0, 0), 28, 'cast_alu', 'pl', True), text('M526', P(-77.2, 312, -28), .013, (0, 0, 1), (0, 1, 0), .0006, 'cast_alu')]
def dowel(d0, d1, r, ri, x, z): return R(d0, d1, r, ri, 'steel', x, z, 20, .5)
part('gb_bell_dowels', *[dowel(-7, 7, 7, 5.2, x / MM, (z - MAIN_Z) / MM) for x, z in BELL_DOWELS]); part('gb_bell_bolts', *[bolt((x, y, z), AX, .010, y - .2776, 'zinc_yellow') for i, (x, z) in enumerate(BELL_BOLTS_BLOCK) for y in [BRK + .004 if i == 3 else P(0, 16, 0).y]],
     *[bolt((x, y, z), (0, -1, 0), .010, .3115 - y, 'zinc_yellow') for (x, z), y in zip(BELL_BOLTS_PAN, (.2778, .2817, .2817, .2778))])      # from the pan's side: the ring gear leaves no room for heads in the bell
def bx(s, w, h): return [fk(s, a, b) for a, b in ((-h, w), (-h * .6, w * 1.12), (h * .6, w * 1.12), (h, w), (h, -w), (h * .6, -w * 1.12), (-h * .6, -w * 1.12), (-h, -w))]
part('gb_fork_boot', loft([bx(*q) for q in ((72, 22.4, 22.4), (87, 22.4, 22.4), (89, 34, 35), (95, 34, 35), (96.5, 24, 24), (99, 24, 24), (100.5, 28, 28), (104, 28, 27), (110, 23, 21), (112, 19, 18), (114, 20, 19), (117, 15, 15), (120, 10.6, 12), (123, 10, 11.4))], 'rubber'), smooth=30)
fc = [(-34, 44), (0, 50), (34, 44), (47, 18), (47, -14), (36, -46), (38, -72), (30, -96), (0, -103), (-30, -96), (-38, -72), (-36, -46), (-68, -24), (-68, -4), (-47, 18)]; FB = [(0, 42.5), (39, 21), (38, -24), (30, -88), (-30, -88), (-40, 21)]
part('gb_front_cover', slab(fc, 140, 148, [(0, 0, 24)], b=1.5, rnd=12), L([(78, SL - .5), (79, SL), (132, SL), (134, 27), (140, 32), (147, 40), (147, 36), (143.5, 24), (140.5, 24), (134, 23), (132.5, 16.5), (78, 16.5)], mat='cast_alu', seg=64, closed=True), R(133, 141, 12, 6, 'cast_alu', *PV, 24, 1), *[R(137, 148, 8.5, 4.4, 'cast_alu', x, z, 20, 1.2) for x, z in FB],
     *[loft([[P(r * cos(a) - s * 2 * sin(a), d, r * sin(a) + s * 2 * cos(a)) for s, d in ((-1, 141), (1, 141), (1, f), (-1, f))] for r, f in ((26, 132), (40, 138))], 'cast_alu') for a in (0, 60, 120, 180)])
part('gb_front_cover_bolts', bolts(FB, 137, 8, 24, -1)); part('gb_front_gasket', slab(fc, 148.1, 148.7, [(0, 0, 36.2), (0, CZ, 26.2)] + [(x, z, 4.4) for x, z in FB], 'gasket', .1, 12))
def seal(d0, d1, ro, ri, face=1, x=0, z=0):
    a, b = (d0, d1) if face > 0 else (d1, d0); s = face; w = d1 - d0; return join([L([(a, ro), (b, ro), (b, ri + 3), (b - s * 1.2, ri + 3), (b - s * 1.2, ro - 1.6), (a, ro - 1.6)], x, z, 'steel_dark', 64, True), L([(b - s * .4, ro - 2), (b - s * .2, ri + 2), (b - s, ri + .3), (a + s * w * .5, ri), (a + s * 1.2, ri + 1.3), (a + s * 1.2, ri + 3.4), (b - s * 2.6, ri + 3.6), (b - s * 2.2, ro - 2)], x, z, 'rubber', 64, True),
        lathe([((a + s * 2.4 + .7 * cos(t)) * K * MM, (ri + 3.8 + .7 * sin(t)) * MM) for t in range(0, 360, 60)], P(x, 0, z), AX, 48, 'steel', 'g', True)])
part('gb_input_seal', seal(133.5, 140.5, 23, 14.2, -1)); part('gb_input_shim', R(148.8, 149.7, 35.6, 29, seg=64, b=.1)); part('gb_counter_front_shim', R(149.5, 150.4, 25.6, 20, 'steel', 0, CZ, 48, .1))
RL = {'12': (33.8, 56.1), '34': (49.1, 40.6), '5r': (65.3, 25.2)}                          # shift rails (x, z), from view A-A of the drawing
ra, ri_, rc = (REV_M * n / 2 for n in REV); a1, a2 = ra + ri_, ri_ + rc; IZ = (a2 ** 2 - a1 ** 2 - CZ ** 2) / (-2 * CZ); IX = math.sqrt(a1 ** 2 - IZ ** 2)      # reverse idler, on the car's left
hs = [(0, 0, 36.1), (0, CZ, 27.6)] + [(x, z, 7.1) for x, z in RL.values()] + [(IX, IZ, 8.7), (-52, -20, 9), (-50, -86, 8)]
part('gb_bearing_housing', *flange(342.9, 365.9, hs, inner=False), *[R(345, 368, r, 7.1, 'cast_alu', *RL[k], 24, 1) for k, r in (('12', 13.2), ('34', 13.2), ('5r', 12))], *[cyl(P(98, 354, z), P(84, 354, z), .0095, 'cast_alu', 24, bevel=.001) for z in (40.6, 25.2)], cyl(P(44.6, 354, 87.0), P(39, 354, 71), .0095, 'cast_alu', 24, bevel=.001))
part('gb_case_gasket_f', *flange(342.45, 342.85, mat='gasket', b=.05)); IH = Cast([(366, pol(octo(), CORE)), (474.2, pol(octo(), CORE))]); DP = P(6, 420, -134)
part('gb_mid_housing', IH.shell(366, 474.2, 5, 60), slab(octo(-3), 465.5, 474, [(0, 0, 31.2), (0, CZ, 26.2)] + [(x, z, 7.3) for x, z in RL.values()] + [(-48, 40, 14), (-48, -96, 10), (56, -34, 14), (-50, -30, 14)], b=1, rnd=4), *flange(366, 375), *flange(465, 474.2), R(461.5, 474.2, 37, 31.1, 'cast_alu', seg=64), R(456, 474.2, 31.5, 26.1, 'cast_alu', 0, CZ, 48),
     *[C(370, 470, 7.2, 'cast_alu', x * .985, z * .985, 20) for x, z in LUGS], *[IH.rib(a, 372, 468, 3.5, 4.5) for a in (84, 122, 355, 330, 200, 180, 235, 305)], Bx(0, 402, 86, 22, 26, 8, 'cast_alu', 2), Bx(91, 420, -28, 8, 24, 18, 'cast_alu', 2), lathe([(-.008, .0150), (.004, .0140), (.0045, .0090), (-.008, .0090)], DP, (0, 0, -1), 28, 'cast_alu', 'dr', True), smooth=40)
part('gb_mid_gasket', *flange(474.25, 474.6, mat='gasket', b=.05)); part('gb_case_bolts', bolts(LUGS, 485.5, 8, 150)); part('gb_case_dowels', *[dowel(d, d + 15, 3.1, 1.6, x, z) for d in (334, 467) for x, z in DOW])
# extension housing
TE = D(1.0655); TC = (0, -4); RZ = 62.7                                                    # tail end; control rod above the main shaft
EX = Cast([(474.6, pol(octo(), TC)), (485, pol(octo(-1), TC)), (489, oval(15, -6, 73, 94, 2.7, TC)), (504, oval(14, -2, 71, 90, 2.7, TC)), (542, oval(8, 9, 62, 78, 2.6, TC)), (566, oval(1, 8, 50, 62, 2.4, TC)), (590, oval(0, -4, 48, 52, 2.3, TC)), (636, oval(0, -7, 43, 52, 2.2, TC)), (662, oval(0, -5, 41, 44, 2.2, TC)), (690, oval(0, -2, 37, 38, 2.0, TC)), (752, oval(0, 0, 34, 34, 2.0, TC)), (768, oval(0, 0, 31, 31, 2.0, TC)), (770, oval(0, 0, 29.6, 29.6, 2.0, TC)), (TE, oval(0, 0, 29.6, 29.6, 2.0, TC))])
ext = [EX.shell(474.6, TE - .5, 5, 20), *flange(474.7, 485.5), *[EX.hoop(d, 4, 5) for d in (560, 676, 716)], *[EX.rib(a, 484, 766, 4, 4) for a in (20, 340, 200, 160, 270, 235, 305)], R(735, 740, 33, 20.5, 'cast_alu'), L([(742, 33), (TE - 20, 29), (TE - 20, 21.3), (742, 21.3)], mat='cast_alu', closed=True)]
ext.append(R(560, 588, 15, 9.6, 'cast_alu', 0, RZ, 32, 1))      # where the rod comes out into the open
def trough(d0, d1, za, zb, w=15, t=4): return [loft([[P(s * w, d, 34), P(s * (w + t), d, 34), P(s * (w + t), d, z), P(s * (w + t * .5), d, z + 1), P(s * w, d, z)] for d, z in ((d0, za), ((d0 + d1) / 2, (za + zb) / 2), (d1, zb))], 'cast_alu') for s in (-1, 1)]
ext += trough(586, 700, 66, 60) + trough(700, 822, 72, 80) + [loft([[P(-17, d, z0), P(17, d, z0), P(17, d, z0 + 5), P(-17, d, z0 + 5)] for d, z0 in ((582, 45), (700, 44), (822, 44))], 'cast_alu')]
ext += [loft([[P(s * 14, d, 46), P(s * 18.4, d, 46), P(s * 18.4, d, z), P(s * 14, d, z)] for d, z in ((576, 20), (640, 26), (700, 24), (760, 24))], 'cast_alu') for s in (-1, 1)] + [Bx(0, d, 36, 28, 5, 20, 'cast_alu', 1) for d in (600, 650, 700, 752)]
ext.append(Cast([(705, oval(0, RZ, 19, 16, 2.6)), (730, oval(0, RZ + 2, 19, 18, 2.8)), (826, oval(0, RZ + 2, 22, 20, 3))]).shell(705, 826, 4, 12))
PY = (.772, .827); pz0, pz1 = .2550, .3925; pm = (pz0 + pz1) / 2; pd = sum(PY) / 2           # frame between the flanges of the power plant frame, right side
ext += [ring((-.088, y, pm), (0, 0, 1), .0125, .008, pz1 - pz0, 'cast_alu', 32, .001) for y in PY] + [cut(box((-.0885, pd, z), (.043, .084, .009), 'cast_alu', .002), [cyl((-.088, y, z - .02), (-.088, y, z + .02), .008, seg=32) for y in PY]) for z in (pz0 + .005, pm, pz1 - .005)]
ext += [box((-.0690, pd, pm), (.006, .084, pz1 - pz0 - .003), 'cast_alu', .002), box((-.0885, pd, pm), (.038, .006, pz1 - pz0 - .003), 'cast_alu', .002)] + [box((-.058, .770, z), (.028, .045, .010), 'cast_alu', .003) for z in (pz0 + .012, pm, pz1 - .012)]
SG = 642.5; DZ = -33.5; TB4 = [(s * 18, d) for s in (-1, 1) for d in (694, 742)]              # speedometer gears; bosses under the tail
ext.append(ring(P(-41, SG, DZ), (1, 0, 0), .0165, .0128, .026, 'cast_alu', 32, .001)); ext += [cyl(P(x, d, -30), P(x, d, -51), .008, 'cast_alu', 24, bevel=.001) for x, d in TB4]
ext += [cyl(P(-22, 541, 72), P(-50, 541, 72), .0125, 'cast_alu', 24, bevel=.001), cyl(P(48, 520, 57), P(70, 520, 62), .0135, 'cast_alu', 24, bevel=.001)]
part('gb_extension', *ext, smooth=40)
FT = [(-.034, 1.031), (.016, 1.037)]; zf = (.2505 - MAIN_Z) / MM; df = D(1.034)              # feet for the frame's rear plate
br = [Bx(0, 716, -53, 56, 66, 4, 'cast_alu', 1.2), loft([[P(-34, d, z), P(28, d, z), P(28, d + 5, z), P(-34, d + 5, z)] for d, z in ((742, -53), (768, -74), (df - 13, zf + 4))], 'cast_alu')]
br += [loft([[P(x + e, d, z) for d, z in ((690, -52), (748, -52), (df + 14, zf + 7), (df + 14, zf + 2), (df - 20, zf + 2))] for e in (0, 4)], 'cast_alu') for x in (-35, 25)] + [ring((x, y, .2590), (0, 0, 1), .0105, .0045, .012, 'cast_alu', 24, .001) for x, y in FT]
foot = Bx(-9, df, zf + 3.2, 78, 32, 6.4, 'cast_alu', 1.2); cut(foot, [cyl((x, y, .24), (x, y, .275), .0045) for x, y in FT]); part('gb_tail_bracket', foot, *br); part('gb_tail_bracket_bolts', *[bolt(P(x, d, -55), (0, 0, -1), .008, .018) for x, d in TB4])
part('gb_tail_bush', R(TE - 78, TE - 20, 21.2, 19.25, 'brass', seg=64)); part('gb_output_seal', seal(TE - 16, TE - 5, 24.4, 19.15), L([(TE - 6, 25), (TE, 25), (TE, 21), (TE - 2, 19.3), (TE - 3.5, 20.5), (TE - 3.5, 23)], mat='rubber', seg=64, closed=True))
part('gb_vent', cyl(P(4, 512, 82), P(4, 512, 96), .004, 'steel', 16, bevel=.0005), cyl(P(4, 512, 95), P(4, 512, 105), .0075, 'steel', 20, bevel=.002))
def plug(at, ax, d): a = V(ax); return join([bolt(at + a * .0015, ax, d * MM, d * .7 * MM, 'zinc', flange=False), ring(at + a * .0007, ax, d * .8 * MM, d * .5 * MM, .0015, 'copper', 28, .0003)])
part('gb_filler_plug', plug(FP + V((.0065, 0, 0)), (1, 0, 0), 18)); dp = DP + V((0, 0, -.0045)); part('gb_drain_plug', plug(dp, (0, 0, -1), 18), cyl(dp + V((0, 0, .006)), dp + V((0, 0, .017)), .005, 'steel_dark', 16, bevel=.0005))
# =====================================================================================================================  shafts and gears
NO = 14.1 if D(FLYWHEEL_FACE_Y - .010) > 14.1 else D(FLYWHEEL_FACE_Y - .010)                 # nose, inside the pilot bearing
part('gb_input_shaft', C(NO, 38.5, 7.5, b=1), L([(37, 0), (37, 7.4), (39, 9.6), (41, 9.6), (41, 0)]), teeth(FF + 4, 84, 22, 11.9, 10.5, 5, cham=1.5), L([(82, 0), (82, 9.5), (90, 9.8), (122, 10.4), (133, 14), (148, 14), (149, 15), (170, 15), (170.2, 19.5), (171, 20), (172, 20), (172, 0)], mat='steel_polished', seg=64),
     G(170.6, 190, 21, rp('in', 0), 13.2, 1, 90), L([(189.5, 20), (189.7, 21.4), (193.4, 21.4), (193.5, 30), (199.5, 31.4), (205, 30.6), (205, 26), (201, 25), (199.5, 13.2), (189.5, 13.2)], closed=True, seg=64), teeth(193.5, 199.5, 42, 38, 36, 29, pt='r'))
part('gb_input_bearing', bearing(150, 169.5, 36, 15, 8)); part('gb_input_bearing_ring', snap(151, 1.8, 39.5, 34.5)); part('gb_input_ring', snap(148.6, 1.6, 18, 14.6)); part('gb_pilot_needles', needles(174, 196, 9.6, 13.1, 14))
SE = D(1.050); S0 = D(.975)                                                              # splines for the sliding yoke, 24 teeth
part('gb_mainshaft', L([(174, 0), (174, 8.6), (175, 9.5), (199, 9.5), (200, 14), (209, 14), (209.5, 14.6), (222, 14.6), (222.5, 16), (258, 16), (258.5, 19.8), (261, 19.8), (261.2, 16), (290, 16), (291, 16.6), (315, 16.6), (316, 17.4), (369, 17.4), (370, 16.5), (401, 16.5), (402, 14.6), (428, 14.6), (429, 12.6), (482, 12.4), (486, 12.4), (487, 13.2), (560, 13), (625, 12.6), (632, 13.2), (654, 13.2), (655, 12.6), (S0 - 6, 12.4), (S0, 12.4), (S0, 0)], mat='steel_polished', seg=64),
     teeth(209, 222.5, 30, 16.4, 15, 8), teeth(291, 315, 32, 18.4, 16.8, 8), teeth(402, 420.5, 30, 16.2, 14.8, 8), teeth(S0 - 4, SE, 24, 13.9, 12.7, 4, cham=1.5), L([(SE - .5, 0), (SE - .5, 12), (SE + 1, 10.8), (SE + 1, 0)]))
def spin_gear(pid, key, d0, d1, dog0, dog1, rear, n, rt, bore, cav=None):
    """gear that turns free on the main shaft, with dog teeth and cone. rear: dogs behind the gear."""
    s = 1 if rear else -1; base = d1 if rear else d0; near, far = (dog0, dog1) if rear else (dog1, dog0); hub = rt - 8; tip = far + s * 5.5; end = [(tip, cav[0]), (cav[1], cav[0]), (cav[1], bore)] if cav else [(tip, bore + 1.6), (tip - s * .5, bore)]
    return part(pid, G(d0, d1, TEETH[key][0], rp(key, 0), bore, 1, 90), teeth(dog0, dog1, n, rt, rt - 2, rt - 9, pt='r' if rear else 'f'), L([(base - s * .5, min(hub, rp(key, 0) - 4)), (near - s * .1, min(hub, rp(key, 0) - 2)), (near, rt - 8), (far, rt - 6.6), (tip, rt - 7.4)] + end + [(base - s * .5, bore)], closed=True, seg=64))
spin_gear('gb_gear3', '3', 238.5, 257.5, 231.5, 237.5, False, 42, 38, 19.3); spin_gear('gb_gear2', '2', 261.5, 279, 281.5, 287, True, 45, 41, 19.3); spin_gear('gb_gear1', '1', 327, 341, 319.5, 325.5, False, 45, 41, 22.4); spin_gear('gb_gear5', '5', 435.7, 453.4, 426.5, 432.5, False, 36, 34.8, 15.6, (22.4, 430))
part('gb_needles3', needles(226, 257, 16.1, 19.2, 24)); part('gb_needles2', needles(262, 290, 16.1, 19.2, 24)); part('gb_race1', R(315.6, 341.6, 19.4, 17.45)); part('gb_needles1', needles(316, 341, 19.5, 22.3, 28)); part('gb_needles5', needles(431, 453, 12.7, 15.5, 20))
# reverse train: idler on the left, spur teeth. The idler shows a gap to the main shaft; f = where its teeth stand on the line to the countershaft
am = math.degrees(math.atan2(-IZ, IX)); ac = math.degrees(math.atan2(-(IZ - CZ), IX)); ph_i = am + 180 + 180 / REV[1]; f = ((ac + 180 - ph_i) / (360 / REV[1])) % 1
part('gb_gear_r', G(373.8, 386.2, REV[0], ra, 21.3, 0, am, web=(27, 33, 2)), teeth(391, 396.5, 36, 34.8, 32.8, 26, pt='r'), L([(386, 28), (391, 28), (396.5, 28.4), (402, 27.4), (402, 22.8), (401.5, 21.3), (386, 21.3)], closed=True, seg=64)); part('gb_race_r', R(371.5, 401.6, 18.8, 16.55)); part('gb_needles_r', needles(374, 402, 18.9, 21.2, 28))
part('gb_idler', G(373, 389, REV[1], ri_, 10.3, 0, ph_i, IX, IZ, web=(14, 20, 1.5)), R(371.5, 390.5, 13.5, 10.3, 'steel', IX, IZ)); part('gb_counter_rev', G(372, 389.2, REV[2], rc, 14.8, 0, ac + (.5 + f) * 360 / REV[2], 0, CZ), teeth(372.2, 389, 20, 13.3, 14.7, 15.2, 'steel', 0, CZ, .5))
part('gb_idler_shaft', C(350, 398, 8.6, 'steel_polished', IX, IZ, 32), Bx(IX + 14, 395.5, IZ, 30, 5, 18, 'steel', 1.5), R(393, 398, 11.5, 8, 'steel', IX, IZ)); part('gb_idler_bush', R(373.5, 388.5, 10.25, 8.7, 'brass', IX, IZ)); part('gb_idler_washers', *[R(a, a + 1.4, 15, 8.8, 'steel', IX, IZ, 40, .2) for a in (370, 390.8)]); part('gb_idler_bolt', bolt(P(IX + 22, 398, IZ), AX, .006, .026))
part('gb_countershaft', C(152, 176, 12.5, 'steel_polished', 0, CZ), *[G(a, b, TEETH[k][1], rp(k, 1), 10, -1, lead(m, a, b, rp(k, 1)), 0, CZ, gap=True) for k, m, a, b in (('in', 180.3, 174.5, 192.5), ('3', 248, 238.6, 256.8), ('2', 270.25, 262, 279), ('1', 334, 326, 341.5))],
     L([(170, 0), (170, 16), (175, 17), (192, 19.5), (194, 18.7), (236, 18.7), (238, 20), (256, 20), (262, 20), (279, 20), (283, 18.8), (305, 18.2), (322, 18.4), (327, 18.8), (341, 18.8), (345, 16.5), (366, 16.5), (367, 13.6), (371, 13.6), (371, 0)], 0, CZ, 'steel'), teeth(368, 453.5, 20, 14.4, 13.2, 8, 'steel', 0, CZ), C(453, 472, 12.5, 'steel_polished', 0, CZ), C(471, 484, 10.5, 'steel', 0, CZ, 24, 1), *[R(472.5 + 1.5 * k, 473.3 + 1.5 * k, 11, 10.2, 'steel', 0, CZ, 24, .2) for k in range(7)])
part('gb_counter5', G(434, 453.4, 40, rp('5', 1), 15.8, -1, lead(444.55, 434, 453.4, rp('5', 1)), 0, CZ, web=(21, 38, 4), gap=True), teeth(434.2, 453.2, 20, 13.3, 14.7, 16.2, 'steel', 0, CZ, .5)); part('gb_counter_spacer', L([(389.6, 14.6), (389.6, 19), (425, 19), (433.6, 22), (433.6, 14.6)], 0, CZ, 'steel', 48, True)); part('gb_counter_spacer_f', R(366.6, 371.6, 21, 14.6, 'steel', 0, CZ))
part('gb_counter_brg_front', bearing(154.7, 169.5, 26, 12.5, 9, 0, CZ)); part('gb_counter_brg_centre', bearing(346, 365.6, 27.4, 16.6, 13, 0, CZ, True)); part('gb_counter_brg_rear', bearing(456, 471, 26, 12.5, 9, 0, CZ)); part('gb_counter_front_ring', snap(152.8, 1.6, 15.8, 12.2, 0, CZ)); part('gb_counter_brg_ring', snap(156, 1.6, 28.6, 25.2, 0, CZ)); part('gb_counter_shim', R(345.2, 345.8, 27.2, 22, 'steel', 0, CZ, 48, .1))
part('gb_counter_nut', loft([[P(17.5 * cos(a), d, CZ + 17.5 * sin(a)) for a in range(0, 360, 60)] for d in (472, 480)], 'steel'), R(480, 483, 13, 10.6, 'steel', 0, CZ, 32), R(471.1, 472.1, 18, 12, 'steel', 0, CZ))
part('gb_centre_bearing', bearing(346.5, 365.8, 36, 17.5, 9)); part('gb_centre_shim', R(345.3, 346.3, 35.8, 30, b=.1)); part('gb_rear_bearing', bearing(462.2, 479, 31, 12.5, 7)); part('gb_washer1', R(341.8, 345, 25, 17.5)); part('gb_washer_r', R(366, 371.2, 25, 17.5))
cp = [(8, 62), (24, 62), (46, 30), (78, 14), (80, -8), (74, -20), (64, -44), (58, -66), (36, -86), (30, -113), (-30, -112), (-36, -60), (-42, -34), (-47, -10), (-46, 18), (-20, 46)]; CPB = [(18, 53), (69, 0), (-32, -46), (-24, -104), (21, -106)]
part('gb_bearing_cover', slab(cp, 366.3, 370, [(0, 0, 27), (0, CZ, 23.5), (IX, IZ, 8.7)] + [(x, z, 4.3) for x, z in CPB], 'steel_dark', .5, 8)); part('gb_bearing_cover_bolts', bolts(CPB, 370, 8, 26)); part('gb_main_nut', loft([[P(20.5 * cos(a), d, 20.5 * sin(a)) for a in range(0, 360, 60)] for d in (420.8, 426)], 'steel'), R(426, 428.5, 17, 14.8))
part('gb_thrust_washer', R(454, 460.3, 19.5, 12.7)); part('gb_thrust_ball', ball(P(12.4, 457, 0), 1.6)); cw = lambda d, w: join([snap(d, w, 18.5, 12.6, gap=184), turn(snap(d, w, 18.5, 12.6, gap=184), 180)])
part('gb_c_washers_f', cw(461.1, 1.4)); part('gb_c_washers_r', cw(480.7, 3)); part('gb_c_retainer_f', R(460.4, 461.9, 20.2, 18.6)); part('gb_c_retainer_r', L([(479.3, 18.6), (479.3, 20.2), (483.6, 20.2), (483.6, 13.5), (482.6, 13.5), (482.6, 18.6)], closed=True)); part('gb_rear_washer', R(483.8, 485.4, 18, 12.6)); part('gb_rear_ring', snap(486.2, 1.4, 16, 12))
# --- synchronisers
A3 = (30, 150, 270)
def synchro(tag, dm, n, rt, ro, w, bore, nb, hubw, kr):
    """hub, sleeve, keys, key springs. dm: middle; rt: spline tips of the hub; ro: outside of the sleeve"""
    h = hubw / 2; s = w / 2; g = rt + 2.8; sp = [(a, 5.2, rt - 6.2) for a in A3]
    part(f'gb_hub_{tag}', teeth(dm - h, dm + h, n, rt, rt - 2, rt - 6.5, slots=sp), L([(dm - h, rt - 11), (dm - h, rt - 6.4), (dm + h, rt - 6.4), (dm + h, rt - 11), (dm + 3, rt - 12), (dm + 3, bore + 6), (dm + h, bore + 5), (dm + h, bore + 1.6), (dm - h, bore + 1.6), (dm - h, bore + 5), (dm - 3, bore + 6), (dm - 3, rt - 12)], closed=True, seg=72), teeth(dm - h, dm + h, nb, bore + .1, bore + 1.9, bore + 3, ph=.5))
    part(f'gb_sleeve_{tag}', teeth(dm - s, dm + s, n, rt - 1.8, rt + .25, rt + 2.6, ph=.5, pt='fr'), L([(dm - s, rt + 2.4), (dm - s, ro - 2), (dm - s + 1.2, ro - .4), (dm - 5, ro), (dm - 3.9, ro - .6), (dm - 3.9, g), (dm + 3.9, g), (dm + 3.9, ro - .6), (dm + 5, ro), (dm + s - 1.2, ro - .4), (dm + s, ro - 2), (dm + s, rt + 2.4)], closed=True, seg=96), smooth=30)
    c = rt - 3.6; part(f'gb_keys_{tag}', *[Bx(q * cos(a), dm, -q * sin(a), t, l, b, 'steel', .6, ry(a)) for a in A3 for q, t, l, b in ((c, 2.8, w - 5, 8.6), (c + 1.6, 1.8, 4, 6))])
    ks = []
    for sd, g0 in ((-1, 40), (1, 220)): pts = [P(kr * cos(g0 + 8 * i), dm + sd * (h - 1.6), -kr * sin(g0 + 8 * i)) for i in range(41)]; ks.append(tube(pts + [pts[-1] + V((0, -sd * .004, 0))], .0008, 'steel', 8))
    part(f'gb_key_springs_{tag}', *ks)
def ring_b(pid, d0, side, n, rt):
    """blocking ring: teeth towards the gear, its cone reaches over the gear's cone. side +1: the gear is behind the ring"""
    lo, hi = (d0 - .7, d0 + 3.6) if side > 0 else (d0, d0 + 4.5); rg, rh = rt - 6.2, rt - 6.9; e = lo - .8 if side > 0 else hi + .8
    return part(pid, teeth(d0, d0 + 3.6, n, rt, rt - 2.3, rt - 3.6, 'brass', pt='r' if side > 0 else 'f'), L([(lo, rt - 3.2), (hi, rt - 3.2), (hi, rg if side > 0 else rh), (lo, rh if side > 0 else rg)], mat='brass', seg=72, closed=True), *[Bx((rt - 3.4) * cos(t), e, -(rt - 3.4) * sin(t), 2.4, 2.8, 8, 'brass', .5, ry(t)) for t in A3])
synchro('34', 215.5, 42, 38, 45.5, 20, 15.0, 30, 19, 28.5); synchro('12', 303.2, 45, 41, 48.5, 22, 16.8, 32, 21, 31.5); synchro('5r', 411.3, 36, 34.8, 42, 19, 14.8, 30, 18, 25.5)
ring_b('gb_ring4', 201.2, -1, 42, 38); ring_b('gb_ring3', 226.4, 1, 42, 38); ring_b('gb_ring1', 314.6, 1, 45, 41); ring_b('gb_ring_r', 397.6, -1, 36, 34.8); ring_b('gb_ring5', 421.4, 1, 36, 34.8)
part('gb_ring2', teeth(288.4, 291.8, 45, 41, 39.1, 37.4, 'brass', pt='f'), L([(288.4, 37.8), (292.4, 37.8), (292.4, 36.6), (288.4, 36.9)], mat='brass', seg=72, closed=True), *[Bx(37.4 * cos(t), 293.4, -37.4 * sin(t), 2, 3, 8, 'brass', .5, ry(t)) for t in A3])      # 2nd gear: outer brass ring, steel double cone, inner brass ring
part('gb_ring2_cone', L([(287.6, 36.7), (292.3, 36.45), (292.3, 35.3), (287.6, 35.5)], mat='steel', seg=72, closed=True), *[Bx(35.8 * cos(t), 286.6, -35.8 * sin(t), 1.4, 4, 8, 'steel', .4, ry(t)) for t in (90, 210, 330)]); part('gb_ring2_inner', L([(288, 35.3), (292.4, 35.1), (292.4, 33.6), (288, 34.4)], mat='brass', seg=72, closed=True), *[Bx(34.4 * cos(t), 291.6, -34.4 * sin(t), 1.6, 1.6, 8, 'brass', .4, ry(t)) for t in (90, 210, 330)])
part('gb_hub34_ring', snap(204.6, 1.6, 17.6, 14.2))
part('gb_speedo_drive', gear(P(0, SG, 0), AX, 6, .0148, .0195 * K, .0133, 52, 'steel', 'sd', 14)); part('gb_speedo_rings', *[snap(SG + s * 11, 1.3, 16, 12.4) for s in (-1, 1)]); part('gb_speedo_ball', ball(P(0, SG, 13.0), 1.4))
part('gb_speedo_driven', gear(P(-6, SG, DZ), (1, 0, 0), 22, .0172, .016, .003, 38, 'natural_plastic', 'dg', 6), cyl(P(-13.8, SG, DZ), P(-54, SG, DZ), .005, 'natural_plastic', 20, bevel=.0005))
part('gb_speedo_sleeve', zl(P(-29, SG, DZ), ((0, 5.5), (0, 12.4), (12, 12.4), (12.5, 10.5), (15.5, 10.5), (16, 12.4), (25.6, 12.4), (25.6, 16.5), (31, 16.5), (31, 12.5), (47, 12.5), (47, 5.5)), 'cast_alu', 32, True, (-1, 0, 0)), ring(P(-43, SG, DZ), (1, 0, 0), .0127, .0100, .0028, 'rubber', 32), Bx(-57, SG + 18, DZ + 6, 4, 24, 12, 'cast_alu', 1.5)); part('gb_speedo_bolt', bolt(P(-59, SG + 24, DZ + 6), (-1, 0, 0), .006, .014))
# =====================================================================================================================  rails, forks, detents
def rail(tag, d0, d1): x, z = RL[tag]; return part(f'gb_rail_{tag}', C(d0, d1, 7, 'steel_polished', x, z, 24, 1), *[R(g - 2.6, g + 2.6, 7.12, 6.6, 'steel_dark', x, z, 24, .4) for g in (344.5, 354, 363.5)])
rail('12', 262, 496); rail('34', 196, 496); rail('5r', 334, 496); DF = 519.
def fork(tag, dm, rg, ro, span=92):
    x, z = RL[tag]; a = math.degrees(math.atan2(z, x)); q = rg + .4; arc = [a - span + 2 * span * k / 30 for k in range(31)]; tk = lambda t: ro + 4.8 + 2.4 * cos((t - a) * .9); nx, nz = -sin(a), cos(a); r0 = ro + 4
    body = slab([sect(tk(t), t) for t in arc] + [sect(q, t) for t in arc[::-1]], dm - 3.5, dm + 3.5, mat='cast_iron', b=1.2, rnd=0)
    web = slab([(r0 * cos(a) + s * 15 * nx, r0 * sin(a) + s * 15 * nz) for s in (1, -1)] + [(x + s * 8 * nx, z + s * 8 * nz) for s in (-1, 1)], dm - 4, dm + 4, [(x, z, 7.05)] if math.hypot(x, z) - r0 < 14 else (), 'cast_iron', 1.2, 0)
    pads = [slab([sect(r, a + s * t) for r, t in ((q, span - 14), (q, span), (ro + 5, span), (ro + 5, span - 14))], dm - 3.7, dm + 3.7, mat='brass', b=.5, rnd=0) for s in (-1, 1)]
    return part('gb_fork_' + tag, body, web, R(dm - 13, dm + 13, 11.5, 7.05, 'cast_iron', x, z, 32, 1), *pads)
fork('34', 215.5, 40.8, 45.5); fork('12', 303.2, 43.8, 48.5); fork('5r', 411.3, 37.6, 42)
FL = 30.; GX = 28.; FA = 20.                                                             # reach of the control finger, its angle for the outer gates
def gate(tag, zg, path):
    """rail end: boss on the rail, an arm outside and behind the neighbours, a slot for the control finger at height zg"""
    x, z = RL[tag]; o = [R(484.5, 496, 9.8, 7.05, 'steel', x, z, 28, 1), Bx(GX + 9, DF, zg, 5, 25.2, 8, 'steel', 1.2)]
    o += [loft([[P(GX - 5 if k else GX + 11, DF + s * 9.6 + e, zg + h) for e, h in ((-3, -4), (3, -4), (3, 4), (-3, 4))] for k in (0, 1)], 'steel') for s in (-1, 1)]
    o.append(loft([[P(cx + a, d, cz + b_) for a, b_ in ((-w, -h), (w, -h), (w, h), (-w, h))] for cx, d, cz, w, h in path], 'steel')); return part(f'gb_gate_{tag}', *o)
ZG = FL * sin(FA); gate('12', RZ + ZG, [(34, 485, 65, 6, 3), (35, 497, 67, 6, 3), (37, 508, RZ + ZG, 3, 3.6), (37, 530, RZ + ZG, 3, 3.6)]); gate('34', RZ, [(56, 485, 46, 3, 5), (54, 500, 49, 3, 5), (43, 511, RZ - 1, 4, 3), (37, 519, RZ, 3, 3.6), (37, 530, RZ, 3, 3.6)])
gate('5r', RZ - ZG, [(63, 485, 33, 5, 3), (62, 508, 35, 4, 3), (46, 518, 47, 4, 2.6), (37, 521, RZ - ZG, 3, 3.4), (37, 530, RZ - ZG, 3, 3.4)])
for t_, d_, dg in (('12', 311.5, 490), ('34', 223.5, 490), ('5r', 419.5, 490)): part('gb_pins_' + t_, *[pinr(P(RL[t_][0], d, RL[t_][1]), V((-.62, 0, .78)) * .0098) for d in (d_, dg)])
def detent(tag, ax, plugat):
    x, z = RL[tag]; a = V(ax).normalized(); c = P(x, 354, z); at = lambda q: c + a * q * MM
    part(f'gb_detent_ball_{tag}', ball(at(8.9), 2.9, seg=16)); part(f'gb_detent_seat_{tag}', zl(at(11.8), ((0, 0), (0, 3), (1.4, 3), (1.6, 1.6), (6, 1.4), (6, 0)), 'steel', 20, ax=a)); part(f'gb_detent_spring_{tag}', spring(at(13.4), at(plugat - 6), .0025, .0009, 8, 'steel', 8)); part(f'gb_detent_plug_{tag}', bolt(at(plugat), a, .010, .0065, 'zinc'))
detent('12', (.33, 0, .944), 33.5); detent('34', (1, 0, 0), 49.4); detent('5r', (1, 0, 0), 33.2)
o = P(RL['5r'][0], 354, RL['5r'][1]); part('gb_detent_lower_5r', ball(o + V((0, 0, -.0089)), 2.9, seg=16), spring(o + V((0, 0, -.0118)), o + V((0, 0, -.0258)), .0025, .0009, 7, 'steel', 8))
def ilock(a, b): p, q = P(RL[a][0], 354, RL[a][1]), P(RL[b][0], 354, RL[b][1]); u = (q - p).normalized(); return cyl(p + u * .0068, q - u * .0068, .003, 'steel_polished', 16, bevel=.0022)
part('gb_interlock_pins', ilock('12', '34'), ilock('34', '5r')); o = P(RL['34'][0], 354, RL['34'][1]); w_ = V((-.707, 0, .707)) * .0068; part('gb_interlock_rail_pin', cyl(o - w_, o + w_, .0018, 'steel', 12, bevel=.0008))
x_, z_ = RL['5r']; part('gb_rail_spring_5r', spring(P(x_, 250, z_), P(x_, 334, z_), .009, .0016, 9, 'steel', 8)); part('gb_rail_clip_5r', snap(337, 1.6, 12, 6.6, x_, z_), R(334.2, 336, 12.5, 7.1, 'steel', x_, z_))
# =====================================================================================================================  control rod, turret, lever
DV = D(SHIFT[1]); BZ = 107.                                                              # lever axis, height of its ball
part('gb_rod', C(510, DV + 14, 8.2, 'zinc_yellow', 0, RZ, 28, 1))
part('gb_rod_finger', R(512.5, 525.5, 13.5, 8.25, 'steel', 0, RZ, 32, 1), loft([[P(x, d, RZ + h) for d, h in ((DF - w, -t), (DF + w, -t), (DF + w, t), (DF - w, t))] for x, w, t in ((10, 5, 6), (20, 4.4, 4.5), (GX, 5.4, 4), (FL + 1.4, 4, 3))], 'steel'), pinr(P(0, DF, RZ), (0, 0, .0138), 3))
part('gb_rod_bushes', *[R(a, a + 16, 9.6, 8.3, 'brass', 0, RZ) for a in (548, 790)], R(546, 565.5, 13, 9.6, 'cast_alu', 0, RZ), Bx(0, 555, 80, 5, 12, 12, 'cast_alu', 1), R(788, 808, 16, 9.6, 'cast_alu', 0, RZ)); part('gb_rod_seals', seal(580, 588.4, 14, 8.2, 1, 0, RZ), seal(708, 715, 14.5, 8.2, -1, 0, RZ))
part('gb_rod_cup', R(DV - 15, DV + 13, 13.5, 8.25, 'steel', 0, RZ, 32, 1), *[Bx(s * 11, DV, RZ + 14, 5, 25, 21, 'steel', 1.5) for s in (-1, 1)], *[Bx(0, DV + s * 10.6, RZ + 15, 24, 5, 18, 'steel', 1.5) for s in (-1, 1)], pinr(P(0, DV - 11, RZ), (.0142, 0, 0), 3))
TH = lambda a, z, b=0: P(a, DV, z) + V((0, b * MM, 0)); rr = lambda hx, f, b, r: pol(round_poly([(-hx, -f), (hx, -f), (hx, b), (-hx, b)], r, 5))      # sections across the lever: x and along the car
TU = Cast([(43, rr(34, 41, 40, 9)), (56, rr(34, 41, 40, 9)), (84, rr(31, 38, 36, 12)), (96, rr(27, 31, 31, 16)), (118, rr(25, 27, 27, 18))], TH); tu = TU.shell(43, 118, 5, 12); cut(tu, cyl(TH(0, RZ, -60), TH(0, RZ, -20), .0175, 'cast_alu', 32))
def tlug(x, b, z0, z1, r=6.5): return cyl(TH(x, z0, b), TH(x, z1, b), r * MM, 'cast_alu', 20, bevel=.0008)
TL = dots(27.5, 3, 90); SB = [(-35, -32), (35, -32), (-35, 32), (35, 32)]
part('gb_turret', tu, *[tlug(x, b, 43, 57) for x, b in SB], *[tlug(x, b, 100, 118) for x, b in TL], TU.rib(0, 46, 96, 3, 4), TU.rib(180, 46, 96, 3, 4), ring(TH(-34, 80, -14), (1, 0, 0), .0095, .0062, .018, 'cast_alu', 24, .001), lathe([(-.010, .0195), (-.010, .0245), (.0100, .0245), (.0100, .0195)], TH(0, 108), (0, 0, 1), 48, 'cast_alu', 'st', True))
part('gb_turret_bridge', plate([(x * MM, b * MM) for x, b in round_poly([(-40, -39), (40, -39), (40, 38), (-40, 38)], 7, 5)], .005, TH(0, 40.4), (1, 0, 0), (0, 1, 0), (), 'cast_alu', .001), loft([[P(-20, d, z), P(20, d, z), P(20, d, z + 5), P(-20, d, z + 5)] for d, z in ((770, 38.4), (790, 38), (DV - 20, 37.9))], 'cast_alu')); part('gb_turret_bolts', *[bolt(TH(x, 57, b), (0, 0, 1), .008, .018) for x, b in SB])
part('gb_seat', zl(TH(0, BZ), ((-14.5, 13.5), (-14.5, 19.4), (6.5, 19.4), (6.5, 15.5), (4.5, 15.6), (0, 16.3), (-5, 15.6), (-9, 13.6)), 'natural_plastic', 48, True)); part('gb_wave_washer', tube([TH(17.5 * cos(a), BZ + 8.6 + .9 * sin(3 * a), 17.5 * sin(a)) for a in range(0, 360, 10)], .0011, 'steel', 8, closed=True))
part('gb_lever_pins', *[cyl(TH(s * 15.2, BZ), TH(s * 26, BZ), .0028, 'steel', 16, bevel=.0005) for s in (-1, 1)], *[box(TH(s * 15.9, BZ), (.003, .008, .011), 'natural_plastic', .0008) for s in (-1, 1)])
KT = (SHIFT[2] - MAIN_Z) / MM - 14                                                       # end of the thread, inside the knob
part('gb_lever', zl(TH(0, 0), [(BZ - 35.6, 0), (BZ - 35.2, 4), (BZ - 33.5, 6.4), (BZ - 30, 7), (BZ - 26.5, 6.2), (BZ - 22, 5.2), (BZ - 17, 6.4)] + [(BZ + 16 * sin(t), 16 * cos(t)) for t in range(-66, 61, 9)] + [(BZ + 15.5, 8), (BZ + 26, 8), (BZ + 26, 0)], 'steel_polished'),
     zl(TH(0, 0), [(BZ + 25, 0), (BZ + 25, 8), (BZ + 34, 8), (BZ + 36, 12), (BZ + 37, 13), (BZ + 82, 13), (BZ + 98, 9.5), (KT - 26, 6), (KT - 26, 0)], 'black_paint'), zl(TH(0, 0), [(KT - 27, 0), (KT - 27, 4.4)] + [q for k in range(18) for q in ((KT - 26 + 1.25 * k + .1, 4.3), (KT - 26 + 1.25 * k + .7, 5))] + [(KT - 2, 4.3), (KT, 3.4), (KT, 0)], 'steel', 24))
part('gb_lever_ring', zl(TH(0, 0), ((140, 8.3), (140, 19), (142, 20.5), (147, 20.5), (149, 19), (149, 13.2), (143, 13.2), (142, 8.3)), 'natural_plastic', 48, True))
part('gb_lever_retainer', plate([sect(.031 + .0055 * cos(3 * (a - 90)), a) for a in range(0, 360, 6)], .0028, TH(0, 119.5), (1, 0, 0), (0, 1, 0), [(0, 0, .0185)] + [(x * MM, y * MM, .0033) for x, y in TL], 'black_paint', .0006), zl(TH(0, 0), ((119, 19), (123, 19), (126, 17.5), (127, 17.5), (124.2, 21), (119, 21)), 'black_paint', 48, True))
part('gb_lever_boot', zl(TH(0, 0), ((121, 20.6), (126, 21.5), (127.5, 16), (130, 15.5), (131.5, 19.5), (133.5, 19.5), (135, 14), (137, 13.5), (138, 16), (139.8, 16), (139.8, 8.1), (136, 8.1), (135.5, 11.6), (131.5, 13), (127.5, 13.5), (125, 18), (121, 18.4)), 'rubber', 48, True)); part('gb_lever_bolts', *[bolt(TH(x, 121, y), (0, 0, 1), .006, .016) for x, y in TL])
part('gb_select_lock', cyl(TH(-15, 80, -14), TH(-26, 80, -14), .0055, 'steel', 20, bevel=.0012), spring(TH(-26, 80, -14), TH(-42, 80, -14), .0045, .0012, 6, seg=8), bolt(TH(-43, 80, -14), (-1, 0, 0), .014, .004, 'zinc'))
def switch(pid, at, ax, cols):
    a = V(ax).normalized(); side = a.cross(V((0, 0, 1))).normalized() * .0024; p = at + a * .023; o = [zl(at, ((-17, 0), (-17, 2.4), (-11, 2.4), (-11, 6.8), (0, 6.8), (0, 0)), 'steel', 24, ax=a), bolt(at, a, .0145, 0, 'zinc', flange=False), zl(at, ((8, 0), (8, 9.5), (17, 9.5), (18, 8), (24, 6), (24, 0)), 'black_plastic', 28, ax=a)]
    for s, c in zip((-1, 1), cols): o.append(tube(smooth_path([p + side * s, p + side * s + a * .010, p + side * s + a * .015 + V((0, .02, .008)), p + side * s + a * .012 + V((0, .055, .014))], 6), .0012, 'wire_' + c, 8))
    return part(pid, *o, box(p + a * .012 + V((0, .066, .014)), (.017, .026, .012), 'white_plastic', .0015))
switch('gb_switch_neutral', P(-50, 541, 72), (-1, 0, 0), ('L', 'L')); switch('gb_switch_reverse', P(70, 520, 62), (.98, 0, .2), ('R', 'R/G'))
# =====================================================================================================================  hydraulics
EN = ax2 + u * 138; q = (EN.x, EN.z); rod0 = FD - 14; sb = rod0 - 78                        # slave axis = the fork's outer end; sb: its closed front end
part('gb_slave_body', L([(sb, 0), (sb, 11), (sb + 3, 14), (sb + 54, 14), (sb + 54, 12.5), (sb + 57, 12.5), (sb + 57, 14.5), (sb + 60, 14.5), (sb + 60, 9.55), (sb + 9, 9.55), (sb + 8, 7), (sb + 8, 0)], *q, 'cast_iron', 40), *[join([Bx(q[0] + 9, sb + 46, q[1] + s * 21, 12, 14, 24, 'cast_iron', 3), cyl(P(q[0] + 2, sb + 46, q[1] + s * 29), P(q[0] + 16, sb + 46, q[1] + s * 29), .0095, 'cast_iron', 24, bevel=.001)]) for s in (-1, 1)], cyl(P(q[0], sb + 5, q[1] + 6), P(q[0], sb + 5, q[1] + 22), .0075, 'cast_iron', 20, bevel=.001), cyl(P(q[0] - 6, sb + 7, q[1]), P(q[0] - 19, sb + 5, q[1] + 4), .0065, 'cast_iron', 20, bevel=.001))
part('gb_slave_piston', L([(sb + 26, 0), (sb + 26, 6), (sb + 28, 6), (sb + 28, 9.4), (sb + 31.5, 9.4), (sb + 31.5, 7), (sb + 41, 7), (sb + 41, 9.4), (sb + 45, 9.4), (sb + 45, 4.5), (sb + 38, 3.5), (sb + 37, 0)], *q, 'mach_alu', 36)); part('gb_slave_cup', L([(sb + 20.5, 9.5), (sb + 26, 9.0), (sb + 28, 8.5), (sb + 28, 6.1), (sb + 24, 6.1), (sb + 23.6, 7.4), (sb + 20.5, 8.5)], *q, 'rubber', 36, True)); part('gb_slave_spring', spring(P(q[0], sb + 8, q[1]), P(q[0], sb + 26, q[1]), .0056, .0011, 5, 'steel', 8))
part('gb_slave_rod', L([(sb + 37.4, 0), (sb + 38, 2), (sb + 40, 3.2), (sb + 44, 3.4), (rod0 - 2, 3.6), (rod0 + 1, 4.4), (rod0 + 4, 3.4), (rod0 + 5.4, 0)], *q, 'zinc', 24)); part('gb_slave_boot', L([(sb + 53, 12.6), (sb + 53.5, 15.4), (sb + 58, 16), (sb + 60.5, 14), (sb + 62, 15.5), (sb + 64, 15.5), (sb + 65, 11.5), (sb + 67, 13), (sb + 69, 13), (sb + 70, 8.5), (sb + 72, 9.5), (sb + 73.5, 9), (sb + 74.5, 5), (sb + 76, 4.8), (sb + 76, 3.5), (sb + 73, 3.7), (sb + 71, 7), (sb + 64, 11), (sb + 60.4, 12.5), (sb + 57, 12.6)], *q, 'rubber', 40, True))
bl = P(q[0] - 19, sb + 5, q[1] + 4); bd = (bl - P(q[0] - 6, sb + 7, q[1])).normalized(); part('gb_slave_bleeder', bolt(bl, bd, .0065, .010, 'zinc_yellow', flange=False), cyl(bl + bd * .003, bl + bd * .016, .003, 'zinc_yellow', 16, bevel=.0008), cyl(bl + bd * .0135, bl + bd * .021, .0052, 'rubber', 16, bevel=.0015)); part('gb_slave_ball', ball(bl - bd * .0112, 1.6))
part('gb_slave_bolts', *[bolt(P(q[0] + 2, sb + 46, q[1] + s * 29), (-1, 0, 0), .008, .026) for s in (-1, 1)])
cs += [loft([[P(xx, d, q[1] + s * 29 + h) for d, h in ((sb + 36, -9), (sb + 56, -9), (sb + 56, 9), (sb + 36, 9))] for xx in (q[0] + 16.2, q[0] + 33)], 'cast_alu') for s in (-1, 1)]; part('gb_case', *cs, smooth=40)
# master cylinder: outboard of the brake booster, bore along the car; push rod to the pedal's pin at y .470
CX, CMZ = .545, .640; F = FIREWALL_Y; M = lambda y, x=0, z=0: V((CX + x, F + y, CMZ + z)); ml = lambda pr, mat='steel', seg=36, closed=False: lathe(pr, M(0), AX, seg, mat, 'm', closed); BO = .00794
part('gb_cm_body', ml([(-.095, 0), (-.095, .0105), (-.092, .013), (-.012, .013), (-.010, .0175), (.012, .0175), (.012, BO), (-.086, BO), (-.087, 0)], 'cast_iron', 40, True), plate([(a * .001, b * .001) for a, b in round_poly([(-13, -33), (13, -33), (20, -12), (20, 12), (13, 33), (-13, 33), (-20, 12), (-20, -12)], 7, 4)], .007, M(-.0035), holes=[(0, 0, .0125)], material='cast_iron', bevel=.001), cyl(M(-.060, 0, .008), M(-.060, 0, .026), .011, 'cast_iron', 28, bevel=.001), cyl(M(-.090, 0, 0), M(-.106, 0, 0), .008, 'cast_iron', 24, bevel=.001), *[cyl(M(.0, 0, s * .024), M(.017, 0, s * .024), .004, 'steel', 16, bevel=.0006) for s in (-1, 1)])
part('gb_cm_nuts', *[nut(M(.005, 0, s * .024), AX, .008) for s in (-1, 1)]); part('gb_cm_gasket', plate([(a * .001, b * .001) for a, b in round_poly([(-13, -33), (13, -33), (20, -12), (20, 12), (13, 33), (-13, 33), (-20, 12), (-20, -12)], 7, 4)], .0009, M(-.0004), holes=[(0, 0, .018)], material='gasket', bevel=.0001))
part('gb_cm_piston', ml([(-.046, 0), (-.046, .005), (-.044, .0052), (-.044, .0077), (-.041, .0077), (-.041, .0050), (-.012, .0050), (-.012, .0077), (-.004, .0077), (-.004, .0055), (.004, .0055), (.004, .0036), (-.002, .003), (-.003, 0)], 'mach_alu')); part('gb_cm_cups', ml([(-.0515, .0079), (-.046, .0076), (-.0442, .0072), (-.0442, .0050), (-.048, .0050), (-.0485, .0062), (-.0515, .0068)], 'rubber', 36, True), ml([(-.0185, .0079), (-.0125, .0076), (-.0125, .0051), (-.0155, .0051), (-.016, .0062), (-.0185, .0068)], 'rubber', 36, True))
part('gb_cm_spring', spring(M(-.086), M(-.046), .0052, .0011, 9, 'steel', 8)); part('gb_cm_ring', plate([(r * cos(a) * MM, r * sin(a) * MM) for r, A in ((8.8, range(12, 349, 12)), (6, range(348, 11, -12))) for a in A], .0012, M(.0055), material='steel_dark', bevel=.0002, seg=1), ml([(.0035, .0040), (.0035, .0077), (.0048, .0077), (.0048, .0040)], 'steel', 32, True))
PINY = .470 - F; part('gb_cm_rod', ml([(-.0025, 0), (-.002, .002), (0, .0034), (.003, .0034), (.0032, .0052), (.0036, .0052), (.004, .0034), (PINY - .013, .0034), (PINY - .013, 0)], 'zinc', 20), nut(M(PINY - .022), AX, .007), *[box(M(PINY - .001, s * .0065, 0), (.0025, .026, .014), 'zinc', .0008) for s in (-1, 1)], box(M(PINY - .0135), (.0155, .003, .014), 'zinc', .0008))
part('gb_cm_pin', cyl(M(PINY, -.0105), M(PINY, .0105), .004, 'steel', 20, bevel=.0005), tube(smooth_path([M(PINY, .0095, .006), M(PINY, .0095, -.004), M(PINY + .003, .0095, -.010), M(PINY + .006, .0095, -.004)], 6), .0008, 'steel', 8)); part('gb_cm_boot', ml([(.009, .0176), (.010, .0195), (.016, .0195), (.018, .013), (.021, .0145), (.024, .011), (.027, .012), (.030, .0055), (.033, .0055), (.033, .0036), (.029, .0040), (.018, .0108), (.012, .0176)], 'rubber', 36, True))
RS = M(-.060, 0, .026); part('gb_cm_reservoir', zl(RS, ((-3, 8), (-3, 13.5), (2, 14), (6, 15), (14, 20), (17, 21.5), (54, 21.5), (54, 23), (56, 23), (56, 20.5), (64, 20.5), (64, 18.5), (20, 19.7), (15, 18), (8, 13), (4, 8)), 'natural_plastic', 48, True), *[box(RS + V((0, -.0217, h)), (.016, .0008, .0012), 'black_plastic', 0) for h in (.028, .048)], *[text(t, RS + V((0, -.0218, h)), .0045, (1, 0, 0), (0, 0, 1), .0002, 'black_plastic') for t, h in (('MAX', .0515), ('MIN', .0245))])
part('gb_cm_fluid', zl(RS, ((-2, 0), (-2, 7.8), (4, 7.8), (8, 12.8), (15, 17.8), (20, 19.4), (45, 19.2), (45, 0)), 'fluid_brake', 40)); part('gb_cm_cap', zl(RS, [(57, 20.7), (57, 23.4), (69, 23.4), (71, 21.5), (71, 0), (69, 0), (69, 20.7)], 'black_plastic', 48), *[cyl(RS + V((.0236 * cos(a), .0236 * sin(a), .058)), RS + V((.0236 * cos(a), .0236 * sin(a), .068)), .0011, 'black_plastic', 8) for a in range(0, 360, 15)]); part('gb_cm_clamp', zl(RS, ((-2.5, 13.6), (-2.5, 14.8), (1.5, 14.8), (1.5, 13.6)), 'zinc', 40, True), box(RS + V((.0165, 0, -.0005)), (.006, .008, .004), 'zinc', .0008))
def flare(at, d, dia=.010): d = V(d).normalized(); return join([loft([[at + (_frame(d)[1] * cos(a) + _frame(d)[2] * sin(a)) * dia * .58 + d * s for a in range(0, 360, 60)] for s in (0, .013)], 'zinc_yellow'), cyl(at - d * .004, at + d * .015, dia * .38, 'zinc_yellow', 16, bevel=.0004)])
from lib import _frame
LZ = .574; LY = F - .010; m0 = M(-.106); BRK = P(-118, 34, 168); LE = V((.040, LY, LZ))
part('gb_line_body', tube(fillet_path([m0, m0 + V((0, -.022, 0)), V((CX, F - .128, LZ - .016)), V((CX - .030, LY, LZ - .016)), V((.30, LY, LZ - .016)), V((.15, LY, LZ - .006)), LE], .014, 8), .0024, 'steel_dark', 12), flare(m0 + V((0, .001, 0)), (0, -1, 0)), flare(LE, (1, 0, 0)), *[join([box((x, F - .0045, LZ + dz), (.016, .009, .012), 'zinc', .001), ring((x, LY, LZ + dz), (1, 0, 0), .0045, .0023, .014, 'rubber', 20)]) for x, dz in ((.42, -.016), (.24, -.012), (.10, -.006))])
hp = smooth_path([LE - V((.004, 0, 0)), LE - V((.035, 0, 0)), LE + V((-.085, -.012, -.010)), BRK + V((.045, .004, .012)), BRK + V((.006, 0, 0))], 10); part('gb_line_hose', tube(hp, .0052, 'rubber', 16), *[cyl(a, a + (b - a).normalized() * .020, .0068, 'zinc', 20, bevel=.0008) for a, b in ((hp[0], hp[1]), (hp[-1], hp[-2]))])
part('gb_line_bracket', box(BRK + V((-.002, 0, -.004)), (.003, .026, .034), 'zinc_yellow', .0008), loft([[P(-119, d, 150), P(-119, d + 3, 150), P(-88, d + 3, 176), P(-88, d, 176), P(-93, d, 152)] for d in (13.2, 13.3)], 'zinc_yellow'), box((P(-118, 21, 151) + P(-118, 34, 158)) / 2, (.004, .028, .014), 'zinc_yellow', .0008))
cl = P(q[0] - 14, sb + 34, q[1] + 58); lp = [cl + V((-.004 * k / 24, .024 * math.cos(TAU * k / 24 + .9), .024 * math.sin(TAU * k / 24 + .9))) for k in range(0, 34)]; inl = P(q[0], sb + 5, q[1] + 22)
lp2 = smooth_path([BRK + V((-.004, 0, 0)), BRK + V((-.022, .002, -.004)), P(-168, 44, 135), P(-196, 46, 100), P(-204, 48, 62)] + lp[::4] + [inl + V((-.004, .010, .022)), inl + V((0, 0, .012)), inl], 8); part('gb_line_gearbox', tube(lp2, .0024, 'steel_dark', 12), flare(BRK + V((-.003, 0, 0)), (-1, 0, 0)), flare(inl, (0, 0, 1)))
export('gearbox')
