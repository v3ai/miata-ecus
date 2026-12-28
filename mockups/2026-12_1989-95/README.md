# 1989-95 motherboard: connector mockup (2026-12-09)

> **Built into the boards on 2026-12-12:** motherboards rev 0.21 (1989-95), 0.17 (1996-97) and 0.18 (1999-2005), all routed
> from nothing ([CHANGES.md](../../CHANGES.md)). Two things differ from this mockup: D5 went to the daughterboard's notch, and
> J2's print says its pin order is a guess. This page stays for the reasoning and the wideband-cable evidence.

A placement mockup for the next 1989-95 motherboard revision, **not routed**. Three changes on the bottom of the
board, tried on this one board before they go to the others. The released board
([boards/mother/1989-95](../../boards/mother/1989-95/), rev 0.20) is unchanged; this board is made from it by
[scripts/mockup_8995.py](../../scripts/mockup_8995.py) (KiCad 7's python):

```
python3 scripts/mockup_8995.py boards/mother/1989-95/miata_mb_8995.kicad_pcb mockups/2026-12_1989-95/miata_mb_8995_mockup.kicad_pcb
scripts/render_strip.sh mockups/2026-12_1989-95/miata_mb_8995_mockup.kicad_pcb mockups/2026-12_1989-95/renders/mockup_bottom.png
```

Every track and via below y 169 (the daughterboard's lower land row ends at 167.3) is taken out, so KiCad shows those
connections as ratsnest; the ground pour is filled again. Only the PCB changed: the schematic, BOM, CPL and the
docs (INSTALL.md's case openings, J5's pin map) still describe rev 0.20.

| | |
|---|---|
| Mockup | ![mockup](renders/mockup_bottom.png) |
| Rev 0.20 (released) | ![rev 0.20](renders/rev0.20_bottom.png) |

## 1. J5: vertical Molex Micro-Fit 3.0 2x10

- **Part:** Molex 43045-2012, the vertical through-hole header with pegs, 3.0 mm pitch. It mates with the 43025-2000
  receptacle and 43030 crimp terminals, which take 20-24 AWG wire. A ribbon-cable plug took far thinner wire.
  - Mini-Fit Jr (5566-20A, 4.2 mm pitch) would also take 16-18 AWG, but a 2x10 is about 46 mm long against
    Micro-Fit's 34 mm.
- **Place:** back in the centre above the USB-C port, where the ordered boards (2026-11) and rev 0.19 had the vertical
  IDC header.
  - Pins 1-10 are at y 180, x 165.5 to 192.5, and pins 11-20 are 3 mm below.
  - The latch faces the board edge, so it can be pressed from the USB-C side and not from under the daughterboard.
- **Pin names:** on the silkscreen on either side of the header, each in line with its pin: pins 1-10's names above
  it, pins 11-20's below it, with the pin numbers at the ends.
- **R35 / R36:** the flex-fuel pull-up and the nitrous pull-down move to its left.
- **Pin numbering:** Molex numbers a dual-row Micro-Fit 1-10 along one row and 11-20 along the other, not odd/even
  like the IDC header. Each IDC pair keeps its column, so the pin numbers change:

| Micro-Fit pin | Signal | IDC pin (rev 0.20) | | Micro-Fit pin | Signal | IDC pin (rev 0.20) |
|---|---|---|---|---|---|---|
| 1 | IGN3 | 1 | | 11 | IGN4 | 2 |
| 2 | BOOST | 3 | | 12 | ALT | 4 |
| 3 | RELAY | 5 | | 13 | KNOCK | 6 |
| 4 | VR1+ | 7 | | 14 | VR1- | 8 |
| 5 | VR2+ | 9 | | 15 | VR2- | 10 |
| 6 | AFR | 11 | | 16 | FLEX | 12 |
| 7 | N2O | 13 | | 17 | +5V | 14 |
| 8 | +12V | 15 | | 18 | GND | 16 |
| 9 | GND | 17 | | 19 | GND | 18 |
| 10 | CANH | 19 | | 20 | CANL | 20 |

## 2. J2: Innovate Motorsports' LSU 4.9 sensor cable

**The cables.** Innovate sells three LSU 4.9 cables, which fit the LC-2, LM-2, MTX-L and others:

| Length | New part number | Old part number |
|---|---|---|
| 3 ft | 38900 | 3890 |
| 8 ft | 38870 | 3887 |
| 18 ft | 38890 | 3889 |

- The LSU 4.2 cables (38430 / 38100 / 38280, old 3843 / 3810 / 3828) have the same controller end but the 4.2's
  wider sensor plug, so they don't fit an LSU 4.9.
- 3888 / 38880 is the sensor, not a cable.

**The connector at the controller end.** It is a **Molex Micro-Fit 3.0, 2x4, 3.0 mm pitch**. The cable carries the
receptacle (43025-0800 type, female terminals), so the board takes the male header. How sure each part is:

- **The series and size:** two reports. People who built their own cables name the controller-end housing as Molex
  43025-0800 with 43030 terminals, one for the LC-2 (auto-bk.ru, 2017, read), one for the
  LM-2 (DIYEFI, seen only in search results: the site refused the page).
- **The gender:** the cable has the receptacle. Shop photos of the 3843, 3887, 3889 and 38900 show its face.

**The board side.** Molex 43045-0802 (gold, LCSC C505074; KiCad footprint 43045-0800), right-angle, with its mating
face on the bottom edge.

- It sits between the board's left edge and the USB-C port, centred at x 145, so the cable plugs in through one
  opening in the case's bottom edge.
- F1 (the heater fuse) lies flat just above it, centred on it (section 4).

**Innovate's cable very likely leaves out the trim resistor (RT, Bosch pin 5), and this board needs it.**

- **Evidence:** an owner who wired an LC-2 adapter: "everything worked on this scheme, pin 5 is not used" (auto-bk.ru);
  another: that pin "is not populated in Innovate's accessory plug" (motorkontrolle.de, 2018); the FOME wiki's warning on
  Innovate cables. Shop photos agree: the LSU 4.2 cable (3843) has contacts in five of its six sensor-end sockets, and
  in two different photos of the LSU 4.9 cable (3887, 38900) the same corner socket looks empty. The sensor cannot work
  without the other five wires, so the missing one has to be RT. (The photos alone don't show which pin number that
  corner is.) Innovate's controllers calibrate in free air instead, so they don't need it. A meter on a real cable
  would settle it.
- **Why it matters here:** the resistor (30-300 ohm, trimmed for each sensor, in the sensor's plug) sits across our
  pump-current resistor R110 through the RT pin. The firmware has no per-sensor correction and no free-air calibration.
  Without RT all the pump current goes through R110 and reads (RT + 61.9) / RT times too high, so every reading except
  lambda 1.00 is pushed outward. Calculated from Bosch's pump-current table, not measured:

| True lambda | Reads, RT = 300 ohm | RT = 100 ohm | RT = 60 ohm |
|---|---|---|---|
| 0.80 | 0.77 | 0.71 | 0.66 |
| 0.90 | 0.88 | 0.85 | 0.82 |
| 1.00 | 1.00 | 1.00 | 1.00 |
| 1.10 | 1.13 | 1.18 | 1.24 |

  Rich mixtures read richer than they are, so a tune or the closed loop would **lean the engine out under load**.
  **Do not use an Innovate cable on this board until this is solved.**

Ways to solve it:

1. **Use a cable that carries all six pins (recommended).** Haltech's data sheet for its LSU 4.9 extension (HT-010719,
   1.2 m) shows all six wires, calibration resistor (green, pin 5) included. Ballenger lists a 6-way LSU 4.9 extension (CONN-85773) and an 18 AWG pigtail.
   Crimp a 43025-0800 plug on the end: J2 stays as it is, with a pinout of our own.
2. Keep Innovate's cable and add free-air calibration to the wideband firmware.
3. Keep Innovate's cable, measure each sensor's resistor (plug pin 1 to pin 5) and fit that value across R110. It has to
   be changed with every sensor.

**The order of the cavities is still not known.** Innovate publishes no pinout for the 8 cavities, and a wide search
(below) found none. The closest was a diagram on auto-bk.ru that another owner checked with a meter ("your scheme is
correct"), but the linked file has been deleted.

- The nets on J2 in this mockup are provisional and are printed on the board as PINOUT NOT CHECKED.
- They use the Bosch sensor's own order on Molex circuits 1-6. 7 and 8 are left empty.

| Micro-Fit pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Provisional net | LSU_IP | LSU_VM | LSU_HTR_N | HTR_PWR | LSU_RT | LSU_UN | - | - |

**To settle the order** (only worth it for ways 2 and 3):

1. Buy the 3 ft cable (38900).
2. With a meter, take each of the 8 cavities to the Bosch connector's pins 1-6. The sensor end is the standard LSU 4.9
   plug: 1 IP (red), 2 VM (yellow), 3 heater - (white), 4 heater + (grey), 5 RT, 6 UN (black).
3. Note which cavity is Molex circuit 1, from the latch and Molex's drawing SD-43025.
4. Confirm that pin 5 goes nowhere.

**What was searched (2026-12-09 to 12, nothing found):** Innovate's manuals and cable sheet; shop listings and photos of all the
cables; the rusEFI, FOME, DIYEFI, HPAcademy, motorkontrolle.de and auto-bk.ru threads; and the 1,183 pages of
Innovate's old support forum that the Internet Archive would serve.

Sources: Innovate's sensor / cable identification sheet and LC-2 manual (11-0137C), Summit Racing's listings of
INN-38870 / 38900 / 38890, the DIYEFI and HPAcademy forum threads on the LM-2's Molex connectors, the rusEFI wiki
and MoTeC's LSU 4.9 sheet for the sensor end, and the FOME wiki for the trim-resistor note.

## 3. U2: the MAP sensor back on the right, barb down

- **Place:** U2 goes back to the right of the USB-C, close to where it stood up to rev 0.19 (224, 192, barb pointing
  left). It is now at (218.88, 196), turned so its barb still points straight down at the bottom edge.
  - The barb's tip is 0.4 mm inside the edge, as on rev 0.20, and the leads are at y 179.49.
- **Spacing:** U2 is a quarter inch (6.35 mm, `U2_DX`) further right than an even spacing about the USB-C would put it.
  - J2's silkscreen (right side) to J4's (left side): 22.01 mm.
  - J4's silkscreen (right side) to the bottom-left corner of U2's barb outline: 28.36 mm.
- **C1-C3:** they follow it, upright in a row centred above its six lead holes: C3, C1, C2 from left to right at
  y 175.89, 2.54 mm apart like the leads, pad 1 toward the leads (rev 0.20's column turned 90 degrees counterclockwise).
- **R35 / R36:** they stood near where it now is, and moved to J5 (above).

## 4. F1, F4 and D5: one column above J2

F4 (the add-on supply fuse) and D5 (the boost valve's freewheel diode) stood in the gap between J5 and U2. They now
make a column with F1, all three lying flat and centred above J2 at x 145, 2 mm apart:

| Part | y | Left pad | Right pad |
|---|---|---|---|
| D5 | 178.7 | AUX_VBAT (cathode) | OUT_BOOST, toward J5.2 |
| F4 | 184.5 | AUX_VBAT | VBAT_IN |
| F1 | 191.5 | HTR_PWR, toward J2.4 (provisional) | VBAT_IN |

The cost is a longer AUX_VBAT track from F4 to J5.8 (about 45 mm; F4 stood about 16 mm from it before). In the
[daughterboard key mockup](../2026-12_module-key/README.md) D5 goes to the notch instead, and F1 and F4 stay here.

## Checks on the mockup

- **KiCad 7 DRC:** the only new items are the expected unrouted ones: 55 unconnected, plus 25 dangling track and via
  ends left where the strip was cut.
  - Nothing new for courtyards (the rule is on, as an error), silkscreen or clearances.
  - The 4 hole-clearance items on J4 and its 2 starved thermals are the same on the released board under KiCad 7.
    KiCad 9's DRC of the release passes.
- **scripts/jlc_spacing.py:** 0 pairs under JLCPCB's recommended SMD spacing.
- **Not run:** `silk_clean.py --check` needs KiCad 9.

## Before this becomes a revision

- Measure the Innovate cable's pinout (above) and set J2's nets.
- Change the schematic: J5 becomes a Conn_02x10 with Molex numbering, and J2 becomes the Micro-Fit 2x4. Update
  `scripts/mb_common.py` (J2's part and note, J5's footprint) and `scripts/j5_labels.py`'s pin table for the new
  numbering.
- Route the bottom strip again: `mb_rev20.sh`'s steps 3-7 with the new places.
- Update INSTALL.md's case openings: J2 at x 145, USB-C at x 180 and the MAP barb at x 214.85, all on the bottom edge.
  J5 no longer leaves through the edge.
- Update the firmware/docs pin maps for J5's new numbers, and the BOMs (43045-2012 and 43045-0802, with LCSC stock
  checked).
- Then the same three changes on the 1996-97, 1999-2000 and 2001-05 boards.
