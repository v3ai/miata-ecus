"""core_stamp.py: puts the daughterboard's PCB ("the core") into a merged board, or checks that it is still the same one.

  core_stamp.py stamp <merged.kicad_pcb> <merged.kicad_sch> <out.kicad_pcb>   takes the old core out, puts today's in
  core_stamp.py check <merged.kicad_pcb>                                  exit 1 if the core differs from daughterboard/

The one source is daughterboard/miata_ecu_daughter.kicad_pcb. Its parts, tracks, vias, pours and printing go in at
(+14.5, +42) mm, locked, and in a group named CORE. Never edit them in the merged board: edit the daughterboard and stamp
again. What changes on the way:
  - nets: a daughterboard-only net gets the box's name in front (/Outputs/INJ2_CL -> /Daughterboard/Outputs/INJ2_CL);
  - J1 / J2: where the half-holes were, same pins, same places, each connection point is a 1.6 mm copper disc on the top
    and one on the bottom, under solder mask, joined through all layers by 0.3 mm vias, closed by the solder mask (four for power
    and ground, one for a signal). A track that ended off a half-hole's middle gets a short piece to the disc's middle;
  - ground: the merged board has one ground pour a layer, over all of it, so the core's own three stay behind; its ground
    pads keep their solid joint to the pour. The +3V3 pour on In2 is cut to the core's outline;
  - the board outline stays behind, and pour fills are left out: KiCad fills them on the merged board.
Works on the text of KiCad 7 files (like backport_copper.py), so an unchanged daughterboard gives an unchanged core.
"""
import math
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from merged_common import BOX, DX, DY

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', 'daughterboard', 'miata_ecu_daughter.kicad_pcb')
OUTLINE = (100.0, 52.75, 225.0, 123.25)                        # the daughterboard, in its own file
POWER = ('GND', 'HTR_GND', 'LSU_HTR_N', 'V5_SENS', 'USB_VBUS')      # on J2; all of J1 counts as power
GROUP = 'CORE'
NET = re.compile(r'\(net (\d+) "((?:[^"\\]|\\.)*)"\)')
PAD = (r'thru_hole roundrect (\(at [^)]*\)) \(size (?:2\.6|1\.7) 1\.6\) \(drill 1\) \(property pad_prop_castellated\) '
       r'(\(layers [^)]*\)) \(roundrect_rratio 0\.25\)')


def blocks(text):
    """the top-level items of a board file"""
    out, depth, start, quoted, i = [], 0, 0, False, 0
    while i < len(text):
        c = text[i]
        if quoted:
            if c == '\\':
                i += 1
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c == '(':
            depth += 1
            if depth == 2:
                start = i
        elif c == ')':
            depth -= 1
            if depth == 1:
                out.append(text[start:i + 1])
        i += 1
    return out


def kind(b):
    return re.match(r'\((\w+)', b)[1]


def num(v):
    return f'{v:.6f}'.rstrip('0').rstrip('.')


def shift(b, keys):
    return re.sub(rf'\(({keys}) (-?[\d.]+) (-?[\d.]+)', lambda m: f'({m[1]} {num(float(m[2]) + DX)} {num(float(m[3]) + DY)}', b)


def merged_net(n):
    return f'/{BOX}{n}' if n.startswith('/') else n


def rename_nets(b, names):
    """nets by name only, `(net "x")`: the numbers are the merged board's own and are put in last"""
    b = NET.sub(lambda m: f'(net "{merged_net(m[2])}")', b)
    b = re.sub(r'\(net ([1-9]\d*)\)', lambda m: f'(net "{merged_net(names[m[1]])}")', b)      # (net 0): a keep-out
    return re.sub(r'\(net_name "([^"]*)"\)', lambda m: f'(net_name "{merged_net(m[1])}")', b)


def uid(b):
    return re.search(r'\(tstamp ([0-9a-f-]{36})\)', b)[1]


def ref_of(b):
    return re.search(r'\(fp_text reference "([^"]+)"', b)[1]


def without_fill(b):
    return b if '(filled_polygon' not in b else b[:b.index('(filled_polygon')].rstrip() + '\n  )'


def core():
    """{uuid: item text} of the daughterboard as it goes into a merged board, nets by name"""
    B = blocks(open(SOURCE).read())
    names = {m[1]: m[2] for b in B if kind(b) == 'net' for m in [NET.match(b)]}
    out = {}
    for b in B:
        k = kind(b)
        if k in ('segment', 'via'):
            t = shift(b, 'start|end|at').replace(f'({k} ', f'({k} locked ', 1)
        elif k in ('gr_text', 'gr_line', 'gr_arc', 'gr_poly', 'gr_circle', 'gr_rect'):
            if '"Edge.Cuts"' in b:
                continue
            assert k == 'gr_text', k
            t = shift(b, 'at').replace('(gr_text ', '(gr_text locked ', 1)
        elif k == 'zone':
            net = re.search(r'\(net_name "([^"]*)"\)', b)[1]
            if net == 'GND':
                continue
            t = without_fill(b)
            if net == '+3V3':                                    # drawn past the daughterboard's edge
                clip = lambda v, a, c: num(min(max(float(v), a), c))                                   # noqa: E731
                t = re.sub(r'\(xy (\S+) ([^)]+)\)', lambda m: f'(xy {clip(m[1], OUTLINE[0], OUTLINE[2])} {clip(m[2], OUTLINE[1], OUTLINE[3])})', t)
                t = re.sub(r'(\(hatch [^)]*\))', r'\1\n    (priority 1)', t, count=1)
            t = shift(t, 'xy').replace('(zone ', '(zone locked ', 1)
        elif k == 'footprint':
            t = re.sub(r'\(at (-?[\d.]+) (-?[\d.]+)', lambda m: f'(at {num(float(m[1]) + DX)} {num(float(m[2]) + DY)}', b, count=1)
            if '(zone ' in t:                                    # a footprint's own keep-out area (Tag-Connect) is in board coordinates
                i = t.index('(zone ')
                t = t[:i] + shift(t[i:], 'xy')
            t = re.sub(r'^\(footprint ("[^"]*")', r'(footprint \1 locked', t)
            if '(zone_connect' not in t.split('(fp_text')[0]:
                t = t.replace('(fp_text ', '(zone_connect 2)\n    (fp_text ', 1)
            t = t.replace('${KIPRJMOD}/../', '${KIPRJMOD}/../../')     # our 3D models, seen from merged/<year>/
            if ref_of(t) in ('J1', 'J2'):
                t, n = re.subn(PAD, r'smd circle \1 (size 1.6 1.6) (layers "F.Cu")', t)
                assert n == 40, n
                t = re.sub(r'    \(pad "\d+" smd circle .*?\(tstamp ([^)]*)\)\)\n', both_sides, t, flags=re.S)
                t = t.replace('(attr through_hole ', '(attr smd ', 1)
                t = t.replace('Castellated_1x40_P2.54mm', 'CorePorts_1x40_P2.54mm').replace(
                    'Castellated edge, 40 plated half-holes, 2.54 mm pitch', 'The core\'s connection points: 40 discs on each side under solder mask, joined by vias, 2.54 mm pitch')
                t = re.sub(r'\(fp_line \(start [^)]*\) \(end [^)]*\)\s*\(stroke [^)]*\) \(type \w+\)\) \(layer "[FB]\.CrtYd"\) \(tstamp [^)]*\)\)\s*', '', t)
        elif k in ('version', 'generator', 'general', 'paper', 'title_block', 'layers', 'setup', 'net', 'property'):
            continue
        else:
            raise AssertionError(f'the daughterboard has a {k}: core_stamp.py does not know it')
        t = rename_nets(t, names)
        assert uid(t) not in out
        out[uid(t)] = t
    ports = nodes(out)
    out.update(stubs(out, ports)); out.update(node_vias(ports))
    return out


def both_sides(m):
    """a connection point is a copper disc on the top and one on the bottom, with no opening in the solder mask"""
    under = m[0].replace('"F.Cu"', '"B.Cu"').replace(m[1], str(uuid.uuid5(uuid.NAMESPACE_URL, m[1] + ' bottom')))
    return m[0] + under


def nodes(items):
    """the connection points: [(J1 or J2, pin, x, y, net)]"""
    out = []
    for t in items.values():
        if kind(t) == 'footprint' and ref_of(t) in ('J1', 'J2'):
            x, y, a = map(float, re.search(r'\(at (\S+) (\S+) ([^)]+)\)', t).groups())
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            for n, px, py, net in re.findall(r'\(pad "(\d+)" smd circle \(at (\S+) ([^\s)]+)[^)]*\) \(size [^)]*\) \(layers "F.Cu"\).*?\(net "([^"]*)"\)', t, re.S):
                px, py = float(px), float(py)
                out.append((ref_of(t), n, x + px * c + py * s, y - px * s + py * c, net))
    assert len(out) == 80, len(out)
    return out


def node_vias(ports):
    """what joins a connection point's two discs and the inner layers: 0.3 mm vias, small enough to be plugged and covered by the solder mask.
    Four where power or ground goes through, one for a signal"""
    out = {}
    for ref, n, x, y, net in ports:
        for dx, dy in [(a, b) for a in (-.35, .35) for b in (-.35, .35)] if ref == 'J1' or net in POWER else [(0, 0)]:
            u = str(uuid.uuid5(uuid.NAMESPACE_URL, f'miata-ecus node {ref}-{n} {dx} {dy}'))
            out[u] = f'(via locked (at {num(x + dx)} {num(y + dy)}) (size 0.5) (drill 0.3) (layers "F.Cu" "B.Cu") (net "{net}") (tstamp {u}))'
    return out


def stubs(items, points):
    """the half-holes' pads were up to 2.6 mm long and a track could end anywhere on one: such an end gets a short track to
    the middle of the round disc that takes the pad's place"""
    ports, out, seen = [p[2:] for p in points], {}, set()
    for u, t in sorted(items.items(), key=lambda i: (-float((re.search(r'\(width (\S+)\)', i[1]) or '00')[1]) if kind(i[1]) == 'segment' else 0, i[0])):
        if kind(t) != 'segment':
            continue
        net = re.search(r'\(net "([^"]*)"\)', t)[1]
        for end in ('start', 'end'):
            ex, ey = map(float, re.search(rf'\({end} (\S+) ([^)]+)\)', t).groups())
            for x, y, n in ports:
                at = (ex, ey, re.search(r'\(layer [^)]*\)', t)[0])
                if n == net and abs(ex - x) <= 0.8 and abs(ey - y) <= 1.3 and math.hypot(ex - x, ey - y) > 0.3 and at not in seen:
                    seen.add(at)
                    new = uuid.uuid5(uuid.NAMESPACE_URL, f'{u} {end}')
                    s = re.sub(r'\(start [^)]*\) \(end [^)]*\)', f'(start {num(ex)} {num(ey)}) (end {num(x)} {num(y)})', t)
                    out[str(new)] = re.sub(r'\(tstamp [^)]*\)', f'(tstamp {new})', s)
    return out


def box_id(sch):
    """the id of the daughterboard's box in a merged board's root sheet"""
    return re.search(rf'\(uuid ([0-9a-f-]{{36}})\) \(property "Sheetname" "{BOX}"', open(sch).read())[1]


def split(text):
    """a merged board's items: (core's {uuid: text}, group or None, the others)"""
    B = blocks(text)
    group = [b for b in B if kind(b) == 'group' and b.startswith(f'(group "{GROUP}"')]
    inside = set(re.findall(r'[0-9a-f-]{36}', group[0].split('(members')[1])) if group else set()
    mine, rest = {}, []
    for b in B:
        if group and b is group[0]:
            continue
        u = re.search(r'\(tstamp ([0-9a-f-]{36})\)', b)
        if u and u[1] in inside and kind(b) != 'net':
            mine[u[1]] = b
        else:
            rest.append(b)
    return mine, inside, rest


def stamp(src, sch, dst):
    old, _, rest = split(open(src).read())
    new, box = core(), box_id(sch)
    nets = {m[2]: int(m[1]) for b in rest if kind(b) == 'net' for m in [NET.match(b)]}
    for t in new.values():
        for n in re.findall(r'\(net "([^"]*)"\)', t):
            nets.setdefault(n, max(nets.values()) + 1)
    lines = []
    for t in new.values():
        if kind(t) == 'zone':
            fill = old.get(uid(t), '').partition('(filled_polygon')
            if fill[1]:                                          # a pour that did not change keeps its fill; refill if anything else did
                t = t.rstrip()[:-1].rstrip() + '\n    ' + fill[1] + fill[2]
            t = re.sub(r'\(net "([^"]*)"\)', lambda m: f'(net {nets[m[1]]})', t)
        elif kind(t) in ('segment', 'via'):
            t = re.sub(r'\(net "([^"]*)"\)', lambda m: f'(net {nets[m[1]]})', t)
        else:
            t = re.sub(r'\(net "([^"]*)"\)', lambda m: f'(net {nets[m[1]]} "{m[1]}")', t)
        if kind(t) == 'footprint':
            t = re.sub(r'\(path "', f'(path "/{box}', t, count=1)
        lines.append(t)
    head = [b for b in rest if kind(b) in ('version', 'generator', 'general', 'paper', 'title_block', 'layers', 'setup')]
    body = [b for b in rest if b not in head and kind(b) != 'net']
    order = ('footprint', 'gr_line', 'gr_arc', 'gr_text', 'segment', 'via', 'zone', 'group')
    body = sorted(body + lines, key=lambda b: order.index(kind(b)))
    gid = uuid.uuid5(uuid.NAMESPACE_URL, 'miata-ecus merged board core')
    body.append(f'(group "{GROUP}" locked (id {gid})\n    (members\n      ' + '\n      '.join(new) + '\n    )\n  )')
    table = [f'(net {c} "{n}")' for n, c in sorted(nets.items(), key=lambda x: x[1])]
    open(dst, 'w').write('(kicad_pcb ' + ' '.join(head[:2]) + '\n\n  ' + '\n  '.join(head[2:] + table) + '\n\n  ' + '\n  '.join(body) + '\n)\n')
    print(f'core_stamp: {len(new)} items of the daughterboard in place')


def flat(t):
    """for comparing: nets by name, no footprint path, no fill, one kind of white space"""
    t = NET.sub(r'(net "\2")', without_fill(t))
    return re.sub(r'\s+', ' ', re.sub(r'\(path "[^"]*"\)', '', t)).replace(' )', ')')


def check(path):
    text = open(path).read()
    mine, inside, _ = split(text)
    names = {m[1]: m[2] for m in NET.finditer(text)}
    want, bad = core(), []
    for u in inside | set(want):
        if u not in want:
            bad.append(f'no longer in the daughterboard: {mine.get(u, u)[:90]}')
        elif u not in mine:
            bad.append(f'missing: {want[u][:90]}')
        elif flat(re.sub(r'\(net ([1-9]\d*)\)', lambda m: f'(net "{names[m[1]]}")', mine[u])) != flat(want[u]):
            bad.append(f'differs: {re.sub(chr(10), " ", want[u])[:90]}')
    for b in bad[:20]:
        print(' ', b)
    print(f'core: {len(want)} items, {len(bad)} differ from daughterboard/miata_ecu_daughter.kicad_pcb')
    return 1 if bad else 0


if __name__ == '__main__':
    if sys.argv[1] == 'stamp':
        stamp(*sys.argv[2:5])
    else:
        sys.exit(check(sys.argv[2]))
