"""pad_room.py <in.kicad_pcb> <out.kicad_pcb> <notrack.txt> {LAYER x0 y0 x1 y1 | REF.PAD:LAYER} ... (KiCad 9):
make room in the pour round a pad whose thermal spokes other nets' tracks box in (a starved thermal no short ground
track can fix, as a header pin with a track hugging its row).

Every track and via of another net (not GND) whose copper comes into a rectangle (mm) on LAYER is taken out (a via:
on either layer); the rectangle is appended to notrack.txt as "LAYER x0 y0 x1 y1" and the nets cut to
notrack.txt.nets, one a line. finish_route.py, run next with NOTRACK=notrack.txt, joins the cut nets again round it,
finish_route.py --trim <those nets> takes off the stubs of their old way the new join leaves dangling, and the ground
pour then fills the room. REF.PAD:LAYER stands for the square ROOM (mm, env, 1.6) either side of that pad's centre
on that layer. Prints what came out."""
import gc
import os
import sys

import pcbnew
from shapely.geometry import LineString, Point, box

gc.disable()      # pcbnew's SWIG temporaries crash the cyclic collector under KiCad 9
mm = pcbnew.ToMM
KEEP = ('GND',)
ROOM = float(os.environ.get('ROOM', '1.6'))


def expand(b, args):
    """the arguments as (layer name, x0, y0, x1, y1) strings, a REF.PAD:LAYER as the square round that pad"""
    out, k = [], 0
    while k < len(args):
        if ':' in args[k]:
            ref_pad, lname = args[k].split(':')
            ref, num = ref_pad.split('.')
            pad = next(p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == num)
            x, y = mm(pad.GetPosition().x), mm(pad.GetPosition().y)
            out.append((lname, *(f'{v:.2f}' for v in (x - ROOM, y - ROOM, x + ROOM, y + ROOM))))
            k += 1
        else:
            out.append(tuple(args[k:k + 5]))
            k += 5
    return out


def main(src, dst, listing, *rects):
    b = pcbnew.LoadBoard(src)
    dead, cut = [], set()
    with open(listing, 'a') as out:
        for lname, *xy in expand(b, rects):
            r = box(*map(float, xy))
            layer = b.GetLayerID(lname)
            gone = {}
            for t in list(b.GetTracks()):
                if t.GetNetname() in KEEP:
                    continue
                if t.Type() == pcbnew.PCB_VIA_T:
                    g = Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(mm(t.GetWidth()) / 2)
                elif t.GetLayer() == layer:
                    g = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)),
                                    (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth()) / 2)
                else:
                    continue
                if g.intersects(r):
                    gone[t.GetNetname()] = gone.get(t.GetNetname(), 0) + 1
                    b.Remove(t)
                    dead.append(t)
            cut |= set(gone)
            out.write(f'{lname} {" ".join(xy)}\n')
            print(f'pad_room {lname} {" ".join(xy)}: took out '
                  + (', '.join(f'{n} ({c})' for n, c in sorted(gone.items())) or 'nothing'), flush=True)
    with open(listing + '.nets', 'a') as out:
        out.writelines(f'{n}\n' for n in sorted(cut))
    b.Save(dst)


if __name__ == '__main__':
    main(*sys.argv[1:])
