#!/usr/bin/env python3
"""The README's renders of the two-board design: the 3D viewer with black solder mask and gold pads.

  images/daughterboard.jpg, images/assembly_1989-95.jpg, images/assembly_lifted.jpg      (README)
  boards/mother/<years>/renders/assembly.jpg, assembly_lifted.jpg   (each motherboard with the daughterboard on it)
The combined boards' pictures come from render_one_board.py (README) and render_site.py (website).

usage: scripts/render_photos.py --three <dir> --assets <dir> [--build]
  <dir> for --three is the unpacked three.js 0.160.0 npm package (as for scripts/annotate.py).
  --assets is a scratch folder for the black-mask copy of the viewer's assets; --build fills it first by running
  viewer/pcb3d.py on every board with MASK=black FINISH=enig (one board at a time: two at once need too much memory).
Needs what viewer/pcb3d.py and scripts/annotate.py need (KiCad, trimesh, cascadio, gltfpack, Playwright, Pillow).
The pictures are the viewer's own default views, cropped; the crop boxes below are fixed so a re-render lines up
with the picture it replaces.
"""
import argparse, functools, http.server, os, shutil, socket, subprocess, sys, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWER = os.path.join(ROOT, 'viewer')
BOARDS = [   # (board file, asset prefix, pcb3d kind)
    ('boards/daughter/miata_ecu_daughter.kicad_pcb', '', 'daughter'),
    ('boards/mother/1989-95/miata_mb_8995.kicad_pcb', 'mb8995_', 'mb:mb_na6'),
    ('boards/mother/1996-97/miata_mb_9697.kicad_pcb', 'mb9697_', 'mb:mb_na96'),
    ('boards/mother/1999-2000/miata_mb_9900.kicad_pcb', 'mb9900_', 'mb:mb_nb1'),
    ('boards/mother/2001-05/miata_mb_0105.kicad_pcb', 'mb0105_', 'mb:mb_nb2'),
]
# README pictures: canvas screenshots at a 2000 x 1150 window, cropped to (x, y, w, h)
README = {'daughterboard': (5, 92, 1546, 814), 'assembly_1989-95': (32, 12, 1448, 1034), 'assembly_lifted': (32, 12, 1448, 1034)}
HIDE = '.views,.status,.scale,.tip{display:none!important}'
# each motherboard folder gets the viewer's assembled view of its board, flat and lifted, cropped to the boards
FOLDERS = {'8995': '1989-95', '9697': '1996-97', '9900': '1999-2000', '0105': '2001-05'}


def trim(im, pad=28, tol=10, edge=40):
    """crop a canvas shot to what differs from the background, plus a margin. The viewer's background is a vertical
    gradient (and the canvas has rounded corners), so each row is compared with that row's own pixels near both edges"""
    import numpy as np
    a = np.asarray(im, dtype=np.int16)
    bg = (a[:, edge:edge + 1, :] + a[:, -edge - 1:-edge, :]) // 2
    mask = np.abs(a - bg).max(axis=2) > tol
    mask[:, :edge] = mask[:, -edge:] = False
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def build(assets):
    os.makedirs(assets, exist_ok=True)
    env = dict(os.environ, MASK='black', FINISH='enig', OUTDIR=assets)
    for board, pre, kind in BOARDS:
        print('assets:', board, flush=True)
        subprocess.run([sys.executable, os.path.join(VIEWER, 'pcb3d.py'), os.path.join(ROOT, board), pre, kind],
                       env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def serve(directory):
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Quiet, directory=directory))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--three', required=True); ap.add_argument('--assets', required=True)
    ap.add_argument('--build', action='store_true')
    ap.add_argument('--settle', type=float, default=8.0, help='seconds to let the renderer finish each view')
    a = ap.parse_args()
    global Image
    from PIL import Image
    from playwright.sync_api import sync_playwright
    if a.build:
        build(a.assets)
    shutil.copyfile(os.path.join(VIEWER, 'all_boards.html'), os.path.join(a.assets, 'index.html'))
    raw = os.path.join(a.assets, 'shots'); os.makedirs(raw, exist_ok=True)
    three = os.path.abspath(a.three)
    srv, port = serve(a.assets)

    def cdn(route):
        f = os.path.join(three, route.request.url.split('three@0.160.0/')[1])
        route.fulfill(path=f, content_type='application/javascript') if os.path.exists(f) else route.abort()

    def loaded(pg, settle):
        pg.wait_for_function("document.getElementById('loading').hidden", timeout=900000); time.sleep(settle)

    def click(pg, sel):
        pg.eval_on_selector(sel, 'b => b.click()')

    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = b.new_page(viewport={'width': 2000, 'height': 1150}, device_scale_factor=1)
        pg.route('https://cdn.jsdelivr.net/**', cdn)
        pg.goto(f'http://127.0.0.1:{port}/index.html'); loaded(pg, 2)
        pg.add_style_tag(content=HIDE); time.sleep(a.settle)
        pg.locator('#c').screenshot(path=f'{raw}/readme_daughterboard.png', timeout=300000)
        click(pg, '#m-a'); loaded(pg, a.settle)
        pg.locator('#c').screenshot(path=f'{raw}/readme_assembly_1989-95.png', timeout=300000)
        click(pg, '#t-lift'); time.sleep(a.settle)
        pg.locator('#c').screenshot(path=f'{raw}/readme_assembly_lifted.png', timeout=300000)
        click(pg, '#t-lift'); time.sleep(a.settle)
        for key, folder in FOLDERS.items():
            if key != '8995':                                  # the assembled view opens on 1989-95
                click(pg, f'#years [data-y="{key}"]'); loaded(pg, a.settle)
            for lifted in (False, True):
                if lifted:
                    click(pg, '#t-lift'); time.sleep(a.settle)
                f = f'{raw}/folder_{key}{"_lifted" if lifted else ""}.png'
                pg.locator('#c').screenshot(path=f, timeout=300000)
                out = os.path.join(ROOT, 'boards', 'mother', folder, 'renders', 'assembly_lifted.jpg' if lifted else 'assembly.jpg')
                trim(Image.open(f).convert('RGB')).save(out, quality=88, optimize=True, progressive=True)
                print('wrote', os.path.relpath(out, ROOT))
            click(pg, '#t-lift'); time.sleep(a.settle)
        pg.close()
        for name, (x, y, w, h) in README.items():
            im = Image.open(f'{raw}/readme_{name}.png').convert('RGB').crop((x, y, x + w, y + h))
            im.save(os.path.join(ROOT, 'images', name + '.jpg'), quality=88, optimize=True, progressive=True)
            print('wrote images/' + name + '.jpg')
        b.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
