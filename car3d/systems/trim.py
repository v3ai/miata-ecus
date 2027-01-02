"""Trim: seats, belts, carpets, door cards, sill plates, side trims, boot lining, spare wheel, jack and tools. See SPEC.md."""
from lib import *
import numpy as np
import skin as SK
from mathutils import noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
reset()
DO = os.environ.get('TRIM_DO', 'seat belt door carpet boot').split()
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

# ---------------------------------------------------------------- helpers
def ss(a, b, x):                       # smooth step
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def curve(tab):                        # smooth function through (x, y) points, monotone between them (Fritsch-Carlson)
    xs, ys = zip(*tab); n = len(xs); d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = max(k for k in range(n - 1) if xs[k] <= x); h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        return (1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h * m[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h * m[i + 1]
    return f
def resample(P, n, closed=False):
    P = [V(p) for p in P] + ([V(P[0])] if closed else []); L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    out, j = [], 0
    for k in range(n):
        s = L[-1] * k / (n if closed else n - 1)
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        q = (s - L[j]) / max(1e-9, L[j + 1] - L[j]); out.append(P[j].lerp(P[j + 1], q))
    return out
def even(P, n=6):                      # take the jitter out of a line
    P = [V(p) for p in P]
    for _ in range(n): P = [P[0]] + [P[i] * .5 + (P[i - 1] + P[i + 1]) * .25 for i in range(1, len(P) - 1)] + [P[-1]]
    return P
def length(P): return sum((V(b) - V(a)).length for a, b in zip(P, P[1:]))
def grid_mesh(name, rows, close=True, caps=True, material='cloth_seat'):
    """Mesh through rows of points; every row a ring when close."""
    n = len(rows[0]); vs = [p for r in rows for p in r]; m = len(rows)
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n if close else n - 1)]
    if caps:
        for i in (0, m - 1): vs.append(sum(rows[i], V()) / n); fs += [(i * n + k, i * n + (k + 1) % n, len(vs) - 1) for k in range(n)]
    o = new(name, vs, fs, material); fix_normals(o); return o
def inside(P, a, b):
    c = False; n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i - 1], P[i]
        if (y1 > b) != (y2 > b) and a < (x2 - x1) * (b - y1) / (y2 - y1) + x1: c = not c
    return c
def sdf(P, a, b):                      # signed distance to an outline, + inside
    d = 1e9; n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i - 1], P[i]; dx, dy = x2 - x1, y2 - y1; t = min(1, max(0, ((a - x1) * dx + (b - y1) * dy) / max(1e-12, dx * dx + dy * dy))); d = min(d, math.hypot(a - x1 - t * dx, b - y1 - t * dy))
    return d if inside(P, a, b) else -d
def bvh(o): return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
def sew(o, seams, cls=None, mats=None, fine=.0044, reach=.0085, wrinkle=0, seed=0):
    """Refine a soft skin near its seams, sink the seams, let the cloth swell between them and paint the panels.
    seams: [(polyline on the skin, depth, half width)]. cls(point) -> index into mats."""
    bm = bmesh.new(); bm.from_mesh(o.data); kd = [];
    for P, dep, wid in seams:
        Q = resample(P, max(3, int(length(P) / .002))); t = KDTree(len(Q)); [t.insert(q, i) for i, q in enumerate(Q)]; t.balance(); kd.append((t, dep, wid))
    for _ in range(3):
        E = [e for e in bm.edges if e.calc_length() > fine and any(t.find((e.verts[0].co + e.verts[1].co) / 2)[2] < reach for t, _, _ in kd)]
        if not E: break
        bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update(); D = []
    for v in bm.verts:
        d = 0
        for t, dep, wid in kd:
            q = t.find(v.co)[2]
            if q < .05: d = max(d, dep * (math.exp(-(q / wid) ** 2) + .35 * math.exp(-q / (wid * 5))))
        if wrinkle:
            p = v.co * 1.0; w = noise.noise(V((p.x * 26 + seed, p.y * 26, p.z * 60))) * .55 + noise.noise(V((p.x * 9, p.y * 9 + seed, p.z * 13))) * 1.2; near = min(t.find(v.co)[2] for t, _, _ in kd) if kd else 1
            d += wrinkle * w * (.35 + .65 * math.exp(-near / .03))
        D.append(d)
    N = [v.normal.copy() for v in bm.verts]
    for v, n, d in zip(bm.verts, N, D): v.co -= n * d
    o.data.materials.clear(); [o.data.materials.append(mat(m)) for m in (mats or ['cloth_seat'])]
    if cls:
        for f in bm.faces: f.material_index = cls(f.calc_center_median())
    bm.to_mesh(o.data); bm.free(); return o
def stitches(P, tree, material='grey_plastic', pitch=.0065, off=0, r=.00055, lift=.0002):
    """A row of thread stitches lying on the surface along P, moved sideways by off."""
    Q = resample(P, max(4, int(length(P) / pitch) * 2)); vs, fs = [], []
    for a, b in zip(Q[::2], Q[1::2]):
        c = (a + b) / 2; h, n, _, _ = tree.find_nearest(c)
        t = (b - a).normalized(); s = t.cross(n).normalized(); c = h + s * off; h, n, _, _ = tree.find_nearest(c); c = h + n * lift; e = (b - a) * .62; k = len(vs)
        vs += [c - e, c + s * r * 1.3, c + n * r, c - s * r * 1.3, c + e]; fs += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 4, k + 2, k + 1), (k + 4, k + 3, k + 2)]
    return new('st', vs, fs, material)
def drape(P2, f, tree, d, start):      # 2D curve -> polyline on the skin: ray from f(a, b) + d*start against d
    out = []
    for a, b in P2:
        h = tree.ray_cast(f(a, b) + d * start, -d)[0]
        if h: out.append(h)
    return out
def lens_pts(P2, n=60): return [(p.x, p.y) for p in smooth_path([(a, b, 0) for a, b in P2], 10)] if len(P2) > 2 else [(P2[0][0] + (P2[1][0] - P2[0][0]) * k / n, P2[0][1] + (P2[1][1] - P2[0][1]) * k / n) for k in range(n + 1)]
def rot_about(p, axis, deg): p = V(p); return Matrix.Translation(p) @ Matrix.Rotation(rad(deg), 4, V(axis)) @ Matrix.Translation(-p)
def xf(o, M): apply(o); o.data.transform(M); return o
def strap(path, width, side, thick=.0012, material='rubber', name='strap'):
    """Flat band along a path; side(i, tangent) gives its width direction."""
    P = [V(p) for p in path]; rows = []; n = len(P)
    for i in range(n):
        t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized(); s = V(side(i / (n - 1), t) if callable(side) else side); s = (s - t * s.dot(t)).normalized(); q = s.cross(t).normalized() * thick / 2; w = s * width / 2
        rows.append([P[i] - w * .96 - q, P[i] - w, P[i] - w * .96 + q, P[i] - w * .33 + q * 1.25, P[i] + w * .33 + q * 1.25, P[i] + w * .96 + q, P[i] + w, P[i] + w * .96 - q])
    return grid_mesh(name, rows, True, True, material)
def pressed(outline, thick, at, u, v, holes=(), beads=(), material='steel_dark', bevel_=.0008, flange=0):
    """Stamped plate with raised beads (list of (outline, height))."""
    o = [plate(outline, thick, at, u, v, holes, material, bevel_)]; w = V(u).normalized().cross(V(v).normalized())
    for ol, h in beads: o.append(plate(ol, thick, V(at) + w * h, u, v, (), material, thick * .45, seg=3))
    return join(o, 'pressed')
def oval(cx, cy, a, b, n=32, p=2.0): return [(cx + a * math.copysign(abs(cos(TAU * k / n)) ** (2 / p), cos(TAU * k / n)), cy + b * math.copysign(abs(sin(TAU * k / n)) ** (2 / p), sin(TAU * k / n))) for k in range(n)]
def screw(at, axis, d=.006, material='steel_dark', length_=.012):
    a = V(axis).normalized(); at = V(at); h = lathe([(0, d * .95), (d * .15, d * .95), (d * .38, d * .6), (d * .42, 0)], at, a, 20, material); _, u, w = a, *[q for q in (a.cross(Z if abs(a.z) < .9 else X).normalized(), a.cross(a.cross(Z if abs(a.z) < .9 else X)).normalized())]
    x = [box(at + a * d * .40, (d * .9, d * .16, d * .1), 'black_plastic', 0, rot=Matrix((q, a.cross(q), a)).transposed()) for q in (u, w)]
    return join([h, cyl(at - a * length_, at, d / 2, material, 10)] + x, 'screw')
SLIM = dict(seat_foam_insert=.25, seat_foam_back=.8, seat_rail_spring_out=.5, seat_rail_spring_in=.5, seat_hog_rings=.4, seat_recliner_cover=.5, seat_frame_cushion=.6, seat_frame_back=.7, seat_speaker_lead=.5, seat_recliner_return_spring=.5,
            seat_recliner_spring=.6, seat_lumbar_spring=.7, seat_rail_lower_out=.6, seat_rail_lower_in=.6, door_speaker_grille=.7, door_speaker=.7, door_board=.6, belt_rewind_spring=.5, buckle_latch=.5, belt_webbing=.8,
            carpet_main=.5, carpet_shelf=.6, quarter_trim=.45, scuff_plate=.7, boot_mat=.5, boot_end_trim=.35, boot_battery_cover=.5, tool_bag=.5, spare_cover=.8, jack=.7)
def thin(o, k): mod(o, 'DECIMATE', ratio=k, use_collapse_triangulate=True); apply(o)
def slim(i):                           # fewer triangles where the surface is calm
    k = i[3:-2] if i[-2:] in ('_l', '_r') else i[3:]
    if k in SLIM: mod(PARTS[i], 'DECIMATE', ratio=SLIM[k], use_collapse_triangulate=True); apply(PARTS[i])
def both(ids):                         # right-hand pieces are mirrored left-hand pieces
    for i in ids: slim(i + '_l')
    for i in ids:
        o = mirror(PARTS[i + '_l'], i + '_r'); PARTS[i + '_r'] = o
        if i == 'tr_scuff_plate' and (YEAR < 1999 or YEAR >= 2004 and 'CAR_TURBO' in os.environ):          # the script is laid for the right side; turn it round on the left so that it reads from outside there, too
            me = PARTS[i + '_l'].data; bm = bmesh.new(); bm.from_mesh(me); q = [f for f in bm.faces if me.materials[f.material_index].name.startswith('label_white' if YEAR < 1999 else 'black_paint')]; vs = {v for f in q for v in f.verts}; m2 = min(v.co.y for v in vs) + max(v.co.y for v in vs)
            for v in vs: v.co.y = m2 - v.co.y
            bmesh.ops.reverse_faces(bm, faces=q); bm.to_mesh(me); bm.free()

# ---------------------------------------------------------------- seats (left one; the right one is its mirror picture)
XS = SEAT_L[0] + .008; DY, DZ = .115, .055                  # drawn round its own point, then moved by (DY, DZ); outline traced from Mazda's side elevation
PIV = V((XS, 1.505, .300)); TILT = 23; BS = .84
UP = V((0, sin(rad(TILT)), cos(rad(TILT)))); FW = V((0, -cos(rad(TILT)), sin(rad(TILT))))
def Bk(x, t, d=0): return PIV + X * x + UP * (t * BS) + FW * d          # seat-back coordinates: x to the door, t up the back, d forward
B_T0, B_T1 = -.052, .818
b_w = curve([(-.06, .196), (0, .206), (.06, .220), (.15, .236), (.25, .238), (.34, .226), (.43, .200), (.51, .170), (.58, .148), (.64, .142), (.74, .140), (.84, .137)])
b_h = curve([(-.06, .064), (.02, .067), (.16, .069), (.337, .057), (.457, .052), (.552, .0475), (.674, .051), (.76, .050), (.84, .046)])
b_c = curve([(-.06, .010), (.02, .013), (.16, .0155), (.337, .003), (.457, -.002), (.552, -.006), (.674, .0045), (.76, .012), (.84, .014)])
b_b = curve([(-.06, .018), (.03, .048), (.16, .060), (.25, .055), (.337, .040), (.457, .014), (.56, .002), (.60, 0), (.84, 0)])
def back_ring(t, n, grow=0):
    """One horizontal cut through the back: flat rear, swelling front with side bolsters."""
    mid = (B_T0 + B_T1) / 2; e = 1.0
    if t > B_T1 - .085: q = (t - (B_T1 - .085)) / .085; e = max(.02, (1 - q ** 2.5)) ** (1 / 2.5)
    if t < B_T0 + .035: q = (B_T0 + .035 - t) / .035; e = max(.05, (1 - q ** 2.6)) ** (1 / 2.6)
    w = b_w(t) - (.0 if e > .999 else .085 * (1 - e) if t > mid else .035 * (1 - e)) + grow; h = max(.004, b_h(t) * (e ** .75) + grow); c = b_c(t); bo = b_b(t); P = []
    for k in range(480):
        a = TAU * k / 480; ca, sa = cos(a), sin(a); f = 2 / 3.1 if sa > 0 else 2 / 4.2; x = w * math.copysign(abs(ca) ** f, ca); d = h * math.copysign(abs(sa) ** f, sa); u = abs(x) / w
        if sa > 0: d += (bo * ss(.50, .84, u) * (1 - .55 * ss(.88, 1.0, u)) + .010 * (1 - u * u) * (1 if t < .56 else .6)) * min(1, sa * 2.2)
        else: d += .008 * (1 - (u ** 2)) * (-1) + .006 * ss(.3, .9, u) * sa
        P.append(Bk(x, t, c + d))
    return resample(P, n, True)
def back_skin(name, nt, n, grow=0, t0=B_T0, t1=B_T1):
    ts = [t0 + (t1 - t0) * (.5 - .5 * cos(pi * k / nt)) * .35 + (t1 - t0) * (k / nt) * .65 for k in range(nt + 1)]; return grid_mesh(name, [back_ring(t, n, grow) for t in ts])
# cushion: q runs from the rear (0) to the front edge (C_L)
C_Y0, C_L = 1.535, .520
c_w = curve([(q, .96 * w) for q, w in [(0, .180), (.057, .190), (.13, .208), (.23, .226), (.34, .234), (.45, .232), (.52, .226)]])
c_t = curve([(0, .278), (.08, .278), (.16, .287), (.25, .327), (.35, .359), (.43, .384), (.48, .388), (.52, .380)])
c_b = curve([(0, .247), (.1, .243), (.3, .243), (.43, .245), (.52, .252)])
def cush_ring(q, n, grow=0):
    e = 1.0; ex = 1.0
    if q > C_L - .055: s = (q - (C_L - .055)) / .055; e = max(.02, 1 - s ** 2.3) ** (1 / 2.3)
    if q > C_L - .085: s = (q - (C_L - .085)) / .085; ex = max(.02, 1 - s ** 2.6) ** (1 / 2.6)
    if q < .03: s = (.03 - q) / .03; e = max(.05, 1 - s ** 2.4) ** (1 / 2.4)
    w = c_w(q) - .085 * (1 - ex) + grow; zt, zb = c_t(q) + grow, c_b(q) - grow; h = (zt - zb) / 2 * e; c = (zt + zb) / 2 + (.004 if q > .3 else 0) * (1 - e); P = []
    side = .026 * ss(0, .1, q) * (1 - .75 * ss(.32, .48, q))
    for k in range(480):
        a = TAU * k / 480; ca, sa = cos(a), sin(a); f = 2 / 3.6 if sa > 0 else 2 / 5; x = w * math.copysign(abs(ca) ** f, ca); z = h * math.copysign(abs(sa) ** f, sa); u = abs(x) / w
        if sa > 0: z += (side * ss(.48, .80, u) * (1 - .45 * ss(.88, 1.0, u)) + .010 * (1 - u ** 2) * ss(0, .1, q)) * min(1, sa * 2) * e
        P.append(V((XS + x, C_Y0 - q, c + z)))
    return resample(P, n, True)
def cush_skin(name, nq, n, grow=0):
    qs = [C_L * (.5 - .5 * cos(pi * k / nq)) * .4 + C_L * (k / nq) * .6 for k in range(nq + 1)]; return grid_mesh(name, [cush_ring(q, n, grow) for q in qs])

def outline_back(inset, t0, t1=B_T1, n=70):      # front-view outline, `inset` inside the edge, over the top
    L = []
    for k in range(n + 1):
        t = t0 + (t1 - inset - t0) * (1 - (1 - k / n) ** 1.8); e = 1
        if t > t1 - .085 - inset * .4: q = min(1, (t - (t1 - .085 - inset * .4)) / (.085 - inset * .6)); e = max(0, 1 - q ** 2.5) ** (1 / 2.5)
        L.append((b_w(t) - inset - (.085 + .052) * (1 - e) if e < .999 else b_w(t) - inset, t))
    return [(max(0, x), t) for x, t in L]
RED = 'mark_red' if 'mark_red' in MATS else 'wire_R'     # lock mark in the door handle, belt buckle buttons
RIB = 'cloth_rib' if 'cloth_rib' in MATS else 'cloth_seat'     # bolsters and head part: ribbed cloth; centre panels: plain cloth with small light dashes
MID = RIB if YEAR < 1994 else 'cloth_seat'                      # until 1993 the ribbed cloth covers the centre panels as well, without dashes (1990 and 1991 cars)
def dashes(tree, f, d, ok, us, vs_, wd, up):
    """Woven light dashes of the centre panels, in staggered rows: f(u, v) + d*.3 looks along -d."""
    V_, F_ = [], []
    for j, v in enumerate(vs_):
        for u in us:
            u += .5 * (us[1] - us[0]) * (j % 2)
            if not ok(u, v): continue
            q = [tree.ray_cast(f(u + a, v) + d * .3, -d) for a in (-wd / 2, wd / 2)]
            if not (q[0][0] and q[1][0]): continue
            k = len(V_); w = up * .00055; e = [h + n * .00035 for h, n, _, _ in q]; V_ += [e[0] - w, e[1] - w, e[1] + w, e[0] + w]; F_.append((k, k + 1, k + 2, k + 3))
    return new('da', V_, F_, 'grey_plastic')
def seat():
    G = 'seat'
    base = back_skin('cb', 88, 108); T = bvh(base); f = lambda a, b: Bk(a, b, 0)
    R = lambda P2: drape(P2, f, T, FW, .3)
    HT = .612                                                   # seam under the head part
    edge = outline_back(.013, -.03); ring1 = even(resample(R(edge + [(-x, t) for x, t in edge[::-1]]), 240), 50)
    inn = outline_back(.032, .02); ring2 = R(inn + [(-x, t) for x, t in inn[::-1]])
    he = b_w(HT) - .011; head = R(lens_pts([(he, HT), (.07, HT - .003), (0, HT - .004), (-.07, HT - .003), (-he, HT)]))
    arch = [(.142, -.045), (.146, .05), (.145, .15), (.137, .25), (.120, .33), (.098, .385), (.070, .414), (.035, .424), (0, .426)]; arch = arch + [(-x, t) for x, t in arch[-2::-1]]; A = R(lens_pts(arch))
    q1 = R(lens_pts([(.142, .130), (-.142, .130)], 50)); q2 = R(lens_pts([(.132, .275), (-.132, .275)], 50))
    s1 = [R(lens_pts([(s * .100, .383), (s * .125, .425), (s * .150, .485), (s * (b_w(.55) - .033), .55)])) for s in (1, -1)]
    rear = drape(lens_pts([(b_w(.60) - .004, .60), (.07, .597), (0, .596), (-.07, .597), (-b_w(.60) + .004, .60)]), f, T, -FW, .3)
    rside = [drape(lens_pts([(s * (b_w(t) - .016), t) for t in (.0, .1, .2, .3, .4, .5, .6, .7, .74)]), f, T, -FW, .3) for s in (1, -1)]
    xo = lambda t: b_w(t) - .010
    def cls(p):
        r = p - PIV; t = r.dot(UP) / BS; d = r.dot(FW); x = abs(p.x - XS); dd = b_c(t) + b_h(t) * .22
        if d < dd + .02 * ss(.6, .9, x / max(.05, b_w(t))) or (t > B_T1 - .016): return 1
        return 0 if x < xo(t) or t < -.03 else 1
    def cls2(p):                                               # inside the edge seam seen from the front = cloth
        r = p - PIV; t = r.dot(UP) / BS; d = r.dot(FW); x = abs(p.x - XS)
        if d < b_c(t): return 1
        i = min(range(len(edge)), key=lambda k: abs(edge[k][1] - t)); lim = edge[i][0] if t < edge[-1][1] else -1
        return (2 if inside(arch, p.x - XS, t) else 0) if x < lim else 1
    seams = [(ring1, .0045, .0030), (ring2, .0022, .0028), (head, .0055, .0030), (A, .0050, .0032), (q1, .0030, .0045), (q2, .0030, .0045), (rear, .0022, .0025)] + [(s, .0028, .0028) for s in s1] + [(s, .0018, .0025) for s in rside]
    sew(base, seams, cls2, [RIB, 'vinyl_dash', MID], wrinkle=.0024, seed=1); thin(base, .30); T2 = bvh(base)
    def inner(o, ratio, d):                                     # the foam has the shape of its cover, a little smaller all round
        q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); mod(q, 'DECIMATE', ratio=ratio, use_collapse_triangulate=True); apply(q); N_ = [v.normal.copy() for v in q.data.vertices]
        for v, n_ in zip(q.data.vertices, N_): v.co -= n_ * d
        q.data.materials.clear(); q.data.materials.append(mat('leather_tan'))
        for f_ in q.data.polygons: f_.material_index = 0
        return q
    foam_b = inner(base, .90, .0065)
    trims = [tube(even(resample([T.find_nearest(p)[0] - T.find_nearest(p)[1] * .0012 for p in ring1], 200), 12), .0021, 'vinyl_dash', 6)]
    for P, o_, m in ((ring1, .0062, 'grey_plastic'), (rear, .004, 'grey_plastic'), (rear, -.004, 'grey_plastic'), (ring2, .004, 'cloth_seat'), (A, .0045, 'cloth_seat'), (head, .0045, 'cloth_seat')): trims.append(stitches(P, T2, m, off=o_))
    if YEAR > 1993: trims.append(dashes(T2, f, FW, lambda a, t: sdf(arch, a, t) > .011 and min(abs(t - .130), abs(t - .275)) * BS > .007, [-.154 + .014 * k for k in range(23)], [-.028 + .0095 * k for k in range(48)], .0050, UP))
    part('tr_seat_cover_back_l', base, *trims, smooth=70)
    # zip that opens the head part of the cover (rear, along the head seam)
    zp = [T2.find_nearest(p)[0] + T2.find_nearest(p)[1] * .0008 for p in resample(rear, 120)][6:-6]
    teeth = [box(p, (.0016, .0010, .0030), 'black_plastic', 0) for p in zp[::2]]; pull = [box(zp[2] - UP * .004 - FW * .003, (.006, .003, .008), 'steel_dark', .0008), tube([zp[2] - UP * .006 - FW * .004, zp[2] - UP * .022 - FW * .005], .0014, 'steel_dark', 6)]
    part('tr_seat_zip_l', strap(zp, .010, lambda i, t: UP, .0008, 'black_plastic'), *teeth, *pull)

    # cushion cover
    c = cush_skin('cc', 66, 104); T = bvh(c); f = lambda a, b: V((XS + a, C_Y0 - b, .3)); R = lambda P2: drape(P2, f, T, Z, .3)
    def ein(q, ins):
        ex = 1
        if q > C_L - .085: s = min(1, (q - (C_L - .085)) / (.085 - ins)); ex = max(0, 1 - s ** 2.6) ** (1 / 2.6)
        return max(0, c_w(q) - ins - .085 * (1 - ex))
    sidel = [R([(s * ein(q, .012), q) for q in [.02 + (C_L - .095 - .02) * k / 60 for k in range(61)]]) for s in (1, -1)]
    down = []                                                  # the edge seam turns down at the front corners
    for s in (1, -1):
        P = [V((XS + s * .26, C_Y0 - C_L - .02 + .095 - .045 * k / 14, .365 - .107 * k / 14)) for k in range(15)]; L = []
        for p in P:
            h = T.ray_cast(p, V((-s * 1, .42, 0)).normalized())[0]
            if h: L.append(h)
        down.append(L)
    edge_c = [even(resample(sidel[k] + down[k], 130), 40) for k in (0, 1)]
    ins = [R(lens_pts([(s * .140, .03), (s * .143, .14), (s * .146, .28), (s * .152, .355), (s * .180, .408), (s * .212, .440)])) for s in (1, -1)]
    cr = R(lens_pts([(.151, .352), (0, .348), (-.151, .352)])); mid = R(lens_pts([(.144, .205), (-.144, .205)], 50))
    front = [T.ray_cast(V((XS + a, .9, .285)), Y)[0] for a in [-.205 + .41 * k / 50 for k in range(51)]]; front = [p for p in front if p]
    xi = lambda q: float(np.interp(q, (.03, .14, .28, .355, .408, .440), (.140, .143, .146, .152, .180, .212)))
    def ccls(p):
        x = abs(p.x - XS); q = C_Y0 - p.y; z = p.z; lim = ein(min(q, C_L - .09), .012); top = c_t(q)
        if z < .2505: return 1
        if q > C_L - .085:                                     # front corner: cloth in front of the seam that runs down
            return 2 if q > C_L + .02 - .095 + .045 * (.365 - z) / .107 - (.235 - x) * 1.6 or x < .17 else 1
        return (2 if x < xi(q) else 0) if x < lim and z > c_b(q) + .05 else 1
    sew(c, [(s, .0045, .003) for s in edge_c] + [(s, .0045, .0032) for s in ins] + [(cr, .0045, .0032), (mid, .003, .0045), (front, .0016, .003)], ccls, [RIB, 'vinyl_dash', MID], wrinkle=.0028, seed=7); thin(c, .34); T3 = bvh(c); foam_c = inner(c, .90, .0060); tr = []
    for s in edge_c: tr += [stitches(s, T3, 'grey_plastic', off=.005), stitches(s, T3, 'grey_plastic', off=-.005), tube(even([T.find_nearest(p)[0] - T.find_nearest(p)[1] * .0020 for p in resample(s, 110)], 8), .0016, 'vinyl_dash', 6)]
    for s in ins + [cr]: tr.append(stitches(s, T3, 'cloth_seat', off=.0045))
    if YEAR > 1993: tr.append(dashes(T3, f, Z, lambda a, q: abs(a) < xi(q) - .010 and min(abs(q - .205), abs(q - .351)) > .007, [-.196 + .014 * k for k in range(29)], [.035 + .0095 * k for k in range(45)], .0050, Y))
    part('tr_seat_cover_cushion_l', c, *tr, smooth=70)

    # foam: seat-back bolster foam with pockets for the loudspeakers, loose centre pad, cushion
    fb = foam_b; TF = bvh(fb); SP = []
    for s in (1, -1):
        c0 = Bk(s * .078, .716, 0); h = TF.ray_cast(c0 + FW * .3, -FW)[0]; SP.append((s, h))
    M = Matrix((X, UP, FW)).transposed()
    def under(o, T_, ax, gap):                                  # nothing soft may show through the cover: push it back along `ax`
        for v in o.data.vertices:
            for a in ax:
                h = T_.ray_cast(v.co + a * .15, -a)[0]
                if h and (v.co - h).dot(a) > -gap: v.co = h - a * gap
    WO = round_poly([(.124, -.2), (.124, .24), (.107, .33), (.066, .385), (-.066, .385), (-.107, .33), (-.124, .24), (-.124, -.2)], .03)
    for v in fb.data.vertices:                                 # recess for the loose pad and two pockets for the loudspeakers
        q = v.co - PIV; x, t = q.x, q.dot(UP) / BS
        if q.dot(FW) < b_c(t) + .1 * b_h(t): continue
        k = .031 * ss(0, .010, sdf(WO, x, t))
        for s, h in SP: hq = (h - PIV).dot(UP); k = max(k, .040 * ss(0, .005, min(.036 - abs(x - s * .078), .067 - abs(t * BS - hq))))
        v.co -= FW * min(k, max(0, q.dot(FW) - b_c(t) + b_h(t) * .75))
    part('tr_seat_foam_back_l', fb, text('N001 88 131', (TF.ray_cast(Bk(.002, .47, .3), -FW)[0] or Bk(0, .47, .04)), .014, X, UP, .0008, 'leather_tan'), smooth=45)
    pad = []
    for k in range(25):
        t = .006 + (.376 - .006) * k / 24; w = curve([(-.05, .112), (.1, .117), (.24, .115), (.33, .098), (.36, .076), (.38, .040)])(t); front_ = b_c(t) + b_h(t) - .0035; q = []
        for a in [TAU * j / 40 for j in range(40)]:
            ca, sa = cos(a), sin(a); x = w * math.copysign(abs(ca) ** .5, ca); d = math.copysign(abs(sa) ** .5, sa); dd = front_ - .0165 + .0155 * d * (.55 if k in (0, 24) else 1) + (.008 * (1 - (x / .13) ** 2) - .007 * ss(.6, 1, abs(x) / w)) * (d > 0); q.append(Bk(x, t, dd))
        pad.append(q)
    pd = grid_mesh('pad', pad, True, True, 'leather_tan'); mod(pd, 'SUBSURF', levels=1, render_levels=1); apply(pd); under(pd, T2, (FW,), .0060)
    part('tr_seat_foam_insert_l', pd, text('N001 88 132', (bvh(pd).ray_cast(Bk(.002, .10, .3), -FW)[0] or Bk(0, .10, .06)), .013, X, UP, .0012, 'leather_tan'), smooth=60)
    part('tr_seat_foam_cushion_l', foam_c, smooth=60)

    # loudspeakers in the head part
    for (s, h), nm in zip(SP, ('out', 'in')):
        o = h - FW * .0165; P = [plate(round_poly([(-.031, -.061), (.031, -.061), (.031, .061), (-.031, .061)], .005), .003, o, X, UP, (), 'black_plastic', .0008)]
        rows = []                                              # oval cone with a rolled edge
        for a, b, d in ((.0285, .0510, .0018), (.0275, .0500, .0042), (.0255, .0475, .0046), (.0240, .0455, .0020), (.0225, .0435, .0016), (.0170, .0320, -.0060), (.0090, .0130, -.0130)): rows.append([o + X * x + UP * y + FW * d for x, y in oval(0, 0, a, b, 40, 2.6)])
        cone = grid_mesh('cone', rows, True, False, 'black_plastic'); cone.data.materials.clear(); cone.data.materials.append(mat('rubber'))
        P += [cone, lathe([(-.014, .0098), (-.0085, .0096), (-.0055, .0070), (-.0042, .0001)], o, FW, 28, 'black_plastic'), box(o - FW * .010, (.050, .098, .018), 'black_plastic', .006, rot=M), cyl(o - FW * .017, o - FW * .031, .0175, 'zinc', 32, bevel=.002)]
        P += [screw(o + X * a * .0265 + UP * b * .0555 + FW * .0015, FW, .0035, 'zinc_yellow', .006) for a in (1, -1) for b in (1, -1)]
        P += [tube(smooth_path([o + X * a * .0025 - UP * .008 + FW * -.007, o + X * a * .005 - UP * .020 + FW * -.001, o + X * a * .007 - UP * .031 + FW * -.0035]), .0008, 'copper', 6) for a in (1, -1)]
        P += [box(o + X * a * .008 - FW * .029 - UP * .02, (.0048, .012, .004), 'brass', .0004, rot=M) for a in (1, -1)]
        part(f'tr_headrest_speaker_{nm}_l', *P)
    w = []; p0 = SP[0][1]; p1 = SP[1][1]                         # their lead: down the rear of the foam to a plug under the cushion
    for k, (cn, off) in enumerate((('wire_L/W', 0), ('wire_L', .0022), ('wire_G/W', .0044), ('wire_G', .0066))):
        a = p0 if k < 2 else p1; dn = lambda t, x=.03: Bk(x + off, t, b_c(t) - b_h(t) + .0085)
        w.append(tube(smooth_path([a - FW * .031 + X * (off - .003) - UP * .020, a - FW * .040 - UP * .07, dn(.60), dn(.45), dn(.25), dn(.05), dn(-.03), V((XS + .03 + off, 1.555, .222)), V((XS + .03 + off, 1.52, .206))], 6), .0009, cn, 6))
    w += [tube(smooth_path([Bk(.0335, t, b_c(t) - b_h(t) + .0085) for t in (.56, .45, .3, .12, .02)]), .0045, 'black_plastic', 10), box(V((XS + .0335, 1.512, .206)), (.014, .022, .010), 'white_plastic', .001), box(V((XS + .0335, 1.522, .213)), (.005, .010, .003), 'white_plastic', .0005)]
    part('tr_seat_speaker_lead_l', *w)

    seat_hard()
def seat_hard():                       # everything under the covers, then both seats are put in their places
    # pressed frames
    rows = []
    for t in [-.035 + (.800 + .035) * k / 40 for k in range(41)]:   # back bucket: pressed shell behind the foam with turned-in flanges
        w_ = b_w(t) - .012 - .004 * ss(.30, .05, t) - (.05 * ss(.74, .80, t)); d = b_c(t) - b_h(t) + .010; fl = .040 if t < .55 else .030; dish = .007 * (1 if .06 < t < .30 or .38 < t < .52 else 0) ; r = []
        for x, dd in ((-w_, fl), (-w_, fl * .5), (-w_ + .010, .013), (-w_ + .038, .001), (-w_ * .72, 0), (-w_ * .62, dish), (-w_ * .3, dish), (0, dish), (w_ * .3, dish), (w_ * .62, dish), (w_ * .72, 0), (w_ - .038, .001), (w_ - .010, .013), (w_, fl * .5), (w_, fl)): r.append(Bk(x, t, d + dd))
        rows.append(r)
    sh = grid_mesh('fr', rows, False, False, 'steel_dark'); mod(sh, 'SOLIDIFY', thickness=.0011, offset=0); mod(sh, 'BEVEL', width=.0004, segments=1)
    fr = [sh] + [cyl(Bk(s * .232, t / BS, -.004), Bk(s * .214, t / BS, -.004), .008, 'steel', 6) for s in (1, -1) for t in (.105, .185)]
    part('tr_seat_frame_back_l', *fr)
    rows = []; wq = lambda q: c_w(q) - .012
    for q in [.015 + (.490 - .015) * k / 34 for k in range(35)]:
        z = c_b(q) + .0045 + .012 * ss(.05, .0, q) + .020 * ss(.445, .490, q); r = []; w_ = wq(q) - .06 * ss(.445, .495, q); step = .010 if .10 < q < .19 or .27 < q < .40 else 0
        for x, dz in ((-w_, .032), (-w_, .012), (-w_ + .006, .002), (-w_ + .02, 0), (-.150, 0), (-.138, .006 + step * .3), (-.07, .006 + step), (0, .006 + step), (.07, .006 + step), (.138, .006 + step * .3), (.150, 0), (w_ - .02, 0), (w_ - .006, .002), (w_, .012), (w_, .032)): r.append(V((XS + x, C_Y0 - q, z + dz)))
        rows.append(r)
    sh = grid_mesh('pan', rows, False, False, 'steel_dark'); mod(sh, 'SOLIDIFY', thickness=.0012, offset=0); apply(sh)
    cut(sh, [cyl(V((XS + x, C_Y0 - q, .19)), V((XS + x, C_Y0 - q, .27)), .016, seg=24) for x in (-.034, .034) for q in (.045, .080, .218)])
    part('tr_seat_frame_cushion_l', sh, *[ring(V((XS + x, C_Y0 - q, c_b(q) + (.0110 if q > .05 else .0125))), Z, .0185, .0158, .0025, 'steel_dark', 24) for x in (-.034, .034) for q in (.045, .080, .218)])
    # wire spring across the lower back
    zz = []; n = 7
    for k in range(n + 1): zz += [Bk(.075 * (1 if k % 2 else -1), .06 + .025 * k, -.022), Bk(.075 * (1 if k % 2 else -1), .06 + .025 * k + .013, -.022)]
    ends = [tube(fillet_path([Bk(s * .10, .06 + .175 * j, -.022), Bk(s * .150, .06 + .175 * j, -.026), Bk(s * .205, .055 + .175 * j, -.030)], .01), .0016, 'steel', 8) for s in (1, -1) for j in (0, 1)]
    part('tr_seat_lumbar_spring_l', tube(fillet_path(zz, .012, 5), .0017, 'steel', 8), *ends, *[tube([Bk(s * .10, .055, -.022), Bk(s * .10, .24, -.022)], .0017, 'steel', 8) for s in (1, -1)], *[tube([Bk(-.10, t, -.022), Bk(.10, t, -.022)], .0014, 'steel', 8) for t in (.0585, .2365)])
    # hog rings that hold the covers to the foam wires
    hr = []
    for p in [Bk(s * .135, t, b_c(t) + b_h(t) - .012) for s in (1, -1) for t in (.02, .08, .15, .22, .29)] + [V((XS + s * .143, C_Y0 - q, c_t(q) - .020)) for s in (1, -1) for q in (.08, .16, .24, .32)] + [V((XS + a, C_Y0 - .455, c_b(.455) + .010)) for a in (-.15, -.075, 0, .075, .15)]:
        hr.append(tube([p + X * (.006 * cos(a)) + Z * (.006 * sin(a)) + Y * .0015 * a / 6 for a in [TAU * j / 16 * .97 for j in range(17)]], .0008, 'zinc', 6))
    part('tr_seat_hog_rings_l', *hr)

    # hinge plates: outer side with the recliner, inner side a plain pivot
    ox = .234; O = V((XS + ox, 0, 0)); pl = lambda pts, x, m='black_paint', th=.0035, ho=(): plate(pts, th, V((x, 0, 0)), Y, Z, ho, m, .0008)
    pv = (PIV.y, PIV.z); bt = lambda t, d: ((UP * t + FW * d).y + PIV.y, (UP * t + FW * d).z + PIV.z)
    low = round_poly([(1.560, .232), (1.330, .222), (1.322, .238), (1.400, .262), (1.462, .318), (1.505, .345), (1.548, .325), (1.562, .280)], .012)
    arm = round_poly([bt(-.03, .032), bt(.05, .036), bt(.10, .020), bt(.205, .014), bt(.205, -.024), bt(.10, -.032), bt(.03, -.042), bt(-.03, -.036)], .012)
    hb = [bt(.105, -.005), bt(.185, -.005)]
    part('tr_seat_recliner_lower_l', pl(low, O.x, ho=[(1.532, .250, .0045), (1.345, .234, .0045), (*pv, .011)]), pl(round_poly([(1.548, .236), (1.36, .228), (1.41, .250), (1.545, .268)], .008), O.x + .0028, th=.0025), box((O.x - .012, 1.40, .2290), (.016, .20, .003), 'black_paint', .001), smooth=30)
    part('tr_seat_recliner_arm_l', pl(arm, O.x + .0062, ho=[(*hb[0], .0045), (*hb[1], .0045), (*pv, .011)]), *[plate(round_poly([bt(.09, s * .014 - .004), bt(.20, s * .012 - .005), bt(.20, s * .017 - .005), bt(.09, s * .021 - .004)], .002), .005, V((O.x + .0095, 0, 0)), Y, Z, (), 'black_paint', .001) for s in (1, -1)], *[bolt((O.x + .0085, *h), X, .008, .026) for h in hb])
    # toothed sector on the arm and the toothed pawl on the lower plate
    N = 44; sec = [(PIV.y + r * cos(a), PIV.z + r * sin(a)) for k in range(N) for r, a in ((.0355, rad(200) + rad(150) * k / N), (.0390, rad(200) + rad(150) * (k + .3) / N), (.0390, rad(200) + rad(150) * (k + .55) / N), (.0355, rad(200) + rad(150) * (k + .85) / N))]
    sec += [(PIV.y + .016 * cos(rad(a)), PIV.z + .016 * sin(rad(a))) for a in range(-10, -171, -20)]
    part('tr_seat_recliner_gear_l', plate(sec, .004, (O.x + .0108, 0, 0), Y, Z, (), 'steel', .0003), cyl((O.x - .004, *pv), (O.x + .022, *pv), .0095, 'steel', 28, bevel=.001), cyl((O.x + .013, *pv), (O.x + .0145, *pv), .016, 'steel', 32, bevel=.0004))
    a0 = rad(275); paw = []
    for k in range(9): a = rad(262) + rad(25) * k / 8; paw += [(PIV.y + (.0400 if k % 2 else .0372) * cos(a), PIV.z + (.0400 if k % 2 else .0372) * sin(a))]
    paw += [(1.516, .2545), (1.532, .2515), (1.536, .2440), (1.500, .2440), (1.4985, .250)]
    part('tr_seat_recliner_pawl_l', plate(paw, .004, (O.x + .0108, 0, 0), Y, Z, (), 'steel', .0004), cyl((O.x - .001, 1.530, .2478), (O.x + .016, 1.530, .2478), .0045, 'steel', 20, bevel=.0005))
    # flat spiral spring that folds the back forward
    sp = []; tn = 4.2
    for k in range(int(tn * 40) + 1): a = TAU * k / 40; r = .0105 + .0145 * k / (tn * 40); sp.append(V((O.x + .019, PIV.y + r * cos(a), PIV.z + r * sin(a))))
    sp.append(sp[-1] + V((0, .004, .010))); part('tr_seat_recliner_spring_l', strap(sp, .0065, X, .0011, 'steel_dark'), box((O.x + .0175, PIV.y, PIV.z), (.010, .0205, .003), 'steel', .0005), cyl((O.x + .008, *[sp[-1].y, sp[-1].z]), (O.x + .0225, sp[-1].y, sp[-1].z), .003, 'steel', 14))
    # release lever: zinc bell crank, link, lever arm with grip, return spring
    bell = round_poly([(1.522, .262), (1.488, .268), (1.440, .262), (1.428, .250), (1.440, .240), (1.500, .244), (1.522, .248)], .006)
    grip = loft([[V((O.x + .030 + dx * s, y, zc + dz * s)) for dx, dz in [(.0085 * cos(a), .0075 * sin(a)) for a in [TAU * j / 20 for j in range(20)]]] for y, zc, s in [(1.440, .2445, .55), (1.436, .2445, .9), (1.42, .244, 1.0), (1.39, .242, 1.05), (1.372, .240, 1.0), (1.366, .2395, .8), (1.363, .239, .4)]], 'black_plastic')
    part('tr_seat_recliner_lever_l', plate(bell, .0025, (O.x + .0165, 0, 0), Y, Z, [(1.512, .2555, .003)], 'zinc', .0006), cyl((O.x + .010, 1.500, .2545), (O.x + .020, 1.500, .2545), .0055, 'zinc', 20, bevel=.0008), tube(fillet_path([V((O.x + .0165, 1.452, .252)), V((O.x + .028, 1.445, .2455)), V((O.x + .028, 1.40, .2435))], .006), .0030, 'steel', 12), grip, bolt((O.x + .0178, 1.443, .2505), X, .005, .008, 'zinc'))
    part('tr_seat_recliner_return_spring_l', spring((O.x + .0165, 1.545, .2435), (O.x + .0165, 1.512, .2435), .0042, .0009, 11, 'zinc', 6), tube(fillet_path([V((O.x + .0165, 1.512, .2435)), V((O.x + .0165, 1.508, .2475)), V((O.x + .0165, 1.5055, .2475))], .001), .0006, 'zinc', 6))
    part('tr_seat_recliner_bolts_l', bolt((O.x + .0018, 1.532, .250), X, .010, .018), bolt((O.x + .0018, 1.345, .234), X, .010, .018))
    # plastic covers of the recliner
    if YEAR > 1998: recliner_cover_nb(bt, pv, O)
    else:
        ol = [bt(.215, .030), bt(.215, -.030), bt(.10, -.048), (1.566, .300), (1.560, .232), (1.500, .216), (1.320, .213), (1.308, .222), (1.312, .236), (1.375, .262), (1.420, .300), bt(.06, .052), bt(.13, .040)]
        m = lambda th, x, g=0: round_poly(ol, .018, 5)
        O2 = m(0, 0); rows = []
        O2 = [(p.x, p.y) for p in resample([(a, b, 0) for a, b in O2], 120, True)]
        def inset(i, d):
            a, b, c_ = V((*O2[i - 1], 0)), V((*O2[i], 0)), V((*O2[(i + 1) % len(O2)], 0)); t = (c_ - a).normalized(); n_ = V((t.y, -t.x, 0)); q = b + n_ * d; area = sum(O2[k - 1][0] * O2[k][1] - O2[k][0] * O2[k - 1][1] for k in range(len(O2)))
            return b + n_ * d * (-1 if area > 0 else 1)
        prof = [(0.0012, -.016), (0, -.012), (0, .004), (.0008, .0120), (.0030, .0168), (.0070, .0190), (.0160, .0200)]
        for dn_, xx in prof: rows.append([V((O.x + .012 + xx, *inset(i, dn_)[:2])) for i in range(len(O2))])
        cv0 = grid_mesh('cv0', rows, True, False, 'black_plastic'); in_ = [(p.y, p.z) for p in rows[-1]]
        face = plate(in_, .0006, (O.x + .012 + .0200, 0, 0), Y, Z, (), 'black_plastic', .0001)
        slot = plate(round_poly([(1.450, .232), (1.355, .228), (1.355, .252), (1.450, .258)], .004), .012, (O.x + .032, 0, 0), Y, Z, (), 'black_plastic', .0001); cut(face, slot)
        lip = tube([V((O.x + .0322, p.x, p.y)) for p in resample([(a, b, 0) for a, b in round_poly([(1.450, .232), (1.355, .228), (1.355, .252), (1.450, .258)], .004)], 40, True)], .0012, 'black_plastic', 8, closed=True)
        dome = lathe([(.018, .046), (.0205, .0452), (.0225, .0435), (.0228, .0405), (.0216, .0395), (.0216, .0375), (.0230, .0365), (.0236, .030), (.0238, .006), (.0225, .0055), (.0215, 0)], (O.x + .012, *pv), X, 72, 'black_plastic')
        part('tr_seat_recliner_cover_l', cv0, face, lip, dome, screw((O.x + .0350, *pv), X, .004, 'steel_dark', .02), smooth=40)
    ix = -.227; I = XS + ix
    ilow = round_poly([(1.545, .224), (1.430, .220), (1.428, .236), (1.470, .256), (1.484, .330), (1.505, .350), (1.527, .335), (1.545, .270)], .010); iarm = round_poly([bt(-.02, .018), bt(.09, .018), bt(.115, .008), bt(.115, -.018), bt(.09, -.024), bt(-.02, -.018)], .008)
    part('tr_seat_hinge_l', pl(ilow, I, ho=[(*pv, .007)]), pl(iarm, I + .0062), bolt((I - .002, *pv), -X, .010, .014), cyl((I + .008, *pv), (I - .001, *pv), .011, 'steel', 24, bevel=.0008), bolt((I + .0045, *bt(.095, -.004)), -X, .007, .02), bolt((I - .0018, 1.530, .236), -X, .008, .016), bolt((I - .0018, 1.445, .2285), -X, .008, .016))
    rr = [[V((I - .0105 + .002, p.x, p.y)) for p in resample([(a, b, 0) for a, b in round_poly([(1.553, .214), (1.418, .210), (1.416, .242), (1.458, .262), (1.472, .338), (1.505, .362), (1.538, .344), (1.555, .270)], .014)], 72, True)]]
    c0 = sum(rr[0], V()) / 72
    for g, xx in ((.98, -.006), (.93, -.009), (.80, -.0105), (.3, -.011)): rr.append([c0 + (p - c0) * g + X * xx for p in rr[0]])
    part('tr_seat_hinge_cover_l', grid_mesh('hc', [[p + X * .012 for p in rr[0]]] + rr, True, False, 'black_plastic'), plate([(p.y, p.z) for p in rr[-1]], .0004, (rr[-1][0].x, 0, 0), Y, Z, (), 'black_plastic', .0001), smooth=45)

    # runners: C-shaped lower rail on two feet, upper rail, teeth, locks, lever, helper springs
    zr = .2035
    def cee(w, h, th, lip, up=1):      # channel section (x, z)
        k = up; return [(-w, 0), (w, 0), (w, h * k), (w - lip, h * k), (w - lip, (h - th) * k), (w - th, (h - th) * k), (w - th, th * k), (-w + th, th * k), (-w + th, (h - th) * k), (-w + lip, (h - th) * k), (-w + lip, h * k), (-w, h * k)]
    for nm, x in (('out', .186), ('in', SEAT_BOLTS[0][0] - XS)):
        x0 = XS + x; ys = (1.043, 1.382); B2 = [SEAT_BOLTS[i] for i in ((1, 3) if x > 0 else (0, 2))]
        lo = loft([[V((x0 + a, y, zr + b)) for a, b in cee(.0165, .014, .0022, .0095)] for y in ys], 'black_paint'); bevel(lo, .0006, 1)
        feet = []
        for y, s in ((ys[0], -1), (ys[1], 1)):
            bx, by, bz = B2[0 if s < 0 else 1]; by -= DY; z1 = bz - DZ; mx = (bx + x0) / 2; hw = .018 + abs(bx - x0) / 2
            feet += [plate(round_poly([(-hw, -.012), (hw, -.012), (hw, .012), (bx - mx + .016, .044), (bx - mx - .016, .044), (-hw, .012)], .008), .003, (mx, by - s * .030, z1 + .0015), X, Y * s, [(bx - mx, .030, .0055)], 'black_paint', .0008), box((x0, by - s * .036, (zr + z1) / 2 + .001), (.032, .003, zr - z1 + .003), 'black_paint', .001), bolt((bx, by, z1 + .003), Z, .010, .022, 'zinc_yellow')]
        tee = [plate([(ys[0] + .06 + .011 * k + dy, dz) for k in range(26) for dy, dz in ((0, 0), (.001, .0055), (.0055, .0055), (.0065, 0))] + [(ys[0] + .06 + 26 * .011, -.004), (ys[0] + .06, -.004)], .002, (x0 - .0205 * (1 if x > 0 else -1), 0, zr + .003), Y, Z, (), 'black_paint', .0003)]
        part(f'tr_seat_rail_lower_{nm}_l', lo, *feet, *tee, smooth=30)
        up = loft([[V((x0 + a, y, zr + .0245 + b)) for a, b in [(-.0125, 0), (-.0125, -.0205), (-.0060, -.0205), (-.0060, -.0180), (-.0100, -.0180), (-.0100, -.0025), (.0100, -.0025), (.0100, -.0180), (.0060, -.0180), (.0060, -.0205), (.0125, -.0205), (.0125, 0)]] for y in (1.060, 1.460)], 'black_paint'); bevel(up, .0005, 1)
        studs = [j for y in (1.11, 1.43) for j in (box((x0, y, zr + .0305), (.030, .040, .014), 'black_paint', .002), )]
        balls = [cyl((x0 - .0085, y, zr + .0065), (x0 + .0085, y, zr + .0065), .0032, 'steel', 14) for y in (1.09, 1.15, 1.33, 1.37)]
        part(f'tr_seat_rail_upper_{nm}_l', up, *studs, *balls, smooth=30)
        s = 1 if x > 0 else -1; lx = x0 - s * .026
        part(f'tr_seat_rail_lock_{nm}_l', plate([(1.195, 0), (1.315, 0), (1.315, .014), (1.195, .014)], .003, (lx, 0, zr + .008), Y, Z, (), 'black_paint', .0006), *[box((lx + s * .005, 1.230 + .011 * k + .0088, zr + .012), (.012, .004, .006), 'steel', .0006) for k in range(5)], cyl((lx, 1.175, zr + .015), (lx, 1.335, zr + .015), .0035, 'black_paint', 14, bevel=.0005), *[box((lx + s * .006, y, zr + .0215), (.022, .012, .004), 'black_paint', .001) for y in (1.183, 1.327)])
        part(f'tr_seat_rail_spring_{nm}_l', spring((x0 - s * .038, 1.075, zr + .010), (x0 - s * .038, 1.340, zr + .010), .0058, .0013, 40, 'steel_dark', 4), tube(fillet_path([V((x0 - s * .038, 1.340, zr + .010)), V((x0 - s * .038, 1.365, zr + .010)), V((x0 - s * .014, 1.365, zr + .014))], .004), .0012, 'steel_dark', 8), tube(fillet_path([V((x0 - s * .038, 1.075, zr + .010)), V((x0 - s * .038, 1.060, zr + .010)), V((x0 - s * .015, 1.060, zr + .006))], .004), .0012, 'steel_dark', 8))
    lx = XS + .160; lv = fillet_path([V((lx, 1.202, zr + .023)), V((lx, 1.075, zr + .020)), V((lx - .004, 1.020, zr + .010)), V((lx - .050, .985, zr + .020))], .022)
    part('tr_seat_slide_lever_l', tube(lv, .0055, 'black_paint', 16), tube([lv[-1] + (lv[-1] - lv[-2]).normalized() * d for d in (-.052, -.050, -.02, .004, .008)], [.006, .0085, .0095, .0095, .006], 'black_plastic', 18))
    part('tr_seat_lock_wire_l', tube(smooth_path([V((XS + .160, 1.202, zr + .017)), V((XS + .150, 1.215, zr + .024)), V((XS + .02, 1.26, zr + .0255)), V((XS - .114, 1.305, zr + .024)), V((XS - .124, 1.315, zr + .017))]), .0013, 'brass', 8))
    ids = [k[:-2] for k in list(PARTS) if k.startswith(('tr_seat', 'tr_headrest')) and k.endswith('_l')]
    for i in ids: PARTS[i + '_l'].data.transform(Matrix.Translation((0, DY, DZ)))
    for i in ids:                                              # the inner side of the cushion steps in over the foot of the tunnel
        if any(k in i for k in ('cushion', 'hinge')):
            for v in PARTS[i + '_l'].data.vertices:
                lim = .182 - .032 * ss(.405, .440, v.co.z)
                if v.co.x < lim: v.co.x = lim - (lim - v.co.x) * .020 / (lim - .118)
        elif any(k in i for k in ('cover_back', 'foam_back', 'frame_back')):      # the bolster is pressed in where it leans on the tunnel
            for v in PARTS[i + '_l'].data.vertices:
                lim = .166 - .046 * ss(.36, .50, v.co.z)
                if v.co.x < lim: v.co.x = lim - (lim - v.co.x) * .20
    for k, o in PARTS.items():                                  # both seats stand two notches forward of the last one on their rails
        if k.startswith(('tr_seat', 'tr_headrest')) and 'rail_lower' not in k:
            for v in o.data.vertices: v.co.y -= .022
    both(ids)
if 'seat' in DO and YEAR < 1999: seat()
def script(size, f, r=.0009, material='vinyl_dash', seg=6):
    """The word Miata in a running hand; f(a, b) places it (a along the line, b up), size = height of the capital."""
    st = [[(-1.62, .02), (-1.56, .10), (-1.46, .55), (-1.36, .98), (-1.30, 1.0), (-1.27, .62), (-1.24, .28), (-1.10, .62), (-.92, .98), (-.86, .98), (-.88, .55), (-.90, .12), (-.82, 0), (-.70, .14), (-.60, .40), (-.63, .16), (-.55, .0), (-.42, .10), (-.30, .32)],
          [(-.08, .42), (-.20, .48), (-.34, .30), (-.34, .06), (-.20, .02), (-.08, .30), (-.05, .44), (-.10, .10), (0, 0), (.12, .16), (.30, .60), (.38, .92), (.28, .50), (.24, .12), (.34, 0), (.48, .12), (.58, .30)],
          [(.84, .42), (.72, .48), (.58, .30), (.58, .06), (.72, .02), (.84, .30), (.88, .44), (.83, .10), (.94, 0), (1.12, .10), (1.34, .26)], [(.12, .60), (.32, .64), (.58, .66)]]
    o = [tube([f(a * size, b * size) for a, b, _ in smooth_path([(a, b, 0) for a, b in q], 5)], r, material, seg) for q in st]
    return o + [tube([f(-.52 * size, .62 * size), f(-.47 * size, .72 * size)], r * 1.3, material, seg)]
# ---------------------------------------------------------------- the steel shell under the trim
_metal = {}
def metal(*names):                     # the pressings the soft trim lies on, read from the finished shell when it is there
    if names not in _metal:
        _metal[names] = None; vs, fs = [], []
        for sysn, pre in (('shell', 'sh_'), ('exhaust', 'ex_'), ('electric', 'el_'), ('cabin', 'ca_'), ('body', 'bd_'), ('glass', 'gl_')) + ((('brakes', 'br_'),) if YEAR < 1996 else ()):
            f = os.path.join(os.environ.get('CAR_OUT', '.'), sysn + '.glb')
            if not os.path.exists(f) or not any(k.startswith(pre) for k in names): continue
            keep = set(bpy.data.objects); mats = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=f); new_ = [o for o in bpy.data.objects if o not in keep]; bpy.context.view_layer.update()
            for o in new_:
                n = o.name if o.name.startswith(pre) else (o.parent.name if o.parent else o.name)
                if o.type == 'MESH' and any(n == k or n in (k + '_l', k + '_r') for k in names): b = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [[b + i for i in f_.vertices] for f_ in o.data.polygons]
            for o in new_: bpy.data.objects.remove(o, do_unlink=True)
            for m in [m for m in bpy.data.materials if m not in mats]: bpy.data.materials.remove(m)
        if fs: _metal[names] = BVHTree.FromPolygons(vs, fs)
    return _metal[names]
def lay(o, names, eye, gap=.0045, reach=.03, soft=6, wide=2, keep=None):
    """Settle a cloth on the metal: every point slides on the line from eye(point, normal) until it lies `gap` above the sheet; hollows are bridged softly."""
    T = metal(*names)
    if not T: return o
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bm.verts.ensure_lookup_table(); E = [eye(v.co, v.normal) for v in bm.verts]; D = [v.co - e for v, e in zip(bm.verts, E)]; d0 = []
    for e, d in zip(E, D): L = d.length; h = T.ray_cast(e, d / L, L + reach); d0.append(h[3] - gap - L if h[0] else 0)
    nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    for _ in range(1): d0 = [max(d0[i], min((d0[j] for j in nb[i]), default=0)) for i in range(len(d0))]      # bolt heads leave no spikes
    for _ in range(wide): d0 = [min([d0[i]] + [d0[j] for j in nb[i]]) for i in range(len(d0))]      # step up before the edge, not at it
    d = d0
    for _ in range(soft): d = [min(d0[i], .5 * d[i] + .5 * sum(d[j] for j in nb[i]) / len(nb[i])) if nb[i] else d[i] for i in range(len(d))]
    for v, q, w in zip(bm.verts, d, D): v.co += w.normalized() * q * (keep(v.co) if keep else 1)
    bm.to_mesh(o.data); bm.free(); return o
def over_wires(o, names=('el_loom_rear', 'el_w_g2_2', 'el_w_bck_2'), gap=.0015):
    """Flat wires that cross the floor are narrower than the carpet's mesh: lift the carpet softly over them, both faces alike."""
    W_, K_ = metal(*names), bvh(o)
    if not W_: return
    need = []
    for i in range(56, 309):                                    # every 2 mm across the floor beside the tunnel
        for j in range(188, 410):
            x, y = .0 + i * .002, .860 + j * .002; h = W_.ray_cast(V((x, y, .245)), -Z, .05)[0]
            if not h: continue
            lo = K_.ray_cast(V((x, y, .190)), Z, .08)[0]
            if lo and lo.z + .0125 > h.z + gap > lo.z: need.append((x, y, h.z + gap - lo.z))
    if not need: return
    from mathutils.kdtree import KDTree
    T = KDTree(len(need)); [T.insert(V((x, y, 0)), i) for i, (x, y, _) in enumerate(need)]; T.balance(); n = 0
    for v in o.data.vertices:
        if v.co.z > .262: continue
        q = [need[i][2] * ss(.045, .012, d) for _, i, d in T.find_range(V((v.co.x, v.co.y, 0)), .045)]
        if q: v.co.z += max(q); n += 1
    print('carpet over wires: most', round(max(k for _, _, k in need) * 1000, 1), 'mm,', n, 'points')
def past_loom(o, name, s, gap=.0010):
    """The looms lie in the corner between floor and sill behind the carpet: where one is thicker than the corner the carpet gives way towards the cabin, over the whole length softly."""
    f = os.path.join(os.environ.get('CAR_OUT', '.'), 'electric.glb')
    if not os.path.exists(f): return
    keep = set(bpy.data.objects); mats = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=f); new_ = [o_ for o_ in bpy.data.objects if o_ not in keep]; bpy.context.view_layer.update()
    P = [o_.matrix_world @ v.co for o_ in new_ if o_.type == 'MESH' and (o_.name == name or o_.parent and o_.parent.name == name) for v in o_.data.vertices]
    for o_ in new_: bpy.data.objects.remove(o_, do_unlink=True)
    for m in [m for m in bpy.data.materials if m not in mats]: bpy.data.materials.remove(m)
    P = [p for p in P if p.x * s > .575 and p.z < .300 and .72 < p.y < 1.672]
    if not P: return
    D, K_ = V((-s, 0, 1)).normalized(), bvh(o); ys = [.730 + .010 * i for i in range(94)]; ax = []
    for y in ys:
        q = [p for p in P if abs(p.y - y) < .012 and math.hypot(p.x - s * .630, p.z - .230) < (.018 if y < 1.585 else .062)]      # without the branches
        if len(q) < 6: ax.append(None); continue
        q = [p for p in q if abs(p.y - y) < .006] or q; lo, hi = [V([g(p[i] for p in q) for i in range(3)]) for g in (min, max)]; c = (lo + hi) / 2; c.y = y; R = max(hi.z - lo.z, 0) / 2
        if R > .014: ax.append(None); continue                   # a branch leaves here
        a_ = K_.ray_cast(c, D, .035); b_ = K_.ray_cast(c, -D, .035); d = a_[3] if a_[0] and (not b_[0] or a_[3] <= b_[3] + .0060) else None
        if d is None: d = -(b_[3] + .0060) if b_[0] else .035      # the loom's middle already stands in front of the carpet
        ax.append((c, R + gap - d))
    need = [max([0] + [min(ax[j][1], .030) for j in range(max(0, i - 3), min(len(ys), i + 4)) if ax[j]]) for i in range(len(ys))]; need = [sum(need[max(0, i - 3):i + 4]) / len(need[max(0, i - 3):i + 4]) for i in range(len(ys))]
    import numpy as np
    good = [(y, a_[0].x, a_[0].z) for y, a_ in zip(ys, ax) if a_]
    for v in o.data.vertices:
        if v.co.x * s < .530 or not .700 < v.co.y < 1.690 or v.co.z > .300: continue
        y = v.co.y; k_ = float(np.interp(y, ys, need)) * ss(.700, .730, y) * ss(1.690, 1.665, y); cx_, cz_ = (float(np.interp(y, [g[0] for g in good], [g[i] for g in good])) for i in (1, 2))
        if k_ > 0: v.co += D * k_ * ss(.055, .022, math.hypot(v.co.x - cx_, v.co.z - cz_))
    print('carpet past', name, 'most', round(max(need) * 1000, 1), 'mm at y', round(ys[need.index(max(need))], 3), '; stations', len(good))
def sill_top(y):                       # upper edge of the sill's weld flange at this station
    T = metal('sh_sill_inner', 'sh_sill_outer'); z = [h[0].z for h in (T.ray_cast(V((x, y, .75)), -Z) for x in (.6538, .6545, .6552, .6560, .6568)) if h[0]] if T else []
    return max(z, default=SILL_Z[1])
# ---------------------------------------------------------------- doors
SZ = sill_top(1.2)                                                                  # top of the sill in the door opening
CY0, CY1, CZ0, CZ1 = DOOR_Y[0] + .050, DOOR_Y[1] - .060, .345, .802      # front and rear end, bottom and top of the door card
_bl = sorted((p[1], p[2]) for p in SK.CURVES['belt']); BELT = lambda y: float(np.interp(y, [q[0] for q in _bl], [q[1] for q in _bl])) - .008      # top of the card under the belt line
def shut(name):                        # shut line of the door as y over z
    c = sorted((p[2], p[1]) for p in SK.CURVES[name]); return lambda z: float(np.interp(z, [q[0] for q in c], [q[1] for q in c]))
DF, DR = shut('door_f'), shut('door_r')
XD = curve([(.35, .6925), (.42, .6905), (.55, .6875), (.62, .6830), (.68, .6670), (.76, .6650), (.83, .6710)])      # inner face of the pressed door frame; it bulges in under the window
KS = (CZ1 - CZ0) / .443                                                            # scale of the round pieces
def Dp(px, py):                        # place on the straight picture of the open door (trim/bat97_59_111, hinge side left) -> (y, z)
    t = (px - 24) / 1176; a = t * .885 / (1 - t + t * .885); top = 110 - (px - 180) * .043; bot = 698 + (px - 180) * .017
    return CY0 + (CY1 - CY0) * a, CZ0 + (CZ1 - CZ0) * (bot - py) / (bot - top)
def stadium(cy, cz, a, b, n=56):       # long round-ended outline: half length a, half height b
    q = [(cy + s_ * (a - b) + b * cos(t), cz + b * sin(t)) for s_, t0 in ((1, -pi / 2), (-1, pi / 2)) for t in [t0 + pi * k / (n // 2 - 1) for k in range(n // 2)]]; return q
DOOR_OUT = round_poly([Dp(*p) for p in [(185, 108), (1200, 64), (1200, 400), (1192, 560), (1160, 660), (1090, 713), (105, 696), (58, 655), (26, 560), (22, 400), (52, 322), (128, 172)]], [.02, .02, .05, .06, .06, .05, .05, .05, .05, .02, .02, .03], 5)
CARD = 0 if YEAR < 1994 else 1 if YEAR < 1996 else 2                       # 1990-93: moulded, arm rest, no pocket; 1994-95: curved grab handle, pocket behind it; from 1996: arm rest, pocket in front of it
PAD = round_poly([Dp(*p) for p in [(264, 40), (264, 268), (560, 259), (1230, 252), (1230, 40)]], [0, .010, 0, 0, 0]) if YEAR < 1997 else round_poly([Dp(*p) for p in [(264, 40), (264, 262), (600, 250), (830, 244), (885, 258), (940, 304), (1005, 362), (1070, 396), (1230, 404), (1230, 40)]], [0, .010, 0, .05, .06, .05, .06, .05, 0, 0])
PADF = round_poly([Dp(*p) for p in [(262, 40), (262, 274), (160, 296), (48, 332), (-10, 332), (-10, 40)]], [0, .010, .05, 0, 0, 0])
SPK = Dp(162, 538); HDL = Dp(656, 327); HOV = stadium(HDL[0], HDL[1], .0700, .0280, 32)
SPP = round_poly([Dp(*p) for p in [(-30, 402), (290, 402), (290, 900), (-30, 900)]], [0, .085, 0, 0], 10)            # 1990-93: corner panel that carries the loudspeaker's grille (Mazda's manual of 1990, page T-127)
def card_h(y, z):                      # how far the card stands in from the door frame
    e = sdf(DOOR_OUT, y, z); h = .0125 * (1 - max(0, 1 - e / .012) ** 2.4) if e > 0 else 0
    p = sdf(PAD, y, z)
    if p > 0: q = min(1, p / .026); h += (.034 - .021 * ss(.595, .685, z)) * (1 - (1 - q) ** 2.2) ** .5 * min(1, max(0, e) / .020) ** .55 * (1 - .30 * ss(CZ1 - .07, CZ1, z) ** 2)
    p = sdf(PADF, y, z)
    if p > 0: q = min(1, p / .018); h += (.017 - .010 * ss(.595, .685, z)) * (1 - (1 - q) ** 2.2) ** .5 * min(1, max(0, e) / .014) ** .5
    d = math.hypot(y - SPK[0], z - SPK[1]); h += .0045 * ss(.082 * KS, .073 * KS, d) if CARD else 0
    return h - .012 * ss(-.002, .003, sdf(HOV, y, z))
def fit_door(o):                       # bend a finished piece to the door of the skin
    for v in o.data.vertices:
        p = v.co; k = ss(.52, .79, p.z); p.y += min(0, DR(p.z) - .045 - CY1) * ss(1.30, CY1, p.y); p.z += (BELT(p.y) - CZ1) * k
def hang(o, x0):                       # a flat piece drawn at x0 follows the bulge of the door frame
    bm = bmesh.new(); bm.from_mesh(o.data)
    for z in (.55, .58, .605, .63, .65, .67, .69, .72): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for v in bm.verts: v.co.x += XD(v.co.z) - x0
    bm.to_mesh(o.data); bm.free(); return o
def about(o, c, k):                    # scale a finished piece round c
    for v in o.data.vertices: v.co = V(c) + (v.co - V(c)) * k
def Dx(y, z, up=0): return V((XD(z) - card_h(y, z) - up, y, z))
def door():
    N, M = 116, 54; rows = []; zmax = max(p[1] for p in DOOR_OUT); zmin = min(p[1] for p in DOOR_OUT)
    for z in [zmin + .0003 + (zmax - zmin - .0006) * k / M for k in range(M + 1)]:      # rows from bottom to top, each clipped to the outline
        xs = []
        for i in range(len(DOOR_OUT)):
            (a, b), (c, d) = DOOR_OUT[i - 1], DOOR_OUT[i]
            if (b > z) != (d > z): xs.append(a + (z - b) / (d - b) * (c - a))
        a, b = min(xs), max(xs); rows.append([Dx(a + (b - a) * (.75 * k / N + .25 * (.5 - .5 * cos(pi * k / N))), z) for k in range(N + 1)])
    o = grid_mesh('card', rows, False, False, 'vinyl_dash')
    bm = bmesh.new(); bm.from_mesh(o.data)                      # finer where the pad ends
    for lim, dist in ((.0065, .014), (.0045, .006)):
        E = [e for e in bm.edges if e.calc_length() > lim and any(abs(sdf(P, *((e.verts[0].co + e.verts[1].co) / 2).yz)) < dist for P in ((PAD, PADF, HOV)))]
        bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    for v in bm.verts:
        if sdf(DOOR_OUT, v.co.y, v.co.z) > .0009: v.co = Dx(v.co.y, v.co.z)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if sdf(HOV, f.calc_center_median().y, f.calc_center_median().z) > .0032], context='FACES')      # opening for the handle
    ed = [e for e in bm.edges if e.is_boundary]; r = bmesh.ops.extrude_edge_only(bm, edges=ed)
    for v in r['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.x = XD(v.co.z) + .004
    bm.to_mesh(o.data); bm.free(); fix_normals(o)
    s1 = [Dx(*Dp(*p)) for p in lens_pts([(30, 419), (95, 410), (180, 411), (240, 418), (290, 430)])]; s2 = [Dx(*Dp(276 - (py - 430) * .05, py)) for py in range(430, 696, 8)]; s3 = [Dx(*Dp(614 - (py - 545) * .11, py)) for py in range(545, 700, 8)]
    s4 = [Dx(*Dp(263, py)) for py in range(116, 262, 6)]
    if CARD == 1: s2 = [Dx(*Dp(*p)) for p in lens_pts([(598, 700), (621, 637), (649, 557), (674, 492)])]
    sew(o, [(s4, .0014, .003)] if CARD == 0 else [(s2, .0016, .0025), (s4, .0014, .003)] if CARD == 1 else [(s1, .0014, .0025), (s2, .0016, .0025), (s3, .0016, .0025), (s4, .0014, .003)], None, ['vinyl_dash'], fine=.005, reach=.006, wrinkle=.0005); thin(o, .42); T = bvh(o)
    st = [stitches(s, T, 'grey_plastic', off=k, pitch=.0055, r=.0005) for s, k in ((), ((s2, .003), (s2, -.003)), ((s1, .003), (s2, .003), (s2, -.004), (s3, .003), (s3, -.003)))[CARD]]
    mod(o, 'SOLIDIFY', thickness=.0014, offset=-1); apply(o); part('tr_door_card_l', o, *st, smooth=60)
    yf_ = {}                                                         # the upper part of the card starts behind the welt on the door post's edge (y .748 to .766); the door's painted sheet shows in front of it
    for v in PARTS['tr_door_card_l'].data.vertices: q = round(v.co.z, 2); yf_[q] = min(yf_.get(q, 9), v.co.y)
    def behind_welt(o_):
        for v in o_.data.vertices:
            k = ss(.596, .624, v.co.z); f = yf_.get(round(v.co.z, 2))
            if k > 0 and f and f < .7705 and v.co.y < .90: v.co.y += (.7705 - f) * min(1, (.90 - v.co.y) / (.90 - f)) * k
    behind_welt(PARTS['tr_door_card_l'])
    cy, cz = (CY0 + CY1) / 2, (CZ0 + CZ1) / 2; bo = [(cy + (y - cy) * .985, cz + (z - cz) * .972) for y, z in DOOR_OUT]
    clips = [Dp(*p) for p in [(1165, 470), (1125, 650), (1000, 700), (800, 700), (590, 695), (300, 690), (110, 685), (40, 600), (40, 420)]]; clips = [(cy + (y - cy) * .965, cz + (z - cz) * .95) for y, z in clips]
    bd = plate(bo, .0025, (.7005, 0, 0), Y, Z, [(SPK[0], SPK[1], .064 * KS), stadium(HDL[0], HDL[1], .0680, .0260, 32), (*Dp(440, 590), .012)], 'gasket', .0004)
    bd = hang(bd, .7032); zt_ = max(v.co.z for v in bd.data.vertices); bd.data.materials.append(mat('vinyl_dash'))      # the skin of the card is folded over the board's edge
    bm = bmesh.new(); bm.from_mesh(bd.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zt_ - .012), plane_no=(0, 0, 1))
    for f_ in bm.faces:
        if f_.calc_center_median().z > zt_ - .012: f_.material_index = len(bd.data.materials) - 1
    bm.to_mesh(bd.data); bm.free()
    part('tr_door_board_l', bd, *[lathe([(-.001, .009), (.0015, .009), (.002, .004), (.005, .004), (.0075, .0062), (.0135, .0025), (.0140, 0)], (XD(z) - .0014, y, z), X, 16, 'white_plastic') for y, z in clips])
    behind_welt(PARTS['tr_door_board_l'])
    # arm rest and pull: one moulding; padded upper part, hollow for the fingers behind it, lower part set back
    def sect(p, tdir, a, b, sq=3.0, n=30, dip=0, low=0):
        u = X.cross(tdir).normalized(); o = []
        for k in range(n):
            ca, sa = cos(TAU * k / n), sin(TAU * k / n); x_, z_ = a * math.copysign(abs(ca) ** (2 / sq), ca), b * math.copysign(abs(sa) ** (2 / sq), sa)
            if x_ < 0: x_ *= 1 - low * ss(-.10, -1.0, z_ / b)
            o.append(p + X * x_ + u * (z_ - dip * ss(-.35, .25, ca) * ss(.2, .8, sa)))
        return o
    face = lambda y, z: XD(z) - .0125
    # place on the picture, distance out, half height, half depth, hollow, how far the lower edge is set back
    keys = [((1029, 502), .008, .016, .008, 0, .1), ((1024, 503), .020, .030, .018, 0, .25), ((1005, 504), .0275, .0370, .0265, 0, .45), ((900, 507), .0285, .0385, .0275, 0, .5), ((880, 507), .0285, .0385, .0275, .013, .5), ((752, 507), .0285, .0385, .0275, .013, .5), ((732, 507), .0285, .0380, .0275, 0, .5), ((650, 506), .0285, .0360, .0275, 0, .45), ((606, 498), .0300, .0300, .0245, 0, .3), ((574, 472), .0340, .0220, .0190, 0, .1), ((548, 424), .0385, .0185, .0160, 0, 0), ((520, 366), .0400, .0180, .0155, 0, 0), ((504, 332), .0340, .0185, .0165, 0, 0), ((499, 318), .0240, .0180, .0190, 0, 0), ((497, 311), .0130, .0150, .0130, 0, 0)]
    if CARD == 1: keys = [((516, 288), .0010, .0110, .0100, 0, 0), ((518, 295), .0100, .0165, .0150, 0, 0), ((523, 325), .0270, .0185, .0150, 0, 0), ((536, 388), .0370, .0190, .0140, 0, 0), ((566, 452), .0400, .0195, .0140, 0, 0), ((609, 503), .0370, .0190, .0140, 0, 0), ((655, 526), .0270, .0180, .0150, 0, 0), ((689, 524), .0100, .0160, .0150, 0, 0), ((696, 523), .0010, .0110, .0100, 0, 0)]      # curved grab handle (1994 cars, straight pictures of the open door)
    P = []; A = []
    for q, off, b, a, dp_, lw in keys: y, z = Dp(*q); P.append(V((face(y, z) - off, y, z))); A.append((a, b, dp_, lw))
    Q = smooth_path(P, 6); R = []
    for i, p in enumerate(Q):
        t = (Q[min(len(Q) - 1, i + 1)] - Q[max(0, i - 1)]).normalized(); k = min(len(A) - 2, i // 6); f = i / 6 - k; m_ = [A[k][j] + (A[k + 1][j] - A[k][j]) * f for j in range(4)]; R.append(sect(p, t, m_[0], m_[1], dip=m_[2], low=m_[3]))
    arm = grid_mesh('arm', R, True, True, 'vinyl_dash' if CARD != 1 else 'black_plastic'); T = bvh(arm); ln = []
    for k in range(3, 52) if CARD != 1 else ():                                       # parting line along the arm rest, a third above its lower edge
        h = T.ray_cast(V((.5, Q[k].y, Q[k].z - .006)), X)[0]
        if h: ln.append(h)
    if ln: sew(arm, [(ln, .0024, .0017)], None, ['vinyl_dash'], fine=.004, reach=.005); T = bvh(arm)
    feet = []
    for q in ((640, 500), (960, 505), (500, 326)) if CARD != 1 else ((518, 300), (685, 524)): y, z = Dp(*q); feet.append(cyl((face(y, z) - .014, y, z), (XD(z) - .002, y, z), .011, 'black_plastic', 20, bevel=.001))
    part('tr_door_armrest_l', arm, *feet, smooth=50); sc = []
    if CARD != 1:
        for q in ((683, 524), (898, 526)):                           # two deep screws from below
            y, z = Dp(*q); h, n_, _, _ = T.ray_cast(V((.5, y, z)), X); h = h or V((face(y, z) - .045, y, z)); n_ = n_ or -X; sc += [lathe([(-.0010, .0060), (.0006, .0074), (.0010, .0086), (-.0002, .0094)], h, n_, 24, 'black_plastic'), cyl(h - n_ * .0010, h + n_ * .0002, .0064, 'black_paint', 20), screw(h - n_ * .0002, n_, .0040, 'zinc_yellow', .010)]
        y, z = Dp(507, 336); y1_, z1_ = Dp(530, 386); td = V((0, y1_ - y, z1_ - z)).normalized(); h, n_, _, _ = T.ray_cast(V((.5, y, z)), X); h = h or V((face(y, z) - .05, y, z)); n_ = n_ or -X; w_ = n_.cross(td).normalized(); td = w_.cross(n_)
        sq_ = lambda k: round_poly([(-.0115 * k, -.0115 * k), (.0115 * k, -.0115 * k), (.0115 * k, .0115 * k), (-.0115 * k, .0115 * k)], .0035 * k, 5)
        sc += [loft([[h + w_ * a + td * b + n_ * d for a, b in sq_(k)] for k, d in ((1, -.002), (1, .0004), (.95, .0010), (.6, .0013))], 'vinyl_dash'), tube([h + w_ * a + td * b + n_ * .0001 for a, b in sq_(1.07)], .0007, 'black_paint', 6, closed=True)]      # square plug over the upper screw
        part('tr_door_armrest_screws_l', *sc)
    # inner handle (trim/bat97_59_102): black bezel with a hollow behind it, release lever in the shape of a long ring, round lock knob with a rib, red mark behind the knob
    hy, hz = HDL; hx = XD(hz) - .0125; cup = []
    for a, b, d in ((.0757, .0337, .0015), (.0757, .0337, -.0020), (.0750, .0330, -.0050), (.0735, .0315, -.0070), (.0715, .0295, -.0076), (.0695, .0275, -.0068), (.0680, .0260, -.0045), (.0672, .0252, .0000), (.0665, .0245, .0060)): cup.append([V((hx + d, y, z)) for y, z in stadium(hy, hz, a, b)])
    fl = lambda y: .0165 - .0060 * ss(.0, .050, y - hy)          # the floor is deepest in front, where the fingers go
    for a, b, k_ in ((.0640, .0220, .80), (.0580, .0165, .97), (.0420, .0080, 1), (.0345, .0, 1)): cup.append([V((hx + fl(y) * k_, y, z)) for y, z in stadium(hy, hz, a, b)])
    cu = grid_mesh('cup', cup, True, False, 'black_plastic'); bm = bmesh.new(); bm.from_mesh(cu.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(cu.data); bm.free(); mod(cu, 'SOLIDIFY', thickness=.0014, offset=0); apply(cu)
    part('tr_door_handle_cup_l', cu, *[cyl((hx + .010, hy + s * .040, hz), (hx + .021, hy + s * .040, hz), .006, 'black_plastic', 14) for s in (1, -1)], screw(V((hx + fl(hy - .004) + .0004, hy - .004, hz + .006)), -X, .0032, 'steel_dark', .006), smooth=55)
    ly = hy + .0090; lev = []                                    # ring lever: hinged at the lock end, its front end comes out when pulled
    for a, b, d in ((.0545, .0225, .0062), (.0545, .0225, -.0010), (.0538, .0218, -.0048), (.0522, .0202, -.0068), (.0500, .0180, -.0072), (.0482, .0162, -.0058), (.0474, .0154, -.0025), (.0472, .0152, .0062)): lev.append([V((hx + d + .0012 * ss(.0, -.05, y - ly), y, z)) for y, z in stadium(ly, hz, a, b)])
    lv = grid_mesh('lev', lev + [lev[0]], True, False, 'black_plastic'); bm = bmesh.new(); bm.from_mesh(lv.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(lv.data); bm.free(); fix_normals(lv)
    part('tr_door_handle_l', lv, cyl((hx + .0052, ly + .0475, hz - .0195), (hx + .0052, ly + .0475, hz + .0195), .0022, 'steel_dark', 12), box((hx + .0155, ly + .0475, hz - .0145), (.022, .007, .004), 'steel_dark', .0008), cyl((hx + .0245, ly + .0475, hz - .0195), (hx + .0245, ly + .0475, hz - .0085), .0028, 'white_plastic', 14), smooth=50)
    ky = ly + .0190; red = [(y, z) for y, z in stadium(ly, hz, .0462, .0142, 48) if y > ky - .001]; o_ = V((hx + .0015, ky, hz))
    kr = [[V((hx + d, ky + r_ * cos(a), hz + r_ * sin(a))) for a in [TAU * k / 40 for k in range(40)]] for r_, d in ((.0135, .0030), (.0142, .0010), (.0142, -.0030), (.0134, -.0044), (.0115, -.0050), (.004, -.0050))]
    part('tr_door_lock_knob_l', grid_mesh('kn', kr, True, True, 'black_plastic_gloss'), loft([[V((hx + d, ky + a * k, hz + b * k2)) for a, b in round_poly([(-.0030, -.0136), (.0030, -.0136), (.0030, .0136), (-.0030, .0136)], .0026, 5)] for d, k, k2 in ((-.0040, 1.15, 1.0), (-.0085, 1.0, .985), (-.0102, .80, .95), (-.0106, .45, .88))], 'black_plastic_gloss'),
        plate(red, .0012, (hx + .0036, 0, 0), Y, Z, (), RED, .0003), cyl((hx + .003, ky, hz), (hx + .026, ky, hz), .0035, 'black_plastic', 12), box((hx + .025, ky, hz - .008), (.004, .007, .022), 'white_plastic', .001), smooth=45)
    # map pocket: soft, gathered by elastic at its mouth
    def pk(u, v):                                               # u front 0 .. rear 1, v bottom 0 .. top 1
        a, b, c, d = [Dp(*q) for q in (((292, 696), (556, 702), (292, 434), (566, 500)) if CARD > 1 else ((604, 700), (1076, 706), (684, 478), (1130, 486)))]; lo = [a[i] + (b[i] - a[i]) * u for i in (0, 1)]; hi = [c[i] + (d[i] - c[i]) * u + (-.006 * sin(pi * u) if i else 0) for i in (0, 1)]; y, z = [lo[i] + (hi[i] - lo[i]) * v for i in (0, 1)]
        e = min(u, 1 - u); belly = .027 * (max(0, sin(pi * u)) ** .55) * (.25 + .75 * sin(pi * min(1, v * .60 + .12))) * ss(0, .10, v); fold = 0
        for c0_, ph in ((.0, 0), (1.0, 1.3)):                   # folds run out from the two upper corners
            r = math.hypot((u - c0_) * 1.3, (1 - v)); an = math.atan2(1 - v, abs(u - c0_) * 1.3 + 1e-6); fold += .0098 * sin(an * 15 + ph + r * 2) * math.exp(-r * 1.6) * ss(.03, .16, r) * ss(0, .06, e)
        fold += .0016 * noise.noise(V((u * 9, v * 3 + u * 5, 2))) * ss(0, .08, e)
        return V((XD(z) - card_h(y, z) - .0016 - belly - fold * (1 if v < .82 else .35) - .0025 * ss(.80, .83, v) * ss(0, .05, e), y, z))
    if CARD:
        po = grid_mesh('po', [[pk(k / 56, j / 34) for k in range(57)] for j in range(35)], False, False, 'vinyl_dash'); mod(po, 'SOLIDIFY', thickness=.0014, offset=0); apply(po); thin(po, .5); T = bvh(po)
        hem = [pk(k / 60, .815) - X * .001 for k in range(61)]; hem2 = [pk(k / 60, .985) - X * .001 for k in range(61)]
        part('tr_door_pocket_l', po, stitches(hem, T, 'grey_plastic', pitch=.0055), stitches(hem2, T, 'grey_plastic', pitch=.0055), *[cyl(pk(u, .93) + X * .001, pk(u, .93) - X * .0022, .0042, 'black_plastic_gloss', 18, bevel=.001) for u in ((.045, .955) if CARD > 1 else (.965,))], smooth=70)
    # loudspeaker and its grille
    sy, sz = SPK; sx = XD(sz) - .0125 - .0045; R0 = .0690; o = V((sx, sy, sz)); rim = lathe([(0, .0745), (.0028, .0740), (.0040, .0725), (.0040, .0700), (.0030, .0685), (.0010, .0683)], o, -X, 72, 'black_plastic')
    pit = .0056; dome = lambda r: -.0030 - .0045 * (1 - (r / R0) ** 2); vs, fs, idx = [], [], {}                # open hexagon mesh, domed
    def vid(y, z):
        k = (round(y * 1e5), round(z * 1e5))
        if k not in idx: idx[k] = len(vs); vs.append(o + V((dome(math.hypot(y, z)), y, z)))
        return idx[k]
    n = int(R0 / pit) + 2
    for i in range(-n * 2, n * 2 + 1):
        for j in range(-n * 2, n * 2 + 1):
            cy_ = pit * (i + (j % 2) * .5); cz_ = pit * j * .866; s3_ = pit / math.sqrt(3)
            if math.hypot(cy_, cz_) > R0 - .0005: continue
            O_ = [vid(cy_ + s3_ * sin(TAU * k / 6), cz_ + s3_ * cos(TAU * k / 6)) for k in range(6)]; b = len(vs)
            for k in range(6): y, z = cy_ + pit * .40 * sin(TAU * k / 6), cz_ + pit * .40 * cos(TAU * k / 6); vs.append(o + V((dome(math.hypot(y, z)) + .0006, y, z)))
            fs += [(O_[k], O_[(k + 1) % 6], b + (k + 1) % 6, b + k) for k in range(6)]
    if CARD == 0:                                                # the grille is part of the corner panel
        lim = [(min(max(y, min(p[0] for p in DOOR_OUT)), max(p[0] for p in DOOR_OUT)), max(z, min(p[1] for p in DOOR_OUT))) for y, z in SPP]; pp = [(p.x, p.y) for p in resample([(a, b, 0) for a, b in lim], 150, True)]; c_ = (o.y, o.z)
        def on_card(y, z):                                      # inside the card's outline, a little in from its edge
            for _ in range(40):
                if sdf(DOOR_OUT, y, z) > .006: break
                y += (c_[0] - y) * .03; z += (c_[1] - z) * .03
            return y, z
        pp = [on_card(*p) for p in pp]; ro = []
        for k, up in ((1.0, .0004), (1.0, .0030), (.990, .0044), (.975, .0048)): ro.append([Dx(c_[0] + (y - c_[0]) * k, c_[1] + (z - c_[1]) * k, up) for y, z in pp])
        for t in (.25, .5, .75, 1.0):                           # from the panel's edge to the round opening
            r_ = []
            for y, z in pp:
                a = math.atan2(z - c_[1], y - c_[0]); y2, z2 = c_[0] + .0735 * cos(a), c_[1] + .0735 * sin(a); y1, z1 = c_[0] + (y - c_[0]) * .975, c_[1] + (z - c_[1]) * .975; r_.append(Dx(y1 + (y2 - y1) * t, z1 + (z2 - z1) * t, .0048))
            ro.append(r_)
        pn = grid_mesh('pn', ro, True, False, 'vinyl_dash'); mod(pn, 'SOLIDIFY', thickness=.0016, offset=-1); apply(pn)
        for v in pn.data.vertices: v.co = o + (v.co - o) / KS       # the whole piece is scaled round the grille's middle below
        rim = join([rim, pn], 'rim')
    part('tr_door_speaker_grille_l', rim, new('gm', vs, fs, 'black_plastic'), *[cyl(o + V((.0, .0720 * cos(a), .0720 * sin(a))), o + V((.012, .0720 * cos(a), .0720 * sin(a))), .003, 'black_plastic', 10) for a in (.6, 2.2, 3.8, 5.4)])
    b = V((XD(sz) + .0005, sy, sz)); fr = lathe([(-.0005, .0735), (.0020, .0735), (.0024, .0640), (.010, .0600), (.030, .0400), (.032, .0300), (.030, .0290), (.0285, .0390), (.0085, .0585), (.0010, .0625), (-.0005, .0630)], b, X, 48, 'steel_dark', closed=True); cut(fr, [cyl(b + V((.014, .052 * cos(a), .052 * sin(a))), b + V((.030, .046 * cos(a), .046 * sin(a))), .012, seg=14) for a in [TAU * k / 6 for k in range(6)]])
    sp = [fr, lathe([(-.0008, .0625), (.0010, .0615), (-.0018, .0585), (.0012, .0550), (.0030, .0540)], b, X, 56, 'rubber'), lathe([(.0025, .0545), (.012, .035), (.021, .0170), (.023, .0135)], b, X, 56, 'black_plastic'), lathe([(.023, .0138), (.0165, .0125), (.0125, .0080), (.0110, 0)], b, X, 32, 'black_plastic_gloss'), lathe([(.031, .0355), (.0315, .0365), (.036, .0365), (.0365, .0355)], b, X, 40, 'zinc'), lathe([(.0365, .0345), (.0500, .0345), (.0505, .0335), (.0505, 0)], b, X, 40, 'steel_dark'), cyl(b + X * .0505, b + X * .0535, .0300, 'zinc', 40, bevel=.001)]
    sp += [bolt(b + V((.0, .0690 * cos(a), .0690 * sin(a))) - X * .0005, -X, .004, .014, 'zinc') for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
    sp += [box(b + V((.030, 0, -.050)), (.012, .018, .012), 'white_plastic', .001), box(b + V((.030, 0, -.0575)), (.007, .012, .005), 'black_plastic', .0005)] + [box(b + V((.030, s * .0035, -.0605)), (.0006, .0022, .006), 'brass', 0) for s in (1, -1)]
    part('tr_door_speaker_l', *sp); about(PARTS['tr_door_speaker_l'], b, KS); about(PARTS['tr_door_speaker_grille_l'], o, KS)
    ks = [k for k in list(PARTS) if k.startswith('tr_door') and k.endswith('_l')]
    for k in ks: fit_door(PARTS[k])
    both([k[:-2] for k in ks])
if 'door' in DO and YEAR < 1999: door()
# ---------------------------------------------------------------- window switches on the console's slope
def switches():
    c = V((-.0125, 1.3795, .5085)); u = V((1, 0, 0)); v = V((0, .835, .550)).normalized(); w = u.cross(v); f = lambda a, b, d: c + u * a + v * b + w * d; M = Matrix((u, v, w)).transposed()      # flush in the slope of cabin's console
    sec = lambda a, b, r, d: [f(p, q, d) for p, q in round_poly([(-a, -b), (a, -b), (a, b), (-a, b)], r, 6)]
    part('tr_window_switch', loft([sec(.0310, .0250, .008, -.002), sec(.0310, .0250, .008, .0015), sec(.0295, .0235, .007, .0030)], 'black_plastic'), *[loft([[f(x + p, q, d) for p, q in round_poly([(-.0100, -.0195), (.0100, -.0195), (.0100, .0195), (-.0100, .0195)], .0045, 6)] for d in (.0020, .0032)], 'rubber') for x in (-.0160, .0160)], *[text(t, f(0, b, .0031), .0042, -u, -v, .0002) for t, b in (('DOWN', -.0050), ('UP', .0060))], *[new('ar', [f(p, q, .0033) for p, q in P], [(0, 1, 2)], 'label_white') for P in ([(-.0016, -.0085), (.0016, -.0085), (0, -.0113)], [(.0016, .0095), (-.0016, .0095), (0, .0123)])], box(f(0, 0, -.012), (.046, .036, .018), 'black_plastic', .002, rot=M), box(f(0, -.010, -.024), (.032, .012, .010), 'white_plastic', .001, rot=M), *[cyl(f(x, .012, -.0205), f(x, .012, -.0225), .003, 'brass', 10) for x in (-.012, 0, .012)], smooth=40)
    for nm, x in (('l', .0160), ('r', -.0160)):
        rows = []
        for k in range(15):
            t = -1 + 2 * k / 14; h = .0062 + .0042 * abs(t) ** 2 - .0052 * max(0, abs(t) - .86) / .14; a = .0087 * (1 - .28 * max(0, abs(t) - .75) / .25)
            rows.append([f(x + p, t * .0180, d + .0012) for p, d in ((-a, -.002), (-a, h - .0022), (-a + .0006, h - .0008), (-a + .002, h), (0, h - .0004), (a - .002, h), (a - .0006, h - .0008), (a, h - .0022), (a, -.002))])
        part('tr_window_rocker_' + nm, grid_mesh('rk', rows, True, True, 'black_plastic_gloss'), cyl(f(x - .0085, 0, .001), f(x + .0085, 0, .001), .0016, 'steel', 10), smooth=50)
if 'door' in DO and YEAR < 1999: switches()
# ---------------------------------------------------------------- seat belts
TWR = 1.800                                                                       # front face of the steel belt tower behind the door (shell)
RC = V((.6125, TWR + .039, .574)); GD = V((.606, 1.772, .862)); AN = V((.6250, 1.655, .262))      # spool, guide, floor end
def belt():
    r0 = .0285; up_ = [RC + V((0, -r0 * cos(a), r0 * sin(a))) for a in (-1.3, -.9, -.5)] + [V((.612, TWR + .002, RC.z + .004)), V((.611, TWR - .0085, RC.z + .036)), V((.609, TWR - .0100, .70)), V((.607, TWR - .0125, .800)), V((.6065, 1.7825, .836)), GD + V((0, .0068, .001)), GD + V((0, .0030, .0062)), GD + V((0, -.0030, .0062)), GD + V((0, -.0068, .001))]
    dn = [V((GD.x, 1.7575, .846)), V((.607, 1.7440, .824)), V((.608, 1.7385, .800)), V((.610, 1.7235, .68)), V((.622, 1.7125, .56)), V((.6365, 1.6800, .42)), AN + V((0, .004, .035)), AN + V((0, 0, .010))]
    P = smooth_path(up_ + dn, 7); side = lambda t, tan: X.lerp(V((0, 1, .15)), ss(.62, .97, t)); front = [i for i, p in enumerate(P) if i > 70 and p.y < GD.y - .004]
    wound = [lathe([(-.0238, .0125 + .0022 * k), (.0238, .0125 + .0022 * k), (.0238, .0136 + .0022 * k), (-.0238, .0136 + .0022 * k)], RC, X, 48, 'cloth_seat', closed=True) for k in range(7)]
    part('tr_belt_webbing_l', strap(P, .0475, side, .0012, 'cloth_seat'), *wound, smooth=60)
    # guide on top of the belt tower: a wire loop held by a faceted cap that turns on a post
    a_ = lambda a, b, z: V((GD.x + b, GD.y + a, z))                # a to the rear, b to the outside
    g = [tube(fillet_path([a_(.024, -.021, GD.z - .001), a_(.016, -.0335, GD.z), a_(0, -.0335, GD.z), a_(0, .0335, GD.z), a_(.016, .0335, GD.z), a_(.024, .021, GD.z - .001)], .0085, 6), .0048, 'black_plastic_gloss', 14)]
    g += [cyl(a_(.058, 0, .8215), a_(.058, 0, .852), .0105, 'black_plastic', 24), bolt(a_(.058, 0, .8205), -Z, .012, .010), lathe([(0, .0105), (0, .0165), (.0025, .0165), (.0040, .0125), (.0040, .0105)], a_(.058, 0, .8265), Z, 28, 'black_plastic')]
    part('tr_belt_guide_l', *g)
    cap = [(.010, -.0215), (.010, .0215), (.0165, .0275), (.034, .0285), (.072, .0165), (.077, .0110), (.077, -.0110), (.072, -.0165), (.034, -.0285), (.0165, -.0275)]
    part('tr_belt_cover_l', bevel(loft([[a_(.040 + (a - .040) * k, b * k, z) for a, b in cap] for k, z in ((.80, .8480), (.96, .8490), (1.0, .8530), (1.0, .8655), (.93, .8720), (.72, .8775))], 'black_plastic'), .0014, 2), smooth=32)
    # retractor frame
    fr = [box(RC + V((0, .0385, -.004)), (.066, .0025, .094), 'zinc_yellow', .0008), box(RC + V((0, .0385, .062)), (.040, .0025, .036), 'zinc_yellow', .0008)]
    for s in (1, -1): fr.append(plate(round_poly([(-.036, -.040), (.038, -.050), (.038, .042), (.010, .044), (-.036, .024)], .010), .0025, RC + X * s * .0325, Y, Z, [(0, 0, .0105)], 'zinc_yellow', .0006))
    fr += [cyl(RC + V((-.034, .030, .034)), RC + V((.034, .030, .034)), .0035, 'zinc', 16)]
    part('tr_belt_retractor_frame_l', *fr); part('tr_belt_retractor_bolt_l', bolt(RC + V((0, .037, .068)), -Y, .011, .012), cyl(RC + V((0, .0395, .068)), RC + V((0, .044, .068)), .009, 'steel', 20))
    part('tr_belt_spool_l', cyl(RC + X * -.041, RC + X * .046, .0070, 'zinc', 24, bevel=.001), cyl(RC + X * -.0290, RC + X * .0290, .0122, 'black_plastic', 32, bevel=.0006), *[cyl(RC + X * s * .0268, RC + X * s * .0290, .0315, 'black_plastic', 48, bevel=.0005) for s in (1, -1)])
    def ratchet(n, r1, r2): return [(r * cos(TAU * (k + f) / n), r * sin(TAU * (k + f) / n)) for k in range(n) for f, r in ((0, r2), (.12, r2), (.9, r1))]
    part('tr_belt_ratchet_l', *[plate(ratchet(26, .0285, .0330), .0022, RC + X * s * .0305, Y, Z, [(0, 0, .0068)], 'zinc', .0003) for s in (1, -1)])
    paw = round_poly([(.028, -.034), (.014, -.0345), (.004, -.0375), (.004, -.041), (.018, -.043), (.031, -.041)], .002)
    part('tr_belt_pawl_l', *[plate(paw, .0030, RC + X * s * .0305, Y, Z, [(.0265, -.0378, .0022)], 'steel', .0004) for s in (1, -1)], cyl(RC + V((-.040, .0265, -.0378)), RC + V((.036, .0265, -.0378)), .0022, 'steel', 14), box(RC + V((0, .024, -.0405)), (.058, .007, .002), 'steel', .0005))
    # sensor side: cup, pendulum, feeler lever, toothed lock wheel
    pn = RC + V((-.0435, .002, -.040))
    part('tr_belt_pendulum_l', lathe([(.0165, .0010), (.0165, .0062), (.0150, .0066), (.0138, .0034), (.0030, .0018), (.0010, .0070), (-.0080, .0085), (-.0125, .0070), (-.0128, 0)], pn, Z, 28, 'steel'))
    part('tr_belt_sensor_lever_l', box(pn + V((0, .001, .0192)), (.010, .026, .0018), 'white_plastic', .0005), cyl(pn + V((-.006, .0145, .0195)), pn + V((.006, .0145, .0195)), .0022, 'white_plastic', 14), box(pn + V((.0015, -.0105, .0232)), (.004, .0022, .0085), 'white_plastic', .0004), lathe([(.018, .0035), (.0185, .0060), (.0195, .0060), (.0200, .001)], pn, Z, 20, 'white_plastic'))
    part('tr_belt_sensor_cage_l', ring(pn + Z * .0125, Z, .0125, .0072, .0025, 'black_plastic', 28), box(pn + V((.0085, 0, .001)), (.0022, .030, .036), 'black_plastic', .0006), box(pn + V((.001, .0135, .006)), (.014, .0022, .024), 'black_plastic', .0006), box(pn + V((.001, -.0135, .004)), (.014, .0022, .018), 'black_plastic', .0006), cyl(pn + V((-.0065, .0145, .0195)), pn + V((.0085, .0145, .0195)), .0011, 'steel', 10))
    part('tr_belt_lock_wheel_l', plate(ratchet(36, .0205, .0232), .0024, RC + X * -.0400, Y, Z, [(0, 0, .0068)], 'white_plastic', .0003), box(RC + V((-.0418, .004, .006)), (.0018, .020, .006), 'steel', .0005), spring(RC + V((-.0422, -.012, -.002)), RC + V((-.0422, .001, -.008)), .0016, .0004, 9, 'steel', 6))
    part('tr_belt_sensor_cover_l', lathe([(-.0005, .0400), (-.016, .0395), (-.0185, .0370), (-.0190, 0)], RC + X * -.0345, X, 48, 'black_plastic'), box(pn + V((-.0035, 0, -.0005)), (.0225, .036, .036), 'black_plastic', .004))
    sp = []
    for k in range(9 * 36 + 1): a = TAU * k / 36; r = .0085 + .0235 * k / (9 * 36); sp.append(RC + V((.0425, r * cos(a), r * sin(a))))
    part('tr_belt_rewind_spring_l', strap(sp, .0070, X, .00045, 'steel_dark'), cyl(RC + X * .0385, RC + X * .0465, .0082, 'black_plastic', 20, bevel=.0005))
    part('tr_belt_spring_cover_l', lathe([(.0345, .0385), (.0480, .0380), (.0505, .0355), (.0510, .0120), (.0500, .0105), (.0500, 0)], RC, X, 56, 'black_plastic'), *[cyl(RC + V((.034, .0375 * cos(a), .0375 * sin(a))), RC + V((.042, .0375 * cos(a), .0375 * sin(a))), .0042, 'black_plastic', 14, bevel=.0006) for a in (.6, 2.6, 4.6)])
    for k in [k for k in PARTS if k.startswith('tr_belt') and k[8:-2] not in ('webbing', 'guide', 'cover')]:      # the works are packed tightly in the tower
        for v in PARTS[k].data.vertices:
            d = v.co - RC; a = abs(d.x); d.x = math.copysign(a if a < .032 else .032 + (a - .032) * .50, d.x); v.co = RC + V((d.x, d.y * .81, d.z * .93))
    # tongue hanging on the belt, stop button, sleeve, lower end
    i = min(front, key=lambda k: abs(P[k].z - .690)); tp = P[i]; t = (P[i + 1] - P[i]).normalized(); n = X.cross(t).normalized(); M = lambda a, b, d: tp + X * a + t * b + n * d
    ol = round_poly([(-.030, -.016), (.030, -.016), (.030, .012), (.0125, .020), (.0125, .052), (-.0125, .052), (-.0125, .020), (-.030, .012)], [.006, .006, .008, .004, .004, .004, .004, .008])
    part('tr_belt_tongue_l', plate([(a, b) for a, b in ol], .0028, M(0, .006, .004), X, t, [round_poly([(-.0255, -.0075), (.0255, -.0075), (.0255, -.0035), (-.0255, -.0035)], .0018), round_poly([(-.0070, .030), (.0070, .030), (.0070, .042), (-.0070, .042)], .002)], 'chrome', .0006),
        *[loft([[M(a * s, b * s, .004 + d) for a, b in round_poly([(-.0335, -.014), (.0335, -.014), (.0335, .004), (.028, .017), (-.028, .017), (-.0335, .004)], .005)] for d, s in ((dd * .0016, 1), (dd * .0045, .985), (dd * .0062, .93), (dd * .0066, .82))], 'black_plastic') for dd in (1, -1)], smooth=40)
    j = min(front, key=lambda k: abs(P[k].z - .60)); part('tr_belt_stop_l', lathe([(-.0035, 0), (-.0033, .0055), (-.0012, .0065), (.0012, .0065), (.0033, .0055), (.0035, 0)], P[j], X.cross((P[j + 1] - P[j]).normalized()), 24, 'black_plastic'))
    si = [k for k in front if P[k].z < .47]; part('tr_belt_sleeve_l', strap([P[k] for k in si], .054, lambda t_, tan: side(si[round(t_ * (len(si) - 1))] / (len(P) - 1), tan), .0042, 'carpet'), smooth=60)
    ap = plate(round_poly([(-.017, -.030), (.017, -.030), (.026, .012), (.026, .022), (-.026, .022), (-.026, .012)], [.014, .014, .006, .004, .004, .006]), .0028, AN - Z * .004, Y, Z, [(0, -.015, .0058), round_poly([(-.0225, .010), (.0225, .010), (.0225, .0145), (-.0225, .0145)], .002)], 'zinc', .0006)
    part('tr_belt_anchor_l', ap, bolt(AN + V((-.0014, 0, -.019)), -X, .011, .022))
    # buckle beside the tunnel: stalk, housing, latch, button, switch in the driver's one
    B0 = V((.1860, BULKHEAD[0][0] - .043, FLOOR_Z + .013)); ax = V((-.010, -.085, .205)).normalized(); wy = ax.cross(X).normalized(); wy = -wy if wy.y < 0 else wy; q = lambda a, b, d: B0 + ax * a + wy * b + X * d; M3 = Matrix((X, wy, ax)).transposed()
    st = [plate(round_poly([(-.014, -.016), (.014, -.016), (.013, .030), (-.013, .030)], [.013, .013, .004, .004]), .0032, q(.004, 0, 0), wy, ax, [(0, 0, .0056)], 'zinc', .0008), bolt(q(.004, 0, .0016), X, .011, .024)]
    st += [tube([q(a, 0, .0005) for a in (.024, .06, .10, .128)], .0052, 'black_plastic', 14), lathe([(.018, .0078), (.034, .0085), (.040, .0062)], B0, ax, 16, 'steel')]
    part('tr_buckle_stalk_l', *st)
    H = lambda a, s, m='black_plastic': [q(a, .0185 * s * y, .0115 * s * x) for x, y in oval(0, 0, 1, 1, 32, 5)]
    part('tr_buckle_housing_l', loft([H(.112, .62), H(.116, .84), H(.126, .96), H(.160, 1), H(.186, 1), H(.190, .985), H(.1905, .93), H(.1905, .80), H(.176, .80)], 'black_plastic'), box(q(.150, 0, .0117), (.0012, .022, .036), 'black_plastic', .0005, rot=M3))
    part('tr_buckle_button_l', loft([[q(a, .0055 + .0082 * y, .0080 * x) for x, y in oval(0, 0, 1, 1, 24, 5)] for a in (.172, .1908, .1918)], RED), box(q(.1916, .0055, 0), (.0022, .0095, .0010), 'label_white', .0002, rot=M3))
    part('tr_buckle_latch_l', *[box(q(.148, 0, d), (.0020, .026, .060), 'zinc', .0008, rot=M3) for d in (-.0045, .0045)], box(q(.120, 0, 0), (.011, .020, .006), 'zinc', .0008, rot=M3), box(q(.158, -.002, .0010), (.0022, .012, .022), 'steel', .0006, rot=M3 @ Matrix.Rotation(.18, 3, 'Y')), box(q(.1665, -.002, -.0010), (.0070, .010, .0028), 'steel', .0006, rot=M3), cyl(q(.146, -.011, .0015), q(.146, .009, .0015), .0016, 'steel', 12), spring(q(.126, .006, 0), q(.170, .006, 0), .0028, .0006, 12, 'steel', 6))
    both([k[:-2] for k in list(PARTS) if k.startswith(('tr_belt', 'tr_buckle')) and k.endswith('_l')])
    part('tr_buckle_switch_l', box(q(.140, .0125, .0), (.0085, .0050, .014), 'white_plastic', .0006, rot=M3), box(q(.1495, .0125, 0), (.0008, .0035, .008), 'copper', .0001, rot=M3), *[tube(smooth_path([q(.133, .0125, s), q(.112, .009, s * 1.4), q(.07, .0062, s * 1.2), q(.02, .010, s * 1.2), B0 + V((.012, -.02, 0)) + Y * s * 1.2]), .0009, m, 6) for s, m in ((-.0018, 'wire_L/W'), (.0018, 'wire_B'))])
if 'belt' in DO and YEAR < 1999: belt()
# ---------------------------------------------------------------- carpets and hard trim in the cabin
FL = FLOOR_Z + .0045; (BY0, BZ0), (BY1, BZ1) = BULKHEAD; SHF = .655      # rear shelf over the tank, from Mazda's side elevation
def tw(y): return curve([(.40, .252), (.60, .238), (.72, .222), (.90, .200), (1.15, .165), (1.4, .152), (1.7, .148)])(y)       # half width of the tunnel, covered
def cut_box(o, xs, ys, zs):            # opening with straight edges
    bm = bmesh.new(); bm.from_mesh(o.data)
    for ax, (a, b) in enumerate((xs, ys)):
        for w in (a, b):
            n = V((0, 0, 0)); n[ax] = 1; q = V((0, 0, 0)); q[ax] = w; near = [f for f in bm.faces if xs[0] - .05 < f.calc_center_median().x < xs[1] + .05 and ys[0] - .05 < f.calc_center_median().y < ys[1] + .05 and zs[0] < f.calc_center_median().z < zs[1]]
            bmesh.ops.bisect_plane(bm, geom=list({e for f in near for e in (f, *f.edges, *f.verts)}), plane_co=q, plane_no=n)
    ins = lambda c: xs[0] < c.x < xs[1] and ys[0] < c.y < ys[1] and zs[0] < c.z < zs[1]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if ins(f.calc_center_median())], context='FACES')
    rim = [e for e in bm.edges if e.is_boundary and all(xs[0] - .001 < v.co.x < xs[1] + .001 and ys[0] - .001 < v.co.y < ys[1] + .001 for v in e.verts)]
    if rim: bmesh.ops.bridge_loops(bm, edges=rim)
    bm.to_mesh(o.data); bm.free(); return o
FOOT_L = [(1.003, .1110), (1.02, .1098), (1.04, .1039), (1.06, .0971), (1.08, .0908), (1.10, .0843), (1.12, .0776), (1.14, .0703), (1.16, .0631), (1.18, .0563), (1.20, .0503), (1.22, .0459), (1.24, .0420), (1.26, .0383), (1.28, .0344), (1.30, .0331), (1.32, .0331), (1.34, .0369), (1.36, .0500), (1.38, .0625), (1.40, .0706), (1.42, .0740), (1.44, .0750), (1.74, .0744), (1.76, .0731), (1.78, .0511), (1.788, .030)]
if YEAR > 2000: FOOT_L = [q for q in FOOT_L if q[0] < 1.21] + [(1.22, .0459), (1.24, .0452), (1.26, .0465), (1.28, .0501), (1.30, .0550), (1.32, .0598), (1.34, .0640), (1.36, .0672), (1.38, .0696), (1.40, .0715), (1.42, .0730)] + [q for q in FOOT_L if q[0] > 1.43]      # the console with the sliding lid
FOOT_R = [(1.003, .1120), (1.02, .1113), (1.04, .1079), (1.06, .1041), (1.08, .0996), (1.10, .0957), (1.12, .0923), (1.14, .0891), (1.16, .0861), (1.18, .0836), (1.20, .0818), (1.22, .0805), (1.26, .0795), (1.40, .0791), (1.60, .0782), (1.74, .0769), (1.76, .0755), (1.78, .0529), (1.788, .030)]
def console_cut():                     # 1999-2005: outline of the console's foot, measured on the console itself; narrower on the left beside the levers; the carpet ends 2 mm inside it
    return plate([(x - .002, y) for y, x in FOOT_L] + [(.002 - x, y) for y, x in FOOT_R[::-1]], .140, (0, 0, .490), X, Y, [], 'carpet', 0)
def console_edge():                    # where the console and the centre panel stand on the tunnel: (y, side) -> x, front end, rear end
    T = metal('ca_console', 'ca_centre_panel', 'ca_centre_side')
    def e(y, s): return next((x * .001 for x in range(180, 4, -1) if T.ray_cast(V((s * x * .001, y, .470)), Z, .075)[0]), 0) if T else 0
    R_ = curve([(1.00, .1100), (1.07, .0965), (1.167, .0795), (1.25, .0735), (1.36, .0735), (1.45, .072), (1.75, .075), (1.80, .075)]); L_ = curve([(1.00, .109), (1.06, .103), (1.12, .0925), (1.160, .0855), (1.183, .055), (1.226, .0435), (1.335, .042), (1.356, .057), (1.38, .0635), (1.44, .0685), (1.75, .071), (1.80, .071)])      # foot of the console, measured by the cabin's builder on four photos
    if YEAR > 1998: return None, 9, 9  # laid through and cut out along the foot, see console_cut
    on = [k * .002 for k in range(360, 500) if e(k * .002, 1) and e(k * .002, -1)]
    return (lambda y, s_: (L_ if s_ > 0 else R_)(y) if y >= 1.0 else max(e(y, s_), .109)), (min(on) if on else .86), 1.796
BOXES = ('el_ecu_cover', 'el_ecu_case', 'el_ecu_bracket', 'el_ecu_lid', 'el_ecu_board', 'el_our_case', 'br_abs_ecu', 'el_branch_f2')
def over_boxes(o, gap=.0100):
    """Until 1993 the engine computer, in 1994-95 that of the brakes, lies on the toe board in front of the passenger: lift the carpet over them, square to the board, as a tent of heights."""
    T = metal(*BOXES)
    if not T: return
    N = V((0, .604, .797)); A = V((0, .797, -.604)); h = lambda p: p.dot(N); xin = -.232 if YEAR > 1993 else -.256; zone = lambda p: ss(.74, .69, p.y) * ss(.50, .46, p.z) if p.x < -.13 else 0
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); L = [v for v in bm.verts if zone(v.co) > 0]; H = {}
    for v in L:                        # the tunnel's foot takes the height of the box beside it
        q = V((min(v.co.x, xin), v.co.y, v.co.z)); t = -9
        for a in (-.009, 0, .009):
            for b in (-.009, 0, .009): p = q + V((min(a, xin - q.x), 0, 0)) + A * b; g = T.ray_cast(p + N * .30, -N, .60)[0]; t = max(t, h(g) + gap) if g else t
        H[v.index] = t
    nb = {v.index: [e.other_vert(v).index for e in v.link_edges if e.other_vert(v).index in H] for v in L}; H = {i: max([H[i]] + [H[j] for j in nb[i]]) for i in H}
    h0 = {v.index: h(v.co) for v in L}; F = {i: max(h0[i], H[i]) for i in H}; G = dict(F)
    for _ in range(5): G = {i: max(F[i], .5 * G[i] + .5 * sum(G[j] for j in nb[i]) / len(nb[i])) if nb[i] and any(F[j] > h0[j] for j in nb[i] + [i]) else F[i] for i in G}
    for v in L: v.co += N * (G[v.index] - h0[v.index]) * zone(v.co)
    bm.to_mesh(o.data); bm.free()
def rug(rows, thick, name='rug', holes=None, material='carpet', bump=.0012, seed=0, on=None, snap=None):
    """Thick soft carpet through a grid; holes: test(point) -> leave the face out."""
    o = grid_mesh(name, rows, False, False, material); bm = bmesh.new(); bm.from_mesh(o.data)
    if on: bm.free(); lay(o, *on); bm = bmesh.new(); bm.from_mesh(o.data)
    if on:                             # corner behind the inner seat bracket: the tunnel's side was pushed out, the bracket's top not; calm the sheet there and lift it back over the bracket
        B_ = metal('sh_seat_bracket_in', 'sh_tunnel', 'sh_floor'); w_ = lambda p: ss(.138, .150, abs(p.x)) * ss(.245, .215, abs(p.x)) * ss(1.515, 1.545, p.y) * ss(1.640, 1.612, p.y) * ss(.345, .310, p.z)
        L_ = [(v, w_(v.co)) for v in bm.verts if w_(v.co) > 0]
        for _ in range(40 if L_ else 0):
            new = [(v, v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), V((0, 0, 0))) / len(v.link_edges), .6 * k)) for v, k in L_]
            for v, q in new: v.co = q
            for v, k in L_:
                h = B_.ray_cast(V((v.co.x, v.co.y, .40)), -Z, .25)[0] if B_ else None
                if h and v.co.z < h.z + .0052 * k: v.co.z = h.z + .0052 * k
    if on and YEAR < 1996: bm.free(); over_boxes(o); bm = bmesh.new(); bm.from_mesh(o.data)
    if snap:
        bm.verts.ensure_lookup_table()
        for i, v in enumerate(bm.verts): snap(i % len(rows[0]), v.co)
        bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.y < .56], dist=.0012); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    if holes: bmesh.ops.delete(bm, geom=[f for f in bm.faces if holes(f.calc_center_median())], context='FACES')
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * bump * (noise.noise(v.co * 14 + V((seed, 0, 0))) + .5 * noise.noise(v.co * 37))
    bm.to_mesh(o.data); bm.free(); mod(o, 'SOLIDIFY', thickness=thick, offset=0); apply(o); return o
def carpet():
    # one moulded piece: footwells, tunnel, rear wall
    way = fillet_path([(0, .4125, .560), (0, .4125, .400), (0, .434, .347), (0, .474, .304), (0, .535, .258), (0, .592, FL + .003), (0, .640, FL), (0, BY0 - .010, FL), (0, BY1 - .012, .5600)], .055, 7); way = resample(way, 118); rows = []
    XE, YC0, YC1 = console_edge(); TN = metal('sh_tunnel')
    ST = metal('sh_seat_member', 'sh_seat_bracket_in', 'sh_seat_bracket_out')
    def seat_top(x, y):                 # height of the carpet where it lies tight on the seat's cross member and brackets, 0 elsewhere
        if not ST or abs(x) < .155 or not (1.05 < y < 1.60): return 0
        return max([h.z + .0046 for h in (ST.ray_cast(V((x + a, y + b_, .40)), -Z)[0] for a in (-.005, 0, .005) for b_ in (-.009, 0, .009)) if h and h.z > .215], default=0)
    def roof(y): h = TN.ray_cast(V((-.085, y, .60)), -Z)[0] if TN else None; return h.z if h else .4833      # top of the tunnel's sheet
    for yc in (YC0, YC1):              # a row of the grid on either side of the console's ends
        if 0 < yc < 3:
            i = min(range(len(way)), key=lambda i: abs(way[i].y - yc)); q = way[i]; way[i:i + 1] = [V((0, yc - .0015, q.z)), V((0, yc + .0015, q.z))]
    KF, DF_, RF = ([(.566, FL), (.588, FL + .010), (.599, .245), (.6045, .270), (.6065, .305)], [(.575, FL), (.603, FL + .008), (.624, .240), (.6325, .285), (.6470, .3215)], [(.585, FL), (.608, FL + .006), (.627, .240), (.6335, .285), (.6470, .3215)])      # edge at the front side trim, below the sill plate, beside the recliner
    edge_on = lambda y: ss(.48, .50, y) * ss(1.64, 1.61, y)
    ia = min(range(len(way)), key=lambda i: abs(way[i].y - 1.622) + (way[i].z > FL + .02)); ib = len(way) - 1; box_ = resample([way[ia], V((0, 1.634, FL + .002)), V((0, 1.643, .240)), V((0, 1.677, .333)), V((0, 1.737, .496)), V((0, 1.750, .508)), V((0, way[ib].y - .025, way[ib].z))], ib - ia + 1)      # way of the carpet over the control units behind the right seat
    for ip, p in enumerate(way):
        y, z0 = p.y, p.z; t = tw(y); c0, c1 = SEAT_BOLTS[0][1] - .050, SEAT_BOLTS[0][1] + .065; b = .0425 * ss(c0 - .018, c0, y) * ss(c1 + .016, c1, y) if z0 < FL + .02 and not ST else 0
        zr = (roof(min(y, 1.74)) + .0092 - .40) / .0925; lv = ss(1.150, 1.178, y) * ss(1.325, 1.300, y)      # lv: beside the hand brake lever the carpet stands off the tunnel
        half = [(x, .40 + (z - .40) * zr) for x, z in ((0, .4925), (.05, .4925), (.10, .488), (.125, .474), (.138, .450))] + [(.1435 + (t - .148) * .35, .40), (t - (t - .148) * .35, .30), (t + .002, .245), (t + .010, FL + .010), (t + .030, FL + .001), (.30, FL), (.40, FL), (.50, FL)]
        kd, kr, k0 = ss(.700, .738, y), ss(1.44, 1.47, y), edge_on(y); mixp = lambda a, b_, k: (a[0] + (b_[0] - a[0]) * k, a[1] + (b_[1] - a[1]) * k)
        for o_, a, b_, c in zip([(.590, FL), (.622, FL + .002), (.6335, FL + .012), (.6365, FL + .035), (.6375, .300)], KF, DF_, RF): half.append(mixp(o_, mixp(mixp(a, b_, kd), c, kr), k0))
        def side_(s):
            xe = max(.0008, XE(y, s) + .002 if XE and YC0 < y < YC1 and z0 < .492 else 0); ze = float(np.interp(xe, [q[0] for q in half[:6]], [q[1] for q in half[:6]])); pts = [(xe, ze)] + [q for q in half if q[0] > xe + .008]
            P = [V((x + (.0150 * lv * ss(.118, .136, x) * ss(.24, .215, x) if s > 0 else 0) + .012 * ss(1.64, 1.70, y) * ss(.09, .12, x) * ss(.26, .18, x), y - .0165 * ss(1.735, 1.785, y) * ss(.180, .160, x), max(z, z0) + .0120 * ss(1.735, 1.785, y) * ss(.180, .160, x) + .010 * math.exp(-((y - .693) / .028) ** 2) * ss(t + .015, t + .04, x) + (b * ss(t + .015, t + .05, x) * (ss(.640, .628, x) if k0 < .5 else ss(.590, .560, x)) if z < .27 else 0))) for x, z in pts]; R_ = [V((s * q.x, q.y, max(q.z, seat_top(s * q.x, q.y)))) for q in resample(smooth_path(P, 4), 62)]
            if 1.05 < y < 1.60:            # brackets and cross member climb the tunnel's wall: towards the tunnel the carpet may only rise, else it folds under itself
                far = [i for i, q in enumerate(R_) if abs(q.x) < .255]; up = False
                for i in far[-2::-1]:
                    if R_[i].z < R_[i + 1].z + .0003 and abs(R_[i].x) > .135: R_[i].z = R_[i + 1].z + .0003; up = True
                if up: n_ = len(far); R_[:n_] = resample(R_[:n_], n_)
            if s < 0 and ia < ip < ib and 1993 < YEAR < 1999:
                for q in R_: k = ss(-.160, -.186, q.x); q.y += (box_[ip - ia].y - y) * k; q.z += (box_[ip - ia].z - max(z0, FL)) * k
            return R_
        rows.append(side_(-1)[::-1] + side_(1))
    FLOORS = ('sh_dash_lower', 'sh_dash_pad', 'sh_tunnel', 'sh_floor', 'sh_seat_member', 'sh_seat_bracket_in', 'sh_seat_bracket_out', 'sh_bulkhead', 'sh_shelf_cover', 'sh_cross_member_3', 'sh_park_cable_bracket', 'sh_tunnel_gusset', 'sh_cowl_side', 'sh_sill_inner', 'sh_torque_box', 'ex_line_supply', 'ex_line_return', 'ex_line_evap', 'el_ecu_case', 'el_ecu_bracket', 'el_our_case', 'el_ecu_lid', 'el_ecu_board', 'el_loom_rear', 'el_loom_bat', 'el_clips_rear', 'el_loom_f2')
    if YEAR < 1994: FLOORS = tuple(n for n in FLOORS if n not in BOXES)
    def cabin(p, n):                   # from which side the carpet is seen
        q = V((math.copysign(.42, p.x) if abs(p.x) > .10 else 0, 1.1, .7)) - p; return p + n * (.075 if p.y < 1.6 else .115) * (1 if n.dot(q) > 0 else -1)
    feet = [(sx * a, b) for a, b, _ in SEAT_BOLTS for sx in (1, -1)]
    hole = lambda c: (-.230 < c.x < .130 and c.y < .712 and c.z > .488) or (abs(c.x) < .206 and c.y < .520 and c.z > .425) or (abs(c.x) < .040 and YC0 < c.y < YC1 and .44 < c.z < .497) or (abs(c.x) > .548 and c.z > .500) or (YEAR < 1999 and abs(c.x) < .098 and .832 < c.y < .876 and c.z > .462) or (c.y < .56 and c.z > wave(c.x) and (c.x > .225 or c.y < .518 and c.x > .15)) or (math.hypot(abs(c.x) - .181, c.y - BY0 + .050) < .018 and c.z < .25)
    wave = lambda x: .452 + .010 * sin(x * 34) + .006 * sin(x * 71 + 1)      # cut edge of the carpet on the toe board
    def butt(i, c):                    # the inner edges end at the foot of the console
        if c.y < .50 and c.x > .20 and abs(c.z - wave(c.x)) < .0095: c.z = wave(c.x)
        if TN and c.y < .575 and .10 < abs(c.x) < .33 and c.z < .500:                     # in the corner between toe board and tunnel no carpet inside the tunnel's wall
            q = math.copysign(1, c.x); h = TN.ray_cast(V((q * .36, c.y, c.z)), V((-q, 0, 0)), .30)[0]
            if h and abs(c.x) < abs(h.x) + .0092: c.x = h.x + q * .0092
        s = {61: -1, 62: 1}.get(i)
        if s and YC0 < c.y < YC1 and c.z < .500: c.x = s * (XE(c.y, s) + .0008)
    rear_mat = lambda c: YEAR > 1998 and c.z > FL + .028 and c.y > BY0 + (c.z - BZ0) * (BY1 - BY0) / (BZ1 - BZ0) - .034      # 1999-2005: the rear wall has a mat of its own, open over the tunnel
    rug_ = lambda no: rug(rows, .0056, snap=butt, holes=lambda c: hole(c) or no(c), on=(FLOORS, cabin, .0092, .055, 6, 2, lambda p: (0 if seat_top(p.x, p.y) else 1) * (1 - edge_on(p.y) * ss(.545, .570, abs(p.x))) * (1 - ss(1.140, 1.175, p.y) * ss(1.330, 1.300, p.y) * ss(.095, .110, p.x) * ss(.30, .27, p.x) * ss(.225, .245, p.z)) * (1 - ss(1.605, 1.625, p.y) * ss(-.150, -.175, p.x) * (1993 < YEAR < 1999)) * (1 - ss(1.66, 1.70, p.y) * ss(.180, .160, abs(p.x))) * (1 - ss(.525, .495, p.y) * ss(.32, .28, abs(p.x)) * ss(.30, .33, p.z))))
    part('tr_carpet_main', rug_(rear_mat), smooth=60)
    if YEAR < 1999: [past_loom(PARTS['tr_carpet_main'], n_, s_) for n_, s_ in (('el_loom_rear', 1), ('el_loom_f2', -1))]
    for _ in range(2): over_wires(PARTS['tr_carpet_main'])
    if YEAR < 1996:
        for v in PARTS['tr_carpet_main'].data.vertices:      # the outer edge over the computers' boards stays inside the torque box
            if v.co.y < .56 and v.co.z > .26: v.co.x = max(-.6340, min(.6340, v.co.x))
            if YEAR < 1994 and v.co.z > .36: v.co.z += .0250 * ss(.058, .020, math.hypot(v.co.x + .4795, max(0, abs(v.co.y - .4215) - .012)))      # low hump over a clip of the harness of 1992-93; the four years share one trim
    if YEAR > 1998:
        for v in PARTS['tr_carpet_main'].data.vertices:      # soft hump over the plug of the hand brake's switch beside the lever
            if v.co.z > .42: v.co.z += .0140 * ss(.042, .012, math.hypot(v.co.x - .110, v.co.y - 1.175))
        cut(PARTS['tr_carpet_main'], console_cut()); part('tr_carpet_rear', cut(rug_(lambda c: not rear_mat(c)), console_cut()), smooth=60)
    cut_box(PARTS['tr_carpet_main'], *(((.1125, .1530), (1.186, 1.296)) if YEAR < 1999 else ((.1150, .1508), (1.202, 1.319))), (.425, .60))      # slot for the hand brake lever
    for a, b in feet: cut_box(PARTS['tr_carpet_main'], (a - .0190, a + .0190), (b - .0190, b + .0190), (.19, .32))      # round the seat bolts
    # brace bar: grained foam over the steel tube, bent forward at both ends into plastic covers that run to the belt towers
    E0, E1 = V((.500, 1.940, .795)), V((.590, 1.865, .8180)); ua = (E1 - E0).normalized(); sm = E0.lerp(E1, .30); sw = X.cross(ua)
    def barsec(p, t, a, b, sq, n=28):                           # rounded box across the direction t
        w_ = Z.cross(t).normalized(); h_ = t.cross(w_); return [p + w_ * (a * math.copysign(abs(cos(TAU * k / n)) ** (2 / sq), cos(TAU * k / n))) + h_ * (b * math.copysign(abs(sin(TAU * k / n)) ** (2 / sq), sin(TAU * k / n))) for k in range(n)]
    half = fillet_path([V((0, E0.y, E0.z)), E0, sm], .050, 12); half = resample(half, 44); full = [V((-p.x, p.y, p.z)) for p in half[::-1]] + half[1:]; rows = []
    for i, p in enumerate(full):
        t = (full[min(len(full) - 1, i + 1)] - full[max(0, i - 1)]).normalized(); e = min(i, len(full) - 1 - i) / 14; k = ss(1, 0, e); g_ = .93 if i in (0, len(full) - 1) else 1
        rows.append(barsec(p, t, (.0215 + .0035 * k) * g_, (.0215 - .0045 * k) * g_, 2.0 + 2.4 * k))
    if 1993 < YEAR < 1999: part('tr_brace_pad', grid_mesh('bp', rows, True, True, 'vinyl_dash'), *[tube([V((s_ * x, E0.y - .0125, E0.z - .0176)) for x in (0, .2, .455)], .0006, 'vinyl_dash', 5) for s_ in (1, -1)], smooth=60)
    ar = [barsec(sm.lerp(E1 + ua * .012 + Z * .002, k), ua, .0262 * g_, .0172 * g_, 6.5, 40) for k, g_ in ((.004, .96), (.012, 1), (.25, 1.0), (.5, 1.0), (.75, 1.0), (.965, .99), (1.0, .90))]; ao = grid_mesh('ar', ar, True, True, 'black_plastic'); sew(ao, [], None, ['black_plastic'], fine=.02, wrinkle=0)
    if 1993 < YEAR < 1999: part('tr_brace_arm_l', ao, screw(sm.lerp(E1, .6) - Z * .0168, -Z, .0045, 'steel_dark', .012), smooth=40)
    # side cover: closes the space between belt tower and shelf; its long sloping edge is rolled over
    yt = [(1.792, .828), (1.875, .820), (1.900, .800), (1.930, .7745), (1.958, .7660), (2.158, .6900)]; yb = [(1.792, .600), (1.846, .640), (1.870, .662), (2.050, .676), (2.095, .690), (2.158, .686)]
    wx = lambda y: float(np.interp(y, [1.792, 1.850, 1.905, 2.158], [.5535, .5530, .5190, .5125])); rows = []
    for i in range(33):
        y = 1.792 + (2.158 - 1.792) * i / 32; zt, zb = float(np.interp(y, *zip(*yt))), float(np.interp(y, *zip(*yb))) - .010; x = wx(y); ro = .009 * ss(1.86, 1.95, y); q = [V((x, y, zb + (zt - ro - zb) * k / 10)) for k in range(11)]
        rows.append(q + [V((x + ro * (1 - cos(a)), y + ro * .35 * sin(a), zt - ro + ro * sin(a))) for a in (.5, 1.0, 1.57)] + [V((x + ro + .010 * ss(1.86, 1.95, y) + .0006, y + ro * .35, zt - .0006)), V((x + ro + .013 * ss(1.86, 1.95, y) + .0008, y + ro * .3, zt - .008 * ss(1.86, 1.95, y) - .001))])
    q_ = grid_mesh('sw', rows, False, False, 'black_plastic'); mod(q_, 'SOLIDIFY', thickness=.0024, offset=0); apply(q_)
    part('tr_shelf_side_l', q_, screw(V((wx(1.955) - .0012, 1.955, .722)), -X, .007, 'steel_dark', .016), lathe([(0, .0098), (.0012, .0098), (.0018, .0080), (.0018, 0)], V((wx(1.955) - .0012, 1.955, .722)), -X, 24, 'black_plastic'), smooth=45)
    both((['tr_brace_arm'] if 1993 < YEAR < 1999 else []) + ['tr_shelf_side'])
    # one large carpet on the shelf: up the step behind the seats, over the steel plate and the boot's front wall to the rear deck
    sh = []; pw = resample(fillet_path([(0, 1.8050, .5440), (0, 1.856, .668), (0, 2.060, .684), (0, 2.120, .720), (0, 2.392, .736), (0, 2.442, .752), (0, 2.449, .790)], .022, 6), 74)
    for p in pw:
        wd = .5075 + .022 * ss(1.90, 1.84, p.y); sh.append([V((wd * (-1 + 2 * k / 84), p.y, p.z + .010 * ss(.955, 1, abs(-1 + 2 * k / 84)) * ss(1.845, 1.86, p.y))) for k in range(85)])
    top_ = lambda p, n: p + V((0, -.055, .085))
    o = rug(sh, .0062, seed=3, on=(('sh_shelf_cover', 'sh_boot_partition', 'sh_bulkhead', 'sh_wheelhouse', 'sh_floor_rear'), top_, .0070, .05, 6, 2, lambda p: 1 - ss(.10, .055, abs(abs(p.x) - .475)) * ss(2.25, 2.29, p.y))); T = bvh(o); at = lambda x, y: T.ray_cast(V((x, y, .9)), -Z)[0]; pins = []
    for y, xs_ in ((1.900, (-.40, -.20, 0, .20, .40)), (2.150, (-.46, .46)), (2.385, (-.43, -.215, 0, .215, .43))):
        for x in xs_:
            h = at(x, y)
            if h: pins += [lathe([(-.001, .0034), (.0012, .0036), (.0020, .0050), (.0016, .0068), (-.0006, .0076)], h, Z, 20, 'steel'), cyl(h - Z * .004, h + Z * .0006, .0036, 'steel_dark', 14)]
    edge = [q + V((0, -.001, 0)) for q in (T.ray_cast(V((-.52 + 1.04 * k / 60, 1.70, .5490)), Y, .3)[0] for k in range(61)) if q]
    if YEAR > 1998:
        for v in o.data.vertices:      # the upper end stands in front of the lip of the boot's wall
            if v.co.y > 2.40: v.co.y -= .0040 * ss(.782, .797, v.co.z)
    hp_ = (.475, .079) if YEAR < 1999 else (.4738, .0936)      # the pockets of 1999-2005 are wider
    part('tr_carpet_shelf', cut(o, [box((x, 2.400, .790), (hp_[1], .160, .170), 'carpet', 0) for x in (hp_[0], -hp_[0])]), tube(edge, .0032, 'cloth_seat', 8), *pins, smooth=60)      # round the pockets of the hinges of the trunk lid
    # floor mats with the script and heel pad, guard beside the pedals
    mz = FL + .0092
    for s, nm in ((1, 'l'), (-1, 'r')):
        O = round_poly([(.290, .712), (.600, .712), (.612, 1.025), (.270, 1.025)], .03, 5); c = (.445, .84); rr_ = []
        for k, h in ((1.0, 0), (1.0, .0030), (.985, .0050), (.90, .0054), (.6, .0054), (.25, .0054)): rr_.append([V((s * (c[0] + (a - c[0]) * k), c[1] + (b - c[1]) * k, mz + h)) for a, b in O])
        rows = [[V((s * (.445 + .012 * i), .715 + .010 * j, mz + .0056 + .0012 * ((i + j) % 2))) for i in range(-9, 10)] for j in range(13)]
        part('tr_floor_mat_' + nm, grid_mesh('fm', rr_, True, True, 'carpet'), tube([V((s * a, b, mz + .0028)) for a, b in O], .0030, 'cloth_seat', 8, closed=True), *([grid_mesh('hp', rows, False, False, 'rubber')] if s > 0 else []), *script(.028, lambda a, b: V((s * .47 - a, .985 - b, mz + .0068)), .0012, 'leather_tan' if YEAR > 1993 else 'grey_plastic'), smooth=50)
    wall = curve([(.24, 1), (.30, .65), (.40, .35), (.45, .2)]); TT = metal('sh_tunnel'); hx_ = lambda y, z: TT.ray_cast(V((.42, y, z)), -X)[0] if TT else None; pl = lambda y, z, d=0: V((max([.148 + (tw(y) - .148) * wall(z)] + [h.x + .0075 for h in (hx_(y, z + e) for e in (-.012, 0, .012)) if h]) + .0045 + d, y, z)); G = [(.625, .285), (.805, .250), (.805, .275), (.725, .385), (.625, .420)]; gd = []
    gd.append(tube([pl(p.x, p.y) for p in resample([(a, b, 0) for a, b in round_poly(G, .014)], 80, True)], .0045, 'black_plastic', 10, closed=True))
    for k in range(6):
        t = (k + .5) / 6; a = (.636, .285 + .135 * t); b = (.793 - .075 * max(0, t - .25), .2525 + .0945 * t); gd.append(strap([pl(a[0] + (b[0] - a[0]) * j / 14, a[1] + (b[1] - a[1]) * j / 14, .001) for j in range(15)], .0085, Z, .004, 'black_plastic'))
    part('tr_carpet_guard', *gd, smooth=50)
    # scuff plates
    if YEAR > 1998: scuff_nb()
    else:
        y0, y1 = .8402, 1.690; tz = lambda x: .3105 - (x - .662) * .1957                # tread of the steel step
        pf = [(.6478, .3140), (.6476, .3270), (.6486, .3350), (.6520, .3388), (.6560, .3398), (.6595, .3386), (.6618, .3350), (.6628, .3270), (.6645, .3185), (.6680, .3142)] + [(x, tz(x) + .0032) for x in (.676, .690, .704, .718, .728)] + [(.7345, .3000), (.7378, .2965), (.7390, .2905)]
        ys = [y0, y0 + .003] + [y0 + .003 + (y1 - y0 - .006) * k / 16 for k in range(1, 17)] + [y1]
        sc = grid_mesh('sc', [[V((a, y, b - (.0022 if y in (y0, y1) else 0))) for a, b in pf] for y in ys], False, False, 'black_plastic'); mod(sc, 'SOLIDIFY', thickness=.0024, offset=0); apply(sc); o = [sc]
        mid = 1.196; zz = lambda x: tz(x) + .0044
        for j in range(13):                                          # fine ribs along the tread, left out round the name plate
            x = .6755 + .0044 * j
            for a, b in (((y0 + .012, mid - .125), (mid + .125, y1 - .012)) if .685 < x < .722 else ((y0 + .012, y1 - .012),)): o.append(tube([V((x, a, zz(x) - .0009)), V((x, a + .004, zz(x) + .0001)), V((x, b - .004, zz(x) + .0001)), V((x, b, zz(x) - .0009))], .0009, 'black_plastic', 6))
        o.append(tube([V((a, b, zz(a) - .0002)) for a, b in round_poly([(.687, mid - .118), (.7205, mid - .118), (.7205, mid + .118), (.687, mid + .118)], .0165)], .0008, 'black_plastic', 6, closed=True)); o += script(.0165, lambda a, b: V((.7110 - b, mid - a, zz(.7110 - b) + .0001)), .0010, 'label_white')
        part('tr_scuff_plate_l', *o, *[screw(V((.6725, y, zz(.6725) - .0010)), Z, .0045, 'steel_dark', .014) for y in (.966, 1.156, 1.40, 1.640, .870)], *[box((.700, y, tz(.700) - .0045), (.0035, .009, .012), 'white_plastic', .001) for y in (.905, 1.097, 1.477)], smooth=32)
    # front side trim (kick panel): blade with a rolled rear edge and a foot that hooks under the scuff plate
    K = [(a - .075, b) for a, b in round_poly([(.565, .318), (.512, .410), (.520, .610), (.640, .645), (.798, .640), (.806, .560), (.806, .430), (.800, .300), (.784, .262), (.665, .262)], [.03, .04, .04, .05, .03, .06, .02, .02, .02, .02], 6)]; K = [(p.x, p.y) for p in resample([(a, b, 0) for a, b in K], 110, True)]; c = (.60, .42); rw = []
    box__ = lambda a, b: .0165 * ss(.588, .604, a) * ss(.722, .703, a) * ss(.297, .312, b) * ss(.648, .634, b)
    for k, d in ((1.0, .0060), (1.0, .0015), (.988, -.0008), (.965, -.0018)) + tuple((.93 - .06 * i, -.0020 - .0022 * i / 13) for i in range(14)): rw.append([V((.6190 + d - .006 * ss(.50, .25, b) - box__(c[0] + (a - c[0]) * k, c[1] + (b - c[1]) * k), c[0] + (a - c[0]) * k, c[1] + (b - c[1]) * k)) for a, b in K])
    ki = grid_mesh('ki', rw, True, True, 'black_plastic'); bm = bmesh.new(); bm.from_mesh(ki.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[len(rw) * len(rw[0])]], context='VERTS'); bm.to_mesh(ki.data); bm.free(); mod(ki, 'SOLIDIFY', thickness=.0024, offset=-1); apply(ki); kick = [ki]      # a sheet, open at the back
    # its rear edge runs round the side wall's edge (x .645, y .757) right up to the welt on the door post; below z .42 a web follows the post's curve down to the carpet, so that no paint shows from the seats (1996 car, post_zoom)
    cv = [(.420, .7570), (.398, .7600), (.377, .7680), (.359, .7820), (.3455, .7990), (.337, .8200), (.331, .8396)]; yw = lambda b: .7588 if b >= .420 else min(.8392, max(.7588, float(np.interp(-(b + .002), [-a for a, _ in cv], [q for _, q in cv]))))
    xe = lambda b: .6475 if YEAR < 1999 else float(np.interp(b, (.335, .345, .360, .368, .377, .400), (.6485, .6482, .6452, .6443, .6414, .6383)))      # 1999: the post stands 9 mm further in, and its welt with it
    def edge_(b):
        x_ = xe(b); a = [(.6185, .7250), (.6175, .7330), (.6220, .7380), (.6310, .7445), (.6385, .7458)] if YEAR < 1999 else [(.6185, .7250), (.6175, .7330), (.6220, .7375), (.6300, .7425), (.6365, .7455)] if b < .475 else [(.6240, .7300), (.6290, .7350), (.6330, .7395), (.6355, .7425), (.6365, .7455)] if b < .560 else [(.6362, .7440), (.6364, .7445), (.6366, .7450), (.6368, .7455), (.6370, .7460)]
        if YEAR < 1999 or b < .372: a = a + [(.6418, .7530), (.6427, .7576), (min(.6440, x_ - .0004), .7588), (x_ - .0003, .7590)]; y0_ = .7592; y1_ = max(yw(b), .7606)
        else: a = a + [(.6372, .7490), (x_ - .0005, .7510), (x_ - .0002, .7522), (x_, .7532)]; y0_ = .7534; y1_ = .7560 if b >= .405 else yw(b)      # stays in front of the side wall's edge
        return [V((x, y, b)) for x, y in a] + [V((x_, y0_ + (y1_ - y0_) * k / 8, b)) for k in range(1, 9)]
    kick.append(grid_mesh('kf', [edge_(b) for b in (.640, .620, .600, .575, .550, .525, .500, .480, .472, .440, .420, .409, .398, .387, .377, .368, .359, .352, .3455, .341, .337, .334, .331, .328, .3222)], False, False, 'black_plastic')); mod(kick[1], 'SOLIDIFY', thickness=.0016, offset=0)
    kick += [cyl((.616, a, b), (.641, a, b), .0045, 'white_plastic', 12, bevel=.001) for a, b in ((.655, .585), (.540, .330))] + [box((.648, .620, .330), (.012, .008, .018), 'steel', .001)]
    part('tr_kick_panel_l', *kick, smooth=45)
    if YEAR > 1998: cut(PARTS['tr_kick_panel_l'], box((.6150, .788, .620), (.040, .100, .272), 'black_plastic', 0))      # ends at the side of the new dash
    # quarter trim: lower corner beside the rear wall and the tower that hides the belt retractor
    QT = .826; D1 = min(DOOR_Y[1], DR(.65) + .008); sl = lambda zq: -(QT - zq) * .165 - .035 * ss(.55, .36, zq); rows = []
    for zq in [SZ + .022 + (QT - SZ - .024) * k / 34 for k in range(35)]:
        k = ss(.445, .505, zq); d = sl(zq); inn = [(.6500, .030), (.6370, .036), (.6310, .0460), (.6295, .060), (.6290, .072), (.6285, .082)]; tow = [(.6600, -.010), (.6100, -.012), (.5680, -.006), (.5592, .010), (.5578, .045), (.5574, .118)]
        d2 = min(DR(zq) + .018 - D1, .004); P = [(.7120, -.008 + d2), (.7105, -.004 + d2), (.7040, -.001 + d2), (.6900, .000 + d2)] + [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + d * (1 - k * .55)) for a, b in zip(inn, tow)]; rows.append(resample(smooth_path([(a, D1 + b, zq) for a, b in P], 4), 44))
    top = [[p.lerp(V((min(.648, max(.560, p.x)), D1 + .122, QT + .003)), t) + Z * .006 * sin(pi * min(1, t * 1.4) * .5) for p in rows[-1]] for t in (.03, .10, .18, .26, .34, .42, .5, .6, .75, 1)]
    q_ = grid_mesh('qt', rows + top, False, False, 'black_plastic'); bm = bmesh.new(); bm.from_mesh(q_.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: (c.z < .600 and c.y > BY0 + (c.z - BZ0) * (BY1 - BY0) / (BZ1 - BZ0) - .012) or c.z > QT - .004 and abs(c.x - GD.x) < .0305 and 1.7690 < c.y < 1.7965)(f.calc_center_median())], context='FACES'); bm.to_mesh(q_.data); bm.free(); mod(q_, 'SOLIDIFY', thickness=.0025, offset=0)
    apply(q_); 1993 < YEAR < 1999 and cut_box(q_, (.50, .640), (1.838, 1.93), (.796, .87)); cut_box(q_, (.658, .76), (1.728, 1.93), (.690, .87))
    lipq = tube([V((GD.x + a, 1.7830 + b, QT + .0062)) for a, b in round_poly([(-.0315, -.0150), (.0315, -.0150), (.0315, .0150), (-.0315, .0150)], .006, 4)], .0021, 'black_plastic', 8, closed=True)
    part('tr_quarter_trim_l', q_, lipq, *[lathe([(0, .0075), (.0015, .0070), (.0022, .0045), (.0024, 0)], V((.5578, D1 + .080, a)), -X, 18, 'black_plastic') for a in (.760, .715)], *[cyl((.700, D1 + .005 + sl(a), a), (.700, D1 + .016 + sl(a), a), .0045, 'white_plastic', 12) for a in (.46, .74)], smooth=45)
    both(['tr_scuff_plate', 'tr_kick_panel', 'tr_quarter_trim'])
    for v in PARTS['tr_kick_panel_r'].data.vertices: v.co.z = min(v.co.z, .498 + .30 * ss(.628, .646, v.co.y))      # cut lower in front, under the blower
if 'carpet' in DO and YEAR < 1999: carpet()
# ---------------------------------------------------------------- boot
SH = .5575; WF = TRUNK_FLOOR_Z + .0065
SPZ = .6265                            # its height
SPC = (-.264, 2.370)                   # middle of the spare wheel
def pipe_way(u):                       # 1990-93: way of the cover's foot from the boot's front wall to the left wheel housing -> point, direction to the hidden side
    P = [V((a, b, 0)) for a, b in ((.156, 2.296), (.168, 2.314), (.200, 2.348), (.262, 2.378), (.340, 2.400), (.420, 2.424), (.468, 2.447), (.497, 2.482), (.520, 2.520), (.566, 2.566), (.622, 2.584))]; Q = smooth_path(P, 6); L = [0]
    for a, b in zip(Q, Q[1:]): L.append(L[-1] + (b - a).length)
    f = lambda t: V((float(np.interp(t * L[-1], L, [q.x for q in Q])), float(np.interp(t * L[-1], L, [q.y for q in Q])), 0)); t = (f(min(1, u + .02)) - f(max(0, u - .02))).normalized(); return f(u), V((t.y, -t.x, 0))
def pipe_cover():
    """1990-93: black pressed steel cover over the filler hose, in full view because the boot has no lining there (1991 cars, boot from behind)."""
    SM = metal('sh_floor_rear', 'sh_floor_side_l', 'sh_wheelhouse_l', 'sh_tower_r_l'); CE = metal('sh_boot_partition'); rows = []; bump = lambda x, c, w: math.exp(-((x - c) / w) ** 4)
    gz = lambda x, y: max([h_.z for h_ in (SM.ray_cast(V((x + a, y + b, .74)), -Z)[0] for a, b in ((0, 0), (.006, 0), (-.006, 0), (0, .006), (0, -.006))) if h_], default=0) if SM else 0      # the sheet under the point and 6 mm round it: the side of the hump is steep
    for i in range(97):
        u = i / 96; p, n = pipe_way(u); h = gz(p.x, p.y); zf = max(SH - .004, h + .0015); k = 1 - ss(.42, .60, u); top = .746 - .040 * ss(.44, .56, u) - .012 * ss(.0, .06, .06 - u); r = []; ce = [c_[0].z for w_ in (-.012, .035, .075, .098) for c_ in (CE.ray_cast(V((p.x + n.x * w_, p.y + n.y * w_, max(.60, zf + .012))), Z, .25),) if c_[0]] if CE else []; roof_ = min([top] + [c_ - .006 for c_ in ce])      # it ends below the shelf's sheet
        fl = .010 * (bump(u, .20, .035) + bump(u, .47, .03) + .8 * bump(u, .80, .04))                                            # upright flutes that stiffen the sheet
        for d, z in ((-.012, zf), (-.003, zf + .001), (0, zf + .006), (.001, zf + .030), (.002, .610), (.003, .628), (.006 + .002 * k, .642), (.010 + .012 * k, .660), (.010 + .034 * k, .690), (.011 + .048 * k, .712), (.012 + .054 * k, top - .012), (.014 + .058 * k, top - .003), (.022 + .062 * k, top), (.034 + .064 * k, top)):
            z = max(z, zf + .002) if z > zf + .031 else z; z = z if z < .628 else .628 + (z - .628) * (roof_ - .628) / (top - .628); q = p + n * (d + fl * ss(zf + .02, zf + .05, z) * ss(top - .004, top - .03, z)); h_ = gz(q.x, q.y); r.append(V((q.x, q.y, max(z, h_ + .0015) if h_ + .0015 < roof_ else z)))
        rows.append(r)
    o = grid_mesh('pc', rows, False, False, 'black_paint'); bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: c.z > .668 and c.x > .442 and c.y < 2.552)(f.calc_center_median())], context='FACES'); bm.to_mesh(o.data); bm.free()          # cut-out for the filler neck and the arm of the lid's hinge
    mod(o, 'SUBSURF', levels=1, render_levels=1); apply(o); mod(o, 'SOLIDIFY', thickness=.0010, offset=0); apply(o); ex = []
    for u in (.34, .58):                                         # two feet screwed to the floor
        p, n = pipe_way(u); q = p - n * .016; ex += [box((q.x, q.y, SH + .0065), (.026, .030, .0016), 'black_paint', .0005), bolt((q.x, q.y, SH + .0073), Z, .006, .014, 'zinc_yellow')]
    part('tr_boot_pipe_cover', o, *ex, smooth=50)
def spare_wheel():
    # spare wheel flat on the raised floor, right front (Mazda's side elevation)
    ax = V((0, 0, 1)); C = V((*SPC, SPZ))      # over the anchor plate on the bare boot floor (shell/bat96_27_167), front edge under the ledge; Mazda's side elevation agrees
    ty = [(-.0440, .1810), (-.0500, .1860), (-.0545, .2000), (-.0575, .2200), (-.0560, .2370), (-.0500, .2490), (-.0430, .2540), (-.0400, .2558), (.0400, .2558), (.0430, .2540), (.0500, .2490), (.0560, .2370), (.0575, .2200), (.0545, .2000), (.0500, .1860), (.0440, .1810)]
    tr = [lathe(ty + [(.040, .1785), (-.040, .1785)], C, ax, 96, 'tyre', closed=True)]
    u = X; v = ax.cross(X).normalized(); tp = lambda a, r, d: C + (u * cos(a) + v * sin(a)) * r + ax * d
    for d in (-.031, -.0155, 0, .0155, .031):                   # tread: ribs between narrow grooves, cut across
        for k in range(60): a = TAU * (k + (.5 if abs(d) == .0155 else 0)) / 60; tr.append(loft([[tp(a + b, r, d + e) for b, e in ((-.044, -.0062), (.044, -.0062), (.044, .0062), (-.044, .0062))] for r in (.2545, .2583)], 'tyre'))
    def around(txt, r, d, size, a0):
        o = []; n = len(txt)
        for i, ch in enumerate(txt):
            if ch == ' ': continue
            a = a0 - (i - n / 2) * size * .72 / r; o.append(text(ch, tp(a, r, d), size, u * sin(a) - v * cos(a), u * cos(a) + v * sin(a), .0005, 'tyre'))
        return o
    tr += around('T115/70D14', .2140, .0572, .016, pi / 2) + around('TEMPORARY USE ONLY', .2140, .0572, .012, -pi / 2)
    part('tr_spare_tyre', *tr, smooth=40)
    rim = lathe([(-.0560, .1870), (-.0545, .1885), (-.0525, .1870), (-.0505, .1795), (-.0400, .1770), (-.0300, .1765), (-.0220, .1640), (.0080, .1640), (.0200, .1760), (.0400, .1770), (.0505, .1795), (.0525, .1870), (.0545, .1885), (.0560, .1870), (.0530, .1775), (.0410, .1750), (.0210, .1738), (.0095, .1618), (-.0225, .1618), (-.0315, .1740), (-.0510, .1770), (-.0535, .1800)], C, ax, 84, 'black_paint' if YEAR > 1993 else 'primer_olive' if 'primer_olive' in MATS else 'zinc_yellow', closed=True)
    disc = lathe([(-.0150, .1622), (-.0050, .1610), (.0060, .1520), (.0085, .1380), (.0060, .1180), (.0005, .1020), (.0020, .0900), (.0085, .0780), (.0090, .0400), (.0110, .0350), (.0160, .0305), (.0160, .0275), (.0085, .0275), (.0055, .0400), (.0050, .0760), (-.0015, .0890), (-.0030, .1020), (.0025, .1190), (.0050, .1380), (.0030, .1500), (-.0070, .1580), (-.0150, .1590)], C - ax * .024, ax, 84, 'black_paint', closed=True); dk = -.024
    cut(disc, [cyl(tp(TAU * k / 4 + .4, .050, -.07), tp(TAU * k / 4 + .4, .050, .05), .0062, seg=20) for k in range(4)] + ([] if YEAR > 1998 else [cyl(tp(TAU * k / 8 + .2, .127, -.07), tp(TAU * k / 8 + .2, .127, .05), .0130, seg=20) for k in range(8)]))
    part('tr_spare_rim', rim, disc, *[lathe([(.0070, .0095), (.0095, .0095), (.0100, .0064), (.0070, .0060)], tp(TAU * k / 4 + .4, .050, dk), ax, 20, 'black_paint', closed=True) for k in range(4)], tube([tp(1.2, .1690, .012), tp(1.2, .1600, .022), tp(1.2, .1555, .034)], .0040, 'rubber', 12), cyl(tp(1.2, .1555, .033), tp(1.2, .1520, .041), .0046, 'black_plastic', 14, bevel=.0008), smooth=40)
    return ax, C, tp
def boot():
    cx = curve([(2.05, .545), (2.45, .545), (2.62, .590), (2.80, .615), (2.915, .600)])
    way = resample(fillet_path([(0, 2.174 if YEAR > 1993 else 2.342, SH), (0, 2.500, SH), (0, 2.860, SH), (0, 2.872, SH + .010)], .030, 6), 108); rows = []; WELL = round_poly([(-.312, 2.534), (.312, 2.534), (.312, 2.893), (-.312, 2.893)], [.10, .15, .05, .05], 6)
    for p in way:
        w = cx(p.y); r = []
        for k in range(105):
            x = w * (-1 + 2 * k / 104); e = sdf(WELL, x, p.y) if p.y > 2.51 else -1; z = p.z + (WF - SH) * ss(.004, .040, e) if e > 0 else p.z; r.append(V((x, p.y, z + .012 * ss(w - .03, w, abs(x)))))
        rows.append(r)
    pn = [lathe([(0, .0105), (.0018, .0100), (.0028, .0070), (.0030, 0)], V((x, y, SH + .0030)), Z, 20, 'black_plastic') for x, y in ((-.44, 2.462), *([(.46, 2.44)] if YEAR > 1993 else []), (0, 2.462), (-.50, 2.83), (.50, 2.70), (.50, 2.86))]
    def studs(o):                                               # 1990-97: two studs of the left rear damper's top mount stand 2 mm higher than the mat's underside allows (on the right the spare wheel's floor is free of them)
        for v in o.data.vertices if YEAR < 1999 else (): v.co.z += .0155 * max(ss(.036, .013, math.hypot(v.co.x - .4880, v.co.y - a)) for a in (2.2590, 2.3630)) * ss(.600, .585, v.co.z) * (YEAR > 1993)
        if YEAR < 1994:                                        # smooth edge along the foot of the steel cover
            w = [pipe_way(i / 60) for i in range(61)]; cut(o, plate([(p.x - n.x * .005, p.y - n.y * .005) for p, n in w] + [(.70, 2.584), (.70, 2.10), (.150, 2.10)], .30, (0, 0, .60), X, Y, (), 'carpet', 0))
        return o
    part('tr_boot_mat', studs(rug(rows, .0056, seed=5, on=(('sh_floor_rear', 'sh_floor_side', 'sh_wheelhouse', 'sh_tower_r', 'sh_boot_partition') + (('ex_filler_hose', 'ex_breather_hose', 'ex_filler_guard', 'ex_tank_upper') if YEAR > 1993 else ()), lambda p, n: p + Z * .128, .0085), holes=lambda c: (abs(c.x) > .388 and c.y > 2.785) or (-.605 < c.x < -.4265 and 2.535 < c.y < 2.808) or math.hypot(c.x + .302, c.y - 2.322) < .034 or (c.x > .470 and 2.345 < c.y < 2.440 if YEAR > 1998 else (c.x > .476 and 2.316 < c.y < 2.424) or (c.x > .455 and 2.368 < c.y < 2.420)) or (c.x < -.500 and 2.410 < c.y < 2.470))), *pn, smooth=60)
    topz = curve([(2.10, .655), (2.20, .670), (2.35, .680), (2.43, .695), (2.48, .742), (2.60, .755), (2.72, .750), (2.86, .725)])
    foot = curve([(2.15, .636), (2.262, .640), (2.300, .6690), (2.356, .6690), (2.392, .5710), (2.430, .5710), (2.460, .5765), (2.500, .5755), (2.540, .5675), (2.80, .5680)]); crest = curve([(2.15, 0), (2.262, 0), (2.300, .020), (2.356, .020), (2.400, 0), (2.80, 0)])      # 1990-97: the hump of the mat over hose and breather (left side only)
    def side(s, name):
        g = []; hump = s > 0 and YEAR < 1999
        for i in range(56):
            y = 2.150 + (2.795 - 2.150) * i / 55; top = topz(y) + (crest(y) if hump else 0); zb = foot(y) if hump else SH + .010; r = []
            for j in range(26):
                t = j / 25; x = cx(y) + .004 - (.016 * math.exp(-((y - 2.44) / .045) ** 2) if s < 0 else 0) - .035 * ss(2.42, 2.27, y) * ss(0, .4, t) * (1 - .5 * t) + .030 * t * ss(2.45, 2.7, y) - .012 * math.exp(-((y - 2.56) / .05) ** 2) * sin(pi * t); x -= max(0, x - .464) * ss(2.235, 2.285, y) * ss(2.44, 2.385, y) if s > 0 else 0; x -= ((.040 * math.exp(-((y - 2.414) / .032) ** 2) + .009 * ss(2.43, 2.47, y)) * (1 - t) ** 3) if hump else 0; r.append(V((s * x, y, zb + (top - zb) * t)))
            g.append(r)
        o = rug(g, .0050, seed=9 + s, bump=.0024, on=(('sh_wheelhouse', 'sh_quarter_inner', 'sh_tail_gusset', 'sh_floor_side', 'ex_filler_neck'), lambda p, n: p - X * s * .22, .0085), holes=lambda c: (abs(c.y - 2.755) < .030 and abs(c.z - .655) < .030) or (s < 0 and 2.540 < c.y and c.z < .748) or (s > 0 and c.y < 2.330 and c.z < .640 and not hump) or (YEAR < 1994 and c.y < 2.445) or (s < 0 and 1993 < YEAR < 1999 and 2.494 < c.y < 2.556 and c.z > .716)); T = bvh(o); pp = []      # the last one: round the fuse box in the boot
        for a, b in ((2.20, .66), (2.47, .72), (2.68, .725), (2.770, .69)):
            h = T.ray_cast(V((0, a, b)), V((s, 0, 0)))[0]
            if h and abs(h.x) > .3 and (YEAR > 1993 or a > 2.45): pp.append(lathe([(-.002, .0105), (.0015, .0100), (.0028, .0065), (.0030, 0)], h, V((-s, 0, 0)), 20, 'black_plastic'))
        part(name, o, *pp, smooth=60)
    if YEAR > 1993: side(1, 'tr_boot_side_l')
    side(-1, 'tr_boot_side_r')
    if YEAR < 1994: pipe_cover()
    # carpet hood over the battery
    (b0, _), (b1, bt) = BATTERY; bt = max(bt, .784); bc = V((-.520, (b0 + b1) / 2, 0)); hy = (b1 - b0) / 2 + .036; rows = []
    for zz, g in ((SH + .005, 1.03), (.60, 1.02), (.66, 1.0), (bt - .010, .985), (bt + .006, .94), (bt + .013, .86), (bt + .0135, .5), (bt + .0135, .2)): rows.append([V((bc.x + a * g, bc.y + b * g, zz - .012 * (a * g > .03) * (zz > bt))) for a, b in [(p.x, p.y) for p in resample([(a, b, 0) for a, b in round_poly([(-.088, -hy), (.088, -hy), (.088, hy), (-.088, hy)], .03)], 64, True)]])
    o = grid_mesh('bh', rows, True, False, 'carpet'); lid = grid_mesh('bl', [rows[-1], [sum(rows[-1], V((0, 0, 0))) / len(rows[-1])] * len(rows[-1])], True, False, 'carpet'); o = join([o, lid], 'bh'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free(); mod(o, 'SUBSURF', levels=1, render_levels=1); apply(o)
    for v in o.data.vertices: v.co += V((noise.noise(v.co * 16), noise.noise(v.co * 16 + V((5, 0, 0))), noise.noise(v.co * 16 + V((0, 9, 0))))) * .0045
    for v in o.data.vertices:                                   # the wheel presses the hood in at its corner
        d_ = V((v.co.x - SPC[0], v.co.y - SPC[1], 0)); e_ = .2705 - d_.length
        if e_ > 0: v.co += d_.normalized() * e_ * ss(.735, .70, v.co.z)
    ym, za, zb_ = max(v.co.y for v in o.data.vertices), min(v.co.z for v in o.data.vertices), bt + .0135      # the lamp's wires come up right behind the battery (4 mm of room): the rear wall ends above them, the rest stands on the rim of the tray
    for v in o.data.vertices:
        if v.co.y > bc.y: v.co.y = bc.y + (v.co.y - bc.y) * (ym - .008 - bc.y) / (ym - bc.y)
        zl = .5810 + (.6640 - .5810) * ss(ym - .048, ym - .020, v.co.y)
        if v.co.z < zb_: v.co.z = zl + (v.co.z - za) * (zb_ - zl) / (zb_ - za)
    chan = lambda y: float(np.interp(y, [2.55, 2.61, 2.65, 2.70, 2.75, 2.81], [.804, .800, .796, .790, .783, .774])) - .0070      # underside of the rain channel beside the trunk lid: the soft hood gives way below it
    for v in o.data.vertices:
        k_ = ss(-.537, -.524, v.co.x); lim = chan(v.co.y)
        if v.co.z > lim: v.co.z += (lim - v.co.z) * k_
    mod(o, 'SOLIDIFY', thickness=.004, offset=0); part('tr_boot_battery_cover', o, smooth=60)
    # end trim in front of the tail panel
    g = []
    for i in range(25):
        z_ = .557 + (.725 - .557) * i / 24; rb = 0; r = []
        for k in range(121):
            x = .585 * (-1 + 2 * k / 120); lat = .030 + .048 * (abs(x) / .59) ** 3 + .072 * ss(.35, .395, abs(x)) + .024 * ss(.085, .060, abs(x)) * ss(.60, .635, z_); r.append(V((x, 2.915 - rb * ss(.075, .095, abs(x)) * ss(.575, .55, abs(x)) - lat, z_)))
        g.append(r)
    lip = lambda x: float(np.interp(abs(x), (0, .25, .37, .395, .405, .415, .43, .45, .50), (2.952, 2.941, 2.920, 2.917, 2.914, 2.908, 2.895, 2.876, 2.812)))      # front edge of the tail panel's lip, under the rubber seal
    top_ = g[-1]; g.append([p + V((0, .010, .003)) for p in top_])
    for k_ in (.35, .7, 1): g.append([V((p.x, (p.y + .010) * (1 - k_) + k_ * max(p.y + .012, lip(p.x)), p.z + .003 + .0004 * k_)) for p in top_])      # the felt runs back over latch and lamps right up to the seal
    part('tr_boot_end_trim', rug(g, .0046, seed=6, bump=.0010, holes=lambda c: (abs(c.x) < .018 and .682 < c.z < .718) or (abs(c.x) < .039 and c.y > 2.904) or (abs(c.x + .056) < .024 and c.y > 2.904) or c.x < -.438), *[lathe([(0, .0095), (.0018, .0090), (.0026, .006), (.0028, 0)], V((x, 2.8825 - .048 * (abs(x) / .59) ** 3 - .072 * ss(.35, .395, abs(x)), zq)), -Y, 20, 'black_plastic') for x in (-.40, -.24, .27, .54) for zq in (.706, .568)], smooth=40)

    ax, C, tp = spare_wheel()
    # elastic cover: smooth under the tread, gathered at the upper edge
    rows = []; n = 240
    for d, r, am in ((-.052, .205, .0), (-.0600, .222, .0004), (-.0590, .2420, .0010), (-.0500, .2560, .0012), (-.0430, .2605, .0008), (-.020, .2622, .0012), (0, .2628, .0016), (.020, .2625, .0022), (.0400, .2608, .0030), (.0500, .2540, .0042), (.0585, .2420, .0052), (.0612, .2280, .0058), (.0615, .2140, .0054), (.0602, .2050, .0046), (.0585, .1990, .0034), (.0600, .1965, .0030)):
        r_ = []
        for k in range(n):
            a = TAU * k / n; pl_ = am * (1.3 + sin(a * 34 + 1.7 * sin(a * 5)) + .5 * sin(a * 57 + 2 * sin(a * 3)) + .8 * noise.noise(V((cos(a) * 9, sin(a) * 9, d * 30)))); f_ = ss(.18, .26, r); r_.append(tp(a, r + .0030 + pl_ * f_ * .9, d + pl_ * (1 if d > 0 else -1) * (1.15 - f_)))
        rows.append(r_)
    cv = grid_mesh('cv', rows, True, False, 'vinyl_dash'); T = bvh(cv); hem = [T.find_nearest(p)[0] for p in rows[9]]
    mod(cv, 'SOLIDIFY', thickness=.0010, offset=1); apply(cv); part('tr_spare_cover', cv, tube(rows[-1][::2], .0024, 'vinyl_dash', 6, closed=True), stitches(hem + hem[:1], T, 'grey_plastic', pitch=.008), smooth=70)
    # scissor jack: stands folded in the pocket on the left, behind the lining, held by a bolt with a T handle (shell/bat96_27_168)
    jx = V((-.10, 1, 0)).normalized(); jy = ax.cross(jx); J = V((.668, 2.655, .5845)); q = lambda a, b, d: J + jx * a + jy * b + ax * d; M = Matrix((jx, jy, ax)).transposed()
    def arm(p0, p1, half, mt='black_paint'):                    # U-shaped pressed arm between two pivots (a, d)
        a0, d0 = p0; a1, d1 = p1; L = math.hypot(a1 - a0, d1 - d0); ux = (jx * (a1 - a0) + ax * (d1 - d0)) / L; uz = jy.cross(ux); o = []
        for s in (1, -1): o.append(plate(round_poly([(-.013, -.010), (L + .013, -.010), (L + .013, .010), (-.013, .010)], .0095), .0026, q(a0, s * half, d0), ux, uz, [(0, 0, .0052), (L, 0, .0052)], mt, .0006))
        o.append(box(q((a0 + a1) / 2, 0, (d0 + d1) / 2) + uz * .0088, (L * .62, half * 2, .0024), mt, .0008, rot=Matrix((ux, jy, uz)).transposed())); return o
    e = .135; lo, hi = -.015, .015
    part('tr_jack', *arm((-.026, lo), (-e, 0), .0185), *arm((.026, lo), (e, 0), .0185), *arm((-.026, hi), (-e, 0), .0145), *arm((.026, hi), (e, 0), .0145), box(q(0, 0, lo - .013), (.115, .062, .003), 'black_paint', .001, rot=M), *[box(q(0, s * .0215, lo - .003), (.082, .003, .020), 'black_paint', .0008, rot=M) for s in (1, -1)], box(q(0, 0, hi + .0125), (.064, .040, .003), 'black_paint', .001, rot=M), *[box(q(s * .028, 0, hi + .018), (.004, .040, .010), 'black_paint', .001, rot=M) for s in (1, -1)], *[cyl(q(a, -.024, d), q(a, .024, d), .005, 'steel', 16, bevel=.0008) for a, d in ((-.026, lo), (.026, lo), (-.026, hi), (.026, hi))], *[cyl(q(s * e, -.022, 0), q(s * e, .022, 0), .0095, 'steel_dark', 20, bevel=.001) for s in (1, -1)], smooth=40)
    th = [(-.150 + .300 * k / 100, .0052 if k % 2 else .0040) for k in range(101)]; part('tr_jack_screw', lathe([(th[0][0], 0)] + th + [(th[-1][0], 0)], J, jx, 16, 'steel'), cyl(q(.137, 0, 0), q(.148, 0, 0), .0085, 'steel', 6, bevel=.0008), tube([q(.153 + .007 * cos(a), .007 * sin(a), 0) for a in [TAU * k / 24 for k in range(24)]], .0026, 'steel', 10, closed=True), cyl(q(-.148, 0, 0), q(-.156, 0, 0), .0075, 'steel', 16, bevel=.001))
    bz = .617; part('tr_jack_bolt', cyl((.634, 2.655, bz), (.7075, 2.655, bz), .0039, 'zinc_yellow', 16), cyl((.6290, 2.655 - .019, bz - .013), (.6290, 2.655 + .019, bz + .013), .0034, 'zinc_yellow', 14, bevel=.0006), cyl((.6255, 2.655, bz), (.6345, 2.655, bz), .0065, 'zinc_yellow', 18, bevel=.0006), cyl((.6432, 2.655, bz), (.6452, 2.655, bz), .0135, 'zinc_yellow', 28, bevel=.0004))
    # spare wheel: a round dish on the hub and one long wing bolt into the plate on the floor (shell/bat97_8_091)
    sz = C - ax * .0060; part('tr_spare_clamp', lathe([(0, .0370), (.0016, .0374), (.0022, .0362), (.0010, .0275), (-.0070, .0205), (-.0070, .0048), (-.0088, .0048), (-.0088, .0212), (-.0008, .0286), (-.0002, .0350)], sz, ax, 56, 'zinc_yellow', closed=True), cyl(sz - ax * .058, sz + ax * .001, .0040, 'zinc', 16), lathe([(-.0068, 0), (-.0068, .0082), (-.0030, .0082), (.0035, .0062), (.0040, 0)], sz, ax, 24, 'zinc'),
        *[loft([[sz + X * s_ * a + Y * b * w_ + ax * (d + h_ * sin(TAU * k / 14) * .5) for b, k in ((cos(TAU * k / 14), k) for k in range(14))] for a, d, h_, w_ in ((.0035, -.0015, .0060, .0022), (.0090, .0010, .0075, .0018), (.0145, .0050, .0100, .0016), (.0185, .0085, .0080, .0014), (.0200, .0100, .0030, .0010))], 'zinc') for s_ in (1, -1)], smooth=40)
    # crank for the jack: hooked rod along the front of the floor, bent up along the lining on the left; three white clips (shell/bat97_66_112)
    TM, TS = bvh(PARTS['tr_boot_mat']), bvh(PARTS['tr_boot_side_l' if YEAR > 1993 else 'tr_boot_pipe_cover']); up_ = lambda x, y: (TM.ray_cast(V((x, y, .9)), -Z)[0] or V((x, y, SH + .006))).z; wl = lambda y, z: (TS.ray_cast(V((.30, y, z)), X)[0] or V((.50, y, z))).x
    yr = 2.388; zr_ = max(up_(.165 + .235 * k / 24, yr) for k in range(25)) + .0068; p2 = V((wl(2.440, .672) - .0095, 2.440, .672)); p3 = V((wl(2.520, .700) - .0095, 2.520, .700)); p1 = V((.412, yr, zr_))
    if 1993 < YEAR < 1999:
        free = lambda a, b: all(wl(q.y, q.z) - q.x > .0078 for q in (a.lerp(b, k / 24) for k in range(25)))
        while not free(p1, p2) and p2.x > .42: p2.x -= .001
        while not free(p2, p3) and p3.x > .42: p3.x -= .001
    cr = fillet_path([V((.182, yr - .020, zr_ + .020)), V((.160, yr - .012, zr_ + .014)), V((.150, yr, zr_ + .002)), V((.175, yr, zr_)), V((.412, yr, zr_)), p2, p3], .010, 6)
    lay3 = ((V((.235, yr, zr_)), X, V((0, -.45, -1))), (V((.355, yr, zr_)), X, V((0, -.45, -1))), (V((.412, yr, zr_)).lerp(p2, .70), p2 - V((.412, yr, zr_)), X))
    if YEAR < 1994:                                              # clipped to the steel cover, blue on the cars in the pictures
        def on(u, z, gap=.0070):
            p, n_ = pipe_way(u); q_ = V((p.x, p.y, z)) - n_ * .12; h = TS.ray_cast(q_, n_, .3)[0] or V((p.x, p.y, z)); return h - n_ * gap, n_
        ks = [on(u, z)[0] for u, z in ((.29, .624), (.325, .600), (.37, .594), (.50, .592), (.69, .594), (.80, .655), (.93, .686))]; cr = fillet_path(ks, .012, 6); lay3 = []
        for i, t in ((2, .30), (3, .75), (4, .75)): p = ks[i].lerp(ks[i + 1], t); q_ = V((p.x, p.y, p.z)); k = TS.find_nearest(q_); lay3.append((q_, ks[i + 1] - ks[i], k[0] - q_))
    part('tr_jack_handle', tube(cr, .0048, 'black_paint' if YEAR > 1993 else 'blue_paint' if 'blue_paint' in MATS else 'wire_L', 16)); cl = []
    for p, d_, n_ in lay3 if YEAR < 1994 else ((V((.235, yr, zr_)), X, V((0, -.45, -1))), (V((.355, yr, zr_)), X, V((0, -.45, -1))), (V((.412, yr, zr_)).lerp(p2, .70), p2 - V((.412, yr, zr_)), X)):
        d_ = d_.normalized(); n_ = (n_ - d_ * n_.dot(d_)).normalized(); cl += [ring(p, d_, .0085, .0049, .012, 'white_plastic', 20), lathe([(.0065, .005), (.0085, .006), (.0095, .012), (.0115, .013), (.0115, 0)], p, n_, 20, 'white_plastic')]
    part('tr_jack_handle_clips', *cl)
    # wheel wrench in a sleeve of felt, laid across the inside of the wheel beside the hub (shell/bat97_66_112, bat96_60_064)
    wp = lambda a, b=0, d=0: C + V((a, -.066 + b, -.0015 + d)); so_ = wp(.098, 0, .040); wr = tube(fillet_path([wp(-.128), wp(.098), so_], .016, 8), .0078, 'zinc', 20)
    so = lathe([(-.016, .0085), (-.008, .0142), (.012, .0150), (.0145, .0142), (.0145, .0118)], so_, ax, 28, 'zinc'); hx = [[so_ + ax * d + (Y * cos(TAU * k / 6) + X * sin(TAU * k / 6)) * .0121 for k in range(6)] for d in (.0146, .001)]; part('tr_wheel_wrench', wr, so, loft(hx, 'steel_dark'), smooth=30)
    rows = [[wp(-.136 + .206 * i / 30, .0235 * w_ * math.copysign(abs(cos(TAU * k / 36)) ** .8, cos(TAU * k / 36)) + .002 * sin(i * .35), (.0112 + .0012 * noise.noise(V((i * .2, k * .3, 3)))) * sin(TAU * k / 36) * (1 - .45 * abs(cos(TAU * k / 36)) ** 3)) for k in range(36)] for i in range(31) for w_ in (1 - .08 * ss(.5, 0, i / 30),)]
    tb = grid_mesh('tb', rows, True, False, 'carpet'); mod(tb, 'SOLIDIFY', thickness=.0018, offset=1); apply(tb); part('tr_tool_bag', tb, smooth=60)
if 'boot' in DO and YEAR < 1999: boot()
if YEAR < 1999:                                # room under the arms of the lid's hinges (lowest line of the metal z .6858): the spare wheel's cover lies flat on the tyre there
    ty_ = bvh(PARTS['tr_spare_tyre']) if PARTS.get('tr_spare_tyre') else None
    for i_, s_ in (('tr_spare_cover', -1),):
        if not PARTS.get(i_): continue
        for v in PARTS[i_].data.vertices:
            k_ = ss(.034, .018, abs(v.co.x * s_ - .468)) * ss(2.345, 2.370, v.co.y) * ss(2.520, 2.495, v.co.y)
            if k_ <= 0: continue
            lim = (ty_.ray_cast(V((v.co.x, v.co.y, .80)), -Z, .2)[0] or V((0, 0, .6760))).z + .0003 if ty_ else .6845
            if v.co.z > lim: v.co.z = lim + (v.co.z - lim) * (1 - .95 * k_)
if YEAR >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trim_nb.py')).read(), 'trim_nb.py', 'exec'))      # 1999-2005
def close_up(o, t):                    # thin moulded caps and cones drawn as a skin get their thickness, so that a cut through them is filled
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.index_update(); seen = set()
    for f0 in list(bm.faces):
        if f0 in seen: continue
        isl, todo = {f0}, [f0]
        while todo:
            for e in todo.pop().edges:
                for g in e.link_faces:
                    if g not in isl: isl.add(g); todo.append(g)
        seen |= isl
        if any(len(e.link_faces) == 1 for f_ in isl for e in f_.edges): seen |= set(g for g in bmesh.ops.solidify(bm, geom=sorted(isl, key=lambda f_: f_.index), thickness=t)['geom'] if isinstance(g, bmesh.types.BMFace))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
for i, t in (('tr_headrest_speaker_in', .0006), ('tr_headrest_speaker_out', .0006), ('tr_door_speaker_grille', .0008), ('tr_door_speaker', .0006), ('tr_seat_hinge_cover', .0012), ('tr_belt_spring_cover', .0012), ('tr_belt_sensor_cover', .0012), ('tr_door_armrest_screws', .0006)):
    for o in {id(PARTS[k].data): PARTS[k] for k in (i + '_l', i + '_r') if k in PARTS}.values(): close_up(o, t)
if 'tr_jack' in PARTS: fix_normals(PARTS['tr_jack'])
for i in list(PARTS):
    if i[-2:] not in ('_l', '_r') or i.startswith('tr_boot_side'): slim(i)
if __name__ == '__main__': export('trim' if len(DO) == 5 else os.environ.get('TRIM_AS', 'trim'))
