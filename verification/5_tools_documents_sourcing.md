# Track 5: check tools, documents, sourcing and the built boards

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Verification tools and the strength of the evidence

- **TOOL-01 Everything said about the current revisions is desk work or simulation.** The one built pair is older
  (motherboard 0.7, module 0.9: sockets, other MCU and CAN parts, driver clamps, no castellation, R110 wrong). The
  list of what differs and is therefore untested has never been written down. In the repo: recorded in general terms.
  Raised in 3 of 3 reviews.
  **State: OPEN**
- **TOOL-02 The release script does not stop on several checks it runs.** reexport.sh has `set -e` but no `pipefail`;
  the spacing check is piped through `head`, the ground-island and track-current checks through `tail`; courtyard
  overlaps and starved thermals are excluded; the fault simulator and the thermal model are not run at all. README
  ("Making a release") says it "stops on a failure". Evidence: reexport.sh lines 37, 51, 66, 86. Raised in 1 of 3
  reviews.
  **State: FAIL** (2026-12-21, 7673a5a): scripts/reexport.sh lines 37, 51 and 86 pipe checks through head or tail with
  no pipefail, and it runs neither the fault simulator nor the thermal model; README.md ("Making a release") says it
  stops on a failure.
- **TOOL-03 The fault simulator always reports 8 FAILs** (4 real wideband ones, 4 false "J2 off by 0.600 mm") and
  exits 1, so it cannot gate a release and a new FAIL is easy to miss. In the repo: the false misfit is in TODO;
  gating not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **TOOL-04 The fault simulator shorts one cavity at a time** (to ground, 14.4 V, 24 V, open): no pin-to-neighbour
  shorts in the harness header, J2 or J5, so WB-03-type faults never appear. In the repo: not examined. Raised in 1 of
  3 reviews.
  **State: OPEN**
- **TOOL-05 Its totals did not move when J2 was remapped** (1598 / 265 / 8 before and after rev 0.24): it cannot see
  J2's physical pin order. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **TOOL-06 It never models owner-fitted options** (JP5, R20, R27, R28 / R30, D6 / R43, D3 / D4): those configurations
  are never fault- checked. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **TOOL-07 J2 / J5 faults are simulated on the last year's board only,** though J5-9 and J5-18 mean different things
  per year; a copper mismatch falls back to the design netlist with only a CHECK. In the repo: stated in the tool;
  evidence thin. Raised in 2 of 3 reviews.
  **State: OPEN**
- **TOOL-08 The simulator still models the NB alternator as a 4 Ohm field.** The firmware README says it is a 5 mA
  logic input. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7673a5a): reported as wrong now. The 4 Ohm model is there
  (firmware/tools/board_checks.py line 61); what the alternator's control input really draws has not been checked.
- **TOOL-09 Simulation limits:** DC, single fault; no transients, thermal time constants, reverse battery or
  sensor-cell impedances; the car-side loads are typical guesses (relay 80 Ohm, lamp 50 Ohm, igniter 2 kOhm, oil
  control valve 8 Ohm, injector 13 Ohm), the key ones unmeasured. In the repo: stated in the tools. Raised in 3 of 3
  reviews.
  **State: OPEN**
- **TOOL-10 The rusEFI presets are not in the checkout the simulator reads** (see FW-01). Raised in 1 of 3 reviews.
  **State: OPEN**
- **TOOL-11 The checks encode the design's own assumptions.** Emulation and unit tests, the "expected cavity" table
  and the pin checker were written from the same notes by the same author; the schematic-against-board check compares
  two outputs of the same scripts; no person has reviewed the schematics. In the repo: recorded as a remark. Raised in
  2 of 3 reviews.
  **State: OPEN**
- **TOOL-12 The parts check compares against a hand-curated list** (mpn.json): it cannot catch a wrong entry, a
  maker-specific pinout (PWR-15), a temperature grade or a voltage rating. In the repo: not examined as a limitation.
  Raised in 2 of 3 reviews.
  **State: OPEN**
- **TOOL-13 The firmware emulation** models an F407 at instruction level with custom peripheral models (several
  emulator gaps patched); a pass shows the firmware runs against the models. Last full run 2026-11-14 (FW-02). In the
  repo: recorded. Raised in 3 of 3 reviews.
  **State: OPEN**
- **TOOL-14 Automation gaps:** the firmware-in-the-loop workflow runs only by hand; the module's build script was
  never run end to end. In the repo: recorded in TODO, open. Raised in 1 of 3 reviews.
  **State: OPEN**
- **TOOL-15 Thermal and track-current models are unverified against any measurement;** the thermal self-test rests on
  recalled figures. In the repo: recorded. Raised in 2 of 3 reviews.
  **State: OPEN**
- **TOOL-16 Pin checkers:** MCU pin functions are checked, but not analog-mode limits or 5 V tolerance against
  injected clamp current; one checker still reads the F407 pin file. In the repo: not examined. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **TOOL-17 Thin evidence carried forward:** J2's pin order rests on one product photo (WB-02); battery-feed currents
  were not recomputed for rev 0.24 (MB-02); the close-running-track figure is a length count, not coupled noise
  (IGN-10). Raised in 1 of 3 reviews.
  **State: OPEN**
- **TOOL-18 Unit tests compile the ignition-off cut out** (that bug was found late); other compiled-out paths are not
  listed. In the repo: recorded. Raised in 1 of 3 reviews.
  **State: OPEN**
- **TOOL-19 The wideband flasher was tested against a model of ST's bootloader protocol,** never on a real wideband
  MCU of this board. In the repo: recorded. Raised in 1 of 3 reviews.
  **State: OPEN**

- **TOOL-20 The board checks no longer run under KiCad 7, and the piece needed for KiCad 9 is not in the repository.**
  The comment at the top of scripts/reexport.sh says it works with KiCad 7. It does not: KiCad 7's kicad-cli has no
  "pcb drc" (README says so), and jlc_fab_check.py and silk_clean.py stop with errors under KiCad 7's pcbnew. Under
  KiCad 9 the scripts need a small pcbnew shim for two old call forms (PAD.GetEffectivePolygon and PCB_VIA.GetWidth
  without a layer); the scripts name it, README's example does not mention it, and it is not in the repository, so the
  checks cannot be repeated from the repository alone. Check: scripts/verify_tools.sh under each KiCad version. Found
  while writing verify_tools.sh.
  **State: FAIL** (2026-12-21, 7673a5a): under kicad-cli 7.0.11 verify_tools.sh reports the KiCad DRC as NOT RUN,
  jlc_fab_check.py exits with "module 'pcbnew' has no attribute 'ERROR_INSIDE'" and silk_clean.py with a
  PAD::GetEffectivePolygon error, on all five boards; under KiCad 9.0.9 with the shim all three run. No shim file is
  tracked in the repository.

## Documents and records that disagree with the design

- **DOC-01 README's table of boards gives the daughterboard as rev 0.14.** Everything else says 0.15, and a rev 0.14
  module does not fit the current motherboards. Raised in 3 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): README.md, the row "Daughterboard (all years)".
- **DOC-02 BUILD.md (lines 74-75) says the MAP sensor's barb points toward the middle of the board.** The board
  READMEs, INSTALL and the placement say straight at the bottom edge. A sensor fitted turned round cannot take its
  hose. Raised in 2 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): BUILD.md lines 74-75.
- **DOC-03 firmware/README.md "First start" step 5 says the switch inputs have no pull-up and R20-R22 are not
  fitted.** R21 / R22 are fitted on every current board and the firmware reads A/C and clutch active low. An installer
  may remove them or misjudge the inputs. Raised in 1 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): firmware/README.md lines 252-254 against line 145 of the same file.
- **DOC-04 A firmware comment cites a VERIFICATION section that does not exist.** miata_board.cpp lines 161-165
  justify the switch polarity with "(VERIFICATION.md, rev 0.12)"; the terminal tables it rests on are not on record.
  Raised in 1 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): firmware/board/miata_board.cpp line 164; VERIFICATION.md has no rev 0.12
  section.
- **DOC-05 VERIFICATION's safety review (the section "Safety review: current, faults and fuses") is several revisions
  stale.** It gives the module fuse as 0.5 A (now 1.1 A), the heater fuse as 2 A (now 5 A), F4 as 0.5 A (now 1.1 A),
  relays through a ULN2003 (replaced since rev 0.8) and a heater at "about 4 A". The one safety table a reader trusts
  is wrong about every fuse. Raised in 3 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): the fuse table and the heater row of that section.
- **DOC-06 VERIFICATION's header still says daughterboard rev 0.10, and it has no record of the rev 0.11-0.14
  changes.** (F405 for F407, new CAN transceivers, castellated edges, D5 notch; thermal tables still name the F407,
  THM-10.) Results quoted there are read as covering the current boards. Raised in 3 of 3 reviews.
  **State: FAIL** (2026-12-21, 7673a5a): VERIFICATION.md line 6; no section records the rev 0.11-0.14 changes.
- **DOC-07 Stale part names in sources and docs:** "ULN2003" in design.py (OUT-31), "SN65HVD230" in miata_board.cpp
  line 41, "TCAN1042V-Q1" in the daughterboard README. Reviewers check against the wrong datasheet. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **DOC-08 BUILD.md's introduction says assembled units "arrive flashed and tested",** while no current revision has
  been built. Raised in 1 of 3 reviews.
  **State: OPEN**
- **DOC-09 Known stale items already in TODO:** ORDERING section 6 lists three fixed faults; shop pictures show older
  boards; costed BOMs are for rev 0.14; motherboard schematic dates. Raised in 3 of 3 reviews.
  **State: OPEN**
- **DOC-10 A design.py comment says the nitrous relay goes on "J5-18 on most years",** which is the main-relay output
  (MB-23). Raised in 1 of 3 reviews.
  **State: OPEN**
- **DOC-11 README says each board folder holds "the KiCad 7 project"** while KiCad 9 is used for the checks. Minor.
  Raised in 1 of 3 reviews.
  **State: OPEN**

## Sourcing and parts lists

- **SRC-01 The MAP sensor (MPX5700AP) is "not recommended for new designs".** In the repo: recorded, open. Raised in 3
  of 3 reviews.
  **State: OPEN**
- **SRC-02 Harness headers are obsolete or not available** (see MB-04). Raised in 2 of 3 reviews.
  **State: OPEN**
- **SRC-03 Clamp TVS 1.5SMC16A:** stock was read from a mirror site; substitutes are listed. In the repo: recorded,
  check on the day. Raised in 2 of 3 reviews.
  **State: OPEN**
- **SRC-04 Thin or single-source parts:** the microSD holder (about 110 in stock), TLS115B0EJ (two per board), the
  VND7NV04 drivers (stock dipped to 0), the 5 A heater fuse (obscure maker, its derating curve scaled from another
  type, not read), the module fuses, the buck inductor. Check stock and lifecycle at order. In the repo: partly
  recorded. Raised in 2 of 3 reviews.
  **State: OPEN**
- **SRC-05 Second sources are not validated:** F407 / F427 for the processor, VND14NV04 for the drivers (OUT-09),
  SMCJ14A / SMDJ14A for the clamp (simulated by breakdown window only). In the repo: partly recorded. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **SRC-06 AEM's 30-3427 harness is a single-supplier part the wideband depends on;** availability and price for kits
  unknown. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **SRC-07 Costed parts lists are for rev 0.14 and older motherboards.** In the repo: recorded in TODO, open. Raised
  in 2 of 3 reviews.
  **State: OPEN**
- **SRC-08 LCSC numbers were audited at rev 0.2 / 0.10;** no record of a re-check for the parts added since (CAN
  transceivers, F405, module fuses, JST header). In the repo: not found. Raised in 1 of 3 reviews.
  **State: OPEN**
- **SRC-09 Cheaper-diode option.** In the repo: recorded in the earlier review, open. Raised in 1 of 3 reviews.
  **State: OPEN**

## Installed system and procedures

- **SAFE-01 Safety-relevant single faults, collected:** one harness 5 V short stalls the engine (PWR-01); lambda
  protection cuts power at full load on a wrong reading (WB-25); alternator overcharge while finding the polarity
  (FW-16); an injector held open by a hung processor (MCU-01); a heater partial short of 3-10 A that no fuse clears
  (WB-04, WB-06). None has been examined as a safety item. Raised in 2 of 3 reviews.
  **State: OPEN**
- **SAFE-02 Fuel pump after a stall or crash.** Does the pump stop a second or two after the last trigger tooth in
  these presets? On 1989-93 the pump is not under ECU control at all, and with the airflow meter removed it relies on
  the JP6 jumper and a link in the meter plug (MB-21). In the repo: not examined; the JP6 path is "Unchecked" in
  INSTALL. Raised in 2 of 3 reviews.
  **State: OPEN**
- **SAFE-03 First start relies on the wideband; base timing must be checked with a timing light.** In the repo: an
  owner procedure. Raised in 1 of 3 reviews.
  **State: OPEN**
- **SAFE-04 No keep-alive memory:** idle learning and long-term trim are lost at key-off. In the repo: not examined.
  Raised in 1 of 3 reviews.
  **State: OPEN**
- **SAFE-05 The only car run has no recorded measurements** (supply current, temperatures, lambda against a
  reference). In the repo: recorded in TODO (write up the first install), open. Raised in 1 of 3 reviews.
  **State: OPEN**

## Boards ordered in November 2026 (module rev 0.9)

All of these are recorded in TODO.md and in ordered-boards/2026-11/BRING-UP.md.

- **NOV-01** R110 is 0.62 Ohm: lambda reads about 1.0 always. Raised in 1 of 3 reviews.
  **State: OPEN**
- **NOV-02** R21 / R22 not fitted: A/C and clutch read active. Raised in 1 of 3 reviews.
  **State: OPEN**
- **NOV-03** No 220 Ohm driver input resistors. Raised in 1 of 3 reviews.
  **State: OPEN**
- **NOV-04** Heater fuse of 3 A may trip hot. Raised in 1 of 3 reviews.
  **State: OPEN**
- **NOV-05** Via-in-pad fill unknown (about 470 vias). Raised in 1 of 3 reviews.
  **State: OPEN**
- **NOV-06** 1.1 mm harness header holes. Raised in 1 of 3 reviews.
  **State: OPEN**
- **NOV-07** D3 / D4 at 3.9 W each with 20 mH injectors on 1989-93. Raised in 1 of 3 reviews.
  **State: OPEN**

## Points from the repository's earlier records that the reviews did not raise

Found by reading VERIFICATION.md, TODO.md, CHANGES.md, the check tools, the stored DRC reports, the workflows, research/ and the November 2026 review against the current boards.

- **INV-01 The fault simulator's fuse table is out of date.** board_checks.py lines 1302-1304 still hold the module
  fuse as 0.5 / 1.0 A (fitted: 1.1 / 2.2 A), the heater fuse as 3 / 5 A (fitted: 5 / 10 A) and the add-on fuse as 0.5
  / 1.0 A (fitted: 1.1 / 2.2 A). Every fault row on a fused path was solved with the old hold and trip values; the
  effect on the totals is unknown. The heater fuse entry should have been changed with the 5 A fuse on 2026-12-15.
  Check: correct the table, re-run, compare. From the earlier records.
  **State: FAIL** (2026-12-21, 7673a5a): firmware/tools/board_checks.py lines 1302-1304 against scripts/design.py line
  221 and scripts/mb_common.py lines 43 and 104.
- **INV-02 The four motherboard READMEs are titled "rev 0.3" and name rev0.0 fab files.** Introduced by the rev 0.24
  commit of 2026-12-21 (the README generator was run without its revision set); before it they read correctly. The
  boards, schematics and fab files themselves carry the right revision. From the earlier records.
  **State: FAIL** (2026-12-21, 7673a5a): line 1 and the Files table of all four motherboards/*/README.md.
- **INV-03 The circuit simulation that CI runs is of the rev 0.5b / 0.6 circuit** (NCV8406A drivers, SMCJ40A, ULN2003,
  hard-coded). It is labelled informational but would fail the job, and with it a firmware release, if a row failed. A
  green CI says nothing about the current circuit. From the earlier records.
  **State: FAIL** (2026-12-21, 7673a5a): firmware/tools/circuit_sim.py names the NCV8406, SMCJ40A and ULN2003;
  .github/workflows/firmware.yaml line 177 runs it.
- **INV-04 A change to the board design starts no automatic check.** CI runs only for changes under firmware/. The
  fault simulator, DRC, the netlist checks and every board-file check except the LCSC one are in no workflow; whether
  the pin and LCSC checks ever ran in CI against the 2026-12-21 motherboards cannot be told (run by hand today, they
  pass). From the earlier records.
  **State: OPEN**
- **INV-05 The emulation bench would fail as written.** run_ecu.py lines 510-511 assert GM's air-temperature curve,
  and the firmware now sets Mazda's. The bench knows only board settings 0.10 and 0.9 (they differ only in where
  battery voltage is sensed). From the earlier records.
  **State: FAIL** (2026-12-21, 7673a5a): firmware/sim/run_ecu.py lines 510-511 against firmware/board/miata_board.cpp
  lines 85-86.
- **INV-06 The unit test written for the 2001-02 no-fuel fix has never been run.** The records say 18 tests; the file
  holds 19 (count not re-checked). From the earlier records.
  **State: OPEN**
- **INV-07 The +3V3 clamp's "70 mV margin" is not a margin.** With the simulated fault the rail peaks 70 mV under the
  processor's 4.0 V limit, but the result moves between 4.18 and 4.86 V with part tolerances (the November review's
  finding, still open). From the earlier records.
  **State: OPEN**
- **INV-08 Documents disagree about what has been tested**. The cases not already listed under DOC: firmware/README
  says released firmware is on the Releases page, README says none has been released; CHANGES says the module "cannot
  go on backwards", the daughterboard README says nobody has tried; three documents call the 1989-95 outline the stock
  case's, the board's README lists it as still to verify; the website says "this board has started and run a 1996-97
  car" of a revision never built; INSTALL says both "one car runs on this ECU" and "nobody has installed one yet";
  thermal figures differ between README and the daughterboard README (33-46 against 34-47 C, 78-88 against 79-89 C);
  R21 / R22 "fitted from rev 0.12" is a daughterboard revision, the motherboards say rev 0.15 / 0.11; the 1989-95
  README's pin table still names jumpers JP1-JP4; CHANGES line 195 says "two wires still need checking on a car"
  without naming them; ORDERING still lists items since fixed. From the earlier records.
  **State: OPEN**
- **INV-09 Stale tool leftovers:** track_current.py and the thermal model carry rev 0.10 / 0.13 inputs; six
  board-fixing scripts were last used on copper since replaced; the from-scratch release scripts omit the LCSC and
  silkscreen checks and still build "the rev 0.12 layout with pin headers"; the simulator still has cases for a
  connector and a jumper removed at rev 0.10. From the earlier records.
  **State: OPEN**
- **INV-10 Recorded minor items to keep in view:** the O2 heater on the VVT output (1996-97, 1999-2000) runs as
  continuous DC; inputs on the processor side float while it is in reset or the bootloader; the knock amplifier clips
  above about 284 mV (INP section). From the earlier records.
  **State: OPEN**
