"""The cabin of the second generation, 1999-2005; run inside cabin.py for YEAR >= 1999, after everything of the first one is defined and before anything is built.
   Dashboard: thirteen photos of stock dashboards (eight of one taken out, five in cars) solved together for their cameras and 26 common points; the fixing windows at the ends and the steering wheel give the scale.
   Points meet within 3 to 6 mm. Panels, cluster, radio and console: single photos of the loose parts, straightened with known sizes (radio front 188 mm wide)."""
# --- upper dash: rows (y, z) from the windscreen to the lower edge, every .05 of b; the same on both sides
import os as _os
TURBO = bool(_os.environ.get('CAR_TURBO')); SILVER = YEAR >= 2004                     # silver centre from 2004; the Mazdaspeed has a woven pattern on its frame instead
SV, INK = ('wheel_silver', 'black_paint') if SILVER else ('black_plastic', 'gauge_mark'); FR_ = 'steel_dark' if TURBO else SV
def weave(at, inside, a0, b0, a1, b1, face, p=.0017, l=.0023, w=.00062, mt='zinc'):
    """Basket pattern: short strokes, each square to its neighbours. at(a, b) -> point on the surface, inside(a, b) -> bool, face: direction it is seen from."""
    vs, fs = [], []; na, nb_ = int((a1 - a0) / p), int((b1 - b0) / p)
    for i in range(na + 1):
        for j in range(nb_ + 1):
            a, b = a0 + i * p, b0 + j * p; k = 1 if (i + j) % 2 else -1; h = l / 2 * math.sqrt(.5); u = w / 2 * math.sqrt(.5); q = [(a - h + u * k, b - k * h - u), (a + h + u * k, b + k * h - u), (a + h - u * k, b + k * h + u), (a - h - u * k, b - k * h + u)]
            if not all(inside(x, y) for x, y in q): continue
            P = [at(x, y) for x, y in q]; n = (P[1] - P[0]).cross(P[2] - P[1]); P = P if n.dot(face) > 0 else P[::-1]; fs.append(tuple(range(len(vs), len(vs) + 4))); vs += P
    return new('wv', vs, fs, mt)
def face_out(o):
    """Turns the skin of a closed piece outwards by the sign of its volume."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(g.verts[0].co.dot(g.verts[i].co.cross(g.verts[i + 1].co)) for g in bm.faces for i in range(1, len(g.verts) - 1)) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); return o
def in_poly(P, a, b): return sum((p[1] > b) != (q[1] > b) and a < (q[0] - p[0]) * (b - p[1]) / (q[1] - p[1]) + p[0] for p, q in zip(P, [*P[1:], P[0]])) % 2 == 1
def rim_dist(P):
    A = np.array([p[:2] for p in P], float); B = np.roll(A, -1, 0); D = B - A; L2 = (D * D).sum(1) + 1e-18
    def f(a, b): q = np.array((a, b)); t = np.clip(((q - A) * D).sum(1) / L2, 0, 1); return float(np.sqrt(((A + D * t[:, None] - q) ** 2).sum(1)).min())
    return f
def vring(F):                                                      # silver ring that lies on the collar of a round vent
    r = .0355; return [F.lathe([(.0006, r + .0004), (.0020, r + .0004), (.0040, r - .0010), (.0047, r - .0032), (.0037, r - .0060), (.0016, r - .0074), (.0006, r - .0066), (.0028, r - .0056), (.0037, r - .0032), (.0030, r - .0014), (.0010, r - .0003)], material='wheel_silver', closed=True, seg=64)] if SILVER else []
YF = lambda x: .528 + .235 * (abs(x) / .66) ** 1.9
PADN = [
    (.000, [(.529, .8430), (.531, .8535), (.583, .8640), (.670, .8710), (.760, .8700), (.835, .8590), (.888, .8385), (.924, .8080), (.9405, .7700), (.9400, .7225)]),
    (.110, [(.536, .8420), (.538, .8525), (.587, .8630), (.672, .8705), (.759, .8690), (.833, .8570), (.885, .8350), (.918, .8030), (.9330, .7650), (.9375, .7225)]),
    (.195, [(.552, .8390), (.554, .8495), (.597, .8595), (.682, .8670), (.759, .8635), (.822, .8470), (.866, .8185), (.888, .7850), (.8970, .7550), (.9100, .7215)]),
    (.350, [(.599, .8310), (.601, .8415), (.624, .8525), (.698, .8610), (.765, .8570), (.825, .8405), (.866, .8120), (.888, .7800), (.8980, .7520), (.9120, .7215)]),
    (.500, [(.668, .8180), (.670, .8280), (.690, .8380), (.735, .8455), (.785, .8420), (.832, .8275), (.867, .8030), (.8875, .7750), (.8980, .7500), (.9125, .7210)]),
    (.575, [(.709, .8080), (.711, .8180), (.732, .8275), (.770, .8315), (.812, .8275), (.845, .8165), (.868, .7995), (.8830, .7760), (.8960, .7490), (.9105, .7195)]),
    (.606, [(.727, .8040), (.729, .8140), (.748, .8215), (.783, .8260), (.818, .8230), (.847, .8130), (.868, .7965), (.8820, .7730), (.8940, .7470), (.9080, .7185)])]
PEND = [(.757, .7900), (.759, .7970), (.770, .7980), (.784, .7920), (.800, .7840), (.823, .7780), (.850, .7700), (.873, .7570), (.891, .7400), (.9035, .7175)]      # its rim at the ends, x .6325
XE = .6325
_PT = [[-x] + [v for p in P for v in p] for x, P in PADN[:0:-1]] + [[x] + [v for p in P for v in p] for x, P in PADN]
_prow = {}
def prow(x):
    k = round(x, 5)
    if k not in _prow:
        a = min(abs(x), XE); q = table(_PT, min(a, .606)); R = [(q[2 * i], q[2 * i + 1]) for i in range(10)]
        if a > .606: w = math.sqrt(max(0, 1 - ((a - .606) / (XE - .606)) ** 2)); R = [(lerp(e[0], p[0], w), lerp(e[1], p[1], w)) for e, p in zip(PEND, R)]
        _prow[k] = R
    return _prow[k]
SWELL = (.346, .0085)                                             # the pad rises a little towards the hood over the dials
def pad_at(x, b):
    y, z = cr(prow(x), b / .05); h = SWELL[1] * math.exp(-((x - SWELL[0]) / .115) ** 2) * ss((b - .06) / .10) * (1 - ss((b - .28) / .08)); return x, y, z + h
RIM = [(.520, .447), (.5185, .33), (.514, .270), (.498, .222), (.470, .182), (.434, .1625), (.400, .1555), (.346, .1530), (.300, .1565), (.258, .1715), (.225, .197), (.198, .230), (.180, .275), (.1705, .33), (.1665, .39), (.1655, .447)]      # opening of the pad over the dials, on that surface
# --- lower dash: rows from the lower edge of the pad down and forward
LOWN = [(.9075, .7205), (.9280, .7060), (.9350, .6810), (.9320, .6550), (.9190, .6240), (.8940, .5860), (.8640, .5530), (.8180, .5120), (.7660, .4810), (.7200, .4640)]
def low_at(x, b):
    y, z = cr(LOWN, b / .05); a = abs(x); y -= .010 * (1 - math.sqrt(max(0, 1 - (max(0, a - .6225) / .0105) ** 2))) if a > .6225 else 0; return x, y, z
# --- everything below needs Blender
B_, G_ = 'black_plastic', 'black_plastic_gloss'
C = Frame((.346, .8400, .7990), 20)                               # instrument cluster: middle between the big dials, in the plane of its front plate
N = Frame((0, .9720, .5705), 10)                                  # centre panel; b = 0 at the lower edge of its opening, 188 x 174 mm
VENT = {'l': ((.5725, .8813, .7804), 13.3), 'r': ((-.5725, .8813, .7804), 13.3), 'cl': ((.0599, .9165, .8183), 38.8), 'cr': ((-.0599, .9165, .8183), 38.8)}
def VF(k): return Frame(*VENT[k])
HZ = Frame((0, .9372, .7932), 34.5)                                # hazard switch between and below the middle vents
def vent_f(sx): return VF('l' if sx > 0 else 'r')
def skin_nb():
    """The pad with a round dish at every vent: there it follows the vent's own plane."""
    D = [(VF(k), .0405, .0480, (.0840 if k in 'lr' else .0880)) for k in VENT] + [(HZ, .0215, .0240, .0340)]
    def pos(x, b):
        p = V(pad_at(x, b))
        for F, r0, r1, r2 in D:
            q = p - F.at; a, c, d = q.dot(F.u), q.dot(F.v), q.dot(F.w); r = math.hypot(a, c)
            if r < r2: p = p + F.w * (1 - ss((abs(d) - .045) / .030)) * ((.0012 - (.0075 if r0 > .03 else .0030) * (1 - ss((r - r0 + .003) / (r1 - r0 + .003))) - d) * (1 - ss((r - r1) / (r2 - r1))))
        return p
    def f(x, b, d=0):
        if not d: return pos(x, b)
        e = .0016; n = (pos(x + e, b) - pos(x - e, b)).cross(pos(x, b + e) - pos(x, b - e)).normalized(); return pos(x, b) + n * d
    return f
S = skin_nb()
def Lpos(x, b): return V(low_at(x, b))
def L(x, b, d=0):
    if not d: return Lpos(x, b)
    e = .0012; n = (Lpos(x + e, b) - Lpos(x - e, b)).cross(Lpos(x, b + e) - Lpos(x, b - e)).normalized(); return Lpos(x, b) + n * d
HWN = [(-.0375, .0950), (-.0300, .0972), (-.0030, .1006), (.0550, .1034), (.1330, .1066), (.1520, .1066), (.1655, .1046), (.1750, .1000), (.1815, .0920), (.1866, .0760), (.1893, .0500), (.1905, .0250), (.1909, 0)]
def frame_outline(e=0):
    """Outline of the centre panel's frame in N, counterclockwise from the lower right; e = grow (not at the foot)."""
    R_ = ssec([(w, b) for b, w in HWN], 3); o = []
    for k, (a, b) in enumerate(R_): (a0, b0), (a1, b1) = R_[max(k - 1, 0)], R_[min(k + 1, len(R_) - 1)]; h = math.hypot(a1 - a0, b1 - b0); o.append((a + (b1 - b0) / h * e, b + (-(a1 - a0) / h * e if b > .10 else 0)) if k < len(R_) - 1 else (0, b + e))
    return o + [(-a, b) for a, b in o[-2::-1]]
BAG = [(-.1800, .300), (-.1855, .250), (-.2020, .205), (-.2230, .184), (-.2800, .1735), (-.3600, .1680), (-.4400, .1660), (-.4830, .1760), (-.5030, .2050), (-.5110, .2500), (-.5120, .3150), (-.5050, .3600), (-.4830, .3840), (-.3500, .3890), (-.2120, .3910), (-.1920, .3730), (-.1820, .3400)]
def ccw(P): return P if sum(a * d - b * c for (a, b), (c, d) in zip(P, [*P[1:], P[0]])) > 0 else P[::-1]
def bag_ol(e=0): return offp(ccw([tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in BAG], 5, True)]), e)
DM = [(.571, .172), (.583, .1700), (.597, .1800), (.6085, .2050), (.6165, .2350), (.6180, .2600), (.6100, .2690), (.5930, .2640), (.5780, .2480), (.5670, .2230), (.5630, .1950), (.5645, .1790)]      # side window nozzle on the pad (x, b), left side
def dem_ol(sx, e=0): P = [(sx * p[0], p[1]) for p in smooth_path([(a, b, 0) for a, b in DM], 3, True)]; return offp(ccw(P), e)
def slot_at(x): return .100                                       # line of the defroster slots, as b
def slab_on(f, ol, th, d=0, holes=(), da=.012, db=.010, c=.0008, material=B_, more=()): return bent(ol, list(holes), f, th, d, da, db, c, more, material)
# front edge drawn forward to the flange and the rubber under the glass (photos of the loose dash: the strip before the slots and nozzles is wide out to the ends); inside the foot of the pillar trim it stays
REACHN = [(0, 0, 0), (0.05, -0.0015, 0), (0.1, -0.004, 0), (0.15, -0.0045, 0), (0.2, -0.0078, 0.001), (0.25, -0.0125, 0.0025), (0.3, -0.0165, 0.0046), (0.35, -0.016, 0.0053), (0.4, -0.0162, 0.0058), (0.45, -0.0188, 0.0085), (0.5, -0.0215, 0.0106), (0.54, -0.0185, 0.0145), (0.57, -0.0157, 0.016), (0.59, -0.013, 0.015), (0.602, -0.0095, 0.0125), (0.612, -0.0035, 0.005), (0.62, 0, 0), (0.64, 0, 0)]
def dash_pad():
    Sf = reach(S, lambda a: .094 + .056 * ss((a - .395) / .065), REACHN)
    top_ = [p for p in ((-a, b) for a, b in frame_outline(.0014)) if p[1] > .10]; co = []
    for a, b in top_:                                             # frame's edge seen along its axis -> (x, b) on the pad
        q = onto(S, N, [(-a, b)], a, .44)[0]; co.append(q)
    co = [q for q in co if q[1] < .4485]; co = co if co[0][0] > co[-1][0] else co[::-1]
    out = [(-XE, 0), (XE, 0), (XE, .45), (RIM[0][0], .45)] + [tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in RIM], 4)] + [(RIM[-1][0], .45), (co[0][0], .45)] + co + [(co[-1][0], .45), (-XE, .45)]
    slots = []
    for sx in (1, -1):
        for k in range(14): x0 = sx * (.0505 + k * .0247); slots.append(rr(min(x0, x0 + sx * .0215), .0965, max(x0, x0 + sx * .0215), .1040, .0018, 2))
    vh = [(onto(S, VF(k), circ(.0361, n=80), VENT[k][0][0], b)) for k, b in (('l', .345), ('r', .345), ('cl', .335), ('cr', .335))] + [onto(S, HZ, circ(.0208, n=56), 0, .37)]; vh = [ccw(h) for h in vh]
    dots = []
    for k, h in zip(('l', 'r', 'cl', 'cr'), vh):
        for r in (.0386, .0399, .0412, .0425, .0438, .0451, .0464, .0477, .0492, .0510, .0535, .0570, .0610, *((.0650, .0690, .0735, .0785, .0835) if k in 'lr' else ())): dots += onto(S, VF(k), circ(r, n=int(r * (1500 if r < .05 else 1100))), VENT[k][0][0], .34)
    for r in (.0222, .0232, .0242, .0252, .0263, .0276, .0290, .0305, .0320, .0335): dots += onto(S, HZ, circ(r, n=int(r * 2600)), 0, .37)
    keep = lambda p: abs(p[0]) < XE - .001 and p[1] < .449
    ends = [sx * (.606 + (XE - .606) * math.sin(math.radians(a))) for sx in (1, -1) for a in range(8, 90, 9)]
    pad = bent(out, [bag_ol(.0014)] + slots + vh + [dem_ol(sx, .0014) for sx in (1, -1)], Sf, .0045, -.00225, .0150, .0110, .0014, ends, dots=[p for p in dots if keep(p)])
    o = [pad, bent(bag_ol(.0120), [bag_ol(-.0100)], S, .0014, -.0070, .012, .010, .0003, material=B_)]
    o.append(tube([S(x, b, -.0018) for x, b in out[4:4 + (len(RIM) - 1) * 4 + 1]], .0036, 'vinyl_dash', 10))
    for sx in (1, -1): q = [S(sx * (XE - .0012), .45 * k / 45, -.0045) for k in range(46)]; m = [V((p.x, lerp(p.y, .79, .28), lerp(p.z, .72, .28))) for p in q]; o.append(new('e', q + m, [(k, k + 1, 47 + k, 46 + k) for k in range(45)], 'vinyl_dash'))      # rim that holds the pad's end against the lower part
    part('ca_dash_pad', *o)
YL = lambda z: N.p(0, (z - .5705) / math.cos(math.radians(10)), 0).y
XT = [(.480, .1200), (.528, .1300), (.583, .1385), (.637, .1455), (.690, .1530), (.722, .1600)]      # outer edge of the two legs by height
XW = lambda z: table(HWN, (z - .5705) / math.cos(math.radians(10)))[0]
_lowz = [(low_at(.3, k * .002)[2], k * .002) for k in range(1, 200)]
def lb(z): return next((b for q, b in _lowz if q <= z), .39)
X1 = {1: .2445, -1: .1880}
def leg(sx):
    """Leg beside the centre panel as f(s, b, d): s 0 at the panel's frame to .12 at its rear end, b from the pad's edge down (z = .7215 - b). Above it runs into the lower dash, below it turns forward along the tunnel."""
    def pos(s, b):
        z = .7215 - b; t = min(max(s / .12, -.05), 1.05); wi = XW(z) + .0012; xo = table(XT, z)[0]; yn = YL(z) - .0015 + .030 * ss((.535 - z) / .050); m = 1 - ss((.655 - z) / .055); xb = X1[sx]; yb = Lpos(.3, lb(min(z, .7203))).y
        lo = [(wi, yn), (lerp(wi, xo, .55), yn - .0010), (xo - .0015, yn - .0085), (xo + .0035, yn - .030), (xo + .0070, yn - .075), (xo + .0100, .8150)]; up = [(lerp(wi, xb, q), lerp(yn, yb, ss(q * 1.02))) for q in (0, .2, .4, .6, .8, 1)]
        P = [(lerp(a[0], c[0], m), lerp(a[1], c[1], m)) for a, c in zip(lo, up)]; q = cr(P, t * 5); return V((sx * q[0], q[1], z))
    def f(s, b, d=0):
        e = .0008; n = (pos(s, b + e) - pos(s, b - e)).cross(pos(s + e, b) - pos(s - e, b)).normalized(); n = n if n.dot(V((sx, 1, .1))) > 0 else -n; return pos(s, b) + n * d
    return f
MIR = Frame(leg(1)(.0660, .0355), 11)                             # mirror switch in the panel right of the column
SWN = {'fog': ((.5490, .5950), (.0180, .0550)), 'dim': ((.4975, .5435), (.0180, .0550))}
END = [(.779, .7830), (.795, .7810), (.823, .7760), (.850, .7680), (.873, .7550), (.891, .7380), (.9035, .7185)] + [(y - .0100, z) for y, z in LOWN[1:7]] + [(.808, .5120), (.758, .4815), (.737, .546), (.732, .595), (.744, .689), (.743, .725)]
def sw_at(k): (x0, x1), (b0, b1) = SWN[k]; p, n = L((x0 + x1) / 2, (b0 + b1) / 2), L((x0 + x1) / 2, (b0 + b1) / 2, 1); n = (n - p).normalized(); return Frame(p - n * .0022, u=(-1, 0, 0), v=n.cross(V((-1, 0, 0))))
def g_dash():
    dash_pad(); th, d0 = .003, -.0015
    part('ca_dash_hole_cover', slab_on(S, rr(-.0225, .0880, .0225, .1120, .0060), .0030, .0012, c=.0010))
    # lower part: left of the column, both legs, right corner and the two ends hang together
    hole = lambda k: rr(SWN[k][0][0], SWN[k][1][0], SWN[k][0][1], SWN[k][1][1], .004, 4)
    outl = [(.6318, .001), (.6318, .388), (.4500, .388), (.4500, .150), (.4170, .150), (.4180, .090), (.4280, .058), (.4370, .028), (.4390, .001)]
    more = [sx * q for sx in (1, -1) for q in (.6240, .6265, .6285, .6300, .6310)]
    o = [bent(ccw(outl), [hole('fog'), hole('dim'), rr(.522, .232, .592, .262, .004)], L, th, d0, .012, .010, .001, more)]
    o[0] = neat(o[0], lambda e: [sw_at(k).plate(rr(-.0234 - e, -.0190 - e, .0234 + e, .0190 + e, .004, 4), .050, -.018, B_, bevel=.0002) for k in SWN])      # straight openings, square to each switch, with a collar behind them
    o += [sw_at(k).plate(rr(-.0256, -.0214, .0256, .0214, .004, 4), .0140, -.0130, B_, [rr(-.0231, -.0186, .0231, .0186, .0035, 4)], .0004) for k in SWN]
    FH = Frame(L(.557, .247), 30); o += [FH.plate(rr(-.036, -.012, .036, .013, .004), .0015, -.022, bevel=.0004, material=B_)] + [box(FH.p(s * .0355, 0, -.011), (.0015, .024, .028), B_, .0003) for s in (-1, 1)]
    o.append(bent(ccw([(-.5690, .001), (-.5700, .150), (-.5690, .388), (-.6318, .388), (-.6318, .001)]), [], L, th, d0, .012, .010, .001, more))
    o.append(slab_on(L, ccw([(-.5585, .004), (-.5745, .004), (-.5745, .384), (-.5585, .384)]), .0012, -.0050, c=.0003))                    # stop behind the edge of the glove box
    o += [box(((a + b) / 2, .8975, .7145), (b - a, .0014, .0310), B_, .0004) for a, b in ((-.5600, -.4120), (-.3460, -.1890))]      # and above it, either side of the lock
    for sx in (1, -1):
        G = leg(sx); F = MIR; ho = [ccw(onto(G, F, rr(-.0205, -.0215, .0205, .0215, .004, 4), .066, .0355))] if sx > 0 else []; zb = .7215 - .4900
        ol = [(.0, .0015), (.12, .0015), (.12, zb), (0, zb)]
        o.append(bent(ccw(ol), ho, G, th, d0, .008, .009, .001))
        o.append(bent(ccw([(.004, -.0030), (.118, -.0030), (.118, .0140), (.004, .0140)]), [], G, .0012, -.0052, .008, .009, .0003))
        o.append(fix_normals(loft([[p + V((0, y, z)) for y, z in ((.0006, .0002), (-.0030, -.0026), (-.0240, -.0036), (-.0240, -.0048), (-.0030, -.0040), (.0006, -.0012))] for p in (V(G(.017 + .101 * k / 12, -.0030, -.0052)) for k in range(13))], B_, 'fu')))
        zs = [.7190 - .0125 * k for k in range(19)]; o.append(loft([[V((sx * (XW(z) + .0006 + a), YL(z) - .0012 + .030 * ss((.535 - z) / .050) + y, z)) for a, y in ((0, 0), (.0018, 0), (.0018, -.0200), (0, -.0200))] for z in zs], B_))      # its inner edge, turned in beside the frame
        if sx < 0: o.append(slab_on(L, ccw([(-.1960, .004), (-.1800, .004), (-.1800, .130), (-.1960, .130)]), .0012, -.0050, c=.0003))
    for sx in (1, -1):
        F = Frame((sx * .6305, 0, 0), u=(0, -sx, 0), v=(0, 0, 1)); q = -sx; ol = round_poly([(q * y, z) for y, z in END], [.004] + [0] * 5 + [.004] + [0] * 6 + [.010, .006, .02, .02, .02, .010], 4)
        ws = [round_poly([(q * y, z) for y, z in W_], .003, 3) for W_ in WINS]; o.append(F.plate(ol, .003, -.0015, B_, ws, .0008))
        for k, W_ in enumerate(WINS):
            m = (sum(p[0] for p in W_) / 4, sum(p[1] for p in W_) / 4); g = lambda e: [(q * (y - math.copysign(e, y - m[0])), z - math.copysign(e, z - m[1])) for y, z in W_]
            part(f"ca_dash_side_cover_{'l' if sx > 0 else 'r'}{k + 1}", F.plate(round_poly(g(.0006), .003, 3), .003, -.0030, B_, bevel=.001), F.plate(round_poly(g(.004), .002, 2), .007, .0010, B_, [round_poly(g(.006), .001, 1)], .0003))
    part('ca_dash_lower', *o)
    # cover below the column, with its raised middle and the two screws; a steel plate behind it takes the driver's knees
    hump = lambda x, b: .0150 * (1 - ss((abs(x - .346) - .052) / .030)) * (1 - ss((b - .150) / .075))
    LH = lambda x, b, d=0: L(x, b, d) + V((0, .82, -.40)) * hump(x, b)
    kn = [(.2480, .152), (.2650, .150), (.2820, .1405), (.4100, .1405), (.4270, .150), (.4440, .152), (.4485, .200), (.4485, .3830), (.2435, .3830), (.2435, .200)]
    part('ca_lower_panel', bent(ccw(kn), [circ(.0048, x, .3700, 20) for x in (.2560, .4360)], LH, .003, -.0015, .010, .010, .001), bent(ccw([(.262, .190), (.430, .190), (.430, .3300), (.262, .3300)]), [], LH, .0012, -.0070, .02, .012, .0003, material='zinc'), *[box(LH(x, .172, -.0085), (.010, .012, .012), B_, .001) for x in (.2560, .4360)])
    part('ca_lower_panel_screws', *[screw(L(x, .3700, .0004), L(x, .3700, 1) - L(x, .3700), .0045, .014) for x in (.2560, .4360)])
    frame()
WINS = [[(.7520, .7240), (.7980, .7370), (.8090, .7120), (.7610, .7000)], [(.7440, .6000), (.7950, .6140), (.8050, .5910), (.7540, .5780)]]

def g_duct():
    for k, t in (('l', 6), ('r', 40), ('cl', 42), ('cr', 45)): part('ca_vent_' + k, eyeball(VF(k), t), *vring(VF(k)))
    pb = B_
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        n0 = (S(sx * .5905, .222, 1) - S(sx * .5905, .222)).normalized(); Sd = lambda x, b, d=0: S(x, b) + n0 * d      # straight in, square to the nozzle's middle
        o = [bent(dem_ol(sx, .0030), [dem_ol(sx, -.0050)], Sd, .0034, .0014, .006, .006, .0010, material=pb), bent(dem_ol(sx, .0002), [dem_ol(sx, -.0012)], Sd, .012, -.0058, .006, .006, .0003, material=pb)]
        for k in range(6):                                        # slanting blades
            b = .1870 + .0145 * k; P = [p[0] for p in dem_ol(sx, -.0004) if abs(p[1] - b) < .007]; x0, x1 = min(P), max(P); o.append(loft([[Sd(x, b + q, d) for q, d in ((-.0007, .0004), (.0007, .0004), (.0052, -.0095), (.0038, -.0095))] for x in np.linspace(x0, x1, 5)], pb))
        do = dem_ol(sx, -.0014); mx, mb = (sum(p[k] for p in do) / len(do) for k in (0, 1)); mb = .1980; cup = lambda e: loft([[Sd(mx + (x - mx) * (k - e / .022), mb + (b - mb) * (k - e / .045), d) for x, b in do] for d, k in ((-.0104 + e * 4, 1), (-.0150 + e, .84), (-.0235 + e, .42))], pb)
        c0 = neat(cup(0), lambda e: [cup(.0012 + e)]); c0 = neat(c0, lambda e: [sweep(dem_path(sx)[-2:], (.0300 + e, .0180 + e), pb, 18)]); part('ca_demister_' + n_, *o, c0)
    # centre duct with a neck up to each of the two vents
    dc = lambda e: loft([[V((a, y, z)) for a, z in rr(-w + e, z0 + e, w - e, z1 - e, .008 - e)] for y, w, z0, z1 in ((.7085 - (.004 if e else 0), .100, .700, .768), (.735, .099, .706, .776), (.785, .098, .726, .802), (.822, .0985, .742, .816 ))], pb)
    ho = dc(0); nk = {sx: [VF('cl' if sx > 0 else 'cr').p(0, 0, d) for d in (-.0320, -.0420)] for sx in (1, -1)}
    path = lambda sx: spath([nk[sx][0], nk[sx][1], V((sx * .0590, .8560, .7860)), V((sx * .0580, .8120, .7760))], 6)
    necks = [sweep(path(sx), (.060, .060), pb, 28, up=(1, 0, 0), p=2.0) for sx in (1, -1)]; union(ho, necks); cut(ho, [dc(.0014)] + [sweep(path(sx)[:-1] + [V((sx * .0580, .8000, .7740))], (.0572, .0572), pb, 28, up=(1, 0, 0), p=2.0) for sx in (1, -1)] + [cyl(nk[sx][0] - (nk[sx][1] - nk[sx][0]), nk[sx][0] + (nk[sx][1] - nk[sx][0]) * .2, .0286, pb, 28, bevel=0) for sx in (1, -1)])
    part('ca_duct_centre', ho, *[ring((sx * .104, .742, .736), (1, 0, 0), .026, .0225, .016, pb, 32) for sx in (1, -1)], box((0, .7065, .734), (.204, .004, .070), 'gasket', .0015))
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        F = vent_f(sx); e, e2 = F.p(0, 0, -.034), F.p(0, 0, -.060)
        P = [(.100, .742, .736), (.130, .738, .744), (.175, .718, .766), (.24, .690, .788), (.38, .682, .796), (.49, .702, .785), (.548, .765, .772), e2, e] if sx > 0 else [(-.100, .742, .736), (-.130, .735, .752), (-.170, .700, .795), (-.235, .664, .822), (-.38, .662, .818), (-.480, .684, .800), (-.546, .757, .774), e2, e]; Q = [(.044, .044), (.046, .044), (.052, .036), (.052, .030), (.052, .030), (.054, .032), (.054, .042), (.056, .056), (.060, .060)]
        part('ca_duct_' + n_, sweep(spath(P, 5), ssec(Q, 5), pb, 22, wall=.0014), ring(e, F.w, .0315, .0290, .006, pb, 36))
        X = [.0490 + k * .0345 for k in range(11)]; tp = [S(sx * x, .1005, -.0062) for x in X]; mid = V((sx * .15, .5900, .8390)); Ls = []
        for f, wd, hw in ((0, .0085, 1), (.35, .012, .8), (.8, .016, .32), (1, .018, .13)):
            row = [p.lerp(V((lerp(mid.x, p.x, .13 if f == 1 else hw), mid.y + .02 * (f < 1) * (1 - f), mid.z)), f) if f else p for p in tp]; Ls.append([p + V((0, -wd, 0)) for p in row] + [p + V((0, wd, 0)) for p in row[::-1]])
        part('ca_duct_defrost_' + n_, loft(Ls, pb, cap=False), sweep(spath([mid + V((0, 0, .004)), (sx * .138, .578, .8375), (sx * .105, .565, .8375), (sx * .060, .558, .8375)], 5), (.040, .012), pb, 20, wall=.0014, p=2.4))
        part('ca_duct_demist_' + n_, sweep(spath(dem_path(sx), 6), ssec([(.022, .016), (.026, .016), (.030, .018), (.0290, .0170), (.0290, .0170)], 6), pb, 18, wall=.0012))
    part('ca_duct_defrost_hose', loft([[V((a, b, z)) for a, b in rr(-w, y0, w, y1, .006)] for z, w, y0, y1 in ((.8155, .070, .524, .586), (.820, .068, .527, .584), (.841, .060, .534, .582))], pb), box((0, .555, .8140), (.150, .070, .003), 'gasket', .001))
def dem_path(sx): a = S(sx * .385, .1005, -.0170) + V((0, .008, -.001)); e = S(sx * .5860, .1980, -.0260); m = V((sx * .505, .748, .8000)); d = (e - m).normalized(); return [a, a + V((sx * .05, .020, -.006)), m, e - d * .014, e + d * .004]

# --- centre: frame, radio, heater controls, lower slot, lighter, hazard switch
FHW = [(.9770, .0950), (.9920, .0925), (1.0000, .0912), (1.0500, .0790), (1.1070, .0668), (1.1490, .0570), (1.1650, .0505), (1.1745, .0420), (1.1792, .0320), (1.1810, .0180)]      # foot of the frame round the shift boot: half width by y
FZ = lambda y: table([(.9770, .5344), (.9850, .5338), (.9950, .5334), (1.0100, .5325), (1.0600, .5315), (1.1810, .5290)], y)[0]
FX = lambda y: table([(.977, 0), (1.0000, .0012), (1.107, -.0032), (1.165, -.0055), (1.181, -.0075)], y)[0]
BTN = lambda e: round_poly([(-.0620 - e, 1.0360 - e), (.0420 + e, 1.0360 - e), (.0342 + e, 1.1622 + e), (-.0552 - e, 1.1622 + e)], [.015 + max(0, e) * .5] * 2 + [.013 + max(0, e) * .5] * 2, 6)      # opening for the boot
def foot_ol(e=0): R_ = [(y, w + e) for y, w in FHW]; return [(FX(y) - w, y + (e if k == len(R_) - 1 else 0)) for k, (y, w) in enumerate(R_)] + [(FX(y) + w, y + (e if k == len(R_) - 1 else 0)) for k, (y, w) in list(enumerate(R_))[::-1]]
def frame_foot():
    Y = sorted({.9770, .9800, .9850, .9900, .9950, 1.0000, 1.1650, 1.1700, 1.1745, 1.1775, 1.1795, 1.1808} | {round(1.010 + .0125 * k, 4) for k in range(12)}); L_ = []
    for y in Y:
        w, x0, z = table(FHW, y)[0], FX(y), FZ(y); q = .0026; L_.append([V((x0 + s * (w - a), y, z - c)) for s in (1,) for a, c in ((.0022, .0060), (0, .0060), (0, q), (q * .3, q * .3), (q, 0))] + [V((x0 + (w - q) * t, y, z)) for t in (.6, .2, -.2, -.6)] + [V((x0 - (w - a), y, z - c)) for a, c in ((q, 0), (q * .3, q * .3), (0, q), (0, .0060), (.0022, .0060), (.0022, .0024))] + [V((x0 + (w - .0022) * t, y, z - .0024)) for t in (-.6, -.2, .2, .6)] + [V((x0 + w - .0022, y, z - .0024))])
    f = loft(L_, FR_); return neat(f, lambda e: [loft([[V((x, y, z)) for x, y in BTN(.0040 + e)] for z in (.49, .56)], FR_)])
LIT = (.0685, -.0208); SLOT = (-.0885, -.0335, .0400, -.0062)
def g_centre():
    q = .0085; op = rr(-.0941, .0004, .0941, .1741, .0022, 3); ho = [op, rr(*SLOT, .0070, 5), circ(.0148, *LIT, 40)]; A = [0, 18, 36, 54, 72, 90]
    ed = [(frame_outline(-q * (1 - math.sin(math.radians(t)))), -q * (1 - math.cos(math.radians(t)))) for t in A]; T_ = .0024
    o = [N.plate(frame_outline(-q), T_, -T_ / 2, FR_, ho, .0007, 2)]
    # rounded rim that runs back into the dash, with a wall of its own
    o.append(loft([[N.p(a, b, d) for a, b in ol] for ol, d in ed + [(frame_outline(-.0004), -.0240), (frame_outline(-.0004 - T_), -.0240)] + [(offp(ol, -T_ * math.sin(math.radians(t))), d - T_ * math.cos(math.radians(t))) for (ol, d), t in list(zip(ed, A))[::-1]]], FR_, 'rim', False, True))
    o.append(loft([[N.p(a, b, d) for a, b in rr(-.0941 - e, .0004 - e, .0941 + e, .1741 + e, .0022 + e, 3)] for e, d in ((0, -.0008), (0, -.0150), (.0018, -.0150), (.0018, -.0008))], FR_, 'in', False, True))
    o.append(loft([[N.p(a, b, d) for a, b in rr(SLOT[0] + e, SLOT[1] + e, SLOT[2] - e, SLOT[3] - e, .0070 - e, 5)] for e, d in ((-.0016, -.0008), (0, -.0004), (.0012, -.0075), (.0045, -.0080), (.0045, -.0098), (-.0016, -.0098))], FR_, 'sl', False, True))
    fo = [[N.p(a, b, d) for d in (-.0262, -.0276)] for a, b in frame_outline(-.0040) if b > .020]; fa = [[N.p(a, b, d) for d in (-.0276, -.0262)] for (a, b), (_, b_) in zip(frame_outline(.0080), frame_outline(-.0040)) if b_ > .020]; fj_ = fix_normals(loft([p + q_ for p, q_ in zip(fo, fa)], B_, 'fj'))
    o.append(fj_)
    for s in (-1, 1): o += [N.plate(rr(s * .0535 - .0110, -.0690, s * .0535 + .0110, -.0400, .0015, 2), .0020, -.0200, B_, [(s * .0535, -.0585, .0030)], .0004)] + [box(N.p(s * .0535 + t * .0104, -.0455, -.0130), (.0016, .0120, .0150), B_, .0004, rot=Matrix.Rotation(math.radians(10), 3, 'X')) for t in (-1, 1)]
    for a, b, w, h in ((-.047, .1800, .0130, .0050), (.047, .1800, .0130, .0050), (-.0990, .1350, .0040, .0140), (.0990, .1350, .0040, .0140), (-.0975, .0300, .0040, .0140), (.0975, .0300, .0040, .0140)): o.append(N.plate(rr(a - w / 2, b - h / 2, a + w / 2, b + h / 2, .0008, 2), .0170, -.0270, B_, bevel=.0005))      # spring clips
    if TURBO:
        ol = frame_outline(0); di = rim_dist(ol); sl_ = rr(SLOT[0] - .0016, SLOT[1] - .0016, SLOT[2] + .0016, SLOT[3] + .0016, .0086, 5); up = lambda e_: -q * (1 - math.sqrt(max(0, 1 - (1 - min(1, e_ / q)) ** 2)))
        o.append(weave(lambda a, b: N.p(a, b, up(di(a, b)) + .00015), lambda a, b: in_poly(ol, a, b) and di(a, b) > .0016 and not (-.0949 < a < .0949 and -.0004 < b < .1749) and not in_poly(sl_, a, b) and math.hypot(a - LIT[0], b - LIT[1]) > .0156, -.12, -.06, .12, .20, N.w))
        bt = BTN(.0048); wy = lambda y: table(FHW, y)[0]; o.append(weave(lambda x, y: V((x, y, FZ(y) + .00015)), lambda x, y: .9785 < y < 1.1795 and abs(x - FX(y)) < wy(y) - .0030 and not in_poly(bt, x, y), -.11, .975, .11, 1.182, V((0, 0, 1))))
    part('ca_centre_panel', *o, frame_foot())
    part('ca_centre_panel_screws', *[screw(N.p(s * .0535, -.0585, -.0188), N.w, .0042, .014, 'zinc_yellow') for s in (-1, 1)])
    # orange ring of the lighter, its socket and the lighter
    F = N.sub(*LIT); part('ca_lighter_ring', F.lathe([(-.0180, .0126), (-.0010, .0126), (.0012, .0134), (.0016, .0142), (.0010, .0145), (-.0180, .0145)], material='lens_amber', closed=True, seg=48))
    part('ca_lighter_socket', F.lathe([(-.050, .0112), (-.0035, .0112), (-.0012, .0124), (-.0012, .0106), (-.0040, .0102), (-.050, .0102)], material='steel_polished', closed=True, seg=40), F.lathe([(-.0480, .0088), (-.0480, .0100), (-.0440, .0100), (-.0440, .0088)], material='natural_plastic', closed=True), F.cyl(0, 0, -.0570, -.0490, .0110, B_, 24), F.cyl(0, 0, -.0630, -.0570, .006, 'brass', 18), F.lathe([(-.034, .0114), (-.0200, .0124), (-.0200, .0114), (-.034, .0113)], material='natural_plastic', closed=True))
    part('ca_lighter', F.lathe([(-.036, .0088), (-.004, .0094), (-.0035, .0097), (.0040, .0097), (.0052, .0112), (.0120, .0116), (.0142, .0106), (.0150, .0070), (.0151, 0)], material=B_, seg=44), F.lathe([(-.0420, .0085), (-.036, .0088), (-.024, .0090), (-.024, .0080), (-.0420, .0076)], material='steel', closed=True, seg=36), *[tube([F.p(math.cos(t) * r, math.sin(t) * r, -.0412) for t, r in ((k * TAU / 14, .0010 + k * .00012) for k in range(54))], .0004, 'copper', 5)], F.lines([[(-.5, 0), (.35, 0)], [(-.5, .14), (.35, .14)], [(-.5, 0), (-.5, .14)], [(.35, 0), (.35, .14)], [(.5, .05), (.42, .25), (.55, .42)]], 0, 0, .0152, .010, .0006))
    # hazard switch
    part('ca_switch_hazard', HZ.lathe([(-.0098, .0160), (-.0098, .0252), (-.0086, .0252), (-.0086, .0160)], material=B_, closed=True, seg=48), HZ.lathe([(-.0060, .0193), (.0010, .0203), (.0040, .0200), (.0046, .0186), (.0020, .0150), (-.0040, .0128), (-.0060, .0128)], material=B_, closed=True, seg=48), HZ.lathe([(-.0140, .0118), (.0010, .0118), (.0024, .0110), (.0026, .0090), (.0018, 0)], material=G_, seg=40), HZ.lines(I_HAZ, 0, -.0004, .0028, .0085, .0011, 'lens_red'), HZ.plate(rr(-.0110, -.0110, .0110, .0110, .002), .0280, -.0200, B_, bevel=.0008), plug(HZ.p(0, 0, -.0400), -HZ.w, HZ.v, .018, .012, .012, 6))
    airbag_switch(); heater(); radio_dd() if YEAR >= 2001 else radio_nb()
def airbag_switch():
    """Key switch and lamp for the passenger's air bag, a plate in the lower slot."""
    d = -.0088; a0, b0, a1, b1 = SLOT; F = N; K_ = (a0 + .0400, (b0 + b1) / 2 - .0006); L_ = (a0 + .0640, (b0 + b1) / 2 + .0002)
    part('ca_switch_airbag', F.plate(rr(a0 + .0016, b0 + .0016, a1 - .0016, b1 - .0016, .0056, 5), .0026, d + .0026, B_, [circ(.0072, *K_, 32), circ(.0036, *L_, 24)], .0008, 2), F.plate(rr(a0 + .0070, b0 + .0050, a1 - .0070, b1 - .0050, .002), .0320, d - .0150, B_, [circ(.0076, *K_, 32), circ(.0040, *L_, 24)], .0008), F.plate(rr(a0 + .0070, b0 + .0050, a1 - .0070, b1 - .0050, .002), .0016, d - .0318, B_, bevel=.0005), F.text('ON', K_[0], K_[1] + .0090, .0032, d + .0040), F.text('OFF', K_[0] + .0118, K_[1] - .0010, .0030, d + .0040), F.text('PASSENGER', a1 - .0235, L_[1] + .0021, .0033, d + .0040), F.text('AIR BAG', a1 - .0235, L_[1] - .0027, .0033, d + .0040), plug(F.p((a0 + a1) / 2, (b0 + b1) / 2, d - .0400), -F.w, F.v, .022, .012, .014, 6))
    G = F.sub(*K_, d); part('ca_airbag_switch_lock', G.lathe([(-.0220, .0068), (.0040, .0068), (.0046, .0062), (.0046, .0052), (.0036, .0050), (-.0220, .0050)], material='steel_polished', closed=True, seg=36), G.plate(circ(.0049, n=32), .0240, -.0090, 'steel', [rr(-.0009, -.0036, .0009, .0036, .0004, 1)], .0003, 1), G.cyl(0, 0, -.0235, -.0212, .0048, 'steel_dark', 24))
    G = F.sub(*L_, d); part('ca_lamp_airbag_off', G.lathe([(-.0060, .0034), (.0036, .0034), (.0046, .0028), (.0049, .0014), (.0050, 0)], material='lens_amber', seg=24))
def heater():
    F = N; H = .0580; f = -.0030; TC, FC, MC = (-.0628, .0288), (0, .0363), (.0645, .0290); BT = {'ac': (-.0270, .0170), 'defrost': (.0275, .0163)}
    holes = [circ(.0108, *TC, 40), circ(.0082, *FC, 32), circ(.0108, *MC, 40), rr(-.0295, .0060, .0268, .0106, .0020, 4)] + [rr(a - w / 2, .0366, a + w / 2, .0538, .0040, 4) for a, w in BT.values()]
    o = [F.plate(rr(-.0937, .0006, .0937, H - .0004, .0012, 2), .0026, f - .0013, SV, holes, .0006), *[F.plate(circ(r, *c, 72), .0003, f + .00005, B_, [circ(h, *c, 40)], 0, 1) for c, r, h in ((TC, .0247, .0108), (FC, .0166, .0082), (MC, .0251, .0108)) if SILVER], F.plate(rr(-.0925, .0014, .0925, H - .0012, .0012, 2), .0120, f - .0084, B_, [rr(-.0905, .0034, .0905, H - .0032, .001, 1)], .0004)]
    for c, r in ((TC, .0247), (FC, .0166), (MC, .0251)): o.append(F.lathe([(0, r + .0007), (.0008, r + .0004), (.0008, r - .0004), (.0002, r - .0010), (0, r - .0010)], *c, f, B_, 72, True))
    for a, w in BT.values(): o.append(F.plate(rr(a - w / 2, .0202, a + w / 2, .0364, .0040, 4), .0006, f + .0002, B_, bevel=.0002))
    o.append(F.plate(rr(-.0404, .0022, .0412, .0147, .0045, 5), .0006, f + .0002, B_, [rr(-.0300, .0055, .0273, .0111, .0022, 4)], .0002))
    m = f + .0003; pie = lambda c, r0, r1, a0, a1: [polar(c, r, a0 + (a1 - a0) * i / 8) for r, S_ in ((r0, range(9)), (r1, range(8, -1, -1))) for i in S_]
    seg = lambda A, mt: F.quads([z for a0, a1 in A for z in [[polar(TC, .0172, a0 + (a1 - a0) * i / 6), polar(TC, .0192, a0 + (a1 - a0) * i / 6), polar(TC, .0192, a0 + (a1 - a0) * (i + 1) / 6), polar(TC, .0172, a0 + (a1 - a0) * (i + 1) / 6)] for i in range(6)]], m, mt)
    o += [seg([(234 - 23.4 * k, 234 - 23.4 * k - 21.6) for k in range(6)], 'wire_L'), seg([(91 - 22.8 * k, 91 - 22.8 * k - 21) for k in range(6)], 'wire_R')]
    for t, a in (('0', 151), ('1', 119), ('2', 90), ('3', 59.5), ('4', 30.6)): o.append(F.text(t, *polar(FC, .0133, a), .0040, m))
    o += [F.lines(I_FAN, *polar(FC, .0130, 181), m, .0036, .0005), F.text('A/C', BT['ac'][0], .0278, .0052, m + .0006), F.lines(I_DEFR, BT['defrost'][0], .0288, m + .0006, .0060, .0006), F.lines(I_REC, -.0350, .0084, m + .0006, .0034, .0005), F.lines(I_FRE, .0345, .0084, m + .0006, .0034, .0005)]
    R = .0182; o += [F.lines(I_DEFF, *polar(MC, R, 127), m, .0030, .0005), F.lines(I_AIR(1, 0), *polar(MC, R, 57), m, .0034, .0005), F.lines(I_AIR(1, 1), *polar(MC, R, -19), m, .0034, .0005), F.lines(I_AIR(0, 1), *polar(MC, R, -105), m, .0034, .0005), F.lines([[(x * .8, y * .8 + .5) for x, y in l] for l in I_DEFF] + [[(x * .8, y * .8 - .6) for x, y in l] for l in I_AIR(0, 1)], *polar(MC, R, 193), m, .0026, .0004), F.text('USE', *polar(MC, .0190, 155), .0023, m), F.text('WITH', *polar(MC, .0186, 163), .0023, m), F.lines(I_FRE, *polar(MC, .0190, 173), m, .0024, .0004)]
    for a0, a1 in ((44, -6), (-33, -88), (-122, -152)): o.append(F.quads([[polar(MC, r, a) for r, a in ((.0176, a0 + (a1 - a0) * i / 8), (.0188, a0 + (a1 - a0) * i / 8), (.0188, a0 + (a1 - a0) * (i + 1) / 8), (.0176, a0 + (a1 - a0) * (i + 1) / 8))] for i in range(8)], m))
    part('ca_heater_panel', *o)
    # carrier behind it, white, with the gears of the two outer knobs; it holds the ends of the three cables
    W_ = 'white_plastic'; bb = lambda w0, w1, y0, y1: [(-w0, y0), (w0, y0), (w1, y1), (-w1, y1)]; P_ = lambda pts, z, t: Frame(F.p(0, z, 0), u=F.u, v=-F.w).plate(pts, t, 0, W_, bevel=.0005)
    o = [P_([(-.088, .017), (.088, .017), (.088, .070), (.050, .106), (.022, .112), (-.022, .112), (-.050, .106), (-.088, .070)], .0035, .0022)] + [F.plate(rr(s * .0865 - .0011, .0040, s * .0865 + .0011, .0540, .0005, 1), .052, -.0430, W_, bevel=.0004) for s in (-1, 1)] + [F.plate(rr(-.0880, .0040, .0880, .0540, .001, 1), .0022, -.0165, W_, [circ(.0112, *TC, 32), circ(.0095, *FC, 32), circ(.0112, *MC, 32), rr(-.0300, .0050, .0275, .0115, .001, 1), *[rr(a - .0066, .0375, a + .0066, .0530, .001, 1) for a, _ in BT.values()]], .0004)]
    for c in (TC, MC): o += [F.lathe([(-.0400, .0150), (-.0400, .0060), (-.0360, .0060), (-.0360, .0150)], *c, 0, 'white_plastic', 40, True)]
    part('ca_heater_body', *o)
    part('ca_fan_switch', F.plate(rr(-.0165, .0190, .0165, .0535, .002), .0300, -.0330, B_, bevel=.0010), F.cyl(*FC, -.0180, -.0060, .0030, 'natural_plastic', 16), plug(F.p(FC[0], FC[1], -.0560), -F.w, F.v, .028, .014, .016, 8))
    for n_, (a, w) in BT.items(): o = [F.plate(rr(a - w / 2 + .0004, .0370, a + w / 2 - .0004, .0534, .0036, 4), .0110, f + .0002, G_, bevel=.0014, seg=3), F.plate(rr(a - w * .30, .0385, a + w * .30, .0415, .0003, 1), .0004, f + .0058, B_, bevel=.0001, seg=1), F.plate(oval(a, .0452, .0052, .0022, 5), .0005, f + .0058, 'lens_amber', bevel=.0001, seg=1), F.plate(rr(a - .0055, .0385, a + .0055, .0520, .001), .0180, -.0200, B_, bevel=.0005)]; part('ca_ac_button' if n_ == 'ac' else 'ca_switch_defrost', *o)
    def knob(c, r, deg, sh):                                       # round foot, a grip across it, a light line at one end
        G = F.sub(*c, 0, deg); g = r * 1.02; o = [G.lathe([(-.0010, r), (.0016, r), (.0024, r - .0008), (.0024, r - .0030), (.0024, 0)], 0, 0, f + .0012, B_, 56)]
        hw = r * .33; sec = lambda k, dx: [(x * k, y * k) for x, y in rr(-g - dx, -hw, g + dx, hw, hw * .85, 5)]
        o.append(loft([[G.p(a, b, f + d) for a, b in sec(k, dx)] for d, k, dx in ((.0030, 1, .0002), (.0100, .97, .0016), (.0140, .93, .0018), (.0156, .84, .0010), (.0160, .62, 0))], G_)); o.append(G.plate(oval(-g * .74, 0, r * .46, r * .15, 5), .0004, f + .0160, 'gauge_mark', bevel=.0001, seg=1)); o.append(F.cyl(*c, -.0360, f - .0006, sh, 'natural_plastic', 20)); return o
    part('ca_knob_temp', *knob(TC, .0141, -45, .0060)); part('ca_fan_knob', *knob(FC, .0106, -29, .0045)); part('ca_knob_mode', *knob(MC, .0141, 98, .0060))
    part('ca_lever_recirc', F.plate(rr(-.0296, -.0020, -.0106, .0122, .0025, 4), .0100, f + .0072, G_, bevel=.0022, seg=3), F.plate(rr(-.0262, .0012, -.0140, .0046, .0003, 1), .0004, f + .0123, B_, bevel=.0001, seg=1), F.plate(rr(-.0225, .0070, -.0177, .0096, .0006, 1), .0400, -.0190, B_, bevel=.0004))
    part('ca_heater_bulb', *[z for a in (-.0140, .0140) for z in (F.lathe([(-.0380, .0040), (-.0300, .0040), (-.0295, .0030), (-.0270, .0030), (-.0270, 0)], a + math.copysign(.0275, a), .0300, 0, B_, 18), F.lathe([(-.0270, .0022), (-.0210, .0022), (-.0190, .0014), (-.0186, 0)], a + math.copysign(.0275, a), .0300, 0, 'glass_clear', 14))])
    dest = dict(temp=(F.p(TC[0] + .0110, TC[1] + .010, -.0380), [(.0500, .903, .590), (.0050, .868, .578), (-.0600, .820, .580), (-.0940, .765, .600), (-.1205, .690, .645), (-.1205, .625, .674)]), mode=(F.p(MC[0] - .0110, MC[1] + .010, -.0380), [(-.0520, .903, .592), (-.0050, .866, .5925), (.0620, .820, .592), (.1040, .765, .602), (.127, .705, .642), (.126, .655, .667)]), recirc=(F.p(-.0201, .0083, -.0400), [(.012, .905, .573), (-.040, .862, .566), (-.115, .800, .584), (-.190, .735, .642), (-.300, .652, .668), (-.420, .640, .690), (-.4500, .600, .7035)]))
    for n_, (st, d) in dest.items():
        e, t = V(d[-1]), (V(d[-1]) - V(d[-2])).normalized(); pth = spath([st, *d], 7); o = [tube(pth, .0023, 'hose', 10), cyl(e, e + t * .018, .0008, 'steel', 8), cyl(st + F.w * .0060, st, .0009, 'steel', 8), F.plate(rr(-.0040, -.0040, .0040, .0040, .001), .0016, 0, 'zinc', bevel=.0003)][:3]
        if n_ == 'recirc': i, j = len(pth) // 4, len(pth) * 3 // 4; o.append(tube(pth[i:j], .0062, 'leather_tan', 12))
        part('ca_cable_' + n_, *o)
def key_(F, o, a, b, w, h, t, d, z=.0026, t2=None, r=.0016):
    o.append(F.plate(rr(a - w / 2, b - h / 2, a + w / 2, b + h / 2, r, 3), .0034, d + .0008, G_, bevel=.0007)); q = d + .0026
    if t2: o.append(F.text(t, a, b + h * .20, z, q)); o.append(F.text(t2, a, b - h * .24, z * .82, q))
    elif t: o.append(F.text(t, a, b, z, q))
def tri_(F, o, a, b, k, d, bar=False): o.append(F.quads([[(a - k, b), (a + k, b), (a, b + k * 1.1)]] + ([[(a - abs(k), b - abs(k) * .8), (a + abs(k), b - abs(k) * .8), (a + abs(k), b - abs(k) * .35), (a - abs(k), b - abs(k) * .35)]] if bar else []), d))
def unit_(F, b0, b1, holes, deep, d=-.0030):
    return [F.plate(rr(-.0937, b0 + .0003, .0937, b1 - .0003, .0014, 2), .0030, d - .0015, B_, holes, .0006), F.plate(rr(-.0890, b0 + .0022, .0890, b1 - .0022, .001, 1), .0120, d - .0088, B_, [rr(-.0870, b0 + .0042, .0870, b1 - .0042, .001, 1)], .0004), F.plate(rr(-.0890, b0 + .0032, .0890, b1 - .0032, .001, 1), deep, d - .0150 - deep / 2, 'steel', bevel=.0005, seg=1)]
def radio_dd():
    """The large single unit of the better sound system, 2001-05: black, silver from 2004. Sizes from a straight photo of the front, 188 x 116 mm."""
    F, d = N, -.0030; b0, b1 = .0580, .1740; y = lambda v: b1 - v; SL = rr(-.0600, y(.0247), .0662, y(.0200), .0008, 2); KN = {'vol': (-.0640, y(.0965)), 'tune': (.0640, y(.0965))}; KM = SV if SILVER else G_; GT = 'gauge_mark'
    o = [F.plate(rr(-.0937, b0 + .0003, .0937, b1 - .0003, .0014, 2), .0030, d - .0015, SV, [SL] + [circ(.0060, *c, 28) for c in KN.values()], .0006)]
    for u, v, e_ in ((b0, .1160, .1400), (.1160, b1, .1500)): o += [F.plate(rr(-.0890, u + .0022, .0890, v - .0022, .001, 1), .0120, d - .0088, B_, [rr(-.0870, u + .0042, .0870, v - .0042, .001, 1)], .0004), F.plate(rr(-.0890, u + .0012, .0890, v - .0012, .001, 1), e_, d - .0150 - e_ / 2, 'steel', bevel=.0005, seg=1)]
    def tile(P, h, mt, r=.0012): return F.plate(round_poly(ccw([(a, y(v)) for a, v in P]), r, 3), .0034, d + h - .0017, mt, bevel=.0005)
    def box4(a0, v0, a1, v1): return [(a0, v0), (a1, v0), (a1, v1), (a0, v1)]
    tx = lambda t, a, v, z, h, m=INK, al='CENTER': F.text(t, a, y(v), z, d + h + .0001, m, 0, al)
    chev = lambda a, v, k, h, m=INK: F.lines([[(-1, 0), (0, .5), (1, 0)]], a, y(v), d + h + .0001, k, .0006, m)
    # blocks of the front, a hair proud, so that the joints between them show
    o += [tile(box4(-.0832, .0040, -.0634, .0300), .0005, SV), tile(box4(.0718, .0040, .0832, .0300), .0005, SV), tile([(-.0505, .0752), (.0505, .0752), (.0405, .1120), (-.0405, .1120)], .0008, SV, .0014), tile([(-.0610, .0300), (.0610, .0300), (.0545, .0604), (-.0545, .0604)], .0012, 'black_plastic_gloss')]
    o += [loft([[F.p(a, b, e_) for a, b in rr(-.0600 - e, y(.0247) - e, .0662 + e, y(.0200) + e, .0008 + e, 2)] for e_, e in ((d + .0002, .0022), (d + .0002, .0002), (d - .0140, 0), (d - .0140, .0012), (d - .0014, .0014))], B_, 'sl', False, True)]
    o += [tile(box4(s * .0675 - .0135, .0640, s * .0675 + .0135, .0762), .0006, B_) for s in (-1, 1)] + [tx('VOL', -.0675, .0692, .0034, .0006, GT), tx('PUSH POWER', -.0675, .0738, .0026, .0006, GT), tx('TUNE', .0675, .0692, .0034, .0006, GT), tx('PUSH AUDIO CONT.', .0675, .0738, .0022, .0006, GT)]
    o += [tx('DISC IN', -.0720, .0140, .0022, .0005, al='CENTER'), F.lathe([(0, .0007), (.0003, .0006), (.0003, 0)], -.0785, y(.0136), d + .0005, B_ if SILVER else G_, 12), tx('disc', -.0733, .0088, .0046, .0005), tx('BOSE', 0, .0352, .0044, .0012, GT), tx('Multi-Function Audio System', 0, .1040, .0040, .0008)]
    part('ca_radio', *o, plug(F.p(.040, .1450, d - .1720), -F.w, F.v, .040, .018, .012, 16), plug(F.p(-.030, .0870, d - .1620), -F.w, F.v, .026, .014, .012, 8), F.cyl(-.055, .1360, d - .1650, d - .1780, .005, 'steel', 16))
    part('ca_radio_display', F.plate(round_poly(ccw([(-.0490, y(.0385)), (.0490, y(.0385)), (.0462, y(.0560)), (-.0462, y(.0560))]), .0008, 2), .0010, d + .0009, 'primer_olive', bevel=.0002, seg=1))
    for k_, c in KN.items(): part('ca_radio_knob' + ('' if k_ == 'vol' else '_tune'), F.lathe([(-.0060, .0056), (.0002, .0056), (.0002, .0146), (.0050, .0143), (.0054, .0132), (.0120, .0122), (.0138, .0112), (.0144, .0092), (.0142, 0)], *c, d + .0006, B_, 56), *[cyl(F.p(*polar(c, .0143, a * 7.5), d + .0012), F.p(*polar(c, .0141, a * 7.5), d + .0054), .0004, G_, 6) for a in range(48)])
    o = []; X = [-.0612, -.0352, -.0090, .0172, .0432, .0694]
    for (a0, a1), t in zip(zip(X, X[1:]), ('FM/AM', 'SAT', 'CD', 'MD/TAPE', 'CLOCK') if SILVER else ('FM1/2', 'AM', 'CD', 'MD/TAPE', 'CLOCK')): o += [tile(box4(a0 + .0003, .0048, a1 - .0003, .0162), .0018, KM), tx(t, (a0 + a1) / 2, .0118, .0040, .0018)]
    o += [tile(box4(.0730, .0178, .0822, .0236), .0014, KM, .0006), F.quads([[(.0754, y(.0212)), (.0798, y(.0212)), (.0776, y(.0190))], [(.0754, y(.0224)), (.0798, y(.0224)), (.0798, y(.0217)), (.0754, y(.0217))]], d + .0015, INK)]
    if SILVER: o += [tile(box4(-.0786, .0200, -.0666, .0262), .0014, KM, .0006), tx('LOAD', -.0726, .0243, .0030, .0014)]
    o += [tile([(-.0832, .0316), (-.0622, .0316), (-.0562, .0616), (-.0832, .0616)], .0014, KM), tile([(.0622, .0316), (.0832, .0316), (.0832, .0616), (.0562, .0616)], .0014, KM)]
    o += [tx(t, -.0712, v, .0033, .0014) for t, v in (('SEEK', .0438), ('TRACK', .0476), ('APC', .0514))] + [chev(-.0715, .0372, .0042, .0014), F.lines([[(-1, 0), (0, -.5), (1, 0)]], -.0702, y(.0560), d + .0015, .0042, .0006, INK), tx('SCAN', .0735, .0385, .0035, .0014), tx('AUTO-M', .0718, .0572, .0032, .0014)]
    for v in (.0330, .0604): o += [F.lines([[(-1, 0), (1, 0)]], s * .0735, y(v), d + .0015, .0062, .0004, INK) for s in (-1, 1)]
    X = [-.0530, -.0352, -.0176, 0, .0176, .0352, .0530]
    for (a0, a1), (n_, t) in zip(zip(X, X[1:]), (('1', 'DISC'), ('2', 'DISC'), ('3', 'RPT'), ('4', 'RDM'), ('5', None), ('6', None))):
        o += [tile(box4(a0 + .0002, .0628, a1 - .0002, .0738), .0018, KM), tx(n_, a0 + .0036, .0700, .0044, .0018)]
        if t: o.append(tx(t, a0 + .0112, .0695, .0026, .0018))
        else: sg = -1 if n_ == '5' else 1; o += [F.quads([[(a0 + .0110 + g - sg * .0012, y(.0683) + e), (a0 + .0110 + g - sg * .0012, y(.0683) - e), (a0 + .0110 + g + sg * .0012, y(.0683))][:: (1 if sg < 0 else -1)]], d + .0019, INK) for g in (-.0014, .0014) for e in (.0011,)]
    part('ca_radio_buttons', *o)
def radio_nb():
    """Radio with disc player above, cassette deck below: the pair of 1999-2000 cars with the better sound system."""
    F, d = N, -.0030; b0, b1 = .1160, .1740; Y0 = b1; y = lambda v: b1 - v; SL = rr(-.0610, y(.0195), .0570, y(.0150), .0018, 4); LC = rr(-.0480, y(.0368), .0230, y(.0252), .0010, 2); KN = (-.0690, y(.0440))
    o = unit_(F, b0, b1, [SL, LC, circ(.0070, *KN, 32)], .1500)
    o += [F.plate(rr(-.0790, y(.0228), .0815, y(.0108), .0030, 4), .0008, d + .0003, B_, [rr(-.0776, y(.0216), .0801, y(.0120), .0022, 4)], .0003), loft([[F.p(a, b, e_) for a, b in rr(-.0610 - e, y(.0195) - e, .0570 + e, y(.0150) + e, .0018 + e, 4)] for e_, e in ((d + .0002, .0020), (d - .0010, .0004), (d - .0140, 0), (d - .0140, .0012), (d - .0016, .0016))], G_, 'sl', False, True), F.plate(LC, .0010, d - .0022, 'natural_plastic', bevel=.0002, seg=1)]
    o += [F.plate(rr(-.0540, y(.0405), .0580, y(.0232), .0030, 4), .0008, d + .0003, B_, [rr(-.0528, y(.0393), .0568, y(.0244), .0022, 4)], .0003), F.text('mazda', -.0680, y(.0070), .0060, d + .0001, 'grey_plastic'), F.text('POWER·VOL', -.0690, y(.0272), .0031, d + .0001), F.text('PUSH', -.0720, y(.0300), .0020, d + .0001), F.text('DISC', .0635, y(.0162), .0022, d + .0001), F.text('IN', .0635, y(.0188), .0022, d + .0001), F.lathe([(0, .0009), (.0004, .0006), (.0004, 0)], .0635, y(.0130), d, 'lens_amber', 10), F.text('disc', .0310, y(.0310), .0058, d + .0001, 'grey_plastic'), F.text('DIGITAL AUDIO', .0310, y(.0338), .0013, d + .0001, 'grey_plastic')]
    part('ca_radio', *o, plug(F.p(.040, (b0 + b1) / 2, d - .1720), -F.w, F.v, .040, .018, .012, 16), F.cyl(-.055, b0 + .020, d - .1650, d - .1780, .005, 'steel', 16))
    part('ca_radio_display', F.plate(LC, .0010, d - .0008, 'primer_olive', bevel=.0002, seg=1))
    part('ca_radio_knob', F.lathe([(-.0060, .0066), (-.0005, .0066), (-.0005, .0104), (.0100, .0096), (.0118, .0088), (.0124, .0070), (.0124, 0)], *KN, d + .0008, B_, 48), *[cyl(F.p(*polar(KN, .0103, a * 10), d + .0010), F.p(*polar(KN, .0097, a * 10), d + .0102), .00035, G_, 6) for a in range(36)])
    o = []; key_(F, o, -.0725, y(.0170), .0110, .0092, 'CLOCK', d, .0026); key_(F, o, .0745, y(.0165), .0102, .0082, None, d); tri_(F, o, .0745, y(.0168), .0018, d + .0026, True); key_(F, o, .0405, y(.0318), .0098, .0108, 'AM', d, .0030, 'FM'); key_(F, o, .0528, y(.0318), .0098, .0108, 'CD', d, .0032)
    for k_, (t, t2) in enumerate((('AUDIO', None), ('1', 'DISC'), ('2', 'RDM'), ('3', 'RPT'), ('4', None), ('5', None), ('SCAN', None), ('AUTO', 'M'))): key_(F, o, -.0485 + k_ * .01390, y(.0478), .0114, .0098, t, d, .0026 if len(t) > 1 else .0034, t2)
    key_(F, o, .0705, y(.0385), .0180, .0278, None, d, r=.0024); o += [F.text(t, .0705, y(v), .0028, d + .0026) for t, v in (('TUNE', .0352), ('SEEK', .0385), ('TRACK', .0418))]; tri_(F, o, .0705, y(.0312), .0015, d + .0026); tri_(F, o, .0705, y(.0462), -.0015, d + .0026); part('ca_radio_buttons', *o)
    # cassette deck
    b0, b1 = .0580, .1160; y = lambda v: b1 - v; TS = rr(-.0480, y(.0265), .0290, y(.0110), .0024, 4); o = unit_(F, b0, b1, [TS], .1400)
    o += [F.plate(rr(-.0545, y(.0360), .0495, y(.0050), .0030, 4), .0010, d + .0004, B_, [rr(-.0500, y(.0285), .0310, y(.0090), .0030, 4)], .0004), loft([[F.p(a, b, e_) for a, b in rr(-.0480 - e, y(.0265) - e, .0290 + e, y(.0110) + e, .0024 + e, 4)] for e_, e in ((d - .0002, .0002), (d - .0260, 0), (d - .0260, .0012), (d - .0002, .0014))], B_, 'ts', False, True), F.plate(TS, .0012, d - .0255, G_, bevel=.0002, seg=1), F.plate(rr(-.0476, y(.0261), -.0352, y(.0114), .0010, 2), .0230, d - .0130, G_, bevel=.0006), F.plate(rr(-.0060, y(.0205), .0270, y(.0197), .0002, 1), .0030, d - .0230, 'brass', bevel=.0002, seg=1), F.text('LOGIC CONTROL', .0010, y(.0150), .0034, d - .0246, 'grey_plastic'), F.text('METAL', -.0280, y(.0335), .0024, d + .0010, 'grey_plastic'), F.lathe([(0, .0010), (.0005, .0008), (.0005, 0)], -.0350, y(.0335), d + .0008, B_, 12)]
    tri_(F, o, -.0414, y(.0165), .0015, d - .0012); tri_(F, o, -.0414, y(.0210), -.0015, d - .0012)
    for a, w, v0, v1, k_ in ((-.0690, .0215, .0070, .0385, 0), (.0578, .0150, .0050, .0268, 1), (.0800, .0200, .0060, .0360, 2)): o.append(F.plate(rr(a - w / 2, y(v1), a + w / 2, y(v0), .0020, 3), .0030, d + .0010, G_, bevel=.0007))
    tri_(F, o, -.0690, y(.0130), .0016, d + .0026); tri_(F, o, -.0690, y(.0345), -.0016, d + .0026); o += [F.text('FF', -.0690, y(.0220), .0036, d + .0026), F.text('REW', -.0690, y(.0262), .0036, d + .0026), F.text('TAPE', .0800, y(.0190), .0036, d + .0026)]; tri_(F, o, .0578, y(.0168), .0024, d + .0026, True)
    for k_, t in enumerate((None, 'PROG', 'RPT', 'DD', 'APC', None)): w = .0275 if 0 < k_ < 5 else .0230 if k_ == 0 else .0215; a = (-.0660, -.0405, -.0125, .0155, .0435, .0685)[k_]; key_(F, o, a, y(.0475), w - .0006, .0130, t, d, .0034, r=.0010)
    part('ca_cd_player', *o, plug(F.p(-.03, (b0 + b1) / 2, d - .1620), -F.w, F.v, .026, .014, .012, 8))

# --- instrument cluster: photos of loose clusters, sizes from the distance of the big dials (130.5 mm) and the lower fixing holes (149 mm), corrected for the depth of the glass
LATE = YEAR >= 2001; GF, GM, GR = ('label_white', 'gauge_face', 'needle') if LATE else ('gauge_face', 'gauge_mark', 'gauge_mark')
TA, SP, OI, FU, TE = (-.0652, 0), (.0652, 0), (0, .0325), (-.1342, -.0215), (.1342, -.0210)
HUB = {'fu': (FU[0] + .0030, FU[1] - .0075), 'te': (TE[0] + .0005, TE[1] - .0060), 'oi': (OI[0] - .0004, OI[1] - .0078)}
MPH = [(0, 219), (20, 190.5), (40, 159), (60, 124.5), (80, 89.5), (100, 54), (120, 14.5), (140, -17), (150, -34)]; RPM = [(0, 219), (1000, 191.5), (2000, 160), (3000, 126), (4000, 93), (5000, 63), (6000, 33.5), (7000, 3), (8000, -32)]
_LH = [(0, .0745), (.0350, .0737), (.0680, .0694), (.0965, .0608), (.1265, .0458), (.1500, .0238), (.1605, .0035), (.1625, -.0145), (.1580, -.0350), (.1470, -.0490), (.1380, -.0522), (.0700, -.0528), (0, -.0528)]
def lens_ol(e=0): P = [tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in _LH], 5)]; Q = [(-a, b) for a, b in P] + P[::-1][1:-1]; return offp(ccw(Q), e)
LD = lambda b: .0080 + .0220 * (b + .053) / .1275                   # the glass leans: its top is nearer to the driver
def spin(P, n=128):
    """Points of a closed loop (a, b, d ...) at n even angles round the middle."""
    P = [(math.atan2(p[1], p[0]) % TAU, *p) for p in P]; P.sort(); P = [(P[-1][0] - TAU, *P[-1][1:])] + P + [(P[0][0] + TAU, *P[0][1:])]; o = []
    for k in range(n): t = TAU * k / n; i = next(j for j in range(len(P) - 1) if P[j][0] <= t <= P[j + 1][0]); f = (t - P[i][0]) / max(1e-9, P[i + 1][0] - P[i][0]); o.append(tuple(lerp(x, y, f) for x, y in zip(P[i][1:], P[i + 1][1:])))
    return o
def g_cluster():
    m = FACE + .0006; plate_ol = ccw([(0, .0590), (.0500, .0565), (.0950, .0470), (.1300, .0285), (.1540, .0060), (.1600, -.0150), (.1560, -.0350), (.1440, -.0490), (.1300, -.0515), (0, -.0520)] + [(-.1300, -.0515), (-.1440, -.0490), (-.1560, -.0350), (-.1600, -.0150), (-.1540, .0060), (-.1300, .0285), (-.0950, .0470), (-.0500, .0565)])
    plate_ol = [tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in plate_ol], 4, True)]; KN = (.0365, -.0428); SQ = rr(-.0168, -.0245, .0168, .0030, .0030); LC = rr(-.0225, -.0412, .0225, -.0332, .0022); DI = ((TA, .0470, .0452), (SP, .0470, .0452), (OI, .0230, .0212), (FU, .0236, .0218), (TE, .0236, .0218)); RW = dict(turn_l=(-.0325, .0475), turn_r=(.0325, .0475), a=(-.1250, .0118), b=(.1250, .0118))
    rim_ = 'chrome' if LATE else B_
    o = [C.plate(plate_ol, .0026, -.0033, B_, [circ(r, *c, 72) for c, r, _ in DI] + [SQ, LC, circ(.0062, *KN, 28)] + [circ(.0076, *p, 32) for p in RW.values()], .0005, 2)]
    for c, r, q in DI: o.append(C.lathe([(-.0034, r + .0004), (-.0006, r + .0006), (-.0002, r - .0002), (-.0014, r - .0012), (FACE + .0002, q), (FACE + .0002, q + .0012), (-.0046, r + .0002)], *c, material=G_, seg=80, closed=True))
    if LATE: o += [C.lathe([(-.0003 + .0011 * math.sin(math.radians(t)), r - .0002 + .0011 * math.cos(math.radians(t))) for t in range(0, 360, 45)], *c, material=rim_, seg=80, closed=True) for c, r, _ in DI[:2]]
    # dark tunnel from the plate forward to the glass, with a wall
    n = 128; A0 = spin([(a, b, -.0036) for a, b in plate_ol], n); A1 = spin([(a, b, LD(b) - .0006) for a, b in lens_ol(-.0016)], n); A2 = spin([(a, b, LD(b) - .0006) for a, b in lens_ol(-.0002)], n); A3 = spin([(a, b, -.0046) for a, b in offp(plate_ol, .0016)], n)
    o.append(loft([[C.p(*p) for p in A] for A in (A0, [tuple(lerp(x, y, .5) for x, y in zip(p, q)) for p, q in zip(A0, A1)], A1, A2, [tuple(lerp(x, y, .5) for x, y in zip(p, q)) for p, q in zip(A3, A2)], A3)], B_, 'tun', False, True)); part('ca_cluster_mask', *o)
    g = plate(lens_ol(-.0006), .0014, (0, 0, 0), (1, 0, 0), (0, 1, 0), [(*KN, .0070)], 'glass_clear', .0002, 'fl', 1); fr = lens_ol(-.0004)
    dome = lambda a, b, d: C.p(a, b, LD(b) + .0008 + d + .0050 * max(0, 1 - (a / .163) ** 2) * max(0, 1 - ((b - .011) / .066) ** 2)); part('ca_cluster_lens', wrap(g, dome, .02, .012), loft([[C.p(a, b, LD(b) + d) for a, b in lens_ol(e)] for e, d in ((-.0008, .0004), (.0016, .0004), (.0020, -.0030), (.0004, -.0030))], 'natural_plastic', 'fr', False, True))
    # white case with the two feet below and the ears at the sides; board on its back
    bk = offp(plate_ol, -.0006); q = lambda e: offp(plate_ol, e); cs = [[C.p(a, b, d) for a, b in q(e)] for d, e in ((-.0050, .0004), (-.0340, .0002), (-.0360, -.0030), (-.0560, -.0060), (-.0560, -.0074), (-.0350, -.0046), (-.0330, -.0014), (-.0050, -.0012))]; ca = [loft(cs, 'white_plastic', 'cs', False, True)]
    for s in (-1, 1): ca += [C.plate(rr(min(s * .0640, s * .1035), -.0830, max(s * .0640, s * .1035), -.0505, .003, 3), .0025, -.0200, 'white_plastic', [(s * .0745, -.0711, .0032), oval(s * .0955, -.0711, .0080, .0050, 5)], .0006), C.plate(rr(min(s * .1220, s * .1520), .0300, max(s * .1220, s * .1520), .0420, .002, 2), .0025, -.0220, 'white_plastic', [(s * .1440, .0360, .0026)], .0005)]
    part('ca_cluster_case', *ca, *[screw(C.p(s * .1440, .0360, -.0206), C.w, .0040, .014, 'zinc_yellow') for s in (-1, 1)], *[screw(C.p(s * .0745, -.0711, -.0186), C.w, .0044, .014, 'zinc_yellow') for s in (-1, 1)])
    il = [(-.1000, -.0300), (.1000, -.0300), (0, .0120), (-.0300, -.0370), (.0300, .0300), (-.1200, .0060)]; LP = dict(charge=(-.0084, -.0040), mil=(.0084, -.0040), brake=(-.0084, -.0175), belt=(.0084, -.0175), beam=(-.0720, .0170) if LATE else RW['a'], abs=(-.0750, -.0250), airbag=(-.0560, -.0250), washer=(.0560, -.0250) if LATE else RW['b'], hold=(.0750, -.0250), turn_l=RW['turn_l'], turn_r=RW['turn_r'])
    pc = [C.plate(offp(plate_ol, -.0062), .0016, -.0580, 'pcb', [], .0002, 1)] + [C.lines([[(a, b), (a, b - .006), (a * .6, b - .012), (a * .6, .010)]], 0, 0, -.05895, 1, .0014, 'copper') for a, b in il[:4]]
    for s in (-1, 1): F = C.sub(s * .062, .020, -.0588); pc.append(plug(F.p(0, 0, -.0065), -F.w, F.v, .044, .013, .012, 12))
    pc += [C.plate(rr(a - w / 2, b - h / 2, a + w / 2, b + h / 2, .001), t, -.0590 - t / 2, B_, bevel=.0004) for a, b, w, h, t in ((0, -.030, .020, .020, .0022), (.030, -.030, .010, .008, .0016), (-.105, -.010, .012, .012, .0100))]; part('ca_cluster_circuit', *pc)
    def lampb(x, y, big=0): return [C.lathe([(-.0010, .0052), (.0020, .0052), (.0020, .0032), (.0080, .0030), (.0080, 0)], x, y, -.0572, 'gauge_face', 18), C.lathe([(.0080, .0022), (.0130, .0023), (.0160, .0016), (.0168, 0)], x, y, -.0572, 'glass_clear', 14), tube([C.p(x - .0011, y, -.0484), C.p(x - .0008, y, -.0436), C.p(x + .0008, y, -.0436), C.p(x + .0011, y, -.0484)], .00018, 'filament', 6)]
    for i, (a, b) in enumerate(il[:4]): part(f'ca_cluster_bulb_{i + 1}', *lampb(a, b, 1))
    def face(c, r, sc, holes=()): return [C.plate(circ(r, *c, 72), .0010, FACE - .0005, GF, list(holes), .0001, 1)] + [C.lathe([(0, .0019), (.0008, .0017), (.0012, .0010), (.0012, 0)], c[0] + a, c[1] + b, FACE, 'black_paint', 14) for a, b in sc]
    def tx(t, x, y, z, mt=None): o = C.text(t, x, y, z, m, mt or GM, wide=1.12); v = C.p(x, y, m); [setattr(k, 'co', k.co + C.u * ((k.co - v).dot(C.v) * .20)) for k in o.data.vertices]; return o      # leaning figures
    # rev counter
    Q = [tick(TA, interp(RPM, k * 100), .0392 if k % 10 == 0 else .0412 if k % 5 == 0 else .0420, .0445, .0014 if k % 10 == 0 else .0008 if k % 5 == 0 else .0005) for k in range(81)]
    o = face(TA, .0462, [(-.0158, -.0005), (.0158, -.0005)]) + [C.quads(Q, m, GM)]
    if LATE: o.append(C.quads([[polar(TA, r, interp(RPM, 7000 + 125 * k + j)) for r, j in ((.0412, 8), (.0445, 8), (.0445, 117), (.0412, 117))] for k in range(8)], m + .0001, 'needle'))
    else:                                                         # field with fine stripes from 7,000 to 8,000
        a0, a1 = interp(RPM, 7000), interp(RPM, 8000)
        for k in range(18):
            y = polar(TA, .0445, a0)[1] - .0009 - k * .00142; e = [x for x in np.arange(TA[0] + .018, TA[0] + .0445, .0003) if a1 <= math.degrees(math.atan2(y - TA[1], x - TA[0])) <= a0 and .0265 <= math.hypot(x - TA[0], y - TA[1]) <= .0445]
            if len(e) > 2: o.append(C.quads([[(min(e), y - .0004), (max(e), y - .0002), (max(e), y + .0006), (min(e), y + .0004)]], m - .0002, 'lens_amber'))
    for k in range(9): o.append(tx(str(k), *polar(TA, .0338, interp(RPM, k * 1000)), .0072))
    o += ([tx('MAZDASPEED', TA[0] + .0005, TA[1] - .0150, .0042), tx('x1000r/min', TA[0] + .0005, TA[1] - .0208, .0042)] if TURBO else [tx('x1000r/min', TA[0] + .0005, TA[1] - .0208, .0042)]) + movement(TA, .070, .056, .026); part('ca_tach', *o)
    def ndl(c, deg, ln, r, wd, tail):
        F = C.sub(c[0], c[1], FACE, deg); d = .0052; o = [F.plate([(.0, -wd / 2), (ln, -wd * .38), (ln, wd * .38), (.0, wd / 2)], .0010, d, GR, bevel=.0002, seg=1)]
        if tail: o.append(F.plate([(-tail, -wd * .75), (0, -wd * .75), (0, wd * .75), (-tail, wd * .75)], .0010, d, GR, bevel=.0002, seg=1))
        return o + [F.lathe([(.0030, r * .85), (.0032, r), (.0078, r), (.0086, r - .0008), (.0088, r - .002), (.0084, 0)], material='gauge_face', seg=40)]
    part('ca_tach_needle', *ndl(TA, 219, .0410, .0086, .0020, .0170))
    # speedometer, driven by a signal, no cable
    Q = [tick(SP, interp(MPH, v), .0392 if v % 20 == 0 else .0404 if v % 10 == 0 else .0422, .0445, .0014 if v % 20 == 0 else .0011 if v % 10 == 0 else .0006) for v in np.arange(0, 151, 2.5) for v in (float(v),)]
    o = face(SP, .0462, [(-.0158, -.0005), (.0158, -.0005)]) + [C.quads(Q, m, GM)] + [tx(str(v), *polar(SP, .0325, interp(MPH, v)), .0066) for v in range(0, 141, 20)] + [tx(str(v), *polar(SP, .0215 if v < 250 else .02, interp(MPH, v * .621371)), .0040) for v in range(20, 241, 20)] + [C.quads([tick(SP, interp(MPH, v * .621371), .0258, .0270, .0005) for v in range(10, 241, 10)], m, GM), tx('km/h', SP[0] - .0010, SP[1] - .0165, .0030), tx('mph', SP[0] - .0010, SP[1] - .0205, .0044)] + movement(SP, .066, .056, .026); part('ca_speedo', *o)
    part('ca_speedo_needle', *ndl(SP, 219, .0410, .0086, .0020, .0170))
    # distance display and its knob
    part('ca_odometer', C.plate(rr(-.0230, -.0418, .0230, -.0326, .0022), .0030, -.0080, 'natural_plastic', bevel=.0005), C.plate(rr(-.0205, -.0402, .0205, -.0342, .0004, 1), .0004, -.0063, 'primer_olive', bevel=.0001, seg=1), C.text('040512', -.0085, -.0372, .0046, -.0059, 'gauge_face'), C.text('TRIP A', .0135, -.0372, .0024, -.0059, 'gauge_face'), C.plate(rr(-.0220, -.0408, .0220, -.0336, .001), .0460, -.0330, B_, bevel=.0006))
    part('ca_trip_knob', C.lathe([(-.0560, .0014), (-.0040, .0014), (-.0040, .0026), (.0190, .0026), (.0198, .0020), (.0198, 0)], *KN, .0, B_, 20)); part('ca_knob_grommet', C.lathe([(-.0050, .0086), (.0020, .0086), (.0034, .0076), (.0034, .0044), (.0010, .0032), (-.0050, .0032)], *KN, LD(KN[1]) + .0010, 'rubber', 28, True))
    # small gauges
    def small(key, c, r, L_, H_, icon, ia, ib, k, marks, a0, a1, R=(.0165, .0190)):
        h = HUB[key]; Q = [tick(h, a0 + (a1 - a0) * f, R[0] if big else R[0] + .0009, R[1], .0016 if big else .0008) for f, big in marks]
        return face(c, r, [(-.0150 * r / .0222, -.0075), (.0150 * r / .0222, -.0075)] if key != 'oi' else [(-.0148, -.0070), (.0148, -.0070)]) + [C.quads(Q, m, GM), tx(L_, c[0] - r * .70, c[1] + .0012, .0042), tx(H_, c[0] + r * .70, c[1] + .0012, .0042), C.lines(icon, c[0] + ia, c[1] + ib, m, k, .0005, GM)] + movement(c, r * 1.4, r * 1.3, .020, h)
    f5 = [(0, 1), (.25, 0), (.5, 1), (.75, 0), (1, 1)]
    part('ca_fuel_gauge', *small('fu', FU, .0222, 'E', 'F', I_FUEL, .0010, .0062, .0066, f5, 128, 52)); part('ca_fuel_needle', *ndl(HUB['fu'], 128, .0185, .0068, .0017, 0))
    t = small('te', TE, .0222, 'C', 'H', I_TEMP, -.0005, .0075, .0060, [(0, 1), (1, 1)], 134, 46); h = HUB['te']; t.append(C.quads([[polar(h, r, 134 - 88 * (k + i) / 24) for r, i in ((.0188, 0), (.0193, 0), (.0193, 1), (.0188, 1))] for k in range(24)], m, GM)); part('ca_temp_gauge', *t); part('ca_temp_needle', *ndl(h, 134, .0185, .0068, .0017, 0))
    part('ca_oil_gauge', *small('oi', OI, .0217, 'L', 'H', I_OIL, 0, .0040, .0054, [(0, 1), (.36, 0), (.68, 0), (1, 1)], 130, 50)); part('ca_oil_needle', *ndl(HUB['oi'], 130, .0190, .0068, .0017, 0))
    # warning lamps: dark until lit
    dark = lambda ol, d=-.0036: C.plate(ol, .0010, d, G_, bevel=.0002, seg=1); part('ca_lamp_window', dark(offp(ccw(SQ), .0010))); g = -.0029
    def lamp_(pid, L=None, k=.0060, txt=(), face_=False, w=.0006):
        a, b = LP[pid]; d = m + .0008 if face_ else g; o = [] if abs(a) < .012 else [dark(circ(.0072, a, b))] if not face_ else [C.plate(circ(.0050, a, b), .0006, FACE + .0004, G_, bevel=.0001, seg=1)]
        if L: o.append(C.lines(L, a, b, d + .0002, k, w, 'lens_clear'))
        for s, y, z in txt: o.append(C.text(s, a, b + y, z, d + .0002, 'lens_clear'))
        part('ca_lamp_' + pid, *o, *lampb(a, b))
    lamp_('charge', I_BATT, .0058); lamp_('mil', I_MIL, .0058, [('CHECK', -.0046, .0024)]); lamp_('brake', I_BRAKE, .0058, [('BRAKE', -.0052, .0026)]); lamp_('belt', I_BELT, .0078)
    if LATE: lamp_('beam', I_HI, .0044, face_=True); lamp_('washer', I_WASH, .0056, face_=True)
    else: lamp_('beam', I_HI, .0052); lamp_('washer', I_WASH, .0074)
    lamp_('abs', None, txt=[('ABS', 0, .0036)], face_=True); lamp_('airbag', None, txt=[('AIR', .0017, .0030), ('BAG', -.0017, .0030)], face_=True); lamp_('hold', None, txt=[('HOLD', 0, .0030)], face_=True)
    for s, n_ in ((-1, 'turn_l'), (1, 'turn_r')): lamp_(n_, [[(x * -s, y) for x, y in I_ARROW + I_ARROW[:1]]], .0090, w=.0010)
    hood()
def hood():
    """Shroud over the dials, clipped into the pad's opening: it runs on from the pad, rises to a lip nearer to the driver and turns in to the glass."""
    top_ = []
    for x, b in [tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in RIM], 4)]: q = S(x, b, -.0004) - C.at; top_.append((q.dot(C.u), q.dot(C.v), q.dot(C.w)))
    e0, e1 = top_[0], top_[-1]; low = [(lerp(e0[0], e1[0], k / 12), lerp(e0[1], e1[1], k / 12) - .004, lerp(e0[2], e1[2], k / 12)) for k in range(1, 12)]; n = 144
    O_ = spin(top_ + low, n); I_ = spin([(a, b, LD(b) + .0020) for a, b in lens_ol(-.0010)], n); lipd = lambda b: .0270 + .0310 * ss((b + .050) / .110); Lp = spin([(a * 1.030, b * 1.06 + (.0035 if b > 0 else -.0065), lipd(b)) for a, b in lens_ol(.0045)], n); mix_ = lambda A, B, t, e=0, z=0: [(lerp(a[0], b[0], t) * (1 + e), lerp(a[1], b[1], t) * (1 + e), lerp(a[2], b[2], t) + z) for a, b in zip(A, B)]
    out = [[(a * .985, b * .985, d - .012) for a, b, d in O_], O_, mix_(O_, Lp, .30, .030), mix_(O_, Lp, .62, .035), mix_(O_, Lp, .88, .018), Lp, mix_(Lp, I_, .10, -.006, .0010), mix_(Lp, I_, .35), mix_(Lp, I_, .7), I_]; T_ = .0022
    # second skin, set off along the surface's own direction
    P = [[C.p(*p) for p in r] for r in out]; inn = []
    for i, r in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; inn.append([r[j] - (b[j] - a[j]).cross(r[(j + 1) % n] - r[j - 1]).normalized() * T_ for j in range(n)])
    s = 1 if (inn[5][36] - P[5][36]).dot(C.v) < 0 else -1; inn = inn if s > 0 else [[p * 2 - q for p, q in zip(r, t)] for r, t in zip(P, inn)]
    hd = fix_normals(loft(P + inn[::-1], B_, 'hd', False, True))
    room = lambda e: [loft([[W.p(a, b, d) for a, b in [(-.0700 - e, -.20), (.0700 + e, -.20), (.0700 + e, .030), (.0520 + e, .0560 + e), (-.0520 - e, .0560 + e), (-.0700 - e, .030)]] for d in (-.30, -.02)], B_)]
    hd = neat(hd, room)
    # between the glass and the column cover it goes on as a flat strip; at both sides it bends down to the hood's cut edge
    HY = [.8668, .8700, .8750, .8800, .8850, .8900, .8950, .9000]; HZ_ = [.7530, .7524, .7503, .7480, .7468, .7448, .7392, .7322]; MZ = [.7532, .7536, .7540, .7544, .7548, .7552, .7556, .7560]; sr = []
    for k in range(37):
        dx = -.0715 + .143 * k / 36; w = ss((abs(dx) - .046) / .020); t_ = [V((.346 + dx, a, lerp(m_, h - .0002, w))) for a, h, m_ in zip(HY, HZ_, MZ)]; sr.append(t_ + [p - V((0, 0, .0018)) for p in t_[::-1]])
    part('ca_meter_hood', hd, fix_normals(loft(sr, B_, 'st')), *[box(S(x, b) + V((0, .010, -.012)), (.014, .018, .005), B_, .001) for x, b in ((.445, .190), (.250, .195))])

# --- switches: fog lamps, cruise control and dimmer left of the wheel, mirrors right of the ignition lock, bonnet release below
def g_switch():
    G = G_
    at = sw_at
    def body(F, w, a=0): return [F.plate(rr(a - w / 2 + .0015, -.0160, a + w / 2 - .0015, .0160, .002), .0270, -.0230, B_, bevel=.001), plug(F.p(a, 0, -.0420), -F.w, F.v, .018, .013, .012, 6)]
    F = at('fog'); frame = lambda: F.plate(rr(-.0228, -.0182, .0228, .0182, .0035, 4), .0100, -.0060, B_, [rr(-.0212, -.0166, -.0006, .0166, .0022, 3), rr(.0006, -.0166, .0212, .0166, .0022, 3)], .0008)
    def push(a, *mark): return [F.plate(rr(a - .0098, -.0161, a + .0098, .0161, .0022, 4), .0100, -.0042, G, bevel=.0014, seg=3), F.plate(rr(a - .0042, .0108, a + .0042, .0120, .0004, 1), .0003, .0010, 'lens_amber', bevel=.0001, seg=1), *mark]
    part('ca_switch_fog', frame(), *push(-.0109, F.lines([[(x - .1, y) for x, y in l] for l in I_BEAM] + [[(.32, y), (.95, y - .20)] for y in (-.24, 0, .24)] + [[(.66, .42), (.58, .20), (.70, 0), (.58, -.22), (.68, -.50)]], -.0109, -.0010, .0010, .0062, .0006)), *body(F, .0200, -.0109))
    if not LATE:      # 1999-2000: fog lamps were an extra; without them a smooth cap sits here, as on Mazda's blank switch B481-55-225. It brings the frame that the cruise switch sits in
        part('ca_switch_fog_blank', frame(), F.plate(rr(-.0109 - .0098, -.0161, -.0109 + .0098, .0161, .0022, 4), .0100, -.0042, G, bevel=.0014, seg=3), F.plate(rr(-.0109 - .0085, -.0140, -.0109 + .0085, .0140, .002), .0120, -.0140, B_, bevel=.0005))
    part('ca_switch_cruise', *push(.0109, F.text('CRUISE', .0109, .0006, .0036, .0010), F.text('MAIN', .0109, -.0040, .0036, .0010)), *body(F, .0200, .0109))
    F = at('dim'); wh = [cyl(F.p(.0050, 0, -.0060), F.p(.0165, 0, -.0060), .0112, G, 44, bevel=.0006)] + [box(F.p(.01075, .0112 * math.sin(t), -.0060 + .0112 * math.cos(t)), (.0105, .0007, .0007), G, 0, rot=Matrix.Rotation(-t, 3, 'X')) for t in (k * TAU / 44 for k in range(44))]
    part('ca_switch_dimmer', F.plate(rr(-.0228, -.0182, .0228, .0182, .0035, 4), .0100, -.0060, B_, [rr(-.0212, -.0166, .0212, .0166, .0022, 3)], .0008), F.plate(rr(-.0210, -.0164, .0210, .0164, .0020, 3), .0040, -.0030, G, [rr(.0036, -.0128, .0180, .0128, .0014, 2)], .0006), F.lines(I_BULB, -.0092, -.0010, -.0008, .0105, .0008), F.plate(rr(-.0205, -.0155, .0205, .0155, .002), .0220, -.0290, B_, bevel=.001), plug(F.p(0, 0, -.0450), -F.w, F.v, .022, .013, .012, 4)); part('ca_dimmer_wheel', *wh)
    F = MIR; o = [F.plate(rr(-.0225, -.0235, .0225, .0235, .0060, 5), .0034, .0010, B_, [rr(-.0165, -.0165, .0165, .0075, .0035, 4), rr(-.0125, .0112, .0125, .0182, .0016, 2)], .0012, 3), F.plate(rr(-.0195, -.0205, .0195, .0205, .003), .0240, -.0135, B_, [rr(-.0168, -.0168, .0168, .0078, .0035, 4)], .001), F.plate(rr(-.0195, -.0205, .0195, .0205, .003), .0016, -.0260, B_, bevel=.0004), F.text('L', -.0165, .0147, .0042, .0029), F.text('R', .0165, .0147, .0042, .0029), plug(F.p(0, 0, -.0330), -F.w, F.v, .022, .012, .010, 6)]; part('ca_switch_mirror', *o)
    sq = lambda w, h, k: [(a * k, -.0045 + b * k) for a, b in rr(-w, -h, w, h, .0035, 4)]; part('ca_mirror_pad', loft([[F.p(a, b, d) for a, b in sq(.0156, .0111, k)] for d, k in ((-.0060, 1), (.0030, 1), (.0046, .95), (.0050, .85), (.0036, .55), (.0032, .15))], G), *[F.quads([[(x * .0105 - .0012 * abs(y), -.0045 + y * .0078 - .0010 * abs(x)), (x * .0105 + .0012 * abs(y), -.0045 + y * .0078 + (.0010 if x else 0)), (x * .0125, -.0045 + y * .0092)]], .0050, 'lens_clear') for x, y in ((-1, 0), (1, 0), (0, 1), (0, -1))]); part('ca_mirror_selector', F.plate(rr(-.0040, .0118, .0025, .0176, .001, 2), .0070, .0022, G, bevel=.0014, seg=2))
    F = Frame(L(.557, .247), 30); part('ca_hood_release', F.plate(rr(-.0300, -.0110, .0300, .0045, .003, 4), .0070, .0045, B_, bevel=.002, seg=3), box(F.p(0, .001, -.010), (.016, .036, .0025), 'steel_dark', .0008), F.lines([[(-.6, -.12), (-.6, .05), (-.3, .1), (.35, .1), (.55, .05), (.62, -.12), (-.6, -.12)], [(-.25, .12), (.3, .42)]], 0, -.0035, .0082, .0085, .0008), tube(spath([F.p(0, .002, -.020), F.p(-.004, .010, -.040), (.570, .765, .640), (.590, .690, .645), (.602, .600, .650), (.602, FIREWALL_Y + .012, .650)], 6), .0030, 'hose', 10))

# --- steering column: covers, levers, combination switch and lock on the same column as before; the lock stands 13 mm higher in the photos
KY.at = W.p(.0880, -.0420, -.1480)
g_column_ = g_column
def g_column():
    """The lock sits higher here, so the arm between lock and clamp comes closer to the column: it is hollowed out round the tube."""
    keep = part
    def part_(pid, *objs, **k):
        if pid == 'ca_ignition_lock':
            objs = [(apply(o), o)[1] for o in objs]; ax = W.p(0, 0, 0); near = lambda o: any((v.co - ax).cross(W.w).length < .0230 for v in o.data.vertices)
            objs = [neat(o, lambda e: [W.cyl(0, 0, -.30, -.05, .0230 + e, 'cast_alu', 64)]) if near(o) else o for o in objs]
        return keep(pid, *objs, **k)
    globals()['part'] = part_; g_column_(); globals()['part'] = keep
COLT[:] = [[-.2130, .066, .088, -.106, .049, .084], [-.195, .067, .092, -.104, .051, .084], [-.175, .068, .097, -.100, .053, .082], [-.150, .068, .096, -.092, .055, .078], [-.125, .067, .090, -.083, .055, .072], [-.100, .064, .079, -.073, .054, .066], [-.075, .061, .066, -.064, .053, .062], [-.058, .060, .061, -.057, .052, .060], [-.0525, .059, .060, -.055, .0505, .059], [-.050, .0565, .0575, -.0525, .048, .0565]]

# --- steering wheel: Nardi, leather on an aluminium frame, three spokes, a loose cover with the air bag in the middle; outlines from a frontal photo through its solved camera
_CV = [(0, .0600), (.0360, .0572), (.0660, .0490), (.0850, .0435), (.0945, .0275), (.1020, .0050), (.1030, -.0130), (.0950, -.0215), (.0798, -.0312), (.0600, -.0490), (.0460, -.0700), (.0385, -.0900), (.0355, -.1015), (.0180, -.1040), (0, -.1045)]
def cover_ol(e=0): P = [_CV[0]] + [tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in _CV], 4)][1:]; return offp(ccw(P + [(-a, b) for a, b in P[-2:0:-1]]), e)
def cdome(a, b): return .0120 + .0120 * max(0, 1 - (a / .118) ** 2) * max(0, 1 - ((b + .012) / .115) ** 2) ** .8
def g_wheel():
    R0 = .1692; n, m = 144, 20; B = 'vinyl_dash'; rs = .0152
    def fat(t): a = math.degrees(t) % 360; x = abs(((a + 90) % 360) - 180); return rs + .0010 * (ss((x - 26) / 14) - ss((x - 66) / 12))      # a little fuller at ten and two
    rim = new('rim', [W.p(math.cos(TAU * i / n) * (R0 + fat(TAU * i / n) * math.cos(TAU * j / m)), math.sin(TAU * i / n) * (R0 + fat(TAU * i / n) * math.cos(TAU * j / m)), fat(TAU * i / n) * math.sin(TAU * j / m)) for i in range(n) for j in range(m)], [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)], B)
    def slab(P): return loft([[W.p(a + wa * hw * math.copysign(abs(math.cos(q)) ** .6, math.cos(q)), b + wb * hw * math.copysign(abs(math.cos(q)) ** .6, math.cos(q)), d + hd * math.copysign(abs(math.sin(q)) ** .7, math.sin(q))) for q in (TAU * j / 32 for j in range(32))] for a, b, wa, wb, hw, hd, d in P], B)
    curve = lambda P, k=6: [tuple(v) for v in _cr(P, k)]; o = [rim]
    for sp in ([(-.1700, .0000, 0, 1, .0620, .0118, 0), (-.1610, .0000, 0, 1, .0430, .0136, .0004), (-.1510, .0002, 0, 1, .0310, .0142, .0010), (-.1330, -.0040, 0, 1, .0322, .0150, .0014), (-.1140, .0040, 0, 1, .0335, .0170, .0010), (-.0820, .0070, 0, 1, .0370, .0170, -.0010)], [(.1700, .0000, 0, 1, .0620, .0118, 0), (.1610, .0000, 0, 1, .0430, .0136, .0004), (.1510, .0002, 0, 1, .0310, .0142, .0010), (.1330, -.0040, 0, 1, .0322, .0150, .0014), (.1140, .0040, 0, 1, .0335, .0170, .0010), (.0820, .0070, 0, 1, .0370, .0170, -.0010)], [(0, -.1700, 1, 0, .0640, .0118, 0), (0, -.1610, 1, 0, .0460, .0136, .0004), (0, -.1530, 1, 0, .0355, .0142, .0008), (0, -.1390, 1, 0, .0308, .0150, .0010), (0, -.1200, 1, 0, .0330, .0160, .0010), (0, -.0880, 1, 0, .0390, .0165, -.0010)]):
        x = slab(curve(sp)); o.append(neat(x, lambda e: [loft([[W.p(a, b, d) for a, b in cover_ol(q + e)] for d, q in ((-.05, -.0050), (-.022, -.0046), (-.010, -.0010), (-.004, .0016), (.05, .0016))], B)]))      # cut off square where the cover begins
    part('ca_wheel', *o, smooth=60)
    st_ = []
    for a0, a1 in ((18, 162), (200, 250), (290, 340)):
        N_ = int((a1 - a0) / 1.65)
        for i in range(N_ + 1): t = math.radians(a0 + (a1 - a0) * i / N_); ri = R0 - fat(t) + .0003; t2 = t + math.radians(.9); st_.append(tube([W.p(math.cos(t) * ri, math.sin(t) * ri, -.0028), W.p(math.cos(t2) * ri, math.sin(t2) * ri, .0028)], .0005 if TURBO else .0004, 'mark_red' if TURBO else 'black_paint', 5))
    part('ca_wheel_stitching', *st_)
    # aluminium frame: plate with the hub, two side arms, one down; steel ring in the rim
    A = 'cast_alu'; o = [tube([W.p(math.cos(TAU * k / 72) * R0, math.sin(TAU * k / 72) * R0, 0) for k in range(72)], .0055, 'steel', 10, closed=True), W.lathe([(-.046, .0108), (-.046, .0165), (-.036, .0180), (-.024, .0190), (-.022, .0175), (-.022, .0150), (-.034, .0140), (-.034, .0108)], material=A, closed=True)]
    pl = round_poly([(-.0550, .0350), (.0550, .0350), (.0550, .0190), (.0400, .0060), (.0330, -.0180), (.0280, -.0420), (.0280, -.0570), (-.0280, -.0570), (-.0280, -.0420), (-.0330, -.0180), (-.0400, .0060), (-.0550, .0190)], .004, 3); o.append(W.plate(pl, .0060, -.0270, A, [circ(.0150, n=36), oval(0, .0245, .0140, .0100, 5), rr(-.0150, -.0420, .0150, -.0220, .003, 3), (.0165, .0220, .0040), (-.0165, -.0145, .0040)], .0010))
    for P in ([(-.036, .006, -.0265), (-.070, .008, -.0220), (-.108, .004, -.0100), (-.150, 0, -.0010), (-.1692, 0, 0)], [(.036, .006, -.0265), (.070, .008, -.0220), (.108, .004, -.0100), (.150, 0, -.0010), (.1692, 0, 0)], [(0, -.046, -.0265), (0, -.080, -.0220), (0, -.112, -.0100), (0, -.150, -.0010), (0, -.1692, 0)]): o.append(sweep(spath([W.p(*p) for p in P], 5), (.0170, .0085), A, 14, up=W.w, p=4))
    part('ca_wheel_armature', *o); part('ca_wheel_nut', W.lathe([(-.0338, .0066), (-.0338, .0135), (-.0325, .0135), (-.0325, .0066)], material='zinc_yellow', closed=True, seg=32), loft([[W.p(math.cos(TAU * k / 6) * q_, math.sin(TAU * k / 6) * q_, d) for k in range(6)] for q_, d in ((.0125, -.0325), (.0125, -.0232), (.0117, -.0224))], 'zinc_yellow'))
    # dish behind the hub
    N_ = 96; R1 = spin(cover_ol(-.0030), N_); ci = [(math.cos(TAU * k / N_) * .0470, math.sin(TAU * k / N_) * .0470) for k in range(N_)]; ringd = lambda f, d, e: [W.p(lerp(a[0], b[0], f) * (1 - e / .06), lerp(a[1], b[1], f) * (1 - e / .06), d) for a, b in zip(R1, ci)]
    BK = [(W.p(s_ * .0800, -.0290, -.0262), (W.u * (s_ * .86) - W.v * .20 - W.w * .46).normalized()) for s_ in (1, -1)]
    bk_ = loft([ringd(f, d, e) for f, d, e in ((0, -.0100, 0), (.06, -.0220, 0), (.45, -.0340, 0), (1, -.0400, 0), (1, -.0385, .0018), (.47, -.0322, .0018), (.09, -.0206, .0018), (.03, -.0100, .0018))], B_, 'bk', False, True)
    for p_, n_ in BK: cut(bk_, [cyl(p_ - n_ * .020, p_ + n_ * .020, .0086, B_, 32, bevel=0)])
    part('ca_wheel_back', bk_)
    part('ca_airbag_driver_bolts', *[q for p_, n_ in BK for q in (lathe([(-.0060, .0066), (-.0010, .0066), (-.0004, .0082), (.0006, .0082), (.0012, .0074), (.0014, 0)], p_, n_, 32, B_), bolt(p_ - n_ * .0150, n_, .006, .0150))])
    # horn contacts: the whole cover is the button. Two sprung plates above, one below, joined by strips
    Z = 'zinc'; o = [W.plate(round_poly([(-.0300, -.0400), (.0300, -.0400), (.0360, -.0450), (.0250, -.0590), (-.0250, -.0590), (-.0360, -.0450)], .003, 3), .0012, -.0170, Z, [(-.0205, -.0490, .0030), (.0205, -.0490, .0030)], .0003, 1)]
    for s in (-1, 1): o += [W.plate(round_poly([(s * .0350, .0160), (s * .0560, .0200), (s * .0560, .0350), (s * .0380, .0380)][::s], .004, 3), .0012, -.0170, Z, [(s * .0470, .0270, .0030)], .0003, 1), sweep(spath([W.p(s * .0480, .0190, -.0170), W.p(s * .0485, -.0050, -.0175), W.p(s * .0400, -.0330, -.0175), W.p(s * .0330, -.0450, -.0170)], 5), (.0060, .0010), Z, 8, up=W.w, p=6)]
    for a, b in ((-.0470, .0270), (.0470, .0270), (-.0205, -.0490), (.0205, -.0490)): o += [spring(W.p(a, b, -.0235), W.p(a, b, -.0178), .0068, .0009, 2.5, 'steel', 8), W.lathe([(-.0162, .0031), (-.0162, .0080), (-.0148, .0080), (-.0148, .0031)], a, b, 0, B_, 24, True), screw(W.p(a, b, -.0146), W.w, .0055, .0150, 'zinc_yellow')]
    o += [tube(spath([W.p(.0470, .0300, -.0182), W.p(.0540, .0050, -.0205), W.p(.0350, -.0240, -.0215), W.p(.0100, -.0320, -.0270), W.p(.0120, -.0300, -.0400)], 6), .0010, 'wire_G/O', 8)]; part('ca_horn_contacts', *o)
    # cover with the round field in the middle
    pad = wrap(flat(cover_ol(), .0300, 0, bevel=.0070, seg=5), lambda a, b, d: W.p(a, b, d - .0022 + (cdome(a, b) - .0098) * max(0, min(1, (d + .015) / .030))), .010, .010); on = lambda a, b, e=0: W.p(a, b, cdome(a, b) + .0030 + e)
    def hollow(e):      # room for the bag, notches for the arms of the frame, holes for the two bolts
        q = [wrap(flat(cover_ol(-.0026 - e), .0400, 0, bevel=.0004), lambda a, b, d: W.p(a, b, (cdome(a, b) - .0012 - e) if d > 0 else -.0400), .010, .010)]
        q += [W.plate(rr(*z, .002), .0240, -.0180, B, bevel=.0004) for z in ((.0600 - e, -.0060, .1150, .0190 + e), (-.1150, -.0060, -.0600 + e, .0190 + e), (-.0105 - e, -.1150, .0105 + e, -.0700))]; return q + [cyl(p_ - n_ * .030, p_ + n_ * .010, .0072 + e, B, 28, bevel=0) for p_, n_ in BK]
    o = [neat(pad, hollow)]
    o += [tube([on(.0425 * math.cos(t), .0425 * math.sin(t), .0002) for t in (TAU * k / 80 for k in range(80))], .0013, B, 8, closed=True), wrap(flat(circ(.0400, n=72), .0016, 0, bevel=.0006), lambda a, b, d: on(a, b, d - .0002 - .0012 * ss((math.hypot(a, b) - .020) / .018)), .008, .008), *([] if LATE else [wrap(flat(circ(.0190, n=56), .0030, 0, bevel=.0010), lambda a, b, d: on(a, b, d + .0010), .008, .008)])] + ([wrap(flat(circ(.0011, .0315 * math.cos(t), .0315 * math.sin(t), 14), .0004, 0, material='black_paint', bevel=.0001), lambda a, b, d: on(a, b, d + .0004), .02, .02) for t in (math.radians(30 + 60 * k) for k in range(6))] if not LATE else [tube([on(.0362 * math.cos(t) + .0026 * math.cos(q), .0362 * math.sin(t) + .0026 * math.sin(q), -.0006) for q in (TAU * k / 16 for k in range(16))], .0005, G_, 6, closed=True) for t in (math.radians(z) for z in (35, 90, 145, 215, 270, 325))])
    if LATE:                                                      # the maker's emblem of the nose, 59 mm wide, on a dark ground with a fine net
        w_, h_ = .0590, .0495; el = lambda a, b, m=64: [(a * math.copysign(abs(math.cos(t)) ** .86, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** .86, math.sin(t))) for t in np.linspace(0, TAU, m, endpoint=False)]; zb = lambda a, b: on(a, b, .0006)
        wi = round_poly([(a * w_, c * h_) for a, c in [(-.36, .34), (-.19, .23), (-.06, .15), (0, .05), (.06, .15), (.19, .23), (.36, .34), (.45, .23), (.33, .18), (.19, .09), (.08, -.03), (0, -.18), (-.08, -.03), (-.19, .09), (-.33, .18), (-.45, .23)]], [.001, .003, .002, .001, .002, .003, .001, .001, .003, .003, .0015, .001, .0015, .003, .003, .001], 3)
        o += [wrap(flat(el(w_ / 2 - .0004, h_ / 2 - .0004), .0016, 0, material='black_paint', bevel=.0003), lambda a, b, d: on(a, b, d + .0002), .01, .01), wrap(flat(el(w_ / 2, h_ / 2), .0030, 0, [el(w_ / 2 * .83, h_ / 2 * .845)], material='chrome', bevel=.0007), lambda a, b, d: on(a, b, d + .0006), .01, .01), wrap(flat(wi, .0026, 0, material='chrome', bevel=.0006), lambda a, b, d: on(a, b, d + .0006), .01, .01)]
        e_ = el(w_ / 2 * .825, h_ / 2 * .84); o.append(weave(lambda a, b: on(a, b, .00115), lambda a, b: in_poly(e_, a, b) and not in_poly(wi, a, b), -.03, -.025, .03, .025, W.w, .0012, .0012, .00026, 'grey_plastic'))
    else: o += [wrap(flat(rr(-.0082, -.0118, .0082, .0118, .0016, 3), .0008, 0, material='chrome', bevel=.0002), lambda a, b, d: on(a, b, d + .0028), .01, .01), wrap(flat(rr(-.0074, -.0110, .0074, .0110, .0012, 3), .0008, 0, material='black_paint', bevel=.0002), lambda a, b, d: on(a, b, d + .0030), .01, .01)] + [wrap(text(t, (0, y, 0), z, (1, 0, 0), (0, 1, 0), .0002, 'label_white'), lambda a, b, d: on(a, b, d + .0036), 0, 0) for t, y, z in (('NARDI', .0080, .0030), ('ND', 0, .0090), ('TORINO', -.0080, .0026))]
    o += [wrap(text('SRS AIRBAG', (0, -.0660, 0), .0070, (1, 0, 0), (0, 1, 0), .0004, 'rubber'), lambda a, b, d: on(a, b, d + .0002), 0, 0)]; hn = [[(x * .0105, -.0545 + y * .0105) for x, y in l] for l in I_HORN]; o += [tube([on(a, b, .0002) for a, b in l], .0003, 'rubber', 5) for l in hn]; part('ca_airbag_driver', *o)
    CI = (0, -.0100); sm = lambda e: offp(cover_ol(), e); part('ca_airbag_driver_bag', *[face_out(wrap(flat(sm(-.0190 - .0012 * k), .0052, 0, [circ(.0310, *CI, 48)] if k < 2 else [], material='label_white', bevel=.0024), lambda a, b, d, k=k: W.p(a, b, -.0060 + k * .0052 + d + .0005 * math.sin(a * 190 + k)), .010, .02)) for k in range(3)])
    o = [W.plate(sm(-.0125), .0020, -.0104, 'zinc', [(*CI, .0290)], .0006), W.lathe([(-.0166, 0), (-.0166, .0250), (-.0152, .0282), (-.0134, .0284), (-.0134, .0370), (-.0116, .0370), (-.0116, .0284), (-.0010, .0282), (.0012, .0262), (.0012, 0)], *CI, 0, 'steel', 48)] + [cyl(W.p(*polar(CI, .0276, k * 30), -.0052), W.p(*polar(CI, .0287, k * 30), -.0052), .0018, 'rubber', 10, bevel=0) for k in range(12)]
    o += [nut(W.p(a, b, -.0116), -W.w, .005, 'zinc_yellow') for a, b in ((-.0660, .0270), (.0660, .0270), (-.0200, -.0760), (.0200, -.0760))]; o.append(plug(W.p(0, -.0320, -.0205), -W.w, W.v, .016, .010, .0078, 2, 'wire_Y')); part('ca_airbag_driver_inflator', *o)

# --- passenger's side: lid of the air bag in the pad, glove box
def pass_bag_nb():
    door = slab_on(S, bag_ol(), .0060, -.0026, c=.0024); field = slab_on(S, [(-.3470 + (a + .3470) * .862, .2785 + (b - .2785) * .792) for a, b in bag_ol()], .0050, -.0006, c=.0016); T = text('SRS AIRBAG', (-.4420, -.3730, 0), .0085, (-1, 0, 0), (0, 1, 0), .0004, 'rubber')
    part('ca_airbag_pass_door', door, field, wrap(T, lambda a, b, d: S(a, -b, .0021 + d), 0, 0), *[box(S(x, .1950, -.0075), (.030, .010, .010), B_, .001) for x in (-.27, -.35, -.43)])
    F = Frame((-.3420, .7650, .7650), 52); q = lambda e: rr(-.1250 + e, -.0480 + e, .1250 - e, .0480 - e, .010, 4)
    part('ca_airbag_pass_can', loft([[F.p(a, b, d) for a, b in q(e)] for d, e in ((.0400, 0), (-.0260, 0), (-.0280, .002), (-.0280, .010), (-.0262, .010), (-.0244, .0018), (.0400, .0018))], 'zinc', 'cn', False, True), F.plate(q(.0010), .0018, -.0270, 'zinc', bevel=.0004), *[box((x, .7350, .7272), (.030, .070, .003), 'zinc', .001) for x in (-.41, -.27)], *[loft([[V((x + s, y, z)) for s in (-.012, .012)][::k] for y, z, k in ((.7350, .7300, 1), (.7350, .7400, 1), (.7370, .7400, -1), (.7370, .7300, -1))], 'zinc') for x in (-.41, -.27)])
    e0 = F.p(-.1080, 0, 0); ax = -F.u; part('ca_airbag_pass_inflator', lathe([(-.2160, 0), (-.2160, .0150), (-.2110, .0210), (-.0050, .0210), (0, .0150), (0, 0)], e0, ax, 36, 'steel'), cyl(e0 - ax * .2160, e0 - ax * .2280, .0100, B_, 20), tube(spath([F.p(.1200, 0, 0), F.p(.1340, 0, -.0060), F.p(.1360, 0, -.0240), F.p(.1210, .006, -.0390)], 5), .0035, 'wire_Y', 10), plug(F.p(.1170, .008, -.0430), (.4, .2, -.9), (0, 1, .3), .018, .012, .018, 2, 'wire_Y'))
    part('ca_airbag_pass_bag', *[wrap(flat(q(.0060), .0050, 0, material='label_white', bevel=.0024), lambda a, b, d, k=k: F.p(a, b, .0255 + k * .0050 + d + .0006 * math.sin(a * 160 + k * 2)), .012, .03) for k in range(3)])
    part('ca_airbag_pass_bolts', *[bolt((x, yy, .7258), (0, 0, -1), .008, .012, 'zinc_yellow') for x in (-.41, -.27) for yy in (.717, .753)])
GD = [(-.1915, .0060), (-.5625, .0060), (-.5690, .1500), (-.5650, .3830), (-.1920, .3830), (-.1890, .1500)]
def g_glove():
    pass_bag_nb(); od = round_poly(ccw([(x, b) for x, b in GD]), [.010, .05, .010, .010, .05, .010], 5); hx = -.3790; rc = rr(-.4245, .0600, -.3335, .1500, .0120, 5); th = .0030; dn_ = lambda d: [[L(x, b, d) for x, b in rr(-.4245 + e, .0600 + e, -.3335 - e, .1500 - e, .0120 - e * .5, 5)] for e in (0,)][0]
    bowl = loft([[L(x, b, d) for x, b in rr(-.4245 - o_ + e, .0600 - o_ + e, -.3335 + o_ - e, .1500 + o_ - e, .0120, 5)] for d, e, o_ in ((-.0004, 0, .0012), (-.0100, .0010, .0012), (-.0190, .0060, .0012), (-.0230, .0160, .0012), (-.0250, .0160, .0012), (-.0206, .0044, .0012), (-.0104, -.0008, .0012), (-.0024, -.0018, .0012))], B_, 'bw', False, True)
    F = Frame(L(hx, .105), 0); w_ = (L(hx, .105, 1) - L(hx, .105)).normalized(); F = Frame(L(hx, .105), u=(-1, 0, 0), v=w_.cross(V((-1, 0, 0)))); o = [bent(od, [rc], L, th, -.0015, .014, .011, .0012, material='vinyl_dash'), bowl, F.plate(rr(-.0300, -.0320, .0300, .0320, .004), .0018, -.0240, B_, bevel=.0004)]
    x0, x1 = -.2150, -.5400; BN = [(.9180, .6750), (.9100, .6100), (.8780, .5680), (.8350, .5310), (.7900, .5120), (.7150, .5150), (.7020, .5350), (.7060, .6600), (.7160, .6800)]; k = len(BN)
    bo = fix_normals(new('bin', [V((x, a, b)) for x in (x0, x1) for a, b in BN], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [(k - 1, 0, k, 2 * k - 1), tuple(range(k)), tuple(range(k, 2 * k))], B_)); cn = (sum(p[0] for p in BN) / k, sum(p[1] for p in BN) / k); IN = [(a + math.copysign(.0022, cn[0] - a), b + (math.copysign(.0022, cn[1] - b) if b < .65 else .03)) for a, b in BN]
    ci = fix_normals(new('bi', [V((x, a, b)) for x in (x0 - .0022, x1 + .0022) for a, b in IN], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [(k - 1, 0, k, 2 * k - 1), tuple(range(k)), tuple(range(k, 2 * k))], B_)); cut(bo, [ci]); o.append(bo)
    o[1] = neat(o[1], lambda e: [F.plate(rr(-.0275 - e, .0140 - e, .0275 + e, .0560 + e, .002), .0420, -.0310, B_, bevel=.0003)])      # way for the bolt of the lock
    HP = [(L(x, .3660, -.0100), sg) for x, sg in ((-.2020, 1), (-.5520, -1))]
    o += [cyl(p_ - V((sg * .0030, 0, 0)), p_ + V((sg * .0010, 0, 0)), .0070, B_, 24, bevel=.0008) for p_, sg in HP] + [box(p_ + V((-sg * .0010, .0045, .0005)), (.0040, .0120, .0120), B_, .0008) for p_, sg in HP]; part('ca_glove_box', *o)
    part('ca_glove_latch', F.plate(rr(-.0438, -.0060, .0438, .0402, .0090, 5), .0046, -.0040, B_, bevel=.0016, seg=3), F.plate(rr(-.0400, -.0072, .0400, -.0036, .0010, 2), .0080, -.0060, B_, bevel=.0008), F.lathe([(-.0060, .0088), (-.0010, .0088), (.0002, .0078), (0, 0)], .0280, .0200, -.0008, 'steel_dark', 32), F.quads([[(.0274, .0160), (.0286, .0160), (.0286, .0240), (.0274, .0240)]], -.0004, 'rubber'), box(F.p(0, .0260, -.0160), (.050, .020, .012), B_, .002), box(F.p(0, .0390, -.0340), (.012, .020, .008), 'steel', .001))
    e = F.p(0, .0440, -.0425); part('ca_glove_striker', tube(fillet_path([e + V((-.014, -.022, .012)), e + V((-.014, 0, 0)), e + V((.014, 0, 0)), e + V((.014, -.022, .012))], .004), .0022, 'steel', 10), box(e + V((0, -.028, .014)), (.046, .016, .003), 'steel', .0008))
    part('ca_glove_pins', *[join([cyl(p_ - V((sg * .0060, 0, 0)), p_ + V((sg * .0165, 0, 0)), .0030, 'black_plastic', 20, bevel=.0006), cyl(p_ + V((sg * .0165, 0, 0)), p_ + V((sg * .0185, 0, 0)), .0060, 'black_plastic', 24, bevel=.0005)]) for p_, sg in HP])

# --- console between the seats: corners of the boot, ash tray, window switch and lid from two or three solved photos (2 to 5 mm), the rest from photos of loose consoles; same front screws as before
TT = .4562
if not LATE:
    XR[:] = [(1.000, -.1085), (1.05, -.1000), (1.09, -.0915), (1.1365, -.0835), (1.18, -.0775), (1.233, -.0738), (1.30, -.0735), (1.36, -.0735), (1.44, -.0725), (1.70, -.0715), (1.76, -.0695), (1.78, -.0640), (1.79, -.0540), (1.796, -.0400)]
    XL[:] = [(1.000, .1085), (1.03, .1010), (1.06, .0910), (1.09, .0815), (1.12, .0715), (1.16, .0570), (1.20, .0442), (1.2536, .0335), (1.294, .0270), (1.325, .0270), (1.345, .0330), (1.3645, .0470), (1.389, .0610), (1.4127, .0670), (1.45, .0690), (1.70, .0690), (1.76, .0670), (1.78, .0615), (1.79, .0515), (1.796, .0390)]
    ZT[:] = [(1.000, .5322), (1.06, .5315), (1.15, .5298), (1.20, .5315), (1.26, .5340), (1.330, .5385), (1.36, .5470), (1.40, .5555), (1.45, .5600), (1.72, .5605), (1.745, .5590), (1.770, .5510), (1.790, .5300), (1.796, .5180)]
else:
    XR[:] = [(1.000, -.1085), (1.05, -.1000), (1.09, -.0915), (1.1365, -.0835), (1.18, -.0775), (1.233, -.0740), (1.30, -.0735), (1.36, -.0735), (1.44, -.0725), (1.70, -.0715), (1.76, -.0695), (1.78, -.0640), (1.79, -.0540), (1.796, -.0400)]
    XL[:] = [(1.000, .1085), (1.03, .1010), (1.06, .0910), (1.09, .0815), (1.12, .0715), (1.16, .0570), (1.20, .0440), (1.230, .0390), (1.265, .0410), (1.30, .0490), (1.34, .0580), (1.38, .0635), (1.43, .0675), (1.50, .0690), (1.70, .0690), (1.76, .0670), (1.78, .0615), (1.79, .0515), (1.796, .0390)]
    ZT[:] = [(1.000, .5322), (1.06, .5315), (1.15, .5298), (1.20, .5310), (1.26, .5335), (1.30, .5370), (1.36, .5440), (1.42, .5510), (1.49, .5575), (1.55, .5600), (1.72, .5605), (1.745, .5590), (1.770, .5510), (1.790, .5300), (1.796, .5180)]
XBR[:] = [(y, x - (.0045 if y < 1.7 else .0045)) for y, x in XR]; XBL[:] = [(y, x + .0045) for y, x in XL]
XG[:] = [(1.000, .0985), (1.05, .0810), (1.107, .0665), (1.16, .0490), (1.20, .0400)]
ZL[:] = [(1.000, .5310), (1.02, .5200), (1.045, .4985), (1.06, .4930), (1.10, .4900), (1.13, .4930), (1.155, .5040), (1.175, .5200), (1.195, .5305), (1.21, .5318), (1.23, .5327)]
RD[:] = [(1.000, .006, .005), (1.16, .007, .005), (1.20, .008, .006), (1.33, .009, .008), (1.36, .011, .011), (1.45, .012, .012), (1.77, .012, .012), (1.796, .010, .010)]
WSW = Frame((-.0218, 1.2925, .5365), u=(-1, 0, 0), v=V((0, -1, -.050)).normalized()) if not LATE else Frame((-.0180, 1.2275, .5322), u=(-1, 0, 0), v=V((0, -1, -.030)).normalized())      # opening for the window switch, in the middle of the console's surface
WQ = [(-.0290, -.0265), (.0290, -.0265), (.0315, .0265), (-.0315, .0265)]
SF = lambda y: table(ZT, y)[0]
CUP = ((-.0110, 1.3180), (-.0040, 1.4290))
_lx = lambda y, g: (table(XR, y)[0] + g, table(XL, y)[0] - g)
def cup_ol(k, e=0):
    """Lids of the two cup places: round at the front, square at the rear."""
    y0, y1 = ((1.2700, 1.3645), (1.3785, 1.4865))[k]; c = lambda y: _lx(y, .0125); a0, b0 = c(y0 + .030); a1, b1 = c(y1); return offp(ccw(round_poly([(a0 + .0040, y0), (b0 - .0040, y0), (b1, y1), (a1, y1)], [.030, .030, .007, .007], 8)), e)
def g_console():
    B = B_; v3 = lambda P, z: [V((x, y, z)) for x, y in P]; prism = lambda P, z0, z1: loft([v3(ccw(P), z0), v3(ccw(P), z1)], B)
    Y = sorted({round(1.003 + .0085 * k, 4) for k in range(94)} | {1.1655, 1.18, 1.335, 1.345, 1.762, 1.774, 1.782, 1.788, 1.792, 1.795}); Y = [y for i, y in enumerate(Y) if y <= 1.795 and (i % 2 or not 1.45 < y < 1.75)]
    body = loft([[V((x, y, z)) for x, z in con_sec(y)] for y in Y] + [[V((x * .97, 1.7965, min(z, TR(1.79) + .020))) for x, z in con_sec(1.7955)]], B)
    T_ = .0026; cav = loft([[V((x, 1.003 - .02 if i == 0 else y, z)) for x, z in con_sec(y, T_)] for i, y in enumerate([q for k, q in enumerate(Y) if q < 1.791 and (k % 2 == 0 or 1.16 < q < 1.20)])], B)
    y0, y1 = (1.5000, 1.7120) if LATE else (1.3400, 1.7120); bow = lambda x, q: q + .0110 * (1 - (x / .070) ** 2); ZS_ = .5262; ZB = .4830
    def lidplan(g, a0=None, a1=None, out=0): a0 = y0 if a0 is None else a0; a1 = y1 if a1 is None else a1; ys = [lerp(a0 - g, a1, k / 12) for k in range(13)]; xs = [lerp(-1, 1, k / 14) for k in range(1, 14)]; return [(t1(XR, y) - g - out, y) for y in ys] + [(x * .0705, bow(x * .068, a1) + g) for x in xs] + [(t1(XL, y) + g + out, y) for y in ys[::-1]]
    yb = 1.5120 if LATE else 1.4710
    bo = lambda e: round_poly([(-.0545 - e, yb - e), (.0555 + e, yb - e), (.0555 + e, 1.6230 + e), (.0360 + e, 1.6230 + e), (.0360 + e, 1.6860 + e), (.0330 + e, 1.6950 + e), (-.0320 - e, 1.6950 + e), (-.0390 - e, 1.6860 + e), (-.0390 - e, 1.6480 + e), (-.0545 - e, 1.6480 + e)], .0050, 4)
    fr_ = lambda e: round_poly([(-.0550 - e, 1.3590 - e), (.0300 + e, 1.3590 - e), (.0520 + e, 1.3900 - e), (.0555 + e, 1.4610 + e), (-.0550 - e, 1.4610 + e)], [.016, .012, .020, .008, .008], 5); CC = (-.0020, 1.4150)
    tray = lambda e: rr(-.0592 - e, 1.2005 - e, .0282 + e, 1.2465 + e, .0060 + e, 4)
    wsw = lambda e: loft([[WSW.p(a * k + math.copysign(e, a), b + math.copysign(e, b), d) for a, b in round_poly(WQ, .0085, 5)] for d, k in ((-.0600, 1), (.0300, 1))], B)
    bt = BTN; foot = lambda e: loft([[V((x, y, z)) for x, z in ((FX(y) - w, FZ(y) - .0062 - e), (FX(y) + w, FZ(y) - .0062 - e), (FX(y) + w, .60), (FX(y) - w, .60))] for y, w in [(.95, .0960 + e)] + [(a, b + .0008 + e) for a, b in FHW if a > 1.0] + [(1.1818 + e, .0185 + e)]], B)
    scr = lambda e: [cyl((s * .1200, 1.0146, .4715), (s * (.1078 - e), 1.0146, .4715), .0078 + e, B, 24) for s in (-1, 1)]
    h0, h1 = (1.5250, 1.6640) if LATE else (1.4400, 1.6640); hing = lambda e: [box((-.0600, (h0 + h1) / 2, .5180 - e + .02), (.0150 + 2 * e, h1 - h0 + 2 * e, .040), B, 0)]
    lat = lambda e: [box((.0500, 1.6475, .5150 - e + .02), (.0220 + 2 * e, .0480 + 2 * e, .040), B, 0)]
    lidc = lambda e: prism(lidplan(.0008 + e, out=.012), ZS_ - .0008 - e, .64)
    if not LATE: pk = lambda e: [prism(tray(e), TT - e, .64), prism(fr_(e), ZB - e, .64)]
    else: pk = lambda e: [prism(cup_ol(k, .0008 + e), (.4600, .4740)[k] - e, .64) for k in (0, 1)]
    cav = neat(cav, lambda e: [lidc(T_), prism(bo(.0022), ZB - .0022, .64), *pk(.0022), *scr(.0022), *hing(.0022), *lat(.0022), foot(T_)])
    body = neat(body, lambda e: [move(copy(cav), (e, e * .7, e * 1.3))]); bpy.data.objects.remove(cav); body = neat(body, lambda e: [lidc(0)]); body = neat(body, lambda e: [foot(e)])
    body = neat(body, lambda e: [prism(bo(e), ZB, .64), wsw(e), prism(bt(.0150 + e), .40, .5235 + e), prism(bt(.0038 + e), .50, .60)])      # room for the flange of the boot's ring from below, and the way through for ring and lever
    if not LATE: body = neat(body, lambda e: [prism(tray(e), TT, .64), prism(fr_(e), ZB + .0070, .64)]); body = neat(body, lambda e: [cyl((*CC, ZB), (*CC, ZB + .02), .0405 + e, B, 64, bevel=0), prism(rr(-.0120, 1.455, .0100, 1.475 + e, .002, 2), ZB + .0070, .64)])
    else: body = neat(body, lambda e: [prism(cup_ol(k, .0008 + e), (.4600, .4740)[k], .64) for k in (0, 1)])
    # room for the foot of the gearbox's rubber boot and its two rear bolts
    body = neat(body, lambda e: [prism(rr(-.082, 1.12, .082, 1.1965 + e, .006, 3), .44, TT - .0006)] + [cyl((x, 1.1780, .44), (x, 1.1780, .4625), .0085, B, 28) for x in (-.0415, .0415)])
    for f_ in (scr, hing, lat): body = neat(body, f_)
    SY = 1.2230 if not LATE else 1.2150
    more_ = [lambda e, x=x: prism(oval(x + e, 1.5590, .0100, .0120, 5), ZB - .01, ZB + .01) for x in (-.0350, .0255)] + [lambda e: box((-.0440, 1.6985 + e, .5250), (.0125, .0060, .02), B, 0), lambda e: box((.0520, 1.6475 + e, .5150), (.0070, .0090, .02), B, 0), lambda e: box((.0215, 1.7085 + e, .5250), (.0070, .0032, .02), B, 0), lambda e: prism(rr(-.012, 1.665 + e, .018, 1.690, .003, 3), ZB - .01, ZB + .01)]
    if not LATE: more_.append(lambda e: prism(oval(-.0155 + e, SY, .0100, .0120, 5), TT - .01, TT + .01))
    for f_ in more_: body = neat(body, lambda e: [f_(e)])
    o = [body] + [box((s * .0965, .9955, .5250), (.0215, .0210, .0025), B, .0006) for s in (-1, 1)] + [box((s * .0885, .9760, .5249), (.0140, .0300, .0023), B, .0005) for s in (-1, 1)] + [box((.0437, 1.1600, .5132), (.0120, .0170, .0022), B, .0005)]      # tongues that close the corners beside the foot of the frame
    if not LATE: o.append(lathe([(0, .0300), (.0008, .0300), (.0008, .0312), (0, .0312)], (*CC, ZB - .0002), (0, 0, 1), 56, B, 'rg', True))
    o += [lathe([(-.0030, .0022), (.0004, .0022), (.0004, .0036), (.0020, .0031), (.0024, .0012), (.0016, .0009), (.0016, 0)], (x, y, ZS_ - .0008), (0, 0, 1), 18, 'rubber') for x, y in ((.0615, y0 + (.0350 if LATE else .0850)), (.0630, 1.6890))]
    for v in body.data.vertices: v.co.y = min(v.co.y, 1.76 + (v.co.y - 1.76) * .60)
    part('ca_console', *o, smooth=32)
    part('ca_console_screws', *([join([screw((-.0155, SY, TT + .0010), (0, 0, 1), .0055, .016, 'zinc_yellow'), ring((-.0155, SY, TT + .0001), (0, 0, 1), .0140, .0024, .0010, 'zinc_yellow', 28, .0002)])] if not LATE else []), *[join([screw((x, 1.5590, ZB + .0010), (0, 0, 1), .0055, .018, 'black_paint'), ring((x, 1.5590, ZB + .0001), (0, 0, 1), .0140, .0024, .0010, 'black_paint', 28, .0002)]) for x in (-.0350, .0255)], *[join([screw((s * .1095, 1.0146, .4715), (s, 0, 0), .0044, .012, 'black_paint'), lathe([(0, .0030), (0, .0070), (.0010, .0072), (.0022, .0064), (.0030, .0044), (.0030, .0030)], (s * .1085, 1.0146, .4715), (s, 0, 0), 28, 'black_paint', 'la', True)]) for s in (-1, 1)])
    ztu = lambda y: TR(y) + .0016
    part('ca_console_bracket', *[loft([[V((s * a, 1.0146 + q, z)) for a, z in ((.0810, ztu(1.0146)), (.0810, ztu(1.0146) + .0020), (.0960, ztu(1.0146) + .0020), (.0985, .4600), (.0985, .4760), (.1005, .4760), (.1005, .4585), (.0985, ztu(1.0146)))] for q in (-.010, .010)], 'black_paint') for s in (-1, 1)], *[bolt((s * .0885, 1.0146, ztu(1.0146) + .0020), (0, 0, 1), .005, .012) for s in (-1, 1)])
    # lid: padded shell that rises from the front, flat black inner panel with the card holder
    def lsec(y, e=0):
        a, b = t1(XR, y) + e, t1(XL, y) - e; z = SF(y) + .0004 - e; r = min(.0125, (z - ZS_) * .85); z0 = ZS_ if not e else .50
        return [V((x, y, q)) for x, q in [(a - .0006, z0), (a, z0 + (.003 if not e else .01))] + [(a + r - r * math.cos(math.radians(k)), z - r + r * math.sin(math.radians(k))) for k in range(0, 91, 15)] + [(lerp(a + r, b - r, k / 8), z + .0016 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(b - r + r * math.sin(math.radians(k)), z - r + r * math.cos(math.radians(k))) for k in range(0, 91, 15)] + [(b, z0 + (.003 if not e else .01)), (b + .0006, z0)]]
    ys = [lerp(y0 - .004, 1.7270, k / 32) for k in range(33)]; ld = cut(loft([lsec(y) for y in ys], 'vinyl_dash'), [prism(lidplan(-.0004, out=.004), .50, .62)], 'INTERSECT'); bevel(ld, .0014, 2, 50)
    hol = cut(loft([lsec(y, .0026) for y in ys], B), [prism(lidplan(-.0030, out=.004), .49, .62)], 'INTERSECT'); cut(ld, [hol]); m0 = y0 + (.075 if LATE else .11)
    ip = plate(ccw(lidplan(-.0032)), .0018, (0, 0, ZS_ + .0026), (1, 0, 0), (0, 1, 0), [rr(-.0350, m0 + .004, .0250, m0 + .024, .002, 2)], B, .0004); I_ = Frame((0, 0, ZS_ + .0016), u=(-1, 0, 0), v=(0, 1, 0))
    o = [ld, ip] + [I_.plate(rr(-x1, a, -x0, b, .002, 2), .0022, .0004, B, bevel=.0006) for x0, a, x1, b in ((-.0550, y0 + .055, -.0530, 1.690), (.0480, y0 + .055, .0500, 1.625), (-.0400, m0 + .026, .0300, m0 + .029), (-.0400, m0 - .040, .0300, m0 - .037))] + [I_.text('CARD HOLDER', .005, m0 + .036, .0045, .0001, 'grey_plastic', .0002)]
    o += [box((.0480, 1.6475, ZS_ + .0008), (.030, .036, .0035), B, .0012), sweep([(.0520, 1.6475, .5270), (.0520, 1.6475, .5180), (.0512, 1.6475, .5085)], (.0060, .0025), 'steel', 8, (0, 1, 0), 6), sweep([(.0520, 1.6475, .5090), (.0545, 1.6475, .5092)], (.0060, .0020), 'steel', 8, (0, 0, 1), 6), *[screw((.0420, 1.6475 + s * .014, .5250), (0, 0, -1), .0026, .004, 'black_paint') for s in (-1, 1)], box((.0215, 1.7085, .5190), (.0055, .0018, .0190), 'white_plastic', .0004)]
    lx = t1(XL, 1.6475); o.append(box((lx + .0016, 1.6475, .5325), (.0050, .0340, .0080), B, .0020)); part('ca_console_lid', *o)
    # hinge along the passenger's side: a long strip, and an arm with a spring at its rear end
    hg = [cyl((-.0640, h0 + .004, .5232), (-.0640, h1 - .004, .5232), .0022, 'black_paint', 16, bevel=.0004), box((-.0585, (h0 + h1 - .046) / 2, .5192), (.0110, h1 - h0 - .056, .0020), 'black_paint', .0006), box((-.0638, (h0 + h1 - .046) / 2, .5210), (.0022, h1 - h0 - .060, .0040), 'black_paint', .0005), box((-.0580, (h0 + h1 - .046) / 2, .5262), (.0110, h1 - h0 - .060, .0018), 'black_paint', .0005), box((-.0585, h1 - .024, .5192), (.0110, .0380, .0020), 'black_paint', .0006), spring((-.0640, h1 - .040, .5232), (-.0640, h1 - .012, .5232), .0036, .0005, 9, 'steel', 6)]
    hg += [screw((-.0570, y, .5204), (0, 0, 1), .0034, .006, 'zinc_yellow') for y in (h0 + .022, (h0 + h1) / 2 - .02, h1 - .034, h1 - .013)]; part('ca_console_hinges', *hg)
    st_ = spath([(-.0440, 1.6965, .5262), (-.0440, 1.6975, .5180), (-.0440, 1.7010, .5060), (-.0440, 1.7100, .4960), (-.0440, 1.7240, .4915), (-.0440, 1.7400, .4935)], 6); part('ca_console_stay', sweep(st_, (.0095, .0024), G_, 10, (1, 0, 0), 5), box((-.0440, 1.7420, .4940), (.0150, .0060, .0050), G_, .0010))
    F = Frame((.0060, 1.7560, SF(1.7560) + .0008), u=(-1, 0, 0), v=(0, -1, .33)); part('ca_console_lock', F.lathe([(-.0230, 0), (-.0230, .0080), (-.0010, .0080), (-.0010, .0098), (.0008, .0098), (.0014, .0092), (.0014, .0076), (.0004, .0070), (.0004, 0)], material=G_, seg=36), F.plate(rr(-.0042, -.0011, .0042, .0011, .0004, 1), .0004, .0005, 'rubber', bevel=.0001, seg=1), F.plate(rr(-.0056, -.0024, .0056, .0024, .0012, 3), .0008, .0008, 'steel_dark', [rr(-.0044, -.0012, .0044, .0012, .0004, 1)], .0002, 1), F.cyl(0, 0, -.0275, -.0230, .0030, 'steel', 14), box((.0125, 1.7340, .5190), (.0100, .0440, .0020), 'steel', .0005), box((.0060, 1.7540, .5200), (.0230, .0090, .0020), 'steel', .0005))
    # levers for the boot and the fuel lid under their moulded cover
    cv = [[V((x + .0030, y, z)) for x, z in ((-w - .002, z0), (-w, z0 + .0015), (-w * .72, z0 + h), (w * .72, z0 + h), (w, z0 + .0015), (w + .002, z0))] for y, w, z0, h in ((1.6440, .0230, ZB + .0003, .0022), (1.6520, .0230, ZB + .0003, .0050), (1.6620, .0215, ZB + .0003, .0120), (1.6700, .0140, ZB + .0003, .0220), (1.6800, .0130, ZB + .0003, .0330), (1.6915, .0130, ZB + .0003, .0400))]
    co = loft(cv, G_); cut(co, [loft([[p + V((0, 0, -.0018)) if 0 < i < 5 else p + V(((.0018 if i == 0 else -.0018), 0, -.01)) for i, p in enumerate(s_)] for s_ in ([p - V((0, .003, 0)) for p in cv[0]], *cv[1:])], B)]); cut(co, [prism(oval(.0030, 1.6740, .0095, .0330, 5), .47, .56)]); part('ca_release_cover', co)
    for k, (n_, ic) in enumerate((('trunk', [[(-.6, -.12), (-.6, .06), (-.3, .1), (-.15, .26), (.2, .26), (.32, .1), (.62, .06), (.62, -.12), (-.6, -.12)], [(.3, .12), (.6, .42)]]), ('fuel', I_FUEL))):
        x, y = ((-.0070, 1.6100), (.0150, 1.6420))[k]; xm = .0005 + k * .0050; zk = .5075; F = Frame((x, y, zk + .0050), u=(1, 0, 0), v=(0, 1, 0)); part('ca_release_' + n_, loft([[V((x + a * q_, y + b * q_, zk + d)) for a, b in rr(-.0095, -.0095, .0095, .0095, .0025, 4)] for d, q_ in ((-.0035, .90), (-.0030, 1), (.0030, 1), (.0044, .95), (.0050, .80))], B), F.lines(ic, 0, 0, .0002, .0100 if k else .0105, .0008), sweep(fillet_path([(x, y, zk - .0045), (x, y + .0160, zk - .0045), (xm, y + .0230, zk - .0045), (xm, 1.6800, zk - .0045), (xm, 1.6930, .4880)], .005), (.0024, .0075), 'steel_dark', 10, p=6), tube(spath([(xm, 1.6900, .4900), (xm, 1.7060, .4885), (xm + .003, 1.7300, .4890), (xm + .005, 1.762, .4893)], 5), .0026, 'hose', 10))
    if not LATE:
        # ash tray: steel bucket under a flat lid with a finger groove; the lid hides the well completely
        hx = -.0155; tz = lambda x, y, d=0: V((x, y, SF(y) + .0008 + .0008 * math.sin(math.pi * min(1, max(0, (x + .074) / .115))) + d - .0052 * ss((y - 1.2310) / .0140))); lo_ = ccw(tray(-.0006)); ab = lambda e, z: v3(rr(hx - .0400 + e, 1.2035 + e, hx + .0400 - e, 1.2440 - e, .006, 4), z)
        part('ca_ash_tray_lid', wrap(flat(lo_, .0034, 0, material=B, bevel=.0010), lambda x, y, d: tz(x, y, d - .0017), .008, .005), *[tube([tz(hx - .0240 + .0480 * k / 8, y, .0017) for k in range(9)], .0004, B, 6) for y in (1.2362, 1.2374, 1.2386, 1.2398, 1.2410, 1.2422)], *[box((hx + s * .0412, 1.2100, .5240), (.0016, .0100, .0140), B, .0004) for s in (-1, 1)], *[box((hx + q, 1.2440, .5268), (.0030, .0012, .0012), 'rubber', 0) for q in (-.02, -.012, -.004, .004, .012, .02)])
        part('ca_ash_tray', cut(loft([ab(.0035, .4640), ab(.0016, .4655), ab(0, .4720), ab(0, .5190), ab(-.0022, .5196), ab(-.0022, .5206), ab(0, .5206)], 'steel_dark'), [loft([ab(.0045, .4652), ab(.0010, .4722), ab(.0008, .54)], 'steel_dark')]), sweep([(hx - .016, 1.2430, .5150), (hx - .016, 1.2330, .5130), (hx - .016, 1.2300, .5050)], (.012, .0010), 'steel', 8, (1, 0, 0), 6))
        part('ca_ash_tray_bulb', cyl((hx, 1.1850, .5000), (hx, 1.1920, .5000), .0042, B, 16), box((hx, 1.1880, .5070), (.012, .006, .012), B, .0010), cyl((hx, 1.1920, .5000), (hx, 1.1975, .5000), .0024, 'glass_clear', 14, bevel=.0012), tube([(hx - .0007, 1.1920, .5000), (hx - .0007, 1.1950, .5000), (hx + .0007, 1.1950, .5000), (hx + .0007, 1.1920, .5000)], .00018, 'filament', 6), tube(spath([(hx, 1.1850, .5000), (-.030, 1.1840, .4960), (-.050, 1.1880, .4800), (-.068, 1.2000, .4640)], 5), .0016, 'wire_R/B', 8))
        # one cup place at the front of the box, with an arm round it that swings up
        zc = .5185; ps = spath([(-.0480, 1.4660, zc), (-.0480, 1.4200, zc), (-.0470, 1.3850, zc), (-.0400, 1.3705, zc), (-.0050, 1.3670, zc), (.0260, 1.3705, zc), (.0420, 1.3900, zc), (.0480, 1.4200, zc), (.0480, 1.4660, zc)], 6); part('ca_cup_holder', sweep(ps, (.0100, .0085), B, 14, p=5), *[box((s * .0480, 1.4650, zc - .0010), (.0120, .0110, .0110), B, .0012) for s in (-1, 1)], *[cyl((s * .0470, 1.4660, zc - .0010), (s * .0565, 1.4660, zc - .0010), .0022, 'steel', 12) for s in (-1, 1)])
    else: cups()
    g_shift_nb()
def cups():
    """Two cup places with hinged lids, an ash tray that stands in the front one."""
    B = B_; v3 = lambda P, z: [V((x, y, z)) for x, y in P]; top_ = lambda k: (.5300, .5430)[k]; ZF = (.4622, .4762); o = []; mats = []
    for k in (0, 1):
        ol, (cx, cy), zt, zf = cup_ol(k), CUP[k], top_(k), ZF[k]; r = .0400
        bl = loft([v3(cup_ol(k, -.0002), zf - .0018), v3(cup_ol(k, -.0002), zt - .0010), v3(cup_ol(k, -.0012), zt)], B); cut(bl, [loft([v3(cup_ol(k, -.0024), zf - .01), v3(cup_ol(k, -.0024), zt - .0022)], B)]); ext = [] if k == 0 else [rr(cx - .0100, cy - .0100, cx - .0100 - .0400, cy + .0440, .005, 3)]
        ho = [cyl((cx, cy, zf), (cx, cy, .60), r, B, 72, bevel=0)] + [loft([v3(ccw(rr(min(q[0] for q in e_), min(q[1] for q in e_), max(q[0] for q in e_), max(q[1] for q in e_), .005, 3)), z) for z in (zf + .018, .60)], B) for e_ in ext]
        tb = cyl((cx, cy, zf - .0018), (cx, cy, zt - .0012), r + .0020, B, 72, bevel=0)
        for e_ in ext: union(tb, [loft([v3(ccw(rr(min(q[0] for q in e_) - .002, min(q[1] for q in e_) - .002, max(q[0] for q in e_) + .002, max(q[1] for q in e_) + .002, .007, 3)), z) for z in (zf + .016, zt - .0012)], B)])
        inside = cut(copy(tb), [loft([v3(cup_ol(k, -.0014), .40), v3(cup_ol(k, -.0014), .62)], B)], 'INTERSECT'); bpy.data.objects.remove(tb); bl = union(bl, [inside]); cut(bl, ho); o.append(bl); y1 = max(p[1] for p in ol)
        o += [lathe([(-.0030, .0020), (0, .0020), (0, .0034), (.0018, .0030), (.0022, .0012), (.0022, 0)], (x, y, zt), (0, 0, 1), 18, 'rubber') for x, y in (((cx - .0410, cy - .0290), (cx + .0370, cy - .0300)) if k == 0 else ((cx + .0400, cy - .0330), (cx - .0440, cy - .0300)))]
        mats += [cyl((cx, cy, zf + .0001), (cx, cy, zf + .0021), r - .0010, 'rubber', 64, bevel=.0004), cyl((cx, cy, zf + .0020), (cx, cy, zf + .0029), .0130, 'rubber', 40, bevel=.0003)] + [cyl((cx + .0052 * i + .0026 * (j % 2), cy + .0045 * j, zf + .0020), (cx + .0052 * i + .0026 * (j % 2), cy + .0045 * j, zf + .0027), .0012, 'rubber', 8, bevel=0) for i in range(-8, 9) for j in range(-9, 10) if .0150 < math.hypot(.0052 * i + .0026 * (j % 2), .0045 * j) < r - .0035]
        zz = lambda x, y: SF(y) + .0006 + .0008 * math.sin(math.pi * min(1, max(0, (x + .074) / .135))); lid = wrap(flat(cup_ol(k, -.0008), .0040, 0, material='vinyl_dash', bevel=.0012), lambda x, y, d: V((x, y, zz(x, y) - .0020 + d)), .012, .010); a, b = _lx(y1, .0125)
        part('ca_cup_lid_' + 'fr'[k], lid, *[box((x, y1 - .0060, zz(x, y1) - .0065), (.0060, .0080, .0060), B, .0008) for x in (a + .012, b - .012)], cyl((a + .006, y1 - .0045, zz(cx, y1) - .0078), (b - .006, y1 - .0045, zz(cx, y1) - .0078), .0016, 'steel', 12))
    part('ca_cup_holder', *o); part('ca_cup_mats', *mats)
    cx, cy = CUP[0]; z0 = ZF[0] + .0032; R = .0372; D_ = lambda r: [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in (math.radians(a) for a in range(-25, 206, 7))] + [(cx - r * .55, cy - r * .92), (cx + r * .30, cy - r * .92), (cx + r * .34, cy - r * .55), (cx + r * .88, cy - r * .50)]
    t_ = loft([v3(D_(R - .0050), z0), v3(D_(R - .0030), z0 + .0020), v3(D_(R - .0006), z0 + .0540), v3(D_(R + .0008), z0 + .0560), v3(D_(R - .0004), z0 + .0572)], B); cut(t_, [loft([v3(D_(R - .0068), z0 + .0020), v3(D_(R - .0050), z0 + .0045), v3(D_(R - .0036), z0 + .0480), v3(D_(R - .0070), z0 + .0540), v3(D_(R - .0070), z0 + .07)], B)]); part('ca_ash_tray', t_)
def g_shift_nb():
    """Boot and knob of the first generation set to the new, higher opening; black ring that clips the boot into the frame."""
    global part; keep = part; done = []
    def move_boot(o):
        for v in o.data.vertices:
            x, y, z = v.co; w = ss((math.hypot(x + .0095, y - 1.0865) - .012) / .045); v.co = (x, y + .0125 * w, .5300 + (FZ(y + .0125) - .5310) * w + (z - .4972) * .515)
        return o
    def part(pid, *objs, **k):
        if pid == 'ca_shift_plate': return [bpy.data.objects.remove(q) for q in objs]
        apply_ = [apply(q) or q for q in objs] if pid.startswith('ca_shift_boot') or pid == 'ca_shift_knob' else objs
        for q in {q.data.name: q for q in apply_}.values():
            for i, m in enumerate(q.data.materials):
                if m.name.startswith('leather_tan'): q.data.materials[i] = mat('grey_plastic')
            if pid.startswith('ca_shift_boot'): move_boot(q)
            elif pid == 'ca_shift_knob':
                for v in q.data.vertices: v.co.z += .0125
        if pid == 'ca_shift_knob' and TURBO:                        # red seam on the driver's side of the knob
            pf = [tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in [(.0060, .0151), (.0200, .0156), (.0340, .0178), (.0470, .0198), (.0560, .0205), (.0630, .0199), (.0690, .0172), (.0722, .0134)]], 4)]; pf = [p for i, p in enumerate(pf) if i % 2 == 0]
            ob = [o for o in objs]; [bpy.data.objects.remove(o) for o in (*ob[1:-7], *ob[-6:])]; cr_ = [tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in [(.0630, .0199), (.0690, .0172), (.0725, .0128), (.0742, .0070), (.0748, 0)]], 6)]
            KF = Frame((0, SHIFT[1], .5500), u=(-1, 0, 0), v=(0, -1, 0)); w9 = .0062; dm = lambda a, b: float(np.interp(math.hypot(a, b), [r for _, r in cr_[::-1]], [z for z, _ in cr_[::-1]])) + .0002; sp = lambda a, b: (a * w9, b * w9, dm(a * w9, b * w9))
            ln = [tube([KF.p(*sp(lerp(a, c, k / 8), lerp(b, d_, k / 8))) for k in range(9)], .00030, 'grey_plastic', 5) for (a, b), (c, d_) in (((-1.2, .6), (-1.2, -.6)), ((-.4, .6), (-.4, -.6)), ((.4, .6), (.4, -.6)), ((-1.2, 0), (1.2, 0)), ((1.2, 0), (1.2, -.6)))]
            objs = (ob[0], ob[-7], *ln, *[KF.text(t, a * w9, b * w9, .0034, dm(a * w9, b * w9), 'grey_plastic', .0002) for t, a, b in (('1', -1.2, 1.05), ('3', -.4, 1.05), ('5', .4, 1.05), ('2', -1.2, -1.05), ('4', -.4, -1.05), ('6', .4, -1.05), ('R', 1.2, -1.05))])
            pt = lambda p, e: V((math.sqrt(max(0, (p[1] + .0003) ** 2 - e * e)), SHIFT[1] + e, .5500 + p[0])); objs = (*objs, *[tube([pt(a, e), pt(b, 0)], .00042, 'mark_red', 5) for a, b in zip(pf, pf[1:]) for e in (.0030, -.0030)])
        return keep(pid, *objs, **k)
    globals()['part'] = part; g_shift(lambda e: [(x, y - .0125) for x, y in BTN(e)]); globals()['part'] = keep
    R_ = lambda e, z: [V((x, y, z + FZ(y) - .5310)) for x, y in BTN(e)]; o = [loft([R_(e, z) for e, z in ((.0034, .5200), (.0034, .5322), (.0028, .5334), (.0012, .5334), (.0006, .5322), (.0006, .5200))], B_, 'ri', False, True)]
    o.append(loft([R_(e, z) for e, z in ((-.0060, .5180), (-.0060, .5202), (.0105, .5202), (.0105, .5180))], B_, 'fl', False, True)); ps = BTN(.0110)
    for t in (.04, .16, .30, .42, .55, .68, .80, .92): i = int(t * len(ps)); (a, b), (c, d) = ps[i], ps[(i + 1) % len(ps)]; an = math.atan2(d - b, c - a); o.append(box((a, b, .5215 + FZ(b) - .5310), (.0090, .0024, .0070), B_, .0005, rot=Matrix.Rotation(an, 3, 'Z')))
    part('ca_shift_plate', *o, *[screw((x, y, .5180), (0, 0, -1), .0030, .0060, 'zinc_yellow') for x, y in ((-.0600, 1.1610), (.0395, 1.1610))])
