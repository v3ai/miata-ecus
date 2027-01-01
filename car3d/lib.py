"""Shared modelling helpers for the 1996-97 car model. Runs inside Blender 5.2 (bpy). Units: metres. See car3d/SPEC.md."""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
from hard import *          # hard points
V = Vector
TAU = math.tau
YEAR = int(os.environ.get('CAR_YEAR', 1996))      # US model year being built; see car3d/YEARS.md

# name: (rgb linear-ish hex, metallic, roughness, extra). The viewer adds fine surface texture by these names.
MATS = {
 'paint': ('a3121b', 0, .32, {'coat': 1}), 'paint_under': ('8d1018', 0, .6, {}), 'wheel_silver': ('c9ccce', .6, .42, {'coat': .4}), 'primer': ('55575a', 0, .8, {}), 'underseal': ('17181a', 0, .95, {}),
 'cast_alu': ('9a9c9e', .9, .55, {}), 'cast_plated': ('8f9188', .55, .62, {}), 'mach_alu': ('c9cbcd', 1, .25, {}), 'cast_iron': ('4a4a4b', .7, .7, {}), 'steel': ('a9acb0', 1, .35, {}),
 'steel_dark': ('3c3f43', .9, .5, {}), 'steel_polished': ('d6d8da', 1, .12, {}), 'zinc_yellow': ('b99a4a', .9, .4, {}), 'zinc': ('b9bdc2', .95, .4, {}),
 'chrome': ('e6e8ea', 1, .05, {}), 'exhaust': ('80705f', .9, .55, {}), 'copper': ('b8653a', 1, .3, {}), 'brass': ('c4a04e', 1, .3, {}), 'spring_paint': ('1a1b1d', .2, .45, {}),
 'black_paint': ('101113', .1, .45, {}), 'black_plastic': ('151617', 0, .6, {}), 'black_plastic_gloss': ('0d0e0f', 0, .2, {}), 'grey_plastic': ('6d7073', 0, .6, {}),
 'white_plastic': ('d9d7cf', 0, .5, {}), 'natural_plastic': ('d8d2bd', 0, .45, {'alpha': .6}), 'rubber': ('141414', 0, .88, {}), 'tyre': ('19191a', 0, .92, {}), 'hose': ('161617', 0, .7, {}),
 'vinyl_dash': ('1b1c1e', 0, .75, {}), 'cloth_seat': ('222326', 0, .95, {}), 'cloth_rib': ('1f2022', 0, .95, {}), 'mark_red': ('d42a1c', 0, .5, {}), 'primer_olive': ('8d8752', 0, .55, {}), 'blue_paint': ('2e5d80', 0, .45, {}), 'boot_felt': ('3e3f42', 0, 1, {}), 'leather_black': ('17181a', 0, .48, {}), 'leather_tan': ('b08a5c', 0, .6, {}), 'carpet': ('17181a', 0, 1, {}), 'soft_top': ('121314', 0, .9, {}),
 'glass': ('dfeae6', 0, .02, {'alpha': .18}), 'glass_clear': ('ffffff', 0, .02, {'alpha': .15}), 'lens_red': ('c00a10', 0, .08, {'alpha': .8}), 'lens_amber': ('f07a08', 0, .08, {'alpha': .8}),
 'lens_clear': ('f4f6f6', 0, .06, {'alpha': .3}), 'reflector': ('f2f3f4', 1, .06, {}), 'filament': ('ffd9a0', .5, .3, {}), 'gasket': ('5d5348', 0, .8, {}), 'friction': ('5a4e44', .1, .9, {}),
 'pcb': ('12331c', 0, .4, {}), 'label_white': ('e8e8e4', 0, .5, {}), 'gauge_face': ('0f1012', 0, .6, {}), 'gauge_mark': ('f1f1ec', 0, .5, {}), 'needle': ('e8541a', 0, .4, {}),
 'fluid_oil': ('b5781c', 0, .1, {'alpha': .6}), 'fluid_coolant': ('35b04a', 0, .1, {'alpha': .6}), 'fluid_brake': ('e6d28a', 0, .1, {'alpha': .6}),
}
WIRE = {'B': '141414', 'W': 'ececea', 'R': 'c3202a', 'G': '1f8a43', 'L': '2250b8', 'Y': 'e9c21c', 'O': 'e8741a', 'V': '7b3fa0', 'P': 'ec86a8', 'N': '7a4a28', 'BR': '7a4a28', 'GY': '8a8d90', 'LG': '8fd14a', 'LB': '7ec3ea'}

def lin(h):
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)

def mat(name):
    """Material by name from MATS; 'wire_B/W' gives a wire with a stripe colour (base colour used, stripe kept in the name)."""
    m = bpy.data.materials.get(name)
    if m: return m
    if name.startswith('wire_'): d = (WIRE.get(name[5:].split('/')[0], '555555'), 0, .5, {})
    else: d = MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; i = b.inputs
    i['Base Color'].default_value = lin(d[0]); i['Metallic'].default_value = d[1]; i['Roughness'].default_value = d[2]
    if d[3].get('coat'): i['Coat Weight'].default_value = 1; i['Coat Roughness'].default_value = .03
    if 'alpha' in d[3]: i['Alpha'].default_value = d[3]['alpha']; m.surface_render_method = 'BLENDED'
    m.diffuse_color = lin(d[0]); return m

def new(name, verts=None, faces=None, material=None, bm=None):
    me = bpy.data.meshes.new(name)
    if bm is not None: bm.to_mesh(me); bm.free()
    else: me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if material: me.materials.append(mat(material))
    return o

def _frame(axis):
    a = V(axis).normalized(); r = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0)); u = a.cross(r).normalized(); return a, u, a.cross(u).normalized()

def lathe(profile, at=(0, 0, 0), axis=(0, 1, 0), seg=48, material='steel', name='lathe', closed=False):
    """Turn a profile [(distance along axis, radius), ...] around axis through `at`. closed=True joins last point to first (a ring)."""
    a, u, w = _frame(axis); at = V(at); vs, rows, fs = [], [], []
    for d, r in profile:
        if r < 1e-7: rows.append([len(vs)] * seg); vs.append(at + a * d)
        else:
            rows.append(list(range(len(vs), len(vs) + seg)))
            for k in range(seg): t = TAU * k / seg; vs.append(at + a * d + (u * math.cos(t) + w * math.sin(t)) * r)
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else [])
    for p, q in pairs:
        for k in range(seg):
            f = []; [f.append(i) for i in (p[k], p[(k + 1) % seg], q[(k + 1) % seg], q[k]) if i not in f]
            if len(f) > 2: fs.append(f)
    o = new(name, vs, fs, material); fix_normals(o); return o

def cyl(p0, p1, r, material='steel', seg=32, name='cyl', bevel=0, r2=None):
    p0, p1 = V(p0), V(p1); L = (p1 - p0).length; b = min(bevel, L / 2.01, r * .99); r2 = r if r2 is None else r2
    pr = [(0, 0), (0, r - b), (b, r), (L - b, r2), (L, r2 - b), (L, 0)] if b else [(0, 0), (0, r), (L, r2), (L, 0)]
    return lathe(pr, p0, p1 - p0, seg, material, name)

def ring(c, axis, r_out, r_in, w, material='steel', seg=48, bevel=.0005, name='ring'):
    b = bevel; h = w / 2
    return lathe([(-h, r_in + b), (-h, r_out - b), (-h + b, r_out), (h - b, r_out), (h, r_out - b), (h, r_in + b), (h - b, r_in), (-h + b, r_in)], c, axis, seg, material, name, True)

def smooth_path(pts, n=8, closed=False):
    """Catmull-Rom through the points, n steps per span."""
    P = [V(p) for p in pts]; out = []; m = len(P)
    if m < 3: return P
    g = (lambda i: P[i % m]) if closed else (lambda i: P[max(0, min(m - 1, i))])
    for i in range(m if closed else m - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n):
            t = k / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(P[-1])
    return out

def fillet_path(pts, r, n=8):
    """Straight pipe runs with bends of radius r at the corners (hard lines, exhaust, tube frames)."""
    P = [V(p) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = (a - b).normalized(), (c - b).normalized(); ang = u.angle(w)
        if ang > math.pi - 1e-3: out.append(b); continue
        d = min(r / math.tan(ang / 2), (a - b).length * .49, (c - b).length * .49); rr = d * math.tan(ang / 2); ctr = b + (u + w).normalized() * (rr / math.sin(ang / 2)); s, e = b + u * d - ctr, b + w * d - ctr
        for k in range(n + 1): out.append(ctr + s.normalized().slerp(e.normalized(), k / n) * rr if s.angle(e) > 1e-4 else ctr + s)
    return out + [P[-1]]

def tube(path, r, material='hose', seg=16, name='tube', closed=False, wall=0, cap=True):
    """Sweep a circle along a path. r: number, list per point, or f(t 0..1). wall>0 leaves the ends open like a pipe."""
    P = [V(p) for p in path]; n = len(P); rr = r if callable(r) else (lambda t: r) if not isinstance(r, (list, tuple)) else (lambda t: r[round(t * (n - 1))])
    T = [((P[(i + 1) % n] - P[i - 1]) if closed or 0 < i < n - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2])).normalized() for i in range(n)]
    _, u, _ = _frame(T[0]); vs, fs = [], []; L = []
    for i in range(n):
        u = (u - T[i] * u.dot(T[i])).normalized(); w = T[i].cross(u); L.append((u.copy(), w)); q = rr(i / max(1, n - 1))
        vs += [P[i] + (u * math.cos(TAU * k / seg) + w * math.sin(TAU * k / seg)) * q for k in range(seg)]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; off = 0
        if closed and j == 0:
            off = min(range(seg), key=lambda s: (vs[(n - 1) * seg] - vs[s]).length)
        for k in range(seg): fs.append((i * seg + k, i * seg + (k + 1) % seg, j * seg + (k + 1 + off) % seg, j * seg + (k + off) % seg))
    if not closed and wall:
        b = len(vs); vs += [P[i] + (vs[i * seg + k] - P[i]) * max(.05, 1 - wall / rr(i / max(1, n - 1))) for i in range(n) for k in range(seg)]
        for i in range(n - 1):
            for k in range(seg): fs.append((b + i * seg + k, b + (i + 1) * seg + k, b + (i + 1) * seg + (k + 1) % seg, b + i * seg + (k + 1) % seg))
        for i in (0, n - 1):
            for k in range(seg): fs.append((i * seg + k, b + i * seg + k, b + i * seg + (k + 1) % seg, i * seg + (k + 1) % seg))
    elif not closed and cap: fs += [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))]
    o = new(name, vs, fs, material); fix_normals(o); return o

def hose(pts, r, clamps=True, material='hose', name='hose', wall=.004, n=10):
    p = smooth_path(pts, n); o = [tube(p, r, material, 20, name, wall=wall)]
    if clamps:
        for a, b in ((p[0], p[1]), (p[-1], p[-2])):
            t = (b - a).normalized(); o.append(ring(a + t * .014, t, r + .0018, r - .0005, .009, 'zinc', 32))
    return join(o, name)

def spring(p0, p1, r, wire, turns, material='steel', seg=10, name='spring', ends=1.0):
    p0, p1 = V(p0), V(p1); a, u, w = _frame(p1 - p0); L = (p1 - p0).length; n = int(turns * 24); pts = []
    for i in range(n + 1):
        t = i / n; k = turns * t; act = min(1, max(0, (k - ends) / (turns - 2 * ends))); base = wire * min(k, ends) + wire * max(0, k - turns + ends)
        pts.append(p0 + a * (wire / 2 + base + act * (L - wire - 2 * ends * wire)) + (u * math.cos(TAU * k) + w * math.sin(TAU * k)) * r)
    return tube(pts, wire / 2, material, seg, name)

def box(c, size, material='steel', bevel=.002, seg=3, name='box', rot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .49), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    if rot is not None: bmesh.ops.transform(bm, matrix=rot.to_4x4(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts); return new(name, material=material, bm=bm)

def plate(outline, thick, at=(0, 0, 0), u=(1, 0, 0), v=(0, 0, 1), holes=(), material='steel', bevel=.0008, name='plate', seg=2):
    """Flat plate from a 2D outline [(a,b)..] in the plane at + a*u + b*v, thickened along u x v (centred). holes: [(a, b, r)] or outlines."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(thick / 2 - bevel, 0); cu.bevel_depth = bevel; cu.bevel_resolution = seg - 1; cu.offset = -bevel
    def ln(pts):
        s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, pts): p.co = (q[0], q[1], 0, 1)
    ln(outline)
    for h in holes: ln([(h[0] + h[2] * math.cos(TAU * k / 24), h[1] + h[2] * math.sin(TAU * k / 24)) for k in range(24)] if len(h) == 3 and not hasattr(h[0], '__len__') else h)
    t = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(t); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); u, v = V(u).normalized(), V(v).normalized(); w = u.cross(v); M = Matrix((u, v, w)).transposed().to_4x4(); M.translation = V(at); me.transform(M)
    me.materials.clear(); me.materials.append(mat(material))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()      # faces and rim come as loose pieces: weld them, or one face ends up inside out
    fix_normals(o); return o

def round_poly(pts, r, n=6):
    """2D outline with rounded corners. r: number or list per corner."""
    out = []; m = len(pts)
    for i in range(m):
        a, b, c = (V((*pts[j % m], 0)) for j in (i - 1, i, i + 1)); q = r[i] if isinstance(r, (list, tuple)) else r
        if q <= 0: out.append((b.x, b.y)); continue
        u, w = (a - b), (c - b); ang = u.angle(w); d = min(q / math.tan(ang / 2), u.length * .49, w.length * .49); s, e = b + u.normalized() * d, b + w.normalized() * d
        for k in range(n + 1): t = k / n; p = s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t; out.append((p.x, p.y))
    return out

def loft(sections, material='steel', name='loft', cap=True, closed=False):
    """Skin between sections (lists of 3D points, same count, same order)."""
    n = len(sections[0]); vs = [V(p) for s in sections for p in s]; fs = []; m = len(sections)
    for i in range(m if closed else m - 1):
        j = (i + 1) % m
        for k in range(n): fs.append((i * n + k, i * n + (k + 1) % n, j * n + (k + 1) % n, j * n + k))
    if cap and not closed: fs += [tuple(range(n))[::-1], tuple((m - 1) * n + k for k in range(n))]
    o = new(name, vs, fs, material); fix_normals(o); return o

def sheet(grid, thick=0, material='paint', name='sheet', subdiv=2):
    """Surface through a grid of control points grid[row][col], smoothed (subdivision), optionally given thickness inwards. For panels and stampings."""
    R, C = len(grid), len(grid[0]); o = new(name, [p for r in grid for p in r], [(i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j) for i in range(R - 1) for j in range(C - 1)], material)
    if subdiv: mod(o, 'SUBSURF', levels=subdiv, render_levels=subdiv)
    if thick: mod(o, 'SOLIDIFY', thickness=thick, offset=-1)
    return o

def gear(c, axis, teeth, r_pitch, width, bore, helix=0, material='steel', name='gear', seg=5, web=None):
    """Spur or helical gear. helix in degrees (sign = hand). web=(inner radius, outer radius, depth) recesses the sides."""
    a, u, w = _frame(axis); c = V(c); mo = 2 * r_pitch / teeth; prof = [(-.25, -1.2), (-.21, -.6), (-.13, .55), (-.09, .95), (.09, .95), (.13, .55), (.21, -.6), (.25, -1.2)]; tw = width * math.tan(math.radians(helix)) / r_pitch; secs = []
    for s in range(seg + 1):
        d = -width / 2 + width * s / seg; ph = tw * (s / seg - .5); secs.append([c + a * d + (u * math.cos(t) + w * math.sin(t)) * (r_pitch + h * mo) for k in range(teeth) for f, h in prof for t in [TAU * (k + f) / teeth + ph]])
    n = len(secs[0]); vs = [p for s in secs for p in s]; fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(seg) for k in range(n)]
    for e in (0, seg):
        base = len(vs); d = -width / 2 if e == 0 else width / 2; root = r_pitch - 1.25 * mo; radii = [(root, 0)] + ([(web[1], 0), (web[1] - .001, web[2]), (web[0] + .001, web[2]), (web[0], 0)] if web else []) + [(bore, 0)]
        for r, dep in radii: vs += [c + a * (d - math.copysign(dep, d)) + (u * math.cos(TAU * (k / n) - TAU * .25 / teeth + (tw * (e / seg - .5))) + w * math.sin(TAU * (k / n) - TAU * .25 / teeth + (tw * (e / seg - .5)))) * r for k in range(n)]
        prev = e * n
        for q in range(len(radii)):
            fs += [(prev + k, prev + (k + 1) % n, base + q * n + (k + 1) % n, base + q * n + k) for k in range(n)]; prev = base + q * n
        if e == 0: b0 = prev
        else: fs += [(b0 + k, b0 + (k + 1) % n, prev + (k + 1) % n, prev + k) for k in range(n)]
    o = new(name, vs, fs, material); fix_normals(o); return o

def bolt(at, axis, d=.008, length=.02, material='zinc_yellow', flange=True, name='bolt', socket=False):
    """Bolt with its head's underside at `at`; axis points OUT of the part (towards the head's top)."""
    a, u, w = _frame(axis); at = V(at); af = d * 1.55 / 2 / math.cos(math.pi / 6); h = d * .65; o = []
    hexa = [at + (u * math.cos(TAU * k / 6) + w * math.sin(TAU * k / 6)) * af + a * (d * .12 if flange else 0) for k in range(6)]
    o.append(loft([hexa, [p + a * h * .85 for p in hexa], [p + a * h - (p - at).cross(a).cross(a).normalized() * -af * .1 for p in hexa]], material))
    if flange: o.append(cyl(at, at + a * d * .18, d * 1.05, material, 20, bevel=.0004))
    if length: o.append(cyl(at - a * length, at + a * .0005, d / 2, material, 12))
    return join(o, name)

def nut(at, axis, d=.008, material='zinc_yellow', name='nut'):
    a, u, w = _frame(axis); at = V(at); af = d * 1.55 / 2 / math.cos(math.pi / 6); hx = [at + (u * math.cos(TAU * k / 6) + w * math.sin(TAU * k / 6)) * af for k in range(6)]
    return join([loft([hx, [p + a * d * .8 for p in hx]], material), cyl(at, at + a * d * 1.15, d / 2, material, 12)], name)

def text(s, at, size, u=(1, 0, 0), v=(0, 0, 1), depth=.0004, material='label_white', name='text', align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.align_x = align; cu.align_y = 'CENTER'; cu.resolution_u = 2
    t = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(t); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    u, v = V(u).normalized(), V(v).normalized(); M = Matrix((u, v, u.cross(v))).transposed().to_4x4(); M.translation = V(at); me.transform(M); me.materials.clear(); me.materials.append(mat(material)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

# --- editing
def mod(o, kind, **k):
    m = o.modifiers.new(kind, kind); [setattr(m, a, b) for a, b in k.items()]; return m
def apply(o):
    if o.modifiers:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    if o.matrix_world != Matrix.Identity(4): o.data = o.data.copy() if o.data.users > 1 else o.data; o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4)
    return o
def fix_normals(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def join(objs, name=None):
    objs = [apply(o) for o in objs if o]; bm = bmesh.new(); mats = []
    for o in objs:
        idx = []
        for m in o.data.materials: idx.append(mats.index(m) if m in mats else (mats.append(m), len(mats) - 1)[1])
        n = len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]: f.material_index = idx[min(f.material_index, len(idx) - 1)] if idx else 0
    r = new(name or objs[0].name, bm=bm); [r.data.materials.append(m) for m in mats]
    for o in objs: bpy.data.objects.remove(o)
    if name: r.name = name
    return r
def cut(o, tools, op='DIFFERENCE', keep=False):
    """Boolean o with tools (exact). Tools are removed unless keep."""
    apply(o); tools = tools if isinstance(tools, (list, tuple)) else [tools]
    for t in tools: apply(t); m = mod(o, 'BOOLEAN', operation=op, object=t, solver='EXACT'); apply(o)
    if not keep: [bpy.data.objects.remove(t) for t in tools]
    return o
def union(o, tools): return cut(o, tools, 'UNION')
def bevel(o, w=.002, seg=2, angle=35): mod(o, 'BEVEL', width=w, segments=seg, limit_method='ANGLE', angle_limit=math.radians(angle), harden_normals=False); return apply(o)
def copy(o, name=None, M=None, linked=False):
    c = o.copy(); c.data = o.data if linked else o.data.copy(); bpy.context.scene.collection.objects.link(c); c.name = name or o.name
    if M is not None:
        if linked: c.matrix_basis = M @ c.matrix_basis
        else: c.data.transform(M); 
    return c
def mirror(o, name): 
    """Copy mirrored to the other side of the car (x -> -x)."""
    apply(o); c = copy(o, name, Matrix.Scale(-1, 4, (1, 0, 0))); c.data.flip_normals(); return c
def move(o, d=(0, 0, 0), rot=0, axis='Z', about=(0, 0, 0)):
    A = Matrix.Translation(V(about)); apply(o); o.data.transform(Matrix.Translation(V(d)) @ A @ Matrix.Rotation(math.radians(rot), 4, axis) @ A.inverted()); return o

# --- parts
PARTS = {}
def part(pid, *objs, smooth=35):
    """Finish a clickable part: one object named pid. Everything passed is joined; edges sharper than `smooth` degrees stay sharp."""
    assert pid not in PARTS, 'duplicate part ' + pid
    o = join(list(objs), pid); o.name = pid; assert o.name == pid, 'name taken: ' + pid
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); uv = bm.loops.layers.uv.verify()
    for f in bm.faces:          # box-projected uv in metres, so surface textures keep one scale over the whole car
        f.smooth = True; n = f.normal; k = max(range(3), key=lambda i: abs(n[i])); a, b = [(1, 2), (0, 2), (0, 1)][k]
        for l in f.loops: l[uv].uv = (l.vert.co[a], l.vert.co[b])
    lim = math.radians(smooth)
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < lim
    bm.to_mesh(me); bm.free(); PARTS[pid] = o; return o

def same(pid, src, M):
    """A repeat of part `src` (same mesh, not stored twice) placed with matrix M, e.g. lifter 2..16."""
    s = PARTS[src]; o = copy(s, pid, M, linked=True); assert o.name == pid; PARTS[pid] = o; return o

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); PARTS.clear()

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

def export(system):
    """Write out/<system>.glb and a size report."""
    out = os.environ.get('CAR_OUT', '/tmp'); keep = set(PARTS.values())
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); rep = {}
    for p, o in PARTS.items():
        c = [o.matrix_world @ v.co for v in o.data.vertices]; rep[p] = {'tris': tris(o), 'min': [round(min(v[i] for v in c), 4) for i in range(3)], 'max': [round(max(v[i] for v in c), 4) for i in range(3)]}
    fine = system in ('body', 'glass', 'lights')          # glossy surfaces show rounding, the rest does not
    f = os.path.join(out, system + '.glb'); tmp = os.path.join(out, '.' + system + '.tmp.glb')
    bpy.ops.export_scene.gltf(filepath=tmp, export_format='GLB', export_yup=True, export_apply=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=15 if fine else 13, export_draco_normal_quantization=14 if system == 'body' else 10 if fine else 8, export_draco_texcoord_quantization=11, export_materials='EXPORT', export_animations=False, export_extras=True)
    os.replace(tmp, f); json.dump(rep, open(os.path.join(out, system + '.json'), 'w'))
    print(f'{system}: {len(PARTS)} parts, {sum(r["tris"] for r in rep.values())} triangles, {os.path.getsize(f) / 1e6:.2f} MB')
