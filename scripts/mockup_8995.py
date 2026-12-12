"""mockup_8995.py <released miata_mb_8995.kicad_pcb (rev 0.20, KiCad 7)> <out.kicad_pcb>

A placement mockup of the next 1989-95 motherboard revision, not routed: three changes on the bottom of the board.

  1. J5, the add-on header, becomes a vertical Molex Micro-Fit 3.0 2x10 (43045-2012, 3.0 mm pitch, 20-24 AWG
     terminals): the ribbon-cable IDC header took only ribbon wire. It goes back to the centre of the board above the
     USB-C port, where the ordered boards (2026-11) and rev 0.19 had it, latch toward the board edge.
     Molex numbers a 2x10 Micro-Fit 1-10 along one row and 11-20 along the other, not odd / even like the IDC header,
     so the pins are renumbered; each pair of signals stays together across the two rows (J5_MAP).
  2. J2, the wideband sensor plug, takes Innovate Motorsports' LSU 4.9 sensor cable instead of AEM's harness
     (J2_FP / J2_NETS), on the bottom edge between the board's left edge and the USB-C port. F1 (heater fuse) lies
     above it (4); the silkscreen legend names Innovate's cable.
  3. U2, the MAP sensor, goes back to the right-hand side near its place up to rev 0.19 (224, 192), turned so its barb
     still points straight down at the bottom edge; C1-C3 follow it, R35 / R36 move from under it to beside J5.
  4. F4 (add-on supply fuse) and D5 (boost freewheel diode) leave the gap between J5 and U2 for a column with F1
     (heater fuse): all three horizontal, centred above J2 (COLUMN).

Not routed: every track and via in the bottom strip (below y 169, where the daughterboard's lower land row ends) is
taken out, so KiCad shows the connections as ratsnest; the ground pour is filled again. The released board files are
not touched. Run with KiCad 7's python (pcbnew).
"""
import math
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j5_labels import PINS                                      # noqa: E402  IDC pin -> (silkscreen name, net)

FPLIB = os.environ.get('KICAD7_FOOTPRINT_DIR', '/usr/share/kicad/footprints')
STRIP_Y = 169.0                       # tracks and vias below this line go (the land row ends at 167.3)
SHEET = '/Wideband, MAP, USB, AUX/'   # local nets carry their sheet path

# ---- 1. J5: Micro-Fit 3.0 2x10 vertical
J5_LIB, J5_FP = 'Connector_Molex', 'Molex_Micro-Fit_3.0_43045-2012_2x10_P3.00mm_Vertical'
J5_PIN1 = (165.5, 180.0)              # footprint at 0 degrees: pins 1-10 at y 180 rightwards, 11-20 at y 183, latch below
# Micro-Fit pin -> IDC pin: the IDC header's pairs (1/2, 3/4 ...) become the columns (1/11, 2/12 ...)
J5_MAP = {k: 2 * k - 1 for k in range(1, 11)} | {10 + k: 2 * k for k in range(1, 11)}
# the names on either side, each in line with its pin column: pins 1-10's above the header, reading up from just above
# its outline (local y -2.47 -> 177.53), pins 11-20's below it, hanging from just below its outline (local y 5.01 ->
# 185.01; the latch, local x 12.8-14.2, falls between two columns)
ABOVE_Y, BELOW_Y = 176.9, 185.7
NUM_DX = 1.6
J5_REF_AT = (160.0, 175.0)            # up and left of the header, clear of its outline (the library's place is among the names)

# ---- 2. J2: Innovate's LSU 4.9 sensor cable (38870 8 ft, 38900 3 ft, 38890 18 ft; the old numbers 3887 / 3890 /
# 3889). Its controller end is a Molex Micro-Fit 3.0 2x4 receptacle (43025-0800 type, 3.0 mm pitch), so the board takes
# the right-angle Micro-Fit header 43045-0802 (gold; LCSC C505074), mating face on the bottom edge. Innovate publishes
# no pinout for the 8 cavities and none was found anywhere: the nets below are PROVISIONAL, the Bosch sensor's own
# order (1 IP, 2 VM, 3 heater -, 4 heater +, 5 trim RT, 6 UN) on Molex circuits 1-6, 7 / 8 empty, until a cable is
# measured (mockup README).
J2_PIN1 = (149.5, 201.8)              # turned 180 degrees: pins 1-4 run left from x 149.5 at y 201.8, 5-8 at y 198.8;
#                                       the mating face is local y -8.92 -> y 210.72, its silkscreen inside the edge
J2 = {
    'lib': 'Connector_Molex', 'fp': 'Molex_Micro-Fit_3.0_43045-0800_2x04_P3.00mm_Horizontal',
    'value': 'Innovate LSU 4.9 cable', 'at': (*J2_PIN1, 180),
    'nets': {'1': 'LSU_IP', '2': 'LSU_VM', '3': 'LSU_HTR_N', '4': 'HTR_PWR', '5': 'LSU_RT', '6': 'LSU_UN',
             '7': '', '8': ''},
    'ref_at': (155.8, 203.0),
    'legend': [('INNOVATE LSU 4.9 CABLE', 115.0, 199.0), ('38870 / 38900 / 38890', 115.0, 201.0),
               ('PINOUT NOT CHECKED', 115.0, 203.0)],
}

# ---- 3. U2 and the parts that follow it
MOVES = {
    'R35': (159.5, 180.0, 0),         # flex-fuel pull-up, left of J5 (was under U2's new place)
    'R36': (159.5, 183.0, 0),         # nitrous pull-down
}
# F1, F4 and D5 one above the other, lying flat, centred over J2's outline, 2 mm between their bodies: part -> (y, angle).
# F1's HTR_PWR pad is on the left, toward J2's heater + pin (provisionally pin 4 at x 140.5); F1 and F4 have VBAT_IN on
# the right, F4 and D5 have AUX_VBAT on the left, and D5's OUT_BOOST pad is on the right, toward J5
COLUMN = {'F1': (191.5, 180), 'F4': (184.5, 180), 'D5': (178.7, 0)}
COLUMN_REF_DX = 6.3                   # their references, in line to the right
# U2 turned 180 degrees, barb down, its tip 0.4 mm inside the bottom edge (y 196 -> tip at 211.08, leads at y 179.49).
# Its x starts where the gap from USB-C J4's silkscreen (right side) to the bottom-left corner of U2's barb outline
# equals the gap from J2's silkscreen (right side) to J4's (left side), then goes U2_DX (a quarter inch) further right.
U2_Y = 196.0
U2_DX = 6.35
# C1-C3 upright in a row above U2's six lead holes, centred on them, at the leads' 2.54 mm pitch: rev 0.20's column
# turned 90 degrees counterclockwise (left to right C3, C1, C2; pad 1 still toward the leads), names reading up above
U2_CAPS = {'C3': -2.54, 'C1': 0.0, 'C2': 2.54}      # x from the middle of the lead holes
CAPS_DY = -3.6                        # from the lead holes' line to the capacitors' centres
CAPS_REF_DY = -2.6                    # from there to their names
REV_TEXT = ('rev 0.20', 'rev 0.21 MOCKUP')

KEEP = []                             # pcbnew 7: an item taken off the board must outlive the board's use
H, T = 1.0, 0.15                      # silkscreen text: 1.0 mm high, 0.15 mm lines (JLCPCB's minimum)


def fp_of(board, ref):
    found = [f for f in board.GetFootprints() if f.GetReference() == ref]
    assert len(found) == 1, (ref, len(found))
    return found[0]


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def place(fp, x, y, a):
    fp.SetPosition(pt(x, y))
    fp.SetOrientationDegrees(a)


def text(board, s, x, y, angle=0, justify=pcbnew.GR_TEXT_H_ALIGN_LEFT):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(mm(H), mm(H)))
    t.SetTextThickness(mm(T))
    t.SetHorizJustify(justify)
    t.SetPosition(pt(x, y))
    t.SetTextAngleDegrees(angle)
    board.Add(t)


def swap(board, ref, lib, name, value, nets, x, y, a):
    """footprint `ref` replaced by library footprint lib:name, same schematic link, pads given nets (pad -> net)"""
    old = fp_of(board, ref)
    new = pcbnew.FootprintLoad(os.path.join(FPLIB, lib + '.pretty'), name)
    assert new, (lib, name)
    new.SetFPID(pcbnew.LIB_ID(lib, name))
    new.SetReference(ref)
    new.SetValue(value)
    new.SetPath(old.GetPath())
    board.Remove(old)
    KEEP.append(old)
    board.Add(new)
    place(new, x, y, a)
    for p in new.Pads():
        n = p.GetNumber()
        if n in nets and nets[n]:
            p.SetNet(board.FindNet(nets[n]))
    return new


def silk_x(fp):
    """left and right x (mm) of a footprint's silkscreen drawings, line widths included, texts left out"""
    xs = []
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS and not isinstance(g, pcbnew.FP_TEXT):
            bb = g.GetBoundingBox()
            xs += [bb.GetLeft(), bb.GetRight()]
    return pcbnew.ToMM(min(xs)), pcbnew.ToMM(max(xs))


def barb_corner_x(u2):
    """x (mm) of the outer edge of the bottom-left corner of U2's barb outline (U2 turned 180 degrees, barb down):
    the lowest points of its silkscreen polygons are the barb's tip corners; the left one, less half the line width"""
    # KiCad 7 keeps a footprint polygon's points in the footprint's own frame: turned and moved onto the board here
    pos, r = u2.GetPosition(), math.radians(u2.GetOrientationDegrees())
    c, sn = math.cos(r), math.sin(r)
    pts = []
    for g in u2.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS and not isinstance(g, pcbnew.FP_TEXT) and g.GetShape() == pcbnew.SHAPE_T_POLY:
            o = g.GetPolyShape().Outline(0)
            for i in range(o.PointCount()):
                lx, ly = o.CPoint(i).x, o.CPoint(i).y
                pts.append((pos.x + lx * c + ly * sn, pos.y - lx * sn + ly * c, g.GetWidth()))
    low = max(p[1] for p in pts)
    x, _y, w = min(p for p in pts if p[1] > low - 1000)
    return pcbnew.ToMM(x - w / 2)


def netname(board, short):
    for n in (short, SHEET + short):
        if board.FindNet(n):
            return n
    raise KeyError(short)


def main(src, dst):
    board = pcbnew.LoadBoard(src)

    # bottom strip unrouted
    gone = [t for t in board.GetTracks()
            if (t.GetStart().y > mm(STRIP_Y) or t.GetEnd().y > mm(STRIP_Y))]
    for t in gone:
        board.Remove(t)
    KEEP.extend(gone)

    # J5
    old = {p.GetNumber(): p.GetNetname() for p in fp_of(board, 'J5').Pads()}
    for idc, (_name, net) in PINS.items():
        assert old[str(idc)].split('/')[-1] == net, (idc, old[str(idc)], net)
    nets = {str(mf): old[str(idc)] for mf, idc in J5_MAP.items()}
    j5 = swap(board, 'J5', J5_LIB, J5_FP, 'Micro-Fit 2x10', nets, *J5_PIN1, 0)
    j5.Reference().SetPosition(pt(*J5_REF_AT))
    j5.Value().SetVisible(False)                      # the fab layer's value text lay across the lower names

    # J2
    if J2:
        j2 = swap(board, 'J2', J2['lib'], J2['fp'], J2['value'],
                  {pad: (netname(board, n) if n else '') for pad, n in J2['nets'].items()}, *J2['at'])
        j2.Reference().SetPosition(pt(*J2['ref_at']))      # the library's place for it is beyond the board edge

    for ref, at in MOVES.items():
        place(fp_of(board, ref), *at)

    cx = sum(silk_x(fp_of(board, 'J2'))) / 2
    for ref, (y, a) in COLUMN.items():
        f = fp_of(board, ref)
        place(f, cx, y, a)
        f.Reference().SetPosition(pt(cx + COLUMN_REF_DX, y))
        f.Reference().SetTextAngleDegrees(0)
    print(f'F1, F4, D5 centred at x {cx:.3f}')

    # U2: placed, then slid sideways to the matched gap and U2_DX beyond it
    u2, j4 = fp_of(board, 'U2'), fp_of(board, 'J4')
    place(u2, 224.0, U2_Y, 180)
    gap = silk_x(j4)[0] - silk_x(fp_of(board, 'J2'))[1]
    x = 224.0 + (silk_x(j4)[1] + gap) - barb_corner_x(u2) + U2_DX
    place(u2, x, U2_Y, 180)
    leads = [p.GetPosition() for p in u2.Pads() if p.GetNumber() in set('123456')]
    assert len(leads) == 6 and len({q.y for q in leads}) == 1, leads
    lx = pcbnew.ToMM(min(q.x for q in leads) + max(q.x for q in leads)) / 2
    ly = pcbnew.ToMM(leads[0].y)
    for ref, dx in U2_CAPS.items():
        c = fp_of(board, ref)
        place(c, lx + dx, ly + CAPS_DY, 90)
        c.Reference().SetPosition(pt(lx + dx, ly + CAPS_DY + CAPS_REF_DY))
        print(ref, f'at ({lx + dx:.2f}, {ly + CAPS_DY:.2f})', {p.GetNumber(): p.GetNetname() for p in c.Pads()})
    print('U2 leads', {p.GetNumber(): (round(pcbnew.ToMM(p.GetPosition().x), 2), p.GetNetname()) for p in u2.Pads()}, ly)
    print(f'U2 at x {x:.3f}: gaps J2-J4 {gap:.3f}, J4-U2 barb {barb_corner_x(u2) - silk_x(j4)[1]:.3f} mm')

    # board texts: J5's old names and numbers, J2's AEM legend; the title's revision
    names = {n for n, _ in PINS.values()} | {'1', '2', '19', '20'}
    for d in list(board.GetDrawings()):
        if not isinstance(d, pcbnew.PCB_TEXT):
            continue
        p, s = d.GetPosition(), d.GetText()
        if s in names and p.y > mm(185) and mm(195) < p.x < mm(230):
            board.Remove(d)
            KEEP.append(d)
        elif J2 and abs(p.x - mm(108.6)) < 1000 and p.y > mm(190):
            board.Remove(d)
            KEEP.append(d)
        elif s.startswith('Miata ECU motherboard') and REV_TEXT[0] in s:
            d.SetText(s.replace(*REV_TEXT))
    x0, y0 = J5_PIN1
    for mf, idc in J5_MAP.items():
        col, row2 = (mf - 1) % 10, mf > 10
        # at 90 degrees, justify left runs the name up from (x, y), justify right runs it down from there
        text(board, PINS[idc][0], x0 + 3.0 * col, BELOW_Y if row2 else ABOVE_Y, 90,
             pcbnew.GR_TEXT_H_ALIGN_RIGHT if row2 else pcbnew.GR_TEXT_H_ALIGN_LEFT)
    mid1, mid2 = ABOVE_Y - 2.4, BELOW_Y + 2.4
    text(board, '1', x0 - NUM_DX, mid1, 0, pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    text(board, '11', x0 - NUM_DX, mid2, 0, pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    text(board, '10', x0 + 27 + NUM_DX, mid1)
    text(board, '20', x0 + 27 + NUM_DX, mid2)
    if J2:
        for s, x, y in J2['legend']:
            text(board, s, x, y)

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(dst)
    print(f'{len(gone)} tracks / vias taken out below y {STRIP_Y}; saved {dst}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
