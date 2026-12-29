# Supply and supply transients, all five boards

Nothing was measured on hardware. "Simulated" = ngspice or plain integration with tolerance corners. Each TVS model was first checked against its data sheet.

| Severity | Years | What happens | Evidence | Smallest fix | Confidence |
|---|---|---|---|---|---|
| **STOP 1** | all | **A short spike on the 12 V wire can kill the 5 V regulator U2** (44 V absolute maximum). The input capacitors C16-C18 (10 uF, 50 V) keep only 28 % at 14 V and 5 % at 50 V, so L1 rings against them. Buck pin peak for ISO 7637-2 pulse 2a: +37 V 35 V, **+50 V 45-46 V, +75 V 66-68 V, +112 V 75-82 V**. Earlier work assumed a fixed 7 uF, which gives 41 V at +112 V and hid this. D12 does not help: it sits before L1. | Samsung's curves; ngspice (`s2.txt`) and a separate Python integration (`ode.txt`) agree; LMR14020 sheet 5.1 | One **100 uF 50 V electrolytic** from +12V_F to ground beside U2, e.g. C2983307 (D8 x 10.5 mm, 0.6 ohm, 38,267 in stock). Peak falls to 23 V (+50 V) and 34 V (+112 V). With a cold capacitor +112 V still gives 47 V, or 42 V with the new D6 below. No room: bridge L1 (37 V at +50 V, 41 V at +112 V), but the noise filter is lost | high on the effect; the size of spikes in this car is not known |
| **STOP 2** | all | **The heater return would burn as drawn.** The heater current passes 0.15 mm track: LSU_HTR_N 2.3 mm (F.Cu, into Q101); HTR_GND 11 mm (B.Cu) plus one 0.3 mm via, Q101 to J2. At 3 A the IPC formula gives about 380 K rise. This is the "wide copper still to come"; these are the exact places | `paths.txt`, from the board files | At least 2 mm from J2 pins 37/38 to Q101, and from Q101 to J2 pins 39/40, with 4 or more vias | high |
| **FIX 1** | all | **Load dump** (battery comes off while charging). With an alternator that does not limit its own voltage, D6 (SMCJ30A) is far too small: about 14 A x 45 V = 630 W for up to 0.4 s, against roughly 75-150 W it can take that long. Die 415-820 C in the 400 ms cases, buck pin 48-64 V. It passes the clamped (35 V) test: die 91 C at most | ISO 16750-2 tables 5/6; `s1.txt` | D6 to **SM8S28A** (DO-218AB, larger footprint; C2990539, 740 in stock, or C314436, 416). Buck pin 33-39 V, die about 150 C at 1 ohm. The 79 V / 0.5 ohm extreme still exceeds it (225 C). 28 V stand-off survives a 24 V jump. The same-size 5.0SMDJ30A is not enough (die 226-583 C at 400 ms) | high for the test; medium for this car: which alternators limit themselves is not known |
| **FIX 2** | all | **D6 hangs on one 0.3 mm via** and 1 mm of track. The via melts at about 34 A2s; a load dump needs up to about 150, a reversed battery whatever the car's fuse lets through (15 A blade: 270). If it opens, everything behind D6 is unprotected | `paths.txt`; Onderdonk hand sum | D6 beside the 12 V harness pin, 3 mm or more, 6 or more vias each side | high |
| **FIX 3** | 1989-93, 1994-95, 2001-05 | **D8 (B5819W, 40 V) can fail short.** Its wire (1C START, or 4S ignition) has no clamp. A -100 V spike drives 8.6 A backwards through it (130 mJ); on 1989-95 so does a load dump while the START wire rests at 0 V. Shorted, D8 feeds the battery into the START wire | `s2.txt`; B5819W sheet | D8 to **1N4007W**, same SOD-123 (C3018540, 183,417 in stock) | medium-high; the START wire's real spike was not measured |
| **FIX 4** | all | **C61 is too small for the sensor 5 V regulator U14.** It needs 1 uF nominal, 0.7 uF after tolerance. C61 (1 uF 0603) keeps 66 % at 5 V: 0.66 uF typical, about 0.5 uF worst. V5_EXT, which feeds every sensor but the MAP, may oscillate | Infineon TLS115B0EJ table 2; Samsung's curve | C61 to 10 uF 0805 **C15850** (already used): about 5 uF real | high that it is out of spec; medium that it oscillates |
| **FIX 5** | all | **F201 is too big** (below) | below | **2920L330/33GR, C19078757**, same pads | high |
| **FIX 6** | all | D201, D202, D205 are 40 V diodes across the battery through a switched-on driver; a load dump exceeds 40 V | net lists; `s1.txt` | SS34 to **SS36 C7420367** (already used) | high |
| WATCH 1 | all | The processor resets if the 12 V wire is open for about 1 ms (0.9 worst, 1.2 typical): a bouncing relay or plug. A 100 uF capacitor stretches this to about 3.5 ms | `rail.txt` | the STOP 1 capacitor | high |
| WATCH 2 | all | Cranking under about 5.9 V at the plug pulls +5V down (3.8 V in ISO level II) and the MAP signal with it. The processor stays up. Level III (3 V) resets it; it restarts at 4.4 V at most | `rail.txt` | none; log +5V while cranking | medium-high |
| WATCH 3 | 1999-2005 | F202 / F203 (2 A) hold only 1.09 A at 70 C, 0.80 A at 85 C. The idle valve draws about 1.3 A and the cam valve about 2 A at 100 % duty (coil resistances assumed); at half duty about 0.5-0.7 A | BHFUSE table | none; keep full duty short, measure hot | medium |
| WATCH 4 | all | 24 V jump start with an A/C or clutch switch closed: R221 / R222 take 113 mW (rated 100) for that minute | hand sum | none | high |

## F201, the wideband heater fuse
Fit **2920L330/33GR (LUTE, C19078757, $0.11, 5,417 in stock)**: 3.3 A hold, 5.5 A trip, 33 V, same footprint. No firmware change is needed.

**What the heater draws.** Our firmware sends 2 V, then 7 V rising 0.4 V/s to at most 12 V, then about 7.5 V. Simulated current: 2.0-2.5 A RMS at the peak, 1.5-2.1 A over the worst 10 s, 1.0-1.1 A warm.
At -40 C with the lowest-resistance sensor: 3.6 A, but the fuse then holds 4.6 A.

| Fuse | Hold 25 / 60 / 70 / 85 C | Trips at (25 C) | Worst warm-up, share of the way to tripping at 60 / 70 / 85 C |
|---|---|---|---|
| 5 A 2920L500 (now) | 5.0 / 3.32 / 2.92 / 2.23 A | 10 A | 23 / 30 / 51 % |
| 4 A 2920L400 | 4.0 / 2.65 / 2.33 / 1.79 A | 8 A | 36 / 46 / 79 % |
| **3.3 A 2920L330** | **3.3 / 2.50 / 2.25 / 1.70 A** | **5.5 A** | **40 / 50 / 87 %** |
| 3 A 2920L300 | 3.0 / 1.99 / 1.79 / 1.34 A | 5 A | 64 / 79 / 140 % |

The 3.3 A part holds nearly as much as the 4 A part when hot, yet trips far earlier. The shares treat the guaranteed hold current as the trip point, with an assumed 12 s time constant, so they lean pessimistic.

**A 5-10 A fault.** The 5 A part may never trip on it. Contact rise, assuming 30 K at the rated 3 A: 83 K at 5 A, 333 K at 10 A, on a plug rated to 85 C in all.
A 1.2 mm track rises 40 K at 5 A and 190 K at 10 A. The 3.3 A part limits a lasting fault to 5.5 A, about 4.2 A at 60 C (scaled).

| Other choice | Verdict |
|---|---|
| Firmware current limit | No current is measured, and it cannot act on a shorted wire. Lowering the 12 V ceiling is only a fallback if WB-07 shows trips |
| Soldered one-time fuse, 3 A 2410 (0451003, C13982, 10,783) | Must open within 5 s at 6 A and derates less when hot, but one fault means soldering |
| Blade fuse, 3-4 A | Best match to the contacts; needs a holder (C19727305) and opening the case |
| Protected switch: BTS5090-1EJA (C534811, 3,302), TPS1H100-Q1 (C478465, 5,428) | The BTS limits at 20-40 A, too high. The TPS limit can be set, but the heater's pulses reach 4.5-5.3 A (8 A at -40 C), so it must sit above those. More parts for little gain |

AEM quotes 3 A during heat-up; that is with its own controller. If WB-07 shows 3 A for more than about 10 s at 70 C, the 3.3 A part is at its limit.
No fuse helps if the heater's return wire touches ground: the heater then runs at full battery voltage, 4.5 A cold and under 2 A warm.

**Others.** F1: keep; 0.2 A running, up to 0.4 A cranking, holds 0.52 A at 85 C. F204: keep; 0.52 A at 85 C suits a 0.5 A boost valve only just. F2: keep.

## Checked and fine
- **Injector clamps (1.5SMC16A):** they do not conduct in a load dump or jump start. D42-D45 (60 V) block. They see 36 V in a clamped dump, 49-52 V in an unclamped one (101 V, 4 ohm), and 56-65 V in the worst case with today's D6; with SM8S28A at most 43 V. They work only at injector turn-off. At 24 V the drivers' own 40 V clamps may share that energy, about 8 mJ a pulse against 200 mJ.
- **Jump start, 24 V:** D6 does not conduct, U2 is inside 40 V, the wideband heater switches itself off above 23 V.
- **Negative spike, -150 V on the battery wire:** D6 holds the wire at -0.8 V and D7 blocks.
- **Reversed battery:** D7 and D8 block, so the logic is safe. D6 and, on 1989-97, Q5 with D201 carry the current until the car's fuse opens. D6 takes about 166 A2s, less than a 15 A fuse lets through, so it may be lost. SM8S28A takes about 2,000.
- **Buck:** 2.3 MHz; L2 saturates at 5.5 A against a 3.8 A limit; ripple under 1 mV by hand; soft start 2.5 ms; +5V 5.18 V at most, on a 6.3 V capacitor.
- **Slow ramp:** one clean start at 4.2-4.4 V, no restarts.
- **USB with the car off:** +5V 4.25-4.5 V, +3V3 3.29 V. About 3.9 V reaches +12V back through U2; D7 and D8 keep it out of the car.

## Not checked
- The -150 V line with the B5819W in `s2.txt` contains a numerical glitch (19,655 A); it is not used. The -100 V line is.
- A +112 V spike on the START / ignition wire, which has no D6, still reaches 54 V at U2 with a cold 100 uF capacitor (36 V warm); +50 V gives 29 V.
- Buck loop stability: TI gives no loop figures. Real output capacitance is about 34 uF, near TI's example, about 23 uF worst. C21 raises the loop's speed. Do a 0.1 to 0.6 A load step on the first board.
- The TL431 clamp (U15, Q20): I read the earlier simulation and did not repeat it.
- Long-pulse TVS heating is extrapolated from makers' short-pulse ratings; SM8S from Vishay's 40-400 ms table for SM8S24A.
- Real spikes, alternator type and fuse sizes in the car. Other loads on the feed soften every case here.
- JST's 3 A rating and Bosch's 3.2 / 1.8 ohm come from search extracts of their documents.

## Files
`dump.py`, `s1.py` load dump; `s2.py`, `s3.py`, `ode.py` spikes; `rail.py` cranking, hold-up, USB; `heater.py` fuse; `path.py` track paths; `stock.py` stock (daily JLCPCB copy, 29 Dec); results in the matching `.txt`; `ds/` data sheets.
