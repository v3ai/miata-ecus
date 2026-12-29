# On-board wideband: verification
Scope: U102, U101, U105, U103, Q101, J202 and their parts (68 parts). Values, part numbers and pins are identical on all five years (compared by script).
No wrong value and no wrong processor pin was found. The one must-fix is copper that is not drawn yet.

| # | Severity | Years | What happens | Evidence | Smallest fix | Confidence |
|---|---|---|---|---|---|---|
| 1 | STOP | all | All heater current runs through 0.15 mm tracks. Warm-up is about 2.1-2.3 A rms (AEM: 3 A typical): the track rises about 200 C at 2.25 A and may burn open; at the steady 1 A about 31 C | Measured: HTR_GND, Q101 pin 3 to J2-39: 0.5 mm F.Cu + one 0.6 mm via + 11 mm B.Cu, 100 % of the current, 40 mohm to NT201. LSU_HTR_N, Q101 tab to J2-37: one 1.2 mm long 0.15 mm neck. IPC-2221 formula (long track, so pessimistic for the short neck) | LSU_HTR_N and HTR_GND between Q101 and J2-37..40: at least 1.2 mm on F.Cu (12 C rise at 3 A) or a pour; if HTR_GND changes layer, 3 or more vias. The rest of both nets is already 1.2-1.6 mm | High. It belongs to the known "wide copper not drawn" item |
| 2 | FIX (record and firmware, not the board) | all | **The "40 C cold" item is wrong. Do not apply its calibration.** The sensor should run at about 776 C, not 740. Correcting for a 27 % error that is not there would run it about 40 C HOT | The old simulation assumed a 1.2 ms half period. The firmware loop has no 1 ms sleep; it toggles after each 96-sample ADC burst: 160 us plus maths (settings found in the built .bin). At 165-250 us ngspice gives a true 306-312 ohm when the firmware reads 300. The 10 ohm left over: firmware subtracts 11.6 ohm (R109 + F2), but R103 senses after R109, so only F2 is in the path | Delete the TODO calibration. Optional: VM_RESISTOR_VALUE 11.6 -> 1.6 in wideband_board_config.h; leaves about 2 ohm (1 C) | High on the timing. The sensor's own capacitance is not modelled: bench check with 300 ohm from LSU_UN to LSU_VM, expect about 289 reported |
| 3 | WATCH | all | Sensor common wire (J202-3) shorted to battery: 0.90 A through R109 = 8.3 W (0.25 W part) until F2 trips; 30 W at 24 V. R109 may burn before F2 opens. BUILD.md lists only R108 and R110 as repair parts | Simulated; F2 sheet: 1 s at 0.5 A. Trip time at 0.9 A (about 0.3 s) is my estimate | Add R109 (10 ohm, C17903) and F2 to the repair note | Medium |
| 4 | WATCH | all | Black sense wire (UN) broken at a cold start: the controller sees a cold sensor and ramps the heater to 12 V for up to 60 s; that overheats and probably kills the sensor | Simulated: open UN reads 11.9 kohm = "0 C"; heater_control.cpp stays in warm-up until its 60 s limit. Same in rusEFI's design | Firmware: stop if the reading is still over 5 kohm about 15 s into the ramp | Medium-high |
| 5 | WATCH | all | Heater - wire shorted to ground: heater fully on, about 26 W against 7.5 W; neither the firmware nor the 5 A F201 can stop it. The sensor is lost; the board survives | Net list: low-side switch, F201 alone in the feed | Accept (AEM and rusEFI also switch the low side) | High |
| 6 | WATCH | all | Green trim wire broken: reads falsely far from 1.0 and still marked valid (true 0.80 reads about 0.70 with a 100 ohm trim), so fuel trim leans the engine within its limits | Hand sum from R110 and the trim resistor; built into every LSU 4.9 design | Check harness continuity at installation | High |
| 7 | WATCH | all | That AEM's pin numbers match J202's is still not shown by any AEM paper | Colours and functions confirmed in AEM document 10-0310 page 2: green trim, white heater -, orange common, red pump, black sense, brown heater +. Pin numbers: only brown = 8 seen, in a search extract of an AEM sheet | Meter one harness before ordering | Medium |
Known and unchanged: trim or pump wire to battery burns R108 / R110 (2.5 W / 0.38 W at 14.4 V); J202 contacts are rated 3 A and F201 holds 5 A.

## Checked and fine
**Against the reference** (rusEFI rev C board file and firmware 27e115b, part by part): all dividers, gains and both references match. Differences:
- R110 62 for 61.9 ohm: 0.16 %. R124 2.7k for 3.3k: only a filter. R137, F2, D40, D41, D30 added: no effect in normal use.
- U105 GS8551 for AD8628: SOT23-5 pinout identical (data sheet p. 1), 30 uV offset, 1.8 MHz.
- +3V3 shared with the main processor instead of the module's own regulator: noise not simulated.

**Pins:** LQFP48 pads against board.h, io_pins.h, port.cpp: ADC PA0/PA2/PA3/PB0, pump PWM PA6, heater PB10, ESR PB5/6/7, LEDs PB8/9, CAN PA11/12, USART1 PA9/10, crystal: all match. ADC channel order, CAN timing and scale constants also found in miata_wbo_f103.bin.

**Pump loop** (sanity: 0.3212 V of DAC gives 0.9975 mA; the firmware says 1.000)
- Lambda 0.65 to air, trim 100 ohm to open: driver output 0.68-2.80 V, DAC 0.32-2.70 V, sense amp 0.065-2.89 V. Nothing clips. With a 30 ohm trim the 5.1 mA drive limits at lambda 0.68 and in free air; same in the reference.
- Bandwidth 398 Hz, the same as the reference; 355 Hz with F2 at its post-trip 15 ohm. Phase margin differs by 2 degrees at most. Absolute stability rests on an ASSUMED cavity model (stable up to about 10 V per mA s, not at 20), so the claim is "same as rusEFI's", not a proven margin.
- Virtual ground 1.650 V, no ringing with 50-400 ohm output resistance; 2 mA step moves the sensor side 20 mV, which the Nernst amplifier senses past.

**Accuracy** (Monte Carlo, 40000 boards, 1 % resistors, 60 C swing, trim 30-300 ohm; 3-sigma, board and firmware fit only, sensor tolerance extra):
| true lambda | reads | AFR error |
|---|---|---|
| 0.80 | 0.784-0.804 | -0.24 / +0.07 |
| 0.90 | 0.891-0.908 | -0.13 / +0.12 |
| 0.95 | 0.946-0.962 | -0.05 / +0.17 |
| 1.10 | 1.086-1.119 | -0.21 / +0.27 |
| 1.43 | 1.400-1.490 | -0.42 / +0.89 |

Main cause: mismatch of R111/R112/R115/R117. 0.1 % parts there would cut most of it; not needed. Firmware caps the reading at lambda 2.

**Heater** (model checked on ST table 4: rise 9.6 us against 9.7, fall 12.7 against 10.2)
- Cold pulses 5.3 A at 14.4 V. Kick with 10 uH of harness: 20.5 V, 30.5 V on a 24 V supply (clamp 40 V minimum). Q101 59-63 mohm at its 2.85-3.0 V input.
- Q101 loss about 0.4 W in warm-up, about 0.1 W steady: 27-37 C rise at 65-90 C/W. Firmware turns the heater off above 23 V.

**Heater noise through ground:** 3 A from NT201 to the car plug, one thin plane only: 0.13-0.19 mV between the Nernst amplifier's ground and the ADC ground, against 1215 mV. Pump current is a difference reading, so ground shift cancels. After fix 1 this stays true.

**Wire faults:** any wire to ground or to its neighbour: no part overloaded. Sense wire to 14.4 / 24 V: 0.5 / 0.9 mA into U101 (2 mA allowed). Unplugged while running: reads 11.9 kohm, heater stops after 0.5 s, reading marked invalid; it restarts only when the ECU withdraws and gives heater permission, or at power-up.

**Power-up:** VDDA leads VDD by at most 0.35-0.37 V, for as long as a slow +5 V ramp lasts, using the regulator's full-load 0.35 V drop (ST recommends 0.30 V; light-load drop is lower). D30 does its job.

**Programming and link:** PD8 -> PA10, PD9 <- PA9, PD10 -> BOOT0 (R129 pull-down), PD11 open drain -> NRST, BOOT1 grounded: correct for the ROM bootloader. Heater held off by R126 during reset, flashing and with a blank chip. CAN: U106 wired correctly, 500 kbit/s, 120 ohm fitted (R201).

## Not checked
Real sensor dynamics and electrode capacitance; +3V3 noise from SD and CAN; the image on real silicon; the exact maths time per loop (bounded: up to 400 us still gives under 5 C error); J202 against JST's drawing (taken from the December review).

Scripts: wb.py (circuit), t1 DC/AC, t2 resistance measurement, t3 Monte Carlo, t4 loop, t5 faults, t6 heater, t7 ground, t8 power-up, thin.py and dumpn.py copper. thin.py cannot solve LSU_HTR_N (Q101's tab pads count as separate), so that neck was read from dumpn.py. Outputs in t*.txt, data sheets in dl/.
