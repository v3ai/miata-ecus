# Inputs: verification of the five combined boards

**No STOP. Three things to fix, all with part values or firmware.** Nothing was measured on a real board. The daughterboard half of the circuit is identical in all five net lists (compared by script).

| Severity | Years | What happens | Evidence | Smallest fix | Confidence |
|---|---|---|---|---|---|
| **FIX 1** | all; matters most for the 1989-93 kit | **The throttle input loads the sensor too much.** The wiper must supply up to 0.32 mA; Bosch allows 0.018 mA. The reading is 5 to 7 % low, and 1 kohm of dirty contact shifts it another 5.7 % | Bosch sheet p. 8 ("Permissible wiper current <= 18 uA"; pot 2 k, wiper resistor 710-1380 ohm). R27 5.6k + R28 10k in every net list | **R27 = 100k (C25803, already used), R28 = 180k (C22827), and take AN_TPS off D19 pin 1.** C36 stays. Wiper 17.9 uA, dirty-contact effect 0.4 %. Divider ratio 1.556 against the firmware's 1.560, so no firmware change. **Do not change only the resistors:** the BAT54C's hot leakage would then add 12 % (typical, 85 C) | high |
| **FIX 2** | all | **With a hot board the engine reads cooler and the battery higher than they are.** Clamp diodes BAT54C leak from 3.3 V into the sensor lines. At 85 C, 100 C coolant reads 4 C low with typical diodes and up to 15 C low with the worst; battery +0.2 V typical, +0.8 V worst. At 25 C there is no effect | onsemi BAT54CL fig. 3: 6 uA typical at 85 C; worst = 4 x (sheet max / typical at 25 C, my scaling). `adc.py`, one point checked in ngspice | **D19, D22, D24, D26, D38: BAT54C to BAS40-05** (C85391 or C134359, same SOT-23 and pins). Coolant error 0.2 C typical, 1.8 C worst. Leave D30 as BAT54C | high on the effect, medium on the worst figure |
| **FIX 3** (firmware) | 1999-2005 | **Coolant reads about 3 C low at 80 C and 5 C low at 97 C, before FIX 2's error.** The NB preset uses rusEFI's general sensor curve, not Mazda's | `setMiataNbCommon()` calls `setCommonNTCSensorParameters`. Mazda: 287-349 ohm at 80 C, which reads 74 to 80 C. Above 80 C extrapolated | In that function: `setAtSensor(&engineConfiguration->clt, -20, 16150, 40, 1150, 80, 330)`, as rusEFI has for the NA | high at 80 C, medium above |
| WATCH | all | **MAP can be 17 kPa off** (30 kPa at idle may read 13 to 47). The sensor alone is +-17.5 kPa; our electronics add up to 5 kPa at 30 kPa and 10 at 100 | NXP sheet: 2.5 % of span. Known | Compare with a barometer at key-on and correct the sensor's offset in the tune. The firmware also uses 1.560 for a divider that is 1.574 (-1.2 kPa at 100): set the end points to 0.198 V and 4.657 V | high |
| WATCH | all | **Stock narrowband sensors read low:** 0.90 V reads 0.68 V behind 5 kohm, 0.55 V behind 10 kohm | 15.6k load (R39-R42). No preset uses these inputs | Do not use them for fuelling. If wanted: same change as FIX 1 | high |
| WATCH | 1989-93 automatic | 2L is now joined to the throttle signal. If an automatic has a full-throttle contact on 2L, the reading drops to 0 at full throttle | HARNESS joins 2L and 2M; Mazda's table shows 2L as that contact on manuals. No source for automatics | Meter 2L on an automatic, or make the 2L link removable | low |
| **Settled 2026-12-29** | 2001-05 | Clutch switch polarity: Mazda's 2003 and 2005 terminal tables both give battery voltage with the pedal up and below 1.0 V pressed, and the switch goes to ground in the 2003 diagram. The firmware's setting is right | Mazda 2003, 2005; the project note that said the opposite was wrong and is corrected | None | high |
| WATCH | all | A/C and clutch wires must fall below 2.5 V to be a sure "low"; Mazda's tables only promise "< 2.5 V" | 5.1k pull-up, 22k/10k, VIL 0.3 VDD | Measure the A/C wire with A/C on | medium |
| WATCH | all | CAN_H shorted to 12 V: R201 (0603, 0.1 W) takes 1.2 W during each dominant bit, 0.12 W average at 10 % duty | 100 mA driver limit assumed | 1206 part at the next layout change | medium |

**VR inputs (J2-19 to J2-22): dead.** All four nets have only the J2 hole on them, in every year; there is no VR circuit left. J2-22 does not matter: no Miata crank or cam signal used here is magnetic. Remove the names.

## Checked and fine
Marked: (S) simulated in ngspice, (C) calculated from the net lists, (D) data sheet.

**Crank and cam (S), 300 random builds, both temperatures, thresholds spread over ST's limits (0.3 / 0.7 VDD)**
- Model check: RC discharge 6.42 us, by hand 6.38 us.
- Pin when high at least 1.06 x VDD (0.7 needed), when low at most 0.64 V or 0.19 x VDD (0.3 allowed), with 20 to 120 ohm in the sensor. Highest pin voltage 3.59 V.

| Edge delay | 50 rpm | 900 | 3000 | 7200 | 9000 |
|---|---|---|---|---|---|
| falling, average (worst) | 0.002 (0.004) | 0.03 (0.06) | 0.11 (0.21) | 0.27 (0.51) | 0.33 (0.64) degrees |
| rising, average (worst) | 0.001 (0.002) | 0.02 (0.04) | 0.07 (0.12) | 0.17 (0.29) | 0.22 (0.36) degrees |

- The delay is nearly constant for one board (6.2 us and 4.0 us), so the timing-light setting removes it at one speed; the narrowest pulse (NB notch, 65 us at 9000 rpm) passes.
- Ignition noise: 240 sparks at random moments (300 V coil swing through 20 or 50 pF, 0.5 to 3 V ground ring at 500 kHz): **no extra edge**, worst shift 0.83 us = 0.05 degrees at 9000. Noise shapes are my assumption.
- A steady-low line needs a ground bump of 15 V for 0.5 us, 4.8 V for 2 us, 2.6 V for 5 us or 1.6 V for 20 us to make a false edge.
- Cranking: with +5 V dipped to 4.5, 3.5, 3.0 and 2.5 V the idle-high pin stays above VDD. No false edge comes from the pull-up. What a sensor itself does at 6 V is unknown.

**Analog errors, electronics only (C), 95 % of 200,000 random builds**

| Input | Board 25 C | Board 85 C, as drawn |
|---|---|---|
| Coolant / air at 20 C | 1.4 C | 2.6 C |
| at 100 C | 1.4 C | 5.6 C |
| Battery at 14.4 V | 0.36 V | 0.60 V |
| Throttle at half, after FIX 1 | 48.4 to 51.1 % | 47.7 to 51.9 % |

- Most of the 25 C error is the 5 V rail against the 3.3 V reference (2 % and 3 %, D). ADC sampling is not a problem: each sample takes 1.3 mV at most from the 10 nF, and the average load is under 1 mV on 5.6k/10k and 3 to 8 mV on the new throttle divider.
- Rail to ADC pins: every channel stays inside 3.3 V for a 0 to 5 V signal.

**Pull-ups against the original sensors**
- Crank/cam 1k to 5 V (4.7 mA): right type for the open-collector 1989-97 sensor and the 1999-2005 Hall sensors, which show 0 and 5 V in Mazda's tables. Sensor sink ratings are not published: check that "low" at the harness pin is below 0.8 V.
- Coolant and air 2.7k: fits the 2.2-2.7 kohm (20 C) sensors of every year; the firmware uses the right bias (2.30k, 4.26 V).
- Speed, A/C, clutch to 12 V: right direction. They read high above 6.8 V battery by ST's design limit, 9.0 V by the tested limit, so they may read "low" while cranking. Harmless.
- Harness pins of every input checked against the pinout notes for 1994-2005 and the 1990 table: match.

**Faults (C)**, solver class from `board_checks.py`, fed with the new net lists: 16 or 17 wires a year, shorted to ground, 14.4 V, 24 V and open, ECU on and off (`faults.txt` lists every case for 1989-93 and 2001-05, and for the other years only cases over a limit; all five were solved).
- **No processor pin above 3.64 V** (4.0 V allowed on PA4), none negative. At most 5.7 mA goes into 3.3 V with the ECU on, far below its load.
- ECU off, wire on 24 V: pin 0.8 V at most, 3.3 V lifted to 0.42 V. The board does not wake up.
- Resistors within rating at 14.4 V in every case (worst 74 of 125 mW). At 24 V these go over: R33/R36 180 of 100 mW, R228 (1989-93) 205 of 125, R220-R222 123, R61/R63 107. Only for a short during a jump start: acceptable.
- 1N closed to ground (idle contact, 1989-93): R228 93 of 125 mW, for ever. Fine.
- A sensor wire on 14.4 V can lift the shared sensor 5 V: coolant or throttle to 6.2 V, on 1989-93 the airflow wire to 8.4 V and 1N to 10 V, so the other sensors read wrong. No damage. MAP, crank and cam are not on that supply.
- After FIX 1, a throttle wire on 24 V pushes 0.2 mA into PA4; ST allows 5 mA (D, tables 12 and 47). The pin's own diode then does the clamping; that case is by hand, not simulated.

**Others:** knock gain 3.2, clips at +-0.50 V at the sensor, blocks DC, 5 to 9 mA for 0.3 ms if shorted to battery (relies on the amplifier's own input diodes). Flex 15 us delay on 1000 to 5000 us pulses. SD, USB-C, CAN, BOOT0, BOOT1 and reset wiring checked pin by pin: right.

## Not checked
- Real sensor output strength, sensor behaviour at 6 V, real noise. No track-level crosstalk; the routing is not final.
- Knock level against a real engine. SD and USB signal quality. LMV321 input diodes and the CAN current limit are from memory.
- Speed-wire level: Mazda gives "1 or 7 V stopped" (1994); 7 V gives 2.19 V at the pin, above the design limit (1.79) but under the tested one (2.31). See if speed reads on the first car.

## Files
`hall.py/.txt` crank and cam, `adc.py/.txt` error budgets, `faults.py/.txt` faults (`faults_fix.txt`: new throttle resistors, clamp still fitted), `misc.py/.txt` switches, CAN, knock, diode comparison, `nl.py` reads the net lists.
