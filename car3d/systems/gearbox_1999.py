"""1999 to 2005, run by gearbox.py: the electric speed sensor in place of the cable drive, and the six-speed gearbox Y16M-D as an option (ids op_six_*).
The outside of the six-speed follows photos of a used one of 2000 seen from four sides and Mazda's 2005 drawings; the frame bolts, the bell face, the lever and the tail are those of the five-speed,
because the frame, the engine and the propeller shaft are the same. INSIDE IS AN ESTIMATE: Mazda prints only the ratios. The tooth counts below give 3.759, 2.269, 1.645, 1.257, 1 and 0.843
and 3.565 in reverse (printed: 3.760, 2.269, 1.645, 1.257, 1.000, 0.843, 3.564); shaft distance, order and width of the gears follow the five-speed and the room in the case."""
PART5 = part
# --------------------------------------------------------------------------------------------------------------------- speed sensor: sits in the hole of the cable drive, the driven gear is on its end
part('gb_speed_sensor', zl(P(-29, SG, DZ), ((0, 5.4), (0, 12.2), (12, 12.2), (12.5, 10.5), (15.5, 10.5), (16, 12.2), (25.6, 12.2), (25.6, 15), (38, 15), (39, 14), (44, 13.4), (44, 11), (45.5, 11), (45.5, 0), (26, 0), (26, 5.4)), 'black_plastic', 40, True, (-1, 0, 0)),
     ring(P(-43, SG, DZ), (1, 0, 0), .0125, .0100, .0028, 'rubber', 32), box(P(-57, SG + 18, DZ + 6), (.004, .024, .013), 'black_plastic', .0015), ring(P(-57, SG + 24, DZ + 6), (1, 0, 0), .0055, .0032, .0044, 'steel', 24, .0003))
sk = box(P(-83, SG, DZ), (.022, .0165, .0135), 'black_plastic', .002); cut(sk, box(P(-88, SG, DZ), (.020, .0130, .0100), 'black_plastic', .001))          # connector, two pins
PEND['gb_speed_sensor'][0].extend(fuse([sk])); PEND['gb_speed_sensor'][0].extend([box(P(-83, SG + s * 3.4, DZ), (.016, .0009, .0025), 'brass', .0002) for s in (-1, 1)])
PY6 = [(x, W(d)) for x, d in TB4]; SG5, TB5 = SG, TB4; SG = W(SG); TB4 = PY6; EXQ = [(W(d), q) for d, q in EX.q]; ST_ON = False      # the six-speed's stations below are its own; only sensor, frame bolts and tail are the five-speed's
# ===================================================================================================================== six-speed
part = lambda pid, *o, **k: PART5('op_six_' + pid.removeprefix('gb_').removeprefix('op_six_'), *o, **k)
SIX = lambda *q: ['op_six_' + i for i in q]
JF, JR = 245.3, 415.2                                                                    # the two joints: bell | middle case | extension, from the photos (perspective taken out with bell face, frame bolts and lever)
TEETH = {'in': (27, 35), '6': (26, 40), '4': (32, 33), '3': (33, 26), '2': (42, 24), '1': (29, 10)}; REV = (33, 17, 12); REV_M = 2.75
RL = {'12': (33.8, 56.1), '34': (49.1, 40.6), '56': (65.3, 25.2), 'r': (71.3, 5.0)}
S56, S34, S12, SR = 208., 283.5, 359.5, 455.3                                             # middles of the four synchronisers
RAILD = {'12': (330, 496), '34': (254, 496), '56': (182, 496), 'r': (398, 496)}
# --- outline of the joints with their bolts
OC = pol(octo(), CORE)[1]; lug_ = lambda a, off=6: (CORE[0] + (OC[round(a / 360 * NP) % NP] + off) * cos(a), CORE[1] + (OC[round(a / 360 * NP) % NP] + off) * sin(a))
B6L = [lug_(a) for a in (54, 104, 139, 176, 214, 248, 288, 322, 352, 21)]; D6L = [lug_(158, 2), lug_(338, 2)]
OUT6 = rim(pol(octo(3), CORE)[1], [(x, z, 9.5) for x, z in B6L], True); IN6 = rim(pol(octo(-7), CORE)[1], [(x, z, 7.2) for x, z in B6L + D6L], False)
def fl6(d0, d1, holes=4.4, mat='cast_alu', b=.8): return slab(OUT6, d0, d1, [IN6] + [(x, z, holes) for x, z in B6L] + [(x, z, 3.2) for x, z in D6L], mat, b, 0)
def lugs6(d0, d1): return [C(d0, d1, 7.6, 'cast_alu', x, z, 18, 1.5) for x, z in B6L]
# --- bell: the front half is the five-speed's (same engine, clutch, fork and starter), cut off at the first joint
b6 = []
for o in BELL6:
    lo, hi = bb_(outward(o)); a, b = D(lo[1]), D(hi[1])
    if a > JF - 6 or (lo[0] > .08 and a > 200): bpy.data.objects.remove(o); continue
    if b > JF: cut(o, box((0, P(0, JF, 0).y + .1998, .34), (1, .4, 1), 'cast_alu', 0))
    b6.append(o)
wedge = slab(BELL.outline(238, -2), 236, JF - .2, [[(x, z) for x, z in CH.outline(238, -4)]], b=.3, rnd=0)                                  # closes the gap between the roof of the gear chamber and the outer wall
b6 += [wedge, fl6(JF - 11, JF - .2)] + lugs6(JF - 30, JF - 4) + [BELL.hoop(200, 5.5, 5)] + [BELL.rib(a, 148, 236, 5, 4.5) for a in (45, 135, 150, 165, 195, 210, 225, 247, 292, 315, 337)]
k_ = lambda x, z: round(math.degrees(math.atan2(z - CORE[1], x)) / 360 * NP) % NP
fk6 = k_(-88, -62); f0 = BELL.pt(224, fk6, -4); f1 = BELL.pt(224, fk6, 7); fa = V((-1, 0, 0)); FP6 = V((f1.x, f0.y, f0.z)); b6.append(cyl(FP6 + V((.016, 0, 0)), FP6, .0145, 'cast_alu', 32, bevel=.001)); cut(b6[-1], cyl(FP6 + V((.030, 0, 0)), FP6 - V((.01, 0, 0)), .0092))
part('gb_bell', *b6, smooth=40)
def hexsock(at, ax, r=11.5, d=18): a = V(ax); o = cyl(at + a * .0015, at + a * .0075, r * MM, 'zinc_yellow', 32, bevel=.001); cut(o, loft([[at + a * h + V((0, math.cos(TAU * k / 6) * .005, math.sin(TAU * k / 6) * .005)) if abs(a.x) > .5 else at + a * h + V((math.cos(TAU * k / 6) * .005, math.sin(TAU * k / 6) * .005, 0)) for k in range(6)] for h in (.0035, .02)], 'zinc_yellow')); return [o, cyl(at + a * .0015, at - a * .012, d / 2 * MM, 'zinc_yellow', 24), ring(at + a * .0007, a, (r + .8) * MM, (d / 2 + .1) * MM, .0014, 'copper', 28, .0002)]
part('gb_filler_plug', *hexsock(FP6, fa))
# --- middle case with its net of ribs; the wall at its rear end carries the main bearings and the rails
MID = Cast([(JF, pol(octo(1), CORE)), (JR, pol(octo(), CORE))]); mid = [MID.shell(JF + .2, JR - .2, 5, 45), fl6(JF + .2, JF + 11), fl6(JR - 11, JR - .2)] + lugs6(JR - 32, JR - 6) + [MID.hoop(d, 5, 4.5) for d in (285, 319, 353, 386)]
mid += [MID.rib(a, JF + 8, JR - 8, 5, 4.5) for a in (90, 75, 105, 150, 163, 178, 193, 208, 222, 235, 255, 270, 285, 305, 318, 331, 347, 3, 32)]
ra, ri_, rc = (REV_M * n / 2 for n in REV); a1, a2 = ra + ri_, ri_ + rc; IZ = (a2 ** 2 - a1 ** 2 - CZ ** 2) / (-2 * CZ); IX = math.sqrt(a1 ** 2 - IZ ** 2)      # reverse idler, on the car's left
WA, WB = 401.0, 414.6
wall = slab(MID.outline(408, -4), WA, WB, [(0, 0, 36.1), (0, CZ, 29.6), (IX, IZ, 8.7)] + [(x, z, 7.12) for x, z in RL.values()] + [(-52, -14, 11), (-52, -52, 11), (-46, -88, 9), (-30, 50, 11), (46, -92, 9), (76, -30, 7)], b=.8, rnd=0)
mid += [wall] + [R(WA - 12, WA + 3, 11, 7.12, 'cast_alu', *RL[t], 24, 1) for t in RL]
DP6 = P(0, 392, -131); mid.append(cyl(DP6 + V((0, 0, .010)), DP6 - V((0, 0, .004)), .0145, 'cast_alu', 32, bevel=.001)); cut(mid[-1], cyl(DP6 + V((0, 0, .03)), DP6 - V((0, 0, .02)), .0091))
part('gb_drain_plug', *hexsock(DP6 - V((0, 0, .004)), (0, 0, -1)))
SW_N = V((MID.pt(352, k_(-76, -80), 6).x, P(0, 352, 0).y, P(0, 0, -86).z)); mid.append(cyl(SW_N + V((.016, 0, 0)), SW_N, .0125, 'cast_alu', 28, bevel=.001))
PL6 = V((MID.pt(297, k_(-76, 10), 6).x, P(0, 297, 0).y, P(0, 0, 10).z)); mid.append(cyl(PL6 + V((.014, 0, 0)), PL6, .0105, 'cast_alu', 28, bevel=.001))
part('gb_middle_case', *mid, smooth=40); part('gb_case_plug', bolt(PL6, (-1, 0, 0), .012, .012, 'zinc'), ring(PL6 - V((.0003, 0, 0)), (1, 0, 0), .0098, .0062, .0006, 'copper', 24, .0001))
part('gb_sealant', *[fl6(d - .15, d + .15, mat='gasket', b=.02) for d in (JF, JR)])
part('gb_case_bolts', bolts(B6L, JF + 11, 8, 32), bolts(B6L, JR + 11.2, 8, 32)); part('gb_case_dowels', *[R(d - 7, d + 7, 3.15, 1.6, 'steel', x, z, 18, .3) for d in (JF, JR) for x, z in D6L])
# --- extension
EX6 = Cast([(JR, pol(octo(), TC)), (440, oval(8, -21, 82, 106, 3.2, TC)), (470, oval(10, -15, 78, 100, 3.1, TC)), (497, oval(11, -8, 75, 94, 3.0, TC)), (524, oval(11, 3, 72, 85, 3.0, TC)), (548, oval(5, 5, 61, 74, 2.7, TC))] + [q for q in EXQ if q[0] >= 566])
e6 = [EX6.shell(JR + .2, TE - .5, 5, 30), fl6(JR + .2, JR + 11.2), *[EX6.hoop(d, 4, 5) for d in (582, 672)], *[EX6.rib(a, JR + 10, 766, 4, 4) for a in (12, 348, 200, 165, 235, 305)], EX6.rib(270, JR + 10, 630, 4, 4), EX6.hoop(500, 4, 5), R(734, 742, 33, 20.5, 'cast_alu'), L([(742, 33), (TE - 20, 29), (TE - 20, 21.3), (742, 21.3)], mat='cast_alu', closed=True)]
cg = box((-.0885, pd, pm), (.043, .086, pz1 - pz0), 'cast_alu', .0025)                      # the frame's seat: a box with two windows, open below (the five-speed's bolt pattern)
cut(cg, [plate(round_poly([(sd * .0185 - .0125, -hz), (sd * .0185 + .0125, -hz), (sd * .0185 + .0125, hz), (sd * .0185 - .0125, hz)], .005, 5), .036, (-.094, pd, pm), (0, 1, 0), (0, 0, 1), bevel=.0001) for sd in (-1, 1)] + [cyl((-.088, y, pz0 - .01), (-.088, y, pz1 + .01), .0080, seg=32) for y in PY])
e6 += [cg] + [ring((-.088, y, z), (0, 0, 1), .0135, .008, .010, 'cast_alu', 32, .001) for y in PY for z in (pz0 + .005, pz1 - .005)]
e6 += [loft([[V((-.070, y, z)) for y, z in ((pd - .041, pz0 + .002), (pd + .041, pz0 + .002), (pd + .041, pz1 - .002), (pd - .041, pz1 - .002))], [P(-50, d, z) for d, z in ((474, -92), (585, -38), (585, 30), (474, 48))]], 'cast_alu')]
e6 += [cyl(P(-22, SG, DZ), P(10, SG, DZ), .0215, 'cast_alu', 48, bevel=.002), ring(P(-41, SG, DZ), (1, 0, 0), .0165, .0128, .026, 'cast_alu', 32, .001), Bx(-44, SG + 20, DZ + 6, 16, 18, 13, 'cast_alu', 2)] + [cyl(P(x, d, -30), P(x, d, -51), .008, 'cast_alu', 24, bevel=.001) for x, d in TB4]
SW_R = P(84, 456, 46); VT = P(-4, 530, 0); VT.z = EX6.pt(530, k_(-4, 80), 3).z
e6 += [cyl(P(56, 456, 46), SW_R, .0125, 'cast_alu', 28, bevel=.001), cyl(VT - V((0, 0, .012)), VT, .0095, 'cast_alu', 24, bevel=.001), *[Bx(x, 428, EX6.pt(428, k_(x, 80), 2).z / MM - MAIN_Z / MM, 10, 14, 10, 'cast_alu', 1.5) for x in (-42, 36)]]
# tunnel of the control rod, open box below the lever with the turret's joint at its top
TJ = 80.                                                                                  # joint of the turret, above the main shaft
tun = Cast([(566, oval(0, RZ - 9, 21, 24, 2.8)), (690, oval(0, RZ - 7, 19.5, 22, 2.8)), (775, oval(0, RZ - 6, 20, 22, 2.8))]); e6.append(tun.shell(566, 775, 4.5, 60))
rq = lambda hx, d0, d1, r: [(x * MM, y) for x, y in ((-hx, 0), (hx, 0))] and round_poly([(-hx, d0), (hx, d0), (hx, d1), (-hx, d1)], r, 5)
bx6 = loft([[P(x, d, z) for x, d in rq(hx, d0, d1, r)] for z, hx, d0, d1, r in ((36.5, 24, 776, 900, 6), (52, 30, 772, 904, 8), (TJ - 9, 33, 769, 906, 8), (TJ - 8.5, 38, 766, 908, 9), (TJ - .1, 38, 766, 908, 9))], 'cast_alu')
SB6 = [(x, d) for d in (DV - 68, DV + 40) for x in (-36, 36)]
e6 += [bx6] + [C_ for x, d in SB6 for C_ in [cyl(P(x, d, TJ - 24), P(x, d, TJ - .1), .0085, 'cast_alu', 24, bevel=.0008)]]
e6 = fuse(e6)
RM = Cast([(d, (c, [q - 5.5 for q in r])) for d, (c, r) in EX6.q])
def sol6(d0, d1): return loft([[RM.pt(d, k) for k in range(NP)] for d in sorted({d0, d1} | {q[0] for q in RM.q if d0 < q[0] < d1})], 'cast_alu')
cav = loft([[P(x, d, z) for x, d in rq(hx, d0, d1, r)] for z, hx, d0, d1, r in ((42, 21, 810, 896, 5), (54, 26, 810, 898, 6), (TJ + 2, 29, 810, 899, 7))], 'cast_alu')
tcv = loft([[P(x, d, z) for x, z in [(16.5 * cos(t), RZ - 4 + 16.5 * sin(t)) for t in range(0, 360, 15)]] for d in (592, 786)], 'cast_alu')
holes6 = [sol6(JR - 5, 566.5), sol6(566, 733), cyl(P(-17, SG, DZ), P(5, SG, DZ), .0190, seg=48), cyl(P(-55, SG, DZ), P(-10, SG, DZ), .0128, seg=40), cyl(P(-60, SG + 24, DZ + 6), P(-40, SG + 24, DZ + 6), .0031, seg=16), C(540, 594, 9.6, 'cast_alu', 0, RZ, 40), C(780, 815, 9.6, 'cast_alu', 0, RZ, 40),
          C(733, 750, 20.5, 'cast_alu', 0, 0, 48), cav, tcv, C(895, 915, 12.5, 'cast_alu', 0, RZ, 32)]
e6 = [cut(o, holes6, keep=True) if len(o.data.polygons) > 2000 else o for o in e6]; [bpy.data.objects.remove(o) for o in holes6]
RW = (471, 486.5); wall2 = slab(RM.outline(478, 1.5), *RW, [(0, 0, 31.1), (0, CZ, 26.1), [(-34, 36), (24, 38), (40, 20), (55, -8), (81, -8), (81, 34), (68, 58), (48, 74), (-34, 74)], (-50, -40, 10), (48, -78, 9)], b=.8, rnd=0)
e6 += [wall2, R(545, 592, 15, 9.6, 'cast_alu', 0, RZ, 40, 1.2), R(786, 812, 15.5, 9.6, 'cast_alu', 0, RZ, 40, 1)]
e6 = fuse(e6); part('gb_extension', *e6, smooth=40)
part('gb_rod_plug', L([(893, 0), (893, 12), (893.8, 12.6), (898.5, 12.6), (898.5, 11.4), (895, 10.8), (894.6, 0)], 0, RZ, 'steel', 40))
part('gb_vent', cyl(VT - V((0, 0, .010)), VT + V((0, 0, .002)), .0045, 'zinc', 20), loft([[VT + V((.0065 * math.cos(TAU * k / 6), .0065 * math.sin(TAU * k / 6), h)) for k in range(6)] for h in (.0005, .006)], 'zinc_yellow'), lathe([(.005, .0036), (.005, .0048), (.020, .0048), (.0215, .0040), (.0215, .0022), (.010, .0022), (.010, .0036)], VT, (0, 0, 1), 24, 'zinc', closed=True))
# --- turret: a casting of its own on four bolts, three screws hold the lever (one on the car's right)
TL6 = dots(27.5, 3, 180); dv = lambda b: b / K                                             # millimetres along the car, from the lever's axis
r6 = lambda hx, f, b, r: pol(round_poly([(-hx, -f), (hx, -f), (hx, b), (-hx, b)], r, 5))
T6 = Cast([(TJ + .5, r6(31, 60, 33, 9)), (TJ + 9, r6(31, 58, 33, 10)), (TJ + 20, r6(30, 46, 32, 14)), (110, oval(0, 0, 33.5, 33.5)), (118, oval(0, 0, 33.5, 33.5))], TH); t6 = T6.shell(TJ + .5, 118, 5, 6)
base6 = plate(round_poly([(-38 * MM, dv(0) - .0855), (38 * MM, -.0855), (38 * MM, .0437), (-38 * MM, .0437)], .009, 5), .0085, TH(0, TJ + 4.6), (1, 0, 0), (0, 1, 0), [[(x * MM, y * MM) for x, y in round_poly([(-26, -53), (26, -53), (26, 28), (-26, 28)], 7, 5)]] + [(x * MM, (d - DV) * K * MM, .0043) for x, d in SB6], 'cast_alu', .0008)
part('gb_turret', t6, base6, *[tlug(x, b, 98, 118) for x, b in TL6], *[loft([[TH(x + s * 1.8, z, b) for s, b, z in ((-1, -74, TJ + 6), (1, -74, TJ + 6), (1, -30, TJ + 6), (-1, -30, TJ + 6))], [TH(x + s * 1.8, z, b) for s, b, z in ((-1, -72, TJ + 10), (1, -72, TJ + 10), (1, -30, 112), (-1, -30, 112))]], 'cast_alu') for x in (-20, 0, 20)],
     lathe([(-.010, .0195), (-.010, .0300), (.0100, .0300), (.0100, .0195)], TH(0, 108), (0, 0, 1), 48, 'cast_alu', 'st', True))
part('gb_turret_bolts', *[bolt(P(x, d, TJ + 9), (0, 0, 1), .008, .026) for x, d in SB6]); part('gb_turret_sealant', plate([(x * MM, y) for x, y in ((-37, -.084), (37, -.084), (37, .042), (-37, .042))], .0004, TH(0, TJ + .15), (1, 0, 0), (0, 1, 0), [[(x * MM, y * MM) for x, y in round_poly([(-29, -52), (29, -52), (29, 35), (-29, 35)], 7, 5)]] + [(x * MM, (d - DV) * K * MM, .0045) for x, d in SB6], 'gasket', .00005))
part('gb_lever_retainer', plate([sect(.031 + .0055 * cos(3 * (a - 180)), a) for a in range(0, 360, 6)], .0028, TH(0, 119.5), (1, 0, 0), (0, 1, 0), [(0, 0, .0185)] + [(x * MM, y * MM, .0033) for x, y in TL6], 'black_paint', .0006), zl(TH(0, 0), ((119, 19), (123, 19), (126, 17.5), (127, 17.5), (124.2, 21), (119, 21)), 'black_paint', 48, True))
part('gb_lever_bolts', *[bolt(TH(x, 121, y), (0, 0, 1), .006, .016, 'zinc') for x, y in TL6])
# --------------------------------------------------------------------------------------------------------------------- shafts and gears (estimate)
sh = -7.5
part('gb_input_shaft', C(NO, 38.5, 7.5, b=1), L([(37, 0), (37, 7.4), (39, 9.6), (41, 9.6), (41, 0)]), teeth(FF + 4, 84, 22, 11.9, 10.5, 7, cham=1.5), C(41, 84, 8.6, 'steel'), L([(82, 0), (82, 9.5), (90, 9.8), (122, 10.4), (133, 14), (148, 14), (149, 15), (170, 15), (170.2, 19.5), (171, 20), (172, 20), (172, 0)], mat='steel_polished', seg=64),
     G(170.6, 184.2, 27, rp('in', 0), 13.2, 1, 90), L([(183.7, 20), (184, 25), (186, 27), (186, 30), (192, 31.4), (197.5, 30.6), (197.5, 26), (193.5, 25), (192, 13.2), (183.7, 13.2)], closed=True, seg=64), teeth(186, 192, 42, 38, 36, 29, pt='r'))
part('gb_pilot_needles', needles(172.5, 190, 9.6, 13.1, 14))
part('gb_mainshaft', L([(172.4, 0), (172.4, 8.6), (173.4, 9.5), (191.5, 9.5), (192.5, 14), (201.5, 14), (202, 14.6), (217.6, 14.6), (217.8, 16), (244.6, 16), (244.8, 19.8), (246.2, 19.8), (246.4, 16), (272.4, 16), (273, 14.6), (464.5, 14.6), (465, 13.6), (471, 13.6), (471.3, 12.5), (487.4, 12.5), (488, 13.2), (560, 13), (625, 12.6), (632, 13.2), (654, 13.2), (655, 12.6), (S0 - 6, 12.4), (S0, 12.4), (S0, 0)], mat='steel_polished', seg=64),
     teeth(201.5, 214.8, 30, 16.4, 15, 8), *[teeth(d - 9.4, d + 9.4, 30, 16.2, 14.8, 8) for d in (S34, S12, SR)], teeth(S0 - 4, SE, 24, 13.9, 12.7, 8, cham=1.5), C(S0 - 5, SE, 10, 'steel'), L([(SE - .5, 0), (SE - .5, 12), (SE + 1, 10.8), (SE + 1, 0)]))
def spin6(key, d0, d1, dog, rear, n, rt, bore): return spin_gear('gb_gear' + key, key, d0, d1, dog, dog + 6, rear, n, rt, bore)
spin6('6', 231, 244.2, S56 + 16, False, 42, 38, 19.3); spin6('4', 246.8, 260, S34 - 22, True, 42, 38, 19.3); spin6('3', 306.5, 320, S34 + 16, False, 42, 38, 22.4); spin6('2', 322.3, 336, S12 - 22.2, True, 45, 41, 22.4); spin6('1', 382.7, 396.8, S12 + 16.2, False, 45, 41, 22.4)
part('gb_needles', needles(224, 243.5, 16.1, 19.2, 24), needles(247, 266, 16.1, 19.2, 24), *[needles(a, b, 19.5, 22.3, 28) for a, b in ((301, 320), (322.5, 342), (377, 396.5))]); part('gb_races', *[R(a, b, 19.4, 14.65) for a, b in ((293.5, 349.4), (369.5, 398.6))])
part('gb_counter_shaft', C(152, 176, 12.5, 'steel_polished', 0, CZ), *[G(a, b, TEETH[k][1], rp(k, 1), 9, -1, -90, 0, CZ, gap=True) for k, a, b in (('in', 170.6, 184.2), ('6', 231, 244.2), ('4', 246.8, 260), ('3', 306.5, 320), ('2', 322.3, 336), ('1', 382.7, 396.8))],
     L([(169.7, 0), (169.7, 15), (171, 17), (185, 19.5), (231, 20), (300, 20), (321, 19), (323, 18), (336, 18), (340, 16), (376, 16), (380, 13), (398, 13), (398.5, 21.5), (400.8, 21.5), (401, 19.3), (415.5, 19.3), (416, 13), (434, 13), (435, 15), (470.6, 15), (470.8, 12), (471, 0)], 0, CZ, 'steel'), C(470, 488, 12.5, 'steel_polished', 0, CZ))
am = math.degrees(math.atan2(-IZ, IX)); ac = math.degrees(math.atan2(-(IZ - CZ), IX)); ph_i = am + 180 + 180 / REV[1]; f6 = ((ac + 180 - ph_i) / (360 / REV[1])) % 1
RG = 421.                                                                                # reverse gears stand in the extension
PEND['op_six_counter_shaft'] = (fuse(PEND['op_six_counter_shaft'][0] + [G(RG - .5, RG + 13, REV[2], rc, 9, 0, ac + (.5 + f6) * 360 / REV[2], 0, CZ)]), PEND['op_six_counter_shaft'][1])
part('gb_gear_r', G(RG, RG + 12, REV[0], ra, 21.3, 0, am, web=(27, 37, 2)), teeth(SR - 20.3, SR - 14.8, 36, 34.8, 32.8, 26, pt='r'), L([(RG + 11.5, 28), (SR - 20.3, 28), (SR - 14.8, 28.4), (SR - 9.3, 27.4), (SR - 9.3, 22.8), (SR - 9.8, 21.3), (RG + 11.5, 21.3)], closed=True, seg=64)); part('gb_race_r', R(415.4, SR - 9.6, 18.8, 14.65)); part('gb_needles_r', needles(RG, SR - 10, 18.9, 21.2, 28))
part('gb_idler', G(RG - 1, RG + 13, REV[1], ri_, 10.3, 0, ph_i, IX, IZ, web=(13.5, 17.5, 1.2)), R(RG - 2, RG + 14.5, 13.2, 10.3, 'steel', IX, IZ)); part('gb_idler_bush', R(RG - 1.5, RG + 14, 10.25, 8.7, 'brass', IX, IZ))
part('gb_idler_shaft', C(WA - 4, RG + 22, 8.6, 'steel_polished', IX, IZ, 32), R(RG + 16.6, RG + 20.6, 13, 8, 'steel', IX, IZ)); part('gb_idler_washers', *[R(a, a + 1.4, 13.5, 8.8, 'steel', IX, IZ, 40, .2) for a in (RG - 3.8, RG + 15)])
part('gb_centre_bearing', bearing(WA + .1, WB - .2, 36, 14.65, 9)); part('gb_counter_brg_centre', bearing(WA + .1, WB - .2, 29.5, 19.4, 15, 0, CZ, True)); part('gb_rear_bearing', bearing(471.8, 486.3, 31, 12.55, 7)); part('gb_counter_brg_rear', bearing(471.8, 486.3, 26, 12.55, 8, 0, CZ))
part('gb_washer_1', R(398.8, 400.5, 22, 14.65)); part('gb_spacer_r', R(464.9, 471.6, 19, 13.7)); part('gb_rear_rings', snap(487.6, 1.4, 16.2, 12.1), snap(487.2, 1.4, 16.2, 12.1, 0, CZ))
synchro('56', S56, 42, 38, 45.5, 20, 15.0, 30, 19, 28.5); synchro('34', S34, 42, 38, 45.5, 20, 14.8, 30, 19, 28.5); synchro('12', S12, 45, 41, 48.5, 20, 14.8, 30, 19, 31.5); synchro('r', SR, 36, 34.8, 42, 19, 14.8, 30, 18, 25.5)
for q, dm, sd, n, rt in (('5', S56, -1, 42, 38), ('6', S56, 1, 42, 38), ('4', S34, -1, 42, 38), ('3', S34, 1, 42, 38), ('2', S12, -1, 45, 41), ('1', S12, 1, 45, 41), ('r', SR, -1, 36, 34.8)): ring_b('gb_ring' + (q if q != 'r' else '_r'), dm + (10.9 if sd > 0 else -14.3 if q != 'r' else -13.7), sd, n, rt)
# --- rails, forks, gates: four in all, the reverse rail lowest
for t, (a, b) in RAILD.items(): x, z = RL[t]; part('gb_rail_' + t, C(a, b, 7, 'steel_polished', x, z, 24, 1), *[R(g - 2.6, g + 2.6, 7.12, 6.6, 'steel_dark', x, z, 24, .4) for g in (400.8, 408, 415.2)][1:2])
for t, dm, rg, ro in (('56', S56, 40.8, 45.5), ('34', S34, 40.8, 45.5), ('12', S12, 43.8, 48.5), ('r', SR, 37.6, 42)): fork(t, dm, rg, ro, 80 if t == 'r' else 92)
part('gb_gate_12', R(484.5, 496, 9.8, 7.05, 'steel', *RL['12'], 28, 1), Bx(GX + 9, DF - 1.25, RZ + ZG, 4, 22.7, 6, 'steel', .8),       # slim at the rear: the roof comes down there
     *[loft([[P(x, DF + c + e, RZ + ZG + h) for e, h in ((-w, -3), (w, -3), (w, 3), (-w, 3))] for x in (GX + 10.5, GX - 5)], 'steel') for c, w in ((-9.6, 3), (8.35, 1.75))],
     loft([[P(cx + a, d, cz + b_) for a, b_ in ((-w, -h), (w, -h), (w, h), (-w, h))] for cx, d, cz, w, h in ((34, 484, 65, 6, 3), (35, 494.5, 70.8, 6, 3), (37, 508, RZ + ZG, 2, 2.9), (37, 528, RZ + ZG, 2, 2.9))], 'steel')); gate('34', RZ, [(56, 485, 46, 3, 5), (54, 500, 49, 3, 5), (43, 511, RZ - 1, 4, 3), (37, 519, RZ, 3, 3.6), (37, 530, RZ, 3, 3.6)])
# fifth sits in front of sixth, so this rail has to run against the finger: a rocking lever on a fixed pin stands between the two. U6 along the lever, N6 along its pin, t along the car
M6, U6, N6, A6 = (44.9, 41.9), (.8073, -.5902), (.5902, .8073), 19.4
def at6(u, t, n): return P(M6[0] + u * U6[0] + n * N6[0], DF, M6[1] + u * U6[1] + n * N6[1]) + V((0, t * MM, 0))
half = [(-24.5, 6.8), (-24.5, 9.5), (-20, 10.5), (-12, 9.5), (-5, 6.5), (6, 6), (14, 6.2), (24, 6), (24, 3.2), (15, 3.2)]; inner = [(-20.3, 5.2), (-17, 6.2), (-14, 5)]
OU6 = half + [(14.2, 0)] + [(a, -b) for a, b in half[::-1]] + [(a, -b) for a, b in inner] + [(-13, 0)] + inner[::-1]
part('gb_rocker_56', loft([[at6(a, b, n) for a, b in OU6] for n in (-2, 2)], 'steel'))
part('gb_rocker_pin', cyl(at6(0, 0, -2.6), at6(0, 0, 35), .003, 'steel_polished', 24, bevel=.0003), cyl(at6(0, 0, 2.15), at6(0, 0, 4), .0046, 'steel', 24, bevel=.0003), cyl(at6(0, 0, -3.2), at6(0, 0, -2.15), .0044, 'steel', 24, bevel=.0003))
part('gb_gate_56', R(484.5, 496, 9.8, 7.05, 'steel', *RL['56'], 28, 1), cyl(at6(A6, 0, -2.6), at6(A6, 0, 6), .003, 'steel', 24, bevel=.0003), loft([[at6(A6 + a, t, n + b) for a, b in ((-w, -h), (w, -h), (w, h), (-w, h))] for t, n, w, h in ((-31, 4.5, 3.4, 2.6), (-22, 5.6, 2.8, 1.8), (3, 5.6, 2.8, 1.8))], 'steel'))
for o in PEND['op_six_extension'][0]:                                                     # shallow pocket inside the roof for the 1/2 gate in first gear
    if len(o.data.polygons) > 2000: cut(o, box(V((.0311, .7853, .4178)), (.0172, .0194, .0074), 'cast_alu', .001))
# the control rod reaches further forward than the five-speed's; finger with a rounder tip, it has to turn in the rocking lever's fork
part('gb_rod', C(510, DV + 14, 8.2, 'zinc_yellow', 0, RZ, 28, 1)); part('gb_rod_finger', R(512.5, 525.5, 13.5, 8.25, 'steel', 0, RZ, 32, 1), loft([[P(x, d, RZ + h) for d, h in ((DF - w, -t), (DF + w, -t), (DF + w, t), (DF - w, t))] for x, w, t in ((10, 5, 6), (20, 4.7, 4.5), (GX, 4.7, 4), (FL + 1.4, 3.2, 3))], 'steel'), pinr(P(0, DF, RZ), (0, 0, .0138), 3))
x, z = RL['r']; zr = RZ - 2 * ZG - .8; GX_ = GX; GX = 19.; DFr = DF; part('gb_gate_r', R(484.5, 496, 9.8, 7.05, 'steel', x, z, 28, 1), Bx(GX + 9, DF, zr, 5, 25.2, 7, 'steel', 1.2), *[loft([[P(GX - 5 if k else GX + 11, DF + s * 9.6 + e, zr + h) for e, h in ((-3, -3.5), (3, -3.5), (3, 3.5), (-3, 3.5))] for k in (0, 1)], 'steel') for s in (-1, 1)],
     loft([[P(cx + a, d, cz + b_) for a, b_ in ((-w, -h), (w, -h), (w, h), (-w, h))] for cx, d, cz, w, h in ((66, 485, 8.5, 5, 3), (62, 507, 8.8, 4, 2.6), (45, 517, 30.5, 4, 2.6), (29, 521, zr, 3, 3), (29, 530, zr, 3, 3))], 'steel')); GX = GX_
pin6 = lambda t, d: pinr(P(RL[t][0], d, RL[t][1]), V((-.62, 0, .78)) * .0098); part('gb_fork_pins', *[pin6(t, d) for t, dm in (('56', S56), ('34', S34), ('12', S12), ('r', SR)) for d in (dm + 8, 490)])
def det6(t, a):
    x, z = RL[t]; a = V(a).normalized(); c = P(x, 408, z); at = lambda q: c + a * q * MM; return [ball(at(8.9), 2.9, seg=16), spring(at(12), at(19), .0024, .0008, 5, 'steel', 8), bolt(at(24.5), a, .0065, .005, 'zinc_yellow', False)]
DA = {'12': (.45, 0, .89), '34': (1, 0, .55), '56': (1, 0, .15), 'r': (1, 0, -.35)}
for t, a in DA.items():
    x, z = RL[t]; a = V(a).normalized(); c = P(x, 408, z); PEND['op_six_middle_case'][0][:] = fuse(PEND['op_six_middle_case'][0] + [cyl(c + a * .009, c + a * .0245, .0060, 'cast_alu', 24, bevel=.0008)])
    for o in PEND['op_six_middle_case'][0]:
        if len(o.data.polygons) > 2000: cut(o, cyl(c + a * .005, c + a * .030, .0031, seg=20))
part('gb_detents', *[q for t, a in DA.items() for q in det6(t, a)])
def il6(a, b): p, q = P(RL[a][0], 408, RL[a][1]), P(RL[b][0], 408, RL[b][1]); u = (q - p).normalized(); return cyl(p + u * .0068, q - u * .0068, .003, 'steel_polished', 16, bevel=.0022)
part('gb_interlock_pins', il6('12', '34'), il6('34', '56'), il6('56', 'r'))
# --- switches and their loom: cables run over the top, held by two clips on the joint, to three white plugs above the bell
part('gb_switch_reverse', bolt(SW_R, (1, 0, 0), .0145, 0, 'zinc_yellow', flange=False), zl(SW_R, ((-24, 0), (-24, 2.4), (-14, 2.4), (-14, 6.8), (0, 6.8), (0, 0)), 'steel', 24, ax=(1, 0, 0)), zl(SW_R, ((8, 0), (8, 9.5), (15, 9.5), (16, 8), (20, 6), (20, 0)), 'brass', 28, ax=(1, 0, 0)))
part('gb_switch_neutral', bolt(SW_N, (-1, 0, 0), .0145, 0, 'zinc_yellow', flange=False), zl(SW_N, ((-22, 0), (-22, 2.4), (-14, 2.4), (-14, 6.8), (0, 6.8), (0, 0)), 'steel', 24, ax=(-1, 0, 0)), zl(SW_N, ((8, 0), (8, 11), (18, 11), (20, 9.5), (20, 0)), 'rubber', 28, ax=(-1, 0, 0)))
q0 = SW_R + V((.0206, 0, 0)); q1 = SW_N + V((-.0206, 0, 0)); TOPZ = 100
la = smooth_path([q0, q0 + V((.007, -.004, .006)), P(90, 436, 72), P(62, 430, 94), P(36, 428, TOPZ), P(-6, 418, TOPZ + 3), P(-40, 372, TOPZ), P(-36, 320, TOPZ), P(-8, 272, TOPZ + 1), P(26, 256, TOPZ + 10)], 6)
lb = smooth_path([q1, q1 + V((-.006, .004, .012)), P(-100, 376, -40), P(-99, 400, 20), P(-92, 428, 72), P(-68, 430, 95), P(-42, 428, TOPZ), P(-20, 424, TOPZ + 7), P(4, 415, TOPZ + 7), P(32, 366, TOPZ), P(28, 310, TOPZ), P(-10, 268, TOPZ + 8), P(-32, 257, TOPZ + 10)], 6)
plug6 = lambda p, w: box(p + V((0, -.010, 0)), (w, .024, .010), 'white_plastic', .0012)
part('gb_loom', tube(la, .0035, 'rubber', 10), tube(lb, .0035, 'rubber', 10), *[box(P(x, 428, TOPZ), (.013, .016, .013), 'black_plastic', .002) for x in (-42, 36)], plug6(P(-32, 257, TOPZ + 10), .013), *[plug6(P(26 + s * 7, 256, TOPZ + 10), .010) for s in (-1, 1)])
part = PART5
for h, *g in (('bell', 'gb_bell_bolts', 'gb_bell_dowels', 'gb_front_cover', 'gb_front_cover_bolts', 'gb_front_gasket', 'gb_slave_bolts', 'gb_input_bearing', 'gb_input_bearing_ring', 'gb_counter_brg_front', 'gb_counter_brg_ring', 'filler_plug', 'case_bolts', 'case_dowels'),
              ('middle_case', 'case_bolts', 'case_dowels', 'drain_plug', 'case_plug', 'switch_neutral', 'centre_bearing', 'counter_brg_centre', 'idler_shaft', 'interlock_pins', 'rail_12', 'rail_34', 'rail_56', 'rail_r', 'detents'),
              ('rocker_56', 'rocker_pin'), ('extension', 'rocker_pin', 'case_bolts', 'case_dowels', 'switch_reverse', 'vent', 'turret_bolts', 'gb_rod_seals', 'gb_rod_bushes', 'gb_output_seal', 'gb_tail_bush', 'gb_speedo_bolt', 'gb_tail_bracket_bolts', 'rear_bearing', 'counter_brg_rear', 'rod_plug'), ('turret', 'turret_bolts', 'lever_bolts', 'gb_lever_pins', 'gb_seat'),
              ('mainshaft', 'gb_speedo_rings', 'gb_speedo_ball', 'rear_rings', 'gb_rear_ring'), ('counter_shaft', 'gb_counter_front_ring', 'rear_rings'), ('input_shaft', 'gb_input_ring'), *[('hub_' + t, 'key_springs_' + t, 'keys_' + t) for t in RL], *[('sleeve_' + t, 'keys_' + t) for t in RL],
              *[('rail_' + t, 'fork_pins', 'detents', 'interlock_pins') for t in RL], *[(f'{q}_{t}', 'fork_pins', 'rail_' + t) for q in ('fork', 'gate') for t in RL], ('gb_lever_boot', 'lever_retainer')): carve(*[i if i.startswith('gb_') else 'op_six_' + i for i in (h, *g)])
clean('op_six_input_shaft', 'op_six_mainshaft', 'op_six_counter_shaft')
ST_ON = True; SG, TB4 = SG5, TB5
