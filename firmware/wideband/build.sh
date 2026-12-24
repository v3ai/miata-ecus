#!/bin/bash
# Builds the on-board wideband's firmware: rusEFI's wideband controller sources (the wideband_firmware submodule of the
# rusEFI tree) with this board's port (miata_f1/, STM32F103C8) and its patches to those sources (patches/).
# usage: build.sh [rusEFI dir, default firmware/ext/rusefi] [output dir, default firmware/wideband/out]
# Output: miata_wbo_f103.bin (raw image for 0x08000000, written by the ECU's flasher), .elf, .map.
set -eo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
RUSEFI=$(realpath "${1:-$HERE/../ext/rusefi}")
OUT=$(realpath -m "${2:-$HERE/out}")
WB=$RUSEFI/firmware/controllers/can/wideband_firmware/firmware
[ -f "$WB/Makefile" ] || { echo "no wideband sources at $WB (init rusEFI's submodules)"; exit 1; }
[ -f "$WB/ChibiOS/os/license/license.mk" ] || (cd "$WB/.." && git submodule update --init firmware/ChibiOS firmware/libfirmware)
mkdir -p "$OUT"
BOARD=miata_f1
rm -rf "$WB/boards/$BOARD"
cp -r "$HERE/$BOARD" "$WB/boards/$BOARD"
# this board's changes to the controller sources themselves (patches/, applied for the build and taken out after)
PATCHES=("$HERE"/patches/*.patch)
git -C "$WB/.." apply --check "${PATCHES[@]}" || { echo "patches/ don't apply to $(git -C "$WB/.." rev-parse HEAD)"; rm -rf "$WB/boards/$BOARD"; exit 1; }
git -C "$WB/.." apply "${PATCHES[@]}"
trap 'git -C "$WB/.." apply -R "${PATCHES[@]}"; rm -rf "$WB/boards/$BOARD"' EXIT
# The controller answers a CAN ping with its build date (__DATE__ in can.cpp, two bytes of the image). Built with the
# clock's date, the image differed on every other day and CI could not compare it. So the date is fixed: the day the
# sources last changed. Move it, and commit the rebuilt image, whenever miata_f1/, patches/ or the rusEFI pin change.
WBO_DATE=2026-11-20
export SOURCE_DATE_EPOCH=$(date -u -d "$WBO_DATE" +%s)
make -C "$WB" -j"$(nproc)" BOARD=$BOARD BUILDDIR="$OUT/build" > "$OUT/build.log" 2>&1 || { tail -40 "$OUT/build.log"; exit 1; }
cp "$OUT/build/wideband.bin" "$OUT/miata_wbo_f103.bin"
cp "$OUT/build/wideband.elf" "$OUT/miata_wbo_f103.elf"
cp "$OUT/build/wideband.map" "$OUT/miata_wbo_f103.map" 2>/dev/null || true
arm-none-eabi-size "$OUT/miata_wbo_f103.elf"
python3 "$HERE/check_wbo_image.py" "$OUT/miata_wbo_f103.elf" "$OUT/miata_wbo_f103.bin"
# provenance: tools, date and sources, so an identical rebuild can be checked (Ubuntu releases share a compiler version
# but not the assembler/linker and C library, and those change the bytes too)
{ echo "compiler: $(arm-none-eabi-gcc --version | head -1)"
  echo "binutils: $(arm-none-eabi-ld --version | head -1)"
  echo "newlib: $(echo '#include <_newlib_version.h>' | arm-none-eabi-gcc -E -dM - | sed -n 's/^#define _NEWLIB_VERSION "\(.*\)"/\1/p')"
  echo "date: $WBO_DATE"
  echo "wideband: $(git -C "$WB/.." rev-parse HEAD)"
  echo "patches: $(cd "$HERE/patches" && sha256sum *.patch | sha256sum | cut -c1-16)"
  echo "sha256: $(sha256sum "$OUT/miata_wbo_f103.bin" | cut -d' ' -f1)"; } > "$OUT/miata_wbo_f103.txt"
cat "$OUT/miata_wbo_f103.txt"
