"""mockup_key.py <daughterboard.kicad_pcb> <motherboard.kicad_pcb> <out dir> <variant>

A mockup of a key that stops the castellated daughterboard being soldered on turned 180 degrees (turned, its battery
pins J1.1-2 land on the motherboard's HTR_GND lands JD2.39-40 and its ground pins on the battery lands: battery
straight into ground). Not routed.

  - The daughterboard gets a half-moon notch (radius NOTCH_R) cut into its outline where the edge has no
    castellations.
  - The motherboard gets a post standing in each notch: an SMT round standoff JLCPCB places with the other SMT parts,
    Sinhoo SMTSO3030CTJ (LCSC C2915308; PEM SMTSO-M3-3ET pattern: brass, 5.56 mm across, 3 mm above the board, shank
    in a 4.22 mm hole, solder pad 6.2 mm or more). It is on GND.
  Turned 180 degrees, a notch is no longer over its post: the post holds the module 3 mm up, off every land.

Variants (VARIANTS) give the notches in the daughterboard's own coordinates; the motherboard's are the same + (DX, DY)
(the module's place on the motherboards: 114.5, 94.75 to 239.5, 165.25). The places were chosen by scanning both
boards for room (mockups/2026-12_module-key/README.md). On the daughterboard the planes are filled again so they pull
back from the new edge; on the motherboard any track or via the post's pad would touch is taken out (listed).
Run with KiCad 7's python (pcbnew). Writes <out dir>/miata_ecu_daughter_key<variant>.kicad_pcb and
<out dir>/miata_mb_8995_key<variant>.kicad_pcb.
"""
import math
import os
import sys

import pcbnew

DX, DY = 14.5, 42.0
NOTCH_R = 3.3              # post radius 2.78 + 0.52 mm all round
POST_D, PAD_D, HOLE_D = 5.56, 6.2, 4.22
# variant -> [(edge, along)]: edge 'left' (x 100) / 'right' (x 225) / 'top' (y 52.75) / 'bottom' (y 123.25) of the
# daughterboard, `along` the coordinate along that edge (y for left / right, x for top / bottom) of the notch's centre
VARIANTS = {
    'A': [('right', 64.0)],                    # right short edge, upper part: clear on all six layers; on the
                                               # motherboard 2.0 mm from the nearest track (HARN_2Z, B.Cu) and clear
                                               # of JP6's BOOST label (at 62 the post's pad touched it)
    'B': [('left', 104.0)],                    # left short edge, lower middle: 2.4 mm clear on the module, 2.6 mm on
                                               # the motherboard
    'C': [('left', 104.0), ('right', 64.0)],   # both: turned 180 degrees they would need notches at left 72 / right
                                               # 92; each also locates the module on its lands
}
EDGES = {'left': (100.0, None, (1, 0)), 'right': (225.0, None, (-1, 0)),
         'top': (None, 52.75, (0, 1)), 'bottom': (None, 123.25, (0, -1))}
KEEP = []


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def centre(edge, along):
    x, y, _n = EDGES[edge]
    return (x, along) if x is not None else (along, y)


def cut_notch(board, edge, along):
    """the straight Edge.Cuts line along `edge` split round a half-moon into the board"""
    cx, cy = centre(edge, along)
    nx, ny = EDGES[edge][2]
    tx, ty = ny, nx                          # along the edge (either sign)
    line = None
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and isinstance(d, pcbnew.PCB_SHAPE) and d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            s, e = d.GetStart(), d.GetEnd()
            seg = ((pcbnew.ToMM(s.x), pcbnew.ToMM(s.y)), (pcbnew.ToMM(e.x), pcbnew.ToMM(e.y)))
            on = all(abs((p[0] - cx) * nx + (p[1] - cy) * ny) < 1e-3 for p in seg)
            ts = sorted(((p[0] - cx) * tx + (p[1] - cy) * ty) for p in seg)
            if on and ts[0] < -NOTCH_R and ts[1] > NOTCH_R:
                line = (d, seg)
    assert line, (edge, along, 'no straight edge there')
    d, (a, b) = line
    w = d.GetWidth()
    board.Remove(d)
    KEEP.append(d)
    ta = (a[0] - cx) * tx + (a[1] - cy) * ty
    p1 = (cx + tx * NOTCH_R * (1 if ta > 0 else -1), cy + ty * NOTCH_R * (1 if ta > 0 else -1))   # the end toward a
    p2 = (2 * cx - p1[0], 2 * cy - p1[1])
    for s, e in ((a, p1), (p2, b)):
        g = pcbnew.PCB_SHAPE(board)
        g.SetShape(pcbnew.SHAPE_T_SEGMENT)
        g.SetStart(pt(*s))
        g.SetEnd(pt(*e))
        g.SetLayer(pcbnew.Edge_Cuts)
        g.SetWidth(w)
        board.Add(g)
    arc = pcbnew.PCB_SHAPE(board)
    arc.SetShape(pcbnew.SHAPE_T_ARC)
    arc.SetArcGeometry(pt(*p1), pt(cx + nx * NOTCH_R, cy + ny * NOTCH_R), pt(*p2))
    arc.SetLayer(pcbnew.Edge_Cuts)
    arc.SetWidth(w)
    board.Add(arc)


def post_footprint(board, ref, x, y):
    """the SMT standoff: one plated pad round the shank's hole, on GND; its body on the fab layer"""
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID('ecu_mb', 'SMT_Standoff_M3_D5.56_H3_Pad6.2'))
    fp.SetReference(ref)
    fp.SetValue('SMTSO3030CTJ')
    fp.SetAttributes(pcbnew.FP_SMD)
    fp.Reference().SetVisible(False)
    fp.Value().SetLayer(pcbnew.F_Fab)
    pad = pcbnew.PAD(fp)
    pad.SetNumber('1')
    pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(pcbnew.VECTOR2I(mm(PAD_D), mm(PAD_D)))
    pad.SetDrillSize(pcbnew.VECTOR2I(mm(HOLE_D), mm(HOLE_D)))
    ls = pcbnew.LSET.AllCuMask()
    ls.AddLayer(pcbnew.F_Mask)
    ls.AddLayer(pcbnew.B_Mask)
    ls.AddLayer(pcbnew.F_Paste)
    pad.SetLayerSet(ls)
    fp.Add(pad)
    for layer, r, w in ((pcbnew.F_Fab, POST_D / 2, 0.1), (pcbnew.F_CrtYd, NOTCH_R - 0.05, 0.05)):
        c = pcbnew.FP_SHAPE(fp)
        c.SetShape(pcbnew.SHAPE_T_CIRCLE)
        c.SetLayer(layer)
        c.SetWidth(mm(w))
        c.SetStart0(pt(0, 0))
        c.SetEnd0(pt(r, 0))
        fp.Add(c)
    board.Add(fp)
    fp.SetPosition(pt(x, y))
    pad.SetNet(board.FindNet('GND'))
    return fp


def drop_gnd_vias(board, x, y, r):
    """GND stitching vias whose copper comes within r of (x, y) taken out; returns how many"""
    c = pt(x, y)
    gone = [t for t in board.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND'
            and (t.GetPosition() - c).EuclideanNorm() - t.GetWidth() / 2 < mm(r)]
    for t in gone:
        board.Remove(t)
    KEEP.extend(gone)
    return len(gone)


def clip_silk(board, x, y, r):
    """board silkscreen lines crossing the circle (x, y, r) cut short at it (the module's outline over a post)"""
    n = 0
    for d in list(board.GetDrawings()):
        if not (isinstance(d, pcbnew.PCB_SHAPE) and d.GetLayer() == pcbnew.F_SilkS
                and d.GetShape() == pcbnew.SHAPE_T_SEGMENT):
            continue
        (ax, ay), (bx, by) = [(pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)) for p in (d.GetStart(), d.GetEnd())]
        vx, vy = bx - ax, by - ay
        A, B, C = vx * vx + vy * vy, 2 * (vx * (ax - x) + vy * (ay - y)), (ax - x) ** 2 + (ay - y) ** 2 - r * r
        disc = B * B - 4 * A * C
        if A == 0 or disc <= 0:
            continue
        t1, t2 = (-B - math.sqrt(disc)) / (2 * A), (-B + math.sqrt(disc)) / (2 * A)
        if t2 <= 0 or t1 >= 1:
            continue
        board.Remove(d)
        KEEP.append(d)
        for u0, u1 in ((0.0, t1), (t2, 1.0)):
            if u1 - u0 > 1e-6 and 0 <= u0 < 1 and 0 < u1 <= 1:
                g = pcbnew.PCB_SHAPE(board)
                g.SetShape(pcbnew.SHAPE_T_SEGMENT)
                g.SetStart(pt(ax + u0 * vx, ay + u0 * vy))
                g.SetEnd(pt(ax + u1 * vx, ay + u1 * vy))
                g.SetLayer(pcbnew.F_SilkS)
                g.SetWidth(d.GetWidth())
                board.Add(g)
        n += 1
    return n


def clear_round(board, x, y, r):
    """tracks and vias (not GND) within r of (x, y) taken out; returns their nets"""
    gone = []
    c = pt(x, y)
    for t in list(board.GetTracks()):
        if t.GetNetname() == 'GND':
            continue
        if t.GetClass() == 'PCB_VIA':
            dist = (t.GetPosition() - c).EuclideanNorm()
        else:
            s, e = t.GetStart(), t.GetEnd()
            vx, vy, wx, wy = e.x - s.x, e.y - s.y, c.x - s.x, c.y - s.y
            k = max(0.0, min(1.0, (wx * vx + wy * vy) / float(vx * vx + vy * vy or 1)))
            dist = math.hypot(s.x + k * vx - c.x, s.y + k * vy - c.y)
        if dist - t.GetWidth() / 2 < mm(r):
            gone.append(t)
    for t in gone:
        board.Remove(t)
    KEEP.extend(gone)
    return sorted({t.GetNetname() for t in gone})


def main(db_src, mb_src, out, variant):
    notches = VARIANTS[variant]
    db = pcbnew.LoadBoard(db_src)
    for edge, along in notches:
        cut_notch(db, edge, along)
        n = drop_gnd_vias(db, *centre(edge, along), NOTCH_R + 0.6)     # 0.5 mm copper to the new edge, and a little
        print(f'variant {variant}: daughterboard notch {edge} at {along}: {n} GND stitching vias taken out')
    pcbnew.ZONE_FILLER(db).Fill(db.Zones())
    db.Save(os.path.join(out, f'miata_ecu_daughter_key{variant}.kicad_pcb'))

    mb = pcbnew.LoadBoard(mb_src)
    for k, (edge, along) in enumerate(notches, 1):
        cx, cy = centre(edge, along)
        x, y = cx + DX, cy + DY
        nets = clear_round(mb, x, y, PAD_D / 2 + 0.25)
        nv = drop_gnd_vias(mb, x, y, PAD_D / 2 + 0.6)       # their holes too near the post's 4.22 mm hole
        ns = clip_silk(mb, x, y, PAD_D / 2 + 0.25)
        fp = post_footprint(mb, f'MP{k}', x, y)
        lib = os.path.join(out, 'ecu_mb.pretty')
        if k == 1 and os.path.isdir(lib):                   # the footprint into the mockup's own library
            pcbnew.FootprintSave(lib, fp)
        print(f'variant {variant}: notch {edge} at {along} -> post MP{k} at ({x:.2f}, {y:.2f}); '
              f'motherboard tracks taken out: {", ".join(nets) or "none"}; {nv} GND stitching vias taken out; '
              f'{ns} silkscreen lines cut round it')
    pcbnew.ZONE_FILLER(mb).Fill(mb.Zones())
    mb.Save(os.path.join(out, f'miata_mb_8995_key{variant}.kicad_pcb'))


if __name__ == '__main__':
    main(*sys.argv[1:5])
