"""daughter_rev17.py four <rev 0.16 .kicad_pcb (KiCad 7)> <out.kicad_pcb (KiCad 7)>
daughter_rev17.py strip <four.kicad_pcb> <out.kicad_pcb> <nets file to write>
daughter_rev17.py fill <routed.kicad_pcb> <out.kicad_pcb>

Change order to daughterboard rev 0.17 (scripts/daughter_rev17.sh runs it all): four layers instead of six.
  F.Cu signals / In1.Cu ground / In2.Cu +3V3 / B.Cu signals. The two inner signal layers of rev 0.10 to 0.16 are gone.
`four` takes them out of the file: their tracks and pours; the +3V3 plane moves from In4 to In2.
`strip` readies the board for the router. What stays, locked: every ground and +3V3 pad's own stub and via, the drivers' and
clamps' copper with its vias, the buck converter's switch node, the wideband heater, and short tracks that were on the outer
layers anyway. Everything else is routed again. The ground stitching vias come off and are set again after it.
`fill` fills the planes. pcbnew 9 for the last two."""
import collections
import re
import sys

STAYS = {'GND', '+3V3', 'HTR_GND', 'LSU_HTR_N', '/Power/BUCK_SW'}
SHORT = 8.0                     # mm: a net up to this long, all on the outer layers, keeps its tracks
HOT = ('U2', 'U3', 'U4', 'U14')         # regulators: the ground vias round them carry their heat


def four(src, dst):
    import board_color
    lines, out, gone, i = open(src).read().split('\n'), [], collections.Counter(), 0
    while i < len(lines):
        if lines[i].startswith(('  (segment ', '  (zone ')):
            j, depth = i, 0
            while True:
                depth += lines[j].count('(') - lines[j].count(')')
                if depth == 0:
                    break
                j += 1
            block = lines[i:j + 1]
            layer = re.search(r'\(layers? "?([\w.]+)', block[0])[1]
            i = j + 1
            if layer == 'In4.Cu':
                assert '"+3V3"' in block[0]
                block = [l.replace('In4.Cu', 'In2.Cu') for l in block]
            elif layer in ('In2.Cu', 'In3.Cu'):
                gone[block[0].split()[0][1:]] += 1
                continue
            out += block
            continue
        out.append(lines[i]); i += 1
    t = '\n'.join(out)
    t, n = re.subn(r'    \([34] "In[34]\.Cu" signal\)\n', '', t)
    assert n == 2
    colour = re.search(r'"F\.Mask" \(type "[^"]*"\) \(color "([^"]*)"', t)[1]
    new = board_color.stackup(['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'], colour).replace('(copper_finish "None")', '(copper_finish "HAL lead-free")')
    t, n = re.subn(r'    \(stackup\n.*?\n    \)\n', lambda m: new, t, flags=re.S)
    assert n == 1 and 'In3.Cu' not in t and 'In4.Cu' not in t
    open(dst, 'w').write(t)
    print(f'four layers: {gone["segment"]} inner tracks and {gone["zone"]} inner pours taken out')


def strip(src, dst, nets):
    import os
    import pcbnew
    b, mm = pcbnew.LoadBoard(src), pcbnew.ToMM
    six = pcbnew.LoadBoard(os.environ['SIX'])                   # rev 0.16: which nets used the inner layers, how wide each is
    inner, total, width = set(), collections.Counter(), collections.defaultdict(collections.Counter)
    for t in six.GetTracks():
        if t.GetClass() != 'PCB_VIA':
            n, l = t.GetNetname(), mm(t.GetLength())
            total[n] += l
            width[n][round(mm(t.GetWidth()), 2)] += l
            if six.GetLayerName(t.GetLayer()).startswith('In'):
                inner.add(n)
    ends = {(p.x, p.y) for t in b.GetTracks() if t.GetClass() != 'PCB_VIA' for p in (t.GetStart(), t.GetEnd())}
    stays = STAYS | {z.GetNetname() for z in b.Zones() if z.GetNetname() != 'VBAT_IN'}
    again = {n for n in total if n in inner or n not in stays and total[n] > SHORT}
    hot = [f.GetPosition() for f in b.GetFootprints() if f.GetReference() in HOT]
    clamps = [z.GetBoundingBox() for z in b.Zones() if z.GetNetname() == 'VBAT_IN']
    stitch = 0
    for t in list(b.GetTracks()):
        n, p, via = t.GetNetname(), t.GetPosition(), t.GetClass() == 'PCB_VIA'
        if via and n == 'VBAT_IN' and any(c.Contains(p) for c in clamps):
            t.SetLocked(True)
        elif n in again:
            b.Delete(t)
        elif via and n == 'GND' and (p.x, p.y) not in ends and min((p - h).EuclideanNorm() for h in hot) > pcbnew.FromMM(5):
            b.Delete(t)
            stitch += 1
        else:
            t.SetLocked(True)
    for z in b.Zones():
        z.UnFill()
    b.BuildConnectivity()
    b.Save(dst)
    with open(nets, 'w') as f:
        for n, c in width.items():
            w = max(c.items(), key=lambda i: i[1])[0]
            if n not in ('GND', '+3V3') and w >= .3:
                f.write(f'{n} width={w}\n')
    print(f'{len(again)} of {len(total)} nets to route again; {stitch} stitching vias off')


def fill(src, dst):
    import pcbnew
    b = pcbnew.LoadBoard(src)
    for t in b.GetTracks():
        t.SetLocked(False)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(dst)


if __name__ == '__main__':
    {'four': four, 'strip': strip, 'fill': fill}[sys.argv[1]](*sys.argv[2:])
