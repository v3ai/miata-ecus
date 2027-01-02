#!/usr/bin/env python3
"""How a car with the automatic gearbox comes apart: a second plan beside apart.json, made by the same solver (ways.py) for the same list of pieces, with the automatic's pieces (at_) in and the manual ones they stand in for out.
pack.py and pack_years.py call build() right after the plan of the manual car; the page reads apart_auto.json only when somebody asks for the automatic."""
import hashlib, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ways
from ways import D, U, F, R, S, W_
# ---- assemblies, tried before those of ways.py (or instead of the one with the same key): key, name, way out of the car, order, members
ASM = [('clutch', 'Torque converter', R, 8, ['~at_conv_(?!housing)']), ('auto_lines', 'Gearbox oil lines', U, 8.5, ['~at_cooler_(?!fittings)']), ('auto_dipstick', 'Gearbox dipstick', U, 5, ['~at_(filler_(?!boss)|dipstick)']), ('auto_cables', 'Cables and plugs of the gearbox', W_, 6.8, ['~at_(plug_bracket|box_plugs|box_cables|harness_bracket)']), ('auto_vacuum', 'Vacuum pipe of the gearbox', U, 5.2, ['~at_vacuum_(pipe|hose)', '~at_throttle_cable']),
       ('auto_lever', 'Gear lever', U, 4.3, ['~at_(lever|push_rod|adjust_lever|knob|gate|indicator|shift_lock|od_switch|p_switch|boot|interlock_unit)'])]
MORE = {'engine': ['~at_(drive_|backing|starter)'], 'radiator': ['~at_radiator'], 'pedals': ['~at_(brake|foot|clutch_hole|kickdown_switch|pedal)'], 'ppf': ['~at_ppf'], 'diff': ['~at_(ring_gear|pinion)$'], 'dashboard': ['~at_(console|interlock|key)'], 'gearbox': ['~at_']}          # added to those of ways.py
UNIT = [('gearbox', n, d, o, 'at_(?:' + m + ')') for n, d, o, m in (
    ('pan', D, 2, 'pan'), ('linkage', W_, 1, 'select_|range_switch'), ('outside', S, 1.5, 'governor_tube|vacuum_unit|vacuum_rod|oil_switch|sol_(kickdown|od_cancel)|speedo_sleeve|accumulator|.*_sensor$|cooler_fittings|solenoid_plug'), ('servo', D, 1.8, 'od_servo'), ('valve_body', D, 3, 'valve_|strainer|sol_|manual_valve|oil_tubes|throttle_cam'),
    ('extension', R, 4, 'extension|tail_seal|vent$'), ('governor', R, 5, 'governor|distributor|speedo_drive|sensor_rotor'), ('bell', F, 3, 'conv_housing|bell_bolts'), ('pump', F, 4, 'pump_|case_bolts'), ('od', F, 6, 'od_|input_shaft'), ('case', U, 20, 'main_case|detent_|manual_shaft|park_|second_servo|cable_boss|filler_boss|low_(race|piston|spring)'))]
def build(parts, systems, O, to, work, near=(), pairs=None, say=print):
    """As ways.build, for the automatic car; nothing happens where there is none. near: stores of ready plans, such as that of the manual car"""
    if not any(p['i'].startswith('at_') for p in parts): return
    import numba; os.environ.setdefault('NUMBA_NUM_THREADS', str(numba.config.NUMBA_NUM_THREADS)); import ways_year as Y          # ways_year would ask for another number of threads than those that already run
    by = {}; [by.setdefault(i, p['i']) for p in parts if p['i'].startswith('at_') for i in ([p['fr']] if isinstance(p.get('fr'), str) else p.get('fr') or [])]; only = [k for k, p in enumerate(parts) if not p['i'].startswith('op_') and p['i'] not in by]
    seen = [{**p, 'fr': [by[p['i']]]} if p['i'] in by else p for p in parts]          # what is not on this car goes where its counterpart goes; it is out of sight anyway
    A = [(k, n, d, o, [*MORE.get(k, []), *m]) for k, n, d, o, m in ways.ASM if k not in {a[0] for a in ASM}]; keep = ways.VIEW, ways.ASM, ways.UNIT, ways.BASE, ways.World, ways.Store, ways.crew, ways.HOP, Y.CORES; ways.HOP = re.compile(ways.HOP.pattern + r'|^auto_(cables|lines|vacuum)$'); Y.Store.near = tuple(d for d in near if os.path.isdir(d)); Y.Known.pairs = Y.Pairs(pairs and f"{pairs}/{hashlib.sha1(b''.join(open(f'{Y.D}/{f}', 'rb').read() for f in ('apart.py', 'mesh.py'))).hexdigest()[:8]}"); Y.CORES = int(os.environ.get('CAR_CORES') or Y.CORES)
    ways.VIEW = {'engine': lambda s, y, f=ways.VIEW['engine']: f(s, y) or s == 'auto' and -.42 < y < .34, 'gearbox': lambda s, y, f=ways.VIEW['gearbox']: f(s, y) or s == 'auto' and y > .2}
    ways.ASM = [*ASM, *[a for a in A if a[0] != 'gearbox'], *[a for a in A if a[0] == 'gearbox']]; ways.UNIT = [*UNIT, *ways.UNIT]; ways.BASE = {**ways.BASE, 'gearbox': 'case'}; ways.World, ways.Store, ways.crew = Y.Known, Y.Store, Y.crew; t = time.time()
    try: r = ways.build(seen, systems, O, to, work, say, only=only, name='apart_auto.json')
    finally: ways.VIEW, ways.ASM, ways.UNIT, ways.BASE, ways.World, ways.Store, ways.crew, ways.HOP, Y.CORES = keep; Y.Known.pairs.save()
    say(f'  ways of the automatic: {time.time() - t:.0f} s'); return r
