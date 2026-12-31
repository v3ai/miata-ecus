# Track 2: inputs and the wideband controller

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Sensor, trigger and switch inputs

- **INP-01 One sensor-supply regulator is a shared point of failure** (see PWR-01). TPS, airflow meter,
  temperature-sensor bias, hall pull-ups, flex pull-up and J5-4 all sit on one 150 mA tracker; NB1's halls are 12
  V-fed but still pulled up from it. Decide whether "any harness 5 V wire shorted = stall" is acceptable, and budget
  what may hang on J5-4. Raised in 3 of 3 reviews.
  **State: OPEN** (2026-12-22): changed since the check below; check again in the next run. Daughterboard rev 0.16 feeds D35 from +5V, not V5_EXT
  (scripts/daughter_rev16.py), and the safety table names the trigger inputs.
  Before that, FAIL (2026-12-21, 7ea0412): The single point is in the files. scripts/design.py: U14 (TLS115B0EJ) pin 1 =
  V5_EXT, out on J1-13; D35 (BAT54A, anode V5_EXT) feeds both 1k hall pull-ups; the CLT / IAT 2.7k bias resistors go
  to V5_EXT; scripts/mb_common.py: R35 flex pull-up and AUX J5-4 on V5_EXT. Infineon TLS115B0EJ datasheet Rev. 1.14
  (2024-12-27), Table 4: output current limitation 151 / 350 / 500 mA, specified to 150 mA. board_checks.txt line 928
  (and 1090, 1252, 1417): "V5_EXT to GND ... harness sensor 5 V collapses (... crank / cam pull-ups)", PE7 / PE8 -3.42
  V, so neither trigger input can switch: the engine stops. VERIFICATION.md line 1487 still rates "Sensor 5 V shorted
  to ground" OK. No current budget for J5-4 is written anywhere (INSTALL.md, README.md, firmware/README.md searched
  for "J5-4" and "mA").
  Checked twice more (2026-12-21); two corrections. The table's "OK" is a verdict on damage and is right as one: what
  it leaves out is that the engine stops. V5_EXT also feeds the alternator pull-up (D6, R43) on the 1999-2000 and
  2001-05 motherboards.
- **INP-02 1989-93 throttle-sensor conversion (R28 puts sensor 5 V on cavity 1N).** If the stock switch is ever back
  on the plug it shorts sensor 5 V at every idle, which with INP-01 stalls the engine. The identity of 1N / 2L is
  unresolved; R28-R30 are fitted by the owner and no check models them fitted; automatics share the signal with the
  transmission unit. In the repo: R28 risk recorded (rev 0.11), stall consequence not examined. Raised in 3 of 3
  reviews.
  **State: CAR** (2026-12-21, 7ea0412): Files as described: scripts/mb_na6.py R28 (0R, no LCSC = not fitted) joins
  HARN_1N to V5_EXT; R29 (fitted) takes 2L to IN_AUX1, R30 (not fitted) to IN_TPS. board_checks.txt models only the
  default fit (line 140 "M.R28 not fitted"; lines 892-895 1N shorts all OK), so nothing models R28 fitted; fitted with
  the stock switch on the plug, 1N at idle shorts V5_EXT to ground, which stalls the engine (INP-01, board_checks.txt
  line 928). Measure on a 1989-93 manual car, ECU unplugged, throttle switch plugged in: 1N to ground and 2L to ground
  at closed and open throttle; passes if 1N is the contact that closes at idle and 2L the one at full throttle (as the
  1989-95 README's check says), and on an automatic if neither cavity reaches the transmission unit.
- **INP-03 Sensor-supply tracker (U14) heat with loads on J5-4:** up to 1.3 W at its 150 mA limit; the thermal model
  assumes 50 mA. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): board_thermal.py line 96 models U14 at 50 mA ("'U14': (13.5 - 5.0) * 0.05",
  0.43 W). At the 150 mA the TLS115B0EJ is specified for (Infineon Rev. 1.14 Table 4) and the 13.87 V +12V rail
  (board_checks.txt line 643) U14 dissipates (13.87 - 5) x 0.15 = 1.33 W; the maker gives R_thJA 50 K/W only on a
  JEDEC 2s2p board (Table 3), about 67 K above the board. Its current limit is 151-500 mA, so a J5-4 load just under
  the limit is not cut. Measure: with V5_EXT loaded to 150 mA in total (board loads plus a resistor on J5-4) at 14.4
  V, board in its closed case at 60 C air, 30 min; passes if U14's case stays under 120 C and V5_EXT stays within 5 mV
  of +5V (no thermal cycling).
- **INP-04 Trigger polarity:** the board's hall stage may invert against what the presets assume; no start, or timing
  off by a tooth edge if not checked with a timing light. In the repo: recorded as an owner check in the firmware
  README. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): The hall stage does not invert (scripts/design.py: 1k pull-up from V5_H1 /
  V5_H2, 4.7k series, 1n to GND, clamp to +3V3: the pin follows the sensor's open collector). Whether rusEFI's trigger
  decoders expect that edge on each year is not in the files: firmware/README.md step 4 tells the owner to try
  "invert". The 1996-97 rev 0.7 / daughterboard rev 0.9 pair runs its car, but that is an older revision with the same
  stage, not a check of this one. Measure per year: crank with injectors unplugged, then run; passes if rusEFI syncs
  with invert off and a timing light reads the fixed 10 degrees (README step 11) within 1 degree.
- **INP-05 1999-2000 crank / cam sensor type** (3-wire hall assumed; the emulation used the 2001-05 capture). Check:
  workshop manual, scope. In the repo: a source claim, not checked on a car. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): scripts/mb_nb1.py maps 2J IN_HALL1 "crank position sensor (hall, 3-wire)" and
  2H IN_HALL2; only a source claim. Measure on a 1999-2000 car: sensor connector pins (supply, signal, ground) and a
  scope of 2J / 2H while cranking; passes if both are 0-5 V (or 0-12 V) square waves from an open-collector stage with
  ground on the third wire.
- **INP-06 1989-95 trigger cavities (2E / 2G) and channel order** are proven only on 1996-97. Check: wiring diagram,
  trigger log on a 1990-95 car. In the repo: agrees with Hellen's pin map; not run. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): scripts/mb_na6.py: 2E = IN_HALL1 "CAS crank (SGT, open collector)", 2G =
  IN_HALL2 "CAS cam (SGC)"; firmware/board/miata_board.cpp setInputs(): triggerInputPins[0] = MIATA_HALL2 (SGC), [1] =
  MIATA_HALL1 (SGT). Only the 1996-97 harness (4F / 4G, scripts/mb_na96.py) has run a car. Measure on a 1990-95 car:
  trigger log while cranking and at idle; passes if sync with no trigger errors in 5 minutes of idle and free revs and
  the timing light check of INP-04.
- **INP-07 Trigger errors at hard acceleration (1526 rpm/s) in emulation:** possible sync loss on a clutch dump. In
  the repo: recorded in the firmware README, open. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Only the emulation result exists (firmware/README.md step 9: errors at 1526
  rpm/s, none at 763 rpm/s); the emulation was not run in this run (NOT_RUN.txt) and models rev 0.10 / 0.9 settings
  only. Measure: log trigger errors in second gear from 2000 rpm at full throttle and on a clutch dump at 4000 rpm;
  passes if rusEFI keeps sync (no loss of sync or restart of the decoder) in five tries; logged timing warnings alone
  pass.
- **INP-08 Crosstalk into the hall inputs from ignition tracks on 1996-97** (see IGN-10): the inputs have a 4.7 us
  filter and no hysteresis beyond the MCU's. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): The filter is as stated (scripts/design.py: 4.7k series, 1n to GND at the pin
  = 4.7 us; nothing else). Coupling from the 1996-97 ignition tracks is IGN-10's (track 1). Measure on a 1996-97 car:
  scope PE7 / PE8 at the daughterboard (differential probe or short ground) while running at 6000 rpm with sparks
  firing; passes if no spike on the low level exceeds 1.0 V and the trigger log shows no error over a 10-minute drive.
- **INP-09 Magnetic-sensor (VR) inputs on J5:** fixed 30 mV hysteresis with no adaptive threshold; 80 V at 7000 rpm
  takes the inputs outside common mode; with no sensor the comparator toggles on noise. Unused by default. In the
  repo: recorded (VR section, earlier review). Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Values as stated (scripts/design.py: 1M from each LM2903 output to IN+; the
  IN+ node sees 100k to VR_BIAS in parallel with 10.2k of series resistance, so about 3.3 V x 9.3k / 1M = 30 mV;
  BAT54S clamps to GND and +5V after the 5.1k pairs; no adaptive threshold). Unused by default (miata_pins.h: "VR1 /
  VR2 ... not assigned"). The LM2903's common-mode range was not read from TI's data sheet. Measure: a signal
  generator through 1k as a VR sensor, 0.3 V to 80 V peak, 50 Hz to 7 kHz, and with the inputs open; passes if the
  output gives exactly one edge per cycle across that range and no edges with the inputs open or shorted.
- **INP-10 Vehicle speed: no pull-up by default (R20 not fitted) and the signal type per year is unknown** (NA cluster
  reed switch, NB1 2D, NB2 3T). No speed reading means no speed-based idle or launch logic. Check: scope each year. In
  the repo: partly recorded, open. Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): scripts/mb_common.py: R20 (4.7k VBAT_IN -> IN_SW1) has no LCSC number ("NOT
  FITTED"); the input has only the daughterboard's 22k / 10k divider, so an open-collector or reed signal never reads
  high. Speed cavities: 1989-95 1M, 1996-97 1M, 1999-2000 2D, 2001-05 3T (year scripts). Measure per year with the ECU
  unplugged: scope the speed cavity while rolling the car; passes if it swings above 9 V by itself (else fit R20 and
  repeat).
- **INP-11 One speed ratio (3.909 x 6/21) for every NB,** though final drives differ (4.1, 4.3, 6-speed): speed about
  10 % off. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): firmware/board/miata_board.cpp setMiataNbCommon(): vssGearRatio = 3.909 * 6 /
  21 for every NB. rusEFI 1374bd07 mazda_miata_vvt.cpp line 343-352 says "All factory miata setups end up with 1.12
  speed sensor turns per wheel turn, by matching the speedo sensor gear to the diff ratio" (not a Mazda source), so
  the 10 % error may not exist. Measure on a 4.10, a 4.30 and a 6-speed NB: logged speed against GPS at 80 km/h;
  passes within 3 %.
- **INP-12 A/C and clutch switch polarity per car.** R21 / R22 are fitted and the firmware reads active low, from
  terminal tables for most years; 1996-97 1L and 1999-2000 1P have none. A/C request inverted or never seen. Check:
  meter each cavity on each year. In the repo: recorded in a code comment and the bring-up table, open. Raised in 2 of
  3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Firmware reads both inputs active low (miata_board.cpp
  setSwitchInputPolarity(): PI_PULLUP for A/C, PI_INVERTED_DEFAULT for clutch); R21 / R22 are fitted on all four
  boards (mb_common.py protection_parts(), C23162, called in mb_na6/na96/nb1/nb2). The cavities: 1996-97 1L (clutch)
  and 1999-2000 1P (A/C) have no terminal table (code comment). Measure on each year, ECU plugged in, key on: meter
  the A/C and clutch cavities with the switch open and closed; passes if the cavity is above 9 V open and under 2.5 V
  closed, and the TunerStudio indicator follows.
- **INP-13 Clutch input on 1989-95 may be a neutral switch on some cars:** launch or flat-shift logic misbehaves. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): scripts/mb_na6.py maps 1V to IN_SW3 "clutch switch"; firmware sets
  clutchDownPin = MIATA_SW3 for every year. Whether some 1989-95 cars have a neutral switch on 1V was not found in the
  files. Measure on 1989-95 manual cars of several years: meter 1V with the clutch up and down, in gear and in
  neutral; passes if it changes with the clutch pedal and not with the gear lever.
- **INP-14 Floating level-shifter inputs / 22k-10k switch dividers:** random A/C or clutch state. In the repo:
  recorded as minor, open. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): Every switch input has a defined state in the netlist. scripts/design.py:
  SW1-SW3 each 22k in series and 10k to GND (plus 10n), so an open wire reads low; scripts/mb_common.py
  protection_parts() fits R21 / R22 (4.7k, C23162) from VBAT_IN to IN_SW2 / IN_SW3 on all four years (mb_na6.py line
  234, mb_na96.py 104, mb_nb1.py 101, mb_nb2.py 109), so an open A/C or clutch switch reads high; SW1 (speed) reads
  low until R20 is fitted. The level shifters' processor-side inputs float only while DRV_EN_N is high (R71 10k to
  +5V); their outputs are then off and RN2 / RN3 (10k) hold every relay driver gate low. No input or output state is
  left undefined.
- **INP-15 1994-95 cavity 2L (electrical load) may switch battery voltage into AUX1.** In the repo: recorded (N11),
  open. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): scripts/mb_na6.py: 2L -> R29 (fitted) -> IN_AUX1 (5.6k, 10k, BAT54WS clamp to
  +3V3); firmware does not read AUX1 (board_checks.txt line 195 "fw: not used"). A 2L at battery voltage is survived:
  line 1098 gives PC5 3.62 V, 1.9 mA into the clamp, marked CHECK for "FT pin in analog mode above VDDA" (the
  analog-pin overdrive is INP-26's question). Measure on a 1994-95 car: 2L to ground with lights, fan and rear
  demister off and on; passes if it stays within 0-5 V.
- **INP-16 Flex-fuel and nitrous-arming inputs:** a flex sensor pulled to 12 V would back-feed sensor 5 V; the arming
  input's level and an open pull-down are unchecked. Low risk. Check with real parts. In the repo: not examined on the
  bench. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): scripts/mb_common.py: R35 4.7k V5_EXT -> IN_FLEX; R36 10k IN_N2O -> GND;
  scripts/design.py: 10k series into PC6 / PC7, BAT54S clamps to GND and +3V3. A flex line pulled to 14.4 V pushes
  (14.4 - 5) / 4.7k = 2.0 mA back into V5_EXT; the TLS115 cannot sink it (Rev. 1.14 Table 4 gives only a reverse
  current with the input at 0 V), so V5_EXT holds only while its other loads (CLT / IAT bias, TPS, hall pull-ups) draw
  more than 2 mA, which a cold engine with the halls high may not. Measure with a flex sensor and a 12 V arming
  switch: frequency at 0 and 85 % ethanol against the sensor's data; arming input open, at 5 V and at 12 V; then
  IN_FLEX tied to 14.4 V with the CLT / IAT sensors unplugged; passes if the frequency is within 1 Hz, each arming
  state reads right, and V5_EXT stays within 50 mV of +5V.
- **INP-17 PC6 / PC7 (flex, nitrous) may be claimed by rusEFI's second tuning UART by default:** pin conflict, or a
  pin driven as an output. Check the default configuration at the pinned commit. In the repo: not examined. Raised in
  1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): Partly checked in rusEFI 1374bd07: engine_configuration.cpp lines 237-240
  assign the secondary TunerStudio UART to C10 / C11 (not C6 / C7), and no configuration field in firmware/controllers
  or firmware/init names C6 or C7; the board leaves the flex pin unassigned (miata_board.cpp line 256). But
  efifeatures.h line 541 defines AUX_SERIAL_DEVICE as SD6 (USART6, whose F4 pins include PC6 / PC7), and its user in
  hw_layer was not read. Still to do: find whether anything starts SD6 by default; or on a built board read GPIOC
  MODER for PC6 / PC7 with a fresh tune (input expected).
- **INP-18 MAP sensor accuracy: +/-18 kPa** (MPX5700AP) against 30-40 kPa at idle, and only about 0.4 V of signal
  there (noise, resolution). Fuelling leans on the wideband to hide it. In the repo: recorded as kept (owner
  decision); idle noise not measured. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): The numbers hold. Freescale MPX5700 data sheet Rev 10, 10/2012, Table 1:
  accuracy 2.5 % of V_FSS (4.5 V) over 0 to 85 C = 112 mV; sensitivity 6.4 mV/kPa, so +/-17.6 kPa; transfer function
  Vout = Vs x (0.0012858 P + 0.04), so 30 / 40 kPa give 0.39 / 0.46 V. scripts/mb_common.py U2 'MPX5700AP' (C90152) on
  V5_SENS; firmware/board/miata_board.cpp setMpx5700() 0.2 V = 0 kPa, 4.70 V = 700 kPa (the nominal line). ADC step at
  the sensor: 3.3 V / 4096 x 1.56 = 1.26 mV = 0.2 kPa. VERIFICATION.md lines 699-701 record the part as "Kept for now"
  (no name, no date): not an ACCEPTED decision. Measure on each built board: port open to air, key on, compare the
  logged MAP with a barometer reading (passes within +/-3 kPa; a larger offset needs per-board calibration), then at
  warm idle log MAP for 30 s (passes if its standard deviation is under 1 kPa with the firmware's filtering).
- **INP-19 MAP divider saturates above about 210 kPa; the sensor is "not recommended for new designs".** In the repo:
  recorded, open. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): MPX5700 data sheet Rev 10 Table 1: output source current at full scale 0.1
  mA typical (no minimum given). The load is 5.6k + 10k = 15.6 k (scripts/design.py, R 5.6k IN_MAP -> AN_MAP, 10k to
  GND), so 0.1 mA is reached at 1.56 V, i.e. 5 x (0.0012858 P + 0.04) = 1.56 V at P = 212 kPa: the "about 210 kPa"
  holds as arithmetic on a typical figure. Status "not recommended for new designs": not settled; the data sheet does
  not say it, and ST's product page did not answer (2026-12-21). Measure: apply 100, 200 and 300 kPa absolute to the
  port of a built board and log MAP; passes if each reading is within the data sheet's +/-17.6 kPa of the applied
  pressure. Only matters with boost.
- **INP-20 Readings are not ratiometric.** Sensors run from the 5 V tracker, the ADC from the 3.3 V regulator, and the
  firmware assumes exactly 5.0 and 3.3 V: a few percent of MAP, TPS and temperature error the tune cannot see. No
  channel measures the 5 V (PA0 is free). Check: tolerance budget, measure both rails over temperature. In the repo:
  not examined. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Tolerance budget from the makers' data: +5V from the LMR14020 (TI SNVSAA5A,
  feedback voltage 0.735-0.765 V over -40 to 125 C, +/-2 %) with R9 68k / R10 12k at 1 % (about +/-1.5 % more): +/-3.5
  %. U3 / U14 (TLS115B0EJ Rev. 1.14 Table 4) track it within +/-5 mV. The ADC reference is +3V3 (U1 pins 21/22 on
  +3V3A through FB1) from the LDL1117S33R (ST DocID030319 Rev 3 Table 4: +/-2 % at 25 C, +/-3 % from -40 to 125 C).
  firmware/board/miata_board.cpp sets adcVcc = 3.3 and the MAP line for exactly 5 V; nothing reads the 5 V rail (U1
  pin 23, PA0, is unconnected in scripts/design.py). Worst case the sensor readings scale by +/-6.5 %, typically much
  less. Measure: on a built board, +5V, V5_SENS, V5_EXT and +3V3 with a 4.5-digit meter at -20, 25 and 85 C board
  temperature; passes if (V5 / 5.000) / (V3V3 / 3.300) stays within 1 +/- 0.01 (1 % of MAP / TPS).
- **INP-21 MAP hose off, split or wet reads atmospheric, a plausible value:** the engine floods with no fault raised.
  No MAP-against- throttle check is configured. In the repo: documented in INSTALL, no detection. Raised in 2 of 3
  reviews.
  **State: OPEN** (2026-12-21, 7ea0412): Facts confirmed, decision not taken. firmware/board/miata_board.cpp
  setProtections() sets only the out-of-range MAP fallback (mapEstimateTable "when the MAP sensor reads out of
  range"); 100 kPa is in range (setMpx5700: 0-700 kPa), so a hose that is off reads as full load and raises nothing.
  INSTALL.md section 5 says so ("A hose that slips off reads as full load, and the ECU floods the engine") and gives a
  key-on / idle check, but no detection is configured. Settling needs the owner to choose a check (e.g. MAP above 80
  kPa with throttle under 5 % at idle rpm) or to accept.
- **INP-22 MAP hose about 3 m long:** lag in transients. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): The hose length is not in the files (INSTALL.md section 5 gives the route and
  a 3-4 mm silicone hose, no length); "about 3 m" is a reviewer's estimate. Measure on each year with the hose as
  routed: log TPS and MAP at 1 kHz through a snap from idle to full throttle; passes if MAP reaches 90 % of its change
  within 50 ms of TPS doing so.
- **INP-23 MAP pulsation at idle is filtered only by a 36 us RC.** In the repo: not examined. Raised in 1 of 3
  reviews.
  **State: CAR** (2026-12-21, 7ea0412): The RC is as stated (5.6k || 10k = 3.59k with 10n = 36 us; scripts/design.py),
  but it is not the only filter: rusEFI 1374bd07 engine_configuration.cpp line 598 turns MAP averaging on by default,
  over a 50 degree window (line 485) starting at 100-130 degrees (line 483), and the board and its presets do not turn
  it off. Whether that averaging steadies a real idle is not shown. Measure at warm idle on each year: log MAP for 30
  s; passes if its standard deviation is under 1 kPa (same measurement as INP-18).
- **INP-24 Analog clamp diode leakage hot (BAT54WS):** up to 260 mV error at 85 C; temperature sensors read wrong. In
  the repo: recorded (N2), open. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): The 260 mV figure is not supported by the maker's data. Diodes BAT54WS data
  sheet DS30098 Rev. 14: reverse leakage 2.0 uA max at 25 V, 25 C only; no maximum when hot. Fig. 2 (typical) gives
  about 2 uA at 75 C and a few volts of reverse bias, about 25 uA at 125 C. Through the source impedance at the pin
  (5.6k || 10k = 3.6k, a little more on CLT / IAT) that is about 7 mV at 75 C typical, 0.1 V at 125 C. A worst-case
  figure needs a hot maximum the maker does not give. Measure: a built board at 85 C, each analog input fed from a
  1.000 V source through 1k; passes if every reading is within 10 mV of the 25 C reading.
- **INP-25 TPS and MAP pins (PA4 / PA5) are clamped to +3V3, not to the filtered analog rail:** at power-up they can
  sit above the analog supply + 0.3 V. Check: datasheet, scope at power-up. In the repo: not examined. Raised in 1 of
  3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): True in the files: D19 (TPS) and D20 (MAP), like all analog clamps, go to
  +3V3 (scripts/design.py), while VDDA is +3V3A behind FB1. ST DS8626 (DocID022152 Rev 5) Table 14: TTa pins (PA4 /
  PA5) -0.3 to VDDA + 0.3 V; Table 11: 4.0 V absolute. In normal power-up the margin is large (the pin is at most 0.9
  x V5 / 1.56 = 0.58 x V5 while +3V3 follows +5V less a dropout), and FB1 keeps VDDA with +3V3. In a sensor wire
  shorted to battery board_checks.txt line 940 gives PA4 3.62 V, just over VDDA + 0.3 V, under the 4.0 V absolute.
  Measure: scope PA4, PA5 and VDDA at power-up and power-down with the TPS at full throttle; passes if PA4 / PA5 never
  exceed VDDA + 0.3 V.
- **INP-26 24 V jump start with a shorted wire: analog pins at 3.6-3.9 V** (see PWR-29). In the repo: recorded (N6,
  TODO). Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): The voltages hold: board_checks.txt lines 1891 / 1906 (24 V, LSU_RT or LSU_IP
  shorted) give PA1 / PA2 3.86-3.87 V; the TTa pins reach 3.63 V (line 941). ST DS8626 Rev 5 Table 11: FT pins VDD +
  4.0 V absolute, other pins 4.0 V; Table 14: FT -0.3 to 5.5 V, TTa VDDA + 0.3 V; Table 12: no positive injection on
  FT pins; Table 67: conversion range up to VREF+. None of these is exceeded except the TTa operating limit by 0.03 V,
  and the data sheet gives no separate limit for an FT pin in analog mode, which the record (TODO.md "just over what
  ST allows") relies on. To close: find ST's statement on FT pins above VDDA in analog mode, or accept.
- **INP-27 Coolant / air temperature model** assumes exactly 5.000 V behind the bias network. Unknown: whether an open
  sensor (which reads the full supply) is flagged or computed as -40 C (huge enrichment), and whether the board's bias
  values match the presets. A wrong coolant reading also delays the fan. Check: rusEFI's failure thresholds; compare
  on a car. In the repo: not examined. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): rusEFI 1374bd07 resistance_func.cpp: a reading above 98 % of the model
  supply is flagged open ("UnexpectedCode::High"), under 0.05 V shorted. The board's model supply is 4.262 V
  (miata_pins.h) and its bias overrides the presets' (miata_board.cpp miataBoardConfigOverrides(): bias_resistor =
  MIATA_TEMP_BIAS), so the bias values do match. But an open sensor reads exactly the model supply when the rails are
  nominal, so the 2 % margin is inside the rail-ratio tolerance found in INP-20 (up to +/-6.5 %): a board with V5_EXT
  low against +3V3 shows an open sensor as a very cold one instead. Measure on built boards at -20, 25 and 85 C board
  temperature: unplug CLT, then IAT; passes if rusEFI reports each sensor failed every time, never a temperature.
- **INP-28 The thermistor-supply hook must exist and be called in the pinned rusEFI;** otherwise temperatures are off
  by 4.26 / 5 at the cold end. The emulation that read them predates the processor change. In the repo: to confirm in
  source. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): The hook exists and is called in rusEFI 1374bd07:
  firmware/init/sensor/init_thermistors.cpp line 9 declares custom_board_getThermistorSupplyVoltage and line 51 uses
  it ("get_board_override_result( custom_board_getThermistorSupplyVoltage, 5.0f, channel)") for every thermistor;
  firmware/main.cpp line 38 (raw file at the pinned commit) calls setup_custom_board_overrides(). The board sets it:
  firmware/board/board_configuration.cpp line 163, returning MIATA_TEMP_SUPPLY for CLT / IAT (miata_board.cpp line 20)
  = 5 x 15.6 / 18.3 = 4.262 V (miata_pins.h), with the bias 2.7k || 15.6k = 2.30k. The emulation result is still from
  before the processor change; the source settles the item.
- **INP-29 NB coolant curve is rusEFI's generic one, not Mazda's table.** Check against the workshop manual. In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): firmware/board/miata_board.cpp setMiataNbCommon() calls
  setCommonNTCSensorParameters() for CLT and IAT (IAT then replaced by setMazdaIat()); rusEFI's curve (thermistors.cpp
  line 33): 18 k at -20 C, 2.1 k at 24 C, 294 ohm at 80 C, a Hella part. Mazda's NB coolant sensor table was not
  obtained, so the comparison is not done. Missing: the NB workshop manual's ECT resistance table.
- **INP-30 Each analog input loads its sensor with 15.6k:** throttle and airflow-meter potentiometers read about 7 %
  non-linear mid- travel; only the end points are calibrated. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): The load is as stated (5.6k + 10k = 15.6k, scripts/design.py). For a
  potentiometer of end-to-end resistance Rp fed from 5 V, the mid-travel reading drops by 0.25 Rp / (15.6k + 0.25 Rp)
  of itself: 7 % needs Rp near 4.7k. The resistance of Mazda's throttle sensor and vane airflow meter was not found in
  the files. Missing: Rp per year, or a bench sweep of the real sensor's output with and without the ECU connected.
- **INP-31 The same 15.6k drags a cold narrowband O2 sensor low** (NA 2N, AUX inputs). Matters only if someone uses
  it. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): The load is 15.6k to ground through 5.6k (scripts/design.py); the narrowband
  inputs (AUX1 / AUX2) are not assigned in the firmware defaults (miata_board.cpp: afr.hwChannel = EFI_ADC_NONE, no O2
  input set). Measure only if a car uses one: at warm idle, the sensor's voltage with the ECU's input connected;
  passes if it swings between below 0.2 V and above 0.7 V.
- **INP-32 TPS end points are not set on NB** (NA uses rusEFI's 100 / 650): no idle detection until calibrated. In the
  repo: an owner step in INSTALL. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): rusEFI 1374bd07 engine_configuration.cpp lines 548-551: default TPS ends 0 V
  and 5 V; the NA presets set 100 / 650 (mazda_miata_1_6.cpp lines 172-173); setMiataNbCommon() sets none, so NB
  starts at 0 / 5 V and a closed throttle reads some percent open. INSTALL.md line 408 asks the owner to calibrate.
  Measure on each NB after calibration: passes if a closed throttle reads 0 +/- 1 % and full throttle 100 +/- 1 %, and
  idle mode engages at idle.
- **INP-33 Knock:** the amplifier clips above 284 mV; software knock is enabled only in the NB presets and its
  thresholds are untuned; NA and 1996-97 have it on J5-8 only. Missed or false knock. In the repo: clipping recorded,
  thresholds not examined. Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Files as stated: gain 1 + 47k / 10k = 5.7 around a 1.65 V bias on a 3.3 V
  LMV321 (scripts/design.py), so about 1.65 / 5.7 = 0.29 V peak at the input before the rails; enableSoftwareKnock =
  true only in setMiataNbCommon() (miata_board.cpp); knock reaches the board on NB1 2F and NB2 4M only, on J5-8 for
  every year (scripts/mb_common.py AUX 8). No threshold is set by the board. Measure on an NB: log the knock level at
  full load from 2000 to 7000 rpm with no knock, then with timing advanced until audible knock; passes if the clean
  level never crosses the threshold, the knocking one does, and the signal at PA3 stays inside the rails.
- **INP-34 TPS and MAP pins (PA4 / PA5, TTa) go over their operating limit in a single shorted wire,** not only in the
  24 V double fault of INP-26. With the TPS or MAP wire at 14.4 V the pin sits one BAT54WS drop above +3V3. Check: ST
  DS8626 Table 14 against the fault simulator. In the repo: the fault simulator calls it OK because it applies the 4.0
  V absolute rating to TTa pins and flags only FT pins above VDDA. Raised in the 2026-12-21 run.
  **State: OPEN** (2026-12-21, 7ea0412): board_checks.txt line 940 "IN_TPS to 14.4V: only this function; reads PA4
  3.62 V" (OK), while FT pins at 3.60-3.63 V are CHECK. ST DS8626 (DocID022152 Rev 5) Table 14: TTa input -0.3 to VDDA
  + 0.3 V; Table 11: 4.0 V absolute. 3.62 V is 0.02 V over the operating limit at a nominal 3.30 V VDDA, and more when
  cold (BAT54WS drop rises, DS30098 Fig. 1). No damage limit is crossed; what the excess does to the ADC is not stated
  by ST. Settle by accepting it or clamping to +3V3A.

## On-board wideband controller and its connector J2

- **WB-01 The wideband has never given a valid reading on hardware.** The circuit is FOME's but the layout is this
  board's own since rev 0.3, and the one built board has R110 wrong (lambda reads about 1.0 always). Closed-loop trim
  and lambda protection act on it by default (FW section). In the repo: recorded as "layout unproven"; the "never
  valid" point is only implicit. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Nothing in this run changes it: no measurement of a wideband reading exists
  (ordered-boards/2026-11 has no readings, verification/README.md "What real hardware has shown"). R110 in the current
  design is 62 ohm (scripts/wideband.py: 'R10': 'C17971'; scripts/mpn.json C17971 "Resistor 62 ohm 1% 250mW 1206").
  Measure on a built board: sensor in free air after warm-up, then in the exhaust beside a calibrated reference
  wideband; passes if free air reads at the controller's lean limit with no fault, and the two agree within 0.02
  lambda from 0.8 to 1.2 lambda (also WB-25).
- **WB-02 J2 pin numbering:** AEM's pin numbers are taken to be JST's circuit numbers (inferred from a photo), and the
  footprint's pad numbers come from KiCad's library, not JST's drawing. A wrong order puts heater 12 V on a signal
  wire. Check: plug a harness in and meter it. In the repo: recorded (TODO, VERIFICATION), open. Raised in 3 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Half of it is settled. The footprint agrees with JST's drawing: JST PUD
  catalogue (ePUD) page 2, side-entry through-hole layout viewed from the mounting side: odd circuits in the row 9.7
  mm from the bosses (7.7 + 2), even circuits 7.7 mm, No. 1 at the end of the odd row, 0.9 mm in from a boss. On all
  four motherboards (pcbnew) pad 1 is at (142.0, 199.4), pad 2 at (142.0, 201.4), bosses at y 209.1, x 141.1 and
  148.9: the same layout turned 180 degrees, not mirrored. That AEM's pin numbers are JST's circuit numbers is still
  not shown (scripts/mb_common.py: "is not stated by AEM"). Measure: plug an AEM 30-3427 into J2 and meter each J2 pad
  to the sensor-plug pin of INSTALL.md's table; passes if all six wired pins match and 4 / 7 reach nothing.
- **WB-03 J2 pin 1 (trim resistor) sits directly beside pin 2 (heater -),** and heater - is at battery voltage through
  the heater whenever the heater switch is off. A stray strand or crushed plug at 2 mm pitch burns R108 / R110 (the N3
  fault). The fault simulator has no pin-to-pin case, and TODO (edited on 2026-12-21) reasons only about heater +:
  that text needs correcting. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: FAIL** (2026-12-21, 7ea0412): Still wrong in the design; one part of the earlier record no longer holds:
  TODO.md now names the neighbour (commit 25e49c1: "But pin 1, the trim-resistor wire, sits beside pin 2, heater -").
  What stands, on all four motherboards (pcbnew on the board files): J2 pad 1 LSU_RT at (142.0, 199.4) and pad 2
  LSU_HTR_N at (142.0, 201.4), 2.0 mm apart, 0.8 mm of copper gap between the 1.2 mm pads. Pin 2 sits at battery
  voltage through the heater (J2-8 HTR_PWR from F1) whenever Q101 is off; pin 1 reaches R108 (47 ohm 1206,
  scripts/wideband.py 'R8': 'C17969'; UNI-ROYAL thick film data sheet V.3 2019, page 4: 1206 = 1/4 W at 70 C) with
  nothing in between. board_checks.txt line 1890 (LSU_RT to 14.4 V) puts 2286 mW in R108; the heater's resistance in
  series lowers that only a little. board_checks.txt has no pin-to-pin case. Nothing protects pin 1 at 7ea0412;
  protect or accept is still to decide.
- **WB-04 J2's contacts are rated 3 A; the heater fuse F1 holds 5 A and trips at 10 A.** A fault of 3-10 A is not
  cleared. In the repo: recorded in TODO known faults, open (the pending 4 A / 3 A fuse decision). Raised in 3 of 3
  reviews.
  **State: FAIL** (2026-12-21, 7ea0412): JST PUD catalogue (jst-mfg.com, ePUD, page 1): current rating 3 A AC/DC (AWG
  #22), -25 to +85 C including self-heating. LUTE 2920L series data sheet (revision 2020, LCSC copy for C19078763),
  electrical table: 2920L500/30GR I hold 5.00 A, I trip 10.00 A (25 C), 30 V max, time to trip 5 s max at 25 A;
  derating table: hold 7.55 A at -40 C, 5.85 A at 0 C, 3.32 A at 60 C, 2.23 A at 85 C. scripts/mb_common.py: F1
  ('C19078763') VBAT_IN -> HTR_PWR -> J2 pin 8, the only fuse in the path. A fault between 3 A and the hold current (5
  A at 25 C) runs indefinitely through contacts rated 3 A, and up to the trip current (10 A) may.
  Checked twice more (2026-12-21); narrowed and weighed against AEM's answer. F1 is the only fuse on the board in the
  heater path; the car's own fuse for the ECU feed is upstream and much larger. AEM (email of 2026-12-21, see WB-27)
  fuses this same 22 AWG harness with 5 A and gives 3 A as its typical heat-up peak, which is JST's rating for the
  contacts: so the finding stays true, but no fuse value both protects the 3 A rating and lets AEM's heat-up current
  pass. LUTE's table for the series: the 4 A part holds 2.65 A at 60 C; the 5 A part 3.32 A at 60 C and 2.92 A at 70
  C, so even it is close to AEM's 3 A on a hot board (WB-07).
- **WB-05 The recorded reason for the 5 A fuse does not hold.** scripts/mb_common.py lines 40-43 say the heater switch
  Q101 limits its own current; it is a 12 A-class part whose limit is far above 5 A, and a heater + short to ground
  bypasses it. The only protection for J2 and the heater track is F1. The comment was added with the 5 A fuse change
  on 2026-12-15. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-24, 7e181b4): scripts/mb_common.py now says that F1 is all that protects J2 and the heater
  wiring, that Q101 is on the low side and limits at 12-24 A, which protects only itself, and that 5 A is the fuse AEM
  recommends (D3).
  Before: FAIL (2026-12-21, 7ea0412): scripts/mb_common.py lines 40-42 still say "the heater switch Q101 (VND14NV04)
  limits its own current". ST VND14NV04 datasheet (Doc ID 7393 Rev 9, Table 4, page 8): drain current limit 12 / 18 /
  24 A (min / typ / max) at V_IN 5 V, V_DS 13 V; on this board the gate is driven from the 3.3 V wideband MCU through
  R125 (1k), so even that figure is for a stronger drive. The limit is over twice F1's 5 A hold. Q101 is the heater's
  low side (scripts/ wideband.py: pads 2 LSU_HTR_N, 3 HTR_GND), so a heater + wire or J2 pin 8 shorted to ground never
  passes through it. The recorded reason for the 5 A fuse does not hold; F1 alone protects J2 and the heater feed.
  Checked twice more (2026-12-21); one correction. The clause is true of Q101 itself (ST Doc ID 7393 Rev 9: current
  limit 12 / 18 / 24 A at V IN 5 V, with thermal shutdown), so it protects Q101; it does not protect J2 or the heater
  wiring, which is what the fuse is for. The remark about the 3.3 V drive is not supported by the sheet and is
  withdrawn. AEM's recommendation of a 5 A fuse (WB-27) is now the reason on record for the value.
- **WB-06 Heater partial short at 5-10 A:** 1.0 mm heater tracks, 1.2 mm battery feed, the return through
  castellations JD2-39/40, Q101's limit at 12-24 A. In the repo: recorded in TODO, open. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Widths confirmed with pcbnew on all four motherboards: HTR_PWR 1.0 mm on
  F.Cu (12.5 mm), LSU_HTR_N 1.0 mm on F.Cu (93 mm); the board check tools assume 1 oz copper (track_current_db.txt
  gives 6.7 C for 2.0 A in 1.0 mm, which is IPC-2221 external for 35 um). Same formula: 5 A (F1's 25 C hold, LUTE
  2920L derating table) gives 53 C rise, 7.55 A (its -40 C hold) 136 C; Q101's limit is 12-24 A (ST 7393 Rev 9 Table
  4), so in a partial short F1 alone decides, and J2's 3 A contacts are the first weak point (WB-04). Measure: 5.0 A
  through the heater path (F1, HTR_PWR, J2, heater wire, LSU_HTR_N, Q101 on) for 30 min at 25 C; passes if no track
  exceeds 105 C and J2's body stays under 85 C (JST's limit including self-heating).
- **WB-07 The heater current the sizing rests on is inconsistent** across the records: 2.25 A rms, "about 2.8 A",
  "about 4 A briefly". Check: measure a cold LSU 4.9 at 13.8 V. In the repo: not examined as a conflict. Raised in 1
  of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): The records do disagree: TODO.md "up to about 2.8 A for the first seconds
  from cold, about 1 A warm" and "a cold heater draws up to 2.25 A"; VERIFICATION.md line 514 "1.6-2.3 A rms (2.5-4
  ohm cold resistance)" and line 690 "the heater's 2.3 A cold peak"; track_current_db.txt sizes HTR_GND and LSU_HTR_N
  for 2.00 A. Bosch's data for the LSU 4.9 heater was not obtained. Measure: a new LSU 4.9 at 20 C, 13.8 V applied
  through the board with the firmware's warm-up, current logged at 1 kHz; passes once the peak and rms values are
  written into one place and the track and fuse checks use them.
  AEM's figure (email of 2026-12-21, see WB-27): the draw is highest in the heat cycle, typically 3 A. That is above
  every figure in the records. F1 holds 3.32 A at 60 C and 2.92 A at 70 C (LUTE 2920L series table), so a warm-up on a
  hot board, such as a hot restart with a cooled sensor, may trip it: measure with the board at 60 to 70 C as well.
- **WB-08 Heater return current flows in the motherboard ground pour that the sensors reference:** PWM-synchronous
  offsets on coolant, air, throttle and MAP readings. Check: pour resistance times heater current; ADC noise against
  heater PWM. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): In the files: scripts/mb_common.py joins HTR_GND to GND on JD2 pins 39 / 40
  ("'GND' if v == 'HTR_GND'"), so the heater current returns through the motherboard's ground copper the sensors also
  use; where it flows relative to the sensor grounds was not traced in this run. Measure on a built board with the
  heater running at warm-up duty: log CLT, IAT, TPS and MAP raw ADC at 1 kHz with the heater on and off; passes if the
  PWM-synchronous change is under 2 LSB on each.
- **WB-09 A sensor wire shorted to battery burns R108 / R110 (N3).** In the repo: recorded, open (protect or document
  the repair). Raised in 2 of 3 reviews.
  **State: ACCEPTED** (2026-12-24, 7e181b4): the owner decided on 2026-12-22 (D4) to accept it: the resistors burn and
  spare the chips, and a fuse in the wire would change the pump loop. The repair is in BUILD.md, end of section 6
  (R108 47 ohm C17969, R110 62 ohm C17971, both 1206, as the BOM has them). PWR-18 keeps the bench check of Q20 at 24
  V.
  Before: FAIL (2026-12-21, 7ea0412): board_checks.txt lines 1890 and 1905-1906 (all four boards): LSU_RT shorted to
  14.4 V puts 2286 mW in R108, LSU_IP to 14.4 V 567 mW in R110 and 422 mW in R108, at 24 V up to 8454 mW. Both are
  1206 thick film parts (scripts/ wideband.py 'R8': 'C17969', 'R10': 'C17971'), 1/4 W at 70 C (UNI-ROYAL data sheet
  V.3, page 4). Unchanged at 7ea0412; TODO.md lists it under known faults with protect-or-document still to decide.
  Checked twice more (2026-12-21); one correction. "No documented acceptance" is wrong as worded: VERIFICATION.md's
  row "N3, LSU drive wires" records the choice ("ICs protected; resistors sacrificial"; a PTC was left out because it
  would change the pump loop). What is missing is the owner's decision to keep it, which would make this ACCEPTED, and
  the repair written into the build notes. In the 24 V case Q20 is also loaded above its published rating until R108
  opens (PWR-18).
- **WB-10 (withdrawn 2026-12-29: the 27 % came from a wrong 1.2 ms in the simulation; with the firmware's about 0.2 ms the sensor runs at about 776 C. No calibration)
  Sensor resistance reads 27 % low, so the sensor runs at about 740 C instead of 780 C (N12).** The effect on
  lambda accuracy is not stated, yet trim and protection use the reading. In the repo: recorded for temperature only,
  open. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Not checkable at the desk in this run (the circuit simulation needs ngspice,
  NOT_RUN.txt); the 27 % / 740 C figures are from earlier simulation (TODO.md, VERIFICATION.md N12) on an older
  revision, and no calibration for it is in firmware/wideband/miata_f1. Measure: in place of the sensor, 300 ohm
  between LSU_UN and LSU_VM (with the pump and heater wires open, firmware in its ESR test) and then 150 ohm; passes
  if the reported ESR is within 10 % of each resistor, else the error is the calibration the firmware needs.
- **WB-11 Fuse F2 (about 1.6 Ohm, more after one trip) sits inside the measurement path** between the sense reference
  and the sensor's common: pump and test currents drop across it. Lambda offset at rich and lean extremes, a
  temperature offset that grows after a trip. Check: simulate with post-trip resistance; bench against a reference. In
  the repo: not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): In the files: F2 (nSMD010) sits between LSU_VM and WB_VMS, and the Nernst
  amplifier's reference R103 (10k) goes to WB_VMS, so the pump current through F2 adds to the measured Nernst voltage
  (scripts/wideband.py). TECHFUSE nSMD010 data sheet (LCSC copy, C70065): R min 1.600 ohm, R1max 15.000 ohm (one hour
  after a trip), hold 0.10 A. So 1.6 mV per mA of pump current new, up to 15 mV per mA after a trip, against the 450
  mV Nernst target. Measure: on a built board in the exhaust beside a reference wideband at lambda 0.8 and 1.2 (or on
  a pump-current simulator), then after one deliberate trip of F2 (VM wire to 14.4 V for 1 s) and a one-hour rest;
  passes if the reading moves less than 0.01 lambda.
- **WB-12 Schottky diodes D40 / D41 directly on the op-amp outputs:** 100-200 pF and hot leakage; the op-amp may ring
  and the leakage adds a pump-current offset. Check: MCP6004 capacitive-load stability, bench scope. In the repo: not
  examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): JSCJ B5819W data sheet (Mar 2015): diode capacitance 120 pF at 4 V reverse;
  Microchip MCP6004 DS20001733L page 1: 45 degree phase margin (typical) with a 500 pF load. D40 sits on U101 pin 1
  (WB_PUMP) and D41 on pin 14 (WB_VM), both outputs (scripts/wideband.py). Their leakage is supplied by the op-amp
  outputs, not through R110, so it does not enter the pump-current sense as the item supposes. Measure: scope WB_PUMP
  and WB_VM with a running sensor at -20, 25 and 85 C; passes if overshoot is under 25 % with no ringing past 3
  cycles.
- **WB-13 The wideband's analog parts run from the shared +3V3** (FOME's module had its own regulator): SD-card and
  CAN current steps reach the op-amp supplies and the reference. Check: lambda noise on the bench while logging. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): In the files: U101, U105 and U102 run from the shared +3V3
  (scripts/wideband.py pads '4' / '5' / '24' etc. on '+3V3'); WB_VDDA comes from U103 REF3033 off +5V. Measure: lambda
  and Nernst raw values logged at 100 Hz with the engine at idle, first with the SD card idle, then while logging to
  it and with CAN at full load; passes if the lambda reading's standard deviation rises by less than 0.002.
- **WB-14 85 C-grade parts in the front end:** the op-amp (MCP6004-I) and the wideband MCU (F103, suffix 6), on a
  board 35-56 C above air (see thermal section). In the repo: not examined (only the main MCU was decided). Raised in
  1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Ratings read: Microchip MCP6004 DS20001733L page 4: industrial range -40 to
  +85 C, "industrial temperature devices operate over this extended temperature range [-40 to +125 C], but with
  reduced performance", T_J max 150 C. STM32F103C8T6: ST DS5319 Rev 18 ordering information "6 = Industrial
  temperature range, -40 to 85 C", Table 9: ambient -40 to 85 C at maximum power dissipation, -40 to 105 C at low
  dissipation, T_J -40 to 105 C. No board temperature was computed in this run (board_thermal.py not run,
  NOT_RUN.txt). Measure: U101 and U102 case temperature in the closed case at 60 C air, heater running; passes if U102
  stays under 85 C and U101 under 85 C (or the wideband reading meets WB-01 at that temperature).
- **WB-15 Supply-order clamp D30 at -40 C:** its forward drop may exceed the wideband MCU's 300 mV limit (see PWR-33).
  Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): The limit: ST DS5319 Rev 18 Table 9 note 2, "A maximum difference of 300 mV
  between VDD and VDDA can be tolerated during power-up and operation". The clamp: D30 BAT54WS, anode WB_VDDA, cathode
  +3V3 (scripts/wideband.py). Diodes DS30098 Rev. 14 Fig. 1 (typical) at -40 C: about 0.35 V at 0.1 mA and 0.38 V at 1
  mA, so even the typical drop is over 300 mV when cold (0.29 V at 1 mA at 25 C). Measure: board at -40 C, scope U102
  VDDA (pin 9) against VDD (pin 24) through key-off and a crank dip; passes if VDDA never exceeds VDD by more than
  0.30 V.
- **WB-16 Heater state while the wideband MCU is blank, in its bootloader, or while the main MCU is in reset** (its
  BOOT0 / reset lines come from PD10 / PD11, which float then). Is the heater switch's gate pulled down? Check: FOME's
  schematic for the pull-down; bench reset test. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): The gate is pulled down: scripts/wideband.py R125 1k WB_HTR_PWM -> WB_HTR_G,
  R126 1k WB_HTR_PWM -> GND, so with PB10 floating (blank part, reset, ROM bootloader) Q101's gate sits at 0 V through
  2k. While the main MCU is in reset PD10 / PD11 float: R129 (10k) holds the F103's BOOT0 low and its NRST is
  released, so the F103 runs its own firmware and the heater follows that firmware (WB-19). Measure: on a built board,
  heater current with the F103 blank, held in its ROM bootloader, and with the main MCU held in reset by SW2 for 60 s;
  passes if the current is zero in the first two and the firmware's normal behaviour in the third.
- **WB-17 Wideband watchdog is 4 s (2.7-5.3 s):** in a hang the heater can stay fully on for up to 5 s, thermal shock
  on a cold wet sensor. In the repo: stated as designed, not judged against the sensor's limits. Raised in 2 of 3
  reviews.
  **State: OPEN** (2026-12-21, 7ea0412): The timing holds: firmware/wideband/miata_f1/port.cpp: prescaler 128, reload
  1250, so 4.0 s at 40 kHz; ST DS5319 Rev 18 Table 25: f_LSI 30 / 40 / 60 kHz, so 2.7-5.3 s. A stop of either loop
  resets the controller and its heater output goes off (port.cpp comment; R126 pull-down, WB-16). Still to do: judge
  up to 5.3 s of the last duty against Bosch's LSU 4.9 heater limits (thermal shock with condensation); Bosch's data
  was not obtained.
- **WB-18 Wideband battery sense (R120 / R121, 100k / 10k) has no clamp:** check the pin in a 24 V jump start and a
  load dump, and the accuracy of the heater's supply compensation at 13-15 V. The reviewers disagree on whether it is
  at risk. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): scripts/wideband.py: R120 100k VBAT_IN -> WB_VBAT_DIV, R121 10k to GND, C106
  1u, into PB0, a standard (not five-volt tolerant) pin (ST DS5319 Rev 18 pin table, PB0 "I/O -"). At 24 V the pin
  sits at 2.18 V (board_checks.txt line 1914). Above VDD + 0.3 V the pin's diode conducts through 100k: under 0.5 mA
  up to 50 V, inside Table 7's +/-5 mA injected current; but Table 6 also gives 4.0 V absolute on such pins, and the
  pin's own diode drop is not given. Accuracy at 13-15 V: 1 % resistors and the REF3033 reference, about +/-1.5 %.
  Measure: an ISO 16750-2 load dump (test B, clamped by the board) on a built board with PB0 on a scope; passes if PB0
  stays under 4.0 V; and the reported battery voltage within 0.2 V of a meter at 13 and 15 V.
- **WB-19 Condensation pre-heat depends on a CAN "heating allowed" message:** behaviour with a broken bus or long
  cranking is known from emulation only. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): No hardware result exists and no emulation was run in this run
  (NOT_RUN.txt). Measure on a built board with a cold sensor: (a) CAN unplugged from the main MCU's side (or main MCU
  in reset): heater must stay off; (b) 30 s of cranking without start: the heater must stay at the firmware's
  condensation level and not ramp; (c) start: the ramp begins once rusEFI sends "heating allowed". Passes if all three
  hold.
- **WB-20 The wideband talks on the main MCU's CAN2,** which depends on CAN1's clock and filter setup; the wideband
  MCU's clock accuracy against 500 kbit/s over temperature is unchecked. Losing the reading turns closed loop off. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): In the files the wideband MCU clocks from its own 8 MHz crystal
  (firmware/wideband/miata_f1/mcuconf.h: HSE enabled, PLL from HSE; board.h "HSE: 8 MHz crystal Y101"), not from its
  RC oscillator; the main MCU uses PB12 / PB13 (CAN2) as rusEFI's first bus (miata_board.cpp
  miataBoardConfigOverrides()). Measure: log CAN error counters and wideband frame loss on a built board for 1 h at
  -20 C and at 85 C board temperature; passes with no lost frame and no error-passive state.
- **WB-21 Wideband CAN IDs (0x190 / 0x191, index 0) collide** with an external wideband or dash added on J5's CAN. In
  the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): Facts: the on-board controller is at CAN index 0 (boards/daughter/README.md
  line 418; firmware/README.md line 202) and J5 carries the same bus (scripts/mb_common.py AUX 1 / 11 CAN_L / CAN_H).
  No document warns that an added rusEFI-type wideband or a device using the same IDs must use another index
  (INSTALL.md, README.md searched for "index", "0x190", "external wideband"). Settling needs a line in INSTALL.md or
  an accepted limit; the ID values themselves were not read from the wideband protocol source in this run.
- **WB-22 rusEFI's own "Update wideband firmware" button carries the wrong image** and times out. Harmless, confusing.
  In the repo: recorded. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Recorded: firmware/README.md line 204 and VERIFICATION.md lines 366-368 (the
  button carries the F042 module's image; on the F103 "rusEFI's update times out without writing"). Measure on a built
  board: press "Update wideband firmware"; passes if it times out, the wideband keeps reporting, and wbo_uart_status
  is unchanged afterwards.
- **WB-23 Wideband flashing and settings.** A flash that fails mid-erase leaves the MCU blank, and recovery is only
  through the ECU because its debug pads are under the module; a mass erase wipes settings; the defaults (LSU 4.9,
  index 0) were never checked on real silicon for the current port. In the repo: partly recorded, open. Raised in 3 of
  3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): In the files: firmware/board/wideband_uart_flash.cpp uses the F103's ROM
  bootloader over USART3 (BOOT0 from PD10, NRST from PD11), mass-erases (which also clears settings, line 18) and
  writes 56 KB; the ROM bootloader cannot be erased, so a blank F103 should be recoverable through the same path. J102
  is covered once soldered (WB-24). Measure on a built board: cut power during the erase, then flash again; passes if
  the second flash succeeds and the controller reports LSU 4.9 at index 0.
- **WB-24 Debug pads J102 are bare copper on the module's underside, 0.1 mm above the motherboard.** On all four
  motherboards the bare +3V3, SWDIO, reset and SWCLK pads sit over the top-side ground pour, and the SWDIO pad
  overlaps a ground via; only the motherboard's solder mask separates them. (An earlier report of a 12 V track 0.06 mm
  from these pads on 2001-05 was a coordinate mistake: there is none.) README still calls J102 a fallback, but it is
  covered once the module is soldered flat. Effect: +3V3 shorted to ground under vibration, mask damage or a solder
  ball. Fix idea: a keep-out under J102, or mask the pads. Raised in 3 of 3 reviews.
  **State: OPEN** (2026-12-22): changed since the check below; check again in the next run. Daughterboard rev 0.16 has J102's six pads under solder mask
  (scripts/daughter_rev16.py).
  Before that, FAIL (2026-12-21, 7ea0412): Re-measured on copies of the board files with pcbnew. Offset checked on a pad
  pair: daughterboard J1 pad 1 (113.0, 52.75) + (14.5, 41.7) = 2001-05 JD1 pad 1 (127.5, 94.45). J102 is on B.Cu with
  B.Mask openings; its pads land at (221.73, 130.065) +3V3, (221.73, 131.335) WB_SWDIO, (223.0, 130.065) WB_NRST,
  (223.0, 131.335) WB_SWCLK. On all four motherboards each lies over filled F.Cu GND pour, and the GND via at (222.0,
  132.0), 0.7 mm, comes to 0.368 mm of the SWDIO pad's centre (pad radius 0.394 mm): they overlap in plan. README.md
  line 188 still reads "(J102) are a fallback"; boards/daughter/README.md line 45 says J102 can be reached only before
  the module is soldered.
- **WB-25 Lambda protection is on by default on every year** (0.15 lean for 0.5 s above 2500 rpm): a misreading
  wideband cuts power at full throttle. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Facts confirmed at 7ea0412: firmware/board/miata_board.cpp setProtections()
  sets lambdaProtectionEnable = true and lambdaMaxDeviationTable 0.15; it runs from miataAfterTuneDefaults(), i.e.
  after every year preset. rusEFI 1374bd07 default_fuel.cpp lines 338-341: min load 60, min rpm 2500, min TPS 50,
  timeout 0.5 s; lambda_monitor.cpp: no reading (sensor invalid) never cuts, a valid reading above target + 0.15 does.
  So a wideband that reads lean while valid cuts at full throttle. Whether it does depends on WB-01. Measure: on a
  car, log the on-board wideband against a calibrated reference wideband in the same exhaust from idle through
  full-throttle pulls; passes if they agree within 0.02 lambda at full load and the protection never trips on a
  correctly fuelled pull. Until then the default is an owner decision.
- **WB-26 Short-term fuel trim is on by default** and would chase a wrong reading. In the repo: not examined;
  long-term trim decision open. Raised in 1 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Confirmed in firmware/board/miata_board.cpp: fuelClosedLoopCorrectionEnabled =
  true; stft limits 10 % add / 10 % remove at idle and cruise, 10 % add / 5 % remove under load; the comment says
  rusEFI's own gates apply (after 60 s, coolant above 60 C, AFR 12-17). A wrong but valid reading can move fuel by
  those amounts. Measure as WB-25 (beside a reference wideband); passes if trims stay within +/-5 % at steady cruise
  on a car whose base table matches the reference.
- **WB-27 AEM's harness wire gauge is unpublished** (AEM asked on 2026-12-21, no answer recorded). Raised in 2 of 3
  reviews.
  **State: PASS** (2026-12-21, 94084ba): answered by the maker. AEM, by email to the owner on 2026-12-21: the 30-3427
  harness is wired in 22 AWG; AEM recommends a 5 A inline fuse; the draw is highest in the heat cycle, typically 3 A;
  replacement pins are those in the instruction manual (TODO.md, the item on the wideband plug's contacts). 22 AWG is
  the wire size JST gives the PUD contacts' 3 A rating for (JST PUD catalogue, page 1). Not answered: the insulation's
  temperature rating and the pin numbering. Still to do on a harness in hand: read the print on the wire.
- **WB-28 J2's position, the case opening it needs and reaching its latch** are not measured. In the repo: recorded in
  TODO. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): J2 sits at (142.0, 199.4) on all four motherboards (pcbnew), a side-entry
  header (JST PUD catalogue page 5: 12.7 mm deep, 8.5 mm high above the board). No case measurement exists. Measure on
  each year's case: fit the board, plug and unplug an AEM 30-3427 with the board in place; passes if the plug latches,
  the latch can be pressed with a finger, and the opening needed is written into INSTALL.md.
- **WB-29 Sensor position and angle:** INSTALL puts the LSU in the stock front boss with no caveat on mounting angle
  or exhaust temperature (condensation shock, overheating on track). Check: Bosch's installation rules against each
  year's boss. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): INSTALL.md section 6 step 1 puts the LSU 4.9 in the stock front boss with no
  word on mounting angle or exhaust temperature. Bosch's LSU 4.9 installation rules were not obtained in this run, and
  each year's boss angle is not in the files. Missing: Bosch's document, and each year's boss angle from a car.
- **WB-30 1999-2000: the sense wire runs 23 mm beside heater - on the motherboard** (see IGN-10). Raised in 1 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Confirmed and wider than stated (pcbnew, edge-to-edge gap on the same
  layer): on 1999-2000 LSU_UN runs 23.9 mm within 1.0 mm of LSU_HTR_N on F.Cu, closest 0.275 mm near (171.9, 196.1);
  LSU_VM also runs 9.9 mm beside it (0.275 mm near (201.8, 177.8)), and on 2001-05 LSU_VM 8.3 mm (0.365 mm near
  (197.1, 182.3)). Other years: under 1 mm of length. Measure on a 1999-2000 board with a sensor: log the Nernst
  voltage at 10 kHz with the heater PWM running and the heater wire unplugged; passes if the PWM-synchronous part is
  under 2 mV.
- **WB-31 Heater fuse F1 is a 30 V part on the battery input.** A PTC sees the whole supply across it once tripped;
  the battery input is clamped by the TVS D6 (SMCJ30A, scripts/design.py line 210), whose clamping voltage is
  above 30 V. A heater short during a load dump or a 24 V jump start with a tripped F1 may exceed its rating. Check:
  LUTE data sheet, D6 clamping voltage (track 1). In the repo: VERIFICATION.md lines 1454-1455 "PTC voltage ratings"
  says a PTC "only sees the full voltage once tripped; the TVSs keep transients near 33-35 V". Raised in the
  2026-12-21 run.
  **State: OPEN** (2026-12-21, 7ea0412): LUTE 2920L series data sheet (revision 2020, LCSC copy for C19078763):
  2920L500/30GR V max 30 Vdc, I max 40 A. scripts/mb_common.py: F1 VBAT_IN -> HTR_PWR. 24 V is inside 30 V; a
  suppressed 35 V load dump is not. The clamping voltage of D6 at the dump current was not read here (track 1's part).
  Missing: D6's clamping figure, and whether F1 can be tripped while the input is above 30 V.
- **WB-32 J2 is rated only -25 to +85 C, including its own temperature rise.** The board must start a car at -30 C or
  colder and VERIFICATION.md line 73 puts the board 23-43 C above the air around it at sustained high rpm; J2 carries
  up to about 3 A of heater current. Check: JST catalogue, a measurement of J2 in the closed case. In the repo: not
  examined. Raised in the 2026-12-21 run.
  **State: BENCH** (2026-12-21, 7ea0412): JST PUD catalogue (ePUD) page 1: "Temperature range: -25 C to +85 C
  (including temperature rise in applying electrical current)". Measure: J2 body temperature with the heater at its
  cold-start peak, board in the closed case at 60 C air; passes under 85 C. Below -25 C there is nothing to measure:
  the limit is the maker's; accept it or choose a part rated to -40 C.
- **WB-33 2001-05: the virtual-ground wire LSU_VM runs beside heater - on the motherboard,** like the sense wire on
  1999-2000 (WB-30): the heater PWM switches 0-14 V next to the reference of every lambda measurement. Check: board
  query; a Nernst / VM noise log with the heater running. In the repo: not examined. Raised in the 2026-12-21 run.
  **State: BENCH** (2026-12-21, 7ea0412): pcbnew on miata_mb_0105.kicad_pcb: LSU_VM runs 8.3 mm within 1.0 mm of
  LSU_HTR_N on F.Cu, closest 0.365 mm near (197.1, 182.3); on 1999-2000 9.9 mm at 0.275 mm (WB-30). Measure on a
  2001-05 board with a sensor: log WB_VM and the Nernst voltage at 10 kHz with the heater PWM running; passes if the
  PWM-synchronous part is under 2 mV.
