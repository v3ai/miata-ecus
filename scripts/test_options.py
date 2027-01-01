#!/usr/bin/env python3
"""Options of viewer/car.html (fog lights, steel wheels, hard top ..): in every model year each option is switched on and off. On: its own pieces are there and every piece it stands in for (`for` in car3d/info) is gone;
   off: the other way round. python3 scripts/test_options.py [--page FOLDER_WITH_car.html] [year ...]      Needs playwright with chromium"""
import functools, http.server, json, os, sys, threading
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + '/car3d'); import pack_years as PY
from playwright.sync_api import sync_playwright
a = sys.argv[1:]; W = os.path.abspath(a.pop(a.index('--page') + 1)) if '--page' in a else R + '/viewer'; bad = []
def ok(what, x, more=''): print('ok  ' if x else 'BAD ', what, more, flush=True); x or bad.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=os.path.dirname(W))); threading.Thread(target=srv.serve_forever, daemon=True).start()
Y = json.load(open(W + '/car/years.json')); base = str(Y['base'][0]); S = [s['k'] for s in json.load(open(W + '/car/parts.json'))['systems']]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for y in [x for x in a if x != '--page'] or [base, *Y['years']]:
        g = b.new_page(viewport={'width': 900, 'height': 560}); g.set_default_timeout(200000); g.goto(f'http://127.0.0.1:{srv.server_port}/{os.path.basename(W)}/car.html?refine=0&load=none' + (f'&year={y}' if y != base else '')); g.wait_for_function('window.car&&car.ready', polling=300)
        F = {}
        for s in S:
            for i, r in PY.info(s, int(y) if y.isdigit() else y)[0].items():
                if r.get('for'): F[i] = [r['for']] if isinstance(r['for'], str) else r['for']
        n = g.evaluate("""F => { const {P, ID, OPTS, mode, optHides} = car, out = []; for (const o of OPTS) mode[o[0]] = false; const own = new Map(OPTS.map(o => [o[0], []])), seen = new Set();
          P.forEach((p, i) => { const o = OPTS.find(o => o[2].test(p.i)); if (o) { own.get(o[0]).push(i); seen.add(i); } });
          for (const [k, L] of own) { if (!L.length) continue; const gone = [...new Set(L.flatMap(i => F[P[i].i] || []))].filter(i => ID.has(i)).map(i => ID.get(i)), e = {k, own: L.length, gone: gone.length, bad: []};
            for (const i of L) if (!optHides(i)) e.bad.push('off, still there: ' + P[i].i); for (const i of gone) if (!seen.has(i) && optHides(i)) e.bad.push('off, missing: ' + P[i].i);
            mode[k] = true; for (const i of L) if (optHides(i)) e.bad.push('on, missing: ' + P[i].i); for (const i of gone) if (!optHides(i)) e.bad.push('on, still there: ' + P[i].i); mode[k] = false; out.push(e); } return out; }""", F)
        for e in n: ok(f"{y}: {e['k']}: {e['own']} pieces, in place of {e['gone']}", not e['bad'], f"{len(e['bad'])}: " + '; '.join(e['bad'][:4]) if e['bad'] else '')
        g.close()
    b.close()
print('\n' + ('BAD: ' + ', '.join(bad) if bad else 'all right')); sys.exit(bool(bad))
