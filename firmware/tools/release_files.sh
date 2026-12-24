#!/bin/bash
# Collects one build's files under the names the documents use (firmware/README.md, BUILD.md), for the workflow's
# artifact and the GitHub release. rusEFI's own names say less: its .hex holds only the application, and it doesn't
# upload the .dfu at all.
# usage: release_files.sh <rusefi checkout, built> <folder with the generated .ini> <out dir>
set -eo pipefail
F=$(realpath "$1")/firmware; INI=$(realpath "$2"); OUT=$(realpath -m "$3")
N=rusefi_miata-ecu
rm -rf "$OUT"; mkdir -p "$OUT"
cp "$F/deliver/rusefi.bin" "$OUT/$N.bin"                       # OpenBLT + rusEFI, for 0x08000000
cp "$F/deliver/rusefi.dfu" "$OUT/$N.dfu"                       # the same, as a DfuSe file
arm-none-eabi-objcopy -I binary -O ihex --change-addresses 0x08000000 "$OUT/$N.bin" "$OUT/$N.hex"   # the same, as Intel hex
cp "$F/../artifacts/rusefi_bundle_miata-ecu.zip" "$OUT/"       # the rusEFI console, the firmware, its update file, the .ini
cp "$INI/$N.ini" "$OUT/"                                       # the TunerStudio definition
# the .ini has to be this firmware's: TunerStudio compares its signature with the one the ECU sends
SIG=$(sed -n 's/^[[:space:]]*signature[[:space:]]*=[[:space:]]*"\([^"]*\)".*/\1/p' "$OUT/$N.ini" | head -1)
[ -n "$SIG" ] && grep -qaF "$SIG" "$OUT/$N.bin" || { echo "the .ini's signature \"$SIG\" is not in the firmware"; exit 1; }
echo "signature: $SIG"
# rusEFI's console splits the signature at the dots, so a branch or tag name with a dot in it breaks its search for the .ini
[ "$(tr -cd . <<< "$SIG" | wc -c)" == 5 ] || echo "::warning title=Signature::\"$SIG\" has a dot in its branch or tag name: rusEFI's console can't look up the .ini"
(cd "$OUT" && sha256sum -- * > SHA256SUMS && cat SHA256SUMS)
