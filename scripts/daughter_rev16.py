"""daughter_rev16.py cut <daughterboard.kicad_pcb (KiCad 7), rev 0.15> <out.kicad_pcb>
daughter_rev16.py finish <routed.kicad_pcb> <rev 0.15 board> <out.kicad_pcb>

Change order to daughterboard rev 0.16 (scripts/daughter_rev16.sh runs it all):
  - D35, the supply diodes of the crank and cam pull-ups, hangs on the board's own +5V where it hung on the harness sensor
    5 V (V5_EXT): a short on a sensor's 5 V wire no longer stops the engine. Its old feed (the end of an In2 track, a via and
    the track to the pad) comes off; the one open connection is left for finish_route.py;
  - J102, the wideband controller's SWD pads under the module, is covered with solder mask (the pads stay connected).
`finish` fills the planes again and checks that no other net's copper changed. KiCad 7's python."""
import sys

import pcbnew

mm = pcbnew.FromMM
OLD = 'V5_EXT', '+5V'
# the end of V5_EXT that only served D35: from the crossing at x 129.75 on In2 to the via, and from the via to the pad
IN2 = (139.25, 121.5), (129.25, 121.5)
CROSS = (129.75, 121.5)
KEEP = []


def key(t):
    return (t.GetNetname(), t.GetClass(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetWidth())


def cut(src, dst):
    b = pcbnew.LoadBoard(src)
    p5 = b.FindNet('+5V')
    pad = [p for p in b.FindFootprintByReference('D35').Pads() if p.GetNumber() == '3'][0]
    assert pad.GetNetname() == 'V5_EXT'
    pad.SetNet(p5)
    n = 0
    for t in list(b.GetTracks()):
        if t.GetNetname() != 'V5_EXT':
            continue
        ends = {(round(p.x / 1e6, 2), round(p.y / 1e6, 2)) for p in (t.GetStart(), t.GetEnd())}
        if ends == set(IN2):                                         # shorten to the crossing
            t.SetStart(pcbnew.VECTOR2I(mm(CROSS[0]), mm(CROSS[1])))
            t.SetEnd(pcbnew.VECTOR2I(mm(IN2[1][0]), mm(IN2[1][1])))
            n += 1
        elif all(x > 139 and y > 118 for x, y in ends):              # the via and the tracks beside D35
            b.Remove(t)
            KEEP.append(t)
            n += 1
    assert n == 6, n
    j = b.FindFootprintByReference('J102')
    k = 0
    for p in j.Pads():
        if p.GetNumber():
            s = p.GetLayerSet()
            s.RemoveLayer(pcbnew.B_Mask)
            p.SetLayerSet(s)
            k += 1
    assert k == 6
    b.Save(dst)
    print(f'{n} pieces of V5_EXT off D35; {k} pads of J102 under solder mask')


def finish(src, old, dst):
    b, o = pcbnew.LoadBoard(src), pcbnew.LoadBoard(old)
    new, was = {key(t) for t in b.GetTracks()}, {key(t) for t in o.GetTracks()}
    assert {k[0] for k in new ^ was} <= {'V5_EXT', '+5V'}, {k[0] for k in new ^ was}
    assert not {k for k in was - new if k[0] == '+5V'}
    for k in sorted(new - was):
        print('new', k[0], k[1], b.GetLayerName(k[2]), *(round(v / 1e6, 3) for v in k[3:]))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(dst)


if __name__ == '__main__':
    {'cut': cut, 'finish': finish}[sys.argv[1]](*sys.argv[2:])
