#!/bin/bash
# Checks what rusEFI does at boot with its two stored copies of the settings, good, damaged or from an older firmware
# (firmware/patches/0001-*). The functions under test are cut out of the rusEFI source itself and compiled for the PC,
# because rusEFI's unit tests leave settings storage out.
# usage: run.sh <rusefi checkout> <work dir>
set -eo pipefail
RUSEFI=$(realpath "$1"); W=$(realpath -m "$2"); mkdir -p "$W"
HERE=$(dirname "$(realpath "$0")")
SRC=$RUSEFI/firmware/controllers/flash_main.cpp
sed -n '/^static StorageStatus validatePersistentState() {/,/^static void doWriteConfigurationToFlash() {/p' "$SRC" | sed '$d' > "$W/under_test.inc"
for f in validatePersistentState readConfiguration readFromFlash; do
  grep -q "$f() {" "$W/under_test.inc" || { echo "$f() not found in $SRC: rusEFI changed, look at this test"; exit 1; }
done
g++ -std=c++20 -O1 -Wall -I"$W" "$HERE/test.cpp" -o "$W/settings_fallback"
"$W/settings_fallback"
