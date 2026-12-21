# Track 4: motherboards, assembly, mechanical and thermal

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Motherboards: harness pin maps by year, power distribution

- **MB-01 The pin maps were never checked against an independent source.** The "independent reference" table in
  sim_report.py and the year modules' harness tables come from the same research notes and the Hellen boards, so a
  shared mistake passes 119 / 119. Check: ring out every cavity once per year with a stock harness. In the repo:
  VERIFICATION calls the table independent. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-02 Battery feed for rev 0.24:** currents and drops were not recomputed after the reroute ("taken to stand");
  the single supply cavity is PWR-05. In the repo: recorded, evidence thin. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-03 1989-95 harness header holes are 1.1 mm; TE asks for 1.35 mm:** pins may bind or not seat. In the repo:
  recorded (TODO, ORDERING), open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MB-04 The harness headers are obsolete or unavailable** (all four). In the repo: recorded, open. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **MB-05 1999-2000 uses the 76-position header in place of the car's 64-position one** ("same plug housings"): keying
  of each bay, the empty 12-way bay, whether the bundled plugs reach, and whether the wider header passes the case
  window are unverified. Check: TE drawings; fit three real plugs. In the repo: a claim in the README and mb_nb1.py.
  Raised in 3 of 3 reviews.
  **State: OPEN**
- **MB-06 1996-2005 board outlines and holes are the 1989-95 outline (provisional):** may not fit or may short to the
  case. In the repo: recorded (README, INSTALL), open. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-07 1989-95: two assembly versions of one board (links R38-R42).** The wrong version on a 1994-95 car leaves
  injectors 3 and 4 unconnected (two lean cylinders); R39 on a 1989-93 automatic pulses the transmission unit (2Z).
  The firmware cannot tell. Check: a visible marking per version and a test step. In the repo: link table in INSTALL;
  risk not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **MB-08 Wrong year button, or a fresh board (default: 1989-93 preset).** On 1996-97 it runs with the wrong tables;
  on NB no sync. There is no hardware year identification. Check: add one, or refuse to run until a year is chosen. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-09 2001-02 against 2003-05 on one board:** the split is by model year, but production dates and swapped
  harnesses may not follow it; 3H and 4S are assumed unwired on 2001-02. Wrong button: no fuel or spark. Check: tell
  installers to meter 3H / 4S. In the repo: partly recorded. Raised in 3 of 3 reviews.
  **State: OPEN**
- **MB-10 1993 California cars may already have one wire per injector:** two injectors never open. In the repo: in
  INSTALL, unchecked. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MB-11 1994-95 sequential: which cylinder each of 2U / 2V / 2Y / 2Z feeds** (2Y = cylinder 3 is assumed): wrong
  injection phase on two cylinders. Check: wiring diagram; click-test each output. In the repo: not examined beyond
  the pinout sources. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-12 1989-95 tach cavity 2I: input or output** (see OUT-29). In the repo: recorded, open. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **MB-13 1989-93 cavities by model year:** 1L / 1M listed unused in the 1990 table; 1R (second fan, R40) is only the
  1990-91 A/C fan wire, so what is there on 1992-93? Check: wiring diagrams by year. In the repo: partly recorded.
  Raised in 2 of 3 reviews.
  **State: OPEN**
- **MB-14 1994-95 cavity 2L** (see INP-15). Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-15 1996-97 unresolved cavities:** 4I (possible battery backup), 1B (fan 2 or A/C relay), 1O / 4A (ground
  roles), 4E / 4H (the crank-pulley sensor, ignored). In the repo: recorded (research/pinouts_9605.md, BRING-UP, board
  README). Raised in 3 of 3 reviews.
  **State: OPEN**
- **MB-16 1999-2000: tach 2K "unused" per one source; alternator sense 1T left open.** In the repo: recorded in the
  README. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-17 NB valve feeds (3O; 2P / 4D) are driven from the board through F2 / F3:** if a car's harness also feeds
  those cavities, current back-feeds into the board's supply. In the repo: recorded as to verify, not checked on a
  car. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-18 NB alternator control:** pull-up question (M5), and if the polarity is wrong the battery goes over 15 V; no
  over-voltage cut-off is configured (see OUT-24). Check: rusEFI's alternator limits. In the repo: recorded, open.
  Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-19 2003-05 main relay depends on the firmware:** without firmware the relay stays off (safe), but a hang with
  drivers enabled holds it on with the key off and drains the battery; the board boots from the IG1 sense wire until
  then (see PWR-28, OUT-32, MCU-01). Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-20 2001-05 Mazdaspeed: cavity 4R is a second air-temperature sensor,** and the board would drive it with the
  VVT driver. In the repo: recorded as unsupported. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MB-21 1989-93 fuel pump is not under ECU control** (2T has no wire; the airflow meter's contact runs the pump): no
  prime and no pump-off on stall. The JP6 BOOST option, which routes the pump relay through the boost output, is
  unchecked. In the repo: code comment and INSTALL "Unchecked"; safety not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-22 Shunt jumpers JP5 / JP6 under vibration.** In the repo: recorded in TODO (next revisions). Raised in 1 of 3
  reviews.
  **State: OPEN**
- **MB-23 Shared pins on the add-on header J5.** J5-18 is the main-relay output on every board (main relay coil on
  2003-05, VICS on 1999-2000), yet a comment suggests it for a nitrous relay; J5-9 is also the 1994-95
  pressure-regulator output and the NB alternator; J5-13 feeds boost valve, flex sensor and add-ons from one 1.1 A
  fuse. A fault on an add-on can drop the main relay. Check: INSTALL's J5 table per year. In the repo: partly
  recorded. Raised in 3 of 3 reviews.
  **State: OPEN**
- **MB-24 Sensor grounds are tied to the power-ground pour; every ground is one net** (the stock ECU keeps them
  apart). Injector and heater return currents shift MAP, throttle and temperature readings (see WB-08). Check: ground
  routing and IR drop; whether sensor grounds are also bonded at the engine. In the repo: not examined. Raised in 3 of
  3 reviews.
  **State: OPEN**
- **MB-25 Mounting holes H1-H6 are plated and tied to ground:** a second ground path through the case; with a missing
  engine ground strap, starter current could flow through the board. Check: is the stock ECU's case tied to its
  ground? In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-26 H1 needs a three-washer stack:** board flex. In the repo: stated in mb_na6.py. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-27 Module-to-motherboard pin assignment is exercised by the fault simulator on one year's board only** (see
  tooling). Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-28 Switches the firmware never reads:** 1996-97 brake; NB brake, power steering and neutral. No power-steering
  idle-up (stall on full lock at idle). In the repo: recorded as "not read"; idle consequence not examined. Raised in
  1 of 3 reviews.
  **State: OPEN**
- **MB-29 2001-05 outputs not driven: VTCS, EGR stepper, purge.** The EGR stepper stays wherever it was, possibly part
  open: rough idle. Check: its rest position after the swap. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-30 2001-05 cars with an immobiliser:** the security light flashes; check that nothing else (pump relay 3P on EU
  cars) is gated by it. In the repo: partly recorded. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-31 2001-05 tach wire shared with the transmission unit** (see OUT-28). Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-32 Trigger polarity and 1999-2000 sensor type** (see INP-04, INP-05). Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-33 Motherboard fuses are 30 V parts with no transient suppressor of their own** (it is on the module). In the
  repo: recorded as minor. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-34 2001-05 injector 4 output still has one single 0.35 mm via** (about 1 A). In the repo: recorded (rev 0.24).
  Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-35 Close-running tracks on the motherboards** (see IGN-10). Raised in 1 of 3 reviews.
  **State: OPEN**
- **MB-36 Module bottom copper faces motherboard top copper 0.1 mm apart, with no plane between.** Under the module on
  1996-97: BOOT0, the driver enable, the wideband pump-current sense, injector outputs, USB and CAN on one side;
  injector, main-relay, throttle, coolant, hall and sensor-5 V tracks on the other. Edges couple into the wideband
  sense, trigger and enable lines. Check: overlap per board pair; scope. In the repo: not examined (the close-running
  count looks within one board only). Raised in 1 of 3 reviews.
  **State: OPEN**

## Module-to-motherboard joint, assembly and manufacturing

- **ASM-01 Nobody has soldered a module down.** Reflow, hot plate and iron are untried; the module's parts go through
  a second reflow (moisture-sensitive packages, crystal, SD holder) and the motherboard's plastics (headers, MAP
  sensor, USB-C, J2, J5) sit on a hot plate. In the repo: recorded (TODO, BUILD "unchecked"), open. Raised in 3 of 3
  reviews.
  **State: OPEN**
- **ASM-02 Board bow against 80 joints at a 0.1 mm gap:** the allowed 0.75 % bow is about 0.9 mm over the module and
  more over the motherboard. Mid-row joints may not wet, or crack later; ceramic capacitors near the edges may crack.
  Check: measure delivered boards; specify bow and twist in the order. In the repo: not examined. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **ASM-03 Lands and placement:** JLC-tinned lands are uneven domes the module can rock on; lands are 3 x 1.5 mm for
  2.6 x 1.6 mm castellations; the module is placed by hand and bridges under its edge are not visible. In the repo:
  BUILD states the method only. Raised in 2 of 3 reviews.
  **State: OPEN**
- **ASM-04 Joints cannot be inspected or tested:** 1.2 mm of each land is under the module (no X-ray), and there is no
  continuity test from the harness pins to the module's nets across the 80 joints. Check: write that test. In the
  repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **ASM-05 Fatigue of 80 rigid joints** between a hot six-layer module and a two-layer board bolted to a case, with
  heavy parts on the module, heat cycles and engine vibration: an intermittent injector or crank pin means misfire or
  stall. Check: thermal-cycle and vibration test of one assembly. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **ASM-06 Flux and debris trapped under the module** (0.1 mm gap, cannot be cleaned): leakage between facing tracks,
  where high-impedance nets and 12-32 V nets are separated by two solder masks only, in a damp footwell. Check:
  leakage after assembly with no-clean flux. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-07 Tented 0.3 mm vias under the module carry the thinnest mask on the board,** and the module rests on them
  (see WB-24). In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-08 Surface finish is not specified in the order notes:** HASL gives uneven pads on the 0.5 mm-pitch packages
  and uneven solder height on castellations and lands. Check: choose ENIG for both boards. In the repo: recorded as
  unspecified; risk not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **ASM-09 Ordering the module:** the castellation option on a six-layer board needs Standard PCBA, which needs edge
  rails and fiducials; the module has neither and is castellated on both long edges, so JLC's rails or tabs may land
  on the castellations. Check: JLC's panel preview. In the repo: noted in the daughterboard README, not checked.
  Raised in 3 of 3 reviews.
  **State: OPEN**
- **ASM-10 Part rotations were never seen in JLC's preview** (microSD holder, clamp diodes and TVSs, the LQFPs at 270
  degrees, USB parts). In the repo: recorded (daughterboard README, ORDERING), open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **ASM-11 101 courtyard overlaps are accepted and excluded from the release gate;** rework access unchecked. In the
  repo: recorded (TODO), open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **ASM-12 D5 as the module's mechanical key:** its footprint nearly fills the 3.3 mm-radius notch, so hand placement
  within 0.5 mm can land the module's edge on it and tilt the module. Check: clearance with placement tolerance; D5's
  real height. In the repo: height recorded in TODO; tolerance not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-13 Current per castellation:** an injector pair through one half-hole at 2.3 A (1989-93), heater return
  through two at up to 3 A, the battery feed through two. Check: plating cross-section and fillet against IPC figures.
  In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-14 Ground pads on single thermal spokes** (15 JD1 ground pads on 2001-05 at rev 0.13): later revisions claim
  none starved; recheck on rev 0.21, since injector return current crosses them. Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-15 2001-05 single injector via** (see MB-34). Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-16 KiCad 7 files checked with KiCad 9.** If the gerbers are plotted from the file's saved copper fill while
  the design-rule check ran on a KiCad 9 refill, the gerbers can contain an unconnected or starved pad the check never
  saw (one such case is recorded as "KiCad 7's fill"). Check: extract a netlist from the gerbers themselves. In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-17 Motherboard vias are 0.5 mm with 0.3 mm holes** (the rule was 0.6). In the repo: recorded (rev 0.16), JLC
  check passes. Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-18 Six-layer stack:** dielectric thicknesses were recalled, not read; 15 um inner copper is covered by the
  track-current gate. In the repo: recorded as not verified / closed. Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-19 Buck inductor land pattern** (see PWR-13). Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-20 Footprints taken on trust:** the MAP sensor's barb position comes from a photo, the JST header from KiCad's
  library. In the repo: recorded. Raised in 2 of 3 reviews.
  **State: OPEN**
- **ASM-21 The module cannot be reworked in the field:** a dead module scraps the set. Cost and service plan not
  examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **ASM-22 Harness header holes** (see MB-03): others are 1.3 mm; distributors list 174917-6 with two pitches. Raised
  in 1 of 3 reviews.
  **State: OPEN**
- **ASM-23 USB-C socket J4: its locating holes are closer to its own ground pads than the board's hole rule allows.**
  On every motherboard the socket's two unplated locating holes sit 0.194 mm from four of its ground pads (A1, B12,
  A12, B1), against the board's 0.25 mm hole clearance. KiCad 7's DRC reports four errors per motherboard for it;
  KiCad 9's DRC, which the release script uses, reports none, and the stored DRC reports do not show them. Check: the
  board maker's minimum from an unplated hole to copper, and the socket maker's land pattern. Found while writing
  verify_tools.sh.
  **State: OPEN** (2026-12-21, 7673a5a): seen in scripts/drc.py's report under KiCad 7.0.11 at (177.11, 204.995) and
  (182.89, 204.995) on all four motherboards; not yet compared with the board maker's rule or the part's drawing.

## Mechanical, case and installation hardware

- **MECH-01 Nobody has fitted a current board in a case.** In the repo: recorded (INSTALL), open. Raised in 1 of 3
  reviews.
  **State: OPEN**
- **MECH-02 Outlines and holes:** 1996-2005 use the 1989-95 case's outline as a stand-in; the 1989-95 holes come from
  another open board, unmeasured; the 76-pin header is 130 mm wide against the real case (see MB-05, MB-06). In the
  repo: recorded, open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MECH-03 Board flex at the joints.** On 1996-2000 there is no boss near the header (H1 / H2 removed), so each plug
  insertion flexes the board next to the JD1 row; screwing down a bowed board does the same. Cracked joints or
  capacitors. Check: how the stock case holds its header; strain test. In the repo: not examined. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **MECH-04 Heights:** the MAP sensor's M3 x 16 screws sit head-down under the board with "little room" to the case
  floor (short to the case?); the J5 plug, MAP sensor with nuts, heater fuse, inductor and D5 are not checked against
  any lid. In the repo: J5 recorded; the rest not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MECH-05 J5's plug under the lid and reaching its latch** (it faces the module, 11 mm away). In the repo: recorded
  in TODO, open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MECH-06 MAP sensor and hose:** the barb sits at the board edge facing the case wall (kink, bend radius); a tug or
  vibration on the hose can crack the barb or housing, a vacuum leak that floods the engine (INP-21); the port is
  horizontal with the hose running down to it, so condensate or fuel vapour collects and can freeze. Check: strain
  relief, hose route per year, what competitors do. In the repo: partly recorded. Raised in 3 of 3 reviews.
  **State: OPEN**
- **MECH-07 Unsealed case openings and no conformal coating.** Openings for J2, USB-C, the MAP hose and J5 wires let
  water and dust into a case that sits in a footwell that can flood; the megohm-level nets (trigger hysteresis, knock
  bias, wideband networks, thermistors) are sensitive to damp. Check: install location per year; grommets; coating. In
  the repo: grommet advised in INSTALL; not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **MECH-08 Vibration:** shunt jumpers JP5 / JP6, the microSD card, the J5 plug, heavy parts on a two-layer board. In
  the repo: recorded for the jumpers and SD holder, open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MECH-09 Buttons SW1 / SW2:** access and accidental presses. In the repo: recorded in TODO, open. Raised in 1 of 3
  reviews.
  **State: OPEN**
- **MECH-10 microSD under the lid:** the hinged holder needs room to open. In the repo: recorded in TODO. Raised in 1
  of 3 reviews.
  **State: OPEN**
- **MECH-11 Mounting holes are ground pads** (see MB-25). Raised in 1 of 3 reviews.
  **State: OPEN**
- **MECH-12 Wideband sensor place, exhaust bung and harness length for each year** are only partly in the quickstarts
  (see WB-29). Raised in 1 of 3 reviews.
  **State: OPEN**
- **MECH-13 1989-93 throttle-sensor kit:** a 3D-printed ASA mount on a hot throttle body (third party). In the repo:
  not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MECH-14 Air-temperature sensor connectors when the airflow meter is removed** are unsure per year. In the repo:
  recorded in TODO, open. Raised in 1 of 3 reviews.
  **State: OPEN**

## Thermal and environmental ratings

- **THM-01 Every temperature in the records is a model, never measured.** It assumes 10 W/m2K on both faces inside a
  closed case and is calibrated on a figure "as recalled, not re-read". Check: measure a board in its case under load.
  In the repo: recorded, open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **THM-02 The main processor is an 85 C-grade part:** its 105 C junction limit is reached at 44-73 C case air
  depending on the year. In the repo: recorded, owner's decision, to be measured. Raised in 3 of 3 reviews.
  **State: OPEN**
- **THM-03 Other 85 C-grade parts are not in the thermal analysis:** the driver-enable level shifters, TL431, LMV321,
  the wideband op-amp and MCU, both crystals, resettable fuses, the microSD holder, the JST contacts, LEDs. On a board
  modelled 35-56 C above air they are out of rating before the processor limit the docs quote. Check: each part's
  grade against the model's local temperature. In the repo: not examined (see WB-14). Raised in 2 of 3 reviews.
  **State: OPEN**
- **THM-04 No estimate of the air temperature where the ECU sits** (footwell or kick panel beside heater ducts, summer
  sun). In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **THM-05 Driver strip:** the 1989-93 clamp TVS limit at 31-47 C air (OUT-03) and eight drivers plus four TVSs
  heating each other (OUT-10) are modelled only. Raised in 2 of 3 reviews.
  **State: OPEN**
- **THM-06 The thermal model counts only a warm heater** (1 A) in the heater switch's loss; a cold warm-up in summer
  heat draws much more for tens of seconds. In the repo: not examined; evidence thin. Raised in 1 of 3 reviews.
  **State: OPEN**
- **THM-07 The fault simulator rates resistors at 70 C** and applies no derating, though the board runs hotter
  (R108-R110, R144-R147, R37, R21 / R22 and others near their limit). In the repo: a stated assumption. Raised in 2 of
  3 reviews.
  **State: OPEN**
- **THM-08 Every resettable fuse holds less when hot:** module F1 (PWR-24), heater F1 (WB-04), F2 / F3 (OUT-22), F4.
  In the repo: F1 / F4 recorded in TODO; the others not. Raised in 2 of 3 reviews.
  **State: OPEN**
- **THM-09 Cold start at -20 to -30 C:** microSD holder (-20 C), JST contacts (-25 C), crystal start-up, capacitor
  cracking. In the repo: only the SD holder is recorded. Raised in 1 of 3 reviews.
  **State: OPEN**
- **THM-10 VERIFICATION's thermal tables and header still name the F407 and daughterboard rev 0.10.** Stale record
  (see documentation section). Raised in 1 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): VERIFICATION.md line 6 (the header). The thermal tables were not re-read.
