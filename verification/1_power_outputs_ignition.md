# Track 1: power, outputs and ignition

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Power input, protection and supply rails (daughterboard)

- **PWR-01 A short of the harness 5 V (V5_EXT) also removes the crank and cam pull-ups.** The hall pull-ups (D35) hang
  off the same TLS115 as the TPS, sensor bias and J5-4; one chafed 5 V wire stalls the engine and it will not restart.
  Check: netlist, then bench (short J5-4 with a trigger simulator running). In the repo: VERIFICATION's safety table
  (row "Sensor 5 V shorted to ground") rates this short "OK" and does not mention the trigger. Raised in 1 of 3
  reviews.
  **State: FAIL** (2026-12-21, 7673a5a): the design confirms it: the pull-up diodes D35 are fed from V5_EXT
  (scripts/design.py line 505), and VERIFICATION.md's safety table (row "Sensor 5 V shorted to ground") rates the
  short OK without naming the trigger inputs. The effect on a running engine has not been bench-tested.
- **PWR-02 Reverse battery: the crowbar current's path.** D6 shorts a reversed battery (about 200 A until the car's
  fuse blows) through the 12 V cavity, the VBAT_IN track, castellations and ground pins; the driver body diodes and
  D1/D2 carry 45 A. Nobody compared track or half-hole fusing with the fuse's I2t; VND7NV04 body-diode surge is not in
  its datasheet. In the repo: recorded as low risk, tracks not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **PWR-03 Reverse voltage above 15 V through the injector clamp** (reversed charger or jump pack at 14.4-16 V): the
  1.5SMC16A breaks down from 15.2 V. Check: sim_inj_clamp at -16 V. In the repo: limit stated as 14.6 V; only a
  reversed 12 V battery is covered. Raised in 2 of 3 reviews.
  **State: OPEN**
- **PWR-04 Reverse battery puts about -2 V on PA1** through the battery-sense divider (sensed before D7) while the MCU
  is unpowered. Probably harmless; check the injected current. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-05 One harness 12 V cavity carries everything** (1B, 4B, 1B, 4AF): logic, wideband heater (up to about 4 A
  cold), add-on 12 V and on NB the idle and VVT valve feeds: 5-8 A on a stock logic terminal. Terminal heating; the
  drop makes the battery reading low and move with heater duty (injector dead time, NB alternator target). Check: sum
  per year, terminal rating, drop on a car. In the repo: drop of 0.20-0.50 V recorded for older routing, not
  recomputed for rev 0.24; terminal rating and harness drop not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **PWR-06 Load dump assumed suppressed to 35 V.** Miata alternators may have no central clamp (80-100 V for hundreds
  of ms): D6's energy is exceeded (fails short: fuse blows; or open: buck, TLS115, drivers exposed); above 36-40 V the
  drivers' own clamps conduct through the injectors (25 W each at 45 V). Check: D6 energy against the ISO pulse; scope
  a real alternator. In the repo: recorded as an assumption, open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **PWR-07 Sustained 31-36 V (failed regulator)** makes D6 conduct continuously, fail short and blow the EGI fuse:
  engine stops while driving. Decide whether that is the intended failure. In the repo: only "sustained 39 V unlikely"
  is recorded. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-08 F1's 33 V rating against a 35 V dump while tripped.** In the repo: recorded "not verified", open. Raised in
  1 of 3 reviews.
  **State: OPEN**
- **PWR-09 Buck LMR14020 at 2.18 MHz (R8 10k) against its minimum on-time:** 64-96 ns at 24-36 V in. Pulse skipping,
  ripple or overshoot on +5V (which feeds the sensor trackers and the MAP sensor) in jump starts and dumps. Check:
  datasheet, bench at 24 and 36 V. In the repo: R8 called "fine" on frequency only. Raised in 3 of 3 reviews.
  **State: OPEN**
- **PWR-10 Buck light-load pulse skipping lands in the AM band:** radio hiss with key on. Check: scope SW at light
  load, radio test. In the repo: not examined (EMC listed as not covered). Raised in 2 of 3 reviews.
  **State: OPEN**
- **PWR-11 Input filter (L1 2.2 uH, C17/C18, R7/C16) against the buck's negative input impedance:** oscillation at low
  battery or cranking. Check: Middlebrook check with derated capacitance, bench step. In the repo: not examined.
  Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-12 Ceramic capacitors lose 40-60 % under DC bias** (C22/C23/C59 at 5 V, C17/C18 at 14 V): buck loop margin and
  ripple worse than the "about 30 uF effective" note. Check: makers' bias curves against TI's minimum output
  capacitance. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-13 Buck inductor FXL0530 land pattern never checked against the maker's drawing:** a dead board if it does not
  solder. In the repo: recorded in the earlier reviews (review/2026-11, review/2026-12), open. Raised in 1 of 3
  reviews.
  **State: OPEN**
- **PWR-14 TLS115 output capacitors C25 / C61 are 1 uF 0603:** effective capacitance may fall below the regulator's
  stability minimum; an oscillating sensor 5 V gives noisy MAP, TPS and temperature readings. Check: datasheet window
  and bias curve. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-15 TL431 (U15) SOT-23 pinout against the part actually bought (LCSC C23892).** Some makers swap reference and
  cathode. A swap either kills the board at power-up or silently disables the 3.56 V clamp that every input clamp
  relies on. Check: that maker's datasheet; first board, inject current into +3V3. In the repo: not in the pinout
  audit. Raised in 2 of 3 reviews.
  **State: OPEN**
- **PWR-16 BCP53 (Q20) SOT-223 pinout** (1 B, 2 C, 3 E, tab C assumed): same failure modes. In the repo: not in the
  pinout audit. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-17 Clamp threshold tolerance stack:** worst case 3.47-3.65 V against the LDO's highest output and the MCU's
  3.6 V limit. If the windows overlap, Q20 conducts in normal running (heat, rail sag). Check: worst cases over
  temperature. In the repo: only nominals used. Raised in 2 of 3 reviews.
  **State: OPEN**
- **PWR-18 Q20 at 1.22 W in a 1 W package** when the trim-resistor wire is shorted to 24 V, on a board already 35-50 C
  above air. In the repo: recorded (rev 0.8 table, CHECK), open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **PWR-19 Clamp loop (TL431 + BCP53) stability with 2 x 100 uF on the rail:** oscillation when a fault makes it
  active. Check: SPICE with a real TL431 model or bench injection. In the repo: the simulation used a deliberately
  slow model, for the peak only. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-20 microSD card on +3V3 in a fault:** the clamp holds 3.56 V and peaks at 3.93 V; cards are rated to 3.6 V. In
  the repo: only the MCUs' 4.0 V limit was checked. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-21 LDL1117 (U4) heat:** one SOT-223 feeds both MCUs, the SD card (peaks of several 100 mA), LEDs and CAN, and
  absorbs clamp current; the thermal model assumes 0.25 A. Check: measure +3V3 current while logging. In the repo: not
  examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-22 LDL1117 with 2 x 100 uF (C63, C68):** stability range and slow +3V3 rise (wideband MCU's VDDA-VDD limit at
  power-up). The power-up simulation may leave these capacitors out (it uses about 17.5 uF). In the repo: simulated
  OK, evidence thin. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-23 Analog supply filter (FB1, C12) 8-9 mm from the MCU pin:** ADC noise. In the repo: recorded in TODO known
  faults, open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **PWR-24 Daughterboard fuse F1 (1.1 A resettable) hot:** it holds about half at 85 C and the board runs 35-56 C
  above air; cranking draws 0.45 A at 8 V plus SD writes. A trip resets the ECU during a hot restart. Check: derating
  table against measured current at 6 / 8 / 13.8 V. In the repo: partly recorded; hot-crank margin and current not
  measured. Raised in 3 of 3 reviews.
  **State: OPEN**
- **PWR-25 Deep crank (below about 6 V): sensor 5 V drops out of regulation,** so MAP, TPS and temperatures read wrong
  exactly while cranking. Check: level III crank case for the readings; how the firmware uses MAP in cranking. In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-26 +5V at 3.9 V in a level II crank pulse,** under the 4.5 V minimum of the ignition driver (TC4427) and the
  level shifter. In the repo: recorded (N13, "none needed"); never tested against a real igniter threshold. Raised in
  2 of 3 reviews.
  **State: OPEN**
- **PWR-27 1989-95: harness 1C (starter signal) feeds the ignition-sense / wake input.** If firmware treats it as "key
  on", it is only true while cranking (pump prime, ignition state). Check: what the firmware does with it per year. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-28 2003-05: logic runs from IG1 (4S) through D8 until the main relay closes,** which waits for boot; after a
  fatal error at boot it never closes. Current on a sense-only wire; "key on, nothing works". Check: wiring diagram
  and 4S current. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-29 24 V jump start: analog pins reach 3.6-3.9 V** (latent MCU damage). In the repo: recorded in TODO known
  faults, open. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-30 TVS D6 / D12 wear from repeated clamping** over the car's life (eventual short: fuse, no start). In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-31 Back-powering through the input clamps with the ECU off:** a 12 V signal present with key off (A/C switch,
  speed signal, flex sensor, a laptop on USB) half-powers +3V3: undefined brown-out state, possible latch-up. Check:
  key-off measurement. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **PWR-32 USB-only power.** (a) +12V is back-fed to about 4 V: on a car with key off the logic runs, relays could
  click, battery drain. (b) +5V sits at 4.4-4.7 V, under the minimum of the level shifter and CAN transceiver, so
  BUILD.md's bench checks can fail falsely or hide a fault. (c) With the car on, a laptop can feed part of +5V through
  D10. In the repo: recorded only as "harmless" on the bench. Raised in 3 of 3 reviews.
  **State: OPEN**
- **PWR-33 Wideband MCU supply order (VDDA from REF3033, VDD via D30):** relies on a Schottky's drop hot and cold. In
  the repo: recorded N1, fixed in simulation, never measured. Raised in 2 of 3 reviews.
  **State: OPEN**

## Low-side outputs: injectors, valves, relays, lamps, tach

- **OUT-01 Injector inductance has never been measured (8 or 20 mH).** Every clamp energy and temperature figure
  depends on it; on stock 1989-93 wiring the clamp TVS margin is the thinnest. Check: LCR meter on a stock injector,
  then rerun the thermal model. In the repo: recorded (VERIFICATION A3, TODO), open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **OUT-02 Injectors close 0.16 ms later with the battery-return clamp** than the dead-time tables (taken from boards
  with driver clamping) assume: rich or lean at short pulses (idle, decel). Check: on the car or a flow bench. In the
  repo: recorded, open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **OUT-03 1989-93 stock wiring (two injectors per driver): clamp TVS over 150 C at 7200 rpm** once the case air
  passes 31-47 C. The case "TVS fails open with two injectors" (energy back into the driver's own clamp) is not
  simulated. In the repo: recorded as the owner's decision, measurement open; the two-injector open case not examined.
  Raised in 2 of 3 reviews.
  **State: OPEN**
- **OUT-04 Clamp margin is 0.3 V in the worst corner** (35.7 V peak against the driver's 36 V minimum clamp), resting
  on an assumed TVS temperature coefficient of 0.1 %/C. Check: measure TVS breakdown hot; scope the drain at 15.5 V.
  In the repo: simulated only. Raised in 2 of 3 reviews.
  **State: OPEN**
- **OUT-05 Clamp diodes ES1D (D42-D45, 1 A) carry 2.3 A peaks** twice a cycle on paired 1989-93 wires and share the
  TVS's copper. Check: repetitive surge rating and temperature at 7200 rpm. In the repo: not examined (only the TVS
  was sized). Raised in 2 of 3 reviews.
  **State: OPEN**
- **OUT-06 A failed clamp TVS or a shorted driver is silent.** No feedback is read, so a stuck-open injector (flooded
  cylinder, bore wash, hydrolock) or a slow-closing one (rich cylinder) is not detected. The reviewers describe the
  shorted-TVS effect differently (injector off / closes in 1.6 ms): settle it. In the repo: a "faults" row is
  recorded, no detection planned. Raised in 2 of 3 reviews.
  **State: OPEN**
- **OUT-07 Clamp current leaves the board:** it returns through the VBAT_IN castellations and the ECU supply wire to
  the injectors' feed, so injector turn-off current flows in the logic supply (conducted and radiated noise). Check:
  scope VBAT_IN during injection. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-08 The four injector drivers share one ground return** to the castellations near where the analog inputs are
  referenced: ground bounce into sensor readings. In the repo: not examined beyond layout length counts. Raised in 1
  of 3 reviews.
  **State: OPEN**
- **OUT-09 VND14NV04 is offered as a drop-in for the drivers Q1-Q8** (ORDERING section 4) without rerunning the clamp
  window, input rule, current limit or heat for it. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-10 Eight DPAK drivers in one strip heat each other;** modelled only. In the repo: recorded, measurement open.
  Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-11 Shared driver enable (DRV_EN_N on PA8) at power-up:** the outputs must stay off until the firmware is up
  (injectors spraying, idle valve slamming). Check: scope from power-up on real firmware. In the repo: recorded as
  "not covered", open. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-12 Driver gate voltage sags with +5V while cranking:** higher on-resistance and lower current limit, worst on
  batch-fire pairs (lean crank). Check: crank profiles with the gate at 4.0-4.5 V. In the repo: not examined. Raised
  in 1 of 3 reviews.
  **State: OPEN**
- **OUT-13 Driver input resistors are 220 Ohm 0402:** the input current the driver draws in a protection state, and
  the voltage it drops, are unknown. Check: ST's datasheet figures in fault. In the repo: resistor added (A1), stress
  not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **OUT-14 Level shifter (LVC4245) with +5V absent or on USB only:** its outputs may not be high-impedance, giving
  partial drive. Check: TI's power-off specification per port. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-15 ZXMS6004FF land pattern (SOT-23F against SOT-23) never checked:** relays and fuel pump would not switch. In
  the repo: recorded in the earlier reviews, open. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-16 No freewheel diodes on the relay and lamp outputs:** every relay coil, the VICS solenoid (NB1 3Q) and the
  1994-95 pressure-regulator solenoid (2R, through R42 on OUT_ALT) dump their energy into the driver's clamp at each
  switch. Check: repetitive avalanche rating against each load, with fans cycling. In the repo: only steady VICS
  current was checked. Raised in 3 of 3 reviews.
  **State: OPEN**
- **OUT-17 ZXMS6004FF cycling in thermal shutdown into a chafed wire** for a long time: reliability not judged. In the
  repo: appears as CHECK rows in the fault simulator. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-18 Check-engine lamp driver.** Its gate gets only about 3.0 V (R160 into RN3), where the part's protection
  functions may not be specified; a cold bulb's inrush exceeds its 1-2.2 A limit (the simulator models 50 Ohm); a lamp
  wire shorted to battery is not examined for the new path. Check: datasheet at 2.8 V and 85 C, bench with the stock
  bulb. In the repo: not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **OUT-19 Narrowband O2 heater on OUT_VVT (1996-97 3M, NB1 1U):** cold inrush 4.6 A (simulated, unverified) against a
  6 A minimum limit; a heater on a relay-type channel would cycle the limiter. In the repo: recorded as minor, open.
  Raised in 3 of 3 reviews.
  **State: OPEN**
- **OUT-20 2001-05 O2 heaters (3J, 3P) are not driven:** the stock sensors stay unheated, so any use of their readings
  is invalid. In the repo: recorded in the README table, consequence not stated. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-21 Idle and VVT valve freewheel diodes D1 / D2.** On NB they return to the fused feed: with F2 / F3 tripped
  the path opens and the energy goes into the driver clamp. Their reverse-battery path through the driver's body diode
  has no rating. In the repo: reverse battery recorded (1 Ohm option not fitted); tripped-fuse case not examined.
  Raised in 3 of 3 reviews.
  **State: OPEN**
- **OUT-22 NB fuses F2 / F3 (2 A resettable) hot:** at 60-85 C they hold about 1.1-1.4 A, less than an oil control
  valve at 90 % duty (about 1.8 A) or the idle valve at high duty (about 1.3 A). A trip loses VVT or idle control
  while driving; a hot idling engine can stall. Check: derating curve against measured valve resistance and duty. In
  the repo: not examined (TODO covers F1 / F4 only). Raised in 3 of 3 reviews.
  **State: OPEN**
- **OUT-23 Boost valve freewheel D5 returns to the add-on 12 V pin (after F4).** A valve fed from elsewhere, or F4
  tripped, leaves no freewheel path. D5's height under the lid is unchecked. In the repo: height recorded in TODO,
  open; feed case not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-24 NB alternator control ships switched off:** whether the car charges without the signal is unknown (flat
  battery, stall on the road). Check on a car. In the repo: recorded (M5, firmware README first start), open. Raised
  in 1 of 3 reviews.
  **State: OPEN**
- **OUT-25 NB charge-warning lamp (1Q / 3U) is not driven:** no warning if the alternator fails. In the repo: recorded
  as minor; the safety side is not discussed. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-26 Wired but without a firmware function:** purge (1989-95 2X), pressure regulator (1994-95 2R), VICS (NB1
  3Q). In the repo: recorded in TODO known faults, open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **OUT-27 Tach output is open drain with no pull-up on 1996-2005** (R37 not fitted): a dead tach if the cluster has
  none; NB 2K "unused per one source". In the repo: recorded, to be settled per car. Raised in 2 of 3 reviews.
  **State: OPEN**
- **OUT-28 2001-05 tach wire 3O is shared with the automatic's control unit:** the driver and optional pull-up may
  load it. Automatics are untested. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **OUT-29 1989-95 tach cavity 2I and jumper JP5:** the cavity's function is unresolved; closing JP5 on an unconverted
  car drives against the igniter's own tach output. In the repo: recorded (pinout finding 6, TODO), open. Raised in 1
  of 3 reviews.
  **State: OPEN**
- **OUT-30 1989-93: injector 3 / 4 drivers pulse with nothing connected;** fitting R38 / R39 on an automatic pulses
  the transmission unit (2Z). In the repo: recorded in the board README and INSTALL ("never"). Raised in 1 of 3
  reviews.
  **State: OPEN**
- **OUT-31 Stale comment: relay outputs described as ULN2003 inputs.** scripts/design.py lines 141-142 and
  VERIFICATION M3. No electrical effect. Raised in 1 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): scripts/design.py lines 141-142 still describe ULN2003 inputs.
- **OUT-32 2003-05: any MCU reset releases the main relay,** so a reset while driving becomes a full power-off and a
  longer stall. Check: what powers the module with the relay open; bench test. In the repo: not examined. Raised in 1
  of 3 reviews.
  **State: OPEN**

## Ignition outputs

- **IGN-01 Released or unused ignition pins are not parked.** The firmware parks only the 15 low-side control pins. A
  released ignition pin goes to pull-up; against RN1's 10k that gives 0.55-0.83 V at the TC4427 and 74HCT04 inputs,
  whose low threshold is 0.8 V. A coil on J5-10 / J5-20 could dwell continuously and burn, or blip during a Burn with
  the engine running. Check: pin state after a Burn; the real pull-up value. In the repo: not examined (covered for
  the low-side drivers only). Raised in 2 of 3 reviews.
  **State: OPEN**
- **IGN-02 Ignition drive level against the real igniter's input current.** 5 V through 100 Ohm and a Schottky: at
  10-30 mA the igniter sees 2.5-3.5 V. The simulator assumes 2 kOhm. Only the 1996-97 igniter has run on this stage;
  1989-95 igniters and NB coil packs have not. Weak or missed sparks, worse hot. Check: input current of each year's
  part; scope on each car. In the repo: not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **IGN-03 Ignition outputs are not behind the driver enable.** In a firmware hang, or with a pin left high by a
  configuration change, a coil stays dwelling (coil or igniter overheats). Check: rusEFI's fatal-error path, the
  watchdog (see MCU section), the NA igniter's own dwell limit. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **IGN-04 Spark timing at the falling edge** is set by 3.3k and harness capacitance until the sink FET turns on 5-15
  us later; it varies with the igniter's input. Check: scope at 7200 rpm. In the repo: a design comment only. Raised
  in 2 of 3 reviews.
  **State: OPEN**
- **IGN-05 The 10 nF capacitors at the ignition outputs (as on Hellen boards) were left off:** RF or ESD pickup on a
  long coil wire, ringing. In the repo: recorded in the daughterboard README as an option, not decided. Raised in 3 of
  3 reviews.
  **State: OPEN**
- **IGN-06 Dwell is a flat 4 ms** with no battery-voltage correction and not from real coil data: overheated coil or
  weak spark. In the repo: recorded (BRING-UP, earlier review), open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **IGN-07 Output shorted to ground with the driver on: R15-R18 at 72 % of rating** on a 70 C basis; the board runs
  hotter. In the repo: recorded (rev 0.8 table, CHECK). Raised in 1 of 3 reviews.
  **State: OPEN**
- **IGN-08 "IGN3" on J5 is cylinder 2.** INSTALL says so, but someone wiring by the silkscreen fires the wrong plug.
  In the repo: recorded in INSTALL only. Raised in 1 of 3 reviews.
  **State: OPEN**
- **IGN-09 Coil-on-plug add-on: IGN3 / IGN4 leave the case as 5 V logic on a hand-made loom:** noise, misfire. Check:
  scope; specify the wiring in INSTALL. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **IGN-10 Track routing: on 1996-97 the cam and crank inputs run 24-45 mm beside ignition outputs; on 1999-2000 the
  wideband sense wire runs 23 mm beside heater -.** False trigger teeth, sync loss. In the repo: recorded in the rev
  0.24 notes as "not judged", open. Raised in 1 of 3 reviews.
  **State: OPEN**
