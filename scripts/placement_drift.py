"""Where a released board's parts sit against where the design scripts place them.

The released boards are the source of truth: after the from-scratch build (daughter_make.sh / mb_make.sh) they went
through change orders (castellate_daughter.sh, castellate_mb.sh, via_out_of_pad.py + backport_copper.py, ...) that
moved parts on the finished board. This lists every part whose position on the released board differs from the
placement the build scripts would give it, so that a from-scratch build is not mistaken for the released board, and
a placement edit can be carried back by hand when one is wanted.

usage: placement_drift.py daughter | <year module> [board.kicad_pcb]   (pcbnew, KiCad 7 or 9)
       placement_drift.py all          every released board, one summary line each
Exits 0; prints the drift (position in board mm, from the board origin at (100, 50) in the KiCad sheet).
"""
import importlib, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OX, OY = 100.0, 50.0
TOL = 0.05     # mm
BOARDS = {
    'daughter': 'daughterboard/miata_ecu_daughter.kicad_pcb',
    'mb_na6': 'motherboards/1989-95/miata_mb_8995.kicad_pcb',
    'mb_na96': 'motherboards/1996-97/miata_mb_9697.kicad_pcb',
    'mb_nb1': 'motherboards/1999-2000/miata_mb_9900.kicad_pcb',
    'mb_nb2': 'motherboards/2001-05/miata_mb_0105.kicad_pcb',
}


def mm(v):
    return pcbnew.ToMM(v)


def designed(which):
    """ref -> ('at', x, y, rot) or ('centre', cx, cy, rot), as the build script places it (board mm)."""
    os.chdir(os.path.join(ROOT, 'scripts'))
    if which == 'daughter':
        from placement import PLACE
        return {r: ('at', p[0], p[1], p[2]) for r, p in PLACE.items()}
    M = importlib.import_module(which)
    refs = {p['ref'] for p in M.build_parts()}
    out = {}
    for r, p in M.placement().items():
        if r not in refs:       # another year's part (the placement covers every year of the module's family)
            continue
        out[r] = ('centre', p[1], p[2], p[3]) if p[0] == 'centre' else ('at', p[0], p[1], p[2])
    return out


def courtyard_centre(fp):
    if hasattr(fp, 'BuildCourtyardCaches'):
        fp.BuildCourtyardCaches()
    for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        c = fp.GetCourtyard(layer)
        if c.OutlineCount():
            bb = c.BBox()
            return mm(bb.Centre().x) - OX, mm(bb.Centre().y) - OY
    bb = fp.GetBoundingBox(False, False)
    return mm(bb.Centre().x) - OX, mm(bb.Centre().y) - OY


def drift(which, path):
    want = designed(which)
    board = pcbnew.LoadBoard(path)
    rows, seen = [], set()
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        seen.add(ref)
        if ref not in want:
            rows.append((ref, 'not placed by the script', None))
            continue
        kind, x, y, rot = want[ref]
        if kind == 'centre':
            bx, by = courtyard_centre(fp)
        else:
            bx, by = mm(fp.GetPosition().x) - OX, mm(fp.GetPosition().y) - OY
        d = math.hypot(bx - x, by - y)
        brot = fp.GetOrientationDegrees()
        if fp.IsFlipped():      # the build scripts give a bottom part's angle as seen from the top
            brot = 180 - brot
        turned = abs((brot - rot + 180) % 360 - 180) > 0.5
        if d > TOL or turned:
            rows.append((ref, f'({x:.2f}, {y:.2f}, {rot:g}) -> ({bx:.2f}, {by:.2f}, {brot:g}) {kind}', max(d, 0.001)))
    for ref in sorted(set(want) - seen):
        if not ref.startswith(('H', 'FID', 'G', 'LOGO')):
            rows.append((ref, 'placed by the script, not on the board', None))
    return rows, len(want)


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    todo = BOARDS if arg == 'all' else {arg: sys.argv[2] if len(sys.argv) > 2 else BOARDS[arg]}
    for which, path in todo.items():
        rows, n = drift(which, os.path.join(ROOT, path) if not os.path.isabs(path) else path)
        moved = [r for r in rows if r[2] is not None]
        print(f'{which}: {len(moved)} of {n} parts moved since the build script placed them'
              + (f' (largest {max(r[2] for r in moved):.1f} mm)' if moved else '')
              + f', {len(rows) - len(moved)} on one side only')
        if arg != 'all':
            for ref, what, d in sorted(rows, key=lambda r: -(r[2] or 1e9)):
                print(f'  {ref:8s} {what}' + (f'  {d:.2f} mm' if d else ''))


if __name__ == '__main__':
    main()
