"""Cylinder head of the 1996-97 BP: casting, valve train, cam cover, timing belt drive, water pump, thermostat, sensors.
Local units here: millimetres; x as on the car, y with cylinder 1 at 75, z above the block's deck. P() turns them into car metres, so the engine may move."""
import os, sys
if int(os.environ.get('CAR_YEAR', 1996)) >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'head_nb.py')).read(), 'head_nb.py', 'exec')); sys.exit(0)          # second generation: head_nb.py
from lib import *
from engine_if import *
from fusion import settle
import json
reset()
_lathe = lathe
def lathe(profile, *a, closed=False, **k):
    """Turned piece; a profile that does not start or end on the axis gets a flat end there, so that every piece is a closed solid."""
    p = list(profile)
    if not closed: p = ([(p[0][0], 0)] if p[0][1] > 1e-7 else []) + p + ([(p[-1][0], 0)] if p[-1][1] > 1e-7 else [])
    if B6 and abs(a[1][1]) == 1: y, s = LY(a[0][1]), a[1][1]; p = [((P(0, y + d * s * 1e3, 0).y - a[0][1]) * s, q) for d, q in p]          # along the engine: closed up like everything else
    return _lathe(p, *a, closed=closed, **k)
S25, C25 = math.sin(math.radians(VALVE_TILT)), math.cos(math.radians(VALVE_TILT))
YO = CYL_Y[0] * 1e3 - 75                       # where the local y = 0 lies on the car
P = lambda x, y, z: V((x / 1e3, (y + YO) / 1e3, DECK_Z + z / 1e3)); LY = lambda y: y * 1e3 - YO
if B6: P = lambda x, y, z: V((x / 1e3, y16((y - 120) / 1e3), DECK_Z + z / 1e3)); LY = lambda y: y18(y) * 1e3 + 120          # y below is written for the 1.8; P closes it up to the 1.6's shorter engine
DY = lambda a, b: P(0, b, 0).y - P(0, a, 0).y if B6 else (b - a) / 1e3                   # way from local y a to b, metres
mm = lambda *a: [v / 1e3 for v in a]
CY = [round(LY(y), 2) for y in CYL_Y]; CX = CAM_X[1] * 1e3; CZ = (CAM_Z - DECK_Z) * 1e3; TOP = (HEAD_TOP_Z - DECK_Z) * 1e3; Z0 = GASKET_T * 1e3
BY = [LY(y) for y in BOLT_Y]; BX = BOLT_X * 1e3
DV = 17.4 if B6 else 18.6                                    # valves stand this far before / behind the cylinder's middle
SIDE = {'in': dict(s=-1, R=16.5, L=101.9, thr=13.7), 'ex': dict(s=1, R=14.0, L=102.0, thr=11.2)}
if B6: SIDE['in'].update(R=15.5, L=105.29, thr=12.7); SIDE['ex'].update(R=13.1, L=105.39, thr=10.4)          # 1990 manual, technical data
SW = .95 if B6 else 1.8                                         # valve seat: its rim outside the valve's edge
CROWN, TIP, SPR = (16.5, 26.0, 69.5) if B6 else (18.0, 27.5, 72.75)          # along the valve axis from the cam's axis: lifter crown, valve tip, spring seat
FIRE = {1: 0, 3: 180, 4: 360, 2: 540}        # crank angle at which each cylinder fires
PEAK = {'in': 473.0, 'ex': 251.0} if B6 else {'in': 471.5, 'ex': 249.0}            # full lift, crank degrees after the cylinder's own firing dead centre (5/48, 56/14 in Mazda's manual)
LIFT = {'in': 8.094, 'ex': 8.600}; HALF = {'in': 233 / 4, 'ex': 250 / 4}; RB = 18.0
if B6: LIFT = {'in': 7.888, 'ex': 7.889}; HALF = {'in': 236 / 4, 'ex': 248 / 4}; RB = 16.5          # lobes 40.888 and 40.889 mm high, 5/51 and 53/15; the 33 mm base circle is an estimate
TC, TG, TS, TF = (CROWN - 18, SPR - 17.1 - 54.15, SPR - 72.75, TIP + SIDE['in']['L'] - 129.4) if B6 else (0, 0, 0, 0)          # moves along the valve axis against the 1.8: lifter, guide, spring seat, valve head
CHX, CHZ, CHR = (18.0, 7.0, 40.4) if B6 else (18.8, 8.7, 42.4)                          # chamber: middle of the valve heads, their height above the deck, radius
CSIDE = 'in' if B6 else 'ex'                                                             # cam that turns the cam angle sensor
XC = -CX if B6 else CX
#     # lobe height minus the 36 mm base circle; half duration in cam degrees
YV = Vector((0, 1, 0))

# ---------------------------------------------------------------- helpers
def va(side, y, t, r=0, up=None):
    """Point on the valve axis, t mm below the cam's axis."""
    s = SIDE[side]['s']; return P(s * CX - s * S25 * t, y, CZ - C25 * t)
def vd(side): return V((-SIDE[side]['s'] * S25, 0, -C25))
def weld(o, d=2e-6):
    apply(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def openedges(o):
    bm = bmesh.new(); bm.from_mesh(o.data); n = sum(len(e.link_faces) != 2 for e in bm.edges); bm.free(); return n
def batches(tools):
    """Joins tools that stand clear of each other, so that one boolean does the work of many."""
    G = []; e = 1e-4
    for t in tools:
        c = [v.co for v in t.data.vertices]; b = [(min(p[i] for p in c) - e, max(p[i] for p in c) + e) for i in range(3)]
        g = next((g for g in G if t['closed'] and g[2] and all(any(b[i][0] > q[i][1] or b[i][1] < q[i][0] for i in range(3)) for q in g[1])), None)
        if g: g[0].append(t); g[1].append(b)
        else: G.append(([t], [b], t['closed']))
    out = []
    for g in G:
        o = g[0][0] if len(g[0]) == 1 else join(g[0], 'tools'); o['closed'] = g[2]; out.append(o)
    return out
def bo(o, tools, op='DIFFERENCE', keep=False):
    """Boolean with the fast manifold solver, the exact one when a piece is not closed. Each piece is welded once only: merging points of a result would open it again."""
    tools = tools if isinstance(tools, (list, tuple)) else [tools]
    for t in [o] + tools:
        if 'closed' not in t: weld(t); t['closed'] = int(not openedges(t))
    if len(tools) > 1 and not keep: tools = batches(tools)
    for t in tools:
        fast = o['closed'] and t['closed']; mod(o, 'BOOLEAN', operation=op, object=t, solver='MANIFOLD' if fast else 'EXACT'); apply(o)
        if not fast: o['closed'] = int(not openedges(o))
        if not keep: bpy.data.objects.remove(t)
    return o
def add(o, *t): return bo(o, list(t), 'UNION')
def sub(o, *t): return bo(o, list(t))
def rod(a, b, r, seg=32, r2=None, material='cast_alu'): return cyl(P(*a), P(*b), r / 1e3, material, seg, r2=None if r2 is None else r2 / 1e3)
def prism(pts, y0, y1, material='cast_alu', bev=0, holes=()):
    """xz outline (mm) pulled along y."""
    return weld(plate([(p[0] / 1e3, p[1] / 1e3) for p in pts], abs(y1 - y0) / 1e3, P(0, (y0 + y1) / 2, 0), (1, 0, 0), (0, 0, 1), [[(q[0] / 1e3, q[1] / 1e3) for q in h] for h in holes], material, bev / 1e3)) if bev else solid2([(p[0], None, p[1]) for p in pts], y0, y1, material)
def solid2(pts, a, b, material='cast_alu'):
    """Closed prism; the None in each point is the pulled axis."""
    k = pts[0].index(None); f = lambda p, v: P(*[v if i == k else c for i, c in enumerate(p)]); return loft([[f(p, a) for p in pts], [f(p, b) for p in pts]], material)
def slab(pts, z0, z1, material='cast_alu', bev=0, holes=(), seg=2):
    """xy outline (mm) pulled along z."""
    if not bev and not holes: return solid2([(p[0], p[1], None) for p in pts], z0, z1, material)
    if B6: pts, holes = [(p[0], DY(0, p[1]) * 1e3) for p in pts], [[(q[0], DY(0, q[1]) * 1e3) for q in h] for h in holes]
    return weld(plate([(p[0] / 1e3, p[1] / 1e3) for p in pts], abs(z1 - z0) / 1e3, P(0, 0, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0), [[(q[0] / 1e3, q[1] / 1e3) for q in h] for h in holes], material, max(bev, .05) / 1e3, seg=seg))
def side(pts, x0, x1, material='cast_alu'): return solid2([(None, p[0], p[1]) for p in pts], x0, x1, material)
def rp(pts, r, n=5): return round_poly(pts, r, n)
def circ(x, y, r, n=32): return [(x + r * math.cos(TAU * k / n), y + r * math.sin(TAU * k / n)) for k in range(n)]
def oval(x, y, a, b, n=10):
    """Slot of half length a (first axis) and half width b."""
    if a < b: return [(q[1] - y + x, q[0] - x + y) for q in oval(x, y, b, a, n)][::-1] if False else [(x + b0 * 1, y + a0) for a0, b0 in ((p[0], p[1]) for p in oval(0, 0, b, a, n))]
    c = a - b; return [(x + c + b * math.cos(t), y + b * math.sin(t)) for t in [math.pi * (k / n - .5) for k in range(n + 1)]] + [(x - c + b * math.cos(t), y + b * math.sin(t)) for t in [math.pi * (k / n + .5) for k in range(n + 1)]]
def offs(pts, d):
    """Outline moved inwards by d (outwards when negative)."""
    n = len(pts); ar = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(n)); sg = 1 if ar > 0 else -1; out = []
    for i in range(n):
        a, b, c = V((*pts[i - 1], 0)), V((*pts[i], 0)), V((*pts[(i + 1) % n], 0)); u, w = (b - a).normalized(), (c - b).normalized(); n1, n2 = V((-u.y, u.x, 0)) * sg, V((-w.y, w.x, 0)) * sg; q = n1 + n2; k = d / max(.35, (1 + n1.dot(n2))); out.append((b.x + q.x * k, b.y + q.y * k))
    return out
def arm(s, y, k, r, g=0, material='cast_alu', seg=22):
    """One arm of a port: a nearly level leg, then a bend round a pivot line under its short side, then straight down the valve's axis. The sections turn round the pivot, so they never fold over each other."""
    xz = lambda x, z: V((x, 0, z)); dA = xz(-25, -6).normalized(); nA = xz(dA.z, -dA.x); dB = xz(-S25, -C25); nB = xz(-C25, S25); A0 = xz(41, 30); B0 = xz(CX, CZ); hA = 11.9 + g; hB = r + g; q = max(.6, 3 - g)
    # pivot: hA + q under the leg's middle line and hB + q outside the valve's axis
    pa, pb = A0 - nA * (hA + q), B0 - nB * (hB + q); d = dA.x * -dB.z + dB.x * dA.z; u = ((pb - pa).x * -dB.z + dB.x * (pb - pa).z) / d; O = pa + dA * u; Y0, Y1 = y + k * (16.4 if B6 else 17.6), y + k * DV; T = []
    x1 = (O - A0).dot(dA); T += [(A0 + dA * -26, y + k * 11.5, 12.5 + g, 12.8 + g, nA), (A0 + dA * -13, y + k * 14.5, 12.6 + g, 12 + g, nA)] + ([(A0 + dA * (x1 * .5), Y0, 12.6 + g, hA, nA)] if x1 > 2 else [])
    an = math.acos(max(-1, min(1, nA.dot(nB))))
    for i in range(8):
        f = i / 7; n = (nA * math.sin((1 - f) * an) + nB * math.sin(f * an)) / math.sin(an); h = hA + (hB - hA) * f; T.append((O + n * (h + q), Y0 + (Y1 - Y0) * f, 12.8 + g + (hB - 12.8 - g) * f, h, n))
    tO = (O - B0).dot(dB); te = (123 if not g else 124) + TF; T.append((B0 + dB * max(te, tO + 2), Y1, hB, hB, nB)); secs = []
    for c, yy, w, h, n in T: secs.append([P(s * (c.x + n.x * b_), yy + a_, c.z + n.z * b_) for a_, b_ in oval(0, 0, max(w, h), h, seg // 2 - 1)])
    return loft(secs, material)
def esweep(path, material='cast_alu', seg=22):
    """Oval tube through [(x, y, z, half width along y, half height)] (mm), closed; path stays near a plane y = constant."""
    pts = smooth_path([p[:3] for p in path], 4); n = len(path) - 1; secs = []
    for i, p in enumerate(pts):
        t = i / 4; k = min(int(t), n - 1); f = t - k; a, b = [path[k][j] + (path[k + 1][j] - path[k][j]) * f for j in (3, 4)]; T = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]); T.y *= .3; T.normalize(); w = T.cross(YV).normalized()
        q = oval(0, 0, a, b, seg // 2 - 1); secs.append([P(*(p + YV * u + w * v)) for u, v in q])
    return loft(secs, material)
def vlathe(side_, y, prof, material='steel', seg=32, closed=False):
    """Turned part on a valve axis; profile [(t, radius)] in mm, t below the cam."""
    return lathe([(t / 1e3, r / 1e3) for t, r in prof], va(side_, y, 0), vd(side_), seg, material, closed=closed)
def _merged(bm):
    """Edges that would not have exactly two faces once points closer than a micrometre are one."""
    c = bm.copy(); bmesh.ops.triangulate(c, faces=c.faces[:]); bmesh.ops.remove_doubles(c, verts=c.verts, dist=1e-6); n = sum(len(e.link_faces) != 2 for e in c.edges); c.free(); return n
def knit(bm):
    """An open edge that passes a corner of its neighbours is split there, so that both sides meet corner to corner again."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)          # as the last step of every part does
    for _ in range(4):
        op = [e for e in bm.edges if len(e.link_faces) == 1]; hit = 0; vs = {v for e in op for v in e.verts} | {v for e in bm.edges if len(e.link_faces) > 2 for v in e.verts}
        for e in op:
            if not e.is_valid: continue
            a, b = e.verts; d = b.co - a.co; best = None
            for v in vs:
                if not v.is_valid or v in (a, b): continue
                k = (v.co - a.co).dot(d) / d.length_squared
                if .001 < k < .999 and (a.co + d * k - v.co).length < 3e-6 and (best is None or abs(k - .5) < abs(best[0] - .5)): best = (k, v)
            if best: n = bmesh.utils.edge_split(e, a, best[0])[1]; bmesh.ops.weld_verts(bm, targetmap={n: best[1]}); hit += 1
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        if not hit: break
    for _ in range(12):
        op = [e for e in bm.edges if len(e.link_faces) == 1]; flaps = {f for e in op for f in e.link_faces if all(len(q.link_faces) != 2 for q in f.edges)}
        if flaps: bmesh.ops.delete(bm, geom=list(flaps), context='FACES'); continue          # single triangles that hang on a closed surface
        new = 0
        for e in op:                                                            # a gap as thin as a hair: two open sides that meet get a triangle
            if len(e.link_faces) != 1: continue
            l = e.link_loops[0]; a, b = l.vert, l.link_loop_next.vert
            for v, o in ((a, b), (b, a)):
                w = next((g.other_vert(v) for g in v.link_edges if g is not e and len(g.link_faces) == 1), None)
                if w and w is not o and (o.co - v.co).cross(w.co - v.co).length < 2e-6 and not bm.faces.get((a, b, w)): bm.faces.new((b, a, w), e.link_faces[0]); new += 1; break
        if not new: break
def close_(*ids):
    for i in ids: bm = bmesh.new(); bm.from_mesh(PARTS[i].data); knit(bm); bm.to_mesh(PARTS[i].data); bm.free(); settle(PARTS[i])
def tidy(o, deg=1.2):
    """Melts the flat slivers that booleans leave. A casting that would come out with holes keeps its slivers instead."""
    apply(o); src = bmesh.new(); src.from_mesh(o.data); bmesh.ops.triangulate(src, faces=[f for f in src.faces if len(f.verts) > 4]); n0 = _merged(src); best = src; vol = src.calc_volume()
    for w in (0, 4e-6, 1.2e-5, 3e-5):                                            # slivers thinner than w are closed up first, when that is what keeps the casting open
        for d in (deg, .4, .1):
            bm = bmesh.new(); bm.from_mesh(o.data)
            if w: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=w); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=w); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(d), verts=bm.verts, edges=bm.edges, use_dissolve_boundaries=False, delimit={'MATERIAL'}); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); n = _merged(bm)
            if (n < n0 or n == n0 and best is src) and abs(bm.calc_volume() - vol) < 2e-4 * abs(vol): best, n0 = bm, n
            if n0 == 0 and best is not src: break
        if n0 == 0 and best is not src: break
    knit(best); best.to_mesh(o.data); best.free(); o.data.validate(); return o
def flatten(pid):
    """Large flat faces keep their own normal, so that no streaks run across them from rounded corners."""
    o = PARTS[pid]; mod(o, 'WEIGHTED_NORMAL', keep_sharp=True, weight=100); apply(o)
def shine(o, test, m='mach_alu'):
    """Machined faces: those for which test(centre in mm, normal) holds get the machined metal."""
    me = o.data; me.materials.append(mat(m)); k = len(me.materials) - 1
    for f in me.polygons:
        c = f.center; q = (c.x * 1e3, LY(c.y), (c.z - DECK_Z) * 1e3)
        if test(q, f.normal): f.material_index = k
    return o
def fb(at, axis, d=8, L=20, m='zinc_yellow'): return bolt(P(*at), axis, d / 1e3, L / 1e3, m)
def lift(side_, phi):
    """Valve lift in mm at cam angle phi (degrees, 0 = nose on the lifter): constant deceleration round the nose, constant acceleration on the flanks."""
    L, h = LIFT[side_], math.radians(HALF[side_]); a = abs(math.radians(phi)); n = 22 if side_ == 'in' else 21; p1 = 2 * L / (n * h); q = n * p1 / (h - p1)
    return 0 if a >= h else L - n * a * a / 2 if a <= p1 else q * (h - a) ** 2 / 2
def dlift(side_, phi): return (lift(side_, phi + .05) - lift(side_, phi - .05)) / math.radians(.1)
def roty(v, deg): return Matrix.Rotation(math.radians(deg), 3, 'Y') @ v

# ---------------------------------------------------------------- cylinder head casting
def rail():
    """Outline of the cover joint, clockwise from the front left as seen from above (front = -y)."""
    y1, y2, y3, y4, y5, y6 = (145, 253, 254, 318, 336, 46) if B6 else (150, 277, 271, 362, 378, 30)
    if not B6:          # 1994-2005, measured on two photos of an open 1996 engine solved together (0.4 mm)
        bos = lambda s, y, x=115.5, o=111.5: [(s * o, y - 15), (s * (x + 1), y - 9.5), (s * (x + 7), y - 5.5), (s * (x + 8.6), y), (s * (x + 7), y + 5.5), (s * (x + 1), y + 9.5), (s * o, y + 15)]
        ends = lambda s, x, y, o=111.5: [(s * o, y - 18), (s * (x + 3), y - 9), (s * (x + 8), y - 3), (s * (x + 8), y + 6), (s * (x + 4), y + 17), (s * (x - 1), 413)]
        R = [(108, -9.5), (117, -7), (123, 4), (123, 14), (119, 21), (111.5, 32)] + bos(1, 152, 114.5) + bos(1, 271.5, 114.5) + ends(1, 116.5, 379)
        Lf = ends(-1, 115.5, 379)[::-1] + bos(-1, 271.5)[::-1] + bos(-1, 152)[::-1] + [(-111.5, 32), (-119, 21), (-123, 14), (-123, 4), (-117, -7), (-108, -9.5)]
        return rp(R + Lf, 3, 3)
    e = [(107, 0), (107, 8), (103, 20), (103, 60)]; bos = lambda s, y: [(s * 103, y - 13), (s * 110, y - 7), (s * 112, y), (s * 110, y + 7), (s * 103, y + 13)]
    R = [(108, 0), (111, 6), (111 if B6 else 108, 30 if B6 else 16), (103, y6)] + bos(1, y1) + bos(1, y2) + [(103, y4), (111, y5), (111, 420)]
    Lf = [(-111, 420), (-111, y5), (-103, y4)] + bos(-1, y3)[::-1] + bos(-1, y1)[::-1] + [(-103, y6 if B6 else 34), (-110, 30 if B6 else 16), (-111, 6), (-108, 0)]
    return rp(R + Lf, 3, 3)
RAIL = rail()
COVER_BOLTS = [(115, 11), (114.5, 152), (114.5, 271.5), (116.5, 379), (-116, 11), (-116, 152), (-115.5, 271.5), (-115.5, 379)]
if B6: COVER_BOLTS = [(106, 20), (107, 145), (107, 253), (106, 350), (-106, 20), (-107, 145), (-107, 254), (-106, 352)]          # from Mazda's drawing of the head from above and photos; the lugs behind the rear ones carry the coils' tray
COVER_MID = [46, 211.5, 384] if B6 else [43, 211.5, 378.5]
WX = 104 if B6 else 111.5                                          # outer face of the cam box's side walls
IN_UP = [30, 120.5, 211.5, 302.5, 393]; EX_UP = [52, 147.5, 275.5, 371]; EX_LO = [52, 108, 211.5, 315, 371]
def port(kind, y, g=0):
    """Tools for one cylinder's port: trunk and two arms to the valve throats; g = wall added round it."""
    q = SIDE[kind]; s = q['s']; r = q['thr']; o = []; T = SPR + TIP - TIP
    xf, zf, a, b = (84, 38, 25, 15) if kind == 'in' else (82, 43.5, 23, 15); e = 0 if g else 3
    o.append(esweep([(s * (xf + e), y, zf, a + g, b + g), (s * 74, y, zf - 1.2 if kind == 'in' else 41, a + g, b + g), (s * 62, y, 35.6, a + 2 + g, 13.2 + g), (s * 54, y, 33.6, a + 1 + g, 12 + g)]))
    for k in (-1, 1):
        o.append(arm(s, y, k, r, g))
        if not g: o.append(vlathe(kind, y + k * DV, [(118 + TF, 0), (118 + TF, r), (131.5 + TF, r), (131.5 + TF, 0)], 'cast_alu', 28))
    return o
def chamber(y, g=0):
    z = lambda x: CHZ + g + (CHX - abs(x)) * S25 / C25; X0 = CHX + (CHZ + g + 3) * C25 / S25
    a = prism([(-X0, -3), (X0, -3), (6, z(6)), (-6, z(6))], y - 60, y + 60); bo(a, rod((0, y, -4), (0, y, 45), CHR + g, 56 if not g else 32), 'INTERSECT'); return a
def casting():
    XM = lambda pts: [(-x, z) for x, z in pts][::-1] if B6 else pts          # the sensor's seat stands on the other side on the 1.6
    wait = []                                # cuts and additions are gathered and done together
    def do(op):
        if wait and wait[0][0] != op: bo(h, [t for w in wait for t in w[1]], wait[0][0]); wait.clear()
    def add(o, *t): do('UNION'); wait.append(('UNION', t))
    def sub(o, *t): do('DIFFERENCE'); wait.append(('DIFFERENCE', t))
    dk = [(x * 1e3, LY(y) + (-6 if LY(y) < 30 else 0)) for x, y in DECK_OUTLINE]
    h = slab(rp(dk, 3, 3), Z0, 16)
    low = [(-66, Z0), (66, Z0), (69, 30), (73, 66), (78, 76), (-78, 76), (-73, 66), (-69, 30)]
    up = [(-73, 60), (73, 60), (78, 74), *([(100, 88), (104, 97), (104, 128), (-104, 128), (-104, 97), (-100, 88)] if B6 else [(98, 87), (104, 97), (104.5, 111), (WX, 127.5), (WX, 128), (-WX, 128), (-WX, 127.5), (-104.5, 111), (-104, 97), (-98, 87)]), (-78, 74)]
    add(h, prism(low, 13.5, 410.5), prism(up, .6, 419.4 if B6 else 412.6), slab(RAIL, 121 if B6 else 127, TOP)); add(h, *([] if B6 else [rod((x, y, 116), (x, y, 128), 7.6, 24, 4.5) for x, y in COVER_BOLTS if x > 0 or y < 20]))
    for y in CY:         # manifold faces with their stud bosses
        add(h, side(rp([(y - 34, 14), (y + 34, 14), (y + 34, 62), (y - 34, 62)], 20, 6), -84, -50), side(rp([(y - 31, 20), (y + 31, 20), (y + 31, 67), (y - 31, 67)], 20, 6), 50, 82), rod((-84, y, 11), (-50, y, 11), 8.5, 24), side([(y - 8.5, 11), (y + 8.5, 11), (y + 11, 25), (y - 11, 25)], -84, -50))
    for y in IN_UP: add(h, rod((-84, y, 66), (-50, y, 66), 9, 24))
    for y in EX_UP: add(h, rod((82, y, 67.5), (50, y, 67.5), 9, 24))
    for y in EX_LO: add(h, rod((82, y, 19.5), (50, y, 19.5), 9, 24))
    for y in (120.5, 211.5, 302.5): add(h, *[prism([(e * x, z) for x, z in ((66, 48), (72, 48), (103, 90), (103, 100), (66, 100))], y - 2.6, y + 2.6) for e in (-1, 1)])
    # cam box
    CW = WX - 6.5; cav = [(-CW, TOP + 5), (CW, TOP + 5), *([(CW, 105)] if B6 else [(CW, 127), (98, 111), (98, 102)]), (92, 95), (69, 75), (62, 66), (-62, 66), (-69, 75), (-92, 95), *([(-CW, 105)] if B6 else [(-98, 102), (-98, 111), (-CW, 127)])]
    sub(h, prism(cav, 21, 404))
    if not B6:          # behind the front wall the box is open on both sides of the neck that carries the middle of the gasket (photo of an open 1996 head)
        sub(h, *[slab([(s * 14, 1), (s * 42, 1), (s * 42, 24), (s * 12, 24)], 76, TOP + 5) for s in (-1, 1)]); add(h, slab([(-12, 1), (12, 1), (11, 60), (-11, 60)], 112, TOP))
    # inside: lifter blocks, cam towers, plug wells, bolt bosses, cover posts
    for y in CY:
        for k, q in SIDE.items():
            s = q['s']; f = lambda t, w: (s * (CX - S25 * t) + w * C25, CZ - C25 * t - s * w * S25 * 1)
            blk = [f(23, -19), f(23, 19), f(80, 19), f(80, -19)]; add(h, prism(rp(blk, 2.5, 3), y - DV - 18.8, y + DV + 18.8))
            add(h, prism(rp([(s * CX - 23, CZ), (s * CX + 23, CZ), (s * CX + 23, 90), (s * CX - 24, 70), (s * CX + 24 - 24, 66)] if s > 0 else [(s * CX - 23, CZ), (s * CX + 23, CZ), (s * CX + 24, 70), (s * CX, 66), (s * CX - 23, 90)], 1.5, 2), y - 8, y + 8))
        add(h, rod((0, y, 40), (0, y, TOP), 17.6, 40, 16))
        add(h, side([(y - 4, 86), (y + 4, 86), (y + 4, 113), (y - 4, 113)], -50, 50))
    for x, y in [(p[0] * 1e3, LY(p[1])) for p in HEAD_BOLTS]: add(h, rod((x, y, 45), (x, y, 73), 13.5, 28))
    for y in COVER_MID: add(h, rod((0, y, 60), (0, y, TOP), 7.5, 24, 6.8))
    add(h, side([(.7, TOP - 12), (62, TOP - 12), (62, TOP), (.7, TOP)], -8.5, 8.5), side([(368, 60), (412, 60), (412, 76), (368, 76)], -4, 4), prism([(-34, 60), (34, 60), (24, TOP), (-24, TOP)], .7, 6))
    for a, b in ((0, 1), (2, 3)): add(h, *[side([(CY[a], 60), (CY[b], 60), (CY[b], 127), (CY[a], 127)], *sorted((e * 11.5, e * 15.5))) for e in (-1, 1)])
    for s in (-1, 1): add(h, prism([(s * CX - 30, 66), (s * CX + 28 * s + (0 if s > 0 else -0) if s > 0 else s * CX + 30, 66), (s * CX + 30, CZ), (s * CX - 30, CZ)] if s < 0 else [(s * CX - 30, 66), (s * CX + 28, 66), (s * CX + 30, CZ), (s * CX - 30, CZ)], .6, 21.5))
    add(h, prism(XM([(CX - 33, 82), (CX + 28, 82), (CX + 36, 96), (CX + 36, CZ), (CX - 36, CZ), (CX - 36, 96)]), 397, 424), rod((XC, 397, CZ), (XC, 424, CZ), 30, 40))
    sub(h, solid2([(XC - 45, None, CZ), (XC + 45, None, CZ), (XC + 45, None, 170), (XC - 45, None, 170)], 397, 430))          # its upper half is a cap
    # front: pads for the seal plate, water outlet to the thermostat
    add(h, prism(rp([(-24, 4), (30, 4), (30, 52), (-24, 52)], 14, 5), -.5, 20)); [add(h, rod((x, -.5, z), (x, 20, z), 8, 20)) for x, z in SEAL_BOLTS]
    # rear: water outlet flange, sensor bosses, coil bracket and hanger bosses
    add(h, prism(rp([(8, 8), (56, 8), (56, 60), (8, 60)], 14, 5), 405, 416), rod((-14, 405, 34), (-14, 417, 34), 11, 24), rod((-42, 405, 36), (-42, 417, 36), 10, 24)); [add(h, rod((x, 400, z), (x, 420.6, z), 8.5, 24)) for x, z in COIL_BOSS]; add(h, rod((101, 27, 112), (HX - 2.4, 27, 112), 10, 24), rod((-101, 399, 112), (2.4 - HX, 399, 112), 10, 24))
    # ---- cuts
    for y in CY:
        for k in SIDE: sub(h, *port(k, y))
        sub(h, chamber(y), rod((0, y, 5), (0, y, 40), 6.9, 28), rod((0, y, 33.6), (0, y, 150), 11.5, 32))
        for k, q in SIDE.items():
            for e in (-1, 1):
                yy = y + e * DV; R = q['R']
                sub(h, vlathe(k, yy, [(0, 0), (0, 15.03), (47, 15.03), (47, 15.4), (SPR, 15.4), (SPR, 0)], 'cast_alu', 28), vlathe(k, yy, [(SPR - 2.75, 0), (SPR - 2.75, 5.5), (115, 5.5), (115, 0)], 'cast_alu', 20), vlathe(k, yy, [(q['L'] + TIP - 9, 0), (q['L'] + TIP - 9, R + SW), (q['L'] + TIP + 4, R + SW), (q['L'] + TIP + 4, 0)], 'cast_alu', 28))
                sub(h, rod((q['s'] * CX, yy - 11.5, CZ), (q['s'] * CX, yy + 11.5, CZ), 27.6, 28))
    for x, y in [(p[0] * 1e3, LY(p[1])) for p in HEAD_BOLTS]: sub(h, rod((x, y, -2), (x, y, 90), 6.3, 24))
    for x, y in DOWELS: sub(h, rod((x * 1e3, LY(y), -2), (x * 1e3, LY(y), 6.6), 8.35, 24))
    for s in (-1, 1): sub(h, rod((s * CX, -15, CZ), (s * CX, 9.2, CZ), 24, 40), rod((s * CX, 5, CZ), (s * CX, 409, CZ), 13, 32), rod((s * CX, 21.4, CZ), (s * CX, 29, CZ), 20, 32))
    sub(h, rod((XC, 396, CZ), (XC, 430, CZ), 23.5, 40))
    for s in (-1, 1): sub(h, prism([(s * CX - 30.1, CZ), (s * CX + 30.1, CZ), (s * CX + 30.1, 140), (s * CX - 30.1, 140)], -14, 21.3))          # room for the front caps
    for s in (-1, 1): sub(h, *[rod((s * CX + e * (21.5 if y == 15 else 18.2), y, CZ - 21), (s * CX + e * (21.5 if y == 15 else 18.2), y, CZ + 3), 3.55, 12) for y in [15] + CY for e in (-1, 1)])
    # coolant jacket: what is left of a box after walls round ports, chambers, bolts, plugs, guides
    j = slab([(-57, 23), (57, 23), (57, 400), (-57, 400)], 10, 49); W = []
    for y in CY:
        for k, q in SIDE.items():
            W += port(k, y, 4.2)
            for e in (-1, 1): W += [vlathe(k, y + e * DV, [(38, 0), (38, 20), (SPR + 5, 20), (SPR + 5, 0)], 'cast_alu', 18), vlathe(k, y + e * DV, [(70, 0), (70, 9.5), (118, 9.5), (118, 0)], 'cast_alu', 14)]
        W += [chamber(y, 6), rod((0, y, 5), (0, y, 70), 16, 18)]
    W += [rod((p[0] * 1e3, LY(p[1]), 0), (p[0] * 1e3, LY(p[1]), 70), 11, 16) for p in HEAD_BOLTS] + [rod((p[0] * 1e3, LY(p[1]), 0), (p[0] * 1e3, LY(p[1]), 70), max(p[2:]) * 500 + 4, 20) for p in DRAINS]
    bo(j, W); sub(h, j)
    for x, y, a, b in WATER: sub(h, slab(oval(x * 1e3, LY(y), b * 500, a * 500, 6), -2, 13))
    for x, y, a, b in DRAINS: sub(h, slab(oval(x * 1e3, LY(y), b * 500, a * 500, 6), -2, 95))
    sub(h, rod((OIL_FEED[0] * 1e3, LY(OIL_FEED[1]), -2), (OIL_FEED[0] * 1e3, LY(OIL_FEED[1]), 60), 2.5, 12))
    sub(h, rod((3, -5, 28), (3, 30, 28), 16.5, 32), rod((32, 395, 34), (32, 420, 34), 17, 32), rod((-14, 395, 34), (-14, 420, 34), 6, 16), rod((-42, 395, 36), (-42, 420, 36), 5, 16))
    # injector bores and threads
    for y in CY:
        a = V((-.60, 0, .80) if INJ_LEAN else (-.53, 0, .85)); a.normalize(); c = V((-80, y, 53.5)); sub(h, *([rod((-100, y, 64), (-66, y, 34), 5.2, 20)] if B6 else [rod(c - a * 12, c + a * 40, 7, 24), rod(c - a * 26, c, 4.6, 16), rod(c + a * 14, c + a * 74, 11.4, 24)]))          # the 1.6's injectors sit in the manifold: only a groove for the jet
        sub(h, rod((-86, y, 11), (-66, y, 11), 3.4, 12))
    for y in IN_UP: sub(h, rod((-86, y, 66), (-66, y, 66), 3.4, 12))
    for y in EX_UP: sub(h, rod((84, y, 67.5), (64, y, 67.5), 3.4, 12))
    for y in EX_LO: sub(h, rod((84, y, 19.5), (64, y, 19.5), 3.4, 12))
    for x, y in COVER_BOLTS + [(0, y) for y in COVER_MID]: sub(h, rod((x, y, 112), (x, y, 140), 3.05, 12))
    if COIL97: add(h, rod((-52, 405, 76.5), (-52, 420.6, 76.5), 8.5, 24)); sub(h, rod((-52, 408, 76.5), (-52, 430, 76.5), 3.4, 12))          # for the bracket's lower bolt; it begins behind the pocket of head bolt 9
    for x, z in COIL_BOSS: sub(h, rod((x, 408, z), (x, 430, z), 3.4, 12))
    for x, z in SEAL_BOLTS: sub(h, rod((x, -5, z), (x, 14, z), 2.6, 12))
    do(''); return h
INJ_LEAN = int(os.environ.get('CAR_YEAR', 1996)) >= 1994          # lean of the injectors by photos of 1996-97 and of a 2004 turbo engine
COIL97 = 1994 <= int(os.environ.get('CAR_YEAR', 1996)) < 1999          # 1994-97: one tab behind the cam cover and a boss low on the rear face hold the coils' bracket
COIL_BOSS = ((62, 78),) if B6 else ((-84, 112), (-20, 118))                             # threads for the coils' holder in the rear face (x, z)
HX = 114.6 if B6 else 125.2                                        # middle of the lifting eyes' plate
SEAL_BOLTS = [(-59, 42), (52, 42), (-88, 86), (92, 86)]

def build_head():
    h = tidy(casting(), 1.8); shine(h, lambda c, n: (abs(n.z) > .99 and (c[2] < Z0 + .1 or abs(c[2] - TOP) < .1 or abs(c[2] - CZ) < .1 or abs(c[2] - 73) < .1)) or (abs(n.x) > .99 and (abs(c[0] + 84) < .1 or abs(c[0] - 82) < .1)) or (abs(n.y) > .99 and (c[1] < 0 or c[1] > 415.9)))
    print('head casting: open edges', openedges(h)); part('hd_head', h, smooth=32)
    # head gasket
    dk = [(x * 1e3, LY(y)) for x, y in DECK_OUTLINE]; holes = [circ(0, y, GASKET_BORE * 500 + 1.6, 48) for y in CY] + [circ(p[0] * 1e3, LY(p[1]), 8.4 if p in DOWELS else 6.6, 24) for p in HEAD_BOLTS] + [oval(x * 1e3, LY(y), b * 460, a * 460, 6) for x, y, a, b in WATER] + [oval(x * 1e3, LY(y), b * 500, a * 500, 6) for x, y, a, b in DRAINS] + [circ(OIL_FEED[0] * 1e3, LY(OIL_FEED[1]), 5.4, 16)]
    part('hd_head_gasket', slab(rp(dk, 2, 3), 0.05, Z0 - .05, 'gasket', .05, holes, 1), *[ring(P(0, y, Z0 / 2), (0, 0, 1), GASKET_BORE / 2 + .0019, GASKET_BORE / 2, .00115, 'steel', 48, .0002) for y in CY])
    # head bolts
    x, y = HEAD_BOLTS[0][0] * 1e3, LY(HEAD_BOLTS[0][1])
    prof = [(0, 0), (0, 5.2), (1, 5.5), (45, 5.5), (45.5, 4.9), (134, 4.9), (134, 9.5), (136.4, 9.5), (136.4, 8.6), (146, 8.6), (147, 8), (147, 5), (142, 5), (142, 0)]
    b = lathe([(a / 1e3, r / 1e3) for a, r in prof], P(x, y, 75.8 - 134), (0, 0, 1), 20, 'steel_dark')
    for k in range(12): t = TAU * k / 12; bpy.context.view_layer.update(); b = join([b, box(P(x + 8.6 * math.cos(t), y + 8.6 * math.sin(t), 83.2), (.0016, .0016, .009), 'steel_dark', 0, 1, rot=Matrix.Rotation(t, 3, 'Z'))])
    w = ring(P(x, y, 74.4), (0, 0, 1), .0110, .0058, .0027, 'steel', 32, .0004); part('hd_head_bolt_1', b); part('hd_head_washer_1', w)
    for i, p in enumerate(HEAD_BOLTS[1:], 2): M = Matrix.Translation((p[0] - x / 1e3, p[1] - HEAD_BOLTS[0][1], 0)); same(f'hd_head_bolt_{i}', 'hd_head_bolt_1', M); same(f'hd_head_washer_{i}', 'hd_head_washer_1', M)

# ---------------------------------------------------------------- valves, springs, lifters
def build_valves():
    y0 = CY[0] - DV
    for k, q in SIDE.items():
        R, L, tb = q['R'], q['L'], TIP + q['L']; f = lambda *p: [(TIP + a, r) for a, r in p]
        tul = [(L - 26 + 20 * u, 2.99 + (R - 2.6 - 2.99) * (1 - math.sqrt(max(0, 1 - u ** 2.6))) ** 1.25) for u in [j / 10 for j in range(11)]]
        v = vlathe(k, y0, f((0, 0), (0, 2.5), (.5, 2.98), (4.2, 2.98), (4.5, 2.35), (5.6, 2.35), (5.9, 2.98), (40, 2.98), *tul, (L - 3.4, R - 2.4), (L - 1.1, R), (L - .3, R), (L, R - .4), (L, R * .55), (L - .5, R * .5), (L - .5, 0)), 'steel' if k == 'in' else 'steel_dark', 28)
        P_ = {'valve': v}
        P_['seat'] = vlathe(k, y0, [(tb - 9, R - 2.8), (tb - 3.7, R - 2.8), (tb - 3.35, R - 2.35), (tb - 1.4, R - .4), (tb - .7, R + .4), (tb - .7, R + SW), (tb - 9, R + SW)], 'steel_dark', 28, True)
        P_['guide'] = vlathe(k, y0, [(54.15 + TG, 3.02), (54.15 + TG, 4.6), (55 + TG, 5.1), (57 + TG, 5.1), (57.4 + TG, 4.6), (59 + TG, 4.6), (59.4 + TG, 5.5), (72 + TS, 5.5), (97, 5.5), (99.5, 4.4 if k == 'in' else 5.5), (99.5, 3.02)], 'brass', 24, True)
        P_['guide_clip'] = ring(va(k, y0, 72.2 + TS), vd(k), .0066, .0054, .0011, 'steel', 16, .0003)
        P_['seal'] = join([vlathe(k, y0, [(t + TG, r) for t, r in ((52.1, 3.05), (52.1, 4.6), (53.2, 5.8), (56, 6.6), (60, 6.7), (62.6, 6.7), (62.6, 5.15), (57.2, 5.15), (54, 4.0))], 'rubber', 20, True), vlathe(k, y0, [(58 + TG, 6.65), (58 + TG, 7.1), (62.8 + TG, 7.1), (62.8 + TG, 6.65)], 'steel', 20, True), ring(va(k, y0, 53.9 + TG), vd(k), .0067, .0054, .0012, 'steel', 18, .0004)] + ([] if k == 'in' else [ring(va(k, y0, 57 + TG), vd(k), .0070, .0060, .0008, 'rubber', 18, .0002)]))
        P_['spring_seat'] = vlathe(k, y0, [(SPR - 1.0, 6.7), (SPR - 2.3, 7.6), (SPR - 2.3, 8.3), (SPR - 1.05, 8.6), (SPR - 1.05, 13.8), (SPR - .02, 13.8), (SPR - .02, 6.7)], 'steel', 24, True)
        # spring wound closer near the head
        n = 7 * 14; r = 10.65; wd = 3.6; t0, t1 = SPR - 41.0 if B6 else 32.25, SPR - 1.05; pts = []; a, u, w = (vd(k), YV, vd(k).cross(YV))
        for i in range(n + 1):
            z = i / n; c = 7 * z; m = min(1, max(0, (c - 1) / 5)); m = m + .13 * math.sin(math.pi * m); ad = wd * .92 * min(1, c) + wd * .92 * max(0, c - 6); t = t0 + wd / 2 + ad + (t1 - t0 - wd - 2 * .92 * wd) * m; pts.append(va(k, y0, t) + (u * math.cos(TAU * c) + w * math.sin(TAU * c)) * r / 1e3)
        P_['spring'] = tube(pts, wd / 2e3, 'spring_paint', 8)
        P_['retainer'] = vlathe(k, y0, [(27.85, 5.75), (27.85, 7.6), (28.2, 8.2), (28.2, 8.8), (26.85, 9.4), (26.85, 12.6), (28.45, 12.6), (28.45, 8.8), (35.0, 8.4), (35.7, 7.2), (35.7, 4.4)] if B6 else [(29.6, 5.6), (29.6, 7.6), (30.6, 8.6), (30.6, 12.6), (32.2, 12.6), (32.2, 8.7), (36.5, 8.4), (37.2, 7.2), (37.2, 4.4)], 'steel', 28, True)
        hk = vlathe(k, y0, [(t + TC, r) for t, r in ((30.2, 3.02), (30.2, 5.4), (36.8, 4.35), (36.8, 3.02), (33.3, 3.02), (33.1, 2.45), (32.1, 2.45), (31.9, 3.02))], 'steel_dark', 24, True)
        c = va(k, y0, 33.5 + TC); bm = bmesh.new(); bm.from_mesh(hk.data); g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c + YV * .00025, plane_no=YV, clear_inner=True); ed = [e for e in g['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]; bmesh.ops.contextual_create(bm, geom=ed) if ed else None; bm.to_mesh(hk.data); bm.free(); fix_normals(hk); P_['keeper'] = hk
        P_['lifter'] = join([vlathe(k, y0, [(CROWN + .05, 0), (CROWN + .12, 12), (CROWN + .5, 14.4), (CROWN + 1.1, 14.97), *[(t + TC, r) for t, r in ((28.6, 14.97), (28.9, 14.55), (31.6, 14.55), (31.9, 14.97), (43.4, 14.97), (44, 14.5), (44, 13.4), (21.6, 13.4), (21, 12.6), (21, 9), (25.2, 9), (25.8, 8.4), (25.8, 6.3))], (TIP, 6.1), (TIP, 0)], 'steel_polished', 28)])
        names = {'valve': 'valve', 'seat': 'seat', 'guide': 'guide', 'guide_clip': 'guide_clip', 'seal': 'seal', 'spring_seat': 'spring_seat', 'spring': 'spring', 'retainer': 'retainer', 'keeper': 'keeper', 'lifter': 'lifter'}
        first = f'{k}_1a'
        for a_, o in P_.items():
            pid = f'hd_{a_}_{first}' + ('1' if a_ == 'keeper' else ''); part(pid, o)
            for ci in range(4):
                for e, l in ((-1, 'a'), (1, 'b')):
                    M = Matrix.Translation((0, DY(y0, CY[ci] + e * DV) if B6 else (CY[ci] + e * DV - y0) / 1e3, 0)); i = f'{k}_{ci + 1}{l}'
                    if a_ == 'keeper':
                        turn = Matrix.Translation(c) @ Matrix.Rotation(math.pi, 4, vd(k)) @ Matrix.Translation(-c)
                        if i != first: same(f'hd_keeper_{i}1', pid, M)
                        same(f'hd_keeper_{i}2', pid, M @ turn)
                    elif i != first: same(f'hd_{a_}_{i}', pid, M)

# ---------------------------------------------------------------- camshafts, caps, seals
CAP_W = 15; CAP_B = 18.2; FRONT_CAP = (.7, 21)
def outward(o):
    """Turns a closed body round if its faces look inwards."""
    me = o.data; me.calc_loop_triangles(); v = [x.co for x in me.vertices]; q = v[0]
    if sum((v[a] - q).dot((v[b] - q).cross(v[c] - q)) for a, b, c in (t.vertices for t in me.loop_triangles)) < 0: me.flip_normals()
    return o
def build_cams():
    for k, q in SIDE.items():
        s = q['s']; x = s * CX; a0 = P(x, 0, CZ); d = vd(k); end = 404 if k == CSIDE else 398
        J = [(17, 0), (15.5, 5.06), (-8, 5.06), (-8, 15.8), (-7, 16.95), (8.8, 16.95), (9.2, 14.8), (9.4, 12.96), (20.9, 12.96), (21.2, 19.2), (24.4, 19.2), (24.8, 12.2)]
        for y in CY: J += [(y - 9, 12.2), (y - 8.6, 12.96), (y + 8.6, 12.96), (y + 9, 12.2)]
        J += [(end - 1, 12.2), (end, 11.4), (end, 0)]; o = [lathe([(p / 1e3, r / 1e3) for p, r in J], a0, (0, 1, 0), 40, 'steel_dark')]
        hx = [(14.6 * math.cos(TAU * i / 6), 14.6 * math.sin(TAU * i / 6)) for i in range(6)]; o.append(prism([(x + a, CZ + b) for a, b in rp(hx, 1, 2)], 113, 126, 'steel_dark', .6))
        for c in range(4):
            pk = PEAK[k] + FIRE[c + 1]; nose = roty(d, -pk / 2)
            for e in (-1, 1):
                yc = CY[c] + e * (DV + (2.2 if B6 else 1)); pts = []
                for i in range(80):
                    th = 360 * i / 80 - 180; h, dh = RB + lift(k, th), dlift(k, th); n = roty(nose, th); t = roty(nose, th + 90); pts.append((n * h + t * dh) / 1e3)
                f = lambda yy, sc: [P(x, yy, CZ) + p * sc for p in pts]
                o.append(outward(loft([f(yc - 6.6, .97), f(yc - 6, 1), f(yc + 6, 1), f(yc + 6.6, .97)], 'steel_polished')))
        if k == CSIDE: o[0] = sub(o[0], box(P(x, end, CZ), (.032, .012, .0055), 'steel_dark', 0))          # slot that turns the cam angle sensor
        o.append(cyl(P(x, -8, CZ + 11), P(x, -20, CZ + 11), .0025, 'steel', 14, bevel=.0004)); part(f'hd_cam_{k}', *o, smooth=30)
        part(f'hd_cam_seal_{k}', lathe([(p / 1e3, r / 1e3) for p, r in [(.8, 24), (8.6, 24), (8.6, 22.6), (2.6, 22.6), (2.6, 19), (4.4, 17), (3.2, 17.05), (1.6, 18.6), (.8, 18.8)]], a0, (0, 1, 0), 48, 'rubber', closed=True), ring(P(x, 3.6, CZ), (0, 1, 0), .0205, .0188, .0014, 'steel', 48, .0004))
    # caps: five on each cam; 1 is the wide front cap round the oil seal
    for k, q in SIDE.items():
        x = q['s'] * CX
        def cap(y0, y1, r, hw, boss):
            top = [(x + r * math.cos(t), CZ + r * math.sin(t)) for t in [math.pi * i / 16 for i in range(17)]]; o = prism(top + [(x - hw, CZ + 9), (x - hw, CZ + .03), (x + hw, CZ + .03), (x + hw, CZ + 9)] if False else [(x + hw, CZ + .03), (x + hw, CZ + 9.5)] + [p for p in top if abs(p[0] - x) < hw - 1 and p[1] > CZ + 9.5] + [(x - hw, CZ + 9.5), (x - hw, CZ + .03)], y0, y1)
            return o
        fr = cap(*FRONT_CAP, 29, 30, 0); sub(fr, rod((x, -5, CZ), (x, 9.2, CZ), 24, 48), rod((x, 0, CZ), (x, 30, CZ), 13.03, 40)); bl = []
        for e in (-1, 1): add(fr, rod((x + e * 21.5, 15, CZ + .03), (x + e * 21.5, 15, CZ + 17), 6.4, 24)); sub(fr, rod((x + e * 21.5, 15, CZ - 2), (x + e * 21.5, 15, CZ + 30), 3.55, 16))
        sub(fr, rod((x, -5, CZ), (x, 9.2, CZ), 24, 48), rod((x, 0, CZ), (x, 30, CZ), 13.03, 40)); part(f'hd_cam_cap_{k}_1', shine(fr, lambda c, n: abs(n.y) > .99 or n.z < -.99))
        y = CY[0]; c2 = prism(rp([(x - 22.8, CZ + .03), (x + 22.8, CZ + .03), (x + 22.8, CZ + 15), (x + 13, CZ + 16.5), (x + 9.5, CZ + 19.5), (x - 9.5, CZ + 19.5), (x - 13, CZ + 16.5), (x - 22.8, CZ + 15)], [0, 0, 2.5, 4, 3, 3, 4, 2.5], 4), y - CAP_W / 2, y + CAP_W / 2)
        add(c2, *[rod((x + e * CAP_B, y, CZ + 6), (x + e * CAP_B, y, CZ + 17), 5.6, 24, 6.4) for e in (-1, 1)]); sub(c2, rod((x, 0, CZ), (x, 200, CZ), 13.03, 32), *[rod((x + e * CAP_B, y, CZ - 2), (x + e * CAP_B, y, CZ + 30), 3.55, 14) for e in (-1, 1)])
        ar = plate([(-.0042, -.0035), (.0042, -.0035), (0, .0045)], .0008, P(x, y, CZ + 19.6), (-1, 0, 0), (0, -1, 0), material='cast_alu', bevel=.0002); mark = text(('I' if k == 'in' else 'E'), P(x + 6.5, y, CZ + 19.5), .005, (1, 0, 0), (0, 1, 0), .0003, 'cast_alu')
        part(f'hd_cam_cap_{k}_2', shine(c2, lambda c, n: abs(n.y) > .99 or n.z < -.99), ar, mark)
        for i in (1, 2, 3): same(f'hd_cam_cap_{k}_{i + 2}', f'hd_cam_cap_{k}_2', Matrix.Translation((0, DY(CY[0], CY[i]), 0)))
    n = 0; src = None
    for k, q in SIDE.items():
        for i, y in enumerate([15] + CY, 1):
            for e, l in ((-1, 'r'), (1, 'l')):
                pid = f'hd_cam_cap_bolt_{k}_{i}_{l}'; at = (q['s'] * CX + e * (21.5 if i == 1 else CAP_B), y, CZ + 17)
                if src is None: src = (pid, at); part(pid, fb(at, (0, 0, 1), 7, 35, 'steel_dark'))
                else: same(pid, src[0], Matrix.Translation(P(*at) - P(*src[1])))
    # cap over the seat of the cam angle sensor
    t = [(XC + 36, CZ + .03), (XC + 36, CZ + 13)] + [(XC + 30 * math.cos(a), CZ + 30 * math.sin(a)) for a in [math.radians(38 + 104 * i / 14) for i in range(15)]] + [(XC - 36, CZ + 13), (XC - 36, CZ + .03)]
    c = prism(t, 397, 424); add(c, *[rod((XC + e * 29.5, 416, CZ + .03), (XC + e * 29.5, 416, CZ + 21), 8.4, 24) for e in (-1, 1)]); sub(c, rod((XC, 390, CZ), (XC, 430, CZ), 23.5, 48), *[rod((XC + e * 29.5, 416, CZ - 1), (XC + e * 29.5, 416, CZ + 40), 4.2, 16) for e in (-1, 1)]); part('hd_cas_cap', shine(c, lambda c, n: abs(n.y) > .99))
    part('hd_cas_cap_bolt_l', fb((XC + 29.5, 416, CZ + 21), (0, 0, 1), 8, 35)); same('hd_cas_cap_bolt_r', 'hd_cas_cap_bolt_l', Matrix.Translation((-.059, 0, 0)))

# ---------------------------------------------------------------- belt drive
RC, RK, PIT, NB = 46 * 8 / TAU, 23 * 8 / TAU, 8.0, 145
KZ = (CRANK[1] - DECK_Z) * 1e3; BY0, BY1 = LY(TIMING_BELT_Y - TIMING_BELT_W / 2), LY(TIMING_BELT_Y + TIMING_BELT_W / 2); BM = (BY0 + BY1) / 2
BACK = 1.4                                   # belt's back above its pitch line
def loop(circles):
    """Belt line round [(x, z, radius, +1 inside / -1 pressing on the back)]: runs [(angle, start, end)] and length."""
    n = len(circles); T = []; L = 0; seg = []
    for i in range(n):
        x1, z1, r1, s1 = circles[i]; x2, z2, r2, s2 = circles[(i + 1) % n]; D = math.hypot(x2 - x1, z2 - z1); t = math.atan2(z2 - z1, x2 - x1) - math.asin((r2 * s2 - r1 * s1) / D); nx, nz = -math.sin(t), math.cos(t); T.append((t, (x1 - nx * r1 * s1, z1 - nz * r1 * s1), (x2 - nx * r2 * s2, z2 - nz * r2 * s2)))
    for i in range(n):
        t, a, b = T[i]; l = math.dist(a, b); seg.append(('l', a, b, l)); L += l; x, z, r, s = circles[(i + 1) % n]; w = ((T[(i + 1) % n][0] - t) * s) % TAU; w = 0 if w > 6.2 else w; seg.append(('a', (x, z), r, s, t, w)); L += w * r
    return seg, L
def along(seg, s):
    """(x, z, outward normal) at length s of the belt line."""
    for g in seg:
        l = g[3] if g[0] == 'l' else g[2] * g[5]
        if s <= l + 1e-9:
            if g[0] == 'l': f = s / l; dx, dz = (g[2][0] - g[1][0]) / l, (g[2][1] - g[1][1]) / l; return g[1][0] + dx * s, g[1][1] + dz * s, dz, -dx
            (x, z), r, sg, t, w = g[1], g[2], g[3], g[4], g[5]; a = t + sg * s / r; nx, nz = math.sin(a), -math.cos(a); return x + nx * r * sg, z + nz * r * sg, nx, nz
        s -= l
    return along(seg, 0)
def belt_line():
    lo, hi = -90.0, -74.0
    for _ in range(60):
        m = (lo + hi) / 2; C = [(0, KZ, RK, 1), (IDLER[0] * 1e3, (IDLER[1] - DECK_Z) * 1e3, IDLER_R * 1e3 + BACK, -1), (CX, CZ, RC, 1), (-CX, CZ, RC, 1), (m, (TENSIONER[1] - DECK_Z) * 1e3, TENSIONER_R * 1e3 + BACK, -1)]; seg, L = loop(C); lo, hi = (m, hi) if L > NB * PIT else (lo, m)
        if L > NB * PIT: hi = m; lo = lo if lo < m else m - 5
        else: lo = m
    return seg, L, m
def gearwheel(x, z, n, y0, y1, r_in, phase, material='steel_dark'):
    """Toothed ring for the 8 mm round-tooth belt. phase: angle (degrees, from +x towards +z) of the middle of a gap."""
    ro = n * PIT / TAU - .7; out = []; g = [(-.5, 0), (-.36, 0), (-.325, -.35), (-.27, -1.6), (-.17, -2.75), (0, -3.15), (.17, -2.75), (.27, -1.6), (.325, -.35), (.36, 0)]
    for i in range(n):
        for f, d in g: a = math.radians(phase) + TAU * (i + f) / n; out.append((a, ro + d))
    c = P(x, 0, z); pt = lambda a, r, y: c + V((math.cos(a) * r, y, math.sin(a) * r)) / 1e3; m = len(out)
    secs = [[pt(a, r_in, y0) for a, r in out], [pt(a, r - .6 if r > ro - .1 else r, y0) for a, r in out], [pt(a, r, y0 + .6) for a, r in out], [pt(a, r, y1 - .6) for a, r in out], [pt(a, r - .6 if r > ro - .1 else r, y1) for a, r in out], [pt(a, r_in, y1) for a, r in out]]
    return loft(secs, material, closed=True)
def build_belt():
    seg, L, tx = belt_line(); print(f'belt: {L:.2f} mm for {NB} teeth, tensioner at x {tx:.2f}')
    # the crank wheel has a tooth at 12 o'clock, so the belt's teeth stand half a pitch beside it
    first = seg[-1]; cr = first; acc = L - cr[2] * cr[5]; ang = cr[4]; a0 = math.degrees(ang) - 90           # direction (from the crank's middle) where the belt touches the crank wheel
    gap0 = 90 + 180 / 23; k = math.ceil((a0 - gap0) / (360 / 23)); s0 = acc + math.radians(gap0 + k * 360 / 23 - a0) * RK        # a belt tooth's middle sits here
    w0, w1 = BY0 + .3, BY1 - .7; prof = [(-.5, 0), (-.33, 0), (-.3, .4), (-.25, 1.45), (-.15, 2.45), (0, 2.8), (.15, 2.45), (.25, 1.45), (.3, .4), (.33, 0)]; A, B, C_, D = [], [], [], []
    for i in range(NB):
        for f, h in prof:
            x, z, nx, nz = along(seg, (s0 + (i + f) * PIT) % L); q = lambda o, y: P(x + nx * o, y, z + nz * o); A.append(q(BACK, w0)); B.append(q(BACK, w1)); C_.append(q(-.62 - h, w1)); D.append(q(-.62 - h, w0))
    n = len(A); vs = A + B + C_ + D; fs = [(j * n + i, j * n + (i + 1) % n, ((j + 1) % 4) * n + (i + 1) % n, ((j + 1) % 4) * n + i) for j in range(4) for i in range(n)]; b = new('belt', vs, fs, 'rubber'); fix_normals(b)
    xm, zm, nx, nz = along(seg, seg[0][3] + seg[1][2] * seg[1][5] + seg[2][3] + seg[3][2] * seg[3][5] + seg[4][3] * .5)          # lettering on the top run
    lab = text('MAZDA  145 T  ▲'.replace('▲', '>'), P(xm, BM, zm + BACK + .03), .009, (1, 0, 0), (0, 1, 0), .00002, 'label_white'); part('hd_timing_belt', b, lab)
    # both cam wheels are one part number: marks I and E a third of a turn apart
    ph = []
    for cx, si in ((-CX, 7), (CX, 3)):           # phase of the gaps where the belt lies on each wheel
        g = seg[si]; s = sum(q[3] if q[0] == 'l' else q[2] * q[5] for q in seg[:si]); a = math.degrees(g[4]) - 90; j = math.ceil((s - s0) / PIT); ph.append(a + math.degrees((s0 + j * PIT - s) / RC))
    for (k, x), phase in zip((('in', -CX), ('ex', CX)), ph):
        o = [gearwheel(x, CZ, 46, BY0 - .1, BY1 + .4, 50.5, phase, 'steel')]; c = lambda r, a: (x + r * math.cos(math.radians(a)), CZ + r * math.sin(math.radians(a)))
        win = []
        for i in range(6):                        # six windows between six spokes; plain round holes on the 1.6
            a = 60 * i + 30 + 90
            if B6: win.append(circ(*c(35.6, a), 9.6, 28)); continue
            w = [c(24, a - 19), c(46.5, a - 23.5), c(47.6, a - 12), c(47.8, a), c(47.6, a + 12), c(46.5, a + 23.5), c(24, a + 19), c(22, a)]; win.append(rp(w, 3.2, 4))
        o.append(prism([c(51.5, 360 * i / 64) for i in range(64)], BM - 1, BM + 4, 'black_paint', .5, win + [circ(x, CZ, 5.2, 20)]))
        o.append(sub(rod((x, -8.05, CZ), (x, BM - 1.1, CZ), 19, 40, material='black_paint'), rod((x, 0, CZ), (x, -45, CZ), 5.2, 20)))
        for i in range(0 if B6 else 6): a = 60 * i + 90; o.append(prism(rp([c(25, a - 8), c(39.5, a - 4.6), c(39.5, a + 4.6), c(25, a + 8)], 1.6, 3), BM - 2.1, BM - .5, 'black_paint', .4))
        up, other, ot = ('I', 'E', -120) if k == 'in' else ('E', 'I', 120)
        for l, a in ((up, 90), (other, 90 + ot), ('Z', 90 - ot)): t = math.radians(a - 90); q = c(45.4, a); o.append(text(l, P(q[0], BM - 1.2, q[1]), .0062, (math.cos(t), 0, math.sin(t)), (-math.sin(t), 0, math.cos(t)), .0004, 'steel'))
        part(f'hd_cam_pulley_{k}', *o, smooth=30)
        part(f'hd_cam_pulley_bolt_{k}', ring(P(x, BM - 2.4, CZ), (0, 1, 0), .0165, .0052, .0026, 'zinc_yellow', 36, .0004), fb((x, BM - 3.7, CZ), (0, -1, 0), 10, 45))
    # tensioner: roller on a swinging plate, its slot under the lock bolt
    tz = (TENSIONER[1] - DECK_Z) * 1e3; ix, iz = IDLER[0] * 1e3, (IDLER[1] - DECK_Z) * 1e3; r = IDLER_R * 1e3; bx = TBX
    def roller(x, z): return [lathe([(a / 1e3, q / 1e3) for a, q in [(BY0 + .3, r - 1), (BY0 + 1.3, r), (BY1 - 1.3, r), (BY1 - .3, r - 1), (BY1 - .3, r - 4), (BM + 6, r - 4.6), (BM + 6, 17.6), (BM + 5, 17.4), (BM - 5, 17.4), (BM - 6, 17.6), (BM - 6, r - 4.6), (BY0 + .3, r - 4)]], P(x, 0, z), (0, 1, 0), 64, 'steel', closed=True), ring(P(x, BM, z), (0, 1, 0), .01745, .0100, .0088, 'steel_dark', 40, .0006), ring(P(x, BM - 4.2, z), (0, 1, 0), .0162, .0112, .0010, 'rubber', 40, .0003)]
    part('hd_idler_roller', *roller(ix, iz)); hub = lambda x, z, ho: [sub(rod((x, BM - 4.1, z), (x, BY1 + 2.2, z), 10, 32, material='steel'), *ho)]
    part('hd_idler_hub', *hub(ix, iz, [rod((ix, -40, iz), (ix, 20, iz), 5.1, 20)]), ring(P(ix, BY1 + 1.2, iz), (0, 1, 0), .0145, .0101, .002, 'steel', 32, .0004)); part('hd_idler_bolt', fb((ix, BM - 4.1, iz), (0, -1, 0), 10, 42))
    part('hd_tensioner_roller', *roller(tx, tz)); arm = rp([(tx - 14, tz + 10), (tx + 8, tz + 15), (tx + 33, tz + 9), (tx + 34, tz + 1), (tx + 20, tz - 6), (tx + 17, tz - 24), (tx + 24, tz - 38), (tx + 17, tz - 43), (tx + 10, tz - 39), (tx + 1, tz - 16), (tx - 13, tz - 11)], 3, 3)
    sl = oval(tx, tz, 7.6, 5.2, 6)
    part('hd_tensioner_arm', prism(arm, BY1 + 1.0, BY1 + 3.4, 'steel', .4, [sl, circ(tx + 17, tz - 38, 2.6, 14), circ(tx + 29.5, tz + 5, 2, 12)]), *hub(tx, tz, [prism(sl, -50, 30, 'steel')]))
    part('hd_tensioner_bolt', fb((bx, BM - 4.1, tz), (0, -1, 0), 10, 42))
    # spring from the arm's lug to a pin on the pump, in a rubber sleeve
    a, b_ = V((tx + 29.5, BY1 + 2.4, tz + 5)), V((SPR_PIN[0], BY1 + 2.4, SPR_PIN[1])); d = (b_ - a).normalized(); m0, m1 = a + d * 12, b_ - d * 14; body = spring(P(*m0), P(*m1), .0044, .0014, 12, 'steel', 6)
    hook = lambda e, o, s_: tube([P(*q) for q in smooth_path([o + V((0, 4.4, 0)) * 0, o - d * s_ * 6, e - d * s_ * 2 + V((0, 2.5, 0)), e + V((0, 2.4, 0)), e + d * s_ * 1.6, e + V((0, -2.4, 0))], 6)], .0007, 'steel', 8)
    part('hd_tensioner_spring', body, hook(a, m0 - d * .5, -1), hook(b_, m1 + d * .5, 1)); part('hd_tensioner_spring_sleeve', tube([P(*(m0 + d * 3)), P(*(m1 - d * 3))], .0066, 'rubber', 20, wall=.0013))
    json.dump(dict(path=[[round(v / 1e3 + (DECK_Z if i else 0), 5) for i, v in enumerate(along(seg, L * j / 290)[:2])] for j in range(290, 0, -1)], tensioner=[round(tx / 1e3, 4), TENSIONER[1]]), open(os.path.join(os.environ.get('CAR_OUT', '/tmp'), '.head_belt.json'), 'w'))
SPR_PIN = (30.0, -24.0); TBX = -85.0          # the 145 teeth ask for the roller at x -87; its lock bolt stands 2 mm inside the slot's middle

# ---------------------------------------------------------------- seal plate, timing covers
def half(pts): return pts + [(-x, z) for x, z in pts[::-1]]
FU, FL = -51.0, -40.5                                                    # front of the upper timing cover (flush with the cam cover's box) and of the two lower ones
def corner(o, s, g=0):
    """The bulge's outer corner is cut off slantwise, there stands the lug for the breather pipe (photo from below into a 1996 cover); not on the 1.6."""
    if B6: return o
    for v in o.data.vertices:                                                    # x is held back softly at the slanted line, so the corner stays round
        c = v.co; y = (c.y * 1e3 + 120.0); x = s * c.x * 1e3; l = 95.0 - .75 * g + .887 * (y + 76.0 - .66 * g); t = (l - x) / 3.0
        if t < 5: c.x = s * (l - 3.0 * (math.log1p(math.exp(t)) if t > -30 else 0) - .02 * max(0, -t)) / 1e3
    return o
OLD_ = int(os.environ.get('CAR_YEAR', '1996')) < 1999          # the covers up to 1997
def lx(y, d=0):
    """Half width of the cam cover's box at y, seen from above: its four corners are cut off slantwise (1997 picture from above solved on nine bolts, 0.5 mm; the lower rim ends at y -3 +-1.5)."""
    return min(134 - 1.05 * (y + 3), 133 + .95 * (y + 52)) - 1.45 * d if OLD_ else 999
def wedges(d=0):
    """What is cut off the upper timing cover at these corners, so that it stays below the box."""
    w = [[(154.0, -22), (175, -22), (175, 6), (124.55, 6)], [(120.65, -65), (175, -65), (175, -30), (153.9, -30)]]
    return [solid2([(s * (x - (1.45 * d if x < 170 else 0)), y, None) for x, y in q], -20, 150, 'black_plastic') for q in w for s in (-1, 1)] if OLD_ else []
SIDE_ = [(132.7, -3.6), (141, -11.8), (141, -41.5)]          # the lip goes on round the cut corners and along the sides
def build_covers():
    # seal plate: pressed steel behind the cam wheels
    ol = half([(0, 131), (40, 131), (44, 128)]) if False else [(36, 119), (43, 116), (50, 105), (62, 98.6), (85, 98.6), (99, 107), (105, 119), (113, 119), (132, 96), (138, 84), (134, 76), (122, 74), (103, 30), (107, 14), (103, 5), (60, 3), (-60, 3), (-104, 5), (-109, 14), (-104, 30), (-121, 58), (-133, 61), (-137, 70), (-130, 80), (-113, 118), (-105, 119), (-99, 107), (-85, 98.6), (-62, 98.6), (-50, 105), (-43, 116), (-36, 119)]
    hole = rp([(-34, 6), (38, 6), (46, 32), (12, 58), (-8, 58), (-42, 34)], 9, 5)
    pl = prism(rp(ol, 4, 4), -2.4, -.9, 'black_paint', .3, [hole] + [circ(x, z, 3.4, 16) for x, z in SEAL_BOLTS] + [circ(x, z, 3.1, 16) for x, z in PLATE_EARS]); ribs = []
    for a, b in (((0, 62), (0, 116)), ((-2, 66), (-30, 82)), ((2, 66), (30, 82)), ((-30, 60), (-6, 60)), ((6, 60), (30, 60)), ((-62, 34), (-90, 12)), ((62, 34), (90, 12))): ribs.append(tube([P(a[0], -2.2, a[1]), P(b[0], -2.2, b[1])], .0021, 'black_paint', 10))
    t = [text('E', P(-22, -2.5, 96), .008, depth=.0004, material='label_white'), text('I', P(22, -2.5, 96), .008, depth=.0004, material='label_white')]
    part('hd_seal_plate', pl, *ribs, *t, *[ring(P(x, -2.6, z), (0, 1, 0), .009, .0034, .001, 'black_paint', 24, .0002) for x, z in SEAL_BOLTS[:2]])
    at = lambda i: (SEAL_BOLTS[i][0], -2.9 if i < 2 else -2.4, SEAL_BOLTS[i][1]); part('hd_seal_plate_bolt_1', fb(at(0), (0, -1, 0), 6, 14)); [same(f'hd_seal_plate_bolt_{i + 1}', 'hd_seal_plate_bolt_1', Matrix.Translation(P(*at(i)) - P(*at(0)))) for i in (1, 2, 3)]
    rb = [(-34, 6), (38, 6), (46, 32), (12, 58), (-8, 58), (-42, 34)]; part('hd_seal_plate_rubber', tube([P(x, -3.0, z) for x, z in rp(rb, 9, 5)], .0022, 'rubber', 10, closed=True))
    # plastic covers: shells, open to the rear
    def hump(s, g=0):
        q = rp([(s * CX - 38 + g, 131 + g), (s * CX + 38 - g, 131 + g), (s * CX + (30 if s > 0 else 34) - g, 84), (s * CX + 18, 52 + g), (s * CX - 18, 52 + g), (s * CX - (34 if s > 0 else 30) + g, 84)], [0, 0, 14, 14, 14, 14], 5); d = lambda z: 2 + 17.5 * min(1, max(0, (z - 50) / 60)); m = (s * CX, 95)
        return corner(loft([[P(x, FU + 2.5 + g, z) for x, z in q], [P(m[0] + (x - m[0]) * .97, FU + g - d(z) * .75, z if z > 130 else m[1] + (z - m[1]) * .97) for x, z in q], [P(m[0] + (x - m[0]) * .87, FU + g - d(z), z if z > 130 else m[1] + (z - m[1]) * .87) for x, z in q]], 'black_plastic'), s, g)
    def hump90(s, g=0):                                                          # the 1.6's silver cover: round bulges that carry on those of the cam cover
        c = s * CX; q = lambda R, zb: [(c + R - g, 133 + g)] + [(c + (R - g) * math.cos(math.radians(a)), zb + R + (R - g) * math.sin(math.radians(a))) for a in range(0, -181, -12)] + [(c - R + g, 133 + g)]; put = lambda pts, y: [P(x, y + g, z) for x, z in pts]
        return loft([put(q(44, 49), FU + 2.5), put(q(43.5, 50), FU - 6), put(q(41, 53), FU - 11), put(q(37.5, 58), FU - 12), put(q(35.5, 60.5), FU - 17.5), put(q(32, 65), FU - 20)], 'cast_alu')
    def shell(ol, y0, y1, w=2.0, cuts=(), extra=(), humps=0):
        pts, rad = ol; o = prism(rp(pts, rad, 4), y0, y1, 'black_plastic'); inner = rp(offs(pts, w), [max(.6, q - w * .5) for q in rad], 4)          # offset first, then round: small corners would fold over
        if humps == 2: add(o, hump90(-1), hump90(1))
        elif humps: add(o, hump(-1), hump(1))
        i_ = prism(inner, y0 + w, y1 + 9, 'black_plastic')
        if humps and OLD_: sub(o, *wedges()); sub(i_, *wedges(w))
        sub(o, i_)
        if humps == 2: sub(o, hump90(-1, 2), hump90(1, 2))
        elif humps: sub(o, hump(-1, 2), hump(1, 2))
        if extra: add(o, *extra)
        if cuts: sub(o, *cuts)
        return bevel(tidy(o), .0007, 2, 50)          # tidy also splits the C-shaped rim, which a bevel would close with one false face
    F = FU; R = -3.2
    # upper: from the cam cover down both sides, arch over the thermostat housing
    top = ([(-143, 132.6), (143, 132.6), (143, 122), (139, 86), (112, 26), (108, 1.5), (61, 1.5), (60.5, 24), (59, 48), (32, 70), (9, 76), (-9, 76), (-28, 68), (-42, 50), (-50, 22), (-57, 1.5), (-108, 1.5), (-114, 22), (-139, 82), (-143, 118)], [2, 2, 8, 8, 8, 6, 6, 6, 8, 10, 6, 6, 10, 8, 6, 6, 6, 8, 8, 8])
    bs = [rod((x, F - .5, z), (x, R, z), 6.4, 20, material='black_plastic') for x, z in COVER_EARS]; web = [prism([(x * .955, z - 8), (x, z - 7), (x, z + 7), (x * .955, z + 8)], F + 2, R, 'black_plastic') for x, z in COVER_EARS]
    ho = [rod((x, FU - 9, z), (x, 5, z), 3.3, 14) for x, z in COVER_EARS] + [solid2([(a, None, -2), (b, None, -2), (b, None, 4), (a, None, 4)], F + 2, 9) for a, b in ((-93, -61), (60, 92))] + [solid2([(-150, None, 129.5), (150, None, 129.5), (150, None, 140), (-150, None, 140)], F + 2, 0)]
    u = shell(top, F, R, 2, ho, bs + web, 2 if B6 else 1)
    if B6: lip = tube([P(x, F + y, 131.6) for x, y in [(-x, y - F) for x, y in SIDE_] + [(-132, -.3)] + [(s * CX + k * d * 1, y) for s in (-1, 1) for k, q_ in ((-1, 1), (1, -1)) for d, y in [(43.9, -.3), (43.5, -6), (41, -11), (37.5, -12), (35.5, -17.5), (32, -20)][::q_]] + [(132, -.3)] + [(x, y - F) for x, y in SIDE_[::-1]]], .0019, 'black_plastic', 10)          # follows the two bulges, no open slit under the cam cover
    else:          # its upper edge runs in steps: ends, bulge, a little back in the middle, bulge (photo of an open 1996 engine)
        add(u, side([(F + 1, 132.6), (-61, 132.6), (-61, 122), (F + 1, 90)], -37, 37, 'black_plastic')); sub(u, side([(F + 4, 140), (-59, 140), (-59, 122.6), (F + 4, 91.5)], -39, 39, 'black_plastic'))
        h_ = (SIDE_ + [(132, F - .3)] if OLD_ else [(141, F - .3)]) + [ (117.4, F - .3), (100.2, F - 19.8), (40.2, F - 19.8), (36.8, F - 14.9), (36.2, -61.3)]; lip = tube([P(x, y, 131.6 if OLD_ else 131) for x, y in [(-x, y) for x, y in h_] + h_[::-1]], .0019 if OLD_ else .0016, 'black_plastic', 10)
    if B6:                                                                       # silver on the 1.6 cars
        for o in (u, lip): o.data.materials.clear(); o.data.materials.append(mat('cast_alu'))
    part('hd_timing_cover_upper', u, lip)
    if OLD_: part('hd_timing_cover_gasket_upper', *[tube([P(x, R + .5, z) for x, z in q], .0014, 'rubber', 8) for q in ([(-132.8, 131), (-132.8, 78), (-131.6, 70), (-112, 23), (-107, 4)], [(132.8, 131), (132.8, 97), (137, 91), (137, 86), (110, 26), (107, 4)])])
    else: part('hd_timing_cover_gasket_upper', tube([P(x, R + .5, z) for x, z in [(-141, 131), (-141, 119), (-137, 83), (-112, 23), (-107, 4)]], .0014, 'rubber', 8), tube([P(x, R + .5, z) for x, z in [(141, 131), (141, 122), (137, 86), (110, 26), (107, 4)]], .0014, 'rubber', 8))
    F = FL
    # middle: round the front of the water pump
    wz = (WATER_PUMP[1] - DECK_Z) * 1e3; mid = ([(-112, .5), (-58, .5), (-52, -9), (-34, -14), (34, -14), (52, -9), (60, .5), (109, .5), (111, -30), (110, -66), (100, -76), (68, -77.5), (-62, -78.2), (-86, -81), (-103, -81), (-121, -64), (-121, -30)], [5, 4, 4, 8, 8, 4, 4, 5, 8, 6, 6, 8, 8, 8, 8, 8, 8])
    gap = lambda x0, x1, z0, z1: solid2([(x0, None, z0), (x1, None, z0), (x1, None, z1), (x0, None, z1)], F + 2, 9); ears2 = [(-104, -12), (99, -66.5)]; mh = [rod((0, -50, wz), (0, 20, wz), 34, 40), gap(-97, -55, -6, 3), gap(55, 105, -6, 3), gap(-102, 78, -85, -74)] + [rod((x, F + 1.1, z), (x, F + 4, z), 11, 32) for x, z in ((IDLER[0] * 1e3, (IDLER[1] - DECK_Z) * 1e3), (TBX, (TENSIONER[1] - DECK_Z) * 1e3))] + [rod((x, -50, z), (x, 5, z), 3.3, 14) for x, z in ears2]; mb = [rod((x, F + .5, z), (x, R, z), 5.4, 20, material='black_plastic') for x, z in ears2]
    part('hd_timing_cover_middle', shell(mid, F, R, 2, mh, mb)); part('hd_timing_cover_gasket_middle', tube([P(x, F + 1, z) for x, z in [(-107, 1), (-59, 1)]], .0012, 'rubber', 8), tube([P(x, F + 1, z) for x, z in [(65, 1), (107, 1)]], .0012, 'rubber', 8))
    low = ([(-88, -82.6), (-62, -79.8), (66, -79), (67, -118), (72, -126), (84, -137), (94, -165), (97, KZ + 22), (70, KZ + 22), (0, KZ + 40), (-70, KZ + 42), (-84, KZ + 42), (-85, -150), (-88, -112)], [4, 6, 4, 6, 6, 10, 10, 5, 3, 3, 3, 5, 10, 10])
    e3 = [(-77, -98), (81, -148), (86.5, KZ + 31)]; lb = [rod((x, F + .5, z), (x, R, z), 6, 20, material='black_plastic') for x, z in e3]; hole = [rod((0, -60, KZ), (0, 5, KZ), 75.5, 64), rod((0, -50, wz), (0, 20, wz), 34, 40), gap(-83, 62, -84, -76)] + [rod((x, -50, z), (x, 5, z), 3.3, 14) for x, z in e3]; tm = []
    for i, a in enumerate((0, 10)):                          # ignition marks T and 10 beside the crank pulley's notch
        q = math.radians(90 + a - 0); tm.append(prism([(math.cos(q + d) * rr, KZ + math.sin(q + d) * rr) for d, rr in ((-.012, 77), (.012, 77), (.012, 84), (-.012, 84))], F - 2.4, F + .4, 'black_plastic'))
    t2 = [text('T', P(3 - 4, F - .2, KZ + 89), .006, depth=.0003, material='label_white'), text('10', P(-math.sin(math.radians(10)) * 90, F - .2, KZ + 89), .006, depth=.0003, material='label_white')]
    part('hd_timing_cover_lower', shell(low, F, R, 2, hole, lb), *tm, *t2); part('hd_timing_cover_gasket_lower', tube([P(x, F + 1, z) for x, z in [(-85, -81.7), (-62, -79), (-37, -78.7)]], .0011, 'rubber', 8), tube([P(x, F + 1, z) for x, z in [(37, -78.3), (64, -78.2)]], .0011, 'rubber', 8))
    for pid in ('hd_timing_cover_upper', 'hd_timing_cover_middle', 'hd_timing_cover_lower'): flatten(pid)
    n = 0; pts = [(x, FU - .5, z) for x, z in COVER_EARS] + [(x, F, z) for x, z in ears2 + e3]
    for i, a in enumerate(pts, 1):
        pid = f'hd_timing_cover_bolt_{i}'
        if i == 1: part(pid, fb(a, (0, -1, 0), 6, 49, 'zinc' if B6 else 'zinc_yellow'))
        elif i == len(COVER_EARS) + 1: part(pid, fb(a, (0, -1, 0), 6, 41, 'zinc' if B6 else 'zinc_yellow')); src = (pid, a)
        elif i <= len(COVER_EARS): same(pid, 'hd_timing_cover_bolt_1', Matrix.Translation(P(*a) - P(*pts[0])))
        else: same(pid, src[0], Matrix.Translation(P(*a) - P(*src[1])))
PLATE_EARS = [(-129, 70), (131, 85), (-101, 14), (99, 14)]; COVER_EARS = PLATE_EARS

# ---------------------------------------------------------------- cam cover
def cover_solid(g):
    """Outer body of the cam cover (g = 0) or its hollow (g = wall)."""
    b = TOP + (1 if not g else -4); f = 8.5 - g if not g else 8.5 - g
    o = slab(RAIL if not g else offs(RAIL, 7) if B6 else [(-104.5, 8.5), (104.5, 8.5), (104.5, 402), (-104.5, 402)], b, TOP + 9 - g)          # the oil room ends behind the wall at the front caps
    def ridge(s, y1, y0=-8):
        """One of the two humps: a barrel with a steep side to the valley and a long slope outwards; its rear end is rounded off."""
        q = [(20.6, b), (20.9, 146), (22.2, 158), (26.6, 170), (36, 180.4), (49, 186), (62, 187.6), (76, 185.4), (88.5, 178.4), (97, 167), (101.6, 152), (103.2, 141), (103.6, b)]
        if not B6: q = q[:7] + [(77, 185.4), (91, 178.4), (100.6, 167), (106.2, 152), (108.4, 141), (109.2, b)]          # as wide as the rail
        p = [(v.x, v.z) for v in smooth_path([(x, 0, z) for x, z in q], 5)]; p = offs(p, g) if g else p; q = [(s * x, max(z, b)) for x, z in p]
        mk = lambda y, k: [P(s * 62 + (x - s * 62) * k, y, TOP + (z - TOP) * k if z > b + .5 else z) for x, z in q]
        if y1 < 50: return loft([mk(y0, 1), mk(y1, 1)], 'cast_alu')
        return loft([mk(y0, 1), mk(y1 - 20 - g, 1), mk(y1 - 14 - g, .992), mk(y1 - 9 - g, .968), mk(y1 - 5 - g, .93), mk(y1 - 2 - g, .885), mk(y1 - g, .83)], 'cast_alu')
    ye = 412 if B6 else 409; add(o, ridge(-1, 405.5 if B6 else ye - 1, 8.5 if g else -8), ridge(1, 411 if B6 else 405.5, 8.5 if g else -8))
    if g: add(o, ridge(-1, 1.0, -12), ridge(1, 1.0, -12))          # room for the cam wheels' hubs in front of that wall
    if not g: add(o, slab([(-34, -8), (34, -8), (34, ye), (-34, ye)], b, 149))
    else: add(o, slab([(-34, 8.5), (34, 8.5), (34, ye - 4), (-34, ye - 4)], b, 145.5))
    r = 71 - g; arc = [(CX + r * math.cos(t), CZ + (r - 5) * math.sin(t)) for t in [math.pi / 2 * i / 18 for i in range(19)]]; arc = [p for p in arc if p[1] > b + 1]; ol = [(arc[0][0] + .1, b)] + arc; ol = ol + [(-x, z) for x, z in ol[::-1]]
    # wide box over the cam wheels, its edges rounded with 8 mm
    sec = lambda y, k: [P(max(-lx(y), min(lx(y), x * (1 - k * .0125 / 2))), y, z if z <= b + .2 else b + (z - b) * (1 - k * .0125)) for x, z in ol]
    if not g: add(o, loft([sec(y, k) for y, k in (((-52, 8), (-51.4, 5), (-50, 2.6), (-48, .9), (-45, 0), (-40.9, 0), (-13.2, 0), (-9.2, .9), (-6.2, 2.6), (-3.8, 5), (-3.2, 8)) if OLD_ else ((-52, 8), (-51.4, 5), (-50, 2.6), (-48, .9), (-45, 0), (-15, 0), (-11, .9), (-8, 2.6), (-5.6, 5), (-5, 8)))], 'cast_alu'))
    elif OLD_: add(o, loft([[P(max(-lx(y, g), min(lx(y, g), x)), y, z) for x, z in ol] for y in (-52 + g, -44, -39, -17, -13, -8.6)], 'cast_alu'))
    else: add(o, prism(ol, -52 + g, -8.6))
    for s in (-1, 1):            # half-moon bulges over the cam wheels' bolts, flat below
        w = [(math.copysign(abs(math.cos(t)) ** .86, math.cos(t)) * (45 - g), (abs(math.sin(t)) ** .86) * (43 - g)) for t in [math.pi * i / 32 for i in range(33)]]; z0_ = TOP + 1 if not g else b
        mk = lambda y, k: [P(s * CX + x * k, y, z0_ + (z * k if z > .01 else 0)) for x, z in w]
        add(o, corner(loft([mk(-46, 1.07), mk(-52.4, 1.07), mk(-53.8, 1.035), mk(-56, 1.01), mk(-65 + g, .985), mk(-69 + g, .955), mk(-71.2 + g, .915), mk(-72 + g, .87)], 'cast_alu'), s, g))
    if not g and not B6: add(o, prism(rp([(-31, TOP + 1), (31, TOP + 1), (28, TOP + 11), (-28, TOP + 11)], 2, 2), -61, -50))          # ledge between the bulges
    return o
def _rl(pts, r=.7): return rp(pts, r, 2)
GLYPH = {'D': (15, [[(0, 0), (11.4, 0), (15, 3.6), (15, 12.4), (11.4, 16), (0, 16)], [(4, 3.6), (10, 3.6), (11.2, 4.8), (11.2, 11.2), (10, 12.4), (4, 12.4)]]), 'O': (15, [[(3.6, 0), (11.4, 0), (15, 3.6), (15, 12.4), (11.4, 16), (3.6, 16), (0, 12.4), (0, 3.6)], [(5, 3.6), (10, 3.6), (11.2, 4.8), (11.2, 11.2), (10, 12.4), (5, 12.4), (3.8, 11.2), (3.8, 4.8)]]),
         'H': (15, [[(0, 0), (4, 0), (4, 6.2), (11, 6.2), (11, 0), (15, 0), (15, 16), (11, 16), (11, 9.8), (4, 9.8), (4, 16), (0, 16)]]), 'C': (14, [[(3.6, 0), (14, 0), (14, 3.6), (5, 3.6), (3.8, 4.8), (3.8, 11.2), (5, 12.4), (14, 12.4), (14, 16), (3.6, 16), (0, 12.4), (0, 3.6)]]),
         '1': (4.2, [[(0, 0), (4.2, 0), (4.2, 16), (0, 16)]]), '6': (14, [[(3.6, 0), (10.4, 0), (14, 3.4), (14, 6.4), (10.4, 9.8), (3.8, 9.8), (3.8, 11.2), (5, 12.4), (13.2, 12.4), (13.2, 16), (3.6, 16), (0, 12.4), (0, 3.6)], [(3.8, 3.4), (9.6, 3.4), (10.3, 4.1), (10.3, 5.7), (9.6, 6.4), (3.8, 6.4)]]), '-': (6, [[(0, 6.2), (6, 6.2), (6, 9.8), (0, 9.8)]]),
         'V': (17, [[(6.2, 0), (10.8, 0), (17, 16), (12.7, 16), (8.5, 4.8), (4.3, 16), (0, 16)]]), 'A': (17, [[(0, 0), (4.2, 0), (5.4, 3.2), (11.6, 3.2), (12.8, 0), (17, 0), (10.8, 16), (6.2, 16)], [(6.8, 6.6), (10.2, 6.6), (8.5, 11.4)]]), 'L': (12, [[(0, 0), (12, 0), (12, 3.6), (4, 3.6), (4, 16), (0, 16)]]),
         'E': (13, [[(0, 0), (13, 0), (13, 3.6), (4, 3.6), (4, 6.2), (12, 6.2), (12, 9.8), (4, 9.8), (4, 12.4), (13, 12.4), (13, 16), (0, 16)]])}
def title(word, cx, cy, cz, length):
    """Block letters as cast on the cover, 16 mm high, read from the front to the rear, tops towards the engine's right."""
    adv = sum(GLYPH[c][0] + 2.3 if c != ' ' else 6 for c in word) - 2.3; k = length / adv; u, v = (0, 1, 0), (-1, 0, 0); a = 0; o = []
    for c in word:
        if c == ' ': a += 6; continue
        w, L = GLYPH[c]; ol, hs = [[(q[0] * k / 1e3, q[1] / 1e3) for q in _rl(l)] for l in L][0], [[(q[0] * k / 1e3, q[1] / 1e3) for q in _rl(l, .5)] for l in L[1:]]
        o.append(plate(ol, .0032, P(cx, cy, cz) + V((0, (a * k - length / 2) / 1e3, 0)) - V(v) * .008, u, v, hs, 'cast_alu', .0005)); a += w + 2.3
    return o
def logo(cx, cy, cz):
    """The maker's name as cast on the cover: blocky letters 16 mm high, 86 mm long."""
    L = [([(0, 0), (4.4, 0), (4.4, 12.4), (7.6, 12.4), (7.6, 0), (12, 0), (12, 12.4), (15.2, 12.4), (15.2, 0), (19.6, 0), (19.6, 14.5), (17.4, 17), (0, 17)], []),
        ([(21.6, 0), (38.8, 0), (38.8, 14.5), (36.6, 17), (21.6, 17), (21.6, 12.8), (34.4, 12.8), (34.4, 10.4), (21.6, 10.4)], [[(26, 3.8), (34.4, 3.8), (34.4, 6.6), (26, 6.6)]]),
        ([(40.6, 0), (58.6, 0), (58.6, 4.4), (49.2, 4.4), (58.6, 13), (58.6, 17), (40.6, 17), (40.6, 12.6), (49.8, 12.6), (40.6, 4)], []),
        ([(60.4, 0), (75.6, 0), (78.2, 2.8), (78.2, 14.2), (75.6, 17), (60.4, 17)], [[(65, 4.2), (73.6, 4.2), (73.6, 12.8), (65, 12.8)]]),
        ([(80, 0), (97.2, 0), (97.2, 14.5), (95, 17), (80, 17), (80, 12.8), (92.8, 12.8), (92.8, 10.4), (80, 10.4)], [[(84.4, 3.8), (92.8, 3.8), (92.8, 6.6), (84.4, 6.6)]])]
    u, v = (0, 1, 0), (-1, 0, 0); f = lambda l, r: [(a * .885 / 1e3, b * .94 / 1e3) for a, b in _rl(l, r)]
    return [plate(f(l, .7), .0032, P(cx, cy, cz) - V(u) * .043 - V(v) * .008, u, v, [f(h, .5) for h in hs], 'cast_alu', .0005) for l, hs in L]
def build_cover():
    o = cover_solid(0)
    for x, y in COVER_BOLTS: add(o, rod((x, y, TOP + 1), (x, y, 152), 8, 24), slab(rp([(x - 7, y - 7), (x + 7, y - 7), (x + 7, y + 7), (x - 7, y + 7)], 2, 2), TOP + 1, 149) if False else slab([(x * (101 / abs(x)) , y - 6.5), (x, y - 6.5), (x, y + 6.5), (x * (101 / abs(x)), y + 6.5)], TOP + 1, 149.5) if not B6 else rod((x * .96, y, TOP + 1), (x * .96, y, 150), 7.6, 24))
    for y in COVER_MID: add(o, rod((0, y, TOP + 1), (0, y, 152.5), 9, 24))
    for y in CY: add(o, rod((0, y, TOP + 1), (0, y, 148.9), 19, 40))                  # the wells end level with the floor of the valley: the boots' discs lie flat on it
    add(o, rod((OILCAP[0], OILCAP[1], 150), (OILCAP[0], OILCAP[1], 188), 25, 40), rod((88, NIP_Y, 171.5), (107.5, NIP_Y, 171.5), 8.5, 24), PCV_ROD(-16, .6, 14.6, 32))
    if B6: [add(o, rod((x, BRY, TOP + 1), (x, BRY, 146), 7.5, 24), slab(rp([(x - 7.5, BRY), (x + 7.5, BRY), (x + 7.5, -14), (x - 7.5, -14)], 1, 2), TOP + 1, 145)) for x in BRX]          # two lugs in front: the bolts of the breather pipe stand on them
    else: [add(o, rod((x, PIPE_Y, TOP + 1), (x, PIPE_Y, TOP + 11.5), 7, 24), slab([(x - 7, PIPE_Y), (x + 7, PIPE_Y), (x + 7, -48), (x - 7, -48)], TOP + 1, TOP + 10.5)) for x in PIPE_X]          # lugs for the breather pipe's two brackets
    if B6: add(o, rod((143, -14, TOP + 1), (143, -14, TOP + 9), 8.5, 24))
    if COIL97: add(o, prism([(-120.5, 138), (-94, 138), (-94, 169.5), (-117, 169.5), (-120.5, 166)], 390, 406, bev=.8))          # upright tab right behind the rear bolt: two photos of 1996-97 engines solved on the cover's bolts
    i = cover_solid(3.6)
    if B6: sub(i, rod((BRX[1], BRY, TOP), (BRX[1], BRY, 200), 12, 32)); sub(o, rod((BRX[1], BRY, 146), (BRX[1], BRY, 200), 8.5, 32))          # the outer bolt stands in a hollow beside the bulge
    for y in CY: sub(i, rod((0, y, 100), (0, y, 170), 19, 36))
    for y in COVER_MID: sub(i, rod((0, y, 100), (0, y, 170), 8.5, 20))
    sub(o, i)
    for s in (-1, 1): sub(o, rod((s * CX, -9.4, CZ), (s * CX, 22.5, CZ), 31.5, 48))
    q = (-150, XC + 41) if B6 else (CX - 41, 150); sub(o, rod((XC, 390, CZ), (XC, 440, CZ), 31.6, 48), solid2([(XC - 39, None, 120), (XC + 39, None, 120), (XC + 39, None, 140.5), (XC - 39, None, 140.5)], 396, 440), solid2([(q[0], None, 120), (q[1], None, 120), (q[1], None, 200), (q[0], None, 200)], 405.6, 440))
    for x, y in COVER_BOLTS + [(0, y) for y in COVER_MID]: sub(o, rod((x, y, 120), (x, y, 170), 3.4, 14))
    if B6:                                                                       # lugs behind the two rear bolts: the coils' tray is screwed on them from above
        for s in (-1, 1):
            a, b = COVER_BOLTS[3 if s > 0 else 7], LUGS[s]; d = V((b[0] - a[0], b[1] - a[1], 0)).normalized(); n = (-d.y * 5, d.x * 5)
            add(o, rod((*b, TOP + 2), (*b, 155), 7.6, 24), slab([(a[0] + n[0], a[1] + n[1]), (a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1])], TOP + 2, 150)); sub(o, rod((*b, TOP + 6), (*b, 170), 3.4, 14))
    for y in COMB_Y: add(o, rod((14, y - 14.5, TOP + 6), (14, y - 14.5, 148.8), 4.6, 16)); sub(o, rod((14, y - 14.5, TOP + 7), (14, y - 14.5, 160), 2.25, 12))
    for y in CY: sub(o, rod((0, y, 120), (0, y, 170), 13.2, 36))
    sub(o, rod((OILCAP[0], OILCAP[1], 140), (OILCAP[0], OILCAP[1], 210), 17, 32), rod((80, NIP_Y, 171.5), (120, NIP_Y, 171.5), 5, 16), PCV_ROD(-30, 9, 8.4, 24), *([rod((x, BRY, TOP + 3), (x, BRY, 160), 2.6, 12) for x in BRX] if B6 else [rod((x, PIPE_Y, TOP + 3), (x, PIPE_Y, TOP + 20), 2.6, 12) for x in PIPE_X]))
    if COIL97: sub(o, rod((-112.5, 380, 161.5), (-112.5, 415, 161.5), 3.4, 16))
    print('cam cover: open edges', openedges(o)); tidy(o); shine(o, lambda c, n: (n.z < -.99 and c[2] < TOP + 1.2) or (n.z > .99 and 151.5 < c[2] < 153) or (n.z > .99 and 187.8 < c[2] < 188.3))
    part('hd_cam_cover', o, *title('DOHC 16-VALVE', -63, 210, 187.2, 189), *logo(61, 215, 187.2), smooth=38)
    part('hd_cover_nipple', tube([P(90, NIP_Y, 171.5), P(114, NIP_Y, 171.5), P(131, NIP_Y, 171.5)], .0066, 'zinc_yellow', 20, wall=.0016), ring(P(127.5, NIP_Y, 171.5), (1, 0, 0), .0076, .0060, .003, 'zinc_yellow', 24, .001), ring(P(108.6, NIP_Y, 171.5), (1, 0, 0), .0085, .0060, .002, 'zinc_yellow', 24, .0005))
    # gasket: rubber cord in the cover's groove, arches over the front caps and the sensor's cap, rings round the plug wells
    q = offs(RAIL, 5.5)
    if B6: q = [(-x, y) for x, y in q]                                          # traced with the sensor's seat on the left, turned over at the end
    z = TOP + .55; cord = []; F1 = [p for p in q if p[1] > 21 and not (p[1] > 395 and p[0] > 20)]; k0 = max(range(len(F1)), key=lambda i: math.dist(F1[i], F1[i - 1])); 
    left = sorted([p for p in q if p[0] < -80 and 24 < p[1] < 403], key=lambda p: p[1]); right = sorted([p for p in q if p[0] > 80 and 24 < p[1] < 396], key=lambda p: p[1])
    arch = lambda s, y, r: [P(s * CX + r * math.cos(t), y, CZ + r * math.sin(t)) for t in [math.pi * (.09 + .82 * i / 18) for i in range(19)]]
    YG = 11.5 if B6 else 4.8; YR_ = 411.5 if B6 else 408.5; line = [P(x, y, z) for x, y in right[::-1]] + [P(104.5, YG, z)] + arch(1, YG, 30.3) + [P(CX - 31.5, YG, z), *([] if B6 else [P(CX - 36, -5, z), P(-CX + 36, -5, z)]), P(-CX + 31.5, YG, z)] + arch(-1, YG, 30.3) + [P(-104.5, YG, z)] + [P(x, y, z) for x, y in left] + [P(-96, YR_, z), P(CX - 45, YR_, z), P(CX - 42, 403, z), P(CX - 37.6, 401.5, z), P(CX - 37.6, 401.5, CZ + 14)] + [P(CX - 31 * math.cos(t), 401.5, CZ + 31.3 * math.sin(t)) for t in [math.radians(42 + 96 * i / 12) for i in range(13)]] + [P(CX + 37.6, 401.5, CZ + 14), P(CX + 36.5, 399.5, z)]
    if B6: line = [V((-p.x, p.y, p.z)) for p in line]
    part('hd_cover_gasket', tube(line, .0019, 'rubber', 10, closed=True), *[ring(P(0, y, TOP + .6), (0, 0, 1), .0162, .0126, .0030, 'rubber', 40, .0008) for y in CY], *[tube([P(0, a, z), P(0, b, z)], .0015, 'rubber', 8) for a, b in ((12, 29), (47, 57), (92, 149), (183, 202), (221, 240), (274, 331), (364, 371), (386, 407))])
    # dome-headed cover bolts
    for i, (x, y) in enumerate(COVER_BOLTS + [(0, y) for y in COVER_MID], 1):
        z = 152 if x else 152.5; pid = f'hd_cover_bolt_{i}'
        if i == 1 and B6: part(pid, lathe([(a_ / 1e3, r_ / 1e3) for a_, r_ in ((-34, 0), (-34, 2.6), (-33.4, 3), (0, 3), (0, 7.4), (1.2, 7.6), (1.9, 6.4), (1.9, 0))], P(x, y, z), (0, 0, 1), 28, 'chrome'), slab([(x + 5.77 * math.cos(TAU * k / 6), y + 5.77 * math.sin(TAU * k / 6)) for k in range(6)], z + 1.8, z + 7.4, 'chrome', .4), lathe([(a_ / 1e3, r_ / 1e3) for a_, r_ in ((7.2, 0), (7.2, 4.9), (8.6, 4.6), (10.0, 3.7), (11.0, 2.2), (11.4, 0))], P(x, y, z), (0, 0, 1), 28, 'chrome')); s0 = (x, y, z)          # cap-nut look
        elif i == 1: part(pid, fb((x, y, z), (0, 0, 1), 7, 34, 'zinc'), text('6', P(x, y, z + 4.55), .0045, (1, 0, 0), (0, 1, 0), .00012, 'zinc')); s0 = (x, y, z)
        else: same(pid, 'hd_cover_bolt_1', Matrix.Translation(P(x, y, z) - P(*s0)))
    # oil filler cap
    zc = 188.7; lob = [(OILCAP[0] + (31 + 2.2 * math.cos(8 * t)) * math.cos(t), OILCAP[1] + (31 + 2.2 * math.cos(8 * t)) * math.sin(t)) for t in [TAU * i / 96 for i in range(96)]]
    can = [plate([(a / 1e3, b / 1e3) for a, b in c], .0007, P(OILCAP[0], OILCAP[1], zc + 15.1), (0, 1, 0), (-1, 0, 0), material='black_plastic_gloss', bevel=.0001) for c in ([(-7, -5), (5, -5), (5, 2), (2, 4), (-7, 4)], [(5, -2), (13, 5), (12, 6.4), (5, 1.4)], [(-3, 4), (-1.6, 4), (-1.6, 7), (2, 7), (2, 8.2), (-6, 8.2), (-6, 7), (-3, 7)], [(-7, 3), (-11, 3), (-11, -3), (-7, -3), (-7, -1.7), (-9.6, -1.7), (-9.6, 1.7), (-7, 1.7)])]
    part('hd_oil_cap', slab(lob, zc, zc + 15, 'black_plastic', 1.8), ring(P(OILCAP[0], OILCAP[1], zc + 15), (0, 0, 1), .0235, .0220, .0010, 'black_plastic', 48, .0003), rod((*OILCAP, zc - 14), (*OILCAP, zc + 1), 15.6, 32, material='black_plastic'), ring(P(*OILCAP, zc - 10), (0, 0, 1), .0167, .0150, .003, 'black_plastic', 32, .0007), *can)
    part('hd_oil_cap_seal', ring(P(*OILCAP, zc - .1), (0, 0, 1), .0235, .0165, .0022, 'rubber', 40, .0008))
    # oil baffles under the two humps
    BAFFLE_IN = ([(-92, 194), (-42, 194), (-42, 397), (-92, 397)][::-1], 164, [(-87, 200), (-48, 200), (-48, 286), (-86, 304), (-86, 390), (-48, 390)], [(-70, 286), (-80, 340), (-80, 380)]) if B6 else ([(-99, 189), (-47, 189), (-46, 398), (-98, 398)][::-1], 160, [(-94, 194.6), (-51.5, 195), (-52, 285.6), (-94, 306), (-93, 394), (-51, 394)], [(-75, 288), (-86, 339), (-86, 382)])
    def baffle(ol, z, screws, blisters, holes=(), top=183):
        o = [slab(rp(ol, 4, 3), z, z + 1.1, 'zinc', .2, holes)]
        for x_, y_ in screws: o += [rod((x_, y_, z + 1.1), (x_, y_, top if B6 or abs(x_) < 85 else 161.6 if y_ > 390 else 165.5), 3.6, 14, material='cast_alu'), lathe([(0, .0022), (0, .0040), (.0014, .0038), (.0022, .0022), (.0022, 0)], P(x_, y_, z), (0, 0, -1), 16, 'zinc_yellow'), box(P(x_, y_, z - 2.2), (.0042, .0008, .0005), 'steel_dark', 0), box(P(x_, y_, z - 2.2), (.0008, .0042, .0005), 'steel_dark', 0)]
        for x_, y_ in blisters: o.append(lathe([(-.0002, .0095), (.0018, .0088), (.0034, .0062), (.0038, 0)], P(x_, y_, z), (0, 0, -1), 20, 'zinc'))
        return o
    e, h = (94.5, 86.5) if B6 else (97, 92)          # the 1.6's barrel is narrower
    part('hd_cover_baffle_ex', *baffle([(47, 76), (e, 76), (e, 288), (46, 288)], 160, [(52, 81), (h, 81), (h, 172), (51, 192), (51, 282), (h, 282)], [(70, 174), (60, 227), (61, 270)], top=175))
    part('hd_cover_baffle_in', *baffle(*BAFFLE_IN, top=175))
    part('hd_cover_baffle_mid', *baffle([(-37, 97), (37, 97), (37, 234), (-37, 234)] if B6 else [(-43, 80), (-28, 80), (-25, 97), (25, 97), (28, 82), (44, 82), (43, 256), (28, 256), (25, 234), (-25, 234), (-28, 254), (-43, 254)], 139.5, [(-31, 103), (31, 103), (-31, 160), (31, 175), (-31, 228), (31, 228)] if B6 else [(-38, 86), (38, 88), (-38, 161), (38, 176), (-38, 249), (37, 250)], [], [circ(0, y, 21, 32) for y in (CY[1],)] + [circ(0, COVER_MID[1], 10, 24)], 146))
    # PCV valve in its grommet
    a = PCV_AX; c = P(*PCV_C); part('hd_pcv_grommet', lathe([(-.006, .0062), (-.006, .0092), (-.004, .0096), (-.0032, .0083), (.0006, .0083), (.0007, .0132), (.0030, .0132), (.0044, .0120), (.0046, .0100), (.0046, .0062)], c, a, 36, 'rubber', closed=True))
    part('hd_pcv_valve', lathe([(-.012, .0030), (-.012, .0058), (.0047, .0061), (.0047, .0098), (.0080, .0098), (.0085, .0070), (.0125, .0068), (.0130, .0052), (.026, .0052), (.0265, .0062), (.0285, .0058), (.031, .0048), (.031, .0030)], c, a, 32, 'black_plastic', closed=True), ring(c + a * .0064, a, .0101, .0096, .0022, 'wire_BR', 32, .0002))
    # holders for the plug wires: a black comb across the valley with five fingers, four slots; a foot on the left goes forward under its screw
    y0, p, zf, zs = COMB_Y[0], COMB_P, 149, COMB_Z; tip = 173.4; ol = [(-20.0, zf + .05), (-14.6, zf + .05), (-14.2, zf + 7), (-13.2, zf + 8), (-3.4, zf + 8), (-2.4, zf + 7), (-2.0, zf + .05), (18.6, zf + .05)]
    F = [(k - 2) * p for k in range(5)][::-1]; r = 3.45
    for i, x in enumerate(F):
        hw = 1.35
        if i == 0: ol += [(20.6, zf + 9), (x + 1.7, tip)]
        else: ol.append((x + hw, tip))
        ol += [(x + .7, tip + 1.2), (x - .7, tip + 1.2)] if False else []
        if i < 4:
            ol.append((x - hw, tip)); c = x - p / 2; ol += [(c + r * math.cos(t), zs + r * math.sin(t)) for t in [math.radians(28 - 236 * k / 12) for k in range(13)]]
        else: ol += [(x - 1.7, tip), (-20.9, zf + 10)]
    pl = plate([(a_ / 1e3, b_ / 1e3) for a_, b_ in ol], .0024, P(0, y0, 0), (1, 0, 0), (0, 0, 1), material='black_plastic', bevel=.0003); t = [pl]
    for x in F: t.append(cyl(P(x, y0 - 2.1, tip + .2), P(x, y0 + 2.1, tip + .2), .0019, 'black_plastic', 16, bevel=.0006))                                       # rounded knobs: the wires snap in between them
    for x in (F[0] - .2, F[4] + .2): t.append(box(P(x, y0 - 1.6, zf + 11.5), (.0016, .0034, .021), 'black_plastic', .0005, 1))                                    # stiff edges of the two outer fingers
    t += [box(P(-8.3, y0 - 1.9, zf + 8.9), (.0120, .0040, .0016), 'black_plastic', .0005, 1), box(P(8.6, y0 - 2.0, zf + 6.8), (.0200, .0040, .0016), 'black_plastic', .0005, 1)]          # ledges
    ft = [(3.6, 1), (3.6, -3.5), (6.2, -6.5), (8.6, -10), (8.0, -14), (6.8, -19.5), (8.5, -22), (19.4, -22), (20.2, -21), (20.2, 1)]; hole = circ(14, y0 - 14.5, 2.4, 16)
    t.append(plate([(a_ / 1e3, b_ / 1e3) for a_, b_ in rp(ft, [0, 2, 3, 3, 3, 1.5, 1.5, 1.5, .8, 0], 3)], .0026, P(0, y0, zf + 1.35), (1, 0, 0), (0, 1, 0), [(.014, -.0145, .0024)], 'black_plastic', .0004)); t.append(box(P(19.2, y0 - 9.5, zf + 4), (.0016, .021, .006), 'black_plastic', .0006, 1))
    part('hd_wire_comb_1', *t); sc = P(14, y0 - 14.5, zf + 2.7); u_, w_ = V((1, 0, 0)), V((0, 1, 0))
    scr = [lathe([(-.012, 0), (-.012, .0019), (-.0112, .0023), (0, .0023), (0, .0052), (.0008, .0054), (.0014, .0050), (.0014, 0)], sc, (0, 0, 1), 24, 'zinc'), sub(slab(rp([(14 + 4.6 * math.cos(TAU * k / 6), y0 - 14.5 + 4.6 * math.sin(TAU * k / 6)) for k in range(6)], .5, 2), zf + 3.9, zf + 7.4, 'zinc', .4), box(sc + V((0, 0, .0044)), (.0052, .0011, .0030), 'zinc', 0), box(sc + V((0, 0, .0044)), (.0011, .0052, .0030), 'zinc', 0))]
    part('hd_wire_comb_screw_1', *scr); M = Matrix.Translation((0, DY(COMB_Y[0], COMB_Y[1]), 0)); same('hd_wire_comb_2', 'hd_wire_comb_1', M); same('hd_wire_comb_screw_2', 'hd_wire_comb_screw_1', M)
COMB_Y = [LY(y) for y in COMB['y']]; COMB_P = COMB['pitch'] * 1e3; COMB_Z = (COMB['z'] - DECK_Z) * 1e3
PIPE_X, PIPE_Y = (5, 121), -58          # 1994-2000: bolts of the breather pipe's brackets, from a photo straight down on a 1997 engine; their lugs end 11.5 above the joint
BRX, BRY = (0, 112), -61                                                       # 1.6 only: the breather pipe's lugs in front of the cover (x, y); their tops stand 146 above the deck
LUGS = {-1: (-124, 392), 1: (120, 411)}                                         # 1.6 only (x, y); their tops stand 155 above the deck
OILCAP = (57, 64) if B6 else (60, 58.5); NIP_Y = 96; PCV_Y = 235
PCV_C = (-94.6, PCV_Y, 174.2); PCV_AX = V((-.80, 0, .60))                    # the valve stands square on the outer slope of the hump
def PCV_ROD(a, b, r, seg): return rod(V(PCV_C) + PCV_AX * a, V(PCV_C) + PCV_AX * b, r, seg)

# ---------------------------------------------------------------- plugs, water side, sensors
def build_plugs():
    y = CY[0]; z = 33.6; f = lambda pr, m, c=False: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(0, y, z), (0, 0, 1), 24, m, closed=c); th = [(-19, 5.6), (-18.5, 6.3)]
    for i in range(12): th += [(-18 + i * 1.47, 6.95), (-17.3 + i * 1.47, 6.35)]
    hx = [(9.24 * math.cos(TAU * k / 6), y + 9.24 * math.sin(TAU * k / 6)) for k in range(6)]
    b = [f([(-19, 4.2)] + th + [(.2, 6.3), (.2, 10.2), (4, 10.2), (4.4, 9), (6.5, 9)] + [(6.5, 6), (-19, 4.2)][:1] + [(6.5, 4.2)], 'zinc', True), slab(rp(hx, 1, 2), z + 6.4, z + 17, 'zinc', .6), f([(17, 0), (17, 8.2), (18.6, 6.7), (19, 5.2)] + [(20 + i * 3 + d, r) for i in range(5) for d, r in ((0, 5.2), (.6, 5.6), (1.6, 5.6), (2.2, 5.0))] + [(36, 5), (41, 4.2), (41.5, 0)], 'white_plastic'), f([(41, 0), (41, 2.4), (42, 3.1), (43.5, 3.1), (44.3, 2.3), (46.5, 2.3), (47.2, 3.15), (49.6, 3.0), (50, 2.4), (50, 0)], 'steel'),
         f([(-19.6, 0), (-19.6, 2.1), (-14, 2.6), (-14, 0)], 'white_plastic'), f([(-20.6, 0), (-20.6, 1.25), (-19, 1.25), (-19, 0)], 'steel'), tube([P(5.3, y, z - 18.8), P(5.3, y, z - 20.6), P(4.4, y, z - 21.9), P(2.5, y, z - 22.3), P(-1.4, y, z - 22.3)], .00115, 'steel', 8), text('NGK', P(0, y - 5.65, z + 30), .0040, depth=.00005, material='black_paint')]
    part('hd_spark_plug_1', *b); part('hd_spark_plug_gasket_1', ring(P(0, y, z + .1), (0, 0, 1), .0098, .0069, .0018, 'steel', 32, .0006))
    for i in (1, 2, 3): M = Matrix.Translation((0, DY(y, CY[i]), 0)); same(f'hd_spark_plug_{i + 1}', 'hd_spark_plug_1', M); same(f'hd_spark_plug_gasket_{i + 1}', 'hd_spark_plug_gasket_1', M)
def build_water():
    wx, wz = WATER_PUMP[0] * 1e3, (WATER_PUMP[1] - DECK_Z) * 1e3; TZ = (TENSIONER[1] - DECK_Z) * 1e3; IZ = (IDLER[1] - DECK_Z) * 1e3; pb = [(p[0] * 1e3, (p[1] - DECK_Z) * 1e3) for p in WATER_PUMP_BOLTS]; tx, ix = TBX, IDLER[0] * 1e3; lowz = KZ + WATER_PUMP_LOW * 1e3
    iz = wz - 33; IFL = rp([(-18, iz + 2), (-14, iz + 16), (-4, iz + 19), (18.5, iz + 15), (18.5, iz - 12), (14, iz - 25), (2, iz - 25), (-16, iz - 9)], 5, 4); IB = [(-10, iz + 8), (8, iz - 17)]
    ol = rp([(-96, -6), (-52, -5), (-30, -4), (60, -4), (82, -8), (84, -34), (82, -62), (76, -78), (48, -86), (34, lowz), (16, lowz), (8, -118), (-20, -112), (-40, lowz + 26), (-62, lowz + 24), (-66, -84), (-92, -70), (-101, -50), (-101, -24)], 7, 4)
    duct = lambda q: loft([[P(x, 8 + a * math.cos(t) * (abs(math.cos(t)) + 1e-9) ** -.35, z + b_ * math.sin(t) * (abs(math.sin(t)) + 1e-9) ** -.35) for t in [TAU * i / 28 for i in range(28)]] for x, z, a, b_ in q], 'cast_alu')
    b = prism(ol, 19.2, 10); y1 = 19.2; g0, g1 = 19.95, 19.25
    add(b, rod((wx, 12, wz), (wx, 4.5, wz), 45, 48, 40), rod((wx, 6, wz), (wx, -9, wz), 21, 40, 17.5), rod((tx, 12, TZ), (tx, BY1 + 3.6, TZ), 13, 28), rod((ix, 12, IZ), (ix, BY1 + 2.4, IZ), 13, 28), *[rod((x, 14, z), (x, 6, z), 8.5, 24) for x, z in pb], rod((SPR_PIN[0], 12, SPR_PIN[1]), (SPR_PIN[0], BY1 + 6, SPR_PIN[1]), 5, 16))
    add(b, duct([(18, wz - 27, 9, 16), (40, wz - 31, 9.5, 16), (60, wz - 33, 10.5, 15.5), (77, wz - 33, 11, 15.5)]), side(IFL, 70, 78))
    for a in (20, 75, 130, 200, 250): t = math.radians(a); add(b, prism([(wx + 18 * math.cos(t - .12), wz + 18 * math.sin(t - .12)), (wx + 43 * math.cos(t - .04), wz + 43 * math.sin(t - .04)), (wx + 43 * math.cos(t + .04), wz + 43 * math.sin(t + .04)), (wx + 18 * math.cos(t + .12), wz + 18 * math.sin(t + .12))], 11, 3.8))
    sub(b, rod((wx, 25, wz), (wx, 7.5, wz), 40, 48), rod((wx, 20, wz), (wx, -20, wz), 15, 32), duct([(20, wz - 26, 5.5, 11), (40, wz - 31, 6.5, 12), (60, wz - 33, 7.5, 12), (82, wz - 33, 8.5, 11)]), *[rod((x, 30, z), (x, -5, z), 4.3, 16) for x, z in pb], *[rod((x, 14, z), (x, -20, z), 4.6, 16) for x, z in ((tx, TZ), (ix, IZ))], *[rod((84, y, z), (66, y, z), 3.2, 12) for y, z in IB])
    part('hd_water_pump', shine(b, lambda c, n: abs(n.y) > .99 and c[1] > 19 or n.x > .99 and c[0] > 77.9), cyl(P(*[SPR_PIN[0], BY1 + 7, SPR_PIN[1]]), P(SPR_PIN[0], BY1 + .2, SPR_PIN[1]), .0021, 'steel', 14, bevel=.0004))
    part('hd_water_pump_gasket', prism(offs(ol, .3), g0, g1, 'gasket', .05, [circ(wx, wz, 46, 48)] + [circ(x, z, 4.4, 16) for x, z in pb]))
    HF = LY(ALT_BELT_Y) - 5.2; pr = [(24, 0), (24, 4.9), (HF + 1.2, 4.9), (HF + .2, 4.4), (HF + .2, 0)]; part('hd_water_pump_shaft', lathe([(a / 1e3, r / 1e3) for a, r in pr], P(wx, 0, wz), (0, 1, 0), 28, 'steel_polished'))
    part('hd_water_pump_bearing', lathe([(a / 1e3, r / 1e3) for a, r in [(3, 5), (3, 14.9), (-17, 14.9), (-17, 5)]], P(wx, 0, wz), (0, 1, 0), 40, 'steel', closed=True)); part('hd_water_pump_seal', lathe([(a / 1e3, r / 1e3) for a, r in [(4, 5.1), (4, 14.7), (7, 14.7), (7, 12), (11, 11.4), (11, 5.1)]], P(wx, 0, wz), (0, 1, 0), 40, 'rubber', closed=True))
    im = [lathe([(a / 1e3, r / 1e3) for a, r in [(12, 5), (12, 36.5), (13.5, 36.5), (14.2, 12), (21, 10), (21, 5)]], P(wx, 0, wz), (0, 1, 0), 40, 'steel_dark', closed=True)]
    for i in range(6): a = TAU * i / 6; pts = [(wx + r * math.cos(a + (r - 10) * .022 + e * .8 / r), wz + r * math.sin(a + (r - 10) * .022 + e * .8 / r)) for e, rs in ((1, (10, 18, 27, 36.5)), (-1, (36.5, 27, 18, 10))) for r in rs]; im.append(prism(pts, 13, 23, 'steel_dark'))
    part('hd_water_pump_impeller', *im)
    # hub with three arms, pulley with four ribs
    hb = [(wx + r * math.cos(math.radians(a)), wz + r * math.sin(math.radians(a))) for i in range(3) for a, r in ((120 * i + 78, 27), (120 * i + 102, 27), (120 * i + 150, 15.5))]; hp = [(wx + 22 * math.cos(math.radians(120 * i + 90)), wz + 22 * math.sin(math.radians(120 * i + 90))) for i in range(3)]; PM = LY(ALT_BELT_Y); HF = PM - 5.2
    part('hd_water_pump_hub', prism(rp(hb, 5, 4), HF, HF + 5, 'steel', .5, [circ(x, z, 2.7, 14) for x, z in hp]), lathe([(a / 1e3, r / 1e3) for a, r in [(-17.4, 4.93), (-17.4, 13.5), (-40, 11.5), (HF + 4.8, 11.5), (HF + .2, 9.5), (HF + .2, 4.93)]], P(wx, 0, wz), (0, 1, 0), 28, 'steel', closed=True))
    R = 64; rim = [(PM - 5.8, R), (PM - 5.7, R)]
    for i in range(4): c = PM + (i - 1.5) * RIB_PITCH * 1e3; rim += [(c - .55, R - .2), (c - .25, R - .2)] if False else [(c - 1.42, R - 2.6), (c - .5, R), (c + .5, R)]
    rim += [(PM + 1.5 * RIB_PITCH * 1e3 + 1.42, R - 2.6), (PM + 5.75, R), (PM + 6.4, R), (PM + 6.4, R - 4.4), (PM - 5, R - 4.8), (PM - 5.2, 34.6), (HF - .05, 34), (HF - .05, 8), (HF - 2.4, 8), (HF - 2.4, 35.4), (HF - 2.4, R - 2.2), (PM - 6.6, R - .7)]
    if ALT_BELT_V: rim = [(PM - 7.4, R - .8), (PM - 6.8, R)] + [(PM + u * 1e3, R + v * 1e3) for u, v in V_GROOVE] + [(PM + 6.8, R), (PM + 7.4, R - .8), (PM + 3.8, R - 11.6), (HF - .05, R - 14), (HF - .05, 8), (HF - 2.4, 8), (HF - 2.4, R - 14.6), (PM + 1.6, R - 12.2), (PM - 3.6, R - 11.6)]          # pressed from two sheets, one groove
    pu = lathe([(a / 1e3, r / 1e3) for a, r in rim], P(wx, 0, wz), (0, 1, 0), 72, 'black_paint', closed=True); part('hd_water_pump_pulley', sub(pu, *[rod((x, HF + 5, z), (x, HF - 12, z), 3.2, 14) for x, z in hp]))
    for i, (x, z) in enumerate(hp, 1): part('hd_water_pump_pulley_bolt_1', fb((x, HF - 2.5, z), (0, -1, 0), 6, 10)) if i == 1 else same(f'hd_water_pump_pulley_bolt_{i}', 'hd_water_pump_pulley_bolt_1', Matrix.Translation(P(x, 0, z) - P(hp[0][0], 0, hp[0][1])))
    for i, (x, z) in enumerate(pb, 1): part('hd_water_pump_bolt_1', fb((x, 6, z), (0, -1, 0), 8, 32)) if i == 1 else same(f'hd_water_pump_bolt_{i}', 'hd_water_pump_bolt_1', Matrix.Translation(P(x, 0, z) - P(pb[0][0], 0, pb[0][1])))
    part('hd_water_pump_rubber', tube([P(-94, 14, -3.2), P(-40, 14, -2.2), P(40, 14, -2.2), P(88, 14, -4)], .0021, 'rubber', 10))
    # inlet pipe: from the pump out past the steering pump, with the socket for the heater's return pipe
    e = V((232, 4, .588 * 1e3 - DECK_Z * 1e3)); d = V((.97, -.24, -.10)).normalized(); so = V((98, 34, .488 * 1e3 - DECK_Z * 1e3))
    path = [V((79, 8, iz)), V((89, 8, iz + 1)), V((97, 10, iz + 12)), V((99.5, 13.4, iz + 34)), V((99.5, 13.4, iz + 78)), V((104, 13.4, e.z - 4)), V((124, 13.4, e.z + 7)), V((165, 12.4, e.z + 7)), e - d * 30, e]; pth = smooth_path([P(*p) for p in path], 5)
    p = join([tube(pth, [.0142 + .0016 * min(1, max(0, (i - 27) / 8)) for i in range(len(pth))], 'cast_alu', 28, wall=.0025), ring(P(*(e - d * 5)), d, .0172, .0150, .004, 'cast_alu', 32, .0009)]); fl = side(IFL, 79, 86); sub(fl, rod((70, 8, iz), (95, 8, iz), 11.7, 28), *[rod((70, y, z), (95, y, z), 4.2, 12) for y, z in IB])
    sk = rod((98, 12, so.z), (98, 34, so.z), 12, 28); sub(sk, rod((98, 12, so.z), (98, 40, so.z), 8.6, 28)); part('hd_water_inlet', p, fl, sk, sub(rod((99, -3.1, -66.5), (99, 2.5, -66.5), 6.5, 20), rod((99, -5, -66.5), (99, 2, -66.5), 3, 12)))
    part('hd_water_inlet_gasket', plate([(a / 1e3, b / 1e3) for a, b in IFL], .0009, P(78.5, 0, 0), (0, 1, 0), (0, 0, 1), [[(a / 1e3, b / 1e3) for a, b in h] for h in [circ(8, iz, 11.6, 24)] + [circ(y, z, 4.2, 12) for y, z in IB]], 'gasket', .0001))
    part('hd_water_inlet_bolt_1', fb((86, *IB[0]), (1, 0, 0), 8, 16)); same('hd_water_inlet_bolt_2', 'hd_water_inlet_bolt_1', Matrix.Translation(P(0, *IB[1]) - P(0, *IB[0]))); part('hd_water_inlet_oring', ring(P(98, 27, so.z), (0, 1, 0), .0088, .0066, .0022, 'rubber', 32, .001))
    if B6: thermo90()
    else: thermo94()
    # rear outlet to the heater
    rx, rz = 32, 34; ho = [(14, 14), (50, 54)]; ro = rp([(8, 8), (30, 10), (56, 34), (56, 60), (34, 58), (8, 34)], 8, 4); part('hd_rear_outlet_gasket', prism(ro, 416.05, 416.9, 'gasket', .05, [circ(rx, rz, 17, 32)] + [circ(x, z, 4.2, 14) for x, z in ho]))
    c = prism(ro, 417, 423); add(c, rod((rx, 420, rz), (rx, 431, rz), 19, 36, 13))
    if B6: a_ = V(ECT90); add(c, cyl(P(*(a_ - ECT_AX * 17)), P(*a_), .0088, 'cast_alu', 28))
    sub(c, *[rod((x, 400, z), (x, 440, z), 4.2, 14) for x, z in ho]); he = V((52, 440, .600e3 - DECK_Z * 1e3)); hd = V((.98, .2, 0)).normalized()
    if B6: sub(c, cyl(P(*(V(ECT90) - ECT_AX * 11)), P(*(V(ECT90) + ECT_AX * 5)), .0061, 'cast_alu', 24), rod((rx, 410, rz), (rx, 425, rz), 13, 28))
    part('hd_heater_outlet', c, tube(smooth_path([P(rx - 1, 424, rz), P(rx - 1, 432, rz), P(rx + 3, 436.5, rz), P(*(he - hd * 10)), P(*he)], 7), .0085, 'cast_alu', 24, wall=.0016), ring(P(*(he - hd * 3)), hd, .0095, .0080, .003, 'cast_alu', 24, .001)); [part(f'hd_heater_outlet_bolt_{i}', fb((x, 423, z), (0, 1, 0), 8, 22)) for i, (x, z) in enumerate(ho, 1)]
def thermo94():
    # thermostat housing on the front of the head, thermostat, outlet cover with the hose neck
    hx, h0, hz = 3, 28, 36; YJ = -106          # its joint, from two photos of 1.8 engines (+-6 mm)
    f0 = [(-26, 6), (32, 6), (32, 50), (-26, 50)]; ha = [(-19, 44), (25, 12)]; hc = [(31, 55), (-25, 17)]
    o = prism(rp([(-29, 10), (-14, 3), (22, 3), (35, 8), (35, 22), (24, 50), (-12, 54), (-29, 50)], 7, 4), -2.7, -11); add(o, rod((hx, -5, h0 + 1), (hx, -58, hz), 21, 40, 21.5), rod((hx, -52, hz), (hx, -58, hz), 21, 40, 28), rod((hx, -57.9, hz), (hx, YJ, hz), 28, 40, 28.5), prism(rp([(hx - 18, hz - 26), (hx + 14, hz - 28), (hc[0][0] + 9, hc[0][1] - 5), (hc[0][0] + 6, hc[0][1] + 8), (hx + 6, hz + 28), (hx - 16, hz + 26), (hx - 28, hz + 7), (hc[1][0] - 9, hc[1][1] + 5), (hc[1][0] - 7, hc[1][1] - 8)], 7, 4), YJ + 11, YJ))
    NP = [((17, -19, 15), (36, -20, 11), (51, -23, 9)), ((21, -25, 27), (38, -26, 25), (53, -29, 23))]
    for a, b, c in NP: add(o, rod(a, V(a) + (V(b) - V(a)) * .55, 6, 18))
    sub(o, rod((hx, 6, h0 - 1), (hx, -62, hz), 16, 36), rod((hx, -61, hz), (hx, YJ - 11, hz), 23, 36, 23.5), rod((hx, YJ + 3.2, hz), (hx, YJ - 5, hz), 24, 36)); [sub(o, rod((x, 5, z), (x, -20, z), 4.3, 14)) for x, z in ha]; [sub(o, rod((x, YJ - 5, z), (x, YJ + 18, z), 3.3, 12)) for x, z in hc]
    part('hd_thermostat_housing', o, *[tube(smooth_path([P(*(V(a) + (V(b) - V(a)) * .3)), P(*b), P(*c)], 4), .0043, 'zinc_yellow', 16, wall=.001) for a, b, c in NP]); part('hd_thermostat_oring', ring(P(hx, -1.2, h0), (0, 1, 0), .0196, .0168, .0028, 'rubber', 40, .0012))
    for i, (x, z) in enumerate(ha, 1): part(f'hd_thermostat_housing_bolt_{i}', fb((x, -11, z), (0, -1, 0), 8, 24))
    part('hd_thermostat', lathe([(a / 1e3, r / 1e3) for a, r in [(YJ + 1.0, 14), (YJ + 1.0, 23.6), (YJ + 2.6, 23.6), (YJ + 2.6, 17.4), (YJ + 5, 16.6), (YJ + 5, 14)]], P(hx, 0, hz), (0, 1, 0), 40, 'brass', closed=True), rod((hx, YJ + 1, hz), (hx, YJ + 3.4, hz), 14.4, 32, material='brass'), rod((hx, YJ + 3, hz), (hx, YJ + 24, hz), 6.5, 24, material='copper'), spring(P(hx, YJ + 5, hz), P(hx, YJ + 19, hz), .0105, .0016, 4, 'steel', 8), box(P(hx, YJ - 4.5, hz), (.028, .0016, .008), 'steel', .0004), *[tube([P(hx + e * 14, YJ + 1.4, hz), P(hx + e * 11, YJ - 4.5, hz)], .0018, 'steel', 8) for e in (-1, 1)], *[tube([P(hx + e * 15, YJ + 3, hz), P(hx + e * 14, YJ + 19.5, hz), P(hx + e * 5, YJ + 20, hz)], .0014, 'steel', 8) for e in (-1, 1)], ring(P(hx, YJ + 1.8, hz + 18.5), (0, 1, 0), .0022, .0008, .0036, 'brass', 14, .0003))
    fo = rp([(hx - 18, hz - 26), (hx + 14, hz - 28), (hc[0][0] + 9, hc[0][1] - 5), (hc[0][0] + 6, hc[0][1] + 8), (hx + 6, hz + 28), (hx - 16, hz + 26), (hx - 28, hz + 7), (hc[1][0] - 9, hc[1][1] + 5), (hc[1][0] - 7, hc[1][1] - 8)], 7, 4); part('hd_thermostat_gasket', prism(fo, YJ - .05, YJ - .85, 'gasket', .05, [circ(hx, hz, 23.8, 40)] + [circ(x, z, 4.3, 14) for x, z in hc]))
    YC = YJ - .9; E_ = V((-62, -154, .600e3 - DECK_Z * 1e3)); dn = V((-.92, -.39, 0)).normalized(); c = prism(fo, YC, YC - 7); add(c, rod((hx, YC - 3, hz), (hx, YC - 27, hz), 24.5, 40, 21)); bend = [V((hx, YC - 7, hz)), V((hx, YC - 19, hz)), V((hx - 4, YC - 30, hz)), V((-14, YC - 37, hz - 1)), E_ - dn * 28, E_ - dn * 14, E_]; pth = smooth_path([P(*p) for p in bend], 7)
    neck = weld(tube(pth, [.0205 - .0045 * min(1, i / 18) for i in range(len(pth))], 'cast_alu', 32)); add(c, neck); sub(c, solid2([(-90, None, -30), (90, None, -30), (90, None, 100), (-90, None, 100)], YC, YC + 40)); add(c, rod((hx, YC - 26.9, hz), (hx, YC - 35, hz), 20.5, 36, 13)); core = smooth_path([P(*p) for p in bend[:-1] + [E_ + dn * 6]], 7); sub(c, weld(tube(core, [.0172 - .0040 * min(1, i / 18) for i in range(len(core))], 'cast_alu', 28)), rod((hx, YC + 2, hz), (hx, YC - 22, hz), 20.5, 36, 17), *[rod((x, YC + 9, z), (x, YC - 40, z), 4.3, 14) for x, z in hc])
    part('hd_thermostat_cover', c, ring(P(*(E_ - dn * 5)), dn, .0172, .0150, .004, 'cast_alu', 32, .0009)); [part(f'hd_thermostat_cover_bolt_{i}', fb((x, YC - 7, z), (0, -1, 0), 8, 24)) for i, (x, z) in enumerate(hc, 1)]
TH90 = V((-.003, -.212, .634)); TN90 = V((0, .4226, .9063)); FAN90 = V((-.0149, -.2055, .676)); NECK90 = V((-.032, -.262, .665))          # 1.6, car metres, from three photos solved together: middle of the cover's joint, its axis, top of the switch's tower, end of the hose neck
def thermo90():
    """The 1.6's: a pipe runs forward from the head under the timing cover into an upright pot with the thermostat; the cover is screwed on from above, with the hose neck to the front right and the fan's switch on its top."""
    c, n = TH90, TN90; e = V((0, n.z, -n.y)); X = V((1, 0, 0)); at = lambda a, b, h: c + (X * a + e * b + n * h) / 1e3; f = lambda a, b, h0, h1, r, r2=None, seg=32, m='cast_alu': cyl(at(a, b, h0), at(a, b, h1), r / 1e3, m, seg, r2=None if r2 is None else r2 / 1e3)
    t = lambda pr, m, seg=40, closed=False, a=0, b=0: lathe([(h / 1e3, q / 1e3) for h, q in pr], at(a, b, 0), n, seg, m, closed=closed)
    hs = [(34, 14.5), (-34, -14.5)]; k0 = math.atan2(14.5, 34); ol = [(29.5 * math.cos(k0 + math.radians(q)), 29.5 * math.sin(k0 + math.radians(q))) for q in range(40, 141, 10)]; ear = lambda s_: [(s_ * 34 + 8.5 * math.cos(q), s_ * 14.5 + 8.5 * math.sin(q)) for q in [k0 + (0 if s_ > 0 else math.pi) + math.radians(w) for w in range(-60, 61, 20)]]
    ol = ear(1) + ol + ear(-1) + [(-x, -y) for x, y in ol]; fl = lambda h0, h1, m='cast_alu', holes=(), bv=.0006: plate([(x / 1e3, y / 1e3) for x, y in ol], (h1 - h0) / 1e3, at(0, 0, (h0 + h1) / 2), X, e, [[(x / 1e3, y / 1e3) for x, y in q] for q in holes], m, bv)
    ha = [(-19, 44), (25, 12)]; hx, h0 = 3, 28; W = lambda x, y, z: V((x, y, z)); y1 = P(0, -11, 0).y
    # housing
    o = prism(rp([(-29, 10), (-14, 3), (22, 3), (35, 8), (35, 22), (24, 50), (-12, 54), (-29, 50)], 7, 4), -2.7, -11); pipe = [W(.003, y1 + .005, .5945), W(.003, -.12, .5945), W(.001, -.17, .5945), W(-.003, -.222, .598)]
    add(o, cyl(pipe[0], pipe[1], .0215, 'cast_alu', 40), cyl(pipe[1] + V((0, .002, 0)), pipe[3], .0215, 'cast_alu', 40, r2=.0225), f(0, 0, -42, -7.5, 24.5, 27.5, 44), fl(-8, -.05), *[f(a, b, -20, -4, 7.5, seg=24) for a, b in hs], f(0, 0, -47, -41.8, 15, 24.5, 44)); np0, np1 = W(.012, -.2275, .601), W(.041, -.2245, .601); d = (np1 - np0).normalized(); add(o, cyl(np0, np0 + d * .020, .0068, 'cast_alu', 24))
    sub(o, cyl(P(hx, 6, h0), pipe[1], .0165, 'cast_alu', 36), cyl(pipe[1] + V((0, .003, 0)), pipe[3], .0165, 'cast_alu', 36), f(0, 0, -38, 5, 20.5, 23.5, 44), f(0, 0, -3.2, 5, 25.4, seg=44), *[f(a, b, -18, 5, 3.4, seg=14) for a, b in hs], cyl(np0, np0 + d * .03, .0042, 'cast_alu', 14)); [sub(o, rod((x, 5, z), (x, -20, z), 4.3, 14)) for x, z in ha]
    part('hd_thermostat_housing', o, tube([np0 + d * .012, np1], .0043, 'zinc_yellow', 16, wall=.001), ring(np1 - d * .002, d, .0052, .0040, .002, 'zinc_yellow', 16, .0005)); part('hd_thermostat_oring', ring(P(hx, -1.2, h0), (0, 1, 0), .0196, .0168, .0028, 'rubber', 40, .0012))
    for i, (x, z) in enumerate(ha, 1): part(f'hd_thermostat_housing_bolt_{i}', fb((x, -11, z), (0, -1, 0), 8, 24))
    # thermostat with a main and a small second valve
    part('hd_thermostat', t([(-3.0, 14), (-3.0, 25), (-1.4, 25), (-1.4, 18), (3.5, 16.5), (3.5, 14)], 'brass', closed=True), f(-2, 0, -3, -.8, 13.8, m='brass'), f(-2, 0, -34, -2.5, 6.5, m='copper', seg=24), spring(at(-2, 0, -5), at(-2, 0, -22), .0105, .0016, 4, 'steel', 8), *[tube([at(-2 + q * 14.2, 0, -2.6), at(-2 + q * 14, 0, -23), at(-2 + q * 5.5, 0, -23.6)], .0014, 'steel', 8) for q in (-1, 1)], *[tube([at(-2 + q * 14, 0, 3), at(-2 + q * 10, 0, 9), at(-2, 0, 9.5)], .0016, 'steel', 8) for q in (-1, 1)], f(14.5, 12, -1.6, 3, 4.8, m='brass', seg=20), f(14.5, 12, 3, 6, 3.6, 2.2, m='steel', seg=20), f(14.5, 12, -12, -2.9, 3.2, m='copper', seg=16))
    part('hd_thermostat_gasket', fl(0, .8, 'gasket', [circ(0, 0, 25.2, 40)] + [circ(a, b, 4.3, 14) for a, b in hs], .00005))
    # cover
    k = fl(.85, 8.5); nk = [at(1, 0, 14), at(-1, -14, 19), NECK90 + V((.022, .019, -.001)), NECK90]; path = smooth_path(nk, 7); s0 = FAN90 - c; sa, sb, sh = s0.x * 1e3, s0.dot(e) * 1e3, s0.dot(n) * 1e3
    add(k, lathe([(h / 1e3, q / 1e3) for h, q in [(8.2, 27), (13, 26), (20, 23.5), (27, 18.5), (31, 11), (32, 0)]], at(0, 0, 0), n, 48, 'cast_alu'), weld(tube(path, [.0205 - .0050 * min(1, i / 11) for i in range(len(path))], 'cast_alu', 32)), f(sa, sb, 12, sh, 12.2, 11.2, 32), *[f(a, b, 4, 13, 7.6, seg=24) for a, b in hs])
    core = smooth_path(nk[:-1] + [NECK90 + (NECK90 - nk[2]).normalized() * .006], 7); sub(k, lathe([(h / 1e3, q / 1e3) for h, q in [(-2, 23.5), (9, 23.5), (18, 20.5), (24, 15.5), (27.5, 8), (28, 0)]], at(0, 0, 0), n, 44, 'cast_alu'), weld(tube(core, [.0165 - .0037 * min(1, i / 11) for i in range(len(core))], 'cast_alu', 28)), f(sa, sb, 10, sh + 5, 6.6, seg=24), *[f(a, b, -2, 20, 4.3, seg=14) for a, b in hs])
    d = (NECK90 - nk[2]).normalized(); part('hd_thermostat_cover', tidy(k), ring(NECK90 - d * .004, d, .0170, .0150, .004, 'cast_alu', 32, .0009)); [part(f'hd_thermostat_cover_bolt_{i}', bolt(at(a, b, 13), n, .008, .028, 'zinc_yellow')) for i, (a, b) in enumerate(hs, 1)]
    # switch of the radiator fan: closes at 97 degrees
    q = lambda pr, m, closed=False, seg=28: t([(h + sh, w) for h, w in pr], m, seg, closed, sa, sb); hexa = lambda h, w: [at(sa + w * math.cos(TAU * i / 6), sb + w * math.sin(TAU * i / 6), sh + h) for i in range(6)]
    part('hd_fan_switch', q([(-30, 0), (-30, 3.6), (-17, 4), (-17, 6.4), (.2, 6.4), (.2, 0)], 'brass'), loft([hexa(.2, 10.6), hexa(8.4, 10.6), hexa(9, 9.9)], 'brass'), q([(9, 0), (9, 7.4), (11, 7.4), (11, 8.4), (25, 8.4), (25, 6.8), (13, 6.8), (13, 0)], 'black_plastic'), *[box(at(sa + g * 2.8, sb, sh + 18), (.0008, .0024, .011), 'brass', .0001) for g in (-1, 1)])
    part('hd_fan_switch_oring', q([(-1.4, 6.5), (-1.4, 8.6), (.1, 8.6), (.1, 6.5)], 'rubber', True))
def cas90():
    """Cam angle sensor of the 1.6: at the rear of the intake cam; a drum with a wide cap, its four-pin socket on the side towards the wing, two screws beside it."""
    x, z = XC, CZ; f = lambda pr, m='cast_alu', seg=56: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(x, 0, z), (0, 1, 0), seg, m); bx = lambda x0, x1, y0, y1, z0, z1, m='cast_alu', bv=.0012: box(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 1e3, (y1 - y0) / 1e3, (z1 - z0) / 1e3), m, bv)
    b = f([(405, 0), (405, 17), (406, 22.6), (411, 23.2), (411.2, 21.4), (414, 21.4), (414.2, 23.2), (424.6, 23.2), (424.6, 28), (427, 29.5), (446, 29.5), (446, 0)])
    tb = prism(rp([(x - 26, z + 8), (x - 40, z - 24), (x - 32, z - 44), (x - 14, z - 48), (x + 14, z - 30)], 7, 4), 424.5, 431); arc = [(x + r_ * math.cos(math.radians(a)), z + r_ * math.sin(math.radians(a))) for r_, aa in ((45.4, range(222, 247, 3)), (37.4, range(246, 221, -3))) for a in aa]; sub(tb, prism(arc, 420, 440)); add(b, tb, bx(x - 34, x - 14, 429.5, 445.9, z - 21, z + 25)); sub(b, bx(x - 40, x - 25, 432, 443.5, z - 12.5, z + 16.5, bv=0))
    cp = f([(446.1, 0), (446.1, 37.5), (450, 37.5), (450.2, 36), (464, 35.4), (469, 33), (472.5, 27), (474, 18), (474.2, 0)]); add(cp, *[rod((x + 37.5 * math.cos(a), 446.1, z + 37.5 * math.sin(a)), (x + 37.5 * math.cos(a), 450.5, z + 37.5 * math.sin(a)), 5.2, 20) for a in [math.radians(q) for q in (80, 200, 320)]])
    sk = bx(x - 40, x - 25.2, 432.2, 443.3, z - 12.3, z + 16.3, 'black_plastic', .001); sub(sk, bx(x - 45, x - 28, 433.7, 441.8, z - 10.8, z + 14.8, bv=0)); pins = [box(P(x - 33.5, 437.7, z + 2 + (i - 1.5) * 6.2), (.0110, .0008, .0022), 'brass', .0002) for i in range(4)]
    part('hd_cas', b, cp, sk, *pins, *[fb((x - 34, 437.7, z + c), (-1, 0, 0), 4, 9, 'zinc_yellow') for c in (-16.8, 20.8)], *[fb((x + 37.5 * math.cos(a), 450.5, z + 37.5 * math.sin(a)), (0, 1, 0), 4, 8, 'zinc') for a in [math.radians(q) for q in (80, 200, 320)]])
ECT90 = (34, 433.5, 47); ECT_AX = V((.12, .42, .90)).normalized()                       # seat of the ECU's coolant sensor on the 1.6's rear outlet
def build_sensors():
    CX = XC
    # coolant sensor for the ECU (two pins), sender for the gauge (one blade)
    f = lambda pr, x, z, m, seg=28, c=False: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(x, 417, z), (0, 1, 0), seg, m, closed=c); hexa = lambda x, z, af, y0, y1, m: prism([(x + af / 1.732 * math.cos(TAU * i / 6), z + af / 1.732 * math.sin(TAU * i / 6)) for i in range(6)], y0, y1, m, .4)
    if B6:                                                                       # screwed into the top of the rear outlet; the hole in the head carries a capped nipple
        g = lambda pr, m, seg=28: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(*ECT90), ECT_AX, seg, m); u = ECT_AX; e1 = V((1, 0, 0)); e2 = u.cross(e1).normalized(); at = lambda h, a=0, c=0: P(*ECT90) + (u * h + e1 * a + e2 * c) / 1e3; M3 = Matrix((e1, e2, u)).transposed()
        bx = lambda h, a, c, sz, m, bv: box(at(h, a, c), [q / 1e3 for q in sz], m, bv, rot=M3)
        hx = [(9.8 * math.cos(TAU * i / 6), 9.8 * math.sin(TAU * i / 6)) for i in range(6)]
        part('hd_ect_sensor', g([(-16, 0), (-16, 3.6), (-9, 4), (-9, 5.9), (1.6, 5.9), (1.6, 0)], 'brass'), loft([[at(h, a, c) for a, c in hx] for h in (1.5, 7.5)], 'brass'), g([(7.5, 0), (7.5, 7.2), (11.5, 7.2), (11.5, 0)], 'black_plastic'), sub(bx(18.5, 0, 0, (19, 13, 15), 'black_plastic', .0015), bx(22, 0, 0, (15.5, 9.5, 12), 'black_plastic', .0008)), bx(18.5, 0, 7.4, (6, 2.2, 10), 'black_plastic', .0006), *[bx(20, e * 3.2, 0, (2.2, .7, 9), 'brass', .0002) for e in (-1, 1)])
        part('hd_ect_washer', ring(at(.8), u, .0095, .0061, .0014, 'copper', 28, .0004))
        part('hd_rear_nipple', lathe([(a / 1e3, r / 1e3) for a, r in ((-12, 2.6), (-12, 5.7), (0, 5.9), (0, 8), (4, 8), (4, 5), (18, 5), (19, 5.6), (20.5, 5.2), (21, 4.4), (21, 2.6))], P(-14, 417, 34), (0, 1, 0), 24, 'zinc', closed=True))
        part('hd_rear_cap', lathe([(a / 1e3, r / 1e3) for a, r in ((5, 5.1), (5, 8), (24, 8), (25, 7), (25, 0), (22, 0), (22, 5.1))], P(-14, 417, 34), (0, 1, 0), 24, 'rubber', closed=True), ring(P(-14, 430, 34), (0, 1, 0), .0088, .0081, .006, 'zinc', 24, .0002), *[box(P(-14 + e * 4, 430, 45), (.0012, .005, .008), 'zinc', .0002) for e in (-1, 1)])
    else:
        x, z = -14, 34; part('hd_ect_sensor', f([(-20, 0), (-20, 3.6), (-9, 4), (-9, 5.9), (0, 5.9), (0, 0)], x, z, 'brass'), hexa(x, z, 19, 418.6, 425, 'brass'), rod((x, 425, z), (x, 430, z), 7.2, 28, material='black_plastic'), sub(box(P(x, 437, z), (.019, .015, .013), 'black_plastic', .0015), box(P(x, 440, z), (.0155, .012, .0095), 'black_plastic', .0008)), box(P(x, 437, z + 7.4), (.006, .010, .0022), 'black_plastic', .0006), *[box(P(x + e * 3.2, 438.5, z), (.0022, .009, .0007), 'brass', .0002) for e in (-1, 1)])
        part('hd_ect_washer', ring(P(x, 417.8, z), (0, 1, 0), .0095, .0061, .0014, 'copper', 28, .0004))
    x, z = -42, 36; part('hd_temp_sender', f([(-15, 0), (-15, 3.4), (-9, 3.6), (-9, 4.6), (1, 4.9), (1, 0)], x, z, 'brass'), hexa(x, z, 12, 418, 424, 'brass'), rod((x, 424, z), (x, 428, z), 4, 20, material='black_plastic'), box(P(x, 434, z), (.0063, .013, .0008), 'brass', .0002))
    # cam angle sensor: slotted tab, body, black cap with a four-pin socket, drive dog
    z = CZ; n0 = set(PARTS); b = lathe([(a / 1e3, r / 1e3) for a, r in [(405, 0), (405, 17), (406, 22.6), (411, 23.2), (411.2, 21.4), (414, 21.4), (414.2, 23.2), (424.6, 23.2), (424.6, 27), (430, 28.5), (434, 33.5), (446, 34.5), (452, 34.5), (452, 0)]], P(CX, 0, z), (0, 1, 0), 56, 'cast_alu'); sl = []
    tab = [(CX - 26, z + 8), (CX - 40, z - 24), (CX - 32, z - 44), (CX - 14, z - 48), (CX + 14, z - 30)]; tb = prism(rp(tab, 7, 4), 424.5, 431); arc = [(CX + r_ * math.cos(math.radians(a)), z + r_ * math.sin(math.radians(a))) for r_, aa in ((45.4, range(222, 247, 3)), (37.4, range(246, 221, -3))) for a in aa]; sub(tb, prism(arc, 420, 440)); add(b, tb)
    add(b, rod((CX - 20, 440, z + 24), (CX - 20, 452, z + 24), 6, 20), rod((CX + 22, 440, z - 22), (CX + 22, 452, z - 22), 6, 20), rod((CX - 24, 440, z - 20), (CX - 24, 452, z - 20), 6, 20)); cp = lathe([(a / 1e3, r / 1e3) for a, r in [(452.1, 0), (452.1, 34.3), (456, 34.3), (464, 32.5), (469, 27), (470, 22), (470, 0)]], P(CX, 0, z), (0, 1, 0), 56, 'cast_alu'); add(cp, box(P(CX + 1, 464, z + 14), (.044, .020, .026), 'cast_alu', .004))
    sk = sub(box(P(CX + 1, 474, z + 16), (.034, .024, .017), 'black_plastic', .002), box(P(CX + 1, 480, z + 16), (.030, .022, .013), 'black_plastic', .001)); pins = [box(P(CX + 1 + (i - 1.5) * 6.4, 477, z + 16), (.0024, .014, .0008), 'brass', .0002) for i in range(4)]
    dog = [rod((CX, 404.3, z), (CX, 407, z), 9, 28, material='steel'), box(P(CX, 402.4, z), (.022, .0056, .0050), 'steel', .0005)]
    if B6: cas90()
    else: part('hd_cas', b, cp, sk, *pins, box(P(CX + 1, 474, z + 25.4), (.010, .012, .0025), 'black_plastic', .0006), *[fb((CX + a, 456 if a > -30 else 456, z + c), (0, 1, 0), 4, 6, 'zinc') for a, c in ((-20, 24), (22, -22), (-24, -20))])
    part('hd_cas_drive', *dog, smooth=30); part('hd_cas_oring', tube([P(CX + 22.6 * math.cos(TAU * i / 48), 412.6, z + 22.6 * math.sin(TAU * i / 48)) for i in range(48)], .0014, 'rubber', 10, closed=True))
    a = math.radians(234); part('hd_cas_bolt', fb((CX + 41.4 * math.cos(a), 431, z + 41.4 * math.sin(a)), (0, 1, 0), 8, 24), ring(P(CX + 41.4 * math.cos(a), 431.8, z + 41.4 * math.sin(a)), (0, 1, 0), .0095, .0043, .0016, 'zinc_yellow', 24, .0003))
    # engine lifting eyes
    for nme, x, y, zb, dy in (('front', 114, 27, 112, 1), ('rear', -114, 399, 112, 1)):
        s = 1 if x > 0 else -1; o = plate([(q[0] / 1e3, q[1] / 1e3) for q in rp([(-10, -12), (10, -12), (12.5, 12), (16, 32), (16, 65), (-16, 65), (-16, 32), (-12.5, 12)], [8, 8, 8, 8, 15.5, 15.5, 8, 8], 5)], .0045, P(s * HX, y, zb), (0, 1, 0), (0, 0, 1), [(0, 0, .0053), [(q[0] / 1e3, q[1] / 1e3) for q in oval(0, 42, 9.2, 16.5)]], 'zinc', .0008); part(f'hd_hanger_{nme}', o); part(f'hd_hanger_bolt_{nme}', fb((s * (HX + 2.3), y, zb), (s, 0, 0), 10, 24))

build_head(); build_valves(); build_cams(); build_belt(); build_covers(); build_cover(); build_plugs(); build_water(); build_sensors(); close_('hd_head', 'hd_timing_cover_upper')
export('head')
