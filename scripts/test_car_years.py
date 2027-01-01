#!/usr/bin/env python3
"""Checks the other model years of viewer/car.html (car3d/YEARS.md). Every year in viewer/car/years.json: its layers belong to the 1996-97 car that is there, that car's own files are untouched, every piece has a mesh
   and a text, no piece that this year does not have is left, it comes apart, can be cut, its explanations open, and changing the year keeps camera, open groups, cut and selection.
   python3 scripts/test_car_years.py [--car FOLDER] [--files] [--whole] [year ...]      --car: another folder than viewer/car (the page next to it is used when there is one); --files: only the files, no browser; --whole: also, for years packed with --see, what the whole closed car costs and that nothing one sees is left out of it (ten places outside and inside; some minutes a year without a graphics card). Needs playwright with chromium; runs without a graphics card"""
import functools, gzip, hashlib, http.server, json, os, struct, sys, threading
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[1:]; D = os.path.abspath(a.pop(a.index('--car') + 1)) if '--car' in a else R + '/viewer/car'; bad = []; J = lambda f: json.load(open(f)); sha = lambda b: hashlib.sha1(b).hexdigest()[:10]
def ok(what, x, more=''): print('ok  ' if x else 'BAD ', what, more, flush=True); x or bad.append(what)
def nodes(f): b = gzip.decompress(open(f, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); return {x['name'] for x in g['nodes'] if 'mesh' in x}, b
base, Y = J(D + '/parts.json'), J(D + '/years.json'); years = [x for x in a if x in Y['years']] or list(Y['years']); keys = [s['k'] for s in base['systems']]; full = {}
body = json.dumps({k: base[k] for k in ('systems', 'parts', 'apart')}, ensure_ascii=False, separators=(',', ':')); ok('1996-97: index as it was packed', sha(body.encode()) == base['v'])
at = {}
for s in base['systems']:
    n, b = nodes(f"{D}/{s['k']}.glb.gz"); at[s['k']] = n; t = open(f"{D}/text_{s['k']}.json", 'rb').read()
    if sha(b) != s['h'] or sha(t) != s['th']: ok(f"1996-97: files of {s['k']} as they were packed", False)
ok('1996-97: files are those of its index', not bad)
for y in years:
    e = Y['years'][str(y)]; L = [J(f'{D}/y{q}/index.json') for q in [*e['over'][::-1], y]]; ok(f'{y}: index as listed', sha(open(f'{D}/y{y}/index.json', 'rb').read()) == e['h']); ok(f'{y}: packed over the car that is there', all(l['base'] == base['v'] for l in L))
    parts, src, text = base['parts'], {p['i']: at[keys[p['s']]] for p in base['parts']}, {}
    for k in keys: text.update(J(f'{D}/text_{k}.json'))
    for l in L:
        drop, new = set(l['drop']), {p['i']: p for p in l['parts']}; parts = [new.pop(p['i'], p) for p in parts if p['i'] not in drop] + list(new.values())
        for k, s in l['sys'].items():
            if 'h' in s: n, _ = nodes(f"{D}/y{l['year']}/{k}.glb.gz"); ok(f"{y}: {k} file complete", sha(open(f"{D}/y{l['year']}/{k}.glb.gz", 'rb').read()) == s['h'] and n == set(s['ids'])); src.update({i: n for i in s['ids']})
            if 'th' in s: text.update(J(f"{D}/y{l['year']}/text_{k}.json"))
    ids = [p['i'] for p in parts]; full[y] = ids; no = [i for i in ids if i not in src.get(i, ())]; ok(f'{y}: {len(ids)} pieces, each once, each with a mesh', not no and len(set(ids)) == len(ids), ' '.join(no[:8])); no = [i for i in ids if not text.get(i, {}).get('what')]; ok(f'{y}: every piece has a text', not no, f'{len(no)}: ' + ' '.join(no[:8]) if no else '')
    rides = {p['r'] for p in parts if p.get('r')}; no = [r for r in rides if '_' in r and r[2:3] == '_' and r not in set(ids)]; ok(f'{y}: everything that rides has something to ride on', not no, ' '.join(no[:8]))
    l = L[-1]; w = next((x for x in L[::-1] if x.get('apart')), None); ok(f'{y}: ways of coming apart', bool(w) and len(J(f"{D}/y{w['year']}/apart.json")['of']) == len(ids)); no = [i for c in l['changes'] for i in c['parts'] if i not in set(ids)]; ok(f"{y}: {len(l['changes'])} differences, a sentence, paints", l.get('sum') and l['changes'] and l['paints'] and not no, ' '.join(no[:5]))
    size = sum(os.path.getsize(os.path.join(p, f)) for p, _, fs in os.walk(f'{D}/y{y}') for f in fs); ok(f'{y}: at most 27 MB', size <= 27e6, f'{size / 1e6:.1f} MB')
if '--files' in a: print('\n' + ('BAD: ' + ', '.join(bad) if bad else 'all right')); sys.exit(bool(bad))
from playwright.sync_api import sync_playwright
V = os.path.dirname(D) if os.path.exists(os.path.dirname(D) + '/car.html') else R + '/viewer'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, p): q = p.split('?')[0]; return D + q[11:] if q.startswith('/viewer/car/') else V + q[7:] if q.startswith('/viewer/') else super().translate_path(p)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 128; srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=R)); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{srv.server_port}/viewer/car.html?refine=0&load=none'
SAME = "() => JSON.stringify([car.cam.position.toArray().map(x => +x.toFixed(2)), car.cam.fov, car.sel >= 0 && car.P[car.sel].i, car.cut.on && [car.cut.dir, +car.cut.at.toFixed(3)], [...document.querySelectorAll('#tree>li.s>ul>li>ul')].length, car.v.view])"
def still(g):
    x = None
    for _ in range(40):
        g.wait_for_timeout(700); n = g.evaluate(SAME)
        if n == x and g.evaluate('car.idle()'): return n
        x = n
    return x
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for y in years:
        errs, got, cdn = [], [], []; c = b.new_context(viewport={'width': 960, 'height': 560}); g = c.new_page(); g.set_default_timeout(120000); E = g.evaluate; g.on('console', lambda m: (m.type == 'error' or 'packed over' in m.text or 'apart.json' in m.text) and 'favicon' not in str(m.location) and (cdn if 'net::ERR' in m.text and '//cdn.' in m.location['url'] else errs).append(m.text[:200] + ' ' + m.location['url'].split('/')[-1])); g.on('pageerror', lambda x: errs.append(str(x)[:300])); g.on('request', lambda r: got.append(r.url.split('/viewer/')[-1].split('?')[0]))
        g.goto(URL + f'&year={y}'); g.wait_for_function('window.car&&car.ready&&car.explains', polling=300); have = E('car.P.map(p=>p.i)'); ok(f'{y}: the page puts the same car together', have == full[y], f'{len(have)} pieces'); others = [u for u in got if u.startswith('car/y') and u[5:9].isdigit() and u.split('/')[1][1:] not in map(str, [y, *Y['years'][y]['over']])]; ok(f'{y}: nothing of another year is fetched', not others, ' '.join(others[:3]))
        ok(f'{y}: title and picker', Y['years'][y].get('label', y) in g.title() and E("document.querySelector('#year').value") == y and not g.query_selector('#ecu')); E("carYear.alone([0]);carYear.need(car.P.map((_,i)=>i))"); g.wait_for_function('car.loaded.every(x=>x)', polling=500)
        no = E("(()=>{const n=new Set();for(const b of car.g.batches)b.parts.forEach((q,k)=>b.count[k]&&n.add(q));return car.P.filter((_,i)=>!n.has(i)).map(p=>p.i)})()"); ok(f'{y}: every piece is drawn', not no, ' '.join(no[:8]))
        E('car.waysReady'); E("()=>{const r=document.querySelector('#apart');carYear.alone(car.P.map((_,i)=>i).filter(i=>i<40));r.value=r.max;r.dispatchEvent(new Event('input'))}"); g.wait_for_timeout(1500); far = E('[...car.EXP].reduce((a,e)=>a+e.length(),0)'); E("()=>{const r=document.querySelector('#apart');r.value=0;r.dispatchEvent(new Event('input'))}"); g.wait_for_timeout(800); ok(f'{y}: comes apart and together', 0 < far < 2e4 and E('[...car.EXP].every(e=>e.length()===0)'), f'{far:.1f} m in all')
        E("i=>carYear.alone([car.ID.get(i)])", 'su_hub_fl'); E("i=>void car.select(car.ID.get(i))", 'su_hub_fl'); g.wait_for_selector('#side h2'); E("car.setCut(true,'z')"); E("document.querySelector('#tabs [data-tab=parts]').click()"); g.wait_for_timeout(1500); ok(f'{y}: cut', E('car.g.cut!==null&&car.cut.on')); ok(f'{y}: no circuit of 1996-97 in the panel', not E("!!document.querySelector('#chain')"))
        k = next(q for q in ('coils16', 'oxygen', 'relay', 'damper') if q in E('car.explains')); E('k=>void car.explain(k)', k); E("async()=>{window.R=(await import((await (await fetch('car_explain.js')).text()).match(/[.][/]car_explain_run[.]js[?]v=[0-9a-z]+/)[0])).test}"); g.wait_for_function('k=>R.run&&R.run.key===k&&R.run.opened', arg=k, polling=200); ok(f'{y}: an explanation opens', True, f"{k}; {len(E('car.explains'))} hold for this year"); E('car.hooks.leave()')
        to = str(Y['base'][0]) if y == years[-1] else str(years[years.index(y) + 1]); was = still(g); g.select_option('#year', to); g.wait_for_function('y=>window.carYear&&carYear.key===y&&window.car&&car.ready', arg=to, polling=300); E("carYear.need([car.ID.get('su_hub_fl')])"); now = still(g); ok(f'{y}: view, cut, open groups and selection stay when changing to {to}', was == now, '' if was == now else f'{was}\n      {now}'); ok(f'{y}: nothing went wrong on the page', not errs, '; '.join(errs[:4])); cdn and print(f'     {len(cdn)} files of the CDN broke off and came at a later try: {cdn[:3]}'); c.close()
        if '--whole' in a and 'inside' in J(f'{D}/y{y}/index.json'):
            c = b.new_context(viewport={'width': 900, 'height': 560}, reduced_motion='reduce'); g = c.new_page(); g.set_default_timeout(3600000); E = g.evaluate; g.goto(URL.replace('refine=0&load=none', 'refine=1') + f'&year={y}', wait_until='commit')
            g.wait_for_function("window.car&&car.ready&&car.SYS.every(s=>s.state===2||s.k==='options')&&car.idle()", polling=1000); n = E('car.stats()'); ok(f'{y}: whole car, closed: under 4 million triangles and 400 calls', E('car.g.closed') and n['triangles'] < 4e6 and n['calls'] < 400, f"{n['triangles']:,.0f} in {n['calls']} calls")
            for eye, to, deg in ([3.4, -3, 1.35], [0, 1.1, .45], 32), ([-3.2, 4.6, 1.6], [0, 1.1, .45], 32), ([.5, .9, 6.3], [0, 1.1, .45], 32), ([2.5, 1.1, -3], [0, 1.1, .45], 32), ([1.1, -1.9, 1.0], [.3, -.3, .55], 32), ([1.5, 1.4, .9], [.6, 1.2, .6], 32), ([.32, 1.74, 1.0], [.12, .86, .74], 58), ([-.3, 1.3, .9], [.2, 2.4, .7], 58), ([0, 1.5, 1.0], [.7, 1.2, .5], 58), ([.1, 1.85, .95], [-.6, .4, .3], 58):
                E(f'(car.hooks.fly({eye},{to},{deg},true), 1)'); g.wait_for_timeout(500); g.wait_for_function('car.idle()', polling=500); n = E("() => { const g = car.g, W = 200, H = Math.max(20, Math.round(W * g.h / g.w)); g.closed = false; g.cull(1); const v = g.vis.slice(); g.rt.see.setSize(W, H); g.cam.clearViewOffset(); const a = g.ids(null, g.rt.see), n = {}; g.closed = true; g.cull(1); for (let k = 0; k < a.length; k += 4) { const i = a[k] - 1; if (i >= 0 && v[i] && !g.vis[i]) n[car.P[i].i] = (n[car.P[i].i] || 0) + 1; } return Object.entries(n).sort((a, b) => b[1] - a[1]); }"); ok(f'{y}: nothing is missing from {eye}', not any(k > 2 for _, k in n), ' '.join(f'{i}: {k} of 31,200 points' for i, k in n[:6]))
            c.close()
    b.close()
print('\n' + ('BAD: ' + ', '.join(bad) if bad else 'all right')); sys.exit(bool(bad))
