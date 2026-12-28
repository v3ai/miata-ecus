# All motherboards: parts away from the daughterboard's solder lands, J5 turned (2026-12-12)

**Built into the boards on 2026-12-12:** motherboards rev 0.22 / 0.18 / 0.19 ([boards/mother/](../../boards/mother/)). This page is the
mockup they came from; "now" below means the boards before, rev 0.21 / 0.17 / 0.18.

![Before and after, 1989-95](renders/before_after_1989-95.jpg)

Red: the parts beside the lands now, and R28. Yellow: the new places, and J5's latch.

![The 1989-95 mockup](renders/mockup_8995_iso.jpg)

The other years: [1996-97](renders/mockup_9697_iso.jpg), [1999-2000](renders/mockup_9900_iso.jpg),
[2001-05](renders/mockup_0105_iso.jpg).

## 1. Resistors and diodes away from the lands

The daughterboard is soldered along its two long edges. Resistors and diodes stood 0.6 to 3.1 mm from those lands: no
room for an iron's tip, and easy to knock off or bridge. Now every one is at least 9 mm away.

**At the top, one row centred on the board** under the harness connector. Each board has its own share of these parts, so
the places differ a little from board to board. Left to right:

| Part | What it does | Boards | Gap now | Mockup |
|---|---|---|---|---|
| R28 | Pull-up to 5 V; stood alone under the connector | 1989-95 | 18.8 mm | 9.0 mm |
| R37 | Tachometer pull-up | 1996-97, 1999-2000 | 3.1, 2.6 mm | 9.6 mm |
| D3, D4 | Injector clamps | 1989-95 | 3.0 mm | 10.3 mm |
| R29, R30 | The two links of harness pin 2L | 1989-95 | 0.6, 1.3 mm | 9.0 mm |
| D1 | Idle valve freewheel diode | all | 1.4 mm | 9.6 mm |
| D2 | VVT / purge valve freewheel diode | 1989-95, 2001-05 | 1.4 mm | 9.6 mm |

**At the bottom, two groups either side of J5**, in the same places on every board, both level with the middle of J5:

| Part | What it does | Boards | Gap now | Mockup | Place |
|---|---|---|---|---|---|
| R20, R21, R22 | Switch input pull-ups | all | 0.7 mm | 11 to 17 mm | left block, on the side of F4's battery feed |
| R27 | Pull-up to 5 V | 1989-95 | 0.7 mm | 11 mm | left block |
| R35, R36 | Flex-fuel pull-up, nitrous pull-down; were right beside J5 | all | 12.5, 15.5 mm | 14, 17 mm | left block, 3 mm further from J5 |
| R1, R6 | CAN termination | all | 1.3 mm | 12.5, 15.5 mm | right of J5, about 5 mm from it |

The board's printed name moves down into the strip this clears. Not moved: C1-C3 (7.6 mm from the lands, above the MAP
sensor's leads) and D5 (the module key, in the notch on the edge that has no castellations).

## 2. J5 turned 180 degrees

Its latch faces the daughterboard instead of the board's bottom edge. The whole part turns, not only its picture: the
latch is on one side of the housing. Every signal stays at the same spot on the board, so the printed names don't move,
but **every pin number changes: the signal of pin n is now on pin 21 - n** (pin 1 was IGN3 and is now CANL).

The latch is about 11 mm from the daughterboard's edge: check that a finger reaches it with the wires in place.

## Checks

Each board was routed again from nothing, the way rev 0.21 was: every connection is made. KiCad 9's design-rule check
gives 0 unconnected on all four, and 0 errors on 1989-95 and 1996-97. **1999-2000 has 2 errors and 2001-05 has 1**, all the
same kind: a ground pad (U4 pin 2 on both, R36 on 1999-2000) has one copper spoke to the ground pour where the rule asks for
two; to be put right before a release.

| Board | Signal track, released | Mockup |
|---|---|---|
| 1989-95 | 4851 mm | 4961 mm |
| 1996-97 | 4061 mm | 4116 mm |
| 1999-2000 | 4609 mm | 4716 mm |
| 2001-05 | 4855 mm | 4881 mm |

Not done: the schematics and parts lists, J5's pin tables (INSTALL.md, the pin maps, the quick starts), the fabrication
files, and the release checks.

## Made with

`ROUTER=<v3ai/router>/bin/router K9=<python with pcbnew 9> scripts/mockup_lands.sh <released board> <mockup board>`
([mockup_lands.py](../../scripts/mockup_lands.py) holds the places).
