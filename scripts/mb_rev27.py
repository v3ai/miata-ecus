"""mb_rev27.py <motherboard.kicad_pcb (rev 0.26 / 0.21 / 0.23 / 0.22, KiCad 7)> <out.kicad_pcb> <year module> <new revision>

First step of the change order to motherboards rev 0.27 (1989-95) / 0.22 (1996-97) / 0.24 (1999-2000) / 0.23 (2001-05),
scripts/mb_rev27.sh: the add-on header J5 as a JST PUD side-entry header on the bottom edge, between the wideband plug and
USB-C (mockup "edge" of mockups/2026-12_jst-pud, whose script places the parts and prints the pin names). Then every track
and via is taken off for the router, the title gets the new revision, and the printed names get their no-via areas
(mb_rev25.py). Every part must then stand where the design scripts say. Released files are not touched. KiCad 7's python.
"""
import importlib
import os
import re
import sys

import pcbnew

import mockup_pud
from mb_rev25 import novia
from mockup_8995 import KEEP, mm

OX, OY = 100.0, 50.0


def main(src, dst, modname, rev):
    mockup_pud.main('edge', src, dst)
    b = pcbnew.LoadBoard(dst)
    t = [d for d in b.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT) and d.GetText().startswith('Miata ECU motherboard')]
    assert len(t) == 1
    t[0].SetText(re.sub(r'rev \S+ MOCKUP J5 EDGE$', f'rev {rev}', t[0].GetText()))
    assert t[0].GetText().endswith(f'rev {rev}'), t[0].GetText()
    gone = list(b.GetTracks())
    for x in gone:
        b.Remove(x)
    KEEP.extend(gone)
    M = importlib.import_module(modname)
    parts, where = {p['ref']: p for p in M.build_parts()}, M.placement()
    low = b.GetBoardEdgesBoundingBox().GetBottom() - mm(.45)
    for f in b.GetFootprints():
        r = f.GetReference()
        x, y, a = where[r]
        p = f.GetPosition()
        assert abs(p.x - mm(x + OX)) < mm(.05) and abs(p.y - mm(y + OY)) < mm(.05), (r, pcbnew.ToMM(p.x) - OX, pcbnew.ToMM(p.y) - OY, x, y)
        if r == 'J5':
            f.SetValue(parts[r]['value'])
            for g in f.GraphicalItems():                                  # the library's outline is 0.12 mm: JLCPCB prints 0.15 mm and up
                if g.GetLayer() == pcbnew.F_SilkS and not isinstance(g, pcbnew.FP_TEXT):
                    g.SetWidth(max(g.GetWidth(), mm(.15)))
                    for get, put in ((g.GetStart, g.SetStart), (g.GetEnd, g.SetEnd)):
                        if get().y > low:                                # and stays as far from the board's edge
                            put(pcbnew.VECTOR2I(get().x, low))
                    g.SetLocalCoord()
            got = {q.GetNumber(): q.GetNetname().split('/')[-1] for q in f.Pads() if q.GetNumber()}
            assert got == parts[r]['pads'], got
    print(f'{modname} rev {rev}: {len(gone)} tracks and vias off, {novia(b)} no-via areas')
    b.Save(dst)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main(*sys.argv[1:5])
