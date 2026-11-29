"""mb_rev20.py <motherboard.kicad_pcb (KiCad 7), rev 0.19 / 0.15> <out.kicad_pcb> <8995 | 9697 | 9900 | 0105>

First step of the change order to motherboards rev 0.20 (1989-95) / 0.16 (1996-2005), scripts/mb_rev20.sh. Everything
that leaves the case now sits on the bottom edge, left to right: wideband plug J2, MAP sensor U2, USB-C J4, add-on
header J5. Same places on all four boards.
  - U2 (MPX5700AP) turns so its barb points straight at the bottom edge (tip 0.4 mm inside it), between J2 and J4;
    its filter capacitors C1-C3 follow it, in a column right of its leads.
  - J5 becomes a right-angle 2x10 box header (On Shore 302-R201 type, KiCad's IDC-Header_2x10_P2.54mm_Horizontal):
    same pads and pin order (pin 1 at the right, odd pins the row nearer the daughterboard), the ribbon plug goes in
    from the bottom edge; the shroud's mating face is on the board edge. Right of J4.
  - J5's pin names: the header's body now covers the board below its pins, so both rows' names stand above it, one
    vertical name per pin column: the even pins' names in the band next to the header, the odd pins' names in the band
    above that (the same order as the rows), with the pin numbers 1 / 2 at the right end and 19 / 20 at the left.
  - F1 (wideband heater fuse) moves from where U2 now is to just right of J2's heater pin; J2's wire-colour legend
    moves above J2. R35 / R36 (flex-fuel pull-up, nitrous pull-down) move to the right of J5, in open board: their
    tracks reach J5's pins 12-14 along the strip under its shroud, clear of the tracks that run down into J5.
  - The board title's revision.
The tracks to the moved parts are stripped and joined again by mb_rev20.sh; silk_clean.py runs last.
"""
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from castellate_mb import blocks, fmt, move, ref_of   # noqa: E402
from j5_labels import NUMBERS, PINS                     # noqa: E402

REV = {'8995': '0.20', '9697': '0.16', '9900': '0.16', '0105': '0.16'}
MOVES = {
    'U2': (151.4, 196.0, 180),     # barb (local x +4, tip local y -15.08) -> x 147.4, tip y 211.08; leads at y 179.49
    'C3': (161.0, 177.6, 0),       # IN_MAP filter (pad 1 toward the leads)
    'C1': (161.0, 180.0, 0),       # V5_SENS
    'C2': (161.0, 182.4, 0),       # V5_SENS
    'F1': (132.5, 186.5, 270),     # pad 1 VBAT_IN up, pad 2 HTR_PWR down toward J2 pin 8 (127.5, 201.4)
    'R35': (232.0, 203.0, 0),      # right of J5, in open board: their tracks reach pins 12-14 along the strip
    'R36': (232.0, 206.0, 0),      # under J5's shroud, which holds no other copper
}
J5_AT = (224.0, 198.1, -90)        # pin 1 at x 224, odd row y 198.1, even row y 200.64; shroud face y 211.48
LEGEND_Y = {'199.7': '192.6', '201.4': '194.3', '203.1': '196.0'}   # J2's legend lines, x 130.7 -> 108.6
LEGEND_X = '108.6'
EVEN_Y, ODD_Y = 196.3, 190.9       # the bands' bottom ends; the names run up from there
NUM_DX = 1.6
H, T = 1.0, 0.15

# KiCad 9 library IDC-Header_2x10_P2.54mm_Horizontal, graphics in its own frame (pads as the vertical header's:
# odd pins x 0, even x 2.54, y 0 .. 22.86). The pin-1 triangle is left out (the printed pin numbers replace it).
SILK = [(4.27, -5.21, 13.39, -5.21), (4.27, 9.38, 13.39, 9.38), (4.27, 13.48, 13.39, 13.48),
        (4.27, 28.07, 4.27, -5.21), (13.39, -5.21, 13.39, 28.07), (13.39, 28.07, 4.27, 28.07)]
CRT = [(-1.35, -5.6, 13.78, -5.6), (13.78, -5.6, 13.78, 28.46), (13.78, 28.46, -1.35, 28.46),
       (-1.35, 28.46, -1.35, -5.6)]
FAB = [(4.38, -4.1, 5.38, -5.1), (5.38, -5.1, 13.28, -5.1), (13.28, -5.1, 13.28, 27.96), (13.28, 27.96, 4.38, 27.96),
       (4.38, 27.96, 4.38, -4.1), (4.38, 9.38, 13.28, 9.38), (4.38, 13.48, 13.28, 13.48)]
for k in range(10):
    y = 2.54 * k
    FAB += [(-0.32, y - 0.32, -0.32, y + 0.32), (-0.32, y + 0.32, 4.38, y + 0.32), (4.38, y - 0.32, -0.32, y - 0.32)]


def u():
    return str(uuid.uuid4())


def lines(segs, layer, w):
    return ''.join(f'    (fp_line (start {fmt(a)} {fmt(b)}) (end {fmt(c)} {fmt(d)})\n'
                   f'      (stroke (width {w}) (type solid)) (layer "{layer}") (tstamp {u()}))\n'
                   for a, b, c, d in segs)


def j5_block(old):
    """the right-angle header in the vertical one's place in the file: its tstamp, path, value and pads (with nets)"""
    head = re.match(r'  \(footprint "[^"]*" \(layer "F\.Cu"\)\n    \(tstamp ([^)]*)\)\n', old)
    path = re.search(r'\n    \(path "([^"]*)"\)', old).group(1)
    pads = ''.join(m.group(0) for m in re.finditer(r'    \(pad "\d+" [^\n]*\n      [^\n]*\n', old))
    assert pads.count('(pad "') == 20 and pads.count(' 270)') == 20, 'J5 pads not as expected'
    x, y, a = J5_AT
    return (f'  (footprint "Connector_IDC:IDC-Header_2x10_P2.54mm_Horizontal" (layer "F.Cu")\n'
            f'    (tstamp {head.group(1)})\n'
            f'    (at {fmt(x)} {fmt(y)} {a})\n'
            f'    (descr "Through hole IDC box header, 2x10, 2.54mm pitch, DIN 41651 / IEC 60603-13, double rows, '
            f'right angle (On Shore 302-R201 type)")\n'
            f'    (tags "Through hole horizontal IDC box header THT 2x10 2.54mm double row")\n'
            f'    (path "{path}")\n'
            f'    (attr through_hole)\n'
            f'    (fp_text reference "J5" (at 6.215 -6.1) (layer "F.SilkS")\n'
            f'        (effects (font (size 1 1) (thickness 0.15)))\n      (tstamp {u()})\n    )\n'
            f'    (fp_text value "AUX 2x10" (at 6.215 28.96 -90) (layer "F.Fab") hide\n'
            f'        (effects (font (size 1 1) (thickness 0.15)))\n      (tstamp {u()})\n    )\n'
            f'    (fp_text user "${{REFERENCE}}" (at 8.83 11.43) (layer "F.Fab")\n'
            f'        (effects (font (size 1 1) (thickness 0.15)))\n      (tstamp {u()})\n    )\n'
            + lines(SILK, 'F.SilkS', 0.15) + lines(CRT, 'F.CrtYd', 0.05) + lines(FAB, 'F.Fab', 0.1) + pads +
            '    (model "${KICAD6_3DMODEL_DIR}/Connector_IDC.3dshapes/IDC-Header_2x10_P2.54mm_Horizontal.step"\n'
            '      (offset (xyz 0 0 0))\n      (scale (xyz 1 1 1))\n      (rotate (xyz 0 0 0))\n    )\n  )\n')


def gr_text(s, x, y, angle, justify):
    return (f'  (gr_text "{s}" (at {fmt(x)} {fmt(y)}{" " + str(angle) if angle else ""}) (layer "F.SilkS") '
            f'(tstamp {u()})\n'
            f'    (effects (font (size {fmt(H)} {fmt(H)}) (thickness {fmt(T)})) (justify {justify}))\n  )\n')


def labels():
    x0, y0, _ = J5_AT
    out = []
    for pin, (name, _net) in PINS.items():
        x = x0 - 2.54 * ((pin - 1) // 2)
        out.append(gr_text(name, x, ODD_Y if pin % 2 else EVEN_Y, 90, 'left'))
    mid_odd, mid_even = ODD_Y - 2.4, EVEN_Y - 2.4
    out.append(gr_text('1', x0 + NUM_DX, mid_odd, 0, 'left'))
    out.append(gr_text('2', x0 + NUM_DX, mid_even, 0, 'left'))
    out.append(gr_text('19', x0 - 22.86 - NUM_DX, mid_odd, 0, 'right'))
    out.append(gr_text('20', x0 - 22.86 - NUM_DX, mid_even, 0, 'right'))
    return ''.join(out)


def main(src, dst, short):
    t = open(src).read()
    assert f'rev {REV[short]}"' not in t, 'already at the new revision'
    nets_j5 = {n for n, _ in PINS.values()} | set(NUMBERS)
    # footprints: J5 replaced, the rest moved
    out, last = [], 0
    for a, b in blocks(t, 'footprint'):
        blk = t[a:b]
        ref = ref_of(blk)
        if ref == 'J5':
            blk = j5_block(blk)
        elif ref in MOVES:
            blk = move(blk, *MOVES[ref])
        out.append(t[last:a] + blk)
        last = b
    t = ''.join(out) + t[last:]
    # board texts: the old J5 names go, J2's legend moves
    out, last, gone, moved = [], 0, 0, 0
    for a, b in blocks(t, 'gr_text'):
        blk = t[a:b]
        m = re.match(r'  \(gr_text "([^"]*)" \(at ([-\d.]+) ([-\d.]+)', blk)
        s, x, y = m.group(1), float(m.group(2)), float(m.group(3))
        if s in nets_j5 and 155 < x < 200 and 170 < y < 191:
            blk = ''
            gone += 1
        elif m.group(2) == '130.7' and m.group(3) in LEGEND_Y:
            blk = blk.replace(f'(at 130.7 {m.group(3)})', f'(at {LEGEND_X} {LEGEND_Y[m.group(3)]})', 1)
            moved += 1
        out.append(t[last:a] + blk)
        last = b
    t = ''.join(out) + t[last:]
    assert gone == len(PINS) + len(NUMBERS), gone
    assert moved == 3, moved
    k = t.index('\n  (gr_text ')
    t = t[:k + 1] + labels() + t[k + 1:]
    t, n = re.subn(r'(\(gr_text "Miata ECU motherboard [^"]*  rev )[\d.]+"', lambda q: q[1] + REV[short] + '"', t)
    assert n == 1, n
    open(dst, 'w').write(t)
    print(f'{short}: J5 right-angle at {J5_AT[:2]}, U2 barb to the edge, ' + ', '.join(MOVES) + f' moved; rev {REV[short]}')


if __name__ == '__main__':
    main(*sys.argv[1:4])
