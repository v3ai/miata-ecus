"""System `block`: cylinder block, crank drive, lubrication, flywheel, engine mounts, crank pulley. Traced from the manual's drawings and photos of the 1.8 BP engine."""
import os, sys
if int(os.environ.get('CAR_YEAR', 1996)) >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'block_nb.py')).read(), 'block_nb.py', 'exec')); sys.exit(0)          # second generation: block_nb.py
import time, os
import hard
YR = int(os.environ.get('CAR_YEAR', 1996)); OSY = .215 if YR < 1994 else .218 if YR == 1994 else .212; B6 = YR < 1994; THIN = YR < 1991          # short crank nose: 1990 and the first 1991 cars, to engine no. 209445
if B6: hard.RAW = True; hard.CYL_Y, hard.BLOCK_Y, hard.PULLEY_FRONT_Y = [-.045, .046, .137, .228], (-.100, .290), -.2055          # 1990-93: written in the 1.8's lengths too, and closed up piece by piece (see "shorter" below)
EY = hard.CYL_Y[0] - .075                                                   # built with cylinder 1 at y .075 and moved to its place on export
hard.CYL_Y = [y - EY for y in hard.CYL_Y]; hard.BLOCK_Y = tuple(y - EY for y in hard.BLOCK_Y); hard.BELL_Y -= EY; hard.PULLEY_FRONT_Y -= EY
from lib import *
from engine_if import *
import numpy as np, openvdb
reset()
_lathe = lathe
def lathe(profile, *a, closed=False, **k):
    """Turned piece; a profile that does not start or end on the axis gets a flat end there, so that every piece is a closed solid."""
    p = list(profile)
    if not closed: p = ([(p[0][0], 0)] if p[0][1] > 1e-7 else []) + p + ([(p[-1][0], 0)] if p[-1][1] > 1e-7 else [])
    return _lathe(p, *a, closed=closed, **k)
ONLY = set(filter(None, os.environ.get('BK_ONLY', '').split(',')))          # build some groups only, while working: writes _bk.glb instead
ZC = CRANK[1]; MAIN_Y = BOLT_Y; UP = [1, -1, -1, 1]                           # throw of each cylinder at crank angle 0
PIN_Z = [ZC + STROKE / 2 * u for u in UP]; ROD_L = .1329; WRIST_Z = [z + ROD_L for z in PIN_Z]
MAIN_R = .02497; PIN_R = .02247; JET = [(-.068, y + .0225) for y in CYL_Y]
HS = STROKE / 2; K = BORE / .083                                            # half the stroke; sideways sizes of the piston against the 83 mm one
w = lambda x, y, z: V((x, y, ZC + z))                                       # z counted from the crank centre
xz = lambda p: (p[0], p[1] - ZC)

# ------------------------------------------------------------------ castings: distance fields with soft joints, meshed once
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
class Cast:
    """Solid on a grid (x, y, z from the crank centre). add/sub shapes with a blend radius k; shapes are (function, low corner, high corner)."""
    def __init__(s, lo, hi, h=.00125):
        s.lo, s.h = np.array(lo, np.float32), h; s.n = [int(math.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi)]; s.D = np.full(s.n, .02, np.float32); s.ax = [np.arange(n, dtype=np.float32) * h + a for n, a in zip(s.n, lo)]
    def _do(s, sh, k, sub):
        f, lo, hi = sh; p = k + 3 * s.h; I = [slice(max(0, int((a - p - l) / s.h)), max(0, min(n, int((b + p - l) / s.h) + 2))) for a, b, l, n in zip(lo, hi, s.lo, s.n)]
        if any(i.stop <= i.start for i in I): return s
        X, Y, Z = s.ax[0][I[0]][:, None, None], s.ax[1][I[1]][None, :, None], s.ax[2][I[2]][None, None, :]; d = np.broadcast_to(f(X, Y, Z), s.D[tuple(I)].shape).astype(np.float32)
        s.D[tuple(I)] = -smin(-s.D[tuple(I)], d, k) if sub else smin(s.D[tuple(I)], d, k); return s
    def add(s, sh, k=.004): return s._do(sh, k, False)
    def sub(s, sh, k=.002): return s._do(sh, k, True)
    def mesh(s, name, material, tris=None, shift=ZC):
        s.D[0], s.D[-1], s.D[:, 0], s.D[:, -1], s.D[:, :, 0], s.D[:, :, -1] = [.005] * 6
        g = openvdb.FloatGrid(4 * s.h); g.copyFromArray(np.clip(s.D, -4 * s.h, 4 * s.h)); g.transform = openvdb.createLinearTransform(voxelSize=s.h); pts, t, q = g.convertToPolygons(isovalue=0, adaptivity=.02)
        pts = pts + s.lo; pts[:, 2] += shift; me = bpy.data.meshes.new(name); me.from_pydata(pts.tolist(), [], [tuple(map(int, f)) for f in t] + [tuple(map(int, f)) for f in q]); me.update(); me.materials.append(mat(material))
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); mod(o, 'SMOOTH', factor=.5, iterations=2); apply(o)
        if tris and globals()['tris'](o) > tris: mod(o, 'DECIMATE', ratio=tris / globals()['tris'](o)); apply(o)
        heal(o); fix_normals(o); return o
def _ext(p, r): p = np.array(p); return p.min(0) - r, p.max(0) + r
def s_cyl(p0, p1, r, rd=0, r2=None):
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); a = (p1 - p0) / L; r2 = r if r2 is None else r2
    def f(X, Y, Z):
        x, y, z = X - p0[0], Y - p0[1], Z - p0[2]; t = x * a[0] + y * a[1] + z * a[2]; q = np.sqrt(np.maximum(x * x + y * y + z * z - t * t, 0)); rr = r + (r2 - r) * np.clip(t / L, 0, 1)
        u, v = q - rr + rd, np.abs(t - L / 2) - L / 2 + rd; return np.minimum(np.maximum(u, v), 0) + np.hypot(np.maximum(u, 0), np.maximum(v, 0)) - rd
    return (f, *_ext([p0, p1], max(r, r2)))
def s_cap(p0, p1, r, r2=None):
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; L2 = d @ d; r2 = r if r2 is None else r2
    def f(X, Y, Z):
        x, y, z = X - p0[0], Y - p0[1], Z - p0[2]; t = np.clip((x * d[0] + y * d[1] + z * d[2]) / L2, 0, 1); return np.sqrt((x - t * d[0]) ** 2 + (y - t * d[1]) ** 2 + (z - t * d[2]) ** 2) - (r + (r2 - r) * t)
    return (f, *_ext([p0, p1], max(r, r2)))
def s_box(lo, hi, rd=0):
    lo, hi = np.array(lo, float), np.array(hi, float); c, e = (lo + hi) / 2, (hi - lo) / 2 - rd
    def f(X, Y, Z):
        q = [np.abs(v - c[i]) - e[i] for i, v in enumerate((X, Y, Z))]; return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - rd
    return f, lo, hi
def s_poly(pts, axis, a0, a1, rd=0):
    """Prism: 2D outline in the other two axes (in the order x, y, z), from a0 to a1 along axis."""
    P = [np.array(p, float) for p in pts]; o = [i for i in range(3) if i != axis]; lo2, hi2 = np.min(P, 0), np.max(P, 0); lo, hi = [0] * 3, [0] * 3; lo[axis], hi[axis] = a0, a1
    for i, k in enumerate(o): lo[k], hi[k] = lo2[i], hi2[i]
    def f(*C):
        U, W, A = C[o[0]], C[o[1]], C[axis]; d = None; s = None
        for i, p in enumerate(P):
            q = P[i - 1]; e = q - p; wx, wy = U - p[0], W - p[1]; t = np.clip((wx * e[0] + wy * e[1]) / (e @ e), 0, 1); dd = (wx - e[0] * t) ** 2 + (wy - e[1] * t) ** 2; d = dd if d is None else np.minimum(d, dd)
            c1, c2, c3 = W >= p[1], W < q[1], e[0] * wy > e[1] * wx; fl = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3); s = np.where(fl, -1., 1.) * (1 if s is None else s)
        d2 = s * np.sqrt(d); u, v = d2 + rd, np.abs(A - (a0 + a1) / 2) - (a1 - a0) / 2 + rd; return np.minimum(np.maximum(u, v), 0) + np.hypot(np.maximum(u, 0), np.maximum(v, 0)) - rd
    return f, lo, hi
def _bool(o, t, op, solver='MANIFOLD'):
    m = mod(o, 'BOOLEAN', operation=op, object=t, solver=solver)
    try: m.material_mode = 'TRANSFER'
    except Exception: pass
    apply(o); bpy.data.objects.remove(t); return o
def heal(o):
    """Thinning a mesh can leave a few edges shared by more than two faces: cut these spots out and close the holes."""
    for k in range(6):
        bm = bmesh.new(); bm.from_mesh(o.data); bad = {f for e in bm.edges if len(e.link_faces) != 2 for v in e.verts for f in v.link_faces} | {f for v in bm.verts if not v.is_manifold for f in v.link_faces}
        if not bad: bm.free(); return o
        bmesh.ops.delete(bm, geom=list(bad), context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o
def closed(o):
    bm = bmesh.new(); bm.from_mesh(o.data); r = all(len(e.link_faces) == 2 for e in bm.edges); bm.free(); return r
def bcut(o, tools, op='DIFFERENCE'):
    """Boolean with many tools: the tools are fused as far as that gives a closed solid, then the big mesh is cut with few cuts."""
    weld(apply(o)); tools = [weld(apply(t)) for t in (tools if isinstance(tools, (list, tuple)) else [tools])]; sets = []
    for q in tools:
        if op != 'INTERSECT' and sets and closed(q):
            for i, t in enumerate(sets):
                k = copy(t, 'try'); r = _bool(k, copy(q, 'tool'), 'UNION')
                if closed(r) and len(r.data.polygons) > 0 and volume(r) > max(volume(t), volume(q)) * .999: bpy.data.objects.remove(t); bpy.data.objects.remove(q); sets[i] = r; break
                bpy.data.objects.remove(r)
            else: sets.append(q)
        else: sets.append(q)
    for t in sets:
        if not closed(o): heal(o)
        n = o.name; ok = closed(o) and closed(t); v = volume(o); vt = volume(t); tn = t.name; _bool(o, t, op, 'MANIFOLD' if ok else 'EXACT')
        if not ok: print('   exact solver for', n, 'tool', tn, len(sets), f'{v * 1e6:.1f} - {vt * 1e6:.1f} = {volume(o) * 1e6:.1f} cm3')
        if op == 'DIFFERENCE' and volume(o) >= v: print('   CUT WITHOUT EFFECT', n)
    return o
def weld(o):
    if not closed(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o
def volume(o): bm = bmesh.new(); bm.from_mesh(o.data); v = bm.calc_volume(); bm.free(); return v
def slot(x, y, L, W, z0, z1):                                                # upright cutter with a stadium section; z from the crank centre
    a = (L - W) / 2; pts = [(W / 2 * math.cos(t), (a if math.sin(t) >= 0 else -a) + W / 2 * math.sin(t)) for t in [TAU * k / 20 + 1e-3 for k in range(20)]]
    return loft([[w(x + p, y + q, z) for p, q in pts] for z in (z0, z1)], 'cast_iron')
def paint(o, rules):
    """Give faces another material where rule(centre, normal) holds. rules: [(material, function)], first that fits."""
    me = o.data; names = [m.name for m in me.materials]
    for m, _ in rules:
        if m not in names: me.materials.append(mat(m)); names.append(m)
    for p in me.polygons:
        for m, f in rules:
            if f(p.center - V((0, 0, ZC)), p.normal): p.material_index = names.index(m); break
    return o
def ring_sector(c, r0, r1, wid, a0, a1, material, seg=24, bevel=.0003, name='arc'):
    """Part ring about the y axis through c; angles in degrees, 0 = +x, 90 = up."""
    b = bevel; pr = [(-wid / 2 + b, r0), (wid / 2 - b, r0), (wid / 2, r0 + b), (wid / 2, r1 - b), (wid / 2 - b, r1), (-wid / 2 + b, r1), (-wid / 2, r1 - b), (-wid / 2, r0 + b)]; S = []
    for k in range(seg + 1): t = math.radians(a0 + (a1 - a0) * k / seg); S.append([V((c[0] + math.cos(t) * r, c[1] + d, c[2] + math.sin(t) * r)) for d, r in pr])
    return loft(S, material, name)
def cbox(lo, hi, material='cast_iron', bevel=0):                             # box by corners, z from the crank centre
    return box([(a + b) / 2 + (ZC if i == 2 else 0) for i, (a, b) in enumerate(zip(lo, hi))], [b - a for a, b in zip(lo, hi)], material, bevel)
def group(f):
    if not ONLY or f.__name__ in ONLY:
        t = time.time()
        try: f()
        except Exception:
            if not ONLY: raise
            import traceback; traceback.print_exc()
        print(f'  built {f.__name__}, {len(PARTS)} parts, {time.time() - t:.0f} s', flush=True)
    return f

M = UM = MM = lambda y: y                                                       # y as written -> y as built, and back
RIGID = False                                                              # pieces of one cylinder: not closed up in themselves
if B6:                                                                     # shorter: cylinder 1 stays, everything behind it moves up to 21 mm forward; sizes of bores, bolts, bearings stay
    MM = lambda y: close_up(y - .075) + .075; M = lambda y: y if RIGID else MM(y); UM = lambda y: y if RIGID else open_up(y - .075) + .075
    EYN = EY + SHORT; ENGINE_MOUNT_L, ENGINE_MOUNT_R = [(x, UM(y + EY - EYN), z) for x, y, z in (ENGINE_MOUNT_L, ENGINE_MOUNT_R)]          # the rubber mounts keep their place on the subframe
    _p = lambda q: V((q[0], M(q[1]), q[2]))
    def _wrap(f, *k):
        def g(*a, **kw): a = list(a); a[:len(k)] = [m(v) if m else v for m, v in zip(k, a)]; return f(*a, **kw)
        return g
    _ps = lambda q: [_p(v) for v in q]; _t = lambda q: tuple(_p(q))
    cyl = _wrap(cyl, _p, _p); ring = _wrap(ring, _p); tube = _wrap(tube, _ps); spring = _wrap(spring, _p, _p); bolt = _wrap(bolt, _p); nut = _wrap(nut, _p); gear = _wrap(gear, _p); text = _wrap(text, None, _p)
    loft = _wrap(loft, lambda S: [_ps(q) for q in S]); sheet = _wrap(sheet, lambda S: [_ps(q) for q in S]); s_cyl = _wrap(s_cyl, _t, _t); s_cap = _wrap(s_cap, _t, _t); s_box = _wrap(s_box, _t, _t)
    def lathe(pr, at, axis, *a, _f=lathe, **k):
        if abs(axis[1]) == 1: pr = [((M(at[1] + d * axis[1]) - M(at[1])) * axis[1], q) for d, q in pr]
        return _f(pr, _p(at), axis, *a, **k)
    def box(c, size, *a, _f=box, **k):
        if k.get('rot') is not None: return _f(_p(c), size, *a, **k)
        y0, y1 = M(c[1] - size[1] / 2), M(c[1] + size[1] / 2); return _f((c[0], (y0 + y1) / 2, c[2]), (size[0], y1 - y0, size[2]), *a, **k)
    def plate(ol, th, at=(0, 0, 0), u=(1, 0, 0), v=(0, 0, 1), holes=(), *a, _f=plate, **k):
        if abs(u[1]) == 1 or abs(v[1]) == 1:
            i = 0 if abs(u[1]) == 1 else 1; e = (u, v)[i][1]; y = at[1]; m = lambda q: tuple((M(y + c * e) - M(y)) * e if n == i else c for n, c in enumerate(q)); ol = [m(q) for q in ol]; holes = [m(h) if isinstance(h[0], (int, float)) else [m(q) for q in h] for h in holes]
        return _f(ol, th, _p(at), u, v, holes, *a, **k)
    def s_poly(pts, axis, a0, a1, rd=0, _f=s_poly):
        return _f(pts, axis, M(a0), M(a1), rd) if axis == 1 else _f([(q[0], M(q[1])) if axis == 2 else (M(q[0]), q[1]) for q in pts], axis, a0, a1, rd)
    class Cast(Cast):
        def __init__(s, lo, hi, h=.00125): super().__init__((lo[0], M(lo[1]), lo[2]), (hi[0], M(hi[1]), hi[2]), h)
    def paint(o, rules, _f=paint): return _f(o, [(m, (lambda f: lambda q, n: f(V((q.x, UM(q.y), q.z)), n))(f)) for m, f in rules])

REAR_COVER_BOLTS = [(-.040, .058), (.040, .058), (-.0685, .022), (.0685, .022)]                    # x, z from the crank centre
# pan bolts: seven a side into the block, two into the oil pump, two into the rear cover
PAN_BOLT_Y = [.036, .096, .156, .216, .276, .336, .392]; RAIL = -.015
PLUGS = [(s, y) for s in (-1, 1) for y in (.072, .163, .254, .345)]            # core plugs in the sides

@group
def block():
    c = Cast((-.186, .016, -.022), (.186, .427, .228))
    # outer skin
    c.add(s_poly([(-.054, .23), (.054, .23), (.054, .098), (.062, .078), (.087, .052), (.089, .030), (.089, -.02), (-.089, -.02), (-.089, .030), (-.088, .056), (-.080, .080), (-.062, .100), (-.054, .118)], 1, .0165, .410, .002))
    for y in CYL_Y: c.add(s_cyl((0, y, .08), (0, y, .215), .0592), .006)                       # the barrels show through the wall
    c.add(s_poly([(x, y) for x, y in DECK_OUTLINE], 2, .2045, .23, .0015), .010)                # deck flange
    c.add(s_box((-.100, .0165, RAIL - .006), (.100, .412, -.004), .002), .003)                 # pan rail
    c.add(s_box((-.096, .0165, .038), (.095, .400, .046), .003), .006)                          # upper belt of the skirt
    for s in (-1, 1):
        for y in PAN_BOLT_Y: c.add(s_cyl((s * .0905, y, -.02), (s * .0905, y, .040), .0088), .004)          # columns round the pan bolts
        for y in MAIN_Y[1:4]: c.add(s_poly([(s * .058, .20), (s * .0665, .19), (s * .0665, .10), (s * .092, .055), (s * .092, .03), (s * .06, .03)], 1, y - .003, y + .003, .001), .006)     # ribs in line with the main webs
        c.add(s_box((s * .070 - .010, .0165, .085), (s * .070 + .010, .031, .2215), .002), .008)  # front flange for pump bodies
        c.add(s_cap((s * .060, .045, .115), (s * .060, .110, .115), .0055), .008)
    for s, y in PLUGS: c.add(s_cyl((s * .035, y, .150), (s * .0655, y, .150), .0225, .003), .008)
    # intake side: oil galleries, drains, riser, filter seat, bosses
    c.add(s_cap((-.076, .02, .066), (-.076, .405, .066), .0135), .010); c.add(s_cap((-.074, .02, .086), (-.074, .165, .098), .0115), .008)
    c.add(s_cap((-.070, .3035, .215), (-.070, .3035, .075), .0145, .012), .010); c.add(s_cap((-.069, .3865, .215), (-.069, .3865, .07), .0125), .010); c.add(s_cap((-.0615, .2175, .215), (-.074, .2175, .07), .0085), .008)
    fx, fy, fz = OIL_FILTER; fz -= ZC
    c.add(s_cyl((-.050, fy, fz), (fx - .002, fy, fz), .0345, .002, .0335), .010)
    c.add(s_cyl((-.060, OSY, .116), (-.092, OSY, .116), .0135, .001), .006)                    # oil pressure switch boss
    LB = ((.047, .178), (.103, .186), (.200, .172), (.130, .135)); RB = ((.040, .110), (.098, .108), (.150, .060), (.052, .055), (.390, .125))
    for y, z in LB: c.add(s_cyl((-.045, y, z), (-.080, y, z), .0092, .001), .006)               # alternator strap, manifold bracket
    for y, z in RB: c.add(s_cyl((.045, y, z), (.082 if z < .1 else .074, y, z), .0092, .001), .006)   # exhaust side bosses
    AB = [] if B6 else [(.046, .388), (.046, .346), (.100, .352)] + ([(.100, .386)] if YR >= 2001 else [])          # seats of the compressor's bracket, faces at x .1035
    for y, z in AB: c.add(s_cyl((.075, y, z - ZC), (.1035, y, z - ZC), .0115, .001), .005)
    c.add(s_cap((.0615, .0395, .215), (.0635, .0395, .06), .011), .010); c.add(s_cap((.058, .3865, .215), (.062, .3865, .06), .010), .010)
    for s in (-1, 1):
        for y, z in ENGINE_MOUNT_BOLTS: c.add(s_cyl((s * .07, y, z - ZC), (s * .1015, y, z - ZC), .0118, .001), .006)
    # rear: bell housing flange, feet, gussets
    (lx, lz), (rx, rz) = xz(BELL_BOLTS_BLOCK[3]), xz(BELL_BOLTS_BLOCK[4]); (ulx, ulz), (urx, urz) = xz(BELL_BOLTS_BLOCK[0]), xz(BELL_BOLTS_BLOCK[1])
    c.add(s_poly([(.058, .100), (.078, .078), (.135, .026), (lx, lz + .0155), (lx + .0145, lz), (lx, lz - .0145), (.120, -.0205), (.06, -.0205)], 1, .4085, .426, .001), .004)
    c.add(s_poly([(-.058, .100), (-.06, -.0205), (-.120, -.0205), (rx, rz - .0145), (rx - .0145, rz), (rx, rz + .0155), (-.135, .026), (-.082, .078)], 1, .4085, .426, .001), .004)
    for s, x, z in ((1, lx, lz), (-1, rx, rz)):
        c.add(s_cyl((x, .396, z), (x, .426, z), .0145, .001), .003)
        for z0, z1 in ((-.0195, -.0150), (.018, .0225)): c.add(s_poly([(s * .080, .300), (s * .080, .412), (x, .412), (x, .398)], 2, z0, z1, .001), .006)
        c.add(s_poly([(s * .080, .330), (s * .080, .412), (s * .118, .412), (s * .118, .400)], 2, .046, .0505, .001), .006)
        c.add(s_box((min(s * .055, s * .076), .395, .06), (max(s * .055, s * .076), .426, .175), .002), .006)
    for x, z in ((ulx, ulz), (urx, urz)): c.add(s_cyl((x, .392, z), (x, .426, z), .013, .001), .006)
    c.add(s_box((-.095, .402, .150), (-.055, .426, .176), .002), .005)
    c.add(s_cyl((0, .38, .131), (0, .4125, .131), .026, .002), .005)
    # hollow: water jacket round the barrels
    J = Cast((-.186, .016, -.022), (.186, .427, .228))
    for y in CYL_Y: J.add(s_cyl((0, y, .098), (0, y, .2095), .0543, .004), .003)
    for s, y in PLUGS: J.add(s_cyl((s * .040, y, .150), (s * .0615, y, .150), .0185, .002), .004)
    WALL = .0452 if B6 else .0474                                               # outside of the barrels
    for y in CYL_Y: J.sub(s_cyl((0, y, .05), (0, y, .23), WALL), .001)
    J.sub(s_box((-.1, 0, .05), (.1, .0262, .24)), .001)
    for x, y in HEAD_BOLTS: J.sub(s_cyl((x, y, .05), (x, y, .23), .0098), .003)
    wx, wz, wr = WATER_CAVITY; J.add(s_cyl((wx, .010, wz - ZC), (wx, .0285, wz - ZC), wr, .001), .002); J.sub(s_cyl((0, CYL_Y[0], .05), (0, CYL_Y[0], .23), WALL), 0)
    c.D = np.maximum(c.D, -J.D)
    # crankcase: four bays between the main webs, open below
    prof = [(-.0835, -.05), (.0835, -.05), (.0835, .028), (.079, .044), (.054, .074), (.040, .088), (-.040, .088), (-.054, .074), (-.0665, .052), (-.0835, .036)]
    for y in CYL_Y: c.sub(s_poly(prof, 1, y - .0352, y + .0352, .006), .002)
    for y in CYL_Y: c.sub(s_cyl((0, y, .06), (0, y, .10), .0405), .001)
    for x, y in JET: c.add(s_cyl((x, y, .036), (x, y, .062), .0085), .004)
    # drains from the head slant into the bays; the rest is drilled below
    for a, b, d in (((-.070, .3035, .235), (-.070, .3035, .075), (-.070, .327, .034)), ((-.069, .3865, .235), (-.069, .3865, .070), (-.070, .368, .030)), ((.0615, .0395, .235), (.063, .0395, .075), (.068, .055, .034)), ((.058, .3865, .235), (.060, .3865, .080), (.066, .368, .034))):
        c.sub(s_cap(a, b, .0065), .001); c.sub(s_cap(b, d, .0065), .001)
    for s in (-1, 1): c.sub(s_poly([(s * .092, .000), (s * .092, .040), (s * .112, .030), (s * .138, .010), (s * .138, .000)], 1, .4195, .44, .002), .002)     # pockets in the rear flange
    o = c.mesh('block', 'black_paint', 42000)
    # machining
    B = lambda x0, x1, y0, y1, z0, z1: cbox((x0, y0, z0), (x1, y1, z1))
    T = [B(-.3, .3, -.1, .7, .2215, .4), B(-.3, .3, -.1, .7, -.2, RAIL), B(-.3, .3, -.1, FRONT_Y, -.3, .4), B(-.3, .3, END_PLATE_Y[0], .6, -.3, .4), B(-.053, .053, REAR_Y, .6, -.3, .1002), B(-.0507, .0507, -.1, .7, -.2, 0)]
    T += [cyl(w(0, 0, 0), w(0, .6, 0), .02698, 'steel', 64), cyl(w(0, REAR_Y, 0), w(0, .6, 0), .0615, 'steel', 64)]
    T += [cyl(w(0, y, .05), w(0, y, .3), BORE / 2, 'steel', 96) for y in CYL_Y] + [lathe([(0, 0), (0, BORE / 2 - .0001), (.0008, BORE / 2 + .0006), (.01, BORE / 2 + .0006), (.01, 0)], w(0, y, .2208), (0, 0, 1), 96) for y in CYL_Y]
    T += [cyl(w(x, y, .2215 - HEAD_BOLT_DEPTH - .02), w(x, y, .225), HEAD_BOLT_D / 2, 'steel', 16) for x, y in HEAD_BOLTS] + [cyl(w(x, y, .2155), w(x, y, .225), DOWEL_D[0] / 2, 'steel', 24) for x, y in DOWELS]
    T += [slot(x, y, L, W, .200, .225) for x, y, L, W in WATER[:-2]] + [cyl(w(x, y, .200), w(x, y, .23), W / 2, 'cast_iron', 12) for x, y, L, W in WATER[-2:]] + [slot(x, y, L, W, .195, .225) for x, y, L, W in DRAINS]
    ox, oy, od = OIL_FEED; T += [cyl(w(ox, oy, .23), w(-.0755, oy, .064), .0030, 'steel', 12), cyl(w(ox, oy, .2165), w(ox, oy, .23), .0052, 'steel', 20)]
    T += [cyl(w(-.076, .0, .066), w(-.076, .404, .066), .0058, 'steel', 16), cyl(w(-.074, .0, .084), w(-.074, fy, fz + .020), .0058, 'steel', 16)] + [cyl(w(-.079, y, .068), w(-.008, y, .018), .0032, 'steel', 12) for y in MAIN_Y]
    T += [cyl(w(fx - .01, fy, fz), w(-.074, fy, fz), .0095, 'steel', 24), cyl(w(-.076, fy, fz + .003), w(-.076, fy, .066), .0055, 'steel', 12), lathe([(0, .0150), (0, .0235), (.0175, .0235), (.0175, .0150)] if B6 else [(0, .0235), (0, .0295), (.012, .0295), (.012, .0235)], w(fx + (.0115 if B6 else .006), fy, fz), (-1, 0, 0), 40, closed=True)]
    T += [cyl(w(x, y, .025), w(x, y, .0585), .0042, 'steel', 14) for x, y in JET] + [cyl(w(x, y, .056), w(-.076, y, .066), .0028, 'steel', 10) for x, y in JET]
    T += [cyl(w(.0960, .345, -.0315), w(.1172, .345, -.0113), .0062, 'black_paint', 16), cyl(w(.1160, .345, -.0125), w(.1240, .356, .0230), .0062, 'black_paint', 16)]          # room for the dipstick tube
    T += [cyl(w(-.10, OSY, .116), w(-.076, OSY, .116), .0048, 'steel', 14), cyl(w(-.077, OSY, .116), w(-.076, .212, .066), .003, 'steel', 10)]
    T += [cyl(w(s * .040, y, -.01), w(s * .040, y, .056), .0044, 'steel', 14) for s in (-1, 1) for y in MAIN_Y] + [cyl(w(s * .0905, y, -.03), w(s * .0905, y, .012), .0036, 'steel', 12) for s in (-1, 1) for y in PAN_BOLT_Y]
    T += [cyl(w(s * .050, y, .150), w(s * .08, y, .150), .0158, 'steel', 32) for s, y in PLUGS] + [cyl(w(0, .398, .131), w(0, .43, .131), .0172, 'steel', 32)]
    T += [cyl(V((x, .01, z)), V((x, .045, z)), .0036, 'steel', 12) for x, z in OIL_PUMP_BOLTS[:4] + OIL_PUMP_BOLTS[5:]] + [cyl(V((x, .01, z)), V((x, .036, z)), .0036, 'steel', 12) for x, z in WATER_PUMP_BOLTS]
    T += [cyl(V((x, .385, z)), V((x, .44, z)), .0052, 'steel', 16) for x, z in (BELL_BOLTS_BLOCK[0], BELL_BOLTS_BLOCK[1], BELL_BOLTS_BLOCK[3], BELL_BOLTS_BLOCK[4])] + [cyl(V((x, .412, z)), V((x, .44, z)), BELL_DOWEL_D / 2, 'steel', 20) for x, z in BELL_DOWELS]
    T += [cyl(V((s * .078, y, z)), V((s * .11, y, z)), .0044, 'steel', 12) for s in (-1, 1) for y, z in ENGINE_MOUNT_BOLTS]
    T += [cyl(w(-.060, y, z), w(-.09, y, z), .0036, 'steel', 12) for y, z in LB] + [cyl(w(.062, y, z), w(.09, y, z), .0036, 'steel', 12) for y, z in RB]
    T += [cyl(V((.0865, y, z)), V((.12, y, z)), .0044, 'steel', 12) for y, z in AB]
    T += [cyl(w(x, REAR_Y - .015, z), w(x, .43, z), .0030, 'steel', 12) for x, z in REAR_COVER_BOLTS]
    T += [B(.0255, .0285, y - .0085, y - .0035, -.001, .0045) for y in MAIN_Y]                  # slots for the tangs of the main shells
    bcut(o, T)
    rim = lambda p, n: abs(p.z - .2215) < 3e-4 or abs(p.y - FRONT_Y) < 3e-4 or abs(p.y - END_PLATE_Y[0]) < 3e-4 or (abs(p.y - REAR_Y) < 3e-4 and math.hypot(p.x, p.z) < .075) or abs(p.z - RAIL) < 3e-4 or p.x < -.0915 and abs(n.x) > .98 and math.hypot(p.y - fy, p.z - fz) < .036
    bore = lambda p, n: p.z > .065 and any(abs(math.hypot(p.x, M(p.y) - M(y)) - BORE / 2) < 8e-4 for y in CYL_Y)
    inside = lambda p, n: (p.x * n.x < .012 and abs(p.x) < .0838 and -.02 < p.z < .0895 and any(abs(p.y - y) < .0357 for y in CYL_Y)) or (p.z > .09 and any(math.hypot(p.x, M(p.y) - M(y)) < .0552 for y in CYL_Y)) or (abs(p.x) < .0515 and p.z < .03)
    paint(o, [('steel', rim), ('steel_polished', bore), ('cast_iron', inside)])
    part('bk_block', o, text('B6' if B6 else 'BP', w(.0608, .300, .186), .013, (0, 1, 0), (0, 0, 1), .0012, 'black_paint'), smooth=40)
    part('bk_core_plugs', *[lathe([(.0, .0), (.0, .0132), (.0012, .0146), (.0085, .0159), (.0085, .0149), (.0022, .0135), (.0012, 0)], w(s * .0575, y, .150), (s, 0, 0), 32, 'zinc_yellow') for s, y in PLUGS], lathe([(0, 0), (0, .0146), (.0012, .016), (.0085, .0173), (.0085, .0163), (.0022, .0149), (.0012, 0)], w(0, .402, .131), (0, 1, 0), 32, 'zinc_yellow'))
    part('bk_gallery_plugs', *[lathe([(0, 0), (0, .0056), (.008, .0058), (.008, .0034), (.004, .0034), (.004, 0)], p, a, 16, 'steel_dark') for p, a in ((w(-.076, .029, .066), (0, -1, 0)), (w(-.076, .3955, .066), (0, 1, 0)))])
    part('bk_dowels', *[ring((x, y, DECK_Z + (DOWEL_UP - .006) / 2), (0, 0, 1), DOWEL_D[0] / 2, DOWEL_D[1] / 2, DOWEL_UP + .006, 'steel', 32) for x, y in DOWELS])
    part('bk_oil_orifice', lathe([(0, .0011), (0, .0048), (.0005, .0052), (.0052, .0052), (.0052, .0036), (.0038, .0030), (.0030, .0011)], w(ox, oy, .2164), (0, 0, 1), 24, 'brass', closed=True))

CAP = [(-.0505, 0), (-.0505, -.0255), (-.0475, -.0275), (-.0315, -.0275), (-.0270, -.0340), (-.0190, -.0420), (.0190, -.0420), (.0270, -.0340), (.0315, -.0275), (.0475, -.0275), (.0505, -.0255), (.0505, 0)]

@group
def mains():
    for i, y in enumerate(MAIN_Y):
        n = i + 1; o = plate(CAP, .0188, w(0, y, 0), (1, 0, 0), (0, 0, 1), material='cast_iron', bevel=.0010)
        bcut(o, [cyl(w(0, y - .05, 0), w(0, y + .05, 0), .02698, 'steel', 64)] + [cyl(w(s * .040, y, -.05), w(s * .040, y, .01), .0054, 'steel', 16) for s in (-1, 1)] + [cbox((.0255, y + .0035, -.0045), (.0285, y + .0085, .001), 'steel')])
        paint(o, [('steel', lambda p, m: p.z > -3e-4 or math.hypot(p.x, p.z) < .0272 or (abs(p.z + .0275) < 4e-4 and abs(m.z) > .9))])
        part(f'bk_main_cap_{n}', o, text(str(n), w(.007, y, -.0419), .009, (1, 0, 0), (0, -1, 0), .0014, 'cast_iron'), plate([(0, -.006), (.005, 0), (.002, 0), (.002, .006), (-.002, .006), (-.002, 0), (-.005, 0)], .0014, w(-.007, y, -.0419), (1, 0, 0), (0, 1, 0), material='cast_iron', bevel=.0002))
        if i: same(f'bk_main_bolts_{n}', 'bk_main_bolts_1', Matrix.Translation((0, MM(y) - MM(MAIN_Y[0]), 0)))
        else: part('bk_main_bolts_1', *[bolt(w(s * .040, y, -.0275), (0, 0, -1), .010, .070, 'steel_dark') for s in (-1, 1)])
        if i == 0:
            c = (0, y, ZC); lo = ring_sector(c, .02500, .02695, .0184, 180, 360, 'steel_polished', 40); part('bk_main_shell_lo_1', lo, cbox((.0262, y + .0040, -.0045), (.0280, y + .0080, -.0002), 'steel', .0003))
            up = ring_sector(c, .02500, .02695, .0184, 0, 180, 'steel_polished', 40)
            bcut(up, [ring_sector(c, .0240, .0257, .0040, -5, 185, 'copper', 40, .0001), cyl(w(-.008, y, .015), w(-.022, y, .040), .0024, 'steel', 14)]); part('bk_main_shell_up_1', up, cbox((.0262, y - .0080, .0002), (.0280, y - .0040, .0040), 'steel', .0003))
        else:
            for k in ('lo', 'up'): same(f'bk_main_shell_{k}_{n}', f'bk_main_shell_{k}_1', Matrix.Translation((0, MM(y) - MM(MAIN_Y[0]), 0)))
    y = MAIN_Y[3]                                                              # thrust half rings, both sides of web 4, in the block only
    for k, s in ((1, -1), (2, 1)):
        o = ring_sector((0, y + s * .01125, ZC), .0262, .0345, .0025, 2, 178, 'steel_polished', 40, .0003)
        bcut(o, [box(w(.0305 * math.cos(math.radians(a)), y + s * .0125, .0305 * math.sin(math.radians(a))), (.012, .0014, .003), 'copper', .0004, rot=Matrix.Rotation(-math.radians(a), 3, 'Y')) for a in (50, 130)])
        part(f'bk_thrust_{k}', o)

def web_pair(y, u):
    """The two webs of one throw with counterweights; forged skin, u = +1 pin up."""
    c = Cast((-.066, y - .037, -.066), (.066, y + .037, .078), .0009)
    fan = [(.0620 * math.sin(math.radians(a)), -.0620 * math.cos(math.radians(a))) for a in range(-64, 65, 8)]
    for s in (-1, 1):
        a, b = sorted((y + s * .0125, y + s * .0328))
        c.add(s_poly(fan + [(.0400, .004), (.0325, .030), (-.0325, .030), (-.0400, .004)], 1, a, b, .0028), .003)
        c.add(s_cyl((0, a, HS), (0, b, HS), .0305, .0028), .010)
        m = y + s * .0328; c.sub(s_cyl((0, m - .004, .0640), (0, m + .004, .0640), .0150, .001), .006)                  # web lightened beside the main journal, outside of the pin
    t = np.abs((np.array([UM(q) for q in c.ax[1]], np.float32) if B6 else c.ax[1]) - y)[None, :, None]; c.D = np.maximum(c.D, np.maximum(.0125 - t, t - .0328)).astype(np.float32)          # the blends must not thicken the webs
    if u < 0: c.D = c.D[:, :, ::-1].copy(); c.lo[2] = -(c.lo[2] + (c.n[2] - 1) * c.h)
    return c.mesh('web', 'cast_iron', 4500)

@group
def crank():
    # turned core: nose, main journals with fillets, seal flange
    P = [lathe([*([(-.0230, 0), (-.0230, .0100), (-.0220, .0110), (-.0180, .0110), (-.0175, .0143)] if THIN else [(-.0275, 0), (-.0275, .0133), (-.0265, .0143)]), (-.0045, .0143), (-.0040, .0156), (-.0035, .0160), (.0045, .0160), (.0050, .0178), (.0055, .0181), (.0196, .0181), (.0201, .0190), (.0203, .0250), (.0220, .0250), (.0220, 0)], w(0, 0, 0), (0, 1, 0), 64, 'steel_polished')]
    for i, y in enumerate(MAIN_Y):
        a, b = (y - .0125 if i else .0206), (y + .0125 if i < 4 else REAR_Y + .001)
        P.append(lathe([(a - y - (.004 if i else 0), 0), (a - y - (.004 if i else 0), .0300 if i else .0250), (a - y, .0300 if i else .0250), (a - y + .0003, .0275 if i else .0250), (a - y + .0012, .0256 if i else .02497), (a - y + .0030, MAIN_R), (b - y - .0030, MAIN_R), (b - y - .0012, .0256), (b - y - .0003, .0275), (b - y, .0300), (b - y + .004, .0300), (b - y + .004, 0)], w(0, y, 0), (0, 1, 0), 72, 'steel_polished'))
    P.append(lathe([(0, 0), (0, .0385), (.001, .0395), (.0020, .0398), (.0150, .0398), (.0160, .0390), (.0160, 0)], w(0, REAR_Y, 0), (0, 1, 0), 96, 'steel_polished'))
    for y, u in zip(CYL_Y, UP):
        P.append(web_pair(y, u))
        P.append(lathe([(-.0165, 0), (-.0165, .0270), (-.0125, .0270), (-.0122, .0246), (-.0112, .0230), (-.0095, PIN_R), (.0095, PIN_R), (.0112, .0230), (.0122, .0246), (.0125, .0270), (.0165, .0270), (.0165, 0)], w(0, y, u * STROKE / 2), (0, 1, 0), 72, 'steel_polished'))
    o = bcut(P[0], P[1:], 'UNION')
    T = [cyl(w(0, .400, 0), w(0, .5, 0), .0105, 'steel', 32), cyl(w(0, .4185, 0), w(0, .5, 0), .0170, 'steel', 40)]
    T += [cyl(w(FLYWHEEL_BOLT_R * math.sin(TAU * k / 6), CRANK_FLANGE_Y - .022, FLYWHEEL_BOLT_R * math.cos(TAU * k / 6)), w(FLYWHEEL_BOLT_R * math.sin(TAU * k / 6), .5, FLYWHEEL_BOLT_R * math.cos(TAU * k / 6)), .0045, 'steel_dark', 16) for k in range(6)]
    T += [cyl(w(0, -.05, 0), w(0, .012, 0), .0068, 'steel_dark', 20)]                                                   # thread of the pulley bolt
    T += [cbox((-.0025, -.05, .0112), (.0025, -.0050, .02), 'steel')]                                                   # keyway, up at A = 0
    T += [cbox((s * .0275 - .01, .0052, -.02), (s * .0275 + .01, .0166, .02), 'steel') for s in (-1, 1)]                # flats that drive the oil pump
    for i, (y, u) in enumerate(zip(CYL_Y, UP)):                                                                        # oil: main journal -> pin, slanting through the web, and across the main
        m = MAIN_Y[[0, 1, 3, 4][i]]; a, b = w(0, m, 0), w(0, y, u * HS); d = (b - a).normalized(); T.append(cyl(a - d * .012, b + d * .026, .0025, 'steel_dark', 12)); T.append(cyl(w(-.03, m, 0), w(.03, m, 0), .0025, 'steel_dark', 12))
        for s, q in ((-1, ((0, .016), (.4, .010), (-.4, .010))), (1, ((0, .012), (.45, .012)))):                        # balance drillings in the counterweights
            for a, e in q: r = lambda f: w(math.sin(a) * f, y + s * .0228, -u * math.cos(a) * f); T.append(cyl(r(.062 - e), r(.066), .0055, 'steel', 16))
    bcut(o, T)
    part('bk_crank', o)
    part('bk_crank_key', box(w(0, -.0165, .0149), (.0049, .0190, .0068), 'steel', .0006))
    y0, y1, r = PILOT_BEARING; m = (y0 + y1) / 2; h = (y1 - y0) / 2
    part('bk_pilot_bearing', lathe([(-h, .0149), (-h, r - .0004), (.0004 - h, r), (h - .0004, r), (h, r - .0004), (h, .0149), (.003, .0141), (0, .0147), (-.003, .0141)], w(0, m, 0), (0, 1, 0), 48, 'steel_polished', closed=True), lathe([(-h, .0080), (-h, .0098), (-.003, .0106), (0, .0100), (.003, .0106), (h, .0098), (h, .0080), (h - .0005, .0075), (.0005 - h, .0075)], w(0, m, 0), (0, 1, 0), 48, 'steel_polished', closed=True), ring(w(0, m + h - .0008, 0), (0, 1, 0), .0149, .0099, .0008, 'rubber', 40, .0002), ring(w(0, m - h + .0008, 0), (0, 1, 0), .0149, .0099, .0008, 'rubber', 40, .0002),
         *[lathe([(-.0022, 0), (-.0019, .0011), (-.0011, .0019), (0, .0022), (.0011, .0019), (.0019, .0011), (.0022, 0)], w(.0124 * math.cos(TAU * k / 9), m, .0124 * math.sin(TAU * k / 9)), (0, 1, 0), 10, 'steel_polished') for k in range(9)])

RIGID = True; BIG_R = .02402; BOLT_RX = .0288
@group
def rods():
    y = CYL_Y[0]; z0 = HS; L = ROD_L                                                                                # here z counts from the crank pin
    c = Cast((-.042, y - .013, -.042), (.042, y + .013, L + .021), .0007)
    c.add(s_cyl((0, y - .0108, 0), (0, y + .0108, 0), .0335, .001), 0)
    for s in (-1, 1): c.add(s_poly([(s * .0195, -.024), (s * .0345, -.022), (s * .0350, -.010), (s * .0350, .012), (s * .0320, .019), (s * .016, .030), (s * .010, .0)], 1, y - .0100, y + .0100, .0015), .004)
    c.add(s_poly([(-.0225, .016), (-.0125, .036), (-.0098, .060), (-.0085, .105), (-.0100, L), (.0100, L), (.0085, .105), (.0098, .060), (.0125, .036), (.0225, .016)], 1, y - .0072, y + .0072, .0015), .007)
    c.add(s_cyl((0, y - .0106, L), (0, y + .0106, L), .0148, .0012), .005); c.add(s_cap((0, y, L + .010), (0, y, L + .0135), .0060), .004)
    c.add(s_poly([(-.013, -.0355), (.013, -.0355), (.017, -.026), (-.017, -.026)], 1, y - .0050, y + .0050, .0015), .004)   # rib of the cap
    for a, b in ((y - .02, y - .0026), (y + .0026, y + .02)): c.sub(s_poly([(-.0082, .043), (-.0064, .062), (-.0053, .110), (.0053, .110), (.0064, .062), (.0082, .043), (.0, .0375)], 1, a, b, .001), .003)
    o = c.mesh('rod', 'cast_iron', 6000, ZC + z0); q = lambda x, yy, z: w(x, yy, z0 + z)
    T = [cyl(q(0, y - .03, 0), q(0, y + .03, 0), BIG_R, 'steel', 72), cyl(q(0, y - .03, L), q(0, y + .03, L), .0114, 'steel', 48), cyl(q(0, y, L), q(0, y, L + .03), .0015, 'steel', 10)]
    T += [cbox((-.1, y + s * .0204 - .01, z0 - .036), (.1, y + s * .0204 + .01, z0 + .035), 'steel') for s in (-1, 1)] + [cyl(q(s * BOLT_RX, y, -.06), q(s * BOLT_RX, y, .0125), .0043, 'steel', 20) for s in (-1, 1)]
    T += [box(q(s * (BOLT_RX + .0035), y, .0215), (.0145, .0165, .0180), 'steel', 0) for s in (-1, 1)] + [box(q(s * (BOLT_RX + .0035), y, -.0318), (.0145, .03, .0180), 'steel', 0) for s in (-1, 1)] + [cyl(q(.0205, y + .004, .012), q(.040, y + .004, .024), .0010, 'steel', 8)]
    bcut(o, T); cap = copy(o, 'cap'); bcut(o, [cbox((-.1, y - .05, z0 - .1), (.1, y + .05, z0), 'steel')]); bcut(cap, [cbox((-.1, y - .05, z0), (.1, y + .05, z0 + .3), 'steel')])
    part('bk_rod_1', o); part('bk_rod_cap_1', cap)
    part('bk_rod_bush_1', lathe([(-.0105, .0100), (-.0105, .0112), (-.0100, .01142), (.0100, .01142), (.0105, .0112), (.0105, .0100)], q(0, y, L), (0, 1, 0), 48, 'brass', closed=True))
    B = []
    for s in (-1, 1): B += [cyl(q(s * BOLT_RX, y, -.0308), q(s * BOLT_RX, y, .0126), .0041, 'steel_dark', 20), box(q(s * (BOLT_RX + .0012), y, .0155), (.0098, .0125, .0060), 'steel_dark', .0010), nut(q(s * BOLT_RX, y, -.0229), (0, 0, -1), .0082, 'steel_dark')]
    part('bk_rod_bolts_1', *B)
    for k, a0 in (('up', 0), ('lo', 180)):
        h = ring_sector(q(0, y, 0), .02250, .02400, .0185, a0, a0 + 180, 'steel_polished', 36); s = 1 if k == 'up' else -1
        if s > 0: bcut(h, [cyl(q(.0205, y + .004, .010), q(.030, y + .004, .016), .0012, 'steel', 8)])
        part(f'bk_rod_shell_{k}_1', h, cbox((.0232, y - .006, z0 + min(0, s * .004)), (.0247, y - .002, z0 + max(0, s * .004)), 'steel', .0002))
    for i in range(1, 4):
        M = Matrix.Translation((0, MM(CYL_Y[i]) - MM(y), PIN_Z[i] - PIN_Z[0]))
        for k in ('rod', 'rod_cap', 'rod_bush', 'rod_bolts', 'rod_shell_up', 'rod_shell_lo'): same(f'bk_{k}_{i + 1}', f'bk_{k}_1', M)

@group
def pistons():
    y = CYL_Y[0]; z0 = HS + ROD_L; top = .2214 - z0; R = .03898 if B6 else .04148                                                      # z counts from the gudgeon pin; crown just under the deck
    c = Cast((-.045, y - .045, -.030), (.045, y + .045, top + .003), .0008)
    c.add(s_cyl((0, y, -.026), (0, y, top + .002), .0432 * K), 0)
    # hollow inside, slipper skirt: long on the thrust sides (x), cut away beside the pin
    c.sub(s_cyl((0, y, -.04), (0, y, top - .0205), .0350 * K, .006), .002); c.sub(s_box((-.030 * K, y - .030 * K, 0), (.030 * K, y + .030 * K, top - .0085), .010), .004)
    for s in (-1, 1): a, b = sorted((y + s * .0350 * K, y + s * .06)); c.sub(s_box((-.0275, a, -.04), (.0275, b, top - .0215), .006), .003)
    c.sub(s_box((-.0265, y - .05, -.04), (.0265, y + .05, -.0135), .004), .003)                                       # skirt shorter at the pin
    for s in (-1, 1):
        a, b = sorted((y + s * .0135, y + s * .0345 * K)); c.add(s_cyl((0, a, 0), (0, b, 0), .0158, .002), .004); c.add(s_box((-.0100, a, 0), (.0100, b, top - .012), .002), .004)      # pin bosses hang from the crown
        for x in (-.0125, .0125): c.add(s_poly([(x - .0018, y + s * .012), (x + .0018, y + s * .012), (x * 2.05 + .0018, y + s * .030 * K), (x * 2.05 - .0018, y + s * .030 * K)], 2, -.010, top - .012, .001), .003)
    o = c.mesh('piston', 'cast_alu', 4500, ZC + z0); q = lambda x, yy, z: w(x, yy, z0 + z); r = R - .00025
    G = [(top - .0062, .0015, .0038), (top - .0113, .0015, .0040), (top - .0172, .0040, .0036)]                       # grooves: upper edge height, width, depth
    pr = [(-.031, 0), (-.031, R - .0006), (top - .0205, R - .00002)]
    for zt, wd, dp in reversed(G): pr += [(zt - wd - 1e-5, r), (zt - wd, r - dp), (zt, r - dp), (zt + 1e-5, r)]
    pr += [(top - .0008, r - .00015), (top, r - .0009), (top, 0)]
    bcut(o, [lathe(pr, q(0, y, 0), (0, 0, 1), 96, 'mach_alu')], 'INTERSECT')
    T = [cyl(q(0, y - .06, 0), q(0, y + .06, 0), .01003, 'steel_polished', 48)] + [ring(q(0, y + s * .0326 * K, 0), (0, 1, 0), .01075, .009, .0014, 'mach_alu', 40, .0001) for s in (-1, 1)]
    for sx, tilt, rv in ((-1, 25, .0162 if B6 else .0172), (1, 25, .0139 if B6 else .0148)):                                                              # valve pockets: two inlet (right), two exhaust (left)
        for sy in (-1, 1): a = V((sx * math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt)))); p = q(sx * .0185, y + sy * (.0185 if sx < 0 else .0172), top - .0004); T.append(cyl(p - a * .0016, p + a * .02, rv, 'mach_alu', 48))
    T += [cyl(q(0, y, top - .0011), q(0, y, top + .01), .0125, 'mach_alu', 48)]                                         # shallow round dish in the middle
    T += [cyl(q(0, y, top - .0192), q(x * .05, y + .05 * v, top - .0192), .0011, 'mach_alu', 8) for x, v in ((1, .5), (1, -.5), (-1, .5), (-1, -.5))]        # oil return drillings of the oil ring groove
    bcut(o, T)
    part('bk_piston_1', o, text('F', q(0, y - .0335 * K, top + .0001), .006, (1, 0, 0), (0, 1, 0), .0003, 'mach_alu'))
    part('bk_pin_1', lathe([(-.0315 * K, .0060), (-.0315 * K, .0092), (-.0308 * K, .0099975), (.0308 * K, .0099975), (.0315 * K, .0092), (.0315 * K, .0060), (.0305 * K, .0056), (-.0305 * K, .0056)], q(0, y, 0), (0, 1, 0), 48, 'steel_polished', closed=True))
    part('bk_pin_clips_1', *[tube([q(math.cos(a) * .0100, y + s * .0326 * K, math.sin(a) * .0100) for a in [math.radians(110 + 320 * k / 28) for k in range(29)]] + [q(-.0030, y + s * .0326 * K, .0068)], .0006, 'spring_paint', 8) for s in (-1, 1)])
    def ringpiece(zt, wd, dp, gap, mt, ch=0):                                                                          # one ring with its gap (angle in degrees)
        z = zt - wd / 2; h = wd / 2 - .00003; ro, ri = BORE / 2 - .00002, BORE / 2 - dp + .0009; S = []
        for k in range(97): t = math.radians(gap + .5 + 359 * k / 96); e = V((math.cos(t), math.sin(t), 0)); S.append([q(0, y, z + dz) + e * rr for rr, dz in ((ro, -h + .0001), (ro, h - .0003), (ro - .0003, h), (ri + ch + 1e-5, h), (ri, h - ch), (ri, -h), (ro - .0001, -h))])
        return loft(S, mt)
    part('bk_ring_top_1', ringpiece(*G[0], 60, 'steel_polished', .0006)); part('bk_ring_second_1', ringpiece(*G[1], 120, 'steel_dark'))
    zt, wd, dp = G[2]; part('bk_ring_rails_1', ringpiece(zt - .0001, .00055, dp, 240, 'steel_polished'), ringpiece(zt - wd + .00065, .00055, dp, 300, 'steel_polished'))
    N = 36; S = []                                                                                                    # corrugated spacer between the rails
    for k in range(N * 4 + 1):
        t = math.radians(272 + 356 * k / (N * 4)); e = V((math.cos(t), math.sin(t), 0)); d = .0010 * (1 if k % 4 in (1, 2) else -1); S.append([q(0, y, zt - wd / 2 + d + dz) + e * rr for rr, dz in ((BORE / 2 - .0006, -.0002), (BORE / 2 - .0006, .0002), (BORE / 2 - .0028, .0002), (BORE / 2 - .0028, -.0002))])
    part('bk_ring_spacer_1', loft(S, 'steel'))
    for i in range(1, 4):
        M = Matrix.Translation((0, MM(CYL_Y[i]) - MM(y), PIN_Z[i] - PIN_Z[0]))
        for k in ('piston', 'pin', 'pin_clips', 'ring_top', 'ring_second', 'ring_rails', 'ring_spacer'): same(f'bk_{k}_{i + 1}', f'bk_{k}_1', M)

RIGID = False
@group
def jets():
    x, y = JET[0]; o = [bolt(w(x, y, .0275), (0, 0, -1), .008, .020, 'steel_dark'), cyl(w(x, y, .0278), w(x, y, .0358), .0072, 'steel_dark', 24, bevel=.0008), ring(w(x, y, .0362), (0, 0, 1), .0076, .0042, .0009, 'copper', 24, .0002), box(w(x + .008, y - .001, .032), (.008, .0055, .005), 'steel_dark', .001)]
    o.append(tube(fillet_path([w(x + .008, y - .001, .032), w(x + .0130, y - .0035, .0345), w(x + .0165, y - .0040, .0580)], .004), .0017, 'steel_dark', 12, wall=.0006)); part('bk_oil_jet_1', *o)
    for i in range(1, 4): same(f'bk_oil_jet_{i + 1}', 'bk_oil_jet_1', Matrix.Translation((0, MM(CYL_Y[i]) - MM(CYL_Y[0]), 0)))

def spring_ring(c, R, r): return tube([c + V((math.cos(TAU * k / 48) * R, 0, math.sin(TAU * k / 48) * R)) for k in range(48)], r, 'steel', 6, closed=True)
def s_web(p, q, r, t):
    """Triangular web of half thickness t through three points."""
    p, q, r = [np.array(v, float) for v in (p, q, r)]; n = np.cross(q - p, r - p); n = n / np.linalg.norm(n); E = [(a, np.cross(n, (b - a) / np.linalg.norm(b - a))) for a, b in ((p, q), (q, r), (r, p))]
    def f(X, Y, Z):
        d = np.abs((X - p[0]) * n[0] + (Y - p[1]) * n[1] + (Z - p[2]) * n[2]) - t
        for a, m in E: d = np.maximum(d, -((X - a[0]) * m[0] + (Y - a[1]) * m[1] + (Z - a[2]) * m[2]))
        return d
    return (f, *_ext([p, q, r], t))
def mirror_keep(o): m = mirror(o, o.name + 'm'); bpy.data.objects.remove(o); return m
def s_slab(c0, u, v, a, b, t):
    n = np.cross(u, v)
    def f(X, Y, Z):
        D = [X - c0[0], Y - c0[1], Z - c0[2]]; q = [np.abs(sum(D[i] * e[i] for i in range(3))) - h for e, h in ((u, a), (v, b), (n, t))]; return np.sqrt(sum(np.maximum(k, 0) ** 2 for k in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0)
    r = math.hypot(a, b) + t; return f, [c0[i] - r for i in range(3)], [c0[i] + r for i in range(3)]
if B6: s_web = _wrap(s_web, _t, _t, _t); s_slab = _wrap(s_slab, _t)

ECC = .0029; ROT_A = .0310; RY = (.0062, .0162)                               # oil pump: offset of the outer rotor (to +x), mean radius, front and rear of the rotors
RELIEF = (.050, .0125); INLET = (.018, .0125)                                 # x, y of the two bores in the pump's foot
COVER_SCREWS = [(-.0214, .0457), (.0427, .0329), (.0565, -.0036), (.0312, -.0480), (-.0169, -.0475), (-.0475, -.0196), (-.0486, .0192)]

@group
def oilpump():
    out = [xz(p) for p in OIL_PUMP_OUTLINE]; c = Cast((-.182, -.006, -.080), (.134, .030, .120), .0009); F = OIL_PUMP_FACE_Y
    c.add(s_poly(out, 1, .0095, .0212, .001), 0)
    c.add(s_cyl((0, F + .001, 0), (0, .0212, 0), .0585, .0015), .004)                                                   # rotor housing
    rim = lambda P, a, b, t: [c.add(s_cap((p[0], (a + b) / 2, p[1]), (q[0], (a + b) / 2, q[1]), t), .002) for p, q in zip(P, P[1:])]
    c.add(s_poly([(-.085, .078), (-.060, .112), (-.054, .104), (-.040, .070), (-.062, .040), (-.092, .062)], 1, .0060, .0212, .001), .003)      # tall arm with the pressure port
    for x, z in OIL_PUMP_BOLTS: c.add(s_cyl((x, .001, z - ZC), (x, .0212, z - ZC), .0098, .001), .004)
    ax, az = ALT_PIVOT[0], ALT_PIVOT[1] - ZC; c.add(s_cyl((ax, ALT_PIVOT[2], az), (ax, .024, az), .0128, .001), .003)
    for p, q in (((ax, az), (-.100, .008)), ((ax, az), (-.095, .060)), ((-.100, .008), (-.055, .010)), ((-.095, .060), (-.041, .057)), ((-.041, .057), (.036, .057)), ((-.067, .098), (-.041, .057)), ((-.067, .098), (-.095, .060)), ((.036, .057), (.103, .015)), ((.103, .015), (.055, .0)), ((-.120, -.0105), (-.05, -.0105)), ((.100, -.0070), (.05, -.0105))):
        c.add(s_box((min(p[0], q[0]) - .002, .004, 0), (max(p[0], q[0]) + .002, .012, .001)) if False else s_cap((p[0], .0085, p[1]), (q[0], .0085, q[1]), .0034), .004)                          # ribs
    c.add(s_cyl((RELIEF[0], RELIEF[1], -.0755), (RELIEF[0], RELIEF[1], .004), .0108, .001), .004); c.add(s_cyl((INLET[0], INLET[1], -.0735), (INLET[0], INLET[1], -.030), .0125, .001), .004)
    c.add(s_box((.004, .0050, -.0735), (.060, .0235, -.0640), .003), .003)                                              # flange for the pick-up
    c.add(s_box((.0960, .0041, -.0125), (.1095, .0212, .0060), .002), .004)                                                # foot for the crank sensor's bracket
    c.sub(s_box((-.0600, .0193, -.0455), (.0640, .05, .08)), .0005)                                                      # clearance for main cap 1
    c.sub(s_box((-.080, .0140, .020), (-.0600, .03, .036), .002), .001)
    o = c.mesh('pump', 'cast_alu', 14000); fy = lambda y0, y1, x, z, r, n=32: cyl(w(x, y0, z), w(x, y1, z), r, 'mach_alu', n)
    lob = []                                                                                                          # recess for the cover plate, seven ears
    for k in range(140):
        t = TAU * k / 140; e = V((math.cos(t), math.sin(t))); r = .0500
        for sx, sz in COVER_SCREWS:
            p = V((sx, sz)); b = p.dot(e); d = p.length_squared - b * b
            if b > 0 and d < .0072 ** 2: r = max(r, b + math.sqrt(.0072 ** 2 - d))
        lob.append((e.x * r, e.y * r))
    T = [cbox((-.3, FRONT_Y, -.0148), (.3, .1, .3), 'mach_alu'), fy(-.02, F, 0, 0, .3, 24)]
    T += [plate(lob, .02, w(0, RY[1] + .01, 0), (1, 0, 0), (0, 0, 1), material='mach_alu', bevel=0), lathe([(RY[0], 0), (RY[0], .04158), (.0300, .04158), (.0300, 0)], w(ECC, 0, 0), (0, 1, 0), 72, 'mach_alu'), fy(-.02, .02, 0, 0, .0192, 48), fy(-.02, .0050, 0, 0, .0220, 48)]
    T += [ring_sector(w(ECC / 2, RY[0] - .002 + .0045, 0), .0245, .0372, .009, -100, -14, 'mach_alu', 16, 0), ring_sector(w(ECC / 2, RY[0] - .002 + .0045, 0), .0245, .0372, .009, 20, 150, 'mach_alu', 20, 0)]    # suction and pressure kidneys
    T += [cyl(w(-.026, .0165, .036), w(-.074, .0165, .084), .0042, 'mach_alu', 16), cyl(w(-.074, .0165, .084), w(-.074, .03, .084), .0056, 'mach_alu', 20)]
    T += [cyl(w(INLET[0], INLET[1], -.09), w(INLET[0], INLET[1], -.040), .0078, 'mach_alu', 24), cyl(w(INLET[0], .0100, -.045), w(INLET[0], .0100, -.028), .0050, 'mach_alu', 16)]
    T += [cyl(w(*RELIEF, -.09), w(*RELIEF, -.0220), .0068, 'mach_alu', 32), cyl(w(*RELIEF, -.0230), w(.026, .0090, .024), .0030, 'mach_alu', 12), cyl(w(RELIEF[0], RELIEF[1], -.040), w(INLET[0], RELIEF[1], -.052), .0034, 'mach_alu', 12)]
    T += [cyl(w(RELIEF[0], RELIEF[1] - .02, -.0715), w(RELIEF[0], RELIEF[1] + .02, -.0715), .0011, 'mach_alu', 10)]
    T += [cyl(V((x, -.05, z)), V((x, .05, z)), .0042, 'mach_alu', 16) for x, z in OIL_PUMP_BOLTS] + [cyl(V((ax, -.05, az + ZC)), V((ax, .05, az + ZC)), .0050, 'mach_alu', 20)]
    T += [cyl(w(x, RY[1] - .009, z), w(x, .04, z), .0021, 'steel', 10) for x, z in COVER_SCREWS] + [cyl(w(s * .0905, .0085, -.03), w(s * .0905, .0085, -.002), .0033, 'steel', 12) for s in (-1, 1)] + [fy(-.02, .018, .1025, -.0045, .0026, 12), cbox((.08, -.02, -.02), (.2, .0041, .0075), 'mach_alu')]
    T += [cyl(w(x, y, -.09), w(x, y, -.064), .0026, 'steel', 12) for x, y in ((.0335, .0135), (.0040, .0120))]
    bcut(o, T); o = join([o])
    paint(o, [('mach_alu', lambda p, n: abs(p.y - FRONT_Y) < 2e-4 or abs(p.y - F) < 2e-4 or (abs(math.hypot(p.x - ECC, p.z)) < .0418 and p.y > .005))])
    mark = [plate([(0, 0), (.0022, .0055), (-.0022, .0055)], .0008, w(0, F - .0003, .0335), (1, 0, 0), (0, 0, 1), material='steel_dark', bevel=.0001)]            # timing mark at 12 o'clock
    B = [bolt(V((x, .001 if i != 4 else .001, z)), (0, -1, 0), .008, .034, 'zinc_yellow') for i, (x, z) in enumerate(OIL_PUMP_BOLTS)]
    part('bk_oil_pump_body', o, *mark); part('bk_oil_pump_bolts', *B)
    # rotors: ten lobes in eleven
    n = 220; inn = [(r * math.cos(t), r * math.sin(t)) for t in [TAU * k / n for k in range(n)] for r in [ROT_A - .00008 + ECC * math.cos(10 * (t - math.pi))]]
    hole = [(.0184 * math.cos(t), .0184 * math.sin(t)) for t in [TAU * k / 48 for k in range(48)]]; hole = [(max(-.0176, min(.0176, a)), b) for a, b in hole]
    part('bk_oil_rotor_in', plate(inn, RY[1] - RY[0] - .0001, w(0, sum(RY) / 2, 0), (1, 0, 0), (0, 0, 1), holes=[hole], material='steel', bevel=.0003), cyl(w(-.0260, RY[1] - .0002, 0), w(-.0260, RY[1] + .00005, 0), .0010, 'steel_dark', 12))
    n = 264; ou = [(r * math.cos(t), r * math.sin(t)) for t in [TAU * k / n for k in range(n)] for r in [ROT_A + ECC + ECC * math.cos(11 * (t - math.pi))]]
    part('bk_oil_rotor_out', plate([(.0415 * math.cos(TAU * k / 96), .0415 * math.sin(TAU * k / 96)) for k in range(96)], RY[1] - RY[0] - .0001, w(ECC, sum(RY) / 2, 0), (1, 0, 0), (0, 0, 1), holes=[ou], material='steel', bevel=.0003), cyl(w(ECC - .0390, RY[1] - .0002, 0), w(ECC - .0390, RY[1] + .00005, 0), .0010, 'steel_dark', 12))
    lo2 = [(a * .994, b * .994) for a, b in lob]
    part('bk_oil_pump_cover', plate(lo2, FRONT_Y - RY[1] - .0003, w(0, (FRONT_Y + RY[1]) / 2, 0), (1, 0, 0), (0, 0, 1), holes=[(0, 0, .0195)], material='steel', bevel=.0004), *[lathe([(0, .0011), (.0004, .0018), (.0016, .0038), (.0020, .0038), (.0020, .0006), (.0012, 0)], w(x, FRONT_Y - .0022, z), (0, 1, 0), 16, 'zinc_yellow') for x, z in COVER_SCREWS])
    part('bk_front_seal', lathe([(-.0068 + .0068, .0190), (0, .0216), (.0006, .0220), (.0064, .0220), (.0068, .0216), (.0068, .0205), (.0030, .0198), (.0040, .0163), (.0022, .01605), (.0006, .0172)], w(0, F + .0002, 0), (0, 1, 0), 64, 'rubber', closed=True), spring_ring(w(0, F + .0038, 0), .0178, .0007))
    # relief valve, closed: plunger at the top of its bore, spring, seat, split pin
    part('bk_relief_plunger', lathe([(0, 0), (0, .0058), (-.0006, .0066), (-.0165, .0066), (-.0170, .0062), (-.0170, .0048), (-.0030, .0048), (-.0025, 0)], w(*RELIEF, -.0225), (0, 0, 1), 32, 'steel_polished'))
    part('bk_relief_spring', spring(w(*RELIEF, -.0685), w(*RELIEF, -.0257), .0039, .0011, 11, 'steel', 8))
    part('bk_relief_seat', lathe([(0, 0), (0, .0062), (.0008, .0066), (.0022, .0066), (.0030, .0036), (.0030, 0)], w(*RELIEF, -.0706), (0, 0, 1), 24, 'steel'), tube([w(RELIEF[0], RELIEF[1] + .0130, -.0715), w(RELIEF[0], RELIEF[1] - .0095, -.0715), w(RELIEF[0] + .0015, RELIEF[1] - .0100, -.0727)], .0010, 'zinc', 8), ring(w(RELIEF[0], RELIEF[1] + .0142, -.0715), (1, 0, 0), .0024, .0010, .0016, 'zinc', 14, .0003))

FLOOR = -.0975; SUMP = -.1620; DEEP_Y = UM(.106 - EYN) if B6 else .100 - EY + .006                                                        # the sump starts behind the front subframe's cross beam (y .100 on the car)
@group
def pan():
    t = .0042; top = RAIL - .0014; S1 = [(-.0880, .01), (.0880, .01), (.0860, -.060), (.0760, FLOOR + .001), (-.0760, FLOOR + .001), (-.0860, -.060)]; S2 = [(-.0880, .01), (.0880, .01), (.0850, -.075), (.0740, SUMP), (-.0740, SUMP), (-.0850, -.075)]
    def shell(off):
        q = Cast((-.186, -.006, -.180), (.186, .427, .004)); f = lambda P: [(a - math.copysign(off, a), b + (off if b < -.09 else 0)) for a, b in P]
        q.add(s_poly(f(S1), 1, .0004 + off * .5, .3500, .010 - off), 0); q.add(s_poly(f(S2), 1, DEEP_Y - .004 + off, .4060 - off, .010 - off), .006 if off else .010); return q
    c, inner = shell(0), shell(t)
    c.add(s_box((-.0985, .0165, top - .0085), (.0985, .4135, .004), .002), .004); c.add(s_box((-.0985, -.0016, top - .0085), (.0985, .03, .004), .002), .004)          # rail
    for s in (-1, 1):
        for y in [.0085] + PAN_BOLT_Y: c.add(s_cyl((s * .0905, y, top - .0085), (s * .0905, y, 0), .0092, .001), .003)
        for i, y in enumerate((.066, .126, .186, .246, .306, .366)):                                                    # upright ribs outside
            z1 = FLOOR + .012 if y < DEEP_Y else SUMP + .020; c.add(s_poly([(s * .070, top - .006), (s * .0960, top - .006), (s * .0890, -.045), (s * .0840, z1), (s * .070, z1)], 1, y - .0016, y + .0016, .001), .004)
    for x in [-.060 + .012 * k for k in range(11)]: c.add(s_box((x - .0013, .246, SUMP - .0060), (x + .0013, .396, SUMP + .004), .0008), .002)                         # cooling fins, long way under the sump
    for y in (.260, .280, .300, .320, .340, .360, .380): c.add(s_box((-.066, y - .0013, SUMP - .0040), (.066, y + .0013, SUMP + .004), .0008), .002)
    # bell housing flange: half ring of webs
    B = [xz(p) for p in BELL_BOLTS_PAN]; rimP = [(.1720, -.0166), (.1580, -.050), (.124, -.105), (.112, -.1105), (.100, -.111), (.062, -.146), (.049, -.1485), (.030, -.150), (-.020, -.157), (-.036, -.152), (-.086, -.134), (-.093, -.1335), (-.106, -.126), (-.150, -.062), (-.1780, -.0166)]
    c.add(s_poly(rimP + [(-.1780, .003), (.1720, .003)], 1, .4115, .426, .001), .004)
    for x, z in B: c.add(s_cyl((x, .398, z), (x, .426, z), .0135, .001), .004)
    for (x, z), x0, z0, y0 in ((B[0], .078, -.080, .330), (B[1], .046, -.150, .345), (B[3], -.074, -.110, .330), ((-.150, -.040), -.082, -.035, .300), ((.150, -.040), .082, -.035, .300)):
        d = V((x - x0, z - z0)).normalized(); e = V((-d.y, d.x)) * .0021
        for f in (0,): c.add(s_web((x0, y0, z0), (x0, .412, z0), (x, .412, z), .0022), .004)
    c.D = np.maximum(c.D, -inner.D)
    for y in (.150, .230): [c.add(s_poly([(s * .083, top - .004), (s * .070, top - .004), (s * .074, FLOOR + .02), (s * .083, FLOOR + .02)], 1, y - .0014, y + .0014, .001), .003) for s in (-1, 1)]     # ribs inside
    for a in (-60, -30, 0, 30, 60): r = math.radians(a); c.add(s_web((.026 * math.sin(r), .340 + .026 * math.cos(r), SUMP + .002), (.055 * math.sin(r), .340 + .050 * math.cos(r), SUMP + .002), (.055 * math.sin(r), .340 + .050 * math.cos(r), SUMP + .022), .0013), .003)
    c.add(s_cyl((-.088, .352, -.138), (-.0600, .352, -.138), .0150, .001), .004)                                         # boss of the drain plug, right side
    c.add(s_cyl((.0990, .345, -.0290), (.070, .345, -.052), .0098, .001), .004)                                         # boss for the dipstick tube
    o = c.mesh('pan', 'cast_alu', 23000); T = [cbox((-.3, .0200, top), (.3, REAR_Y, .3), 'mach_alu'), cbox((-.3, -.1, RAIL), (.3, .03, .3), 'mach_alu'), cbox((-.3, REAR_Y - .0002, RAIL), (.3, .6, .3), 'mach_alu'), cbox((-.3, END_PLATE_Y[0], -.3), (.3, .6, .3), 'mach_alu')]
    T += [cyl(w(0, -.1, 0), w(0, .030, 0), .0610, 'mach_alu', 64), cyl(w(0, .395, 0), w(0, .6, 0), .0640, 'mach_alu', 64)]
    T += [cyl(w(s * .0905, y, -.06), w(s * .0905, y, .02), .0034, 'steel', 12) for s in (-1, 1) for y in [.0085] + PAN_BOLT_Y] + [cyl(V((x, .38, z)), V((x, .5, z)), .0053, 'steel', 16) for x, z in BELL_BOLTS_PAN]
    T += [cyl(w(-.12, .352, -.138), w(-.05, .352, -.138), .0070, 'steel', 20), cyl(w(.0990 + .0145, .345, -.0290 + .0115), w(.060, .345, -.060), .0053, 'steel', 20)]
    T += [cyl(w(s * .0560, .4153, -.09), w(s * .0560, .4153, .0), .0034, 'steel', 12) for s in (-1, 1)]
    bcut(o, T); paint(o, [('mach_alu', lambda p, n: abs(p.y - END_PLATE_Y[0]) < 3e-4 or p.z > top - 3e-4 or (p.x < -.0878 and abs(n.x) > .95 and p.z < -.12))])
    part('bk_pan', o)
    part('bk_pan_bolts', *[bolt(w(s * .0905, y, top - .0085), (0, 0, -1), .006, .022, 'zinc_yellow') for s in (-1, 1) for y in [.0085] + PAN_BOLT_Y], *[bolt(w(s * .0560, .4153, -.0560), (0, 0, -1), .006, .036, 'zinc_yellow') for s in (-1, 1)])
    part('bk_drain_plug', bolt(w(-.0895, .352, -.138), (-1, 0, 0), .014, .016, 'zinc_yellow'), ring(w(-.0888, .352, -.138), (1, 0, 0), .0118, .0072, .0014, 'copper', 32, .0003))
    part('bk_pan_seal_f', ring_sector(w(0, .0015, 0), .0585, .0612, .0060, 195, 345, 'rubber', 40, .0006), *[cbox((s * .0610 - .004, -.0015, -.0172), (s * .0610 + .004, .0045, -.0140), 'rubber', .0006) for s in (-1, 1)])
    part('bk_pan_seal_r', ring_sector(w(0, .4155, 0), .0612, .0642, .0070, 195, 345, 'rubber', 40, .0006), *[cbox((s * .0635 - .004, .412, -.0176), (s * .0635 + .004, .419, -.0140), 'rubber', .0006) for s in (-1, 1)])

@group
def inside():
    # baffle: pressed sheet, trough under the crank with raised bands at the main bearings
    R = .0838; y0, y1 = .0440, .3890; bands = MAIN_Y[1:4]; ys = sorted({y0, y1} | {b + d for b in bands for d in (-.0115, -.0085, -.0055, .0055, .0085, .0115)} | {y0 + (y1 - y0) * k / 14 for k in range(15)}); rows = []
    rise = lambda y: max(0, min(1, max((.0115 - abs(y - b)) / .0055 for b in bands))) * .0024
    a0 = math.degrees(math.asin(.0150 / R)); an = [math.radians(180 + a0 + (180 - 2 * a0) * k / 40) for k in range(41)]
    for y in ys: r = R + rise(y); rows.append([w(-.0975, y, RAIL - .0007), w(-.0835, y, RAIL - .0007)] + [w(math.cos(a) * r, y, math.sin(a) * r - .0002) for a in an[1:-1]] + [w(.0835, y, RAIL - .0007), w(.0975, y, RAIL - .0007)])
    o = sheet(rows, 0, 'zinc_yellow', subdiv=0); mod(o, 'SOLIDIFY', thickness=.0012, offset=0); apply(o); fix_normals(o); T = []
    for y in [(a + b) / 2 for a, b in zip([y0] + bands, bands + [y1])]:
        for s in (-1, 1): a = math.radians(270 + s * 52); T.append(box(w(math.cos(a) * R, y, math.sin(a) * R), (.0100, .044, .02), 'zinc_yellow', .0045, rot=Matrix.Rotation(math.radians(-s * 52), 3, 'Y')))
        for d in (-.014, .014): T.append(cyl(w(0, y + d, -.1), w(0, y + d, -.06), .0050, 'zinc_yellow', 20))
    T += [cyl(w(s * .0905, y, -.03), w(s * .0905, y, .0), .0035, 'zinc_yellow', 12) for s in (-1, 1) for y in PAN_BOLT_Y]
    T.append(box(w(.0560, .345, -.0640), (.018, .026, .030), 'zinc_yellow', .003))                                       # opening for the dipstick
    bcut(o, T); sx, sy = .010, .2570; part('bk_baffle', o, *[cbox((min(s * .0835, s * .0975), .0205, RAIL - .0013), (max(s * .0835, s * .0975), .0445, RAIL - .0001), 'zinc_yellow', .0002) for s in (-1, 1)], cyl(w(sx, sy, -.0815), w(sx, sy, -.0945), .0030, 'zinc_yellow', 14))
    # pick-up: flange at the pump, pipe along the left side under the baffle, strainer in the sump
    ix, iy = INLET; P = fillet_path([w(ix, iy, -.0745), w(ix + .002, iy + .001, -.0850), w(.054, .046, -.0832), w(.0585, .090, -.0826), w(.0580, .246, -.0826), w(.020, .3060, -.1040), w(.002, .3190, -.1180), w(0, .3200, -.1330)], .020, 7)
    st = lathe([(0, .0074), (-.004, .0100), (-.010, .0225), (-.0125, .0250), (-.0185, .0250), (-.0192, .0243), (-.0192, .0228), (-.0130, .0232), (-.0105, .0210), (-.0050, .0085), (0, .0066)], w(0, .3200, -.1320), (0, 0, 1), 48, 'zinc_yellow', closed=True)
    net = []
    for k in range(-9, 10):
        q = k * .0024; h = math.sqrt(max(0, .0232 ** 2 - q * q)); net += [tube([w(q, .32 - h, -.1505), w(q, .32, -.1522), w(q, .32 + h, -.1505)], .00032, 'steel', 4), tube([w(-h, .32 + q, -.1505), w(0, .32 + q, -.1522), w(h, .32 + q, -.1505)], .00032, 'steel', 4)]
    fl = plate(round_poly([(-.0210, -.0085), (.0225, -.0090), (.0225, .0090), (-.0210, .0110)], .006), .0060, w(ix, iy, -.0775), (1, 0, 0), (0, 1, 0), holes=[(0, 0, .0066), (.0155, .0010, .0033), (-.0140, -.0005, .0033)], material='zinc_yellow', bevel=.0008)
    br = [plate([(-.007, -.007), (.007, -.007), (.048, .0125), (.048, .0245), (.040, .0245), (-.007, .0070)], .0022, w(sx, sy, -.0862), (.72, -.69, 0), (.69, .72, 0), holes=[(0, 0, .0034)], material='zinc_yellow', bevel=.0004)]
    part('bk_pickup', tube(P, .0078, 'zinc_yellow', 20, wall=.0010), st, *net, fl, *br, nut(w(sx, sy, -.0874), (0, 0, -1), .006, 'zinc_yellow'), *[bolt(w(ix + a, iy + b, -.0805), (0, 0, -1), .006, .016, 'zinc_yellow') for a, b in ((.0155, .0010), (-.0140, -.0005))])
    part('bk_pickup_gasket', plate(round_poly([(-.0205, -.0080), (.0220, -.0085), (.0220, .0085), (-.0205, .0105)], .006), .0009, w(ix, iy, -.0740), (1, 0, 0), (0, 1, 0), holes=[(0, 0, .0078), (.0155, .0010, .0033), (-.0140, -.0005, .0033)], material='gasket', bevel=.0001))

@group
def rear():
    # seal carrier
    Y0, Y1 = REAR_Y, REAR_Y + .0095; c = Cast((-.090, Y0 - .002, -.070), (.090, Y1 + .003, .076), .0008)
    c.add(s_cyl((0, Y0 - .001, 0), (0, Y1, 0), .0600, .001), 0)
    for x, z in REAR_COVER_BOLTS: c.add(s_cyl((x, Y0 - .001, z), (x, Y1 - .001, z), .0088, .0008), .006)
    for s in (-1, 1): c.add(s_poly([(s * .052, .004), (s * .080, -.003), (s * .080, -.0145), (s * .045, -.0145)], 1, Y0 - .001, Y1, .0008), .004)
    o = c.mesh('rcover', 'cast_alu', 5000); ry = lambda a, b, r, m='mach_alu': lathe([(a, 0), (a, r), (b, r), (b, 0)], w(0, 0, 0), (0, 1, 0), 96, m)
    bcut(o, [cbox((-.2, -.1, -.2), (.2, Y0, .2), 'mach_alu'), ry(Y0 - .01, Y1 + .01, .0445), ry(Y0 + .0012, Y1 + .01, .0500)] + [cyl(w(x, Y0 - .01, z), w(x, Y1 + .01, z), .0033, 'steel', 14) for x, z in REAR_COVER_BOLTS] + [cyl(w(s * .0560, .4153, -.09), w(s * .0560, .4153, -.030), .0026, 'steel', 12) for s in (-1, 1)])
    part('bk_rear_cover', o, *[bolt(w(x, Y1 - .001, z), (0, 1, 0), .006, .020, 'zinc_yellow') for x, z in REAR_COVER_BOLTS])
    part('bk_rear_seal', lathe([(.0015, .0452), (.0015, .0496), (.0020, .04995), (.0090, .04995), (.0094, .0496), (.0094, .0482), (.0040, .0472), (.0055, .0404), (.0035, .0400), (.0018, .0418)], w(0, Y0, 0), (0, 1, 0), 96, 'rubber', closed=True), spring_ring(w(0, Y0 + .0050, 0), .0416, .0008))
    # end plate between block and bell housing
    P = [(.048, .182), (.073, .181), (.090, .150), (.128, .060), (.165, .020), (.172, .005), (.164, -.014), (.156, -.052), (.126, -.104), (.108, -.110), (.062, -.146), (.040, -.149), (-.020, -.157), (-.040, -.150), (-.092, -.134), (-.108, -.124), (-.150, -.062), (-.178, -.020), (-.182, .000), (-.186, .030), (-.196, .078), (-.190, .098), (-.170, .103), (-.128, .118), (-.106, .176), (-.084, .182), (-.074, .176), (-.066, .112), (-.045, .1035), (.028, .1035), (.044, .118)]
    H = [[(math.cos(math.radians(a)) * .118, math.sin(math.radians(a)) * .118) for a in range(-172, -7, 6)] + [(.107, .020), (.066, .058), (.040, .075), (-.040, .075), (-.066, .058), (-.107, .020)], [(STARTER[0] + STARTER_HOLE_R * math.cos(TAU * k / 40), STARTER[1] - ZC + STARTER_HOLE_R * math.sin(TAU * k / 40)) for k in range(40)], round_poly([(.074, .062), (.100, .045), (.082, .125), (.066, .140)], .008)]
    H[0] = [(a, b) if b > -.05 else (a * 1.0, b) for a, b in H[0]]; ho = [(x, z - ZC, .0055) for x, z in BELL_BOLTS_BLOCK[:3] + BELL_BOLTS_PAN] + [(x, z - ZC, .0071) for x, z in BELL_DOWELS] + [(.078, .150, .0033)]
    part('bk_end_plate', plate(round_poly(P, .006), END_PLATE_Y[1] - END_PLATE_Y[0], w(0, sum(END_PLATE_Y) / 2, 0), (1, 0, 0), (0, 0, 1), holes=H + ho, material='zinc', bevel=.0002), bolt(w(.078, END_PLATE_Y[1], .150), (0, 1, 0), .006, .014, 'zinc_yellow'))

@group
def flywheel():
    f0, ff = CRANK_FLANGE_Y, FLYWHEEL_FACE_Y; R = FLYWHEEL_R; pb = PILOT_BEARING; DR = .1165 - CLUTCH_BOLT_R                        # DR: the 1.6 has a 200 mm clutch, its bolts stand further in
    o = lathe([(f0, .0172), (f0, .0480), (f0 + .0035, .0540), (f0 + .0045, .1000), (f0 + .0010, .1080), (f0 + .0010, .1325), (f0 + .0020, .1335), (f0 + .0075, .1335), (f0 + .0075, R - .0008), (f0 + .0083, R), (ff - .0050, R), (ff - .0042, R - .0008), (ff - .0042, .1060 - DR), (ff - .0030, .1048 - DR), (ff, .1045 - DR), (ff, .0720), (ff - .0014, .0705), (ff - .0080, .0680), (ff - .0085, .0400), (ff - .0080, .0225), (pb[1], .0215), (pb[1], .0172)], w(0, 0, 0), (0, 1, 0), 128, 'steel', closed=True)
    T = [cyl(w(FLYWHEEL_BOLT_R * math.sin(TAU * k / 6), .3, FLYWHEEL_BOLT_R * math.cos(TAU * k / 6)), w(FLYWHEEL_BOLT_R * math.sin(TAU * k / 6), .5, FLYWHEEL_BOLT_R * math.cos(TAU * k / 6)), .0052, 'steel', 20) for k in range(6)]
    P = lambda a, r, y: w(r * math.sin(math.radians(a)), y, r * math.cos(math.radians(a)))
    T += [cyl(P(60 * k, CLUTCH_BOLT_R, ff - .02), P(60 * k, CLUTCH_BOLT_R, ff + .01), .0041, 'steel_dark', 16) for k in range(6)] + [cyl(w(0, pb[0], 0), w(0, .6, 0), pb[2], 'steel_polished', 48), cyl(P(200, .1255, ff - .0075), P(200, .1255, ff + .01), .0040, 'steel_dark', 16), cyl(P(222, .1255, ff - .0075), P(222, .1255, ff + .01), .0040, 'steel_dark', 16)]
    bcut(o, T); paint(o, [('steel_dark', lambda p, n: math.hypot(p.x, p.z) < .1040 - DR and p.y < ff - .003 and p.y > f0 + .0032 and math.hypot(p.x, p.z) > .05 or p.y < f0 + .006 and math.hypot(p.x, p.z) > .05), ('steel_polished', lambda p, n: abs(p.y - ff) < 2e-4)])
    part('bk_flywheel', o, *[cyl(P(60 * k - 15, CLUTCH_BOLT_R, ff - .012), P(60 * k - 15, CLUTCH_BOLT_R, ff + .0035), .0030, 'steel', 16, bevel=.0006) for k in (0, 2, 4)])
    part('bk_ring_gear', gear(w(0, f0 + .0129, 0), (0, 1, 0), 124, RING_GEAR_R - .0023, .0105, R - .0004, material='steel_dark', seg=1))
    B = []
    for k in range(6): p = P(60 * k, FLYWHEEL_BOLT_R, ff - .0084); a = V((0, 1, 0)); B += [cyl(p - a * .0265, p, .0050, 'steel_dark', 16), cyl(p, p + a * .0015, .0092, 'steel_dark', 24, bevel=.0004), loft([[p + a * h + V((math.sin(TAU * j / 6), 0, math.cos(TAU * j / 6))) * r for j in range(6)] for h, r in ((.0014, .0090), (.0066, .0090), (.0072, .0082))], 'steel_dark')]
    part('bk_flywheel_bolts', *B)

@group
def filter():
    fx, fy, fz = OIL_FILTER; q = lambda d, r=0, a=0: V((fx - d, fy + r * math.cos(a), fz + r * math.sin(a))); ax = (-1, 0, 0); C = 0 if B6 else .0290                 # C: thickness of the cooler; the 1.6 has none, its filter sits on the block
    hollow = lathe([(.0006, .0215), (.0006, .0330), (.0016, .0345), (.0060, .0350), (.0065, .0400), (.0080, .0412), (.0215, .0412), (.0232, .0400), (.0240, .0372), (C - .0006, .0365), (C, .0355), (C, .0235), (C - .0010, .0225), (.0225, .0220), (.0215, .0130), (.0205, .0118), (.0080, .0118), (.0070, .0130), (.0060, .0205)], q(0), ax, 64, 'zinc', closed=True)
    pipe = lambda a, up: tube(fillet_path([q(.0145, .0395, a), q(.0145, .0560, a), q(.0145, .0560, a) + V(up)], .010), .0062, 'zinc', 18, wall=.0010)
    bead = lambda a, up: ring(q(.0145, .0560, a) + V(up) * .84, V(up), .0072, .0058, .0016, 'zinc', 24, .0005)
    a1, a2 = math.radians(62), math.radians(118); u1, u2 = (0, .010, .022), (0, -.022, .012)
    if not B6: part('bk_oil_cooler', hollow, pipe(a1, u1), pipe(a2, u2), bead(a1, u1), bead(a2, u2), *[cyl(q(.0212, .0170, TAU * k / 6), q(.0240, .0170, TAU * k / 6), .0022, 'zinc', 10) for k in range(6)], ring(q(.0003), ax, .0290, .0240, .0030, 'rubber', 48, .0008))
    if B6: stud = [(-.016, .0045), (-.016, .0088), (-.015, .0092), (C, .0092), (C + .0010, .0098), (C + .0115, .0098), (C + .0125, .0088), (C + .0125, .0055), (C + .0115, .0045)]          # a plain nipple screwed into the block
    else: stud = [(-.016, .0045), (-.016, .0088), (-.015, .0092), (C - .0065, .0092), (C - .0065, .0140), (C + .0005, .0140), (C + .0010, .0135), (C + .0010, .0098), (C + .0115, .0098), (C + .0125, .0088), (C + .0125, .0055), (C + .0115, .0045)]
    part('bk_filter_stud', lathe(stud, q(0), ax, 24, 'zinc', closed=True))
    can = lathe([(C + .0024, .0290), (C + .0024, .0325), (C + .0034, .0340), (C + .0080, .0343), (C + .0660, .0343), (C + .0720, .0330), (C + .0752, .0300), (C + .0760, .0260), (C + .0745, .0180), (C + .0740, 0), (C + .0730, 0), (C + .0735, .0175), (C + .0748, .0258), (C + .0700, .0318), (C + .0660, .0336), (C + .0090, .0336), (C + .0060, .0250), (C + .0040, .0150), (C + .0010, .0104), (C + .0022, .0104)], q(0), ax, 72, 'black_paint', closed=True)
    fl = [box(q(C + .0665, .0328, TAU * (k + .5) / 14), (.0130, .0108, .0040), 'black_paint', .0010, rot=Matrix.Rotation(TAU * (k + .5) / 14 - math.pi / 2, 3, 'X')) for k in range(14)]
    media = lathe([(d, r) for d, r in ((C + .0080, .0165), (C + .0080, .0318), (C + .0640, .0318), (C + .0640, .0165))], q(0), ax, 60, 'white_plastic', closed=True)
    part('bk_oil_filter', can, *fl, media, ring(q(C + .0016), ax, .0318, .0262, .0036, 'rubber', 48, .0010))
    # oil pressure switch
    s = w(-.0920 if YR < 1995 else -.0905, OSY, .116)                                                     # the drum of 1990-94 needs room beside filter and cooler
    if YR < 1995:                                                                                                       # sender of the oil pressure gauge: a drum with a pressure cell, 48 mm across
        hx = lambda f0, f1, r: loft([[s + V((-d, math.cos(TAU * k / 6) * q_, math.sin(TAU * k / 6) * q_)) for k in range(6)] for d, q_ in ((f0, r), (f1 - .0006, r), (f1, r - .0007))], 'zinc')
        part('bk_oil_sender', lathe([(-.013, 0), (-.013, .0046), (0, .0048), (.0004, .0085), (.0010, .0085), (.0010, 0)], s, ax, 24, 'zinc'), hx(.0010, .0100, .0098), lathe([(.0100, 0), (.0100, .0150), (.0125, .0215), (.0140, .0232), (.0300, .0232), (.0318, .0240), (.0338, .0240), (.0346, .0228), (.0368, .0140), (.0372, 0)], s, ax, 48, 'zinc'), hx(.0372, .0412, .0092), lathe([(.0412, 0), (.0412, .0058), (.0445, .0052), (.0445, 0)], s, ax, 24, 'black_plastic'), box(s + V((-.0500, 0, 0)), (.0110, .0062, .0008), 'zinc', .0002))
    else: part('bk_oil_switch', lathe([(-.013, 0), (-.013, .0046), (0, .0048), (.0004, .0085), (.0010, .0085)], s, ax, 24, 'zinc'), loft([[s + V((-d, math.cos(TAU * k / 6) * r, math.sin(TAU * k / 6) * r)) for k in range(6)] for d, r in ((.0010, .0125), (.0085, .0125), (.0092, .0118))], 'zinc'), lathe([(.0090, .0100), (.0095, .0112), (.0215, .0112), (.0230, .0100), (.0235, .0062), (.0285, .0055), (.0290, 0)], s, ax, 32, 'black_plastic'), cbox((-.0905 - .0385, .212 - .0030, .116 - .0004), (-.0905 - .0280, .212 + .0030, .116 + .0004), 'zinc', .0002))

@group
def dipstick():
    d0 = V(DIPSTICK) if False else w(.0960, .345, -.0315); P = smooth_path([w(.0800, .345, -.0435), d0 + V((.0025, 0, .002)), w(.1160, .3450, -.0125), w(.1240, .3560, .0230), w(.1275, .3820, .0750), w(.1310, .3930, .1200), w(.1345, .3960, .1900), w(.1400, .3990, .2400), w(.1390, .4030, .3500)], 8)
    part('bk_dipstick_tube', tube(P, .0046, 'zinc', 16, wall=.0008), ring(P[-1], P[-1] - P[-2], .0060, .0040, .0030, 'zinc_yellow', 24, .0008), ring(P[9], P[9] - P[8], .0062, .0044, .0024, 'rubber', 24, .0008), plate(round_poly([(-.064, -.006), (.004, -.007), (.004, .007), (-.064, .006)], .004), .0020, w(.1345, .3960, .1930), (1, 0, 0), (0, 0, 1), holes=[(-.058, 0, .0034)], material='zinc_yellow', bevel=.0004), bolt(w(.0760, .3920, .1930), (0, -1, 0), .006, 0, 'zinc_yellow'))
    top = P[-1]; a = (P[-1] - P[-2]).normalized(); Q = P[1:] + [top + a * .010]; h = [top + a * (.034 + .013 * math.sin(t)) + V((.013 * math.cos(t), 0, 0)) for t in [TAU * k / 32 for k in range(32)]]
    end = w(.0560, .345, -.0600), w(.0300, .3450, -.0850), w(.0120, .3440, -.1150), w(.0060, .3440, -.1450)
    part('bk_dipstick', tube(smooth_path([end[3], end[2], end[1], end[0], P[0]], 6)[:-1] + Q, .0013, 'steel', 8), tube(h, .0022, 'zinc_yellow', 10, closed=True), cyl(top + a * .0005, top + a * .020, .0062, 'zinc_yellow', 20, bevel=.001), *[box(w(.0072, .3440, z), (.0035, .0050, .0010), 'steel', .0002) for z in (-.1310, -.1210)])

@group
def mounts():
    for sfx, s in (('l', 1), ('r', -1)):
        foot = V((ENGINE_MOUNT_L[0], ENGINE_MOUNT_L[1], ENGINE_MOUNT_L[2] - ZC)); d = V(ENGINE_MOUNT_DIR_L); u = V((.866, 0, .5)); yy = V((0, 1, 0)); up = foot - d * .0420                                  # upper plate of the rubber, both built left and mirrored
        c = Cast((.095, .205, -.115), (.205, .335, .060), .0009); G = [(.1015, y, z - ZC) for y, z in ENGINE_MOUNT_BOLTS]
        for g in G: c.add(s_cyl(g, (.1135, g[1], g[2]), .0122, .001), .004)
        c.add(s_cyl((.1015, .315, .034), (.1100, .315, .034), .0085, .001), .004)
        c.add(s_poly([(.216, .050), (.232, .050), (.322, .022), (.326, .004), (.318, -.004), (.300, -.050), (.236, -.050), (.216, .000)], 0, .1015, .1075, .001), .004)
        E = [up + u * a + yy * b for a, b in ((-.030, -.032), (.030, -.032), (.030, .032), (-.030, .032))]
        top4 = [V((.1040, .222, .020)), V((.1040, .222, -.048)), V((.1040, .318, -.040)), V((.1040, .318, .018))]
        c.add(s_slab(up, u, yy, .0320, .0340, .0040), .004)
        for y in (.236, .300): c.add(s_web((.1020, y, .044 if y < .25 else .020), (.1020, y, -.046), tuple(V((0, y, 0)) + V((up.x, 0, up.z)) + u * .030), .0030), .006); c.add(s_web((.1020, y, -.046), tuple(V((0, y, 0)) + V((up.x, 0, up.z)) - u * .030), tuple(V((0, y, 0)) + V((up.x, 0, up.z)) + u * .030), .0030), .006)
        o = c.mesh('mb', 'cast_alu' if False else 'black_paint', 7000); q = lambda v: V((v.x, v.y, v.z + ZC))
        bcut(o, [cbox((.05, .1, -.3), (.1015, .5, .3), 'mach_alu')] + [cyl(w(.09, g[1], g[2]), w(.125, g[1], g[2]), .0053, 'steel', 16) for g in G] + [cyl(w(.1134, g[1], g[2]), w(.16, g[1], g[2]), .0118, 'steel', 24) for g in G] + [cyl(q(up - d * .02), q(up + d * .01), .0053, 'steel', 16)])
        br = [o] + [bolt(w(.1135, g[1], g[2]), (1, 0, 0), .010, .030, 'zinc_yellow') for g in G]; M3 = Matrix((u, yy, -d)).transposed()
        rb = [box(q(foot - d * .0385), (.060, .066, .0032), 'steel_dark', .0010, rot=M3), box(q(foot - d * .0018), (.066, .072, .0036), 'steel_dark', .0010, rot=M3), box(q(foot - d * .0205), (.056, .062, .0345), 'rubber', .0060, rot=M3), *[box(q(foot - d * h), (.0605, .0665, .0050), 'rubber', .0024, rot=M3) for h in (.0110, .0290)], cyl(q(foot), q(foot + d * .025), .0050, 'zinc_yellow', 16, bevel=.0008), cyl(q(up), q(up - d * .022), .0050, 'zinc_yellow', 16, bevel=.0008), nut(q(up - d * .0042), -d, .010, 'zinc_yellow')]
        for k, L in (('mount_bracket', br), ('mount', rb)): o = join(L); o = o if s > 0 else mirror_keep(o); part(f'bk_{k}_{sfx}', o)

@group
def nose():
    y1, y0 = sorted(CRANK_SPROCKET['y']); n = CRANK_SPROCKET['teeth']; ro = CRANK_SPROCKET['tip_r']; dp = CRANK_SPROCKET['tooth']; P = []       # y1 = front
    for k in range(n):                                                                                                 # round gaps between round-topped teeth; a tooth stands at 12 o'clock
        t0 = TAU / 4 + TAU * k / n; hw = TAU / n / 2
        for f in np.linspace(-1, 1, 15): g = max(0, abs(f) - .40) / .60; P.append((lambda t, r: (r * math.cos(t), r * math.sin(t)))(t0 + f * hw * .9999, ro - dp * math.sqrt(max(0, 1 - (1 - g) ** 2))))
    kw = [(.0147 * math.cos(t), .0147 * math.sin(t)) for t in [TAU / 4 + math.radians(10.5) + (TAU - math.radians(21)) * k / 40 for k in range(41)]] + [(.0026, .0183), (-.0026, .0183)]
    m4 = [(.0212 * math.cos(math.radians(a)), .0212 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
    sp = plate(P, y0 - y1 - .0032, w(0, (y0 + y1) / 2, 0), (1, 0, 0), (0, 0, 1), holes=[kw] + [(a, b, .0026) for a, b in m4], material='steel', bevel=.0004)
    part('bk_crank_sprocket', sp, plate([(0, .0240), (.0014, .0268), (-.0014, .0268)], .0003, w(0, y1 + .0015, 0), (1, 0, 0), (0, 0, 1), material='label_white', bevel=.00005))
    disc = lambda y, th, r, holes, m='steel': plate([(r * math.cos(TAU * k / 72), r * math.sin(TAU * k / 72)) for k in range(72)], th, w(0, y, 0), (1, 0, 0), (0, 0, 1), holes=holes, material=m, bevel=.0002)
    W = y1 + .0006; yb = PULLEY_Y[0] + .0002          # W: guide or sensor wheel, on the front of the belt wheel. In front of it a turned collar that carries the pulley
    sp2 = lathe([(yb, .0150), (yb, .0270), (yb + .0006, .0276), (W - .0010, .0276), (W - .0010, .0150)], w(0, 0, 0), (0, 1, 0), 64, 'steel', closed=True); bcut(sp2, [cyl(w(x, .1, z), w(x, -.1, z), .0033, 'steel', 12) for x, z in m4]); part('bk_crank_boss', sp2)
    part('bk_belt_guide', disc(y0 - .0004, .0014, .0335, [kw]))
    tw = []                                                                                    # sensor wheel: guide plate with four projections
    for k in range(4):
        a = math.radians(90 * k + 35)
        tw += [(r * math.cos(a + b), r * math.sin(a + b)) for r, b in ((.0600, -.10), (.0712, -.075), (.0712, .075), (.0600, .10))] + [(.0600 * math.cos(a + b), .0600 * math.sin(a + b)) for b in np.linspace(.2, TAU / 4 - .2, 9)]
    if YR < 1996: part('bk_belt_guide_outer', disc(W, .0018, .0335, [(0, 0, .0150)] + [(a, b, .0033) for a, b in m4]))            # to 1995: a plain disc in this place
    else: part('bk_trigger_wheel', plate(tw, .0018, w(0, W, 0), (1, 0, 0), (0, 0, 1), holes=[(0, 0, .0150)] + [(a, b, .0033) for a, b in m4], material='steel_dark', bevel=.0002))
    # pulley: hub, rubber ring, rim with two sets of four V grooves
    DI = .0050 if B6 else 0                                                                                             # room for the deep groove of the V belt
    a, b = PULLEY_Y; R = PULLEY_R_ALT; q = [(a - .0002, .0580 - DI), (a - .0002, R - .0006), (a - .0008, R)]
    for c0 in (ALT_BELT_Y, PS_BELT_Y):
        if c0 == PS_BELT_Y and R != PULLEY_R: q += [(ALT_BELT_Y - .0088, R), (ALT_BELT_Y - .0094, R - .0006), (ALT_BELT_Y - .0094, PULLEY_R + .0008), (ALT_BELT_Y - .0102, PULLEY_R)]; R = PULLEY_R          # step from the large groove set to the small one
        if ALT_BELT_V and c0 == ALT_BELT_Y: q += [(c0 - u, R + v) for u, v in V_GROOVE]; continue
        e = c0 + 2 * RIB_PITCH; q += [(e + .0004, R)]
        for k in range(4): q += [(e - RIB_PITCH * (k + .12), R - .0002), (e - RIB_PITCH * (k + .42), R - .0026), (e - RIB_PITCH * (k + .58), R - .0026), (e - RIB_PITCH * (k + .88), R - .0002)]
        q += [(e - 4 * RIB_PITCH - .0004, R)]
    q = [p for p in q if p[0] > b + .0010] + [(b + .0006, R), (b, R - .0006), *([(b, .0600), (b + .0005, .0595), (b + .0125, .0595), (b + .0125, .0575 - DI)] if B6 else [(b, .0585 - DI), (b + .0010, .0575 - DI)]), (a - .0012, .0575 - DI)]
    rim = lathe(q, w(0, 0, 0), (0, 1, 0), 96, 'black_paint', closed=True); rb = b + (.0127 if B6 else .0014); rub = lathe([(a - .0014, .0545 - DI), (a - .0014, .0580 - DI), (rb, .0580 - DI), (rb, .0545 - DI)], w(0, 0, 0), (0, 1, 0), 96, 'rubber', closed=True)
    hub = lathe([(a, .0150), (a, .0300), (a - .0040, .0330), (a - .0040, .0520 - DI), (a - .0012, .0530 - DI), (a - .0012, .0548 - DI), (b + .0012, .0548 - DI), (b + .0008, .0540 - DI), (b + .0008, .0512 - DI), (b + .0030, .0500 - DI), (a - .0090, .0480 - DI), (a - .0090, .0350), (a - .0072, .0310), (a - .0072, .0150)], w(0, 0, 0), (0, 1, 0), 96, 'black_paint', closed=True)
    bcut(hub, [cyl(w(x, .1, z), w(x, -.1, z), .0033, 'steel', 14) for x, z in m4]); RA = PULLEY_R_ALT; mk = lambda deg, m: box(w(math.sin(math.radians(deg)) * (RA - .0002), a - .0020, math.cos(math.radians(deg)) * (RA - .0002)), (.0008, .0026, .0014), m, .0001, rot=Matrix.Rotation(math.radians(deg), 3, 'Y'))
    if B6:                                                                                                              # front face of the 1.6's pulley: a ring with arc shaped windows, four with the short nose, eight with the long one
        n = 4 if THIN else 8; arc = lambda c: [(r_ * math.cos(t), r_ * math.sin(t)) for r_, t in [(.0600, c - .245 + .49 * k / 12) for k in range(13)] + [(.0555 + .0045 * math.cos(u), c + .245 + .0045 * math.sin(u) / .0555) for u in [math.pi * k / 8 for k in range(1, 8)]] + [(.0510, c + .245 - .49 * k / 12) for k in range(13)] + [(.0555 - .0045 * math.cos(u), c - .245 - .0045 * math.sin(u) / .0555) for u in [math.pi * k / 8 for k in range(1, 8)]]]
        hub = join([hub, plate([((R - .0012) * math.cos(TAU * k / 96), (R - .0012) * math.sin(TAU * k / 96)) for k in range(96)], .0018, w(0, b - .0010, 0), (1, 0, 0), (0, 0, 1), holes=[[(.0452 * math.cos(TAU * k / 64), .0452 * math.sin(TAU * k / 64)) for k in range(64)]] + [arc(TAU * k / n + TAU / 16) for k in range(n)], material='black_paint', bevel=.0005)])
    part('bk_pulley', rim, rub, hub, mk(0, 'label_white'), mk(10, 'wire_Y'))                                              # two notches: TDC and 10 degrees before it, which passes the pointer first
    part('bk_pulley_plate', disc(a - .0082, .0020, .0285, [(0, 0, .0150)] + [(x, z, .0033) for x, z in m4], 'zinc'), *[bolt(w(x, a - .0092, z), (0, -1, 0), .006, .032, 'zinc_yellow') for x, z in m4])
    h = w(0, yb, 0); part('bk_crank_bolt', cyl(h, h - V((0, .0045, 0)), .0142, 'steel_dark', 40, bevel=.0006), loft([[h - V((0, d, 0)) + V((math.sin(TAU * k / 6), 0, math.cos(TAU * k / 6))) * r for k in range(6)] for d, r in ((.0044, .0121), (.0140, .0121), (.0150, .0110))], 'steel_dark'), cyl(h, h + V((0, .056, 0)), .0067, 'steel_dark', 20, bevel=.0008))
    if YR < 1996: return                                                                                                   # crank position sensor: 1996-97 only
    # crank position sensor on the oil pump's left foot, looking at the projections
    zt = -.0010; tip = .0712 + .0010; c0 = w(tip, W, zt); X = V((1, 0, 0)); body = [cyl(c0, c0 + X * .0035, .0026, 'steel', 16), cyl(c0 + X * .0015, c0 + X * .0240, .0080, 'black_plastic', 32, bevel=.0008), box(c0 + X * .0290 + V((0, -.001, .003)), (.0120, .0150, .0260), 'black_plastic', .0025), box(c0 + X * .0215 + V((0, -.0130, .001)), (.0040, .0160, .0150), 'black_plastic', .0018)]
    br = [plate(round_poly([(.0892, -.0110), (.1092, -.0110), (.1092, .0035), (.0940, .0060), (.0892, .0125)], .002), .0024, w(0, .0028, 0), (1, 0, 0), (0, 0, 1), holes=[(.1025, -.0045, .0034)], material='zinc_yellow', bevel=.0003), box(w(tip + .0182, -.0278, .0015), (.0024, .0622, .0220), 'zinc_yellow', .0006)]
    bcut(br[1], [cyl(c0, c0 + X * .05, .0083, 'steel', 24)])
    wire = tube(smooth_path([c0 + X * .0290 + V((0, -.001, .015)), c0 + V((.031, 0, .028)), c0 + V((.038, 0, .046)), c0 + V((.040, 0, .062))], 8), .0034, 'hose', 12); plug = box(c0 + V((.040, 0, .073)), (.018, .013, .022), 'black_plastic', .002)          # short lead; the car's connector sits on top
    part('bk_crank_sensor', *body, *br, wire, plug, bolt(w(.1025, .0016, -.0045), (0, -1, 0), .006, .014, 'zinc_yellow'), bolt(c0 + X * .0235 + V((0, -.0150, .001)), (1, 0, 0), .006, .012, 'zinc_yellow'))

#END
for me in {o.data for o in PARTS.values()}: me.transform(Matrix.Translation((0, EYN if B6 else EY, 0)))
export('_bk' if ONLY else 'block')
