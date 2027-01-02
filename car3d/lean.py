"""Fewer triangles on pieces that stand inside a closed unit. lean(mm, 'pattern', ...) runs over the finished parts, just before export: neighbouring points are merged as long as no point
of the surface moves by more than `mm`, round places stay round, and the piece stays as closed as it was. A piece that fails keeps its old mesh."""
import bpy, bmesh, math, re
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import lib
def _tree(me):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); t = BVHTree.FromBMesh(bm)
    p = [v.co.copy() for v in bm.verts] + [(e.verts[0].co + e.verts[1].co) / 2 for e in bm.edges]; f = [(g.calc_center_median(), g.normal.copy(), g.calc_area()) for g in bm.faces]
    bad = sum(len(e.link_faces) != 2 for e in bm.edges); vol = bm.calc_volume(signed=True); n = len(bm.faces); bm.free(); return t, p, f, bad, vol, n
def _edges(me, lim):
    """sharp edges and box-projected uv once more, as in lib.part"""
    bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.verify(); bm.normal_update()
    for f in bm.faces:
        f.smooth = True; n = f.normal; k = max(range(3), key=lambda i: abs(n[i])); a, b = [(1, 2), (0, 2), (0, 1)][k]
        for l in f.loops: l[uv].uv = (l.vert.co[a], l.vert.co[b])
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < lim
    bm.to_mesh(me); bm.free()
def _weld(me):
    """points within two microns become one, as the page sees them, and every face a triangle"""
    new = me.copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(new); bm.free(); return new
def _one(me, e):
    bm = bmesh.new(); bm.from_mesh(me); n0 = sum(len(f.verts) - 2 for f in bm.faces); q = [x.calc_face_angle(0) for x in bm.edges if x.smooth and len(x.link_faces) == 2]; bm.free()
    lim = max(math.radians(35), min(math.radians(60), max(q, default=0) + 1e-3)); me = _weld(me); T, P, G, bad, vol, n = _tree(me); nv = len(me.vertices); K = KDTree(nv); [K.insert(v.co, v.index) for v in me.vertices]; K.balance()
    best = None; lo, hi = .15, 1.; keep = set(); col = bpy.context.scene.collection
    for _ in range(6):
        k = (lo + hi) / 2; good = None; held = set(keep)
        for r in range(4):          # places that moved too far are held, the rest goes on
            o = bpy.data.objects.new('lean', me.copy()); col.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = k; m.use_collapse_triangulate = True
            if held: g = o.vertex_groups.new(name='g'); g.add([i for i in range(nv) if i not in held], 1., 'REPLACE'); m.vertex_group = 'g'; m.vertex_group_factor = 1000
            new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); t, p, g, b, v, c = _tree(new)
            if b > bad or abs(v - vol) > .01 * abs(vol) or c > .97 * n: break
            off = [x for x in p if T.find_nearest(x)[3] > e] + [x for x in P if t.find_nearest(x)[3] > e]; A = sum(x[2] for x in g); w = [(x, a) for x, nn, a in g if nn.dot(T.find_nearest(x)[1]) < .93]          # 21 degrees: round places stay round
            if sum(a for _, a in w) > .01 * A: off += [x for x, _ in w]
            if not off: good = new; break
            if len(off) > .15 * len(P): break
            for x in off: held.update(i for _, i, d in K.find_n(x, 8) if d < .004)
            if len(held) > .5 * nv: break
        if good: best, hi = good, k; keep = held
        else: lo = k
        if hi - lo < .04: break
    if best: _edges(best, lim)
    return best, n0, len(best.polygons) if best else n0
def lean(mm, *patterns):
    done = {}; a = b = 0
    for pid, o in lib.PARTS.items():
        if not any(re.fullmatch(p, pid) for p in patterns): continue
        me = o.data
        if me.name not in done:
            if len(me.polygons) < 600: continue
            new, n, c = _one(me, mm * .001); done[me.name] = (new, n, c)
        new, n, c = done[me.name]; a += n; b += c
        if new and c < .95 * n: o.data = new
        print(f'lean {pid} {n} {c}')
    print(f'lean: {a} -> {b} triangles')
