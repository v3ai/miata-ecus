"""Brakes, pedals, road wheels and tyres. Left side is modelled, the right side is its mirror image or the same piece turned round. See car3d/SPEC.md."""
from lib import *
try: import susp_if as SI
except ImportError: SI = None
ABS = 1993 < YEAR < 1999 or (YEAR >= 2004 and 'CAR_TURBO' in os.environ) or (YEAR > 1990 and 'CAR_ABS' in os.environ)          # an option in 1991-93 and 1999-2005: those cars are built without, CAR_ABS=1 builds it in; the turbo car always had it
reset(); mm = .001; cos, sin, pi = math.cos, math.sin, math.pi
T = Matrix.Translation
pi_ = math.pi
def lerp(a, b, t): return a + (b - a) * t
import lib as _lib
from susp_if import _cut as cut
def union(o, tools): return cut(o, tools, 'UNION')
def loft(*a, **k): o = _lib.loft(*a, **k); fix_normals(o); return o          # outside is outside, whichever way the sections run
def sstep(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def interp(tab, x):
    if x <= tab[0][0]: return tab[0][1]
    for (a, p), (b, q) in zip(tab, tab[1:]):
        if x <= b: return lerp(p, q, (x - a) / (b - a))
    return tab[-1][1]
def xf(o, M):                       # move a mesh by a matrix, normals stay outside also for mirrored frames
    apply(o); o.data.transform(M)
    if M.determinant() < 0: o.data.flip_normals()
    return o
def cast(objs, vox=1.2, smooth=4, tris_=4000, name='cast', material='cast_iron', cuts=(), adapt=0):
    """Melt several rough shapes into one casting with soft fillets, then cut the machined places into it."""
    o = join(list(objs), name); mod(o, 'REMESH', mode='VOXEL', voxel_size=vox * mm, use_smooth_shade=True); apply(o)
    mod(o, 'SMOOTH', factor=.5, iterations=smooth); apply(o); n = tris(o)
    if n > tris_: mod(o, 'DECIMATE', ratio=tris_ / n); apply(o)
    o.data.materials.clear(); o.data.materials.append(mat(material))
    for p in o.data.polygons: p.material_index = 0
    if cuts: cut(o, list(cuts))
    return o

def outward(o):                     # every loose closed piece gets its outside outside; closed hollows inside another piece stay as they are
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); seen = set(); L = []; bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if v.index in seen: continue
        st, c = [v], []; seen.add(v.index)
        while st:
            q = st.pop(); c.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen: seen.add(w.index); st.append(w)
        fs = {f for q in c for f in q.link_faces}; m = c[0].co.copy(); vol = 0
        for f in fs:
            k = [l.vert.co - m for l in f.loops]
            for i in range(1, len(k) - 1): vol += k[0].dot(k[i].cross(k[i + 1]))
        L.append((vol, fs, [min(q.co[i] for q in c) for i in range(3)], [max(q.co[i] for q in c) for i in range(3)]))
    for vol, fs, lo, hi in L:
        if vol < 0 and not any(w > -vol and all(a[i] <= lo[i] + 1e-5 and b[i] >= hi[i] - 1e-5 for i in range(3)) for w, _, a, b in L): bmesh.ops.reverse_faces(bm, faces=list(fs))
    bm.to_mesh(o.data); bm.free(); return o
_part = part
def part(pid, *objs, smooth=35): return _part(pid, outward(join(list(objs), pid + '_j')), smooth=smooth)

# ================================================================= road wheel: local frame, x = outboard from the wheel's middle plane, in mm
WMAT = 'wheel_silver' if 'wheel_silver' in MATS else 'zinc'
OFF = WHEEL_OFFSET / mm; HA = pi / 7; AX0 = pi / 4          # seven spokes, four nuts: one spoke stands midway between two nuts, the valve opposite to it (straight photos of a 1997 car)
def rim():
    out = [(86.6, 195.3), (83.5, 194.6), (81, 192), (78, 187), (76.4, 182), (75.6, 179), (73.5, 177.8), (60, 176.7), (57.5, 177.4), (55, 176.4), (49, 174.5), (43.5, 170), (38.5, 160.5), (35, 157.6), (10, 157), (4, 159), (-14, 168), (-53, 172.5), (-56, 176.6), (-58, 177.3), (-60.5, 176.7), (-73.5, 177.8), (-75.6, 179), (-76.4, 182), (-78, 187), (-81, 192), (-84, 194.8), (-87, 195.3)]
    inn = [(-88.3, 194), (-88, 192.4), (-85, 190.5), (-81.6, 185), (-80, 179), (-77, 174), (-72, 172), (-52, 168), (-14, 163), (4, 154), (10, 152), (40.5, 152), (42.3, 153.4), (47.4, 166.6), (49.2, 169.2), (52, 170.4), (60, 171.2), (68, 172.3), (74, 174.4), (79, 178.6), (82.6, 183.4), (84.2, 185.9), (84.6, 187.0), (85.6, 187.6), (87.4, 188.6), (88.7, 190.4), (88.9, 192.6), (88.2, 194.5)]
    return lathe([(a * mm, r * mm) for a, r in out + inn], axis=(1, 0, 0), seg=63, material=WMAT, closed=True)
W0R, W1R = 91.5, 124.0              # the window's round inner end runs from this radius to that one
def halfw(r):                       # half width of a spoke at radius r
    if r <= W0R: return HA * r
    w = interp([(100, 19.2), (118, 18.5), (134, 17.6), (152, 17.4), (162, 18.0), (168, 18.7), (175, 19)], r); return w + (HA * W0R - 19.2) * (1 - math.sqrt(max(0, 1 - ((W1R - r) / (W1R - W0R)) ** 2))) if r < W1R else w
EDGE = [(r * sin(halfw(r) / r), r * cos(halfw(r) / r)) for r in [W0R + (W1R - W0R) * (1 - cos(k * pi / 36)) for k in range(19)] + list(range(126, 176, 2))]
def edge_dist(r, s):
    x, y = r * sin(s / r), r * cos(s / r); d = 99
    for (a, b), (c, e) in zip(EDGE, EDGE[1:]):
        t = min(1, max(0, ((x - a) * (c - a) + (y - b) * (e - b)) / max(1e-9, (c - a) ** 2 + (e - b) ** 2))); d = min(d, math.hypot(x - a - t * (c - a), y - b - t * (e - b)))
    return d
FHUB = [(27.05, 47.4), (27.05, 74.1), (27.5, 74.8), (28.3, 75.2), (29.5, 75.0), (30.4, 74.1), (30.8, 72.4), (31.2, 60.4), (32.4, 57.9), (35.5, 56.6), (42, 56.5), (50, 57.3), (57, 59.5), (62.6, 62.9), (67, 67.1), (70, 71), (71.4, 73.2), (72.6, 74.5), (74.4, 75.3), (77, 75.6), (82, 75.7)]          # boss round the cap, dish with the nuts, its rounded edge
BHUB = [(27.05, 47.1), (28.2, 46.2), (33, 46.2), (34, OFF), (73, OFF), (77, 46.4), (82, 48)]
ROWS = [86, 88.5, 90.4, W0R] + [W0R + (W1R - W0R) * q for q in (.006, .03, .08, .16, .27, .4, .56, .76, 1)] + [130, 136.5, 143, 149.5, 155.5, 161, 165.5, 168, 169.4, 170.6, 171.6, 174.6]
def front(r, s):
    """Face of a spoke: the hub's plane curves away to the rim, a round rib runs on straight out of it, so that it starts in a point at radius 105."""
    s = abs(s); crest = 75.7 - 3.6 * max(0, (r - 95) / 75) ** 1.7; plane_ = crest - 10.2 * max(0, (r - 104) / 64) ** 1.45; rho = 19.5; rib = crest - (rho - math.sqrt(max(1, rho * rho - min(s, 19) ** 2)))
    k = .55; h = max(0, k - abs(plane_ - rib)) / k; x = max(plane_, rib) + h * h * k * .25
    if r > 168: x -= 11 * min(1, (r - 168) / 4) ** 2
    d = edge_dist(r, s) if r > 78 else 99; R = lerp(5.5, 3.2, sstep(96, 135, r))
    return x - (R - math.sqrt(max(0, R * R - (R - d) ** 2)) if d < R else 0)
def back(r, s):
    x = interp([(82, 48), (90, 50.5), (100, 51.5), (146, 51.5), (160, 49), (175, 49)], r); e = halfw(r); d = edge_dist(r, abs(s)) if r > 84 else 9
    if 100 < r: x += 12 * sstep(100, 114, r) * (1 - sstep(146, 156, r)) * sstep(4.5, 7.5, d)          # hollow back of the spoke
    return x + (2 - math.sqrt(max(0, 4 - (2 - d) ** 2)) if d < 2 else 0)
def spcols(r): e = halfw(r); q = min(6.0, e * .3); return [(e - q) * t for t in (0, .18, .37, .56, .78, 1)] + [e - q * .58, e - q * .28, e - q * .08, e]
def spokes():
    """Centre and spokes as one closed casting: rows of points at one radius, columns from a spoke's middle line to its edge."""
    vs, fs = [], []
    def grid(sg, side):
        b = len(vs)
        for r, x in (BHUB if side else FHUB) + [(r, None) for r in ROWS]:
            cs = [halfw(r) * t for t in (0, .27, .53, .79, 1)] if side else spcols(r)
            for s in cs: a = s / r * sg; q = x if x is not None else (back if side else front)(r, s); vs.append((q * mm, r * sin(a) * mm, r * cos(a) * mm))
        nc = 5 if side else 10; nr = (len(vs) - b) // nc
        for i in range(nr - 1):
            for j in range(nc - 1): fs.append((b + i * nc + j, b + i * nc + j + 1, b + (i + 1) * nc + j + 1, b + (i + 1) * nc + j))
        return b, nc, nr
    for sg in (1, -1):
        (f, nf, rf), (g, ng, rg) = grid(sg, 0), grid(sg, 1); L = len(ROWS)
        for i in range(3, L - 1): p, q = f + (rf - L + i) * nf + nf - 1, g + (rg - L + i) * ng + ng - 1; fs.append((p, p + nf, q + ng, q))
        i = j = 0
        while i < nf - 1 or j < ng - 1:          # the bore's edge: triangles between the two rows
            if j == ng - 1 or (i < nf - 1 and vs[f + i + 1][1] * sg <= vs[g + j + 1][1] * sg): fs.append((f + i, f + i + 1, g + j)); i += 1
            else: fs.append((f + i, g + j + 1, g + j)); j += 1
        fs.append(tuple(range(f + (rf - 1) * nf, f + rf * nf)) + tuple(range(g + rg * ng - 1, g + (rg - 1) * ng - 1, -1)))
    base = new('sp', vs, fs, WMAT); os_ = [base] + [copy(base, 'sp', Matrix.Rotation(k * TAU / 7, 4, 'X')) for k in range(1, 7)]
    o = join(os_, 'spokes'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); print('wheel: open edges', sum(len(e.link_faces) != 2 for e in bm.edges)); bm.to_mesh(o.data); bm.free(); return xf(o, Matrix.Rotation(-AX0, 4, 'X'))
LUG = [(50 * sin(k * pi / 2), 50 * cos(k * pi / 2)) for k in range(4)]
def wheel():
    o = spokes(); rad = lambda a, r: V((0, r * sin(a), r * cos(a)))
    cut(o, [lathe([(40 * mm, 0), (40 * mm, 6.6 * mm), (48 * mm, 6.6 * mm), (54.6 * mm, 11 * mm), (54.8 * mm, 16.4 * mm), (55.4 * mm, 17 * mm), (80 * mm, 17 * mm), (80 * mm, 0)], (0, y * mm, z * mm), (1, 0, 0), 36, WMAT) for y, z in LUG])
    r_ = rim(); a = AX0 + pi; cut(r_, [cyl(V((41 * mm, 0, 0)) + rad(a, 150 * mm), V((47.5 * mm, 0, 0)) + rad(a, 182 * mm), 6 * mm, WMAT, 24), cyl(V((40.5 * mm, 0, 0)) + rad(a, 148 * mm), V((44.4 * mm, 0, 0)) + rad(a, 165 * mm), 9.5 * mm, WMAT, 28)])
    union(o, [r_]); led = lambda r: interp([(153.4, 42.3), (166.6, 47.4)], r); d = math.radians
    return [o] + [text_ring(s, 156.8, 5.6, a + d(q), led, 1.0, material=WMAT) for s, q in (('14x6JJ', -52), ('45', 51), ('JWL', 154), ('13', -155))]
def lugnut(y, z):
    c = V((0, y * mm, z * mm)); X = (1, 0, 0)
    def sect(d, rnd):               # hexagon 21 mm across flats, turned off at radius rnd
        return [c + V((d * mm, min(10.5 / cos((t + pi / 6) % (pi / 3) - pi / 6), rnd) * cos(t) * mm, min(10.5 / cos((t + pi / 6) % (pi / 3) - pi / 6), rnd) * sin(t) * mm)) for t in [TAU * i / 18 for i in range(18)]]
    dome = [(65.6, 9.4), (66.2, 8.7), (68.4, 8.5)] + [(68.4 + 8.3 * sin(t), 8.4 * cos(t)) for t in (.3, .6, .9, 1.2)] + [(76.7, 0)]
    return join([lathe([(45.5 * mm, 6.1 * mm), (45.5 * mm, 6.4 * mm), (46.6 * mm, 6.6 * mm), (48.2 * mm, 6.7 * mm), (54.5 * mm, 10.9 * mm), (55.0 * mm, 12.6 * mm), (56.6 * mm, 12.9 * mm), (57.4 * mm, 12.3 * mm), (57.4 * mm, 6.1 * mm)], c, X, 18, 'chrome', closed=True),
                 cut(loft([sect(57.0, 11.9), sect(63.6, 11.9), sect(64.7, 11.1), sect(65.6, 9.6)], 'chrome'), [cyl(c + V((.056, 0, 0)), c + V((.0670, 0, 0)), 6.1 * mm, 'zinc', 18)]), lathe([(a * mm, r * mm) for a, r in [(68.0, 0), (68.0, 6.0), (65.4, 6.0)] + dome], c, X, 20, 'chrome')])
def text_ring(s, r0, size, mid, xs, depth=.7, name='t', material='tyre'):   # raised letters bent round the side wall; mid = angle of the middle (0 = top)
    t = text(s, (0, 0, 0), size * mm, (0, 1, 0), (0, 0, 1), depth * mm / 2, material); t.data = t.data.copy()
    for v in t.data.vertices: a = v.co.y / (r0 * mm) + mid; r = r0 * mm + v.co.z; v.co = V((xs(r / mm) * mm + v.co.x, r * sin(a), r * cos(a)))
    return t
# -------- tyre 185/60R14
R0 = TYRE_R / mm; SW = [(87.0, 263), (88.6, 259), (90.6, 251.4), (91.8, 250.2), (92.6, 243), (92.7, 235), (92.6, 222), (91.8, 214), (91.9, 212), (89.6, 208.2), (87.4, 202.4), (85.6, 198.6), (84.6, 197.2), (82.4, 195.6), (80.2, 192.4), (77.6, 187), (76.1, 182), (75.2, 178.8), (73, 177.6), (62, 176.6), (59.5, 176.2)]
IN = [(59, 178), (62, 185), (74, 200), (82, 222), (81, 252), (70, 270), (40, 278)]
NARROW = YEAR < 1994 or globals().get('NARROW')          # 14 x 5 1/2 rim: alloy to 1993, steel wheel in all years
if NARROW: nar = lambda r: interp([(178, 6.35), (200, 6.0), (222, 3.4), (240, 2.0), (263, 0)], r); SW = [(a - nar(r), r) for a, r in SW]; IN = [(a - nar(r), r) for a, r in IN]          # the same tyre on a rim 1/2 in narrower: beads 12.7 mm closer together
def swx(r): return interp(sorted((b, a) for a, b in SW), r)
def crown(X): X = abs(X); return R0 - X * X / 1900 if X <= 68 else interp([(68, R0 - 2.434), (72, 285), (75.5, 282.2), (78.8, 278.4), (81.2, 274.4), (83.5, 269.8), (87, 263)], X)
def tread(n=62):
    P = TAU / n; hc = [0, 11, 11.8, 18.2, 19, 39, 39.8, 46.2, 47, 68, 76, 81.5, 87]; cols = [-x for x in hc[:0:-1]] + hc
    pr = TAU * R0 / n; rows = [(0, 0), (.5, 1), (4.0, 1), (4.5, 0), (15.8, 0), (16.2, 2), (16.8, 0)]; rows = [(d * pr / 29.3, k) for d, k in rows]
    def dep(k, X):
        a = abs(X)
        if 11.5 < a < 18.5 or 39.5 < a < 46.5: return 7.2
        if k == 1: return interp([(46, 0), (47, 6.4), (74, 6.0), (78.5, 5.4), (81.5, 4.8), (84, 3.6), (87, 0)], a) if a > 46 else 5.6 if a > 18.5 else 0
        if k == 2: return (4.2 if 18.5 < a else 5.2) if a < 40 else interp([(47, 4.2), (74, 3.4), (78.5, 2.4), (81.5, 0)], a)
        return 0
    shift = lambda X: 13 * sin(max(-1, min(1, X / 50)) * pi / 2) + X * .06
    vs, fs = [], []; m = len(cols)
    for i in range(n):
        for d, k in rows:
            for X in cols: q = dep(k, X); r = crown(X) - q * (.72 if abs(X) > 76 else 1); a = i * P + (d + shift(X)) / R0; vs.append(((X - math.copysign(q * .62, X) * (abs(X) > 76)) * mm, r * sin(a) * mm, r * cos(a) * mm))
    L = n * len(rows)
    for i in range(L):
        for j in range(m - 1): fs.append((i * m + j, i * m + j + 1, (i + 1) % L * m + j + 1, (i + 1) % L * m + j))
    o = new('tread', vs, fs, 'tyre'); fix_normals(o); return o
def tyre(size='P185/60R14  82H' if YEAR > 1990 else '185/60HR14'):
    """Tread and side walls with their print; inside it is hollow: liner 9 to 12 mm in from the outside, open towards the rim."""
    o = [tread()]; TS = 434
    for s in (1, -1):               # the side wall starts with the tread's own edge points, so that the skin is closed
        top = [(s * 87 * mm, (i * TAU / 62 + (d * TAU * R0 / 62 / 29.3 + 13 * s + 87 * s * .06) / R0)) for i in range(62) for d in (0, .5, 4.0, 4.5, 15.8, 16.2, 16.8)]; vs = [(x, 263 * sin(a) * mm, 263 * cos(a) * mm) for x, a in top]; fs = []; n2 = 62
        rows = [[(s * a * mm, r * sin(t) * mm, r * cos(t) * mm) for t in [TAU * i / n2 + top[0][1] for i in range(n2)]] for a, r in SW[1:]]; b = len(vs)
        for q in rows: vs += q
        for i in range(n2): fs += [tuple([(i * 7 + k) % TS for k in range(8)] + [b + (i + 1) % n2, b + i])]
        for j in range(len(rows) - 1): fs += [(b + j * n2 + i, b + j * n2 + (i + 1) % n2, b + (j + 1) * n2 + (i + 1) % n2, b + (j + 1) * n2 + i) for i in range(n2)]
        o.append(new('sw', vs, fs, 'tyre'))
    base = SW[-1]; a0 = [TAU * i / 62 + (13 + 87 * .06) / R0 for i in range(62)]; a1 = [TAU * i / 62 - (13 + 87 * .06) / R0 for i in range(62)]; ln = [base] + IN + [(-a, r) for a, r in IN[::-1]] + [(-base[0], base[1])]; vs, fs = [], []
    for j, (a, r) in enumerate(ln): q = j / (len(ln) - 1); vs += [(a * mm, r * sin(lerp(t0, t1, q)) * mm, r * cos(lerp(t0, t1, q)) * mm) for t0, t1 in zip(a0, a1)]
    for j in range(len(ln) - 1): fs += [(j * 62 + i, j * 62 + (i + 1) % 62, (j + 1) * 62 + (i + 1) % 62, (j + 1) * 62 + i) for i in range(62)]
    o.append(new('liner', vs, fs, 'tyre')); body = join(o, 'tyre'); bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); print('tyre: open edges', sum(len(e.link_faces) != 2 for e in bm.edges)); bm.to_mesh(body.data); bm.free(); o = [body]
    pr = lambda s, r, z, mid, dp: o.append(text_ring(s, r, z, mid, swx, dp, material='hose'))
    for mid in (0, pi): pr(size, 236, 17, mid, 1.5)
    pr('STEEL BELTED RADIAL', 236, 11, pi / 2, 1.3); pr('TUBELESS', 236, 13, -pi / 2, 1.3)
    pr('MAX. LOAD 475 kg  MAX. PRESS. 300 kPa', 219, 5, .75, .9)
    return o
C = {'fl': V(FW), 'fr': V((-FW[0], FW[1], FW[2])), 'rl': V(RW), 'rr': V((-RW[0], RW[1], RW[2]))}; W0 = T(C['fl'])
def put(objs): return [xf(o, W0) for o in objs]
def capsign(at, f=1.):               # the maker's round sign of 1992-97, raised
    q = lambda v: v * .129 * f; e_ = lambda P: [(q(x - 590) * mm, q(562 - y) * mm) for x, y in P]; cr = [(555, 470), (520, 474), (485, 495), (462, 530), (455, 575), (468, 620), (500, 653), (558, 681), (532, 640), (505, 612), (497, 585), (503, 550), (525, 515), (546, 492)]
    return plate([(20.6 * f * mm * cos(k * TAU / 44) , 16.9 * f * mm * sin(k * TAU / 44)) for k in range(44)], 1.0 * mm, (at * mm, 0, 0), (0, 1, 0), (0, 0, 1), [e_(rounded(cr, 2)), e_(rounded([(1180 - x, y) for x, y in cr], 2)), (0, q(562 - 592) * mm, 6.6 * f * mm)], WMAT, .00025)
def wheelcap():                     # cap: plastic cup pressed into the boss, grained face with the raised sign of 1992-97
    return [lathe([(a * mm, r * mm) for a, r in [(74.2, 0), (74.2, 24.4), (72, 25.2), (60, 25.2), (56, 24.6), (56, 26.3), (57.5, 26.9), (60, 26.6), (73.4, 26.6), (74.7, 26.3), (75.1, 25.6), (75.1, 0)]], axis=(1, 0, 0), seg=56, material=WMAT)] + [capsign(75.2)]
VALVE_AT = AX0 + pi
def wheels():
    part('br_wheel_fl', *put(wheel()), smooth=38)
    part('br_tyre_fl', *put(tyre()), smooth=32)
    part('br_lugnuts_fl', *put([lugnut(*p) for p in LUG]))
    part('br_cap_fl', *put(wheelcap()))
    a = VALVE_AT; d = V((0, sin(a), cos(a))); p, ax = (V((44.6 * mm, 0, 0)) + d * 164 * mm, (V((1, 0, 0)) * .30 - d * .954).normalized()) if YEAR > 1993 else (V((50.6 * mm, 0, 0)) + d * 144.5 * mm, V((1, 0, 0)))          # rubber valve, points inwards to the hub
    v = [lathe([(-9 * mm, 0), (-9 * mm, 5.6 * mm), (-6.5 * mm, 8.6 * mm), (-4.6 * mm, 8.6 * mm), (-4.2 * mm, 5.9 * mm), (.6 * mm, 5.9 * mm), (1.4 * mm, 8.0 * mm), (3.4 * mm, 7.6 * mm), (8 * mm, 5.4 * mm), (17 * mm, 4.4 * mm), (18 * mm, 0)], p, ax, 24, 'rubber'), cyl(p + ax * 17 * mm, p + ax * 21 * mm, 3.9 * mm, 'brass', 16), cyl(p + ax * 19.5 * mm, p + ax * 29 * mm, 4.7 * mm, 'black_plastic', 18, bevel=.0012)]
    part('br_valve_fl', *put(v))
    a = 1.9; nx = 0 if YEAR > 1993 else 6.35; pts = [[V(((x - nx) * mm, r * mm * sin(a + t), r * mm * cos(a + t))) for x, r in ((84.8, 187.2), (83.2, 184.6), (86, 183.4), (89.4, 184.6), (90.6, 188.4), (90.3, 192), (89.2, 192.5), (88.9, 189.6))] for t in [k * .02 - .09 for k in range(10)]]
    clip = [V(((x - nx) * mm, r * mm * sin(a + t), r * mm * cos(a + t))) for t in (-.02, .02) for x, r in ((90.6, 188), (90.6, 193.5), (87.5, 196.6), (83.6, 195.6), (83.6, 195.0), (87.2, 195.9), (90.0, 193.2), (90.0, 188))]
    part('br_weight_fl', *put([loft(pts, 'zinc'), loft([clip[:8], clip[8:]], 'steel')]))
    R = Matrix.Rotation(pi, 4, 'Z'); D = T((C['rl'] - C['fl']))
    for k, M in (('fr', R), ('rl', D), ('rr', T(V((-(RW[0] - FW[0]), RW[1], 0))) @ R)):
        for q in ('wheel', 'tyre', 'lugnuts', 'cap', 'valve', 'weight'): same(f'br_{q}_{k}', f'br_{q}_fl', M)

# ================================================================= brakes at the four corners (left side modelled, right side mirrored)
class Corner:                       # (x, a, r): x of the car in mm, angle in degrees up from the caliper's middle line, radius from the wheel axis in mm
    def __init__(c, centre, side, bolts):
        c.C = V(centre); c.s = side; bb = [(V(b) - c.C) / mm for b in bolts]; ang = [math.degrees(math.atan2(b.z, side * b.y)) for b in bb]; c.t0 = sum(ang) / 2
        c.bolts = [(b[0] / mm, a - c.t0, math.hypot(q.y, q.z)) for b, a, q in zip(bolts, ang, bb)]
    def P(c, x, a, r): t = math.radians(c.t0 + a); return V((x * mm, c.C.y + c.s * r * mm * cos(t), c.C.z + r * mm * sin(t)))
    def Q(c, x, t, r): return c.P(x, 0, r) + c.tan() * t * mm          # the same with a straight distance t along the tangent
    def tan(c): t = math.radians(c.t0); return V((0, -c.s * sin(t), cos(t)))
    def rad(c): t = math.radians(c.t0); return V((0, c.s * cos(t), sin(t)))
    def arc(c, x0, x1, r0, r1, a0, a1, material='cast_iron', n=8):
        return loft([[c.P(x0, a, r0), c.P(x1, a, r0), c.P(x1, a, r1), c.P(x0, a, r1)] for a in [lerp(a0, a1, k / n) for k in range(n + 1)]], material, 'arc')
    def cx(c, x0, x1, t, r, R, material='steel', seg=24, bev=0): return cyl(c.Q(x0, t, r), c.Q(x1, t, r), R * mm, material, seg, bevel=bev * mm)
    def lx(c, prof, t, r, material='steel', seg=40, closed=False): return lathe([(x * mm, q * mm) for x, q in prof], c.Q(0, t, r), (1, 0, 0), seg, material, closed=closed)
    def flat(c, pts, x, th, material, holes=(), bev=.5): return plate([(a * mm, b * mm) for a, b in pts], th * mm, c.Q(x, 0, 0), c.tan(), c.rad(), [tuple(v * mm for v in h) for h in holes], material, min(bev, th * .45) * mm, seg=1)
def sector(r0, r1, a0, a1, n=10):
    f = lambda r, a: (r * sin(math.radians(a)), r * cos(math.radians(a))); return [f(r0, lerp(a0, a1, k / n)) for k in range(n + 1)] + [f(r1, lerp(a1, a0, k / n)) for k in range(n + 1)]
CP = 'cast_plated'                  # calipers and brackets of an untouched 1997 car: light, slightly olive zinc plate
def blade(c, x0, x1, tab, material=CP):          # caliper finger: (radius, angle from, angle to, outer face), from the bridge inwards
    return loft([[c.P(x0, a0, r), c.P(x, a0, r), c.P(x, a1, r), c.P(x0, a1, r)] for r, a0, a1, x in tab], material)
def outer_arm(c, x0, x1, tab, material=CP):      # arm of the bracket round the outside of the pad: (angle, inner radius, outer radius)
    A = [t[0] for t in tab]; n = 26; sec = []
    for k in range(n + 1): a = lerp(A[0], A[-1], k / n); r0, r1 = interp([(t[0], t[1]) for t in tab], a), interp([(t[0], t[2]) for t in tab], a); sec.append([c.P(x0, a, r0), c.P(x1, a, r0), c.P(x1, a, r1), c.P(x0, a, r1)])
    return loft(sec, material)
class Moved(Corner):                # the same caliper nearer to the hub: everything drawn with it moves inwards along the caliper's middle line
    def __init__(c, o, d=-10): c.__dict__.update(o.__dict__); c.d = d * mm
    def P(c, x, a, r): return Corner.P(c, x, a, r) + c.rad() * c.d
    def Q(c, x, t, r): return Corner.P(c, x, 0, r) + c.rad() * c.d + c.tan() * t * mm
BIG = YEAR >= 2001 and 'CAR_SMALLBRAKES' not in os.environ          # 2001-02 with 16 in wheels, all from 2003: discs of 270 and 276 mm, calipers 7.5 and 12.5 mm further out
SMALL = YEAR < 1994                 # discs of 235 and 231 mm; only the brackets differ in reach, calipers and uprights fit both
F = Corner(SI.F_WHEEL, 1, SI.F_CALIPER_BOLTS); B = Corner(SI.R_WHEEL, -1, SI.R_CALIPER_BOLTS); X1 = V((1, 0, 0))

def disc(c, side, ro, ri, xh, xo, xi, vent):
    """xh = outer face of the hat, xo / xi = outer and inner rubbing face, ri = inner radius of the rubbing face."""
    at = (0, c.C.y, c.C.z); L = lambda p, m, seg=64: lathe([(x * mm, r * mm) for x, r in p], at, X1, seg, m, closed=True); o = []; t = 6.4 if vent else xo - xi
    hat = L([(xh - .7, 28.4), (xh - .7, ri - 9), (xh - 1.5, ri - 6.5), (xh - 5, ri - 5), (xo + 2, ri - 4), (xo - .5, ri - 1), (xo - .5, ri + 1), (xo - t + .5, ri + 1), (xo - t + .5, ri - 9), (xh - 9, ri - 12), (xh - 6.5, ri - 15), (xh - 6.5, 27.2), (xh - 1.2, 27.2)], CP); face = lathe([((xh - .85) * mm, 28.9 * mm), (xh * mm, 28.9 * mm), (xh * mm, (ri - 10) * mm), ((xh - .85) * mm, (ri - 9.2) * mm)], at, X1, 64 if vent else 62, 'steel', closed=True)
    if not vent: M = T(at) @ Matrix.Rotation(pi / 71, 4, 'X') @ T([-q for q in at]); hat, face = xf(hat, M), xf(face, M)       # so that no edge of the ring runs through the middle of a hole
    hp = lambda a, R: cyl((.60, c.C.y + .05 * sin(a), c.C.z + .05 * cos(a)), (.80, c.C.y + .05 * sin(a), c.C.z + .05 * cos(a)), R * mm, 'cast_iron', 18 if vent else 20)
    def recess(a, w, h): q = Matrix.Rotation(-a, 3, 'X'); return box(V(((xh + 1) * mm, c.C.y, c.C.z)) + q @ V((0, 0, .0515)), (4 * mm, w * mm, h * mm), CP, .0024, 2, rot=q)          # places left as cast in the turned face, with the maker's figures
    xh_ = [(a, 3.4) for a in ((pi / 4 + .40, 5 * pi / 4 + .40) if vent else (pi / 4 + .40,))] + ([] if vent else [(a, 5.6) for a in (3 * pi / 4, 7 * pi / 4)]); hl = [hp(k * pi / 2, 6.9) for k in range(4)] + [hp(a, r) for a, r in xh_]
    rc = [recess(k * pi / 2 + pi / 4, 17, 12) for k in (range(4) if vent else (0, 2))]; cut(hat, hl + rc, keep=True); o.append(hat); o.append(cut(face, [hp(k * pi / 2, 7.1) for k in range(4)] + [hp(a, r + .1) for a, r in xh_] + rc)); rr = ri + (4 if vent else 7); sk = 'cast_iron' if vent else CP
    def rub(a, b): return [L([(a - .3, ri), (a - .3, rr), (b + .3, rr), (b + .3, ri)], sk), L([(a, rr - .02), (a, ro - 1.5), (a - .8, ro - .3), (b + .8, ro - .3), (b, ro - 1.5), (b, rr - .02)], 'steel'), L([(a - .79, ro - .32), (a - .79, ro), (b + .79, ro), (b + .79, ro - .32)], 'cast_iron', 64)]
    if vent:
        o += rub(xo, xo - t) + rub(xi + t, xi); n = 36
        for k in range(n): q = Matrix.Rotation(-k * TAU / n, 3, 'X'); o.append(box(V(((xo + xi) / 2 * mm, c.C.y, c.C.z)) + q @ V((0, 0, (ri + ro - 2) / 2 * mm)), ((xo - xi - 2 * t + 1) * mm, 5 * mm, (ro - ri - 4) * mm), 'cast_iron', 0, 1, rot=q))
    else: o += rub(xo, xi)
    part('br_disc_' + side, *o)
def shield(c, side, tab, gap, holes, extra=(), flat_r=0, wing=None):          # wing: how far the plate reaches past the disc, by angle
    rows = []; n = 36 if not wing else 60
    for x, r in tab: g = gap if r > flat_r else 0; rows.append([c.P(x, g + (360 - 2 * g) * k / n, r) for k in range(n + 1)])
    if wing:
        R = [interp(wing, c.t0 + gap + (360 - 2 * gap) * k / n) for k in range(n + 1)]; rows = rows[:-1] + [[c.P(x + d * min(1, max(0, (q - tab[-1][1]) / 4)), gap + (360 - 2 * gap) * k / n, q - e) for k, q in enumerate(R)] for x, d, e in ((694, 0, 1.6), (696, 2.5, .3), (696, 9, 0))]
    o = sheet(rows, 0, CP, subdiv=0); mod(o, 'SOLIDIFY', thickness=1.2 * mm, offset=0); apply(o); fix_normals(o)
    if holes: cut(o, holes)
    part('br_shield_' + side, o, *extra)
def pads(c, side, xi, xo, r0, r1, ha, ear, wear_t, ln=0):          # ln: lining thicker by this much
    fr3 = Matrix((X1, c.tan(), c.rad())).transposed()
    for nm, x, d in (('in', xi, -1), ('out', xo, 1)):
        lin = [c.flat(f_, x + d * (4.0 + ln / 2), 7.9 + ln, 'friction', bev=.6) for f_ in (sector(r0, r1 - 1.5, -ha, -.9), sector(r0, r1 - 1.5, .9, ha))]; x += d * ln; (e0, q0), (e1, q1) = ear; back = sector(r0 - 1, r1, -ha - 1, ha + 1)
        o = lin + [c.flat(back, x + d * 10.5, 5, 'black_paint')]
        for g in (1, -1): o.append(c.flat(round_poly([(g * (e0 - 9), q0), (g * e1, q0), (g * e1, q1), (g * (e0 - 9), q1)], 1.2, 3), x + d * 10.5, 5, 'black_paint'))
        if nm == 'in':              # squealer: spring steel tongue that touches the disc when the lining is nearly gone
            w = 4.5; prof = [(13.2, r1 - 14), (13.2, r1 + 1.5), (11, r1 + 3.6), (5.5, r1 + 3.6), (2.2, r1 + .5), (2.2, r1 - 5)]
            o += [loft([[c.Q(x + d * (a + k), -wear_t + q, b + k2) for q, k, k2 in ((-w, 0, 0), (w, 0, 0), (w, .9, .35), (-w, .9, .35))] for a, b in prof], 'steel'), c.cx(x + d * 13, x + d * 15.4, -wear_t, r1 - 10, 2.6, 'steel', 14, .6)]
        part(f'br_pad_{nm}_{side}', *o)
        sh = [c.flat(sector(r0 + 2, r1 - 2, -ha + 2, ha - 2), x + d * 13.5, .7, 'zinc', [(k * 16, (r0 + r1) / 2 + 3, 3.2) for k in (-1, 1)] if nm == 'out' else (), .1)]
        for g in (1, -1): sh += [c.flat([(g * 14, r1 - 3), (g * 22, r1 - 5), (g * 22, r1 + .5), (g * 14, r1 + .5)], x + d * 13.5, .7, 'zinc', bev=.1), box(c.Q(x + d * 11.2, g * 18, r1 + .1), (5.2 * mm, 7 * mm, .8 * mm), 'zinc', .0002, 1, rot=fr3)]
        part(f'br_shim_{nm}_{side}', *sh)
def bellows(p0, p1, r, folds, material='rubber', amp=.0016, collar=.003):
    p0, p1 = V(p0), V(p1); L = (p1 - p0).length; pr = [(0, r * .55), (0, r + amp), (collar * .6, r + amp), (collar, r - amp)]
    for k in range(folds): pr += [(collar + (L - 2 * collar) * (k + .5) / folds, r + amp), (collar + (L - 2 * collar) * (k + 1) / folds, r - amp)]
    pr = pr[1:] + [(L - collar * .6, r + amp * .5), (L, r + amp * .5)]; w = min(.0011, r * .22); return lathe(pr + [(d, q - w) for d, q in pr[::-1]], p0, p1 - p0, 18, material, closed=True)
def bleeder(p, d, pid):
    d = V(d).normalized(); p = V(p)
    part(pid, cyl(p - d * .008, p + d * .003, .0042, 'zinc_yellow', 12), bolt(p + d * .003, d, .0055, 0, 'zinc_yellow', False), cyl(p + d * .003, p + d * .013, .0027, 'zinc_yellow', 12), lathe([(.0165, 0), (.0165, .0028), (.007, .0028), (.007, .0052), (.013, .0055), (.0145, .0038), (.018, .0036), (.019, .0025), (.019, 0)], p, d, 16, 'rubber'))
def banjo(p, axis, out):            # union eye clamped by a hollow bolt: p on the machined face, axis = out of the casting, out = way of the hose or pipe
    p, a, o_ = V(p), V(axis).normalized(), V(out).normalized()
    return [ring(p + a * .0008, a, .0078, .0052, .0014, 'copper', 18, .0002), ring(p + a * .0062, a, .0088, .0051, .0092, 'zinc', 20, .0008), ring(p + a * .0116, a, .0078, .0052, .0014, 'copper', 18, .0002), bolt(p + a * .0123, a, .0098, .018, 'zinc_yellow', True), cyl(p + a * .0062 + o_ * .007, p + a * .0062 + o_ * .021, .0045, 'zinc', 16)]
def brakehose(pid, p, axis, out, path, end_dir):
    """Flexible hose from the banjo at p along path to its bracket (last point); there the pipe screws in along end_dir."""
    p, a, o_ = V(p), V(axis).normalized(), V(out).normalized(); s = p + a * .0062 + o_ * .020; e = V(path[-1]); d = V(end_dir).normalized(); pts = smooth_path([s, s + o_ * .022] + [V(q) for q in path[:-1]] + [e - d * .044, e - d * .036], 6) + [e - d * .012]          # straight inside its metal end
    o = banjo(p, axis, out) + [tube(pts, .0053, 'hose', 12), cyl(s - o_ * .002, s + o_ * .020, .0066, 'zinc', 18, bevel=.0006), ring(s + o_ * .006, o_, .0071, .006, .002, 'zinc', 16, 0), ring(s + o_ * .012, o_, .0071, .006, .002, 'zinc', 16, 0)]
    o += [cyl(e - d * .032, e - d * .006, .0066, 'zinc', 18, bevel=.0006), bolt(e - d * .006, d, .0105, 0, 'zinc', False), cyl(e, e + d * .009, .0055, 'zinc', 16)]
    q = d.orthogonal().normalized(); w = d.cross(q); o.append(plate([(-.011, -.009), (.011, -.009), (.011, .009), (.0062, .009), (.0062, -.002), (-.0062, -.002), (-.0062, .009), (-.011, .009)], .0014, e + d * .0032, q, w, (), 'zinc', .0003))
    part(pid, *o)
def absensor(pid, tip, axis, wire, body, flange):
    """Wheel speed sensor: axis from the tip outwards, flange = way of its bolt."""
    t, a = V(tip), V(axis).normalized(); q = V(flange); q = (q - a * q.dot(a)).normalized(); w = a.cross(q)
    o = [cyl(t + a * .0007, t + a * .003, .0035, 'steel', 16), cyl(t + a * .003, t + a * body, .0085, 'black_plastic', 20, bevel=.0008), plate(round_poly([(-.011, -.011), (.027, -.008), (.027, .008), (-.011, .011)], .006, 5), .004, t + a * (body + .002), q, w, [(.0195, 0, .0033)], 'zinc', .0004), cyl(t + a * (body + .004), t + a * (body + .017), .0088, 'black_plastic', 20, bevel=.002), bolt(t + a * (body + .004) + q * .0195, a, .006, .016)]
    s = t + a * (body + .012); pts = smooth_path([s + w * .006, s + w * .018] + [V(x) for x in wire], 5); o += [cyl(s, s + w * .016, .0048, 'black_plastic', 16, bevel=.001), tube(pts, .0029, 'rubber', 8)]
    for k in (len(pts) // 3, 2 * len(pts) // 3): d = (pts[k + 1] - pts[k]).normalized(); o.append(cyl(pts[k] - d * .006, pts[k] + d * .006, .0052, 'rubber', 14, bevel=.001))
    e, d = pts[-1], (pts[-1] - pts[-3]).normalized(); u = d.orthogonal().normalized(); fr3 = Matrix((u, d.cross(u), d)).transposed(); o += [box(e + d * .012, (.012, .016, .026), 'grey_plastic', .0015, 2, rot=fr3), box(e + d * .022 + u * .007, (.0035, .006, .014), 'grey_plastic', .0006, 1, rot=fr3)]
    part(pid, *o)
def tonewheel(c, ro, ri, w, n=44):      # square cut teeth, as pressed on the hub
    c = V(c); q4 = lambda x, i, q, t: c + V((x, q * sin(t), q * cos(t)))
    out = [[q4(x, i, q, TAU * (i + e) / n) for i in range(n) for q, e in ((ro, -.25), (ro, .25), (ro - .0028, .27), (ro - .0028, .73))] for x in (-w / 2, w / 2)]
    inn = [[q4(x, i, ri, TAU * (i + e) / n) for i in range(n) for e in (-.25, .25, .27, .73)] for x in (w / 2, -w / 2)]
    return loft(out + inn, 'steel', 'tw', cap=False, closed=True)
def mir(ids):
    for i in ids: part(i[:-1] + 'r', mirror(PARTS[i], '_m'))

HOSE_F = V((.5090, .1300, .5000)); HOSE_R = V((.4900, 2.0880, .4650))        # where hoses meet the pipes on the body
def front_brakes():
    c = F; s = 'fl'; r2 = 104; XI, XO = 700, 720; n0 = set(PARTS); ln = 0
    if SMALL: XI, XO, ln = 701, 719, 1
    if BIG: XI, XO, ln = 699, 721, -1
    disc(c, s, 117.5 if SMALL else 135 if BIG else 127.5, 85 if BIG else 78, 750, XO, XI, True)
    hx = [cyl(V(p) - X1 * .02, V(p) + X1 * .02, .0033, 'steel', 12) for p in SI.F_SHIELD_BOLTS]; ts = V(SI.F_ABS_SENSOR)
    if YEAR >= 1999: shield_nb(c, s, hx)
    else: shield(c, s, [(670.6, 31.6), (670.6, 47), (672, 51), (684, 60), (688, 64), (689, 70), (689.4, 84), *((691, 87), (691, 112), (689.5, 115), (689.5, 124), (692, 129), (696, 131.5))] if not SMALL else [(670.6, 31.6), (670.6, 47), (672, 51), (684, 60), (688, 64), (689, 70), (689.4, 80), (691, 83), (691, 102), (689.5, 105), (689.5, 114), (692, 119), (696, 121.5)], 43, hx, [bolt(V(p) + X1 * .0013, (1, 0, 0), .006, .012) for p in SI.F_SHIELD_BOLTS], 63, [(48, 125.5), (60, 127), (75, 128.5), (90, 131), (103, 135.5), (115, 137), (130, 135), (150, 130), (170, 126.5), (185, 124.5), (196, 121.5), (330, 121.5)] if SMALL else None)          # photos of a 1993 car with the wheels off
    raw = [c.arc(683, 696.5, 60, 74, -36, 36, n=12)]; cuts = []; h = c; c = Moved(h) if SMALL else Moved(h, 7.5) if BIG else h               # bracket ("mounting support"); h holds what stays with the upright, c moves with the caliper
    for x, a, r in h.bolts:
        g = 1 if a > 0 else -1; p = h.P(683, a, r); raw += [cyl(p, p + X1 * .0135, .0125, 'cast_iron', 24), c.arc(683, 696.5, 76 if SMALL else 58.5 if BIG else 66, 146, *sorted((g * 25.5, g * 37)), n=4), c.arc(684, 744, 130, 144.5, *sorted((g * 27.4, g * 35)), n=4), c.arc(723, 744, 104, 143, *sorted((g * 28.4, g * 36.5)), n=4), c.cx(690, 745.5, g * 65.5, 122, 11.5, CP)]
        cuts += [cyl(p - X1 * .01, p + X1 * .03, .0061, 'steel', 20), c.cx(670, 716, g * 64, 121, 5.6, 'steel', 20)]
    raw.append(outer_arm(c, 733.5, 745, [(-35, 101, 126), (-31, 98, 122), (-27, 90, 107), (-22, 82, 96), (-14, 79, 92), (0, 78.5, 91), (14, 79, 92), (22, 82, 96), (27, 90, 107), (31, 98, 122), (35, 101, 126)])); cuts.append(c.cx(733, 750, 65.5, 122, 6.4, 'steel', 20))
    part('br_bracket_' + s, cast(raw, 1.5, 16, 3000, 'bracket', CP, cuts=cuts), *[bolt(h.P(683 - 9.5, a, r), (-1, 0, 0), .012, .034) for x, a, r in h.bolts], *[ring(h.P(683 - 8.2, a, r), X1, .0105, .0062, .0026, 'zinc_yellow', 24) for x, a, r in h.bolts],
         *[bellows(c.Q(673.3, g * 64, 121), c.Q(684, g * 64, 121), .0078, 3) for g in (1, -1)], lathe([(733.4 * mm, 0), (733.4 * mm, 6.3 * mm), (745.6 * mm, 6.3 * mm), (745.6 * mm, 8.6 * mm), (747.4 * mm, 8.6 * mm), (748.2 * mm, 7.6 * mm), (747.6 * mm, 5.2 * mm), (746.8 * mm, 4.6 * mm), (746.8 * mm, 2.4 * mm), (748 * mm, 1.8 * mm), (748 * mm, 0)], c.Q(0, 65.5, 122), X1, 24, 'rubber'))
    raw = [c.lx([(634, 0), (634, 22), (637, 27), (643, 31.5), (685.9, 31.5), (685.9, 0)], 0, r2, 'cast_iron', 36), c.arc(662, 748, 131, 146.6, -20.5, 20.5), c.arc(660, 684, 118, 146.6, -15, 15)]
    for g in (1, -1):
        raw += [blade(c, 735.2, 749, [(146, g * 1.5, g * 19.5, 747), (138, g * 1.5, g * 20.5, 749.5), (131, g * 2.2, g * 20, 749.5), (124, g * 4.4, g * 18.5, 749.5), (110, g * 6.8, g * 16.5, 748.5), (98, g * 8.6, g * 14.2, 746.5), (94, g * 9.6, g * 13, 745.5)]), c.cx(661, 673, g * 64, 121, 10), loft([[c.Q(x, g * 22, r) for x, r in ((661, 98), (672, 98), (672, 128), (661, 128))], [c.Q(x, g * 62, r) for x, r in ((662, 113), (672, 113), (672, 129.5), (662, 129.5))]], 'cast_iron')]
    raw += [cyl(c.Q(650, 22, 118), c.Q(650, 40, 128), .0075, 'cast_iron', 20), cyl(c.Q(650, -6, 126), c.Q(650, -6, 139), .0115, 'cast_iron', 24)]
    cuts = [c.lx([(643.5, 0), (643.5, 20), (645, 25.6), (681, 25.6), (681, 29), (690, 29), (690, 0)], 0, r2, 'cast_iron', 48), c.lx([(668, 25), (668, 28), (671.2, 28), (671.2, 25)], 0, r2, 'cast_iron', 48, True), c.arc(702, 719, 125, 150, -5, 5), cyl(c.Q(650, -6, 120), c.Q(650, -6, 142), .0051, 'cast_iron', 16)] + [c.cx(650, 690, g * 64, 121, 5.2, 'steel', 20) for g in (1, -1)]
    part('br_caliper_' + s, cast(raw, 1.4, 14, 3800, 'caliper', CP, cuts=cuts))
    part('br_piston_' + s, c.lx([(644.5, 0), (644.5, 23.6), (646.5, 25.5), (681.8, 25.5), (681.8, 24.1), (683.9, 24.1), (683.9, 25.5), (685, 25.5), (686, 24.7), (686, 20.6), (685, 19.8), (652, 19.8), (650, 18), (650, 0)], 0, r2, 'chrome', 48))
    part('br_pistonseal_' + s, c.lx([(668.2, 25.52), (668.2, 27.9), (671, 27.9), (671, 25.52)], 0, r2, 'rubber', 48, True))
    part('br_dustseal_' + s, c.lx([(682.0, 24.25), (683.7, 24.25), (683.7, 25.65), (685.5, 25.75), (685.6, 26.4), (684.4, 27.2), (685.4, 27.9), (685.4, 28.9), (681.3, 28.9), (681.3, 27.9), (683.6, 27.6), (683.5, 27.0), (684.4, 26.4), (682.0, 26.3)], 0, r2, 'rubber', 48, True))
    bleeder(c.Q(650, 38, 127), c.tan() * 18 + c.rad() * 10, 'br_bleeder_' + s); o = []
    for g in (1, -1): o += [c.cx(655, 714, g * 64, 121, 5, 'steel_polished', 20, .8), bolt(c.Q(661, g * 64, 121), (-1, 0, 0), .010, 0)]
    part('br_slidepins_' + s, *o)
    pads(c, s, XI, XO, 89 if SMALL else 82, 126.5, 24, [(51, 99), (56.8, 111)], 33, ln); o = []
    for g in (1, -1):
        for x in (689.5, 730.5): o.append(c.flat([(g * 57.6, 96.5), (g * 51.5, 96.5), (g * 51.5, 95.7), (g * 58.4, 95.7), (g * 58.4, 114), (g * 62, 117), (g * 61.4, 117.7), (g * 57.6, 114.4)], x, 12, 'zinc_yellow', bev=.1))
    part('br_padclips_' + s, *o)
    brakehose('br_hose_' + s, c.Q(650, -6, 139), c.rad(), V((-.75, 0, .66)), [(.606, .150, .345), (.560, .163, .400), HOSE_F], (0, 0, 1))
    if not ABS: return mir(sorted(set(PARTS) - n0))
    x, ri, w = SI.F_ABS_RING; part('br_absring_' + s, tonewheel((x, 0, WHEEL_Z), .0418, ri, w))
    absensor('br_abssensor_' + s, ts + V((0, -.0075, .0065)), V((-.25, -.70, .67)), [(.640, -.055, .372), (.603, -.045, .440), (.585, -.010, .480), (.576, .020, .520)], .020, (1, 0, -.1))
    mir(sorted(set(PARTS) - n0))

def rear_brakes():
    c = B; s = 'rl'; r2 = 98; XI, XO = 709.5, 718.5; n0 = set(PARTS); y0, z0 = c.C.y, c.C.z
    disc(c, s, 115.5 if SMALL else 138 if BIG else 125.5, 73 if SMALL else 94 if BIG else 82, 760, XO, XI, False)
    if BIG: shield(c, s, [(713, 43.2), (706, 43.6), (705.4, 45), (705, 52), (702, 58), (699, 72), (698.4, 90), (700, 94), (700, 128), (699, 131), (699, 136), (702, 140.5), (705, 142)], 44, [], [], 57)
    else: shield(c, s, [(713, 43.2), (706, 43.6), (705.4, 45), (705, 52), (702, 58), (699, 72), (698.4, 90), (700, 94), (700, 116), (699, 119), (699, 124), (702, 128.5), (705, 130)] if not SMALL else [(713, 43.2), (706, 43.6), (705.4, 45), (705, 52), (702, 58), (699, 70), (698.4, 84), (700, 87), (700, 106), (699, 109), (699, 114), (702, 118.5), (705, 120)], 44, [], [], 57)
    raw = [c.arc(690, 702, 60, 73, -35, 35, n=12)]; cuts = []; P1, P2 = (62, 117), (-62, 117); h = c; c = Moved(h) if SMALL else Moved(h, 12.5) if BIG else h
    for x, a, r in h.bolts:
        g = 1 if a > 0 else -1; p = h.P(690, a, r); raw += [cyl(p, p + X1 * .012, .0115, 'cast_iron', 24), c.arc(690, 702, 72 if SMALL else 49.5 if BIG else 62, 142, *sorted((g * 23, g * 34)), n=4), c.arc(690, 738, 128.6, 142, *sorted((g * 24.6, g * 33.5)), n=4), c.arc(722, 738, 106, 142, *sorted((g * 25.6, g * 33.5)), n=4)]
        cuts.append(cyl(p - X1 * .01, p + X1 * .03, .0051, 'steel', 20))
    cuts.append(c.cx(680, 712, *P2, 5.0, 'steel', 20))
    part('br_bracket_' + s, cast(raw, 1.5, 16, 2200, 'bracket', CP, cuts=cuts), bellows(c.Q(676.3, *P2), c.Q(690.5, *P2), .0084, 3), bellows(c.Q(684.3, *P1), c.Q(690.5, *P1), .0096, 2), *[bolt(h.P(690 - 9.3, a, r), (-1, 0, 0), .010, .030) for x, a, r in h.bolts], *[ring(h.P(690 - 8.0, a, r), X1, .009, .0052, .0024, 'zinc_yellow', 24) for x, a, r in h.bolts])
    raw = [c.lx([(633, 0), (633, 17), (636, 21), (640, 22), (692, 22.5), (692, 0)], 0, r2, 'cast_iron', 36), c.arc(660, 746, 128.8, 142.4, -18, 18), c.arc(656, 688, 112, 142, -13, 13), c.cx(645, 684, *P1, 12), c.cx(655, 676, *P2, 10)]
    for g, (t, r) in ((1, P1), (-1, P2)):
        raw += [blade(c, 733.6, 746, [(142, g * .6, g * 17.5, 744), (134, g * .6, g * 18.5, 746.5), (128, g * 2.6, g * 18.5, 746.5), (121, g * 6.4, g * 18, 746.5), (108, g * 7.2, g * 17, 746.5), (96, g * 7.4, g * 16, 745.5), (90, g * 8.4, g * 15, 744.5)]), loft([[c.Q(x, g * 14, r_) for x, r_ in ((658, 92), (674, 92), (674, 122), (658, 122))], [c.Q(x, t, r_) for x, r_ in ((659, 108), (673, 108), (673, 126), (659, 126))]], 'cast_iron')]
    raw += [cyl(c.Q(642, -20, r2), c.Q(642, 31, r2), .0135, 'cast_iron', 24), cyl(c.Q(652, -20, 112), c.Q(652, -32, 119), .0070, 'cast_iron', 20), cyl(c.Q(662, -4, 118), c.Q(662, -4, 137), .0110, 'cast_iron', 24), c.cx(634, 650, -18, 112, 9)]
    cuts = [c.lx([(650.6, 0), (650.6, 13), (652.4, 15.95), (686, 15.95), (686, 19.4), (695, 19.4), (695, 0)], 0, r2, 'cast_iron', 40), c.lx([(674, 15.5), (674, 18), (677, 18), (677, 15.5)], 0, r2, 'cast_iron', 40, True), cyl(c.Q(642, -14, r2), c.Q(642, 40, r2), .0082, 'cast_iron', 20), c.cx(640, 651.2, 0, r2, 5, 'steel', 16), c.cx(640, 700, *P1, 7.4, 'steel', 20), c.cx(640, 690, *P2, 6.4, 'steel', 20), cyl(c.Q(662, -4, 110), c.Q(662, -4, 141), .0051, 'cast_iron', 16), cyl(c.Q(662, -4, 137), c.Q(662, -4, 152), .0103, 'cast_iron', 24), c.arc(706, 721, 120, 146, -4, 4)]
    part('br_caliper_' + s, cast(raw, 1.4, 14, 3800, 'caliper', CP, cuts=cuts))
    part('br_piston_' + s, c.lx([(684, 0), (683, 5.65), (668, 5.65), (667, 7.5), (667, 13.3), (653.6, 13.6), (653, 14.2), (655, 15.85), (687.2, 15.85), (687.2, 14.6), (689.4, 14.6), (689.4, 15.85), (694.4, 15.85), (695.4, 15), (695.4, 0)], 0, r2, 'chrome', 40))
    part('br_pistonseal_' + s, c.lx([(674.2, 15.87), (674.2, 17.9), (676.8, 17.9), (676.8, 15.87)], 0, r2, 'rubber', 40, True))
    part('br_dustseal_' + s, c.lx([(687.4, 14.75), (689.2, 14.75), (689.2, 16.0), (692.6, 16.1), (692.8, 16.9), (690.6, 17.6), (691, 18.3), (691, 19.3), (686.2, 19.3), (686.2, 18.3), (689.6, 17.9), (689.6, 17.2), (691.4, 16.75), (687.4, 16.6)], 0, r2, 'rubber', 40, True))
    # parking brake inside: lever shaft with a pocket off its middle -> push rod -> spindle whose thread carries the piston
    th = [(660, 0), (660, 7.4), (663, 7.4), (663.4, 5.2)] + [q for k in range(8) for q in ((664 + k * 2.2, 5.5), (665.1 + k * 2.2, 4.5))] + [(682.6, 4.6), (682.6, 0)]
    part('br_pb_spindle_' + s, c.lx(th, 0, r2, 'steel', 18), ring(c.Q(661.5, 0, r2), X1, .0091, .0070, .0026, 'rubber', 28), ring(c.Q(664.2, 0, r2), X1, .0128, .0078, .0014, 'steel_dark', 28), tonewheel(c.Q(658.6, 0, r2), .0092, .0050, .0028, 18))
    part('br_pb_pushrod_' + s, c.lx([(644.5, 0), (645, 1.8), (646.5, 2.9), (657.6, 2.9), (659, 1.8), (659.4, 0)], 0, r2, 'steel_polished', 18))
    part('br_pb_adjuster_' + s, c.cx(638, 660, -6.6, r2 + 8.4, 2.6, 'steel', 16, .4), tonewheel(c.Q(658.6, -6.6, r2 + 8.4), .0056, .0020, .0028, 10), bolt(c.Q(632.5, -18, 112), (-1, 0, 0), .010, .010, 'zinc_yellow'))
    tn, U, W_ = c.tan(), X1, c.rad(); lv = lambda t: c.Q(642, t, r2)
    pl = plate([(a * mm, b * mm) for a, b in round_poly([(-10, -10), (9, -9), (9, 9), (-10, 10), (-36, 6), (-36, -8)], [6, 6, 6, 6, 6, 6], 5)], .0045, lv(36), U, W_, [(-30.5 * mm, -1 * mm, 3 * mm)], 'zinc_yellow', .0006)
    part('br_pb_lever_' + s, cut(cyl(lv(-13), lv(38), .0079, 'steel', 24, bevel=.0006), [cyl(c.Q(650, 0, r2), c.Q(643.6, 0, r2), .0033, 'steel', 12)]), pl, lathe([(0, .0085), (0, .0125), (.002, .0125), (.003, .010), (.005, .0098), (.005, .0082)], lv(30.5), tn, 24, 'rubber', closed=True), nut(lv(38), tn, .008))
    n = 60; coil = [lv(45 + 5.5 * k / n) + (U * cos(TAU * 2.5 * k / n + 1) + W_ * sin(TAU * 2.5 * k / n + 1)) * .0118 for k in range(n + 1)]
    part('br_pb_lspring_' + s, tube([lv(38.5) + U * -.024 + W_ * .015, lv(41) + U * -.012 + W_ * .014] + coil + [coil[-1] + U * .016 - W_ * .006, coil[-1] + U * .020 - W_ * .006 - tn * .030], .0011, 'steel', 8))
    pl = plate([(a * mm, b * mm) for a, b in round_poly([(4, 4), (16, 4), (16, 30), (-12, 50), (-20, 50), (-20, 40), (4, 24)], 4, 3)], .0035, c.Q(628, 26.5, 98), U, W_, [(10 * mm, 10 * mm, 4.2 * mm)], 'zinc_yellow', .0006)
    tab = plate(round_poly([(-.013, -.012), (.012, -.012), (.012, .012), (-.013, .012)], .006, 4), .0035, c.Q(611.5, 36, 144), U, tn, [(0, 0, .0062)], 'zinc_yellow', .0006)
    part('br_pb_cablebracket_' + s, pl, tab, bolt(c.Q(638, 28.3, 108), tn, .008, .010))
    bleeder(c.Q(652, -31, 118.4), c.tan() * -12 + c.rad() * 7, 'br_bleeder_' + s)
    part('br_slidepins_' + s, c.cx(640, 700, *P1, 7.0, 'steel_polished', 24, 1), c.cx(657, 712, *P2, 4.8, 'steel_polished', 20, .8), bolt(c.Q(655, *P2), (-1, 0, 0), .010, 0), lathe([(0, 0), (0, .0115), (.004, .0122), (.006, .0122), (.006, 0)], c.Q(640, *P1), X1, 20, 'rubber'))
    pads(c, s, XI, XO, 86, 124, 20.5, [(42, 100), (48, 110)], 28); o = []
    for g in (1, -1):
        for x in (699, 728): o.append(c.flat([(g * 49, 97.5), (g * 44, 97.5), (g * 44, 96.7), (g * 49.8, 96.7), (g * 49.8, 113), (g * 53, 116), (g * 52.4, 116.7), (g * 49, 113.4)], x, 11, 'zinc_yellow', bev=.1))
    ms = [c.Q(x, t, r) for x, t, r in ((702, -16, 122), (702, -16, 127), (706, -12, 127.6), (714, -4, 127.4), (722, 4, 127.6), (726, 14, 127), (726, 16, 122))]; o.append(tube(smooth_path(ms, 5), .0009, 'steel', 8))
    part('br_padclips_' + s, *o)
    brakehose('br_hose_' + s, c.Q(662, -4, 137), c.rad(), V((-.8, 0, .6)), [(.600, 2.118, .345), (.555, 2.105, .392), HOSE_R], (0, 0, 1))
    if not ABS: return mir(sorted(set(PARTS) - n0))
    ts = V(SI.R_ABS_SENSOR); absensor('br_abssensor_' + s, ts, (-.35, 0, 1), [(.610, 2.250, .412), (.560, 2.200, .440), (.520, 2.150, .455), (.490, 2.130, .480)], .020, (0, 1, 0))
    part('br_absring_' + s, tonewheel((ts.x, y0, z0), .0553, .0450, .009))
    mir(sorted(set(PARTS) - n0))
# ================================================================= pedal force to pressure: booster, master cylinder, valve
YF = FIREWALL_Y; BX, BZ = .410, .640; YM = YF - .118                    # booster axis; its rear face on the firewall, its front face carries the master cylinder
BP = (BX, .470, BZ)                 # clevis pin of the brake pedal
def ly(prof, x, z, material, seg=40, closed=False): return lathe([(y, q) for y, q in prof], (x, 0, z), (0, 1, 0), seg, material, closed=closed)
def shift(ids, d):                  # finished parts moved together
    for i in ids: PARTS[i].matrix_basis = T(d) @ PARTS[i].matrix_basis
def pipe(path, r=.0024, bend=.014, material='steel_dark', nuts=(), seg=8):
    """Hard line with rounded bends; nuts = ends (0, -1) that carry a flare nut."""
    P = [V(p) for p in path]; o = [tube(fillet_path(P, bend, 4), r, material, seg)]
    for k in nuts:
        p, d = (P[0], (P[1] - P[0]).normalized()) if k == 0 else (P[-1], (P[-2] - P[-1]).normalized()); u = d.orthogonal().normalized(); w = d.cross(u)
        o += [cyl(p - d * .006, p + d * .001, .0048, 'zinc_yellow', 14), loft([[p + d * h + (u * cos(TAU * i / 6) + w * sin(TAU * i / 6)) * .0058 for i in range(6)] for h in (.001, .012)], 'zinc_yellow'), cyl(p + d * .012, p + d * .0155, .0040, 'zinc_yellow', 14)]
    return o
def booster():
    fs = [(YM, .020), (YM, .048), (YM + .004, .056), (YM + .009, .062), (YM + .011, .084), (YM + .016, .094), (YM + .027, .0995), (YM + .055, .101), (YM + .0595, .101), (YM + .0605, .1030), (YM + .0635, .1030), (YM + .0635, .1005), (YM + .055, .0995), (YM + .028, .098), (YM + .0175, .0925), (YM + .0125, .083), (YM + .0105, .061), (YM + .0055, .055), (YM + .0015, .047), (YM + .0015, .020)]
    st = [m for g in (1, -1) for m in (cyl((BX + g * .038, YM - .020, BZ), (BX + g * .038, YM + .002, BZ), .004, 'zinc_yellow', 14), nut((BX + g * .038, YM - .0115, BZ), (0, -1, 0), .008))]
    vp = V((BX + .052, YM + .012, BZ + .052)); nip = [ring(vp + V((0, -.002, 0)), (0, 1, 0), .013, .006, .006, 'rubber', 24), tube(fillet_path([vp + V((0, .003, 0)), vp + V((0, -.018, 0)), vp + V((0, -.018, .030))], .008), .0052, 'black_plastic', 14, wall=.0015), cyl(vp + V((0, -.018, .012)), vp + V((0, -.018, .015)), .0072, 'black_plastic', 16)]
    lb = loft([[V((BX + r * sin(a), y, BZ + r * cos(a))) for y, r in ((YM + .0305, .1004), (YM + .0480, .1012), (YM + .0480, .1015), (YM + .0305, .1007))] for a in [lerp(-.02, .28, k / 8) for k in range(9)]], 'label_white')          # small paper label on top of the shell; its print cannot be read on the photos
    part('br_booster_front', ly(fs, BX, BZ, 'black_paint', 72, True), *st, *nip, lb)
    rs = [(YF, .0235), (YF, .058), (YF - .005, .064), (YF - .010, .074), (YF - .015, .089), (YF - .028, .0975), (YF - .050, .0985), (YF - .050, .1045), (YF - .0565, .1045), (YF - .0565, .1035), (YF - .0518, .1035), (YF - .0515, .0970), (YF - .029, .0960), (YF - .0165, .0878), (YF - .0112, .0732), (YF - .006, .0626), (YF - .0015, .057), (YF - .0015, .0235)]
    crimp = [box(V((BX, YM + .0635, BZ)) + V((cos(a), 0, sin(a))) * .1062, (.012, .008, .0016), 'black_paint', .0004, 1, rot=Matrix.Rotation(-a + pi / 2, 3, 'Y')) for a in [TAU * k / 12 for k in range(12)]]
    part('br_booster_rear', ly(rs, BX, BZ, 'black_paint', 72, True), ly([(YF, .0235), (YF + .012, .0225), (YF + .012, .0215), (YF - .002, .0215)], BX, BZ, 'black_paint', 40, True), *crimp, *[m for a in (1, -1) for b in (1, -1) for m in (cyl((BX + a * .038, YF - .002, BZ + b * .040), (BX + a * .038, YF + .022, BZ + b * .040), .004, 'zinc_yellow', 12), nut((BX + a * .038, YF + .0078, BZ + b * .040), (0, 1, 0), .008))])
    part('br_booster_gasket', plate(round_poly([(-.052, -.054), (.052, -.054), (.052, .054), (-.052, .054)], .012, 4), .0014, (BX, YF + .0009, BZ), (1, 0, 0), (0, 0, 1), [(a * .038, b * .040, .0045) for a in (1, -1) for b in (1, -1)] + [(0, 0, .0245)], 'gasket', .0002))
    yd = YF - .030
    part('br_booster_diaphragm', ly([(YF - .0520, .1029), (YF - .0520, .0962), (yd + .0005, .0950), (yd + .0055, .0912), (yd + .004, .0868), (yd + .001, .083), (yd + .001, .024), (yd - .0008, .024), (yd - .0008, .0838), (yd + .0024, .0875), (yd + .0037, .0910), (yd - .0005, .0938), (YF - .0525, .0948), (YF - .0543, .0962), (YF - .0543, .1029)], BX, BZ, 'rubber', 64, True), ly([(yd - .001, .024), (yd - .001, .081), (yd - .003, .083), (yd - .005, .083), (yd - .0045, .081), (yd - .0024, .080), (yd - .0024, .060), (yd - .005, .056), (yd - .005, .046), (yd - .0024, .043), (yd - .0024, .024)], BX, BZ, 'zinc', 64, True))
    part('br_booster_valvebody', ly([(yd - .014, 0), (yd - .014, .017), (yd - .008, .0235), (yd + .001, .0245), (yd + .001, .0195), (YF + .022, .0193), (YF + .022, .0150), (yd + .012, .0150), (yd + .010, .010), (yd + .002, .010), (yd + .002, 0)], BX, BZ, 'black_plastic', 40), ring((BX, YF + .006, BZ), (0, 1, 0), .0214, .0194, .006, 'rubber', 36))
    part('br_booster_valve', ly([(yd + .003, 0), (yd + .003, .0088), (yd + .010, .0088), (yd + .012, .006), (yd + .020, .006), (yd + .022, .0085), (yd + .026, .0085), (yd + .026, .0046), (yd + .0100, .0046), (yd + .0098, 0)], BX, BZ, 'zinc', 28), ly([(yd + .0262, .005), (yd + .0262, .0125), (yd + .029, .0130), (yd + .036, .011), (yd + .044, .0140), (yd + .048, .0145), (yd + .048, .012), (yd + .037, .009), (yd + .030, .0105), (yd + .028, .005)], BX, BZ, 'rubber', 28, True), spring((BX, yd + .030, BZ), (BX, yd + .046, BZ), .0075, .0011, 4, seg=6))
    part('br_booster_spring', spring((BX, YM + .012, BZ), (BX, yd - .0035, BZ), .036, .0032, 3.4, 'steel', 8))
    part('br_booster_rod', ly([(yd - .0149, 0), (yd - .0149, .0125), (yd - .017, .0125), (yd - .018, .0045), (YM - .004, .0045), (YM - .004, .0032), (YM - .013, .0032), (YM - .0145, 0)], BX, BZ, 'steel', 24), ly([(yd - .0148, 0), (yd - .0148, .0125), (yd - .0141, .0125), (yd - .0141, 0)], BX, BZ, 'rubber', 24), nut((BX, YM - .002, BZ), (0, 1, 0), .0055))
    yp = BP[1]; fk = [plate(round_poly([(-.0165, -.009), (.014, -.009), (.014, .009), (-.0165, .009)], .005, 4), .003, (BX + g * .0095, yp - .003, BZ), (0, 1, 0), (0, 0, 1), [(.003, 0, .0041)], 'zinc_yellow', .0005) for g in (1, -1)]
    part('br_booster_inrod', cyl((BX, yd + .0102, BZ), (BX, yp - .0175, BZ), .0042, 'zinc_yellow', 16), nut((BX, yp - .0290, BZ), (0, 1, 0), .008), *fk, box((BX, yp - .0175, BZ), (.022, .004, .016), 'zinc_yellow', .001, 1), cyl((BX - .013, yp, BZ), (BX + .014, yp, BZ), .0040, 'steel', 16), cyl((BX + .012, yp, BZ), (BX + .014, yp, BZ), .0065, 'steel', 16), tube([(BX - .0118, yp - .001, BZ + .007), (BX - .0118, yp, BZ - .008), (BX - .0118, yp + .006, BZ - .010), (BX - .0118, yp + .007, BZ + .004)], .0008, 'steel', 6),
         bellows((BX, YF + .0135, BZ), (BX, YF + .040, BZ), .0222, 4))
def master():
    n0 = set(PARTS); x, z = BX, BZ; Rb = .0111; dy = YF - .380; YM = .262           # drawn for a firewall at y 0.380, moved into place at the end
    raw = [ly([(.116, 0), (.116, .0125), (.119, .0150), (YM - .008, .0165), (YM, .0165), (YM, 0)], x, z, 'cast_alu', 32), plate(round_poly([(-.050, -.010), (-.022, -.024), (.022, -.024), (.050, -.010), (.050, .010), (.022, .024), (-.022, .024), (-.050, .010)], .008, 4), .009, (x, YM - .0045, z), (1, 0, 0), (0, 0, 1), (), 'cast_alu', .001)]
    raw += [cyl((x, y, z), (x, y, z + .026), .0125, 'cast_alu', 24) for y in (.188, .224)] + [cyl((x, .132, z), (x - .0215, .132, z + .006), .0100, 'cast_alu', 24), cyl((x, .132, z), (x, .132, z + .0185), .0100, 'cast_alu', 24), cyl((x, .212, z), (x - .0225, .212, z), .0100, 'cast_alu', 24), box((x, .206, z + .012), (.012, .050, .024), 'cast_alu', .003, 2), cyl((x, .178, z - .010), (x, .178, z - .0215), .0065, 'cast_alu', 18), box((x + .016, .206, z + .018), (.012, .012, .010), 'cast_alu', .002, 1)]
    cuts = [ly([(.121, 0), (.121, .0085), (.124, Rb), (YM - .006, Rb), (YM - .006, .0125), (YM + .002, .0125), (YM + .002, 0)], x, z, 'cast_alu', 36)] + [cyl((x, y, z + .006), (x, y, z + .030), .0075, 'cast_alu', 20) for y in (.188, .224)] + [cyl((x, .132, z), (x - .029, .132, z + .0081), .0050, 'cast_alu', 14), cyl((x, .212, z), (x - .030, .212, z), .0050, 'cast_alu', 14)] + ([] if ABS else [cyl((x, .132, z + .004), (x, .132, z + .026), .0050, 'cast_alu', 14)]) + [cyl((x + g * .038, YM - .012, z), (x + g * .038, YM + .004, z), .0045, 'cast_alu', 16) for g in (1, -1)]
    part('br_mc_body', cast(raw, 1.1, 5, 3800, 'mc', 'cast_alu', cuts)); part('br_mc_stopbolt', bolt((x, .178, z - .0215), (0, 0, -1), .006, .012)); part('br_mc_circlip', ring((x, YM - .0072, z), (0, 1, 0), .0112, .0088, .0012, 'steel', 28))
    cup = lambda y, d: ly([(y, .0070), (y, .0108), (y + d * .0045, .01085), (y + d * .005, .0100), (y + d * .0015, .0085), (y + d * .0015, .0070)], x, z, 'rubber', 28, True)
    part('br_mc_piston2', ly([(.160, 0), (.160, .0062), (.165, .0062), (.1652, .0104), (.168, .0106), (.169, .0072), (.183, .0072), (.184, .0106), (.187, .0106), (.187, .0072), (.192, .0072), (.192, 0)], x, z, 'steel', 28), cup(.1648, -1), cup(.1875, 1), spring((x, .1235, z), (x, .1605, z), .0082, .0014, 6, seg=6))
    part('br_mc_piston1', ly([(.212, 0), (.212, .0062), (.2165, .0062), (.217, .0104), (.219, .0106), (.220, .0072), (.241, .0072), (.242, .0106), (.2545, .0106), (.2545, .0060), (.2475, .0045), (.2475, 0)], x, z, 'steel', 28), cup(.2165, -1), cup(.2405, 1), spring((x, .1935, z), (x, .2125, z), .0082, .0014, 4.5, seg=6))
    zr = z + .031; zt = zr + .066; yc = .206; at = (x, yc, 0); L = lambda p, m, seg=56, cl=True: lathe([(a, b) for a, b in p], at, (0, 0, 1), seg, m, closed=cl)
    part('br_mc_grommets', *[lathe([(z + .0205, .0050), (z + .0205, .0073), (z + .0262, .0074), (z + .0266, .0105), (z + .0295, .0102), (z + .0295, .0050)], (x, y, 0), (0, 0, 1), 24, 'rubber', closed=True) for y in (.188, .224)])
    part('br_mc_reservoir', L([(zr, 0), (zr, .0255), (zr + .002, .0282), (zr + .006, .0296), (zr + .030, .0315), (zr + .034, .0332), (zt - .006, .0345), (zt - .006, .0365), (zt - .004, .0365), (zt - .004, .0340), (zt, .0340), (zt, .0320), (zr + .035, .0314), (zr + .031, .0296), (zr + .007, .0276), (zr + .003, .0258), (zr + .002, 0)], 'natural_plastic', cl=False), *[ring((x, y, (z + .0135 + zr + .001) / 2), (0, 0, 1), .0050, .0034, zr + .001 - z - .0135, 'natural_plastic', 18, .0003) for y in (.188, .224)], *[box((x - rr_, yc, h), (.0010, .020, .0008), 'natural_plastic', 0, 1) for h, rr_ in ((zr + .026, .0314), (zr + .053, .0342))], text('MAX', (x - .0344, yc, zr + .0565), .0045, (0, -1, 0), (0, 0, 1), .0002, 'black_plastic'), text('MIN', (x - .0318, yc, zr + .0290), .0045, (0, -1, 0), (0, 0, 1), .0002, 'black_plastic'))
    part('br_mc_fluid', L([(zr + .003, 0), (zr + .003, .0254), (zr + .007, .0272), (zr + .031, .0292), (zr + .035, .0310), (zr + .044, .0312), (zr + .044, .0265), (zr + .0346, .0265), (zr + .0346, .0095), (zr + .044, .0095), (zr + .044, 0)], 'fluid_brake', 40, False))
    n = 60
    capo = [L([(zt + .0098, 0), (zt + .0098, .0290), (zt + .0085, .0350), (zt - .005, .0350), (zt - .005, .0372), (zt + .009, .0372), (zt + .0115, .0350), (zt + .012, .0300), (zt + .0112, .0290), (zt + .0112, 0)], 'black_plastic', 60, False)] + [box(V((x, yc, zt + .002)) + V((cos(a), sin(a), 0)) * .0374, (.0016, .0022, .0125), 'black_plastic', 0, 1, rot=Matrix.Rotation(a, 3, 'Z')) for a in [TAU * k / n for k in range(n)]]
    part('br_mc_cap', *capo, text('USE ONLY DOT 3 FLUID', (x, yc + .004, zt + .0114), .0036, (-1, 0, 0), (0, -1, 0), .0003, 'black_plastic'), text('CLEAN CAP BEFORE REMOVING', (x, yc - .006, zt + .0114), .0028, (-1, 0, 0), (0, -1, 0), .0003, 'black_plastic'))
    part('br_mc_capseal', L([(zt + .0001, .0200), (zt + .0001, .0335), (zt + .0008, .0335), (zt + .0018, .0200)], 'rubber', 40), L([(zt - .012, .008), (zt - .012, .0195), (zt + .0005, .0205), (zt + .0005, .0190), (zt - .011, .0182), (zt - .011, .008)], 'rubber', 32))
    zf = zr + .044; part('br_mc_float', L([(zf - .009, .010), (zf - .009, .026), (zf + .003, .026), (zf + .003, .010)], 'white_plastic', 32), box((x + .018, yc, zf - .012), (.010, .008, .006), 'steel_dark', .0008, 1))
    c0 = V((x + .030, yc + .010, zr + .004)); w = smooth_path([c0 + V((.012, 0, 0)), c0 + V((.026, .004, .006)), c0 + V((.036, .012, .030)), c0 + V((.040, .016, .050))], 8)
    part('br_mc_levelsensor', box(c0 - V((.004, 0, .001)), (.030, .009, .007), 'black_plastic', .0012, 2), tube(w, .0022, 'rubber', 8), box(w[-1] + V((0, 0, .010)), (.013, .010, .022), 'black_plastic', .0012, 2), box(w[-1] + V((.007, 0, .014)), (.003, .005, .012), 'black_plastic', .0005, 1))
    # proportioning valve on its holder, beside the reservoir
    px, py, pz = .343, .228, z + .038
    raw = [box((px, py, pz), (.046, .020, .030), 'cast_alu', .003, 2)] + [cyl((px + g * .013, py, pz - .021), (px + g * .013, py, pz + .021), .0088, 'cast_alu', 24) for g in (1, -1)] + [cyl((px - .020, py - .001, pz + .001), (px - .040, py - .001, pz + .001), .0092, 'cast_alu', 24)]
    hold = hold_nb(px, py, pz) if YEAR >= 1999 else plate(round_poly([(-.030, -.012), (.020, -.012), (.034, -.028), (.046, -.028), (.046, -.012), (.026, .012), (-.030, .012)], .004, 4), .0025, (px, py + .0128, pz), (1, 0, 0), (0, 0, 1), [(-.010, 0, .0035)], 'zinc_yellow', .0004)
    part('br_pbv', cast(raw, 1.0, 5, 1700, 'pbv', 'cast_alu', [cyl((px + g * .013, py, pz + s_ * .012), (px + g * .013, py, pz + s_ * .024), .0049, 'cast_alu', 14) for g in (1, -1) for s_ in (1, -1)]), bolt((px - .0405, py - .001, pz + .001), (-1, 0, 0), .010, .004), bolt((px - .010, py - .0102, pz), (0, -1, 0), .006, .020), hold, box((px + .046, py + .0185, pz - .020), (.0025, .014, .016), 'zinc_yellow', .0004, 1), bolt((px + .0475, py + .019, pz - .020), (1, 0, 0), .006, .006))
    part('br_pbv_valve', *[lathe([(px - .016 + k * .016, 0), (px - .016 + k * .016, .004), (px - .012 + k * .016, .0058), (px - .006 + k * .016, .0058), (px - .004 + k * .016, .003), (px - .001 + k * .016, 0)], (0, py, pz), X1, 20, 'steel') for k in (0, 1)], spring((px - .036, py, pz), (px - .017, py, pz), .0050, .0011, 6, seg=6))
    Pn = lambda g, s_: V((px + g * .013, py, pz + s_ * .021))
    a = V((x - .0215, .132, z + .006)); da = V((-.963, 0, .269)); part('br_pipe_mc_front', *pipe([a, a + da * .024, *([(x - .053, .152, z + .002), (x - .053, .200, z - .004), (px - .013, .213, z - .006)] if YEAR >= 1999 else [(x - .062, .150, z + .004), (px - .013, .170, z - .006)]), (px - .013, py, z - .008), Pn(-1, -1)], nuts=(0, -1), bend=.009))          # from 1999 round the washer pump of cars with ABS
    b = V((x - .0225, .212, z)); part('br_pipe_mc_rear', *pipe([b, b + V((-.026, 0, 0)), (px + .013, .218, z - .006), (px + .013, py, z - .004), Pn(1, -1)], nuts=(0, -1), bend=.009))
    shift(set(PARTS) - n0, (0, dy, 0)); return Pn(-1, 1) + V((0, dy, 0)), Pn(1, 1) + V((0, dy, 0))
def hosebracket_f(c):              # front hose: a strip down the rear wall of the spring tower with a shelf at its foot that holds the hose end (photo of a 2001 car from below); behind the tower the wheel clears it at full lock and full bump
    n = V((0, .994, .1094)); t = V((1, 0, 0)); u = V((0, -.1094, .994)); z0 = c.z + .0012; w = V((.4890, .1165 + .11 * (.53 - z0) + .0014, z0)); hx, hy = c.x - w.x, c.y - w.y
    shelf = plate(round_poly([(-.008, -.001), (.008, -.001), (hx + .011, hy - .010), (hx + .011, hy + .011), (hx - .011, hy + .011), (-.008, .008)], .0025, 3), .002, w, t, (0, 1, 0), [(hx, hy, .0062)], 'zinc_yellow', .0003)
    strip = plate(round_poly([(-.008, 0), (.008, 0), (.008, .072), (-.008, .072)], .003, 3), .002, w - u * .001, t, u, [(0, .058, .0042)], 'zinc_yellow', .0003)
    clip_ = plate(round_poly([(-.010, -.009), (.010, -.009), (.010, .009), (-.010, .009)], .002, 2), .0014, V((c.x, c.y, z0 + .0022)), t, (0, 1, 0), [(0, 0, .0062)], 'steel', .0003)
    return [shelf, strip, clip_, bolt(w + u * .057 + n * .001, n, .008, .012)]
# ================================================================= ABS unit (as on the 1995 bay photo): block with three outlets, relay box behind it
def abs_ecu():
    """Computer, behind the passenger seat, low on the leaning rear bulkhead; local x = outboard (socket), y = out of the bulkhead, z = up its slope."""
    c = V((0, 0, 0)); S, C = sin(.4439), cos(.4439); M = Matrix(((-1, 0, 0, -.270), (0, -C, S, 1.6847), (0, S, C, .2755), (0, 0, 0, 1)));
    if YEAR < 1996: q = math.sqrt(.5); M = Matrix(((-1, 0, 0, -.507 if YEAR < 1994 else -.484), (0, q, q, .4720), (0, q, -q, .3280), (0, 0, 0, 1)))          # to 1995 in the passenger's footwell, on the sloping toe board outboard; to 1993 the engine computer lies inboard of it on the same board; place estimated
    e = box(c, (.108, .032, .104), 'zinc', .003, 2); con = box(c + V((.060, .002, 0)), (.016, .020, .088), 'grey_plastic', .0015, 2); cut(con, [box(c + V((.066, .002, 0)), (.014, .015, .083), 'grey_plastic', .0008, 1)])
    o = [e, *[box(c + V((0, .0165, k * .044)), (.080, .0022, .004), 'zinc', .0009, 1) for k in (-1, 1)], con, *[box(c + V((.062, .002 + g * .003, (i - 7.5) * .0050)), (.010, .0009, .0009), 'brass', 0, 1) for i in range(16) for g in (1, -1)], *[plate(round_poly([(-.011, -.008), (.011, -.008), (.011, .008), (-.011, .008)], .003, 3), .002, c + (V((g * .064, -.0163 + k * .0007, k * .046)) if g > 0 or YEAR > 1995 else V((-.036, -.0163 + k * .0007, k * .058))), X1, (0, 0, 1), [(g * .002, k * .002, .0033)], 'zinc', .0003) for g in (1, -1) for k in (1, -1)], *[bolt(c + (V((g * .066, -.0153 + k * .0007, k * .048)) if g > 0 or YEAR > 1995 else V((-.038, -.0153 + k * .0007, k * .060))), (0, 1, 0), .006, .0015) for g in (1, -1) for k in (1, -1)],
         plate([(-.036, -.018), (.036, -.018), (.036, .018), (-.036, .018)], .0004, c + V((0, .0163, 0)), (-1, 0, 0), (0, 0, 1), (), 'label_white', .0001), text('ABS CONTROL UNIT', c + V((0, .0166, .002)), .0060, (-1, 0, 0), (0, 0, 1), .0001, 'black_plastic')]
    part('br_abs_ecu', *[xf(q, M) for q in o])
AX, AY, AZ = -.446, .210, .690
def abs_unit():
    n0 = set(PARTS); dy = AY - .193; U3 = [AX - .057, AX - .013, AX + .038]; b = box((AX, .207, AZ), (.139, .034, .062), 'zinc_yellow', .0015, 2); st = box((AX, .175, AZ - .006), (.139, .032, .050), 'zinc_yellow', .0015, 2); union(b, [st]); o = []          # drawn round y 0.193, moved at the end
    o += [cyl((AX + g * .034, .157, AZ - .010), (AX + g * .034, .163, AZ - .010), .0150, 'zinc_yellow', 28, bevel=.001) for g in (1, -1)] + [ring((AX + g * .034, .1565, AZ - .010), (0, 1, 0), .0125, .0045, .001, 'zinc', 24, .0002) for g in (1, -1)]
    my, mz = .2245, AZ - .016; zv = AZ - .0315; bos = [cyl((x, .176, AZ + .017), (x, .176, AZ + .027), .0085, 'zinc_yellow', 24, bevel=.0008) for x in U3] + [cyl((x, .2215, AZ + .008), (x, .230, AZ + .008), .0085, 'zinc_yellow', 24, bevel=.0008) for x in (AX - .056, AX + .056)]
    union(b, bos); cut(b, [cyl((x, .176, AZ + .012), (x, .176, AZ + .030), .0051, 'zinc_yellow', 16) for x in U3] + [cyl((x, .212, AZ + .008), (x, .234, AZ + .008), .0051, 'zinc_yellow', 16) for x in (AX - .056, AX + .056)]          # unions, then what lies inside: six valve seats, the room of the eccentric, the bores of the two pump pistons
        + [cyl((AX + (k % 3 - 1) * .044, (.1765, .2075)[k // 3], zv - .004), (AX + (k % 3 - 1) * .044, (.1765, .2075)[k // 3], zv + .0062), .0061, 'zinc_yellow', 22) for k in range(6)]
        + [lathe([(my - .0305, 0), (my - .0305, .0044), (my - .0255, .0044), (my - .0255, .0116), (my + .006, .0116), (my + .006, 0)], (AX, 0, mz), (0, 1, 0), 26, 'zinc_yellow')])
    cut(b, [lathe([(-.072, 0), (-.072, .0072), (-.0443, .0072), (-.0443, .0054), (.0443, .0054), (.0443, .0072), (.072, .0072), (.072, 0)], (AX, my - .017, mz), X1, 22, 'zinc_yellow')]); o = [b] + o
    for x in (AX - .034, AX + .011, AX + .035): o += [cyl((x, .212, AZ + .030), (x, .212, AZ + .037), .0048, 'steel_dark', 18, bevel=.0006), cyl((x, .212, AZ + .0365), (x, .212, AZ + .0372), .0026, 'black_paint', 6)]
    o += [plate(round_poly([(-.026, -.0055), (.026, -.0055), (.026, .0055), (-.026, .0055)], .001, 2), .0006, (AX + .016, .1588, AZ + .010), (1, 0, 0), (0, 0, 1), (), 'label_white', .0001), text('ABS HYDRAULIC UNIT', (AX + .016, .1584, AZ + .010), .0042, (1, 0, 0), (0, 0, 1), .0001, 'black_plastic')]
    p = V((AX - .040, .159, AZ + .008)); o += [cyl(p, p + V((0, -.012, 0)), .0042, 'zinc_yellow', 12), lathe([(.0225, 0), (.0225, .0028), (.0125, .0044), (.004, .0045), (.004, .0072), (.016, .0074), (.019, .004), (.024, .0038), (.025, 0)], p, (0, -1, 0), 18, 'lens_red')]
    part('br_abs_body', *o)
    for k in range(6):
        x = AX + (k % 3 - 1) * .044; y = (.1765, .2075)[k // 3]; pid = f'br_abs_valve_{k + 1}'
        if k == 0:
            z = AZ - .0315; part(pid, lathe([(z, .0062), (z - .002, .0148), (z - .003, .0152), (z - .034, .0152), (z - .036, .0140), (z - .036, .0060), (z - .034, .0060), (z - .034, .0125), (z - .004, .0125), (z - .004, .0062)], (x, y, 0), (0, 0, 1), 20, 'zinc', closed=True), lathe([(z - .0045, .0070), (z - .0045, .0122), (z - .033, .0122), (z - .033, .0070)], (x, y, 0), (0, 0, 1), 20, 'copper', closed=True), cyl((x, y, z - .038), (x, y, z + .0045), .0058, 'steel', 18, bevel=.001), cyl((x, y, z + .0045), (x, y, z + .0060), .0026, 'steel_polished', 12), *[box((x + g * .005, y, z - .0400), (.0016, .0008, .006), 'brass', 0, 1) for g in (1, -1)])
        else: same(pid, 'br_abs_valve_1', T((x - (AX - .044), y - .1765, 0)))
    z0, z1 = AZ - .078, AZ - .0315; cv = box((AX, .1925, (z0 + z1) / 2), (.136, .0635, z1 - z0), 'black_plastic', .005, 3); cut(cv, [box((AX, .1925, (z0 + z1) / 2 + .002), (.1325, .0605, z1 - z0), 'black_plastic', .004, 2)])
    cn = [box((AX + .076, .190, z0 + .022), (.026, .040, .018), 'grey_plastic', .002, 2)]; cut(cn[0], [box((AX + .084, .190, z0 + .022), (.018, .035, .013), 'grey_plastic', .001, 1)]); cn += [box((AX + .083, .190 + (i - 2.5) * .0052, z0 + .022 + g * .003), (.012, .0012, .0008), 'brass', 0, 1) for i in range(6) for g in (1, -1)]
    part('br_abs_cover', cv, *cn)
    mz = AZ - .016; my = .2245
    part('br_abs_motor', ly([(my, .0305), (my, .0350), (my + .004, .0350), (my + .005, .0330), (my + .082, .0330), (my + .087, .0300), (my + .0885, .0120), (my + .094, .0110), (my + .094, 0), (my + .092, 0), (my + .092, .0095), (my + .086, .0105), (my + .0845, .0290), (my + .080, .0315), (my + .005, .0315)], AX, mz, 'black_paint', 48, True), *[bolt((AX + g * .0205, my + .0878, mz + g * .010), (0, 1, 0), .005, .004) for g in (1, -1)], tube(smooth_path([(AX + .020, my + .084, mz + .012), (AX + .030, my + .100, mz + .014), (AX + .042, my + .086, mz + .030), (AX + .036, my + .062, mz + .046)], 6), .0026, 'wire_B/L', 8))
    part('br_abs_magnets', *[loft([[V((AX + q * cos(a), y, mz + q * sin(a))) for q, y in ((.0268, my + .016), (.0313, my + .016), (.0313, my + .070), (.0268, my + .070))] for a in [g * pi / 2 + lerp(-1.1, 1.1, k / 12) for k in range(13)]], 'steel_dark') for g in (1, -1)])
    sl = [V((AX + q * cos(t), 0, mz + q * sin(t))) for i in range(12) for q, t in ((.0258, TAU * (i - .33) / 12), (.0258, TAU * (i + .33) / 12), (.0160, TAU * (i + .42) / 12), (.0160, TAU * (i + .58) / 12))]
    part('br_abs_armature', loft([[p + V((0, y, 0)) for p in sl] for y in (my + .020, my + .064)], 'steel_dark'), cyl((AX, my - .030, mz), (AX, my + .090, mz), .0040, 'steel', 16), cyl((AX + .0022, my - .024, mz), (AX + .0022, my - .010, mz), .0085, 'steel_polished', 24), ly([(my + .070, .004), (my + .070, .0110), (my + .082, .0110), (my + .082, .004)], AX, mz, 'copper', 24, True), *[tube([V((AX + .021 * cos(t), my + .0195, mz + .021 * sin(t))), V((AX + .021 * cos(t + .5), my + .0155, mz + .021 * sin(t + .5))), V((AX + .021 * cos(t + 1.05), my + .0195, mz + .021 * sin(t + 1.05)))], .0026, 'copper', 6) for t in [TAU * i / 12 for i in range(12)]], *[tube([V((AX + .021 * cos(t), my + .0645, mz + .021 * sin(t))), V((AX + .017 * cos(t + .3), my + .0685, mz + .017 * sin(t + .3))), V((AX + .010 * cos(t + .4), my + .0725, mz + .010 * sin(t + .4)))], .0022, 'copper', 6) for t in [TAU * i / 12 for i in range(12)]])
    part('br_abs_pumppistons', *[m for g in (1, -1) for m in (lathe([(0, 0), (0, .0036), (.018, .0036), (.0185, .0052), (.022, .0052), (.022, 0)], (AX + g * .0095 + (.0011 if g > 0 else 0), my - .017, mz), (g, 0, 0), 18, 'steel_polished'), spring((AX + g * .033, my - .017, mz), (AX + g * .044, my - .017, mz), .0042, .0009, 5, seg=6), cyl((AX + g * .0445, my - .017, mz), (AX + g * .0697, my - .017, mz), .0070, 'steel', 20, bevel=.0005))])
    zb = AZ + .030; bx = (AX, .266); rc = box((*bx, zb + .024), (.078, .054, .040), 'black_plastic', .003, 2); cut(rc, [box((*bx, zb + .021), (.0745, .0505, .040), 'black_plastic', .002, 1)])
    part('br_abs_relaycover', rc, text('MOTOR   VALVE', (*bx, zb + .0441), .006, (-1, 0, 0), (0, -1, 0), .0003, 'black_plastic'), *[box((AX + g * .040, .266, zb + .010), (.003, .010, .014), 'black_plastic', .0006, 1) for g in (1, -1)])
    part('br_abs_relaybase', box((*bx, zb + .002), (.072, .048, .006), 'black_plastic', .001, 1), box((AX, .266, zb - .006), (.040, .030, .012), 'steel_dark', .001, 1))
    for g, k in ((-1, 'motor'), (1, 'valve')): part('br_abs_relay_' + k, box((AX + g * .0175, .266, zb + .0215), (.030, .034, .030), 'black_plastic', .0015, 2), text(k.upper(), (AX + g * .0175, .2488, zb + .024), .005, (1, 0, 0), (0, 0, 1), .0002, 'label_white'), *[box((AX + g * .0175 + a, .266 + b_, zb + .005), (.0063, .0008, .006), 'brass', 0, 1) for a, b_ in ((-.007, .008), (.007, .008), (-.007, -.008), (.007, -.008))])
    ob = [plate(round_poly([(-.057, -.034), (.070, -.034), (.070, .060), (-.057, .060)], .008, 4), .0025, (AX, .196, z0 - .010), X1, (0, 1, 0), [(0, 0, .012)], 'black_paint', .0004)]
    for x, y in ((-.045, -.020), (.052, -.020), (0, .024)): ob += [cyl((AX + x, .196 + y, z0 - .0085), (AX + x, .196 + y, z0 - .0001), .0095, 'rubber', 20, bevel=.0015), bolt((AX + x, .196 + y, z0 - .0115), (0, 0, -1), .006, .010)]
    for x, y in ((.050, .178), (.050, .250), (.018, .250)):          # three legs on the plate over the side member
        h0 = .5232; zt = z0 - .011; o_ = [box((AX + x, y, (h0 + zt) / 2), (.026, .0025, zt - h0), 'black_paint', .0004, 1), box((AX + x, y + .012, h0), (.026, .026, .0025), 'black_paint', .0004, 1), bolt((AX + x, y + .013, h0 + .0012), (0, 0, 1), .008, .002)]; ob += o_
    part('br_abs_bracket', *ob); shift(set(PARTS) - n0, (0, dy, 0))
    abs_ecu()
    d = V((0, dy, 0)); return [V((x, .176, AZ + .027)) + d for x in U3], [V((AX - .056, .230, AZ + .008)) + d, V((AX + .056, .230, AZ + .008)) + d]
# ================================================================= hard lines
def clip(p, along, up, n=1, material='black_plastic', gap=.010):
    """Snap clip for n pipes lying side by side; up = away from the sheet, along = way of the pipes."""
    p, a, u = V(p), V(along).normalized(), V(up).normalized(); w = a.cross(u); R = Matrix((a, w, u)).transposed(); W = (n - 1) * gap
    o = [box(p - u * .0045 + w * W / 2, (.012, W + .012, .0025), material, .0006, 1, rot=R), cyl(p - u * .012 + w * W / 2, p - u * .004 + w * W / 2, .0030, material, 10)]
    for k in range(n + 1): o.append(box(p + w * (k - .5) * gap, (.010, .0036, .0085), material, .0008, 1, rot=R))
    return o
def hosetop(c, d, m): return V((c[0] * m, c[1], c[2])) + V((d[0] * m, d[1], d[2])).normalized() * .010
def lines(pbv, ab):
    out, inn = ab if ab and YEAR < 1999 else ([None] * 3, None); yl = YF - .012; DF, DR = (0, 0, 1), (0, 0, 1); cl = []; FXR = -.240; FZ = FLOOR_Z - .013
    # master cylinder circuits to the ABS unit, along the top of the firewall; both dip under the hole of the throttle cable at (.278, .722)
    p, q = pbv; za, zb, zc = .728, .740, .752
    if YEAR >= 1999: PN = pipes_nb(p, q, ab, yl, za, zb, zc)
    elif YEAR > 1994:
        part('br_pipe_abs_in1', *pipe([p, p + V((0, 0, .040)), (p.x, yl, za), (.306, yl, .694), (.236, yl, .694), (.212, yl, za), (-.302, yl, za), (-.335, .368, .739), (-.335, .335, .734), (-.335, .305, .695), (-.335, .300, .629), (inn[0].x, .300, .629), (inn[0].x, .300, inn[0].z), inn[0]], nuts=(0, -1)))
        part('br_pipe_abs_in2', *pipe([q, q + V((0, 0, .034)), (q.x, yl, zb), (.322, yl, zb), (.303, yl, .7065), (.243, yl, .7065), (.223, yl, zb), (-.360, yl, zb), (-.360, .345, .725), (inn[1].x, .332, inn[1].z), inn[1]], nuts=(0, -1)))
    DOWN = [(-.3055, .265, .588), (-.298, .325, .596), (-.285, .347, .600), (-.262, .345, .580), (-.256, .343, .530), (-.254, .362, .495), (-.250, .376, .430)]          # in front of the three fuel pipes, then back to the sheet
    path = pipes_old(p, q, ab, yl, za, zb, zc) if YEAR < 1995 else PN if YEAR >= 1999 else {}
    e = hosetop(HOSE_F, DF, 1); up = V(DF).normalized()
    part('br_pipe_fl', *pipe(path['fl'] + [e + up * .040, e] if path else [out[2], out[2] + V((0, 0, .050)), (-.342, .305, .758), (-.340, yl, zc), (.612, yl, zc - .010), (.612, yl, .665), (.575, .245, .620), (.511, .138, .590), e + up * .040, e], nuts=(0, -1)))
    e = V(hosetop(HOSE_F, DF, -1))
    part('br_pipe_fr', *pipe(path['fr'] + [e + up * .035, e] if path else [out[1], out[1] + V((0, 0, .030)), (-.471, .122, .728), (-.545, .112, .690), (-.536, .138, .650), (-.520, .138, .605), e + up * .035, e], nuts=(0, -1)))
    er = hosetop(HOSE_R, DR, -1); el = hosetop(HOSE_R, DR, 1)
    part('br_pipe_rear', *pipe((path['rear'] if path else [out[0], out[0] + V((0, 0, .022)), (-.503, .128, .736), (-.308, .122, .722), (-.308, .122, .588), (-.3055, .162, .586)] + DOWN) + [(FXR, .391, .345), (FXR, .438, .283), (FXR, .500, .243), (FXR, .560, .226), (FXR, .620, .208), (FXR, .700, FZ), (FXR, 1.672, FZ), (FXR, 1.708, .252), (-.315, 1.724, .252), (-.328, 1.795, .254), (-.334, 1.862, .302), (-.455, 1.900, .345), (-.470, 1.935, .420), (-.480, 1.955, .512), (-.490, 2.060, .515), er + V((0, 0, .036)), er], nuts=(0, -1), bend=.022))
    t = V((-.490, 2.0880, .4760)); part('br_pipe_rearcross', *pipe([t + V((.012, -.004, .003)), (-.4655, 2.066, .466), (-.4600, 2.042, .460), (-.4450, 2.034, .436), (-.4450, 2.038, .393), (.4450, 2.038, .393), (.4450, 2.034, .437), (.456, 2.034, .462), (.490, 2.060, .515), el + V((0, 0, .036)), el], nuts=(0, -1)), box(t + V((0, 0, .003)), (.018, .018, .016), 'brass', .0015, 2))
    n = 2 if YEAR >= 1999 or not ABS else 3          # the slots follow each other downwards, so the first one holds the highest pipe; the third pipe of 1999-2005 lies free
    for x in ((.150, .020, -.120, -.290) if YEAR >= 1999 and ABS else (.190, .06, -.12, -.29)): cl += clip((x, yl, za + .012 * (n - 1)), X1, (0, -1, 0), n, gap=.012)
    for y in (.72, .98, 1.24, 1.50): cl += clip((FXR, y, FZ), (0, 1, 0), (0, 0, -1), 1)
    cl += (clip((.603, .290, .637), (0, 1, .3), (-1, 0, 0)) if ABS else []) + clip((-.490, 1.99, .5145), (0, 1, 0), (0, 0, -1))
    for x in (-.24, .24): cl += clip((x, 2.039, .393), X1, (0, -1, 0))
    part('br_pipeclips', *cl)
    for k, (C_, d) in {'f': (V(HOSE_F), DF), 'r': (V(HOSE_R), DR)}.items():        # sheet brackets that hold hose and pipe
        d = V(d).normalized(); w = d.cross(X1).normalized(); g = 1 if k == 'f' else -1; O = [(-.013, -.013), (.062, -.013), (.062, .013), (-.013, .013)] if k == 'f' else [(-.034, -.013), (.013, -.013), (.013, .013), (-.034, .013)]
        o = [plate(round_poly(O, .003, 3), .002, C_ + d * .0012, X1, w, [(0, 0, .0062)], 'zinc_yellow', .0003)]
        xb = C_.x + (.061 if k == 'f' else -.034); o += [plate(round_poly([(-.013, 0), (.013, 0), (.013, .030), (-.013, .030)], .004, 3), .002, V((xb, C_.y, C_.z)), (0, 1, 0), (0, 0, 1), [(0, .018, .0042)], 'zinc_yellow', .0003), bolt((xb - g * .001, C_.y, C_.z + .018), (-g, 0, 0), .008, .012)]
        if k == 'f': o = hosebracket_f(C_)
        part(f'br_hosebracket_{k}l', *o); q_ = mirror(PARTS[f'br_hosebracket_{k}l'], '_m'); part(f'br_hosebracket_{k}r', q_)
    # vacuum supply: hose with check valve, steel pipe across the firewall, hose to the manifold
    n = V((BX + .052, YM - .006, BZ + .082)); a = V((.352, YF - .046, .788))
    part('br_vacuum_hose1', hose([n - V((0, 0, .016)), n + V((0, 0, .022)), n + V((-.014, .030, .054)), (.415, YF - .048, .787), a - V((.016, 0, 0))], .0082, n=8), cyl((.420, YF - .0486, .7864), (.406, YF - .0475, .7874), .0092, 'white_plastic', 20, bevel=.001))
    end = [(-.226, YF - .046, .788), (-.245, YF - .075, .776), (-.245, YF - .100, .756)] if not SMALL else [(-.2275, YF - .046, .788), (-.2275, .314, .784), (-.2275, .314, .740)]
    if YEAR >= 1999: end = [(-.226, YF - .046, .788), (-.226, .306, .783), (-.226, .296, .783)]          # level to the front: the motor of the exhaust gas valve stands below
              # on the 1.6 it turns straight down into the manifold's hose
    part('br_vacuum_pipe', tube(fillet_path([a + V((.004, 0, 0)), (.300, YF - .046, .788), (.262, YF - .046, .788)] + end, .018, 5), .0062, 'zinc_yellow', 14, wall=.001), *([lathe([(0, .0053), (0, .0084), (.0012, .0085), (.026, .0085), (.031, .0062), (.031, .0053)], (-.2275, .314, .7365), (0, 0, 1), 24, 'zinc_yellow', closed=True)] if SMALL else []), *[m for x in (.040, -.140) for m in (plate(round_poly([(-.008, -.014), (.008, -.014), (.008, .026), (-.008, .026)], .003, 3), .0018, (x, YF - .042, .7955), X1, (0, 1, 0), [], 'zinc_yellow', .0003), box((x, YF - .0165, .788), (.018, .0018, .017), 'zinc_yellow', .0004, 1), bolt((x, YF - .0175, .785), (0, -1, 0), .006, .010))])
    if not SMALL: part('br_vacuum_hose2', hose([(-.245, YF - .086, .769), (-.245, YF - .112, .745), (-.228, YF - .128, .725), (-.185, YF - .135, .705)] if YEAR < 1999 else [(-.226, .314, .783), (-.226, .286, .782), (-.208, .262, .786), (-.176, .250, .7925), (-.1622, .2280, .7815), (-.1645, .2080, .7669), (-.1660, .1960, .7580)], .0082, n=8))
# ================================================================= pedals
def bar(path, w, th, material='black_paint'):       # flat pressed arm: path in space, w = widths in the y-z plane, th = thickness along x
    P = smooth_path(path, 6); n = len(P); sec = []
    for i, p in enumerate(P):
        d = P[min(n - 1, i + 1)] - P[max(0, i - 1)]; d.x = 0; d.normalize(); u = X1.cross(d).normalized(); q = interp([(k / (len(w) - 1), v) for k, v in enumerate(w)], i / (n - 1)) / 2; h = th / 2; b = min(.0014, h * .6)
        sec.append([p + u * a + X1 * c for a, c in ((q - b, h), (q, h - b), (q, b - h), (q - b, -h), (b - q, -h), (-q, b - h), (-q, h - b), (b - q, h))])
    return loft(sec, material)
def bent(c, up, nrm, Rc):           # plane of a pad, bent round a cross axis: (across, up, out) -> place
    c, up, nr = V(c), V(up).normalized(), V(nrm).normalized(); rt = up.cross(nr)
    def S(x, y, h=0): a = y / Rc; return c + rt * x + up * ((Rc + h) * sin(a)) + nr * ((Rc + h) * cos(a) - Rc)
    return S
def padhalf(y, h, wb, wt, rb, rt_):   # half width of a pad outline at height y: tapered, with round corners
    w = lerp(wb, wt, y / h + .5) / 2; d, r = (y + h / 2, rb) if y < 0 else (h / 2 - y, rt_); return w if d >= r else w - r + math.sqrt(max(0, r * r - (r - d) ** 2))
def slab(S, hw, h, t0, t1, material, rnd=.0012, n=18, grow=0):    # closed plate on the bent plane, between heights t0 and t1, edges rounded
    ys = [-h / 2 + h * (.5 - .5 * cos(pi_ * k / n)) for k in range(n + 1)]; sec = []
    for k, y in enumerate(ys):
        e = rnd if k in (0, n) else 0; w = max(hw(y), .002) + grow - e; y += grow * (2 * y / h); a, b = t0 + e, t1 - e
        sec.append([S(x, y, z) for x, z in ((-w + rnd, a), (-w / 3, a), (w / 3, a), (w - rnd, a), (w, a + rnd * .9), (w, b - rnd * .9), (w - rnd, b), (w / 3, b), (-w / 3, b), (-w + rnd, b), (-w, b - rnd * .9), (-w, a + rnd * .9))])
    return loft(sec, material)
def clip2(P, Q):                    # part of polygon P inside the convex polygon Q (anticlockwise)
    for i in range(len(Q)):
        a, b = Q[i - 1], Q[i]; o = []; f = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for j in range(len(P)):
            p, q = P[j - 1], P[j]; fp, fq = f(p), f(q)
            if (fp >= 0) != (fq >= 0): t = fp / (fp - fq); o.append((lerp(p[0], q[0], t), lerp(p[1], q[1], t)))
            if fq >= 0: o.append(q)
        P = o
        if len(P) < 3: return []
    return P
def tread_blocks(S, hw, h, base, col=.0165, row=.0088, x0=0, rim=.0022, ht=.0016, first=0):
    """Tread of the pedal rubbers: columns of roof shaped bars, every second row split into two rhombs."""
    m = 14; ys = [-h / 2 + rim + (h - 2 * rim) * (.5 - .5 * cos(pi_ * k / m)) for k in range(m + 1)]; Q = [(hw(y) - rim, y) for y in ys] + [(rim - hw(y), y) for y in reversed(ys)]; o = []; g = .0009; dr = col * .122
    for j in range(-1, int(h / row) + 2):
        yb = -h / 2 + j * row + g - .002; yt = yb + row - 2 * g
        for i in range(-3, 4):
            xc = x0 + i * col; L, R = xc - col / 2 + g, xc + col / 2 - g; pcs = [[(L, yb - dr), (xc, yb + dr), (R, yb - dr), (R, yt - dr), (xc, yt + dr), (L, yt - dr)]] if (j + first) % 2 else [[(L, yb - dr), (xc - g, yb + dr), (xc - g, yt + dr), (L, yt - dr)], [(xc + g, yb + dr), (R, yb - dr), (R, yt - dr), (xc + g, yt + dr)]]
            for P in pcs:
                P = clip2(P, Q); K = []
                for p in P:
                    if not K or math.dist(p, K[-1]) > .0005: K.append(p)
                if len(K) > 2 and math.dist(K[0], K[-1]) < .0005: K.pop()
                A = abs(sum(K[k - 1][0] * K[k][1] - K[k][0] * K[k - 1][1] for k in range(len(K)))) / 2 if len(K) > 2 else 0
                if A < 5e-6: continue
                cx, cy = sum(p[0] for p in K) / len(K), sum(p[1] for p in K) / len(K); o.append(loft([[S(cx + (x - cx) * f, cy + (y - cy) * f, base + z) for x, y in K] for z, f in ((-.0004, 1), (ht - .0003, .98), (ht, .93))], 'rubber'))
    return o
PADH, PADW = .068, (.050, .0515)    # brake and clutch rubber (the same part): height, width below and above
METAL = YEAR >= 2004 and 'CAR_TURBO' in os.environ          # Mazdaspeed: metal plates with rubber bars in slots on pedals and foot rest (photo); the lettering is left out
def metal(S, hw, h, rows, screws=(), g=1, z=0, t=.0024):
    """Metal plate on a pad: rows = (place from the top 0..1, [(left, right) across 0..1 as the driver sees it]); the rubber shows through the slots."""
    P = lambda u, v: (g * (.5 - u) * 2 * hw((.5 - v) * h), (.5 - v) * h); p = slab(S, lambda y: hw(y) - .0006, h - .0012, z - .0006, z + t, 'mach_alu', .0009, 26); c, o = [], []
    for v, spans in rows:
        for a, b in spans:
            (x0, y), (x1, _) = P(a, v), P(b, v); m, w = (x0 + x1) / 2, abs(x1 - x0); q = lambda k: round_poly([(m - w / 2 + k, y - .0024 + k), (m + w / 2 - k, y - .0024 + k), (m + w / 2 - k, y + .0024 - k), (m - w / 2 + k, y + .0024 - k)], .0016, 4)
            c.append(loft([[S(x, yy, z + e) for x, yy in q(0)] for e in (-.0020, t + .002)], 'mach_alu')); o.append(loft([[S(x, yy, z + e) for x, yy in q(k)] for e, k in ((-.0012, .00015), (t - .0004, .00015), (t, .0006))], 'rubber'))
    cut(p, c); N = lambda x, y: (S(x, y, .01) - S(x, y, 0)).normalized()
    for u, v in screws: x, y = P(u, v); a = S(x, y, z + t); n = N(x, y); o += [lathe([(-.0006, 0), (-.0006, .0042), (.0006, .0041), (.0016, .0030), (.0016, .0016), (.0004, .0015), (.0004, 0)], a, n, 18, 'steel')]
    return [p] + o
TWO = [(.10, .46), (.55, .91)]; ROWS_C = [(k, TWO) for k in (.07, .22, .47, .65, .84)]; ROWS_B = [(k, TWO) for k in (.08, .23, .49)]
def padpart(pid, c, up, nrm):
    """Rubber cover of a pedal, pulled over the bent steel plate: c = middle of its face."""
    S = bent(c, up, nrm, .105); hw = lambda y: padhalf(y, PADH, *PADW, .011, .015); hi = lambda y: padhalf(y, PADH - .006, PADW[0] - .006, PADW[1] - .006, .008, .012); hb = lambda y: padhalf(y, PADH - .016, PADW[0] - .016, PADW[1] - .016, .005, .008)
    b = slab(S, hw, PADH, -.0092, -.0016, 'rubber', .0016, 22); cut(b, [slab(S, hi, PADH - .006, -.0074, -.0043, 'rubber', .0003, 16), slab(S, hb, PADH - .016, -.012, -.0060, 'rubber', .0003, 12)])
    part(pid, b, *(metal(S, hw, PADH, ROWS_B if 'brake' in pid else ROWS_C, g=1 if S(.01, 0).x > S(0, 0).x else -1, z=-.0016) if METAL else tread_blocks(S, hw, PADH, -.0016)))
def padplate(c, up, nrm): S = bent(c, up, nrm, .105); return slab(S, lambda y: padhalf(y, PADH - .0066, PADW[0] - .0066, PADW[1] - .0066, .008, .012), PADH - .0066, -.0072, -.0045, 'black_paint', .0005, 14)
def switch(pid, p, d, wires, body=(.018, .016), short=False):
    """Pedal switch: threaded barrel at p, plunger along d, held in its bracket by nuts; short = the small one in front of the clutch arm."""
    p, d = V(p), V(d).normalized(); u = d.orthogonal().normalized(); R = Matrix((u, d, u.cross(d))).transposed(); lb_, lp, b, cn = (.0155, .0060, .0120, .0060) if short else (.0240, .0080, .0280, .0140)
    o = [cyl(p, p + d * lb_, .0050, 'zinc', 18), cyl(p + d * lb_, p + d * (lb_ + lp), .0028, 'white_plastic', 14, bevel=.0008), box(p - d * b / 2, (body[0], b, body[1]), 'black_plastic', .002, 2, rot=R), box(p - d * (b + cn / 2 - .001), (body[0] * .8, cn, body[1] * .8), 'white_plastic', .0012, 2, rot=R)] + [nut(p + d * q, d, .010, 'zinc') for q in ((.0062,) if short else (.0015, .012))]
    o += [cyl(p + d * (.0025 + k * .002), p + d * (.0035 + k * .002), .0054, 'zinc', 18) for k in range(6 if short else 10)]; e = p - d * (b + cn - .002)
    for k, w in enumerate(wires):
        s_ = u * (k - .5) * .006; o.append(tube(smooth_path([e + s_ - V((0, 0, .003)), e + s_ - V((0, 0, .014)), e + s_ - V((0, 0, .026)) + d * .003] if short else [e + s_, e + s_ - d * .012, e + s_ * .85 - d * .024 + V((0, 0, .008))], 4), .0011, 'wire_' + w, 6))
    part(pid, *o)
def coilspring(p0, p1, r, wire, turns):       # tension spring with a hook at each end
    p0, p1 = V(p0), V(p1); a = (p1 - p0).normalized(); u = a.orthogonal().normalized(); w = a.cross(u); L = (p1 - p0).length; h = r * 2.4; n = int(turns * 14)
    c = [p0 + a * (h + (L - 2 * h) * k / n) + (u * cos(TAU * turns * k / n) + w * sin(TAU * turns * k / n)) * r for k in range(n + 1)]
    return [tube([p0 + u * -.001, p0 - a * r * .5 + u * r * .5, p0 + u * r, p0 + a * r * 1.2 + u * r * .5] + c + [p1 - a * r * 1.2 + u * r * .5, p1 + u * r, p1 + a * r * .5 + u * r * .5, p1 + u * -.001], wire / 2, 'steel', 6)]
PB, PC, GP = V((.410, .478, .718)), V((.545, .478, .695)), V((.281, .435, .600))         # pivots of brake, clutch, accelerator
CABLE_Z = .722                      # the accelerator cable comes through the bulkhead at this height
def cheek(x, pts, holes=(), th=.0026): return plate(round_poly(pts, .006, 3), th, (x, 0, 0), (0, 1, 0), (0, 0, 1), holes, 'black_paint', .0004)
def weldnut(at, axis, d):            # nut with a real hole
    a = V(axis); u = a.orthogonal().normalized(); w = a.cross(u); at = V(at); hx = [at + (u * cos(TAU * k / 6) + w * sin(TAU * k / 6)) * d * .895 for k in range(6)]; return cut(loft([hx, [p + a * d * .8 for p in hx]], 'zinc_yellow'), [cyl(at - a * .002, at + a * (d * .8 + .002), d / 2 + .0002, 'zinc_yellow', 20)])
def pedals():
    y0 = YF + .0042; zp = PB.z
    # brake pedal bracket: base plate under the booster's nuts, two cheeks and a roof (outline from the side elevation)
    o = [plate(round_poly([(-.052, -.054), (.052, -.054), (.052, .096), (-.052, .096)], .010, 4), .003, (BX, y0 - .0012, BZ), X1, (0, 0, 1), [(a * .038, b * .040, .0045) for a in (1, -1) for b in (1, -1)] + [(0, 0, .0245)], 'black_paint', .0005)]
    for g in (1, -1): o.append(cheek(BX + g * .034, [(y0, zp - .024), (y0, zp + .014), (.445, zp + .020), (.590, zp + .016), (.606, zp - .004), (.560, zp - .022), (.520, zp - .036), (.494, zp - .020), (.440, zp - .026)], [(PB.y, PB.z, .0055), (.435, zp, .008)]))
    roof = loft([[V((BX + g * .034, y, z + t)) for g, t in ((-1, -.0013), (1, -.0013), (1, .0013), (-1, .0013))] for y, z in ((y0, zp + .014), (.445, zp + .0195), (.590, zp + .0155))], 'black_paint'); cut(roof, [box((BX, .500, zp), (.026, .080, .08), 'black_paint', .006, 2)])
    o += [roof, box((BX, .5368, zp - .023), (.066, .0024, .046), 'black_paint', .0008, 1), box((BX, .5368, zp - .056), (.026, .0024, .030), 'black_paint', .0008, 1)]; cut(o[-1], [cyl((BX, .55, zp - .054), (BX, .57, zp - .054), .0052, 'black_paint', 16)])
    o += [weldnut(PB + V((.0355, 0, 0)), X1, .010), bolt((BX, .582, zp + .0175), (0, 0, 1), .008, .012)]
    # lower ears of the steering column: an arm from the bulkhead beside the column and a strap bridging it
    o += [plate(round_poly([(YF + .003, .578), (.518, .578), (.518, .622), (YF + .078, .622), (YF + .055, .612), (YF + .003, .612)], .004, 3), .0026, (.4165, 0, 0), (0, 1, 0), (0, 0, 1), (), 'black_paint', .0004), box((.404, YF + .0030, .595), (.029, .0026, .034), 'black_paint', .0004, 1)]
    st = fillet_path([V((.4165, 0, .5793)), V((.392, 0, .5793)), V((.390, 0, .621)), V((.312, 0, .621)), V((.310, 0, .5793)), V((.284, 0, .5793))], .006, 4); b_ = loft([[p + V((0, y, 0)) + V((-d.z, 0, d.x)) * t for y, t in ((.486, -.0013), (.518, -.0013), (.518, .0013), (.486, .0013))] for p, d in ((q, (st[min(i + 1, len(st) - 1)] - st[max(i - 1, 0)]).normalized()) for i, q in enumerate(st))], 'black_paint'); cut(b_, [cyl((x, .500, .57), (x, .500, .59), .0045, 'black_paint', 16) for x in (.295, .405)]); o += [b_]
    part('br_pedal_bracket', *o); part('br_pedal_pivot_brake', bolt(PB - V((.0355, 0, 0)), -X1, .010, .083))
    nr = V((0, .890, .456)).normalized(); up = V((0, -.456, .890)).normalized()          # slope of the pads from Mazda's side elevation of the clutch pedal
    behind = lambda c, dx, y: bent(c + V((dx, 0, 0)), up, nr, .105)(0, y, -.0160)
    BP_ = V(BP)
    def arm(pid, piv, path, w, pad, tab):
        o = [cyl(piv - V((.029, 0, 0)), piv + V((.029, 0, 0)), .0115, 'black_paint', 28), bar(path, w, .0075), padplate(pad, up, nr)] + tab; cut(o[0], [cyl(piv - V((.030, 0, 0)), piv + V((.030, 0, 0)), .0085, 'black_paint', 24)]); cut(o[1], [cyl(piv - V((.030, 0, 0)), piv + V((.030, 0, 0)), .0112, 'black_paint', 24)] + ([cyl(BP_ - X1 * .02, BP_ + X1 * .02, .0042, 'black_paint', 16)] if 'brake' in pid else []))
        o += [ring(piv + V((g * .0225, 0, 0)), X1, .0085, .0052, .013, 'white_plastic', 28, .0003) for g in (1, -1)] + [ring(piv + V((g * .0305, 0, 0)), X1, .0135, .0052, .003, 'white_plastic', 28, .0006) for g in (1, -1)] + [ring(piv, X1, .0084, .0051, .031, 'steel', 24, .0003)]; part(pid, *o); return up, nr
    PAD = V((.380, .584, .427)); path = [PB + V((0, 0, .004)), (BX, .4765, .688), (BX, .4735, .640), (.427, .476, .608), (.437, .483, .580), (.434, .498, .540), (.421, .515, .503), (.405, .536, .474), behind(PAD, .012, .026), behind(PAD, .011, -.004)]
    tb = [box((BX, .507, zp - .054), (.022, .0028, .022), 'black_paint', .0008, 1), box((BX, .494, zp - .054), (.007, .026, .014), 'black_paint', .001, 1), lathe([(0, 0), (0, .0075), (.003, .0075), (.0045, .005), (.0045, 0)], (BX, .5084, zp - .054), (0, 1, 0), 18, 'rubber')]
    up, nr = arm('br_pedal_brake', PB, path, [.034, .036, .036, .032, .028, .026, .024, .022, .016], PAD, tb); padpart('br_pedal_brake_pad', PAD, up, nr)
    switch('br_switch_stop', (BX, .5475, zp - .054), (0, -1, 0), ('W/G', 'G'))
    part('br_pedal_brake_spring', *coilspring((BX - .008, .489, .622), (BX - .028, .5348, zp - .040), .0062, .0014, 13))
    # clutch pedal and its bracket on the clutch cylinder's studs
    x = PC.x; o = [plate(round_poly([(-.030, -.040), (.030, -.040), (.030, .085), (-.030, .085)], .008, 4), .004, (x, YF + .0042, .640), X1, (0, 0, 1), [(0, .024, .0045), (0, -.024, .0045), (0, 0, .013)], 'black_paint', .0006)]
    for g in (1, -1): o.append(cheek(x + g * .0335, [(YF + .003, .672), (YF + .003, .728), (.470, .732), (.552, .716), (.552, .676), (.500, .672), (.440, .668)], [(PC.y, PC.z, .0055)])); o.append(box((x + g * .032, YF + .0045, .700), (.006, .004, .054), 'black_paint', .0008, 1))
    o += [loft([[V((x + g * .0335, y, z + t)) for g, t in ((-1, -.0013), (1, -.0013), (1, .0013), (-1, .0013))] for y, z in ((YF + .003, .728), (.470, .7315), (.552, .7155))], 'black_paint'), box((x, .5298, .682), (.066, .0024, .066), 'black_paint', .0008, 1)]; cut(o[-1], [cyl((x, .52, .662), (x, .54, .662), .0052, 'black_paint', 16)])
    o += [weldnut(PC - V((.0350, 0, 0)), -X1, .010), loft([[V((xq, y, zq + t)) for y, t in ((.445, -.0013), (.468, -.0013), (.468, .0013), (.445, .0013))] for xq, zq in ((BX + .034, .7365), (x - .0335, .7325))], 'black_paint')]
    o += [box((x + .012, YF + .0163, .5665), (.024, .0230, .0024), 'black_paint', .0006, 1), box((x + .012, YF + .006, .584), (.024, .003, .038), 'black_paint', .0006, 1), box((x + .012, YF + .0275, .5535), (.024, .0024, .026), 'black_paint', .0006, 1)]; cut(o[-1], [cyl((x + .012, YF, .556), (x + .012, YF + .04, .556), .0052, 'black_paint', 16)])
    part('br_pedal_bracket_clutch', *o); part('br_pedal_pivot_clutch', bolt(PC + V((.0350, 0, 0)), X1, .010, .082))
    PAD = V((.508, .587, .456)); path = [PC + V((-.010, 0, .004)), (x - .010, .4775, .665), (x - .010, .477, .635), (x - .010, .479, .605), (x - .011, .482, .576), (x - .014, .492, .541), (x - .018, .509, .513), (x - .023, .533, .492), behind(PAD, .011, .026), behind(PAD, .010, -.004)]
    tb = [box((x - .005, .5005, .662), (.024, .0028, .022), 'black_paint', .0008, 1), box((x - .010, .489, .662), (.006, .024, .014), 'black_paint', .001, 1), lathe([(0, 0), (0, .0075), (.003, .0075), (.0045, .005), (.0045, 0)], (x, .5019, .662), (0, 1, 0), 18, 'rubber'), box((x + .003, .4830, .574), (.032, .0030, .020), 'black_paint', .0008, 1)]          # tongue beside the arm, meets the starter switch at the end of the travel
    up, nr = arm('br_pedal_clutch', PC, path, [.030, .036, .036, .032, .028, .024, .023, .022, .016], PAD, tb); padpart('br_pedal_clutch_pad', PAD, up, nr)
    switch('br_switch_clutch', (x, .5405, .662), (0, -1, 0), ('BR/W', 'B')); switch('br_switch_interlock', (x + .012, YF + .0230, .556), (0, 1, 0), ('B/R', 'BR'), (.016, .014), True)
    n = 40; a0 = 2.4; coil = [V((x + .0125 + .012 * k / n, PC.y + .0145 * cos(a0 + TAU * 2.5 * k / n), PC.z + .0145 * sin(a0 + TAU * 2.5 * k / n))) for k in range(n + 1)]
    part('br_pedal_clutch_spring', tube([V((x + .0125, YF + .007, .712))] + coil + [V((x + .0245, .500, .672)), V((x - .004, .497, .668))], .0015, 'steel', 8))
    # accelerator pedal: round rod with a pin welded across it, flattened to an eye above for the cable, pressed steel pad with raised drain holes below
    g0 = GP; ax = g0.x; eye = V((ax, .4365, CABLE_Z)); nr = V((0, .846, .533)).normalized(); up = V((0, -.533, .846)).normalized(); pc = V((.262, .562, .396)); S = bent(pc, up, nr, .60)
    rod = [V((ax, .4365, CABLE_Z - .016)), V((ax, .4365, .640)), g0 + V((0, .001, 0)), V((ax, .447, .555)), V((ax - .002, .487, .490)), S(-.0085, .034, -.0100), S(-.006, -.010, -.0070)]
    e = plate(round_poly([(-.0075, -.022), (.0075, -.022), (.0085, .008), (-.0085, .008)], .006, 5), .003, eye, (0, 1, 0), (0, 0, 1), [(0, 0, .0032), (0, .008, .0011)], 'black_paint', .0006)
    o = [tube(fillet_path(rod, .022, 6), .0044, 'black_paint', 14), e, cyl(g0, g0 + X1 * .058, .0040, 'black_paint', 18, bevel=.0006), ring(g0 + X1 * .0075, X1, .0075, .0041, .003, 'steel', 20)]
    part('br_pedal_throttle', *o)
    hw = lambda y: (interp([(-.052, .0195), (-.018, .0238), (0, .0236), (.052, .0215)], y) if abs(y) < .040 else (lambda w, r, d: w - r + math.sqrt(max(0, r * r - (r - d) ** 2)))(interp([(-.052, .0195), (-.018, .0238), (.052, .0215)], y), .012, .052 - abs(y)))
    L = .104; p_ = slab(S, hw, L, -.0085, 0, 'black_paint', .0020, 26); cut(p_, [slab(S, lambda y: hw(y) - .0016, L - .0032, -.012, -.0016, 'black_paint', .0012, 22)]); H = [(sx * .0100 * (1 - .08 * (j < 1)), (j - 3) * .0142 - .0005 + sx * .0006) for j in range(7) for sx in (1, -1)]
    n_ = lambda y: (S(0, y, .01) - S(0, y, 0)).normalized(); cut(p_, [cyl(S(x, y, -.006), S(x, y, .006), .0050, 'black_paint', 20) for x, y in H])
    if METAL: p_ = None; part('br_pedal_throttle_pad', slab(S, hw, L, -.0085, 0, 'rubber', .0020, 26), *metal(S, hw, L, [(.04, [(.28, .76)]), (.14, [(.30, .76)]), (.23, [(.16, .30), (.38, .78)]), (.39, [(.14, .44), (.53, .85)]), (.51, [(.14, .46), (.55, .87)]), (.63, [(.14, .50), (.64, .78)]), (.76, [(.14, .52), (.68, .80)]), (.91, [(.18, .62)])], [(.68, .09), (.30, .84)], 1 if S(.01, 0).x > S(0, 0).x else -1))
    else: part('br_pedal_throttle_pad', p_, *[lathe([(-.0016, .0062), (-.0002, .0062), (.0014, .0042), (.0019, .0030), (.0014, .0024), (.0002, .0026), (-.0016, .0044)], S(x, y), n_(y), 14, 'black_paint', closed=True) for x, y in H])
    # its bracket on the bulkhead: zinc plated plate with two ears, plastic bushes, closely wound return spring, clip
    x0, x1 = ax + .010, ax + .050; yb = YF + .0042; o = [plate(round_poly([(x0 - .0013, g0.z - .030), (x1 + .0013, g0.z - .030), (x1 + .0013, g0.z + .026), (x0 - .0013, g0.z + .026)], .005, 4), .0026, (0, yb, 0), X1, (0, 0, 1), [((x0 + x1) / 2, g0.z - .019, .0034), ((x0 + x1) / 2, g0.z + .0175, .0034)], 'zinc', .0004)]
    for x in (x0, x1): o.append(plate(round_poly([(yb, g0.z - .028), (yb, g0.z + .024), (g0.y + .004, g0.z + .013), (g0.y + .013, g0.z + .004), (g0.y + .013, g0.z - .008), (g0.y + .004, g0.z - .013)], .004, 4), .0026, (x, 0, 0), (0, 1, 0), (0, 0, 1), [(g0.y, g0.z, .0058)], 'zinc', .0004))
    for x, k in ((x0, 1), (x1, -1)): o += [ring((x + k * .0008, g0.y, g0.z), X1, .0057, .0041, .0060, 'white_plastic', 20, .0002), ring((x + k * .0024, g0.y, g0.z), X1, .0082, .0041, .0016, 'white_plastic', 20, .0002)]
    o += [q for zz in (-.019, .0175) for q in (cyl(((x0 + x1) / 2, YF - .002, g0.z + zz), ((x0 + x1) / 2, yb + .011, g0.z + zz), .003, 'zinc_yellow', 14, bevel=.0006), nut(((x0 + x1) / 2, yb + .0014, g0.z + zz), (0, 1, 0), .006))] + [ring((x1 + .0032, g0.y, g0.z), X1, .0066, .0034, .0012, 'steel', 20, .0002)]
    n = 7 * 14; a0 = 1.9; r_ = .0098; coil = [V((x0 + .0085 + .0220 * k / n, g0.y + r_ * cos(a0 - TAU * 7 * k / n), g0.z + r_ * sin(a0 - TAU * 7 * k / n))) for k in range(n + 1)]
    part('br_pedal_throttle_mount', *o)
    part('br_pedal_throttle_spring', tube([V((ax - .003, g0.y - .0065, g0.z - .034)), V((ax + .005, g0.y - .0068, g0.z - .032)), V((x0 + .0045, g0.y - .006, g0.z - .0250))] + coil + [V((x0 + .0315, yb + .0022, g0.z + .004)), V((x0 + .0315, yb + .0022, g0.z - .012))], .0009, 'steel', 6))
    part('br_throttle_cable_end', cyl(eye - X1 * .0048, eye + X1 * .0048, .0030, 'steel', 16, bevel=.0005), tube([V((ax, YF - .030, CABLE_Z)), eye], .0009, 'steel', 8))
    # foot rest: hollow plastic block with a tread like the pedals', and a foot beside it with two sunk cap nuts
    nr = V((0, .872, .489)).normalized(); up = V((0, -.489, .872)).normalized(); rt = up.cross(nr); T = V((.5865, .4555, .328)); D = .090; h = .148; fx = 1 if rt.x > 0 else -1; Q = lambda x, y, z: T + V((x, 0, 0)) + up * y + nr * z
    hw = lambda y: padhalf(y, h, .0450, .0560, .006, .007); F_ = lambda x, y, z=0: Q(fx * x + (y / h) * -.002, y, D + z)
    def block(k, z0, z1, m='black_plastic'):
        sec = []
        for z in (z0, lerp(z0, z1, .5), z1 - .002, z1):
            t = max(0, (D - z) / D); e = .0016 if z == z1 else 0; w0 = (hw(-h / 4) + hw(h / 4)) / 2; ys = [-h / 2 + h * (.5 - .5 * cos(pi_ * i / 12)) for i in range(13)]
            R_ = [(hw(y) - k - e, y * (1 - 2 * (k + e) / h)) for y in ys]; P = [(x, y) for x, y in R_] + [(-x, y) for x, y in reversed(R_)]
            sec.append([Q(x - (.009 * t if x < 0 else 0), y - .010 * t, z) for x, y in P])
        return loft(sec, m)
    ta = math.radians(17); u2 = up * cos(ta) - nr * sin(ta); n2 = nr * cos(ta) + up * sin(ta); P0 = Q(0, .030, -.003); Qf = lambda x, y, z: P0 + V((x, 0, 0)) + u2 * (y - .030) + n2 * z          # the foot follows the carpet, which runs flatter towards the floor
    b = block(0, .0022, D); ft = [(-.0860, -.078), (-.024, -.082), (-.024, .038), (-.0790, .034)]; fo = plate(round_poly(ft, .013, 6), .016, Qf(0, 0, .0102), X1, u2, (), 'black_plastic', .003, seg=3)
    cut(fo, [plate(round_poly([(x + (.0024 if x < -.05 else -.006), y + (.0024 if y < 0 else -.0024)) for x, y in ft], .011, 5), .016, Qf(0, 0, .0074), X1, u2, (), 'black_plastic', .0008)]); N = [(-.0610, -.056), (-.0585, .014)]
    b = union(b, [fo]); cut(b, [block(.0025, -.004, D - .0028)]); cut(b, [cyl(Qf(x, y, .0098), Qf(x, y, .03), .0105, 'black_plastic', 28) for x, y in N]); o = [b]
    for x, y in N: o += [lathe([(.0022, .0120), (.0098, .0120), (.0182, .0128), (.0182, .0104), (.0100, .0096), (.0058, .0092), (.0058, .0034), (.0022, .0034)], Qf(x, y, 0), n2, 28, 'black_plastic', closed=True), ring(Qf(x, y, .0066), n2, .0085, .0034, .0014, 'steel_dark', 24), nut(Qf(x, y, .0073), n2, .006, 'steel_dark'), lathe([(.0110, 0), (.0110, .0046), (.0128, .0043), (.0147, .0030), (.0155, 0)], Qf(x, y, 0), n2, 18, 'steel_dark'), cyl(Qf(x, y, -.010), Qf(x, y, .0108), .0029, 'steel_dark', 12)]
    G = lambda x, y, z=0: Q(x, y, D + z); part('br_footrest', *o, *(metal(G, hw, h, [(.03, [(.10, .44), (.52, .92)]), (.115, [(.10, .44), (.52, .92)]), (.23, [(.08, .44), (.53, .92)]), (.32, [(.08, .46), (.54, .92)]), (.41, [(.08, .40), (.52, .92)]), (.535, [(.14, .36), (.46, .92)]), (.63, [(.14, .30), (.42, .92)]), (.73, [(.14, .88)]), (.83, [(.14, .88)]), (.96, [(.12, .88)])], [(.47, .165), (.47, .47), (.48, .895)], fx) if METAL else tread_blocks(G, hw, h, 0, .0165, .0088, .0055, .0018, .0014)))
# ================================================================= parking brake: lever beside the tunnel, one front cable, equaliser, two rear cables
PL = V((.133, 1.262, .388))         # pivot; outline of the lever from Mazda's side elevation
COVER = [(1.166, .538), (1.200, .528), (1.245, .513), (1.268, .496), (1.285, .468), (1.302, .437), (1.316, .408), (1.318, .382), (1.306, .358), (1.285, .343), (1.262, .339), (1.240, .346), (1.224, .362), (1.213, .392), (1.208, .430), (1.204, .470), (1.196, .490), (1.184, .500), (1.168, .507)]
def rounded(P, n=3):               # closed smooth line through the points
    o = []; m = len(P)
    for i in range(m):
        a, b, c, e = (V((*P[(i + k) % m], 0)) for k in (-1, 0, 1, 2)); L = (c - b).length; t0 = (c - a).normalized() * min(L, (b - a).length); t1 = (e - b).normalized() * min(L, (e - c).length)
        for k in range(n): t = k / n; q = b * (2 * t ** 3 - 3 * t * t + 1) + t0 * (t ** 3 - 2 * t * t + t) + c * (3 * t * t - 2 * t ** 3) + t1 * (t ** 3 - t * t); o.append((q.x, q.y))
    return o
def inset(P, d):
    n = len(P); A = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(n)); g = 1 if A > 0 else -1; o = []
    for i in range(n): a, b = P[i - 1], P[(i + 1) % n]; t = V((b[0] - a[0], b[1] - a[1], 0)).normalized(); o.append((P[i][0] - g * t.y * d, P[i][1] + g * t.x * d))
    return o
COVER = rounded(COVER)
def lean(o):                        # the arm swings in towards the gear lever, forwards of the pivot
    for v in o.data.vertices: v.co.x -= .040 * sstep(1.215, 1.070, v.co.y)
    return o
def parking():
    xb = PL.x; Pv = PL; pr = lambda y, z, x=xb: V((x, y, z)); J, Tp = pr(1.166, .5225), pr(1.055, .556); d = (Tp - J).normalized(); u = V((0, -d.z, d.y)); u = u if u.z > 0 else -u; at = lambda t, h=0: J + d * t + u * h; L = (Tp - J).length
    part('br_pb_handle', lean(tube([at(-.012), at(.02), at(.06), at(L - .012)], .0100, 'black_paint', 20, wall=.0016)), lean(bar([at(.020), at(-.004), pr(1.200, .511), pr(1.232, .492), pr(1.249, .462), pr(1.257, .425), Pv], [.019, .019, .021, .024, .026, .028, .030], .013)), cyl(Pv - X1 * .0085, Pv + X1 * .0085, .0150, 'zinc', 24), cyl(Pv + V((-.0085, .004, -.026)), Pv + V((.0085, .004, -.026)), .0055, 'zinc', 18), plate(round_poly([(-.014, -.034), (.016, -.034), (.012, .006), (-.012, .006)], .006, 4), .004, Pv + V((.0045, .002, 0)), (0, 1, 0), (0, 0, 1), (), 'black_paint', .0005), plate(round_poly([(-.014, -.034), (.016, -.034), (.012, .006), (-.012, .006)], .006, 4), .004, Pv + V((-.0045, .002, 0)), (0, 1, 0), (0, 0, 1), (), 'black_paint', .0005))
    g = []; n = 24
    for t, rx, rz in ((.000, .0130, .0140), (.003, .0150, .0165), (.020, .0150, .0170), (.045, .0147, .0175), (.070, .0148, .0170), (.095, .0152, .0165), (L - .006, .0155, .0165), (L - .001, .0145, .0155), (L, .0118, .0125)): g.append([at(t, rz * sin(TAU * k / n) * (1.08 if sin(TAU * k / n) < 0 else 1)) + X1 * rx * cos(TAU * k / n) for k in range(n)])
    stitch = []
    if METAL:          # Mazdaspeed: leather grip, crossed red stitches along its top seam (photo)
        ts = [.010 + (L - .022) * i / 24 for i in range(25)]; hz = lambda t: .0165 + .0010 * max(0, 1 - abs(t - .045) / .045); e = lambda t, q: at(t, hz(t) * (1 - (q / .015) ** 2) ** .5 + .0002) + X1 * q
        stitch = [lean(tube([e(t0, -q), e((t0 + t1) / 2, 0) + u * .0003, e(t1, q)], .00045, 'mark_red', 6)) for t0, t1 in zip(ts, ts[1:]) for q in (.0032, -.0032)]
    part('br_pb_grip', lean(cut(loft(g, 'vinyl_dash'), [lathe([(-.02, 0), (-.02, .0102), (L - .0118, .0102), (L - .0118, .0080), (L + .02, .0080), (L + .02, 0)], J, d, 28, 'vinyl_dash')])), *stitch)
    part('br_pb_button', lean(cyl(at(L - .010), at(L + .010), .0078, 'chrome' if METAL else 'black_plastic', 24, bevel=.0022)), lean(spring(at(L - .034), at(L - .011), .0062, .0009, 7, seg=6)), lean(tube(smooth_path([at(L - .034), at(.030, .001), at(.010, .003) + X1 * .008, pr(1.200, .513, xb + .0085), pr(1.234, .492, xb + .0085), pr(1.250, .462, xb + .0085), pr(1.236, .430, xb + .0085), pr(1.2255, .408, xb + .0085)], 5), .0018, 'steel', 8)))
    part('br_pb_covers', *[m for s_ in (1, -1) for m in [cut(plate(COVER, .0150, (xb + s_ * .0077, 0, 0), (0, 1, 0), (0, 0, 1), (), 'black_plastic', .0045, seg=3), [plate(inset(COVER, .0025), .0160, (xb + s_ * .0052, 0, 0), (0, 1, 0), (0, 0, 1), (), 'black_plastic', .0030, seg=2)])]], cyl((xb + .0150, 1.278, .382), (xb + .0162, 1.278, .382), .0042, 'steel_dark', 18, bevel=.0004)); lean(PARTS['br_pb_covers'])
    # fixed plate with the ratchet teeth on the tunnel side of the lever, two bolts, switch on top of its front corner
    xs = xb - .0175; tee = [(Pv.y + q * cos(t), Pv.z + q * sin(t)) for k in range(12) for q, t in ((.0385, 2.45 + k * .062), (.0355, 2.455 + k * .062))]
    sec = [(1.300, .352), (1.305, .372), (1.292, .402), (1.262, .414), (1.247, .420)] + tee + [(1.218, .368), (1.232, .352)]
    part('br_pb_bracket', plate(sec, .0032, (xs, 0, 0), (0, 1, 0), (0, 0, 1), [(Pv.y, Pv.z, .0055), (1.292, .368, .0045), (1.240, .364, .0045)], 'zinc_yellow', .0004), cyl((xs, Pv.y, Pv.z), Pv + X1 * .0112, .0049, 'zinc_yellow', 16), cyl(Pv + X1 * .0088, Pv + X1 * .0112, .0085, 'zinc_yellow', 20, bevel=.0006), nut((xs - .0018, Pv.y, Pv.z), -X1, .010), *[bolt((xs + .0018, y, z), X1, .008, .018) for y, z in ((1.292, .368), (1.240, .364))], cyl((xs, Pv.y, Pv.z), (xb - .0086, Pv.y, Pv.z), .0090, 'zinc', 20))
    w = V((xb - .0125, 1.2215, .4085)); part('br_pb_pawl', plate(round_poly([(-.007, -.010), (.007, -.012), (.012, .012), (.002, .014)], .003, 3), .0045, w, (0, 1, 0), (0, 0, 1), [(.004, .004, .0022)], 'steel', .0005), cyl(w + V((-.004, .004, .004)), w + V((.0215, .004, .004)), .0021, 'steel', 12))
    s_ = V((xs + .0005, 1.196, .428)); part('br_switch_parking', box(s_, (.010, .018, .022), 'black_plastic', .0015, 2), cyl(s_ + V((.004, .006, .004)), s_ + V((.010, .006, .004)), .0028, 'white_plastic', 12, bevel=.0006), plate(round_poly([(1.184, .400), (1.236, .372), (1.236, .384), (1.206, .420), (1.186, .420)], .003, 3), .0016, (xs - .0012, 0, 0), (0, 1, 0), (0, 0, 1), (), 'zinc', .0003), tube(smooth_path([s_ + V((0, -.002, .010)), s_ + V((-.002, -.004, .022)), s_ + V((-.006, -.016, .030))], 5), .0012, 'wire_L/Y', 6), box(s_ + V((-.007, -.024, .031)), (.008, .014, .008), 'white_plastic', .001, 1))
    # front cable: screwed end at the lever, along the tunnel to the equaliser
    e0 = Pv + V((0, .004, -.026)); eq = V((.045, 1.570, .372)); fr = smooth_path([e0 + V((0, .012, 0)), e0 + V((-.004, .055, -.004)), (.108, 1.370, .352), (.078, 1.450, .356), eq + V((.004, -.075, 0)), eq + V((0, -.040, 0))], 8)
    part('br_pb_adjustnut', cyl(e0 + V((0, -.034, 0)), e0 + V((0, .014, 0)), .0032, 'zinc_yellow', 14), nut(e0 + V((0, -.0058, 0)), (0, -1, 0), .007), plate(round_poly([(-.006, -.006), (.006, -.006), (.006, .006), (-.006, .006)], .001, 2), .001, e0 + V((0, -.0130, 0)), X1, (0, 0, 1), [(0, 0, .0034)], 'steel', .0002))
    m = len(fr); part('br_pb_cable_wire_front', tube(fr[:7] + [fr[6] + (fr[7] - fr[6]).normalized() * .004], .0015, 'steel', 8)); part('br_pb_cable_wire_eq', tube(fr[-10:] + [eq], .0015, 'steel', 8))          # the sheath stays on the floor, the bare ends of the wire move
    part('br_pb_cable_front', tube(fr[6:-6], .0050, 'hose', 12), cyl(fr[-7], fr[-10], .0068, 'zinc', 16), cyl(fr[6], fr[9], .0066, 'zinc', 16), plate(round_poly([(-.022, -.010), (.018, -.010), (.018, .010), (-.022, .010)], .004, 3), .0022, fr[-8] + V((0, 0, .0085)), X1, (0, 1, 0), [(-.014, 0, .0035)], 'zinc_yellow', .0004), bolt(fr[-8] + V((-.014, 0, .0073)), (0, 0, -1), .006, .014))
    T3 = round_poly([(-.034, -.008), (.034, -.008), (.034, .006), (.010, .012), (-.010, .012), (-.034, .006)], .004, 3)
    part('br_pb_equaliser', *[plate(T3, .004, eq + V((0, 0, g_ * .006)), X1, (0, 1, 0), [(-.026, 0, .0035), (.026, 0, .0035), (0, .003, .003)], 'zinc_yellow', .0005) for g_ in (1, -1)], *[cyl(eq + V((x, 0, -.010)), eq + V((x, 0, .010)), .0034, 'steel', 14) for x in (-.026, .026, 0)])
    part('br_pb_returnspring', *coilspring(eq + V((0, .008, 0)), eq + V((0, .088, .006)), .0070, .0028, 14))
    gb = eq + V((0, .092, .006)); part('br_pb_guide', box(gb + V((0, .0015, .006)), (.092, .003, .034), 'zinc_yellow', .0008, 1), box(gb + V((0, .012, .0225)), (.092, .022, .003), 'zinc_yellow', .0008, 1), *[bolt(gb + V((x, .013, .0212)), (0, 0, -1), .008, .012) for x in (-.012, .012)])
    c = Moved(B) if SMALL else Moved(B, 12.5) if BIG else B; lev = c.Q(611.5, 36, 97); tb_ = c.Q(611.5, 36, 144); f = c.rad()
    for s_, m_ in (('l', 1), ('r', -1)):
        M = lambda v: V((v.x * m_, v.y, v.z)); st = eq + V((m_ * .026, 0, 0)); gx = gb + V((m_ * .026, 0, 0)); mid = [(.106, 1.726, .285), (.160, 1.752, .311), (.240, 1.775, .309), (.335, 1.862, .254), (.460, 1.950, .240), (.562, 2.005, .252)]
        pts = smooth_path([gx + V((0, .004, 0)), gx + V((m_ * .008, .032, -.012))] + [V((q[0] * m_, q[1], q[2])) for q in mid] + [M(tb_ + f * .060), M(tb_ + f * .010)], 6)
        k = min(range(len(pts)), key=lambda i: abs(pts[i].x * m_ - .42)); dr = (pts[k + 1] - pts[k]).normalized()          # the clip on the body: behind it the sheath follows the wheel
        part('br_pb_cable_wire_r' + s_ + '_f', tube([st, gx, gx + V((0, .020, 0))], .0015, 'steel', 8), cyl(st - V((0, 0, .004)), st + V((0, 0, .004)), .0048, 'steel', 14))
        o = [tube(pts[:k + 1], .0058, 'hose', 12), cyl(gx - V((0, .008, 0)), gx + V((0, .026, 0)), .0082, 'zinc', 18, bevel=.0008), bellows(gx - V((0, .008, 0)), gx - V((0, .040, 0)), .0050, 5, amp=.0014)]
        q_ = [tube(pts[k:], .0058, 'hose', 12), cyl(M(tb_ - f * .006), M(tb_ + f * .030), .0060, 'zinc_yellow', 18), nut(M(tb_ + f * .0025), M(f), .0125), nut(M(tb_ - f * .0025), M(-f), .0125), cyl(M(tb_ + f * .022), M(tb_ + f * .044), .0078, 'zinc', 18, bevel=.0008), bellows(M(tb_ - f * .012), M(tb_ - f * .034), .0050, 4, amp=.0014)]
        part('br_pb_cable_r' + s_ + '_rear', *q_); part('br_pb_cable_wire_r' + s_ + '_r', tube([M(tb_ + f * .004), M(lev)], .0015, 'steel', 8), cyl(M(lev - c.tan() * .007), M(lev + c.tan() * .007), .0029, 'steel', 12)); print('PBPTS', s_, [round(x, 4) for p in (pts[k], M(tb_), M(lev), gx, st) for x in p], [round(x, 4) for p in (fr[6], e0 + V((0, .012, 0)), eq) for x in p])
        o += [ring(pts[k], dr, .0078, .0056, .014, 'zinc_yellow', 20), box(pts[k] + V((0, 0, .022)), (.020, .0022, .036), 'zinc_yellow', .0006, 1), bolt(pts[k] + V((0, -.0012, .034)), (0, -1, 0), .008, .012)]
        part('br_pb_cable_r' + s_, *o)
# --- end
import time
if YEAR >= 1999: fo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brakes_nb.py'); exec(compile(open(fo).read(), fo, 'exec'))
if YEAR < 1995: fo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brakes_1990.py'); exec(compile(open(fo).read(), fo, 'exec'))
def hydraulics(): booster(); lines(master(), abs_unit() if ABS else None)
for f in [f for f in (wheels, front_brakes_nb if YEAR >= 1999 else front_brakes, rear_brakes, hydraulics, pedals, parking) if f.__name__ in os.environ.get('BR', f.__name__)]: t = time.time(); f(); print(f.__name__, round(time.time() - t, 1), 's')
export('brakes')
