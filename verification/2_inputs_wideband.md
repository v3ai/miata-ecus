# Track 2: inputs and the wideband controller

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Sensor, trigger and switch inputs

- **INP-01 One sensor-supply regulator is a shared point of failure** (see PWR-01). TPS, airflow meter,
  temperature-sensor bias, hall pull-ups, flex pull-up and J5-4 all sit on one 150 mA tracker; NB1's halls are 12
  V-fed but still pulled up from it. Decide whether "any harness 5 V wire shorted = stall" is acceptable, and budget
  what may hang on J5-4. Raised in 3 of 3 reviews.
  **State: OPEN**
- **INP-02 1989-93 throttle-sensor conversion (R28 puts sensor 5 V on cavity 1N).** If the stock switch is ever back
  on the plug it shorts sensor 5 V at every idle, which with INP-01 stalls the engine. The identity of 1N / 2L is
  unresolved; R28-R30 are fitted by the owner and no check models them fitted; automatics share the signal with the
  transmission unit. In the repo: R28 risk recorded (rev 0.11), stall consequence not examined. Raised in 3 of 3
  reviews.
  **State: OPEN**
- **INP-03 Sensor-supply tracker (U14) heat with loads on J5-4:** up to 1.3 W at its 150 mA limit; the thermal model
  assumes 50 mA. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-04 Trigger polarity:** the board's hall stage may invert against what the presets assume; no start, or timing
  off by a tooth edge if not checked with a timing light. In the repo: recorded as an owner check in the firmware
  README. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-05 1999-2000 crank / cam sensor type** (3-wire hall assumed; the emulation used the 2001-05 capture). Check:
  workshop manual, scope. In the repo: a source claim, not checked on a car. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-06 1989-95 trigger cavities (2E / 2G) and channel order** are proven only on 1996-97. Check: wiring diagram,
  trigger log on a 1990-95 car. In the repo: agrees with Hellen's pin map; not run. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-07 Trigger errors at hard acceleration (1526 rpm/s) in emulation:** possible sync loss on a clutch dump. In
  the repo: recorded in the firmware README, open. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-08 Crosstalk into the hall inputs from ignition tracks on 1996-97** (see IGN-10): the inputs have a 4.7 us
  filter and no hysteresis beyond the MCU's. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-09 Magnetic-sensor (VR) inputs on J5:** fixed 30 mV hysteresis with no adaptive threshold; 80 V at 7000 rpm
  takes the inputs outside common mode; with no sensor the comparator toggles on noise. Unused by default. In the
  repo: recorded (VR section, earlier review). Raised in 3 of 3 reviews.
  **State: OPEN**
- **INP-10 Vehicle speed: no pull-up by default (R20 not fitted) and the signal type per year is unknown** (NA cluster
  reed switch, NB1 2D, NB2 3T). No speed reading means no speed-based idle or launch logic. Check: scope each year. In
  the repo: partly recorded, open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **INP-11 One speed ratio (3.909 x 6/21) for every NB,** though final drives differ (4.1, 4.3, 6-speed): speed about
  10 % off. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-12 A/C and clutch switch polarity per car.** R21 / R22 are fitted and the firmware reads active low, from
  terminal tables for most years; 1996-97 1L and 1999-2000 1P have none. A/C request inverted or never seen. Check:
  meter each cavity on each year. In the repo: recorded in a code comment and the bring-up table, open. Raised in 2 of
  3 reviews.
  **State: OPEN**
- **INP-13 Clutch input on 1989-95 may be a neutral switch on some cars:** launch or flat-shift logic misbehaves. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-14 Floating level-shifter inputs / 22k-10k switch dividers:** random A/C or clutch state. In the repo:
  recorded as minor, open. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-15 1994-95 cavity 2L (electrical load) may switch battery voltage into AUX1.** In the repo: recorded (N11),
  open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **INP-16 Flex-fuel and nitrous-arming inputs:** a flex sensor pulled to 12 V would back-feed sensor 5 V; the arming
  input's level and an open pull-down are unchecked. Low risk. Check with real parts. In the repo: not examined on the
  bench. Raised in 2 of 3 reviews.
  **State: OPEN**
- **INP-17 PC6 / PC7 (flex, nitrous) may be claimed by rusEFI's second tuning UART by default:** pin conflict, or a
  pin driven as an output. Check the default configuration at the pinned commit. In the repo: not examined. Raised in
  1 of 3 reviews.
  **State: OPEN**
- **INP-18 MAP sensor accuracy: +/-18 kPa** (MPX5700AP) against 30-40 kPa at idle, and only about 0.4 V of signal
  there (noise, resolution). Fuelling leans on the wideband to hide it. In the repo: recorded as kept (owner
  decision); idle noise not measured. Raised in 3 of 3 reviews.
  **State: OPEN**
- **INP-19 MAP divider saturates above about 210 kPa; the sensor is "not recommended for new designs".** In the repo:
  recorded, open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **INP-20 Readings are not ratiometric.** Sensors run from the 5 V tracker, the ADC from the 3.3 V regulator, and the
  firmware assumes exactly 5.0 and 3.3 V: a few percent of MAP, TPS and temperature error the tune cannot see. No
  channel measures the 5 V (PA0 is free). Check: tolerance budget, measure both rails over temperature. In the repo:
  not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **INP-21 MAP hose off, split or wet reads atmospheric, a plausible value:** the engine floods with no fault raised.
  No MAP-against- throttle check is configured. In the repo: documented in INSTALL, no detection. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **INP-22 MAP hose about 3 m long:** lag in transients. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-23 MAP pulsation at idle is filtered only by a 36 us RC.** In the repo: not examined. Raised in 1 of 3
  reviews.
  **State: OPEN**
- **INP-24 Analog clamp diode leakage hot (BAT54WS):** up to 260 mV error at 85 C; temperature sensors read wrong. In
  the repo: recorded (N2), open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **INP-25 TPS and MAP pins (PA4 / PA5) are clamped to +3V3, not to the filtered analog rail:** at power-up they can
  sit above the analog supply + 0.3 V. Check: datasheet, scope at power-up. In the repo: not examined. Raised in 1 of
  3 reviews.
  **State: OPEN**
- **INP-26 24 V jump start with a shorted wire: analog pins at 3.6-3.9 V** (see PWR-29). In the repo: recorded (N6,
  TODO). Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-27 Coolant / air temperature model** assumes exactly 5.000 V behind the bias network. Unknown: whether an open
  sensor (which reads the full supply) is flagged or computed as -40 C (huge enrichment), and whether the board's bias
  values match the presets. A wrong coolant reading also delays the fan. Check: rusEFI's failure thresholds; compare
  on a car. In the repo: not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **INP-28 The thermistor-supply hook must exist and be called in the pinned rusEFI;** otherwise temperatures are off
  by 4.26 / 5 at the cold end. The emulation that read them predates the processor change. In the repo: to confirm in
  source. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-29 NB coolant curve is rusEFI's generic one, not Mazda's table.** Check against the workshop manual. In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-30 Each analog input loads its sensor with 15.6k:** throttle and airflow-meter potentiometers read about 7 %
  non-linear mid- travel; only the end points are calibrated. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **INP-31 The same 15.6k drags a cold narrowband O2 sensor low** (NA 2N, AUX inputs). Matters only if someone uses
  it. Raised in 2 of 3 reviews.
  **State: OPEN**
- **INP-32 TPS end points are not set on NB** (NA uses rusEFI's 100 / 650): no idle detection until calibrated. In the
  repo: an owner step in INSTALL. Raised in 1 of 3 reviews.
  **State: OPEN**
- **INP-33 Knock:** the amplifier clips above 284 mV; software knock is enabled only in the NB presets and its
  thresholds are untuned; NA and 1996-97 have it on J5-8 only. Missed or false knock. In the repo: clipping recorded,
  thresholds not examined. Raised in 3 of 3 reviews.
  **State: OPEN**

## On-board wideband controller and its connector J2

- **WB-01 The wideband has never given a valid reading on hardware.** The circuit is FOME's but the layout is this
  board's own since rev 0.3, and the one built board has R110 wrong (lambda reads about 1.0 always). Closed-loop trim
  and lambda protection act on it by default (FW section). In the repo: recorded as "layout unproven"; the "never
  valid" point is only implicit. Raised in 3 of 3 reviews.
  **State: OPEN**
- **WB-02 J2 pin numbering:** AEM's pin numbers are taken to be JST's circuit numbers (inferred from a photo), and the
  footprint's pad numbers come from KiCad's library, not JST's drawing. A wrong order puts heater 12 V on a signal
  wire. Check: plug a harness in and meter it. In the repo: recorded (TODO, VERIFICATION), open. Raised in 3 of 3
  reviews.
  **State: OPEN**
- **WB-03 J2 pin 1 (trim resistor) sits directly beside pin 2 (heater -),** and heater - is at battery voltage through
  the heater whenever the heater switch is off. A stray strand or crushed plug at 2 mm pitch burns R108 / R110 (the N3
  fault). The fault simulator has no pin-to-pin case, and TODO (edited on 2026-12-21) reasons only about heater +:
  that text needs correcting. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): the pin order is as described (pin 1 RT beside pin 2 heater -), and the
  shorted-wire item in TODO.md reasons only about heater +. Whether to protect the pin is a decision still to make.
- **WB-04 J2's contacts are rated 3 A; the heater fuse F1 holds 5 A and trips at 10 A.** A fault of 3-10 A is not
  cleared. In the repo: recorded in TODO known faults, open (the pending 4 A / 3 A fuse decision). Raised in 3 of 3
  reviews.
  **State: OPEN**
- **WB-05 The recorded reason for the 5 A fuse does not hold.** scripts/mb_common.py lines 40-43 say the heater switch
  Q101 limits its own current; it is a 12 A-class part whose limit is far above 5 A, and a heater + short to ground
  bypasses it. The only protection for J2 and the heater track is F1. The comment was added with the 5 A fuse change
  on 2026-12-15. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7673a5a): reported as wrong now. The comment is there (scripts/mb_common.py lines
  40-43); the switch's current limit has not been read from its datasheet.
- **WB-06 Heater partial short at 5-10 A:** 1.0 mm heater tracks, 1.2 mm battery feed, the return through
  castellations JD2-39/40, Q101's limit at 12-24 A. In the repo: recorded in TODO, open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **WB-07 The heater current the sizing rests on is inconsistent** across the records: 2.25 A rms, "about 2.8 A",
  "about 4 A briefly". Check: measure a cold LSU 4.9 at 13.8 V. In the repo: not examined as a conflict. Raised in 1
  of 3 reviews.
  **State: OPEN**
- **WB-08 Heater return current flows in the motherboard ground pour that the sensors reference:** PWM-synchronous
  offsets on coolant, air, throttle and MAP readings. Check: pour resistance times heater current; ADC noise against
  heater PWM. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **WB-09 A sensor wire shorted to battery burns R108 / R110 (N3).** In the repo: recorded, open (protect or document
  the repair). Raised in 2 of 3 reviews.
  **State: OPEN**
- **WB-10 Sensor resistance reads 27 % low, so the sensor runs at about 740 C instead of 780 C (N12).** The effect on
  lambda accuracy is not stated, yet trim and protection use the reading. In the repo: recorded for temperature only,
  open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **WB-11 Fuse F2 (about 1.6 Ohm, more after one trip) sits inside the measurement path** between the sense reference
  and the sensor's common: pump and test currents drop across it. Lambda offset at rich and lean extremes, a
  temperature offset that grows after a trip. Check: simulate with post-trip resistance; bench against a reference. In
  the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **WB-12 Schottky diodes D40 / D41 directly on the op-amp outputs:** 100-200 pF and hot leakage; the op-amp may ring
  and the leakage adds a pump-current offset. Check: MCP6004 capacitive-load stability, bench scope. In the repo: not
  examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **WB-13 The wideband's analog parts run from the shared +3V3** (FOME's module had its own regulator): SD-card and
  CAN current steps reach the op-amp supplies and the reference. Check: lambda noise on the bench while logging. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **WB-14 85 C-grade parts in the front end:** the op-amp (MCP6004-I) and the wideband MCU (F103, suffix 6), on a
  board 35-56 C above air (see thermal section). In the repo: not examined (only the main MCU was decided). Raised in
  1 of 3 reviews.
  **State: OPEN**
- **WB-15 Supply-order clamp D30 at -40 C:** its forward drop may exceed the wideband MCU's 300 mV limit (see PWR-33).
  Raised in 1 of 3 reviews.
  **State: OPEN**
- **WB-16 Heater state while the wideband MCU is blank, in its bootloader, or while the main MCU is in reset** (its
  BOOT0 / reset lines come from PD10 / PD11, which float then). Is the heater switch's gate pulled down? Check: FOME's
  schematic for the pull-down; bench reset test. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **WB-17 Wideband watchdog is 4 s (2.7-5.3 s):** in a hang the heater can stay fully on for up to 5 s, thermal shock
  on a cold wet sensor. In the repo: stated as designed, not judged against the sensor's limits. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **WB-18 Wideband battery sense (R120 / R121, 100k / 10k) has no clamp:** check the pin in a 24 V jump start and a
  load dump, and the accuracy of the heater's supply compensation at 13-15 V. The reviewers disagree on whether it is
  at risk. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **WB-19 Condensation pre-heat depends on a CAN "heating allowed" message:** behaviour with a broken bus or long
  cranking is known from emulation only. Raised in 1 of 3 reviews.
  **State: OPEN**
- **WB-20 The wideband talks on the main MCU's CAN2,** which depends on CAN1's clock and filter setup; the wideband
  MCU's clock accuracy against 500 kbit/s over temperature is unchecked. Losing the reading turns closed loop off. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **WB-21 Wideband CAN IDs (0x190 / 0x191, index 0) collide** with an external wideband or dash added on J5's CAN. In
  the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **WB-22 rusEFI's own "Update wideband firmware" button carries the wrong image** and times out. Harmless, confusing.
  In the repo: recorded. Raised in 2 of 3 reviews.
  **State: OPEN**
- **WB-23 Wideband flashing and settings.** A flash that fails mid-erase leaves the MCU blank, and recovery is only
  through the ECU because its debug pads are under the module; a mass erase wipes settings; the defaults (LSU 4.9,
  index 0) were never checked on real silicon for the current port. In the repo: partly recorded, open. Raised in 3 of
  3 reviews.
  **State: OPEN**
- **WB-24 Debug pads J102 are bare copper on the module's underside, 0.1 mm above the motherboard.** On all four
  motherboards the bare +3V3, SWDIO, reset and SWCLK pads sit over the top-side ground pour, and the SWDIO pad
  overlaps a ground via; only the motherboard's solder mask separates them. (An earlier report of a 12 V track 0.06 mm
  from these pads on 2001-05 was a coordinate mistake: there is none.) README still calls J102 a fallback, but it is
  covered once the module is soldered flat. Effect: +3V3 shorted to ground under vibration, mask damage or a solder
  ball. Fix idea: a keep-out under J102, or mask the pads. Raised in 3 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): in the board files the bare pads lie over the top-side ground pour on all
  four motherboards and the SWDIO pad overlaps a ground via at (222.0, 132.0); README.md calls J102 "a fallback".
- **WB-25 Lambda protection is on by default on every year** (0.15 lean for 0.5 s above 2500 rpm): a misreading
  wideband cuts power at full throttle. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **WB-26 Short-term fuel trim is on by default** and would chase a wrong reading. In the repo: not examined;
  long-term trim decision open. Raised in 1 of 3 reviews.
  **State: OPEN**
- **WB-27 AEM's harness wire gauge is unpublished** (AEM asked on 2026-12-21, no answer recorded). Raised in 2 of 3
  reviews.
  **State: OPEN**
- **WB-28 J2's position, the case opening it needs and reaching its latch** are not measured. In the repo: recorded in
  TODO. Raised in 1 of 3 reviews.
  **State: OPEN**
- **WB-29 Sensor position and angle:** INSTALL puts the LSU in the stock front boss with no caveat on mounting angle
  or exhaust temperature (condensation shock, overheating on track). Check: Bosch's installation rules against each
  year's boss. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **WB-30 1999-2000: the sense wire runs 23 mm beside heater - on the motherboard** (see IGN-10). Raised in 1 of 3
  reviews.
  **State: OPEN**
