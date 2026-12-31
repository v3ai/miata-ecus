"""What every part on the combined boards does: writes viewer/part_texts.json, which the viewer shows when a part is clicked.
Harness and processor pin numbers come from the board files, so each year gets its own.
    /usr/bin/python3 viewer/parts_text.py            (needs KiCad's pcbnew)
    /usr/bin/python3 viewer/parts_text.py --check    (parts without a text, parts named that are not there, broken signal paths)
Entry: name, what it does, signal path (each step is wired to the next), note."""
import json, os, re, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = ('8993', '9495', '9697', '9900', '0105')
PINS = json.load(open(os.path.join(HERE, 'pins.json')))
NOT_FITTED = 'Optional: the pads are left empty as supplied.'

def load(y):
    d = {}
    for f in pcbnew.LoadBoard(os.path.join(HERE, f'../boards/drafts/one-board/one{y}.kicad_pcb')).GetFootprints():
        n = d.setdefault(f.GetReference(), {})
        for p in f.Pads():
            if p.GetNumber(): n[p.GetNumber()] = p.GetNetname().split('/')[-1]
    return d

class Year:
    def __init__(s, y): s.y, s.b, s.t = y, load(y), {}
    def cpu(s, net, chip='U1'): return next(f'{chip} pin {no}' for no, n in s.b[chip].items() if n == net)
    def wires(s, net): return [(no, PINS['cars'][s.y][no][1], PINS['cars'][s.y][no][0]) for no, n in s.b['J201'].items() if n == net]
    # 'harness pin 4W (injector 3)', or '' when the car has no wire there
    def wire(s, *nets):
        w = [f'harness pin {no} ({name[0].lower() + name[1:] if name[1:2].islower() else name})' for net in nets for no, name, kind in s.wires(net) if kind != 'nc']
        return ' and '.join(w)
    def end(s, *nets):
        w = [no for net in nets for no, _, kind in s.wires(net) if kind != 'nc']
        return 'J201 pin ' + ' and '.join(w) if w else ''
    def add(s, refs, name, does, path='', note=''):
        for r in refs.split():
            if r in s.b: s.t[r] = [name, does, path if r in path else re.sub(r'\b(%s)\b' % refs.replace(' ', '|'), r, path, count=1), note]

def path(*steps): return ' → '.join(x for x in steps if x)

def write(Y):
    y, add, wire = Y.y, Y.add, Y.wire
    na, nb = y in ('8993', '9495'), y in ('9900', '0105')
    f8993 = y == '8993'

    # ---- large low-side switches: Q1-Q8 and what serves them ----
    LOW = 'It is a protected transistor: it limits its own current and switches itself off when it gets too hot, so a shorted wire should not destroy it.'
    inj = {1: 'injectors 1 and 3', 2: 'injectors 2 and 4', 3: 'no injector', 4: 'no injector'} if f8993 else {i: f'injector {i}' for i in range(1, 5)}
    mode = 'Both injectors on the wire open together: once per turn of the engine when it runs, twice per turn while the starter turns it.' if f8993 else 'Once the engine runs, it opens once per engine cycle (two turns of the crank), timed to its own cylinder. While the starter turns the engine, all four injectors open together, twice per turn.'
    for i in range(1, 5):
        net, w = f'OUT_INJ{i}', wire(f'OUT_INJ{i}')
        q, rn, dr, cl = f'Q{i}', 'RN5', f'D{41 + i}', f'D{45 + i}'
        p = path(Y.cpu(f'INJ{i}_CTL'), 'U11', rn, q, Y.end(net), inj[i]) if w else path(Y.cpu(f'INJ{i}_CTL'), 'U11', rn, q, f'R{235 + i}', f'J201 pin {"2Y" if i == 3 else "2Z"}')
        if w:
            does = (f'Opens {inj[i]}. The injector gets battery voltage from the main relay whenever the key is on; this transistor grounds the other end, {w}, and fuel sprays for as long as it stays on, a few thousandths of a second. '
                    + mode)
        else:
            link = f'R{235 + i}'
            does = (f'Opens injector {i} on 1993 California cars, which have one wire per injector, through link {link} and harness pin {"2Y" if i == 3 else "2Z"}. '
                    'The other 1989–93 cars have only two injector wires for four injectors: there it is a spare. The firmware still pulses it.')
        add(q, f'Injector driver {i}', does + ' ' + LOW, p, f'When it switches off, {dr} and {cl} absorb the kick of the injector’s coil.' if w else '')
        what = f'the injector wire {w}' if w else 'this output (used on 1993 California cars only)'
        add(dr, f'Injector {i} clamp, blocking diode', f'Works with {cl} on {what}. It lets the coil’s kick into {cl} when {q} switches off, and blocks at all other times, so current cannot run backwards from the battery supply into the wire.', path(q, dr, cl, 'battery supply'))
        add(cl, f'Injector {i} clamp', f'Absorbs the energy left in the injector’s coil when {q} switches off, on {what}. It lets the wire rise only about 20 V above battery voltage. That is high enough to close the injector quickly and low enough to protect {q}.',
            path(q, dr, cl, 'battery supply'), 'Each clamp takes the energy of two injectors on these cars, so it runs hot. The wide copper round it carries the heat away.' if f8993 and i < 3 else '')

    add('Q5', 'Idle valve driver', f'Sets how much air the idle valve lets past the closed throttle. It grounds {wire("OUT_IACV")} in fast pulses: the longer each pulse, the further the valve opens. ' + LOW,
        path(Y.cpu('IACV_CTL'), 'U11', 'RN6', 'Q5', Y.end('OUT_IACV'), 'idle valve'), 'Between pulses, D201 carries the valve’s current.')
    add('D201', 'Idle valve diode', 'Gives the idle valve’s current a way round while Q5 is off between pulses. The current keeps flowing smoothly, and the wire does not kick up to a high voltage.', path('Q5', 'D201', 'F202' if nb else '', 'battery supply'))
    vvt = {'8993': 'Built for the fuel vapour purge valve, which lets fuel vapour from the charcoal canister into the engine',
           '9495': 'Built for the fuel vapour purge valve, which lets fuel vapour from the charcoal canister into the engine',
           '9697': 'Switches the heater of the car’s own front oxygen sensor', '9900': 'Switches the heater of the car’s own front oxygen sensor',
           '0105': 'Works the valve that turns the intake cam (variable valve timing). Oil pressure moves the cam; this transistor pulses the valve to hold the cam at the angle the tune asks for'}[y]
    add('Q6', {'0105': 'Cam timing (VVT) driver'}.get(y, 'Purge valve driver' if na else 'Oxygen sensor heater driver'), f'{vvt}. It grounds {wire("OUT_VVT")}. ' + LOW,
        path(Y.cpu('VVT_CTL'), 'U11', 'RN6', 'Q6', Y.end('OUT_VVT'), 'valve' if na or y == '0105' else 'sensor heater'),
        'The firmware as supplied does not switch it, so the valve stays shut.' if na else 'This is not the plug-in wideband sensor on J202. That one has its own heater driver, Q101.' if y in ('9697', '9900') else 'Between pulses, D202 carries the valve’s current. Not for the turbo Mazdaspeed cars, where this wire does a different job.')
    add('D202', 'Purge valve diode' if na else 'Cam timing (VVT) valve diode', 'Gives the valve’s current a way round when Q6 switches off, so the wire does not kick up to a high voltage.', path('Q6', 'D202', 'F203' if y == '0105' else '', 'battery supply'))
    add('Q7', 'Boost valve driver', 'For turbo cars: pulses a boost control valve connected to add-on plug pin 3. The valve sets how much boost pressure reaches the wastegate, and so the boost. It can switch another load instead, such as a nitrous relay. ' + LOW,
        path(Y.cpu('BOOST_CTL'), 'U11', 'RN6', 'Q7', 'J205 pin 3', 'boost valve'),
        'Boost control is off as supplied; turn it on in TunerStudio. On a car whose airflow meter has been removed, moving jumper JP206 lets this output run the fuel pump instead.' if f8993 else 'Nothing on a stock car uses it. Boost control is off as supplied; turn it on in TunerStudio.')
    add('D205', 'Boost valve diode', 'Gives the boost valve’s current a way round while Q7 is off between pulses, back to the add-on plug’s 12 V, so the wire does not kick up to a high voltage.', path('Q7', 'D205', 'J205 pin 11'))
    alt = {'8993': ('Spare output driver', 'A spare output on add-on plug pin 4. Nothing on a stock car uses it.', ''),
           '9697': ('Spare output driver', 'A spare output on add-on plug pin 4. Nothing on a stock car uses it.', ''),
           '9495': ('Fuel pressure solenoid driver', f'Can switch the solenoid that raises fuel pressure after a hot start, on {wire("OUT_ALT")}. Also on add-on plug pin 4.', 'The firmware as supplied does not switch it.')}.get(y,
           ('Alternator control driver', f'Tells the alternator how hard to charge, by pulsing {wire("OUT_ALT")}. On these cars the engine computer sets the charging voltage. Also on add-on plug pin 4.',
            'Alternator control is off in the firmware as supplied, until it has been tried on a car.'))
    add('Q8', alt[0], alt[1] + ' ' + LOW, path(Y.cpu('ALT_CTL'), 'U11', 'RN6', 'Q8', Y.end('OUT_ALT') or 'J205 pin 4'), alt[2])
    add('R243', 'Alternator wire pull-up', 'Holds the alternator control wire near 5 V while Q8 is off, for a car whose alternator does not do that itself. ' + NOT_FITTED, path('Q8', 'R243', 'D206', '5 V sensor supply'))
    add('D206', 'Alternator pull-up diode', 'Goes with R243: it lets 5 V reach the alternator wire, and stops a higher voltage on that wire from getting into the sensors’ 5 V supply. ' + NOT_FITTED, path('Q8', 'R243', 'D206', '5 V sensor supply'))

    add('U11', 'Driver switchboard, large outputs', 'Eight one-way amplifiers. Each takes a 3.3 V on/off signal from the processor and passes it on at 5 V, strong enough to switch Q1 to Q8 fully on: four injectors, idle valve, '
        + {'0105': 'cam timing', '9697': 'sensor heater', '9900': 'sensor heater'}.get(y, 'purge valve') + ', boost and ' + ('alternator' if nb else 'fuel pressure solenoid' if y == '9495' else 'a spare') + '.', path(Y.cpu('INJ1_CTL'), 'U11', 'RN5', 'Q1'),
        'It is also the safety gate: until the firmware pulls its enable pin low, all eight outputs are off. So no injector can open while the processor starts, restarts or is being programmed.')
    fan2 = wire('OUT_LS7')
    add('U12', 'Driver switchboard, relay outputs', 'The same chip as U11, for the smaller outputs: fuel pump, main relay output, A/C relay, cooling fan, tachometer and second fan. It raises the processor’s 3.3 V signals to 5 V for Q9 to Q12.', path(Y.cpu('FP_CTL'), 'U12', 'Q9'),
        'It shares U11’s enable signal, so all of these are off until the firmware has started. The check-engine lamp does not go through it, so it can still light after a serious fault.')
    add('R71', 'Output lock resistor', 'Pulls the enable pins of U11 and U12 to 5 V, which means off. The processor has to pull them low on purpose before any injector, valve or relay can work. If the processor is blank, restarting or stopped, this resistor keeps everything off.', path('R71', 'U11'))
    add('RN5', 'Injector gate resistors', 'Four 220 Ω resistors between U11 and the injector drivers Q1 to Q4. They soften the switching a little and limit the current into each transistor’s input.', path('U11', 'RN5', 'Q1'))
    add('RN6', 'Valve gate resistors', 'Four 220 Ω resistors between U11 and Q5 to Q8. They soften the switching a little and limit the current into each transistor’s input.', path('U11', 'RN6', 'Q5'))
    add('RN7', 'Injector hold-off resistors', 'Four 10 kΩ resistors to ground on the inputs of Q1 to Q4. When nothing drives them, for example at power-up, they keep the injectors shut.', path('RN7', 'Q1'))
    add('RN8', 'Valve hold-off resistors', 'Four 10 kΩ resistors to ground on the inputs of Q5 to Q8. They keep those outputs off when nothing drives them, for example at power-up.', path('RN8', 'Q5'))

    # ---- relays, lamp, tachometer ----
    SMALL = 'The two halves each limit their own current and switch off when too hot.'
    fp = wire('OUT_FP')
    add('Q9', 'Fuel pump relay driver', (f'Runs the fuel pump: grounds {fp}, the relay closes, and the pump gets power. The firmware runs it for a moment at key-on, then whenever the engine turns.' if fp else
        'Has nothing to switch on a stock 1989–93 car: its output goes to harness pin 2T, where these cars have no wire. A contact in the airflow meter runs their fuel pump. The board has it because later cars need it.') + ' Only one half of this two-transistor chip is used; the other is held off.',
        path(Y.cpu('FP_CTL'), 'U12', 'Q9', Y.end('OUT_FP'), 'fuel pump relay' if fp else 'no wire on this car'),
        'Mazda’s diagrams show the pump on pin 2O, not 2M, on 2003–05 cars without an immobiliser. This board does not connect 2O yet.' if y == '0105' else '')
    mr = {'0105': f'The other half holds the main relay on 2003–05 cars ({wire("OUT_MAINRLY")}), so the ECU can stay awake for a moment after the key is turned off. 2001–02 cars do not use it. It is also on add-on plug pin 5; leave that pin empty on 2003–05 cars.',
          '9900': f'The other half is wired to {wire("OUT_MAINRLY")}. The firmware does not drive it yet. It is also on add-on plug pin 5.'}.get(y, 'The other half is a spare, on add-on plug pin 5.')
    add('Q10', 'A/C and main relay driver' if y == '0105' else 'A/C and intake valve driver' if y == '9900' else 'A/C relay driver and spare', f'Two small transistor switches. One grounds {wire("OUT_AC")} to start the A/C compressor. {mr} {SMALL}', path(Y.cpu('AC_CTL'), 'U12', 'Q10', Y.end('OUT_AC'), 'A/C relay'))
    add('Q11', 'Fan relay and check-engine lamp driver', f'Two small transistor switches. One grounds {wire("OUT_FAN")} to start the radiator fan. The other grounds {wire("OUT_CEL")} to light the lamp in the dash. {SMALL}', path(Y.cpu('FAN_CTL'), 'U12', 'Q11', Y.end('OUT_FAN'), 'fan relay'),
        'The lamp half is driven straight from the processor through R160, not through U12, so the lamp can still light after a serious fault.')
    tach = (f'One half pulses {wire("OUT_TACH")}, twice per turn of the engine, and the tachometer counts the pulses.' if not na else
            'One half can drive the tachometer, but it is off as supplied: on these cars the igniter drives the tachometer itself. It is for cars converted to one coil per plug, after bridging JP205 and switching the output on in TunerStudio.')
    add('Q12', 'Tachometer and second fan driver', f'Two small transistor switches. {tach} ' + (f'The other half grounds {fan2} and so starts the second fan. ' if fan2 else 'The other half would run a second fan; this car has no wire for one. ') + SMALL,
        path(Y.cpu('LS7_CTL'), 'U12', 'Q12', Y.end('OUT_LS7'), 'second fan relay') if na and fan2 else path(Y.cpu('TACH_CTL'), 'U12', 'Q12', Y.end('OUT_TACH') or 'JP205', 'tachometer'))
    add('RN2', 'Relay hold-off resistors', 'Four 10 kΩ resistors to ground on the inputs of the fuel pump, main relay, A/C and fan switches (Q9, Q10, Q11). They keep these off when nothing drives them.', path('RN2', 'Q9'))
    add('RN3', 'Lamp and tachometer hold-off resistors', 'Three 10 kΩ resistors to ground on the inputs of the lamp, tachometer and second fan switches (Q11, Q12). They keep these off when nothing drives them. The fourth resistor is unused.', path('RN3', 'Q12'))
    add('R160', 'Check-engine lamp gate resistor', 'Connects the processor straight to the lamp half of Q11, past the locked switchboard U12. That lets the lamp light even when every other output is held off after a serious fault.', path(Y.cpu('CEL_CTL'), 'R160', 'Q11', Y.end('OUT_CEL'), 'lamp'))
    add('R237', 'Tachometer pull-up', 'Would hold the tachometer wire at battery voltage between pulses. ' + ('Fit it only on a car converted to one coil per plug, where the igniter that used to do this is gone. ' if na else 'Fit it only if the tachometer stays dead: the instrument cluster is expected to do this itself. ') + NOT_FITTED, path('Q12', 'R237', 'battery supply'))
    add('JP205', 'Tachometer jumper', 'Two pads, left open as supplied. On a car converted to one coil per plug, with the igniter removed, bridging them connects the ECU’s tachometer output to harness pin 2I. The output must also be switched on in TunerStudio, and the two tachometer wires joined at the old igniter plug. With the stock igniter in place the two would fight over the wire.', path('Q12', 'JP205', 'J201 pin 2I'))

    # ---- ignition ----
    for i in range(1, 5):
        u, n, q = ('U6' if i < 3 else 'U7'), f'IGN{i}', ('Q16' if i < 3 else 'Q17')
        r, d, pd = f'R{14 + i}', f'D{30 + i}', f'R{143 + i}'
        out = Y.end(f'OUT_{n}') if i < 3 else f'J205 pin {i - 2}'
        who = ('cylinders 1 and 4' if i == 1 else 'cylinders 2 and 3') if i < 3 else f'add-on plug pin {i - 2}, for cars converted to one coil per plug'
        p = path(Y.cpu(f'{n}_CTL'), u, r, d, out, 'igniter' if i < 3 else 'extra coil')
        add(r, f'Ignition {i} series resistor', f'Limits the current into the ignition wire for {who}. If the wire touches ground, the 100 Ω keeps {u} safe.', p)
        add(d, f'Ignition {i} blocking diode', f'Lets the signal out to {who}, and nothing back in. If that wire touches battery voltage, this diode keeps it out of {u}.', p)
        add(pd, f'Ignition {i} pull-down', f'Holds the ignition wire for {who} near 0 V when nothing drives it, so a coil cannot start charging by accident.', path(pd, out))
    add('U6', 'Ignition driver 1 and 2', f'Turns the processor’s 3.3 V timing signals into strong 5 V ones for the igniter: {wire("OUT_IGN1")} and {wire("OUT_IGN2")}. While the signal is high the coil charges; the moment it drops, the spark plugs fire.', path(Y.cpu('IGN1_CTL'), 'U6', 'R15', 'D31', Y.end('OUT_IGN1'), 'igniter'),
        'Each coil fires two plugs at once. One of the two cylinders is on its exhaust stroke, where the spark does nothing (wasted spark).')
    add('U7', 'Ignition driver 3 and 4', 'The same as U6, for two more coils on add-on plug pins 1 and 2. For cars converted to one coil per plug. The firmware is set up for it, but a stock car does not use it.', path(Y.cpu('IGN3_CTL'), 'U7', 'R17', 'D33', 'J205 pin 1'))
    add('U13', 'Ignition inverter', 'Turns each ignition signal upside down for the pull-down transistors Q16 and Q17: when an ignition output should be low, its transistor switches on and holds the wire firmly at ground. Four of its six gates are used.', path(Y.cpu('IGN1_CTL'), 'U13', 'Q16', Y.end('OUT_IGN1')))
    add('Q16', 'Ignition pull-down 1 and 2', f'Two small transistors that pull the ignition wires {wire("OUT_IGN1")} and {wire("OUT_IGN2")} to ground when the coil should fire or rest. They give the signal a sharp falling edge, and that edge sets the moment of the spark.', path(Y.cpu('IGN1_CTL'), 'U13', 'Q16', Y.end('OUT_IGN1')), 'Needed because D31 and D32 only let current out, so U6 cannot pull the wires down itself.')
    add('Q17', 'Ignition pull-down 3 and 4', 'The same as Q16, for the two extra ignition outputs on add-on plug pins 1 and 2.', path(Y.cpu('IGN3_CTL'), 'U13', 'Q17', 'J205 pin 1'), 'Needed because D33 and D34 only let current out, so U7 cannot pull the wires down itself.')
    add('RN1', 'Ignition hold-off resistors', 'Four 10 kΩ resistors to ground on the processor’s ignition signals. They keep every coil off while the processor starts or restarts.', path('RN1', 'U6'))

    # ---- supply ----
    vb = wire('VBAT_IN')
    ign = wire('VIGN_IN')
    add('D6', 'Main surge protector', f'Guards the whole board against voltage spikes on {vb}. Below about 30 V it does nothing. Above that it conducts to ground and swallows the spike.', path('J201 pin ' + Y.wires('VBAT_IN')[0][0], 'D6', 'ground'),
        'If the battery is connected backwards, it conducts too, and may not survive until the car’s fuse blows.')
    add('D7', 'Reverse battery diode', 'Feeds the board’s own electronics from the car’s 12 V, and blocks if the battery is connected backwards. The outputs’ clamps and the heater fuse take their power before it.', path(Y.end('VBAT_IN'), 'D7', 'F1', 'L1', 'U2'))
    add('D8', 'Second supply diode', f'Lets {ign} power the board as well, so it keeps running while the starter turns. It also stops the battery supply from flowing back into the starter circuit.' if na else
        f'On 2003–05 cars, lets {ign} wake the board; the ECU then switches on its own main relay. It also stops the board’s supply from flowing back into the ignition wire.' if y == '0105' else 'Would let a second 12 V wire power the board. This board does not connect one, so it does nothing here; it is present because other years use it.',
        path(Y.end('VIGN_IN'), 'D8', 'F1') if ign else '', '2001–02 cars have no wire on 4S: their key switches the main relay directly.' if y == '0105' else '')
    add('F1', 'Board fuse', 'A 1.1 A fuse for the board’s own electronics. It resets itself: if too much current flows it heats up and nearly stops it, and after the power has been off and it has cooled, it works again.', path('D7', 'F1', 'L1', 'U2'))
    add('D12', 'Second surge protector', 'Catches what is left of a voltage spike after D6, for U14 and the 5 V converter behind the fuse F1.', path('F1', 'D12', 'ground'))
    add('L1', 'Supply filter coil', 'With C17 and C18 it keeps the 5 V converter’s switching noise from getting back into the 12 V supply, and smooths what comes in.', path('F1', 'L1', 'U2'))
    add('R7', 'Filter damping resistor', 'With C16 it stops the supply filter (L1 with C17 and C18) from ringing when the voltage jumps.', path('F1', 'R7', 'C16', 'ground'))
    add('C16', 'Filter damping capacitor', 'With R7 it stops the supply filter (L1 with C17 and C18) from ringing when the voltage jumps.', path('F1', 'R7', 'C16', 'ground'))
    add('C17 C18', 'Converter input capacitor', 'Stores charge right at the input of the 5 V converter U2, which draws its current in fast gulps. C17 and C18 share the job.', path('L1', 'C18', 'ground'))
    add('C71', 'Converter input capacitor, fast', 'The small one right beside U2’s input pins. It supplies the first, fastest part of each gulp of current, and keeps noise down.', path('U2', 'C71', 'ground'))
    add('U2', '5 V converter', 'Makes the board’s main 5 V from the car’s 12 V. It chops the 12 V about 2.3 million times a second, and L2 and C22 smooth the result into a steady 5 V. That wastes far less heat than simply burning off the difference.', path('F1', 'L1', 'U2', 'L2', '5 V supply'),
        'The 3.3 V supply, the drivers and the pressure sensor all run from it.')
    add('C19', 'Converter boost capacitor', 'Gives U2 the extra voltage it needs to switch its internal transistor fully on.', path('U2', 'C19', 'L2'))
    add('C20', 'Converter soft-start capacitor', 'Makes the 5 V rise smoothly over a few milliseconds at power-up, not in one jump.', path('U2', 'C20', 'ground'))
    add('R8', 'Converter speed resistor', 'Sets how fast U2 switches: about 2.3 million times a second.', path('U2', 'R8', 'ground'))
    add('L2', 'Converter coil', 'Stores energy each time U2 switches on and releases it when U2 switches off, turning the chopped 12 V into a steady 5 V.', path('U2', 'L2', '5 V supply'))
    add('D9', 'Converter diode', 'Carries the current through L2 during the moments when U2’s transistor is off.', path('D9', 'L2', '5 V supply'))
    add('R9 R10', 'Converter output divider', 'R9 and R10 together set the output to 5 V. They hand U2 a fixed fraction of the output, and U2 adjusts itself until that fraction is 0.75 V.', path('L2', 'R9', 'R10', 'ground'))
    add('C21', 'Converter response capacitor', 'Passes quick changes of the 5 V straight to U2’s feedback pin, so it reacts faster when the load changes.', path('L2', 'C21', 'U2'))
    add('C22', '5 V main capacitor', 'The main store on the 5 V supply. It smooths the converter’s output and covers sudden demands.', path('L2', 'C22', 'ground'))
    add('C26', '3.3 V regulator input capacitor', 'Steadies the 5 V going into the 3.3 V regulator U4.', path('C26', 'U4'))
    add('U4', '3.3 V regulator', 'Makes 3.3 V from the 5 V for both processors, the SD card, the CAN chips and the sensor inputs. It simply holds the output steady and turns the difference into heat.', path('U2', 'L2', 'U4', '3.3 V supply'))
    add('C27', '3.3 V regulator output capacitor', 'Keeps the regulator U4 stable and smooths its 3.3 V.', path('U4', 'C27', 'ground'))
    add('C63 C68', '3.3 V reserve capacitor', 'A large store on the 3.3 V supply. C63 and C68 carry the processors through very short dips.', path('U4', 'C63', 'ground'))
    add('U15', 'Overvoltage guard', 'Watches the 3.3 V supply. If something pushes it above about 3.55 V, for example battery voltage on one of the wideband sensor’s wires, it switches on Q20, which drains the excess to ground before it can harm the processors.', path('R142', 'U15', 'Q20'))
    add('Q20', 'Overvoltage guard transistor', 'The muscle of the overvoltage guard. When U15 finds the 3.3 V supply too high, this transistor carries the excess to ground.', path('U15', 'Q20', 'ground'))
    add('R141', 'Overvoltage guard resistor', 'Keeps Q20 off until U15 pulls enough current, so the guard stays asleep in normal use.', path('R141', 'U15'))
    add('R142 R143', 'Overvoltage guard divider', 'R142 and R143 set the voltage at which the guard U15 steps in, about 3.55 V on the 3.3 V supply.', path('R142', 'R143', 'ground'))
    add('FB1', 'Analog supply filter', 'A ferrite bead: it passes steady current and blocks fast noise. It gives the processor’s measuring circuits a cleaner 3.3 V than the rest of the board gets.', path('U4', 'FB1', 'U1'))
    add('C11 C12', 'Analog supply capacitor', 'Smooths the clean 3.3 V behind FB1, which the processor uses as its yardstick when it measures the sensors.', path('FB1', 'C12', 'ground'))
    add('U14', 'Sensor 5 V supply', f'Makes a separate 5 V for the car’s own sensors, on {wire("V5_EXT")}, and for add-on plug pin 10. It follows the board’s main 5 V closely. If a sensor wire shorts, only this supply drops; the processors keep running.', path('F1', 'U14', Y.end('V5_EXT'), 'sensors'),
        'The pressure sensor and the crank and cam pull-ups are fed separately, from the main 5 V.')
    add('C61', 'Sensor 5 V capacitor', 'Keeps U14 stable and smooths the 5 V for the car’s sensors.', path('U14', 'C61', 'ground'), 'Due to be replaced by a larger one: in use it falls a little short of what U14’s data sheet asks for.')
    add('C62', 'Sensor supply input capacitor', 'Steadies the 12 V going into U14.', path('C62', 'U14'))
    add('D10', 'USB supply diode', 'Lets a laptop’s USB cable power the processors, so you can load a tune with the board out of the car. It also stops the board’s 5 V from flowing back into the laptop.', path('J204', 'D10', '5 V supply'))
    add('F201', 'Wideband heater fuse', 'Protects the wire that feeds the heater of the wideband oxygen sensor. It resets itself: too much current heats it until it nearly stops the flow, and once it has cooled it works again.', path(Y.end('VBAT_IN'), 'F201', 'J202 pin 8', 'sensor heater'), 'Rated to carry 5 A. A smaller one is planned, because this one may not react to an overload below about 10 A, which is more than the plug’s contacts are rated for.')
    add('F204', 'Add-on 12 V fuse', 'Protects the 12 V on the add-on plug. It carries about 1.1 A and resets itself after a short is removed and it has cooled.', path(Y.end('VBAT_IN'), 'F204', 'J205 pin 11'))
    add('F202', 'Idle valve fuse', f'Protects the battery feed to the idle valve on {wire("IAC_12V")}. It resets itself after a short is removed and it has cooled.', path(Y.end('VBAT_IN').split(' and ')[0], 'F202', Y.end('IAC_12V'), 'idle valve'))
    add('F203', 'Cam timing (VVT) valve fuse', f'Protects the battery feed to the cam timing valve on {wire("OCV_12V")}. It resets itself after a short is removed and it has cooled.', path(Y.end('VBAT_IN'), 'F203', Y.end('OCV_12V'), 'cam timing valve'), 'Not for the turbo Mazdaspeed cars, where this wire does a different job.')

    # ---- processor ----
    add('U1', 'Main processor', 'Runs the engine with the rusEFI firmware. It reads the crank, cam, pressure, throttle and temperature sensors, works out fuel and spark for every cylinder, and times the injectors and coils to a few millionths of a second.', '',
        'It works at 3.3 V and can only handle weak signals. That is why every input passes through resistors first, and every output goes through a driver chip.')
    for r, where in dict(C1='pin 100', C2='pins 6 and 11', C3='pin 19', C4='pin 28', C5='pin 50', C6='pin 75').items():
        add(r, 'Processor supply capacitor', f'Sits right beside the main processor’s 3.3 V supply at {where}. It supplies the tiny, very fast gulps of current the chip takes each time it switches.', path('U1', r, 'ground'))
    add('C7', 'Processor supply capacitor, larger', 'Backs up the small capacitors round the main processor when its current changes for longer.', path('U1', 'C7', 'ground'))
    add('C9 C10', 'Processor core capacitor', 'The processor makes its own lower voltage for its core. C9 and C10 keep that voltage steady; the chip cannot run without them.', path('U1', 'C9', 'ground'))
    add('Y1', 'Main processor crystal', 'A quartz crystal that vibrates 8 million times a second. The processor takes its clock from it, and with it the timing of every injection and spark.', path('Y1', 'U1'))
    add('C13 C14', 'Crystal capacitor', 'C13 and C14 load the crystal Y1 so that it runs at the right frequency.', path('Y1', 'C13', 'ground'))
    add('C15', 'Reset capacitor', 'Keeps noise on the reset line from restarting the main processor by accident.', path('U1', 'C15', 'ground'))
    add('R1', 'Boot pin pull-down', 'Holds the processor’s BOOT pin low, so it starts the engine firmware. Pressing the BOOT button (SW1) overrides it.', path('SW1', 'R1', 'ground'))
    add('R72', 'Second boot pin pull-down', 'Holds the processor’s second boot pin low, so that BOOT and RESET lead to the USB loader and nothing else.', path('U1', 'R72', 'ground'))
    add('SW1', 'BOOT button', 'For emergencies. Hold it while pressing RESET, and the processor starts its built-in USB loader, so firmware can be loaded even if the old one no longer runs.', path('SW1', 'U1'))
    add('SW2', 'RESET button', 'Restarts the main processor. The engine stops if it is running.', path('SW2', 'U1'))
    add('J3', 'Main processor debug pads', 'For developers: a programming tool connects here to load or step through the main processor’s firmware. Not needed for normal use, where USB does the job.', path('J3', 'U1'))
    led = 'The light is driven straight by the processor.'
    add('D1', 'RUN light (green)', 'Shows what the engine is doing: blinks while it runs, steady while it is being cranked, off when it stands still.', path(Y.cpu('LED_RUN'), 'RN9', 'D1'))
    add('D2', 'COMM light (blue)', 'Blinks as long as the main firmware is alive. The rhythm changes when TunerStudio is connected.', path(Y.cpu('LED_COMM'), 'RN9', 'D2'))
    add('D3', 'WARN light (yellow)', 'Flashes when the crank or cam signal does not make sense, for example with a faulty sensor or a loose plug. If it stays lit, the firmware has saved a crash report on the SD card.', path(Y.cpu('LED_WARN'), 'RN9', 'D3'))
    add('D4', 'ERR light (red)', 'Means a serious fault: the firmware has stopped the engine’s outputs. Connect TunerStudio to read the reason.', path(Y.cpu('LED_ERR'), 'RN9', 'D4'))
    add('D5', 'PWR light (green)', 'On whenever the board has 3.3 V, from the car or from USB. It works without the processor.', path('RN10', 'D5'))
    add('RN9', 'Status light resistors', 'Four 1 kΩ resistors that limit the current through the RUN, COMM, WARN and ERR lights.', path('U1', 'RN9', 'D1'))
    add('RN10', 'Light resistors', 'Limits the current through the PWR light and the wideband controller’s two lights. Three of its four 1 kΩ resistors are used.', path('RN10', 'D5'))

    # ---- sensor inputs ----
    def divider(top, bot, cap, net, ain, title, what, volts, scale, dio, note='', more='', short=None):
        end = Y.end(net) or ('J205 pin 7' if net == 'IN_AFR' else 'U202' if net == 'IN_MAP' else '')
        p, short = path(end, top, Y.cpu(ain)), short or title.lower()
        add(top, f'{title}, input resistor', f'{what} With {bot} it scales the {volts} signal down to the 3.3 V the processor can measure ({scale}). It also limits the current if the wire touches battery voltage.{more}', p, note)
        add(bot, f'{title}, divider resistor', f'The lower half of the divider with {top}: together they scale the {short} signal down for the processor ({scale}).', path(top, bot, 'ground'), note)
        add(cap, f'{title}, noise filter', f'With {top} it smooths electrical noise off the {short} signal before the processor measures it.', path(top, cap, 'ground'), note)
    S, O2 = '5 V becomes 3.2 V', ' This is the board’s standard input; a narrowband sensor gives only 0 to 1 V.'
    divider('R27', 'R28', 'C36', 'IN_TPS', 'AN_TPS', 'Throttle position', f'Brings in the throttle sensor’s signal from {wire("IN_TPS")}.', '0–5 V', S, 'D19',
            ('Works with the throttle sensor from the kit. The factory switch on manual cars cannot give a position.' if f8993 else ''))
    divider('R31', 'R32', 'C38', 'IN_CLT', 'AN_CLT', 'Coolant temperature', f'Brings in the coolant sensor’s signal from {wire("IN_CLT")}.', '0–5 V', S, 'D19')
    divider('R34', 'R35', 'C39', 'IN_IAT', 'AN_IAT', 'Intake air temperature', f'Brings in the air temperature signal from {wire("IN_IAT")}.', '0–5 V', S, 'D22')
    add('R33', 'Coolant sensor pull-up', f'Feeds the coolant sensor from 5 V. The sensor’s own resistance falls as it warms, so the voltage on {wire("IN_CLT")} falls too, and that is what the processor reads.', path('U14', 'R33', Y.end('IN_CLT'), 'sensor'))
    add('R36', 'Air temperature sensor pull-up', f'Feeds the air temperature sensor from 5 V. The sensor’s own resistance falls as it warms, so the voltage on {wire("IN_IAT")} falls too, and that is what the processor reads.', path('U14', 'R36', Y.end('IN_IAT'), 'sensor'))
    divider('R37', 'R38', 'C40', 'IN_AFR', 'AN_AFR', 'External wideband input', 'For a separate wideband gauge with a 0–5 V output, on add-on plug pin 7.', '0–5 V', S, 'D22', 'Off as supplied, because the board has its own wideband controller. Use one or the other.')
    a1 = wire('IN_AUX1')
    divider('R39', 'R40', 'C41', 'IN_AUX1', 'AN_AUX1', 'Rear oxygen sensor' if a1 else 'Spare input 1', f'Brings in the car’s rear oxygen sensor from {a1}.' if a1 else 'A spare input. On this board it is not wired to anything.', '0–5 V', S, 'D24',
            'The firmware as supplied does not use it.' + O2 if a1 else 'Present because all five boards share this half of the circuit.')
    fr = 'oxygen sensor' if na else 'front oxygen sensor'
    divider('R41', 'R42', 'C42', 'IN_AUX2', 'AN_AUX2', 'Stock oxygen sensor' if na else 'Front oxygen sensor', f'Brings in the car’s own {fr} from {wire("IN_AUX2")}.', '0–5 V', S, 'D24', 'The firmware as supplied does not use it: the wideband sensor on J202 takes over that job.' + O2)
    if f8993:
        ax = 'Brings in the airflow meter’s signal from harness pin 2O, through jumper JP206.'
    else: ax = f'Brings in the airflow sensor’s signal from {wire("IN_AUX3")}.'
    divider('R43', 'R44', 'C43', 'IN_AUX3', 'AN_AUX3', 'Airflow meter' if f8993 else 'Airflow sensor', ax, '0–5 V', S, 'D26', 'The board works out the engine’s air from its own pressure sensor (U202), so it does not need this signal. Leave the meter plugged in all the same: the air temperature sensor' + (' and the fuel pump contact are' if f8993 else ' is') + ' inside it.')
    if f8993: Y.t['R43'][2] = path('J201 pin 2O', 'JP206', 'R43', Y.cpu('AN_AUX3'))
    divider('R29', 'R30', 'C37', 'IN_MAP', 'AN_MAP', 'Manifold pressure', 'Brings in the signal of the pressure sensor U202.', '0–5 V', S, '')
    Y.t['R29'][1] = 'Brings in the signal of the pressure sensor U202. With R30 it scales the 0–5 V signal down to the 3.3 V the processor can measure (5 V becomes 3.2 V).'
    add('U202', 'Manifold pressure (MAP) sensor', 'Measures the pressure in the intake manifold through a hose. From that and the engine speed the firmware works out how much air each cylinder gets, and so how much fuel to inject. It reads up to 700 kPa, enough for high boost.', path('U202', 'R29', Y.cpu('AN_MAP')), 'The hose fits on the port on top.')
    add('FB2', 'Pressure sensor supply filter', 'A ferrite bead: it keeps fast noise on the board’s 5 V out of the pressure sensor’s supply.', path('L2', 'FB2', 'U202'))
    add('C201 C202', 'Pressure sensor supply capacitor', 'Smooths the 5 V right at the pressure sensor. C201 handles slower changes and C202 the fast ones.', path('FB2', 'C201', 'ground'))
    add('C203', 'Pressure sensor output capacitor', 'Takes fast noise off the pressure sensor’s output, right at the sensor.', path('U202', 'C203', 'ground'))
    add('R11', 'Battery voltage, input resistor', 'With R12 it scales battery voltage down so the processor can measure it (14 V becomes 2.4 V). The firmware needs it because injectors open more slowly and coils charge more slowly at low voltage.', path(Y.end('VBAT_IN'), 'R11', Y.cpu('AN_VBATT')))
    add('R12', 'Battery voltage, divider resistor', 'The lower half of the divider with R11: it scales battery voltage down for the processor (14 V becomes 2.4 V).', path('R11', 'R12', 'ground'))
    add('C28', 'Battery voltage, noise filter', 'With R11 it smooths the battery voltage reading.', path('R11', 'C28', 'ground'))
    use = {'0105': 'On 2003–05 cars the firmware uses it to see when the key is turned off, and then lets go of the main relay. 2001–02 cars have no wire on 4S, so it does nothing there.', '8993': 'The firmware as supplied does not use it.', '9495': 'The firmware as supplied does not use it.'}.get(y, 'This board connects no second 12 V wire, so it does nothing here. All five boards share this half of the circuit.')
    ti, src = ('Ignition switch' if y == '0105' else 'Starter signal' if na else 'Second supply'), (f'Measures the voltage on {ign}. ' if ign else 'Would measure a second 12 V wire. ')
    add('R13', f'{ti} sense, input resistor', src + 'With R14 it scales the voltage down for the processor (14 V becomes 2.4 V).', path(Y.end('VIGN_IN'), 'R13', Y.cpu('AN_VIGN')), use)
    add('R14', f'{ti} sense, divider resistor', src + 'The lower half of the divider with R13.', path('R13', 'R14', 'ground'), use)
    add('C29', f'{ti} sense, noise filter', src + 'With R13 it smooths the reading.', path('R13', 'C29', 'ground'), use)

    for i, (n, what, r, pu, dio, cap, vh) in {1: ('IN_HALL1', 'crank', 'R61', 'R62', 'D35', 'C51', 'V5_H1'), 2: ('IN_HALL2', 'cam', 'R63', 'R64', 'D37', 'C52', 'V5_H2')}.items():
        p = path(Y.end(n), r, Y.cpu(f'HALL{i}'))
        job = {'crank': 'It tells the processor how fast the engine turns and where the pistons are.', 'cam': 'It tells the processor which cylinder comes next.'}[what]
        add(r, f'{what.capitalize()} signal, input resistor', f'Brings in the pulses from {wire(n)}. {job} The resistor protects the processor’s input if the wire touches battery voltage.', p, 'Without this signal the engine does not run.' if what == 'crank' or not nb else '')
        add(pu, f'{what.capitalize()} signal, pull-up', f'Holds {wire(n)} at 5 V. The sensor can only pull the wire down to ground, so this resistor makes the high half of each pulse.', path(dio, pu, Y.end(n), 'sensor'))
        add(dio, f'{what.capitalize()} pull-up diode', f'Lets 5 V out to the {what} sensor’s signal wire, but nothing back. If that wire touches battery voltage, the board’s 5 V stays safe.', path('5 V supply', dio, pu))
        add(cap, f'{what.capitalize()} signal, noise filter', f'With {r} it removes very short noise spikes from the {what} signal, such as those from the ignition. It delays the signal by only a few millionths of a second.', path(r, cap, 'ground'))
    sw = {1: ('IN_SW1', 'R65', 'R66', 'C53', 'R220', 'Vehicle speed'), 2: ('IN_SW2', 'R67', 'R68', 'C54', 'R221', 'A/C switch'), 3: ('IN_SW3', 'R69', 'R70', 'C55', 'R222', 'Clutch switch')}
    for i, (n, t, b, c, pu, title) in sw.items():
        w = wire(n)
        src = f'Brings in the signal from {w}.' if w else 'An input for vehicle speed. These cars have no speed wire on the ECU plug, so nothing is connected.'
        p = path(Y.end(n), t, Y.cpu(f'SW{i}'))
        add(t, f'{title}, input resistor', f'{src} With {b} it scales the 0–12 V signal down to a level the processor can take, and limits the current.', p)
        add(b, f'{title}, divider resistor', f'The lower half of the divider with {t}: it brings the 0–12 V signal down for the processor.', path(t, b, 'ground'))
        add(c, f'{title}, noise filter', f'With {t} it takes noise off the {title[0].lower() + title[1:] if i > 2 or i == 1 else title} signal.', path(t, c, 'ground'))
        if i == 1: add(pu, 'Vehicle speed pull-up', ('Would hold the speed wire at battery voltage between pulses. Fit it only if the speed does not read. ' if w else 'A place for a pull-up on the speed wire of later cars. These cars have no speed wire, so leave it empty. ') + NOT_FITTED, path('battery supply', pu, Y.end(n) or t))
        else: add(pu, f'{title} pull-up', f'Holds {w} at battery voltage while the switch is open. The switch pulls the wire to ground when it closes.', path('battery supply', pu, Y.end(n), 'switch'))

    def clamp(ref, a, b):
        add(ref, 'Input overvoltage diode', f'Protects two processor inputs, {a} and {b}. If a wire touches battery voltage, it sends the excess into the 3.3 V supply, so the input stays at a safe level.', path(ref, '3.3 V supply'))
    clamp('D13', 'the cam signal', 'vehicle speed'); clamp('D19', 'throttle position', 'coolant temperature'); clamp('D22', 'intake air temperature', 'the external wideband input')
    clamp('D24', 'the rear oxygen sensor' if a1 else 'spare input 1', 'the ' + fr); clamp('D26', 'the airflow ' + ('meter' if f8993 else 'sensor'), 'the crank signal'); clamp('D27', 'the A/C switch', 'the clutch switch')
    clamp('D36', 'the flex-fuel sensor', 'the nitrous arming switch'); clamp('D38', 'battery voltage', {'0105': 'the ignition switch sense', '8993': 'the starter signal sense', '9495': 'the starter signal sense'}.get(y, 'the unused second supply sense'))
    add('R139', 'Flex-fuel input resistor', 'Brings in the signal of a flex-fuel sensor from add-on plug pin 8. The sensor measures how much ethanol is in the fuel and sends it as pulses. The resistor protects the processor’s input.', path('J205 pin 8', 'R139', Y.cpu('FLEX_M')), 'Off as supplied. Choose the input in TunerStudio after fitting a sensor.')
    add('C72', 'Flex-fuel noise filter', 'With R139 it takes noise off the flex-fuel sensor’s pulses.', path('R139', 'C72', 'ground'))
    add('R235', 'Flex-fuel pull-up', 'Holds the flex-fuel wire at 5 V. The sensor pulls it to ground to make its pulses.', path('U14', 'R235', 'J205 pin 8'))
    add('R140', 'Nitrous arming input resistor', 'Brings in the nitrous arming switch from add-on plug pin 9. The switch puts 12 V on the wire. This resistor, with D36, keeps that safe for the processor.', path('J205 pin 9', 'R140', Y.cpu('N2O_ARM_M')), 'Off as supplied. Set it up in TunerStudio if the car has nitrous.')
    add('C73', 'Nitrous arming noise filter', 'With R140 it takes noise off the arming switch’s signal.', path('R140', 'C73', 'ground'))
    add('R236', 'Nitrous arming pull-down', 'Holds the arming wire at 0 V while the switch is open, so nitrous cannot arm by accident.', path('J205 pin 9', 'R236', 'ground'))
    kn, ks = wire('IN_KNOCK'), Y.end('IN_KNOCK') or 'J205 pin 6'
    who = f'the car’s knock sensor on {kn}' if kn else 'a knock sensor on add-on plug pin 6 (these cars have none from the factory)'
    add('U8', 'Knock amplifier', f'Amplifies the tiny signal of {who} about three times. ' + ('The sensor is a microphone on the engine block, and the firmware listens for the ring of knocking combustion.' if kn else 'The sensor is a microphone on the engine block. Knock detection is off as supplied on these years; turn it on in TunerStudio after fitting a sensor.'), path(ks, 'R138', 'C44', 'U8', 'R50', Y.cpu('AN_KNOCK')))
    add('R138', 'Knock input resistor', f'Brings in the signal of {who}, and limits the current if the wire touches battery voltage.', path(ks, 'R138', 'C44', 'U8'))
    add('C44', 'Knock coupling capacitor', 'Passes only the changing part of the knock signal, the sound, and blocks any steady voltage.', path('R138', 'C44', 'U8'))
    add('R45', 'Knock bias resistor', 'Centres the knock signal on 1.65 V, so the amplifier can follow it both up and down.', path('U8', 'R45', 'C45'))
    add('R46 R47', 'Knock midpoint divider', 'R46 and R47 split 3.3 V in half. The knock amplifier U8 uses that 1.65 V as its centre.', path('R46', 'R47', 'ground'))
    add('C45', 'Knock midpoint capacitor', 'Keeps the 1.65 V centre voltage of the knock amplifier steady.', path('R46', 'C45', 'ground'))
    add('R48 R49', 'Knock gain resistor', 'R48 and R49 set how much U8 amplifies: 3.2 times.', path('U8', 'R48', 'R49'))
    add('R50', 'Knock output resistor', 'With C46 it filters the amplified knock signal just before the processor measures it.', path('U8', 'R50', Y.cpu('AN_KNOCK')))
    add('C46', 'Knock output capacitor', 'With R50 it filters the amplified knock signal, and holds it steady while the processor takes each sample.', path('R50', 'C46', 'ground'))
    add('C47', 'Knock amplifier supply capacitor', 'Steadies the 3.3 V of the knock amplifier U8.', path('U8', 'C47', 'ground'))
    add('R228', 'Throttle sensor 5 V feed', 'Feeds 5 V to the kit’s throttle sensor on harness pin 1N, the wire of the factory idle switch. If the factory switch is still connected and grounds the wire, this 270 Ω resistor limits the current and no harm is done.', path('U14', 'R228', 'J201 pin 1N', 'throttle sensor'))
    add('R238', 'Injector 3 link', 'Joins driver Q3 to harness pin 2Y: injector 3 on 1993 California cars, which have one wire per injector. On the other cars 2Y has no wire, and the link does nothing.', path('Q3', 'R238', 'J201 pin 2Y'))
    add('R239', 'Injector 4 link', 'Joins driver Q4 to harness pin 2Z: injector 4 on 1993 California cars, which have one wire per injector. On the other manual cars 2Z has no wire, and the link does nothing.', path('Q4', 'R239', 'J201 pin 2Z'), 'Take it off for an automatic that is not a 1993 California car: there 2Z goes to the gearbox computer.')
    add('JP206', 'Airflow meter wire jumper', 'Chooses what harness pin 2O does. As supplied it brings in the airflow meter’s signal. If the meter has been removed, cutting that link and bridging the other pair lets driver Q7 use the wire to run the fuel pump.', path('J201 pin 2O', 'JP206', 'R43'), 'The rewiring it needs in the car is in the installation guide.')

    # ---- CAN, USB, SD ----
    add('U10', 'Main processor’s CAN chip', 'Connects the main processor to the CAN bus, a two-wire network. The wideband controller sends its readings over it, and gauges or a dash can listen in on add-on plug pins 15 and 16.', path(Y.cpu('CAN_TX'), 'U10', 'J205 pins 15 and 16'))
    add('C56', 'CAN chip supply capacitor, 3.3 V', 'Steadies the 3.3 V of the CAN chip U10.', path('U10', 'C56', 'ground'))
    add('C67', 'CAN chip supply capacitor, 5 V', 'Steadies the 5 V of the CAN chip U10.', path('U10', 'C67', 'ground'))
    add('R201', 'CAN termination', 'The 120 Ω resistor that every CAN bus needs at its end, to stop signals from echoing back along the wires.', path('U10', 'R201'), 'If you add a gauge on a long cable, put the second 120 Ω at the far end. The bus should have two, one at each end.')
    add('U204', 'USB spark protector', 'Takes static shocks from the USB plug to ground before they reach the processor.', path('J204', 'U204', 'U1'))
    add('R202 R203', 'USB-C identity resistor', 'R202 and R203 tell a USB-C laptop or charger that a device is connected, so it switches on its 5 V. There are two because the plug fits either way up.', path('J204', 'R202', 'ground'))
    add('RN4', 'SD card pull-ups', 'Four 10 kΩ resistors that hold the SD card’s lines high, so the card starts up cleanly.', path('RN4', 'J4'))
    add('R161', 'SD card data pull-up', 'Holds the data line from the processor to the SD card high when nothing drives it.', path('R161', 'J4'))
    add('C69', 'SD card supply capacitor', 'Steadies the 3.3 V near the SD card, which draws short bursts of current while writing.', path('J4', 'C69', 'ground'))
    add('C70', '3.3 V supply capacitor', 'A medium-sized store on the 3.3 V supply, between the SD card and the wideband circuit. It covers short bursts of current.', path('C70', 'ground'))

    # ---- driver supply capacitors ----
    for r, u, w in (('C34', 'U6', 'ignition driver'), ('C35', 'U7', 'ignition driver'), ('C57', 'U13', 'ignition inverter'), ('C64', 'U12', 'driver switchboard'), ('C66', 'U11', 'driver switchboard')):
        add(r, f'Supply capacitor for {u}', f'Steadies the 5 V right beside the {w} {u}, which takes a quick gulp of current each time it switches.', path(u, r, 'ground'))

    # ---- wideband ----
    WB = 'U102'
    add('U102', 'Wideband controller', 'A second, smaller processor that only runs the wideband oxygen sensor on J202. It keeps the sensor at its working temperature, measures how rich or lean the exhaust is, and sends the result to the main processor over CAN.', path('J202', 'R137', 'U101', 'U102', 'U106', 'U10', 'U1'), 'It runs rusEFI’s wideband firmware. The main processor can load a new version into it.')
    add('U101', 'Wideband amplifiers', 'Four precise amplifiers that serve the oxygen sensor: one drives the sensor’s pump current, one makes its 1.65 V reference, and two read the voltage of its measuring cell.', path('J202', 'R137', 'U101', 'U102'))
    add('U105', 'Pump current amplifier', 'Measures the sensor’s pump current, which shows how rich or lean the exhaust is. It amplifies the small voltage across R110 ten times.', path('R110', 'R112', 'U105', 'R124', Y.cpu('WB_IP_SENSE', WB)))
    add('U103', 'Wideband voltage reference', 'Makes a precise 3.3 V. The wideband controller measures everything against it, so its error becomes an error in the reading.', path('U103', 'U102'))
    add('U106', 'Wideband controller’s CAN chip', 'Connects the wideband controller to the CAN bus, over which it reports to the main processor.', path(Y.cpu('WB_CAN_TX', WB), 'U106', 'U10', 'U1'))
    add('Q101', 'Wideband heater driver', 'Heats the oxygen sensor to about 780 °C by switching its heater on and off quickly. The heater has battery voltage through F201; this transistor grounds the other end, J202 pin 2.', path(Y.cpu('WB_HTR_PWM', WB), 'R125', 'Q101', 'J202 pin 2', 'sensor heater'), 'Like Q1 to Q8, it protects itself against short circuits and heat.')
    add('R125', 'Heater gate resistor', 'Carries the wideband controller’s heater signal to the driver Q101 and softens the switching.', path(Y.cpu('WB_HTR_PWM', WB), 'R125', 'Q101'))
    add('R126', 'Heater hold-off resistor', 'Keeps the oxygen sensor’s heater off while the wideband controller is starting or being programmed.', path('R126', 'R125', 'Q101'))
    add('J102', 'Wideband controller debug pads', 'For developers: a programming tool connects here to the wideband controller. Not needed for normal use, because the main processor can load its firmware.', path('J102', 'U102'))
    add('R101 R102', 'Virtual ground divider', 'R101 and R102 split the precise 3.3 V in half. U101 turns that 1.65 V into the sensor’s reference voltage, so its signals can swing both ways.', path('U103', 'R101', 'U101'))
    add('C101', 'Virtual ground capacitor', 'Keeps the 1.65 V made by R101 and R102 steady.', path('R101', 'C101', 'ground'))
    add('R109', 'Virtual ground output resistor', 'Between the 1.65 V amplifier in U101 and the sensor’s common wire. It keeps the amplifier stable and limits the current if that wire is shorted.', path('U101', 'R109', 'F2', 'J202 pin 3'))
    add('F2', 'Sensor common wire fuse', 'A small fuse that resets itself, in the sensor’s common wire (J202 pin 3). It limits the damage if that wire touches battery voltage.', path('U101', 'R109', 'F2', 'J202 pin 3'))
    add('C104', 'Virtual ground output capacitor', 'Holds the sensor’s 1.65 V common voltage steady behind R109.', path('R109', 'C104', 'ground'))
    add('D41', 'Virtual ground protection diode', 'If the sensor’s common wire touches battery voltage, this sends the excess into the 3.3 V supply and protects the amplifier U101.', path('R109', 'D41', '3.3 V supply'))
    add('R108', 'Pump current resistor', 'The sensor’s pump current flows out through this resistor. The amplifier U101 watches the voltage across it to deliver exactly the current the controller asked for.', path('U101', 'R108', 'R110', 'J202 pin 5'))
    add('D40', 'Pump output protection diode', 'If a sensor wire touches battery voltage, this sends the excess into the 3.3 V supply and protects the pump amplifier in U101.', path('R108', 'D40', '3.3 V supply'))
    add('R110', 'Pump current shunt', 'The pump current passes through here, and the small voltage across it is the measurement: positive when the engine runs lean, negative when rich. A trim resistor in the sensor’s plug sits in parallel with it, and corrects for differences between sensors.', path('J202 pin 1', 'R110', 'J202 pin 5'))
    add('R111 R112', 'Pump amplifier input resistor', 'R111 and R112 carry the voltage across R110 to the amplifier U105.', path('R110', 'R112', 'U105'))
    add('R115 R117', 'Pump amplifier gain resistor', 'With R111 and R112 these set U105’s gain to ten. R115 also centres its output on 1.65 V, so it can show both rich and lean.', path('U105', 'R117', 'R111'))
    add('R124', 'Pump reading filter resistor', 'With C111 it smooths the measured pump current before the wideband controller reads it.', path('U105', 'R124', Y.cpu('WB_IP_SENSE', WB)))
    add('C111', 'Pump reading filter capacitor', 'With R124 it smooths the measured pump current before the wideband controller reads it.', path('R124', 'C111', 'ground'))
    add('R131', 'Pump command resistor', 'Carries the wideband controller’s command for how much pump current it wants, as fast pulses, into the pump amplifier. C103 smooths them.', path(Y.cpu('WB_IP_DAC', WB), 'R131', 'U101'))
    add('C103', 'Pump command smoothing capacitor', 'Smooths the controller’s pulsed command into a steady voltage, and with it a steady pump current.', path('U101', 'C103'))
    add('R133', 'Pump amplifier feedback resistor', 'With R131 it sets how much pump current each step of the controller’s command gives.', path('U101', 'R133', 'R131'))
    add('R132 R134', 'Pump sense divider', 'R132 and R134 tell the pump amplifier the voltage on the sensor’s side of R108. With that it holds the current steady, whatever the sensor’s own voltage does.', path('R108', 'R134', 'R132'))
    add('R137', 'Measuring cell input resistor', 'Brings in the voltage of the sensor’s measuring cell (J202 pin 6). That voltage shows whether the pump current is right. The resistor protects the amplifier if the wire touches battery voltage.', path('J202 pin 6', 'R137', 'U101'))
    add('R103 R104 R105 R107', 'Measuring cell amplifier resistor', 'R103, R104, R105 and R107 make U101 amplify the measuring cell’s voltage 2.7 times, measured from the sensor’s own common wire and not from the board’s ground.', path('U101', 'R107', 'R103'))
    add('C102', 'Temperature test capacitor', 'Lets the controller’s test signal onto the measuring cell and blocks steady voltage. How much of the signal is left shows the cell’s resistance, and that shows how hot the sensor is.', path('R106', 'C102', 'J202 pin 6'))
    add('R106', 'Temperature test resistor', 'Sends a small square wave from the wideband controller to the sensor’s measuring cell. The size of the answer shows the sensor’s temperature, which sets the heater. This value suits the Bosch LSU 4.9.', path(Y.cpu('WB_ESR_49', WB), 'R106', 'C102', 'J202 pin 6'))
    add('R116', 'Temperature test resistor, LSU 4.2', 'The same as R106, for an older Bosch LSU 4.2 sensor. This board’s sensor is the LSU 4.9, so it is not used.', path(Y.cpu('WB_ESR_42', WB), 'R116', 'C102'))
    add('R119', 'Temperature test resistor, LSU ADV', 'The same as R106, for a Bosch LSU ADV sensor. This board’s sensor is the LSU 4.9, so it is not used.', path(Y.cpu('WB_ESR_ADV', WB), 'R119', 'C102'))
    add('R114', 'Reference pump resistor', 'Feeds a tiny steady current into the sensor’s measuring cell. It keeps the cell’s own small store of oxygen filled, which the sensor compares the exhaust with.', path('3.3 V supply', 'R114', 'J202 pin 6'))
    add('R120 R121', 'Wideband battery divider', 'R120 and R121 scale battery voltage down by eleven, so the wideband controller can measure it and keep the heater’s power steady when the battery voltage changes.', path('R120', 'R121', 'ground'))
    add('C106', 'Wideband battery filter', 'Smooths the battery voltage reading of the wideband controller.', path('R120', 'C106', 'ground'))
    add('D30', 'Wideband supply order diode', 'Keeps the wideband controller’s precise 3.3 V from rising well above its ordinary 3.3 V at power-up, which the chip does not allow.', path('U103', 'D30', '3.3 V supply'))
    add('Y101', 'Wideband controller crystal', 'An 8 MHz quartz crystal: the wideband controller’s clock. CAN needs its accuracy.', path('Y101', 'U102'))
    add('C119 C120', 'Wideband crystal capacitor', 'C119 and C120 load the crystal Y101 so that it runs at the right frequency.', path('Y101', 'C119', 'ground'))
    add('R129', 'Wideband boot pin pull-down', 'Makes the wideband controller start its normal firmware. The main processor pulls this pin high when it wants to load a new version.', path('U1', 'R129', 'ground'))
    add('C116', 'Wideband reset capacitor', 'Keeps noise on the reset line from restarting the wideband controller by accident.', path('U102', 'C116', 'ground'))
    add('D102', 'Wideband light (green)', 'The wideband controller’s normal light. Fast flicker: warming up. Slow blink, about once in 1.4 seconds: measuring. Very slow: waiting for the main processor to allow heating.', path(Y.cpu('WB_LED_G', WB), 'D102', 'RN10'))
    add('D103', 'Wideband fault light (blue)', 'Blinks out a fault code of the wideband sensor, for example one that does not heat up or gets too hot. Off when all is well.', path(Y.cpu('WB_LED_B', WB), 'D103', 'RN10'))
    for r, where in dict(C112='pin 36', C113='pin 24', C121='pins 48 and 1').items():
        add(r, 'Wideband controller supply capacitor', f'Sits right beside the wideband controller’s 3.3 V supply at {where}. It supplies the tiny, very fast gulps of current the chip takes.', path('U102', r, 'ground'))
    add('C110', 'Wideband controller supply capacitor, larger', 'Backs up the small capacitors round the wideband controller U102.', path('U102', 'C110', 'ground'))
    add('C105', 'Wideband amplifier supply capacitor', 'Steadies the 3.3 V of the amplifiers in U101.', path('U101', 'C105', 'ground'))
    add('C114', 'Pump amplifier supply capacitor', 'Steadies the 3.3 V of the pump current amplifier U105.', path('U105', 'C114', 'ground'))
    add('C107 C109', 'Wideband reference capacitor', 'Smooths the precise 3.3 V from U103 at the wideband controller’s measuring pin.', path('U103', 'C109', 'ground'))
    add('C117', 'Wideband reference input capacitor', 'Steadies the 5 V going into the voltage reference U103.', path('U103', 'C117', 'ground'))
    add('C122', 'Wideband CAN chip capacitor, 5 V', 'Steadies the 5 V of the CAN chip U106.', path('U106', 'C122', 'ground'))
    add('C118', '3.3 V capacitor, wideband area', 'Steadies the 3.3 V in the area round the CAN chip and the wideband controller’s debug pads.', path('C118', 'ground'))

    Y.t['R102'][2] = path('R101', 'R102', 'ground'); Y.t['R115'][2] = path('U101', 'R115', 'U105')
    Y.t['R104'][2] = path('U101', 'R104', 'R105', 'ground'); Y.t['R105'][2] = path('R104', 'R105', 'ground')

    # ---- plugs and points ----
    add('J201', 'Harness plug', 'The car’s own ECU plugs go in here. Click one of its pins to see what that wire does, its colour and the voltage to expect.')
    add('J202', 'Oxygen sensor plug', 'For a Bosch LSU 4.9 wideband oxygen sensor on AEM’s X-Series sensor harness (30-3427). Bosch’s names for the wires are printed on the bottom of the board.', path('J202', 'R137', 'U101', 'U102'))
    add('J204', 'USB-C', 'For the laptop: tuning and firmware updates. It can also power the processors with the board on the bench, but not the injectors, relays or coils.', path('J204', 'U204', 'U1'))
    add('J205', 'Add-on plug', '16 pins for extras: boost valve, flex-fuel sensor, nitrous arming switch, external wideband, knock sensor, CAN gauges, and two more coils. It also gives 5 V and 12 V out for them.', '', 'Nothing here is needed on a stock car.')
    add('J4', 'microSD socket', 'For logging engine data to a microSD card. With a card in and the key on, the firmware logs by itself. While a laptop is connected by USB, the card appears on the laptop as a drive instead.', path('U1', 'J4'))
    add('J1', 'Test points, top row', '40 plated holes where the car’s side of the board meets the processor’s side: 12 V, the outputs and ground. The signals between the two halves can be measured here with a meter.')
    add('J2', 'Test points, bottom row', '40 plated holes where the car’s side of the board meets the processor’s side: the sensor signals, USB, CAN and the oxygen sensor. The signals between the two halves can be measured here with a meter.', '', 'Holes 19 to 22 are left over from an earlier design and go nowhere.')
    return Y.t

def check(Y):
    bad = []
    named = re.compile(r'\b(?:[A-Z]{1,2}\d{1,3})\b')
    nets = {r: {n for n in p.values() if n} for r, p in Y.b.items()}
    for r in Y.b:
        if not re.match(r'(H|NT)\d', r) and r not in Y.t: bad.append(f'{r}: no text')
    for r, (name, does, pth, note) in Y.t.items():
        for w in named.findall(' '.join((name, does, note, pth))):
            if w not in Y.b and w not in ('LSU',) and not re.match(r'(V|IP|IG)\d', w): bad.append(f'{r}: names {w}, not on this board')
        # nets of each step; a step with a pin number stands for that pin alone
        steps = []
        for s in pth.split(' → ') if pth else []:
            m = re.match(r'([A-Z]+\d+)(?: pins? (.+))?$', s)
            if m:
                pins = re.findall(r'\w+', (m[2] or '').replace('and', ' '))
                if any(p not in Y.b[m[1]] for p in pins): bad.append(f'{r}: {s} has no such pin'); continue
                steps.append((s, {Y.b[m[1]][p] for p in pins} if pins else nets[m[1]]))
            else: steps.append((s, {'ground': {'GND', 'HTR_GND'}, '3.3 V supply': {'+3V3'}, '5 V supply': {'+5V'}, 'battery supply': {'VBAT_IN'}, '5 V sensor supply': {'V5_EXT'}}.get(s)))
        for (a, na_), (b, nb_) in zip(steps, steps[1:]):
            if na_ is None or nb_ is None: continue
            both = na_ & nb_
            if not both or both == {'GND'} and b != 'ground': bad.append(f'{r}: {a} and {b} are not joined ({pth})')
        if pth and r not in re.findall(r'[A-Z]+\d+', pth) and not re.match(r'(C|R)\d|D3[1-4]', r): bad.append(f'{r}: not in its own path ({pth})')
        for w in (name, does, note):
            if '()' in w or '  ' in w or ' .' in w or 'pin  ' in w: bad.append(f'{r}: gap in "{w[:80]}"')
    return bad

if __name__ == '__main__':
    ys = {y: Year(y) for y in YEARS}
    for Y in ys.values(): write(Y)
    if '--check' in sys.argv:
        bad = sum((['%s %s' % (y, b) for b in check(Y)] for y, Y in ys.items()), [])
        print('\n'.join(bad)); print(len(bad), 'faults;', ', '.join(f'{y} {len(Y.t)} parts' for y, Y in ys.items())); sys.exit(bool(bad))
    # texts shared by all years once, the others per year
    same = {r: t for r, t in ys['8993'].t.items() if all(Y.t.get(r) == t for Y in ys.values())}
    out = {'all': same, 'year': {y: {r: t for r, t in Y.t.items() if r not in same} for y, Y in ys.items()}}
    json.dump(out, open(os.path.join(HERE, 'part_texts.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(same), 'texts for all years;', {y: len(v) for y, v in out['year'].items()})
