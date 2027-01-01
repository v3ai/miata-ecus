"""System `gearbox` (gb_): clutch, clutch hydraulics, 5-speed gearbox M15M-D with its whole gear train, shift linkage and lever.
Shapes are read off the section drawings in Mazda's manuals. Across the shafts the scale comes from the 6306 input bearing, the 15 mm shaft nose
and the 68.5 mm shaft distance; lengths are fitted to bell face and lever axis in hard.py (Mazda's side elevation).
P(x, d, z): millimetres, x to the car's left, d behind the bell housing face on the drawing's scale (lever axis = 860), z above the main shaft."""
from lib import *
import numpy as np
from fusion import *          # part, carve and flush from here: pieces become closed, fused solids
from engine_if import BELL_BOLTS_BLOCK, BELL_BOLTS_PAN, BELL_DOWELS, FLYWHEEL_FACE_Y, CLUTCH_BOLT_R, STARTER
MM = .001; K = (SHIFT[1] - BELL_Y) / .860; AX = (0, 1, 0)
# the numbers d below were first read too short in the middle of the gearbox; ST puts them on the stations of the section drawing (joints, bearings, gears, speedometer gear). Two side photos give the joints within 6 mm of it.
ST = [(0, 0), (120, 120), (148, 154), (171, 177), (193, 200.5), (238, 251.5), (279, 293.5), (303, 319), (342.5, 360), (366, 384.5), (386.5, 406), (410, 432), (454, 477.5), (474.4, 501), (500, 527), (620, 653), (665, 698), (772, 772), (2000, 2000)]; ST_ON = True
def W(d): return float(np.interp(d, *zip(*ST))) if ST_ON and 0 < d < 772 else d
def U(d): return float(np.interp(d, [b for _, b in ST], [a for a, _ in ST])) if ST_ON and 0 < d < 772 else d      # back again
def P(x, d, z=0): return V((x * MM, BELL_Y + W(d) * K * MM, MAIN_Z + z * MM))
def D(y): return U((y - BELL_Y) / (K * MM))          # car y -> d
cos = lambda a: math.cos(math.radians(a)); sin = lambda a: math.sin(math.radians(a))
CZ = (COUNTER[1] - MAIN_Z) / MM; CD = -CZ           # countershaft below the main shaft
TEETH = {'in': (21, 38), '3': (25, 34), '2': (24, 23), '1': (26, 15), '5': (18, 40)}; REV = (27, 17, 13); REV_M = 3.1; HELIX = 26
# --- small builders, all along the car's y
def L(pr, x=0, z=0, mat='steel', seg=48, closed=False): return lathe([(W(d) * K * MM, r * MM) for d, r in pr], P(x, 0, z), AX, seg, mat, 'l', closed)
def C(d0, d1, r, mat='steel', x=0, z=0, seg=32, b=.5, r2=None): return cyl(P(x, d0, z), P(x, d1, z), r * MM, mat, seg, 'c', b * MM, None if r2 is None else r2 * MM)
def R(d0, d1, ro, ri, mat='steel', x=0, z=0, seg=48, b=.4):
    b = min(b, (d1 - d0) / 3, (ro - ri) / 3); return L([(d0, ri + b), (d0, ro - b), (d0 + b, ro), (d1 - b, ro), (d1, ro - b), (d1, ri + b), (d1 - b, ri), (d0 + b, ri)], x, z, mat, seg, True)
def Bx(x, d, z, sx, sd, sz, mat='steel', b=1, rot=None): return box(P(x, d, z), (sx * MM, sd * K * MM, sz * MM), mat, b * MM, 2, 'b', rot)
def ry(a): return Matrix.Rotation(math.radians(a), 3, 'Y')     # turns z towards x
def ball(at, r, mat='steel_polished', seg=14): return lathe([(r * MM * math.sin(t), r * MM * math.cos(t)) for t in [math.radians(-90 + 30 * i) for i in range(7)]], at, (0, 1, 0), seg, mat, 'ball')
def zl(at, pr, mat, seg=40, closed=False, ax=(0, 0, 1)): return lathe([(a * MM, r * MM) for a, r in pr], at, ax, seg, mat, 'z', closed)
def turn(o, a, x=0, z=0): c = P(x, 0, z); apply(o); o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, 'Y') @ Matrix.Translation(-c)); return o
def rp(pair, k): return CD * TEETH[pair][k] / sum(TEETH[pair])
def lead(d_main, d0, d1, r): return -90 + math.degrees((W(d_main) - (W(d0) + W(d1)) / 2) * K * math.tan(math.radians(HELIX)) / r)      # keeps slanted teeth in mesh when the partner stands further along
def G(d0, d1, n, r, bore, hand, at, x=0, z=0, web=None, mat='steel', seg=5, gap=False, helix=HELIX):
    """gear with a tooth (or a gap) centred on angle `at`: 0 = car's left, 90 = down."""
    o = gear((P(x, d0, z) + P(x, d1, z)) / 2, AX, n, r * MM, (W(d1) - W(d0)) * K * MM, bore * MM, hand * helix, mat, 'g', 3, None if not web else tuple(q * MM for q in web))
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
    a0 = 90 if n % 4 else 0; o += [ball(P(x + m * cos(a0 + 360 * k / n), dm, z + m * sin(a0 + 360 * k / n)), rb, seg=18) for k in range(n)]
    for sd in (-1, 1):                                                                       # cage: two pressed halves, riveted between the balls
        S = []
        for i in range(12 * n):
            t = 360 * i / (12 * n); u = abs(((t - a0) * n / 360 + .5) % 1 - .5) * TAU / n * m; h = max(.05, math.sqrt(max(0, (rb * 1.05) ** 2 - u * u)))
            S.append([P(x + q * cos(t), dm + sd * v / K, z + q * sin(t)) for q, v in ((m - rb * .42, h), (m + rb * .42, h), (m + rb * .42, h + .9), (m - rb * .42, h + .9))])
        o.append(loft(S, 'steel_dark', 'cage', closed=True))
    return join(o + [C(dm - 1.5 / K, dm + 1.5 / K, .9, 'steel_dark', x + m * cos(a0 + 360 * (k + .5) / n), z + m * sin(a0 + 360 * (k + .5) / n), 8, .3) for k in range(n)])
def needles(d0, d1, ri, ro, n, x=0, z=0):
    m = (ri + ro) / 2; r = (ro - ri) / 2 * .96; return join([C(d0 + 1, d1 - 1, r, 'steel_polished', x + m * cos(360 * k / n), z + m * sin(360 * k / n), 7, 0) for k in range(n)] + [R(a, a + 1, m + r * .8, m - r * .8, 'steel_dark', x, z, 48, .1) for a in (d0, d1 - 1)])
def snap(d, w, ro, ri, x=0, z=0, gap=24, mat='steel_dark'):
    A = [gap / 2 + (360 - gap) * k / 40 for k in range(41)]; return plate([(r * cos(a) * MM, r * sin(a) * MM) for r, q in ((ro, A), (ri, A[::-1])) for a in q], w * K * MM, P(x, d, z), material=mat, bevel=.0002, seg=1)
def bolts(L_, d, dia, length, out=1, mat='zinc_yellow'): return join([bolt(P(x, d, z), (0, out, 0), dia * MM, length * MM, mat) for x, z in L_])
def pinr(c, v, r=2.5): return tube([V(c) - V(v), V(c) + V(v)], r * MM, 'steel_dark', 14, wall=.0008)
def hexz(secs, at, r): return cut(loft(secs, 'steel'), cyl(V(at), V(at) + V((0, 0, .4)), r * MM, seg=32))
def hexn(secs, r, z): return cut(loft(secs, 'steel'), C(400, 500, r, 'steel', 0, z, 40))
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
    return plate([(x * MM, z * MM) for x, z in o], (W(d1) - W(d0)) * K * MM, (P(0, d0, 0) + P(0, d1, 0)) / 2, holes=[tuple(q * MM for q in h) if not hasattr(h[0], '__len__') else [(x * MM, z * MM) for x, z in h] for h in holes], material=mat, bevel=b * MM, seg=1)
def dots(r, n, a0=0): return [(r * cos(a0 + 360 * k / n), r * sin(a0 + 360 * k / n)) for k in range(n)]

MATS['gear_red'] = ('b3201c', 0, .5, {})                                                 # speedometer gear: the 23-tooth one is red
reset()
# =====================================================================================================================  clutch
FF = D(FLYWHEEL_FACE_Y); CB = CLUTCH_BOLT_R / MM                                        # flywheel's friction face; linings 3.5 (front) and 3.8 mm (Mazda)
B6 = YEAR < 1994                                                                        # 1.6 cars: disc 200 x 130 mm, linings 3.5 and 3.5 mm, smaller cover; the release parts are the same
LO, LI, T1, T2, PF = (100, 65, 3.5, 3.5, FF + 8.1) if B6 else (107.5, 75, 3.8, 4.1, FF + 9.1)       # lining: outer and inner radius, front and rear thickness; face of the pressure plate
rk = (lambda q: round(q * .93, 2)) if B6 else (lambda q: q)                               # the small cover drawn in the same proportion as the disc
rd = (lambda q: round(31 + (q - 31) * .9, 2)) if B6 else (lambda q: q)                    # diaphragm: its fingers end on the same release bearing
RSP, RPN, DR = (38, 52.3, 7.6) if B6 else (41, 56, 0)                                    # damper springs, stop pins, rim of the disc's plate
def facing(d0, d1, side):
    n = 24; o = [R(d0, d1, LO, LI, 'friction', seg=96, b=.3)] + [Bx((82.5 if B6 else 91.2) * cos(a), side, (82.5 if B6 else 91.2) * sin(a), 34 if B6 else 32, .5, 1.6, 'black_plastic', 0, ry(-a)) for a in [360 * (k + .5) / n for k in range(n)]]
    return join(o + [R(side - .25, side + .25, 3.6, 1.6, 'brass', ((74 if B6 else 84) if k % 2 else (91 if B6 else 99)) * cos(360 * k / n), ((74 if B6 else 84) if k % 2 else (91 if B6 else 99)) * sin(360 * k / n), 14, .1) for k in range(n)])
part('gb_disc_lining_f', facing(FF, FF + T1, FF)); part('gb_disc_lining_r', facing(FF + T1 + 1.1, FF + (T1 + 1.1 + T2 if B6 else 9.0), FF + (T1 + 1.1 + T2 if B6 else 9.0)))
sect = lambda q, a: (q * cos(a), q * sin(a))
cush = [slab([sect(q, 30 * k + a) for q, a in ((66 - DR, -9), (78 - DR, -13), (LO - 1.5, -13.5), (LO - 1.5, 13.5), (78 - DR, 13), (66 - DR, 9))], FF + T1, FF + T1 + 1.1, mat='steel_dark', b=.2, rnd=2) for k in range(12)]
WIN = [60 * k + 30 for k in range(6)]; dc = FF + 18                                     # springs; plane of the hub's flange
def window(a, r, h, w): return [(r * cos(a) - s * h * sin(a) + t * w * cos(a), r * sin(a) + s * h * cos(a) + t * w * sin(a)) for s, t in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
def dplate(d, ro): return slab(dots(ro, 72), d, d + 2, [window(a, RSP, 14, 8.2) for a in WIN] + [(0, 0, 19)] + [(*sect(RPN, a + 30), 3.2) for a in WIN], 'steel_dark', .4, 0)
part('gb_disc_plate', L([(FF + T1 - .2, 72 - DR), (FF + T1 + 1.2, 72 - DR), (FF + T1 + 1.2, 66 - DR * .65), (dc - 4.2, 62.5 - DR * .6), (dc - 4.2, 59 - DR * .6), (dc - 6, 59 - DR * .6), (dc - 6, 62 - DR * .6), (FF + T1 - .2, 66.8 - DR * .65)], closed=True, mat='steel_dark', seg=72), dplate(dc - 6, 58 if B6 else 62.6), dplate(dc + 4, 57 if B6 else 60), *cush,
     *[C(dc - 7.4, dc + 7, 3, 'steel', *sect(RPN, a + 30), 12) for a in WIN], *[C(FF + T1 - .9, FF + T1 + 2.0, 2.4, 'steel', *q, 10) for q in dots(69 - DR * .95, 12)])
part('gb_disc_hub', teeth(dc - 13, dc + 17, 22, 10.8, 12.3, 17, ph=.5, cham=1), slab(dots(49 if B6 else 52, 72), dc - 1.8, dc + 1.8, [window(a, RSP, 13.6, 7.6) for a in WIN] + [(0, 0, 16.5)], 'steel', .4, 0), R(dc - 4, dc - 1.8, 27, 17.2, 'friction'), R(dc + 1.8, dc + 4, 27, 17.2, 'friction'))
for i, a in enumerate(WIN):
    c = V((-sin(a), 0, cos(a))) * .0136; o = P(RSP * cos(a), dc, RSP * sin(a)); part(f'gb_disc_spring_{i + 1}', spring(o - c, o + c, .0055, .0029, 5.5, 'spring_paint' if i % 2 else 'steel_dark', 8), *([spring(o - c * .97, o + c * .97, .0027, .0014, 8, 'steel', 6)] if i % 2 else []))
PP = FF + 9.1; TRI = (30, 150, 270)                                                     # pressure plate face
part('gb_pressure_plate', L([(PF, LI - .5), (PF, rk(108.5)), (PP + 1, rk(109.5)), (PP + 12, rk(109.5)), (PP + 13, rk(108.5)), (PP + 13, rk(100)), (PP + 18, rk(98)), (PP + 19.5, rk(96)), (PP + 18, rk(93)), (PP + 11, rk(91)), (PP + 11, LI + 1), (PP + 10, LI - .5)], mat='cast_iron', seg=96, closed=True), *[R(PP + 3, PP + 14, 7, 3.2, 'cast_iron', *sect(rk(113), a), 20) for a in TRI])
DS = PP + 19.6; NF = 18; vs = []; fs = []; rows = [(103, -2.2), (92, 0), (80, 2.4), (72, 4.0), (60, 6.2), (48, 8.6), (38, 10.6), (31, 10.4)]; rows = [(rd(q), h) for q, h in rows]      # diaphragm: 18 fingers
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
part('gb_fulcrum_rings', *[lathe([((d + 1.7 * sin(t)) * K * MM, (rd(88) + 1.7 * cos(t)) * MM) for t in range(0, 360, 36)], P(0, 0, 0), AX, 72, 'steel', 'f', True) for d in (DS - 1.6, DS + 5.4)], *[C(DS - 4, DS + 11, 2.2, 'steel', *q, 10) for q in dots(rd(88), 9, 10)])
CO = 116.5 if B6 else 124; cov = L([(FF + .1, CO), (FF + .1, rk(112.8)), (PP + 20, rk(111.5)), (DS + 6.5, rk(104)), (DS + 7.4, rd(99)), (DS + 7.4, rd(77)), (DS + 5.6, rd(74.5)), (DS + 7.6, rd(74)), (DS + 9.4, rd(76)), (DS + 9.4, rd(100)), (DS + 8.4, rk(105)), (PP + 22, rk(113.6)), (FF + 2.4, rk(115.2)), (FF + 2.4, CO)], mat='black_paint', seg=96, closed=True)
cut(cov, [Bx(*[sect(rk(116), a)[0], PP + 8, sect(rk(116), a)[1]], 26, 13, 34, b=3, rot=ry(-a)) for a in TRI] + [Bx(sect(CO + 8, a)[0], FF, sect(CO + 8, a)[1], 22, 20, 38, b=0, rot=ry(-a)) for a in range(0, 360, 60)])
cut(cov, [cyl(P(CB * cos(a), FF - 4, CB * sin(a)), P(CB * cos(a), FF + 9, CB * sin(a)), .0034, seg=20) for a in (105, -15, -135)])      # the flywheel's three dowels
CBO = dots(CB, 6, 30); part('gb_clutch_cover', cov, *[R(FF + 2.3, FF + 3.6, 7, 4.2, 'black_paint', *q, 20) for q in CBO])
part('gb_clutch_straps', *[Bx(sect(rk(113), a)[0], PP + 15.2 + i * .8, sect(rk(113), a)[1], 9, .7, 40, 'steel', .2, ry(-a)) for a in TRI for i in range(3)], *[C(PP + 2.5, PP + 18.5, 3, 'steel', *sect(rk(113), a), 12) for a in TRI]); part('gb_clutch_bolts', bolts(CBO, FF + 3.6, 8, 18))
SL = 19.4; TB = DS + 13.1                                                       # radius of the guide sleeve; front face of the release bearing
part('gb_release_race', L([(TB, 27.5), (TB, 33), (TB + 1.5, 34.5), (TB + 12, 34.5), (TB + 12, 32.5), (TB + 4, 32.5), (TB + 3, 31), (TB + 2.2, 26)], mat='steel_polished', seg=64, closed=True), *[ball(P(29.2 * cos(30 * k), TB + 8.5, 29.2 * sin(30 * k)), 3.2) for k in range(12)])
part('gb_release_collar', L([(TB + 5, 23.4), (TB + 5, 26), (TB + 13, 26), (TB + 14, 36.5), (TB + 19, 36.5), (TB + 19.5, 27), (TB + 28, 25), (TB + 28, SL + .3), (TB + 9, SL + .3)], mat='steel_dark', seg=64, closed=True), *[Bx(0, TB + 16.5, s * 38, 14, 5, 9, 'steel_dark', 1.2) for s in (-1, 1)])
# fork: steel stamping on a ball stud, its outer end passes the window on the right side of the bell
PV = (-60., -14.); FD = TB + 25; u = V((-108, 0, -30)).normalized(); n_ = V((-u.z, 0, u.x)); ax2 = V((PV[0], 0, PV[1]))
def fk(s, t, h): q = ax2 + u * s + n_ * t; return P(q.x, FD + h, q.z)
arm = [loft([[fk(s, -w, h), fk(s, -w, h - e), fk(s, -w + 2.4, h - e - 1.6), fk(s, w - 2.4, h - e - 1.6), fk(s, w, h - e), fk(s, w, h), fk(s, w - 2.4, h), fk(s, w - 2.6, h - e + 1), fk(s, -w + 2.6, h - e + 1), fk(s, -w + 2.4, h)] for s, w, h, e in ((-26, 16, 3, 7), (-12, 17, 3, 9), (0, 16, 3, 10), (20, 14, 3, 11), (50, 12.5, 2, 11), (96, 11, 1, 10), (130, 9.5, 0, 8), (144, 8, 0, 6))], 'steel_dark')]
arm += [tube(smooth_path([fk(-22, s * 11, -1), fk(-34, s * 26, 0), fk(-50, s * 35.5, 0), fk(-66, s * 34, -.6), fk(-74, s * 29.5, -.6)], 6), lambda t: .0058 - .0014 * t, 'steel_dark', 12) for s in (-1, 1)]
part('gb_fork', *arm); part('gb_fork_spring', tube(smooth_path([fk(-58, -39, -12), fk(-40, -32, -11), fk(-20, -14, -12), fk(-9, -9, -11.5), fk(6, -7.5, -10.5), fk(9, 0, -10.5), fk(6, 7.5, -10.5), fk(-9, 9, -11.5), fk(-20, 14, -12), fk(-40, 32, -11), fk(-58, 39, -12)], 6), .0009, 'steel', 8))
part('gb_fork_stud', ball(P(PV[0], FD + .5, PV[1]), 7.4, seg=24), L([(FD + 4, 0), (FD + 4, 5), (FD + 9, 5), (FD + 9, 9.5), (FD + 14, 9.5), (FD + 14, 6), (147, 6), (148, 5), (148, 0)], *PV, 'steel', 24))
# =====================================================================================================================  cases
CORE = (0, -20)
bell0 = [(-105, 183), (74, 183), (86, 179), (92, 168), (98, 122), (128, 80), (152, 40), (173, 12), (174, -20), (164, -62), (141, -104), (112, -120), (66, -156), (-82, -156), (-118, -128), (-150, -88), (-172, -52), (-182, -20), (-184, 30), (-200, 72), (-200, 100), (-186, 106), (-116, 110), (-108, 124)]
bell1 = [(-96, 183), (73, 183), (88, 126), (118, 82), (142, 42), (156, 0), (148, -60), (124, -100), (92, -128), (50, -146), (-76, -146), (-112, -122), (-142, -84), (-158, -40), (-158, 10), (-150, 60), (-128, 92), (-100, 108)]
def octo(o=0, top=84, bot=-131): return [(-52 - o, top + o), (40 + o, top + o), (74 + o, 50), (90 + o, 14), (90 + o, -62), (76 + o, -88), (52 + o, bot + 9 - o), (44, bot - o), (-44, bot - o), (-54 - o, bot + 9 - o), (-76 - o, -92), (-76 - o, 14), (-66 - o, 58)]
BELL = Cast([(-.01, pol(bell0, CORE)), (14, pol(bell0, CORE)), (46, pol(bell1, CORE)), (78, oval(-4, 7, 148, 154, 2.1, CORE)), (112, oval(-1, 5, 130, 136, 2.1, CORE)), (150, oval(1, 0, 115, 126, 2.15, CORE)), (200, oval(4, -11, 101, 116, 2.3, CORE)), (258, oval(6, -21, 91, 106, 2.5, CORE)), (300, pol(octo(), CORE)), (343, pol(octo(), CORE))])
case = BELL.shell(1.2, 342.4, 5.5, 13); cut(case, Bx(-150, FD - 4, -42, 90, 46, 46, b=6))     # window for the fork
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
dome = L([(12, 37), (12, 43), (40, 43), (50, 38), (56, 26), (58, 0), (54, 0), (52, 24), (47, 34), (38, 38)], sx, sz, 'cast_alu', 48, closed=True); cut(dome, [cyl((0, BELL_Y - .01, MAIN_Z), (0, .3325, MAIN_Z), .1465, seg=96), loft([[BELL.pt(d, k, -5.2) for k in range(NP)] for d in sorted({5, 70} | {q[0] for q in BELL.q if 5 < q[0] < 70})], 'cast_alu')]); cs.append(dome); pocket = L([(16, 0), (16, 36.7), (38, 37.7), (46.8, 33.8), (51.7, 24), (53.7, 0)], sx, sz, 'cast_alu', 48)        # over the starter's pinion, open towards the ring gear
# the gear chamber has its own roof: above it the dry space of the bell runs back as a wedge
CHB = [(153, 0), (157, 4), (164, 7), (180, 8.5), (200, 11), (222, 17), (240, 26), (252, 40)]; c0 = pol([(x, z) for x, z in [(1 + 84 * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), -31 + 97 * math.copysign(abs(math.sin(t)) ** .8, math.sin(t))) for t in [TAU * k / 120 for k in range(120)]]], CORE)[1]
CH = Cast([(d, (CORE, [min(a + g, b - 2.5) for a, b in zip(c0, BELL.at(d)[1])])) for d, g in CHB])
cs += [CH.shell(153, 252, 5, 14), slab(CH.outline(155, -1), 153, 161, [(0, 0, 36), (0, CZ, 26)], b=1, rnd=0), R(148.5, 170, 43, 36, 'cast_alu', seg=64), R(153, 170, 32.5, 26, 'cast_alu', 0, CZ, 48)]
cs += [C(144, 156, 10.5, 'cast_alu', x, z, 28, 1.5) for x, z in ((49.1, 40.6), (65.3, 14))]                       # round pads in front of the shift rails
for a in range(-60, 241, 30):
    rr_ = min(107, CH.at(155)[1][round(a / 360 * NP) % NP] - 22 * max(0, sin(a)) - (3 if a > 0 else 20)); q = [(48, 141), (48 + (rr_ - 48) * .55, 134), (rr_, 131 if rr_ > 90 else 139)]
    cs.append(loft([[P(r * cos(a) - s * 2.2 * sin(a), d, r * sin(a) + s * 2.2 * cos(a)) for s, d in ((-1, 156), (1, 156), (1, f), (-1, f))] for r, f in q], 'cast_alu'))
cs += [Bx(0, 292, 73, 7, 100, 20, 'cast_alu', 1), Bx(0, 292, -122, 7, 100, 10, 'cast_alu', 1), Bx(4, 316, 85, 26, 24, 5, 'cast_alu', 1.5)]
cs += [BELL.hoop(d, 5.5, 5) for d in (108, 146, 262)] + [BELL.rib(a, 20, 106, 5, 5) for a in (90, 62, 118, 200, 240, 300, 340)] + [BELL.rib(a, 108, 335, 4, 4.5) for a in (90, 180, 0, 270)]
LUG6 = [(55.1, 75.2), (-36.9, 75.6), (-68.0, 11.7), (94.6, -60.5), (39.6, -123.0), (-41.7, -123.0)]; LUG2 = [(-56.3, 55.1), (80.6, -79.9)]; DOW = [(95.0, 10.9), (-69.4, -60.1)]; LUGS = LUG6 + LUG2
around = lambda a, b: [(x, z, a) for x, z in LUGS] + [(x, z, b) for x, z in DOW]; OUTL, INL = rim(pol(octo(3), CORE)[1], around(9.5, 6.8), True), rim(pol(octo(-7), CORE)[1], around(7.6, 5.6), False); dip = lambda L_, w, h: [(x, z - h * max(0, 1 - abs(x) / w)) if z > 0 else (x, z) for x, z in L_]; INL = dip(INL, 19, 14); OUTN = dip(OUTL, 12, 12); FH = [(x, z, 4.6) for x, z in LUGS] + [(x, z, 3.2) for x, z in DOW]
def flange(d0, d1, extra=(), mat='cast_alu', inner=True, b=.8, out=None): return [slab(out or OUTL, d0, d1, ([INL] if inner else []) + FH + list(extra), mat, b, 0)]
cs += flange(331, 342.4) + [R(314, 335, 8.5, 4, 'cast_alu', x, z, 20, 2) for x, z in LUGS]
FP = P(97, 226, -36); cs += [lathe([(-.009, .0145), (.006, .0135), (.0065, .0095), (-.009, .0095)], FP, (1, 0, 0), 28, 'cast_alu', 'pl', True), text('M526', P(-77.2, 312, -28), .013, (0, 0, 1), (0, 1, 0), .0006, 'cast_alu')]
def dowel(d0, d1, r, ri, x, z): return R(d0, d1, r, ri, 'steel', x, z, 20, .5)
part('gb_bell_dowels', *[dowel(-7, 7, 7, 5.2, x / MM, (z - MAIN_Z) / MM) for x, z in BELL_DOWELS]); part('gb_bell_bolts', *[bolt((x, y, z), AX, .010, y - .2776, 'zinc_yellow') for i, (x, z) in enumerate(BELL_BOLTS_BLOCK) for y in [BRK + .004 if i == 3 else P(0, 16, 0).y]],
     *[bolt((x, y, z), (0, -1, 0), .010, .3115 - y, 'zinc_yellow') for (x, z), y in zip(BELL_BOLTS_PAN, (.2778, .2817, .2817, .2778))])      # from the pan's side: the ring gear leaves no room for heads in the bell
def bx(s, w, h): return [fk(s, a, b) for a, b in ((-h, w), (-h * .6, w * 1.12), (h * .6, w * 1.12), (h, w), (h, -w), (h * .6, -w * 1.12), (-h * .6, -w * 1.12), (-h, -w))]
boot_ = loft([bx(*q) for q in ((72, 22.4, 22.4), (87, 22.4, 22.4), (89, 34, 35), (95, 34, 35), (96.5, 24, 24), (99, 24, 24), (100.5, 28, 28), (104, 28, 27), (110, 23, 21), (112, 19, 18), (114, 20, 19), (117, 15, 15), (120, 10.6, 12), (123, 10, 11.4))], 'rubber'); win_boot = copy(boot_)
cut(boot_, loft([bx(*q) for q in ((68, 19.6, 19.6), (95, 19.6, 19.6), (99, 21, 21), (101.5, 25, 25), (103.5, 25, 24), (109, 20, 18), (113, 16, 15), (116, 12.5, 12.5), (119.5, 7.6, 9))], 'rubber')); part('gb_fork_boot', boot_, smooth=30)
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
wa = lambda L_: [(-(px - 508) * .233, (403 - py) * .233) for px, py in L_]
WINS = [wa(q) for q in ([(333, 86), (458, 86), (490, 118), (490, 178), (440, 200), (412, 168), (390, 130), (345, 118)], [(530, 120), (570, 88), (604, 88), (622, 128), (684, 138), (684, 163), (640, 168), (560, 150), (530, 165)], [(668, 200), (730, 200), (786, 246), (790, 300), (706, 325)], [(705, 366), (742, 362), (750, 394), (706, 394)], [(710, 432), (803, 436), (806, 510), (710, 484)],
    [(712, 510), (806, 562), (806, 606), (698, 606)], [(694, 640), (752, 644), (758, 680), (776, 702), (692, 694)], [(678, 733), (782, 748), (768, 798), (718, 844), (672, 812)], [(398, 903), (443, 903), (443, 934), (402, 934)], [(468, 903), (568, 895), (568, 934), (468, 934)], [(588, 893), (634, 893), (634, 934), (588, 934)], [(274, 792), (300, 790), (366, 874), (342, 876), (278, 812)])]
part('gb_bearing_housing', *flange(342.9, 365.9, hs + [round_poly(q, 1.6, 3) for q in WINS], inner=False, out=OUTN), C(364, 392.9, 4.6, 'cast_alu', IX + 34.3, IZ, 20), *[R(345, 368, r, 7.1, 'cast_alu', *RL[k], 24, 1) for k, r in (('12', 13.2), ('34', 13.2), ('5r', 12))], *[cyl(P(98, 354, z), P(84, 354, z), .0095, 'cast_alu', 24, bevel=.001) for z in (40.6, 25.2)], cyl(P(44.6, 354, 87.0), P(39, 354, 71), .0095, 'cast_alu', 24, bevel=.001))
part('gb_case_gasket_f', *flange(342.45, 342.85, mat='gasket', b=.05)); IH = Cast([(366, pol(octo(), CORE)), (474.2, pol(octo(), CORE))]); DP = P(6, 420, -134)
part('gb_mid_housing', IH.shell(366, 474.2, 5, 60), slab(octo(-3), 467, 474, [(0, 0, 31.2), (0, CZ, 26.2)] + [(x, z, 7.3) for x, z in RL.values()] + [round_poly(q, 1.6, 3) for i, q in enumerate(WINS) if i not in (0, 3, 6)] + [(56, -34, 14)], b=1, rnd=4), Bx(0, 420, 73, 7, 102, 20, 'cast_alu', 1), Bx(0, 420, -123, 7, 102, 8, 'cast_alu', 1), *flange(366, 375), *flange(465, 474.2), R(461.5, 474.2, 37, 31.1, 'cast_alu', seg=64), R(456, 474.2, 31.5, 26.1, 'cast_alu', 0, CZ, 48),
     *[C(370, 470, 7.2, 'cast_alu', x * .985, z * .985, 20) for x, z in LUGS], *[IH.rib(a, 372, 468, 3.5, 4.5) for a in (84, 122, 355, 330, 200, 180, 235, 305)], Bx(0, 402, 86, 22, 26, 8, 'cast_alu', 2), Bx(91, 420, -28, 8, 24, 18, 'cast_alu', 2), lathe([(-.008, .0150), (.004, .0140), (.0045, .0090), (-.008, .0090)], DP, (0, 0, -1), 28, 'cast_alu', 'dr', True), smooth=40)
part('gb_mid_gasket', *flange(474.25, 474.6, mat='gasket', b=.05)); part('gb_case_bolts', bolts(LUGS, 485.5, 8, 150)); part('gb_case_dowels', *[dowel(d, d + 15, 3.1, 1.6, x, z) for d in (334, 467) for x, z in DOW])
# extension housing
TE = D(1.0850); TC = (0, -4); RZ = 62.7                                                    # tail end; control rod above the main shaft
EX = Cast([(474.6, pol(octo(), TC)), (485, pol(octo(-1), TC)), (490, oval(15, -18, 76, 98, 3.2, TC)), (504, oval(14, -7, 73, 87, 3.0, TC)), (530, oval(9, 4, 66, 76, 2.8, TC)), (548, oval(5, 7.5, 60, 71, 2.7, TC)), (566, oval(1, 4, 52, 64, 2.6, TC)), (582, oval(0, -7, 47, 51, 2.4, TC)), (610, oval(0, -8, 45, 49, 2.3, TC)), (636, oval(0, -6, 43, 48, 2.2, TC)), (662, oval(0, -5, 41, 45, 2.2, TC)), (690, oval(0, -5, 38, 43, 2.1, TC)), (735, oval(0, -4, 35, 38, 2.0, TC)), (752, oval(0, -1, 33, 34, 2.0, TC)), (768, oval(0, 0, 31, 31, 2.0, TC)), (770, oval(0, 0, 29.6, 29.6, 2.0, TC)), (TE, oval(0, 0, 29.6, 29.6, 2.0, TC))])
ext = [EX.shell(474.6, TE - .5, 5, 40), *flange(474.7, 485.5), *[EX.hoop(d, 4, 5) for d in (590, 676, 720)], *[EX.rib(a, 484, 766, 4, 4) for a in (12, 348, 200, 165, 235, 305)], EX.rib(330, 500, 600, 4, 4), EX.rib(30, 500, 600, 4, 4), R(734, 742, 33, 20.5, 'cast_alu'), L([(742, 33), (TE - 20, 29), (TE - 20, 21.3), (742, 21.3)], mat='cast_alu', closed=True)]
# oil deflector ribs behind the flange, web down to the lower gusset
ext += [Bx(0, 500, 74, 6, 30, 10, 'cast_alu', 1), loft([[P(x, d, z) for d, z in ((486, -126), (498, -100), (530, -66), (556, -56), (585, -52), (603, -56), (594, -106), (500, -108), (490, -126))] for x in (30, 35)], 'cast_alu'), Bx(20, 545, -108, 34, 92, 4, 'cast_alu', 1)]
ext += [loft([[P(x, d, z) for d, z in ((612, -20), (742, -26), (742, -36), (612, -30))] for x in (30, 43)], 'cast_alu'), *[C(d - 7, d + 7, 7.5, 'cast_alu', 40, z, 20, 1) for d, z in ((616, -25), (738, -31))]]
ext += [R(546, 590, 15, 9.6, 'cast_alu', 0, RZ, 40, 1.2), R(786, 808, 15.5, 9.6, 'cast_alu', 0, RZ, 40, 1)]      # the rod's two bearings
def trough(d0, d1, za, zb, w=15, t=4): return [loft([[P(sd * w, d, 40), P(sd * (w + t), d, 40), P(sd * (w + t), d, z), P(sd * (w + t * .5), d, z + 1), P(sd * w, d, z)] for d, z in ((d0, za), ((d0 + d1) / 2, (za + zb) / 2), (d1, zb))], 'cast_alu') for sd in (-1, 1)]
FLO = [(580, 41), (640, 40), (700, 39), (824, 38)]
ext += trough(586, 700, 62, 58) + trough(700, 823, 72, 80) + [loft([[P(-18, d, z0), P(18, d, z0), P(18, d, z0 + 5), P(-18, d, z0 + 5)] for d, z0 in FLO], 'cast_alu')]
ext += [loft([[P(sd * 14, d, 42), P(sd * 18.4, d, 42), P(sd * 18.4, d, z), P(sd * 14, d, z)] for d, z in ((576, 20), (640, 26), (700, 24), (752, 24))], 'cast_alu') for sd in (-1, 1)] + [Bx(0, d, 34, 30, 5, 16, 'cast_alu', 1) for d in (642, 700, 751)]
hood = Cast([(700, oval(0, RZ - 6, 19, 20, 2.8)), (735, oval(0, RZ - 4, 19.5, 22, 2.8)), (823, oval(0, RZ - 3, 22, 24, 3))]).shell(700, 823, 4, 12)
cut(hood, loft([[P(sd * 30, d, z) for sd, d, z in ((-1, 690, 62), (-1, 736, 90), (-1, 690, 90))], [P(sd * 30, d, z) for sd, d, z in ((1, 690, 62), (1, 736, 90), (1, 690, 90))]], 'cast_alu')); ext.append(hood)      # its front edge is cut off at a slant
PY = (.796, .849); pz0, pz1 = .2550, .3925; pm = (pz0 + pz1) / 2; pd = sum(PY) / 2           # frame between the flanges of the power plant frame, right side
cage = box((-.0885, pd, pm), (.043, .086, pz1 - pz0), 'cast_alu', .0025); hz = (pz1 - pz0) / 2 - .009      # a cast box: roof and floor with the bolt holes, two windows, ribs between them
cut(cage, [plate(round_poly([(sd * .0215 - .0165, -hz), (sd * .0215 + .0165, -hz), (sd * .0215 + .0165, hz), (sd * .0215 - .0165, hz)], .006, 5), .036, (-.094, pd, pm), (0, 1, 0), (0, 0, 1), bevel=.0001) for sd in (-1, 1)] + [cyl((-.088, y, pz0 - .01), (-.088, y, pz1 + .01), .008, seg=32) for y in PY])
ext += [cage] + [ring((-.088, y, z), (0, 0, 1), .0135, .008, .010, 'cast_alu', 32, .001) for y in PY for z in (pz0 + .005, pz1 - .005)]
ext += [loft([[V((-.070, y, z)) for y, z in ((pd - .041, pz0 + .002), (pd + .041, pz0 + .002), (pd + .041, pz1 - .002), (pd - .041, pz1 - .002))], [P(-52, d, z) for d, z in ((488, -90), (580, -40), (580, 30), (488, 44))]], 'cast_alu')]      # shoulders that run into the housing
ext += [cyl(P(-22, 642.5, -33.5), P(10, 642.5, -33.5), .0215, 'cast_alu', 48, bevel=.002)]      # bulge round the speedometer gear
SG = 642.5; DZ = -33.5; TB4 = [(s * 18, U(d)) for s in (-1, 1) for d in (694, 742)]              # speedometer gears; bosses under the tail
ext.append(ring(P(-41, SG, DZ), (1, 0, 0), .0165, .0128, .026, 'cast_alu', 32, .001)); ext += [cyl(P(x, d, -30), P(x, d, -50.9), .008, 'cast_alu', 24, bevel=.001) for x, d in TB4]
ext += [cyl(P(-22, 541, 72), P(-50, 541, 72), .0125, 'cast_alu', 24, bevel=.001), cyl(P(48, 520, 57), P(70, 520, 62), .0135, 'cast_alu', 24, bevel=.001)]
ext = fuse(ext); ROOM = Cast([(d, (c, [q - 5.5 for q in r])) for d, (c, r) in EX.q])      # keep the room inside free of what was built into it from outside
def solid(d0, d1): return loft([[ROOM.pt(d, k) for k in range(NP)] for d in sorted({d0, d1} | {q[0] for q in ROOM.q if d0 < q[0] < d1})], 'cast_alu')
room = solid(505, 566); cut(room, [Bx(0, 500, 74, 6, 30, 10, 'cast_alu', 0), R(546, 595, 15, 9.6, 'cast_alu', 0, RZ, 40, 1.2)]); fing = C(505, 532, 15.6, 'cast_alu', 0, RZ, 40); part('gb_extension', *[cut(o, [copy(room), copy(fing), Bx(37, 522, 70, 14, 50, 15.6, 'cast_alu', 0), solid(566, 733), cyl(P(-17, SG, DZ), P(5, SG, DZ), .0190, seg=48), cyl(P(-52, SG, DZ), P(-10, SG, DZ), .0128, seg=40), C(545, 592, 9.6, 'cast_alu', 0, RZ, 40), C(780, 815, 9.6, 'cast_alu', 0, RZ, 40), C(733, 750, 20.5, 'cast_alu', 0, 0, 48)]) if len(o.data.polygons) > 2000 else o for o in ext], smooth=40); [bpy.data.objects.remove(o) for o in (room, fing)]
FT = [(-.034, 1.031), (.016, 1.037)]; zf = (.2505 - MAIN_Z) / MM; df = D(1.034)              # feet for the frame's rear plate
br = [Bx(0, U(718), -53, 56, 66, 4, 'cast_alu', 1.2), loft([[P(-34, U(d), z), P(28, U(d), z), P(28, U(d + 5), z), P(-34, U(d + 5), z)] for d, z in ((742, -53), (768, -74), (df - 13, zf + 4))], 'cast_alu')]
br += [loft([[P(x + e, U(d), z) for d, z in ((690, -52), (748, -52), (df + 14, zf + 7), (df + 14, zf + 2), (df - 20, zf + 2))] for e in (0, 4)], 'cast_alu') for x in (-35, 25)] + [ring((x, y, .2590), (0, 0, 1), .0105, .0045, .012, 'cast_alu', 24, .001) for x, y in FT]
foot = Bx(-9, df, zf + 3.2, 78, 32, 6.4, 'cast_alu', 1.2); cut(foot, [cyl((x, y, .24), (x, y, .275), .0045) for x, y in FT]); part('gb_tail_bracket', foot, *br); part('gb_tail_bracket_bolts', *[bolt(P(x, d, -55), (0, 0, -1), .008, .018) for x, d in TB4])
part('gb_tail_bush', R(TE - 78, TE - 20, 21.2, 19.25, 'brass', seg=64)); part('gb_output_seal', seal(TE - 16, TE - 5, 24.4, 19.15), L([(TE - 6, 25), (TE, 25), (TE, 21), (TE - 2, 19.3), (TE - 3.5, 20.5), (TE - 3.5, 23)], mat='rubber', seg=64, closed=True))
part('gb_vent', cyl(P(4, 316, 78), P(4, 316, 93), .004, 'steel', 16, bevel=.0005), lathe([(0, 0), (0, .0062), (.003, .0076), (.009, .0076), (.0115, .006), (.012, 0)], P(4, 316, 90), (0, 0, 1), 20, 'steel'))
def plug(at, ax, d): a = V(ax); return join([bolt(at + a * .0015, ax, d * MM, d * .7 * MM, 'zinc', flange=False), ring(at + a * .0007, ax, d * .8 * MM, d * .5 * MM, .0015, 'copper', 28, .0003)])
part('gb_filler_plug', plug(FP + V((.0065, 0, 0)), (1, 0, 0), 18)); dp = DP + V((0, 0, -.0045)); part('gb_drain_plug', plug(dp, (0, 0, -1), 18), cyl(dp + V((0, 0, .006)), dp + V((0, 0, .017)), .005, 'steel_dark', 16, bevel=.0005))
# =====================================================================================================================  shafts and gears
NO = 14.1 if D(FLYWHEEL_FACE_Y - .010) > 14.1 else D(FLYWHEEL_FACE_Y - .010)                 # nose, inside the pilot bearing
part('gb_input_shaft', C(NO, 38.5, 7.5, b=1), L([(37, 0), (37, 7.4), (39, 9.6), (41, 9.6), (41, 0)]), teeth(FF + 4, 84, 22, 11.9, 10.5, 7, cham=1.5), C(41, 84, 8.6, 'steel'), L([(82, 0), (82, 9.5), (90, 9.8), (122, 10.4), (133, 14), (148, 14), (149, 15), (170, 15), (170.2, 19.5), (171, 20), (172, 20), (172, 0)], mat='steel_polished', seg=64),
     G(170.6, 190, 21, rp('in', 0), 13.2, 1, 90), L([(189.5, 20), (189.7, 21.4), (193.4, 21.4), (193.5, 30), (199.5, 31.4), (205, 30.6), (205, 26), (201, 25), (199.5, 13.2), (189.5, 13.2)], closed=True, seg=64), teeth(193.5, 199.5, 42, 38, 36, 29, pt='r'))
part('gb_input_bearing', bearing(150, 169.5, 36, 15, 8)); part('gb_input_bearing_ring', snap(151, 1.8, 39.5, 34.5)); part('gb_input_ring', snap(148.6, 1.6, 18, 14.6)); part('gb_pilot_needles', needles(174, 196, 9.6, 13.1, 14))
SE = D(1.0660); S0 = D(.975)                                                              # splines for the sliding yoke, 24 teeth
part('gb_mainshaft', L([(174, 0), (174, 8.6), (175, 9.5), (199, 9.5), (200, 14), (209, 14), (209.5, 14.6), (222, 14.6), (222.5, 16), (258, 16), (258.5, 19.8), (261, 19.8), (261.2, 16), (290, 16), (291, 16.6), (315, 16.6), (316, 17.4), (369, 17.4), (370, 16.5), (401, 16.5), (402, 14.6), (428, 14.6), (429, 12.6), (482, 12.4), (486, 12.4), (487, 13.2), (560, 13), (625, 12.6), (632, 13.2), (654, 13.2), (655, 12.6), (S0 - 6, 12.4), (S0, 12.4), (S0, 0)], mat='steel_polished', seg=64),
     teeth(209, 222.5, 30, 16.4, 15, 8), teeth(291, 315, 32, 18.4, 16.8, 8), teeth(402, 420.5, 30, 16.2, 14.8, 8), teeth(S0 - 4, SE, 24, 13.9, 12.7, 8, cham=1.5), C(S0 - 5, SE, 10, 'steel'), L([(SE - .5, 0), (SE - .5, 12), (SE + 1, 10.8), (SE + 1, 0)]))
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
part('gb_idler_shaft', C(350, 398, 8.6, 'steel_polished', IX, IZ, 32), Bx(IX + 19, 395.5, IZ, 40, 5, 14, 'steel', 1.5), R(393, 398, 11.5, 8, 'steel', IX, IZ)); part('gb_idler_bush', R(373.5, 388.5, 10.25, 8.7, 'brass', IX, IZ)); part('gb_idler_washers', *[R(a, a + 1.4, 15, 8.8, 'steel', IX, IZ, 40, .2) for a in (370, 390.8)]); part('gb_idler_bolt', bolt(P(IX + 34.3, 398, IZ), AX, .006, .026, 'zinc_yellow', False))
part('gb_countershaft', C(152, 176, 12.5, 'steel_polished', 0, CZ), *[G(a, b, TEETH[k][1], rp(k, 1), 10, -1, lead(m, a, b, rp(k, 1)), 0, CZ, gap=True) for k, m, a, b in (('in', 180.3, 174.5, 192.5), ('3', 248, 238.6, 256.8), ('2', 270.25, 262, 279), ('1', 334, 326, 341.5))],
     L([(170, 0), (170, 16), (175, 17), (192, 19.5), (194, 18.7), (236, 18.7), (238, 20), (256, 20), (262, 20), (279, 20), (283, 18.8), (305, 18.2), (322, 18.4), (327, 18.8), (341, 18.8), (345, 16.5), (366, 16.5), (367, 13.6), (371, 13.6), (371, 0)], 0, CZ, 'steel'), teeth(368, 453.5, 20, 14.4, 13.2, 8, 'steel', 0, CZ), C(367, 454, 10, 'steel', 0, CZ), C(453, 472, 12.5, 'steel_polished', 0, CZ), C(471, 484, 10.5, 'steel', 0, CZ, 24, 1), *[R(472.5 + 1.5 * k, 473.3 + 1.5 * k, 11, 10.2, 'steel', 0, CZ, 24, .2) for k in range(7)])
part('gb_counter5', G(434, 453.4, 40, rp('5', 1), 15.8, -1, lead(444.55, 434, 453.4, rp('5', 1)), 0, CZ, web=(21, 38, 4), gap=True), teeth(434.2, 453.2, 20, 13.3, 14.7, 16.2, 'steel', 0, CZ, .5)); part('gb_counter_spacer', L([(389.6, 14.6), (389.6, 19), (425, 19), (433.6, 22), (433.6, 14.6)], 0, CZ, 'steel', 48, True)); part('gb_counter_spacer_f', R(366.6, 371.6, 21, 14.6, 'steel', 0, CZ))
part('gb_counter_brg_front', bearing(154.7, 169.5, 26, 12.5, 9, 0, CZ)); part('gb_counter_brg_centre', bearing(346, 365.6, 27.4, 16.6, 13, 0, CZ, True)); part('gb_counter_brg_rear', bearing(456, 471, 26, 12.5, 9, 0, CZ)); part('gb_counter_front_ring', snap(152.8, 1.6, 15.8, 12.2, 0, CZ)); part('gb_counter_brg_ring', snap(156, 1.6, 28.6, 25.2, 0, CZ)); part('gb_counter_shim', R(345.2, 345.8, 27.2, 22, 'steel', 0, CZ, 48, .1))
part('gb_counter_nut', hexn([[P(17.5 * cos(a), d, CZ + 17.5 * sin(a)) for a in range(0, 360, 60)] for d in (472.2, 480)], 10.6, CZ), R(479.8, 483, 13, 10.6, 'steel', 0, CZ, 32), R(471.1, 472.1, 18, 12, 'steel', 0, CZ))
part('gb_centre_bearing', bearing(346.5, 365.8, 36, 17.5, 9)); part('gb_centre_shim', R(345.3, 346.3, 35.8, 30, b=.1)); part('gb_rear_bearing', bearing(462.2, 479, 31, 12.5, 7)); part('gb_washer1', R(341.8, 345, 25, 17.5)); part('gb_washer_r', R(366, 371.2, 25, 17.5))
cp = [(6, 60), (15, 60), (25, 47.5), (37, 45.5), (46, 30), (54, 17), (78, 13), (80, -8), (74, -20), (64, -44), (58, -66), (36, -86), (30, -113), (-30, -112), (-36, -60), (-42, -34), (-47, -10), (-46, 18), (-20, 46)]; CPB = [(30, 40), (70, -9), (-32, -46), (-24, -104), (21, -106)]
part('gb_bearing_cover', slab(cp, 366.3, 370, [(0, 0, 27), (0, CZ, 23.5), (IX, IZ, 8.7)] + [(x, z, 4.3) for x, z in CPB], 'steel_dark', .5, 8)); part('gb_bearing_cover_bolts', bolts(CPB, 370, 8, 26)); part('gb_main_nut', hexn([[P(20.5 * cos(a), d, 20.5 * sin(a)) for a in range(0, 360, 60)] for d in (420.8, 426)], 14.65, 0), R(425.8, 428.5, 17, 14.65))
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
def ring2():
    part('gb_ring2', teeth(288.4, 291.8, 45, 41, 39.1, 37.4, 'brass', pt='f'), L([(288.4, 37.8), (292.4, 37.8), (292.4, 36.6), (288.4, 36.9)], mat='brass', seg=72, closed=True), *[Bx(37.4 * cos(t), 293.4, -37.4 * sin(t), 2, 3, 8, 'brass', .5, ry(t)) for t in A3])      # 2nd gear: outer brass ring, steel double cone, inner brass ring
    part('gb_ring2_cone', L([(287.6, 36.7), (292.3, 36.45), (292.3, 35.3), (287.6, 35.5)], mat='steel', seg=72, closed=True), *[Bx(35.8 * cos(t), 286.6, -35.8 * sin(t), 1.4, 4, 8, 'steel', .4, ry(t)) for t in (90, 210, 330)]); part('gb_ring2_inner', L([(288, 35.3), (292.4, 35.1), (292.4, 33.6), (288, 34.4)], mat='brass', seg=72, closed=True), *[Bx(34.4 * cos(t), 291.6, -34.4 * sin(t), 1.6, 1.6, 8, 'brass', .4, ry(t)) for t in (90, 210, 330)])
ring_b('gb_ring2', 288.1, -1, 45, 41) if B6 else ring2()                                  # 1990-93: one plain brass ring, as on the other gears (Mazda's parts catalogue)
part('gb_hub34_ring', snap(204.6, 1.6, 17.6, 14.2))
NS = 23; PD = TAU * 17.2 / NS; rs = lambda t: 15.4 + .95 * max(-1, min(1, 1.8 * math.cos(t) - .55))      # pitch of the driven wheel's teeth = pitch of the worm along the shaft. 23 teeth: Mazda's US parts catalogue. Six threads fit: 6 x 4.30 x about 913 turns of the tyre in a mile / 23 = 1024 turns of the cable, with 4.10 it is 976
part('gb_speedo_drive', loft([[P(r_(t) * math.cos(t), SG + e / K, r_(t) * math.sin(t)) for t in [TAU * k / 108 for k in range(108)]] for r_, e in [(lambda t: 14.6, -8.8)] + [((lambda t, e=e: rs(6 * t - TAU * e / PD + 3 * math.pi + 36 / 15.4)), e) for e in [-8.6 + 17.2 * i / 24 for i in range(25)]] + [(lambda t: 14.6, 8.8), (lambda t: 13.3, 8.8), (lambda t: 13.3, -8.8)]], 'steel', closed=True)); part('gb_speedo_rings', *[snap(SG + s * 11, 1.3, 16, 12.4) for s in (-1, 1)]); part('gb_speedo_ball', ball(P(0, SG, 13.0), 1.4))
SPH = -math.degrees(math.atan(6 * PD / (TAU * 15.4))); o = gear(P(-6, SG, DZ), (1, 0, 0), NS, .0172, .016, .003, SPH, 'gear_red', 'dg', 6); c = P(-6, SG, DZ); o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(-TAU / 4 / NS, 4, 'X') @ Matrix.Translation(-c))      # a gap looks at the worm
part('gb_speedo_driven', o, cyl(P(-13.8, SG, DZ), P(-54, SG, DZ), .005, 'gear_red', 20, bevel=.0005))
part('gb_speedo_sleeve', zl(P(-29, SG, DZ), ((0, 5.5), (0, 12.4), (12, 12.4), (12.5, 10.5), (15.5, 10.5), (16, 12.4), (25.6, 12.4), (25.6, 16.5), (31, 16.5), (31, 12.5), (47, 12.5), (47, 5.5)), 'cast_alu', 32, True, (-1, 0, 0)), ring(P(-43, SG, DZ), (1, 0, 0), .0127, .0100, .0028, 'rubber', 32), Bx(-57, SG + 18, DZ + 6, 4, 24, 12, 'cast_alu', 1.5)); part('gb_speedo_bolt', bolt(P(-59, SG + 24, DZ + 6), (-1, 0, 0), .006, .014))
# =====================================================================================================================  rails, forks, detents
def rail(tag, d0, d1): x, z = RL[tag]; return part(f'gb_rail_{tag}', C(d0, d1, 7, 'steel_polished', x, z, 24, 1), *[R(g - 2.6, g + 2.6, 7.12, 6.6, 'steel_dark', x, z, 24, .4) for g in (344.5, 354, 363.5)])
rail('12', 262, 496); rail('34', 196, 496); rail('5r', 334, 496); DF = 519.
def fork(tag, dm, rg, ro, span=92):
    x, z = RL[tag]; a = math.degrees(math.atan2(z, x)); q = rg + .4; arc = [a - span + 2 * span * k / 30 for k in range(31)]; tk = lambda t: ro + 4.8 + 2.4 * cos((t - a) * .9); nx, nz = -sin(a), cos(a); r0 = ro + 4
    body = slab([sect(tk(t), t) for t in arc] + [sect(q, t) for t in arc[::-1]], dm - 3.5, dm + 3.5, mat='cast_iron', b=1.2, rnd=0)
    web = slab([(r0 * cos(a) + s * 15 * nx, r0 * sin(a) + s * 15 * nz) for s in (1, -1)] + [(x + s * 8 * nx, z + s * 8 * nz) for s in (-1, 1)], dm - 4, dm + 4, (), 'cast_iron', 1.2, 0)          # the rail is taken out of it at the end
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
def bore(a, b, r=.0031): [cut(q, cyl(a, b, r, seg=20)) for q in PEND['gb_bearing_housing'][0] if near(bb_(q), (np.minimum(a, b), np.maximum(a, b)))]
def detent(tag, ax, plugat):
    x, z = RL[tag]; a = V(ax).normalized(); c = P(x, 354, z); at = lambda q: c + a * q * MM
    part(f'gb_detent_ball_{tag}', ball(at(8.9), 2.9, seg=16)); part(f'gb_detent_seat_{tag}', zl(at(11.8), ((0, 0), (0, 3), (1.4, 3), (1.6, 1.6), (6, 1.4), (6, 0)), 'steel', 20, ax=a)); bore(at(5.9), at(plugat - 5)); part(f'gb_detent_spring_{tag}', spring(at(13.4), at(plugat - 6), .0025, .0009, 8, 'steel', 8)); part(f'gb_detent_plug_{tag}', bolt(at(plugat), a, .0085, .0065, 'zinc', False))
detent('12', (.33, 0, .944), 33.5); detent('34', (1, 0, 0), 49.4); detent('5r', (1, 0, 0), 33.2)
o = P(RL['5r'][0], 354, RL['5r'][1]); bore(o - V((0, 0, .006)), o - V((0, 0, .0262))); part('gb_detent_lower_5r', ball(o + V((0, 0, -.0089)), 2.9, seg=16), spring(o + V((0, 0, -.0118)), o + V((0, 0, -.0258)), .0025, .0009, 7, 'steel', 8))
def ilock(a, b): p, q = P(RL[a][0], 354, RL[a][1]), P(RL[b][0], 354, RL[b][1]); u = (q - p).normalized(); return cyl(p + u * .0068, q - u * .0068, .003, 'steel_polished', 16, bevel=.0022)
part('gb_interlock_pins', ilock('12', '34'), ilock('34', '5r')); o = P(RL['34'][0], 354, RL['34'][1]); w_ = V((-.707, 0, .707)) * .0068; part('gb_interlock_rail_pin', cyl(o - w_, o + w_, .0018, 'steel', 12, bevel=.0008))
x_, z_ = RL['5r']; part('gb_rail_spring_5r', spring(P(x_, 250, z_), P(x_, 334, z_), .009, .0016, 9, 'steel', 8)); part('gb_rail_clip_5r', snap(337, 1.6, 12, 6.6, x_, z_), R(334.2, 336, 12.5, 7.1, 'steel', x_, z_))
# =====================================================================================================================  control rod, turret, lever
DV = D(SHIFT[1]); BZ = 107.                                                              # lever axis, height of its ball
part('gb_rod', C(510, DV + 14, 8.2, 'zinc_yellow', 0, RZ, 28, 1))
part('gb_rod_finger', R(512.5, 525.5, 13.5, 8.25, 'steel', 0, RZ, 32, 1), loft([[P(x, d, RZ + h) for d, h in ((DF - w, -t), (DF + w, -t), (DF + w, t), (DF - w, t))] for x, w, t in ((10, 5, 6), (20, 4.4, 4.5), (GX, 5.4, 4), (FL + 1.4, 4, 3))], 'steel'), pinr(P(0, DF, RZ), (0, 0, .0138), 3))
part('gb_rod_bushes', *[R(a, b_, 9.6, 8.3, 'brass', 0, RZ) for a, b_ in ((548, 566), (792, 808))]); part('gb_rod_seals', seal(582, 590, 13.4, 8.2, 1, 0, RZ), seal(786, 791, 13.4, 8.2, -1, 0, RZ))
TH = lambda a, z, b=0: P(a, DV, z) + V((0, b * MM, 0)); part('gb_rod_cup', cut(Bx(0, DV - 1, 67.5, 30, 32, 38, 'steel', 3), [C(DV - 30, DV + 13, 8.25, 'steel', 0, RZ, 32), cyl(TH(0, BZ - 36), TH(0, 95), .0076, 'steel', 32)]), pinr(P(0, DV - 11, RZ), (.0142, 0, 0), 3))
rr = lambda hx, f, b, r: pol(round_poly([(-hx, -f), (hx, -f), (hx, b), (-hx, b)], r, 5))      # sections across the lever: x and along the car
TU = Cast([(43, rr(34, 41, 40, 9)), (56, rr(34, 41, 40, 9)), (84, rr(31, 38, 36, 12)), (96, rr(27, 31, 31, 16)), (118, rr(25, 27, 27, 18))], TH); tu = TU.shell(43, 118, 5, 6); cut(tu, cyl(TH(0, RZ, -60), TH(0, RZ, -20), .0175, 'cast_alu', 32))
def tlug(x, b, z0, z1, r=6.5): return cyl(TH(x, z0, b), TH(x, z1, b), r * MM, 'cast_alu', 20, bevel=.0008)
TL = dots(27.5, 3, 90); SB = [(-31, -46.5), (35, -32), (-31, 46.5), (35, 32)]          # the side cover needs the room on the right
WC = (72, 0)                                                                            # window in the turret's right side: height of its middle, place along the car
win_ = lambda h, w, x0, x1, r, m='cast_alu': loft([[V((x * MM, DVY + b * MM, MAIN_Z + (WC[0] + z) * MM)) for b, z in round_poly([(-w, -h), (w, -h), (w, h), (-w, h)], r, 4)] for x in (x0, x1)], m); DVY = SHIFT[1]
cut(tu, win_(19, 24, -60, -20, 5)); frame = win_(26, 31, -35, -26, 7); cut(frame, win_(19, 24, -60, -20, 5)); tu = fuse([tu, frame])[0]; CB4 = [(sb_ * 27.5, sz_ * 22.5) for sb_ in (-1, 1) for sz_ in (-1, 1)]
side = lambda b, z, x: V((x * MM, DVY + b * MM, MAIN_Z + (WC[0] + z) * MM)); bosses = [cyl(side(b, z, -20), side(b, z, -35), .0055, 'cast_alu', 20, bevel=.0005) for b, z in CB4]
cv = win_(26, 31, -35.8, -40, 7); LK = V((-.740, 0, -.673)).normalized(); LT = V((-.0166, DVY, MAIN_Z + .0708)); lk = lambda q: LT + LK * q * MM          # the select lock lies aslant: from the rod's end down and out to the plug (photo of 1995)
barrel = cyl(lk(20), lk(47), .0098, 'cast_alu', 32, bevel=.001); cut(barrel, box((-.0108, DVY, LT.z), (.0500, .1, .1), 'cast_alu', 0))
cvb = [barrel, win_(8, 21, -39, -45, 6)] + [cyl(side(b, z, -35.8), side(b, z, -42), .0060, 'cast_alu', 20, bevel=.0005) for b, z in CB4]
part('gb_turret_cover', cut(fuse([cv] + cvb)[0], [cyl(lk(-2), lk(60), .0054, seg=28)])); part('gb_turret_cover_gasket', cut(win_(26, 31, -35, -35.8, 7, 'gasket'), [win_(19, 24, -60, -20, 5)] + [cyl(side(b, z, -45), side(b, z, -20), .0032) for b, z in CB4])); part('gb_turret_cover_bolts', *[bolt(side(b, z, -42), (-1, 0, 0), .006, .016) for b, z in CB4])
part('gb_turret', tu, *bosses, *[tlug(x, b, 43, 57) for x, b in SB], *[tlug(x, b, 100, 118) for x, b in TL], TU.rib(0, 46, 96, 3, 4), lathe([(-.010, .0195), (-.010, .0245), (.0100, .0245), (.0100, .0195)], TH(0, 108), (0, 0, 1), 48, 'cast_alu', 'st', True))
part('gb_turret_bridge', plate([(x * MM, b * MM) for x, b in round_poly([(-40, -54), (-22, -54), (-21, -39), (40, -39), (40, 38), (-21, 38), (-22, 54), (-40, 54)], [6, 6, 4, 7, 7, 4, 6, 6], 4)], .005, TH(0, 40.4), (1, 0, 0), (0, 1, 0), (), 'cast_alu', .001), loft([[P(-20, d, z), P(20, d, z), P(20, d, z + 5), P(-20, d, z + 5)] for d, z in ((770, 38.4), (790, 38), (DV - 20, 37.9))], 'cast_alu')); part('gb_turret_bolts', *[bolt(TH(x, 57, b), (0, 0, 1), .008, .018) for x, b in SB])
part('gb_seat', zl(TH(0, BZ), ((-14.5, 13.5), (-14.5, 19.4), (6.5, 19.4), (6.5, 15.5), (4.5, 15.6), (0, 16.3), (-5, 15.6), (-9, 13.6)), 'natural_plastic', 48, True)); part('gb_wave_washer', tube([TH(17.5 * cos(a), BZ + 8.6 + .9 * sin(3 * a), 17.5 * sin(a)) for a in range(0, 360, 10)], .0011, 'steel', 8, closed=True))
part('gb_lever_pins', cyl(TH(0, BZ, -13.6), TH(0, BZ, -32), .0028, 'steel', 20, bevel=.0005), cyl(TH(0, BZ, -30), TH(0, BZ, -33.5), .0048, 'steel', 20, bevel=.0006))          # one screw from the front only, as in Mazda's section drawing and side photo
KT = (SHIFT[2] - MAIN_Z) / MM - 14                                                       # end of the thread, inside the knob
low = zl(TH(0, 0), [(BZ - 35.6, 0), (BZ - 35.2, 4), (BZ - 33.5, 6.4), (BZ - 30, 7), (BZ - 26.5, 6.2), (BZ - 22, 5.2), (BZ - 17, 6.4)] + [(BZ + 16 * sin(t), 16 * cos(t)) for t in range(-66, 61, 6)] + [(BZ + 15.5, 8), (BZ + 35, 8), (BZ + 36, 12), (BZ + 38.6, 12), (BZ + 39.6, 6.5), (BZ + 77, 6.5), (BZ + 77.6, 4.9), (BZ + 88, 4.9), (BZ + 89, 3.9), (BZ + 89, 0)], 'steel_polished')
cut(low, [box(TH(0, BZ, sd * 14.5), (.0062, .006, .024), bevel=.001) for sd in (-1, 1)])      # two upright slots for the guide pins
part('gb_lever', low, zl(TH(0, 0), [(BZ + 39, 12.4), (BZ + 38, 14.6), (BZ + 40, 14.6), (BZ + 42, 13.6), (BZ + 84, 13.4), (BZ + 104, 9.4), (KT - 24, 6.4), (KT - 24, 0), (BZ + 100, 0), (BZ + 99, 6), (BZ + 84, 11.4), (BZ + 40, 11.6)], 'black_paint', 48, True), zl(TH(0, 0), [(KT - 25, 0), (KT - 25, 4.4)] + [q for k in range(18) for q in ((KT - 24 + 1.2 * k + .1, 4.3), (KT - 24 + 1.2 * k + .7, 5))] + [(KT - 2, 4.3), (KT, 3.4), (KT, 0)], 'steel', 24))
part('gb_lever_damper', zl(TH(0, 0), [(BZ + 40.4, 6.6), (BZ + 40.4, 11.5), (BZ + 73.5, 11.4), (BZ + 73.5, 6.6)], 'rubber', 48, True), zl(TH(0, 0), [(BZ + 73.6, 6.6), (BZ + 73.6, 11.2), (BZ + 75.6, 11.2), (BZ + 75.6, 6.6)], 'steel', 48, True), hexz([[TH(8.6 * cos(a), z, 8.6 * sin(a)) for a in range(0, 360, 60)] for z in (BZ + 77.7, BZ + 85.5)], TH(0, 0), 5))
# the big rubber boot on the tunnel's roof; its four bolts were measured on photos of a stripped 1996 car
TBB = [(.0635, 1.021), (-.0635, 1.021), (-.0415, 1.178), (.0415, 1.178)]; TBR = lambda y: .4462 + .0270 * (y - 1.0); tby = 1.095; tbv = V((0, 1, .0270)).normalized(); tba = V((0, tby, TBR(tby) + .0019))
tbo = round_poly([(-.079, 1.006 - tby), (.079, 1.006 - tby), (.079, 1.040 - tby), (.066, 1.070 - tby), (.061, 1.120 - tby), (.058, 1.150 - tby), (.058, 1.194 - tby), (-.058, 1.194 - tby), (-.058, 1.150 - tby), (-.061, 1.120 - tby), (-.066, 1.070 - tby), (-.079, 1.040 - tby)], [.014, .014, .012, .02, .03, .02, .015, .015, .02, .03, .02, .012], 4)
part('gb_tunnel_boot', plate(tbo, .0030, tba, (1, 0, 0), tbv, [(0, DVY - tby, .0510)] + [(x, y - tby, .0034) for x, y in TBB], 'rubber', .0008),
     lathe([(-.0015, .0500), (-.0015, .0540), (.0035, .0538), (.0215, .0524), (.0262, .0500), (.0272, .0465), (.0262, .0440), (.0235, .0424), (.0235, .0404), (.0325, .0385), (.0342, .0365), (.0338, .0345), (.0312, .0326), (.0315, .0308), (.0457, .0290), (.0476, .0272), (.0476, .0245), (.0464, .0190), (.0493, .0172), (.0590, .0168), (.0590, .0147), (.0480, .0147), (.0450, .0170), (.0448, .0245), (.0453, .0262), (.0438, .0270), (.0295, .0288), (.0286, .0330), (.0315, .0350), (.0310, .0366), (.0215, .0385), (.0212, .0428), (.0240, .0460), (.0238, .0480), (.0205, .0502), (.0040, .0514)], (0, DVY, .4497), (0, 0, 1), 64, 'rubber', closed=True), smooth=40)
part('gb_tunnel_boot_bolts', *[bolt((x, y, TBR(y) + .0036), (0, 0, 1), .006, .014, 'zinc') for x, y in TBB])
part('gb_lever_ring', zl(TH(0, 0), ((140, 15), (140, 19), (142, 20.5), (147, 20.5), (149, 19), (149, 15)), 'natural_plastic', 48, True))
part('gb_lever_retainer', plate([sect(.031 + .0055 * cos(3 * (a - 90)), a) for a in range(0, 360, 6)], .0028, TH(0, 119.5), (1, 0, 0), (0, 1, 0), [(0, 0, .0185)] + [(x * MM, y * MM, .0033) for x, y in TL], 'black_paint', .0006), zl(TH(0, 0), ((119, 19), (123, 19), (126, 17.5), (127, 17.5), (124.2, 21), (119, 21)), 'black_paint', 48, True))
part('gb_lever_boot', zl(TH(0, 0), ((121, 20.6), (126, 21.5), (127.5, 16), (130, 15.5), (131.5, 19.5), (133.5, 19.5), (135, 14), (137, 13.5), (138, 16), (139.8, 16), (139.8, 8.1), (136, 8.1), (135.5, 11.6), (131.5, 13), (127.5, 13.5), (125, 18), (121, 18.4)), 'rubber', 48, True)); part('gb_lever_bolts', *[bolt(TH(x, 121, y), (0, 0, 1), .006, .016) for x, y in TL])
part('gb_select_lock', lathe([(0, 0), (0, .0022), (.0018, .0044), (.0030, .0050), (.0240, .0050), (.0240, .0032), (.0160, .0032), (.0160, 0)], LT, LK, 24, 'steel'), spring(lk(16.3), lk(40.7), .0024, .0009, 8, seg=8), cyl(lk(41), lk(47.2), .0051, 'zinc', 20), bolt(lk(47.2), LK, .017, 0, 'zinc', False))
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
cs += [loft([[P(xx, d, q[1] + s * 29 + h) for d, h in ((sb + 36, -9), (sb + 56, -9), (sb + 56, 9), (sb + 36, 9))] for xx in (q[0] + 16.2, q[0] + 33)], 'cast_alu') for s in (-1, 1)]; BELL6 = [copy(o) for o in cs] if YEAR >= 1999 else []; part('gb_case', *cs, smooth=40)
# master cylinder: outboard of the brake booster, bore along the car; push rod to the pedal's pin at y .470
CX, CMZ = .545, .640; F = FIREWALL_Y; M = lambda y, x=0, z=0: V((CX + x, F + y, CMZ + z)); ml = lambda pr, mat='steel', seg=36, closed=False: lathe(pr, M(0), AX, seg, mat, 'm', closed); BO = .00794
part('gb_cm_body', ml([(-.095, 0), (-.095, .0105), (-.092, .013), (-.012, .013), (-.010, .0175), (.012, .0175), (.012, BO), (-.086, BO), (-.087, 0)], 'cast_iron', 40, True), plate([(a * .001, b * .001) for a, b in round_poly([(-13, -33), (13, -33), (20, -12), (20, 12), (13, 33), (-13, 33), (-20, 12), (-20, -12)], 7, 4)], .007, M(-.0035), holes=[(0, 0, .0125)], material='cast_iron', bevel=.001), cyl(M(-.060, 0, .008), M(-.060, 0, .026), .011, 'cast_iron', 28, bevel=.001), cyl(M(-.090, 0, 0), M(-.106, 0, 0), .008, 'cast_iron', 24, bevel=.001), *[cyl(M(.0, 0, s * .024), M(.017, 0, s * .024), .004, 'steel', 16, bevel=.0006) for s in (-1, 1)])
part('gb_cm_nuts', *[nut(M(.005, 0, s * .024), AX, .008) for s in (-1, 1)]); part('gb_cm_gasket', plate([(a * .001, b * .001) for a, b in round_poly([(-13, -33), (13, -33), (20, -12), (20, 12), (13, 33), (-13, 33), (-20, 12), (-20, -12)], 7, 4)], .0009, M(-.0004), holes=[(0, 0, .018)], material='gasket', bevel=.0001))
part('gb_cm_piston', ml([(-.046, 0), (-.046, .005), (-.044, .0052), (-.044, .0077), (-.041, .0077), (-.041, .0050), (-.012, .0050), (-.012, .0077), (-.004, .0077), (-.004, .0055), (.004, .0055), (.004, .0036), (-.002, .003), (-.003, 0)], 'mach_alu')); part('gb_cm_cups', ml([(-.0515, .0079), (-.046, .0076), (-.0442, .0072), (-.0442, .0050), (-.048, .0050), (-.0485, .0062), (-.0515, .0068)], 'rubber', 36, True), ml([(-.0185, .0079), (-.0125, .0076), (-.0125, .0051), (-.0155, .0051), (-.016, .0062), (-.0185, .0068)], 'rubber', 36, True))
part('gb_cm_spring', spring(M(-.086), M(-.046), .0052, .0011, 9, 'steel', 8)); part('gb_cm_ring', plate([(r * cos(a) * MM, r * sin(a) * MM) for r, A in ((8.8, range(12, 349, 12)), (6, range(348, 11, -12))) for a in A], .0012, M(.0055), material='steel_dark', bevel=.0002, seg=1), ml([(.0035, .0040), (.0035, .0077), (.0048, .0077), (.0048, .0040)], 'steel', 32, True))
PINY = .470 - F; part('gb_cm_rod', ml([(-.0025, 0), (-.002, .002), (0, .0034), (.003, .0034), (.0032, .0052), (.0036, .0052), (.004, .0034), (PINY - .013, .0034), (PINY - .013, 0)], 'zinc', 20), nut(M(PINY - .022), AX, .007), *[box(M(PINY - .001, s * .0065, 0), (.0025, .026, .014), 'zinc', .0008) for s in (-1, 1)], box(M(PINY - .0135), (.0155, .003, .014), 'zinc', .0008))
part('gb_cm_pin', cyl(M(PINY, -.0105), M(PINY, .0105), .004, 'steel', 20, bevel=.0005), tube(smooth_path([M(PINY, .0095, .006), M(PINY, .0095, -.004), M(PINY + .003, .0095, -.010), M(PINY + .006, .0095, -.004)], 6), .0008, 'steel', 8)); part('gb_cm_boot', ml([(.009, .0176), (.010, .0195), (.016, .0195), (.018, .013), (.021, .0145), (.024, .011), (.027, .012), (.030, .0055), (.033, .0055), (.033, .0036), (.029, .0040), (.018, .0108), (.012, .0176)], 'rubber', 36, True))
RS = M(-.060, 0, .026); part('gb_cm_reservoir', zl(RS, ((-3, 8), (-3, 13.5), (2, 14), (6, 15), (14, 20), (17, 21.5), (54, 21.5), (54, 23), (56, 23), (56, 20.5), (64, 20.5), (64, 18.5), (20, 19.7), (15, 18), (8, 13), (4, 8)), 'natural_plastic', 48, True), *[box(RS + V((0, -.0217, h)), (.016, .0008, .0012), 'black_plastic', 0) for h in (.028, .048)], *[text(t, RS + V((0, -.0218, h)), .0045, (1, 0, 0), (0, 0, 1), .0002, 'black_plastic') for t, h in (('MAX', .0515), ('MIN', .0245))])
part('gb_cm_fluid', zl(RS, ((-2, 0), (-2, 7.8), (4, 7.8), (8, 12.8), (15, 17.8), (20, 19.4), (45, 19.2), (45, 0)), 'fluid_brake', 40)); part('gb_cm_cap', zl(RS, [(57, 20.7), (57, 23.4), (69, 23.4), (71, 21.5), (71, 0), (69, 0), (69, 20.7)], 'black_plastic', 48, True), *[cyl(RS + V((.0236 * cos(a), .0236 * sin(a), .058)), RS + V((.0236 * cos(a), .0236 * sin(a), .068)), .0011, 'black_plastic', 8) for a in range(0, 360, 15)]); part('gb_cm_clamp', zl(RS, ((-2.5, 13.6), (-2.5, 14.8), (1.5, 14.8), (1.5, 13.6)), 'zinc', 40, True), box(RS + V((.0165, 0, -.0005)), (.006, .008, .004), 'zinc', .0008))
def flare(at, d, dia=.010): d = V(d).normalized(); return join([loft([[at + (_frame(d)[1] * cos(a) + _frame(d)[2] * sin(a)) * dia * .58 + d * s for a in range(0, 360, 60)] for s in (0, .013)], 'zinc_yellow'), cyl(at - d * .004, at + d * .015, dia * .38, 'zinc_yellow', 16, bevel=.0004)])
from lib import _frame
LZ = .574; LY = F - .010; m0 = M(-.106); BRK = P(-118, 34, 168); LE = V((.040, LY, LZ))
part('gb_line_body', tube(fillet_path([m0, m0 + V((0, -.022, 0)), V((CX, F - .128, LZ - .016)), V((CX - .030, LY, LZ - .016)), V((.30, LY, LZ - .016)), V((.15, LY, LZ - .006)), LE], .014, 8), .0024, 'steel_dark', 12), flare(m0 + V((0, .001, 0)), (0, -1, 0)), flare(LE, (1, 0, 0)), *[join([box((x, F - .0045, LZ + dz), (.016, .009, .012), 'zinc', .001), ring((x, LY, LZ + dz), (1, 0, 0), .0045, .0023, .014, 'rubber', 20)]) for x, dz in ((.42, -.016), (.24, -.012), (.10, -.006))])
hp = smooth_path([LE - V((.004, 0, 0)), LE - V((.035, 0, 0)), LE + V((-.085, -.012, -.010)), BRK + V((.024, .004, .052)), BRK + V((.004, .001, .032)), BRK + V((0, 0, .008))], 10); part('gb_line_hose', tube(hp, .0052, 'rubber', 16), *[cyl(a, a + (b - a).normalized() * .020, .0068, 'zinc', 20, bevel=.0008) for a, b in ((hp[0], hp[1]), (hp[-1], hp[-2]))])
part('gb_line_bracket', box(BRK + V((-.002, 0, -.004)), (.003, .026, .034), 'zinc_yellow', .0008), loft([[P(x, d, z) for x, z in ((-119, 149), (-119, 154), (-92, 176), (-87, 176), (-90, 152))] for d in (13.2, 16.2)], 'zinc_yellow'), box((P(-118, 21, 151) + P(-118, 34, 158)) / 2, (.004, .028, .014), 'zinc_yellow', .0008))
cl = P(q[0] - 14, sb + 34, q[1] + 58); lp = [cl + V((-.004 * k / 24, .024 * math.cos(TAU * k / 24 + .9), .024 * math.sin(TAU * k / 24 + .9))) for k in range(0, 34)]; inl = P(q[0], sb + 5, q[1] + 22)
lp2 = smooth_path([BRK + V((-.004, 0, 0)), BRK + V((-.022, .002, -.004)), P(-168, 44, 135), P(-196, 46, 100), P(-204, 48, 62)] + lp[::4] + [inl + V((-.004, .010, .022)), inl + V((0, 0, .012)), inl], 8); part('gb_line_gearbox', tube(lp2, .0024, 'steel_dark', 12), flare(BRK + V((-.003, 0, 0)), (-1, 0, 0)), flare(inl, (0, 0, 1)))
if YEAR >= 1999: f99 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gearbox_1999.py'); exec(compile(open(f99).read(), f99, 'exec'))      # speed sensor, six-speed as an option
for o in PEND['gb_case'][0] + (PEND['op_six_bell'][0] if YEAR >= 1999 else []):                                                               # window for the fork's boot; room for the clutch in the starter's pocket
    if near(bb_(o), bb_(win_boot)): cut(o, [copy(win_boot), copy(pocket), C(2, 62, (122.474447 if B6 else 1000 * max(max(bb_(q)[1][0], -bb_(q)[0][0]) for q in PEND['gb_clutch_cover'][0])) + 3, 'cast_alu', seg=96)]) if len(o.data.polygons) > 3000 else None
bpy.data.objects.remove(win_boot); bpy.data.objects.remove(pocket)
for h, *g in (('gb_turret', 'gb_select_lock', 'gb_lever_bolts', 'gb_turret_bolts', 'gb_turret_cover_bolts', 'gb_lever_pins'), ('gb_turret_cover', 'gb_turret_cover_bolts', 'gb_select_lock', 'gb_turret_bolts'), ('gb_turret_bridge', 'gb_turret_bolts', 'gb_turret_cover'), ('gb_extension', 'gb_turret', 'gb_turret_bridge', 'gb_turret_bolts', 'gb_rod_seals', 'gb_rod_bushes', 'gb_output_seal', 'gb_tail_bush', 'gb_speedo_sleeve', 'gb_speedo_bolt', 'gb_switch_neutral', 'gb_switch_reverse', 'gb_tail_bracket_bolts', 'gb_case_bolts', 'gb_case_dowels', 'gb_rear_bearing', 'gb_c_retainer_r'),
              ('gb_tail_bracket', 'gb_tail_bracket_bolts'), ('gb_case', 'gb_bell_bolts', 'gb_bell_dowels', 'gb_front_cover', 'gb_front_cover_bolts', 'gb_front_gasket', 'gb_filler_plug', 'gb_vent', 'gb_case_bolts', 'gb_case_dowels', 'gb_slave_bolts', 'gb_input_bearing', 'gb_input_bearing_ring', 'gb_counter_brg_front', 'gb_counter_brg_ring'),
              ('gb_front_cover', 'gb_front_cover_bolts', 'gb_fork_stud', 'gb_input_seal', 'gb_input_bearing_ring'), ('gb_mid_housing', 'gb_drain_plug', 'gb_case_bolts', 'gb_case_dowels', 'gb_rear_bearing', 'gb_counter_brg_rear', 'gb_rail_12', 'gb_rail_34', 'gb_rail_5r'),
              ('gb_bearing_housing', 'gb_bearing_cover', 'gb_rail_12', 'gb_rail_34', 'gb_rail_5r', 'gb_bearing_cover_bolts', 'gb_idler_bolt', 'gb_idler_shaft', 'gb_centre_bearing', 'gb_counter_brg_centre', 'gb_case_bolts', 'gb_case_dowels', 'gb_interlock_pins', *[f'gb_detent_{a}_{b}' for a in ('plug', 'seat') for b in ('12', '34', '5r')]), ('gb_idler_shaft', 'gb_idler_bolt'),
              ('gb_clutch_cover', 'gb_clutch_bolts', 'gb_clutch_straps', 'gb_fulcrum_rings'), ('gb_diaphragm', 'gb_fulcrum_rings'), ('gb_pressure_plate', 'gb_clutch_straps', 'gb_diaphragm'), ('gb_input_bearing_ring', 'gb_front_cover_bolts'), ('gb_hub_34', 'gb_mainshaft'), ('gb_hub_12', 'gb_mainshaft'), ('gb_disc_plate', 'gb_disc_lining_f', 'gb_disc_lining_r'), ('gb_slave_body', 'gb_slave_bolts', 'gb_slave_bleeder', 'gb_slave_ball'),
              ('gb_mainshaft', 'gb_rear_ring', 'gb_hub34_ring', 'gb_speedo_rings', 'gb_speedo_ball', 'gb_thrust_ball', 'gb_c_washers_f', 'gb_c_washers_r', 'gb_main_nut'), ('gb_input_shaft', 'gb_input_ring'), ('gb_countershaft', 'gb_counter_front_ring', 'gb_counter_nut'), ('gb_input_bearing', 'gb_input_bearing_ring'), ('gb_counter_brg_front', 'gb_counter_brg_ring'), ('gb_speedo_drive', 'gb_speedo_ball'), ('gb_thrust_washer', 'gb_thrust_ball'),
              *[(f'gb_hub_{t}', f'gb_key_springs_{t}', f'gb_keys_{t}') for t in ('12', '34', '5r')], *[(f'gb_sleeve_{t}', f'gb_keys_{t}') for t in ('12', '34', '5r')], *[(f'gb_rail_{t}', f'gb_pins_{t}', f'gb_detent_ball_{t}', 'gb_interlock_pins', 'gb_interlock_rail_pin') for t in ('12', '34', '5r')], *[(f'gb_{q}_{t}', f'gb_pins_{t}') for q in ('fork', 'gate') for t in ('12', '34', '5r')],
              ('gb_rod', 'gb_rod_finger', 'gb_rod_cup'), ('gb_lever_boot', 'gb_lever_retainer', 'gb_lever_ring'), *([] if B6 else [('gb_gear2', 'gb_ring2_cone')]), ('gb_seat', 'gb_lever_pins'), *[(f'gb_{q}_{t}', f'gb_rail_{t}') for q in ('fork', 'gate') for t in ('12', '34', '5r')], ('gb_fork_boot', 'gb_fork'), ('gb_slave_boot', 'gb_slave_body', 'gb_slave_rod'), ('gb_release_collar', 'gb_fork_spring'), ('gb_line_bracket', 'gb_line_gearbox', 'gb_line_hose'),
              ('gb_turret_cover_gasket', 'gb_turret_bolts', 'gb_select_lock'), ('gb_tunnel_boot', 'gb_tunnel_boot_bolts', 'gb_lever')): carve(h, *g)
clean('gb_gate_5r', 'gb_mainshaft', 'gb_input_shaft', 'gb_countershaft', 'gb_rod_finger', 'gb_lever', 'gb_disc_plate')
SLIM.update({k: .6 for k in 'gb_case gb_extension gb_mid_housing gb_bearing_housing op_six_bell op_six_middle_case op_six_extension'.split()}); flush()
if YEAR >= 1999: bpy.data.objects.remove(PARTS.pop('gb_speedo_sleeve'))      # the sensor stands in its hole
export('gearbox')
