# Verification: the checklist, and what "run verification on the boards" means

**"Run verification on the boards"** means one thing in this project, however it is worded ("verify the boards", "do a
verification run", "run the board verification", "check everything again"): **carry out one verification run exactly as
this page describes.** If you were asked for that and are new to the repository, read this page to the end before doing
anything else.

A verification run is an intensive desk and tool check of the current board files, firmware and documents against the
checklist in this folder. One coordinator prepares it, five tracks work the checklist at the same time (one worker
per track, so six in all), and it ends with a dated record in [VERIFICATION.md](../VERIFICATION.md). A run finds and
records. It fixes nothing.

## What is here

| File | What |
|---|---|
| `README.md` | This page: what a run is, the rules, the states |
| [`1_power_outputs_ignition.md`](1_power_outputs_ignition.md) | Track 1: supply and protection, low-side outputs, ignition |
| [`2_inputs_wideband.md`](2_inputs_wideband.md) | Track 2: sensor, trigger and switch inputs; the wideband controller and its plug J2 |
| [`3_processor_firmware.md`](3_processor_firmware.md) | Track 3: processor, clocks, USB, CAN, microSD; firmware settings, behaviour, build |
| [`4_motherboards_assembly_mechanical.md`](4_motherboards_assembly_mechanical.md) | Track 4: the four motherboards and their pin maps, the soldered joint, assembly, case fit, heat |
| [`5_tools_documents_sourcing.md`](5_tools_documents_sourcing.md) | Track 5: the check tools themselves, documents against the design, sourcing, the installed system, the boards ordered in November 2026 |
| [`../scripts/verify_tools.sh`](../scripts/verify_tools.sh) | Runs every check tool on the released boards and changes nothing |
| [`../scripts/verification_status.py`](../scripts/verification_status.py) | Checks the checklist's format and counts the states |

## State today

<!-- state:begin -->
| Track | Points | OPEN | PASS | FAIL | BENCH | CAR | ACCEPTED |
|---|---|---|---|---|---|---|---|
| [Track 1: power, outputs and ignition](1_power_outputs_ignition.md) | 79 | 16 | 7 | 2 | 40 | 14 | 0 |
| [Track 2: inputs and the wideband controller](2_inputs_wideband.md) | 67 | 12 | 3 | 4 | 30 | 18 | 0 |
| [Track 3: processor and firmware](3_processor_firmware.md) | 53 | 8 | 8 | 2 | 25 | 10 | 0 |
| [Track 4: motherboards, assembly, mechanical and thermal](4_motherboards_assembly_mechanical.md) | 86 | 14 | 7 | 5 | 40 | 20 | 0 |
| [Track 5: check tools, documents, sourcing and the built boards](5_tools_documents_sourcing.md) | 66 | 18 | 13 | 19 | 11 | 5 | 0 |
| **All** | **351** | **68** | **38** | **32** | **146** | **67** | **0** |
<!-- state:end -->

`scripts/verification_status.py --list FAIL` lists what is known to be wrong; `--list OPEN` what nobody has settled.

## Where the checklist came from

On 2026-12-21 the repository at commit 7673a5a (daughterboard rev 0.15; motherboards rev 0.24 / 0.20 / 0.21 / 0.21)
was reviewed three times, independently, with the same brief: list everything that could be wrong with the boards,
electrically, in the firmware, or otherwise. The three lists (about 600 points) were merged into 321. A fourth pass read what
the repository already records about its own checks (VERIFICATION.md, TODO.md, CHANGES.md, the check tools, the stored
DRC reports, the workflows, `research/`, the November 2026 review) and added 10 points the reviews had not raised. Writing and running the tool script added 2 more.

**An item on the list is a question, not a verdict.** It is there because nobody has shown it is right, or the evidence
is thin, or it is a known open fault. Three cautions about the list as it stands:

- The reviews quoted ratings and pinouts from memory. Until a run has read the maker's datasheet, they are leads.
- One measured detail in the reviews turned out to be a coordinate mistake (see WB-24). Re-measure, do not copy.
- Nothing on the list has been tested on hardware. The only built pair is older than every current revision.

## How to read an item

```
- **PWR-05 One harness 12 V cavity carries everything** ... what could be wrong and what it would do.
  Check: how it could be settled. In the repo: what the repository already records about it.
  Raised in 3 of 3 reviews.
  **State: OPEN**
```

- **The ID** (`PWR-05`) never changes and is never reused. New items take the next free number of their group.
- **Check:** how the point could be settled. **In the repo:** whether and where it is already recorded.
- **Line numbers** in an item are those of the commit its State names (7673a5a where it has never been checked). Files
  move: find the text, not the line.
- **Raised in N of 3 reviews** is a rough measure of weight: 64 points were raised by all three.
- **State** is the verdict of the last run that looked at the item:

| State | Meaning | What must follow it |
|---|---|---|
| `OPEN` | Not settled | Nothing, or `(date, commit): what was tried and what is missing` |
| `PASS` | Shown to be right for the commit named | `(date, commit): evidence` |
| `FAIL` | Shown to be wrong. Stays FAIL until it is fixed and checked again | `(date, commit): evidence` |
| `BENCH` | Only a powered board can settle it | `(date, commit): the measurement to make and the result that passes` |
| `CAR` | Only a car can settle it | `(date, commit): the measurement to make and the result that passes` |
| `ACCEPTED` | A known limit, kept on purpose | `(date, commit): who decided, and why` |

Written as `**State: PASS** (2026-12-21, 7673a5a): evidence`. The date is the day of the check and the commit is the
one that was checked.

## A verification run

### 1. Before the tracks start (the coordinator)

1. Work on an up-to-date checkout of `main`: the current boards and this checklist are there. Write down what is under
   test: the commit, the daughterboard revision (`REV` in `scripts/design.py`) and the four motherboard revisions (the
   title printed on each board).
2. Run the tools once: `scripts/verify_tools.sh <a folder outside the repository>`. It runs the fault simulator, the
   pin and part-number checks, and for each board the schematic check, KiCad's DRC, the board maker's rules, the
   silkscreen and the ground checks, one after another. It takes about 4 minutes and changes nothing. The tracks
   read its output; they do not run these tools again. The tools are heavy: never run two copies side by side.
   The script needs KiCad 9 for both `kicad-cli` and `pcbnew` ([README](../README.md#rebuilding)); under KiCad 7 three
   of its checks do not run, it says which, and the record must say so too (TOOL-20). The output folder is any scratch
   folder; it is not kept, because the record in VERIFICATION.md carries the script's summary.
3. Run what that script leaves out, where the machine can: `firmware/tools/circuit_sim_full.py`, `sim_inj_clamp.py`,
   `board_thermal.py`, the unit tests, the emulation bench in `firmware/sim`. Write down which could not be run. A
   tool that was not run proves nothing in this run.
4. Run `scripts/verification_status.py` and note the states before the run.

### 2. The five tracks, all at once

One worker per track, all five working at the same time. Each track owns one file and edits only that file. For
every item in it, without skipping the ones that look small:

1. Read the item and open what it cites. File names and line numbers move: find the text, not the line.
2. Decide how it can be settled: from the files, from a tool's output, from the maker's datasheet, by calculation,
   or only on a powered board, or only on a car.
3. If it can be settled at a desk, settle it and write the State with the evidence.
4. If only hardware can settle it, write `BENCH` or `CAR` with the exact measurement and the result that passes.
5. If it cannot be settled, leave it `OPEN` and write what was tried and what is missing.

Start with the items in "What to check first" below and with every item already `FAIL`, then take the rest in order.
An item whose State is `PASS` is checked again if anything it rests on has changed since the commit it names.

When the list is done, look for what it misses in the track's own area and add those as new items at the end of the
matching section, in the same form, with the next free number.

### 3. Rules of evidence

- **Evidence is something another person can re-check:** a file and the text in it, a command and its output, a
  number with the inputs it was computed from, or a datasheet named by maker, document number and page.
- **Ratings, limits and pinouts come from the maker's datasheet for the exact part number bought** (the LCSC number
  in the design), never from memory and never from a similar part.
- **A result on an older revision is not a PASS for this one.** Say which revision the old result was on and check
  again.
- **Simulation and calculation are not hardware.** They can show a FAIL. They can show a PASS only where the item is
  about the files themselves (a net, a value, a line in a document). Anything about how a built board behaves is
  `BENCH` or `CAR` until it is measured.
- **A tool's "OK" counts only if the tool models the current boards.** The table at the end of this page says which
  do.
- **When unsure, `OPEN`.** A wrong PASS is worse than an honest OPEN.

### 4. After the tracks (the coordinator)

1. Every problem is checked three times before it stands: the track's own finding; a second, fresh check whose task
   is to refute it from the files and the makers' datasheets, without trusting the track's line numbers, quotes or
   arithmetic; and the coordinator's own check of what survives. The same goes for every new `PASS` on a "check
   first" item. What fails a check is corrected or dropped, and the State line says why.
2. `scripts/verification_status.py --write` (it stops on a format error and refreshes the table on this page).
3. Add a dated record to [VERIFICATION.md](../VERIFICATION.md): what was under test, what the tools reported, the
   states before and after, every new FAIL with its evidence, and what could not be run or checked.
4. Add each new confirmed fault to [TODO.md](../TODO.md), one line, with its ID.
5. Commit `verification/`, `VERIFICATION.md` and `TODO.md`, and nothing else.
6. Report to the owner in **one review list**: every confirmed problem with its evidence, what it would cause, the
   options and a recommendation, so that each can be decided on its own; then the findings that did not hold, with
   the reason; then what changed state, the `BENCH` and `CAR` lists, and what could not be checked. A run fixes
   nothing: every fix waits for the owner's decision on that list.

### 5. What a run must not do

- Change the design scripts, the board files, the fab files, the firmware or any other document. Fixing what a run
  finds is a separate step, decided by the owner, with its own revision and its own checks.
- Mark anything PASS from memory, from a similar part, or from an older revision.
- Delete an item, reuse an ID, or rewrite an item so that an open question disappears. An item that turns out to be
  no problem becomes `PASS` with the reason.
- Run the heavy tools more than once, or at the same time.

## What to check first

Built from the three reviews' own lists of the ten points to check first.

| Items | Point | In how many of the three lists |
|---|---|---|
| PWR-05 | One harness 12 V cavity now carries logic, heater, add-on 12 V and the NB valve feeds | 3 |
| PWR-01, INP-01 | One shorted sensor 5 V wire stalls the engine | 2 |
| PWR-15, PWR-16 | TL431 / BCP53 pinouts against the parts actually bought | 2 |
| WB-25, FW-04 | Lambda protection and fuel trim on by default with a wideband that has never read right | 2 |
| WB-03, WB-04, WB-05 | Heater path: 3 A contacts, 5 A fuse, pin 1 beside heater - | 2 |
| WB-24, MCU-05 | Bare pads and facing copper under the module | 2 |
| IGN-02 | Ignition drive level against real igniters and coil packs | 2 |
| OUT-22 | NB idle / VVT valve fuses when hot | 2 |
| THM-03 | 85 C-grade parts outside the thermal analysis | 2 |
| ASM-02, ASM-05, MECH-03 | Castellated joints: board bow, fatigue, flex when a plug is pushed in | 2 |
| MCU-01 | Main processor watchdog | 1 |
| IGN-01 | Released ignition pins not parked (a coil left on) | 1 |
| PWR-02 | Reverse-battery current path through tracks and castellations | 1 |
| INP-18, INP-20 | MAP and reference accuracy | 1 |
| OUT-01 | Injector inductance never measured | 1 |
| MB-07, MB-08 | Wrong 1989-95 assembly version or wrong year preset | 1 |
| FW-01, FW-02 | Pin map against rusEFI's presets; emulation out of date | 1 |
| INV-01 | The fault simulator's fuse values are out of date | from the earlier records |

## Which checks model the current boards

As found on 2026-12-21. Track 5 keeps this table true.

| Check | Models | Last recorded result | For the current boards |
|---|---|---|---|
| Fault simulator (`firmware/tools/board_checks.py`) | current boards | 2026-12-24: 1602 OK / 268 CHECK / 4 KNOWN (accepted, D4) / 0 FAIL | counts |
| Pin checks, part-number check, motherboard netlist, board maker's rules, silkscreen, ground islands, placement | current boards | pass | counts |
| KiCad DRC, five stored reports | current boards | 0 errors by the release script's rules | counts; 101 courtyard overlaps are skipped (ASM-11) |
| Circuit simulation run by CI (`circuit_sim.py`) | the rev 0.5b / 0.6 circuit | pass | does not count, and cannot stop a release (INV-03) |
| Full circuit simulation (`circuit_sim_full.py`) | follows the design scripts | 93 OK / 11 CHECK on daughterboard rev 0.10 | run it again |
| Injector clamp simulation | parts unchanged since rev 0.10 | rev 0.10 | holds, but the inductance is unknown (OUT-01) |
| Thermal model | daughterboard rev 0.13 over motherboards rev 0.16 / 0.12 | never compared with a measurement | run it again, then measure |
| Track current | daughterboard rev 0.16 | 2026-12-24: 0 FAIL, 0 CHECK; 8 nets in pours not rated | counts for the daughterboard; motherboards not covered (MB-02) |
| Firmware emulation (`firmware/sim`) | rev 0.10 and rev 0.9 settings only | 2026-12-24: every year passes on both, and ECU + wideband | counts, as emulation; it cannot run a Burn (FW-02) |
| Unit tests | no board revision | 18 recorded, the file holds 19 | one test never run (INV-06) |
| Wideband flasher simulation | a model of ST's bootloader | pass | never on a real part (TOOL-19) |

Nothing in the repository tests: a footprint pad against the part's real pin, placement rotation, EMC, the buck
converter's stability, the real injector inductance, ESD, temperature in the case, mechanical fit, ADC noise, or
component tolerances.

## What real hardware has shown so far

- One pair has been built: the 1996-97 motherboard rev 0.7 with daughterboard rev 0.9. It starts and runs its car.
- Nothing was written down from it: no readings, and no results in `ordered-boards/2026-11/BRING-UP.md`.
- A running car implies power from the harness, flashing, crank and cam sync, both ignition outputs, four injector
  outputs at idle and the fuel pump relay. It shows nothing about the wideband (R110 on that module is 0.62 Ohm unless
  it was reworked, so lambda reads about 1.0 whatever happens), high load, heat, case fit, the A/C and clutch inputs,
  tach, speed, alternator, fans, O2 heater, knock, CAN or the SD card.
- Different since that pair: the six-layer module with injector clamps, the STM32F405, new CAN parts, castellated
  soldering, the key notch, new J2 and J5, the 5 A heater fuse, R37, fitted R21 / R22, and three complete motherboard
  reroutes.
