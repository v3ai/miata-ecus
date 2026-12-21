# To do

The project's open work in one list. Tick an item (`- [x]`), add the date and the commit, and move it to **Done**
when it is finished; add new items under the section they belong to. Details stay where they are written up: each
item links to them.

## Next
- [ ] **Decide what to do about the first verification run's findings** ([record](VERIFICATION.md#verification-run-of-2026-12-21);
  [checklist](verification/README.md): 351 points, 50 known wrong, 144 to measure on a bench and 66 in a car, 62 open, 29 right).
  The run fixed nothing: each fix is its own step. "Run verification on the boards" means one such run.
- [ ] **Board design service** ([design.html](https://singularityboards.com/design.html), text in
  [website/site/pages/pages.js](website/site/pages/pages.js)):
  - [ ] Check what the page promises: what $5,000 covers and what costs extra, payment before we have seen the idea (money back if it needs more than $5,000), changes after
    the schematic and after the layout, the customer gets the KiCad files, designs stay private.
  - [x] 2026-12-14: *Buy it now* button, through a PayPal Payment Link (`"design_link"` in [website/shop/shop.json](website/shop/shop.json)).
  - [ ] Decide the About page's opening line (`WHO` in `pages.js`).
  - [ ] Advertise it outside the website.
- [ ] **Merge the review fixes** (branch `worktree-review-fixes`, notes in
  [review/2026-12/README.md](review/2026-12/README.md)) after CI passes.
- [ ] **Release notes for the next firmware build:** a car set up as 2001-02 with older firmware must press the 2001-02
  button again after updating ([firmware README](firmware/README.md#choosing-the-year)).

- [ ] **Shop, at PayPal: ten links, one per board and package** (ECU only $350, Complete kit $550), so *Buy now* opens the exact
  checkout. Then put them in [shop.json](website/shop/shop.json) (that turns the package selector on), rename *Board only* to *ECU only*
  in [make_products.py](website/products/make_products.py), and switch the five shared links off.
- [ ] **Shop, at PayPal:** stock so that *Board only* and *Complete kit* together are no more than the boards there are; block non-US
  shipping addresses; an Alabama sales tax license
  ([website/shop/README.md](website/shop/README.md)).
- [ ] **Figure out the case holes.** The 1996-2005 boards use the 1990-95 outline and holes as a stand-in (four M4 on 1996-97 and
  1999-2000, six on 2001-05): nobody has measured those cases, so a sold board may not bolt in.
  - [ ] Get a stock ECU case for 1996-97, 1999-2000 and 2001-05, and measure with calipers: hole centres, board outline, height
    inside, harness plug window.
  - [ ] Check the 1989-95 board in a real case too (its holes come from another open-source board).
  - [ ] Say what to do with the boards already made if the holes do not match (drill, slot or adapter), and put it in the
    [installation guides](website/site/install/README.md).
  - [ ] Correct the outline and holes on the next motherboards.
- [ ] **Oxygen sensor leads for the complete kits:** Molex 43025-0600 at the board's end, made and metered by hand.
- [ ] **Make the ordered boards ready to ship:** the rework under *Known faults on the boards* (R110 above all), then
  flash and bench-test ([list](website/shop/README.md#before-you-ship-a-board)). Only the 1996-97 board has run in a car.
- [ ] **Publish a firmware release:** the Releases page is empty, so nobody can download the TunerStudio definition (`.ini`) for a
  board. Until then send the `.ini` with every order: the [installation guides](https://singularityboards.com/install/) say we do.
- [ ] **Installation guides on the website:** correct them after each year's first install, and swap in real photos
  ([website/site/install/](website/site/install/README.md)).
- [ ] **Air-temperature connectors in the engine bay: make sure they are right, then put them on the BOMs.** Only for cars whose
  airflow meter (1990-97) or stock airbox (1999-2005) comes out. Details: [research](research/iat_adapter_connectors.md#still-open).
  - [ ] Buy one per year range and fit it to a real harness plug; ring out which cavities carry the two sensor wires (one on the
    1994-97 plug may be 5 V). Least sure: 1989, 1995-97, 1999-2005 other than the Mazdaspeed.
  - [ ] 1990-93, 7-way: Hummelink AFMNA6M (backorder on 2026-12-12), or the Speedy EFI 89-93 delete plug. Find the maker's own
    part number. The fuel pump needs its own wire once the meter is out.
  - [ ] 1994-97, 5-way: Ballenger CONN-100984, terminals CONN-100069, seals CONN-00145 (kit CONN-76059, pigtail CONN-86059), or
    the MiataSource 94-97 harness.
  - [ ] 1999-2005, 2-way: Ballenger CONN-85972 lead, or CONN-100305, CONN-100306, CONN-100005, CONN-00119 (kit CONN-75730,
    pigtail CONN-85730).
  - [ ] Sensor end, every year: GM sensor SNSR-02057PK (already on the BOMs), or plug CONN-51558, CONN-56468, CONN-56559.
  - [ ] Check price and stock at Ballenger (last read in November), then add the parts as optional, customer-fitted rows to each
    year's file in [bom/](bom/) and bom/ordered-2026-11/, and to `additional-parts/order_all_boards.csv`.

## Known faults on the boards
What is known to be wrong, collected on 2026-12-21 from the board checks, the reviews and the ordering guide. Things nobody has
tested yet are under *Build and test on hardware*.

### Current boards (daughterboard rev 0.15, motherboards rev 0.24 / 0.20 / 0.21)
- [ ] **A short on the harness sensor 5 V wire also takes the crank and cam pull-ups** (PWR-01, INP-01, SAFE-01 in the
  [checklist](verification/README.md)). The hall pull-ups (D35) are fed from V5_EXT, the same supply as the throttle sensor, the
  temperature sensors' bias, the flex pull-up, the NB alternator pull-up and the add-on header's 5 V pin, so one chafed 5 V wire or a
  faulty add-on stalls the engine and it will not restart. VERIFICATION.md's safety table rates that short "OK". Decide: feed the
  pull-ups from the board's own 5 V (D35 keeps blocking a trigger wire shorted to battery), or accept it and say so.
- [ ] **An ignition pin released while running is not held low** (IGN-01). When a tune change takes an ignition pin away from rusEFI
  (pin set to none, pin or mode changed), the pin becomes an input with pull-up; against the 10k pull-down RN1 the line can sit at up
  to 0.86 V, above the 0.8 V the TC4427A and the 74HCT04 guarantee as low, and that coil output could stay on until the next restart.
  The fifteen low-side lines are parked by the board's firmware; add the four ignition lines to the same list.
- [ ] **A first Burn cut off after a firmware update can bring the car back as a 1989-93** (MCU-11). If the update changed the settings
  layout and the key is turned off while the first copy is being written, rusEFI falls back to the default tune instead of keeping the
  year. Correct the fallback (a few lines in rusEFI's `readConfiguration()`), and until then say in the update notes: make the first
  Burn with the key held on, and check the year afterwards.
- [ ] **Parts rated to 85 °C are not in the thermal report** (THM-03): the level shifters U11 / U12, the clamp reference U15 and the
  wideband processor U102. By the last recorded model they reach 85 °C at about 50 °C case air (34 °C on a 1989-93 car in batch mode at
  sustained high load). Add them to `board_thermal.py`'s report, measure them in the closed case, and price 125 °C-grade parts.
- [ ] **Name the surface finish in the order notes** (ASM-08): ENIG for the daughterboard. JLCPCB offers no HASL at six layers, which
  leaves ENIG or OSP, and OSP does not suit castellations that are soldered in a second heat cycle.
- [ ] **USB-C socket: locating holes 0.194 mm from its own ground pads** (ASM-23), under the board's 0.25 mm rule and 0.006 mm under
  JLCPCB's figure for tracks. KiCad's library footprint, unchanged. Accept it with a recorded DRC exclusion, or trim the pads' corners.
- [ ] **The wideband debug pads under the module face motherboard ground copper** (WB-24). J102's bare +3V3, SWDIO, reset and SWCLK pads
  are on the module's underside, 0.1 mm above the motherboard's ground pour and one ground via, with only the motherboard's solder
  mask between. Keep copper out from under J102 on the motherboards, or cover the pads. README still calls J102 a fallback; it cannot
  be reached once the module is soldered down.
- [ ] **The wideband plug's contacts are rated below the heater fuse.** J2 is a JST PUD header again (for AEM's harness 30-3427): JST
  rates its contacts at 3 A, and F1 holds 5 A and trips at 10 A. In normal use the heater stays inside the rating (up to about 2.8 A
  for the first seconds from cold by our estimate, about 1 A warm), but a fault drawing 3 to 10 A is not switched off.
  **AEM's answer (by email, 2026-12-21):** the harness wires are 22 AWG; AEM recommends a 5 A inline fuse; the draw is highest
  during the heat cycle, typically 3 A; replacement pins are the ones listed in the instruction manual. So F1's 5 A is what AEM
  fuses this harness with, and AEM's own heat-up figure, 3 A through this same plug, is at JST's rating for the contacts.
  Decide: keep 5 A as AEM does; or a 4 A fuse (LUTE 2920L400/30GR, C19078761, same pads), which holds only 2.65 A at 60 °C, below
  AEM's 3 A heat-up figure; or the 3 A one with a gentler warm-up in the wideband firmware. (WB-04, WB-05, WB-27 in the checklist.
  The 5 A part itself holds 3.32 A at 60 °C and 2.92 A at 70 °C, close to AEM's 3 A: measure a warm-up on a hot board, WB-07. The heater
  switch Q101 limits at 12 to 24 A and sits on the low side, so it protects only itself: `mb_common.py`'s comment says otherwise.)
- [ ] **1996-2005 boards may not bolt into the case:** their outline and holes are the 1990-95 ones, on the November boards too
  (*Figure out the case holes*, under Next).
- [ ] **1989-95: the harness header's holes are too small.** 1.1 mm, where TE asks for 1.35 mm (read from the 76-pin header's drawing;
  the other boards drill 1.3 mm). The 1.5 mm pads must grow with them. Until then test-fit the 174917-6 before soldering, and ream a hole
  by hand if a pin binds ([ORDERING.md](ORDERING.md#6-not-in-this-release)).
- [ ] **A wideband wire shorted to battery burns a resistor on the daughterboard** (N3). The only real failures left in
  `board_checks.py`: the trim-resistor wire (J2 pin 1) overloads R108 (47 ohm, 0.25 W: 2.3 W at 14.4 V), the pump wire (pin 5) R110
  (62 ohm: 0.57 W) and R108 (0.42 W). The chips survive; the wideband is dead until the resistors are replaced. In J2, heater + (pin 8)
  sits beside the sense wire (pin 6) and an empty position, not beside either of those two. But pin 1, the trim-resistor wire, sits beside
  pin 2, heater -, which is at battery voltage through the heater whenever the heater switch is off (WB-03, WB-09 in the checklist; PWR-18
  is the bench check of Q20 in the same fault at 24 V). Decide: accept it and write the repair up, or protect both wires without upsetting the pump current
  ([VERIFICATION.md](VERIFICATION.md#rev-08-driver-temperature-and-protected-outputs)).
- [ ] **The wideband runs its sensor about 40 °C cold** (N12: about 740 °C instead of 780 °C, simulated), because it reads the sensor's
  resistance 27 % low; FOME's circuit does the same. Fix by calibration in the wideband firmware, or accept it
  ([VERIFICATION.md](VERIFICATION.md#new-hardware-findings-2026-11-02)).
- [ ] **Processor's analog supply filter is in the wrong place:** C12 and ferrite FB1 are 8 to 9 mm from the processor's VDDA pin (U1 pin 22). The
  readings work; move them beside the pin at the next daughterboard layout ([NEXT-REV.md](review/2026-11/NEXT-REV.md)).
- [ ] **Stock outputs that nothing drives** (OUT-26): the purge solenoid on 1989-95 (2X), the pressure-regulator solenoid on 1994-95 (2R) and the
  VICS intake solenoid on 1999-2000 (3Q) are wired to a driver but the firmware gives them no function; the NB charge-warning lamp
  (1999-2000 1Q, 2001-05 3U) has no driver at all.
- [ ] **Small ones:** the knock amplifier clips above about 284 mV; the MAP sensor's divider loads it above about 210 kPa; in a 24 V jump
  start some analog pins sit at 3.6 to 3.9 V, just over what ST allows (no resistor is over its rating, N6); 1994-95 pin 2L needs
  checking on a car (N11) ([VERIFICATION.md](VERIFICATION.md#open-items)).

### Boards ordered in November 2026 (daughterboard rev 0.9)
The rework list is [BRING-UP.md](ordered-boards/2026-11/BRING-UP.md).
- [ ] **R110 is 0.62 ohm instead of 62 ohm** (NOV-01), so the wideband reads about lambda 1.0 whatever the mixture is. Replace it on every board (LCSC
  C17971), before lambda protection is used.
- [ ] **R21 and R22 are not fitted** (NOV-02): without them the current firmware reads the A/C request and clutch switches as pressed all the time.
  Fit 4.7k 0603 (C23162).
- [ ] **No series resistor at the injector and valve drivers' inputs** (NOV-03, A1; ST asks for at least 150 ohm): rework Q1 to Q8 by hand with 220 ohm, or
  accept it ([VERIFICATION.md](VERIFICATION.md#the-ordered-rev-09-boards)).
- [ ] **Heater fuse F1 can trip in a hot cabin:** the 3 A part holds about 2 A at 60 °C and a cold heater draws up to 2.25 A. If the wideband
  times out on a hot day, fit the 5 A part (2920L500/30GR, C19078763, same pads).
- [ ] **Vias in the solder pads may not have been filled** (about 470 of them): check the JLCPCB order record. If they were not, look at the Q1
  to Q8 tabs and the processor's pins for solder that ran down a hole.
- [ ] **Header holes are 1.1 mm on every motherboard:** test-fit the harness header before soldering it.

## Build and test on hardware
- [ ] **Write up the first install** (1996-97, motherboard rev 0.7 + daughterboard rev 0.9): the readings
  [quickstart/1996-97.md](quickstart/1996-97.md) asks for, and what was learned.
- [ ] **Build a castellated board** (daughterboard rev 0.15 on a current motherboard): [BUILD.md](BUILD.md) is
  unchecked until then.
- [ ] **Reflowing the two boards together:** figure out whether reflowing, a hot plate or hot air actually works for
  soldering the daughterboard onto the motherboard, or whether something gets messed up. [BUILD.md](BUILD.md) step 4
  describes it but nobody has done it. Check: the daughterboard's own parts going through a second reflow (heavy
  parts shifting, moisture-sensitive parts), the motherboard's plastic parts if the whole board sits on a hot plate
  (harness header, MAP sensor, USB-C, plugs, J5), the very different thermal mass of the 6-layer module and the
  2-layer motherboard, warping, and whether hot air from the top can melt the joints under the module's edges.
- [ ] **Make a test bench with connectors for all Miata years:** the mating ECU-side harness plugs for 1989-93,
  1994-95, 1996-97, 1999-2000 and 2001-05, so any motherboard can be plugged in and run on the bench.
- [ ] **Run each other year in a car:** 1989-93, 1994-95, 1999-2000, 2001-05 (each quickstart says "nothing here has
  been run in a car yet").
- [ ] **Measure an injector's inductance** with an LCR meter (A3); it sets every clamp energy and board temperature
  ([VERIFICATION.md, Open items](VERIFICATION.md#open-items)).
- [ ] **Board temperature at sustained high rpm** (Heat, N8): measure the module on a motherboard, in its case, at
  load ([VERIFICATION.md](VERIFICATION.md#open-items)).
- [ ] **Plug an AEM 30-3427 harness into J2** (nobody has): the plug must latch in the JST header, the wire colours must match the print
  beside it, and each J2 pin must reach the sensor-plug pin [INSTALL.md](INSTALL.md#header-pin-maps) gives. AEM's pin numbers are taken
  to be JST's circuit numbers; AEM does not say so. Measure the opening the plug needs in the case edge, and write it into INSTALL.md.
- [ ] **Try the daughterboard key:** measure D5's height on a real board (data sheets say 2.0-2.44 mm) and check that a module
  turned round cannot reach its lands.
- [ ] **J5's plug under the lid:** measure the height left above J5 in each stock case with the 43025-2000 plug and its wires
  fitted, and settle where the wires leave the case. The latch faces the daughterboard, about 11 mm from its edge: check that a
  finger can press it.
- [ ] **NB alternator control wire (M5):** whether it needs the pull-up (not fitted by default).
- [ ] **1989-95 tach cavity 2I:** confirm from the wiring diagram that it is an output, not fed by the igniter.
- [ ] **Unchecked steps in INSTALL.md:** paired-injector options for track use, the J5 add-on header, the fuel pump
  switching on NA6, the AUX plug ([INSTALL.md](INSTALL.md), each marked **Unchecked**).

## Hardware: next revisions
- [ ] **Decide whether to remove every shunt jumper (vibration problems):** a push-on shunt can work loose or go intermittent in a
  car.
  - [ ] Where they are: the current 1989-95 board only, JP5 (TACH COP, open on a stock car) and JP6 (2O: AFM or BOOST); the other
    current boards have none. The boards ordered in November each have JP1 (air-temperature source, STOCK or EXT).
  - [ ] What a lost shunt does: JP6 on BOOST runs the fuel pump relay on a 1989-93 car without its airflow meter; JP5 feeds the
    tachometer after a coil-on-plug conversion; JP1 is the air-temperature reading.
  - [ ] Options: 0R links or solder bridges, like the year links (R38-R42); choose by firmware; or keep the headers and lock the
    shunt (tight-fit shunt, a dab of silicone, or a soldered wire). An owner must still be able to change JP5 and JP6 later.
  - [ ] Say what to do about JP1 on the boards already made, and put it in the installation guides.
- [ ] **Decide whether we have the right microSD holder (daughterboard J4), and evaluate other options.** Now: Molex 47219-2001,
  hinged with a sliding lid (LCSC C164170, $0.59, 110 in stock on 2026-11-17), chosen over a push-pull type (Molex 104031-0811) that
  holds the card by friction only ([audit, A5](research/rev0.10_design_audit.md)).
  - [ ] Check this one: holds the card under vibration, heat (rated -20 to +85 °C), room to open the lid and reach the card in the
    closed case, height, stock.
  - [ ] Compare with a push-push (spring eject) holder, other hinged ones with a wider temperature range or more stock, and no
    holder at all (memory soldered on the board).
  - [ ] Pick one, and write down why; a different part means a new footprint, the BOM, and its model in
    [viewer/connectors.py](viewer/connectors.py).
- [ ] **F1 and F4 in a hot cabin:** resettable fuses hold less when hot (a similar 1.1 A part holds 0.52 A at 85 °C). F1 is 5 A
  hold since rev 0.23 / 0.19 / 0.20 (about 3.3 A at 60 °C, 2.2 A at 85 °C). Check both data sheets against the boost valve and
  the sensor's warm-up; on the first build, log the heater current with the board hot
- [ ] **Heater feed in a partial short:** F1 (5 A hold) trips only above 5 to 10 A, so a fault drawing 5 to 10 A runs on through
  the 1 mm heater track, the 1.2 mm battery track and J2's contacts (*Known faults*). Decide at the next layout whether to widen the tracks
  ([research](research/wire_and_connector_20awg_microfit.md)).
- [ ] **Taller buttons:** swap BOOT (SW1) and RESET (SW2) for buttons with a taller plunger, easier to press. Today
  both are the low XKB TS-1187A SMD tactile switch (LCSC C318884, `BTN` in `scripts/design.py`). Pick one JLC stocks
  with the same footprint if possible, else update the footprint and the placement.
- [ ] **Are parts too close to each other, on every board?** Check the daughterboard and each motherboard. KiCad DRC
  passes, but that covers copper clearances; check part spacing too: courtyard overlaps (and whether the DRC rule
  for them is on), JLCPCB's assembly spacing rules, room for an iron or hot air to rework a part, tall parts
  beside connectors and the buttons, and hot parts (drivers, regulators) side by side.
- [ ] **MAP sensor MPX5700AP is NRND:** add a connector for an external sensor on the next motherboard revision; buy
  the sensors needed now ([VERIFICATION.md](VERIFICATION.md#open-items), Supply).
- [ ] **Harness headers going obsolete** (TE: all four "not currently available"): buy ahead, plan a replacement
  ([VERIFICATION.md](VERIFICATION.md#open-items), Supply).

## Tooling and docs
- [ ] **Checklist points known to be wrong in the tools and documents** ([verification/](verification/README.md); `scripts/verification_status.py --list FAIL`
  lists them; the evidence is in the track files): OUT-31, THM-10, TOOL-02, TOOL-20, DOC-01, DOC-02, DOC-03, DOC-04, DOC-05, DOC-06, INV-01, INV-02, INV-03, INV-05.
  Added by the run of 2026-12-21: MCU-24, MB-37, FW-02, FW-23, TOOL-03, TOOL-08, TOOL-21, TOOL-22, DOC-07, DOC-09, DOC-10, DOC-12, SRC-02, SRC-07, SAFE-01, INV-04,
  INV-08, INV-09. In short: the 1989-95 pin table still names jumpers JP1 to JP4 (0 ohm links R38 to R42 since rev 0.19); old part names in
  sources and documents (ULN2003, SN65HVD230, TCAN1042, a nitrous relay on J5-18); ORDERING.md lists three things as missing that the boards
  now have; the unit-test records say 18 (19 ran and passed in CI); two self-order lists do not give the harness header's LCSC number; the
  costed parts lists are a revision behind; the safety table has no row for a 3 to 10 A heater fault; no firmware release or .ini is
  published and firmware/README.md points to the empty Releases page; the fault simulator always exits 1 and models the NB alternator wire
  as a 4 ohm field; the firmware workflow has failed since 2026-11-24 (the wideband image carries its build date, so the byte-for-byte
  check cannot pass on another day: fix the date in `firmware/wideband/build.sh`); the placement check reports J1, J2 and J102 turned on
  the module; no check runs automatically when a board changes; the release scripts leave out the part-number and silkscreen checks.
  In short: the README's daughterboard revision, the MAP barb's direction in BUILD.md, the switch pull-ups in firmware/README.md, a
  comment citing a VERIFICATION section that does not exist, VERIFICATION.md's header and its safety table's fuses, a ULN2003 comment
  in design.py, the four motherboard READMEs titled "rev 0.3", `reexport.sh` not stopping on some failed checks and not running under
  KiCad 7, the fault simulator's old fuse values, CI's circuit simulation of an old circuit, and the emulation bench asserting the
  wrong air-temperature curve.
- [ ] **`board_checks.py` reports a misfit that is not there:** "J2 off by 0.600 mm" on all four motherboards. J2 there is the daughterboard's
  lower edge, not the oxygen-sensor plug. The solder lands sit 0.3 mm outward on both edges on purpose (`LAND_OFF` in
  `scripts/castellate_mb.py`), and the check measures from the upper edge only. Allow for the offset, so that a real misfit shows.
- [ ] **ORDERING.md section 6 lists three faults that are fixed:** 1B's narrow track (1.2 mm now), and the missing pull-up footprints for the alternator
  (D6 / R43) and the tach (R37). Take them out.
- [ ] **Shop pictures and text** (`website/`) still show the boards before rev 0.21 / 0.17 / 0.18 (now 0.24 / 0.20 / 0.21), where J2 stands
  elsewhere on the bottom edge and J5 is a ribbon-cable header: update them when these boards go on sale (`scripts/render_photos.py`).
- [ ] **cEFI** ([v3ai/cefi](https://github.com/v3ai/cefi)): switch from rusEFI when it is mature enough. Compared on
  2026-12-08 ([research/cefi_vs_rusefi.md](research/cefi_vs_rusefi.md)): pin map right (53 of 53 on rev 0.14), same
  year presets, builds, tests pass, but never run on hardware. Next: bench it (cEFI milestone M0), then the 1996-97
  car; fix the five issues the note lists (gcc 13 test build, no CI, no tune layout version, wideband image not built
  in, heater rule).
- [ ] **`daughter_make.sh` end to end** after the pin-header change (about an hour of routing; needs the KiCad
  footprint library).
- [ ] **Renode bench in CI:** `sim.yaml` runs only by hand (`workflow_dispatch`); decide whether it should run on
  pushes.
- [ ] **Costed BOMs** (`bom/`, `*_costed_bom.csv`) are still for daughterboard rev 0.14: they come from a price snapshot
  outside the repository. Regenerate them for rev 0.15 / 0.24 / 0.20 / 0.21, and after each release
  ([README](README.md#making-a-release)).

## Competitors
- [ ] **How competitors orient the MAP sensor** (ours: barb straight at the bottom edge).
- [ ] **Compare the ones not yet written up** (Beer Money, Haltech, Adaptronic, MS Labs) the way
  [research/other_miata_pnp_boards.md](research/other_miata_pnp_boards.md) does the others.

| ECU | Product | Written up |
|---|---|---|
| Link | [MX5Link (MX5NAX)](https://linkecu.com/collections/mazda-ecus/products/mx5link-mx5nax) | [research](research/other_miata_pnp_boards.md) (Link G4X plug-ins, MX5X) |
| Beer Money Motorsports | [Miata 96-97 standalone](https://www.beermoneymotorsports.com/products/miata-96-97-standalone-ecu) | no |
| DIY-EFI | [CORE4 MK1 MX5 3-plug PnP](https://diy-efi.co.uk/product/core4_mk1_mx5_3plug_pnp) | price only ([website/README.md](website/README.md)) |
| Speedy EFI (Speeduino) | [94-95 NA8 plug-and-play kit](https://speedyefi.com/product/94-95-na8-miata-plug-and-play-ecu-kit/) | [research](research/other_miata_pnp_boards.md) (Speeduino NA6 PNP) |
| MegaSquirt (MSPNP2) | [Gen2 PnP, 1994-95 manual](https://www.maperformance.com/products/megasquirt-gen2-pnp-ecu-1994-1995-mazda-mx-5-miata-manual-mspnp2-mm9495) | [research](research/other_miata_pnp_boards.md) (DIYAutoTune / AMP EFI) |
| AMP Engine Management | [AMP PNP ECU with wideband](https://trackdogracing.com/AMP-PNP-ECU-WB.aspx) | [research](research/other_miata_pnp_boards.md) (AMP EFI) |
| Haltech | [Elite 750 NA plug-and-play adaptor harness](https://www.miataspeed.com/products/elite-750-mazda-miata-mx-5-na-plugnplay-adaptor-harness-kit) | no |
| Motorsport Electronics | [ME221 plug-in](https://fab9tuning.com/mazda-mx-5-me221-plug-in-ecus/) | [research](research/other_miata_pnp_boards.md) (ME221 / ME442) |
| Adaptronic | [M1200 PnP Miata](https://fab9tuning.com/m1200-adaptronic-ecu-pnp-miata-system/) | no |
| MS Labs | [MS3 Mini plug-and-play](https://bofiracing.com/engine-performance/engine-electrical-ignition/ecus-engine-management/ms-labs-ms3-mini-plug-and-play-ecu/) | no |
| rusEFI Hellen (open source) | Hellen NA6 / Hellen64 / Hellen72 | [research](research/other_miata_pnp_boards.md) |

## Done
- [x] 2026-12-21: **first verification run** ([record](VERIFICATION.md#verification-run-of-2026-12-21)): every point worked by five
  tracks with the makers' datasheets, every problem checked twice more. 351 points: 50 wrong, 29 right, 144 for the bench, 66 for a
  car, 62 open. One finding did not hold (the harness headers can be bought: TE lists them as active, distributors hold stock).
- [x] 2026-12-21: **firmware unit tests with the 2001-02 change**: ran in CI on 2026-12-12 (run 49003016947, commit 718b06d), 19
  passed, `Nb2VariantSurvivesResetFromStoredType` among them; the firmware has not changed since (INV-06).
- [x] 2026-12-21: **verification checklist** in [verification/](verification/README.md): three independent reviews and a pass over the
  earlier records merged into 333 points in five tracks, each with a state; how a verification run works; `scripts/verify_tools.sh`
  (every check tool, changing nothing) and `scripts/verification_status.py` (format and counts). Record in
  [VERIFICATION.md](VERIFICATION.md#review-of-everything-that-could-be-wrong-and-the-checklist-2026-12-21).
- [x] 2026-12-21: **the wideband plug J2 takes AEM's sensor harness 30-3427 again** (JST PUD header, AEM's pin order, its wire
  colours printed beside it) on every current motherboard, now rev 0.24 / 0.20 / 0.21; every motherboard track routed anew
  ([CHANGES.md](CHANGES.md)). This replaces the two Innovate-cable faults listed here before (pins 5 to 8, no trim-resistor wire).
- [x] 2026-12-15: **heater fuse F1 is 5 A hold** (LUTE 2920L500/30GR, C19078763) on every current motherboard, now rev 0.23 /
  0.19 / 0.20 ([CHANGES.md](CHANGES.md)). The November 2026 boards keep their 3 A part.
- [x] 2026-12-14: **[About](https://singularityboards.com/about.html) and [board design](https://singularityboards.com/design.html) pages**
  ($5,000 a board; it was $1,000 until later that day), in the menu, with a homepage panel and a link in the black bar on every page.
- [x] 2026-12-13: **new design for the [3D viewer](https://singularityboards.com/viewer/)**: the website's look and menu, numbered parts, search,
  details beside the board, phones, links to a part (`?board=1996-97&part=J1`).
- [x] 2026-12-13: **connectors and microSD holder modelled like the real parts** in the 3D viewer and the README and labelled
  pictures ([viewer/connectors.py](viewer/connectors.py)); the website keeps its earlier renders.
- [x] 2026-12-13: product pages have the first-run video, the installation guide; *Install* in the menu; a photo
  of the built board below the video on the homepage.
- [x] 2026-12-12: **installation guides in pictures** on the website, one per board on sale (`/install/`).
- [x] 2026-12-12: **the shop sells:** Buy now opens PayPal Payment Links; terms page ([website/shop/README.md](website/shop/README.md)).
- [x] 2026-12-12: **resistors and diodes away from the daughterboard's lands, J5 turned** (latch toward the daughterboard, new pin
  numbers), and the ground spokes of U4 and R36: motherboards rev 0.22 / 0.18 / 0.19 ([CHANGES.md](CHANGES.md),
  [mockup](mockups/2026-12_land-clearance/README.md)).
- [x] 2026-12-12: **20 AWG wire and Micro-Fit 3.0 for J5 and J2:** they fit our loads, with thin-wall wire
  ([research](research/wire_and_connector_20awg_microfit.md)). Closes the 20-pin connector and O2 connector items.
- [x] 2026-12-12: **connector mockup and daughterboard key on all four motherboards, each rerouted from nothing:** motherboards rev
  0.21 / 0.17 / 0.18 and daughterboard rev 0.15 ([CHANGES.md](CHANGES.md)).
- [x] 2026-12-12: **1999-2000 J5.16 ground pad:** KiCad 9 finds nothing unconnected on any released board, so it was KiCad 7's
  fill; the pad is gone in rev 0.18 anyway. Motherboard schematic dates are right too.
- [x] 2026-12-08: the six review findings (docs on the first running board, 2001-02 engine type, netlist checks gate
  releases, schematic revision, from-scratch build and placement, stale bits): branch `worktree-review-fixes`,
  [review/2026-12/README.md](review/2026-12/README.md).
