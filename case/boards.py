"""boards.py: writes boards.json, everything case.py needs to know about the boards (KiCad 7's python).

  python3 case/boards.py [folder with the ordered boards' parts files]

outline, screw holes and part boxes in mm from the board's top left corner (seen from the component side, harness header at the top), y down,
z up from the underside of the board. The boxes are the ones the 3D viewer uses (viewer/pcb3d.py: <prefix>parts.json); the ordered boards'
files are not in the repository, so without the folder their entries in boards.json stay as they are.
"""
import json, os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); OLD = 'ordered-boards/2026-11/motherboards/'
BOARDS = {'new-1989-95': ('boards/mother/1989-95/miata_mb_8995.kicad_pcb', 'mb8995_'), 'new-1996-97': ('boards/mother/1996-97/miata_mb_9697.kicad_pcb', 'mb9697_'),
          'new-1999-2000': ('boards/mother/1999-2000/miata_mb_9900.kicad_pcb', 'mb9900_'), 'new-2001-05': ('boards/mother/2001-05/miata_mb_0105.kicad_pcb', 'mb0105_'),
          'ordered-1989-93': (OLD + '1989-93/miata_mb_8993.kicad_pcb', 'o8993_'), 'ordered-1996-97': (OLD + '1996-97/miata_mb_9697.kicad_pcb', 'o9697_'),
          'ordered-1999-2000': (OLD + '1999-2000/miata_mb_9900.kicad_pcb', 'o9900_'), 'ordered-2001-05': (OLD + '2001-05/miata_mb_0105.kicad_pcb', 'o0105_')}
DAUGHTER = {'new': ('boards/daughter/miata_ecu_daughter.kicad_pcb', ''), 'ordered': ('ordered-boards/2026-11/daughterboard/miata_ecu_daughter.kicad_pcb', 'od_')}
mm = pcbnew.ToMM


def parts(folder, pre, x0, y0):
    """the viewer's boxes, from its frame (centred, y up) to the board's"""
    d = json.load(open(os.path.join(folder, pre + 'parts.json'))); cx, cy = d['centre'][0] + 100 - x0, d['centre'][1] + 50 - y0
    return {p['ref']: [round(v, 2) for v in (p['box'][0] + cx, p['box'][2] + cy, p['box'][1], p['box'][3] + cx, p['box'][5] + cy, p['box'][4])] for p in d['parts']}


def main(folder):
    path = os.path.join(HERE, 'boards.json'); out = json.load(open(path)) if os.path.exists(path) else {}
    for key, (f, pre) in list(BOARDS.items()) + [('daughterboard-' + k, v) for k, v in DAUGHTER.items()]:
        src = folder if 'ordered' in key else os.path.join(ROOT, 'viewer')
        if not src:
            continue
        b = pcbnew.LoadBoard(os.path.join(ROOT, f)); s = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(s); o = s.Outline(0)
        P = [(mm(o.CPoint(i).x), mm(o.CPoint(i).y)) for i in range(o.PointCount())]; x0, y0 = min(p[0] for p in P), min(p[1] for p in P)
        F = {fp.GetReference(): fp for fp in b.GetFootprints()}
        at = lambda r: [round(mm(F[r].GetPosition().x) - x0, 2), round(mm(F[r].GetPosition().y) - y0, 2)]
        e = dict(file=f, size=[round(max(p[k] for p in P) - (x0, y0)[k], 2) for k in (0, 1)], outline=[[round(x - x0, 3), round(y - y0, 3)] for x, y in P],
                 holes={r: at(r) for r in sorted(F) if r[0] == 'H' and r[1:].isdigit()}, parts=parts(src, pre, x0, y0))
        if 'J1' in F and 'TE_' in F['J1'].GetFPIDAsString():
            pads = [p for p in F['J1'].Pads() if p.GetNumber()]; X = [mm(p.GetPosition().x) - x0 for p in pads]
            e['header'] = dict(type=F['J1'].GetFPIDAsString().split(':')[-1], pads_x=[round(min(X), 2), round(max(X), 2)], y=at('J1')[1])
            e['row1'] = [round(min(mm(p.GetPosition().x) for p in F['JD1'].Pads()) - x0, 2), round(at('JD1')[1], 2)]
        else:
            J = F['J1']; e['row1'] = [round(min(mm(p.GetPosition().x) for p in J.Pads()) - x0, 2), round(at('J1')[1], 2)]
        if key.startswith('new') and 'J2' in e['parts']:
            e['parts']['J2'][5] = 10.5                                           # JST PUD: 8.5 mm and the plug's 0.4 mm lip (JST's drawing); the viewer's box was lower
        out[key] = e; print(key, e['size'], e['holes'], len(e['parts']), e.get('header'), e['row1'])
    json.dump(out, open(path, 'w'), separators=(',', ':'))


main(sys.argv[1] if len(sys.argv) > 1 else None)
