"""improve_route.py <in.kicad_pcb> <out.kicad_pcb> <y0> [passes] (KiCad 9): re-route each net of a strip with every other
net in place, keeping the new route only where it is better.

finish_route.py joins one net at a time, so the first nets take the clear ways and the last go round them: the result
depends on the order. Once everything is joined, this takes each signal net's copper below y0 (mm; tracks with both
ends below it, and its vias there) out, joins the net again with finish_route.py's search (the fast one), at the width
its copper there had, and keeps the new copper if it scores better (length in mm + VIA_SCORE per via) and joins as
many pieces; else the old copper goes back as it was. Planes (GND, +3V3) and the env PROTECT nets are left alone.
Runs `passes` rounds (2), longest-scoring net first. Prints each change and the totals."""
import gc
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finish_route as F   # noqa: E402

gc.disable()      # pcbnew's SWIG temporaries crash the cyclic collector under KiCad 9
mm, MM = pcbnew.ToMM, pcbnew.FromMM
VIA_SCORE = float(os.environ.get('VIA_SCORE', '3.0'))


def strip_copper(b, net, Y):
    out = []
    for t in b.GetTracks():
        if t.GetNetname() != net:
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            if t.GetPosition().y > Y:
                out.append(t)
        elif min(t.GetStart().y, t.GetEnd().y) > Y - 1:            # both ends below (a cut stub ends on y0)
            if t.GetStart().y > Y - 1 and t.GetEnd().y > Y - 1 and max(t.GetStart().y, t.GetEnd().y) > Y:
                out.append(t)
    return out


def score(objs):
    s = 0.0
    for t in objs:
        if t.Type() == pcbnew.PCB_VIA_T:
            s += VIA_SCORE
        else:
            s += mm((t.GetEnd() - t.GetStart()).EuclideanNorm())
    return s


def open_pieces(B, net):
    return sum(1 for p in B.pieces(net) if any(B.items[net][i][0] == 'p' for i in p))


def rejoin(B, net, tw):
    """join the net's pieces again at width tw; returns (joined, the new board objects): on a failure the copper the
    earlier joins added is still listed, so the caller takes it out again"""
    new = []
    for _ in range(12):
        pcs = B.pieces(net)
        with_pads = [p for p in pcs if any(B.items[net][i][0] == 'p' for i in p)]
        if len(with_pads) < 2:
            return True, new
        src = min(with_pads, key=len)
        dst = [i for p in pcs if p is not src for i in p]
        res = B.route(net, src, dst, tw=tw)
        if not res:
            return False, new
        n0 = {t.m_Uuid.AsString() for t in B.b.GetTracks()}
        B.commit(net, res)
        new += [t for t in B.b.GetTracks() if t.m_Uuid.AsString() not in n0]
    return False, new


def main(src, dst, y0, passes=2):
    B = F.Board(src)
    Y = MM(float(y0))
    B.dead = []
    nets = sorted({t.GetNetname() for t in B.b.GetTracks() if t.GetNetname() and t.GetNetname() not in F.PLANES
                   and t.GetNetname() not in F.PROTECT})
    tot0 = tot1 = 0.0
    for k in range(int(passes)):
        sc = {n: score(strip_copper(B.b, n, Y)) for n in nets}
        changed = 0
        for net in sorted(nets, key=lambda n: -sc[n]):
            old = strip_copper(B.b, net, Y)
            if not old:
                continue
            s_old = score(old)
            n_open = open_pieces(B, net)
            tw = max(mm(t.GetWidth()) for t in old if t.Type() != pcbnew.PCB_VIA_T) if any(
                t.Type() != pcbnew.PCB_VIA_T for t in old) else F.TW
            tw = max(tw, F.MINW.get(net, 0.0))
            for t in old:
                B.b.Remove(t)
                B.dead.append(t)
            B.load()
            joined, new = rejoin(B, net, round(tw, 3))
            ok = joined and open_pieces(B, net) <= n_open
            s_new = score(new) if ok else 1e9
            if ok and s_new < s_old - 0.5:
                print(f'{net}: {s_old:.1f} -> {s_new:.1f} ({sum(t.Type() == pcbnew.PCB_VIA_T for t in old)} -> '
                      f'{sum(t.Type() == pcbnew.PCB_VIA_T for t in new)} vias)', flush=True)
                tot0 += s_old
                tot1 += s_new
                changed += 1
                continue
            for t in new:
                B.b.Remove(t)
                B.dead.append(t)
            for t in old:
                B.b.Add(t)
            B.load()
        print(f'pass {k + 1}: {changed} nets re-routed better', flush=True)
        if not changed:
            break
    pcbnew.ZONE_FILLER(B.b).Fill(B.b.Zones())
    B.b.Save(dst)
    print(f'improve_route: score {tot0:.0f} -> {tot1:.0f} over the nets changed', flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:5])
