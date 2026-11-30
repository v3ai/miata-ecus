"""thermal_spokes.py <in.kicad_pcb> <out.kicad_pcb> [REF.PAD ...] (KiCad 9): give ground pads that KiCad's DRC calls
starved (fewer thermal spokes into the pour than the zone asks for) a short track of their own into the pour.

A pour reaches a pad through its thermal spokes; a track of another net passing close to the pad cuts some of them,
and KiCad reports the pad as a starved thermal (still joined, but by one spoke: a weak joint for current and solder
heat). Without a list, the pads are taken from KiCad's DRC report. For each pad, on each copper layer it is starved on,
this lists straight tracks from the pad's centre, SPOKE_W wide, that keep CL from every other net's copper on that
layer (pads, tracks, vias, other pours' outlines; other nets' holes HOLE_CL), best first:
  - in one of 24 directions (or straight at the main pour's nearest point), to a point REACHES beyond the pad's edge
    at least INSIDE within the net's filled pour, in a piece of fill larger than MIN_AREA (not an island), shortest
    first, then
  - to the centre of another of the net's pads or vias on that layer, within NEAR, nearest first.
Each pad gets its first; the zones are refilled and KiCad's DRC run, and a pad still starved gets its next one instead,
for up to ROUNDS rounds (whether a neighbour helps depends on its own pocket of fill: DRC is the judge). A track that
never helped comes out. A pad number used more than once (a USB-C's shield) is resolved to the pad nearest where DRC
reported it. Prints what each pad got and what is still starved."""
import gc
import json
import math
import os
import subprocess
import sys
import tempfile

import pcbnew
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, unary_union

gc.disable()      # pcbnew's SWIG temporaries crash the cyclic collector under KiCad 9
mm, MM = pcbnew.ToMM, pcbnew.FromMM
SPOKE_W, CL, HOLE_CL, INSIDE, MIN_AREA = 0.3, 0.22, 0.25, 0.2, 20.0
REACHES = (0.5, 0.8, 1.1, 1.5, 2.0)
NEAR, ROUNDS = 4.0, 4
DEAD = []          # removed tracks stay referenced: freeing them under KiCad 9 crashes
NET = 'GND'


def drc_starved(path):
    with tempfile.TemporaryDirectory() as td:
        rep = os.path.join(td, 'drc.json')
        subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '-o', rep, path], capture_output=True)
        d = json.load(open(rep))
    out = set()
    for v in d['violations']:
        if v['type'] != 'starved_thermal':
            continue
        layer = 'B.Cu' if '(layer B.Cu' in v['description'] else 'F.Cu'
        for it in v['items']:
            desc = it['description']
            if desc.startswith(('Pad ', 'PTH pad ')) and f'[{NET}]' in desc:
                words = desc.split()
                num = words[1] if words[0] == 'Pad' else words[2]
                ref = words[words.index('of') + 1]
                out.add((ref, num, layer, round(it['pos']['x'], 3), round(it['pos']['y'], 3)))
    return out


def poly(o):
    return Polygon([(mm(o.CPoint(i).x), mm(o.CPoint(i).y)) for i in range(o.PointCount())])


def fills(b, layer):
    """the net's filled pour on a layer, as polygons (holes kept)"""
    out = []
    for z in b.Zones():
        if z.GetNetname() != NET or not z.IsOnLayer(layer):
            continue
        ps = z.GetFilledPolysList(layer)
        for k in range(ps.OutlineCount()):
            p = Polygon(poly(ps.Outline(k)).exterior.coords,
                        [poly(ps.Hole(k, j)).exterior.coords for j in range(ps.HoleCount(k))]).buffer(0)
            out.append(p)
    return out


def obstacles(b, layer, skip_pad):
    obs, holes = [], []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetDrillSize().x > 0 and p.GetNetname() != NET:
                holes.append(Point(mm(p.GetPosition().x), mm(p.GetPosition().y)).buffer(mm(p.GetDrillSize().x) / 2))
            if p.GetNetname() == NET or not p.IsOnLayer(layer):
                continue
            obs.append(poly(p.GetEffectivePolygon().Outline(0)))
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            q = t.GetPosition()
            if t.GetNetname() != NET:
                holes.append(Point(mm(q.x), mm(q.y)).buffer(mm(t.GetDrillValue()) / 2))
                obs.append(Point(mm(q.x), mm(q.y)).buffer(mm(t.GetWidth()) / 2))
        elif t.GetLayer() == layer and t.GetNetname() != NET:
            s, e = t.GetStart(), t.GetEnd()
            obs.append(LineString([(mm(s.x), mm(s.y)), (mm(e.x), mm(e.y))]).buffer(mm(t.GetWidth()) / 2))
    for z in b.Zones():
        if z.GetNetname() != NET and z.IsOnLayer(layer) and not z.GetIsRuleArea():
            obs.append(poly(z.Outline().Outline(0)))
    return unary_union(obs), unary_union(holes)


def find_pad(b, ref, num, px, py):
    fp = b.FindFootprintByReference(ref)
    cands = [p for p in fp.Pads() if p.GetNumber() == num]
    return cands[0] if px is None else min(cands, key=lambda p: (mm(p.GetPosition().x) - px) ** 2
                                                               + (mm(p.GetPosition().y) - py) ** 2)


def candidates(b, pad, layer):
    """the pad's possible tracks, best first: [(length, end (x, y), what it reaches)]"""
    c = pad.GetPosition()
    cx, cy = mm(c.x), mm(c.y)
    shape = poly(pad.GetEffectivePolygon().Outline(0))
    obs, holes = obstacles(b, layer, pad)
    allf = fills(b, layer)
    body = [f for f in allf if f.area > MIN_AREA]
    main_fill = max(allf, key=lambda f: f.area)

    def free(end):
        band = LineString([(cx, cy), end]).buffer(SPOKE_W / 2)
        return band.distance(obs) >= CL and band.difference(shape).distance(holes) >= HOLE_CL

    pour = []
    npt = nearest_points(Point(cx, cy), main_fill)[1]
    for a in [k * math.pi / 12 for k in range(24)] + [math.atan2(npt.y - cy, npt.x - cx)]:
        ux, uy = math.cos(a), math.sin(a)
        far = LineString([(cx, cy), (cx + ux * 10, cy + uy * 10)]).intersection(shape)   # the pad's reach this way
        edge = far.length if not far.is_empty else 0.0
        for r in REACHES:
            end = (cx + ux * (edge + r), cy + uy * (edge + r))
            if not free(end):
                break                          # longer ones only get closer
            if any(f.buffer(-INSIDE).contains(Point(end)) for f in body):
                pour.append((edge + r, end, f'the pour at ({end[0]:.2f}, {end[1]:.2f})'))
                break
    mates = [(q.GetPosition(), f'{q.GetParentFootprint().GetReference()}.{q.GetNumber()}')
             for f in b.GetFootprints() for q in f.Pads()
             if q.GetNetname() == NET and q.IsOnLayer(layer) and q.m_Uuid.AsString() != pad.m_Uuid.AsString()]
    mates += [(t.GetPosition(), 'a via') for t in b.GetTracks()
              if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == NET]
    near = []
    for q, name in mates:
        end = (mm(q.x), mm(q.y))
        L = math.hypot(end[0] - cx, end[1] - cy)
        if NEAR >= L >= 0.05 and not shape.contains(Point(end)) and free(end):
            near.append((L, end, name))
    return sorted(pour) + sorted(near)


def add_track(b, pad, layer, end):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(pad.GetPosition())
    t.SetEnd(pcbnew.VECTOR2I(MM(end[0]), MM(end[1])))
    t.SetWidth(MM(SPOKE_W))
    t.SetLayer(layer)
    t.SetNet(pad.GetNet())
    b.Add(t)
    return t


def main(src, dst, pads):
    """KiCad's DRC decides: each starved pad gets its best candidate; after a refill and DRC, a pad still starved
    has its track swapped for its next candidate, for ROUNDS rounds"""
    b = pcbnew.LoadBoard(src)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    todo = sorted(drc_starved(src)) if not pads else [(*p.split('.'), l, None, None) for p in pads
                                                       for l in ('F.Cu', 'B.Cu')]
    state = {}                                 # (ref, num, layer) -> [pad, candidates, index, track]
    shared = {}                                # stacked pads (a USB-C's A12 / B1) share one track
    for ref, num, lname, px, py in todo:
        layer = b.GetLayerID(lname)
        pad = find_pad(b, ref, num, px, py)
        if not pad.IsOnLayer(layer):
            continue
        key = (lname, pad.GetPosition().x, pad.GetPosition().y)
        if key in shared:
            print(f'{ref}.{num} ({lname}): shares {shared[key]}\'s track', flush=True)
            continue
        shared[key] = f'{ref}.{num}'
        state[(ref, num, lname)] = [pad, candidates(b, pad, layer), -1, None]
    left = set()
    for rnd in range(ROUNDS):
        moved = 0
        for k, st in state.items():
            if rnd and k not in left:
                continue
            pad, cand, i, t = st
            if t is not None:
                b.Remove(t)
                DEAD.append(t)
            st[3] = None
            if i + 1 < len(cand):
                st[2] = i + 1
                st[3] = add_track(b, pad, b.GetLayerID(k[2]), cand[i + 1][1])
                moved += 1
        if not moved:
            break
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        b.Save(dst)
        left = {(r, n, l) for r, n, l, _, _ in drc_starved(dst)}
        if not left & state.keys():
            break
    for k, st in state.items():                # a track that did not help comes out again
        if k in left and st[3] is not None:
            b.Remove(st[3])
            DEAD.append(st[3])
            st[3] = None
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(dst)
    left = drc_starved(dst)
    for (ref, num, lname), (pad, cand, i, t) in state.items():
        k = (ref, num, lname)
        if t is not None:
            print(f'{ref}.{num} ({lname}): a {SPOKE_W} mm track of {cand[i][0]:.2f} mm to {cand[i][2]}', flush=True)
        else:
            print(f'{ref}.{num} ({lname}): no track helped ({len(cand)} tried), still starved', flush=True)
    n = sum(st[3] is not None for st in state.values())
    print(f'thermal_spokes: {n} tracks added; still starved: '
          + (', '.join(f'{r}.{n} ({l})' for r, n, l, _, _ in sorted(left)) or 'none'), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
