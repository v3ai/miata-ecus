"""mb_rev24.py <motherboard.kicad_pcb (rev 0.23 / 0.19 / 0.20, KiCad 7)> <out.kicad_pcb> <new revision>

First step of the change order to motherboards rev 0.24 (1989-95) / 0.20 (1996-97) / 0.21 (1999-2005), scripts/mb_rev24.sh:
J2, the wideband sensor plug, takes AEM's X-Series sensor harness 30-3427 again (JST PUD side-entry header
S08B-PUDSS-1, AEM's pin order), as the boards did up to rev 0.20 / 0.16 / 0.17. It stands where the Micro-Fit header for
Innovate's cable stood: on the bottom edge, its body centred 45 mm from the board's left edge, the row of pins 1-3-5-7
12.15 mm from the edge as on those earlier boards. The same on all four boards; nothing else moves.

AEM's instructions for the 30-0300 gauge give the pin functions and wire colours (1 trim resistor, green; 2 heater -,
white; 3 common, orange; 5 pump, red; 6 sense, black; 8 heater +, brown; 4 and 7 empty) and name the replacement
terminal, JST SPUD-001T-P0.5. That AEM's pin numbers are JST's circuit numbers is not stated by AEM: the wire colours
are printed beside the header to check a harness against.

Every track and via is taken off, for the router (the steps of mb_rev22.sh from its second on). The printed names get
no-via areas (NOVIA), which mb_rev21_finish.py takes out again. Released files are not touched. KiCad 7's python (pcbnew).
"""
import os
import re
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mockup_8995 import KEEP, fp_of, mm, netname, swap, text    # noqa: E402

J2_LIB, J2_FP = 'Connector_JST', 'JST_PUD_S08B-PUDSS-1_2x04_P2.00mm_Horizontal'
J2_VALUE = 'AEM 30-3427'
# at 0 degrees: circuits 1 / 2 in the left column, 3 / 4, 5 / 6, 7 / 8 to the right at 2.0 mm; the odd row away from the
# mating face, which looks at the bottom edge. The body is 10.0 mm wide, its middle 3.0 mm right of circuit 1.
J2_AT = (142.0, 199.4, 0)
J2_NETS = {'1': 'LSU_RT', '2': 'LSU_HTR_N', '3': 'LSU_VM', '4': '', '5': 'LSU_IP', '6': 'LSU_UN', '7': '',
           '8': 'HTR_PWR'}
WAS = ('Connector_Molex', 'Molex_Micro-Fit_3.0_43045-0800_2x04_P3.00mm_Horizontal')
# the printed legend, left of the header: the odd row is the upper one on the board, as printed
LEGEND = [('AEM 30-3427 (JST PUD)', 111.0, 197.4), ('1 GRN  3 ORG  5 RED  7 --', 111.0, 199.4),
          ('2 WHT  4 --   6 BLK  8 BRN', 111.0, 201.4)]
OLD_LEGEND = {'INNOVATE LSU 4.9 CABLE', '1 IP   2 VM   3 H-   4 H+', '5 RT   6 UN   7 --   8 --', 'PINOUT IS A GUESS:',
              'METER THE CABLE FIRST'}


def main(src, dst, rev):
    board = pcbnew.LoadBoard(src)
    gone = list(board.GetTracks())
    assert all(z.GetNetname() == 'GND' for z in board.Zones()), 'a pour that is not ground: handle it'
    for t in gone:
        board.Remove(t)
    KEEP.extend(gone)

    j2 = fp_of(board, 'J2')
    fpid = j2.GetFPID()
    assert (str(fpid.GetLibNickname()), str(fpid.GetLibItemName())) == WAS, fpid.GetUniStringLibId()
    was = {p.GetNumber(): p.GetNetname().split('/')[-1] for p in j2.Pads() if p.GetNumber()}
    assert sorted(n for n in was.values() if n) == sorted(n for n in J2_NETS.values() if n), was
    j2 = swap(board, 'J2', J2_LIB, J2_FP, J2_VALUE,
              {k: (netname(board, n) if n else '') for k, n in J2_NETS.items()}, *J2_AT)
    j2.Value().SetVisible(False)
    for g in j2.GraphicalItems():                               # the library draws at 0.12 mm; JLCPCB's minimum is 0.15
        if g.GetLayer() == pcbnew.F_SilkS and not isinstance(g, pcbnew.FP_TEXT) and g.GetWidth() < mm(0.15):
            g.SetWidth(mm(0.15))
    for p in j2.Pads():
        assert p.GetNetname().split('/')[-1] == J2_NETS.get(p.GetNumber(), ''), (p.GetNumber(), p.GetNetname())

    n_leg = n_rev = 0
    for d in list(board.GetDrawings()):
        if not isinstance(d, pcbnew.PCB_TEXT):
            continue
        s = d.GetText()
        if s in OLD_LEGEND:
            board.Remove(d)
            KEEP.append(d)
            n_leg += 1
        elif s.startswith('Miata ECU motherboard'):
            d.SetText(re.sub(r'rev (\S+)$', f'rev {rev}', s))
            n_rev += 1
    assert (n_leg, n_rev) == (len(OLD_LEGEND), 1), (n_leg, n_rev)
    for s, x, y in LEGEND:
        text(board, s, x, y)

    n_area = 0
    for d in list(board.GetDrawings()):
        if isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() == pcbnew.F_SilkS and (
                d.GetPosition().y > mm(169) or d.GetText().startswith('Miata')):
            bb = d.GetBoundingBox()
            z = pcbnew.ZONE(board)
            z.SetIsRuleArea(True)
            z.SetZoneName('NOVIA')
            z.SetLayerSet(pcbnew.LSET.AllCuMask(2))
            z.SetDoNotAllowVias(True)
            for off in (z.SetDoNotAllowTracks, z.SetDoNotAllowPads, z.SetDoNotAllowCopperPour, z.SetDoNotAllowFootprints):
                off(False)
            z.Outline().NewOutline()
            for qx, qy in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetRight(), bb.GetBottom()),
                           (bb.GetLeft(), bb.GetBottom())):
                z.Outline().Append(qx, qy)
            board.Add(z)
            n_area += 1
    board.Save(dst)
    print(f'rev {rev}: J2 is {J2_FP} at {J2_AT}, {len(gone)} tracks / vias taken off, {n_area} no-via areas')


if __name__ == '__main__':
    main(*sys.argv[1:4])
