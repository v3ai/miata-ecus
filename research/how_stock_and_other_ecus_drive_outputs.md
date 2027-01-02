# How the stock ECUs and other plug-in ECUs drive and ground things (2027-01-01)

Asked: how do the stock Miata ECUs and the competitors drive their outputs, ground their boards and handle the rest, next to this project's boards?

**Read for this**
- 1990 1.6 ECU: a hobbyist's complete KiCad redraw of Denso board 079721-2351 ([jawamustang/079721-2351](https://github.com/jawamustang/079721-2351)), net by net,
  checked against photos. Its author calls it near the original and has not built it. Two values in it are wrong (below).
- 1994-2005 ECUs: photographs only. The photographs belong to other people and are not in this repository. Part markings are read; **what a part does is
  worked out from its type and place, because no track was followed from the pin.**
- rusEFI Hellen (NA6 rev D, NA8 rev A, NB1 rev C, NB2 rev F): schematics and parts lists. Speeduino NA6 PNP v1.3: board file, pads traced.
- This project: the one-board drafts in [boards/drafts/one-board/](../boards/drafts/one-board/README.md), board files.

Nothing was measured. Marks: **T** traced in a board file or netlist, **R** marking read on a photo, **I** inferred.

## In short
- **Every other ECU read absorbs the injector's turn-off kick at the driver:** at 50 to 70 V in the 1994-2005 stock ECUs, 60 to 70 V in Hellen, 41 to 52 V in Speeduino. None returns it to the battery
  at a low voltage as the drafts do (about 36 V). A higher voltage closes the injector sooner: about 0.15 ms at 65 V against 0.28 ms.
- **The 1990 ECU keeps three grounds apart**: power, signal and case. Later ones show the same signs. The drafts use one ground.
- **The stock case is joined to the circuit only through small capacitors** (1990 traced, 2001-05 seen). All five drafts tie the case to ground at every screw hole.
- **Stock switch inputs pass about 20 mA** through the switch. The drafts pass about 3 mA.
- **The stock 5 V supply transistor is the part that gets the metal**, in every generation. The injector drivers stand in free air from 1994 on.

## Injectors

| ECU | Driver | Channels | Where the turn-off energy goes | Basis |
|---|---|---|---|---|
| 1990-93 1.6 | 2SD1415 Darlington (100 V, 7 A), screwed to the heat-sink bar | 2, each feeding two injectors | 0.68 µF 100 V film capacitor + 47 ohm to power ground. No diode, no zener | T; capacitor R ("684K100"); transistor type from the redraw |
| 1994-95 1.8 | 2 x Sanken STA460C (two Darlingtons each) | 4 | Clamp inside the part, 50 to 70 V, 200 mJ | R; channel use I |
| 1996-97 1.8 | STA460C, two packs (the type is readable on one) | 4 | Same | R; channel use I |
| 1999-2000 1.6 and 1.8 | 2 x Sanken STA461C | 4 | Clamp inside, 60 to 70 V, 80 mJ. Capacitor places at the pins are empty | R; channel use I |
| 2001-05 1.8 | Sanken SDC09, surface mount, two packs (type readable on one) | 4 | 60 to 70 V | R; channel use I |
| rusEFI Hellen, all four | ZXMS6005SG, one per injector | 4 | Clamp inside, 60 to 70 V, 480 mJ | T (parts lists) |
| Speeduino NA6 v1.3 | VNLD5090 dual, 1 k in series with each input | 4 | Clamp inside, 41 to 52 V | T |
| Alex Engineering NB (Speeduino based) | Two 8-pin dual drivers, type not readable | 4 | Rev 2.50 adds a diode and a resistor at each injector; 2.09 has none | layout R |
| ME221, AMP EFI, Link | Not published | | | |
| **Ours, prototypes** (rev 0.9) | VND7NV04 | 4 | Clamp inside, 40 to 55 V | T |
| **Ours, drafts** | VND7NV04, 220 ohm in series | 4 | Diode + 16 V TVS to the battery wire, about 36 V | T |

**What the voltage does.** Calculated for one 13.8 ohm injector at 14.4 V, time for the current to fall to 35 %, ideal clamp:

| Clamp at | 9 mH | 13 mH | 17 mH | Who |
|---|---|---|---|---|
| 36 V | 0.20 ms | 0.28 ms | 0.37 ms | our drafts |
| 45 V | 0.15 ms | 0.22 ms | 0.29 ms | our prototypes, Speeduino |
| 65 V | 0.10 ms | 0.15 ms | 0.19 ms | 1994-2005 stock, Hellen |
| 100 V | 0.06 ms | 0.09 ms | 0.12 ms | upper limit for 1990-93 stock |

- So on the drafts an injector stays open about 0.1 to 0.2 ms longer than on a stock ECU. That is a fixed offset the injector dead time in the tune has to cover; **dead-time
  figures copied from a stock or Hellen tune will be slightly off**. What the draft's clamp buys is less heat in the drivers.
- **1990-93:** with 0.68 µF alone, two 13 mH injectors would reach about 170 V, and the transistor is rated 100 V. Either the transistor itself breaks down
  on each pulse or the injectors' working inductance is far lower (about 3 mH would stay under 100 V). Not settled; a scope on pin 2U would show it.

## Other outputs

| Output | 1990-93 (T) | 1994-97 | 1999-2005 | Hellen (T) | Speeduino NA6 (T) | Our drafts (T) |
|---|---|---|---|---|---|---|
| Ignition signal | 5 V through 63 ohm, CE1A3Q pulls it down, 2.2 ohm in series. Referred to **signal** ground | Small transistors, 390 ohm 1 W pull-ups (I) | Two matching stages with 390 ohm (I) | 5 V logic chip, 10 ohm | TC4424A gate driver, 5 V | TC4427 pulls up through 100 ohm and a diode, NCV8402AD pulls down |
| Idle valve | 2SC4065 with 0.47 ohm in its ground leg; 8.2 ohm + diode back to +12 V | 2SD1590 (1994-95) or 2SD2162 (1996-97) on the heat sink, 1.0 ohm sense resistor and an 8-pin chip: **current-controlled** (I) | Upright transistor, 1.0 ohm resistor and a 14-pin chip (1999-2000, I) | Low side + Schottky to battery | VNLD5090 + Schottky to 12 V | VND7NV04 + Schottky to battery |
| Purge valve | CE1A3Q, 3.9 ohm in series, 63 ohm + diode to +12 V | STA413A four-way pack (1994-95, I) | Small transistors (I) | Low side | Not traced | VND7NV04; Schottky to battery on 1989-93 |
| Relays, A/C | CE1A3Q, 3.9 ohm in series, clamp inside the part | as purge | as purge | ULN2003A, shared clamp | MC33814 | NCV8402AD, clamp inside |
| Lamp, codes | RN1006, 330 ohm in series, signal ground | not read | not read | ULN2003A | not traced | NCV8402AD |
| Variable valve timing | none | none | not identified | AUIPS2041L + Schottky (NB2) | none | VND7NV04; clamp parts differ by board |

- The stock relay and solenoid outputs have a **small resistor in series (2.2 to 8.2 ohm)**, which limits the current if the wire is shorted. The protected chips here do that
  electronically.
- **The 1990 ECU checks its own solenoids.** The idle and purge outputs feed back through diodes, 10 k, a zener and a transistor to one processor pin, which looks like a test for the turn-off pulse: no pulse, broken wire (I).
- From 1994 on the stock idle stage appears to measure the valve's current. Ours and the other open boards switch it blind, so idle flow drifts with battery voltage and coil temperature unless the tune corrects it.

## Grounds

| ECU | Arrangement | Basis |
|---|---|---|
| 1990-93 | **Three nets.** Power: pins 2A, 2B (injectors, idle, purge, A/C relay). Signal: pins 2C, 2D (processor, sensors, 5 V, ignition signals). Case: screw pads only. One diode (D901) is the only part between power and signal ground on the board; they meet in the car's wiring | T |
| 1994-95 | Separate copper areas, with D901 again across a gap | R; that it is the same link I |
| 1996-2000 | Wide copper under the drivers split from the logic area by narrow gaps. Where they join was not visible | R |
| 2001-05 | Case pads cut off from the ground copper by slits, with small capacitors across them | R |
| Hellen NA6 | One net | T |
| Hellen NB2 | Power and sensor grounds are separate nets with their own pins; the joining point is not on the main sheet | T |
| Speeduino NA6 | One net | T |
| **Our drafts** | One net | T |

**The case**

| | Stock 1990-93 | Stock 2001-05 | Our drafts |
|---|---|---|---|
| Screw pads to circuit ground | 10 nF capacitors only (to signal ground and to both 12 V supplies) | Small capacitors across slits | Directly, at all five holes (six on 1989-93 and 1994-95) |

If the case touches the body, a direct tie gives engine-driver current a second way home through the ECU's screws, and can put a voltage between the sensors' ground and the board's.
The stock design avoids that. Not shown to be a fault here: the prototype runs its car. Whether a stock case touches the body when bolted in was not checked.

## Supply

| | Main parts | Basis |
|---|---|---|
| 1990-93 | Two diodes feed the regulator from the permanent and switched supplies; large axial clamp diode; reverse diode; controller chip + 2SB1015 on its own bracket; 220 µF on 5 V | T; 2SB1015 from the redraw |
| 1994-95 | 2SB1015 on a bracket (R), 0.27 ohm 1 W beside it, three-legged EMI filters at the supply pins | R |
| 1996-97 | Transistor on the cast bar (type not readable), large axial clamp, electrolytics at the supply | R |
| 1999-2000 | 2SB1453, the only part on the cast block; surface-mount clamp | R |
| 2001-05 | One transistor on the rail; clamp soldered to a via-filled pad | R |
| Hellen | 30 V TVS, resettable fuse, series diode, switching regulator to 5 V, TVS on 5 V, protected 12 V feed | T |
| Speeduino | 40 V TVS + varistor, series diode, MC33814 with an outside transistor (linear), fused 5 V for sensors | T |
| **Our drafts** | 30 V TVS, diode, resettable fuses, switching regulator, separate protected 5 V for sensors | T |

**Leaking capacitors.** Brown residue and eaten tracks around the supply electrolytics are visible on 1994-95 (C003) and 1996-97 (C003/C006) units, and dirt at the same place on one 1999-2000 unit. On a stock ECU from
these years, look there first.

## Inputs

| | 1990-93 stock (T) | Hellen (T) | Speeduino (T) | Our drafts (T) |
|---|---|---|---|---|
| A/C, clutch and steering switches | 680 ohm to 12 V: **about 20 mA** through the contact | 4.7 k or 10 k, selectable | not traced | 4.7 k or 5.1 k to battery: **about 3 mA** |
| Blower and others | 2.2 k to 12 V: about 6 mA | as above | not traced | as above |
| Crank, cam | 1 k to 5 V, 10 k in series, comparator | comparator or Schmitt input | 1 k, 220 ohm + 0.1 µF | see [VERIFICATION.md](../VERIFICATION.md) |
| Temperature sensors | 2.7 k 2 % to 5 V | 2.7 k class | 2.49 k | 2.7 k |
| Spike protection | 10 k in series + capacitor arrays | 4.7 k + clamp arrays | 470 ohm + 0.22 µF + clamp array | series resistors + clamps |

Old switch contacts need some current to break through oxide. 3 mA is enough for many, but 20 mA is what these cars' switches were given.

## Brains and build

| | Processor | If it stops | Build |
|---|---|---|---|
| 1990-93 | MP5273 (B63H, manual), MP5370 (B66B, automatic); separate converter chip | **MP493 chip keeps injection and spark going** | Through-hole, two layers |
| 1994-95 | D151802-8050 with a separate ROM | MP493 again | Mixed, parts on both sides |
| 1996-97 | Two large chips, markings unreadable | not identified | Mixed |
| 1999-2000 | D151806-5740 + flash 29F200 (US 1.8); D151806-4631 (Japan 1.6) | not identified | Mixed, clear coating over the board |
| 2001-05 | D151807-6940 (Japan 1.8) | not identified | Mostly surface mount, coating near the header |
| Hellen | STM32F407 | no backup chip | Modules on a carrier |
| Speeduino | Arduino Mega plugged on | no backup chip | Two boards |
| **Ours** | STM32F407 | no backup chip | One board |

- Manual and automatic 1990-93 boards are the same board; the automatic has a few more output parts fitted (T851, T852).
- The US 1.8 of 1999-2000 uses a different board (279721-0044) from the Japanese 1.6 and 1.8 and a German one (all 279721-0061). US 1996 boards have more outputs fitted than Japanese ones.

## Worth considering here (nothing changed)
1. **Case to ground through capacitors** instead of straight to the screw pads, or one tie with the rest on capacitors. First check with a meter whether a stock case touches the body when bolted in.
2. **Stronger pull-ups on the switch inputs** (about 1 k, rated for the heat: 0.2 W at 14.4 V).
3. **Injector dead time** in the base tunes: check it is the figure for a 36 V clamp, not one copied from a stock or Hellen tune.
4. **Read back the idle and purge outputs** so a broken wire sets a code.
5. Keep the separate power and signal grounds of the harness apart on the board until one chosen point, if the ground is ever laid out again.

## Corrections to what was on record
- **Hellen's injector driver is the ZXMS6005SG, not the AUIPS2041L**, on all four Miata boards. The [earlier note](other_miata_pnp_boards.md) had read the module's default parts list. The AUIPS2041L is fitted only on the NB2, for
  idle and valve timing. So the remark that Hellen's driver is too small for two injectors was about a part not fitted.
- **Hellen's NB1 and NA8 use the 105 °C processor** (STM32F407ZGT7), so "nobody uses it" was wrong.
- **In the 1990 redraw:** R805 is 0.47 ohm (read on two ECUs), not 8.2; C711 and C721 are 0.68 µF, not "680 fF".

## Not settled
- Injector pins to driver legs on 1994-2005: a continuity check on one dead ECU per generation would settle it.
- Where power and signal ground meet on 1994-2005, and the type of most small transistors.
- No photos of an opened US, European or Mazdaspeed 2001-05 unit, or an opened 1997 US one.

## Sources
- Sanken [STA460C](https://cdn.eicom.ru/media/PDF/8121111.pdf); Sanken automotive catalogue with [SDC09, STA460C and STA461C](https://mofler.com/uploads/attachments/monthly_2019_06/143827062-datashet-automotriz.pdf7d93b203439cd65b3cee093c31478228) (read; it lists "injector transistors"); [STA413A](https://datasheet.chipsmall.com/STA413A/286447.pdf)
- NEC [2SD2162](https://www.renesas.com/en/document/dst/2sd2162-data-sheet); Diodes Inc. [ZXMS6005SGQ](https://www.diodes.com/assets/Datasheets/ZXMS6005SGQ.pdf); 2SD1415, 2SC4065 and CE1A3Q sheets in the redraw's repository
- Hellen: https://github.com/rusefi/hellen-miata-NA6 (and -NA8, -NB1, -NB2); Speeduino: https://github.com/speeduino/Hardware (`PNPs/Miata NA6`)
- Ours and the VND7NV04: [injector_clamps_and_inductance.md](injector_clamps_and_inductance.md), [VERIFICATION.md](../VERIFICATION.md)
