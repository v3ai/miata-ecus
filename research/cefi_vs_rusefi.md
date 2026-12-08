# Can cEFI replace rusEFI on this board? (2026-12-08)

Compared: [rusEFI](https://github.com/rusefi/rusefi) at the commit this repository pins (`firmware/ext/rusefi`,
1374bd07, 2026-10-30) and at its current master (4185dc5, 2026-12-08), against
[cEFI](https://github.com/v3ai/cefi) at e953aa9 (2026-12-02).

## Answer
**Not yet.** cEFI is not a fork of rusEFI but a separate, much smaller firmware written for this board first. Its pin
map is right, it follows this board's year presets, it builds, and its tests pass. But it has never run on hardware,
and rusEFI already runs a car on this board. The switch is worth making once cEFI has run on a bench and then in the
1996-97 car (cEFI's own roadmap milestone M0); see [When to switch](#when-to-switch).

## The two side by side
| | rusEFI | cEFI |
|---|---|---|
| What it is | Mature open-source ECU firmware, many boards and engines, years of cars | A from-scratch replacement, first written for this board (plus rusEFI's Proteus F4) |
| Size | about 367,000 lines of its own firmware code, plus ChibiOS and libraries | about 19,000 lines in total (engine core, STM32F4 platform, tests, tools) |
| History | years, many contributors | 24 commits, all on 2026-12-02, one author |
| Run on hardware | yes: on this board, the 1996-97 car (motherboard rev 0.7, daughterboard rev 0.9) | **no**: simulation only (host tests, an emulated Cortex-M4, a stress test) |
| Language, runtime | C++ on ChibiOS (RTOS) | C89 ("Universal C" rules), no RTOS, no vendor HAL; integer-only engine core |
| Build needs | make, Java (code generation), ARM gcc, submodules | a POSIX shell and ARM gcc; one small C program generates the TunerStudio `.ini` |
| Firmware size | much larger (not built here: no Java on this machine) | 67.6 kB of flash for miata-ecus (built here with Ubuntu's arm-none-eabi-gcc 13.2) |
| Board support here | `firmware/board/` (C++, about 2,300 lines with the tests) | one 64-line header, `src/boards/miata-ecus/board.h` |
| Year presets | `miataApplyYearPreset` in `miata_board.cpp`; Popular Vehicles buttons | `ce_presets.c`, written from `miata_board.cpp`: same years, same output jobs (O2 heater on the VVT driver for 1996-97 and NB1, NB2 VVT, main relay and key sense on 2003-05 only) |
| TunerStudio | rusEFI's `.ini` and its tune format | cEFI's own `.ini`, same framed serial protocol; tunes are converted with `tools/msq2cefi.c` (tables, injectors, trigger, sensors; not boost, VVT, launch or pin assignments) |
| Wideband | the board's own build of rusEFI's wideband firmware (`firmware/wideband`), flashed over the F103's UART bootloader; rusEFI's wideband CAN protocol | the same image, passed in at build time (`WBO_IMAGE=`); the same CAN protocol (lambda on 0x190, ECU status on 0xEF50000) |
| Missing compared with rusEFI | — | Lua (on purpose), tooth / composite logger, long-term fuel trim, multispark, dwell vs. rpm, narrowband closed loop, console and engine sniffer, USB access to the SD card, multiple tunes (cEFI's docs/FEATURES.md) |
| Licence | GPL v3 with additional terms | MIT |
| CI | yes | none in the repository |

## Checked here
- **Pin map:** all 53 assignments in cEFI's `board.h` (19 outputs, the driver enable, every input, the 10 analog
  channels and knock, SD card, CAN, the wideband link, the LEDs) match this repository's daughterboard netlist
  (`scripts/design.py`, rev 0.14): 0 wrong.
- **The ordered rev 0.9 board (the one in the car):** 47 of the 53 match its own schematic. The other six are what
  rev 0.9 does not have: flex fuel and nitrous (PC6 / PC7 were the AUX UART until rev 0.10) and the SD card. cEFI
  leaves flex and nitrous off by default; SD logging is on by default and should be turned off on rev 0.9.
- **Tests:** `./build.sh test`: 275,306 engine checks and 157 tune-importer checks, all passing, but only after one
  warning was made non-fatal (next section).
- **Firmware build:** `./build.sh fw` builds for miata-ecus without errors.

## Issues found in cEFI
1. **The host tests do not build with gcc 13.3** (Ubuntu 24.04): `-Werror` turns a "may be used uninitialized"
   warning into an error at `src/core/ce_trigtab.c:127` (`win_fits`). It is a false positive while every trigger
   shape's window is at least 1, but `acquire()` calls `win_fits` without checking that (`ce_trigtab_anchors()`
   does), so a shape with a zero window would read an uninitialized value. Check `win >= 1` in `acquire()` too.
2. **No CI.** Nothing runs the tests on a push; issue 1 is the kind of thing CI on a second compiler catches.
3. **Stored tune and firmware updates:** the tune page has explicit, tested offsets, so a firmware that only adds
   fields reads an older tune. There is no layout version, though: a field that moves is not noticed unless its
   value is out of limits. A tune that is missing or fails its checks falls back to the factory tune, not to the
   car's year preset, so the car needs its year pressed again.
4. **The wideband image is not built in by default:** without `WBO_IMAGE` the firmware builds with an empty image, so
   "Flash the wideband controller" has nothing to send. A miata-ecus build has to pass this repository's
   `miata_wbo_f103.bin`.
5. **Sensor heater:** cEFI allows the wideband heater whenever the engine turns (rpm above 0). Compare with rusEFI's
   rule before a sensor is heated by it.

## What switching would change here
Everything in this repository that is written against rusEFI: `firmware/board/` (board code, `.ini` buttons, unit
tests), `firmware/tools/board_checks.py` and `check_pins.py` (they read the rusEFI board code),
`firmware/sim/run_ecu.py` and the Renode bench (they probe a rusEFI ELF), `.github/workflows/firmware.yaml` and
`sim.yaml`, and the firmware sections of `firmware/README.md`, `INSTALL.md`, `BUILD.md` and `VERIFICATION.md`. The
hardware, the wideband firmware (`firmware/wideband`) and the board files do not change.

## When to switch
1. cEFI's milestone M0: the trigger stimulator on a bench, then this board on the bench (USB, tune storage, ADC
   readings, both triggers, every output, wideband over CAN).
2. The 1996-97 car on cEFI, with the rusEFI tune converted by `msq2cefi`, timing checked with a light, fuel with the
   wideband; rusEFI stays one DFU flash away.
3. Issues 1-5 above fixed, CI on the cEFI repository.
4. Then port this repository's checks to it: `check_pins.py` against `board.h` (the check used for this note), the
   year presets against `board_checks.py`'s per-year pin table, and the firmware CI.
