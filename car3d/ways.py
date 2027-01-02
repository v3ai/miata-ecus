#!/usr/bin/env python3
"""How the car comes apart on the page: which pieces belong together, which way they go, and the finished list viewer/car/apart.json. pack.py calls build(); the page only adds up (viewer/car_apart.js).

   Three steps, one after the other:  assemblies (a door, the engine) leave the car;  each opens into its units (cam cover, pistons, oil pan);  each unit comes apart into its pieces (not in the picture of the whole car: 3000 pieces there would be dust).
   apart.py works out every step with the real meshes. Later steps stay inside the room that was kept free for them, so nothing meets there either.
   CAR_OUT=... python3 car3d/ways.py [view, assembly or system/Group ...]      counts, at 20 positions of the slider, the pairs of pieces that run into each other and do not touch when assembled (default: car engine gearbox)
   CAR_OUT=... python3 car3d/ways.py notes [system ...]      pieces whose recorded way out (`off`) is blocked, and pieces that had to stay with a neighbour. Needs numpy, scipy, numba, DracoPy."""
import glob, hashlib, json, os, pickle, re, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh as Me
from apart import EPS, SIDE, Plan, World, each, fam, flat
D, U, F, R, S, W_ = (0, 0, -1), (0, 0, 1), (0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0)
US, UW, UF, UR = (.6, 0, .8), (-.6, 0, .8), (0, -.6, .8), (0, .6, .8)          # up at a slant: past a sill, a cowl, the tail

# ---- the assemblies: key, name, way out of the car, order (1 first), members: 'system/Group', 'system/*', '>control' = all that moves with it, '~regular expression' for ids, '!regular expression' never. {s} = l and r: one per side, the right one mirrored.
ASM = [
    ('hydraulic_line', 'Clutch line', U, 9, ['~gb_line_']), ('vacuum', 'Vacuum valves and sensors', UW, 5, ['~in_(sol_bracket|egr_sol|egr_filter|boost_sensor)']), ('steering_wheel', 'Steering wheel', U, 5, ['cabin/Steering wheel']), ('antenna', 'Power antenna', UW, 4.2, ['lights/Power antenna']), ('diff_mounts', 'Differential mounts', D, 4.8, ['~dr_diff_mount']),
    ('dash_loom', 'Dashboard wiring', U, 14, ['electric/Wiring: dash']), ('body_seals', 'Body seals', U, 16, ['glass/Body seals']), ('bay_loom', 'Engine bay wiring', U, 15, ['electric/Wiring: engine bay']), ('rear_loom', 'Floor and rear wiring', U, 20, ['electric/Wiring: floor and rear']),
    ('headlight_{s}', 'Pop-up headlight', U, 3, ['lights/Pop-up headlights', 'body/Headlights']), ('bonnet', 'Bonnet', UF, 1, ['!bd_hood_(prop|hinge)', '>hood', 'body/Bonnet']), ('door_{s}', 'Door', S, 3, ['!el_', '>door_{s}', 'body/Doors', 'trim/Door trim', 'glass/Window regulator', 'glass/Door mirrors', 'glass/Side glass']), ('boot_lid', 'Boot lid', UR, 1, ['!el_', '!bd_trunk_(hinge|bar|striker)', '>trunk', 'body/Boot lid', 'lights/High brake light']),
    ('bumper_front', 'Front bumper', F, 2, ['body/Front bumper', '~bd_badge_nose', 'lights/Front lamps', 'lights/Fog lights', '~gl_tow_hook_front']), ('bumper_rear', 'Rear bumper', R, 2, ['body/Rear bumper', 'glass/Tow hooks and plate', 'lights/Licence plate lights']), ('rear_lamp_{s}', 'Rear lamp', R, 3, ['lights/Rear lamps']),
    ('wing_{s}', 'Front wing', S, 5, ['~bd_wing_f_', '~li_mark_front']), ('quarter_{s}', 'Rear wing', S, 5, ['~bd_quarter', '~li_mark_rear', 'body/Fuel door']), ('sill_{s}', 'Sill', S, 6, ['~bd_sill']),
    ('liner_{s}', 'Front wheel arch liner', S, 5.2, ['~sh_liner_f_']), ('rear_deck', 'Rear deck and lid hinges', UR, 2.5, ['~bd_rear_deck', '~bd_trunk_']), ('cowl', 'Cowl', U, 6.5, ['~sh_cowl', '~bd_hood_hinge']), ('soft_top', 'Soft top', U, 2, ['glass/Soft top cloth', 'glass/Soft top frame', 'glass/Soft top seals', 'glass/Soft top latches']), ('wipers', 'Wipers', UF, 3.5, ['lights/Wipers', 'lights/Wiper motor', '~bd_cowl_grille']), ('windscreen', 'Windscreen', U, 3, ['body/Windscreen frame', 'glass/Windscreen', 'glass/Inside mirror and visors', '~gl_seal_(header|apost)']),
    ('seat_{s}', 'Seat', (.77, 0, .64), 5.1, ['~tr_seat_', '~tr_headrest', '~tr_buckle', '~tr_belt_tongue']), ('side_trim_{s}', 'Side trims', US, 4.5, ['!tr_kick', 'trim/Hard trim', '~tr_belt_(cover|guide)']), ('kick_panel_{s}', 'Kick panel', US, 10.5, ['~tr_kick_panel']), ('cockpit_brace', 'Cockpit brace', U, 4.4, ['~sh_cockpit_brace']), ('belt_{s}', 'Seat belt', US, 5.5, ['trim/Seat belts']), ('steering', 'Steering column', (0, .906, .423), 5, ['cabin/Steering column switches', '~su_column(?!_boot)']), ('steering_shaft', 'Lower steering shaft', U, 6, ['suspension/Steering column']), ('console', 'Console', U, 5, ['cabin/Console', 'trim/Window switches', '~br_pb_(handle|grip|button|covers|bracket|pawl|adjustnut)', '~br_switch_parking']),
    ('dashboard', 'Dashboard', U, 8, ['cabin/*', '~el_fog_switch']), ('heater', 'Heater', R, 10, ['cooling/Heater unit']), ('evaporator', 'Cooling unit', R, 10, ['cooling/Cooling unit']), ('blower', 'Blower', R, 10, ['cooling/Blower unit']), ('pedals', 'Pedals', R, 12, ['brakes/Pedals']),
    ('boot_mat', 'Boot carpet', UR, 4.6, ['~tr_boot_mat']), ('boot_floor', 'Boot lining, spare wheel and tools', UR, 3, ['trim/Boot lining', 'trim/Spare wheel and tools', 'lights/Boot light']), ('battery', 'Battery', UW, 4, ['electric/Battery', '~el_tfb', '~el_[fr]_(ant|defog)']), ('washer', 'Windscreen washer', US, 5, ['lights/Windscreen washer']), ('horn', 'Horn', U, 6, ['lights/Horn']), ('abs', 'ABS unit', UW, 6, ['~br_abs_']),
    ('brake_servo', 'Brake and clutch master cylinders', U, 5, ['brakes/Brake booster', 'brakes/Master cylinder', '~gb_cm_']), ('radiator', 'Radiator and fans', UF, 7, ['cooling/Radiator', 'cooling/Radiator fans', '~co_tank']), ('condenser', 'Condenser', F, 7.5, ['~co_(condenser|drier)']), ('coolant_hoses', 'Coolant hoses', U, 5, ['cooling/Coolant hoses']), ('ac_lines', 'A/C lines', U, 8, ['cooling/Air conditioning lines']), ('ps_lines', 'Power steering lines', U, 8, ['cooling/Power steering lines']),
    ('air_box', 'Air cleaner', US, 4, ['intake/Air cleaner', 'intake/Airflow meter', 'intake/Intake tube']), ('canister', 'Tank vapour canister', UW, 5, ['intake/Tank vapour system']), ('small_hoses', 'Small hoses', U, 5, ['intake/Hoses and pipes', 'brakes/Vacuum supply', '~in_cable']),
    ('clutch', 'Clutch', R, 8, ['gearbox/Clutch']), ('engine_loom', 'Engine wiring', U, 13, ['electric/Wiring: engine', 'electric/Wiring: battery cable']), ('engine', 'Engine', D, 11, ['block/*', 'head/*', 'intake/*', 'exhaust/Exhaust manifold', 'cooling/Belts', 'cooling/Alternator', 'cooling/Starter', 'cooling/Air conditioning compressor', 'cooling/Power steering pump']),
    ('gearbox', 'Gearbox', D, 6, ['gearbox/*']), ('prop', 'Propeller shaft', D, 3, ['driveline/Propeller shaft']), ('ppf', 'Power plant frame', D, 4, ['driveline/Power plant frame']), ('diff', 'Differential', D, 5, ['driveline/*']),
    ('arb_f', 'Front anti-roll bar', F, 3.5, ['~su_arb.*_f']), ('arb_r', 'Rear anti-roll bar', R, 3.5, ['~su_arb.*_r']), ('corner_f{s}', 'Front corner', S, 4, ['suspension/Front corner', 'suspension/Front damper and spring', '~br_(?!pipe).*_f[lr]$', '>su_upright_f{s}']), ('corner_r{s}', 'Rear corner', S, 4, ['suspension/Rear corner', 'suspension/Rear damper and spring', 'driveline/Half shafts', '~br_(?!pipe|pb_cable_).*_r[lr]$', '>su_upright_r{s}']),
    ('axle_f', 'Front subframe and steering rack', D, 7, ['~su_subframe(_bolts)?_f', 'suspension/Steering rack', '~su_(rack|tierod)']), ('axle_r', 'Rear subframe', D, 7, ['~su_subframe', 'suspension/*']), ('braces', 'Braces and covers underneath', D, .5, ['~sh_(brace_rear|under_cover|splash_engine)', '~su_performance']), ('exhaust', 'Exhaust', D, 1, ['exhaust/Front pipe and catalyst', 'exhaust/Oxygen sensors', 'exhaust/Rear pipe', 'exhaust/Main silencer', 'exhaust/Exhaust hangers']),
    ('fuel_filter', 'Fuel filter', D, 7.5, ['~ex_fuel_filter']), ('tank', 'Fuel tank', D, 8, ['exhaust/Fuel tank', 'exhaust/Fuel pump and sender']), ('filler', 'Fuel filler', US, 5.6, ['exhaust/Fuel filler']), ('fuel_lines', 'Fuel lines', D, 9, ['exhaust/Fuel filter and lines', 'exhaust/Fuel vapour']), ('brake_lines', 'Brake lines and cables', D, 9, ['brakes/*']),
    ('fuses', 'Fuses and relays', U, 12, ['electric/Fuses and relays']), ('computers', 'Computers', U, 13, ['electric/Computers']), ('shell', 'Body shell', U, 99, ['shell/*', 'body/*', 'glass/*', 'trim/*', 'lights/*', 'cabin/*', 'cooling/*', 'exhaust/*'])]
# ---- units inside an assembly, where the groups of the pieces' records are not the right ones: assembly, unit, way out of the assembly (None: as recorded for its pieces; 'yz': away from the middle, 'off': exactly as recorded, also at a slant), order, ids. The rest: one unit per group.
UNIT = [('engine', 'cam_cover', U, 1, 'hd_(cam_cover|cover_|oil_cap|pcv|wire_comb)'), ('engine', 'coils', U, .5, 'in_(coil|lead)'), ('engine', 'plugs', U, 2, 'hd_spark'), ('engine', 'pump_pulley', F, 2.5, 'hd_water_pump_(pulley|hub)'), ('engine', 'water_inlet', S, 2.8, 'hd_water_inlet'), ('engine', 'cas', R, 5, 'hd_cas'), ('engine', 'timing', F, 3, 'hd_(timing|cam_pulley|idler|tensioner|seal_plate)'), ('engine', 'water_pump', F, 5, 'hd_water_pump'), ('engine', 'thermostat', None, 4, 'hd_(thermostat|water_inlet)'), ('engine', 'cams', U, 6, 'hd_cam_'), *[('engine', f'springs_{s}', 'off', 7, f'hd_(spring|retainer|keeper|lifter|spring_seat|seal)_{s}_') for s in ('in', 'ex')], ('engine', 'head', U, 8, 'hd_'),
    ('engine', 'pulley', F, 2, 'bk_(pulley|crank_bolt|crank_boss|crank_sensor|belt_guide|trigger)'), *[('engine', f'piston_{n}', U, 12 + .5 * (n in (2, 3)), rf'bk_(piston|ring_\w+|pin|pin_clips|rod|rod_bush|rod_shell_up)_{n}$') for n in (1, 2, 3, 4)], ('engine', 'rod_caps', D, 9, 'bk_rod_(cap|bolts|shell_lo)'), ('engine', 'dipstick', S, .8, 'bk_dipstick'), ('engine', 'pan', D, 5, 'bk_(pan|drain_plug|baffle|pickup)'), ('engine', 'oil_pump', F, 7, 'bk_(oil_pump|oil_rotor|front_seal|relief)'),
    ('engine', 'oil_filter', None, 4, 'bk_(oil_cooler|filter_stud|oil_filter|oil_switch)'), ('engine', 'main_caps', D, 10, 'bk_main_(cap|bolts|shell_lo)'), ('engine', 'crank', D, 11, 'bk_crank'), ('engine', 'flywheel', R, 5, 'bk_(pilot|end_plate|flywheel|ring_gear)'), ('engine', 'rear_cover', R, 6, 'bk_rear_cover'), ('engine', 'mount_l', S, 3, 'bk_mount.*_l'), ('engine', 'mount_r', W_, 3, 'bk_mount.*_r'), ('engine', 'block', U, 20, 'bk_'),
    ('engine', 'alternator', W_, 6, 'co_alt_'), ('engine', 'starter', F, 4, 'co_st_'), ('engine', 'ac_pump', S, 6, 'co_ac_'), ('engine', 'ps_pump', S, 6, 'co_ps_'), ('engine', 'throttle', None, 3, 'in_(tb_|tps|cable)'), ('engine', 'idle_valve', W_, 5, 'in_bac'), ('engine', 'injectors', U, 3, 'in_(rail|fpr|prc|inj)'),
    ('gearbox', 'shifter', U, 1, 'gb_(turret|seat|wave|lever|select_lock)'), ('gearbox', 'front_cover', F, 3, 'gb_(front_cover|front_gasket|input_seal|input_shim|counter_front_shim)'), ('gearbox', 'extension', R, 4, 'gb_(extension|tail_|output_seal|vent|speedo)'), ('gearbox', 'case', F, 5, 'gb_(case|bell_)'), ('gearbox', 'release', F, 2, 'gb_(fork_boot|fork|release|pivot)(_(?!12|34|5r)|$)'), ('gearbox', 'hydraulics', None, 2.5, 'gb_(sc|slave|line)_'), ('gearbox', 'tunnel_boot', U, .5, 'gb_tunnel_boot'), ('gearbox', 'linkage', R, 6, 'gb_(rod|gate)'), ('gearbox', 'switches', None, 4.5, 'gb_(switch|drain|filler)'), ('gearbox', 'mid_housing', R, 8, 'gb_mid_'), ('gearbox', 'input', F, 6, 'gb_(input_|pilot)'), ('gearbox', 'rails', U, 7, 'gb_(rail|fork|pins|detent|interlock)'), ('gearbox', 'fifth', R, 9, 'gb_(gear5|needles5|gear_r|race_r|needles_r|washer_r|ring_r|ring5|(hub|sleeve|keys|key_springs)_5r|main_nut|thrust|c_|rear_|counter5|counter_rev|counter_spacer|counter_nut|counter_brg_rear|idler)'),
    ('gearbox', 'bearings', R, 10, 'gb_(bearing_|centre_|counter_brg_centre|counter_shim|washer1)'), ('gearbox', 'countershaft', D, 11, 'gb_counter'), ('gearbox', 'mainshaft', U, 20, 'gb_(?!cm_)'),
    ('diff', 'inside', F, 4, 'dr_(diff_(case|carrier)|ring|side|spider|pinion|companion|crush|bearing|adjuster)'), *[('tank', 'tank', D, 20, 'ex_(tank|pump|sender)')],
    *[(f'seat_{s}', 'seat', U, 1, 'tr_(seat|headrest)') for s in 'lr'], ('exhaust', 'front', D, 1, 'ex_(front|cat|o2f)'), ('exhaust', 'middle', D, 2, 'ex_(mid|o2r)'),
    *[(f'corner_f{s}', 'wheel', d, 1, 'br_(wheel|tyre|lugnuts|cap|valve|weight)_') for s, d in (('l', S), ('r', W_))], *[(f'corner_r{s}', 'wheel', d, 1, 'br_(wheel|tyre|lugnuts|cap|valve|weight)_') for s, d in (('l', S), ('r', W_))],
    *[(f'corner_{a}{s}', 'disc', d, 3, 'br_disc_') for a in 'fr' for s, d in (('l', S), ('r', W_))], *[(f'corner_{a}{s}', 'hub', d, 20, 'br_(shield|abs)|su_(?!damper|bolt_damper|spring|topmount|topnut|bumpstop)') for a in 'fr' for s, d in (('l', S), ('r', W_))], *[(f'corner_{a}{s}', 'caliper', 'yz', 2, 'br_(?!abs)') for a in 'fr' for s in 'lr'], *[(f'corner_{a}{s}', 'damper', U, 4, 'su_(damper|bolt_damper|spring|topmount|topnut|bumpstop)') for a in 'fr' for s in 'lr'], *[(f'corner_r{s}', 'shaft', d, 5, 'dr_') for s, d in (('l', W_), ('r', S))],
    ('axle_f', 'rack', None, 2, 'su_(rack|pinion|valve|torsion|tierod)')]
VIEW = {'engine': lambda s, y: s in ('block', 'head', 'intake') or s in ('exhaust', 'cooling') and -.42 < y < .34, 'gearbox': lambda s, y: s in ('gearbox', 'driveline')}          # as in viewer/car.js
AROUND = {'gearbox': {'clutch': F}, 'engine': {'radiator': F, 'condenser': F, 'air_box': S, 'canister': W_, 'vacuum': W_, 'filler': S, 'tank': R, 'fuel_filter': R}}          # by itself, without the body round it, a view opens to all sides
FIXED = ('shell', 'fuses', 'computers')          # these stay on the bare body and in one piece when the whole car comes apart
HOP = re.compile(r'(_|/)loom$|/(Plugs|Harness covers)$|^(small_hoses|coolant_hoses|ac_lines|ps_lines|fuel_lines|brake_lines|hydraulic_line|body_seals)$')          # wiring, hoses and lines, see apart.Plan
TRAIN = {'clutch': 'engine', 'gearbox': 'engine'}          # leave the car with the other and part from it afterwards
WITH = {'clutch': (R, 1), 'gearbox': (R, 2), 'engine': (D, 9)}
BASE = {'tank': 'tank', **{f'corner_{a}{b}': 'hub' for a in 'fr' for b in 'lr'}, 'engine': 'block', 'gearbox': 'mainshaft'}

class Sort:
    """w: apart.World. asm: [(key, name, way, order)], of: the assembly of each piece; unit: [(key, assembly, way, order)], to: the unit of each piece"""
    def __init__(self, w):
        P = w.P; self.w = w; free = set(range(w.n)); got = {}
        def top(i, k=0): r = P[i].get('r'); return r if r is None or r not in w.ID or k > 12 or r.startswith('su_upright') else top(w.ID[r], k + 1) or r
        side = lambda i: (re.search(r'_[fr]?([lr])(?=_|\d|$)', P[i]['i']) or [0, 0])[1] or ('l' if w.L[i][0] + w.H[i][0] > 0 else 'r'); group = [w.sys[i] + '/' + re.sub(', (left|right)$', '', p['g']) for i, p in enumerate(P)]
        for only in (True, False):          # what is mounted on a door goes with it, whatever it is
            for k in sorted(range(len(ASM)), key=lambda k: not any(x[0] == '>' for x in ASM[k][4])):
                key, name, d, o, M = ASM[k]
                for s in ('l', 'r') if '{s}' in key else ('',):
                    a = key.replace('{s}', s); g = got.setdefault(a, (k, name + {'l': ', left', 'r': ', right', '': ''}[s], np.array(d if s != 'r' else (-d[0], d[1], d[2]), float), o, []))[4]
                    for i in sorted(free):
                        if s and side(i) != s or any(m[0] == '!' and re.search('^(' + m[1:] + ')', P[i]['i']) for m in M): continue
                        for m in M:
                            m = m.replace('{s}', s)
                            if (m[0] == '>') == only and (m[0] == '>' and top(i) == m[1:] or m[0] == '~' and re.search('^(?:' + m[1:] + ')', P[i]['i']) or m[0] not in '>~' and (m == group[i] or m == w.sys[i] + '/*')): g.append(i); free.discard(i); break
        loom = ['engine_loom', 'dash_loom', 'bay_loom', 'rear_loom']; own = {i: k for k in loom for i in got[k][4] if P[i]['g'].startswith('Wiring:')}; box = {k: [i for i in got[k][4] if i in own] for k in loom}          # plugs, grounds and covers belong to the wiring they touch most
        for i in sorted(free):
            n = {}
            for q in np.where((w.tp == i).any(1))[0]: a, b = w.tp[q]; j = own.get(int(b if a == i else a)); j and n.__setitem__(j, n.get(j, 0) + float(w.tl[2][q]) + 1e-4)
            got[max(n, key=n.get) if n else min((k for k in loom if box[k]), key=lambda k: np.maximum(np.maximum(w.L[box[k]] - w.H[i], w.L[i] - w.H[box[k]]), 0).sum(1).min())][4].append(i)
        self.asm = []; self.of = np.zeros(w.n, int); self.unit = []; self.to = np.zeros(w.n, int)
        for a, (k, name, d, o, ids) in sorted(got.items(), key=lambda x: (x[1][0], x[0])):
            if not ids: continue
            n = len(self.asm); self.asm.append((a, name, d, o)); self.of[ids] = n; table = [u for u in UNIT if u[0] == a]; split = {}
            for i in ids: u = next((u for u in table if re.search('^' + u[4], P[i]['i'])), None); split.setdefault(u[1] if u else 'loom' if P[i]['g'].startswith('Wiring:') or w.sys[i] == 'electric' and a in loom else group[i].split('/')[1], (u, []))[1].append(i)
            mid = (w.L[ids].min(0) + w.H[ids].max(0)) / 2
            for key, (u, l) in split.items():
                size = w.dim[l].max(1); v = (w.off[l] * size[:, None]).sum(0); c = (w.L[l].min(0) + w.H[l].max(0)) / 2 - mid; way = u[2] if u else None
                if isinstance(way, str) and way == 'yz': way = c * (0, 1, 1)
                if isinstance(way, str) and way == 'off': self.to[l] = len(self.unit); self.unit.append((f'{a}/{key}', n, v / np.linalg.norm(v), u[3])); continue
                if way is None or np.abs(way).max() < 1e-6: way = v if np.linalg.norm(v) > .3 * size.sum() else c
                q = int(np.argmax(np.abs(way))); t = np.zeros(3); t[q] = np.sign(way[q]) or 1; self.to[l] = len(self.unit); self.unit.append((f'{a}/{key}', n, t, u[3] if u else 6 + min((P[i].get('t') or 30) for i in l) / 100))

def at_end(w, W, ids, t=1.):
    """Where the pieces ids stand at time t, by the ways W of the plan"""
    memo = {}
    def go(i):
        if i not in memo: p, d, l, a, b = W[i]; memo[i] = (go(p) if p >= 0 else np.zeros(3)) + d * l * min(1, max(0, (t - a) / (b - a)))
        return memo[i]
    return np.array([go(k) for k in range(len(ids))])

def box(w, ids, E):
    """All the room a set needs from put together to taken apart"""
    L, H = w.L[ids], w.H[ids]; E = np.zeros((len(ids), 3)) if E is None else E; return np.minimum(L, L + E).min(0)[None], np.maximum(H, H + E).max(0)[None]

def arrange(w, S, gap, base, stay=()):
    """Whole assemblies or units on their way out. S: [(key, way, order, pieces, room)]"""
    k = [s[0] for s in S]; return Plan(w, [s[3] for s in S], [np.array(s[1], float) / np.linalg.norm(s[1]) for s in S], [s[2] for s in S], [-1] * len(S), [(fam(x), s[2]) for x, s in zip(k, S)], k, gap, regions=[s[4] for s in S], base=k.index(base), stay=[k.index(x) for x in stay if x in k], loose=True, hop=[q for q, x in enumerate(k) if HOP.search(x) and x != base and x not in stay])

class Store:
    """Ready plans by the content they were made from: only what has changed is worked out again."""
    def __init__(self, folder, marks): self.f = folder; self.marks = marks; self.code = hashlib.sha1(b''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), 'rb').read() for f in ('apart.py', 'mesh.py')) if folder and not os.environ.get('KEEP') else b'').hexdigest(); self.used = set(); folder and os.makedirs(folder, exist_ok=True)
    def file(self, what, ids): return f"{self.f}/{hashlib.sha1(json.dumps([what, self.code, [self.marks[i] for i in sorted(ids)]]).encode()).hexdigest()[:20]}.pkl"
    def get(self, what, ids, make):
        ids = sorted(ids); f = self.file(what, ids); self.used.add(os.path.basename(f))
        if self.f and os.path.exists(f): return pickle.load(open(f, 'rb'))
        r = make(ids)
        if self.f: t = f'{f}.{os.getpid()}'; pickle.dump(r, open(t, 'wb')); os.replace(t, f)
        return r

def note(pl): return {'weld': [(pl.names[i], pl.names[j], pl.why.get(i, [])) for i, j in pl.weld.items()], 'alt': [(pl.names[i], *v, pl.d[i].tolist()) for i, v in pl.alt.items() if i not in pl.weld], 'bad': len(pl.bad), 'brush': sorted({(pl.w.P[a]['i'], pl.w.P[b]['i']) for a, b in pl.brush})}

def inner(w, ids, store, key):
    """The plan of one group or assembly, in numbers of the sorted ids: (ways, note)"""
    def make(ids): pl = flat(w, ids); return each(pl), note(pl)
    return store.get('flat', ids, make) if len(ids) > 1 and not all(w.P[i]['g'].startswith('Wiring:') for i in ids) else ({k: (-1, np.array((0, 0, 1.)), 0., 0., 1.) for k in range(len(ids))}, {'weld': [], 'alt': [], 'bad': 0, 'brush': []})

class Sides:
    """Plans of groups and assemblies; the right side is the mirror image of the left one, where the pieces are."""
    def __init__(self, w, store): self.w = w; self.store = store; self.done = {}; self.twin = [self.other(i) for i in range(w.n)]
    def other(self, i):
        w = self.w; s = w.P[i]['i']; j = w.ID.get(SIDE.sub(lambda m: m[1] + m[2] + 'l', s)); return j if j is not None and j != i and np.abs(np.r_[w.L[i][0] + w.H[j][0], w.H[i][0] + w.L[j][0], w.L[i][1:] - w.L[j][1:], w.H[i][1:] - w.H[j][1:]]).max() < .003 else None
    def split(self, ids):
        """-> the left half that has to be worked out, if ids are a right side or both sides"""
        m = [self.twin[i] for i in ids]
        if None not in m: return tuple(sorted(m))
        R = [i for i, q in zip(ids, m) if q is not None]; L = tuple(sorted(q for q in m if q is not None)); return L if R and set(L).isdisjoint(R) and set(L) | set(R) == set(ids) and self.w.L[list(L)][:, 0].min() > .1 else None
    def tasks(self, sets): return sorted({self.split(x) or x for x in (tuple(sorted(i)) for i in sets) if len(x) > 1}, key=len, reverse=True)
    def way(self, ids):
        if ids in self.done: return self.done[ids]
        L = self.split(ids)
        if L is None: self.done[ids] = inner(self.w, ids, self.store, ''); return self.done[ids]
        O, n = self.way(L); at = {q: k for k, q in enumerate(ids)}; W = {}; right = {self.twin[i]: k for k, i in enumerate(ids) if self.twin[i] is not None}
        for k, q in enumerate(L):
            p, d, *x = O[k]
            if q in at: W[at[q]] = (at[L[p]] if p >= 0 else -1, d, *x)
            W[right[q]] = (right[L[p]] if p >= 0 else -1, d * (-1, 1, 1), *x)
        self.done[ids] = W, n; return W, n

def crew(w, sets, store, n, say):
    """Works out what is not in the store yet, with n processes that share the meshes"""
    f = store.f; T = [t for t in Sides(w, store).tasks(sets) if len(t) > 1 and not all(w.P[i]['g'].startswith('Wiring:') for i in t) and not os.path.exists(store.file('flat', t))]
    if len(T) < 2: return
    say(f'  {len(T)} plans to work out ({sum(map(len, T))} pieces)'); M = w.M
    for k, a in enumerate(M): np.save(f'{f}/M{k}.npy', a)
    w.M = None; seen, w.seen = w.seen, {}; pickle.dump((w, store.marks, T), open(f + '/crew.pkl', 'wb')); w.M = M; w.seen = seen
    for x in glob.glob(f + '/*.job'): os.remove(x)
    P = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'work', f], env={**os.environ, 'NUMBA_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'}) for _ in range(n)]
    for p in P: p.wait()
    for x in [*glob.glob(f + '/*.job'), *glob.glob(f + '/M?.npy'), f + '/crew.pkl']: os.remove(x)

def work(f):
    w, marks, T = pickle.load(open(f + '/crew.pkl', 'rb')); w.M = tuple(np.load(f'{f}/M{k}.npy', mmap_mode='c') for k in range(6)); w.M = tuple(np.ndarray(a.shape, a.dtype, a) for a in w.M); store = Store(f, marks)
    for k, t in enumerate(T):
        try: os.close(os.open(f'{f}/{k}.job', os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        z = time.time(); _, n = inner(w, t, store, ''); print(f'    {w.P[t[0]]["i"]} and {len(t) - 1} others: {time.time() - z:.0f} s, {len(n["weld"])} stay with a neighbour' + (f', {n["bad"]} BAD' if n['bad'] else ''), flush=True)


class Ways:
    """Collects everything for apart.json"""
    def __init__(self, w, store, say=print):
        self.w = w; self.store = store; self.say = say; self.s = Sort(w); self.dirs = []; self.notes = {}; self.scopes = {}; self.units = [np.where(self.s.to == k)[0] for k in range(len(self.s.unit))]; self.done = {}
    def plans(self):
        S = Sides(self.w, self.store); self.W = [S.way(tuple(u.tolist())) for u in self.units]; self.twin = np.array([-1 if t is None else t for t in S.twin]); self.notes.update({self.s.unit[k][0]: n for k, (_, n) in enumerate(self.W)})
    def d_(self, d):
        d = [round(float(x), 4) + 0. for x in d]
        if d not in self.dirs: self.dirs.append(d)
        return self.dirs.index(d)
    def rows(self, ids, W): return [x for i, (p, d, l, a, b) in sorted(W.items()) for x in (int(ids[i]), int(ids[p]) if p >= 0 else -1, self.d_(d), round(l * 1000), round(a * 1000), max(round(a * 1000) + 1, round(b * 1000)))]
    def legs(self, S, gap, base, stay, tag):
        """S: {key: (key, way, order, pieces, room)} -> {key: (rides on key or None, direction, length, from, to)}, {key: where it ends}"""
        if len(S) < 2: return {k: (None, np.array((0, 0, 1.)), 0., 0., 1.) for k in S}, {k: np.zeros(3) for k in S}
        keys = list(S); base = S[base][0]
        def make(_): pl = arrange(self.w, list(S.values()), gap, base, stay); return pl.ways(), note(pl)
        W, self.notes[tag] = self.store.get(['legs', gap, base, list(stay), [(k, np.round(s[1], 4).tolist(), s[2], len(s[3]), np.round(np.concatenate(s[4]), 4).tolist()) for k, s in S.items()]], [i for s in S.values() for i in s[3]], make); E = at_end(self.w, W, keys)
        return {k: (keys[W[i][0]] if W[i][0] >= 0 else None, *W[i][1:]) for i, k in enumerate(keys)}, {k: E[i] for i, k in enumerate(keys)}
    def scope(self, name, want, base=None, stay=(), gap=.05, ids=None, whole=False):
        """An arrangement of the pieces in `want` (a mask). stay: assemblies that neither move nor open. whole: the units stay in one piece (single pieces of a whole car would be dust)."""
        w, s = self.w, self.s; t = time.time(); mem = {}; size = lambda l: float(np.prod(w.H[l].max(0) - w.L[l].min(0) + .02))
        for k, u in enumerate(self.units):
            l = u[want[u]]
            if len(l): mem.setdefault(s.unit[k][1], {})[k] = l
        if sum(map(len, mem.values())) < 2: return
        level = {}; room = {}; still = {a for a in mem if s.asm[a][0] in stay}
        for a, U_ in mem.items():
            key = s.asm[a][0]; S = {}
            for k, l in U_.items():
                ids_, W = self.units[k], self.W[k][0]; E = at_end(w, W, ids_)[np.isin(ids_, l)]; S[k] = (s.unit[k][0], s.unit[k][2], s.unit[k][3], l.tolist(), box(w, l, None if a in still or whole else E))
            if a in still: level[a] = {k: (None, np.array((0, 0, 1.)), 0., 0., 1.) for k in S}; E = {k: np.zeros(3) for k in S}
            else:
                left = next((b for b in mem if s.asm[b][0] == key[:-1] + 'l' and b != a and b in level), None) if key[-2:] in ('_r', 'fr', 'rr') else None; pair = {k: next((q for q in mem[left] if s.unit[q][0].split('/')[1] == s.unit[k][0].split('/')[1] and np.array_equal(np.sort(self.twin[U_[k]]), mem[left][q])), None) for k in U_} if left is not None else {0: None}
                if None not in pair.values() and len(set(pair.values())) == len(mem[left]): back = {q: k for k, q in pair.items()}; f = np.array((-1, 1, 1)); level[a] = {k: (back.get(level[left][q][0]), level[left][q][1] * f, *level[left][q][2:]) for k, q in pair.items()}; E = {k: self.ends[left][q] * f for k, q in pair.items()}          # the mirror image of the left side
                else: b = next((k for k in S if s.unit[k][0] == f'{key}/{BASE.get(key)}'), None); level[a], E = self.legs(S, gap * .6, b if b is not None else max(S, key=lambda k: (S[k][2] if S[k][2] > 7 else 0, size(S[k][3]))), (), f'{name}: {key}')
                self.ends = getattr(self, 'ends', {}); self.ends[a] = E
            room[a] = tuple(f_(np.stack([S[k][4][q][0] + f_(np.stack([E[k], np.zeros(3)]), 0) for k in S]), 0)[None] for q, f_ in ((0, np.min), (1, np.max)))
        L = {a: (s.asm[a][0], np.array(AROUND.get(name, {}).get(s.asm[a][0], s.asm[a][2]), float), s.asm[a][3], [i for l in U_.values() for i in l.tolist()], room[a]) for a, U_ in mem.items()}; index = {s.asm[a][0]: a for a in mem}; b = index.get(base); lead = {}; apart = {}
        if name == 'car':          # the whole car: engine, clutch and gearbox go together
            for x, y in TRAIN.items(): lead.setdefault(index[y], [index[y]]).append(index[x])
            for y, l in lead.items():
                apart, E = self.legs({a: (L[a][0], *WITH[L[a][0]], *L[a][3:]) for a in l}, gap, y, (), f'{name}: {L[y][0]} train'); L[y] = (*L[y][:3], sum((L[a][3] for a in l), []), tuple(f_(np.stack([f_(np.concatenate([room[a][q], room[a][q] + E[a]]), 0) for a in l]), 0)[None] for q, f_ in ((0, np.min), (1, np.max))))
                for a in l: a != y and L.pop(a)
        first, _ = self.legs(L, gap, b if b is not None else max(L, key=lambda a: size(L[a][3])), [x for x in stay if x in index], name)
        two = any(len(v) > 1 for a, v in level.items() if a not in still); cut = (0, 0, .5) if len(L) < 2 else (.55, .7, 1) if lead else (.36, .36, .64) if two else (.5, .5, .5); nodes = []; hop = []; at = [-2] * len(self.units); node = {}; node2 = {}; of = {a: y for y, l in lead.items() for a in l}; key_ = lambda a: s.asm[a][0]
        def go(T, k, seen, up, f, t, name_):
            if k in seen: return seen[k]
            p, d, l, a, b = T[k]; q = go(T, p, seen, up, f, t, name_) if p is not None else up; seen[k] = q
            if l: nodes.append([q, self.d_(d), round(l * 1000), round((f + (t - f) * a) * 1000), max(round((f + (t - f) * a) * 1000) + 1, round((f + (t - f) * b) * 1000))]); seen[k] = len(nodes) - 1; HOP.search(name_(k)) and hop.append(seen[k])
            return seen[k]
        for a in mem:
            n = go(first, of.get(a, a), node, -1, 0, cut[0] or .5, key_); seen = {}
            if a in of: n = go(apart, a, node2, n, cut[0], cut[1], key_)
            for k in level[a]: at[k] = go(level[a], k, seen, n, cut[1], cut[2], lambda k: s.unit[k][0])
        self.scopes[name] = {'nodes': [x for q in nodes for x in q], 'hop': hop, 'at': at, 'inside': [cut[2], 1], 'still': [k for a in mem if a in still or whole for k in mem[a]], **({'ids': [int(i) for i in ids]} if ids is not None else {})}
        if time.time() - t > 5: self.say(f'  {name}: {len(mem)} assemblies, {time.time() - t:.0f} s')
    def all(self):
        w, s = self.w, self.s; self.plans(); y = (w.L[:, 1] + w.H[:, 1]) / 2; no = np.zeros(w.n, bool); groups = {}
        for i, p in enumerate(w.P): groups.setdefault(f"{w.sys[i]}/{p['g']}", []).append(i)
        for a, (key, *_) in enumerate(s.asm): self.scope(key, s.of == a, gap=.03)
        for key, ids in groups.items():
            if len(set(s.to[ids])) > 1: m = no.copy(); m[ids] = True; self.scope(key, m, gap=.03, ids=ids)
        for k in VIEW: self.scope(k, np.array([VIEW[k](w.sys[i], y[i]) for i in range(w.n)]), base=k, gap=.05)
        self.scope('car', ~no, base='shell', stay=FIXED, gap=.07, whole=True)
        return {'asm': [[a[0], a[1]] for a in s.asm], 'unit': [[u[0], u[1]] for u in s.unit], 'of': s.to.tolist(), 'plans': [self.rows(self.units[k], self.W[k][0]) for k in range(len(self.units))], 'scopes': self.scopes, 'dirs': self.dirs}

def options(doc, parts, stock):
    """doc was worked out for the pieces `stock` only: numbers it as in `parts`, and each piece of an option goes where the first piece it stands in for (`fr`) goes."""
    of = [-1] * len(parts); at = {p['i']: k for k, p in enumerate(parts)}
    for k, u in zip(stock, doc['of']): of[k] = u
    for q in doc['plans']:
        for i in range(0, len(q), 6): q[i] = stock[q[i]]; q[i + 1] = stock[q[i + 1]] if q[i + 1] >= 0 else -1
    for s in doc['scopes'].values():
        if s.get('ids'): s['ids'] = [stock[i] for i in s['ids']]
    for k, p in enumerate(parts):
        if of[k] >= 0: continue
        l = p.get('fr') or []; l = [l] if isinstance(l, str) else l; j = next((at[i] for i in l if i in at and of[at[i]] >= 0), stock[0]); of[k] = of[j]; q = doc['plans'][of[k]]; n = next((i for i in range(0, len(q), 6) if q[i] == j), None)
        if n is not None: q += [k, *q[n + 1:n + 6]]
        for s in doc['scopes'].values():
            if s.get('ids') and j in s['ids']: s['ids'].append(k)
    doc['of'] = of

def build(parts, systems, O, to, work, say=print, only=None, name='apart.json'):
    """Called by pack.py: marks the pieces that are not closed (`op`: a cut shows them as a line) and writes to/apart.json; -> its mark. Ready plans are kept in the folder work. A changed system takes some minutes."""
    import solid
    M = {}; at = {s['k']: k for k, s in enumerate(systems)}; code = hashlib.sha1(b''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), 'rb').read() for f in ('ways.py', 'apart.py', 'mesh.py', 'solid.py'))).hexdigest()
    sig = hashlib.sha1(json.dumps([code, [s['h'] for s in systems], [[p['i'], p['g'], p.get('o'), p.get('t'), p.get('r'), p.get('w')] for p in parts]]).encode()).hexdigest()[:10]; os.makedirs(work, exist_ok=True); f = f'{to}/{name}'; keep = work + '/last.json'          # only: work out these pieces (numbers) instead of all but the options, see ways_auto.py
    if os.path.exists(f) and os.path.exists(keep):
        last = json.load(open(keep))
        if last['sig'] == sig:
            for k in last['open']: parts[k]['op'] = 1
            return sig
    t = time.time()
    for s in systems:
        m, _ = Me.load(f"{O}/{s['k']}.glb"); M.update({k: v[:2] for k, v in m.items()})
    A = [M.get(p['i'], (np.zeros((3, 3)), np.array([[0, 1, 2]]))) for p in parts]; marks = [[p['i'], p.get('o'), p.get('t'), p.get('r'), p['g'], hashlib.sha1(V.tobytes() + F.tobytes()).hexdigest()] for p, (V, F) in zip(parts, A)]; store = Store(work, marks); op = []
    for k, (V, F) in enumerate(A):
        if store.get('open', [k], lambda _: solid.is_open(V, F, *solid.look(V, F))): op.append(k); parts[k]['op'] = 1
    say(f'  {len(op)} pieces are not closed; {time.time() - t:.0f} s'); stock = [k for k, p in enumerate(parts) if not p['i'].startswith(('op_', 'at_'))] if only is None else only; one = len(stock) < len(parts)
    if one: every, parts, A = parts, [parts[k] for k in stock], [A[k] for k in stock]; store.marks = [marks[k] for k in stock]          # pieces of an option take the way of what they stand in for, see options()
    w = World(parts, systems, A); say(f'  {len(w.tk)} pairs touch; {time.time() - t:.0f} s'); c = Ways(w, store, say); crew(w, [u.tolist() for u in c.units], store, max(1, (os.cpu_count() or 2) * 2 // 3), say); doc = {'sig': sig, **c.all()}; notes = c.notes
    if one: options(doc, every, stock)
    open(f + '.new', 'w').write(json.dumps(doc, separators=(',', ':'))); os.replace(f + '.new', f); json.dump({'sig': sig, 'open': op}, open(keep, 'w')); json.dump(notes, open(work + '/notes.json', 'w'), indent=0, default=lambda x: np.asarray(x).tolist())
    for x in os.listdir(work):
        if x.endswith('.pkl') and x not in store.used: os.remove(f'{work}/{x}')
    say(f'  ways of taking apart: {len(doc["asm"])} assemblies, {len(doc["unit"])} units, {len(doc["scopes"])} arrangements, {time.time() - t:.0f} s'); return sig

# ---------------------------------------------------------------- the check: does anything run through anything?
def nodes_of(doc, k):
    """The same sums as viewer/car_apart.js: -> [(rides on, leg, from, to)], the node of each piece (-1: stays), the pieces it is for"""
    dirs = np.array(doc['dirs'], float); of = np.array(doc['of']); N = []; node = np.full(len(of), -1); s = doc['scopes'].get(k); names = [u[0] for u in doc['unit']]
    def plan(r, f, t, up):
        by = {r[q]: r[q:q + 6] for q in range(0, len(r), 6)}; own = {}
        def go(i):
            if i in own: return own[i]
            own[i] = up; _, p, d, l, a, b = by[i]; q = go(p) if p >= 0 else up
            if l: N.append((q, dirs[d] * l / 1000, f + (t - f) * a / 1000, f + (t - f) * b / 1000)); q = len(N) - 1
            own[i] = q; return q
        for i in by: node[i] = go(i)
    if not s: plan(doc['plans'][names.index(k)], 0, 1, -1); return N, node, np.where(of == names.index(k))[0]
    v = s['nodes']
    for q in range(0, len(v), 5): N.append((v[q], dirs[v[q + 1]] * v[q + 2] / 1000, v[q + 3] / 1000, v[q + 4] / 1000, q // 5 in s['hop']))
    for u, a in enumerate(s['at']):
        if a == -2: continue
        node[of == u] = a
        if u not in s['still']: plan(doc['plans'][u], *s['inside'], a)
    return N, node, np.array(s['ids']) if 'ids' in s else np.where(np.isin(of, [u for u, a in enumerate(s['at']) if a != -2]))[0]
def stand(N, node, t):
    at = {-1: np.zeros(3)}
    def go(q):
        if q not in at: p, l, a, b, *h = N[q]; at[q] = go(p) + (l * min(1, max(0, (t - a) / (b - a))) if not (h and h[0]) else l if t >= b else 0 if t <= a else (0, 0, 1e3 * (q + 1)))          # 1 km up: hidden
        return at[q]
    return np.array([go(int(q)) for q in node])
def count(M, touching, doc, k, ids=None, steps=20):
    """pairs that cross and do not when assembled, at `steps` positions of the slider; touching: sorted a * n + b"""
    N, node, own = nodes_of(doc, k); n = len(node); own = own if ids is None else np.intersect1d(own, ids); out = []; which = {}
    for t in np.linspace(0, 1, steps + 1)[1:]:
        c = np.array(Me.crossing(M, stand(N, node, t), own, EPS)).reshape(-1, 2); c = c[~np.isin(c[:, 0] * n + c[:, 1], touching)]; out.append(len(c)); [which.setdefault((a, b), []).append(round(float(t), 2)) for a, b in c.tolist()]
    return out, which

if __name__ == '__main__':
    a = sys.argv[1:]; O = os.environ['CAR_OUT']; to = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../viewer/car')
    if a[:1] == ['work']: work(a[1]); sys.exit()
    if a[:1] == ['notes']:
        for k, n in json.load(open(O + '/.apart/notes.json')).items():
            l = [f'{x} stays with {y}, held by {", ".join(z[:4])}' for x, y, z in n['weld']] + [f'{x}: way {np.round(d, 2).tolist()} blocked by {", ".join(z[:4])}, takes {np.round(e, 2).tolist()}' for x, d, z, e in n['alt']]
            if l and (len(a) < 2 or any(q in k for q in a[1:])): print(k); print(*('   ' + x for x in l), sep='\n')
        sys.exit()
    doc, P = json.load(open(to + '/apart.json')), json.load(open(to + '/parts.json')); M = {}
    for s in P['systems']: m, _ = Me.load(f"{O}/{s['k']}.glb"); M.update({k: v[:2] for k, v in m.items()})
    M = Me.forest([M.get(p['i'], (np.zeros((3, 3)), np.array([[0, 1, 2]]))) for p in P['parts']]); n = len(P['parts']); t = Me.crossing(M, np.zeros((n, 3)), np.arange(n), 0); touching = np.sort(t[:, 0] * n + t[:, 1]); y = np.array([(p['b'][1] + p['b'][4]) / 2 for p in P['parts']])
    for k in a or ['car', 'engine', 'gearbox']:
        ids = [i for i, p in enumerate(P['parts']) if not p['i'].startswith(('op_', 'at_')) and (k not in VIEW or VIEW[k](P['systems'][p['s']]['k'], y[i]))]; r, w = count(M, touching, doc, k, ids); print(f'{k}: at 5, 10 ... 100 % {r}; {len(w)} different pairs', *(f"   {P['parts'][x]['i']} x {P['parts'][y_]['i']} at {v}" for (x, y_), v in list(w.items())[:40]), sep='\n')
