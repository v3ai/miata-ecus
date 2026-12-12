"""mb_rev21.py <motherboard.kicad_pcb (KiCad 7), rev 0.20 / 0.16 / 0.17> <out.kicad_pcb> <8995 | 9697 | 9900 | 0105>

First step of the change order to motherboards rev 0.21 (1989-95) / 0.17 (1996-97) / 0.18 (1999-2005), scripts/mb_rev21.sh:
the connector mockup (mockups/2026-12_1989-95) and the module key (mockups/2026-12_module-key) on every year's board.
Same places on all four boards.
  - J5, the add-on header: vertical Molex Micro-Fit 3.0 2x10 above the USB-C, renumbered (J5_MAP); names both sides.
  - J2, the wideband sensor: right-angle Micro-Fit 3.0 2x4 on the bottom edge for Innovate's LSU 4.9 cable. Innovate
    publishes no pinout: the nets are a GUESS (the Bosch plug's own order, pin n = Bosch pin n; 7 / 8 empty), said so
    on the silkscreen, to be put right once a cable has been metered or Innovate answers (TODO.md).
  - U2 (MAP) to the right of the USB-C, barb straight at the edge, C1-C3 in a row above its leads.
  - F1 and F4 in a column above J2; R35 / R36 left of J5; on 1999-2005 the unfitted D6 / R43 clear of U2.
  - D5 (boost freewheel diode) in the daughterboard's half-moon notch (daughterboard rev 0.15), so the module cannot
    sit down turned 180 degrees.
Every track and via is taken off: the board is routed again from nothing (mb_rev21.sh). No-via areas (named NOVIA)
are drawn under the printed names for the router; mb_rev21_finish.py takes them out again.
Run with KiCad 7's python (pcbnew).
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mockup_8995 as P                                         # noqa: E402  places, pin tables and helpers
import mockup_key as K                                          # noqa: E402
from mockup_8995 import fp_of, mm, netname, place, pt, text     # noqa: E402

REV = {'8995': ('0.20', '0.21'), '9697': ('0.16', '0.17'), '9900': ('0.17', '0.18'), '0105': ('0.17', '0.18')}
LEGEND = [('INNOVATE LSU 4.9 CABLE', 111.0, 197.4), ('1 IP   2 VM   3 H-   4 H+', 111.0, 199.4),
          ('5 RT   6 UN   7 --   8 --', 111.0, 201.4), ('PINOUT IS A GUESS:', 111.0, 203.4),
          ('METER THE CABLE FIRST', 111.0, 205.4)]
COLUMN = {r: v for r, v in P.COLUMN.items() if r != 'D5'}
MOVES = dict(P.MOVES, R43=(238.5, 174.0, 90), D6=(238.5, 179.0, -90))
OPTIONAL = {'R43', 'D6'}                                        # 1999-2005 only
KEEP = P.KEEP


def main(src, dst, short):
    board = pcbnew.LoadBoard(src)
    refs = {f.GetReference() for f in board.GetFootprints()}
    old = {(f.GetReference(), p.GetNumber()): p.GetNetname() for f in board.GetFootprints() for p in f.Pads()}

    gone = list(board.GetTracks())
    assert all(z.GetNetname() == 'GND' for z in board.Zones()), 'a pour that is not ground: handle it'
    for t in gone:
        board.Remove(t)
    KEEP.extend(gone)

    for idc, (_n, net) in P.PINS.items():
        assert old['J5', str(idc)].split('/')[-1] == net, (idc, net)
    j5 = P.swap(board, 'J5', P.J5_LIB, P.J5_FP, 'Micro-Fit 2x10',
                {str(m): old['J5', str(i)] for m, i in P.J5_MAP.items()}, *P.J5_PIN1, 0)
    j5.Reference().SetPosition(pt(*P.J5_REF_AT))
    j5.Value().SetVisible(False)
    j2 = P.swap(board, 'J2', P.J2['lib'], P.J2['fp'], 'Innovate LSU 4.9 cable',
                {k: (netname(board, n) if n else '') for k, n in P.J2['nets'].items()}, *P.J2['at'])
    j2.Reference().SetPosition(pt(*P.J2['ref_at']))
    for f in (j5, j2):                                          # the library draws at 0.12 mm; JLCPCB's minimum is 0.15
        for g in f.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and not isinstance(g, pcbnew.FP_TEXT) and g.GetWidth() < mm(0.15):
                g.SetWidth(mm(0.15))
    for ref, at in MOVES.items():
        if ref in OPTIONAL and ref not in refs:
            continue
        place(fp_of(board, ref), *at)

    cx = sum(P.silk_x(j2)) / 2
    for ref, (y, a) in COLUMN.items():
        f = fp_of(board, ref)
        place(f, cx, y, a)
        f.Reference().SetPosition(pt(cx + P.COLUMN_REF_DX, y))
        f.Reference().SetTextAngleDegrees(0)

    u2, j4 = fp_of(board, 'U2'), fp_of(board, 'J4')
    place(u2, 224.0, P.U2_Y, 180)
    gap = P.silk_x(j4)[0] - P.silk_x(j2)[1]
    x = round(224.0 + (P.silk_x(j4)[1] + gap) - P.barb_corner_x(u2) + P.U2_DX, 2)
    place(u2, x, P.U2_Y, 180)
    leads = [p.GetPosition() for p in u2.Pads() if p.GetNumber() in set('123456')]
    lx = round(pcbnew.ToMM(min(q.x for q in leads) + max(q.x for q in leads)) / 2, 2)
    ly = round(pcbnew.ToMM(leads[0].y), 2)
    for ref, dx in P.U2_CAPS.items():
        c = fp_of(board, ref)
        place(c, lx + dx, ly + P.CAPS_DY, 90)
        c.Reference().SetPosition(pt(lx + dx, ly + P.CAPS_DY + P.CAPS_REF_DY))

    # the key: D5 across the module's right edge, in its notch; the outline's silkscreen broken round it
    K.check_geometry()
    d5 = fp_of(board, K.KEY_REF)
    kx, ky, ka = K.KEY_AT
    place(d5, kx, ky, ka)
    d5.Reference().SetPosition(pt(kx + 1.9, ky - 2.6))
    assert K.clip_silk_rect(board, kx - 3.55, ky - K.NOTCH_R - 0.3, kx + 3.55, ky + K.NOTCH_R + 0.3) == 1

    names = {n for n, _ in P.PINS.values()} | {'1', '2', '19', '20'}
    n_names = n_leg = n_rev = 0
    for d in list(board.GetDrawings()):
        if not isinstance(d, pcbnew.PCB_TEXT):
            continue
        p, s = d.GetPosition(), d.GetText()
        if s in names and p.y > mm(185) and mm(195) < p.x < mm(230):
            n_names += 1
        elif abs(p.x - mm(108.6)) < 1000 and p.y > mm(190):
            n_leg += 1
        else:
            if s.startswith('Miata ECU motherboard') and f'rev {REV[short][0]}' in s:
                d.SetText(s.replace(f'rev {REV[short][0]}', f'rev {REV[short][1]}'))
                n_rev += 1
            continue
        board.Remove(d)
        KEEP.append(d)
    assert (n_names, n_leg, n_rev) == (24, 3, 1), (n_names, n_leg, n_rev)
    x0 = P.J5_PIN1[0]
    for mf, idc in P.J5_MAP.items():
        col, row2 = (mf - 1) % 10, mf > 10
        text(board, P.PINS[idc][0], x0 + 3.0 * col, P.BELOW_Y if row2 else P.ABOVE_Y, 90,
             pcbnew.GR_TEXT_H_ALIGN_RIGHT if row2 else pcbnew.GR_TEXT_H_ALIGN_LEFT)
    up, dn = P.ABOVE_Y - 2.4, P.BELOW_Y + 2.4
    text(board, '1', x0 - P.NUM_DX, up, 0, pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    text(board, '11', x0 - P.NUM_DX, dn, 0, pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    text(board, '10', x0 + 27 + P.NUM_DX, up)
    text(board, '20', x0 + 27 + P.NUM_DX, dn)
    for s, tx, ty in LEGEND:
        text(board, s, tx, ty)
    n_area = 0
    for d in list(board.GetDrawings()):
        if isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() == pcbnew.F_SilkS and d.GetPosition().y > mm(169):
            bb = d.GetBoundingBox()
            z = pcbnew.ZONE(board)
            z.SetIsRuleArea(True)
            z.SetZoneName('NOVIA')
            z.SetLayerSet(pcbnew.LSET.AllCuMask(2))
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowTracks(False)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowCopperPour(False)
            z.SetDoNotAllowFootprints(False)
            o = z.Outline()
            o.NewOutline()
            for qx, qy in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetRight(), bb.GetBottom()),
                           (bb.GetLeft(), bb.GetBottom())):
                o.Append(qx, qy)
            board.Add(z)
            n_area += 1
    board.Save(dst)
    print(f'{short}: rev {REV[short][1]}, U2 at x {x}, {len(gone)} tracks / vias taken off, {n_area} no-via areas')


if __name__ == '__main__':
    main(*sys.argv[1:4])
