# Track 1: power, outputs and ignition

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Power input, protection and supply rails (daughterboard)

- **PWR-01 A short of the harness 5 V (V5_EXT) also removes the crank and cam pull-ups.** The hall pull-ups (D35) hang
  off the same TLS115 as the TPS, sensor bias and J5-4; one chafed 5 V wire stalls the engine and it will not restart.
  Check: netlist, then bench (short J5-4 with a trigger simulator running). In the repo: VERIFICATION's safety table
  (row "Sensor 5 V shorted to ground") rates this short "OK" and does not mention the trigger. Raised in 1 of 3
  reviews.
  **State: OPEN** (2026-12-22): changed since the check below; check again in the next run. Daughterboard rev 0.16 feeds D35 from +5V, not V5_EXT
  (scripts/daughter_rev16.py), and the safety table names the trigger inputs.
  Before that, FAIL (2026-12-21, 7ea0412): still holds at this commit. scripts/design.py line 505: D35 BAT54A {'1':
  'V5_H1', '2': 'V5_H2', '3': 'V5_EXT'}, so both hall pull-ups (R 1k from V5_H1 / V5_H2, lines 446-448) are fed from
  U14's V5_EXT (line 500), the same rail as the harness TPS / sensor 5 V cavities (8993/9495 2K, 9697 3I, 9900 2I,
  0105 4L), J5-4, the CLT/IAT bias (line 394) and R35 (mb_common). Board copper agrees: D35 pad 3 = V5_EXT, pads 1/2 =
  /Inputs/V5_H1, V5_H2. VERIFICATION.md line 1487 still rates "Sensor 5 V shorted to ground | TLS115 is
  current-limited | OK" without naming the trigger inputs. The effect on a running engine (trigger simulator, J5-4
  shorted) has not been bench-tested.
- **PWR-02 Reverse battery: the crowbar current's path.** D6 shorts a reversed battery (about 200 A until the car's
  fuse blows) through the 12 V cavity, the VBAT_IN track, castellations and ground pins; the driver body diodes and
  D1/D2 carry 45 A. Nobody compared track or half-hole fusing with the fuse's I2t; VND7NV04 body-diode surge is not in
  its datasheet. In the repo: recorded as low risk, tracks not examined. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): track side computed, fuse side missing. The crowbar current leaves the car
  through the one VBAT_IN cavity (1B, 4B, 1B, 4AF) and the motherboard VBAT_IN track to JD1 pins 1-2, then D6
  (SMCJ30A: IFSM 200 A, 8.3 ms, Littelfuse SMCJ datasheet rev. 11/20/15 page 1) and the parallel D1/D2 path (SS34
  cathode on VBAT_IN, anode on OUT_IACV / OUT_VVT, mb_common.protection_parts) through the drivers' body diodes. ST
  VND7NV04 Doc ID 7383 Rev 4 Table 2 (page 7) gives only a DC reverse output current of -10.5 A, no surge rating.
  pcbnew query of miata_mb_9697.kicad_pcb: VBAT_IN is 1.2 mm track (176 mm on F.Cu, 22 mm on B.Cu, 6 vias, no pour); 1
  oz copper assumed (ORDERING.md names none for the motherboards). Onderdonk melting time for 0.042 mm2 at 200 A:
  about 3.7 ms (I2t about 150 A2s). Missing: which fuse feeds the ECU cavity on each year and its melting I2t (wiring
  diagram, fuse maker's sheet), and the real fault current; until those are known the comparison cannot be made. The
  other three motherboards were not queried.
- **PWR-03 Reverse voltage above 15 V through the injector clamp** (reversed charger or jump pack at 14.4-16 V): the
  1.5SMC16A breaks down from 15.2 V. Check: sim_inj_clamp at -16 V. In the repo: limit stated as 14.6 V; only a
  reversed 12 V battery is covered. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): desk reading: D6 (cathode VBAT_IN, anode GND, design.py line 210) is
  forward-biased by any reversed source and holds VBAT_IN about 1-3 V below ground (VF 3.5 V max at 100 A, SMCJ
  datasheet page 1), so a clamp TVS (anode VBAT_IN, cathode INJn_CL, line 377) sees far less than its 15.2 V minimum
  breakdown (1.5SMC16A row, Littelfuse 1.5SMC rev. 11/03/20 page 2) while D6 is intact. Only with D6 open, or VBAT_IN
  disconnected while the injector feed stays reversed, can 16 V reach the clamp path. No SPICE here. Measure: reversed
  16 V source, 10 A limit, on VBAT_IN and on an injector feed with a stock injector on OUT_INJ1; record VBAT_IN and
  the current in D46 (series shunt); then repeat with D6 lifted. Passes if D46 carries no current with D6 fitted and
  nothing on the module is damaged in either case.
- **PWR-04 Reverse battery puts about -2 V on PA1** through the battery-sense divider (sensed before D7) while the MCU
  is unpowered. Probably harmless; check the injected current. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): worst case bounded from the files and ST's ratings. R11 33k from VBAT_IN to
  AN_VBATT, R12 6.8k to ground (design.py lines 266-267). Even with D6 not conducting and VBAT_IN at -16 V, the
  current into PA1's ground-side protection is at most 16 V / 33k = 0.48 mA. ST DS8626 Rev 12 Table 12 (page 81):
  injected current on a five-volt-tolerant pin -5 / +0 mA, on any other pin +-5 mA; total +-25 mA. A tenth of the
  limit. With D6 conducting VBAT_IN sits only 1-3 V below ground and the current is under 0.1 mA.
- **PWR-05 One harness 12 V cavity carries everything** (1B, 4B, 1B, 4AF): logic, wideband heater (up to about 4 A
  cold), add-on 12 V and on NB the idle and VVT valve feeds: 5-8 A on a stock logic terminal. Terminal heating; the
  drop makes the battery reading low and move with heater duty (injector dead time, NB alternator target). Check: sum
  per year, terminal rating, drop on a car. In the repo: drop of 0.20-0.50 V recorded for older routing, not
  recomputed for rev 0.24; terminal rating and harness drop not examined. Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the single cavity is confirmed for every year (scripts/mb_*.py harness maps:
  VBAT_IN only on 1B for 1989-95 and 1999-2000, 4B for 1996-97, 4AF for 2001-05). Loads on it from the files:
  daughterboard logic through D7 and F1 (1.1 A hold), heater F1 (5 A hold; the repo's figures are 1 A warm, about 2 A
  rms in the warm-up ramp, about 4 A peaks), AUX F4 (1.1 A hold), R21/R22 pull-ups; NB1 adds the idle valve feed F2 (2
  A hold, 3O); NB2 adds F2 (2P) and F3 (4D) for the idle valve and oil control valve (1.3 A and 2.0 A at 100 % duty by
  the repo's load cases; the VVT PID is capped at 90 %, miata_board.cpp line 366). Sum on 2001-05, warm-up with valves
  high: about 0.6 + 2 + 1.1 + 1.3 + 1.8 = 6.8 A; warm idle about 2.5 A. The terminal's rating was not found (needs the
  harness terminal's maker sheet). Measure on each year, hot cabin, heater warming, NB valves at high duty, AUX load
  on: current in the cavity's wire (clamp meter) and voltage between the cavity at the ECU header and the main relay
  output, and the terminal temperature after 30 min. Passes if the drop stays under 0.2 V, the battery reading moves
  less than 0.1 V with heater duty, and the terminal rises less than 30 K above cabin air.
- **PWR-06 Load dump assumed suppressed to 35 V.** Miata alternators may have no central clamp (80-100 V for hundreds
  of ms): D6's energy is exceeded (fails short: fuse blows; or open: buck, TLS115, drivers exposed); above 36-40 V the
  drivers' own clamps conduct through the injectors (25 W each at 45 V). Check: D6 energy against the ISO pulse; scope
  a real alternator. In the repo: recorded as an assumption, open. Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): D6 is an SMCJ30A, 1500 W for a 10/1000 us pulse and 6.5 W continuous on an
  infinite heat sink (Littelfuse SMCJ rev. 11/20/15 page 1): an unsuppressed ISO 7637-2 pulse 5a of hundreds of ms is
  many times its energy, so the design does rest on the alternator's own suppression. Whether the Miata alternators
  have it is not in the repo. Measure on each year's car (or the alternator on a test rig): engine at 3000 rpm, 20 A
  electrical load, battery disconnected under charge; capture VBAT_IN at the ECU plug. Passes if the peak stays at or
  under 35 V (the design's assumption), for every year.
- **PWR-07 Sustained 31-36 V (failed regulator)** makes D6 conduct continuously, fail short and blow the EGI fuse:
  engine stops while driving. Decide whether that is the intended failure. In the repo: only "sustained 39 V unlikely"
  is recorded. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): needs the owner's decision; facts settled. D6 SMCJ30A: VR 30 V, VBR 33.3-36.8
  V at 1 mA, VC 48.4 V at 31 A, 6.5 W continuous on an infinite heat sink (Littelfuse SMCJ rev. 11/20/15, page 2 row
  SMCJ30A, page 1). So nothing conducts up to 33.3 V; from there a failed regulator with an alternator behind it
  drives D6 far past 6.5 W, and its datasheet names short as the typical failure mode: the ECU fuse blows and the
  engine stops. That is the item's sequence, with the threshold 33.3 V rather than 31 V. Whether that is the intended
  failure is a design decision (ACCEPTED with a reason, or a change); nobody has recorded one.
- **PWR-08 F1's 33 V rating against a 35 V dump while tripped.** In the repo: recorded "not verified", open. Raised in
  1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): F1 is a BHFUSE BSMD1812-110-33V: Vmax 33 V, Imax 40 A (BHFUSE BSMD1812
  series sheet, Revision 2025, page 1, the sheet LCSC hosts for C960026 of the same series). A tripped F1 sees a 35 V
  dump in full only if +12V behind it is near ground (an internal short); in that state the logic is dead, the engine
  stops and the alternator is not charging, so a dump at the same time needs a second fault. A trip caused by
  overvoltage (D12, SMAJ33A, VBR 36.7-40.6 V) leaves +12V near the clamp and F1 sees only the difference. Measure:
  +12V shorted to ground behind F1 until it trips, then an ISO 16750-2 test B pulse (Us* 35 V, 400 ms) on VBAT_IN;
  passes if F1 afterwards holds 1.1 A at 25 C and its resistance is within the sheet's R1max 0.25 Ohm.
- **PWR-09 Buck LMR14020 at 2.18 MHz (R8 10k) against its minimum on-time:** 64-96 ns at 24-36 V in. Pulse skipping,
  ripple or overshoot on +5V (which feeds the sensor trackers and the MAP sensor) in jump starts and dumps. Check:
  datasheet, bench at 24 and 36 V. In the repo: R8 called "fine" on frequency only. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): TI SNVSAA5B (rev. Dec 2024): t ON_MIN 75 ns at VIN 12 V, 1 A (page 6); Table
  6-1 (page 13): RT 10.5 kOhm = 2200 kHz, so R8 10k runs at about 2.2-2.3 MHz; Equation 6 (page 13) says the part
  skips pulses above fsw_max = (VOUT + VD) / (VIN + VD) / t ON_MIN. With 5 V + 0.5 V diode: fsw_max is 3.0 MHz at 24 V
  (no skipping in a jump start) but 2.0 MHz at 36 V; skipping starts near 31 V, so in a suppressed load dump the buck
  does skip. Measure +5V ripple and overshoot with a 0.5 A load at VIN 24, 31 and 36 V and through an ISO 16750-2 test
  B pulse; passes if +5V stays within 4.75-5.25 V (the MAP sensor's and TLS115 trackers' input) throughout.
- **PWR-10 Buck light-load pulse skipping lands in the AM band:** radio hiss with key on. Check: scope SW at light
  load, radio test. In the repo: not examined (EMC listed as not covered). Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the LMR14020 drops into sleep-mode bursts at light load (TI SNVSAA5B, 40 uA IQ
  in sleep mode, page 1); the board's +5V load and where bursts begin were not measured. Measure: scope BUCK_SW with
  the board at key-on idle current (no outputs on) and log the burst repetition rate; on the car, AM radio tuned
  across 530-1700 kHz with the ECU on and off. Passes if no burst frequency or harmonic falls in 0.53-1.7 MHz and the
  radio shows no new noise with the ECU on.
- **PWR-11 Input filter (L1 2.2 uH, C17/C18, R7/C16) against the buck's negative input impedance:** oscillation at low
  battery or cranking. Check: Middlebrook check with derated capacitance, bench step. In the repo: not examined.
  Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): desk estimate, no SPICE: L1 2.2 uH with C17 + C18 (2 x 10 uF 50 V X5R 1206)
  gives Z0 = sqrt(L / C) = 0.33 Ohm (0.40 Ohm with 30 % bias loss); R7 1 Ohm + C16 10 uF damp it. The buck's negative
  input impedance at 6 V and about 2.8 W in is V2 / P = 13 Ohm, some 20 times the damped filter's peak output
  impedance, so Middlebrook's criterion is met with a wide margin on paper. Measure: VIN stepped 13.5 -> 6 -> 13.5 V
  (ISO 16750-2 starting profile) with a 0.5 A load on +5V; scope +12V_F and +5V. Passes if neither rings for more than
  three cycles or oscillates at any steady input from 6 to 16 V.
- **PWR-12 Ceramic capacitors lose 40-60 % under DC bias** (C22/C23/C59 at 5 V, C17/C18 at 14 V): buck loop margin and
  ripple worse than the "about 30 uF effective" note. Check: makers' bias curves against TI's minimum output
  capacitance. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): the parts are known (C22 / C23 / C59 Samsung CL21A106KAYNNNE 10 uF 25 V X5R
  0805; C17 / C18 CL31A106KBHNNNE 10 uF 50 V X5R 1206; scripts/mpn.json), but Samsung's DC-bias curves for them were
  not obtained (the product pages need a browser), and TI SNVSAA5B gives the output capacitance only as a design
  example. Missing: the maker's bias curves at 5 V and 14 V, then the loop check against TI's output-capacitor
  equations.
- **PWR-13 Buck inductor FXL0530 land pattern never checked against the maker's drawing:** a dead board if it does not
  solder. In the repo: recorded in the earlier reviews (review/2026-11, review/2026-12), open. Raised in 1 of 3
  reviews.
  **State: OPEN** (2026-12-21, 7ea0412): LCSC's datasheet for C177247 is a 110-page cjiang catalogue whose pages are
  images (no text could be read here), so the FXL0530 land pattern was not checked against the KiCad footprint
  L_Sunlord_MWSA0503S (pads 1.9 x 2.5 mm, 4.1 mm apart, from the board file). Missing: the maker's recommended land
  pattern for FXL0530-2R2-M.
- **PWR-14 TLS115 output capacitors C25 / C61 are 1 uF 0603:** effective capacitance may fall below the regulator's
  stability minimum; an oscillating sensor 5 V gives noisy MAP, TPS and temperature readings. Check: datasheet window
  and bias curve. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): requirement settled, capacitor bias not. Infineon TLS115B0EJ datasheet Rev.
  1.14 (2024-12-27), Table 2 (P_3.2.2 / 3.2.3): C OUT >= 1 uF, ESR <= 5 Ohm, and footnote 1: the minimum applies "for
  a worst case capacitance tolerance of 30 %", so at least 0.7 uF effective. C25 / C61 are Samsung CL10A105KB8NNNC, 1
  uF 50 V X5R 0603 (mpn.json). (Same sheet page 6: pin 1 OUT, 3 GND, 5 ADJ, 7 EN, 8 IN, pad GND; design.py lines
  252-253 and 500-501 match.) Missing: Samsung's bias curve at 5 V and 85-125 C, to show 0.7 uF is kept.
- **PWR-15 TL431 (U15) SOT-23 pinout against the part actually bought (LCSC C23892).** Some makers swap reference and
  cathode. A swap either kills the board at power-up or silently disables the 3.56 V clamp that every input clamp
  relies on. Check: that maker's datasheet; first board, inject current into +3V3. In the repo: not in the pinout
  audit. Raised in 2 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): the part bought is TI TL431AIDBZR (LCSC C23892 product page, read 2026-12-21:
  maker "TI", MPN "TL431AIDBZR", SOT-23-3; scripts/mpn.json the same). TI SLVS543S (Aug 2004, rev. May 2024) page 4,
  Table 5-1 Pin Functions, TL431x DBZ column: CATHODE 1, REF 2, ANODE 3. scripts/design.py line 542: U15 {'1': 'SH_K',
  '2': 'SH_REF', '3': 'GND'} (cathode to the PNP base, REF to the 5.1k/12k divider, anode to ground). Board file
  (pcbnew query of boards/daughter/miata_ecu_daughter.kicad_pcb): U15 footprint SOT-23, pad 1 /Power/SH_K, pad 2
  /Power/SH_REF, pad 3 GND. The pinout matches; the first-board current-injection check is still worth doing at
  bring-up.
- **PWR-16 BCP53 (Q20) SOT-223 pinout** (1 B, 2 C, 3 E, tab C assumed): same failure modes. In the repo: not in the
  pinout audit. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): the part bought is Nexperia BCP53-16,115 (LCSC C85085 product page, read
  2026-12-21). Maker's data sheet as LCSC hosts it for C85085: NXP/Nexperia "BCP53; BCX53; BC53PA" product data sheet
  Rev. 9, 19 October 2011, page 2, Table 3 Pinning, SOT223: 1 base, 2 collector, 3 emitter, 4 collector.
  scripts/design.py line 543: Q20 {'1': 'SH_K', '2': 'GND', '3': '+3V3', '4': 'GND'}: base to the TL431 cathode (and
  R141 1k to +3V3), emitter to +3V3, collector and tab to ground, the right way round for a PNP shunt. Board file: Q20
  SOT-223, pad 1 /Power/SH_K, 2 GND, 3 +3V3, 4 (tab) GND.
- **PWR-17 Clamp threshold tolerance stack:** worst case 3.47-3.65 V against the LDO's highest output and the MCU's
  3.6 V limit. If the windows overlap, Q20 conducts in normal running (heat, rail sag). Check: worst cases over
  temperature. In the repo: only nominals used. Raised in 2 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): the two windows do not overlap, by the makers' limits. Clamp threshold V =
  Vref x (1 + R142 / R143) + Iref x R142 (design.py lines 545-547: R142 5.1k, R143 12k, both UNI-ROYAL 0603WAF 1 %,
  mpn.json). TI SLVS543S page 10 (TL431AI, SOT-23): Vref 2470-2520 mV at 25 C, VI(dev) over temperature 34 mV max,
  Iref 4 uA max plus 2.5 uA drift. Lowest threshold: 2.436 V x 1.4166 = 3.45 V. Highest: 2.554 V x 1.4336 + 6.5 uA x
  5.15k = 3.69 V. ST LDL1117 DocID030319 Rev 3 Table 4 (page 9): VOUT +-3 % over -40..125 C, load regulation 15 mV
  max, so +3V3 is at most 3.41 V: 40 mV below the lowest threshold, and the PNP also needs about 0.6 V across R141
  (0.6 mA, above the TL431's 0.4-0.7 mA Imin) before it conducts. Q20 stays off in normal running. Two limits remain:
  the upper corner (3.69 V) is above the MCU's 3.6 V operating maximum (DS8626 Rev 12 Table 14) though under its 4.0 V
  absolute maximum, and the TL431AI's limits hold only to 85 C ambient (see THM-03).
- **PWR-18 Q20 at 1.22 W in a 1 W package** when the trim-resistor wire is shorted to 24 V, on a board already 35-50 C
  above air. In the repo: recorded (rev 0.8 table, CHECK), open. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the dissipation the repo records is above the maker's published ratings, but
  that the part overheats is not shown. Nexperia/NXP BCP53 data sheet Rev. 9 (19 Oct 2011) Table 6 (page 4): Ptot 0.65
  W (standard footprint), 1.00 W (1 cm2 collector pad), 1.35 W (6 cm2), all at Tamb 25 C on single-sided FR4; Tj max
  150 C. VERIFICATION.md, the row "Fault current into +3V3": "Q20 sinks 341 mA, 1.22 W, above its 1 W rating until the
  fault clears" (RT shorted to 24 V; the figure is from the rev 0.8 simulation and was not re-run). The track rated
  this FAIL; the two further checks narrowed it. The published figures are for single-sided FR4, while Q20's tab sits
  on a ground pour tied to the inner ground planes of a 6-layer board, for which no figure is published. And the fault
  does not last: it needs a 24 V jump start on top of a shorted wire, and R108 (47 ohm, 1206) carries about 8.5 W in
  the same fault and opens (WB-09). Measure: on the first built module feed 0.35 A into +3V3 for 60 s with the board
  at about 60 C and read Q20's case temperature with a thermocouple; passes if the case stays under 125 C.
- **PWR-19 Clamp loop (TL431 + BCP53) stability with 2 x 100 uF on the rail:** oscillation when a fault makes it
  active. Check: SPICE with a real TL431 model or bench injection. In the repo: the simulation used a deliberately
  slow model, for the peak only. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): no SPICE in this run and the recorded simulation used a deliberately slow
  TL431 model. Measure: a current step of 0.1 A and 0.5 A (electronic load in reverse, or a resistor from +5V switched
  by a MOSFET) into +3V3 with C63 / C68 fitted; scope +3V3 and SH_K. Passes if +3V3 settles to the clamp level without
  sustained oscillation (ringing under 50 mV peak-to-peak after 100 us) and never exceeds 4.0 V.
- **PWR-20 microSD card on +3V3 in a fault:** the clamp holds 3.56 V and peaks at 3.93 V; cards are rated to 3.6 V. In
  the repo: only the MCUs' 4.0 V limit was checked. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): desk numbers only. The clamp lets +3V3 reach up to 3.69 V by tolerance
  (PWR-17) and the rev 0.8 simulation recorded a 3.93 V peak for a 1 A step (VERIFICATION.md line 581; not re-run).
  The card sits on +3V3 (design.py line 524, J4 pad 4). Missing: the card's absolute maximum supply voltage (SD
  Physical Layer specification or a card maker's sheet; only the 2.7-3.6 V operating range is commonly quoted),
  without which neither PASS nor FAIL can be written.
- **PWR-21 LDL1117 (U4) heat:** one SOT-223 feeds both MCUs, the SD card (peaks of several 100 mA), LEDs and CAN, and
  absorbs clamp current; the thermal model assumes 0.25 A. Check: measure +3V3 current while logging. In the repo: not
  examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the LDL1117 (U4, SOT-223, 1.2 A, Tj -40..125 C operating, ST DocID030319 Rev
  3 Table 2 page 8) drops 5 V to 3.3 V, so it dissipates 1.7 V x I(+3V3). Measure the +3V3 current (shunt in the 5 V
  feed to U4) while logging to the card at full rate with CAN and both MCUs running, and U4's tab temperature in the
  closed case at the hottest expected air. Passes if the current is at or under the thermal model's 0.25 A and the tab
  stays 20 K below 125 C.
- **PWR-22 LDL1117 with 2 x 100 uF (C63, C68):** stability range and slow +3V3 rise (wideband MCU's VDDA-VDD limit at
  power-up). The power-up simulation may leave these capacitors out (it uses about 17.5 uF). In the repo: simulated
  OK, evidence thin. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): ST LDL1117 DocID030319 Rev 3 section 6.2 (page 10) says the output capacitor
  must stay inside the stability plan of Figure 20 / 21 (page 14); those figures are graphs that could not be read
  here, so whether 2 x 100 uF X5R (C63, C68, Samsung CL31A107MQHNNNE) plus C27 / C70 lies inside the plan is not
  settled, and the power-up simulation was not re-run. Missing: the figure's capacitance / ESR limits.
- **PWR-23 Analog supply filter (FB1, C12) 8-9 mm from the MCU pin:** ADC noise. In the repo: recorded in TODO known
  faults, open. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the distance is confirmed: pcbnew query of the daughterboard: C12 pad 1
  (+3V3A) at x 144.22 mm and C11 pad 1 at x 144.22, U1 pads 21 / 22 (VREF+ / VDDA) at x 153.32: about 9.1 mm of track
  between the filter capacitors and the pins. Whether it costs accuracy is a measurement: a fixed 1.65 V source on
  AN_TPS and AN_MAP, 10,000 samples each with the board idle and again with injectors and coils switching at 6000 rpm
  equivalent. Passes if the rms noise is at or under 2 LSB in both cases.
- **PWR-24 Daughterboard fuse F1 (1.1 A resettable) hot:** it holds about half at 85 C and the board runs 35-56 C
  above air; cranking draws 0.45 A at 8 V plus SD writes. A trip resets the ECU during a hot restart. Check: derating
  table against measured current at 6 / 8 / 13.8 V. In the repo: partly recorded; hot-crank margin and current not
  measured. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): derating from the maker: BHFUSE BSMD1812 series sheet (Revision 2025,
  derating chart page) for BSMD1812-110: hold 1.10 A at 25 C, 0.92 A at 40 C, 0.71 A at 60 C, 0.66 A at 70 C, 0.52 A
  at 85 C; operating -40..+85 C. The repo's own figure is 0.45 A at 8 V while cranking (design.py line 220), plus each
  TLS115's output current drawn straight from +12V (design.py lines 253 and 501). Measure the current through F1 at 6,
  8 and 13.8 V with both sensor supplies loaded as on the car and the card writing, and F1's temperature in the closed
  case after a hot soak. Passes if the measured current is under 80 % of the hold current at the measured F1
  temperature.
- **PWR-25 Deep crank (below about 6 V): sensor 5 V drops out of regulation,** so MAP, TPS and temperatures read wrong
  exactly while cranking. Check: level III crank case for the readings; how the firmware uses MAP in cranking. In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the sensor supplies track +5V (U3 / U14 ADJ on +5V, design.py lines 252 and
  500), and the firmware converts CLT / IAT with a fixed supply value (firmware/board/miata_board.cpp lines 20-25,
  MIATA_TEMP_SUPPLY), so any sag of +5V shows up as a reading error. Measure: ISO 16750-2 starting profile, level III,
  on VBAT_IN with 2.5k / 1k test resistors in place of CLT / IAT and a fixed TPS / MAP voltage; log +5V, V5_EXT and
  the four readings. Passes if +5V stays within 4.75-5.25 V, or the readings move less than 2 C and 2 % during the
  dip.
- **PWR-26 +5V at 3.9 V in a level II crank pulse,** under the 4.5 V minimum of the ignition driver (TC4427) and the
  level shifter. In the repo: recorded (N13, "none needed"); never tested against a real igniter threshold. Raised in
  2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the parts' minimum supply is confirmed: Microchip TC4427 DS20001422G page 3:
  specified for 4.5 V <= VDD <= 18 V; TI SN74LVC4245A (SCAS375H) VCCA rated 4.5-5.5 V. The 3.9 V figure itself is from
  an older simulation (N13) and was not re-run. Measure +5V through an ISO 16750-2 level II starting pulse with the
  board at its normal load and a stock igniter (or coil) on OUT_IGN1 firing at 200 rpm crank speed. Passes if +5V
  stays at or above 4.5 V, or the igniter's primary current shows a full dwell on every event through the pulse.
- **PWR-27 1989-95: harness 1C (starter signal) feeds the ignition-sense / wake input.** If firmware treats it as "key
  on", it is only true while cranking (pump prime, ignition state). Check: what the firmware does with it per year. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): in the firmware: firmware/board/miata_board.cpp line 141 sets
  ignKeyAdcChannel = EFI_ADC_NONE for every year, and setIgnitionSense() (line 149) is called only at line 355, inside
  setMiataNb2() for 2003-05 (comment lines 145-148: "Not 1989-95: their 1C is the starter (START) signal"). So 1989-95
  never treat 1C as key-on; rusEFI there uses the battery voltage from the key-switched main relay on 1B. On the
  hardware side 1C only reaches +12V_IN through D8 (B5819W, design.py line 212), in parallel with 1B through D7: a
  second supply during cranking, nothing more.
- **PWR-28 2003-05: logic runs from IG1 (4S) through D8 until the main relay closes,** which waits for boot; after a
  fatal error at boot it never closes. Current on a sense-only wire; "key on, nothing works". Check: wiring diagram
  and 4S current. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the topology is confirmed: on 2001-05 VIGN_IN is 4S (scripts/mb_nb2.py line
  89: '4S': 'VIGN_IN') and feeds +12V_IN through D8 (design.py line 212), while 4AF (VBAT_IN) is live only once the
  main relay (OUT_MAINRLY on 3H, held by the firmware from 2003) closes. Measure on a 2003-05 car: current in the 4S
  wire with the key on and the main relay held open (BOOT held, or firmware halted), and the fuse and wire size of the
  4S circuit from Mazda's wiring diagram. Passes if the current is under half that fuse's rating and the ECU shows
  "key on, relay open" in a way the owner can see (CEL or LED).
- **PWR-29 24 V jump start: analog pins reach 3.6-3.9 V** (latent MCU damage). In the repo: recorded in TODO known
  faults, open. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): desk: in a 24 V jump start the dividers put 24 x 6.8 / 39.8 = 4.1 V on
  AN_VBATT / AN_VIGN before the BAT54WS clamps (D38 / D39), and the 5.6k / 10k sensor dividers 15.4 V before D19-D26
  (design.py lines 481-487, 536-537). The pins end up at +3V3 plus a Schottky drop, about 3.6-3.9 V with the shunt
  clamp holding +3V3 at up to 3.69 V (PWR-17). ST DS8626 Rev 12: "FT = 5 V tolerant except when in analog mode" (pin
  table note 5) and Table 11 (page 80): 4.0 V maximum on any other pin, so the margin is about 0.1 V. Measure every AN
  pin with 24 V on VBAT_IN and each sensor wire shorted to 24 V in turn. Passes if no pin exceeds 3.9 V.
- **PWR-30 TVS D6 / D12 wear from repeated clamping** over the car's life (eventual short: fuse, no start). In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): the clamps do not work in normal running: D6 starts at 33.3 V (SMCJ30A VBR
  min) and D12 at 36.7 V (SMAJ33A), both Littelfuse rev. 11/20/15 page 2, against a 14.4 V system; they conduct only
  in dumps, spikes and jump-start overshoot. Littelfuse gives no wear-out figure for repeated clamping (only the 0.01
  % duty pulse rating), so the life cannot be judged from the data sheets. Missing: a maker statement or a test of
  repeated pulses.
- **PWR-31 Back-powering through the input clamps with the ECU off:** a 12 V signal present with key off (A/C switch,
  speed signal, flex sensor, a laptop on USB) half-powers +3V3: undefined brown-out state, possible latch-up. Check:
  key-off measurement. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): measure with VBAT_IN and VIGN_IN at 0 V: apply 12 V through the car's own
  source impedance to each switch input (SW1- 3), the flex and nitrous inputs and the hall inputs in turn, then USB;
  record +3V3, +5V and the current drawn. Passes if +3V3 stays under 1.0 V with any one 12 V input (no half-powered
  MCU), and the board starts normally afterwards.
- **PWR-32 USB-only power.** (a) +12V is back-fed to about 4 V: on a car with key off the logic runs, relays could
  click, battery drain. (b) +5V sits at 4.4-4.7 V, under the minimum of the level shifter and CAN transceiver, so
  BUILD.md's bench checks can fail falsely or hide a fault. (c) With the car on, a laptop can feed part of +5V through
  D10. In the repo: recorded only as "harmless" on the bench. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): from the files: D7 (anode VBAT_IN) and D8 (anode VIGN_IN) block any
  back-feed from +12V into the harness, so (a) cannot drain the car's battery through 1B / 4B / 1B / 4AF; with USB
  alone, U12 / U11 stay disabled until the firmware enables them, after which a relay whose coil is fed by the battery
  could be switched. (b) USB VBUS (4.75-5.25 V) through B5819W D10 (VF up to 0.6 V at 1 A, JSCJ B5817W-5819W sheet)
  gives +5V of 4.2-5.0 V, below the SN74LVC4245A's 4.5 V VCCA minimum (TI SCAS375H) and the TC4427's 4.5 V
  (DS20001422G page 3). Measure on USB only: +5V at the board's real USB load, each relay and output with the firmware
  running, and on an installed car with key off whether any relay clicks. Passes if +5V >= 4.5 V (or BUILD.md's checks
  are marked as not valid on USB) and no relay switches with key off.
- **PWR-33 Wideband MCU supply order (VDDA from REF3033, VDD via D30):** relies on a Schottky's drop hot and cold. In
  the repo: recorded N1, fixed in simulation, never measured. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): needs a measurement: power the board up and down (5 V/ms and 0.1 V/ms ramps
  on VBAT_IN, and a crank dip) at -20 C and +85 C, scope the wideband MCU's VDD and VDDA together. Passes if VDDA
  never exceeds VDD by more than 0.3 V (the limit the repo quotes from ST for the F103).
- **PWR-34 Schottky diodes rated for 125 C junction on a hot board.** The B5819W (JSCJ; D8 wake, D10 USB, D31-D34
  ignition source diodes) and the SS34 (MDD; D7 in series with the whole logic supply, and D1 / D2 / D5 on the
  motherboards) are rated Tj 125 C, below the 150 C of the drivers and TVSs; D7 carries up to F1's current
  continuously. THM-03 does not list them. Check: local temperature at D7 and D31-D34 in the closed case against 125
  C. In the repo: not examined. Raised by the verification run of 2026-12-21.
  **State: BENCH** (2026-12-21, 7ea0412): makers' limits: JSCJ B5817W-5819W sheet (Mar 2015) page 1: TJ 125 C, Pd 500
  mW, RthJA 200 C/W; MDD SS32-SS3200 sheet Rev 2024 A5 page 1: TJ -55 to +125 C, RthJA 70 C/W. D7 at 0.6 A and about
  0.5 V dissipates 0.3 W, about 21 K over its surroundings. Measure in the closed case at the highest expected air
  with the board at full load: D7, D31 and D8 body temperature. Passes if each stays at or under 105 C (20 K under the
  rating).

## Low-side outputs: injectors, valves, relays, lamps, tach

- **OUT-01 Injector inductance has never been measured (8 or 20 mH).** Every clamp energy and temperature figure
  depends on it; on stock 1989-93 wiring the clamp TVS margin is the thinnest. Check: LCR meter on a stock injector,
  then rerun the thermal model. In the repo: recorded (VERIFICATION A3, TODO), open. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): only a measurement settles it. Measure: inductance and resistance of a stock
  injector of each fitted type (1989-93, 1994-97, NB), LCR meter at 1 kHz with the injector closed, and also from the
  current rise with 14 V applied (L = V / (dI/dt) in the first 0.2 ms); then rerun firmware/tools/sim_inj_clamp.py and
  board_thermal.py with the measured L (neither could be run in this run: no ngspice, no rsvg-convert, NOT_RUN.txt).
  Passes if, at the measured L, the clamp TVS (1.5SMC16A, Tj max 150 C, Littelfuse 1.5SMC rev. 11/03/20 page 1) stays
  at or under 130 C in the 1989-93 paired case at 7200 rpm and 90 % duty with 47 C case air.
- **OUT-02 Injectors close 0.16 ms later with the battery-return clamp** than the dead-time tables (taken from boards
  with driver clamping) assume: rich or lean at short pulses (idle, decel). Check: on the car or a flow bench. In the
  repo: recorded, open. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the mechanism is in the files: each drain clamps at battery + TVS + ES1D
  (design.py lines 363-381), not at the driver's own 40-55 V clamp (ST Doc ID 7383 Rev 4 Table 4 page 8), so the
  turn-off decay is slower than on boards whose dead-time tables were taken. Measure on the car with the wideband: the
  fuel trim (or lambda) at idle and in deceleration with the shortest pulses, against the injector-lag table in use;
  or on a flow bench, flow against pulse width below 2 ms. Passes if the dead time needed to make lambda match is
  within 0.05 ms of the table.
- **OUT-03 1989-93 stock wiring (two injectors per driver): clamp TVS over 150 C at 7200 rpm** once the case air
  passes 31-47 C. The case "TVS fails open with two injectors" (energy back into the driver's own clamp) is not
  simulated. In the repo: recorded as the owner's decision, measurement open; the two-injector open case not examined.
  Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): no SPICE or thermal model could be run here (NOT_RUN.txt), and the "TVS
  open" case with two injectors is not in any recorded simulation. Measure on the bench: a stock 1989-93 injector pair
  on OUT_INJ1 at 120 Hz (7200 rpm batch) and 90 % duty, 14.4 V, module in its closed case at 47 C air; thermocouple on
  D46. Then lift D46 and scope the drain: the energy goes into Q1's own clamp (VCLTH 36 V min, VCLAMP 40-55 V, EMAX
  37-40 mJ at Tj 150 C, ST Doc ID 7383 Rev 4 Table 2 / 4). Passes if D46 stays at or under 130 C, and with D46 lifted
  Q1 does not reach thermal shutdown in 10 minutes.
- **OUT-04 Clamp margin is 0.3 V in the worst corner** (35.7 V peak against the driver's 36 V minimum clamp), resting
  on an assumed TVS temperature coefficient of 0.1 %/C. Check: measure TVS breakdown hot; scope the drain at 15.5 V.
  In the repo: simulated only. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): desk numbers from the makers: 1.5SMC16A VBR 15.2-16.8 V at 1 mA, VC 22.5 V
  at 67.6 A (Littelfuse 1.5SMC rev. 11/03/20 page 2), so about 0.08 Ohm dynamic; temperature coefficient 0.1 % / C
  given only as "typical" (page 1). At 15.5 V battery, VBR max, 125 K of heating, 1.2 A and about 1 V for the ES1D:
  15.5 + 16.8 x 1.125 + 0.1 + 1 = 35.5 V, against the VND7NV04's clamp threshold of 36 V minimum (VCLTH at 2 mA, Doc
  ID 7383 Rev 4 Table 4). At 36-40 V the driver conducts only milliamps (VCLAMP 40 V min at 3.5 A), so crossing the
  threshold puts little energy in the driver, but the margin rests on a typical coefficient. Measure: drain peak with
  the TVS heated to 125 C (hot air, thermocouple) at 15.5 V supply. Passes if the drain stays at or under 36 V.
- **OUT-05 Clamp diodes ES1D (D42-D45, 1 A) carry 2.3 A peaks** twice a cycle on paired 1989-93 wires and share the
  TVS's copper. Check: repetitive surge rating and temperature at 7200 rpm. In the repo: not examined (only the TVS
  was sized). Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): desk estimate: on a 1989-93 pair the clamp diode D42 starts at 2 x 1.15 A =
  2.3 A and decays in about L / 2 x I / V = 10 mH x 2.3 A / 18 V = 1.3 ms (20 mH injectors, inductance unmeasured,
  OUT-01); at 120 Hz that is about 0.18 A average and 0.5 A rms, against the ES1D's 1 A average rating and 30 A 8.3 ms
  surge (Jingdao ES1A-ES1J sheet, 2016.6, page 1). The sheet gives no repetitive peak rating. Measure D42's body
  temperature in the OUT-03 run. Passes if it stays at or under 125 C.
- **OUT-06 A failed clamp TVS or a shorted driver is silent.** No feedback is read, so a stuck-open injector (flooded
  cylinder, bore wash, hydrolock) or a slow-closing one (rich cylinder) is not detected. The reviewers describe the
  shorted-TVS effect differently (injector off / closes in 1.6 ms): settle it. In the repo: a "faults" row is
  recorded, no detection planned. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): partly settled by the circuit (design.py lines 374-381): a shorted TVS ties
  INJn_CL to VBAT_IN, so the drain clamps at battery + 1 V and the injector current decays through its own resistance,
  tau = L / R = 1.7 ms for 20 mH / 12 Ohm (0.7 ms for 8 mH): the injector closes late and the cylinder runs rich. A
  shorted ES1D instead lets the TVS conduct forward from VBAT_IN into the drain whenever the driver is on, so the
  driver sits in current limit (6-12 A, Doc ID 7383 Table 4) and thermal shutdown and the injector works erratically
  or not at all. Neither is detected: no input reads any drain or clamp node. Whether to add detection is the owner's
  decision; nothing records one.
- **OUT-07 Clamp current leaves the board:** it returns through the VBAT_IN castellations and the ECU supply wire to
  the injectors' feed, so injector turn-off current flows in the logic supply (conducted and radiated noise). Check:
  scope VBAT_IN during injection. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed in the netlist: every clamp TVS returns to VBAT_IN (design.py line
  377, D46-D49 pad 2), so the decay current of each injector flows back out through J1-1 / J1-2 and the harness supply
  wire. Measure: scope VBAT_IN at J1 and at the harness cavity, and +5V, with all four injectors running at 7200 rpm,
  90 % duty. Passes if VBAT_IN steps stay under 1 V and +5V ripple under 50 mV peak-to-peak.
- **OUT-08 The four injector drivers share one ground return** to the castellations near where the analog inputs are
  referenced: ground bounce into sensor readings. In the repo: not examined beyond layout length counts. Raised in 1
  of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): measure in the PWR-23 set-up: ADC noise on AN_TPS / AN_MAP with a fixed
  source while the four injector drivers switch real injectors at 6000 rpm equivalent. Passes if the injector
  switching adds no more than 1 LSB rms to the idle noise.
- **OUT-09 VND14NV04 is offered as a drop-in for the drivers Q1-Q8** (ORDERING section 4) without rerunning the clamp
  window, input rule, current limit or heat for it. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the data-sheet part of the re-check is done here. ST VND14NV04 Doc ID 7393
  Rev 9 against VND7NV04 Doc ID 7383 Rev 4: same clamp (VCLAMP 40 / 45 / 55 V, VCLTH 36 V), input rule met (RIN MIN 10
  Ohm against 150 Ohm; 220 Ohm fitted), fault sink current 10-20 mA (VND7: 15 mA), RDS(on) 35 / 70 mOhm (VND7 60 /
  120), so it runs cooler. The one difference that matters: current limit 12-24 A against 6-12 A, so an output shorted
  to battery puts up to twice the current through the module's and motherboard's output tracks (0.8 mm, 1 oz on the
  1996-97 board) until thermal shutdown. Measure with VND14NV04 fitted: OUT_INJ1 shorted to 14.4 V for 60 s. Passes if
  the driver cycles in shutdown and no track or castellation discolours.
- **OUT-10 Eight DPAK drivers in one strip heat each other;** modelled only. In the repo: recorded, measurement open.
  Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): modelled only, and the model could not be run in this run. Measure: all
  eight drivers loaded as on a 2001-05 car (four injectors at 90 % duty, 7200 rpm; idle valve 50 %; OCV 90 %), module
  in its closed case at 85 C air; thermocouples on Q1, Q4 and Q8 tabs. Passes if every tab stays 25 K below the
  VND7NV04's 150 C minimum thermal shutdown (Doc ID 7383 Table 4).
- **OUT-11 Shared driver enable (DRV_EN_N on PA8) at power-up:** the outputs must stay off until the firmware is up
  (injectors spraying, idle valve slamming). Check: scope from power-up on real firmware. In the repo: recorded as
  "not covered", open. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the hardware and firmware path is confirmed: R71 10k pulls DRV_EN_N to +5V
  (design.py line 473), U11 / U12 OE on it (lines 285, 350), R19-R26 / RN2 / RN3 pull the driver gates low, and the
  firmware enables only after four slow ticks (firmware/board/board_configuration.cpp lines 140-144). Measure from
  VBAT_IN switch-on with real firmware: scope DRV_EN_N, OUT_INJ1 and OUT_IACV. Passes if no output pulses before
  DRV_EN_N goes low and DRV_EN_N stays high through the bootloader, DFU and a Burn.
- **OUT-12 Driver gate voltage sags with +5V while cranking:** higher on-resistance and lower current limit, worst on
  batch-fire pairs (lean crank). Check: crank profiles with the gate at 4.0-4.5 V. In the repo: not examined. Raised
  in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): ST gives RDS(on) and the current limit only at VIN 5 V (Doc ID 7383 Rev 4
  Table 4: 60 / 120 mOhm, Ilim 6-12 A), nothing at 4.0-4.5 V; the input threshold is 0.5-2.5 V. Measure: drain-source
  voltage of Q1 with a 1989-93 injector pair (2.3 A) at +5V = 4.0 and 4.5 V (bench supply on +5V) and 25 / 100 C.
  Passes if VDS stays under 0.5 V, so the injectors see under 0.5 V less than at 5 V drive.
- **OUT-13 Driver input resistors are 220 Ohm 0402:** the input current the driver draws in a protection state, and
  the voltage it drops, are unknown. Check: ST's datasheet figures in fault. In the repo: resistor added (A1), stress
  not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): ST Doc ID 7383 Rev 4: Table 2 (page 7) input current +-20 mA absolute
  maximum, RIN MIN 150 Ohm; Table 4 (page 9) fault sink current Igf 15 mA at VIN 5 V in thermal shutdown. R152-R159
  are 220 Ohm 0402, 62.5 mW (UNI-ROYAL 0402WGF2200TCE, mpn.json C25091). 15 mA in 220 Ohm is 50 mW (80 % of the rating
  at 70 C, more than the rating above it) and a 3.3 V drop; the sheet does not give Igf at the lower input voltage the
  drop leaves, so the real current is unknown. Measure the voltage across R152 with OUT_INJ1 shorted to 14.4 V (driver
  cycling in shutdown) at 85 C. Passes if it stays at or under 2.7 V (33 mW, half the rating).
- **OUT-14 Level shifter (LVC4245) with +5V absent or on USB only:** its outputs may not be high-impedance, giving
  partial drive. Check: TI's power-off specification per port. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): TI SN74LVC4245A (SCAS375H, Mar 2005): VCCA rated 4.5-5.5 V; the OE and DIR
  control circuitry is powered by VCCA (page 1). +5V absent means +3V3 absent too (U4 is fed from +5V, design.py line
  261), and then the A outputs cannot drive high and R19-R26 / RN2 / RN3 hold the gates low. The open case is
  USB-only, +5V at 4.2-5.0 V (PWR-32), below the rated VCCA. Measure on USB only: gate voltage of every driver with
  the firmware stopped and running. Passes if every gate stays under 0.4 V while DRV_EN_N is high and switches cleanly
  when enabled.
- **OUT-15 ZXMS6004FF land pattern (SOT-23F against SOT-23) never checked:** relays and fuel pump would not switch. In
  the repo: recorded in the earlier reviews, open. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): on the land pattern. Diodes DS33609 Rev. 9-2 (April 2022) page 8, SOT23F:
  lead width b 0.35-0.50 mm, foot L 0.30-0.65 mm, overall E 2.30-2.50 mm, pitch e 0.95 / e1 1.90; suggested pads 0.80
  x 1.11 mm, 3.00 mm overall. The footprint used (Package_TO_SOT_SMD:SOT-23; pcbnew query of Q9: pads 1.48 x 0.6 mm,
  pads 1 / 2 1.9 mm apart, rows 1.88 mm apart) spans 0.20-1.68 mm from the body centre line; the SOT23F foot spans
  0.60-1.25 mm and is at most 0.50 mm wide, so every lead lands fully on its pad. The pin names on the sheet's page-1
  drawing are graphics and could not be read here; the pinout (design.py: 1 gate, 2 GND, 3 output) is not covered by
  this PASS.
- **OUT-16 No freewheel diodes on the relay and lamp outputs:** every relay coil, the VICS solenoid (NB1 3Q) and the
  1994-95 pressure-regulator solenoid (2R, through R42 on OUT_ALT) dump their energy into the driver's clamp at each
  switch. Check: repetitive avalanche rating against each load, with fans cycling. In the repo: only steady VICS
  current was checked. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed in the files: no freewheel diodes on the relay, lamp and tach
  outputs (Q9-Q15, design.py lines 281-284). The ZXMS6004FF clamps at 60-70 V (VDS(AZ), Diodes DS33609 Rev. 9-2 page
  5) and is rated for 90 mJ single pulse at 0.5 A, 24 V, Tj 25 C (EAS, page 3); no repetitive rating is given. The
  1994-95 pressure-regulator solenoid on 2R is on OUT_ALT, a VND7NV04 (EMAX 37-40 mJ at Tj 150 C, Doc ID 7383 Table
  2). Measure L and R of each load (fuel pump, main, fan, A/C relays, VICS solenoid, the pressure-regulator solenoid),
  compute 0.5 L I2 per switch, and scope each drain at switch-off. Passes if every load is under 10 % of the
  single-pulse rating and the fan relays' cycling leaves the drivers within 20 K of their idle temperature.
- **OUT-17 ZXMS6004FF cycling in thermal shutdown into a chafed wire** for a long time: reliability not judged. In the
  repo: appears as CHECK rows in the fault simulator. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Diodes DS33609 Rev. 9-2 gives thermal shutdown 150-175 C with auto restart
  but no number of cycles. Measure: OUT_FAN shorted to 14.4 V for 1 hour at 85 C ambient, then RDS(on) at 0.5 A and
  the current limit. Passes if both are still inside the sheet's limits (600 mOhm at VIN 3 V, ID(LIM) 1-2.2 A at 5 V).
- **OUT-18 Check-engine lamp driver.** Its gate gets only about 3.0 V (R160 into RN3), where the part's protection
  functions may not be specified; a cold bulb's inrush exceeds its 1-2.2 A limit (the simulator models 50 Ohm); a lamp
  wire shorted to battery is not examined for the new path. Check: datasheet at 2.8 V and 85 C, bench with the stock
  bulb. In the repo: not examined. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the gate level is confirmed: R160 1k from the MCU pin and RN3's 10k to
  ground (design.py lines 297, 303) give 3.3 x 10 / 11 = 3.0 V, 2.9 V with a 3.2 V pin and a 5 % low RN3. Diodes
  DS33609 Rev. 9-2 page 5 specifies the part at VIN 3 V (RDS(on) 600 mOhm max, ID(LIM) 0.7-1.7 A) and at 5 V; 2.9 V is
  just under the lower condition. Measure with the stock bulb, cold, at 85 C board temperature and gate 2.9 V: inrush,
  time to full brightness, and the case of the lamp wire shorted to 14.4 V. Passes if the lamp lights within 0.5 s and
  the shorted case current-limits and recovers.
- **OUT-19 Narrowband O2 heater on OUT_VVT (1996-97 3M, NB1 1U):** cold inrush 4.6 A (simulated, unverified) against a
  6 A minimum limit; a heater on a relay-type channel would cycle the limiter. In the repo: recorded as minor, open.
  Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): the limit itself is in ST's sheet: VND7NV04 Ilim 6 A minimum at VIN 5 V (Doc
  ID 7383 Rev 4 Table 4), above the 4.6 A cold inrush the repo simulated; the 4.6 A is unmeasured. Measure the cold
  (-10 C and 20 C) switch-on current of the 1996-97 and NB1 front O2 heater on OUT_VVT. Passes if the peak stays under
  5 A (a margin under the 6 A minimum).
- **OUT-20 2001-05 O2 heaters (3J, 3P) are not driven:** the stock sensors stay unheated, so any use of their readings
  is invalid. In the repo: recorded in the README table, consequence not stated. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed in the files: mb_nb2.py leaves 3J and 3P unconnected (line 64,
  '3J': ''; line 68, '3P': ''); the front and rear narrowband sensors go to IN_AUX2 (4W) and IN_AUX1 (4AA). The
  default firmware does not use them for fuel: afr.hwChannel = EFI_ADC_NONE and the closed loop runs on the on-board
  wideband over CAN (miata_board.cpp lines 132-136). The remaining question is the stated consequence (OBD readiness,
  any user who maps them): that needs the owner to accept the limit and say so in the README.
- **OUT-21 Idle and VVT valve freewheel diodes D1 / D2.** On NB they return to the fused feed: with F2 / F3 tripped
  the path opens and the energy goes into the driver clamp. Their reverse-battery path through the driver's body diode
  has no rating. In the repo: reverse battery recorded (1 Ohm option not fitted); tripped-fuse case not examined.
  Raised in 3 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): half settled. Tripped fuse: on NB the valve's only +12 V feed is the same
  fuse (mb_common.protection_parts: D1 to IAC_12V, D2 to OCV_12V; mb_nb1 / mb_nb2: F2 / F3 from VBAT_IN to those nets,
  the valve fed from 3O / 2P / 4D), so a tripped F2 / F3 also removes the valve current (only the PTC's trip-state
  leakage flows) and there is no stored energy for the driver's clamp: no problem there. Reverse battery: the path
  ground -> driver body diode -> D1 / D2 -> feed stays, and ST gives the VND7NV04 only a DC reverse output current of
  -10.5 A, no surge rating (Doc ID 7383 Rev 4 Table 2, page 7); the recorded share of about 45 A (VERIFICATION.md
  safety review) is beyond any published figure. Missing: a pulse rating from ST, or a reverse-battery test with the
  car's fuse.
- **OUT-22 NB fuses F2 / F3 (2 A resettable) hot:** at 60-85 C they hold about 1.1-1.4 A, less than an oil control
  valve at 90 % duty (about 1.8 A) or the idle valve at high duty (about 1.3 A). A trip loses VVT or idle control
  while driving; a hot idling engine can stall. Check: derating curve against measured valve resistance and duty. In
  the repo: not examined (TODO covers F1 / F4 only). Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): derating from the maker: BHFUSE BSMD1812 series sheet (Revision 2025, the one
  LCSC hosts for C960026), row BSMD1812-200: hold 2.00 A at 25 C, 1.80 at 40 C, 1.66 at 50 C, 1.45 at 60 C, 1.09 at 70
  C, 0.80 at 85 C. Loads from the repo (track_current.py load cases): OCV 7 Ohm, idle valve 11 Ohm. The OCV PID in
  firmware runs 20-90 % around a 33 % offset (miata_board.cpp lines 361-366): 0.66 A at the offset, 1.8 A at the 90 %
  cap at 14 V. So F3 holds the OCV with margin at the offset up to about 70 C, but not at high duty above 50 C, and at
  85 C even the offset is near the hold. Measure on a hot 2001-05 car (20 min hot idle, then sustained VVT activity):
  VVT and idle duty with battery voltage logged, F2 / F3 body temperature in the closed case. Passes if neither trips
  and the logged average current stays under the hold current at the measured fuse temperature.
- **OUT-23 Boost valve freewheel D5 returns to the add-on 12 V pin (after F4).** A valve fed from elsewhere, or F4
  tripped, leaves no freewheel path. D5's height under the lid is unchecked. In the repo: height recorded in TODO,
  open; feed case not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed: D5 SS34 cathode on AUX_VBAT (after F4), anode on OUT_BOOST
  (mb_common.py, "feed the valve from J5-13"), so a valve fed from any other 12 V source, or with F4 tripped, has no
  freewheel path and its energy goes into Q7's own clamp (VND7NV04 40-55 V, EMAX 37-40 mJ at Tj 150 C, Doc ID 7383
  Table 2 / 4). Measure: a typical boost solenoid at 30 Hz and 50-90 % duty fed from a separate supply; Q7 tab
  temperature. Passes if Q7 stays 25 K under its 150 C minimum shutdown. (D5's height under the lid is a case-fit
  question for track 4.)
- **OUT-24 NB alternator control ships switched off:** whether the car charges without the signal is unknown (flat
  battery, stall on the road). Check on a car. In the repo: recorded (M5, firmware README first start), open. Raised
  in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): confirmed that it ships off: for NB the pin is assigned but disabled
  (firmware/board/miata_board.cpp lines 308-310: alternatorControlPin = MIATA_ALT, isAlternatorControlEnabled = false,
  "ships OFF until a car has been checked"), so the low-side driver on the regulator's PWM input stays off (open
  drain). Measure on a 1999-2000 and a 2001-05 car with the ECU's alternator control off: battery voltage at idle and
  2500 rpm with headlights and blower on. Passes if it stays at 13.5-14.8 V.
- **OUT-25 NB charge-warning lamp (1Q / 3U) is not driven:** no warning if the alternator fails. In the repo: recorded
  as minor; the safety side is not discussed. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed: the charge-warning lamp cavities are left unconnected
  (scripts/mb_nb1.py line 58, '1Q': '' "charge warning lamp (not driven)"; scripts/mb_nb2.py line 70, '3U': '').
  Whether the car then has any warning of a failed alternator depends on the cluster's own wiring and is a decision
  for the owner (ACCEPTED with a reason, or a driver); nothing records one.
- **OUT-26 Wired but without a firmware function:** purge (1989-95 2X), pressure regulator (1994-95 2R), VICS (NB1
  3Q). In the repo: recorded in TODO known faults, open. Raised in 2 of 3 reviews.
  **State: FAIL** (2026-12-21, 7ea0412): confirmed in the firmware, no function on any of the three. 1989-95 purge
  (2X, OUT_VVT): vvtPins[0] = Gpio::Unassigned (miata_board.cpp line 115) and neither the NA6 / NA94 presets nor
  rusEFI's mazda_miata_1_6.cpp at 1374bd07 assign a purge or GPPWM output. 1994-95 pressure regulator (2R via R42 on
  OUT_ALT): alternatorControlPin = Gpio::Unassigned (line 114), nothing else on PD5. NB1 VICS (3Q, OUT_MAINRLY): line
  340, "rusEFI has no VICS strategy, so set it up as a GPPWM output if wanted"; no GPPWM is configured anywhere in
  firmware/board. The hardware drives loads that the firmware never switches.
- **OUT-27 Tach output is open drain with no pull-up on 1996-2005** (R37 not fitted): a dead tach if the cluster has
  none; NB 2K "unused per one source". In the repo: recorded, to be settled per car. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): confirmed: R37 is not fitted on 1996-2005 (mb_na96 / mb_nb1 / mb_nb2: R37 2.2k
  "NOT FITTED: tachometer pull-up"), and the tach output is a ZXMS6004FF open drain (Q14). Measure on each year with
  the ECU unplugged and key on: voltage on the tach cavity (1996-97 4L, 1999-2000 2K, 2001-05 3O). Passes if it sits
  at 8 V or more (the cluster has its own pull-up) and the tach reads correctly with the ECU running; otherwise R37
  must be fitted for that car.
- **OUT-28 2001-05 tach wire 3O is shared with the automatic's control unit:** the driver and optional pull-up may
  load it. Automatics are untested. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): confirmed: scripts/mb_nb2.py line 67, '3O': 'OUT_TACH' "(shared with the A/T
  TCM)". Measure on a 2001-05 automatic: scope 3O with the ECU running, and the TCM's behaviour (shift points, no
  fault codes) with and without R37. Passes if the waveform swings rail to rail at both ends and the TCM logs no
  fault.
- **OUT-29 1989-95 tach cavity 2I and jumper JP5:** the cavity's function is unresolved; closing JP5 on an unconverted
  car drives against the igniter's own tach output. In the repo: recorded (pinout finding 6, TODO), open. Raised in 1
  of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): confirmed in the files: 2I reaches OUT_TACH only through R_JP5, not fitted by
  default (mb_y8993 / mb_y9495 dump: "NOT FITTED: JP5 shunt"), and the firmware leaves the tach output unassigned on
  1989-95 (miata_board.cpp lines 153-159, 390, 408). The cavity's function is still unresolved in the sources. Measure
  on a stock 1989-95 car with the ECU unplugged: 2I with the engine cranking (igniter tach pulses present or not) and
  the cluster tach. Passes if the function is identified and INSTALL says when JP5 may be closed.
- **OUT-30 1989-93: injector 3 / 4 drivers pulse with nothing connected;** fitting R38 / R39 on an automatic pulses
  the transmission unit (2Z). In the repo: recorded in the board README and INSTALL ("never"). Raised in 1 of 3
  reviews.
  **State: PASS** (2026-12-21, 7ea0412): as built the risk is closed by the files: on 1989-93 the firmware drives INJ3
  / INJ4 (miata_board.cpp lines 393-396, "slot 3 -> nothing"), and the 1989-93 build leaves R38 / R39 off (mb_y8993
  dump: R38 "NOT FITTED ... 1989-93: not fitted", R39 "NOT FITTED ... NEVER on a 1989-93 automatic, where 2Z is the
  A/T control unit"); a driver with nothing on its drain switches no current and its clamp path sees no energy.
  Fitting R39 on an automatic remains a user error that the BOM and the part description warn against.
- **OUT-31 Stale comment: relay outputs described as ULN2003 inputs.** scripts/design.py lines 141-142 and
  VERIFICATION M3. No electrical effect. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): scripts/design.py's comment and VERIFICATION.md's M3 row name the CMOS inputs
  of U12 (SN74LVC4245A) as the load on PC13 / PC14 since rev 0.8. Comment only: the parts and netlist are unchanged.
  Before: FAIL (2026-12-21, 7ea0412): still holds. scripts/design.py lines 141-143 still read "(ULN2003 sits up-left)
  ... the two ULN2003 inputs draw at most ~0.72 mA each at 3.3 V"; VERIFICATION.md line 221 (M3) still argues from
  "The two ULN2003 inputs draw at most about 0.72 mA". Since rev 0.8 PC13 / PC14 drive SN74LVC4245A U12 B inputs
  (design.py lines 285-294), CMOS inputs with no such load. No electrical effect; the text is wrong.
- **OUT-32 2003-05: any MCU reset releases the main relay,** so a reset while driving becomes a full power-off and a
  longer stall. Check: what powers the module with the relay open; bench test. In the repo: not examined. Raised in 1
  of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed in the files: the main relay output (OUT_MAINRLY, Q10) is behind
  U12's OE on DRV_EN_N (design.py line 285), pulled off by R71 on any reset, and the firmware re-enables after four
  slow ticks (board_configuration.cpp lines 140-144); on 2003-05 the logic keeps running from 4S through D8 meanwhile.
  Measure on the bench with a 2003-05 main relay: pulse NRST while running and record how long OUT_MAINRLY is off.
  Passes if the relay drops out for no longer than the reset plus 300 ms, or the owner accepts the measured figure.
- **OUT-33 F2 / F3 voltage rating is not in the maker's sheet.** The NB valve-feed fuses are BSMD1812-200-30V (LCSC
  C960026), but the BHFUSE BSMD1812 series sheet LCSC hosts for that part lists the 2 A device only as -8V, -12V, -16V
  and -24V, so the 30 V rating rests on the distributor's listing. Check: the maker's sheet for the -30V part. In the
  repo: scripts/mpn.json and the motherboard scripts quote 30 V. Raised by the verification run of 2026-12-21.
  **State: OPEN** (2026-12-21, 7ea0412): BHFUSE BSMD1812 series sheet (Revision 2025, page 1, hosted by LCSC as
  C960026's datasheet): rows BSMD1812-200-8V / 12V / 16V / 24V (2.00 A hold, 4.00 A trip, Imax 100 / 100 / 100 / 40
  A); no -200-30V row. LCSC's product page for C960026 (read 2026-12-21) gives "Voltage, Max: 30V". Missing: a maker
  document for the -30V part; until then a 24 V rating is the documented one (enough for a jump start, not for a 35 V
  dump with the fuse tripped).
- **OUT-34 The 1989-93 paired-injector current is not a load case of the track-current check.** On 1989-93 one driver
  carries two injectors (about 2.3 A, VERIFICATION.md safety review), but scripts/track_current.py models 1.2 A per
  injector output, and the motherboard feeds have not been recomputed (MB-02). Check: the paired case on the
  daughterboard and on the 1989-95 motherboard. In the repo: not examined. Raised by the verification run of
  2026-12-21.
  **State: BENCH** (2026-12-21, 7ea0412): scripts/track_current.py docstring: "injector outputs 14.4 V / 12 ohm at 100
  % duty: 1.2 A". pcbnew query of miata_mb_8995.kicad_pcb: OUT_INJ1 and OUT_INJ2 are 0.8 mm tracks (71 and 62 mm, 8
  and 6 vias, no pour). IPC-2221 (outer, 35 um assumed) for 2.2 A rms (2.3 A at 90 % duty) in 0.8 mm: about 12 K rise,
  the CHECK band of the repo's own rule. Measure with a 1989-93 injector pair at 90 % duty on OUT_INJ1 for 30 min:
  thermal camera on the motherboard track and the module's OUT_INJ1 castellation. Passes if the rise stays under 20 K.

## Ignition outputs

- **IGN-01 Released or unused ignition pins are not parked.** The firmware parks only the 15 low-side control pins. A
  released ignition pin goes to pull-up; against RN1's 10k that gives 0.55-0.83 V at the TC4427 and 74HCT04 inputs,
  whose low threshold is 0.8 V. A coil on J5-10 / J5-20 could dwell continuously and burn, or blip during a Burn with
  the engine running. Check: pin state after a Burn; the real pull-up value. In the repo: not examined (covered for
  the low-side drivers only). Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-24, b2f3387): the four ignition pins are parked as input with pull-down when no rusEFI
  function owns them; the owner is checked again under the lock, so a pin in use is left alone. Three unit tests, and
  in emulation (1996-97, cranking) IGN2 taken out of the tune by a Burn gave no more pulses, no coil stayed on, and it
  fired again when put back. Left over: during the Burn itself a released pin is pulled up until it is parked. Measure
  on a board: IGN2 at U1 and at the coil output while it is set to none by a Burn. Passes if the coil output does not
  switch on.
  Before: FAIL (2026-12-21, 7ea0412): by the code and the data sheets. firmware/board/board_configuration.cpp lines
  52-56: lowSideControlPins lists the 15 low-side control pins only; MIATA_IGN1-4 (PE1, PE0, PB9, PB8, miata_pins.h
  lines 16-19) are never parked. rusEFI at 1374bd07, firmware/hw_layer/io_pins.cpp line 40: efiSetPadUnused() sets
  PAL_STM32_MODE_INPUT | PAL_STM32_PUPDR_PULLUP, so an ignition pin released on a Burn (for example set to "none")
  sits at the pull-up against RN1. ST DS8626 Rev 12 Table 48 (page 117): RPU 30 / 40 / 50 kOhm. RN1 is 4x10k 5 %
  (UNI-ROYAL 4D03WGJ0103T5E, scripts/mpn.json C29718). Pin voltage = 3.3 x RN1 / (RN1 + RPU): 0.66 V nominal, 0.86 V
  worst (30k, 10.5k; 0.87 V at the LDO's 3.37 V). Both receivers have VIL max 0.8 V: Microchip TC4427 DS20001422G
  pages 3-4 ("Low Input Voltage VIL 0.8 V", over temperature) and Nexperia 74HCT04 Rev. 10 (16 Feb 2024) page 6 (VIL
  max 0.8 V, typical 1.2 V). So a low is not guaranteed in the worst corner: the TC4427 may source while the 74HCT04
  turns the sink off, and the coil dwells. With typical parts it reads low; the fault is lost margin, which parking
  the four pins with pull-down would remove.
  Checked twice more (2026-12-21); two corrections. Only a pin that rusEFI releases while running is exposed (pin set
  to none, pin or ignition mode changed, cylinder count lowered): a pin never set up starts as an input with pull-down
  (rusEFI's default board.h). The driver fitted is the TC4427A (Microchip DS21423F), not the TC4427 of DS20001422G;
  its logic-low limit is the same 0.8 V. Read again: Nexperia 74HCT04 Rev. 10, V IL 0.8 V max; ST DS8626 Rev 12 Table
  48, pull-up 30 / 40 / 50 kOhm.
- **IGN-02 Ignition drive level against the real igniter's input current.** 5 V through 100 Ohm and a Schottky: at
  10-30 mA the igniter sees 2.5-3.5 V. The simulator assumes 2 kOhm. Only the 1996-97 igniter has run on this stage;
  1989-95 igniters and NB coil packs have not. Weak or missed sparks, worse hot. Check: input current of each year's
  part; scope on each car. In the repo: not examined. Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the stage is confirmed in the files: TC4427 at +5V, 100 Ohm 1206 (R15-R18),
  B5819W (D31-D34) to the output, 3.3k to ground (design.py lines 310-334), and the fault simulator models an igniter
  as 2 kOhm (firmware/tools/board_checks.py line 61). From the makers: TC4427 output resistance 7-12 Ohm (DS20001422G
  pages 3-4), B5819W VF 0.6 V max at 1 A (JSCJ B5817W-5819W sheet). At 20 mA the output is about 5 - 0.2 - 2.0 - 0.35
  = 2.5 V, so the margin depends on each igniter's input current, which no maker sheet in the repo gives. Measure on a
  1989-93, a 1994-95, a 1996-97 and an NB car, hot, at 7000 rpm: voltage and current at the ECU's ignition pin, and
  the coil primary current. Passes if every event shows full dwell current and the pin stays above the level at which
  that igniter switches, with 0.5 V to spare.
- **IGN-03 Ignition outputs are not behind the driver enable.** In a firmware hang, or with a pin left high by a
  configuration change, a coil stays dwelling (coil or igniter overheats). Check: rusEFI's fatal-error path, the
  watchdog (see MCU section), the NA igniter's own dwell limit. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): confirmed: U6 / U7 inputs are IGN1-4_CTL straight from the MCU (design.py
  lines 310-313), with only RN1's pull-downs; DRV_EN_N gates U11 / U12 only. A reset releases the pins and RN1 pulls
  them low (output held low by the sink), but a hang without reset leaves a coil dwelling; the watchdog question is
  MCU-01 (track 3). Measure: halt the MCU with a debugger while IGN1 is high (and separately force a firmware hang
  with interrupts locked), and time how long OUT_IGN1 stays high. Passes if it returns low within 100 ms (watchdog or
  other).
- **IGN-04 Spark timing at the falling edge** is set by 3.3k and harness capacitance until the sink FET turns on 5-15
  us later; it varies with the igniter's input. Check: scope at 7200 rpm. In the repo: a design comment only. Raised
  in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): desk: with about 2 m of coil wire (roughly 200 pF) and the igniter's input,
  the 3.3k gives tau about 0.7 us; the sink FET follows after its turn-on delay and rise (ZXMS6004FF td(on) 5 us, tr
  10 us typical, Diodes DS33609 Rev. 9-2 page 5). 15 us is 0.65 crank degrees at 7200 rpm. Measure: scope the ignition
  pin at the igniter, hot, at 1000 and 7200 rpm. Passes if the falling edge crosses the igniter's switching level
  within 20 us of the TC4427 output falling, with under 5 us of jitter.
- **IGN-05 The 10 nF capacitors at the ignition outputs (as on Hellen boards) were left off:** RF or ESD pickup on a
  long coil wire, ringing. In the repo: recorded in the daughterboard README as an option, not decided. Raised in 3 of
  3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed as an open decision: boards/daughter/README.md line 427, "The 10 nF
  caps from the hellen ignition outputs were left off ... If you want them back, add them on the motherboard next to
  the coil connector". No footprint for them on the motherboards, no record of a decision, no ESD or RF test. Missing:
  the owner's decision, or a test (IEC 61000-4-2 contact discharge on the ignition pin; scope ringing on a 2 m wire).
- **IGN-06 Dwell is a flat 4 ms** with no battery-voltage correction and not from real coil data: overheated coil or
  weak spark. In the repo: recorded (BRING-UP, earlier review), open. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): confirmed in the firmware: rusEFI at 1374bd07
  controllers/algo/defaults/default_ignition.cpp lines 112-115: setConstantDwell(4) and dwellVoltageCorrValues all 1
  (no battery-voltage correction); neither firmware/board nor the Mazda presets change the running dwell (only
  ignitionDwellForCrankingMs = 4, miata_board.cpp line 283). ordered-boards/2026-11/BRING-UP.md lines 76-79 already
  ask for the measurement. Measure with each year's stock coil and igniter (or NB coil pack) on the car or bench:
  primary current at the end of dwell at 9, 12 and 14.5 V. Passes once the dwell table and voltage correction are set
  from those figures so that the current reaches the coil's rated value (about 6-7 A by the repo's note) at every
  voltage, and the coil stays under 100 C at 7000 rpm.
- **IGN-07 Output shorted to ground with the driver on: R15-R18 at 72 % of rating** on a 70 C basis; the board runs
  hotter. In the repo: recorded (rev 0.8 table, CHECK). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): desk numbers: with OUT_IGNx shorted to ground and the driver high, R15
  carries (5 - 0.35) V / 100 Ohm = 46 mA, 0.22 W in a 0.25 W 1206 (UNI-ROYAL 1206W4F1000T5E, mpn.json C17901). In
  normal running the dwell is about 4 ms of each 16.7 ms cycle at 7200 rpm (24 %), so the average is about 50 mW; full
  power is reached only with the pin stuck high (IGN-03). The resistor's derating curve above 70 C was not obtained.
  Measure: OUT_IGN1 shorted to ground, IGN1 held high, module at 85 C; R15 temperature after 10 min. Passes if it
  stays under 125 C and R15 is within 1 % of 100 Ohm afterwards.
- **IGN-08 "IGN3" on J5 is cylinder 2.** INSTALL says so, but someone wiring by the silkscreen fires the wrong plug.
  In the repo: recorded in INSTALL only. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): confirmed: J5 pin 20 is OUT_IGN3 (scripts/mb_common.py AUX), every
  motherboard carries the silkscreen text "IGN3" (one gr_text "IGN3" in each of the four .kicad_pcb files), and the
  firmware puts cylinder 2 on it (miata_board.cpp line 92, ignitionPins[1] = MIATA_IGN3); INSTALL.md lines 88 and 429
  say so. The mapping is consistent; the silkscreen names the output, not the cylinder. Relabelling or accepting it is
  the owner's decision; nothing records one.
- **IGN-09 Coil-on-plug add-on: IGN3 / IGN4 leave the case as 5 V logic on a hand-made loom:** noise, misfire. Check:
  scope; specify the wiring in INSTALL. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): INSTALL.md line 429 specifies only "Coils with built-in igniters only (5 V
  logic)", nothing on wire type, length or ground return. Measure with a typical hand-made loom (2 m, unshielded,
  separate ground wire) on a COP conversion at 7000 rpm: scope IGN3 / IGN4 at the coil end. Passes if no spurious edge
  crosses the coil's switching level and no misfire is logged; then INSTALL can name the wiring used.
- **IGN-10 Track routing: on 1996-97 the cam and crank inputs run 24-45 mm beside ignition outputs; on 1999-2000 the
  wideband sense wire runs 23 mm beside heater -.** False trigger teeth, sync loss. In the repo: recorded in the rev
  0.24 notes as "not judged", open. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): the lengths are recorded in VERIFICATION.md lines 1154-1156 ("on 1996-97 the
  cam and crank inputs now run 24 to 45 mm beside ignition outputs ... on 1999-2000 the sense wire runs 23 mm beside
  heater -. Not judged further"); not re-measured here. Measure on a 1996-97 car at 7000 rpm for 30 min: rusEFI's
  trigger error counter; on a 1999-2000 car, lambda noise with the heater switching. Passes if the trigger error count
  stays at 0 and lambda noise stays under 0.01.
- **IGN-11 The ignition driver TC4427 is an 85 C part.** The part bought is TC4427AEOA (E range); its rated ambient
  ends at 85 C while the module is modelled 35-56 C above air. THM-03 lists the level shifters and TL431 but not U6 /
  U7. Check: local temperature at U6 / U7 against 85 C, or a V-grade part (-40 to +125 C) on the same pads. In the
  repo: not examined. Raised by the verification run of 2026-12-21.
  **State: BENCH** (2026-12-21, 7ea0412): scripts/mpn.json C20551: Microchip TC4427AEOA713; Microchip DS20001422G page
  4: "Specified Temperature Range (E) -40 +85 C", "(V) -40 +125 C", SOIC thermal resistance 155 C/W. Measure the air
  temperature at U6 / U7 inside the closed case at the highest expected cabin air with the board at full load. Passes
  if it stays at or under 85 C; otherwise the V-grade part is needed.
