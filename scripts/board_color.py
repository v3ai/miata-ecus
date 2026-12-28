#!/usr/bin/env python3
"""board_color.py <colour> <board.kicad_pcb> ...: the solder mask's colour, as KiCad shows it in its 3D viewer (Black, Green, Red, Blue, ...).

Writes the board's stackup, or changes the colour in one that is there. The colour is not in the Gerbers: JLCPCB asks for it in the order form.
The layer thicknesses add up to the board's 1.6 mm and are only nominal: they are not JLCPCB's figures, do not calculate an impedance from them.
"""
import re, sys


def stackup(copper, colour):
    die = {2: [('core', 1.51)], 4: [('prepreg', .21), ('core', 1.0595), ('prepreg', .21)],
           6: [('prepreg', .1), ('core', .55), ('prepreg', .149), ('core', .55), ('prepreg', .1)]}[len(copper)]
    cu = [.035 if c in ('F.Cu', 'B.Cu') else .01525 for c in copper]
    assert abs(sum(cu) + sum(t for _, t in die) + .02 - 1.6) < .001
    o = ['(stackup', '  (layer "F.SilkS" (type "Top Silk Screen") (color "White"))', '  (layer "F.Paste" (type "Top Solder Paste"))',
         f'  (layer "F.Mask" (type "Top Solder Mask") (color "{colour}") (thickness 0.01))']
    for i, (c, t) in enumerate(zip(copper, cu)):
        o.append(f'  (layer "{c}" (type "copper") (thickness {t:g}))')
        if i < len(die):
            o.append(f'  (layer "dielectric {i + 1}" (type "{die[i][0]}") (thickness {die[i][1]:g}) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))')
    o += [f'  (layer "B.Mask" (type "Bottom Solder Mask") (color "{colour}") (thickness 0.01))', '  (layer "B.Paste" (type "Bottom Solder Paste"))',
          '  (layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))', '  (copper_finish "None")', '  (dielectric_constraints no)', ')']
    return ''.join(f'    {x}\n' for x in o)


if __name__ == '__main__':
    colour = sys.argv[1]
    for f in sys.argv[2:]:
        s = open(f).read(); assert '(thickness 1.6)' in s, f
        if '    (stackup\n' in s:
            s, n = re.subn(r'(\(layer "[FB]\.Mask" \(type "[^"]*"\) \(color )"[^"]*"', rf'\1"{colour}"', s); assert n == 2, f
        else:
            copper = re.findall(r'^    \(\d+ "([^"]*\.Cu)" ', s, re.M)
            assert s.count('  (setup\n') == 1; s = s.replace('  (setup\n', '  (setup\n' + stackup(copper, colour))
        open(f, 'w').write(s); print(f, colour)
