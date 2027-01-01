"""Driveline: propeller shaft, power plant frame, 7-inch differential, half shafts. Prefix dr_. Metres, car coordinates (see SPEC.md)."""
from lib import *
from fusion import *          # part, carve, cut and flush from here: pieces become closed, fused solids
from susp_if import DIFF_MOUNTS, R_SHAFT_SHOULDER, R_HUB_NUT
import numpy as np
SMALL = YEAR < 1994; BOLTED = YEAR < 1996                # 6-inch differential of the 1.6 cars; half shafts bolted to output flanges (until about March 1995; the 1995 car is shown with them)
FACE = .1222 if SMALL else .1395                       # where output flange and joint meet: wheel end of the shaft less its length on the car, 657 to 659 and 641 mm
KS = .1622 / .178 if SMALL else 1.                      # ring gear 162.16 mm (6 in) against 178 mm: the gears inside scale with it
DX = .019 if SMALL else 0.                             # each side of the small unit is this much narrower (38 mm over the side flanges)
MATS['joint_green'] = ('0f4a30', 0, .45, {})          # paint on the inner joints, as on photos of low-mileage 1997 cars
MATS['joint_bare'] = MATS['steel']; JOINT = 'joint_green' if YEAR < 1999 else 'joint_bare'          # bare metal on a 2004 car seen from below; no photo of a 1999-2005 car shows the green
reset()
NOSE = 0. if SMALL else .048                     # the 7-inch unit of the 1.8 cars has a longer nose, its propeller shaft is shorter by as much (816 against 864 mm between the joints)
A, DZ = DIFF[1], DIFF[2]; FL, PZ = DIFF_FLANGE[1] - NOSE, DIFF_FLANGE[2]; HZ = RW[2]     # axle line, companion flange face (hard.py has it for the 1.6), pinion height, hub height
UR = V((0, FL - .040, PZ)); UF = V((0, UR.y - .864 + NOSE, MAIN_Z))                       # centres of the two universal joints
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

# ---------- helpers
def _u(a): a = V(a).normalized(); return a.cross(Z if abs(a.z) < .9 else X).normalized()
def _fr(d): d = V(d).normalized(); u = _u(d); return d, u, d.cross(u)
def polar(rows, at, axis, seg=96, material='steel', closed=False, u=None):
    """Like lathe, but a radius may be a function of the angle: rows [(d, r or f(angle)), ...]. closed joins the last row to the first."""
    a = V(axis).normalized(); u = V(u).normalized() if u is not None else _u(a); w = a.cross(u); at = V(at); S = []
    for d, r in rows: f = r if callable(r) else (lambda t, r=r: r); S.append([at + a * d + (u * math.cos(t) + w * math.sin(t)) * f(t) for t in (TAU * k / seg for k in range(seg))])
    return loft(S, material, 'polar', cap=not closed, closed=closed)
def spline(r, n, h, inner=False):
    """Radius of a splined shaft (r = tips) or bore (r = tips, h outwards): n teeth."""
    def f(t): q = min(1, max(0, (.5 - abs((t * n / TAU) % 1 - .5)) * 5 - .75)); return r + h * (1 - q) if inner else r - h * (1 - q)
    return f
def sphere(c, r, material='steel_polished', seg=20):
    h = seg // 2; return lathe([(-r * math.cos(math.pi * k / h), r * math.sin(math.pi * k / h) if 0 < k < h else 0) for k in range(h + 1)], c, X, seg, material)
def taper(c, d, rb, ro, w, n, seg=64):
    """Taper roller bearing: bore radius rb, outer radius ro, centre c, small end of the cone towards d. Returns (cone with cage and rollers, cup)."""
    d, u, v = _fr(d); c = V(c); h = w / 2; t = ro - rb; ang = math.radians(13); tg = math.tan(ang); rr = t * .19; rm = rb + t * .52; L = w * .64; S = lambda z: rm - z * tg
    cone = [lathe([(-h, rb), (h * .74, rb), (h * .74, S(h * .74) - rr + .0007), (h * .67, S(h * .67) - rr + .0007), (h * .65, S(h * .65) - rr), (-h * .65, S(-h * .65) - rr), (-h * .67, S(-h * .67) - rr * .2), (-h, S(-h) - rr * .2)], c, d, seg, 'steel_polished', closed=True)]
    for i in range(n):
        q = TAU * i / n; e = u * math.cos(q) + v * math.sin(q); ax = (d * math.cos(ang) - e * math.sin(ang)); m = c + e * rm
        cone.append(cyl(m - ax * L / 2, m + ax * L / 2, rr * 1.04, 'steel_polished', 12, bevel=.0004, r2=rr * .94)); q += math.pi / n; e = u * math.cos(q) + v * math.sin(q)
        cone.append(tube([c - d * h * .78 + e * (S(-h * .78) + rr * .25), c + d * h * .84 + e * (S(h * .84) + rr * .25)], .0009, 'steel_dark', 6))
    for z in (-h * .78, h * .84): cone.append(lathe([(z - .0006, S(z)), (z + .0006, S(z)), (z + .0006, S(z) + rr * .6), (z - .0006, S(z) + rr * .6)], c, d, seg, 'steel_dark', closed=True))
    return join(cone), lathe([(-h * .70, ro), (h - .0008, ro), (h, ro - .0008), (h, S(h) + rr * 1.02), (-h * .70, S(-h * .70) + rr * 1.02)], c, d, seg, 'steel_polished', closed=True)
def lip_seal(c, d, ro, ri, w):
    """Shaft seal: steel shell, rubber lip on radius ri, garter spring. Open side towards d."""
    d, u, v = _fr(d); c = V(c); h = w / 2
    return join([lathe([(-h, ro), (h, ro), (h, ro - .0014), (-h + .0014, ro - .0014), (-h + .0014, ri + .005), (-h, ri + .005)], c, d, 56, 'steel_dark', closed=True),
        lathe([(-h - .0006, ri + .0060), (-h - .0006, ri + .0024), (-h + .001, ri + .0002), (-h + .002, ri + .0022), (0, ri + .0020), (h * .45, ri), (h * .60, ri + .0010), (h * .75, ri + .0040), (h * .2, ri + .0042), (-h + .0024, ri + .0038), (-h + .0024, ri + .0060)], c, d, 56, 'rubber', closed=True),
        tube([c + d * h * .52 + (u * math.cos(TAU * k / 40) + v * math.sin(TAU * k / 40)) * (ri + .0046) for k in range(40)], .0008, 'steel', 6, closed=True)])
def vh(x, y, r, a=.1, b=.45): return cyl((x, y, a), (x, y, b), r, seg=24)

# ================= propeller shaft
T = (UR - UF).normalized(); L = (UR - UF).length; W0 = T.cross(X).normalized(); sr = .0285    # the tube is 57 mm thick by the manual
def yoke(c, t, n, base=.040):
    """Two ears round the joint's centre c, standing on a base at distance `base` along t; n = the pin through the ears."""
    t = V(t).normalized(); w = t.cross(V(n)).normalized(); n = w.cross(t); pts = [(base, .0235), (.012, .0186)] + [(.0172 * math.cos(q), .0172 * math.sin(q)) for q in [math.radians(k) for k in range(80, 281, 10)]] + [(.012, -.0186), (base, -.0235)]
    return [plate(pts, .0125, c + n * s * .0262, t, w, [(0, 0, .0119)], 'steel_dark', .0018) for s in (1, -1)]
def ujoint(tag, c, n1, n2):
    """Cross with its needles, cups and seals; n1, n2 = the two pins."""
    n1, n2 = V(n1).normalized(), V(n2).normalized(); pins = [n1, -n1, n2, -n2]; b = [sphere(c, .0125, 'steel', 24)]; N, K, S = [], [], []
    for p in pins:
        b += [cyl(c - p * .001, c + p * .0165, .0112, 'steel', 28, r2=.0098), cyl(c + p * .015, c + p * .0288, .0079, 'steel_polished', 28, bevel=.0008)]; a, u, w = _fr(p)
        for k in range(26): q = TAU * k / 26; e = (u * math.cos(q) + w * math.sin(q)) * .0088; N.append(cyl(c + p * .0178 + e, c + p * .0286 + e, .00092, 'steel_polished', 8))
        K.append(lathe([(.0172, .0098), (.0172, .0119), (.0312, .0119), (.0322, .0109), (.0322, 0), (.0292, 0), (.0292, .0098)], c, p, 36, 'steel', closed=True))
        S.append(lathe([(.0152, .0092), (.0148, .0116), (.0160, .0128), (.0180, .0128), (.0180, .0120), (.0170, .0117), (.0170, .0092)], c, p, 32, 'rubber', closed=True))
    part(f'dr_ujoint_cross_{tag}', *b); part(f'dr_ujoint_needles_{tag}', *N); part(f'dr_ujoint_caps_{tag}', *K); part(f'dr_ujoint_seals_{tag}', *S)
# sliding yoke: ears left and right, barrel with inner spline forward into the gearbox
slip = yoke(UF, -Y, X, .026); si = spline(.0128, 24, .0012, True)
slip.append(polar([(.0230, .0330), (.0255, .0334), (.0285, .0318), (.0312, .0275), (.0333, .0212), (.0342, .0194), (.0352, .0190), (.146, .0190), (.147, .0182), (.147, .0158), (.143, .0155), (.142, si), (.053, si), (.0500, .0150), (.0360, .0150), (.0285, .0110), (.0230, .0110)], UF, -Y, 144, 'steel_dark', True))
slip.append(lathe([(.0355, .01885), (.0355, .0191), (.1465, .0191), (.1465, .01885)], UF, -Y, 48, 'steel_polished', closed=True)); part('dr_slip_yoke', *slip)
sh = [lathe([(.052, sr - .0002), (.052, sr), (L - .052, sr), (L - .052, sr - .0018), (.052, sr - .0018)], UF, T, 48, 'black_paint', closed=True)]
for c, t in ((UF, T), (UR, -T)):                                                           # welded yokes, both pins in one plane
    sh += yoke(c, t, W0); sh.append(lathe([(.034, 0), (.034, .0325), (.040, .0325), (.047, .0300), (.050, .0288), (.050, .0266), (.066, .0266), (.066, 0)], c, t, 48, 'steel_dark'))
    sh.append(lathe([(.0475, .0280), (.0490, .0302), (.0520, .0306), (.0550, .0298), (.0560, .0284)], c, t, 48, 'steel_dark', closed=True))
for d, q, l in ((.115, 70, .024), (.150, 95, .016), (L - .110, 200, .028)):               # balance weights, spot welded
    e = X * math.cos(math.radians(q)) + W0 * math.sin(math.radians(q)); p = UF + T * d + e * (sr + .0010); sh.append(box(p, (l, .016, .0026), 'steel_dark', .0006, 2, rot=Matrix((T, e.cross(T), e)).transposed()))
    sh += [cyl(p + T * k * l * .28, p + T * k * l * .28 + e * .0019, .0022, 'steel_dark', 10) for k in (1, -1)]
part('dr_propshaft', *sh); ujoint('f', UF, W0, X)
fy = yoke(UR, Y, X); BC = .0474 if NOSE else .0438; q4 = [math.radians(45 + 90 * k) for k in range(4)]; sq = []
for q in q4: sq += [(BC * math.cos(q) + .0105 * math.cos(q + math.radians(j * 15)), BC * math.sin(q) + .0105 * math.sin(q + math.radians(j * 15))) for j in range(-6, 7)] + [(.0365 * math.cos(q + math.pi / 4), .0365 * math.sin(q + math.pi / 4))]
fy.append(plate(sq, .009, (0, FL - .0045, PZ), X, Z, [(BC * math.cos(q), BC * math.sin(q), .0043) for q in q4] + [(0, 0, .0185)], 'steel_dark', .001))
fy.append(lathe([(-.0135, .0190), (-.0135, .0225), (-.009, .0250), (-.008, .0185)], (0, FL, PZ), Y, 48, 'steel_dark', closed=True)); part('dr_flange_yoke', *fy); ujoint('r', UR, W0, X)
bl, nt = [], []
for q in q4: p = V((BC * math.cos(q), 0, PZ + BC * math.sin(q))); bl.append(bolt(p + Y * (FL + .009), Y, .008, .034, 'zinc_yellow', False)); nt += [ring(p + Y * (FL - .0100), Y, .0074, .0041, .002, 'zinc_yellow', 24), nut(p + Y * (FL - .011), -Y, .008)]
part('dr_propshaft_bolts', *bl); part('dr_propshaft_nuts', *nt)

# ================= hypoid gear set 41 / 10 (43 / 10 up to 1993 and with the five-speed gearbox from 1999). Ring on the left, its teeth look to -x; the pinion lies E below its centre
NR, NP = (43, 10) if SMALL or YEAR >= 1999 else (41, 10); E = DZ - PZ; R0, R1, RM = .0620 * KS, .0890 * KS, .076 * KS; HT, HR = .0016 * KS, -.0063 * KS
xp = lambda R: .0258 * KS + (.2127 if NR == 43 else .2217) * (R - RM)                                                    # pitch surface of the ring gear
PSI = lambda R: np.radians(33 + 350 * (R - RM))                                            # spiral angle, growing outwards as a face mill cuts it
_R = np.linspace(R0 - .003, R1 + .003, 600); _b = np.cumsum(np.tan(PSI(_R)) / _R) * (_R[1] - _R[0]); _b -= np.interp(RM, _R, _b); bc = lambda R: math.asin(E / RM) + float(np.interp(R, _R, _b))
def half(R, h, grow=0.): c = math.cos(PSI(R)); return (.42 * TAU * R / NR * c - 2 * h * math.tan(math.radians(20)) + 2 * grow) / (2 * c * R)       # half a tooth's angle at height h over the pitch surface
def rp(R, b, x): return V((x, A - R * math.cos(b), DZ - R * math.sin(b)))
def ring_gear():
    pr = [(-1, HR), (-1, -.0052 * KS), (-1, -.0025 * KS), (-1, 0), (-1, .0012 * KS), (-1, HT), (1, HT), (1, .0012 * KS), (1, 0), (1, -.0025 * KS), (1, -.0052 * KS), (1, HR)]; secs = []
    for i in range(11):
        R = R0 + (R1 - R0) * i / 10; k = R / RM; s = []
        for t in range(NR):
            for sd, h in pr: ha = min(half(R, -.0052 * KS * k) + .0008 / R, math.pi / NR * .985) if h == HR else half(R, h * k) - (.0003 / R if h == HT else 0); s.append(rp(R, bc(R) + TAU * t / NR + sd * ha, xp(R) - h * k))
        secs.append(s)
    flat = lambda R, x, src: [rp(R * KS, math.atan2(DZ - p.z, A - p.y), x * KS) for p in src]; toe, heel = secs[0], secs[-1]
    return loft([flat(.0535, .0302, toe), flat(.0605, .0302, toe)] + secs + [flat(.0893, .0368, heel), flat(.0893, .0462, heel), flat(.0885, .047, heel), flat(.0543, .047, heel), flat(.0535, .0462, toe)], 'steel', closed=True)
part('dr_ring_gear', ring_gear(), smooth=40)
# the pinion is generated: one tooth of the ring is rolled through the pinion's blank, what is left are teeth that fit it
D0, D1 = math.sqrt(R0 ** 2 - E ** 2) + .0005, math.sqrt(R1 ** 2 - E ** 2) - .0002; ND, NT = 16, 40
tw = lambda d: -(np.arcsin(E / np.hypot(d, E)) - math.asin(E / RM) - np.interp(np.hypot(d, E), _R, _b)) * NR / NP      # how far the pinion's tooth has turned at distance d: the grid follows it
def generate():
    P = []; G = np.full((ND, NT), 9.); de = (D1 - D0) / (ND - 1); pt = TAU / NP
    for R in np.linspace(R0 - .001, R1 + .001, 80):
        k = R / RM; b = bc(R)
        for h in np.linspace(HR, HT, 60): ha = half(R, h * k, .00005); P += [(R, b - ha, xp(R) - h * k), (R, b + ha, xp(R) - h * k)]
        ha = half(R, HT * k, .00005); P += [(R, b + ha * f, xp(R) - HT * k - .00005) for f in np.linspace(-1, 1, 9)]
    P = np.array(P)
    for ph in np.radians(np.arange(-34, 34, .12)):
        be = P[:, 1] + ph; y = P[:, 0] * np.cos(be); z = E - P[:, 0] * np.sin(be); x = P[:, 2]; r = np.hypot(x, z); th = np.arctan2(-z, x) - ph * NR / NP - tw(y)
        i = np.rint((y - D0) / de).astype(int); j = np.rint((th % pt) / pt * NT).astype(int) % NT; ok = (i >= 0) & (i < ND) & (r < .045); np.minimum.at(G, (i[ok], j[ok]), r[ok])
    return G
PB = .0205 if SMALL else .0225; G = generate(); prow = []
for i in range(ND): d = D0 + (D1 - D0) * i / (ND - 1); R = math.hypot(d, E); prow.append((d, np.maximum(np.minimum(G[i], xp(R) + .0052 * KS * R / RM), .0125)))
print('pinion: tip', round(max(g.max() for d, g in prow), 4), 'root', round(min(g.min() for d, g in prow), 4), 'never cut', int((G > 1).sum()))
sg = NT * NP; psec = lambda d, g: [V((g[k % NT] * math.cos(q), A - d, PZ - g[k % NT] * math.sin(q))) for k in range(sg) for q in [TAU * k / sg + float(tw(min(max(d, D0), D1)))]]; at = lambda y: (0, y, PZ)
pinion_ = lambda: [loft([psec(D0 - .0006, [.0075] * NT), psec(D0 - .0006, [float(prow[0][1].min()) - .0010] * NT)] + [psec(d, g) for d, g in prow] + [psec(D1 + .0010, [PB] * NT)], 'steel'),
     lathe([(A - D1 - .0008, 0), (A - D1 - .0008, PB), (2.1755, PB), (2.1755, .0174), (2.1490 - NOSE, .0174), (2.1485 - NOSE, .0150), (2.100 - NOSE, .0148), (2.0985 - NOSE, .0139), (2.0790 - NOSE, .0139), (2.0785 - NOSE, .0126), (2.0785 - NOSE, 0)], at(0), Y, 48, 'steel'),
     polar([(2.0787, .0100), (2.0785, spline(.0125, 22, .0011)), (2.0470, spline(.0125, 22, .0011)), (2.0462, .0108)], at(-NOSE), Y, 176, 'steel'),
     lathe([(2.0465, 0), (2.0465, .0098), (2.0455, .0100)] + [(2.0455 - .00075 * k, .0100 if k % 2 else .0092) for k in range(1, 20)] + [(2.0300, .0088), (2.0290, .0075), (2.0290, 0)], at(-NOSE), Y, 32, 'steel')]
part('dr_pinion', *pinion_(), smooth=32)
part('dr_pinion_shim', lathe([(-.0016, .0176), (-.0016, .0240), (.0010, .0240), (.0017, .0232), (.0017, .0176)], at(2.1738), Y, 48, 'steel', closed=True))
b, c = taper(at(2.1610), -Y, .0175, .0362, .0225, 15); part('dr_pinion_bearing_rear', b); part('dr_pinion_cup_rear', c)
b, c = taper(at(2.0880 - NOSE), Y, .0140, .0312, .0180, 14); part('dr_pinion_bearing_front', b); part('dr_pinion_cup_front', c)
part('dr_crush_sleeve', lathe([(2.0975, .0152), (2.0975, .0172), (2.113, .0174), (2.1185, .0198), (2.1225, .0214), (2.1265, .0214), (2.1305, .0198), (2.136, .0182), (2.1495, .0180), (2.1495, .0160), (2.1365, .0162), (2.1312, .0180), (2.1262, .0196), (2.1228, .0196), (2.1178, .0180), (2.112, .0156)], at(-NOSE), Y, 56, 'steel_dark', closed=True))
part('dr_pinion_oil_slinger', lathe([(2.0768, .0127), (2.0768, .0205), (2.0755, .0245), (2.0765, .0250), (2.0780, .0210), (2.0789, .0205), (2.0789, .0127)], at(-NOSE), Y, 48, 'steel', closed=True))
part('dr_pinion_seal', lip_seal(at(2.0585 - NOSE), Y, .0334, .0206, .011))
ro_ = .0575 if NOSE else .0550; cf = polar([(FL, ro_ - .0005), (FL + .0008, ro_), (FL + .0082, ro_), (FL + .009, ro_ - .0008), (FL + .0092, .0335), (FL + .016, .0290), (FL + .024, .0262), (FL + .025, .0206), (FL + .0515, .0206), (FL + .0517, .0195), (FL + .0517, spline(.0126, 22, .0012, True)), (FL + .0195, spline(.0126, 22, .0012, True)), (FL + .0190, .0175), (FL + .003, .0175), (FL + .0025, .0182), (FL, .0184)], at(0), Y, 176, 'steel_dark', True)
cf = cut(cf, [cyl((BC * math.cos(q), FL - .01, PZ + BC * math.sin(q)), (BC * math.cos(q), FL + .012, PZ + BC * math.sin(q)), .0042, seg=20) for q in q4])
part('dr_companion_flange', cf, lathe([(FL + .0225, .0268), (FL + .0225, .0365), (FL + .0250, .0385), (FL + .0255, .0375), (FL + .0237, .0360), (FL + .0237, .0260)], at(0), Y, 56, 'steel_dark', closed=True))
part('dr_pinion_nut', cut(nut(at(FL + .0170), -Y, .0165, 'zinc'), cyl(at(FL - .02), at(FL + .03), .0099, seg=32)), lathe([(FL + .0168, .0102), (FL + .0168, .0162), (FL + .0192, .0162), (FL + .0192, .0102)], at(0), Y, 36, 'steel', closed=True))

# ================= differential unit, open type; axis x through the axle line
C = V((0, A, DZ)); bore = .0168; yz = lambda q: Y * math.cos(q) + Z * math.sin(q)
if SMALL: case = lathe([(-.0682, bore), (-.0682, .0190), (-.0677, .0195), (-.0525, .0195), (-.0525, .0245), (-.0500, .0270), (-.0470, .0360), (-.0430, .0420), (-.0360, .0446), (.0262, .0446), (.0262, .0486), (.0429, .0486), (.0429, .0720), (.0437, .0728), (.0492, .0728), (.0500, .0720), (.0500, .0370), (.0510, .0270), (.0525, .0245), (.0525, .0195), (.0677, .0195), (.0682, .0190), (.0682, bore),
    (.0315, bore), (.0315, .0278), (.0273, .0300), (.0182, .0350), (0, .0376), (-.0182, .0350), (-.0273, .0300), (-.0315, .0278), (-.0315, bore)], C, X, 80, 'cast_iron', closed=True)
else: case = lathe([(-.0840, bore), (-.0840, .0207), (-.0835, .0212), (-.0665, .0212), (-.0665, .0270), (-.0560, .0300), (-.0520, .0400), (-.0480, .0462), (-.0400, .0490), (.0285, .0490), (.0285, .0533), (.0470, .0533), (.0470, .0795), (.0478, .0803), (.0562, .0803), (.0570, .0795), (.0570, .0400), (.0600, .0300), (.0665, .0270), (.0665, .0212), (.0835, .0212), (.0840, .0207), (.0840, bore),
    (.0345, bore), (.0345, .0305), (.0300, .0330), (.0200, .0385), (0, .0412), (-.0200, .0385), (-.0300, .0330), (-.0345, .0305), (-.0345, bore)], C, X, 80, 'cast_iron', closed=True)
wo = round_poly([(-.030 * KS, -.030 * KS), (.024 * KS, -.030 * KS), (.024 * KS, .030 * KS), (-.030 * KS, .030 * KS)], .012, 5); RS = .0070 if SMALL else .0077; HS = .0442 if SMALL else .0485; YP = HS - .005; NB = 8 if SMALL else 10
case = cut(case, [plate(wo, .06, C + Z * s * .055, X, Y, bevel=.0005) for s in (1, -1)] + [cyl(C - Y * .07, C + Y * .07, RS + .0001, seg=28)])
part('dr_diff_case', case, *[box(C + X * (.0522 if SMALL else .0605) + yz(q) * (.0480 if SMALL else .0530), (.0065 if SMALL else .0085, .036, .006), 'cast_iron', .0018, 2, rot=Matrix.Rotation(q, 3, 'X')) for q in [TAU * (k + .5) / NB for k in range(NB)]])
part('dr_ring_gear_bolts', *[bolt(C + yz(TAU * k / NB) * (.0610 if SMALL else .0675) + X * (.050 if SMALL else .057), X, .010, .021 if SMALL else .024, 'steel_dark') for k in range(NB)])
def bevel_gear(ax, u, z, zo, m, F, back, hub, half_, rb, spl=None):
    """Straight bevel gear with its apex at C, back towards ax; half_ = .5 puts a tooth space (not a tooth) at direction u."""
    a = V(ax).normalized(); u = V(u).normalized(); w = a.cross(u); de = math.atan2(z, zo); r = m * z / 2; Lc = r / math.sin(de); pr = [(-.27, -1.15), (-.215, -.55), (-.14, .35), (-.075, .88), (.075, .88), (.14, .35), (.215, -.55), (.27, -1.15)]
    ang = [(TAU * (i + f + half_) / z, h) for i in range(z) for f, h in pr]
    def sec(s): k = m * s / Lc; return [C + a * (s * math.cos(de) - h * k * math.sin(de)) + (u * math.cos(t) + w * math.sin(t)) * (s * math.sin(de) + h * k * math.cos(de)) for t, h in ang]
    fl = lambda d, q: [C + a * d + (u * math.cos(t) + w * math.sin(t)) * (q(t) if callable(q) else q) for t, h in ang]
    k0 = m * (Lc - F) / Lc; d0 = (Lc - F) * math.cos(de) + 1.15 * k0 * math.sin(de); ri = (Lc - F) * math.sin(de) - 1.15 * k0 * math.cos(de); q = spl or rb; d1 = Lc * math.cos(de) + 1.15 * m * math.sin(de)
    return loft([fl(d0, rb + .0012), fl(d0, max(ri - .0006, rb + .002))] + [sec(Lc - F + F * i / 3) for i in range(4)] + [fl(d1 + .0004, r - 1.15 * m * math.cos(de) - .0006), fl(max(back - .0008, d1 + .0008), hub), fl(back + .0002, hub - .0008), fl(back, rb + .0012), fl(back - .001, q), fl(d0 + .0012 + (.004 if spl else 0), q)], 'steel', closed=True)
for tag, s in (('l', 1), ('r', -1)):
    part(f'dr_side_gear_{tag}', bevel_gear(X * s, Y, 14, 10, .0041 * KS, .0135 * KS, .0323 * KS, .0225, 0, .0142, spline(.0139, 28, .0009, True))); part(f'dr_side_gear_washer_{tag}', ring(C + X * s * (.0304 if SMALL else .0334), X, .0290 * KS, .0176, .0021, 'copper', 56, .0003))
WS, RW_ = (.0033, .0142) if SMALL else (0., .0165)
for tag, s in (('f', -1), ('b', 1)):
    part(f'dr_spider_gear_{tag}', bevel_gear(Y * s, X, 10, 14, .0041 * KS, .0135 * KS, .0372 * KS, .0140, .5, RS + .0003)); part(f'dr_spider_washer_{tag}', lathe([(.0374 - WS, RS + .0003), (.0366 - WS, RW_), (.0379 - WS, RW_ + .0003), (.0387 - WS, RS + .0003)], C, Y * s, 40, 'copper', closed=True))
part('dr_spider_shaft', cut(cyl(C - Y * HS, C + Y * HS, RS, 'steel_polished', 32, bevel=.001), cyl(C + V((-.03, YP, 0)), C + V((.03, YP, 0)), .0026, seg=14)))
part('dr_spider_shaft_pin', cyl(C + V((-.0100, YP, 0)), C + V((.0280 * KS, YP, 0)), .0025, 'steel_dark', 14, bevel=.0004))
DA = .0158 if SMALL else 0.; RA = .0030 if SMALL else 0.; RC = .0338 if SMALL else .0368; XB, WB, HB, ZB = (.0666, .0170, .0530, .0440) if SMALL else (.0797, .0225, .0610, .0515)      # adjusters, bearing seat, caps: centre, width, half height, bolts
half_ring = lambda r, f, t, n=24: [(r * math.cos(q), r * math.sin(q)) for q in [math.radians(f + (t - f) * k / n) for k in range(n + 1)]]
for tag, s in (('l', 1), ('r', -1)):
    b, c = taper(C + X * s * (.0600 if SMALL else .0750), X * s, .0196 if SMALL else .0213, RC - .0003, .0150 if SMALL else .0170, 18); part(f'dr_side_bearing_{tag}', b); part(f'dr_side_cup_{tag}', c); nt_ = lambda t: .0290 if (t * 12 / TAU) % 1 < .5 else .0312
    part(f'dr_side_adjuster_{tag}', polar([(d - DA, (lambda t, q=q: q(t) - RA) if callable(q) else q - RA) for d, q in [(.0838, .0275), (.0838, .0372), (.0852, .0362), (.0866, .0372), (.0880, .0362), (.0894, .0372), (.0908, .0362), (.0920, .0366), (.0920, nt_), (.0880, nt_), (.0880, .0275)]], C, X * s, 144, 'steel_dark', True))
    cap = plate(half_ring(RC, -90, 90) + [(0, HB), (.024, HB), (.024, .0385 if SMALL else .0440)] + half_ring(.0445 if SMALL else .0490, 46, -46, 12) + [(.024, -.0385 if SMALL else -.0440), (.024, -HB), (0, -HB)], WB, C + X * s * XB, Y, Z, material='cast_iron', bevel=.0015)
    part(f'dr_bearing_cap_{tag}', cap); part(f'dr_bearing_cap_bolts_{tag}', *[bolt(C + V((s * (XB - .0007), .024, q * ZB)), Y, .010, .052, 'steel_dark') for q in (1, -1)])
    part(f'dr_adjuster_lock_{tag}', plate(round_poly([(-.009, -.007), (.013, -.007), (.013, .004), (.0035, .007), (.0035, .012), (-.0035, .012), (-.0035, .007), (-.009, .004)], .0015, 3), .0022, C + V((s * (.0921 - DA), .043 - RA, 0)), Z, -Y, material='steel_dark', bevel=.0004), bolt(C + V((s * (.0932 - DA), .0425 - RA, .007)), X * s, .006, .014, 'zinc', False))

# ================= cast iron carrier
FY = 2.225; fr = .112 if SMALL else .128; BL = .1045 if SMALL else .1205; sc = (lambda r: r - .016 * min(1, max(0, (r - .055) / .05))) if SMALL else (lambda r: r)       # round flange, its bolt circle; the small bell is drawn in from the wide one, the nose stays
def shell(secs, seg=72, m='cast_iron'):
    """Hollow round body from sections (y, centre z, outer radius, inner radius)."""
    f = lambda y, cz, r: [V((r * math.cos(TAU * k / seg), y, cz + r * math.sin(TAU * k / seg))) for k in range(seg)]
    return loft([f(y, cz, ro) for y, cz, ro, ri in secs] + [f(y, cz, ri) for y, cz, ro, ri in secs[::-1]], m, closed=True)
car = [shell([(FY, DZ, fr - .001, sc(.1085)), (FY - .001, DZ, fr, sc(.1085)), (FY - .0110, DZ, fr, sc(.1083)), (FY - .0120, DZ, fr - .001, sc(.1080)), (FY - .0125, DZ, sc(.1130), sc(.1078)), (2.205, DZ - .001, sc(.1080), sc(.1000)), (2.193, DZ - .004, sc(.0985), sc(.0905)), (2.182, DZ - .010, sc(.0830), sc(.0750)), (2.1745, DZ - .017, sc(.0680), sc(.0600)), (2.171, PZ + .003, sc(.0560), sc(.0460)), (2.160, PZ, .0480, .0363)]),
       lathe([(2.1725, .0363), (2.1725, .0520), (2.160, .0485), (2.140, .0445), (2.110 - NOSE, .0418), (2.062 - NOSE, .0400), (2.0515 - NOSE, .0395), (2.0505 - NOSE, .0385), (2.0505 - NOSE, .0336), (2.0655 - NOSE, .0336), (2.0655 - NOSE, .0280), (2.0785 - NOSE, .0280), (2.0785 - NOSE, .0314), (2.0975 - NOSE, .0314), (2.0975 - NOSE, .0262), (2.125 - NOSE, .0285), (2.1495, .0300), (2.1495, .0363)], at(0), Y, 72, 'cast_iron', closed=True)]
for q, w in ((90, .007), (28, .007), (-28, .007), (-62, .006), (-118, .006)):              # cast ribs from the round flange to the nose
    e = V((math.cos(math.radians(q)), 0, math.sin(math.radians(q)))); off = E * e.z
    car.append(plate([(2.056 - NOSE, .038), (2.066 - NOSE, .0415), (2.150, sc(.060) + off * .4), (2.200, sc(.105) + off), (2.2145, sc(.117) + off), (2.2145, sc(.109) + off), (2.200, sc(.098) + off), (2.186, sc(.082) + off * .7), (2.168, .049), (2.120, .040)], w, at(0), Y, e, material='cast_iron', bevel=.0015))
for s in (1, -1):                                                                          # saddles under the side bearings
    car.append(plate(half_ring(RC, 270, 90) + [(0, HB), (-.034, HB), (-.054, HB - .009), (-.054, .009 - HB), (-.034, -HB), (0, -HB)], WB, C + X * s * XB, Y, Z, material='cast_iron', bevel=.0015))
BX = -.088; BY = (2.170, 2.121); BT, BB = .3288, .2365                                     # block for the power plant frame on the right side
blk = cut(box((BX, sum(BY) / 2, (BT + BB) / 2), (.044, .090, BT - BB), 'cast_iron', .005, 3), [vh(BX, BY[0], .0082), vh(BX, BY[1], .0121), box((BX - .012, sum(BY) / 2, .283), (.030, .024, .060), bevel=.004)])
car += [blk, box((-.053, 2.166, .310), (.040, .012, .034), 'cast_iron', .003, 2), box((-.058, 2.166, .256), (.030, .012, .034), 'cast_iron', .003, 2), box((-.055, 2.120, .282), (.036, .010, .070), 'cast_iron', .003, 2), box((-.088 if SMALL else -.092, 2.206, .290), (.030, .024, .060), 'cast_iron', .004, 2)]
q8 = [TAU * (k + .5) / 8 for k in range(8)]; face_ = lambda o: cut(o, [box(C + X * k * .1565 + V((0, -.030, 0)), (.1, .070, .30), bevel=.0001) for k in (1, -1)] if SMALL else [cyl(C + X * k * (.1240 if BOLTED else .1200), C + X * k * .16, .0670 if BOLTED else .0415, seg=64) for k in (1, -1)])      # room for the joints beside the round flanges
HI = .0935 if SMALL else .1110; part('dr_diff_carrier', face_(car[0]), *car[1:]); part('dr_diff_carrier_bolts', *[bolt((BL * math.cos(q), FY - .0118, DZ + BL * math.sin(q)), -Y, .008, .030, 'zinc_yellow') for q in q8])
part('dr_diff_sealant', face_(shell([(FY, DZ, fr - .0018, HI), (FY + .0006, DZ, fr - .0018, HI)], 96, 'gasket')))

# ================= aluminium housing with fins and arms
HF = FY + .0006; EX, EY, CUP = DIFF_MOUNTS; EZ = CUP - .0332; er = .0425
dome = [(HF, .128), (HF + .011, .128), (HF + .0125, .1265), (HF + .0135, .1170), (2.290, .1165), (2.318, .1135), (2.342, .1040), (2.360, .0880), (2.371, .0680), (2.377, .0420), (2.379, 0)]
inn = [(HF, .1110), (2.290, .1110), (2.314, .1080), (2.336, .0988), (2.353, .0835), (2.364, .0640), (2.370, .0400), (2.3715, 0)]; smooth_ = lambda P, i, n=3: P[:i] + [tuple((V((*P[k], 0)) * (1 + 2 * t) * (1 - t) ** 2 + V((*P[k + 1], 0)) * t * t * (3 - 2 * t) + ((V((*P[min(k + 1, len(P) - 1)], 0)) - V((*P[max(k - 1, i)], 0))) * t * (1 - t) ** 2 - (V((*P[min(k + 2, len(P) - 1)], 0)) - V((*P[k], 0))) * t * t * (1 - t)) / 2)[:2]) for k in range(i, len(P) - 1) for t in [j / n for j in range(n)]] + [P[-1]]
if SMALL:                                                                                  # rear cover of the small unit: round and smooth, 103 mm behind the axle line
    dome = [(HF, fr), (HF + .010, fr), (HF + .0115, fr - .0015), (HF + .0125, .0990), (2.290, .0985), (2.305, .0965), (2.326, .0850), (2.3445, .0650), (2.3595, .0400), (2.3660, .0200), (2.3680, 0)]
    inn = [(HF, HI), (2.290, HI), (2.303, .0912), (2.3225, .0800), (2.3400, .0610), (2.3542, .0375), (2.3605, .0190), (2.3625, 0)]
dome, inn = smooth_(dome, 4), smooth_(inn, 1); rdome = lambda y: float(np.interp(y, [d for d, r in dome], [r for d, r in dome]))
dr, fp = (V((.005, 0, DZ - .070)), V((-.034, 0, DZ - .025))) if SMALL else (V((.008, 0, DZ - .078)), V((-.044, 0, DZ - .020))); PE = {id(dr): 2.3510, id(fp): 2.3705} if SMALL else {id(dr): 2.3860, id(fp): 2.3860}                                 # drain and filler plugs on the rear face
al = [cut(lathe(dome + inn[::-1], (0, 0, DZ), Y, 96, 'cast_alu', closed=True), [cyl(C + X * s * (.055 if SMALL else .06), C + X * s * .125, .0355, seg=48) for s in (1, -1)] + [cyl(q + Y * 2.33, q + Y * 2.41, .0090, seg=28) for q in (dr, fp)])]
XI_ = .0985 if SMALL else .0960
for s in (1, -1): al.append(lathe([(d - DX, q) for d, q in [(XI_, .0270), (XI_, .0350), (.1000, .0368), (.1175, .0368), (.1185, .0358), (.1185, .0304), (.1075, .0304), (.1075, .0215), (.1010, .0215), (.1010, .0270)]], C, X * s, 56, 'cast_alu', closed=True))
XF, SF, YF, YB, HF_ = (-.0869, .0158, 2.250, 2.365, .100) if SMALL else (-.0935, .017, 2.258, 2.376, .118)      # first fin and spacing; where the fins begin and end
for i in range(12 if YEAR >= 1991 else 0):                                                 # the 1990 housing is smooth (photos of three cars), later ones have fins (photos of a 1991 and a 1992 car)
    x = XF + SF * i; ys = [y for y in np.linspace(YF, YB, 26) if rdome(y) > abs(x) + .003]; o = [(y, math.sqrt(rdome(y) ** 2 - x * x)) for y in ys]; yb = max(ys) + .0015; g = lambda y: min(1, (y - YF) / .045)
    f = [(y + .0078 * g(y) * (1 - h / HF_), h + .0085 * g(y) * h / HF_) for y, h in o]; f = [(ys[0], o[0][1] - .004)] + f + [(yb + .0080, 0)] + [(a, -b) for a, b in f[::-1]] + [(ys[0], -o[0][1] + .004)]
    b_ = [(y, h - .004) for y, h in o[1:] if h > .012]; f += [(a, -b) for a, b in b_] + b_[::-1]
    fin = plate(f, .0042, (x, 0, DZ), Y, Z, material='cast_alu', bevel=.0012); k = [cyl((q.x, 2.30, q.z), (q.x, 2.42, q.z), .0205 if q is dr else .0190, seg=28) for q in (dr, fp) if abs(q.x - x) < .023]; al.append(cut(fin, k) if k else fin)
for q, y0, r in ((dr, 2.3330 if SMALL else 2.334, .0195), (fp, 2.352, .0170)): pe = {2.3860: 2.3845}.get(PE[id(q)], PE[id(q)] - .0015); al.append(lathe([(y0, .0090), (y0, r + .001), (pe, r), (PE[id(q)], r - .0015), (PE[id(q)], .0090)], q, Y, 40, 'cast_alu', closed=True))
# the upright pad from the filler plug to the breather, the lug on the middle fin, square lower corners of the flange
def rear_small():
    """What stands on the round rear cover: the step of the right half, the pad under the breather, the square lower corners beside the joints, a boss for each lower bolt."""
    o_ = [(y, r) for y, r in dome if y > 2.292 and r > 0]; hu = .0048 if YEAR < 1991 else .0022; st = lathe([(y, r + hu) for y, r in o_] + [(2.3680 + hu, 0), (2.3660, 0)] + [(y - .0010, r - .0020) for y, r in o_[::-1]], (0, 0, DZ), Y, 96, 'cast_alu', closed=True); st = cut(st, [box((-.0725, 2.34, DZ - .002), (.121, .20, .116), bevel=.022, seg=5) if YEAR < 1991 else box((-.049, 2.34, DZ), (.090, .16, .120), bevel=.004)], 'DIFFERENCE' if YEAR < 1991 else 'INTERSECT')
    if YEAR < 1991:                                                                            # smooth cover: the left half bulges over the ring gear, the right one lies lower and carries two slotted screws (photos of a 1990 car)
        al.append(cut(st, [cyl(dr + Y * 2.33, dr + Y * 2.41, .0090, seg=28)]))
        for z in (.030, -.006): p = V((-.0800, float(np.interp(-math.hypot(.0745, z), [-r for y, r in dome], [y for y, r in dome])), DZ + z)); al.append(cyl(p - Y * .0085, p, .0098, 'cast_alu', 32, bevel=.0012)); al.append(cut(cyl(p - Y * .0060, p + Y * .0016, .0068, 'zinc', 32, bevel=.0004), box(p + Y * .0016, (.020, .0022, .0014))))
    al.append(box((-.040, 2.3215, DZ + .068), (.046, .034, .032), 'cast_alu', .005, 3))
    al.append(cut(plate(round_poly([(-.1065, -.012), (.1065, -.012), (.1065, -.082), (-.1065, -.082)], .003, 3), .0102, (0, HF + .0053, DZ), X, Z, material='cast_alu', bevel=.0012), cyl((0, HF - .02, DZ), (0, HF + .03, DZ), HI + .0005, seg=96)))
    ar = [(.0965 * math.sin(q), DZ + .0965 * math.cos(q)) for q in [math.radians(47 - 94 * k / 24) for k in range(25)]]                        # the beam runs on over the round body from arm to arm
    al.append(plate([(-.072, .3985), (.072, .3985)] + [(.072, ar[0][1])] + ar + [(-.072, ar[-1][1])], .0080, (0, 2.294, 0), X, Z, material='cast_alu', bevel=.001)); al.append(cut(box((0, 2.2900, .3965), (.144, .088, .0080), 'cast_alu', .0015, 2), cyl((0, 2.2, DZ), (0, 2.4, DZ), .0960, seg=96)))
def rear_big():
    yk = [y for y in np.linspace(2.270, 2.374, 22) if rdome(y) > .046]; zk_ = lambda y: math.sqrt(rdome(y) ** 2 - .044 ** 2)
    al.append(cut(plate([(y + .0062, zk_(y) + .0050) for y in yk] + [(2.3800, -.020), (2.3660, -.020)] + [(y, zk_(y) - .004) for y in yk[::-1] if zk_(y) > .004], .0150, (-.044, 0, DZ), Y, Z, material='cast_alu', bevel=.002), cyl(fp + Y * 2.33, fp + Y * 2.41, .0090, seg=28)))
    al.append(cyl((0, 2.300, DZ + .108), (0, 2.300, DZ + .132), .0085, 'cast_alu', 24, bevel=.002))
    sq_ = cut(plate(round_poly([(-.127, -.018), (.127, -.018), (.127, -.098), (.112, -.113), (-.112, -.113), (-.127, -.098)], .006, 4), .0108, (0, HF + .0056, DZ), X, Z, material='cast_alu', bevel=.0012), [cyl((0, HF - .02, DZ), (0, HF + .03, DZ), .1115, seg=96), box((0, HF, DZ + .0), (.40, .1, .036))]); al.append(sq_)
    for k in range(5): al.append(plate([(2.250, .003 - math.sqrt(.1165 ** 2 - (-.046 + .023 * k) ** 2)), (2.310, .004 - math.sqrt(.1140 ** 2 - (-.046 + .023 * k) ** 2)), (2.335, .004 - math.sqrt(.1060 ** 2 - (-.046 + .023 * k) ** 2)), (2.335, -.120), (2.315, -.127), (2.250, -.127)], .0045, (-.046 + .023 * k, 0, DZ), Y, Z, material='cast_alu', bevel=.0012))
rear_small() if SMALL else rear_big()
for q in q8: p = V((BL * math.cos(q), HF, DZ + BL * math.sin(q))); al.append(cyl(p + Y * .002, p + Y * .026, .0085, 'cast_alu', 24, bevel=.0015))
BZ = V((-.040, 2.3290, DZ + .0900)) if SMALL else V((-.044, 2.285, DZ + .1160)); al.append(lathe([(0, .0055), (0, .0085), (.010, .0080), (.010, .0055)], V((BZ.x, BZ.y, DZ + (.0800 if SMALL else .1060))), Z, 24, 'cast_alu', closed=True))
tp = lambda t: .4005 - .0105 * t * t; bt = lambda t: .3415 + .0095 * min(1, t * 7) - .0085 * max(0, (t - .72) / .28); XE = EX - .0375; X0 = .085 if SMALL else .100 if BOLTED else .108      # top and bottom line of the arms
if BOLTED:                                                                                 # the arms arch over the turning flanges of the half shafts
    b0, zt, ss = bt, (.3640 if SMALL else .3685), lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
    def bt(t): x = X0 + (XE - X0) * t; b = b0(max(0, (x - .108) / (XE - .108))); return b + max(0, zt - b) * ss(FACE - .030, FACE - .0155, x) * (1 - ss(FACE + .028, FACE + .060, x))
NK = 40 if BOLTED else 16
for s in (1, -1):
    al.append(lathe([(-.026, .0352), (-.026, er - .001), (-.025, er), (-.019, er), (-.018, er - .003), (.018, er - .003), (.019, er), (.025, er), (.026, er - .001), (.026, .0352)], (s * EX, EY, EZ), Z, 64, 'cast_alu', closed=True))
    def bar(zf, w0, w1, x0):
        S = []
        for k in range(NK + 1):
            t = k / NK; x = x0 + (XE - x0) * t; z = zf(t); w = (w0 + (w1 - w0) * math.sqrt(t)) / 2; h = .004; b = .002; yc = 2.290 + (EY - 2.290) * t
            S.append([V((s * x, yc + a, z + c)) for a, c in ((-w + b, -h), (w - b, -h), (w, -h + b), (w, h - b), (w - b, h), (-w + b, h), (-w, h - b), (-w, -h + b))])
        return loft(S, 'cast_alu')
    al += [bar(lambda t: tp(t) - .004, .088, .056, .066), bar(lambda t: bt(t) + .004, .066, .054, X0)]
    web = [(.066 + (XE - .066) * k / 16, tp(k / 16) - .003) for k in range(17)] + [(XE - (XE - X0) * k / NK, bt(1 - k / NK) + .003) for k in range(NK + 1)]
    a_ = V((XE - .066, EY - 2.290, 0)).normalized(); al.append(plate(web, .0075, (0, 2.290 - .066 * a_.y / a_.x + .004, 0), V((s * a_.x, a_.y, 0)), Z, material='cast_alu', bevel=.001))
    for x in (.124, .166, .204): t = (x - .066) / (XE - .066); lo, hi = bt((x - X0) / (XE - X0)), tp(t); al.append(box((s * x, 2.290 + (EY - 2.290) * t, (lo + hi) / 2), (.0055, .054 - .08 * (x - .124), hi - lo - .006), 'cast_alu', .0012, 2))
al[0] = face_(al[0]); part('dr_diff_housing', *al)
for q, name, mg in ((dr, 'dr_diff_drain_plug', 1), (fp, 'dr_diff_fill_plug', 0)):
    p = V((q.x, PE[id(q)], q.z)); o = [ring(p + Y * .0009, Y, .0142, .0092, .0018, 'mach_alu', 32), bolt(p + Y * .0018, Y, .0178, 0, 'zinc', False), cyl(p - Y * .016, p + Y * .003, .0088, 'zinc', 28, bevel=.0008)]
    if SMALL: m = 'zinc_yellow' if q is fp else 'zinc'; o = [o[0], cyl(p + Y * .0018, p + Y * .0040, .0166, m, 40, bevel=.0006), bolt(p + Y * .0038, Y, .0150, 0, m, False), cyl(p - Y * .016, p + Y * .003, .0088, m, 28, bevel=.0008)]      # flanged heads, the filler yellow
    part(name, *o, *([cyl(p - Y * .0215, p - Y * .0155, .0050, 'steel_dark', 20, bevel=.0006)] if mg else []))
bz = BZ; part('dr_diff_breather', cyl(bz - Z * .008, bz + Z * .003, .0054, 'brass', 20), bolt(bz, Z, .0075, 0, 'brass', False), cyl(bz + Z * .004, bz + Z * .012, .0042, 'steel', 20), lathe([(.010, 0), (.010, .0066), (.019, .0070), (.021, .0055), (.0215, 0)], bz, Z, 24, 'steel'))
part('dr_diff_baffle', sheet([[(-.052 + .044 * j / 3, 2.268 + .036 * i / 3, DZ + math.sqrt((HI - .0002) ** 2 - (-.052 + .044 * j / 3) ** 2) - (.0012 if j == 0 else .009)) for j in range(4)] for i in range(4)], .0012, 'steel', subdiv=1), bolt((-.040, 2.286, DZ + HI - .0185), -Z, .006, .013, 'zinc', False))
for tag, s in (('l', 1), ('r', -1)): part(f'dr_output_seal_{tag}', lip_seal(C + X * s * (.1130 - DX), -X * s, .0304, .0176, .010))
# ---------- rubber mounts in the arms' eyes and what holds them to the rear subframe (its studs belong to the subframe)
for tag, s in (('l', 1), ('r', -1)):
    p = V((s * EX, EY, EZ)); part(f'dr_diff_mount_sleeve_{tag}', lathe([(-.031, .0070), (-.031, .0128), (.0332, .0128), (.0332, .0070)], p, Z, 32, 'steel', closed=True), ring(p, Z, .0352, .0338, .050, 'steel_dark', 56, .0004))
    rub = lathe([(-.024, .0128), (-.024, .0180), (-.019, .0260), (-.022, .0338), (.024, .0338), (.0262, .0345), (.0262, .0415), (.0300, .0415), (.0310, .0405), (.0310, .0300), (.0265, .0270), (.0240, .0200), (.0280, .0128)], p, Z, 64, 'rubber', closed=True)
    vo = lambda f: half_ring(.0165, f - 38, f + 38, 8) + half_ring(.0300, f + 38, f - 38, 8); rub = cut(rub, [plate(vo(f), .10, p, X, Y, bevel=.0001) for f in (90, 270)])
    part(f'dr_diff_mount_{tag}', rub, *[cyl(p + V((.0355 * math.cos(q), .0355 * math.sin(q), .030)), p + V((.0355 * math.cos(q), .0355 * math.sin(q), .0332)), .0030, 'rubber', 12, bevel=.0008) for q in [TAU * k / 14 for k in range(14)]])
    st2 = [(-.020, -.046), (.020, -.046)]; ol = round_poly([(-.040, -.012), (-.028, -.060), (.028, -.060), (.040, -.012), (.034, .036), (-.034, .036)], .014, 5)
    part(f'dr_diff_mount_stopper_{tag}', plate(ol, .0036, p - Z * .0328, X, Y, [(0, 0, .0066)] + [(a, b, .0044) for a, b in st2], 'steel_dark', .0008), ring(p - Z * .0285, Z, .0330, .0150, .0050, 'rubber', 48, .0012), *[lathe([(-.0312, .0043), (-.0312, .0066), (.0332, .0066), (.0332, .0043)], p + V((a, b, 0)), Z, 20, 'steel_dark', closed=True) for a, b in st2])
    N = [cyl(p - Z * .0346, p - Z * .0372, .0145, 'zinc_yellow', 32, bevel=.0005), nut(p - Z * .0372, -Z, .012)]
    for a, b in st2: q = p + V((a, b, 0)); N += [cyl(q - Z * .0346, q - Z * .0365, .0092, 'zinc_yellow', 24, bevel=.0004), nut(q - Z * .0365, -Z, .008)]
    part(f'dr_diff_mount_nuts_{tag}', *N)

# ================= power plant frame: an aluminium channel, open to the car's left. Outline and holes read off a square side photo (px, py)
KY = .00142; py_ = lambda px: float(np.interp(px, [400, 533, 1187, 1355, 1393, 1430], [2.151, 1.971, 1.088, .849, .796, .742]))      # tied to the lever, the front bolts and the differential's bolts (front bolts from two square side photos)
Y0, Y1 = .776, 2.195; PF = (.796, .849); BR = 1.026                                        # ends; bolts through the lugs of the gearbox; bracket
yy = np.linspace(Y0, Y1, 100); sm = lambda ys, zs: np.convolve(np.pad(np.interp(yy, ys, zs), 3, 'edge'), np.ones(7) / 7, 'valid')
zl = sm([.776, .90, .98, 1.07, 1.18, 1.55, 1.80, 1.95, 2.06, 2.195], [.2485, .2485, .2425, .2385, .224, .194, .179, .179, .198, .198]); zh = sm([.776, .90, .96, 1.18, 1.55, 1.80, 1.95, 2.06, 2.195], [.401, .401, .388, .369, .342, .319, .319, .3348, .3348])
zlo = lambda y: float(np.interp(y, yy, zl)); zhi = lambda y: float(np.interp(y, yy, zh)); XO, XI, TH, RR = -.124, -.064, .006, .012
PT = [(450, 337), (700, 338), (850, 329), (950, 323), (1050, 323), (1150, 327), (1250, 328), (1290, 320), (1420, 316)]; PB = [(450, 442), (750, 441), (950, 436), (1150, 431), (1250, 427), (1420, 425)]
def im(px, py): t, b = [float(np.interp(px, [a for a, _ in q], [b for _, b in q])) for q in (PT, PB)]; y = py_(px); return (y, zlo(y) + (b - py) / (b - t) * (zhi(y) - zlo(y)))
def flange(up):
    S = []; sg_ = -1 if up else 1
    for y, z in zip(yy, zh if up else zl):
        e = min(1, max(0, min(y - Y0, Y1 - y) / .014)); xi = XI - .014 * (1 - math.sqrt(1 - (1 - e) ** 2))
        P = [(XO, RR + .001)] + [(XO + RR - RR * math.cos(q), RR - RR * math.sin(q)) for q in [math.radians(18 * k) for k in range(6)]] + [(xi - .001, 0), (xi, .001), (xi, TH - .001), (xi - .001, TH)]
        P += [(XO + RR - (RR - TH) * math.cos(q), RR - (RR - TH) * math.sin(q)) for q in [math.radians(90 - 18 * k) for k in range(6)]] + [(XO + TH, RR + .001)]; S.append([V((x, y, z + sg_ * d)) for x, d in P])
    return loft(S, 'mach_alu')
ff = [im(*q) for q in ((1400, 337), (1331, 337), (1322, 341), (1315, 349), (1312, 360), (1314, 371), (1322, 379), (1333, 385), (1340, 393), (1345, 406), (1400, 408))]; ff[0] = (Y0, ff[1][1]); ff[-1] = (Y0, ff[-2][1])
rc = (zlo(2.09) + zhi(2.09)) / 2; re_ = [(2.090 - .046 * math.cos(q), rc + .046 * math.sin(q)) for q in [math.radians(-90 + 180 * k / 16) for k in range(17)]]
ol = [(Y0, zlo(Y0) + RR)] + [(y, zlo(y) + RR) for y in yy[1:-1]] + [(Y1, zlo(Y1) + RR), (Y1, re_[0][1])] + re_ + [(Y1, re_[-1][1]), (Y1, zhi(Y1) - RR)] + [(y, zhi(y) - RR) for y in yy[1:-1][::-1]] + [(Y0, zhi(Y0) - RR)] + ff
HO = [([(669, 420), (674, 355), (722, 355), (757, 420)], [10, 26, 9, 12]), ([(750, 350), (833, 350), (803, 421), (780, 421)], [8, 8, 12, 12]), ([(828, 420), (857, 353), (883, 353), (913, 420)], [10, 14, 14, 10]), ([(907, 344), (990, 344), (964, 413), (936, 413)], [8, 8, 13, 13]),
      ([(987, 415), (1015, 346), (1042, 346), (1071, 415)], [10, 14, 14, 10]), ([(1069, 344), (1145, 344), (1121, 409), (1096, 409)], [8, 8, 13, 13]), ([(1145, 412), (1172, 347), (1202, 347), (1230, 412)], [10, 14, 14, 10]), ([(1229, 347), (1280, 347), (1297, 392), (1272, 412), (1252, 412)], [8, 10, 12, 10, 10])]
hol = [(*im(533, 393), .0378), (*im(621, 392), .0345), (*im(1317, 406), .0195)] + [round_poly([im(*q) for q in pts], [k * KY for k in r], 6) for pts, r in HO]
hol += [(*im(*q), .0040) for q in ((757, 401), (823, 393), (917, 394), (980, 396), (1081, 397), (1134, 397), (1235, 389), (545, 348), (634, 358), (1372, 327))]
ol = [p for p, q in zip(ol, ol[1:] + ol[:1]) if math.dist(p, q) > 1e-5]; circ = lambda h: h if hasattr(h[0], '__len__') else [(h[0] + h[2] * math.cos(TAU * k / 32), h[1] + h[2] * math.sin(TAU * k / 32)) for k in range(32)]
web = cut(plate(ol, TH, (XO + TH / 2, 0, 0), Y, Z, (), 'mach_alu', .0006), [plate(circ(h), .03, (XO + TH / 2, 0, 0), Y, Z, (), 'mach_alu', .0001) for h in hol]); fu, fd = flange(True), flange(False); zb = zlo(BY[1])
fu = cut(fu, [vh(BX, y, .0098) for y in BY + PF]); fd = cut(fd, [vh(BX, BY[0], .0076), vh(BX, BY[1], .0126), vh(BX, BR, .0056)] + [vh(BX, y, .0076) for y in PF]); part('dr_ppf', web, fu, fd)
def bush(y): return lathe([(-TH - .0020, .0068), (-TH - .0020, .0096), (0, .0097), (.0002, .0125), (.0065, .0125), (.0075, .0115), (.0075, .0068)], (BX, y, zhi(y)), Z, 32, 'steel', closed=True)
part('dr_ppf_nuts_rear', *[bush(y) for y in BY]); part('dr_ppf_nuts_front', *[bush(y) for y in PF])
part('dr_ppf_sleeve', lathe([(BB + .040, .0088), (BB + .040, .0120), (zhi(BY[1]) - TH - .0021, .0120), (zhi(BY[1]) - TH - .0021, .0088)], (BX, BY[1], 0), Z, 32, 'steel_polished', closed=True))
ym = sum(BY) / 2; sp = [box((BX, ym, BB - .006), (.042, .088, .0120), 'cast_alu', .003, 2), box((BX, ym, zb + TH + .005), (.040, .086, .010), 'cast_alu', .003, 2)] + [cyl((BX, y, zb + TH + .001), (BX, y, BB - .001), .0155, 'cast_alu', 32, bevel=.001) for y in BY] + [box((BX, ym, (zb + TH + BB) / 2), (.010, .060, BB - zb - TH - .004), 'cast_alu', .002, 2)]
sp.append(box((BX + .028, ym, BB - .006), (.026, .030, .0116), 'cast_alu', .003, 2)); part('dr_ppf_diff_spacer', cut(union(sp[0], sp[1:]), [vh(BX, BY[0], .0082), vh(BX, BY[1], .0116)]), bolt((BX + .031, ym, BB - .012), -Z, .010, .030, 'zinc_yellow'))
part('dr_ppf_locating_spacer', lathe([(zb - .0045, .0088), (zb - .0045, .0190), (zb - .0035, .0200), (zb - .0002, .0200), (zb - .0002, .0125), (zb + TH, .0123), (zb + .016, .0113), (zb + .016, .0088)], (BX, BY[1], 0), Z, 40, 'steel', closed=True))
part('dr_ppf_reamer_bolt', bolt((BX, BY[1], zb - .0046), -Z, .014, zhi(BY[1]) - zb + .012, 'zinc_yellow'), cyl((BX, BY[1], zb - .0040), (BX, BY[1], zhi(BY[1]) - .012), .0086, 'steel_polished', 28, bevel=.001))
wash = lambda y: ring((BX, y, zlo(y) - .0013), Z, .0150, .0073, .0025, 'zinc_yellow', 36)
part('dr_ppf_bolt_rear', bolt((BX, BY[0], zb - .0026), -Z, .014, zhi(BY[0]) - zb + .010, 'zinc_yellow'), wash(BY[0])); part('dr_ppf_bolts_front', *[o for y in PF for o in (bolt((BX, y, zlo(y) - .0026), -Z, .014, zhi(y) - zlo(y) + .010, 'zinc_yellow'), wash(y))])
zk = zlo(BR) + TH; br = plate([(BR - .017, -.106), (BR + .019, -.106), (BR + .019, -.050), (BR + .027, .030), (BR - .001, .034), (BR - .019, -.050)], .004, (0, 0, zk + .002), Y, X, [(BR, BX, .0056), (BR + .005, -.034, .0056), (BR + .011, .016, .0056)], 'steel', .0006)
part('dr_ppf_bracket', br, box((-.052, BR - .0165, zk + .010), (.030, .004, .020), 'steel', .0012, 2)); print('bracket top z', round(zk + .004, 4), 'front lugs z', [(round(zlo(y) + TH, 4), round(zhi(y) - TH - .002, 4)) for y in PF])
part('dr_ppf_bracket_bolts', bolt((BX, BR, zlo(BR)), -Z, .010, .018, 'zinc_yellow'), nut((BX, BR, zk + .004), Z, .010), bolt((-.034, BR + .005, zk), -Z, .010, .026, 'zinc_yellow'), bolt((.016, BR + .011, zk), -Z, .010, .026, 'zinc_yellow'))

# ================= half shafts (the left one; the right one is its mirror image)
XC = R_SHAFT_SHOULDER - .040; IC, OC = V((FACE + .036 if BOLTED else .160, A, DZ)), V((XC, A, HZ)); H = (OC - IC).normalized(); SL = (OC - IC).length; O0 = V((0, A, HZ)); ci = V((0, A, DZ)); NUT = R_HUB_NUT[0]
def groove(rc, rg, base, inner):
    """Radius of a wall with six ball grooves: ball circle rc, groove radius rg."""
    def f(t):
        q = abs((t * 6 / TAU + .5) % 1 - .5) * TAU / 6; s = rc * math.sin(q)
        if s >= rg: return base
        r = rc * math.cos(q) + (-1 if inner else 1) * math.sqrt(rg * rg - s * s); return min(base, r) if inner else max(base, r)
    return f
gi = groove(.0268, .0086, .0338, False)
def solid_housing(): part('dr_inner_housing_l', lathe([(.1293, .04025), (.1302, .0408), (.1792, .0409), (.1796, .0405), (.1600, .0405)], ci, X, 72, JOINT, closed=True), polar([(.1240, .0165), (.1240, .0300), (.1265, .0380), (.1290, .0402), (.1600, .0405), (.1900, .0405), (.1905, .0390), (.1935, .0390), (.1940, .0405), (.1975, .0405), (.1985, .0395), (.1985, .0375), (.1945, .0375), (.1940, .0383), (.1920, .0383), (.1915, gi), (.1310, gi), (.1290, .0300), (.1285, .0165)], ci, X, 144, 'steel', True, Y),
     lathe([(.0372, 0), (.0372, .0140), (.0960, .0145), (.0975, .0176), (.1200, .0176), (.1215, .0210), (.1245, .0240), (.1290, .0240), (.1290, 0)], ci, X, 48, 'steel'),
     polar([(.0092, .0118), (.0102, spline(.0137, 28, .0009)), (.0122, spline(.0137, 28, .0009)), (.0122, .0116), (.0142, .0116), (.0142, spline(.0137, 28, .0009)), (.0368, spline(.0137, 28, .0009)), (.0376, .0124)], ci, X, 168, 'steel', u=Y))
def ears(base, tip, rb, re, low=0.):
    """Outline of a flange with four ears: bolts on the radius rb, ears round them with the radius re; low = lower waves between the ears."""
    def f(t):
        q = abs((t * 4 / TAU + .5) % 1 - .5) * TAU / 4; k = (1 + math.cos(4 * q)) / 2; e = rb * math.sin(q)
        return max(base + (tip - base) * k ** 1.5 + low * (1 - k) ** 3, rb * math.cos(q) + math.sqrt(re * re - e * e) if e < re else 0)
    return f
def bolted_housing():
    """Joint housing with a flange, output shaft with its flange, four bolts with nuts between them."""
    F = FACE; rb = .050 if SMALL else .055; be = .0995 if SMALL else .1185; q4_ = [yz(TAU * k / 4) for k in range(4)]; e1, e2 = (ears(.0440, rb + .0095, rb, .0100), lambda t: rb + .0050 + .0045 * math.cos(8 * t)) if SMALL else (ears(.0440, rb + .0095, rb, .0100), ears(.0465, rb + .0095, rb, .0100, .0045))
    lo = lambda f: (lambda t: f(t) - .0008); holes = lambda: [cyl(ci + X * (F - .02) + e * rb, ci + X * (F + .02) + e * rb, .0052, seg=20) for e in q4_]; j = lambda d: F + .036 + d
    cup = polar([(F, .0374), (F, lo(e1)), (F + .0008, e1), (F + .0072, e1), (F + .0080, lo(e1)), (F + .0082, .0408 if SMALL else .0425), (F + .0110, .0405), (j(.0300), .0405), (j(.0305), .0390), (j(.0335), .0390), (j(.0340), .0405), (j(.0375), .0405), (j(.0385), .0395), (j(.0385), .0375), (j(.0345), .0375), (j(.0340), .0383), (j(.0320), .0383), (j(.0315), gi), (F + .0032, gi), (F + .0030, .0374)], ci, X, 144, 'black_paint', True, Y)
    part('dr_inner_housing_l', cut(cup, holes()), lathe([(F + .0006, 0), (F + .0006, .0370), (F + .0028, .0370), (F + .0028, .0330), (F + .0018, .0320), (F + .0018, 0)], ci, X, 72, 'zinc'))
    fl = polar([(F - .0085, .0205), (F - .0085, lo(e2)), (F - .0077, e2), (F - .0010, e2), (F - .0002, lo(e2)), (F - .0002, .0395), (F - .0020, .0390), (F - .0020, .0040), (F - .0055, .0030)], ci, X, 144, 'steel_dark', u=Y); sx = .0014 if SMALL else 0.; ie = .0372 - 2 * sx
    part('dr_output_flange_l', cut(fl, holes()), lathe([(ie, 0), (ie, .0140), (be - .0225, .0145), (be - .0210, .0176), (be + .0015, .0176), (be + .0030, .0210), (F - .0110, .0225), (F - .0080, .0260), (F - .0080, 0)], ci, X, 48, 'steel_dark'),
         polar([(.0092 - sx, .0118), (.0102 - sx, spline(.0137, 28, .0009)), (.0122 - sx, spline(.0137, 28, .0009)), (.0122 - sx, .0116), (.0142 - sx, .0116), (.0142 - sx, spline(.0137, 28, .0009)), (ie - .0004, spline(.0137, 28, .0009)), (ie + .0004, .0124)], ci, X, 168, 'steel_dark', u=Y))
    part('dr_shaft_bolts_l', *[o for e in q4_ for p in (ci + e * rb,) for o in (cut(cyl(p + X * (F - .0140), p + X * (F - .0085), .0088, 'steel_dark', 28, bevel=.0008), cyl(p + X * (F - .0145), p + X * (F - .0133), .0045, seg=16)), cyl(p + X * (F - .0095), p + X * (F + .0225), .0050, 'steel_dark', 20, bevel=.0008))])
    part('dr_shaft_nuts_l', *[o for e in q4_ for p in (ci + e * rb,) for o in (ring(p + X * (F + .0096), X, .0088, .0052, .0026, 'zinc', 28, .0003), cut(nut(p + X * (F + .0110), X, .010, 'zinc'), cyl(p + X * F, p + X * (F + .04), .0050, seg=20)))])
bolted_housing() if BOLTED else solid_housing()
part('dr_stub_clip_l', tube([ci + X * (.0118 if SMALL else .0132) + yz(math.radians(20 + 8 * k)) * .0134 for k in range(41)], .0009, 'steel', 8))
def snap(c, ax, r, w, t, gap):
    a, u, v = _fr(ax); S = []
    for k in range(49): q = math.radians(gap / 2 + (360 - gap) * k / 48); e = u * math.cos(q) + v * math.sin(q); S.append([c + e * (r + i * t / 2) + a * j * w / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return loft(S, 'steel_dark')
part('dr_inner_retaining_ring_l', snap(ci + X * .1930, X, .0367, .0017, .0032, 24))
def race(c, ax): g = lambda r: groove(.0268, .0087, r, True); s = spline(.0131, 26, .0009, True); return polar([(-.0100, .0185), (-.0096, g(.0200)), (-.0050, g(.0226)), (0, g(.0236)), (.0050, g(.0226)), (.0096, g(.0200)), (.0100, .0185), (.0100, s), (-.0100, s)], c, ax, 156, 'steel_polished', True, Y)
def balls(c, ax): w = V(ax).normalized().cross(Y).normalized(); return [sphere(c + (Y * math.cos(TAU * k / 6) + w * math.sin(TAU * k / 6)) * .0268, .0084) for k in range(6)]
def cage(c, ax, ro=.0334, ri=.0268, h=.0145):
    d = [-h + 2 * h * k / 9 for k in range(10)]; o = lathe([(q, math.sqrt(ro ** 2 - q * q)) for q in d] + [(q, math.sqrt(ri ** 2 - q * q)) for q in d[::-1]], c, ax, 72, 'steel', closed=True); a = V(ax).normalized(); w = a.cross(Y).normalized(); win = round_poly([(-.0084, -.0098), (.0084, -.0098), (.0084, .0098), (-.0084, .0098)], .0045, 4)
    return cut(o, [plate(win, .016, c + e * .030, a, a.cross(e), bevel=.0001) for e in [Y * math.cos(TAU * k / 6) + w * math.sin(TAU * k / 6) for k in range(6)]])
part('dr_inner_race_l', race(IC, H)); part('dr_inner_balls_l', *balls(IC, H)); part('dr_inner_cage_l', cage(IC, H)); part('dr_inner_snap_ring_l', snap(IC - H * .0112, H, .0126, .0016, .0036, 40)); s26 = spline(.0129, 26, .0009)
part('dr_halfshaft_l', polar([(-.0165, .0105), (-.0155, s26), (.0150, s26), (.0160, .0122)], IC, H, 156, 'steel', u=Y), polar([(SL - .0160, .0122), (SL - .0150, s26), (SL + .0135, s26), (SL + .0145, .0105)], IC, H, 156, 'steel', u=Y),
     lathe([(.0155, 0), (.0155, .0118), (.0180, .0128), (.040, .0130), *[(d - (.0160 if BOLTED and not SMALL else 0.), r) for d, r in ((.066, .0130), (.068, .0140), (.071, .0140), (.073, .0128), (.080, .0128), (.082, .0140), (.085, .0140), (.090, .0124))], (SL - .098, .0124), (SL - .093, .0140), (SL - .090, .0140), (SL - .088, .0128), (SL - .081, .0128), (SL - .079, .0140), (SL - .076, .0140), (SL - .070, .0130), (SL - .018, .0128), (SL - .0155, .0118), (SL - .0155, 0)], IC, H, 48, 'black_paint'))
xo = lambda d: XC + d; go = lambda d: groove(.0268 * math.cos(d / .055), .0086, math.sqrt(.0338 ** 2 - min(abs(d), .020) ** 2), False); s28 = spline(.0130, 28, .0009)
part('dr_outer_housing_l', polar([(xo(a), b) for a, b in ((-.0180, .0400), (-.0170, .0418), (-.0080, .0418), (-.0070, .0428), (.0120, .0432), (.0190, .0432), (.0200, .0450), (.0312, .0450), (.0325, .0400), (.0360, .0310), (.0385, .0285), (.0398, .0283), (.0400, .0180), (.0300, .0120), (.0270, .0190), (.0235, .0240))] + [(xo(d), go(d)) for d in (.0185, .0140, .0090, .0040, -.0010, -.0060, -.0110, -.0150)], O0, X, 144, 'steel_dark', True, Y),
     lathe([(xo(.0295), 0), (xo(.0295), .0118), (xo(.0396), .0178), (xo(.0398), .0190), (xo(.0402), .0140), (xo(.0425), .0127), (xo(.0425), 0)], O0, X, 48, 'steel'), polar([(xo(.0420), .0110), (xo(.0430), s28), (NUT - .0060, s28), (NUT - .0050, .0115)], O0, X, 168, 'steel', u=Y),
     cut(lathe([(NUT - .0060, 0), (NUT - .0060, .0106)] + [(NUT - .0045 + .00075 * k, .0110 if k % 2 else .0102) for k in range(36)] + [(NUT + .0235, .0095), (NUT + .0245, .0085), (NUT + .0245, 0)], O0, X, 36, 'steel'), box((NUT + .016, A, HZ + .0110), (.020, .0045, .0050), bevel=.0008)))
part('dr_outer_race_l', race(OC, H)); part('dr_outer_balls_l', *balls(OC, H)); part('dr_outer_cage_l', cage(OC, H)); part('dr_outer_snap_ring_l', snap(OC + H * .0112, H, .0125, .0016, .0032, 40))
BI = .0160 if BOLTED and not SMALL else 0.          # 1994, 1995: joint stands 15.5 mm further out, the boot ends before the nuts of the differential's mounts as in 1996
def boot(d0, d1, R, r, folds, sk):
    """Bellows on the shaft's axis: big collar R at d0, small collar r at d1."""
    t = .0019; s = 1 if d1 > d0 else -1; n = folds * 10; f0, f1 = d0 + s * .014, d1 - s * .013; out = [(d0, R + .0002), (d0, R + .0022), (d0 + s * .0015, R + .0030), (d0 + s * .003, R + .0014), (d0 + s * .0095, R + .0014), (d0 + s * .011, R + .0032), (d0 + s * .0125, R + .0028)]
    for k in range(n + 1): u = k / n; w = math.cos(TAU * folds * u); w = math.copysign(abs(w) ** .8, w); out.append((f0 + (f1 - f0) * u, R + .0016 + (r + .0060 - R) * u ** sk + .0060 * (1 - .45 * u) * (w - .55)))
    out += [(d1 - s * .0115, r + .0036), (d1 - s * .010, r + .0020), (d1 - s * .0035, r + .0020), (d1 - s * .002, r + .0034), (d1, r + .0030), (d1, r + .0002)]
    return lathe(out + [(d, max(q - t, r + .0002)) for d, q in out[6:-5]][::-1] + [(d0 + s * .0125, R + .0002)], IC, H, 48, 'rubber', closed=True)
def band(d, r, w, ang):
    a, u, v = _fr(H); c = IC + H * d; q = math.radians(ang); e = u * math.cos(q) + v * math.sin(q); f = a.cross(e); M = Matrix((a, f, e)).transposed()
    return join([ring(c, a, r + .0008, r, w, 'steel', 64, .0002), box(c + e * (r + .0014) + f * .004, (w * .86, .016, .0010), 'steel', .0003, 1, rot=M), box(c + e * (r + .0020) - f * .002, (w * 1.35, .0045, .0024), 'steel', .0005, 1, rot=M)])
part('dr_boot_inner_l', boot(.0225, .0800 - BI, .0405, .0128, 3 if BI else 4, .75 if BI else 1.1)); part('dr_boot_outer_l', boot(SL - .0078, SL - .0880, .0418, .0128, 4, .95))
part('dr_boot_band_inner_big_l', band(.0288, .0419, .0062, 60)); part('dr_boot_band_inner_small_l', band(.0732 - BI, .0148, .0058, 200)); part('dr_boot_band_outer_big_l', band(SL - .0141, .0432, .0062, 120)); part('dr_boot_band_outer_small_l', band(SL - .0812, .0148, .0058, 300))
part('dr_axle_nut_l', cut(nut(O0 + X * (NUT + .003), X, .0208, 'steel_dark'), cyl((NUT - .02, A, HZ), (NUT + .05, A, HZ), .0109, seg=36)), lathe([(NUT, .0111), (NUT, .0190), (NUT + .0025, .0190), (NUT + .0035, .0178), (NUT + .0035, .0111)], O0, X, 44, 'steel_dark', closed=True), lathe([(NUT + .0185, .0109), (NUT + .0185, .0145), (NUT + .0212, .0138), (NUT + .0224, .0128), (NUT + .0224, .0109)], O0, X, 40, 'steel_dark', closed=True), box((NUT + .0200, A, HZ + .0108), (.0050, .0036, .0040), 'steel_dark', .0008, 2))
for h, *g in (('dr_ring_gear', 'dr_ring_gear_bolts'), ('dr_diff_case', 'dr_spider_shaft_pin', 'dr_ring_gear_bolts'), ('dr_spider_shaft', 'dr_spider_shaft_pin'), ('dr_diff_carrier', 'dr_diff_carrier_bolts', 'dr_pinion_seal', 'dr_ppf_nuts_rear'), ('dr_diff_housing', 'dr_diff_carrier_bolts', 'dr_diff_drain_plug', 'dr_diff_fill_plug', 'dr_diff_breather', 'dr_diff_baffle', 'dr_output_seal_l', 'dr_output_seal_r'),
              *[(f'dr_bearing_cap_{t}', f'dr_bearing_cap_bolts_{t}', f'dr_adjuster_lock_{t}', f'dr_side_adjuster_{t}') for t in 'lr'], *[(f'dr_side_adjuster_{t}', f'dr_adjuster_lock_{t}') for t in 'lr'], ('dr_diff_carrier', 'dr_bearing_cap_bolts_l', 'dr_bearing_cap_bolts_r', 'dr_side_adjuster_l', 'dr_side_adjuster_r'), ('dr_propshaft_nuts', 'dr_propshaft_bolts'), ('dr_ppf', 'dr_ppf_nuts_rear', 'dr_ppf_nuts_front', 'dr_ppf_locating_spacer'),
              ('dr_ppf_bracket', 'dr_ppf_bracket_bolts'), ('dr_ppf_diff_spacer', 'dr_ppf_sleeve', 'dr_ppf_locating_spacer'), *[(f'dr_diff_mount_{t}', f'dr_diff_mount_sleeve_{t}', f'dr_diff_mount_stopper_{t}', ) for t in 'lr'], *[(f'dr_diff_mount_stopper_{t}', f'dr_diff_mount_nuts_{t}') for t in 'lr'], ('dr_pinion', 'dr_pinion_nut'),
              ('dr_ujoint_cross_f', 'dr_ujoint_needles_f', 'dr_ujoint_seals_f'), ('dr_ujoint_cross_r', 'dr_ujoint_needles_r', 'dr_ujoint_seals_r'), ('dr_slip_yoke', 'dr_ujoint_caps_f'), ('dr_flange_yoke', 'dr_ujoint_caps_r', 'dr_propshaft_bolts'), ('dr_propshaft', 'dr_ujoint_caps_f', 'dr_ujoint_caps_r'), ('dr_companion_flange', 'dr_propshaft_bolts'),
              *[(f'dr_spider_washer_{t}', f'dr_spider_gear_{t}') for t in 'fb'], *[(f'dr_side_gear_washer_{t}', f'dr_side_gear_{t}') for t in 'lr'], ('dr_crush_sleeve', 'dr_pinion'), ('dr_diff_carrier', 'dr_ppf'), ('dr_pinion_shim', 'dr_pinion_bearing_rear'), ('dr_diff_sealant', 'dr_diff_carrier_bolts'), ('dr_ppf_bracket', 'dr_ppf'), ('dr_ppf', 'dr_ppf_bracket_bolts'), ('dr_pinion_oil_slinger', 'dr_pinion'),
              ('dr_halfshaft_l', 'dr_inner_snap_ring_l', 'dr_outer_snap_ring_l'), ('dr_inner_race_l', 'dr_inner_snap_ring_l'), ('dr_outer_race_l', 'dr_outer_snap_ring_l'), *([('dr_inner_housing_l', 'dr_inner_retaining_ring_l', 'dr_shaft_bolts_l'), ('dr_output_flange_l', 'dr_stub_clip_l', 'dr_shaft_bolts_l'), ('dr_shaft_nuts_l', 'dr_shaft_bolts_l')] if BOLTED else [('dr_inner_housing_l', 'dr_inner_retaining_ring_l', 'dr_stub_clip_l')]), ('dr_boot_inner_l', 'dr_inner_housing_l', 'dr_boot_band_inner_big_l', 'dr_boot_band_inner_small_l', 'dr_halfshaft_l'), ('dr_boot_outer_l', 'dr_outer_housing_l', 'dr_boot_band_outer_big_l', 'dr_boot_band_outer_small_l', 'dr_halfshaft_l'), ('dr_outer_housing_l', 'dr_axle_nut_l')): carve(h, *g)
clean('dr_ujoint_cross_f', 'dr_ujoint_cross_r', 'dr_inner_housing_l', 'dr_halfshaft_l', 'dr_slip_yoke')
SLIM.update(dr_diff_housing=.6, dr_pinion=.6, dr_diff_carrier=.75); flush()
for k in [k for k in PARTS if k.endswith('_l') and k.startswith(('dr_inner_', 'dr_stub_', 'dr_halfshaft', 'dr_outer_', 'dr_boot_', 'dr_axle_', 'dr_output_flange', 'dr_shaft_'))]: part(k[:-2] + '_r', mirror(PARTS[k], 'tmp_mirror'), raw=True)
flush()
if YEAR < 1996: f90 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'driveline_1990.py'); exec(compile(open(f90).read(), f90, 'exec'))          # limited slip units, options
if YEAR >= 1999: f99 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'driveline_1999.py'); exec(compile(open(f99).read(), f99, 'exec'))          # six-speed's final drive, limited slip units, Mazdaspeed shafts, options
export('driveline')
