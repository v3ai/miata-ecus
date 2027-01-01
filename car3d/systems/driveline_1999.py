"""1999 to 2005, called from driveline.py. All of it options (op_): the final drive that goes with the six-speed gearbox, the two limited slip units of these years and the half shafts of the Mazdaspeed car.
Mazda sells the limited slip units only whole and shows only their outside (1999 manual page 03-14-5, 2005 manual figure 19): outer shape from there, seat and bolts those of the ordinary unit,
the gears and cones inside are the usual build of the maker's type, their sizes an estimate."""
BORE = .0168
def outof(pid, *guests):
    """take finished pieces out of a new one: holes for bolts, grooves for rings"""
    for o in PEND[pid][0]:
        for t in [t for g in guests for t in islands(copy(PARTS[g], 'c'))]:
            if near(bb_(outward(o)), bb_(t), -1e-7): cut(o, t)
            else: bpy.data.objects.remove(t)
# ================= final drive of the six-speed cars: 43 / 11 = 3.909 up to 2002, 41 / 10 = 4.100 in 2004 and 2005 (2003 not proven)
NR, NP = (41, 10) if YEAR >= 2004 else (43, 11); XS = .2217 if NP == 10 else .2333; PB = .0225
xp = lambda R: .0258 * KS + XS * (R - RM); tw = lambda d: -(np.arcsin(E / np.hypot(d, E)) - math.asin(E / RM) - np.interp(np.hypot(d, E), _R, _b)) * NR / NP
part('op_six_ring_gear', ring_gear(), smooth=40); G = generate(); prow = []
for i in range(ND): d = D0 + (D1 - D0) * i / (ND - 1); R = math.hypot(d, E); prow.append((d, np.maximum(np.minimum(G[i], xp(R) + .0052 * KS * R / RM), .0125)))
print('pinion six-speed: tip', round(max(g.max() for d, g in prow), 4), 'root', round(min(g.min() for d, g in prow), 4), 'never cut', int((G > 1).sum())); sg = NT * NP
part('op_six_pinion', *pinion_(), smooth=32); outof('op_six_ring_gear', 'dr_ring_gear_bolts'); outof('op_six_pinion', 'dr_pinion_nut')

# ================= helical gears side by side
def gear6(at, th, r, z, lead, d0, d1, up, dn, bore, n=8, mat_='steel'):
    """helical gear along X; th = angle of the middle of a tooth at C's plane; lead = radians per metre; bore a radius or f(angle)"""
    p = TAU / z; pr = [(-.31, -dn), (-.25, -.35 * dn), (-.17, .4 * up), (-.10, up), (.10, up), (.17, .4 * up), (.25, -.35 * dn), (.31, -dn)]; at = V(at); B = bore if callable(bore) else (lambda t: bore)
    def sec(d, inner=False):
        S = []
        for i in range(z):
            for g, h in pr: t = p * (i + g) + lead * d; S.append(at + X * d + yz(th + t) * (B(th + t) if inner else r + h))
        return S
    ds = [d0 + (d1 - d0) * i / n for i in range(n + 1)]; return loft([sec(d) for d in ds] + [sec(d, True) for d in ds[::-1]], mat_, 'gear', cap=False, closed=True)
def mesh_(c1, r1, z1, t1, c2, r2):
    """angle at which gear 2 needs a tooth so that it fills a gap of gear 1; centres as (y, z)"""
    f = math.atan2(c2[1] - c1[1], c2[0] - c1[0]); p = TAU / z1; e = (t1 - f + p / 2) % p - p / 2; return f + math.pi - (e * r1 + p * r1 / 2) / r2
def torsen2():
    """gears parallel to the shafts: two side gears, four pairs of pinions; the two of a pair mesh with each other in the middle and with one side gear each"""
    RS_, ZS, RP, ZP, N, TB = .0200, 20, .0080, 8, 4, .40; R = RS_ + RP; half_a = math.asin(RP / R); ctr = lambda q: (R * math.cos(q), R * math.sin(q)); qs = [TAU * k / N + math.pi / 4 for k in range(N)]
    body = lathe([(-.0840, BORE), (-.0840, .0207), (-.0835, .0212), (-.0665, .0212), (-.0665, .0270), (-.0560, .0300), (-.0500, .0400), (-.0460, .0482), (-.0452, .0490), (.0285, .0490), (.0285, .0533), (.0470, .0533), (.0470, .0795), (.0478, .0803), (.0562, .0803), (.0570, .0795), (.0570, .0402), (.0352, .0402),
                  (.0352, .0224), (-.0352, .0224), (-.0352, BORE)], C, X, 112, 'steel', closed=True)
    T = [cyl(C + V((-.0350, *ctr(q + s * half_a))), C + V((.0356, *ctr(q + s * half_a))), .0101, seg=36) for q in qs for s in (1, -1)]
    T += [plate(round_poly([(-.011, -.003), (.011, -.003), (.011, .003), (-.011, .003)], .0028, 5), .03, C + yz(q) * .045 + X * dx, X, yz(q + math.pi / 2), bevel=0) for q in qs for dx in (-.017, .014)]
    T += [cyl(C + yz(TAU * k / 10) * .0675 + X * .040, C + yz(TAU * k / 10) * .0675 + X * .060, .00505, seg=28) for k in range(10)]; part('op_torsen2_case', cut(body, T))
    cap = lathe([(.0354, BORE), (.0354, .0400), (.0566, .0400), (.0570, .0396), (.0600, .0300), (.0665, .0270), (.0665, .0212), (.0835, .0212), (.0840, .0207), (.0840, BORE)], C, X, 112, 'steel', closed=True)
    arc = lambda q: half_ring(.0380, q - 47, q + 47, 14) + half_ring(.0285, q + 45, q - 45, 14); cap = cut(cap, [plate(arc(90 + 120 * k), .0300, C + X * .0610, Y, Z, bevel=0) for k in range(3)]); part('op_torsen2_cap', cap)
    lead = TB / RP; t0 = .13; A_, B_ = [], []
    for q in qs:
        ca, cb = ctr(q + half_a), ctr(q - half_a); ta = mesh_((0, 0), RS_, ZS, t0, ca, RP); tb = mesh_(ca, RP, ZP, ta, cb, RP); A_.append(gear6(C + V((0, *ca)), ta, RP, ZP, -lead, -.0095, .0345, .0017, .0020, .0022)); B_.append(gear6(C + V((0, *cb)), tb, RP, ZP, lead, -.0345, .0095, .0017, .0020, .0022))
    tr = mesh_(cb, RP, ZP, tb, (0, 0), RS_); f = spline(.0139, 28, .0009, True); sp = lambda t: f(t)
    part('op_torsen2_gear_l', gear6(C, t0, RS_, ZS, TB / RS_, .0106, .0338, .0017, .0020, sp, 6)); part('op_torsen2_gear_r', gear6(C, tr, RS_, ZS, -TB / RS_, -.0338, -.0106, .0017, .0020, sp, 6)); part('op_torsen2_pinions', *A_, *B_)
    part('op_torsen2_washers', *[ring(C + X * s * .0345, X, .0195, .0172, .0011, 'copper', 56, .0002) for s in (1, -1)], ring(C, X, .0172, .0147, .0206, 'steel_dark', 56, .0003))
def cone_unit():
    """ordinary bevel gears, but each side gear carries a cone that its own thrust presses into a seat in the case"""
    c = lathe([(-.0840, BORE), (-.0840, .0207), (-.0835, .0212), (-.0665, .0212), (-.0665, .0270), (-.0580, .0300), (-.0530, .0360), (-.0400, .0470), (-.0330, .0490), (.0285, .0490), (.0285, .0533), (.0470, .0533), (.0470, .0795), (.0478, .0803), (.0562, .0803), (.0570, .0795), (.0570, .0560), (.0555, .0540), (.0600, .0300), (.0665, .0270), (.0665, .0212), (.0835, .0212), (.0840, .0207), (.0840, BORE),
               (.0452, BORE), (.0452, .0263), (.0322, .0338), (.0300, .0346), (.0200, .0385), (0, .0412), (-.0200, .0385), (-.0300, .0346), (-.0322, .0338), (-.0452, .0263), (-.0452, BORE)], C, X, 112, 'cast_iron', closed=True)
    arc = lambda q: half_ring(.0500, q - 33, q + 33, 12) + half_ring(.0350, q + 30, q - 30, 12)
    T = [plate(arc(45 + 90 * k), .0200, C + X * .0610, Y, Z, bevel=0) for k in range(4)] + [plate(wo, .06, C + Z * s * .055, X, Y, bevel=.0005) for s in (1, -1)] + [cyl(C - Y * .07, C + Y * .07, RS + .0001, seg=28)]
    T += [cyl(C + yz(TAU * k / 10) * .0675 + X * .040, C + yz(TAU * k / 10) * .0675 + X * .060, .00505, seg=28) for k in range(10)]; part('op_cone_case', cut(c, T)); outof('op_cone_case', 'dr_spider_shaft_pin')
    for tag, s in (('l', 1), ('r', -1)):
        part(f'op_cone_gear_{tag}', bevel_gear(X * s, Y, 14, 10, .0041, .0135, .0323, .0225, 0, .0142, spline(.0139, 28, .0009, True)))
        part(f'op_cone_ring_{tag}', lathe([(.0326, .0162), (.0326, .0330), (.0332, .0329), (.0444, .0264), (.0448, .0258), (.0448, .0162)], C, X * s, 96, 'steel_dark', closed=True))
MS = os.environ.get('CAR_TURBO') == '1'          # the Mazdaspeed of 2004-05
if YEAR <= 2002 or MS: torsen2()
else: cone_unit()

# ================= Mazdaspeed 2004-05: three-armed roller joints at the differential, stronger shafts (2005 manual, figures 20 to 25)
def ms_shafts():
    q3 = [TAU * k / 3 for k in range(3)]; ri, rw, rc3 = .0350, .0160, .0208
    def lobe(t): q = abs((t * 3 / TAU + .5) % 1 - .5) * TAU / 3; return min(.0412, .0368 / max(.2, math.cos(TAU / 6 - q))) if q > .30 else .0412                         # outside: three rounds over the rollers, flats between them
    def track(t):
        q = abs((t * 3 / TAU + .5) % 1 - .5) * TAU / 3; s = math.sin(q); return min(ri, rw / s) if s > 1e-6 and rw / s < ri else ri
    def hollow(t): return max(.0215, track(t)) if abs((t * 3 / TAU + .5) % 1 - .5) * TAU / 3 < .95 else .0215
    cup = polar([(.1240, .0165), (.1240, .0290), (.1265, .0350), (.1290, .0362), (.1310, lobe), (.1800, lobe), (.1822, .0405), (.1900, .0405), (.1905, .0390), (.1935, .0390), (.1940, .0405), (.1970, .0405), (.1978, .0397), (.1978, hollow), (.1325, hollow), (.1325, .0165)], ci, X, 180, 'steel_dark', True, Y)
    part('op_ms_tripod_ring_l', cup, lathe([(.0372, 0), (.0372, .0140), (.0960, .0145), (.0975, .0176), (.1200, .0176), (.1215, .0210), (.1245, .0240), (.1322, .0240), (.1322, 0)], ci, X, 48, 'steel_dark'),
         polar([(.0092, .0118), (.0102, spline(.0137, 28, .0009)), (.0122, spline(.0137, 28, .0009)), (.0122, .0116), (.0142, .0116), (.0142, spline(.0137, 28, .0009)), (.0368, spline(.0137, 28, .0009)), (.0376, .0124)], ci, X, 168, 'steel_dark', u=Y))
    h = H; e1 = (Y - h * Y.dot(h)).normalized(); e2 = h.cross(e1); arm = [e1 * math.cos(q) + e2 * math.sin(q) for q in q3]; s27 = spline(.0131, 26, .0009, True)
    hub = polar([(-.0100, .0180), (-.0092, .0190), (.0092, .0190), (.0100, .0180), (.0100, s27), (-.0100, s27)], IC, h, 156, 'steel', True, Y); R_ = []
    for a in arm: R_ += [lathe([(.0168, .0105), (.0168, .0132), (.0178, .0148), (.0215, .0157), (.0255, .0157), (.0292, .0148), (.0302, .0132), (.0302, .0105)], IC, a, 40, 'steel_polished', closed=True)]
    part('op_ms_tripod_l', hub, *[cyl(IC + a * .0150, IC + a * .0306, .0078, 'steel', 28, bevel=.0006) for a in arm], *R_, *[cyl(IC + a * .0178 + (h * math.cos(TAU * k / 18) + a.cross(h) * math.sin(TAU * k / 18)) * .00915, IC + a * .0292 + (h * math.cos(TAU * k / 18) + a.cross(h) * math.sin(TAU * k / 18)) * .00915, .0012, 'steel_polished', 8) for a in arm for k in range(18)])
    part('op_ms_halfshaft_l', polar([(-.0165, .0105), (-.0155, s26), (.0150, s26), (.0160, .0122)], IC, H, 156, 'steel', u=Y), polar([(SL - .0160, .0122), (SL - .0150, s26), (SL + .0135, s26), (SL + .0145, .0105)], IC, H, 156, 'steel', u=Y),
         lathe([(.0155, 0), (.0155, .0118), (.0180, .0128), (.040, .0130), (.066, .0130), (.068, .0140), (.071, .0140), (.073, .0128), (.080, .0128), (.082, .0140), (.090, .0142), (SL - .098, .0142), (SL - .090, .0140), (SL - .088, .0128), (SL - .081, .0128), (SL - .079, .0140), (SL - .076, .0140), (SL - .070, .0130), (SL - .018, .0128), (SL - .0155, .0118), (SL - .0155, 0)], IC, H, 48, 'steel_dark'))
    outof('op_ms_halfshaft_l', 'dr_inner_snap_ring_l', 'dr_outer_snap_ring_l')
if MS: ms_shafts()
flush()
if MS:
    for k in ('op_ms_tripod_ring', 'op_ms_tripod', 'op_ms_halfshaft'): part(k + '_r', mirror(PARTS[k + '_l'], 'tmp_mirror'), raw=True)
    flush()
