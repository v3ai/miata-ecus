"""merged_base.py <year module> <motherboard.kicad_pcb (KiCad 7)> <merged.kicad_sch> <out.kicad_pcb>

The motherboard's half of a merged board, before the core goes in (core_stamp.py): the released motherboard without its
lands JD1 / JD2, tracks and vias, on four layers, its parts renumbered (merged_common.py) and tied to the merged schematic.
The ground pour is on every layer (on In2 round the core's +3V3 pour). The net tie NT201 is put under J2-39/40.
A line on the silkscreen shows where the daughterboard is.
"""
import importlib
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core_stamp as CS
import merged_common as MC

NEW = lambda name: uuid.uuid5(uuid.NAMESPACE_URL, 'miata-ecus merged ' + name)                         # noqa: E731
LAYERS = ('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu')
TIE_VIAS = ((-1.65, 0), (1.65, 0), (-1.65, 1.6), (0, 1.6), (1.65, 1.6))                               # round its ground pad

FRAME, FRAME_R = 1.3, 3.0


def symbol_paths(sch):
    """{ref: /sheet/symbol} of the merged schematic's own sheets"""
    out, root = {}, open(sch).read()
    for u, f in re.findall(r'\(uuid ([0-9a-f-]{36})\) \(property "Sheetname" "[^"]*".*?\(property "Sheetfile" "([^"]+)"', root):
        if '/' in f:
            continue                                             # the daughterboard's box
        for b in CS.blocks(open(os.path.join(os.path.dirname(sch), f)).read()):
            if b.startswith('(symbol (lib_id'):
                out[re.search(r'"Reference" "([^"]+)"', b)[1]] = f'/{u}/{re.search(r"[(]uuid ([0-9a-f-]{36})[)]", b)[1]}'
    return out


def frame():
    """the daughterboard's place on the silkscreen: its outline, FRAME mm further out so that it goes round the two rows of holes"""
    (x0, y0, x1, y1), r = CS.OUTLINE, FRAME_R
    x0, x1, y0, y1 = x0 + CS.DX - FRAME, x1 + CS.DX + FRAME, y0 + CS.DY - FRAME, y1 + CS.DY + FRAME
    k = r * (1 - .5 ** .5)
    P = lambda *q: ' '.join(f'({n} {CS.num(a)} {CS.num(b)})' for n, (a, b) in zip(('start', 'end') if len(q) == 2 else ('start', 'mid', 'end'), q))   # noqa: E731
    items = [('gr_line', P((x0 + r, y0), (x1 - r, y0))), ('gr_line', P((x1, y0 + r), (x1, y1 - r))),
             ('gr_line', P((x1 - r, y1), (x0 + r, y1))), ('gr_line', P((x0, y1 - r), (x0, y0 + r))),
             ('gr_arc', P((x0, y0 + r), (x0 + k, y0 + k), (x0 + r, y0))), ('gr_arc', P((x1 - r, y0), (x1 - k, y0 + k), (x1, y0 + r))),
             ('gr_arc', P((x1, y1 - r), (x1 - k, y1 - k), (x1 - r, y1))), ('gr_arc', P((x0 + r, y1), (x0 + k, y1 - k), (x0, y1 - r)))]
    return [f'({t} {at}\n    (stroke (width 0.2) (type solid)) (layer "F.SilkS") (tstamp {NEW(f"daughterboard frame {i}")}))' for i, (t, at) in enumerate(items)]


def tie(nets, ref, path):
    x, y, a = MC.TIE_AT
    x, y = x + 100, y + 50
    t = lambda k: NEW(f'net tie {k}')                                                                   # noqa: E731
    text = '(effects (font (size 1 1) (thickness 0.15)))'
    fp = f'''(footprint "{MC.TIE['fp']}" (layer "F.Cu")
    (tstamp {t(0)})
    (at {x} {y} {a})
    (descr "Net tie, 2 pin, 2.0mm square SMD pads")
    (tags "net tie")
    (path "{path}")
    (zone_connect 2)
    (attr exclude_from_pos_files exclude_from_bom allow_missing_courtyard)
    (net_tie_pad_groups "1, 2")
    (fp_text reference "{ref}" (at 0 -2 {a}) (layer "F.SilkS") hide {text} (tstamp {t(1)}))
    (fp_text value "{MC.TIE['value']}" (at 0 2 {a}) (layer "F.Fab") hide {text} (tstamp {t(2)}))
    (fp_poly (pts (xy -2 -1) (xy 2 -1) (xy 2 1) (xy -2 1)) (stroke (width 0) (type solid)) (fill solid) (layer "F.Cu") (tstamp {t(3)}))
    (pad "1" smd circle (at -2 0 {a}) (size 2 2) (layers "F.Cu") (net {nets['HTR_GND']} "HTR_GND") (tstamp {t(4)}))
    (pad "2" smd circle (at 2 0 {a}) (size 2 2) (layers "F.Cu") (net {nets['GND']} "GND") (tstamp {t(5)}))
  )'''
    vias = [f'(via (at {CS.num(x + dx)} {CS.num(y + 2 + dy)}) (size 0.7) (drill 0.35) (layers "F.Cu" "B.Cu") (net {nets["GND"]}) (tstamp {t(10 + i)}))'
            for i, (dx, dy) in enumerate(TIE_VIAS)]
    return [fp] + vias


def main(module, src, sch, dst):
    M = importlib.import_module(module)
    core, mb = MC.parts(module)
    want, where, path = {p['ref']: p for p in mb}, MC.placement(module), symbol_paths(sch)
    refs = [p['ref'] for p in MC.mb_parts(module)]
    donor = {CS.kind(b): b for b in CS.blocks(open(CS.SOURCE).read()) if CS.kind(b) in ('layers', 'setup')}
    nets, body, head = {'': 0}, [], []
    text = open(src).read()
    sheet = re.search(r'"(/[^"/]+/)AUX_VBAT"', text)[1]                 # a net of one sheet carries its name; mb_altpu.py left it out
    items = CS.blocks(text.replace('"ALT_PU"', f'"{sheet}ALT_PU"'))
    for b in items:
        if CS.kind(b) == 'net':
            m = CS.NET.match(b)
            nets[m[2]] = int(m[1])
    nets['HTR_GND'] = max(nets.values()) + 1
    done = set()
    for b in items:
        k = CS.kind(b)
        if k in ('segment', 'via', 'net'):
            continue
        if k in ('layers', 'setup'):
            head.append(donor[k])
        elif k in ('version', 'generator', 'general', 'paper', 'title_block'):
            head.append(b)
        elif k == 'footprint':
            r = CS.ref_of(b)
            if r in MC.LANDS:
                continue
            new = MC.renumber(r)
            b = b.replace(f'(fp_text reference "{r}"', f'(fp_text reference "{new}"')
            b = re.sub(r'\(path "[^"]*"\)', f'(path "{path[new]}")', b)
            if r in MC.MOVED:
                mx, my, a = MC.MOVED[r]
                b, n = re.subn(r'\n    \(at -?[\d.]+ -?[\d.]+\)', f'\n    (at {CS.num(mx + 100)} {CS.num(my + 50)})', b, count=1)
                assert n == 1 and a == 0
            x, y = map(float, re.search(r'\(at (-?[\d.]+) (-?[\d.]+)', b).groups())
            assert abs(x - 100 - where[new][0]) < .05 and abs(y - 50 - where[new][1]) < .05, (new, x, y, where[new])
            got = {p: n.split('/')[-1] for p, n in re.findall(r'\(pad "([^"]+)"(?:(?!\(pad ).)*?\(net \d+ "([^"]*)"\)', b, re.S)}
            for p, n in want[new]['pads'].items():
                assert got.get(p, '') == n or not n, (new, p, n, got.get(p))
            done.add(new); body.append(b)
        elif k == 'gr_text':
            t = re.match(r'\(gr_text "([^"]*)"', b)[1]
            if t in MC.LANDS:
                continue
            if t.startswith('Miata ECU motherboard'):
                b = b.replace(t, f'Miata ECU {t.split("motherboard ")[1].split(" rev")[0]} rev {MC.REVS[module]}')
            assert not set(re.findall(r'\b[A-Z]+\d+\b', t)) & set(refs), t
            body.append(b)
        elif k == 'gr_line' and '"F.SilkS"' in b:
            continue                                            # the module's outline as the two-board version prints it; frame() draws the merged one
        elif k == 'zone':
            assert 'net_name "GND"' in b
            if '"F.Cu"' in b.split('(tstamp')[0]:
                outline = CS.without_fill(b).replace('(connect_pads (clearance 0.3))', '(connect_pads (clearance 0.25))').replace(
                    '(min_thickness 0.25)', '(min_thickness 0.2)')
        else:
            assert k in ('gr_line', 'gr_arc'), k
            body.append(b)
    t = MC.renumber('NT1')
    body += tie(nets, t, path[t]) + frame()
    assert done | {t} == set(want), done ^ set(want)
    for l in LAYERS:
        body.append(re.sub(r'\(tstamp [^)]*\)', f'(tstamp {NEW("ground " + l)})', outline.replace('(layer "F.Cu")', f'(layer "{l}")'), count=1))
    table = [f'(net {c} "{n}")' for n, c in nets.items()]
    open(dst, 'w').write('(kicad_pcb ' + ' '.join(head[:2]) + '\n  ' + '\n  '.join(head[2:] + table + body) + '\n)\n')
    print(f'merged_base: {len(done) + 1} motherboard parts, ground pour on {len(LAYERS)} layers')


if __name__ == '__main__':
    main(*sys.argv[1:5])
