"""mb_spokes.py <in.kicad_pcb> <drc.json of that board (kicad-cli)> <out.kicad_pcb>

A ground pad that KiCad's design-rule check finds with too few thermal spokes (starved_thermal: another net's track runs
where the spoke would be) gets a short ground track from the pad into the pour, in the direction with most room that is not
the spoke it already has. The track counts as a spoke: it carries the same current and lets the pad solder as before.
A chip's
pin with no room for one (U4 pin 2, between its neighbours) joins the pour solidly instead; on a two-pad part that could
lift one end in the oven, so there the build stops. KiCad 7's python (pcbnew).
"""
import json
import math
import re
import sys

import pcbnew

WIDTH, CLEAR = 0.3, 0.2                # mm
mm = pcbnew.FromMM


def seg(a, b):
    return pcbnew.SHAPE_SEGMENT(a, b, mm(WIDTH))


def main(src, drc, dst):
    b = pcbnew.LoadBoard(src)
    d = json.load(open(drc))
    want = set()
    for v in d['violations']:
        if v['type'] == 'starved_thermal':
            for i in v['items']:
                m = re.match(r'(?:PTH p|P)ad (\S+) \[.*\] of (\S+)', i['description'])
                if m:
                    want.add((m.group(2), m.group(1), i['pos']['x'], i['pos']['y']))
    others = [(t, t.GetLayer()) for t in b.GetTracks()]
    pads = [p for f in b.GetFootprints() for p in f.Pads()]
    for ref, num, x, y in sorted(want):
        # a footprint can have several pads of one number (the four shell pegs of J4 are all S1): the one the report is about
        pad = min((p for p in pads if p.GetParentFootprint().GetReference() == ref and p.GetNumber() == num),
                  key=lambda p: (p.GetPosition() - pcbnew.VECTOR2I(mm(x), mm(y))).EuclideanNorm())
        c, layer = pad.GetPosition(), pcbnew.F_Cu
        pours = [z for z in b.Zones() if z.GetNetCode() == pad.GetNetCode() and z.IsOnLayer(layer)]
        at = lambda a, r: pcbnew.VECTOR2I(int(c.x + mm(r) * math.cos(math.radians(a))),     # noqa: E731
                                          int(c.y - mm(r) * math.sin(math.radians(a))))
        poured = lambda q: any(z.HitTestFilledArea(layer, q, 0) for z in pours)             # noqa: E731
        has = []                                                # directions of the copper that joins the pad already
        for a in range(0, 360, 5):
            r = next(k / 100 for k in range(20, 400) if not pad.HitTest(at(a, k / 100)))
            if poured(at(a, r + 0.08)):
                has.append(a)
        best = None
        for a in range(0, 360, 15):
            if any(abs((a - h + 180) % 360 - 180) < 15 for h in has):
                continue
            for n in range(8, 31):
                r = n / 10
                e = at(a, r)
                if pad.HitTest(e) or not (poured(e) and poured(at(a, r - 0.2))):
                    continue
                s, room = seg(c, e), 9e9
                for t, la in others:
                    if t.GetNetCode() != pad.GetNetCode() and (t.GetClass() == 'PCB_VIA' or la == layer):
                        gap = pcbnew.SEG(t.GetStart(), t.GetEnd()).Distance(pcbnew.SEG(c, e))
                        room = min(room, (gap - t.GetWidth() / 2) / 1e6 - WIDTH / 2)
                for p in pads:
                    if p.GetNetCode() != pad.GetNetCode() and p.IsOnLayer(layer) and (p.GetPosition() - c).EuclideanNorm() < mm(8):
                        if p.GetEffectiveShape(layer).Collide(s, mm(CLEAR)):
                            room = -1
                if room >= CLEAR - 1e-6:
                    best = max(best or (-1,), (round(min(room, 0.5), 2), -r, a, e.x, e.y))
                break
        if not best:
            assert sum(1 for p in pads if p.GetParentFootprint().GetReference() == ref) > 2, f'{ref}.{num}: no room for a spoke'
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
            print(f'{ref}.{num}: joins the pour solidly')
            continue
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(c)
        t.SetEnd(pcbnew.VECTOR2I(best[3], best[4]))
        t.SetWidth(mm(WIDTH))
        t.SetLayer(layer)
        t.SetNet(pad.GetNet())
        b.Add(t)
        print(f'{ref}.{num}: ground track {-best[1]:.1f} mm long at {best[2]} degrees (it has {has}), {best[0]:.2f} mm or more to other nets')
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(dst)
    print(f'mb_spokes: {len(want)} ground pads')


if __name__ == '__main__':
    main(*sys.argv[1:4])
