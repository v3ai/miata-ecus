#!/usr/bin/env python3
"""Writes viewer/pins.json: what the 3D viewer says about each connector pin.

    python3 viewer/pins.py            write the file
    python3 viewer/pins.py --check    also compare with the board files (KiCad's python)

KINDS says how a kind of signal works. CARS lists the harness plug's pins, a line each:
    pin | kind | name | wire colour | voltage | note | what the board does, when not as in KINDS
Voltages are Mazda's, from the engine computer terminal tables of the years named in SOURCES.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))

# kind: [type, how it works, what this board does with it (shown only when the pin is connected)]
PULL12 = 'A pull-up resistor to 12 V holds the wire high, then a divider brings it down to 3.3 V for the processor.'
LOW = 'Switched to ground by a protected transistor.'
KINDS = {
 'hall': ['Input, digital sensor: 0 or 5 V pulses',
   'Not a magnetic (VR) sensor. Electronics inside the sensor switch the wire to ground, so the signal is a clean square wave of the same height at any speed. The sensor does not make the high level itself: the ECU pulls the wire up to 5 V.',
   'Pulled up to 5 V through 1 kΩ, filtered, and limited to 3.3 V at the processor.'],
 'vr': ['Input, magnetic (VR) sensor: small AC voltage',
   'A coil round a magnet. Each passing tooth makes a small wave, positive then negative, that grows with speed: under a volt at cranking, far more at high revs. It needs a special input circuit.', ''],
 'pot': ['Input, potentiometer: 0 to 5 V',
   'A variable resistor between 5 V and ground. The throttle shaft turns the wiper, so the voltage rises smoothly with the throttle opening.',
   'Through a filter and a divider that scales 5 V to 3.3 V for the processor.'],
 'posn': ['Input, potentiometer: 0 to 5 V', 'A variable resistor between 5 V and ground. The voltage follows the position of the part it is fixed to.', ''],
 'ntc': ['Input, thermistor: voltage falls as it warms',
   'A resistor whose resistance drops as it gets hot. The ECU feeds it from 5 V through a fixed resistor and reads the voltage between the two: high when cold, low when hot.',
   'Fed from 5 V through 2.7 kΩ, then filtered and scaled for the processor.'],
 'analog': ['Input, analog voltage: 0 to 5 V', 'The sensor has its own electronics and sends a steady voltage that stands for the measured value.',
   'Filtered and scaled from 5 V to 3.3 V for the processor.'],
 'o2': ['Input, narrowband oxygen sensor: 0 to 1 V',
   'The sensor makes its own small voltage. Rich exhaust gives about 0.8 V, lean about 0.1 V, with a sharp step between. It shows which side of the ideal mixture the engine is on, not how far off.',
   'Wired to a spare analog input. The board measures the mixture with its own wideband sensor instead.'],
 'knock': ['Input, piezo microphone: small AC voltage',
   'A crystal bolted to the block turns vibration into a small AC voltage. Knock rings at a known pitch, which the processor picks out of the noise.',
   'The steady part is blocked by a capacitor, and the rest is amplified about three times.'],
 'gnd_sw': ['Input, switch to ground: 0 V or battery voltage', 'The switch connects the wire to ground when it closes. When it is open, the ECU’s own resistor holds the wire at battery voltage.', PULL12],
 'bat_sw': ['Input, switch to battery: 0 V or battery voltage', 'The switch puts battery voltage on the wire when it closes. When it is open, the wire sits near 0 V.', ''],
 'speed': ['Input, digital pulses', 'The speedometer sends a square wave: more pulses per second, more speed. When the car is stopped the wire rests high or low, depending on where it stopped.', 'A divider brings it down to 3.3 V for the processor. There is a place for a pull-up resistor (R220), left empty: the car is expected to supply it.'],
 'inj': ['Output, switches to ground', 'The injector gets battery voltage from the main relay. The ECU grounds the other end to open it, for a few thousandths of a second per shot. The wire therefore sits at battery voltage and dips to 0 V. When it lets go, the coil kicks to a much higher voltage for a moment.',
   'Switched by its own transistor. A clamp on the board absorbs the kick.'],
 'ign': ['Output, 0 or 5 V logic', 'A signal, not power: it drives the igniter, which switches the coil. High charges the coil. The spark fires at the moment the signal drops. A meter shows about 0.2 V at idle because the pulses are short.',
   'Driven to 5 V, and pulled low when idle so the coil cannot charge by accident.'],
 'igf': ['Igniter to ECU, digital pulse', 'The igniter answers each spark with a pulse, so the factory computer can tell that the coil fired.', ''],
 'relay': ['Output, switches to ground', 'The relay coil already has battery voltage on its other end. The ECU grounds this wire to pull the relay in. Low means on.', LOW],
 'lamp': ['Output, switches to ground', 'The lamp already has battery voltage on its other end. The ECU grounds this wire to light it. Low means on.', LOW],
 'sol': ['Output, switches to ground', 'The solenoid already has battery voltage on its other end. The ECU grounds this wire to energise it, on and off or in fast pulses to hold it part open.', LOW],
 'idle': ['Output, fast pulses to ground', 'The idle valve is a coil. The ECU grounds it hundreds of times a second, and the longer each pulse, the further the valve opens. A meter shows the average, somewhere between 0 V and battery voltage.',
   'Switched to ground by its own transistor. A diode carries the coil current between pulses.'],
 'feed': ['Power out: battery voltage', 'Supplies the valve. The other wire of the valve is the one that is switched.', 'From the main relay through a self-resetting 2 A fuse.'],
 'heat': ['Output, switches to ground', 'The heater inside the oxygen sensor has battery voltage on its other end. Grounding this wire warms the sensor, which only works when hot.', LOW],
 'tach': ['Output, digital pulses', 'Two pulses for each turn of the engine. The tachometer counts them.', 'Switched to ground by a transistor. There is a place for a pull-up resistor (R237), left empty: the instrument cluster is expected to supply it.'],
 'field': ['Output, fast pulses', 'Controls the current in the alternator’s rotor. More current, more charging.', 'Switched to ground by its own transistor, and there is a place for a weak pull-up to 5 V (R243), left empty. Alternator control is off in the firmware as supplied.'],
 'v5': ['Power out: 5 V', 'The supply for the sensors. They are read against it, so it has to be steady.', 'From its own regulator, protected against shorts to ground and to battery.'],
 'pwr': ['Power in: battery voltage with the key on', 'Comes from the main relay and runs the ECU.', 'Feeds the whole board, through protection against reversed polarity and voltage spikes.'],
 'back': ['Power in: battery voltage, always', 'Keeps the factory computer’s memory alive with the key off.', ''],
 'key': ['Input, battery voltage', 'Tells the ECU what the ignition switch is doing.', 'Read through a divider.'],
 'gnd': ['Ground', 'The return path for current, and the 0 V that everything is measured from.', 'Joined to the board’s ground layers.'],
 'sgnd': ['Sensor ground', 'A ground for the sensors, kept apart in the car’s harness from the heavy injector and coil currents, which would shift the readings.', 'Joined to the board’s ground layers.'],
 'ser': ['Two-way serial data', 'Digital messages. A meter reading says nothing useful here.', ''],
 'test': ['Diagnosis', 'Goes to the diagnosis connector, for the dealer’s test tools.', ''],
 'at': ['Automatic gearbox', 'Goes to the gearbox computer. Used on automatics only.', ''],
 'nc': ['Not used', 'No wire in the car’s plug.', ''],
 'unk': ['Not identified', '', ''],
}

SOURCES = {
 '8993': 'Mazda’s 1991 terminal table',
 '9495': 'Mazda’s 1994 terminal table',
 '9697': 'Mazda’s 1997 terminal table',
 '9900': 'Mazda’s 2000 terminal table',
 '0105': 'Mazda’s 2003 terminal table and oscilloscope pictures',
}
NA_G = 'One long and one short pulse per turn of the cam. It tells the ECU which cylinder is next.'
NB_CAM = 'Three pulses per turn of the cam: one alone, then two together. It tells the ECU which cylinder is next.'
NB_CRK = 'Four teeth behind the crank pulley, unevenly spaced (70° and 110°).'
BOTH = 'Battery voltage in gear with the pedal up. Near 0 V in neutral or with the clutch pressed'

CARS = {
'8993': f'''
1A|back|Memory supply|L/R|About 12 V, always
1B|pwr|Main power, from the main relay|W/R|0 V key off, about 12 V key on
1C|key|Starter signal|V|About 10 V while cranking, 0 V with the key on
1D|test|Diagnosis connector (monitor lamp)|W/G|About 5 V or 12 V, with Mazda’s test tool connected
1E|lamp|Check-engine lamp|Y/B|Below 2.5 V lit, about 12 V off
1F|test|Diagnosis connector (fault codes)|W/Y|Below 2.5 V or about 12 V, with Mazda’s test tool connected
1G|ign|Ignition, cylinders 1 and 4|BR/Y|0 V key on, about 0.2 V at idle
1H|ign|Ignition, cylinders 2 and 3|BR|0 V key on, about 0.2 V at idle
1I|nc|Not used
1J|relay|A/C relay|L/B|Below 2.5 V with the A/C on, about 12 V off
1K|test|Diagnosis connector (test switch)|LG/Y|About 12 V normally, 0 V in self-test
1L|nc|Not used
1M|nc|Not used|||The board has its speed input here, for the later cars. This car has no wire.
1N|gnd_sw|Throttle switch, idle contact|R|0 V pedal up, about 12 V pedal pressed|With the kit’s throttle sensor, this wire carries 5 V to the sensor instead.|Fed with 5 V through a 270 Ω resistor. The board does not read the switch.
1O|bat_sw|Brake light switch|G|0 V released, about 12 V pressed
1P|gnd_sw|Power steering pressure switch|L/Y|About 12 V, 0 V while the steering is turned
1Q|gnd_sw|A/C switch|LG/B|Below 2.5 V with the A/C on, about 12 V off (blower on)
1R|relay|Cooling fan relay|B/G|0 V with the fan running (coolant above 97 °C), about 12 V off|On the factory car this wire is an input: a coolant switch grounds the fan relay, and the ECU only watches it.|Drives the same wire, so the board can start the fan too. The factory switch still works.
1S|gnd_sw|Heater blower switch|L/O|0 V on medium or higher, about 12 V off or low
1T|nc|Not used
1U|bat_sw|Headlight switch|R/B|About 12 V with the lights on, 0 V off
1V|gnd_sw|Clutch and neutral switches|BR/W. Automatic: B/L|{BOTH}|On an automatic: near 0 V in N or P.
2A|gnd|Ground, injectors|B|0 V
2B|gnd|Ground, outputs|B|0 V
2C|gnd|Ground, computer|B/LG|0 V
2D|sgnd|Ground, sensors|B/LG|0 V
2E|hall|Crank angle signal (Mazda: Ne)|W|0 or 5 V key on, about 2 V average at idle|The sensor sits on the end of a camshaft. Four pulses per turn of the cam, so one for every half turn of the crank. Mazda describes it as optical: a slotted disc turns between a light and a light sensor.
2F|gnd|Ground on this board|||The car has no wire here.
2G|hall|Cylinder signal (Mazda: G)|Y/L|0 or 5 V key on, about 1.5 V average at idle|{NA_G} Same sensor as 2E. Mazda describes it as optical: a slotted disc turns between a light and a light sensor.
2H|test|California or other states|R/W|0 V on California cars, about 2 V open on others|A link in the harness, not a sensor. Mazda’s table and its wiring diagram disagree about which states have it.
2I|igf|Igniter reply|B/W|Below 0.5 V key on, about 1 V at idle|Not read by this board. A solder jumper can put the tachometer signal here, for cars converted to one coil per plug.
2J|nc|Not used
2K|v5|5 V sensor supply|LG/R|4.5 to 5.5 V
2L|pot|Throttle sensor signal|LG/W|Original switch: about 5 V pedal up, 0 V at full throttle|Manual cars left the factory with a full-throttle switch here, not a sensor. The kit’s throttle sensor turns it into a real 0 to 5 V signal.
2M|pot|Throttle sensor signal, automatic|R/B|About 0.5 V pedal up, about 4.0 V at full throttle|Joined to 2L on this board.
2N|o2|Oxygen sensor|R/L|0 to 1 V warm. 0.5 to 1 V accelerating, 0 to 0.4 V slowing down
2O|analog|Airflow meter|R|About 3.8 V key on, about 3.3 V at idle|A flap in the intake turns a variable resistor. The voltage falls as more air flows. The board works out the air from its MAP sensor instead.|Goes to a solder jumper, which can join it to an analog input.
2P|ntc|Intake air temperature|R/G|About 2.5 V at 20 °C|The sensor is inside the airflow meter.
2Q|ntc|Coolant temperature|L/W|About 2.5 V at 20 °C, about 0.4 V warm
2R|nc|Not used
2S|nc|Not used
2T|nc|Not used|||The board has its fuel pump output here, for the later cars. On this car the airflow meter switches the pump.
2U|inj|Injectors 1 and 3|Y|Battery voltage, dipping to 0 V with each shot|Two injectors on one wire.
2V|inj|Injectors 2 and 4|Y/B|Battery voltage, dipping to 0 V with each shot|Two injectors on one wire.
2W|idle|Idle valve|L/O|About 7 V key on, about 9 V at idle
2X|sol|Fuel vapour purge valve|Y/R|About 12 V key on and at idle
2Y|inj|Injector 3, 1993 California cars only|||No wire on the other cars. On this board driver Q3 is connected to it through R238.
2Z|at|Injector 4 on 1993 California cars. Automatic gearbox computer on other automatics|LG|Gearbox computer: 0 V key on|No wire on other manual cars. On this board driver Q4 is connected to it through R239: take R239 off for an automatic that is not a 1993 California car.''',

'9495': f'''
1A|back|Memory supply|L/R|Battery voltage, always
1B|pwr|Main power, from the main relay|W/R|0 V key off, battery voltage key on
1C|key|Starter signal|V|About 10 V while cranking, 0 V with the key on
1D|test|Diagnosis connector (monitor lamp)|W/G|4.5 to 5.5 V or battery voltage, with Mazda’s test tool connected
1E|lamp|Check-engine lamp|Y/B|Below 2.5 V lit, battery voltage off|The fault codes blink out on this wire too.
1F|nc|Not used
1G|ign|Ignition, cylinders 1 and 4|BR/Y|0 V key on, about 0.2 V at idle
1H|ign|Ignition, cylinders 2 and 3|BR|0 V key on, about 0.2 V at idle
1I|at|Automatic gearbox computer (engine cold signal)|L/W|Below 1.0 V with the coolant below 60 °C
1J|relay|A/C relay|L/B|Below 2.5 V with the A/C on, battery voltage off
1K|test|Manual or automatic|B in 1994, B/LG in 1995|Below 1.0 V on a manual, battery voltage on an automatic|A link in the harness, not a sensor.
1L|relay|Cooling fan relay|B/G|Below 1.0 V with the fan running (coolant above 97 °C), battery voltage off
1M|speed|Vehicle speed|G/R|2 to 5 V average while driving. 1 or 7 V stopped
1N|gnd_sw|Throttle switch, idle contact|R|0 V pedal up, battery voltage pedal pressed
1O|bat_sw|Brake light switch|G/B|0 V released, battery voltage pressed
1P|gnd_sw|Power steering pressure switch|L/Y|Battery voltage, 0 V while the steering is turned
1Q|gnd_sw|A/C switch|LG/B|Below 2.5 V with the A/C on, battery voltage off (blower on)
1R|sol|EGR valve, vent solenoid|Y/B in 1994, Y in 1995|Battery voltage at idle
1S|gnd_sw|Heater blower switch|L/O|0 V on medium or higher, about 12 V off or low
1T|sol|EGR valve, vacuum solenoid|Y/R|Battery voltage at idle
1U|bat_sw|Headlight switch|R/B|About 12 V with the lights on, 0 V off
1V|gnd_sw|Clutch and neutral switches|BR/W|{BOTH}|On an automatic: near 0 V in N or P.
2A|gnd|Ground, injectors|B|0 V
2B|gnd|Ground, outputs|B|0 V
2C|gnd|Ground, computer|B/LG|0 V
2D|sgnd|Ground, sensors|B/L|0 V
2E|hall|Crank angle signal (Mazda: SGT)|W|0 or 5 V key on, about 2 V average at idle|The sensor sits on the end of a camshaft. Four pulses per turn of the cam, so one for every half turn of the crank. Mazda does not name the type; owners report a Hall sensor.
2F|sgnd|Airflow sensor ground|B/R|Below 1.0 V|It changes to black/light green further along the harness.
2G|hall|Cylinder signal (Mazda: SGC)|Y/L|0 or 5 V key on, about 1.5 V average at idle|{NA_G} Same sensor as 2E. Mazda does not name the type; owners report a Hall sensor.
2H|test|Diagnosis connector (test switch)|LG/Y|Battery voltage normally, 0 V in self-test
2I|igf|Igniter reply|B/W|Below 0.5 V key on, about 1 V at idle|Not read by this board. A solder jumper can put the tachometer signal here, for cars converted to one coil per plug.
2J|posn|EGR valve position|LG/R|About 1.0 V key on, 0 to 5 V running
2K|v5|5 V sensor supply|LG/W|4.5 to 5.5 V
2L|gnd_sw|Rear window defroster|L/R|Battery voltage off, below 1.0 V on
2M|pot|Throttle position|R/B|0.1 to 1.0 V pedal up, 3.1 to 4.5 V at full throttle
2N|o2|Oxygen sensor|R/L|0 to 1 V warm. 0.5 to 1 V accelerating, 0 to 0.4 V slowing down
2O|analog|Mass airflow sensor|R in 1994, R/W in 1995|Below 1.0 V key on, 1.0 to 2.0 V at idle|A hot wire in the intake: the more air cools it, the higher the voltage. The board works out the air from its MAP sensor instead.
2P|ntc|Intake air temperature|R/B|About 2.5 V at 20 °C|The sensor is inside the airflow sensor.
2Q|ntc|Coolant temperature|L/W|About 2.5 V at 20 °C, about 0.4 V warm
2R|sol|Fuel pressure solenoid (PRC)|Y/G|Battery voltage. Below 1.0 V for 150 seconds after a hot start|Raises the fuel pressure after a hot start, against vapour in the fuel rail.
2S|relay|Condenser fan relay|L/W|Below 1.0 V with the fan running (coolant above 108 °C), battery voltage off
2T|relay|Fuel pump relay|LG|Battery voltage key on, about 0 V with the engine running
2U|inj|Injector 1|Y|Battery voltage, dipping to 0 V with each shot
2V|inj|Injector 2|Y/B|Battery voltage, dipping to 0 V with each shot
2W|idle|Idle valve|L/O|About 7 V key on, about 9 V at idle
2X|sol|Fuel vapour purge valve|Y/R|Battery voltage key on and at idle
2Y|inj|Injector 3|G/W|Battery voltage, dipping to 0 V with each shot
2Z|inj|Injector 4|G|Battery voltage, dipping to 0 V with each shot''',

'9697': f'''
1A|relay|Cooling fan relay|B/G|Below 1.0 V with the fan running (coolant above 97 °C or A/C on), battery voltage off
1B|relay|Condenser fan relay|L/W|Below 1.0 V with the fan running (coolant above 108 °C or A/C on), battery voltage off
1C|bat_sw|Starter signal|V||1996 cars only; 1997 cars have no wire here. It comes from the starter circuit through the ST SIGN fuse and tells the ECU the engine is being cranked.
1D|ser|Diagnosis data (K-line)|W/B
1E|lamp|Check-engine lamp|Y/B|Below 2.0 V lit, battery voltage off
1F|nc|Not used
1G|relay|A/C relay|L/B|Below 2.0 V with the A/C running, battery voltage off
1H|bat_sw|Headlight switch|R/B|Below 1.0 V off, battery voltage on
1I|test|Diagnosis connector (TEN)|LG/Y|Battery voltage open, below 1.0 V when bridged to ground
1J|bat_sw|Rear window defroster switch|R/W|Below 1.0 V off, battery voltage on|1996 cars only; 1997 cars have no wire here.
1K|gnd_sw|A/C switch|LG/B|About 2.0 V with the A/C and blower on, battery voltage off
1L|gnd_sw|Clutch and neutral switches|BR/W|{BOTH}|On an automatic: near 0 V in N or P.
1M|speed|Vehicle speed|G/R|About 3.0 V average while driving. About 7.0 V or below 1.5 V stopped
1N|nc|Not used
1O|gnd|Manual or automatic|B/LG|Below 1.0 V on a manual, battery voltage on an automatic|On manual cars this wire goes to ground in the harness. The board joins it to its own ground.
1P|gnd_sw|Heater blower switch|L/O|Below 1.0 V on second speed or higher, battery voltage off or first speed
1Q|bat_sw|Brake light switch|G/B|Below 1.0 V released, battery voltage pressed
1R|at|Automatic gearbox computer (fault signal)|G|Below 1.0 V, or pulsing
1S|nc|Not used
1T|at|Automatic gearbox computer (test mode)|G/L|Battery voltage key on
1U|relay|Fuel pump relay|LG|Battery voltage key on, below 1.0 V cranking and running
1V|nc|Not used
3A|nc|Not used
3B|analog|Mass airflow sensor|R/W|0.5 V key on, 1.0 to 2.0 V at idle|A hot wire in the intake: the more air cools it, the higher the voltage. The board works out the air from its MAP sensor instead.
3C|o2|Front oxygen sensor|R/G in 1996, L/R in 1997|0 to 1.0 V. 0.5 to 1.0 V accelerating, 0 to 0.5 V slowing down
3D|o2|Rear oxygen sensor|R/L|0 to 1.0 V|Behind the catalytic converter.
3E|nc|Not used
3F|pot|Throttle position|R/B|0.1 to 1.1 V closed, 3.0 to 4.6 V wide open
3G|ntc|Coolant temperature|L/W|3.0 to 3.1 V at 20 °C, 0.2 to 1.0 V warm
3H|analog|Air pressure (EGR boost sensor)|BR/B|3.9 to 4.0 V near sea level
3I|v5|5 V sensor supply|LG/W|About 5.0 V
3J|posn|EGR valve position|LG/R|0.7 to 0.8 V key on and at idle
3K|ntc|Intake air temperature|R/B|2.3 to 2.4 V at 20 °C|The sensor is inside the airflow sensor.
3L|gnd_sw|Throttle switch, idle contact|R|Below 1.0 V pedal up, battery voltage pedal pressed
3M|heat|Front oxygen sensor heater|R/W|Below 2.0 V key on and at idle
3N|analog|EGR pressure (EGR boost sensor)|B/Y|4.0 V key on, 1.0 to 1.5 V at idle
3O|sgnd|Ground, sensors|B/L|Below 1.0 V
3P|gnd_sw|Power steering pressure switch|L/Y|Battery voltage, below 1.0 V while the steering is turned
4A|gnd|Ground, computer|B/LG|Below 1.0 V
4B|pwr|Main power, from the main relay|W/R|Below 1.0 V key off, battery voltage key on
4C|gnd|Ground, injectors|B|Below 1.0 V
4D|gnd|Ground, outputs|B|Below 1.0 V
4E|vr|Crank pulley sensor −|Y/B in 1996, G/O in 1997|Below 1.0 V key on and at idle|The coil measures 500 to 600 Ω at 20 °C. Mazda used it to spot misfires. The engine runs from the cam sensor on 4F and 4G.
4F|hall|Crank angle signal (Mazda: SGT)|W|0 or about 5.0 V key on, about 2.0 V average at idle|The sensor sits on the end of a camshaft. Four pulses per turn of the cam, so one for every half turn of the crank. Mazda does not name the type; owners report a Hall sensor.
4G|hall|Cylinder signal (Mazda: SGC)|Y/L|0 or about 5.0 V key on, about 1.5 V average at idle|It tells the ECU which cylinder is next. Same sensor as 4F. Two pulses per turn of the cam, says Mazda’s 1996 manual, one short and one long (its 1997 manual says one); our firmware expects two. Not confirmed on a car. Mazda does not name the type; owners report a Hall sensor.
4H|vr|Crank pulley sensor +|Y/W in 1996, G/B in 1997|Below 1.0 V key on and at idle|The other end of the coil on 4E.
4I|back|Memory supply|L/R|Battery voltage, always
4J|sol|Fuel pressure solenoid (PRC)|Y/G|Battery voltage. Below 3.0 V for about 149 seconds after a hot start
4K|nc|Not used
4L|tach|Tachometer|B/W|0 or about 11 V key on, about 6 V average at idle
4M|nc|Not used
4N|ign|Ignition, cylinders 1 and 4|BR/Y|Below 1.0 V key on, about 0.2 V at idle
4O|sol|EGR valve, vent solenoid|Y|Battery voltage key on and at idle
4P|sol|EGR valve, vacuum solenoid|Y/W|Battery voltage key on and at idle
4Q|idle|Idle valve|L/O|About 10 V key on, about 4.8 V at warm idle|Those are the 1997 values. Mazda’s 1996 table has them the other way round: below 4.8 V key on, about 10 V at idle.
4R|ign|Ignition, cylinders 2 and 3|BR|Below 1.0 V key on, about 0.2 V at idle
4S|nc|Not used
4T|sol|Fuel vapour purge valve|Y/R|Battery voltage key on and at idle
4U|inj|Injector 1|Y|Battery voltage, dipping to 0 V with each shot
4V|inj|Injector 2|Y/B|Battery voltage, dipping to 0 V with each shot
4W|inj|Injector 3|G/W|Battery voltage, dipping to 0 V with each shot
4X|inj|Injector 4|G|Battery voltage, dipping to 0 V with each shot
4Y|at|Automatic gearbox computer (coolant signal)|L/W|Below 1.5 V with the coolant below 50 °C, above 1.5 V over 60 °C
4Z|heat|Rear oxygen sensor heater|V|Battery voltage below 70 °C coolant, below 2.0 V above|1997 cars only; 1996 cars have no wire here.''',

'9900': f'''
1A|back|Memory supply|L/R|Battery voltage, always
1B|pwr|Main power, from the main relay|W/R|Battery voltage key on
1C|nc|Not used
1D|ser|Diagnosis data (K-line)|G/W
1E|lamp|Check-engine lamp|W/L|Below 1.0 V lit, battery voltage off
1F|bat_sw|Brake light switch|G|Below 1.0 V released, battery voltage pressed
1G|gnd_sw|Power steering pressure switch|BR|Battery voltage, below 1.0 V with the wheel fully turned
1H|back|Battery feed, from the fuel injection fuse|G/R|Battery voltage, always|From the wiring diagram, not from Mazda’s table: it branches off before the main relay.
1I|relay|Condenser fan relay|L/W|Below 1.0 V with the fan running (coolant above 108 °C or A/C on), battery voltage off
1J|nc|Not used
1K|at|Automatic gearbox computer|V/G
1L|test|Diagnosis connector (TEN)|BR/Y|Battery voltage open
1M|nc|Not used
1N|at|Automatic gearbox computer|P/B
1O|field|Alternator field control|GY/R|About 0 V key on, rises with electrical load
1P|gnd_sw|A/C request|LG/B|Below 1.0 V with the A/C and blower on, battery voltage off
1Q|lamp|Charge warning lamp|BR/R|Below 1.0 V key on (lit), battery voltage at idle
1R|relay|Cooling fan relay|R/G|Below 1.0 V with the fan running (coolant above 97 °C or A/C on), battery voltage off
1S|relay|A/C relay|L/B|Below 1.0 V with the A/C running
1T|unk|Alternator output sense|GY|Below 1.0 V key on, slightly above battery voltage at idle|Mazda’s computer watched the alternator here.
1U|heat|Front oxygen sensor heater|V/Y|Below 1.0 V while heating
1V|gnd_sw|Neutral switch|V|Below 1.0 V in neutral, battery voltage in gear
2A|analog|Fuel tank pressure|R/G|About 2.5 V with no pressure in the tank
2B|ntc|Intake air temperature|P/L|2.3 to 2.4 V at 20 °C, 1.9 V at 30 °C|A separate two-wire sensor on the air filter box.
2C|o2|Front oxygen sensor|L|0 to 1.0 V. 0.5 to 1.0 V accelerating, 0 to 0.5 V slowing down
2D|speed|Vehicle speed|W/B|About 2.5 V average while driving. Below 1.0 V or about 5.0 V stopped
2E|ntc|Coolant temperature|R/L|About 3.0 V at 20 °C, about 0.9 V at 80 °C
2F|knock|Knock sensor|W|About 2.4 V with Mazda’s computer
2G|nc|Not used
2H|hall|Cam signal|GY/L|Below 1.0 V or about 5.0 V key on|{NB_CAM} It has its own electronics; Haltech lists it as a Hall sensor.
2I|v5|5 V sensor supply|LG/R|About 5.0 V
2J|hall|Crank signal|GY/R|0 or 5 V key on, depending on where the engine stopped. About 4.8 V average at idle|{NB_CRK} The line rests at 5 V and dips to 0 V as each tooth passes. It has its own electronics; Haltech lists it as a Hall sensor.
2K|tach|Tachometer|G/O|Below 1.0 V key on, about 5.0 V average at idle
2L|analog|Mass airflow sensor|LG/B|0.9 to 2.0 V key on, 1.7 to 2.4 V at idle|A hot wire in the intake: the more air cools it, the higher the voltage. The board works out the air from its MAP sensor instead.
2M|sol|EGR valve, coil 1|V|Below 1.0 V|One of four coils of a stepper motor. The valve turns one step each time the coils change over.
2N|sol|EGR valve, coil 2|W/G|Battery voltage|See 2M.
2O|sol|EGR valve, coil 3|P/B|Battery voltage|See 2M.
2P|sol|EGR valve, coil 4|P|Below 1.0 V|See 2M.
3A|gnd|Ground, injectors|B/Y|Below 1.0 V
3B|gnd|Ground, computer|B/Y|Below 1.0 V
3C|gnd|Ground, outputs|B/L|Below 1.0 V
3D|nc|Not used
3E|pot|Throttle position|G/B|0.1 to 1.1 V closed, 3.0 to 4.6 V wide open
3F|sgnd|Ground, sensors|B/R|Below 1.0 V
3G|ign|Ignition, cylinders 1 and 4|BR/Y|Below 1.0 V key on, about 0.2 V at idle
3H|ign|Ignition, cylinders 2 and 3|BR|Below 1.0 V key on, about 0.2 V at idle
3I|gnd_sw|Clutch switch|BR/W|Battery voltage pedal up, below 1.0 V pressed
3J|o2|Rear oxygen sensor|R|0 to 1.0 V|Behind the catalytic converter.
3K|posn|Fuel level|BR/B|0.2 to 0.5 V full, 1.8 to 2.8 V half, 3.4 to 4.4 V empty
3L|sol|Fuel vapour purge valve|BR/R|Battery voltage
3M|idle|Idle valve, switched side|O|Battery voltage in Mazda’s table|Mazda’s table calls this the supply side and 3O the switched side; this board uses them the other way round. The valve is a plain coil and works either way.
3N|relay|Fuel pump relay|LG|Battery voltage key on, below 1.0 V cranking and running
3O|feed|Idle valve supply|V/R|About 7.5 V key on, about 11.0 V at idle in Mazda’s table|See 3M.
3P|nc|Not used
3Q|sol|Intake runner valve (VICS)|W/L|Below 1.0 V under 5,250 rpm, battery voltage above|Changes the length of the intake runners. The firmware does not drive it yet.
3R|nc|Not used
3S|analog|Air and EGR pressure (EGR boost sensor)|GY|4.1 to 4.3 V or 3.0 to 3.4 V|One sensor for both, switched by the valve on 3T.
3T|sol|Valve for the EGR boost sensor|GY/B|Battery voltage
3U|sol|Charcoal canister shut-off valve|L/O|Battery voltage
3V|heat|Rear oxygen sensor heater|R/Y|Battery voltage key on, below 1.0 V while heating
3W|inj|Injector 1|Y/B|Battery voltage, dipping to 0 V with each shot
3X|inj|Injector 2|V/G|Battery voltage, dipping to 0 V with each shot
3Y|inj|Injector 3|Y/R|Battery voltage, dipping to 0 V with each shot
3Z|inj|Injector 4|Y/G|Battery voltage, dipping to 0 V with each shot''',

'0105': f'''
2A|inj|Injector 1|Y/B|Battery voltage, dipping to 0 V with each shot
2B|relay|Cooling fan relay|R/Y|Below 1.0 V with the fan running, battery voltage off
2C|relay|Condenser fan relay|L/W|Below 1.0 V with the fan running, battery voltage off
2D|inj|Injector 2|V/G|Battery voltage, dipping to 0 V with each shot
2E|sol|EGR valve, coil 1|LG|Below 1.0 V|One of four coils of a stepper motor. The valve turns one step each time the coils change over.
2F|sol|EGR valve, coil 2|W/G|Battery voltage|See 2E.
2G|inj|Injector 3|Y/R|Battery voltage, dipping to 0 V with each shot
2H|sol|EGR valve, coil 3|P/B|Battery voltage|See 2E.
2I|sol|EGR valve, coil 4|P|Below 1.0 V|See 2E.
2J|inj|Injector 4|Y/G|Battery voltage, dipping to 0 V with each shot
2K|relay|A/C relay|L/B|Below 1.0 V with the A/C running, battery voltage off
2M|relay|Fuel pump relay|R/W|Battery voltage key on, below 1.0 V cranking and running|On 2003–05 cars without an immobiliser, Mazda’s diagrams show the pump on 2O instead.
2N|sol|Intake tumble valve (VTCS)|B/W|Battery voltage at warm idle, below 1.0 V cold at 3,500 rpm|Closes flaps in the intake on a cold engine, for cleaner running.
2O|relay|Fuel pump relay, cars without immobiliser|R|Not in Mazda’s table|2003–05 only; no wire in 2001–02. Mazda’s 2003–05 wiring diagrams run the fuel pump from this pin on cars without an immobiliser, and from 2M on cars with one. Its voltage tables list only 2M. Check which one your car has.
2P|feed|Idle valve supply|O|0 to 12 V pulses with Mazda’s computer|The board gives it steady battery voltage and pulses the other wire, 2Q.
2Q|idle|Idle valve, switched side|V/R
2R|lamp|Check-engine lamp|W/L|Below 1.0 V lit, battery voltage off
3A|gnd|Ground, injectors|B|Below 1.0 V
3B|gnd|Ground, computer|B/R|Below 1.0 V
3C|sol|Fuel vapour purge valve|G/Y|Pulses between 0 V and battery voltage
3D|sol|Valve for the EGR boost sensor|GY/B|Battery voltage
3E|sol|Charcoal canister shut-off valve|L/O|Battery voltage key on|2001–02 only.
3F|ign|Ignition, cylinders 1 and 4|BR/W|Pulses of about 4 to 5 V
3H|relay|Main relay|L/O|Battery voltage key off, below 1.0 V key on|2003–05 only. The ECU switches its own power: it stays on for a moment after the key goes off.
3I|ign|Ignition, cylinders 2 and 3|B/Y|Pulses of about 4 to 5 V
3J|heat|Front oxygen sensor heater|B/O|Below 1.0 V while heating
3K|sol|Fuel vapour leak test pump|Y/B|Battery voltage key on and at idle|2003–05 only. The ECU drives the pump itself, without a relay.
3L|nc|Not used
3M|field|Alternator field control|GY/R|Pulses that lengthen with electrical load
3N|nc|Not used
3O|tach|Tachometer|G/O|Pulses between 0 and about 12 V
3P|heat|Rear oxygen sensor heater|W/B|Battery voltage key on, below 1.0 V while heating
3Q|ser|Diagnosis data (K-line)|G/W
3S|ser|Immobiliser data|R/B
3T|speed|Vehicle speed|G/R|Pulses between 0 and about 5 V while driving
3U|lamp|Charge warning lamp|BR/R|Below 1.0 V key on (lit), battery voltage running
3V|hall|Cam signal (Mazda: SGC)|GY/L|Pulses between 0 and 5 V|{NB_CAM} The variable valve timing moves these pulses, and the ECU measures by how much. It has its own 12 V supply and electronics. Mazda’s wiring manual calls it a magnetic pickup, Haltech a Hall sensor.
3W|nc|Not used
3X|nc|Not used
3Y|hall|Crank signal (Mazda: NE)|V/W|Rests at about 5 V, dips to 0 V as each tooth passes|{NB_CRK} It has its own 12 V supply and electronics. Mazda’s wiring manual calls it a magnetic pickup, Haltech a Hall sensor.
3Z|nc|Not used
4A|gnd|Ground, outputs|B/L|Below 1.0 V
4AA|o2|Rear oxygen sensor|R|0 to 1.0 V|Behind the catalytic converter.
4AB|analog|Fuel tank pressure|R/G|About 2.5 V with no pressure in the tank|2001–02 only.
4AC|ser|From the automatic gearbox computer|V/G||Automatics only. On turbo (Mazdaspeed) cars this is the diagnosis (TEN) wire.
4AD|posn|Fuel level|BR/B|0.2 to 0.5 V full, 1.8 to 2.8 V half, 3.4 to 4.4 V empty
4AE|analog|Air and EGR pressure (EGR boost sensor)|L/Y|4.1 to 4.3 V for outside air near sea level, 3.0 to 3.4 V with vacuum
4AF|pwr|Main power, from the main relay|W/R. 2005 without turbo: B|Below 1.0 V key off, battery voltage key on|Careful: plain black is main power on a 2005 car without a turbo, not ground.
4AG|back|Memory supply|L/R|Battery voltage, always
4AH|sol|Fuel vapour leak test valve|R/G|Battery voltage|2003–05 only.
4B|bat_sw|Brake light switch|G|Below 1.0 V released, battery voltage pressed
4C|gnd_sw|Power steering pressure switch|BR|Battery voltage, below 1.0 V with the wheel fully turned
4D|feed|Valve timing (VVT) valve supply|Y|0 to 12 V pulses with Mazda’s computer|The board gives it steady battery voltage and pulses the other wire, 4R. On turbo (Mazdaspeed) cars it feeds the wastegate valve.
4E|test|Diagnosis connector (TEN)|BR/Y|Battery voltage open|On turbo (Mazdaspeed) cars this is the wastegate valve.
4F|gnd_sw|A/C request|LG/B|Below 1.0 V with the A/C and blower on, battery voltage off
4H|gnd_sw|Neutral switch|V|Below 1.0 V in neutral, battery voltage in gear
4I|gnd_sw|Clutch switch|W/G|Battery voltage pedal up, below 1.0 V pressed
4J|gnd_sw|Vacuum switch for the tumble valve (VTCS)|O|Battery voltage key on and at warm idle, below 1.0 V cold at 3,500 rpm
4K|nc|Not used
4L|v5|5 V sensor supply|LG/R|About 5.0 V
4M|knock|Knock sensor|W|About 2.4 V with Mazda’s computer
4N|ntc|Intake air temperature|P/L. 2005 without turbo: B/L|2.3 to 2.4 V at 20 °C, 1.9 V at 30 °C|A separate two-wire sensor on the air filter box. Turbo (Mazdaspeed) cars are wired differently.
4O|sgnd|Ground, sensors|B/R|Below 1.0 V
4P|ntc|Coolant temperature|R/L|About 3.0 V at 20 °C, about 0.9 V at 80 °C
4R|sol|Valve timing (VVT) valve, switched side|V/Y||A valve that lets oil pressure turn the intake cam. The ECU pulses it to hold the cam where it wants it. On turbo (Mazdaspeed) cars this wire is a second air temperature sensor.
4S|key|Ignition switch|B/W|Below 1.0 V key off, battery voltage key on|2003–05 only.
4T|unk|Alternator output sense|GY|Below 1.0 V key on, 3 to 8 V at idle|Mazda’s computer watched the alternator here.
4U|nc|Not used
4V|pot|Throttle position|G/B|0.1 to 1.1 V closed, 3.0 to 4.6 V wide open|Mazda’s 2003 table lists it as 4Y. Its 2001 and 2002 tables say 4V, and the plug has no 4Y.
4W|o2|Front oxygen sensor|L|0 to 1.0 V. 0.5 to 1.0 V accelerating, 0 to 0.5 V slowing down
4X|analog|Mass airflow sensor|P. 2005 without turbo: B|0.9 to 2.0 V key on, 1.7 to 2.4 V at idle|A hot wire in the intake: the more air cools it, the higher the voltage. The board works out the air from its MAP sensor instead.
4Z|ser|To the automatic gearbox computer|P/B||Automatics only. No wire on turbo (Mazdaspeed) cars.''',
}

# the board's own connectors, the same on every year: pin: [name, type, text]
G, N = 'Ground', 'Not connected'
BOARD = {
 'J202': {
  '1': ['RT, trim resistor', 'Bosch LSU 4.9, green wire on the AEM harness', 'A resistor in the sensor’s plug, set at the factory, that says how this sensor differs from the ideal one. The board uses it to correct the reading.'],
  '2': ['H−, heater', 'Bosch LSU 4.9, white wire on the AEM harness', 'The ground side of the sensor’s heater. The board switches it in fast pulses to hold the tip at about 780 °C.'],
  '3': ['VM, virtual ground', 'Bosch LSU 4.9, orange wire on the AEM harness', 'The shared return of the pump cell and the measuring cell. The board holds it at a steady middle voltage, so current can flow both ways. It is not ground.'],
  '4': [N, '', 'An empty position in the plug.'],
  '5': ['IP, pump current', 'Bosch LSU 4.9, red wire on the AEM harness', 'The board pushes a current of a few thousandths of an amp through the sensor to pump oxygen in or out. How much it takes, and which way, gives the air-fuel ratio.'],
  '6': ['UN, measuring cell', 'Bosch LSU 4.9, black wire on the AEM harness', 'A small voltage against VM that shows whether the gas in the sensor’s chamber is rich or lean. The board adjusts the pump current to keep it at 0.45 V. The same wire tells it the tip temperature.'],
  '7': [N, '', 'An empty position in the plug.'],
  '8': ['H+, heater', 'Bosch LSU 4.9, brown wire on the AEM harness', 'Battery voltage for the sensor’s heater, through a self-resetting fuse.']},
 'J205': {
  '1': ['Ignition 3', KINDS['ign'][0], 'For one coil per plug: the signal for cylinder 2’s coil. High charges the coil, and the spark fires as it drops. Use coils with a built-in igniter.'],
  '2': ['Ignition 4', KINDS['ign'][0], 'For one coil per plug: the signal for cylinder 4’s coil. High charges the coil, and the spark fires as it drops. Use coils with a built-in igniter.'],
  '3': ['Boost valve', 'Output, fast pulses to ground', 'Wire the valve between here and pin 11. The longer each pulse, the further it opens. The diode for the coil is on the board.'],
  '4': ['Alternator or spare output', 'Output, switches to ground', 'The same signal as the alternator wire on 1999–2005 and the fuel pressure solenoid wire on 1994–95. Free on the other years.'],
  '5': ['Relay output', 'Output, switches to ground', 'Wire a relay coil between here and 12 V. The same signal as the intake runner valve on 1999–2000 and the main relay on 2003–05.'],
  '6': ['Knock sensor', KINDS['knock'][0], KINDS['knock'][1] + ' On 1999–2005 the car’s own sensor is already on this input.'],
  '7': ['Spare analog input (AFR)', 'Input, analog voltage: 0 to 5 V', 'For a gauge or sensor that sends 0 to 5 V, such as a second wideband.'],
  '8': ['Flex-fuel sensor', 'Input, digital pulses', 'The sensor sends 50 pulses a second on plain petrol and 150 on pure ethanol. The length of each pulse gives the fuel temperature. The 5.1 kΩ pull-up to 5 V is on the board.'],
  '9': ['Nitrous arming switch', 'Input, switch to battery', '12 V means armed. With nothing connected, a resistor holds it at 0 V: not armed.'],
  '10': ['5 V sensor supply', 'Power out: 5 V', 'For sensors only. The same protected 5 V as the car’s own sensors.'],
  '11': ['12 V supply', 'Power out: battery voltage', 'On with the ECU, through a self-resetting 1.1 A fuse.'],
  '12': [G, '', 'Use this one for anything that draws power.'],
  '13': [G, '', ''],
  '14': [G, '', 'Keep this one for sensors.'],
  '15': ['CAN H', 'Two-way data, 500 kbit/s', 'One of a pair with pin 16. Both rest at 2.5 V; for each bit this one rises to about 3.5 V while the other falls to about 1.5 V. The receiver looks at the difference, so noise on both cancels out.'],
  '16': ['CAN L', 'Two-way data, 500 kbit/s', 'The other half of the pair on pin 15.']},
 'J204': {k: v for ks, v in [
  ('A1 A12 B1 B12', [G, '', '']), ('S1', ['Metal shell', 'Ground', '']),
  ('A4 A9 B4 B9', ['USB power', 'Power in: 5 V from the computer', 'Enough to run the processor on the bench, without the car.']),
  ('A5 B5', ['CC', 'Plug detection', 'A 5.1 kΩ resistor to ground here tells the computer that a device is plugged in. There are two, so the plug works either way up.']),
  ('A6 B6', ['USB data +', 'Two-way data', 'To the main processor, for TunerStudio and firmware updates.']),
  ('A7 B7', ['USB data −', 'Two-way data', 'The other half of the data pair.']),
  ('A8 B8', [N, '', 'A spare wire in the USB-C standard.'])] for k in ks.split()},
 'J4': {
  '1': ['Data 2', 'Not used', 'Only used in the card’s faster mode.'], '2': ['Card select', 'Output, 0 or 3.3 V', 'Low while the processor talks to the card.'],
  '3': ['Data to the card', 'Output, 0 or 3.3 V', ''], '4': ['3.3 V', 'Power out', ''], '5': ['Clock', 'Output, 0 or 3.3 V', 'One bit moves with each beat.'],
  '6': [G, '', ''], '7': ['Data from the card', 'Input, 0 or 3.3 V', ''], '8': ['Data 1', 'Not used', 'Only used in the card’s faster mode.'], '9': ['Metal shell', 'Ground', '']},
}
for ref, who in (('J3', 'main processor'), ('J102', 'wideband processor')):
    BOARD[ref] = {
     '1': ['3.3 V', 'Power, for the programmer to sense', ''],
     '2': ['SWDIO, data', 'Two-way data, 0 or 3.3 V', f'Carries commands and memory contents between the programmer and the {who}.'],
     '3': ['Reset', 'Input, low resets', f'Pulling it to ground restarts the {who}.'],
     '4': ['SWCLK, clock', 'Input, 0 or 3.3 V', 'The programmer’s beat: one bit moves with each pulse.'],
     '5': [G, '', ''], '6': ['SWO', 'Not connected', 'The trace output of the standard plug.']}

COLOUR = dict(B='black', W='white', R='red', G='green', Y='yellow', BR='brown', L='blue', LG='light green', O='orange', GY='grey', V='violet', P='pink')


def data():
    cars = {}
    for y, text in CARS.items():
        rows = {}
        for line in text.strip().splitlines():
            f = (line.split('|') + [''] * 7)[:7]
            assert f[1] in KINDS and f[0] not in rows and line.count('|') <= 6, line
            # colour codes to words, also inside a phrase such as 'R in 1994, R/W in 1995'
            f[3] = re.sub(r'\b([A-Z]{1,2})(?:/([A-Z]{1,2}))?\b', lambda m: COLOUR[m[1]] + (f' with {COLOUR[m[2]]} stripe' if m[2] else ''), f[3])
            f[3] = f[3][:1].upper() + f[3][1:]
            rows[f[0]] = f[1:]
        cars[y] = rows
    return dict(kinds=KINDS, sources=SOURCES, cars=cars, board=BOARD)


def check(d):
    import pcbnew
    bad = 0
    gnd = {'gnd', 'sgnd'}
    want = {'inj': 'OUT_INJ', 'ign': 'OUT_IGN', 'hall': 'IN_HALL', 'pot': 'IN_TPS', 'v5': 'V5_EXT', 'pwr': 'VBAT_IN', 'tach': 'OUT_TACH', 'idle': 'OUT_IACV',
            'knock': 'IN_KNOCK', 'feed': '_12V', 'field': 'OUT_ALT', 'speed': 'IN_SW1', 'lamp': 'OUT_CEL', 'heat': 'OUT_VVT', 'key': 'VIGN_IN'}
    for y, rows in d['cars'].items():
        b = pcbnew.LoadBoard(os.path.join(HERE, f'../boards/drafts/one-board/one{y}.kicad_pcb'))
        for ref, tab in [('J201', rows)] + list(d['board'].items()):
            f = b.FindFootprintByReference(ref)
            net = {p.GetNumber(): p.GetNetname() for p in f.Pads() if p.GetNumber()}
            for miss in sorted(set(net) ^ set(tab)):
                if ref == 'J201' and y in ('9697', '9900') and miss in net and not net[miss]: continue   # the plug bay these cars leave empty
                print('MISMATCH', y, ref, miss, net.get(miss)); bad += 1
            if ref != 'J201': continue
            for p, (k, name, *_x) in tab.items():
                n = net.get(p, '')
                if n and k in want and want[k] not in n or (n == 'GND') != (k in gnd) or (n and k in ('nc', 'unk', 'at', 'ser', 'back', 'vr')):
                    print('LOOK', y, p, k, name, '|', n)
    print('checked, missing or extra pins:', bad)
    return bad


if __name__ == '__main__':
    d = data()
    with open(os.path.join(HERE, 'pins.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
    print({y: len(r) for y, r in d['cars'].items()}, os.path.getsize(f.name), 'bytes')
    if '--check' in sys.argv: sys.exit(bool(check(d)))
