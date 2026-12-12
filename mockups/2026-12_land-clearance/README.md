# All motherboards: parts away from the daughterboard's solder lands, J5 turned (2026-12-12)

A mockup for the next motherboard revision. The released boards ([motherboards/](../../motherboards/), rev 0.21 / 0.17 /
0.18) are unchanged.

![Before and after, 1989-95](renders/before_after_1989-95.jpg)

Red: the parts beside the lands now. Yellow: their new places, and J5's latch (R35 and R36 in the left block were there already).

![The 1989-95 mockup](renders/mockup_8995_iso.jpg)

The other years: [1996-97](renders/mockup_9697_iso.jpg), [1999-2000](renders/mockup_9900_iso.jpg),
[2001-05](renders/mockup_0105_iso.jpg).

## 1. Resistors and diodes away from the lands

The daughterboard is soldered along its two long edges. Resistors and diodes stood 0.6 to 3.1 mm from those lands: no
room for an iron's tip, and easy to knock off or bridge. Now every one is at least 9 mm away. The places are the same on
every board that has the part.

| Part | What it does | Boards | Gap now | Mockup | New place |
|---|---|---|---|---|---|
| D1 | Idle valve freewheel diode | all | 1.4 mm | 9.6 mm | straight up, toward the harness connector |
| D2 | VVT / purge valve freewheel diode | 1989-95, 2001-05 | 1.4 mm | 9.6 mm | beside D1 |
| D3, D4 | Injector clamps | 1989-95 | 3.0 mm | 10.3 mm | straight up, nearer the harness they protect against |
| R29, R30 | The two links of harness pin 2L | 1989-95 | 0.6, 1.3 mm | 9.0 mm | right under pin 2L |
| R37 | Tachometer pull-up | 1996-97, 1999-2000 | 3.1, 2.6 mm | 9.6 mm | same row as D1 |
| R20, R21, R22 | Switch input pull-ups | all | 0.7 mm | 9.5 to 15.5 mm | left of J5, on the side of F4's battery feed |
| R27 | Pull-up to 5 V | 1989-95 | 0.7 mm | 9.5 mm | above R35, which has the same supply |
| R1, R6 | CAN termination | all | 1.3 mm | 12.5, 15.5 mm | right of J5, level with its two CAN pins |

The board's printed name moves down into the strip this clears. Not moved: C1-C3 (7.6 mm from the lands, above the MAP
sensor's leads) and D5 (the module key, in the notch on the edge that has no castellations).

## 2. J5 turned 180 degrees

Its latch faces the daughterboard instead of the board's bottom edge. The whole part turns, not only its picture: the
latch is on one side of the housing. Every signal stays at the same spot on the board, so the printed names don't move,
but **every pin number changes: the signal of pin n is now on pin 21 - n** (pin 1 was IGN3 and is now CANL).

The latch is about 11 mm from the daughterboard's edge: check that a finger reaches it with the wires in place.

## Checks

Each board was routed again from nothing, the way rev 0.21 was: every connection is made. KiCad 9's design-rule check
gives 0 errors and 0 unconnected on 1989-95, 1999-2000 and 2001-05. **1996-97 has 3 errors**: the USB-C connector's ground pads
have one copper spoke to the ground pour where the rule asks for two; to be put right before a release.

| Board | Signal track, released | Mockup |
|---|---|---|
| 1989-95 | 4851 mm | 4904 mm |
| 1996-97 | 4061 mm | 4136 mm |
| 1999-2000 | 4609 mm | 4644 mm |
| 2001-05 | 4855 mm | 4831 mm |

Not done: the schematics and parts lists, J5's pin tables (INSTALL.md, the pin maps, the quick starts), the fabrication
files, and the release checks.

## Made with

`ROUTER=<v3ai/router>/bin/router K9=<python with pcbnew 9> scripts/mockup_lands.sh <released board> <mockup board>`
([mockup_lands.py](../../scripts/mockup_lands.py) holds the places).
