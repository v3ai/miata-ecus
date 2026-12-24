#!/bin/bash
# Applies this board's changes to rusEFI (firmware/patches/*.patch) to the rusEFI checkout, before it is built. rusEFI
# stays the pinned submodule: nothing is committed in it. Safe to run again: a patch already in place is skipped.
# usage: apply.sh [rusEFI dir, default firmware/ext/rusefi]      undo: git -C firmware/ext/rusefi checkout -- firmware
set -eo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
RUSEFI=$(realpath "${1:-$HERE/../ext/rusefi}")
[ -f "$RUSEFI/firmware/bin/compile.sh" ] || { echo "no rusEFI at $RUSEFI (git submodule update --init firmware/ext/rusefi)"; exit 1; }
for p in "$HERE"/*.patch; do
  n=$(basename "$p")
  if git -C "$RUSEFI" apply -R --check "$p" 2>/dev/null; then
    echo "$n: already applied"
  elif git -C "$RUSEFI" apply --check "$p"; then
    git -C "$RUSEFI" apply "$p"
    echo "$n: applied"
  else
    echo "$n does not apply to rusEFI $(git -C "$RUSEFI" rev-parse --short HEAD): bring it up to date, or drop it if rusEFI has the fix"
    exit 1
  fi
done
