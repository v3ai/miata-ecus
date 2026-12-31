#!/bin/bash
# verify_tools.sh <output folder>
#
# The tool stage of a verification run (verification/README.md): runs every check tool on the released boards, one
# after another, and keeps going after a failure. It changes NOTHING in the repository: the per-board checks work on
# a scratch copy of each board's KiCad files, and it ends by confirming that git sees no change. Each tool's full
# output goes to <output folder>/<name>.txt; one line per check is printed and collected in summary.txt:
#     <name>   exit <code>   <the tool's last line>
# An exit code other than 0 is the tool's own verdict, not this script's: read the output. The fault simulator exits 0
# with the failures the owner has accepted counted as KNOWN in its last line (ACCEPTED in board_checks.py).
#
# Not run here, because they need programs this script cannot count on (ngspice, Renode, the firmware build):
# firmware/tools/circuit_sim_full.py, sim_inj_clamp.py, board_thermal.py, the unit tests and firmware/sim. Run those
# by hand where the machine has them, and say in the run's record which were not run.
#
# Needs KiCad 9: kicad-cli 8 or newer for "pcb drc", and KiCad 9's pcbnew for /usr/bin/python3 (if it is not the system's
# own, put its folder on PYTHONPATH). scripts/kicad9 goes in front of it here: that adds the two KiCad 7 call forms the
# scripts still use. Under KiCad 7 the DRC count, jlc_fab_check.py and silk_clean.py do not run, and the script says so.
# The combined board drafts (boards/drafts/one-board) get the checks that need no schematic: hole gaps, JLCPCB's limits, KiCad's DRC.
# The tools are heavy: run one copy of this script at a time. All the boards take 5 to 15 minutes.
# .github/workflows/boards.yaml runs this script too, and fails on any exit code other than 0 and on anything NOT RUN.
S=$(dirname "$(realpath "$0")"); ROOT=$(realpath "$S/..")
OUT=${1:?usage: verify_tools.sh <output folder outside the repository>}
mkdir -p "$OUT"; OUT=$(realpath "$OUT")
case "$OUT/" in "$ROOT"/*) echo "the output folder must be outside the repository"; exit 2;; esac
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$S/kicad9${PYTHONPATH:+:$PYTHONPATH}
py() { /usr/bin/python3 -B "$@"; }
NOISE='Debug\|swig\|leak\|schema file'
: > "$OUT/summary.txt"
say() { echo "$*" | tee -a "$OUT/summary.txt"; }
run() {   # <name> <command...>: run it from the repository root, keep the output, print one line
  local name=$1; shift
  ( cd "$ROOT" && "$@" ) > "$OUT/$name.txt" 2>&1; local rc=$?
  say "$(printf '%-34s exit %-3s %s' "$name" "$rc" "$(grep -v "$NOISE" "$OUT/$name.txt" | grep . | tail -1 | cut -c1-150)")"
}
BEFORE=$(cd "$ROOT" && git status --short 2>/dev/null)
say "verification tools, $(date +%Y-%m-%d), commit $(cd "$ROOT" && git rev-parse --short HEAD 2>/dev/null)"
say "kicad-cli $(kicad-cli version 2>/dev/null | head -1), pcbnew $(py -c 'import pcbnew; print(pcbnew.GetBuildVersion())' 2>/dev/null | tail -1); daughterboard rev $(cd "$S" && py -c 'import design; print(design.REV)' 2>/dev/null | tail -1)"
say "motherboards: $(for d in 1989-95 1996-97 1999-2000 2001-05; do grep -ho '  rev [0-9.]*"' "$ROOT"/boards/mother/$d/*.kicad_pcb | head -1 | tr -d '" '; done | tr '\n' ' ')"
HAVE_DRC=yes; kicad-cli pcb drc --help > /dev/null 2>&1 || HAVE_DRC=no
[ $HAVE_DRC = yes ] || say 'NOTE: this kicad-cli has no "pcb drc" (KiCad 8 or newer is needed): the KiCad DRC counts are NOT RUN'
say ""
START=$SECONDS
# every board together
run board_checks        py firmware/tools/board_checks.py
run check_pins          python3 firmware/tools/check_pins.py
run check_mcu_pins      python3 firmware/tools/check_mcu_pins.py
run check_lcsc          python3 scripts/check_lcsc.py
run placement_drift     py scripts/placement_drift.py all
run track_current_db    py scripts/track_current.py boards/daughter/miata_ecu_daughter.kicad_pcb --all
# one board at a time, on a scratch copy of its KiCad files
board() {   # <tag> <folder> <project name> <netlist check command...>
  local tag=$1 D=$ROOT/$2 P=$3; shift 3
  local W=$TMP/$tag; mkdir -p "$W"; cp "$D"/*.kicad_* "$W"/ 2>/dev/null; cp "$D"/*-lib-table "$W"/ 2>/dev/null
  local B=$W/$P.kicad_pcb
  ( cd "$W" && kicad-cli sch export netlist --format kicadsexpr -o "$W/$P.net" "$P.kicad_sch" ) > "$OUT/${tag}_netlist_export.txt" 2>&1
  run ${tag}_schematic_vs_design "$@" "$W/$P.net"
  run ${tag}_via_hole_gap       py scripts/via_hole_gap.py "$B" --check
  run ${tag}_drc_report         py scripts/drc.py "$B" "$OUT/${tag}_drc_report_full.txt"
  [ $HAVE_DRC = yes ] && kicad-cli pcb drc --format json --severity-all -o "$W/drc.json" "$B" > "$OUT/${tag}_kicad_drc_cli.txt" 2>&1
  if [ ! -s "$W/drc.json" ]; then say "$(printf '%-34s %s' ${tag}_kicad_drc 'NOT RUN')"; else run ${tag}_kicad_drc py scripts/drc_count.py "$W/drc.json"; fi
  run ${tag}_jlc_spacing        py scripts/jlc_spacing.py "$B"
  run ${tag}_jlc_fab_check      py scripts/jlc_fab_check.py "$B"
  if [ "$tag" = db ]; then
    run ${tag}_silkscreen       py scripts/silk_clean.py "$B" --check
  else   # the soldered-down daughterboard, less the notch that D5 stands in
    run ${tag}_silkscreen       py scripts/silk_clean.py "$B" --check --keepout 114.5,94.75,236.2,165.25 \
                                   --keepout 236.2,94.75,239.5,126.7 --keepout 236.2,133.3,239.5,165.25
    run ${tag}_gnd_islands      py scripts/mb_gnd_islands.py "$B" --check
  fi
}
board db     boards/daughter        miata_ecu_daughter python3 scripts/check_sch_netlist.py
board mb8995 boards/mother/1989-95   miata_mb_8995      python3 scripts/check_mb_netlist.py mb_na6
board mb9697 boards/mother/1996-97   miata_mb_9697      python3 scripts/check_mb_netlist.py mb_na96
board mb9900 boards/mother/1999-2000 miata_mb_9900      python3 scripts/check_mb_netlist.py mb_nb1
board mb0105 boards/mother/2001-05   miata_mb_0105      python3 scripts/check_mb_netlist.py mb_nb2
# the combined board drafts: no schematic yet, so the copper and the holes only. Three light checks per board, the boards side by side.
draft() {   # <year tag>
  local B=$ROOT/boards/drafts/one-board/one$1.kicad_pcb W=$TMP/one$1; mkdir -p "$W"; cp "${B%.kicad_pcb}".kicad_* "$W"/
  run one$1_via_hole_gap        py scripts/via_hole_gap.py "$W/one$1.kicad_pcb" --check
  run one$1_jlc_fab_check       py scripts/jlc_fab_check.py "$W/one$1.kicad_pcb" --draft
  [ $HAVE_DRC = yes ] && kicad-cli pcb drc --format json --severity-all -o "$W/drc.json" "$W/one$1.kicad_pcb" > "$OUT/one$1_kicad_drc_cli.txt" 2>&1
  if [ ! -s "$W/drc.json" ]; then say "$(printf '%-34s %s' one$1_kicad_drc 'NOT RUN')"; else run one$1_kicad_drc py scripts/drc_count.py "$W/drc.json"; fi
}
for y in 8993 9495 9697 9900 0105; do draft $y & done; wait
# the car's circuit behind the viewer's electrical simulator (needs Node 22 or newer)
if command -v node >/dev/null; then run electrical_simulator node scripts/test_electrical.mjs; else say "$(printf '%-34s %s' electrical_simulator 'NOT RUN')"; fi
if command -v node >/dev/null; then run board_currents node scripts/test_board_flow.mjs; else say "$(printf '%-34s %s' board_currents 'NOT RUN')"; fi
say ""
AFTER=$(cd "$ROOT" && git status --short 2>/dev/null)
if [ "$BEFORE" = "$AFTER" ]; then say "repository unchanged: yes"; else say "repository unchanged: NO"; echo "$AFTER" | tee -a "$OUT/summary.txt"; exit 1; fi
say "full outputs in $OUT ($(( (SECONDS - START) / 60 )) min $(( (SECONDS - START) % 60 )) s)"
