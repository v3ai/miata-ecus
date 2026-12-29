"""Viewer assets for any board: photoreal surface maps, component model, parts table.

usage: pcb3d.py <board.kicad_pcb> <prefix> <daughter | mb:<year module> | merged:<year module> | draft:<year module>> [px on the long side]
(draft: a board whose parts differ from the design sources: values and part numbers are read from the board itself)
writes (prefix '' = the daughterboard's historic names):
  <prefix>top_albedo/orm/normal.webp, <prefix>bottom_*.webp   board surfaces
  <prefix>board.glb.gz.b64.txt                                   merged component meshes
  <prefix>parts.json                                             parts table with 3D pick boxes
Board-local world frame: mm, Y up, board bottom face at y = 0, centred on the outline's bbox.
Parts with no KiCad 3D model get procedural ones: the harness header, Micro-Fit and JST PUD plugs and microSD holder in detail (connectors.py),
the MAP sensor, fuse, crystal and buttons below.
Each part's STEP model is read from KiCad's library by itself and set in its place here, so the parts keep their colours whatever
KiCad's version (the whole-board export of KiCad 9 loses them). Needs trimesh, cascadio, scipy, shapely, mapbox_earcut, rsvg-convert, gltfpack.
All the boards of the viewer: viewer/build_all.sh.
"""
import sys, os, json, math, subprocess, collections, re
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import pcbnew, trimesh

BOARD, PRE, KIND = sys.argv[1], sys.argv[2], sys.argv[3]
LONG = int(sys.argv[4]) if len(sys.argv) > 4 else 4096
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, '..', 'scripts')
OUT = os.environ.get('OUTDIR', HERE)           # where the assets go (default: next to the viewer)
MASK = os.environ.get('MASK', 'green')         # solder mask colour: green (the viewer) or black (README renders)
FINISH = os.environ.get('FINISH', 'hasl')      # pad finish: hasl (tin, the default) or enig (gold, README renders)
sys.path.insert(0, SCRIPTS); sys.path.insert(0, HERE)
import connectors
WORK = os.path.join(HERE, 'work_' + (PRE or 'daughter'))
os.makedirs(WORK, exist_ok=True)
GLTFPACK = os.environ.get('GLTFPACK', 'gltfpack')        # npm i gltfpack, or set GLTFPACK to its path
MODELS = os.environ.get('KICAD_3DMODELS', '/usr/share/kicad/3dmodels').rstrip('/')   # KiCad's 3D library folder
ENV = dict(os.environ, **{f'KICAD{v}_3DMODEL_DIR': MODELS for v in (6, 7, 8, 9)})
FOOTPRINTS = os.environ.get('KICAD_FOOTPRINTS', '/usr/share/kicad/footprints').rstrip('/')   # KiCad's footprint library


def pos0(p):
    """A pad's position in its footprint's own frame (KiCad 7: GetPos0; KiCad 8 and later: GetFPRelativePosition)."""
    return p.GetPos0() if hasattr(p, 'GetPos0') else p.GetFPRelativePosition()


board = pcbnew.LoadBoard(BOARD)

# ---------------------------------------------------------------- layer rasters
LAYERS = ['F.Cu', 'B.Cu', 'F.Mask', 'B.Mask', 'F.SilkS', 'B.SilkS']
for L in LAYERS:
    svg = f'{WORK}/{L}.svg'
    subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--exclude-drawing-sheet', '--page-size-mode', '2',
                    '--black-and-white', '-l', L, '-o', svg, BOARD], check=True, capture_output=True)
head = open(f'{WORK}/F.Cu.svg').read(2000)
BW, BH = (float(v) for v in re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"', head).groups())
if BW >= BH:
    W = LONG; H = int(round(LONG * BH / BW))
else:
    H = LONG; W = int(round(LONG * BW / BH))
for L in LAYERS:
    subprocess.run(['rsvg-convert', '-w', str(W), '-h', str(H), '-b', 'white', f'{WORK}/{L}.svg', '-o', f'{WORK}/{L}.png'], check=True)
bb = board.ComputeBoundingBox(False)          # the SVG page covers every item, incl. silk past the edge
cxk, cyk = pcbnew.ToMM(bb.Centre().x), pcbnew.ToMM(bb.Centre().y)
ox, oy = cxk - BW / 2, cyk - BH / 2           # KiCad mm of the raster's top-left corner
sx, sy = W / BW, H / BH
PX = BW / W
CX, CZ = ox + BW / 2, oy + BH / 2             # world origin in KiCad mm
rng = np.random.default_rng(7)
print(f'{PRE or "daughter"}: {BW:.2f} x {BH:.2f} mm, raster {W} x {H}')


def lay(name):
    return np.array(Image.open(f'{WORK}/{name}.png').convert('L')) < 128


def px(x, y):
    return (pcbnew.ToMM(x) - ox) * sx, (pcbnew.ToMM(y) - oy) * sy


# outline from Edge.Cuts (works for notched / rounded outlines)
ps = pcbnew.SHAPE_POLY_SET()
board.GetBoardPolygonOutlines(ps)
im = Image.new('L', (W, H), 0)
d = ImageDraw.Draw(im)
for k in range(ps.OutlineCount()):
    o = ps.Outline(k)
    d.polygon([px(o.CPoint(i).x, o.CPoint(i).y) for i in range(o.PointCount())], fill=255)
inside = np.array(im) > 127
outside = ~inside
edge_band = inside & (ndi.distance_transform_edt(inside) < 6)
yy, xx = np.mgrid[0:H, 0:W]


def disc(mask, cx, cy, r, val=True):
    x0, x1 = int(max(0, cx - r - 2)), int(min(W, cx + r + 3))
    y0, y1 = int(max(0, cy - r - 2)), int(min(H, cy + r + 3))
    sub = (xx[y0:y1, x0:x1] - cx) ** 2 + (yy[y0:y1, x0:x1] - cy) ** 2 <= r * r
    mask[y0:y1, x0:x1][sub] = val


holes = np.zeros((H, W), bool)
via_hole = np.zeros((H, W), bool)
for t in board.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        cx, cy = px(t.GetPosition().x, t.GetPosition().y)
        disc(via_hole, cx, cy, pcbnew.ToMM(t.GetDrillValue()) / 2 * sx)
for fp in board.GetFootprints():
    for p in fp.Pads():
        if p.GetDrillSize().x > 0:
            cx, cy = px(p.GetPosition().x, p.GetPosition().y)
            disc(holes, cx, cy, pcbnew.ToMM(p.GetDrillSize().x) / 2 * sx)


def noise(scale, amp):
    n = ndi.gaussian_filter(rng.standard_normal((H // scale + 2, W // scale + 2)), 1.0)
    n = ndi.zoom(n, scale, order=1)[:H, :W]
    return n / (np.abs(n).max() + 1e-9) * amp


weave = (np.sin(xx * PX * 2 * np.pi / 0.42) * np.sin(yy * PX * 2 * np.pi / 0.42)) * 0.5
mottle = noise(64, 1.0) + noise(8, 0.35)
# solder mask over bare laminate / over copper, plugged-via dimples
MASKS = {'green': ([8, 54, 30], [22, 92, 46], [5, 26, 14]),
         'black': ([11, 12, 13], [27, 28, 30], [4, 4, 5])}
C_LAM, C_CU, C_DIMPLE = (np.array(c, float) for c in MASKS[MASK])
C_HASL = np.array([214, 178, 104] if FINISH == 'enig' else [206, 207, 203], float); C_SILK = np.array([238, 238, 230], float)
C_BARE = np.array([92, 98, 58], float)


def build(side, cu, mask_open, silk):
    cu = cu & ~outside
    exposed = mask_open & cu & ~edge_band
    silk = silk & ~mask_open & ~edge_band & ~outside
    masked = ~exposed & ~outside
    h = ndi.gaussian_filter(cu * 0.035, 1.6 * PX * 0 + 1.6)
    dist = ndi.distance_transform_edt(exposed)
    dome = 0.02 if FINISH == 'enig' else 0.12                # ENIG is flat; HASL solder domes on the pads
    h = np.where(exposed, 0.035 + np.minimum(dist * PX, 0.25) * dome, h)
    h += ndi.gaussian_filter(silk * 0.022, 0.8)
    h -= ndi.gaussian_filter(via_hole * 0.03, 1.0)
    h += weave * 0.0012 * (~cu & masked) + mottle * 0.0008
    gy, gx = np.gradient(h, PX)
    n = np.dstack([-gx * 2.2, gy * 2.2, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    normal = ((n * 0.5 + 0.5) * 255).astype(np.uint8)
    cov = ndi.gaussian_filter(cu.astype(float), 1.2)[..., None]
    col = C_LAM * (1 - cov) + C_CU * cov
    col *= (1 + mottle[..., None] * 0.05 + (weave * (cov[..., 0] < 0.5))[..., None] * 0.04)
    col = np.where(via_hole[..., None] & masked[..., None], C_DIMPLE, col)
    s = ndi.gaussian_filter(silk.astype(float), 0.7)[..., None]
    col = col * (1 - s) + C_SILK * (1 + mottle[..., None] * 0.02) * s
    hasl = C_HASL * (1 + (noise(4, 1.0) * (0.02 if FINISH == 'enig' else 0.05))[..., None])
    bare = mask_open & ~cu & ~edge_band & ~outside
    col = np.where(bare[..., None], C_BARE * (1 + mottle[..., None] * 0.05), col)
    col = np.where(exposed[..., None], hasl, col)
    alpha = np.where(outside | holes, 0, 255).astype(np.uint8)
    albedo = np.dstack([np.clip(col, 0, 255).astype(np.uint8), alpha])
    clear = np.where(masked & ~bare & ~(s[..., 0] > 0.5), 255, 0).astype(np.uint8)
    rough = np.where(exposed, (0.2 + noise(4, 0.03)) if FINISH == 'enig' else (0.32 + noise(4, 0.08)), np.where(s[..., 0] > 0.5, 0.82, np.where(bare, 0.7, 0.42 + mottle * 0.04)))
    orm = np.dstack([clear, np.clip(rough * 255, 0, 255).astype(np.uint8), (np.where(exposed, 255, 0)).astype(np.uint8)])
    for k, a, mode, q in (('albedo', albedo, 'RGBA', 90), ('orm', orm, 'RGB', 90), ('normal', normal, 'RGB', 92)):
        Image.fromarray(a, mode).save(f'{OUT}/{PRE}{side}_{k}.webp', quality=q, method=6)


build('top', lay('F.Cu'), lay('F.Mask'), lay('F.SilkS'))
build('bottom', lay('B.Cu'), lay('B.Mask'), lay('B.SilkS'))
print('surface maps done')

# ---------------------------------------------------------------- parts table
if KIND == 'daughter':
    import design
    meta = {p['ref']: p for p in design.parts}
elif KIND.startswith(('merged:', 'draft:')):
    import merged_common
    core, mother = merged_common.parts(KIND.split(':')[1])
    meta = {p['ref']: p for p in core + mother}
    CORE = {p['ref'] for p in core}
else:
    import importlib, mb_common
    M = importlib.import_module(KIND.split(':')[1]); M.build_parts()
    meta = {p['ref']: p for p in mb_common.parts}
MPN = json.load(open(os.path.join(SCRIPTS, 'mpn.json')))
EXTRA_MPN = {'TE 174917-6': ('TE Connectivity', '174917-6')}
DESC = {p['lcsc']: p.get('desc', '') for p in meta.values() if p.get('lcsc')} if KIND.startswith('draft:') else {}
rows = []
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref.startswith('H') or ref.startswith('NT'):
        continue
    b = fp.GetBoundingBox(False, False)
    md = meta.get(ref, {})
    if KIND.startswith('draft:'):
        code = fp.GetFieldText('LCSC') if fp.HasField('LCSC') else ''
        md = dict(value=fp.GetValue(), lcsc=code, desc=DESC.get(code, ''))
    r = dict(ref=ref, value=md.get('value', fp.GetValue()), lcsc=md.get('lcsc', ''), desc=md.get('desc', ''),
             fp=fp.GetFPIDAsString().split(':')[-1],
             x0=round(pcbnew.ToMM(b.GetLeft()) - ox, 3), y0=round(pcbnew.ToMM(b.GetTop()) - oy, 3),
             x1=round(pcbnew.ToMM(b.GetRight()) - ox, 3), y1=round(pcbnew.ToMM(b.GetBottom()) - oy, 3))
    if KIND.startswith('merged:'):      # a draft is laid out as one, so it has no halves
        r['half'] = 'd' if ref in CORE else 'mb'
    m = MPN.get(r['lcsc'])
    if m and m.get('mpn'):
        r['mfr'], r['mpn'] = m['mfr'], m['mpn']
    elif r['value'] in EXTRA_MPN:
        r['mfr'], r['mpn'] = EXTRA_MPN[r['value']]
    rows.append(r)

# ---------------------------------------------------------------- component model
# This KiCad install lacks a few library models: point those footprints at an equivalent body that it has
# (the exposed pad of the SOIC-8 parts is underneath, out of sight). Crystal, tactile switches and the
# parts with no library model at all get procedural models below.
SUBST = {'USB_C_Receptacle_HRO_TYPE-C-31-M-12': 'Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.wrl',   # the same size
         'SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm': 'Package_SO.3dshapes/SO-8_3.9x4.9mm_P1.27mm.wrl',
         'Infineon_PG-DSO-8-27_3.9x4.9mm_EP2.65x3mm': 'Package_SO.3dshapes/SO-8_3.9x4.9mm_P1.27mm.wrl',
         'Fuse_1812_4532Metric': 'Capacitor_SMD.3dshapes/C_1812_4532Metric.wrl'}
import cascadio
# drawn below or in connectors.py instead, in more detail
DRAWN = re.compile(r'TE_\d+-\d+_|JST_PUD_|Molex_Micro-Fit|Molex_47219|Fuse_2920|Crystal_SMD_5032|TS-1187A|MPX5700')
LOADED, LOST = {}, []


def to_world(v):
    v = v * 1000.0
    return np.column_stack([v[:, 0] - CX, v[:, 2], -v[:, 1] - CZ])


def library(path):
    """a STEP model's meshes in mm (x right, y up the board, z up), by colour"""
    if path not in LOADED:
        glb = f'{WORK}/part.glb'
        cascadio.step_to_glb(path, glb, tol_linear=0.02, tol_angular=0.4)
        src, out = trimesh.load(glb), []
        for node in src.graph.nodes_geometry:
            T, gname = src.graph[node]
            g = src.geometry[gname].copy(); g.apply_transform(T)
            m = getattr(g.visual, 'material', None)
            col = (128, 128, 128) if m is None or m.baseColorFactor is None else tuple(int(c) for c in m.baseColorFactor[:3])
            out.append((col, np.asarray(g.vertices) * 1000.0, np.asarray(g.faces)))
        LOADED[path] = out
    return LOADED[path]


def spin(v, axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); a, b = [(1, 2), (2, 0), (0, 1)][axis]
    v = v.copy(); v[:, a], v[:, b] = c * v[:, a] - s * v[:, b], s * v[:, a] + c * v[:, b]
    return v


groups = collections.defaultdict(list)
boxes, brd = [], None
for fp in board.GetFootprints():
    key = fp.GetFPIDAsString().split(':')[-1]
    if DRAWN.search(key) or not len(fp.Models()):
        continue
    assert not fp.IsFlipped(), fp.GetReference()      # every part with a body is on the top
    x0, y0 = pcbnew.ToMM(fp.GetPosition().x), pcbnew.ToMM(fp.GetPosition().y)
    for m in fp.Models():
        f = re.sub(r'\$\{KICAD\d+_3DMODEL_DIR\}', MODELS, m.m_Filename).replace('${KIPRJMOD}', os.path.dirname(os.path.abspath(BOARD)))
        f = os.path.splitext(f)[0] + '.step'
        if not os.path.exists(f) and key in SUBST:
            f = f'{MODELS}/{os.path.splitext(SUBST[key])[0]}.step'
        if not os.path.exists(f):
            LOST.append(f'{fp.GetReference()} {os.path.basename(f)}'); continue
        for col, v, faces in library(f):
            v = v * [m.m_Scale.x, m.m_Scale.y, m.m_Scale.z]
            for axis, deg in enumerate((m.m_Rotation.x, m.m_Rotation.y, m.m_Rotation.z)):
                v = spin(v, axis, -deg)
            v = spin(v + [m.m_Offset.x, m.m_Offset.y, m.m_Offset.z], 2, fp.GetOrientationDegrees())
            mesh = trimesh.Trimesh(np.column_stack([x0 + v[:, 0] - CX, v[:, 2] + 1.6, y0 - v[:, 1] - CZ]), faces, process=False)
            groups[col].append(mesh); boxes.append(mesh.bounds)
print('no 3D model:', LOST or 'none')
# the bare board, for its outline and holes
step = f'{WORK}/board.step'
subprocess.run(['kicad-cli', 'pcb', 'export', 'step', '--no-components', '-f', '-o', step, BOARD], check=True, capture_output=True)
cascadio.step_to_glb(step, f'{WORK}/board.glb', tol_linear=0.02, tol_angular=0.4)
src = trimesh.load(f'{WORK}/board.glb')
for node in src.graph.nodes_geometry:
    T, gname = src.graph[node]
    g = src.geometry[gname].copy(); g.apply_transform(T)
    v = to_world(np.asarray(g.vertices)); v[:, 1] -= v[:, 1].min()
    mesh = trimesh.Trimesh(v, np.asarray(g.faces), process=False)
    ext = mesh.bounds[1] - mesh.bounds[0]
    if ext[0] > 0.6 * BW and ext[2] > 0.6 * BH and ext[1] < 2.0:
        brd = mesh
assert brd is not None, 'no board in the STEP export'


# procedural models for footprints without a usable KiCad model
def fp_frame(ref):
    fp = board.FindFootprintByReference(ref)
    x0, y0 = pcbnew.ToMM(fp.GetPosition().x), pcbnew.ToMM(fp.GetPosition().y)
    th = math.radians(fp.GetOrientationDegrees())
    def f(lx, ly, z):
        X = x0 + lx * math.cos(th) + ly * math.sin(th); Y = y0 - lx * math.sin(th) + ly * math.cos(th)
        return (X - CX, z, Y - CZ)
    return f


def cuboid(f, lx0, lx1, ly0, ly1, z0, z1):
    b = trimesh.creation.box(bounds=[[lx0, ly0, z0], [lx1, ly1, z1]])
    v = np.array([f(*p) for p in b.vertices])
    m = trimesh.Trimesh(v, b.faces, process=False)
    if np.linalg.det(np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]])) < 0:   # (x,y,z)->(x,z,y) mirrors: flip winding
        m.invert()
    return m


def cylinder(f, lx, ly, z, r, length, axis='-y', sections=24):
    c = trimesh.creation.cylinder(radius=r, height=length, sections=sections)
    v = c.vertices.copy()                                  # axis along local z, centred
    if axis == '-y':
        loc = np.column_stack([lx + v[:, 0], ly - length / 2 + v[:, 2], z + v[:, 1]])
    else:
        loc = np.column_stack([lx + v[:, 0], ly + v[:, 1], z + length / 2 + v[:, 2]])
    m = trimesh.Trimesh(np.array([f(*p) for p in loc]), c.faces, process=False)
    if axis == '-y':
        m.invert(); m.invert()
    m.fix_normals()
    return m


def fp_shape(fp, name):
    """numbered pads (number, x, y), holes without copper (x, y) and the F.Fab lines, all in the footprint's own frame"""
    pads, holes = [], []
    for p in fp.Pads():
        q = pos0(p); x, y = pcbnew.ToMM(q.x), pcbnew.ToMM(q.y)
        if p.GetNumber():
            pads.append((p.GetNumber(), x, y))
        else:
            holes.append((x, y))
    fab = []
    lib, _, item = name.partition(':')
    path = f'{FOOTPRINTS}/{lib}.pretty/{item}.kicad_mod'
    if os.path.exists(path):
        fab = [tuple(map(float, m)) for m in re.findall(
            r'fp_line\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)[^\n]*?\(layer "?F\.Fab"?\)', open(path).read())]
    return pads, holes, fab


BLACK, DARK, TIN, CERAMIC = (24, 24, 26), (12, 12, 13), (165, 163, 146), (111, 102, 81)
NATURAL = (226, 221, 205)          # unpigmented nylon / PBT (JST housings)
TIE = (44, 44, 47)                 # the MAP sensor's cable tie: black, a shade lighter than the sensor so it shows
extra = collections.defaultdict(list)
if True:                       # procedural models (both boards)
    for fp in board.GetFootprints():
        name = fp.GetFPIDAsString()
        ref = fp.GetReference()
        f = fp_frame(ref)
        own = connectors.model(name, *fp_shape(fp, name), f)        # detailed models: harness headers, Micro-Fit, microSD holder
        if own:
            for col, ms in own.items():
                extra[col] += ms
        elif name.endswith('Fuse_2920_7451Metric'):
            # 2920 (7.4 x 5.1 mm) polymer resettable fuse, the wideband heater's F1 on every motherboard: KiCad has no
            # model for this package, so without this only its two pads show. Dark body, tinned end terminals on the pads.
            extra[BLACK].append(cuboid(f, -2.9, 2.9, -2.5, 2.5, 1.6, 2.6))
            for sx in (-1, 1):
                x0, x1 = sorted((sx * 2.9, sx * 3.7))
                extra[TIN].append(cuboid(f, x0, x1, -2.55, 2.55, 1.6, 2.66))
        elif name.endswith('Crystal_SMD_5032-2Pin_5.0x3.2mm'):
            # 5032 ceramic crystal: tan ceramic base, seam-welded metal lid
            extra[CERAMIC].append(cuboid(f, -2.5, 2.5, -1.6, 1.6, 1.6, 1.95))
            extra[TIN].append(cuboid(f, -2.3, 2.3, -1.4, 1.4, 1.95, 2.75))
        elif name.endswith('SW_Push_1P1T_XKB_TS-1187A'):
            # XKB TS-1187A 5.1 x 5.1 mm SMD tactile switch, 1.5 mm tall: black base, steel cover, round black plunger,
            # four gull-wing terminals out to the pads
            extra[BLACK].append(cuboid(f, -2.55, 2.55, -2.55, 2.55, 1.6, 2.5))
            extra[TIN].append(cuboid(f, -2.55, 2.55, -2.55, 2.55, 2.5, 2.7))
            extra[BLACK].append(cylinder(f, 0, 0, 2.7, 1.25, 0.4, axis='z'))
            for p in fp.Pads():
                px, py = pcbnew.ToMM(pos0(p).x), pcbnew.ToMM(pos0(p).y)
                x0, x1 = sorted((px, px * 0.85))
                extra[TIN].append(cuboid(f, x0 - 0.35, x1 + 0.35, py - 0.35, py + 0.35, 1.6, 1.75))
        elif name.endswith('MPX5700_867C_Flat'):
            # 867C dual side-port body lying flat, the two barbs out of the edge opposite the leads
            extra[BLACK].append(cuboid(f, -14.95, 14.95, -5.3, 12.9, 1.6, 9.2))
            for lx in (-4.6, 4.6):
                extra[BLACK].append(cylinder(f, lx, -5.3, 5.4, 3.1, 2.5))
                extra[BLACK].append(cylinder(f, lx, -7.8, 5.4, 2.0, 8.5))
                extra[BLACK].append(cylinder(f, lx, -12.0, 5.4, 2.45, 1.6))
            for k in range(6):
                lx = -6.35 + 2.54 * k
                extra[TIN].append(cuboid(f, lx - 0.25, lx + 0.25, 12.9, 16.8, 2.4, 2.65))
                extra[TIN].append(cuboid(f, lx - 0.25, lx + 0.25, 16.3, 16.8, -2.0, 2.65))
        elif name.endswith('MPX5700AP_867B_Flat'):
            # 867B unibody lying flat, marking up (same outline as scripts/mk_map_fp.py). NXP's case drawing 867B-04 (MPX5700
            # data sheet): one solid block 7.75-8.26 mm thick, the mounting holes through all of it (no thinner flange; up
            # to 2026-11-23 this model had a 2.6 mm flange, and the BOM 10 mm screws that could not reach a nut), the barb's
            # axis 5.84-6.35 mm above the seating face, which lies on the board. One barb leaving the far edge 4 mm toward
            # pin 6, six leads bent 90 deg down into the board
            from shapely.geometry import Point as SP
            from shapely.ops import unary_union as SU
            YC, HX, PX = 3.81, 23.11 / 2, 4.0
            hull = SU([SP(0, YC).buffer(8.85, 64), SP(-HX, YC).buffer(3.3, 32), SP(HX, YC).buffer(3.3, 32)]).convex_hull
            flange = hull.difference(SP(-HX, YC).buffer(2.0, 32)).difference(SP(HX, YC).buffer(2.0, 32))

            def slab(poly, z0, z1):
                m = trimesh.creation.extrude_polygon(poly, z1 - z0)
                v = np.array([f(x, y, z + z0) for x, y, z in m.vertices])
                m = trimesh.Trimesh(v, m.faces, process=False); m.fix_normals(); m.unmerge_vertices(); return m   # crisp edges
            extra[BLACK].append(slab(flange, 1.6, 9.6))
            # held by a 2.5 mm cable tie: up through one hole, flat over the body, down the other, the head and the cut end
            # under the board, so only the smooth strap shows on top (2.5 x 1.1 mm goes through the board's 3.3 mm holes)
            from shapely.geometry import LineString as SL
            TW, TT, LEG, R = 2.5, 1.1, HX - 0.4, 1.1
            z0, z1 = -TT / 2, 9.6 + TT / 2                        # strap centre line under the board and over the body
            loop = []
            for cx, cz, a0 in ((LEG - R, z1 - R, 90), (LEG - R, z0 + R, 0), (R - LEG, z0 + R, -90), (R - LEG, z1 - R, -180)):
                loop += [(cx + R * math.cos(math.radians(a0 - t)), cz + R * math.sin(math.radians(a0 - t))) for t in range(0, 91, 10)]
            for w, t in ((TW, TT - 0.3), (TW - 0.4, TT)):         # two nested bands: a strap with its edges eased
                band = SL(loop + loop[:1]).buffer(t / 2, join_style=2)
                m = trimesh.creation.extrude_polygon(band, w)
                v = np.array([f(x, YC - w / 2 + y, z) for x, z, y in m.vertices])
                m = trimesh.Trimesh(v, m.faces, process=False); m.fix_normals(); m.unmerge_vertices()
                extra[TIE].append(m)
            extra[TIE].append(cuboid(f, -2.4, 2.4, YC - 2.3, YC + 2.3, -3.6, -0.1))
            # barb: profile (radius, distance beyond the body edge), revolved about the port axis
            edge = YC - (8.85 ** 2 - PX ** 2) ** 0.5
            prof = [(0, -1.0), (2.0, -1.0), (2.0, 1.0), (1.65, 1.0), (1.65, 4.5), (2.3, 4.5), (1.7, 11.0), (0, 11.0)]
            rv = trimesh.creation.revolve([(r, t) for r, t in prof], sections=32)
            zc = 1.6 + 6.1
            v = np.array([f(PX + x, edge - t, zc + y) for x, y, t in rv.vertices])
            rv = trimesh.Trimesh(v, rv.faces, process=False); rv.fix_normals()
            extra[BLACK].append(rv)
            for k in range(6):
                lx = -6.35 + 2.54 * k
                extra[TIN].append(cuboid(f, lx - 0.4, lx + 0.4, 12.0, 16.8, 3.0, 3.3))
                extra[TIN].append(cuboid(f, lx - 0.25, lx + 0.25, 16.3, 16.8, -2.0, 3.3))
for col, ms in extra.items():
    for m in ms:
        groups[col].append(m); boxes.append(m.bounds)

scene = trimesh.Scene()
METAL = {(165, 163, 146), (164, 163, 146), (198, 196, 160), (181, 129, 54), (111, 101, 80), (111, 102, 81)}
for col, ms in groups.items():
    m = trimesh.util.concatenate(ms)
    metal = col in METAL
    m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        baseColorFactor=list(col) + [255], metallicFactor=0.85 if metal else 0.0,
        roughnessFactor=0.35 if metal else 0.6, doubleSided=False))
    scene.add_geometry(m, geom_name=f'parts_{col[0]}_{col[1]}_{col[2]}')
if brd is not None:
    brd.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        baseColorFactor=[29, 79, 51, 255], metallicFactor=0.0, roughnessFactor=0.7))
    scene.add_geometry(brd, geom_name='board')
scene.export(f'{WORK}/merged.glb', include_normals=True)
subprocess.run([GLTFPACK, '-i', f'{WORK}/merged.glb', '-o', f'{WORK}/q.glb'], check=True, capture_output=True)
import gzip, base64
open(f'{OUT}/{PRE}board.glb.gz.b64.txt', 'w').write(base64.b64encode(gzip.compress(open(f'{WORK}/q.glb', 'rb').read(), 9)).decode())

# pick boxes: union of meshes whose centre falls in the footprint rectangle
cent = np.array([(b[0] + b[1]) / 2 for b in boxes])
for p in rows:
    ax, az = p['x0'] + ox - CX, p['y0'] + oy - CZ
    bx, bz = p['x1'] + ox - CX, p['y1'] + oy - CZ
    lo = np.array([ax, 1.6, az]); hi = np.array([bx, 1.8, bz])
    ins = (cent[:, 0] >= ax) & (cent[:, 0] <= bx) & (cent[:, 2] >= az) & (cent[:, 2] <= bz)
    for i in np.nonzero(ins)[0]:
        lo = np.minimum(lo, boxes[i][0]); hi = np.maximum(hi, boxes[i][1])
    hi[1] = max(hi[1], 1.8)
    p['box'] = [round(float(x), 3) for x in (*lo, *hi)]
# mounting holes (board mm, same frame as centre), for the viewer's standoffs
holes = [[round(pcbnew.ToMM(fp.GetPosition().x) - 100, 3), round(pcbnew.ToMM(fp.GetPosition().y) - 50, 3)]
         for fp in pcbnew.LoadBoard(BOARD).GetFootprints() if re.fullmatch(r'H\d+', fp.GetReference())]
json.dump(dict(size=[round(BW, 4), round(BH, 4)], centre=[round(CX - 100, 4), round(CZ - 50, 4)], holes=holes, parts=rows),
          open(f'{OUT}/{PRE}parts.json', 'w'), separators=(',', ':'))
print('parts', len(rows), 'meshes', len(boxes), 'groups', len(groups), 'board mesh', brd is not None)
