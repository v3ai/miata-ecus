# Simulation and verification of the combined boards, 2026-12-29

Six checks on the five boards with the 60 mm daughterboard part, starting from the parts and connections in the board files. Everything is simulated,
calculated or read from data sheets: **nothing has been measured on hardware.** The MAP sensor and the two
buttons, then the daughterboard part and its power copper, moved or changed after these checks; the design rules and netlists were run again, the simulations were not. Details: [supply](supply.md), [outputs](outputs.md), [inputs](inputs.md),
[wideband](wideband.md), [copper, heat, manufacturing](copper.md), [temperatures (newer)](temperature.md), [parts, pins, harness](parts.md).

## Must be fixed before a board is built
| | Years | Problem | Fix |
|---|---|---|---|
| 1 | all | The wideband heater's 2 to 3 A runs through 0.15 mm tracks and one via (HTR_GND, LSU_HTR_N at Q101) | **Done 2026-12-29:** pours of 3 mm and more, five vias |
| 2 | all | A severe spike on the 12 V wire (ISO 7637-2 pulse 2a, +112 V) puts 55 to 82 V on U2, limit 44 V. At +50 V two calculations differ: 38 and 45 V | 100 uF 50 V electrolytic from +12V_F to ground at U2, for example C2983307: 30 to 34 V. 47 V with a very cold capacitor and today's D6 |
| 3 | all | U14 (sensor 5 V, TLS115B0EJ) is out of stock at JLCPCB | Buy elsewhere, or make the footprint take TPS7B4253QDDARQ1 (C129339) as well |
| 4 | 1989-93 | R228, the kit throttle sensor's supply, would not be fitted. **Corrected 2026-12-30:** R238 and R239 are right as fitted, 1993 California cars need them; only automatics that are not from California must have R239 taken off | Code C17590 on R228; a line about R239 in the installation guide |

## Should be fixed
| | Years | Problem | Fix |
|---|---|---|---|
| 5 | all | F201 (5 A hold, 10 A trip) may never trip on a 5 to 10 A fault; the plug's contacts are rated 3 A | 2920L330/33GR, C19078757 (3.3 A hold, 5.5 A trip), same pads. Measure a hot warm-up |
| 6 | all | D6 carries a battery surge through one via; a load dump without a limit in the alternator also overheats it | Six more ground vias and a wide battery pour: **done 2026-12-29**. Open: SM8S28A (C2990539) if there is room |
| 7 | 1989-95, 2001-05 | D8 (40 V) can fail short from a spike on the START / ignition wire | 1N4007W, C3018540 |
| 8 | all | Q1 to Q8 have one ground via each; Q2 and Q4 depend on it alone | 4 or more each; join Q4's ground to Q3's |
| 9 | all | Throttle input loads the sensor (0.32 mA, Bosch allows 0.018) and reads 5 to 7 % low | R27 100k, R28 180k, AN_TPS off D19 pin 1. PA4 has its own clamp |
| 10 | all | Clamp diodes leak when hot: at 85 C, 100 C coolant reads 4 C low, 15 C at worst | D19, D22, D24, D26, D38: BAS40-05, C85391 |
| 11 | all | C61 is about 0.5 to 0.66 uF in use, U14 needs 0.7 | 10 uF, C15850 |
| 12 | all | D201, D202, D205 (40 V) see more in a load dump | SS36, C7420367 |
| 13 | 1989-93 | D46, D47 carry two injectors each: over 150 C at a steady 7200 rpm if the injectors are 20 mH, fine at 8 mH | Copper added 2026-12-29. New calculation with a hot coil and the closed case: 129 C at 20 mH and 40 C air, inside the limit; 211 C in the worst case ([temperatures](temperature.md)). Measure an injector, then decide on one pulse per cycle ([TODO](../../../../TODO.md)) |
| 14 | all | R220, R237, R243, D206, JP206 are optional but not marked | "Do not fit" |
| 15 | all | Found 2026-12-30: R7 (1 ohm, 0603) takes a pulse of about 20 to 95 W for some 10 us each time the main relay closes (calculated); another maker's chart allows an 0603 about 10 W for repeated pulses. If it opens, only the damping of the 12 V filter is lost | With item 2: drop R7 and C16 if the 100 uF goes in and the spike calculation still passes, else a pulse-rated 2512 |

**Firmware:** MAP scale 0.1982 / 4.657 V (reads 1.2 % low now); Mazda's coolant curve for 1999-2005; each board's own default year; heater ramp stops when
the sensor stays cold; VR1 / VR2 out of the pin list; dwell from a scope (coil charging starts 0.11 to 0.24 ms late).

## Measure
- **On a car:** 2L on a 1989-93 automatic at full throttle. **Settled on paper 2026-12-30:** the A/C request (1K, 1P, 4F) and clutch (1L, 3I, 4I) wires go to ground when on, by Mazda's 1996, 2000, 2002 and 2005 tables, as the firmware has it.
- **Parts:** inductance of a stock injector; pin order of one AEM harness.
- **First board:** ignition outputs at key-on and key-off, 5 V under a load step, both processors' temperature (95 to 105 C calculated at 70 C air and full load,
  limit 105 C; more on 1989-93), the heater fuse hot, knock thresholds.

## At the final routing
USB as a pair; swap C13 and C14; three fiducials; print lines 0.15 mm; C22, C63, C68 in a 105 C or better type; main relay and A/C relay on separate driver chips.

## What held up
- No shorts or opens in the copper, no wrong pin or reversed diode; harness wires agree with the notes for every year.
- No coil, injector or pump comes on in reset, with a blank processor or during power-up. The ignition driver is not specified below 4.5 V.
- Crank and cam edges within 0.64 degrees at 9000 rpm. Each harness wire on ground, 14.4 V, 24 V or open keeps the processor's pins inside their limits.
- Jump start at 24 V; reversed battery (D6 may be lost); USB with the car off.
- One unbroken ground plane; grounds differ by 1.1 mV at most. The 60 mm part is at most 2 C warmer than the 70.5 mm one.
- The wideband circuit agrees with rusEFI's.
