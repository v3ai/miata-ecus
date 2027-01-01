# Installing the ECU

How to fit the ECU to a 1989–2005 Miata and start the engine for the first time.

> **Read this first.** One car runs on this ECU so far: a 1996–97 with a rev 0.7 motherboard and a rev 0.9
> daughterboard ([video](https://www.youtube.com/shorts/U_OP8xnMZmY)). This guide was written from the design files and from the published install
> procedures of other plug-in Miata ECUs (listed under [Sources](#sources)), and it has not yet been corrected from
> that install. Steps that nobody has checked on this hardware are marked **unchecked**; expect corrections.
>
> The ECU replaces an emissions-certified engine computer. It is for off-road and competition use.

> **Have one of the November 2026 boards (daughterboard rev 0.9)?** They are prototypes and are not sold. Follow [their own guide](ordered-boards/2026-11/INSTALL.md) and [rework list](ordered-boards/2026-11/BRING-UP.md), not this page or the website:
> their wideband plug, add-on header and links are different, AEM's harness 30-3427 does not fit them, and on 1989–93 they must never be set to Sequential injection.

**Contents:** [Before you start](#before-you-start) · [What's what](#whats-what) · [What you need](#what-you-need) ·
[1. Set up on the desk](#1-set-up-on-the-desk) ·
[2. Remove the stock ECU](#2-remove-the-stock-ecu) · [3. Fit the board in the case](#3-fit-the-board-in-the-case) ·
[4. Year-specific steps](#4-year-specific-steps) · [5. MAP hose](#5-map-hose) ·
[6. Wideband sensor](#6-wideband-sensor) · [7. Air temperature](#7-air-temperature) ·
[8. First start](#8-first-start) · [9. Add-ons](#9-add-ons-on-the-add-on-header) · [If something's wrong](#if-somethings-wrong)

## Before you start

**Assembled units arrive flashed and tested** (nobody has built or tested one yet: see the note above). **If you
built your own unit,** do [BUILD.md](BUILD.md) first: soldering the module, the first flash and the bench check.

**Your year's one-page card** has the steps and settings for your car in order, with links back to this guide:
[1989–93](quickstart/1989-93.md) · [1994–95](quickstart/1994-95.md) · [1996–97](quickstart/1996-97.md) ·
[1999–2000](quickstart/1999-2000.md) · [2001–05](quickstart/2001-05.md).

- **Cars:** manual-gearbox cars, and automatics swapped to manual, are the supported ones. **Automatic cars are
  untested.** The notes below that mention automatics are for anyone who tries one anyway.
- **Tools:** a 10 mm socket for the ECU nuts, a drill (for the hose hole in the firewall plug), something to cut and
  deburr the case, a multimeter and a timing light, and a laptop with TunerStudio and a USB-C cable. Parts: the
  wideband sensor and harness, vacuum hose and a tee ([What you need](#what-you-need)).
- **Time:** about 5–9 hours for a first install, an estimate, not a timed install.
- **Openings to cut in the stock case's bottom edge:** four, left to right: the wideband plug (J2), the add-on plug (J5, if you use
  it), USB-C (J4) and the MAP hose ([section 3](#3-fit-the-board-in-the-case)).
- **The case fit is unchecked on every year.** From rev 0.21 (1996–97) and 0.22 (1999–2005) those boards have the stock case's
  outline and screw holes, measured from photographs of opened stock ECUs, not yet checked on a case
  ([how](research/stock_ecu_hole_patterns.md)). **Earlier 1996–2005 boards do not bolt in:** they have the 1990–95 outline and holes.

- **1999–2000 from rev 0.23: the opening for the car's plugs must be widened too,** about 17 mm at one end and 3 mm at the other
  ([section 3](#3-fit-the-board-in-the-case)).

## What's what

![The assembled 1989–95 ECU from above, with every connector labelled](images/annotated_1989-95.jpg)

The layout below the harness plug is the same on every year: only the harness plug, a few option links and, on the
1989–95 board, the year links and the two option jumpers along the side edges change.
The pictures show green solder mask; yours is whatever colour you ordered.

| Year | Assembled | Motherboard alone (daughterboard lands, fuses, jumpers, option links) |
|---|---|---|
| 1989–95 | [picture](images/annotated_1989-95.jpg) | [picture](images/annotated_motherboard_1989-95.jpg) |
| 1996–97 | [picture](images/annotated_1996-97.jpg) | [picture](images/annotated_motherboard_1996-97.jpg) |
| 1999–2000 | [picture](images/annotated_1999-2000.jpg) | [picture](images/annotated_motherboard_1999-2000.jpg) |
| 2001–05 | [picture](images/annotated_2001-05.jpg) | [picture](images/annotated_motherboard_2001-05.jpg) |

Which harness pin carries which signal is in each motherboard's README
([1989–95](boards/mother/1989-95/README.md), [1996–97](boards/mother/1996-97/README.md),
[1999–2000](boards/mother/1999-2000/README.md), [2001–05](boards/mother/2001-05/README.md)).

### Header pin maps

Looking down on the board with the connector edge toward you. The same on all four motherboards.

![Pin maps of the add-on header J5 and the wideband connector J2](images/header_pinouts.png)

**J5, add-on header** (JST PUD side-entry header S20B-PUDSS-1: two rows of ten at 2 mm, on the bottom edge between the
wideband plug and USB-C). Plug: JST PUDP-20V-S with SPUD-001T-P0.5 contacts, for 22–26 AWG wire whose insulation is 0.95 to
1.5 mm across; 20 AWG does not fit. 3 A a contact. Pin 1 is at the left. Pins 1 and 2 are the first column; odd pins are the row
away from the board edge. The pin names are printed above the header.

| Pin | Signal | What it is |
|---|---|---|
| 1 | IGN3 | Coil 3 signal, 5 V logic (coil-on-plug: cylinder 2) |
| 2 | IGN4 | Coil 4 signal, 5 V logic (coil-on-plug: cylinder 4) |
| 3 | BOOST | Boost valve output: switches to ground. A freewheel diode to pin 15 is on the board |
| 4 | ALT | Output to ground. In use on 1994–95 (pressure-regulator solenoid wire) and 1999–2005 (alternator) |
| 5 | RELAY | Output to ground. In use on 1999–2000 (VICS) and 2003–05 (main relay) |
| 6 | KNOCK | Knock sensor input. On 1999–2005 the stock sensor is already on it |
| 7, 8 | VR1+, VR1− | Magnetic (VR) sensor input 1 |
| 9, 10 | VR2+, VR2− | Magnetic (VR) sensor input 2 |
| 11 | AFR | Spare 0–5 V analog input |
| 12 | FLEX | Flex-fuel sensor signal. The 4.7 kΩ pull-up to 5 V is on the board |
| 13 | N2O | Nitrous arming switch: 12 V = armed. The pull-down is on the board |
| 14 | +5 V | Protected sensor supply |
| 15 | +12 V | Switched with the ECU, self-resetting 1.1 A fuse |
| 16 | GND | Ground. Use this one for anything that draws power |
| 17 | GND | Ground |
| 18 | GND | Ground. Keep this one for sensors |
| 19 | CAN H | CAN bus, 500 kbit/s: the bus the on-board wideband reports on |
| 20 | CAN L | CAN bus, with pin 19 |

**The plug and the numbers are new** (motherboards rev 0.27 / 0.22 / 0.24 / 0.23 and later). The revisions before had an upright 20-pin
Micro-Fit header with other numbers: use the guide that came with your board. Which wire carries what current:
[research/wire_and_connector_20awg_microfit.md](research/wire_and_connector_20awg_microfit.md) (written for the Micro-Fit).

**J2, wideband sensor** (JST PUD side-entry header S08B-PUDSS-1: two rows of four at 2 mm, on the bottom edge), for
**AEM's X-Series sensor harness 30-3427**, which has the Bosch LSU 4.9 plug on its other end and carries all six
wires. Pin 1 is at the left. Pins 1 and 2 are the first column; odd pins are the row away from the board edge.

| Pin | AEM's name | AEM harness wire | LSU 4.9 signal |
|---|---|---|---|
| 1 | Trim resistor | green | RT |
| 2 | Heater − | white | H− |
| 3 | COM | orange | VM, reference |
| 5 | Pump current | red | IP |
| 6 | Sense | black | UN, sense cell |
| 8 | Heater + | brown | H+, 12 V through the board's 5 A fuse |
| 4, 7 | not used | | |

The pin functions and wire colours are from AEM's instructions for the 30-0300 gauge. The same instructions name the
harness's replacement terminal, JST SPUD-001T-P0.5, which is the contact of JST's PUD connectors: that is how the
connector was identified. AEM does not say that its pin numbers are JST's, and **nobody has plugged a harness into
this board yet.** Check yours before plugging a sensor in: hold the plug with its latch up and look at the end the
wires enter.

| | left | | | right |
|---|---|---|---|---|
| Top row (latch side) | green | orange | red | empty |
| Bottom row | white | empty | black | brown |

The same colours are printed on the board beside J2. **Stop if yours differ:** a wrong order can put the heater's
12 V on the pump-current wires, which destroys parts of the wideband circuit (simulated: VERIFICATION.md, N3) and can
destroy the sensor. Then check with a meter, sensor unplugged, that each J2 pin reaches the sensor-plug pin the table
gives (Bosch plug: 1 IP, 2 VM, 3 H−, 4 H+, 5 RT, 6 UN) and no other.

**This connector is new** (motherboards rev 0.24 / 0.20 / 0.21 and later). The three revisions before had a Micro-Fit
2×4 here, in a pin order that fits no ready-made cable we know of: use the guide that came with the board.

**1989–95 motherboard: check the year links and the two jumpers.** From rev 0.19 the pins that differ between
1989–93 and 1994–95 are on 0 Ω links that JLCPCB fits for the years you ordered (two assembly versions of the one
board). Each link is named on the board with its years. Check that the fitted ones match your car:

| Link | Marked | 1989–93 | 1994–95 | What it does |
|---|---|---|---|---|
| R38, R39 | INJ3 94-95, INJ4 94-95 | empty | fitted | Injectors 3 and 4 on their own wires 2Y and 2Z. Empty: the stock 1989–93 harness, where one driver works each of the two injector wires. 1993 California cars have one wire per injector and need both. **Never fit R39 on any other 1989–93 automatic (untested):** 2Z is its gearbox computer's wire. |
| R40 | FAN2 90-93 | fitted | empty | Second fan relay on 1R (1990–91 A/C fan) |
| R41 | FAN2 94-95 | empty | fitted | Second fan relay on 2S (condenser fan) |
| R42 | 2R 94-95 | empty | fitted | The 1994–95 pressure-regulator solenoid |

The two headers along the side edges are choices you may change later. Both ship set for a stock car:

| Jumper | Setting | What it does |
|---|---|---|
| JP5 (TACH COP) | open | Fit a shunt only after a coil-on-plug conversion with the igniter removed |
| JP6 (2O) | AFM | AFM: the airflow meter's signal to a spare input (the meter stays plugged in for its air-temperature sensor). BOOST: only on a 1989–93 car whose meter comes out, where it runs the fuel pump ([how](#taking-the-airflow-meter-out-optional)) |

A board ordered for the wrong years can be changed by hand: a link is a 0805 0 Ω resistor (or a short wire) across
its two pads. The full table is in the [1989–95 README](boards/mother/1989-95/README.md). A motherboard before rev
0.19 has jumper headers JP1–JP4 instead: see its own README.

## What you need

Everything is on the [parts page](additional-parts/shopping_list.html), with quantities.

- The ECU, assembled and flashed. If you built your own, see [BUILD.md](BUILD.md).
- **Your stock ECU's case.** The board goes in it (1990–95; the 1996–2005 fit is unchecked).
- A **Bosch LSU 4.9** wideband sensor (0 258 017 025), genuine, and **AEM's X-Series sensor harness 30-3427** from it
  to J2 ([J2 pin map](#header-pin-maps)).
- Nothing for air temperature: the ECU reads the car's own sensor ([Air temperature](#7-air-temperature)). Only a car
  whose airflow meter comes out needs a GM open-element sensor (Delphi 25036751 type) and two terminals or splices.
- **Vacuum hose**, 3–4 mm inside diameter, about 3 m, and a **4 mm barbed tee**.
- A USB-C cable and a laptop with [TunerStudio](https://www.tunerstudio.com/).
- A multimeter and a timing light.
- 1990–93 manual cars: optionally, the throttle position sensor kit ([README](README.md#throttle-position-sensor-198993-manual-cars)).

## Soldering the daughterboard to the motherboard

This is in [BUILD.md](BUILD.md#1-solder-the-daughterboard-to-the-motherboard). Assembled units arrive soldered,
flashed and tested; if you built your own, do BUILD.md first.

## 1. Set up on the desk

Do this before the car, with the unit on the desk and a USB-C cable. (Your own build: the power-up check, first flash
and wideband flash are in [BUILD.md](BUILD.md).)

1. Plug in USB-C. The **PWR** light comes on.
2. Open TunerStudio, connect, and press **your year** under Popular Vehicles. 2001–02 and 2003–05 are separate
   buttons. This loads that year's settings and its [base tune](firmware/README.md#base-tune).
3. **1989–95 board:** check that the fitted year links match your car's years, JP5 is open and JP6 is on AFM
   ([table](#header-pin-maps)).
4. Optional: put a microSD card in the daughterboard's socket (lift the lid, lay the card in, close and slide it
   shut). rusEFI logs to it; a card is not needed to run.

## 2. Remove the stock ECU

Disconnect the battery's negative terminal first.

| Years | Where the ECU is (left-hand-drive cars) | Held by |
|---|---|---|
| 1990–93 | Passenger footwell, under the carpet, behind a metal cover at the front of the footwell | Four nuts and a bolt, which also hold the cover |
| 1994–97 | Behind the passenger seat, under the carpet, on the rear bulkhead | Three 10 mm nuts |
| 1999–2005 | Under the dash on the driver's side, next to the steering column | Two 10 mm nuts; the upper one is out of sight |

**1996–97:** before you unplug it, take the measurements on the [1996–97 card](quickstart/1996-97.md#measure-before-you-remove-the-stock-ecu) with the stock ECU still working.

Unplug the harness plugs and keep the ECU: its case is the new ECU's case, and its board is your way back to stock.

## 3. Fit the board in the case

**Unchecked: nobody has fitted a board to a case yet.**

1. Open the stock case and lift the stock board out. Keep its screws. **1996–2005:** the stock board's side screw also goes
   through the foot of its heat sink, which this board does not have. Fill that gap with washers at H3, or leave that screw out:
   tightened over a gap, it bends the board.
   **1999–2000 (from rev 0.23): cut the case for the harness header.** Our header is 130 mm wide, the stock one 109 mm. Widen the opening
   for the plugs at both ends, at its full height, until each end is 6 mm from the middle of the corner screw beside it. That leaves about
   1 mm beside the header. It is about 17 mm at the plug 1 end (the right end, looking into the plugs with the label side up) and about
   3 mm at the plug 3 end.
   - These figures come from photographs. Hold the board in the case and mark the cuts from the header before you cut.
   - Leave the posts of the corner screws standing: they hold the board. Inside, take away whatever stops the header from sitting flat.
   - The cut at the plug 1 end takes away the two tapped holes beside the opening. A mounting bracket is screwed to them on some
     cars: fix that bracket another way.
   - Cut with the board out, and clean and deburr the case before the board goes back: metal chips short it.
2. The things on the board's bottom edge need openings in the case edge they face. Mark them from the board
   itself. Their centres, measured from the board's left edge (board width 154 mm):

   | Opening | Centre from the left edge | Notes |
   |---|---|---|
   | Wideband plug (J2) | 39 mm | From 32.7 to 45.4 mm, up to 10 mm above the board's top face |
   | Add-on plug (J5), if you use it | 59.7 mm | From 47.4 to 71.9 mm, up to 10 mm above the board's top face |
   | USB-C (J4) | 80 mm | From 73.8 to 86.2 mm, up to 5.8 mm above the board's top face |
   | MAP hose | 114.9 mm | The sensor's barb points straight at the edge; its tip is at the board edge. A hole for the hose, about 8 mm |

   The strips left between the first three openings are only 2 mm wide: cutting one opening from 32.7 to 86.2 mm instead does no harm.
   Both JST plugs sit 1 to 3 mm inside a 2.4 mm wall; their latches, on top, are pressed with a small screwdriver. **These
   figures come from the board files and JST's drawings: nobody has tried a plug in a case yet.**

3. Deburr the cut edges and fit a grommet or edge trim where the hose and leads pass.
4. Screw the board down through its M4 holes with the stock screws: six on 1989–95, five on 1996–2005 (the four corners and the side
   hole H3, see step 1). **1989–95:** H1, left of the harness header seen from above, sits over a recessed boss: stack three M4
   washers in the gap between the case and the board, on the side of the board the parts are on (as in rusEFI's photo of its board for this case;
   not yet tried here). Look where the gap is before you tighten.
5. **1996–2005:** the outline and holes are the stock ones from photographs. Check the fit against your case before cutting
   anything. A board from before rev 0.21 (1996–97) or 0.22 (1999–2005) has the 1990–95 outline and holes and does not bolt in.

Leave a USB-C cable plugged in and run it to the glovebox or centre console, so you can tune without pulling the
carpet up again.

## 4. Year-specific steps

### 1990–93

- **Leave the airflow meter plugged in.** Its built-in air-temperature sensor is the one the ECU reads, and its pump
  contact keeps switching the fuel pump through the circuit opening relay, as with the stock ECU. The ECU ignores the
  meter's airflow signal. To take the meter out, see [Taking the airflow meter out](#taking-the-airflow-meter-out-optional).
- **Manual cars have no throttle position sensor**, only a switch. The engine runs without one, but with
  no closed-loop idle until you fit one. (A sensor also lets rusEFI use throttle-based acceleration fuel and overrun fuel cut; both are off in the base tune, so switch them on in TunerStudio if you want them): see
  [Throttle position sensor](README.md#throttle-position-sensor-198993-manual-cars).
- **Board:** the 1989–93 version (R40 fitted; R38, R39, R41, R42 empty), JP5 open, JP6 on AFM.
- **Automatics (untested):** leave R28 and R30 off, and never fit R39, except on a 1993 California car (its gearbox computer is on 1I, not 2Z).
- **Sustained high rpm:** on the stock wiring one driver and one clamp in the ECU work each pair of injectors, and
  each wire opens once per revolution. That is how rusEFI's and Speeduino's boards run these cars, and it is the
  hottest arrangement for this board: with high-inductance injectors (20 mH) held at 7200 rpm the model keeps the
  clamp inside its rating only while the air around the board is below about 25 °C, less than a warm cabin (at 5000 rpm,
  54 °C). With 8 mH injectors it is 82 °C at 7200 rpm. So measure one injector's inductance
  ([why](README.md#things-to-know-before-ordering)), and for track use do one of these, both **unchecked**:
  - set the injection **Mode** to **Sequential** in TunerStudio (never on a motherboard older than rev 0.12, the November 2026 prototypes
    included: twice the fuel). With R38 and R39 empty each wire then opens
    once per engine cycle with a full-length pulse: the same fuel, half the clamp heat. Check the idle afterwards;
  - or convert the car to one wire per injector
    ([below](#one-wire-per-injector-on-a-199093-car-optional)).
- **1993 California cars have one wire per injector:** Mazda's 1993 wiring diagram and terminal table put injector 3 on 2Y and
  injector 4 on 2Z (all other 1989–93 cars: pairs on 2U and 2V). Check any 1993 car before the first start: with the ECU unplugged, measure from cavities
  2Y and 2Z of the harness plug to the ECU-side pins of injector plugs 3 and 4. If they connect, the car is wired
  like a converted one: fit R38 and R39 as in step 6 below (the 1989–93 button's injection mode is right as it is; step 7 is
  optional). Without R38 and R39 cylinders 3 and 4 get no fuel. Not yet tried on a car.

#### One wire per injector on a 1990–93 car (optional)

**Unchecked on this board. Manual cars only.** This is what other plug-in ECUs do about these cars' paired injector
wiring, and one rusEFI owner's write-up of a 1991 car is the model for the steps (see [Sources](#sources)). The ECU
then runs like a 1994–95 car's: each clamp takes a quarter of the heat, and each cylinder has its own injection
timing.

The stock harness: each injector plug has two wires. One is the 12 V feed, common to all four. The other goes to
the ECU, and on the way the injectors are joined in pairs: injectors 1 and 3 on ECU pin 2U, injectors 2 and 4 on
pin 2V.

You need about 3 m each of two colours of 0.5–0.85 mm² (20–18 AWG) automotive wire, two new terminals for the ECU
plug, solder or crimp joints and heat-shrink.

1. Disconnect the battery and unplug the ECU.
2. With a meter, confirm the pairs from the harness plug: 2U reaches the ECU-side pin of injector plugs 1 and 3, 2V
   reaches 2 and 4. If your car differs, stop.
3. In the injector harness, cut injector 3's ECU-side wire between its plug and the crimped joint where it meets
   injector 1's wire. Do the same for injector 4, which is joined to injector 2's. Insulate the stub left at each
   joint.
4. Measure again: 2U now reaches injector 1 only, 2V injector 2 only.
5. Extend the two cut leads to the ECU, along the stock harness through the firewall, and fit them into the harness
   plug: **injector 3 to cavity 2Y, injector 4 to cavity 2Z** (rusEFI's pinout for these cars calls them 3Y and 3Z).
   Both are empty on a manual car that is not a 1993 California one. Use new terminals and check that each one locks: the 1991 owner reused old ones
   and had an injector cut out when the wire moved.
6. On the motherboard, fit **R38 and R39** (marked INJ3 94-95 and INJ4 94-95): solder a 0805 0 Ω resistor, or a
   short piece of wire, across each one's two pads. Or order the board's 1994–95 version, which has them fitted, but
   then also move the second fan link from R41 to R40 and take R42 off (it drives 2R, which is not connected on
   1989–93).
7. In TunerStudio set the injection **Mode** to **Sequential** and Burn. Injection outputs 1–4 stay as the 1989–93
   button set them.
8. Before starting: key on, engine off, open *Controller → Bench test* and pulse each injector in turn while
   listening at the rail. Output 1 must click injector 1 only, and so on to 4. Two injectors clicking on one output
   means a joint is still there. No click means a bad connection or a missing link.

Not for automatics (untested): 2Z is the A/T control unit's wire there (1993 California automatics have it on 1I). And **never select Sequential on a 1989–93
motherboard older than rev 0.12** (it pairs the drivers with fixed links), or on one up to rev 0.18 with shunts on
PAIR: every injector would then open twice per cycle with full-length pulses, which is twice the fuel.

### 1994–95 and 1996–97

- **1994–95 board:** the 1994–95 version (R38, R39, R41, R42 fitted; R40 empty), JP5 open, JP6 on AFM.
- **Leave the airflow meter plugged in:** the ECU ignores its airflow signal but reads the air-temperature sensor
  inside it. The pump needs nothing: the ECU switches it on 2T (1994–95) or 1U (1996–97).
- The ECU is behind the passenger seat, so the MAP hose and the wideband lead are long: run them from the firewall
  along the passenger sill, under the trim.

### 1999–2000 and 2001–05

- **Pick the right year button.** A 2001–02 car on the 2003–05 button gets no fuel or spark.
- The stock airflow meter can stay plugged in or come out: the ECU ignores its signal. The air-temperature sensor is
  a separate two-wire sensor in the air filter box, and the ECU reads it as it is.
- **Charging:** alternator control ships switched off. Check the wire and switch it on:
  [firmware/README.md, First start, step 7](firmware/README.md#first-start). Until then, watch battery voltage.
- **2004–05 Mazdaspeed:** not supported. Its pin 4R is a second air-temperature sensor, not the VVT valve.
- A car with an immobiliser may flash its security light: the ECU does not talk to it.

## 5. MAP hose

The ECU works out engine load from the pressure in the intake manifold, so the MAP sensor needs a hose to the
manifold. The engine will not run properly without it.

| Years | Take vacuum from | Through the firewall |
|---|---|---|
| 1990–93, 1994–95 | The small nipple on the intake manifold just behind the throttle body. On a car with cruise control that nipple already feeds the cruise actuator: cut that hose and fit the tee | The rubber plug behind the windshield-washer bottle. Drill a hole in it just big enough for the hose |
| 1996–97 | A small manifold hose, through the tee. Route the hose along the firewall, then between the intake manifold and the valve cover | The same plug behind the washer bottle |
| 1999–2005 | The nipple on top of the intake manifold | The large rubber grommet in the driver's-side corner of the firewall. Slit it carefully: it is full of wires |

- **The source must be after the throttle plate**, and must not be the brake booster or crankcase breather hose.
- **If the reading jumps around** on a 1990–93 car, tee into the fuel pressure regulator's hose at the back of the
  manifold instead: DIYAutoTune found that steadier on some cars.
- **You need the tee** whenever the port you choose already has a hose on it, which is most cars with cruise
  control and every 1996–97. With a free capped nipple you don't.
- **Hose:** silicone vacuum hose, 3–4 mm inside diameter. NXP specifies 1/8″ (3 mm) hose for the sensor's 4.9 mm
  barb; 4 mm also grips it and matches the tee.
- **Zip-tie the hose to the MAP sensor's barb.** Hold the sensor body while you push the hose all the way on, then pull a small zip
  tie snug over the barb, not hard: the barb is plastic. A hose that slips off reads as full load, and the ECU floods the engine
  with fuel. Zip-tie the manifold end and the tee too.
- Keep the hose away from the exhaust, and make sure nothing pinches it when the trim goes back.
- **Check:** key on, engine off, TunerStudio's MAP gauge reads about 100 kPa (less at altitude). Idling, it reads
  roughly 30–45 kPa. If it stays near 100 with the engine running, the hose is off or on the wrong side of the
  throttle.

## 6. Wideband sensor

1. **Fit the sensor in place of the stock front oxygen sensor**, the one nearest the engine, before the catalytic
   converter. The LSU 4.9 has the same M18 × 1.5 thread. A weld-in bung is only needed to keep the stock sensor too.
2. **Use a genuine Bosch sensor.** Copies read wrongly.
3. **The lead is AEM's X-Series sensor harness 30-3427**: sensor plug on one end, J2 on the other
   ([pin map](#header-pin-maps)). **Unchecked: nobody has plugged one into this board yet.** Before the first use,
   compare the harness's wire colours with the print beside J2, and check with a meter that each J2 pin reaches the
   sensor-plug pin the table gives. The harness is 1.8 m (72 in) long.
4. Route it through the firewall with the MAP hose, clear of the exhaust, and tie it up.
5. Leave the stock oxygen sensor's plug unconnected and tie it back.
6. **Check:** engine running and warm, TunerStudio shows a lambda reading that moves when you blip the throttle.

Never leave the sensor in a running engine's exhaust with the ECU unplugged: an unheated sensor fouls.

## 7. Air temperature

Nothing to do: the ECU reads the **car's own Mazda sensor** on its own wires, and every year button loads its curve
(Mazda's workshop tables: about 16 kΩ at −20 °C, 2.45 kΩ at 20 °C, 0.32 kΩ at 80 °C).

| Years | Where the stock sensor is | ECU cavities (signal, ground) |
|---|---|---|
| 1990–97 | Inside the airflow meter: **leave the meter plugged in** | 2P, 2D (1990–95); 3K, 3O (1996–97) |
| 1999–2005 | A separate two-wire sensor in the air filter box | 2B, 3F (1999–2000); 4N, 4O (2001–05) |

**Check it at the first start:** with the engine cold and the key on, TunerStudio's air temperature should read within a
few degrees of the coolant temperature and the outside air. A reading near −40 °C means an open circuit (an unplugged
meter or sensor); near the top of the scale means a short.

### Taking the airflow meter out (optional)

On 1990–97 the meter is a restriction in the intake, and boosted cars often remove it. Its air-temperature sensor goes
with it, so a **GM open-element sensor** (Delphi 25036751 type, 3/8-18 NPT) takes over the meter's two
air-temperature wires:

- **Find the two wires with a meter first.** Install guides disagree on which pins of the 1994–97 meter plug carry the
  sensor, and on one reading one of them is the meter's 5 V supply. With the ECU unplugged, ring each wire out to the
  ECU cavities in the table above. The sensor has no polarity. 1990–93: MSPNP and Speeduino use plug pins 1 and 6.
- **Join it:** plug an adapter lead into the meter's plug, or cut the two wires behind the plug and join them with
  sealed butt splices. The mating connectors for the adapter (the meter's own half, not a repair pigtail, which is the
  harness's half) are listed in [research/iat_adapter_connectors.md](research/iat_adapter_connectors.md): 1990–93
  Hummelink AFMNA6M (7-way), 1994–97 Ballenger CONN-100984 or its ready pigtail CONN-86059 (Yazaki 090II 5-way).
  **Not test-fitted on this project yet.**
- **Mount it** in the intake tube after the air filter, in a 3/8 NPT bung or grommet. With a turbo or supercharger,
  after the intercooler and close to the throttle body.
- **Enter its curve** in TunerStudio's air-temperature sensor settings: −20 °C 28146 Ω, 40 °C 1443 Ω, 100 °C 175.3 Ω
  (Delphi's table), and Burn. Your curve stays until you press a year button again.
- **1990–93 only: the fuel pump.** The meter's pump contact switches the pump on these cars, and the stock harness has
  no wire in the ECU's pump cavity (2T). With the meter gone, the ECU switches the pump on the meter's old signal wire:
  - Move **JP6 to BOOST**. In TunerStudio set the **Fuel pump** pin to the boost output and boost control off, and Burn.
  - In the meter's plug, link the **pump-contact cavity** (the light-green wire from the circuit opening relay;
    terminal Fc in the factory manual) to the **signal cavity** (the wire that rings out to ECU cavity 2O). With the key
    on, the ECU primes the pump for a few seconds, runs it while the engine turns, and stops it on a stall. Speeduino's
    NA6 board switches the pump the same way. **Unchecked on this board.**
  - **J5 pin 3 (BOOST) is then the fuel pump.** Don't use it for a boost valve or nitrous.
  - The other way: a wire from the **F/P** terminal of the diagnosis box to cavity **2T** of the ECU plug (the ME221
    method). Then JP6 stays on AFM and the Fuel pump pin stays on the FP output.
  - Bridging F/P to GND in the diagnosis box also runs the pump, but then it runs whenever the key is on, even with
    the engine stopped. Use it for testing only.

### Moving the sensor on 1999–2005 (optional)

If the stock air filter box comes off, its sensor goes with it. Ballenger's CONN-85972 lead plugs into the sensor's
harness plug and takes a GM sensor; then enter the GM curve above. Details and the parts to build your own lead are in
[research/iat_adapter_connectors.md](research/iat_adapter_connectors.md). **Not test-fitted on this project yet.**

## 8. First start

Plug the harness in, then reconnect the battery. Then follow
[firmware/README.md, First start](firmware/README.md#first-start), which has the full list. In short:

1. **Key on, engine off.** PWR and RUN lights on, ERR (red) off. TunerStudio connects. Coolant and air temperature read
   the weather, MAP reads about 100 kPa, battery reads within half a volt of a meter on the battery.
2. **Throttle:** calibrate closed and wide open (not on a 1990–93 manual car without a sensor).
3. **Crank.** The fuel pump primes, RPM shows about 200, and the engine starts.
4. **Base timing.** Lock the timing at 10°, check it with a timing light on cylinder 1, and correct "Trigger Angle
   Advance" until the light agrees. Unlock it again.
5. **Warm it up and watch the wideband.** Once warm, the ECU trims fuel itself, within limits. If lambda sits far
   from 1.0 at idle, stop and find out why before driving.
6. **First drives:** light throttle only. The [base tune](firmware/README.md#base-tune) was made on other cars, and
   nobody has tuned it under boost.

## 9. Add-ons on the add-on header

**Unchecked.** The add-on header J5 takes a 20-pin JST PUD plug ([pin map, plug and wire](#header-pin-maps)). It is for
signals and small loads: a fuel pump, fan or ignition coil needs a relay with its own heavier wire.

| Add-on | Wiring | In TunerStudio |
|---|---|---|
| Boost control valve (3-port) | Between pin 15 (+12 V, 1.1 A fuse) and pin 3. A common MAC valve draws about 0.45 A | Boost control, output already assigned |
| Flex-fuel sensor (GM / Continental) | Signal to pin 12, the sensor's +12 V from pin 15, ground to pin 18 | Flex sensor input: "Flex input (J2-24)". That is the daughterboard module's own pin name; on the motherboard it is **J5 pin 12** |
| Nitrous | Arming switch from +12 V to pin 13. The solenoid relay's coil on a spare output (boost on pin 3, or the second fan output) | Enable nitrous control, trigger "Nitrous arm (J2-25)", and pick that output. That is the module's own pin name; on the motherboard it is **J5 pin 13** |
| CAN dash or gauges | CAN H to pin 19, CAN L to pin 20 as a twisted pair, ground to pin 17. 500 kbit/s. The board terminates its end of the bus; the dash end needs the other 120 Ω | CAN settings for your dash |
| Knock sensor (1990–97, which have none) | Signal to pin 6, the other wire or the shield to pin 18. Use shielded wire | Knock settings |
| Coil-on-plug, one coil per cylinder | Cylinder 1 on the stock coil 1&4 signal wire, cylinder 3 on the stock coil 2&3 wire, cylinder 2 on pin 1, cylinder 4 on pin 2. Coils with built-in igniters only (5 V logic) | Ignition mode: sequential; set the dwell for your coils first |
| Coil-on-plug, wasted spark | No ECU wiring: the conversion harness uses the two stock signals | Set the dwell for your coils first |

Flex fuel and nitrous need a rev 0.10 or later daughterboard.

**1990 to early 1995 with coil-on-plug:** the tachometer was fed by the stock igniter. With the igniter gone, fit JP5
on the 1989–95 board, set the tach output in TunerStudio and join the two tach wires at the old igniter plug. With the
stock igniter fitted, leave JP5 open: the firmware has no tach output on these years.

## If something's wrong

| Symptom | Look at |
|---|---|
| No lights with the key on | Harness plugs seated; on the bench, USB alone should light PWR |
| ERR light (red) | A firmware fault: connect TunerStudio and read the message |
| Cranks, RPM shows, no start, 1990–93 | The fuel pump: is the airflow meter plugged in? With the meter out: JP6 on BOOST, the link in the meter plug and the Fuel pump pin on the boost output, or the F/P wire with the pin on FP |
| Air temperature reads about −40 °C | The airflow meter (1990–97) or the air-box sensor (1999–2005) is unplugged, or its wire is open |
| No fuel or spark at all, 2001–05 | The wrong year button (2001–02 against 2003–05) |
| RPM stays at zero while cranking | The trigger input: see [First start, step 4](firmware/README.md#first-start) |
| MAP stuck near 100 kPa | The hose: off, kinked, or taken from before the throttle |
| No lambda reading | Wideband not flashed, the harness plug not matching J2's pins, or the sensor still warming up |
| Battery voltage falling while driving, 1999–2005 | Alternator control is still off |

## Sources

Where this guide's car-specific facts come from:

- ECU locations, firewall routes and MAP sources: AMP EFI / DIYAutoTune install guides for
  [1990–93](https://ampenginemanagement.com/blogs/amp-pnp-documentation/amp-pnp-mm9093-installation),
  [1994–95](https://ampenginemanagement.com/blogs/amp-pnp-documentation/amp-pnp-mm9495-installation),
  [1996–97](https://ampenginemanagement.com/blogs/mspnp-pro-documentation/pro-mm9697-installation),
  [1999–2000](https://ampenginemanagement.com/blogs/amp-pnp-documentation/amp-pnp-mm9900-installation) and
  [2001–05](https://ampenginemanagement.com/blogs/amp-pnp-documentation/amp-pnp-mm0105-installation), and the
  [FOME Miata quick start](https://wiki.fome.tech/Vehicle-Specific/Mazda-MX5-Miata/Miata-MX5-Quick-Start/).
- 1990–93 fuel pump on the airflow meter's wire: the [Speeduino MX5 PNP wiki](https://raw.githubusercontent.com/speeduino/wiki.js/master/boards/MX5_PNP.md)
  and a [miataturbo.net thread](https://www.miataturbo.net/megasquirt-18/fuel-pump-wiring-1600-eunos-1990-a-75438/).
- 1990–93 fuel pump with a 2T wire: the [ME221 MX-5 guide](https://motorsport-electronics.co.uk/wp-content/uploads/2023/09/ME221_MX5_8995-Quick-Start-.pdf),
  the [Speeduino MX5 manual](https://speeduino.com/Speeduino_mx5.pdf) and the FOME quick start.
- One wire per injector on 1990–93 cars: a 1991 owner's write-up in the
  [rusEFI forum](https://rusefi.com/forum/viewtopic.php?p=41337) (the joints, the two new wires, the loose terminal)
  and AMP EFI's [1990–93 MSPNP Pro instructions](https://ampenginemanagement.com/blogs/mspnp-pro-documentation/pro-mm9093-installation)
  (repinning at the ECU; the 1993 California cars, also on [DIYAutoTune's 1990–93 page](https://www.diyautotune.com/?p=95448)).
  What other makers do is in
  [research/other_miata_pnp_boards.md](research/other_miata_pnp_boards.md).
- Hose size for the MAP sensor: NXP application note AN1513 (no longer on NXP's site).
- Wire and connector choice for J5: [research/wire_and_connector_20awg_microfit.md](research/wire_and_connector_20awg_microfit.md).
- Wideband harness pins and wire colours: AEM's
  [X-Series wideband gauge instructions](https://static.summitracing.com/global/images/instructions/avm-30-0300.pdf)
  (10-0300, page 3).
- Coil-on-plug: the [FOME Miata COP conversion page](https://wiki.fome.tech/Vehicle-Specific/Mazda-MX5-Miata/Miata-COP-Conversion/).
- The stock air-temperature sensor's curve: Mazda's 1990 workshop manual (airflow meter THA-E2: 13.6–18.4 kΩ at
  −20 °C, 2.21–2.69 kΩ at 20 °C, 493–667 Ω at 60 °C) and the 2005 manual (2.21–2.69 kΩ at 20 °C, 0.29–0.354 kΩ at
  80 °C). The firmware's curve runs through the middle of both.
- Where the stock air-temperature sensor is: the AMP 1994–95 guide above (inside the airflow meter) and Haltech's
  [1999–2000](https://support.haltech.com/portal/en/kb/articles/99-00-nb1-1-8l-bp-4w) and
  [2001–05](https://support.haltech.com/portal/en/kb/articles/01-05-nb2-1-8l-w-vvt-bp-z3-bp-ve) engine pages (in
  the air filter housing).
- GM sensor on the airflow meter's plug (meter removed): AMP's [1990–93 MSPNP2 guide](https://ampenginemanagement.com/blogs/mspnp2-documentation/mspnp2-mm9093-v2-installation)
  (pins 1 and 6), the [1994–95 MSPNP guide](https://www.megasquirtpnp.com/docs/mspnp_g2_mm9495.php) and a
  [miataturbo.net thread](https://www.miataturbo.net/megasquirt-18/94-95-96-97-maf-delete-discussion-14166/) on the
  1996–97 plug's wire colours. The GM resistance table: Delphi's 25036751 data sheet.
- Ready-made adapters: [MiataSource](https://miata-source.com/products/90-93-afm-to-iat-harness) (1990–93),
  [Speedy EFI](https://speedyefi.com/product/89-93-mazda-miata-vaf-maf-delete-plug/), and Ballenger's Mazda-IAT to
  GM adapter (CONN-85972) for the 1999–2005 sensor plug.

The labelled pictures and pin maps are drawn from the board files by [`scripts/annotate.py`](scripts/annotate.py).
