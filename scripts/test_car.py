#!/usr/bin/env python3
"""Opens viewer/car.html in a browser and tries it: loading, click, panel, search, taking apart, starting the engine, wiring, phone size.
   python3 scripts/test_car.py [folder with parts.json, default viewer/car]      needs playwright with chromium; one system is drawn, so it also runs without a graphics card"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else R + '/viewer/car'; bad = []
doc = json.load(open(D + '/parts.json')); keys = [s['k'] for s in doc['systems']]
def ok(what, x, more=''): print('ok  ' if x else 'BAD ', what, more); x or bad.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, p): q = p.split('?')[0]; return D + q[11:] if q.startswith('/viewer/car/') and not q.startswith('/viewer/car/tex') else super().translate_path(p)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=R)); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{srv.server_port}/viewer/car.html'
for s in doc['systems']: ok(s['k'], os.path.getsize(f"{D}/{s['k']}.glb.gz") == s['bytes'] and os.path.exists(f"{D}/text_{s['k']}.json"))
ids = {p['i'] for p in doc['parts']}; rides = [p['i'] for p in doc['parts'] if p.get('r') and p['r'] not in ids and not any(q.get('a') and not q.get('r') and p['r'] in json.dumps(q['a']) for q in doc['parts'])]
ok('everything that rides has something to ride on', not rides, str(rides[:6]) if rides else '')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); errs = []
    def page(w, h, q):
        c = b.new_context(viewport={'width': w, 'height': h}, has_touch=w < 600, is_mobile=w < 600); g = c.new_page(); g.set_default_timeout(90000); g.on('console', lambda m: m.type == 'error' and 'favicon' not in m.location['url'] and errs.append(m.text)); g.on('pageerror', lambda e: errs.append(str(e))); 
        for k in range(3):                    # three.js comes from a CDN: a connection that breaks is not the page's fault, so load again
            g.goto(URL + '?refine=0&' + q)
            try: g.wait_for_function('window.car&&car.ready', timeout=40000, polling=300); return g
            except Exception: net = [x for x in errs if 'net::ERR' in x]; print('     not ready, loading again', net[:1]); errs[:] = [x for x in errs if x not in net]
        raise SystemExit('BAD  the page does not get ready ' + str(errs[:3]))
    show = min((s for s in doc['systems'] if s['k'] in ('body', 'glass', 'lights', 'brakes', 'suspension')), key=lambda s: s['tris'])['k']; g = page(960, 560, 'load=' + show); J = g.evaluate; click = lambda s: J('s=>document.querySelector(s).click()', s)
    ok('system drawn', J('car.stats().held') > 0, str(J('car.stats()')))
    at = J('''() => { const v = car.cam.position.clone(), r = document.querySelector('#c').getBoundingClientRect(); for (let i = 0; i < car.P.length; i++) if (car.loaded[i] && car.g.mode[i] === 1) { v.fromArray(car.g.pos, i * 3).project(car.cam); const x = (v.x + 1) / 2 * r.width, y = (1 - v.y) / 2 * r.height; if (x > 20 && x < r.width - 20 && y > 120 && y < r.height - 80 && car.g.pick(x, y) >= 0) return [x + r.left, y + r.top]; } }''')
    g.mouse.click(*at); g.wait_for_function('car.sel>=0'); g.wait_for_selector('#side h2'); name = J('car.P[car.sel].n'); ok('a click selects and opens the panel', g.inner_text('#side h2') == name, name); ok('link to the piece', 'part=' in g.url)
    J("dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))"); ok('Esc closes', J('car.sel') == -1)
    click('#tabs [data-tab=parts]'); want = doc['parts'][-1]['n']; J("q=>{const f=document.querySelector('#find');f.value=q;f.dispatchEvent(new Event('input'))}", want); ok('search', want in g.inner_text('#tree'), want)
    far = 'car.g.pos.reduce((a,x)=>a+Math.abs(x),0)'; a = J(far); J("()=>{const r=document.querySelector('#apart');r.value=100;r.dispatchEvent(new Event('input'))}"); 
    try: g.wait_for_function(f'Math.abs({far}-{a})>.2', timeout=20000); ok('take apart', True)
    except Exception: ok('take apart', False)
    J("car.setView('gearbox')")          # nothing to draw from here on: quicker
    click('#tabs [data-tab=drive]'); click('[data-k=key][data-v=start]'); g.wait_for_function('car.s.running'); a = J('car.ang.crank'); g.wait_for_function(f'car.ang.crank>{a}+5'); ok('the key starts the engine and the crank turns', True, f"{J('car.s.rpm'):.0f} rpm")
    if 'bk_piston_1' in ids: ok('piston moves', J("()=>{const i=car.ID.get('bk_piston_1'),y=car.moved(i)[13];return y<0&&y>-.0851}"))
    w = next((x for x in doc['parts'] if x.get('w')), None)
    if w: J('i=>void car.select(car.ID.get(i))', w['i']); g.wait_for_selector('#chain .el'); ok('wiring', g.locator('#chain .el').count() > 1 and ' V' in g.inner_text('#chain'), w['i'] + ': ' + ' > '.join(J("[...document.querySelectorAll('#chain [data-c=\"0\"] .el>span')].map(e=>e.textContent)")))
    e = page(960, 560, 'load=none'); e.goto(URL.replace('car.html', 'electrical.html') + '?part=inj1'); e.wait_for_function('window.sim'); ok('link into the wiring diagram', 'njector' in e.inner_text('#pick')); e.context.close(); g.context.close()
    if 'hd_timing_belt' in ids:
        t = page(960, 560, 'load=head&view=engine'); r = t.evaluate('''() => { const b = car.g.belts[0], P = b.geo.attributes.position.array, a = P.slice(), L = b.len, q = i => Math.hypot(P[i * 3] - a[i * 3], P[i * 3 + 1] - a[i * 3 + 1]); b.run(b.d + .05); let s = 0, m = 0, n = P.length / 3; for (let i = 0; i < n; i++) { s += q(i); m = Math.max(m, q(i)); } b.run(b.d + L - .05); let e = 0; for (let i = 0; i < n; i++) e = Math.max(e, q(i)); return [car.g.belts.length, L, s / n, m, e]; }''')
        ok('timing belt runs along its line', abs(r[1] - 1.16) < .004 and .035 < r[2] < .052 and r[3] < .07 and r[4] < 1e-4, str([round(x, 5) for x in r]))
        a = t.evaluate('car.g.belts[0].d'); t.evaluate("document.querySelector('[data-k=key][data-v=start]').click()"); t.wait_for_function(f'Math.abs(car.g.belts[0].d-{a})>.002', polling=300); ok('it follows the crank', t.evaluate('Math.abs(car.g.belts[0].d-(car.ang.crank/360*.184)%car.g.belts[0].len)') < .02); t.context.close()
    m = page(390, 844, 'load=none'); ok('phone: nothing wider than the screen', m.evaluate('document.documentElement.scrollWidth') <= 390); ok('no errors', not errs, ' | '.join(errs)[:600]); b.close()
srv.shutdown(); print('all good' if not bad else f'{len(bad)} bad'); sys.exit(bool(bad))
