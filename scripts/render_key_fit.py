"""render_key_fit.py <motherboard_key.kicad_pcb> <out dir>

Pictures of the daughterboard key (scripts/mockup_key.py) on the motherboard, the whole board and a close-up of the
notch: fit_right*.png with the module's outline placed the right way round, D5 in its notch (orange), and
fit_turned*.png with the module turned 180 degrees: D5's body then lies under solid board (red) and holds the module up,
off its lands. Checks the geometry and stops if D5 touches the module the right way round or misses it turned.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from shapely.affinity import rotate
from shapely.geometry import Point, box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mockup_key import DX, DY, EDGE_X, MID_Y, NOTCH_R, key_rects   # noqa: E402
from render_area import render                                    # noqa: E402

MOD = (114.5, 94.75, 239.5, 165.25)          # the module's outline on the motherboard
MID = ((MOD[0] + MOD[2]) / 2, (MOD[1] + MOD[3]) / 2)
WINS = {'': (98.0, 46.0, 256.0, 214.0), '_closeup': (228.0, 120.0, 250.0, 140.0)}


def module_outline():
    m = box(MOD[0] + 2, MOD[1] + 2, MOD[2] - 2, MOD[3] - 2).buffer(2, resolution=16)
    return m.difference(Point(EDGE_X + DX, MID_Y + DY).buffer(NOTCH_R, resolution=64))


def draw(base, win, s, shape, colour, label, hit):
    im = base.convert('RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    def px(p):
        return ((p[0] - win[0]) * s, (p[1] - win[1]) * s)

    d.polygon([px(p) for p in shape.exterior.coords], fill=colour + (90,), outline=colour + (255,), width=4)
    col = (220, 30, 30, 230) if hit else (255, 170, 0, 230)
    for x0, y0, x1, y1 in key_rects('mother'):
        d.rectangle((*px((x0, y0)), *px((x1, y1))), outline=(0, 0, 0, 255), width=2)
    x0, y0, x1, y1 = key_rects('mother')[0]
    d.rectangle((*px((x0, y0)), *px((x1, y1))), fill=col, outline=(0, 0, 0, 255), width=3)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
    except OSError:
        f = ImageFont.load_default()
    d.rectangle((0, 0, im.width, 60), fill=(255, 255, 255, 230))
    d.text((16, 8), label, fill=(0, 0, 0, 255), font=f)
    return Image.alpha_composite(im, ov).convert('RGB')


def main(board, out):
    right = module_outline()
    turned = rotate(right, 180, origin=MID)
    body = box(*key_rects('mother')[0])
    parts = [box(*r) for r in key_rects('mother')]
    ok_right = not any(right.intersects(p) for p in parts)
    gap = min(right.distance(p) for p in parts)
    under = turned.intersection(body).area
    assert ok_right and under > 0, (ok_right, under)
    for tag, win in WINS.items():
        tmp = os.path.join(out, '_base.png')
        s = render(board, tmp, win, 'F.Cu,F.SilkS,F.Fab,Edge.Cuts', 2000)
        base = Image.open(tmp)
        os.remove(tmp)
        draw(base, win, s, right, (40, 160, 60), 'Right way round: D5 in the notch', False) \
            .save(os.path.join(out, f'fit_right{tag}.png'))
        draw(base, win, s, turned, (200, 40, 40), 'Turned 180 degrees: the module sits on D5', True) \
            .save(os.path.join(out, f'fit_turned{tag}.png'))
    print(f'right way round: D5 clear of the module by {gap:.2f} mm; turned: {under:.2f} mm2 of its body under the module')


if __name__ == '__main__':
    main(*sys.argv[1:3])
