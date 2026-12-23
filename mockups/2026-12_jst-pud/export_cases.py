"""export_cases.py <out folder>: the six mockup cases as they sit round the board, for scene.py (CadQuery).
<case>/<piece>.stl in place, <case>/open.stl the shell with its roof sliced off, <case>/cut.stl the sliced face, and dims.json"""
import json, os, sys
import cadquery as cq
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'case'))
import case as C
OUT = sys.argv[1]; dims = {}
for n in sys.argv[2:] or [k for k, v in C.SPECS.items() if v.get('mockup')]:
    c = C.Case(n); d = os.path.join(OUT, n); os.makedirs(d, exist_ok=True); P = c.parts()
    put = lambda s, k: cq.exporters.export(s, os.path.join(d, k + '.stl'), tolerance=.03, angularTolerance=.12)
    for k, p in P.items():
        put(p, k)
    body = P['frame' if c.frame else 'shell']
    if not c.frame:
        put(body.intersect(C.box(c.x0 - 5, c.x1 + 5, c.y0 - 5, c.y1 + 5, -20, c.top - 2.2)), 'open')
    json.dump(dict(frame=c.frame, x0=c.x0, x1=c.x1, y0=c.y0, y1=c.y1, top=c.top, roof=c.roof, lid_at=c.lid_at, board_at=c.board_at, spec={k: v for k, v in c.s.items()}),
              open(os.path.join(d, 'dims.json'), 'w')); print(n)
