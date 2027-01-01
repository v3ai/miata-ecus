# Second generation, 1999 to 2005. Run by exhaust.py after the pieces of the 1996 car are built and before they are written: drops what changed and builds it anew.
# Sources: Mazda manuals 1999 and 2005 (exhaust, fuel and emission pages), photos of used parts and of 1999 to 2001 cars. Joints in JOINTS.md.
def drop(*ids):
    for k in ids: bpy.data.objects.remove(PARTS.pop(k))
TURBO = bool(int(os.environ.get('CAR_TURBO', 0))); TUBES = YEAR >= 2001 and not TURBO          # three manifolds: cast 1999-2000, tubes 2001-05, cast with the flange for the turbocharger
drop(*[k for k in PARTS if k.startswith(('ex_silencer', 'ex_tail', 'ex_hanger') + (() if TUBES else ('ex_heat_shield',)))], 'ex_manifold', 'ex_front_pipe', 'ex_gasket_cat_rear', 'ex_cat_nuts_rear', 'ex_cat_studs_rear', 'ex_cat_shell', 'ex_cat_shell_upper', 'ex_mid_pipe', 'ex_mid_pipe_shield',
     'ex_line_return', 'ex_hose_pump_return', 'ex_hose_rail_return', 'ex_hose_rail_supply')
seng = lambda o: (apply(o), o.data.transform(Matrix.Translation(SH)), o)[2]          # from the engine's drawing frame into the car
HP = lambda p: V(p) + SH
def solid_path(path, r, mt, seg=24): return tube(path, r, mt, seg)

# ---------------------------------------------------------------- manifold
EGR_END = HP((.146, .370, PZ))          # sealing end of the pipe for exhaust gas, inside the boss at the rear end
def manifold_cast():
    """1999-2000: one casting. Short outer runners along the head, the two middle ones rise side by side with a gap between them, all four meet in a long round neck that leans to the rear."""
    m = 'cast_iron'; R = {1: [(FX + GT + .002, .075, PZ), (.150, .076, .611), (.170, .098, .6135), (.176, .135, .614), (.178, .168, .611)], 2: [(FX + GT + .002, .166, PZ), (.152, .166, .6165), (.177, .170, .6225), (.187, .179, .604), (.191, .197, .570)],
        3: [(FX + GT + .002, .257, PZ), (.152, .257, .6165), (.177, .253, .6225), (.187, .245, .604), (.193, .230, .568)], 4: [(FX + GT + .002, .348, PZ), (.150, .347, .611), (.170, .325, .6135), (.176, .290, .614), (.178, .256, .611)]}
    neck = smooth_path([V((.190, .206, .583)), V((.1915, .2175, .556)), C1_ - D * .150, C1_ - D * .090, C1_ - D * .040, C1_ - D * .001], 6); rn = lambda t: .0375 - .0055 * min(1, t / .45)
    rr_ = lambda g: (lambda t: .0215 + .0025 * min(1, t / .5) + g)
    out = [tube(smooth_path([V(a) for a in p], 7), rr_(0), m, 24) for p in R.values()] + [tube(neck, rn, m, 32), cyl((.146, .352, PZ), (.146, .3835, PZ), .0165, m, 28), cyl((.133, .364, PZ), (.146, .364, PZ), .0160, m, 20)]          # boss for the pipe of the exhaust gas recirculation at the rear end
    out += [cyl((.166, y, .618), (.166, y, .6490), .0068, m, 18) for y in (.100, .325)] + [cyl(C1_ - D * .195 + X * .020, C1_ - D * .195 + X * .0555, .0068, m, 18)] + [lathe([(0, 0), (0, .034), (.004, .030), (.010, .027), (.010, 0)], (FX + GT + FT - .002, y, PZ), X, 28, m) for y in CY]          # posts for the covers; fillets at the flange
    out += [loft([[V((x, y_, z)) for x, z in ((.128, .598), (.176, .560), (.184, .490), (.176, .490), (.128, .580))] for y_ in (.2075, .2155)], m)]          # rib between flange and neck
    o = blend(out, .0022, 14000)
    inn = [tube(smooth_path([V((FX, *p[0][1:]))] + [V(a) for a in p], 7), rr_(-.0052), m, 20) for p in R.values()] + [tube(neck[:-1] + [neck[-1] + D * .02], lambda t: rn(t) - .0052, m, 28), cyl((.146, .345, PZ), (.146, .3712, PZ), .0068, m, 20)]
    o = cut(o, [blend(inn, .0022, 8000), cyl((.146, .3705, PZ), (.146, .390, PZ), .0098, m, 24)] + [cyl((.166, y, .634), (.166, y, .655), .0030, m, 12) for y in (.100, .325)] + [cyl(C1_ - D * .195 + X * .044, C1_ - D * .195 + X * .06, .0030, m, 12)])
    lug = [plate(round_poly([(-.0185, -.012), (.013, -.012), (.013, .012), (-.0185, .012)], .005, 4), .009, C1_ - D * s_ + EE * k_ * .046, EE * k_, D, [(0, 0, .0030)], m, .001) for s_, k_ in ((.118, 1), (.118, -1), (.030, 1), (.030, -1))]          # lugs for the sleeve
    of, hf = fl3(.0135, .036, .0290); return join([o, plate(mg, FT, (FX + GT + FT / 2, 0, 0), Y, Z, [port(y, .0205, .0125) for y in CY] + [(a, b, .0047) for a, b in studs], m, .0014), plate(of, .012, C1_ + D * .0040, XX, EE, hf, m, .0016), *lug])
def blend(parts_, vox, keep):          # several solids melted into one skin, as in a casting, then thinned out
    for q_ in parts_: apply(q_); fix_normals(q_)
    o = join(parts_); m_ = o.modifiers.new('r', 'REMESH'); m_.mode = 'VOXEL'; m_.voxel_size = vox; apply(o); m_ = o.modifiers.new('s', 'SMOOTH'); m_.factor = .5; m_.iterations = 4; apply(o)
    n = tris(o); m_ = o.modifiers.new('d', 'DECIMATE'); m_.ratio = min(1, keep / n); apply(o); return o
C1_ = C1 - SH          # end of the manifold in the drawing frame
def manifold_tubes():
    """2001-05: four bent steel tubes from a thick flange into one collector, as in 1994-97 but with the pipe for the exhaust gas recirculation at the rear end of the flange, on tube 4."""
    m = 'exhaust'; O = [plate(mg, FT + .001, (FX + GT + (FT + .001) / 2, 0, 0), Y, Z, [port(y, .021, .013) for y in CY] + [(y, z, .0047) for y, z in studs], 'cast_iron', .0014)]
    for i, p in runs.items():
        q = smooth_path([V(a) for a in p] + [V(p[-1]) + D * .022], 5); q = [q[0] - X * .002] + q[1:]; t = tube(q, RR, m, 20, wall=.0018)
        if i == 4: t = cut(t, cyl((.150, .350, PZ), (.150, .385, PZ), .0066, m, 18))
        O += [t, lathe([(0, .0285), (.003, .0275), (.006, .0215), (.007, .0195), (0, .0195)], (FX + GT + FT + .0005, CY[i - 1], PZ), X, 28, m, closed=True)]
    O += [loft([coll(s) for s in (0, .004, .02, .035, .05, .065, .08, .088, CL)] + [coll(s, grow=-.003) for s in (CL, .08, .05, .02, .004)], m, closed=True), loft([coll(0, grow=-.0005), coll(.0, grow=.0018), coll(.006, grow=.0022), coll(.010, grow=.001)], m, closed=True), plate(o3, .012, C1_ + D * .0040, XX, EE, h3, 'cast_iron', .0016)]
    O += [lathe([(-.026, .0066), (-.026, .0125), (-.0225, .0112), (-.0040, .0112), (-.0040, .0140), (.0135, .0140), (.0135, .0098), (.0005, .0098), (.0005, .0066)], (.146, .370, PZ), Y, 28, 'steel_dark', closed=True)]          # nipple with the thread for the pipe
    for p, n in (((.190, .092, .6315), (.45, 0, .9)), ((.193, .334, .636), (.45, 0, .9)), ((.243, .200, .546), (1, 0, .2)), (sk((.251, .335, .425)), (1, 0, .3)), ((.2310, .272, .631), (.45, 0, .9))): O += tab(p, n)
    for y in (.078, .2115, .345): O += [box((.1465, y, .6485), (.030, .024, .0022), 'steel_dark', .0008, 2), box((.1318, y, .6430), (.0022, .024, .012), 'steel_dark', .0008, 2)]
    return join(O)
TF = V((.165, .165, .545)) - SH          # turbocharger's inlet flange, seen from the engine's drawing frame
def manifold_turbo():
    """2004-05 turbo: a casting whose four passages run to the rear and end in a square flange that looks down; the turbocharger hangs on it."""
    m = 'cast_iron'; n0 = TF + V((0, 0, .0140)); R = {1: [(FX + GT + .002, .075, PZ), (.148, .077, .612), (.166, .100, .614), (.172, .150, .612), (.178, .205, .608), (.190, .250, .600), n0 + V((-.004, -.012, .024))], 2: [(FX + GT + .002, .166, PZ), (.146, .166, .6120), (.164, .178, .6130), (.176, .212, .610), (.190, .252, .601), n0 + V((-.002, -.008, .022))],
        3: [(FX + GT + .002, .257, PZ), (.146, .257, .6125), (.172, .262, .610), (.190, .272, .596), n0 + V((-.002, -.002, .010))], 4: [(FX + GT + .002, .348, PZ), (.148, .347, .612), (.168, .336, .6125), (.184, .315, .606), (.196, .296, .594), n0 + V((0, .004, .012))]}
    neck = [n0 + V((-.002, -.004, .034)), n0 + V((0, 0, .016)), n0, TF + V((0, 0, .0022))]; rr_ = lambda g: (lambda t: .0212 + .0020 * min(1, t / .5) + g)
    out = [tube(smooth_path([V(a) for a in p], 7), rr_(0), m, 24) for p in R.values()] + [tube(neck, .0275, m, 32), cyl((.146, .352, PZ), (.146, .3835, PZ), .0165, m, 28), cyl((.133, .364, PZ), (.146, .364, PZ), .0160, m, 20)] + [cyl((.166, y, .618), (.166, y, .6500), .0080, m, 20) for y in (.110, .322)]
    out += [lathe([(0, 0), (0, .034), (.004, .030), (.010, .027), (.010, 0)], (FX + GT + FT - .002, y, PZ), X, 28, m) for y in CY] + [cyl((.185, .150, .600), (.206, .150, .597), .0080, m, 18), cyl((.196, .322, .592), (.214, .322, .588), .0080, m, 18)]
    o = blend(out, .0022, 14000); inn = [tube(smooth_path([V((FX, *p[0][1:]))] + [V(a) for a in p], 7), rr_(-.0052), m, 20) for p in R.values()] + [tube(neck[:-1] + [TF - V((0, 0, .010))], .0200, m, 28), cyl((.146, .345, PZ), (.146, .3712, PZ), .0068, m, 20)]
    o = cut(o, [blend(inn, .0022, 8000), cyl((.146, .3705, PZ), (.146, .390, PZ), .0098, m, 24)] + [cyl((.166, y, .634), (.166, y, .656), .0033, m, 12) for y in (.110, .322)])
    sq = [(TF.x + a, TF.y + b) for a, b in round_poly([(-.044, -.036), (.044, -.036), (.044, .036), (-.044, .036)], .013, 6)]
    return join([o, plate(mg, FT, (FX + GT + FT / 2, 0, 0), Y, Z, [port(y, .0205, .0125) for y in CY] + [(a, b, .0047) for a, b in studs], m, .0014), plate(sq, .0120, V((0, 0, TF.z + .0015 + .0060)), X, Y, [(TF.x, TF.y, .0200)] + [(TF.x + a, TF.y + b, .0044) for a in (-.030, .030) for b in (-.024, .024)], m, .0014)])
part('ex_manifold', seng(manifold_turbo() if TURBO else manifold_tubes() if TUBES else manifold_cast()))

# ---------------------------------------------------------------- covers of the manifold: No. 2 over the runners, No. 1 in two halves round the neck
def cover_top(y0, y1, E_, M_, cen, wid, mt='cast_alu', nu=46, sub=1, extra=lambda s, k, p: p):
    """Stamped cover: section E_ at the ends, M_ in the middle, both lists of (x, z) from the upper edge at the head down to the lower rim."""
    n = len(E_); rows = []
    for i in range(nu + 1):
        s = i / nu; y = y0 + (y1 - y0) * s; e = min(1, min(s, 1 - s) * (y1 - y0) / .024); tp = math.sqrt(max(0, 1 - (1 - e) ** 2)); r = []
        for k in range(n):
            w = math.exp(-abs((y - cen(k / (n - 1))) / wid(k / (n - 1))) ** 3.2); x = E_[k][0] * (1 - w) + M_[k][0] * w; z = E_[k][1] * (1 - w) + M_[k][1] * w; x = .1445 + (x - .1445) * (.12 + .88 * tp) if x > .1445 else x; z = z if k < 4 else z + (.640 - z) * (1 - tp) * .8
            r.append(extra(s, k / (n - 1), V((x, y, z))))
        rows.append(r)
    return sheet(rows, .0011, mt, 'cover', sub)
def seat(o, at, d, mt='cast_alu'):          # dished ring round a bolt hole, laid on the sheet
    p, n = surf(o, at, d); return p, n, lathe([(-.0022, .0155), (0, .0120), (.0009, .0112), (.0009, .0040), (-.0002, .0040), (-.0032, .0150)], p, n, 28, mt, closed=True)
sm = lambda P: [(p.x, p.z) for p in smooth_path([V((a, 0, b)) for a, b in P], 3)]
if TURBO:
    c2 = cover_top(.030, .388, sm([(.1420, .6495), (.1450, .6535), (.1520, .6585), (.1720, .6590), (.1960, .6520), (.2080, .6320), (.2110, .6080), (.2100, .5860)]), sm([(.1420, .6495), (.1450, .6535), (.1540, .6600), (.1800, .6640), (.2100, .6580), (.2260, .6360), (.2300, .6040), (.2290, .5760)]), lambda v: .262, lambda v: .085)
    apply(c2); c2 = cut(c2, cyl((.2180, .0620, .50), (.2180, .0620, .75), .0600, 'cast_alu', 48)); sts = [seat(c2, (.166, y, .70), (0, 0, -1)) for y in (.110, .322)] + [seat(c2, (.30, y, z), (-1, 0, 0)) for y, z in ((.150, .598), (.322, .590))]
    part('ex_heat_shield_upper', *[seng(o) for o in (c2, *[s_[2] for s_ in sts])]); part('ex_heat_shield_bolts', *[seng(bolt(p + n * .0010, n, .006, .012, 'steel_dark')) for p, n, _ in sts])
elif not TUBES:
    c2 = cover_top(.028, .386, sm([(.1420, .6495), (.1450, .6535), (.1520, .6560), (.1700, .6555), (.1910, .6470), (.2020, .6290), (.2040, .6080), (.2030, .5880)]), sm([(.1420, .6495), (.1450, .6535), (.1540, .6600), (.1780, .6700), (.2060, .6660), (.2290, .6420), (.2400, .5960), (.2440, .5180)]), lambda v: .2115 + .030 * v ** 1.5, lambda v: .088 - .010 * v)
    apply(c2); sts = [seat(c2, (.166, y, .70), (0, 0, -1)) for y in (.100, .325)]; pl_, nl_, rl_ = seat(c2, C1_ - D * .195 + X * .12, (-1, 0, 0))
    part('ex_heat_shield_upper', *[seng(o) for o in (c2, *[s[2] for s in sts], rl_)])
    def sleeve(sg):          # half sleeve round the neck: wide and open at the top, three ribs, flat edges with the bolts
        rows = []; n = 14; S0, S1 = -.168, -.017
        for i in range(27):
            s = S0 + (S1 - S0) * i / 26; f = i / 26; r0 = .0520 - .0095 * f + .0016 * math.exp(-((f - .02) / .03) ** 2) + sum(.0024 * math.exp(-((f - c) / .035) ** 2) for c in (.27, .55, .84)); c = C1_ + D * s
            a_ = [(-.0115, .0011)] + [None] * (n + 1) + [(-.0115, .0011)]; r = []
            for j in range(n + 1): t = math.pi * j / n; r.append(c + EE * r0 * math.cos(t) + XX * sg * max(.0009, r0 * math.sin(t)))
            r = [c + EE * (r0 + .010) + XX * sg * .0009] + r + [c - EE * (r0 + .010) + XX * sg * .0009]; rows.append(r if sg > 0 else r[::-1])
        return sheet(rows, .0010, 'cast_alu', 'sleeve', 1)
    part('ex_heat_shield_lower', seng(sleeve(1))); part('ex_heat_shield_lower_in', seng(sleeve(-1)))
    sb = [(C1_ - D * s_ + EE * k_ * (.0585 - .0095 * (1 - s_ / .168)), k_) for s_, k_ in ((.118, 1), (.118, -1), (.030, 1), (.030, -1))]
    part('ex_heat_shield_bolts', *[seng(bolt(p + n * .0010, n, .006, .012, 'steel_dark')) for p, n, _ in sts], seng(bolt(pl_ + nl_ * .0010, nl_, .006, .010, 'steel_dark')), *[o for p, k_ in sb for o in (seng(bolt(p + XX * .0016, XX, .006, .010, 'steel_dark')), seng(nut(p - XX * .0016, -XX, .006, 'steel_dark')))])

# ---------------------------------------------------------------- front pipe: jacket over nearly the whole length, clamped to the gearbox's bracket behind the sensor
if TURBO:          # joint pipe: short casting from the turbocharger's outlet to the flange of the front pipe, with the front oxygen sensor
    drop('ex_gasket_manifold_outlet', 'ex_manifold_outlet_nuts', 'ex_front_pipe_bracket', *[k for k in PARTS if k.startswith('ex_o2f')]); TO = V((.185, .2135, .470)); D = V((.04, .80, -.60)).normalized(); XX = (X - D * D.x).normalized(); EE = XX.cross(D).normalized(); J1 = V((.1880, .3000, .4400)); m = 'cast_iron'
    KS = [(-.034, .028), (.034, .030), (-.032, -.030), (.034, -.028)]; kd = lambda g: [(x_ + .0 , z_) for x_, z_ in round_poly([(-.028 - g, -.013 - g), (.028 + g, -.019 - g), (.028 + g, .019 + g), (-.028 - g, .013 + g)], .0125 + g, 7)]
    ring_k = lambda y, g: [TO + V((a, y, b)) for a, b in kd(g)]
    def circ_(c, d, r_, ref): d = V(d).normalized(); u = (X - d * d.x).normalized(); w = u.cross(d) * -1; w = w if w.z > 0 else -w; return [c + (u * a + w * b).normalized() * r_ for a, b in ref]
    path_ = [TO, TO + V((0, .020, 0)), TO + V((.001, .040, -.006)), J1 - D * .020, J1 - D * .001]; ref = kd(0)
    def shell_(g): return [ring_k(0, g), ring_k(.012, g)] + [[p.lerp(q, f) for p, q in zip([TO + V((a, .026, b - .002)) for a, b in kd(g)], circ_(TO + V((.001, .040, -.006)), (0, .9, -.35), .0262 + g, ref))] for f in (.5, 1)] + [circ_(J1 - D * .020, D, .0262 + g, ref), circ_(J1 - D * .001, D, .0262 + g, ref)]
    kf = hull([(a, b, .0115) for a, b in KS]) if 'hull' in globals() else round_poly([(-.0455, -.0415), (.0455, -.0395), (.0455, .0415), (-.0455, .0395)], .0125, 6); kh = [(a, b, .0045) for a, b in KS]
    fb = TO + V((.001, .040, -.006)); fdir = V((.10, -.05, .99)).normalized(); OX = [loft(shell_(.0055) + shell_(0)[::-1], m, closed=True), plate(kf, .010, TO + V((0, .0050, 0)), X, Z, kh + [kd(.0002)], m, .0014), plate(o3, .011, J1 - D * .0055, XX, EE, h3, m, .0014)]
    OX = [cut(OX[0], cyl(fb + fdir * .012, fb + fdir * .06, .0098, m, 20)), *OX[1:], lathe([(.0245, .0135), (.0355, .0130), (.0355, .0092), (.0245, .0092)], fb, fdir, 28, m, closed=True), cyl(TO + V((.030, .036, .004)), TO + V((.047, .036, .004)), .0070, m, 18)]
    part('ex_joint_pipe', *OX); part('ex_gasket_turbo_inlet', plate([(TF.x + SH.x + a, TF.y + SH.y + b) for a, b in round_poly([(-.044, -.036), (.044, -.036), (.044, .036), (-.044, .036)], .013, 6)], .0014, (0, 0, .54575), X, Y, [(.165, .165, .0202)] + [(.165 + a, .165 + b, .0045) for a in (-.030, .030) for b in (-.024, .024)], 'steel', .0002))
    part('ex_gasket_turbo_outlet', plate(kf, .0014, TO - V((0, .00075, 0)), X, Z, kh + [kd(.0010)], 'steel', .0002)); sensor('f', fb + fdir * .0355, fdir, [(.2140, .2800, .5740), (.2200, .2980, .5480)], (.218, BELL_Y + .020, .497 + .055), (0, .4, .9))
    P0 = J1 + D * .0018; go = fl3(.0118, .0375, .0280); part('ex_gasket_manifold_outlet', plate(go[0], .0016, J1 + D * .0008, XX, EE, go[1], 'gasket', .0003), ring(J1 + D * .0008, D, .0312, .0277, .0022, 'steel', 40, .0004))
    part('ex_manifold_outlet_nuts', *[o for a in FA for q in [XX * FR * math.cos(math.radians(a)) + EE * FR * math.sin(math.radians(a))] for o in (cyl(J1 - D * .008 + q, J1 + D * .030 + q, .005, 'steel_dark', 14, bevel=.001), ring(P0 + D * .0108 + q, D, .010, .0052, .002, 'steel', 24), hex_nut(P0 + D * .0118 + q, D))])
    part('ex_joint_nuts', *[nut(TO + V((a, .0100, b)), Y, .008, 'steel_dark') for a, b in KS])
    fp = fillet_path([P0, P0 + D * .040, (.198, .425, .300), (.200, .570, .170), (.178, .850, .170), (.108, .985, .188), CATF - CA * .004], .110, 9)
    # two covers over the joint pipe
    def half(a0, a1, r0, y0, y1):
        c0, c1 = TO + V((0, y0, 0)), J1 - D * .012; rows = []
        for i in range(13): f = i / 12; c = c0.lerp(c1, f); d = V((0, 1, 0)).lerp(D, f).normalized(); u = (X - d * d.x).normalized(); w = u.cross(d); w = w if w.z > 0 else -w; rows.append([c + (u * math.cos(t) * (1 + .22 * (1 - f)) + w * math.sin(t)) * (r0 - .004 * f) for t in [a0 + (a1 - a0) * j / 16 for j in range(17)]])
        return sheet(rows, .0010, 'cast_alu', 'half', 1)
    c1_, c2_ = half(-1.35, .62, .0500, .018, .080), half(.70, 2.9, .0480, .018, .080); apply(c1_); apply(c2_); c2_ = cut(c2_, cyl(fb, fb + fdir * .09, .0190, 'cast_alu', 32)); bt_ = TO + V((.0475, .036, .004)); pb_, nb_ = surf(c1_, bt_ + X * .05, (-1, 0, 0)); part('ex_joint_shield_1', c1_, cyl(pb_ - X * .0025, pb_ + X * .0002, .0085, 'cast_alu', 24, bevel=.0005)); pc_, nc_ = surf(c2_, TO + V((-.022, .034, .10)), (0, 0, -1)); part('ex_joint_shield_2', c2_)
    part('ex_joint_shield_bolts', bolt(pb_ + X * .0008, X, .006, .012, 'steel_dark'), bolt(pc_ + nc_ * .0008, nc_, .006, .014, 'steel_dark'))
    rows = [[V((x, y, z)) for y in [.120 + .088 * k / 12 for k in range(13)]] for x, z in ((.206, .5395), (.232, .5370), (.2510, .5220), (.2580, .4950), (.2620, .4600), (.2620, .4300), (.2600, .4080))]; tb = sheet(rows, .0010, 'cast_alu', 'tc', 1); apply(tb); part('ex_turbo_shield', tb, *[bolt(p + n * .0008, n, .006, .012, 'steel_dark') for p, n in [surf(tb, (.35, y, z), (-1, 0, 0)) for y, z in ((.136, .500), (.192, .440))]])
    LG = on(fp, LY)[0]; bx = LG.x - .0340; bz = LG.z + .006; by = BELL_Y + .0310
    part('ex_front_pipe_bracket', plate(round_poly([(LY + .016, bz - .016), (LY + .016, bz + .012), (by + .004, .372), (by - .001, .372), (by - .001, bz - .018)], .006, 4), .004, (bx, 0, 0), Y, Z, [(LY, bz, .0052)], 'steel_dark', .001), plate(round_poly([(bx + .001, bz - .018), (bx + .001, .372), (.140, .372), (.140, .334), (.150, .318)], .006, 4), .004, (0, by, 0), X, Z, [(.158, .353, .0085)], 'steel_dark', .001), bolt((bx - .002, LY, bz), -X, .010, .020))
O_ = [tube(fp, FPR, 'exhaust', 28, wall=.0016), plate(o3, .009, P0 + D * .0055, XX, EE, h3, 'exhaust', .0014), lathe([(0, .0325), (.004, .030), (.007, .0268), (.007, .0262), (0, .0262)], P0 + D * .0098, D, 32, 'exhaust', closed=True), flange2(CATF - CA * .0045, CA, (.35, 0, 1), .0265, .086, .009), lathe([(0, .0325), (-.004, .030), (-.007, .0268), (-.007, .0262), (0, .0262)], CATF - CA * .009, CA, 32, 'exhaust', closed=True)]
if not TURBO: O_[0] = cut(O_[0], cyl(fb + fdir * .010, fb + fdir * .05, .0100, 'exhaust', 20)); O_.append(boss(fb, fdir, FPR))
dense = resample(fp, .468, 1.006, .022); N = len(dense)
O_ += [tube(dense, [FPR + .0008 + .0052 * min(1, min(i, N - 1 - i) / 1.5) for i in range(N)], 'cast_alu', 28, wall=.0012), seam(dense, FPR + .0060, .007, 'cast_alu')]
part('ex_front_pipe', *O_)
lg, lt = on(fp, LY); ex_ = V((-1, 0, 0)); ex_ = (ex_ - lt * ex_.dot(lt)).normalized(); up_ = lt.cross(ex_).normalized(); RL = Matrix((ex_, lt, up_)).transposed()
part('ex_front_pipe_clamp', ring(lg, lt, FPR + .0034, FPR + .0002, .022, 'steel_dark', 44, .0004), *[box(lg + ex_ * (FPR + .0030) + V((0, 0, .006)) + up_ * s * .0085, (.0120, .022, .0032), 'steel_dark', .0006, 2, rot=RL) for s in (1, -1)], box(LG + V((-.0290, 0, .006)), (.0070, .026, .024), 'steel_dark', .001, 2), nut(LG + V((-.0345, 0, .006)), X, .010, 'steel_dark'))

# ---------------------------------------------------------------- middle pipe: flange, catalyst, flat silencer box and pipe in one piece up to the joint in front of the silencer
CS = [(d if i < 9 else d_, *q_) for i, (d, *q_) in enumerate(cat_st()) for d_ in [KL * .3075]]; CSi = [(d if i < 9 else d_, *q_) for i, (d, *q_) in enumerate(cat_st(-.0016)) for d_ in [KL * .3075]]
O_ = [body(ell, CS + CSi[::-1], cs, CU, CV, CA, 'exhaust', closed=True), flange2(cs + CA * .0045, CA, (.35, 0, 1), .0262, .086, .009)] + [body(ell, [(d - .003, .0572, .0422), (d - .001, .0588, .0438), (d + .001, .0588, .0438), (d + .003, .0572, .0422), (d + .003, .0569, .0419), (d - .003, .0569, .0419)], cs, CU, CV, CA, 'exhaust', closed=True) for d in (.096, .162, .228)]
sp_ = [lid(o, cs + CA * .155 * KL, .222 * KL, CA, Z) for o in (O_[0], *O_[2:])]; part('ex_cat_shell', *[a for a, _ in sp_], O_[1]); part('ex_cat_shell_upper', *[b for _, b in sp_])
RC = V((.076, (R0.y + R1.y) / 2, .1600)); RT = Matrix.Rotation(math.radians(9), 3, RA) @ (X - RA * RA.x).normalized(); RV = RA.cross(RT) if RA.cross(RT).z > 0 else RT.cross(RA); RL_ = .098          # flat silencer box ahead of the axle: middle, wide axis, half length
ML, ME = V((.1748, 2.6897, .275)), V((-.3247, 2.7123, .275)); MA = (ME - ML).normalized(); LM = (ME - ML).length; MU = (Y - MA * MA.y).normalized()          # place, 2.6 degrees of slant and 9 degrees of tilt: camera of a 1999 car's photo from behind, solved on nine points
MU, MV = MU * math.cos(math.radians(9)) + Z * math.sin(math.radians(9)), Z * math.cos(math.radians(9)) - MU * math.sin(math.radians(9)); MH = (.1175, .0775); so = sup(1, 1, 2.35, 72)          # silencer: 500 long, 235 wide, 155 high (photo of a used part, scaled by its pipe)
T1, T2, T3 = (.052, .026, MR), (-.055, 0, .021), (.045, -.038, .0235)          # its three pipes: in, back, out
FS = mp(-.128, -.046, -.034); nF = V((-.84, -.54, -.10)).normalized()          # joint in front of the silencer: middle and direction, from the silencer towards the pipe
uF = V((.12, -.30, 1)); uF = (uF - nF * uF.dot(nF)).normalized()
mp1 = fillet_path([CATR - CA * .010, CATR + CA * .040, (.083, 1.460, .186), RC - RA * (RL_ + .020), RC - RA * (RL_ - .014)], .06, 5)
mp2 = fillet_path([RC + RA * (RL_ - .014), RC + RA * (RL_ + .030), *([(.119, 1.960, .166), (.124, 2.045, .190), (.127, 2.112, .190), (.130, 2.250, .153)] if TURBO else [(.119, 1.990, .156), (.126, 2.120, .146)]), (.130, 2.340, .148), (.150, 2.455, .222), FS + nF * .085, FS + nF * .004], .064, 9)
O_ = [tube(mp1, MR, 'cast_alu', 26, wall=.0015), tube(mp2, MR, 'cast_alu', 28, wall=.0015), flange2(FS + nF * .0052, nF, uF, .0252, .086, .008), lathe([(0, .031), (.004, .029), (.007, .0258), (.007, .0252), (0, .0252)], FS + nF * .009, nF, 32, 'exhaust', closed=True), ring(cs + CA * (KL * .3075 + .0012), CA, .0282, .0252, .004, 'exhaust', 36, .0012)]
rb, rt = on(mp1, 1.441); rdir = V((.36, 0, .93)); rdir = (rdir - rt * rdir.dot(rt)).normalized(); O_[0] = cut(O_[0], cyl(rb + rdir * .010, rb + rdir * .05, .0100, 'exhaust', 20)); O_.append(boss(rb, rdir, MR))
hg = on(mp2, 1.800)[0]; O_.append(hk([hg + X * (MR - .001), hg + X * (MR + .022), hg + V((MR + .032, 0, .014)), hg + V((MR + .032, .040, .014))]))          # the pipe's only hanger rod, behind the box
part('ex_mid_pipe', *O_)
drop('ex_resonator', 'ex_resonator_upper', 'ex_resonator_core', 'ex_resonator_shield'); rso = sup(1, 1, 2.5, 60); RH = (.0610, .0430)
o = body(rso, [(d, a, b) for d, a, b in ((-RL_ - .004, RH[0] + .0024, RH[1] + .0024), (-RL_ - .004, RH[0] - .0004, RH[1] - .0004), (-RL_ + .004, RH[0] - .0004, RH[1] - .0004), (RL_ - .004, RH[0] - .0004, RH[1] - .0004), (RL_ + .004, RH[0] - .0004, RH[1] - .0004), (RL_ + .004, RH[0] + .0024, RH[1] + .0024), (RL_ - .004, RH[0] + .0024, RH[1] + .0024), (RL_ - .005, RH[0] + .0010, RH[1] + .0010), (-RL_ + .005, RH[0] + .0010, RH[1] + .0010), (-RL_ + .004, RH[0] + .0024, RH[1] + .0024))], RC, RT, RV, RA, 'zinc', closed=True)
a_, b_ = lid(o, RC, .4, RA, Z, 'zinc'); ends_ = [plate([(a * (RH[0] - .0008), b * (RH[1] - .0008)) for a, b in rso], .0015, RC + RA * s * RL_, RT, RV, [(0, 0, MR + .0003)], 'exhaust', .0004) for s in (1, -1)]
part('ex_resonator', a_, *ends_, *[ring(RC + RA * s * (RL_ + .0016), RA, MR + .004, MR, .003, 'exhaust', 32, .0012) for s in (1, -1)]); part('ex_resonator_upper', b_)
part('ex_resonator_core', perf_tube(RC - RA * (RL_ - .0135), RC + RA * (RL_ - .0135), MR - .0004, 22, 16, .27), body(rso, [(-RL_ + .010, MR + .0012, MR + .0012), (-RL_ + .010, RH[0] - .0020, RH[1] - .0020), (RL_ - .010, RH[0] - .0020, RH[1] - .0020), (RL_ - .010, MR + .0012, MR + .0012)], RC, RT, RV, RA, 'friction', closed=True))
yS = 2.100 if TURBO else 2.050          # the Mazdaspeed has a cross bar under the pipe at y 2.053 to 2.091: there the pipe rises and its shield begins behind it
part('ex_mid_pipe_shield', gutter(mp2, yS, 2.345, MR + .0085, 82, (-.80, 0, .60)), *[clampband(*on(mp2, y), MR + .0002, .016, (-.55, 0, -.83)) for y in (yS + .022, 2.322)], *[box(on(mp2, y)[0] + V((-.80, 0, .60)) * (MR + .0050), (.012, .014, .0075), 'zinc', .001, 1, rot=Matrix.Rotation(math.radians(-53), 3, 'Y')) for y in (yS + .022, 2.322)])

# ---------------------------------------------------------------- silencer: oval case across the tail, its inlet leaves the left end and turns back in a U to the joint
wall_ = lambda g: (MH[0] + g, MH[1] + g); O_ = [body(so, [(.002, *MH), (LM - .002, *MH), (LM - .002, *wall_(-.0014)), (.002, *wall_(-.0014))], ML, MU, MV, MA, 'zinc', closed=True)]
E2 = 2 / 2.35; onS = lambda t, g=0: (MH[0] * math.copysign(abs(math.cos(t)) ** E2, math.cos(t)) + g * math.cos(t), MH[1] * math.copysign(abs(math.sin(t)) ** E2, math.sin(t)) + g * math.sin(t))
O_.append(loft([[mp(d, *onS(t, g)) for t, g in ((1.02, -.0004), (1.02, .0012), (1.10, .0018), (1.18, .0012), (1.18, -.0004))] for d in (.0135, LM - .0135)], 'zinc'))          # lap seam along the rear upper side
part('ex_silencer_shell', *O_); ENDS = []
for e, sg, T in ((0, 1, T1), (LM, -1, T3)):
    ENDS.append([body(so, [(e + sg * d, *wall_(g)) for d, g in ((.013, .0002), (.013, .0026), (.010, .0040), (.002, .0044), (-.0010, .0036), (-.0022, .0014), (-.0016, -.0012), (.0062, -.0040), (.0062, -.0056), (-.0006, -.0030), (.0008, .0002))], ML, MU, MV, MA, 'zinc', closed=True),
                 plate([(a * (MH[0] - .0050), b * (MH[1] - .0050)) for a, b in so], .0016, mp(e + sg * .0070, 0, 0), MU, MV, [(T[0], T[1], T[2] + .0004)], 'zinc', .0004), ring(mp(e + sg * .0055, T[0], T[1]), MA, T[2] + .006, T[2], .004, 'zinc', 36, .0015)])
part('ex_silencer_baffles', bp(.150, [(0, .046, .008), (-.004, -.046, .008), (-.090, .020, .006)]), bp(.340, [(0, .046, .008), (-.004, -.046, .008), (-.090, -.020, .006)]), *[body(so, [(d - .005, *wall_(-.0015)), (d + .005, *wall_(-.0015)), (d + .005, *wall_(-.0030)), (d - .005, *wall_(-.0030))], ML, MU, MV, MA, 'steel_dark', closed=True) for d in (.150, .340)])
def tubes(T, a, b): r = T[2]; q = lambda d: mp(d, T[0], T[1]); return [tube([q(a), q(.165)], r, 'exhaust', 28, wall=.0013), perf_tube(q(.165), q(.325), r, 18, 18, .28, 'exhaust'), tube([q(.325), q(b)], r, 'exhaust', 28, wall=.0013)]
part('ex_silencer_tube_in', *tubes(T1, .012, .385)); part('ex_silencer_tube_mid', *tubes(T2, .095, .395)); part('ex_silencer_tube_out', *tubes(T3, .085, LM - .012))
q = lambda T, d: mp(d, T[0], T[1]); e0 = FS - nF * .004; tt = .046 + .098 / .60 * .985; Vx = e0 - nF * ((T1[0] - (e0 - ML).dot(MU)) / -nF.dot(MU))          # where the line through the joint meets the axis of the inlet
Vx = mp((Vx - ML).dot(MA), T1[0], T1[1]); eB = e0 - nF * .034; tU = (eB - Vx).length; dU = (eB - Vx).normalized(); cU = (MA + dU).normalized(); hU = math.acos(MA.dot(dU)) / 2; rU = tU * math.tan(hU); cU = Vx + cU * (tU / math.cos(hU)); wU = MA.cross(dU).normalized()
up_ = [q(T1, .010), q(T1, -.004)] + [cU + Matrix.Rotation(-(math.pi - 2 * hU) * k / 24, 3, wU) @ (Vx + MA * tU - cU) for k in range(25)] + [e0]          # one round bend between the inlet's axis and the joint
hr0 = mp(-.004, -.088, .040)
br_ = [[FS - nF * .0095 + uF * b + (mp(.0, -.05, b * .9) - (FS - nF * .0095 + uF * b)) * t + nF * (.006 * math.sin(math.pi * t) + .0045 * math.exp(-(b / .013) ** 2)) for b in [(-.034 + .0068 * k) for k in range(11)]] for t in [k / 8 for k in range(9)]]          # bracket plate between joint and case, pressed with a rib
part('ex_silencer_end_l', *ENDS[0], hk([hr0, mp(-.022, -.088, .050), mp(-.026, -.088, .074), mp(-.074, -.088, .074)]))
part('ex_silencer_inlet', tube(up_, MR, 'exhaust', 28, wall=.0015), flange2(FS - nF * .0052, nF, uF, .0252, .086, .008), sheet(br_, .0025, 'exhaust', 'strut', 1))
part('ex_gasket_silencer', gasket2(FS, nF, uF, .0275, .086)); sj = [FS + uF * s * .043 for s in (1, -1)]
part('ex_silencer_nuts', *[hex_nut(p + nF * .0092, nF) for p in sj]); part('ex_silencer_studs', *[join([cyl(p - nF * .013, p + nF * .022, .005, 'steel_dark', 14, bevel=.001), lathe([(.0095, 0), (.0095, .0085), (.0125, .0085), (.0135, 0)], p, -nF, 20, 'steel_dark')]) for p in sj])
to = q(T3, LM - .012); TE = V((-.516, 3.050, .262)); tp = fillet_path([to, to + MA * .090, (-.462, 2.852, .252), (-.512, 2.905, .252), TE], .060, 10); TD = (tp[-1] - tp[-2]).normalized()
part('ex_tail_pipe', tube(tp[:-1] + [TE - TD * .100], .0235, 'cast_alu', 28, wall=.0014), lathe([(-.150, .0238), (-.146, .0258), (-.118, .0325), (-.110, .0335), (-.004, .0335), (0, .0330), (0, .0316), (-.108, .0318), (-.116, .0308), (-.144, .0243), (-.150, .0236)], TE, TD, 44, 'cast_alu', closed=True))
hs_ = to + MA * .066; part('ex_tail_stiffener', loft([[p + MU * a + MV * b for a, b in ((-.024, .020), (.022, .020), (.022, .0226), (-.024, .0226))] for p in (to + MA * .0115, to + MA * .070)], 'exhaust'), hk([hs_ + MV * .024 - MA * .012, hs_ + MV * .024 + MA * .030 - Y * .004, hs_ + V((-.050, .006, .056)), hs_ + V((-.092, .006, .056))]))
hr1 = mp(LM + .004, -.088, .040); part('ex_silencer_end_r', *ENDS[1], hk([hr1, mp(LM + .022, -.088, .050), mp(LM + .026, -.088, .074), mp(LM + .074, -.088, .074)]))
h = rubber('ex_hanger_mid', hg + V((MR + .032, .026, .014)), Y, Z); bodyhook('ex_hanger_mid_hook', h, Y, (h.x + .016, h.y - .040, .2620), (0, .92, -.39), X, (.046, .024))
for sd_, c_, a_ in (('l', mp(-.060, -.088, .074), MA), ('r', mp(LM + .060, -.088, .074), -MA)): h = rubber('ex_hanger_silencer_' + sd_, c_, a_, Z); bodyhook(f'ex_hanger_silencer_{sd_}_hook', h, a_, V(h) - V(a_) * .042 + Z * (.4155 - h.z), -Z, Y)
h = rubber('ex_hanger_tail', hs_ + V((-.080, .006, .056)), X, Z); bodyhook('ex_hanger_tail_hook', h, -X, V((h.x + .052, h.y, .4155)), -Z, Y)

# ---------------------------------------------------------------- shield above the silencer: square to the car, wider than that of the first generation, two lobes with bolts on the left, its rear edge bent down (1999 cars from behind and from below)
SBN = [(.345, 2.782), (.358, 2.665), (-.190, 2.838), (-.262, 2.600)]
def msz_(x, y): return .4120 - max(0, y - 2.745) * .52 - .0035 * max(bump(x, c - .022, c + .022, .012) * bump(y, 2.53, 2.72, .012) for c in (.130, .010, -.110, -.220)) + .0030 * max(math.exp(-(((x - a) / .013) ** 4 + ((y - b) / .013) ** 4)) for a, b in SBN)
def msn(s, t):
    x = .375 - .665 * s; a = lin(s, [(0, 2.655), (.03, 2.640), (.20, 2.620), (.26, 2.600), (.315, 2.510), (.35, 2.495), (.96, 2.495), (1, 2.510)]); b = lin(s, [(0, 2.815), (.03, 2.830), (.10, 2.832), (.145, 2.868), (.17, 2.872), (.97, 2.872), (1, 2.862)]); y = a + (b - a) * t; y -= .030 * t * max(0, x + .29) / .56; return V((x, y, msz_(x, y)))
drop('ex_shield_silencer'); part('ex_shield_silencer', tray(msn, 72, 34, sub=0), *[bolt(V((x, y, msz_(x, y) - .0010)), -Z, .006, .010) for x, y in SBN])

# ================================================================= fuel tank: only the left sump is left, the charcoal canister hangs where the right one was
drop('ex_tank_lower', 'ex_tank_baffle_r', 'ex_check_valve', 'ex_hose_vapor', 'ex_hose_evap_tank', 'ex_line_evap', 'ex_hose_filter_out', 'ex_filler_hose')
low = loft([rbt(*s) for s in lowS[:3]] + skin_(lowS[:3])[::-1], TK, closed=True); flg = tilt(plate(fo, .0008, (0, 0, -.0004), X, Y, [b0(.3175, 1.8155, 2.2895, .056)] + [(x, y, .0045) for x, y in TB], TK, .0002), FZ)
pan = tilt(plate(b0(.2982, 1.8178, 2.2562, .045), .0011, (0, 0, -.0032), X, Y, [[(p.x, p.y) for p in lobe(0, 5)]], TK, .0002), FZ)
sump = [loft([lobe(0, i) for i in range(6)] + [lobe(0, i, .001) for i in range(5, 0, -1)] + [[p + Z * .0010 for p in lobe(0, 0, .001)]], TK, cap=False), fan(lobe(0, 0)), fan(lobe(0, 0, .001), .0010)]
part('ex_tank_lower', low, pan, *sump, flg, lathe([(0, 0), (0, .0095), (-.004, .0095), (-.0055, .008), (-.0055, 0)], (.17, 1.892, .2622), (0, -.204, .979), 6, 'zinc_yellow'), ring((.17, 1.892, .2628), (0, -.204, .979), .0125, .006, .0016, 'copper', 28))
part('ex_tank_baffle_r', baf(-.205, False))
# heat insulator: two sheets one inside the other, a bowl round the sump above the exhaust pipe, flat to the right above the canister
_xs = [-.322 + .352 * k / 18 for k in range(18)] + [.030 + .004 * k for k in range(5)] + [.0485 + .002 * k for k in range(18)] + [.088 + .182 * k / 10 for k in range(11)] + [.274 + .004 * k for k in range(12)]; _xs = _xs[::-1]
def insu(g):
    sm = lambda w: (w := max(0, min(1, w))) * w * (3 - 2 * w)
    def f(s, t):
        x = _xs[round(s * (len(_xs) - 1))]; y = 1.7930 + .2270 * t; hi = FZ(y) - .0100 - g; near = sm((y - 1.948) / .024); w = sm(min((x - .046 - .0165 * near + g * .5) / (.012 - .008 * near), (.291 + g * .3 - x) / .012, (y - (1.8070 - g * .5)) / .016))
        lo = max(.2525 + (y - 1.842) * .2087 - .0074 - g, .2460 - g, .3010 + (y - 1.9885 - g * .9) / .523); return V((x, y, hi + (min(lo, hi) - hi) * w))
    return f
IH = [(.302, 1.7965), (-.110, 1.7965)]
for k, g in (('ex_tank_insulator', .0), ('ex_tank_insulator_outer', .0060)): part(k, cut(tray(insu(g), len(_xs) - 1, 44, .0009, 'zinc'), cyl((.2450, 1.7740, .3090), (.3300, 1.8540, .2550), .0100, 'zinc', 24)))          # slot for the cable of the parking brake
part('ex_tank_insulator_bolts', *[bolt(V((x, y, FZ(y) - .0172)), -Z, .006, .018) for x, y in ((.306, 1.930), (.306, 2.003), (-.306, 1.900), (-.306, 2.003))])

# ---------------------------------------------------------------- charcoal canister with its valves, hung below the insulator on the right
CSL = .2531; CB = V((-.2350, 1.9350, FZ(1.9350) - .0665)); cw, cd_, ch = .090, .070, .0400          # middle; half length across the car, half depth, half height
cbx = lambda g: round_poly([(-cd_ + g, -ch + g), (cd_ - g, -ch + g), (cd_ - g, ch - g), (-cd_ + g, ch - g)], .022, 6); csec = lambda x, g: [V((x, CB.y + a, CB.z + b + a * CSL)) for a, b in cbx(g)]
can_ = lambda S, m='black_plastic': loft([csec(CB.x + x, g) for x, g in S], m, closed=True)
part('ex_canister', can_([(-cw + .006, .003), (-cw + .016, .0), (cw - .010, 0), (cw - .010, .0022), (-cw + .017, .0022), (-cw + .008, .0050)]), loft([csec(CB.x - cw + .006, .003), csec(CB.x - cw + .002, .008), csec(CB.x - cw + .004, .009), csec(CB.x - cw + .008, .005)], 'black_plastic'), *[can_([(x - .003, .0002), (x - .002, -.0020), (x + .002, -.0020), (x + .003, .0002)]) for x in (-.050, 0, .050)])
part('ex_canister_lid', loft([csec(CB.x + cw - .0095, 0), csec(CB.x + cw - .0095, -.0030), csec(CB.x + cw - .004, -.0030), csec(CB.x + cw, .002), csec(CB.x + cw + .003, .010)], 'black_plastic'))
part('ex_canister_charcoal', loft([csec(CB.x + x, .0045) for x in (-cw + .020, .004)], 'rubber'), loft([csec(CB.x + x, .0045) for x in (.010, cw - .018)], 'rubber')); part('ex_canister_felt', *[loft([csec(CB.x + x, .0040), csec(CB.x + x + .004, .0040)], 'natural_plastic') for x in (-cw + .0135, .0050, cw - .0165)])
cn_ = lambda y, z, r=.0052, l=.026: (lambda a: (join([tube([a + X * .012, a - X * l], r, 'black_plastic', 18, wall=.0012), ring(a - X * (l - .004), X, r + .0009, r - .0004, .003, 'black_plastic', 20, .0006), lathe([(0, r + .004), (.004, r), (0, r)], a, -X, 20, 'black_plastic', closed=True)]), a))(V((CB.x - cw + .002, CB.y + y, CB.z + z + y * CSL)))
NP = {'tank': cn_(-.034, .012), 'purge': cn_(-.006, .018), 'air': cn_(.026, -.010, .0078)}          # three nipples on the outboard end: from the tank, to the engine, fresh air
part('ex_canister_nipples', *[o for o, _ in NP.values()]); NE = {k: a - X * .024 for k, (_, a) in NP.items()}
zt = lambda y: CB.z + ch + (y - CB.y) * CSL
def cbr():          # bracket: a cradle on the insulator with four tongues that carry the canister
    o = [box((CB.x, CB.y + s * .046, zt(CB.y + s * .046) + .0050), (.150, .022, .0024), 'steel_dark', .0006, 2) for s in (1, -1)] + [box((CB.x + a, CB.y, zt(CB.y) + .0074), (.018, .012, .0022), 'steel_dark', .0006, 2) for a in (-.052, .052)]
    o += [cyl((CB.x + a, CB.y + b, zt(CB.y + b)), (CB.x + a, CB.y + b, FZ(CB.y + b) - .0170), .0075, 'steel_dark', 16, bevel=.001) for a in (-.052, .052) for b in (-.046, .046)]; return o
part('ex_canister_bracket', *cbr(), *[plate(round_poly([(-.014, -.050), (.014, -.050), (.014, .008), (-.014, .008)], .004, 3), .0020, (CB.x + a, CB.y + s * (cd_ + .0024), zt(CB.y + s * cd_) + .001), X, Z, [(0, -.040, .0035)], 'steel_dark', .0004) for a in (-.045, .045) for s in (1, -1)])
part('ex_canister_nuts', *[bolt((CB.x + a, CB.y + s * (cd_ + .0036), zt(CB.y + s * cd_) - .039), (0, s, 0), .006, .010, 'zinc_yellow') for a in (-.045, .045) for s in (1, -1)])
def qc(at, d, r=.0042, mt='black_plastic'):          # quick connector at the end of a plastic hose; at = end of the steel pipe inside it, d = from the hose towards the pipe
    d = V(d).normalized(); at = V(at); a, u_, w_ = _frame(d); R = Matrix((u_, a, w_)).transposed()
    return [box(at + d * .003, (.0135, .017, .0135), mt, .0025, 2, rot=R), cyl(at - d * .017, at - d * .005, r + .0020, mt, 18, bevel=.0008), box(at + d * .0025 + w_ * .0068, (.0070, .0110, .0024), 'white_plastic', .0006, 1, rot=R)] + [ring(at - d * (.0125 + .003 * k), d, r + .0026, r + .0012, .0016, mt, 18, .0003) for k in range(3)]
ph = lambda pts, r=.0042, n=8: tube(smooth_path(pts, n), r, 'black_plastic', 14, wall=.0010)          # hard plastic hose
# ---------------------------------------------------------------- valves on the tank: rollover valve (as before), pressure control valve, pressure sensor
TV = top(-.1380, 1.9750, .0100); tm = Matrix.Translation(TV) @ TR.to_4x4()
put(tm, part('ex_tpcv', lathe([(.0060, 0), (.0060, .0098), (.0085, .0125), (.0165, .0130), (.0175, .0150), (.0205, .0150), (.0215, .0125), (.0265, .0110), (.0280, .0080), (.0280, 0)], (0, 0, 0), Z, 32, 'black_plastic'), tube([(-.008, 0, .0098), (-.030, 0, .0098)], .0038, 'black_plastic', 14, wall=.0010), tube([(.002, .008, .0098), (.002, .028, .0098)], .0038, 'black_plastic', 14, wall=.0010), box((0, .0030, .0030), (.018, .034, .0022), 'steel_dark', .0005, 2), bolt((0, .0165, .0042), Z, .004, .008)))
TS = top(-.0550, 1.9900); ts = Matrix.Translation(TS) @ TR.to_4x4()
put(ts, part('ex_tank_pressure_sensor', box((0, 0, .0135), (.024, .030, .013), 'black_plastic', .0020, 2), cyl((0, 0, 0), (0, 0, .008), .0060, 'black_plastic', 18), ring((0, 0, .0012), Z, .0105, .0058, .0024, 'rubber', 28, .0006), box((-.020, 0, .0140), (.018, .015, .0105), 'black_plastic', .0015, 2), *[box((-.0292, y, .0140), (.0030, .0009, .0022), 'brass', 0, 1) for y in (-.0045, 0, .0045)]))
if YEAR > 2004: drop('ex_tank_pressure_sensor')          # 2005: the air pump tests the tank; no pressure sensor in the location drawing nor among the computer's places
vp = lambda M, p: M @ V(p)
part('ex_hose_vapor', fuel_hose([VV + X * -.018 + tn * .010, VV + X * -.034 + tn * .010, vp(tm, (.0045, .034, .0092)), vp(tm, (.002, .028, .0098)), vp(tm, (.002, .012, .0098))], .0058))
drop('ex_hose_evap_front'); te_, td_ = TOP['evap']; part('ex_line_evap', ln(LN['evap'][:-1] + smooth_path([te_, te_ + td_ * .040, V((-.3400, .0900, .5690)), V((-.3370, .0300, .5700)), V((-.3370, .0140, .5700))], 6), .0040), ln(fillet_path([(LX['evap'], 1.6575, LZ), (-.2970, 1.676, LZ), (-.2970, 1.693, LZ), (-.316, 1.745, .205), (-.322, 1.775, .222)], .016, 6), .0040)); ev = V((-.322, 1.775, .222))
part('ex_hose_purge', fuel_hose([ev + V((.004, -.020, -.0110)), ev, (-.3440, 1.812, .2440), (-.3580, 1.858, .272), (-.364, 1.902, .315), NE['purge'] - X * .012, NE['purge'], NE['purge'] + X * .018], .0066))
part('ex_hose_evap_tank', fuel_hose([NE['tank'] + X * .018, NE['tank'], (-.3500, 1.891, .3165), (-.3330, 1.862, .3230), (-.3280, 1.830, .3290), (-.3310, 1.795, .3420), (-.3300, 1.7795, .3600), (-.3260, 1.792, .400), (-.3230, 1.822, .450), (-.3190, 1.832, .500), (-.3085, 1.838, .530), (-.3085, 1.838, .562), (-.3050, 1.862, .5895), (-.2920, 1.895, .6115), (-.2680, 1.947, .6235), (-.2400, 1.9690, .6245), (-.2050, 1.9725, .6246), vp(tm, (-.042, 0, .0098)), vp(tm, (-.028, 0, .0098)), vp(tm, (-.012, 0, .0098))], .0062))
# fresh air: drain valve, filter, chamber
VD = V((-.398, 1.962, .3520)); vb = V((0, -.35, .94)).normalized()
part('ex_cdcv', cyl(VD - vb * .020, VD + vb * .012, .0150, 'black_plastic', 28, bevel=.0016), cyl(VD + vb * .012, VD + vb * .022, .0105, 'black_plastic', 24, bevel=.0012), tube([VD + X * .010 - vb * .012, VD + X * .030 - vb * .012], .0070, 'black_plastic', 18, wall=.0012), tube([VD - vb * .018 - X * .004, VD - vb * .036 - X * .004], .0070, 'black_plastic', 18, wall=.0012), box(VD - X * .020 + vb * .002, (.018, .016, .013), 'black_plastic', .0015, 2),
     plate(round_poly([(-.009, -.018), (.009, -.018), (.009, .044), (-.009, .044)], .004, 3), .0020, VD + V((0, -.0168, .004)), X, Z, [(0, .036, .0034)], 'steel_dark', .0005), bolt(VD + V((0, -.0180, .040)), (0, -1, 0), .006, .012))
if YEAR >= 2005:          # 2005: a small air pump with its valve in place of the drain valve (Mazda 2005, emission system, Fig. 10; the place is an estimate)
    drop('ex_cdcv'); RV = Matrix((X, vb.cross(X), vb)).transposed(); pt = VD + V((0, -.0168, .004)); yb = vb.cross(X); yb = yb if yb.y > 0 else -yb
    part('ex_leak_pump', box(VD - vb * .003, (.032, .026, .036), 'black_plastic', .0030, 2, rot=RV), cyl(VD + yb * .010, VD + yb * .036, .0185, 'black_plastic', 32, bevel=.0025), ring(VD + yb * .030, yb, .0197, .0180, .0040, 'black_plastic', 32, .0008), tube([VD + X * .010 - vb * .012, VD + X * .030 - vb * .012], .0070, 'black_plastic', 18, wall=.0012),
         tube([VD - vb * .018 - X * .004, VD - vb * .036 - X * .004], .0070, 'black_plastic', 18, wall=.0012), box(VD - X * .021 + vb * .004, (.016, .016, .013), 'black_plastic', .0015, 2), *[bolt(VD + vb * .0150 + X * x_ - yb * .006, vb, .004, .009) for x_ in (-.011, .011)])
    part('ex_leak_pump_bracket', plate(round_poly([(-.017, -.013), (.017, -.013), (.017, .012), (-.017, .012)], .003, 3), .0018, VD + vb * .0160, X, yb, [(-.011, -.006, .0022), (.011, -.006, .0022)], 'steel_dark', .0004), plate(round_poly([(-.009, .008), (.009, .008), (.009, .044), (-.009, .044)], .004, 3), .0020, pt, X, Z, [(0, .036, .0034)], 'steel_dark', .0005), bolt(pt + V((0, -.0012, .036)), (0, -1, 0), .006, .012))
AF = V((-.400, 2.044, .2860))
part('ex_evap_filter', lathe([(-.034, 0), (-.034, .0170), (-.031, .0200), (.031, .0200), (.031, 0)], AF, Y, 40, 'black_plastic'), *[tube([AF + Y * s * .030, AF + Y * s * .050], .0070, 'black_plastic', 18, wall=.0012) for s in (1, -1)]); part('ex_evap_filter_lid', lathe([(.0312, .0205), (.0312, .0228), (.0345, .0228), (.0362, .0195), (.0362, .0074), (.0345, .0074), (.0345, .0195)], AF, Y, 40, 'black_plastic', closed=True))
EC = V((-.4930, 1.9700, .4550)); part('ex_evap_chamber', lathe([(-.012, 0), (-.012, .0120), (.012, .0135), (.015, .0125), (.015, .0060), (.022, .0050), (.022, 0)], EC, Z, 32, 'black_plastic'), tube([EC - Z * .010, EC - Z * .030], .0065, 'black_plastic', 18, wall=.0012), box(EC + V((.0265, 0, .004)), (.035, .016, .0020), 'steel_dark', .0005, 1), box(EC + V((.0428, 0, .0140)), (.0020, .016, .022), 'steel_dark', .0005, 1), bolt(EC + V((.0416, 0, .0160)), -X, .006, .012))
vh = lambda pid, pts: part(pid, fuel_hose(pts, .0098))
vh('ex_hose_canister_air', [NE['air'] + X * .018, NE['air'], NE['air'] - X * .010, VD + X * .040 - vb * .012, VD + X * .030 - vb * .012, VD + X * .014 - vb * .012])
vh('ex_hose_cdcv_filter', [VD - vb * .020 - X * .004, VD - vb * .036 - X * .004, (-.4015, 1.9800, .3020), (-.4005, 1.9890, .2890), AF - Y * .050, AF - Y * .038])
vh('ex_hose_filter_chamber', [AF + Y * .040, AF + Y * .050, (-.410, 2.108, .289), (-.430, 2.099, .296), (-.4375, 2.068, .300), (-.4380, 2.02, .302), (-.4385, 1.985, .306), (-.4410, 1.966, .315), (-.4560, 1.9500, .338), (-.4780, 1.950, .380), EC - Z * .043, EC - Z * .030, EC - Z * .016])

# ---------------------------------------------------------------- fuel lines: hard plastic hoses with quick connectors; a T at the filter leads what the engine does not take to the regulator in the tank
drop('ex_line_feed', 'ex_hose_filter_in', 'ex_hose_pump_feed'); rv = lambda p: list(reversed(p)); e_, d_ = ends['feed']; r_, rd_ = ends['ret']
f1 = [fin + fa_ * .002, fin + fa_ * .016 + Y * .004, (-.3060, 1.7660, .296), (-.3110, 1.7700, .345), (-.3110, 1.7780, .375), (-.3110, 1.7920, .400), (-.3110, 1.8190, .450), (-.3060, 1.8240, .500), (-.2985, 1.8290, .530), (-.2985, 1.8290, .562), (-.2930, 1.8550, .5860), (-.2760, 1.8880, .6070), (-.2350, 1.9120, .6200), (-.1700, 1.9185, .6225), (-.1250, 1.9200, .6225), (-.0200, 1.9580, .6340), (.0200, 1.9680, .6380), e_ + d_ * .033, e_ + d_ * .004]
part('ex_hose_pump_feed', ph(f1), *qc(fin + fa_ * .002 * 0, -fa_), *qc(e_, -d_))
TJ = hs + hd * .012; tj = V((0, .92, .39)); part('ex_fuel_tee', *qc(hs, -hd), cyl(TJ, TJ + hd * .020, .0062, 'black_plastic', 18, bevel=.0010), cyl(TJ + hd * .010, TJ + hd * .010 + tj * .020, .0058, 'black_plastic', 18, bevel=.0010), *[ring(TJ + hd * .010 + tj * (.013 + .003 * k), tj, .0068, .0054, .0016, 'black_plastic', 18, .0003) for k in range(2)]); bt = TJ + hd * .010 + tj * .018
part('ex_hose_filter_out', ph([TJ + hd * .016, TJ + hd * .030, (-.262, 1.752, .2010), (-.292, 1.748, .2005), sr[-1] + sd * .012, sr[-1] + sd * .002]), *qc(sr[-1], -sd))
part('ex_hose_regulator', ph([bt, bt + tj * .012, (-.2380, 1.8000, .2160), (-.2760, 1.7960, .2260), (-.2960, 1.7830, .2600), (-.3000, 1.7750, .300), (-.3000, 1.7720, .345), (-.3000, 1.7800, .375), (-.3000, 1.7930, .400), (-.3000, 1.8200, .450), (-.2950, 1.8310, .500), (-.2885, 1.8380, .530), (-.2885, 1.8380, .562), (-.2770, 1.8560, .5860), (-.2600, 1.8800, .6080), (-.2130, 1.8990, .6195), (-.1500, 1.9040, .6215), (-.1000, 1.9120, .6215), (-.0150, 1.9430, .6320), (.0300, 1.9480, .6350), r_ + rd_ * .019, r_ + rd_ * .004], .0038), *qc(r_, -rd_))
RG = lambda a, b, c: L(PMX + .030 + a, .006 + b, .500 + c); gx = X
part('ex_regulator', lathe([(.008, 0), (.008, .0070), (.012, .0072), (.012, .0165), (.0205, .0170), (.0205, .0162), (.0130, .0158), (.0130, 0)], RG(0, 0, 0), gx, 36, 'zinc_yellow'), box(RG(.004, 0, 0), (.014, .013, .016), 'zinc', .002, 2), tube(fillet_path([RG(.004, .004, 0), RG(.004, .020, 0), RG(.004, .020, -.030)], .008, 5), .0042, 'zinc', 14, wall=.0009))
part('ex_regulator_cap', lathe([(.0208, .0060), (.0208, .0178), (.0222, .0178), (.0250, .0150), (.0390, .0135), (.0400, .0120), (.0400, 0), (.0390, 0), (.0390, .0118), (.0380, .0125), (.0242, .0140), (.0218, .0160), (.0218, .0060)], RG(0, 0, 0), gx, 36, 'zinc_yellow'))
part('ex_regulator_diaphragm', lathe([(.0200, 0), (.0200, .0155), (.0206, .0155), (.0206, .0080), (.0222, .0078), (.0222, 0)], RG(0, 0, 0), gx, 32, 'rubber')); part('ex_regulator_spring', spring(RG(.0226, 0, 0), RG(.0382, 0, 0), .0068, .0009, 6, 'steel', 8))

# ---------------------------------------------------------------- filler: 40 mm higher over the taller rear damper, one-way valve at the lower end of the neck, breather hose
drop('ex_filler_neck', 'ex_breather_hose'); nb = V((.456, 2.322, .6370))
fnp = fillet_path([FC - fn * .004, FC - fn * .092, (.533, 2.462, .672), (.513, 2.338, .6460), nb], .034, 9)
part('ex_filler_neck', tube(fnp, lambda t: .0265 - .0063 * min(1, max(0, (t - .08) / .22)), TK, 28, wall=.0012), lathe([(-.030, .0268), (-.004, .0300), (0, .0310), (.0015, .0295), (.0015, .0215), (-.018, .0205), (-.030, .0258)], FC - fn * .004, fn, 40, 'zinc', closed=True), lathe([(-.003, .0265), (-.003, .046), (.004, .049), (.005, .047), (-.001, .044), (-.001, .0265)], FC - fn * .042, fn, 48, TK, closed=True),
     tube(fillet_path([FC - fn * .052 + V((-.014, -.012, 0)), FC - fn * .066 + V((-.030, -.036, 0)), (.510, 2.376, .692), (.503, 2.336, .6900), (.459, 2.328, .6830)], .02, 6), .0065, TK, 16, wall=.001), box((.485, 2.405, .5970), (.042, .022, .003), TK, .001, 1), box((.5045, 2.405, .6215), (.003, .022, .050), TK, .001, 1), bolt((.476, 2.405, .5987), Z, .006, .012))
bd = (fnp[-2] - fnp[-1]).normalized(); fhp = smooth_path([nk - nd * .034, nk - nd * .002, (.270, 2.314, .5850), (.320, 2.334, .6020), (.376, 2.331, .6230), nb - bd * .030, nb - bd * .002, nb + bd * .034], 7)
part('ex_filler_hose', tube(fhp, .0245, 'hose', 30, wall=.0035), *bigclamp(*near(fhp, nk - nd * .018), .0245), *bigclamp(*near(fhp, nb + bd * .018), .0245))
part('ex_filler_valve', ring(nb - bd * .001, bd, .0208, .0150, .0035, 'black_plastic', 36, .0006), tube([nb - bd * .001, nb + bd * .016], .0165, 'black_plastic', 28, wall=.0014), plate(disc(.0145, 32), .0010, nb + bd * .0165, *(_frame(bd)[1:]), (), 'black_plastic', .0003), spring(nb + bd * .010 - _frame(bd)[1] * .006, nb + bd * .010 + _frame(bd)[1] * .006, .0014, .0005, 6, 'steel', 6))
part('ex_breather_hose', fuel_hose([lerp(vt[-1], vt[-2], .9), vt[-1], (.312, 2.298, .6300), (.365, 2.320, .6560), V((.459, 2.328, .6830)), V((.4740, 2.3310, .6855))], .0095))
b = bmesh.new(); _w = 0
for q_ in [[rbt(*s) for s in lowS + upS[1:]]] + [[lobe(0, i) for i in range(6)]]: m_ = corner(loft(q_, 'steel')); b.clear(); b.from_mesh(m_.data); _w += abs(b.calc_volume()) * 1000; bpy.data.objects.remove(m_)
b.free(); print('tank volume 1999-2005, litres:', round(_w, 1))
