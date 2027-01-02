# Second generation, 1999 to 2005. Run by cooling.py after the pieces of the 1996 car are built and before they are written: drops what changed and builds it anew.
# Sources: Mazda manuals 1999 (cooling, charging, air conditioning pages) and 2005, photos of used parts and of 1999 cars seen from above. Joints in JOINTS.md.
def drop(*ids):
    for k in ids: bpy.data.objects.remove(PARTS.pop(k))
drop('co_ac_pipe_condenser_drier', 'co_ac_pipe_discharge', 'co_ac_pipe_liquid', 'co_condenser', 'co_condenser_mounts', 'co_drier', 'co_drier_bracket', 'co_drier_core', 'co_tank', 'co_tank_cap', 'co_tank_coolant', 'co_tank_hose', 'co_shroud_l', 'co_shroud_r', 'co_fan_l', 'co_fan_r')
LATE = YEAR >= 2004; TURBO = bool(int(os.environ.get('CAR_TURBO', 0)))
M_ = 'black_plastic'; W_ = 'natural_plastic'

# ---------------------------------------------------------------- radiator: a rubber pin at each upper end, held by a black bracket on the cross panel
pz_ = ZT + .0375          # top of the tank, upright frame
_at[0] = TILT
part('co_rad_pins', *[o for s in (-1, 1) for o in (lathe([(-.006, 0), (-.006, .0120), (.001, .0110), (.0015, .0068), (.0220, .0068), (.0240, .0050), (.0240, 0)], (s * .300, RY, pz_), Z, 28, 'black_plastic_gloss'), )])
part('co_rad_grommets', *[lathe([(.0035, .0072), (.0035, .0155), (.0055, .0170), (.0085, .0170), (.0090, .0118), (.0115, .0118), (.0120, .0165), (.0165, .0160), (.0230, .0120), (.0245, .0080), (.0245, .0072)], (s * .300, RY, pz_), Z, 36, 'rubber', closed=True) for s in (-1, 1)])
_at[0] = None
for sd, s in (('l', 1), ('r', -1)):
    b = V((s * .300, -.487, .6275 + .0036)); top_ = TILT @ V((s * .300, RY, pz_ + .0102)); d_ = V((0, top_.y - b.y, top_.z - b.z)); n_ = TILT.to_3x3() @ V(Z); k_ = b + V((0, .024, 0)); k2_ = top_ - (TILT.to_3x3() @ V(Y)) * .024
    prof = [b + V((0, -.020, 0)), k_, k2_, top_ + (TILT.to_3x3() @ V(Y)) * .021]; o = []; w_ = .0225
    rows = [[p + V((x, 0, h)) for x, h in ((-w_, .0085), (-w_, .0008), (-w_ + .002, 0), (w_ - .002, 0), (w_, .0008), (w_, .0085))] for p in fillet_path(prof, .012, 5)]          # folded strip with raised edges
    o = sheet(rows, .0020, 'black_paint', 'br', 0); apply(o); mz_ = (k_ + k2_) / 2
    cut(o, [cyl(top_ - n_ * .010, top_ + n_ * .014, .0119, 'black_paint', 32), cyl(b - V((0, 0, .01)), b + V((0, 0, .012)), .0034, 'black_paint', 20), box(mz_, (.010, .010, .030), 'black_paint', 0)])
    part('co_rad_bracket_' + sd, o)
part('co_rad_bracket_bolts', *[bolt((s * .300, -.487, .6275 + .0047), Z, .006, .018, 'zinc') for s in (-1, 1)])

# ---------------------------------------------------------------- fans: square frame, deep ring behind it, four ladder arms, white wheel with five blades
def fan_nb(sd, cx, main, tw=None, nb=5):          # tw: list that collects the frame when both fans share one (turbo)
    cz = .424; hw, hh = .1640, .1620 if main else .1580; hw, hh = (hw, hh) if tw is None else (.1667, .1620); y0 = RY + CD / 2 + .0080; yr = y0 + .044; R = .1585 if main else .1560; ym = y0 + .056; cc = (cx, cz); n = 72; ang = [TAU * k / n for k in range(n)]
    def on(a, w, h, y, r=.020):
        c, s = C(a), S(a); m = min(w / max(1e-9, abs(c)), h / max(1e-9, abs(s))); x, z = m * c, m * s; ex, ez = abs(x) - w + r, abs(z) - h + r
        if ex > 0 and ez > 0: k = r / math.hypot(ex, ez) if math.hypot(ex, ez) > r else 1; x, z = math.copysign(w - r + ex * k, x), math.copysign(h - r + ez * k, z)
        return V((cx + x, y, cz + z))
    circ = lambda r, y: [V((cx + r * C(a), y, cz + r * S(a))) for a in ang]
    rows = [[on(a, hw, hh, y0) for a in ang], [on(a, hw, hh, y0 + .012) for a in ang], [on(a, hw - .0020, hh - .0020, y0 + .0150) for a in ang], circ(R + .0030, y0 + .0230), circ(R + .0030, yr - .001), circ(R + .0022, yr), circ(R, yr), circ(R, y0 + .0212), [on(a, hw - .0024, hh - .0024, y0 + .0130) for a in ang], [on(a, hw - .0024, hh - .0024, y0) for a in ang]]
    sh = loft(rows, M_, closed=True); hx, hz = (.262, ZB - .017) if sd == 'l' else (-.220, ZT + .019); cut(sh, cyl((hx, RY, hz), (hx, RY + .2, hz), .0245, M_, 32)); o = [sh]
    tg = lambda a: V((-S(a), 0, C(a))); rv = lambda a: V((C(a), 0, S(a)))
    for k, a in enumerate(math.radians(q) for q in ((50, 130, 226, 314) if tw is None else (38, 160, 278))):          # ladder arm: two edges, a web between them, five rungs
        r1 = R + .0040; ln_ = r1 - .046; mid = pol(cc, (.046 + r1) / 2, a, ym - .008); o += [boxes([(mid + tg(a) * t * .0085, (ln_, .0125, .0020), ry(a)) for t in (-1, 1)] + [(mid - V((0, .0055, 0)), (ln_, .0016, .0170), ry(a))] + [(pol(cc, .046 + ln_ * f, a, ym - .008), (.0018, .0120, .0165), ry(a)) for f in (.02, .22, .42, .62, .82, .99)], M_)]
        if tw is not None: continue
        up_ = a < math.pi; e = V((cx + math.copysign(.1150, C(a)), 0, cz + (hh + .0160 if up_ else -hh - .006))); q0 = pol(cc, r1 - .002, a, 0); d_ = e - q0; L_ = d_.length; f_ = d_.normalized(); s_ = f_.cross(V(Y)); m3 = Matrix((f_, V(Y), s_)).transposed()
        ft_ = [(q0 + f_ * L_ / 2 + V((0, y0 + .0230, 0)) + s_ * t * .0085, (L_, .0300, .0020), m3) for t in (-1, 1)] + [(q0 + f_ * L_ * g + V((0, y0 + .0230, 0)), (.0018, .0290, .0170), m3) for g in (.05, .5, .95)]
        if sd == 'l' and k == 3: o += [cut(box(c_, z_, M_, 0, rot=r_), cyl((hx, RY, hz), (hx, RY + .2, hz), .0245, M_, 32)) for c_, z_, r_ in ft_]          # recess for the lower hose
        else: o += [boxes(ft_, M_)]          # its foot runs on to the edge of the frame
        if up_: o.append(plate([(e.x + x, e.z + z) for x, z in rrect(.020, .024, .005)], .0040, (0, y0 + .0060, 0), X, Z, [(e.x, e.z, .0032)], M_, .0006)); o.append(box((e.x, y0 + .0110, e.z - .0105), (.020, .0100, .0025), M_, .0005)); o.append(bolt((e.x, y0 + .0080, e.z), Y, .006, .0078, 'zinc'))
        elif main: o.append(loft([[V((e.x + x * g, y0 + .0080 + y * g, z)) for x, y in rrect(.014, .012, .003, 3)] for z, g in ((cz - hh + .002, 1), (e.z - .004, 1), (e.z - .018, .30))], M_))          # pointed pin that drops into the bottom tank
        else: o += [box((e.x + t * .0070, y0 + .0080, e.z - .0050), (.0050, .014, .016), M_, .0008) for t in (-1, 1)] + [box((e.x, y0 + .0080, e.z + .0050), (.019, .014, .0040), M_, .0008)]          # fork
    o += [L(cc, [(ym - .015, .0400), (ym - .015, .0430), (ym + .001, .0430), (ym + .001, .0400)], M_, 56, True), L(cc, [(ym - .015, .0500), (ym - .015, .0525), (ym - .001, .0525), (ym - .001, .0500)], M_, 56, True), L(cc, [(ym - .015, .0425), (ym - .015, .0505), (ym - .0130, .0505), (ym - .0130, .0425)], M_, 56, True), boxes([(pol(cc, .0466, TAU * (g + .5) / 18, ym - .0075), (.0082, .0130, .0018), ry(TAU * (g + .5) / 18)) for g in range(18)], M_)]
    o += [boxes([(pol(cc, R + .0032, a_, y0 + .034), (.0022, .018, .0030), ry(a_)) for a_ in [TAU * (g + .5) / 24 for g in range(24)]], M_), label((cx + (hw - .034) * (1 if main else -1), y0 + .0155, cz + hh - .012), (-1, 0, 0), Z, .030, .010, 'label_white', 2)]
    def stick(x0, x1, rows=3):          # yellow sticker bent round the throat, x0 to x1, with its lines of print
        r_ = R + .0035; a0, a1 = (math.acos((x - cx) / r_) for x in (x0, x1)); band = lambda u0, u1, y_, y2, r2, m: thin(sheet([[pol(cc, r2, a0 + (a1 - a0) * (u0 + (u1 - u0) * i / 12), yy) for i in range(13)] for yy in (y_, y2)], 0, m, subdiv=0), .0002)
        w_ = .0150; y1_ = y0 + .0250; return [band(0, 1, y1_, y1_ + w_, r_, 'wire_Y')] + [band(.06, .94 - .12 * (k % 2), y1_ + w_ * (k + .62) / (rows + .6), y1_ + w_ * (k + .84) / (rows + .6), r_ + .0003, 'black_plastic') for k in range(rows)]
    if main:          # one sticker on the cars of 1999 and 2000, two from 2001 on (photos of four cars)
        for x0, x1 in (((.092, .132), (.143, .200)) if YEAR >= 2001 else ((.143, .205),)): o += stick(x0, x1)
    part('co_shroud_' + sd, *o) if tw is None else tw.extend(o); yf = ym - .032; hub = .0500; bl = []
    for k in range(nb):          # each blade narrow at the hub, broad and swept at the tip
        g = []
        for i in range(11):
            f = i / 10; r = hub - .0012 + (R - .0050 - hub) * f; tw = math.radians(36 - 15 * f); ch = (.044 + .048 * f ** 1.2) * min(1, 5.6 / nb) - (.012 * max(0, (f - .9) / .1) ** 2); a0 = TAU * k / nb + .20 + .16 * f * f
            g.append([pol(cc, r, a0 + t * ch * C(tw) / r, yf + t * ch * S(tw) * .74 + .005 * (1 - 4 * t * t)) for t in [j / 8 - .5 for j in range(9)]])
        bl.append(thin(sheet(g, 0, 'white_plastic', subdiv=1), .0023))
    bl.append(L(cc, [(yf - .0165, .0032), (yf - .0165, .0120), (yf - .0145, .0140), (yf - .0145, hub - .010), (yf - .0125, hub - .003), (yf - .0090, hub), (yf + .0135, hub), (yf + .0135, hub - .0024), (yf - .0085, hub - .0024), (yf - .0115, hub - .0048), (yf - .0123, hub - .011), (yf - .0123, .0085), (yf + .008, .0080), (yf + .008, .0032)], 'white_plastic', 64, True)); bl.append(boxes([(pol(cc, .0275, TAU * k / 10, yf - .0045), (.0380, .0160, .0016), ry(TAU * k / 10)) for k in range(10)], 'white_plastic'))
    part('co_fan_' + sd, *bl)
_at[0] = TILT
if TURBO:          # one frame for both fans, three bolts above, four forks below; seven blades on the right wheel (Mazda 2005, cooling system, Fig. 7 and 17)
    tw = []; fan_nb('l', .1665, True, tw); fan_nb('r', -.1665, False, tw, 7); y0 = RY + CD / 2 + .0080; zu_, zl_ = .424 + .1620, .424 - .1620
    for x_ in (-.2815, .0515, .2815): tw += [plate([(x_ + x, zu_ + .0110 + z) for x, z in rrect(.020, .034, .005)], .0040, (0, y0 + .0060, 0), X, Z, [(x_, zu_ + .0160, .0032)], M_, .0006), bolt((x_, y0 + .0080, zu_ + .0160), Y, .006, .0078, 'zinc')]
    for x_ in (-.2815, -.0515, .0515, .2815): tw += [box((x_ + t * .0070, y0 + .0080, zl_ - .0090), (.0050, .014, .018), M_, .0008) for t in (-1, 1)] + [box((x_, y0 + .0080, zl_ - .0005), (.019, .014, .0040), M_, .0008)]
    part('co_shroud_twin', *tw)
else: fan_nb('l', .1665, True); fan_nb('r', -.1665, False)

# ---------------------------------------------------------------- condenser with the drier fixed to its end on the car's right
def front_nb():
    z0, z1 = .262, .572; n = 34; pz = (z1 - z0) / n; hx = .305; A_ = 'cast_alu'; o = [boxes([((0, CY, z0 + pz * (k + .5)), (2 * hx, .0170, .0020)) for k in range(n)], A_), ribbon([((-hx + .012, CY - .0088, z0 + pz * (k + .5) + .0010), X, 2 * hx - .024, Z, pz - .0020, Y, .0176, .0018) for k in range(n - 1)], 'cast_iron')]          # the foil dull dark grey, 1.8 mm from wall to wall: .197 of the tubes' spacing (photo of a condenser of 1999)
    o += [lathe([(0, 0), (0, .0080), (.0018, .0100), (z1 - z0 + .0102, .0100), (z1 - z0 + .012, .0080), (z1 - z0 + .012, 0), (z1 - z0 + .0105, 0), (z1 - z0 + .0105, .0086), (.0015, .0086), (.0015, 0)], (s * hx, CY, z0 - .006), Z, 28, A_) for s in (-1, 1)] + [box((0, CY + t * .0085, z), (2 * hx - .016, .0018, .0085), A_, .0006) for z in (z0 - .0030, z1 + .0030) for t in (-1, 1)] + [box((0, CY, z), (2 * hx - .016, .018, .0016), A_, .0005) for z in (z0 - .001, z1 + .001)]
    o += [join([box((s * (hx + .0135), CY + .004, z), (.012, .0025, .026), A_, .0006), plate([(s * (hx + .026) + x, z + y) for x, y in rrect(.024, .034, .005)], .0025, (0, CY + .004, 0), X, Z, [(s * (hx + .026), z, .0072)], A_, .0006)]) for s, z in ((-1, .440), (1, .522))]          # ears
    o += [join([box((s * (hx - .004), CY, z), (.030, .022, .0022), A_, .0006), box((s * (hx - .004), CY + .0100, z + q * .008), (.026, .0022, .018), A_, .0006)]) for s in (-1, 1) for z, q in ((z0 - .0075, 1), (z1 + .0075, -1))]
    pb = fillet_path([V((-.158, CY - .0125, .2495)), V((.329, CY - .0125, .2495)), V((.329, CY - .0060, .3060)), V((hx + .006, CY, .3060))], .012, 7); o += [tube(pb, .0062, 'mach_alu', 18, wall=.0010), cyl(V((hx + .007, CY, .3060)), V((hx + .012, CY, .3060)), .0085, 'mach_alu', 20), box((-.060, CY - .0125, .2560), (.012, .012, .012), A_, .001), box((.180, CY - .0125, .2560), (.012, .012, .012), A_, .001)]          # inlet pipe along the lower edge to the end on the left
    part('co_condenser', *o); br = []
    for s, z in ((-1, .440), (1, .522)): c = V((s * (hx + .026), CY + .004, z)); br += [lathe([(-.0060, .0040), (-.0060, .0110), (-.0020, .0110), (-.0018, .0071), (.0018, .0071), (.0020, .0110), (.0060, .0110), (.0060, .0040)], c, Y, 28, 'rubber', closed=True), bolt(c - V((0, .0062, 0)), (0, -1, 0), .006, .020, 'zinc')]
    br += [lathe([(0, 0), (0, .0100), (-.005, .0125), (-.012, .0110), (-.013, .0060), (-.020, .0045), (-.020, 0)][::-1], (s * (hx - .004), CY, z0 - .0087), Z, 28, 'rubber') for s in (-1, 1)]; part('co_condenser_mounts', *br)
    d = V((-.272, CY - .0440, .285)); part('co_drier', lathe([(0, 0), (0, .020), (.003, .0262), (.008, .0290), (.100, .0290), (.1012, .0298), (.1045, .0298), (.1057, .0290), (.190, .0290), (.196, .0262), (.199, .0190), (.199, .0092), (.214, .0092), (.214, 0), (.2115, 0), (.2115, .0066), (.1965, .0070), (.1960, .0180), (.1935, .0242), (.1890, .0270), (.0085, .0270), (.0048, .0246), (.0022, .0192), (.0022, 0)], d, Z, 56, A_), cyl(d + V((0, 0, -.0070)), d + V((0, 0, .001)), .0062, 'zinc', 6), box(d + V((-.0215, .0300, .062)), (.0190, .0230, .022), 'mach_alu', .0015), bolt(d + V((-.0215, .0180, .062)), (0, -1, 0), .006, .024, 'zinc'))
    part('co_drier_bracket', ring(d + V((0, 0, .118)), Z, .0316, .0299, .020, A_, 48, .0004), box(d + V((-.0320, .0200, .118)), (.0030, .0420, .020), A_, .0008), box(d + V((-.0400, .0100, .118)), (.0140, .0030, .020), A_, .0006), bolt(d + V((-.0400, .0080, .118)), (0, -1, 0), .006, .012, 'zinc'))
    part('co_drier_core', cyl(d + V((0, 0, .030)), d + V((0, 0, .155)), .0262, 'white_plastic', 36, bevel=.003), tube([d + V((.004, 0, .010)), d + V((.004, 0, .200))], .0050, 'mach_alu', 14, wall=.001)); return d + V((0, 0, .214))
t = front_nb(); _at[0] = None; JD = V((-.085, -.250, .254)); e = TILT @ V((-.158, CY - .0125, .2495)); dx_ = V((1, 0, 0))
part('co_ac_pipe_discharge', fitting(JD + V((.018, 0, 0)), (-1, 0, 0), .0062), tube(fillet_path([JD + V((.016, 0, 0)), JD + V((-.060, 0, 0)), (-.200, -.274, .254), (-.3365, -.274, .250), T(-.3365, -.452, .222), T(-.3365, CY - .0125, .2495), e + V((.006, 0, 0))], .012, 7), .0062, 'mach_alu', 16, wall=.0010), fitting(e - V((.010, 0, 0)), X, .0062))
nt = TILT.to_3x3() @ V(Z); t = TILT @ t; g_ = T(-.3400, CY - .0440, .553); lq = [t - nt * .004, t + nt * .040, g_, T(-.3400, -.505, .564), T(-.3400, -.400, .564), (-.339, -.330, .582), (-.3335, -.262, .5635), (-.3335, -.050, .5635), (-.337, .012, .5315), (-.337, .150, .5315), (-.337, .203, .5355), (-.3365, .213, .600), (-.330, .300, .690), (-.262, FIREWALL_Y - .065, .690), (-.245, FIREWALL_Y - .035, .690), (-.245, FIREWALL_Y + .051, .690)]
part('co_ac_pipe_liquid', fitting(t + nt * .002, nt, .0045), tube(fillet_path(lq, .016, 7), .0048, 'mach_alu', 14, wall=.0010), box((-.3395, -.368, .5860), (.018, .024, .018), 'mach_alu', .0015), service_port((-.3375, -.312, .5772), (-.1, 0, 1), .0055, 'lens_red'), box((-.3375, -.312, .5772), (.013, .018, .013), 'mach_alu', .001))

# ---------------------------------------------------------------- white overflow bottle on the wheel house at the right front, cap at its outer rear corner
def bottle_nb():
    P_ = lambda f, g, h, k, yf, yr: [(f, yf), (g, yf), (h, yr), (k, yr)]          # corners: front outer, front inner, rear inner, rear outer
    S_ = [(.5720, P_(-.528, -.446, -.446, -.470, -.206, -.118)), (.5760, P_(-.534, -.441, -.441, -.474, -.212, -.112)), (.5900, P_(-.542, -.440, -.440, -.478, -.215, -.074)), (.6200, P_(-.558, -.440, -.440, -.489, -.216, -.059)), (.6500, P_(-.584, -.440, -.440, -.510, -.216, -.055)), (.6700, P_(-.598, -.440, -.440, -.532, -.216, -.052)), (.6880, P_(-.606, -.440, -.440, -.556, -.216, -.052)), (.6960, P_(-.604, -.443, -.443, -.556, -.213, -.055)), (.7000, P_(-.592, -.456, -.456, -.548, -.200, -.062))]
    mid = lambda q: [sum(p[k] for p in q) / 4 for k in (0, 1)]
    def rg(q, g=0, r=.026): m = mid(q); return round_poly([(x + math.copysign(g, m[0] - x), y + math.copysign(g, m[1] - y)) for x, y in q], r, 6)
    top = .700; cx, cy = -.5640, -.0790; vd = loft([[V((x, y, z)) for x, y in rg(q, .0022, .0240)] for z, q in ((S_[0][0] + .0022, S_[1][1]), *S_[1:-1], (S_[-1][0] - .0022, S_[-1][1]))], W_); bt = loft([[V((x, y, z)) for x, y in rg(q)] for z, q in S_], W_)
    cut(bt, [vd, cyl((cx, cy, top - .03), (cx, cy, top + .01), .0150, W_, 32)]); o = [bt, lathe([(-.012, .0150), (-.012, .0176), (.0060, .0176), (.0060, .0150)], (cx, cy, top), Z, 40, W_, closed=True)]
    o += [tube(smooth_path([(cx, cy - .018, top - .004), (-.572, -.130, top - .003), (-.574, -.196, top - .006), (-.568, -.2125, top - .024), (-.548, -.2130, .640), (-.520, -.2120, .600)], 6), .0062, W_, 14)]          # moulded channel for the hose, from the cap over the edge and down the front
    for c, d in ((V((-.560, -.058, .6965)), V((0, 1, 0))), (V((-.434, -.196, .640)), V((1, 0, 0)))):          # two tabs for the bolts
        u = d; v = V(Z).cross(u); o.append(plate(round_poly([(-.014, -.013), (.016, -.011), (.016, .011), (-.014, .013)], .005, 4), .0040, c + u * .008, u, v, [(.006, 0, .0036)], W_, .0008)); o.append(bolt(c + u * .014 + V((0, 0, .0022)), Z, .006, .016, 'zinc'))
    o += [text('FULL', (-.500, -.2163, .664), .0085, X, Z, .0003, 'black_plastic'), text('LOW', (-.500, -.2163, .606), .0085, X, Z, .0003, 'black_plastic'), boxes([((-.478, -.2162, z), (.012, .0006, .0012)) for z in (.668, .610)], 'black_plastic'), box((-.505, -.120, top + .0003), (.050, .034, .0009), W_, .0004)]
    part('co_tank', *o); part('co_tank_coolant', loft([[V((x, y, z + (.0024 if i == 0 else 0))) for x, y in rg(q, .0032, .0235)] for i, (z, q) in enumerate(S_[:5])], 'fluid_coolant'))
    c = V((cx, cy, top)); part('co_tank_cap', lathe([(.0066, 0), (.0066, .0178), (-.004, .0180), (-.004, .0205), (.0105, .0205), (.0125, .0195), (.0130, .0150), (.0160, .0135), (.0165, 0)], c, Z, 48, 'white_plastic'), boxes([(c + V((.0207 * C(a), .0207 * S(a), .0035)), (.0014, .0022, .0125), rotm('Z', math.degrees(a))) for a in [TAU * k / 24 for k in range(24)]], 'white_plastic'), box(c + V((0, 0, .0163)), (.024, .0045, .0035), 'white_plastic', .001))
    s0_ = TILT @ (CAP_SPIGOT + V((.012, 0, 0))); in_ = V((-.4620, -.185, .5745)); p = [s0_, TILT @ (CAP_SPIGOT + V((-.020, 0, .001))), (-.060, -.4135, .6600), (-.120, -.4080, .6588), (-.210, -.4060, .6588), (-.255, -.3960, .6620), (-.284, -.3720, .6590), (-.312, -.3660, .6480), (-.345, -.3660, .6280), (-.392, -.350, .598), (-.436, -.285, .566), (-.460, -.225, .545), in_ - V((0, 0, .016)), in_ + V((0, 0, .010))]          # along the tank to the bracket, then beside the frame rail back to the bottle (photos ae99d_066, b99_020)
    part('co_tank_hose', rhose(p, .0062, clamp=False, wall=.0015, seg=14), ring(TILT @ (CAP_SPIGOT + V((.003, 0, 0))), X, .0074, .0060, .005, 'zinc', 20, .0005), tube([in_ + V((0, 0, .004)), in_ - V((0, 0, .010))], .0046, W_, 14, wall=.001))
bottle_nb()

# ---------------------------------------------------------------- 2001-05: other bracket of the compressor, four bolts across the engine; 2004-05 with it a scroll compressor
def ac_late():
    c = AC; yb = PS_BELT_Y; H0, H1, H2, H3 = yb + .0125, -.012, .052, .086; bx = .1035; alu = YEAR >= 2004; mt = 'cast_alu' if alu else 'black_paint'; zu, zl = c[1] + .0610, c[1] - .0600; ys = (H1 + .010, H2 - .008); xe = c[0] - .0300; R_ = .0570
    yq = ys[0] + (.018 if globals().get('FEET') else -.012); xf = .1245 if globals().get('FEET') else 0          # room for the sensor at the crank pulley
    posts = [(y, z) for y in ys for z in (zu, zl)]; F_ = globals().get('FEET', 0); blk = [(.046 + F_, c[1] + .048), (.046 + F_, c[1] + .006), (.100 + F_, c[1] + .012), (.100 + F_, c[1] + .046)]
    out = round_poly([(ys[0] - .012, zl - .010), (ys[0] - .012, c[1] - .0170), (.0370 + F_, c[1] - .0170), (.0370 + F_, c[1] + .0470), (yq, c[1] + .0470), (yq, zu + .010), (.066, zu + .010), (.112 + F_, c[1] + .058), (.112 + F_, c[1] - .004), (.074, zl - .010)], [.008, .005, .006, .006, .005, .008, .008, .008, .008, .008], 5)          # open in front for the oil pump and the sensor at the crankshaft
    lim = lambda dz: c[0] - math.sqrt(max(0, R_ ** 2 - dz ** 2)) if abs(dz) < R_ else 9          # how far a rib may reach towards the round body
    def rib_y(y, z0, z1, t, x0=bx + .003):          # upright rib, hollowed to the shape of the compressor
        zs = [z0 + (z1 - z0) * k / 20 for k in range(21)]; return plate([(x0, z0), (x0, z1)] + [(min(xe - .004, lim(z - c[1])), z) for z in zs[::-1]], t, (0, y, 0), X, Z, (), mt, .0008)
    def rib_z(z, y0, y1, t): x1 = min(xe - .006, lim(z - c[1])); return box(((bx + .003 + x1) / 2, (y0 + y1) / 2, z), (x1 - bx - .003, y1 - y0, t), mt, .0012)
    pl = plate(out, .0070, (bx + .0035, 0, 0), Y, Z, [(y, z, .0054) for y, z in blk] + ([] if alu else [[(y_, z_) for y_, z_ in round_poly([(.010, zl + .008), (.034, zl + .008), (.034, zl + .019), (.010, zl + .019)], .005, 4)]]), mt, .0010)
    o = [pl] + [rib_y(ys[0], zl + .004, zu - .004, .0060, max(.1195, xf)), rib_y(ys[1], zl + .004, zu - .004, .0055, *([.1195] if F_ else []))] + [rib_y(.0745 if alu else .0730, c[1] - .040, zu, .0050)] + [rib_z(z, .038 + F_ if z > c[1] else .038, .108 if z > c[1] else .072, .0050) for z in (c[1] + .028, c[1] - .024)] + [rib_z(zu, max(yq, ys[0]), .070, .0055), rib_z(zl, ys[0], .070, .0055)] + ([box(((xf + min(xe - .006, lim(zu - c[1]))) / 2, (ys[0] + yq + .004) / 2, zu), (min(xe - .006, lim(zu - c[1])) - xf, yq + .004 - ys[0], .0055), mt, .0012)] if xf else [])
    o += [cut(box(((x0_ + xe) / 2, y, z), (xe - x0_, .0200, .0200), mt, .0022), cyl((xe - .026, y, z), (xe + .01, y, z), .0040, mt, 20)) for y, z in posts for x0_ in (xf if xf and y == ys[0] and z == zu else bx + .002,)] + [lathe([(.004, .0056), (.004, .0125), (.0100, .0118), (.0100, .0056)], (bx, y, z), X, 32, mt, closed=True) for y, z in blk]
    drop('co_ac_bracket', 'co_ac_mount_bolts'); part('co_ac_bracket', *o, *[bolt((bx + .0100, y, z), X, .010, .027) for y, z in blk]); xh = c[0] + .0340; part('co_ac_mount_bolts', *[bolt((xh + .0002, y, z), X, .008, xh - xe + .020) for y, z in posts])
    foot = lambda y, z, m_: join([cut(cyl((xe + .0002, y, z), (xh, y, z), .0095, m_, 28, bevel=.0010), cyl((xe - .01, y, z), (xh + .01, y, z), .0045, m_, 20)), bar(V((c[0], y, z + math.copysign(.0060, c[1] - z))), V((c[0], y, c[1] + math.copysign(.0505, z - c[1]))), .0150, .044, X, m_)])
    if not alu: return
    # ---- scroll compressor: two spirals, one stands still, the other moves in a small circle without turning
    drop('co_ac_head_front', 'co_ac_seal', 'co_ac_cylinder', 'co_ac_rotor', 'co_ac_vane_1', 'co_ac_vane_2', 'co_ac_roller_bearings', 'co_ac_head_rear', 'co_ac_valve', 'co_ac_bolts'); B_ = 'black_paint'; TB = [math.radians(q) for q in (52, 128, 200, 270, 340)]
    lz = lambda y0, y1, h=.0032: [lug(pol(c, .0545, a, y0), pol(c, .0545, a, y1), .0082, h, B_) for a in TB]; YM = H1 + .004
    part('co_ac_head_front', L(c, [(yb - .006, .0100), (yb - .006, .0171), (H0 - .0004, .0171), (H0, .0400), (H0 + .003, .0460), (YM - .010, .0560), (YM - .0002, .0575), (YM - .0002, .0480), (YM - .006, .0470), (YM - .008, .0215), (YM - .013, .0180), (H0, .0180), (H0, .0100)], B_, 72, True), *lz(YM - .012, YM - .0002), *[bar(pol(c, .024, a, H0 + .004), pol(c, .0530, a, YM - .006), .0060, .0060, Y, B_, .001) for a in [TAU * (k + .5) / 7 for k in range(7)]], foot(ys[0] - .0002, zu, B_), foot(ys[0] - .0002, zl, B_))
    part('co_ac_seal', L(c, [(H0 + .0010, .0079), (H0 + .0010, .0178), (H0 + .0055, .0178), (H0 + .0055, .0150), (H0 + .0028, .0140), (H0 + .0040, .0079)], 'rubber', 36, True))
    part('co_ac_case', L(c, [(YM, .0480), (YM, .0575), (YM + .004, .0585), (H2 - .006, .0585), (H2 - .0002, .0575), (H2 - .0002, .0505), (YM + .014, .0505), (YM + .012, .0480)], B_, 80, True), *lz(YM, H2 - .0002), foot(ys[1], zu, B_), foot(ys[1], zl, B_))
    pit = .0170; a_ = pit / TAU; t_ = .0042; ro = pit / 2 - t_ - .0001; e_ = math.radians(40)
    def wrap(rot_, dx, dz, y0, y1, m_, f1):
        q = lambda f, g: (a_ * (C(f) + (f + g) * S(f)), a_ * (S(f) - (f + g) * C(f))); fs = [2.6 + (f1 - 2.6) * k / 110 for k in range(111)]; g = t_ / 2 / a_; w_ = [q(f, g) for f in fs] + [q(f, -g) for f in fs[::-1]]
        cr, sr = C(rot_), S(rot_); w_ = [(c[0] + dx + x * cr - z * sr, c[1] + dz + x * sr + z * cr) for x, z in w_]; return plate(w_, y1 - y0, (0, (y0 + y1) / 2, 0), X, Z, (), m_, .0003)
    yf = H2 - .0050; yo = YM + .0170; ox, oz = ro * C(e_), ro * S(e_); co = (c[0] + ox, c[1] + oz)
    part('co_ac_scroll_fixed', L(c, [(yf, .0040), (yf, .0500), (yf + .0075, .0500), (yf + .0075, .0040)], 'mach_alu', 72, True), wrap(0, 0, 0, yo + .0072, yf + .001, 'mach_alu', 15.2))
    part('co_ac_scroll_orbit', L(co, [(yo, 0), (yo, .0445), (yo + .0070, .0445), (yo + .0070, 0)], 'mach_alu', 72), wrap(math.pi, ox, oz, yo + .006, yf - .0003, 'mach_alu', 14.6), L(co, [(yo - .0110, .0115), (yo - .0110, .0150), (yo + .001, .0150), (yo + .001, .0115)], 'mach_alu', 40, True))
    ya = yb - .0098; part('co_ac_shaft', L(c, [(ya - .0085, 0), (ya - .0085, .0038), (ya - .0020, .0038), (ya - .0018, .0057), (H0 + .004, .0077), (YM - .0140, .0077), (YM - .0140, .0170), (yo - .0140, .0170), (yo - .0140, 0)], 'steel', 32), L(co, [(yo - .0150, 0), (yo - .0150, .0090), (yo - .0010, .0090), (yo - .0010, 0)], 'steel', 28), extr([(co[0] + (.0170 + .0170 * abs(C(q))) * C(q + e_ + math.pi) * 1.0, co[1] + (.0170 + .0170 * abs(C(q))) * S(q + e_ + math.pi)) for q in [-1.45 + 2.9 * k / 24 for k in range(25)]], yo - .0140, yo - .0118, 'steel', (), .0004))
    part('co_ac_shaft_bearings', L(c, [(YM - .0135, .0172), (YM - .0135, .0178), (YM - .0085, .0178), (YM - .0085, .0172)], 'steel_polished', 40, True), L(co, [(yo - .0105, .0094), (yo - .0105, .0114), (yo - .0015, .0114), (yo - .0015, .0094)], 'steel_polished', 36, True))
    rd = [box(pol(c, .0110, 1.2, yf + .0079), (.030, .0004, .009), 'steel_polished', 0, rot=ry(1.2)), box(pol(c, .0130, 1.2, yf + .0095), (.026, .0014, .010), 'steel', .0004, rot=ry(1.2)), bolt(pol(c, .0230, 1.2, yf + .0102), Y, .004, .008, 'zinc')]; part('co_ac_valve', *rd); top = c[1] + .052
    part('co_ac_head_rear', L(c, [(H2, .0500), (H2, .0575), (H2 + .010, .0565), (H3 - .010, .0530), (H3 - .003, .0480), (H3, .0400), (H3, 0), (H3 - .0040, 0), (H3 - .0040, .0385), (H3 - .012, .0480), (H2 + .010, .0500)], B_, 72, True), *lz(H2, H2 + .016), box((c[0] + .004, H2 + .016, top - .004), (.054, .030, .020), B_, .003), *[cyl((c[0] + x, H2 + .016, top + .004), (c[0] + x, H2 + .016, top + .0065), .0105, 'mach_alu', 24) for x in (-.010, .016)], cyl((c[0] - .030, H3 - .004, c[1] + .010), (c[0] - .008, H3 - .001, c[1] + .010), .0075, B_, 24, bevel=.002), label((c[0] + .004, H3 + .0002, c[1] - .012), (-1, 0, 0), Z, .034, .022, 'label_white', 4))
    part('co_ac_bolts', *[bolt(pol(c, .0545, a, H2 + .016), Y, .006, .075, 'steel_dark', False) for a in TB])
if YEAR >= 2001:
    _at[0] = Matrix.Translation((0, EY, 0)); ac_late(); _at[0] = None
