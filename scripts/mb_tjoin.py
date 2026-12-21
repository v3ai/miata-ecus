"""mb_tjoin.py <in.kicad_pcb> <out.kicad_pcb>

Tidies the router's short T-joints. Where a track meets the middle of another track of its net 0.1 mm off the lattice,
the router joins the two with a segment shorter than the track is wide and leaves the through track in one piece.
KiCad's design-rule check then reports that short segment as a track with an unconnected end, although the copper is
joined: it counts a short segment as joined to a track only at the end nearer one of that track's ends. This cuts the
through track in two at the joint, so both pieces end there. No copper moves or changes; the board gets one more
segment per joint. KiCad 7's python (pcbnew).
"""
import math
import sys

import pcbnew


def main(src, dst):
    b = pcbnew.LoadBoard(src)
    segs = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
    n = 0
    for t in [t for t in segs if t.GetLength() < t.GetWidth()]:
        for e in (t.GetStart(), t.GetEnd()):
            for u in segs:
                if u is t or u.GetNetCode() != t.GetNetCode() or u.GetLayer() != t.GetLayer():
                    continue
                a, c = u.GetStart(), u.GetEnd()
                dx, dy = c.x - a.x, c.y - a.y
                if (e.x - a.x) * dy - (e.y - a.y) * dx != 0:                      # not on u's centre line
                    continue
                if min(math.hypot(e.x - a.x, e.y - a.y), math.hypot(e.x - c.x, e.y - c.y)) <= u.GetWidth():
                    continue                                                     # at or near an end of u: a plain joint
                if not 0 < (e.x - a.x) * dx + (e.y - a.y) * dy < dx * dx + dy * dy:
                    continue
                v = pcbnew.PCB_TRACK(b)
                v.SetStart(pcbnew.VECTOR2I(e.x, e.y)); v.SetEnd(c); v.SetWidth(u.GetWidth()); v.SetLayer(u.GetLayer())
                v.SetNetCode(u.GetNetCode())
                b.Add(v)
                u.SetEnd(pcbnew.VECTOR2I(e.x, e.y))
                segs.append(v)
                n += 1
                print(f'{u.GetNetname().split("/")[-1]} on {b.GetLayerName(u.GetLayer())}: cut at {e.x / 1e6:.3f}, {e.y / 1e6:.3f}')
                break
    b.Save(dst)
    print(f'mb_tjoin: {n} short T-joints')


if __name__ == '__main__':
    main(*sys.argv[1:3])
