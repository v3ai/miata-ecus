"""Exhaust system and fuel system (ex_). Exhaust: tubular manifold on the engine's left side, front pipe, catalyst, pipe with pre-silencer left of the shaft
and the differential, silencer lying across behind the axle, tail pipe at the right rear. Fuel: tank behind the seats, filter in front of it on the right, lines under the right floor.
Traced from photos of 1996-97 cars and used parts and from the manual's drawings; joints with other systems in JOINTS.md."""
from lib import *
reset()
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
_part = part
def part(pid, *o, **k):
    """Every closed skin turned outwards, so that a cut shows it filled."""
    return fix_normals(_part(pid, *o, **k))
def solid(o, t): mod(o, 'SOLIDIFY', thickness=t, offset=0); return apply(o)          # wall for a perforated sheet
def lerp(a, b, t): return V(a) + (V(b) - V(a)) * t

# ---------- helpers
_frame = sys.modules['lib']._frame
def perf(f, nu, nv, k=.32, material='steel', name='perf', cv=False, skip=None):
    """Sheet f(u, v) (0..1 each) with a round hole in each of nu x nv cells; k = hole radius / cell."""
    vs, fs, ix = [], [], {}
    def add(u, v):
        key = (round(u, 6), round(v % 1 if cv else v, 6))
        if key not in ix: ix[key] = len(vs); vs.append(V(f(u, v)))
        return ix[key]
    E8 = [(-.5, -.5), (0, -.5), (.5, -.5), (.5, 0), (.5, .5), (0, .5), (-.5, .5), (-.5, 0)]
    for i in range(nu):
        for j in range(nv):
            o = [add((i + .5 + a) / nu, (j + .5 + b) / nv) for a, b in E8]
            if skip and skip(i, j): fs.append(o); continue
            h = []
            for a, b in E8: t = math.atan2(b, a); h.append(len(vs)); vs.append(V(f((i + .5 + k * math.cos(t)) / nu, (j + .5 + k * math.sin(t)) / nv)))
            fs += [(o[q], o[(q + 1) % 8], h[(q + 1) % 8], h[q]) for q in range(8)]
    return new(name, vs, fs, material)
def perf_tube(p0, p1, r, nl, na, k=.3, material='steel'):
    p0, p1 = V(p0), V(p1); a, u, w = _frame(p1 - p0)
    return solid(perf(lambda s, t: lerp(p0, p1, s) + (u * math.cos(TAU * t) + w * math.sin(TAU * t)) * r, nl, na, k, material, cv=True), .0010)
def sup(hy, hz, n=2.4, m=48):
    """Superellipse outline."""
    o = []
    for k in range(m): a, b = math.cos(TAU * k / m), math.sin(TAU * k / m); o.append((hy * math.copysign(abs(a) ** (2 / n), a), hz * math.copysign(abs(b) ** (2 / n), b)))
    return o
def body(ol, stations, at, u, v, ax, material, name='body', cap=True, closed=False):
    """Loft of one outline along ax. stations: (distance, scale_u, scale_v)."""
    u, v, ax, at = V(u), V(v), V(ax).normalized(), V(at)
    return loft([[at + ax * d + u * (a * su) + v * (b * sv) for a, b in ol] for d, su, sv in stations], material, name, cap, closed)
def hex_nut(at, axis, d=.010, m='steel_dark'): return nut(at, axis, d, m)
def seam(path, r, w=.004, material='exhaust', side=X, only=(1, -1)):
    """Edge flange of a clam-shell pipe: a flat strip on both sides."""
    P = [V(p) for p in path]; o = []
    for sgn in only:
        secs = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); s = (side - t * side.dot(t)).normalized() * sgn; n = t.cross(s).normalized()
            secs.append([p + s * (r - .001) + n * .0011, p + s * (r + w) + n * .0011, p + s * (r + w) - n * .0011, p + s * (r - .001) - n * .0011])
        o.append(loft(secs, material))
    return join(o)
def lens(h, r_ear, r_mid, a0=62, a1=52):
    o = []
    for s in (1, -1): o += [(s * (h + r_ear * math.cos(t)), s * r_ear * math.sin(t)) for t in [math.radians(a) for a in range(-a0, a0 + 1, 12)]] + [(s * r_mid * math.cos(t), s * r_mid * math.sin(t)) for t in [math.radians(a) for a in range(a1, 181 - a1, 8)]]
    return o
def flange2(at, ax, u, r_in, pitch, thick, material='exhaust'):
    """Two-bolt flange, lens shaped; u = direction from bolt to bolt."""
    u = V(u); ax = V(ax).normalized(); u = (u - ax * u.dot(ax)).normalized(); return plate(lens(pitch / 2, .013, .040), thick, at, u, ax.cross(u), [(pitch / 2, 0, .0056), (-pitch / 2, 0, .0056), (0, 0, r_in)], material, .0012)
def gasket2(at, ax, u, r_in, pitch):
    u = V(u); ax = V(ax).normalized(); u = (u - ax * u.dot(ax)).normalized()
    return join([plate(lens(pitch / 2, .011, .037), .0016, at, u, ax.cross(u), [(pitch / 2, 0, .0056), (-pitch / 2, 0, .0056), (0, 0, r_in)], 'gasket', .0003), ring(at, ax, r_in + .003, r_in - .0004, .0024, 'steel', 40, .0004)])
def clampband(at, ax, r, w=.012, ear=-Z, material='zinc'):
    a = V(ax).normalized(); e = V(ear); e = (e - a * e.dot(a)).normalized(); s = a.cross(e); at = V(at); R = Matrix((s, a, e)).transposed()
    return join([ring(at, a, r + .0014, r, w, material, 40, .0003), *[box(at + e * (r + .007) + s * k * .0022, (.0016, w, .014), material, .0004, 2, rot=R) for k in (1, -1)], bolt(at + e * (r + .008) + s * .003, s, .006, .012, 'zinc_yellow')])
def grip(at, ax, r, w=.007, material='zinc'):
    """Spring clip on a fuel hose: a band with two finger tabs."""
    a, u, v = _frame(ax); at = V(at); R = Matrix((u, a, v)).transposed()
    return join([ring(at, a, r + .001, r - .0002, w, material, 28, .0002)] + [box(at + u * (r + .0035) + v * s * .0035, (.007, w * .7, .001), material, .0003, 1, rot=R) for s in (1, -1)])
def fuel_hose(pts, r, n=8):
    p = smooth_path(pts, n); o = [tube(p, r, 'hose', 14, wall=.0028)]
    for a, b in ((p[0], p[1]), (p[-1], p[-2])): t = (b - a).normalized(); o.append(grip(a + t * .010, t, r))
    return join(o)
def surf(o, p, d=(-1, 0, 0)):
    """First point of o from p along d, and the normal there, turned towards p."""
    apply(o); d = V(d).normalized(); ok, q, n, _ = o.ray_cast(V(p), d); assert ok, (o.name, p, d); return q, (n if n.dot(d) < 0 else -n)
def decal(s, p, n, up, size, depth=.0012, material='cast_alu'):
    n = V(n).normalized(); v = (V(up) - n * V(up).dot(n)).normalized(); return text(s, V(p) + n * depth * .4, size, v.cross(n), v, depth, material)

# ========================================================= exhaust manifold. Drawn with cylinder 1 at y .075 and the head's face at x .118, then moved to its place
# 1990-93: the manifold of the 1.6. Same drawing, closed up lengthwise like the head (engine_if.y16); no take-off for exhaust gas, scalloped flange, one shield, the only oxygen sensor in its collector (Mazda 1990 manual, B-82 and F-115)
A16 = YEAR < 1994; import engine_if as EI
EX_X = .082; SH = V((EX_X - .118, -.120 if A16 else CYL_Y[0] - .075, 0)); wy = (lambda y: EI.y16(y + SH.y) - SH.y) if A16 else (lambda y: y); CY = [wy(.075 + .091 * k) for k in range(4)]; ENGINE = []
def epart(pid, *o): ENGINE.append(part(pid, *o))
FX = .118; PZ = .610; GT = .0012; FT = .011; ZU, ZL = .634, .586
studs = [(wy(y), ZU) for y in (.052, .1475, .2755, .371)] + [(wy(y), ZL) for y in (.052, .108, .2115, .315, .371)]
def port(y, a=.023, b=.015, n=8):      # racetrack opening
    c = a - b; return [(y + c + b * math.cos(t), PZ + b * math.sin(t)) for t in [math.pi * (k / n - .5) for k in range(n + 1)]] + [(y - c + b * math.cos(t), PZ + b * math.sin(t)) for t in [math.pi * (k / n + .5) for k in range(n + 1)]]
mg = round_poly([(wy(a), b) for a, b in [(.041, .586), (.041, .577), (.052, .5755), (.066, .579), (.100, .5765), (.112, .5755), (.122, .582), (.200, .582), (.2115, .5755), (.223, .582), (.303, .582), (.315, .5755), (.324, .5775), (.357, .579), (.371, .5755), (.382, .578), (.383, .588), (.3745, .600), (.3745, .620), (.3825, .630), (.382, .643), (.371, .6455), (.358, .6365), (.288, .6365), (.277, .6455), (.262, .6455), (.258, .638), (.165, .638), (.160, .6455), (.146, .6455), (.135, .6365), (.065, .6365), (.052, .6455), (.041, .643), (.0405, .630), (.0485, .620), (.0485, .600)]], .004, 3)
fl = mg if A16 else [(.050, .575), (.373, .575), (.383, .585), (.383, .636), (.373, .646), (.050, .646), (.040, .636), (.040, .585)]
O_ = [plate(fl, FT, (FX + GT + FT / 2, 0, 0), Y, Z, [port(y, .021, .013) for y in CY] + [(y, z, .0047) for y, z in studs] + ([] if A16 else [(.302, .620, .0105), (.130, .616, .008)]), 'cast_iron', .0012)]
D = V((.22, .53, -.81)).normalized(); XX = (X - D * D.x).normalized(); EE = XX.cross(D).normalized(); C1 = V((.2266, wy(.325), .3735)); CL = .095; C0 = C1 - D * CL; RR = .0198
en = lambda sx, se: C0 + XX * sx * .0215 + EE * se * .0215
runs = {1: [(.126, .075, PZ), (.150, .075, PZ), (.183, .084, .612), (.208, .118, .606), (.222, .165, .578), (.2245, .220, .524), en(1, -1)],
        2: [(.126, .166, PZ), (.148, .166, PZ), (.170, .175, .598), (.178, .200, .562), (.1795, .236, .513), en(-1, -1)],
        3: [(.126, .257, PZ), (.146, .257, PZ), (.166, .260, .600), (.175, .270, .570), (.1785, .284, .532), en(-1, 1)],
        4: [(.126, .348, PZ), (.150, .348, PZ), (.186, .338, .6165), (.213, .302, .625), (.2245, .262, .607), (.226, .250, .572), (.2245, .268, .532), en(1, 1)]}
for i, p in runs.items():
    p = [V((a[0], wy(a[1]), a[2])) for a in p[:-1]] + [p[-1]] if A16 else p; q = smooth_path([V(a) for a in p] + [V(p[-1]) + D * .022], 5); O_.append(tube(q, RR, 'exhaust', 20, wall=.0018, name='run'))
    O_.append(lathe([(0, .0285), (.003, .0275), (.006, .0215), (.007, .0195), (0, .0195)], (FX + GT + FT - .0005, CY[i - 1], PZ), X, 28, 'exhaust', closed=True))       # weld
def coll(s, m=56, grow=0):             # collector: four lobes at the inlet, round at the outlet
    f = min(1, s / .085); f = f * f * (3 - 2 * f); c = C0 + D * s; o = []
    for k in range(m):
        t = TAU * k / m; rl = 0
        for sx, se in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            bx, be = sx * .0215, se * .0215; b = bx * math.cos(t) + be * math.sin(t); q = b * b - (bx * bx + be * be) + (RR + .0022) ** 2
            if q > 0: rl = max(rl, b + math.sqrt(q))
        rl = rl * .55 + .0425 * .45; r = rl * (1 - f) + .0285 * f + grow; o.append(c + XX * r * math.cos(t) + EE * r * math.sin(t))
    return o
O_.append(loft([coll(s) for s in (0, .004, .02, .035, .05, .065, .08, .088, CL)] + [coll(s, grow=-.003) for s in (CL, .08, .05, .02, .004)], 'exhaust', closed=True))
O_.append(loft([coll(0, grow=-.0005), coll(.0, grow=.0018), coll(.006, grow=.0022), coll(.010, grow=.001)], 'exhaust', closed=True))      # weld bead round the four pipes
FA = [5, 120, 235] if A16 else [90, 205, 335]; FR = .044
def fl3(r_ear=.0125, r_mid=.0385, hole=.0275):       # three-stud flange
    o = []
    for q in range(3):
        a, b = math.radians(FA[q]), math.radians(FA[(q + 1) % 3] + (360 if q == 2 else 0)); c = (FR * math.cos(a), FR * math.sin(a)); o += [(c[0] + r_ear * math.cos(a + math.radians(t)), c[1] + r_ear * math.sin(a + math.radians(t))) for t in range(-66, 67, 12)]
        o += [(r_mid * math.cos(a + (b - a) * f), r_mid * math.sin(a + (b - a) * f)) for f in (.40, .45, .5, .55, .60)]
    return o, [(FR * math.cos(math.radians(a)), FR * math.sin(math.radians(a)), .0054) for a in FA] + [(0, 0, hole)]
o3, h3 = fl3(); O_.append(plate(o3, .010, C1 + D * .005, XX, EE, h3, 'cast_iron', .0014))
# take-off for the exhaust gas recirculation: threaded nipple on runner 3
if not A16: O_.append(lathe([(0, .0095), (.010, .0095), (.0102, .0125), (.016, .0125), (.0162, .0102)] + [(.0172 + k * .0011, .0108 if k % 2 else .0098) for k in range(14)] + [(.0335, .0098), (.036, .0080), (.036, .0062), (.004, .0062)], (.158, .282, .572), Y, 28, 'steel_dark', closed=True))
def sk(p):       # the lower end of the shields follows the collector
    f = max(0, min(1, (.56 - p[2]) / .15)); return V((p[0], wy(p[1]) - .022 * f, p[2] - .022 * f))
def tab(p, n, w=.022, h=.012, mt='steel_dark'):       # brackets welded on for the heat shield
    n = V(n).normalized(); u = n.cross(V((0, .8, .6))).normalized(); v = n.cross(u); R = Matrix((u, v, n)).transposed(); p = V(p)
    return [box(p + n * h, (w, .018, .0022), mt, .0008, 2, rot=R)] + [box(p + n * h * .45 + u * w * .5 * s, (.0022, .018, h * 1.15), mt, .0008, 2, rot=R) for s in (1, -1)]
for p, n in (((.190, wy(.092), .6315), (.45, 0, .9)), ((.193, wy(.334), .636), (.45, 0, .9)), ((.243, wy(.200), .546), (1, 0, .2)), (sk((.251, .335, .425)), (1, 0, .3)), ((.2310, wy(.272), .631), (.45, 0, .9))): O_ += tab(p, n)
for y in map(wy, (.078, .2115, .345)): O_ += [box((.1465, y, .6485), (.030, .024, .0022), 'steel_dark', .0008, 2), box((.1318, y, .6430), (.0022, .024, .012), 'steel_dark', .0008, 2)]
o2p = C0 + D * .066 + EE * .0325; O2E = SH + o2p + EE * .0065
if A16: O_[-1] = O_[-1]; O_.append(lathe([(-.006, .0135), (.0065, .0125), (.0065, .0092), (-.006, .0092)], o2p, EE, 28, 'exhaust', closed=True))          # threaded boss of the oxygen sensor
epart('ex_manifold', *O_)
epart('ex_manifold_gasket', *[plate(mg, t_, (x_, 0, 0), Y, Z, [port(y) for y in CY] + [(y, z, .0045) for y, z in studs] + ([] if A16 else [round_poly([(a, .598), (a + .013, .598), (a + .013, .624), (a, .624)], .003) for a in (.114, .296)]), 'steel', .0002) for x_, t_ in (((FX + GT / 4, GT / 2 - .0001), (FX + GT * .75, GT / 2 - .0001)) if A16 else ((FX + GT / 2, GT),))],
      *[plate(port(y, .0262, .0182), .0018, (FX + GT / 2, 0, 0), Y, Z, [port(y, .0236, .0156)], 'steel_dark', .0004) for y in CY])
xs = FX + GT + FT
epart('ex_manifold_nuts', *[join([cyl((FX - .012, y, z), (FX + .028, y, z), .004, 'steel_dark', 14, bevel=.0008), lathe([(0, 0), (0, .0088), (.0016, .0088), (.0022, .0076), (.0022, 0)], (xs, y, z), X, 24, 'steel_dark'), nut((xs + .0016, y, z), X, .008, 'steel_dark')]) for y, z in studs])

# ---------- heat shields of the manifold
def arch(A, B, x, z=None, n=2.7, cols=15):
    """Section of a stamped cover: from edge A to edge B, crown at x (outwards)."""
    A, B = V(A), V(B); o = []
    for k in range(cols):
        w = .5 - .5 * math.cos(math.pi * k / (cols - 1)); f = max(0, 1 - abs(2 * w - 1) ** n) ** (1 / n); p = A.lerp(B, w); p.x += (x - (A.x + B.x) / 2) * f
        if z: p.z += (z - (A.z + B.z) / 2) * f
        o.append(p)
    return o
up = [arch((.1420, .026, .651), (.1420, .384, .651), .1435, .651), arch((.1455, .026, .653), (.1455, .384, .653), .147, .653), arch((.148, .030, .655), (.148, .383, .655), .161, .668), arch((.150, .032, .652), (.150, .382, .652), .189, .6785),
      arch((.152, .034, .640), (.152, .381, .640), .224, .668), arch((.154, .040, .618), (.154, .376, .618), .247, .634), arch((.160, .062, .588), (.174, .350, .592), .254, .594), arch((.166, .108, .552), (.176, .346, .566), .258, .553),
      arch((.170, .156, .515), (.170, .349, .543), .260), arch((.174, .190, .484), (.174, .352, .520), .262), arch((.176, .197, .477), (.176, .355, .515), .2585), arch((.182, .232, .436), (.182, .384, .480), .2650), arch((.183, .237, .430), (.183, .390, .474), .2605), arch((.190, .272, .386), (.190, .429, .437), .2670)]
if A16: up = [[V((q.x + (.055 * (k / 14) ** 3 if r[0].z < .56 else 0), q.y, q.z)) for k, q in enumerate(r)] for r in up]          # the rear edge stays outside, clear of the sensor
up = [[sk(q) for q in [r[0] + V((-.0015, -.012, -.002))] + r + [r[-1] + V((-.0015, .009, -.002))]] for r in up]; sh = sheet(up, .0011, 'cast_alu', 'shield', 2); apply(sh)
tg = [surf(sh, (.40, y, 1.05), (-.45, 0, -.9)) for y in map(wy, (.092, .334))] + [surf(sh, (.6, wy(.2), .546)), surf(sh, V((.6, 0, 0)) + sk((0, .335, .425))), surf(sh, V((.231, wy(.272), .631)) + V((.45, 0, .9)) * .4, (-.45, 0, -.9))]
p, n = surf(sh, (.62, wy(.218), .90), (-.78, 0, -.62)); v = (V((-.6, .25, 1)) - n * n.dot(V((-.6, .25, 1)))).normalized(); u = v.cross(n); extra = []          # raised warning mark at the rear outer side: a crossed-out hand in a frame
def emb(o):          # laid on the curved sheet
    apply(o)
    for q_ in o.data.vertices: a_, b_, h_ = q_.co; at_s, _n = surf(sh, p + u * a_ + v * b_ + n * .05, -n); q_.co = at_s + n * h_
    return o
extra.append(emb(tube([(a, b, .0002) for a, b in round_poly([(-.024, -.027), (.024, -.027), (.024, .027), (-.024, .027)], .007, 5)], .0013, 'cast_alu', 8, closed=True)))
extra += [emb(tube([V((a0, b0, .0002)).lerp(V((a1, b1, .0002)), k / 4) for k in range(5)], .0021, 'cast_alu', 8)) for a0, b0, a1, b1 in ((-.0085, -.002, -.0105, .012), (-.0035, .000, -.0040, .018), (.0015, .000, .0020, .0185), (.0062, -.002, .0078, .015), (.0085, -.011, .0165, .000))]
extra += [emb(tube([(a, -.0165 + .003 * k, .0002) for k in range(6)], .0024, 'cast_alu', 8)) for a in (-.0065, -.0022, .0022, .0065)] + [emb(tube([V((-.019, s_ * .022, .0010)).lerp(V((.019, -s_ * .022, .0010)), k / 8) for k in range(9)], .0013, 'cast_alu', 8)) for s_ in (1, -1)]
if YEAR >= 2001: extra = [emb(tube([(a, b + .016, .0002) for a, b in round_poly([(-.021, -.0095), (.021, -.0095), (.021, .0095), (-.021, .0095)], .004, 5)], .0011, 'cast_alu', 8, closed=True)), emb(text('BP6F', (0, .0112, .0002), .0125, X, Y, .0016, 'cast_alu')), *[emb(tube([(-.075 + .014 * k, b, .0002) for k in range(11)], .0022, 'cast_alu', 8)) for b in (.036, .046)]]          # the later engine: stamp and two ribs (photo of a used part)
if YEAR >= 2001: sh = cut(sh, cyl(V((.110, .238, .610)) - SH, V((.110, .300, .610)) - SH, .0145, 'cast_alu', 32))          # room for the nut of the exhaust gas pipe
epart('ex_heat_shield_upper', sh, *extra, *[lathe([(-.003, .0145), (-.0005, .0115), (.0006, .0110), (.0006, .0062), (-.0004, .0062), (-.0040, .0140)], p, n, 24, 'cast_alu', closed=True) for p, n in tg])
lob = [arch((.178, .214, .457), (.178, .362, .478), .152), arch((.182, .234, .434), (.182, .386, .470), .154), arch((.190, .272, .385), (.190, .431, .438), .170)]
lob = [[sk(q) for q in r] for r in lob]; ears = []; mtop = [wy(y) for y in (.078, .2115, .345)]
ep = [(*sk(q[:3]), *q[3:]) for q in ((.1785, .214, .446, -.78, -.62), (.1885, .258, .392, -.78, -.62), (.1785, .366, .478, .80, .40))]
for x, y, z, dy, dz in ep:
    e = V((0, dy, dz)).normalized(); ears.append(plate(round_poly([(-.013, -.010), (.013, -.010), (.008, .017), (-.008, .017)], .006, 4), .0014, (x, y, z), X.cross(e), e, [(0, .007, .0034)], 'cast_alu', .0004))
if not A16: epart('ex_heat_shield_lower', sheet(lob, .0011, 'cast_alu', 'shield_lo', 2), *ears)
epart('ex_heat_shield_bolts', *[bolt(p + n * .0008, n, .006, .014, 'zinc') for p, n in tg], *[bolt((x + .0013, y + dy * .007, z + dz * .007), X, .006, .012, 'steel_dark') for x, y, z, dy, dz in ([] if A16 else ep)], *[bolt((.1510, y, .6565), Z, .006, .012, 'steel_dark') for y in mtop])
for o in ENGINE: o.data.transform(Matrix.Translation(SH))
C1 = C1 + SH

# ========================================================= front pipe
gc = C1 + D * .0112
go = fl3(.0118, .0375, .0280); part('ex_gasket_manifold_outlet', plate(go[0], .0018, gc, XX, EE, go[1], 'gasket', .0003), ring(gc, D, .0312, .0277, .0026, 'steel', 40, .0004))
P0 = C1 + D * .0125
part('ex_manifold_outlet_nuts', *[join([cyl(C1 + D * -.006 + q, C1 + D * .036 + q, .005, 'steel_dark', 14, bevel=.001), ring(P0 + D * .0108 + q, D, .010, .0052, .002, 'steel', 24), hex_nut(P0 + D * .0118 + q, D)]) for a in FA for q in [XX * FR * math.cos(math.radians(a)) + EE * FR * math.sin(math.radians(a))]])
CATF = V((.090, 1.045, .190)); CATR = V((.080, 1.375, .187)); KL = .330 / .315; CA = (CATR - CATF).normalized()
fp = fillet_path([P0, P0 + D * .045, (.208, .379, .269), (.200, .555, .170), (.178, .850, .170), (.108, .985, .188), CATF - CA * .004], .150, 9); FPR = .0240 if A16 else .0262       # traced from the side elevation
O_ = [tube(fp, FPR, 'exhaust', 28, wall=.0016), plate(o3, .009, P0 + D * .0055, XX, EE, h3, 'exhaust', .0014), lathe([(0, .0325), (.004, .030), (.007, .0268), (.007, .0262), (0, .0262)], P0 + D * .0098, D, 32, 'exhaust', closed=True)]
def resample(pts, y0, y1, step=.03):
    o = []
    for a, b in zip(pts, pts[1:]):
        if b.y <= y0 or a.y >= y1 or b.y <= a.y: continue
        a, b = (a.lerp(b, max(0, (y0 - a.y) / (b.y - a.y))), a.lerp(b, min(1, (y1 - a.y) / (b.y - a.y)))); m = max(1, int((b - a).length / step)); o += [a.lerp(b, k / m) for k in range(m)]; last = b
    return o + [last]
dense = resample(fp, .565, .92); N = len(dense)       # outer jacket, two halves with their edge flange
O_ += [tube(dense, [FPR + .0008 + .0047 * min(1, min(i, N - 1 - i) / 1.5) for i in range(N)], 'cast_alu', 28, wall=.0012), seam(dense, FPR + .0055, .006, 'cast_alu'), flange2(CATF - CA * .0045, CA, (.35, 0, 1), .0265, .086, .009), lathe([(0, .0325), (-.004, .030), (-.007, .0268), (-.007, .0262), (0, .0262)], CATF - CA * .009, CA, 32, 'exhaust', closed=True)]
def on(path, y):
    i = next(i for i in range(len(path) - 1) if path[i].y <= y <= path[i + 1].y); a, b = path[i], path[i + 1]; return a.lerp(b, (y - a.y) / max(1e-9, b.y - a.y)), (b - a).normalized()
def boss(c, d, r): return lathe([(r - .004, .0125), (r + .0065, .0125), (r + .0065, .0092), (r - .004, .0092)], c, d, 28, 'exhaust', closed=True)
fb, ft = on(fp, .405); fdir = V((.02, .20, .97)); fdir = (fdir - ft * fdir.dot(ft)).normalized(); O2F = fb + fdir * (FPR + .0065)
if not A16: O_[0] = cut(O_[0], cyl(fb + fdir * .010, fb + fdir * .05, .0100, 'exhaust', 20)); O_.append(boss(fb, fdir, FPR))
LY = .437; LG = on(fp, LY)[0]; O_ += [box(LG + V((-.027, 0, .006)), (.012, .030, .024), 'exhaust', .003, 2), nut(LG + V((-.0345, 0, .006)), X, .010, 'exhaust')]       # welded lug for the bracket
part('ex_front_pipe', *O_)
bx = LG.x - .0340; by = BELL_Y + .0310; bz = LG.z + .006
part('ex_front_pipe_bracket', plate(round_poly([(LY + .016, bz - .016), (LY + .016, bz + .012), (by + .004, .372), (by - .001, .372), (by - .001, bz - .018)], .006, 4), .004, (bx, 0, 0), Y, Z, [(LY, bz, .0052)], 'steel_dark', .001),
     plate(round_poly([(bx + .001, bz - .018), (bx + .001, .372), (.140, .372), (.140, .334), (.150, .318)], .006, 4), .004, (0, by, 0), X, Z, [(.158, .353, .0085)], 'steel_dark', .001), bolt((bx - .002, LY, bz), -X, .010, .020))

# ========================================================= oxygen sensors
def sensor(k, at, ax, lead, plug_at, plug_ax):
    at = V(at); a, u, w = _frame(ax); L = lambda pr, m='steel', closed=False, seg=32: lathe(pr, at, ax, seg, m, closed=closed); cy = lambda d, r: lambda s, t: at + a * (d[0] + d[1] * s) + (u * math.cos(TAU * t) + w * math.sin(TAU * t)) * r
    part(f'ex_o2{k}_tube', solid(perf(cy((-.006, -.017), .0062), 3, 10, .30, 'steel', cv=True), .0005), L([(-.0228, .0064), (-.0238, .0053), (-.0238, .0018), (-.0233, .0018), (-.0233, .0050), (-.0228, .0058)], closed=True), solid(perf(cy((-.007, -.015), .0050), 3, 8, .2, 'steel_dark', cv=True), .0005))
    prof = [(-.006, .0066), (-.006, .0086)] + [(-.0055 + .0008 * i, .0088 if i % 2 else .0079) for i in range(8)] + [(.0004, .0080), (.0004, .0110), (.0022, .0112), (.0022, .0100)]
    prof += [(.0024, .0100), (.012, .0100), (.0125, .0090), (.0165, .0090), (.0168, .0080), (.034, .0080), (.0345, .0074), (.036, .0074), (.0365, .0080), (.046, .0078), (.048, .0070), (.058, .0062), (.058, .0040), (.047, .0040), (.046, .0064), (.017, .0066), (.012, .0070), (-.001, .0066)]
    hx = [at + a * d + (u * math.cos(TAU * q / 6) + w * math.sin(TAU * q / 6)) * r for d, r in ((.0024, .0100), (.0024, .0115), (.0032, .0127), (.0112, .0127), (.012, .0115), (.012, .0100)) for q in range(6)]
    hb = new('hx', hx, [(6 * i + q, 6 * i + (q + 1) % 6, 6 * i + 6 + (q + 1) % 6, 6 * i + 6 + q) for i in range(5) for q in range(6)] + [(30 + q, 30 + (q + 1) % 6, (q + 1) % 6, q) for q in range(6)], 'steel'); fix_normals(hb)
    pa, pu, pw = _frame(plug_ax); R = Matrix((pu, pa, pw)).transposed(); pc = V(plug_at); one = k == 'f' and A16; ld = smooth_path([at + a * .054, at + a * .085] + [V(p) for p in lead] + [pc - pa * .034, pc - pa * .012], 9)
    part(f'ex_o2{k}_body', lathe(prof, at, ax, 36, 'steel', closed=True), hb, L([(.052, .0040), (.052, .0068), (.060, .0066), (.062, .0044), (.062, .0036)], 'rubber', closed=True))
    if one: part('ex_o2f_lead', tube(ld, .0024, 'black_plastic', 12), cyl(pc - pa * .014, pc + pa * .012, .0046, 'black_plastic', 18, bevel=.001), cyl(pc + pa * .010, pc + pa * .021, .0020, 'brass', 12, bevel=.0006))          # a single wire with a round plug
    else: part(f'ex_o2{k}_lead', tube(ld, .0040, 'hose', 14), box(pc, (.022, .026, .017), 'grey_plastic', .002, 2, rot=R), box(pc + pa * .015, (.018, .012, .013), 'grey_plastic', .0015, 2, rot=R), box(pc + pw * .0095 + pa * .002, (.007, .020, .003), 'grey_plastic', .001, 2, rot=R),
         *[cyl(pc + pa * .020 + pu * i * .008 + pw * j * .003, pc + pa * .0225 + pu * i * .008 + pw * j * .003, .0012, 'brass', 8) for i in (-.5, .5) for j in (-1, 1)])
    part(f'ex_o2{k}_element', L([(-.0205, 0), (-.0202, .0020), (-.0190, .0033), (-.017, .0038), (-.002, .0044), (.002, .0062), (.006, .0062), (.0075, .0050), (.018, .0048), (.018, .0026), (-.016, .0024), (-.0185, .0014), (-.019, 0)], 'white_plastic', seg=28), L([(-.0208, 0), (-.0205, .0021), (-.0192, .0035), (-.017, .0040), (-.007, .0044), (-.007, .0042), (-.017, .00385), (-.0191, .0033), (-.0203, .0019), (-.0205, 0)], 'steel_dark', seg=28))
    if not one: part(f'ex_o2{k}_heater', L([(-.0172, 0), (-.0168, .0012), (-.0160, .0017), (.030, .0017), (.030, 0)], 'white_plastic', seg=16), spring(at + a * -.014, at + a * .004, .0019, .0005, 9, 'filament', 6), *[tube([at + a * .024 + u * s * .0018, at + a * .036 + u * s * .0026, at + a * .050 + u * s * .0022], .0006, 'steel', 6) for s in (1, -1)])
if A16: sensor('f', O2E, EE, [(O2E + EE * .115)[:], (.205, BELL_Y + .012, .470)], (.206, BELL_Y + .010, .520), (0, -.25, .97))
else: sensor('f', O2F, fdir, [(.196, .425, .408), (.194, .374, .455)], (.218, BELL_Y + .020, .497), (0, -.4, .9))

# ========================================================= catalyst
part('ex_gasket_cat_front', gasket2(CATF + CA * .0008, CA, (.35, 0, 1), .0275, .086)); part('ex_gasket_cat_rear', gasket2(CATR - CA * .0008, CA, (.35, 0, 1), .0275, .086))
CU = (X - CA * CA.x).normalized(); CV = Z; cs = CATF + CA * .0016; ell = sup(1, 1, 2.3, 56)
def cat_st(g=0): return [(d * KL, *q) for d, *q in [(.009, .0268 + g, .0268 + g), (.030, .0268 + g, .0268 + g), (.040, .029 + g, .028 + g), (.066, .054 + g, .0395 + g), (.074, .057 + g, .0420 + g), (.236, .057 + g, .0420 + g), (.244, .054 + g, .0395 + g), (.270, .029 + g, .028 + g), (.281, .0268 + g, .0268 + g), (.3025, .0268 + g, .0268 + g)]]
nose_ = lambda S: [(d, min(a, .0246 + .0268 * max(0, d - .012) / .05 + (a - .0268)), min(b, .0246 + .0268 * max(0, d - .012) / .05 + (b - .0268))) if A16 and d < .040 else (d, a, b) for d, a, b in S]          # smaller opening in front on the 1.6 car (est)
O_ = [body(ell, nose_(cat_st()) + nose_(cat_st(-.0016))[::-1], cs, CU, CV, CA, 'exhaust', closed=True), flange2(cs + CA * .0045, CA, (.35, 0, 1), .0262, .086, .009), flange2(CATR - CA * .0061, CA, (.35, 0, 1), .0262, .086, .009)]
O_ += [body(ell, [(d - .003, .0572, .0422), (d - .001, .0588, .0438), (d + .001, .0588, .0438), (d + .003, .0572, .0422), (d + .003, .0569, .0419), (d - .003, .0569, .0419)], cs, CU, CV, CA, 'exhaust', closed=True) for d in (.096, .162, .228)]
def lid(o, c, w, ax, up, mt='exhaust'):          # splits a closed piece: the half on the side `up` of c, over the length w along ax, becomes a piece of its own
    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); up = (up - ax * up.dot(ax)).normalized(); M = Matrix((ax.cross(up), ax, up)).transposed(); bx = lambda: box(c + up * .1, (.3, w, .2), mt, 0, 1, rot=M); m_ = q.modifiers.new('b', 'BOOLEAN'); m_.operation = 'INTERSECT'; m_.solver = 'EXACT'; m_.object = b_ = bx(); apply(q); bpy.data.objects.remove(b_); return cut(o, bx()), q
sp_ = [lid(o, cs + CA * .155 * KL, .222 * KL, CA, Z) for o in (O_[0], *O_[3:])]; part('ex_cat_shell', *[a for a, _ in sp_], *O_[1:3]); part('ex_cat_shell_upper', *[b for _, b in sp_])
def brick(d0, d1, hx=.0515, hz=.0365, c=.0033, wall=.00030):
    vs, fs = [], []; P = lambda a, b, d: cs + CA * d + CU * a + CV * b; n = int(hx / c) + 1; m = int(hz / c) + 1; R = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; q, h = c / 2, c / 2 - wall / 2
    for i in range(-n, n + 1):
        for j in range(-m, m + 1):
            x, z = i * c, j * c
            if ((abs(x) + c / 2) / hx) ** 2.3 + ((abs(z) + c / 2) / hz) ** 2.3 > 1: continue
            b = len(vs)
            for d in (d0, d1): vs.extend([P(x + e * q, z + f * q, d) for e, f in R] + [P(x + e * h, z + f * h, d) for e, f in R])
            for k in range(4): l = (k + 1) % 4; fs.extend([(b + k, b + l, b + 4 + l, b + 4 + k), (b + 8 + k, b + 12 + k, b + 12 + l, b + 8 + l), (b + 4 + k, b + 4 + l, b + 12 + l, b + 12 + k)])
            for k, (di, dj) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):          # outer wall where no cell follows
                if ((abs(x + di * c) + c / 2) / hx) ** 2.3 + ((abs(z + dj * c) + c / 2) / hz) ** 2.3 > 1: l = (k + 1) % 4; fs.append((b + k, b + 8 + k, b + 8 + l, b + l))
    S = lambda g, d: [P(a, b, d) for a, b in sup(hx + g, hz + g, 2.3, 56)]
    return join([new('brick', vs, fs, 'gasket'), loft([S(-.0034, d0 + .0006), S(.0006, d0), S(.0006, d1), S(-.0034, d1 - .0006)], 'gasket', closed=True)])
part('ex_cat_brick_front', brick(.082, .157)); part('ex_cat_brick_rear', brick(.168, .243))
mt_ = [lid(o, cs + CA * .162, .4, CA, Z, 'friction') for o in [body(ell, [(a, .0523, .0373), (a, .0553, .0403), (b, .0553, .0403), (b, .0523, .0373)], cs, CU, CV, CA, 'friction', closed=True) for a, b in ((.084, .155), (.170, .241))]]; part('ex_cat_mat', *[a for a, _ in mt_]); part('ex_cat_mat_upper', *[b for _, b in mt_])
def cover(sg):         # covers round the catalyst: the lower one with rows of holes, the upper one closed
    def prof(s, t):
        e = max(0, 1 - max(0, abs(2 * s - 1) - .70) / .30); hw = .040 + .028 * e; hz = .034 + .0165 * e; q = abs(t); x = math.copysign(min(1, q * 1.22), t) * hw; z = hz * (1 if q < .50 else 1 - ((q - .50) / .50) ** 1.25 * .93)
        rib = .0030 * sum(math.exp(-((s - c) / .020) ** 2) for c in (.28, .5, .72)) * (1 if .42 < q < .85 else 0); return cs + CA * (.038 + .250 * s) + CU * x + CV * sg * (z + rib)
    g = perf(lambda s, t: prof(s, 2 * t - 1), 18, 16, .34, 'zinc', skip=lambda i, j: not (sg < 0 and 3 <= i <= 14 and 5 <= j <= 10))
    e = [seam([prof(.02 + .96 * k / 12, sd) for k in range(13)], .001, .007, 'zinc', side=CU * sd, only=(1,)) for sd in (1, -1)]; mod(g, 'SOLIDIFY', thickness=.0010, offset=0); return join([g] + e)
part('ex_cat_shield_lower', cover(-1)); part('ex_cat_shield_upper', cover(1))
fu = V((.35, 0, 1)); fu = (fu - CA * fu.dot(CA)).normalized()
def joint(c, d): return [hex_nut(c + fu * s * .043 - CA * d * .0092, -CA * d) for s in (1, -1)], [join([cyl(c + fu * s * .043 - CA * d * .022, c + fu * s * .043 + CA * d * .014, .005, 'steel_dark', 14, bevel=.001), lathe([(.0107, 0), (.0107, .0085), (.0135, .0085), (.0145, 0)], c + fu * s * .043, CA * d, 20, 'steel_dark')]) for s in (1, -1)]
for k, c, d in (('front', CATF, 1), ('rear', CATR, -1)): nu, st_ = joint(c, d); part('ex_cat_nuts_' + k, *nu); part('ex_cat_studs_' + k, *st_)

# ========================================================= pipe with pre-silencer
MR = .0252; R0, R1 = V((.100, 1.530, .183)), V((.112, 1.790, .172)); RA = (R1 - R0).normalized(); LR = (R1 - R0).length
mp1 = fillet_path([CATR, CATR + CA * .040, (.083, 1.460, .186), R0 - RA * .02, R0 + RA * .016], .06, 5)
SI = V((.108, 2.6840, .302))              # the silencer's inlet opening
mp2 = fillet_path([R1 - RA * .016, R1 + RA * .03, (.119, 1.990, .156), (.126, 2.120, .146), (.130, 2.340, .148), (.150, 2.462, .224), (.186, SI.y - .002, SI.z), SI, SI - X * .02], .064, 9)          # inboard of the rear brace's tubes, over its cross tube (photos of a 1996 and a 1992 car from below)
O_ = [tube(mp1, MR, 'cast_alu', 26, wall=.0015), tube(mp2, MR, 'cast_alu', 28, wall=.0015), flange2(CATR + CA * .0045, CA, (.35, 0, 1), .0252, .086, .009), lathe([(0, .031), (.004, .029), (.007, .0258), (.007, .0252), (0, .0252)], CATR + CA * .009, CA, 32, 'exhaust', closed=True)]
OBD2 = YEAR > 1995; rb, rt = on(mp1, 1.441); rdir = V((.36, 0, .93)); rdir = (rdir - rt * rdir.dot(rt)).normalized(); O2R = rb + rdir * (MR + .0065)
if OBD2: O_[0] = cut(O_[0], cyl(rb + rdir * .010, rb + rdir * .05, .0100, 'exhaust', 20)); O_.append(boss(rb, rdir, MR))          # second oxygen sensor: 1996 and later
hk = lambda pts, r=.005: join([tube(fillet_path(pts, .012, 5), r, 'zinc_yellow', 14), lathe([(-.0012, 0), (-.0012, .0075), (.0012, .0075), (.0012, 0)], pts[-1], V(pts[-1]) - V(pts[-2]), 18, 'zinc_yellow')])       # rod with a stop collar
O_ += [hk([(.074, 1.409, .168), (.050, 1.411, .150), (-.166, 1.411, .150)]), hk([(.145, 1.705, .174), (.160, 1.705, .174), (.170, 1.705, .188), (.170, 1.752, .188)])]
part('ex_mid_pipe', *O_)
rc = [(0, .0258), (.006, .0268), (.020, .0385), (.026, .0405), (.030, .0400), (LR - .030, .0400), (LR - .026, .0405), (LR - .020, .0385), (LR - .006, .0268), (LR, .0258)]
rs_ = lid(lathe(rc + [(d, r - .0014) for d, r in reversed(rc[1:-1])], R0, RA, 48, 'zinc', closed=True), R0 + RA * LR / 2, .4, RA, Z, 'zinc'); part('ex_resonator', rs_[0]); part('ex_resonator_upper', rs_[1])
part('ex_resonator_core', perf_tube(R0 + RA * .0165, R1 - RA * .0165, MR - .0004, 30, 16, .27), lathe([(.032, .0262), (.032, .0382), (LR - .032, .0382), (LR - .032, .0262)], R0, RA, 40, 'friction', closed=True))
if OBD2: sensor('r', O2R, rdir, [(.136, 1.478, .296), (.122, 1.432, .345), (.102, 1.360, .368)], (.085, 1.313, .372), (-.3, -.95, 0))
def gutter(path, y0, y1, r, a, dv_, st=.02):          # sheet gutter with flared edges
    seg = resample(path, y0, y1, st); rows = []
    for i, p in enumerate(seg):
        t = (seg[min(i + 1, len(seg) - 1)] - seg[max(0, i - 1)]).normalized(); s = V(dv_); s = (s - t * s.dot(t)).normalized(); w = t.cross(s); e = .0035 * (i in (0, len(seg) - 1)); rows.append([p + (s * math.cos(q) + w * math.sin(q)) * (r + g - e) for q, g in [(math.radians(a * f), g) for f, g in ((-1.10, .0110), (-1.0, .0035), (-.72, .0012), (-.4, 0), (0, 0), (.4, 0), (.72, .0012), (1.0, .0035), (1.10, .0110))]])
    return sheet(rows, .0009, 'zinc', 'dsh', 1)
part('ex_mid_pipe_shield', gutter(mp2, 2.050, 2.345, MR + .0085, 82, (-.80, 0, .60)), *[clampband(*on(mp2, y), MR + .0002, .016, (-.55, 0, -.83)) for y in (2.072, 2.322)],
     *[box(on(mp2, y)[0] + V((-.80, 0, .60)) * (MR + .0050), (.012, .014, .0075), 'zinc', .001, 1, rot=Matrix.Rotation(math.radians(-53), 3, 'Y')) for y in (2.072, 2.322)])
part('ex_resonator_shield', gutter([R0 - RA * .02, R0 + RA * LR * .5, R1 + RA * .035, R1 + RA * .06], R0.y + .060, R1.y + .045, .0490, 62, (-.90, 0, .43), .03), *[box(R0 + RA * d + V((-.90, 0, .43)) * .0448, (.010, .016, .0095), 'zinc', .001, 1, rot=Matrix.Rotation(math.radians(-64), 3, 'Y')) for d in (.085, LR - .045)])

# ========================================================= silencer (lies across the car behind the axle)
ML, ME = V((.092, 2.654, .284)), V((-.352, 2.728, .284)); MA = (ME - ML).normalized(); LM = (ME - ML).length; MU = (Y - MA * MA.y).normalized(); MV = Z; MH = (.0950, .1020); so = sup(1, 1, 2.08, 72)
mp = lambda d, a, b: ML + MA * d + MU * a + MV * b
O_ = [body(so, [(.002, *MH), (LM - .002, *MH), (LM - .002, MH[0] - .0014, MH[1] - .0014), (.002, MH[0] - .0014, MH[1] - .0014)], ML, MU, MV, MA, 'zinc', closed=True)]
im = SI - ML; T1 = (im.dot(MU), im.dot(MV), MR); T2, T3 = (-.028, .046, .021), (-.034, -.032, .0225)
ENDS = []
for e, sg, T in ((0, 1, T1), (LM, -1, T3)):       # end plates, folded round the shell's edge: a proud rolled rim, the plate set back inside it
    E_ = [body(so, [(e + sg * d, MH[0] + g, MH[1] + g) for d, g in ((.013, .0002), (.013, .0026), (.010, .0040), (.002, .0044), (-.0010, .0036), (-.0022, .0014), (-.0016, -.0012), (.0062, -.0040), (.0062, -.0056), (-.0006, -.0030), (.0008, .0002))], ML, MU, MV, MA, 'zinc', closed=True)]
    E_.append(plate([(a * (MH[0] - .0050), b * (MH[1] - .0050)) for a, b in so], .0016, mp(e + sg * .0070, 0, 0), MU, MV, [(T[0], T[1], T[2] + .0004)], 'zinc', .0004)); E_.append(ring(mp(e + sg * .0055, T[0], T[1]), MA, T[2] + .006, T[2], .004, 'zinc', 36, .0015)); ENDS.append(E_)
onS = lambda t, g=0: (MH[0] * math.copysign(abs(math.cos(t)) ** (2 / 2.08), math.cos(t)) * (1 + g), MH[1] * math.copysign(abs(math.sin(t)) ** (2 / 2.08), math.sin(t)) * (1 + g))
for t0 in (2.03, 2.13): O_.append(loft([[mp(d, *onS(t, g)) for t, g in ((t0, -.004), (t0, .012), (t0 + .010, .018), (t0 + .022, .012), (t0 + .022, -.004))] for d in (.0135, LM - .0135)], 'zinc'))        # the two ridges of the lap seam
for tx, sz, d0, tc in (('M', .046, .190, -1.42), ('BP55', .026, .232, -1.42), ('7A07', .013, .285, -1.36)):       # raised marks on the underside, read from the inlet side
    t_ = text(tx, (0, 0, 0), sz, X, Y, .0012, 'zinc')
    for v_ in t_.data.vertices: a_, b_, h_ = v_.co; u_, w_ = onS(tc + a_ / .098, (h_ + .0010) / .098); v_.co = mp(d0 - b_, u_, w_)
    fix_normals(t_); O_.append(t_)
part('ex_silencer_shell', *O_)
def bp(d, holes): return plate([(a * (MH[0] - .0016), b * (MH[1] - .0016)) for a, b in so], .0016, mp(d, 0, 0), MU, MV, holes + [(a, b, r + .0008) for a, b, r in (T1, T2, T3)], 'steel_dark', .0004)
part('ex_silencer_baffles', bp(.135, [(.050, -.048, .009), (.075, -.018, .007), (.020, .077, .007)]), bp(.300, [(.022, -.062, .009), (.066, -.040, .008), (.020, .077, .007)]), *[body(so, [(d - .005, MH[0] - .0015, MH[1] - .0015), (d + .005, MH[0] - .0015, MH[1] - .0015), (d + .005, MH[0] - .0030, MH[1] - .0030), (d - .005, MH[0] - .0030, MH[1] - .0030)], ML, MU, MV, MA, 'steel_dark', closed=True) for d in (.135, .300)])
q = lambda T, d: mp(d, T[0], T[1])
def tubes(T, a, b): r = T[2]; return [tube([q(T, a), q(T, .150)], r, 'exhaust', 28, wall=.0013), perf_tube(q(T, .150), q(T, .285), r, 15, 18, .28, 'exhaust'), tube([q(T, .285), q(T, b)], r, 'exhaust', 28, wall=.0013)]
part('ex_silencer_tube_in', *tubes(T1, .006, .345)); part('ex_silencer_tube_mid', *tubes(T2, .085, .352)); part('ex_silencer_tube_out', *tubes(T3, .075, LM - .006))
to = q(T3, LM - .008); tp = fillet_path([to, to + MA * .078, (-.480, 2.812, .267), (-.494, 2.885, .270), (-.494, 2.988, .270)], .040, 9); TE, TD = tp[-1], (tp[-1] - tp[-2]).normalized()
part('ex_tail_pipe', tube(tp[:-1] + [TE - TD * .070], .0232, 'cast_alu', 28, wall=.0014), lathe([(-.090, .0236), (-.086, .0262), (-.004, .0270), (0, .0268), (0, .0252), (-.080, .0246), (-.088, .0234)], TE, TD, 40, 'cast_alu', closed=True), (lambda hr: hk([hr + V((.020, 0, .010)), hr + V((.040, 0, .034)), hr + V((.078, 0, .034))]))(tp[-1] - TD * .13))
sp = to + MA * .058; t0 = to + MA * .0115; dv = lambda c, y, z: c + V((0, y, z))        # stiffener between end plate and tail pipe
part('ex_tail_stiffener', loft([[dv(t0, -.030, .020), dv(t0, .030, .026), dv(t0, .030, .0236), dv(t0, -.030, .0176)], [dv(sp, -.017, .021), dv(sp, .017, .024), dv(sp, .017, .0216), dv(sp, -.017, .0186)]], 'exhaust'), loft([[dv(t0 + MA * e, *c) for c in ((-.032, .018), (.032, .024), (.032, .042), (-.032, .036))] for e in (-.0025, -.0005)], 'exhaust'))
hr = tp[-1] - TD * .13
part('ex_silencer_end_l', *ENDS[0], hk([mp(.005, .066, -.034), mp(-.030, .066, -.034), mp(-.030, .078, .044), mp(-.070, .078, .044)]), hk([mp(.005, .040, .058), mp(-.026, .048, .058), mp(-.030, .078, .044)])); part('ex_silencer_end_r', *ENDS[1], hk([mp(LM - .005, -.060, .020), mp(LM + .030, -.060, .020), mp(LM + .075, -.060, .046)]))
# ---------- rubbers and body hooks
def rubber(pid, c, ax, upv, L=.030, w=.020):
    """Rubber ring: lower hole on the pipe's rod, upper hole on the body's hook. ax = direction of both rods; c = lower hole."""
    ax = V(ax).normalized(); upv = V(upv); upv = (upv - ax * upv.dot(ax)).normalized(); s = upv.cross(ax); h = L; r = .0185
    o = [(r * math.cos(t), r * math.sin(t)) for t in [math.pi + math.pi * k / 12 for k in range(13)]] + [(r * math.cos(t), h + r * math.sin(t)) for t in [math.pi * k / 12 for k in range(13)]]
    side = [round_poly([(sg * .0085, h * .24), (sg * .0135, h * .30), (sg * .0135, h * .70), (sg * .0085, h * .76)], .002, 3) for sg in (1, -1)]
    part(pid, plate(o, w, c, s, upv, [(0, 0, .0052), (0, h, .0052)] + side + [round_poly([(-.0045, h * .5 - .002), (.0045, h * .5 - .002), (.0070, h * .5 + .0025), (-.0070, h * .5 + .0025)], .001, 2)], 'rubber', .002)); return V(c) + upv * h
def bodyhook(pid, h, ax, plate_c, pn, pu, size=(.050, .026)):
    """Hook on the body: a bent rod through the rubber, welded to a small plate with two bolts."""
    ax, pn, pu = V(ax).normalized(), V(pn).normalized(), V(pu).normalized(); pv = pn.cross(pu); pc = V(plate_c)
    part(pid, hk([pc + pn * .001, pc + pn * .014, V(h) - ax * .030, V(h) + ax * .018]), plate(round_poly([(-size[0] / 2, -size[1] / 2), (size[0] / 2, -size[1] / 2), (size[0] / 2, size[1] / 2), (-size[0] / 2, size[1] / 2)], .008, 5), .003, pc, pu, pv, [(-size[0] * .32, 0, .0044), (size[0] * .32, 0, .0044)], 'steel_dark', .0008), *[bolt(pc + pu * s * size[0] * .32 + pn * .0016, pn, .008, .012) for s in (1, -1)])
h = rubber('ex_hanger_front', (-.150, 1.411, .150), X, Z); bodyhook('ex_hanger_front_hook', h, X, (-.215, 1.411, .202), -Z, Y)
h = rubber('ex_hanger_mid', (.170, 1.738, .188), Y, (.05, 0, 1)); bodyhook('ex_hanger_mid_hook', h, Y, (.200, 1.7035, .2620), (0, .92, -.39), X, (.046, .024))
h = rubber('ex_hanger_silencer_l', mp(-.056, .078, .044), MA, Z); bodyhook('ex_hanger_silencer_l_hook', h, MA, V((h.x + .052, h.y, .4155)), -Z, Y)
h = rubber('ex_hanger_silencer_r', mp(LM + .061, -.060, .038), (-.88, 0, .47), (.45, 0, .89)); bodyhook('ex_hanger_silencer_r_hook', h, (.88, 0, -.47), V((h.x - .062, h.y, .4155)), -Z, Y)
h = rubber('ex_hanger_tail', hr + V((.064, 0, .034)), X, Z); bodyhook('ex_hanger_tail_hook', h, -X, V((h.x + .056, h.y, .4155)), -Z, Y)
# ---------- heat shields on the body
def tray(f, nu, nv, t=.0009, m='zinc', sub=1): return sheet([[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)], t, m, 'tray', sub)
def lin(x, T):       # straight lines between the points of a table
    for (a, p), (b, q) in zip(T, T[1:]):
        if x <= b: return p + (q - p) * max(0, x - a) / (b - a)
    return T[-1][1]
def bump(x, a, b, e): return max(0, min(1, (x - a) / e, (b - x) / e))          # a raised strip from a to b with sloping ends e
def dish(u, v, c, su, sv): return math.exp(-(((u - c[0]) * su / .013) ** 4 + ((v - c[1]) * sv / .013) ** 4))        # round seat of a bolt
# outlines, strips and bolt places from a photo of both shields taken off. u runs along the shield, v across it
TUB = [(.10, .19), (.12, .94), (.60, .92), (.90, .32)]
def tuz(u, v): return .283 + .032 * (1 - abs(2 * v / .82 - 1) ** 3 if v < .82 else 0) - max(0, v - .60) * .055 - .0042 * max(bump(v, .05, .66, .06) * max(bump(u, c - .034, c + .034, .016) for c in (.31, .46, .735)), bump(v, .46, .74, .06) * bump(u, .055, .125, .016)) + .0035 * max(dish(u, v, c, .39, .112) for c in TUB)
def tun(s, t): v = t * lin(s, [(0, .78), (.04, .84), (.08, 1), (.16, 1), (.21, .80), (.50, .80), (.55, 1), (.64, 1), (.69, .84), (.84, .80), (1, .58)]); return V((.044 + .112 * v, 1.020 + .390 * s, tuz(s, v)))
part('ex_shield_tunnel', tray(tun, 56, 22, sub=0), *[bolt((.044 + .112 * v, 1.020 + .390 * u, tuz(u, v) - .0010), -Z, .006, .010) for u, v in TUB])
SIB = [(.28, .24), (.27, .70), (.93, .22), (.95, .64)]
def msz(u, v): return .4120 - max(0, v - .80) * .27 - .0040 * max(bump(v, .06, .74, .04) * bump(u, .790, .825, .012), bump(v, .37, .65, .04) * bump(u, .543, .577, .012), bump(v, .06, .25, .04) * bump(u, .638, .672, .012), bump(v, .41, .63, .04) * bump(u, .440, .474, .012), bump(v, .19, .34, .035) * bump(u, .39, .55, .015), bump(v, .50, .60, .04) * bump(u, -.1, .16, .05)) + .0030 * max(dish(u, v, c, .54, .285) for c in SIB)
def msp(u, v): return V((.150 - .54 * u, 2.505 + .285 * v + .085 * u, msz(u, v)))
def msh(s, t):
    a = lin(s, [(0, .35), (.19, .34), (.215, .28), (.235, .08), (.30, .02), (.90, 0), (.96, .08), (1, .20)]); b = lin(s, [(0, .95), (.22, 1), (.75, 1), (.785, .80), (.965, .79), (1, .70)]); return msp(s, a + (b - a) * t if b <= .81 else a + (.80 - a) * t / .84 if t <= .84 else .80 + (b - .80) * (t - .84) / .16)
part('ex_shield_silencer', tray(msh, 64, 25, sub=0), *[bolt(msp(u, v) - Z * .0010, -Z, .006, .010) for u, v in SIB])

# ========================================================= fuel tank, traced from Mazda's side elevation: tilted, its welded flange rising to the rear, body above it, sump below it in front
def rr(hx, y0, y1, r, z0, z1, m=8): return [V((a, b, z0 + (z1 - z0) * (b - y0) / (y1 - y0))) for a, b in round_poly([(-hx, y0), (hx, y0), (hx, y1), (-hx, y1)], r, m)]
FZ = lambda y: .3466 + (y - 1.773) * .2531; TT = lambda y: .6160 + (y - 2.051) * .1926; TK = 'black_paint'      # middle plane of the flange; top of the tank
SUMP = [(.040, 1.842, 1.945, .025, .2525, .2740), (.026, 1.832, 1.966, .030, .2570, .2870), (.018, 1.828, 1.978, .032, .2680, .3010), (.008, 1.823, 2.012, .034, .3200, .3640), (.001, 1.8215, 2.034, .036, FZ(1.8215) - .0085, FZ(2.034) - .0085), (-.002, 1.8200, 2.039, .038, FZ(1.8200) - .0036, FZ(2.039) - .0036)]       # inset from the lobe's widest outline, y front and rear, corner, z
LOBES = [(.052, .280), (-.280, -.147)]          # two lobes of the sump: propeller shaft and power plant frame pass between them
lowS = [(.2980, 1.8180, 2.2560, .045, FZ(1.8180) - .0036, FZ(2.2560) - .0036), (.3100, 1.8160, 2.2760, .050, FZ(1.8160) - .0024, FZ(2.2760) - .0030), (.3165, 1.8150, 2.2860, .054, FZ(1.8150) - .0010, FZ(2.2860) - .0015), (.3180, 1.8180, 2.2900, .056, FZ(1.8180) + .0045, FZ(2.2900) + .0045), (.3165, 1.8389, 2.2885, .058, .4050, .5230), (.3145, 1.8633, 2.2875, .060, .4650, .5750), (.3110, 1.8833, 2.2865, .062, .5140, .6020)]
upS = [(.3108, 1.8836, 2.2864, .062, .5145, .6025), (.3103, 1.8853, 2.2860, .062, .5190, .6065), (.3070, 1.8943, 2.2830, .062, .5410, .6250), (.3000, 1.9060, 2.2760, .060, .5660, .6430), (.2880, 1.9200, 2.2640, .056, TT(1.9200) - .0055, TT(2.2640) - .0050), (.2700, 1.9400, 2.2450, .050, TT(1.9400), TT(2.2450))]
def rbt(hx, y0, y1, r, z0, z1, m=8):       # a level of the tank's body: the left rear corner is cut off at an angle, the filler leaves there
    return [V((a, b, z0 + (z1 - z0) * (b - y0) / (y1 - y0))) for a, b in round_poly([(-hx, y0), (hx, y0), (hx, y1 - .125), (hx - .185, y1), (-hx, y1)], [r + .030, r + .030, .030, .030, r], m)]
def skin_(S): return [rbt(a - .001, b + .001, c - .001, r - .001, z0, z1) for a, b, c, r, z0, z1 in S]
def tilt(o, zf):        # drop a flat plate built at z = 0 onto a tilted plane
    apply(o)
    for v in o.data.vertices: v.co.z += zf(v.co.y)
    return o
SHF = [(-.34, 2.050), (-.286, 2.058), (-.200, 2.078), (-.111, 2.112), (-.045, 2.170), (-.005, 2.220), (.020, 2.252), (.050, 2.300)]       # foot of the step in front of the low shoulder, across
def low_corner(x, y, z):          # the right rear corner is a low shoulder: the spare wheel lies above it. Everything over the flange is pressed down there to 0.528
    s_ = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t))); e = lin(x, SHF) if x < .050 else 9; w = s_((y - e + .030) / .045); zb = FZ(y) + .014
    return z if w == 0 or z <= zb else z + w * (zb + (z - zb) * (.528 - zb) / (TT(y) - zb) - z)
def corner(o):          # needs edges where the shoulder bends
    apply(o); b = bmesh.new(); b.from_mesh(o.data)
    xs = [-.3205 + .0125 * k for k in range(30)]
    for x in xs: bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(x, 0, 0), plane_no=X, dist=1e-6)
    for x0, x1 in zip(xs, xs[1:]):          # edges that follow the step: each strip is cut along the line of the step itself
        e0, e1 = lin(x0, SHF), lin(x1, SHF); n = V((e0 - e1, x1 - x0, 0)).normalized()
        for d in (-.032, -.025, -.018, -.0075, .003, .010, .017):
            f = [q for q in b.faces if x0 - 1e-5 < q.calc_center_bounds().x < x1 + 1e-5]; bmesh.ops.bisect_plane(b, geom=list({v for q in f for v in q.verts}) + list({v for q in f for v in q.edges}) + f, plane_co=(x0, e0 + d, 0), plane_no=n, dist=2e-6)
    for v in b.verts: v.co.z = low_corner(*v.co)
    b.to_mesh(o.data); b.free(); return o
XY = lambda L: [(p.x, p.y) for p in L]; r0 = lambda hx, a, b, r: XY(rr(hx, a, b, r, 0, 0)); fN = V((0, -.2531, 1)).normalized(); b0 = lambda hx, a, b, r: XY(rbt(hx, a, b, r, 0, 0))
TB = [(-.303, 1.824), (.302, 1.827), (.316, 2.278), (.139, 2.318), (-.267, 2.318)]; fp_ = lambda x, y, d=0: V((x, y, FZ(y))) + fN * d
def lobe(k, i, g=0):
    d, a, b, r, z0, z1 = SUMP[i]; xa, xb = LOBES[k]; il, ir = (.35, 1) if k == 0 else (1, .35); x0, x1 = xa + d * il + g, xb - d * ir - g; return [p + X * (x0 + x1) / 2 for p in rr((x1 - x0) / 2, a + g, b - g, r - g, z0, z1)]
def fan(L, dz=0): return new('fan', [p + Z * dz for p in L], [tuple(range(len(L)))], TK)
def rimz(S, e): hx, a, b, r, z0, z1 = S; return loft([rbt(hx + g, a - g, b + g, r, z0 + d, z1 + d) for d, g in e], TK, closed=True)
low = loft([rbt(*s) for s in lowS[:3]] + skin_(lowS[:3])[::-1], TK, closed=True); UP0 = (.3178, 1.8165, 2.2895, .056, FZ(1.8165) + .0006, FZ(2.2895) + .0006); body_ = [UP0] + lowS[3:] + upS[1:]
fo = round_poly([(.337, 1.761), (.337, 2.312), (.300, 2.336), (.108, 2.336), (.090, 2.305), (-.215, 2.305), (-.232, 2.336), (-.300, 2.336), (-.337, 2.300), (-.337, 1.814), (-.318, 1.807), (-.291, 1.797), (-.284, 1.761)], [.045, .02, .02, .012, .012, .012, .012, .02, .02, 0, 0, 0, 0], 6)       # right front corner left out for the fuel pipes, as before; rear edge between the bolts stands back
flg = tilt(plate(fo, .0008, (0, 0, -.0004), X, Y, [b0(.3175, 1.8155, 2.2895, .056)] + [(x, y, .0045) for x, y in TB], TK, .0002), FZ); flgu = tilt(plate(fo, .0008, (0, 0, .0005), X, Y, [b0(.3175, 1.8155, 2.2895, .056)] + [(x, y, .0045) for x, y in TB], TK, .0002), FZ)
pan = tilt(plate(b0(.2982, 1.8178, 2.2562, .045), .0011, (0, 0, -.0032), X, Y, [[(p.x, p.y) for p in lobe(k, 5)] for k in (0, 1)], TK, .0002), FZ)
sump = [o for k in (0, 1) for o in (loft([lobe(k, i) for i in range(6)] + [lobe(k, i, .001) for i in range(5, 0, -1)] + [[p + Z * .0010 for p in lobe(k, 0, .001)]], TK, cap=False), fan(lobe(k, 0)), fan(lobe(k, 0, .001), .0010))]
part('ex_tank_lower', low, pan, *sump, flg,
     lathe([(0, 0), (0, .0095), (-.004, .0095), (-.0055, .008), (-.0055, 0)], (.17, 1.892, .2622), (0, -.204, .979), 6, 'zinc_yellow'), ring((.17, 1.892, .2628), (0, -.204, .979), .0125, .006, .0016, 'copper', 28))
PCx, PCy = .169, 2.028; tn = V((0, -.1926, 1)).normalized(); tv = V((0, 1, .1926)).normalized(); PC = V((PCx, PCy, TT(PCy))); TR = Matrix((X, tv, tn)).transposed()
top = lambda x, y, d=0: V((x, y, TT(y))) + tn * d
def stad(L, W, m=14): return [((L - W) * s + W * s * math.cos(t), W * s * math.sin(t)) for s in (1, -1) for t in [math.pi * (k / m - .5) for k in range(m + 1)]]       # long axis first
at_ = lambda o, c: [(c[0] + a, c[1] + b) for a, b in o]; VX, VY = .017, 2.073
nkp = fillet_path([(.195, 2.175, .5560), (.215, 2.218, .5600), (.231, 2.252, .5660), (.243, 2.278, .5720)], .02, 5); nd = (nkp[-1] - nkp[-2]).normalized(); nk = nkp[-1]        # filler port
vt = fillet_path([(.235, 2.160, .5950), (.256, 2.205, .5970), (.272, 2.238, .6010), (.285, 2.262, .6050)], .012, 5)
BRK = (-.138, 1.975)          # bracket of the check valve, welded on: a low foot in front, a raised seat behind, 30 by 74 mm
def valvebr():
    x, y = BRK; return [box(top(x, y - .0265, .0012), (.030, .021, .0018), TK, .0006, 1, rot=TR), box(top(x, y - .0160, .0050), (.030, .0018, .0090), TK, .0005, 1, rot=TR), box(top(x, y + .0085, .0088), (.030, .0500, .0018), TK, .0006, 1, rot=TR), box(top(x, y + .0320, .0050), (.030, .0018, .0090), TK, .0005, 1, rot=TR)]
def ring_():          # welded ring round the pump opening
    o = plate(stad(.0935, .0710), .0013, (0, 0, .0009), X, Y, [stad(.0845, .0580)], TK, .0003); apply(o); o.data.transform(Matrix.Translation(PC) @ TR.to_4x4()); return o
part('ex_tank_upper', corner(loft([rbt(*s) for s in body_] + skin_(body_)[::-1], TK, closed=True)), flgu, corner(tilt(plate(b0(.2705, 1.9395, 2.2455, .050), .0012, (0, 0, -.0004), X, Y, [at_(stad(.0840, .0575), (PCx, PCy)), (VX, VY, .016)], TK, .0003), TT)),
     *[box(top(x, y), (w, d, .004), TK, .0019, 3, rot=TR) for x, y, w, d in ((.030, 2.135, .09, .010), (-.086, 2.072, .040, .036))], *valvebr(), ring_(),
     tube(nkp, .0205, TK, 32, wall=.0015), ring(nk - nd * .004, nd, .0218, .0200, .004, TK, 32, .001), lathe([(0, .031), (.004, .029), (.009, .0225), (.011, .0205), (0, .0205)], (.2165, 2.2210, .5605), (.42, .895, .15), 32, TK, closed=True), tube(vt, .0065, TK, 16, wall=.001), lathe([(0, .012), (.004, .010), (.006, .0065), (0, .0065)], (.2525, 2.1975, .5967), (.42, .90, .08), 20, TK, closed=True))
def baf(x, sump):
    o = [(b + .0055, z0) for a, b, c, r, z0, z1 in (SUMP[1:4] if sump else lowS[:1]) + lowS[3:-1] + upS[1:-1]] + [(c - .0055, z1) for a, b, c, r, z0, z1 in (upS[1:-1])[::-1] + lowS[:-1][::-1] + (SUMP[1:5][::-1] if sump else [])]
    o = [(a, b + (.0025 if b < .45 else -.0050 if b > .56 else 0)) for a, b in round_poly(o, .003, 2)]
    low_ = [(2.120, .487, .014), (2.190, .500, .011)] if sump else []          # round holes in the lowered part are cut after the bending
    b_ = corner(join([plate(o, .0012, (x, 0, 0), Y, Z, ([(1.865, .300, .010), (1.920, .315, .010)] if sump else []) + [(1.890, .410, .018), (1.970, .470, .022)] + ([] if sump else [(2.060, .510, .022), (2.150, .540, .020)]), 'steel', .0003), box((x + .006, 2.065, TT(2.065) - .0062), (.014, .200, .0012), 'steel', .0003, 1, rot=TR)])); return cut(b_, [cyl((x - .004, a, b), (x + .004, a, b), q, 'steel', 24) for a, b, q in low_]) if low_ else b_
part('ex_tank_baffle_r', baf(-.205, True)); part('ex_tank_baffle_c', baf(-.032, False))
def pad(x0, x1, y): return [box(top(x0 + (x1 - x0) * (k + .5) / 6, y, .0065), ((x1 - x0) / 6 + .0004, .024, .013), 'rubber', .0015, 1, rot=TR) for k in range(6)]
part('ex_tank_pad', *pad(-.018, .21, 2.158))
part('ex_tank_plates', *[bolt(fp_(x, y, -.0008), -fN, .008, .020) for x, y in TB])

# ========================================================= pump and sender. Two frames: the plate lies on the tank's top (TM), the pump leans forward into the sump (PMx)
UP = V((0, .267, .964)).normalized(); FW = X.cross(UP); ZL, PMX = .372, PCx - .012; PO = V((PMX, 1.899, .2778))          # pump axis; local z .372 is the neck of the strainer
LM_ = Matrix((X, -FW, UP)).transposed(); L = lambda x, y, z: PO + LM_ @ V((x - PMX, y, z - ZL))         # local point: x, y back from the pump's axis, z along it
LM4 = Matrix.Translation(PO) @ LM_.to_4x4() @ Matrix.Translation(V((-PMX, 0, -ZL))); TM4 = Matrix.Translation(PC) @ TR.to_4x4() @ Matrix.Translation(-PC)
def put(M, o): apply(o); o.data.transform(M); return o
PP = PC + Z * .0062; scr = [(.049, -.0600), (-.0116, -.0650), (-.049, -.0600), (-.0865, -.0175), (-.0865, .0145), (-.049, .0600), (-.0116, .0650), (.049, .0600), (.0865, .0145), (.0865, -.0175)]
put(TM4, part('ex_pump_gasket', plate(stad(.0930, .0705), .0028, PC + Z * .0028, X, Y, [stad(.0825, .0560)] + [(a, b, .0026) for a, b in scr], 'rubber', .0004)))
pp = [plate(stad(.0940, .0715), .0020, PP - Z * .0010, X, Y, [(a, b, .003) for a, b in scr], 'zinc_yellow', .0006)]; ends = {}; nip = {'feed': V((-.004, .016, 0)), 'ret': V((.022, -.002, 0))}
for k, d in nip.items():        # two bent outlets: feed and return
    a = PP + d; e = a + V((-.010, -.034, .022 if k == 'feed' else .019)); f = (e - a - Z * .015).normalized(); pts = fillet_path([a - Z * .002, a + Z * .015, e, e + f * .018], .011, 6); f = (pts[-1] - pts[-2]).normalized()
    pp += [tube(pts, .0042, 'zinc_yellow', 16, wall=.0009), ring(pts[-1] - f * .010, f, .0050, .004, .003, 'zinc_yellow', 20, .001), ring(a + Z * .001, Z, .0085, .004, .003, 'zinc_yellow', 24, .001)]; ends[k] = (TM4 @ pts[-1], TR @ f)
cn = PP + V((-.040, .022, 0)); pp += [lathe([(0, 0), (0, .0125), (.002, .0125), (.003, .0105), (.010, .0100), (.010, 0)], cn, Z, 28, 'white_plastic'), box(cn + Z * .014, (.017, .020, .011), 'white_plastic', .0015, 2), box(cn + Z * .021, (.013, .016, .005), 'white_plastic', .001, 2), *[box(cn + V((a * .0035, b * .004, .024)), (.0022, .0008, .005), 'brass', .0002, 1) for a in (-1, 1) for b in (-1, 1)]]
put(TM4, part('ex_pump_plate', *pp, plate([(-.006, -.0045), (.006, -.0045), (.006, .0045), (-.006, .0045)], .0003, PP + V((.052, .010, .0003)), X, Y, (), 'label_white', .0001), text('B61P' if A16 else 'BPE8', PP + V((.052, .010, .0006)), .0042, X, Y, .0002, 'black_plastic')))
put(TM4, part('ex_pump_screws', *[join([lathe([(0, 0), (0, .0052), (.0012, .0052), (.0030, .0036), (.0034, 0)], PP + V((a, b, 0)), Z, 18, 'zinc'), box(PP + V((a, b, .0034)), (.0044, .0009, .0004), 'steel_dark', 0), box(PP + V((a, b, .0034)), (.0009, .0044, .0004), 'steel_dark', 0), cyl(PP + V((a, b, -.012)), PP + V((a, b, .0005)), .0022, 'zinc', 10)]) for a, b in scr]))
und = lambda x, y, d=.0022: TM4 @ (PP + V((x - PCx, y - PCy, -d)))       # point on the underside of the plate
PM = V((PMX, 0, 0)); PB, PT = .392, .452; yb = .0255           # pump axis, bottom and top of the metal case; carrier channel behind it
def channel(P, w=.008):
    s = []
    for p in P: s.append([p + X * a + (-FW) * b for a, b in ((-w, 0), (w, 0), (w, -.0045), (w - .0012, -.0045), (w - .0012, -.0012), (-w + .0012, -.0012), (-w + .0012, -.0045), (-w, -.0045))])
    return loft(s, 'zinc_yellow')
cx = PMX - .012; q = und(cx, 2.012); foot = lambda d, x, y, z1: tube(fillet_path([TM4 @ (PP + d - Z * .001), TM4 @ (PP + d - Z * .020), L(x, y, .610), L(x, y, z1)], .014, 5), .0040, 'zinc_yellow', 14, wall=.0009)
part('ex_pump_carrier', channel([L(cx, yb, .384), L(cx, yb, .600), q + tn * -.004, q]), put(TM4, box(PP + V((cx - PCx, 2.018 - PCy, -.0026)), (.022, .026, .0012), 'zinc_yellow', .0004, 1)), put(LM4, box((PMX - .004, .008, .3835), (.034, .040, .0016), 'zinc', .0005, 1)),
     foot(nip['feed'], PMX + .006, -.001, .486), foot(nip['ret'], PMX + .030, .006, .386), *[put(LM4, box((PMX + .010, yb - .0045, z), (.044, .0014, .010), 'zinc_yellow', .0004, 1)) for z in (.470, .560)])
al = lambda pr, m='steel', seg=40, closed=False: lathe(pr, (PMX, 0, 0), Z, seg, m, closed=closed); pol = lambda r, t, z: V((PMX + r * math.cos(t), r * math.sin(t), z)); lp = lambda pid, *o: put(LM4, part(pid, *o))
lp('ex_pump_case', al([(PB, .0179), (PB, .0188), (PB + .001, .0192), (PT - .003, .0192), (PT, .0180), (PT, .0172), (PB + .002, .0178)], 'zinc_yellow', closed=True), ring((PMX, 0, .424), Z, .0212, .0190, .010, 'rubber', 40))
lp('ex_pump_base', al([(PB - .002, 0), (PB - .002, .0165), (PB + .003, .0176), (PB + .003, .0120), (PB + .001, 0)], 'cast_alu'))
lp('ex_pump_magnets', *[loft([[pol(r, c + s, z) for r, s in [(.0175, s) for s in (-1.1, -.55, 0, .55, 1.1)] + [(.0136, s) for s in (1.1, .55, 0, -.55, -1.1)]] for z in (.404, .444)], 'cast_iron') for c in (0, math.pi)])
lp('ex_pump_cap', al([(PT - .001, 0), (PT - .001, .0176), (PT + .004, .0178), (PT + .005, .0165), (PT + .020, .0155), (PT + .022, .0140), (PT + .024, 0)], 'black_plastic'), cyl((PMX + .006, -.001, PT + .018), (PMX + .006, -.001, PT + .040), .0052, 'black_plastic', 20, bevel=.001), box((PMX - .009, 0, PT + .028), (.008, .014, .016), 'black_plastic', .001, 2), ring((PMX + .006, -.001, PT + .0345), Z, .0062, .004, .003, 'rubber', 24, .001))
arm = [al([(.3915, 0), (.3915, .0015), (.470, .0015), (.470, 0)], 'steel_polished', 12)]
for k in range(8):       # armature: eight teeth with copper between them
    t = TAU * k / 8; tm = t + TAU / 16; Rk = Matrix.Rotation(tm, 3, 'Z')
    arm += [loft([[pol(r, t + a, z) for r, a in ((.0030, -.3), (.0060, -.12), (.0112, -.07), (.0122, -.33), (.0131, -.33), (.0131, .33), (.0122, .33), (.0112, .07), (.0060, .12), (.0030, .3))] for z in (.408, .440)], 'steel_dark'), box(pol(.0085, tm, .424), (.0060, .0042, .040), 'copper', .0015, 2, rot=Rk), box(pol(.0062, tm, .4525), (.0016, .0040, .009), 'copper', .0003, 1, rot=Rk)]
lp('ex_pump_rotor', *arm)
lp('ex_pump_impeller', al([(.3965, .0022), (.3965, .0125), (.4000, .0125), (.4000, .0022)], 'black_plastic', 40, True), *[box(pol(.0140, TAU * k / 30, .39825), (.0034, .0009, .0035), 'black_plastic', 0, 1, rot=Matrix.Rotation(TAU * k / 30, 3, 'Z')) for k in range(30)], ring((PMX, 0, .39825), Z, .0163, .0155, .0035, 'black_plastic', 48, .0002))
bag = []; fl_ = lambda y: .2525 + (y - 1.842) * .2087       # strainer: a cloth bag lying on the floor of the sump
for i in range(13):
    s = i / 12; w = .019 * (math.sin(math.pi * min(1, .12 + s * .95)) ** .35 if s < .97 else .55); hh = .0065 * math.sin(math.pi * (.10 + .83 * s)) ** .7 + .0008; yy = 1.922 - .066 * s; bag.append([V((PMX + a * w + .004 * math.sin(s * 5), yy, fl_(yy) + .0105 + b * hh + .0008 * math.sin(a * 9 + s * 11))) for a, b in sup(1, 1, 2, 28)])
part('ex_pump_strainer', loft(bag, 'natural_plastic'), put(LM4, cyl((PMX, 0, .3700), (PMX, 0, .3895), .0060, 'lens_amber', 22, bevel=.001)), put(LM4, lathe([(.3695, .0125), (.3725, .0120), (.3735, .006), (.3695, .006)], (PMX, 0, 0), Z, 26, 'lens_amber', closed=True)))
lp('ex_pump_cushion', ring((PMX, 0, .3870), Z, .0150, .0066, .0050, 'rubber', 32, .001), ring((PMX, 0, .3805), Z, .0085, .0060, .0035, 'steel', 20, .0004))
rl = lambda g, d: [V((PMX + a, b, fl_(b) + d)) for a, b in round_poly([(-.030 - g, 1.859 - g), (.046 + g, 1.859 - g), (.046 + g, 1.928 + g), (-.030 - g, 1.928 + g)], .012, 6)]
part('ex_tank_reservoir', loft([rl(.003, .0014), rl(.003, .0026), rl(0, .0026), rl(0, .040), rl(-.001, .041), rl(-.002, .040), rl(-.002, .0015)], 'steel', closed=True))
SB = V((PCx - .056, .024, .560))       # sender: box with the resistor card, arm and float (local frame)
sb = [box(SB + V((-.002, 0, 0)), (.030, .012, .040), 'black_plastic', .0015, 2), box(SB + V((-.002, -.0068, .001)), (.032, .0010, .040), 'zinc', .0004, 1), plate(round_poly([(-.013, -.017), (.011, -.017), (.011, .019), (-.013, .019)], .003, 3), .0012, SB + V((0, -.0079, 0)), X, Z, (), 'zinc', .0004), box(SB + V((.002, .003, .0215)), (.040, .024, .0022), 'black_plastic', .0008, 2), *[bolt(SB + V((a, .003, .0228)), Z, .004, .006, 'zinc_yellow') for a in (-.014, .018)]]
q = und(SB.x + .006, 2.006); part('ex_sender_body', *[put(LM4, o) for o in sb], channel([L(SB.x + .006, SB.y + .006, SB.z + .022), L(SB.x + .006, SB.y + .006, SB.z + .040), q + tn * -.004, q], .010), put(TM4, box(PP + V((SB.x + .006 - PCx, 2.010 - PCy, -.0026)), (.026, .020, .0012), 'zinc_yellow', .0004, 1)))
SP = SB + V((-.004, .0074, -.008)); crd = [box(SB + V((0, .0068, .002)), (.024, .0010, .030), 'white_plastic', .0002, 1)]      # pivot of the arm; card
for k in range(22): t = math.radians(150 - k * 5.4); crd.append(box(SP + V((math.cos(t) * .0165, .0003, math.sin(t) * .0165)), (.0034, .0005, .0008), 'steel_polished', 0, 1, rot=Matrix.Rotation(-t, 3, 'Y')))
lp('ex_sender_card', *crd, tube([SP + V((math.cos(t) * .0195, .0004, math.sin(t) * .0195)) for t in [math.radians(152 - 6 * i) for i in range(20)]], .0007, 'black_plastic', 6))
aE = math.radians(-57); d1 = V((math.cos(aE), 0, math.sin(aE))); wire = [SP + Y * .003, SP + d1 * .018 + Y * .003, SP + d1 * .112 - Y * .002, SP + d1 * .150 + V((.010, -.004, .006)), SP + d1 * .163 + V((.016, -.004, .004))]; fc = wire[-1]       # drawn with the tank empty: float near the floor
lp('ex_sender_float', tube(fillet_path(wire, .010, 5), .0012, 'steel', 10), box(fc, (.020, .034, .016), 'black_plastic', .002, 2, rot=Matrix.Rotation(.1, 3, 'Y')), cyl(fc - Y * .0185, fc + Y * .0185, .0022, 'zinc', 12), cyl(SP - Y * .0005, SP + Y * .007, .0042, 'black_plastic', 18, bevel=.0006), box(SP + d1 * .014 + Y * .003, (.020, .006, .006), 'black_plastic', .001, 2, rot=Matrix.Rotation(-aE, 3, 'Y')), tube([SP + Y * .0022, SP + V((-.0085, .0014, .0085)), SP + V((-.0143, .0010, .0083))], .0007, 'brass', 8))
wp, wf = LM4 @ SP, LM4 @ fc; ax_ = -(LM_ @ Y).normalized(); print('float pivot', [round(a, 4) for a in wp], 'axis', [round(a, 4) for a in ax_], 'float', [round(a, 3) for a in wf], 'pump at', [round(a, 4) for a in LM4 @ V((PMX, 0, .42))], 'axis', [round(a, 4) for a in UP])
for g in (0, 30, 60, 75, 80, 85, 90): v = Matrix.Rotation(math.radians(g), 3, ax_) @ (wf - wp) + wp; print('  float raised', g, [round(a, 3) for a in v], 'top there', round(TT(v.y), 3))
wr = lambda pts, m: tube(smooth_path(pts, 6), .0011, m, 8); cb = TM4 @ (cn - Z * .023)
part('ex_pump_wires', put(TM4, box(cn - Z * .014, (.018, .016, .018), 'white_plastic', .0015, 2)), wr([cb + V((-.003, 0, 0)), L(PMX - .030, .032, .570), L(PMX - .024, .016, .530), L(PMX - .009, -.003, .489)], 'wire_R'), wr([cb + V((.001, .003, 0)), L(PMX - .026, .034, .565), L(PMX - .020, .018, .527), L(PMX - .009, .003, .489)], 'wire_B'), wr([cb + V((-.005, -.004, 0)), cb + V((-.003, -.008, -.008)), LM4 @ (SB + V((.010, .009, .014)))], 'wire_Y'), wr([cb + V((.003, -.004, 0)), cb + V((.005, -.008, -.012)), LM4 @ (SB + V((.010, .009, .008)))], 'wire_B'))

# ---------- vapour side
VV = top(VX, VY); vm = Matrix.Translation(VV) @ TR.to_4x4()
put(vm, part('ex_vapor_valve', ring(Z * .0020, Z, .0205, .0150, .0036, 'rubber', 32, .001), lathe([(-.022, 0), (-.022, .0125), (.002, .0135), (.0036, .0140), (.0036, .0215), (.0060, .0220), (.0068, .0200), (.0068, .0125), (.013, .0110), (.015, .0090), (.015, 0)], (0, 0, 0), Z, 36, 'zinc_yellow'), tube([(-.002, 0, .0100), (-.034, 0, .0100)], .0040, 'black_plastic', 14, wall=.0010), *[bolt((.0175 * math.cos(t), .0175 * math.sin(t), .0068), Z, .004, .008, 'zinc', False) for t in (.8, .8 + TAU / 3, .8 + 2 * TAU / 3)]))
CK = top(-.138, 1.9640, .0210)          # on its welded bracket (picture of a new tank)
part('ex_check_valve', lathe([(-.034, .0026), (-.034, .0040), (-.031, .0044), (-.029, .0040), (-.013, .0040), (-.0125, .0095), (-.010, .0112), (-.002, .0112), (0, .0100), (.012, .0100), (.0135, .0090), (.0135, .0040), (.030, .0040), (.032, .0044), (.034, .0040), (.034, .0026)], CK, X, 36, 'black_plastic', closed=True), box(CK + tv * .015 - tn * .0098, (.016, .026, .004), 'black_plastic', .0012, 2, rot=TR), bolt(CK + tv * .021 - tn * .0078, tn, .006, .010), text('A', CK - tv * .0113 + X * -.005, .006, X, tn, .0004, 'label_white'))
part('ex_hose_vapor', fuel_hose([VV + X * -.018 + tn * .010, VV + X * -.036 + tn * .010, top(-.060, 2.056, .0115), top(-.079, 2.010, .0140), top(-.086, 1.974, .0200), CK + X * .038, CK + X * .034, CK + X * .018], .0062))

# ---------- filler: cap and bends after the side elevation
fn = V((.20, .09, .98)).normalized(); FC = V((.62, 2.497, .831)) - fn * .040       # 40 mm below the middle of the fuel door
nb = V((.452, 2.322, .5970)); a_, u, w = _frame(fn)          # middle of the cap, its axis; lower end of the steel neck
fnp = fillet_path([FC - fn * .004, FC - fn * .092, (.528, 2.462, .630), (.508, 2.336, .6040), nb], .034, 9); RF = Matrix((u, w, fn)).transposed(); LN_ = sum((b - a).length for a, b in zip(fnp, fnp[1:]))
part('ex_filler_neck', tube(fnp, lambda t: .0265 - .0063 * min(1, max(0, (t - .08) / .22)), TK, 28, wall=.0012), lathe([(-.030, .0268), (-.004, .0300), (0, .0310), (.0015, .0295), (.0015, .0215), (-.018, .0205), (-.030, .0258)], FC - fn * .004, fn, 40, 'zinc', closed=True), lathe([(-.003, .0265), (-.003, .046), (.004, .049), (.005, .047), (-.001, .044), (-.001, .0265)], FC - fn * .042, fn, 48, TK, closed=True),
     tube(fillet_path([FC - fn * .052 + V((-.014, -.012, 0)), FC - fn * .066 + V((-.030, -.036, 0)), (.508, 2.376, .650), (.500, 2.336, .6495), (.455, 2.328, .6430)], .02, 6), .0065, TK, 16, wall=.001), box((.480, 2.405, .5550), (.042, .022, .003), TK, .001, 1), box((.4995, 2.405, .5790), (.003, .022, .049), TK, .001, 1), bolt((.470, 2.405, .5567), Z, .006, .012))
disc = lambda r, n: [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n)) for k in range(n)]
part('ex_filler_flap', plate(disc(.0225, 36), .0014, FC - fn * .034, u, w, [(0, 0, .0110)], 'zinc', .0003), plate(disc(.0118, 28), .0012, FC - fn * .0365, u, w, (), 'steel', .0003), spring(FC - fn * .0385 - u * .008, FC - fn * .0385 + u * .008, .0018, .0006, 8, 'steel', 6))
capo = [lathe([(-.004, .0200), (-.004, .0325), (.000, .0345), (.008, .0345), (.011, .0325), (.012, .0290), (.012, 0), (.0095, 0), (.0095, .0200)], FC, fn, 72, 'black_plastic', closed=True), box(FC + fn * .018, (.052, .012, .016), 'black_plastic', .004, 3, rot=RF), lathe([(-.030, 0), (-.030, .0150), (-.028, .0170), (.0095, .0180), (.0095, .0160), (-.0265, .0152), (-.0280, .0140), (-.0280, 0)], FC, fn, 36, 'black_plastic'), ring(FC - fn * .0050, fn, .0245, .0175, .0030, 'rubber', 40, .001)]
for k in range(36): e = u * math.cos(TAU * k / 36) + w * math.sin(TAU * k / 36); capo.append(box(FC + fn * .004 + e * .0345, (.0016, .0026, .008), 'black_plastic', .0004, 1, rot=Matrix((e, fn.cross(e), fn)).transposed()))
part('ex_filler_cap', *capo, text('UNLEADED', FC + fn * .0121 + w * -.0165, .0052, u, w, .0002, 'label_white'), text('FUEL ONLY', FC + fn * .0121 + w * -.0225, .0045, u, w, .0002, 'label_white'))
def bigclamp(at, ax, r): a, u, w = _frame(ax); at = V(at); return [ring(at, a, r + .0010, r - .0002, .010, 'zinc', 40, .0003), box(at + w * (r + .005), (.018, .011, .008), 'zinc', .0012, 2, rot=Matrix((u, a, w)).transposed()), bolt(at + w * (r + .005) + u * .009, u, .005, .020, 'zinc', False)]
bd = (fnp[-2] - fnp[-1]).normalized(); fhp = smooth_path([nk - nd * .034, nk - nd * .002, (.270, 2.314, .5835), (.318, 2.333, .5920), (.372, 2.331, .5960), nb - bd * .030, nb - bd * .002, nb + bd * .034], 7)
def near(P, c): i = min(range(1, len(P) - 1), key=lambda i: (P[i] - c).length); return P[i], P[i + 1] - P[i - 1]
part('ex_filler_hose', tube(fhp, .0245, 'hose', 30, wall=.0035), *bigclamp(*near(fhp, nk - nd * .018), .0245), *bigclamp(*near(fhp, nb + bd * .018), .0245))
part('ex_breather_hose', fuel_hose([lerp(vt[-1], vt[-2], .9), vt[-1], (.312, 2.298, .6230), (.365, 2.320, .6360), V((.455, 2.328, .6430)), V((.4700, 2.3307, .6452))], .0095))
gx = lambda x, z, y0, y1, n=(0, .0016): [V((x, y0, z)), V((x, y1, z)), V((x + n[0], y1, z + n[1])), V((x + n[0], y0, z + n[1]))]
part('ex_filler_guard', loft([gx(.318, 0.5563, 2.300, 2.368), gx(.388, 0.5563, 2.294, 2.370), gx(.410, 0.5603, 2.292, 2.370, (-.0012, .0012)), gx(.428, 0.5683, 2.292, 2.368, (-.0012, .0012))], 'steel_dark'), *[box((.352, y, 0.5588), (.056, .008, .005), 'steel_dark', .002, 2) for y in (2.316, 2.350)], *[bolt((x, y, z), Z, .006, .012) for x, y, z in ((.326, 2.306, 0.5583), (.326, 2.361, 0.5583), (.380, 2.364, 0.5583))])

# ========================================================= filter and lines
FL = V((-.200, 1.764, .256)); fa_ = V((-1, 0, .10)).normalized(); fin = FL + fa_ * .080          # filter axis: inlet outboard, outlet inboard
jt = fillet_path([FL - fa_ * .048, FL - fa_ * .070, FL - fa_ * .070 + V((0, -.004, -.044)), FL - fa_ * .046 + V((0, -.010, -.051))], .012, 6); hs = jt[-1]; hd = (jt[-1] - jt[-2]).normalized()
part('ex_fuel_filter', lathe([(-.050, 0), (-.050, .0190), (-.048, .0245), (-.044, .0258), (.0365, .0258), (.0365, .0246), (-.0435, .0246), (-.0470, .0236), (-.0488, .0185), (-.0488, 0)], FL, fa_, 56, TK), tube(jt, .0042, TK, 16, wall=.0009), ring(hs - hd * .009, hd, .0052, .004, .003, TK, 20, .001))
fu_, fv_ = _frame(fa_)[1:]
part('ex_fuel_filter_lid', lathe([(.0345, .0260), (.0345, .0272), (.0365, .0290), (.0420, .0290), (.0430, .0255), (.0500, .0235), (.0520, .0190), (.0530, .0042), (.0516, .0042), (.0507, .0185), (.0490, .0224), (.0420, .0243), (.0405, .0260)], FL, fa_, 56, TK, closed=True), tube([FL + fa_ * .050, fin], .0040, 'zinc_yellow', 16, wall=.0009), ring(fin - fa_ * .010, fa_, .0050, .0038, .003, 'zinc_yellow', 20, .001), ring(FL + fa_ * .054, fa_, .0075, .0038, .004, 'zinc_yellow', 20, .001))
part('ex_fuel_filter_element', body([(r * math.cos(TAU * k / 144), r * math.sin(TAU * k / 144)) for k in range(96) for r in ((.0218 if k % 4 in (0, 1) else .0110),)], [(-.038, 1, 1), (.030, 1, 1)], FL, fu_, fv_, fa_, 'label_white'), *[lathe([(d, 0), (d, .0236), (d + .002, .0236), (d + .002, 0)], FL, fa_, 40, 'zinc') for d in (-.040, .030)], tube([FL - fa_ * .0484, FL - fa_ * .038], .0060, 'zinc', 20, wall=.001))
bn = V((0, -.92, .39)).normalized(); bv = V((0, .39, .92)).normalized(); bc = FL + V((.004, -.029, 0))           # the bracket lies against the leaning bulkhead
part('ex_fuel_filter_bracket', ring(FL + fa_ * -.004, fa_, .0274, .0256, .030, 'zinc', 48, .0005), plate(round_poly([(-.024, -.008), (.024, -.008), (.024, .050), (.010, .056), (-.010, .056), (-.024, .050)], .004, 3), .0020, bc, X, bv, [(-.013, .042, .0036), (.013, .042, .0036)], 'zinc', .0006), *[bolt(bc + X * s * .013 + bv * .042 - bn * .001, -bn, .006, .014) for s in (-1, 1)])
def fco(s, t):
    e = min(1, min(s, 1 - s) / .10) * min(1, min(1 - t, .5) / .14); r = -.0045 * e * max(math.exp(-((s - c) / .030) ** 2) for c in (.22, .40, .58, .76)) * (.22 < t < .80); return V((-.338 + .212 * s + .010 * (1 - t) * (.5 - s), 1.670 + .145 * t, .1760 - .0160 * e + r))
part('ex_fuel_filter_cover', tray(fco, 26, 10, .0010, 'zinc'), *[bolt((x, y, .1745), -Z, .006, .012) for x, y in ((-.330, 1.69), (-.136, 1.69), (-.330, 1.802), (-.136, 1.802))])
# steel lines under the right floor beside the rail, from the filter forward, up the toe board and firewall and forward beside the inlet pipes (the brake line beside them belongs to the brakes)
LX = {'evap': -.3005 if YEAR >= 1999 else -.297, 'supply': -.325, 'return': -.337}; LZ = .1900; TOP = {}; FEED_END = V((-.345, CYL_Y[0] + .031, .596)); RET_END = V((-.345, CYL_Y[0] + .113, .596))
def line(k):       # inboard under the brake pipe ahead of the front seat, up inside the mouth of the tunnel, then along the firewall, each line 12 mm above and behind the last
    x = LX[k]; i = {'return': 0, 'supply': 1, 'evap': 2}[k]; e = {'supply': (-.3255, .115), 'return': (-.362, .170), 'evap': (-.348, .190)}[k]; yj = .616 + .012 * i; yf = FIREWALL_Y - .042 + .012 * i; h = .541 + .012 * i; zd = LZ - .012
    return fillet_path([(x, 1.658, LZ), (x, .800, LZ), (x, .760, zd), (x, yj, zd), (-.232, yj, zd), (-.226, yj - .030, .260), (-.204, .470 + .012 * i, .420), (-.188, yf + .020, .500), (-.188, yf, h), (e[0], yf, h), (*e, h)], .020, 6)
LN = {k: line(k) for k in LX}
for k in LX: TOP[k] = (LN[k][-1], (LN[k][-1] - LN[k][-2]).normalized())
ln = lambda p, r, w=.0008: tube(p, r, 'zinc', 10, wall=w)
sr = fillet_path([(LX['supply'], 1.6575, LZ), (LX['supply'], 1.700, LZ), (LX['supply'] + .004, 1.722, .197), (LX['supply'] + .010, 1.742, .200)], .012, 5); sd = (sr[-1] - sr[-2]).normalized()
part('ex_line_supply', ln(LN['supply'], .0040), ln(sr, .0040))
part('ex_hose_filter_out', fuel_hose([hs - hd * .018, hs + hd * .008, (-.232, 1.772, .2045), (-.264, 1.790, .204), (-.296, 1.778, .2025), sr[-1] + sd * .001, sr[-1] - sd * .014], .0072))
def riser(k, xs, xt, yt, top): x = LX[k]; return fillet_path([(x, 1.6575, LZ), (x, 1.672, LZ), (xs, 1.712, .255), (xs, 1.786, .345), (xt, yt, .530)] + top, .018, 6)       # through the gap in the tank's land and the rubber in the shelf
hz_ = lambda y, d=.0090: .6125 + (y - 1.930) * .1926 + d          # just above the hump of the floor sheet
RB, FB = V((.030, 1.958, .6390)), V((.030, 1.981, .6460)); xt = {'return': (-.3085, 1.838), 'evap': (-.2985, 1.829), 'feed': (-.2885, 1.838)}
part('ex_line_return', ln(LN['return'], .0032, .0007), ln(riser('return', -.323, *xt['return'], [(*xt['return'], .5860), (-.262, 1.848, .5860), (-.225, 1.900, .6210), (-.100, 1.908, hz_(1.908)), (-.045, 1.958, RB.z), RB]), .0032, .0007))
EV = V((-.170, 2.030, .6440)); part('ex_line_evap', ln(LN['evap'], .0040), ln(riser('evap', -.311, *xt['evap'], [(-.2985, 1.829, .5920), (-.3040, 1.900, .6300), (-.2950, 1.995, .6400), EV + V((-.030, 0, 0)), EV]), .0040))
ce = CK - X * .034; part('ex_hose_evap_tank', fuel_hose([ce + X * .018, ce, ce + V((-.014, .004, .003)), ce + V((-.020, .022, .012)), ce + V((-.008, .050, .020)), EV + V((.022, -.006, .000)), EV + V((.010, .001, .001)), EV - X * .016], .0062))
fdl = fillet_path([FB, (-.045, 1.981, FB.z), (-.110, 1.930, hz_(1.930)), (-.262, 1.922, hz_(1.922)), (-.2860, 1.900, .6085 if YEAR < 1999 else .6060), (-.2885, 1.866, .5800), (*xt['feed'], .5800), (*xt['feed'], .530), (-.298, 1.790, .352), (-.296, 1.782, .320), (-.293, 1.776, .296)], .012, 6)
part('ex_line_feed', ln(fdl, .0040))
part('ex_hose_filter_in', fuel_hose([fdl[-1] + (fdl[-2] - fdl[-1]).normalized() * .016, fdl[-1], fin + fa_ * .014 + V((0, .002, .010)), fin + fa_ * .002, fin - fa_ * .018], .0068))
for k, pid, b, r in (('feed', 'ex_hose_pump_feed', FB, .0072), ('ret', 'ex_hose_pump_return', RB, .0066)):
    e, d = ends[k]; part(pid, fuel_hose([e - d * .018, e, e + d * .010 + Z * .003, lerp(e, b, .55) + d * .008 + Z * .005, b + V((.012, .001, .001)), b, b - X * .016], r))
cl = [plate(round_poly([(-.022, -.018), (.022, -.018), (.022, .018), (-.022, .018)], .010, 5), .010, (-.299, 1.835, .5480), X, Y, [(-.0095, .003, .0060 if YEAR >= 1999 else .0034), (.0005, -.006, .0042), (.0105, .003, .0042)], 'rubber', .002)]
for y in (1.560, 1.36, 1.18, .96): cl += [box((-.3190, y, .1945), (.056, .016, .0050), 'black_plastic', .0012, 2), box((-.3190, y, .1840), (.056, .014, .0016), 'zinc', .0005, 1), *[box((x, y, .1895), (.0024, .014, .0100), 'black_plastic', .0008, 1) for x in (-.3455, -.3315, -.3190, -.2915)], bolt((-.3040, y, .1832), -Z, .006, .010)]
part('ex_line_clips', *cl, box((-.2110, .5400, .340), (.013, .048, .016), 'black_plastic', .0015, 2), box((-.2030, .5400, .340), (.003, .060, .018), 'zinc', .0008, 1), box((-.34975 if YEAR >= 1999 else -.344, .230, .554), (.0385 if YEAR >= 1999 else .050, .012, .040), 'black_plastic', .0015, 2))
def bay(k, pts, E, r): a, d = TOP[k]; return fuel_hose([a - d * .018, a] + pts + [E + V((-.020, .003, -.001)), E + X * .002, E + X * .018], r)
part('ex_hose_rail_supply', bay('supply', [(-.329, .070, .544), (-.344, .020, .557), (-.366, -.004, .582)], FEED_END, .0072)); part('ex_hose_rail_return', bay('return', [(-.365, .125, .562), (-.368, .088, .584)], RET_END, .0066))
a, d = TOP['evap']; part('ex_hose_evap_front', fuel_hose([a - d * .018, a, (-.351, .158, .592), (-.370, .110, .650), (-.387, .062, .684), (-.394, .030, .690)], .0062))
_v = 0
for q in [[rbt(*s) for s in lowS + upS]] + [[lobe(k, i) for i in range(6)] for k in (0, 1)]: m_ = corner(loft(q, 'steel')); b = bmesh.new(); b.from_mesh(m_.data); _v += abs(b.calc_volume()) * 1000; b.free(); bpy.data.objects.remove(m_)
print('tank volume, litres:', round(_v, 1))
if YEAR >= 1999: _f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exhaust_nb.py'); exec(compile(open(_f).read(), _f, 'exec'))          # second generation
export('exhaust')
