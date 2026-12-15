# To do

The project's open work in one list. Tick an item (`- [x]`), add the date and the commit, and move it to **Done**
when it is finished; add new items under the section they belong to. Details stay where they are written up: each
item links to them.

## Next
- [ ] **Board design service** ([design.html](https://singularityboards.com/design.html), text in
  [website/site/pages/pages.js](website/site/pages/pages.js)):
  - [ ] Check what the page promises: what $5,000 covers and what costs extra, payment before we have seen the idea (money back if it needs more than $5,000), changes after
    the schematic and after the layout, the customer gets the KiCad files, designs stay private.
  - [x] 2026-12-14: *Buy it now* button, through a PayPal Payment Link (`"design_link"` in [website/shop/shop.json](website/shop/shop.json)).
  - [ ] Decide the About page's opening line (`WHO` in `pages.js`).
  - [ ] Advertise it outside the website.
- [ ] **Run the firmware unit tests** with the 2001-02 change (`firmware/board/tests/test_miata_ecu.cpp`, new
  `Nb2VariantSurvivesResetFromStoredType`). The CI firmware workflow runs them on a pull request; a local build on a
  small machine was cut off before it finished.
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
- [ ] **Make the ordered boards ready to ship:** R110 to 62 ohm on each daughterboard (the wideband reads wrong without it), R21 / R22,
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
- [ ] **J2: change pins 5 to 8 for Innovate's cable.** Its wiring drawing (old part numbers 3887, 3889, 3890) turned up on 2026-12-14. Pin
  *n* of the cable meets pin *n* of J2 (checked against Molex's drawing SD-43045-001 and a drawing of the 43025 housing). Pins 1 to 4 were
  guessed right, 5 to 8 were not:

  | J2 pin | Boards now (rev 0.23 / 0.19 / 0.20) | Innovate's cable | Change to |
  |---|---|---|---|
  | 1 | IP | IP (Bosch pin 1) | - |
  | 2 | VM | VM (Bosch pin 2, two wires) | - |
  | 3 | heater - | heater - (Bosch pin 3) | - |
  | 4 | heater + | heater + (Bosch pin 4) | - |
  | 5 | RT | **UN** (Bosch pin 6) | UN |
  | 6 | UN | **shield** | 0 ohm link: GND for this cable, RT for a lead with all six wires |
  | 7 | empty | heater -, second contact | heater - |
  | 8 | empty | heater +, second contact | heater + |

  **As the boards are, the wideband cannot work with this cable** (its sense wire lands on RT). Change `J2` in `scripts/mb_common.py` and
  `scripts/mockup_8995.py`, reroute the four motherboards, and fix the print on the board, INSTALL.md, README.md and the parts lists. Still
  meter a real cable (38900) before the first use. Check its terminal plating too: J2's header is gold.
- [ ] **Innovate's cable has no trim-resistor (RT) wire** (the drawing confirms it: Bosch pin 5 goes nowhere), and our wideband needs it: without
  RT, lambda 0.80 reads about 0.71 (100 ohm trim), so the engine would be leaned out under load. Decide: add free-air calibration to
  the wideband firmware, as Innovate's own controllers do, or sell and recommend only a lead with all six wires, e.g. Haltech HT-010719
  ([evidence](mockups/2026-12_1989-95/README.md)).
- [ ] **F1 and F4 in a hot cabin:** resettable fuses hold less when hot (a similar 1.1 A part holds 0.52 A at 85 °C). F1 is 5 A
  hold since rev 0.23 / 0.19 / 0.20 (about 3.3 A at 60 °C, 2.2 A at 85 °C). Check both data sheets against the boost valve and
  the sensor's warm-up; on the first build, log the heater current with the board hot
- [ ] **Heater feed in a partial short:** F1 (5 A hold) trips only above 5 to 10 A, so a fault drawing 5 to 10 A runs on through
  the 1 mm heater track and the 1.2 mm battery track. Decide at the next layout whether to widen them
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
- [ ] **Still open from the 2026-11-02 findings:** LSU pump / virtual-ground wires shorted to battery (N3), 24 V jump
  start with a sensor wire shorted (N6), N11 (1994-95 2L on a car), N12, N13
  ([VERIFICATION.md](VERIFICATION.md#new-hardware-findings-2026-11-02)).
- [ ] **Minor, not changed:** knock amplifier gain (clips above about 284 mV), MAP divider loading above about 210 kPa,
  NB charge-warning lamp not driven ([VERIFICATION.md](VERIFICATION.md#open-items), Minor).
- [ ] **Ordered rev 0.9 daughterboards:** no series resistor at the driver inputs (A1); rework or accept
  ([VERIFICATION.md](VERIFICATION.md#the-ordered-rev-09-boards)).

## Tooling and docs
- [ ] **Shop pictures and text** (`website/`) still show the boards before rev 0.21 / 0.17 / 0.18 (now 0.23 / 0.19 / 0.20) and AEM's harness: update
  them when these boards go on sale (`scripts/render_photos.py`).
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
  outside the repository. Regenerate them for rev 0.15 / 0.23 / 0.19 / 0.20, and after each release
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
