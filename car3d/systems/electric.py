"""System `electric`: battery, fuse boxes, relays, computers and the complete wiring.
Circuits, wire colours and ECU pins come from viewer/electrical.js and viewer/pins.json; the routes follow Mazda's 1997 connector location drawings.
The end of each branch is found on the built pieces of the other systems ($CAR_OUT/<system>.glb and info/<system>.json, field `wire`); where a piece is not built yet the
position in UNITS is used. Run it again when the others are done. Writes info/electric.json too: the records of the wires cannot be written by hand.
What the cars before 1996 have otherwise (other nets, colours, plugs, places) comes from electric_1990.py; their records go to info/electric.<years>.json."""
from lib import *
import numpy as np, re, glob, heapq, base64, gzip, subprocess, shutil, time, tempfile
from mathutils.bvhtree import BVHTree
T0 = time.time(); reset(); HERE = os.path.dirname(os.path.abspath(__file__)); VIEW = os.path.join(HERE, '../../viewer'); OUT = os.environ.get('CAR_OUT', '/tmp'); REC = {}
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); mm = .001

def P(pid, objs, name, group, what, how, off=(0, 0, 1), step=2, sure='estimate', near=(), smooth=35, **k):
    """part + record"""
    o = part(pid, *(objs if isinstance(objs, (list, tuple)) else [objs]), smooth=smooth); info(pid, name, group, what, how, off, step, sure, near, **k); return o
def info(pid, name, group, what, how, off=(0, 0, 1), step=2, sure='estimate', near=(), **k):
    d = V(off).normalized(); REC[pid] = {'name': name, 'group': group, 'what': what, 'how': how, 'with': list(near), 'off': [round(x, 3) for x in d], 'step': step, 'sure': sure, **{a: b for a, b in k.items() if b}}
def frame(o, z, up=(0, 0, 1)):
    """Local frame at o: z axis given, y as close to `up` as it can be."""
    z = V(z).normalized(); up = V(up); u = up.cross(z)
    if u.length < 1e-3: u = V((1, 0, 0)) if abs(z.x) < .9 else V((0, 1, 0)); u = (u - z * u.dot(z))
    u.normalize(); v = z.cross(u); M = Matrix((u, v, z)).transposed().to_4x4(); M.translation = V(o); return M
def axes(o, x, z):
    x, z = V(x).normalized(), V(z).normalized(); M = Matrix((x, z.cross(x), z)).transposed().to_4x4(); M.translation = V(o); return M
def put(M, *objs):
    for o in objs: apply(o); o.data.transform(M)
    return list(objs)
def txt(s, at, size, u=(1, 0, 0), v=(0, 1, 0), m='label_white'): return text(s, at, size, u, v, .00015, m)
def shell_box(c, size, wall, material, r=.004, open_dir=2, sign=-1):
    """A box open on one side (covers, cases)."""
    q = r + .001; so, co = list(size), list(c); so[open_dir] += q; co[open_dir] += sign * q / 2; o = box(co, so, material, r, 3)          # longer than wanted, so that the rim is cut off square
    i = [s - 2 * wall for s in size]; i[open_dir] = size[open_dir] + 2 * q; cc = list(c); cc[open_dir] += sign * (wall + q); sl = [s * 1.5 for s in size]; sl[open_dir] = 4 * q; cs = list(c); cs[open_dir] += sign * (size[open_dir] / 2 + 2 * q)
    return cut(cut(o, box(cc, i, material, max(r - wall, .0005), 2)), box(cs, sl, material, 0))

def sockets(P_, z0, z1, w=.0062, t=.0030, m='zinc'):
    """Sprung sockets the blades of fuses and relays push into: two leaves and a foot."""
    return [o for x, y, turn in P_ for o in (box((x, y, z0 + .001), (w, t, .002) if not turn else (t, w, .002), m, .0002, 1), *[box((x + (0 if not turn else e), y + (e if not turn else 0), (z0 + z1) / 2), (w, .0005, z1 - z0) if not turn else (.0005, w, z1 - z0), m, .0001, 1) for e in (-t / 2 + .00025, t / 2 - .00025)])]
def frame_(c, size, wall, m, r=.002):          # four walls, open above and below
    return cut(box(c, size, m, r, 2), box(c, (size[0] - 2 * wall, size[1] - 2 * wall, size[2] * 1.2), m, .0005, 1))

# ================================================================ circuits
def load_nets():
    keep = os.path.join(OUT, '.electric_nets.json'); node = shutil.which('node')
    if node:
        js = "import {PARTS,NETS} from '%s';console.log(JSON.stringify({nets:NETS,parts:PARTS.map(e=>({id:e.id,name:e.name,type:e.type,a:e.a,b:e.b,sys:e.sys,pin:e.pin,amp:e.amp,info:e.info}))}))" % ('file://' + os.path.realpath(os.path.join(VIEW, 'electrical.js')))
        with tempfile.NamedTemporaryFile('w', suffix='.mjs', delete=False) as f: f.write(js)
        r = subprocess.run([node, f.name], capture_output=True, text=True); os.remove(f.name)
        if r.returncode == 0: open(keep, 'w').write(r.stdout)
        else: print('node:', r.stderr[:300])
    return json.load(open(keep))
D_ = load_nets(); NETS = D_['nets']; EL = {e['id']: e for e in D_['parts']}; PIN = json.load(open(os.path.join(VIEW, 'pins.json')))['cars']['9697']
CNAME = {'B': 'black', 'W': 'white', 'R': 'red', 'G': 'green', 'L': 'blue', 'Y': 'yellow', 'O': 'orange', 'V': 'violet', 'P': 'pink', 'BR': 'brown', 'GY': 'grey', 'LG': 'light green', 'LB': 'light blue'}
def cname(c): a = c.split('/'); return CNAME[a[0]] + ((' with an ' if CNAME[a[1]][0] == 'o' else ' with a ') + CNAME[a[1]] + ' stripe' if len(a) > 1 else '')

# signal wires that electrical.js has no net for: key, colour, units, what it carries (colours: Mazda 1996 connector views)
SIG = [
 ('4F', 'W', 'cas ecu', 'The crank angle signal: 5 volt pulses from the cam angle sensor, four for each turn of the camshaft. The ECU times spark and fuel by them.'),
 ('4G', 'Y/L', 'cas ecu', 'The cylinder signal from the cam angle sensor. It tells the ECU which cylinder comes next.'),
 ('4H', 'Y/W', 'crank ecu', 'One end of the coil in the crank pulley sensor. Mazda used it to spot misfires. The 1997 car has other colours here.'),
 ('4E', 'Y/B', 'crank ecu', 'The other end of the coil in the crank pulley sensor.'),
 ('4N', 'BR/Y', 'coil14 ecu', 'The trigger for the coil of cylinders 1 and 4. The ECU sends a 5 volt pulse, the igniter in the coil does the switching.'),
 ('4R', 'BR', 'coil23 ecu', 'The trigger for the coil of cylinders 2 and 3.'),
 ('3B', 'R/W', 'maf ecu', 'The airflow signal: a voltage that rises with the air the engine draws, 1 to 2 volts at idle.'),
 ('3K', 'R/B', 'maf ecu', 'The intake air temperature. The sensor sits inside the airflow meter; its voltage falls as the air gets warmer.'),
 ('3O', 'B/L', 'ecu maf tps ect egrpos boost', 'The clean ground of the sensors. It goes back to the ECU and not to the body, so that the current of motors and lamps cannot disturb the readings.'),
 ('3I', 'LG/W', 'ecu tps egrpos boost', 'The 5 volt supply that the ECU makes for the sensors with a variable resistor.'),
 ('3F', 'R/B', 'tps ecu', 'The throttle position: from under 1 volt closed to about 4 volts wide open.'),
 ('3L', 'R', 'tps ecu', 'The idle contact in the throttle sensor. It is grounded while the pedal is up.'),
 ('3G', 'L/W', 'ect ecu', 'The coolant temperature: about 3 volts at 20 °C, under 1 volt warm.'),
 ('3H', 'BR/B', 'boost ecu', 'The air pressure signal of the EGR boost sensor.'),
 ('3N', 'B/Y', 'boost ecu', 'The exhaust gas pressure signal of the EGR boost sensor.'),
 ('3J', 'LG/R', 'egrpos ecu', 'The position of the EGR valve, sent back to the ECU.'),
 ('3C', 'R/G', 'o2f ecu', 'The signal of the front oxygen sensor: near 0.9 volt when the mixture is rich, near 0.1 volt when it is lean.'),
 ('3D', 'R/L', 'o2r ecu', 'The signal of the rear oxygen sensor, behind the catalyst. It shows whether the catalyst still works.'),
 ('1M', 'G/R', 'cluster ecu', 'The speed signal: pulses from the speedometer, more per second the faster the car goes.'),
 ('4L', 'B/W', 'ecu cluster dlc', 'The engine speed for the tachometer: about 6 volts on average at idle.'),
 ('1D', 'W/B', 'ecu dlc2', 'The diagnosis data line (K-line) to the 16-pin plug under the dash.'),
 ('1I', 'LG/Y', 'ecu dlc', 'The test line TEN. Bridged to ground in the diagnosis box it puts the ECU in its test mode, for setting the timing.'),
 ('bagd1', 'G/R', 'bagu clock', 'One side of the igniter in the driver’s air bag. Never probe it: a test lamp can fire the bag.'),
 ('bagd2', 'G/O', 'bagu clock', 'The other side of the igniter in the driver’s air bag.'),
 ('bagp1', 'G/W', 'bagu bagp', 'One side of the igniter in the passenger’s air bag. Never probe it: a test lamp can fire the bag.'),
 ('bagp2', 'G', 'bagu bagp', 'The other side of the igniter in the passenger’s air bag.'),
 ('abfl1', 'R', 'abssfl absu', 'The left front wheel speed sensor: a small alternating voltage whose frequency follows the wheel.'), ('abfl2', 'W', 'abssfl absu', 'The return of the left front wheel speed sensor.'),
 ('abfr1', 'O', 'abssfr absu', 'The right front wheel speed sensor.'), ('abfr2', 'Y', 'abssfr absu', 'The return of the right front wheel speed sensor.'),
 ('abrl1', 'Y/L', 'abssrl absu', 'The left rear wheel speed sensor.'), ('abrl2', 'LG', 'abssrl absu', 'The return of the left rear wheel speed sensor.'),
 ('abrr1', 'L', 'abssrr absu', 'The right rear wheel speed sensor.'), ('abrr2', 'R/W', 'abssrr absu', 'The return of the right rear wheel speed sensor.'),
 ('abv1', 'Y/W', 'absu abshu', 'One of the six valve wires. The ABS computer grounds it for a few thousandths of a second to hold or release the pressure at a wheel.'),
 ('abv2', 'Y/R', 'absu abshu', 'One of the six valve wires between the ABS computer and the hydraulic unit.'), ('abv3', 'Y', 'absu abshu', 'One of the six valve wires between the ABS computer and the hydraulic unit.'),
 ('abv4', 'Y/B', 'absu abshu', 'One of the six valve wires between the ABS computer and the hydraulic unit.'), ('abv5', 'Y/G', 'absu abshu', 'One of the six valve wires between the ABS computer and the hydraulic unit.'),
 ('abv6', 'BR', 'absu abshu', 'One of the six valve wires between the ABS computer and the hydraulic unit.'), ('abpr', 'R/Y', 'absu abshu', 'Switches the relay of the ABS pump.'), ('abvr', 'L/O', 'absu abshu', 'Switches the relay of the ABS valves.'),
 ('crz1', 'P', 'cruise crzact', 'The common wire of the valves in the cruise actuator. The brake switch cuts it.'), ('crz2', 'G/O', 'cruise crzact', 'The valve that lets vacuum into the cruise actuator, to open the throttle.'),
 ('crz3', 'G/Y', 'cruise crzact', 'The valve that lets air into the cruise actuator, to close the throttle.'), ('crz4', 'G/B', 'cruise crzact', 'The release valve of the cruise actuator: without current it opens and the throttle shuts.'),
 ('spl1', 'R/Y', 'radio spkl', 'The left door speaker, plus side.'), ('spl2', 'R/L', 'radio spkl', 'The left door speaker, minus side. Not a ground: the radio drives both sides.'),
 ('spr1', 'L/O', 'radio spkr', 'The right door speaker, plus side.'), ('spr2', 'L/W', 'radio spkr', 'The right door speaker, minus side. Not a ground: the radio drives both sides.'),
 ('mir1', 'BR/Y', 'mirsw mirl', 'Left mirror motor, up and down. The switch swaps plus and minus to change the direction.'), ('mir2', 'BR/B', 'mirsw mirl mirr', 'The common wire of the mirror motors.'), ('mir3', 'LG', 'mirsw mirl', 'Left mirror motor, left and right.'),
 ('mir4', 'BR', 'mirsw mirr', 'Right mirror motor, up and down.'), ('mir5', 'LG/B', 'mirsw mirr', 'Right mirror motor, left and right.'),
 ('wlev', 'L', 'washlev cluster', 'The level switch in the washer bottle. It lights a lamp in the cluster when the bottle is nearly empty.'),
]
# what each net of electrical.js does, one sentence or two for the reader
NT = dict(
 BAT='Straight from the battery, without a fuse as far as the starter and the main fuse block. It is live with the key out, so the battery comes off before anybody works on it.',
 W='Everything behind the 80 A MAIN fuse. The alternator sends its current back to the battery through the same wire.', BTN='Always live. Feeds the TAIL, ROOM, HAZARD and STOP fuses in the cabin, which must work without the key.',
 DEFOG='Feeds the rear window heater of the hardtop through its own fuse in the trunk. Always live.', ANT='Always live. Feeds the power antenna through its own fuse in the trunk.',
 INJF='Always live. Feeds the main relay’s contact, and tells the alternator’s regulator the battery voltage.', HEAD='Always live. Feeds the headlight relay, the flash-to-pass contact and the relay of the lids.',
 RETR='Always live. Feeds only the two motors that lift the headlights.', CFAN='Always live. Waits at the contact of the radiator fan relay.', ADF='Always live. Feeds the second fan and the compressor clutch through their relays.', ABSF='Always live. Feeds the pump of the ABS unit through its relay.',
 TAIL='Always live. Waits at the relay of the parking lights, coil and contact.', ROOM='Always live. Keeps the clock, the radio memory and the ECU’s memory alive, and feeds the interior and trunk lights and the chime.', HAZ='Always live. Carries the current of all turn signals and hazards to the flasher unit.', STOP='Always live. Feeds the brake light switch, the horn relay and the cruise unit.',
 ACC='Live with the key in ACC and ON, off while cranking. Feeds the CIGAR fuse.', IG1='Live in ON and START. Feeds the ignition coils directly, and the ENGINE and METER fuses.', IG2='Live in ON only. Feeds heater, wipers and windows; it rests while cranking so that the starter gets all the current.', ST='Live only while the key is held in START. It goes to the switch on the clutch pedal first.',
 CIG='Live in ACC and ON. Feeds the lighter, the radio and the mirrors.', ENG='Live in ON and START. Pulls in the main relay and feeds the fan relays’ coils, the ABS computer and one supply of the air bag computer.', MET='Live in ON and START. Feeds the cluster, the turn switch, the reversing lights, the oxygen sensor heaters and the cruise switch.',
 HTR='Live in ON. Feeds the blower motor; the fan switch and its resistors sit on the ground side.', WIP='Live in ON. Feeds wipers and washer, and the coils of the A/C and defroster relays.', PW='Live in ON. Feeds the two window switches in the console.', STS='Live while cranking with the clutch down. Pulls in the starter’s solenoid. The first stretch is plain brown.',
 P1C='Tells the stock ECU of a 1996 car that the engine is being cranked. 1997 cars do not have this wire.', MR='Live while the main relay is closed. Feeds the ECU, the injectors, the valves, the airflow meter, the cam sensor and the pump relay: if it is dead, nothing in the engine bay moves.', FP='Live while the ECU holds the pump relay closed: for a moment at key-on, then as long as the engine turns.',
 P1U='The ECU grounds it to close the fuel pump relay.', P4U='The ECU grounds it for each shot of injector 1: a few thousandths of a second.', P4V='The ECU grounds it for each shot of injector 2.', P4W='The ECU grounds it for each shot of injector 3.', P4X='The ECU grounds it for each shot of injector 4.',
 P4Q='The ECU switches it to ground several hundred times a second. The longer the on time, the more air passes the shut throttle.', P4T='The ECU grounds it to draw fuel vapour from the canister into the engine.', P4J='The ECU grounds it after a hot start to raise the fuel pressure for a while.', P4O='The vent side of the EGR control. The ECU grounds it to close the EGR valve again.', P4P='The vacuum side of the EGR control. The ECU grounds it to open the EGR valve.',
 P3M='The ground side of the front oxygen sensor’s heater, switched by the ECU.', P1A='The ECU grounds it to run the radiator fan, at 97 °C coolant or with the A/C on.', P1B='The ECU grounds it to run the second fan.', P1G='The ECU grounds it to switch the compressor on.', CF='Live while the radiator fan runs.', CF2='Live while the second fan runs.', ACC2='Live while the compressor’s magnetic clutch is engaged.',
 P1K='The A/C request. The ECU holds it at battery voltage; it falls when button, thermoswitch and pressure switch are all closed.', ACT='The stretch of the A/C request between the pressure switch and the thermoswitch.', ACS='The stretch of the A/C request between the thermoswitch and the heater panel.', P1P='Grounded with the fan switch on 2 or more. The stock ECU raises the idle a little then.',
 BLW='Ground side of the blower. Switched straight to ground in position 4, for full speed.', BLR='Tap of the blower resistor for speed 3.', BLG='Tap of the blower resistor for speed 2.', BLY='End of the blower resistor for speed 1. The A/C button also gets its ground here.',
 P1L='Grounded by the clutch switch or the neutral switch. It tells the ECU that the engine runs without load.', P3P='Grounded by the switch on the power steering pump while the steering is turned hard. The stock ECU then raises the idle.', BRK='Live while the brake pedal is pressed. Lights the three brake lights and tells the ECU and the cruise unit.', BUP='Live in reverse with the key on. Lights both reversing lights.',
 HRC='The horn button grounds it. It pulls in the horn relay.', HRN='Live while the horn sounds.', TSL='A small signal from the turn switch to the flasher unit: left.', TSR='A small signal from the turn switch to the flasher unit: right.', HZC='The hazard switch grounds it; the flasher unit then blinks both sides.', TL='The flasher unit switches it on and off, about 85 times a minute, for the left turn signals.', TR='The flasher unit switches it on and off for the right turn signals.',
 TNSC='The light switch grounds it at the first click. It pulls in the relay of the parking lights.', TNS='Live with the parking lights on. Feeds tail, parking, marker and licence lamps and all lighting in the dash.', DIM='The ground side of the dash lighting. The dimmer puts more or less resistance in it.', HLC='The light switch grounds it at the second click. It pulls in the headlight relay.',
 HL='Live with the headlight relay closed. The dimmer switch sends it on to the low or the high beams, and the lids go up.', HI='Live with the high beams on or while flashing. Also lights the blue lamp in the cluster.', LO='Live with the low beams on.', FOG='Live with the fog lights on. They work with the low beams only.', RDC='The relay of the lids sends the order to the lid button in the dash.', RUP='The order to raise the lids. A cam switch in each motor cuts it when the lid is up.', RDN='The order to lower the lids.', RLI='Live while a lid is moving. Lights the RETRACT lamp.',
 CHG='From the charge lamp to the alternator. The lamp lights as long as the alternator does not charge.', P1E='The ECU grounds it to light the check-engine lamp.', BWL='Grounded by the parking brake or by a low brake fluid level. Lights the BRAKE lamp.', ABL='The air bag computer lights its lamp through it.', ASL='The ABS computer lights its lamp through it.', WTG='From the temperature gauge to its own sender on the head. More heat, less resistance, more needle.', FLG='From the fuel gauge to the float in the tank.', OIL='From the oil gauge to the switch in the block, which closes with oil pressure.', SBL='The warning unit lights the seat belt lamp for a few seconds.', BCK='Grounded in the buckle while the driver’s belt is open.',
 WPK='From the park switch in the wiper motor. It keeps the wipers running until the blades lie flat.', DEFC='The defroster switch grounds it and pulls in the relay in the trunk.', DEF='Live while the rear window of the hardtop is being heated.', INT='Grounded by either door switch. Lights the interior light and gives the chime its ground.', TRK='Grounded by the switch at the boot lid while the lid is open.', KEYR='Live while the key is in the lock. With a door open the chime sounds.',
 WLO='Live while the wipers run at low speed or in intervals.', WHI='Live while the wipers run at high speed.', WSH='Live while the washer runs.', WLA='Left window motor. Battery voltage here and ground on the green wire opens the window.', WLB='Left window motor. Battery voltage here closes the window.', WRA='Right window motor. Battery voltage here opens the window.', WRB='Right window motor. Battery voltage here closes the window.', CRZ='Live with the cruise main switch on. Feeds the cruise unit.')
RAD = dict(BAT=.0055, W=.0026, BTN=.0021, INJF=.0016, HEAD=.0016, RETR=.0016, CFAN=.0016, ABSF=.0016, ADF=.0014, IG1=.0016, IG2=.0021, ACC=.0014, HTR=.0016, PW=.0016, MR=.0014, G=.0014, FP=.0014, CF=.0016, CF2=.0014, HL=.0014, LO=.0014, HI=.0014, STS=.0014, ST=.0014, DEFOG=.0012, DEF=.0016, HAZ=.0012, STOP=.0012, BLW=.0016, HRN=.0012)
R0 = .00105                                                       # 0.5 to 0.85 mm2 wire with its insulation

# ================================================================ boxes: positions
(BY0, BZ0), (BY1, BZ1) = BULKHEAD; BF = .551      # foot and top of the leaning rear bulkhead; sheet of shelf and rear floor
def by(z): return BY0 + (z - BZ0) * (BY1 - BY0) / (BZ1 - BZ0)
BNR = V((0, -(BZ1 - BZ0), BY1 - BY0)).normalized(); BDN = V((0, BY0 - BY1, BZ0 - BZ1)).normalized()      # out of the bulkhead into the cabin, and down along it
TAIL = 2.930                 # tail panel
BH = BULKHEAD_Y; FWY = FIREWALL_Y; BE = BELL_Y; C1, C4 = CYL_Y[0], CYL_Y[3]; TWX, TWY = TOWER_F[0], TOWER_F[1]   # engine points are written from the bell housing face and the cylinders
MFB = axes((-.564, .244, .702), (0, -1, 0), (0, 0, 1))              # main fuse block: right side of the engine bay behind the spring tower, long side along the car (place from Mazda's photo of the bay from above)
CFB = frame((.5285, .756, .556), (-.18, .80, -.57), (0, 0, 1))       # cabin fuse block: above the driver's left knee, facing down and back
TFB = frame((-.518, 2.520, .735), (0, 0, 1), (0, 1, 0))             # fuse box in the trunk, on the harness beside the battery
BATT = Matrix.Translation((-.520, (BATTERY[0][0] + BATTERY[1][0]) / 2, BATTERY[0][1] + .022))     # battery, long side along the car
ECU = axes(V((-.462, by(.395), .395)) + BNR * .026, (-1, 0, 0), BNR)        # stock ECU: upright behind the passenger seat, header down, components to the front
OURS = axes(V((-.285, by(.395), .395)) + BNR * .026, (-1, 0, 0), BNR)       # our ECU in its case, beside it
def LV(M, *p): return M @ V(p)

# relays: id, circuit ids, place of the base, direction of the top, name, position text, neighbours
REL = [
 ('main', 'mainr', MFB @ Matrix.Translation((-.0355, -.0100, .036)), 'Main relay', 'in the main fuse block at the right rear of the engine bay', 'The key sends current through the coil; the coil pulls the armature down and the contact feeds the ECU, the injectors, the valves and the fuel pump relay. When it fails, the engine cranks and does not start, or dies on the road and starts again when cool.'),
 ('cfan', 'cfanr', MFB @ Matrix.Translation((.0065, -.0100, .036)), 'Radiator fan relay', 'in the main fuse block, beside the main relay', 'The ECU grounds the coil on pin 1A when the coolant reaches 97 °C or the A/C runs. The contact then puts battery voltage on the fan. With welded contacts the fan runs on with the key out and drains the battery.'),
 ('horn', 'hornr', frame((.576, 0.291, .742), (0, 0, 1), (1, 0, 0)), 'Horn relay', 'on the bracket at the left rear of the engine bay', 'The button in the steering wheel grounds the coil, which needs only a fifth of an ampere. The contact carries the current of the horn, so no heavy wire has to run through the steering wheel.'),
 ('head', 'hlr', frame((.576, 0.256, .742), (0, 0, 1), (1, 0, 0)), 'Headlight relay', 'on the bracket at the left rear of the engine bay', 'The second click of the light switch grounds the coil. The contact feeds the dimmer switch, which chooses low or high beam. It works without the key, so the lights can empty the battery.'),
 ('tns', 'tnsr', frame((.576, 0.221, .742), (0, 0, 1), (1, 0, 0)), 'Parking light relay (TNS)', 'on the bracket at the left rear of the engine bay', 'Both clicks of the light switch ground the coil. The contact feeds the parking, tail, marker and licence lamps and the dash lighting. TNS is Mazda’s short name for tail, number plate and side lights.'),
 ('ac', 'acr', frame((-.362, -.325, .660), (0, 0, 1), (1, 0, 0)), 'A/C relay', 'at the right front corner of the engine bay, beside the radiator', 'The ECU grounds the coil on pin 1G when it allows the compressor to run. The contact feeds the magnetic clutch on the compressor. The ECU lets go for a moment at full throttle.'),
 ('cfan2', 'cfan2r', frame((-.362, -.357, .660), (0, 0, 1), (1, 0, 0)), 'Second fan relay', 'at the right front corner of the engine bay, beside the A/C relay', 'The ECU grounds the coil on pin 1B, with the A/C on or at 108 °C coolant. The contact feeds the condenser fan from the AD FAN fuse.'),
 ('pump', 'pumpr', frame((.470, .690, .600), (0, 1, 0), (0, 0, 1)), 'Fuel pump relay', 'behind the dash, above the pedals', 'The ECU grounds the coil on pin 1U for a moment at key-on and then as long as it sees the engine turn. If the engine stops in a crash, the relay opens and the pump stops.'),
 ('defr', 'defr', frame((-.132, 2.916, .614), (0, 0, 1), (0, 1, 0)), 'Rear defroster relay', 'in the middle of the rear of the trunk; only cars with the hardtop wiring', 'The defroster switch grounds the coil. The contact sends the current of the DEFOG fuse through the wires in the hardtop’s glass window.'),
 ('ant', 'ant_r', frame((-.520, 2.502, .614), (0, 0, 1), (0, 1, 0)), 'Antenna relay', 'on the power antenna at the right side of the trunk; an option', 'The radio gives it a signal while it is on. The relay turns the antenna motor one way, and when the signal ends it swaps plus and minus and the mast goes down.'),
]
RPOS = {a: c for a, b, c, d, e, f in REL}

# ================================================================ units: every piece that a harness plugs into
# id: (name, circuit ids, graph node, fallback position, direction the wires leave, connector (style, rows, columns, colour), Mazda's connector code, more)
def U_(name, parts, node, pos, n, conn, code='', **k): return dict(name=name, parts=parts.split(), node=node, pos=V(pos), n=V(n).normalized(), conn=conn, code=code, **k)
SL, WH = 'seal', 'std'
INJ_N = (-.932, 0, -.362) if 1993 < YEAR < 1998 else (-.96, 0, -.28)          # the way the injectors' sockets look
UNITS = {
 # power
 'batt': U_('Battery', '', 'bGt', LV(BATT, .030, -.085, .176), (0, -.6, 1), ('lug', 1, 1, 'steel'), '', nets=('BAT',), own=1),
 'mfb': U_('Main fuse block', 'f_head f_inj f_main f_btn f_abs f_cfan f_adf f_sts f_retr mainr mainrc cfanr cfanrc', 'rFb', LV(MFB, 0, 0, 0), (0, 0, -1), None, 'X-01 to X-03', own=1),
 'cfb': U_('Cabin fuse block', 'f_room f_tail f_stop f_haz f_cig f_wip f_pw f_met f_eng f_htr', 'dFb', LV(CFB, 0, 0, -.036), -(CFB.to_3x3() @ Z), None, 'X-04', own=1),
 'tfb': U_('Trunk fuse box', 'f_defog f_ant', 'bTk', LV(TFB, 0, 0, 0), (0, 0, -1), (WH, 2, 2, 'white_plastic'), 'X-05', own=1, rad=.0013),
 'starter': U_('Starter', 'starter_sw starter solenoid', 'eSt', (-0.163, 0.163, 0.488), (-0.67, -0.33, 0.67), ('lug', 1, 2, 'black_plastic'), 'A-01', gnd='', fix='co_st_sol_cap'),
 'alt': U_('Alternator, control plug', 'alt_l', 'eAl', (-.116, -.035, .4286), (0, 1, 0), (SL, 1, 2, 'grey_plastic'), 'A-03', nets=('INJF',), gnd='', fix='co_alt_terminals', len=.018, fan=.004), 'altb': U_('Alternator, output', 'alternator', 'eAl', (-.192, -.026, .474), (0, 1, 0), ('lug', 1, 1, 'black_plastic'), 'A-04', gnd='', fix='co_alt_terminals'),
 'ign': U_('Ignition switch', 'k_acc k_ig1 k_ig2 k_st', 'dCo', (.343, .853, .6335), (.65, -.75, 0), (WH, 2, 3, 'white_plastic'), 'X-11', fix='ca_ignition_switch', fan=.014),
 'keyin': U_('Key-in switch', 'sw_keyin', 'dCo', (.3195, .8890, .682), (-.15, -.95, -.20), (WH, 1, 2, 'white_plastic'), 'T-05', fix='ca_key_switch', fan=.012),
 'interlock': U_('Starter interlock switch', 'interlock', 'dLm', (.557, .4365, .556), (0, 1, 0), (WH, 1, 2, 'white_plastic'), 'A-05', alt=('dLm', 'dFb'), fix='br_switch_interlock'),
 # engine
 'ecu': U_('ECU', 'ecu in_1c d_1u d_4u d_4v d_4w d_4x d_4q d_4t d_4p d_4o d_4j d_3m pu_1l pu_3p d_1a d_1b pu_1p pu_1k d_1g in_1h in_1q d_1e ecumem in_1j', 'f2E', LV(ECU, 0, .100, .012), BDN, None, 'B1-01', own=1),
 'pumpr': U_('Fuel pump relay', 'pumpr pumprc', 'dLm', (0, 0, 0), (0, 1, 0), ('relay', 2, 3, 'wire_Y'), 'B2-01', rel='pump'),
 'maf': U_('Airflow meter', 'maf', 'lRe', (.261, -.098, .731), (-1, 0, 0), (SL, 1, 5, 'black_plastic'), 'B1-17', fix='in_maf_cover', alt=('rRad2',)),
 'cas': U_('Cam angle sensor', 'cas', 'wCa', (0.071, 0.345, 0.724), (0, 0.45, 0.89), (SL, 1, 4, 'black_plastic'), 'B1-16', fix='hd_cas'),
 'crank': U_('Crank pulley sensor', '', 'rRad2', (.112, -.159, .428), (0, 0, 1), (SL, 1, 2, 'grey_plastic'), 'B1-25', gnd='', fix='bk_crank_sensor'),
 'inj1': U_('Injector 1', 'inj1', 'i1', (-.129, CYL_Y[0], .653), INJ_N, ('inj', 1, 2, 'grey_plastic'), 'B1-12', fix='in_inj_1'), 'inj2': U_('Injector 2', 'inj2', 'i2', (-.129, CYL_Y[1], .653), INJ_N, ('inj', 1, 2, 'grey_plastic'), 'B1-13', fix='in_inj_2'),
 'inj3': U_('Injector 3', 'inj3', 'i3', (-.129, CYL_Y[2], .653), INJ_N, ('inj', 1, 2, 'grey_plastic'), 'B1-14', fix='in_inj_3'), 'inj4': U_('Injector 4', 'inj4', 'i4', (-.129, CYL_Y[3], .653), INJ_N, ('inj', 1, 2, 'grey_plastic'), 'B1-15', fix='in_inj_4'),
 'iac': U_('Idle valve', 'iac', 'i1', (-.282, -.173, .580), (0, -.45, -.89), (SL, 1, 2, 'black_plastic'), 'B1-10', fix='in_bac_case'), 'tps': U_('Throttle sensor', '', 'i1', (-.171, -.158, .643), (.71, 0, -.71), (SL, 1, 4, 'black_plastic'), 'B1-20', fix='in_tps'),
 'purge': U_('Purge valve', 'purge', 'rTw', (-.466, -.047, .708), (.92, -.40, 0), (WH, 1, 2, 'black_plastic'), 'B1-09', fix='in_purge'), 'egrv': U_('EGR vacuum valve', 'egrv', 'rTw', (-.511, .005, .708), (1, 0, 0), (WH, 1, 2, 'black_plastic'), 'B1-07', fix='in_egr_sol_vac'), 'egrt': U_('EGR vent valve', 'egrt', 'rTw', (-.511, -.021, .711), (.67, .67, -.33), (WH, 1, 2, 'black_plastic'), 'B1-08', fix='in_egr_sol_vent'),
 'prc': U_('Fuel pressure solenoid', 'prc', 'i1', (-.186, -.034, .739), (-.87, 0, .50), (WH, 1, 2, 'black_plastic'), 'B1-11', fix='in_prc'),
 'boost': U_('EGR boost sensor', '', 'rTw', (-.530, .046, .718), (.67, -.67, -.33), (SL, 1, 4, 'black_plastic'), 'B1-24', fix='in_boost_sensor'), 'egrpos': U_('EGR valve position sensor', '', 'wIn', (-.237, .2432, .7426), (0, .89, .45), (SL, 1, 3, 'black_plastic'), 'B1-19', fan=.004, fix='in_egr_sensor'),
 'ect': U_('Coolant temperature sensor', '', 'wCo', (-.030, BE + .03, .600), (0, 1, .4), (SL, 1, 2, 'grey_plastic'), 'B1-18', match=r'^hd_(ect|coolant_sensor|temp_sensor|coolant_temp)'),
 'coil14': U_('Ignition coil, cylinders 1 and 4', 'coil14', 'wCo', (-.081, .362, .714), (0, 0, 1), (SL, 1, 3, 'grey_plastic'), 'B1-03', fix='in_coil_14'), 'coil23': U_('Ignition coil, cylinders 2 and 3', 'coil23', 'wCo', (-.023, .362, .714), (0, 0, 1), (SL, 1, 3, 'grey_plastic'), 'B1-04', fix='in_coil_23'),
 'o2f': U_('Front oxygen sensor', 'o2f', 'wCa', (.218, .3192, .5087), (0, -.4, .9), (SL, 2, 2, 'black_plastic'), 'B1-06', fix='ex_o2f_lead'), 'o2r': U_('Rear oxygen sensor', 'o2r', 'eTn', (.0811, 1.3006, .372), (-.3, -.95, 0), (SL, 2, 2, 'black_plastic'), 'B1-23', fix='ex_o2r_lead'),
 'sw_clutch': U_('Clutch switch', 'sw_clutch', 'dLm', (0.545, 0.605, 0.662), (0, 1, 0), (WH, 1, 2, 'white_plastic'), 'B1-21', fix='br_switch_clutch'), 'sw_neutral': U_('Neutral switch', 'sw_neutral', 'eGb', (-.085, .900, .431), (0, 1, 0), ('push', 1, 2, 'black_plastic'), 'B1-22', fix='gb_switch_neutral'),
 'sw_ps': U_('Power steering pressure switch', 'sw_ps', 'rRad2', (.190, C1 - .04, .480), (0, -.5, 1), (SL, 1, 1, 'black_plastic'), 'B1-05', gnd=''), 'pump': U_('Fuel pump and level sender', 'pump fuels', 'xPu', (.129, 2.0473, .6251), (0, -.4, 1), (WH, 2, 2, 'white_plastic'), 'B2-02', fix='ex_pump_plate', fan=.010),
 # cooling, A/C
 'fan1': U_('Radiator fan', 'fan1', 'lHl', (.2515, -.3571, .6372), (0, -.148, .989), (SL, 1, 2, 'black_plastic'), '', alt=('lHl', 'rRad2'), fix='co_fan_motor_l'), 'fan2': U_('Second fan', 'fan2', 'rAc', (-.200, -.330, .520), (-.6, .4, .5), (SL, 1, 2, 'grey_plastic'), 'G-08', alt=('rAc', 'rRad')),
 'cfan2r': U_('Second fan relay', 'cfan2r cfan2rc', 'rAc', (0, 0, 0), (0, 0, 1), ('relay', 2, 3, 'black_plastic'), 'G-11', rel='cfan2', alt=('rMi', 'rHl', 'rRad')), 'acr': U_('A/C relay', 'acr acrc', 'rAc', (0, 0, 0), (0, 0, 1), ('relay', 2, 2, 'black_plastic'), 'G-10', rel='ac', alt=('rMi', 'rHl', 'rRad')),
 'blower': U_('Blower motor', 'blower', 'dR', (-.531, .5535, .4515), (0, 0, -1), (WH, 1, 2, 'white_plastic'), 'G-03', fix='co_blower_motor'), 'blres': U_('Blower resistor', 'br1 br2 br3', 'dR', (-.451, .496, .497), (0, .71, -.71), (WH, 2, 2, 'white_plastic'), 'G-07', fix='co_blower_resistor'),
 'hvac': U_('Heater panel', 'bl1 bl2 bl3 bl4 sw_1p ac_d acsw l_ac', 'cTop', (0.065, 0.8798, 0.6548), (0, -0.935, -0.35), (WH, 2, 6, 'white_plastic'), 'G-06, I1-02', nets=('TNS', 'DIM'), fix='ca_fan_switch'),
 'acps': U_('Refrigerant pressure switch', 'acps', 'rAc', (-0.373, -0.358, 0.586), (0, 1, 0), (SL, 1, 2, 'black_plastic'), 'G-09', alt=('rAc', 'rRad', 'rHl'), fix='co_ac_switch'), 'acth': U_('Thermoswitch', 'acth', 'nIr', (-.280, .740, .530), (0, .7, .6), (WH, 1, 2, 'white_plastic'), 'G-04, G-05', alt=('nIr', 'dR')), 'clutch': U_('A/C compressor clutch', 'clutch', 'lHl', (.200, C1 - .06, .300), (.3, -.4, .9), (SL, 1, 1, 'black_plastic'), 'G-02', gnd='', alt=('lHl', 'rRad2')),
 # lights
 'hlr': U_('Headlight relay', 'hlr hlrc', 'lRl', (0, 0, 0), (0, 0, 1), ('relay', 2, 2, 'black_plastic'), 'E-03', rel='head'), 'tnsr': U_('Parking light relay', 'tnsr tnsrc', 'lRl', (0, 0, 0), (0, 0, 1), ('relay', 2, 2, 'black_plastic'), 'E-08', rel='tns'), 'hornr': U_('Horn relay', 'hornr hornrc', 'lRl', (0, 0, 0), (0, 0, 1), ('relay', 2, 2, 'black_plastic'), 'F-02', rel='horn'),
 'combo': U_('Light, turn and wiper switches', 'sw_hl sw_lo sw_hi sw_pass sw_tns sw_tl sw_tr wp_lo wp_hi wp_int sw_wsh', 'dCo', (.369, .957, .691), (.41, -.82, -.41), (WH, 3, 7, 'white_plastic'), 'D-03', fix='ca_switch_light'),
 'head_l': U_('Left headlight', 'h_ll h_hl', 'lHl', (.500, -.342, .697), (0, 1, 0), (WH, 2, 3, 'black_plastic'), 'E-01', ride='lids', fix='li_hl_terminals_l', pivot=(.448, -.330, .717), fan=.008), 'head_r': U_('Right headlight', 'h_lr h_hr', 'rHl', (-.500, -.342, .697), (0, 1, 0), (WH, 2, 3, 'black_plastic'), 'E-02', ride='lids', fix='li_hl_terminals_r', pivot=(-.448, -.330, .717), fan=.008),
 'ret_l': U_('Left headlight motor', 'cu_l cd_l rc_l ret_l lid_l rd_l', 'lHl', (.447, -.244, .6665), (0, -.148, .989), (WH, 2, 3, 'black_plastic'), 'E-04', fix='li_hl_motor_plug_l', fan=.012), 'ret_r': U_('Right headlight motor', 'cu_r cd_r rc_r ret_r lid_r rd_r', 'rHl', (-.447, -.244, .6665), (0, -.148, .989), (WH, 2, 3, 'black_plastic'), 'E-05', alt=('rHl', 'rRad'), fix='li_hl_motor_plug_r', fan=.012),
 'fogsw': U_('Fog light switch', 'sw_fog', 'nIl', (0.455, 0.838, 0.601), (0, -0.97, 0.25), (WH, 1, 3, 'white_plastic'), 'E-10', own=1), 'fog_l': U_('Left fog light', 'fogl', 'lNo', (.420, -.640, .330), (0, 1, .3), (WH, 1, 2, 'black_plastic'), ''), 'fog_r': U_('Right fog light', 'fogr', 'rNo', (-.420, -.640, .330), (0, 1, .3), (WH, 1, 2, 'black_plastic'), ''),
 'rhr': U_('Lid relay', 'rhr_c rhr_dn rhr_up', 'dLm', (0.450, 0.650, 0.618), (0, 0, 1), (WH, 2, 4, 'white_plastic'), 'E-06', own=1), 'lidsw': U_('Lid and hazard buttons', 'sw_rdn sw_rup sw_haz', 'cTop', (0, .852, .733), (0, -.935, -.35), (WH, 2, 4, 'white_plastic'), 'E-07', nets=('TNS', 'DIM'), fix='ca_switch_pair', fan=.003),
 'front_l': U_('Left front turn and parking lamp', 'pk_l t_fl', 'lNo', (0.505, -0.601, 0.506), (0, 0.71, -0.71), (SL, 1, 3, 'black_plastic'), 'E-12', fix='li_turn_socket_l'), 'front_r': U_('Right front turn and parking lamp', 'pk_r t_fr', 'rNo', (-0.505, -0.601, 0.506), (0, 0.71, -0.71), (SL, 1, 3, 'black_plastic'), 'E-13', fix='li_turn_socket_r'),
 'fm_l': U_('Left front marker', 'fm_l', 'lHl', (.700, -.500, .443), (-1, .2, .1), (SL, 1, 2, 'black_plastic'), 'E-14'), 'fm_r': U_('Right front marker', 'fm_r', 'rHl', (-.700, -.500, .443), (1, .2, .1), (SL, 1, 2, 'black_plastic'), 'E-15'),
 'tail_l': U_('Left rear lamp', 'tl_l t_rl b_l r_l', 'xTl', (0.5045, 2.826, 0.6495), (-0.38, -0.92, -0.13), (WH, 1, 5, 'white_plastic'), 'E-19', fix='li_rear_carrier_l', fan=.001), 'tail_r': U_('Right rear lamp', 'tl_r t_rr b_r r_r', 'xTr', (-0.5045, 2.826, 0.6495), (0.38, -0.92, -0.13), (WH, 1, 5, 'white_plastic'), 'E-20', fix='li_rear_carrier_r', fan=.001),
 'rm_l': U_('Left rear marker', 'rm_l', 'xTl', (.6872, 2.7188, .4521), (-1, 0, .2), (WH, 1, 2, 'white_plastic'), 'E-16', fix='li_mark_rear_socket_l'), 'rm_r': U_('Right rear marker', 'rm_r', 'xTr', (-.6872, 2.7188, .4521), (1, 0, .2), (WH, 1, 2, 'white_plastic'), 'E-17', fix='li_mark_rear_socket_r'),
 'lp_l': U_('Left licence plate lamp', 'lp_l', 'xTc', (.2300, 2.9996, .6633), (.928, -.372, .016), (WH, 1, 2, 'white_plastic'), 'E-18', fix='li_plate_socket_l'), 'lp_r': U_('Right licence plate lamp', 'lp_r', 'xTc', (-.2300, 2.9996, .6633), (-.928, -.372, .016), (WH, 1, 2, 'white_plastic'), 'E-18', fix='li_plate_socket_r'),
 'dimmer': U_('Dash light dimmer', 'dimmer ill', 'nIl', (.500, .880, .600), (0, -1, 0), (WH, 2, 3, 'wire_L'), 'I-01', match=r'^ca_switch_dimmer$'),
 'flasher': U_('Flasher unit', 'fls_il fls_ir fls_h fls_l fls_r', 'dLm', (.500, .690, .625), (0, 0, 1), (WH, 2, 4, 'black_plastic'), 'F-01', own=1),
 'sw_brk': U_('Brake light switch', 'sw_brk', 'dLm', (0.41, 0.612, 0.6645), (0, 1, 0), (WH, 2, 1, 'white_plastic'), 'F-03', fix='br_switch_stop'), 'hbl': U_('High brake light', 'b_h', 'xHb', (.000, 2.940, .775), (0, -1, -.2), (SL, 1, 2, 'black_plastic'), 'F-06', ride='trunk'),
 'sw_bup': U_('Reversing light switch', 'sw_bup', 'eGb', (.1043, .880, .428), (0, 1, 0), ('push', 1, 2, 'black_plastic'), 'F-04', fix='gb_switch_reverse'), 'clock': U_('Clock spring: horn and driver’s air bag', 'sw_horn', 'dCo', (.350, .970, .6815), (0, -.97, -.22), (WH, 1, 4, 'wire_Y'), 'S-04', fix='ca_clock_spring'), 'horn': U_('Horn', 'horn', 'hHo', (-0.187, -0.508, 0.509), (0.89, 0, 0.45), ('push', 1, 1, 'black_plastic'), 'F-05', gnd='', fix='li_horn_terminals'),
 # cluster and senders
 'cluster': U_('Instrument cluster, left', 'l_chg l_hi l_ret l_tl l_tr gauges l_mil l_brk', 'nCl', (.424, .7545, .797), (0, -.94, -.34), (WH, 2, 8, 'white_plastic'), 'C-01 or C-02', nets=('TNS', 'DIM'), fix='ca_cluster_circuit', fan=.012, axis=(.84, .185, -.51)),
 'cluster2': U_('Instrument cluster, right', 'bulbchk l_bag l_abs g_tmp g_fl g_oil l_belt', 'nCl', (.276, .7545, .797), (0, -.94, -.34), (WH, 2, 8, 'white_plastic'), 'C-01 or C-02', fix='ca_cluster_circuit', fan=.012, axis=(.84, -.185, .51)),
 'sw_bf': U_('Brake fluid level switch', 'sw_bf', 'lRl', (0.475, 0.239, 0.698), (0.89, 0, -0.45), (WH, 1, 2, 'black_plastic'), 'C-06', fix='br_mc_levelsensor'), 'sw_pb': U_('Parking brake switch', 'sw_pb', 'cPb', (0.121, 1.195, 0.424), (0.58, -0.58, 0.58) if YEAR > 1997 else (.82, -.10, -.56), ('push', 1, 1, 'white_plastic'), 'C-07', gnd='', alt=('cPb', 'cCo'), fix='br_switch_parking', fan=.003),
 'temps': U_('Temperature gauge sender', 'temps', 'i4', (-.060, BE + .01, .640), (-1, .5, .4), ('push', 1, 1, 'black_plastic'), 'C-03', gnd=''), 'sw_oil': U_('Oil pressure switch', 'sw_oil', 'eAl', (-.130, CYL_Y[2], .330), (-1, 0, .3), ('push', 1, 1, 'black_plastic'), 'C-04', gnd=''),
 'warn': U_('Warning unit', 'belt_t chime ch_d ch_b', 'dLm', (.545, .690, .625), (0, 0, 1), (WH, 2, 5, 'white_plastic'), 'T-01', own=1),
 # wipers, windows, mirrors
 'wiper': U_('Wiper motor', 'wm_lo wm_hi wp_cam', 'wWi', (-.401, .322, .781), (1, 0, 0), (WH, 2, 2, 'white_plastic'), 'D-02', fix='li_wm_cam_switch'), 'washer': U_('Washer pump', 'washer', 'lNo', (.590, -.430, .400), (-.6, 0, 1), (SL, 1, 2, 'black_plastic'), 'D-01', match=r'^li_wash_pump$'), 'washlev': U_('Washer level switch', '', 'lNo', (.590, -.480, .430), (-.6, 0, 1), (SL, 1, 2, 'black_plastic'), 'C-05', match=r'^li_wash_tank$'),
 'winsw': U_('Window switches', 'wlo wlog wlc wlcg wro wrog wrc wrcg', 'cPb', (-.0125, 1.3925, .4815), (0, .97, -.25), (WH, 2, 4, 'white_plastic'), 'K-01', fix='tr_window_switch', fan=.016), 'win_l': U_('Left window motor', 'wlm', 'dl2', (.768, .994, .711), (0, .32, .95), (WH, 1, 2, 'white_plastic'), 'K-02', ride='door_l', fix='gl_window_motor_l'), 'win_r': U_('Right window motor', 'wrm', 'dr2', (-.768, .994, .711), (0, .32, .95), (WH, 1, 2, 'white_plastic'), 'K-03', ride='door_r', fix='gl_window_motor_r'),
 'mirsw': U_('Mirror switch', '', 'nIl', (.440, .880, .600), (0, -1, 0), (WH, 2, 5, 'white_plastic'), 'L-01', nets=('CIG', 'G'), match=r'^ca_switch_mirror$'), 'mirl': U_('Left mirror motor', 'mirror', 'dl2', (.718, 1.108, .698), (0, 0, -1), (WH, 1, 3, 'white_plastic'), '', ride='door_l', nonet=1, fan=.010, fix='gl_mirror_actuator_l'), 'mirr': U_('Right mirror motor', '', 'dr2', (-.718, 1.108, .698), (0, 0, -1), (WH, 1, 3, 'white_plastic'), '', ride='door_r', fan=.010, fix='gl_mirror_actuator_r'),
 'spkl': U_('Left door speaker', '', 'dl1', (.7209, .770, .4075), (0, 0, -1), (WH, 1, 2, 'white_plastic'), 'J-05', ride='door_l', fix='tr_door_speaker_l'), 'spkr': U_('Right door speaker', '', 'dr1', (-.7209, .770, .4075), (0, 0, -1), (WH, 1, 2, 'white_plastic'), 'J-05', ride='door_r', fix='tr_door_speaker_r'),
 # cabin
 'radio': U_('Radio', 'radio mem', 'cBot', (-.041, .837, .4995), (0, -.935, -.35), (WH, 2, 8, 'white_plastic'), 'J-01, J-02', nets=('TNS', 'DIM'), fix='ca_radio'), 'lighter': U_('Cigarette lighter', 'lighter', 'cBot', (.060, .900, .440), (0, -1, 0), (WH, 1, 2, 'white_plastic'), 'I-08', match=r'^ca_lighter_socket$'),
 'dome': U_('Interior light', 'dome', 'oDm', (.062, 1.100, 1.1520), (0, 0, 1), (WH, 1, 2, 'white_plastic'), 'I-09', fix='el_dome', fan=.006), 'door_l': U_('Left door switch', 'sw_door', 'xSi', (.690, DOOR_Y[1] + .022, .500), (-.8, .6, 0), ('push', 1, 1, 'white_plastic'), 'T-02', gnd='', fix='el_door_switch_l', alt=('xSi', 'xB')), 'door_r': U_('Right door switch', '', 'xR', (-.690, DOOR_Y[1] + .022, .500), (.8, .6, 0), ('push', 1, 1, 'white_plastic'), 'T-03', nets=('INT',), gnd='', match=r'(door_switch|courtesy).*_r$', fix='el_door_switch_r'),
 'sw_belt': U_('Seat belt buckle switch', 'sw_belt', 'xBe', (0.186, 1.61, 0.291), (0.89, 0.45, 0), (WH, 2, 1, 'white_plastic'), 'T-04', fix='tr_buckle_switch_l'), 'trunkl': U_('Trunk light', 'trunkl', 'xTc', (-0.1, 2.485, 0.809), (0, 0.71, 0.71), (WH, 1, 2, 'white_plastic'), 'I-10', fix='li_boot_base', under=(-.440, 2.430, .800), alt=('bTk',)), 'sw_trk': U_('Trunk light switch', 'sw_trk', 'xTc', (-.250, TAIL - .010, .680), (0, -1, .2), (WH, 1, 2, 'white_plastic'), 'I-11'),
 'antenna': U_('Power antenna', 'ant_r antm', 'bTk', (-0.607, 2.438, 0.638), (0, 1, 0), (WH, 2, 2, 'white_plastic'), 'J-03', fix='li_ant_plug'), 'defr': U_('Defroster relay', 'defr defrc', 'xTc', (0, 0, 0), (0, -1, 0), ('relay', 2, 2, 'black_plastic'), 'I-05', rel='defr'), 'sw_def': U_('Defroster switch', 'sw_def', 'nIl', (0.47, 0.843, 0.643), (0, -0.89, 0.45), (WH, 2, 2, 'black_plastic'), 'I2-07', fix='ca_switch_defrost'), 'defh': U_('Hardtop window heater plug', 'defh', 'xTl0', (.508, 1.842, .690), (0, 0, -1), (WH, 2, 2, 'black_plastic'), 'I-06', alt=('xTl0', 'xB')),
 # safety
 'absu': U_('ABS computer', 'absu absl', 'f2E', (-.3375, 1.683, .276), (-1, 0, 0), (SL, 2, 13, 'black_plastic'), 'O-01', fix='br_abs_ecu', axis=(0, .43, .90)), 'abshu': U_('ABS hydraulic unit', 'abs_v valves abs_p absp', 'rTw', (-.368, .207, .634), (1, 0, 0), (WH, 2, 7, 'black_plastic'), 'O-02, O-03', fix='br_abs_cover'),
 'abssfl': U_('Left front wheel speed sensor', '', 'lDl', (.5782, .0404, .5415), (.03, .69, .72), (SL, 1, 2, 'grey_plastic'), 'O-04', gnd='', fix='br_abssensor_fl'), 'abssfr': U_('Right front wheel speed sensor', '', 'rLo', (-.5782, .0404, .5415), (-.03, .69, .72), (SL, 1, 2, 'grey_plastic'), 'O-05', gnd='', fix='br_abssensor_fr'), 'abssrl': U_('Left rear wheel speed sensor', '', 'xTl0', (.4686, 2.1155, .4931), (-.72, -.47, .51), (SL, 1, 2, 'black_plastic'), 'O-06', gnd='', fix='br_abssensor_rl'), 'abssrr': U_('Right rear wheel speed sensor', '', 'xTr0', (-.4686, 2.1155, .4931), (.72, -.47, .51), (SL, 1, 2, 'black_plastic'), 'O-07', gnd='', fix='br_abssensor_rr'),
 'bagu': U_('Air bag computer', 'bag bag2 bagl', 'dC', (0, .746, .586), (0, 0, 1), (WH, 2, 14, 'wire_Y'), 'S-01', own=1), 'bagp': U_('Passenger’s air bag', '', 'dRr', (-.4755, .770, .669), (-.85, 0, -.5), (WH, 1, 2, 'wire_O'), 'S-03', gnd='', fix='ca_airbag_pass_inflator'),
 'crzsw': U_('Cruise main switch', 'sw_crz l_crz', 'nIl', (.590, .880, .600), (0, -1, 0), (WH, 2, 4, 'white_plastic'), 'Q-02', match=r'^ca_switch_cruise$'), 'cruise': U_('Cruise control unit', 'cruise crz_b', 'dFb', (.494, .736, .676), (-1, 0, 0), (WH, 2, 9, 'white_plastic'), 'Q-01', own=1, nets=('BRK', 'P1L'), alt=('dLm', 'dFb', 'dCo0')), 'crzact': U_('Cruise actuator', '', 'lMi', (.517, -.191, .676), (.14, .68, .72), (SL, 2, 2, 'black_plastic'), 'Q-05', own=1, gnd=''),
 'dlc': U_('Diagnosis box', '', 'lDl', (0.52, 0.184, 0.73), (0, 1, 0), (WH, 2, 9, 'black_plastic'), 'U-01', own=1, nets=('G', 'INJF')), 'dlc2': U_('OBD-II plug', '', 'cBot', (0.228, 0.84, 0.44), (0, -1, 0), (WH, 2, 8, 'black_plastic'), 'U-02', own=1, nets=('G', 'STOP')),
}
GND = {   # ground points: position, direction out of the metal, node, Mazda's place
 1: ((.617, FWY - .030, .690), (-1, 0, 0), 'lGl', 'at the left rear corner of the engine bay'), 2: ((.480, FWY + .022, .640), (0, 1, 0), 'dLm', 'behind the left side of the dash'), 3: ((-.374, -.402, .656), (0, .3, 1), 'rRad', 'on the radiator support, at the front of the engine bay'),
 4: ((-.500, FWY + .022, .660), (0, 1, 0), 'dRr', 'behind the right end of the dash, upper'), 5: ((-.634, .690, .672), (1, 0, 0), 'dRr', 'on the right side wall behind the dash'), 6: ((-.200, C4 + .045, .620), (-1, 0, .3), 'i4', 'on the intake manifold, at the rear'),
 7: ((-.616, .800, .665), (1, 0, 0), 'nIr', 'at the right end of the dash frame'), 8: ((.616, .790, .600), (-1, 0, 0), 'nIl', 'at the left end of the dash frame'), 9: ((.060, TAIL - .006, .640), (0, -1, 0), 'xTc', 'in the middle of the trunk’s rear wall'),
 10: ((.600, 2.180, .720), (-1, 0, .2), 'xTl0', 'above the left rear wheel arch'), 11: ((-.605, by(.45) - .05, .450), (1, 0, 0), 'xR', 'in front of the right rear wheel arch, behind the passenger seat')}

# ================================================================ harness sections and trunk runs
SEC = {   # name, code, group, direction it comes off, step, covering
 'fl': ('Front harness, left side of the engine bay', 'F', 'Wiring: engine bay', (0, 0, 1), 5, 'tube'), 'fr': ('Front harness, right side of the engine bay', 'F', 'Wiring: engine bay', (0, 0, 1), 5, 'tube'), 'fw': ('Front harness, along the firewall', 'F', 'Wiring: engine bay', (0, 0, 1), 5, 'tape'),
 'inj': ('Injection harness', 'INJ', 'Wiring: engine', (0, 0, 1), 4, 'tube'), 'eng': ('Engine harness', 'E', 'Wiring: engine', (-.7, 0, .7), 5, 'tube'), 'bat': ('Battery and gearbox harness', 'E', 'Wiring: battery cable', (0, 0, -1), 5, 'tube'),
 'dash': ('Front harness, behind the dash', 'F', 'Wiring: dash', (0, 1, .3), 8, 'wrap'), 'ins': ('Instrument panel harness', 'I', 'Wiring: dash', (0, .6, .8), 7, 'wrap'), 'con': ('Instrument panel harness, console branch', 'I', 'Wiring: dash', (0, 0, 1), 6, 'wrap'),
 'f2': ('Front harness no. 2, to the ECU', 'F2', 'Wiring: floor and rear', (0, 0, 1), 7, 'wrap'), 'rear': ('Rear harness, cabin', 'R', 'Wiring: floor and rear', (0, 0, 1), 7, 'tape'), 'trunk': ('Rear harness, trunk', 'R', 'Wiring: floor and rear', (0, 0, 1), 6, 'tape'),
 'lid': ('High brake light wires on the boot lid', 'R', 'Wiring: floor and rear', (0, 0, 1), 3, 'tape'), 'dl': ('Left door harness', 'DR1', 'Wiring: doors', (-1, 0, 0), 5, 'tape'), 'dr': ('Right door harness', 'DR2', 'Wiring: doors', (1, 0, 0), 5, 'tape'), 'roof': ('Interior light harness', 'IN', 'Wiring: dash', (0, 0, 1), 6, 'tape')}
DG = DOOR_Y[0]       # front door seam
# run: section, clip direction, points (node name or None, x, y, z)
RUNS = [
 ('fl', (1, 0, 0), [('gL', .587, FWY, .700), ('lGl', .610, FWY - .030, .722), ('lRl', .626, FWY - .085, .750), ('lRe', .628, FWY - .130, .755), ('lDl', .626, .190, .750), (0, .622, .060, .736), (0, .622, -.080, .733), (0, .612, -.165, .708), ('lMi', .575, -.225, .605), (0, .540, -.275, .545), ('lHl', .505, -.335, .522), (0, .495, -.440, .505), ('lNo', .470, -.560, .470)]),
 ('fl', (0, 1, 0), [('lNo', .470, -.560, .470), (0, .300, -.600, .460), (0, .100, -.605, .455), ('hHo', -.060, -.595, .455)]),
 ('fr', (-1, 0, 0), [('gR', -.560, FWY, .690), (0, -.590, FWY - .033, .702), ('rLo', -.612, .310, .738), (0, -.627, .227, .754), ('rTw', -.622, .120, .738), ('rAc', -.620, .010, .735), (0, -.622, -.080, .733), (0, -.620, -.160, .716), (0, -.612, -.225, .685), ('rMi', -.580, -.282, .575), (0, -.510, -.350, .518), ('rHl', -.500, -.430, .508), ('rNo', -.470, -.560, .470)]),
 ('fr', (0, 0, -1), [('rMi', -.580, -.282, .575), (0, -.480, -.290, .545), (0, -.420, -.289, .583), (0, -.350, -.300, .625), ('rRad', -.314, -.338, .664), (0, -.275, -.373, .683), (0, -.050, -.374, .684), ('rRad2', .080, -.366, .682)]),
 ('fr', (0, 0, -1), [('gR', -.560, FWY, .690), (0, -.562, FWY - .040, .665), ('rFb', -.535, .300, .640)]),
 ('fw', (0, 1, 0), [('gR', -.560, FWY, .690), (0, -.500, FWY - .024, .702), ('wWi', -.400, FWY - .028, .700), ('wIn', -.225, FWY - .028, .698), ('wCo', -.070, FWY - .027, .696), ('wCa', .060, FWY - .027, .698)]),
 ('inj', (0, 0, -1), [('wIn', -.225, FWY - .028, .698), (0, -.195, BE + .03, .738), *[('i%d' % (4 - k), -.150, CYL_Y[3 - k] + .025, .735) for k in range(4)]]),
 ('eng', (-1, 0, 0), [('rFb', -.535, .300, .640), (0, -.500, .335, .620), (0, -.410, .345, .612), (0, -.345, .346, .604), (0, -.288, BE + .018, .525), ('eJ', -.265, BE - .01, .430), (0, -.255, CYL_Y[3], .410), ('eAl', -.250, CYL_Y[2] + .05, .410)]),
 ('eng', (-1, 0, 0), [('eJ', -.265, BE - .01, .430), ('eSt', -.240, BE + .03, .405), (0, -.172, BE + .11, .400), ('eBh', -.135, BE + .22, .425)]),
 ('bat', (-1, 0, 0), [('eBh', -.135, BE + .22, .425), (0, -.125, .640, .438), ('eGb', -.120, GBOX_Y[1] - .22, .440), (0, -.120, GBOX_Y[1], .440), ('eTn', -.120, GBOX_Y[1] + .12, .438), (0, -.120, 1.450, .435), (0, -.125, 1.640, .425), (0, -.200, 1.740, .400), (0, -.335, 1.790, .410), (0, -.352, 1.900, .432), (0, -.352, 2.080, .440), (0, -.350, 2.230, .446), (0, -.330, 2.320, .470), ('bGt', -.300, 2.350, BF + .005)]),
 ('trunk', (-1, 0, 0), [('bGt', -.300, 2.350, BF + .005), (0, -.340, 2.362, .600), (0, -.440, 2.385, .655), ('bTk', -.505, 2.420, .680)]),
 ('trunk', (0, -1, 0), [('bTk', -.505, 2.420, .680), (0, -.530, 2.330, .760), ('xTr0', -.560, 2.125, .770), (0, -.560, 2.000, .740), (0, -.500, BY1 + .070, .640), ('xRq', -.420, BY1 + .020, .575)]),
 ('dash', (0, -1, 0), [('gR', -.560, FWY, .690), (0, -.545, .424, .697), (0, -.460, .427, .702), (0, -.437, .490, .706), (0, -.430, .610, .706), ('dR', -.380, .673, .700), (0, -.250, .680, .694), (0, -.175, .700, .655), (0, -.120, .727, .636), (0, -.040, .728, .631), ('dC', .045, .728, .631), (0, .130, .726, .636), (0, .190, .700, .656), ('dCo0', .255, .662, .692), (0, .340, .650, .706), ('dLm', .450, .654, .704), ('dFb', .555, .690, .678), (0, .608, .510, .700), ('gL', .587, FWY, .700)]),
 ('dash', (0, -1, 0), [('dR', -.380, .673, .700), (0, -.470, .668, .702), ('dRr', -.555, .690, .700)]),
 ('dash', (1, 0, 0), [('dFb', .555, .690, .675), (0, .612, .700, .640), (0, .624, .670, .540), ('kL', .624, .655, .460)]),
 ('dash', (-1, 0, 0), [('dRr', -.555, .690, .700), (0, -.528, .676, .678), (0, -.534, .668, .661), ('x16', -.567, .668, .660), (0, -.602, .668, .661), (0, -.623, .668, .645), (0, -.624, .664, .560), ('kR', -.624, .655, .460)]),
 ('dash', (0, -1, 0), [('dCo0', .255, .656, .703), (0, .208, .700, .645), (0, .212, .745, .592), ('dCo', .262, .775, .578)]),
 ('ins', (0, -1, 0), [('dCo', .262, .775, .578), (0, .340, .772, .572), ('x20', .405, .775, .640), (0, .415, .738, .690), ('nCl', .400, .724, .748)]),
 ('ins', (0, -1, 0), [('nCl', .400, .724, .748), (0, .500, .729, .742), (0, .553, .776, .712), ('nIl', .566, .822, .635)]),
 ('ins', (0, -1, 0), [('nCl', .400, .724, .748), (0, .250, .720, .746), ('nC', .128, .689, .734), (0, -.100, .686, .735), (0, -.230, .668, .741), (0, -.460, .667, .740), ('nIr', -.545, .690, .737), (0, -.572, .700, .690), ('x23', -.560, .657, .645), ('dRr', -.555, .690, .700)]),
 ('con', (0, -1, 0), [('nC', .128, .689, .734), ('cTop', .131, .692, .665), (0, .118, .728, .608), ('cBot', .096, .751, .556), (0, .078, .780, .524), (0, .050, .815, .504), (0, .040, .860, .4960), (0, .022, .930, .4930), (0, -.025, .985, .4910), (0, -.070, 1.035, .4885), (0, -.084, 1.085, .4875), (0, -.085, 1.160, .4870), ('cCo', -.080, 1.225, .4850), (0, -.074, 1.330, .4845), ('cPb', -.070, 1.380, .4850)]),
 ('f2', (0, 0, -1), [('kR', -.624, .655, .460), (0, -.622, .630, .400), (0, -.621, .615, .340), (0, -.621, .622, .295), (0, -.620, .655, .273), (0, -.619, .710, .266), (0, -.617, .790, .262), (0, -.617, .900, .260), (0, -.617, 1.010, .276), (0, -.617, 1.060, .282), (0, -.617, 1.170, .282), (0, -.617, 1.230, .272), (0, -.617, 1.310, .260), (0, -.628, 1.450, .236), (0, -.628, 1.540, .236), (0, -.628, 1.590, .236), (0, -.627, 1.618, .238), (0, -.623, 1.640, .244), (0, -.606, 1.657, .253), (0, -.580, 1.664, .257), (0, -.530, 1.669, .260), ('f2E', -.460, 1.670, .260)]),
 ('rear', (0, 0, -1), [('kL', .624, .655, .460), ('x24', .621, .660, .370), (0, .623, .690, .312), (0, .621, .730, .290), (0, .620, .790, .268), (0, .620, .900, .260), (0, .620, 1.010, .276), (0, .620, 1.060, .282), (0, .620, 1.170, .282), ('xBl', .620, 1.260, .272), (0, .630, 1.450, .236), (0, .630, 1.530, .236), (0, .630, 1.600, .236), ('xSi', .618, by(.32) - .035, .320), (0, .596, by(.42) - .020, .420), (0, .540, by(.50) - .015, .500), (0, .530, BY1 + .004, .565), ('xB', .528, BY1 + .018, .578), (0, .300, BY1 + .016, .572), ('xPm', .150, BY1 + .016, .572), (0, -.150, BY1 + .016, .567), (0, -.230, BY1 - .006, .570), (0, -.300, BY1 - .022, .573), (0, -.370, BY1 - .006, .570), ('xRq', -.420, BY1 + .020, .575), (0, -.528, BY1 + .010, .572), (0, -.540, by(.50) - .015, .500), ('xR', -.592, by(.43) - .020, .430)]),
 ('rear', None, [('xPm', .150, BY1 + .016, .572), (0, .150, BY1 + .022, .680), (0, .150, BY1 + .055, .705), ('xPu', .150, BY1 + .110, .710)]),
 ('rear', (0, 0, -1), [('xBl', .620, 1.260, .260), (0, .575, 1.275, .222), (0, .520, 1.290, .2165), (0, .330, 1.330, .2165), ('xBe', .205, 1.420, .2165)]),
 ('trunk', (1, 0, 0), [('xB', .528, BY1 + .018, .578), (0, .540, BY1 + .080, .655), (0, .590, 1.980, .745), ('xTl0', .600, 2.120, .755), (0, .590, 2.300, .768), (0, .570, 2.410, .782), (0, .562, 2.500, .784), (0, .580, 2.600, .735), (0, .598, 2.700, .690), (0, .598, 2.770, .640), ('xTl', .580, 2.797, .582), (0, .450, 2.840, .580), (0, .250, 2.900, .582), ('xTc', .000, 2.910, .585), (0, -.250, 2.900, .582), (0, -.450, 2.840, .580), ('xTr', -.580, 2.797, .582)]),
 ('trunk', (1, 0, 0), [('xTl0', .600, 2.120, .755), (0, .540, 2.200, .790), ('hng', .470, 2.300, .800)]),
 ('lid', (0, 0, 1), [('hng', .470, 2.300, .800), (0, .430, 2.420, .800), (0, .320, 2.620, .792), (0, .150, 2.800, .778), ('xHb', .040, 2.870, .768)]),
 ('dash', (1, 0, 0), [('kL', .624, .655, .460), ('x26', .624, .620, .440), ('dgL', .690, DG, .420)]), ('dl', (1, 0, 0), [('dgL', .690, DG, .420), (0, .728, DG + .050, .422), (0, .744, .740, .436), ('dl1', .746, .815, .448), (0, .744, .866, .500), ('dl2', .744, .872, .640)]),
 ('dash', (-1, 0, 0), [('kR', -.624, .655, .460), ('x28', -.624, .620, .440), ('dgR', -.690, DG, .420)]), ('dr', (-1, 0, 0), [('dgR', -.690, DG, .420), (0, -.728, DG + .050, .422), (0, -.744, .740, .436), ('dr1', -.746, .815, .448), (0, -.744, .866, .500), ('dr2', -.744, .872, .640)]),
 ('roof', (0, -1, 0), [('kL', .624, .655, .460), ('x36', .624, .668, .560), (0, .628, .655, .650), (0, .643, .672, .740), (0, .667, .712, .782), (0, .664, .782, .840), (0, .635, .873, .920), (0, .601, .972, 1.000), (0, .565, 1.065, 1.062), (0, .527, 1.135, 1.115), (0, .450, 1.148, 1.146), (0, .300, 1.133, 1.164), ('oDm', .130, 1.118, 1.172)]),
]
# connectors in the harness: node: [(id, code, pins, rows, colour, what it joins)]
XC = {'x20': [('x20', 'X-20', 20, 2, 'white_plastic', 'the front harness and the instrument panel harness'), ('x21', 'X-21', 24, 2, 'white_plastic', 'the front harness and the instrument panel harness')], 'x23': [('x23', 'X-23', 16, 2, 'white_plastic', 'the front harness and the instrument panel harness')],
 'x16': [('x16', 'X-16', 20, 2, 'white_plastic', 'the front harness and the harness to the ECU'), ('x17', 'X-17', 20, 2, 'white_plastic', 'the front harness and the harness to the ECU'), ('x18', 'X-18', 24, 2, 'white_plastic', 'the front harness and the harness to the ECU'), ('x19', 'X-19', 20, 2, 'white_plastic', 'the front harness and the harness to the ABS computer')],
 'x24': [('x24', 'X-24', 12, 2, 'white_plastic', 'the front harness and the rear harness'), ('x25', 'X-25', 12, 2, 'white_plastic', 'the front harness and the rear harness')],
 'x26': [('x26', 'X-26', 8, 2, 'white_plastic', 'the front harness and the left door harness')], 'x28': [('x28', 'X-28', 8, 2, 'white_plastic', 'the front harness and the right door harness')], 'x36': [('x36', 'X-36', 2, 1, 'white_plastic', 'the front harness and the interior light harness')]}
NOCLIP = {'f2:kR-f2E:8', 'rear:xSi-xB:8', 'dash:dC-dCo0:8', 'dash:dLm-dFb:5', 'fl:lDl-lMi:30', 'trunk:xTc-xTr:8', 'fw:wWi-wIn:8', 'rear:xBl-xBe:30', 'trunk:xTl0-xTl:30', 'trunk:xTl0-xTl:52', 'rear:xBl-xSi:30', 'rear:xBl-xBe:8', 'trunk:xTl-xTc:30', 'con:cCo-cPb:7', 'trunk:xTc-xTr:30', 'con:cBot-cCo:30', 'f2:kR-f2E:95', 'con:cBot-cCo:8', 'fw:wCo-wCa:6', 'dash:gR-dR:30', 'bat:eTn-bGt:30', 'ins:nC-nIr:8', 'ins:x20-nCl:6'}      # places where a clip would stand in another piece
WAY = {'u:altb': [-250, 187, 410, -260, 92, 449, -250, 40, 470, -215, 15, 476, -192, 5, 476, -192, -15, 474], 'u:abshu': [-464, 45, 672, -464, 75, 678, -450, 112, 688, -410, 138, 682, -365, 150, 672, -345, 172, 668, -332, 196, 662, -316, 206, 648, -314, 207, 634], 'n:gL': [587, 395, 700], 'n:lGl': [610, 365, 722], 'n:lRl': [626, 310, 753], 'n:lRe': [628, 265, 755], 'n:lDl': [626, 190, 753], 'n:lMi': [566, -228, 611], 'n:lHl': [505, -335, 531], 'n:lNo': [470, -560, 470], 'n:hHo': [-60, -595, 455], 'n:gR': [-560, 395, 690], 'n:rLo': [-626, 200, 753.6], 'n:rTw': [-464, 45, 672], 'n:rAc': [-474, -50, 668], 'n:rMi': [-589, -276, 575], 'n:rHl': [-500, -430, 508], 'n:rNo': [-470, -560, 470], 'n:rRad': [-314, -338, 664], 'n:rRad2': [80, -366, 682], 'n:rFb': [-535, 300, 640], 'n:wWi': [-400, 367, 700], 'n:wIn': [-225, 367, 698], 'n:wCo': [-73, 377, 699], 'n:wCa': [60, 371, 695], 'n:i4': [-150, 253, 743], 'n:i3': [-150, 162, 735], 'n:i2': [-147, 71, 735], 'n:i1': [-147, -20, 738], 'n:eJ': [-265, 295, 430], 'n:eAl': [-250, 187, 410], 'n:eSt': [-240, 335, 405], 'n:eBh': [-135, 525, 425], 'n:eGb': [-120, 846, 440], 'n:eTn': [-120, 1186, 438], 'n:bGt': [-300, 2350, 556], 'n:bTk': [-520, 2512, 690], 'n:xTr0': [-544.4, 2125.4, 710.5], 'n:xRq': [-420, 1843, 575], 'n:dR': [-380, 673, 700], 'n:dC': [45, 728, 631], 'n:dCo0': [255, 662, 692], 'n:dLm': [450, 654, 704], 'n:dFb': [555, 690, 678], 'n:dRr': [-555, 690, 700], 'n:kL': [627, 655, 460], 'n:x16': [-567, 668, 660], 'n:kR': [-627, 655, 460], 'n:dCo': [262, 775, 578], 'n:x20': [405, 775, 640], 'n:nCl': [400, 724, 748], 'n:nIl': [566, 822, 635], 'n:nC': [128, 689, 734], 'n:nIr': [-545, 690, 737], 'n:x23': [-560, 657, 645], 'n:cTop': [131, 692, 671], 'n:cBot': [96, 751, 556], 'n:cCo': [-65.5, 1225, 459.5], 'n:cPb': [-62, 1380, 463.5], 'n:f2E': [-460, 1670, 260], 'n:x24': [626, 685, 370], 'n:xBl': [632, 1260, 227.5], 'n:xSi': [615, 1703, 322], 'n:xB': [528, 1841, 578], 'n:xPm': [150, 1839, 572], 'n:xR': [-592, 1752.8, 430], 'n:xBe': [276, 1432, 216.5], 'n:xTl0': [600, 2120, 755], 'n:xTl': [580, 2797, 582], 'n:xTc': [0, 2910, 585], 'n:xTr': [-575, 2815, 580], 'n:hng': [444, 2366, 808], 'n:xHb': [40, 2870, 768], 'n:x26': [624, 620, 440], 'n:dgL': [690, 610, 420], 'n:dl1': [746, 815, 448], 'n:dl2': [744, 872, 640], 'n:x28': [-624, 620, 440], 'n:dgR': [-690, 610, 420], 'n:dr1': [-746, 815, 448], 'n:dr2': [-744, 872, 640], 'n:x36': [627, 648, 560], 'n:oDm': [130, 1118, 1172], 'fl:gL-lGl': [587, 395, 700, 594.8, 380.2, 711.0, 610, 365, 722], 'fl:lGl-lRl': [610, 365, 722, 614.4, 343.2, 735.6, 626, 310, 753], 'fl:lRl-lRe': [626, 310, 753, 628.1, 287.8, 755.3, 628, 265, 755], 'fl:lRe-lDl': [628, 265, 755, 627.4, 232.8, 754.3, 626, 190, 753], 'fl:lDl-lMi': [626, 190, 753, 625.9, 158.6, 750.9, 621, 128.1, 746, 621, 72.8, 745.5, 621, 49.6, 741, 621, 18, 741, 621, -13.6, 740.9, 621, -36.8, 736.2, 620.9, -68.4, 735.9, 619.4, -75.9, 734.4, 616, -82.1, 731, 602, -97, 719, 580.2, -118.8, 713.1, 566, -133.1, 700.9, 558.4, -142.9, 691.1, 556.2, -159.5, 674.5, 558.8, -170.5, 663.5, 565.5, -188.1, 649.2, 566, -228, 611], 'fl:lMi-lHl': [566, -228, 611, 520.4, -295.3, 538.9, 518.4, -299.3, 536, 505, -335, 531], 'fl:lHl-lNo': [505, -335, 531, 511.9, -406.9, 532.1, 513.1, -418.9, 528.3, 512.8, -425.2, 520.3, 508.8, -435.3, 513.4, 487.0, -497.0, 492.6, 470, -560, 470], 'fl:lNo-hHo': [470, -560, 470, 473.3, -592.7, 443.3, 469.9, -599.6, 430.6, 459.0, -601.3, 419.2, 442.3, -597.3, 421.3, 428.6, -600.9, 416.1, 416.8, -601.9, 416.7, 369.8, -600.9, 416.9, 356.6, -598.7, 421.5, 340.7, -592, 419.8, 333.8, -592, 423.2, 320.2, -592, 427.0, 297.6, -592, 431.5, 276.3, -592, 437.3, 210.2, -592, 452.3, 198.6, -592, 453.7, 141.0, -597.9, 453.2, 82.3, -598.9, 453.2, -60, -595, 455], 'fr:gR-rLo': [-560, 395, 690, -575.9, 379.4, 694.5, -589.5, 362.7, 701.6, -605.9, 329.1, 727.4, -612, 310, 738, -621.9, 267, 750.5, -626.1, 233.2, 754.9, -626, 200, 753.6], 'fr:rLo-rTw': [-626, 200, 753.6, -582.8, 161, 722.7, -550.2, 138.6, 702, -522.6, 123, 687.7, -471.1, 93.4, 673.9, -463.5, 81, 676, -464, 45, 672], 'fr:rTw-rAc': [-464, 45, 672, -466, 21, 674, -467, 10, 673, -474, -50, 668], 'fr:rAc-rMi': [-474, -50, 668, -509.4, -57, 664.9, -517.5, -58.8, 660.4, -525.9, -62.3, 657.6, -539.8, -88.7, 657.1, -542.9, -98.9, 657.8, -550.1, -118.2, 657.2, -557.4, -147.7, 649.2, -560.3, -167.8, 641.6, -561.9, -187.9, 632.6, -562.3, -218.2, 616.9, -561.2, -248.3, 599.5, -564, -256.9, 591.8, -571.3, -263.2, 585.2, -589, -276, 575], 'fr:rMi-rHl': [-589, -276, 575, -592.5, -275.8, 570, -595.6, -286.2, 551.9, -600.9, -314.4, 512.7, -594, -322.3, 507.7, -563, -356.7, 504.7, -532, -391.2, 505.3, -500, -430, 508], 'fr:rHl-rNo': [-500, -430, 508, -490.5, -473.7, 496.2, -480.3, -516.9, 483.2, -470, -560, 470], 'fr:rMi-rRad': [-589, -276, 575, -586.8, -270.2, 574.8, -583, -267.5, 575.6, -574, -267.6, 579.3, -513, -285, 589.2, -474.8, -288.9, 596, -431.1, -291.4, 605.8, -410.1, -295, 610.8, -391.5, -303.7, 615.6, -345.3, -321.7, 637.4, -314, -338, 664], 'fr:rRad-rRad2': [-314, -338, 664, -302.6, -346.9, 668.2, -276.8, -362.5, 676.2, -270, -365.3, 680.1, -262.1, -366.2, 684, -214.4, -366.3, 684, -158.7, -366.3, 684, -102.9, -366.3, 684, -47.2, -366.3, 684, 8.5, -366.3, 684, 64.3, -366.3, 684, 80, -366, 682], 'fr:gR-rFb': [-560, 395, 690, -562.9, 376.2, 677.6, -562.3, 356.7, 665.9, -555, 337.4, 656.5, -535, 300, 640], 'fw:gR-wWi': [-560, 395, 690, -540.7, 382.9, 690, -525.5, 381.5, 690.5, -511.2, 377.8, 694.6, -496.6, 377, 699.1, -458.4, 377, 700, -420, 376.9, 700, -412.6, 375.5, 700, -400, 367, 700], 'fw:wWi-wIn': [-400, 367, 700, -386.8, 375.5, 698.1, -371, 376.7, 698, -323.1, 376.4, 698, -301, 367.7, 698, -269.2, 366.7, 698.2, -246.9, 366.7, 706.3, -239.2, 366.7, 705.2, -225, 367, 698], 'fw:wIn-wCo': [-225, 367, 698, -120.6, 368.7, 701.8, -98.3, 374.9, 701.2, -73, 377, 699], 'fw:wCo-wCa': [-73, 377, 699, -12.4, 375.7, 697.9, 60, 371, 695], 'inj:wIn-i4': [-225, 367, 698, -208, 351.4, 725.4, -201.9, 344.4, 732.9, -195.5, 335.7, 738.1, -182.4, 316.1, 741.1, -169.7, 296.1, 742.5, -158.5, 275.2, 743.2, -150, 253, 743], 'inj:i4-i3': [-150, 253, 743, -147.5, 235, 742, -146.7, 212, 738, -150, 162, 735], 'inj:i3-i2': [-150, 162, 735, -149.2, 116.5, 735, -147, 71, 735], 'inj:i2-i1': [-147, 71, 735, -148.5, 25.5, 735.8, -147, -20, 738], 'eng:rFb-eJ': [-535, 300, 640, -515.1, 325.7, 625.5, -506, 332.3, 621.7, -495.2, 336.4, 619.1, -460.2, 341.8, 615.5, -401.1, 345.7, 611.5, -365.6, 347.8, 611.9, -354.1, 347.2, 608.9, -343.9, 345.8, 603.1, -319.8, 338.7, 578, -306.6, 333.1, 559, -289.9, 324.1, 528.9, -281.5, 318.7, 507.3, -271.4, 308.8, 462, -267.3, 301, 439.9, -265, 295, 430], 'eng:eJ-eAl': [-265, 295, 430, -262.7, 286.6, 422.8, -260.8, 276.6, 417.7, -259.3, 265.7, 414.8, -254, 220.8, 409, -250, 187, 410], 'eng:eJ-eSt': [-265, 295, 430, -251.7, 318.4, 412.1, -240, 335, 405], 'eng:eSt-eBh': [-240, 335, 405, -199.9, 378, 398.9, -184.7, 396, 398.8, -171.7, 415.7, 400.1, -162, 437, 403.5, -154.3, 458.8, 408.3, -144.4, 491.9, 416.5, -135, 525, 425], 'bat:eBh-eGb': [-135, 525, 425, -131.3, 560.3, 430.1, -127.9, 595.6, 434.5, -124.9, 643.1, 438.1, -122.7, 702.8, 439.6, -121.6, 750.5, 439.9, -120.7, 798.3, 439.9, -120, 846, 440], 'bat:eGb-eTn': [-120, 846, 440, -116.1, 903.5, 433.5, -116.0, 1034.2, 429.6, -115.6, 1162.7, 429.3, -120, 1186, 438], 'bat:eTn-bGt': [-120, 1186, 438, -115.6, 1209.9, 429.2, -115.9, 1317.7, 429, -119.5, 1461.5, 431.7, -120.1, 1509.1, 430.1, -119.8, 1556.1, 426.1, -117.9, 1613.7, 416.5, -115.9, 1647.6, 408, -113.7, 1681.1, 397.7, -116.2, 1715.2, 387.1, -127.3, 1748.9, 378.4, -134.9, 1759.5, 376.4, -177.3, 1772.6, 384, -207.9, 1783.9, 391.5, -227.4, 1792.8, 397.3, -255.2, 1808.4, 407.3, -282.5, 1825.3, 419.7, -299.5, 1839.5, 426.8, -315, 1857, 432.5, -324, 1875, 437, -328.5, 1900, 440, -328.3, 1950, 443, -328.3, 1990, 447, -328.3, 2050, 449, -329.5, 2113, 454, -331, 2170, 464, -331, 2225, 480, -331, 2265, 493, -328, 2300, 508, -316, 2328, 530, -302, 2346, 548, -300, 2350, 556], 'trunk:bGt-bTk': [-300, 2350, 556, -304.3, 2346.8, 562.8, -304.8, 2347.5, 567.5, -309.8, 2353.9, 572.2, -345.8, 2399.4, 581.6, -367.7, 2432.4, 591.6, -370.3, 2438.7, 599.7, -370.9, 2440.9, 605.5, -371.9, 2439.7, 612.7, -399.8, 2465.7, 684, -405.7, 2470.5, 692, -425, 2485.6, 704.9, -456.1, 2514.2, 705.6, -460.5, 2516.2, 703.1, -489.9, 2516.1, 696.5, -520, 2512, 690], 'trunk:bTk-xTr0': [-520, 2512, 690, -518.7, 2473.9, 696.4, -519.3, 2440.7, 700, -524.9, 2374.8, 701.7, -523.8, 2327.6, 704, -523, 2319.7, 710.6, -524.6, 2305.8, 725, -533.1, 2271.5, 725.9, -538.5, 2227.6, 724.8, -542.4, 2166.2, 719.3, -543.7, 2140, 715.1, -544.4, 2125.4, 710.5], 'trunk:xTr0-xRq': [-544.4, 2125.4, 710.5, -545.1, 2100.4, 707.9, -542.3, 2080.5, 700.2, -525.3, 2009, 657.5, -520.6, 1986.8, 641.6, -517.1, 1965.3, 623.5, -513.1, 1915.4, 574.7, -505.4, 1907.9, 567.6, -501, 1905.1, 567.3, -461.9, 1878.8, 569.1, -420, 1843, 575], 'dash:gR-dR': [-560, 395, 690, -549.2, 414.0, 690.7, -539.4, 420.3, 691.9, -464.1, 436.4, 700.0, -453.1, 440.4, 700.9, -447.5, 450.5, 701.6, -433.5, 526.9, 704.7, -414.8, 603.4, 705.7, -411.0, 614.0, 705.6, -380, 673, 700], 'dash:dR-dC': [-380, 673, 700, -365.2, 677.9, 700.4, -317.9, 678.3, 700.1, -295.3, 682.9, 695.5, -255.9, 683, 694.9, -233, 684, 689.4, -219.3, 688.2, 683.2, -187.5, 700.2, 663.3, -165.8, 706.5, 656.8, -140.9, 717.2, 640.9, -126, 718, 636.2, -94.5, 718.1, 635.4, -86.8, 719.7, 635, -73, 726.4, 631.6, -65.4, 727.9, 630.5, -10.2, 728, 630.4, 45, 728, 631], 'dash:dC-dCo0': [45, 728, 631, 68.3, 726.6, 630.6, 83, 723, 627, 98.4, 722, 626.1, 136.2, 721.8, 634.1, 153.7, 715, 647.8, 182, 706.1, 656.7, 211.6, 684.3, 669.1, 228.7, 672.9, 680.1, 255, 662, 692], 'dash:dCo0-dLm': [255, 662, 692, 288, 654.3, 700.2, 334, 650.3, 705.6, 368.9, 649.1, 707.3, 403.8, 649.3, 707.3, 450, 654, 704], 'dash:dLm-dFb': [450, 654, 704, 555, 690, 678], 'dash:dFb-gL': [555, 690, 678, 568.2, 670.4, 679.3, 584.7, 626.3, 685, 598.5, 569.1, 693.1, 607.9, 510.9, 699.9, 608.5, 487.2, 701.2, 605.8, 463.7, 701.6, 597.3, 429.1, 701, 587, 395, 700], 'dash:dR-dRr': [-380, 673, 700, -439.2, 667.8, 701.6, -474.7, 668.6, 702, -509.5, 676.2, 701.4, -555, 690, 700], 'dash:dFb-kL': [555, 690, 678, 598.8, 687.9, 662.3, 618.6, 686.3, 651.4, 627.5, 685.2, 639.3, 627.1, 672.3, 554.9, 627, 655, 460], 'dash:dRr-x16': [-555, 690, 700, -529.5, 677.2, 680.1, -526.7, 672.2, 670.4, -532.7, 668.3, 661.7, -543.8, 667.4, 659.4, -567, 668, 660], 'dash:x16-kR': [-567, 668, 660, -614.2, 672.7, 656.3, -625.8, 673.8, 653.8, -631.0, 674.3, 641.1, -628.8, 673.9, 628.4, -627.3, 672.8, 578.1, -625.4, 663.5, 518.7, -627, 655, 460], 'dash:dCo0-dCo': [255, 662, 692, 223.9, 683.6, 665.1, 210.9, 695.7, 650.2, 204.6, 709.8, 632.9, 204.1, 724.3, 614.8, 208.6, 739.2, 597.7, 213.6, 746.8, 590.5, 221.6, 753.6, 585.8, 231.2, 759.6, 582.9, 262, 775, 578], 'ins:dCo-x20': [262, 775, 578, 307.7, 772.8, 569.2, 330.9, 772.1, 569.4, 341.9, 772.1, 573, 360.8, 773.6, 586.4, 377.1, 775.7, 602.9, 391.7, 776.9, 621, 405, 775, 640], 'ins:x20-nCl': [405, 775, 640, 411.1, 781.7, 676.6, 410.4, 776.0, 687.4, 400, 724, 748], 'ins:nCl-nIl': [400, 724, 748, 441.3, 725.7, 745, 458.5, 727.5, 742.8, 475, 730.6, 739.8, 490.8, 735.1, 735.8, 500.7, 739, 732.6, 514.4, 746.3, 726.9, 522.8, 751.9, 722.6, 533.8, 761.2, 715, 540.1, 767.8, 709.2, 545.6, 774.5, 702.6, 552.2, 784.5, 691.4, 555.7, 791.1, 683.1, 559.8, 800.7, 669.6, 566, 822, 635], 'ins:nCl-nC': [400, 724, 748, 352.9, 724, 749, 297.9, 723.3, 749, 277.8, 711.3, 749, 270.3, 709.3, 748.6, 262.8, 709, 746.5, 242.7, 709, 734.6, 211.3, 708.8, 734, 180.4, 703.7, 734, 158.3, 695.9, 734, 135.1, 692.4, 734, 128, 689, 734], 'ins:nC-nIr': [128, 689, 734, 120.7, 691.6, 735.3, 107.8, 695.9, 743, 100.2, 695.4, 744.3, 52.8, 694.9, 743.2, 5.3, 694.9, 743.2, -42.2, 694.9, 743.2, -89.7, 694.9, 743.3, -105.1, 694.8, 746.5, -128.2, 690.1, 748.2, -183.5, 689.4, 748.1, -190.9, 686.9, 747.4, -209.4, 672.7, 743.3, -216.8, 670.3, 743.2, -232.6, 669.9, 743.2, -288, 669.9, 743.2, -343.4, 669.9, 743.2, -398.8, 669.9, 743.2, -462.2, 669.9, 743.2, -470, 670.5, 742.6, -491.4, 679.4, 738.3, -515.1, 680.5, 738.2, -538, 686.5, 737.8, -545, 690, 737], 'ins:nIr-x23': [-545, 690, 737, -553.9, 693.3, 731.1, -560.7, 696.8, 723, -569.2, 701.4, 703.1, -571.6, 700.6, 692.3, -572.2, 695.7, 682.4, -569.2, 681.4, 665.5, -564.1, 665.5, 650.7, -560, 657, 645], 'ins:x23-dRr': [-560, 657, 645, -558, 661.5, 654.4, -555, 690, 700], 'con:nC-cTop': [128, 689, 734, 134.0, 692.0, 696.6, 131, 692, 671], 'con:cTop-cBot': [131, 692, 671, 123.9, 703.7, 663.6, 117, 711, 652, 116, 714, 636.7, 114.5, 732.6, 602.3, 98.3, 749.7, 571.1, 96.4, 751.3, 563.8, 96, 751, 556], 'con:cBot-cCo': [96, 751, 556, 108, 770, 540, 104, 800, 514, 106, 830, 494.5, 109, 846, 486, 109.5, 860, 484.5, 108, 877, 483.5, 103, 893, 483, 99, 920, 481.5, 90, 950, 476, 52, 985, 479, 15, 1008, 479, -20, 1026, 479, -40, 1045, 480, -52, 1070, 480, -55.8, 1086.3, 479.1, -61.1, 1126.3, 474.2, -64.2, 1153.8, 471.1, -66.2, 1175, 469, -66.3, 1200, 460.7, -65.5, 1225, 459.5], 'con:cCo-cPb': [-65.5, 1225, 459.5, -65, 1250, 460, -64.6, 1300, 461, -63, 1350, 463.5, -62, 1380, 463.5], 'f2:kR-f2E': [-627, 655, 460, -627, 664, 410, -627, 674, 350, -627.5, 682, 305, -629.0, 688, 275, -628.3, 700, 250, -628.3, 720, 234, -630, 745, 229.5, -630, 1000, 229.5, -630, 1300, 229.5, -630, 1580, 229.5, -628, 1600, 229.5, -619, 1617, 230.5, -607, 1632, 233.5, -599, 1649, 243, -590, 1663, 253, -570, 1670, 257, -530, 1670, 258, -491.5, 1668.5, 258.4, -460, 1670, 260], 'rear:kL-x24': [627, 655, 460, 630, 659, 437, 630, 672, 405, 628, 681, 385, 626, 685, 370], 'rear:x24-xBl': [626, 685, 370, 627, 688, 345, 627, 692, 300, 628, 699, 255, 631, 716, 234, 632, 745, 227.5, 632, 1000, 227.5, 632, 1260, 227.5], 'rear:xBl-xSi': [632, 1260, 227.5, 632, 1400, 227.5, 632, 1595, 227, 633.5, 1630, 228, 634.2, 1650, 229.8, 634.3, 1664, 232.5, 634.3, 1676, 249, 633.5, 1688, 271, 627, 1698, 291, 618, 1702, 308, 615, 1703, 322], 'rear:xSi-xB': [615, 1703, 322, 603.2, 1729.2, 377.0, 591.9, 1766.1, 432.0, 590.8, 1779.4, 438.7, 585.9, 1792.6, 445.1, 540.4, 1862.2, 552.4, 536.3, 1855.5, 562.1, 528, 1841, 578], 'rear:xB-xPm': [528, 1841, 578, 468.9, 1841.5, 577.3, 421.7, 1840.8, 575.8, 362.7, 1839.8, 573.7, 303.6, 1839, 572.1, 256.3, 1838.9, 571.7, 209.1, 1838.9, 572.1, 150, 1839, 572], 'rear:xPm-xRq': [150, 1839, 572, -17.2, 1837.5, 572.4, -124.6, 1833.9, 572.1, -207.7, 1828.4, 569.4, -290.8, 1821.1, 563.0, -306.6, 1820.0, 563.3, -420, 1843, 575], 'rear:xRq-xR': [-420, 1843, 575, -452.8, 1830.9, 566.3, -486.6, 1820.7, 559.8, -496.2, 1818.2, 556.3, -504, 1813.4, 551.5, -513.9, 1802.1, 531.5, -534.5, 1788.1, 496.9, -560.5, 1773.1, 464.3, -592, 1752.8, 430], 'n:xPu': [150, 1933, 645], 'rear:xPm-xPu': [150, 1839, 572, 150, 1850, 605, 150, 1863, 635, 150, 1885, 647, 150, 1933, 645], 'rear:xBl-xBe': [632, 1260, 227.5, 612, 1265, 221.5, 584, 1273.5, 221, 551, 1283, 221.5, 521.7, 1290.8, 228.6, 495.9, 1297.8, 224.4, 416.5, 1322, 222, 332.7, 1352.6, 221.9, 282.8, 1376.8, 221, 205, 1420, 216.5], 'trunk:xB-xTl0': [528, 1841, 578, 529.8, 1856.4, 579.8, 534.7, 1885.8, 589.6, 543.1, 1898.3, 593.4, 549.7, 1900.6, 596.6, 555.1, 1901, 602.3, 558.6, 1901.6, 617.5, 561.2, 1904.2, 624.3, 576.2, 1922.6, 644.6, 578, 1950.4, 672.4, 579.3, 1978.1, 700.1, 589, 1999.3, 721.3, 596.5, 2027.1, 748.1, 597.7, 2033.9, 751.7, 598, 2041.6, 752.9, 598, 2073.1, 753, 598, 2104.6, 753, 600, 2120, 755], 'trunk:xTl0-xTl': [600, 2120, 755, 601.6, 2130.3, 767.1, 601.8, 2142.1, 777.7, 601.7, 2149.3, 781.1, 600.7, 2157.1, 782, 596.8, 2180.5, 782, 596.8, 2228.4, 782, 596.8, 2284.2, 782, 596.8, 2332.1, 782, 596.8, 2387.9, 782, 596.3, 2443.7, 781.6, 589.1, 2457.3, 778.2, 573.9, 2475.5, 777, 572, 2483.2, 777, 571.8, 2522.9, 775.4, 573.4, 2564.6, 752.3, 579.8, 2584, 739.8, 587.8, 2604.6, 730.9, 594.9, 2624.4, 719.5, 604.4, 2653.1, 709.3, 606.7, 2667.4, 703.1, 606.8, 2704.2, 672.6, 606.8, 2726.9, 650.1, 606.1, 2755, 622, 601.2, 2765.7, 611.3, 580, 2797, 582], 'trunk:xTl-xTc': [580, 2797, 582, 556.3, 2798.9, 582, 536.2, 2811, 577.9, 520.4, 2812.6, 577.1, 471.3, 2839, 577.1, 463.7, 2841.5, 577.1, 439.9, 2843.8, 577.1, 425.2, 2850.1, 577.1, 409.5, 2852.8, 577.1, 395.1, 2859.7, 577.1, 380, 2864.3, 578.8, 362, 2879.6, 582.1, 355.6, 2884.3, 582.1, 348, 2886.6, 582.1, 324, 2887.2, 582.1, 269.2, 2896.9, 582.1, 237.2, 2897, 582.1, 197.2, 2897, 582.1, 165.8, 2902, 582.1, 117.8, 2902, 582.1, 69.9, 2902, 582.1, 21.9, 2902, 582.1, 14, 2902.9, 582.8, 0, 2910, 585], 'trunk:xTc-xTr': [0, 2910, 585, -69.1, 2904, 585.8, -139.2, 2899.7, 585, -245.4, 2896.5, 582.2, -400.5, 2893.7, 581.2, -429.4, 2893.5, 580, -446.1, 2892.2, 576.7, -456.1, 2888.1, 574, -495.2, 2859.3, 562.1, -522, 2841.3, 555.9, -545, 2829, 554, -562, 2820, 558, -572, 2816, 568, -575, 2815, 580], 'trunk:xTl0-hng': [600, 2120, 755, 574, 2154, 772, 546, 2188, 786, 516, 2222, 793, 482, 2256, 797, 448, 2286, 800, 429, 2312, 801, 425, 2340, 803, 431, 2359, 805, 444, 2366, 808], 'lid:hng-xHb': [444, 2366, 808, 443.5, 2376, 803, 444.5, 2384, 793, 447, 2388.5, 778, 449, 2390.5, 757, 450.5, 2392.5, 741.2, 452, 2395.5, 725.5, 455.7, 2400.7, 710.4, 454.9, 2410.7, 698.1, 454.3, 2426, 694.3, 453.7, 2441.8, 697.1, 453.2, 2456.7, 703.1, 452.7, 2470.7, 711, 452, 2483.7, 720.4, 451.2, 2495.4, 731.4, 450.4, 2505.2, 744.1, 449.9, 2512.5, 758.3, 449.8, 2517.6, 773.6, 450.2, 2521.5, 789.2, 447, 2533, 802, 430, 2553, 808, 400, 2566, 806, 340, 2580, 806, 308, 2589, 807, 280, 2627, 805, 250, 2664, 802, 218, 2699, 799, 186, 2734, 794, 153, 2767, 789, 118, 2799, 783, 84, 2831, 776, 40, 2870, 768], 'dash:kL-x26': [627, 655, 460, 619.7, 636.7, 450.5, 619.5, 627.6, 445.3, 624, 620, 440], 'dash:x26-dgL': [624, 620, 440, 626, 604, 433, 628, 586, 425, 633, 571, 419, 642, 563, 417.5, 654, 562, 417.5, 668, 567, 418, 680, 579, 419, 688, 595, 420, 690, 610, 420], 'dl:dgL-dl1': [690, 610, 420, 699.3, 633.4, 420.9, 703.6, 644.8, 422.1, 708.5, 690, 421, 711, 715, 414, 712, 735, 404, 712, 752, 399, 712, 772, 398, 713, 790, 401, 720, 803, 412, 731, 811, 428, 746, 815, 448], 'dl:dl1-dl2': [746, 815, 448, 745.6, 835, 458.9, 744.7, 852.2, 473.5, 744.4, 858.7, 482.8, 744, 866.9, 503.9, 743.9, 871.6, 549.1, 743.9, 872.2, 594.5, 744, 872, 640], 'dash:kR-x28': [-627, 655, 460, -619.7, 636.7, 450.5, -619.5, 627.6, 445.3, -624, 620, 440], 'dash:x28-dgR': [-624, 620, 440, -626, 604, 433, -628, 586, 425, -633, 571, 419, -642, 563, 417.5, -654, 562, 417.5, -668, 567, 418, -680, 579, 419, -688, 595, 420, -690, 610, 420], 'dr:dgR-dr1': [-690, 610, 420, -699.3, 633.4, 420.9, -703.6, 644.8, 422.1, -708.5, 690, 421, -711, 715, 414, -712, 735, 404, -712, 752, 399, -712, 772, 398, -713, 790, 401, -720, 803, 412, -731, 811, 428, -746, 815, 448], 'dr:dr1-dr2': [-746, 815, 448, -745.6, 835, 458.9, -744.7, 852.2, 473.5, -744.4, 858.7, 482.8, -744, 866.9, 503.9, -743.9, 871.6, 549.1, -743.9, 872.2, 594.5, -744, 872, 640], 'roof:kL-x36': [627, 655, 460, 631.9, 653.1, 485.0, 631.9, 649.7, 535.0, 627, 648, 560], 'roof:x36-oDm': [627, 648, 560, 628.8, 643.3, 591.8, 631.8, 671.7, 644.9, 636.4, 738, 748.9, 639, 757, 775, 641, 764, 786, 648, 769, 798, 658, 774, 812, 663, 781, 832, 661, 787, 850, 652, 822, 880, 637, 872, 920, 621, 923, 960, 603, 977, 1000, 589, 1020, 1030, 574, 1068, 1060, 563, 1095, 1082, 548, 1115, 1102, 525, 1120, 1126, 490, 1117, 1143, 460, 1113, 1150, 430, 1110, 1156, 400, 1108, 1160, 350, 1107, 1164, 305, 1108, 1166, 267.8, 1109, 1167, 210.9, 1110.4, 1168.9, 161.2, 1112.8, 1172.4, 135.1, 1115.9, 1173.2, 130, 1118, 1172], 'u:batt': [-300, 2350, 556, -308.8, 2343.6, 568.4, -346.1, 2345.6, 580.7, -382, 2346.9, 595.5, -387.9, 2347.9, 611.3, -390, 2349.3, 616.5, -414.6, 2379.5, 654.2, -432, 2399.7, 687.3, -434, 2425, 700, -434, 2460, 706, -441, 2490, 705, -455, 2512, 702, -472, 2522, 700, -489, 2517, 695.5, -500, 2500, 698, -506, 2476, 706, -511, 2456, 714.5, -519.5, 2443.5, 717.5, -529.3, 2439, 716.4, -544.4, 2440.4, 711.6, -551.3, 2454.8, 690.3, -563, 2481.2, 645.3, -573.1, 2497.1, 619, -587.1, 2514.8, 594.8, -611.6, 2543.6, 560.4, -613.9, 2547.8, 557.3, -611.8, 2552.9, 555.2, -607.5, 2563.7, 554, -604.1, 2574.5, 555.5, -601.3, 2582.5, 572, -600, 2584.6, 585.3, -596, 2585.2, 600.7, -594.1, 2589, 655.9, -592, 2600.5, 712.4, -588.3, 2603, 726.3, -579.8, 2603.8, 730.8, -557.9, 2602.4, 738.3, -506.9, 2587.7, 757.6, -498.4, 2585.2, 758.2, -494.2, 2584, 756.1, -490, 2582.8, 750], 'u:mfb': [-535, 300, 640, -552, 268.6, 638.8, -560.4, 253.2, 641.9, -564.2, 246.2, 646], 'u:cfb': [555, 690, 678, 554.3, 687.7, 672.5, 552.4, 688.9, 656.2, 548.8, 710.5, 632.1, 548.2, 712.4, 627.4, 546.2, 712.5, 607.6, 545.7, 707, 602.7], 'u:tfb': [-520, 2512, 690, -518.5, 2518, 695, -518, 2520, 701.5], 'u:starter': [-240, 335, 405, -227.4, 283.6, 432.6, -222.1, 258.5, 448, -214.8, 225.4, 469.1, -204.6, 192.5, 489, -196.5, 176.3, 497.2, -191, 168.6, 500.2, -184.2, 161.6, 501.8, -175.7, 156.8, 500.7], 'u:alt': [-250, 187, 410, -260, 92, 449, -255, 40, 455, -240, 8, 436, -215, -8, 430, -180, -12, 428, -140, -13, 428, -122, -13, 428.6, -116, -14, 428.6], 'u:ign': [262, 775, 578, 288, 788, 600, 330, 806, 616, 356, 826, 627, 361.5, 831.5, 633.5], 'u:keyin': [262, 775, 578, 279, 798, 622, 296, 824, 652, 308, 845, 668, 315, 861, 676], 'u:interlock': [450, 654, 704, 480.9, 606.9, 657.7, 503.6, 575.4, 628.4, 528.9, 543.5, 601.2, 549.5, 518.6, 582.0, 555.6, 505, 574, 558, 488, 564, 557, 472, 556], 'u:ecu': [-460, 1670, 260, -457.9, 1677.9, 280.7], 'u:pumpr': [450, 654, 704, 456.3, 642.9, 669, 463, 632.7, 633.9, 466.6, 630.8, 615.8, 468.4, 632, 606.8, 470, 636, 598.6], 'u:maf': [80, -366, 682, 98, -353, 667, 114, -338, 653, 120, -318, 648, 121, -290, 647, 121, -265, 650, 124, -248, 659, 129, -232, 674, 136, -213, 692, 143, -198, 705, 156.8, -148.4, 716.4, 174.3, -116.2, 730.5, 189, -98, 731, 201, -98, 731], 'u:cas': [60, 371, 695, 62.5, 372.8, 702.3, 65.9, 373, 717.7, 66.5, 373.5, 757.3, 69.9, 376.9, 772.4, 71, 377.5, 788.2, 71, 372.1, 777.5], 'u:crank': [80, -366, 682, 87.7, -348.5, 648.7, 100.2, -315.4, 580.9, 109.9, -297.1, 555.5, 121.2, -274.6, 534.2, 127, -257.2, 522.8, 129.8, -242.8, 516.2, 131.7, -222.2, 509.7, 132.4, -195.7, 504, 118, -170, 482, 112, -159, 464], 'u:inj1': [-147, -20, 738, -141.6, -22.2, 730.1, -140, -24, 720.5, -152.8, -32.8, 682.4, -161.6, -45, 643.5], 'u:inj2': [-147, 71, 735, -150.6, 71.9, 728, -151.9, 72, 720.2, -152.4, 71.5, 696.5, -156.1, 67.8, 681.6, -161.8, 62.1, 668.2, -174.5, 49.4, 652.7, -177.7, 46.2, 646.3, -177.9, 46, 638.7, -166.4, 46, 642.1], 'u:inj3': [-150, 162, 735, -164.3, 154.2, 711, -161.6, 137, 643.5], 'u:inj4': [-150, 253, 738, -161.4, 245.8, 726.5, -168.2, 243.8, 718.1, -178, 240, 700.2, -180.7, 238.1, 690.6, -161.6, 228, 643.5], 'u:iac': [-147, -20, 738, -140.3, -19.5, 731.6, -138.8, -22.2, 724.6, -139.5, -27.1, 716, -141, -34, 700, -148, -43, 688, -162, -54, 682, -184.6, -72.3, 669, -185.5, -76.8, 663.1, -185.5, -81.5, 648, -188, -86.5, 641.4, -208.5, -103.4, 622.2, -225.3, -121.1, 601.9, -238.9, -137.8, 591.7, -266.3, -165.6, 564, -269.9, -170.6, 559, -274, -187.2, 542.4, -282, -196.9, 532.7, -282, -191.5, 543.4], 'u:tps': [-147, -20, 738, -136.5, -31, 731, -137, -58.4, 709.5, -137.8, -90, 679, -139.8, -108.9, 661, -144.5, -119, 649, -145, -132, 637, -141.3, -158, 613.3], 'u:prc': [-147, -20, 738, -160.4, -23.9, 745, -181.8, -24.7, 751, -210.6, -29.1, 751.5, -221.7, -34.2, 757.1, -226.7, -34, 762.4, -216.3, -34, 756.4], 'u:egrpos': [-225, 367, 698, -205, 355, 722, -200, 335, 745, -203, 312, 768, -213, 290, 780, -226, 275, 774, -235, 268, 762, -237, 264.6, 753.4], 'u:ect': [-73, 377, 699, -33.3, 351.8, 647.5, -13.8, 336.6, 622.2], 'u:coil14': [-73, 377, 699, -71.1, 374.3, 713.5, -74.1, 368.9, 727.2, -75.1, 367.9, 757.2, -81, 362, 786, -81, 362, 774], 'u:coil23': [-73, 377, 699, -54, 368.6, 732.3, -36.3, 367.8, 758.2, -23, 362, 786, -23, 362, 774], 'u:o2f': [60, 371, 695, 66.7, 368.8, 692.1, 78, 362.1, 683.9, 107.2, 349.4, 662.2, 126.1, 344.2, 650, 137.2, 338.6, 640.8, 143.5, 336.7, 636.9, 158.6, 335.6, 634.9, 164.9, 332.5, 631.8, 184.3, 314.1, 616.5, 194, 306.2, 607.6, 206, 304.4, 596, 215, 301, 581, 218, 297, 566, 218, 293, 551], 'u:o2r': [-120, 1186, 438, -92.6, 1190.3, 426.8, -45.8, 1195.1, 410.2, 1.5, 1202.4, 396.2, 20, 1208.2, 391.4, 37.5, 1216.7, 387.3, 53.2, 1228.5, 384.1, 59.7, 1236.1, 383], 'u:sw_clutch': [450, 654, 704, 476.3, 654.7, 690.9, 512.1, 654.2, 675.1, 529.8, 650.3, 667.9, 538.1, 646.3, 664.7, 545, 640, 662], 'u:sw_neutral': [-120, 846, 440, -126, 880, 440, -122, 920, 438, -112, 945, 435, -95, 950, 432, -85, 936, 431], 'u:sw_ps': [80, -366, 682, 99, -352, 662, 118, -335, 646, 128, -310, 639, 131, -280, 637, 131, -250, 634, 133, -228, 626, 142, -205, 614, 155, -172, 599, 170, -136.6, 581.3], 'u:pump': [150, 1933, 645, 149, 1943, 647.5, 144, 1965, 650.5, 138, 1985, 652.5, 133.5, 2005, 654, 129.5, 2022, 655, 128.5, 2036, 654], 'u:fan1': [80, -366, 682, 126.6, -362.2, 679.8, 172.7, -360.3, 677.6, 251.5, -362.4, 673], 'u:fan2': [-314, -338, 664, -280.3, -315.8, 641.6, -270.3, -307.4, 633.2, -251.5, -299.5, 623.5, -237.5, -287.5, 609.8, -216.4, -274.8, 591, -207.9, -273.4, 591.2, -200.4, -272.1, 590.2, -192.9, -272.1, 591.8, -184.7, -277.6, 585], 'u:cfan2r': [-314, -338, 664, -325, -352, 652, -345, -362, 634, -359, -362, 625, -362, -357, 630], 'u:acr': [-314, -338, 664, -330, -345, 650, -350, -343, 632, -361, -333, 624, -362, -325, 630], 'u:blower': [-380, 673, 700, -413.6, 665.9, 651.5, -436.8, 662.7, 619.6, -466.4, 658.7, 580.1, -496.3, 651.9, 541.2, -513.8, 643.8, 518.7, -524.8, 635.3, 504.7, -533, 622, 470, -536, 603, 436, -534, 575, 420, -531, 553.5, 416.5], 'u:blres': [-380, 673, 700, -407.9, 637.1, 602.7, -418.4, 614.0, 564.3, -428.8, 589.1, 527.3, -439.8, 562.4, 492.3, -451, 534.2, 458.8], 'u:hvac': [131.0, 692.0, 671.0, 91.4, 709.3, 681.8, 83.1, 721.6, 688.6, 80.8, 726.0, 690.0, 76.8, 735.5, 690.8, 73.7, 744.9, 688.4, 70.5, 758.3, 682.7, 68.4, 771.2, 675.8, 67.3, 782.9, 667.0, 67.0, 790.0, 659.9, 67.0, 796.5, 651.9, 67.2, 805.3, 638.4, 67.7, 813.2, 623.6, 68.5, 823.2, 602.8], 'u:acps': [-314, -338, 664, -339.7, -322.2, 628.5, -356.1, -314.6, 607.2, -367.5, -313.8, 592.8, -373, -317, 586], 'u:acth': [-380, 673, 700, -358.4, 655.7, 707.9, -330.5, 631.7, 718.8, -317.6, 617.9, 722.1, -307.1, 602, 721], 'u:clutch': [505, -335, 531, 438.6, -287.1, 528.5, 428.2, -280.1, 517.9, 420.3, -272.6, 511.3, 385, -238.4, 499.8, 348.3, -205, 476.5, 344.1, -202.5, 473.5, 298, -204.4, 437.8, 256.1, -162.3, 392.5], 'u:hlr': [626, 310, 753, 622, 308.3, 746.5, 610.6, 297.4, 729.2, 597.9, 285.1, 713.9, 589, 279.2, 702.5, 575.8, 266.3, 688.1, 573.4, 262.1, 682, 574.6, 257.4, 676, 574.6, 257.4, 688], 'u:tnsr': [626, 310, 753, 607.8, 284.8, 727.8, 574.6, 222.4, 706], 'u:hornr': [626, 310, 753, 596.3, 300.4, 717.2, 574.6, 292.4, 688], 'u:combo': [262, 775, 578, 319.3, 816.5, 636.6, 326.2, 824.6, 641.9, 358.8, 868.3, 655.4, 388.8, 911.8, 669], 'u:head_l': [505, -335, 531, 496.2, -289.8, 545.9, 492.5, -275.5, 551.2, 490.7, -269.4, 555.9, 490, -274.5, 568.2, 490, -268.3, 582.7, 490, -269.7, 590.2, 487.5, -279.9, 601.9, 475.7, -307.3, 617.4, 466.7, -316.3, 637.5, 456.3, -326.7, 656.1, 454.2, -328.8, 663.4, 452.8, -329, 679.1, 446.4, -329, 693.5, 446.3, -329.2, 709.3, 448, -330, 717, 460, -318, 718, 480, -306.5, 709, 496, -306, 700, 500, -314, 697], 'u:head_r': [-500, -430, 508, -506.7, -422.8, 518.2, -509.6, -421.7, 522.4, -508.2, -416.8, 527.4, -495.1, -364, 536.4, -483.7, -299.8, 539.1, -481.5, -288.3, 552, -479.7, -281.4, 566.7, -477.7, -276, 593.7, -478.1, -277.3, 599.3, -481.9, -293.6, 628, -485.8, -302.4, 647, -490.9, -308.5, 666.5, -500, -314, 696.2], 'u:ret_l': [505, -335, 531, 495.2, -297.6, 540.5, 487.2, -280.4, 563.7, 480, -278.7, 596, 467.7, -269.4, 631.8, 459.3, -260, 666.3, 449.7, -247.9, 688.5, 448, -246.5, 693.6, 446.2, -249.2, 698.1], 'u:ret_r': [-314, -338, 664, -344.1, -304.2, 680.7, -379.4, -290.8, 691.5, -410.5, -273, 700.3, -443.3, -250.6, 700.2, -447.8, -249.2, 698.1], 'u:fogsw': [566, 822, 635, 514.1, 805.4, 623.6, 487.5, 799, 618.7, 469.4, 798.1, 614.8, 460.6, 799.8, 612.5, 452.9, 804.1, 609.7], 'u:fog_l': [470, -560, 470, 460.5, -585.3, 438.5, 456.6, -588.5, 434.9, 449, -588.3, 427.6, 436.7, -587.6, 419.7, 419, -589.1, 410.4, 352.6, -592.2, 385.7, 292.5, -586.3, 358.7, 234.2, -582.2, 341.9], 'u:fog_r': [-470, -560, 470, -460.7, -585.3, 436.1, -456, -588.5, 431.9, -451.6, -588.6, 427.6, -410.5, -589.6, 417.5, -374.2, -589.6, 405.2, -339.6, -588.6, 388.3, -286.8, -583.6, 359.4, -234.2, -582.2, 341.9], 'u:rhr': [450, 654, 704, 450, 652, 680, 450, 650, 650, 450, 650, 638], 'u:lidsw': [131, 692, 671, 110.1, 704.1, 679.8, 95.5, 710, 684.5, 84.7, 720.7, 688.7, 68.1, 743.7, 688.6, 39.8, 776.5, 682, 11, 809.1, 679.5, 6.9, 813.1, 682.1, 6.5, 816.4, 686.6, -0.9, 830.6, 724.6], 'u:front_l': [470, -560, 470, 497.6, -555.5, 461.2, 505, -558.6, 463.6], 'u:front_r': [-470, -560, 470, -497.6, -555.5, 461.2, -505, -558.6, 463.6], 'u:fm_l': [505, -335, 531, 549.6, -396.5, 528.5, 552.5, -401.5, 525.3, 555.5, -402, 515.9, 559, -403.5, 512, 592.8, -419.3, 482.2, 621.5, -436.1, 463.4, 653.1, -452.9, 449.8], 'u:fm_r': [-500, -430, 508, -541.8, -435.7, 486.4, -576.3, -440.5, 471.2, -611.8, -445.8, 459, -648.2, -451.9, 450.3], 'u:tail_l': [580, 2797, 582, 573, 2799, 599, 556, 2802, 613, 532, 2803, 622, 512, 2800, 628, 500, 2798, 637, 493.9, 2800.2, 645.9], 'u:tail_r': [-575, 2815, 580, -572, 2815, 594, -557, 2815, 607, -533, 2814.5, 619, -513, 2811, 628, -500.5, 2806, 637, -493.9, 2802, 645.9], 'u:rm_l': [580.0, 2797.0, 582.0, 598.4, 2788.7, 554.9, 604.6, 2783.1, 545.9, 610.2, 2779.4, 537.0, 635.7, 2752.4, 500.4, 664.6, 2720.4, 458.7], 'u:rm_r': [-575, 2815, 580, -597, 2806, 571, -609, 2793, 555, -609, 2780, 543, -606.1, 2774, 534.5, -633.1, 2749.5, 499.6, -664.6, 2720.4, 458.7], 'u:lp_l': [0, 2910, 585, 63.6, 2918.5, 601.1, 169.5, 2939.9, 636, 217.2, 2959.1, 651.2, 262.5, 2986.6, 663.9], 'u:lp_r': [0, 2910, 585, -42.6, 2914.2, 596.5, -68.4, 2918.8, 603.9, -88.3, 2924.6, 610.3, -117, 2936.3, 620.9, -168.7, 2939.3, 637.5, -221.6, 2961.7, 653, -262.5, 2986.6, 663.9], 'u:dimmer': [566, 822, 635, 545.3, 794.5, 634.1, 532.5, 783.3, 634.5], 'u:flasher': [450, 654, 704, 486.3, 680.3, 689.1, 499.1, 689.6, 679], 'u:sw_brk': [450, 654, 704, 423, 653.2, 676.8, 410, 647, 664.5], 'u:hbl': [40, 2870, 768, 6.7, 2852.7, 769.7, 0, 2855.8, 771.9], 'u:sw_bup': [-120, 846, 440, -50, 800, 441, -15, 790, 443, 30, 790, 443, 75, 830, 443, 112, 880, 445, 115, 925, 440, 104, 928, 430, 104, 916, 428], 'u:clock': [262, 775, 578, 304.7, 844.5, 600.6, 334.8, 890, 612, 346, 914, 622, 351, 922, 642, 351, 922, 656, 350, 917.3, 669.6], 'u:horn': [-60, -595, 455, -76.2, -576.8, 469.5, -101.6, -547.2, 496.4, -118.8, -530.3, 511.4, -140.3, -515.3, 522.1, -157.6, -508, 523.9], 'u:cluster': [400, 724, 748, 411, 726, 767, 424, 725, 786], 'u:egrv': [-464, 45, 672, -468, 34, 676, -471, 22, 692, -475, 11, 703, -483, 5, 708], 'u:egrt': [-464, 45, 672, -468, 30, 674, -471, 16, 690, -478, 7, 699, -489, 1, 701], 'u:boost': [-464, 45, 672, -468, 44, 676, -472, 40, 692, -483, 33, 703, -508, 24, 708], 'u:cluster2': [400, 724, 748, 378, 725, 757, 345, 726, 765, 305, 728, 772, 285, 727, 779, 276, 725, 786], 'u:sw_bf': [626, 310, 753, 622.6, 306.3, 747.1, 603.1, 292.7, 727, 580.5, 270.6, 704.3, 553, 243.4, 678.1, 547.2, 239.1, 675.4, 532, 237, 674.8, 516.9, 239, 676.8, 506.2, 239, 682.2], 'u:sw_pb': [-65.5, 1225, 464, -66.6, 1221.5, 455.8, -66.5, 1217.5, 452.5, -64, 1214, 451.5, -59, 1212.3, 451.6, -50, 1212, 451.9, 0, 1212, 451.9, 34, 1212, 451.7, 41, 1212, 451.2, 53, 1211.5, 451.2, 62, 1208.5, 452.2, 76, 1201, 453, 88, 1189.5, 453, 100, 1178.5, 452, 110, 1173, 449.5, 120, 1177, 444.5, 131, 1179.5, 435.5, 141, 1181, 424, 146.5, 1188, 414, 144, 1192, 409, 138, 1193, 412.4], 'u:temps': [-150, 253, 743, -143, 268, 738, -137, 282, 724, -134, 294, 706, -131, 301, 690, -118, 303, 668, -103.3, 303.3, 653.4, -71.2, 312.4, 614.2], 'u:sw_oil': [-250, 187, 410, -221.8, 158.2, 435.8, -203.3, 140.1, 449.3, -183.5, 122.1, 459.1, -153.8, 97.9, 467.8, -145.9, 92, 473.8], 'u:warn': [450, 654, 704, 486, 667.5, 699.1, 521.8, 680.8, 693.3, 538.4, 687, 685.6, 545, 689.5, 679], 'u:wiper': [-400, 367, 700, -381.3, 354.8, 719.9, -357.8, 338.8, 747.9, -348.7, 330.3, 763.4, -346, 325.8, 771.9, -347, 321.2, 780.5], 'u:washer': [470, -560, 470, 467.3, -530.8, 444.2, 464.9, -493.6, 412.7, 467.4, -474.2, 391, 472.4, -465, 374.6], 'u:washlev': [470, -560, 470, 477.7, -532.1, 476, 487, -495.5, 487.2, 497.8, -459, 497.5, 505.2, -440.9, 499.5, 509.7, -432.2, 498.9, 514.9, -424.2, 496.7, 520.8, -417.8, 492.2], 'u:winsw': [-62, 1380, 468, -55, 1393.8, 471, -45.3, 1406.4, 474.3, -33.2, 1414.8, 474.1, -10.4, 1427.4, 472.5], 'u:win_l': [744, 872, 640, 749, 901.7, 664.3, 754.9, 936.9, 696.8, 762.4, 979.9, 734.9, 765.7, 996.2, 744.6, 768, 1005.2, 744.2], 'u:win_r': [-744, 872, 640, -749, 901.7, 664.3, -754.9, 936.9, 696.8, -762.4, 979.9, 734.9, -765.7, 996.2, 744.6, -768, 1005.2, 744.2], 'u:mirsw': [566, 822, 635, 424.8, 797.9, 635.8, 354.3, 788.9, 637.3, 319.4, 786.4, 639.2, 284.8, 785.7, 641.8, 216, 789, 647.3], 'u:mirl': [744, 872, 640, 716.9, 954.7, 646.4, 709.6, 992, 650.5, 724, 1013, 655, 730, 1032, 660, 734, 1060, 662, 732, 1085, 662, 724, 1101, 660, 718, 1108, 668], 'u:mirr': [-744, 872, 640, -716.9, 954.7, 646.4, -709.6, 992, 650.5, -724, 1013, 655, -730, 1032, 660, -734, 1060, 662, -732, 1085, 662, -724, 1101, 660, -718, 1108, 668], 'u:spkl': [746, 815, 448, 744, 800, 420, 742, 785, 392, 735, 773, 376, 721, 770, 372], 'u:spkr': [-746, 815, 448, -744, 800, 420, -742, 785, 392, -735, 773, 376, -721, 770, 372], 'u:radio': [96, 751, 556, 45, 752.5, 536.1, 10.7, 758.8, 521.7, -15.4, 769.4, 504.5, -42.6, 786.5, 480.3], 'u:lighter': [96, 751, 556, 122.2, 759.7, 583.1, 157, 788.1, 647.2], 'u:dome': [130, 1118, 1172, 78.9, 1104.5, 1180.9, 62, 1100, 1178], 'u:door_l': [528, 1841, 578, 530.6, 1855.2, 560.4, 531.1, 1857.4, 554, 531.8, 1854.1, 547.5, 544.4, 1835.9, 532.1, 559.9, 1823.9, 514.8, 567.1, 1821.1, 507.5, 596.7, 1815.6, 511.4, 621.9, 1812.7, 511.8, 641.4, 1809.6, 509.1, 659.9, 1805, 504.4, 663.6, 1806.8, 500], 'u:door_r': [-592, 1752.8, 430, -615.2, 1762.9, 440.1, -631.1, 1771.1, 453.2, -651.8, 1783.5, 482.1, -663.6, 1806.8, 500], 'u:sw_belt': [276, 1432, 216.5, 277, 1455, 215, 277.5, 1480, 214.5, 277.5, 1540, 213.5, 275, 1565, 212.5, 262, 1588, 212, 238, 1606, 212.5, 214, 1617, 215, 207, 1621.5, 221, 202.5, 1626.5, 231, 201.5, 1631, 245, 206, 1635, 265, 220, 1637, 285, 226, 1632, 291, 217.2, 1625.8, 291], 'u:trunkl': [-520, 2512, 690, -474, 2521, 701, -439, 2493, 716, -405, 2463, 729, -378, 2456, 739, -356, 2455.5, 745, -310, 2455.5, 753, -200, 2455.5, 768, -155, 2456, 780, -142, 2459, 796, -137, 2468, 813, -130, 2490, 826, -116, 2508, 834, -106, 2513, 837, -100, 2509.7, 833.7], 'u:sw_trk': [0, 2910, 585, -13.8, 2898.2, 625.0, -27.2, 2889.2, 664.5, -40.2, 2884.5, 703.3, -56, 2882.7, 750.3], 'u:antenna': [-520, 2512, 690, -543.7, 2495.6, 669.6, -556.1, 2487.5, 664, -573.6, 2481.3, 653.6, -604.9, 2473, 638], 'u:defr': [0, 2910, 585, -65.9, 2913.0, 570.6, -132, 2916, 560], 'u:sw_def': [566, 822, 635, 523.3, 804.8, 640.7, 511.7, 803.8, 644.2, 467.9, 811.8, 658.8], 'u:absu': [-460, 1670, 260, -405, 1682, 274.4], 'u:abssfl': [626, 190, 753, 599, 195.3, 723.1, 572.6, 203.7, 692.2, 572.4, 204.7, 681.3, 573, 163, 625, 576, 110, 608, 578, 82, 590, 579, 71, 574], 'u:abssfr': [-626, 200, 753.6, -615.1, 187.3, 745.4, -595.2, 187.8, 690, -592.2, 196.1, 659.9, -585, 163, 628, -578, 110, 608, -578, 82, 590, -579, 71, 574], 'u:abssrl': [600, 2120, 755, 577.4, 2137, 710, 540, 2130, 674, 503, 2130, 636, 462, 2104, 592, 440, 2090.5, 552, 436, 2094, 516], 'u:abssrr': [-544.4, 2125.4, 710.5, -540, 2130, 674, -503, 2130, 636, -462, 2104, 592, -440, 2090.5, 552, -436, 2094, 516], 'u:bagu': [45, 728, 631, 11, 739.9, 640.3, 2.3, 743, 641.4, -6.3, 746, 640], 'u:bagp': [-555, 690, 700, -531.2, 723.8, 679.1, -517.7, 742.3, 675.3, -505.7, 770, 651.3], 'u:crzsw': [566, 822, 635, 580.4, 797.7, 634.1, 592.4, 783.5, 634.5], 'u:cruise': [555, 690, 678, 535, 684, 672, 500, 681, 668, 470, 688, 672, 448, 705, 674, 441, 722, 676, 440, 736, 676], 'u:crzact': [566, -228, 611, 565.1, -209.6, 625.4, 565.1, -198.7, 636.7, 565, -195, 643.5, 563.9, -192.9, 650.9, 560.9, -189.7, 657.4, 547.4, -168.1, 686.9, 543.4, -160.3, 708.5, 527.1, -142, 727.8, 525.4, -150.2, 719.2], 'u:dlc': [626, 190, 753, 584.5, 199.8, 737.2, 559.5, 209.5, 732.6, 528.4, 220, 730], 'u:dlc2': [96, 751, 556, 162.6, 756.3, 496.9, 169.9, 756.7, 488.0, 177.1, 758.6, 477.7, 223.1, 786, 439.2], 'g:1': [610, 365, 722, 614, 365, 712], 'g:2': [450, 654, 704, 451.3, 635.1, 699.1, 452.5, 606.1, 694.8, 453.6, 567.1, 691.8, 455.1, 518.3, 689.4, 458.3, 469.7, 684.4, 460.7, 450.8, 680.1, 464.5, 433.1, 672.7, 470.7, 420, 659.9], 'g:3': [-314, -338, 664, -339.6, -366.1, 644, -349.5, -372.9, 643.6, -358.3, -386.4, 654.4], 'g:4': [-555.0, 690.0, 700.0, -551.1, 637.3, 691.4, -546.3, 590.4, 686.0, -541.8, 561.1, 683.3, -532.9, 514.8, 679.2, -522.7, 458.3, 674.9, -517.8, 420.0, 672.9], 'g:6': [-150, 253, 743, -157, 247, 737, -165, 242.5, 728, -176, 243, 709, -185, 254, 680, -196.6, 269.5, 641.7], 'g:8': [566, 822, 635, 599.4, 812.9, 624.4, 607.2, 809.6, 621.2, 613, 804.8, 616.2], 'g:9': [0, 2910, 585, 31.9, 2915.8, 613.7, 43.8, 2921, 625.1], 'g:10': [600, 2120, 755, 597.3, 2144.5, 740.5, 599.2, 2160.9, 731.3], 'g:11': [-592, 1752.8, 430, -602, 1747.4, 435]}
if YEAR < 1996: f90 = os.path.join(HERE, 'electric_1990.py'); exec(compile(open(f90).read(), f90, 'exec'))          # changes the tables above and gives the pieces that only those years have
if YEAR == 1997:                                                  # what Mazda's 1997 terminal table has other than the 1996 one (viewer/pins.json)
    for i_ in ('in_1c', 'in_1j'): EL.pop(i_); UNITS['ecu']['parts'].remove(i_)          # no wire on 1C and 1J
    EL['o2r']['b'] = 'P4Z'; EL['d_4z'] = dict(id='d_4z', name='ECU 4Z: rear oxygen sensor heater', type='drv', a='P4Z', b='G', sys='engine', pin='4Z', amp=None, info=''); UNITS['ecu']['parts'].append('d_4z'); NETS['P4Z'] = ['Rear oxygen sensor heater', 'V']
    D_['parts'][:] = [e for e in D_['parts'] if e['id'] in EL] + [EL['d_4z']]; NT['P4Z'] = 'The ground side of the rear oxygen sensor’s heater. The ECU closes it above 70 °C coolant; on a 1996 car it is grounded in the harness.'; NT['P1C'] = 'Not used on a 1997 car with a manual gearbox: the wire to the ECU is gone.'
    f90 = open(os.path.join(HERE, 'electric_1990.py')).read(); exec(f90[f90.index('_ids = {}'):f90.index('def write_year')])          # a wire in the same harness keeps its number
    c97 = {'3C': 'L/R', '4E': 'G/O', '4H': 'G/B'}; SIG[:] = [(k, c97.get(k, c), u, t.replace('The 1997 car has other colours here.', 'The 1996 car has other colours here.')) for k, c, u, t in SIG]
NB = YEAR > 1997                                                  # second generation: its own wires, plugs, boxes and runs
if NB: fnb = os.path.join(HERE, 'electric_nb.py'); exec(compile(open(fnb).read(), fnb, 'exec'))
NODES, EDGES, ADJ = {}, [], {}
way = lambda k: np.array(smooth_path([tuple(x / 1000 for x in WAY[k][i:i + 3]) for i in range(0, len(WAY[k]), 3)], 5)) if k in WAY else None      # points in millimetres
class Edge: pass
def frames(p):
    """Tangents and a frame that turns as little as possible along the points p (n,3)."""
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t[0], (0, 0, 1) if abs(t[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); U = [u]
    for i in range(1, len(p)): u = U[-1] - t[i] * np.dot(U[-1], t[i]); U.append(u / np.linalg.norm(u))
    U = np.array(U); return t, U, np.cross(t, U)
def resample(p, step=.012):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(math.ceil(d[-1] / step)) + 1); s = np.linspace(0, d[-1], n); return np.c_[[np.interp(s, d, p[:, i]) for i in range(3)]].T
def fit_ends(c, A, B):
    """A stored way whose ends have moved a little: the last points that would make it turn back are dropped, then it runs on to the new ends."""
    A, B = np.array(tuple(A), float), np.array(tuple(B), float)
    for E in (B, A):
        c = c[:-1]
        while len(c) > 2 and np.linalg.norm(c[-1] - E) < .06 and (np.linalg.norm(c[-1] - E) < .006 or np.dot(c[-1] - c[-2], E - c[-1]) < .6 * np.linalg.norm(c[-1] - c[-2]) * np.linalg.norm(E - c[-1])): c = c[:-1]
        c = np.vstack([c, E])[::-1]
    c = resample(c, .010); n = len(c)
    if n > 5:
        near = np.minimum(np.arange(n), np.arange(n)[::-1]) < 6
        for _ in range(2): q = c.copy(); q[1:-1] = c[1:-1] * .5 + (c[:-2] + c[2:]) * .25; c = np.where(near[:, None], q, c)
    return c
def add_run(sec, clip, pts, cover=None, leg=None):
    for n, *p in pts:
        if n and n not in NODES: NODES[n] = np.array([x / 1000 for x in WAY['n:' + n]] if 'n:' + n in WAY else p, float)
    c = [NODES[n] if n else np.array(p, float) for n, *p in pts]; sm = np.array(smooth_path([tuple(q) for q in c], 10)); k = 10 if len(c) > 2 else 1
    at = [(i, n) for i, (n, *_) in enumerate(pts) if n]; t, u, w = frames(sm)
    for (i, a), (j, b) in zip(at, at[1:]):
        e = Edge(); e.sec, e.clip, e.a, e.b, e.leg = sec, V(clip) if clip else None, a, b, leg; q = sm[i * k:j * k + 1]; e.p = resample(q); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s = np.linspace(0, d[-1], len(e.p))
        f = lambda m: (lambda r: r / np.linalg.norm(r, axis=1)[:, None])(np.c_[[np.interp(s, d, m[i * k:j * k + 1, x]) for x in range(3)]].T)
        e.t, e.u = f(t), f(u); e.w = np.cross(e.t, e.u); e.s = s; e.len = d[-1]; e.nets = []; e.fix = f'{sec}:{a}-{b}' in WAY
        if e.fix: e.p = resample(way(f'{sec}:{a}-{b}')); e.p[0], e.p[-1] = NODES[a], NODES[b]; e.t, e.u, e.w = frames(e.p); e.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e.p, axis=0), axis=1))]; e.len = float(e.s[-1])
        e.i = len(EDGES); EDGES.append(e); ADJ.setdefault(a, []).append(e); ADJ.setdefault(b, []).append(e)
for r in RUNS: add_run(*r)

# ================================================================ where the plugs sit: on the built pieces of the other systems
WMAT = lambda c: 'wire_' + c
def records_of(s, year=YEAR):
    """The records of a system for a model year (as in check.py)."""
    d = os.path.join(HERE, '../info'); r = dict(json.load(open(os.path.join(d, s + '.json')))['parts'])
    for f in sorted(x for x in os.listdir(d) if x.startswith(s + '.') and x.endswith('.json') and x != s + '.json') if year < 1996 or year > 1997 else ():
        e = json.load(open(os.path.join(d, f)))
        if e['years'][0] <= year <= e['years'][1]: [r.pop(k, 0) for k in e.get('drop', [])]; r.update(e.get('parts', {}))
    return r
def find_ends():
    keep = os.path.join(OUT, '.electric_ends.json'); old = json.load(open(keep)) if os.path.exists(keep) else {}; new_ = {}; want = {}
    for f in sorted(glob.glob(os.path.join(OUT, '[a-z]*.json'))):
        s = os.path.basename(f)[:-5]; inf = os.path.join(HERE, '../info', s + '.json')
        if s == 'electric' or not os.path.exists(inf): continue
        try: box_, rec = json.load(open(f)), records_of(s)
        except Exception: continue
        for u, d in UNITS.items():
            if d.get('own') or d.get('rel') or d.get('fix'): continue
            for k, r in rec.items():
                if k not in box_: continue
                m = d.get('match'); hit = bool(m and re.search(m, k)) or (not m and set(r.get('wire', [])) & set(d['parts']))
                if not hit: continue
                b = box_[k]; lo, hi = V(b['min']), V(b['max']); c = (lo + hi) / 2; dist = (c - d['pos']).length
                score = dist + (0 if re.search(r'plug|conn|socket|terminal|holder', k) else .15) + (.25 if re.search(r'bulb|filament|needle|lens|coil$|brush|armature|magnet|winding|spring|bolt|nut|glass|rotor|shaft|wiper|fan_[lr]$', k) else 0) + (hi - lo).length * .3
                if dist < d.get('far', .45) and (u not in want or score < want[u][0]): want[u] = (score, s, k, os.path.getmtime(os.path.join(OUT, s + '.glb')), list(c), list((hi - lo) / 2))
    need = {}
    for u, (sc, s, k, t, c, h) in want.items():
        key = [s, k, t, [round(x, 4) for x in (*UNITS[u]['pos'], *UNITS[u]['n'])]]
        if old.get(u, {}).get('key') == key: new_[u] = old[u]
        else: need.setdefault(s, []).append((u, k, key, c, h))
    for s, L in need.items():
        had = set(bpy.data.objects)
        try: bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, s + '.glb'))
        except Exception as e: print('cannot read', s, e); continue
        objs = {o.name: o for o in set(bpy.data.objects) - had}; bpy.context.view_layer.update()
        for u, k, key, c, h in L:
            n = UNITS[u]['n']; c = V(c); p = None; o = objs.get(k)
            if o and o.type == 'MESH':
                T = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons]); far = V(h).length + .05
                p = T.ray_cast(c + n * far, -n, 2 * far)[0]
                if p is None: q = T.find_nearest(c + n * V(h).length); p = q[0]
            if p is None: p = c + n * min(abs(h[i] / n[i]) if abs(n[i]) > 1e-3 else 9 for i in range(3))
            new_[u] = {'key': key, 'p': [round(x, 5) for x in p]}
        for o in objs.values(): bpy.data.objects.remove(o)
        json.dump({**old, **new_}, open(keep, 'w'))          # kept after each system: a run cut short is not lost
    json.dump(new_, open(keep, 'w')); return new_
ENDS = find_ends()
for u, d in UNITS.items():
    if u in ENDS: d['pos'] = V(ENDS[u]['p']); d['on'] = ENDS[u]['key'][1]; d['pos'] = d['pos'] + V(d.get('shift', (0, 0, 0)))
    d['node'] = min(d.get('alt', (d['node'],)), key=lambda q: (V(NODES[q]) - d['pos']).length)
    if d.get('fix'): d['on'] = d['fix']
    if d.get('rel'): M = RPOS[d['rel']]; d['pos'] = LV(M, 0, 0, -.0008); d['n'] = -(M.to_3x3() @ Z)          # the relay sits down on its socket
print('plugs on built pieces:', len(ENDS), 'on estimated places:', sorted(u for u, d in UNITS.items() if not d.get('own') and not d.get('rel') and not d.get('fix') and u not in ENDS))

# ================================================================ battery
def battery():
    M = BATT; L, W, H = .236, .126, .160; g = 'Battery'; src = 'Mazda parts catalogue 1990: battery S46A24L(S)'; w = .0025
    b = lambda c, s, m, r=.001: put(M, box(c, s, m, r, 2))[0]
    P('el_batt_case', put(M, shell_box((0, 0, H / 2 - .008), (W, L, H - .016), w, 'grey_plastic', .006, 2, 1), *[box((0, -L / 2 + k * L / 6, H / 2 - .010), (W - .004, .002, H - .024), 'black_plastic', 0) for k in range(1, 6)]), 'Battery case', g, 'The plastic box of the battery, with five walls that make six cells.', 'Each of the six cells gives about 2.1 volts; in line they make 12.6 volts. The battery stands in the boot, on the right, to put weight on the rear wheels and to keep it cool.', (0, 0, 1), 5, near=['el_batt_tray', 'el_batt_lid'],
      specs=[['Type', 'S46A24L(S)', 'Mazda parts catalogue, section 1850 (1990-92 cars)'], ['Size', '235 x 125 x 160 mm', 'retailer data for the Panasonic original']], fails='A cracked case leaks acid onto the boot floor, which then rusts from inside.')
    zc = .067
    for k in range(6):
        y = -L / 2 + (k + .5) * L / 6; o = []
        for i in range(9):
            yy = y + (i - 4) * .0036; pos_ = (i % 2) != (k % 2); o += [box((0, yy, zc), (W - .012, .0014, .108), 'steel_dark' if pos_ else 'cast_alu', 0), box((.030 if pos_ else -.030, yy, zc + .058), (.012, .0014, .012), 'cast_alu', 0)]
            if i < 8: o.append(box((0, yy + .0018, zc), (W - .010, .0010, .112), 'white_plastic', 0))
        o += [box((sx * .030, y, zc + .066), (.016, .032, .006), 'cast_alu', .001, 1) for sx in (-1, 1)]
        P(f'el_batt_cell_{k + 1}', put(M, *o), f'Battery cell {k + 1}', g, 'A stack of lead plates: brown positive ones, grey negative ones, and glass mat between them.', 'The plates react with the sulphuric acid held in the mats. Discharging turns both kinds of plate into lead sulphate, and charging turns them back. The lead bars on top join the plates of one kind and lead to the next cell.', (0, 0, 1), 7, near=['el_batt_case'], fails='A battery left empty grows hard sulphate crystals on its plates and never gets its full power back.')
    P('el_batt_lid', put(M, box((0, 0, H - .008), (W + .002, L + .002, .016), 'black_plastic', .004, 3), *[box((0, sy * .052, H + .005), (.034, .080, .012), 'black_plastic', .003, 2) for sy in (-1, 1)], txt('12 V', (0, 0, H + .0002), .014), txt('+', (.030, -.060, H + .0002), .022, m='wire_R'), txt('-', (.030, .060, H + .0002), .022)), 'Battery cover with vents', g, 'The welded top of the battery, with two vent covers.', 'Gas that forms while charging collects under the two raised covers and leaves through hoses, not into the boot. That is why this car needs a battery with vent connections.', (0, 0, 1), 4, near=['el_batt_vent', 'el_batt_case'], fails='A normal battery without vent hoses fills the boot with explosive gas and acid mist.')
    for s, sy, n in (('pos', -1, 'plus'), ('neg', 1, 'minus')):
        P(f'el_batt_post_{s}', put(M, lathe([(0, 0), (0, .011), (.003, .011), (.003, .0088), (.019, .0079), (.020, .007), (.020, 0)], (.030, sy * .085, H), (0, 0, 1), 28, 'cast_alu')), f'Battery post, {n}', g, f'The {n} pole of the battery, cast from lead.', 'The cable clamp grips the tapered post. The plus post is a little thicker than the minus post, so that the clamps cannot be swapped by accident.', (0, 0, 1), 4, near=[f'el_batt_clamp_{s}'])
        c = [V((.030, sy * .085, H + .010))]; P(f'el_batt_clamp_{s}', put(M, ring(c[0], (0, 0, 1), .0135, .0088, .012, 'brass', 28), box((.030, sy * .085 + sy * .016, H + .010), (.012, .012, .011), 'brass', .001, 1), *[bolt((.038, sy * .085 + sy * .017, H + .010), (1, 0, 0), .006, .018)]), f'Battery clamp, {n}', g, f'Clamps the {n} cable to the battery.', 'A 10 mm nut pulls the clamp tight round the post. Take the minus clamp off first and put it on last: then a spanner that touches the body cannot make a short circuit.', (0, 0, 1), 2 if s == 'neg' else 3, near=[f'el_batt_post_{s}'], fails='White or green crust on the clamp costs voltage; the starter only clicks.')
    P('el_batt_cover_pos', put(M, shell_box((.030, -.090, H + .014), (.036, .044, .026), .0015, 'wire_R', .004, 2, -1)), 'Cover of the plus clamp', g, 'A soft cap over the plus clamp.', 'It keeps tools and luggage away from the plus pole, which is always live and has no fuse in front of it. Lift it to put on a charger or a jump lead.', (0, 0, 1), 1, near=['el_batt_clamp_pos'])
    P('el_batt_tray', put(M, shell_box((0, 0, .004), (W + .018, L + .018, .026), .0022, 'black_plastic', .006, 2, 1)), 'Battery tray', g, 'A plastic tray under the battery.', 'It catches acid before that reaches the painted floor of the boot. Rinse it with water and baking soda if it is white with crust.', (0, 0, 1), 6, near=['el_batt_case'])
    P('el_batt_holddown', put(M, tube(fillet_path([(-.080, 0, H - .010), (-.074, 0, H + .008), (.066, 0, H + .008), (.078, 0, H + .008)], .006, 5), .003, 'zinc', 10), box((0, 0, H + .003), (.080, .022, .005), 'black_plastic', .001, 1), tube([(.074, 0, H + .020), (.074, 0, .030), (.068, 0, .020), (.060, 0, .020)], .003, 'zinc', 10), nut((.074, 0, H + .012), (0, 0, 1), .006)), 'Battery hold-down', g, 'A rod across the battery and a long hooked bolt.', 'The rod hooks into the body on one side; the nut on the long bolt pulls it down onto the battery. In a crash or on a bad road the battery must not move.', (0, 0, 1), 3, near=['el_batt_lid'], specs=[['Nut', 'M6', 'Mazda parts catalogue 99940-0603']])
    h = [(.010, -.090, H + .006), (.034, -.094, H + .010), (.062, -.095, H + .002), (.072, -.086, H - .025), (.072, -.045, H - .080), (.072, 0, H - .100)]; k = [(x, -y, z) for x, y, z in h]; P('el_batt_vent', put(M, tube(smooth_path(h, 8), .0035, 'hose', 10), tube(smooth_path(k, 8), .0035, 'hose', 10), tube(smooth_path([(.072, 0, H - .100), (.074, .004, .030), (.079, .016, .008), (.082, .026, -.014)], 8), .0035, 'hose', 10)), 'Battery vent hoses', g, 'Two thin hoses from the ends of the battery, joined to one that goes out through the floor.', 'They carry the gas of the battery to the open air under the car. Both must be connected again after a battery change.', (0, 1, 0), 2, near=['el_batt_lid'], fails='Left off, gas and acid mist rust the boot from the inside.')
    P('el_batt_bracket', put(M, plate(round_poly([(-.030, -.012), (.030, -.012), (.030, .012), (.012, .060), (-.012, .060), (-.030, .012)], .006), .002, (.0765, 0, .010), (0, 1, 0), (0, 0, 1), [(0, .046, .004)], 'black_paint'), box((.0815, 0, -.002), (.011, .060, .002), 'black_paint', .0005, 1), bolt((.0815, .018, -.001), (0, 0, 1), .005, .008), bolt((.0815, -.018, -.001), (0, 0, 1), .005, .008)), 'Battery clamp bracket', g, 'A steel angle on the boot floor beside the battery.', 'The hook of the long clamp bolt sits in its hole. Two M6 bolts hold it to the floor.', (0, 0, 1), 6, near=['el_batt_holddown'])
    a = M @ V((.030, .100, H + .010)); e = V((-.625, 2.455, .790)); p = smooth_path([a, a + V((-.022, .014, .004)), V((-.574, a.y - .010, .778)), V((-.586, a.y - .060, .780)), V((-.587, 2.610, .780)), V((-.592, 2.530, .780)), e + V((.012, .020, -.006))], 10)
    P('el_batt_cable_neg', [tube(p, .0055, WMAT('B'), 14), *eyelet(e, (1, 0, 0), .008)], 'Battery cable, minus', g, 'The short black cable from the minus post to the body.', 'The whole body of the car is the way back for the current, so one short cable is enough here. Another strap joins the engine to the body.', (0, 0, 1), 2, near=['el_batt_clamp_neg'], fails='A loose or rusty bolt here gives strange faults everywhere: weak lights, slow cranking, wrong gauges.', color='B', net='G')
def eyelet(at, n, d=.006, k=1):
    """Ring terminals under one bolt; the wires arrive from local +x of frame(at, n)."""
    M = frame(at, n); o = []
    for i in range(k): z = .0012 * i + .0008; o += [ring((0, 0, z), (0, 0, 1), d * 1.05, d * .53, .0010, 'brass', 20, .0002), box((d * 1.7, 0, z), (d * 1.6, d * .62, .0014), 'brass', .0002, 1)]
    return put(M, *o, bolt((0, 0, .0012 * k + .0004), (0, 0, 1), d, .010))
(battery_nb if NB else battery)()

# ================================================================ fuses and fuse boxes
AMPC = {10: 'wire_R', 15: 'wire_L', 20: 'wire_Y', 30: 'wire_G'}; CARC = {30: 'wire_P', 40: 'wire_G', 60: 'wire_Y', 80: 'black_plastic_gloss'}
def blade_fuse(M, a):     # 19 x 5 mm flat fuse, z up, blades down
    c = AMPC[a]; o = [box((0, 0, .0085), (.0190, .0052, .0065), c, .0008, 2), box((0, 0, .0130), (.0150, .0040, .0036), c, .0006, 2), txt(str(a), (0, 0, .01485), .0052)]
    o += [box((s * .0055, 0, .0012), (.0050, .0008, .0100), 'zinc', .0002, 1) for s in (-1, 1)]; return put(M, *o)
def link_fuse(M, a):      # square push-in fusible link, window on top
    c = CARC[a]; return put(M, shell_box((0, 0, .012), (.0125, .0200, .020), .0012, c, .0012, 2, 1), box((0, 0, .0205), (.0095, .0165, .0012), 'glass_clear', .0002, 1), tube(fillet_path([(0, -.006, .008), (0, -.006, .015), (0, 0, .0175), (0, .006, .015), (0, .006, .008)], .002, 4), .0009, 'zinc', 8), *[box((0, s * .006, .001), (.0075, .0010, .014), 'zinc', .0002, 1) for s in (-1, 1)], txt(str(a), (0, -.0125, .0135), .0048, (1, 0, 0), (0, 0, 1)))
FUSENAME = {}
def fuse_rec(fid, objs, where, cart, off):
    e = EL[fid]; n = re.sub(r'\s*fuse$', '', e['name'], flags=re.I); a = e.get('amp'); FUSENAME[fid] = n; used = [x['name'] for x in D_['parts'] if x['a'] == e['b'] and x['id'] != fid and x['type'] not in ('fuse', 'coil', 'alt', 'pinr')][:4]
    P('el_' + fid, objs, f'{n} fuse, {a} A', 'Fuses and relays', f'The {n} fuse in {where}.', f'{NT.get(e["b"], "")} The thin metal strip melts when more than {a} A flows for long, and so protects the wire behind it.', off, 3, 'photos', ['el_mfb_body' if cart == 'm' else 'el_cfb_body' if cart == 'c' else 'el_tfb_body'], wire=[fid], specs=[['Rating', f'{a} A', 'Mazda 1997 workshop manual, fuse table' if YEAR > 1995 else FUSE_SRC]],
      fails=('Blown, these go dead: ' + ', '.join(dict.fromkeys(used)) + '.' if used else 'Blown, everything behind it goes dead.') + ' A new fuse that blows at once means a short circuit; a bigger one would burn the wire.')
MF = {'f_head': (-.0390, .0245), 'f_inj': (-.0235, .0245), 'f_main': (-.0080, .0245), 'f_btn': (.0075, .0245), 'f_abs': (.0230, .0245), 'f_cfan': (.0385, .0245), 'f_adf': (.0355, -.0150), 'f_sts': (.0355, -.0300), 'f_retr': (.0060, -.0310)}
if YEAR < 1995: MF['f_bag'] = (.0355, -.0001)                       # the place above AD FAN
if YEAR < 1991: MF.pop('f_abs')
def main_box():
    M = MFB; g = 'Fuses and relays'; up = (0, 0, 1)
    b = [shell_box((0, 0, .012), (.106, .076, .040), .0020, 'black_plastic', .003, 2, -1), frame_((0, 0, -.014), (.086, .058, .014), .0018, 'black_plastic'), *[box((x, y, -.0072), (w, d, .0016), 'black_plastic', .0003, 1) for x, y, w, d in ((0, .0325, .1025, .0085), (0, -.0325, .1025, .0085), (.0465, 0, .0095, .0565), (-.0465, 0, .0095, .0565))],
        *[box((x, .0238, .0170), (.0011, .0255, .0250), 'black_plastic', .0002, 1) for x in (-.03125, -.01575, -.00025, .01525, .03075)], box((-.0003, .0105, .0170), (.0950, .0012, .0250), 'black_plastic', .0002, 1),          # dividers between the big fuses
        *sockets([(x, y + e, 0) for x, y in MF.values() if y > 0 for e in (-.006, .006)], .006, .0295, .0082), box((-.0003, .0330, .0090), (.0880, .0012, .0110), 'copper', .0002, 1), *[box((x, .0318, .0070), (.0060, .0026, .0014), 'copper', .0001, 1) for x, y in MF.values() if y > 0],          # copper bar that feeds them all
        *sockets([(x + e, y, 0) for x, y in MF.values() if y < 0 for e in (-.0055, .0055)], .010, .0300, .0050), *[box((x, y, .0325), (.0140, .0215, .003), 'black_plastic', .0008, 1) for k, (x, y) in MF.items() if y > 0], *[box((x, y, .0325), (.021, .0070, .003), 'black_plastic', .0008, 1) for k, (x, y) in MF.items() if y < 0], *([] if 'f_bag' in MF else [box((.0355, .0000, .0325), (.021, .0070, .003), 'black_plastic', .0008, 1)])]
    b += [box((s * .062, .020, .010), (.022, .018, .005), 'black_plastic', .002, 2) for s in (-1, 1)] + [bolt((s * .066, .020, .0125), (0, 0, 1), .006, .016) for s in (-1, 1)] + [box((-.050, -.041, .018), (.012, .006, .014), 'black_plastic', .001, 1)]
    P('el_mfb_body', put(M, *b), 'Main fuse block', g, 'The black box with the big fuses, on the right side of the engine bay.', 'The battery cable from the boot ends here. Copper bars inside share the current between the big fuses, and two relays sit beside them: the main relay and the relay of the radiator fan.', up, 5, 'photos', ['el_mfb_cover', 'el_loom_eng'], specs=[['Place', 'right side of the engine bay', 'Mazda 1997 workshop manual, component locations']], fails='Heat and age corrode the contacts; a brown or melted socket makes a fuse look good while its circuit is dead.')
    zt = .0793; o = []           # plan on the lid as on the 1996-97 cars: big fuses across, relays and small fuses along
    def cell(x, y, w, h, t, a='', turn=False, size=.0036):
        q = [(x + p, y + q_, zt) for p, q_ in round_poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .0015, 3)]; o.append(tube(q, .00022, 'label_white', 4, closed=True)); u, v = ((0, 1, 0), (-1, 0, 0)) if turn else ((1, 0, 0), (0, 1, 0)); V2 = V(v)
        o.append(txt(t, V((x, y, zt)) + V2 * (.0022 if a else 0), size, u, v)); a and o.append(txt(a, V((x, y, zt)) - V2 * .0024, .0052, u, v))
    for t, a, x in (('HEAD', '30A', -.0390), ('FUEL INJ', '30A', -.0235), ('MAIN', '80A', -.0080), ('BTN', '40A', .0075), ('(ABS)', '30A', .0230) if YEAR > 1994 else ('(ABS)', '60A', .0230) if YEAR > 1990 else ('/', '', .0230), ('COOLING FAN', '30A', .0385)): cell(x, .0225, .0135, .0200, t, a, True, .0036 if len(t) < 9 else .0028)
    cell(-.0355, -.0040, .024, .0135, 'FUEL INJ', size=.0046); cell(-.0030, -.0040, .024, .0135, 'COOLING FAN', size=.0036); cell(.0355, -.0010, .017, .0085, *(('/', '') if YEAR > 1994 else ('AIR BAG', '10A')), size=.008 if YEAR > 1994 else .0026); cell(.0355, -.0120, .017, .0105, '(AD FAN)', '20A', size=.0026); cell(.0355, -.0240, .017, .0105, 'ST SIGN', '10A', size=.0028); cell(.0140, -.0190, .019, .0105, 'RETRACTOR', '30A', size=.0028); o += [txt('USE THE DESIGNATED FUSES ONLY', (-.006, -.0335, zt), .0031), txt('NB11' if YEAR > 1994 else 'NA80' if YEAR > 1993 else 'NA23' if YEAR > 1990 else 'NA01', (-.0445, -.0265, zt), .0030)]
    P('el_mfb_cover', put(M, shell_box((0, 0, .0530), (.112, .082, .051), .0018, 'black_plastic', .005, 2, -1), *[box((.0590, y, .0480), (.0070, .0035, .0360), 'black_plastic', .0008, 2) for y in (-.0190, -.0135, .0135, .0190)], *[box((.0615, y, .0480), (.0020, .0085, .0360), 'black_plastic', .0006, 1) for y in (-.01625, .01625)], plate(round_poly([(-.0115, -.016), (.0115, -.016), (.0115, .012), (.0065, .012), (.0065, .006), (-.0065, .006), (-.0065, .012), (-.0115, .012)], .0008, 2), .0022, (.0592, 0, .0450), (0, 1, 0), (0, 0, 1), [[(-.004, -.010), (.004, -.010), (.004, -.002), (-.004, -.002)]], 'black_plastic', .0004), box((.0580, 0, .0385), (.0030, .0074, .0050), 'grey_plastic', .0006, 1), box((0, 0, .0786), (.100, .072, .0008), 'black_plastic_gloss', .0002, 1), *o), 'Cover of the main fuse block', g, 'The lid with the fuse plan on it.', 'Press the tab at the front and lift. The plan on the lid names every fuse and relay below it; the relay marked FUEL INJ is the main relay. Keep the lid on: splash water reaches this corner.', up, 1, 'photos', ['el_mfb_body'])
    for f, (x, y) in MF.items(): fuse_rec(f, (link_fuse if y > 0 else blade_fuse)(M @ Matrix.Translation((x, y, .033 if y > 0 else .034)), int(EL[f]['amp'])), 'the main fuse block', 'm', up)
(main_box_nb if NB else main_box)()
CF_ = {'f_room': 1, 'f_tail': 4, 'f_stop': 5, 'f_haz': 6, 'f_cig': 9, 'f_wip': 11, 'f_pw': 12, 'f_met': 15, 'f_eng': 16, 'f_htr': 17}
if YEAR < 1995: CF_['f_bagi'] = 14
def cf_at(n):
    c, r_ = (n - 1) // 8, (n - 1) % 8
    if n == 17: return .0250, .0350
    if n == 22: return .0250, -.0390
    return (-.025 + .025 * c, .0420 - .0120 * r_) if n < 17 else (.0250, .0420 - .0120 * (r_ + 1.4))
def cabin_box():
    M = CFB; g = 'Fuses and relays'; dn = tuple(M.to_3x3() @ Z)
    b = [shell_box((0, 0, -.014), (.084, .112, .040), .0020, 'black_plastic', .003, 2, -1), *[box((x, 0, -.0140), (.0012, .1070, .0360), 'black_plastic', .0002, 1) for x in (-.0125, .0125)], *sockets([(cf_at(n)[0] + e, cf_at(n)[1], 0) for n in range(1, 23) if n not in (17, 22) for e in (-.0055, .0055)], -.0170, .0035, .0050), *sockets([(.025 + e, y, 1) for y in (.035, -.039) for e in (-.006, .006)], -.0170, .0035, .0082), *[box((x, -.001, -.0185), (.0050, .092, .0012), 'copper', .0002, 1) for x in (-.0305, -.0055)]] + [box((*cf_at(n), .0068), (.0212, .0074, .003), 'black_plastic', .0008, 1) for n in range(1, 23) if n not in (17, 22)] + [box((.025, y, .0068), (.0215, .0140, .003), 'black_plastic', .0008, 1) for y in (.035, -.039)] + [box((s * .034, .064, -.020), (.016, .022, .004), 'black_plastic', .001, 1) for s in (-1, 1)] + [bolt((s * .034, .066, -.018), (0, 0, 1), .006, .012) for s in (-1, 1)]
    b += [txt(str(n), (cf_at(n)[0] - .0125, cf_at(n)[1] - .0052, .0062), .0032) for n in range(1, 17)]
    P('el_cfb_body', put(M, *b), 'Cabin fuse block', g, 'The fuse box under the left end of the dash, above the driver’s left foot.', 'It has places for 22 fuses, and this car uses ' + {10: 'ten', 11: 'eleven'}[len(CF_)] + '. The top left ones are always live; the others depend on the key. The front harness ends in the back of it.', dn, 5, 'photos', ['el_cfb_cover'], specs=[['Places', '22', 'Mazda 1997 workshop manual, connector X-04']], fails='Water from a leaking windscreen or top runs down the pillar beside it and turns its contacts green.')
    P('el_cfb_cover', put(M, shell_box((0, 0, .0170), (.088, .114, .022), .0016, 'black_plastic', .005, 2, -1), box((0, -.060, .012), (.024, .008, .008), 'black_plastic', .001, 1), box((0, 0, .0282), (.072, .098, .0006), 'label_white', 0), *[txt(FUSE_SHORT[f], (cf_at(n)[0], cf_at(n)[1] - (.0 if n < 17 else 0), .0287), .0048, m='black_plastic') for f, n in CF_.items()]), 'Cover of the cabin fuse block', g, 'The lid with the fuse plan.', 'Pull its tab to take it off. The plan shows which fuse protects what.', dn, 1, 'photos', ['el_cfb_body'])
    for f, n in CF_.items(): fuse_rec(f, put(M @ Matrix.Translation((*cf_at(n), .008)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), *link_fuse(Matrix.Identity(4), 30)) if n == 17 else blade_fuse(M @ Matrix.Translation((*cf_at(n), .0085)), int(EL[f]['amp'])), 'the cabin fuse block', 'c', dn)
FUSE_SHORT = dict(f_room='ROOM', f_tail='TAIL', f_stop='STOP', f_haz='HAZARD', f_cig='CIGAR', f_wip='WIPER', f_pw='P.WIND', f_met='METER', f_eng='ENGINE', f_htr='HEATER', f_bagi='AIR BAG'); (cabin_box_nb if NB else cabin_box)()
def trunk_box():
    M = TFB; P('el_tfb_body', put(M, shell_box((0, 0, .008), (.044, .034, .022), .0016, 'white_plastic', .002, 2, -1), box((0, 0, .008), (.040, .0012, .020), 'white_plastic', .0002, 1), *sockets([(e, y, 0) for y in (-.008, .008) for e in (-.0055, .0055)], .001, .0172, .0050), box((0, .021, .006), (.014, .010, .003), 'white_plastic', .001, 1)), 'Fuse box in the trunk', 'Fuses and relays', 'A small box with two fuses on the harness beside the battery.', 'Its two fuses hang straight on the battery cable, close to the battery, so that the long wires behind them are protected from the start.', (0, 0, 1), 4, 'photos', ['el_tfb_cover'], specs=[['Place', 'right side of the trunk', 'Mazda 1997 workshop manual, component locations']])
    P('el_tfb_cover', put(M, shell_box((0, 0, .029), (.047, .037, .024), .0014, 'natural_plastic', .003, 2, -1)), 'Cap of the trunk fuse box', 'Fuses and relays', 'The clear cap over the two fuses.', 'It pulls straight off. It keeps loose tools in the boot away from the two fuses.', (0, 0, 1), 1, 'photos', ['el_tfb_body'])
    for f, y in (('f_defog', .008), ('f_ant', -.008)): fuse_rec(f, blade_fuse(M @ Matrix.Translation((0, y, .0185)), int(EL[f]['amp'])), 'the small box in the trunk', 't', (0, 0, 1))
if YEAR > 1991 and not NB: trunk_box()

# ================================================================ relays, opened
def relay(rid, cid, M, name, where, how):
    c = 'wire_Y' if rid == 'pump' else 'grey_plastic' if rid in ('ac', 'cfan2') else 'black_plastic'; up = tuple(M.to_3x3() @ Z); g = 'Fuses and relays'; ids = [x for x in (cid, cid + 'c') if x in EL]; ids = ids or [cid]; k = 'el_r_' + rid
    P(k, put(M, shell_box((0, 0, .0175), (.0265, .0265, .031), .0011, c, .0025, 2, -1), txt('12V', (0, -.01335, .020), .0060, (1, 0, 0), (0, 0, 1)), txt('RELAY', (0, -.01335, .012), .0046, (1, 0, 0), (0, 0, 1))), name, g, f'A switch worked by a magnet, {where}.', how, up, 2, 'photos', [k + '_coil', k + '_arm'], wire=ids, fails='Burnt contacts click but pass no current; a broken coil does not even click. Swap it with an equal relay to test it.')
    Q = M @ Matrix.Diagonal((.84, .84, 1, 1))
    P(k + '_coil', put(Q, box((0, 0, .0022), (.0250, .0250, .0034), 'black_plastic', .0008, 1), lathe([(0, .0030), (0, .0082), (.0010, .0082), (.0010, .0070), (.0140, .0070), (.0140, .0082), (.0150, .0082), (.0150, .0030)], (-.002, 0, .0045), (0, 0, 1), 28, 'copper', closed=True), cyl((-.002, 0, .004), (-.002, 0, .0205), .0028, 'steel', 20, bevel=.0003), box((-.0110, 0, .0118), (.0012, .0130, .0160), 'zinc', .0002, 1), box((-.0065, 0, .0045), (.0100, .0130, .0010), 'zinc', .0002, 1)), name + ': coil', g, 'The winding of thin copper wire on an iron core.', 'A current of about a tenth to a fifth of an ampere makes the core a magnet and pulls the armature down. When the current stops, the falling field makes a voltage spike, which the driver in the ECU has to swallow.', up, 4, near=[k, k + '_arm'], wire=[x for x in ids if x.endswith('c')] or ids)
    P(k + '_arm', put(Q, box((0, 0, .0225), (.0215, .0110, .0012), 'zinc', .0003, 1, rot=Matrix.Rotation(math.radians(-4), 3, 'Y')), box((.0118, 0, .0222), (.0060, .0050, .0006), 'copper', .0001, 1), cyl((.0135, 0, .0205), (.0135, 0, .0218), .0016, 'cast_alu', 14), tube(smooth_path([(-.0122, .004, .010), (-.0126, .004, .018), (-.0115, .004, .0235)], 6), .0004, 'steel', 6)), name + ': armature', g, 'The iron flap that the coil pulls down, with the moving contact at its end.', 'A spring holds it up while the coil is off. When the coil draws, it snaps down with the click you hear, and its contact closes the heavy circuit.', up, 3, near=[k + '_coil', k + '_con'], wire=[cid])
    P(k + '_con', put(Q, box((.0125, 0, .0105), (.0010, .0060, .0170), 'copper', .0002, 1), cyl((.0132, 0, .0186), (.0132, 0, .0200), .0018, 'cast_alu', 14), *[box((x, y, -.0055), a, 'zinc', .0002, 1) for x, y, a in ((-.0085, 0, (.0008, .0063, .013)), (.0085, 0, (.0008, .0063, .013)), (0, -.0085, (.0063, .0008, .013)), (0, .0085, (.0063, .0008, .013)))]), name + ': contacts and pins', g, 'The fixed contact and the four flat pins under the relay.', 'Two pins belong to the coil and two to the contact. The contact points are silver alloy; each switching burns them a little.', up, 5, near=[k + '_arm'], wire=[cid])
for r_ in REL: relay(*r_)
def brackets():
    for bid, ids, nm, wh in (('left', ('horn', 'head', 'tns'), 'Relay bracket, left', 'It holds the horn, headlight and parking light relays on the left inner wing.'), ('right', ('ac', 'cfan2'), 'Relay bracket, right', 'It holds the A/C relay and the relay of the second fan at the right front corner of the engine bay.')) if YEAR > 1994 else BRACKETS:
        a = [RPOS[i].translation for i in ids]; c = sum(a, V()) / len(a); s = 1 if c.x > 0 else -1; L = max(p.y for p in a) - min(p.y for p in a) + .034
        if bid == 'right': foot = [box((-.3455, -.3580, .664), (.0016, .092, .026), 'zinc', .0004, 1), box((-.3535, -.3985, .6575), (.017, .015, .0016), 'zinc', .0004, 1), bolt((-.3545, -.3985, .6583), (0, 0, 1), .006, .012)]
        else: foot = [box((c.x + s * .0165, c.y, c.z + .004), (.0016, L, .026), 'zinc', .0004, 1), box((c.x + s * .024, c.y, c.z - .0085), (.016, L * .6, .0016), 'zinc', .0004, 1), bolt((c.x + s * .026, c.y, c.z - .0077), (0, 0, 1), .006, .012)]
        P('el_bracket_' + bid, foot, nm, 'Fuses and relays', 'A small sheet steel bracket.', wh + ' Each relay slides onto a tab, so a relay comes off without tools.', (0, 0, 1), 4, near=['el_r_' + i for i in ids])
(brackets_nb if NB else brackets)()

# ================================================================ computers and other units
PITCH = .0029; BAY = {1: (-.0601, 11), 2: (-.0241, 6), 3: (-.0032, 8), 4: (.0248, 13)} if YEAR > 1995 else BAY      # plug: x of its first column, columns (three plugs used on this car, bay 2 empty). Seen on the lid's side with the header down bay 4 is on the left, bay 1 on the right, A at the right end of each: the lid is the component side (the notch of the side screw on loose computers), the places are those of the header on our measured board
def pin_xz(pin):
    p, l = int(pin[0]), ord(pin[1]) - 65; x0, n = BAY[p]; return x0 + l // 2 * PITCH, (.0040 if l % 2 == 0 else -.0040)
def ecus():
    if YEAR < 1996: return ecus_1990()
    M = ECU; g = 'Computers'; f = tuple(BNR); hd = .0790
    P('el_ecu_case', put(M, shell_box((0, 0, 0), (.160, .162, .030), .0016, 'cast_alu', .004, 2, 1), *[cyl((sx * .0722, sy * .0747, -.013), (sx * .0722, sy * .0747, -.004), .0045, 'cast_alu', 16) for sx in (-1, 1) for sy in (-1, 1)]), 'ECU case', g, 'The aluminium shell of the stock engine computer.', 'It stands upright behind the passenger seat, under the carpet, with its plugs down and its label to the front. That pose comes from a single source, the guide of a maker of plug-in computers. The case leads the heat of the output transistors away and shields the board from radio noise.', f, 5, 'photos', ['el_ecu_lid', 'el_ecu_board', 'el_ecu_bracket'], specs=[['Board', '154.0 x 159.1 mm', 'measured from photographs of opened stock ECUs'], ['Place', 'behind the passenger seat', 'Mazda 1997 workshop manual, component locations']])
    P('el_ecu_lid', put(M, box((0, 0, .0157), (.160, .162, .0014), 'cast_alu', .0005, 1), *[box((0, y, .0168), (.120, .004, .0012), 'cast_alu', .0005, 1) for y in (-.05, -.03, -.01, .01)], box((0, .045, .0167), (.070, .030, .0004), 'label_white', 0), txt('BP  18 881', (0, .045, .0171), .008, (-1, 0, 0), (0, -1, 0), 'black_plastic'), *[bolt((sx * .0722, sy * .0747, .0164), (0, 0, 1), .004, .014, 'zinc', False) for sx in (-1, 1) for sy in (-1, 1)]), 'ECU lid', g, 'The lid of the stock engine computer, with its number label.', 'Four small screws hold it. The number on the label tells which car the software is for: a computer from another year or gearbox may fit the plugs and still run badly.', f, 1, 'photos', ['el_ecu_case'])
    o = [box((0, 0, -.004), (.154, .1591, .0016), 'pcb', .0002, 1)]; import random; R = random.Random(9)
    chips = [(-.030, -.010, .029, .029, 100), (.018, -.012, .020, .020, 64), (-.030, .032, .036, .009, 28), (.030, .034, .024, .011, 24)]
    for x, y, w, h, n in chips:
        o.append(box((x, y, -.0014), (w, h, .0030), 'black_plastic', .0003, 1)); q = n // 4 if w == h else n // 2
        for i in range(q):
            t = (i - (q - 1) / 2) * (w - .003) / q
            for s in (-1, 1): o.append(box((x + t, y + s * (h / 2 + .0010), -.0028), (.0005, .0022, .0004), 'zinc', 0)); o += [box((x + s * (w / 2 + .0010), y + t, -.0028), (.0022, .0005, .0004), 'zinc', 0)] if w == h else []
    for i in range(10): o += [box((-.066 + i * .0145, -.070, .0032), (.0100, .0046, .0130), 'black_plastic', .0004, 1), *[box((-.066 + i * .0145 + d, -.0705, -.0045), (.0009, .0009, .0060), 'zinc', 0) for d in (-.0025, 0, .0025)]]
    for i, (x, y, r_, h) in enumerate([(-.060, -.045, .0063, .013), (-.044, -.045, .0063, .013), (-.062, -.026, .0050, .011), (.062, -.045, .0080, .016), (.064, -.020, .0040, .009), (.054, -.020, .0040, .009)]): o += [cyl((x, y, -.0032), (x, y, h), r_, 'wire_B', 24, bevel=.0008), cyl((x, y, h - .0003), (x, y, h + .0002), r_ * .8, 'zinc', 20)]
    for i in range(150):
        x, y = R.uniform(-.070, .070), R.uniform(-.055, .055)
        if any(abs(x - c[0]) < c[2] / 2 + .004 and abs(y - c[1]) < c[3] / 2 + .004 for c in chips) or (abs(x) > .036 and y < -.012): continue
        a, b = ((.0032, .0016) if R.random() < .5 else (.0016, .0032)); o += [box((x, y, -.0027), (a, b, .0010), 'black_plastic' if R.random() < .6 else 'gasket', 0)]
    o += [box((-.052, .012, .0012), (.011, .0045, .0080), 'zinc', .0015, 2)]
    P('el_ecu_board', put(M, *o), 'ECU board', g, 'The circuit board of the stock engine computer.', 'The big square chip is the processor. It reads the sensors, looks up fuel and spark in its tables and works the injectors, coils and valves through the row of power transistors at the edge. The silver can is the quartz that gives the clock.', f, 3, 'estimate', ['el_ecu_case', 'el_ecu_header'], wire=[p for p in UNITS['ecu']['parts']], specs=[['Board', '154.0 x 159.1 mm', 'measured from photographs of opened stock ECUs']], fails='Old electrolytic capacitors leak and eat the copper tracks. A fishy smell and a wrong idle are typical signs.')
    o = [box((0, hd - .003, -.0035 + .0065), (.128, .016, .0170), 'white_plastic', .001, 1)]; o = [cut(o[0], [box((BAY[p][0] + (BAY[p][1] - 1) * PITCH / 2, hd + .003, .003), (BAY[p][1] * PITCH + .0012, .012, .0135), 'white_plastic', 0) for p in BAY])]
    for p, (x0, n) in BAY.items():
        for i in range(n): o += [box((x0 + i * PITCH, hd - .001, .003 + s * .0040), (.0010, .012, .0006), 'brass', 0) for s in (-1, 1)]
    P('el_ecu_header', put(M, *o), 'ECU header', g, 'The white plastic connector on the edge of the board, with four bays.', 'Bay 1 has 22 pins, bay 3 has 16 and bay 4 has 26. Bay 2 stays empty on this car. Pins are named by bay and letter: 4U is letter U in bay 4.', (0, 0, -1), 4, 'photos', ['el_ecu_board', 'el_p_ecu_1', 'el_p_ecu_3', 'el_p_ecu_4'])
    P('el_ecu_bracket', put(M, box((0, 0, -.0200), (.170, .030, .0020), 'black_paint', .0006, 1), box((0, -.090, -.0200), (.040, .030, .0020), 'black_paint', .0006, 1), box((0, -.045, -.0200), (.024, .090, .0020), 'black_paint', .0006, 1), box((-.081, 0, -.010), (.0018, .030, .022), 'black_paint', .0005, 1), box((.081, 0, -.010), (.0018, .030, .022), 'black_paint', .0005, 1), nut((0, -.096, -.019), (0, 0, 1), .006), nut((-.070, .006, -.019), (0, 0, 1), .006), nut((.070, .006, -.019), (0, 0, 1), .006)), 'ECU bracket', g, 'The steel frame that holds the engine computer on the rear wall.', 'Three nuts with a 10 mm head hold it. Fold the carpet behind the passenger seat down to reach them.', f, 6, near=['el_ecu_case'])
    # plugs of the harness, with the wires of the pins
    for p in (1, 3, 4):
        x0, n = BAY[p]; c = x0 + (n - 1) * PITCH / 2; P(f'el_p_ecu_{p}', put(M, box((c, hd + .012, .003), (n * PITCH + .0004, .024, .0125), 'white_plastic', .0008, 1), box((c, hd + .017, .0105), (.012, .014, .0030), 'white_plastic', .0008, 1)), f'ECU plug {p}', 'Plugs', f'Harness plug {p} of the engine computer, {2 * n} places.', 'It clicks into the header from below. Pull it only with the key out and never by its wires. Plug 4 sits on the door side and plug 1 on the tunnel side. In each plug the pin letters start with A at the tunnel end; front and rear row take turns.', (0, 0, -1), 2, 'photos', ['el_ecu_header'], wire=[q['id'] for q in D_['parts'] if q.get('pin', None) and str(q['pin'])[0] == str(p)])
(ecus_nb if NB else ecus)()
def close_small(o, most=30):
    """Every loose piece of a thinned mesh that is not closed any more becomes its own hull (small parts only, millimetres)."""
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); bad = []
    for f0 in bm.faces:
        if f0 in seen: continue
        st, isl = [f0], []; seen.add(f0)
        while st:
            q = st.pop(); isl.append(q)
            for e in q.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        if any(len(e.link_faces) == 1 for q in isl for e in q.edges):
            v = {v for q in isl for v in q.verts}; ext = max(max(p.co[i] for p in v) - min(p.co[i] for p in v) for i in range(3))
            if ext < most: bad.append((isl[0].material_index, [p.co.copy() for p in v], isl))
    for m, pts, isl in bad:
        if len(pts) < 4: continue
        vs = [bm.verts.new(p) for p in pts]; r = bmesh.ops.convex_hull(bm, input=vs)
        for g in r['geom']:
            if isinstance(g, bmesh.types.BMFace): g.material_index = m
    bmesh.ops.delete(bm, geom=[q for _, p, isl in bad for q in isl], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def our_ecu():
    BOARD_, CASE_, YRS_, SAME_ = ('n9697_board', 'case_one-1996-2000', '1996-97', 'It has the outline and the bracket holes of the stock case, so it bolts to the same bracket behind the passenger seat.') if YEAR > 1995 else OURS_1990; M = OURS; g = 'Computers'; tmp = tempfile.mkdtemp(); f = tuple(BNR); S = Matrix.Scale(mm, 4)
    def load(n):
        p = os.path.join(tmp, 'x.glb'); open(p, 'wb').write(gzip.decompress(base64.b64decode(open(os.path.join(VIEW, n)).read()))); had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); o = [q for q in set(bpy.data.objects) - had if q.type == 'MESH']
        for q in o: q.data.transform(q.matrix_world); q.parent = None; q.matrix_world = Matrix.Identity(4)
        [bpy.data.objects.remove(q) for q in set(bpy.data.objects) - had if q not in o]; return join(o)
    b = load(BOARD_ + '.glb.gz.b64.txt'); me = b.data
    MM = {0: 'zinc', 1: 'brass', 2: 'black_plastic', 3: 'black_plastic', 4: 'zinc', 5: 'black_plastic', 6: 'brass', 7: 'black_plastic', 8: 'lens_clear', 9: 'black_plastic', 10: 'black_plastic', 11: 'gasket', 12: 'black_plastic', 13: 'white_plastic', 14: 'white_plastic', 15: 'black_plastic', 16: 'grey_plastic', 17: 'pcb'}
    names = [int(m.name.split('_')[1].split('.')[0]) if re.match(r'Material_\d+', m.name) else 17 for m in me.materials]; me.materials.clear(); [me.materials.append(mat(MM.get(n, 'black_plastic'))) for n in names]
    # split by material group, thin out each one by what it needs
    out = []
    for grp, want in (((0,), 16000), ((17,), 5000), (tuple(i for i in range(17) if i != 0), 17000)):
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[q for q in bm.faces if names[q.material_index] not in grp], context='FACES'); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
        o = new('ob', bm=bm); [o.data.materials.append(m) for m in me.materials]; n = tris(o)
        if n > want: mod(o, 'DECIMATE', ratio=want / n, use_collapse_triangulate=True); apply(o)
        close_small(o)          # thinning may tear small parts open
        out.append(o)
    bpy.data.objects.remove(b); T = M @ Matrix.Translation((0, 0, -.004)) @ Matrix.Rotation(math.pi, 4, 'Z') @ S
    put(T, *out)
    P('el_our_board', out, 'Replacement ECU board', g, f'The board of this project for the {YRS_} car: it takes the place of the stock engine computer.', 'It has the same size, the same holes and the same header as the stock board, so the car’s own plugs fit without an adapter. Its processor runs free engine software, which a laptop can tune over USB. It is shown here beside the stock one; the car uses only one of the two. It can also drive a wideband oxygen sensor. That sensor is an extra which no Mazda has, screwed in where the front oxygen sensor sits, so it is not shown in this model.', f, 3, 'measured', ['el_our_case', 'el_ecu_board'], wire=['wbo'], specs=[['Outline', '154.0 x 162.9 mm with the header', 'the board’s own 3D model']] if YEAR > 1995 else [['Outline', '154.1 x 162.1 mm', 'the board’s own 3D model']])
    c = load(CASE_ + '.glb.gz.b64.txt'); c.data.materials.clear(); c.data.materials.append(mat('black_plastic')); put(M @ Matrix.Translation((0, 0, -.004)) @ Matrix.Rotation(math.pi, 4, 'Z') @ S @ Matrix.Translation((-77, 77.55 if YEAR > 1995 else 80.99, 0)), c)
    P('el_our_case', c, 'Case of the replacement ECU', g, 'The printed case of the replacement board.', SAME_ + ' The drawing files for printing it come with the project.', f, 5, 'measured', ['el_our_board'], specs=[['Size', '159.7 x 168.9 x 33.9 mm' if YEAR > 1995 else '159.9 x 171.9 x 34.7 mm', 'the case’s own 3D model']]); shutil.rmtree(tmp, True)
if not NB: our_ecu()
def unit_box(u, size, pid, name, group, what, how, mat_='black_plastic', extra=(), smooth_=.003, **k):
    d = UNITS[u]; M = frame(d['pos'], d['n']); w, h, l = size; P(pid, put(M, box((0, 0, -l / 2), (w, h, l), mat_, smooth_, 3), *extra), name, group, what, how, k.pop('off', tuple(d['n'])), k.pop('step', 4), k.pop('sure', 'estimate'), ['el_p_' + u], wire=d['parts'] or None, **k); return M
DLC_TXT = 'Bridging F/P and GND runs the fuel pump on 1990-93 cars; on this car the ECU decides.' if YEAR > 1995 else 'Bridging F/P and GND closes the fuel pump relay, so the pump runs with the key on.'
def units():
    g = 'Computers'
    if YEAR > 1994: unit_box('bagu', (.110, .034, .042), 'el_bag_unit', 'Air bag computer', g, 'The computer of the two air bags, behind the middle of the dash.', 'It measures how hard the car slows down and fires both bags in a frontal crash. Capacitors in it hold enough charge to fire the bags even if the battery is torn off. Mazda asks to wait after the battery is disconnected before working near it.', 'cast_alu', off=(0, -1, 0), specs=[['Place', 'behind the centre of the dash', 'Mazda 1997 workshop manual, component locations']], fails='A lit AIR BAG lamp means the system has switched itself off.')
    unit_box('cruise', (.075, .028, .100), 'el_cruise_unit', 'Cruise control unit', g, 'The computer of the cruise control, above the cabin fuse block.', 'It compares the speed signal with the stored speed and moves the throttle through a vacuum actuator in the engine bay. The brake or clutch switch cuts it off at once.', off=(0, 0, -1))
    d = UNITS['crzact']; M = frame(d['pos'], d['n']); P('el_cruise_actuator', put(M, lathe([(0, 0), (0, .034), (-.006, .040), (-.030, .040), (-.034, .036), (-.040, .036), (-.046, .040), (-.052, .034), (-.058, .034), (-.064, .024), (-.066, 0)], (0, 0, 0), (0, 0, 1), 40, 'black_plastic'), box((0, .006, -.004), (.030, .026, .016), 'black_plastic', .002, 2), tube([(0, 0, -.066), (0, 0, -.110)], .0035, 'hose', 10)), 'Cruise control actuator', 'Computers', 'A vacuum can with three small valves, in the left front of the engine bay.', 'One valve lets engine vacuum in and a rubber diaphragm pulls the throttle open through a cable. The second lets air in to ease it off, and the third dumps the vacuum when the brakes are touched.', (0, 0, 1), 4, 'photos', ['el_p_crzact'], fails='A split diaphragm or hose: the cruise control sets but does not hold the speed.')
    unit_box('flasher', (.034, .026, .040), 'el_flasher', 'Flasher unit', 'Fuses and relays', 'The box that makes the turn signals blink, behind the dash above the pedals.', 'A small circuit switches the current of the lamps on and off about 85 times a minute, and the relay in it makes the ticking you hear. When a bulb is dead it notices the smaller current and blinks fast.', off=(0, 0, -1), fails='No blinking at all with a good HAZARD fuse points to this unit.')
    unit_box('rhr', (.030, .026, .034), 'el_lid_relay', 'Relay of the headlight lids', 'Fuses and relays', 'The relay that sends the lids up with the headlights, ' + ('behind the dash.' if YEAR > 1995 else 'on the bracket near the brake master cylinder.'), 'It gets its signal from the headlight circuit. With the lights on it feeds the up wire, and with the lights off it feeds the lid button, which can raise or lower the lids alone.', off=(0, 0, -1 if YEAR > 1995 else 1), fails='When both lids stay down but the hand knobs turn freely, test this relay and the RETRACTOR fuse.')
    unit_box('warn', (.050, .022, .044), 'el_warning_unit', 'Warning chime unit', 'Fuses and relays', 'The box with the chime for key, lights and seat belt.', 'It sounds when a door opens with the key still in the lock, and for a few seconds after key-on while the driver’s belt is open. It also lights the belt lamp for that time.', off=(0, 0, -1))
    d = UNITS['fogsw']; M = frame(d['pos'], -d['n']); P('el_fog_switch', put(M, box((0, 0, .014), (.019, .015, .028), 'black_plastic', .001, 1), box((0, 0, .0295), (.0235, .0190, .0030), 'black_plastic', .001, 2), box((0, 0, .0318), (.0170, .0125, .0036), 'black_plastic_gloss', .0012, 2), box((0, .0036, .0337), (.0060, .0014, .0004), 'wire_G', 0)), 'Fog light switch', 'Dashboard switches', 'A small push switch low in the dash, left of the steering column; only on cars with fog lights.', 'It gets its current from the low beam wire, so the fog lights work only with the low beams. Push it once and the contact closes; push it again and it opens. A small green lamp in it shows that the fog lights are on.', (0, 1, 0), 1, 'estimate', ['el_p_fogsw'], wire=['sw_fog'], fails='Burnt contacts: the fog lights flicker or stay dark while the low beams work.')
    c = V((.098, .782, .658)); P('el_ac_diode', [cyl(c - X * .0045, c + X * .0045, .0024, 'black_plastic', 16, bevel=.0004), cyl(c + X * .0024, c + X * .0034, .00245, 'label_white', 16), tube([c - X * .013, c - X * .0045], .0005, 'zinc', 6), tube([c + X * .0045, c + X * .013], .0005, 'zinc', 6)], 'Diode of the A/C button', 'Wiring: dash', 'A small black diode in the wiring of the heater panel.', 'It lets the request of the A/C button out to the ECU and blocks the way back. Without it the lamp in the button would feed the request wire, and the ECU would think that the button is pressed.', (0, 1, 0), 4, 'estimate', ['el_p_hvac'], wire=['ac_d'], fails='Open, the button does nothing. Shorted, the A/C request can stay on.')
    d = UNITS['dlc']; M = frame(d['pos'], d['n']); P('el_dlc', put(M, box((0, 0, -.020), (.050, .034, .040), 'black_plastic', .003, 2)), 'Diagnosis box', 'Fuses and relays', 'The black box with a lid on the left side of the engine bay.', 'Mechanics bridge TEN and GND in it to set the timing and the idle, and read the tachometer signal at IG-. ' + DLC_TXT, (0, 0, 1), 2, 'photos', ['el_dlc_lid', 'el_p_dlc'], specs=[['Place', 'left side of the engine bay', 'Mazda 1997 workshop manual, component locations']])
    P('el_dlc_lid', put(M, shell_box((0, .019, -.020), (.053, .010, .043), .0014, 'black_plastic', .002, 1, -1), txt('DIAGNOSIS', (0, .0241, -.020), .0070, (-1, 0, 0), (0, 0, 1))), 'Lid of the diagnosis box', 'Fuses and relays', 'The hinged lid with the plan of the terminals inside.', 'It keeps dirt and water out of the terminals. Snap it shut after use.', (0, 0, 1), 1, 'photos', ['el_dlc'])
    if YEAR < 1996: return units_1990()
    d = UNITS['dlc2']; M = frame(d['pos'], d['n']); hd_ = shell_box((0, 0, .004), (.048, .022, .026), .002, 'black_plastic', .003, 2, 1); P('el_dlc2', put(M, hd_, box((0, 0, .002), (.036, .008, .016), 'black_plastic', .001, 1), *[box(((i - 3.5) * .0040, s * .0052, .008), (.0018, .0006, .012), 'brass', 0) for i in range(8) for s in (-1, 1)]), 'OBD-II socket', 'Fuses and relays', 'The 16-pin test socket under the dash, in every US car since 1996.', 'A scan tool plugged in here talks to the ECU over one wire, reads fault codes and live values, and clears the check-engine lamp. It has battery voltage all the time.', (0, 1, -.3), 2, 'photos', ['el_p_dlc2'], specs=[['Place', 'under the dash, left of the console', 'Mazda 1997 workshop manual, component locations']])
def small_lights():
    for s_, x in (('l', 1), ('r', -1)):
        p = V((x * .690, DOOR_Y[1], .500)); P('el_door_switch_' + s_, [box(p + V((0, .014, 0)), (.016, .020, .022), 'white_plastic', .002, 2), box(p + V((0, .0045, 0)), (.030, .003, .034), 'black_plastic', .001, 1), lathe([(0, 0), (0, .0085), (.003, .0080), (.005, .0062), (.008, .0066), (.011, .0044), (.012, 0)], p + V((0, .003, 0)), (0, -1, 0), 20, 'rubber'), bolt(p + V((0, .003, -.0125)), (0, -1, 0), .004, .010, 'zinc', False)], 'Door switch, ' + ('left' if x > 0 else 'right'), 'Plugs', 'A push button in the door pillar.', 'The closed door presses it in and opens the contact. When the door opens, the contact grounds the red and white wire: the interior light comes on, and the chime can sound if the key is in the lock.', (0, -1, 0), 2, near=['el_p_door_' + s_], wire=['sw_door'], fails='If the interior light works with one door only, the other switch is dirty.')
    if YEAR < 1996: return                      # the light sits in the dash there, no lamp at the windscreen
    c = V((.062, 1.100, 1.1445)); P('el_dome', [shell_box(c, (.062, .034, .014), .0014, 'white_plastic', .003, 2, -1), box(c + V((0, 0, -.0065)), (.040, .026, .002), 'lens_clear', .0006, 1), lathe([(-.013, 0), (-.013, .0022), (.013, .0022), (.013, 0)], c, (1, 0, 0), 14, 'glass_clear'), cyl(c - X * .0155, c - X * .012, .0030, 'zinc', 12), cyl(c + X * .012, c + X * .0155, .0030, 'zinc', 12), tube([c - X * .011, c + X * .011], .0003, 'filament', 6), box(c + V((.025, 0, -.0075)), (.008, .014, .004), 'black_plastic', .0008, 1)], 'Interior light', 'Plugs', 'The small lamp at the top of the windscreen, with its switch.', 'In the middle position it lights while a door is open. It has battery voltage all the time, and the door switches complete its circuit to ground.', (0, 0, -1), 2, near=['el_p_dome'], wire=['dome'], fails='Left switched on it empties the battery in a few days.')
(units_nb if NB else units)(); labels_nb() if NB else None; small_lights()

# ================================================================ the harness: routing
def nets_of(u):
    d = UNITS[u]; s = set(d.get('nets', ()))
    for x in d['parts']: s |= {EL[x]['a'], EL[x]['b']}
    return {n for n in s if n == 'G' or NETS.get(n, ('', ''))[1]}
TERM, COL, INFO, WIRES = {}, {}, {}, {}
for u in UNITS:
    if UNITS[u].get('nonet'): continue
    for n in nets_of(u):
        if n != 'G': TERM.setdefault(n, []).append(u)
for k in list(TERM):
    COL[k] = NETS[k][1]; INFO[k] = NT.get(k, NETS[k][0] + '.')
for k, c, us, t in SIG:
    us = us.split(); TERM['s' + k] = [u for u in us if u in UNITS]; COL['s' + k] = c; INFO['s' + k] = t
TERM = {k: v for k, v in TERM.items() if len(v) > 1}
def tree(nodes):
    nodes = list(dict.fromkeys(nodes)); got = {nodes[0]}; es = set(); left = set(nodes[1:]) - got
    while left:
        D, pre = dij(got); n = min(left, key=lambda x: (D.get(x, 9e9), x)); assert n in D, n
        while n not in got: q, ei = pre[n]; es.add(ei); got.add(n); n = q
        left -= got
    return es
def dij(src):
    D, pre, h, c = {}, {}, [], 0
    for n in sorted(src): h.append((0., c, n, None, None)); c += 1
    heapq.heapify(h)
    while h:
        d, _, n, q, ei = heapq.heappop(h)
        if n in D: continue
        D[n] = d; pre[n] = (q, ei)
        for x in ADJ[n]:
            m = x.b if x.a == n else x.a
            if m not in D: c += 1; heapq.heappush(h, (d + x.len * (2.6 if 'x23' in (x.a, x.b) else 1), c, m, n, x.i))     # the 16-way plug on the right takes only what must go there
    return D, pre
LEAF = {u: [] for u in UNITS}     # wires that end at each plug
for k, us in TERM.items():
    for ei in tree([UNITS[u]['node'] for u in us]): EDGES[ei].nets.append(k)
    for u in us: LEAF[u].append(k)
GOF, GW = {}, {g_: [] for g_ in GND}
for u, d in UNITS.items():
    if d.get('nonet') or 'gnd' in d or 'G' not in nets_of(u): continue
    D, _ = dij({d['node']}); g_ = (5 if NB else 6) if u == 'ecu' else min(GND, key=lambda q: D.get(GND[q][2], 9e9) if (q == 'F') == (NB and d['node'] in ('fR', 'fT', 'fQ')) else 9e9); k = 'g_' + u; GOF[u] = g_; GW[g_].append(u); COL[k] = 'B'; LEAF[u].append(k)
    for ei in tree([d['node'], GND[g_][2]]): EDGES[ei].nets.append(k)
OPT = globals().get('OPT', set())            # plugs of an option (ABS in the years when it was extra): what only they need becomes pieces of their own, op_abs_*
for e in EDGES: e.opt = set()
ONLY = set()                                 # nets that exist for the option only
if OPT:
    for k, us in TERM.items():
        q = [UNITS[u]['node'] for u in us if u not in OPT]; es = tree(q) if len(q) > 1 else set(); len(q) > 1 or ONLY.add(k)
        for e in EDGES:
            if k in e.nets and e.i not in es: e.opt.add(k)
    for e in EDGES: e.opt |= {'g_' + u for u in OPT} & set(e.nets)
def opt_(ride, on): return '~' + (ride or '') if on else ride
FOGO = globals().get('FOGO', set())          # plugs that only came with the fog lamps: their leads and covers are pieces of their own (ride '^'), so that they can be hidden together
def radk(k): return .0013 if k.startswith('g_') else RAD.get(k, R0)
RANK = {k: i for i, k in enumerate(sorted({k for v in LEAF.values() for k in v}, key=lambda k: (-radk(k), k)))}
_pk = {}
def pack(keys):
    """Places of the wires in the cross-section of a bundle, big ones inside."""
    ks = tuple(sorted(set(keys), key=RANK.get))
    if ks in _pk: return _pk[ks]
    r = np.array([radk(k) * 1.03 for k in ks]); n = len(r); area = np.cumsum(r ** 2); q = np.sqrt(np.maximum(area - r ** 2 * .5, 0) / .72); q[0] = 0; a = np.arange(n) * 2.39996; p = np.c_[q * np.cos(a), q * np.sin(a)]
    for it in range(120):
        d = p[:, None] - p[None]; L = np.linalg.norm(d, axis=2) + 1e-9; ov = np.maximum(r[:, None] + r[None] - L, 0); np.fill_diagonal(ov, 0); p = p + (d / L[..., None] * ov[..., None] * .5).sum(1) * .6
        if it < 90: p *= .992
    p -= (p * (r ** 2)[:, None]).sum(0) / (r ** 2).sum(); _pk[ks] = ({k: p[i] for i, k in enumerate(ks)}, float((np.linalg.norm(p, axis=1) + r).max())); return _pk[ks]
FREE = None         # surface of the pieces the wires must keep off
def push(p, need):
    q = FREE.find_nearest(V(p), need) if FREE else (None,) * 4; d = q[3]
    return np.zeros(3) if d is None or d < 1e-5 else (np.array(p) - np.array(q[0])) / d * (need - d)
def obstacles():
    """Sheet metal and the larger pieces around the harness, as one surface. Each system's faces are kept in a file, so a run cut short is not lost."""
    VS, FS, n0 = [], [], 0; t0 = time.time(); way = np.concatenate([e.p for e in EDGES] + [np.array([tuple(d['pos'])]) for d in UNITS.values()])
    code = np.array([1000000, 1000, 1]); w0 = np.unique(np.floor(way / .05).astype(int), axis=0); near = np.unique(np.concatenate([(w0 + (a, b, c) + 99) @ code for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]))
    for s_ in ('shell', 'cooling', 'intake', 'brakes', 'suspension', 'lights', 'exhaust'):
        g = os.path.join(OUT, s_ + '.glb'); keep = os.path.join(OUT, f'.electric_ob_{s_}.npz')
        if not os.path.exists(g): print('not built yet:', s_); continue
        if not os.path.exists(keep) or os.path.getmtime(keep) < os.path.getmtime(g):
            had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g); bpy.context.view_layer.update(); got = set(bpy.data.objects) - had; vs, fs, own, b = [], [], [], 0
            for o in got:
                if o.type != 'MESH' or re.search(r'grommet|plug|splash|bolt|screw|clamp|clip|coolant|fins|core|pedal|terminal|socket', o.name) or max(o.dimensions) < .06: continue
                me = o.data; me.calc_loop_triangles(); m = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', m); w = np.array(o.matrix_world); f = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', f); vs.append(m.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]); fs.append(f.reshape(-1, 3) + b); own.append(np.full(len(f) // 3, len(own))); b += len(me.vertices)
            for o in got: bpy.data.objects.remove(o)
            tmp = keep[:-4] + '.part.npz'; np.savez(tmp, v=np.concatenate(vs), f=np.concatenate(fs), o=np.concatenate(own)); os.replace(tmp, keep)
        z = np.load(keep); v, f, o = z['v'], z['f'], z['o']; t = v[f]; c = np.floor(t.mean(1) / .05).astype(int); ok = np.isin((c + 99) @ code, near) | ((t.max(1) - t.min(1)).max(1) > .06)
        f = f[ok]; u, inv = np.unique(f, return_inverse=True); VS += v[u].tolist(); FS += (inv.reshape(-1, 3) + n0).tolist(); n0 += len(u)
    print(f'obstacles: {len(FS)} faces, {time.time() - t0:.0f} s'); return BVHTree.FromPolygons(VS, FS) if FS else None
def clear_of_shell():
    """Moves the trunk runs off the sheet metal: at least a wire tie's height between bundle and steel, except where a run passes a hole."""
    global FREE
    if all(e.fix for e in EDGES if e.nets) and WAY: return
    FREE = obstacles()
    if not FREE: return
    hole = [NODES[n] for n in ('gL', 'gR', 'dgL', 'dgR', 'bGt')]; fixed = {'gL', 'gR', 'dgL', 'dgR', 'bGt'}
    rad = {e.i: pack(e.nets)[1] + .003 if e.nets else 0 for e in EDGES}
    for n in NODES:
        if n in fixed or 'n:' + n in WAY: continue
        a = NODES[n].copy(); m = max(rad[e.i] for e in ADJ[n])
        for _ in range(6): NODES[n] = NODES[n] + push(NODES[n], m)
        if np.linalg.norm(NODES[n] - a) > .05: NODES[n] = a
        mv = NODES[n] - a
        for e in ADJ[n]:
            w_ = np.clip(1 - (e.s if e.a == n else e.len - e.s) / max(.12, e.len * .3), 0, 1)[:, None]; e.p = e.p + mv * w_ * w_ * (3 - 2 * w_)
    for e in EDGES:
        if not e.nets or e.fix: continue
        free = np.array([min(np.linalg.norm(p - h) for h in hole) > .045 for p in e.p]); p0 = e.p.copy()
        for it in range(24):
            mv = np.array([push(p, rad[e.i]) if f else np.zeros(3) for p, f in zip(e.p, free)]); mv[0] = mv[-1] = 0; e.p = e.p + mv * .7; q = e.p.copy(); q[1:-1] = e.p[1:-1] * .6 + (e.p[:-2] + e.p[2:]) * .2; e.p = np.where(free[:, None], q, e.p); e.p[0], e.p[-1] = NODES[e.a], NODES[e.b]
        e.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e.p, axis=0), axis=1))]; e.len = float(e.s[-1]); t, u, w = frames(e.p); e.t, e.u, e.w = t, u, w
if 'raw' not in WAY: clear_of_shell()
NK = {n: [] for n in NODES}; NF = {}
for e in EDGES: NK[e.a] += e.nets; NK[e.b] += e.nets
for u, d in UNITS.items(): NK[d['node']] += LEAF[u]
for n in NODES:
    e = max((x for x in ADJ[n]), key=lambda x: len(x.nets)); i = 0 if e.a == n else -1; NF[n] = (e.t[i], e.u[i], e.w[i])
    if n == 'x16': NF[n] = (np.array((-1., 0, 0)), np.array((0, 0, 1.)), np.array((0, 1., 0)))
    if n in ('x24', 'x26', 'x28', 'x36', 'x08'): t_ = V(e.t[i]); q_ = (X - t_ * t_.x).normalized(); NF[n] = (e.t[i], np.array(q_), np.array(t_.cross(q_)))
    if NB and n in ('x26', 'x28'): NF[n] = (NF[n][0], NF[n][2], -NF[n][1])          # edgewise behind the kick panel
XSZ, NO, NR = {}, {}, {}
def grid_places(n, tot):
    """Cavity places of the connectors at a node: a list of (x, y) in the node's frame, and the boxes."""
    out, boxes, y0 = [], [], 0; p = .0042
    for (xid, code, pins, rows, col, j) in XC[n]:
        c = -(-pins // rows); rp = .0044 if rows > 2 else .0052; w, h = c * p + .004, rows * rp + .005; boxes.append((xid, code, pins, col, j, y0 + h / 2, w, h)); out += [((i - (c - 1) / 2) * p, y0 + h / 2 + (q - (rows - 1) / 2) * rp) for q in range(rows) for i in range(c)]; y0 += h + .004
    return [(x, y - y0 / 2) for x, y in out], [(*b[:5], b[5] - y0 / 2, *b[6:]) for b in boxes]
XBOX = {}
for n, ks in NK.items():
    ks = sorted(set(ks), key=RANK.get)
    if not ks: NO[n], NR[n] = {}, 0; continue
    t, u_, w_ = NF[n]
    if n in XC:
        pl, XBOX[n] = grid_places(n, len(ks)); m = max(1, len(pl) / len(ks)); of = {k: pl[min(len(pl) - 1, int(i * m))] for i, k in enumerate(ks)}
        NO[n] = {k: u_ * x + w_ * y for k, (x, y) in of.items()}; NR[n] = max(math.hypot(x, y) for x, y in of.values()) + .002
        if len(ks) > len(pl): print('connector', n, 'has', len(pl), 'places for', len(ks), 'wires')
    else: pk, r = pack(ks); NO[n] = {k: u_ * pk[k][0] + w_ * pk[k][1] for k in ks}; NR[n] = r
sm_ = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
GEO = {}                       # (net or ground, section, ride) -> list of (points, radius)
def addw(k, sec, ride, p):
    key = (('g', GOF[k[2:]]) if k.startswith('g_') else k, sec, ride); GEO.setdefault(key, []).append((p, radk(k), k))
RIDE = {'dl': 'door_l', 'dr': 'door_r', 'lid': 'trunk'}
for e in EDGES:
    if not e.nets: e.R = None; continue
    pk, r = pack(e.nets); fa, fb = (.075 if e.a in XC else .045), (.075 if e.b in XC else .045); fa, fb = min(fa, e.len * .45), min(fb, e.len * .45); a = 1 - sm_(e.s / fa); b = 1 - sm_((e.len - e.s) / fb); m = 1 - a - b; e.R = m * r + a * (NR[e.a] if e.a not in XC else r) + b * (NR[e.b] if e.b not in XC else r)
    for k in dict.fromkeys(e.nets):
        q = pk[k]; off = (e.u * q[0] + e.w * q[1]) * m[:, None] + a[:, None] * np.array(NO[e.a][k]) + b[:, None] * np.array(NO[e.b][k]); addw(k, e.sec, opt_(RIDE.get(e.sec), k in e.opt), e.p + off)

# ---------------------------------------------------------------- branches with their plugs
def cavities(u, ks):
    """End point and direction for each wire of a plug, and the plug's body."""
    d = UNITS[u]; n = d['n']; M = axes(d['pos'], V(d['axis']).normalized(), n) if d.get('axis') else frame(d['pos'], n); out = {}
    if NB and u in ('ecu', 'mfb', 'cfb'): return cav_nb(u, ks)
    if u == 'ecu':
        done = {}; pins = {str(q['pin']): (q['a'], q['b']) for q in D_['parts'] if q.get('pin')}
        for k in ks:
            pn = k[1:] if k[0] == 's' and k[1:] in PIN else k[1:] if k[0] == 'P' and k[1:] in PIN else {'MR': '4B', 'TNS': '1H', 'BRK': '1Q', 'ROOM': '4I', 'DEF': '1J', 'g_ecu': '4C'}.get(k) or next((p for p, ab in pins.items() if k in ab), '4B')
            if k == 'MR': pn = next((p for p, v in PIN.items() if v[2].startswith('white/red') or v[2].startswith('white with a red')), '4B')
            if YEAR < 1996: pn = PIN_OF.get(k, '1B')
            x, z = pin_xz(pn); out[k] = LV(ECU, x, .1025, .003 + z); done[k] = pn
        PINS_USED.update(done); return out, .0
    if u in ('mfb', 'cfb'):
        A = {f: MF[f] for f in MF} if u == 'mfb' else {f: cf_at(c) for f, c in CF_.items()}; T = MFB if u == 'mfb' else CFB; z = -.022 if u == 'mfb' else -.035; cnt = {}
        for k in ks:
            f = next((x for x in d['parts'] if k == EL[x]['b'] and x in A), None) or next((x for x in d['parts'] if k == EL[x]['a'] and x in A), None); x, y = A[f] if f else ((-.030, -.012) if k in ('ENG', 'MR') else (0, -.012) if k in ('P1A', 'CF') else (-.012, -.018)); c = cnt[(x, y)] = cnt.get((x, y), 0) + 1; out[k] = LV(T, x * .85, y * .85 + (c - 1) * .0045, z)
        return out, .0
    st, rows, cols, col = d['conn']; m = len(ks); big = max(radk(k) for k in ks); p = {'std': .0042, 'seal': .0060, 'inj': .0060, 'push': .0050, 'relay': .0085, 'lug': .0130}[st]; p = d.get('pitch') or max(p, big * 2.3 if st != 'lug' else p)
    while rows * cols < m: cols += 1
    L = d.get('len') or {'std': .020, 'seal': .026, 'inj': .024, 'push': .018, 'relay': .016, 'lug': .004}[st]; pl = [((i - (cols - 1) / 2) * p, (j - (rows - 1) / 2) * max(p, .0050)) for j in range(rows) for i in range(cols)]
    for i, k in enumerate(ks): x, y = pl[int(i * len(pl) / m)]; out[k] = LV(M, x, y, L)
    w, h = cols * p + .004, rows * max(p, .0050) + .0045; o = []
    if st == 'lug': o = [q for x, y in pl[:m] for q in eyelet(LV(M, x, y, 0), n, .008)] if u != 'batt' else []
    elif st == 'push': o = [lathe([(0, .0030), (0, .0062), (.004, .0066), (.011, .0058), (.018, .0030), (.018, .0012)], (0, 0, 0), (0, 0, 1), 18, 'rubber', closed=True)] if m == 1 else [box((0, 0, L / 2), (w, .010, L), col, .003, 2)]
    else:
        o = [box((0, 0, L * .42), (w + (.003 if st == 'seal' else 0), h + (.003 if st == 'seal' else 0), L * .84), col, .0025 if st in ('seal', 'inj') else .0010, 2 if st in ('seal', 'inj') else 1), box((0, 0, L * .92), (w - .002, h - .002, L * .15), 'wire_L' if st == 'seal' else col, .0006, 1), box((0, h / 2 + .0016, L * .42), (min(.010, w * .5), .0024, L * .7), col, .0007, 1)]
        if st in ('std', 'seal'): o.append(box((0, h / 2 + .0032, L * .18), (min(.010, w * .5), .0014, .0030), col, .0004, 1))
        if st == 'inj': o.append(tube([(-w / 2 - .001, h * .2, .010), (-w / 2 - .001, h / 2 + .002, .010), (w / 2 + .001, h / 2 + .002, .010), (w / 2 + .001, h * .2, .010)], .0006, 'steel', 6))
    if o:
        if st != 'lug': put(M, *o)
        cols_ = ', '.join(cname(COL[k]) for k in dict.fromkeys(ks)); cc = {'white_plastic': 'white', 'black_plastic': 'black', 'grey_plastic': 'grey', 'wire_Y': 'yellow', 'wire_L': 'blue', 'wire_O': 'orange', 'plug_grey': 'light grey'}[col]
        code = f' (Mazda’s number: {d["code"]})' if d['code'] and YEAR > 1993 else ''; P('el_p_' + u, o, (d['name'].split(':')[0] + (' cable eyes' if st == 'lug' else ' plug')), 'Plugs', f'The {"cable eyes" if st == "lug" else cc + " plug"} of the harness for: {d["name"][0].lower() + d["name"][1:] if not d["name"].startswith(("ABS", "ECU", "EGR", "OBD", "A/C")) else d["name"]}{code}.', f'Wires in it: {cols_}. ' + ('Bolted under a nut; take the battery off before touching it.' if st == 'lug' else 'Press the tab and pull at the housing, never at the wires. A rubber seal keeps water out.' if st in ('seal', 'inj') else 'Press the tab and pull at the housing, never at the wires.'), tuple(n), 2, 'estimate', [d['on']] if d.get('on') else ['el_r_' + d['rel']] if d.get('rel') else [], ride=d.get('ride'), wire=d['parts'] or None, fails='Green or loose contacts give faults that come and go with bumps and rain.')
    return out, L
PINS_USED = {}; COVER = []         # COVER: (section, ride, points, radii, kind)
def center_path(a, ta, b, n, via=None):
    """Soft curve from the trunk to a plug: arrives along the plug's axis. `via` = a point it must pass (hinge line)."""
    def arc(p, tp, q, tq):
        t = np.linspace(0, 1, 26)[:, None]; p, q, tp, tq = (np.array(tuple(x)) for x in (p, q, tp, tq)); return (2 * t ** 3 - 3 * t ** 2 + 1) * p + (t ** 3 - 2 * t ** 2 + t) * tp + (3 * t ** 2 - 2 * t ** 3) * q + (t ** 3 - t ** 2) * tq
    d = (b - a).length; e = -n * min(.9 * d, .16)
    if via: v = (b - a).normalized() * d * .5; p = np.r_[arc(a, (via - a) * .8, via, v), arc(via, v, b, e)[1:]]
    else: p = arc(a, (b - a) * .9 - Z * min(.03, d * .15), b, e)
    return resample(p, .010)
def keep_off(c, need):
    """Bends the free middle of a branch round what is in its way."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; w = np.clip(np.minimum(s, s[-1] - s) / .035, 0, 1)[:, None]; c0 = c.copy()
    for it in range(24):
        c = c + np.array([push(p, need) for p in c]) * .7 * w; q = c.copy(); q[1:-1] = c[1:-1] * .6 + (c[:-2] + c[2:]) * .2; c = c + (q - c) * w
    return resample(c, .010) if np.linalg.norm(c - c0, axis=1).max() < .08 else c0
SEC_OF, BRK = {}, {}
for u, d in UNITS.items():
    ks = sorted(set(LEAF[u]), key=RANK.get)
    if not ks: print('no wires at', u); continue
    n = d['n']; ends, L = cavities(u, ks); nd = d['node']; A = V(NODES[nd]); bay = SEC[next((e.sec for e in ADJ[nd] if set(e.nets) & set(ks)), ADJ[nd][0].sec)][5] == 'tube'; mid = sum((ends[k] for k in ks), V()) / len(ks); fan = d.get('fan', (.016 if len(ks) > 2 else .010) if bay else .034 if len(ks) > 2 else .015); B = mid + n * fan; c = center_path(A, None, B, n, V(d.get('pivot') or d['under']) if d.get('pivot') or d.get('under') else None)
    if 'u:' + u in WAY: c = fit_ends(way('u:' + u), A, B)
    elif not d.get('pivot') and len(c) > 6: c = keep_off(c, pack(ks)[1] + .0022)
    BRK['u:' + u] = (c, pack(ks)[1], tuple(n), None if not d.get('pivot') else d['pivot'])
    sec = next((e.sec for e in ADJ[nd] if set(e.nets) & set(ks)), ADJ[nd][0].sec); SEC_OF[u] = sec; ride = d.get('ride') if sec not in RIDE else RIDE[sec]; base = sec; KS = {k: next((e.sec for e in ADJ[nd] if k in e.nets), base) for k in ks}
    for k in ks: SEC_OF[(u, k)] = KS[k]
    t, uu, ww = frames(c) if len(c) > 2 else (np.repeat([(c[-1] - c[0]) / (np.linalg.norm(c[-1] - c[0]) + 1e-9)], len(c), 0), None, None)
    if uu is None: q = V(t[0]); q1 = q.orthogonal().normalized(); uu = np.repeat([tuple(q1)], len(c), 0); ww = np.cross(t, uu)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; pk, r = pack(ks); f = min(.04, s[-1] * .5); a = 1 - sm_(s / max(f, 1e-6)); m = 1 - a; cut_i = int(np.argmin(np.linalg.norm(c - np.array(tuple(d['pivot'])), axis=1))) if d.get('pivot') else None
    for k in ks:
        q = pk[k]; p = c + (uu * q[0] + ww * q[1]) * m[:, None] + a[:, None] * np.array(NO[nd][k]); e_ = np.array([tuple(ends[k] + n * min(.012, fan * .5)), tuple(ends[k] - n * .003)]); full = np.r_[p, e_]
        ox = u in OPT or k in ONLY; fx = u in FOGO
        if cut_i: addw(k, KS[k], opt_(None, ox), full[:cut_i + 1]); addw(k, KS[k], opt_(ride, ox), full[cut_i:])
        else: addw(k, KS[k], '^' if fx else opt_(RIDE.get(KS[k], d.get('ride')), ox), full)
    if (len(ks) > 2 or bay or u == 'trunkl' and not NB) and s[-1] > .05:
        i0 = int(np.searchsorted(s, .018)); R = np.full(len(c), r + .0009)
        if cut_i: COVER += [(sec, None, c[i0:cut_i + 1], R[i0:cut_i + 1]), (sec, ride, c[cut_i:], R[cut_i:])]
        else: COVER.append((sec, '^' if u in FOGO else opt_(ride, u in OPT), c[i0:], R[i0:]))

# ---------------------------------------------------------------- grounds
GSEC = {g_: next((e.sec for e in ADJ[v[2]] if any(k == 'g_' + u for k in e.nets for u in GW[g_])), ADJ[v[2]][0].sec) for g_, v in GND.items()}
for g_, us in GW.items():
    pos, n, nd, wh = GND[g_]; pos, n = V(pos), V(n).normalized(); M = frame(pos, n)
    A = V(NODES[nd]); x = A - pos; x = x - n * x.dot(n); x = x.normalized() if x.length > .005 else M.to_3x3() @ X; M = axes(pos, x, n); ks = sorted(('g_' + u for u in us), key=RANK.get); sec = GSEC[g_]; el = min(3, max(1, (len(ks) + 5) // 6)); o = []
    for i in range(el): z = .0012 * i + .0008; o += put(M @ Matrix.Rotation((i - (el - 1) / 2) * .5, 4, 'Z'), ring((0, 0, z), (0, 0, 1), .0068, .0032, .0010, 'brass', 20, .0002), box((.0110, 0, z), (.0110, .0045, .0014), 'brass', .0002, 1))
    o += put(M, bolt((0, 0, .0012 * el + .0004), (0, 0, 1), .006, .010))
    ids = list(dict.fromkeys(x for u in us for x in UNITS[u]['parts'] if 'G' in (EL[x]['a'], EL[x]['b']))); names = ', '.join(dict.fromkeys(UNITS[u]['name'][0].lower() + UNITS[u]['name'][1:] if not re.match(r'[A-Z][A-Z/]', UNITS[u]['name']) else UNITS[u]['name'] for u in us))
    P(f'el_ground_{g_}', o, f'Ground point {g_}', 'Grounds', f'A bolt with ring terminals {wh}.', f'The black wires of these pieces end here: {names}. The body then carries the current back to the battery.' if us else 'Mazda’s wiring manual lists a ground point here. None of the pieces in this model has its black wire on it. The body carries the current back to the battery.', tuple(n), 4, 'estimate', [], wire=ids or None, fails='Rust or paint under the ring makes all the pieces on it weak or odd at the same time. Clean it to bare metal.')
    if not ks: continue
    B = pos + x * .022 + n * .003; c = center_path(A, None, B, (x * .8 + n * .4).normalized())
    if f'g:{g_}' in WAY: c = fit_ends(way(f'g:{g_}'), A, B)
    BRK[f'g:{g_}'] = (c, pack(ks)[1], tuple((x * .8 + n * .4).normalized()), None); t, uu, ww = frames(c); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; pk, r = pack(ks); f = min(.04, s[-1] * .5); a = 1 - sm_(s / f); b = sm_((s - s[-1] + .02) / .02); m = 1 - a
    for k in ks: q = pk[k]; addw(k, sec, None, c + (uu * q[0] + ww * q[1]) * (m * (1 - .5 * b))[:, None] + a[:, None] * np.array(NO[nd].get(k, (0, 0, 0))))
    if (len(ks) > 2 or SEC[sec][5] == 'tube') and s[-1] > .05: i0 = int(np.searchsorted(s, .018)); COVER.append((sec, None, c[i0:-2], np.full(len(c), r + .0009)[i0:-2]))

# ================================================================ meshes of wires, looms, clips, grommets
def thin(p, ang=.09, far=.06):
    keep = [0]; last = 0
    for i in range(1, len(p) - 1):
        a = p[i] - p[keep[-1]]; b = p[i + 1] - p[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b)
        if la < .002: continue
        if la > far or np.dot(a, b) < math.cos(ang) * la * lb: keep.append(i)
    return p[keep + [len(p) - 1]]
def sweep(L, seg, material, name='sweep', wall=0):
    """Round rods along paths [(points, radius)], ends closed. wall > 0: tubes, with a smooth plain bore."""
    vs, fs, ng, b = [], [], [], 0; an = np.arange(seg) * TAU / seg; ca, sa = np.cos(an), np.sin(an)
    def rows(p, u, w, r): return (p[:, None] + (u[:, None] * ca[None, :, None] + w[:, None] * sa[None, :, None]) * r[:, None, None]).reshape(-1, 3)
    def skin(n, b, turn): i = np.arange((n - 1) * seg).reshape(n - 1, seg); j = np.roll(i, -1, 1); q = np.stack([i, j, j + seg, i + seg], 2).reshape(-1, 4) + b; return q[:, ::-1] if turn else q
    for p, r in L:
        p = np.asarray(p); d = np.r_[1, np.linalg.norm(np.diff(p, axis=0), axis=1)]; ok = d > 1e-5; p = p[ok]; r = np.broadcast_to(r, (len(d),))[ok] if np.ndim(r) else np.full(len(p), r)
        if len(p) < 2: continue
        if len(p) == 2: p = np.r_[p[:1], [(p[0] + p[1]) / 2], p[1:]]; r = np.r_[r[:1], [(r[0] + r[-1]) / 2], r[-1:]]
        t, u, w = frames(p); n = len(p); vs.append(rows(p, u, w, r)); fs.append(skin(n, b, False)); last = b + (n - 1) * seg
        if not wall: ng += [tuple(range(b + seg - 1, b - 1, -1)), tuple(range(last, last + seg))]; b += n * seg; continue
        q = [0]          # the bore needs few rings: only where the path bends
        for i in range(1, n - 1):
            if np.dot(t[i], t[q[-1]]) < .985 or np.linalg.norm(p[i] - p[q[-1]]) > .05: q.append(i)
        q.append(n - 1); low_ = np.minimum(r, np.minimum(np.r_[r[1:], r[-1]], np.r_[r[0], r[:-1]])) - wall; b1 = b + n * seg; vs.append(rows(p[q], u[q], w[q], low_[q])); fs.append(skin(len(q), b1, True)); l1 = b1 + (len(q) - 1) * seg; k = np.arange(seg); m = np.roll(k, -1)
        fs += [np.stack([b + m, b + k, b1 + k, b1 + m], 1), np.stack([last + k, last + m, l1 + m, l1 + k], 1)]; b = l1 + seg
    if not vs: return None
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(vs).tolist(), [], np.concatenate(fs).tolist() + ng); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat(material)); return o
def spiral(L, width=.019, pitch=.027, material='rubber', t_=.0005):
    """Tape wound with gaps, so that the wires show between the turns."""
    vs, fs = [], []
    for p, R in L:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(4, int(s[-1] / pitch * 14)); q = np.linspace(0, s[-1], n); t, u, w = frames(p); b = len(vs)
        for e, h in ((0, 0), (1, 0), (1, 1), (0, 1)):
            x = np.clip(q + e * width, 0, s[-1]) + e * 1e-5; g = lambda m: np.c_[[np.interp(x, s, m[:, i]) for i in range(3)]].T; a = q / pitch * TAU; rr = np.interp(x, s, R)[:, None] + e * .0002 + h * t_; c = g(p) + (g(u) * np.cos(a)[:, None] + g(w) * np.sin(a)[:, None]) * rr; vs += c.tolist()
        fs += [(b + j * n + i, b + j * n + i + 1, b + (j + 1) % 4 * n + i + 1, b + (j + 1) % 4 * n + i) for j in range(4) for i in range(n - 1)] + [tuple(b + j * n for j in (0, 1, 2, 3)), tuple(b + j * n + n - 1 for j in (3, 2, 1, 0))]
    return fix_normals(new('spiral', vs, fs, material))
def sec_name(s): return SEC[s][0]
CNT = {}; order = {s: i for i, s in enumerate(SEC)}
def low(n): return n if re.match(r'[A-Z][A-Z/]', n) else n[0].lower() + n[1:]
def endpoints(k, sec, ride):
    us = [u for u in LEAF if SEC_OF.get((u, k)) == sec] if not isinstance(k, tuple) else [u for u in GW[k[1]] if SEC_OF.get((u, 'g_' + u)) == sec]; a = [UNITS[u]['name'] for u in us]; other = []
    for e in EDGES:
        ks = {('g', GOF[x[2:]]) if x.startswith('g_') else x for x in e.nets}
        if e.sec == sec and k in ks:
            for nd in (e.a, e.b):
                for f in ADJ[nd]:
                    if f.sec != sec and k in {('g', GOF[x[2:]]) if x.startswith('g_') else x for x in f.nets}: other.append(sec_name(f.sec)[0].lower() + sec_name(f.sec)[1:])
    if isinstance(k, tuple) and GSEC[k[1]] == sec: other.insert(0, f'ground point {k[1]}')
    return a, list(dict.fromkeys(other))
for (k, sec, ride), L in sorted(GEO.items(), key=lambda q: (str(q[0][0]), order[q[0][1]], str(q[0][2]))):
    g_ = isinstance(k, tuple); code = f'g{k[1]}' if g_ else (k[1:] if k[0] == 's' else k).lower(); CNT[code] = i = CNT.get(code, 0) + 1; ox = str(ride)[:1] == '~'; fx = ride == '^'; ride = None if fx else ride if not ox else ride[1:] or None; pid = f'el_w_{code}_fogsw' if fx else f'el_w_{code}_fog' if sec == 'fog' else f'op_abs_w_{code}_{sum(x.startswith(f"op_abs_w_{code}_") for x in REC) + 1}' if ox else f'el_w_{code}_{i}' if YEAR == 1996 else wire_id(code, sec, ride); c = 'B' if g_ else COL[k]; big = max(r for p, r, q in L) > .002
    o = sweep([(thin(p), r) for p, r, q in L], 8 if big else 6, WMAT(c)); a, b = endpoints(k, sec, ride); a = [x for x in a if ox or x not in {UNITS[u]['name'] for u in OPT}] or a; a = [x for x in a if (x in {UNITS[u]['name'] for u in FOGO}) == fx] or a if FOGO else a; sn = sec_name(sec); S_ = SEC[sec]
    if g_: nm = f'Ground wires to point {k[1]}'; wi = list(dict.fromkeys(x for u in GW[k[1]] for x in UNITS[u]['parts'] if 'G' in (EL[x]['a'], EL[x]['b']))); how = f'They carry the current of the pieces they serve back to the body at ground point {k[1]}, {GND[k[1]][3]}.'; net = 'G'
    elif k[0] == 's' and k not in NETS: pn = k[1:]; nm = {'b': 'Air bag wire', 'a': 'ABS wire', 'c': 'Cruise control wire', 's': 'Speaker wire', 'm': 'Mirror wire'}.get(pn[0]) or (f'Wire to ECU pin {pn}' if YEAR > 1995 else early_name(pn)); wi = [x for x in ('cas', 'maf', 'coil14', 'coil23', 'o2f', 'o2r') if x in TERM[k]] + (['ecu'] if 'ecu' in TERM[k] else ['bag'] if pn[0] == 'b' else ['absu'] if pn[:2] == 'ab' else ['cruise'] if pn[:3] == 'crz' else ['radio'] if pn[:2] == 'sp' else ['mirror']); how = INFO[k]; net = pn
    else: nm = f'{NETS[k][0]} wire'; wi = [e['id'] for e in D_['parts'] if k in (e['a'], e['b'])]; how = INFO[k]; net = k
    a_ = a or b[:1] or [sn]; to = (a[1:] + b) if a else b[1:] or [sn]
    # a wire that only passes through this section still tells where it goes
    info(pid, f'{nm}, {cname(c)}', S_[2], f'{"Black wires" if g_ else cname(c).capitalize() + (" wires" if len(L) > 1 and len(a) > 2 else " wire")} in the {sn[0].lower() + sn[1:]}.', how + (f' In this harness {"they reach" if g_ else "it reaches"}: {", ".join(dict.fromkeys(low(x) for x in a))}.' if a else f' Here it only passes through, from the {b[0]} to the {b[-1]}.' if len(b) > 1 else ''), S_[3], S_[4] + 1, 'photos' if not g_ else 'estimate', ['el_loom_' + sec], ride=ride, wire=wi, net=net, color=c)
    REC[pid]['from'] = a_[0]; REC[pid]['to'] = ', '.join(to) if to else sn; part(pid, o, smooth=60)
CLIPS = []
def covers():
    LO, BR_ = {}, {}
    for e in EDGES:
        if e.R is None: continue
        a = .050 if e.a in XC else 0; b = .050 if e.b in XC else 0
        if e.len - a - b < .015 or len(set(e.nets)) < 2: continue
        if OPT and len(set(e.nets) - e.opt) < 2: BR_.setdefault((e.sec, '~'), []).append((thin(e.p, .05, .02), float(np.median(e.R)))); continue
        kind = SEC[e.sec][5]; st = .0032 if kind == 'tube' else .011 if kind == 'tape' else .006; n = max(3, int((e.len - a - b) / st)); s = np.linspace(a, e.len - b, n); p = np.c_[[np.interp(s, e.s, e.p[:, i]) for i in range(3)]].T; R = np.interp(s, e.s, e.R) + .0008
        R = R + (.0006 + (np.arange(len(s)) % 2) * .0015 if kind == 'tube' else (np.arange(len(s)) % 2) * .00035 if kind == 'tape' else 0); LO.setdefault(e.sec, []).append((p, R))
    for sec, ride, p, R in COVER:
        if len(p) < 3: continue
        q = (thin(p, .05, .02), float(R[0]))
        if SEC[sec][5] == 'tube':          # thin ribbed tube right up to the plug
            d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(4, int(d[-1] / .0028)); x = np.linspace(0, d[-1], n); q = (np.c_[[np.interp(x, d, p[:, i]) for i in range(3)]].T, float(R[0]) + .0004 + (np.arange(n) % 2) * .0011)
        BR_.setdefault((sec, ride if sec not in RIDE or str(ride)[:1] in ('~', '^') else RIDE[sec]), []).append(q)
    for sec, L in LO.items():
        S_ = SEC[sec]; tube_ = S_[5] == 'tube'; wrap = S_[5] == 'wrap'; bands = []; joints = []
        if tube_:       # where tubes meet and branches leave, tape goes round the joint
            for nd in NODES:
                E_ = [e for e in ADJ.get(nd, []) if e.sec == sec and e.R is not None and len(set(e.nets)) > 1 and e.len > .05] if nd not in XC else []
                for e2 in E_[1:]:
                    A_, B_ = [(q.p, q.R, q.s) if q.a == nd else (q.p[::-1], q.R[::-1], q.len - q.s[::-1]) for q in (E_[0], e2)]; ka, kb = A_[2] < .024, B_[2] < .024; p = np.r_[A_[0][ka][::-1], B_[0][kb][1:]]
                    if len(p) < 4: continue
                    p = resample(p, .003)
                    for _ in range(3): p[1:-1] = p[1:-1] * .5 + (p[:-2] + p[2:]) * .25
                    joints.append((p, max(float(A_[1][ka].max()), float(B_[1][kb].max())) + .0030 + (np.arange(len(p)) // 3 % 2) * .0003))
        if wrap:       # blue bands of tape where branches leave
            for nd in NODES:
                if NR[nd] and any(e.sec == sec and e.R is not None for e in ADJ[nd]) and nd not in XC and nd[0] != 'g':
                    for e in ADJ[nd]:
                        if e.sec == sec and e.R is not None: k_ = e.s < .022; k_ = k_ if e.a == nd else (e.len - e.s) < .022; k_.sum() > 1 and bands.append((e.p[k_], e.R[k_] + .0014))
        n = len({k for e in EDGES if e.sec == sec for k in e.nets}); P('el_loom_' + sec, [spiral(L), *([sweep(bands, 10, 'wire_L')] if bands else [])] if wrap else [sweep(L, 10, 'black_plastic' if tube_ else 'rubber', wall=.0007), *([sweep(joints, 12, 'rubber', wall=.0008)] if joints else [])], S_[0] + (': ribbed tube' if tube_ else ': tape'), 'Harness covers', f'The {"ribbed plastic tube" if tube_ else "black tape"} round the bundle. Mazda calls this harness {S_[1]}.', f'It holds {n} different wires together and keeps them from chafing on sheet metal' + (' and away from heat and oil. The tube is slit along its length, so a wire can be added or mended.' if tube_ else '. The tape is wound ' + ('with gaps, so the wires show through' if wrap else 'with half its width overlapping') + '; near a plug it stops, so that the wires can spread to their places.'), S_[3], S_[4], 'photos', [], ride=RIDE.get(sec), smooth=36 if tube_ else 60, fails='Where the cover is rubbed through, a wire can touch the body: a fuse then blows when the car moves.')
    if FOGO:
        L = [q for k_ in list(BR_) if k_[1] == '^' for q in BR_.pop(k_)]
        if L: P('el_branch_fogsw', sweep(L, 8, 'rubber', wall=.0005), 'Lead to the fog light switch', 'Harness covers', 'The taped lead from the dash harness to the fog light switch.', 'It is just long enough for its plug.', (0, -1, 0), 3, 'estimate', ['el_p_fogsw'])
    for (sec, ride), L in BR_.items():
        ox = str(ride)[:1] == '~'; ride = ride if not ox else ride[1:] or None
        S_ = SEC[sec]; m = ride and sec not in RIDE; P(('op_abs_branch_' if ox else 'el_branch_') + sec + ('_' + ride if m else ''), sweep(L, 8, 'black_plastic' if S_[5] == 'tube' else 'rubber', wall=.0005), S_[0] + ': branches' + (' on the headlights' if m else ''), 'Harness covers', 'The ' + ('ribbed tubes' if S_[5] == 'tube' else 'taped branches') + ' that leave the main bundle for the single pieces.', 'Each branch is just long enough for its plug, so a plug can hardly end up in the wrong place. The cover stops ' + ('just' if S_[5] == 'tube' else 'a few centimetres') + ' before the plug.', S_[3], S_[4], 'estimate', ['el_loom_' + sec], ride=ride, smooth=36 if S_[5] == 'tube' else 60)
    for sec in LO:       # clips every 25 cm
        o = []
        for e in EDGES:
            if e.sec != sec or e.R is None or e.clip is None or e.len < .10 or len(set(e.nets)) < 2: continue
            for s in np.arange(min(.09, e.len / 2), e.len - .04, .26):
                i = int(np.searchsorted(e.s, s)); i = min(max(i, 1), len(e.p) - 2); cid = f'{sec}:{e.a}-{e.b}:{i}'; CLIPS.append((cid, [round(float(x), 4) for x in e.p[i]], [round(x, 4) for x in e.clip], round(float(e.R[i]), 4)))
                if cid in NOCLIP or (sec == 'roof' and e.p[i][2] > .79): continue      # from the foot of the windscreen frame on the wire runs inside the frame
                c, t = V(e.p[i]), V(e.t[i]); r = float(e.R[i]) + .0012; d = e.clip - t * e.clip.dot(t)
                if d.length < .2: continue
                d.normalize(); o += [ring(c, t, r + .0016, r, .007, 'black_plastic', 20, .0003), *put(axes(c + d * (r + .003), t.cross(d), d), box((0, 0, 0), (.009, .009, .003), 'black_plastic', .0006, 1), lathe([(0, 0), (0, .0022), (.004, .0022), (.006, .0040), (.010, .0014), (.010, 0)], (0, 0, .001), (0, 0, 1), 10, 'black_plastic'))]
        if o: P('el_clips_' + sec, o, SEC[sec][0] + ': clips', 'Harness covers', 'Plastic bands with a push-in peg that hold the harness to the body.', 'Each peg snaps into a hole in the sheet metal. To take one off, squeeze the peg from behind or lift it with a forked tool.', SEC[sec][3], SEC[sec][4] - 1 or 1, 'estimate', ['el_loom_' + sec], ride=RIDE.get(sec), fails='A harness with broken clips hangs into moving or hot parts.')
covers()
def grommets():
    for nd, ax, nm, wh in (('gL', (0, 1, 0), 'Grommet in the firewall, left', 'firewall'), ('gR', (0, 1, 0), 'Grommet in the firewall, right', 'firewall'), ('dgL', (1, 0, 0), 'Door grommet, left', 'door pillar'), ('dgR', (1, 0, 0), 'Door grommet, right', 'door pillar'), ('bGt', (0, 0, 1), 'Grommet of the battery cable', 'boot floor'), *([('mG', (0, 1, 0), 'Grommet of the emission harness', 'firewall')] if NB else [])):
        r = NR[nd] + .0025; a, b = V(NODES[nd]), V(ax); pr = [(-.022, r), (-.022, r + .002), (-.012, r + .004), (-.004, r + .011), (-.0015, r + .011), (-.0015, r + .008), (.0015, r + .008), (.0015, r + .012), (.005, r + .010), (.012, r + .003), (.022, r + .002), (.022, r)]
        if nd == 'mG' or nd == 'gR' and NB: pr = [(x if x > -.010 else -.014 if x < -.02 else -.009, q) for x, q in pr]          # short nose: a brake pipe or the wiper motor is right before it
        if nd == 'bGt' and NB: a = a - V((0, 0, .0065)); pr = [(max(min(x, .008), -.0045), q) for x, q in pr]          # flat under the low floor mat
        P('el_grommet_' + {'gL': 'fw_l', 'gR': 'fw_r', 'dgL': 'door_l', 'dgR': 'door_r', 'bGt': 'boot', 'mG': 'fw_m'}[nd], lathe(pr, a, b, 28, 'rubber', closed=True), nm, 'Harness covers', f'A rubber ring where the harness passes the {wh}.', 'It protects the wires from the sharp edge of the hole and keeps water, noise and fumes out. Its groove snaps into the sheet metal.' + (' It bends each time the door opens.' if 'door' in wh else ''), ax if nd[0] not in 'gm' else (0, -1, 0), 6, 'photos', [], fails='A torn grommet lets water in' + (', and door wires break from years of bending just inside it.' if 'door' in wh else '.'))
grommets()
def inline():
    for n, bx in XBOX.items():
        t, u_, w_ = (V(x) for x in NF[n]); M = Matrix((u_, w_, t)).transposed().to_4x4(); M.translation = V(NODES[n])
        for xid, code, pins, col, j, y, w, h in bx:
            P('el_x_' + xid, put(M, box((0, y, -.011), (w + .002, h + .002, .022), col, .0010, 1), box((0, y, .011), (w, h, .022), col, .0010, 1), box((0, y + h / 2 + .002, .004), (min(.014, w * .6), .0026, .022), col, .0006, 1)), f'Harness connector {code}', 'Plugs', f'A connector with {pins} places. It joins {j}.', 'The car is wired in several harnesses that are laid in at different steps of its assembly; this connector joins two of them. Press the tab and pull the two halves apart.', tuple(w_ if n != 'x08' else V((0, 0, 0)) - w_), 3, 'photos', [], specs=[['Places', str(pins), 'Mazda 1997 workshop manual, connector views']], fails='Pull it apart and look for green contacts when several pieces behind it fail together.')
    for jid, code, nd, off, what in (('jc1', 'JC-01', 'lGl', (-.028, 0, .012), 'the ground wires of the left engine bay'), ('jc2', 'JC-02', 'dLm', (.022, -.016, .020), 'the ground wires behind the left dash'), ('x32', 'X-32', 'dCo', (.030, .022, .010), 'shared wires at the steering column'), ('x34', 'X-34', 'dRr', (.051, .008, -.012), 'the sensor grounds'), ('x35', 'X-35', 'dRr', (.023, .020, -.028), 'the ECU grounds')) if YEAR > 1995 and not NB else JOINTS_NB if NB else JOINTS_1990:
        c = V(NODES[nd]) + V(off); P('el_' + jid, [box(c, (.030, .014, .020), 'white_plastic', .001, 1), box(c + V((0, 0, .012)), (.026, .010, .006), 'wire_B', .001, 1)], f'Joint connector {code}'.strip(), 'Plugs', f'A plug that joins {what}.', 'A comb of metal in its cap links all its pins, so many wires of one kind meet here instead of in a hidden splice. In this model the wires pass beside it.', (0, 0, 1), 3, 'estimate', [])
inline()

# ================================================================ records and export
for a, b in [('el_p_' + u, 'op_abs_p_' + u) for u in sorted(OPT)] + ([('el_f_abs', 'op_abs_fuse')] if OPT and NB else []):
    if a in PARTS: o_ = PARTS.pop(a); o_.name = b; PARTS[b] = o_; REC[b] = REC.pop(a); [r.update({'with': [b if x == a else x for x in r['with']]}) for r in REC.values() if a in r.get('with', ())]
if 'washera' in OPT: REC['op_abs_p_washera']['fr'] = ['el_p_washer'] + [k for k, r in REC.items() if k.startswith('el_w_wsh_') and any(q in r['what'] for q in ('right side of the engine bay', 'washer'))]          # its tank stands on the other side
if FOGO:
    for k_, r_ in REC.items():
        if k_ in PARTS and ('el_loom_fog' in r_['with'] or re.match(r'el_(ground_F|loom_fog|clips_fog|branch_fog|r_fog|fog_|p_fog|w_\w+_fogsw)', k_)): r_['how'] += ' It came with the fog lights, an extra in 1999 and 2000.'
want = set(json.load(open(os.path.join(HERE, '../elec_ids.json')))) - (NOLINK if YEAR < 1996 else set())
for k, r in REC.items():
    if 'wire' in r: r['wire'] = [x for x in r['wire'] if x in want]
    if not r.get('wire'): r.pop('wire', None)
    if OPT: r['with'] = [x.replace('br_abssensor_', 'op_abs_sensor_').replace('br_abs_', 'op_abs_') for x in r['with'] if x]
    r['with'] = [x for x in dict.fromkeys(r['with']) if x and (not x.startswith(('el_', 'op_')) or x in PARTS or x.startswith('op_') and 'op_abs_p_' not in x)]
export('electric')
json.dump({'edges': [{'id': f'{e.sec}:{e.a}-{e.b}', 'p': np.round(e.p, 4).tolist(), 'r': np.round(e.R, 4).tolist()} for e in EDGES if e.R is not None], 'branches': [{'id': f'{c[0]}:branch', 'p': np.round(c[2], 4).tolist(), 'r': np.round(c[3], 4).tolist()} for c in COVER], 'clips': CLIPS, 'ways': {k: [np.round(v[0], 4).tolist(), round(v[1], 4), v[2], v[3]] for k, v in BRK.items()}, 'nodes': {n: np.round(NODES[n], 4).tolist() for n in NODES}, 'leaf': {**{'u:' + u: d['node'] for u, d in UNITS.items()}, **{f'g:{g_}': v[2] for g_, v in GND.items()}}, 'units': {u: [round(x, 4) for x in d['pos']] for u, d in UNITS.items()}, 'plugs': {u: {'n': [round(x, 4) for x in d['n']], 'to': None if d.get('own') or d.get('rel') else d.get('on', '')} for u, d in UNITS.items()}}, open(os.path.join(OUT, '.electric_paths.json'), 'w'))     # for the clash check
import fcntl, tempfile; lk_ = open(os.path.join(tempfile.gettempdir(), 'electric_records.lock'), 'w'); fcntl.flock(lk_, fcntl.LOCK_EX)          # two years built at a time must not write the year files together
if YEAR < 1996 or NB: write_year()
elif YEAR == 1997:                                                # only what differs from 1996
    d = os.path.join(HERE, '../info'); base = json.load(open(os.path.join(d, 'electric.json')))['parts']; q_ = {'parts': {k: r for k, r in REC.items() if base.get(k) != r}, 'drop': sorted(set(base) - set(REC)), 'years': [1997, 1997]}; json.dump(q_, open(os.path.join(d, 'electric.1997.json'), 'w'), ensure_ascii=False, indent=1); print('1997:', sorted(q_['parts']), 'gone:', q_['drop'])
else: f = os.path.join(HERE, '../info/electric.json'); json.dump({'parts': REC}, open(f + '.tmp', 'w'), ensure_ascii=False, indent=1); os.replace(f + '.tmp', f)
import collections; tot = collections.Counter()
for k, o in PARTS.items(): tot[re.sub(r'^el_([a-z]+).*', r'\1', k)] += tris(o)
print(tot.most_common(14)); print('%.0f s' % (time.time() - T0))
