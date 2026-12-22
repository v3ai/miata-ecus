# 1989-95 motherboard: a JST PUD add-on header, two mockups (2026-12-22)

J5, the 20-pin add-on header, as a 2 mm JST PUD instead of the 3 mm Molex Micro-Fit, in two places. **Placement only, not routed.** The released board
([motherboards/1989-95](../../motherboards/1989-95/), rev 0.26) is unchanged.

| | A: on the edge | B: where the Molex is |
|---|---|---|
| Board | [`miata_mb_8995_j5_edge.kicad_pcb`](miata_mb_8995_j5_edge.kicad_pcb) | [`miata_mb_8995_j5_centre.kicad_pcb`](miata_mb_8995_j5_centre.kicad_pcb) |
| Header | S20B-PUDSS-1, side entry | B20B-PUDSS-1, top entry (LCSC C2683600; B20B-PUDSS is the same without the locating peg) |
| Along the bottom edge | wideband, **20-pin**, USB-C, MAP | wideband, USB-C, MAP, as now |
| What else moves | wideband plug J2 and the fuses F1 and F4 above it, 6 mm to the left | nothing |
| Gaps | 4.1 mm to the wideband plug, 4.4 mm to USB-C | - |
| Height above the board, plug in | 8.9 mm | 11 mm, plus the bend of the wires |
| Wires | leave straight through the case wall | go up, turn under the lid, and still need a way out of the case |
| Case | needs an opening about 24 x 10 mm between the wideband plug and USB-C; the wideband opening moves 6 mm | no change |
| Free board | the 35 x 10 mm where the Micro-Fit stood | about 13 mm more width beside J5 |

**A, on the edge**

![A](renders/edge_3d.jpg)
![A, copper and print](renders/edge.png)

**B, where the Molex is**

![B](renders/centre_3d.jpg)
![B, copper and print](renders/centre.png)

**Now (rev 0.26)**

![rev 0.26](renders/rev0.26.png)

## The connector

From JST's data sheet (ePUD.pdf), the same family as the wideband plug J2:

| | JST PUD | Molex Micro-Fit (now) |
|---|---|---|
| Pitch, header length | 2.0 mm, 22 mm | 3.0 mm, about 34 mm |
| Wire | 22 to 28 AWG, insulation 0.76 to 1.5 mm | 20 to 24 AWG |
| Current per contact | 3 A with 22 AWG | - |
| Temperature | -25 to +85 °C, **including its own warming** | - |
| Plug for the car's side | housing PUDP-20V-S, contacts SPUD-001T-P0.5 (22 to 26 AWG) or SPUD-002T-P0.5 (24 to 28 AWG) | 43025-2000 |

- 3 A is enough for every pin: the +12 V pin is fused at 1.1 A (F4), the rest are signals and small loads.
- The 8-way wideband plug and the 20-way plug differ in length, so they cannot be swapped.
- 85 °C is the weak point, for J5 as for J2 today: a closed car in the sun plus the ECU's own heat comes near it.

## Pin numbers

JST numbers odd and even: the odd row lies toward the daughterboard. Every signal keeps the place it has now, so the numbers are those of the ribbon header
the boards had before the Micro-Fit. The same on both mockups:

| Pin | Signal | Pin | Signal | | Pin | Signal | Pin | Signal |
|---|---|---|---|---|---|---|---|---|
| 1 | IGN3 | 2 | IGN4 | | 11 | AFR | 12 | FLEX |
| 3 | BOOST | 4 | ALT | | 13 | N2O | 14 | +5V |
| 5 | RELAY | 6 | KNOCK | | 15 | +12V | 16 | GND |
| 7 | VR1+ | 8 | VR1- | | 17 | GND | 18 | GND |
| 9 | VR2+ | 10 | VR2- | | 19 | CANH | 20 | CANL |

## Checked

- KiCad's design rule check: no overlaps, no clearance or print errors on either board. What it lists comes from the missing tracks: 59 open connections, and two USB-C ground
  pads short of thermal spokes.
- Every pad of J5 carries the net the table says (taken from rev 0.26's own J5).
- Header outlines, holes and the peg against JST's drawing (pages 2 and 4).

Not checked: routing, a real plug in a real case, and the other years' boards, which have the same bottom strip.

Made by [scripts/mockup_pud.py](../../scripts/mockup_pud.py) (KiCad 7's python): `python3 scripts/mockup_pud.py edge|centre <released board> <out>`.
