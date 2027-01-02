#!/usr/bin/env python3
"""The list "Different from 1996-97" of viewer/car.html: a click on each entry, in every model year. After it the pieces of the entry are shown alone, and if they belong to an option that was off, the option is on.
   python3 scripts/test_changes.py [--page FOLDER_WITH_car.html] [year ...]      Needs playwright with chromium"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[1:]; W = os.path.abspath(a.pop(a.index('--page') + 1)) if '--page' in a else R + '/viewer'; bad = []
def ok(what, x, more=''): print('ok  ' if x else 'BAD ', what, more, flush=True); x or bad.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 128; srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=os.path.dirname(W))); threading.Thread(target=srv.serve_forever, daemon=True).start(); Y = json.load(open(W + '/car/years.json'))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for y in [x for x in a if x != '--page'] or list(Y['years']):
        err = []; g = b.new_page(viewport={'width': 900, 'height': 560}); g.set_default_timeout(200000); g.on('pageerror', lambda e: err.append(str(e)[:200])); g.goto(f'http://127.0.0.1:{srv.server_port}/{os.path.basename(W)}/car.html?refine=0&load=none&year={y}'); g.wait_for_function("window.car&&car.ready&&document.querySelector('#p-year')", polling=300)
        L = json.load(open(f'{W}/car/y{y}/index.json'))['changes']; n = few = none = 0; on = []
        for k, c in enumerate(L):
            ids = g.evaluate('l => l.filter(i => car.ID.has(i))', c['parts']); there = g.evaluate('k => !!document.querySelector(`#p-year [data-show="${k}"]`)', k)
            if there != bool(ids): ok(f"{y}: {c['t']}: a button only where there are pieces", False)
            if not ids: none += 1; continue
            g.evaluate('k => { for (const o of car.OPTS) if (!o[3] && car.mode[o[0]]) car.setOpt(o[0], false); window.want_ = null; document.querySelector(`#p-year [data-show="${k}"]`).click(); }', k)
            try: g.wait_for_function('l => car.v.only?.size === new Set(l).size && l.every(i => car.v.only.has(car.ID.get(i))) && l.some(i => car.g.mode[car.ID.get(i)] === 1)', arg=ids, polling=100, timeout=60000)
            except Exception: pass
            s = g.evaluate('l => ({only: car.v.only?.size, seen: l.filter(i => car.g.mode[car.ID.get(i)] === 1).length, away: l.filter(i => car.optHides(car.ID.get(i))), off: l.filter(i => car.optHides(car.ID.get(i)) && car.OPTS.some(o => o[2].test(i))), on: car.OPTS.filter(o => !o[3] && car.mode[o[0]]).map(o => o[0])})', ids); n += 1; few += s['seen'] < len(ids); on += [f"{c['t']} ({', '.join(s['on'])})"] * bool(s['on'])
            if not s['seen'] or s['only'] != len(ids): ok(f"{y}: {c['t']}: its pieces are shown", False, f"{s['seen']} of {len(ids)}, put away: {s['away'][:4]}")
            elif s['off']: ok(f"{y}: {c['t']}: its option is on", False, f"still put away: {s['off'][:4]}")
            elif s['seen'] < len(ids): print(f"     {y}: {c['t']}: {s['seen']} of {len(ids)} shown, the others make room for the option: {s['away'][:3]}")
        ok(f'{y}: {n} entries clicked, {none} without pieces', n > 0, 'switch an option on: ' + ', '.join(on) if on else ''); ok(f'{y}: no errors on the page', not err, '; '.join(err[:3])); g.close()
    b.close()
print('\n' + ('BAD: ' + ', '.join(bad) if bad else 'all right')); sys.exit(bool(bad))
