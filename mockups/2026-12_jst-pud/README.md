# A JST PUD add-on header, two mockups for every year (2026-12-23)

J5, the 20-pin add-on header, as a 2 mm JST PUD instead of the 3 mm Molex Micro-Fit, in two places, on all four motherboards. **Placement only, not routed.**

**Chosen on 2026-12-23: A, on the edge.** The [released boards](../../boards/mother/) have it since rev 0.27 / 0.22 / 0.24 / 0.23, routed, and the
[printed cases](../../case/README.md) are cut for it. This page is the record of the choice; "now" on it means the Micro-Fit boards before that. Its scripts
ran on the repository as of commit b739680.

| | A: on the edge | B: where the Molex is |
|---|---|---|
| Boards: `miata_mb_<year>_j5_...` | 1989-95 [`8995_j5_edge`](miata_mb_8995_j5_edge.kicad_pcb), 1996-97 [`9697`](miata_mb_9697_j5_edge.kicad_pcb), 1999-2000 [`9900`](miata_mb_9900_j5_edge.kicad_pcb), 2001-05 [`0105`](miata_mb_0105_j5_edge.kicad_pcb) | 1989-95 [`8995_j5_centre`](miata_mb_8995_j5_centre.kicad_pcb), 1996-97 [`9697`](miata_mb_9697_j5_centre.kicad_pcb), 1999-2000 [`9900`](miata_mb_9900_j5_centre.kicad_pcb), 2001-05 [`0105`](miata_mb_0105_j5_centre.kicad_pcb) |
| Header | S20B-PUDSS-1, side entry | B20B-PUDSS-1, top entry (LCSC C2683600; B20B-PUDSS is the same without the locating peg) |
| Along the bottom edge | wideband, **20-pin**, USB-C, MAP | wideband, USB-C, MAP, as now |
| What else moves | wideband plug J2 and the fuses F1 and F4 above it, 6 mm to the left | nothing |
| Gaps | 4.1 mm to the wideband plug, 4.4 mm to USB-C | - |
| Height above the board, plug in | 8.9 mm | 11 mm, plus the bend of the wires |
| Wires | leave straight through the case wall | go up, turn under the lid, and still need a way out of the case |
| Case | one more opening between the wideband plug and USB-C; the wideband opening moves 6 mm | one more slot, above USB-C, big enough to pass the plug through |
| Free board | the 35 x 10 mm where the Micro-Fit stood | about 13 mm more width beside J5 |

## Installed, year by year

In the [printed cases](../../case/README.md), cut for each mockup: harness plugs, wideband plug, the 20-pin plug, USB-C and the hose on the MAP sensor.

### 1989-95

| A: on the edge | B: where the Molex is |
|---|---|
| <img src="renders/installed/8995_edge_rear.jpg" alt="1989-95, on the edge, closed"> | <img src="renders/installed/8995_centre_rear.jpg" alt="1989-95, upright, closed"> |
| <img src="renders/installed/8995_edge_open.jpg" alt="1989-95, on the edge, opened"> | <img src="renders/installed/8995_centre_open.jpg" alt="1989-95, upright, opened"> |

### 1996-97

| A: on the edge | B: where the Molex is |
|---|---|
| <img src="renders/installed/9697_edge_rear.jpg" alt="1996-97, on the edge, closed"> | <img src="renders/installed/9697_centre_rear.jpg" alt="1996-97, upright, closed"> |
| <img src="renders/installed/9697_edge_open.jpg" alt="1996-97, on the edge, opened"> | <img src="renders/installed/9697_centre_open.jpg" alt="1996-97, upright, opened"> |

### 1999-2000

| A: on the edge | B: where the Molex is |
|---|---|
| <img src="renders/installed/9900_edge_rear.jpg" alt="1999-2000, on the edge, closed"> | <img src="renders/installed/9900_centre_rear.jpg" alt="1999-2000, upright, closed"> |
| <img src="renders/installed/9900_edge_open.jpg" alt="1999-2000, on the edge, opened"> | <img src="renders/installed/9900_centre_open.jpg" alt="1999-2000, upright, opened"> |

### 2001-05

| A: on the edge | B: where the Molex is |
|---|---|
| <img src="renders/installed/0105_edge_rear.jpg" alt="2001-05, on the edge, closed"> | <img src="renders/installed/0105_centre_rear.jpg" alt="2001-05, upright, closed"> |
| <img src="renders/installed/0105_edge_open.jpg" alt="2001-05, on the edge, opened"> | <img src="renders/installed/0105_centre_open.jpg" alt="2001-05, upright, opened"> |

### The harness side

The same for both mockups.

| 1989-95 | 1996-97 |
|---|---|
| <img src="renders/installed/8995_edge_front.jpg" alt="1989-95, two plugs"> | <img src="renders/installed/9697_edge_front.jpg" alt="1996-97, four plugs"> |
| **1999-2000** | **2001-05** |
| <img src="renders/installed/9900_edge_front.jpg" alt="1999-2000, three plugs"> | <img src="renders/installed/0105_edge_front.jpg" alt="2001-05, three plugs"> |

On 1999-2000 one bay of the header stays empty: the car has three plugs, the header four bays.

**From drawings and the board files:** boards, parts, headers, pin places, the JST plugs, USB-C, the cases and their openings. **Drawn by eye:** the car's harness plugs outside
the header, the colours of its wires, the looms and how the cables lie. "Opened" is the case without its upper lid (1989-95), or with the roof sliced off to look in (1996-2005).

## The cutouts

| A: on the edge | B: where the Molex is |
|---|---|
| <img src="renders/installed/8995_edge_cutouts.jpg" alt="1989-95 case, openings for the edge header"> | <img src="renders/installed/8995_centre_cutouts.jpg" alt="1989-95 case, openings for the upright header"> |
| <img src="renders/installed/9697_edge_cutouts.jpg" alt="1996-97 case, openings for the edge header"> | <img src="renders/installed/9697_centre_cutouts.jpg" alt="1996-97 case, openings for the upright header"> |
| <img src="renders/installed/0105_edge_cutouts.jpg" alt="2001-05 case, openings for the edge header"> | <img src="renders/installed/0105_centre_cutouts.jpg" alt="2001-05 case, openings for the upright header"> |

Top to bottom: 1989-95, 1996-2000, 2001-05. The printable files are in [`cases/`](cases/), three shapes for each mockup. For a stock case the same openings apply. Measured from the
board's left edge, component side up and the harness away from you, and up from the board's top face:

| Opening | A: from - to | B: from - to | Up to |
|---|---|---|---|
| Wideband plug | 32.7 - 45.4 mm | 37.8 - 52.2 mm | 10 mm |
| 20-pin plug | 47.4 - 71.9 mm | - | 10 mm |
| 20-pin plug's wires | - | 65.5 - 92.5 mm, round ends | from 9.4 to 19.4 mm |
| USB-C | 73.8 - 86.2 mm | 73.0 - 87.0 mm | 5.8 mm |
| MAP hose | 10 mm hole at 114.9 mm | the same | middle at 6.1 mm |

- The strips between the openings of A are 2 mm wide: in a printed case they are easy to break while the lid is off.
- In A both JST plugs end 1 to 3 mm inside the wall's outer face. Their latch is reached with a small screwdriver, not a finger.
- In B the wires come out right above the USB-C plug and cover most of it, and the lid has to come off to unplug the 20 pins.

## The boards

**A, on the edge** (1989-95)

![A, copper and print](renders/edge.png)

**B, where the Molex is** (1989-95)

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

- KiCad's design rule check: no overlaps, no clearance or print errors on either board. What it lists comes from the missing tracks: 56 to 60 open connections a board, and two USB-C ground
  pads short of thermal spokes. (On 2001-05 it also lists three courtyard overlaps at the harness header, which the released board has too.)
- Every pad of J5 carries the net the table says (taken from the released boards' own J5).
- The cases: every board and part goes in from below, with 0.5 mm to spare or more, the way for each plug is free, and the upright header's plug fits through its slot
  (`case/check.py`).
- Header outlines, holes and the peg against JST's drawing (pages 2 and 4).

Not checked: routing, and a real plug in a real case. Nothing has been printed.

Pictures: `export_cases.py` (CadQuery), `viewer/pcb3d.py` and `scene.py` (Blender 4.5). Boards made by [scripts/mockup_pud.py](../../scripts/mockup_pud.py) (KiCad 7's python): `python3 scripts/mockup_pud.py edge|centre <released board> <out>`.
