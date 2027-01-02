"""System `auto_wires` (at_): plugs, wires and looms that only the cars with the automatic gearbox have. US cars, 1990-97 and 1999-2005.
Begins at the gearbox's own plugs (auto_box.py) and at the sockets of the cabin parts (auto_cabin.py). The ways come from info/auto_ways.json: planned through the free room of all cars of a group of years, beside the looms of the manual car.
Where a wire runs on in a loom that both cars have, it ends in that loom; its text says so.
Sources: workshop manual 1990, pages Z-62 to Z-67; wiring diagrams 1994, 1997, 2003, 2005; Mazda wiring book 2000, pages H-1 and H-2. From them come terminals, colours and what hangs on what.
Estimated: all ways, the sizes of the plugs, the order of the wires in a plug. 1991-93 follow 1990, 1995 follows 1994, 1996 follows 1997, 2001-02 follow 2003."""
import re, sys, os, json, ast; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
from lib import *
reset()
YEAR = int(os.environ.get('CAR_YEAR') or 1996); G = 'A' if YEAR < 1994 else 'B' if YEAR < 1999 else 'C'; TAU = 2 * math.pi
for n_ in ast.parse(open(os.path.join(HERE, 'electric.py')).read()).body:          # the same rods and frames as in the other looms
    if isinstance(n_, ast.FunctionDef) and n_.name in ('frames', 'resample', 'thin', 'sweep', 'cname'): exec(compile(ast.Module([n_], []), 'electric.py', 'exec'), globals())
CNAME = {'B': 'black', 'W': 'white', 'R': 'red', 'G': 'green', 'L': 'blue', 'Y': 'yellow', 'O': 'orange', 'V': 'violet', 'P': 'pink', 'BR': 'brown', 'GY': 'grey', 'LG': 'light green'}
WAYS = json.load(open(os.path.join(HERE, '../info/auto_ways.json')))[G]; RW = .0010; REC = {}
BOOK = {'A': 'Mazda 1990 workshop manual, pages Z-62 to Z-67, taken over for 1991 to 1993', 'B': 'wiring diagram 1994, taken over for 1995' if YEAR < 1996 else 'wiring diagram 1997, taken over for 1996', 'C': 'Mazda wiring book 2000, taken over for 1999' if YEAR < 2001 else 'wiring diagrams 2003 and 2005, taken over for 2001, 2002 and 2004'}[G]

# ------------------------------------------------------------------ the net. W: id -> colour, way (plug, meeting points, plug), name, from, to, text
W = {}
def w(i, col, way, name, a, b, how): assert i not in W, i; W[i] = dict(col=col, way=way.split(), name=name, a=a, b=b, how=how)
GC = 'Gearbox computer'; SHARED = ' From there it runs on inside the harness that every car has.'
box_ = lambda p, t='tcm1': f'{t} T D Q J {p}'
if G == 'A':
    w('oil', 'L/W', box_('oil'), 'Oil pressure switch wire', GC + ' 1F', 'Oil pressure switch', 'It tells the computer whether there is oil pressure at the overdrive clutch.')
    w('od', 'L/Y', box_('od'), 'Overdrive solenoid wire', GC + ' 1K', 'Overdrive solenoid', 'Through it the computer switches the solenoid that cancels overdrive.')
    w('lockup', 'L', box_('lock'), 'Lock-up solenoid wire', GC + ' 1N', 'Lock-up solenoid', 'Through it the computer closes the lock-up clutch of the converter.')
    w('od_feed', 'B/Y', 'od J Q D', 'Supply of the overdrive solenoid', 'Overdrive solenoid', 'METER fuse', 'It carries battery voltage while the ignition is on.' + SHARED)
    w('lockup_feed', 'B/Y', 'lock J Q D', 'Supply of the lock-up solenoid', 'Lock-up solenoid', 'METER fuse', 'It carries battery voltage while the ignition is on.' + SHARED)
    w('kick', 'W/B', 'kdrel D Q J kick', 'Kickdown solenoid wire', 'Kickdown relay', 'Kickdown solenoid', 'The relay sends battery voltage through it when the accelerator is pressed almost to the floor.')
    w('kick_coil', 'L/O', 'tcm1 T D kdrel', 'Kickdown relay, computer side', GC + ' 1M', 'Kickdown relay', 'The computer grounds this wire to pull the relay, which then feeds the kickdown solenoid.')
    w('kick_feed1', 'B/Y', 'kdrel D', 'Supply of the kickdown relay, coil', 'Kickdown relay', 'METER fuse', 'It feeds the coil of the relay.' + SHARED)
    w('kick_feed2', 'B/Y', 'kdrel D', 'Supply of the kickdown relay, contact', 'Kickdown relay', 'METER fuse', 'It feeds the contact of the relay.' + SHARED)
    w('kd_switch', 'B/O', 'tcm1 T D P kdsw', 'Kickdown switch wire', GC + ' 1D', 'Kickdown switch', 'The contact closes at seven eighths of the pedal’s way; the computer then pulls the kickdown relay.')
    w('kd_43', 'L/R', 'tcm1 T D P kdsw', '4-3 switch wire', GC + ' 1E', 'Kickdown switch', 'The contact closes at three quarters of the pedal’s way; the gearbox then leaves overdrive.')
    w('kd_feed1', 'B/Y', 'kdsw P D', 'Supply of the kickdown switch', 'Kickdown switch', 'METER fuse', 'It feeds the first contact of the switch.' + SHARED)
    w('kd_feed2', 'B/Y', 'kdsw P D', 'Supply of the 4-3 switch', 'Kickdown switch', 'METER fuse', 'It feeds the second contact of the switch.' + SHARED)
    w('button', 'L/B', 'tcm1 T D sel', 'O/D OFF button wire', GC + ' 1C', 'O/D OFF button', 'The button on the lever switches fourth gear off through this wire. The lamp in the instrument cluster hangs on it too.')
    w('button_feed', 'B/Y', 'sel D', 'Supply of the O/D OFF button', 'O/D OFF button', 'METER fuse', 'It carries battery voltage while the ignition is on.' + SHARED)
    w('bulb', 'R', 'sel D', 'Gate lamp wire', 'Lamp at the lever', 'dash harness', 'It feeds the small lamp that lights the letters at the lever.' + SHARED); w('bulb_gnd', 'R/B', 'sel D', 'Gate lamp wire, second', 'Lamp at the lever', 'dash harness', 'The way back from the small lamp at the lever.' + SHARED)
    REST = [('1A', 'B/Y', 'METER fuse'), ('1B', 'B', 'ground'), ('1H', 'LG', 'engine computer'), ('1J', 'LG/B', 'cruise control unit'), ('1L', 'G/R', 'speed sensor in the cluster')]
    RNG = [('start_in', 'B/L', 'rng1'), ('start', 'B/R', 'rng1'), ('rng_feed', 'B/Y', 'rng2'), ('rev', 'R/G', 'rng2')]
    LOCK = [('lock_brake', 'G', 'brake light switch'), ('lock_gnd', 'B', 'ground'), ('lock_feed', 'B/Y', 'METER fuse'), ('lock_room', 'L/R', 'ROOM fuse')]; KEY = []
elif G == 'B':
    O4 = YEAR < 1996; sol = (lambda o, n: o if O4 else n)
    for i, c, t, n in (('sol12', 'L/Y', '2E', sol('1-2', 'A')), ('sol23', 'O', '2G', sol('2-3', 'B')), ('sol34', 'L', '2I', sol('3-4', 'C')), ('sol32', 'L/O', '2M', '3-2')): w(i, c, box_('sol', 'tcm2'), f'Solenoid {n} wire', f'{GC} {t}', 'Solenoids in the gearbox', 'Through it the computer switches a small valve in the gearbox. The valves decide the gear.' if i != 'sol32' else 'Through it the computer times the change down from third to second.')
    w('lockup', 'Y/B', box_('lock', 'tcm2'), 'Lock-up solenoid wire', GC + ' 2K', 'Lock-up solenoid', 'Through it the computer closes the lock-up clutch of the converter.')
    for i, c, t in (('turb1', 'Y/G', '2J'), ('turb2', 'Y/L', '2L')): w(i, c, box_('turb', 'tcm2'), 'Turbine sensor wire', f'{GC} {t}', 'Turbine speed sensor', 'One of the two wires of the sensor. It gives a small alternating voltage that gets faster with the speed of the gearbox input.')
    w('temp', 'G', box_('temp'), 'Oil temperature wire', GC + ' 1G', 'Oil temperature sensor', 'The resistance of the sensor falls as the oil gets warm; the computer reads it here.')
    for i, c, t, n in (('rng_d', 'Y', '2D', 'D'), ('rng_s', 'Y/R', '2F', 'S'), ('rng_l', 'Y/W', '2H', 'L')): w(i, c, box_('rng', 'tcm2'), f'Lever position wire {n}', f'{GC} {t}', 'Inhibitor switch', f'It carries battery voltage while the lever stands in {n}. So the computer knows the position of the lever.')
    w('button', 'L/B', 'tcm1 T D sel', 'HOLD button wire', GC + ' 1H', 'HOLD button', 'The button on the lever holds the gear through this wire: it connects it to ground.'); w('button_gnd', 'B', 'sel D', 'Ground of the HOLD button', 'HOLD button', 'ground', 'The way back from the button to the body.' + SHARED)
    REST = [('1B', 'L/G', 'HOLD lamp in the cluster'), ('1C', 'R', 'diagnosis plug TAT'), ('1D', 'BR/W', 'engine computer 1V'), ('1E', 'W', 'diagnosis plug FAT'), ('1J', 'B/LG', 'ground'), ('1M', 'LG/B', 'cruise control unit'), ('1N', 'L/W', 'engine computer 1I'), ('1O', 'R', 'engine computer 1N, throttle sensor'), ('1P', 'G/R', 'speed sensor in the cluster'),
            ('2A', 'LG/W', 'engine computer 2K, throttle sensor'), ('2B', 'B/L', 'ignition switch, START'), ('2O', 'L/R', 'ROOM fuse'), ('2P', 'B', 'ground'), ('2Q', 'B/Y', 'METER fuse'), ('2S', 'B/Y', 'METER fuse'), ('2T', 'R/B', 'engine computer 2M, throttle sensor')] if O4 else \
           [('1B', 'L/G', 'HOLD lamp in the cluster'), ('1C', 'G', 'engine computer 1R'), ('1D', 'BR/W', 'engine computer 1L'), ('1E', 'G/L', 'engine computer 1T'), ('1K', 'L/W', 'engine computer 4Y'), ('1M', 'LG/B', 'cruise control unit'), ('1N', 'W', 'engine computer 4F'), ('1O', 'R', 'engine computer 3L, throttle sensor'), ('1P', 'G/R', 'speed sensor in the cluster'),
            ('2A', 'LG/W', 'engine computer 3I, throttle sensor'), ('2B', 'B/L', 'ignition switch, START'), ('2O', 'L/R', 'ROOM fuse'), ('2P', 'B/LG', 'ground'), ('2Q', 'B/Y', 'METER fuse'), ('2T', 'R/B', 'engine computer 3F, throttle sensor')]
    RNG = [('start_in', 'B/L', 'rng'), ('start', 'B/R', 'rng'), ('rng_feed', 'B/Y', 'rng'), ('rev', 'R/G', 'rng')]
    LOCK = [('lock_brake', 'G', 'brake light switch'), ('lock_feed', 'B/Y', 'METER fuse'), ('lock_room', 'L/R', 'ROOM fuse') if O4 else ('lock_stop', 'W/G', 'STOP fuse'), ('lock_gnd', 'B', 'ground')]
    KEY = [('E', 'L/R', 'resistor of the key solenoid'), ('I', 'B', 'ground'), ('Q', 'B/Y', 'METER fuse'), ('S', 'L/B', 'CIGAR fuse')]; KA, KM = 'A', 'M'
else:
    E_ = YEAR < 2001
    for i, c, t, n in (('sol_a', 'Y/G', 'AQ', 'A'), ('sol_b', 'L', 'AN', 'B')): w(i, c, box_('sol'), f'Solenoid {n} wire', f'{GC} {t}', 'Solenoids in the gearbox', 'Through it the computer switches a small valve in the gearbox. The two valves A and B together decide the gear.')
    w('lockup', 'L/O', box_('sol'), 'Lock-up solenoid wire', GC + ' AO', 'Solenoids in the gearbox', 'Through it the computer closes the lock-up clutch of the converter.')
    a, b = [('AF', 'O'), ('AE', 'Y')], [('W', 'R'), ('Z', 'W')]; tu, ou = (a, b) if E_ else (b, a)
    for k, (t, c) in enumerate(tu): w(f'turb{k + 1}', c, box_('turb'), 'Input speed sensor wire', f'{GC} {t}', 'Input speed sensor', 'One of the two wires of the sensor. It gives a small alternating voltage that gets faster with the speed of the gearbox input.')
    for k, (t, c) in enumerate(ou): w(f'out{k + 1}', c, box_('out'), 'Speed sensor wire', f'{GC} {t}', 'Speed sensor', 'One of the two wires of the sensor. From it the computer knows how fast the car goes.')
    R_ = [('rng_1', 'BR/B', 'A', '1'), ('rng_2', 'Y/B', 'B', '2'), ('rng_d', 'P/L', 'C', 'D'), ('rng_r', 'R/Y', 'D', 'R'), ('rng_n', 'LG', 'F', 'N'), ('rng_p', 'LG', 'F', 'P')] if E_ else [('rng_1', 'LG', 'A', '1'), ('rng_2', 'P/L', 'B', '2'), ('rng_d', 'Y/B', 'C', 'D'), ('rng_r', 'R/Y', 'D', 'R'), ('rng_n', 'BR/B', 'F', 'N'), ('rng_p', 'BR/B', 'F', 'P')]
    for i, c, t, n in R_:
        two = ' The wires of P and N are joined on the way to the computer; here they meet near the gearbox.' if n in 'PN' else ' The reversing lights hang on the same wire.' if n == 'R' else ''
        w(i, c, box_('rng') if n != 'P' else 'rng J', f'Lever position wire {n}', f'{GC} {t}', 'Range switch', f'It carries battery voltage while the lever stands in {n}.' + (two or ' So the computer knows the position of the lever.'))
    w('button', 'G/W', 'tcm1 T D sel', 'O/D OFF button wire', GC + ' K', 'O/D OFF button', 'The button on the lever switches fourth gear off through this wire: it connects it to ground.'); w('button_gnd', 'B', 'sel D', 'Ground of the O/D OFF button', 'O/D OFF button', 'ground', 'The way back from the button to the body.' + SHARED)
    w('bulb', 'R/B', 'sel D', 'Gate lamp wire', 'Lamp at the lever', 'dash harness', 'It belongs to the small lamp that lights the letters at the lever.' + SHARED); w('bulb_gnd', 'GY/R', 'sel D', 'Gate lamp wire, second', 'Lamp at the lever', 'dash harness', 'The other wire of the small lamp at the lever.' + SHARED)
    ec = dict(O='1N', R='2I', U='3E', AG='2K', AL='1K') if E_ else dict(O='4Z', R='4L', U='4V', AG='3O', AL='4AC')
    REST = [('L', 'R/W', 'O/D OFF lamp in the cluster'), ('O', 'P/B', f'engine computer {ec["O"]}'), ('R', 'LG/R', f'engine computer {ec["R"]}, throttle sensor'), ('T', 'BR/R', 'cruise control unit'), ('U', 'G/B', f'engine computer {ec["U"]}, throttle sensor'), ('AC', 'B/W', 'instrument cluster'), ('AG', 'G/O', f'engine computer {ec["AG"]}, engine speed'), ('AL', 'V/G', f'engine computer {ec["AL"]}'), ('AP', 'B/L', 'ground'), ('AR', 'L/R', 'ROOM fuse'), ('AS', 'B/Y', 'METER fuse')]
    RNG = [('start_in', 'W/B', 'rng'), ('start', 'B/R', 'rng'), ('rng_feed', 'B/Y', 'rng')]
    LOCK = [('lock_brake', 'G', 'brake light switch'), ('lock_feed', 'B/Y', 'METER fuse'), ('lock_stop', 'W/G', 'STOP fuse'), ('lock_gnd', 'B', 'ground')]
    KEY = [('C', 'L/R', 'resistor of the key solenoid'), ('G', 'B', 'ground'), ('O', 'B/Y', 'METER fuse'), ('P', 'L/B', 'RADIO fuse')]; KA, KM = 'A', 'K'
SW = 'Range switch' if G == 'C' else 'Inhibitor switch'
for i, c, p in RNG:
    a, b, h, way = {'start_in': (SW, 'Ignition switch, START', 'From the key. The switch lets the current through to the starter only in P and N, so the engine cannot be started in a gear.' + SHARED, 'J Q D'), 'start': (SW, 'Starter', 'The starter’s signal, after the switch. It joins the starter’s wire in the engine harness.', 'J Q'),
        'rng_feed': (SW, 'METER fuse', 'It carries battery voltage while the ignition is on; the switch passes it on to one of its contacts.' + SHARED, 'J Q D'), 'rev': (SW, 'Reversing lights', 'It carries battery voltage while the lever stands in R. It joins the wire of the reversing lights in the gearbox harness.', 'J')}[i]
    w(i, c, f'{p} {way}', {'start_in': 'Start wire from the key', 'start': 'Start wire to the starter', 'rng_feed': 'Supply of the lever switch', 'rev': 'Reversing light wire'}[i], a, b, h)
for i, c, b in LOCK: w(i, c, 'sel D', {'lock_brake': 'Brake signal for the shift lock', 'lock_gnd': 'Ground of the shift lock'}.get(i, 'Supply of the shift lock'), 'Shift lock', b[0].upper() + b[1:], ('The shift lock lets the lever leave P only while this wire says that the brake is pressed.' if i == 'lock_brake' else 'The way back to the body.' if i == 'lock_gnd' else f'It comes from the {b}.') + SHARED)
if KEY:
    w('key_lock', 'LG', 'key D sel', 'Wire between key unit and shift lock', f'Key interlock unit {KM}', 'Shift lock', 'It tells the key unit whether the lever stands in P. Only then the key can be taken out.')
    O5 = 1993 < YEAR < 1996          # the 1994 diagram: LG from the unit to the joint with the resistor's wire, L/W from there to the solenoid
    if O5: w('key_out', 'LG', 'key D', 'Key solenoid wire, first part', f'Key interlock unit {KA}', 'joint with the blue and white wire', 'The unit pulls the solenoid at the ignition lock through this wire. Behind the dash it joins the wire to the solenoid and the one of the resistor; from there on the colour is blue with a white stripe.')
    w('key_sol', 'L/W', 'ksol P D' if O5 else 'key D P ksol', 'Key solenoid wire', 'joint with the light green wire' if O5 else f'Key interlock unit {KA}', 'Key solenoid', 'The unit pulls the solenoid at the ignition lock through this wire.'); w('key_sol_feed', 'W/G', 'ksol P D', 'Supply of the key solenoid', 'Key solenoid', 'STOP fuse', 'It is always live.' + SHARED)
    for t, c, b in KEY: w('key_' + t.lower(), c, 'key D', f'Key interlock unit, place {t}', f'Key interlock unit {t}', b[0].upper() + b[1:], f'It goes to the {b}.' + SHARED)
for t, c, b in REST: w('c_' + t.lower(), c, f'{"tcm2" if t[0] == "2" else "tcm1"} T D', f'Gearbox computer, place {t}', f'{GC} {t}', b[0].upper() + b[1:], ('It is the way back to the body.' if b == 'ground' else f'It comes from the {b}.' if 'fuse' in b or 'ignition' in b else 'It leads to the ' + re.sub(r', (?=throttle)', ' and the ', re.sub(r'^(engine computer) (\w+)', r'\1, place \2,', b)).replace('plug TAT', 'plug, place TAT').replace('plug FAT', 'plug, place FAT').rstrip(',').replace(',,', ',').replace(', and', ' and') + '.') + SHARED)

# ------------------------------------------------------------------ plugs: colour, width, height, axis of the width, text
AX = dict(tcm1=(0, 1, 0), tcm2=(0, 1, 0), key=(0, 1, 0), kdrel=(0, 1, 0), ksol=(-1, 0, 0), **({'rng': (0, 1, 0)} if G == 'C' else {}))          # the range switch's socket of 1999-2005: 19.5 mm along the car, 10.5 across, 12 deep
PLUG = {'kick': ('Plug of the kickdown solenoid', .014, .014), 'oil': ('Plug of the oil pressure switch', .014, .014), 'od': ('Plug of the overdrive solenoid', .014, .014), 'lock': ('Plug of the lock-up solenoid', .014 if G == 'A' else .015, .014 if G == 'A' else .016), 'rng1': ('Plug of the lever switch, starter', .014, .014), 'rng2': ('Plug of the lever switch, reversing lights', .014, .014),
        'turb': ('Plug of the turbine sensor' if G == 'B' else 'Plug of the input speed sensor', .015, .016), 'sol': ('Plug of the solenoids', .015, .018), 'rng': ('Plug of the lever switch', .019, .031) if G == 'B' else ('Plug of the range switch', .0191, .0101), 'temp': ('Plug of the oil temperature sensor', .013, .013), 'out': ('Plug of the speed sensor', .020, .020),
        'tcm1': ('Plug of the gearbox computer' if G != 'B' else 'First plug of the gearbox computer', {'A': .036, 'B': .040, 'C': .056}[G], .020 if G == 'C' else .015), 'tcm2': ('Second plug of the gearbox computer', .048, .015), 'key': ('Plug of the key interlock unit', .042, .013), 'ksol': ('Plug of the key solenoid', .012, .008), 'sel': ('Plug at the lever', .018 if G == 'C' else .014, .010),
        'kdsw': ('Plug of the kickdown switch', .018, .016), 'kdrel': ('Plug of the kickdown relay', .021, .020)}
ROUND = {'temp', *(('sol', 'turb', 'out') if G == 'C' else ())}; PALE = {'tcm1', 'tcm2', 'key', 'ksol', 'sel', 'kdsw', 'kdrel'}
PL_ = {k: (np.array(a), np.array(n, float) / np.linalg.norm(n)) for k, (a, n) in WAYS['plugs'].items()}

def rec(pid, name, group, what, how, off, step, with_, for_=(), sure='estimate', **k): REC[pid] = dict(name=name, group=group, what=what, how=how, **({'for': list(for_)} if for_ else {}), off=[round(x, 3) for x in V(off).normalized()], step=step, sure=sure, **{'with': list(with_)}, **k)

# ------------------------------------------------------------------ ways, bundles
EDG = {}
for k, p in WAYS['way'].items(): a, b = k.split('-'); p = resample(np.array(p) / 1000, .009); EDG[(a, b)] = dict(p=p, f=frames(p), ids=[])
def legs(way): return [((a, b), False) if (a, b) in EDG else ((b, a), True) for a, b in zip(way, way[1:])]
for i, d in W.items():
    for e, _ in legs(d['way']): EDG[e]['ids'].append(i)
def pack(n):
    """n equal rods lying close together: places across the bundle, and its radius"""
    q = sorted(((x + (y % 2) * .5, y * math.sqrt(3) / 2) for x in range(-5, 6) for y in range(-5, 6)), key=lambda c: (round(c[0] ** 2 + c[1] ** 2, 6), math.atan2(c[1], c[0])))[:n]; m = np.mean(q, 0); q = (np.array(q) - m) * 2.06 * RW; return q, float(np.linalg.norm(q, axis=1).max()) + RW
big = {}          # at a meeting point all follow the thickest bundle that ends there
for e, d in EDG.items():
    d['q'], d['r'] = pack(max(1, len(d['ids'])))
    for nd in e:
        if len(nd) == 1 and len(d['ids']) > len(EDG[big[nd]]['ids'] if nd in big else []): big[nd] = e
def at_node(nd, i):
    d = EDG[big[nd]]; j = 0 if big[nd][0] == nd else -1; q = d['q'][d['ids'].index(i)] if i in d['ids'] else d['q'][0] * .4; return d['f'][1][j] * q[0] + d['f'][2][j] * q[1]
sm_ = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
CAV = {}
def cavity(p, i):
    a, n = PL_[p]; ids = [k for k, d in W.items() if p in d['way']]; _, wd, ht = PLUG[p]; u = np.array(AX.get(p, (1, 0, 0) if abs(n[0]) < .8 else (0, 1, 0)), float); u -= n * (u @ n); u /= np.linalg.norm(u); v = np.cross(n, u); m = len(ids); rows = 1 if m < 3 or ht < .010 else 2 if ht < .019 and wd > ht * .9 else 3 if ht < .025 else 4; cols = math.ceil(m / rows); j = ids.index(i); x, y = j % cols, j // cols; s = .72 if p not in ROUND else .5
    return a + n * .018 + u * ((x + .5) / cols - .5) * wd * s + v * ((y + .5) / rows - .5) * ht * s, n
def wire(i, d):
    P_ = []
    for e, back in legs(d['way']):
        g = EDG[e]; p, (t, u, v_) = g['p'], g['f']; q = g['q'][g['ids'].index(i)]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L = s[-1]; f = min(.035, L * .45); a, b = 1 - sm_(s / (.012 if e[0] == 'sel' else f)), 1 - sm_((L - s) / (.012 if e[1] == 'sel' else f)); m = np.clip(1 - a - b, 0, 1); c = p + (u * q[0] + v_ * q[1]) * m[:, None]
        for nd, k in ((e[0], a), (e[1], b)):
            if len(nd) == 1: c = c + k[:, None] * at_node(nd, i)
            else: h, n = cavity(nd, i); E0 = p[0] if nd == e[0] else p[-1]; c = c + k[:, None] * (h + n * (.004 if nd == 'sel' else .012) - E0)
        for nd, j in ((e[0], 0), (e[1], -1)):
            if len(nd) > 1: h, n = cavity(nd, i); tail = [h, h - n * .010]; c = np.vstack([c, tail]) if j else np.vstack([tail[::-1], c])
        P_.append(c[::-1] if back else c)
    c = P_[0]
    for q in P_[1:]: c = np.vstack([c, q[1:]])
    end = d['way'][-1]
    if len(end) == 1 and i != 'rng_p': c = np.vstack([c, (c[-1] + np.array(WAYS['into'][end]) / 1000) / 2, np.array(WAYS['into'][end]) / 1000])          # dives under the cover of the car's own loom
    return c
WN = {'sel': 'at_shift_lock', 'tcm1': 'at_computer', 'tcm2': 'at_computer', 'key': 'at_key_unit', 'ksol': 'at_key_solenoid', 'kdsw': 'at_kickdown_switch', 'kdrel': 'at_kickdown_relay', 'temp': 'at_temp_sensor', 'rng': 'at_range_switch', 'rng1': 'at_range_switch', 'rng2': 'at_range_switch', 'turb': 'at_turbine_sensor', 'out': 'at_output_sensor', 'oil': 'at_oil_switch', 'kick': 'at_box_plugs', 'od': 'at_box_plugs', 'lock': 'at_box_plugs', 'sol': 'at_solenoid_plug'}
MAN = json.load(open(os.path.join(HERE, '../info/auto_ways.json')))['manual'][G]          # leads of the manual car's switches, by plug
def claimed(u): return MAN.get(u, [])
GONE = {'rng': claimed('sw_neutral') + claimed('sw_bup'), 'rng1': claimed('sw_neutral'), 'rng2': claimed('sw_bup'), 'out': claimed('vss'), 'tcm1': claimed('sw_clutch')}
for i, d in W.items():
    c = wire(i, d); part('at_w_' + i, sweep([(thin(c, .05, .03), RW)], 6, 'wire_' + d['col']), smooth=60); ps = [p for p in d['way'] if len(p) > 1]
    rec('at_w_' + i, f'{d["name"]}, {cname(d["col"])}', 'Wiring', f'A wire in the harness of the automatic gearbox, {cname(d["col"])}.', d['how'], (0, -.6, .8) if 'J' in d['way'] else (0, .9, .44), 9, ['at_p_' + p for p in ps], claimed('interlock') if i == 'start_in' else (), specs=[['Colour', d['col'], BOOK]], net='at_' + i, color=d['col'])
    REC['at_w_' + i]['from'] = d['a']; REC['at_w_' + i]['to'] = d['b']
for p, (a, n) in PL_.items():
    name, wd, ht = PLUG[p]; ids = [k for k, d in W.items() if p in d['way']]; c = 'white_plastic' if p in PALE else 'black_plastic'; A, N_ = V(a), V(n); u = V(AX.get(p, (1, 0, 0) if abs(n[0]) < .8 else (0, 1, 0))); u = (u - N_ * u.dot(N_)).normalized(); R = Matrix((u, N_.cross(u), N_)).transposed(); at = lambda x, y, z: A + R @ V((x, y, z))
    if p in ROUND:
        r = wd / 2; o = [lathe([(0, 0), (0, r), (.0135, r), (.0150, r - .0012), (.0200, r * .72), (.0200, 0)], A, N_, 26, c), box(at(0, r + .0012, .0070), (.0070, .0026, .0120), c, .0005, 1, rot=R)]
    else:
        deep = .0115 if p == 'rng' and G == 'C' else 0; o = [box(at(0, 0, (.0185 - deep) / 2), (wd, ht, .0185 + deep), c, .0010, 1, rot=R), box(at(0, (ht / 2 + .0013) * (-1 if p == 'sel' else 1), .0095), (min(.0090, wd * .5), .0028, .0130), c, .0005, 1, rot=R)]          # at the lever the tab looks down, the gate is above
        if c == 'black_plastic': o.append(box(at(0, 0, .0192), (wd - .003, ht - .003, .0030), 'wire_L', .0006, 1, rot=R))          # seal
    part('at_p_' + p, *o); cols = ', '.join(cname(W[k]['col']) for k in ids)
    rec('at_p_' + p, name, 'Plugs', f'A {"white" if c == "white_plastic" else "black"} plug on the harness of the automatic gearbox.', f'Wires in it: {cols}. Press the tab and pull at the housing, never at the wires.' + ('' if c == 'white_plastic' else ' A rubber seal keeps water out.') + ' Shape and size are estimated.', n, 2, [WN[p]], GONE.get(p, ()), specs=[['Wires', str(len(ids)), BOOK]])

# ------------------------------------------------------------------ covers, bands
LOOM = {'box': (['J-Q', 'Q-D'], 'Harness of the automatic gearbox', 'From the gearbox along the engine harness, through the right rubber ring in the firewall and behind the dash to its left end. In the ring it runs inside the front harness.', (0, -.6, .8), 7), 'leads': ([k for k in WAYS['way'] if k.endswith('-J')], 'Leads to the plugs of the gearbox', 'The short leads that fan out to the plugs on the gearbox.', (0, 0, -1), 5),
        'computer': (['D-T', 'T-tcm1', 'T-tcm2'], 'Harness of the gearbox computer', 'The last piece of the harness, to the plug of the computer.' if G != 'B' else 'The last piece of the harness, to the two plugs of the computer.', (0, 1, 0), 7), 'lever': (['sel-D'], 'Harness of the lever', 'From the lever under the console and behind the dash to its left end.', (0, 0, 1), 7),
        'key': (['key-D', 'ksol-P', 'P-D'], 'Harness of the key interlock', 'The leads to the unit and to the solenoid at the ignition lock.', (0, 1, 0), 7) if G != 'A' else (['kdsw-P', 'P-D'], 'Lead of the kickdown switch', 'From the switch at the accelerator to the harness behind the dash.', (0, 1, 0), 7), 'relay': (['kdrel-D'], 'Lead of the kickdown relay', 'From the relay in the engine bay through the left rubber ring in the firewall, there inside the front harness.', (0, 0, 1), 6)}
for k, (es, name, what, off, step) in LOOM.items():
    L = []
    for e in es:
        d = EDG.get(tuple(e.split('-')))
        if not d or not d['ids']: continue
        p = d['p']; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; a, b = ((.030 if len(x) > 1 else .016) for x in e.split('-'))
        if s[-1] < a + b + (.015 if len(d['ids']) > 1 else .060): continue
        q = np.r_[a, s[(s > a + .004) & (s < s[-1] - b - .004)], s[-1] - b]; c = np.c_[[np.interp(q, s, p[:, j]) for j in range(3)]].T; L.append((c, (d['r'] + .0007) / math.cos(math.pi / 10)))          # ten sides: the flats lie outside the wires
    if L:
        n = len({i for e in es if tuple(e.split('-')) in EDG for i in EDG[tuple(e.split('-'))]['ids']}); part('at_loom_' + k, sweep(L, 10, 'rubber', wall=.0005), smooth=60)
        rec('at_loom_' + k, name, 'Harness covers', 'Black tape round the wires. ' + what, f'{"It holds %d wires together and keeps them from chafing." % n if n > 1 else "It keeps the wire from chafing."} Mazda’s books show where the plugs sit and which wires they hold; the way between them is estimated.', off, step, ['at_w_' + next(i for e in es if tuple(e.split('-')) in EDG for i in EDG[tuple(e.split('-'))]['ids'])], sum((claimed(u) for u in ()), []))
T = []
for k, i, l in WAYS['ties']:
    d = EDG[tuple(k.split('-'))]; p0 = np.array(WAYS['way'][k][i]) / 1000; p1 = np.array(l[:3]) / 1000; t = d['f'][0][np.linalg.norm(d['p'] - p0, axis=1).argmin()]; x = p1 - p0; x -= t * (x @ t); D = np.linalg.norm(x); x /= D; y = np.cross(t, x); r0, r1 = d['r'] + .0016, l[3] / 1000 + .0046
    if D < 1e-4: continue
    def hull(e):
        a0, a1 = r0 + e, r1 + e; g = math.acos(max(-1, min(1, (a0 - a1) / D))); return [(a0 * math.cos(q), a0 * math.sin(q)) for q in np.linspace(g, TAU - g, 14)] + [(D + a1 * math.cos(q), a1 * math.sin(q)) for q in np.linspace(-g, g, 14)]
    T.append(plate(hull(.0006), .0080, V(p0), V(x), V(y), [hull(0)], 'rubber', .0001, seg=1))
if T: part('at_loom_bands', *T); rec('at_loom_bands', 'Bands of tape', 'Harness covers', 'Bands of tape that hold the harness of the automatic gearbox to the harness beside it.', 'In the car with the automatic all these wires run in one harness. Here the added ones lie beside it, so that one can see which they are.', (0, 0, 1), 6, ['at_loom_box'])

if __name__ == '__main__':
    miss = [i for p in PL_ for i in [p] if not any(p in d['way'] for d in W.values())]; print('wires', len(W), 'plugs', len(PL_), 'plugs without a wire', miss, 'triangles', sum(tris(o) for o in PARTS.values())); json.dump(REC, open(os.path.join(os.environ['CAR_OUT'], 'auto_wires.rec.json'), 'w'), ensure_ascii=False, indent=1); export('auto_wires')
