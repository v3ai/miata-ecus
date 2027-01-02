"""Makes pieces solid, so that a cut through them fills cleanly. `from fusion import *` after `from lib import *`: `part` collects the pieces, `carve(host, guests)` takes what stands in a
host out of it, `flush()` finishes everything and must run before `mirror` or `export`."""
import bpy, bmesh, lib, math
import numpy as np
from lib import apply, copy, new
# --- solids: every piece is stored closed, pieces of one material that touch are fused, and what sits inside something is taken out of it
def outward(o):
    apply(o)
    if o.get('solid') == len(o.data.polygons): return o
    was = closed(o); bm = bmesh.new(); bm.from_mesh(o.data)
    if not was: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)          # a closed mesh is not welded: that would only pinch thin places together
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    seen = set()
    for f in bm.faces:
        if f in seen: continue
        isl = [f]; seen.add(f)
        for g in isl:
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); isl.append(h)
        c = f.verts[0].co.copy(); v = 0
        for g in isl:
            p = [l.vert.co - c for l in g.loops]
            for i in range(1, len(p) - 1): v += p[0].dot(p[i].cross(p[i + 1]))
        if v < 0: bmesh.ops.reverse_faces(bm, faces=isl)
    bm.to_mesh(o.data); bm.free(); return o
def pts(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def bb_(o): p = pts(o); return p.min(0), p.max(0)
def near(a, b, e=1e-6): return bool((a[0] < b[1] + e).all() and (b[0] < a[1] + e).all())
def vol_(o):
    m = o.data; m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', t); p = pts(o); p = p - p.mean(0); a, b, c = (p[t.reshape(-1, 3)[:, k]] for k in range(3)); return float(np.einsum('ij,ij->', a, np.cross(b, c)) / 6)
def closed(o): m = o.data; k = np.empty(len(m.loops), int); m.loops.foreach_get('edge_index', k); return bool((np.bincount(k, minlength=len(m.edges)) == 2).all())
def boole(o, ts, op, nudge=True):
    """o UNION / DIFFERENCE the objects ts with watertight result; keeps o as it was when the solver fails."""
    ts = ts if isinstance(ts, (list, tuple)) else [ts]; v0 = vol_(o); old = o.data
    if not closed(o) or not all(closed(t) for t in ts): print('   not closed:', o.name, [t.name for t in ts if not closed(t)]); return False
    col = bpy.data.collections.new('b'); [col.objects.link(t) for t in ts]; ok = False
    for sv in ('MANIFOLD', 'EXACT'):
        m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.operand_type = 'COLLECTION'; m.collection = col; m.solver = sv; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear()
        if len(me.polygons):
            o.data = me; v1 = vol_(o); ok = closed(o) and (v1 > v0 * .98 if op == 'UNION' else 0 < v1 < v0 * 1.02)
            if ok: o['solid'] = len(me.polygons); break
        o.data = old
    bpy.data.collections.remove(col)
    if not ok and len(ts) > 1: return all([boole(o, t, op) for t in ts])
    if not ok and nudge:          # faces that lie in one plane: try again 0.02 mm aside
        ts[0].data.transform(lib.Matrix.Translation((2e-5, 1.7e-5, -1.3e-5))); ts[0].data.update(); return boole(o, ts, op, False)
    if not ok: print('   boolean failed:', op, o.name, [t.name for t in ts], sv, 'volume before and after', v0, v1)
    return ok
def cut(o, tools, op='DIFFERENCE', keep=False):
    """like lib.cut, but closed pieces stay closed"""
    tools = tools if isinstance(tools, (list, tuple)) else [tools]; outward(o); [outward(t) for t in tools]
    for t in tools: t.data.materials.clear(); t.data.materials.append(o.data.materials[0]); t.data.polygons.foreach_set('material_index', [0] * len(t.data.polygons))
    if not boole(o, tools, op): lib.cut(o, tools, op, True)
    if not keep: [bpy.data.objects.remove(t) for t in tools]
    return o
def islands(o):
    """loose pieces of a mesh as objects of their own; open ones stay together"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    if any(len(e.link_faces) != 2 for e in bm.edges): print('   open mesh:', o.name); bm.free(); return [o]
    seen = {}; sets = []
    for v in bm.verts:
        if v.index in seen: continue
        q = [v]; seen[v.index] = len(sets)
        for w in q:
            for e in w.link_edges:
                x = e.other_vert(w)
                if x.index not in seen: seen[x.index] = len(sets); q.append(x)
        sets.append(q)
    if len(sets) < 2: bm.free(); return [o]
    ms = list(o.data.materials); out = []; F = [[] for _ in sets]
    for f in bm.faces: F[seen[f.verts[0].index]].append(f)
    for q, fs in zip(sets, F):
        ix = {v.index: i for i, v in enumerate(q)}; p = new(o.name, [v.co for v in q], [[ix[v.index] for v in f.verts] for f in fs]); [p.data.materials.append(m) for m in ms]; out.append(p)
    bm.free(); bpy.data.objects.remove(o); return out
def fuse(objs):
    """one solid from overlapping pieces of the same material"""
    objs = [q for o in objs for q in islands(outward(o))]; box_ = [bb_(o) for o in objs]; left = set(range(len(objs))); out = []
    while left:
        i = min(left); left.discard(i); grp = [i]
        for g in grp:
            for j in [j for j in left if near(box_[g], box_[j])]: left.discard(j); grp.append(j)
        a, rest = objs[i], [objs[j] for j in grp[1:]]
        if rest and boole(a, rest, 'UNION'): [bpy.data.objects.remove(o) for o in rest]; rest = []
        out += [a] + rest
    return out
def plate(outline, thick, at=(0, 0, 0), u=(1, 0, 0), v=(0, 0, 1), holes=(), material='steel', bevel=.0008, name='plate', seg=2):
    """like lib.plate; when its filling fails (holes that touch), the holes are cut one by one"""
    o = lib.plate(outline, thick, at, u, v, holes, material, bevel, name, seg); outward(o)
    if closed(o): return o
    bpy.data.objects.remove(o); q = [p for p, r in zip(outline, list(outline[1:]) + [outline[0]]) if math.dist(p, r) > 1e-5]; o = outward(lib.plate(q, thick, at, u, v, (), material, bevel, name, seg))
    circle = lambda h: [(h[0] + h[2] * math.cos(math.tau * k / 24), h[1] + h[2] * math.sin(math.tau * k / 24)) for k in range(24)] if len(h) == 3 and not hasattr(h[0], '__len__') else h
    return cut(o, [lib.plate(circle(h), thick * 3, at, u, v, (), material, 1e-5, name, 1) for h in holes]) if holes else o
def tidy(o, deg=1.):
    """flat neighbours that a boolean left in splinters become one face again; undone when the piece would not stay closed"""
    if not closed(o): return
    old, v0 = o.data, vol_(o); bm = bmesh.new(); bm.from_mesh(old); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(deg), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = old.copy(); bm.to_mesh(me); bm.free(); o.data = me
    if not closed(o) or abs(vol_(o) - v0) > 1e-3 * abs(v0):
        o.data = old
        if deg > .3: tidy(o, deg * .4)
def settle(o):
    """the joined part once more: hanging triangles go, a hole of a few edges gets its face back; kept only when that leaves fewer open edges and the same volume"""
    me = o.data; n = lambda b: sum(len(e.link_faces) != 2 for e in b.edges); bm = bmesh.new(); bm.from_mesh(me); k = n(bm); v = bm.calc_volume()
    if k:
        for _ in range(6):
            fl = [f for f in bm.faces if all(len(e.link_faces) != 2 for e in f.edges)]; seen = {}
            for f in {f for e in bm.edges if len(e.link_faces) > 2 for f in e.link_faces}: seen.setdefault(frozenset(f.verts), []).append(f)
            fl = set(fl) | {f for q in seen.values() if len(q) > 1 for f in q[len(q) % 2:]}
            if fl: bmesh.ops.delete(bm, geom=list(fl), context='FACES')
            op = [e for e in bm.edges if len(e.link_faces) == 1]
            r = bmesh.ops.holes_fill(bm, edges=op, sides=12)['faces'] if op else []
            for f in r: f.material_index = next((g.material_index for e in f.edges for g in e.link_faces if g is not f), 0)
            if r: bmesh.ops.triangulate(bm, faces=r); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            if not fl and not op: break
        bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
        if n(bm) < k and abs(bm.calc_volume() - v) <= 1e-3 * abs(v): bm.to_mesh(me)
    bm.free()
def finish(pid, objs, smooth):
    """lib.part without its welding: closed pieces that touch stay two closed pieces"""
    assert pid not in lib.PARTS, 'duplicate part ' + pid
    o = lib.join(list(objs), pid); o.name = pid; assert o.name == pid, 'name taken: ' + pid; settle(o)
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.verify(); lim = math.radians(smooth)
    for f in bm.faces:
        f.smooth = True; n = f.normal; k = max(range(3), key=lambda i: abs(n[i])); a, b = [(1, 2), (0, 2), (0, 1)][k]
        for l in f.loops: l[uv].uv = (l.vert.co[a], l.vert.co[b])
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < lim
    bm.to_mesh(me); bm.free(); lib.PARTS[pid] = o; return o
PEND = {}; CARVE = []; SLIM = {}          # SLIM: hidden casting -> share of its triangles that is kept
def mend(me, dist=1e-6):
    """welds what lies within a micron and takes away triangles that hang on a closed surface"""
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    for _ in range(8):
        fl = [f for f in bm.faces if any(len(e.link_faces) != 2 for e in f.edges) and all(len(e.link_faces) != 2 for e in f.edges)]; seen = {}
        for f in {f for e in bm.edges if len(e.link_faces) > 2 for f in e.link_faces}: seen.setdefault(frozenset(f.verts), []).append(f)
        fl = set(fl) | {f for q in seen.values() if len(q) > 1 for f in q[len(q) % 2:]}          # the same triangle twice: both go
        if not fl: break
        bmesh.ops.delete(bm, geom=list(fl), context='FACES')
    r = me.copy(); bm.to_mesh(r); n = sum(len(e.link_faces) != 2 for e in bm.edges); bm.free(); return r, n
def thin(o, share):
    """fewer triangles by collapsing short edges; undone when the piece would not stay closed or its volume would change"""
    if not closed(o): return
    old, v0 = o.data, vol_(o); src, bad = mend(old); log = []
    for k in (share, share + .05, share + .1, share + .17, share + .25):
        if k >= .95: break
        o.data = src.copy(); m = o.modifiers.new('thin', 'DECIMATE'); m.ratio = k; m.use_collapse_triangulate = True; apply(o); o.data, n = mend(o.data); log.append(n)
        if n <= bad and closed(o) and abs(vol_(o) - v0) <= 5e-4 * abs(v0): return
    o.data = old; print('thin: undone', o.name, 'before', bad, 'open or double', log)
def part(pid, *objs, smooth=35, raw=False):
    """like lib.part, but the pieces are made solid first; they are finished in flush()"""
    assert pid not in PEND, pid; g = {}
    for o in objs:
        if o is None: continue
        apply(o); ms = [m.name for m in o.data.materials]
        if len(ms) > 1: g.setdefault(('x', id(o)), []).append(o)
        else: g.setdefault(ms[0], []).append(o)
    PEND[pid] = (([q for k, v in g.items() for q in (v if raw else fuse(v))]), smooth); return pid
def carve(host, *guests): CARVE.append((host, guests))       # what stands in the host is taken out of it: press fits, threads, seats
def clean(*pids):
    """pieces of different materials in one part must not overlap either: the bigger one stays whole, the smaller one gives way (or, when it lies wholly inside, gets its own hole)"""
    for pid in pids:
        q = sorted(PEND[pid][0], key=lambda o: -vol_(outward(o)))
        for i, big in enumerate(q):
            for sm in q[i + 1:]:
                if big.data.materials[0] is sm.data.materials[0] or not near(bb_(big), bb_(sm), -1e-7): continue
                v = vol_(sm); old = sm.data; mt = list(sm.data.materials); big_ = copy(big, 'c'); big_.data.materials.clear(); big_.data.materials.append(mt[0]); big_.data.polygons.foreach_set('material_index', [0] * len(big_.data.polygons))
                done = boole(sm, big_, 'DIFFERENCE') and vol_(sm) > .05 * v; bpy.data.objects.remove(big_)
                if done: continue
                sm.data = old; sm.pop('solid', None); sm_ = copy(sm, 'c'); sm_.data.materials.clear(); sm_.data.materials.append(big.data.materials[0]); boole(big, sm_, 'DIFFERENCE'); bpy.data.objects.remove(sm_)
def flush():
    for pid in SLIM:          # before the seats are cut, so that these stay exact
        for o in PEND.get(pid, ([],))[0]:
            if len(o.data.polygons) > 2000: tidy(outward(o)); thin(o, SLIM[pid])
    for h, gs in CARVE:
        for o in PEND[h][0]:
            bo = bb_(o); ts = []
            for t in [t for q in gs for t in PEND[q][0]]:
                if near(bo, bb_(t), -1e-7): c = outward(copy(t, 'c')); c.data.materials.clear(); c.data.materials.append(o.data.materials[0]); c.data.polygons.foreach_set('material_index', [0] * len(c.data.polygons)); ts.append(c)
            if ts: boole(outward(o), ts, 'DIFFERENCE')
            for c in ts: bpy.data.objects.remove(c)
    CARVE.clear()
    for pid, (obs, sm) in list(PEND.items()): [tidy(outward(o)) for o in obs]; finish(pid, obs, sm)
    PEND.clear()
