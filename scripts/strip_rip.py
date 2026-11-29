"""strip_rip.py <in.kicad_pcb> <out.kicad_pcb> <y0> [stitch.txt] (KiCad 9): clear the copper below y0 so a strip can be routed afresh.

A change order that moves many parts within one strip of the board (motherboard rev 0.20 / 0.16: the bottom edge)
leaves the old routing there in pieces, and joining the pieces one by one (finish_route.py) ends in long detours and
pads boxed in by stubs. This removes every track and via below y0 (mm, board coordinates, y down) except the ground
vias with a track on them (a pad's stub to the pour). The plain ground stitching vias (the grid tying the two pours
together, laid after routing in the first place) go too, else they are a field of obstacles on both layers: their
places are written to stitch.txt, and restitch.py puts them back where they still fit once the strip is routed. A track that crosses y0 is cut at it, so the copper above stays where it was
and ends in a stub on the line; finish_route.py then joins each net from its stubs and pads, and tidy_dangling.py
trims what no join used. Prints what it removed and cut."""
import gc
import sys

import pcbnew

gc.disable()      # pcbnew's SWIG temporaries crash the cyclic collector under KiCad 9

MM, mm = pcbnew.FromMM, pcbnew.ToMM


def main(src, dst, y0, listing=None):
    b = pcbnew.LoadBoard(src)
    Y = MM(y0)
    gone, cut, stitch = [], 0, []
    ends = {(t.GetStart().x, t.GetStart().y) for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetname() == 'GND'}
    ends |= {(t.GetEnd().x, t.GetEnd().y) for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetname() == 'GND'}
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            q = t.GetPosition()
            if q.y > Y and t.GetNetname() != 'GND':
                gone.append(t)
            elif q.y > Y and listing and (q.x, q.y) not in ends:
                gone.append(t)
                stitch.append((mm(q.x), mm(q.y)))
            continue
        assert t.Type() == pcbnew.PCB_TRACE_T, 'arc tracks are not handled'
        s, e = t.GetStart(), t.GetEnd()
        if s.y > Y and e.y > Y:
            gone.append(t)
        elif s.y > Y or e.y > Y:
            a, c = (s, e) if s.y <= Y else (e, s)          # a above the line, c below
            f = (Y - a.y) / (c.y - a.y)
            p = pcbnew.VECTOR2I(int(round(a.x + f * (c.x - a.x))), Y)
            t.SetStart(a)
            t.SetEnd(p)
            cut += 1
    nets = sorted({t.GetNetname() for t in gone})
    if listing:
        with open(listing, 'w') as f:
            f.writelines(f'{x:.4f} {y:.4f}\n' for x, y in stitch)
    for t in gone:
        b.Remove(t)
    filler = pcbnew.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    b.Save(dst)
    print(f'below y {y0}: {len(gone)} tracks and vias removed ({len(stitch)} ground stitching vias), {cut} cut at the '
          f'line; nets: {", ".join(nets)}', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]), *sys.argv[4:5])
