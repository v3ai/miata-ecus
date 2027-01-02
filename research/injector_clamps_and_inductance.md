# Injector clamps on the ordered boards, and the injectors' inductance (2027-01-01)

Two questions: why do the November 2026 boards have no injector clamp diodes, and is that a problem? And is the
inductance of the stock injectors published anywhere? Nothing here was measured on a Miata injector.

## In short
- The ordered boards use the clamp **inside each driver chip**. That was deliberate and is fine for normal driving.
- **No published inductance for a Miata injector was found.** Other injectors of the type point to **about 9 to 17 mH,
  with 13 mH the best single estimate**. The boards' 20 mH stays as the cautious figure.
- At 13 mH a driver on the ordered daughterboard runs an estimated 44 to 64 °C above the air in the case at a steady
  7200 rpm, instead of 58 to 85 °C at 20 mH.
- **An LCR meter does not read the figure the clamps see** (below). A current trace does.

## Where the ordered boards' injector wires go
Read from the board files in `ordered-boards/2026-11/`.

| Board | On the injector wires |
|---|---|
| Daughterboard rev 0.9 | Q1-Q4 (VND7NV04) and the header J1. No diode or TVS |
| Motherboards 1994-95, 1996-97, 1999-2000, 2001-05 | Header to harness connector, nothing else |
| Motherboard 1989-93 | D3 and D4, SMCJ30A to ground, one per wire. Each wire feeds two injectors |

## Is the chip's own clamp enough?
From ST's datasheet for the VND7NV04 (Doc ID 7383 Rev 4), read:

| | Injector, worst case taken | ST's limit |
|---|---|---|
| Energy per turn-off | 18 mJ (20 mH, 12 ohm, 15 V; calculated) | 200 mJ, single pulse, from 25 °C |
| Current at turn-off | 1.25 A | about 1.8 A at 20 mH, repeated, chip at up to 125 °C (read off figure 32, curve C) |

- The clamp is 45 V typical, 40 to 55 V.
- **Heat is the limit, not the single pulse.** Junction above the air around the board, `board_thermal.py` on the rev 0.9
  file, case `rev09` (12 ohm injectors). The low figure counts the header pins as a heat path, the high one does not:

| Steady speed | 8 mH | 9 mH | 13 mH | 17 mH | 20 mH |
|---|---|---|---|---|---|
| 3000 rpm | 24-36 °C | 25-37 °C | 29-42 °C | 32-47 °C | 35-51 °C |
| 7200 rpm | 34-50 °C | 36-53 °C | 44-64 °C | 52-76 °C | 58-85 °C |

- The stock injectors are 13.5 to 14.6 ohm, not 12, which takes off another fifth to a third of the clamp energy.
- **Do not add a plain freewheel diode.** In the simulation the current takes 1.56 ms to fall to 35 % instead of 0.41 ms (20 mH),
  so the injector closes late.
- **Still open on rev 0.9:** ST asks for at least 150 ohm in series with each driver input, and Q1-Q8 have none. ST's guide for
  the next generation of these drivers (AN4798) says such resistors limit the input current in transients and reverse battery. Fix: 220 ohm each.
- **1989-93:** D3 and D4 stay the weak spot: 137 °C estimated at 60 °C air and a steady 7200 rpm at 8 mH (earlier figure, not re-run), rated 150 °C.
- Rev 0.10 and later have a diode and a TVS per injector, which take this heat out of the drivers.

## The stock injectors

| Years | Denso number | Resistance listed by sellers |
|---|---|---|
| 1990-93 | 195500-1970 | 13.8 or 14.1 ohm |
| 1994-97 | 195500-2180 | 13.5 or 14.2 ohm |
| 1999-2000 | 195500-3310 | 14.5 or 14.6 ohm |
| 2001-05 | 195500-4060 | 14.2 ohm |

Numbers by year: the Miata Turbo wiki. Resistance: Injector Rx, South Shore Injector and Five-O Motorsport's listings (the first and last seen
in search summaries only). Mazda's range for the 1994 Protege 1.8 is 12 to 16 ohm at 20 °C (search summary too).

## What is published on inductance

| Source | Injector | Figure | Worth |
|---|---|---|---|
| Robert Bosch Ltda., SIMEA 2017, table 1 | Port injectors, 10 to 14 ohm | **9 to 17 mH** | Best: the maker's own input range for its model. Bosch, not Denso |
| A hobbyist's bench test, 2004 (no name on the page) | High impedance, "off of a Toyota I think" | Published 32.8 mH closed, 23.5 mH open. **Corrected: 24 and 7 mH; 13 mH by energy** | The only real trace found, possibly a Denso. Identity uncertain |
| Sensors 2020, 20, 4151 | Not named, 14.8 ohm | 20.3 mH | A ratio in the text (R / L = 14.8 / 0.0203). How L was found is not said |
| US patent example | Solenoid coil, 15 ohm | 11 mH | Seen in a search summary only, patent not read |

**The correction.** The 2004 page uses L = V x dt / di and leaves out the voltage across the coil's own resistance, 15.9 ohm in all
in that test. `scripts/inj_trace.py` reads the page's current trace (within 1 mV of the scope's own readouts), takes that
voltage off, and integrates the energy that went in: 5.1 mJ at 0.88 A, the same as a constant 13 mH coil. Some of it is lost in the iron
and the needle, so 13 mH is an upper limit for that injector.

Two figures in earlier notes, 7.35 mH at 14.4 ohm and 8.5 mH, have no source written down, and a search did not find one. Not used here.

## Measuring one
The inductance changes with the needle's position and the current, from about 24 to 7 mH in the trace above. An LCR meter tests with a tiny
current and the needle closed, so **its reading is not the working figure** and may well be higher. Better: a 0.1 ohm resistor in the
injector's ground lead, 12 to 14 V, a scope on the resistor, and the same sum as `scripts/inj_trace.py`.
With only an LCR meter, use its lowest frequency and compare the reading with the closed-needle 24 mH, not with 13.

## Searched without result
The four Denso numbers and Mazda's own (B6BF-, BP4W-, BP6D-13-250), in English, plus a Japanese search; injector databases; Miata Turbo, MX-5 Miata
Forum, MegaSquirt, Speeduino and rusEFI by search engine. They list flow and resistance only. Pages behind a login were not read.

## Sources
- ST VND7NV04: https://www.farnell.com/datasheets/1761366.pdf
- ST AN4798: https://www.st.com/resource/en/application_note/an4798-vipower-omnifet-iii-hardware-design-guide-stmicroelectronics.pdf
- Bosch, SIMEA 2017: https://pdf.blucher.com.br/engineeringproceedings/simea2017/13.pdf
- Bench test, 2004: http://sonic.net/~mikebr/ecm_555/inj_inductance.html
- Sensors 2020: https://www.mdpi.com/1424-8220/20/15/4151
- Part numbers: http://miataturbo.wikidot.com/fuel-injectors
- Resistance: https://www.injectorrx.com/denso/, https://southshoreinjector.com/injector-database, https://www.fiveomotorsport.com/195500-3310-miata/
