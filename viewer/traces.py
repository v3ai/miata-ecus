"""Which copper belongs to which part, for the viewer: a clicked part's traces light up.

usage: traces.py <board.kicad_pcb> <prefix>      writes <prefix>traces.json next to the viewer (or in OUTDIR)
  nets:  [{w: 1 if the net is a plane or a pour over much of the board (only the pieces next to the part are lit), t: tracks, v: vias, z: pours}]
         tracks: x0 y0 x1 y1 width layer, vias: x y diameter, one flat list each, in 1/100 mm from the board file's (100, 50) corner;
         layer 0 top, 1 bottom, 2 inside. pours: [layer, outline, hole, ...], each a flat list of x y, left out for w
         n: the net's name, c: p power, g ground, left out for signals
  parts: {reference: {net index: [pin, x, y, pin, x, y, ...]}}
  pads:  {reference: [pin, net index or -1, x, y, width, height, turn in degrees, side (0 top, 1 bottom, 2 through the board), ...]}
"""
import sys, os, json, math, re
import pcbnew

BOARD, PRE = sys.argv[1], sys.argv[2]
OUT = os.environ.get('OUTDIR', os.path.dirname(os.path.abspath(__file__)))
b = pcbnew.LoadBoard(BOARD)
X, Y = (lambda v: round(v / 1e4) - 10000), (lambda v: round(v / 1e4) - 5000)
side = lambda l: 0 if l == pcbnew.F_Cu else 1 if l == pcbnew.B_Cu else 2
box = b.GetBoardEdgesBoundingBox(); AREA = box.GetWidth() * box.GetHeight()
nets = {}
net = lambda c: nets.setdefault(c, dict(w=0, t=[], v=[], z=[]))

for t in b.GetTracks():
    c = t.GetNetCode()
    if c <= 0: continue
    n, k = net(c), t.GetClass()
    if k == 'PCB_VIA':
        n['v'] += [X(t.GetPosition().x), Y(t.GetPosition().y), round(t.GetWidth(pcbnew.F_Cu) / 1e4)]; continue
    p = [t.GetStart(), t.GetEnd()]
    if k == 'PCB_ARC':
        m, q = t.GetCenter(), max(2, math.ceil(abs(t.GetAngle().AsDegrees()) / 8)); a = t.GetAngle().AsRadians() / q
        dx, dy = p[0].x - m.x, p[0].y - m.y
        p = [p[0]] + [pcbnew.VECTOR2I(round(m.x + dx * math.cos(a * i) - dy * math.sin(a * i)), round(m.y + dx * math.sin(a * i) + dy * math.cos(a * i))) for i in range(1, q)] + [p[1]]
    for s, e in zip(p, p[1:]):
        n['t'] += [X(s.x), Y(s.y), X(e.x), Y(e.y), round(t.GetWidth() / 1e4), side(t.GetLayer())]

for z in b.Zones():
    c = z.GetNetCode()
    if c <= 0 or z.GetIsRuleArea(): continue
    n = net(c)
    for l in z.GetLayerSet().CuStack():
        f = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l))
        if f.Area() > 0.25 * AREA: n['w'] = 1
        f.Simplify(); ring = lambda o: [v for i in range(o.PointCount()) for v in (X(o.CPoint(i).x), Y(o.CPoint(i).y))]
        for i in range(f.OutlineCount()):
            n['z'].append([side(l), ring(f.Outline(i))] + [ring(f.Hole(i, h)) for h in range(f.HoleCount(i))])

parts, pads = {}, {}
POWER = re.compile(r'\+|VBAT_IN$|AUX_VBAT$|HTR_PWR$|IAC_12V$|OCV_12V$|USB_VBUS$|V5_|WB_VDDA$|VCAP\d$|BUCK_SW$')      # supplies; an output that switches a load is a signal
for f in b.GetFootprints():
    for p in f.Pads():
        c = p.GetNetCode()
        if c > 0 and p.IsOnCopperLayer(): parts.setdefault(f.GetReference(), {}).setdefault(c, []).extend([p.GetNumber(), X(p.GetPosition().x), Y(p.GetPosition().y)])
        if c > 0: net(c)
        if p.IsOnCopperLayer() and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
            z = p.GetSize(); top, low = p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu)
            pads.setdefault(f.GetReference(), []).append([p.GetNumber(), c, X(p.GetPosition().x), Y(p.GetPosition().y), round(z.x / 1e4), round(z.y / 1e4), round(p.GetOrientation().AsDegrees()) % 180, 2 if top and low else 1 if low else 0])

ix = {c: i for i, c in enumerate(nets)}
for c, n in nets.items():
    n['n'] = b.FindNet(c).GetNetname().split('/')[-1]
    if n['n'] in ('GND', 'HTR_GND'): n['c'] = 'g'
    elif POWER.match(n['n']): n['c'] = 'p'
for n in nets.values():
    if n['w']: n['z'] = []
    for k in ('w', 't', 'v', 'z'):
        if not n[k]: del n[k]
json.dump(dict(nets=list(nets.values()), parts={r: {ix[c]: v for c, v in d.items()} for r, d in parts.items()},
               pads={r: [x for q in v for x in (q[0], ix.get(q[1], -1), *q[2:])] for r, v in pads.items()}),
          open(f'{OUT}/{PRE}traces.json', 'w'), separators=(',', ':'))
print('nets', len(nets), 'whole-board', sorted(b.FindNet(c).GetNetname() for c, n in nets.items() if n.get('w')), 'pours', sum(len(n.get('z', [])) for n in nets.values()), 'kB', os.path.getsize(f'{OUT}/{PRE}traces.json') // 1000)
