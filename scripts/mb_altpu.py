"""mb_altpu.py <motherboard.kicad_pcb (KiCad 7), 1999-2000 or 2001-05 rev 0.16> <out.kicad_pcb> <9900 | 0105>

First step of the change order to motherboards rev 0.17 for 1999-2000 and 2001-05, scripts/mb_altpu.sh: the
alternator control wire's pull-up footprints, NOT FITTED (VERIFICATION.md, open item M5). The NB alternator's
regulator takes a logic-level PWM input on 1O (1999-2000) / 3M (2001-05), which the board drives with a low side
(OUT_ALT); whether the regulator pulls that wire up itself is not known until a car is measured. If it does not:
5 V (V5_EXT) -> D6 (1N4148W, SOD-123, anode at 5 V) -> R43 (1k 1206) -> OUT_ALT, as the MS3 and ECUMaster set-ups.
Both sit right of J5, above R35 / R36, where OUT_ALT climbed from J5 pin 4 (then a ribbon header) and V5_EXT runs to R35 (mb_later.py,
ALT_PU_PLACE, board = placement + (100, 50)). A new net, ALT_PU, joins them; the board title's revision becomes 0.17.
The tracks to them are joined by mb_altpu.sh."""
import re
import sys
import uuid

REV = '0.17'
OFF = (100.0, 50.0)
ROOT = __file__.rsplit('/scripts/', 1)[0]


def u():
    return str(uuid.uuid4())


def sod123(ref, value, x, y, ang, n1, net1, n2, net2):
    """KiCad's Diode_SMD:D_SOD-123 as the daughterboard carries it, with this board's reference, nets and place"""
    t = open(f'{ROOT}/boards/daughter/miata_ecu_daughter.kicad_pcb').read()
    i = t.index('(footprint "Diode_SMD:D_SOD-123"')
    j, d = i, 0
    while True:
        c = t[j]
        if c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d == 0:
                break
        elif c == '"':
            j = t.index('"', j + 1)
        j += 1
    fp = '  ' + t[i:j + 1] + '\n'
    fp = re.sub(r'\n\s*\(property "LCSC" "[^"]*"\)', '', fp)
    fp = re.sub(r'\n\s*\(path "[^"]*"\)', '', fp)
    fp = re.sub(r'\(tstamp [0-9a-f-]+\)', lambda m: f'(tstamp {u()})', fp)
    fp = re.sub(r'\(uuid [0-9a-f-]+\)', lambda m: f'(uuid {u()})', fp)
    a = f' {ang}' if ang else ''
    fp = re.sub(r'\(at [\d.-]+ [\d.-]+( [\d.-]+)?\)', f'(at {x} {y}{a})', fp, count=1)
    fp = re.sub(r'\(fp_text reference "[^"]*" \(at [^)]*\)', f'(fp_text reference "{ref}" (at 0 -2{a})', fp)
    fp = re.sub(r'\(fp_text value "[^"]*" \(at [^)]*\)', f'(fp_text value "{value}" (at 0 2.1{a})', fp)
    fp = re.sub(r'(\(pad "\d" smd roundrect \(at [\d.-]+ [\d.-]+)\)', lambda m: f'{m[1]}{a})', fp)
    fp = re.sub(r'(\(pad "1" [^\n]*\n\s*)\(net \d+ "[^"]*"\)', lambda m: f'{m[1]}(net {n1} "{net1}")', fp)
    fp = re.sub(r'(\(pad "2" [^\n]*\n\s*)\(net \d+ "[^"]*"\)', lambda m: f'{m[1]}(net {n2} "{net2}")', fp)
    assert fp.count(f'"{net1}"') == 1 and fp.count(f'"{net2}"') == 1, fp
    return fp


def main(src, dst, short):
    sys.path.insert(0, f'{ROOT}/scripts')
    import mb_later as L
    import mb_rev19 as R
    assert short in ('9900', '0105'), short
    t = open(src).read()
    assert f'rev {REV}"' not in t, 'already at the new revision'
    assert '(fp_text reference "R43"' not in t and '(fp_text reference "D6"' not in t
    nets = {m[2]: int(m[1]) for m in re.finditer(r'\n  \(net (\d+) "([^"]*)"\)', t)}
    n = max(nets.values()) + 1
    last = list(re.finditer(r'\n  \(net \d+ "[^"]*"\)', t))[-1]
    t = t[:last.end()] + f'\n  (net {n} "ALT_PU")' + t[last.end():]
    nets['ALT_PU'] = n
    (dx, dy, da), (rx, ry, ra) = L.ALT_PU_PLACE['D6'], L.ALT_PU_PLACE['R43']
    fps = sod123('D6', '1N4148W', dx + OFF[0], dy + OFF[1], da, n, 'ALT_PU', nets['V5_EXT'], 'V5_EXT')
    fps += R.resistor_1206('R43', '1k', rx + OFF[0], ry + OFF[1], ra, n, 'ALT_PU', nets['OUT_ALT'], 'OUT_ALT')
    k = t.index('\n  (gr_')       # footprints come before the board graphics
    t = t[:k + 1] + fps + t[k + 1:]
    t, c = re.subn(r'(\(gr_text "Miata ECU motherboard [^"]*  rev )[\d.]+"', lambda q: q[1] + REV + '"', t)
    assert c == 1, c
    open(dst, 'w').write(t)
    print(f'{short}: D6 at {dx + OFF[0]}, {dy + OFF[1]} and R43 at {rx + OFF[0]}, {ry + OFF[1]} (not fitted), net ALT_PU '
          f'({n}); rev {REV}')


if __name__ == '__main__':
    main(*sys.argv[1:4])
