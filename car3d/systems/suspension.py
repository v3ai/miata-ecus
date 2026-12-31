"""Suspension and steering: subframes, arms, bushes, ball joints, uprights, hubs, dampers, springs, anti-roll bars, power steering rack, shafts and column.
Pivot points come from susp_if.py. The left side is built, the right side is its mirror. SU=front,rear,.. builds only some sections (for trials)."""
from lib import *
from susp_if import *
from susp_if import _cut as cut
def union(o, tools): return cut(o, tools, 'UNION')
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
reset(); np.random.seed(7); WANT = os.environ.get('SU', 'front,damper,rear,sub,bars,rack,column').split(',')
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
F_LINK_LOW = (.502, -.030, .2025)                                                       # eye of the front anti-roll bar link in the lower arm's tab
R_LINK_LOW = (.4885, 2.3690, .2130)                                                      # the same at the rear, above the square hole of the arm
NB = YEAR >= 1999; nb_ = -.0025 if NB else 0          # 1999-2005: hub and upright 2.5 mm further in, other links and damper tops (suspension_nb.py)
if NB: F_LINK_LOW = (.502, -.030, .2051)

# ================================================================ helpers
def resample(P, step, closed=True):
    P = np.array(P, float); Q = np.vstack([P, P[:1]]) if closed else P; L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; n = max(4, int(round(L[-1] / step))); t = np.linspace(0, L[-1], n + 1)
    return np.c_[np.interp(t, L, Q[:, 0]), np.interp(t, L, Q[:, 1])][:-1 if closed else None]
def curve2(P, n=6, closed=True): return [(p.x, p.y) for p in smooth_path([(a, b, 0) for a, b in P], n, closed)]
def circ(a, b, r, n=28): return [(a + r * math.cos(TAU * k / n), b + r * math.sin(TAU * k / n)) for k in range(n)]
def dist_poly(p, P):
    b = np.roll(P, -1, 0); d = b - P; out = np.full(len(p), 9.)
    for k in range(len(P)):
        q = p - P[k]; t = np.clip((q @ d[k]) / max(d[k] @ d[k], 1e-14), 0, 1); out = np.minimum(out, np.hypot(*(q - t[:, None] * d[k]).T))
    return out
def inside(p, P):
    c = np.zeros(len(p), bool); b = np.roll(P, 1, 0)
    for (x1, y1), (x2, y2) in zip(P, b):
        m = (y1 > p[:, 1]) != (y2 > p[:, 1]); c ^= m & (p[:, 0] < (x2 - x1) * (p[:, 1] - y1) / ((y2 - y1) or 1e-12) + x1)
    return c
def stamp(outline, holes, faces, place, material='black_paint', grid=.0125, rings=(.0014, .0045, .0100), step=.0085, name='stamp', hstep=.0050, more=()):
    """Pressed sheet or box from a plan outline. faces = (top, bot): f(d_edge, d_hole, u, v) = height of each face; place(u, v, w) puts them on the car."""
    top, bot = faces; loops = [resample(outline, step)] + [resample(h, hstep) for h in holes]
    for i, P in enumerate(loops):
        ar = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); loops[i] = P if (ar > 0) == (i == 0) else P[::-1]          # solid on the left hand
    def sd(p):
        de = dist_poly(p, loops[0]); dh = np.full(len(p), 9.); ok = inside(p, loops[0])
        for h in loops[1:]: dh = np.minimum(dh, dist_poly(p, h)); ok &= ~inside(p, h)
        return de, dh, ok
    pts = list(loops)
    for P in loops:
        t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.maximum(np.hypot(*t.T), 1e-12)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
        for r in rings:
            q = P + n * r; q = q[::2] if r > .012 and len(rings) < 6 else q; de, dh, ok = sd(q); pts.append(q[ok & (np.minimum(de, dh) > r * .9)])
    lo, hi = loops[0].min(0), loops[0].max(0); gx, gy = np.meshgrid(np.arange(lo[0], hi[0], grid), np.arange(lo[1], hi[1], grid * .87)); gx[1::2] += grid / 2; g = np.c_[gx.ravel(), gy.ravel()]
    de, dh, ok = sd(g); pts.append(g[ok & (np.minimum(de, dh) > rings[-1] + grid * .5)])
    for m_, st_ in more: q = resample(m_, st_); de, dh, ok = sd(q); pts.append(q[ok & (np.minimum(de, dh) > .0008)])          # edges of dents: points along them keep them crisp
    P = np.vstack([q for q in pts if len(q)]); E = []; b = 0
    for q in loops: E += [(b + k, b + (k + 1) % len(q)) for k in range(len(q))]; b += len(q)
    vo, eo, fo, *_ = delaunay_2d_cdt([V((float(a), float(c))) for a, c in P], E, [], 0, 1e-7); vo = np.array([(v.x, v.y) for v in vo]); fo = np.array([f for f in fo if len(f) == 3])
    fo = fo[sd(vo[fo].mean(1))[2]]; de, dh, _ = sd(vo); n = len(vo); u, v = vo.T; T = place(u, v, top(de, dh, u, v)); B = place(u, v, bot(de, dh, u, v))
    fs = [tuple(map(int, f)) for f in fo] + [tuple(int(i) + n for i in f[::-1]) for f in fo]; cnt = {(int(f[i]), int(f[(i + 1) % 3])) for f in fo for i in range(3)}
    fs += [(b_, a_, a_ + n, b_ + n) for a_, b_ in cnt if (b_, a_) not in cnt]
    used = np.unique(fo); mp = -np.ones(2 * n, int); keep = np.r_[used, used + n]; mp[keep] = np.arange(len(keep)); o = new(name, np.vstack([T, B])[keep], [tuple(int(mp[i]) for i in f) for f in fs], material); fix_normals(o); return o
def plane(o, u, v):
    u, v = V(u).normalized(), V(v); v = (v - u * v.dot(u)).normalized(); w = u.cross(v); o, u, v, w = map(np.array, (o, u, v, w)); return lambda a, b, c: o + np.outer(a, u) + np.outer(b, v) + np.outer(c, w)
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rnd(d, r): return r - np.sqrt(np.maximum(0, r * r - (r - np.clip(d, 0, r)) ** 2))            # how far a rounded edge falls below the face
def channel(h, fl, t=.0028, r=.006, extra=None):
    """Heights of a pressed channel: rounded shoulder, flange turned down to h - fl."""
    f = lambda d, u, v: h - rnd(d, r) + (extra(u, v, d) if extra else 0)
    return (lambda de, dh, u, v: f(np.minimum(de, dh), u, v)), (lambda de, dh, u, v: np.where(np.minimum(de, dh) < t * .9, h - fl, f(np.minimum(de, dh), u, v) - t * (1 + .8 * (np.minimum(de, dh) < t * 2))))
def lipped(h, lip=.0045, t=.0026, run=.012, extra=None, sgn=1):
    """Half of a welded box: flat lip, then a dome of height h (sgn -1: the lower half). Holes keep the full height."""
    f = lambda de, dh, u, v: sgn * (h * ss(de, lip, lip + run) + t - rnd(dh, .002)) + (extra(u, v, de) if extra else 0); b = lambda de, dh, u, v: f(de, dh, u, v) - sgn * t
    return (f, b) if sgn > 0 else (b, f)
def flat(t, r=.0008): return (lambda de, dh, u, v: t / 2 - rnd(np.minimum(de, dh), r)), (lambda de, dh, u, v: -t / 2 + rnd(np.minimum(de, dh), r))
def sheet_plate(P, holes, o, u, v, t=.003, material='black_paint', **k): return stamp(P, holes, flat(t), plane(o, u, v), material, grid=.012, rings=(.0008,), step=.007, **k)
def weld(path, r=.0028, material='black_paint', closed=False):
    P = [V(p) for p in path]; n = len(P); Q = []
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; k = max(1, int((b - a).length / .0045)); Q += [a.lerp(b, j / k) for j in range(k)]
    if not closed: Q.append(P[-1])
    if len(Q) < 4: Q = [P[0].lerp(P[-1], k / 4) for k in range(5)]
    return tube(Q, [r * (.8 + .3 * (i % 2) + .15 * np.random.rand()) for i in range(len(Q))], material, 6, 'weld', closed)
def _fr(axis, ref=None):
    a = V(axis).normalized(); r = V(ref) if ref else (Z if abs(a.z) < .9 else X); u = (r - a * r.dot(a)).normalized(); return a, u, a.cross(u)
def arc(c, axis, r, a0, a1, n=16, ref=None):
    a, u, w = _fr(axis, ref); c = V(c); return [c + (u * math.cos(math.radians(t)) + w * math.sin(math.radians(t))) * r for t in np.linspace(a0, a1, n)]
def eye(c, axis, L, ro, ri, material='black_paint', seg=40): return ring(c, axis, ro, ri, L, material, seg, .0009)
def cast(objs, vox=.0024, it=5, ratio=.24, material='cast_iron', name='cast'):
    """Melt overlapping solids into one casting with soft fillets."""
    o = join(objs, name); mod(o, 'REMESH', mode='VOXEL', voxel_size=vox); apply(o); mod(o, 'SMOOTH', factor=.5, iterations=it); mod(o, 'DECIMATE', ratio=ratio); apply(o); o.data.materials.clear(); o.data.materials.append(mat(material))
    for p in o.data.polygons: p.material_index = 0
    fix_normals(o); return o
def bar(P, r, material='steel', n=5, seg=16):
    S = smooth_path(P, n); m = len(S) - 1; return tube(S, [float(np.interp(i / m * (len(P) - 1), range(len(P)), r)) for i in range(m + 1)], material, seg)
def rrect(c, u, v, a, b, r, n=4):
    """Rounded rectangle in space: centre, axes, half sizes."""
    c, u, v = V(c), V(u).normalized(), V(v).normalized(); return [c + u * p + v * q for p, q in round_poly([(-a, -b), (a, -b), (a, b), (-a, b)], r, n)]
def loft_s(secs, n=5, material='black_paint', cap=True):
    m = len(secs[0]); cols = [smooth_path([s[k] for s in secs], n) for k in range(m)]; return loft([[cols[k][i] for k in range(m)] for i in range(len(cols[0]))], material, 'loft', cap)
def spline_shaft(p0, p1, r, teeth=36, depth=.0006, material='steel'):
    a, u, w = _fr(V(p1) - V(p0)); return loft([[V(p) + (u * math.cos(math.pi * k / teeth) + w * math.sin(math.pi * k / teeth)) * (r - (depth if k % 2 else 0)) for k in range(2 * teeth)] for p in (p0, p1)], material)
def thread(p0, p1, r, pitch=.0015, material='steel', seg=14):
    """Threaded rod end (grooves as rings, reads as a thread)."""
    p0, p1 = V(p0), V(p1); L = (p1 - p0).length; n = max(2, int(L / pitch / 1.4)); pr = [(0, 0)]
    for k in range(n): pr += [(L * k / n, r - pitch * .5), (L * (k + .5) / n, r)]
    return lathe(pr + [(L, r - pitch * .55), (L, 0)], p0, p1 - p0, seg, material)
def rot_to(a, deg=0):
    a, u, w = _fr(a); t = math.radians(deg); u2 = u * math.cos(t) + w * math.sin(t); return Matrix((u2, a.cross(u2), a)).transposed()
def hexn(at, axis, d, h, bore, material='zinc'):
    """Hexagon with a real hole, for a stud that is drawn with its own thread."""
    a, u, w = _fr(axis); at = V(at); hx = [at + (u * math.cos(TAU * k / 6) + w * math.sin(TAU * k / 6)) * d * .895 for k in range(6)]; return cut(loft([hx, [p + a * h for p in hx]], material), [cyl(at - a * .002, at + a * (h + .002), bore, material, 20)])
def cnut(at, axis, d, material='zinc', pin=True):
    """Castle nut on its thread, with split pin; `at` = seat."""
    a, u, w = _fr(axis); at = V(at); h = d * .95; b = hexn(at, a, d, d * .72, d / 2 + .0001, material); c = cut(ring(at + a * (d * .72 + h) / 2, a, d * .66, d / 2 + .0001, h - d * .72, material, 24, .0004), [box(at + a * h, (d * .2, d * 1.6, d * .36), bevel=0, rot=rot_to(a, t)) for t in (0, 60, 120)])
    o = [b, c]
    if pin: p = at + a * d * .87; o += [tube([p - u * d * .95, p + u * d * .8], .0013, 'zinc', 8), ring(p - u * d * 1.05, w, .0032, .0017, .0014, 'zinc', 12, .0003), tube([p + u * d * .8, p + u * d * .95 + a * .002, p + u * d * .75 + a * d * .5], .0009, 'zinc', 6), tube([p + u * d * .8, p + u * d * .95 - a * .001, p + u * d * .85 - a * d * .55], .0009, 'zinc', 6)]
    return join(o, 'cnut')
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
def part(pid, *objs, smooth=35):
    """As in lib, but thins out dense meshes first (many small round pieces here)."""
    o = join([q for q in objs if q], pid + '_j') if len(objs) > 1 else objs[0]; n = tris(o); r = 1 if n < 900 or "arm_lower_r" in pid else .80 if "subframe" in pid or "arm_lower" in pid else .60 if n < 3000 else .47
    outward(o)
    if r < 1: mod(o, 'DECIMATE', ratio=r); apply(o)
    return _part(pid, o, smooth=smooth)
def both(pid, *o, smooth=35):
    """su_..._f -> su_..._fl and its mirror image su_..._fr."""
    l = part(pid + 'l', *o, smooth=smooth); _part(pid + 'r', mirror(l, pid + 'r_tmp'), smooth=smooth); return l
def saddle(o, eyes, R=.0229, half=.034):
    """The sheets of an arm lie round its eyes: what would stand inside a tube along y is pushed out into the tube's wall."""
    for v in o.data.vertices:
        for c in eyes:
            x, z = v.co.x - c.x, v.co.z - c.z; r = math.hypot(x, z)
            if r < R and abs(v.co.y - c.y) < half and r > 1e-4: f = (R + .03 * r) / r; v.co.x = c.x + x * f; v.co.z = c.z + z * f; break
def bush(c, axis, L, ro, ri=.0065, rs=.0095, lip=.003, seg=32):
    """Rubber bush pressed into an eye of length L, with its steel sleeve standing proud at both ends."""
    h = L / 2; e = .0035; q = min(rs + .008, ro + lip - .0022); rub = lathe([(-h - e, rs), (-h - e + .003, rs + .005), (-h - e, q), (-h - e, ro + lip - .001), (-h - e + .001, ro + lip), (-h, ro + lip), (-h, ro), (h, ro), (h, ro + lip), (h + e - .001, ro + lip), (h + e, ro + lip - .001), (h + e, q), (h + e - .003, rs + .005), (h + e, rs)], c, axis, seg, 'rubber', closed=True)
    return join([rub, ring(c, axis, rs, ri, L + 2 * e + .003, 'steel', 28, .0006)], 'bush')
def freenut(at, axis, d, material='zinc_yellow', washer=0, wt=.0024):
    """Nut as a piece of its own (hollow, so that the bolt can be drawn out); `at` = its seat, a washer lies under it."""
    a = V(axis).normalized(); at = V(at); return join(([ring(at - a * wt / 2, a, washer, d / 2 + .0003, wt, 'zinc', 24)] if washer else []) + [hexn(at, a, d, d * .8, d / 2 + .0002, material)], 'freenut')
def cam_bolt(c, L, d=.012, side=1, lens=.021):
    """Adjusting cam bolt along y: head with its eccentric plate at one end (side 1: front), loose plate and nut at the other."""
    c = V(c); a = Y * -side; h = c + a * L / 2; o = [bolt(h + a * .0035, a, d, L + .020, 'zinc_yellow')]
    for k, s in ((0, 1), (1, -1)):
        p = c + a * s * (L / 2 + .0018); o.append(ring(p + Z * .0045, Y, lens, d / 2 + .0002 if k else .004, .0034, 'zinc_yellow', 40)); o += [box(p + a * s * .0017 + Z * .0045 + (Z * math.cos(t) + X * math.sin(t)) * (lens - .003), (.0008, .0006, .005), 'zinc_yellow', 0, rot=Matrix.Rotation(t, 3, 'Y')) for t in (-.6, -.4, -.2, 0, .2, .4, .6)]
        if not k: head, o = o, []
    return join(head, 'cam'), join(o + [freenut(c - a * (L / 2 + .0035), -a, d)], 'camnut')
def ball_stud(c, up, rb, r_seat, seat, tip, d, material='steel_polished'):
    """Ball and tapered stud along `up`: taper reaches the thread at `seat`, thread from there to `tip` (distances from the ball's centre)."""
    pr = [(-rb * .93, 0), (-rb * .93, rb * .36)] + [(rb * math.sin(t), rb * math.cos(t)) for t in np.linspace(-1.2, .95, 14)] + [(rb * 1.25, r_seat * .82), (rb * 1.6, r_seat), (seat, d / 2 + .0008), (seat, 0)]
    return join([lathe(pr, c, up, 28, material), thread(V(c) + V(up).normalized() * seat, V(c) + V(up).normalized() * tip, d / 2, .0014)], 'stud')
def boot_rubber(c, axis, prof, material='rubber', wall=.0016, seg=36): return lathe(list(prof) + [(d, r - wall) for d, r in prof[::-1]], c, axis, seg, material, closed=True)
def balls(c, axis, R, r, n, phase=0, material='steel_polished'):
    a, u, w = _fr(axis); bm = bmesh.new()
    for k in range(n): t = TAU * k / n + phase; bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=r, matrix=Matrix.Translation(V(c) + (u * math.cos(t) + w * math.sin(t)) * R))
    return new('balls', material=material, bm=bm)
def studs(face, zc, y0, lug=.0285):
    o = []
    for a in (0, TAU / 4, TAU / 2, TAU * .75):
        p = V((face, y0 + .05 * math.sin(a), zc + .05 * math.cos(a))); o += [cyl(p - X * .0095, p + X * .0068, .0066, 'zinc', 20), cyl(p - X * .0140, p - X * .0095, .0095, 'zinc', 24, bevel=.0008), thread(p + X * .0068, p + X * (lug - .004), .0060, .0015, 'zinc', 16), cyl(p + X * (lug - .004), p + X * lug, .0050, 'zinc', 16, bevel=.0008)]
    return o

# ================================================================ front corner
if 'front' in WANT:
    f0, f1 = V(F_UP[0]), V(F_UP[1]); ub, lb, tr = V(F_UBJ), V(F_LBJ), V(F_TRE); kp = (ub - lb).normalized()
    # upper arm: one pressed channel in the plane through its axis and the ball joint's seat
    ax = (f1 - f0).normalized(); mid = f0 + ax * (ub - f0).dot(ax); top = ub + Z * .012; ou = (top - mid).normalized(); L = (top - mid).length; pl = plane(mid, ou, ax); t0, t1 = (f0 - mid).dot(ax), (f1 - mid).dot(ax); un = ou.cross(ax); un = un if un.z < 0 else -un
    sgn_w = 1 if V(ou.cross(ax)).z > 0 else -1; pl_up = lambda a, b, c: pl(a, b, c * sgn_w)
    P = curve2([(.016, t0 - .017), (.050, t0 - .013), (.100, -.093), (.160, -.066), (.210, -.040), (L - .008, -.0325)], 6, False) + [(L + .033 * math.sin(math.radians(a)), -.033 * math.cos(math.radians(a))) for a in range(0, 181, 12)] + curve2([(L - .008, .0325), (.210, .040), (.160, .062), (.100, .088), (.050, t1 + .013), (.016, t1 + .017)], 6, False) \
        + curve2([(.016, t1 - .017), (.036, t1 - .021), (.062, .056), (.080, .030), (.085, 0), (.080, -.032), (.062, -.060), (.036, t0 + .021), (.016, t0 + .017)], 6, False)
    H = curve2([(.109, -.030), (.107, -.004), (.112, .026), (.127, .038), (.148, .034), (.178, .024), (.200, .013), (.207, -.003), (.200, -.020), (.176, -.036), (.150, -.047), (.124, -.046)], 5)
    seat = lambda u, v, d: .0035 * (1 - ss(np.hypot(u - L, v), .0225, .0275)) - .0022 * np.exp(-((np.hypot(u - .098, np.abs(v) - .055) / .009) ** 2))
    arm = stamp(P, [H, circ(.098, -.055, .0045, 14), circ(.098, .055, .0045, 14)], channel(.007, .019, extra=seat), pl_up)
    eyes = [eye(p, ax, .049, .0245, .0218) for p in (f0, f1)]; ws = []
    for p in (f0, f1): q = p + ou * .0235; ws += [weld([q + ax * (s * .0165) - un * .007 + ou * .002, q + ax * (s * .018) + un * .008 + ou * .002], .003) for s in (-1, 1)] + [weld([p + ou * .0225 - un * .0085 + ax * s for s in (-.015, .015)], .0032)]
    both('su_arm_upper_f', arm, *eyes, *ws)
    for p, n in ((f0, 'front'), (f1, 'rear')): both(f'su_bush_upper_{n}_f', bush(p, ax, .049, .0216, .0072, .0110))
    a = -ax; h = f0 + a * .030; e = f1 + ax * .030                                       # long pivot bolt with its big washers
    both('su_bolt_upper_f', bolt(h + a * .0032, a, .014, .02, 'zinc_yellow'), cyl(h + a * .003, e + ax * .024, .007, 'zinc_yellow', 20, bevel=.001), ring(h + a * .0016, a, .0245, .0068, .0032, 'zinc_yellow'))
    both('su_nut_upper_f', ring(e + ax * .0016, a, .0245, .0072, .0032, 'zinc_yellow'), ring(e + ax * .0045, a, .0125, .0072, .0026, 'zinc', 24), freenut(e + ax * .006, ax, .014))
    # upper ball joint: pressed in from above
    both('su_balljoint_upper_f', lathe([(.0205, 0), (.0205, .0135), (.0195, .0160), (.0165, .0170), (.0160, .0205), (.0140, .0212), (-.004, .0212), (-.0045, .0225), (-.0075, .0225), (-.008, .0205), (-.0125, .0190), (-.0125, .0120), (-.0085, .0118), (.0, .0138), (.008, .0128), (.0125, .0075), (.0135, 0)], ub, Z, 48, 'steel_dark'), ring(ub + Z * .0168, Z, .0225, .0185, .0015, 'steel', 40, .0004))
    both('su_ballseat_upper_f', lathe([(.0114, 0), (.0110, .0035), (.0075, .0085), (.0, .0113), (-.0045, .0103), (-.0085, .0098), (-.0085, .0116), (.0, .0136), (.008, .0126), (.0122, .0070), (.0122, 0)], ub, Z, 32, 'natural_plastic'))
    both('su_ballstud_upper_f', ball_stud(ub, -kp, .0111, .0078, .0325, .0480, .012))
    both('su_ballboot_upper_f', boot_rubber(ub, -Z, [(.0100, .0215), (.0125, .0222), (.0150, .0205), (.0180, .0175), (.0205, .0125), (.0215, .0100), (.0230, .0098)]), ring(ub - Z * .0108, Z, .0226, .0212, .0022, 'steel_dark', 40, .0004))
    both('su_ballnut_upper_f', cnut(ub - kp * .0335, -kp, .012))

    # lower arm: two pressed halves welded at a flange, cup for the damper, forked end for the ball joint
    c0, c1 = V(F_LOW[0]), V(F_LOW[1]); fx = lambda px: c0.x + (670 - px) * .000586; fy = lambda py: c0.y + (py - 1912) * .000664
    pts = [(640, 1880), (600, 1866), (560, 1851), (500, 1826), (440, 1806), (380, 1799), (300, 1797), (215, 1806), (168, 1822)], [(168, 1938), (215, 1948), (300, 1960), (370, 1984), (430, 2024), (478, 2080), (503, 2150), (516, 2240), (526, 2320), (545, 2382), (585, 2424), (640, 2438)], [(640, 2378), (615, 2364), (612, 2330), (627, 2250), (633, 2150), (629, 2050), (618, 1985), (616, 1950), (640, 1942)]
    P = sum([curve2([(fx(a), fy(b)) for a, b in q], 5, False) for q in pts], [])
    sl = (lb.z + .006 - c0.z) / (lb.x - c0.x); pz = lambda u, v, w: np.c_[u, v, c0.z + (u - c0.x) * sl + w]; pzd = lambda u, v, w: pz(u, v, w - 2e-5); dip = lambda u, v, d: -.0055 * np.exp(-((np.hypot(u - fx(520), v - fy(1995)) / .030) ** 4)) - .004 * np.exp(-(((u - fx(562)) / .016) ** 2 + ((v - fy(2110)) / .055) ** 2) ** 2)
    big = [circ(fx(520), fy(1995), .0195), circ(fx(568), fy(2312), .0060, 16)]; low = [circ(fx(520), fy(1995), .0225), circ(fx(378), fy(1908), .0165), circ(fx(568), fy(2312), .0100, 20), circ(fx(570), fy(2170), .0120, 22), circ(fx(255), fy(1868), .0050, 14)]
    up = stamp(P, big, lipped(.013, extra=dip), pz); dn = stamp(P, low, lipped(.014, sgn=-1, extra=lambda u, v, d: .0050 * (1 - ss(np.hypot(u - fx(520), v - fy(1995)), .030, .040)) + .0040 * (1 - ss(np.hypot(u - fx(378), v - fy(1908)), .022, .028))), pzd, more=[(circ(fx(520), fy(1995), r), .0055) for r in (.030, .040)] + [(circ(fx(378), fy(1908), r), .005) for r in (.022, .028)], rings=(.0014, .0045, .0105, .0165))
    eyes = [eye(p, Y, .060, .0245, .0218) for p in (c0, c1)]
    ws = [weld([c0 + V((.0235, s * .024, .010)), c0 + V((.026, s * .023, -.008))], .0032) for s in (-1, 1)] + [weld([c1 + V((.0235, s * .020, .010)), c1 + V((.026, s * .020, -.008))], .0032) for s in (-1, 1)] + [weld([c + V((.021, s, .0135)) for s in (-.020, 0, .020)], .003) for c in (c0, c1)]
    dl = V(F_DAMPER_LOW); wall = []                                                       # damper cup: a drawn bracket standing on the arm
    for s in (-1, 1):
        wall.append(stamp([(-.044, -.030), (.052, -.034), (.052, -.022), (.030, -.010), (.017, .012), (.008, .0165), (-.008, .0165), (-.017, .012), (-.030, -.010), (-.044, -.016)], [circ(0, 0, .0063, 20)], flat(.0034), plane(dl + Y * s * .0232, X, Z), rings=(.001, .003), grid=.009)); wall.append(ring(dl + Y * s * .0262, Y, .0125, .0063, .0028, 'black_paint', 28))
    wall += [box(dl + V((-.046, 0, -.024)), (.0034, .050, .022), 'black_paint', .001), box(dl + V((.053, 0, -.027)), (.0034, .050, .016), 'black_paint', .001), sheet_plate(round_poly([(-.050, -.036), (.058, -.036), (.058, .036), (-.050, .036)], .008), [circ(.030, 0, .0065, 16)], dl + V((0, 0, -.0315)), X, Y, .0030)]
    wall += [weld([dl + V((-.046, s * .0345, -.0315)), dl + V((.052, s * .0345, -.0325))], .0026) for s in (-1, 1)]
    ta = V(F_LINK_LOW); tabs = [stamp([(-.013, -.024), (.013, -.024), (.012, .004), (.007, .0105), (-.007, .0105), (-.012, .004)], [circ(0, 0, .0053, 16)], flat(.0030), plane(ta + Y * s, X, Z), rings=(.001,), grid=.009) for s in ((.0150,) if NB else (-.0150, .0150))] + [box(ta + V((0, 0, -.0235)), (.027, .034, .003), 'black_paint', .001)]     # tab for the anti-roll bar link
    fe = V((lb.x - .032, lb.y, lb.z + .004)); fork = [box(fe + V((-.008, s * .0365, -.002)), (.044, .0042, .034), 'black_paint', .0015) for s in (-1, 1)] + [box(fe + V((-.012, 0, .0165)), (.038, .074, .0034), 'black_paint', .0012)]
    room = lambda: [bar([lb + V((.030, 0, -.001)), lb + V((-.030, 0, -.001)), lb + V((-.064, 0, .001))], [.0150, .0150, .0125], n=3, seg=16), cyl(lb + V((-.0720, 0, -.0095)), lb + V((-.0720, 0, .0110)), .0136, seg=24)]
    for q in (up, dn): cut(q, room()); saddle(q, (c0, c1))
    both('su_arm_lower_f', up, dn, *eyes, *ws, *wall, *tabs, *fork)
    for p, n in ((c0, 'front'), (c1, 'rear')): both(f'su_bush_lower_{n}_f', bush(p, Y, .060, .0216, .0068, .0105)); cb = cam_bolt(p, .0820, .0125, 1 if n == 'front' else -1); both(f'su_cambolt_lower_{n}_f', cb[0]); both(f'su_camnut_lower_{n}_f', cb[1])
    # lower ball joint: forged housing bolted into the arm's end
    hb = cast([cyl(lb - Z * .017, lb + Z * .012, .0225, seg=40), bar([lb + V((-.010, 0, -.004)), lb + V((-.030, 0, -.001)), lb + V((-.062, 0, .001))], [.013, .011, .009]), cyl(lb + V((-.030, -.0335, -.001)), lb + V((-.030, .0335, -.001)), .0105, seg=24), cyl(lb + V((-.0720, 0, -.008)), lb + V((-.0720, 0, .0095)), .0125, seg=24)], .0019, 4, .22, 'steel_dark')
    hb = cut(hb, [cyl(lb - Z * .0131, lb + Z * .03, .0145, seg=32), cyl(lb + V((-.030, -.05, -.001)), lb + V((-.030, .05, -.001)), .0058, seg=16), cyl(lb + V((-.0720, 0, -.03)), lb + V((-.0720, 0, .03)), .0052, seg=16)])
    both('su_balljoint_lower_f', hb, ring(lb + Z * .0105, Z, .0215, .0145, .004, 'steel_dark', 40), cyl(lb - Z * .0185, lb - Z * .0145, .0175, 'steel_dark', 36, bevel=.001))
    both('su_ballseat_lower_f', lathe([(-.0123, 0), (-.0119, .0035), (-.0103, .0068), (-.0075, .0097), (-.004, .0118), (.0, .0123), (.005, .0112), (.0085, .0105), (.0085, .0140), (-.0125, .0140), (-.0128, 0)], lb, Z, 32, 'natural_plastic'))
    both('su_ballstud_lower_f', ball_stud(lb, kp, .0120, .0088, .0445, .0630, .014))
    both('su_ballboot_lower_f', boot_rubber(lb, Z, [(.0110, .0218), (.0140, .0226), (.0175, .0212), (.0205, .0180), (.0230, .0130), (.0240, .0106), (.0256, .0104)]), ring(lb + Z * .0125, Z, .0230, .0214, .0022, 'steel_dark', 40, .0004))
    both('su_ballnut_lower_f', cnut(lb + kp * .0455, kp, .014))
    q = lb + V((-.030, 0, -.001)); both('su_balljoint_bolts_f', bolt(q + Y * .0390, Y, .012, .084), nut(q - Y * .0390, -Y, .012), ring(q - Y * .0376, Y, .0115, .0062, .0025, 'zinc', 24), bolt(lb + V((-.0720, 0, .0265)), Z, .010, .038))
    both('su_bolt_damper_f', bolt(dl + Y * .0277, Y, .012, .0715)); both('su_nut_damper_f', freenut(dl - Y * .0302, -Y, .012, washer=.0110))

    # upright with its spindle
    w = V(F_WHEEL); fs = V((F_SHIELD_FACE, 0, w.z)); us = ub - kp * .024; ls = lb + kp * .0350; abs_ = V(F_ABS_SENSOR)
    body = [cyl(fs - X * .020, fs - X * .0005, .0345, seg=40), cyl(fs - X * .017, fs - X * .003, .040, seg=40),
            cyl(us - kp * .0090, us + kp * .0085, .0170, seg=32), bar([us, us + V((.012, -.001, -.004)), V((.6420 + nb_, .002, .345)), V((.6500 + nb_, 0, w.z + .018)), V((.6530 + nb_, -.002, w.z))], [.0150, .0155, .0175, .0215, .024], n=6, seg=20),
            bar([V((.6530 + nb_, -.002, w.z - .005)), V((.6540 + nb_, -.006, .240)), ls + V((-.001, .001, .004))], [.024, .020, .0165], seg=20), cyl(ls - kp * .0095, ls + kp * .0095, .0195, seg=32),
            bar([ls + V((0, -.004, .002)), V((.6590 + nb_, -.050, .2190)), V((.6630 + nb_, -.086, .2260)), tr + Z * .0320], [.0145, .0125, .0110, .0130], seg=20), cyl(tr + Z * .0235, tr + Z * .0405, .0155, seg=28)]
    for (x, y, z), h in zip(F_CALIPER_BOLTS, (.318, .262)): body += [cyl((x - .0165, y, z), (x - .0003, y, z), .0135, seg=28), bar([(.6545 + nb_, .012, h), (.6630 + nb_, y * .62, z * .5 + h * .5), (x - .0085, y - .004, z)], [.017, .0125, .0100], seg=18)]
    body += [cyl(V(b) - X * .012, V(b) - X * .0003, .0085, seg=18) for b in F_SHIELD_BOLTS] + [bar([(.6600 + nb_, abs_.y * .35, w.z + (abs_.z - w.z) * .35), (.6640 + nb_, abs_.y, abs_.z)], [.012, .013]), cyl((.6590 + nb_, abs_.y, abs_.z), (.6695 + nb_, abs_.y, abs_.z), .0135, seg=24)]
    kn = cast(body, .0024, 6, .24)
    e_ = (X - kp * X.dot(kp)).normalized(); kn = cut(kn, [lathe([(.010, 0), (.010, .0088), (.0178, .0079), (.0325, .0069), (.060, .0069), (.060, 0)], ub, -kp, 24, 'cast_iron'), cyl(ub, ub - kp * .0236, .0270, seg=32), cyl(ub - kp * .0334, ub - kp * .0520, .0135, seg=24),
             lathe([(.010, 0), (.010, .0100), (.0192, .0089), (.0445, .0079), (.050, .0079), (.050, 0)], lb, kp, 24, 'cast_iron'), cyl(lb + kp * .0454, lb + kp * .0690, .0142, seg=24), box(lb + kp * .0571 - e_ * .020, (.0403, .0272, .0221), 'cast_iron', 0, rot=Matrix((e_, kp.cross(e_), kp)).transposed()), lathe([(.0100, 0), (.0100, .0087), (.0170, .0076), (.0410, .0069), (.0600, .0069), (.0600, 0)], tr, Z, 20, 'cast_iron'), cyl((.63, abs_.y, abs_.z), (.69, abs_.y, abs_.z), .0090, seg=24)] + [cyl((x - .03, y, z), (x + .01, y, z), .0062, seg=18) for x, y, z in F_CALIPER_BOLTS] + [cyl((x - .02, y, z), (x + .01, y, z), .0031, seg=12) for x, y, z in F_SHIELD_BOLTS])
    sp = lathe([(-.004, 0), (-.004, .0300), (.0045, .0300), (.0055, .0215), (.0065, .0205), (.0085, .0175), (.0125, .0150), (.0820, .0150), (.0835, .0128), (.0850, .0115), (.0880, .0112), (.0880, 0)], fs, X, 48, 'steel')
    both('su_upright_f', kn, sp, thread(fs + X * .0875, fs + X * .1040, .0110, .0015))
    # hub: flange, drum with the two outer ball races, centring neck
    k = F_HUB_FACE - fs.x; Rb = .0265                                                  # ball circle
    hub = lathe([(k + .0085, .0240), (k + .0085, .0265), (k + .0075, .0274), (k, .0276), (k, .0612), (k - .0032, .0645), (k - .0085, .0648), (k - .0095, .0640), (k - .0095, .0425), (k - .0130, .0385), (.0220, .0375), (.0215, .0365), (.0090, .0365), (.0080, .0355), (.0080, .0335), (.0190, .0335)]
                + [(.0245 + .0052 * math.sin(t), Rb + .0052 * math.cos(t) + .0002) for t in np.linspace(-.9, 1.3, 7)] + [(.0320, .0305), (.0400, .0305)] + [(.0480 + .0052 * math.sin(t), Rb + .0052 * math.cos(t) + .0002) for t in np.linspace(-1.3, .9, 7)] + [(.0540, .0325), (.0600, .0325), (.0610, .0240)], fs, X, 72, 'steel', closed=True)
    hub = cut(hub, [cyl((F_HUB_FACE - .03, .05 * math.sin(a), w.z + .05 * math.cos(a)), (F_HUB_FACE + .01, .05 * math.sin(a), w.z + .05 * math.cos(a)), r, seg=22) for a, r in ((0, .0068), (TAU / 4, .0068), (TAU / 2, .0068), (TAU * .75, .0068), (TAU / 8, .0042), (TAU * 5 / 8, .0042))])
    both('su_hub_f', hub); O = []
    for cx, s in ((.0245, 1), (.0480, -1)):
        O.append(lathe([(cx - s * .0110, .0152), (cx - s * .0110, .0235), (cx - s * .0040, .0238)] + [(cx + s * .0050 * math.sin(t), Rb - .0052 * math.cos(t)) for t in np.linspace(-.7, 1.1, 6)] + [(cx + s * .0115, .0195), (cx + s * .0115, .0152)], fs, X, 48, 'steel_polished', closed=True))
        O += [ring(fs + X * (cx + s * .0008), X, Rb + .0012, Rb - .0012, .0085, 'natural_plastic', 48, .0004), balls(fs + X * cx, X, Rb, .0050, 12, 0 if s > 0 else .26)]
    O += [lathe([(.0085, .0185), (.0085, .0332), (.0125, .0332), (.0125, .0215), (.0105, .0182)], fs, X, 48, 'rubber', closed=True)]
    both('su_wheelbearing_f', *O); both('su_studs_f', *studs(F_HUB_FACE, w.z, 0))
    n0 = fs + X * .0875; both('su_hubnut_f', ring(n0 - X * .0015, X, .0190, .0113, .0030, 'zinc_yellow', 36), hexn(n0, X, .0184 / .895, .0105, .0111, 'zinc_yellow'), ring(n0 + X * .0120, X, .0135, .0111, .0040, 'zinc_yellow', 32, .0006))
    both('su_hubcap_f', lathe([(.0344, 0), (.0340, .0165), (.0322, .0205), (.0215, .0235), (.0110, .0232), (-.0010, .0226), (-.0010, .0236), (.0085, .0238), (.0088, .0268), (.0100, .0270), (.0115, .0262), (.0220, .0245), (.0330, .0215), (.0350, .0170), (.0354, 0)], (F_HUB_FACE, 0, w.z), X, 56, 'zinc'))

if NB: _f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'suspension_nb.py'); exec(compile(open(_f).read(), _f, 'exec'))
# ================================================================ dampers and springs
def pspring(p0, a, L, r, wire, turns, close=.75):
    """Coil spring with closed ends whose coils stand closer at the bottom."""
    A, u, w = _fr(a); p0 = V(p0); n = int(turns * 26); q = []; hh = [0.]
    for k in range(n): t = (k + .5) / n * turns; e = min(t, turns - t); g = 1.0 if e > close * 1.35 else (0.0 if e < close * .55 else (e / close - .55) / .8); hh.append(hh[-1] + (.10 + g * (.75 + .5 * t / turns)))
    H = L - wire
    for k in range(n + 1): t = TAU * turns * k / n; q.append(p0 + A * (wire * .5 + H * hh[k] / hh[-1]) + (u * math.cos(t) + w * math.sin(t)) * r)
    return tube(q, wire / 2, 'spring_paint', 12, 'spring')
def damper(e, lo, hi, seat, top, piston, wire, turns, rm):
    """Everything between the eye `lo` and the tower `hi`; seat, top (end of the outer tube) and piston are distances from the eye."""
    lo, hi = V(lo), V(hi); a = (hi - lo).normalized(); T = (hi - lo).length; at = lambda s: lo + a * s; P = lambda i, *o, **k: both(f'su_{i}_{e}', *o, **k); lat = lambda pr, m, seg=48, closed=False: lathe(pr, lo, a, seg, m, closed=closed)
    P('damper_body', lat([(.0190, .0100), (.0165, .0185), (.0205, .0215), (top - .0165, .0215), (top - .0165, .0200), (.0300, .0200), (.0230, .0185), (.0220, .0100)], 'black_paint', closed=True), eye(lo, Y, .034, .0180, .0150),
      lat([(seat - .022, .0214), (seat - .010, .0222), (seat - .006, .0270), (seat - .0035, .0385), (seat - .0030, .0530), (seat + .0040, .0560), (seat + .0040, .0578), (seat - .0050, .0555), (seat - .0062, .0390), (seat - .0085, .0285), (seat - .014, .0250), (seat - .022, .0240)], 'black_paint', 64, True), weld(arc(at(seat - .0215), a, .0232, 0, 360, 30)[:-1], .002, closed=True), weld([lo + a * .0185 + Y * s for s in (-.015, 0, .015)], .0032))
    P('damper_bush', bush(lo, Y, .034, .0149, .0063, .0095, -.0005, 28))
    P('damper_cap', lat([(top - .0163, .0200), (top - .0163, .0215), (top - .0150, .0215), (top - .006, .0195), (top, .0165), (top, .0078), (top - .002, .0078), (top - .003, .0165), (top - .009, .0190)], 'black_paint', closed=True))
    P('damper_tube', lat([(.0300, .0150), (.0300, .0163), (top - .0160, .0163), (top - .0160, .0150)], 'steel', closed=True))
    P('damper_basevalve', lat([(.0235, .0172), (.0265, .0186), (.0300, .0186), (.0302, .0149), (.0345, .0149), (.0345, .0040), (.0235, .0040)], 'steel_dark', closed=True), lat([(.0345, .0032), (.0345, .0118), (.0350, .0118), (.0350, .0100), (.0355, .0100), (.0355, .0032)], 'steel_polished', closed=True), cyl(at(.0225), at(.0390), .0036, 'steel', 16, bevel=.0008))
    P('damper_guide', lat([(top - .0190, .0068), (top - .0190, .0148), (top - .0158, .0149), (top - .0156, .0188), (top - .0090, .0186), (top - .0070, .0160), (top - .0070, .0068)], 'steel_dark', closed=True))
    P('damper_seal', lat([(top - .0065, .0160), (top - .0030, .0160), (top - .0030, .0072), (top - .0015, .0064), (top - .0040, .0070), (top - .0050, .0082), (top - .0062, .0064)], 'rubber', 40, True))
    P('damper_rod', cyl(at(piston - .012), at(T - .012), .0063, 'chrome', 28, bevel=.0008), thread(at(T - .012), at(T + (.0544 if NB else .016)), .0050, .00125), ring(at(piston + .038), a, .0095, .0063, .006, 'rubber', 32))
    A, u, w = _fr(a); pist = cut(lathe([(-.0060, .0064), (-.0060, .0125), (-.0050, .0143), (.0050, .0143), (.0060, .0125), (.0060, .0064)], at(piston), a, 40, 'steel_dark', closed=True), [cyl(at(piston - .01) + (u * math.cos(t) + w * math.sin(t)) * .0100, at(piston + .01) + (u * math.cos(t) + w * math.sin(t)) * .0100, .0015, seg=10) for t in np.arange(8) * TAU / 8])
    P('damper_piston', pist, ring(at(piston), a, .0149, .0142, .0075, 'natural_plastic', 40, .0003), *[ring(at(piston + s * (.0063 + k * .0005)), a, .0122 - k * .0012, .0064, .00045, 'steel_polished', 36, .0001) for s in (-1, 1) for k in range(4)], hexn(at(piston - .0083), -a, .0095, .0060, .0064, 'steel'))
    s1 = T - .0215; P('spring', pspring(at(seat + .0035), a, s1 - .0035 - seat, rm, wire, turns))
    if NB: P('springseat', ring(at(seat + .0018), a, rm + .0060, rm - .0060, .0032, 'rubber', 64)); return topmount_nb(P, lat, at, T, hi, a, top, rm)
    P('springrubber', lat([(s1, rm - .010), (s1, rm + .0075), (s1 - .0030, rm + .0085), (s1 + .0060, rm + .0085), (s1 + .0060, rm - .011)], 'rubber', 64, True)); P('springseat', ring(at(seat + .0018), a, rm + .0060, rm - .0060, .0032, 'rubber', 64))
    # top mount: pressed cup and plate with two studs, rubber block between them
    pts = []
    for t in np.linspace(0, TAU, 73)[:-1]: c = abs(math.cos(t)); r = max(.0575, .0660 * c ** 6 + .050 * (1 - c ** 6)); pts.append((r * math.cos(t), r * math.sin(t)))
    v = (Y - a * Y.dot(a)).normalized(); pm = stamp(pts, [circ(0, 0, .0285, 40)], flat(.0030), plane(hi - a * .0016, v, a.cross(v)), rings=(.001, .004), step=.0065)
    cup = lat([(T - .0010, .0288), (T - .0010, .0300), (T + .0130, .0290), (T + .0160, .0265), (T + .0160, .0150), (T + .0145, .0150), (T + .0145, .0258), (T + .0120, .0276), (T - .0030, .0286)], 'black_paint', 56, True)
    low = lat([(T - .0155, .0140), (T - .0155, .0570), (T - .0135, .0580), (T - .0030, .0580), (T - .0030, .0560), (T - .0130, .0555), (T - .0135, .0140)], 'black_paint', 56, True); st = []
    for s in (-1, 1): q = hi + v * .048 * s; st += [cyl(q - a * .0060, q - a * .0030, .0078, 'zinc', 24, bevel=.0008), cyl(q - a * .0031, q + a * .0060, .0044, 'zinc', 18), thread(q + a * .0060, q + a * .0260, .0040, .00125, 'zinc', 18)]
    P('topmount', pm, cup, low, *st)
    P('topmount_rubber', lat([(T - .0125, .0115), (T - .0125, .0275), (T - .0040, .0275), (T + .0120, .0262), (T + .0138, .0240), (T + .0138, .0150), (T + .0090, .0115)], 'rubber', 48, True), ring(at(T - .0010), a, .0116, .0064, .0180, 'steel', 32))
    P('topnut', ring(at(T + .0088), a, .0135, .0051, .0022, 'zinc', 32), nut(at(T + .0100), a, .010, 'zinc'))
    bl = .052 if T > .4 else .040; b0 = T - .0170
    P('bumpstop', lat([(b0, .0068), (b0, .0230), (b0 - bl * .22, .0235), (b0 - bl * .30, .0195), (b0 - bl * .38, .0225), (b0 - bl * .55, .0220), (b0 - bl * .62, .0175), (b0 - bl * .70, .0195), (b0 - bl * .92, .0165), (b0 - bl, .0120), (b0 - bl, .0068)], 'natural_plastic', 40, True))
    e0, e1 = T - .0165, top - .030; n = max(5, int((e0 - e1) / .0125)); pr = [(e0, .0290), (e0 - .005, .0290)]
    for k in range(n): h = (e0 - .005 - e1 - .006) / n; pr += [(e0 - .005 - h * (k + .25), .0268), (e0 - .005 - h * (k + .75), .0325)]
    pr += [(e1 + .005, .0275), (e1, .0275)]; P('damper_boot', boot_rubber(lo, a, pr, 'rubber', .0015, 40))
if 'damper' in WANT: damper('f', F_DAMPER_LOW, F_DAMPER_TOP, .214, .275, .135, .0108, 5.91, .0469); damper('r', R_DAMPER_LOW, R_DAMPER_TOP, .135, .213, .098, .0101, 7.68, .0466)

if 'damper' in WANT and NB: recolour_nb('damper_silver') if TURBO else None; labels_nb()
elif 'damper' in WANT:              # number and date printed on the front dampers
    for sx, w_ in ((1, 'l'), (-1, 'r')):
        lo, hi = V(F_DAMPER_LOW), V(F_DAMPER_TOP); lo.x *= sx; hi.x *= sx; a = (hi - lo).normalized(); f_ = (X * sx - a * a.dot(X * sx)).normalized(); g_ = a.cross(f_); o = []
        for t_, h_, z_ in (('N018 34 700B', .0100, .1180), ('96      12 24', .0075, .1040)) if YEAR > 1994 else ((('NA53 34 700B' if YEAR > 1993 else 'NA01 34 700'), .0100, .1180),):
            q = text(t_, (0, 0, 0), h_, (1, 0, 0), (0, 1, 0), .00012, 'label_white'); q.data = q.data.copy()
            for v in q.data.vertices: x, y, z = v.co; th = x / .0216; v.co = lo + a * (z_ + y) + (f_ * math.cos(th) + g_ * math.sin(th)) * (.02155 + z)
            o.append(q)
        if YEAR > 1994: o.append(loft([[lo + a * (.1040 + y) + (f_ * math.cos(x / .0216) + g_ * math.sin(x / .0216)) * r for x, r in [(-.0085 + .0014 * k, .02167) for k in range(6)] + [(-.0015 - .0014 * k, .0212) for k in range(6)]] for y in (-.0045, .0045)], 'label_white'))
        _part('su_damper_label_f' + w_, outward(join(o, 'lab')))
# ================================================================ rear corner
if 'rear' in WANT:
    i0, i1, o0, o1 = V(R_LOW_IN[0]), V(R_LOW_IN[1]), V(R_LOW_OUT[0]), V(R_LOW_OUT[1]); w = V(R_WHEEL); ue = V(R_UP_OUT)
    fx = lambda px: .655 - (px - 147) * .000757; fy = lambda py: 2.193 + (py - 292) * .000748
    pts = [(660, 137), (620, 137), (570, 150), (450, 184), (330, 214), (240, 244), (205, 258), (188, 266), (172, 266)], [(172, 319), (190, 326), (205, 350), (212, 390), (205, 430), (192, 450), (172, 460)], [(172, 512), (200, 516), (260, 533), (380, 563), (480, 597), (560, 622), (610, 635), (662, 638)], [(662, 580), (620, 578), (560, 556), (480, 524), (425, 503), (392, 455), (385, 390), (393, 330), (425, 285), (480, 252), (560, 216), (620, 197), (660, 197)]
    P = sum([curve2([(fx(a), fy(b)) for a, b in q], 5, False) for q in pts], [])
    sl = (o0.z - i0.z) / (o0.x - i0.x); zz = lambda x: i0.z + (x - i0.x) * sl; pz = lambda u, v, w_: np.c_[u, v, zz(u) + w_]; pzd = lambda u, v, w: pz(u, v, w - 2e-5)
    D = [(fx(a), fy(b)) for a, b in curve2([(214, 424), (228, 412), (285, 412), (318, 425), (336, 461), (318, 497), (285, 510), (228, 510), (214, 498)], 4)]
    hs = [circ(.346, 2.395, .0055, 14), circ(.346, 2.112, .0055, 14), circ(.509, 2.252, .0050, 14)]
    def slot(u, v, c, d, hl, r): return np.hypot(np.maximum(np.abs(u - c) - hl, 0), v - d) - r          # distance from a long hole with round ends
    G = []; Pn_ = resample(P, .004)
    for a, y0, y1, r in ((.415, 2.32, 2.43, .0135), (.482, 2.30, 2.42, .0165), (.415, 2.08, 2.20, .0135), (.482, 2.10, 2.22, .0165)):          # in the middle of each leg
        ys = np.linspace(y0, y1, 56); q = np.c_[np.full(56, a), ys]; d_ = np.where(inside(q, Pn_), dist_poly(q, Pn_), 0); k = int(d_.argmax()); G.append((a, float(ys[k]), min(r, float(d_[k]) - .0085)))
    capsule = lambda c, d, hl, r: [(c + sx * hl + r * math.cos(t), d + r * math.sin(t)) for sx, t0 in ((1, -90), (-1, 90)) for t in [math.radians(t0 + 15 * k) for k in range(13)]]
    MO = [(capsule(*q), .006) for q in ((.565, 2.316, .018, .030), (.565, 2.316, .018, .036), (.562, 2.214, .014, .026), (.562, 2.214, .014, .033))] + [(circ(a, b, r + e), .004) for a, b, r in G for e in (-.003, .001)]
    def under(u, v, d):
        q = .0050 * (1 - ss(slot(u, v, .565, 2.316, .018, .030), 0, .006)) + .0055 * (1 - ss(slot(u, v, .562, 2.214, .014, .026), 0, .007))
        for a, b, r in G: q = q + .0045 * (1 - ss(np.hypot(u - a, v - b), r - .003, r + .001))
        return q
    D2 = [(.565 + sx * .018 + .0215 * math.cos(t), 2.316 + .0215 * math.sin(t)) for sx, t0 in ((1, -90), (-1, 90)) for t in [math.radians(t0 + 15 * k) for k in range(13)]]
    up = stamp(P, [D] + hs + [circ(a, b, .0060, 16) for a, b, r in G[::3]], lipped(.012), pz); dn = stamp(P, [D2, circ(.549, 2.210, .0165)] + hs, lipped(.013, sgn=-1, extra=under), pzd, grid=.0150, rings=(.0014, .0045, .0080, .0120, .0165, .0190), more=MO)
    eyes = [eye(p, Y, .060, .0245, .0218) for p in (i0, i1)] + [eye(p, Y, .058, .0245, .0218) for p in (o0, o1)]
    ws = [weld([p + V((s * .0235, t * .0195, .009)), p + V((s * .026, t * .0195, -.009))], .0032) for p, s in ((i0, 1), (i1, 1), (o0, -1), (o1, -1)) for t in (-1, 1)] + [weld([p + V((s * .0205, t, .0135)) for t in (-.017, 0, .017)], .003) for p, s in ((i0, 1), (i1, 1), (o0, -1), (o1, -1))]
    dl = V(R_DAMPER_LOW); wall = []
    for s in (-1, 1):
        wall.append(stamp([(-.044, -.018), (.040, -.018), (.040, .004), (.018, .014), (.008, .0165), (-.008, .0165), (-.018, .014), (-.044, .004)], [circ(0, 0, .0063, 20)], flat(.0034), plane(dl + Y * s * .0232, X, Z), rings=(.001, .003), grid=.009)); wall.append(ring(dl + Y * s * .0262, Y, .0125, .0063, .0028, 'black_paint', 28))
    wall += [weld([V((x, y, zz(x) + .0135)) for x, y in D], .0022, closed=True)]
    lk = V(R_LINK_LOW); wall += [cut(box(lk + V((0, s * .0135, -.006)), (.024, .0028, .034), 'black_paint', .001), [cyl(lk - Y * .05, lk + Y * .05, .0052 if NB else .0043, seg=16)]) for s in ((-1,) if NB else (-1, 1))]
    for q in (up, dn): saddle(q, (i0, i1, o0, o1))
    both('su_arm_lower_r', up, dn, *eyes, *ws, *wall)
    for p, n in ((i0, 'front'), (i1, 'rear')): both(f'su_bush_lower_{n}_r', bush(p, Y, .060, .0216, .0068, .0105)); cb = cam_bolt(p, .0820, .0125, 1 if n == 'front' else -1); both(f'su_cambolt_lower_{n}_r', cb[0]); both(f'su_camnut_lower_{n}_r', cb[1])
    for p, n in ((o0, 'outerfront'), (o1, 'outerrear')): both(f'su_bush_lower_{n}_r', bush(p, Y, .058, .0216, .0068, .0105))
    e0, e1 = o0.y - .0335, o1.y + .0335; q = V((o0.x, 0, o0.z)); both('su_bolt_outer_r', bolt(q + Y * (e0 - .0030), -Y, .0125, .02, 'zinc_yellow'), cyl(q + Y * (e0 - .003), q + Y * (e1 + .018), .00625, 'zinc_yellow', 20, bevel=.001), ring(q + Y * (e0 - .0015), Y, .0165, .0060, .003, 'zinc_yellow', 32)); both('su_nut_outer_r', freenut(q + Y * (e1 + .003), Y, .0125, washer=.0165, wt=.003))
    both('su_bolt_damper_r', bolt(dl + Y * .0277, Y, .012, .0715)); both('su_nut_damper_r', freenut(dl - Y * .0302, -Y, .012, washer=.0110))

    # upper arm: Y-shaped pressing, two bush tubes inboard, fork outboard, passing in front of the spring
    u0, u1 = V(R_UP_IN[0]), V(R_UP_IN[1]); sl2 = (ue.z - u0.z) / (ue.x - u0.x); pu = lambda u, v, w_: np.c_[u, v, u0.z + (u - u0.x) * sl2 + w_]
    pts = [(.408, u0.y - .017), (.440, u0.y - .018), (.480, 2.155), (.520, 2.163), (.552, 2.1635), (.566, 2.1635)], [(.566, 2.2365), (.540, 2.2365), (.505, 2.2360), (.470, 2.2440), (.449, 2.2680), (.443, 2.3100), (.444, 2.3520), (.438, 2.3780), (.424, 2.3870), (.408, u1.y + .017)], [(.408, u1.y - .017), (.414, 2.340), (.409, 2.300), (.4080, 2.260), (.4110, 2.220), (.4120, 2.195), (.408, u0.y + .017)]
    P = sum([curve2(q, 5, False) for q in pts], []); hs = [circ(.446, 2.186, .0070, 18), circ(.430, 2.232, .0055, 16), circ(.500, 2.200, .0070, 18)]
    arm = stamp(P, hs, channel(.008, .021, extra=lambda u, v, d: -.004 * np.exp(-(((u - .52) / .05) ** 2 + ((v - 2.200) / .012) ** 2) ** 2)), pu)
    eyes = [eye(p, Y, .049, .0245, .0218) for p in (u0, u1)]; ws = [weld([p + V((.0205, t, .0135)) for t in (-.016, 0, .016)], .003) for p in (u0, u1)] + [weld([p + V((.0235, t * .0175, .010)), p + V((.0245, t * .0175, -.009))], .003) for p in (u0, u1) for t in (-1, 1)]
    fork = []
    for s in (-1, 1): fork += [stamp([(-.052, -.014), (-.010, -.0175), (.008, -.0165), (.0165, -.008), (.0165, .008), (.008, .0165), (-.012, .0165), (-.052, .0125)], [circ(0, 0, .0058, 18)], flat(.0036), plane(ue + Y * s * .0345, X, Z), rings=(.001, .003), grid=.009), ring(ue + Y * s * .0370, Y, .0120, .0058, .0022, 'black_paint', 24)]
    fork += [sheet_plate([(-.060, -.034), (-.034, -.034), (-.030, -.020), (-.030, .020), (-.034, .034), (-.060, .034)], [], ue + Z * .0125, X, Y, .0034)]
    both('su_arm_upper_r', arm, *eyes, *ws, *fork)
    for p, n in ((u0, 'front'), (u1, 'rear')): s = -1 if n == 'front' else 1; both(f'su_bush_upper_{n}_r', bush(p, Y, .049, .0216, .0060, .0100)); both(f'su_bolt_upper_{n}_r', bolt(p - Y * s * .0360, -Y * s, .0115, .0840)); both(f'su_nut_upper_{n}_r', freenut(p + Y * s * .0360, Y * s, .0115, washer=.0115))
    both('su_bush_upper_outer_r', bush(ue, Y, .050, .0186, .0058, .0095)); both('su_bolt_upper_outer_r', bolt(ue - Y * .0381, -Y, .0115, .0905)); both('su_nut_upper_outer_r', freenut(ue + Y * .0405, Y, .0115, washer=.0115))

    # upright: ring for the pressed bearing, long upper arm, two caliper ears, lower boss
    bx, br, bw = R_BEARING; abs_ = V(R_ABS_SENSOR); body = [cyl((bx - .0235, w.y, w.z), (bx + .0055, w.y, w.z), .0470, seg=56), cyl(ue - Y * .025, ue + Y * .025, .0225, seg=32),
        bar([(bx - .004, w.y - .012, w.z + .034), (.672, 2.243, .336), (.646, 2.222, .366), (.612, 2.204, .388)], [.0190, .0170, .0160, .0175], n=6, seg=20), bar([(bx - .010, w.y + .005, w.z + .038), (.660, 2.240, .350), (.625, 2.206, .385)], [.013, .011, .011]),
        cyl((o0.x, 2.231, o0.z), (o0.x, 2.299, o0.z), .0165, seg=28), bar([(bx - .010, w.y - .004, w.z - .040), (.672, w.y - .010, .215), (o0.x + .003, w.y - .022, o0.z + .006)], [.0190, .0150, .0135], seg=20), bar([(bx - .010, w.y + .010, w.z - .038), (.672, w.y + .018, .215), (o0.x + .003, w.y + .022, o0.z + .006)], [.0150, .0135, .0125], seg=20)]
    for (x, y, z), h in zip(R_CALIPER_BOLTS, (.302, .262)): body += [cyl((x - .0165, y, z), (x - .0003, y, z), .0130, seg=28), bar([(bx - .008, w.y - .036, h), (x - .009, y + .030, (h + z) / 2), (x - .0085, y + .003, z)], [.0145, .0115, .0100], seg=18)]
    body += [cyl(abs_ - X * .004, abs_ + X * .022, .0125, seg=24), bar([abs_ + X * .006, abs_ + V((.024, 0, -.010))], [.010, .012])]
    kn = cut(cast(body, .0026, 6, .24), [lathe([(.60, 0), (.60, .0526), (.6733, .0526), (.6733, .0412), (bx - .0226, .0412), (bx - .0226, .0327), (bx - .0195, .0327), (bx - .0195, .0371), (.76, .0371), (.76, 0)], (0, w.y, w.z), X, 64, 'cast_iron'), cyl(ue - Y * .05, ue + Y * .05, .0187, seg=32), cyl((o0.x, 2.15, o0.z), (o0.x, 2.4, o0.z), .0068, seg=20), cyl(abs_ - X * .03, abs_ + X * .05, .0090, seg=20)] + [cyl((x - .03, y, z), (x + .01, y, z), .0052, seg=18) for x, y, z in R_CALIPER_BOLTS])
    both('su_upright_r', kn, ring((R_SHIELD_FACE - .0035, w.y, w.z), X, R_SHIELD_R, .0372, .0190, 'cast_iron', 64)); f = R_HUB_FACE
    both('su_hub_r', cut(lathe([(R_SPLINE[0] + .0016, R_SPLINE_R + .0002), (R_SPLINE[0] + .0016, .0190), (bx - bw / 2 + .001, .0199), (bx + bw / 2, .0199), (bx + bw / 2 + .0005, .0265), (f - .0175, .0300), (f - .0125, .0380), (f - .0095, .0440), (f - .0095, .0650), (f - .0085, .0665), (f - .0012, .0665), (f, .0650), (f, .0276), (f + .0085, .0274), (f + .0095, .0262), (f + .0095, .0205), (R_HUB_NUT[0], .0200), (R_HUB_NUT[0], R_SPLINE_R + .0002)], (0, w.y, w.z), X, 72, 'steel', closed=True),
        [cyl((f - .03, w.y + .05 * math.sin(a), w.z + .05 * math.cos(a)), (f + .01, w.y + .05 * math.sin(a), w.z + .05 * math.cos(a)), r, seg=22) for a, r in ((0, .0068), (TAU / 4, .0068), (TAU / 2, .0068), (TAU * .75, .0068), (TAU / 8, .0042), (TAU * 5 / 8, .0042))]))
    both('su_studs_r', *studs(f, w.z, w.y)); O = []; Rb = .0287; W = V((0, w.y, w.z))
    for s in (-1, 1):
        cx = bx + s * .0085; O.append(lathe([(bx + s * .0002, .0201), (bx + s * .0002, .0250)] + [(cx + s * .0056 * math.sin(t), Rb - .0056 * math.cos(t)) for t in np.linspace(-.9, 1.0, 6)] + [(bx + s * bw / 2, .0236), (bx + s * bw / 2, .0201)], W, X, 48, 'steel_polished', closed=True)); O += [ring(W + X * cx, X, Rb + .0012, Rb - .0012, .0095, 'natural_plastic', 48, .0004), balls(W + X * cx, X, Rb, .0054, 13, 0 if s > 0 else .24), ring(W + X * (bx + s * (bw / 2 - .0014)), X, .0342, .0240, .0014, 'rubber', 48, .0003)]
    O.append(lathe([(bx - bw / 2, .0370), (bx + bw / 2, .0370), (bx + bw / 2, .0345)] + [(bx + .0085 + .0056 * math.sin(t), Rb + .0056 * math.cos(t)) for t in np.linspace(.9, -.9, 6)] + [(bx - .0085 + .0056 * math.sin(t), Rb + .0056 * math.cos(t)) for t in np.linspace(.9, -.9, 6)] + [(bx - bw / 2, .0345)], W, X, 64, 'steel_polished', closed=True)); both('su_wheelbearing_r', *O)
    cl = bx + bw / 2 + .0010; both('su_circlip_r', tube([(cl, w.y + .0366 * math.cos(t), w.z + .0366 * math.sin(t)) for t in np.linspace(.22, TAU - .22, 60)], .0009, 'steel_dark', 8), *[ring((cl, w.y + .0338 * math.cos(t), w.z + .0338 * math.sin(t)), X, .0030, .0012, .0014, 'steel_dark', 16, .0002) for t in (.2, -.2)])
    both('su_oilseal_r', lathe([(bx - .0265, .0215), (bx - .0265, .0410), (bx - .0238, .0410), (bx - .0238, .0328), (bx - .0195, .0328), (bx - .0195, .0312), (bx - .0225, .0310), (bx - .0225, .0215)], W, X, 56, 'rubber', closed=True), lathe([(bx - .0236, .0330), (bx - .0236, .0405), (bx - .0228, .0405), (bx - .0228, .0330)], W, X, 56, 'steel_dark', closed=True))

# ================================================================ subframes
def lip_section(c, u, v, a, b, r, lip=.010, t=.0018, n=3):
    """Two pressed halves welded at a flange: rounded box (half sizes a along u, b along v) with the flange standing out on both u sides."""
    q = round_poly([(-a, -b), (a, -b), (a, b), (-a, b)], r, n); c, u, v = V(c), V(u).normalized(), V(v).normalized(); out = []
    for i, (p, s) in enumerate(q):
        out.append((p, s)); p2, s2 = q[(i + 1) % len(q)]
        if abs(p - p2) < 1e-6 and abs(s) > r * .0 and s * s2 < 0: g = 1 if p > 0 else -1; h = 1 if s2 > s else -1; out += [(p, -t * h), (p + lip * g, -t * h), (p + lip * g, t * h), (p, t * h)]
    return [c + u * p + v * s for p, s in out]
def lug(c, side, half, top, material='black_paint', r=.0265, slot=True, t=.0036):
    """Ear for an adjusting cam: plate across y at c.y + side*half, round below, running up to the outline `top` [(x, z) ..]; slotted hole and two cam guide ridges."""
    c = V(c); q = c + Y * side * half; O = [(r * math.cos(math.radians(d)), r * math.sin(math.radians(d))) for d in range(180, 361, 15)] + [(x - c.x, z - c.z) for x, z in top]
    H = [(x + (.0035 if x > 0 else -.0035), z) for x, z in circ(0, 0, .0064, 20)] if slot else circ(0, 0, .0064, 20); o = [stamp(O, [H], flat(t), plane(q, X, Z), rings=(.001,), grid=.014)]
    if slot:
        for s in (-1, 1): o.append(tube([q + Y * side * (t / 2) + V((s * .0232, 0, z)) for z in (-.0135, -.006, .003, .0125)], .0022, material, 8))
    return o
if 'sub' in WANT:
    # ---- front: cross beam and both towers in one welded box
    secs = [((0, .044, .167), 0, .046, .0195), ((.120, .044, .167), 0, .046, .0195), ((.205, .044, .167), 2, .046, .0195), ((.248, .040, .177), 28, .050, .021), ((.288, .030, .213), 58, .058, .023), ((.318, .020, .262), 60, .068, .025), ((.348, .013, .312), 60, .076, .028), ((.376, .011, .358), 68, .078, .032), ((.396, .009, .388), 88, .079, .036), ((.402, .008, .4005), 90, .078, .037)]
    S = []
    for c, d, a, b in secs: d = math.radians(d); S.append(lip_section(c, Y, V((-math.sin(d), 0, math.cos(d))), a, b, .012))
    half = [[V((-p.x, p.y, p.z)) for p in s] for s in S[:0:-1]]; bodyf = loft_s(half + S, 2)
    # lower plate: from the rack back to the rear bolts, a deep bay for the oil pan in it, a row of holes round the bay, edges turned up
    hp = curve2([(0, -.019), (.120, -.019), (.205, -.019), (.228, -.012), (.234, .010), (.234, .120), (.234, .240), (.236, .340), (.250, .400), (.270, .438)], 5, False) + curve2([(.246, .444), (.228, .408), (.210, .360), (.196, .308), (.172, .240), (.142, .166), (.112, .106), (.080, .070), (.040, .056), (0, .053)], 5, False)
    hp = hp[:-1] + [(-a, b) for a, b in hp[1:][::-1]] if abs(hp[0][0]) < 1e-9 else hp; hp = [q for k, q in enumerate(hp) if k == 0 or math.dist(q, hp[k - 1]) > .0008]
    hh = [circ(0, .001, .0050, 14)] + [circ(sx * a, b, r, n) for sx in (1, -1) for a, b, r, n in ((.068, .003, .0100, 20), (.113, .025, .0095, 20), (.146, .058, .0090, 20), (.176, .108, .0190, 30), (.187, .162, .0100, 20), (.207, .246, .0060, 14))]
    base_ = stamp(hp, hh, channel(0, .016, t=.0030, r=.005, extra=lambda u, v, d: -.0035 * np.exp(-((d - .0165) / .0045) ** 2)), lambda a, b, c: np.c_[a, b, .1430 + ss(b, .330, .440) * .062 - c])
    pt = V((0, .044, .167)); cuts = [cyl((x, .044, .17), (x, .044, .20), r, seg=20) for x, r in ((0, .011), (.115, .0095), (-.115, .0095), (.205, .010), (-.205, .010))]
    bodyf = cut(bodyf, cuts); o = [bodyf, base_]
    for sx in (-1, 1):
        L = []; M = lambda p: V((p[0] * sx, p[1], p[2])); Xs = X * sx
        # top pad with its four holes
        pad = [(-.038, -.078), (.034, -.078), (.034, .080), (-.038, .080)]; pad = round_poly(pad, .014, 4); st = [(F_SUB_STUDS[k][0] - .402, F_SUB_STUDS[k][1] - .006) for k in (0, 1)]
        L.append(stamp([(a * sx, b) for a, b in pad], [circ(a * sx, b, .0075, 18) for a, b in st] + [circ(-.020 * sx, -.030, .0050, 14), circ(-.020 * sx, .034, .0050, 14)], flat(.0036), plane(M((.402, .006, F_PAD_Z - .0018)), X, Y), rings=(.001,), grid=.016))
        # bosses for the long pivot bolt
        f0, f1 = V(F_UP[0]), V(F_UP[1]); ax = (f1 - f0).normalized()
        for p, s in ((f0 + ax * .0300, 1), (f1 - ax * .0300, -1)): q = M(p); d = V((ax.x * sx, ax.y, ax.z)) * s; L += [ring(q + d * .0085, d, .0185, .0074, .017, 'black_paint', 32), weld(arc(q + d * .010, d, .0195, 0, 360, 26)[:-1], .0024, closed=True)]
        # side member to the rear, resting under the sloping rail
        sb = curve2([(.236, .095), (.300, .082), (.317, .110), (.320, .180), (.318, .255), (.300, .296), (.296, .345), (.290, .384), (.258, .390), (.238, .350)], 5); L.append(stamp([(a * sx, b) for a, b in sb], [[((.277 + .0195 * math.cos(t)) * sx, .178 + (.043 if math.sin(t) > 0 else -.043) + .0195 * math.sin(t)) for t in [TAU * k / 32 for k in range(32)]]], channel(0, .034, t=.0028, r=.010), lambda a, b, c: np.c_[a, b, .1800 + ss(b, .300, .392) * .030 - c]))
        L.append(sheet_plate([(.078, .1465), (.330, .1465), (.392, .176), (.392, .212), (.300, .206), (.078, .200)], [], (.2335 * sx, 0, 0), Y, Z, .0030))
        ms = [((.327, .075, .243), .026, .021), ((.306, .130, .234), .026, .025), ((.297, .210, .232), .027, .027), ((.297, .300, .234), .027, .027), ((.299, .372, .236), .027, .025), ((.300, .402, .2375), .027, .024)]
        L.append(loft_s([lip_section(M(c), X, Z, a, b, .008, .009) for c, a, b in ms], 3)); ry = V(F_SUB_REAR[0]); rz = V(F_SUB_REAR[1]); sl = (ry.z - rz.z) / (ry.y - rz.y)
        n = V((0, -sl, 1)).normalized(); t = V((0, 1, sl)).normalized(); D = (rz - ry).length
        L.append(stamp([(a * sx, b) for a, b in round_poly([(-.031, -.034), (.031, -.034), (.031, .040), (.026, D - .050), (.026, D + .012), (.012, D + .026), (-.012, D + .026), (-.026, D + .012), (-.026, D - .050), (-.031, .040)], .006, 3)], [circ(0, 0, .0068, 18), circ(0, D, .0068, 18), circ(0, D * .5, .0090, 20)], flat(.0042), plane(M(ry) - n * .0021, X, t), rings=(.001,), grid=.016))
        for s in (-1, 1): L.append(sheet_plate([(.036, 0), (D - .030, 0), (D - .048, -.016), (.036, -.026)], [], M(ry + X * s * .0275) - n * .0040, t, n, .0030))
        # ears of the lower arm
        c0, c1 = V(F_LOW[0]), V(F_LOW[1])
        for s in (-1, 1): q = [(.3555, .190), (.341, .242), (.300, .230), (.264, .200), (.264, .167)]; L += lug(M(c0), s, .0394, [(sx * a, z) for a, z in (q if sx > 0 else q[::-1])])
        for s in (-1, 1): q = [(.3555, .190), (.327, .226), (.327, .252), (.272, .252), (.272, .215), (.3025, .180)]; L += lug(M(c1), s, .0394, [(sx * a, z) for a, z in (q if sx > 0 else q[::-1])])
        # perch of the engine mount
        pc = V(ENGINE_PERCH['centre']); n = V(ENGINE_PERCH['axis']).normalized(); e = V((.866, 0, .5)); a_, b_ = [k / 2 for k in ENGINE_PERCH['size']]
        q = [rrect(pc + n * .0004, e, Y, a_, b_, .008), rrect(pc + n * .012, e, Y, a_ + .001, b_ + .001, .009), rrect(V((.208, .139, .212)), V((.80, -.05, .6)), Y, .035, .036, .010), rrect(V((.243, .118, .205)), V((.45, -.2, .87)), Y, .029, .034, .010), rrect(V((.283, .098, .213)), V((.2, -.3, .95)), Y, .027, .030, .009)]
        pb = loft_s([[M(p) for p in k] for k in q], 3); nn = V((n.x * sx, 0, n.z)); ee = V((e.x * sx, 0, e.z))
        L.append(cut(pb, [cyl(M(pc) - nn * .02, M(pc) + nn * .016, .0058, seg=18), box(M(pc) + ee * .026 + nn * .001, (.0045, .030, .010), bevel=.0010, rot=Matrix((ee, Y, nn)).transposed())])); L.append(nut(M(pc) + nn * .0125, nn, .010, 'zinc'))
        # wedge under the rack clamp
        rk = V((0, RACK['y'], RACK['z'])); th = math.radians(28); t = V((0, math.cos(th), math.sin(th))); n = V((0, -math.sin(th), math.cos(th))); c = V((abs(RACK['x_clamp'][0 if sx < 0 else 1]), rk.y, rk.z)) - n * .0268
        L.append(stamp(round_poly([(-.024, -.055), (.024, -.055), (.024, .052), (-.024, .052)], .004, 3), [circ(0, -.0390, .0055, 16), circ(0, .0390, .0055, 16)], flat(.0040), plane(M(c) - n * .0020, X, t), rings=(.001,), grid=.018))
        f = c - n * .004; w0, w1, w2 = f + t * -.050, f + t * .050, V((c.x, -.0005, .152))
        for s in (-1, 1): L.append(sheet_plate([(p.y, p.z) for p in (w0, w0 - n * .008, V((0, -.045, .150)), w2, V((0, -.0005, .186)), w1 + Z * .001)], [], M((c.x + s * .0225, 0, 0)), Y, Z, .0032))
        for k in (-.0390, .0390): L.append(nut(M(c) + t * k - n * .004, -n, .010, 'zinc'))
        L += [weld([M((c.x + s * .0245, -.0015, .152)), M((c.x + s * .0245, -.0015, .184))], .0028) for s in (-1, 1)]
        L += [weld([M(ry + V((s * .029, y, z))) for y, z in ((-.030, -.024), (-.005, -.010), (.02, -.020))], .0025) for s in (-1, 1)]
        o += L
    o += [ring((x, .0, .1455), Z, .0110, .0055, .0030, 'black_paint', 20) for x in (-.205, .02, .205)]
    part('su_subframe_f', *o)
    fs = []
    for sx in (-1, 1):
        fs += [q for k in (0, 1) for q in (nut((sx * F_SUB_STUDS[k][0], F_SUB_STUDS[k][1], F_PAD_Z - .0060), -Z, .012), ring((sx * F_SUB_STUDS[k][0], F_SUB_STUDS[k][1], F_PAD_Z - .0048), Z, .0125, .0064, .0024, 'zinc', 24))]
        ry, rz = V(F_SUB_REAR[0]), V(F_SUB_REAR[1]); n = V((0, -(ry.z - rz.z) / (ry.y - rz.y), 1)).normalized(); fs += [bolt(V((sx * p.x, p.y, p.z)) - n * (.0045 if k == 0 or YEAR < 1994 else .0082), -n, .012, .034) for k, p in enumerate((ry, rz))]
    part('su_subframe_bolts_f', *fs)
    rz = V(F_SUB_REAR[1]); n = V((0, -(V(F_SUB_REAR[0]).z - rz.z) / (F_SUB_REAR[0][1] - rz.y), 1)).normalized(); e_ = rz - n * .0062; u_ = n.cross(X); S = []
    for x, a, b, dz in ((-.324, .016, .0018, 0), (-.292, .017, .0018, 0), (-.262, .0165, .0045, -.006), (-.232, .0150, .0085, -.034), (-.120, .0150, .0085, -.0365), (0, .0150, .0085, -.037), (.120, .0150, .0085, -.0365), (.232, .0150, .0085, -.034), (.262, .0165, .0045, -.006), (.292, .017, .0018, 0), (.324, .016, .0018, 0)): S.append([V((x, e_.y, e_.z + dz)) + u_ * a * math.cos(t) + n * b * math.sin(t) for t in np.linspace(0, TAU, 25)[:-1]])
    if YEAR > 1993: part('su_performance_rod', cut(loft_s(S, 3), [cyl(e_ + X * (s * .3) - n * .02, e_ + X * (s * .3) + n * .02, .0066, seg=16) for s in (-1, 1)]))

    # ---- rear: two pressed cross beams between two side rails, four legs with cam ears, two domed cups for the differential
    o = []
    for by, g in ((R_BEAM_Y[0], -1), (R_BEAM_Y[1], 1)):
        q = .0135 if g < 0 else 0          # the front beam hangs lower in the middle: room for the tank
        sec = [(-.352, .390 - q * .4, .029), (-.300, .386 - q * .8, .031), (-.240, .391 - q, .0265), (-.140, .394 - q, .0245), (0, .395 - q, .0235), (.140, .394 - q, .0245), (.240, .391 - q, .0265), (.300, .386 - q * .8, .031), (.352, .390 - q * .4, .029)]
        b = loft_s([lip_section((x, by, z), Y, Z, .028, h, .009, .005) for x, z, h in sec], 3); b = cut(b, [cyl((x, by, .40), (x, by, .45), .0075, seg=18) for x in (-.20, .02, .20)] + [cyl((x, by + g * .02, .4045 - q), (x, by + g * .05, .4045 - q), .0080, seg=22) for x in (-.255, .255)]); o.append(b)
        o += [weld([(sx * .348, by - g * .0, .4215), (sx * .348, by + g * .028, .418), (sx * .348, by + g * .0295, .372)], .003) for sx in (-1, 1)]
    for sx in (-1, 1):
        M = lambda p: V((p[0] * sx, p[1], p[2])); L = []; xs = lambda q: [(a * sx, b) for a, b in q]
        rail = round_poly([(.352, 2.032), (.440, 2.032), (.440, 2.486), (.352, 2.486)], .020, 5); groove = lambda u, v, d: -.0045 * ss(.014 - np.abs(np.abs(u) - .402), 0, .005) * ss(.085 - np.abs(v - 2.262), 0, .012)
        pl = lambda u, v, w_: np.c_[u, v, w_ + R_PAD_Z]; L.append(stamp(xs(rail), [circ(sx * R_SUB_STUDS[k][0], R_SUB_STUDS[k][1], .0075, 18) for k in (0, 1)], channel(0, .017, t=.0030, r=.007, extra=groove), pl, rings=(.0014, .0040, .0090), step=.011, grid=.016))
        L.append(tube([M((a, b, R_PAD_Z - .0165)) for a, b in resample(round_poly([(.350, 2.030), (.442, 2.030), (.442, 2.488), (.350, 2.488)], .021, 5), .014)], .0026, 'black_paint', 6, closed=True))          # rolled lower edge
        L.append(sheet_plate([(2.060, R_PAD_Z - .006), (2.460, R_PAD_Z - .006), (2.460, .352), (2.400, .352), (2.340, .374), (2.190, .374), (2.130, .352), (2.060, .352)], [circ(2.110, .374, .010, 20), circ(2.425, .374, .010, 20)], M((.3555, 0, 0)), Y, Z, .0030))      # inner wall
        for p in R_UP_IN:                                                          # ears of the upper arm hang under the rail
            for s in (-1, 1): q = [(.362, .394), (.362, .3850)] + [(p[0] + .0170 * math.cos(math.radians(d)), p[2] + .0170 * math.sin(math.radians(d))) for d in range(200, 341, 20)] + [(.420, .394), (.420, .4215), (.362, .4215)]; L.append(stamp(xs(q), [circ(sx * p[0], p[2], .0061, 18)], flat(.0032), plane(V((0, p[1] + s * .0324, 0)), X, Z), rings=(.001,), grid=.014))
        # legs: two cheeks and a web behind them
        for c in R_LOW_IN:
            c = V(c); fr = c.y < 2.2; top = [(.2745, .207), (.3000, .2360), (.3380, .2820), (.3850, .3330), (.4300, .3620), (.4330, .4000), (.3560, .4000), (.3230, .3580), (.2860, .3100), (.2480, .2660), (.2235, .2280)]
            for s in (-1, 1): L += lug(M(c), s, .0394, [(sx * a, z) for a, z in (top if sx > 0 else top[::-1])], r=.0255)
            for q in ([(.2235, .1990), (.2235, .2280), (.2480, .2660), (.2860, .3100), (.3230, .3580), (.3560, .4000)], [(.2930, .2270), (.3000, .2360), (.3380, .2820), (.3850, .3330), (.4300, .3620)]):
                w_ = [[M((a, c.y + k, z)) for k in (-.0390, -.013, .013, .0390)] for a, z in resample(q, .016, False)]; L.append(sheet(w_ if sx > 0 else [r[::-1] for r in w_], .0030, 'black_paint', subdiv=1))
            for s in (-1, 1): q = c + Y * s * .0394; L.append(tube([M((a, c.y + s * .0412, z)) for a, z in top[:5]], .0030, 'black_paint', 8)); L.append(tube([M((a, c.y + s * .0412, z)) for a, z in [(.2225, .199)] + top[:6:-1]], .0030, 'black_paint', 8))
            L.append(box(M(c + V((-.010, -.0440, -.0232))), (.022, .010, .0030), 'black_paint', .001))
        # cup of the differential mount
        d = V(DIFF_MOUNTS); cup = [(.255 + .046 * math.cos(math.radians(a)), d.y + .046 * math.sin(math.radians(a))) for a in range(90, 271, 15)] + [(.300, d.y - .052), (.352, d.y - .064), (.352, d.y + .064), (.300, d.y + .052)]
        dome = lambda u, v, e: .010 * (1 - ss(np.hypot(np.abs(u) - .255, v - d.y), .020, .034)) - .010 * ss(np.abs(u), .300, .345)
        L.append(stamp(xs(cup), [circ(sx * .318, d.y - .020, .0075, 16)], channel(0, .024, t=.0032, r=.006, extra=dome), lambda u, v, w_: np.c_[u, v, w_ + d.z + .0245])); L += [ring(M(d) + Z * .0015, Z, .0290, .0064, .0030, 'black_paint', 36), cyl(M(d) + Z * .0025, M(d) + Z * .0270, .0170, 'black_paint', 28, r2=.0190), cyl(M(d) + Z * .036, M(d) + Z * .040, .0095, 'steel', 24, bevel=.001), cyl(M(d) + Z * .036, M(d) - Z * .001, .0058, 'steel', 18), thread(M(d), M(d) - Z * .034, .0060, .00125)]
        L += [weld([M((.3535, d.y + s, .4125)) for s in (-.060, 0, .060)], .003)]
        # brake hose bracket on the front leg, clamp plate of the anti-roll bar on the rear beam
        L += [box(M((.415, 2.0465, .3395)), (.0032, .030, .034), 'black_paint', .001), box(M((.4000, 2.0560, .3395)), (.030, .0032, .034), 'black_paint', .001)]
        m = V(R_ARB_MOUNT); L += [sheet_plate(round_poly([(-.030, -.021), (.030, -.021), (.030, .050), (-.030, .050)], .005, 3), [circ(-.0205, 0, .0045, 14), circ(.0205, 0, .0045, 14)], M(m) - Y * .0150, X, Z, .0034), *[nut(M(m) + V((s * .0205, -.0168, 0)), -Y, .008, 'zinc') for s in (-1, 1)]]
        o += L
    part('su_subframe_r', *o)
    part('su_subframe_nuts_r', *[q for sx in (-1, 1) for x, y, z in R_SUB_STUDS for q in (nut((sx * x, y, R_PAD_Z - .0056), -Z, .012), ring((sx * x, y, R_PAD_Z - .0044), Z, .0130, .0064, .0024, 'zinc', 24))])

# ================================================================ anti-roll bars
def arb_end(p, d, across, r, mat_='spring_paint'):
    """Flattened end of a bar with its eye at p; the bar arrives along -d."""
    p, d, n = V(p), V(d).normalized(), V(across).normalized(); v = n.cross(d); O = [(-.036, -r), (-.024, -r * 1.1), (-.012, -r * 1.35)] + [(r * 1.45 * math.sin(math.radians(a)), -r * 1.45 * math.cos(math.radians(a))) for a in range(0, 181, 20)] + [(-.012, r * 1.35), (-.024, r * 1.1), (-.036, r)]
    h = lambda de, dh, u, w: (r * .42 + r * .5 * (1 - ss(u, -.036, -.014))) * np.sqrt(np.clip(de / (r * .8), .12, 1)); return stamp(O, [circ(0, 0, .0053, 18)], (h, lambda *a: -h(*a)), plane(p, d, v), mat_, grid=.006, rings=(.001, .003), step=.004)
def link(pid, lo, hi, ax_lo, ax_hi, r=.0125, w=.022, b=.010):
    lo, hi = V(lo), V(hi); d = (hi - lo).normalized(); o = [cyl(lo + d * r * .9, hi - d * r * .9, .0055, 'black_paint', 20)]
    for p, a in ((lo, V(ax_lo).normalized()), (hi, V(ax_hi).normalized())): o += [ring(p, a, r, r * .72, w * .78, 'black_paint', 32), lathe([(-w * .46, .0072), (-w * .46, r * .92), (-w * .39, r * .72), (w * .39, r * .72), (w * .46, r * .92), (w * .46, .0072)], p, a, 28, 'rubber', closed=True), ring(p, a, .0074, .0052, w, 'steel', 20)]
    return both(pid, *o)
if 'bars' in WANT:
    # front: 19 mm bar ahead of the axle, long arms running back beside the wheel houses
    yb, zb = F_ARB_Y, .3500; he = V((.5050, -.0720, .3440) if YEAR > 1993 else (.5050, -.0910, .3369));          # to 1993 the eye sits about 19 mm nearer to the bend, the link is the same
    bx_ = he - X * .0190
    pts = [(-.02, yb, zb), (.02, yb, zb), (.24, yb, zb), (.330, yb, zb), (.410, yb, zb), (.462, yb + .018, zb), (.4840, yb + .058, zb - .001), (.4860, yb + .110, zb - .003), (bx_.x, he.y - .032, he.z)]
    hp = [V(p) for p in pts]; full = [V((-p.x, p.y, p.z)) for p in hp[::-1][:-2]] + [V((0, yb, zb))] + hp[2:]
    part('su_arb_f', tube(smooth_path(full, 6), F_ARB_D / 2, 'spring_paint', 18), *[arb_end((s * bx_.x, bx_.y, bx_.z), (0, 1, 0), (s, 0, 0), F_ARB_D / 2) for s in (-1, 1)], *[ring((s * (F_ARB_BOX[0][0] - .030), yb, zb), X, .0125, .0095, .006, 'steel_dark', 28) for s in (-1, 1)])
    if NB: bars_links_nb()
    else:
        link('su_arblink_f', F_LINK_LOW, he - X * .0040, (0, 1, 0), (1, 0, 0), w=.0225); ll = V(F_LINK_LOW)
        both('su_arblink_bolt_low_f', bolt(ll - Y * .0168, -Y, .010, .044)); both('su_arblink_nut_low_f', freenut(ll + Y * .0168, Y, .010)); both('su_arblink_bolt_up_f', bolt(he + X * .0090, X, .010, .044)); both('su_arblink_nut_up_f', freenut(bx_ - X * .0050, -X, .010))
    bc = V((F_ARB_BOX[0][0], yb, zb)); u0 = bc + Z * .0265
    def saddle(c, up, ax, r, w, hold, m='black_paint', t=.0028):
        """Rubber block round a bar and the pressed clamp over it: `up` points from the bar to the bracket, feet at +-hold."""
        up, ax = V(up).normalized(), V(ax).normalized(); s = up.cross(ax); R = r + .0085; h = R + .0015; q = lambda a, b: V(c) + s * a + up * b
        blk = [(-R, h), (-R, 0)] + [(-R * math.cos(math.radians(a)), -R * math.sin(math.radians(a))) for a in range(15, 166, 15)] + [(R, 0), (R, h)]; rub = loft([[q(a, b) + ax * k for a, b in blk] for k in (-w / 2, w / 2)], 'rubber'); rub = cut(rub, [cyl(V(c) - ax * w, V(c) + ax * w, r + .0001, seg=28)])
        path = [(-hold - .010, h), (-hold + .008, h), (-R - t, h - .003)] + [(-(R + t / 2 + .0002) * math.cos(math.radians(a)), -(R + t / 2 + .0002) * math.sin(math.radians(a))) for a in range(0, 181, 15)] + [(R + t, h - .003), (hold - .008, h), (hold + .010, h)]
        g = [[q(a, b - t / 2) + ax * k for k in (-w * .4, 0, w * .4)] for a, b in path]; return rub, cut(sheet(g, t, m, subdiv=1), [cyl(q(k, h - .02), q(k, h + .02), .0045, seg=14) for k in (-hold, hold)]), [q(k, h - t) for k in (-hold, hold)], up
    rub, cl, feet, up = saddle(bc, Z, X, F_ARB_D / 2, .030, .028); both('su_arb_rubber_f', rub); hh = F_ARB_D / 2 + .010
    zt = zb + hh; both('su_arb_clamp_f', cl, *[bolt(f - Z * .0004, -Z, .008, .022) for f in feet])
    both('su_arb_bracket_f', stamp(round_poly([(bc.x - .0230, yb - .046), (bc.x + .022, yb - .046), (bc.x + .022, yb + .046), (bc.x - .0230, yb + .046)], .006, 3), [circ(bc.x, yb + s * .028, .0045, 14) for s in (-1, 1)], flat(.0036), lambda u, v, w_: np.c_[u, v, w_ + zt + .0018], rings=(.001,), grid=.016),
         sheet_plate(round_poly([(yb - .046, zt), (yb + .046, zt), (yb + .040, .452), (yb - .040, .452)], .006, 3), [circ(yb + s * .024, .432, .0045, 14) for s in (-1, 1)], (bc.x - .0228, 0, 0), Y, Z, .0036), *[nut((bc.x, yb + s * .028, zt + .0036), Z, .008, 'zinc') for s in (-1, 1)], *[bolt((bc.x - .0246, yb + s * .024, .432), -X, .008, .020) for s in (-1, 1)])
    # rear: 11 mm bar behind the rear beam
    m = V(R_ARB_MOUNT); he = V((R_LINK_LOW[0] + .0010, 2.3920, .3080)); e_ = he - X * .0170
    pts = [(.24, m.y, m.z), (m.x, m.y, m.z), (.400, m.y, m.z), (.448, m.y - .012, m.z - .002), (.4690, m.y - .046, m.z - .010), (e_.x, e_.y + .034, e_.z + .004)]; hp = [V(p) for p in pts]
    part('su_arb_r', tube(smooth_path([V((-p.x, p.y, p.z)) for p in hp[::-1]] + [V((0, m.y, m.z))] + hp, 6), R_ARB_D / 2, 'spring_paint', 16), *[arb_end((s * e_.x, e_.y, e_.z), (0, -1, -.1), (s, 0, 0), R_ARB_D / 2 + .0015) for s in (-1, 1)])
    if NB: links_rear_nb()
    else:
        ll = V(R_LINK_LOW); link('su_arblink_r', ll, he - X * .0020, (0, 1, 0), (1, 0, 0), r=.0115, w=.0205); both('su_arblink_bolt_low_r', bolt(ll - Y * .0152, -Y, .008, .040)); both('su_arblink_nut_low_r', freenut(ll + Y * .0152, Y, .008)); both('su_arblink_bolt_up_r', bolt(he + X * .0095, X, .008, .040)); both('su_arblink_nut_up_r', freenut(e_ - X * .0045, -X, .008))
    rub = cut(loft([[m + V((a, b, k)) for a, b in round_poly([(-.0130, -.0132), (.0130, -.0132), (.0130, .0125), (-.0130, .0125)], .005, 3)] for k in (-.0135, .0135)], 'rubber'), [cyl(m - X * .05, m + X * .05, R_ARB_D / 2 + .0001, seg=24)])
    g = [[m + V((a, b, k)) for k in (-.0100, 0, .0100)] for a, b in [(-.0290, -.0118), (-.0165, -.0118), (-.0146, -.0090), (-.0146, .0090), (-.0120, .0138), (.0120, .0138), (.0146, .0090), (.0146, -.0090), (.0165, -.0118), (.0290, -.0118)]]; cl = cut(sheet(g, .0024, 'black_paint', subdiv=1), [cyl(m + V((s * .0205, -.03, 0)), m + V((s * .0205, .03, 0)), .0043, seg=14) for s in (-1, 1)] + [cyl(m - X * .02, m + X * .02, R_ARB_D / 2 + .0015, seg=20)])
    both('su_arb_rubber_r', rub); both('su_arb_clamp_r', cl, *[bolt(m + V((s * .0205, -.0104, 0)), Y, .008, .018) for s in (-1, 1)])

if NB and YEAR >= 2004 and 'bars' in WANT: tower_brace(silver=TURBO)

# ================================================================ power steering rack
def bellows(p0, p1, r0, r1, big, n, m='rubber', wall=.0015, seg=40):
    """Pleated boot from p0 (neck radius r0) to p1 (neck r1); pleats taper from `big` down to r1."""
    p0, p1 = V(p0), V(p1); L = (p1 - p0).length; pr = [(0, r0), (.010, r0)]; h = (L - .022) / n
    for k in range(n): f = (k + .5) / n; o = big + (r1 * 1.9 - big) * f ** 1.3; pr += [(.010 + h * (k + .22), o - .0052), (.010 + h * (k + .42), o - .0004), (.010 + h * (k + .60), o), (.010 + h * (k + .85), o - .0048)]
    return lathe(pr + [(L - .010, r1), (L, r1)] + [(d, r - wall) for d, r in ([(L, r1), (L - .010, r1)] + pr[::-1])], p0, p1 - p0, seg, m, closed=True)
def hexcyl(p0, p1, af, m='zinc', bore=0):
    a, u, w = _fr(V(p1) - V(p0)); R = af / math.sqrt(3); q = lathe([(0, 0), (0, R * .93), (.0008, R), ((V(p1) - V(p0)).length - .0008, R), ((V(p1) - V(p0)).length, R * .93), ((V(p1) - V(p0)).length, 0)], p0, a, 6, m); return cut(q, [cyl(V(p0) - a, V(p1) + a, bore, seg=20)]) if bore else q
if 'rack' in WANT:
    ry, rz = RACK['y'], RACK['z']; rx = lambda x: V((x, ry, rz)); P0, PT = V(PINION[0]), V(PINION[1]); pa = (PT - P0).normalized(); ps = lambda s: P0 + pa * s
    dp = V((0, P0.y - ry, P0.z - rz)).normalized(); yd = -dp; ports = {k: V(p) for k, p in HOSE_PORTS.items()}; fw = (-Y - pa * (-Y).dot(pa)).normalized(); xb = .258
    PIP = [(ps(.040) + fw * .0215, .100), (ps(.058) + fw * .0215, -.228)]
    # housing: aluminium casting round pinion and valve, steel cylinder tube to the right
    h = cast([cyl(rx(.122), rx(xb), .0225, seg=40), cyl(ps(-.046), ps(.104), .0218, seg=40), cyl(rx(.215), rx(.215) + yd * .036, .0170, seg=32), cyl(rx(.1115), rx(.134), .0225, seg=40), cyl(ps(.030), ps(.036), .0245, seg=36),
        cyl(ps(.0658), ps(.0658) + (ports['pressure'] - ps(.0658)) * .80, .0110, seg=24), cyl(ps(.055), ps(.055) + (ports['back'] - ps(.055)) * .9, .0095, seg=24)] + [cyl(q - fw * .012, q + fw * .0005, .0080, seg=20) for q, _ in PIP] + [bar([rx(.130) + dp * .012, rx(.170) + dp * .020, rx(.205) + dp * .024 + pa * .012], [.006, .0075, .010])], .0022, 5, .24, 'cast_alu')
    h = cut(h, [cyl(rx(.10), rx(.28), .0133, seg=32), cyl(ps(-.06), ps(.030), .0110, seg=28), cyl(ps(.0295), ps(.12), .0168, seg=36), cyl(rx(.215), rx(.215) + yd * .05, .0126, seg=28), cyl(ps(.0658), ports['pressure'], .0045, seg=16)])
    RLAB = [loft([[rx(x) + V((0, r * math.sin(t), -r * math.cos(t))) for t, r in [(-.75 + 1.5 * k / 10, .02195) for k in range(11)] + [(.75 - 1.5 * k / 10, .0212) for k in range(11)]] for x in (-.142, -.106)], 'label_white')]
    o = [h, lathe([(-.262, .0183), (-.262, .0232), (-.250, .0232), (-.249, .0205), (.113, .0205), (.113, .0183)], rx(0), X, 48, 'steel', closed=True), lathe([(-.1450, .0203), (-.1450, .0216), (.0600, .0216), (.0600, .0203)], rx(0), X, 48, 'black_paint', closed=True), *[ring(rx(x), X, .0236, .0203, .0085, 'cast_alu', 48, .0012) for x in (.0660, .0820)], *RLAB, lathe([(.2575, .0140), (.2575, .0218), (.2620, .0232), (.2660, .0232), (.2660, .0140)], rx(0), X, 40, 'cast_alu', closed=True), ring(rx(.1065), X, .0230, .0204, .009, 'steel', 40, .001)]
    o += [cyl(rx(x) + V((0, -.006, .0185)), rx(x) + V((0, -.0065, .0255)), .0072, 'steel', 20, bevel=.0006) for _, x in PIP]; part('su_rack_housing', *o)
    pp = []
    for (q, x), lift, back in zip(PIP, (.010, .010), (.008, -.012)):
        e = rx(x) + V((0, -.0065, .0250)); pth = [q, q + fw * .014 + Z * .002, V((q.x - .022, e.y - .010 + back, e.z + lift - .002)), V((x + .060, e.y - .006 + back, e.z + lift - .004)), V((x + .022, e.y - .002, e.z + .0110)), V((x + .008, e.y - .001, e.z + .0135)), V((x + .001, e.y, e.z + .0120)), e + Z * .004]
        pp += [tube(smooth_path(pth, 7), .0032, 'zinc', 12), hexcyl(q + fw * .0005, q + fw * .010, .0110), hexcyl(e, e + Z * .0080, .0110)]
    part('su_rack_pipes', *pp)
    th = math.radians(28); t = V((0, math.cos(th), math.sin(th))); n = V((0, -math.sin(th), math.cos(th)))
    for sx, w_ in ((-1, 'right'), (1, 'left')):
        c = rx(RACK['x_clamp'][0 if sx < 0 else 1]); ri = .0217 if sx < 0 else .0229
        blk = [(-.0262, -.0266), (-.0262, 0)] + [(-.0262 * math.cos(math.radians(a)), .0262 * math.sin(math.radians(a))) for a in range(12, 169, 12)] + [(.0262, 0), (.0262, -.0266)]
        rub = cut(loft([[c + t * a + n * b + X * k for a, b in blk] for k in (-.0185, .0185)], 'rubber'), [cyl(c - X * .03, c + X * .03, ri, seg=40), box(c - n * .02, (.06, 1.98 * ri, .04), 'rubber', 0, rot=Matrix((X, t, n)).transposed())]); part(f'su_rack_mount_{w_}', rub)
        pth = [(-.0490, -.0236), (-.0345, -.0236), (-.0297, -.0200), (-.0293, 0)] + [(-.0293 * math.cos(math.radians(a)), .0293 * math.sin(math.radians(a))) for a in range(12, 169, 12)] + [(.0293, 0), (.0297, -.0200), (.0345, -.0236), (.0490, -.0236)]
        cl = sheet([[c + t * a + n * b + X * k for k in (-.0150, -.0135, 0, .0135, .0150)] for a, b in pth], .0030, 'black_paint', subdiv=1); cl = cut(cl, [cyl(c + t * s * .0390 - n * .05, c + t * s * .0390, .0054, seg=16) for s in (-1, 1)])
        part(f'su_rack_clamp_{w_}', cl, *[bolt(c + t * s * .0390 - n * .0236, n, .010, .026) for s in (-1, 1)])
    # rack bar with its teeth and the piston
    bar_ = cut(lathe([(-.2900, 0), (-.2900, .0112), (-.2885, .0120), (.2885, .0120), (.2900, .0112), (.2900, 0)], rx(0), X, 40, 'steel_polished'), [box(rx(.212) + dp * .0105, (.156, .030, .0100), bevel=0, rot=Matrix((X, dp.cross(X), dp)).transposed())])
    tt = []; k0 = int(.074 / .00617)
    for k in range(-k0, k0 + 1):
        c = rx(.215 + .003085 + k * .00617); g = [(-.0025, .0050), (.0025, .0050), (.0011, .0094), (-.0011, .0094)]; tt.append(loft([[c + X * a + dp * b + pa * (s * l) for (a, b), l in zip(g, (.0104, .0104, .0076, .0076))] for s in (-1, 1)], 'steel_polished'))
    part('su_rack_bar', bar_, *tt, smooth=30)
    part('su_rack_piston', lathe([(-.0060, .0121), (-.0060, .0172), (-.0050, .0180), (-.0024, .0180), (-.0024, .0162), (.0024, .0162), (.0024, .0180), (.0050, .0180), (.0060, .0172), (.0060, .0121)], rx(-.066), X, 48, 'steel', closed=True), ring(rx(-.0745), X, .0142, .0117, .0022, 'steel_dark', 32), ring(rx(-.0575), X, .0142, .0117, .0022, 'steel_dark', 32))
    part('su_rack_pistonring', ring(rx(-.066), X, .0183, .0170, .0042, 'black_plastic', 48, .0003), ring(rx(-.066), X, .0171, .0161, .0030, 'rubber', 40, .0008))
    part('su_rack_seals', *[q for x, s in ((.098, 1), (-.2285, -1)) for q in (lathe([(0, .0122), (0, .0182), (s * .0070, .0182), (s * .0070, .0150), (s * .0020, .0138), (s * .0055, .0122)], rx(x), X, 40, 'rubber', closed=True), ring(rx(x + s * .0090), X, .0180, .0123, .0022, 'white_plastic', 40, .0003))])
    part('su_rack_holder', lathe([(-.2600, .0124), (-.2600, .0181), (-.2400, .0181), (-.2400, .0160), (-.2430, .0124)], rx(0), X, 40, 'black_plastic', closed=True), *[ring(rx(x), X, .0184, .0172, .0022, 'rubber', 40, .0007) for x in (-.255, -.249)])
    # support yoke with spring, adjusting cover and locknut
    yk = rx(.215); part('su_rack_yoke', cut(cyl(yk + yd * .004, yk + yd * .0250, .0124, 'steel', 32, bevel=.0008), [cyl(yk - X * .02, yk + X * .02, .0122, seg=40)]), ring(yk + yd * .0225, yd, .0126, .0116, .0020, 'rubber', 32, .0006), sheet([[yk + (yd * math.cos(a) + yd.cross(X) * math.sin(a)) * .0123 + X * b for b in (-.007, .007)] for a in np.linspace(-.8, .8, 9)], .0006, 'natural_plastic', subdiv=0))
    part('su_rack_yokespring', spring(yk + yd * .0225, yk + yd * .0370, .0062, .0020, 3.6, 'steel', 8)); part('su_rack_yokecover', cut(cyl(yk + yd * .0310, yk + yd * .0480, .0125, 'cast_alu', 32, bevel=.0010), [hexcyl(yk + yd * .043, yk + yd * .052, .0110), cyl(yk + yd * .030, yk + yd * .038, .0085, seg=24)])); part('su_rack_yokenut', hexcyl(yk + yd * .0365, yk + yd * .0435, .0330, 'zinc_yellow', .0126))
    # pinion, valve and their seals
    spin_ = gear(ps(.002), pa, 7, .00688, .036, .001, 0, 'steel_polished'); part('su_pinion', spin_, lathe([(-.0420, 0), (-.0420, .0045), (-.0405, .0050), (-.0375, .0050), (-.0365, .0060), (-.0160, .0060), (-.0160, 0)], P0, pa, 24, 'steel_polished'), lathe([(.0195, 0), (.0195, .0068), (.0290, .0068), (.0300, .0125), (.0360, .0125), (.0365, .0115), (.0365, 0)], P0, pa, 32, 'steel_polished'))
    def ballbearing(c, a, ri, ro, w, nb=9):
        rm, r = (ri + ro) / 2, (ro - ri) * .27; return [ring(c, a, ro, ro - (ro - ri) * .28, w, 'steel_polished', 40, .0004), ring(c, a, ri + (ro - ri) * .28, ri, w, 'steel_polished', 32, .0004), balls(c, a, rm, r, nb), ring(c, a, rm + .0006, rm - .0006, w * .6, 'brass', 32, .0002)]
    part('su_pinion_bearing_low', *ballbearing(ps(-.0300), pa, .0060, .0109, .0085, 8)); part('su_pinion_nut', hexcyl(ps(-.0420), ps(-.0365), .0110, 'zinc', .0048)); part('su_pinion_plug', cut(lathe([(-.0560, 0), (-.0560, .0105), (-.0550, .0115), (-.0480, .0115), (-.0480, .0150), (-.0462, .0150), (-.0462, .0108), (-.0440, .0105), (-.0440, .0085), (-.0520, .0080), (-.0520, 0)], P0, pa, 32, 'zinc'), [hexcyl(ps(-.060), ps(-.0535), .012)]))
    part('su_valve_sleeve', lathe([(.0385, .0099), (.0385, .0150), (.0425, .0150), (.0425, .0138), (.0455, .0138), (.0455, .0150), (.0500, .0150), (.0500, .0138), (.0530, .0138), (.0530, .0150), (.0575, .0150), (.0575, .0138), (.0605, .0138), (.0605, .0150), (.0650, .0150), (.0650, .0138), (.0680, .0138), (.0680, .0150), (.0720, .0150), (.0720, .0138), (.0750, .0138), (.0750, .0150), (.0780, .0150), (.0780, .0099)], P0, pa, 40, 'steel_polished', closed=True))
    part('su_valve_rings', *[ring(ps(s), pa, .0165, .0139, .0024, 'brass', 40, .0003) for s in (.0440, .0515, .0590, .0665, .0735)])
    sp_ = lathe([(.0375, .0034), (.0375, .0097), (.0790, .0097), (.0800, .0085), (.1040, .0085), (.1060, .0080), (.1070, .0080), (.1070, .0034)], P0, pa, 32, 'steel_polished', closed=True); L_ = (PT - P0).length
    part('su_valve_spool', sp_, spline_shaft(ps(.1065), PT, .0084, 24, .0009), *[box(ps(.058) + (V((1, 0, 0)) - pa * pa.x).normalized() * 0 + q * .0096, (.0016, .0030, .026), 'steel_dark', .0004, rot=Matrix((q, pa.cross(q), pa)).transposed()) for q in [(_fr(pa)[1] * math.cos(a) + _fr(pa)[2] * math.sin(a)) for a in np.arange(8) * TAU / 8]])
    part('su_torsion_bar', lathe([(.0250, 0), (.0250, .0032), (.0340, .0032), (.0370, .0022), (.0960, .0022), (.1000, .0032), (.1200, .0032), (.1200, 0)], P0, pa, 16, 'steel'), cyl(ps(.1010) - _fr(pa)[1] * .0084, ps(.1010) + _fr(pa)[1] * .0084, .0016, 'steel_dark', 10))
    part('su_pinion_bearing_top', *ballbearing(ps(.0850), pa, .0086, .0166, .0080, 9)); part('su_pinion_seal', lathe([(.0905, .0100), (.0905, .0167), (.0975, .0167), (.0975, .0155), (.0925, .0150), (.0925, .0112), (.0965, .0087), (.0935, .0087)], P0, pa, 40, 'rubber', closed=True), tube(arc(ps(.0990), pa, .0166, 12, 348, 40), .0008, 'steel_dark', 8)); part('su_pinion_cover', lathe([(.1000, .0225), (.1060, .0225), (.1078, .0200), (.1100, .0120), (.1150, .0100), (.1150, .0087), (.1085, .0100), (.1060, .0180), (.1040, .0212), (.1000, .0212)], P0, pa, 40, 'rubber', closed=True))
    # tie rods
    b0 = rx(RACK_BALL_X); tr = V(F_TRE); d = (tr - b0).normalized(); L = (tr - b0).length
    both('su_tierod_socket_f', lathe([(.2902, 0), (.2902, .0135), (.2910, .0148), (.3000, .0155), (.3120, .0152), (.3160, .0125), (.3165, .0098), (.3130, .0092), (.3112, .0100)] + [(.306 + .0110 * math.sin(a), .0110 * math.cos(a)) for a in (.35, 0, -.4, -.8, -1.2)] + [(.2950, 0)], rx(0), X, 36, 'steel_dark'), ring(rx(.2890), X, .0165, .0122, .0020, 'zinc', 32))
    both('su_tierod_inner_f', lathe([(-.0098, 0), (-.0098, .0035)] + [(.0105 * math.sin(a), .0105 * math.cos(a)) for a in np.linspace(-1.1, .88, 12)] + [(.0110, .0060), (.0250, .0062), (.0300, .0070), (.0800, .0070), (.0830, .0060), (.0940, .0060), (.0970, .0070), (L - .128, .0070), (L - .1275, .0064), (L - .1275, 0)], b0, d, 24, 'cast_plated'), thread(b0 + d * (L - .1278), b0 + d * (L - .046), .0070, .0015), hexcyl(b0 + d * (L - .150), b0 + d * (L - .138), .0140, 'cast_plated'))
    both('su_tierod_nut_f', hexcyl(b0 + d * (L - .0960), b0 + d * (L - .0870), .0190, 'zinc', .0068))
    en = cut(cast([cyl(b0 + d * (L - .0860), b0 + d * (L - .0100), .0105, seg=28), cyl(tr - Z * .0135, tr + Z * .0085, .0158, seg=36)], .0016, 4, .3, 'steel_dark'), [cyl(tr - Z * .0103, tr + Z * .02, .0120, seg=28), cyl(b0 + d * (L - .10), b0 + d * (L - .040), .0068, seg=20)])
    both('su_tierod_end_f', en, cyl(tr - Z * .0150, tr - Z * .0120, .0125, 'steel_dark', 32, bevel=.0008)); both('su_tierod_seat_f', lathe([(.0070, .0085), (.0070, .0117), (-.0100, .0117), (-.0100, .0042), (-.0078, .0078), (-.0040, .0103), (.0, .0109), (.0045, .0101)], tr, Z, 28, 'natural_plastic', closed=True))
    both('su_tierod_stud_f', ball_stud(tr, Z, .0106, .0075, .0410, .0580, .012)); both('su_tierod_boot_f', boot_rubber(tr, Z, [(.0088, .0152), (.0103, .0160), (.0130, .0152), (.0165, .0130), (.0200, .0105), (.0230, .0098)]), ring(tr + Z * .0100, Z, .0170, .0156, .0018, 'steel_dark', 32, .0004)); both('su_tierod_castle_f', cnut(tr + Z * .0405, Z, .012))
    p1 = b0 + d * .0900; bo = bellows(rx(.2480), p1, .0238, .0068, .0310, 9); bd = (p1 - rx(.2480)).normalized(); both('su_rack_boot_f', bo, tube(arc(rx(.2480) + bd * .0052, bd, .0244, 0, 700, 60), .0008, 'zinc', 6), ring(p1 - bd * .0050, bd, .0084, .0070, .0055, 'zinc', 28, .0004), box(p1 - bd * .0050 + Z * .0095, (.0055, .0040, .0032), 'zinc', .0006))

# ================================================================ steering shafts and column
def yoke(c, d, e, L, hub, clamp=False, m='steel_dark', ear=.0140, bore=0):
    """Half of a universal joint: hub on the shaft side `d`, two ears holding the pin along `e`."""
    c, d, e = V(c), V(d).normalized(), V(e).normalized(); q = d.cross(e); o = [cyl(c + d * .0200, c + d * L, hub, m, 32, bevel=.0012), cyl(c + d * .0165, c + d * .0230, .0172, m, 32, bevel=.0015)]
    for s in (-1, 1): O = [(.0215, -.0095), (.0215, .0095), (.004, .0112)] + [(.0112 * math.cos(math.radians(a)), .0112 * math.sin(math.radians(a))) for a in range(100, 261, 16)] + [(.004, -.0112)]; o += [stamp(O, [circ(0, 0, .0062, 18)], flat(.0052), plane(c + e * s * ear, d, q), m, rings=(.001,), grid=.012), cyl(c + e * s * (ear - .0030), c + e * s * (ear + .0030), .0061, 'steel_polished', 20, bevel=.0005)]
    if clamp: k = c + d * (L - .011); o += [box(k + q * (hub + .0030), (.0200, .0140, .0100), m, .0015, rot=Matrix((e, d, q)).transposed()), bolt(k + q * (hub + .0035) + e * .0100, e, .008, .024), box(k + q * (hub + .0030), (.0018, .0145, .0120), 'black_plastic', 0, rot=Matrix((e, d, q)).transposed())]
    return cut(o[0], [cyl(c + d * .024, c + d * (L + .01), bore, seg=24)]) if 0 else join(o, 'yoke')
def cross_(c, e, f): c, e, f = V(c), V(e).normalized(), V(f).normalized(); return [cyl(c - k * .0135, c + k * .0135, .0044, 'steel_polished', 16) for k in (e, f)] + [cyl(c - k * .0085, c + k * .0085, .0068, 'steel', 20, bevel=.001) for k in (e, f)]
if 'column' in WANT:
    P0, PT = V(PINION[0]), V(PINION[1]); pa = (PT - P0).normalized(); JL, JU = V(JOINT_LOW), V(JOINT_UP); ca = V(COLUMN_AXIS); on = lambda d: V(STEER) - ca * d; sa = (JU - JL).normalized(); SL = (JU - JL).length; D = (JU - V(STEER)).length
    dl = (PT - JL).normalized(); e1 = dl.cross(sa).normalized(); e2 = sa.cross(e1).normalized()
    part('su_joint_low', yoke(JL, dl, e1, (PT - JL).length + .0250, .0142, True), *cross_(JL, e1, e2)); g1 = sa.cross(ca).normalized(); g2 = sa.cross(g1).normalized(); g3 = ca.cross(g1).normalized()
    part('su_shaft_low', yoke(JL, sa, e2, .058, .0118), spline_shaft(JL + sa * .050, JL + sa * (SL * .62), .0090, 24, .0010)); part('su_shaft_up', yoke(JU, -sa, g1, .060, .0128), lathe([(SL * .42, .0092), (SL * .42, .0128), (SL * .42 + .004, .0134), (SL * .42 + .030, .0134), (SL * .42 + .036, .0122), (SL - .055, .0122), (SL - .055, .0092)], JL, sa, 32, 'black_paint', closed=True), ring(JL + sa * (SL * .42 + .001), sa, .0140, .0091, .0060, 'rubber', 28, .001))
    part('su_column_shaft', yoke(JU, ca, g3, .046, .0132, True), *cross_(JU, g1, g3), lathe([(-(D - .030), 0), (-(D - .030), .0098), (-.420, .0098), (-.418, .0115), (-.185, .0115), (-.184, .0143), (-.156, .0143), (-.155, .0115), (-.070, .0115), (-.069, .0100), (-.066, .0100), (-.064, .0098), (-.062, .0098), (-.062, 0)], STEER, ca, 32, 'steel'),
         loft([[on(s) + (_fr(ca)[1] * math.cos(math.pi * k / 30) + _fr(ca)[2] * math.sin(math.pi * k / 30)) * (r - (.0008 if k % 2 else 0)) for k in range(60)] for s, r in ((.0625, .0096), (.046, .0088), (.036, .0080))], 'steel'), thread(on(.036), on(.018), .0070, .0015), *[cyl(on(s) - X * .0117, on(s) + X * .0117, .0024, 'white_plastic', 12) for s in (.405, .390)])
    # outer tube, upper bracket on its break-away capsules, lower bracket
    bk = V(COLUMN_BRACKET); up = X.cross(ca); up = up if up.z > 0 else -up
    tu = cut(lathe([(-.470, .0197), (-.470, .0215), (-.040, .0215), (-.040, .0197)], STEER, ca, 48, 'black_paint', closed=True), [box(on(.170) + up * .02, (.012, .022, .03), bevel=0, rot=Matrix((X, ca, up)).transposed())])
    part('su_column_tube', tu, lathe([(-.632, .0147), (-.632, .0165), (-.455, .0165), (-.452, .0196), (-.440, .0196), (-.440, .0147)], STEER, ca, 40, 'zinc', closed=True), *[ring(on(s), ca, .0224, .0212, .0050, 'black_paint', 40, .0008) for s in (.300, .444)])
    plt = lambda s: round_poly([(s * .0195, -.050), (s * .046, -.050), (s * .086, -.036), (s * .086, .036), (s * .046, .050), (s * .0195, .050)], .006, 4); ub_ = []
    for s in (-1, 1): ub_ += [stamp(plt(s), [round_poly([(s * .065 - .0100, -.020), (s * .065 + .0100, -.020), (s * .065 + .0100, .037 - .012), (s * .065 - .0100, .037 - .012)], .004, 3)], flat(.0030), plane(bk + up * .0100, X, ca), rings=(.001,), grid=.018), sheet_plate([(-.050, .0095), (.050, .0095), (.042, -.012), (-.042, -.012)], [], bk + X * s * .0231, ca, up, .0028), weld([bk + X * s * .0240 + up * .0080 + ca * k for k in (-.045, .045)], .0026)]
    part('su_column_bracket_up', *ub_, sheet([[bk + (X * math.cos(math.radians(a)) + up * math.sin(math.radians(a))) * .0243 + ca * k for k in (-.040, 0, .040)] for a in range(180, 361, 15)], .0026, 'black_paint', subdiv=1))
    cp = []
    for s in (-1, 1):
        c = bk + X * s * .065 + up * .0100 + ca * .003; R = Matrix((X, ca, up)).transposed(); k = join([box(c, (.0190, .042, .0040), 'cast_alu', .001, rot=R), box(c + up * .0036, (.0300, .046, .0036), 'cast_alu', .0012, rot=R), box(c - up * .0036, (.0300, .046, .0036), 'cast_alu', .0012, rot=R)]); cp += [cut(k, [cyl(c - up * .02, c + up * .02, .0045, seg=18)]), bolt(c - up * .0056, -up, .008, .028)]
    part('su_column_capsules', *cp)
    lb_ = V(COLUMN_LOWER_BRACKET); O = [(-.074, -.012), (-.046, -.016), (-.028, -.026), (0, -.031), (.028, -.026), (.046, -.016), (.074, -.012), (.074, .012), (.046, .016), (.028, .025), (0, .030), (-.028, .025), (-.046, .016), (-.074, .012)]
    lbk = stamp(round_poly(O, .006, 3), [circ(0, 0, .0166, 32)] + [circ(s * .055, 0, .0046, 16) for s in (-1, 1)], channel(0, .010, t=.0028, r=.004), plane(lb_, X, up)); part('su_column_bracket_low', lbk, weld(arc(lb_ - ca * .001, ca, .0178, 0, 360, 24)[:-1], .0022, closed=True), *[q for s in (-1, 1) for q in (bolt(lb_ + X * s * .055 + ca * .0008, ca, .008, .024),)])
    part('su_column_bearing_up', *ballbearing(on(.0560), ca, .0101, .0170, .0080, 10), lathe([(-.0620, .0170), (-.0620, .0196), (-.0500, .0196), (-.0500, .0170)], STEER, ca, 40, 'rubber', closed=True)) if 'rack' in WANT else None
    part('su_column_bearing_low', *(ballbearing(on(.6200), ca, .0099, .0146, .0070, 10) if 'rack' in WANT else [ring(on(.62), ca, .0146, .0099, .007)]))
    fd = .7185; lob = curve2([(.040, .036), (.060, -.002), (.062, -.016), (.046, -.022), (.034, -.036), (.016, -.066), (.004, -.071), (-.010, -.062), (-.022, -.046), (-.050, -.046), (-.062, -.038), (-.060, -.024), (-.044, -.008), (-.039, .012), (-.024, .029), (0, .041), (.024, .042)], 4)
    cov = stamp(lob, [circ(0, 0, .0335, 40), circ(.0520, -.0105, .0045, 14), circ(-.0520, -.0355, .0045, 14)], channel(.0150, .0142, t=.0022, r=.007, extra=lambda u, v, d: -.0110 * np.maximum(np.exp(-(np.hypot(u - .052, v + .0105) / .0125) ** 4), np.exp(-(np.hypot(u + .052, v + .0355) / .0125) ** 4))), lambda a, b, c: np.c_[.350 + a, .4000 + c, .5360 + b], 'rubber', grid=.010)
    cn = [q for a, b in ((.052, -.0105), (-.052, -.0355)) for q in (nut((.350 + a, .4050, .536 + b), (0, 1, 0), .006, 'zinc'), cyl((.350 + a, .397, .536 + b), (.350 + a, .4163, .536 + b), .0029, 'zinc', 12))]
    part('su_column_boot', cov, *cn, lathe([(-fd - .0015, .0310), (-fd - .0015, .0410), (-fd + .0015, .0410), (-fd + .0030, .0350), (-fd + .0140, .0300), (-fd + .0180, .0240), (-fd + .0240, .0250), (-fd + .0290, .0170), (-fd + .0360, .0150), (-fd + .0420, .0104), (-fd + .0420, .0098), (-fd + .0330, .0128), (-fd + .0265, .0150), (-fd + .0220, .0225), (-fd + .0160, .0215), (-fd + .0110, .0278)], STEER, ca, 48, 'rubber', closed=True))
    q0, q1 = P0 + pa * .1005, JL + sa * .0530; bd = (q1 - q0).normalized(); n = 6; Lb = (q1 - q0).length; pr = [(0, .0232), (.009, .0232)]
    for k in range(n): h = (Lb - .021) / n; o = .0305 - .0070 * (k / (n - 1)) ** 2; pr += [(.009 + h * (k + .25), o - .0045), (.009 + h * (k + .50), o), (.009 + h * (k + .62), o), (.009 + h * (k + .88), o - .0040)]
    pr += [(Lb - .009, .0136), (Lb, .0130)]; part('su_joint_boot', boot_rubber(q0, bd, pr, 'rubber', .0015, 40), ring(q0 + bd * .0045, bd, .0240, .0230, .0050, 'zinc', 40, .0004))

export('suspension')
