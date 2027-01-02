"""System `auto_engine` (at_): what the cars with the automatic gearbox have at the engine instead of, or on top of, the manual car's parts. US cars, 1990-97 and 1999-2005.
Gearbox, converter and housing: auto_box.py. Cabin: auto_cabin.py. auto.py runs all three.

Scheme of the gearbox end: d = distance behind the bell housing's face (BELL_Y), crank axis = CRANK.
  crank flange d 1.0; converter's pads d 22.7 (printed for 1999-2005, taken over for 1990-97); ring gear where the manual car has it, as the starter is the same or stands in the same place.
Sources: US parts catalogue 1992 (order of the parts on the crank, shapes), workshop manual 1999 (same for the second generation), converter rebuilders (bolt circles).
Estimated: thicknesses, windows of the plate, steps of the adapters, inside of the 1994-97 starter."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import *
from engine_if import *
reset()
YEAR = int(os.environ.get('CAR_YEAR') or 1996); NB = YEAR >= 1999
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); S, C = math.sin, math.cos
w = lambda x, y, z: V((CRANK[0] + x, y, CRANK[1] + z))
rp = lambda r, a, y: w(r * C(math.radians(a)), y, r * S(math.radians(a)))          # a in degrees from the car's left, upwards
pol = lambda c, r, a, y=0: V((c[0] + r * C(a), y, c[1] + r * S(a)))                  # the same round any axis along the car, a in radians
def L(c, prof, material='steel', seg=40, closed=False): return lathe(prof, (c[0], 0, c[1]), Y, seg, material, 'l', closed)
def extr(outline, y0, y1, material, holes=(), bevel_=.0010): return plate(outline, y1 - y0, (0, (y0 + y1) / 2, 0), (1, 0, 0), (0, 0, 1), holes, material, bevel_, seg=1)

# ------------------------------------------------------------------ drive plate
F0 = CRANK_FLANGE_Y; PAD = BELL_Y + .0227; T = .0030; BR = FLYWHEEL_BOLT_R; RT = .0170          # RT: recess in the crank's end and hole in the plate
def drive_plate():
    n, r, r1, r2 = (6, .1143, .0600, .1000) if NB else (4, .1175, .0600, .0960); f = PAD - T; RO = FLYWHEEL_R - .0006          # converter bolts or studs: number, circle; the slope between hub and rim
    o = lathe([(F0, RT + .0003), (F0, r1), (f, r2), (f, RO - T - .002), (f - .002, RO - T), (F0 + .0076, RO - T), (F0 + .0076, RO), (PAD - .0025, RO), (PAD, RO - .0025), (PAD, r2 - .0012), (F0 + T, r1 - .0012), (F0 + T, RT + .0003)], w(0, 0, 0), Y, 120, 'steel', closed=True)
    ca = [60 * k + 30 for k in range(6)] if NB else [45, 135, 225, 315]; wa, wr, wh = ([60 * k for k in range(6)], .0815, .0125) if NB else ([0, 90, 180, 270], .0735, .0100)
    cut(o, [join([cyl(rp(BR, 60 * k + 30, F0 - .01), rp(BR, 60 * k + 30, F0 + .01), .0053, 'steel', 20) for k in range(6)] + [cyl(rp(r, a, f - .01), rp(r, a, PAD + .01), .0053, 'steel', 20) for a in ca] + [cyl(rp(wr, a, F0 - .01), rp(wr, a, PAD + .01), wh, 'steel', 32) for a in wa])])
    part('at_drive_plate', o, gear(w(0, F0 + .0129, 0), Y, 124, RING_GEAR_R - .0023, .0105, FLYWHEEL_R - .0004, material='steel_dark', seg=1))
    b = .0030; back = F0 + T + b; hx = [(.0092 * C(TAU * k / 6), .0092 * S(TAU * k / 6)) for k in range(6)]; B = []
    for k in range(6):          # crank bolts, from the gearbox's side through backing plate (1990-97) or adapter (1999 on)
        p = rp(BR, 60 * k + 30, back)
        if not NB: B.append(ring(p + V((0, .0010, 0)), Y, .0100, .0053, .0020, 'zinc', 24, .0003)); p = p + V((0, .0020, 0))
        B.append(bolt(p, Y, .010, .0205 if not NB else .0225, 'steel_dark'))          # ends inside the crank's flange
    for a in ca: B.append(bolt(rp(r, a, f), (0, -1, 0), .010, .0130) if NB else plate(hx, .0080, rp(r, a, f - .0040), X, Z, [(0, 0, .0051)], 'zinc_yellow', .0006, seg=1))          # 1999: bolts into the converter; 1990-97: nuts on the converter's studs
    part('at_drive_plate_bolts', *B); return back
def adapters(back):
    holes = [(BR * C(math.radians(60 * k + 30)), BR * S(math.radians(60 * k + 30)), .0053) for k in range(6)]; e = back + .0045; bore = .0107          # the converter's pilot is 21 mm thick
    circ = lambda r, n=72: [(r * C(TAU * k / n), r * S(TAU * k / n)) for k in range(n)]
    if NB: part('at_drive_adapter', plate(circ(.0520), .0030, w(0, back - .0015, 0), X, Z, holes + [circ(.0160, 48)], 'steel', .0004, seg=1), lathe([(F0 - .0065, bore), (F0 - .0065, .0155), (F0 - .0055, RT - .0001), (back - .0040, RT - .0001), (back - .0030, .0162), (e - .001, .0162), (e, .0152), (e, bore)], w(0, 0, 0), Y, 56, 'steel', closed=True))
    else:
        part('at_drive_adapter', lathe([(F0 - .0068, bore), (F0 - .0068, .0142), (F0 - .0058, .0150), (F0 - .0035, .0150), (F0 - .0035, RT - .0001), (F0 - .0005, RT - .0001), (F0 - .0005, .0160), (F0 + .0005, .0160), (F0 + .0005, RT - .0001), (back + .0005, RT - .0001), (back + .0005, .0160), (e - .0008, .0160), (e, .0152), (e, bore)], w(0, 0, 0), Y, 56, 'steel_polished', closed=True))
        part('at_backing_plate', plate(circ(.0530), .0030, w(0, back - .0015, 0), X, Z, holes + [circ(RT + .0004, 48)], 'steel_dark', .0005, seg=1))
adapters(drive_plate())

# ------------------------------------------------------------------ oil cooler in the radiator's lower tank (written upright, then leant like the radiator in cooling.py); its nipples pass below the lips of the core's header and the shroud's edge
TILT = Matrix.Translation((0, -.385, .455)) @ Matrix.Rotation(math.radians(8.5), 4, 'X') @ Matrix.Translation((0, -RADIATOR_Y, -.422)); ZC_ = .2385; OUT, IN_ = (-.262, -.086) if NB else (-.285, -.055)
def cooler():
    o = [lathe([(0, 0), (.001, .0060), (.004, .0072), (-OUT + IN_ + .030 - .004, .0072), (-OUT + IN_ + .030 - .001, .0060), (-OUT + IN_ + .030, 0)], (OUT - .015, RADIATOR_Y, ZC_), X, 24, 'brass')]
    for x, s in ((OUT, 1), (IN_, -1)):          # nipple, nut on the tank's wall, elbow towards the other one
        y = RADIATOR_Y; o += [tube(fillet_path([V((x, y + .004, ZC_)), V((x, y + .036, ZC_)), V((x + s * .024, y + .044, ZC_))], .008, 6), .0045, 'brass', 18, wall=.0010), loft([[V((x, 0, ZC_)) + V((.0070 * C(TAU * k / 6), y + h, .0070 * S(TAU * k / 6))) for k in range(6)] for h in (.0186, .0236)], 'brass'), ring((x + s * .019, y + .0423, ZC_), V((s * .949, .316, 0)), .0053, .0044, .002, 'brass', 18, .0004)]
    for q in o: apply(q); q.data.transform(TILT)
    part('at_radiator', *o)
cooler()

# ------------------------------------------------------------------ starter 1994-97: planetary gear and permanent magnets; flange, length and place are the manual car's
def starter():
    c = STARTER; F = END_PLATE_Y[0]; YA, YB, YG, YC, YR = .122, .1508, .2010, .2260, .0375; blk = 'black_paint'
    sa = math.radians(98); q = pol(c, .0642, sa); sc = (q.x, q.z); e1 = BELL_BOLTS_BLOCK[2]; e2 = (c[0] - .037, c[1] - .037); fa = math.atan2(-.777, .629); mouth = math.atan2(CRANK[1] - c[1], CRANK[0] - c[0]); ry = lambda a: Matrix.Rotation(-a, 3, 'Y')
    def hull(cs):
        p = sorted((x + r * C(TAU * k / 24), z + r * S(TAU * k / 24)) for x, z, r in cs for k in range(24)); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); h = []
        for seq in (p, p[::-1]):
            s = []
            for v in seq:
                while len(s) > 1 and cr(s[-2], s[-1], v) <= 0: s.pop()
                s.append(v)
            h += s[:-1]
        return h
    o = [L(c, [(YA, 0), (YA, .0110), (YA + .003, .0140), (YA + .004, .0300), (YA + .008, .0365), (YA + .012, YR), (YB - .0002, YR), (YB - .0002, YR - .0018), (YA + .013, YR - .0018), (YA + .009, .0350), (YA + .0058, .0290), (YA + .0055, .0125), (YA + .013, .0095), (YA + .013, .0062), (YA + .0015, .0062), (YA + .0015, 0)], blk, 36), L(c, [(YB, YR), (YB, YR - .0030), (YG, YR - .0030), (YG, YR)], blk, 36, True)]
    fy = .2535; tool = lambda: box(pol(c, .0467, fa, (fy + F + .010) / 2), (.040, F + .010 - fy, .090), 'cast_alu', 0, rot=ry(fa))
    cone = L(c, [(YC, .0325), (YC, YR), (YC + .006, YR), (YC + .012, .0365), (F - .010, .0350), (F - .010, .0302), (YC + .014, .0320)], 'cast_alu', 36, True); fl = extr(hull([(*c, .0355), (*e1, .0125), (*e2, .0125)]), F - .012, F - .0002, 'cast_alu', [(*c, .0300), (*e1, .0052), (*e2, .0052)], .0012); cut(cone, tool()); cut(fl, tool())
    h_ = math.acos(.0254 / .0360); sg = [pol(c, .0360, fa - h_ + 2 * h_ * j / 12) for j in range(13)]
    nose = L(c, [(F - .002, .0285), (F - .002, .0318), (F + .010, .0310), (F + .024, .0215), (F + .028, .0130), (F + .042, .0110), (F + .042, 0), (F + .0405, 0), (F + .0405, .0070), (F + .026, .0070), (F + .026, .0100), (F + .021, .0190), (F + .008, .0280)], 'cast_alu', 36, True); cut(nose, box(pol(c, .022, mouth, F + .012), (.032, .026, .060), 'cast_alu', 0, rot=ry(mouth)))
    o += [cone, fl, nose, box(pol(c, .0256, fa, (fy + F) / 2 - .0002), (.0018, F - fy, .0500), 'cast_alu', .0003, 1, rot=ry(fa)), extr([(p.x, p.z) for p in sg], fy - .0020, fy - .0002, 'cast_alu', (), .0003)]
    o += [L(sc, [(YC + .0068, .0215), (YC + .0068, .0265), (YC + .012, .0265), (YC + .018, .0200), (YC + .036, .0170), (YC + .040, 0), (YC + .037, 0), (YC + .034, .0140), (YC + .016, .0170), (YC + .010, .0215)], 'cast_alu', 36, True)]
    for d in (-.42, .42):          # two webs carry the solenoid's seat
        a, b = pol(c, .0355, sa + d, YC + .020), pol(c, .052, sa + d * .42, YC + .020); m = (a + b) / 2; u = (b - a).normalized(); o.append(box(m, ((b - a).length + .004, .024, .005), 'cast_alu', .0008, 1, rot=Matrix((u, V(Y), u.cross(V(Y)))).transposed()))
    for a in (.35, .35 + math.pi): o.append(bolt(pol(c, .0330, a, YA + .0075), (0, -1, 0), .005, .004, 'zinc'))
    q0, q1 = .1764, YC + .0060; r = .0255; o += [L(sc, [(q0, .0225), (q0, r - .001), (q0 + .001, r), (q1, r), (q1, .0080), (q1 - .003, .0080), (q1 - .003, r - .0022), (q0, r - .0022)], 'zinc', 30, True), L(sc, [(q0 - .0176, 0), (q0 - .0176, .0185), (q0 - .0140, .0220), (q0 - .0002, .0238), (q0 - .0002, .0200), (q0 - .010, .0190), (q0 - .0125, 0)], 'black_plastic', 28)]
    ts = [pol(sc, .0125, math.radians(k), q0 - .0176) for k in (150, -30)]
    for t in ts: o += [cyl(t + V((0, .006, 0)), t - V((0, .0110, 0)), .0040, 'copper', 16), nut(t, (0, -1, 0), .008, 'zinc')]
    o.append(tube(smooth_path([ts[1] - V((0, .003, 0)), ts[1] + V((.006, -.002, -.012)), pol(c, YR + .005, sa - .45, .1540), pol(c, YR + .0035, sa - .45, .1620)], 7), .0032, 'copper', 10)); o.append(ring(pol(c, YR + .0006, sa - .45, .1620), (C(sa - .45), 0, S(sa - .45)), .0062, .0030, .004, 'rubber', 18, .0004))
    part('at_starter', *o)
    # motor: armature with commutator between permanent magnets, brushes at the front end
    n = 21; R = .0248; sl = [(c[0] + R * k_ * C(TAU * (k + .5 + f) / n), c[1] + R * k_ * S(TAU * (k + .5 + f) / n)) for k in range(n) for f, k_ in ((-.40, 1), (-.13, 1), (-.13, .93), (-.20, .74), (.20, .74), (.13, .93), (.13, 1), (.40, 1))]
    m = [loft([[V((x, y, z)) for x, z in sl] for y in (.1590, .1930)], 'steel_dark'), *[L(c, [(y, .0060), (y, .0200), (y + s * .004, .0190), (y + s * .0050, .0140), (y + s * .0050, .0060)], 'copper', 32, True) for y, s in ((.1590, -1), (.1930, 1))], L(c, [(.1370, .0045), (.1370, .0155), (.1375, .0160), (.1525, .0160), (.1530, .0155), (.1530, .0045)], 'copper', 42, True), L(c, [(YA + .0020, 0), (YA + .0020, .0052), (.2030, .0052), (.2030, 0)], 'steel_polished', 18)]
    for k in range(6): a = TAU * k / 6; arc = lambda r, y: [pol(c, r, a + .42 * (1 - j / 4), y) for j in range(9)]; m.append(loft([arc(.0342, y) + arc(.0262, y)[::-1] for y in (.1570, .1950)], 'steel_dark'))
    for k in range(4): a = TAU * (k + .5) / 4; m.append(box(pol(c, .0230, a, .1450), (.0135, .0120, .0075), 'steel_dark', .0004, 1, rot=ry(a)))
    part('at_starter_motor', *m)
    # planetary gear: small wheel on the armature, three between it and the fixed toothed ring, their carrier turns the pinion's shaft
    yg = .2115; mo = .00125; ri = .0300; it = [(ri + h * mo) for h in (1.1, 1.1, -.9, -.9)]; inner = [(it[j] * C(TAU * (k + f) / 48), it[j] * S(TAU * (k + f) / 48)) for k in range(48) for j, f in enumerate((.02, .36, .56, .82))]
    circ = [(.0372 * C(TAU * k / 60), .0372 * S(TAU * k / 60)) for k in range(60)]; cc = lambda y: V((c[0], y, c[1]))
    g = [plate(circ, YC - YG - .0004, cc((YG + YC) / 2), X, Z, [inner], 'steel_dark', 0, seg=1), gear(cc(yg - .0035), Y, 12, .0075, .0090, .0052, material='steel', seg=1)]
    for k in range(3): p = pol(c, .01875, math.pi / 2 + TAU * k / 3, yg); g += [gear(p - V((0, .0035, 0)), Y, 18, .01125, .0085, .0042, material='steel', seg=1), cyl(p - V((0, .0085, 0)), p + V((0, .0060, 0)), .0040, 'steel_polished', 10)]
    g += [L(c, [(yg + .0025, .0), (yg + .0025, .0250), (yg + .0085, .0250), (yg + .0085, .0068), (F + .0395, .0060), (F + .0395, 0)], 'steel_polished', 24)]
    y0 = .2590; g += [L(c, [(y0, .0072), (y0, .0145), (y0 + .003, .0145), (y0 + .003, .0110), (y0 + .008, .0110), (y0 + .008, .0145), (y0 + .0110, .0145), (y0 + .0120, .0225), (y0 + .0140, .0235), (y0 + .0280, .0235), (y0 + .0300, .0220), (y0 + .0300, .0072)], 'steel', 28, True), gear(cc(y0 + .0405), Y, 8, .0125, .0200, .0072, 0, 'steel', seg=1)]
    ym = y0 + .0055; fk = [V((sc[0], YC + .026, sc[1] - .004)), pol(c, .0300, sa, YC + .030), pol(c, .0240, sa, ym)]; g += [tube(smooth_path(fk, 5), .0036, 'black_plastic', 8)] + [tube(smooth_path([fk[2], pol(c, .0200, sa + s * .5, ym), pol(c, .0140, sa + s * 1.1, ym), pol(c, .0128, sa + s * 1.57, ym)], 5), .0022, 'black_plastic', 6) for s in (-1, 1)]
    part('at_starter_gears', *g)
if 1994 <= YEAR <= 1997: starter()

# ------------------------------------------------------------------ oil pipes and filler tube. Ends at the box: see the table of points in auto_box.py (P(x, d, z) in mm behind the housing's face and above the shaft)
bx = lambda x, d, z: V((x / 1000, BELL_Y + d / 1000, .345 + z / 1000))
RO_ = .0045; RH = .0080          # pipe 9 mm, hose 16 mm outside (the clips are made for 16 mm)
def spline(P, n=5):          # smooth line through points, for hoses
    return smooth_path(P, n)
def clip(c, a):          # spring clip: band with two ears
    a = V(a).normalized(); u = a.cross(V(Z)).normalized(); u = -u if u.x < 0 else u; v = a.cross(u); c = V(c); f = RH + .0008
    o = [ring(c, a, RH + .0011, RH - .0001, .0080, 'zinc', 28, .0003)]
    for s in (-1, 1): o.append(box(c + v * f * .96 + u * s * .0042 + v * .0035, (.0012, .0070, .0080), 'zinc', .0003, 1, rot=Matrix((u, v, a)).transposed()))
    return join(o)
def bead(p, a): return ring(V(p) + V(a).normalized() * .004, a, RO_ + .0009, RO_ - .0008, .0025, 'steel', 20, .0006)
def banjo(c, up):          # eye at the end of a pipe with its hollow bolt and two washers; c: middle of the eye, bolt axis +x
    o = [ring(c, X, .0112, .0071, .0110, 'zinc', 32, .0008), *[ring(c + V((s * .0062, 0, 0)), X, .0100, .0071, .0014, 'copper', 28, .0003) for s in (-1, 1)]]
    return o + [bolt(c + V((.0069, 0, 0)), X, .0140, .0210, 'zinc', False)]
def clamp(x, y, za, zb, back):          # plastic block round both pipes, steel plate outside, bolt between the pipes; back: x of the plate it is bolted to
    zm = (za + zb) / 2; h = za - zb + .0210; b = box((x, y, zm), (.0150, .0150, h), 'black_plastic', .0012, 1); cut(b, [cyl((x, y - .02, z), (x, y + .02, z), RO_ + .0001, 'black_plastic', 20) for z in (za, zb)])
    return [b, box((x - .0083, y, zm), (.0014, .0140, h - .002), 'zinc', .0003, 1), bolt((x - .0090, y, zm), (-1, 0, 0), .006, .0250, 'zinc')]
def flare(p, a):          # nut of a pipe with a flared end; p: end of the fitting, a: away from it
    p, a = V(p), V(a).normalized(); u = a.cross(V(Z)).normalized(); v = a.cross(u); hx = lambda t, k_: [p + a * t + (u * C(TAU * k / 6) + v * S(TAU * k / 6)) * .0098 * k_ for k in range(6)]
    o = loft([hx(.0003, .93), hx(.0012, 1), hx(.0135, 1), hx(.0145, .9)], 'zinc_yellow'); cut(o, [cyl(p - a * .01, p + a * .03, RO_ + .0002, 'zinc', 20)]); return o
# 1999-2005: ends on the gearbox, from auto_box.py
ELB_F, ELB_FA = bx(-133, 318.2, -95), V((0, -.875, .10)).normalized(); ELB_R, ELB_RA = bx(-133, 473, -98), V((0, -1, 0))
FIL, FILA = bx(-108.9, 283, -58.4), V((-.72, 0, .69)).normalized(); CAB, CABA = bx(-94.9, 280.3, -28.5), V((-.62, -.28, .73)).normalized()
def pipes():
    A = [(-.196, -.205, .321), (-.200, -.120, .321), (-.206, -.080, .316), (-.206, .010, .316), (-.228, .070, .341), (-.228, .215, .341), (-.206, .285, .346), (-.206, .352, .346), (-.180, .400, .346), (-.147, .440, .374), (-.100, .455, .452), (-.050, .455, .478), (.050, .455, .478), (.100, .455, .452), (.132, .455, .400)]
    B = [(-.216, -.205, .297), (-.212, -.120, .297), (-.206, -.080, .299), (-.206, .018, .299), (-.228, .078, .324), (-.228, .215, .324), (-.206, .285, .329), (-.206, .356, .329), (-.186, .414, .333), (-.155, .456, .372), (-.106, .471, .458), (-.053, .471, .486), (.053, .471, .486), (.106, .471, .458), (.139, .471, .415)]
    if NB:
        A[7:] = [(-.206, .352, .346), (-.190, .400, .335), (-.160, .500, .275), ELB_F + ELB_FA * .028, ELB_F + ELB_FA * .0008]; B[7:] = [(-.206, .350, .329), (-.206, .400, .315), (-.178, .500, .262), (-.158, .600, .243), (-.155, .690, .245), ELB_R + ELB_RA * .033, ELB_R + ELB_RA * .0008]
        for pid, P, e, a in (('at_cooler_pipe_f', A, ELB_F, ELB_FA), ('at_cooler_pipe_r', B, ELB_R, ELB_RA)): part(pid, tube(fillet_path(P, .018, 5), RO_, 'zinc', 14), bead(P[0], V(P[1]) - V(P[0])), flare(e, a))
    ends = [] if NB else [bx(118, 222, 20) + V((.0070, 0, 0)), bx(118, 250, 40) + V((.0070, 0, 0))]
    for pid, P, e in () if NB else (('at_cooler_pipe_f', A, ends[0]), ('at_cooler_pipe_r', B, ends[1])):
        q = fillet_path([*P, e + V((0, -.050 if P is A else -.043, 0)), e + V((0, -.0102, 0))], .018, 5); part(pid, tube(q, RO_, 'zinc', 14), bead(P[0], V(P[1]) - V(P[0])), *banjo(e, 0))
    nip = lambda x, s: (TILT @ V((x + s * .012, RADIATOR_Y + .040, ZC_)), TILT @ V((x + s * .024, RADIATOR_Y + .044, ZC_)))
    a, b = nip(OUT, 1), nip(IN_, -1)
    m1, m2 = ((-.231, -.299, .2815), (-.221, -.272, .2865)) if NB else ((-.240, -.300, .2810), (-.222, -.272, .2865)); n1, n2, n3 = ((-.130, -.301, .2840), (-.158, -.286, .2965), (-.184, -.262, .3125)) if NB else ((-.112, -.301, .2840), (-.152, -.286, .2965), (-.183, -.262, .3125))
    H1 = spline([*a, m1, m2, (-.217, -.240, .295), (-.216, -.215, .297), (-.2151, -.187, .297)]); H2 = spline([*b, n1, n2, n3, (-.195, -.232, .320), (-.196, -.212, .321), (-.1971, -.187, .321)])
    part('at_cooler_hoses', *[tube(h, RH, 'hose', 16, wall=.0034) for h in (H1, H2)]); cl = []
    for h in (H1, H2):
        for i, j in ((2, 3), (-3, -4)): cl.append(clip(h[i], h[j] - h[i]))
    part('at_cooler_clips', *cl)
    x = -.206; c1, c2 = clamp(x, -.020, .316, .299, 0), clamp(x, .320, .346, .329, 0); ye = -.010 if YEAR < 1994 else -.025; c3 = clamp(-.228, .140, .341, .324, 0) if NB else []          # ye: a rib on the side of the block
    br = [plate(round_poly([(-.033, .296), (-.007, .296), (-.007, .3337), (-.033, .3337)], .003), .0025, (-.1972, 0, 0), Y, Z, [(-.020, .3075, .0032)], 'zinc', .0004, seg=1), box((-.1495, -.018, .3325), (.0960, .0240, .0025), 'zinc', .0004, 1),
          plate(round_poly([(ye - .010, .3313), (ye + .010, .3313), (ye + .010, .377), (ye - .010, .377)], .004), .0025, (-.1022, 0, 0), Y, Z, [(ye, .367, .0042)], 'zinc', .0004, seg=1), ring((-.10005, ye, .367), X, .0080, .0042, .0016, 'zinc', 24, .0002), bolt((-.1034, ye, .367), (-1, 0, 0), .008, .020),
          plate(round_poly([(.309, .322), (.331, .322), (.331, .353), (.309, .353)], .003), .0025, (-.1972, 0, 0), Y, Z, [(.320, .3375, .0032)], 'zinc', .0004, seg=1), box((-.1907, .320, .3235), (.0126, .0200, .0025), 'zinc', .0004, 1)]
    part('at_cooler_brackets', *c1, *c2, *c3, *br)
def filler_90():
    RT_ = .0095; b0 = bx(-84, 356, 30); ax = V((-.5, 0, .87)).normalized(); f = b0 + ax * .017
    P = [f - ax * .012, f, f + ax * .032, V((-.099, .600, .440)), V((-.106, .520, .466)), V((-.121, .430, .491)), V((-.128, .350, .508)), V((-.136, .344, .600)), V((-.137, .343, .752))]
    q = fillet_path(P, .022, 6); k = min(range(len(q)), key=lambda i: abs(q[i].y - .470) + (q[i].z > .55)); q.insert(k + 1, q[k].lerp(q[k + 1], .5)); q1, q2 = q[:k + 2], q[k + 1:]
    d = (q2[1] - q2[0]).normalized(); g = []
    for t in (.30, .62, .88):          # thin tabs hold a loom or a pipe
        i = int(t * (len(q1) - 1)); u = (q1[i + 1] - q1[i]).normalized() if i + 1 < len(q1) else d; s = u.cross(V(Z)).normalized(); s = s if s.x > 0 else -s; n = s.cross(u); n = n if n.z > 0 else -n
        g.append(box(q1[i] + n * (RT_ + .0005) + s * .003, (.0120, .0080, .0012), 'zinc', .0003, 1, rot=Matrix((s, u, s.cross(u))).transposed()))
    fl = plate([(x, y) for x, y in round_poly([(-.014, -.014), (.014, -.014), (.030, -.009), (.030, .009), (.014, .014), (-.014, .014)], .005)], .0040, f + ax * .0022, Y, V(Y).cross(ax), [(0, 0, RT_ - .0005), (.0225, 0, .0034)], 'zinc', .0005, seg=1)
    tab = box((-.137, .356, .668), (.016, .0140, .0016), 'zinc', .0003, 1)
    part('at_filler_tube', tube(q1, RT_, 'zinc', 18, wall=.0011), tube([q1[-1] - d * .020, q1[-1] + d * .006], RT_ + .0016, 'zinc', 22, wall=.0014), tube(q2, RT_ - .0002, 'black_paint', 18, wall=.0011), tube([q2[-1] - V((0, 0, .030)), q2[-1] + V((0, 0, .002))], RT_ + .0018, 'black_paint', 24, wall=.0017), ring(f - ax * .0015, ax, RT_ + .0021, RT_ - .0001, .0026, 'rubber', 28, .0010), fl, bolt(f + ax * .0042 + V((0, .0225, 0)), ax, .006, .012, 'zinc'), tab, bolt((-.137, .3615, .6690), (0, 0, 1), .005, .004, 'zinc'), *g)
    t = q2[-1]; z = V(Z)
    part('at_dipstick', lathe([(-.016, 0), (-.016, .0068), (-.0155, .0074), (.0030, .0074), (.0030, .0104), (.0042, .0110), (.0080, .0110), (.0092, .0100), (.0100, .0072), (.0150, .0066), (.0165, .0098), (.0230, .0102), (.0250, .0086), (.0255, 0)], t, Z, 32, 'black_plastic'), *[ring(t + z * h, Z, .0079, .0066, .0022, 'rubber', 20, .0003) for h in (-.012, -.006)], tube([*q1[1:], *q2[1:-1], t - z * .012], .0016, 'steel', 8))
def filler_99():          # one tube on the car's right, behind the inlet manifold, with a low and a high bracket
    RT_ = .0095; f, ax = FIL, FILA; q = fillet_path([f - ax * .010, f + ax * .030, (-.131, .500, .365), (-.127, .430, .432), (-.140, .368, .525), (-.150, .361, .610), (-.165, .362, .735)], .022, 6); t = q[-1]; z = (t - q[-2]).normalized()
    up = [plate(round_poly([(-.163, .653), (-.103, .653), (-.103, .668), (-.163, .668)], .003), .0025, (0, .3447, 0), X, Z, [(-.1085, .6600, .0032)], 'zinc', .0004, seg=1), box((-.1560, .3492, .6605), (.0100, .0085, .0120), 'zinc', .0004, 1), bolt((-.1085, .3461, .6600), Y, .006, .012, 'zinc')] if YEAR < 2001 else [          # 1999-2000: on the bracket of the coils; 2001 on has none there, so it goes to the engine's rear lifting eye
        plate(round_poly([(-.1190, .6600), (-.0735, .6600), (-.0735, .6735), (-.1190, .6735)], .003), .0025, (0, .30055, 0), X, Z, [(-.0800, .6667, .0032)], 'zinc', .0004, seg=1), box((-.1178, .3265, .6667), (.0025, .0540, .0135), 'zinc', .0004, 1), box((-.1375, .3520, .6667), (.0410, .0025, .0135), 'zinc', .0004, 1), bolt((-.0800, .3019, .6667), Y, .006, .012, 'zinc')]
    part('at_filler_tube', tube(q, RT_, 'black_paint', 18, wall=.0011), tube([t - z * .030, t + z * .002], RT_ + .0018, 'black_paint', 24, wall=.0017), ring(f + ax * .0016, ax, RT_ + .0022, RT_ - .0001, .0028, 'rubber', 28, .0010),
         plate(round_poly([(.494, .333), (.514, .333), (.514, .3735), (.494, .3735)], .003), .0025, (-.1045, 0, 0), Y, Z, [(.504, .344, .0032)], 'zinc', .0004, seg=1), box((-.1139, .504, .3720), (.0190, .0200, .0025), 'zinc', .0004, 1), bolt((-.1059, .504, .344), (-1, 0, 0), .006, .012, 'zinc'),
         *up)
    d = lathe([(-.016, 0), (-.016, .0068), (-.0155, .0074), (.0030, .0074), (.0030, .0104), (.0042, .0110), (.0080, .0110), (.0092, .0100), (.0100, .0072), (.0150, .0066), (.0165, .0098), (.0230, .0102), (.0250, .0086), (.0255, 0)], t, z, 32, 'black_plastic')
    part('at_dipstick', d, *[ring(t + z * h, z, .0079, .0066, .0022, 'rubber', 20, .0003) for h in (-.012, -.006)], tube([*q[1:-1], t - z * .012], .0016, 'steel', 8))
def cable_99():          # the gearbox reads the throttle through this cable; engine end beside the accelerator cable
    c, a = CAB, CABA; e = V((-.3115, -.036, .7575))          # passes under the bar between the spring towers, above the accelerator cable's bracket
    k = smooth_path([c + a * .001, c + a * .024, c + a * .045 + V((.002, -.006, 0)), (-.121, .505, .434), (-.146, .445, .469), (-.168, .395, .489), (-.178, .352, .555), (-.194, .353, .650), (-.214, .345, .727), (-.234, .298, .762), (-.260, .235, .763), (-.2860, .150, .7600), (-.2970, .070, .7550), (-.3070, .010, .7575), (-.3110, -.020, .7596), e], 9)
    u = V((0, -.039, -.0058)).normalized(); E = e + u * .0395; cam = V((-.3134, -.190, .700)); on = lambda g, r=.0235: cam + V((0, r * C(math.radians(g)), r * S(math.radians(g)))); w0 = E + u * .0015          # E: end of the threaded sleeve
    nutp = lambda d: [e + u * d + V((.0072 * C(TAU * i / 6), 0, .0072 * S(TAU * i / 6))) for i in range(6)]; N = []
    for d in (.0118, .0210): o = loft([nutp(d), nutp(d + .0045)], 'zinc'); cut(o, [cyl(e, E, .0038, 'zinc', 20)]); N.append(o)
    bp = e + u * .0184; tab = plate([(-.0095, -.0155), (.0095, -.0155), (.0095, .0060), (.0060, .0095), (-.0060, .0095), (-.0095, .0060)], .0026, bp, X, V(X).cross(u) * -1, [(0, 0, .0043)], 'zinc', .0004, seg=1)
    part('at_throttle_cable', tube(k, .0035, 'rubber', 14), tube([k[-1] - u * .012, e + u * .006], .0046, 'black_plastic', 18), tube([e + u * .004, E], .0040, 'zinc_yellow', 20, wall=.0028), *N, tab)
    path = [w0, on(-55), on(-50), on(-45)]          # below the shaft: opening the throttle turns the top of the wheel to the rear (accelerator cable) and the bottom forward, which pulls this wire out of its sleeve
    hub = lambda g, r: (r * C(math.radians(g)), r * S(math.radians(g))); out = lambda r: [hub(g, r) for g in range(-64, 41, 8)] + [hub(70, .012), hub(120, .009), hub(180, .009), hub(240, .009), hub(275, .012)]
    part('at_throttle_cable_cam', *[plate(out(r), th, cam + V((dx, 0, 0)), Y, Z, [(0, 0, .0036)], 'zinc_yellow', .0002, seg=1) for dx, r, th in ((.0024, .0255, .0016), (0, .0222, .0034), (-.0024, .0255, .0016))])
    part('at_throttle_cable_wire', tube(path, .0009, 'steel', 8), cyl(w0, w0 + (on(-55) - w0).normalized() * .005, .0019, 'steel', 14, bevel=.0003))
def vacuum_90():          # 1990-93: the box feels the engine's load through the vacuum of the inlet manifold. Where the hose leaves the manifold is an estimate
    n = V((-.246, .252, .700)); tip = bx(122, 421, -76); q = fillet_path([(-.030, .382, .517), (.010, .392, .507), (.080, .410, .494), (.128, .425, .468), (.158, .440, .425), (.160, .550, .405), (.160, .642, .365), (.160, .690, .300)], .014, 5)
    H1 = smooth_path([n + V((0, .004, 0)), n + V((0, .016, -.001)), (-.232, .290, .675), (-.184, .312, .620), (-.120, .322, .568), (-.066, .350, .535), (-.032, .3775, .519), (-.018, .3845, .5145)], 5)
    H2 = smooth_path([(.160, .672, .3243), (.160, .690, .300), (.1605, .704, .283), (.160, .717, .2735), (.153, tip.y - .0015, tip.z + .0008), (.140, tip.y, tip.z), tip - V((.009, 0, 0))], 4)
    part('at_vacuum_pipe', tube(q, .0035, 'zinc', 12), *[tube(h, .0064, 'hose', 14, wall=.0018) for h in (H1, H2)], cyl(n - V((0, .006, 0)), n + V((0, .016, 0)), .0034, 'brass', 16),
         box((.0450, .4010, .4950), (.0120, .0140, .0014), 'zinc', .0003, 1), box((.0450, .4075, .4880), (.0120, .0014, .0150), 'zinc', .0003, 1), box((.0450, .4150, .4812), (.0120, .0160, .0014), 'zinc', .0003, 1), bolt((.0450, .4160, .4819), Z, .006, .012, 'zinc'))
pipes()
if NB: filler_99(); cable_99()
else: filler_90()
if YEAR < 1994: vacuum_90()

if __name__ == '__main__': export('auto_engine')
