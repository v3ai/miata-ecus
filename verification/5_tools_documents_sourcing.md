# Track 5: check tools, documents, sourcing and the built boards

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Verification tools and the strength of the evidence

- **TOOL-01 Everything said about the current revisions is desk work or simulation.** The one built pair is older
  (motherboard 0.7, module 0.9: sockets, other MCU and CAN parts, driver clamps, no castellation, R110 wrong). The
  list of what differs and is therefore untested has never been written down. In the repo: recorded in general terms.
  Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed. README.md line 147-148: "None of the revisions listed below has
  been built or tested yet". The list of what differs from the one built pair now exists, in summary form, in
  verification/README.md lines 211-213 (six-layer module with injector clamps, F405, CAN parts, castellated soldering,
  key notch, new J2 / J5, 5 A heater fuse, R37, fitted R21 / R22, three motherboard reroutes). Only a built pair
  settles it: build daughterboard rev 0.15 on each current motherboard and work through every line of that list and
  ordered-boards/2026-11/BRING-UP.md's checks; passes when each line has a recorded measurement on the current
  revisions.
- **TOOL-02 The release script does not stop on several checks it runs.** reexport.sh has `set -e` but no `pipefail`;
  the spacing check is piped through `head`, the ground-island and track-current checks through `tail`; courtyard
  overlaps and starved thermals are excluded; the fault simulator and the thermal model are not run at all. README
  ("Making a release") says it "stops on a failure". Evidence: reexport.sh lines 37, 51, 66, 86. Raised in 1 of 3
  reviews.
  **State: PASS** (2026-12-24, b2f3387): reexport.sh stops at the first failed check and shows its output; drc.py and
  jlc_spacing.py exit 1 on a fault. Good runs on scratch copies of the daughterboard and 1996-97; four broken boards
  stopped it with the fab files untouched. Courtyard overlaps stay allowed and are printed (101 on the daughterboard,
  3 on 2001-05: ASM-11). The fault simulator and thermal model are not part of the re-export; the Boards workflow runs
  the simulator.
  Before: FAIL (2026-12-21, 7ea0412): scripts/reexport.sh (unchanged since 7673a5a) has "set -e" (line 15) and no
  pipefail. Line 37 "drc.py $B $2 | tail -1", line 51 "jlc_spacing.py $B 2>/dev/null | head -1", line 66
  "track_current.py ... | grep -v leak > ...", line 86 "mb_gnd_islands.py $B | grep -v leak | tail -1": the tools'
  exit codes are lost (mb_gnd_islands.py line 118 and track_current.py line 322 do exit non-zero on a fault). Worse,
  jlc_spacing.py and drc.py contain no sys.exit at all, so a spacing violation could never stop it. Only silk_clean
  (line 54, PIPESTATUS) is gated. board_checks.py and board_thermal.py are not run. README.md "Making a release" step
  2: "It runs the board's checks first and stops on a failure".
  Checked twice more (2026-12-21); narrowed. Lost exit codes: mb_gnd_islands.py (piped through grep and tail) and
  track_current.py (piped into a file). jlc_spacing.py and drc.py never exit non-zero by themselves. The part-number
  check, via_hole_gap, the KiCad DRC count, jlc_fab_check, the netlist checks and silk_clean do stop the script.
- **TOOL-03 The fault simulator always reports 8 FAILs** (4 real wideband ones, 4 false "J2 off by 0.600 mm") and
  exits 1, so it cannot gate a release and a new FAIL is easy to miss. In the repo: the false misfit is in TODO;
  gating not examined. Raised in 3 of 3 reviews.
  **State: PASS** (2026-12-24, b2f3387): board_checks.py exits 0 with 1602 OK, 268 CHECK, 4 KNOWN, 0 FAIL. The mating
  check allows for LAND_OFF per row and lists every bad pad. The four LSU_RT / LSU_IP rows are KNOWN (accepted, D4)
  only if row, resistor and power within 5 % match. Broken scratch copies (swapped nets, a land 0.5 mm off, a row off,
  R110 at 61.9 ohm, a 22k input at 1k) exit 1.
  Before: FAIL (2026-12-21, 7ea0412): tools/summary.txt "board_checks exit 1 TOTAL: 1598 OK, 265 CHECK, 8 FAIL".
  board_checks.txt lines 124-127 are the four mating rows "J2.1 off by 0.000,0.600 mm ..." and lines 1890, 1891, 1905,
  1906 the four LSU_RT / LSU_IP shorts to 14.4 / 24 V (R108, R110 overloaded). The mating rows are false:
  check_mating() (board_checks.py lines 413-445) takes the offset from JD1.1 only, while scripts/castellate_mb.py line
  25 / 86 moves JD1's lands up and JD2's down by LAND_OFF = 0.3 mm on purpose. A query of all four boards here (KiCad
  7 pcbnew, J1/J2 pads against JD1/JD2) gives one offset per row, (14.50, 41.70) for J1 and (14.50, 42.30) for J2, and
  0 net mismatches on 80 pads per board. The FAIL row prints only bad[:6], so a real net mismatch on J2.7-J2.40 would
  sit unseen inside a row that is already FAIL; and with exit 1 every run, the exit code gates nothing.
- **TOOL-04 The fault simulator shorts one cavity at a time** (to ground, 14.4 V, 24 V, open): no pin-to-neighbour
  shorts in the harness header, J2 or J5, so WB-03-type faults never appear. In the repo: not examined. Raised in 1 of
  3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed. faults() in firmware/tools/board_checks.py (lines 2010-2090) takes
  one cavity at a time, "for case in ('GND', 'BAT14', 'BAT24', 'OPEN')" (line 2045), on the harness header and, once,
  on J2 and J5 (lines 2212-2213); no two cavities are ever shorted together. A neighbour at battery voltage is partly
  covered by each pin's own BAT14 case (J2 pin 1 "LSU_RT to 14.4V" is a FAIL, board_checks.txt line 1890),
  signal-to-signal and output-to-input neighbours are not. Missing: a neighbour table per connector from the
  footprints, and a pair-short run.
- **TOOL-05 Its totals did not move when J2 was remapped** (1598 / 265 / 8 before and after rev 0.24): it cannot see
  J2's physical pin order. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed. VERIFICATION.md line 1160 (rev 0.24 / 0.20 / 0.21) and lines 1189
  and 1219 (the revisions before) all record 1598 OK, 265 CHECK, 8 FAIL, and this run gives the same
  (tools/summary.txt). J2's faults are solved per net (board_checks.py line 2212, connector 'M.J2'), so a remap that
  keeps the nets changes no row; the physical pin order is not an input. Settles with TOOL-04.
- **TOOL-06 It never models owner-fitted options** (JP5, R20, R27, R28 / R30, D6 / R43, D3 / D4): those configurations
  are never fault- checked. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed. Not-fitted parts are cut out of the network (board_checks.py lines
  564-565, "not fitted"), and the only other configuration ever solved is JP1 on STOCK (lines 2028-2036), a jumper no
  current motherboard has (INV-09). JP5, JP6 on BOOST, R20, R27, R28 / R30, D6 / R43, R37 and D3 / D4 fitted are never
  solved. Missing: one fault run per option with that part marked fitted.
- **TOOL-07 J2 / J5 faults are simulated on the last year's board only,** though J5-9 and J5-18 mean different things
  per year; a copper mismatch falls back to the design netlist with only a CHECK. In the repo: stated in the tool;
  evidence thin. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed. board_checks.py lines 2208-2213: "the LSU sensor connector and AUX
  header are the same on every motherboard: once, on the last year's board" (2003-05). J5-9 is OUT_ALT and J5-18
  OUT_MAINRLY on every board (scripts/mb_common.py lines 109-112), and those nets also reach 1994-95 2R through R42,
  1999-2000 1O, 2001-05 3M and 2003-05 3H (board_checks.txt lines 201, 255, 327, 387), so a J5-9 or J5-18 fault is
  solved with the 2003-05 car loads only. The design-netlist fallback (line 13, CHECK row) did not trigger in this
  run. Missing: the J5 run per year.
- **TOOL-08 The simulator still models the NB alternator as a 4 Ohm field.** The firmware README says it is a 5 mA
  logic input. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-24, b2f3387): the 1999-2005 wire is now modelled as a regulator input, 1 k to 5 V (5 mA), an
  assumption written in the code and shown as one CHECK row per year; the wire without a pull-up is modelled too.
  Measure on a 1999-2005 car, key on, plug off: voltage and short-circuit current of 1O (1999-2000) / 3M (2001-05).
  Passes if it draws no more than 5 mA.
  Before: FAIL (2026-12-21, 7ea0412): the tool and the repository's own record disagree. board_checks.py line 1539
  "dc.r('CAR', net, 30 if year == '1994-95' else 4)" (described "NB field 4 ohm", line 61) against VERIFICATION.md
  line 1438 (M5, "Corrected 2026-11-12: 1O (NB1) / 3M (NB2) is a logic-level PWM input to the regulator ..., not the
  field") and firmware/README.md lines 260-261 ("about 5 mA"). The 4 ohm load is a 3.6 A pull-up to 14.4 V in every
  1999-2005 row, so the case the D6 / R43 option exists for (the wire floats unless the board pulls it up) is never
  modelled. What the regulator input really draws is not settled: research/pinouts_9605.md lines 147 and 243 give its
  electrical type as "unknown"; no workshop-manual figure was found.
- **TOOL-09 Simulation limits:** DC, single fault; no transients, thermal time constants, reverse battery or
  sensor-cell impedances; the car-side loads are typical guesses (relay 80 Ohm, lamp 50 Ohm, igniter 2 kOhm, oil
  control valve 8 Ohm, injector 13 Ohm), the key ones unmeasured. In the repo: stated in the tools. Raised in 3 of 3
  reviews.
  **State: CAR** (2026-12-21, 7ea0412): confirmed in the tool's own notes, board_checks.py lines 59-66: "Car side
  (typical, assumed): relay coils 80 ohm, CEL 50 ohm, ... injectors 13 ohm ... OCV 8 ohm; NB field 4 ohm; igniter
  input 2 k" and "Not modelled: transients ..., thermal time constants, reverse battery, LSU cell impedances". Measure
  on one car of each year range, ECU unplugged, key off, at the harness plug: resistance of the main, fan, A/C and
  pump relay coils, the CEL, idle valve, OCV / VVT valve and each injector wire; the igniter input's resistance to
  ground with the key on. Passes if board_checks.py re-run with the measured values gives no new CHECK or FAIL.
- **TOOL-10 The rusEFI presets are not in the checkout the simulator reads** (see FW-01). Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed. "git submodule status" shows "-1374bd07... firmware/ext/rusefi"
  (not checked out), and board_checks.txt line 114 lists "rusEFI presets called but not in this checkout: ...
  setMazdaMiata96, setMazdaMiataNA6, setMazdaMiataNA94". That the board code assigns every pin after the presets is
  FW-01 (track 3). The real presets do run in CI's unit tests (GitHub Actions run 49003016947, 2026-12-12, job
  simulate passed; firmware/ unchanged since), but the fault simulator itself never reads them.
- **TOOL-11 The checks encode the design's own assumptions.** Emulation and unit tests, the "expected cavity" table
  and the pin checker were written from the same notes by the same author; the schematic-against-board check compares
  two outputs of the same scripts; no person has reviewed the schematics. In the repo: recorded as a remark. Raised in
  2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed. README.md line 148: "no person has reviewed the schematics".
  check_sch_netlist.py and check_mb_netlist.py compare the netlist of sheets generated by gen_sch2.py / gen_sch_mb.py
  against the same design scripts (scripts/reexport.sh lines 60-63 and 78-81). Only a review by a second person
  against the datasheets settles it; none is on record.
- **TOOL-12 The parts check compares against a hand-curated list** (mpn.json): it cannot catch a wrong entry, a
  maker-specific pinout (PWR-15), a temperature grade or a voltage rating. In the repo: not examined as a limitation.
  Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): check_lcsc.py compares the boards against scripts/mpn.json only
  (tools/check_lcsc.txt: 409 parts, 0 mismatches). A live read of LCSC's product page for all 154 LCSC numbers in
  mpn.json, 2026-12-21: 146 give mpn.json's maker part number exactly, 2 differ only in naming (C49257 "2.54-1*3P",
  C5305 "2.54"), 6 have no LCSC page, of which only C132141 (L2) is on a current board (SRC-10). So no wrong entry
  today; pinout, temperature grade and voltage rating stay outside the check and are left to the datasheet items (for
  example PWR-15).
- **TOOL-13 The firmware emulation** models an F407 at instruction level with custom peripheral models (several
  emulator gaps patched); a pass shows the firmware runs against the models. Last full run 2026-11-14 (FW-02). In the
  repo: recorded. Raised in 3 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): not run in this run (tools/NOT_RUN.txt: Renode not installed). The last full
  run was 2026-11-14 (FW-02, FAIL in track 3) and as written it would now fail (INV-05). .github/workflows/sim.yaml is
  workflow_dispatch only (lines 6-8), and "gh run list --workflow sim.yaml" returns no run at all. Nothing in this run
  shows the current firmware running in emulation.
- **TOOL-14 Automation gaps:** the firmware-in-the-loop workflow runs only by hand; the module's build script was
  never run end to end. In the repo: recorded in TODO, open. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed. .github/workflows/sim.yaml line 6-8: "On demand only ...",
  workflow_dispatch; GitHub has no run of it ("gh run list --workflow sim.yaml": []). TODO.md line 204
  "daughter_make.sh end to end" and line 206 "Renode bench in CI" are both open. Missing: a decision and a first run.
- **TOOL-15 Thermal and track-current models are unverified against any measurement;** the thermal self-test rests on
  recalled figures. In the repo: recorded. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed. Thermal model not run on the boards here (tools/NOT_RUN.txt,
  rsvg-convert missing); its self-test gives 71 / 54 / 44 C/W for h = 6 / 10 / 15 W/m2K (tools/thermal_selftest.txt)
  against "about 40-50 C/W ..., as recalled ...; not re-read" (board_thermal.py line 24); track_current.py's load
  cases are rev 0.10's (its line 2). Measure: daughterboard on a 1989-95 motherboard in a closed stock case at 25 C
  room, 13.8 V, injector outputs into real injectors at 7000 rpm-equivalent pulses and 80 % duty, heater on, 30
  minutes; thermocouples on U1, Q1, D46, U2, L2 and on the VBAT_IN track. Passes if every rise is within 20 % of the
  model re-run for these revisions and every part stays inside its datasheet limit with the case at 85 C.
- **TOOL-16 Pin checkers:** MCU pin functions are checked, but not analog-mode limits or 5 V tolerance against
  injected clamp current; one checker still reads the F407 pin file. In the repo: not examined. Raised in 2 of 3
  reviews.
  **State: OPEN** (2026-12-21, 7ea0412): partly wrong as written. Analog mode is modelled: board_checks.py lines 29-35
  ("An FT pin used as an ADC input is treated as good to VDDA only") and 109 rows of board_checks.txt report "FT pin
  in analog mode". The F407 pin file is still read (check_pins.py line 30, board_checks.py lines 122-127), but
  check_mcu_pins.py lines 64-71 check that file against ST's STM32F405VGTx.xml and pass (tools/check_mcu_pins.txt).
  Open: the limits (FT abs max VDD + 4.0 V, IINJ -5 / +0 mA, total 25 mA) were typed in and "re-confirmed in the
  STM32F412 datasheet", another part; DS8626's own tables have not been read for this item (track 3).
- **TOOL-17 Thin evidence carried forward:** J2's pin order rests on one product photo (WB-02); battery-feed currents
  were not recomputed for rev 0.24 (MB-02); the close-running-track figure is a length count, not coupled noise
  (IGN-10). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): settles with its three parts, each now worked in its own track: WB-02 BENCH
  (track 2), MB-02 BENCH (track 4), IGN-10 CAR (track 1). The measurements are those written there; passes when all
  three pass.
- **TOOL-18 Unit tests compile the ignition-off cut out** (that bug was found late); other compiled-out paths are not
  listed. In the repo: recorded. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): recorded (VERIFICATION.md lines 158 and 187). Other compiled-out paths in the
  board's own code: firmware/board/miata_nb_tune.cpp has nine #if blocks on rusEFI table sizes (lines 28, 50, 84, 121,
  127, 131, 150, 156, 170) with no #error (only the last has an #else), so a size change would drop the NB tune
  silently; at rusEFI 1374bd07 the generated headers (e.g. rusefi_generated_hellen128.h lines 1384-2473) give VE / IGN
  16 x 16, VVT 8, VBAT curve 8 x 2, so all compile in. rusEFI's own EFI_UNIT_TEST branches were not listed.
- **TOOL-19 The wideband flasher was tested against a model of ST's bootloader protocol,** never on a real wideband
  MCU of this board. In the repo: recorded. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed: CI runs the flasher against the AN3155 model only (firmware.yaml
  lines 173-174; run 49003016947 lines "PASS no_bootloader_answer ... PASS write_nacked"). Measure on a built
  daughterboard rev 0.15 with a blank STM32F103: flash the wideband image through the F405 from the rusEFI console,
  power-cycle, then flash it a second time over an image already there. Passes if both report success, a read-back
  equals firmware/wideband/miata_wbo_f103.bin, and the wideband answers on CAN with its version.

- **TOOL-20 The board checks no longer run under KiCad 7, and the piece needed for KiCad 9 is not in the repository.**
  The comment at the top of scripts/reexport.sh says it works with KiCad 7. It does not: KiCad 7's kicad-cli has no
  "pcb drc" (README says so), and jlc_fab_check.py and silk_clean.py stop with errors under KiCad 7's pcbnew. Under
  KiCad 9 the scripts need a small pcbnew shim for two old call forms (PAD.GetEffectivePolygon and PCB_VIA.GetWidth
  without a layer); the scripts name it, README's example does not mention it, and it is not in the repository, so the
  checks cannot be repeated from the repository alone. Check: scripts/verify_tools.sh under each KiCad version. Found
  while writing verify_tools.sh.
  **State: PASS** (2026-12-24, b2f3387): the adapter is scripts/kicad9/pcbnew.py; verify_tools.sh, reexport.sh, the
  release scripts and the README's $K9 use it. verify_tools.sh ran from the repository alone with KiCad 9.0.9: 45
  checks, all exit 0. A re-export still needs KiCad 7's symbol library (KICAD_SYMBOLS, README).
  Before: FAIL (2026-12-21, 7ea0412): re-checked without running the tools: KiCad 7.0.11's "kicad-cli pcb --help"
  offers only {export} (no drc), and its pcbnew has no ERROR_INSIDE (python3 -c "import pcbnew;
  hasattr(pcbnew,'ERROR_INSIDE')" -> False), which jlc_fab_check.py line 31 uses; the silk_clean.py error is the
  7673a5a run's (no script changed since but verify_tools.sh). This run's tools/summary.txt (kicad-cli 9.0.9) ran all
  three only with the machine's own shim (tools/kicad9/shim/pcbnew.py, outside the repository). "git ls-files | grep
  -i shim" lists only firmware/tools/flash_sim/shim/pch.h (another thing). reexport.sh line 14 still reads "Works with
  KiCad 7"; README.md "You need" gives K9 as "PYTHONPATH=/path/to/kicad9/python" with no word of the shim.
- **TOOL-21 The firmware workflow has failed on every run since 2026-11-24.** Its "wideband" job rebuilds the wideband
  image and stops with "differs from the committed image with the same compiler: rebuild and commit it", so the
  committed firmware/wideband/miata_wbo_f103.bin (the image the main firmware flashes into the F103) is not the one
  its source and compiler give, and a red CI hides any new failure. Found by reading the workflow runs during this
  run.
  **State: PASS** (2026-12-24, 7cc835e): Firmware runs 51647483552 and 51647474056: build, wideband and simulate
  green, the first since 2026-11-20; the wideband job reports its image identical to the committed one. The cause was
  the build date in the image (2 bytes, month and day); build.sh fixes it to 2026-11-20.
  Before: FAIL (2026-12-21, 7ea0412): "gh run list --workflow firmware.yaml": the last eight runs, 3f1ff59
  (2026-11-20) success, then ad1a851, a062edd, 8f3cf6d, 0de562d, f597e61 and 718b06d (twice) failure; in each failed
  run the jobs are build = success, simulate = success, wideband = failure. Run 49003016947 (718b06d), job wideband,
  step "Build and check": "##[error]differs from the committed image with the same compiler: rebuild and commit it"
  (.github/workflows/firmware.yaml lines 130-134). firmware/ is unchanged from 718b06d to 7ea0412.
  Checked twice more (2026-12-21); the cause is corrected. The committed image dates from 2026-11-20 (commit 2c0addd,
  "from CI") and that day's runs passed; every run from 2026-11-24 on fails. By the second check's reading of the
  pinned wideband source (27e115b) the firmware compiles its build date into the image, and firmware/wideband/build.sh
  sets no fixed date, so a rebuild on another day cannot match byte for byte: the image is not shown to be stale. No
  rebuild was made in this run. The release job needs only the build and simulate jobs, so a fw-v tag would publish
  while this check is red.
- **TOOL-22 The placement check's result is not what README says, and its summary line hides it.** README.md
  ("Rebuilding") says placement_drift.py finds "0 on every board at the time of writing"; the tool never exits
  non-zero, and verify_tools.sh keeps only its last line (the last motherboard's). Found in this run's tool output.
  **State: PASS** (2026-12-24, b2f3387): placement_drift.py converted the angles of bottom-side parts wrongly; the
  placement script and the board were both right. All five boards now read 0 moved and 0 turned, turned and flipped
  parts are reported, and the summary names every board. The tool still exits 0 whatever it finds, by design.
  Before: FAIL (2026-12-21, 7ea0412): tools/placement_drift.txt: "daughter: 3 of 338 parts moved since the build
  script placed them (largest 0.0 mm)", the four motherboards 0; tools/summary.txt shows only "mb_nb2: 0 of 36 parts
  moved". scripts/placement_drift.py has no sys.exit. The three parts are not named in the output; with a largest move
  of 0.0 mm they are likely rotation or rounding only, which was not checked.
  Checked twice more (2026-12-21); narrowed. The three parts are J1, J2 and J102 on the daughterboard, each turned 180
  degrees in place (0.00 mm moved); the mating check finds no net mismatch, so the board is right and the placement
  script is behind. That the tool never exits non-zero is by design and documented.

## Documents and records that disagree with the design

- **DOC-01 README's table of boards gives the daughterboard as rev 0.14.** Everything else says 0.15, and a rev 0.14
  module does not fit the current motherboards. Raised in 3 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): README.md's table of boards reads 0.16 for the daughterboard;
  scripts/design.py REV is 0.16 and the released board carries the same.
  Before: FAIL (2026-12-21, 7ea0412): README.md line 156, row "Daughterboard (all years)", column Rev reads "0.14";
  scripts/design.py REV is 0.15 (tools/summary.txt "daughterboard rev 0.15") and README.md line 32 says "(rev 0.15)".
- **DOC-02 BUILD.md (lines 74-75) says the MAP sensor's barb points toward the middle of the board.** The board
  READMEs, INSTALL and the placement say straight at the bottom edge. A sensor fitted turned round cannot take its
  hose. Raised in 2 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): BUILD.md section 2 says the barb points "straight at the board's bottom
  edge", its tip at the edge. Measured in the four released board files: U2's barb lies at x 112.6-117.3 mm, centre
  114.9, and ends at the bottom edge on every one. additional-parts/shopping_list.html had the same mistake and is
  corrected too. Not tried with a real sensor.
  Before: FAIL (2026-12-21, 7ea0412): BUILD.md lines 74-75 "the single barb pointing toward the middle of the board";
  INSTALL.md line 209 "The sensor's barb points straight at the edge" and the 1989-95 README rev 0.20 entry "U2 is
  turned so its barb points straight at the edge".
- **DOC-03 firmware/README.md "First start" step 5 says the switch inputs have no pull-up and R20-R22 are not
  fitted.** R21 / R22 are fitted on every current board and the firmware reads A/C and clutch active low. An installer
  may remove them or misjudge the inputs. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): firmware/README.md, First start step 5: R21 (A/C) and R22 (clutch) pull up to
  12 V, are fitted, and the firmware reads both active low; only R20 (vehicle speed) is not fitted. Checked against
  scripts/mb_common.py and the four JLC BOMs (R21, R22 in, R20 not). VERIFICATION.md's M4 row says since when.
  Before: FAIL (2026-12-21, 7ea0412): firmware/README.md lines 252-254 "with no pull-up ... (R20-R22, 4.7k 0603, not
  fitted by default)" against line 145 "active low against the motherboard's 12 V pull-ups R21 / R22" and
  scripts/mb_common.py line 128 (R21 / R22 fitted). VERIFICATION.md line 222 (M4) carries the same stale text.
- **DOC-04 A firmware comment cites a VERIFICATION section that does not exist.** miata_board.cpp lines 161-165
  justify the switch polarity with "(VERIFICATION.md, rev 0.12)"; the terminal tables it rests on are not on record.
  Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): miata_board.cpp cites "VERIFICATION.md, Daughterboard rev 0.11, 0.12 and
  0.14", a section that exists now and names the cavities the terminal tables covered. The tables themselves are not
  in the repository, and 1996-97 1L and 1999-2000 1P have none: the section says so, and the polarity stays to be
  checked on a car.
  Before: FAIL (2026-12-21, 7ea0412): firmware/board/miata_board.cpp line 164 "(VERIFICATION.md, rev 0.12)";
  VERIFICATION.md's "##"/"###" headings have no rev 0.12 section, "terminal table" occurs nowhere in it, and its one
  line on the A/C and clutch inputs (line 222, M4) says the pull-ups are "not fitted by default".
- **DOC-05 VERIFICATION's safety review (the section "Safety review: current, faults and fuses") is several revisions
  stale.** It gives the module fuse as 0.5 A (now 1.1 A), the heater fuse as 2 A (now 5 A), F4 as 0.5 A (now 1.1 A),
  relays through a ULN2003 (replaced since rev 0.8) and a heater at "about 4 A". The one safety table a reader trusts
  is wrong about every fuse. Raised in 3 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): VERIFICATION.md's safety section now gives the fuses as fitted (daughterboard
  F1 1.1 / 2.2 A; motherboards F1 5 / 10 A, F2 and F3 2 A hold, F4 1.1 / 2.2 A), relays through ZXMS6004FF, and AEM's
  3 A for the heater's warm-up; read against scripts/design.py, scripts/mb_common.py and the BOMs.
  Before: FAIL (2026-12-21, 7ea0412): VERIFICATION.md lines 1461-1468: "F1, 0.5 A PTC (new) | daughterboard", "F1, 2 A
  PTC | every motherboard | LSU heater", "F4, 0.5 A PTC (new)"; line 1477 heater "up to about 4 A briefly"; line 1480
  "Relays | ... through the ULN2003"; line 1496 "F1 trips at 1 A". Fitted: daughterboard F1 BSMD1812-110-33V 1.1 A /
  2.2 A (scripts/design.py line 221), motherboard F1 LUTE 2920L500/30GR 5 A / 10 A (mb_common.py line 43), F4
  BSMD1812-110-33V (mb_common.py line 104).
  Checked twice more (2026-12-21); one correction: nothing in the repository shows the heater's "4 A" cold peak to be
  wrong (see WB-07; AEM gives 3 A as typical). The fuse values and the ULN2003 text are wrong as stated.
- **DOC-06 VERIFICATION's header still says daughterboard rev 0.10, and it has no record of the rev 0.11-0.14
  changes.** (F405 for F407, new CAN transceivers, castellated edges, D5 notch; thermal tables still name the F407,
  THM-10.) Results quoted there are read as covering the current boards. Raised in 3 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): VERIFICATION.md's header names daughterboard rev 0.16 and motherboards rev
  0.27 / 0.22 / 0.24 / 0.23 and says each section holds for the revision it names; a section covers rev 0.11, 0.12 and
  0.14. Their checks (vias at pads, ST pin data for the F405, silkscreen) were run on the released rev 0.16 board.
  Before: FAIL (2026-12-21, 7ea0412): VERIFICATION.md line 6 "**Boards:** daughterboard rev 0.10; motherboards 1989-95
  rev 0.13 ...". No heading covers daughterboard rev 0.11-0.14; "F405" occurs nowhere in the file; rev 0.11 and 0.13
  appear only as thermal-model figures (lines 807, 818, 839).
  Checked twice more (2026-12-21); narrowed: the castellated module (rev 0.13) and rev 0.15 have their own sections;
  what is missing is the header and a record of rev 0.11, 0.12 and 0.14 (the F405, the TJA1042 transceiver).
- **DOC-07 Stale part names in sources and docs:** "ULN2003" in design.py (OUT-31), "SN65HVD230" in miata_board.cpp
  line 41, "TCAN1042V-Q1" in the daughterboard README. Reviewers check against the wrong datasheet. Raised in 2 of 3
  reviews.
  **State: PASS** (2026-12-24, 7e181b4): miata_board.cpp and boards/daughter/README.md's summary table name the
  TJA1042T/3, scripts/design.py the level shifter U12 on PC13 / PC14. ULN2003, SN65HVD230 and TCAN1042 are left only
  where a revision's history is told.
  Before: FAIL (2026-12-21, 7ea0412): firmware/board/miata_board.cpp line 41 "CAN2 peripheral on PB12/PB13
  (SN65HVD230)"; boards/daughter/README.md line 404 (the current summary table) "Comms | TCAN1042V-Q1 CAN";
  scripts/design.py lines 141-142 "(ULN2003 sits up-left)", "the two ULN2003 inputs" (OUT-31). Fitted: U10 / U106
  TJA1042T/3/1J, C132227 (design.py line 466); the relay outputs are ZXMS6004FF.
- **DOC-08 BUILD.md's introduction says assembled units "arrive flashed and tested",** while no current revision has
  been built. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): not misleading in context. BUILD.md line 4 "it arrives flashed and tested" is
  followed at lines 6-10 by "Nobody has soldered down the castellated module these steps describe"; INSTALL.md line 21
  qualifies the same sentence "(nobody has built or tested one yet ...)", and website/shop/README.md line 21 names the
  test list for a board before it is shipped ("Before you ship a board"). The sentence describes what is done before
  shipping, not a result.
- **DOC-09 Known stale items already in TODO:** ORDERING section 6 lists three fixed faults; shop pictures show older
  boards; costed BOMs are for rev 0.14; motherboard schematic dates. Raised in 3 of 3 reviews.
  **State: FAIL** (2026-12-24, 7e181b4): narrowed. ORDERING.md section 6 no longer lists the three fixed faults (D6 /
  R43 and R37 are on the boards, 1B's track is 1.2 mm in the board files). Still true, on purpose: the shop pictures
  show older boards (to be redrawn when the current ones go on sale) and the costed BOMs are for rev 0.14 (SRC-07).
  Before: FAIL (2026-12-21, 7ea0412): ORDERING.md section 6 (lines 133-145) still lists "No pull-up footprint on the
  alternator control wire (1999-2000 1O, 2001-05 3M)" (D6 / R43 since 1999-2000 / 2001-05 rev 0.17,
  scripts/mb_later.py alt_pullup_parts), "No tach pull-up footprint on 1996-2005" (R37, mb_later.py line 23) and 1B's
  "46 mm of 0.6 mm track" (TODO.md line 195: 1.2 mm now). bom/README.md lines 11-13: "Daughterboard rev 0.14 (one
  revision back)", "Not priced yet for the current boards". Schematic dates are right: every motherboard sheet has
  (date "2026-12-21") and its revision. Shop pictures not checked.
- **DOC-10 A design.py comment says the nitrous relay goes on "J5-18 on most years",** which is the main-relay output
  (MB-23). Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): scripts/mb_common.py reads "17/18 ground, 19/20 CAN. The nitrous relay coil
  goes on any free driver", which agrees with AUX in the same file and with J5 in the four board files.
  Before: FAIL (2026-12-21, 7ea0412): the comment is in scripts/mb_common.py line 93, not design.py: "17/18 ground,
  19/20 CAN. The nitrous relay coil goes on any free driver (now J5-18 on most years)". AUX in the same file (lines
  109-112): 17 VR1_P, 18 OUT_MAINRLY, 19 OUT_BOOST, 20 OUT_IGN3; ground is 2, 3, 12 and CAN 1 / 11. The whole comment
  is from before the rev 0.21 renumbering.
- **DOC-11 README says each board folder holds "the KiCad 7 project"** while KiCad 9 is used for the checks. Minor.
  Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): true as written. Every board file starts "(kicad_pcb (version 20221018)
  (generator pcbnew)", KiCad 7's format, and README.md lines 285-290 say the files are kept in KiCad 7's format and
  KiCad 9 is used for the DRC and change orders. (The missing shim is TOOL-20.)
- **DOC-12 The records of the unit tests are out of date.** VERIFICATION.md gives 18 tests passed (lines 431 and 720);
  the file holds 19; TODO.md "Next" still asks for the run of the 2001-02 test, which CI ran on 2026-12-12. Found
  while settling INV-06.
  **State: PASS** (2026-12-24, 7e181b4): VERIFICATION.md's method table gives 19 tests, all passed in CI on 2026-12-12
  (run 49003016947), and says that the 18 in later sections are of earlier runs; TODO.md has the run under Done.
  Before: FAIL (2026-12-21, 7ea0412): VERIFICATION.md line 431 "18/18" and line 720 "18 passed"; TODO.md lines 17-19
  "Run the firmware unit tests with the 2001-02 change ... a local build ... was cut off". GitHub Actions run
  49003016947 (718b06d), job simulate: "19 tests from 3 test suites ran", "[ PASSED ] 19 tests"; firmware/ unchanged
  since (INV-06).

## Sourcing and parts lists

- **SRC-01 The MAP sensor (MPX5700AP) is "not recommended for new designs".** In the repo: recorded, open. Raised in 3
  of 3 reviews.
  **State: FAIL** (2026-12-21, 7ea0412): ST, which now sells NXP's former sensor line, marks it NRND: its online store
  page estore.st.com/en/mpx5700ap-cpn.html, read 2026-12-21 (page updated 2026-12-19), shows the badge "NRND" ("Not
  Recommended for New Design"), "In stock", USD 33.90. LCSC C90152 (MPX5700AP, NXP) shows 423 in stock. Every
  motherboard still has only the MPX5700AP footprint (U2, scripts/mb_common.py); TODO.md line 179 "add a connector for
  an external sensor on the next motherboard revision" is still open.
- **SRC-02 Harness headers are obsolete or not available** (see MB-04). Raised in 2 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): the 1996-97 rev 0.22 and 1999-2000 rev 0.24 self-order lists, the combined
  order list and the parts page give LCSC C5166246 for the TE 178780-1 (D16). The 2001-05 header still has no LCSC
  number: from distributors. Stock is small and has to be looked up again on the day.
  Before: FAIL (2026-12-21, 7ea0412): see MB-04 (track 4: TE's pages show the three headers "not currently
  available"). LCSC read 2026-12-21: C592838 (TE 174917-6, the 1989-95 header) 32 in stock, C5166246 (TE 178780-1,
  1996-97 and 1999-2000) 18 in stock; 353830-5 (2001-05) has no LCSC number in its self-order BOM. One board each
  needs one header: 32 and 18 are the whole supply at LCSC, and the self-order BOMs list Digi-Key search links only.
  Checked twice more (2026-12-21); narrowed. TE's status for all three is "Active", not obsolete, and distributors
  hold stock (MB-04). What stands: LCSC's stock is small (32 and 18 pieces by the track's reading; the 2001-05 header
  has no LCSC number), and the 1996-97 and 1999-2000 self-order lists do not give LCSC C5166246. The 1989-95 lists do
  give C592838.
- **SRC-03 Clamp TVS 1.5SMC16A:** stock was read from a mirror site; substitutes are listed. In the repo: recorded,
  check on the day. Raised in 2 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): read directly from LCSC, not a mirror: C1973780 "1.5SMC16A | TVS Diodes |
  Littelfuse", 1690 in stock, minimum order 5; four per daughterboard (D46-D49, scripts/design.py lines 374-377).
  Re-read on the order day.
- **SRC-04 Thin or single-source parts:** the microSD holder (about 110 in stock), TLS115B0EJ (two per board), the
  VND7NV04 drivers (stock dipped to 0), the 5 A heater fuse (obscure maker, its derating curve scaled from another
  type, not read), the module fuses, the buck inductor. Check stock and lifecycle at order. In the repo: partly
  recorded. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): stock read at LCSC 2026-12-21: microSD holder C164170 (Molex 472192001) 5457;
  TLS115B0EJ C3743696 329 (2 per board: about 160 boards); VND7NV04TR-E C155605 1536 (8 per board: 192 boards); heater
  fuse 2920L500/30GR C19078763 (LUTE) 74725; module fuse BSMD1812-110-33V C883150 29230; buck inductor L2 C132141:
  LCSC page "Page Not Found" (SRC-10). Lifecycle not shown on LCSC's pages. The 5 A fuse's derating curve was not read
  here (WB-04 / NOV-04 areas). Missing: the maker's lifecycle for TLS115B0EJ and VND7NV04, and the LUTE derating
  curve.
- **SRC-05 Second sources are not validated:** F407 / F427 for the processor, VND14NV04 for the drivers (OUT-09),
  SMCJ14A / SMDJ14A for the clamp (simulated by breakdown window only). In the repo: partly recorded. Raised in 2 of 3
  reviews.
  **State: OPEN** (2026-12-21, 7ea0412): F407 / F427 pin maps are checked against ST's XML
  (firmware/tools/check_mcu_pins.py lines 33-35; tools/check_mcu_pins.txt "every pad matches"), but no firmware build,
  clock or electrical check for them exists. VND14NV04 is OUT-09 (track 1, BENCH). SMCJ14A / SMDJ14A not examined
  here. None has been fitted to a board.
- **SRC-06 AEM's 30-3427 harness is a single-supplier part the wideband depends on;** availability and price for kits
  unknown. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): single maker confirmed: J2 is AEM's 30-3427 plug only (scripts/mb_common.py
  line 55, value "AEM 30-3427", no LCSC number). A web search on 2026-12-21 showed several US / UK / Canadian
  resellers listing it at about USD 25-36, some in stock, some not (AEM's own page refused a direct read, HTTP 403).
  Quantities for kits were not asked. Missing: a quote for 10-50 pieces.
- **SRC-07 Costed parts lists are for rev 0.14 and older motherboards.** In the repo: recorded in TODO, open. Raised
  in 2 of 3 reviews.
  **State: FAIL** (2026-12-24, 7e181b4): narrowed. README.md no longer names costed files that do not exist. The
  prices themselves are still for daughterboard rev 0.14 and older motherboards; bom/README.md and ORDERING.md section
  7 say so.
  Before: FAIL (2026-12-21, 7ea0412): bom/README.md lines 11-13 "Daughterboard rev 0.14 (one revision back)" and "Not
  priced yet for the current boards"; its table rows are 1989-95 rev 0.20, 1996-97 rev 0.16, 1999-2000 / 2001-05 rev
  0.17. README.md ("Making a release", last paragraph) names "The costed BOMs (*_costed_bom.csv)", and no fab/ folder
  of a current board holds one (ls boards/daughter/fab boards/mother/*/fab).
- **SRC-08 LCSC numbers were audited at rev 0.2 / 0.10;** no record of a re-check for the parts added since (CAN
  transceivers, F405, module fuses, JST header). In the repo: not found. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): re-checked live: every LCSC number in scripts/mpn.json (154) read from LCSC's
  product page on 2026-12-21; the parts added since rev 0.10 match their maker part numbers (C132227 TJA1042T/3/1J,
  C56621 STM32F405VGT6, C883150 BSMD1812-110-33V, C19078763 2920L500/30GR), as do 142 others; check_lcsc.py ties every
  LCSC number on the five boards to mpn.json (409 parts, 0 mismatches, tools/check_lcsc.txt). Exceptions: C132141 (L2)
  has no LCSC page (SRC-10); C49257 / C5305 differ only in naming; five numbers without a page are on no current
  board. The JST J2 header has no LCSC number at all.
- **SRC-09 Cheaper-diode option.** In the repo: recorded in the earlier review, open. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): an option, not a fault: review/2026-11/NEXT-BATCH.md line 69 "BAT54WS clone
  (C7502694), MDD SMCJ30A and SMAJ33A ... Hot leakage and D6 forward surge are unproven. | After bench check".
  Measure: reverse leakage of the clone BAT54WS at 85 C and 5 V, and an MDD SMCJ30A's forward surge with 50 A for 8.3
  ms; passes if both are inside the original parts' datasheet limits.
- **SRC-10 The buck inductor's LCSC number has no LCSC page.** L2 (Sunlord MWSA0603S-100MT, C132141, scripts/design.py
  line 243, in the daughterboard's JLC BOM) returns "Page Not Found" at LCSC, so it cannot be self-ordered there and
  its stock cannot be read from LCSC. Found by the live LCSC check of this run.
  **State: OPEN** (2026-12-21, 7ea0412): lcsc.com/product-detail/C132141.html: title "Page Not Found | LCSC" (also
  under the long URL with the part name). jlcpcb.com/partdetail/C132141 still lists "MWSA0603S-100MT | Sunlord" as an
  extended part with price breaks; its stock figure could not be read unambiguously from the page. Missing: JLCPCB's
  stock for C132141 on the order day, or a second inductor with the same rating checked against the LMR14020's current
  limit.

## Installed system and procedures

- **SAFE-01 Safety-relevant single faults, collected:** one harness 5 V short stalls the engine (PWR-01); lambda
  protection cuts power at full load on a wrong reading (WB-25); alternator overcharge while finding the polarity
  (FW-16); an injector held open by a hung processor (MCU-01); a heater partial short of 3-10 A that no fuse clears
  (WB-04, WB-06). None has been examined as a safety item. Raised in 2 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): VERIFICATION.md's fault table has a row for each: the sensor 5 V short
  (changed in rev 0.16), the 3 to 10 A heater fault (not covered, accepted as D3), a burnt sensor resistor (D4),
  lambda protection on a wrong reading, the alternator's polarity, and a hung processor apart from a reset. This
  settles the record only: the faults stay open under their own points (WB-04, WB-06, WB-25, FW-16, MCU-01).
  Before: FAIL (2026-12-21, 7ea0412): (since 2026-12-22, daughterboard rev 0.16, the first of these faults is changed
  and its row in the table corrected, PWR-01; the rest stands.) The one safety table is wrong on the first of these
  faults: VERIFICATION.md line 1487 rates "Sensor 5 V shorted to ground | TLS115 is current-limited | OK", while
  PWR-01 (track 1, FAIL) shows the crank and cam pull-ups hang on the same V5_EXT, so the short stalls the engine. The
  others, as found by their tracks in this run: WB-25 CAR, FW-16 CAR, MCU-01 BENCH, WB-04 FAIL (3-10 A heater fault no
  fuse clears), WB-06 BENCH. The safety review (VERIFICATION.md lines 1460-1536) has no row for lambda protection
  cutting power, the alternator's polarity, a hung processor holding an injector on (it covers reset and fatal error
  only) or a heater fault between 3 and 10 A.
  Checked twice more (2026-12-21); two corrections. A hung processor is in the table (in the reset row, rated OK), so
  it is accepted there, not left out. The table's own fuse list is stale as well (DOC-05).
- **SAFE-02 Fuel pump after a stall or crash.** Does the pump stop a second or two after the last trigger tooth in
  these presets? On 1989-93 the pump is not under ECU control at all, and with the airflow meter removed it relies on
  the JP6 jumper and a link in the meter plug (MB-21). In the repo: not examined; the JP6 path is "Unchecked" in
  INSTALL. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): desk part settled for the ECU-switched pump: rusEFI 1374bd07 fuel_pump.cpp
  line 136 "isFuelPumpOn = (isPrime || engineTurnedRecently) && !hasFirmwareError()", and trigger_central.h lines
  144-153 give engineMovedRecently() a gap clamped between 0.1 s and 60 / RPM_LOW_THRESHOLD (25) = 2.4 s after the
  last trigger event. 1989-93 runs the pump through the airflow meter contact (JP6 on AFM) or, meter removed, JP6 on
  BOOST and the meter-plug link (MB-21, CAR). Measure on each year: engine at idle, stall it with the clutch; time
  from the last crank pulse to the pump relay dropping (scope on the pump output). Passes at 2.5 s or less, and on
  1989-93 with JP6 on BOOST the same.
- **SAFE-03 First start relies on the wideband; base timing must be checked with a timing light.** In the repo: an
  owner procedure. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the procedure is written: firmware/README.md line 138 "check base timing with
  a timing light before the first drive" and step at line 280, INSTALL.md line 410, quickstart/*.md step 5. Measure at
  the first start of each year: timing locked at 10 deg, timing light on cylinder 1; passes within 1 deg after the
  "Trigger Angle Advance" correction, and with lambda read from a second, independent wideband within 0.03 of the
  ECU's reading at idle and 3000 rpm.
- **SAFE-04 No keep-alive memory:** idle learning and long-term trim are lost at key-off. In the repo: not examined.
  Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): partly answered. firmware/README.md lines 119-121: long-term fuel trim
  "learns but does not apply" and is saved to the microSD card (ltft.bin), not lost if a card is fitted. Idle
  learning: not examined (whether rusEFI 1374bd07 keeps any idle learning across key-off was not read).
- **SAFE-05 The only car run has no recorded measurements** (supply current, temperatures, lambda against a
  reference). In the repo: recorded in TODO (write up the first install), open. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): confirmed: ordered-boards/2026-11/BRING-UP.md has a rework list and no
  results; verification/README.md lines 206-207 "Nothing was written down from it". Measure on the running 1996-97 rev
  0.7 / rev 0.9 car and record in BRING-UP.md: supply current at idle and at 3000 rpm, case temperature after 30
  minutes' driving, lambda against a reference meter. Passes when written down.

## Boards ordered in November 2026 (module rev 0.9)

All of these are recorded in TODO.md and in ordered-boards/2026-11/BRING-UP.md.

- **NOV-01** R110 is 0.62 Ohm: lambda reads about 1.0 always. Raised in 1 of 3 reviews.
  **State: FAIL** (2026-12-21, 7ea0412): the ordered module's BOM
  ordered-boards/2026-11/daughterboard/fab/miata-ecu-daughterboard-rev0.9_jlcpcb_bom.csv line 76
  "62,R110,R_1206_3216Metric,C25341"; LCSC C25341 is UNI-ROYAL 1206W4F620LT5E, "620mOhm +-1% 250mW 1206" (LCSC page
  read 2026-12-21). The rework part named in BRING-UP.md item 1, C17971, is 1206W4F620JT5E "62Ohm +-1%". Still to be
  reworked on every ordered module.
- **NOV-02** R21 / R22 not fitted: A/C and clutch read active. Raised in 1 of 3 reviews.
  **State: FAIL** (2026-12-21, 7ea0412): every ordered motherboard's parts list has R21 / R22 "hand-fit / not fitted"
  ("NOT FITTED: 12 V pull-up for the A/C switch input") and no row in any *_jlcpcb_bom.csv; the current firmware reads
  both inputs active low (firmware/README.md line 145). BRING-UP.md item 6 is the rework.
- **NOV-03** No 220 Ohm driver input resistors. Raised in 1 of 3 reviews.
  **State: FAIL** (2026-12-21, 7ea0412): the ordered rev 0.9 module has VND7NV04TR-E Q1-Q8 (its BOM line 46) and no
  220 Ohm part (the only "220" in that BOM is "220p" C21); scripts/design.py lines 358-360: "Up to rev 0.9 there was
  none". ST VND7NV04 Doc ID 7383 Rev 4 Table 2 (page 7) gives RIN MIN 150 Ohm (as read by track 1, OUT-13); the
  shifter alone is about 20 Ohm. Rework: TODO.md line 107.
- **NOV-04** Heater fuse of 3 A may trip hot. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the ordered motherboards carry F1 "3A hold" C22446884 (LCSC: LUTE
  2920L300/30GR); BRING-UP.md line 88 cites 1.99 A held at 60 C and 1.34 A at 85 C. Measure: board in its case at 60 C
  and at 85 C, sensor cold, ten heater warm-ups in a row with the wideband firmware's ramp; passes if F1 never trips
  (heater current trace on a clamp meter shows no drop-out).
- **NOV-05** Via-in-pad fill unknown (about 470 vias). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): not in the repository: the JLCPCB order record that says whether the vias
  were "epoxy filled and capped" (BRING-UP.md item 2). Look up the order record; if not filled, inspect Q1-Q8 tab
  joints and U1's pins under 10x magnification (or X-ray); passes if every tab joint wets at least 75 % of the tab and
  no via shows solder drawn into it.
- **NOV-06** 1.1 mm harness header holes. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed on the ordered boards with a query of the board files: J1 drills
  are 1.1 mm on 1996-97 (76 holes, ecu_mb:TE_178780-1_76P) and 1999-2000 (64 holes, TE_176122-6_64P), 1.09982 mm on
  1989-93 (48 holes); the current 1996-97 / 2001-05 boards have 1.3 mm. TE's drawing was not read here (see MB-03).
  Measure: test-fit the header in each ordered board before soldering; passes if every pin enters without force and
  the housing sits flat on the board.
- **NOV-07** D3 / D4 at 3.9 W each with 20 mH injectors on 1989-93. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the 3.9 W figure is the earlier simulation's (sim_inj_clamp.py, not run
  here: no ngspice), and the injector inductance is unknown (OUT-01, BENCH). Measure: on a 1989-93 ordered board with
  D3 / D4 fitted and two stock injectors per wire, drive at 7000 rpm-equivalent batch pulses, 80 % duty, 14 V, 30
  minutes; thermocouple on each D3 / D4 tab. Passes if the case stays under the limit read from the clamp's datasheet
  derating curve at 85 C ambient.

## Points from the repository's earlier records that the reviews did not raise

Found by reading VERIFICATION.md, TODO.md, CHANGES.md, the check tools, the stored DRC reports, the workflows, research/ and the November 2026 review against the current boards.

- **INV-01 The fault simulator's fuse table is out of date.** board_checks.py lines 1302-1304 still hold the module
  fuse as 0.5 / 1.0 A (fitted: 1.1 / 2.2 A), the heater fuse as 3 / 5 A (fitted: 5 / 10 A) and the add-on fuse as 0.5
  / 1.0 A (fitted: 1.1 / 2.2 A). Every fault row on a fused path was solved with the old hold and trip values; the
  effect on the totals is unknown. The heater fuse entry should have been changed with the 5 A fuse on 2026-12-15.
  Check: correct the table, re-run, compare. From the earlier records.
  **State: PASS** (2026-12-24, b2f3387): the fuse table in board_checks.py is keyed by LCSC number: F1 / M.F4 C883150
  1.1 / 2.2 A, the heater fuse 5 / 10 A, F2 / F3 2.0 / 4.0 A, with the makers' resistances. A fitted fuse that is
  missing from the table stops the run. Run again: no verdict changed, 17 rows read up to 0.1 V higher on +12V.
  Before: FAIL (2026-12-21, 7ea0412): firmware/tools/board_checks.py line 1302 "'F1': (0.5, 0.5, 1.0)", line 1303
  "'M.F1': (0.04, 3.0, 5.0)", line 1304 "'M.F4': (0.5, 0.5, 1.0)" (ohm, hold, trip) against scripts/design.py line 221
  (F1 "PTC 1.1 A hold / 2.2 A trip"), scripts/mb_common.py line 43 (F1 "5 A hold, 10 A trip") and line 104 (F4 "1.1 A
  hold, 2.2 A trip"). All three hold / trip pairs differ from the fitted parts; the resistances were not checked.
- **INV-02 The four motherboard READMEs are titled "rev 0.3" and name rev0.0 fab files.** Introduced by the rev 0.24
  commit of 2026-12-21 (the README generator was run without its revision set); before it they read correctly. The
  boards, schematics and fab files themselves carry the right revision. From the earlier records.
  **State: PASS** (2026-12-24, 7e181b4): the four READMEs are titled rev 0.27 / 0.22 / 0.24 / 0.23 and every fab file
  they name exists. scripts/mb_readme.py now stops when no revision is given.
  Before: FAIL (2026-12-21, 7ea0412): line 1 of all four boards/mother/*/README.md ends ", rev 0.3", and each Files
  table and hand-fitted list names "...-rev0.0_..." files (1989-95 lines 44-47 and 185) while fab/ holds rev0.24 /
  rev0.20 / rev0.21 / rev0.21 files. Cause: scripts/mb_readme.py line 44 defaults MBREV to "0.3", line 56 to "0.0".
- **INV-03 The circuit simulation that CI runs is of the rev 0.5b / 0.6 circuit** (NCV8406A drivers, SMCJ40A, ULN2003,
  hard-coded). It is labelled informational but would fail the job, and with it a firmware release, if a row failed. A
  green CI says nothing about the current circuit. From the earlier records.
  **State: PASS** (2026-12-24, b2f3387): circuit_sim.py is labelled as the old rev 0.5b / 0.6 circuit in the script
  and in the workflow, and can no longer fail the job or hold up a release. CI still simulates nothing of the current
  circuit: circuit_sim_full.py is run by hand (this day: 93 OK, 12 CHECK, 1 REF, 0 FAIL; one CHECK more than the last
  record, not looked into).
  Before: FAIL (2026-12-21, 7ea0412): firmware/tools/circuit_sim.py models the NCV8406A (line 226 "turn-off energy
  into the NCV8406A's active clamp"), SMCJ40A (line 270) and the ULN2003 COM (line 335), and ends "if any(r[3] ==
  'FAIL' ...): sys.exit(1)". .github/workflows/firmware.yaml line 176-177 "Circuit simulations (informational)" runs
  it with no continue-on-error, and the release job has "needs: [build, simulate]" (line 85).
- **INV-04 A change to the board design starts no automatic check.** CI runs only for changes under firmware/. The
  fault simulator, DRC, the netlist checks and every board-file check except the LCSC one are in no workflow; whether
  the pin and LCSC checks ever ran in CI against the 2026-12-21 motherboards cannot be told (run by hand today, they
  pass). From the earlier records.
  **State: PASS** (2026-12-24, 7cc835e): .github/workflows/boards.yaml runs verify_tools.sh when a board, its scripts
  or the tools change, and fails on any check that fails or does not run. Boards runs 51647483494 and 51647474330:
  green, about 4 minutes.
  Before: FAIL (2026-12-21, 7ea0412): .github/workflows/firmware.yaml lines 9-17 run only on firmware/**, the
  workflow file and .gitmodules; pages.yaml on website/ and viewer/; sim.yaml by hand. The last Firmware run is
  718b06d (2026-12-12, gh run list), before the rev 0.24 / 0.20 / 0.21 boards (7673a5a, 2026-12-21), so check_pins.py
  and check_lcsc.py have not run in CI on them (by hand in this run they pass: tools/check_pins.txt,
  tools/check_lcsc.txt). README.md line 273 describes the workflow as "CI: checks the pin map against the board
  design", which a board change never triggers.
- **INV-05 The emulation bench would fail as written.** run_ecu.py lines 510-511 assert GM's air-temperature curve,
  and the firmware now sets Mazda's. The bench knows only board settings 0.10 and 0.9 (they differ only in where
  battery voltage is sensed). From the earlier records.
  **State: PASS** (2026-12-24, b2f3387): run_ecu.py expects the stock Mazda sensor, by the resistances in Mazda's
  workshop manuals; a GM curve fails the check. All six years pass on both board settings (FW-02).
  Before: FAIL (2026-12-21, 7ea0412): firmware/sim/run_ecu.py lines 510-511 assert "air temperature curve is the GM
  sensor's" (resistance_1 = 28146); firmware/board/miata_board.cpp lines 85-86 setMazdaIat() sets "-20, 16000".
  run_ecu.py line 138: BOARDS = {'0.10': 0.0, '0.9': 0.35}, the only board choices.
- **INV-06 The unit test written for the 2001-02 no-fuel fix has never been run.** The records say 18 tests; the file
  holds 19 (count not re-checked). From the earlier records.
  **State: PASS** (2026-12-21, 7ea0412): the test has been run. GitHub Actions run 49003016947 (workflow Firmware,
  commit 718b06d, 2026-12-12), job "simulate", log: "[ RUN ] MiataYear.Nb2VariantSurvivesResetFromStoredType" ... "[
  OK ]", then "19 tests from 3 test suites ran" and "[ PASSED ] 19 tests". 2789cd9 (which added the test) is an
  ancestor of 718b06d, and "git diff 718b06d 7ea0412 -- firmware/ .gitmodules" is empty, so the firmware and its tests
  are the same at 7ea0412. The file holds 19 tests (10 from MIATA_YEAR_TESTS x 5, then 9 TEST(...)). The records are
  stale: VERIFICATION.md lines 431 and 720 say 18, and TODO.md line 17 still asks for the run (DOC-12).
- **INV-07 The +3V3 clamp's "70 mV margin" is not a margin.** With the simulated fault the rail peaks 70 mV under the
  processor's 4.0 V limit, but the result moves between 4.18 and 4.86 V with part tolerances (the November review's
  finding, still open). From the earlier records.
  **State: BENCH** (2026-12-21, 7ea0412): no SPICE here (tools/NOT_RUN.txt). VERIFICATION.md line 581 still reads "a
  70 mV margin at the peak"; review/2026-11/kb/boards/B15-verification-claims-audit.md (C5) gives 4.18 V with bulk C
  at 25 %, 4.86 V with C, TL431 pole and hFE all worse; the TL431 threshold itself is 2.495 V x (1 + 5.1k / 12k) =
  3.56 V nominal (R142 / R143, scripts/design.py lines 546-547) and moves with Vref and resistor tolerance. Measure on
  a daughterboard with the processor fitted and its supply at 13.8 V: push current steps of 0.25 A, 0.5 A and 1 A
  (rise under 1 us) into +3V3 from a 14.4 V source, and scope +3V3 at C63 with a 20 MHz bandwidth; passes if the peak
  stays under the processor's VDD absolute maximum (read from ST's F405 datasheet) less 0.1 V at every step and +3V3
  settles under 3.7 V within 1 ms. Also repeat at 85 C board temperature.
- **INV-08 Documents disagree about what has been tested**. The cases not already listed under DOC: firmware/README
  says released firmware is on the Releases page, README says none has been released; CHANGES says the module "cannot
  go on backwards", the daughterboard README says nobody has tried; three documents call the 1989-95 outline the stock
  case's, the board's README lists it as still to verify; the website says "this board has started and run a 1996-97
  car" of a revision never built; INSTALL says both "one car runs on this ECU" and "nobody has installed one yet";
  thermal figures differ between README and the daughterboard README (33-46 against 34-47 C, 78-88 against 79-89 C);
  R21 / R22 "fitted from rev 0.12" is a daughterboard revision, the motherboards say rev 0.15 / 0.11; the 1989-95
  README's pin table still names jumpers JP1-JP4; CHANGES line 195 says "two wires still need checking on a car"
  without naming them; ORDERING still lists items since fixed. From the earlier records.
  **State: PASS** (2026-12-24, 8c67305): the documents agree. The website's "This board has started and run a 1996-97 car"
  (RUN in website/products/make_products.py) stands on the 1996-97 product only, and the boards on sale are the November 2026
  order, the motherboard rev 0.7 and daughterboard rev 0.9 that ran the car. Change it when rev 0.22 goes on sale.
  The other cases are settled: releases, the module's keying, one car against "nobody", R21 / R22's revisions, the pin
  table (MB-37), the two wires in CHANGES.md and ORDERING.md section 6 agree now, and README, INSTALL.md,
  boards/daughter/README.md and VERIFICATION.md give the same temperatures (31 / 59 / 85 / 76 / 96 C for the clamp),
  from the model run again on the current boards.
  Before: FAIL (2026-12-21, 7ea0412): several still hold: README.md line 176 "none has been released yet" against
  firmware/README.md line 33 "Released firmware is on the repository's Releases page"; INSTALL.md line 5 "One car runs
  on this ECU so far" against line 33 "nobody has installed one yet"; CHANGES.md line 63 "The daughterboard cannot go
  on backwards" against boards/daughter/README.md line 18 "nobody has tried a module the wrong way";
  boards/mother/1989-95/README.md line 84 "jumper JP3" in the pin table (JP1-JP4 replaced by R38-R42 at rev 0.19, line
  19); CHANGES.md line 195 "Two wires still need checking on a car" names neither. The thermal-figure and website
  cases were not re-checked.
  Checked twice more (2026-12-21); narrowed: the CHANGES.md / daughterboard README pair is design intent against a
  hardware check not yet made, not a contradiction. The others stand; the 1989-95 pin table names JP1 to JP4 in five
  rows (MB-37).
- **INV-09 Stale tool leftovers:** track_current.py and the thermal model carry rev 0.10 / 0.13 inputs; six
  board-fixing scripts were last used on copper since replaced; the from-scratch release scripts omit the LCSC and
  silkscreen checks and still build "the rev 0.12 layout with pin headers"; the simulator still has cases for a
  connector and a jumper removed at rev 0.10. From the earlier records.
  **State: PASS** (2026-12-24, b2f3387): daughter_release.sh and mb_release.sh run check_lcsc.py and silk_clean.py and
  stop on a failed check; track_current.py covers the 1989-93 injector pairs (2.4 A), D35 and OUT_ALT and says which
  nets run in pours only and are not rated; the JP1 branch is out of board_checks.py, which now sweeps the
  air-temperature input (it swept a net that no longer exists). mb_make.sh was changed but not run from start to end.
  Before: FAIL (2026-12-21, 7ea0412): scripts/track_current.py line 2 "(daughterboard rev 0.10)";
  firmware/tools/board_thermal.py line 15 / 53 models "daughterboard rev 0.13 on"; scripts/daughter_make.sh line 31
  "the rev 0.12 layout with pin headers"; grep finds no check_lcsc or silk_clean in daughter_make.sh,
  daughter_release.sh, mb_make.sh or mb_release.sh; board_checks.py still solves a JP1 STOCK variant (lines 1340,
  2028-2036) and a J3 "cold" sweep (line 2040) for a jumper and connector gone since rev 0.12 (mb_na6.py rev 0.12
  entry: "The separate air-temperature connector J3 and its jumper are gone"). The six board-fixing scripts were not
  looked at one by one.
  Checked twice more (2026-12-21); narrowed: board_thermal.py's "rev 0.13 on" applies to the current castellated
  module, daughter_make.sh's "rev 0.12 layout" message describes its first stage, and the J3 key is one harmless extra
  in a live sweep. What stands: track_current.py's fixed load cases and label, the release scripts leaving out
  check_lcsc.py and silk_clean.py, and the dead JP1 branch in board_checks.py.
- **INV-10 Recorded minor items to keep in view:** the O2 heater on the VVT output (1996-97, 1999-2000) runs as
  continuous DC; inputs on the processor side float while it is in reset or the bootloader; the knock amplifier clips
  above about 284 mV (INP section). From the earlier records.
  **State: BENCH** (2026-12-21, 7ea0412): three measurements. (a) 1996-97 / 1999-2000: measure the O2 heater current
  through the VVT output and the driver's case temperature, engine warm, idle and 3000 rpm, 10 minutes each; passes if
  the current stays under the 6 A minimum current limit the simulator uses for the VND7NV04 (board_checks.txt line
  1363) and the case under 100 C. (b) Hold the F405 in reset (NRST low) and in the bootloader (BOOT0 high) with all
  outputs loaded: passes if no output turns on and every injector, ignition and relay output stays off for 60 s. (c)
  Knock input: 284 mV clip level is in CI's circuit_sim output (run 49003016947, CHECK row "input amplitude that
  reaches the rails (gain 5.7)"); on a car, record the knock sensor's peak at 6500 rpm full load; passes if under 250
  mV.
