# To do

The project's open work in one list. Tick an item (`- [x]`), add the date and the commit, and move it to **Done**
when it is finished; add new items under the section they belong to. Details stay where they are written up: each
item links to them.

## Next
- [ ] **Run the firmware unit tests** with the 2001-02 change (`firmware/board/tests/test_miata_ecu.cpp`, new
  `Nb2VariantSurvivesResetFromStoredType`). The CI firmware workflow runs them on a pull request; a local build on a
  small machine was cut off before it finished.
- [ ] **Merge the review fixes** (branch `worktree-review-fixes`, notes in
  [review/2026-12/README.md](review/2026-12/README.md)) after CI passes.
- [ ] **Release notes for the next firmware build:** a car set up as 2001-02 with older firmware must press the 2001-02
  button again after updating ([firmware README](firmware/README.md#choosing-the-year)).
- [ ] **1999-2000 J5.16 ground pad:** check in KiCad 9. Under KiCad 7's zone fill, `mb_gnd_islands.py` finds J5.16
  and two more pads cut off from ground; the released KiCad 9 DRC reports nothing unconnected, and `mb_rev20.sh`
  already handles J5.16 with `PAD_ROOM`, so it is most likely KiCad 7's fill.

## Build and test on hardware
- [ ] **Write up the first install** (1996-97, motherboard rev 0.7 + daughterboard rev 0.9): the readings
  [quickstart/1996-97.md](quickstart/1996-97.md) asks for, and what was learned.
- [ ] **Build a castellated board** (daughterboard rev 0.14 on a current motherboard): [BUILD.md](BUILD.md) is
  unchecked until then.
- [ ] **Case fit, 1996-2005:** the boards have the 1990-95 outline and holes ([INSTALL.md](INSTALL.md)).
- [ ] **Run each other year in a car:** 1989-93, 1994-95, 1999-2000, 2001-05 (each quickstart says "nothing here has
  been run in a car yet").
- [ ] **Measure an injector's inductance** with an LCR meter (A3); it sets every clamp energy and board temperature
  ([VERIFICATION.md, Open items](VERIFICATION.md#open-items)).
- [ ] **Board temperature at sustained high rpm** (Heat, N8): measure the module on a motherboard, in its case, at
  load ([VERIFICATION.md](VERIFICATION.md#open-items)).
- [ ] **AEM harness (J2):** plug one into a board and check the wire colours against the pin numbering.
- [ ] **NB alternator control wire (M5):** whether it needs the pull-up (not fitted by default).
- [ ] **1989-95 tach cavity 2I:** confirm from the wiring diagram that it is an output, not fed by the igniter.
- [ ] **Unchecked steps in INSTALL.md:** paired-injector options for track use, the J5 add-on header, the fuel pump
  switching on NA6, the AUX plug ([INSTALL.md](INSTALL.md), each marked **Unchecked**).

## Hardware: next revisions
- [ ] **MAP sensor MPX5700AP is NRND:** add a connector for an external sensor on the next motherboard revision; buy
  the sensors needed now ([VERIFICATION.md](VERIFICATION.md#open-items), Supply).
- [ ] **Harness headers going obsolete** (TE: all four "not currently available"): buy ahead, plan a replacement
  ([VERIFICATION.md](VERIFICATION.md#open-items), Supply).
- [ ] **Still open from the 2026-11-02 findings:** LSU pump / virtual-ground wires shorted to battery (N3), 24 V jump
  start with a sensor wire shorted (N6), N11 (1994-95 2L on a car), N12, N13
  ([VERIFICATION.md](VERIFICATION.md#new-hardware-findings-2026-11-02)).
- [ ] **Minor, not changed:** knock amplifier gain (clips above about 284 mV), MAP divider loading above about 210 kPa,
  NB charge-warning lamp not driven ([VERIFICATION.md](VERIFICATION.md#open-items), Minor).
- [ ] **IAT adapter connectors:** fit each part to a real harness plug, 1989 against 1990-93 and 1996-97 against
  1994-95, the 1.6 connector's maker and part numbers ([research](research/iat_adapter_connectors.md#still-open)).
- [ ] **Ordered rev 0.9 daughterboards:** no series resistor at the driver inputs (A1); rework or accept
  ([VERIFICATION.md](VERIFICATION.md#the-ordered-rev-09-boards)).

## Tooling and docs
- [ ] **Motherboard schematic dates** still read 2026-10-30: `gen_sch_mb.py` hard-codes the date (the revisions are
  right).
- [ ] **`daughter_make.sh` end to end** after the pin-header change (about an hour of routing; needs the KiCad
  footprint library).
- [ ] **Renode bench in CI:** `sim.yaml` runs only by hand (`workflow_dispatch`); decide whether it should run on
  pushes.
- [ ] **Costed BOMs** come from a price snapshot outside the repository; regenerate after each release
  ([README](README.md#making-a-release)).

## Done
- [x] 2026-12-08: the six review findings (docs on the first running board, 2001-02 engine type, netlist checks gate
  releases, schematic revision, from-scratch build and placement, stale bits): branch `worktree-review-fixes`,
  [review/2026-12/README.md](review/2026-12/README.md).
