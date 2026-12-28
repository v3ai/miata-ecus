"""mb_rev21_finish.py <routed.kicad_pcb> <out.kicad_pcb>

After the router (mb_rev21.sh): every via that carries real current gets a twin beside it, the NOVIA areas mb_rev21.py
drew are taken out, and the ground pours are filled. KiCad 7's python, so the file stays in KiCad 7's format.

Twins: the router changes layer through one 0.35 mm hole whatever the track's width. On 1989-95 one of them carried
the sensor heater and the add-on supply together, 3.4 A. TWIN's nets get a second via 0.85 mm or more away, joined on both
layers by tracks as wide as the ones that meet there (0.8 mm at least). VBAT_IN gets a third where one fits. They keep 0.2 mm from other nets' copper, the rules of mb_rev21.sh
for pads and holes, and stay out of the printed names; ground stitching vias in the way go. The build stops if a via of a
MUST net finds no room.
"""
import math
import sys

import pcbnew

TWIN = ('VBAT_IN', 'OUT_INJ1', 'OUT_INJ2', 'OUT_INJ3', 'OUT_INJ4')
MUST = ('VBAT_IN',)
CLEAR, PAD_GAP, HOLE_GAP, EDGE = 0.2, 0.1, 0.45, 0.4        # mm
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu)
CHECK = LAYERS                                          # layers looked at for other copper (merged_finish.py: all four)
KEEP = []                                               # removed items stay referenced, or pcbnew frees them twice


def mm(v):
    return pcbnew.FromMM(v)


def net(i):
    return i.GetNetname().split('/')[-1]


def drills(b):
    """(x, y, radius in mm, is a pad's) of every hole"""
    out = [(v.GetPosition().x / 1e6, v.GetPosition().y / 1e6, v.GetDrill() / 2e6, None, v) for v in b.GetTracks()
           if v.GetClass() == 'PCB_VIA']
    for f in b.GetFootprints():
        for p in f.Pads():
            d = p.GetDrillSize()
            if d.x:
                out.append((p.GetPosition().x / 1e6, p.GetPosition().y / 1e6, max(d.x, d.y) / 2e6, p, None))
    return out


def twin(b, v, areas, box, narrow=False):
    """adds the twin of via v where it fits best; returns what it did, or None"""
    p, name = v.GetPosition(), net(v)
    width = {}
    for t in b.GetTracks():
        if t.GetClass() != 'PCB_VIA' and t.GetNetCode() == v.GetNetCode() and p in (t.GetStart(), t.GetEnd()):
            width[t.GetLayer()] = max(width.get(t.GetLayer(), 0), t.GetWidth())
    if len(width) < 2:
        return 'one layer only'
    near = [t for t in b.GetTracks() if t is not v and t.GetNetCode() != v.GetNetCode()
            and t.GetBoundingBox().Intersects(pcbnew.BOX2I(p - pcbnew.VECTOR2I(mm(4), mm(4)), pcbnew.VECTOR2I(mm(8), mm(8))))]
    pads = [q for f in b.GetFootprints() for q in f.Pads() if (q.GetPosition() - p).EuclideanNorm() < mm(12)]
    holes = [h for h in drills(b) if math.hypot(h[0] - p.x / 1e6, h[1] - p.y / 1e6) < 5]
    best = None
    for step in range(0, 24):
        r = 0.85 + 0.1 * step
        for a in range(0, 360, 10):
            q = pcbnew.VECTOR2I(p.x + mm(r * math.cos(math.radians(a))), p.y + mm(r * math.sin(math.radians(a))))
            if not (box.GetLeft() + mm(EDGE) + v.GetWidth() // 2 < q.x < box.GetRight() - mm(EDGE) - v.GetWidth() // 2
                    and box.GetTop() + mm(EDGE) + v.GetWidth() // 2 < q.y < box.GetBottom() - mm(EDGE) - v.GetWidth() // 2):
                continue
            if any(z.Outline().Collide(q, v.GetWidth() // 2) for z in areas):
                continue
            n = pcbnew.PCB_VIA(b)
            n.SetPosition(q); n.SetWidth(v.GetWidth()); n.SetDrill(v.GetDrill()); n.SetNetCode(v.GetNetCode())
            links = []
            for l in LAYERS:
                t = pcbnew.PCB_TRACK(b)
                t.SetStart(p); t.SetEnd(q); t.SetWidth(min(width[l], mm(0.8 if narrow else 1.2))); t.SetLayer(l); t.SetNetCode(v.GetNetCode())
                links.append(t)
            drop = set()
            ok = all(not (w is not v and math.hypot(x - q.x / 1e6, y - q.y / 1e6) - rr - v.GetDrill() / 2e6 < HOLE_GAP
                          and not (w is not None and net(w) == 'GND')) for x, y, rr, pd, w in holes
                     if w is None or w.GetPosition() != p)
            if not ok:
                continue
            for x, y, rr, pd, w in holes:
                if w is not None and net(w) == 'GND' and math.hypot(x - q.x / 1e6, y - q.y / 1e6) - rr - v.GetDrill() / 2e6 < HOLE_GAP:
                    drop.add(near_index(near, w))
            for k, t in enumerate(near):
                for mine in [n] + links:
                    for l in CHECK:
                        if t.IsOnLayer(l) and mine.IsOnLayer(l) and t.GetEffectiveShape(l).Collide(mine.GetEffectiveShape(l), mm(CLEAR)):
                            if t.GetClass() == 'PCB_VIA' and net(t) == 'GND':
                                drop.add(k)
                            else:
                                ok = False
            for d in pads:
                for mine in [n] + links:
                    for l in LAYERS:
                        if not (d.IsOnLayer(l) and mine.IsOnLayer(l)):
                            continue
                        gap = CLEAR if d.GetNetCode() != v.GetNetCode() else (PAD_GAP if mine is n else None)
                        if gap is not None and d.GetEffectiveShape(l).Collide(mine.GetEffectiveShape(l), mm(gap)):
                            ok = False
            # ground tracks that end on a dropped via would be left hanging: only lone stitching vias may go
            for k in drop:
                g = near[k].GetPosition()
                if any(t.GetClass() != 'PCB_VIA' and t.GetNetCode() == near[k].GetNetCode() and g in (t.GetStart(), t.GetEnd())
                       for t in b.GetTracks()):
                    ok = False
            if ok and (best is None or (len(drop), step) < best[0]):
                best = ((len(drop), step), n, links, [near[k] for k in drop], r)
        if best and best[0][0] == 0:
            break
    if not best:
        return None
    _, n, links, gone, r = best
    for g in gone:
        b.Remove(g); KEEP.append(g)
    for i in [n] + links:
        b.Add(i)
    return f'{r:.2f} mm away' + (f', {len(gone)} stitching vias out' if gone else '')


def near_index(near, w):
    for k, t in enumerate(near):
        if t.GetPosition() == w.GetPosition() and t.GetClass() == 'PCB_VIA':
            return k
    raise AssertionError('via not among the neighbours')


if __name__ == '__main__':
    b = pcbnew.LoadBoard(sys.argv[1])
    areas = [z for z in b.Zones() if z.GetIsRuleArea() and z.GetZoneName() == 'NOVIA']
    assert areas, 'no NOVIA areas'
    box, done, missed = b.GetBoardEdgesBoundingBox(), 0, []
    third = 0
    for v in [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and net(t) in TWIN]:
        said = twin(b, v, areas, box) or twin(b, v, areas, box, narrow=True)
        at = f'{net(v)} ({v.GetPosition().x / 1e6:.1f}, {v.GetPosition().y / 1e6:.1f})'
        if said is None:
            assert net(v) not in MUST, f'no room for a twin of {at}'
            missed.append(at)
        elif said != 'one layer only':
            done += 1
            if net(v) in MUST:
                third += bool(twin(b, v, areas, box) or twin(b, v, areas, box, narrow=True))
    print(f'{done} current-carrying vias doubled, {third} of them tripled; no room for {missed or "none"}')
    for z in areas:
        b.Remove(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(sys.argv[2])
    print(f'{len(areas)} no-via areas taken out, {len(list(b.Zones()))} pours filled')
