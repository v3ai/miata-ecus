# miata-ecus

A plug-in [rusEFI](https://rusefi.com) engine computer for the 1989–2005 Mazda Miata (NA and NB). It has two parts:

- **One universal daughterboard.** It does all the engine control: an STM32F407 running rusEFI, plus an on-board
  LSU 4.9 wideband controller (the open-source FOME/rusEFI design).
- **A motherboard for each model year.** Each one takes the stock harness connector and carries the year-specific
  wiring, the MAP sensor, the wideband sensor plug, the add-on header and USB-C. It goes in the stock ECU's case
  (1990–95; the 1996–2005 fit is unchecked) with three openings cut: the wideband plug, USB-C and the MAP hose.

> **Have one of the November 2026 boards (daughterboard rev 0.9)?** They are prototypes and are not sold. Follow [their own guide](ordered-boards/2026-11/INSTALL.md) and [rework list](ordered-boards/2026-11/BRING-UP.md), not this page or the website:
> their wideband plug, add-on header and links are different, AEM's harness 30-3427 does not fit them, and on 1989–93 they must never be set to Sequential injection.

The daughterboard is a castellated module: it lies flat on the motherboard, its 80 edge pins soldered to two rows of lands.

**Next design, not built yet:** [one board per year range](boards/drafts/one-board/README.md), with the motherboard's and the daughterboard's circuit on a single
4-layer PCB. It is the design being worked on, and the one in the [3D viewer](https://singularityboards.com/viewer/). Everything is in [`boards/`](boards/README.md).

## The next design: everything on one board

<p align="center">
<img src="images/one-board_1996-97.jpg" width="900" alt="Render of the 1996–97 combined board: harness plug at the back, the engine and wideband processors in the middle, oxygen sensor plug, add-on plug, USB-C and MAP sensor in front"><br>
<sub>1996–97. Render of the draft: none of these boards has been built or tested, and they are not for ordering.</sub>
</p>

<table>
<tr>
<td width="50%"><img src="images/one-board_1989-93.jpg" alt="Render of the 1989–93 combined board"></td>
<td width="50%"><img src="images/one-board_1994-95.jpg" alt="Render of the 1994–95 combined board"></td>
</tr>
<tr>
<td align="center"><sub>1989–93</sub></td>
<td align="center"><sub>1994–95</sub></td>
</tr>
<tr>
<td width="50%"><img src="images/one-board_1999-2000.jpg" alt="Render of the 1999–2000 combined board"></td>
<td width="50%"><img src="images/one-board_2001-05.jpg" alt="Render of the 2001–05 combined board"></td>
</tr>
<tr>
<td align="center"><sub>1999–2000</sub></td>
<td align="center"><sub>2001–05</sub></td>
</tr>
</table>

<p align="center">
<img src="images/one-board_layers.jpg" width="520" alt="The 1996–97 combined board taken apart: parts, top side, four copper layers, bottom side"><br>
<sub>The 1996–97 board taken apart: the parts, the top, the four copper layers and the bottom. Turn it yourself in the <a href="https://singularityboards.com/viewer/">3D viewer</a>.</sub>
</p>

## The two-board design: built, and running a car

<p align="center">
<img src="images/ecu.png" width="540" alt="A built ECU: the 1996–97 (NA8 OBD2) motherboard, rev 0.7, with its daughterboard"><br>
<sub>The prototype: the 1996–97 (NA8 OBD2) motherboard, rev 0.7, with its daughterboard. It is for testing, not for sale.</sub>
</p>

<p align="center">
<a href="https://www.youtube.com/shorts/U_OP8xnMZmY"><img src="images/first_start.jpg" width="270" alt="Video: a 1996–97 Miata starting and running on this ECU"></a><br>
<sub><a href="https://www.youtube.com/shorts/U_OP8xnMZmY">Video</a>: that board starting and running a 1996–97 Miata (rusEFI, tuned with <a href="https://github.com/v3ai/clibretune">clibretune</a>).</sub>
</p>

<table>
<tr>
<td width="33%"><img src="images/assembly_1989-95.jpg" alt="The daughterboard soldered onto the 1989–95 motherboard"></td>
<td width="33%"><img src="images/assembly_lifted.jpg" alt="The daughterboard lifted off the motherboard's lands"></td>
<td width="33%"><img src="images/daughterboard.jpg" alt="The daughterboard on its own"></td>
</tr>
<tr>
<td align="center"><sub>Current revision, 1989–95</sub></td>
<td align="center"><sub>Daughterboard lifted off its lands</sub></td>
<td align="center"><sub>The universal daughterboard (rev 0.16)</sub></td>
</tr>
</table>

<sub>Renders from the 3D viewer in <a href="viewer/"><code>viewer/</code></a>, with black solder mask (<code>MASK=black</code> in <code>viewer/pcb3d.py</code>). The harness headers, the add-on header and the microSD holder are modelled in <a href="viewer/connectors.py"><code>viewer/connectors.py</code></a> from TE's drawings, part photos and the footprints; the oxygen sensor plug, the MAP sensor and the heater fuse F1 are simplified stand-in models.</sub>

**Who it is for:** people who want to replace the stock engine computer of a manual-gearbox Miata with a tunable,
open-source one, and can do their own wiring and tuning. It is for off-road and competition use. Automatic cars are untested.

## Start here: pick your year

One page per model-year range, with what to add, where the stock ECU is, the steps in order, the settings and the
first-start checks:

[**1989–93**](quickstart/1989-93.md) · [**1994–95**](quickstart/1994-95.md) · [**1996–97**](quickstart/1996-97.md) ·
[**1999–2000**](quickstart/1999-2000.md) · [**2001–05**](quickstart/2001-05.md)

**Status:** one board has been built: a 1996–97 motherboard (rev 0.7) with a rev 0.9 daughterboard, from the
November 2026 order. It starts and runs its car ([video](https://www.youtube.com/shorts/U_OP8xnMZmY)). The other years' boards haven't been built. Every
board is fully routed and passes KiCad DRC, and the designs have been checked on the desk and in simulation
([VERIFICATION.md](VERIFICATION.md)), but no person has reviewed the schematics. The supported path is an assembled
unit until more boards have been built and tested.

| If you want to | Read |
|---|---|
| Build the boards yourself (solder the module, first flash, bench check) | [BUILD.md](BUILD.md) |
| Fit the ECU to a car (labelled pictures, pin maps, MAP hose, wideband, first start) | [INSTALL.md](INSTALL.md) |
| Order the boards and parts | [ORDERING.md](ORDERING.md) |
| See what changed in each revision | [CHANGES.md](CHANGES.md) |

What changed in each revision: [CHANGES.md](CHANGES.md)

## Features and limitations

One board has been built so far (1996–97, see *Status* above), and it starts and runs its car. Beyond that, "can" below
means the hardware is designed for it and the firmware is set up for it; where the firmware part has run in
[emulation](firmware/sim/), that is as far as the proof goes.

### What it can do

**On every year**
- **Plugs into the stock harness** and goes in the stock ECU's case (1990–95; the 1996–2005 fit is unchecked) with
  three openings cut.
- **Fuel from manifold pressure** (speed-density), with the MAP sensor on the board. The ECU ignores the stock
  airflow meter's signal.
- **Reads the car's own air-temperature sensor**, with nothing to wire: on 1990–97 it is inside the airflow meter, so
  the meter stays plugged in; on 1999–2005 it is the sensor in the air filter box. Taking the meter out is an option
  with a GM sensor ([INSTALL.md](INSTALL.md#taking-the-airflow-meter-out-optional)).
- **MAP sensor good for boost:** 15–700 kPa absolute, so a turbo or supercharger needs no sensor change.
- **Wideband oxygen sensor controller on the board** for a Bosch LSU 4.9. No separate gauge or controller box. The
  board's connector takes AEM's ready-made X-Series sensor harness (30-3427).
- **Closed-loop fuel from the wideband**, switched on from the first start: ±10 % at idle and cruise, +10 / −5 %
  under load.
- **A base tune for each year**, loaded by the year button in TunerStudio ([what is in it](firmware/README.md#base-tune)).
- **Four injector outputs** for high-impedance injectors. Sequential on 1994–2005; in pairs on 1989–93, as the
  stock harness is wired (two 0 Ω links on that board, R38 and R39, are for cars with one wire per injector: the 1993 California
  cars, and rewired ones).
- **Four ignition outputs** (5 V logic): two on the harness for the stock coils, two more on the AUX header for one
  coil per cylinder.
- **Closed-loop idle** (on cars with a throttle position sensor), radiator fan, second fan, A/C clutch, fuel pump,
  check-engine light and tachometer, on the stock wires.
- **One USB-C port** for tuning (TunerStudio) and firmware updates, including the wideband's firmware.
- **Logging to a microSD card** in a socket on the daughterboard (rusEFI's own logger).
- **Protected outputs.** Every driver limits its current and shuts down when it overheats. In simulation every
  harness pin was shorted to ground, 14.4 V and 24 V; what still fails is listed in
  [VERIFICATION.md](VERIFICATION.md#rev-08-driver-temperature-and-protected-outputs).

**By year**

| | 1989–93 | 1994–95 | 1996–97 | 1999–2000 | 2001–05 |
|---|---|---|---|---|---|
| Injection | pairs | sequential | sequential | sequential | sequential |
| Variable valve timing | – | – | – | – | closed loop, rusEFI's target table |
| Knock sensor | add your own | add your own | add your own | stock sensor | stock sensor |
| Alternator voltage | alternator's own | alternator's own | alternator's own | ECU, ships off | ECU, ships off |
| Main relay held by the ECU | – | – | – | – | 2003–05 |
| Stock oxygen-sensor heater | – | – | driven | driven | not driven |
| Throttle position | switch only on manual cars | sensor | sensor | sensor | sensor |

**For a turbo and other add-ons** (the 20-pin add-on header, [pin map](INSTALL.md#header-pin-maps))
- Boost-control valve output, already assigned in the firmware, with a fused 12 V for the valve.
- **Flex-fuel sensor input** (GM / Continental type).
- **Nitrous arming input** for rusEFI's nitrous control.
- **CAN bus** for a dash or gauges: the bus the on-board wideband reports on.
- Knock sensor input for the cars that have none.
- Coil 3 and coil 4 outputs.
- A spare 0–5 V analog input, two inputs for magnetic (VR) crank and cam sensors, 5 V and a fused 12 V.
- rusEFI's own functions are all in the firmware (launch control, boost by table or closed loop, knock retard,
  general-purpose PWM tables, Lua scripts). None of them is set up or tested on this board.

### What it can't do

- **It is barely tested.** One 1996–97 board has started and run a car. Nothing else has been tested on hardware:
  the other years' boards haven't been built, and most features here have only run in emulation.
- **The base tune is a starting point.** The tables came from other people's cars. Nobody has tuned them under
  boost, and the 1989–97 fuel table stops at 128 kPa.
- **No drive-by-wire throttle.** Every supported car has a cable throttle; this only matters for an engine swap.
- **High-impedance injectors only**, and the ignition outputs need coils with built-in igniters or the stock
  igniter. They can't drive a bare coil.
- **One wideband**, four cylinders.
- **The stock case has to be cut:** three openings for the wideband plug, USB-C and the MAP hose, and a fourth for
  the add-on plug if you use it. The 1996–2005 boards' outline and screw
  holes are measured from photographs of opened stock ECUs, not yet checked on a case.
- **The add-on header takes a 20-pin JST PUD plug at the case's edge** for 22–26 AWG wire, not a sealed plug, and its 12 V pin is fused at
  1.1 A.
- **Sustained high rpm in a hot cabin is the thermal limit**, most of all on 1989–93 cars: see
  [Things to know before ordering](#things-to-know-before-ordering).
- **1990–93:** the fuel pump stays as stock, switched by a contact in the airflow meter (which stays plugged in).
  Manual cars have no throttle position sensor until one is [fitted](#throttle-position-sensor-198993-manual-cars).
- **1999–2005:** alternator control ships switched off until the wire has been checked on a car.
- **Not street legal as an emissions device.** No OBD-II diagnostics or readiness monitors, no immobiliser, and it
  doesn't run the EGR valve, the 1999–2005 purge valve, the 2001–05 intake shutter valves (VTCS) or the rear oxygen
  sensor. The 1999–2000 VICS solenoid is wired but not set up.
- **Automatic cars are untested** (manual cars, and automatics swapped to manual, are the supported ones), and the transmission unit's signals are mostly left unconnected.
- **2004–05 Mazdaspeed is not supported.**

> **Status:** every board is fully routed and passes KiCad DRC (no clearance errors, no unconnected items), and each
> schematic's netlist has been checked pad-by-pad against its board. **None of the revisions listed below has been built
> or tested yet** (the one board that runs a car is the earlier 1996–97 rev 0.7 with a rev 0.9 daughterboard, see
> *Status* above), and no person has reviewed the schematics. Read each board's README, especially its *Still to verify* or *Before ordering* list.
> Verification (desk and simulation): [VERIFICATION.md](VERIFICATION.md); every point still to be verified, with its state:
> [verification/](verification/README.md). What changed in each revision, including the
> boards ordered in November 2026: [CHANGES.md](CHANGES.md).

| Board | Folder | Rev | Harness header | Case fit |
|---|---|---|---|---|
| Daughterboard (all years) | [`boards/daughter/`](boards/daughter/) | 0.17 | 2 × 40 castellated edge pins, soldered to the motherboard | 125 × 70.5 mm, 4 layers |
| 1989–95 (NA6 and NA8; assembled as a 1989–93 or a 1994–95 version) | [`boards/mother/1989-95/`](boards/mother/1989-95/) | 0.27 | TE 174917-6, 48 pins | stock NA case outline |
| 1996–97 (NA8, OBD-II) | [`boards/mother/1996-97/`](boards/mother/1996-97/) | 0.22 | TE 178780-1, 76 positions | stock 1996–2005 outline, **from photographs**: check it on a case |
| 1999–2000 (NB1) | [`boards/mother/1999-2000/`](boards/mother/1999-2000/) | 0.24 | TE 178780-1, 76 positions: **the stock case must be cut for it** | stock 1996–2005 outline, **from photographs**: check it on a case |
| 2001–05 (NB2, VVT) | [`boards/mother/2001-05/`](boards/mother/2001-05/) | 0.23 | TE 353830-5, 72 positions | stock 1996–2005 outline, **from photographs**: check it on a case |
| Merged, one per year range: motherboard and daughterboard on one PCB | [`boards/merged/<years>/`](boards/merged/) | 0.1 (1996–97: 0.4) | as that year's motherboard | as that year's motherboard, 4 layers |

Each board folder contains:
- the KiCad 7 project (schematic and board);
- a schematic PDF;
- JLCPCB gerbers, BOM and placement files in `fab/`, with the DRC report, named for the board and revision (for example
  `miata-ecu-motherboard-1989-95-rev0.27_jlcpcb_gerbers.zip`). The JLC BOM is the SMD parts (and USB-C);
  `…_self_order_bom.csv` is everything you order and solder yourself, and
  [`additional-parts/order_all_boards.csv`](additional-parts/order_all_boards.csv) adds up every motherboard, a daughterboard for each and the in-car parts
  (the same list as a page with quantities and tick boxes: [`additional-parts/shopping_list.html`](additional-parts/shopping_list.html));
- renders;
- a README with the pinout, assembly notes and open questions.

## Firmware and flashing
The rusEFI board definition is in [`firmware/`](firmware/): pin map, year presets, and a flasher for the wideband MCU.
GitHub Actions builds it on every push: the firmware, the rusEFI console bundle and the TunerStudio `.ini`. Released
builds go on the *Releases* page (a `fw-v*` tag publishes one); none has been released yet.
See [`firmware/README.md`](firmware/README.md). It compiles, and a CI build (`3f1ff59`) has started and run a 1996–97 car.
- **One USB-C port for everything.** The USB-C on the motherboard's bottom edge goes to the main MCU (STM32F407).
  - **First flash:** ST's DFU mode (hold BOOT, tap RESET).
  - **Later updates:** from the rusEFI console through the OpenBLT bootloader, with no buttons to press.
  - **Tuning:** TunerStudio over the same port. Popular Vehicles picks the model year; the tune is stored in the
    MCU's flash.
- **The wideband MCU (STM32F103) is programmed through the main MCU.** With the engine off, press "Flash on-board
  wideband" in TunerStudio, or type `wbo_uart_flash` in the rusEFI console.
  - The main MCU controls the F103's BOOT0 and reset lines and writes the wideband firmware through the F103's
    built-in ST serial bootloader. The firmware is rusEFI's wideband controller with this board's port
    (`firmware/wideband`), and the main firmware carries it.
  - A failed flash is run again: the F103's ROM bootloader cannot be erased.

## Air temperature sensor
The ECU reads the car's own Mazda sensor on its own wires: inside the airflow meter on 1990–97 (so the meter stays
plugged in) and the separate sensor in the air filter box on 1999–2005. The year buttons load its curve from Mazda's
workshop tables, and the firmware accounts for the board's 2.7 kΩ pull-up and divider (2.39 V at −20 °C, 1.41 V at
20 °C, 0.21 V at 100 °C at the processor pin). A car whose airflow meter comes out uses a GM open-element sensor on
the meter's two wires instead and enters its curve in TunerStudio: [INSTALL.md](INSTALL.md#taking-the-airflow-meter-out-optional).

## Throttle position sensor (1989–93 manual cars)
The 1989–93 manual cars have no throttle position sensor: the part on the throttle body is a switch with an idle
contact and a full-throttle contact. The automatics have a real 0–5 V sensor on 2M, as do all 1994–2005 cars. The ECU
calculates fuel from its MAP sensor, so a manual car runs without one, but rusEFI then treats the throttle sensor as
failed: no closed-loop idle. With a sensor you can also switch on throttle-based acceleration fuel and overrun fuel cut in
TunerStudio; both are off in the base tune.

The switch's plug has three wires: idle contact (1N), ground (2D) and full-throttle contact (2L). A sensor needs
three: 5 V, ground and signal. So, as on rusEFI's Hellen NA6 and MRE boards, a sensor plugs into the stock plug and the
1989–95 motherboard sets those pins with 0 Ω links: **fit R28** (5 V on 1N) and **move R29 to R30** (2L to
the throttle input). The kit, in the board's self-order BOM as "Manual cars":
- **Sensor:** a Kia sensor with the same 3-pin Mazda plug (Kia 0K01118911, or the others the
  [rusEFI wiki](https://wiki.rusefi.com/Legacy-Miata-NA-48-pin-board-for-MRE) lists).
- **Mount:** [Mazda NA6 Miata variable TPS mount](https://www.thingiverse.com/thing:3414132), printed in ASA.
- **Or instead:** [Flyin' Miata's TPS upgrade kit](https://flyinmiata.com/products/tps-upgrade) with its sensor.

Check the plug's wiring and the sensor's pins on your car before fitting R28: see the
[1989–95 README](boards/mother/1989-95/README.md). Automatics leave R28 and R30 off.

## Things to know before ordering
- **[ORDERING.md](ORDERING.md)** is the ordering guide for the current boards: what to buy where, board settings at
  JLCPCB, the placement preview, stock and order sequence.
- **Measure one injector's inductance first** ([how](research/injector_clamps_and_inductance.md#measuring-one)). The heat the injector clamps put into
  the board scales with it, and it is not published for Miata injectors
  ([others of the type: 9 to 17 mH](research/injector_clamps_and_inductance.md)): the design is sized for 20 mH, earlier revisions
  assumed 8 mH. At sustained 7200 rpm with 20 mH injectors the board model puts the processor 43 °C above the air
  around the board on 1994–2005 cars and 61 °C on stock-wired 1989–93 cars, against a 105 °C junction rating.
  That is the standard grade every other Miata plug-in ECU read uses, and it stays. Numbers:
  [VERIFICATION.md](VERIFICATION.md#board-temperature).
- **1990–93 cars at sustained high rpm.** On the stock paired wiring one driver and one clamp TVS work each pair
  of injectors, as on rusEFI's and Speeduino's boards, and each wire opens once per revolution. For this board that
  is the hottest arrangement: with 20 mH injectors held at 7200 rpm the model keeps that clamp (a 150 °C part) inside
  its rating only up to 25 °C around the board, and up to 54 °C at 5000 rpm. With 8 mH injectors it is 82 °C at
  7200 rpm. For track use, set the injection mode to sequential (no rewiring: 73 °C at 7200 rpm) or
  convert the car to one wire per injector (93 °C). Both are untried:
  [INSTALL.md](INSTALL.md#4-year-specific-steps).
- **The wideband connector has not been tried with a harness.** The motherboards carry a JST PUD header
  (S08B-PUDSS-1) for AEM's X-Series sensor harness 30-3427. AEM's instructions name the harness's terminal, which
  belongs to this connector series, and give each pin's function and wire colour; they do not say that AEM's pin
  numbers are JST's. The colours are printed beside the connector: compare a harness with the print, and meter it,
  before the first use ([INSTALL.md](INSTALL.md#header-pin-maps)). JST rates the contacts at 3 A, and the heater fuse
  holds 5 A.
- **Clamp TVS.** The daughterboard's injector clamp TVS is Littelfuse's 1.5SMC16A (2,709 at JLCPCB on 2026-11-15).
  Any SMCJ14A or SMDJ14A fits the same pads if it runs out; the
  [daughterboard README](boards/daughter/README.md#before-ordering) names two.
- **1996–2005 case geometry is measured from photographs, not from a case.** Since rev 0.21 (1996–97) and 0.22 (1999–2005)
  these motherboards have the stock boards' outline and screw holes, measured from photographs of opened stock ECUs
  ([how](research/stock_ecu_hole_patterns.md)); earlier ones have the 1990–95 outline and do not bolt in. Nobody has tried
  one in a case yet. On 1999–2000 the stock case must be cut for the 130 mm wide header
  ([INSTALL.md](INSTALL.md#3-fit-the-board-in-the-case)). The owner's own pilot of two 1996–97 sets is how that case gets
  checked ([ORDERING.md](ORDERING.md#5-order-in-this-sequence)); other 1996–2005 buyers should wait for the result.
- **2004–05 Mazdaspeed:** pin 4R is the second intake-air-temperature sensor on the turbo cars, not the VVT valve.
  Don't fit the 01–05 board to a Mazdaspeed unmodified.
- **Wideband layout is new.** The wideband *circuit* is FOME's proven design. Since daughterboard rev 0.3 its *layout*
  is this board's own, so bring it up and check it against a known sensor before relying on it.
- **MAP sensor:** an MPX5700AP (absolute, single barb), fitted flat with its marking up. The barb's position on the
  footprint was taken from a photo; check it against a real part.

## Repository layout
| Path | What |
|---|---|
| `boards/` | Every current board ([README](boards/README.md)): `daughter/`, `mother/<years>/`, `merged/<years>/`, and the 3D models they share in `3dmodels/` |
| [`TODO.md`](TODO.md) | The project's to-do list: what is open, on the hardware, the design and the tooling |
| `case/` | Cases for 3D printing, shaped like the stock ones, for the current boards and the ones ordered in November 2026: first draft, not printed yet ([case/README.md](case/README.md)) |
| `scripts/` | The design source. Every board is generated from Python: parts, netlist, placement, a grid router, schematic generation, release packaging |
| `mb/ecu_mb.pretty/` | Project footprints (harness headers named by OEM terminal, the flat MPX5700AP, USB-C, M4 case hole) |
| `research/` | Pinout research for 1996–2005 (sources compared per pin); the rev 0.10 design audit (every figure the board relies on, its source, and what could not be checked); ST's pin data files; [how the stock ECUs and the competitors drive and ground their outputs](research/how_stock_and_other_ecus_drive_outputs.md); the stock ECUs' outline and case screws, measured from photographs |
| `bom/` | Complete BOMs with prices, one CSV per year range: daughterboard, motherboard and the extra parts for the car installation ([how to read them](bom/README.md)) |
| `ordered-boards/2026-11/` | The board set ordered in November 2026 (daughterboard rev 0.9), as ordered: prototypes, not for sale |
| `review/2026-11/` | The November 2026 design review: findings, next steps for the next batch, the full report and the working notes ([start here](review/2026-11/README.md)) |
| `viewer/` | Interactive 3D viewer: the newest combined board of each year range ([`boards/drafts/one-board/`](boards/drafts/one-board/README.md)), with its printed case on or off. `viewer/build_all.sh` redraws it from the boards. `viewer/all_boards.html` shows every older board too; it is not on the website. Click a part for its details and shop links |
| `firmware/` | The rusEFI board definition, the wideband flasher, the simulation tests and the verification tools. rusEFI itself is a submodule in `firmware/ext/rusefi` |
| `website/` | A black-and-white Shopify theme for selling the boards, draft product listings and product photos ([website/README.md](website/README.md)). `website/shop/`: the shop, closed until there are boards to sell |
| `quickstart/` | One page per model-year range: what to add, the steps in order, the settings, the first-start checks |
| `BUILD.md` | Building the boards yourself: soldering the module, the through-hole parts, bench check, first flash |
| `INSTALL.md` | Fitting the ECU to a car: labelled pictures, header pin maps, the MAP hose and wideband per year, first start |
| `CHANGES.md` | What changed in each revision |
| `images/` | Renders, and the labelled pictures and pin maps (`scripts/annotate.py` redraws those from the board files) |
| `ORDERING.md` | The ordering guide for the current boards |
| `VERIFICATION.md` | Pinout, datasheet, simulation, flashing and safety review, with the hardware changes it calls for |
| `verification/` | The checklist of every point still to be verified, with its state, and how a verification run works. "Run verification on the boards" means one such run |
| `.github/workflows/firmware.yaml` | CI: checks the pin map against the board design and builds the firmware |
| `.github/workflows/boards.yaml` | CI: runs every check tool on the released boards (`scripts/verify_tools.sh`) when a board, its scripts or the tools change |

## Rebuilding
**The released board files are the source of truth.** Each board was built from scratch once, then changed in place
by change orders: scripts that edit the finished board and keep its routing, or route it again (`castellate_daughter.sh`,
`daughter_rev14.sh`, `daughter_rev15.py`, `daughter_rev16.py`, `castellate_mb.sh`, `j5_mb.sh`, `mb_rev19.sh`, `mb_links.sh`, `mb_altpu.sh`,
`mb_rev20.sh`, `mb_rev21.sh`, `mb_rev22.sh`, `mb_rev24.sh` to `mb_rev27.sh`; each names its input revision in its header, and [CHANGES.md](CHANGES.md) says which one made each revision). A
from-scratch build is a different board: its own routing, and the daughterboard comes out in the rev 0.12 layout with
1x40 pin headers, which `castellate_daughter.sh` turns into the castellated edges. To change a released board, write
a change order against it and finish with `reexport.sh` ([Making a release](#making-a-release)).

You need:
- **KiCad 7.0** with its Python `pcbnew` module and `kicad-cli`, and its symbol and footprint libraries
  (`kicad-symbols`, `kicad-footprints`; `KICAD_SYMBOLS=<folder>` names a symbol library that is not in
  `/usr/share/kicad/symbols`). The board files are kept in KiCad 7's format;
- **KiCad 9**: its `pcbnew` for most change-order steps, and both `pcbnew` and `kicad-cli` for `reexport.sh` and
  `verify_tools.sh` (KiCad 7's `kicad-cli` has no `pcb drc`). The change orders call it as `$K9`: a Python command whose
  `import pcbnew` loads KiCad 9's module with [`scripts/kicad9`](scripts/kicad9/pcbnew.py) in front of it. That small
  file adds back two KiCad 7 calls the scripts use. With KiCad 9 installed as the system's own:
  `export K9="env PYTHONPATH=$PWD/scripts/kicad9 /usr/bin/python3"`; unpacked elsewhere:
  `export K9="env PYTHONPATH=$PWD/scripts/kicad9:/path/to/kicad9/python /usr/bin/python3"`. `reexport.sh` and
  `verify_tools.sh` put `scripts/kicad9` in place themselves and run `/usr/bin/python3`. The scripts read and write the
  KiCad 7 text themselves and carry the copper back with `backport_copper.py`, so the files stay KiCad 7;
- **Python 3** with `shapely` 2, `numpy`, `scipy`, `Pillow`, `openpyxl` and `matplotlib`;
- **a C compiler** (`cc`): the finishing router builds `scripts/fastgrid.c` on first use;
- **`rsvg-convert`**, for the renders.

`scripts/placement_drift.py all` lists, per released board, every part that is not where the build scripts would
place it, turn it or put it on that side (0 on every board at the time of writing: the change orders' moves have been
carried back into `placement.py` and the year modules). Its last line gives the count of every board.

`scripts/verify_tools.sh <folder>` runs every check on the released boards, one after another, without changing a file
and without stopping at the first failure. It is the tool stage of a [verification run](verification/README.md); it
needs KiCad 9 as described above, with `kicad-cli` and `pcbnew` both KiCad 9's.

```sh
# from scratch (not the released boards, see above)
LAYERS=6 scripts/daughter_make.sh work/daughter        # rev 0.12 layout; then castellate_daughter.sh, daughter_rev14.sh
scripts/mb_make.sh mb_nb1 9900 0.9                       # <year module> <short name> <rev>: writes mb/release_9900
```

Routing takes 10–40 minutes per motherboard and about an hour for the daughterboard.

`mk_hdr_fp.py` reads the harness-header geometry from the rusEFI hellen-one boards and KiCad library. Point it at them
with `MIATA_REF` and `RUSEFI_LIBS`. The generated footprints are already in `mb/ecu_mb.pretty/`.

The firmware build is described in [`firmware/README.md`](firmware/README.md).

The viewer also holds an electrical simulator of the whole 1996–97 car, stock ECU or ours (`viewer/electrical.html`; the circuit itself is
`viewer/electrical.js`, checked by `node scripts/test_electrical.mjs`). Its "Our board" view shows the currents on our 1996–97 board in 3D
(`viewer/board_*.js`, checked by `node scripts/test_board_flow.mjs`). After a change to that board, rebuild its copper network with
`python3 scripts/board_flow_net.py <board.kicad_pcb> n9697_`.

The viewer is a static page. To open it, run `cd viewer && python3 -m http.server`, then browse to `http://localhost:8000`.
`viewer/pcb3d.py` rebuilds its assets from a board; it also needs `trimesh`, `cascadio`, `Pillow` and `gltfpack`.

The labelled pictures and pin maps in [INSTALL.md](INSTALL.md) come from the viewer and the board files:
`scripts/annotate.py --three <unpacked three@0.160.0 package>` redraws them (needs Playwright with Chromium, and `Pillow`).
`scripts/render_one_board.py` draws this page's pictures of the combined boards (`images/one-board_*.jpg`) from the viewer as it is.
`scripts/render_site.py` draws the website's pictures of them, and `scripts/render_photos.py` renders the two-board pictures the same way,
from a black-mask build of the viewer's assets.

### Making a release
After a change to a finished board (or only its revision), regenerate everything derived from it:
1. Set the revision: `REV` in `scripts/design.py` (daughterboard) and `DAUGHTER_REV` in `scripts/annotate.py`; the
   revision text on a motherboard's silkscreen, and a `CHANGES` entry in its year module (`scripts/mb_*.py`).
2. `scripts/reexport.sh daughter`, and for each motherboard
   `scripts/reexport.sh <year module> <short> <rev> <board folder>`, e.g.
   `scripts/reexport.sh mb_na96 9697 0.12 boards/mother/1996-97`. It runs the board's checks first and stops at the first
   that fails, showing what it said (courtyard overlaps and starved thermals are counted but allowed), then rewrites
   the fab files, BOMs, schematics, PDF, DRC report, parts workbook and README. Delete the previous revision's fab files.
3. The 3D viewer: `viewer/pcb3d.py <board> "<prefix>" <key>` per board, e.g.
   `viewer/pcb3d.py boards/mother/1996-97/miata_mb_9697.kicad_pcb mb9697_ mb:mb_na96` (the daughterboard takes an
   empty prefix and the key `daughter`). Update the revisions in `viewer/all_boards.html`. After a change to the printed cases:
   `case/viewer_export.py`, and a new `CASE_V` there.
4. The pictures: `scripts/annotate.py --three <dir>`, then
   `scripts/render_photos.py --three <dir> --assets <scratch folder> --build`.
5. The order list: `scripts/order_all.py additional-parts/order_all_boards.csv`, and the revisions in
   `additional-parts/shopping_list.html`.
6. Check: `firmware/tools/check_pins.py`, `firmware/tools/check_mcu_pins.py`, `scripts/check_lcsc.py` and
   `firmware/tools/board_checks.py --brief`. Each must exit 0. The last one counts the faults the owner has accepted as
   KNOWN; a new one is a FAIL and exits 1.

The per-year BOMs with prices in `bom/` are generated from a price snapshot outside this repository; regenerate them after
a release so their lines follow the boards. They are still those of daughterboard rev 0.14 ([bom/README.md](bom/README.md)).

## Credits and licences
- This project (the board designs, scripts and viewer) is released under the [MIT licence](LICENSE).
- One firmware file is GPL-3.0: `firmware/board/miata_nb_tune.cpp` holds the 1999–2005 base tune tables, copied from
  rusEFI. The firmware you build includes rusEFI, so the built firmware is GPL-3.0 as a whole
  ([firmware/README.md](firmware/README.md#licences)).
- The wideband controller circuit is the FOME / rusEFI open-source wideband module
  ([mck1117/wideband](https://github.com/mck1117/wideband), `board_module` rev C, MIT licence). Its source files and
  licence are in `scripts/wideband_ref/`.
- The circuit topologies follow rusEFI's hellen-one modules, and the harness pinouts were cross-checked against the
  rusEFI hellen Miata boards and the Mazda workshop manuals (see `research/`).
