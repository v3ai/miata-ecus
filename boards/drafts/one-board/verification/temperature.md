# Temperatures in the closed case, 2026-12-29

A new heat calculation for the re-routed boards. It replaces the heat figures in [outputs](outputs.md) and [copper](copper.md). **Calculated, not measured.**
What it does better: each net's copper is kept apart, the injector heat comes from the circuit simulation with a hot coil, and the board sits in our printed case
with its own air and walls instead of one assumed cooling figure.

Chip temperatures in C, printed case, **40 C air outside the case**, running long enough to settle:

| | Clamps D46, D47 (limit 150) | Clamps D48, D49 | Injector drivers | Processor (limit 105) | 5 V and 3.3 V regulators |
|---|---|---|---|---|---|
| **1989-93**, two pulses per cycle, cruise at 3500 rpm, 14 mH | 78 | 63 | 62 | 74 | 84 |
| same, steady 7200 rpm, 14 mH | 108 | 76 | 80 | 81 | 87 |
| same, steady 7200 rpm, 20 mH | 129 | 84 | 85 | 84 | 88 |
| same, worst case: 24 mH and a cold 12 ohm coil | **211** | 117 | 113 | 100 | 96 |
| **1989-93**, one pulse per cycle, 7200 rpm, 20 mH | 94 | 70 | 76 | 78 | 86 |
| same, worst case | 137 | 88 | 95 | 87 | 90 |
| **1996-97**, 7200 rpm, 20 mH | 82 | 79 | 68 | 76 | 85 |
| same, worst case | 112 | 109 | 83 | 83 | 88 |
| **2001-05**, 7200 rpm, 20 mH | 85 | 83 | 72 | 78 | 86 |
| same, worst case | 115 | 112 | 87 | 85 | 89 |

- **Outside air at 60 C** (7200 rpm, 20 mH): 1989-93 clamps 146, processor 102, both just inside their limits. 1996-97: 99 and 94.
- **1994-95 and 1999-2000 were not run.** They have one injector per driver like 1996-97.
- **A pull is not the steady state** (1989-93, 20 mH, from cruise): the clamps are 28 C warmer after 10 s, 39 C after 60 s, 52 C once settled. In the worst case they pass 150 C within about 10 s of leaving cruise.

## What the figures rest on
- **Injector coil.** No published inductance for the Miata injector was found. Others of the type: 9 to 17 mH (Bosch), and one bench trace, published as 23.5 to 32.8 mH but about
  13 mH once the coil's resistance is taken off ([sources, 2027-01-01](../../../../research/injector_clamps_and_inductance.md)). Two earlier figures, 7.35 and 8.5 mH, have no source on record. At 16.5 ohm the
  clamps stay under 150 C at 40 C air up to the 24 mH simulated (about 143 C, interpolated). Resistance: 13.8 ohm for the 1990-93 injector (a seller's figure; Mazda gives 12 to 16), 16.5 ohm hot, copper at about 70 C.
  Earlier figures used 12 ohm, which nearly doubles the clamp heat (16.9 against 9.0 mJ per shot at 20 mH).
- **Case.** Top gap 24.5 mm, bottom gap 4.6 mm, 3 mm plastic, radiation 0.9; board level, free air round the case. On carpet the clamps are about 11 C hotter. In a plain bright aluminium box
  the model gives 13 to 14 C hotter, because bare metal radiates little; it leaves out the brackets and the car body, which carry heat away, so the stock case may well be cooler.
- **Heat through the harness wires is left out:** about 2 to 3 C cooler with 2 mW/K per wire.
- **Other losses** are the earlier assumptions (idle valve 1.3 A, heater 1 A average, 5 V and 3.3 V loads).

## Checks
Heat in equals heat out in every run. Grid of 0.8, 0.6 and 0.5 mm: hottest clamp 127, 128 and 129 C.

## Compare on a bench
Board bare and level in still 25 C air, 1989-93: clamps 55 C at 3500 rpm (14 mH), 84 C at 7200 rpm (14 mH), 103 C (20 mH). These are chip temperatures; the clamp's leads are 5, 11 and 16 C cooler.
A thermocouple on a clamp's lead and the injector's measured inductance would settle most of the uncertainty.

Scripts: [`temperature-model/`](temperature-model).
