"""mockup_lands.py <motherboard.kicad_pcb (rev 0.21 / 0.17 / 0.18, KiCad 7)> <out.kicad_pcb> [new revision]

A placement mockup for the next motherboard revision, the same on all four boards:

  1. The resistors and diodes beside the daughterboard's solder lands (JD1 at the top, JD2 at the bottom) move at least
     CLEAR mm away from them, so a soldering iron reaches every castellation: they were 0.6 to 3.1 mm away.
     Those at the top form one row, centred, under the harness connector (ROW); those at
     the bottom two groups either side of J5 (PLACE).
  2. J5, the add-on header, is turned 180 degrees: its latch faces the daughterboard. Every signal stays where it was on
     the board, so the pin NUMBERS change (pin n's signal is now on pin 21 - n).

Every track and via is taken off, for the router (the steps of mb_rev21.sh from its second on). The printed names get no-via
areas (NOVIA), which mb_rev21_finish.py takes out again. Released files are not touched. KiCad 7's python (pcbnew).
"""
import os
import re
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mockup_8995 import KEEP, fp_of, mm, place, pt              # noqa: E402

CLEAR = 8.0                           # mm, pad of a moved part to the nearest land
# part -> (x, y, angle, reference dx, dy, reference angle). Parts a board does not have are skipped
PLACE = {
    # below the lands, left of J5 and level with its middle (y 181.5): one block of six, the VBAT_IN pull-ups on the side
    # of F4's battery feed, the V5_EXT ones (R27, R35) together
    'R20': (151.2, 178.5, 0, 0, -1.5, 0),
    'R21': (151.2, 181.5, 0, 0, -1.5, 0),
    'R22': (151.2, 184.5, 0, 0, -1.5, 0),
    'R27': (156.5, 178.5, 0, 0, -1.5, 0),
    'R35': (156.5, 181.5, 0, 0, -1.5, 0),      # these two were beside J5 already
    'R36': (156.5, 184.5, 0, 0, -1.5, 0),
    # between J5 and the MAP sensor, each level with its CAN pin
    'R1': (202.9, 180.0, 0, 0, -1.5, 0),
    'R6': (202.9, 183.0, 180, 0, -1.5, 0),
}
# The upper group: one row between the lands and the harness connector J1, left to right in this order, ROW_GAP between
# the courtyards, the whole row centred on the board. Each board has its own share of the parts, so the places differ a
# little from board to board. part -> (y, angle, reference dy)
ROW = {
    'R28': (82.5, 90, -2.5),          # 1989-95: pull-up to V5_EXT (it stood alone under the connector)
    'R37': (82.5, 0, -2.1),           # 1996-2000: tachometer pull-up (far from the lands on the other boards: it stays)
    'D3': (81.0, 0, -4.3),            # injector clamps
    'D4': (81.0, 0, -4.3),
    'R29': (82.5, 90, -2.9),          # the two links of harness pin 2L
    'R30': (82.5, 90, -2.9),
    'D1': (82.5, 0, -2.7),            # idle valve freewheel diode
    'D2': (82.5, 0, -2.7),            # VVT / purge freewheel diode
}
ROW_GAP = 1.2
TITLE_Y = 88.9                                 # the board's name goes into the strip this clears


def box(fp):
    bb = [p.GetBoundingBox() for p in fp.Pads()]
    return min(b.GetLeft() for b in bb), max(b.GetRight() for b in bb), min(b.GetTop() for b in bb), max(b.GetBottom() for b in bb)


def gap(a, b):
    dx, dy = max(a[0] - b[1], b[0] - a[1], 0), max(a[2] - b[3], b[2] - a[3], 0)
    return (dx * dx + dy * dy) ** 0.5 / 1e6


def main(src, dst, rev=None):
    """rev: the new revision for the printed name (mb_rev22.py); none: the old one, marked MOCKUP"""
    board = pcbnew.LoadBoard(src)
    gone = list(board.GetTracks())
    for t in gone:
        board.Remove(t)
    KEEP.extend(gone)
    refs = {f.GetReference() for f in board.GetFootprints()}
    lands = [box(fp_of(board, r)) for r in ('JD1', 'JD2')]
    near = lambda f: min(gap(box(f), q) for q in lands)         # noqa: E731
    places = dict(PLACE)
    row = [r for r in ROW if r in refs and (r != 'R37' or near(fp_of(board, r)) < CLEAR)]
    wide = {}
    for r in row:
        f = fp_of(board, r)
        f.SetOrientationDegrees(ROW[r][1])
        bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
        wide[r] = (bb.GetWidth() / 1e6, (bb.GetCenter().x - f.GetPosition().x) / 1e6)
    edge = board.GetBoardEdgesBoundingBox()
    x = edge.GetCenter().x / 1e6 - (sum(w for w, _ in wide.values()) + ROW_GAP * (len(row) - 1)) / 2
    for r in row:
        w, off = wide[r]
        y, a, dy = ROW[r]
        places[r] = (round(x + w / 2 - off, 2), y, a, 0, dy, 0)
        x += w + ROW_GAP
    for ref, (x, y, a, dx, dy, ra) in places.items():
        if ref not in refs:
            continue
        f = fp_of(board, ref)
        was = near(f)
        place(f, x, y, a)
        f.Reference().SetPosition(pt(x + dx, y + dy))
        f.Reference().SetTextAngleDegrees(ra)
        assert near(f) >= CLEAR, (ref, near(f))
        print(f'{ref} at {x}, {y}: {was:.1f} -> {near(f):.1f} mm')
    f4 = fp_of(board, 'F4').GetPosition()                       # its name was where R22 now is: above the fuse
    fp_of(board, 'F4').Reference().SetPosition(pcbnew.VECTOR2I(f4.x, f4.y - mm(2.9)))
    for f in board.GetFootprints():
        if f.GetReference()[0] in 'RD' and not f.GetReference().startswith('JD'):
            assert near(f) >= CLEAR, (f.GetReference(), near(f))

    # J5: turned about the middle of its pins; each pin takes the signal of the pin whose place it now has
    j5 = fp_of(board, 'J5')
    at = lambda p: (round(p.GetPosition().x / 1e4), round(p.GetPosition().y / 1e4))     # noqa: E731
    pins = [p for p in j5.Pads() if p.GetNumber()]
    net = {at(p): p.GetNet() for p in pins}
    old = {p.GetNumber(): p.GetNetname() for p in pins}
    cx = sum(p.GetPosition().x for p in pins) / len(pins) / 1e6
    cy = sum(p.GetPosition().y for p in pins) / len(pins) / 1e6
    rx, ry = j5.Reference().GetPosition().x, j5.Reference().GetPosition().y
    o = j5.GetPosition()
    place(j5, 2 * cx - o.x / 1e6, 2 * cy - o.y / 1e6, 180)
    j5.Reference().SetPosition(pcbnew.VECTOR2I(rx, ry))
    j5.Reference().SetTextAngleDegrees(0)
    for p in pins:
        p.SetNet(net[at(p)])
        assert p.GetNetname() == old[str(21 - int(p.GetNumber()))]
    n = 0
    for d in board.GetDrawings():
        if not isinstance(d, pcbnew.PCB_TEXT):
            continue
        s, p = d.GetText(), d.GetPosition()
        if s in ('1', '10', '11', '20') and abs(p.x / 1e6 - cx) < 20 and abs(p.y / 1e6 - cy) < 9:
            d.SetText(str(21 - int(s)))
            n += 1
        elif s.startswith('Miata ECU motherboard'):
            d.SetText(re.sub(r'rev (\S+)$', f'rev {rev}' if rev else r'rev \1 MOCKUP', s))
            d.SetPosition(pcbnew.VECTOR2I(p.x, mm(TITLE_Y)))
            n += 1
    assert n == 5, n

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
    board.Save(dst)


if __name__ == '__main__':
    main(*sys.argv[1:4])
