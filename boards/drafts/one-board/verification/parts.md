# Parts, pins, firmware and harness: paper check of the five one-board ECUs (2026-12-29)
No wrong pin, reversed diode or swapped harness wire was found. One part cannot be bought, two parts-list errors affect 1989-93, and the firmware needs a MAP scale change.

| Severity | Years | What happens | Evidence | Smallest fix | Confidence |
|---|---|---|---|---|---|
| **STOP (ordering)** | all | **U14 TLS115B0EJ (C3743696) has 0 in stock** (317 in the last audit), and so has its other code C540240. U14 makes V5_EXT: without it no throttle, coolant or air temperature reading. | JLCPCB and LCSC live, 2026-12-29 | Buy U14 elsewhere and consign it, or make the footprint take TPS7B4253QDDARQ1 too (C129339, 2,368 in stock): pad 4 to V5_EXT, pad 6 to GND, and C61 from 1 uF to at least 10 uF real capacitance, 50 V. Pads 4 and 6 are N.C. on the TLS115 (data sheet p. 6), so both parts then fit. | High on stock and pins; the substitute was not simulated |
| **Corrected 2026-12-30: leave it fitted,** 1993 California cars need it (R238 too); take it off for other automatics | 1989-93 | **R239 (0 ohm) carries an order code, so it gets fitted.** On an automatic it joins injector driver 4 to the transmission computer's wire 2Z, and the 1989-93 preset pulses that driver. The README says leave R238 and R239 empty. | net_8993: both C17477; dnp False and not excluded from the BOM in one8993.kicad_pcb | Clear both order codes and set DNP | High |
| **FIX** | 1989-93 | **R228 (270 ohm) has no order code, so it stays empty.** It is the kit throttle sensor's only 5 V supply (cavity 1N): throttle reads 0 all the time. | net_8993; README says it is needed | Order code C17590 (270 ohm 0805, 216,990 in stock) | High |
| **FIX (firmware)** | all | **MAP reads 1.2 % low at 100 kPa** (98.8; 29.4 at 30 kPa), so fuel is about 1-2 % lean before lambda correction. R29/R30 are now 27k/47k (ratio 1.5745); the firmware still uses 1.56. | net lists; miata_pins.h MIATA_ANALOG_DIVIDER; hand sum | In setMpx5700(): 0.1982 V and 4.657 V in place of 0.2 and 4.70. TPS and the others stay at 1.56 | High |
| **Settled 2026-12-30:** Mazda's 1996 and 2000 tables show both wires near ground when on, so the board and firmware are right | 1999-2000, maybe 1996-97 | **The A/C request may read backwards.** The board pulls the wire to 12 V through R221 (5.1k) and the firmware takes low as "on". The repo's own reading of Mazda's 2000 diagram inferred that 1P is 12 V on request and otherwise sits near ground through the condenser fan winding. If so, the ECU sees "A/C on" whenever it is off (compressor relay output, fan and idle-up commanded) and "off" when it is asked for. The firmware comment calls this case safe because the pull-up holds the wire high; that ignores the fan winding. Against it: one secondary source calls 1P a "ground input". For 1996-97 1K the same 12 V sense was inferred, but the firmware comment cites a terminal table saying low = on. | review/2026-11/kb/pinouts PIN-9900-B lines 34, 117 (inferred, not measured), PIN-9697-B line 30; miata_board.cpp setSwitchInputPolarity | Measure 1P and 1K with A/C off and on. If 12 V = on: leave R221 off and set the input active high for that year | Medium-low: the sources disagree |
| **WATCH** | 1999-2005 | **Knock signal is 5 dB smaller** than on the released boards (R48 47k to 22k, gain 5.7 to 3.2). Better headroom, but old thresholds do not carry over. | net lists | Set knock thresholds from a log on this board | High |
| **WATCH** | all | MPX5700AP: 421 in stock (known item D15) | JLCPCB live | Buy now | High |
| **WATCH** | all | Optional parts R220, R237, R243, D206 have a value, no order code and no DNP mark. "No code = not fitted" is only a convention, and R228 already fell through it. | kicad files | Set DNP on them | High |

## Firmware: does it run these boards?
Yes, with the year picked by hand. Every pin in miata_pins.h, the LED pins and the wideband port's pins match the nets (mcu.py). No jumper or hardware year detection exists in the code: the year is only the engine type chosen in TunerStudio, and **a blank board of any year starts as 1989-93**. On a 1999-2005 board that means wrong trigger settings until the year is picked.

Needed or advisable:
1. MAP scale (above). Required.
2. Build per board with `MIATA_DEFAULT_ENGINE` (board.mk has it) so a blank board starts as its own year. 2001-02 and 2003-05 share a board and still need a choice: a 2003-05 car on the 2001-02 preset never closes its main relay; a 2001-02 car on 2003-05 reads "key off" and gets no spark.
3. 1989-93: the fan wire 1R is now driven by the first fan output (on at 100 C, off at 96) instead of the second (95 / 91). The stock thermoswitch still works. Lower fanOnTemperature if wanted. The second fan output reaches nothing on this board.
4. connectors/daughterboard.yaml still offers VR1 / VR2 (PE13, PE12), which no longer exist. Remove them. On 1989-95 AUX1 has no harness wire.
5. Throttle calibration on 1989-93: the preset ends at about 3.3 V, the kit sensor reaches about 4.2-4.4 V. It must be calibrated.
6. Comments still name ZXMS6004, SN74LVC4245A, R38-R42 and JP3/JP4. check_pins.py, check_mcu_pins.py and the simulators read design.py, not these boards.

Polarity checked: DRV_EN_N low enables both 74HCT245 (OE low and DIR low = B to A, data sheet table 3), pulled up to 5 V by R71, open drain on a 5 V tolerant pin. The seven relay outputs, eight low sides and four ignition outputs are active high. 74HCT04 turns each pull-down on when its ignition output is off. The lamp gate comes straight from PE4. Ignition-key sense AN_VIGN reaches U1 pin 25 on all five boards (the earlier fault is fixed).

## Checked and fine
**Pin number to function to net** (S = maker's sheet opened; K = from knowledge or an earlier repo check, sheet not opened now)

| Part | Result |
|---|---|
| STM32F407VGT6 | S (ST pin data): all supply, VSS, VDDA, VREF+ (to filtered +3V3A), VBAT, two VCAP with 2.2 uF, NRST, BOOT0 and BOOT1 pulled down; CAN2, SPI2, USART3, USB, SWD, ADC1 and ADC3 on the right pins; EXTI lines 6, 7, 8, 9 do not collide |
| STM32F103C8T6 | S: all supplies, BOOT0 pulled down, PB2 grounded, TIM2_CH3 heater, TIM3_CH1 pump, CAN, USART1 crossed correctly to the main processor, three ESR drives on the right resistors |
| NCV8402AD (six) | S: 1 S1, 2 G1, 3 S2, 4 G2, 5-6 D2, 7-8 D1. Unused half of Q9 has its gate grounded |
| VND7NV04, VND14NV04 | S for 1 input, 2 drain (tab), 3 source on VND7NV04; K for VND14NV04 (same family) |
| TL431AQDBZR | S: 1 cathode, 2 reference, 3 anode. This is the TL431 order, not the TL432 one. Trip about 3.56 V |
| BCP53 | S: 1 base, 2 and tab collector (GND), 3 emitter (+3V3) |
| REF3033, LMV321 DBV, GS8551 SOT-23-5 | S: 1 in, 2 out, 3 GND; 1 IN+, 2 GND, 3 IN-, 4 out, 5 V+; 1 out, 2 VSS, 3 IN+, 4 IN-, 5 VDD. The two op-amps have different orders and each is wired to its own |
| LDL1117S33R | S: 1 GND, 2 and tab output, 3 input |
| LMR14020S, TLS115B0EJ | S: all pins, exposed pads to GND, TLS115 N.C. pins open |
| TC4427A, MCP6004, USBLC6-2SC6, USB-C | S: all pins; USB-C land pattern compared with the maker's drawing |
| 74HCT245, 74HCT04 | S: pin numbers and function table |
| TJA1042T/3, microSD socket, MPX5700AP | K; all three are wired as on the released boards |
| Diodes, TVS, LEDs, BAT54C | Pad 1 is the cathode on every two-pin diode and LED; every net runs the right way. BAT54C: anodes 1, 2, cathode 3 to +3V3 (S) |
| BOOT / RESET buttons | S: contact pairs match (upper two joined, lower two joined); lead tips land on the pads. Rated only to 70 C, matters only when pressed |
| Crystals | S: 20 pF type, 33 pF each side is right; land pattern fits. Start-up margin on the F407 about 10 against 5 needed (gm from memory) |
| L1 (cjiang FXL0530 on a Sunlord footprint) | S: maker's land pattern 2.2 / 6.0 / 2.5 mm, board 2.2 / 6.0 / 2.5 mm |

Unused inputs: U12 pins 15 and 18, U13 pins 11 and 13 are grounded; no op-amp is unused.

**Values and ratings.** All 80 order codes match the printed value and package. No wrong decade. Capacitors: 50 V parts on every 12 V net, 6.3 V only on +5V and +3V3, 16 V on VCAP. Resistors stay inside their rating in normal use; R221 and R222 (0603, 0.1 W) reach 0.11 W in a 24 V jump start with the switch closed. R228 shorted by the idle contact: 18.5 mA, 93 mW of 125 mW.

**Harness.** All connected cavities agree with the sources (harn.py for 1996-2005, the Mazda 1991 and 1994 sheets as read in review/2026-11/kb/pinouts for 1989-95). J201, J202, J205 and U202 have the same pads, rotation, side and place as on the released motherboards; those were compared pad by pad with Hellen and Speeduino footprints, so no mirroring crept in. J202 pin 1 = RT green, 2 heater -, 3 VM, 5 IP, 6 UN, 8 heater +: AEM order. J205 pin 1 is IGN3; pins 7-10 are now empty. Points to know:
- 1989-93: 1R is the only fan wire (Mazda 1991 sheet), correct now. 2T (pump) has no stock wire; the airflow meter runs the pump. 2L and 2M are safely joined: each car uses only one.
- 1994-95: 1L fan, 2S condenser fan, 1R EGR (left open). 2S and the four injector wires come from the rusEFI table (Mazda's 1994 and 1995 tables agree, checked 2026-12-30). Late-1995 cars may expect the ECU to drive the tachometer (JP205 open).
- 2003-05: Mazda's 2003 table prints the throttle on 4Y; that cavity does not exist in Mazda's own drawing, so 4V stands.
- Mazdaspeed 2004-05: 4R is a sensor there. Not supported, already in the README.

## The five net lists compared
Refs under 200 (the daughterboard part) are **identical** on all five. Every difference is in refs over 200:

| Difference | Why |
|---|---|
| J201 type and nets | harness of that year |
| F202, D201 cathode on IAC_12V (1999-2005) | the ECU feeds the idle valve there; earlier cars feed it from the main relay |
| F203, D202 on OCV_12V (2001-05); D202 to VBAT (1989-95) | cam valve fed by the ECU; purge valve fed by the car. 1996-2000 have a sensor heater on that output, no diode needed |
| D206, R243 (1999-2005) | optional alternator pull-up |
| JP205 (1989-95), JP206, R228, R238, R239 (1989-93) | tachometer, airflow meter wire, kit throttle sensor, extra injector wires |
| R237 1k 2512 against 2.2k 1206 | optional tachometer pull-up |
| VIGN_IN has a cavity on 1989-95 and 2001-05 only | 1996-2000 have no such wire; R14 holds the input low |
| H201-H206 | hole sizes of the two cases |

## Stock under 1000 (JLCPCB, 2026-12-29)
U14 C3743696 **0**; U202 MPX5700AP C90152 **421**. Harness headers, bought separately: 178780-1 **0**, 353830-5 **0**, 174917-6 **32**.
Next lowest: VND7NV04 1,489 (eight a board, so 186 boards), 1.5SMC16A 1,694, VND14NV04 2,164, LMR14020 2,328. All others are above 3,000; the list is jlc.json.

## Not checked
- Data sheets marked K above. NXP and Molex files could not be fetched. The TE and JST drawings were not opened; those footprints rest on the earlier comparisons.
- 1996-2000 wiring rests on secondary sources plus the diagram readings in the repo; I did not re-read the scans.
- Land patterns were compared with maker's drawings for the buttons, crystal, L1 and USB-C only. L2 is unchanged from the released board.
- The firmware was read, not built or run. rusEFI presets were read from the copy in another worktree.
- Pick-and-place rotations: no placement files exist for these boards yet.

## Files
mcu.py, harn.py, cmp.py + d1.py (against the released boards), pads.py, rot.py, jlc.py (stock), jlc.json, ds/ (data sheets).
