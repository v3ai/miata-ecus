**Only a 1996-97 car has ever run on this firmware,** and that was an earlier build of it (`3f1ff59`, November 2026, on a rev 0.9
daughterboard). This build has not run in any car. The other years (1989-93, 1994-95, 1999-2000, 2001-02, 2003-05) have
run only in simulation. Do [First start](https://github.com/v3ai/miata-ecus/blob/main/firmware/README.md#first-start)
before you start the engine.

One firmware for every daughterboard from rev 0.9 on, and for all motherboards. You pick the model year in TunerStudio.

## If you are updating a board that already has a tune
1. **Save your tune in TunerStudio first,** and load this release's `.ini` into the project.
2. **2001-02 cars: press the 2001-02 button again after updating** (Popular Vehicles), if the car was set up with older firmware.
   That firmware stored the car as a 2003-05. When the settings are reset it then comes back as a 2003-05, reads "key off"
   on a wire the car doesn't have, and gets no fuel or spark. The button loads that year's defaults, so put your own
   changes back afterwards.
3. **Make the first Burn after an update with the key held on,** engine stopped, and leave it on for ten seconds. Then
   turn the key off and on, and **check the year** (Engine type). If power is cut during that Burn, older firmware could
   come back as a 1989-93, the wrong setup for any other car. This release keeps the year in that case, but check it.
4. **If you press a year button again,** two defaults differ from the November 2026 builds:
   - every year: the air-temperature curve is the stock Mazda sensor's. With a GM sensor fitted, enter -20 °C 28146 Ω, 40 °C 1443 Ω,
     100 °C 175.3 Ω;
   - 1989-93: the fuel pump is back on its own output, for a car with its airflow meter plugged in. With the meter taken out and the pump
     on the BOOST output, set that again ([how](https://github.com/v3ai/miata-ecus/blob/main/INSTALL.md#taking-the-airflow-meter-out-optional)).

## New in this release
- 2001-02 has its own engine type (TunerStudio shows `UNUSED42`; leave it), so a settings reset keeps the year.
- An ignition output taken out of the tune is held off. Before, its coil could in the worst case stay charged until the next restart.
- A first Burn cut short after an update no longer turns the car into a 1989-93.
- The stock Mazda air-temperature sensor is the default on every year.

The on-board wideband's firmware is the one build `3f1ff59` carried (2026-11-20): if you flashed it from that build, there is no need to do it again.

## Files
| File | For |
|---|---|
| `rusefi_miata-ecu.bin` / `.dfu` / `.hex` | The first flash over USB, in ST's DFU mode: bootloader and firmware in one image, at 0x08000000 ([how](https://github.com/v3ai/miata-ecus/blob/main/firmware/README.md#flashing-the-main-mcu-usb-c)). |
| `rusefi_bundle_miata-ecu.zip` | The rusEFI console with this firmware and the `.ini`. Later updates: the console's update button |
| `rusefi_miata-ecu.ini` | The TunerStudio definition. It fits this release only |
| `SHA256SUMS` | Checksums of the files above |

The firmware includes [rusEFI](https://github.com/rusefi/rusefi) and is licensed under the GPL-3.0.
