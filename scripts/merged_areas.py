"""merged_areas.py <stamped.kicad_pcb> <out.kicad_pcb> <nets file to write> <year module>

Before the router (merged_build.sh): the board as the router shall see it, and its per-net file.
 - of the core only what a motherboard track can meet: its connection points J1 / J2 as pins to reach, its vias and inner
   tracks as copper of no net. Its parts and its own nets are finished, and drawn to tighter rules than the motherboard's;
 - no track of the motherboard's on the core's outer layers and no via inside the core: its tracks go round it or
   cross on In2 / In3 (rev 0.1 of 1996-97 goes round it with every one);
 - no track through the core's own pours on In2 / In3 (injector clamps, supply, outputs): each keeps its whole copper;
 - no via under a printed name (mb_rev25.py), as on the motherboards.
merged_finish.py puts the new tracks on the whole board.
"""
import os
import sys

import pcbnew

import core_stamp as CS
import merged_common as MC
from mb_rev25 import novia

mm = pcbnew.FromMM
CORE = (114.5, 95.4, 239.5, 164.6)              # up to the two rows of connection points
PORTS = ('J1', 'J2')
KEEP = []
SIGNAL = ('F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu')
# these carry current: outer copper only (1 oz; the inner layers are 0.5 oz)
OUTER = ('VBAT_IN', 'HTR_PWR', 'LSU_HTR_N', 'HTR_GND', 'OUT_INJ1', 'OUT_INJ2', 'OUT_INJ3', 'OUT_INJ4', 'OUT_BOOST', 'AUX_VBAT',
         'OUT_ALT', 'OUT_IACV', 'OUT_VVT')


def area(b, x0, y0, x1, y1, layers, tracks, vias):
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetZoneName('NOVIA')
    s = pcbnew.LSET()
    for l in layers:
        s.AddLayer(b.GetLayerID(l))
    z.SetLayerSet(s)
    z.SetDoNotAllowTracks(tracks)
    z.SetDoNotAllowVias(vias)
    for off in (z.SetDoNotAllowPads, z.SetDoNotAllowCopperPour, z.SetDoNotAllowFootprints):
        off(False)
    z.Outline().NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        z.Outline().Append(int(x), int(y))
    b.Add(z)


def main(src, dst, nets, module):
    b = pcbnew.LoadBoard(src)
    pours = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() not in ('GND', '+3V3')
             and b.GetLayerName(z.GetFirstLayer()) in ('In2.Cu', 'In3.Cu')]
    boxes = [(z.GetBoundingBox(), b.GetLayerName(z.GetFirstLayer())) for z in pours]
    assert boxes
    mine = set(CS.core())
    for f in list(b.GetFootprints()):
        if f.m_Uuid.AsString() in mine and f.GetReference() not in PORTS:
            b.Remove(f); KEEP.append(f)
    port = {(p.GetPosition().x, p.GetPosition().y) for f in b.GetFootprints() if f.GetReference() in PORTS for p in f.Pads()}
    y0, y1 = mm(CORE[1]), mm(CORE[3])
    for t in list(b.GetTracks()):
        if t.m_Uuid.AsString() not in mine:
            continue
        outer = t.GetClass() != 'PCB_VIA' and b.GetLayerName(t.GetLayer()) in ('F.Cu', 'B.Cu')
        ends = [(q.x, q.y) for q in (t.GetStart(), t.GetEnd())]
        # on the outer layers the rule area below covers all but the ends of tracks at the connection points
        if set(ends) & port or outer and all(y0 < y < y1 for _, y in ends):
            b.Remove(t); KEEP.append(t)
        else:
            t.SetNetCode(0)
    for z in list(b.Zones()):
        if z.m_Uuid.AsString() in mine:
            b.Remove(z); KEEP.append(z)
    n = novia(b)
    x0, y0, x1, y1 = map(mm, CORE)
    area(b, x0, y0, x1, y1, ('F.Cu', 'B.Cu'), True, True)
    for bb, l in boxes:
        g = mm(.3)
        area(b, bb.GetLeft() - g, bb.GetTop() - g, bb.GetRight() + g, bb.GetBottom() + g, (l,), True, False)
    b.Save(dst)
    here = os.path.dirname(os.path.abspath(__file__))
    lines = [l.rstrip('\n') for l in open(os.path.join(here, 'mb_rev24_nets.txt')) if not l.startswith('#')]
    lines.append('HTR_GND      width=1.0 protect priority')
    names = sorted({n for p in MC.parts(module)[1] for n in p['pads'].values() if n and n != 'GND'})
    for n1 in names:
        lines.append(f'*{n1} layers=' + '+'.join(('F.Cu', 'B.Cu') if n1 in OUTER else SIGNAL))
    open(nets, 'w').write('\n'.join(lines) + '\n')
    print(f'merged_areas: {n} printed names, {len(boxes)} inner pours, {len(names)} nets')


if __name__ == '__main__':
    main(*sys.argv[1:5])
