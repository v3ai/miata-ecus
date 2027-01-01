#!/usr/bin/env python3
"""The README's pictures of the combined boards (boards/drafts/one-board), drawn by the 3D viewer.

  images/one-board_<years>.jpg         every year range, with its parts
  images/one-board_layers.jpg          1996-97, taken apart: the parts and the four copper layers

usage: scripts/render_one_board.py [--three <dir>] [--chrome <path>] [name ...]
  --three is the unpacked three.js 0.160.0 npm package; without it three.js comes from the viewer's CDN.
  name: only these pictures, e.g. one-board_1996-97
It reads viewer/ as it is, so after a board change run viewer/build_all.sh first.
Needs Playwright with Chromium (or --chrome), Pillow and numpy.
"""
import argparse, functools, http.server, io, os, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWER = os.path.join(ROOT, 'viewer')
SIZE, SCALE = (1600, 1200), 2          # the window, and pixels per CSS pixel: drawn at 3200 x 2400, then made smaller
YEARS = {'8993': '1989-93', '9495': '1994-95', '9697': '1996-97', '9900': '1999-2000', '0105': '2001-05'}
# name: board, what to show, width of the finished picture. Light, colours and camera are the viewer's own
SHOTS = {f'one-board_{y}': (k, '', 1800 if k == '9697' else 1200) for k, y in YEARS.items()}
SHOTS['one-board_layers'] = ('9697', 'layers', 1200)
# only the picture: no panel, no buttons
CSS = ('header,aside,.views,.skip,.loading,.tip,#tags{display:none!important}body,.app,main{display:block!important}'
       '.stage{position:fixed!important;inset:0!important;background:#fff!important}')
# changes to the page while it is served: full resolution, never the light mode, and handles for this script
PATCH = [('Math.min(devicePixelRatio, 1.5)', 'devicePixelRatio'),
         ('function watchFrameRate(now){', 'function watchFrameRate(now){ return;'),
         ('samples:4}', 'samples:8}'),
         ('window.viewerStarted = true;', '''window.viewerStarted = true;
window.shot = {ready: () => !!board().group && $('loading').hidden,
  async show(what){
    if (what === 'layers') { await setApart(true, {fly:false}); spreading = null; spread = 1; setLayers(); }
    home.pos.set(0, 0, 0); goHome(false, 'v-iso'); renderer.shadowMap.needsUpdate = true;
  },
  png(){ composer.render(); return canvas.toDataURL('image/png').split(',')[1]; }};''')]


def page():
    s = open(os.path.join(VIEWER, 'index.html'), encoding='utf-8').read()
    for old, new in PATCH:
        if s.count(old) != 1:
            raise SystemExit(f'viewer/index.html changed: {old!r} is there {s.count(old)} times, expected once')
        s = s.replace(old, new)
    return s


def finish(png, width, pad=0.02):
    """cropped to the board with its shadow, made smaller"""
    import numpy as np
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert('RGBA')
    flat = Image.new('RGB', im.size, 'white'); flat.paste(im, mask=im.getchannel('A'))           # the viewer's stage is white
    ys, xs = np.nonzero(np.asarray(flat).min(axis=2) < 246)
    p = int(flat.width * pad)
    flat = flat.crop((max(0, xs.min() - p), max(0, ys.min() - p), min(flat.width, xs.max() + p), min(flat.height, ys.max() + p)))
    return flat.resize((width, round(flat.height * width / flat.width)), Image.LANCZOS)


def main():
    import base64
    from playwright.sync_api import sync_playwright
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--three'); ap.add_argument('--chrome'); ap.add_argument('names', nargs='*')
    a = ap.parse_args()
    bad = [n for n in a.names if n not in SHOTS]
    if bad:
        ap.error(f'no such picture: {", ".join(bad)}. There are: {", ".join(SHOTS)}')
    html = page()

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *x):
            pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=VIEWER))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_port}/'

    def cdn(route):
        f = os.path.join(a.three, route.request.url.split('three@0.160.0/')[1])
        route.fulfill(path=f, content_type='application/javascript') if os.path.exists(f) else route.abort()

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chrome, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        for name in a.names or SHOTS:
            key, what, width = SHOTS[name]
            pg = b.new_page(viewport={'width': SIZE[0], 'height': SIZE[1]}, device_scale_factor=SCALE, reduced_motion='reduce')
            pg.set_default_timeout(600000)
            pg.on('pageerror', lambda e: print('page error:', e))
            pg.route(base + 'index.html*', lambda r: r.fulfill(body=html, content_type='text/html; charset=utf-8'))
            if a.three:
                pg.route('https://cdn.jsdelivr.net/**', cdn)
            pg.goto(f'{base}index.html?board={YEARS[key]}')
            pg.add_style_tag(content=CSS)
            pg.wait_for_function('window.shot && window.shot.ready()')
            pg.wait_for_timeout(1500)
            pg.evaluate('w => window.shot.show(w)', what)
            pg.wait_for_timeout(1000)
            png = base64.b64decode(pg.evaluate('window.shot.png()'))
            pg.close()
            out = os.path.join(ROOT, 'images', name + '.jpg')
            im = finish(png, width); im.save(out, quality=88, optimize=True, progressive=True)
            print(f'wrote images/{name}.jpg  {im.width} x {im.height}', flush=True)
        b.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
