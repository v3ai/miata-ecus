"""Limited slip differentials, both options, called from driveline.py for the cars before 1996: the viscous unit of 1990-93 and the Torsen of 1994-95. Prefix op_. The page shows them only when asked for, in place of the pieces named in their records (`for`).
Both sit where dr_diff_case stands: same bearings, same ring gear, same bolts. From about March 1995 the Torsen was another type with its gears parallel to the shafts; it is not modelled."""
BORE = .0168
def viscous():
    """Closed drum with slots, flange with eight recessed bolts, after figure 30 on page M-32 of Mazda's 1990 manual. The plates are a drawing of the principle."""
    d = lathe([(-.0682, BORE), (-.0682, .0190), (-.0677, .0195), (-.0525, .0195), (-.0525, .0245), (-.0500, .0290), (-.0480, .0400), (-.0450, .0438), (-.0420, .0446), (.0262, .0446), (.0262, .0486), (.0429, .0486), (.0429, .0720), (.0437, .0728), (.0492, .0728), (.0500, .0720), (.0500, .0300), (.0510, .0265), (.0525, .0245), (.0525, .0195), (.0677, .0195), (.0682, .0190), (.0682, BORE),
        (.0440, BORE), (.0440, .0340), (.0400, .0392), (-.0400, .0392), (-.0440, .0350), (-.0440, BORE)], C, X, 112, 'cast_iron', closed=True)
    ol = round_poly([(-.0095, -.0026), (.0095, -.0026), (.0095, .0026), (-.0095, .0026)], .0025, 5); fl = round_poly([(-.0070, -.0024), (.0070, -.0024), (.0070, .0024), (-.0070, .0024)], .0023, 5); T = []
    for k in range(4):
        q = TAU * (k + .5) / 4; T += [plate(ol, .012, C + yz(q) * .0430 + X * -.0080, X, yz(q + math.pi / 2), bevel=0), plate(fl, .016, C + yz(q + .0) * .0400 + X * .0470, yz(q), yz(q + math.pi / 2), bevel=0)]
    for k in range(8): e = yz(TAU * k / 8) * .0610; T += [cyl(C + e + X * .035, C + e + X * .056, .00505, seg=28), cyl(C + e + X * .0470, C + e + X * .056, .0098, seg=36)]
    part('op_vlsd_case', cut(d, T))
    N = 13; x = lambda i: -.0395 + .0022 * i; hole = lambda r, n, rad, o: [cyl(C + yz(TAU * (k + o) / n) * r - X * .06, C + yz(TAU * (k + o) / n) * r, rad, seg=14) for k in range(n)]
    out = [cut(ring(C + X * x(2 * i), X, .0388, .0215, .0010, 'steel_polished', 64, 0), hole(.0300, 12, .0022, 0)) for i in range(N // 2 + 1)]
    inn = [cut(ring(C + X * x(2 * i + 1), X, .0375, .0196, .0010, 'steel_dark', 64, 0), hole(.0300, 12, .0022, .5)) for i in range(N // 2)]
    part('op_vlsd_plates', *out, *inn); part('op_vlsd_hub', polar([(-.0418, .0190), (-.0132, .0190), (-.0132, spline(.0139, 28, .0009, True)), (-.0418, spline(.0139, 28, .0009, True))], C, X, 168, 'steel', True, Y))

# ================= Torsen: two worms on the output shafts, three pairs of cross gears between them, joined by spur gears at their ends
R1, R2, Z1, Z2, AX = .0180, .0115, 12, 8, .0138; CD = R1 + R2; TB = R1 * Z2 / (Z1 * R2)            # pitch radii, teeth, half the distance in a pair; tangent of the helix angle of the worm
def gear(at, axis, u, r, z, lead, d0, d1, up, dn, bore, ph=0., n=1, mat_='steel'):
    """Gear with straight or helical teeth; u is where the middle of tooth 0 stands at d = 0; lead = turn (radians) per metre."""
    a = V(axis).normalized(); u = V(u).normalized(); w = a.cross(u); at = V(at); p = TAU / z; pr = [(-.31, -dn), (-.25, -.35 * dn), (-.17, .4 * up), (-.10, up), (.10, up), (.17, .4 * up), (.25, -.35 * dn), (.31, -dn)]
    def sec(d, f=None): return [at + a * d + (u * math.cos(t) + w * math.sin(t)) * ((r + h) if f is None else f(t)) for i in range(z) for g, h in pr for t in (p * (i + g + ph) + lead * d,)]
    S = [sec(d0 + (d1 - d0) * i / n) for i in range(n + 1)]; b = bore if callable(bore) else (lambda t: bore); return loft(S + [sec(d1, b)] + [sec(d0 + (d1 - d0) * i / n, b) for i in range(n - 1, -1, -1)], mat_, 'gear', cap=False, closed=True)
def torsen():
    xo = .0300; tw = .0198; rad = lambda k: yz(math.pi / 2 + TAU * k / 3); tan = lambda k: X.cross(rad(k))
    pro = [(-.0355, .0232), (-.0355, .0482), (-.0345, .0490), (.0312, .0490), (.0312, .0533), (.0470, .0533), (.0470, .0795), (.0478, .0803), (.0562, .0803), (.0570, .0795), (.0570, .0400), (.0600, .0300), (.0665, .0270), (.0665, .0212), (.0835, .0212), (.0840, .0207), (.0840, BORE), (xo + .0012, BORE), (xo + .0012, .0232)]
    c = lathe(pro, C, X, 128, 'steel', closed=True); T = []
    for k in range(3):
        T.append(plate(round_poly([(-xo, -tw), (xo, -tw), (xo, tw), (-xo, tw)], .0035, 4), .044, C + rad(k) * .0350, X, tan(k), bevel=0)); T += [cyl(C + rad(k) * CD + X * s * AX - tan(k) * .06, C + rad(k) * CD + X * s * AX + tan(k) * .06, .00405, seg=28) for s in (1, -1)]
    T += [cyl(C + yz(TAU * k / 10) * .0675 + X * .040, C + yz(TAU * k / 10) * .0675 + X * .060, .00505, seg=28) for k in range(10)]; sc = [C + yz(math.pi / 2 + TAU * (k + .5) / 3) * .0410 for k in range(3)]
    T += [cyl(p - X * .037, p - X * .0220, .0030, seg=20) for p in sc]; part('op_torsen_case', cut(c, T))
    cap = lathe([(-.0840, BORE), (-.0840, .0207), (-.0835, .0212), (-.0665, .0212), (-.0665, .0270), (-.0560, .0300), (-.0500, .0400), (-.0470, .0482), (-.0462, .0490), (-.0367, .0490), (-.0357, .0482), (-.0357, .0229), (-.0310, .0229), (-.0310, BORE)], C, X, 128, 'steel', closed=True)
    part('op_torsen_cap', cut(cap, [cyl(p - X * .06, p - X * .030, .0032, seg=24) for p in sc] + [cyl(p - X * .06, p - X * .0420, .0062, seg=28) for p in sc])); part('op_torsen_cap_screws', *[cut(union(cyl(p - X * .0418, p - X * .0225, .0029, 'steel_dark', 24, bevel=.0004), [cyl(p - X * .0478, p - X * .0419, .0055, 'steel_dark', 32, bevel=.0005)]), prism6(p - X * .0482, X, .0025, .0034)) for p in sc])
    flip = Matrix.Rotation(math.pi, 4, Z); at0 = Matrix.Translation(C)
    def worm(): return gear(C, X, Z, R1, Z1, TB / R1, .0009, .0284, .0018, .0021, spline(.0139, 28, .0009, True), -(TB / R1) * AX * Z1 / TAU, 12)
    def turn(o): o.matrix_world = at0 @ flip @ at0.inverted() @ o.matrix_world; bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); return o
    part('op_torsen_worm_l', worm()); part('op_torsen_worm_r', turn(worm())); part('op_torsen_washers', ring(C, X, .0195, .0147, .0014, 'copper', 56, .0002), *[ring(C + X * s * .0296, X, .0200, .0172, .0018, 'copper', 56, .0002) for s in (1, -1)]); G, N = [], []
    for k in range(3):
        r, t = rad(k), tan(k)
        for s in (1, -1):
            m = C + r * CD + X * s * AX; G.append(gear(m, t * s, -r, R2, Z2, 1 / (TB * R2), -.0134, .0134, .0016, .0021, .0043, .5, 12))
            G += [gear(m, t * s, -X * s, AX, 16, 0, d, d + .0050, .0013, .0017, .0043, .25 if s > 0 else .25 + .5) for d in (-.0186, .0136)]
            N.append(cyl(m - t * .0338, m + t * .0338, .0040, 'steel_polished', 28, bevel=.0006))
    part('op_torsen_gears', *G); part('op_torsen_pins', *N)
def prism6(at, d, s, depth): u = _u(d); w = V(d).normalized().cross(u); return loft([[V(at) + V(d).normalized() * h + (u * math.cos(TAU * k / 6) + w * math.sin(TAU * k / 6)) * s for k in range(6)] for h in (0, depth)], 'steel_dark')
viscous() if SMALL else torsen()
flush()
