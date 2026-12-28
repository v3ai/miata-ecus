"""merged_common.py: a merged board = one year's motherboard + the daughterboard's circuit on one 4-layer PCB (merged/README.md).

Both halves keep their own design source: the year module (mb_na96.py ...) and design.py with daughterboard/. This file
says how they join:
 - the daughterboard keeps its part numbers; the motherboard's go up by 200 (R35 -> R235), because both have an R1;
 - the soldered lands JD1 / JD2 are gone: the daughterboard's J1 / J2 become rows of plain plated holes (core_stamp.py);
 - J2-39/40, the wideband heater's return HTR_GND, met the motherboard's ground at its land. Here the net tie NT201 is
   that one meeting point, so the heater current still stays out of the daughterboard's ground plane.
"""
import importlib
import re

import design
import mb_common

OFFSET = 200
BOX = 'Daughterboard'                     # the sheet's name: the daughterboard's own nets are /Daughterboard/...
DX, DY = 14.5, 42.0                       # daughterboard file -> merged board file, mm
LANDS = ('JD1', 'JD2')
PROJECTS = {'mb_na96': ('miata_ecu_9697', '1996-97')}          # year module -> project, folder in merged/
REVS = {'mb_na96': '0.3'}
TIE = dict(ref='NT1', value='Heater ground', fp='NetTie:NetTie-2_SMD_Pad2.0mm', lcsc='', pads={'1': 'HTR_GND', '2': 'GND'},
           desc='Net tie, copper only: the one place where the wideband heater\'s return meets ground', side='F')
MOVED = {'D5': (146.0, 80.0, 0)}            # off the daughterboard's notch, where it was the key that stops a module turned round
TIE_AT = (125.29, 119.5, 270)              # under J2-39/40


def renumber(ref):
    m = re.fullmatch(r'([A-Z]+)(\d+)', ref)
    return f'{m[1]}{int(m[2]) + OFFSET}'


def rename_text(s, refs):
    """motherboard part numbers inside a description; a daughterboard's own (daughterboard J2, daughterboard's F1) stay"""
    pat = r"(?<![\w-])(" + '|'.join(sorted(map(re.escape, refs), key=len, reverse=True)) + r')(?!\w)'
    return re.sub(r"(daughterboard(?:'s)? )?" + pat, lambda m: m[0] if m[1] else renumber(m[2]), s)


def mb_parts(module):
    """the motherboard's half under its own names, lands out and net tie in"""
    return [p for p in importlib.import_module(module).build_parts() if p['ref'] not in LANDS] + [dict(TIE)]


def parts(module):
    """every part of the merged board under its final name: [daughterboard's], [motherboard's]"""
    mb = mb_parts(module)
    refs = [p['ref'] for p in mb]
    out = [dict(p, ref=renumber(p['ref']), desc=rename_text(p.get('desc', ''), refs)) for p in mb]
    core = [dict(p) for p in design.parts]
    clash = {p['ref'] for p in core} & {p['ref'] for p in out}
    assert not clash, clash
    return core, out


def placement(module):
    P = {r: at for r, at in importlib.import_module(module).placement().items() if r not in LANDS}
    P.update(MOVED)
    P['NT1'] = TIE_AT
    return {renumber(r): at for r, at in P.items()}
