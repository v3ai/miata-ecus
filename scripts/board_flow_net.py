"""The copper of a board as a network of resistors, for the current view of the electrics page (viewer/board_flow.js).

usage: board_flow_net.py <board.kicad_pcb> <prefix>      writes <prefix>flow.json into viewer/ (or OUTDIR)
Every track piece and via is a resistor; a pour or a whole copper layer is cut into square cells, each joined to its neighbours
by a resistor as wide as the copper between them. Lengths are 1/100 mm from the board file's (100, 50) corner, as in traces.json.
Layers: 0 top, 1 and 2 inside, 3 bottom.
  t:     copper thickness of the four layers, 1/1000 mm; h: height of each layer below the top one, 1/100 mm
  nets:  [name, first node, number of nodes, 1 if the net has a pour over much of the board]
  node:  x, y, layer, ... of the nodes that are not cells; a net's nodes follow each other, its cells come after them
  track: node, node, width ...     via: node, node, drill ...     tap: node, cell or node, milliohm x 100 ... (pad or via to a pour)
  grid:  [net, layer, x of the first cell's middle, y, pitch, cells per row, cells, right, down]: one character per cell, '.' none;
         right and down: width of the copper to the next cell, 0-9a-z for 0 to 35/35 of the pitch
  pads:  {reference: [pin, net, node, ...]}
"""
import sys, os, json, math
import pcbnew
from shapely.geometry import Polygon, Point, LineString, box
from shapely.prepared import prep
from shapely.strtree import STRtree

BOARD, PRE = sys.argv[1], sys.argv[2]
OUT = os.environ.get('OUTDIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'viewer'))
b = pcbnew.LoadBoard(BOARD)
X, Y = (lambda v: round(v / 1e4) - 10000), (lambda v: round(v / 1e4) - 5000)
CU = list(b.GetEnabledLayers().CuStack()); LAY = {l: i for i, l in enumerate(CU)}; assert len(CU) == 4
THICK = [35, 15.25, 15.25, 35]; DEPTH = [0, 24, 132, 154]       # the board file's stack-up: 0.035, 0.21, 0.01525, 1.0595, 0.01525, 0.21, 0.035 mm
RHO = 1.72e-5                                                    # copper, ohm mm


def ring(o): return [(X(o.CPoint(i).x), Y(o.CPoint(i).y)) for i in range(o.PointCount())]


def polys(s):
    for i in range(s.OutlineCount()):
        r = ring(s.Outline(i))
        if len(r) < 3: continue
        p = Polygon(r, [h for h in (ring(s.Hole(i, k)) for k in range(s.HoleCount(i))) if len(h) > 2])
        yield p if p.is_valid else p.buffer(0)


nets = {}
def net(c): return nets.setdefault(c, dict(tracks=[], vias=[], pads=[], pours=[]))
for t in b.GetTracks():
    c = t.GetNetCode()
    if c <= 0: continue
    if t.GetClass() == 'PCB_VIA': net(c)['vias'].append((X(t.GetPosition().x), Y(t.GetPosition().y), round(t.GetWidth(pcbnew.F_Cu) / 1e4), round(t.GetDrillValue() / 1e4))); continue
    assert t.GetClass() == 'PCB_TRACK'
    net(c)['tracks'].append((X(t.GetStart().x), Y(t.GetStart().y), X(t.GetEnd().x), Y(t.GetEnd().y), round(t.GetWidth() / 1e4), LAY[t.GetLayer()]))
for f in b.GetFootprints():
    for p in f.Pads():
        c = p.GetNetCode()
        if c <= 0 or not p.IsOnCopperLayer(): continue
        shape = {}
        for i, l in enumerate(CU):
            if p.IsOnLayer(l):
                s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, l, 0, 5000, pcbnew.ERROR_INSIDE); shape[i] = max(polys(s), key=lambda q: q.area)
        net(c)['pads'].append((f.GetReference(), p.GetNumber(), X(p.GetPosition().x), Y(p.GetPosition().y), shape, round(max(p.GetDrillSize().x, 0) / 1e4)))
for z in b.Zones():
    c = z.GetNetCode()
    if c <= 0 or z.GetIsRuleArea(): continue
    for l in z.GetLayerSet().CuStack():
        for q in polys(pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l))): net(c)['pours'].append((LAY[l], q))

box_ = b.GetBoardEdgesBoundingBox(); AREA = box_.GetWidth() * box_.GetHeight() / 1e8
D36 = '0123456789abcdefghijklmnopqrstuvwxyz'
out = dict(t=THICK, h=DEPTH, nets=[], node=[], track=[], via=[], tap=[], grid=[], pads={})
total = 0; report = []
for c in sorted(nets, key=lambda c: b.FindNet(c).GetNetname()):
    N = nets[c]; name = b.FindNet(c).GetNetname().split('/')[-1]; first = total; ni = len(out['nets'])
    xyl, edges, at = [], [], {}
    def node(x, y, l, tol=1):
        for dx in range(-tol, tol + 1):
            for dy in range(-tol, tol + 1):
                if (x + dx, y + dy, l) in at: return at[x + dx, y + dy, l]
        at[x, y, l] = len(xyl); xyl.append((x, y, l)); return len(xyl) - 1
    # pads and vias first: their middles are nodes on every layer they reach
    pads = []
    for ref, no, x, y, shape, drill in N['pads']:
        k = {l: len(xyl) + i for i, l in enumerate(shape)}; xyl += [(x, y, l) for l in shape]; ls = sorted(shape)
        for a, d in zip(ls, ls[1:]): edges.append(('via', k[a], k[d], max(drill, 30)))
        for ref2, no2, k2, shape2 in pads:                      # a pad made of several pieces that overlap
            for l in ls:
                if l in shape2 and ref2 == ref and shape[l].distance(shape2[l]) < .5: edges.append(('tap', k[l], k2[l], 2))
        pads.append((ref, no, k, shape)); out['pads'].setdefault(ref, []).extend([no, ni, first + k[ls[0]]])
    vias = []
    for x, y, w, d in N['vias']: vias.append((x, y, w, d, {l: node(x, y, l, 0) for l in range(4)}))
    for *_, d, k in vias:
        for l in range(3): edges.append(('via', k[l], k[l + 1], d))
    # tracks, cut where another track, a via or a pad's middle lies on them
    ends = {l: [] for l in range(4)}
    for x0, y0, x1, y1, w, l in N['tracks']: ends[l] += [(x0, y0), (x1, y1)]
    for x, y, *_ in vias:
        for l in range(4): ends[l].append((x, y))
    for l in range(4):                                          # two tracks that cross without an end there
        lines = [LineString([(a, b_), (c_, d)]) for a, b_, c_, d, w, m in N['tracks'] if m == l]
        if len(lines) > 1:
            for i, j in zip(*STRtree(lines).query(lines, predicate='crosses')):
                if i < j: q = lines[i].intersection(lines[j]); ends[l].append((round(q.x), round(q.y)))
    trees = {l: (STRtree([Point(p) for p in ends[l]]) if ends[l] else None) for l in range(4)}
    for x0, y0, x1, y1, w, l in N['tracks']:
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1: continue
        line = LineString([(x0, y0), (x1, y1)]); cut = {0: (x0, y0), L: (x1, y1)}
        for i in trees[l].query(line.buffer(w / 2)):
            p = ends[l][i]; u = ((p[0] - x0) * (x1 - x0) + (p[1] - y0) * (y1 - y0)) / L
            if 2 < u < L - 2 and abs((p[0] - x0) * (y1 - y0) - (p[1] - y0) * (x1 - x0)) / L <= w / 2: cut[u] = p
        for ref, no, k, shape in pads:
            if l in k:
                p = xyl[k[l]]; u = ((p[0] - x0) * (x1 - x0) + (p[1] - y0) * (y1 - y0)) / L
                if not 2 < u < L - 2: continue
                if abs((p[0] - x0) * (y1 - y0) - (p[1] - y0) * (x1 - x0)) / L <= w / 2: cut[u] = p
                elif shape[l].intersects(line): cut[u] = (round(x0 + (x1 - x0) * u / L), round(y0 + (y1 - y0) * u / L))      # crosses the pad beside its middle
        q = [node(*cut[u], l) for u in sorted(cut)]
        for a, d in zip(q, q[1:]):
            if a != d: edges.append(('track', a, d, w))
    touched = sorted({(i, l) for i, (x, y, l) in enumerate(xyl)})
    # a track that ends on a pad, away from its middle
    npad = sum(len(p[2]) for p in pads); wid = {}
    for k, a, d, w in edges:
        if k == 'track':
            for i in (a, d): wid[i] = max(wid.get(i, 0), w)
    for i, l in touched:
        if i < npad: continue
        x, y, _ = xyl[i]
        for ref, no, k, shape in pads:
            if l in shape and (abs(x - xyl[k[l]][0]) + abs(y - xyl[k[l]][1]) < 1500) and shape[l].distance(Point(x, y)) <= wid.get(i, 0) / 2 * .8:
                if (x, y) != xyl[k[l]][:2]: edges.append(('track', i, k[l], max(wid.get(i, 0), 20)))
                else: edges.append(('tap', i, k[l], 1))
    # a track end within a via's ring but not on its middle
    for i, l in touched:
        if i < npad: continue
        x, y, _ = xyl[i]
        for vx, vy, w, d, k in vias:
            if k[l] != i and math.hypot(x - vx, y - vy) < w / 2: edges.append(('tap', i, k[l], 5))
    # pours: cells
    n0 = len(xyl); cells = n0; big = 0
    for l, q in N['pours']:
        if q.area > .15 * AREA: big = 1
        inner = [i for i, m in touched if m == l and q.distance(Point(xyl[i][:2])) <= 1 + (wid.get(i, 0) / 2 if i >= npad else 0)]
        inner += [k[l] for ref, no, k, shape in pads if l in shape and k[l] not in inner and shape[l].distance(q) <= 1]
        if not inner: continue                                  # an island nothing is joined to
        x0, y0, x1, y1 = q.bounds; p = 330 if q.area > 5e6 else max(150, min(300, round(min(x1 - x0, y1 - y0) / 2))) if name in ('GND', '+3V3') else max(60, min(300, round(min(x1 - x0, y1 - y0) / 4)))
        nx, ny = max(1, math.ceil((x1 - x0) / p)), max(1, math.ceil((y1 - y0) / p)); ox, oy = x0 + ((x1 - x0) - nx * p) / 2, y0 + ((y1 - y0) - ny * p) / 2
        pq = prep(q); frac = {}
        for j in range(ny):
            for i in range(nx):
                r = box(ox + i * p, oy + j * p, ox + i * p + p, oy + j * p + p)
                if pq.intersects(r):
                    a = 1 if pq.contains(r) else q.intersection(r).area / p / p
                    if a > .04: frac[i, j] = a
        if not frac: frac[0, 0] = 1
        def bridge(i, j, di, dj):
            m = LineString([(ox + (i + 1) * p, oy + j * p), (ox + (i + 1) * p, oy + (j + 1) * p)]) if di else LineString([(ox + i * p, oy + (j + 1) * p), (ox + (i + 1) * p, oy + (j + 1) * p)])
            return q.intersection(m).length / p
        id_ = {ij: cells + n for n, ij in enumerate(sorted(frac, key=lambda t: (t[1], t[0])))}
        right, down, link = {}, {}, []
        for (i, j) in id_:
            for d, (di, dj) in ((right, (1, 0)), (down, (0, 1))):
                if (i + di, j + dj) in id_:
                    v = round(35 * bridge(i, j, di, dj))
                    if v: d[i, j] = v; link.append((id_[i, j], id_[i + di, j + dj]))
        # necks thinner than the cells can show: join the pieces where they come closest
        up = {i: i for i in id_.values()}
        def root(i):
            while up[i] != i: up[i] = up[up[i]]; i = up[i]
            return i
        for a, d in link: up[root(a)] = root(d)
        pos = {id_[ij]: (ox + (ij[0] + .5) * p, oy + (ij[1] + .5) * p) for ij in id_}
        while len({root(i) for i in up}) > 1:
            g = {}
            for i in up: g.setdefault(root(i), []).append(i)
            small = min(g.values(), key=len); rest = [i for i in up if root(i) != root(small[0])]
            a, d = min(((a, d) for a in small for d in rest), key=lambda t: math.dist(pos[t[0]], pos[t[1]])); edges.append(('tap', a, d, round(100 * 1000 * RHO / (THICK[l] / 1000) * 4))); up[root(a)] = root(d)
        row = lambda d, no: ''.join(no if (i, j) not in d else D36[d[i, j]] if d is not frac else '#' for j in range(ny) for i in range(nx))
        out['grid'].append([ni, l, round(ox + p / 2), round(oy + p / 2), p, nx, row(frac, '.'), row(right, '0'), row(down, '0')])
        for i in inner:
            x, y, _ = xyl[i]; near = min(pos, key=lambda n: math.dist(pos[n], (x, y)))
            edges.append(('tap', i, near, round(100 * 1000 * RHO / (THICK[l] / 1000) / 6.28 * math.log(max(3, p / 2 / max(15, wid.get(i, 30) / 2))))))
        cells += len(id_)
    # connected?
    up = list(range(cells))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    base = n0
    for g in [g for g in out['grid'] if g[0] == ni]:
        m, nx = g[6], g[5]; idx = {}
        for k, ch in enumerate(m):
            if ch == '#': idx[k] = base + len(idx)
        for k in idx:
            if g[7][k] != '0': up[root(idx[k])] = root(idx[k + 1])
            if g[8][k] != '0': up[root(idx[k])] = root(idx[k + nx])
        base += len(idx)
    for _, a, d, _ in edges: up[root(a)] = root(d)
    home = {root(k[min(k)]) for _, _, k, _ in pads}; loose = sum(root(i) not in home for i in range(cells))
    if len(home) != 1: report.append(f'{name}: pads in {len(home)} pieces')
    if loose: report.append(f'{name}: {loose} loose nodes')
    for x, y, l in xyl: out['node'] += [x, y, l]
    for k, a, d, w in edges: out[k] += [first + a, first + d, w]
    out['nets'].append([name, first, cells, n0, big]); total += cells
json.dump(out, open(f'{OUT}/{PRE}flow.json', 'w'), separators=(',', ':'))
print('nets', len(out['nets']), 'nodes', total, 'tracks', len(out['track']) // 3, 'vias', len(out['via']) // 3, 'taps', len(out['tap']) // 3, 'cells', sum(g[6].count('#') for g in out['grid']), 'kB', os.path.getsize(f'{OUT}/{PRE}flow.json') // 1000)
print('\n'.join(report) or 'every net is one piece'); sys.exit(any('pads in' in r for r in report))
