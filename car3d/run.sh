#!/bin/bash
# Build, check or render one system. Blender is slow to share, so at most five run at once and each uses two threads.
#   car3d/run.sh build SYSTEM            systems/SYSTEM.py -> $CAR_OUT/SYSTEM.glb
#   car3d/run.sh shot OUT.png VIEW SYSTEM[,SYSTEM..] [only=id,id] [hide=id,id] [size=900x640] [samples=12] [light=1] [clip=x|y|z:value]
#     VIEW: front rear left right top bottom fl fr rl rr (three-quarter views), or "ex,ey,ez:tx,ty,tz[:lens]" (eye : target)
set -e
D=$(cd "$(dirname "$0")" && pwd); : "${BLENDER:?set BLENDER to the blender 5.2 program}" "${CAR_OUT:?set CAR_OUT to the output folder}"; export CAR_OUT
case $1 in build) S="$D/systems/$2.py"; A=();; shot) S="$D/shot.py"; A=("${@:2}");; *) sed -n 2,7p "$0"; exit 1;; esac
[ -f "$S" ] || { echo "no $S"; exit 1; }
exec 8>"$CAR_OUT/.door"; flock 8                                # first come, first served: only the first in line looks for a free slot
while :; do for i in 1 2 3 4 5; do exec 9>"$CAR_OUT/.slot$i"; if flock -n 9; then
  exec 8>&-; set +e; PYTHONPATH="$D" timeout ${LIMIT:-240} "$BLENDER" -b --factory-startup -noaudio -t 2 --python-use-system-env --python-exit-code 3 -P "$S" -- "${A[@]}" 2>&1 | grep -vE '^$|INFO|Draco|Deprecation|use_nodes|Blender (quit|5)|^Fra:|Saved|Read ' ; exit ${PIPESTATUS[0]}
fi; done; sleep 1; done
