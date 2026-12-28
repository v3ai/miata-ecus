"""merged_finish.py <stamped.kicad_pcb> <routed.kicad_pcb> <out.kicad_pcb>

After the router: its tracks and vias go on the whole board (the router saw a reduced one, merged_areas.py), every via that
carries real current gets a twin (mb_rev21_finish.py), and the pours are
filled. Nothing of the core is touched. pcbnew 9.
"""
import os
import sys

import pcbnew

import core_stamp as CS
import mb_rev21_finish as F
from merged_areas import CORE, area, mm
from mb_rev25 import novia

F.CHECK = (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu)


def main(src, routed, dst):
    b, r = pcbnew.LoadBoard(src), pcbnew.LoadBoard(routed)
    core = set(CS.core())
    have = {t.m_Uuid.AsString() for t in b.GetTracks()}
    n = 0
    for t in r.GetTracks():
        if t.m_Uuid.AsString() in core | have:
            continue
        via = t.GetClass() == 'PCB_VIA'
        new = pcbnew.PCB_VIA(b) if via else pcbnew.PCB_TRACK(b)
        if via:
            new.SetPosition(t.GetPosition()); new.SetDrill(t.GetDrillValue())
        else:
            new.SetStart(t.GetStart()); new.SetEnd(t.GetEnd()); new.SetLayer(t.GetLayer())
        new.SetWidth(t.GetWidth())
        net = b.FindNet(t.GetNetname())
        assert net, t.GetNetname()
        new.SetNet(net)
        b.Add(new)
        n += 1
    novia(b)
    area(b, *map(mm, CORE), ('F.Cu', 'B.Cu'), True, True)
    areas = [z for z in b.Zones() if z.GetIsRuleArea() and z.GetZoneName() == 'NOVIA']
    box, done, third, missed = b.GetBoardEdgesBoundingBox(), 0, 0, []
    for v in [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and F.net(t) in F.TWIN and t.m_Uuid.AsString() not in core]:
        said = F.twin(b, v, areas, box) or F.twin(b, v, areas, box, narrow=True)
        if said is None:
            missed.append(f'{F.net(v)} ({v.GetPosition().x / 1e6:.1f}, {v.GetPosition().y / 1e6:.1f})')
        elif said != 'one layer only':
            done += 1
            if F.net(v) in F.MUST:
                third += bool(F.twin(b, v, areas, box) or F.twin(b, v, areas, box, narrow=True))
    for z in areas:
        b.Remove(z); F.KEEP.append(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(dst)
    print(f'merged_finish: {n} tracks and vias of the router\'s; {done} current-carrying vias doubled, {third} tripled; no room for {missed or "none"}')


if __name__ == '__main__':
    main(*sys.argv[1:4])
