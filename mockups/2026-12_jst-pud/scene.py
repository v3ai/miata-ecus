"""scene.py: a mockup board in its case with everything plugged in, rendered with Blender (Cycles).

  blender -b -P scene.py -- <edge|centre> <8995|9697|9900|0105> <cases folder> <board models folder> <out folder> <samples> <view ...>

views: rear, open, front, cutouts. Cases folder: from export_cases.py. Board models: viewer/pcb3d.py's maps (<prefix>top_albedo.webp ...), its
<prefix>parts.json and work folder's merged.glb as <prefix>merged.glb, with the prefixes mk<year><kind>_ and mkd_ (daughterboard).
Sizes in mm in the cases' frame: x right, y = minus the distance down the board, z up from the board's underside.
Taken from drawings or the board files: boards, parts, headers, pin places, JST and USB plugs, cases, openings. Drawn by eye: the harness plugs outside
the header, wire colours of the car's harness, looms and how the cables lie.
"""
import json, math, os, random, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

KIND, YEAR, CASES, MODELS, OUT, SAMPLES, *VIEWS = sys.argv[sys.argv.index('--') + 1:]
SHAPE = {'8995': '1989-95', '9697': '1996-2000', '9900': '1996-2000', '0105': '2001-05'}[YEAR]
CASE = os.path.join(CASES, f'{KIND}-{SHAPE}'); D = json.load(open(CASE + '/dims.json')); T = 1.6
HERE = os.path.dirname(os.path.abspath(__file__)); NEW = {'8995': '1989-95', '9697': '1996-97', '9900': '1999-2000', '0105': '2001-05'}[YEAR]
B = json.load(open(os.path.join(HERE, '..', '..', 'case', 'boards.json')))['new-' + NEW]; H = B['size'][1]
random.seed(7); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection


# ---------------------------------------------------------------------------------------------- materials
def lin(c):
    return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (k / 255 for k in c)) + (1,)


def mat(name, rgb, rough=.5, metal=0., coat=0., bump=None, sub=0.):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']
    p.inputs['Base Color'].default_value = lin(rgb); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat; p.inputs['Subsurface Weight'].default_value = sub; p.inputs['Subsurface Scale'].default_value = 1.
    if bump:
        kind, scale, depth = bump; b = n.new('ShaderNodeBump'); b.inputs['Distance'].default_value = depth; l.new(b.outputs[0], p.inputs['Normal'])
        if kind == 'layers':                                         # the lines of a 0.2 mm print
            g = n.new('ShaderNodeNewGeometry'); w = n.new('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = .25
            l.new(g.outputs['Position'], w.inputs['Vector']); l.new(w.outputs['Fac'], b.inputs['Height'])
        elif kind == 'grain':
            g = n.new('ShaderNodeNewGeometry'); w = n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = scale; l.new(g.outputs['Position'], w.inputs['Vector']); l.new(w.outputs['Fac'], b.inputs['Height'])
        elif kind == 'braid':                                        # two sets of slanting threads
            u = n.new('ShaderNodeUVMap'); hs = []
            for sx in (1, -1):
                mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx, 1, 1); w = n.new('ShaderNodeTexWave'); w.bands_direction = 'DIAGONAL'; w.inputs['Scale'].default_value = scale
                l.new(u.outputs[0], mp.inputs['Vector']); l.new(mp.outputs[0], w.inputs['Vector']); hs.append(w)
            x = n.new('ShaderNodeMath'); x.operation = 'MAXIMUM'; l.new(hs[0].outputs['Fac'], x.inputs[0]); l.new(hs[1].outputs['Fac'], x.inputs[1]); l.new(x.outputs[0], b.inputs['Height'])
            r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.004, .004, .005, 1); r.color_ramp.elements[1].color = lin(rgb); l.new(x.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs['Base Color'])
    return m


DARK = mat('print dark', (52, 55, 59), .62, bump=('layers', 1.57, .035)); LIGHT = mat('print light', (120, 126, 132), .6, bump=('layers', 1.57, .035))
CUT = mat('cut face', (214, 108, 44), .7); NYLON = mat('nylon', (232, 227, 212), .42, sub=.15); PBT = mat('pbt', (240, 237, 228), .4, sub=.12)
TIN = mat('tin', (196, 197, 194), .26, 1.); STEEL = mat('steel', (178, 180, 182), .3, 1.); BRASS = mat('brass', (205, 164, 88), .3, 1.); HOLE = mat('hole', (9, 9, 10), .9)
RUBBER = mat('silicone hose', (17, 17, 18), .42, coat=.15); CABLE = mat('cable', (24, 24, 26), .5); LOOM = mat('loom', (19, 19, 20), .38); TAPE = mat('tape', (23, 23, 24), .33, coat=.2)
BRAID = mat('braid', (62, 62, 66), .55, bump=('braid', .55, .12)); TIE = mat('zip tie', (14, 14, 15), .35)
WIRE = {k: mat('wire ' + k, v, .34, coat=.25) for k, v in dict(red=(190, 24, 22), black=(20, 20, 21), white=(236, 235, 230), blue=(28, 66, 168), green=(22, 118, 56), yellow=(236, 196, 30), orange=(230, 108, 20),
        brown=(98, 56, 30), grey=(136, 138, 140), violet=(112, 58, 150), pink=(230, 140, 160), lime=(130, 196, 60), sky=(110, 176, 222)).items()}


# ---------------------------------------------------------------------------------------------- shapes
def obj(name, V, F, m, uv=None, smooth=None, coll=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.update(); me.materials.append(m)
    if uv is not None:
        la = me.uv_layers.new(); la.data.foreach_set('uv', np.asarray(uv, dtype=np.float32).ravel())
    o = bpy.data.objects.new(name, me); (coll or COL).objects.link(o)
    if smooth is not None:
        me.shade_smooth() if smooth is True else me.set_sharp_from_angle(angle=math.radians(smooth)) or [setattr(p, 'use_smooth', True) for p in me.polygons]
    return o


def box(x0, x1, y0, y1, z0, z1, m, r=.25, name='box'):
    """y0, y1: distance down the board"""
    V = [(x, -y, z) for z in (z0, z1) for y in (y1, y0) for x in (x0, x1)]
    o = obj(name, V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m)
    if r:
        b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 3; b.harden_normals = True; [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    return o


def path(P, step=1.2):
    """a smooth line (centripetal Catmull-Rom) through the points"""
    P = [np.array(p, float) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        t0 = 0; t1 = t0 + max(np.linalg.norm(b - a), 1e-6) ** .5; t2 = t1 + max(np.linalg.norm(c - b), 1e-6) ** .5; t3 = t2 + max(np.linalg.norm(d - c), 1e-6) ** .5
        for t in np.linspace(t1, t2, max(3, int(np.linalg.norm(c - b) / step)), endpoint=False):
            A1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b; A2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; A3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
            B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3; out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    return np.array(out + [P[-2]])


def sweep(P, radius, m, sides=14, step=1.2, name='tube', raw=False):
    """a round body along the line; radius: a number or f(length along it, angle)"""
    Q = np.array(P) if raw else path(P, step); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    t = np.gradient(Q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t[0], (0, 0, 1)); u = u if np.linalg.norm(u) > .1 else np.cross(t[0], (1, 0, 0)); u /= np.linalg.norm(u)
    V, th = [], np.linspace(0, 2 * math.pi, sides, endpoint=False)
    for q, d, L in zip(Q, t, s):
        u = u - d * u.dot(d); u /= np.linalg.norm(u); w = np.cross(d, u)
        r = np.array([radius(L, a) for a in th]) if callable(radius) else np.full(sides, radius); V += list(q + np.outer(np.cos(th) * r, u) + np.outer(np.sin(th) * r, w))
    F, U = [], []; n = len(Q); r0 = radius if not callable(radius) else radius(0, 0)
    for i in range(n - 1):
        for k in range(sides):
            j = (k + 1) % sides; F.append((i * sides + k, i * sides + j, (i + 1) * sides + j, (i + 1) * sides + k))
            a, b = k / sides * 2 * math.pi * r0, (k + 1) / sides * 2 * math.pi * r0; U += [(a, s[i]), (b, s[i]), (b, s[i + 1]), (a, s[i + 1])]
    F += [tuple(range(sides))[::-1], tuple(range((n - 1) * sides, n * sides))]; U += [(0, 0)] * (2 * sides)
    return obj(name, V, F, m, U, True if not callable(radius) else 40)


def corrugated(r):
    return lambda L, a: r + (.55 if (L / 2.6) % 1 < .55 else 0)


def taped(r):
    return lambda L, a: r + .3 * ((L / 11 - a / (2 * math.pi)) % 1)


def disc(n, r):
    """n places for wires of radius r, packed round the middle"""
    pts = sorted(((i + .5 * (j % 2)) * 2.02 * r, j * 1.75 * r) for i in range(-9, 10) for j in range(-9, 10)); pts.sort(key=lambda p: p[0] ** 2 + p[1] ** 2); return pts[:n], (pts[n - 1][0] ** 2 + pts[n - 1][1] ** 2) ** .5 + r


def bundle(starts, colours, r, way, sleeve, m, first=9, loose=None):
    """wires from their terminals (points with their own first leg) gathered into a sleeve that follows way"""
    pts, R = disc(len(starts), r); g = np.array(way[0], float); d = np.array(way[1], float) - g; d /= np.linalg.norm(d); side = np.cross(d, (0, 0, 1)); side /= np.linalg.norm(side); up = np.cross(side, d)
    # wires keep their order across the bundle: rank the places and the starts by angle round the middle
    key = lambda q: (round(np.dot(np.array(q) - g, side), 1), np.dot(np.array(q) - g, up)); order = sorted(range(len(starts)), key=lambda i: key(starts[i][-1])); slots = sorted(range(len(pts)), key=lambda i: (round(pts[i][0], 1), pts[i][1]))
    for i, k in zip(order, slots):
        a, b = pts[k]; at = lambda s: g + d * s + side * a + up * b; j = np.array([random.uniform(-.6, .6), 0, random.uniform(-.8, .8)])
        leg = [np.array(p, float) for p in starts[i]]; mid = leg[-1] * .45 + at(0) * .55 + j; sweep([*leg, mid, at(0), at(10)], r, WIRE[colours[i]], 12, .9, 'wire')
    if m is LOOM:
        sweep(way, corrugated(R + .5), m, 28, .33, 'loom'); sweep(path(way)[:9], taped(R + 1.1), TAPE, 28, 1.2, 'tape', True)
    elif m is TAPE:
        sweep(way, taped(R + .35), m, 28, .6, 'loom')
    else:
        sweep(way, R + .45, m, 28, 1.2, 'sleeve'); sweep(path(way)[:10], R + .85, RUBBER, 28, 1.2, 'shrink', True)
    return R


# ---------------------------------------------------------------------------------------------- boards
def image(f, data):
    i = bpy.data.images.load(f); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i


def board_face(pre, size, at, z, top):
    m = bpy.data.materials.new(pre + ('top' if top else 'bottom')); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']; f = MODELS + '/' + pre + ('top' if top else 'bottom') + '_'
    a, o, q = (n.new('ShaderNodeTexImage') for _ in range(3)); a.image, o.image, q.image = image(f + 'albedo.webp', 0), image(f + 'orm.webp', 1), image(f + 'normal.webp', 1)
    s = n.new('ShaderNodeSeparateColor'); l.new(o.outputs[0], s.inputs[0]); nm = n.new('ShaderNodeNormalMap'); l.new(q.outputs[0], nm.inputs['Color'])
    l.new(a.outputs[0], p.inputs['Base Color']); l.new(a.outputs[1], p.inputs['Alpha']); l.new(s.outputs[1], p.inputs['Roughness']); l.new(s.outputs[2], p.inputs['Metallic']); l.new(s.outputs[0], p.inputs['Coat Weight'])
    p.inputs['Coat Roughness'].default_value = .12; l.new(nm.outputs[0], p.inputs['Normal'])
    w, h = size[0] / 2, size[1] / 2; V = [(at[0] + x * w, at[1] + y * h, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    obj(pre + 'face', V, [(0, 1, 2, 3)] if top else [(3, 2, 1, 0)], m, [(0, 0), (1, 0), (1, 1), (0, 1)] if top else [(0, 1), (1, 1), (1, 0), (0, 0)])


def part_material(rgb):
    k = tuple(rgb); n = 'part %d %d %d' % k
    if k in ((165, 163, 146), (164, 163, 146), (198, 196, 160)):
        return TIN
    if k == (181, 129, 54):
        return mat(n, (240, 196, 120), .34, 1.)
    if k[0] == 111 and k[1] in (101, 102):
        return mat(n, (150, 128, 92), .55)
    if max(k) < 40:
        return mat(n, (24, 24, 26), .52, coat=.12)
    if min(k) > 190 and k[2] < 215:
        return NYLON
    return mat(n, k, .5)


def board(pre, left, z):
    """left: the board's top left corner in the scene"""
    tab = json.load(open(f'{MODELS}/{pre}parts.json')); c = (left[0] + tab['centre'][0], left[1] - tab['centre'][1])
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MODELS}/{pre}merged.glb')
    for o in set(bpy.data.objects) - old:
        if o.type != 'MESH':
            continue
        M = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Translation((c[0], c[1], z)) @ M; k = o.name.split('.')[0]; o.data.materials.clear()
        o.data.materials.append(mat('fr4', (168, 168, 128), .7) if k.startswith('board') else part_material([int(v) for v in o.data.name.split('.')[0].split('_')[1:4]]))
    board_face(pre, tab['size'], c, z + 1.612, True); board_face(pre, tab['size'], c, z - .012, False)
    ink = mat('laser', (168, 168, 164), .8)
    for p in tab['parts']:                                          # laser marks on the chips
        x0, y0, z0, x1, y1, z1 = p['box']
        if p['ref'][0] not in 'UQ' or not p['ref'][1:2].isdigit() or y1 < 2.2 or 'MPX' in p['value']:
            continue
        w, h = x1 - x0, z1 - z0; along = w >= h; L, W = (w, h) if along else (h, w); name = p['value'].split('(')[0][:14]
        for s, dy, k in ((name, .16, 1), ('2618 %dA' % (ord(p['ref'][1]) * 7 % 90 + 10), -.12, .7)):
            cu = bpy.data.curves.new('mark', 'FONT'); cu.body = s; cu.align_x = cu.align_y = 'CENTER'; cu.size = min(L * .62 / max(len(name), 6) * 1.75, W * .26) * k; cu.materials.append(ink)
            o = bpy.data.objects.new('mark', cu); COL.objects.link(o); cx, cy = (x0 + x1) / 2, -(z0 + z1) / 2; q = dy * W; o.location = (c[0] + cx + (0 if along else -q), c[1] + cy + (q if along else 0), z + y1 + .015); o.rotation_euler[2] = 0 if along else math.pi / 2
    return tab


# ---------------------------------------------------------------------------------------------- the case
def stl(name, m, group):
    f = f'{CASE}/{name}.stl'
    if not os.path.exists(f):
        return None
    old = set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=f); o = (set(bpy.data.objects) - old).pop(); o.data.materials.append(m)
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(25)); PIECES[group].append(o); return o


def screw(x, y, z, up, group, flat=True):
    """a countersunk or pan head with its cross"""
    s = 1 if up else -1; r = 4.1; V, F, n = [], [], 40
    prof = [(0, 0), (r, 0), (r, -.25), (2.2, -2.2)] if flat else [(0, 2.4), (2.4, 2.2), (3.7, 1.3), (4., .3), (4., 0)]
    for a, b in prof[1:]:
        V += [(x + a * math.cos(2 * math.pi * k / n), y + a * math.sin(2 * math.pi * k / n), z + s * b) for k in range(n)]
    V.append((x, y, z + s * prof[0][1])); c = len(V) - 1; F = [(c, k, (k + 1) % n) for k in range(n)] + [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(len(prof) - 2) for k in range(n)]
    o = [obj('screw', V, F, STEEL, smooth=35)]; h = prof[0][1] if not flat else 0
    for a in (0, math.pi / 2):
        q = box(-1.9, 1.9, -.36, .36, -.02, .03, HOLE, 0, 'cross'); q.matrix_world = Matrix.Translation((x, y, z + s * h)) @ Matrix.Rotation(a + .4, 4, 'Z'); o.append(q)
    PIECES[group] += o


PIECES = dict(always=[], roof=[], open=[], plugged=[])
if D['frame']:
    stl('frame', DARK, 'always'); stl('lid-bottom', LIGHT, 'always'); stl('lid-top', LIGHT, 'roof')
    for x, y in D['lid_at']:
        screw(x, -y, D['top'] + 3.0, True, 'roof')
        for k in (0,):                                              # the inserts, seen with the lid off
            n = 32; V = [(x + r * math.cos(2 * math.pi * i / n), -y + r * math.sin(2 * math.pi * i / n), D['top'] + .02 - dz) for r, dz in ((2.75, 0), (1.75, 0), (1.75, 6)) for i in range(n)]
            PIECES['open'].append(obj('insert', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)], BRASS, smooth=30))
else:
    stl('shell', DARK, 'roof'); stl('lid', LIGHT, 'always'); o = stl('open', DARK, 'open'); o.data.materials.append(CUT); z = max(v.co.z for v in o.data.vertices)
    for p in o.data.polygons:
        if p.normal.z > .99 and abs(p.center.z - z) < .01:
            p.material_index = 1

board(f'mk{YEAR}{KIND}_', (0, 0), 0); board('mkd_', (14.5, -42.0), 1.7)

# ---------------------------------------------------------------------------------------------- what plugs in
before = set(bpy.data.objects); GROUND = -9.6; SKY = ['black', 'white', 'blue', 'green', 'yellow', 'red', 'brown', 'orange', 'grey', 'violet', 'lime', 'sky', 'pink']
PINS = {'8995': (18.13, 13.63, [(39.7, 70.4, 22), (76.6, 114.3, 26)]), '9697': (21.6, 17.1, [(16.1, 46.8, 22), (52.75, 67.75, 12), (73.45, 94.45, 16), (100.4, 138.1, 26)]),
        '9900': (21.6, 17.1, [(16.1, 46.8, 22), (73.45, 94.45, 16), (100.4, 138.1, 26)]), '0105': (27.7, 19.7, [(44.9, 57.4, 17), (63.3, 83.6, 24), (89.2, 117.0, 31)])}
y, _, plugs = PINS[YEAR]; three = YEAR == '0105'; face = y - (31.4 if three else 25.5); rows = (13.95, 9.45, 4.95) if three else (14.5, 9.3); lo, hi = (T + 1.7, T + 16.0) if three else (T + 5.6, T + 16.9)
OUTY = face - 11.5; trunk = np.array([(plugs[0][0] + plugs[-1][1]) / 2, -(OUTY - 78), 11.])
for i, (a, b, n) in enumerate(plugs):
    c = (a + b) / 2; box(a - 1.9, b + 1.9, OUTY, face + 13, lo, hi, PBT, .5, 'plug'); box(a - 2.3, b + 2.3, OUTY + 6.5, face - .6, lo - .3, hi + .3, PBT, .4, 'collar'); box(c - 4.2, c + 4.2, OUTY + 1.5, face + 8, hi, hi + 1.1, PBT, .3, 'latch'); box(c - 3.6, c + 3.6, OUTY + 1.2, OUTY + 3.6, hi + .9, hi + 2.3, PBT, .35, 'latch tab')
    for k in range(3):
        box(c - 3.2, c + 3.2, OUTY + 1.5 + k * .7, OUTY + 1.8 + k * .7, hi + 2.25, hi + 2.5, PBT, .08, 'ridge')
    per = [n // len(rows) + (1 if j < n % len(rows) else 0) for j in range(len(rows))]; st, col = [], []
    for z, m in zip(rows, per):
        for k in range(m):
            x = a + (b - a) * k / max(m - 1, 1); box(x - 1.0, x + 1.0, OUTY - .03, OUTY + 3, z - 1.0, z + 1.0, HOLE, 0, 'cell'); st.append([(x, -OUTY - 2, z), (x, -OUTY + 7, z)]); col.append(random.choice(SKY))
    g = np.array([c + (trunk[0] - c) * .42, -OUTY + 40 + abs(c - trunk[0]) * .12, 10.5]); way = [g, g + (np.array([0, 20, 0]) + (trunk - g) * (.25, 0, 0)), trunk + ((i - (len(plugs) - 1) / 2) * 9, 14, (i % 2) * 3 - 4), trunk + ((i - (len(plugs) - 1) / 2) * 9 + 30, 90, -10), trunk + ((i - (len(plugs) - 1) / 2) * 9 + 110, 190, -13)]
    bundle(st, col, .82, way, None, LOOM if i % 2 == 0 else TAPE)


def pud(cols, x0, colours, way, m, xs, r=.72):
    """a PUDP housing in a side-entry header, wires out of it: contacts odd (upper) and even"""
    a, b = x0 - 1.55, x0 + 2 * (cols - 1) + 1.55; f = H + .0; box(a + .3, b - .3, f - 8, f + 1.5, T + .85, T + 7.55, PBT, .25, 'pud'); box(a - .35, b + .35, f + .25, f + 1.55, T + .2, T + 8.7, PBT, .3, 'pud lip'); c = (a + b) / 2; n = min(5, cols * .9)
    box(c - n, c + n, f - 5, f + 1.3, T + 7.5, T + 8.6, PBT, .25, 'pud latch'); st, col = [], []
    for k in range(cols):
        for z, i in ((T + 5.1, 2 * k), (T + 3.1, 2 * k + 1)):
            x = x0 + 2 * k; box(x - .82, x + .82, f + 1.0, f + 1.58, z - .82, z + .82, HOLE, 0, 'cell')
            if colours[i]:
                st.append([(x, -(f + .5), z), (x, -(f + 6), z)]); col.append(colours[i])
    return bundle(st, col, r, way, None, m)


AEM = ['green', 'white', 'orange', None, 'red', 'black', None, 'brown']                        # AEM 30-3427, pins 1 to 8
ADD = ['blue', 'sky', 'violet', 'grey', 'orange', 'white', 'yellow', 'brown', 'green', 'lime', 'pink', 'violet', 'grey', 'red', 'red', 'black', 'black', 'black', 'yellow', 'green']      # pins 1 to 20
far = -H; j2 = 36.0 if KIND == 'edge' else 42.0; e = -D['y1']
pud(4, j2, AEM, [(j2 + 2, e - 24, 5.2), (j2 + 1, e - 44, 3), (j2 - 14, e - 84, GROUND + 4), (j2 - 58, e - 138, GROUND + 3.6), (j2 - 130, e - 178, GROUND + 3.6), (j2 - 330, e - 230, GROUND + 3.6)], BRAID, None)
if KIND == 'edge':
    x = 50.72; pud(10, x, ADD, [(x + 8, e - 40, 6.2), (x + 7, e - 62, 4.4), (x - 4, e - 104, GROUND + 6), (x - 42, e - 160, GROUND + 5.4), (x - 110, e - 214, GROUND + 5.4), (x - 300, e - 290, GROUND + 5.4)], BRAID, None)
else:                                                               # top entry: the plug stands in the header, the wires turn towards the slot
    x = 70.0; box(x - 1.4, x + 19.4, 127.6, 134.1, T + 3, T + 10.2, PBT, .25, 'pud'); box(x - 1.95, x + 19.95, 126.7, 134.9, T + 9.6, T + 11, PBT, .3, 'pud lip'); st = []
    for k in range(10):
        for r, (yy, top) in enumerate(((130.5, 18.1), (132.5, 15.4))):
            u = x + 2 * k; box(u - .82, u + .82, yy - .82, yy + .82, T + 10.5, T + 11.03, HOLE, 0, 'cell'); v = 79 + (u - 79) * .98; w = 79 + (u - 79) * .93; z = top - 1.0 * (r == 0) + .0
            st.append([(u, -yy, T + 10), (u, -yy - .2, top - 2.6), (u + (v - u) * .3, -yy - 2.6, top - .2), (v, -yy - 9, z), (w, e + 6, 17.2 if r == 0 else 15.1), (w, e - 5, 16.9 if r == 0 else 14.9)])
    bundle(st, ADD, .72, [(70, e - 40, 13.0), (65, e - 58, 9.5), (48, e - 100, GROUND + 7), (8, e - 156, GROUND + 5.4), (-62, e - 206, GROUND + 5.4), (-260, e - 280, GROUND + 5.4)], None, BRAID)

z = T + 1.66; f = H + .35                                            # USB-C: moulded plug and cable
box(80 - 6.1, 80 + 6.1, f, f + 21, z - 3.1, z + 3.1, CABLE, 1.6, 'usb'); box(80 - 4.1, 80 + 4.1, f - 6, f + .5, z - 1.15, z + 1.15, STEEL, 1.0, 'usb shell')
sweep([(80, -(f + 20 + i * 1.0), z) for i in range(14)], lambda L, a: 3.0 - L * .05 - (.35 if (L / 1.9) % 1 < .4 else 0), CABLE, 24, .3, 'relief', True)
sweep([(80, -(f + 20), z), (80, -(f + 42), z - .6), (84, -(f + 74), GROUND + 3), (104, -(f + 122), GROUND + 2.1), (150, -(f + 178), GROUND + 2.1), (300, -(f + 260), GROUND + 2.1)], 1.95, CABLE, 20, 1, 'usb cable')
x, yb = 114.87, H - .15                                              # the MAP sensor's hose, pushed over the barb, and its zip tie
o = sweep([(x, -(yb - 9.5), 7.7), (x, -(yb + 2), 7.7), (x, -(yb + 30), 7.6), (x + 3, -(yb + 62), 3), (x + 22, -(yb + 112), GROUND + 4.2), (x + 84, -(yb + 165), GROUND + 4.2), (x + 260, -(yb + 230), GROUND + 4.2)], 3.9, RUBBER, 32, 1, 'hose')
sweep([(x, -(yb - 6.2 + k * .5), 7.7) for k in range(6)], 4.35, TIE, 32, 1, 'tie', True); box(x - 2.2, x + 2.2, yb - 6.4, yb - 3.5, 11.4, 14.4, TIE, .3, 'tie head')
PIECES['plugged'] = list(set(bpy.data.objects) - before)

# ---------------------------------------------------------------------------------------------- light, ground, camera
g = obj('ground', [(-6000, -6000, GROUND - .02), (6000, -6000, GROUND - .02), (6000, 6000, GROUND - .02), (-6000, 6000, GROUND - .02)], [(0, 1, 2, 3)], mat('ground', (226, 227, 229), .55))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.86, .9, .96, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .55


def light(at, to, size, power, c=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = c; o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return o


R = S.render; S.cycles.device = 'CPU'; R.engine = 'CYCLES'; S.cycles.samples = int(SAMPLES); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 7; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03
R.threads_mode = 'FIXED'; R.threads = int(os.environ.get('THREADS', '3')); R.use_persistent_data = True; R.image_settings.file_format = 'JPEG'; R.image_settings.quality = 93; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .35
CAM = {'rear': ((-95, -545, 285), (76, -178, -2), 52), 'open': ((-28, -470, 400), (77, -118, 2), 52), 'front': ((262, 330, 235), (80, 12, 4), 50), 'cutouts': ((38, -560, 130), (77, -150, 8), 78)}
scale = float(os.environ.get('SCALE', '1'))
if os.environ.get('CROP'):                                           # a detail, for checking: x0,x1,y0,y1 from 0 to 1, y up
    R.use_border = R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = map(float, os.environ['CROP'].split(','))
for v in VIEWS:
    at, to, lens = CAM[v]; cam = bpy.data.cameras.new(v); o = bpy.data.objects.new(v, cam); COL.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = lens; cam.clip_end = 20000; S.camera = o
    s = 1 if v == 'front' else -1; L = [light((-330, s * 260 - 80, 520), (77, -80, 0), (420, 300), 2.6e7 / 10, (1, .97, .93)), light((520, s * 120 - 80, 330), (77, -80, 0), (300, 300), 1.1e7 / 10, (.93, .96, 1)), light((-460, -330, 330) if v == 'open' else (77, -s * 420 - 80, 420), (77, -80, 10), (400, 160), 1.2e6)]   # seen from above, a light behind the board would lie on it as glare
    show = dict(always=True, roof=v != 'open', open=v == 'open', plugged=v != 'cutouts')
    for k, ob in PIECES.items():
        for q in ob:
            q.hide_render = not show[k]
    R.resolution_x, R.resolution_y = {'cutouts': (1600, 676)}.get(v, (1600, 1067)); R.resolution_percentage = int(100 * scale); R.filepath = f'{OUT}/{YEAR}_{KIND}_{v}.jpg'; bpy.ops.render.render(write_still=True); print('wrote', R.filepath, flush=True)
    for q in L:
        bpy.data.objects.remove(q)
