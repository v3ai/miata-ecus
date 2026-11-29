"""restitch.py <in.kicad_pcb> <out.kicad_pcb> <stitch.txt> (KiCad 9): put back the ground stitching vias strip_rip.py
took out of a strip before it was routed afresh.

The motherboards' GND pours (top and bottom) are tied together by a grid of vias laid after routing (mb_route.py,
thermal_and_stitch, 4 mm pitch). Kept through a re-route, that grid is a field of obstacles on both layers, so
strip_rip.py removes the plain stitching vias in the strip (no track on them) and lists where they were; once the strip
is routed, this puts each back where it still fits, else at the nearest spot within NUDGE: as stitch_islands.py, the
via's copper lies inside both pours' fills by MARGIN (the fill edge already keeps other nets' copper at the zone
clearance), CLEAR from any pad's copper, HOLE_CLEAR from any hole, outside the env NOVIA file's rectangles. Zones are
filled before and after. Prints how many went back."""
import gc
import math
import os
import sys

import pcbnew
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

gc.disable()      # pcbnew's SWIG temporaries crash the cyclic collector under KiCad 9
mm, MM = pcbnew.ToMM, pcbnew.FromMM
VIA, DRILL, MARGIN, CLEAR, HOLE_CLEAR = 0.6, 0.3, 0.15, 0.6, 0.6
NUDGE = [(0.0, 0.0)] + [(r * math.cos(a * math.pi / 4), r * math.sin(a * math.pi / 4))
                        for r in (0.4, 0.8, 1.2) for a in range(8)]
NOVIA = (unary_union([box(*map(float, ln.split())) for ln in open(os.environ['NOVIA']) if ln.strip()])
         if os.environ.get('NOVIA') else None)


def fills(b, net, L):
    out = []
    for z in b.Zones():
        if z.GetNetname() != net or not z.IsOnLayer(L):
            continue
        ps = z.GetFilledPolysList(L)
        for k in range(ps.OutlineCount()):
            o = ps.Outline(k)
            poly = Polygon([(mm(o.CPoint(i).x), mm(o.CPoint(i).y)) for i in range(o.PointCount())],
                           [[(mm(h.CPoint(i).x), mm(h.CPoint(i).y)) for i in range(h.PointCount())]
                            for h in (ps.Hole(k, j) for j in range(ps.HoleCount(k)))])
            out.append(poly.buffer(0))
    return unary_union(out)


def main(src, dst, listing, net='GND'):
    b = pcbnew.LoadBoard(src)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    room = fills(b, net, pcbnew.F_Cu).buffer(-(VIA / 2 + MARGIN)).intersection(
        fills(b, net, pcbnew.B_Cu).buffer(-(VIA / 2 + MARGIN)))
    pads, holes = [], []
    for f in b.GetFootprints():
        for p in f.Pads():
            ol = p.GetEffectivePolygon().Outline(0)
            pads.append(Polygon([(mm(ol.CPoint(i).x), mm(ol.CPoint(i).y)) for i in range(ol.PointCount())]))
            if p.GetDrillSize().x > 0:
                holes.append(Point(mm(p.GetPosition().x), mm(p.GetPosition().y)).buffer(mm(p.GetDrillSize().x) / 2))
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            q = t.GetPosition()
            holes.append(Point(mm(q.x), mm(q.y)).buffer(mm(t.GetDrillValue()) / 2))
    ko = unary_union(pads).buffer(CLEAR + VIA / 2).union(unary_union(holes).buffer(HOLE_CLEAR + DRILL / 2))
    if NOVIA is not None:
        ko = ko.union(NOVIA)
    ok = room.difference(ko)
    nc = b.FindNet(net)
    pts = [tuple(map(float, ln.split())) for ln in open(listing) if ln.strip()]
    back = moved = 0
    for x, y in pts:
        for dx, dy in NUDGE:
            p = Point(x + dx, y + dy)
            if ok.contains(p):
                v = pcbnew.PCB_VIA(b)
                v.SetPosition(pcbnew.VECTOR2I(MM(p.x), MM(p.y)))
                v.SetWidth(MM(VIA))
                v.SetDrill(MM(DRILL))
                v.SetNet(nc)
                b.Add(v)
                ok = ok.difference(Point(p.x, p.y).buffer(DRILL / 2 + HOLE_CLEAR + DRILL / 2))
                back += 1
                moved += (dx, dy) != (0.0, 0.0)
                break
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(dst)
    print(f'restitch: {back} of {len(pts)} stitching vias back ({moved} nudged), {len(pts) - back} with no room',
          flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:4])
