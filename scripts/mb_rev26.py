"""mb_rev26.py <motherboard 1989-95 rev 0.25 .kicad_pcb (KiCad 7)> <out.kicad_pcb>

Change order to the 1989-95 motherboard rev 0.26: the harness header's holes at the size of the other boards', 1.3 mm with
1.8 mm pads (1.1 mm with 1.5 mm before; TE asks for 1.35 mm). The pins stay where they are. The tracks between them ran too
close to the bigger pads in 24 places, so every track and via comes off, for the router (scripts/mb_rev26.sh). KiCad 7's python."""
import os
import re
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mb_rev25 import KEEP, novia     # noqa: E402

FP = os.path.join(HERE, '..', 'mb', 'ecu_mb.pretty')
PAD, DRILL = 1.8, 1.3


def main(src, dst):
    b = pcbnew.LoadBoard(src)
    j = b.FindFootprintByReference('J1')
    lib = pcbnew.FootprintLoad(FP, 'TE_174917-6_48P')
    want = {p.GetNumber(): (pcbnew.ToMM(p.GetSize().x), pcbnew.ToMM(p.GetDrillSize().x)) for p in lib.Pads() if p.GetNumber()}
    assert set(want.values()) == {(PAD, DRILL)}, 'the library footprint has other sizes'
    n = 0
    for p in j.Pads():
        if p.GetNumber():
            p.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(PAD), pcbnew.FromMM(PAD)))
            p.SetDrillSize(pcbnew.VECTOR2I(pcbnew.FromMM(DRILL), pcbnew.FromMM(DRILL)))
            n += 1
    assert n == 48, n
    t = [d for d in b.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT) and d.GetText().startswith('Miata ECU motherboard')]
    assert len(t) == 1
    t[0].SetText(re.sub(r'rev \S+$', 'rev 0.26', t[0].GetText()))
    gone = list(b.GetTracks())
    for x in gone:
        b.Remove(x)
    KEEP.extend(gone)
    novia(b)
    b.Save(dst)
    print(f'{n} header pads: {PAD} mm with {DRILL} mm holes; {len(gone)} tracks and vias off')


if __name__ == '__main__':
    main(*sys.argv[1:3])
