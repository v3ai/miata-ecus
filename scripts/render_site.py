#!/usr/bin/env python3
"""The website's pictures of the combined boards (boards/drafts/one-board), drawn by the 3D viewer in its own light and colours.

  website/theme/assets/render-assembly-<board>-{1200,2000}.jpg, render-assembly-lifted-*.jpg     homepage, products
  website/product-images/*.jpg                                                                   the same, for a store
  website/site/install/install-*.jpg, boards.json                                                installation guides
  website/site/pages/design-board.jpg, website/mono-theme.zip

usage: scripts/render_site.py --out <scratch folder> [--three <dir>] [--chrome <path>] [board ...]     draw (8993 9495 9697 9900 0105)
       scripts/render_site.py --out <scratch folder> --finish                                          make the files above
Drawing one board takes about a minute; boards can be drawn at the same time. --three, --chrome and the needs are those of
render_one_board.py. The hose, zip tie, sensor lead and USB cable in the installation pictures are simple shapes added here.
"""
import argparse, base64, functools, http.server, io, json, os, shutil, sys, threading, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_one_board as R

WEB = os.path.join(R.ROOT, 'website')
INSTALL = os.path.join(WEB, 'site', 'install')
WANT = ['J201', 'U202', 'J202', 'J205', 'J204', 'D3']            # numbered in the installation guides
# the close-ups, on the 1996-97 board: what the camera looks at, where it stands (mm, from the board's middle), field of view, what is added
CLOSE = {'map': ([24, 5, 74], [-6, 76, 156], 30, ['hose']), 'plugs': ([-8, 0, 84], [-42, 84, 190], 34, ['hose', 'lead', 'usb']), 'usb': ([2, 3, 82], [-22, 92, 168], 26, ['usb'])}
JS = r'''
Object.assign(window.shot, {
  extras(){                       // hose and zip tie on the MAP sensor, a sensor lead on J202, a USB-C cable on J204
    const T = THREE, pcb = board(), g = new T.Group(); g.visible = false; pcb.group.add(g); this.ex = g; pcb.group.updateWorldMatrix(true, true);
    const box = r => { const p = byRef.get(r) || parts.find(q => q.ref === r); return p.box.clone().translate(pcb.group.position.clone().negate()); };
    const mat = (c, o = {}) => new T.MeshPhysicalMaterial({color:c, roughness:.45, clearcoat:.3, ...o});
    let to = ''; const sub = n => { to = new T.Group(); to.name = n; g.add(to); };
    const add = (geo, m, p) => { const q = new T.Mesh(geo, m); if (p) q.position.set(...p); q.castShadow = q.receiveShadow = true; to.add(q); return q; };
    const tube = (pts, r, m) => add(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p)), false, 'centripetal'), 120, r, 20), m);
    const u = box('U202'), tip = u.max.z, bb = new T.Box3(), w = new T.Vector3(), inv = pcb.group.matrixWorld.clone().invert();
    pcb.group.traverse(o => { if (!o.isMesh) return; const a = o.geometry.attributes.position;       // the barb: the sensor's last 3 mm
      for (let i = 0; i < a.count; i++) { w.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld).applyMatrix4(inv);
        if (w.z > tip - 3 && w.z < tip + .5 && w.x > u.min.x && w.x < u.max.x && w.y > 2) bb.expandByPoint(w); } });
    const c = bb.getCenter(new T.Vector3()), r = 3.6, red = mat(0xd42a1e, {roughness:.6}), nylon = mat(0xf4f1e6, {roughness:.5}), dark = mat(0x1b1b1d, {roughness:.6});
    sub('hose');
    tube([[c.x, c.y, tip - 7.5], [c.x, c.y, tip - 2], [c.x, c.y, tip + 10], [c.x, c.y, tip + 30], [c.x + 3, c.y, tip + 90]], r, red);
    add(new T.CylinderGeometry(r + .75, r + .75, 2.6, 40), nylon, [c.x, c.y, tip - 3.6]).rotation.x = Math.PI / 2;
    add(new T.BoxGeometry(4.8, 4, 4.2), nylon, [c.x, c.y + r + 1.6, tip - 3.6]); add(new T.BoxGeometry(1.1, 9, 2.4), nylon, [c.x - .6, c.y + r + 6, tip - 3.6]).rotation.z = .25;
    sub('lead');
    const k = box('J202'), kc = k.getCenter(new T.Vector3());
    add(new T.BoxGeometry(9.6, 7.6, 13), mat(0xe9e6dc, {roughness:.55}), [kc.x, 5, k.max.z + 4]);
    // AEM's harness 30-3427, as INSTALL.md lists it: column from the left, upper row or not, colour
    [[0, 1, '#2f8f46'], [1, 1, '#e8832a'], [2, 1, '#c8281e'], [0, 0, '#f2f2ee'], [2, 0, '#222222'], [3, 0, '#7a4a2a']].forEach(([col, up, c]) => { const x = kc.x + (col - 1.5) * 2, y = up ? 6.2 : 3.8;
      tube([[x, y, k.max.z + 9], [x, y, k.max.z + 20], [x - 2, y, k.max.z + 90]], .8, mat(c, {roughness:.7})); });
    sub('usb');
    const s = box('J204'), sx = s.getCenter(new T.Vector3()).x;
    add(new T.BoxGeometry(8.4, 2.6, 6), mat(0xc9ccd0, {metalness:1, roughness:.3}), [sx, 3.2, s.max.z + 1]); add(new T.BoxGeometry(11.6, 6.2, 18), dark, [sx, 3.4, s.max.z + 12.6]);
    tube([[sx, 3.4, s.max.z + 20], [sx, 3.4, s.max.z + 36], [sx, 3.4, s.max.z + 90]], 2, dark);
    return {barb:[bb.min.toArray(), bb.max.toArray()], tip};
  },
  look(at, from, fov, extras){    // mm from the board's middle; returns where the parts are in the picture (0 to 1)
    const pcb = board(), o = pcb.group.position, T = THREE; anim = null;
    this.ex.visible = extras.length > 0; for (const q of this.ex.children) q.visible = extras.includes(q.name);
    // straight down, the black board mirrors the studio's overhead light: less reflection there
    scene.traverse(q => { for (const m of [q.material].flat()) if (m && 'envMapIntensity' in m) { m.userData.env ??= m.envMapIntensity; m.envMapIntensity = m.userData.env * (extras.length ? 1 : .05); } });
    controls.enableDamping = false; controls.maxDistance = 1e6; controls.minDistance = 1; controls.maxPolarAngle = Math.PI; camera.fov = fov;
    controls.target.set(at[0] + o.x, at[1] + o.y, at[2] + o.z); camera.position.set(from[0] + o.x, from[1] + o.y, from[2] + o.z);
    const d = camera.position.distanceTo(controls.target); camera.near = Math.max(1, d - 260); camera.far = d + 400; camera.updateProjectionMatrix(); controls.update(); camera.updateMatrixWorld(true);
    renderer.shadowMap.needsUpdate = true;
    const px = (x, y, z) => { const p = new T.Vector3(x, y, z).project(camera); return [(p.x + 1) / 2, (1 - p.y) / 2]; }, r = {};
    for (const p of parts) if (/^(J20\d|U202|D3)$/.test(p.ref)) { const c = p.box.getCenter(new T.Vector3()); r[p.ref] = px(c.x, p.box.max.y, c.z); }
    r.holes = pcb.holes.map(([x, y]) => px(o.x + x - pcb.centre[0], o.y + 1.6, o.z + y - pcb.centre[1]));
    r.left = px(o.x - 77, o.y + 1.6, o.z + 78)[0]; r.right = px(o.x + 77, o.y + 1.6, o.z + 78)[0]; r.edge = px(o.x, o.y + 1.6, o.z + 77.5105 + 4)[1];
    return r; }});
'''


def draw(a):
    from playwright.sync_api import sync_playwright
    html = R.page(); tail = R.PATCH[-1][1]
    html = html.replace(tail, tail + JS, 1)

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *x):
            pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=R.VIEWER))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_port}/'

    def cdn(route):
        f = os.path.join(a.three, route.request.url.split('three@0.160.0/')[1])
        route.fulfill(path=f, content_type='application/javascript') if os.path.exists(f) else route.abort()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chrome, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        for k in a.boards or R.YEARS:
            pg = b.new_page(viewport={'width': 1200, 'height': 900}, device_scale_factor=2, reduced_motion='reduce')
            pg.set_default_timeout(600000); pg.on('pageerror', lambda e: print('page error:', e))
            pg.route(base + 'index.html*', lambda r: r.fulfill(body=html, content_type='text/html; charset=utf-8'))
            if a.three:
                pg.route('https://cdn.jsdelivr.net/**', cdn)
            pg.goto(f'{base}index.html?board={R.YEARS[k]}'); pg.add_style_tag(content=R.CSS)
            pg.wait_for_function('window.shot && window.shot.ready()'); pg.wait_for_timeout(1500)

            def snap(name):
                pg.wait_for_timeout(500); open(f'{a.out}/{k}_{name}.png', 'wb').write(base64.b64decode(pg.evaluate('window.shot.png()'))); print(k, name, flush=True)
            if not a.no_iso:
                pg.evaluate("window.shot.show('')"); snap('iso')
            print(k, pg.evaluate('window.shot.extras()'))
            views = {'top': ([0, 0, 0], [0, 1010, .05], 11.6, [])}
            if k == '9697':
                views.update(CLOSE)
            for n, (at, frm, fov, extras) in views.items():
                r = pg.evaluate('([a, f, v, e]) => window.shot.look(a, f, v, e)', [at, frm, fov, extras])
                snap(n); json.dump(r, open(f'{a.out}/{k}_{n}.json', 'w'))
            pg.close()
        b.close()
    srv.shutdown()


def finish(a):
    import numpy as np
    from PIL import Image

    def load(name):
        im = Image.open(f'{a.out}/{name}.png').convert('RGBA'); flat = Image.new('RGB', im.size, 'white'); flat.paste(im, mask=im.getchannel('A')); return flat

    def jpg(im, path, q=86):
        im.save(path, quality=q, optimize=True, progressive=True)
        print('wrote', os.path.relpath(path, R.ROOT), im.size)

    def frame(im, W=2000, H=1300, m=.06):
        ys, xs = np.nonzero(np.asarray(im).min(axis=2) < 246); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
        s = min(W * (1 - 2 * m) / im.width, H * (1 - 2 * m) / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        c = Image.new('RGB', (W, H), 'white'); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); return c
    assets = os.path.join(WEB, 'theme', 'assets')
    for k in R.YEARS:
        c = frame(load(f'{k}_iso')); jpg(c, f'{assets}/render-assembly-{k}-2000.jpg'); jpg(c.resize((1200, 780), Image.LANCZOS), f'{assets}/render-assembly-{k}-1200.jpg')
        shutil.copyfile(f'{assets}/render-assembly-{k}-2000.jpg', f'{WEB}/product-images/ecu-{k}.jpg')
        if k == '9697':
            d = frame(load(f'{k}_iso'), 1200, 732, .05); jpg(d, f'{WEB}/site/pages/design-board.jpg')
    # taken apart: the README's picture, upright
    c = frame(Image.open(os.path.join(R.ROOT, 'images', 'one-board_layers.jpg')).convert('RGB'), 1200, 1500, .02)
    jpg(c, f'{assets}/render-assembly-lifted-1200.jpg'); jpg(c, f'{WEB}/product-images/exploded.jpg')
    out = {}
    for k, y in R.YEARS.items():
        im, at = load(f'{k}_top'), json.load(open(f'{a.out}/{k}_top.json')); ys, xs = np.nonzero(np.asarray(im).min(axis=2) < 200); m = 24
        box = (max(0, xs.min() - m), max(0, ys.min() - m), min(im.width, xs.max() + m), min(im.height, ys.max() + m)); c = im.crop(tuple(int(v) for v in box)); f = 1100 / c.width
        put = lambda q: [round((q[0] * im.width - box[0]) * f), round((q[1] * im.height - box[1]) * f)]
        c = c.resize((1100, round(c.height * f)), Image.LANCZOS); jpg(c, f'{INSTALL}/install-{y}.jpg')
        out[k] = {'w': c.width, 'h': c.height, 'at': {r: put(at[r]) for r in WANT}, 'holes': [put(q) for q in at['holes']]}
        if k == '9697':       # the edge with the plugs: the board's last 40 mm; mm count from its left edge
            L, px = at['left'] * im.width, (at['right'] - at['left']) * im.width / 154; bottom = at['edge'] * im.height
            e = im.crop((int(L - 5 * px), int(bottom - 40 * px), int(L + 160 * px), int(bottom + 4 * px))); f = 1100 / e.width; e = e.resize((1100, round(e.height * f)), Image.LANCZOS)
            jpg(e, f'{INSTALL}/install-edge.jpg'); out['edge'] = {'w': e.width, 'h': e.height, 'x0': round(5 * px * f, 1), 'mm': round(px * f, 3), 'bottom': round(40 * px * f)}
    for n in CLOSE:
        c = load(f'9697_{n}').resize((1200, 900), Image.LANCZOS); jpg(c, f'{INSTALL}/install-{n}.jpg'); out[n] = {'w': 1200, 'h': 900}
    json.dump(out, open(f'{INSTALL}/boards.json', 'w'), indent=1)
    theme = os.path.join(WEB, 'theme')
    with zipfile.ZipFile(os.path.join(WEB, 'mono-theme.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.path.relpath(os.path.join(d, f), theme) for d, _, fs in os.walk(theme) for f in fs):
            z.write(os.path.join(theme, f), f)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', required=True); ap.add_argument('--three'); ap.add_argument('--chrome'); ap.add_argument('--finish', action='store_true'); ap.add_argument('--no-iso', action='store_true', help='not the slanted view'); ap.add_argument('boards', nargs='*')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    finish(a) if a.finish else draw(a)
