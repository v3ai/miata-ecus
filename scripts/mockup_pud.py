"""mockup_pud.py <edge | centre> <released miata_mb_8995.kicad_pcb (rev 0.26)> <out.kicad_pcb>

Two placement mockups of the 1989-95 motherboard with a 20-pin JST PUD add-on header J5 in place of the Micro-Fit:

  edge    side entry S20B-PUDSS-1 on the bottom edge: left to right wideband J2, J5, USB-C J4, MAP sensor U2
  centre  top entry B20B-PUDSS-1 where the Micro-Fit stands, above the USB-C port

Not routed: tracks and vias below y 169 are taken out, KiCad shows the connections as ratsnest, the ground pour is
filled again. The released files are not touched. Run with KiCad 7's python (pcbnew).
"""
import sys

import pcbnew

import mockup_8995 as M
from j5_labels import PINS          # odd / even numbering, as JST's: pin -> (silkscreen name, net)

LIB = 'Connector_JST'
EDGE_FP, TOP_FP = 'JST_PUD_S20B-PUDSS-1_2x10_P2.00mm_Horizontal', 'JST_PUD_B20B-PUDSS_2x10_P2.00mm_Vertical'
J2_DX = -6.0                        # edge: J2 and the fuses above it go left, so that J5 has the same gap on both sides
EDGE_Y = 199.4                      # as J2: mating face flush with the board's edge (y 211.5)
TOP_AT = (170.0, 180.5)             # the middle of the pins where the Micro-Fit's is (179, 181.5)
PITCH = 2.0
OLD = {n for n, _ in PINS.values()} | {'1', '10', '11', '20'}
UP, DOWN = pcbnew.GR_TEXT_H_ALIGN_LEFT, pcbnew.GR_TEXT_H_ALIGN_RIGHT      # justification of names turned 90 degrees


def main(kind, src, dst):
    b = pcbnew.LoadBoard(src)
    gone = [t for t in b.GetTracks() if max(t.GetStart().y, t.GetEnd().y) > M.mm(M.STRIP_Y)]
    for t in gone:
        b.Remove(t)
    M.KEEP.extend(gone)
    was = {p.GetNetname().split('/')[-1]: p.GetNetname() for p in M.fp_of(b, 'J5').Pads()}
    nets = {str(n): was[net] for n, (_, net) in PINS.items()}
    for d in list(b.GetDrawings()):
        if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() in OLD and M.mm(160) < d.GetPosition().x < M.mm(198) \
                and d.GetPosition().y > M.mm(172):
            b.Remove(d)
            M.KEEP.append(d)
        elif isinstance(d, pcbnew.PCB_TEXT) and d.GetText().startswith('Miata ECU motherboard'):
            d.SetText(d.GetText().replace('rev 0.26', f'rev 0.26 MOCKUP J5 {kind.upper()}'))

    if kind == 'edge':
        for ref in ('J2', 'F1', 'F4'):
            f = M.fp_of(b, ref)
            f.Move(M.pt(J2_DX, 0))
        for d in b.GetDrawings():                                         # J2's colour legend goes with it
            if isinstance(d, pcbnew.PCB_TEXT) and abs(pcbnew.ToMM(d.GetPosition().x) - 111.0) < .1 and d.GetPosition().y > M.mm(196):
                d.Move(M.pt(-1.0, -6.0))                              # up, clear of the edge's curve
        left, right = M.silk_x(M.fp_of(b, 'J2'))[1], M.silk_x(M.fp_of(b, 'J4'))[0]
        x = round((left + right) / 2 - 9.0, 2)
        j = M.swap(b, 'J5', LIB, EDGE_FP, 'S20B-PUDSS-1', nets, x, EDGE_Y, 0)
        for g in j.GraphicalItems():                                      # its outline ends inside the board's edge
            if g.GetLayer() == pcbnew.F_SilkS and not isinstance(g, pcbnew.FP_TEXT):
                for get, put in ((g.GetStart, g.SetStart), (g.GetEnd, g.SetEnd)):
                    if get().y > M.mm(211.2):
                        put(pcbnew.VECTOR2I(get().x, M.mm(211.2)))
                g.SetLocalCoord()
        s = M.silk_x(j)
        print(f'J5 pin 1 at ({x}, {EDGE_Y}); gaps J2-J5 {s[0] - left:.2f}, J5-J4 {right - s[1]:.2f} mm')
        for n, (name, _) in PINS.items():                                 # both rows' names above the header
            M.text(b, name, x + PITCH * ((n - 1) // 2), 197.3 if n % 2 else 191.6, 90, UP)
        for s, y in (('1-19', 195.0), ('2-20', 189.3)):
            M.text(b, s, x - 1.6, y, 0, DOWN)
        j.Reference().SetPosition(M.pt(x + 21.6, 196.0))
    else:
        x, y = TOP_AT
        j = M.swap(b, 'J5', LIB, TOP_FP, 'B20B-PUDSS-1', nets, x, y, 0)
        boss = pcbnew.PAD(j)                                              # the -1 part's peg: JST's drawing, page 2
        boss.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
        boss.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        boss.SetSize(M.pt(1.35, 1.35))
        boss.SetDrillSize(M.pt(1.35, 1.35))
        boss.SetLayerSet(pcbnew.LSET.AllCuMask())
        boss.SetPosition(M.pt(x + 18 + 1.2, y - 3.4))
        boss.SetLocalCoord()
        j.Add(boss)
        for n, (name, _) in PINS.items():
            M.text(b, name, x + PITCH * ((n - 1) // 2), y - 4.9 if n % 2 else y + 5.4, 90, UP if n % 2 else DOWN)
        for s, xx, yy, a in (('1', x - 2.8, y, DOWN), ('2', x - 2.8, y + 2, DOWN), ('19', x + 20.8, y, UP), ('20', x + 20.8, y + 2, UP)):
            M.text(b, s, xx, yy, 0, a)
        j.Reference().SetPosition(M.pt(x - 6.5, y + 1))
    j.Value().SetVisible(False)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(dst)


if __name__ == '__main__':
    main(*sys.argv[1:4])
