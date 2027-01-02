#!/usr/bin/env python3
"""Tries the moving explanations of viewer/car.html ("See how it works"): each one opens, all its pieces exist, it plays through all steps, the labels stay in the window
   and off each other, nothing goes wrong on the page, and afterwards the page is as it was.
   python3 scripts/test_explain.py [key ...] [--year 1990 or 2004t] [--width 1100,390] [--list]      without keys: all that hold for that year. Several calls with different keys can run side by side.
   needs playwright with chromium; runs without a graphics card"""
import json, argparse, functools, http.server, os, re, sys, threading
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = argparse.ArgumentParser(); A.add_argument('keys', nargs='*'); A.add_argument('--width', default='1100,390'); A.add_argument('--year'); A.add_argument('--page', default=R + '/viewer', help='another folder with car.html'); A.add_argument('--list', action='store_true'); A = A.parse_args(); bad = []
KEYS = re.findall(r"^  \['(\w+)', '", open(R + '/viewer/car_explain.js').read(), re.M)
if A.list: print(' '.join(KEYS)); sys.exit()
def ok(what, x, more=''): print('ok  ' if x else 'BAD ', what, more, flush=True); x or bad.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, p): q = p.split('?')[0]; return os.path.abspath(A.page) + q[7:] if q.startswith('/viewer/') else super().translate_path(p)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 128; srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=R)); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{srv.server_port}/viewer/car.html?refine=0&load=none' + (f'&year={A.year}' if A.year else '')
STATE = '''() => JSON.stringify([[...car.g.mode].join(''), car.cam.position.toArray().map(x => +x.toFixed(3)), car.cam.fov, car.g.cut, car.g.ground, car.sel, Object.entries(car.C).map(([k, x]) => k + x.toFixed(3)).join(), [...car.g.sel].some(x => x), document.querySelector('#app').className, document.querySelectorAll('.explain,.explain-layer').length, car.g.batches.every(b => b.mGhost.material === car.g.mGhost), car.g.scene.children.some(o => o.name === 'explain')])'''
IDS = '''() => { const r = R.run, no = new Set(), D = r.def, all = [D, ...D.steps], bad = x => { const l = [x || []].flat().filter(i => typeof i === 'string'); for (const i of l) { const m = r.many(i); if (!r.def.maybe?.includes(i) && (!m.length || m.some(j => !car.ID.has(j)))) no.add(i); } };
  for (const s of all) { for (const k of ['solid', 'glass', 'hide', 'plain']) bad(s[k]); bad(s.view?.fit); for (const [, at] of s.labels || []) if (typeof at === 'string') bad(at); else if (Array.isArray(at) && typeof at[0] === 'string') bad(at[0]); } for (const [, ids] of Object.values(D.tints || {})) bad(ids); return [...no]; }'''
STEP = '''i => { const r = R.run, out = [], W = innerWidth; r.go(i); r.fit(true); car.cam.updateMatrixWorld(); for (const u of [.02, .25, .5, .75, .98]) { r.S.u = u; r.steer(); r.draw(); r.moved = true; r.labels(); const top = r.layer.getBoundingClientRect(), pan = r.el.p.getBoundingClientRect().top, l = [...document.querySelectorAll('.ex-lab')].filter(e => e.style.visibility === 'visible' && e.textContent).map(e => [e.textContent, e.getBoundingClientRect()]);
    for (const [t, b] of l) if (b.left < -.5 || b.right > W + .5 || b.top < top.top - .5 || b.bottom > pan + .5) out.push(u + ' outside: ' + t); for (let a = 0; a < l.length; a++) for (let b = 0; b < a; b++) { const p = l[a][1], q = l[b][1]; if (Math.min(p.right, q.right) - Math.max(p.left, q.left) > 1 && Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top) > 1) out.push(u + ' overlap: ' + l[a][0] + ' / ' + l[b][0]); }
    r.root.traverse(o => { const e = o.matrix.elements; if (o.visible && (o.position.toArray().some(x => !isFinite(x)) || o.scale.toArray().some(x => !isFinite(x)))) out.push(u + ' a shape without a place'); }); const v = r.el.p.innerText; if (/NaN|undefined|null/.test(v)) out.push(u + ' text: ' + v.match(/.{0,20}(NaN|undefined|null).{0,10}/)[0]); if (!l.length) out.push(u + ' no label'); } return [...new Set(out)]; }'''
PLAY = '''() => { const r = R.run, n = r.def.steps.length, seen = new Set(); r.go(0); r.play(true); for (let k = 0; k < 4000 && seen.size < n + 1; k++) { r.tick(.1); seen.add(r.S.i); if (seen.size === n && r.S.i === 0) return n; if (!r.playing) return -r.S.i; } return seen.size; }'''
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for w in map(int, A.width.split(',')):
        errs = []; c = b.new_context(viewport={'width': w, 'height': 720 if w > 600 else 844}, has_touch=w < 600, is_mobile=w < 600); g = c.new_page(); g.set_default_timeout(900000)
        g.on('console', lambda m: (m.type == 'error' or 'explain' in m.text) and 'favicon' not in str(m.location) and errs.append(m.text[:200])); g.on('pageerror', lambda e: errs.append(str(e)[:300]))
        g.goto(URL); g.wait_for_function('window.car&&car.ready&&car.explains', polling=300); g.evaluate("async()=>{window.R=(await import((await (await fetch('car_explain.js')).text()).match(/[.][/]car_explain_run[.]js[?]v=[0-9a-z]+/)[0])).test}"); g.wait_for_function('car.idle()&&!car.pending&&Object.entries(car.C).every(([k,v])=>k!=="park_brake"||v===1||v===0)', polling=300)
        y, there = g.evaluate('[window.carYear?.key || "1996", car.explains]'); ok(f'{w}: the year asked for is shown', y == (A.year or y), '' if y == (A.year or y) else f'{y} instead of {A.year}'); no = [k for k in A.keys if k not in there]; ok(f'{w}: this year has what was asked for', not no, ' '.join(no))
        for k in [k for k in A.keys or there if k in there]:
            n0 = len(errs); was = g.evaluate(STATE); g.evaluate('k=>void car.explain(k)', k); g.wait_for_function('k=>R.run&&R.run.key===k&&R.run.opened', arg=k, polling=200); g.evaluate('R.run.play(false)'); no = g.evaluate(IDS); n = g.evaluate('R.run.def.steps.length'); ok(f'{k} {w}: opens, all pieces exist', not no, str(no) if no else '')
            f = [f'step {i + 1} {x}' for i in range(n) for x in g.evaluate(STEP, i)]; ok(f'{k} {w}: {n} steps, labels in the window and apart', not f, '; '.join(f[:6])); m = g.evaluate(PLAY); ok(f'{k} {w}: plays through', m == n, '' if m == n else f'{m} of {n}')
            ok(f'{k} {w}: nothing wider than the window', g.evaluate("[document.documentElement.scrollWidth,...[...document.querySelectorAll('.ex-ctl *,.ex-vals *,.ex-say,.ex-note,.ex-top>*')].map(e=>e.getBoundingClientRect().right)].reduce((a,b)=>Math.max(a,b))") <= w + .5); g.evaluate("dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}))"); 
            for turn in range(6000):     # levers, lids and the camera glide back to where they were; on a busy machine one picture can take many seconds, so wait as long as something still moves
                g.wait_for_timeout(250); still = turn > 700 and g.evaluate('car.idle()'); now = g.evaluate(STATE); a, z = json.loads(was), json.loads(now); z[0] = ''.join('0' if e == '0' else f for e, f in zip(a[0], z[0])); now = json.dumps(z, separators=(',', ':'), ensure_ascii=False)     # pieces of systems that were only fetched for the explanation do not count
                if now == was: break
                if still: break
            ok(f'{k} {w}: Esc leaves the page as it was', now == was, '' if now == was else '; '.join(f'{len(d)} pieces {x[d[0]]} -> {y[d[0]]}, like {g.evaluate("l=>l.map(i=>[...car.ID].find(e=>e[1]===i)?.[0])", d[:6])}' if isinstance(x, str) and len(x) > 999 and (d := [i for i, (e, f) in enumerate(zip(x, y)) if e != f]) else f'{str(x)[:200]} -> {str(y)[:200]}' for x, y in zip(json.loads(was), json.loads(now)) if x != y)); ok(f'{k} {w}: no errors', len(errs) == n0, ' | '.join(errs[n0:])[:600])
        c.close()
    b.close()
srv.shutdown(); print('all good' if not bad else f'{len(bad)} bad'); sys.exit(bool(bad))
