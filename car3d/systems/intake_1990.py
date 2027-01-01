"""Intake of the 1990-93 US cars (1.6 B6ZE), run from intake.py with its helpers when CAR_YEAR is below 1994.
Everything is written in car axes. Places: measured in photos of a 1990 and a 1991 car whose cameras were solved together (about 5 mm); shapes: Mazda's
1990 workshop manual (sections B, E, F) and the 1992 parts catalogue (sections 1300 to 1399, 1800).

Where it meets the other systems (metres, car axes; CYL_Y of the 1.6 from engine_if: 84 mm apart):
  intake face of the head       as on the 1.8, plane x = -0.084, at the 1.6's cylinders; the injectors sit in the manifold's flange, not in the head
  water                         out of the thermostat housing's nipple (0.041, -0.2245, 0.601)
  coils' holder                 two lugs of the cam cover, tops (-0.124, 0.272, 0.7215) and (0.120, 0.291, 0.7215); one bolt into the head's rear (0.062, 0.3006, 0.6445)
  fuel feed / return            hoses end on the body's pipes at (-0.345, -0.014, 0.596) / (-0.345, 0.068, 0.596), as on the 1.8
  hose of the brake booster     ends on the steel pipe along the firewall at (-0.2275, 0.314, 0.7520), axis +z, pipe 17 mm
"""
from engine_if import CYL_Y, y16
BD = TOWER_F[1] - .010; q_ = 'black_plastic'
yy = lambda y: y16(y - .120)                                                 # the 1.8's own engine y -> the 1.6 in the car
UP90 = [yy(y) for y in (.030, .1205, .2115, .3025, .393)]; UZ, LZ = PZ + .028, PZ - .028
FB = [(y, UZ) for y in UP90] + [(y, LZ) for y in CYL_Y]
AX = V((-1, 0, 1)).normalized(); AP = V((-1, 0, -1)).normalized(); IPX, IPZ = -.1019, .6359; ip = lambda y, d: V((IPX, y, IPZ)) + AX * d; RC = ip(0, .0765); IN = -AP      # injectors: axis, across it (away from the engine), rail's middle, towards the engine

# ------------------------------------------------------------------------------------------------ intake manifold: one casting
YE = [-.012, .058, .118, .180]                      # where the runners leave the plenum
RL = [(-.084, .6045, 0), (-.120, .6040, 0), (-.165, .5960, .10), (-.215, .5910, .16), (-.258, .6010, .20), (-.2850, .6300, .36), (-.2885, .6670, .70), (-.2720, .7000, 1), (-.240, .7100, 1)]
def rpath(i, ext=0):
    a, b = CYL_Y[i], YE[i]; p = [(x, a + (b - a) * f, z) for x, z, f in RL]
    return smooth_path(([(PX + ext, a, PZ)] if ext else []) + p, 5)
def rsh(w): return lambda t: (.0295 - .0035 * min(1, t / .45) + .0025 * min(1, max(0, (t - .5) / .35)) - w, .0195 + .0040 * min(1, t / .45) + .0005 * min(1, max(0, (t - .5) / .35)) - w, 2.6 - .6 * min(1, t / .4))
TX, TZ, TF = -.234, .672, -.112                      # throttle: centre x, z; face of the manifold's flange
def dsec(y, x0, x1, z0, z1, e=3.0, n=40):
    q = 2 / e; cx, cz, a, b = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2
    return [(cx + a * math.copysign(abs(math.cos(TAU * k / n)) ** q, math.cos(TAU * k / n)), y, cz + b * math.copysign(abs(math.sin(TAU * k / n)) ** q, math.sin(TAU * k / n))) for k in range(n)]
PLN = [(-.104, -.273, -.196, .632, .715, 4.5), (-.090, -.272, -.200, .634, .722, 3.6), (-.066, -.278, -.202, .642, .738, 3), (-.030, -.286, -.196, .652, .750, 3), (.030, -.288, -.194, .660, .7525, 3), (.110, -.288, -.202, .662, .7525, 3), (.170, -.286, -.206, .664, .752, 3), (.212, -.282, -.211, .667, .750, 2.8), (.234, -.275, -.217, .673, .745, 2.5), (.246, -.265, -.226, .683, .735, 2.2), (.251, -.254, -.236, .695, .722, 2.0)]
def port_oval(y, a, b, n=28): return [(y + max(a - b, 0) * (1 if math.cos(TAU * (k + .5) / n) > 0 else -1) + b * math.cos(TAU * (k + .5) / n), PZ + b * math.sin(TAU * (k + .5) / n)) for k in range(n)]
def flange_outline(o=0):
    p = [(yy(.018), UZ - .010), (yy(.018), UZ + .0095 + o)]
    for y in CYL_Y: p += [(y - .023 + o, UZ + .0095 + o), (y - .018 + o, PZ + .0205 + o), (y + .018 - o, PZ + .0205 + o), (y + .023 - o, UZ + .0095 + o)]
    p += [(yy(.405), UZ + .0095 + o), (yy(.405), UZ - .010), (yy(.388), PZ - .014)]
    for y in CYL_Y[::-1]: p += [(y + .012, LZ - .010 - o), (y - .012, LZ - .010 - o)] + ([(y - .042, PZ - .0215)] if y > 0 else [])
    return round_poly(p + [(yy(.035), PZ - .014)], .004, 4)
RP = [(.002, 0), (.202, 1)]                          # the rail's two bolts
def rpost(y, d): return RC + Y * y + IN * .0170 + AX * d
AVY, AVZ = .072, .716; AVX = -.189                   # pad of the air valve on the plenum's inner side
AVB = [(-.0290, .0185), (.0290, .0185), (-.0290, -.0185), (.0290, -.0185)]
FOOT = V((-.262, .060, .560)); FEET = [(FOOT.x, FOOT.y + k * .012, FOOT.z) for k in (-1, 1)]
CBX = V((-.321, .023, .7100))                        # cable end at its bracket
def tbo(o=0): return round_poly([(TX - .042 - o, TZ - .043 - o), (TX + .042 + o, TZ - .043 - o), (TX + .042 + o, TZ + .043 + o), (TX - .042 - o, TZ + .043 + o)], .009)
TB_B = [(TX + a, TZ + b) for a, b in ((-.0305, .0315), (.0305, .0315), (-.0305, -.0315), (.0305, -.0315))]
def b_manifold():
    s = [sweep(rpath(i), rsh(0), Y) for i in range(4)] + [loft([dsec(*p) for p in PLN], 'cast_alu')] + [plate(tbo(), .013, (0, TF + .0068, 0), X, Z), plate(flange_outline(), .0135, (PX - .0082, 0, 0), Y, Z)]
    for y in YE: s.append(xf(lathe([(math.sin(math.pi * k / 16 - math.pi / 2), math.cos(math.pi * k / 16 - math.pi / 2) if 0 < k < 16 else 0) for k in range(17)], (0, 0, 0), Z, 32, 'cast_alu'), Matrix.Translation((-.270, y, .7090)) @ Matrix.Diagonal((.0430, .0300, .0365, 1))))          # round backs over the runners' ends
    # the two pairs of ribs from the plenum to the flange, posts for the rail, seats of the injectors
    for y in (.018, .186):
        for k in (-1, 1): s.append(loft([[(x, y + k * .010 + a, z + b) for a, b in ((-.003, -w), (.003, -w), (.003, w), (-.003, w))] for x, z, w in ((-.092, .622, .012), (-.130, .650, .006), (-.170, .679, .006), (-.205, .700, .012))], 'cast_alu'))
        s.append(loft([[(x, y + a, z - .004) for a in (-.010, .010)] + [(x + .003, y + a, z - .001) for a in (.010, -.010)] for x, z in ((-.095, .622), (-.130, .650), (-.170, .679), (-.202, .700))], 'cast_alu'))
    for y, _ in RP:
        t = rpost(y, -.0040); s.append(tube([(-.092, y, .630), (-.104, y, .646), t - AX * .020, t], .0092, seg=18))
    for y in CYL_Y: s.append(cyl(ip(y, -.014), ip(y, .0125), .0125, seg=28))
    for y in [(a + b) / 2 for a, b in zip(CYL_Y, CYL_Y[1:])]: s.append(box((-.110, y, .594), (.034, .006, .016), bevel=.001))
    for i in (0, 1, 2): s.append(box((-.250, (rpath(i)[24].y + rpath(i + 1)[24].y) / 2, .612), (.016, .040, .012), bevel=.002))
    # pad for the air valve with its four screw towers, their backs run out on the plenum
    s.append(plate(rr(.072, .050, .012), .020, (AVX - .010, AVY, AVZ), Y, Z))
    for a, b in AVB: s.append(tube([(AVX, AVY + a, AVZ + b), (AVX - .024, AVY + a, AVZ + b), (AVX - .036, AVY + a, AVZ + b - .004)], [.0088, .0088, .0050], seg=18))
    # cable bracket's boss, foot for the support, nipples
    s += [cyl((-.292, .022, .7215), (-.262, .022, .7215), .0135), box((-.2830, .0225, .7210), (.012, .024, .032), bevel=.003), box(FOOT + V((0, 0, .010)), (.028, .048, .020), bevel=.004), cyl(FOOT + V((0, 0, .008)), FOOT + V((.004, 0, .040)), .0150),
          cyl((-.212, .1125, .738), (-.189, .1125, .747), .0110), cyl((-.212, .165, .738), (-.196, .165, .746), .0065), cyl((-.226, .212, .738), (-.2185, .228, .7440), .0125), cyl((-.2375, -.100, .710), (-.2375, -.100, .7235), .0060), cyl((-.2245, -.098, .710), (-.2245, -.098, .7205), .0060),
          cyl((-.110, yy(.022), .590), (-.122, yy(.022) - .003, .590), .0090)]
    s += [cyl((x, TF + .004, z), (TX + (x - TX) * .8, TF + .040, z), .0085) for x, z in TB_B]
    m = cast(s, .0021, 5, 54000)
    inner = [sweep(rpath(i, .01), lambda t: tuple(a - b for a, b in zip(rsh(0)(t), (.0045, .0045, 0))), Y) for i in range(4)] + [loft([dsec(TF + .012, TX - .030, TX + .030, TZ - .030, TZ + .030, 2.2)] + [dsec(p[0], p[1] + .0045, p[2] - .0045, p[3] + .0045, p[4] - .0045, p[5]) for p in PLN[2:-1]], 'cast_alu')]
    inn = cast(inner, .0025, 3, 16000); big_ = lambda c, z: box(c, z, bevel=0)
    t = [inn, big_((PX + .099, .10, .64), (.2, .6, .4)), big_((TX, TF - .05, TZ), (.2, .1, .2)), cyl((TX, TF - .01, TZ), (TX, TF + .03, TZ), .0285, seg=48), big_((TX + .012, TF + .004, TZ + .0355), (.018, .05, .0065)), big_((AVX + .05, AVY, AVZ), (.1, .12, .08))]
    t += [plate(round_poly([(AVY + k * .0140 - .0105, AVZ - .0130), (AVY + k * .0140 + .0105, AVZ - .0130), (AVY + k * .0140 + .0105, AVZ + .0130), (AVY + k * .0140 - .0105, AVZ + .0130)], .010), .060, (AVX - .010, 0, 0), Y, Z) for k in (-1, 1)] + [cyl((AVX - .020, AVY + a, AVZ + b), (AVX + .01, AVY + a, AVZ + b), .0024, seg=12) for a, b in AVB]
    t += [cyl((PX - .03, y, z), (PX + .01, y, z), .0044, seg=16) for y, z in FB] + [cyl((PX - .0147, y, z), (PX - .0285, y, z), .0085, seg=20) for y, z in FB] + [cyl((x, y, z - .015), (x, y, z + .018), .0050, seg=16) for x, y, z in FEET] + [big_(FOOT - Z * .015, (.05, .08, .030))]
    t += [cyl(rpost(y, -.030), rpost(y, .02), .0034, seg=12) for y, _ in RP] + [box(rpost(y, .0060), (.024, .024, .020), bevel=0, rot=frame((0, 0, 0), AX, Y).to_3x3()) for y, _ in RP]
    t += [cyl(ip(y, .0017), ip(y, .040), .0072, seg=26) for y in CYL_Y] + [cyl(ip(y, -.030), ip(y, .010), .0046, seg=16) for y in CYL_Y]
    t += [cyl((-.30, .022, z), (-.270, .022, z), .0024, seg=12) for z in (.731, .710)] + [cyl((-.110, yy(.022), .590), (-.140, yy(.022) - .0075, .590), .0042, seg=12)]
    cut(m, t)
    part('in_manifold', m, barb((-.189, .1125, .747), (.95, 0, .29), .0062, .026, 'zinc'), barb((-.196, .165, .746), (1, 0, .12), .0030, .018, 'zinc'), barb((-.2185, .228, .7440), (.40, .87, .28), .0085, .024, 'zinc'), barb((-.2375, -.100, .7235), Z, .0030, .016, 'zinc'), barb((-.2245, -.098, .7205), Z, .0030, .016, 'zinc'),
         tube([(-.119, yy(.022) - .0022, .590), (-.150, yy(.022) - .010, .590)], .0047, 'zinc', 16, wall=.0010))
b_manifold()
part('in_manifold_gasket', plate(flange_outline(-.0008), .0011, (PX - .00055, 0, 0), Y, Z, [port_oval(y, .0262, .0162) for y in CYL_Y] + [(y, z, .0045) for y, z in FB] + [round_poly([((a + b) / 2 - .008, PZ - .007), ((a + b) / 2 + .008, PZ - .007), ((a + b) / 2 + .008, PZ + .004), ((a + b) / 2 - .008, PZ + .004)], .003) for a, b in zip(CYL_Y, CYL_Y[1:])], 'gasket', .0001))
part('in_manifold_bolts', *[o for k, (y, z) in enumerate(FB) for o in (([nut((PX - .0148, y, z), -X, .008), cyl((PX + .016, y, z), (PX - .028, y, z), .004, 'zinc_yellow', 12), ring((PX - .0152, y, z), X, .0085, .0042, .001, 'zinc_yellow', 20, .0002)]) if k in (0, 4) else [bolt((PX - .0148, y, z), -X, .008, .030)])])
def b_brace():      # support from the front runners down to the block: a tapering alloy casting with a rib
    y1 = yy(.2505); P = smooth_path([(FOOT.x, FOOT.y, .5515), (-.252, .064, .528), (-.205, .082, .503), (-.150, .108, .498), (-.105, y1 - .004, .513), (-.068, y1, .533)], 5); n = len(P) - 1; sec = []
    for i, p in enumerate(P):
        t = i / n; T = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); N = Y.cross(T).normalized(); w = .024 - .006 * math.sin(math.pi * t); d = .005 + .012 * max(0, math.sin(math.pi * t)) ** .7; q = .0042
        sec.append([p + Y * a + N * b for a, b in ((-w, 0), (w, 0), (w, d), (w - q, d), (w - q, q), (-w + q, q), (-w + q, d), (-w, d))])
    bl = [(-.0694, yy(y), .533) for y in (.239, .262)]; b = cast([loft(sec, 'cast_alu'), plate(rr(.030, .052, .006), .008, FOOT + V((0, 0, -.0042)), X, Y), plate(rr(.044, .029, .008), .012, (-.063, y1, .533), Y, Z)], .0018, 3, 9000)
    cut(b, [cyl((x, y, .53), (x, y, .59), .0052, seg=16) for x, y, z in FEET] + [cyl((-.09, y, z), (-.04, y, z), .0052, seg=16) for x, y, z in bl] + [box(FOOT + V((0, 0, .0098)), (.06, .09, .020), bevel=0), box((-.0504, y1, .533), (.020, .09, .08), bevel=0)])
    part('in_manifold_brace', b); part('in_manifold_brace_bolts', *[bolt((x, y, z - .0082), -Z, .010, .024) for x, y, z in FEET], *[bolt(p, -X, .010, .030) for p in bl])
b_brace()

# ------------------------------------------------------------------------------------------------ throttle body: bore along y, shaft along x, cable wheel on the car's right, switch on the engine side
SY, YF, BR = -.137, -.181, .0275; YB = TF - .0008
def b_throttle():
    s = [cyl((TX, YF + .018, TZ), (TX, YB - .004, TZ), .0355, seg=48), plate(tbo(), .012, (0, YB - .006, 0), X, Z), cyl((TX - .056, SY, TZ), (TX + .045, SY, TZ), .0125, seg=24), box((TX, -.137, TZ + .034), (.074, .044, .014), bevel=.004), box((TX, -.137, TZ - .0392), (.086, .050, .012), bevel=.003)]
    s += [cyl((x, -.1545, z), (x, YB, z), .0092, seg=24) for x, z in TB_B]
    s += [tube([(TX - .026, SY, TZ + .026), (TX - .0460, SY - .001, TZ + .0480)], .0100, seg=22), box((TX + .036, SY, TZ), (.020, .054, .054), bevel=.004),                # oblique tower of the idle screw, pad of the switch
          box((TX - .040, SY, TZ + .002), (.016, .030, .040), bevel=.004),
          plate([(TX - .030, -.150), (TX - .030, -.176), (TX - .062, -.182), (TX - .072, -.176), (TX - .070, -.160), (TX - .046, -.146)], .0070, (0, 0, TZ - .018), X, Y, bevel=.0012)]                                       # arm that carries the dashpot's bracket and the stop screw
    b = cast(s, .0017, 4, 24000)
    lip = lathe([(0, .0315), (0, .0328), (.0015, .0342), (.003, .0342), (.0045, .0328), (.022, .0328), (.022, .029), (0, .029)], (TX, YF, TZ), Y, 64, 'mach_alu', closed=True); u = V((-.0200, -.001, .0220)).normalized(); tw = V((TX - .0460, SY - .001, TZ + .0480))
    cut(b, [cyl((TX, YF - .01, TZ), (TX, TF + .01, TZ), BR, seg=96), box((TX, TF + .0192, TZ), (.2, .04, .2), bevel=0), cyl((TX - .07, SY, TZ), (TX + .07, SY, TZ), .0048, seg=24), cyl((TX + .040, SY, TZ), (TX + .07, SY, TZ), .0120, seg=28),
            box((TX + .012, -.126, TZ + .0355), (.016, .034, .0060), bevel=.001), cyl(tw - u * .030, tw + u * .01, .0060, seg=18), box((TX - .020, -.137, TZ - .042), (.022, .014, .020), bevel=.002), box((TX + .018, -.137, TZ - .042), (.022, .014, .020), bevel=.002)] + [cyl((x, -.20, z), (x, -.10, z), .0044, seg=16) for x, z in TB_B] + [cyl((TX - .064, -.169, TZ - .03), (TX - .064, -.169, TZ), .0021, seg=12)])
    cap = lathe([(-.0010, .0062), (-.0010, .0108), (.0050, .0112), (.0062, .0106), (.0075, .0078), (.0130, .0074), (.0140, .0060), (.0140, 0), (.0120, 0), (.0100, .0056), (.0055, .0062)], tw, u, 28, 'black_plastic')
    part('in_tb_body', b, lip, cap, lathe([(-.024, 0), (-.024, .0035), (-.016, .0055), (-.002, .0055), (-.002, 0)], tw, u, 20, 'brass'), text('B6', (TX + .022, SY, TZ + .0406), .0070, X, Y, .0004, 'cast_alu'))
b_throttle()
shaft = cyl((TX - .082, SY, TZ), (TX + .062, SY, TZ), .0045, 'steel', 24, bevel=.0005); cut(shaft, [box((TX, SY - .0040, TZ), (.0545, .0075, .02), bevel=0)]); part('in_tb_shaft', shaft, box((TX - .0790, SY, TZ), (.006, .0072, .0072), 'steel', .0004))
PA = math.radians(-6); PN = V((0, -math.cos(PA), math.sin(PA))); PW = PN.cross(X)
part('in_tb_plate', loft([[V((TX, SY, TZ)) + PN * d + X * math.cos(TAU * k / 72) * (BR - .00025) + PW * math.sin(TAU * k / 72) * (BR / math.cos(PA) - .0003) for k in range(72)] for d in (.0001, .0019)], 'brass'))
part('in_tb_plate_screws', *[xf(screw((0, 0, 0), Z, .0036, .0065), frame(V((TX + k * .012, SY, TZ)) + PN * .0019, PN, X)) for k in (-1, 1)])
part('in_tb_bearings', *[ring((TX + x, SY, TZ), X, .0075, .0046, w, m, 24, .0003) for x, w, m in ((-.050, .007, 'steel'), (-.0550, .0025, 'rubber'), (.0430, .005, 'steel'))])
part('in_tb_spring', spring((TX - .0575, SY, TZ), (TX - .0745, SY, TZ), .0150, .0015, 9, 'steel', 8, ends=.5), cyl((TX - .057, SY, TZ), (TX - .0755, SY, TZ), .0110, 'black_plastic', 28))
def b_cam():
    c = V((TX - .0820, SY, TZ)); p = lambda r, d: (r * math.cos(math.radians(d)), r * math.sin(math.radians(d)))        # y-z plane, 0 = to the rear, 90 = up; the cable runs in below and hooks in at the front
    out = [p(.0275, d) for d in range(-100, -221, -8)] + [p(.0235, -232), p(.0190, -250), p(.0200, -290), p(.0230, -330), p(.0255, -360), p(.0275, -385), p(.0275, -400), p(.0275, -430), p(.0275, -452)]
    win = [round_poly([p(.0105, a), p(r_, a), p(r_, a + 38), p(.0105, a + 38)], r_ * .14, 4) for a, r_ in ((-205, .0205), (-120, .0205), (-30, .0195), (60, .0155))]
    o = [plate(out, .0018, c + X * dx, Y, Z, win + [(0, 0, .0036)], 'zinc_yellow', .0004) for dx in (-.0030, .0030)] + [plate([p(.0232, d) for d in range(-96, -216, -8)] + [p(.0190, -235), p(.0175, -290), p(.0190, -340), p(.0232, -385), p(.0232, -420), p(.0232, -450)], .0042, c, Y, Z, win + [(0, 0, .0036)], 'zinc_yellow', .0002)]
    e = p(.0225, -208); o.append(cyl(c + V((-.005, e[0], e[1])), c + V((.005, e[0], e[1])), .0034, 'zinc', 16, bevel=.0004))
    return join(o + [nut(c - X * .0040, -X, .006), ring(c - X * .0042, X, .0080, .0040, .0010, 'zinc_yellow', 24, .0002), box(c + V((.0080, -.0300, -.0040)), (.0170, .0060, .0100), 'zinc_yellow', .0006), box(c + V((.0010, -.0275, -.0040)), (.0040, .0110, .0100), 'zinc_yellow', .0005)])
part('in_tb_cam', b_cam()); CAMC = V((TX - .0820, SY, TZ)); on = lambda d, r=.0235: CAMC + V((0, r * math.cos(math.radians(d)), r * math.sin(math.radians(d))))
part('in_tb_stop', bolt((TX - .0640, -.1690, TZ - .0040), Z, .004, .030, 'zinc_yellow', False), nut((TX - .0640, -.1690, TZ - .0125), Z, .004, 'zinc_yellow'))
part('in_tb_gasket', plate(tbo(), .0008, (0, TF - .0004, 0), X, Z, [(TX, TZ, .0288), [(TX + .0035, TZ + .0325), (TX + .0205, TZ + .0325), (TX + .0205, TZ + .0385), (TX + .0035, TZ + .0385)]] + [(x, z, .0047) for x, z in TB_B], 'gasket', .0001))
part('in_tb_bolts', *[o for x, z in TB_B for o in ([bolt((x, -.1547, z), -Y, .008, .058)] if z > TZ else [nut((x, -.1547, z), -Y, .008), cyl((x, -.1680, z), (x, -.098, z), .004, 'zinc_yellow', 14, bevel=.0005)])])
def b_dashpot():     # diaphragm can that lets the throttle close slowly
    a = V((-.10, -.12, 1)).normalized(); c = V((-.2985, -.1800, .6820)); L = lambda pr, m, cl=False: lathe(pr, c, a, 48, m, closed=cl)
    part('in_dashpot', L([(-.0020, .0030), (-.0020, .0165), (0, .0190), (.0060, .0215), (.0075, .0232), (.0098, .0232), (.0110, .0212), (.0165, .0185), (.0195, .0130), (.0240, .0095), (.0270, .0080), (.0280, .0055), (.0280, .0020), (.0262, .0020), (.0255, .0065), (.0180, .0115), (.0150, .0170), (.0095, .0200), (.0060, .0198), (.0012, .0178), (.0002, .0030)], 'zinc_yellow', True), cyl(c + a * .0278, c + a * .0290, .0036, 'black_plastic', 20),
         cyl(c - a * .0260, c - a * .0018, .0048, 'zinc_yellow', 20), nut(c - a * .0130, -a, .010, 'zinc_yellow'), plate([(-.310, .655), (-.288, .655), (-.286, .6695), (-.310, .6695)], .0024, (0, -.1740, 0), X, Z, (), 'zinc_yellow', .0004), plate(rr(.030, .026, .006), .0024, c - a * .0140, X, (0, 1, .12), [(0, 0, .0052)], 'zinc_yellow', .0004), box((-.2870, -.1700, .6590), (.022, .012, .0024), 'zinc_yellow', .0005), bolt((-.2860, -.1755, .6550), -Y, .005, .012, 'zinc_yellow'))
    part('in_dashpot_diaphragm', L([(.0072, .0040), (.0072, .0130), (.0050, .0165), (.0078, .0215), (.0086, .0215), (.0060, .0165), (.0080, .0130), (.0080, .0040)], 'rubber', True), cyl(c + a * .0080, c + a * .0092, .0115, 'steel', 30), cyl(c - a * .0320, c + a * .0080, .0024, 'steel', 14), spring(c + a * .0095, c + a * .0230, .0068, .0010, 4, 'steel', 8))
b_dashpot()
def b_switch():      # throttle switch: flat black box with two contacts, IDL and POW, worked by the shaft
    x0 = TX + .0462; y0, z0 = SY, TZ; q = q_
    ol = round_poly([(y0 - .030, z0 - .020), (y0 - .016, z0 - .031), (y0 + .016, z0 - .031), (y0 + .030, z0 - .016), (y0 + .030, z0 + .018), (y0 + .018, z0 + .031), (y0 - .016, z0 + .031), (y0 - .030, z0 + .018)], .004)
    h = plate(ol, .0190, (x0 + .0095, 0, 0), Y, Z, (), q, .0012); cut(h, [plate(rr(.050, .050, .006), .0165, (x0 + .0060, y0, z0), Y, Z, (), q, 0)])
    part('in_tps', h, *[plate(rr(.016, .014, .004), .0040, (x0 + .0020, y0 + a, z0 + b), Y, Z, [(0, 0, .0024)], q, .0005) for a, b in ((-.010, .0360), (.010, -.0360))], *[screw((x0 + .0040, y0 + a, z0 + b), X, .0042, .014, 'zinc') for a, b in ((-.010, .0360), (.010, -.0360))], box((x0 + .0100, y0 - .0300, z0 + .004), (.0150, .0180, .020), q, .0020), sock((x0 + .0100, y0 - .0350, z0 + .004), -Y, X, 3, .0200, .0125, .018), text('L', (x0 + .01905, y0 + .006, z0 + .004), .009, Y, Z, .0003, 'label_white'))
    part('in_tps_track', plate(rr(.044, .040, .004), .0014, (x0 + .0118, y0, z0), Y, Z, [(0, 0, .006)], 'natural_plastic', .0002), *[tube([(x0 + .0108, y0 + a, z0 + .017), (x0 + .0108, y0 + a * .8, z0 + .002), (x0 + .0100, y0 + a * .8, z0 - .012)], .0007, 'brass', 8) for a in (-.016, -.008, .008)])
    part('in_tps_wiper', cut(cyl((x0 + .0006, y0, z0), (x0 + .0100, y0, z0), .0092, 'white_plastic', 32, bevel=.0005), [cyl((x0 - .001, y0, z0), (x0 + .0120, y0, z0), .0046, seg=20)]), plate([(y0 - .0045, z0 + .008), (y0 + .0045, z0 + .008), (y0 + .003, z0 + .0165), (y0 - .003, z0 + .0165)], .0022, (x0 + .0070, 0, 0), Y, Z, (), 'white_plastic', .0004), box((x0 + .0090, y0 - .002, z0 + .0145), (.0014, .0090, .0024), 'brass', .0003))
b_switch()

# ------------------------------------------------------------------------------------------------ idle valve under the throttle body: coil lying forward, wax valve beside it, both in one casting
IC = V((TX + .014, -.146, .6005)); IWC = V((TX - .020, -.137, .6010))         # coil's axis point, wax valve's axis point; both axes run along y
def b_bac():
    s = [box((TX, -.137, .6215), (.086, .052, .009), bevel=.003), cyl(IC, IC + Y * .034, .0195, seg=40), cyl(IWC - Y * .016, IWC + Y * .026, .0150, seg=32), box((TX - .002, -.134, .611), (.060, .036, .018), bevel=.004), tube(smooth_path([(TX - .022, -.137, .598), (TX - .040, -.142, .598), (TX - .052, -.152, .606), (TX - .056, -.166, .620)], 5), .0125, seg=22), cyl(IWC + V((0, .020, 0)), IWC + V((0, .036, 0)), .0080), cyl(IWC + V((-.006, -.012, -.004)), IWC + V((-.006, -.026, -.004)), .0080)]
    bs = ((TX - .036, -.118), (TX + .036, -.118), (TX - .034, -.158), (TX + .037, -.158)); s += [cyl((x, y, .612), (x, y, .6255), .0062) for x, y in bs]
    b = cast(s, .0017, 4, 17000); pth = smooth_path([(TX - .012, -.137, .598), (TX - .030, -.139, .598), (TX - .040, -.142, .598), (TX - .052, -.152, .606), (TX - .056, -.166, .620), (TX - .057, -.172, .628)], 5)
    cut(b, [cyl(IC - Y * .04, IC, .0215, seg=40), cyl(IC - Y * .01, IC + Y * .024, .0140, seg=32), cyl(IWC - Y * .010, IWC + Y * .020, .0105, seg=28), tube(pth, .0088, seg=18), box((TX, -.137, .651), (.2, .1, .0502), bevel=0), box((TX - .020, -.137, .618), (.020, .013, .024), bevel=.002), box((TX + .016, -.128, .618), (.020, .013, .020), bevel=.002), cyl(IWC + Y * .018, IWC + Y * .05, .0046, seg=14), cyl(IWC + V((-.006, -.030, -.004)), IWC + V((-.006, 0, -.004)), .0046, seg=14)] + [cyl((x, y, .60), (x, y, .64), .0029, seg=12) for x, y in bs])
    e = pth[-3]; T = (pth[-3] - pth[-4]).normalized(); part('in_bac_body', b, lathe([(0, .0086), (0, .0112), (.020, .0112), (.0225, .0122), (.0245, .0122), (.0280, .0110), (.0280, .0086)], e - T * .004, T, 28, 'zinc_yellow', closed=True), tube([IWC + Y * .030, IWC + Y * .054], .0047, 'zinc_yellow', 16, wall=.001), tube([IWC + V((-.006, -.020, -.004)), IWC + V((-.006, -.044, -.004))], .0047, 'zinc_yellow', 16, wall=.001))
    part('in_bac_gasket', plate(rr(.086, .052, .004), .0009, (TX, -.137, .62645), X, Y, [[(-.0305, -.007), (-.0095, -.007), (-.0095, .007), (-.0305, .007)], [(.0055, .002), (.0265, .002), (.0265, .016), (.0055, .016)]] + [(x - TX, y + .137, .0031) for x, y in bs], 'rubber', .0001)); part('in_bac_screws', *[screw((x, y, .6118), -Z, .0055, .022, 'zinc') for x, y in bs])
    c, a = IC, -Y
    part('in_bac_case', lathe([(0, .0140), (0, .0205), (.002, .0212), (.026, .0212), (.029, .0200), (.030, .012), (.0325, .0115), (.0325, 0), (.0310, 0), (.0285, .0105), (.0275, .0185), (.026, .0198), (.003, .0198), (.003, .0140)], c, a, 48, 'black_paint', closed=True), box(c + V((.010, -.014, .017)), (.018, .014, .012), 'black_plastic', .002), sock(c + V((.0125, -.014, .0195)), (.55, -.45, .70), Y, 2, .019, .013, .018))
    part('in_bac_coil', ring(c + a * .0140, a, .0170, .0082, .018, 'copper', 40, .001), *[ring(c + a * d, a, .0182, .0074, .0018, 'natural_plastic', 40, .0003) for d in (.0042, .0238)], ring(c + a * .0140, a, .0082, .0070, .020, 'natural_plastic', 32, .0002))
    part('in_bac_plunger', lathe([(-.0220, 0), (-.0220, .0062), (-.002, .0062), (-.001, .0022), (.0080, .0022), (.0090, .0080), (.0150, .0080), (.0180, .0045), (.0180, 0)], c, Y, 32, 'steel'), ring(c + Y * .0125, Y, .0090, .0075, .0014, 'rubber', 28, .0004)); part('in_bac_spring', spring(c + Y * .0183, c + Y * .0238, .0050, .0009, 3, 'steel', 8))
    w = IWC; part('in_bac_wax', cyl(w + Y * .006, w + Y * .0190, .0090, 'brass', 28, bevel=.001), cyl(w - Y * .004, w + Y * .008, .0022, 'steel_polished', 14), lathe([(-.0090, 0), (-.0090, .0045), (-.006, .0085), (-.003, .0085), (-.003, 0)], w, Y, 28, 'steel'), spring(w - Y * .0025, w + Y * .0055, .0068, .0009, 3, 'steel', 8))
    return e + T * .022, T
BACI, BACT = b_bac()

# ------------------------------------------------------------------------------------------------ air valve on the plenum: extra air while the engine is cold, worked by wax in the cooling water
def b_airvalve():
    x0 = AVX + .0010; s = [plate(rr(.070, .046, .011), .0085, (x0 + .0043, AVY, AVZ), Y, Z), cyl((x0 + .0170, AVY + .036, AVZ), (x0 + .0170, AVY - .046, AVZ), .0165, seg=36), box((x0 + .008, AVY, AVZ), (.016, .058, .034), bevel=.003), cyl((x0 + .0170, AVY - .034, AVZ), (x0 + .0170, AVY - .066, AVZ + .002), .0145, r2=.0120, seg=30), cyl((x0 + .0170, AVY - .050, AVZ + .004), (x0 + .0190, AVY - .050, AVZ + .020), .0085, seg=20), cyl((x0 + .020, AVY - .058, AVZ + .003), (x0 + .041, AVY - .063, AVZ + .008), .0080, seg=20)]
    s += [cyl((x0, AVY + a, AVZ + b), (x0 + .030, AVY + a, AVZ + b), .0088, seg=22) for a, b in AVB]; b_ = cast(s, .0017, 4, 16000)
    cut(b_, [box((x0 - .05, AVY, AVZ), (.1, .1, .08), bevel=0), cyl((x0 + .0170, AVY + .031, AVZ), (x0 + .0170, AVY - .034, AVZ), .0125, seg=32), cyl((x0 + .0170, AVY - .030, AVZ), (x0 + .0170, AVY - .080, AVZ + .003), .0070, seg=24), cyl((x0 + .020, AVY - .057, AVZ + .003), (x0 + .060, AVY - .0675, AVZ + .0125), .0045, seg=14), cyl((x0 + .0190, AVY - .050, AVZ + .012), (x0 + .0192, AVY - .050, AVZ + .024), .0042, seg=16)]
        + [plate(round_poly([(k * .0140 - .0105, -.0130), (k * .0140 + .0105, -.0130), (k * .0140 + .0105, .0130), (k * .0140 - .0105, .0130)], .010), .030, (x0 + .001, AVY, AVZ), Y, Z) for k in (-1, 1)] + [cyl((x0 - .01, AVY + a, AVZ + b), (x0 + .05, AVY + a, AVZ + b), .0033, seg=14) for a, b in AVB])
    n1, n2 = V((x0 + .0170, AVY - .0620, AVZ + .0018)), V((x0 + .0380, AVY - .0624, AVZ + .0073)); d2 = V((.021, -.005, .005)).normalized()
    part('in_air_valve', b_, tube([n1, n1 - Y * .026], .0057, 'zinc', 18, wall=.0011), tube(fillet_path([n2, n2 + d2 * .012, n2 + d2 * .012 + V((.002, -.018, -.004))], .008), .0057, 'zinc_yellow', 18, wall=.0011))
    part('in_air_valve_gasket', tube([(AVX + .0006, AVY + a, AVZ + b) for a, b in round_poly([(-.026, -.0145), (.026, -.0145), (.026, .0145), (-.026, .0145)], .0125, 8)], .0010, 'rubber', 8, closed=True))
    part('in_air_valve_bolts', *[bolt((x0 + .0302, AVY + a, AVZ + b), X, .006, .040) for a, b in AVB])
    w = V((x0 + .0170, AVY, AVZ)); part('in_air_valve_slide', lathe([(-.0060, .0030), (-.0060, .0122), (.0040, .0122), (.0040, .0030)], w, Y, 32, 'steel', closed=True), cyl(w - Y * .0290, w + Y * .0240, .0029, 'steel_polished', 16), ring(w + Y * .0225, Y, .0110, .0030, .0020, 'steel', 28, .0003)); part('in_air_valve_spring', spring(w + Y * .0045, w + Y * .0212, .0085, .0012, 4, 'steel', 8))
    part('in_air_valve_wax', cyl(w - Y * .0560, w - Y * .0350, .0060, 'brass', 24, bevel=.001), cyl(w - Y * .0360, w - Y * .0300, .0100, 'brass', 28, bevel=.0008))
    return n1 - Y * .024, n2 + d2 * .012 + V((.002, -.018, -.004)), V((.002, -.018, -.004)).normalized()
AV1, AV2, AV2D = b_airvalve()

# ------------------------------------------------------------------------------------------------ throttle cable: bracket on the manifold's boss
part('in_cable_bracket', plate(round_poly([(.010, .7375), (.035, .7375), (.035, .7290), (.032, .7030), (.012, .7030), (.010, .7290)], .003), .0028, (-.2934, 0, 0), Y, Z, [(.022, .731, .0030), (.022, .710, .0030)], 'black_paint', .0004), box((-.3000, .0345, .7180), (.0145, .0026, .0360), 'black_paint', .0006), plate(round_poly([(-.334, .696), (-.300, .696), (-.300, .728), (-.312, .728), (-.334, .722)], .004), .0028, (0, .0230, 0), X, Z, [[(-.3265, .7100 - .0055), (-.3155, .7100 - .0055), (-.3155, .7100 + .0055), (-.3265, .7100 + .0055)]], 'black_paint', .0005), box((-.3000, .0285, .7180), (.0028, .0135, .0200), 'black_paint', .0005), *[bolt((-.2950, .022, z), -X, .006, .014, 'black_paint') for z in (.731, .710)])
co = smooth_path([CBX + V((0, .028, .003)), (-.322, .100, .7190), (-.325, .185, .7230), (-.3160, .262, .7360), (-.2850, .325, .7600), (-.2300, .360, .7850), (-.140, .374, .799), (.000, .376, .800), (.110, .374, .798), (.205, .370, .788), (.242, .368, .762), (.264, .3795, .737), (.278, .391, .722), (.2875, .399, .7115)], 8)
part('in_cable_outer', tube(co, .0032, 'hose', 12), cyl(CBX - Y * .012, CBX + Y * .030, .0044, 'zinc_yellow', 16, bevel=.0005), *[nut(CBX + Y * y, s * Y, .0078, 'zinc_yellow') for y, s in ((-.0015, -1), (.0015, 1))], cyl(CBX + Y * .022, CBX + Y * .040, .0050, 'zinc_yellow', 16, bevel=.0008), ring((.278, .391, .722), (.024, .020, -.026), .0125, .0034, .003, 'rubber', 24, .0008), ring((.278, .391, .722), (.024, .020, -.026), .0092, .0034, .009, 'rubber', 24, .0008), cyl(CBX - Y * .023, CBX - Y * .011, .0050, 'rubber', 16, r2=.0040))
part('in_cable_inner', tube([CBX - Y * .020, on(-68)] + [on(d) for d in range(-76, -209, -12)], .0009, 'steel', 8))

# ------------------------------------------------------------------------------------------------ fuel rail, injectors, regulator
FF, FR = V((-.345, -.014, .596)), V((-.345, .068, .596))                     # the body's pipes, feed and return
FPB = RC + Y * .2240 + AX * .0265; PD = IN                                   # foot of the regulator, its axis
def b_rail():
    m = 'steel_dark'; r = cyl(RC - Y * .046, RC + Y * .246, .0088, m, 32, bevel=.0010); cut(r, [cyl(RC - Y * .043, RC + Y * .243, .0070, seg=24)]); o = [r]
    for y in CYL_Y: o.append(lathe([(.056, .0067), (.056, .0084), (.0575, .0092), (.060, .0084), (.0700, .0084), (.0700, .0067)], ip(y, 0), AX, 28, m, closed=True))
    M3 = frame((0, 0, 0), AX, Y).to_3x3()
    for y, k in RP: c = rpost(y, 0); o += [plate(round_poly([(-.0110, -.0095), (.0110, -.0095), (.0110, .0210), (-.0110, .0210)], .005), .0050, c, Y, -IN, [(0, 0, .0045)], m, .0006), ring(c - AX * .0032, AX, .0082, .0036, .0020, 'black_plastic', 24, .0004)]
    f = smooth_path([RC + V((0, -.030, 0)) + IN * .004, RC + V((0, -.030, 0)) + IN * .024, RC + V((0, -.024, 0)) + IN * .032, RC + V((0, -.010, 0)) + IN * .030 - AX * .004, RC + V((0, -.006, 0)) + IN * .014 - AX * .016, RC + V((-.005, .004, -.022)), RC + V((-.009, .015, -.036)), (-.168, .018, .636)], 6)          # loop that quiets the fuel
    o += [tube(f, .0045, m, 16, wall=.0009), ring(f[-4], f[-1] - f[-4], .0056, .0044, .003, m, 16, .0003), plate(round_poly([(-.015, -.020), (.015, -.020), (.015, .0245), (-.015, .0245)], .007), .0060, FPB - PD * .0030 - AX * .0055, Y, AX, [(0, .0055, .0068)] + [(k * .0100, .0055 + k * .0135, .0024) for k in (-1, 1)], m, .0006), box(RC + Y * .2240 + AX * .012 - PD * .0030, (.0060, .024, .020), m, .0010, rot=frame((0, 0, 0), AX, PD).to_3x3())]
    part('in_rail', *o); part('in_rail_bolts', *[bolt(rpost(y, .0026), AX, .008, .026, 'zinc') for y, _ in RP]); return f[-1], (f[-1] - f[-4]).normalized()
FE, FD = b_rail()
inj(0)
for i in (1, 2, 3):
    for k in ('', 'seal_', 'coil_', 'needle_', 'spring_'): same(f'in_inj_{k}{i + 1}', f'in_inj_{k}1', Matrix.Translation((0, CYL_Y[i] - CYL_Y[0], 0)))
def b_fpr():
    c, a = FPB, PD; q = 'steel_dark'; L = lambda pr, m=q, cl=True, seg=44: lathe(pr, c, a, seg, m, closed=cl); nd = (-Y * .15 - X * .75 + Z * .1); nd = (nd - a * nd.dot(a)).normalized(); vp = c + a * .0265 + nd * .0150
    rp = smooth_path([c + a * .0070 - Y * .010, c + a * .0070 - Y * .022, (-.1755, .188, .7130), (-.1800, .1755, .7095), (-.1822, .1640, .6990), (-.1822, .1610, .6760)], 4)
    part('in_fpr', L([(-.0050, .0028), (-.0050, .0062), (.0002, .0062), (.0002, .0110), (.0030, .0110), (.0030, .0125), (.0100, .0135), (.0115, .0195), (.0130, .0208), (.0165, .0208), (.0180, .0195), (.0192, .0158), (.0330, .0150), (.0350, .0130), (.0355, 0), (.0342, 0), (.0336, .0122), (.0320, .0138), (.0190, .0146), (.0165, .0185), (.0120, .0183), (.0100, .0120), (.0040, .0110), (.0012, .0028)]),
         plate(round_poly([(-.0190, -.0070), (-.0060, -.0125), (.0190, .0000), (.0190, .0070), (.0060, .0125), (-.0190, .0000)], .004), .0030, c + a * .0018, (Y * .0100 + AX * .0135).normalized(), a.cross((Y * .0100 + AX * .0135).normalized()), (), q, .0005), barb(vp, nd, .0028, .018, q), *[bolt(c + Y * k * .0100 + AX * k * .0135 + a * .0034, a, .006, .012) for k in (-1, 1)], tube(rp, .0045, q, 16, wall=.0009))          # outlet pipe: along the rail on its outer side, then down past it
    part('in_fpr_diaphragm', L([(.0135, .0040), (.0135, .0110), (.0120, .0140), (.0135, .0182), (.0143, .0182), (.0128, .0140), (.0143, .0110), (.0143, .0040)], 'rubber'), cyl(c + a * .0143, c + a * .0156, .0100, 'steel', 32, bevel=.0004), cyl(c + a * .0122, c + a * .0135, .0085, 'steel', 32, bevel=.0004)); part('in_fpr_valve', cyl(c + a * .0077, c + a * .0123, .0034, 'steel_polished', 24, bevel=.0006), ring(c + a * .0055, a, .0045, .0024, .0040, 'brass', 24, .0004), ring(c - a * .0024, a, .0070, .0055, .0020, 'rubber', 24, .0006)); part('in_fpr_spring', spring(c + a * .0157, c + a * .0340, .0072, .0017, 4, 'steel', 8))
    return vp + nd * .014, nd, rp[-1], (rp[-1] - rp[-3]).normalized()
VP, VPD, RT, RTD = b_fpr()

# ------------------------------------------------------------------------------------------------ coils behind the head: two blocks side by side in a black sheet holder; the wire numbers stand on the leads
CCX, CP = .0410, .3240; EARL, EARR = V((.120, .291, .7215)), V((-.124, .272, .7215))
TW = {3: CCX - .0450, 2: CCX - .0150, 1: CCX + .0150, 4: CCX + .0450}; TY, TTZ = CP - .0165, .7640
def b_coils():
    q = 'black_paint'; ol = round_poly([(CCX - .066, .668), (CCX + .000, .668), (CCX + .006, .660), (CCX + .006, .636), (CCX + .036, .636), (CCX + .036, .650), (CCX + .066, .668), (CCX + .076, .748), (CCX + .054, .7775), (CCX - .054, .7775), (CCX - .078, .748)], [.010, .004, .003, .010, .010, .004, .010, .012, .020, .020, .012])
    win = [[(CCX + k * .031 + a, b) for a, b in ((-.0215, .678), (.0215, .678), (.0215, .7275), (-.0215, .7275))] for k in (-1, 1)]; o = [plate(ol, .0018, (0, CP, 0), X, Z, win + [(.062, .6445, .0085)], q, .0005)]
    arm = lambda x, dx, e: [loft([[(x + dx * t, y, z0 if dx > 0 else max(z0, .7245 - .003 * (t > .9))), (x + dx * t, y, z1), (x + dx * t + .0018, y, z1), (x + dx * t + .0018, y, z0 if dx > 0 else max(z0, .7245 - .003 * (t > .9)))] for t, y, z0, z1 in ((0, CP, .708, .750), (.5, (CP + e.y) / 2, .716, .744), (1, e.y + .006, .7215, .738))], q), plate(rr(.030, .026, .007), .0022, e + V((-dx * .10, 0, .0012)), X, Y, [(dx * .10, 0, .0044)], q, .0005), box(e + V((-dx * .10, .0105, .0070)), (.026, .0020, .0130), q, .0005)]
    o += arm(CCX + .0755, .034, EARL) + arm(CCX - .0790, -.074, EARR) + [ring((.062, CP, .6445), Y, .0125, .0066, .0090, 'rubber', 28, .0010), ring((.062, CP, .6445), Y, .0064, .0043, .0100, 'zinc', 20, .0002), ring((.062, .3099, .6445), Y, .0070, .0043, .0180, 'zinc', 20, .0004)]
    o += [bolt(e + Z * .0024, Z, .008, .020) for e in (EARL, EARR)] + [bolt((.062, CP + .0052, .6445), Y, .008, .038)]
    clipx = V((-.096, .291, .7560)); o += [box(clipx + V((-.012, -.012, -.018)), (.0022, .030, .030), q, .0006), box(clipx + V((-.004, 0, .0000)), (.034, .024, .0020), q, .0006)]          # holder of the six-pin plug
    part('in_coil_bracket', *o)
    for name, k, num in (('in_coil_23', -1, '32'), ('in_coil_14', 1, '14')):
        x = CCX + k * .0300; b = 'black_plastic'
        s = cast([box((x, CP - .0085, .7030), (.0500, .0165, .0560), bevel=.005), box((x, CP + .0095, .7025), (.0410, .0205, .0470), bevel=.005)] + [cyl((x + j * .0150, TY, .722), (x + j * .0150, TY, .7480), .0088, seg=28) for j in (-1, 1)] + [box((x, TY, .7230), (.040, .0170, .0230), bevel=.003)], .0016, 3, 9000, b)
        cut(s, [box((x, CP + .0020, .7010), (.0360, .0300, .0410), bevel=.002)] + [cyl((x + j * .0150, TY, .7270), (x + j * .0150, TY, .76), .0060, seg=20) for j in (-1, 1)])
        yc = CP + .0020; lam = [plate([(-.0165, -.0195), (.0165, -.0195), (.0165, .0195), (-.0165, .0195)], .0011, (x, yc - .0060 + n * .00135, .7010), X, Z, [[(-.0115, -.0145), (-.0040, -.0145), (-.0040, .0145), (-.0115, .0145)], [(.0040, -.0145), (.0115, -.0145), (.0115, .0145), (.0040, .0145)]], 'steel', .0001, seg=1) for n in range(9)]
        part(name, s, *[cyl((x + j * .0150, TY, .7268), (x + j * .0150, TY, .7400), .0024, 'brass', 12, bevel=.0005) for j in (-1, 1)], *[screw((x + d, CP + .0009, z), Y, .0050, .010, 'zinc') for d, z in ((-.0225, .7345), (.0225, .6725))], *[text(n, (x - j * .0150, CP + .0012, .7600), .008, (-1, 0, 0), Z, .0003, 'label_white') for n, j in zip(num, (1, -1))])
        part(name + '_core', *lam); wd = lambda w, d, h, z, m, inn: plate(rr(w, d, .002), h, (x, yc, z), X, Y, [rr(*inn, .001)], m, .0004)
        part(name + '_primary', wd(.0140, .0170, .0270, .7010, 'copper', (.0086, .0140))); part(name + '_secondary', *[wd(.0216, .0212, .0045, .6898 + n * .0056, 'copper', (.0148, .0178)) for n in range(5)], *[wd(.0222, .0216, .0009, .6871 + n * .0056, 'natural_plastic', (.0146, .0174)) for n in range(6)], *[tube([(x + j * .0100, TY + .008, .7120), (x + j * .0150, TY, .7180), (x + j * .0150, TY, .7275)], .0008, 'copper', 8) for j in (-1, 1)])
b_coils()
def b_leads90():
    ya, yb = COMB['y']; zc = COMB['z']; sl = [(k - 1.5) * COMB['pitch'] for k in range(4)]; F = VALLEY_Z
    mid = {1: [(.0060, .060, .7362), (.0050, .085, .7382), (sl[2], ya, zc), (.0060, .160, .7360), (sl[2], yb, zc), (.0200, .234, .7500), (.0360, .2440, .7680), (.0480, .2540, .7735), (.0512, .2640, .7690)],
           2: [(sl[1], ya, zc), (-.0040, .160, .7355), (sl[1], yb, zc), (.0050, .240, .7480), (.0180, .262, .7650)],
           3: [(sl[0], yb, zc), (-.0130, .240, .7470), (-.0100, .262, .7640)], 4: [(.0170, .2470, .7400), (.0290, .2500, .7515), (.0420, .2510, .7585), (.0570, .2535, .7610), (.0690, .2600, .7625)]}          # No. 4 over the hump of the cover, No. 1 over No. 4
    nz = {1: (.12, .97, .19), 2: (-.05, .97, .19), 3: (-.22, .95, .19), 4: (.50, .80, .36)}; cn = {1: (-.12, -.95, .02), 2: (-.08, -.96, .02), 3: (-.08, -.96, .02), 4: (-.30, -.92, .0)}
    for n in (1, 2, 3, 4): lead(n, CYL_Y[n - 1], F, nz[n], (TW[n], TY, TTZ), cn[n], mid[n], n == 4)
b_leads90()

# ------------------------------------------------------------------------------------------------ air cleaner behind the left headlight; the airflow meter stands on its lid's upright face and blows forward
MCX, MCZ = .3060, .6880; YA, YO = .0110, -.142                                  # airflow meter: middle of its duct, rear and front face
MB = [(-.0405, .024), (.0405, .024), (-.0405, -.024), (.0405, -.024)]; OX, OZ = .3030, .6890      # its four studs; outlet's centre
X0, X1, Y0, Y1, ZS = .249, .4145, -.147, .100, .6280                            # outline of the box at its joint
def b_box():
    q = q_; o = loft([rrs(.5335, X0 + .030, X1 - .068, Y0 + .040, Y1 - .050, .018), rrs(.5370, X0 + .026, X1 - .067, Y0 + .035, Y1 - .046, .020), rrs(.5480, X0 + .022, X1 - .0655, Y0 + .0305, Y1 - .039, .020), rrs(.5570, X0 + .018, X1 - .0555, Y0 + .026, Y1 - .032, .020), rrs(.5660, X0 + .008, X1 - .0395, Y0 + .012, Y1 - .012, .016), rrs(ZS, X0 + .003, X1 - .003, Y0 + .003, Y1 - .003, .014)], q)
    i = loft([rrs(.5365, X0 + .030, X1 - .0695, Y0 + .040, Y1 - .049, .016), rrs(.5500, X0 + .0255, X1 - .0680, Y0 + .0345, Y1 - .042, .018), rrs(.5600, X0 + .0215, X1 - .0590, Y0 + .030, Y1 - .035, .018), rrs(.5690, X0 + .011, X1 - .0415, Y0 + .015, Y1 - .015, .014), rrs(ZS + .02, X0 + .006, X1 - .006, Y0 + .006, Y1 - .006, .012)], q)
    cut(o, box((.235, -.160, .5135), (.192, .200, .200), bevel=0)); cut(i, box((.2375, -.1575, .5160), (.192, .200, .200), bevel=0))          # shallow corner over the radiator hose, as on the 1.8
    PXX = .322; cut(o, [i, cyl((PXX, Y1 - .07, .588), (PXX, Y1 + .04, .588), .0305, seg=40)]); XM, YM = (X0 + X1) / 2, (Y0 + Y1) / 2; W, L = X1 - X0, Y1 - Y0
    e = [plate(rr(W + .010, L + .012, .014), .0060, (XM, YM, ZS), X, Y, [rr(W - .016, L - .012, .010)], q, .0008), tube([(PXX, Y1 + d, .588) for d in (-.060, -.010, .006, .021, .034)], .0335, q, 40, wall=.0026), ring((PXX, Y1 + .0312, .588), Y, .0352, .0330, .004, q, 40)]
    for k in range(7): y = Y0 + .034 + k * .0290; e.append(box((X0 + .0050, y, ZS - (.030 if y > -.055 else .013)), (.0060, .0024, .046 if y > -.055 else .012), q, .0005, 1))
    for k in range(5): x = X0 + .030 + k * .028; e.append(box((x, Y0 + .0055, ZS - (.030 if .333 < x < .365 else .013)), (.0024, .0060, .046 if .333 < x < .365 else .012), q, .0005, 1))
    fe = [((X1 + .009, -.084, .6235), (X1 - .006, -.084)), ((X1 - .0645, Y0 - .012, .5400), (X1 - .0645, Y0 + .040)), ((X0 + .022, Y1 + .012, .6160), (X0 + .022, Y1 - .006))]
    e += [plate(rr(.030, .034, .008), .0050, V(p) , X, Y, [(0, 0, .0085)], q, .0008) for p, _ in fe] + [box(((fe[0][0][0] + fe[0][1][0]) / 2 - .003, -.084, .612), (.016, .028, .018), q, .002), plate([(Y0 + .050, .5380), (Y0 + .040, .5600), (Y0 - .010, .5425), (Y0 - .010, .5380)], (.026), (X1 - .0645, 0, 0), Y, Z, (), q, .001), box((X0 + .022, Y1 - .001, .609), (.026, .012, .012), q, .002)]
    part('in_box_lower', o, *e); rb = []
    for (x, y, z), _ in fe: rb += [lathe([(-.007, .004), (-.007, .012), (-.003, .012), (-.0028, .0083), (.0028, .0083), (.003, .012), (.007, .012), (.007, .004)], (x, y, z), Z, 24, 'rubber', closed=True), bolt((x, y, z + .0080), Z, .006, .026), ring((x, y, z + .0073), Z, .0115, .0032, .0014, 'zinc', 24, .0003)]
    part('in_box_mounts', *rb); n = 42; vs, fs = [], []
    for k in range(2 * n + 1): y = Y0 + .0165 + (L - .033) * k / (2 * n); z = ZS + .0095 if k % 2 else ZS - .0062; vs += [(X0 + .018, y, z), (X1 - .018, y, z)]
    for k in range(2 * n): fs.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    pl = new('pleat', vs, fs, 'white_plastic'); mod(pl, 'SOLIDIFY', thickness=.0008)
    part('in_box_filter', pl, plate(rr(W - .0165, L - .0125, .010), .0085, (XM, YM, ZS + .0040), X, Y, [rr(W - .032, L - .035, .006)], 'gasket', .0015), plate(rr(W - .024, L - .027, .006), .0160, (XM, YM, ZS + .0010), X, Y, [rr(W - .030, L - .033, .005)], 'white_plastic', .0003), *[box((XM + d, YM, ZS + .0090), (.0025, L - .034, .0016), 'gasket', .0004) for d in (-.038, .038)])
    # lid: flat and finned round the edge, a high box at the rear whose upright front face carries the meter
    zl = ZS + .0045; H0, H1 = .012, Y1 - .006
    hump = lambda g, z0: loft([rrs(z0, .262 + g, .372 - g, H0 + g, H1 - g, .010), rrs(.700, .264 + g, .370 - g, H0 + g, H1 - .006 - g, .010), rrs(.722 - g * .5, .267 + g, .366 - g, H0 + g, H1 - .018 - g, .010), rrs(.7400 - g, .276 + g, .356 - g, H0 + g, H1 - .044 - g, .008)], q)
    s = cast([loft([rrs(zl, X0 + .001, X1 - .001, Y0 + .001, Y1 - .001, .014), rrs(zl + .007, X0 + .004, X1 - .004, Y0 + .004, Y1 - .004, .014), rrs(zl + .011, X0 + .010, X1 - .010, Y0 + .010, Y1 - .010, .012)], q), hump(0, zl + .004), plate(rr(.098, .066, .006), .010, (MCX, H0 + .0056, MCZ), X, Z)], .0021, 3, 16000, q)
    cut(s, [loft([rrs(zl - .03, X0 + .004, X1 - .004, Y0 + .004, Y1 - .004, .012), rrs(zl + .0055, X0 + .007, X1 - .007, Y0 + .007, Y1 - .007, .012), rrs(zl + .0080, X0 + .012, X1 - .012, Y0 + .012, Y1 - .012, .010)], q), hump(.0032, zl - .01), box((MCX, H0 - .0540, MCZ), (.2, .1, .09), bevel=0), box((MCX, H0, MCZ), (.064, .05, .044), bevel=.003)] + [cyl((MCX + a, H0 - .02, MCZ + b), (MCX + a, H0 + .02, MCZ + b), .0032, seg=12) for a, b in MB])
    e = [plate(rr(W + .010, L + .012, .014), .0050, (XM, YM, ZS + .0056), X, Y, [rr(W - .016, L - .012, .010)], q, .0008)]
    for k in range(6): x = .278 + k * .0165; e.append(box((x, H1 - .010, .690), (.0024, .012, .060), q, .0006, 1))
    for k in range(9): y = Y0 + .024 + k * .0260; e += [box((X0 + .010, y, zl + .0055), (.0150, .0024, .0130), q, .0005, 1), box((X1 - .010, y, zl + .0055), (.0150, .0024, .0130), q, .0005, 1)]
    for k in range(6): e.append(box((X0 + .034 + k * .025, Y0 + .010, zl + .0055), (.0024, .0150, .0130), q, .0005, 1))
    for x, y in ((X0 + .002, -.010), (X0 + .003, -.113), (X1 - .006, -.141), (X1 - .004, .052), (.293, Y1 + .001)): e += [cyl((x, y, ZS - .012), (x, y, ZS + .0170), .0088, q, 20, bevel=.001), bolt((x, y, ZS + .0170), Z, .006, .026, 'zinc')]
    part('in_box_lid', s, *e)
b_box()
def b_afm():
    al = 'cast_alu'; PV_ = V((.3400, -.050)); up = .7180                      # the flap's pivot (x, y), top of the casting
    ch = lambda r, a0, a1, n=14: [(PV_.x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), PV_.y + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    out = plate([(.268, -.090)] + ch(.0640, -52, 72) + [(.338, YA - .004), (.268, YA - .004)], .060, (0, 0, MCZ), X, Y, (), al, .003)
    s = cast([out, plate(rr(.100, .068, .007), .010, (MCX, YA - .005, MCZ), X, Z), loft([[(MCX - .002 + .040 * math.copysign(abs(math.cos(TAU * k / 40)) ** .5, math.cos(TAU * k / 40)), -.084, MCZ + .030 * math.copysign(abs(math.sin(TAU * k / 40)) ** .5, math.sin(TAU * k / 40))) for k in range(40)], [(OX + .0405 * math.cos(TAU * k / 40), -.122, OZ + .0395 * math.sin(TAU * k / 40)) for k in range(40)], [(OX + .0400 * math.cos(TAU * k / 40), YO + .004, OZ + .0400 * math.sin(TAU * k / 40)) for k in range(40)]], al),
              box((.3190, -.0420, .7160), (.088, .084, .010), bevel=.004), box((.3620, -.126, .690), (.020, .022, .020), bevel=.003), box((.2620, -.110, .7040), (.014, .020, .014), bevel=.003)], .0021, 3, 22000, al)
    sec = plate(ch(.0560, -44, 64) + [(PV_.x, PV_.y + .012), (PV_.x - .004, PV_.y - .008)], .048, (0, 0, MCZ), X, Y, (), al, 0)
    cut(s, [box((MCX - .003, -.040, MCZ), (.060, .130, .048), bevel=.003), sec, cyl((PV_.x, PV_.y, MCZ - .0238), (PV_.x, PV_.y, MCZ + .0238), .0068, seg=28), loft([[(MCX - .003 + .030 * math.copysign(abs(math.cos(TAU * k / 40)) ** .5, math.cos(TAU * k / 40)), -.095, MCZ + .024 * math.copysign(abs(math.sin(TAU * k / 40)) ** .5, math.sin(TAU * k / 40))) for k in range(40)], [(OX + .0355 * math.cos(TAU * k / 40), -.124, OZ + .0350 * math.sin(TAU * k / 40)) for k in range(40)], [(OX + .0355 * math.cos(TAU * k / 40), YO - .02, OZ + .0355 * math.sin(TAU * k / 40)) for k in range(40)]], al), box((MCX, YA + .05, MCZ), (.2, .1, .2), bevel=0), box((OX, YO - .05, OZ), (.2, .1, .2), bevel=0), cyl((PV_.x, PV_.y, .650), (PV_.x, PV_.y, .74), .0050, seg=20), box((.3190, -.0420, .7180), (.074, .072, .0080), bevel=.002)] + [cyl((MCX + a, YA - .02, MCZ + b), (MCX + a, YA + .01, MCZ + b), .0028, seg=12) for a, b in MB])
    part('in_maf_body', s, ring((OX, YO + .0055, OZ), Y, .0420, .0398, .003, al, 48, .0008), bolt((.3620, -.1372, .690), -Y, .006, .012), text('S', (.292, -.0960, .7125), .010, X, (0, .97, .25), .0006, al), plate(rr(.030, .020, .001), .0003, (.306, -.0905, .7035), X, (0, .85, .53), (), 'label_white', .0001))
    part('in_maf_seal', plate(rr(.098, .066, .006), .0010, (MCX, YA + .0005, MCZ), X, Z, [rr(.062, .046, .003)] + [(a, b, .0033) for a, b in MB], 'gasket', .0001)); part('in_maf_bolts', *[o for a, b in MB for o in (cyl((MCX + a, YA - .016, MCZ + b), (MCX + a, YA + .0220, MCZ + b), .0028, 'zinc_yellow', 14), nut((MCX + a, YA + .0080, MCZ + b), Y, .006, 'zinc_yellow'))])
    zc = .7180; cv = cast([plate(round_poly([(.276, -.082), (.366, -.082), (.374, -.060), (.374, -.004), (.276, -.004)], .010), .036, (0, 0, zc + .0175), X, Y, (), q_, .003), box((.272, -.034, zc + .0170), (.016, .040, .028), q_, .003)], .0018, 2, 9000, q_); cut(cv, [plate(round_poly([(.2795, -.0785), (.364, -.0785), (.3705, -.0590), (.3705, -.0075), (.2795, -.0075)], .008), .036, (0, 0, zc + .0140), X, Y)])
    part('in_maf_cover', cv, plate(round_poly([(.284, -.076), (.362, -.076), (.368, -.058), (.368, -.010), (.284, -.010)], .008), .0012, (0, 0, zc + .0359), X, Y, (), q_, .0005), sock((.2650, -.0340, zc + .0170), -X, Z, 7, .0420, .0150, .022), *[screw((x, y, zc + .0364), Z, .004, .016, 'zinc') for x, y in ((.290, -.0665), (.360, -.016))])
    p3 = V((PV_.x, PV_.y, 0)); m1 = plate([(-.0600, -.0012), (0, -.0012), (0, .0012), (-.0600, .0012)], .0465, p3 + Z * MCZ, V((math.cos(.10), -math.sin(.10), 0)), V((math.sin(.10), math.cos(.10), 0)), (), al, .0004)
    part('in_maf_flap', m1, plate([(0, -.0012), (.0540, -.0012), (.0540, .0012), (0, .0012)], .0465, p3 + Z * MCZ, V((math.cos(.60), -math.sin(.60), 0)), V((math.sin(.60), math.cos(.60), 0)), (), al, .0004), cyl(p3 + Z * (MCZ - .0232), p3 + Z * (MCZ + .0232), .0062, al, 24), cyl(p3 + Z * .6615, p3 + Z * .7475, .0030, 'steel_polished', 16))
    wh = V((PV_.x, PV_.y, .7260)); T = 40; part('in_maf_wheel', plate([(r * math.cos(TAU * (k + f) / T), r * math.sin(TAU * (k + f) / T)) for k in range(T) for f, r in ((0, .0205), (.25, .0225), (.5, .0225), (.75, .0205))], .0022, wh, X, Y, [(0, 0, .0032)], 'natural_plastic', .0001, seg=1), ring(wh + Z * .0060, Z, .0080, .0031, .0100, 'natural_plastic', 28, .0005))
    sp = [wh + V((r * math.cos(a), r * math.sin(a), .0040)) for a, r in [(k * TAU / 24, .0085 + .0095 * k / 96) for k in range(97)]]; part('in_maf_spring', tube(sp, .0006, 'steel', 6))
    part('in_maf_board', plate(rr(.0300, .0440, .003), .0012, (.3010, -.0450, .7235), X, Y, (), 'pcb', .0002), *[tube([wh + V((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), -.0018 - 0)) for a in range(150, 239, 8)], .0007, m, 6) for r, m in ((.0300, 'black_paint'), (.0265, 'brass'))], *[box((.2830, -.0500 + k * .0048, .7262), (.0060, .0012, .0040), 'brass', .0002, 1) for k in range(7)])
    part('in_maf_wiper', box(wh + V((-.0142, .0066, .0060)), (.0300, .0040, .0020), 'natural_plastic', .0004, rot=Matrix.Rotation(math.radians(-25), 3, 'Z')), tube([wh + V((-.0253, .0118, .0055)), wh + V((-.0275, .0128, .0010)), wh + V((-.0265, .0124, -.0008))], .0005, 'brass', 6))
    part('in_maf_contact', tube([wh + V((-.030, .014, .0040)), wh + V((-.010, .0265, .0040)), wh + V((.004, .0268, .0040))], .0006, 'brass', 6), tube([wh + V((-.030, .018, .0040)), wh + V((-.008, .0295, .0040)), wh + V((.002, .0290, .0040))], .0006, 'brass', 6), box(wh + V((-.0320, .0160, .0040)), (.0060, .0090, .0080), 'white_plastic', .0006), *[cyl(wh + V((.002, y, .0040)), wh + V((.002, y + .0008, .0040)), .0014, 'steel_polished', 12) for y in (.0272, .0282)])
    part('in_maf_iat', lathe([(0, 0), (.0004, .0012), (.002, .0019), (.0045, .0019), (.0055, .0010), (.0060, 0)], (.2850, -.0070, .6960), Z, 14, 'gasket'), *[cyl((.2850 + d, -.0070, .7005), (.2850 + d, -.0070, .7180), .0004, 'steel', 6) for d in (-.0010, .0010)], lathe([(0, .0020), (0, .0050), (.0120, .0050), (.0120, .0020)], (.2850, -.0070, .7060), Z, 20, q_, closed=True))
    part('in_maf_bracket', plate(round_poly([(.350, .7020), (.374, .7020), (.392, .6560), (.392, .6440), (.366, .6440)], .004), .0022, (0, -.1383, 0), X, Z, (), 'zinc_yellow', .0004), box((.379, -.1330, .6450), (.026, .0130, .0022), 'zinc_yellow', .0004), bolt((.380, -.1330, .6464), Z, .006, .010))
b_afm()
def b_duct():
    P = smooth_path([(.322, Y1 + .008, .588), (.324, Y1 + .030, .588), (.338, .152, .584), (.372, .166, .582), (.418, .168, .586), (.456, .163, .606), (.488, .152, .648), (.516, .134, .698), (.541, .110, .7255), (.561, .080, .7350), (.578, .052, .7355)], 6); fl = lambda t: min(1, max(0, (t - .30) / .2)) - min(1, max(0, (t - .66) / .2))
    d = sweep(P, lambda t: (.0372 - .004 * min(1, max(0, t - .12) * 5) - .0095 * fl(t) + .012 * max(0, t - .75), .0372 - .003 * min(1, max(0, t - .12) * 5) + .005 * fl(t) - .026 * max(0, t - .72), 2.0 + .5 * min(1, t * 2)), Z, q_, .0024, 28); e = P[-1]; T = (P[-1] - P[-2]).normalized(); tab = V((.572, .028, .7120))
    part('in_duct', d, screwclamp(P[3], P[4] - P[2], .0376, (-.6, 0, .8)), sweep([e - T * .004, e, e + T * .001], lambda t: (.0384, .0291, 2.5), Z, q_, .0040, 36), box(tab + V((.004, .010, .000)), (.018, .026, .010), q_, .003), plate(rr(.022, .022, .005), .004, tab + V((0, -.004, .003)), X, Y, [(0, 0, .0040)], q_, .0006), bolt(tab + V((0, -.004, .005)), Z, .006, .024))
b_duct()

# ------------------------------------------------------------------------------------------------ from the meter to the throttle: hose with folds, low plastic pipe in front of the engine, elbow, rubber joint
XP = [(TX, -.1840, TZ), (TX, -.2050, .6715), (TX + .001, -.2270, .6565), (TX + .004, -.2410, .6310), (TX + .014, -.2515, .6085), (TX + .040, -.2640, .5980), (-.140, -.2800, .5970), (-.040, -.2925, .6010), (.040, -.2935, .6055), (.075, -.2920, .6080)]
def b_xover():
    q = q_; P = smooth_path(XP, 8); sh = lambda w: lambda t: ((.0375 + .0030 * max(0, 1 - abs(t - .17) / .15)) - w, (.0370 + .0010 * max(0, 1 - abs(t - .20) / .15)) - w - .0035 * min(1, max(0, (t - .35) / .1)) * (1 - min(1, max(0, (t - .85) / .1))), 2 + .5 * max(0, 1 - abs(t - .2) / .2))
    side = lambda pts, a, seg=24: tube(smooth_path(pts, 5), a, seg=seg)
    rN = [(TX + .022, -.215, .640), (-.196, -.2060, .6370), (-.180, -.2070, .6370)]; bN = [(TX + .020, -.236, .656), (-.190, -.2325, .6560), (-.176, -.2325, .6560)]; iN = [(TX - .010, -.266, .604), (TX - .036, -.262, .596), (-.2930, -.2480, .5960), (-.2950, -.2400, .6060), (-.2950, -.2370, .6200)]
    m = cast([sweep(P, sh(0), X, seg=48), side(rN, .0200, 32), side(bN, .0088), side(iN, .0122)], .0022, 5, 20000, q); inn = cast([sweep(P, sh(.0028), X, seg=48)], .0028, 3, 8000, q)
    ext = lambda pts, d: [V(p) for p in pts[:-1]] + [V(pts[-1]) + (V(pts[-1]) - V(pts[-2])).normalized() * d]
    cut(m, [inn, box((TX, -.1912 + .05, TZ), (.12, .1, .12), bevel=0), cyl((TX, -.180, TZ), (TX, -.2045, TZ), .0346, seg=48), box((.075 + .0490, -.292, .608), (.1, .12, .12), bevel=0), cyl((.060, -.2928, .607), (.090, -.2915, .609), .0338, seg=48), tube(smooth_path(ext(rN, .03), 5), .0172, seg=28), box((-.180 + .025, -.207, .637), (.05, .05, .036), bevel=0), tube(smooth_path(ext(bN, .03), 5), .0062, seg=18), tube(smooth_path(ext(iN, .03), 5), .0094, seg=20), box((-.295, -.237, .620 + .02), (.04, .04, .04), bevel=0)])
    tabs = [plate(rr(.014, .020, .002), .0030, (x, -.2600, .6120), X, Z, [(0, .004, .0022)], q, .0004) for x in (-.055, .020)] + [box((-.013, -.2600, .5760), (.034, .020, .0040), q, .0008)]
    part('in_xover', m, *tabs); part('in_xover_joint', lathe([(0, .0344), (0, .0362), (-.0106, .0372), (-.0122, .0386), (-.0139, .0372), (-.0155, .0386), (-.0172, .0372), (-.0190, .0372), (-.0190, .0344), (-.0310, .0344), (-.0310, .0324), (-.0122, .0324), (-.0122, .0344)], (TX, YF + .009, TZ), Y, 56, 'rubber', closed=True))
    part('in_xover_clamp_tb', screwclamp((TX, YF + .0030, TZ), Y, .0374, (.25, 0, .97), .0095))
    H = smooth_path([(OX, YO + .020, OZ), (OX, YO - .006, OZ), (OX - .003, YO - .030, .6860), (OX - .018, -.214, .6740), (OX - .046, -.250, .6540), (OX - .086, -.276, .6340), (.170, -.2885, .6180), (.120, -.2910, .6120), (.078, -.2918, .6083), (.056, -.2925, .6070)], 14); n = len(H) - 1
    def hs(t):
        c = 0
        if .60 < t < .90: c = .0040 * (1 - math.cos((t - .60) / .30 * TAU * 7)) * .5
        return (.0425 + c, .0425 + c, 2)
    part('in_hose_air', sweep(H, hs, Z, 'hose', .0030, 40)); part('in_xover_clamp_maf', screwclamp(H[7], H[9] - H[5], .0430, (-.45, 0, .89), .012)); part('in_xover_clamp_mid', screwclamp(H[-6], H[-9] - H[-3], .0430, (0, .45, .9), .012))
b_xover()
def b_reson():       # chamber no. 2 under the pipe, on a short hose
    q = q_; hp = [(-.196, -.2060, .6370), (-.168, -.2085, .6365), (-.138, -.2130, .6290), (-.1200, -.2200, .6080), (-.1160, -.2230, .5860), (-.1160, -.2230, .5680)]
    s = cast([loft([rrs(z, -.158 + a, -.062 - b, -.268 + a, -.190 - a, .014) for z, a, b in ((.448, .008, .008), (.456, .002, .002), (.530, 0, 0), (.546, .004, .004), (.552, .012, .012))], q), cyl((-.116, -.223, .545), (-.116, -.223, .5700), .0200, seg=32), box((-.068, -.230, .553), (.030, .022, .010), bevel=.002)], .0022, 4, 9000, q)
    cut(s, [loft([rrs(z, -.158 + a + .0026, -.062 - b - .0026, -.268 + a + .0026, -.190 - a - .0026, .012) for z, a, b in ((.4508, .008, .008), (.458, .002, .002), (.529, 0, 0), (.5442, .004, .004), (.5490, .012, .012))], q), cyl((-.116, -.223, .53), (-.116, -.223, .59), .0172, seg=28)])
    part('in_resonator', s, ring((-.116, -.223, .5690), Z, .0208, .0198, .0025, q, 32, .0004), bolt((-.062, -.230, .5580), Z, .005, .016, 'zinc')); part('in_hose_resonator', big(hp, .0236, 6, .0034, 28), *[clip(c, d, .0236, e, .012) for c, d, e in (((-.1855, -.2070, .6370), X, (0, -.8, .6)), ((-.1160, -.2230, .5745), Z, (.8, -.6, 0)))])
b_reson()
H = 'hose'
part('in_hose_bac', big([BACI - BACT * .018, BACI, BACI + BACT * .010, BACI + V((-.004, -.018, .016)), (-.2950, -.2130, .6500), (-.2955, -.2300, .6420), (-.2952, -.2370, .6260), (-.2950, -.2380, .6120)], .0150, 6, .0034, 20), clip(BACI - BACT * .008, BACT, .0150, (-1, 0, .3), .009), clip((-.2951, -.2375, .6180), Z, .0150, (-.7, -.7, 0), .009))
NY = yy(.096)
PY, PZ_ = -.1800, .7065; BRC = [(x, -.1600, .7125) for x in (0, .112)]          # breather pipe; its two brackets lie on lugs of the cam cover, bolted from above
bp = fillet_path([(.1575, -.112, .7090), (.1575, PY + .001, .7075), (.1380, PY, PZ_), (-.0330, PY, PZ_), (-.0560, -.1860, .7000), (-.0800, -.2015, .6900)], .012)
part('in_breather_pipe', tube(bp, .0065, 'chrome', 18, wall=.001), *[o for x, y, z in BRC for o in (ring((x, PY, PZ_), X, .0080, .0063, .012, 'zinc', 20, .0003), plate(rr(.0135, .0140, .004), .0018, (x, y, z + .0010), X, Y, [(0, 0, .0032)], 'zinc', .0004), box((x, (y + PY) / 2 - .003, z + .0010), (.012, abs(y - PY) + .004, .0018), 'zinc', .0004), nut((x, y, z + .0019), Z, .006, 'chrome'), lathe([(0, .0050), (.0040, .0046), (.0075, .0026), (.0085, 0)], (x, y, z + .0068), Z, 20, 'chrome'), cyl((x, y, z - .0100), (x, y, z + .0060), .0030, 'zinc', 14))])
part('in_hose_breather', big([(.1165, NY, .738), (.1300, NY, .738), (.1450, NY - .008, .7365), (.1560, NY - .030, .7290), (.1575, -.085, .7140), (.1575, -.1240, .7090)], .0098), clip((.124, NY, .738), X, .0098, Z), clip((.1575, -.1170, .7094), Y, .0098, (1, 0, .3)), big([(-.0640, -.1912, .6967), (-.0800, -.2015, .6900), (-.0960, -.2125, .6810), (-.1160, -.2250, .6680), (-.1420, -.2325, .6590), (-.1660, -.2330, .6562), (-.1880, -.2325, .6560)], .0100), clip((-.0735, -.1973, .6927), (-.79, -.51, -.33), .0100, Z), clip((-.1790, -.2326, .6560), X, .0100, (0, -.6, .8)))
# ------------------------------------------------------------------------------------------------ hoses on the engine
pcv = V((-.0946, yy(.235), DECK_Z + .1742)); PA_ = V((-.80, 0, .60)); a0 = V((-.189, .1125, .747)); ad = V((.95, 0, .29)).normalized()
part('in_hose_pcv', big([a0 + ad * .004, a0 + ad * .024, (-.150, pcv.y - .008, .7560), pcv + PA_ * .036 + V((-.004, -.002, -.003)), pcv + PA_ * .0270, pcv + PA_ * .0136], .0098, 6), clip(pcv + PA_ * .0185, PA_, .0098, (0, 1, .2)), clip(a0 + ad * .016, ad, .0098, (0, .1, 1)))
part('in_hose_fpr', vh([(-.192, .165, .7464), (-.176, .165, .7484), (-.166, .172, .7470), (-.1720, .188, .7400), VP + VPD * .014 + V((-.004, -.010, .006)), VP + VPD * .008, VP - VPD * .004], .0052, wall=.0020))
flex = lambda pts, name, c0, c1: part(name, big(pts, .0072, 5, .0026, 12), tube([p for p in smooth_path(pts, 5)][5:-5], .0098, q_, 14, wall=.0012), clip(V(pts[0]).lerp(V(pts[1]), .5), V(pts[1]) - V(pts[0]), .0072, c0), clip(V(pts[-1]).lerp(V(pts[-2]), .5), V(pts[-1]) - V(pts[-2]), .0072, c1))
flex([FE - FD * .010, FE + FD * .010, (-.172, .018, .600), (-.184, .017, .566), (-.214, .008, .547), (-.258, -.010, .545), (-.292, -.020, .560), (-.309, -.0175, .586), (-.321, -.015, .5955), FF + X * .016, FF - X * .004], 'in_hose_fuel_feed', X, Z)
flex([RT - RTD * .008, RT + RTD * .012, (-.1825, .1645, .6480), (-.1850, .1770, .6230), (-.1885, .1845, .6020), (-.196, .186, .574), (-.222, .172, .548), (-.262, .130, .538), (-.284, .104, .562), (-.301, .080, .590), (-.317, .070, .5965), FR + X * .016, FR - X * .004], 'in_hose_fuel_return', X, Z)
wf = V((-.150, yy(.022) - .010, .590)); wd = V((-.031, -.0078, 0)).normalized(); wi = IWC + V((-.006, -.044, -.004)); wo = IWC + Y * .054
part('in_hose_water_in', big([wf - wd * .016, wf + wd * .004, (-.166, -.110, .5880), (-.176, -.140, .5760), (-.200, -.172, .5680), (-.236, -.196, .5720), wi + V((-.001, -.018, -.006)), wi - Y * .002, wi + Y * .012], .0080), clip(wf - wd * .010, wd, .0080, (0, 0, -1)), clip(wi + Y * .006, Y, .0080, -Z))
part('in_hose_air_valve', big([wo - Y * .014, wo + Y * .004, wo + V((.008, .018, .006)), (-.214, -.054, .6200), (-.180, -.052, .6480), (-.168, -.050, .6900), (-.1700, -.036, .7140), AV1 - Y * .006, AV1 + Y * .012], .0092), clip(wo - Y * .008, Y, .0092, -Z), clip(AV1 + Y * .004, Y, .0092, Z))
tn = V((.041, -.2245, .601)); td = V((.029, .003, 0)).normalized()
part('in_hose_water_out', big([AV2 - AV2D * .012, AV2 + AV2D * .006, AV2 + V((.002, -.030, -.016)), (-.150, -.075, .6880), (-.1560, -.112, .6480), (-.1420, -.152, .6120), (-.100, -.1735, .5800), (-.040, -.1792, .5630), (.012, -.1792, .5620), (.052, -.183, .5700), (.0750, -.198, .5860), (.0720, -.2150, .5985), tn + td * .008, tn - td * .008], .0092), clip(AV2 - AV2D * .004, AV2D, .0092, Z), clip(tn, td, .0092, (0, 0, 1)))

# ------------------------------------------------------------------------------------------------ tank vapour: canister, purge valve and their hoses; hose of the cruise control
CN = V((-.3985, -.1235, .0))
def b_can():
    q = 'black_plastic'; prof = [(.5425, .0036), (.5425, .0420), (.545, .0475), (.553, .0510), (.600, .0520), (.602, .0550), (.608, .0550), (.610, .0530), (.672, .0520), (.686, .0480), (.6935, .0415), (.6950, .0380), (.6950, .0330), (.6935, .0325), (.6935, 0), (.6915, 0), (.6915, .0390), (.686, .0445), (.671, .0495), (.560, .0488), (.5475, .0430), (.5445, .0390), (.5445, .0036)]; prof = [(a, b_ * .9615) for a, b_ in prof]
    n1, n2 = CN + V((-.010, -.002, 0)), CN + V((-.013, -.036, 0))
    nip = lambda c, r: lathe([(.6925, r - .0015), (.6925, r + .0030), (.6970, r + .0026), (.6975, r), (.7090, r), (.7110, r + .0009), (.7140, r), (.7140, r - .0015)], c, Z, 20, q, closed=True)
    part('in_canister', lathe(prof, CN, Z, 64, 'black_plastic_gloss', closed=True), nip(n1, .0060), nip(n2, .0042), lathe([(.5435, .0060), (.536, .0060), (.5345, .0050), (.5345, .0038), (.5435, .0038)], CN, Z, 20, q, closed=True), text('B61P', CN + V((.024, .004, .6936)), .0085, (0, 1, 0), (-1, 0, 0), .0004, q), text('TANK', CN + V((.012, -.002, .6936)), .0060, (0, 1, 0), (-1, 0, 0), .0004, q), *[box(CN + V((k * .012 - .010, .0508, .580)), (.004, .006, .070), q, .001) for k in (-1, 1)])
    part('in_canister_charcoal', cyl(CN + Z * .5630, CN + Z * .6700, .0437, 'black_paint', 48, bevel=.001)); part('in_canister_filters', *[cyl(CN + Z * a, CN + Z * b, .0434, m, 48, bevel=.0006) for a, b, m in ((.5585, .5630, 'cloth_seat'), (.6700, .6745, 'cloth_seat'), (.5568, .5583, q))], spring(CN + Z * .5450, CN + Z * .5568, .030, .0018, 2.5, 'steel', 8))
    part('in_canister_bracket', plate(rr(.080, .044, .005), .0022, CN + V((-.0525, -.002, .565)), Y, Z, (), 'steel_dark', .0005), *[bolt(CN + V((-.0514, .0320, .565 + k * .012)), X, .006, .016) for k in (-1, 1)], ring(CN + Z * .565, Z, .0514, .0501, .018, 'zinc', 48, .0003)); return n1 + Z * .698, n2 + Z * .698
C1, C2 = b_can(); PC = V((-.5570, .0440, .7265))                              # in front of the igniter, on one plate with it (photos of 1990 cars)
PD = (V((-.12, -1, 0)), V((.65, -1, 0)))
PG = solenoid('in_purge', PC, Z, X, PD, 1.05, [plate(rr(.050, .046, .005), .0020, (PC.x - .0030, PC.y, .7040), X, Y, [(-.0180, -.0150, .0035)], 'black_paint', .0004), box((PC.x - .0205, PC.y - .0150, .7015), (.0130, .0150, .0040), 'black_paint', .0006), bolt((PC.x - .0210, PC.y - .0150, .7050), Z, .006, .016)])
part('in_hose_purge_canister', vh([C2 - Z * .002, C2 + Z * .016, C2 + V((-.008, .004, .030)), C2 + V((-.032, .036, .042)), (-.485, -.070, .744), (-.530, -.022, .7480), PG[0] + V((.001, -.012, 0)), PG[0] - PD[0].normalized() * .010], .0050, wall=.0020))
nA, nB = V((-.2375, -.100, .7235)), V((-.2245, -.098, .7205))              # the two nipples on the manifold's neck
part('in_hose_purge_manifold', vh([PG[1] - PD[1].normalized() * .010, PG[1] + PD[1].normalized() * .010, (-.500, .004, .742), (-.466, .003, .7220), (-.438, .008, .700), (-.396, .012, .672), (-.352, -.014, .6420), (-.322, -.050, .6180), (-.285, -.0745, .6100), (-.235, -.0760, .6140), (-.196, -.0800, .6300), (-.1800, -.0830, .6700), (-.1860, -.0860, .7080), (-.2040, -.0900, .7330), (-.2240, -.0970, .7480), nA + V((.003, .001, .0225)), nA + Z * .014, nA + Z * .003], .0044, wall=.0017))
part('in_hose_cruise', vh([nB + Z * .003, nB + Z * .013, nB + V((.002, -.010, .0235)), (-.2200, -.140, .7360), (-.2170, -.1805, .7255), (-.2108, -.2250, .7070), (-.2005, -.2655, .6715), (-.180, -.298, .6440), (-.130, -.320, .6400), (-.060, -.324, .6420), (.020, -.322, .6460), (.090, -.338, .6480), (.200, -.334, .6480), (.310, -.284 + BD, .620), (.420, -.288 + BD, .594), (.480, -.284 + BD, .5975), (.500, -.268 + BD, .600), (.500, -.250 + BD, .600)], .0044, wall=.0017))
n0, nd0 = V((-.2185, .228, .7440)), V((.40, .87, .28)).normalized(); bp0 = V((-.2275, .314, .7520))
part('in_hose_booster', big([n0 + nd0 * .002, n0 + nd0 * .020, n0 + nd0 * .030 + V((-.008, .006, 0)), (-.2360, .2700, .7440), (-.2600, .2860, .7220), (-.2640, .3060, .7010), (-.2480, .3180, .6960), (-.2310, .3170, .7120), bp0 - Z * .016, bp0 + Z * .006], .0118, 6, .0032, 20), clip(n0 + nd0 * .012, nd0, .0118, Z, .010), clip(bp0 - Z * .004, Z, .0118, (-1, -.2, 0), .010))
tv = V((-.394, .030, .690)); part('in_hose_tank_vapour', big([C1 - Z * .002, C1 + Z * .012, C1 + V((0, .004, .024)), C1 + V((.002, .026, .030)), C1 + V((.004, .062, .022)), (-.3985, -.022, .7180), (-.3945, .004, .7120), tv + V((.0002, -.010, .009))], .0085, 6), cyl(tv + V((0, .008, -.007)), tv + V((.0002, -.016, .0145)), .0056, q_, 16, bevel=.0006), ring(tv + V((0, -.004, .0036)), (0, -.74, .67), .0085, .0040, .004, q_, 20, .0004))
part('in_hose_canister_drain', big([CN + Z * .5405, CN + V((.005, .000, .5315)), CN + V((.020, .001, .5300)), CN + V((.056, .004, .5298))], .0080, 5))
def knit(o):
    """Close the hair-thin gaps that the cuts leave in a casting: split an open edge at a corner that lies on it, take off loose flaps, fill what is left."""
    bm = bmesh.new(); bm.from_mesh(o.data); opened = lambda: [e for e in bm.edges if len(e.link_faces) == 1]; n0 = len(opened())
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6)
    for _ in range(8):
        op = opened(); hit = 0; vs = {v for e in op for v in e.verts} | {v for e in bm.edges if len(e.link_faces) > 2 for v in e.verts}
        for e in op:
            if not e.is_valid: continue
            a, b = e.verts; d = b.co - a.co; best = None
            for v in vs:
                if not v.is_valid or v in (a, b): continue
                t = (v.co - a.co).dot(d) / max(d.length_squared, 1e-18)
                if .001 < t < .999 and (a.co + d * t - v.co).length < 5e-6 and (best is None or abs(t - .5) < abs(best[0] - .5)): best = (t, v)
            if best: n = bmesh.utils.edge_split(e, a, best[0])[1]; bmesh.ops.weld_verts(bm, targetmap={n: best[1]}); hit += 1
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        flaps = {f for e in opened() for f in e.link_faces if all(len(q.link_faces) != 2 for q in f.edges)}
        if flaps: bmesh.ops.delete(bm, geom=list(flaps), context='FACES'); hit += 1
        if not hit: break
    if opened(): bmesh.ops.holes_fill(bm, edges=opened(), sides=8)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for f in bm.faces: f.smooth = True
    print('knit', o.name, n0, '->', len(opened()), [tuple(round(c, 4) for c in e.verts[0].co) for e in opened()][:6], 'edges shared by three:', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(o.data); bm.free()
for k in ('in_manifold', 'in_xover'): knit(PARTS[k])
export('intake')
