"""daughter_rev15.py <daughterboard.kicad_pcb (KiCad 7), rev 0.14> <out.kicad_pcb>

Change order to daughterboard rev 0.15: a half-moon notch (radius 3.3 mm) in the middle of the right edge. The
motherboard's diode D5 (motherboards rev 0.21 / 0.17 / 0.18) stands in it, so the module cannot sit down on its lands
turned 180 degrees (mockups/2026-12_module-key). Ground stitching vias and their stubs too near the new edge go, and the
planes are filled again; no signal track, part or pad is touched, so nothing has to be routed again (it asserts this).
Run with KiCad 7's python. Afterwards: design.REV, reexport.sh daughter."""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mockup_key as K   # noqa: E402


def signals(b):
    return sorted((t.GetNetname(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y)
                  for t in b.GetTracks() if t.GetNetname() != 'GND')


def main(src, dst):
    K.check_geometry()
    b = pcbnew.LoadBoard(src)
    before = signals(b)
    K.cut_notch(b)
    nv, nt = K.drop_gnd_vias(b, K.EDGE_X, K.MID_Y, K.NOTCH_R + 0.6)
    assert signals(b) == before
    for t in b.GetTracks():                       # every other net's copper keeps clear of the notch by itself
        if t.GetNetname() != 'GND':
            s, e = t.GetStart(), t.GetEnd()
            d = K.seg_dist_rect(*(pcbnew.ToMM(v) for v in (s.x, s.y, e.x, e.y)), K.EDGE_X, K.MID_Y, K.EDGE_X, K.MID_Y)
            assert d - pcbnew.ToMM(t.GetWidth()) / 2 > K.NOTCH_R + 0.3, (t.GetNetname(), d)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(dst)
    print(f'notch r {K.NOTCH_R} at ({K.EDGE_X}, {K.MID_Y}); {nv} GND stitching vias and {nt} GND stubs taken out; '
          f'{len(before)} signal tracks and vias unchanged')


if __name__ == '__main__':
    main(*sys.argv[1:3])
