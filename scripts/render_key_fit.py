"""render_key_fit.py <motherboard_key.kicad_pcb> <variant> <out dir>

Pictures of the daughterboard key (scripts/mockup_key.py) on the motherboard: <out dir>/fit_<variant>_right.png with
the module's outline (and its notches) placed the right way round, the posts in the notches, and
<out dir>/fit_<variant>_turned.png with it turned 180 degrees: each post then stands under solid board (red) and holds
the module 3 mm up, off every land.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from shapely.affinity import rotate
from shapely.geometry import Point, box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mockup_key import DX, DY, NOTCH_R, POST_D, VARIANTS, centre   # noqa: E402
from render_area import render                                    # noqa: E402

WIN = (98.0, 46.0, 256.0, 214.0)
MOD = (114.5, 94.75, 239.5, 165.25)          # the module's outline on the motherboard
MID = ((MOD[0] + MOD[2]) / 2, (MOD[1] + MOD[3]) / 2)


def module_outline(notches):
    m = box(MOD[0] + 2, MOD[1] + 2, MOD[2] - 2, MOD[3] - 2).buffer(2, resolution=16)
    for x, y in notches:
        m = m.difference(Point(x, y).buffer(NOTCH_R, resolution=32))
    return m


def draw(base, s, shape, posts, colour, label, hits):
    im = base.convert('RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    def px(p):
        return ((p[0] - WIN[0]) * s, (p[1] - WIN[1]) * s)

    d.polygon([px(p) for p in shape.exterior.coords], fill=colour + (90,), outline=colour + (255,), width=5)
    for (x, y), hit in zip(posts, hits):
        r = POST_D / 2 * s
        c = px((x, y))
        col = (220, 30, 30, 255) if hit else (255, 170, 0, 255)
        d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=col, outline=(0, 0, 0, 255), width=3)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 44)
    except OSError:
        f = ImageFont.load_default()
    d.rectangle((0, 0, im.width, 70), fill=(255, 255, 255, 230))
    d.text((20, 10), label, fill=(0, 0, 0, 255), font=f)
    return Image.alpha_composite(im, ov).convert('RGB')


def main(board, variant, out):
    base_png = os.path.join(out, f'_base_{variant}.png')
    s = render(board, base_png, WIN, 'F.Cu,F.SilkS,F.Fab,Edge.Cuts', 2000)
    base = Image.open(base_png)
    os.remove(base_png)
    posts = [(centre(e, a)[0] + DX, centre(e, a)[1] + DY) for e, a in VARIANTS[variant]]
    right = module_outline(posts)
    turned = rotate(right, 180, origin=MID)
    draw(base, s, right, posts, (40, 160, 60), f'Key {variant}: module the right way round, posts in the notches',
         [False] * len(posts)).save(os.path.join(out, f'fit_{variant}_right.png'))
    hits = [turned.intersects(Point(p).buffer(POST_D / 2)) for p in posts]
    assert all(hits), 'a post fits a notch with the module turned'
    draw(base, s, turned, posts, (200, 40, 40), f'Key {variant}: module turned 180 degrees, posts under solid board',
         hits).save(os.path.join(out, f'fit_{variant}_turned.png'))
    print(f'{variant}: right way round, posts clear of the module: '
          f'{all(not right.intersects(Point(p).buffer(POST_D / 2)) for p in posts)}; turned, every post blocked: {all(hits)}')


if __name__ == '__main__':
    main(*sys.argv[1:4])
