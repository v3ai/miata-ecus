#!/usr/bin/env python3
"""Opens viewer/car.html in a browser and tries it: loading, click, panel, search, taking apart (nothing may run through anything), cutting, pop-ups, zooming in to 5 mm, starting the engine, wiring, phone size.
   python3 scripts/test_car.py [folder with parts.json, default viewer/car] [--whole: the whole car too, some minutes]      needs playwright with chromium; only some systems are drawn, so it also runs without a graphics card.
   With numpy, numba, DracoPy and CAR_OUT it also checks with the real triangles, with the page's own positions, that no pieces cross while they come apart (the whole car: car3d/ways.py)"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); args = [a for a in sys.argv[1:] if a[:2] != '--']; D = os.path.abspath(args[0]) if args else R + '/viewer/car'; bad = []
doc = json.load(open(D + '/parts.json')); keys = [s['k'] for s in doc['systems']]
def ok(what, x, more=''): print('ok  ' if x else 'BAD ', what, more); x or bad.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, p): q = p.split('?')[0]; return D + q[11:] if q.startswith('/viewer/car/') and not q.startswith('/viewer/car/tex') else super().translate_path(p)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 128; srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=R)); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{srv.server_port}/viewer/car.html'
for s in doc['systems']: ok(s['k'], os.path.getsize(f"{D}/{s['k']}.glb.gz") == s['bytes'] and os.path.getsize(f"{D}/{s['k']}.light.glb.gz") == s['lb'] and os.path.exists(f"{D}/text_{s['k']}.json"))
ids = {p['i'] for p in doc['parts']}; rides = [p['i'] for p in doc['parts'] if p.get('r') and p['r'] not in ids and not any(q.get('a') and not q.get('r') and p['r'] in json.dumps(q['a']) for q in doc['parts'])]
ok('everything that rides has something to ride on', not rides, str(rides[:6]) if rides else '')
def crossings(posed, ids):
    """posed: per position of the slider {piece: [x, y, z]} from the page -> pairs that cross and do not touch when assembled"""
    try: sys.path.insert(0, R + '/car3d'); import numpy as np, mesh as Me
    except ImportError as e: print('     no check with triangles:', e); return None
    O = os.environ.get('CAR_OUT'); at = {q['i']: k for k, q in enumerate(doc['parts'])}; M = {}
    if not O: print('     no check with triangles: CAR_OUT is not set'); return None
    for k in {doc['parts'][i]['s'] for i in ids}: M.update(Me.load(f"{O}/{keys[k]}.glb")[0])
    m = Me.forest([M[doc['parts'][i]['i']][:2] for i in ids]); n = len(ids); base = {tuple(x) for x in Me.crossing(m, np.zeros((n, 3)), np.arange(n), 0).tolist()}; out = []
    for E in posed: e = np.array(E); e = np.stack([e[:, 0], -e[:, 2], e[:, 1]], 1).astype(float); out.append([(doc['parts'][ids[a]]['i'], doc['parts'][ids[b]]['i']) for a, b in Me.crossing(m, e, np.arange(n)).tolist() if (a, b) not in base])
    return out
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); errs, cdn = [], []
    def page(w, h, q, patience=40, **o):
        c = b.new_context(**o, viewport={'width': w, 'height': h}, has_touch=w < 600, is_mobile=w < 600); g = c.new_page(); g.set_default_timeout(400000); g.on('console', lambda m: m.type == 'error' and 'favicon' not in m.location['url'] and (cdn if 'net::ERR' in m.text and '//cdn.' in m.location['url'] else errs).append(m.text + ' ' + m.location['url'].split('/')[-1])); g.on('pageerror', lambda e: errs.append(str(e))); 
        for k in range(3):                    # three.js comes from a CDN: a connection that breaks is not the page's fault, so load again
            g.goto(URL + '?refine=0&' + q)
            try: g.wait_for_function('window.car&&car.ready', timeout=patience * 1000, polling=300); return g
            except Exception: net = [x for x in errs if 'net::ERR' in x]; print('     not ready, loading again', (cdn + net)[:1]); errs[:] = [x for x in errs if x not in net]
        raise SystemExit('BAD  the page does not get ready ' + str(errs[:3]))
    show = min((s for s in doc['systems'] if s['k'] in ('body', 'glass', 'lights', 'brakes', 'suspension')), key=lambda s: s['tris'])['k']; g = page(960, 560, 'load=' + show); J = g.evaluate; click = lambda s: J('s=>document.querySelector(s).click()', s)
    ok('system drawn', J('car.stats().held') > 0, str(J('car.stats()')))
    at = J('''() => { const v = car.cam.position.clone(), r = document.querySelector('#c').getBoundingClientRect(); for (let i = 0; i < car.P.length; i++) if (car.loaded[i] && car.g.mode[i] === 1) { v.fromArray(car.g.pos, i * 3).project(car.cam); const x = (v.x + 1) / 2 * r.width, y = (1 - v.y) / 2 * r.height; if (x > 20 && x < r.width - 20 && y > 120 && y < r.height - 80 && car.g.pick(x, y) >= 0) return [x + r.left, y + r.top]; } }''')
    g.mouse.click(*at); g.wait_for_function('car.sel>=0'); g.wait_for_selector('#side h2'); name = J('car.P[car.sel].n'); ok('a click selects and opens the panel', g.inner_text('#side h2') == name, name); ok('link to the piece', 'part=' in g.url)
    J("dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))"); ok('Esc closes', J('car.sel') == -1)
    click('#tabs [data-tab=parts]'); want = doc['parts'][-1]['n']; J("q=>{const f=document.querySelector('#find');f.value=q;f.dispatchEvent(new Event('input'))}", want); ok('search', want in g.inner_text('#tree'), want)
    far = '[...car.EXP].reduce((a,e)=>a+e.length(),0)'; slide = "x=>{const r=document.querySelector('#apart');r.value=x*r.max;r.dispatchEvent(new Event('input'))}"; J('car.waysReady.then(()=>1)'); J(slide, 1); a = J(far); J(slide, .5); c = J(far); J(slide, 0); ok('take apart', a > c > 0 and J(far) == 0, f'{a:.1f} m in all')
    J("car.setView('gearbox')")          # nothing to draw from here on: quicker
    click('#tabs [data-tab=drive]'); click('[data-k=key][data-v=start]'); g.wait_for_function('car.s.running'); a = J('car.ang.crank'); g.wait_for_function(f'car.ang.crank>{a}+5'); ok('the key starts the engine and the crank turns', True, f"{J('car.s.rpm'):.0f} rpm")
    if 'bk_piston_1' in ids: ok('piston moves', J("()=>{const i=car.ID.get('bk_piston_1'),y=car.moved(i)[13];return y<0&&y>-.0851}"))
    w = next((x for x in doc['parts'] if x.get('w')), None)
    if w: J('i=>void car.select(car.ID.get(i))', w['i']); g.wait_for_selector('#chain .el'); ok('wiring', g.locator('#chain .el').count() > 1 and ' V' in g.inner_text('#chain'), w['i'] + ': ' + ' > '.join(J("[...document.querySelectorAll('#chain [data-c=\"0\"] .el>span')].map(e=>e.textContent)")))
    # ---- taking apart: one unit, one assembly of several, one group, at 10 positions
    ways = json.load(open(D + '/apart.json')) if os.path.exists(D + '/apart.json') else None; ok('ways of taking apart belong to this index', ways and ways['sig'] == doc.get('apart'))
    J("car.waysReady.then(()=>1)")
    for name, i in (('Alternator', 'co_alt_rotor'), ('Clutch', 'gb_disc_plate'), ('Front corner, left', 'su_upright_fl')):
        if i not in ids: continue
        l = J('i=>car.ways.assembly(car.ID.get(i))', i) if name != 'Alternator' else [k for k, q in enumerate(doc['parts']) if q['g'] == 'Alternator']
        E = J("""l => { const k = car.ways.scope(new Set(l), 'car'), r = []; for (let t = 1; t <= 10; t++) { const E = []; car.ways.run(k, t / 10, (i, x, y, z) => { E[i] = [x, y, z]; }); r.push(l.map(i => E[i])); } return r; }""", l); c = crossings(E, l); moved = sum(sum(map(abs, e)) > .005 for e in E[-1])
        ok(f'{name} comes apart', moved > len(l) * .5, f'{moved} of {len(l)} pieces move'); c is None or ok(f'{name}: nothing runs through anything', max(map(len, c)) <= 4, 'but for ' + str([(k + 1, x) for k, x in enumerate(c) if x]) if any(c) else '10 positions')          # four pairs at a time at most, all printed: rings, seals and bushes slip off their seats with no gap
    e = page(960, 560, 'load=none'); e.goto(URL.replace('car.html', 'electrical.html') + '?part=inj1'); e.wait_for_function('window.sim'); ok('link into the wiring diagram', 'njector' in e.inner_text('#pick')); e.context.close(); g.context.close()
    if 'hd_timing_belt' in ids:
        t = page(960, 560, 'load=head&view=engine'); r = t.evaluate('''() => { const b = car.g.belts[0], P = b.geo.attributes.position.array, a = P.slice(), L = b.len, q = i => Math.hypot(P[i * 3] - a[i * 3], P[i * 3 + 1] - a[i * 3 + 1]); b.run(b.d + .05); let s = 0, m = 0, n = P.length / 3; for (let i = 0; i < n; i++) { s += q(i); m = Math.max(m, q(i)); } b.run(b.d + L - .05); let e = 0; for (let i = 0; i < n; i++) e = Math.max(e, q(i)); return [car.g.belts.length, L, s / n, m, e]; }''')
        ok('timing belt runs along its line', abs(r[1] - 1.16) < .004 and .035 < r[2] < .052 and r[3] < .07 and r[4] < 1e-4, str([round(x, 5) for x in r]))
        a = t.evaluate('car.g.belts[0].d'); t.evaluate("document.querySelector('[data-k=key][data-v=start]').click()"); t.wait_for_function(f'Math.abs(car.g.belts[0].d-{a})>.002', polling=300); ok('it follows the crank', t.evaluate('Math.abs(car.g.belts[0].d-(car.ang.crank/360*.184)%car.g.belts[0].len)') < .02); t.context.close()
    # ---- the cut: the gearbox by itself, straight on, through its shafts
    c = page(720, 420, 'load=gearbox&view=gearbox', reduced_motion='reduce'); J = c.evaluate; click('#cut'); ok('Cut opens its bar', c.is_visible('#cutbar') and J("car.cut.on && car.cut.dir === 'x' && Math.abs(car.cut.at) < .002"), f"{J('car.cut.at'):.4f} m from the middle of the car")
    click('#cutstraight'); c.wait_for_function('car.cam.flat && car.idle()'); f = J('car.ctl.dirs()[2].toArray()'); ok('Straight on is square to the cut', abs(abs(f[0]) - 1) < 1e-9 and J('Math.abs(car.cam.projectionMatrix.elements[15] - 1) < 1e-9'))
    q = J("""() => { const v = car.cam.position.clone(), i = car.ID.get('gb_mainshaft'), b = car.P[i].b, r = document.querySelector('#c').getBoundingClientRect(), got = new Set(); for (let k = 1; k < 24; k++) { v.set(0, (b[2] + b[5]) / 2, -(b[1] + (b[4] - b[1]) * k / 24)).project(car.cam); const h = car.g.hit((v.x + 1) / 2 * r.width, (1 - v.y) / 2 * r.height); if (h && Math.abs(car.cam.position.x - Math.sign(car.cam.position.x) * h.d) < 2e-4) got.add(car.P[h.i].i); } return [...got]; }"""); ok('a click on a cut face finds the piece', 'gb_mainshaft' in q, str(q[:5]))
    a = J('[car.cut.a, car.cut.b]'); b_ = J('(() => { const b = car.bounds(car.cut.n); return [b.a, b.b]; })()'); ok('the slider covers exactly what is shown', a == b_, f'{a[0]:.3f} to {a[1]:.3f} m'); J("()=>{const r=document.querySelector('#cutat');r.value=800;r.dispatchEvent(new Event('input'))}"); ok('it moves the plane', abs(J('car.cut.at') - (a[0] + .8 * (a[1] - a[0]))) < 1e-6)
    click('#cutdir [data-v=z]'); ok('from the front', J('car.cut.n.z === 1')); J('car.ctl.turn(.2, 0)'); ok('turning leaves the straight view', not J('car.cam.flat')); J("car.select(car.ID.get('gb_mainshaft'))"); c.wait_for_selector('#side [data-do=cut]'); click('#side [data-do=cut]'); c.wait_for_function('car.v.only'); ok('Cut in the panel of a piece', J('car.v.only.has(car.sel) && car.cut.on')); click('#cut'); ok('Cut closes again', not J('car.cut.on') and not c.is_visible('#cutbar')); c.context.close()
    # ---- pop-ups, key off
    l = page(560 + 340, 420, 'load=lights'); J = l.evaluate; J("() => { const x = car.P.flatMap((p, i) => /^li_hl_/.test(p.i) ? [i] : []); car.v.only = new Set(x); return car.select(x[0], true); }"); ok('pop-ups are down', J('car.C.lids') < .01); click('#pops'); l.wait_for_function('car.C.lids > .98'); ok('Pop-ups button raises them with the key off', J("car.s.key === 'lock'")); click('#pops'); l.wait_for_function('car.C.lids < .02'); J('() => { car.s.lights = 2; }'); l.wait_for_function('car.C.lids > .98'); ok('they rise with the headlights', True); J('() => { car.s.lights = 0; }'); l.wait_for_function('car.C.lids < .02'); J("car.select(car.ID.get('li_hl_lens_l'))"); l.wait_for_selector('#side [data-do=pops]'); ok('the panel of a headlight has the button too', True)
    # ---- for other scripts (car_hooks.js)
    J("car.hooks.enter()"); J("car.hooks.look({li_hl_lens_l: {look: 'solid', tint: '#ff0000'}}, 'hidden')"); ok('hooks: only what is asked for is shown', J('car.g.mode.reduce((a, x) => a + (x > 0), 0)') == 1); J('car.hooks.leave()'); ok('hooks: everything is back', J('car.g.mode.reduce((a, x) => a + (x > 0), 0)') > 50 and not J('car.hooks.active')); l.context.close()
    # ---- light meshes from further away, the full ones close up; nothing changes on the way
    c = page(720, 420, 'load=brakes', reduced_motion='reduce'); J = c.evaluate; w = 'car.ID.get("br_caliper_fl")' if 'br_caliper_fl' in ids else '0'; c.wait_for_function('car.idle()'); a = J('car.stats()'); ok('from further away: light meshes only', a['held'] == a['light'] and J(f'car.g.full[{w}]') == 0, f"{a['held']:,.0f} triangles there")
    J(f'(car.hooks.frame([car.P[{w}].i]), 1)'); c.wait_for_function('car.idle()'); b_ = J('car.stats()'); ok('close up: the full mesh', b_['held'] > a['held'] and J(f'car.g.full[{w}]') == 1 and b_['wait'] == 0, f"{b_['held'] - b_['light']:,.0f} more"); c.context.close()
    if '--whole' in sys.argv:             # some minutes without a graphics card: what the whole closed car costs, and that what is left out of it does not show
        c = page(900, 560, 'refine=1', 600, reduced_motion='reduce'); J = c.evaluate; c.wait_for_function('car.idle()'); a = J('car.stats()'); ok('whole car: under 4 million triangles and 400 calls', a['triangles'] < 4e6 and a['calls'] < 400, f"{a['triangles']:,.0f} in {a['calls']} calls")
        for eye, to, deg in ([3.4, -3, 1.35], [0, 1.1, .45], 32), ([-3.2, 4.6, 1.6], [0, 1.1, .45], 32), ([.5, .9, 6.3], [0, 1.1, .45], 32), ([2.5, 1.1, -3], [0, 1.1, .45], 32), ([1.1, -1.9, 1.0], [.3, -.3, .55], 32), ([1.5, 1.4, .9], [.6, 1.2, .6], 32), ([.32, 1.74, 1.0], [.12, .86, .74], 58), ([-.3, 1.3, .9], [.2, 2.4, .7], 58), ([0, 1.5, 1.0], [.7, 1.2, .5], 58), ([.1, 1.85, .95], [-.6, .4, .3], 58):
            J(f'(car.hooks.fly({eye},{to},{deg},true), 1)'); c.wait_for_function('car.idle()'); n = J("() => { const g = car.g, W = 200, H = Math.max(20, Math.round(W * g.h / g.w)); g.closed = false; g.cull(1); const v = g.vis.slice(); g.rt.see.setSize(W, H); g.cam.clearViewOffset(); const a = g.ids(null, g.rt.see), n = {}; g.closed = true; g.cull(1); for (let k = 0; k < a.length; k += 4) { const i = a[k] - 1; if (i >= 0 && v[i] && !g.vis[i]) n[car.P[i].i] = (n[car.P[i].i] || 0) + 1; } return Object.entries(n).sort((a, b) => b[1] - a[1]); }"); ok(f'nothing is missing from {eye}', not any(k > 2 for _, k in n), ' '.join(f'{i}: {k} of 31,200 points' for i, k in n[:6]))
        c.context.close()
    # ---- options: hidden until switched on, then they stand in for the usual pieces
    if 'options' in keys:
        o = page(900, 420, 'load=lights,brakes,options,suspension'); J = o.evaluate
        for k, new, old in (('fogs', 'li_fog_lens_l', None), ('steel', 'op_wheel_steel_fl', 'br_wheel_fl'), ('manual', 'op_rack_housing', 'su_rack_housing')):
            m = lambda: J('l => l.map(i => i ? car.g.mode[car.ID.get(i)] : -1)', [new, old]); a = m(); click(f'[data-m={k}]'); b_ = m(); click(f'[data-m={k}]'); ok(f'option {k}', a[0] == 0 and a[1] and b_[0] == 1 and b_[1] == (0 if old else -1) and m() == a, f'{a} -> {b_}')
        o.context.close()
    # ---- zoom from the whole car to 5 mm: tail lamp, ignition lock, plug lead, gearbox from below, wheel nut
    z = page(640, 400, 'load=lights,cabin,intake,gearbox,brakes', reduced_motion='reduce'); J = z.evaluate
    for i, view in (('li_rear_lens_l', 'car'), ('ca_key_plate', 'car'), ('in_lead_3', 'car'), ('gb_drain_plug', 'under'), ('br_lugnuts_fl', 'car')):
        if i not in ids: continue
        q = J("""async ([id, view]) => { car.setView(view); await new Promise(r => setTimeout(r, 200)); const el = document.querySelector('#c'), R = el.getBoundingClientRect(), I = car.ID.get(id), g = car.g;
          if (id === 'li_rear_lens_l') { car.cam.position.set(1.9, 1.1, -4.9); car.ctl.update(0); }
          const find = sure => { g.depth(car.ctl.dist); const m = g.mode.slice(), v = car.cam.position.clone().fromArray(g.pos, I * 3).project(car.cam); let f = null; const l = []; for (let k = 0; k < m.length; k++) g.mode[k] = k === I ? 1 : 0;
            for (let r = 0; r < 90 && !(f && (!sure || l.length > 40)); r += 3) for (let a = 0; a < (r ? 6.2 : .1); a += .5) { const x = Math.round((v.x + 1) / 2 * R.width + r * Math.cos(a)), y = Math.round((1 - v.y) / 2 * R.height + r * Math.sin(a)), h = g.hit(x, y); if (h && (!sure || [[4.4, 0], [-4.4, 0], [0, 4.4], [0, -4.4]].every(([u, w]) => g.hit(x + u, y + w)) || [[4.4, 0], [0, 4.4]].some(([u, w]) => g.hit(x + u, y + w) && g.hit(x - u, y - w)))) { f = {x, y, T: car.ctl.point(x, y, h.d)}; l.push(f); if (!sure || l.length > 40) break; } }
            g.mode.set(m); return l.find(q => g.pick(q.x, q.y) === I) || l[0]; };          // best where nothing lies before it
          const wide = T => 2 * car.ctl.half(T.clone().sub(car.cam.position).dot(car.ctl.dirs()[2])) * R.width / R.height; let n = 0; const zoom = (f, to) => { while (n < 200 && wide(f.T) > to) { el.dispatchEvent(new WheelEvent('wheel', {deltaY: -240, clientX: f.x + R.left, clientY: f.y + R.top, bubbles: true, cancelable: true})); n++; } };
          const far = find(); if (!far) return {n: -1}; const from = wide(far.T); for (const to of [2, .8, .3]) { const q = find(); if (!q) return {n: -3}; zoom(q, to); await new Promise(r => setTimeout(r, 300)); }          // the page keeps to one point for a quarter of a second
          const f = find(true); if (!f) return {n: -2}; zoom(f, .005);          // from far the piece is a dot: once it is near, one points at it itself
          const p = f.T.clone().project(car.cam); return {n, from, wide: wide(f.T), off: Math.hypot((p.x + 1) / 2 * R.width - f.x, (1 - p.y) / 2 * R.height - f.y)}; }""", [i, view])
        ok(f'zoom to {i}', 0 < q['n'] < 200 and 0 < q.get('wide', 0) <= .005 and q['off'] < 2, f"{q.get('from', 0):.1f} m -> {q.get('wide', 0) * 1000:.1f} mm in {q['n']} steps, {q.get('off', 0):.2f} px off")
    click('#whole'); z.wait_for_function('car.idle()', timeout=90000); ok('Whole view', J('car.ctl.dist') > 2); z.context.close()
    m = page(390, 844, 'load=none'); ok('phone: nothing wider than the screen', m.evaluate('document.documentElement.scrollWidth') <= 390); ok('no errors', not errs, ' | '.join(errs)[:1200]); cdn and print(f'     {len(cdn)} files of the CDN broke off and came at a later try: {cdn[:3]}'); b.close()
srv.shutdown(); print('all good' if not bad else f'{len(bad)} bad'); sys.exit(bool(bad))
