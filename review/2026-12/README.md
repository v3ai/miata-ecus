# Review fixes, 2026-12-08

What a re-read of the repository found, what was fixed on branch `worktree-review-fixes`, and what is still open.

## Done
| # | Finding | Fix | Commit |
|---|---|---|---|
| 1 | Docs said no board had been built | One 1996-97 board (motherboard rev 0.7, daughterboard rev 0.9, socketed) starts and runs a car; the current revisions are still unbuilt. README, CHANGES, INSTALL, BUILD, ORDERING, VERIFICATION, firmware README, 1996-97 quickstart | 203bb69 |
| 5 | The 2001-02 NB2 choice was not stored: it shared `MAZDA_MIATA_NB2` with 2003-05, so a reset from the stored type (firmware update that changes the settings layout, `resetconfig`) gave a 2001-02 car the 2003-05 settings, ignition sense on its unwired 4S, and no fuel or spark | 2001-02 is its own engine type `MIATA_NB2_2001_02 = UNUSED42`; unit test resets each NB2 from its stored type; `check_pins.py` (CI) fails if two year buttons share a type (it fails on the old firmware); `board_checks.py` and `run_ecu.py` follow | 2789cd9 |
| 3 | `check_sch_netlist.py` / `check_mb_netlist.py` always exited 0, and `reexport.sh` piped them through `tail` | Both exit 1 on any difference; `reexport.sh` stops and prints the report. All five released schematics pass | 6dfecb9 |
| 4 | Daughterboard schematic title blocks said rev 0.6 / 0.8 and a 4-layer stack | `gen_sch2.py` takes `design.REV` / `design.DATE`; root note gives the 6-layer stack. Released sheets updated: the regenerated sheets differed from them only in those strings, so the title blocks and note were patched in place (ids kept), the netlist check passes, and the PDF was re-exported with KiCad 7 | b90fa72 + next |
| 2 | The from-scratch build did not match the released boards and did not run | `placement_drift.py` (0 parts off on all five boards after carrying `mb_rev20`'s moves back into the motherboard placement); `build_pcb.py` builds J1 / J2 as pin headers, as `castellate_daughter.sh` expects; README "Rebuilding" explains that the released files are the source of truth and what a from-scratch build is; KiCad 9 (`$K9`), KiCad libraries and a C compiler listed | 16eda23 |
| 6 | Small stale bits | "six year presets", "four motherboards", F405 in `board.mk`, CI comment path to VERIFICATION.md, U102 in the Renode model, `miata_pins.h` in `check_pins.py`'s docs, rev 0.14 fab file names in the daughterboard README | 2789cd9, 90f75ce |

## Open
These are carried in the project's to-do list, [TODO.md](../../TODO.md), which is the one to keep up to date.

- **Run the firmware unit tests** with the 2001-02 change (`firmware/board/tests/test_miata_ecu.cpp`, new
  `Nb2VariantSurvivesResetFromStoredType`). The CI firmware workflow runs them; they were being built locally on a
  small machine and had not finished when this was written.
- **Motherboard schematic dates** still read 2026-10-30 (`gen_sch_mb.py` hard-codes the date; the revisions are right).
- **`daughter_make.sh` end to end** was not run after the pin-header change (about an hour of routing). The build
  step needs `kicad-footprints` installed.
- **1999-2000 ground island under KiCad 7:** `mb_gnd_islands.py` on a copy of the released 1999-2000 board, with
  KiCad 7's zone fill, ties J5.16 and two more pads to ground. The released DRC (KiCad 9) reports 0 unconnected, and
  `mb_rev20.sh` already handles J5.16 with `PAD_ROOM` under KiCad 9, so this is most likely KiCad 7's fill. Check it
  in KiCad 9 before the next order.
- **Firmware commit message slip:** 2789cd9's message mentions U102 in the Renode model; that change is in 90f75ce.
- `sim.yaml` (Renode bench) is manual-only (`workflow_dispatch`); left that way on purpose, worth a decision.
- Tunes set up as 2001-02 with older firmware must press 2001-02 again after updating (in firmware README and
  CHANGES); say so in the release notes of the next firmware build.
