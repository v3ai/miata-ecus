"""mb_rev25.py <motherboard.kicad_pcb (rev 0.24 / 0.20 / 0.21, KiCad 7)> <out.kicad_pcb> <year module> <new revision>

First step of the change order to motherboards rev 0.25 (1989-95) / 0.21 (1996-97) / 0.22 (1999-2005), scripts/mb_rev25.sh:
the stock cases' own outline and screw holes (research/stock_ecu_hole_patterns.md).

1989-95 (mb_na6): the outline and the six places were right; the holes are drilled at the stock size, 5.5 mm (5.0 mm at
the recessed H1), where they were 4.5 mm. Nothing else changes: the tracks stay.

1996-2005: the stock 154 x 159 mm rectangle with a hole in each corner and one on the right edge, in place of the 1989-95
outline and holes; the harness header stands where the stock board's does (on 1999-2000 rev 0.22
the car's own 64-position 176122-6; since rev 0.23 the 76-position 178780-1 where the 1996-97 board has it); the bottom edge's connectors move up with the edge. Outline, holes and every part's place come
from the year module. Every track and via is taken off, for the router. The printed names get no-via areas (NOVIA),
which mb_rev21_finish.py takes out again. Released files are not touched. KiCad 7's python (pcbnew).
"""
import importlib
import os
import re
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mockup_8995 import KEEP, fp_of, mm, netname, place     # noqa: E402
import mb_build                                             # noqa: E402
import silk_jlc                                             # noqa: E402

OX, OY = 100.0, 50.0
LIB = os.path.join(HERE, '..', 'mb', 'ecu_mb.pretty')
LEGEND = 'AEM 30-3427 (JST PUD)', '1 GRN  3 ORG  5 RED  7 --', '2 WHT  4 --   6 BLK  8 BRN'     # beside J2: moves with it


def load(name):
    fp = pcbnew.FootprintLoad(LIB, name)
    assert fp, name
    fp.SetFPID(pcbnew.LIB_ID('ecu_mb', name))
    return fp


def put(board, part, nets, x, y, a):
    """the module's part as a new footprint, in place of the old one of that name if there is one"""
    old = [f for f in board.GetFootprints() if f.GetReference() == part['ref']]
    new = load(part['fp'].split(':')[1])
    new.SetReference(part['ref'])
    new.SetValue(part['value'])
    new.Value().SetVisible(False)
    for f in old:
        new.SetPath(f.GetPath())
        board.Remove(f)
        KEEP.append(f)
    for p in new.Pads():
        n = nets.get(p.GetNumber())
        if n:
            p.SetNet(board.FindNet(n))
    board.Add(new)
    place(new, x + OX, y + OY, a)
    return new


def novia(board):
    n = 0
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
            n += 1
    return n


def main(src, dst, modname, rev):
    board = pcbnew.LoadBoard(src)
    M = importlib.import_module(modname)
    parts = {p['ref']: p for p in M.build_parts()}
    where = M.placement()
    keep_tracks = modname == 'mb_na6'

    for d in board.GetDrawings():
        if isinstance(d, pcbnew.PCB_TEXT) and d.GetText().startswith('Miata ECU motherboard'):
            d.SetText(re.sub(r'rev (\S+)$', f'rev {rev}', d.GetText()))
            break
    else:
        raise AssertionError('no title on the board')

    if not keep_tracks:
        gone = list(board.GetTracks())
        for t in gone:
            board.Remove(t)
        KEEP.extend(gone)
        for d in list(board.GetDrawings()):
            if d.GetLayer() == pcbnew.Edge_Cuts:
                board.Remove(d)
                KEEP.append(d)
        for seg in M.OUTLINE:
            mb_build.edge(board, *seg)
        for z in board.Zones():
            assert z.GetNetname() == 'GND', 'a pour that is not ground: handle it'
            o = z.Outline()
            o.RemoveAllContours()
            o.NewOutline()
            for x, y in list(mb_build.outline_polygon(M.OUTLINE, 16)):
                o.Append(mm(x + OX), mm(y + OY))

    # case holes
    for f in list(board.GetFootprints()):
        r = f.GetReference()
        if re.fullmatch(r'H\d', r) and r not in M.CASE_HOLES:
            board.Remove(f)
            KEEP.append(f)
    for r, (x, y) in M.CASE_HOLES.items():
        old = [f.Reference().GetPosition() for f in board.GetFootprints() if f.GetReference() == r]
        new = put(board, parts[r], {'1': 'GND'}, x, y, 0)
        if keep_tracks:
            new.Reference().SetPosition(old[0])
        elif r in ('H1', 'H2'):
            new.Reference().SetPosition(pcbnew.VECTOR2I(mm(x + OX), mm(y + OY + 5.0)))
        else:
            new.Reference().SetPosition(pcbnew.VECTOR2I(mm(x + OX), mm(y + OY - 5.0)))

    if not keep_tracks:
        # the header: same nets, pad by pad
        j1 = fp_of(board, 'J1')
        if str(j1.GetFPID().GetLibItemName()) != parts['J1']['fp'].split(':')[1]:
            nets = {k: netname(board, n) for k, n in parts['J1']['pads'].items() if n}
            was = {p.GetNumber(): p.GetNetname() for p in j1.Pads() if p.GetNumber() and p.GetNetname()
                   and not p.GetNetname().startswith('unconnected')}
            assert was == nets, set(was.items()) ^ set(nets.items())
            j1 = put(board, parts['J1'], nets, *where['J1'])
            for t in [j1.Reference()] + [g for g in j1.GraphicalItems() if isinstance(g, pcbnew.FP_TEXT)]:
                silk_jlc.fix_text(t)                            # the library's labels are under JLCPCB's minimum
        d_leg = None
        for f in board.GetFootprints():
            r = f.GetReference()
            if r in M.CASE_HOLES:
                continue
            x, y, a = where[r]
            was = f.GetPosition().y
            if abs(f.GetPosition().x - mm(x + OX)) < mm(0.05) and abs(was - mm(y + OY)) < mm(0.05):
                continue
            place(f, x + OX, y + OY, a)
            if r == 'J2':
                d_leg = f.GetPosition().y - was
        n_leg = 0
        for d in board.GetDrawings():
            if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() in LEGEND:
                d.Move(pcbnew.VECTOR2I(0, d_leg))
                n_leg += 1
        assert n_leg == 3, n_leg
        print(f'{len(gone)} tracks / vias taken off, {novia(board)} no-via areas')
    assert {f.GetReference() for f in board.GetFootprints()} == set(parts), \
        {f.GetReference() for f in board.GetFootprints()} ^ set(parts)
    if keep_tracks:
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(dst)
    print(f'{modname} rev {rev}: holes ' + ', '.join(f'{k} {x:.2f} {y:.2f}' for k, (x, y) in M.CASE_HOLES.items()))


if __name__ == '__main__':
    main(*sys.argv[1:5])
