# Component audit, December 2026

Every part on the one-board design, one at a time: is it needed, and is there something simpler, better or cheaper?
334 parts on the daughterboard half and 48 on the motherboard half, all years. **No board has been changed.**

- Prices are JLCPCB's for 100 pieces, read on 2026-12-28. They leave out assembly and loading fees.
- Checked against the circuit source, the firmware and the makers' datasheets where they could be opened, with some circuit
  simulation. Then a second set of reviews tried to disprove each verdict. Nothing was measured on a real board.

## Urgent, whatever else you decide

**ZXMS6004FFTA, the relay and ignition pull-down switch (Q9-Q19, 11 per board), is out of stock** in every version.
Replacement: NCV8402A (C77755), 61,005 in stock and half the price, on a larger footprint.

## Recommended for the next layout: about $17.80 less per board

Of about $58.80 in JLCPCB-supplied parts on a 1996-97 board.

| Change | Saves | What it takes |
|---|---|---|
| MAP sensor U2 to MPXHZ6400AC6T1 | $10.50 | New footprint, 2-2.5 mm hose stub with strain relief, new pressure scale in the firmware and in old tunes. 400 kPa limit |
| Q9-Q19 to NCV8402A | $2.61 | Larger footprint; scope the ignition outputs |
| Wideband amplifier U105 to GS8551 | $1.68 | Same pins |
| Remove 43 daughterboard parts | $1.33 | 27 are the unused magnetic-sensor circuit; also the second 5 V supply U3 |
| BAT54WS and BAT54S clamps to BAT54C | $0.93 | Two channels share a part, so some parts move |
| USB-C connector | $0.54 | Nearly the same footprint |
| Q20, D6 from other makers; U11, U12 to 74HCT245 | $0.22 | U11/U12 is for heat, not price: today's part stops at 85 C |

Free improvements at the same time: move C4 to processor pin 28, which has no capacitor near it; R48 to 22k (knock signal
clips); R160 to 220 ohm (check-engine switch is under-driven).

## Leave off on some years

| Years | Parts | Saves |
|---|---|---|
| 1989-93 | Q3, Q4, D44, D45, D48, D49: injectors 3 and 4 have no wire | $3.53 |
| 1996-2000 | R13, R14, C29, D39, D8, D12: the ignition-sense wire does not exist | about $0.25 |
| 1989-97 | Knock circuit, 12 parts: only reaches the add-on plug | $0.12, but drops an advertised feature |

## Needs a bench test first

NCV8401B in place of VND7NV04 for Q1-Q8 would save another **$6.11**. It switches off more slowly and lets more current
through a short. Test injector dead time, and a half-shorted wire against the board's track width.

## Ideas that failed

- **Simpler ignition outputs** (14 fewer parts, $2.10): a coil wire leaking to 12 V could hold a coil on.
- **Dropping the relay level shifter U12:** the new switch has no guaranteed figure at 3.3 V.
- **Dropping the input damper R7/C16:** the regulator would see 39 V instead of 33 V on a spike, against a 40 V limit.
- **Dropping R135:** the ECU could no longer update the wideband reliably.
- **Sharing one CAN chip:** a stuck wideband could silence the ECU's CAN.
- **Cheaper heater switch Q101:** too slow for the warm-up pulses.

## Your choice

Boost output, flex-fuel input, nitrous input, extra air-fuel input, microSD card (about $0.62), BOOT and RESET buttons, two
of the status lights. All work; each is only worth keeping if you want the feature.

## Every part

Verdicts: **KEEP**, **REMOVE**, **SWAP** (different part or value), **SIMPLIFY**, **MOVE**, **TEST** (bench test first),
**BY YEAR** (leave off where unused), **CHOICE** (yours). "-" means no JLCPCB part is fitted there.

### Processor

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| U1 | STM32F405VGT6 | $5.049 | SWAP (done 2026-12-28) | Now the STM32F407VGT6, $3.571: the same chip with two unused extras, and more in stock. The firmware is built for it. Earlier review rejected clone chips; no cheaper one has the pins and memory |
| C1 | 100n | $0.004 | KEEP | ST asks for one 100n at each supply pin; these are the ones at pins 100, 6, 11/19, 50 and 75 |
| C2 | 100n | $0.004 | KEEP | ST asks for one 100n at each supply pin; these are the ones at pins 100, 6, 11/19, 50 and 75 |
| C3 | 100n | $0.004 | KEEP | ST asks for one 100n at each supply pin; these are the ones at pins 100, 6, 11/19, 50 and 75 |
| C5 | 100n | $0.004 | KEEP | ST asks for one 100n at each supply pin; these are the ones at pins 100, 6, 11/19, 50 and 75 |
| C6 | 100n | $0.004 | KEEP | ST asks for one 100n at each supply pin; these are the ones at pins 100, 6, 11/19, 50 and 75 |
| C4 | 100n | $0.002 | MOVE | Sits beside C5 at pin 50 while pin 28 has nothing within 7.8 mm. Same part, move it to pin 28 |
| C7 | 4.7u | $0.009 | KEEP | The one 4.7u bulk capacitor ST asks for |
| C8 | 4.7u | $0.009 | REMOVE | Second bulk capacitor. C7, C63 and C68 (204u together) already do this job on the same plane |
| C9 | 2.2u | $0.008 | KEEP | The chip's core regulator needs both 2.2u capacitors to run |
| C10 | 2.2u | $0.008 | KEEP | The chip's core regulator needs both 2.2u capacitors to run |
| C11 | 1u | $0.009 | KEEP | Clean supply for the analogue measurements. Place C12 at the VDDA pin at the next layout |
| C12 | 100n | $0.004 | KEEP | Clean supply for the analogue measurements. Place C12 at the VDDA pin at the next layout |
| FB1 | BLM18PG221 | $0.015 | SWAP | C14709 is a "basic" part, which saves a loading fee. It filters somewhat less (120 against 220 ohm), so check the analogue noise once |
| Y1 | 8MHz | $0.184 | KEEP | USB and CAN need crystal accuracy; the internal oscillator is too loose |
| C13 | 33p | $0.009 | KEEP | USB and CAN need crystal accuracy; the internal oscillator is too loose |
| C14 | 33p | $0.009 | KEEP | USB and CAN need crystal accuracy; the internal oscillator is too loose |
| R1 | 10k | $0.001 | KEEP | Holds BOOT0 low so the ECU always starts its firmware |
| R72 | 10k | $0.001 | KEEP | BOOT1 must be low for the BOOT button to reach the USB loader |
| C15 | 100n | $0.004 | KEEP | Keeps noise off the reset pin |
| SW1 | BOOT | $0.020 | CHOICE | Only used for recovery flashing. You asked for these, so they stay unless you say otherwise ($0.04) |
| SW2 | RESET | $0.020 | CHOICE | Only used for recovery flashing. You asked for these, so they stay unless you say otherwise ($0.04) |
| J3 | SWD | - | KEEP | Bare copper, no part fitted, no cost. The only way in if USB flashing fails |

### Lights

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| D1 | GREEN | $0.012 | KEEP | "Running" light: shows the firmware is alive |
| R2 | 1k | $0.002 | KEEP | "Running" light: shows the firmware is alive |
| D2 | BLUE | $0.011 | CHOICE | Communication light. TunerStudio shows the same; it cannot be seen in a closed case |
| R3 | 1k | $0.002 | CHOICE | Communication light. TunerStudio shows the same; it cannot be seen in a closed case |
| D3 | YELLOW | $0.011 | CHOICE | Warning light. The check-engine lamp shows the same |
| R4 | 1k | $0.002 | CHOICE | Warning light. The check-engine lamp shows the same |
| D4 | RED | $0.008 | KEEP | Error light, driven by the processor |
| R5 | 1k | $0.002 | KEEP | Error light, driven by the processor |
| D5 | GREEN | $0.012 | KEEP | The one light that works without the processor, so the first thing to look at on a dead ECU |
| R6 | 1k | $0.002 | KEEP | The one light that works without the processor, so the first thing to look at on a dead ECU |

### Power supply

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| D6 | SMCJ30A | $0.243 | SWAP | Needed: absorbs battery spikes. The same SMCJ30A from another maker is $0.13 rather than $0.24 (C408374). Check its forward surge rating first; it also carries the current if the battery is reversed |
| D7 | SS34 | $0.034 | KEEP | Reverse-battery protection |
| D8 | B5819W | $0.024 | BY YEAR | Lets the ignition wire power the ECU; needed for the 2001-05 self-held main relay. On 1996-2000 that wire reaches no pin, so leave it out there |
| F1 | BSMD1812-110-33V | $0.057 | KEEP | Resettable fuse, protects the board's own tracks |
| D12 | SMAJ33A | $0.111 | BY YEAR | Catches spikes arriving on the ignition wire: the regulator sees 52 V with it, 64 V without. No such wire on 1996-2000, so it can go there |
| R7 | 1 | $0.003 | KEEP | I expected to remove these. On a 60 V, 2 ohm spike, simulated with worst-case parts, the regulator sees 33 V with them and 39 V without, against a 40 V limit |
| C16 | 10u/50V | $0.060 | KEEP | I expected to remove these. On a 60 V, 2 ohm spike, simulated with worst-case parts, the regulator sees 33 V with them and 39 V without, against a 40 V limit |
| L1 | 2.2uH | $0.124 | KEEP | Does nothing for spikes (simulated), but keeps the regulator's switching noise off the car's wiring and radio |
| C17 | 10u/50V | $0.060 | KEEP | Both needed: without C18 the same spike reaches 38 V rather than 33 V |
| C18 | 10u/50V | $0.060 | KEEP | Both needed: without C18 the same spike reaches 38 V rather than 33 V |
| C71 | 100n | $0.004 | KEEP | High-frequency capacitor at the regulator's input pin |
| U2 | LMR14020 | $0.453 | KEEP | $0.45, survives 40 V and works down to 4 V while cranking |
| C19 | 100n | $0.004 | KEEP | The regulator cannot switch without it |
| R8 | 10k | $0.001 | KEEP | Sets the switching frequency, about 2.2 MHz, above the AM band |
| C20 | 10n | $0.005 | KEEP | Sets the soft start |
| D9 | B360A | $0.088 | KEEP | Must be a 60 V part; the SS34 used elsewhere is only 40 V |
| L2 | 10uH | $0.054 | KEEP | The regulator's main inductor, already cheap ($0.05) |
| R9 | 68k | $0.002 | KEEP | Set the 5 V output |
| R10 | 12k | $0.002 | KEEP | Set the 5 V output |
| C21 | 220p | $0.007 | KEEP | Keeps the regulator's loop stable |
| C22 | 10u | $0.022 | KEEP | The regulator needs this much output capacitance to stay stable; the maker's example uses 47u and this board has 40u with C26 |
| C23 | 10u | $0.022 | KEEP | The regulator needs this much output capacitance to stay stable; the maker's example uses 47u and this board has 40u with C26 |
| C59 | 10u | $0.022 | KEEP | The regulator needs this much output capacitance to stay stable; the maker's example uses 47u and this board has 40u with C26 |
| D10 | B5819W | $0.024 | KEEP | Lets the ECU run from USB alone without feeding the laptop |
| U4 | LDL1117S33R | $0.378 | KEEP | The $0.16 basic AMS1117 drops out sooner while cranking and is not specified for ceramic output capacitors |
| C26 | 10u | $0.022 | KEEP | Input of the 3.3 V regulator, and part of the 5 V total (see C22) |
| C27 | 10u | $0.022 | KEEP | Input and output capacitors the 3.3 V regulator needs |
| U3 | TLS115B0EJ | $0.974 | REMOVE | A second protected 5 V supply that feeds only the on-board MAP sensor, on every version. Feed the sensor from +5V through a ferrite bead and keep C1 at the sensor. No loss of accuracy; U3 only copies +5V. 317 left in stock |
| C24 | 1u | $0.009 | REMOVE | Only serve U3 |
| C25 | 1u | $0.009 | REMOVE | Only serve U3 |
| U14 | TLS115B0EJ | $0.974 | KEEP | Same part, but this one feeds the sensors out in the car: a chafed wire must not take the ECU down |
| C61 | 1u | $0.009 | KEEP | U14 needs both to be stable |
| C62 | 1u | $0.009 | KEEP | U14 needs both to be stable |
| U15 | TL431AIDBZR | $0.072 | KEEP | Holds the 3.3 V rail down if a wiring fault pushes current into it (0.2-0.4 A from the wideband lead). Q20 only: see the swap note below |
| Q20 | BCP53-16 | $0.153 | SWAP | The clamp is needed (see U15), this maker is thin: BCP53 C18737 is $0.085 rather than $0.153, 62,024 in stock rather than 1,259 |
| R141 | 1k | $0.002 | KEEP | Holds the 3.3 V rail down if a wiring fault pushes current into it (0.2-0.4 A from the wideband lead). Q20 only: see the swap note below |
| R142 | 5.1k | $0.002 | KEEP | Holds the 3.3 V rail down if a wiring fault pushes current into it (0.2-0.4 A from the wideband lead). Q20 only: see the swap note below |
| R143 | 12k | $0.002 | KEEP | Holds the 3.3 V rail down if a wiring fault pushes current into it (0.2-0.4 A from the wideband lead). Q20 only: see the swap note below |
| C63 | 100u | $0.068 | KEEP | Holds the 3.3 V rail down if a wiring fault pushes current into it (0.2-0.4 A from the wideband lead). Q20 only: see the swap note below |
| C68 | 100u | $0.068 | KEEP | Holds the 3.3 V rail down if a wiring fault pushes current into it (0.2-0.4 A from the wideband lead). Q20 only: see the swap note below |

### Battery and ignition sensing

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| R11 | 33k | $0.003 | KEEP | Battery voltage, needed for injector timing |
| R12 | 6.8k | $0.001 | KEEP | Battery voltage, needed for injector timing |
| C28 | 100n | $0.002 | KEEP | Battery voltage, needed for injector timing |
| R13 | 33k | $0.003 | BY YEAR | Ignition-switch sensing. Only the 2003-05 setup uses it. The wire does not exist on 1996-2000, and on 1989-95 it carries the START signal, which the firmware ignores. Fit on 2001-05 only |
| R14 | 6.8k | $0.001 | BY YEAR | Ignition-switch sensing. Only the 2003-05 setup uses it. The wire does not exist on 1996-2000, and on 1989-95 it carries the START signal, which the firmware ignores. Fit on 2001-05 only |
| C29 | 100n | $0.002 | BY YEAR | Ignition-switch sensing. Only the 2003-05 setup uses it. The wire does not exist on 1996-2000, and on 1989-95 it carries the START signal, which the firmware ignores. Fit on 2001-05 only |
| D38 | BAT54WS | $0.107 | SWAP | Needed. Use BAT54C (C14308 or C37704, $0.012-0.028) in place of BAT54WS at $0.107 |
| D39 | BAT54WS | $0.107 | BY YEAR | Clamp for the ignition sensing. Fit on 2001-05 only, as half of a BAT54C |

### Sensor inputs

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| R27 | 5.6k | $0.002 | KEEP | Throttle: divider and noise filter |
| R28 | 10k | $0.001 | KEEP | Throttle: divider and noise filter |
| C36 | 10n | $0.003 | KEEP | Throttle: divider and noise filter |
| R29 | 5.6k | $0.002 | KEEP | MAP divider. Right for the new sensor. If the MPX5700 stays, change to 22k/39k: today they draw 0.30 mA against its 0.1 mA rating |
| R30 | 10k | $0.001 | KEEP | MAP divider. Right for the new sensor. If the MPX5700 stays, change to 22k/39k: today they draw 0.30 mA against its 0.1 mA rating |
| C37 | 10n | $0.003 | KEEP | MAP noise filter |
| D20 | BAT54WS | $0.107 | REMOVE | The MAP signal never leaves the board and peaks at 3.1-3.4 V here; the pin stands 4.0 V |
| R31 | 5.6k | $0.002 | KEEP | Coolant temperature: pull-up, divider and filter |
| R32 | 10k | $0.001 | KEEP | Coolant temperature: pull-up, divider and filter |
| R33 | 2.7k | $0.002 | KEEP | Coolant temperature: pull-up, divider and filter |
| C38 | 10n | $0.003 | KEEP | Coolant temperature: pull-up, divider and filter |
| R34 | 5.6k | $0.002 | KEEP | Air temperature: pull-up, divider and filter |
| R35 | 10k | $0.001 | KEEP | Air temperature: pull-up, divider and filter |
| R36 | 2.7k | $0.002 | KEEP | Air temperature: pull-up, divider and filter |
| C39 | 10n | $0.003 | KEEP | Air temperature: pull-up, divider and filter |
| R37 | 5.6k | $0.002 | CHOICE | Extra external air-fuel input, only on add-on plug J5. The built-in wideband makes it a spare |
| R38 | 10k | $0.001 | CHOICE | Extra external air-fuel input, only on add-on plug J5. The built-in wideband makes it a spare |
| C40 | 10n | $0.003 | CHOICE | Extra external air-fuel input, only on add-on plug J5. The built-in wideband makes it a spare |
| R39 | 5.6k | $0.002 | KEEP | AUX1, wired on every year |
| R40 | 10k | $0.001 | KEEP | AUX1, wired on every year |
| C41 | 10n | $0.003 | KEEP | AUX1, wired on every year |
| R41 | 5.6k | $0.002 | KEEP | AUX2, wired on every year |
| R42 | 10k | $0.001 | KEEP | AUX2, wired on every year |
| C42 | 10n | $0.003 | KEEP | AUX2, wired on every year |
| R43 | 5.6k | $0.002 | KEEP | AUX3, wired on every year (through JP6 on 1989-95) |
| R44 | 10k | $0.001 | KEEP | AUX3, wired on every year (through JP6 on 1989-95) |
| C43 | 10n | $0.003 | KEEP | AUX3, wired on every year (through JP6 on 1989-95) |
| D19 | BAT54WS | $0.107 | SWAP | Needed against 12 V on a sensor wire. Use BAT54C, two channels in each |
| D21 | BAT54WS | $0.107 | SWAP | Same swap. BAT54C leaks a little more when hot, so in an 85 C case the coolant and air readings could be a degree or two lower |
| D22 | BAT54WS | $0.107 | SWAP | Same swap. BAT54C leaks a little more when hot, so in an 85 C case the coolant and air readings could be a degree or two lower |
| D23 | BAT54WS | $0.107 | SWAP | Needed against 12 V on a sensor wire. Use BAT54C, two channels in each |
| D24 | BAT54WS | $0.107 | SWAP | Needed against 12 V on a sensor wire. Use BAT54C, two channels in each |
| D25 | BAT54WS | $0.107 | SWAP | Needed against 12 V on a sensor wire. Use BAT54C, two channels in each |
| D26 | BAT54WS | $0.107 | SWAP | Needed against 12 V on a sensor wire. Use BAT54C, two channels in each |

### Knock

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| U8 | LMV321IDBVR | $0.088 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| R48 | 47k | $0.003 | SWAP | Change 47k to 22k (C25768, 0402): it now clips above about 0.29 V from the sensor. The knock threshold must drop by 5 dB to match. On 1989-97 it goes with the rest of the knock circuit |
| R138 | 2.2k | $0.001 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| C44 | 100n | $0.004 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| R45 | 100k | $0.002 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| R46 | 100k | $0.002 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| R47 | 100k | $0.002 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| C45 | 1u | $0.009 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| R49 | 10k | $0.001 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| R50 | 330 | $0.001 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| C46 | 10n | $0.005 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |
| C47 | 100n | $0.004 | BY YEAR | Knock circuit. The harness has a knock wire only on 1999-2005; on 1989-97 it reaches just the add-on plug. Leaving it off there saves about $0.12 but drops an advertised feature |

### Spare magnetic (VR) sensor inputs

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| U9 | LM2903DR | $0.068 | REMOVE | Conditions magnetic crank sensors. No year's harness reaches this circuit, only J5 pins 7-10; crank and cam use the Hall inputs. Removing it frees two processor pins |
| D15 | BAT54S | $0.011 | REMOVE | VR input clamps, only serve U9 |
| D16 | BAT54S | $0.011 | REMOVE | VR input clamps, only serve U9 |
| D17 | BAT54S | $0.011 | REMOVE | VR input clamps, only serve U9 |
| D18 | BAT54S | $0.011 | REMOVE | VR input clamps, only serve U9 |
| R51 | 5.1k | $0.003 | REMOVE | VR input resistors, only serve U9 |
| R52 | 5.1k | $0.003 | REMOVE | VR input resistors, only serve U9 |
| R53 | 5.1k | $0.003 | REMOVE | VR input resistors, only serve U9 |
| R54 | 5.1k | $0.003 | REMOVE | VR input resistors, only serve U9 |
| R56 | 5.1k | $0.003 | REMOVE | VR input resistors, only serve U9 |
| R57 | 5.1k | $0.003 | REMOVE | VR input resistors, only serve U9 |
| R58 | 5.1k | $0.003 | REMOVE | VR input resistors, only serve U9 |
| R59 | 5.1k | $0.003 | REMOVE | VR input resistors, only serve U9 |
| R55 | 10k | $0.001 | REMOVE | U9 output pull-ups and hysteresis |
| R60 | 10k | $0.001 | REMOVE | U9 output pull-ups and hysteresis |
| R77 | 1M | $0.001 | REMOVE | U9 output pull-ups and hysteresis |
| R78 | 1M | $0.001 | REMOVE | U9 output pull-ups and hysteresis |
| R73 | 100k | $0.001 | REMOVE | VR bias network |
| R74 | 100k | $0.001 | REMOVE | VR bias network |
| R75 | 100k | $0.001 | REMOVE | VR bias network |
| R76 | 100k | $0.001 | REMOVE | VR bias network |
| R79 | 10k | $0.001 | REMOVE | VR bias network |
| R80 | 10k | $0.001 | REMOVE | VR bias network |
| C48 | 1n | $0.008 | REMOVE | VR filter, bias and supply capacitors |
| C49 | 1n | $0.008 | REMOVE | VR filter, bias and supply capacitors |
| C50 | 100n | $0.004 | REMOVE | VR filter, bias and supply capacitors |
| C60 | 100n | $0.002 | REMOVE | VR filter, bias and supply capacitors |

### Crank and cam inputs

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| R61 | 4.7k | $0.001 | KEEP | Crank signal: series resistor, filter, clamp. The clamp is a 1-cent basic part |
| C51 | 1n | $0.002 | KEEP | Crank signal: series resistor, filter, clamp. The clamp is a 1-cent basic part |
| D13 | 1N4148WS | $0.010 | KEEP | Crank signal: series resistor, filter, clamp. The clamp is a 1-cent basic part |
| R63 | 4.7k | $0.001 | KEEP | Cam signal: same |
| C52 | 1n | $0.002 | KEEP | Cam signal: same |
| D14 | 1N4148WS | $0.010 | KEEP | Cam signal: same |
| R62 | 1k | $0.002 | KEEP | Pull-ups; the Hall sensors only pull down |
| R64 | 1k | $0.002 | KEEP | Pull-ups; the Hall sensors only pull down |
| D35 | BAT54A | $0.010 | KEEP | Keeps a shorted crank wire from killing the cam pull-up, and battery out of the 5 V rail |

### Switch, flex and nitrous inputs

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| R65 | 22k | $0.001 | KEEP | Switch input 1 (12 V to 3.3 V) |
| R66 | 10k | $0.001 | KEEP | Switch input 1 (12 V to 3.3 V) |
| C53 | 10n | $0.003 | KEEP | Switch input 1 (12 V to 3.3 V) |
| D27 | 1N4148WS | $0.010 | KEEP | Switch input 1 (12 V to 3.3 V) |
| R67 | 22k | $0.001 | KEEP | Switch input 2 |
| R68 | 10k | $0.001 | KEEP | Switch input 2 |
| C54 | 10n | $0.003 | KEEP | Switch input 2 |
| D28 | 1N4148WS | $0.010 | KEEP | Switch input 2 |
| R69 | 22k | $0.001 | KEEP | Switch input 3 |
| R70 | 10k | $0.001 | KEEP | Switch input 3 |
| C55 | 10n | $0.003 | KEEP | Switch input 3 |
| D29 | 1N4148WS | $0.010 | KEEP | Switch input 3 |
| R139 | 10k | $0.001 | CHOICE | Flex-fuel sensor input, only on J5. Cheap and commonly wanted, so I would keep it |
| C72 | 1n | $0.002 | CHOICE | Flex-fuel sensor input, only on J5. Cheap and commonly wanted, so I would keep it |
| R140 | 10k | $0.001 | CHOICE | Nitrous arming input, only on J5. Few owners will use it |
| C73 | 10n | $0.003 | CHOICE | Nitrous arming input, only on J5. Few owners will use it |
| D36 | BAT54S | $0.011 | SWAP | One BAT54C can protect both: below-ground faults reach the pin at 1.4 mA through 10k, within its 5 mA rating. Lets BAT54S leave the parts list |
| D37 | BAT54S | $0.011 | SWAP | One BAT54C can protect both: below-ground faults reach the pin at 1.4 mA through 10k, within its 5 mA rating. Lets BAT54S leave the parts list |

### Injector, idle, VVT, boost and alternator drivers

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| Q1 | VND7NV04TR-E | $1.549 | TEST | NCV8401B (C604055) has the same pin order at $0.79 rather than $1.55. But the injector stays open about 0.09 ms longer (dead time must be reset), and it lets 30 A through a short, not 9 A. A half-shorted wire could overheat a board track: test that first |
| Q2 | VND7NV04TR-E | $1.549 | TEST | NCV8401B (C604055) has the same pin order at $0.79 rather than $1.55. But the injector stays open about 0.09 ms longer (dead time must be reset), and it lets 30 A through a short, not 9 A. A half-shorted wire could overheat a board track: test that first |
| Q3 | VND7NV04TR-E | $1.549 | BY YEAR | Injectors 3 and 4. On 1989-93 no wire reaches them: leave them off there. Elsewhere the same swap as Q1, after testing |
| Q4 | VND7NV04TR-E | $1.549 | BY YEAR | Injectors 3 and 4. On 1989-93 no wire reaches them: leave them off there. Elsewhere the same swap as Q1, after testing |
| Q5 | VND7NV04TR-E | $1.549 | TEST | Same swap for idle valve and VVT/purge; at 200-300 Hz the slower edges are acceptable on paper |
| Q6 | VND7NV04TR-E | $1.549 | TEST | VVT (2001-05), front oxygen sensor heater (1996-2000), purge (1989-95). Same swap; slower edges are fine at 200-300 Hz on paper |
| Q7 | VND7NV04TR-E | $1.549 | TEST | Boost valve, only on J5. Same swap, or leave it off if you drop boost |
| Q8 | VND7NV04TR-E | $1.549 | TEST | Alternator field (1999-2005) or PRC solenoid. Same swap |
| U11 | SN74LVC4245APWR | $0.296 | SWAP | 74HCT245 (Nexperia, C5980) does this with one supply. The price is the same; the gain is temperature: the present part stops at 85 C. Check that sheet, which I could not open. New footprint |
| C57 | 100n | $0.002 | KEEP | U11's 5 V supply capacitor |
| C58 | 100n | $0.002 | REMOVE | Only needed for U11's second supply, which the 74HCT245 does not have |
| R71 | 10k | $0.001 | KEEP | Holds every driver off until the firmware is ready |
| R19 | 10k | $0.001 | SIMPLIFY | Needed (drivers off with no signal), but eight resistors can be two 4-packs already on the parts list (C29718) |
| R20 | 10k | $0.001 | SIMPLIFY | Needed (drivers off with no signal), but eight resistors can be two 4-packs already on the parts list (C29718) |
| R21 | 10k | $0.001 | SIMPLIFY | Needed (drivers off with no signal), but eight resistors can be two 4-packs already on the parts list (C29718) |
| R22 | 10k | $0.001 | SIMPLIFY | Needed (drivers off with no signal), but eight resistors can be two 4-packs already on the parts list (C29718) |
| R23 | 10k | $0.001 | SIMPLIFY | Needed (drivers off with no signal), but eight resistors can be two 4-packs already on the parts list (C29718) |
| R24 | 10k | $0.001 | SIMPLIFY | Needed (drivers off with no signal), but eight resistors can be two 4-packs already on the parts list (C29718) |
| R25 | 10k | $0.001 | SIMPLIFY | Needed (drivers off with no signal), but eight resistors can be two 4-packs already on the parts list (C29718) |
| R26 | 10k | $0.001 | SIMPLIFY | Needed (drivers off with no signal), but eight resistors can be two 4-packs already on the parts list (C29718) |
| R152 | 220 | $0.002 | KEEP | The driver's datasheet requires at least 150 ohm here |
| R153 | 220 | $0.002 | KEEP | The driver's datasheet requires at least 150 ohm here |
| R154 | 220 | $0.002 | KEEP | The driver's datasheet requires at least 150 ohm here |
| R155 | 220 | $0.002 | KEEP | The driver's datasheet requires at least 150 ohm here |
| R156 | 220 | $0.002 | KEEP | The driver's datasheet requires at least 150 ohm here |
| R157 | 220 | $0.002 | KEEP | The driver's datasheet requires at least 150 ohm here |
| R158 | 220 | $0.002 | KEEP | The driver's datasheet requires at least 150 ohm here |
| R159 | 220 | $0.002 | KEEP | The driver's datasheet requires at least 150 ohm here |
| D42 | ES1D | $0.011 | KEEP | Take the injectors' turn-off energy. Without them one 1989-93 driver would take about 3.7 W |
| D43 | ES1D | $0.011 | KEEP | Take the injectors' turn-off energy. Without them one 1989-93 driver would take about 3.7 W |
| D44 | ES1D | $0.011 | BY YEAR | Injector 3 and 4 clamps. Leave off on 1989-93, with Q3 and Q4. Needed on the rest |
| D45 | ES1D | $0.011 | BY YEAR | Injector 3 and 4 clamps. Leave off on 1989-93, with Q3 and Q4. Needed on the rest |
| D46 | 1.5SMC16A | $0.206 | KEEP | Take the injectors' turn-off energy. Without them one 1989-93 driver would take about 3.7 W |
| D47 | 1.5SMC16A | $0.206 | KEEP | Take the injectors' turn-off energy. Without them one 1989-93 driver would take about 3.7 W |
| D48 | 1.5SMC16A | $0.206 | BY YEAR | Injector 3 and 4 clamps. Leave off on 1989-93, with Q3 and Q4. Needed on the rest |
| D49 | 1.5SMC16A | $0.206 | BY YEAR | Injector 3 and 4 clamps. Leave off on 1989-93, with Q3 and Q4. Needed on the rest |

### Relay, lamp and tachometer switches

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| Q9 | ZXMS6004FFTA | $0.487 | SWAP | OUT OF STOCK (0 on 2026-12-28). NCV8402A (C77755, 61,005 in stock) is $0.25 rather than $0.49 with lower resistance. Larger SOT-223 footprint |
| Q10 | ZXMS6004FFTA | $0.487 | SWAP | OUT OF STOCK (0 on 2026-12-28). NCV8402A (C77755, 61,005 in stock) is $0.25 rather than $0.49 with lower resistance. Larger SOT-223 footprint |
| Q11 | ZXMS6004FFTA | $0.487 | SWAP | OUT OF STOCK (0 on 2026-12-28). NCV8402A (C77755, 61,005 in stock) is $0.25 rather than $0.49 with lower resistance. Larger SOT-223 footprint |
| Q12 | ZXMS6004FFTA | $0.487 | SWAP | OUT OF STOCK (0 on 2026-12-28). NCV8402A (C77755, 61,005 in stock) is $0.25 rather than $0.49 with lower resistance. Larger SOT-223 footprint |
| Q13 | ZXMS6004FFTA | $0.487 | SWAP | OUT OF STOCK (0 on 2026-12-28). NCV8402A (C77755, 61,005 in stock) is $0.25 rather than $0.49 with lower resistance. Larger SOT-223 footprint |
| Q14 | ZXMS6004FFTA | $0.487 | SWAP | OUT OF STOCK (0 on 2026-12-28). NCV8402A (C77755, 61,005 in stock) is $0.25 rather than $0.49 with lower resistance. Larger SOT-223 footprint |
| Q15 | ZXMS6004FFTA | $0.487 | SWAP | OUT OF STOCK (0 on 2026-12-28). NCV8402A (C77755, 61,005 in stock) is $0.25 rather than $0.49 with lower resistance. Larger SOT-223 footprint |
| U12 | SN74LVC4245APWR | $0.296 | SWAP | Second 74HCT245. I first thought this could go, but NCV8402A has no guaranteed figure at 3.3 V and the 1999-2000 intake solenoid needs 0.4 A, so keep the 5 V drive |
| C64 | 100n | $0.002 | KEEP | U12's 5 V supply capacitor |
| C65 | 100n | $0.002 | REMOVE | Only needed for U12's second supply |
| RN2 | 4x10k | $0.007 | KEEP | Hold the relays off during start-up |
| RN3 | 4x10k | $0.007 | KEEP | Hold the relays off during start-up |
| R160 | 1k | $0.001 | SWAP | Change 1k to 220 ohm: today the switch sees about 2.9 V, just under its 3 V minimum. The lamp stays off the shared enable so it can report a fatal error |

### Ignition outputs

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| U6 | TC4427 | $0.476 | KEEP | Drive the igniters |
| U7 | TC4427 | $0.476 | KEEP | Drive the igniters |
| C34 | 1u | $0.004 | KEEP | Supply capacitors for U6 and U7 |
| C35 | 1u | $0.004 | KEEP | Supply capacitors for U6 and U7 |
| R15 | 100 | $0.004 | KEEP | I tried replacing the 14 extra ignition parts with one 220 ohm resistor per channel. It works on paper and saves about $2.10, but a wire leaking to 12 V could then hold a coil on. Not worth it |
| R16 | 100 | $0.004 | KEEP | I tried replacing the 14 extra ignition parts with one 220 ohm resistor per channel. It works on paper and saves about $2.10, but a wire leaking to 12 V could then hold a coil on. Not worth it |
| R17 | 100 | $0.004 | KEEP | I tried replacing the 14 extra ignition parts with one 220 ohm resistor per channel. It works on paper and saves about $2.10, but a wire leaking to 12 V could then hold a coil on. Not worth it |
| R18 | 100 | $0.004 | KEEP | I tried replacing the 14 extra ignition parts with one 220 ohm resistor per channel. It works on paper and saves about $2.10, but a wire leaking to 12 V could then hold a coil on. Not worth it |
| Q16 | ZXMS6004FFTA | $0.487 | SWAP | Same out-of-stock part. They hold a coil off if its wire leaks to 12 V, so I would not remove them. NCV8402A lets go about 0.1 ms later, which shortens coil charging: check on a scope and add it to the dwell |
| Q17 | ZXMS6004FFTA | $0.487 | SWAP | Same out-of-stock part. They hold a coil off if its wire leaks to 12 V, so I would not remove them. NCV8402A lets go about 0.1 ms later, which shortens coil charging: check on a scope and add it to the dwell |
| Q18 | ZXMS6004FFTA | $0.487 | SWAP | Same out-of-stock part. They hold a coil off if its wire leaks to 12 V, so I would not remove them. NCV8402A lets go about 0.1 ms later, which shortens coil charging: check on a scope and add it to the dwell |
| Q19 | ZXMS6004FFTA | $0.487 | SWAP | Same out-of-stock part. They hold a coil off if its wire leaks to 12 V, so I would not remove them. NCV8402A lets go about 0.1 ms later, which shortens coil charging: check on a scope and add it to the dwell |
| D31 | B5819W | $0.024 | KEEP | Stop a wire shorted to 12 V from pushing current into the 5 V supply |
| D32 | B5819W | $0.024 | KEEP | Stop a wire shorted to 12 V from pushing current into the 5 V supply |
| D33 | B5819W | $0.024 | KEEP | Stop a wire shorted to 12 V from pushing current into the 5 V supply |
| D34 | B5819W | $0.024 | KEEP | Stop a wire shorted to 12 V from pushing current into the 5 V supply |
| R144 | 3.3k | $0.004 | KEEP | Hold the coil wires low when the ECU has no power |
| R145 | 3.3k | $0.004 | KEEP | Hold the coil wires low when the ECU has no power |
| R146 | 3.3k | $0.004 | KEEP | Hold the coil wires low when the ECU has no power |
| R147 | 3.3k | $0.004 | KEEP | Hold the coil wires low when the ECU has no power |
| U13 | 74HCT04PW | $0.165 | KEEP | Drives Q16-Q19 opposite to the coil drivers |
| C66 | 100n | $0.002 | KEEP | U13's supply capacitor |
| RN1 | 4x10k | $0.007 | KEEP | Holds all four coils off during start-up |

### CAN and memory card

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| U10 | TJA1042T/3/1J | $0.248 | KEEP | CAN for the car, dash and wideband |
| C56 | 100n | $0.004 | KEEP | CAN for the car, dash and wideband |
| C67 | 100n | $0.002 | KEEP | CAN for the car, dash and wideband |
| J4 | microSD | $0.590 | CHOICE | microSD logging. TunerStudio can log to a laptop instead; removing the card slot group saves about $0.62 |
| C69 | 100n | $0.002 | KEEP | Supply capacitor for the card |
| C70 | 10u | $0.022 | REMOVE | Bulk for the card; C63 and C68 (200u) are on the same supply plane |
| R150 | 47k | $0.002 | KEEP | Card select and data pull-ups |
| R151 | 47k | $0.002 | KEEP | Card select and data pull-ups |
| R162 | 47k | $0.002 | KEEP | The two unused card lines must not float |
| R163 | 47k | $0.002 | KEEP | The two unused card lines must not float |
| R161 | 47k | $0.002 | REMOVE | The processor drives this line both ways; select is already held high |

### Wideband controller

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| U102 | STM32F103C8T6 | $1.118 | KEEP | Runs the wideband, already a cheap chip ($1.12) |
| C112 | 100n | $0.002 | KEEP | One 100n at each of its supply pins |
| C113 | 100n | $0.002 | KEEP | One 100n at each of its supply pins |
| C121 | 100n | $0.002 | KEEP | One 100n at each of its supply pins |
| C110 | 4.7u | $0.009 | KEEP | Its bulk capacitor |
| Y101 | 8MHz | $0.184 | KEEP | CAN needs crystal accuracy |
| C119 | 33p | $0.002 | KEEP | CAN needs crystal accuracy |
| C120 | 33p | $0.002 | KEEP | CAN needs crystal accuracy |
| C116 | 100n | $0.002 | KEEP | Reset pin filter |
| R129 | 10k | $0.001 | KEEP | Makes it start its firmware |
| R135 | 10k | $0.001 | KEEP | I had marked this for removal, wrongly: updating the wideband from the ECU needs BOOT1 low. (Wiring the pin straight to ground would also do.) |
| J102 | SWD (WBO) | - | KEEP | Bare copper, no part fitted, no cost |
| U106 | TJA1042T/3/1J | $0.248 | KEEP | Sharing U10 would save about $0.25, but a stuck wideband could then silence the whole ECU's CAN |
| C118 | 100n | $0.002 | KEEP | Sharing U10 would save about $0.25, but a stuck wideband could then silence the whole ECU's CAN |
| C122 | 100n | $0.002 | KEEP | Sharing U10 would save about $0.25, but a stuck wideband could then silence the whole ECU's CAN |
| U103 | REF3033 | $0.265 | KEEP | Sets the accuracy of every wideband reading |
| C117 | 1u | $0.004 | KEEP | U103's input capacitor |
| C108 | 100n | $0.002 | REMOVE | Duplicates C117, 1 mm from it on the same pin |
| C107 | 1u | $0.004 | KEEP | Reference output capacitors |
| C109 | 100n | $0.002 | KEEP | Reference output capacitors |
| D30 | BAT54WS | $0.107 | SWAP | Needed at power-off. Use half of a BAT54C so BAT54WS leaves the parts list |
| U101 | MCP6004 | $0.333 | KEEP | Four amplifiers, all used |
| C105 | 100n | $0.002 | KEEP | U101's supply capacitor |
| U105 | AD8628 | $1.948 | SWAP | $1.95. GS8551 (C157715) is $0.27 with the same pins and a 0.03 mV maximum offset; 105,220 in stock. A plain op-amp is not good enough: each 1 mV of error is 0.005-0.008 lambda |
| C114 | 100n | $0.002 | KEEP | U105's supply capacitor |
| R101 | 1k | $0.001 | KEEP | Half-supply reference for the sensor |
| R102 | 1k | $0.001 | KEEP | Half-supply reference for the sensor |
| C101 | 1u | $0.004 | KEEP | Half-supply reference for the sensor |
| R109 | 10 | $0.005 | KEEP | Filter and limit for that reference |
| C104 | 1u | $0.004 | KEEP | Filter and limit for that reference |
| F2 | nSMD010 | $0.030 | KEEP | Resettable fuse in the sensor lead |
| D40 | B5819W | $0.024 | KEEP | Protect the amplifiers if a sensor wire touches 12 V |
| D41 | B5819W | $0.024 | KEEP | Protect the amplifiers if a sensor wire touches 12 V |
| R103 | 10k | $0.001 | KEEP | Sensor voltage measurement; the ratios set the accuracy |
| R104 | 10k | $0.001 | KEEP | Sensor voltage measurement; the ratios set the accuracy |
| R105 | 27k | $0.001 | KEEP | Sensor voltage measurement; the ratios set the accuracy |
| R107 | 27k | $0.001 | KEEP | Sensor voltage measurement; the ratios set the accuracy |
| R114 | 62k | $0.002 | KEEP | Sensor bias, and protection of the measuring input |
| R137 | 22k | $0.001 | KEEP | Sensor bias, and protection of the measuring input |
| R106 | 22k | $0.001 | KEEP | Measure sensor temperature on the LSU 4.9 |
| C102 | 100n | $0.002 | KEEP | Measure sensor temperature on the LSU 4.9 |
| R116 | 6.8k | $0.001 | REMOVE | Same job for the older LSU 4.2 and the LSU ADV. The firmware leaves both off with the LSU 4.9 the connector is made for |
| R119 | 47k | $0.002 | REMOVE | Same job for the older LSU 4.2 and the LSU ADV. The firmware leaves both off with the LSU 4.9 the connector is made for |
| R110 | 62 | $0.006 | KEEP | The current-measuring resistor: it is the lambda reading |
| R111 | 10k | $0.001 | KEEP | Set the gain of that measurement |
| R112 | 10k | $0.001 | KEEP | Set the gain of that measurement |
| R115 | 100k | $0.001 | KEEP | Set the gain of that measurement |
| R117 | 100k | $0.001 | KEEP | Set the gain of that measurement |
| R124 | 3.3k | $0.001 | KEEP | Filter ahead of the processor |
| C111 | 100n | $0.002 | KEEP | Filter ahead of the processor |
| R108 | 47 | $0.004 | KEEP | The pump-current loop |
| R131 | 68k | $0.001 | KEEP | The pump-current loop |
| R132 | 68k | $0.001 | KEEP | The pump-current loop |
| R133 | 10k | $0.001 | KEEP | The pump-current loop |
| R134 | 10k | $0.001 | KEEP | The pump-current loop |
| C103 | 33n | $0.003 | KEEP | The pump-current loop |
| R120 | 100k | $0.001 | KEEP | Battery voltage, needed to heat the sensor safely |
| R121 | 10k | $0.001 | KEEP | Battery voltage, needed to heat the sensor safely |
| C106 | 1u | $0.004 | KEEP | Battery voltage, needed to heat the sensor safely |
| Q101 | VND14NV04 | $1.531 | KEEP | Heater switch. The cheaper NCV8401B switches off too slowly for the short warm-up pulses and could overheat a wet sensor |
| R125 | 1k | $0.001 | KEEP | Gate resistor, and hold-off at start-up |
| R126 | 1k | $0.001 | KEEP | Gate resistor, and hold-off at start-up |
| D101 | RED | $0.008 | REMOVE | Heater light inside a closed case; TunerStudio shows heater state |
| R127 | 1k | $0.001 | REMOVE | Heater light inside a closed case; TunerStudio shows heater state |
| D103 | BLUE | $0.011 | REMOVE | Blue fault-code light. Set the wideband firmware to blink its codes on the green light (an existing option) before dropping it |
| R113 | 1k | $0.001 | REMOVE | Blue fault-code light. Set the wideband firmware to blink its codes on the green light (an existing option) before dropping it |
| D102 | GREEN | $0.012 | KEEP | The wideband's one "alive" light |
| R130 | 1k | $0.001 | KEEP | The wideband's one "alive" light |

### Joining rows

| Part | Value | Each | Verdict | Why |
|---|---|---|---|---|
| J1 | Mezz_Power_Out | - | KEEP | Plain holes on the one-board design, no part and no cost. Needed only as sockets on the two-board set |
| J2 | Mezz_Signal_In | - | KEEP | Plain holes on the one-board design, no part and no cost. Needed only as sockets on the two-board set |

### Motherboard half

These carry numbers 200 higher on the one-board design (U2 is U202).

| Part | Value | Each | Years | Verdict | Why |
|---|---|---|---|---|---|
| U2 | MPX5700AP | $19.119 | all | SWAP | THE BIGGEST SAVING, with conditions. MPXHZ6400AC6T1 (C511770) is $8.62 rather than $19.12. It has a small smooth port and no screws, so it needs a 2-2.5 mm hose stub and strain relief; a slipped hose floods the engine. The firmware pressure scale and old saved tunes must change, or fuelling is about 50% rich. Range ends at 400 kPa (about 43 psi of boost). 188 in stock, down from 739 in November |
| C1 | 1u | $0.009 | all | KEEP | MAP supply capacitor |
| C2 | 10n | $0.005 | all | REMOVE | Goes with the sensor swap; C1 alone meets the new sensor's datasheet |
| C3 | 470p | $0.004 | all | SWAP | 470p becomes 47p with the new sensor, as its datasheet shows |
| D1 | SS34 | $0.034 | all | KEEP | Idle valve turn-off current. Without it the driver would overheat |
| D2 | SS34 | $0.034 | 1989-93, 1994-95, 2001-05 | KEEP | Needed for the VVT valve on 2001-05. On 1989-95 the firmware does not use the purge valve, so it could be left off there ($0.03) |
| D3 | SMCJ30A | - | 1989-93, 1994-95 | REMOVE | Empty footprints for an old daughterboard; the clamps are D42-D49 now |
| D4 | SMCJ30A | - | 1989-93, 1994-95 | REMOVE | Empty footprints for an old daughterboard; the clamps are D42-D49 now |
| D5 | SS34 | $0.034 | all | CHOICE | Boost valve turn-off current. Goes only if boost goes. Note that 1989-93 cars without the airflow meter can run the fuel pump from this output |
| D6 | 1N4148W | - | 1999-2000, 2001-05 | KEEP | Empty footprints for the 1999-2005 alternator, in case a real car needs the pull-up |
| R43 | 1k | - | 1999-2000, 2001-05 | KEEP | Empty footprints for the 1999-2005 alternator, in case a real car needs the pull-up |
| F1 | 5A hold | $0.125 | all | KEEP | Wideband heater fuse |
| F2 | 2A hold | $0.089 | 1999-2000, 2001-05 | KEEP | Idle valve feed fuse (1999-2005) |
| F3 | 2A hold | $0.089 | 2001-05 | KEEP | VVT valve feed fuse (2001-05) |
| F4 | 1.1A hold | $0.057 | all | KEEP | Protects the 12 V on add-on plug J5 |
| H1 | M4 | - | all | KEEP | Mounting holes, no cost |
| H2 | M4 | - | all | KEEP | Mounting holes, no cost |
| H3 | M4 | - | all | KEEP | Mounting holes, no cost |
| H4 | M4 | - | all | KEEP | Mounting holes, no cost |
| H5 | M4 | - | all | KEEP | Mounting holes, no cost |
| H6 | M4 | - | 1989-93, 1994-95 | KEEP | Mounting holes, no cost |
| J1 | TE 174917-6/TE 178780-1/TE 353830-5 | - | all | KEEP | The car's harness connector |
| J2 | AEM 30-3427 | - | all | KEEP | Wideband sensor connector, fits the AEM 30-3427 cable |
| J4 | USB-C | $0.683 | all | SWAP | USB-C. TYPE-C-31-M-12 (C165948) is $0.15 rather than $0.68; 173,664 in stock rather than 867. Nearly the same outline; KiCad has the footprint |
| J5 | S20B-PUDSS-1 | - | all | CHOICE | Add-on plug. With the VR inputs gone a 16-way will do |
| JP5 | TACH COP | - | 1989-93, 1994-95 | SIMPLIFY | Tach link (1989-95). Make it an unfitted 0R footprint like the other year links |
| JP6 | 2O | $0.029 | 1989-93, 1994-95 | SIMPLIFY | Pin 2O link (1989-95). Wire 2O straight to AUX3 and leave one unfitted 0R footprint to the boost output |
| NT1 | Heater ground | - | all | KEEP | Copper only; keeps heater current out of the ground plane |
| R1 | 120 | $0.002 | all | KEEP | CAN end resistor. Leave it off if the ECU is not at the end of the bus |
| R6 | 0R | $0.001 | all | REMOVE | A 0R link in series with R1; leaving off R1 does the same |
| R2 | 5.1k | $0.002 | all | KEEP | With one missing, a USB-C cable works only one way up |
| R3 | 5.1k | $0.002 | all | KEEP | With one missing, a USB-C cable works only one way up |
| R20 | 4.7k | - | all | KEEP | Empty footprint, no cost |
| R21 | 4.7k | $0.001 | all | KEEP | Pull-ups for the switch inputs |
| R22 | 4.7k | $0.001 | all | KEEP | Pull-ups for the switch inputs |
| R27 | 4.7k | - | 1989-93, 1994-95 | KEEP | Links that let one 1989-95 board serve both year groups. Unfitted ones cost nothing |
| R28 | 0R | - | 1989-93, 1994-95 | KEEP | Links that let one 1989-95 board serve both year groups. Unfitted ones cost nothing |
| R29 | 0R | $0.002 | 1989-93, 1994-95 | KEEP | Links that let one 1989-95 board serve both year groups. Unfitted ones cost nothing |
| R30 | 0R | - | 1989-93, 1994-95 | KEEP | Links that let one 1989-95 board serve both year groups. Unfitted ones cost nothing |
| R38 | 0R | $0.002 | 1989-93, 1994-95 | KEEP | Links that let one 1989-95 board serve both year groups. Unfitted ones cost nothing |
| R39 | 0R | $0.002 | 1989-93, 1994-95 | KEEP | Links that let one 1989-95 board serve both year groups. Unfitted ones cost nothing |
| R40 | 0R | $0.002 | 1989-93, 1994-95 | KEEP | Links that let one 1989-95 board serve both year groups. Unfitted ones cost nothing |
| R41 | 0R | $0.002 | 1989-93, 1994-95 | KEEP | Links that let one 1989-95 board serve both year groups. Unfitted ones cost nothing |
| R42 | 0R | $0.002 | 1989-93, 1994-95 | KEEP | Links that let one 1989-95 board serve both year groups. Unfitted ones cost nothing |
| R35 | 4.7k | $0.001 | all | CHOICE | Flex sensor pull-up. Goes with the flex input |
| R36 | 10k | $0.001 | all | CHOICE | Nitrous input pull-down. Goes with that input |
| R37 | 1k/2.2k | - | all | KEEP | Empty tachometer pull-up footprint, no cost |
| U4 | USBLC6-2SC6 | $0.131 | all | KEEP | Static protection on the USB lines |