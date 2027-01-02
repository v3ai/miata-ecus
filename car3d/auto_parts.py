"""Builders shared by the automatic gearboxes: planetary sets, plate clutches, bands, thrust bearings, converter blades, switches. Used by systems/auto_box*.py.
P(x, d, z): millimetres, x to the car's left, d behind the bell housing face, z above the shaft."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'systems'))
from lib import *
from lib import _frame
import numpy as np
from fusion import *
from engine_if import BELL_BOLTS_BLOCK, BELL_BOLTS_PAN, BELL_DOWELS, STARTER
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'systems', 'gearbox.py')).read(); exec(compile(_s[_s.index('MM = .001'):_s.index("MATS['gear_red']")], 'gearbox.py', 'exec'))          # the small builders of the manual box
K = 1.; ST_ON = False; HX = 20; SETS = {}          # SETS: key -> teeth of ring, sun, pinion; front and rear end of the pinions; hand; number of pinions; module
def F(d0, d1, ro, ri, mat='steel', seg=60): return L([(d0, ri), (d0, ro), (d1, ro), (d1, ri)], 0, 0, mat, seg, True)          # plain flat ring
def spr(p0, p1, r, wire, turns, mat='steel', n=10, seg=3):
    """coil spring with few faces, for springs deep inside"""
    p0, p1 = V(p0), V(p1); a, u, w = _frame(p1 - p0); N = int(turns * n); g = (p1 - p0).length - wire
    return tube([p0 + a * (wire / 2 + g * i / N) + (u * math.cos(TAU * i / n) + w * math.sin(TAU * i / n)) * r for i in range(N + 1)], wire / 2, mat, seg)
def tb(d0, d1, ro, ri, n=28): return [F(d0, d0 + .8, ro, ri, 'steel_polished', 56), F(d1 - .8, d1, ro, ri, 'steel_polished', 56)] + [C(d0 + .85, d1 - .85, 1, 'steel', (ro + ri) / 2 * cos(360 * k / n), (ro + ri) / 2 * sin(360 * k / n), 6, 0) for k in range(0, n, 2)]      # thrust bearing between its races
def rot_(a, t): return a * cos(t), -a * sin(t)
# ===================================================================================================================== planetary sets
def ringteeth(d0, d1, n, rp, ro, hand, at):
    """ring gear: teeth inside, slanted like those of its pinions; a gap stands at angle `at`"""
    mo = 2 * rp / n; prof = [(-.30, 1.15), (-.11, -.9), (.11, -.9), (.30, 1.15)]; sg = 2; A = []; B = []; tw = (d1 - d0) * math.tan(math.radians(HX)) / rp * hand
    for s in range(sg + 1):
        d = d0 + (d1 - d0) * s / sg
        for k in range(n):
            for f, h in prof: t = math.radians(at) + TAU * (k + .5 + f) / n + tw * (s / sg - .5); r = rp + h * mo; A.append(P(r * math.cos(t), d, -r * math.sin(t))); B.append(P(ro * math.cos(t), d, -ro * math.sin(t)))
    N = n * len(prof); q = (sg + 1) * N; fs = []
    for i in range(sg):
        for k in range(N): j = (k + 1) % N; fs += [(i * N + k, i * N + j, (i + 1) * N + j, (i + 1) * N + k), (q + i * N + k, q + (i + 1) * N + k, q + (i + 1) * N + j, q + i * N + j)]
    for i in (0, sg):
        for k in range(N): j = (k + 1) % N; fs.append((i * N + k, i * N + j, q + i * N + j, q + i * N + k))
    return fix_normals(new('rt', A + B, fs, 'steel'))
def geo(key): zr, zs, zp, *_, mo = SETS[key]; return zr * mo / 2, zs * mo / 2, (zr + zs) * mo / 4, (zr - zs) * mo / 4          # pitch radii of ring and sun, circle of the pinions, pinion
def planet(key, sunbore):
    """sun, pinions and the angle of a gap of the ring, all in mesh"""
    zr, zs, zp, d0, d1, hand, np_, mo = SETS[key]; RG, rs, a, rp = geo(key); ps, pp, pr = 360 / zs, 360 / zp, 360 / zr; out = []; at = None
    for k in range(np_):
        f = 90 + 360 / np_ * k; u = ((-f / ps + .5) % 1) - .5          # the sun's nearest tooth stands u teeth on from the line of centres
        g = f + 180 - u * pp; x, z = rot_(a, f); out.append(G(d0, d1, zp, rp, 5, -hand, g, x, z, gap=True, helix=HX, seg=2))
        e = (((g + pp / 2 - f) / pp + .5) % 1) - .5; t = (f + e * pr) % pr; at = t if at is None else at; assert min(abs(t - at), pr - abs(t - at)) < .02 * pr, (key, t, at)
    return G(d0, d1, zs, rs, sunbore, hand, 0, helix=HX, seg=2), out, at
def carrier(key, f, r, outer, inner, extra=()):
    """two plates, bridges between the pinions, pins; outer = radii of the plates, inner = their bores"""
    np_ = SETS[key][6]; a = geo(key)[2]; o = [R(*f, outer[0], inner[0], seg=60), R(*r, outer[1], inner[1], seg=60)]
    for k in range(np_):
        t = 90 + 360 / np_ * (k + .5); o.append(loft([[P(q * cos(t + w), d, -q * sin(t + w)) for q, w in ((a - 4, -13), (min(outer) - 1, -11), (min(outer) - 1, 11), (a - 4, 13))] for d in (f[0] + 1, r[1] - 1)], 'steel'))
    return o + list(extra), [C(f[0] - .6, r[1] + .6, 4.6, 'steel_polished', *rot_(a, 90 + 360 / np_ * k), 20) for k in range(np_)]
def rings(key, d0, d1, ro, at):
    s = SETS[key]; RG = geo(key)[0]; m = (s[3] + s[4]) / 2; h = min(m - d0, d1 - m)
    return [ringteeth(m - h, m + h, s[0], RG, ro, -s[5], at)] + ([F(d0, m - h + .2, ro, RG + 2, seg=72)] if m - h - d0 > .5 else []) + ([F(m + h - .2, d1, ro, RG + 2, seg=72)] if d1 - m - h > .5 else [])
# ===================================================================================================================== plates, drums, bands
def plates(e, n, st, fr, lin=.35, core=.8, back=()):
    """n friction plates, each with a steel one in front; st, fr: outer and inner radius; fr also the inner edge of the lining. Returns steels, frictions and the end."""
    a, b = [], []; ro, ri, li = fr
    for k in range(n): a.append(F(e, e + 1.6, *st)); e += 1.65; b += [F(e, e + lin, ro, li, 'friction'), F(e + lin, e + lin + core, ro, ri, 'steel_dark'), F(e + lin + core, e + 2 * lin + core, ro, li, 'friction')]; e += 2 * lin + core + .05
    return a, b, e
def clutch(pid, dw, s, nf, drum, bore, tube_=44, springs=10, off=0):
    """a plate clutch in its drum. dw: outer face of the drum's closed end, s: +1 opens rearwards; nf friction plates, held by the drum's splines outside and the hub's inside."""
    E = lambda e: dw + s * e; rg = lambda e0, e1, ro, ri, mat='steel', seg=60, b=0: (R if b else F)(min(E(e0), E(e1)), max(E(e0), E(e1)), ro, ri, mat, seg=seg, **({'b': b} if b else {})); ro, el = drum; rin = ro - 3.4 if ro > 60 else ro - 2.6; fo = 54 if ro > 60 else 52.6
    dr = [L([(E(a), b) for a, b in ((0, bore), (0, ro - 6), (3, ro), (el, ro), (el, rin), (4.5, rin), (4.2, rin - 2), (4, 26.2), (tube_, 26.2), (tube_, bore))], 0, 0, 'steel', 72, True)]; hs = rin - .6
    e = 16.5 + off; part(f'at_{pid}_piston', L([(E(a), b) for a, b in ((5.2, 26.6), (5.2, rin - .6), (11, rin - .6), (11, rin - 3), (e - 1.9, rin - 3), (e - 1.9, rin - 8), (11.5, rin - 9), (8.5, 42), (8.5, 26.6))], 0, 0, 'mach_alu', 60, True), rg(6.8, 9, rin - .1, rin - 1.4, 'rubber'))
    part(f'at_{pid}_springs', *[spr(P(*q[:1], E(8.6), q[1]), P(*q[:1], E(24), q[1]), .0036, .0011, 6) for q in dots(31.6, springs)], rg(24, 25.4, 36.2, 26.6, 'steel_dark'), rg(25.6, 27, 28.6, 25.9, 'steel_dark'))
    st = [L([(E(a), b) for a, b in ((e - 1.8, hs), (e - .4, hs - 15), (e + .9, hs - 15), (e - .5, hs))], 0, 0, 'steel_dark', 60, True)]; fr = []; e += 1
    for k in range(nf): st.append(rg(e, e + 1.6, hs, 41.2)); e += 1.65; fr += [rg(e, e + .35, fo, 41.4, 'friction'), rg(e + .35, e + 1.15, fo, 40.1, 'steel_dark'), rg(e + 1.15, e + 1.5, fo, 41.4, 'friction')]; e += 1.55
    part(f'at_{pid}_steels', *st); part(f'at_{pid}_frictions', *fr); part(f'at_{pid}_retainer', rg(e, e + 5, hs, 41.2, b=.5), rg(e + 5.1, e + 6.7, rin + 1.2, rin - 3, 'steel_dark'))
    print(pid, 'plates end at d', round(E(e + 6.7), 1)); return dr, E
def hubc(d0, d1): return teeth(d0, d1, 36, 39.8, 38.6, 36.3)          # toothed sleeve that carries the friction plates
def band(pid, d0, d1, ri, a0):
    """brake band, open at angle a0, with its two lugs"""
    gap = 7; A = [a0 + gap + (360 - 2 * gap) * k / 84 for k in range(85)]; arc = lambda r0, r1, m, w=0: loft([[P(r * cos(a), d, -r * sin(a)) for r, d in ((r0, d0 + w), (r1, d0 + w), (r1, d1 - w), (r0, d1 - w))] for a in A], m)
    ear = [Bx((ri + 7) * cos(a0 + q * (gap + 3)), (d0 + d1) / 2, -(ri + 7) * sin(a0 + q * (gap + 3)), 11, (d1 - d0) * .5, 7, 'steel', 1.2, ry(-a0 - q * (gap + 3))) for q in (-1, 1)]; part(pid, arc(ri + .25, ri + 1.2, 'friction', 1), arc(ri + 1.2, ri + 3, 'steel'), *ear)
def owc(d0, d1, ro, ri, n, hw=4.6, rr=3.6): m = (ro + ri) / 2; return [R(d0, d1, ro, ro - hw, seg=60, b=.3), R(d0, d1, ri + hw, ri, seg=60, b=.3)] + [C(d0 + .6, d1 - .6, rr, 'steel_polished', *q, 10, .2) for q in dots(m, n)]          # one-way clutch: two races with rollers
def scallop(d0, d1, n, r, am, ri, x, z, inner=True, ph=0):
    """gear wheel of the oil pump with rounded teeth; ri: its smooth side; ph: turned by, degrees"""
    N = n * 8; q = [(r + am * math.cos(TAU * k * n / N), 360 * k / N + ph) for k in range(N)]; A = [[P(x + w * cos(a), d, z + w * sin(a)) for w, a in q] for d in (d0, d1)]; B = [[P((x if inner else 0) + ri * cos(a), d, (z if inner else 0) + ri * sin(a)) for w, a in q] for d in (d0, d1)]; v = A[0] + A[1] + B[0] + B[1]; f = []
    for k in range(N): j = (k + 1) % N; f += [(k, j, N + j, N + k), (2 * N + k, 3 * N + k, 3 * N + j, 2 * N + j), (k, 2 * N + k, 2 * N + j, j), (N + k, N + j, 3 * N + j, 3 * N + k)]
    return fix_normals(new('s', v, f, 'steel'))
# ===================================================================================================================== converter, housing, outside
def blades(n, pts, skew, t=1.2):
    """n bent sheet blades; pts: outline as (d, r); skew: degrees the blade turns along the outline"""
    o = []
    for k in range(n):
        a = 360 * k / n; A = [(d, r, skew * i / (len(pts) - 1)) for i, (d, r) in enumerate(pts)]; o.append(fix_normals(new('b', [P(r * cos(a + w + s * math.degrees(t / 2 / r)), d, r * sin(a + w + s * math.degrees(t / 2 / r))) for s in (-1, 1) for d, r, w in A], [tuple(range(len(A))), tuple(range(2 * len(A) - 1, len(A) - 1, -1))] + [(i, (i + 1) % len(A), len(A) + (i + 1) % len(A), len(A) + i) for i in range(len(A))], 'steel')))
    return o
def rim(base, circles, far, core):
    """radii `base` round `core`, widened (far) or narrowed so that the circles (x, z, r) stay free"""
    out = []; n = 240
    for i in range(n):
        t = i / n * NP; k = int(t) % NP; q = base[k] + (base[(k + 1) % NP] - base[k]) * (t - int(t)); ux, uz = math.cos(TAU * i / n), math.sin(TAU * i / n)
        for x, z, r in circles:
            m = x * ux + (z - core[1]) * uz; h = r * r - (x * uz - (z - core[1]) * ux) ** 2
            if m > 0 and h > 0: q = max(q, m + math.sqrt(h)) if far else min(q, m - math.sqrt(h))
        out.append((q * ux, q * uz + core[1]))
    return out
def sol(pid, at, ax, r=13, l=34, col=('B/Y', 'L')):
    """screwed-in solenoid or switch with the ends of its wires"""
    a = V(ax).normalized(); s = a.cross(V((0, 1, 0))).normalized() * .003; at = V(at); e = at + a * (l + 2) * MM; cw = [c if 'wire_' + c in MATS else 'B' for c in col or ()]
    part(pid, zl(at, [(-9, 0), (-9, 6), (0, 6), (0, r), (3, r), (3, r - 1.5), (l - 2, r - 1.5), (l, r - 3.5), (l, 0)], 'zinc_yellow', 36, ax=a), *[tube(smooth_path([e - a * .004 + s * k, e + a * .006 + s * k, e + a * .014 + s * k + V((0, -.012, .012)), e + a * .010 + s * k + V((0, -.040, .034))], 6), .0013, 'wire_' + c, 8) for k, c in zip((-1, 1), cw)])
BELL0 = [(-105, 183), (74, 183), (86, 179), (92, 168), (98, 122), (128, 80), (152, 40), (173, 12), (174, -20), (164, -62), (141, -104), (112, -120), (66, -156), (-82, -156), (-118, -128), (-150, -88), (-172, -52), (-182, -20), (-184, 30), (-200, 72), (-200, 100), (-186, 106), (-116, 110), (-108, 124)]          # joint to the engine: as on the manual gearbox
BELL1 = [(-96, 183), (73, 183), (88, 130), (120, 84), (142, 42), (153, 0), (148, -60), (124, -102), (92, -130), (50, -148), (-76, -148), (-112, -124), (-142, -88), (-160, -40), (-160, 10), (-152, 60), (-130, 94), (-100, 112)]
def housing(BH, d1, extra, core):
    """converter housing: flange, bolts, room over the starter's pinion and the pocket for the front pipe's bracket as on the manual gearbox"""
    bb = [(x / MM, (z - MAIN_Z) / MM) for x, z in BELL_BOLTS_BLOCK]; bp = [(x / MM, (z - MAIN_Z) / MM) for x, z in BELL_BOLTS_PAN]; sx, sz = STARTER[0] / MM, (STARTER[1] - MAIN_Z) / MM
    free = [(x * max(1, 148 / math.hypot(x, z)), z * max(1, 148 / math.hypot(x, z))) for x, z in BH.outline(0, -19)]; inn = rim(pol(free, core)[1], [(x, z, 9) for x, z in bb + bp], False, core); inn2 = rim(pol(free, core)[1], [(x, z, 9) for x, z in bb], False, core)
    brk = .334; bxx, bzz = BELL_BOLTS_BLOCK[3]; span = lambda x0, x1, y0, y1, z0, z1: box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), 'cast_alu', 0)
    case = BH.shell(1.2, d1, 5, 13); cut(case, span(.139, .21, brk, .353, .278, .377)); liner = span(.1345, .151, brk - .001, .3575, .2735, .3815); cut(liner, span(.139, .21, brk - .01, .353, .278, .377)); front = span(.1345, .160, .3302, brk, .2735, .3815); cut(front, cyl((bxx, .32, bzz), (bxx, .35, bzz), .0054, seg=28))
    cs = [case, liner, front, slab(BH.outline(0), 0, 7.5, [inn] + [(x, z, 5.4) for x, z in bb + bp], b=.6, rnd=0), slab(BH.outline(0), 7, 13, [inn2] + [(x, z, 5.4) for x, z in bb], b=.6, rnd=0), *[R(12, D(brk) if i == 3 else 16, 12.5, 5.4, 'cast_alu', x, z, 28, 1) for i, (x, z) in enumerate(bb)]]
    dome = L([(12, 37), (12, 43), (40, 43), (50, 38), (56, 26), (58, 0), (54, 0), (52, 24), (47, 34), (38, 38)], sx, sz, 'cast_alu', 48, closed=True); cut(dome, [cyl((0, BELL_Y - .01, MAIN_Z), (0, .3325, MAIN_Z), .1465, seg=96), loft([[BH.pt(d, k, -4.8) for k in range(NP)] for d in sorted({5, 70} | {q[0] for q in BH.q if 5 < q[0] < 70})], 'cast_alu')])
    pocket = L([(16, 0), (16, 36.7), (38, 37.7), (46.8, 33.8), (51.7, 24), (53.7, 0)], sx, sz, 'cast_alu', 48); cut(case, pocket)
    nose = lambda: C(-2, 16.5, 36.2, 'cast_alu', sx, sz, 64, 0); post = lambda: C(-2, 5.6, 6.9, 'cast_alu', 78, 150, 32, 0); [cut(o, f()) for o in cs for f in (nose, post)]          # room for the nose of the starter in the flange, and for the stud head of the end plate
    part('at_conv_housing', *cs, dome, *extra, smooth=40)
    part('at_bell_bolts', *[bolt((x, y, z), AX, .010, y - .2776, 'zinc_yellow') for i, (x, z) in enumerate(BELL_BOLTS_BLOCK) for y in [brk + .004 if i == 3 else P(0, 16, 0).y]], *[bolt((x, y, z), (0, -1, 0), .010, .3115 - y, 'zinc_yellow') for (x, z), y in zip(BELL_BOLTS_PAN, (.2778, .2817, .2817, .2778))]); carve('at_conv_housing', 'at_bell_bolts')
def frame(y0, front):
    """power plant frame: the channel of the manual car, but it begins behind the oil pan. y0: its front end, front: its two bolts (car y)"""
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'systems', 'driveline.py')).read(); t = t[t.index('# ================= power plant frame'):t.index("part('dr_ppf_sleeve'")]
    a = 'Y0, Y1 = .776, 2.195; PF = (.796, .849)'; assert a in t; t = t.replace(a, f'Y0, Y1 = {y0}, 2.195; PF = {tuple(front)}').replace("part('dr_ppf_nuts_rear', *[bush(y) for y in BY]); ", '').replace('dr_ppf', 'at_ppf')
    X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); g = dict(globals()); g.update(X=X, Y=Y, Z=Z, BX=-.088, BY=(2.170, 2.121), BT=.3288, BB=.2365, vh=lambda x, y, r, z0=0, z1=.6: cyl((x, y, z0), (x, y, z1), r, 'steel', 28)); exec(compile(t, 'driveline.py', 'exec'), g); zlo, zhi = g['zlo'], g['zhi']
    part('at_ppf_bolts', *[o for y in front for o in (bolt((-.088, y, zlo(y) - .0026), -Z, .014, zhi(y) - zlo(y) + .010, 'zinc_yellow'), ring((-.088, y, zlo(y) - .0013), Z, .0150, .0073, .0025, 'zinc_yellow', 36))])
    return zlo, zhi
def d2y(y): return (y - BELL_Y) / MM
def pile(d, s, n, st, fr, lin=.35, core=1.6, steel=1.65, first='friction'):
    """n friction plates and the steel ones between them, from d on in direction s. st: outer, inner radius; fr: outer, inner radius, inner edge of the lining. Returns steels, frictions and the end."""
    f = lambda a, b, *q: F(min(a, b), max(a, b), *q); S, Q = [], []; ro, ri, li = fr
    for k in range(2 * n):
        if (k % 2 == 0) == (first == 'friction'): a, b, c = d + s * lin, d + s * (lin + core), d + s * (2 * lin + core); Q += [f(d, a, ro, li, 'friction'), f(a, b, ro, ri, 'steel_dark'), f(b, c, ro, li, 'friction')]; d = c + s * .05
        else: S.append(f(d, d + s * steel, *st)); d += s * (steel + .05)
    return S, Q, d
def hub2(d0, d1, r=50.): return teeth(d0, d1, 40, r, r - 1.4, r - 3.8)          # toothed sleeve inside a pack of plates
LEVER = 32          # degrees the lever shaft turns from P to the lowest position (estimate); the arm outside is 50 mm long, so the rod travels 27.6 mm
def tilt(pts, d, z, deg=LEVER / 2):
    """outline (d, z) of something on the lever shaft, turned to its place in P: what is above the shaft leans to the rear"""
    return [(d + (a - d) * cos(deg) + (b - z) * sin(deg), z - (a - d) * sin(deg) + (b - z) * cos(deg)) for a, b in pts]
def clear(pid, tool):
    """room for something that moves: taken out of a finished piece wherever it reaches"""
    for o in PEND[pid][0]:
        if near(bb_(o), bb_(tool), -1e-7): cut(o, tool, keep=True)
    bpy.data.objects.remove(tool)
def manual(x, z, d, d0, dp, zp, reach, px):
    """manual valve along d with its groove round d, and the pin of the lever plate (shaft at dp, zp) that stands in the groove. px: plate"""
    part('at_manual_valve', cyl(P(x, d0, z), P(x, d - 4, z), .0052, 'steel_polished', 20, bevel=.0006), *[cyl(P(x, q, z), P(x, q + 3, z), .0072, 'steel_polished', 20, bevel=.0004) for q in (d - 5.2, d + 2.2)], cyl(P(x, d - 4, z), P(x, d + 4, z), .0045, 'steel_polished', 16))
    (da, za), (db, zb) = [(dp - r * sin(LEVER / 2), zp - r * cos(LEVER / 2)) for r in (30, reach)]
    part('at_detent_pin', cyl(P(px - 2, da, za), P(x + 1.5, da, za), .003, 'steel', 12), cyl(P(x, da, za), P(x, db, zb), .0021, 'steel', 12))
def ringspr(pid, d0, d1, r, n, plate, snap_, wire=.0011, R_=.0036):
    """ring of small return springs with its plate (d0, d1, outer, inner) and snap ring"""
    return part(pid, *[spr(P(x, d0, z), P(x, d1, z), R_, wire, 4, n=7) for x, z in dots(r, n)], F(*plate, 'steel_dark'), F(*snap_, 'steel_dark'))
def pan(po, ph, ins, zr, depth, f0=.985, f1=.93, drain=None):
    """oil pan hung under the rail at height zr: gasket, pressed pan, bolts. po: outline, ph: bolts, ins: inside, all (x, d)"""
    cx, cd = [sum(q[i] for q in ins) / len(ins) for i in (0, 1)]; pl = lambda z, t, holes, mat: plate([(x * MM, d * MM) for x, d in po], t * MM, P(0, 0, z), (1, 0, 0), (0, 1, 0), [(x * MM, d * MM, .0034) for x, d in ph] + holes, mat, .0003, seg=1)
    sc = lambda f: [(cx + (x - cx) * f, cd + (d - cd) * f) for x, d in ins]; part('at_pan_gasket', pl(zr - .7, 1.2, [[(x * MM, d * MM) for x, d in ins]], 'gasket')); z0, z1, t, o = zr - 1.5, zr - depth, 1.5, []
    for e in (0, t):
        for f, z in ((1, z0), (f0, z0 - 6), (f1, z1 + 5 + e), (f1 - .05, z1 + e)): o.append([P(x, d, z) for x, d in sc(f if not e else f - .014)])
    n = len(ins); v = [p for r in o for p in r]; f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for s in (0, 4) for i in range(s, s + 3) for k in range(n)] + [(k, (k + 1) % n, 4 * n + (k + 1) % n, 4 * n + k) for k in range(n)] + [tuple(range(3 * n, 4 * n)), tuple(range(7 * n, 8 * n))]
    part('at_pan', pl(zr - 2.1, 1.5, [[(x * MM, d * MM) for x, d in sc(.985)]], 'black_paint'), fix_normals(new('tray', v, f, 'black_paint'))); part('at_pan_bolts', *[bolt(P(x, d, zr - 2.9), (0, 0, -1), .006, .014, 'zinc_yellow') for x, d in ph])
    if drain: part('at_pan_drain', bolt(P(*drain, z1 - 1.5), (0, 0, -1), .014, .012, 'zinc'), ring(P(*drain, z1 - .7), (0, 0, 1), .0115, .0072, .0014, 'alu_washer' if 'alu_washer' in MATS else 'steel', 28))
def sheet(o, z0, z1, m='cast_alu', b=.8, h=()): return plate([(x * MM, d * MM) for x, d in round_poly(o, 5, 3)], (z1 - z0) * MM, P(0, 0, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0), [(x * MM, d * MM, r * MM) for x, d, r in h], m, b * MM, seg=1)          # flat block, outline (x, d), between two heights
