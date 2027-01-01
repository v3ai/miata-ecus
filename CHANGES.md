# What changed in each revision

Newest first. The boards' own change lists are in each board's README ([daughterboard](boards/daughter/README.md),
[1989–95](boards/mother/1989-95/README.md), [1996–97](boards/mother/1996-97/README.md),
[1999–2000](boards/mother/1999-2000/README.md), [2001–05](boards/mother/2001-05/README.md)). The desk and simulation
checks behind each step are in [VERIFICATION.md](VERIFICATION.md).

Current boards: daughterboard rev 0.17; motherboards rev 0.27 (1989–95), rev 0.22 (1996–97), rev 0.24 (1999–2000) and rev 0.23
(2001–05).
One board has been built: a 1996–97 motherboard rev 0.7 with a rev 0.9 daughterboard, from the November 2026 order.
It starts and runs its car ([video](https://www.youtube.com/shorts/U_OP8xnMZmY)). None of the current revisions has been built.

**The November 2026 boards are prototypes, not for sale (2026-12-31).** The shop is closed. The website now shows the combined boards
([boards/drafts/one-board/](boards/drafts/one-board/README.md)) as designs in development, in pictures, texts and installation guides, without prices or *Buy now*. Its one photo is still the prototype.

**A true-to-life MAP sensor in the 3D viewer, the pictures and KiCad (2026-12-31).** The MPX5700AP model is drawn again from NXP's case drawing 867B-04 and
checked against photos of the part (`scripts/map_photo_check.py`): the notched face, the half-round feet, the barb, the gold-plated leads and the laser marking.
Looks only: no board file changed. It showed that the real barb is longer than the footprint's outline ([TODO.md](TODO.md)).

**The website's 3D viewer shows only the newest combined board (2026-12-29),** one per year range. The released two-board sets and the earlier drafts
stay in the repository.

**1989-95 split into two boards, draft (2026-12-29).** One board for 1989-93 and one for 1994-95, with no links between years, in
[boards/drafts/one-board/](boards/drafts/one-board/README.md). The 1989-93 complete kit gets a real throttle sensor on a machined
[aluminum bracket](additional-parts/tps-bracket/README.md). Not built or tested. The released board is unchanged.

**Aligned mother and daughterboards, draft (2026-12-29).** The two-board design laid out again on one grid, for all years, in
[boards/drafts/aligned/](boards/drafts/aligned/README.md) and in the website's 3D viewer under "Drafts". The daughterboard has 263 parts instead of 334. Not built or tested.
The released boards are unchanged. Known on the released 2001-05 motherboard: its 1.2 mm battery track calculates to
about 100 C rise with every load on at once (7.5 A). The 2001-05 one-board design uses the same width; its heating has not been calculated.

**Drafts of a new layout (2026-12-29).** Four drafts of a simpler, better-looking 1996-97 one-board ECU are in [boards/drafts/](boards/drafts/README.md) and in the website's
3D viewer under "Drafts". Work in progress: not finished, built or tested. The released boards are unchanged.

**Processor: STM32F407VGT6 (2026-12-28).** U1 on the daughterboard and all four merged boards is the STM32F407VGT6 (C12345) again, in place of the STM32F405VGT6: JLCPCB
has 7,790 of it against 2,113, at $3.57 against $5.05 each for 100. Approved alternates, in order: STM32F405VGT6, STM32F407VGT6TR, STM32F407VGT7
([ORDERING.md](ORDERING.md#4-check-stock-on-the-day)). The STM32F427VGT6 is no longer one. Same pads, copper, revisions and firmware; only the parts lists and drawings changed.

**The boards moved into one folder (2026-12-28).** `daughterboard/`, `motherboards/` and `merged/` are now [`boards/daughter/`, `boards/mother/` and
`boards/merged/`](boards/README.md). `ordered-boards/2026-11/` and `review/2026-11/` keep the old names inside: they describe the repository as it was. The website's
3D viewer shows the merged boards, and daughterboard rev 0.17.

**Merged boards for every year (2026-12-28).** 1989-95, 1999-2000 and 2001-05 rev 0.1 join 1996-97 (rev 0.4) in [boards/merged/](boards/merged/README.md): motherboard and
daughterboard on one 4-layer PCB, all four from the same daughterboard file. The boost valve's diode D205 now sits beside the AUX connector it
serves, no longer alone in the right margin. The 1989-95 and 2001-05 headers have 3D models. None has been built.

**Daughterboard rev 0.17 (2026-12-28): four layers instead of six.**
- Same circuit, parts, places and pinout; it goes on the same motherboards. 141 nets are routed again, on the outer layers (`scripts/daughter_rev17.sh`).
- It needs no filled or capped vias and can be ordered with lead-free HASL.
- By the heat model at sustained 7200 rpm, soldered to a motherboard, the injector drivers reach 45 °C and the clamp TVSs 57 °C above the air (43 and 54 before).
  On a stock-wired 1989–93 car in batch mode at that load the clamps stay inside their rating up to 25 °C air (31 before), so the advice to
  run those cars sequentially matters more ([VERIFICATION.md](VERIFICATION.md#board-temperature)).
- The merged 1996–97 board ([boards/merged/README.md](boards/merged/README.md)) has four layers too since its rev 0.2. Rev 0.3: its J1 / J2 are single open plated
  holes again, and a silkscreen line shows the daughterboard's area.

**Motherboards rev 0.27 / 0.22 / 0.24 / 0.23 (2026-12-23): the add-on header is on the bottom edge.**
- **J5 is a 20-pin JST PUD side-entry header** (S20B-PUDSS-1) between the wideband plug and USB-C, instead of an upright Micro-Fit inside the
  case. Its plug goes in from outside, through its own opening. Chosen from two mockups ([pictures](mockups/2026-12_jst-pud/README.md)).
- **The plug, the wire and the pin numbers changed:** housing PUDP-20V-S, contacts SPUD-001T-P0.5, 22–26 AWG (20 AWG does not fit). A Micro-Fit
  plug cannot go in by mistake. The pin map is in [INSTALL.md](INSTALL.md#header-pin-maps); the names are printed above the header.
- **The wideband plug and the fuses F1 and F4 moved 6 mm to the left,** so its case opening moved too: from 45 to 39 mm from the board's left edge.
- Every track is new (`scripts/mb_rev27.sh`); the circuit is the same, and so is the daughterboard (rev 0.15 or later).
- The [printed cases](case/README.md) for the current boards have the new openings.
- Nothing here has been tried with a real plug or case.

**Printed cases rev 0.1 (2026-12-22): first draft, nothing printed yet.** Shaped like the stock cases, one for each current motherboard and one for
each board ordered in November 2026, which on 1996–2005 do not bolt into the stock case ([case/README.md](case/README.md)).

**Daughterboard rev 0.16 and motherboard 1989–95 rev 0.26 (2026-12-22): the sensor 5 V fault, covered debug pads, bigger header holes.**
- **A short on a sensor's 5 V wire no longer stops the engine:** the crank and cam pull-ups hang on the board's own 5 V, no longer on the 5 V
  that goes out to the sensors and the add-on header.
- **The wideband processor's debug pads (J102)** on the module's underside are covered with solder mask. They lay bare 0.1 mm above the
  motherboard's ground.
- **1989–95: the harness header's holes are 1.3 mm,** as on the other boards, where they were 1.1 mm (TE asks for 1.35 mm). The bigger pads left
  too little room for the tracks between the pins, so every track on that board is new (`scripts/mb_rev26.sh`). Same circuit, same places.
- Every module and motherboard still fit each other as before. Nothing here has been tested on hardware.

**Motherboard 1999–2000 rev 0.23 (2026-12-22): the 76-position harness header again, and the stock case is cut for it.**
- The car's own 64-position TE 176122-6 (rev 0.22) is an old part that is hard to buy. The 178780-1 takes the same three plugs and is the 1996–97
  board's header too.
- It is 130 mm wide, the stock header 109 mm. It stands where the 1996–97 board has it, clear of both corner screws, and the case's opening is
  widened by about 17 mm at the plug 1 end and 3 mm at the plug 3 end ([how](INSTALL.md#3-fit-the-board-in-the-case)). The cut takes away two
  bracket screw holes beside the opening.
- Outline, screw holes and circuit as rev 0.22; every track is new.

**Motherboards rev 0.25 / 0.21 / 0.22 (2026-12-22): the stock cases' own outline and screw holes.**
- **1996–2005: a new outline, new holes, and the harness header in the stock place.** The boards had the 1989–95 outline and holes as a
  stand-in. Photographs of opened stock ECUs show one other pattern on all these years: a plain 154 × 159 mm rectangle, a screw in each
  corner, and one on the right edge. On the old outline all four corner screws fell where there was no board. The header moved in from the
  edge by 3.5 mm on 1996–2000 and by 11 mm on 2001–05 (and 4 mm sideways there).
- **1999–2000: the car's own 64-position header, TE 176122-6, again** (taken back in rev 0.23)**.** Rev 0.8 to 0.21 used the 76-position 178780-1. It takes the same
  plugs, but it is 130 mm wide and the opening in the 1999–2000 case is only about 112 mm, with a solid wall beside it. The 64-position part
  is old and mostly sold by brokers: have it in hand before ordering the board.
- **1989–95: only the holes grew,** to the stock board's 5.5 mm (5.0 mm at the recessed H1) from 4.5 mm. The six places were right.
- **From photographs, not calipers.** Holes should be right within about 0.5 mm and the header within about 1 mm. Measure a stock 1996–2005 board
  or case before ordering, then order one. The height inside the case has not been measured
  ([how it was measured](research/stock_ecu_hole_patterns.md)).
- **The side screw needs washers:** on the stock board it also goes through the foot of the heat sink, which these boards do not have.
- The wideband plug, USB-C and the MAP sensor moved up 2.5 mm with the shorter bottom edge; every track on the 1996–2005 boards is new
  (`scripts/mb_rev25.sh`), and every injector via now has a second one beside it on all of them. Same circuit, same daughterboard (rev 0.15).

**Motherboards rev 0.24 / 0.20 / 0.21 (2026-12-21): the wideband plug takes AEM's harness again.**
- **J2 is a JST PUD side-entry header (S08B-PUDSS-1) in AEM's pin order,** for AEM's X-Series sensor harness 30-3427: a
  ready-made lead with the Bosch LSU 4.9 plug on one end, this plug on the other and all six wires. No plug to crimp.
  It is the connector the boards had up to rev 0.20 / 0.16 / 0.17, now where the Micro-Fit stood: on the bottom edge,
  its middle 45 mm from the board's left edge.
- **Why back:** the Micro-Fit header was laid out for Innovate's LSU 4.9 cable, whose wiring drawing then showed two
  things: pins 5 to 8 were not as guessed, and the cable has no wire for the sensor's trim resistor, which this
  wideband controller reads. No ready-made cable we found fits the header as it was.
- **Printed beside the header:** AEM's wire colours, pin by pin (1 green, 2 white, 3 orange, 5 red, 6 black, 8 brown;
  4 and 7 empty). **Not checked on hardware:** AEM does not say that its pin numbers are JST's, and nobody has plugged
  a harness in. Compare the colours and meter the harness before the first use
  ([pin map](INSTALL.md#header-pin-maps)).
- **The heater fuse is unchanged** (F1, 5 A hold). JST rates the connector's contacts at 3 A; a cold heater draws up to
  about 2.8 A for the first seconds and about 1 A warm. AEM asks for a 5 A fuse on its own gauge, which feeds the same
  harness.
- **Every motherboard track is new again:** all tracks and vias were taken off and each board was routed from nothing
  (`scripts/mb_rev24.sh`), nothing placed by hand. The injector outputs are now routed first, after the supply and the
  heater, so there is room for a second via beside each of theirs: none is left single on 1989–2000 and one on 2001–05
  (the boards before had one, one, two and three). Same circuit and parts otherwise, same daughterboard (rev 0.15).
- **Two tool repairs:** the ground-spoke step picked the wrong one of the USB-C shell's four pegs (`scripts/mb_spokes.py`),
  and the router's 0.1 mm joints onto the middle of a track, which KiCad reported as loose ends, are now cut in
  (`scripts/mb_tjoin.py`). KiCad's check of the four boards is down to its notes about footprints that differ from the library.

**Motherboards rev 0.23 / 0.19 / 0.20 (2026-12-15): a 5 A heater fuse.**
- **F1, the wideband heater's resettable fuse, holds 5 A** (LUTE 2920L500/30GR, JLC C19078763: 5 A hold, 10 A trip, 30 V)
  where it held 3 A (2920L300/30GR). The 3 A part holds only about 2 A at 60 °C, less than a cold heater draws early in its
  warm-up, and other LSU controllers fuse the heater at 5 to 10 A. The heater switch on the daughterboard (Q101, VND14NV04)
  limits its own current.
- The trade: a partial short drawing 5 to 10 A on the heater feed no longer trips the fuse quickly; the 1 mm heater track
  (9.4 mm long) and the 1.2 mm battery track carry it meanwhile. A hard short is the car's fuse's job, as before.
- Same 2920 size and place, same tracks, same circuit: only the part, its value and the revision on the silkscreen change.
  Same daughterboard (rev 0.15).

**Motherboards rev 0.22 / 0.18 / 0.19 (2026-12-12): room for a soldering iron, and J5 turned.**
- **Every resistor and diode is now at least 9 mm from the daughterboard's solder lands** (some were 0.6 mm away). The diodes and
  their neighbours are one row under the harness connector, centred on the board; the pull-ups are a block left of J5; R1 and
  R6 are right of it.
- **J5 is turned: the latch faces the daughterboard, and every pin number changed again** ([pin map](INSTALL.md#header-pin-maps)).
  Each signal is at the same place on the board; what was pin *n* is now pin 21 − *n*. **A plug wired for rev 0.21 / 0.17 / 0.18 plugs
  in, but every wire lands on the wrong signal: rewire it by the new numbers.**
- **Every motherboard track is new again** (`scripts/mb_rev22.sh`), 1–3 % more signal track than before. On 1999–2005, U4's and R36's
  ground pads have the solid ground connections they lacked.
- Same parts, same circuit, same daughterboard (rev 0.15).

**Daughterboard rev 0.15 and motherboards rev 0.21 / 0.17 / 0.18 (2026-12-12): new connectors, a key, and all-new routing.**
- **J5 is a Molex Micro-Fit 3.0 2x10** for 20–24 AWG wire, upright above the USB-C, instead of a ribbon-cable header.
  **Every pin number changed** ([pin map](INSTALL.md#header-pin-maps)).
- **J2 is a Micro-Fit 3.0 2x4** meant for Innovate's LSU 4.9 cable, instead of AEM's harness. **Its pin order is a guess** and
  the board says so: Innovate publishes none. Meter the cable first; it very likely also lacks the trim-resistor wire the
  wideband needs.
- **The daughterboard is keyed against going on backwards** (nobody has tried it yet): a notch in its right edge takes the motherboard's D5. Turned round, the module
  sits on D5. **A rev 0.14 module does not fit these motherboards.**
- **The MAP sensor is back on the right,** barb at the bottom edge. The case openings moved
  ([INSTALL.md](INSTALL.md#3-fit-the-board-in-the-case)).
- **Every motherboard track is new,** routed from nothing in one go (`scripts/mb_rev21.sh`): 16–22 % less signal track, 8–35 % fewer
  signal vias, and the battery feed at 1.2 mm throughout. On the boards before, single 0.3 mm vias would have carried up to
  6.4 A of that feed in the worst case; now no via carries more than 2 A. The
  daughterboard's signal tracks did not change.
- **Wire and connector research:** 20 AWG and Micro-Fit fit our loads, with thin-wall insulation
  ([research](research/wire_and_connector_20awg_microfit.md)).

**Firmware (2026-12-08): the 2001–02 NB2 button keeps its year.** It used to store the same engine type as
2003–05 (`MAZDA_MIATA_NB2`) and set the difference only while the button ran. rusEFI applies the year's defaults again
from the stored engine type on boot after a firmware update that changes the settings layout, and on the console's
`resetconfig`; a 2001–02 car then came back with the 2003–05 settings, ignition sense on its unwired pin 4S, and got no
fuel or spark. 2001–02 now has its own engine type (rusEFI's unused slot 42, shown as UNUSED42 in TunerStudio), the
unit tests reset each NB2 variant from its stored type, and `firmware/tools/check_pins.py` (CI) fails if two year
buttons share an engine type. A 2001–02 car set up with older firmware: press 2001–02 again after updating
([firmware/README.md](firmware/README.md#choosing-the-year)).

**Motherboards rev 0.17, 1999–2000 and 2001–05 (2026-11-30):** footprints for a pull-up on the alternator
control wire (1O / 3M), not fitted: D6 (1N4148W, SOD-123) and R43 (1k 1206) in series from 5 V to the alternator
output, right of J5. The NB alternator's regulator takes a logic-level PWM signal on that wire; if it reads near 0 V
with the key on and the stock ECU unplugged, fit both before turning alternator control on
([firmware/README.md](firmware/README.md#first-start), step 7). Before this revision that took a resistor and diode
wired to J5. The tracks to them were joined (scripts/mb_altpu.sh); nothing else moved, same pinout and price.

**Motherboards rev 0.20 / 0.16 (2026-11-29):** the bottom edge now carries, left to right, the wideband plug J2, the
MAP sensor, USB-C and the add-on header J5, so each needs only an opening in the case's bottom edge
([INSTALL.md](INSTALL.md#3-fit-the-board-in-the-case) has their centres). The MAP sensor is turned so its barb points
straight at the edge, its tip at the board edge. J5 is a right-angle box header (On Shore 302-R201 type) with its
shroud face on the board edge, so the ribbon plug goes in from outside the case; same pads, pin order and pin map, and
its pin names are printed above it. The heater fuse F1, J2's wire-colour legend and R35 / R36 moved to make room.
Same daughterboard (rev 0.14), same circuit; only the parts named here moved. The copper below the daughterboard was routed afresh with a faster finishing router (scripts/finish_route.py now searches in C, scripts/fastgrid.c, with rip-up and reroute and a re-routing pass that keeps the shorter route, scripts/improve_route.py). Amended 2026-11-30, same revision: the ground pads whose
thermal spokes the new tracks cut (KiCad's starved thermals, 4–6 a board) each got a short ground track into the
pour (scripts/thermal_spokes.py), and on 1989-95 and 1999-2000 the track hugging J5's lower row was moved off pin 16
(scripts/pad_room.py); one is left, J5 pin 16's bottom side on 2001-05 (VERIFICATION.md).

**Rev 0.14 (2026-11-23; motherboards rev 0.19 / 0.15):** the ECU reads the car's own
air-temperature sensor by default (the firmware's curve is Mazda's), so no GM sensor is needed; on 1989–93 the airflow
meter stays plugged in and runs the fuel pump through the stock circuit opening relay, and JP6 ships on AFM
([INSTALL.md](INSTALL.md#7-air-temperature)). The 1996–2005 boards gain R37, a not-fitted tachometer pull-up to 12 V,
for a car whose wiring leaves the tach wire low ([1996–97 card](quickstart/1996-97.md#measure-before-you-remove-the-stock-ecu)).
No silkscreen is printed on a pad, a part, other silkscreen or the board edge on any board any more, and the
release check now fails a board where any is (`scripts/silk_clean.py`; the daughterboard had 404 such items); the
daughterboard's status lights are named RUN / COMM / WARN / ERR / PWR and its buttons BOOT / RESET, and the
motherboards' land rows read JD1 / JD2. **1989–95:** the year jumpers JP1–JP4 are gone. The pins that differ between
1989–93 and 1994–95 are on 0 Ω links R38–R42, each named on the board with its years, and JLCPCB fits them for the
car: the board is assembled in two versions, each with its own BOM and CPL (`fab/..._for-1989-93_` /
`_for-1994-95_`), from one PCB. JP5 (tach after a coil-on-plug conversion) and JP6 (airflow meter or BOOST) stay
jumpers. **MAP sensor screws:** M3 × 16 with nylon-insert nuts (the parts lists had M3 × 10, which is too short).
The MPX5700AP is one solid block about 8 mm thick with its holes through all of it (NXP case 867B-04), and our 3D
model had shown a thin flange. Same pinout, and a rev 0.13 daughterboard fits these motherboards; the copper changed
only round R37 (1996–2005) and the year links (1989–95).

**Rev 0.13 (2026-11-20; motherboards rev 0.16 / 0.12):** the daughterboard is a **castellated module**. Its long edges
run through the old header pin rows, so its J1 / J2 pins are 80 plated half-holes, and it is soldered flat onto
two rows of lands on the motherboard, by reflow or with an iron: no headers, sockets, standoffs or screws, and the
1×40 sockets that were the scarcest part are gone. Same parts, placement, routing and pinout on the daughterboard
(125 × 70.5 mm now); on the motherboards the parts that sat under it moved out and the copper to the lands was
joined again. An earlier daughterboard does not fit these motherboards, nor this one the earlier motherboards.
Soldering it down: [BUILD.md](BUILD.md#1-solder-the-daughterboard-to-the-motherboard). Motherboards rev 0.18 / 0.14
(the same day) name the add-on header J5's pins on the silkscreen on both sides of it, each name next to its own
row and readable with the ribbon plug fitted (R35 / R36 moved left of J5 to make room); each motherboard folder has a 3D render of that board with the daughterboard on it (`renders/assembly.jpg`).

**Rev 0.12 (2026-11-20; motherboards rev 0.15 / 0.11):** the processor is the STM32F405 (JLCPCB stocks it; the
F407 and F427 fit the same pads), the CAN transceivers are NXP TJA1042T/3, R21 / R22 are fitted so the A/C request
and clutch switches (which close to ground) are read, and the 1996–2005 harness headers have 1.3 mm holes. The
firmware adds rev limits for a cold engine, lambda protection, an overboost cut and a MAP-failure fallback; the
wideband controller has a watchdog on its heater loop.

**Rev 0.11 (2026-11-18; motherboards rev 0.14 / 0.10):** no via in or against any SMD pad on any board, so the
boards need no filled vias. The vias that sat in the driver tabs are now in the tab copper around them, the others
beside their pads; every board passes KiCad's DRC with nothing unconnected, and the release check now fails a board
with a via in a pad. Every unit ships with a GM air-temperature sensor for the car's own IAT wires, and the 1989–93
fuel pump runs from the airflow meter's old signal wire (JP6 on BOOST). *(Both were changed afterwards: the ECU now reads the car's own air-temperature sensor by default, and the 1989–93 fuel pump stays stock, with JP6 on AFM. See [INSTALL.md](INSTALL.md#7-air-temperature).)* R110 is the 62 Ω part. The change list:
[review/2026-11/NEXT-REV.md](review/2026-11/NEXT-REV.md).

**2026-11-15:** those choices are made. The processor stays the standard STM32F407VGT6, as on every other board
read. The 1989–95 motherboard gets no clamp parts of its own; 1990–93 cars used at sustained high rpm are converted
to one wire per injector instead ([INSTALL.md](INSTALL.md#one-wire-per-injector-on-a-199093-car-optional)). AEM's
wideband harness stays. The injector clamp TVS is now a part JLCPCB has: the 185 °C part first named was not in
its stock, and nothing rated above 150 °C in that package was
([what was found](VERIFICATION.md#clamp-tvs-what-jlcpcb-stocks-2026-11-15)). On a stock-wired 1989–93 car one
driver now works each injector wire, as on rusEFI's and Speeduino's boards for these cars: JP1 and JP2 carry no
shunt. The boards themselves are unchanged
([what it means](VERIFICATION.md#1989-93-one-driver-per-injector-wire-2026-11-15)).

**2026-11-14:** the motherboards' wideband connector was the wrong series (a guess); it is now the JST header
that AEM's instructions point to (motherboards rev 0.13 / 0.9, routed again). The full-firmware emulation was run
again with the rev 0.10 firmware, and the pictures and 3D viewer were redrawn from the current boards.
[What other Miata plug-in ECUs do](research/other_miata_pnp_boards.md) about the choices still open is written up.

**Rev 0.10 (2026-11-13):** the daughterboard is now six layers in the same outline, with a turn-off clamp per
injector, a microSD socket and flex-fuel and nitrous inputs; the motherboards take AEM's wideband harness and have a
20-pin add-on header with CAN, and 1989–93 and 1994–95 share one board set by jumpers. Before the layout every
figure the design rests on was read again from its maker's document. That found a series resistor the injector
drivers' inputs should always have had, and showed that the injector inductance behind every temperature estimate
was a guess. A model of the whole board's copper now gives those temperatures. See
[Rev 0.10](VERIFICATION.md#rev-010-six-layers-injector-clamps-card-socket-two-more-inputs-2026-11-13).

**1989–93 motherboard rev 0.11:** the manual cars' throttle position sensor conversion uses the stock throttle switch
plug, through three 0 Ω links. Pin 1N is no longer wired straight to the sensor 5 V, which the stock switch would have
shorted at every idle. See [Throttle position sensor (1989–93 manual cars)](README.md#throttle-position-sensor-198993-manual-cars).

**Rev 0.9:** layout only. J1 is back on the daughterboard's top edge with the driver strip below it, and the
daughterboard sits 16 mm lower, centred on each motherboard. Re-checked: same results as rev 0.8.

**Rev 0.8 (2026-11-03):** a larger daughterboard (125 × 76 mm) with DPAK injector drivers on drain copper and thermal
vias (estimated 110 °C at 90 % duty and 85 °C ambient, where rev 0.7 reached thermal shutdown), protected relay, lamp,
tach and ignition outputs, a separate protected 5 V for the harness sensors, LSU drive clamps, a +3V3 shunt clamp and
fault-tolerant CAN transceivers. Every harness cavity shorted to ground, 14.4 V and 24 V: 4 failures left (rev 0.7:
215), all the LSU drive resistors taking a battery short so the ICs don't. See
[Rev 0.8](VERIFICATION.md#rev-08-driver-temperature-and-protected-outputs).

**Full-firmware emulation (2026-11-02):** the unmodified rusEFI firmware runs on an emulated STM32F407 through every
model year with 0 failures (two firmware bugs found and fixed). It flashes a blank emulated wideband STM32F103, which
then reports lambda over CAN (`firmware/sim/`). The expanded circuit and fault checks found 13 new hardware items
(N1-N13). Daughterboard rev 0.7 and the motherboards' 3 A heater fuse fixed most of them; see
[Rev 0.7](VERIFICATION.md#rev-07-fixes-for-the-2026-11-02-findings).

**Verification (desk + simulation, 2026-10-30):** [VERIFICATION.md](VERIFICATION.md). Pinouts and firmware check out
for all five years (after fixing a firmware bug that would have cut fuel and spark on 1996-2002 cars). The hardware
changes it called for are in daughterboard rev 0.5 and motherboards rev 0.6 (1989-95) / 0.4 (1996-2005):
- 5 V drive for the low-side drivers, held off until the firmware runs;
- freewheel diodes on the idle and VVT valves;
- BOOT1 pull-down;
- no 2003-05 key-off back-feed;
- a fused, clamped logic supply and a fused AUX +12 V pin;
- clamped crank/cam inputs;
- two drivers per injector wire on 1989-93.

Every fix was re-simulated. Two wires still need checking on a car: the 1989-95 tach cavity 2I and the NB alternator control wire (1999-2000 1O, 2001-05 3M).

## Ordered boards, 2026-11

**The boards ordered in November 2026** are the set before the current one (daughterboard rev 0.9). Their files are kept in
[`ordered-boards/2026-11/`](ordered-boards/2026-11/), with [what to rework, check and set before first power](ordered-boards/2026-11/BRING-UP.md); what the rev 0.10 review means for them is in
[VERIFICATION.md](VERIFICATION.md#the-ordered-rev-09-boards).

### What the bring-up of the rev 0.9 boards should settle before more boards are ordered

These were the checks in the previous ORDERING.md ("Settle these on the received rev 0.9 boards first"). Each of
them can change a current board or how you fit it. The measurements are described in
[BRING-UP.md](ordered-boards/2026-11/BRING-UP.md).

| Check | What the answer changes |
|---|---|
| **A/C request and clutch** (1996-97 cavities 1K, 1L): switched to ground or to 12 V? | The boards fit R21 / R22 (4.7 kΩ to 12 V) because the stock ECU's voltage tables show switches to ground. If a car drives either wire to 12 V, leave that resistor off (delete its line from the JLC BOM and placement file) and set the input back to active high. |
| **Tachometer** (1996-97 4L; 1999-2000 2K; 2001-05 3O): about 0 V or 12 V with the stock ECU out? | At about 0 V the cluster needs a pull-up of about 1 kΩ to switched 12 V. The 1996-2005 motherboards have a footprint for it since rev 0.15: R37 (2.2 kΩ, 1206), not fitted. On an earlier board it is wired by hand. |
| **Harness header fit.** The rev 0.9 motherboards have 1.1 mm holes; TE asks for 1.35 mm. | The motherboards drill 1.3 mm on 1996-97, 1999-2000 and 2001-05. If the pins went into 1.1 mm without force, 1.3 mm is comfortable. The 1989-95 board has 1.3 mm too since rev 0.26. |
| **Case fit, 1996-2005.** The November motherboards use the NA outline and mounting holes and do not bolt in; from rev 0.21 (1996-97) / 0.22 (1999-2005) the boards have the stock outline, measured from photographs. | Measure a stock 1996-97 / NB case against the current board's holes and outline. The 76-position header is 130 mm wide. Do not order 1996-2005 motherboards in quantity until a board has fitted a real case. |
| **Injector inductance** (LCR meter, injector unplugged) | Every clamp and temperature figure assumes 20 mH. Near 8 mH there is margin to spare; near 20 mH on a 1989-93 car read the high-rpm note in the README. No board change either way. |
| **Wideband heater current in a hot cabin** | Fuse F1 (2920L300, 3 A hold at 25 °C) holds 1.99 A at 60 °C, against a cold-heater peak of about 2.25 A. If it trips, fit the 5 A part, 2920L500/30GR (C19078763, same pads), which the current motherboards have. |
| **Part orientation** on the received boards (BRING-UP item 3) | The rev 0.9 placement file was made with the same rotation rules (`JLC_ROT`, 2026-10-31) as the current one. A part that came out wrong there will come out wrong again: fix its rule ([ORDERING.md, check the placement preview](ORDERING.md#3-check-the-placement-preview)) before ordering. |
