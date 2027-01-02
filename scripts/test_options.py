#!/usr/bin/env python3
"""Options of viewer/car.html (fog lights, steel wheels, hard top ..): in every model year each option is switched on and off. On: its own pieces are there and every piece it stands in for (`for` in car3d/info) is gone;
   off: the other way round. And every pair of them, one switched on after the other: never two options on the car that stand in for the same piece. python3 scripts/test_options.py [--page FOLDER_WITH_car.html] [year ...]      Needs playwright with chromium"""
import functools, http.server, json, os, sys, threading
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + '/car3d'); import pack_years as PY
from playwright.sync_api import sync_playwright
a = sys.argv[1:]; W = os.path.abspath(a.pop(a.index('--page') + 1)) if '--page' in a else R + '/viewer'; bad = []
def ok(what, x, more=''): print('ok  ' if x else 'BAD ', what, more, flush=True); x or bad.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 128; srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=os.path.dirname(W))); threading.Thread(target=srv.serve_forever, daemon=True).start()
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
        m = g.evaluate("""F => { const {P, ID, OPTS, mode, optHides, setOpt} = car, L = OPTS.filter(o => !o[3] && P.some(p => OPTS.find(q => q[2].test(p.i)) === o)), bad = [], off = []; let n = 0; const at = new Map();
          P.forEach((p, i) => { const o = OPTS.find(o => o[2].test(p.i)); if (o) for (const f of F[p.i] || []) if (ID.has(f)) (at.get(f) || at.set(f, []).get(f)).push([o[0], i]); });
          for (const a of L) for (const b of L) { if (a === b) continue; n++; for (const o of L) mode[o[0]] = false; setOpt(a[0], true); setOpt(b[0], true); if (!mode[b[0]]) bad.push(`${b[0]} does not come on after ${a[0]}`);
            const two = [...at].filter(([, l]) => new Set(l.filter(([, i]) => !optHides(i)).map(x => x[0])).size > 1).map(x => x[0]), need = [...at.values()].some(l => l.some(x => x[0] === a[0]) && l.some(x => x[0] === b[0]));
            if (two.length) bad.push(`${a[0]} and ${b[0]} both in place of ${two.slice(0, 3)}`); if (!need !== !!mode[a[0]]) bad.push(`${a[0]} ${need ? 'stays' : 'goes'} when ${b[0]} comes on`); if (need && a[0] < b[0]) off.push(a[0] + '/' + b[0]); }
          for (const o of L) mode[o[0]] = false; return {n, bad, off}; }""", F); ok(f"{y}: {m['n']} pairs of options, never two in one place", not m['bad'], '; '.join(m['bad'][:4]) or ('exclude each other: ' + ', '.join(m['off']) if m['off'] else ''))
        g.close()
    b.close()
print('\n' + ('BAD: ' + ', '.join(bad) if bad else 'all right')); sys.exit(bool(bad))
