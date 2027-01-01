#!/usr/bin/env python3
"""Opens viewer/car.html the way a telephone does and waits until the whole car is there: every system, every piece, no errors, and something to see behind an open door and hood.
   python3 scripts/test_car_phone.py [--viewer folder, default viewer] [years, default 1996 2001]      needs playwright with chromium; runs without a graphics card"""
import argparse, functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = argparse.ArgumentParser(); A.add_argument('years', nargs='*'); A.add_argument('--viewer', default=R + '/viewer'); A = A.parse_args(); bad = []
def ok(what, x, more=''): print('ok  ' if x else 'BAD ', what, more, flush=True); x or bad.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=A.viewer)); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for y in A.years or ['1996', '2001']:
        errs = []; c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, reduced_motion='reduce'); g = c.new_page(); g.set_default_timeout(900000)
        g.on('console', lambda m: m.type == 'error' and 'favicon' not in str(m.location) and errs.append(m.text[:200])); g.on('pageerror', lambda e: errs.append(str(e)[:300]))
        g.goto(f'http://127.0.0.1:{srv.server_port}/car.html?refine=0&year={y}'); g.wait_for_function('window.car&&car.ready', polling=300); g.wait_for_function('car.whole', polling=300)
        miss = g.evaluate("car.SYS.filter(s=>s.state!==2).map(s=>s.k)"); ok(f'{y} phone: every system is there', not miss, str(miss)); n = g.evaluate("car.P.filter((p,i)=>!car.loaded[i]).map(p=>p.i)"); ok(f'{y} phone: every piece is there', not n, f'{len(n)} missing, {n[:5]}' if n else '')
        q = g.evaluate("""() => { const f = document.getElementById('find'), look = t => { f.value = t; f.dispatchEvent(new Event('input')); return [...document.querySelectorAll('#tree [data-go]')].map(b => car.P[+b.dataset.go].i); }; const ours = look('el_our'), known = look('computer'); look(''); return [ours, known.length]; }""")
        ok(f'{y} phone: the list of parts has only stock pieces', not q[0] and q[1] > 0, str(q))
        g.evaluate("for(const k of ['door_l','hood'])car.want[k]=1"); g.wait_for_timeout(1500); seen = g.evaluate("['cabin','trim','head','intake'].map(k=>[k,car.P.filter((p,i)=>car.SYS[p.s].k===k&&car.g.mode[i]).length])"); ok(f'{y} phone: inside and engine are shown', all(x[1] for x in seen), str(seen))
        ok(f'{y} phone: nothing wider than the screen', g.evaluate('document.documentElement.scrollWidth') <= 390); ok(f'{y} phone: no errors', not errs, ' | '.join(errs)[:600]); c.close()
    b.close()
print('BAD: ' + '; '.join(bad) if bad else 'all good'); sys.exit(bool(bad))
