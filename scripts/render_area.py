"""render_area.py <board.kicad_pcb> <out.png> <x0> <y0> <x1> <y1> [layers] [width px]

A PNG of one window of a board (board mm) through KiCad 7's PDF plot and Ghostscript, for machines without
rsvg-convert. Plotted from a copy on an A3 page, so nothing up to y 297 / x 420 falls off the page.
Also importable: render(board, out, (x0, y0, x1, y1), layers, width) returns the scale in px per mm.
"""
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image


def render(board, out, win, layers='F.Cu,F.SilkS,F.Fab,Edge.Cuts', width=2000):
    x0, y0, x1, y1 = win
    with tempfile.TemporaryDirectory() as t:
        b = os.path.join(t, 'b.kicad_pcb')
        with open(board) as f:
            s = f.read()
        with open(b, 'w') as f:
            f.write(re.sub(r'\(paper "[^"]*"\)', '(paper "A3")', s, count=1))
        subprocess.run(['kicad-cli', 'pcb', 'export', 'pdf', '-l', layers, '-o', os.path.join(t, 'b.pdf'), b],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(['gs', '-q', '-dNOPAUSE', '-dBATCH', '-sDEVICE=png16m', '-r300',
                        '-sOutputFile=' + os.path.join(t, 'b.png'), os.path.join(t, 'b.pdf')], check=True)
        im = Image.open(os.path.join(t, 'b.png'))
        s = im.width / 420.0
        c = im.crop((int(x0 * s), int(y0 * s), int(x1 * s), int(y1 * s)))
        h = c.height * width // c.width
        c.resize((width, h), Image.LANCZOS).save(out)
    return width / (x1 - x0)


if __name__ == '__main__':
    a = sys.argv[1:]
    render(a[0], a[1], tuple(float(v) for v in a[2:6]), *(a[6:7] or []), *(int(v) for v in a[7:8]))
