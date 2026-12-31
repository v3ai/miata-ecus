# Copper, current, heat, signals, manufacturing: the five combined boards

"Measured" = from the board files. "Simulated" = my solvers, each run first on a case with a known answer. Nothing was measured on hardware.

| Severity | Years | What happens | Evidence | Smallest fix | Confidence |
|---|---|---|---|---|---|
| **STOP 1** | all | **The wideband heater runs through 0.15 mm tracks.** HTR_GND: 11 mm of 0.15 mm plus one 0.3 mm via, Q101 pin 3 to J2.39. LSU_HTR_N: a few 0.15 mm stubs, Q101 tab to J2.37/38. At a steady 3 A the track sits about 110 C above the board (IPC-2221 says 380 C, but ignores the plane below); at 5 A about 800 C; from 6 A it melts. A shorted heater wire opens it in about 20 ms at 10 A, long before F201 | measured; `loads.py`, `hot.py` | LSU_HTR_N: 3 mm or a pour on top (6 mm fits). HTR_GND: 2.5-3 mm on the bottom (6 mm fits, none fits on top), 6 vias at Q101 pin 3 | high |
| **FIX 1** | all, worst 1989-93 | **Q2 and Q4 reach ground through one 0.3 mm via each.** Their top-side ground is a small island (14 and 12 mm2). 1.2 A each; on 1989-93 Q2 carries 2.4 A (via about 33 C above the board by the IPC formula). If it opens, that injector (1989-93: that pair) stops | measured; ground solve | 4 more vias at Q2 pin 3 (room for about 5); at Q4 there is room for 1 more, so also join its island to Q3's or move the tracks beside it | high |
| **FIX 2** | all | **D6 (battery surge clamp): 25 of 30 A leaves its ground pad through one 0.3 mm via.** If that via opens, the top pour still holds the ground side. On the battery side the bottleneck is 0.8 mm of track. The supply report has the surge energy | ground and track solve | 6 vias at D6 pin 2; 3 mm battery track | high |
| **WATCH 1** | 1989-93 | At a sustained 7200 rpm with 20 mH injectors D46 and D47 take 1.9 W each: junction 98-112 C above the air. At 70 C air that is 168-182 C, over their limit. With 8 mH injectors about a third of that heat. Known item; the combined board does not cure it | simulated | sequential injection, or a wire per injector; measure an injector | medium |
| **WATCH 2** | all | Both processors (105 C junction limit) reach 95-105 C at 70 C air and 109-120 C at 85 C air; 1989-93: 106-119 C and 121-134 C. Full load only | simulated | STM32F407VGT7 (125 C) if the ECU must run in 85 C air; measure on the first board | medium |
| **WATCH 3** | all | 100 uF capacitors C22, C63, C68 are X5R (85 C rating, type from memory); C22 comes to 97 C at 70 C air and 112 C at 85 C | simulated | X7R/X6S, or accept | low |
| **WATCH 4** | all | Main crystal: C13 and C14 stand at the opposite ends from their crystal pins, so HSE_IN and HSE_OUT cross on two layers (10 and 14 mm, 2 vias each). The wideband crystal is clean (6-7 mm, no via) | measured | swap C13 and C14 | high that it is so, low that it hurts |
| **WATCH 5** | all | USB is not a pair: about 123 and 108 mm of copper, 8 and 4 vias, far apart. Tolerable at 12 Mbit/s | measured | route together at the final layout | medium |
| **WATCH 6** | all | No fiducials on the board, with two 0.5 mm pitch processors. JLCPCB can use marks on its rails | measured | three 1 mm fiducials | high |

## Which nets need wider copper
Worst simultaneous load, copper at 85 C, IPC-2221 rise (pessimistic here). Range over the five years.

| Net | Load | Now | Drop | Rise | Verdict |
|---|---|---|---|---|---|
| HTR_GND, LSU_HTR_N | 3 A, peaks 5 A | 0.15 mm at Q101, 1.2-1.6 mm after it | 163 / 186 mV | see STOP 1 | **3 mm; room yes** |
| VBAT_IN | 4.7-5.9 A | 3.0-3.2 mm rail; 0.8-1.0 mm near D6 and J1 | 130-233 mV to F201, 18-140 mV to D7 | 7-8 C | ok; 3 mm at D6 |
| OUT_INJ1-4 | 1.2 A (1989-93: 2.4 A on two) | 0.8-1.25 mm | 33-78 mV | 1-7 C | ok |
| OUT_VVT | 2 A | 0.79-1.2 mm | 25-135 mV | 5-10 C | ok; 1.5 mm would be better on 1999-2000 |
| OUT_IACV | 1.3 A | 0.8-1.0 mm | 27-68 mV | 3-4 C | ok |
| OUT_BOOST | 1 A | 0.7-0.8 mm, about 257 mm long | 202-234 mV | 2 C | ok |
| OUT_ALT, relays, lamp, LS7, ignition | 0.05-0.5 A | 0.25-0.5 mm | up to 175 mV | 1 C | ok |
| HTR_PWR | 3 A | 2 mm | 6 mV | 5 C | ok |
| AUX_VBAT | 1.1 A | 0.4 mm at J205 | 46 mV | 8 C | ok |
| +12V_IN, +12V, +12V_F, BUCK_SW | 1.1-1.3 A | 0.8-1.0 mm | up to 21 mV | 3 C | ok |
| +5V | 0.84 A | 0.5 mm | up to 21 mV | 3 C | ok |
| +3V3 | 0.62 A | In2 pour, 6820 mm2 | 3.4 mV at the card, 2.6 mV at U1 | none | ok |

Busiest signal via outside STOP 1 and FIX 1: 4.8 A for the moment all four injectors switch off together (battery feed to D46-D49, at 188.6,110.0). Pulses only; add 2 vias there.

## Checked and fine
- **Netlist from copper alone, all five years: no short, no open** against net_<year>. The checker found a planted short and a planted open. KiCad DRC: 0 unconnected; its one error (thermal spoke at C53 pin 2) is harmless, a track feeds that pad.
- **Planes (necks and islands listed in detail for 1996-97):** In1 is one unbroken ground plane; no neck under 1 mm except short webs between connector pins. The +3V3 pour has no neck under 1 mm and does not cut the ground: In1 carries the return. The small In2 pieces inside the +3V3 pour are via rings.
- **Ground shift, 14-16 A in all:** between processor, analog dividers, wideband and MAP sensor ground at most 1.1 mV. The sensor-ground harness pin sits 2.1-5.3 mV below the processor's ground, 0.1 % of 5 V. The heater's 3 A gives 0.35 mV or less at the wideband parts. Harness pins share evenly, 3.5-5.5 A each, with 20 mohm per wire assumed.
- **Heat, other parts (rise above air, two cooling assumptions):** buck +25 to +42 C, 3.3 V regulator +25 to +41, U14 +28 to +45, Q1-Q8 +14 to +59, Q101 +11 to +26, clamps on sequential years +34 to +52. All inside 150 C at 85 C air.
- All five years were run at both cooling values.
- **60 mm against the older 70.5 mm layout (1996-97, same losses):** at most 2 C warmer (both processors +1 to +2).
- **Coupling, worst case before the input filters:** flex input 21 mV from an injector drain; knock 10 mV from the relay lines; wideband pump-current line 5 mV from the heater over 124 mm; crank and cam 0.7 mV. No bottom track crosses the +3V3 pour's edge except at its own J1/J2 pin.
- **Buck:** C71 is 0.6 mm from the input pin, C18 2.2 mm, D9 beside the switch pin, no via in the loop. Feedback stays clear of the switch node.
- **Decoupling:** every U1 supply pin has 100 nF within 1.4 mm; U102 within 1.1 mm except pin 1 (2.7 mm). U8 and U10 pin 5: 5 mm, through the plane.
- **Manufacturing (1989-93, 1996-97, 2001-05 run):** tracks 0.15 mm, vias 0.3/0.6 mm, smallest ring 0.15 mm, hole spacing, 0.40 mm copper to edge: all inside JLCPCB's limits as listed in the repository's checker. No via in a pad (two at Q101 did touch one; moved 2026-12-30), no parts closer than 0.3 mm. Silk lines are 0.12 mm (JLCPCB asks 0.15): may print thin. All SMD parts are on top.
- **Case:** outline, screw holes, plugs and MAP sensor are where the case's boards have them. The new USB connector ends 0.2 mm inside the board edge, the old one about 0.3 mm outside. No part within 8 mm of a screw centre. **Corrected 2026-12-30:** tracks did pass under or beside screw heads at H203 (1989-95) and H201 (1989-95, 2001-05), and F202 touched the case on 1999-2000; both fixed that day.

## Not checked, assumed
- Loads and losses are my assumptions (injector 1.2 A, idle 1.3 A, VVT 2 A, heater 3 A, 5 V 0.84 A, 3.3 V 0.62 A). Cooling 10 and 6 W/m2K; 6 is my estimate for a closed plastic case. The thermal self-test gives 53 and 69 C/W where data sheets say 40-50, so it errs warm.
- Coupling uses a formula, not a field solver. No radiated noise, no crystal start-up margin.
- Case: positions compared, no 3D collision run on the new boards. Polarity marks: seen on the 1996-97 top render only.

Scripts: `geom.py` (reads boards), `nl.py`, `netsolve.py` + `loads.py` (tracks), `gsolve.py` + `gnd.py` + `v33.py` (pours), `therm.py`, `hot.py`, `xt.py`, `xt_dig.py`, `decoup.py`, `geo2.py`, `isl.py`, `neck.py`, `corridor.py`, `fab.py`. Results: `gnd1.txt`, `gnd2.txt`, `therm.txt`.
