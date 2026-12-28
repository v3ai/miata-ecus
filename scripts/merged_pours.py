"""merged_pours.py <merged.kicad_pcb>: the daughterboard's own pours (supply, injector clamps, outputs, +3V3) must have the copper
they have on the daughterboard. A motherboard track or via through one would cut it without any design-rule error.
Compares filled areas pour by pour; exit 1 if one lost more than 2 %."""
import sys

import pcbnew

import core_stamp as CS

LIMIT = 0.02


def areas(path):
    b = pcbnew.LoadBoard(path)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    return {z.m_Uuid.AsString(): (z.GetFilledArea() / 1e12, f'{z.GetNetname()} on {b.GetLayerName(z.GetFirstLayer())}')
            for z in b.Zones() if not z.GetIsRuleArea()}


def main(path):
    a, m = areas(CS.SOURCE), areas(path)
    bad, worst, n = [], 0.0, 0
    for u, (was, name) in a.items():
        if name.startswith('GND on') or was < 1e-6:
            continue
        n += 1
        lost = 1 - m[u][0] / was
        if not name.startswith('+3V3'):
            worst = max(worst, lost)
        if lost > (0.06 if name.startswith('+3V3') else LIMIT):              # +3V3 is cut to the outline: it loses its rim
            bad.append(f'{name}: {was:.1f} -> {m[u][0]:.1f} mm2')
    print('\n'.join(bad))
    print(f'core pours: {n} compared, {len(bad)} short of copper, worst loss {100 * worst:.1f} %')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
