# Outputs, all five years

**Nothing found that would hold a coil on, open an injector or run the pump during reset, a blank processor, flashing or the rail coming up or down.** That rests on the circuit and data sheets; the drivers' behaviour below 4.5 V is not specified by the makers, so it needs one scope check.

| # | Severity | Years | What happens | Evidence | Smallest fix | Confidence |
|---|---|---|---|---|---|---|
| 1 | FIX | 1989-93, 1994-95, 2003-05 | A negative spike on the START wire (1C) or ignition wire (4S) breaks D8 down. D8 is rated 40 V reverse and VIGN_IN has no clamp (only D8 and R13 on it). If D8 fails short: on 1989-95 the board feeds 12 V through D7 into the starter circuit with no fuse in the way; on 2003-05 it feeds the ignition wire from the relay the ECU itself holds, so the engine may not stop with the key. | Net list, all years. Simulated ISO 7637-2 pulse 1 (-75 to -100 V, 10 ohm, 2 ms): 41-51 V, 4-7 A, 50-130 mJ into D8. The B5819W sheet gives no avalanche rating. The size of the real spike in the car is not known; D8 failing short is assumed. | D8: a 1 A diode rated 200 V or more. A 200 V Schottky needs an SMA pad; a 1 A silicon diode in SOD-123 loses about 0.5 V more. | High that D8 is over its rating in the standard test; medium that a car does it |
| 2 | **Corrected 2026-12-30: leave both fitted** (1993 California cars need them; R239 off on other automatics). Was: FIX (before any parts order) | 1989-93 | R238 and R239 must stay empty (README: "never fit R39 on an automatic"), but the board file gives both an order code and no "do not fit" mark. Fitted, injector driver 4 pulses the automatic's control unit on 2Z. | Read from the board file: LCSC C17477, DNP false, excluded-from-BOM false. Firmware pulses INJ4 on this year. | Set "do not populate" on both. Do the same for R220, R237, R243, D206 (options, no order code). | High |
| 3 | FIX | 1989-93 | Clamp diodes D46 / D47 (two injectors each) overheat if the injectors are 20 mH: 128-134 C above the air in the case at a steady 7200 rpm, limit 150 C. At 8 mH: 48-49 C. At a steady 4000 rpm: 68-71 C (20 mH). | Energy simulated (19-20 mJ a pulse, 2.35 W); heat map from the real copper. Each clamp's cathode has only a 3 mm track now. | In the power-copper pass, give each INJn_CL and its VBAT_IN side copper on both outer layers, about 7 x 14 mm with vias: falls to about 110 C. More area does not help. **Measure the injector inductance**: it decides this. | Medium |
| 4 | WATCH | all | Coils start charging 0.11 to 0.24 ms late: the new NCV8402AD pull-downs let go slowly. That is 3-6 % of a 4 ms dwell and it moves with temperature. The spark edge is not delayed (0.5-3 us; 20-28 us only if the igniter input holds 10 nF). | Simulated. My model misses two of the four sheet times (rise 31 against 67 us, delay 34 against 16). | None; scope it, then set dwell. | Medium |
| 5 | WATCH | all, worst 1989-93 | In a 24 V jump start or a 35 V load dump the injector drivers, not the clamps, take the turn-off energy: 24 V up to 52 mJ (single) or 102 mJ (paired); 35 V up to 148 / 283 mJ. ST's curve for one pulse at 150 C allows about 137 / 109 mJ. | Simulated at 20 mH and the lowest driver clamp; with 8 mH: 45 / 87 mJ at 35 V. | None now; same inductance measurement. | Medium |
| 6 | WATCH | 2003-05 | The main relay shares package Q10 with the A/C relay. If the A/C wire is shorted to 12 V, that half cycles at its temperature limit (about 1.5 W) and could switch the main relay off: engine stops. | Net list; heat coupling inside the package is not published. | Move the channels one place: (FP, MAINRLY) (AC, FAN) (CEL, TACH) (LS7, empty). No extra part. | Low that it happens |
| 7 | WATCH | all | The drivers Q1-Q8 have one ground via within 1 mm of the source pad, plus the top pour, and carry up to 12 A for milliseconds in a short. | Counted in all five board files. | Four or more vias at each source pad in the power-copper pass. | High on the count |

## Start-up, reset, flashing, key-off
| State | Injectors, valves, relays, pump, tach | Ignition | Lamp |
|---|---|---|---|
| Reset, or blank processor | Off: R71 pulls the enable of U11 / U12 to their own +5 V; every gate has 10k to ground | Low: RN1 10k on each control line, TC4427 low, pull-down on, 3.3k to ground | Off (RN3) |
| Flashing over USB (ST's built-in loader) | Off. Loader version 9 uses the enable pin PA8 as an open-drain I2C clock and only releases it. PB5 is pulled up, PB6 / PB7 float: they are behind the closed shifters | Loader does not touch PE0, PE1, PB8, PB9 (AN2606, pages 166-174) | Off |
| +5 V rising or falling | U11, U12 and U13 all run from +5 V alone, so "one supply and not the other" no longer exists. The 3.3 V rail is made from +5 V | 0.00 V on the coil wire when the TC4427 follows its block diagram | Off |
| Power from USB only | Shifters at about 4.7 V, enable high: off | Low | Off |
| Reset in the middle of a dwell | Off | The coil fires at once, early by up to the dwell. True of any ECU without a hold circuit | |
| Key-off with 6 A of loads on | VBAT_IN goes to -0.9 V, no spike | | |

**Bound for the unspecified range:** if the TC4427 output were stuck high below 4.5 V *and* the 74HCT04 gave nothing below 4.5 V, the coil wire could reach 4.1 V for 1.7 ms at power-up and 13 ms on a 20 ms fall. If the 74HCT04 works from 2 V: 2.2 V for 0.7 ms and 2.0 V for 4.6 ms. The TC4427 block diagram says neither happens. **Check on the first board: scope OUT_IGN1 and +5 V at key-on and key-off.**

## Checked and fine (worst case)
- **Injector turn-off at 14.8 V, hot clamp, lowest driver clamp:** drain 34.6 V single, 35.4 V paired; the driver takes nothing. At 16 V paired: 36.5 V, 0.06 mJ in the driver.
- **Closing time:** 0.3 ms (8 mH) to 0.9 ms (20 mH).
- **Flyback into the battery net:** 17.2 V peak at 16 V supply, with 2 uH of harness assumed.
- **Injectors on 1994-2005:** clamps 0.6 W each, 44-52 C above case air at 7200 rpm and 20 mH. Drivers 29-33 C above.
- **Drivers alone:** 23 C/W junction to case air for Q1; about 81-84 C/W for the relay drivers (50 of it assumed).
- **Shorts to battery:** VND7NV04 limits at 6-12 A and shuts down within milliseconds, then averages about 0.3 A. NCV8402AD averages about 0.1 A, 0.5-0.6 A rms. The tracks carry that. An ignition wire on 12 V is blocked by D31-D34.
- **Gate drive:** with +5 V at 4.5 V the gates get about 4.3 V. ST's curve at 3.5 V is still 108 mohm typical at 150 C; the guarantee is at 5 V only.
- **Lamp gate:** 3.2 V from the processor. Typical curve gives about 2 A at 3 V; no guaranteed figure.
- **Ignition high level:** 3.6 V into a heavy input (220 ohm and two junctions), 4.5-4.6 V into a light one. 3.2 V with +5 V at 4.5 V. The real igniter inputs are unknown (known item IGN-02).
- **Pins of U6, U7, U11-U13, Q1-Q12, Q16, Q17, RN1-RN8 and the processor** agree with the data sheets and `miata_pins.h`. Parts and nets of the daughterboard half are the same on all five boards.
- **Harness, 1996-2005:** every output pin agrees with `research/pinouts_9605.json`. **1989-95:** agrees with the factory-diagram notes in `review/2026-11/kb/pinouts`. The early fan is on 1R.
- **Wires with no driver:** 1996-97 4Z; 1999-2000 1Q, 3L, 3T-3V and others; 2001-05 2N, 3C, 3J, 3P, 3U and others. On Mazdaspeed cars 4R is a sensor input and 4D feeds the wastegate valve: this board drives them as the cam valve, so it does not suit those cars.

## Basis and limits
- **Measured from the files:** nets, tracks, vias, order codes. **Simulated:** energies, ramps, spikes, shorts, heat. **Data sheets:** ST VND7NV04 (Doc 7383 rev 4, tables 2-4, 7, figures 11, 32, 46), onsemi NCV8402D rev 3 (pages 2-7), Microchip TC4427 (DS20001422G, pages 2-4), Nexperia 74HCT245, Littelfuse 1.5SMC, ST AN2606.
- **Assumed:** injectors 12 ohm / 20 mH and 13.8 ohm / 8 mH, igniter inputs, solenoid values, 10 W/m2K cooling on both faces, the NCV8402AD's thermal network.
- **Model checks:** clamp charge and energy within 1 % of the hand formula; driver clamp energy 81.3 against 82.2 mJ. The heat model gives 54 C/W where makers quote 40-50, so it errs warm. The short-circuit model is half of ST's curve at 1 ms, so real first shutdowns come sooner than it says.
- **Not Monte Carlo:** corners only.
- **Not checked:** real igniter or coil behaviour, radiated noise, ground bounce into the sensor inputs, rusEFI's own source (not in this checkout; only the board code was read), the watchdog, the 2001-05 cam valve or idle valve fuses when hot (known, OUT-22).

Scripts: `inj.py`, `ign.py`, `vign.py`, `short.py`, `keyoff.py`, `therm.py`, `therm2.py`, `geom.py`; results in the matching `.txt`. Downloaded sheets in `dl/`.
