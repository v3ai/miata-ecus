"""The copper layers for the viewer's expanded view: one picture per layer, seen from above (the lower ones as through glass).

usage: layers.py <board.kicad_pcb> <prefix> [px on the long side]      writes <prefix>cu1.webp (top) ... cu4.webp (bottom) next to the viewer (or in OUTDIR)
Bright copper: tracks, vias, pads and the pours of single wires. Darker copper: the poured ground, redder where the pour is a supply. Pale: the fibreglass under it. Clear: holes and beyond the edge.
The picture covers the same rectangle as the surface maps of pcb3d.py, whose <prefix>parts.json has to be there. Needs pcbnew, kicad-cli, rsvg-convert.
"""
import sys, os, re, json, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw
import pcbnew

BOARD, PRE = sys.argv[1], sys.argv[2]; LONG = int(sys.argv[3]) if len(sys.argv) > 3 else 3072
OUT = os.environ.get('OUTDIR', os.path.dirname(os.path.abspath(__file__)))
b = pcbnew.LoadBoard(BOARD); tab = json.load(open(f'{OUT}/{PRE}parts.json')); BW, BH = tab['size']
k = LONG / max(BW, BH); W, H = round(BW * k), round(BH * k); S = 2                          # drawn at twice the size, then halved: smooth edges
ox, oy = 100 + tab['centre'][0] - BW / 2, 50 + tab['centre'][1] - BH / 2
P = lambda v: ((v.x / 1e6 - ox) * k * S, (v.y / 1e6 - oy) * k * S)
GLASS, POUR, WIRE, SUPPLY = (np.array(c, float) for c in ((206, 199, 160), (150, 88, 48), (236, 158, 92), (190, 84, 60)))


def canvas():
    im = Image.new('L', (W * S, H * S), 0); return im, ImageDraw.Draw(im)


def poly(d, s, fill=255):
    for i in range(s.OutlineCount()):
        for o, f in [(s.Outline(i), fill)] + [(s.Hole(i, h), 0) for h in range(s.HoleCount(i))]:
            d.polygon([P(o.CPoint(j)) for j in range(o.PointCount())], fill=f)


half = lambda im: np.asarray(im.resize((W, H), Image.BOX), float)[..., None] / 255
edge = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(edge); solid, d = canvas(); poly(d, edge)
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA': (x, y), r = P(t.GetPosition()), t.GetDrillValue() / 2e6 * k * S; d.ellipse((x - r, y - r, x + r, y + r), fill=0)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetDrillSize().x > 0:
            s = pcbnew.SHAPE_POLY_SET(); q = p.GetEffectiveHoleShape(); a, e, r = q.GetSeg().A, q.GetSeg().B, q.GetWidth() / 2e6 * k * S
            for c in (P(a), P(e)): d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=0)
            d.line([P(a), P(e)], fill=0, width=round(2 * r))
solid = half(solid); size = []
for n, l in enumerate(b.GetEnabledLayers().CuStack(), 1):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--exclude-drawing-sheet', '--page-size-mode', '2', '--black-and-white', '-l', b.GetStandardLayerName(l), '-o', f'{tmp}/a.svg', BOARD], check=True, capture_output=True)
        subprocess.run(['rsvg-convert', '-w', str(W * S), '-h', str(H * S), '-b', 'white', f'{tmp}/a.svg', '-o', f'{tmp}/a.png'], check=True)
        cu = 1 - half(Image.open(f'{tmp}/a.png').convert('L'))
    im, d = canvas()
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA': (x, y), r = P(t.GetPosition()), t.GetWidth(l) / 2e6 * k * S; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        elif t.GetLayer() == l:
            w = t.GetWidth() / 1e6 * k * S; q = [P(t.GetStart()), P(t.GetEnd())]; d.line(q, fill=255, width=round(w))
            for x, y in q: d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(l) and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH: s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, l, 0, 5000, pcbnew.ERROR_INSIDE); poly(d, s)
    sup, d = canvas(); own = ImageDraw.Draw(im)
    for z in b.Zones():
        net = z.GetNetname().split('/')[-1]
        if not z.IsOnLayer(l) or z.GetIsRuleArea() or net == 'GND': continue
        poly(d if re.match(r'\+|VBAT|V5_|.*12V', net) else own, z.GetFilledPolysList(l))      # another net's pour: as bright as its tracks
    sup = half(sup); wire = np.minimum(half(im), cu); rgb = GLASS * (1 - cu) + (POUR * (1 - sup) + SUPPLY * sup) * (cu - wire) + WIRE * wire
    o = f'{OUT}/{PRE}cu{n}.webp'; Image.fromarray(np.dstack([rgb, solid * 255]).round().astype('uint8'), 'RGBA').save(o, quality=72, method=5, alpha_quality=80); size.append(os.path.getsize(o) // 1000)
print('copper layers', len(size), 'kB', size)
