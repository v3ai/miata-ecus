"""mockup_key.py <daughterboard.kicad_pcb> <motherboard.kicad_pcb> <out dir>

A mockup of a key that stops the castellated daughterboard being soldered on turned 180 degrees (turned, its battery
pins J1.1-2 land on the motherboard's HTR_GND lands JD2.39-40 and its ground pins on the battery lands: battery
straight into ground), using a part the motherboard already has, so nothing new is bought. Not routed.

  - The daughterboard gets a half-moon notch (radius NOTCH_R) in the middle of its right edge, which has no
    castellations. The microSD socket J4 and the status LEDs D1-D5 come to 3.3 / 3.7 mm from
    the edge's middle.
  - The motherboard's D5 (SS34 in SMA, the boost valve's freewheel diode, OUT_BOOST to AUX_VBAT, about 2.1 mm tall)
    moves into the notch, across the module's edge: its AUX_VBAT pad (cathode) and the inner part of its body in the
    notch, its OUT_BOOST pad outside the module, toward JP6, where OUT_BOOST already runs (JD1.37 to JP6.3).
    Placed the right way round, the notch's edge clears D5's body and pads by KEY_GAP. Turned 180 degrees, the right
    edge has no notch: the module's edge comes down on D5's body (1.63 mm of it is inside the outline) and stands about
    2 mm up on it, off its lands.

Writes <out dir>/miata_ecu_daughter_key.kicad_pcb and <out dir>/miata_mb_8995_key.kicad_pcb. On the daughterboard the
planes are filled again (they pull back from the new edge) and GND stitching vias too near it go. On the motherboard the
tracks D5's new place cuts (IN_AUX3 along y 130) and GND stitching vias under it go, and the module-outline silkscreen
is broken round it; the tracks to D5 are left to routing. Run with KiCad 7's python (pcbnew).
"""
import math
import os
import sys

import pcbnew

DX, DY = 14.5, 42.0                  # the module's place on every motherboard: its (0, 0) at the board's (14.5, 42)
EDGE_X, MID_Y = 225.0, 88.0          # the daughterboard's right edge, and its middle (y 52.75 to 123.25)
NOTCH_R = 3.3
KEY_REF = 'D5'
KEY_GAP = 0.3                        # notch edge to D5's body / pads, the right way round
# D5 (KiCad Diode_SMD:D_SMA) at 0 degrees: pad 1 (cathode, AUX_VBAT) at x -2.0, pad 2 (anode, OUT_BOOST) at +2.0, pads
# 2.5 x 1.8; body (fab) 4.7 x 3.1. Its centre KEY_OUT outside the module's edge: the inner pad reaches 3.25 - 0.72 =
# 2.53 mm in (its corner, half-width 0.9, at 2.69 from the notch's centre), the body 2.35 - 0.72 = 1.63 mm (its corner,
# half-width 1.55, at 2.25)
KEY_OUT = 0.72
KEY_AT = (EDGE_X + DX + KEY_OUT, MID_Y + DY, 0)
BODY = (2.35, 1.55)                  # D_SMA body half-sizes (the KiCad footprint's fab outline)
PADS = [(-2.0, 1.25, 0.9), (2.0, 1.25, 0.9)]    # (x, half-length, half-width)
KEEP = []


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def fp_of(board, ref):
    found = [f for f in board.GetFootprints() if f.GetReference() == ref]
    assert len(found) == 1, (ref, len(found))
    return found[0]


def cut_notch(board):
    """the right edge's straight Edge.Cuts line split round a half-moon into the board"""
    line = None
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and isinstance(d, pcbnew.PCB_SHAPE) and d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            s, e = d.GetStart(), d.GetEnd()
            if abs(pcbnew.ToMM(s.x) - EDGE_X) < 1e-3 and abs(pcbnew.ToMM(e.x) - EDGE_X) < 1e-3:
                line = d
    assert line, 'no straight right edge'
    ys = sorted((pcbnew.ToMM(line.GetStart().y), pcbnew.ToMM(line.GetEnd().y)))
    assert ys[0] < MID_Y - NOTCH_R and ys[1] > MID_Y + NOTCH_R
    w = line.GetWidth()
    board.Remove(line)
    KEEP.append(line)
    for a, b in ((ys[0], MID_Y - NOTCH_R), (MID_Y + NOTCH_R, ys[1])):
        g = pcbnew.PCB_SHAPE(board)
        g.SetShape(pcbnew.SHAPE_T_SEGMENT)
        g.SetStart(pt(EDGE_X, a))
        g.SetEnd(pt(EDGE_X, b))
        g.SetLayer(pcbnew.Edge_Cuts)
        g.SetWidth(w)
        board.Add(g)
    arc = pcbnew.PCB_SHAPE(board)
    arc.SetShape(pcbnew.SHAPE_T_ARC)
    arc.SetArcGeometry(pt(EDGE_X, MID_Y - NOTCH_R), pt(EDGE_X - NOTCH_R, MID_Y), pt(EDGE_X, MID_Y + NOTCH_R))
    arc.SetLayer(pcbnew.Edge_Cuts)
    arc.SetWidth(w)
    board.Add(arc)


def drop_gnd_vias(board, x, y, r):
    """GND stitching vias whose copper comes within r of (x, y) taken out, with the short GND stubs to them that come
    as near (the pads they joined stay on the GND pours); returns how many vias"""
    c = pt(x, y)
    gone = [t for t in board.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND'
            and (t.GetPosition() - c).EuclideanNorm() - t.GetWidth() / 2 < mm(r)]
    nv = len(gone)
    for t in board.GetTracks():
        if t.GetClass() == 'PCB_VIA' or t.GetNetname() != 'GND':
            continue
        s, e = t.GetStart(), t.GetEnd()
        d = seg_dist_rect(pcbnew.ToMM(s.x), pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y), x, y, x, y)
        if d - pcbnew.ToMM(t.GetWidth()) / 2 < r:
            gone.append(t)
    for t in gone:
        board.Remove(t)
    KEEP.extend(gone)
    return nv, len(gone) - nv


def seg_dist_rect(ax, ay, bx, by, x0, y0, x1, y1):
    """distance (mm) from segment a-b to the rectangle (x0, y0)-(x1, y1); 0 if they meet (sampled along the segment)"""
    n = max(2, int(math.hypot(bx - ax, by - ay) / 0.05))
    best = 1e9
    for i in range(n + 1):
        px, py = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
        best = min(best, math.hypot(max(x0 - px, 0, px - x1), max(y0 - py, 0, py - y1)))
    return best


def clear_rect(board, x0, y0, x1, y1, gap):
    """tracks (not GND) and vias (any) coming within gap of the rectangle taken out; returns their nets"""
    gone = []
    for t in list(board.GetTracks()):
        w = pcbnew.ToMM(t.GetWidth()) / 2
        if t.GetClass() == 'PCB_VIA':
            p = t.GetPosition()
            d = seg_dist_rect(pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), x0, y0, x1, y1)
        elif t.GetNetname() == 'GND':
            continue
        else:
            s, e = t.GetStart(), t.GetEnd()
            d = seg_dist_rect(pcbnew.ToMM(s.x), pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y), x0, y0, x1, y1)
        if d - w < gap:
            gone.append(t)
    for t in gone:
        board.Remove(t)
    KEEP.extend(gone)
    return sorted({t.GetNetname().split('/')[-1] + (' via' if t.GetClass() == 'PCB_VIA' else '') for t in gone})


def clip_silk_rect(board, x0, y0, x1, y1):
    """vertical board silkscreen lines through the rectangle (the module outline's right side) cut short at it"""
    n = 0
    for d in list(board.GetDrawings()):
        if not (isinstance(d, pcbnew.PCB_SHAPE) and d.GetLayer() == pcbnew.F_SilkS
                and d.GetShape() == pcbnew.SHAPE_T_SEGMENT):
            continue
        (ax, ay), (bx, by) = [(pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)) for p in (d.GetStart(), d.GetEnd())]
        if not (abs(ax - bx) < 1e-6 and x0 <= ax <= x1 and min(ay, by) < y1 and max(ay, by) > y0):
            continue
        board.Remove(d)
        KEEP.append(d)
        lo, hi = min(ay, by), max(ay, by)
        for a, b in ((lo, y0), (y1, hi)):
            if b - a > 1e-6:
                g = pcbnew.PCB_SHAPE(board)
                g.SetShape(pcbnew.SHAPE_T_SEGMENT)
                g.SetStart(pt(ax, a))
                g.SetEnd(pt(ax, b))
                g.SetLayer(pcbnew.F_SilkS)
                g.SetWidth(d.GetWidth())
                board.Add(g)
        n += 1
    return n


def key_rects(frame='daughter'):
    """D5's body and pads as rectangles (x0, y0, x1, y1), in the daughterboard's frame or the motherboard's"""
    cx, cy = EDGE_X + KEY_OUT, MID_Y
    if frame == 'mother':
        cx, cy = cx + DX, cy + DY
    return [(cx - BODY[0], cy - BODY[1], cx + BODY[0], cy + BODY[1])] + \
           [(cx + px - hl, cy - hw, cx + px + hl, cy + hw) for px, hl, hw in PADS]


def check_geometry():
    """right way round, every corner of D5's body and pads on the module's side of its edge is at least KEY_GAP inside
    the notch; turned, the body reaches more than 1 mm in under solid board. Returns how far it reaches in."""
    for x0, y0, x1, y1 in key_rects():
        for x, y in ((x0, y0), (x0, y1)):
            if x < EDGE_X:
                assert math.hypot(x - EDGE_X, y - MID_Y) <= NOTCH_R - KEY_GAP + 1e-9, (x, y)
    inside = EDGE_X - key_rects()[0][0]
    assert inside > 1.0, inside
    return inside


def main(db_src, mb_src, out):
    inside = check_geometry()
    db = pcbnew.LoadBoard(db_src)
    cut_notch(db)
    nv, nt = drop_gnd_vias(db, EDGE_X, MID_Y, NOTCH_R + 0.6)
    pcbnew.ZONE_FILLER(db).Fill(db.Zones())
    db.Save(os.path.join(out, 'miata_ecu_daughter_key.kicad_pcb'))
    print(f'daughterboard: notch r {NOTCH_R} at ({EDGE_X}, {MID_Y}); {nv} GND stitching vias and {nt} GND stubs taken out')

    mb = pcbnew.LoadBoard(mb_src)
    d5 = fp_of(mb, KEY_REF)
    x, y, a = KEY_AT
    d5.SetPosition(pt(x, y))
    d5.SetOrientationDegrees(a)
    d5.Reference().SetPosition(pt(x + 1.9, y - 2.6))    # off the module outline's silkscreen line
    x0, y0, x1, y1 = x - 3.25, y - BODY[1], x + 3.25, y + BODY[1]
    gone = clear_rect(mb, x0, y0, x1, y1, 0.25)
    ns = clip_silk_rect(mb, x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3)
    pcbnew.ZONE_FILLER(mb).Fill(mb.Zones())
    mb.Save(os.path.join(out, 'miata_mb_8995_key.kicad_pcb'))
    print(f'motherboard: {KEY_REF} at ({x:.2f}, {y:.2f}), {a} degrees; its body reaches {inside:.2f} mm inside the '
          f'module outline; taken out: {", ".join(gone) or "nothing"}; {ns} silkscreen lines cut')


if __name__ == '__main__':
    main(*sys.argv[1:4])
