"""Picture of one or more built systems (see run.sh)."""
import bpy, sys, os, math, json
from mathutils import Vector as V
a = sys.argv[sys.argv.index('--') + 1:]; out, view, systems = a[:3]; o = dict(x.split('=', 1) for x in a[3:]); CO = os.environ['CAR_OUT']
bpy.ops.wm.read_factory_settings(use_empty=True)
for s in systems.split(','):
    f = f'{CO}/{s}.glb'
    if os.path.exists(f): bpy.ops.import_scene.gltf(filepath=f)
    else: print('not built yet:', s)
only, hide = [set(o[k].split(',')) if k in o else set() for k in ('only', 'hide')]; M = [x for x in bpy.data.objects if x.type == 'MESH']
def hit(x, S): return any(x.name == k or (k.endswith('*') and x.name.startswith(k[:-1])) for k in S)
for x in M:
    if (only and not hit(x, only)) or hit(x, hide): x.hide_render = True
vis = [x for x in M if not x.hide_render]; assert vis, 'nothing to show'
P = [x.matrix_world @ V(c) for x in vis for c in x.bound_box]; lo, hi = [V([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]; c = (lo + hi) / 2; R = (hi - lo).length / 2
sc = bpy.context.scene; cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_start = .005; cam.lens = 60
D = dict(front=(0, -1, 0), rear=(0, 1, 0), left=(1, 0, 0), right=(-1, 0, 0), top=(0, 0, 1), bottom=(0, 0, -1), fl=(.8, -1, .5), fr=(-.8, -1, .5), rl=(.8, 1, .5), rr=(-.8, 1, .5))
W, H = map(int, o.get('size', '900x640').split('x'))
if view in D:
    d = V(D[view]).normalized(); q = (-d).to_track_quat('-Z', 'Y') if view in ('top', 'bottom') else (-d).to_track_quat('-Z', 'Y'); cam.type = 'ORTHO' if max(map(abs, D[view])) == 1 and sum(map(abs, D[view])) == 1 else 'PERSP'; co.rotation_euler = q.to_euler()
    if cam.type == 'ORTHO':
        m = q.to_matrix(); w, h = [max(abs((p - c).dot(m.col[i])) for p in P) * 2 for i in (0, 1)]; cam.ortho_scale = 1.06 * max(w, h * W / H); co.location = c + d * (R * 2 + 1)
    else: co.location = c + d * R * 1.06 / math.sin(math.atan(18 / cam.lens * min(1, H / W) if H < W else 18 / cam.lens))
else:
    q = view.split(':'); e, t = V(map(float, q[0].split(','))), V(map(float, q[1].split(','))); cam.lens = float(q[2]) if len(q) > 2 else 50; co.location = e; co.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler()
if 'clip' in o:       # cut the model open: keep the side below the value
    ax, val = o['clip'].split(':'); n = V([float(ax == k) for k in 'xyz'])
    import bmesh
    for x in vis:
        x.data = x.data.copy(); b = bmesh.new(); b.from_mesh(x.data); b.transform(x.matrix_world); x.matrix_world.identity(); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=n * float(val), plane_no=n, clear_outer=True); b.to_mesh(x.data); b.free()
w = bpy.data.worlds.new('w'); sc.world = w; nt = w.node_tree; bg = nt.nodes['Background']
if os.path.exists(CO + '/studio.hdr'): e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(CO + '/studio.hdr'); nt.links.new(e.outputs[0], bg.inputs[0]); lp = nt.nodes.new('ShaderNodeLightPath'); b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (.55, .58, .62, 1); mx = nt.nodes.new('ShaderNodeMixShader'); [nt.links.new(p, q) for p, q in ((lp.outputs['Is Camera Ray'], mx.inputs[0]), (bg.outputs[0], mx.inputs[1]), (b2.outputs[0], mx.inputs[2]), (mx.outputs[0], nt.nodes['World Output'].inputs[0]))]
else: bg.inputs[0].default_value = (.75, .8, .86, 1)
bg.inputs[1].default_value = float(o.get('light', 1))
for d, e, s in (((-3, -4, 5), 350, 3), ((4, 2, 4), 200, 3), ((0, 3, -3), 60, 4)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e * (max(R, .15) / 2) ** 2; l.size = s * max(R, .15) / 2; lo_ = bpy.data.objects.new('l', l); sc.collection.objects.link(lo_); lo_.location = c + V(d) * max(R, .15) / 2; lo_.rotation_euler = (c - lo_.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(o.get('samples', 12)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
print('picture', out, 'shows', len(vis), 'pieces; box', [round(v, 3) for v in lo], [round(v, 3) for v in hi])
