#!/bin/bash
# build_all.sh [name ...]: the viewer's board files (surface maps, 3D parts, parts tables, copper layers, traces) from the boards, in black.
# PYTHON: a python with pcbnew, trimesh, cascadio, scipy, shapely, mapbox_earcut (default /usr/bin/python3). GLTFPACK: gltfpack's path.
# TRACES_ONLY=1: just the lists of traces the viewer lights up (traces.py; seconds, needs only pcbnew).
# JOBS boards at a time (default 3; about 2 GB each). Then bump ASSET_V in index.html, so browsers fetch the new files.
set -eo pipefail
V=$(dirname "$(realpath "$0")"); export MASK=${MASK:-black} FINISH=${FINISH:-hasl} V
export PYTHON=${PYTHON:-/usr/bin/python3} PYTHONPATH=$V/../scripts/kicad9${PYTHONPATH:+:$PYTHONPATH}
all="n8993 n9495 n9697 n9900 n0105"      # what the page shows: the newest combined board of every year range. The older boards below can still be built by name
one() {   # <name>: n<year> (the newest combined board), daughter, mb<year> (motherboard), m<year> (merged), ald / ald<year> (aligned drafts: daughterboard, motherboard), or a folder of boards/drafts
  local n=$1 b=$V/../boards y m d
  case $n in *8995|*8993|*9495) y=1989-95 m=mb_na6;; *9697) y=1996-97 m=mb_na96;; *9900) y=1999-2000 m=mb_nb1;; *0105) y=2001-05 m=mb_nb2;; esac
  case $n in
    daughter) set -- $b/daughter/miata_ecu_daughter.kicad_pcb "" daughter 4096;;
    n[0-9]*)  set -- $b/drafts/one-board/one${n#n}.kicad_pcb ${n}_ draft:$m 4096;;
    ald)      set -- $b/drafts/aligned/daughter_aligned.kicad_pcb ald_ draft:mb_na96 4096;;
    ald*)     set -- $b/drafts/aligned/mb${n#ald}_aligned.kicad_pcb ${n}_ draft:$m 4096;;
    dial|grid|temple|river) set -- $b/drafts/$n/$n.kicad_pcb ${n}_ draft:mb_na96 4096;;
    mb*) set -- $b/mother/$y/miata_mb_${n#mb}.kicad_pcb ${n}_ mb:$m 4096;;
    m*)  set -- $b/merged/$y/miata_ecu_${n#m}.kicad_pcb ${n}_ merged:$m 4096;;
  esac
  { [ -n "$TRACES_ONLY" ] || { $PYTHON $V/pcb3d.py "$@"; $PYTHON $V/layers.py "$1" "$2"; }; $PYTHON $V/traces.py "$1" "$2"; } 2>&1 | grep -v 'Debug: \|swig\|memory leak\|assert' | sed "s/^/$n: /"
}
export -f one
printf '%s\n' ${@:-$all} | xargs -P ${JOBS:-3} -I{} bash -c 'set -o pipefail; one {}'
