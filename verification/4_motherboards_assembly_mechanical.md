# Track 4: motherboards, assembly, mechanical and thermal

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Motherboards: harness pin maps by year, power distribution

- **MB-01 The pin maps were never checked against an independent source.** The "independent reference" table in
  sim_report.py and the year modules' harness tables come from the same research notes and the Hellen boards, so a
  shared mistake passes 119 / 119. Check: ring out every cavity once per year with a stock harness. In the repo:
  VERIFICATION calls the table independent. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): at the desk the maps agree but not independently. All four boards' J1 pads
  carry the year module's HARNESS nets (pcbnew, 0 mismatches on 48 / 76 / 76 / 72 pads); mb_na96 / mb_nb1 / mb_nb2
  match research/pinouts_9605.json cavity for cavity and wire no "do_not_drive" cavity; mb_na6 matches rusEFI's
  hellenMiataNA6 connectors/main.yaml at 1374bd07 (its 3x = 2x). One factory source was read: Mazda's 2005 MX-5
  manual, "PCM TERMINAL VOLTAGE REFERENCE (BP)" (mellens.net engine_control_system.pdf) gives every cavity mb_nb2
  wires the same function (2A/2D/2G/2J injectors 1-4, 3F/3I IGT, 3Y NE, 3V SGC, 4AF power, 3H main relay ...).
  Measure, once per year range on a car with the ECU unplugged and the battery off: from each cavity mb_*.py wires,
  continuity to the part it names (each injector, coil or igniter input, sensor, relay coil, ground); passes if every
  one reaches its part and nothing else, and every cavity left open there reads no voltage key on.
- **MB-02 Battery feed for rev 0.24:** currents and drops were not recomputed after the reroute ("taken to stand");
  the single supply cavity is PWR-05. In the repo: recorded, evidence thin. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): not recomputed for rev 0.24 / 0.20 / 0.21 (VERIFICATION.md line 1152: "the
  currents and drops of rev 0.22 / 0.18 / 0.19 below are taken to stand"; that solve gave 0.20 / 0.33 / 0.24 / 0.50 V
  with everything at its worst). The copper is as recorded: VBAT_IN 1.2 mm wide on both layers, 290.4 mm on 1989-95
  and 198.0 mm on 1996-97, its vias in groups (pcbnew; no VBAT_IN via without a twin within 2 mm on any board). Hand
  check for the first stretch from the harness pin, which carries all of it on 2001-05 (heater 2.3 + add-on 1.1 +
  module 1 + two valves 1 A each = 6.4 A): IPC-2221 outer layer, 1 oz, 1.2 mm gives about 69 °C rise at 6.4 A and 8 °C
  at 2.5 A. Measure on each board with that 6.4 A drawn for 60 s: drop from the harness supply pin to JD1 pins 1-2
  under 0.5 V, and no point of the feed more than 30 °C above the board (thermal camera).
- **MB-03 1989-95 harness header holes are 1.1 mm; TE asks for 1.35 mm:** pins may bind or not seat. In the repo:
  recorded (TODO, ORDERING), open. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): since rev 0.26 (2026-12-22) they are 1.3 mm with 1.8 mm pads; the measurement stays. At that commit the holes were 1.1 mm (pcbnew on miata_mb_8995.kicad_pcb: 48 pads 1.506 mm
  round on a 1.1 mm drill); the 1996-2005 footprints are 1.3 mm. The 1.35 mm figure is from the 76-pin header's
  drawing (TODO.md line 80), not 174917-6's; that drawing was not found as text. Measure: put a TE 174917-6 into a
  bare 1989-95 board; passes if all 48 tails enter by hand without force, the housing seats flat on the board, and
  after soldering each barrel shows solder on the component side (IPC-A-610 class 2, 75 % fill).
- **MB-04 The harness headers are obsolete or unavailable** (all four). In the repo: recorded, open. Raised in 2 of 3
  reviews.
  **State: PASS** (2026-12-21, 7ea0412): the three headers are current parts and can be bought. TE's product pages,
  read 2026-12-21: 174917-6, 178780-1 and 353830-5 each show status "Active"; the note "This product is not currently
  available. For more information, including distributor inventory, please contact us" is about TE's own web shop.
  Distributor stock the same day (findchips): 174917-6 Newark 471, TME 2150; 178780-1 Newark 160; 353830-5 Newark 153,
  TME 90, Powell 550, RS 14. The track rated this FAIL ("cannot be bought from the maker"); the two further checks did
  not uphold that reading. What stays true is in SRC-02: stock is finite, so buy the header before the boards, and
  check a 174917-6 listing against the footprint (ORDERING.md warns of two pitches).
- **MB-05 1999-2000 uses the 76-position header in place of the car's 64-position one** ("same plug housings"): keying
  of each bay, the empty 12-way bay, whether the bundled plugs reach, and whether the wider header passes the case
  window are unverified. Check: TE drawings; fit three real plugs. In the repo: a claim in the README and mb_nb1.py.
  Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the claim is in mb_nb1.py ("the car's own 64-position 176122-6 has the same
  plug housings") and research/pinouts_9605.md (Hellen NB1 uses the same 76-position 178780-1, "Both fit the car,
  because the harness uses three separate plugs"); no keying or plug drawing was read. Measure on a 1999-2000 car:
  plug the car's three ECU plugs into a 178780-1 soldered on this board, board in its case; passes if each plug enters
  only its own bay, latches fully without force, the harness reaches with the 12-way bay between plugs 1 and 2, and
  the case closes. Since rev 0.23 (2026-12-22) the header stands as on 1996-97 and INSTALL.md section 3 has the
  stock case cut by about 17 mm at the plug 1 end and 3 mm at the plug 3 end: photographs show the 76-position header is too wide for the opening. Measure with the case cut that way.
- **MB-06 1996-2005 board outlines and holes** (the 1989-95 outline up to rev 0.20 / 0.21; from photographs since): may not fit or may short to the
  case. In the repo: recorded (README, INSTALL), open. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed provisional in the files: scripts/mb_later.py takes OUTLINE and
  CASE_HOLES from mb_na6 and says "**PROVISIONAL.** No source gives this case's board outline and mounting holes yet".
  Measure for each of 1996-97, 1999-2000 and 2001-05: lay the bare board in the stock case; passes if every hole lines
  up with a boss within 0.3 mm, the outline clears every wall and rib by 0.5 mm, and no copper but the mounting pads
  touches metal. Since rev 0.21 / 0.22 (2026-12-22) the outline and holes are the stock board's, measured from photographs
  (research/stock_ecu_hole_patterns.md): the measurement is still to be done.
- **MB-07 1989-95: two assembly versions of one board (links R38-R42).** The wrong version on a 1994-95 car leaves
  injectors 3 and 4 unconnected (two lean cylinders); R39 on a 1989-93 automatic pulses the transmission unit (2Z).
  The firmware cannot tell. Check: a visible marking per version and a test step. In the repo: link table in INSTALL;
  risk not examined. Raised in 3 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed as described, an owner's decision is missing (change or ACCEPTED).
  Marking: the silkscreen names each link with its years ("INJ3 94-95", "INJ4 94-95", "FAN2 90-93", "FAN2 94-95", "2R
  94-95", read from miata_mb_8995.kicad_pcb), so a fitted 0805 shows the version. Test step: INSTALL.md section 1 step
  3 and section 4 say to check the links against the table; there is no powered test that would catch a wrong version.
  The firmware does drive the link: the 1989-93 preset assigns injectionPins[3] = MIATA_INJ4 (firmware/board/
  miata_board.cpp line 395, batch with INJ1), so R39 fitted on a 1989-93 automatic pulses 2Z; R38 / R39 empty on a
  1994-95 car leaves 2Y / 2Z open (injectors 3 and 4). Nothing in hardware or firmware detects either.
- **MB-08 Wrong year button, or a fresh board (default: 1989-93 preset).** On 1996-97 it runs with the wrong tables;
  on NB no sync. There is no hardware year identification. Check: add one, or refuse to run until a year is chosen. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed as described; a remedy or an ACCEPTED decision is missing.
  firmware/board/board.mk line 13: "MIATA_DEFAULT_ENGINE = MAZDA_MIATA_NA6", and BUILD.md step 7: "A blank board
  starts with the 1989-93 settings". No year identification exists in hardware: the 80 JD1 / JD2 nets
  (scripts/design.py J1, J2) carry no strap or ID line. What the wrong preset does on a car (wrong tables, no sync) is
  not tested: CAR.
- **MB-09 2001-02 against 2003-05 on one board:** the split is by model year, but production dates and swapped
  harnesses may not follow it; 3H and 4S are assumed unwired on 2001-02. Wrong button: no fuel or spark. Check: tell
  installers to meter 3H / 4S. In the repo: partly recorded. Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the split is by model year only: quickstart/2001-05.md and INSTALL.md section
  4 say pick the button; neither tells the installer to meter 3H / 4S. The 2005 manual's PCM table gives 3H "Main
  relay control" (B+ with the ignition off, below 1.0 V on) and 4S "Ignition switch (IG1)". Measure on the car, stock
  ECU unplugged: 4S to ground key off and key on, and 3H to ground key off; passes for the 2003-05 button if 4S reads
  battery voltage key on only and 3H reads battery voltage through the relay coil; for the 2001-02 button if both read
  0 V.
- **MB-10 1993 California cars have one wire per injector (confirmed 2026-12-30 in Mazda's 1993 diagram and terminal table: injector 3 on 2Y, 4 on 2Z):** without R38 and R39 two injectors never open. In the repo: in
  INSTALL, unchecked. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the check is written (INSTALL.md section 4, 1990-93, "1993 California cars":
  with the ECU unplugged, meter from cavities 2Y and 2Z to the ECU-side pins of injector plugs 3 and 4, then fit R38 /
  R39). Passes on such a car if, after that step, the rusEFI bench test clicks each injector from its own output.
- **MB-11 1994-95 sequential: which cylinder each of 2U / 2V / 2Y / 2Z feeds** (2Y = cylinder 3 is assumed): wrong
  injection phase on two cylinders. Check: wiring diagram; click-test each output. In the repo: not examined beyond
  the pinout sources. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the sources agree but none is a factory diagram: mb_na6.py (2U inj 1, 2V 2, 2Y
  3, 2Z 4), rusEFI's hellenMiataNA6 main.yaml (3U / 3V / 3Y / 3Z = injector 1 / 2 / 3 / 4) and the rusEFI wiki 1994
  page (2U "Injector #1", 2V #2, 2Y #3, 2Z #4). Measure on a 1994-95 car: rusEFI bench test, each injector output in
  turn, listening at each injector; passes if output n clicks the injector of cylinder n only.
- **MB-12 1989-95 tach cavity 2I: input or output** (see OUT-29). In the repo: recorded, open. Raised in 2 of 3
  reviews.
  **State: CAR** (2026-12-21, 7ea0412): the sources disagree: rusEFI wiki 1990 page "3I Tach Input" and 1994 page "2I
  tacho signal, Input" against hellenMiataNA6 main.yaml, which lists 3I (= 2I) as a "tachometer" output. The board
  leaves 2I open behind JP5 (mb_na6.py JUMPERS). Measure on a 1989-95 car with the stock igniter, JP5 open: tachometer
  reads engine speed within 100 rpm at idle and 3000 rpm; and with the stock ECU running, 2I backprobed shows a pulse
  train with the ECU's 2I pin lifted from the plug (then the igniter drives it).
- **MB-13 1989-93 cavities by model year:** 1L / 1M listed unused in the 1990 table; 1R (second fan, R40) is only the
  1990-91 A/C fan wire, so what is there on 1992-93? Check: wiring diagrams by year. In the repo: partly recorded.
  Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): rusEFI wiki 1990 page: 1L "N/C", 1M "N/C", 1R "A/C Extra Cooling Fan Relay"
  (BLK/GRN); 1994 page: 1L "Coolant Fan Relay", 1M "Vehicle Speed Sensor", 1R YEL/BLK with no function. The board
  drives 1L and reads 1M on every year (mb_na6.py) and drives 1R through R40 on the 1989-93 version. What 1R and 1L
  carry on 1991-93 is not in any source read; the 1991 wiring PDF on mellens.net is image-only. Missing: a 1991-93
  wiring diagram, or metering 1L / 1M / 1R on such a car.
  **RIGHT for the wire, 2026-12-30:** Mazda's 1990, 1992 and 1993 diagrams all show 1R as the cooling-fan relay, on every car. The combined 1989-93 board drives it as the main fan;
  the released 1989-95 board drives it as the second fan (TODO).
- **MB-14 1994-95 cavity 2L** (see INP-15). Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): the motherboard side is settled: R29 (0R, fitted on both versions, mb_na6.py)
  takes 2L to IN_AUX1 on 1994-95 too, and the rusEFI wiki 1994 page names 2L "Rear Defroster relay" (BLU/RED). Whether
  that input takes the defroster's 12 V without harm, and whether anything reads it, is INP-15.
- **MB-15 1996-97 unresolved cavities:** 4I (possible battery backup), 1B (fan 2 or A/C relay), 1O / 4A (ground
  roles), 4E / 4H (the crank-pulley sensor, ignored). In the repo: recorded (research/pinouts_9605.md, BRING-UP, board
  README). Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): unchanged in the files: mb_na96.py leaves 4I, 4E, 4H open, ties 1O and 4A to
  GND and drives 1B with OUT_LS7; rusEFI wiki 1996 page: 1B "Radiator Fan 2", 1O and 4A "Ground", 4E / 4H "Crankshaft
  Position Sensor", 4I blank. Measure on a 1996-97 car, stock ECU unplugged: 4I to ground key off (battery voltage =
  backup feed, stays open); 1B to the relay it switches (fan 2 or condenser fan); 1O and 4A to engine ground under 0.5
  ohm; 4E-4H about 0.5-1.5 kohm (a VR sensor, stays unused).
- **MB-16 1999-2000: tach 2K "unused" per one source; alternator sense 1T left open.** In the repo: recorded in the
  README. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): mb_nb1.py drives 2K with OUT_TACH and leaves 1T open; rusEFI wiki 1999 page:
  2K "tach signal". Measure on a 1999-2000 car: tachometer reads engine speed within 100 rpm at idle and 3000 rpm; 1T
  stays open (pinouts_9605.md: generator sense, never drive).
- **MB-17 NB valve feeds (3O; 2P / 4D) are driven from the board through F2 / F3:** if a car's harness also feeds
  those cavities, current back-feeds into the board's supply. In the repo: recorded as to verify, not checked on a
  car. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the 2005 manual's PCM table lists 2P "IAC (positive)" and 4D "Oil control
  valve (OCV) control (positive)" as PCM terminals checked by wave profile, i.e. fed by the PCM; nothing read says the
  harness feeds them too. Measure on each NB year, stock ECU unplugged: 3O (1999-2000), 2P and 4D (2001-05) to ground
  with the key off and on; passes if each reads 0 V (nothing else feeds them) and its resistance to the main-relay
  cavity is above 1 kohm with the relay off.
- **MB-18 NB alternator control:** pull-up question (M5), and if the polarity is wrong the battery goes over 15 V; no
  over-voltage cut-off is configured (see OUT-24). Check: rusEFI's alternator limits. In the repo: recorded, open.
  Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): alternator control ships switched off (INSTALL.md section 4, 1999-2005: "Check
  the wire and switch it on"); the over-voltage question is OUT-24. Measure on the car with it switched on: battery
  voltage 13.8-14.8 V at idle and 3000 rpm with headlights on and off, and the field output's duty following the load;
  fails if the battery ever passes 15.0 V.
- **MB-19 2003-05 main relay depends on the firmware:** without firmware the relay stays off (safe), but a hang with
  drivers enabled holds it on with the key off and drains the battery; the board boots from the IG1 sense wire until
  then (see PWR-28, OUT-32, MCU-01). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): 3H is OUT_MAINRLY on 2001-05 (mb_nb2.py), a driver behind the shared enable
  (U12 level shifter, design.py line 294). Whether a hang releases it depends on the processor watchdog (MCU-01).
  Measure: 2003-05 preset, key off with the relay held, then stop the firmware (debugger halt or a test build that
  spins with interrupts off); passes if 3H releases within 2 s and the board's 12 V current falls below 5 mA.
- **MB-20 2001-05 Mazdaspeed: cavity 4R is a second air-temperature sensor,** and the board would drive it with the
  VVT driver. In the repo: recorded as unsupported. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed: mb_nb2.py wires 4R to OUT_VVT; research/pinouts_9605.md, from the
  2005 manual's BP-with-TC table, gives 4R as IAT No.2 on the Mazdaspeed; INSTALL.md section 4 says "2001-05
  Mazdaspeed: not supported". A documented limit waiting for the owner to mark it ACCEPTED or to add an option.
- **MB-21 1989-93 fuel pump is not under ECU control** (2T has no wire; the airflow meter's contact runs the pump): no
  prime and no pump-off on stall. The JP6 BOOST option, which routes the pump relay through the boost output, is
  unchecked. In the repo: code comment and INSTALL "Unchecked"; safety not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): as described in the files: miata_board.cpp (1989-93 preset comment) and
  mb_na6.py JP6: the airflow meter's contact runs the pump on 1989-93, as on the stock ECU, so stall pump-off is the
  stock behaviour. The BOOST option is untested. Measure on a 1989-93 car, meter removed, JP6 on BOOST, Fuel pump pin
  on the boost output: pump runs 2-4 s at key on (prime), runs while cranking and running, and stops within 2 s of the
  engine stopping with the key on.
- **MB-22 Shunt jumpers JP5 / JP6 under vibration.** In the repo: recorded in TODO (next revisions). Raised in 1 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): JP5 / JP6 are 2.54 mm headers with shunts (mb_na6.py JUMPERS; shunt C5305);
  nothing holds the shunts. Measure: the board in its case, shunts fitted, random vibration per ISO 16750-3 for a
  passenger-car body mount, 8 h per axis; passes if no shunt moves and its contact resistance stays under 20 mohm.
- **MB-23 Shared pins on the add-on header J5.** J5-18 is the main-relay output on every board (main relay coil on
  2003-05, VICS on 1999-2000), yet a comment suggests it for a nitrous relay; J5-9 is also the 1994-95
  pressure-regulator output and the NB alternator; J5-13 feeds boost valve, flex sensor and add-ons from one 1.1 A
  fuse. A fault on an add-on can drop the main relay. Check: INSTALL's J5 table per year. In the repo: partly
  recorded. Raised in 3 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): INSTALL.md's J5 table gives each shared pin's use by year: pin 9 "In use on
  1994-95 (pressure-regulator solenoid wire) and 1999-2005 (alternator)", pin 18 "In use on 1999-2000 (VICS) and
  2003-05 (main relay)", pin 13 "+12 V ... 1.1 A fuse"; its nitrous row puts the relay coil on "boost on pin 19, or
  the second fan output", not on 18. A short on an add-on's +12 V trips F4 only (mb_common.py: F4 VBAT_IN ->
  AUX_VBAT); the main relay coil is not fed from it. Left: the comment in scripts/mb_common.py line 93 still says "The
  nitrous relay coil goes on any free driver (now J5-18 on most years)".
- **MB-24 Sensor grounds are tied to the power-ground pour; every ground is one net** (the stock ECU keeps them
  apart). Injector and heater return currents shift MAP, throttle and temperature readings (see WB-08). Check: ground
  routing and IR drop; whether sensor grounds are also bonded at the engine. In the repo: not examined. Raised in 3 of
  3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed in the files: every ground cavity (power, sensor and device
  grounds) is the one net GND on all four boards (HARNESS in mb_na6 / na96 / nb1 / nb2), and the daughterboard's
  analog references sit on that net through JD1 / JD2. Measure in the car at idle and at full-load injection (or on
  the bench with four injectors and the heater on): the voltage between the sensor-ground cavity (2C/2D, 3O, 3F, 4O by
  year) and JD2 pin 2 at the module; passes if the DC shift is under 5 mV and peaks under 20 mV, and the MAP reading
  moves less than 0.5 kPa when the injectors start.
- **MB-25 Mounting holes H1-H6 are plated and tied to ground:** a second ground path through the case; with a missing
  engine ground strap, starter current could flow through the board. Check: is the stock ECU's case tied to its
  ground? In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed: H1-H6 use ecu_mb:MountingHole_M4_4.5mm_Pad7, net GND (mb_na6.py
  build_parts, mb_later.py build). Measure on a stock ECU, unplugged: resistance from its case to its ground cavities;
  if the stock board also bonds the case, the path is as stock and this passes. If the stock case is isolated, measure
  in the car the current in the case bond while cranking; passes if under 0.5 A.
- **MB-26 H1 needs a three-washer stack:** board flex. In the repo: stated in mb_na6.py. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): stated in mb_na6.py CASE_HOLES ("H1 ... recessed boss: stack 3 M4 washers
  under the board") and CASE_NOTE; the boss height was not measured. Measure in a stock 1990-95 case: the gap between
  board and each boss before tightening, with the washers fitted; passes if every boss is within 0.1 mm of the board's
  plane.
- **MB-27 Module-to-motherboard pin assignment is exercised by the fault simulator on one year's board only** (see
  tooling). Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): not one year only. tools/board_checks.txt (this run) has connect, reverse and
  fault rows for 1989-93, 1994-95, 1996-97, 1999-2000, 2001-02 and 2003-05 (summary table, e.g. fault 130/35/0,
  139/35/0, 121/37/0, 140/40/0, 139/38/0, 148/40/0) and a mating row per motherboard; the mating FAIL there is the
  tool's known 0.6 mm misreading (TODO.md line 192). Checked separately with pcbnew: on all four boards each of the 80
  module pads has a land with the same number and net, J1 -> JD1 at (+14.50, +41.70) and J2 -> JD2 at (+14.50, +42.30)
  for every pin: the lands sit 0.3 mm outward on each edge (LAND_OFF), the design position being (14.5, 42.0)
  (mb_na6.py DAUGHTER).
- **MB-28 Switches the firmware never reads:** 1996-97 brake; NB brake, power steering and neutral. No power-steering
  idle-up (stall on full lock at idle). In the repo: recorded as "not read"; idle consequence not examined. Raised in
  1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): confirmed in the files: 1Q on 1996-97, 1F / 1G / 1V on 1999-2000 and 4B / 4C /
  4H on 2001-05 are left open (HARNESS). Measure on a warm car at idle, A/C off: hold the steering at full lock 10 s
  each way; passes if idle stays above 600 rpm with no stall.
- **MB-29 2001-05 outputs not driven: VTCS, EGR stepper, purge.** The EGR stepper stays wherever it was, possibly part
  open: rough idle. Check: its rest position after the swap. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): confirmed: 2N, 2E / 2F / 2H / 2I and 3C are left open (mb_nb2.py), and the
  2005 manual names them VTCS, EGR valve coils 1-4 and purge. Measure on a 2001-05 car after the swap: EGR valve
  closed (no change in idle MAP when its hose or plug is disturbed) and idle MAP steady within 2 kPa over 5 min.
- **MB-30 2001-05 cars with an immobiliser:** the security light flashes; check that nothing else (pump relay 3P on EU
  cars) is gated by it. In the repo: partly recorded. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): mb_nb1.py leaves 3P (EU pump relay with immobiliser) open, mb_nb2.py leaves 3S
  (immobiliser communication) open; INSTALL.md section 4: the security light may flash. Measure on an immobiliser car
  of each NB year: the pump runs at key on and the engine starts and keeps running for 10 min.
- **MB-31 2001-05 tach wire shared with the transmission unit** (see OUT-28). Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): mb_nb2.py drives 3O with OUT_TACH ("shared with the A/T TCM"); the 2005 manual
  names 3O "Engine speed", to the tachometer. Measure on a 2001-05 automatic: tachometer within 100 rpm of rusEFI's
  rpm, and up and down shifts at the stock points in a drive cycle.
- **MB-32 Trigger polarity and 1999-2000 sensor type** (see INP-04, INP-05). Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the cavities are consistent with every source read (4F / 4G on 1996-97, 2J /
  2H on 1999-2000, 3Y / 3V on 2001-05 to IN_HALL1 / IN_HALL2; the 2005 manual: 3Y "NE CKP sensor", 3V "SGC CMP
  sensor"). Polarity is INP-04 / INP-05. Measure on each year: rusEFI syncs within two revolutions while cranking,
  trigger error count stays 0 to 6000 rpm, and a timing light agrees with the set timing within 1 degree.
- **MB-33 Motherboard fuses are 30 V parts with no transient suppressor of their own** (it is on the module). In the
  repo: recorded as minor. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed in the files: no TVS on any motherboard (none in mb_common.py,
  mb_later.py, the year modules; the module's D6 SMCJ30A clamps VBAT_IN); fuses: F1 LUTE 2920L500/30GR "30 V", F4
  BSMD1812-110-33V "33 V", F2 / F3 BSMD1812-200-30V "30 V" (descriptions in the scripts). Not settled: the makers'
  datasheets fetched for C883150 and C19078763 are not readable as text here, so each PTC's maximum voltage when
  tripped and its interrupt current against the SMCJ30A's clamping voltage are not read.
- **MB-34 2001-05 injector 4 output still has one single 0.35 mm via** (about 1 A). In the repo: recorded (rev 0.24).
  Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed: on miata_mb_0105.kicad_pcb OUT_INJ4 has 9 vias, one without a
  twin within 2 mm, at (181.0, 78.2), 0.7 mm / 0.35 mm hole; every other injector and battery-feed via on the four
  boards has a twin (pcbnew). Estimate: a 0.35 mm barrel with 20 um plating is about 0.022 mm2; IPC-2221 gives about
  1.7 A for a 10 °C rise. Measure: 1.5 A DC through that via for 10 min; passes if it is under 20 °C above the board
  around it.
- **MB-35 Close-running tracks on the motherboards** (see IGN-10). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): VERIFICATION.md (rev 0.24 record) counts sensitive track within 0.6 mm of a
  switching one: 60 / 97 / 105 / 62 mm, "Not judged further"; on 1996-97 the cam and crank inputs run 24 to 45 mm
  beside ignition outputs. Measure on each board with all outputs switching at 7000 rpm (stimulator or car): scope
  IN_HALL1 / IN_HALL2 at JD2 13 / 14; passes if the induced spikes stay under 0.5 V and rusEFI counts 0 trigger
  errors.
- **MB-36 Module bottom copper faces motherboard top copper 0.1 mm apart, with no plane between.** Under the module on
  1996-97: BOOT0, the driver enable, the wideband pump-current sense, injector outputs, USB and CAN on one side;
  injector, main-relay, throttle, coolant, hall and sensor-5 V tracks on the other. Edges couple into the wideband
  sense, trigger and enable lines. Check: overlap per board pair; scope. In the repo: not examined (the close-running
  count looks within one board only). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): overlap measured with pcbnew, module placed at (14.5, 42.0): the module's
  B.Cu has tracks and no pour; the motherboards' F.Cu has the ground pour. Facing different-net track (centrelines
  closer than half the two widths): 1989-95 SW1 / IN_HALL2 6.3 mm, WB_IS_P / OUT_BOOST 2.8 mm, DRV_EN_N / OUT_ALT 2.1
  mm; 1996-97 VR_BIAS / V5_SENS 12.6 mm, USB_VBUS / AUX_VBAT 2.3 mm; 1999-2000 and 2001-05 nothing over 1.9 mm; the
  rest are crossings under 2 mm. At about 0.06 pF/mm2 across 0.1 mm of air and two masks, 2.8 mm x 0.3 mm is about
  0.05 pF. Measure on 1989-95 (worst pairs): scope WB_IS_P and DRV_EN_N while OUT_BOOST and OUT_ALT switch at 12 V;
  passes if the coupled spike is under 50 mV on WB_IS_P and under 0.5 V on DRV_EN_N.

- **MB-37 The 1989-95 README's pin table still names the year jumpers JP1-JP4,** removed in rev 0.19: 1R, 2S "jumper
  JP3", 2R "jumper JP4", 2Y "jumper JP1 ... (JP1 on SEQ)", 2Z "jumper JP2". On the board these cavities go through the
  links R38-R42, fitted by JLCPCB per version. An installer reading the table looks for headers that are not there.
  Check: the table against mb_na6.py LINKS. In the repo: the HARNESS comments in scripts/mb_na6.py lines 110-140 carry
  the same old names. Found in the 2026-12-21 run.
  **State: PASS** (2026-12-24, 7e181b4): boards/mother/1989-95/README.md's pin table names the year links R40 (1R), R41
  (2S), R42 (2R), R38 (2Y) and R39 (2Z), as mb_na6.py LINKS and the board file have them. The comments in
  scripts/mb_na6.py, which the table is made from, are corrected.
  Before: FAIL (2026-12-21, 7ea0412): boards/mother/1989-95/README.md lines 84, 101, 102, 108, 109 read "jumper JP3",
  "jumper JP4", "jumper JP3", "jumper JP1", "jumper JP2"; the same file, line 152, says "Up to rev 0.18 these were the
  jumper headers JP1-JP4", and mb_na6.py LINKS puts 2Y / 2Z / 1R / 2S / 2R on R38 / R39 / R40 / R41 / R42.

## Module-to-motherboard joint, assembly and manufacturing

- **ASM-01 Nobody has soldered a module down.** Reflow, hot plate and iron are untried; the module's parts go through
  a second reflow (moisture-sensitive packages, crystal, SD holder) and the motherboard's plastics (headers, MAP
  sensor, USB-C, J2, J5) sit on a hot plate. In the repo: recorded (TODO, BUILD "unchecked"), open. Raised in 3 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): still true: BUILD.md section 1 "**Unchecked:** no module has been soldered
  down yet". Measure on the first set, by the method BUILD.md gives: bake moisture-rated parts as their labels say,
  reflow the module onto the motherboard, then inspect; passes if all 80 joints show a fillet and continuity (ASM-04),
  no part on the module has moved, lifted or cracked, the crystals start (both MCUs run), the microSD holder still
  opens and latches, and the harness header, MAP sensor, J2 and J5 (fitted after) show no heat damage.
- **ASM-02 Board bow against 80 joints at a 0.1 mm gap:** the allowed 0.75 % bow is about 0.9 mm over the module and
  more over the motherboard. Mid-row joints may not wet, or crack later; ceramic capacitors near the edges may crack.
  Check: measure delivered boards; specify bow and twist in the order. In the repo: not examined. Raised in 2 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): nothing in the files limits bow: ORDERING.md section 2 names thickness and
  stack but no bow / twist figure (grep "bow\|twist\|warp" finds none), and JLCPCB's capabilities page lists no bow
  and twist figure either. At IPC's usual 0.75 % the module's 125 mm length allows about 0.94 mm, against a 0.1 mm
  gap. Measure: before soldering, each received module and motherboard on a surface plate, feeler gauge at the middle
  and ends of each land row (passes if the module lies on JD1 / JD2 with no gap over 0.1 mm at any land); after
  soldering, every one of the 80 joints a fillet from land into half-hole (BUILD.md step 5), each pin's resistance
  from land to the module net under 0.1 ohm, and no cracked capacitor near the module edges after the board is screwed
  into the case.
- **ASM-03 Lands and placement:** JLC-tinned lands are uneven domes the module can rock on; lands are 3 x 1.5 mm for
  2.6 x 1.6 mm castellations; the module is placed by hand and bridges under its edge are not visible. In the repo:
  BUILD states the method only. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): geometry confirmed with pcbnew: motherboard lands 3.0 x 1.5 mm, module
  castellation pads 2.6 x 1.6 mm (1.0 mm half-holes); with the module at its design place (14.5, 42.0) each land is
  1.2 mm under the module and 1.8 mm beyond its edge on both rows. Measure on the first build: with the module laid on
  tinned lands and before reflow, rock it at each corner (passes if no corner lifts more than 0.1 mm); after
  soldering, no short between neighbouring pins on either row (BUILD.md section 3, step 3) and each pin's
  land-to-castellation resistance under 0.1 ohm.
- **ASM-04 Joints cannot be inspected or tested:** 1.2 mm of each land is under the module (no X-ray), and there is no
  continuity test from the harness pins to the module's nets across the 80 joints. Check: write that test. In the
  repo: not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): 1.2 mm of each land lies under the module (pcbnew, as ASM-03). BUILD.md
  section 3 meters only JD1 pins 4 / 5 to ground and shorts between neighbours; no test goes from harness pins to
  module nets. Measure (and write into BUILD.md): from each harness cavity the year module wires, to the module-side
  top pad of its castellation, unpowered; passes if every one reads under 1 ohm and no castellation reads to a
  neighbour.
- **ASM-05 Fatigue of 80 rigid joints** between a hot six-layer module and a two-layer board bolted to a case, with
  heavy parts on the module, heat cycles and engine vibration: an intermittent injector or crank pin means misfire or
  stall. Check: thermal-cycle and vibration test of one assembly. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): no test exists in the repo. Measure on one soldered assembly screwed into
  its case: thermal cycling -40 to +85 °C, 500 cycles, then random vibration at the levels of ISO 16750-3 for a
  body-mounted part, with an event detector on a daisy chain of the injector, crank and supply joints (JD1 1-2, 19,
  22, 25, 28; JD2 13, 14) during the test. Passes if no interruption over 1 us and no joint rises by more than 10 % in
  resistance, and a cross-section of two corner joints shows no crack through the fillet. Lead for the test: with the
  module 10 °C warmer than the motherboard (inputs unknown), the 99 mm between end joints grows 0.016 mm (FR-4, 16
  ppm/K), a large shear on a 0.1 mm gap; the fillet height up the half-hole is what has to take it.
- **ASM-06 Flux and debris trapped under the module** (0.1 mm gap, cannot be cleaned): leakage between facing tracks,
  where high-impedance nets and 12-32 V nets are separated by two solder masks only, in a damp footwell. Check:
  leakage after assembly with no-clean flux. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): no test in the repo. Measure on a module soldered with the no-clean flux
  BUILD.md's method uses: after 168 h at 85 °C / 85 % RH, insulation resistance at 50 V between the facing pairs MB-36
  found (1989-95: WB_IS_P / OUT_BOOST, DRV_EN_N / OUT_ALT, SW1 / IN_HALL2) and between VBAT_IN and every input net
  under the module; passes if every reading is above 100 Mohm.
- **ASM-07 Tented 0.3 mm vias under the module carry the thinnest mask on the board,** and the module rests on them
  (see WB-24). In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the 0.3 mm-hole vias are the module's: daughterboard 1315 vias, all 0.6 mm /
  0.3 mm; every motherboard via is 0.7 / 0.35 mm (1166 / 1200 / 1231 / 1250); all five boards plot with "viasonmask
  false", i.e. tented. Under the module outline the 1996-97 board has ~479 vias. Measure after soldering: resistance
  from each module net that has bottom-side vias to the motherboard's ground (module removed from no net), before and
  after the vibration of ASM-05; passes if none is below 10 Mohm at 50 V.
- **ASM-08 Surface finish is not specified in the order notes:** HASL gives uneven pads on the 0.5 mm-pitch packages
  and uneven solder height on castellations and lands. Check: choose ENIG for both boards. In the repo: recorded as
  unspecified; risk not examined. Raised in 3 of 3 reviews.
  **State: FAIL** (2026-12-21, 7ea0412): the order notes leave the finish open and the BOMs assume two different ones.
  ORDERING.md section 2, daughterboard: "Surface finish: the repo files do not name one. Take JLCPCB's default"; its
  motherboard paragraph names none either. bom/1996-97.csv (rev 0.14) prices "Bare PCB, 6 layers, ENIG" and "Bare PCB,
  2 layers, HASL". With HASL on the motherboard the 80 lands that carry the module are uneven solder domes (ASM-03).
  Checked twice more (2026-12-21); narrowed. The two finishes in the parts lists are not in conflict: they are for
  different boards, and JLCPCB does not offer HASL on boards of 6 or more layers (capabilities page, read 2026-12-21:
  HASL, ENIG, OSP). What is missing is the choice for the module, ENIG or OSP: OSP loses solderability after the first
  reflow, and the castellations are soldered in a second one. The motherboard's module lands are pasted and reflowed
  at assembly whatever the finish.
- **ASM-09 Ordering the module:** the castellation option on a six-layer board needs Standard PCBA, which needs edge
  rails and fiducials; the module has neither and is castellated on both long edges, so JLC's rails or tabs may land
  on the castellations. Check: JLC's panel preview. In the repo: noted in the daughterboard README, not checked.
  Raised in 3 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed the module has no fiducials (no "Fiducial" footprint in
  miata_ecu_daughter.kicad_pcb) and its castellations run the two long edges; ORDERING.md section 2 and daughterboard
  README line 440 say to check JLCPCB's rails, fiducials and preview. Settling it needs JLCPCB's order page and panel
  preview for the uploaded gerbers, which a desk run does not do.
- **ASM-10 Part rotations were never seen in JLC's preview** (microSD holder, clamp diodes and TVSs, the LQFPs at 270
  degrees, USB parts). In the repo: recorded (daughterboard README, ORDERING), open. Raised in 3 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): ORDERING.md section 3's table still marks U3 / U14, J4, D46-D49, the SOD-123
  / SOD-323 diodes, U1 / U102 and the motherboards' U4 / J4 as "not seen in a preview with those corrections".
  Settling it needs JLCPCB's placement preview of the current BOM / CPL.
- **ASM-11 101 courtyard overlaps are accepted and excluded from the release gate;** rework access unchecked. In the
  repo: recorded (TODO), open. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): still 101 courtyard overlaps on the module, left out of the error count
  (tools/db_drc_report.txt "courtyards_overlap": 101; db_kicad_drc "courtyard overlaps ... not counted"); D30, D38,
  D41, D48 are in three each. Measure on the first assembled module: under a loupe, no two bodies touch and no bridge
  between neighbouring parts; and replace one part of each overlapping pair type (an SOD-323, SOD-123, SMC, 0402) with
  hot tweezers or hot air; passes if the neighbour is not disturbed.
- **ASM-12 D5 as the module's mechanical key:** its footprint nearly fills the 3.3 mm-radius notch, so hand placement
  within 0.5 mm can land the module's edge on it and tilt the module. Check: clearance with placement tolerance; D5's
  real height. In the repo: height recorded in TODO; tolerance not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): measured with pcbnew (module at its design place): the notch is a 3.3 mm arc
  centred on the module's right edge at (239.5, 130.0); D5 (SMA) is centred 0.72 mm outside that edge. D5 pad 1's
  nearest corners are 2.69 mm from the arc's centre, 0.61 mm clear of the notch edge, the pad's mid-edge 0.77 mm; its
  body (F.Fab) about 1.2 mm. A 0.5 mm placement error toward D5 still clears the pad. Measure on the first build: the
  module laid in place by hand, pushed toward D5; passes if it never rests on D5 or its solder and lies flat (no
  corner lifted over 0.1 mm).
- **ASM-13 Current per castellation:** an injector pair through one half-hole at 2.3 A (1989-93), heater return
  through two at up to 3 A, the battery feed through two. Check: plating cross-section and fillet against IPC figures.
  In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): each injector output is one castellation (JD1 19 / 22 / 25 / 28); heater
  return two (JD2 37 / 38), heater ground two (39 / 40), battery two (JD1 1 / 2) (design.py J1, J2). Estimate: a half
  barrel of a 1.0 mm hole with 25 um plating is about 0.039 mm2; IPC-2221 gives about 2.6 A for a 10 °C rise, before
  the solder that fills the half-hole. Measure: 2.5 A DC through JD1 19 for 10 min on a soldered set; passes if the
  joint is under 20 °C above the board and its drop under 10 mV.
- **ASM-14 Ground pads on single thermal spokes** (15 JD1 ground pads on 2001-05 at rev 0.13): later revisions claim
  none starved; recheck on rev 0.21, since injector return current crosses them. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): no ground land hangs on spokes on any current motherboard: every JD1 and JD2
  pad on all four boards is set to a solid zone connection (40 + 40 "zone_connect 2" in each .kicad_pcb), and KiCad
  9's DRC in this run reports no starved thermal on any motherboard (tools/mb*_kicad_drc.txt: only lib_footprint
  warnings).
- **ASM-15 2001-05 single injector via** (see MB-34). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the same via as MB-34: OUT_INJ4 at (181.0, 78.2) on miata_mb_0105.kicad_pcb,
  0.7 / 0.35 mm, the only injector via without a twin on any motherboard. Measurement as MB-34.
- **ASM-16 KiCad 7 files checked with KiCad 9.** If the gerbers are plotted from the file's saved copper fill while
  the design-rule check ran on a KiCad 9 refill, the gerbers can contain an unconnected or starved pad the check never
  saw (one such case is recorded as "KiCad 7's fill"). Check: extract a netlist from the gerbers themselves. In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): the fab gerbers carry exactly the files' saved fill, and that fill was
  checked. Copper layers plotted now from each .kicad_pcb (kicad-cli 9.0.9, no refill) equal those in each
  fab/*_jlcpcb_gerbers.zip line for line apart from header comments (0 differing lines on all four motherboards' F_Cu
  / B_Cu and the module's six layers). board_checks.py builds its netlist from GetFilledPolysList, the saved fill
  (board_copper.py line 126): 0 opens, 0 shorts on all four (tools/board_checks.txt lines 118-121); verify_tools.sh
  line 60 runs "kicad-cli pcb drc" without refilling: 0 unconnected. Only scripts/drc.py refills (line 7).
- **ASM-17 Motherboard vias are 0.5 mm with 0.3 mm holes** (the rule was 0.6). In the repo: recorded (rev 0.16), JLC
  check passes. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): no 0.5 mm via remains: every via on the four motherboards is 0.7 mm with a
  0.35 mm hole (1166 / 1200 / 1231 / 1250 vias, grep of "(via ... (size 0.7) (drill 0.35)" in each .kicad_pcb), above
  JLCPCB's limits, and jlc_fab_check / jlc_spacing pass in this run (tools/summary.txt).
- **ASM-18 Six-layer stack:** dielectric thicknesses were recalled, not read; 15 um inner copper is covered by the
  track-current gate. In the repo: recorded as not verified / closed. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): the recalled stack matches JLCPCB's published one. JLCPCB's impedance page
  (read 2026-12-21), six layers, "No requirement": PP 3313 0.0994 / core 0.55 / PP 2116 0.1164 / core 0.55 / PP 3313
  0.0994 mm, outer copper 0.035, inner 0.0152 mm; research/rev0.10_design_audit.md line 69 recalls 0.1 / 0.55 / 0.11,
  and scripts/track_current.py line 4 uses 15.2 um inner copper. ORDERING.md orders "JLCPCB's standard six-layer
  stack".
- **ASM-19 Buck inductor land pattern** (see PWR-13). Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): left to PWR-13 (track 1). The inductor is L1 FXL0530-2R2-M (C177247,
  footprint L5050 in design.py); its maker's land pattern was not read in this run.
- **ASM-20 Footprints taken on trust:** the MAP sensor's barb position comes from a photo, the JST header from KiCad's
  library. In the repo: recorded. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): unchanged: BUILD.md step 2 "The barb's position on the footprint was taken
  from a photo: check it against your part"; J2 is KiCad's Connector_JST:JST_PUD_S08B-PUDSS-1 footprint. NXP's and
  JST's drawings could not be fetched as documents (both returned web pages). Measure: fit a real MPX5700AP and
  S08B-PUDSS-1 to a bare board; passes if leads and pegs enter their holes without bending, the barb reaches the board
  edge as printed, and an AEM 30-3427 plug latches in J2.
- **ASM-21 The module cannot be reworked in the field:** a dead module scraps the set. Cost and service plan not
  examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed: BUILD.md section 1 "The module comes off again only with every
  joint molten at once ... not a part to swap at the roadside"; nothing in the repo on cost or a service plan. An
  owner's decision (ACCEPTED, or a plan).
- **ASM-22 Harness header holes** (see MB-03): others are 1.3 mm; distributors list 174917-6 with two pitches. Raised
  in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the 1996-2005 header footprints have 1.3 mm holes on 1.8 mm pads (76 / 76 /
  72 pads, mb/ecu_mb.pretty), the 1989-95 one 1.1 mm (MB-03). The 174917-6 footprint's rows are not on one pitch:
  pcbnew gives gaps of 3.0, 3.1, 3.5 and 6.2 mm along each row of 24. Measure: the test fit of MB-03 with a header
  bought from the same listing as the production ones.
- **ASM-23 USB-C socket J4: its locating holes are closer to its own ground pads than the board's hole rule allows.**
  On every motherboard the socket's two unplated locating holes sit 0.194 mm from four of its ground pads (A1, B12,
  A12, B1), against the board's 0.25 mm hole clearance. KiCad 7's DRC reports four errors per motherboard for it;
  KiCad 9's DRC, which the release script uses, reports none, and the stored DRC reports do not show them. Check: the
  board maker's minimum from an unplated hole to copper, and the socket maker's land pattern. Found while writing
  verify_tools.sh.
  **State: FAIL** (2026-12-21, 7ea0412): the clearance is below the board maker's minimum. mb/ecu_mb.pretty/
  USB_C_GCT_USB4105_16P.kicad_mod: unplated hole at (-2.89, -2.605), 0.65 mm; pad A1 at (-3.2, -3.68), 0.6 x 1.15 mm,
  roundrect ratio 0.25 (0.15 mm corners). Hole edge to pad corner arc: sqrt(0.16^2 + 0.65^2) - 0.15 - 0.325 = 0.194
  mm; the same for B12, A12, B1 (pcbnew on all four boards: 0.197 mm with KiCad's polygon corners). JLCPCB's
  capabilities page: "NPTH to Track 0.2mm"; the board's own rule is 0.25 mm (miata_mb_9697.kicad_pro
  "min_hole_clearance": 0.25). The pads are ground, so a drill touching one does no electrical harm. Not compared:
  GCT's drawing (usb4105.pdf fetched but its dimensions are not readable as text).
  Checked twice more (2026-12-21); narrowed. The gap is 0.056 mm under the board's own 0.25 mm rule and 0.006 mm under
  JLCPCB's published "NPTH to Track 0.2mm" (capabilities page, read 2026-12-21; it gives no separate figure for pads).
  The land pattern is KiCad's library footprint for the GCT USB4105, unchanged, and the pads are ground. An order is
  very unlikely to stop on it.

- **ASM-24 The module can be soldered down one pitch (2.54 mm) to the left.** D5 in the notch blocks a shift to the
  right, but not one to the left: every castellation would then sit on the land of the pin before it (module pin 3,
  ignition sense, on a battery land; pin 4, ground, on the ignition-sense land; pin 6, fuel pump, on a ground land),
  which is destructive at power-up. Check: the room left by D5 with the module shifted; whether the build checks catch
  it. In the repo: not examined. Found in the 2026-12-21 run.
  **State: OPEN** (2026-12-21, 7ea0412): measured with pcbnew on all four motherboards (JD1 lands 1-6: VBAT_IN,
  VBAT_IN, VIGN_IN, GND, GND, OUT_FP, from left): with the module outline moved 2.54 mm left of its design place
  (14.5, 42.0), no part's courtyard lies inside it but D5's, and the module's right edge (x 236.96) clears D5 pad 1 (x
  236.97) by 0.01 mm, so the module can lie flat there. BUILD.md section 3 step 3 would catch it before power: land 3
  (VIGN_IN) then meets module ground and reads shorted to its neighbour, land 4. An owner's decision: a mechanical
  stop, or ACCEPTED with that check.

## Mechanical, case and installation hardware

- **MECH-01 Nobody has fitted a current board in a case.** In the repo: recorded (INSTALL), open. Raised in 1 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): still true: INSTALL.md "What you need": "Your stock ECU's case ... (1990-95;
  the 1996-2005 fit is unchecked)"; ORDERING.md section 1 item 4. Measure for each year: the finished board (all
  through-hole parts, J5 plug and MAP hose fitted) in its stock case; passes if every mounting hole takes its screw
  without forcing the board, the lid closes, the harness plugs mate through the case window, and nothing touches the
  case but the mounting pads.
- **MECH-02 Outlines and holes:** 1996-2005 used the 1989-95 case's outline as a stand-in up to rev 0.20 / 0.21 (from photographs of stock boards since); the 1989-95 holes come from
  another open board, unmeasured; the 76-pin header is 130 mm wide against the real case (see MB-05, MB-06). In the
  repo: recorded, open. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed in the files: mb_later.py takes the 1989-95 OUTLINE / CASE_HOLES
  ("**PROVISIONAL.**"); mb_na6.py CASE_NOTE: the 1989-95 holes come from the microRusEFI NA board and Hellen NA6, not
  a measured case; on 1996-97 the J1 courtyard is 131.2 mm wide (x 111.45-242.6) and overhangs the top edge by 7.8 mm,
  past the straight top edge (x 115.5-238.5) into the corner notches. Measurement as MB-06, plus calipers on a stock
  1990-95 case: hole centres within 0.3 mm of CASE_HOLES.
- **MECH-03 Board flex at the joints.** On 1996-2000 there is no boss near the header (H1 / H2 removed), so each plug
  insertion flexes the board next to the JD1 row; screwing down a bowed board does the same. Cracked joints or
  capacitors. Check: how the stock case holds its header; strain test. In the repo: not examined. Raised in 2 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the files confirm the claim: on 1996-97 and 1999-2000 CASE_HOLES drops H1 /
  H2 (scripts/mb_na96.py, mb_nb1.py: "if k not in ('H1', 'H2')"), so the nearest bosses are H3 / H4 at y = 84 mm,
  about 66 mm below the header row (HDR_1A y = 18.13) and 40 mm below JD1; 1989-95 and 2001-05 keep H1 / H2 at y =
  7.3. Measure: a strain gauge on the motherboard beside each end of JD1 while the three harness plugs are pushed home
  and pulled, the board screwed into its case; passes if peak strain stays under 500 microstrain (IPC/JEDEC-9704 range
  for SMT joints on a 1.6 mm board) and JD1 joints stay continuous over 50 insertions.
- **MECH-04 Heights:** the MAP sensor's M3 x 16 screws sit head-down under the board with "little room" to the case
  floor (short to the case?); the J5 plug, MAP sensor with nuts, heater fuse, inductor and D5 are not checked against
  any lid. In the repo: J5 recorded; the rest not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): unchanged: BUILD.md step 2 ("The heads go underneath because there is little
  room between the board and the case floor"); no height figure for the case, lid, J5 plug, MAP sensor and nuts, F1,
  L1 or D5 in the repo (TODO.md line 139 for J5). Measure in each stock case: the gap from each M3 screw head to the
  case floor (passes if 1 mm or more, or the head sits on an insulator), and from the top of each tall part to the lid
  (passes if 1 mm or more).
- **MECH-05 J5's plug under the lid and reaching its latch** (it faces the module, 11 mm away). In the repo: recorded
  in TODO, open. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): TODO.md line 139 ("measure the height left above J5 in each stock case with
  the 43025-2000 plug") is open; INSTALL.md section 3 step 2: "its plug needs room under the lid: nobody has checked
  the height yet". Measure with the plug and wires fitted and the lid closed: passes if 1 mm clears the lid, the latch
  can be pressed with a finger or a small screwdriver, and the wires leave the case without a bend tighter than four
  times their diameter.
- **MECH-06 MAP sensor and hose:** the barb sits at the board edge facing the case wall (kink, bend radius); a tug or
  vibration on the hose can crack the barb or housing, a vacuum leak that floods the engine (INP-21); the port is
  horizontal with the hose running down to it, so condensate or fuel vapour collects and can freeze. Check: strain
  relief, hose route per year, what competitors do. In the repo: partly recorded. Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the barb is at the bottom edge pointing out (mb_na6.py placement "barb
  pointing straight at the bottom edge"); INSTALL.md section 5 routes the hose by year; no strain relief part in the
  repo. Measure on each car: hose route from manifold to barb, a 20 N pull on the hose beside the case (passes if the
  barb and sensor are undamaged and the MAP reading at idle is unchanged), and after a cold night no liquid in the
  hose at the barb.
- **MECH-07 Unsealed case openings and no conformal coating.** Openings for J2, USB-C, the MAP hose and J5 wires let
  water and dust into a case that sits in a footwell that can flood; the megohm-level nets (trigger hysteresis, knock
  bias, wideband networks, thermistors) are sensitive to damp. Check: install location per year; grommets; coating. In
  the repo: grommet advised in INSTALL; not examined. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): no conformal coating anywhere in the repo (grep "conformal\|coating": none);
  INSTALL.md section 3 step 3: "fit a grommet or edge trim where the hose and leads pass". Measure: an assembled board
  in its case, openings as INSTALL describes, 96 h at 40 °C / 93 % RH (ISO 16750-4 damp heat), then powered: passes if
  the knock bias, trigger inputs and wideband readings at rest match their dry values within 2 % and no corrosion
  shows.
- **MECH-08 Vibration:** shunt jumpers JP5 / JP6, the microSD card, the J5 plug, heavy parts on a two-layer board. In
  the repo: recorded for the jumpers and SD holder, open. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): no vibration test in the repo; TODO.md lines 157-160 (SD holder) open.
  Measure: the board in its case with jumper shunts, a card in the SD holder and the J5 plug fitted, random vibration
  per ISO 16750-3 for a passenger-car body mount, 8 h per axis, running and logging; passes if no shunt, card or plug
  moves, the log has no gap, and no solder joint cracks (inspection, ASM-05 chain).
- **MECH-09 Buttons SW1 / SW2:** access and accidental presses. In the repo: recorded in TODO, open. Raised in 1 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): SW1 / SW2 are TS-1187A-B-A-B on the module (BOM C318884); TODO.md line 172
  asks for taller buttons. Measure in each stock case: lid closed, neither button can be pressed through the lid or by
  a plug; lid open, each can be pressed with a finger or a pen.
- **MECH-10 microSD under the lid:** the hinged holder needs room to open. In the repo: recorded in TODO. Raised in 1
  of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): TODO.md lines 157-160: "room to open the lid and reach the card" unchecked.
  Measure on a finished board in its case, lid off: the J4 holder's hinged lid opens fully, a card goes in and out,
  and the lid re-latches; passes if nothing (case wall, J5 plug, harness) stops it.
- **MECH-11 Mounting holes are ground pads** (see MB-25). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the same holes as MB-25 (H1-H6, GND pads); measurement as MB-25.
- **MECH-12 Wideband sensor place, exhaust bung and harness length for each year** are only partly in the quickstarts
  (see WB-29). Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): INSTALL.md section 6 and the quickstarts cover the sensor; the AEM harness is
  1.8 m (additional-parts/order_all_boards.csv line 11). Measure on one car of each year: the sensor in the place the
  quickstart gives, the route from it to J2; passes if the 1.8 m harness reaches with 100 mm to spare and stays 150 mm
  from the exhaust.
- **MECH-13 1989-93 throttle-sensor kit:** a 3D-printed ASA mount on a hot throttle body (third party). In the repo:
  not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): a third-party part (order_all_boards.csv line 13: Thingiverse 3414132, "Mazda
  NA6 Miata variable TPS mount"), not examined in the repo. Measure on a 1989-93 car: after one hour at operating
  temperature and a cool-down, the sensor's closed-throttle reading has moved less than 0.05 V and the mount shows no
  creep or crack.
- **MECH-14 Air-temperature sensor connectors when the airflow meter is removed** are unsure per year. In the repo:
  recorded in TODO, open. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): research/iat_adapter_connectors.md and TODO.md hold the open question; not
  settled by any source read in this run. Missing: the stock air-temperature plug's part number for each year, or a
  look at one car of each year.

## Thermal and environmental ratings

- **THM-01 Every temperature in the records is a model, never measured.** It assumes 10 W/m2K on both faces inside a
  closed case and is calibrated on a figure "as recalled, not re-read". Check: measure a board in its case under load.
  In the repo: recorded, open. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): still true: no measured temperature anywhere in the repo; VERIFICATION.md
  line 803 "(as recalled, not re-read)"; board_thermal.py did not run in this run (tools/NOT_RUN.txt), its self-test
  gives 71 / 54 / 44 C/W for h = 6 / 10 / 15 W/m2K. Measure: a soldered set in its closed stock case on the bench, the
  sequential and the 1989-93 batch load cases at 7200 rpm with real injectors, thermocouples on U1, Q1, Q4, D46-D49,
  U2 (buck), the module centre and the case air, until steady; passes if each reading is within 5 °C of the model
  re-run for the current boards, and every part is inside its rating at the case air of THM-04.
- **THM-02 The main processor is an 85 C-grade part:** its 105 C junction limit is reached at 44-73 C case air
  depending on the year. In the repo: recorded, owner's decision, to be measured. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): grade confirmed from ST DS8626 Rev 12: ordering information (page 187) "6 =
  Industrial temperature range, -40 to 85 °C", Table 14 (pages 82-83) junction temperature range "6 suffix version -40
  - 105 °C". The owner kept this grade (VERIFICATION.md line 844, "Decided 2026-11-15: the standard grade stays"). The
  44-73 °C air figures are rev 0.11 / 0.13 model results (VERIFICATION.md lines 832-847). Measure as THM-01: U1's case
  temperature at the worst load; passes if case temperature plus 0.33 W times the package's junction-to-case
  resistance stays under 105 °C at the case air THM-04 finds.
- **THM-03 Other 85 C-grade parts are not in the thermal analysis:** the driver-enable level shifters, TL431, LMV321,
  the wideband op-amp and MCU, both crystals, resettable fuses, the microSD holder, the JST contacts, LEDs. On a board
  modelled 35-56 C above air they are out of rating before the processor limit the docs quote. Check: each part's
  grade against the model's local temperature. In the repo: not examined (see WB-14). Raised in 2 of 3 reviews.
  **State: FAIL** (2026-12-21, 7ea0412): the thermal record leaves out parts rated only to 85 °C, and its quoted limit
  (processor, 105 °C junction) is not the first one. firmware/tools/board_thermal.py reports only the drivers, clamps,
  regulators and U1 (lines 330-337). Ratings for the parts bought: U11 / U12 SN74LVC4245APWR (C7859, the level
  shifters the drivers' inputs and enable pass through) -40 to 85 °C (TI SCAS375K, package option addendum); U15
  TL431AIDBZR (C23892) -40 to 85 °C (TI product page for TL431AIDBZR: "TL43xxI devices are characterized for operation
  from -40°C to 85°C", datasheet SLVS543S); U102 STM32F103C8T6 (C8734) suffix 6 = -40 to 85 °C (ST DS5319 Rev 20,
  section 7 ordering scheme, page 104). The list in the item is partly wrong: U8 LMV321IDBVR (C7972) is -40 to 125 °C
  (TI SLOS263Y addendum). Calculation from the latest recorded model (VERIFICATION.md "Rev 0.13, soldered flat": board
  mean rise 35 °C sequential, 51 °C 1989-93 batch): a part at the board's mean temperature reaches 85 °C at 50 °C / 34
  °C case air, below the 62 °C / 44 °C the record gives for the processor. Not checked: MCP6004T-I/ST, crystals
  X50328MSB2GI, microSD 47219-2001, JST PUD, LEDs, PTCs (datasheets fetched were not readable as text). Real part
  temperatures: BENCH.
- **THM-04 No estimate of the air temperature where the ECU sits** (footwell or kick panel beside heater ducts, summer
  sun). In the repo: not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): no estimate in the repo (grep finds none). Measure on one car of each body
  (1990-97 behind the passenger seat or footwell as INSTALL gives, 1999-2005): a logger inside the stock ECU case, a
  summer day parked in sun then 30 min driving with the heater on and then off; the result is the maximum case air, to
  set against THM-02 / THM-03 / THM-05 limits.
- **THM-05 Driver strip:** the 1989-93 clamp TVS limit at 31-47 C air (OUT-03) and eight drivers plus four TVSs
  heating each other (OUT-10) are modelled only. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): modelled only, on rev 0.13 (VERIFICATION.md "Rev 0.13, soldered flat": clamp
  TVS limit 31 °C air on a stock-wired 1989-93 car in batch mode, 76 °C in sequential mode); not re-run for rev 0.15
  (tools/NOT_RUN.txt). Measure: four 1989-93 injector pairs (or their inductance, OUT-01) on INJ1 / INJ2 in batch mode
  at 7200 rpm-equivalent pulses, in the closed case, until steady; passes if the hottest of D46-D49 stays 20 °C under
  150 °C at the case air of THM-04, and the driver tabs under 130 °C.
- **THM-06 The thermal model counts only a warm heater** (1 A) in the heater switch's loss; a cold warm-up in summer
  heat draws much more for tens of seconds. In the repo: not examined; evidence thin. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed: firmware/tools/board_thermal.py line 96 sets Q101's loss to 1.0 A
  squared times 0.07 ohm times 0.6; mb_common.py line 36 records a cold heater at 1.6-2.3 A rms early in warm-up, up
  to about 5 times that loss. Measure: Q101's tab temperature from a cold sensor start, case closed, in 40 °C air;
  passes if under 125 °C at its peak and back under the warm figure within 60 s.
- **THM-07 The fault simulator rates resistors at 70 C** and applies no derating, though the board runs hotter
  (R108-R110, R144-R147, R37, R21 / R22 and others near their limit). In the repo: a stated assumption. Raised in 2 of
  3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed: firmware/tools/board_checks.py line 64 "Resistor ratings: 0402
  62.5 mW, 0603 100 mW, 0805 125 mW, 1206 250 mW (generic thick film, 70 C)" and line 1286, no derating. Missing to
  settle it: UNI-ROYAL's derating curve for the 0402WGF / 0603WAF / 1206W4F series (datasheet not read) and each
  resistor's temperature (THM-01), to recheck R108-R110, R144-R147, R21 / R22 and R37 against the derated figure.
- **THM-08 Every resettable fuse holds less when hot:** module F1 (PWR-24), heater F1 (WB-04), F2 / F3 (OUT-22), F4.
  In the repo: F1 / F4 recorded in TODO; the others not. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed in the files: module F1 BSMD1812-110-33V, motherboard F1
  2920L500/30GR, F2 / F3 BSMD1812-200-30V, F4 BSMD1812-110-33V (mb_common.py, mb_later.py, design.py); their makers'
  derating tables could not be read here (datasheets not readable as text). Measure in a chamber at 70 °C air, each
  fuse at its load for 1 h: F1 heater cold start and warm running, F2 idle valve at 100 % duty, F3 VVT valve at its
  highest duty, F4 at 0.6 A, module F1 at the module's full load; passes if none trips.
- **THM-09 Cold start at -20 to -30 C:** microSD holder (-20 C), JST contacts (-25 C), crystal start-up, capacitor
  cracking. In the repo: only the SD holder is recorded. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): TODO.md line 160 records the SD holder at "-20 to +85 °C"; the JST and
  crystal ratings were not read (datasheets not readable as text). Measure: a finished set cold-soaked 4 h at -30 °C,
  then 12 V applied: passes if U1 and U102 start within 1 s (both crystals), the card mounts, the wideband reports on
  CAN, and after 10 cycles -30 / +85 °C no capacitor near the module edges is cracked.
- **THM-10 VERIFICATION's thermal tables and header still name the F407 and daughterboard rev 0.10.** Stale record
  (see documentation section). Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): VERIFICATION.md's header and thermal section name the current boards and the
  STM32F405VGT6. board_thermal.py --flat was run on daughterboard rev 0.16 with motherboards 1989-95 rev 0.27 and
  1996-97 rev 0.22: the rev 0.13 table again, within 1 C. Not run on the 1999-2000 and 2001-05 boards, and the table
  says so.
  Before: FAIL (2026-12-21, 7ea0412): VERIFICATION.md line 6 still reads "Boards: daughterboard rev 0.10; motherboards
  1989-95 rev 0.13, 1996-97 / 1999-2000 / 2001-05 rev 0.9". The "Board temperature" section (lines 797-861) gives
  tables for rev 0.11 and "Rev 0.13, soldered flat" over motherboards 1996-97 / 1989-95 only, and its "What that
  means" says "the STM32F407VGT6 is the 85 °C grade" (line 841); scripts/design.py line 177 fits "STM32F405VGT6"
  (C56621). No thermal result exists for daughterboard rev 0.15 on rev 0.24 / 0.20 / 0.21: board_thermal.py did not
  run in this run (tools/NOT_RUN.txt: rsvg-convert missing).
  Checked twice more (2026-12-21); one correction: the record names the wrong processor (F407 for the fitted F405),
  not a wrong grade; both are suffix 6, 85 C ambient. The stale parts are the header and the "Board temperature"
  section; later sections of the file carry their own dates.
- **THM-11 The soldered-flat thermal model was never run over the 1999-2000 or 2001-05 motherboards,** and never over
  any current revision: VERIFICATION's "Rev 0.13, soldered flat" table covers "the 1996-97 and 1989-95 motherboards"
  (rev 0.16 / 0.12). The copper under the module differs by year, and the NB boards carry the valve fuses F2 / F3.
  Check: run board_thermal.py --flat on all four current boards. In the repo: not examined. Found in the 2026-12-21
  run.
  **State: OPEN** (2026-12-21, 7ea0412): VERIFICATION.md line 821: "On the 1996-97 and 1989-95 motherboards alike"; no
  other flat run is recorded. It could not be run in this run (tools/NOT_RUN.txt: rsvg-convert missing).
