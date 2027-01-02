# Verification report

**Date:** 2026-10-30; full-firmware emulation, expanded circuit and board checks 2026-11-02; rev 0.7 and 0.8 fixes 2026-11-03; rev 0.9 layout 2026-11-03; rev 0.10 2026-11-13; wideband connector, emulation re-run and pictures 2026-11-14; plug photograph and other
boards 2026-11-15; clamp TVS stock, the open choices decided, and one driver per 1989-93 injector wire, 2026-11-15; the castellated
module and its motherboards, 2026-11-20. Later work is in dated sections of its own, up to 2026-12-24.
**Boards:** the current ones are daughterboard rev 0.16 and motherboards rev 0.27 (1989-95), 0.22 (1996-97), 0.24 (1999-2000) and 0.23
(2001-05). This file grew with the design. Each section holds for the revision it names, not for later ones by itself; the Summary, the
method table and the pinout and firmware findings below go up to daughterboard rev 0.10 and motherboards rev 0.13 (1989-95) / 0.9
(1996-2005). What is still to be verified on the current boards is in the [checklist](verification/README.md). The boards ordered in November 2026 are the earlier set (daughterboard rev 0.9), kept in `ordered-boards/2026-11/`; what this review means for them is under [Rev 0.10](#the-ordered-rev-09-boards).
They carry the fixes this review called for (see [Rev 0.5 changes](#rev-05-changes-and-re-verification),
[Rev 0.6](#rev-06-stm32f103-wideband-controller), [Rev 0.7](#rev-07-fixes-for-the-2026-11-02-findings),
[Rev 0.8](#rev-08-driver-temperature-and-protected-outputs) and
[Rev 0.10](#rev-010-six-layers-injector-clamps-card-socket-two-more-inputs-2026-11-13)).
The review itself was first run on daughterboard rev 0.4 and the previous motherboards.
**Firmware:** `firmware/` on rusEFI `1374bd07`.

None of the current boards has been built (one pair of an earlier set, a 1996-97 motherboard rev 0.7 with a rev 0.9 daughterboard, runs a
car), so this is a desk and simulation review. It covers:
- every pin and connection, checked against independent references;
- every chip checked against its datasheet;
- all five motherboard + daughterboard combinations, simulated with real engine signals running the board's own
  configuration code inside rusEFI's engine simulator (see [Limits of the simulation](#limits-of-the-simulation));
- flashing of both MCUs;
- a safety review.

> **Checklist and verification runs.** [verification/](verification/README.md) holds the checklist of every point still to be
> verified on the current boards, with the state of each, and describes a verification run.
> **"Run verification on the boards" means one such run**, done exactly as that page says. Each run adds a dated record
> to this file; the newest is
> [the verification run of 2026-12-21](#verification-run-of-2026-12-21).

## Summary
- **Wiring and pinouts: correct, with two cavities to check on a car.**
  - Every harness cavity on all five motherboards carries the function our references give it. Where the references
    disagree with each other (the 1989-95 tach cavity, see [Pinouts](#pinouts-findings)), check on a car.
  - The daughterboard stacks onto every motherboard pin-for-pin.
  - Every MCU peripheral sits on a pin that has that function.
  - The wideband MCU is wired exactly as the stock firmware expects.
- **Firmware: works in simulation for all five years**, with four fixes made during this review (see
  [Firmware](#firmware)). The most important: as first written, the engine would not have run at all on 1996-2002 cars
  (fuel and spark cut because an ignition-sense input that isn't wired read "key off"). Spark and fuel land at the right
  crank angles on the right harness pins, from cranking to the rev limiter.
- **Flashing: works in simulation.**
  - **Wideband MCU:** our flasher writes, verifies and boots the wideband firmware through a bootloader model that an
    independent tool (stm32flash) also drives successfully, and it handles every fault tried.
  - **Main MCU:** the image passes OpenBLT's checks.
- **Hardware: the four changes needed before building and the safety additions are made and re-checked.**
  - Daughterboard rev 0.5: 5 V drive for the low-side drivers, gated off until the firmware is running. Also: BOOT1
    pull-down, no relay back-feed, a fused and TVS-clamped logic supply, and clamped crank/cam inputs.
  - Motherboards: freewheel diodes on the valves, a fused AUX +12 V pin, and pull-up options for the switch inputs. The
    1989-93 board now uses two drivers per injector wire, with a clamp on each wire.
  - All boards were regenerated, routed and checked again; the simulations below cover every fix. The remaining open
    items are in [Open items](#open-items).
- **Full firmware, emulated (2026-11-02).** The real OpenBLT + rusEFI images run unmodified on an emulated STM32F407
  through every model year (boot, cranking on recorded captures, 6500 rpm, stall, key off): 0 failures, after fixing
  two firmware bugs that stopped rusEFI at boot (CAN on the wrong bus, two lambda inputs at once). The ECU flashes a
  blank emulated F103 through its ROM bootloader; the wideband then heats a modelled LSU 4.9 and rusEFI reads the
  lambda steps 1.00 / 0.85 / 1.20 over CAN. See
  [Full-firmware emulation](#full-firmware-emulation-expanded-circuit-and-board-checks-2026-11-02).
- **New hardware findings (2026-11-02), mostly fixed in rev 0.7:** the expanded circuit and fault checks found 13
  items (N1-N13), three of them high: the F103's supply order at power-up (VDDA ahead of VDD), unclamped analog inputs,
  and unprotected LSU signal wires (inherited from FOME). Rev 0.7 fixes N1, N2, N4, N5, N7 and N9 and most of N3 and
  N6. Still open: the LSU pump and virtual-ground wires shorted to battery (N3), a 24 V jump start while a crank, cam
  or temperature-sensor wire is shorted (N6), and the injector drivers' temperature at sustained high duty, which on
  the sequential years is worse than first reported (N8). See
  [Rev 0.7](#rev-07-fixes-for-the-2026-11-02-findings).
- **Rev 0.8 (2026-11-03): the rest of the hardware findings.** Larger daughterboard (125 × 76 mm) with DPAK injector
  drivers on drain copper and thermal vias (estimated 110 °C at 90 % duty and 85 °C ambient, was thermal shutdown),
  protected relay, lamp, tach and ignition outputs, a separate protected sensor 5 V for the harness, LSU drive clamps,
  a +3V3 shunt clamp and fault-tolerant CAN. Board fault checks: 4 FAILs left (from 215), all the LSU drive resistors
  taking a battery short so the ICs don't. See [Rev 0.8](#rev-08-driver-temperature-and-protected-outputs).
- **Review.** A second, independent pass checked this report against the sources. Its corrections are folded in below;
  it found the ignition-sense bug.
- **Rev 0.10 (2026-11-13): the design's sources read again, six layers, a clamp per injector.** The re-reading
  found that the low-side drivers need a series resistor at their input that no revision had (it applies to the
  ordered rev 0.9 boards), and that the injector inductance every temperature rested on was a guess. A model of the
  whole board's copper shows it running 23-43 °C above the air around it at sustained high rpm, which the per-part
  estimates had missed; the tightest margin is the processor's on 1989-93 cars with high-inductance injectors. See
  [Rev 0.10](#rev-010-six-layers-injector-clamps-card-socket-two-more-inputs-2026-11-13).
- **Clamp TVS and the open choices (2026-11-15).** The 185 °C clamp TVS first named is not in JLCPCB's stock, and no
  part of its package rated above 150 °C is; the fitted part is now a stocked 150 °C one with the same voltages. It
  covers every car converted to or built with one wire per injector to about 100 °C around the board. The processor
  stays the standard grade and the wideband lead stays AEM's. See
  [Clamp TVS: what JLCPCB stocks](#clamp-tvs-what-jlcpcb-stocks-2026-11-15).
- **1989-93: one driver per injector wire (2026-11-15).** A stock-wired 1989-93 car is now run as rusEFI's and
  Speeduino's boards run it: one driver for the two injectors on each wire (no shunts on JP1 and JP2), batch firing.
  No board changes. It is the hottest arrangement for this board: with 20 mH injectors the clamp TVS is inside its
  rating at a sustained 7200 rpm only below 34-47 °C around the board (61-72 °C at 5000 rpm; 88-97 °C with 8 mH
  injectors). Those are the socketed module's figures; soldered to its motherboard (rev 0.13 on) they are 31, 59 and 85 °C
  ([Board temperature](#board-temperature)). Sequential mode on the same wiring, or one wire per injector, lowers it. See
  [1989-93: one driver per injector wire](#1989-93-one-driver-per-injector-wire-2026-11-15).
- **External review (2026-11-12).** Found two faults the simulations couldn't see, both now fixed in firmware: 1989-95
  pin 1C is the starter signal, not ignition-on (the engine would have died when the key left START), and the fuel pump
  pin PC14 was held by the 32 kHz oscillator. Also corrected the NB alternator question (M5) and the socket plating. See
  [External review](#external-review-2026-11-12).

## How it was checked
| Check | Method | Result |
|---|---|---|
| Harness pinouts | Each motherboard's harness map compared cavity by cavity with rusEFI's Hellen NA6/NA96/NB1/NB2 boards (connector yaml and PCB nets), the rusEFI wiki 1990 and 1994 pinout tables, and `research/pinouts_9605.md` (2005 FSM) | All match |
| Header geometry | Our harness footprints compared pad-by-pad, by **position**, with the Hellen boards' footprints and nets (not just by name), so a mirrored or mislettered header would show up | All match |
| Daughter ↔ motherboard | All 80 J1/J2 pads of the daughterboard (headers on the bottom) against JD1/JD2 on each finished motherboard PCB: same position (pure translation, no mirroring) and same net | 5 × 80 OK |
| MCU pins | Power, VCAP, VDDA, BOOT0, crystal; alternate functions (USART3 PD8/PD9, CAN2 PB12/13, USB PA11/12, USART6 PC6/7, ADC channels, ADC3 on PA3) | OK (PB2 and PC13/14 fixed in rev 0.5) |
| Wideband MCU | Rev 0.6: STM32F103C8 pins (`scripts/wideband.py` U2_PADS) against our port of rusEFI's wideband firmware (`firmware/wideband/miata_f1`: ADC channels, heater/pump PWM timers and remap, LEDs, the three ESR drives, CAN, UART, ID straps, crystal, BOOT1) | Matches; floating ID straps give CAN index 0, as rusEFI expects |
| Datasheets | Every active part and sensor: supply, logic levels, current, thermal, pin functions (full notes: datasheet review, summarised below) | See findings |
| Engine simulation | `firmware/board/tests/test_miata_ecu.cpp`: the board's real configuration code inside rusEFI's unit-test engine, all five years (2001-02 and 2003-05 separately). Real NA CAS and NB2 crank+cam logic-analyser captures, plus running from cranking to 6500 rpm with realistic acceleration, then the rev limiter. Every output edge recorded and checked against crank angle | 18/18 tests pass (rev 0.5 pins). With the later test of the 2001-02 button there are 19; all 19 passed in CI on 2026-12-12 (Firmware run 49003016947, 718b06d). The sections below that say 18 are of earlier runs |
| End to end | `firmware/tools/sim_report.py`: for each year, the tune the firmware builds → STM32 pin → driver → J1/J2 → motherboard → harness cavity, compared with the cavity the references say carries that function. The expected cavities are a hand-written table of the functions the firmware drives or reads (not purge, pressure regulator, VICS or power pins). It follows the motherboards' fitted 0R links | 119/119 OK (6 configurations) |
| Circuits | `firmware/tools/circuit_sim.py` (ngspice), as built: hall inputs at 7200 rpm and shorted to battery, 12 V switch inputs with and without the pull-up option, CLT/IAT network −20…120 °C through the firmware's conversion, injector / idle / VVT turn-off, 1989-93 paired injectors with the TVS, relay-driver key-off back-feed, kick-back and a load dump on the relay feeds (each TVS at the bad end of its tolerance), logic supply under load dump, ISO pulse 2a, jump start and a sustained overvoltage, knock amplifier | 20 OK, 3 CHECK (switch inputs at 9 V cranking, knock clipping), 6 REF (rev 0.4 or no-fix references), 0 FAIL. Details in [Rev 0.5 changes](#rev-05-changes-and-re-verification) |
| Board layout | Every board regenerated from the design scripts, autorouted, schematic netlist compared pad by pad with the design, KiCad DRC | See [Rev 0.5 changes](#rev-05-changes-and-re-verification) |
| Wideband flashing | `firmware/tools/flash_sim/`: our `wideband_uart_flash.cpp`, unmodified, compiled for a PC against a model of the F103 ROM bootloader (AN3155, ID 0x410). The model was first validated with **stm32flash** (identified it as an STM32F10xxx medium-density part, wrote and verified the image with both erase variants) | 9/9 scenarios pass |
| Full firmware, emulated | `firmware/sim/run_ecu.py`: OpenBLT + rusEFI unmodified on an emulated STM32F407 (Renode), every model year, from boot through cranking on real captures to 6500 rpm, stall and key off. `run_system.py`: the ECU programs a blank emulated STM32F103 through its ROM bootloader, then both run together over CAN with an LSU 4.9 sensor model | 372 OK, 8 CHECK (default tune at 6500 rpm), 0 FAIL; two firmware bugs found and fixed. Two-chip run: see [Full-firmware emulation](#full-firmware-emulation-expanded-circuit-and-board-checks-2026-11-02) |
| Circuits, expanded | `firmware/tools/circuit_sim_full.py` (ngspice): every input and output stage, power-up order, ISO 16750-2 cranking, brown-out, key-off, shorts, the wideband front end and heater | Rev 0.6: 53 OK, 29 CHECK, 2 REF, 8 FAIL (findings N1-N13). Rev 0.7: 64 OK, 28 CHECK, 1 REF, 0 FAIL |
| Copper and faults | `firmware/tools/board_copper.py` / `board_checks.py`: netlist rebuilt from each routed board's copper and compared with the design; every harness cavity on every board shorted to ground, 14.4 V and 24 V | Copper = design on all six boards (0 opens, 0 shorts), rev 0.6 and rev 0.7. Faults: rev 0.6 1463 OK / 59 CHECK / 284 FAIL (feeding N2, N3, N6, N10); rev 0.7 1481 / 109 / 215 |
| Main-MCU image | `firmware/tools/check_image.py` on a fresh build: vector tables, OpenBLT's CRC-32 + size header (same algorithm as rusEFI's `FlashVerifyChecksum`), merged DFU layout, fit below the settings sectors | Pass; 77 KB spare |

## Pinouts: findings
Everything matched except these:
1. **1989-95 plug naming.** The NA ECU has plug 1 (22 pins) and a 26-pin plug.
   - The rusEFI 1990 page calls the 26-pin plug **3** (3A-3Z); the 1994 page calls it **2**.
   - Our boards say 2A-2Z.
   - The letters and functions are right, so this only matters when probing a harness with the 1990 page in hand.
2. **1994-95 is wired sequential:** four injector wires, 2U/2V/2Y/2Z. The motherboard docs said "batch"; corrected,
   and the firmware now runs 1994-95 sequential.
3. **1989-93 automatics: 3Z (our 2Z) is the A/T control unit.** On the rev 0.6 1989-93 motherboard, 2Y and 2Z
   are reached only through not-fitted links (R25/R26), so nothing drives them on a stock harness.
4. **1989-93 pin 1N.** We put the sensor 5 V on 1N (per the Hellen NA6 map).
   - The 1990 table shows 1N empty, and on 1994 cars 1N goes to the A/T unit; the 1994-95 board already leaves it open.
   - The 5 V supply is short-protected, so this is low risk. Check 1N on an automatic 1990-93 car before fitting.
5. **1994-95 air flow meter** is a vane AFM (the "MAF" label came from the rusEFI page's wording). Comment fixed; no
   wiring change.
6. **1989-95 tach cavity (our 2I; 3I on the 1990 page): input or output?** Both rusEFI wiki tables call it an input
   ("Tach Input", "tacho signal | Input"); the Hellen NA6 board drives it as an output, and so do we (2 pulses per
   revolution). If on your car this wire carries the igniter's tach signal, our ULN output would fight it. **Check 2I
   against the car's wiring diagram before driving.** If the igniter feeds it, set the tachometer output to none in
   TunerStudio.
7. **1989-93 1L and 1M:** the 1990 table lists these as unused; we put the fan relay and VSS there (per Hellen NA6). On
   a car without those wires nothing is connected, so this is harmless.

## Firmware
**What the simulation shows, every year:**
- RPM is within 2 % and full 720° phase sync is reached at 250, 900, 3000 and 6500 rpm.
- IGN1 (coil 1&4) and IGN2 (coil 2&3) fire twice per cycle, 180° apart, within 1.5° of TDC minus the commanded
  advance. IGN3/IGN4 stay idle.
- **1989-93:** INJ1/INJ2 open twice per cycle, 180° apart. INJ4 switches with INJ1 and INJ3 with INJ2, edge for
  edge (0 µs apart in the simulator), so each pair of drivers on one harness wire works as one. (Since 2026-11-15
  only INJ1 and INJ2 reach the harness on these cars; the pairing matters for shunts on PAIR and the older boards.)
- **Other years:** each injector opens once per cycle in 1-3-4-2 order, with pulse width equal to the computed
  duration.
- Fuel pump primes at key-on and stays on while running. Tach gives 2 pulses per revolution. The CEL lights at key-on.
- O2 heater on while running (1996-97, NB1). Alternator field PWM running (NB). Main relay held (2003-05).
- Ignition sense is configured exactly where an ignition-on wire exists: 4S on 2003-05; nowhere else. (Until
  2026-11-12 it was also set on 1C for 1989-95, which is the starter signal: see
  [External review](#external-review-2026-11-12).)
- Fuel is fully cut at 7600 rpm against the 7200 rpm limit (every year).
- On the real captures, NB1/NB2 read 875 rpm and 4.26° VVT, the same values rusEFI's own NB2 preset gets.

**Fixed during this review:**
- **No fuel or spark on 1996-97, 1999-2000 and 2001-02 (critical).**
  - The board configured rusEFI's ignition-sense input (PA2, VIGN_IN) on every year. An ignition-on wire exists only
    on 2003-05 (4S); 1989-95 have the starter signal on 1C (corrected 2026-11-12, see
    [External review](#external-review-2026-11-12)). Elsewhere the input sits at 0 V, rusEFI decides the key is off, and it cuts fuel and spark
    (no CEL bulb check or fuel-pump prime either).
  - The first simulation didn't catch it, because rusEFI's unit-test build compiles that cut out (see
    [Limits](#limits-of-the-simulation)). The independent review found it in the code.
  - Now ignition sense is set only by the 2003-05 preset. Other years use battery voltage, which is rusEFI's default.
  - 2001-02 and 2003-05 share a motherboard but not the wiring (2003-05 has an ECU-switched main relay and 4S; 2001-02
    has neither), so TunerStudio's Popular Vehicles now has separate **2001-02** and **2003-05** buttons. The tests
    check each year's setting directly.
- **1994-95 batch → sequential** (pinout finding 2).
- **1989-93 injector outputs:** first INJ3/INJ4 were unassigned (pinout finding 3). Now all four run in batch mode on
  the rev 0.6 motherboard's paired wiring.
- **Check engine light stuck on after every NB start.**
  - rusEFI only expires old warnings while TunerStudio, Lua or SD logging polls. NB cars always log "not firing until
    cam sync" during cranking, so with no laptop connected the CEL kept blinking after every start.
  - The simulation showed it still on after 16 s of idle; the board now expires warnings itself, and the CEL goes out.

**Behaviour to know about (rusEFI's own, not this board's):**
- **Hard acceleration.** At 1526 rpm/s and faster, rusEFI logs a trigger timing warning (the next tooth lands more
  than 10° from its prediction); at 763 rpm/s and slower it doesn't, on both NA and NB. The threshold is somewhere
  between. The engine keeps running; the warning lights the CEL until it expires.
- **Signal polarity.** An inverted NB crank/cam signal does not sync. Our hall inputs are non-inverting, so polarity
  should match the captures; if a car won't sync, try the invert settings.
- **Merge tool fills gaps with leftover data.** The tool that merges OpenBLT and the app into one DFU image fills
  address gaps with leftover buffer data instead of 0xFF. It only hits a few bytes of unused padding (8 in the CI
  build, just below 0x08008200), and each image's CRC covers its own fill, so it is harmless here; worth reporting upstream. (It also
  means the standalone and merged app images differ in those bytes, so CI compares them only where the firmware
  defines data.)

### Limits of the simulation
The engine tests run the board's own configuration code (`miata_board.cpp`) inside rusEFI's unit-test engine, not the
complete firmware as it runs on the STM32. That build differs from the real one in ways that matter:
- it compiles out the cut of fuel and spark when the ignition reads off (which is how the ignition-sense bug got
  through; the tests now check that setting directly);
- it doesn't start the analog sensors, so ADC readings and their conversions are checked separately
  (`circuit_sim.py`) rather than end to end;
- it defines the Hellen hardware flag, and doesn't run ChibiOS, the drivers or the boot sequence.

So the simulation shows the tune is right and the engine logic drives the right pins at the right angles. It does not
replace a bench test of the real board. The full-firmware emulation added on 2026-11-02 (see
[Full-firmware emulation](#full-firmware-emulation-expanded-circuit-and-board-checks-2026-11-02)) covers the parts this
build leaves out: boot, ChibiOS, the drivers, the ADC, CAN and the ignition-sense cut. It found two more firmware bugs.

## Wideband flashing (simulated)
- **Blank chip (both erase variants) and re-flash over old firmware:** all 31,744 bytes written and read back. The
  flasher leaves BOOT0 low and the chip boots its new firmware.
- **Faults:** no answer, read-protected, read-back mismatch, wrong chip ID and write refused each give a specific
  error and leave BOOT0 low.
- **Engine turning:** the flash is refused.
- **UART:** 115200 baud, 8 data bits + even parity, as AN3155 requires.
- **Duration:** about 59 kB cross the wire for the 26 KB F103 image (simulation: 31 kB out, 28 kB back), so expect roughly 6-8 s on the real 115200-baud link.
- **Failed flash:** a flash that fails after the erase leaves the F103 blank. It then stays in its bootloader, so
  re-run the flash (J102's SWD pads are under solder mask from daughterboard rev 0.16).

## Rev 0.5 changes and re-verification
Each change below was made in the design scripts. The boards were regenerated and re-routed, and each fix was
re-checked as listed. Refs are the new board's.

| # | Problem (rev 0.4) | Change | Re-check |
|---|---|---|---|
| H1 | AUIPS2041 inputs driven at 3.3 V (specified 4.0-5.5 V) | **Daughterboard:** SN74LVC4245A level shifter U11 (the part Hellen uses; LCSC C7859) drives Q1-Q8 at 5 V. Its output enable is pulled up (R71), so the eight drivers stay off through reset, boot, the bootloader and DFU. The firmware enables them on PA8 about 200 ms after start, once every output is configured, disables them while rusEFI re-applies its pins after a configuration change (re-enabled as soon as that's done, since 2026-11-12), and never enables them during a fatal error. PA8 is driven open drain with inverted logic, so setting the pin up leaves the drivers off, and its writes are forced so they hold in hardware QC mode. R19-R26 hold the driver inputs low while the shifter is disabled. There was no room for MCU-side pull-downs, and rusEFI parks a released pin as input-with-pull-**up** (which would switch its driver on). So the board firmware parks every unused control pin with the MCU's pull-down: at start-up before enabling, after every configuration change, and on every slow tick | Driver input now about 5 V (circuit sim). Pin check passes with the enable pin; the production firmware compiles and links |
| H2 | No freewheel diodes on the idle and VVT valves: 3.4 W into the driver's clamp | **Motherboards:** SS34 D1 from the idle valve output to that valve's own +12 V feed: VBAT_IN, or IAC_12V through F2 on NB. D2 on the VVT output where it drives a coil: the purge solenoid on 1989-95, the VVT valve (OCV_12V through F3) on NB2. None on the alternator output (its field supply is unknown) or the O2 heater (resistive) | Idle valve at 200 Hz: **0 W** in the driver clamp (was 3.41 W); VVT valve at 300 Hz: 0 W |
| H3 | PB2 (BOOT1) floating: DFU entry unreliable | **Daughterboard:** R72 10 kΩ PB2 → GND | Netlist |
| H4 | 2003-05 key-off back-feed through the ULN2003 clamp diodes | **Daughterboard:** ULN2003 COM now goes to an SMAJ33A TVS (D11, 400 W, breakdown 36.7-40.6 V) instead of +12V. (A first draft used a 33 V zener; review found that a 35 V load dump on the battery-fed relay feeds would push current through it, and a failed-short zener would switch every relay on) | Key off: **0 mA** into the ECU (was 81 mA). Relay kick-back peaks at 42.6 V with the TVS at maximum breakdown (ULN limit 50 V). 35 V load dump on the relay feeds, TVS at minimum breakdown: **0 mA** into it |
| M1 | 1989-93: one driver carried two injectors (about 2 A, plus about 1 W of clamp energy at 7000 rpm) | **1989-93 motherboard:** two drivers per harness wire (R23: INJ1 + INJ4 on 2U; R24: INJ2 + INJ3 on 2V), plus an SMCJ40A clamp per wire (D3/D4, about 48 V, below the drivers' 63 V). **Firmware:** all four outputs in batch mode. rusEFI fires cylinder 1's output with cylinder 4's and 3's with 2's, so each pair switches together. 2Y/2Z (2Z = the A/T unit) only through not-fitted links R25/R26, for a sequential conversion | **0.99 A per driver** (was 1.96 A); **0 mW** in the drivers' clamps, 1.0 W in the SMC TVS at 7000 rpm, even with a 2 µs turn-off skew. Engine sim: the paired outputs switch edge for edge at 900-6500 rpm. **2026-11-15:** with a rev 0.10 daughterboard a 1989-93 car is back to one driver per wire, by the owner's decision ([what it means](#1989-93-one-driver-per-injector-wire-2026-11-15)) |
| M2 | Ignition-wake path unclamped; TVS clamp above the buck's 44 V maximum; C16 a 16 V part | **Daughterboard:** D7 and D8 now feed a 0.5 A PTC (F1; Hellen's power-module part), then an SMAJ33A (D12) on +12V. Its breakdown (36.7 V minimum) sits above the 35 V load-dump clamp, so the input TVS D6 takes that energy and D12 only catches fast spikes and the ignition-wake path. (A first draft used an SMAJ26A, which review found would conduct for the whole 400 ms load dump.) C16 is 10 µF / 50 V. D9 catch diode is a 60 V SS36 | +12V peaks with D12 at maximum breakdown: **34.2 V** (ISO 16750 suppressed load dump), **36.4 V** (ISO 7637 pulse 2a), 23.5 V (24 V jump start): all under the buck's 44 V. Energy into D12 at its minimum breakdown: **0 mJ** in all three. A sustained 39 V regulator failure puts 9 A through F1, which trips; below about 37 V nothing on +12V conducts |
| M3 | Fuel pump and main relay on the backup-domain pins PC14/PC13 | **No change, after checking the numbers.** ST limits these pins because their power switch can supply only 3 mA in total, and says not to drive LEDs from them. The two ULN2003 inputs draw at most about 0.72 mA each at 3.3 V ((3.3 V − 2 Vbe) / 2.7 kΩ), 1.45 mA together, and relays are DC, so the 2 MHz limit doesn't matter. (Moving them to PC0/PC1 was tried: the lines had to cross the crystal and the board would not route cleanly.) **Since rev 0.8** the two pins drive CMOS inputs of the level shifter U12 (SN74LVC4245A), no load to speak of, and the relays sit on ZXMS6004FF drivers | Calculation; end-to-end check (2T, 3H) |
| M4 | Switch inputs can't read ground-switching signals | **Motherboards:** R20-R22, 4.7 kΩ 0603 12 V pull-ups on VSS / A/C / clutch, **not fitted** by default (a switch that drives 12 V must not have one). Fit per car. (A first draft used 2.2 kΩ, 94 mW at 14.4 V against the 0603's 100 mW.) **Since motherboard rev 0.15 (1989-95) / 0.11 (1996-2005)** R21 (A/C) and R22 (clutch) are fitted and the firmware reads both active low; only R20 (vehicle speed) is not | With a pull-up fitted, a ground-switching signal reads 3.02 V high / 0.04 V low at 14 V, 44 mW in the resistor. At 9 V (cranking) it reads 1.89 V, the same marginal case as a 12 V switch at 9 V |
| — | Crank/cam wire shorted to battery would destroy PE7/PE8 (no clamp on 5 V-tolerant pins) | **Daughterboard:** 1N4148WS from each hall input to +3V3 (D13/D14), after the 4.7 kΩ | Shorted to 14 V: pin at 3.9 V, 2.2 mA (was 14.4 V). At 24 V: 3.95 V, 4.3 mA. Normal signal still 0.28 / 3.81 V with 7.8 µs delay at 7200 rpm |
| — | AUX header J5-15 carried VBAT_IN off the board unfused | **Motherboards:** F4, 0.5 A PTC (Hellen's output-module part) | Netlist |
| — | Buck output capacitance about 20 µF (TI example 47 µF) | **Daughterboard:** third 10 µF (C59) | — |
| — | Buck inductor L2 (Sunlord MWSA0503S-100MT) saturates at 3.5 A, below the LMR14020's current limit (2.5 / 3.2 / 3.8 A min / typ / max) | **Daughterboard:** MWSA0603S-100MT (LCSC C132141): 10 µH, 5.5 A saturation, 4.5 A rated, 67 mΩ, 7 × 6.6 mm. Placed on end; D9 and the feedback divider moved 0.3 mm left to make room | No new courtyard overlaps; routes completely |
| — | Crystal load caps 22 pF for a 20 pF crystal | **Daughterboard:** C13/C14 33 pF C0G (C1663, basic part): C = 2 × (CL − about 4 pF of pin and stray capacitance), ST AN2867 | — |
| M5 | NB alternator control on by default with the field current unmeasured | **Firmware:** ships off; the pin, PID and target are set up, one switch in TunerStudio turns it on | Engine sim: field not driven on NB with the default tune |
| — | PB3/PB4 power-up states (SWO trace, JTAG pull-up) could pulse the idle valve or INJ4 | Covered by H1's output enable: nothing reaches the drivers until the firmware enables them | — |

**Layout:** each board's schematic netlist matches the design pad for pad, and each routes completely.
| Board | Netlist vs design | Routing | DRC errors | DRC warnings |
|---|---|---|---|---|
| Daughterboard rev 0.5 | 754 pads, 0 differences | complete | 0 (0 unconnected, 0 clearance) | silkscreen, library notes, 12 courtyard overlaps (all pre-existing) |
| 1989-93 rev 0.6 | 0 differences | complete | 4 hole-clearance items inside the USB-C footprint (as in every earlier release) | silkscreen, thermal spokes, library notes |
| 1994-95 rev 0.6 | 0 differences | complete | the same 4 USB-C items | as above |
| 1996-97 rev 0.4 | 0 differences | complete | the same 4 USB-C items | as above |
| 1999-2000 rev 0.4 | 0 differences | complete | the same 4 USB-C items | as above |
| 2001-05 rev 0.4 | 0 differences | complete (harness pin 3B tied to 3A on B.Cu: the bus lanes boxed it in) | the same 4 USB-C items | as above |

The level shifter sits on end with its MCU-side column facing the MCU, and the eight control lines into it are
pre-routed as a nested bundle, the same way the analog inputs are. The router fix this needed (its repair pass used
to drop nets that had already failed) is in `scripts/route.py`.

### Independent review of the fixes
A separate reviewer, who hadn't seen the work, checked the rev 0.5/0.6 changes. What it found and what was done:

| Finding | Done |
|---|---|
| D11 (first a 33 V zener) would conduct in a 35 V load dump on the relay feeds and could fail short | SMAJ33A TVS instead (H4) |
| D12 (first an SMAJ26A) would absorb the whole 400 ms load dump | SMAJ33A instead (M2) |
| Setting up the enable pin briefly enabled the shifter (OutputPin starts at logic 0, which was "enabled") | Inverted open drain: logic 0 now means released (off). Unused control pins are parked before the pin is set up |
| Hardware QC mode ignores normal writes | Enable writes are forced |
| During a configuration change rusEFI releases its pins with a pull-up for a moment, which could switch a driver on | The board's StopHardware hook disables the drivers first, and they stay off until the change has finished and the unused pins are parked again |
| R20-R22 at 2.2 kΩ were close to an 0603's rating | 4.7 kΩ (M4) |
| An older 1989-93 motherboard with the new firmware would pulse 2Z | Documented (1989-93 section, firmware README) |
| Reverse battery: new path through the driver body diode and D1/D2 | Quantified and documented (reverse battery, below) |
| VBATT reads about 0.3-0.4 V low (after D7 and F1) | Documented; the NB charging target is commented with it |
| The 1989-93 injector TVS slows injector closing; D3/D4 take about 1 W | Documented |
| rusEFI's default pin state pulls PA8 down until the firmware sets it up | No change: the MCU's pull-down (about 40 kΩ) against R71 (10 kΩ to 5 V) still leaves about 4 V on the enable (TTL input, 2 V threshold), so the drivers stay off. PA8 is 5 V tolerant |

**Sources for new parts:** SN74LVC4245A pinout and function table from the Nexperia 74LVC4245A datasheet (the TI part
has the same pinout); SN74LVC4245APWR (C7859), SMD1206P050TF/24 (C209741), 1N4148WS (C2128), SS34 (C8678) and
B5819W from rusEFI's Hellen BOMs; SMAJ33A (Bourns, C3720609), SMCJ40A (C224052), SS36 (C7428237, SMA) and the 0805 0 Ω
links (C17477) from LCSC listings. Check LCSC stock before ordering.

## Rev 0.5b: parts JLCPCB can actually assemble
JLCPCB's BOM check for the rev 0.5 daughterboard flagged ten lines short of stock and one footprint mismatch. Every
replacement below is in stock at JLCPCB (stock read from JLCPCB's parts library on 2026-10-31), fits the same
footprint. Replacing U9 added parts, so the board was re-routed (rev 0.5b).

| Ref | Was (out of stock) | Now | Why it's equivalent |
|---|---|---|---|
| Q1-Q8 | Infineon AUIPS2041LTR (C113610), also out at LCSC | **onsemi NCV8406ASTT3G (C459816)** | Same SOT-223 pinout (1 gate/input, 2 and tab drain, 3 source). Self-protected low side with current limit, thermal shutdown and a 60-70 V active clamp (AUIPS2041: 63-75 V), AEC-Q101. 210 mΩ at 5 V. Circuit sims rerun with its 60 V minimum clamp: the 1989-93 SMCJ40A still takes all the injector turn-off energy (0 mW in the drivers) |
| D11, D12 | Bourns SMAJ33A (C3720609) | Littelfuse SMAJ33A (C223988) | Same part number and ratings (36.7-40.6 V breakdown, 400 W) |
| F1 | SMD1206P050TF/24 (C209741) | TECHFUSE nSMD050-33V (C70077) | Same 1206, 0.5 A hold, 1 A trip, 100 A; rated 33 V instead of 24 V |
| L1 | Taiyo Yuden LBC3225T2R2MR (C223413) | FH CMI322513U2R2KT (C70960) | 2.2 µH 1210; 500 mA, 0.3 Ω. The buck draws about 0.15 A at 12 V |
| D1, D5 / D2 / D3 | Everlight 19-217 green / blue, 19-213 yellow | Hubei KENTO KT-0603G (C12624) / KT-0603B (C2288) / KT-0603Y (C2287) | Same 0603 status LEDs; the wideband already used the KENTO green and blue |
| C103 | FH 0402B333K100NT (C285077) | YAGEO CC0402KRX7R9BB333 (C106862) | 33 nF X7R 0402, rated 50 V instead of 10 V |
| R110 | 61.9 Ω 0603 1 % (C23092) | 62 Ω 0603 1 % (C23222) | Wideband pump-current sense resistor: 0.16 % higher, inside the 1 % tolerance |
| U9 | MAX9926UAEE+ (C1523548), also out at LCSC | **TI LM2903DR (C7549)**, plus D15-D18 BAT54SLT1G (C19726), R73-R80, C60 | The VR inputs are spares (no Miata year uses a VR sensor), but a single-source part was the wrong choice for them. The LM2903 is made by TI, onsemi (C57474), UMW (C668214), ST and others. See "VR input conditioner" below |
| F4 (all motherboards) | SMD1206P050TF/24 (C209741): out of stock at JLCPCB, delisted at LCSC | TECHFUSE nSMD050-33V (C70077) | The daughterboard's F1 part: same 1206, 0.5 A hold, 1 A trip, 33 V rating instead of 24 V |
| D6 | Brightking SMCJ30A (C310046), in stock but thin (about 3,000) | Littelfuse SMCJ30A (C224048) | Same part number and ratings, from a maker stocked at JLCPCB (18k) and at US distributors |
| D9 | "NH" SS36 (C7428237), unknown brand, no US distribution | Diodes Inc B360A-13-F (C94193) | Same SMA package, 60 V 3 A, 0.7 V at 3 A; JLC 128k, Mouser 150k |

The last three came from a review of every part's availability at JLCPCB and US distributors (October 2026). The
parts it flagged that need a design change rather than a swap (the MPX5700AP MAP sensor, now NRND at ST, and the
legacy TE harness headers) are listed under Open items.

Also fixed:
- **U105 footprint:** the AD8628ARTZ is the 5-lead SOT-23 package, and the board called its footprint TSOT-23-5
  (from the FOME module). KiCad's SOT-23-5 and TSOT-23-5 footprints have identical pads, so only the name changed.
  JLCPCB no longer reports a mismatch.
- **SW1/SW2** (same button) are one BOM line, so JLCPCB no longer warns that two lines match the same part.
- **Placement files (all boards).** The CPLs were written relative to the board's corner with KiCad's rotations, so
  JLCPCB's preview showed parts offset and several packages turned. They now use the gerbers' own coordinates (KiCad
  X, KiCad Y negated, no offset), and rotations get JLC's per-package corrections, read off JLC's placement preview
  of the rev 0.5 daughterboard: SOT-223, TO-252 and SOT-23 (3, 5 and 6 pin) +180°; SOIC, TSSOP and LQFP +270°;
  the 4-resistor arrays +90°; chip parts, SMA/SMC/SOD diodes, LEDs and the crystal unchanged (`scripts/order_bom.py`).
  The SOT-23-6 and USB4105 entries on the motherboards were not in that preview: check them in JLC's viewer.

### VR input conditioner (rev 0.5b)
Per channel: the harness legs go through 2 × 5.1k to the LM2903's inputs with 1 nF across them, as before. Each input
has a BAT54S to GND and +5V (holding it at -0.3 to 5.3 V; the LM2903's inputs take -0.3 to 36 V at any supply), and
100k to a 1.65 V bias (R79/R80 from +3V3, C60). 1M from the open-collector output back to IN+ gives about 30 mV of
hysteresis. Output polarity is the MAX9926's (high while harness − is above +), into PE13/PE12 with the existing 10k
pull-ups to +3V3, so the J2 wiring and firmware are unchanged.

`firmware/tools/circuit_sim.py` section H drives it with a 600 Ω / 100 mH sensor on a 36-1 wheel: 0.1 V peak at
150 rpm cranking (also with 40 mV of 47 kHz noise), 2 V at idle and 80 V at 7000 rpm all give one clean edge per
tooth, with one input always inside the common-mode range (0 to VCC − 2 V). With the sensor's − leg grounded at the
engine, the 80 V case still gives clean edges but both inputs briefly leave that range (CHECK): wire VR sensors with
both legs to the ECU.

Re-checked after the re-route: schematic netlist 778 pads, 0 differences; DRC 0 unconnected, 0 clearance (the
autorouter left HALL1 open and one AN_AUX3 track 0.05 mm from the new clamps; `scripts/daughter_patch.py` routes
HALL1 and moves that track, and the release is built from its output); circuit sims 25 OK / 4 CHECK / 6 REF / 0 FAIL.

## Rev 0.6: STM32F103 wideband controller
The wideband MCU (U102) is now an **STM32F103C8T6** instead of the STM32F042K6T6. rusEFI's developers have reported
F042 shortages for years ("the availability problem is with the f042 die"), and on 2026-11-01 JLCPCB had 167 and
LCSC about 70, against 200,215 F103C8T6 at JLCPCB. rusEFI's own newer wideband boards moved to the F103 for the same
reason.

**Hardware.** The FOME/rusEFI module's analog front end is unchanged. Only the MCU and its support parts changed:
- U102 LQFP-48, in the F042's spot. Its courtyard is the same 10.3 mm square.
- Pins were chosen so each group faces its parts (`scripts/wideband.py`, `U2_PADS`): ESR drives and LEDs left;
  heater PWM, battery sense, pump PWM and BOOT1 right; CAN, the programming UART and SWDIO up; analog inputs down.
- **Y101 8 MHz crystal** with 33 pF loads (C119/C120): the main MCU's part (C115962, JLC Basic). rusEFI's F1 boards
  run CAN from the internal oscillator, which drifts a few percent over temperature, more than CAN bit timing allows.
- **R135** holds BOOT1 (PB2) low, so BOOT0 high selects ST's ROM bootloader.
- **C121** decouples the third VDD pin.
- VDDA (REF3033, 3.300 V) against VDD (AMS1117, up to about 3.365 V): ST allows up to 300 mV between them during
  power-up and operation (STM32F103x8 datasheet, general operating conditions). This clears the F042 note that
  VDDA could sit below VDD.

**Firmware** (`firmware/wideband`): rusEFI's wideband controller sources (the pinned rusEFI's wideband submodule) with
our board port `miata_f1`. The port is rusEFI's F1 port with these changes:
- this board's pins;
- HSE 8 MHz × 6 = 48 MHz, so the bus clocks and CAN timing are the same as rusEFI's F1 boards;
- the FOME module's analog constants (Nernst gain 2.7, 10 Ω Vm resistor, Vm measured);
- the board's own battery sense (100k/10k), which the heater control now uses;
- the three ESR drive resistors (6.8k / 22k / 47k for LSU 4.2 / 4.9 / ADV);
- heater PWM on TIM2_CH3 with TIM2's partial remap, and the system tick on TIM4;
- settings in the last 8 KB of the 64 KB flash;
- no bootloader and no TunerStudio serial port.

Build result: 26,348 bytes of a 56 KB app area, and 6.8 KB of static RAM out of 20 KB. CI rebuilds it from source
and compares it with the committed image.

**Checks:**

| Check | Result |
|---|---|
| Pin map: `wideband.py` U2_PADS against `miata_f1/board.h` and `io/io_pins.h` (ADC channels 0/2/3/8, TIM3_CH1 on PA6, TIM2_CH3 remapped to PB10, CAN on PA11/12, USART1 on PA9/10, ESR on PB5/6/7, LEDs on PB8/9) | Match |
| Wideband firmware build (GCC 13.2), image check (fits flash and RAM, vector table) | Pass |
| Main firmware build with the new image and flasher (offline compile) | Compiles and links; carries the 26,348-byte image |
| Flasher against the AN3155 model, now an F103 medium-density bootloader (ID 0x410, 64 KB, erase 0x43 by default) | 9/9 scenarios pass |
| The model against **stm32flash** | Identified as "STM32F10xxx Medium-density"; wrote and verified the image with both erase commands |
| Schematic netlist against the design | 795 pads, 0 differences |
| DRC after re-route and `daughter_patch.py` | 0 unconnected, 0 clearance |

**Not verified on silicon:** the wideband firmware has not run on a real F103 yet. It has run unmodified on an
emulated F103 (see [Full-firmware emulation](#full-firmware-emulation-expanded-circuit-and-board-checks-2026-11-02)):
flashed by the ECU, started, heated a modelled LSU 4.9 and reported lambda over CAN. The analog scaling and control
loops are rusEFI's, unchanged; the clocks, pin setup and timer remap are ours. rusEFI's "Update wideband firmware" over CAN
carries the F042 module's image and does not apply. If pressed, the wideband acknowledges and resets, but with no
CAN bootloader on the F103 it just restarts its own firmware, and rusEFI's update times out without writing
anything. Use "Flash on-board wideband".

## Full-firmware emulation, expanded circuit and board checks (2026-11-02)
Three further checks, run on the rev 0.6 boards and the current firmware:
1. **Firmware-in-the-loop** (`firmware/sim/`): the real OpenBLT + rusEFI images and the wideband image run unmodified
   on emulated STM32F407 and STM32F103 chips (Renode 1.15.3), with the car, the board's input stage, the LSU sensor and
   the link between the two chips modelled.
2. **Expanded circuit simulation** (`firmware/tools/circuit_sim_full.py`, ngspice): every input and output stage,
   the power path through cranking and brown-outs, power-up order, faults and the wideband front end.
3. **Board-level checks** (`firmware/tools/board_checks.py`, `board_copper.py`): the copper of every routed board read
   back into a netlist, and every harness cavity shorted to ground, battery and 24 V on every board.

This is instruction-level emulation, not cycle-accurate: each instruction takes one clock, with no pipeline, flash
wait states or bus contention. Timers, ADC conversions, serial bytes and CAN frames run in virtual time at the real
clock rates, so firmware timing (pulse widths, dwell, spark angle, timeouts) is accurate to a few microseconds.

### Firmware-in-the-loop: ECU, every model year
`firmware/sim/run_ecu.py`. For each year the ECU runs through:
- boot through OpenBLT;
- key on, with sensor voltages through the board's input dividers;
- cranking on a **real recorded cranking capture** (rusEFI's NA and NB2 logic-analyser captures);
- idle at 900 rpm, cruise at 3000 rpm and 6500 rpm at full load;
- a stall and key off.

The output pins are recorded at every edge, and rusEFI's own state is read from emulated RAM 20 times a second.

| Year | Checks | Result |
|---|---|---|
| 1989-93 | 60 | 56 OK, 4 CHECK, 0 FAIL |
| 1994-95 | 61 | 57 OK, 4 CHECK, 0 FAIL |
| 1996-97 | 64 | 64 OK, 0 FAIL |
| 1999-2000 | 64 | 64 OK, 0 FAIL |
| 2001-02 | 64 | 64 OK, 0 FAIL |
| 2003-05 | 67 | 67 OK, 0 FAIL |

Passing, every year:
- the year preset is applied, with no critical or configuration error;
- battery, coolant, air temperature, MAP (barometric at key on) and key-sense readings match what was applied;
- the fuel pump primes at key on and stops after a stall;
- the engine syncs on the recorded capture;
- injectors: pulses per cycle and pulse width (within 0.18 ms of what the firmware commanded); firing order 1-3-4-2
  on the sequential years (1989-93 runs batch, two pulses per cycle);
- coils: 4.00 ms dwell, 180° between IGN1 and IGN2 at idle, cruise and 6500 rpm;
- injection and spark stop when the engine stops;
- 2003-05: the main relay is held at key on and released 1.03 s after key off.

CHECK, 1989-93 and 1994-95 only: at 6500 rpm and full load, rusEFI's default fuel table asks for more than 95 % of the
time between injections:
- 1989-93: 9.8 ms against a 9.2 ms window, because batch mode fires twice per cycle;
- 1994-95: 17.6 ms against 18.5 ms.

This is the default tune, not the board. Set the fuel table from the car's injector data before running at high load.

**Two firmware bugs found and fixed.** Both stopped rusEFI with a critical error at boot, which disables injection and
spark. Neither appears in rusEFI's unit-test build, which doesn't start the CAN or sensor drivers:
- **CAN on the wrong bus.** The board put the CAN transceiver (PB12/PB13, the STM32's CAN2 pins) on rusEFI's second
  bus. rusEFI's default CAN broadcast goes to the first bus, which had no pins, and raised "CAN1 device not
  configured". The transceiver is now rusEFI's first bus; rusEFI picks the CAN2 peripheral from the pins.
- **Two lambda inputs at once.** The board set both the analog AFR input (PC4) and the CAN wideband. rusEFI refuses
  that ("Please pick either analog AFR or CAN AFR input not both"). The on-board wideband over CAN is now the default.
  For an external 0-5 V wideband, set the AFR input to PC4 in TunerStudio and turn the CAN wideband off.

The unit tests, pin check and end-to-end harness check were rerun with both fixes: 18/18, pins OK, 119/119.

### Firmware-in-the-loop: ECU + wideband together
`firmware/sim/run_system.py` runs both chips as a new board starts life, with the F103 blank:
1. the ECU boots and the key goes on;
2. the ECU's wideband flasher (the TunerStudio button) takes the F103 into ST's ROM bootloader through BOOT0/NRST,
   erases it, writes and verifies the wideband image over USART3 and restarts it;
3. the engine runs, rusEFI allows the wideband to heat the sensor, and the wideband reports lambda over CAN;
4. the exhaust lambda in the sensor model steps from 1.00 to 0.85 to 1.20.

| Check | Result |
|---|---|
| ECU boots and stays free of critical errors with the wideband connected | OK |
| Flashing a blank F103 (status sequence starting → writing → verifying → done) | Done 3.6 s after the flash was started; the 26,348-byte image written and read back |
| F103 flash after flashing, against the image the ECU carries | CRC-32 b9c29a35 = b9c29a35 |
| F103 starts its new firmware and transmits | Standard (0x190) and diagnostic (0x191) frames at 100 Hz |
| CAN bit timing, read from both controllers | ECU 500 kbit/s, sample point 85.7 %; wideband 500 kbit/s, 87.5 % |
| Before the engine runs | Wideband reports "heating not allowed", then holds the preheat (about 2 % duty, condensation protection) |
| Heating once the engine runs | rusEFI allows heating; the wideband ramps the heater and reaches closed loop 12.5 s after engine start |
| Sensor in closed loop | 774 °C, ESR 330 Ω against the 300 Ω target; the wideband's own ESR reading tracks the sensor model's |
| Pump loop and lambda (rusEFI's reading: mean over each step's last second, and its range) | λ 1.00: pump −0.04 mA; rusEFI **1.007** (0.991-1.034). λ 0.85: pump −0.615 mA (Bosch table −0.652); rusEFI **0.849** (0.836-0.867). λ 1.20: pump 0.364 mA (Bosch 0.358); rusEFI **1.197** (1.156-1.234) |
| Overall | **0 FAIL** |

The ripple of a few percent comes from the pump loop working against the sensor model's cavity dynamics. A real
sensor's dynamics will differ, so treat the ripple as indicative only; rusEFI smooths the reading it uses.

Along the way this run caught gaps in the emulator and in the sensor model, all fixed in the models, not the firmware:
- Renode froze two machines that ran on separate threads.
- The wideband's system timer stopped at its first 16-bit wrap (Renode timer gaps, below).
- The first LSU model had no cavity dynamics: against the firmware's pump loop (kP 50) it oscillated rail to rail,
  which also corrupted the ESR reading. The LSU 4.9 measuring cavity is now an integrator with a 20 ms response, and
  the pump-current table is Bosch's.

Wall time is about 28 minutes for 40 s of virtual time.

### Renode gaps
Renode lacks parts of both chips, and several of its models behave differently from silicon in ways that stopped the
unmodified firmware. Each was modelled or worked around, and is listed in `firmware/sim/README.md`. The main ones:
- the NVIC never sets RETTOBASE, so ChibiOS never switched to a thread woken by an interrupt;
- the STM32F4 timers all ran at 10 MHz;
- there was no cycle counter, no STM32F4 ADC, and the DMA had no circular mode;
- the F103 had no clocks, flash controller, ADC, timers or CAN;
- the UART drops the 9-bit word-length bit that the ROM bootloader's 8E1 frame needs;
- there is no ST ROM bootloader. Ours models AN3155, including byte times, erase and programming times;
- a timer compare value of 0 never matches, and the counter wraps one count early. Together they stopped ChibiOS's
  system timer on the F103 at its first 16-bit wrap, 32.8 s after boot;
- the CAN model hides its bit-timing register outside init mode;
- the RCC model doesn't hand PC14/PC15 to the 32 kHz oscillator while LSEON is set, so the emulation could not see the
  fuel-pump fault the 2026-11-12 review found;
- two machines on separate host threads froze at random points. They now share one thread.

### Expanded circuit simulation
53 OK / 29 CHECK / 2 REF / 8 FAIL. The FAILs and the main CHECKs are hardware findings, listed in
[New hardware findings](#new-hardware-findings-2026-11-02). Things that pass:
- every sensor through its divider, filter and the firmware's conversion;
- crank and cam inputs at 150 and 7200 rpm, including during a crank dip;
- VSS at 200 km/h;
- the knock band;
- the wideband pump-current source over λ 0.65 to air (firmware lambda within 1.6 %);
- the virtual ground and Nernst sense;
- the heater driver's peak current and dissipation;
- the 24 V jump start on the switch inputs.

### Board-level checks
- **Copper = design, every board.** The netlist rebuilt from each routed board's copper geometry (tracks, vias, zones,
  pads; 4 layers on the daughterboard, 2 on the motherboards) matches the design scripts' netlist: 0 opens, 0 shorts.
- **Stacking:** all 80 J1/J2 pads land on JD1/JD2 on every motherboard, same net.
- **Every cavity, every year:** each harness pin traced to its MCU pin, driver or supply. Each MCU pin's electrical
  type was checked: FT or not, analog mode, the F103's IO pins.
- **Faults:** every harness cavity shorted to ground, 14.4 V and 24 V, on every board. 1463 OK / 59 CHECK / 284 FAIL.
  The FAILs are a short list of failure modes repeated across cavities and years. They are listed with the circuit
  findings below.

### New hardware findings (2026-11-02)
From the expanded circuit simulation and the board-level fault checks, as found on the rev 0.6 boards. What rev 0.7
changed for each, and what remains, is in [Rev 0.7](#rev-07-fixes-for-the-2026-11-02-findings).

| # | Severity | Finding | Proposed fix |
|---|---|---|---|
| N1 | High | **F103 supply order.** The wideband MCU's VDDA comes from the REF3033 (about 50 mV dropout) and its VDD from the AMS1117 (about 1 V dropout), both off +5V. While +5V rises from about 1.3 V to 4.3 V, at power-up, at every key-off and in a crank dip, VDDA sits up to 0.95 V above VDD for 1.5-4.6 ms. ST allows 300 mV. Repeated, this can latch up or degrade the F103 | Replace U4 (AMS1117-3.3) with a low-dropout regulator in the same SOT-223 footprint: simulated, the lead drops to about 200 mV. This also clears the AMS1117's 0 °C minimum rating (Minor list) |
| N2 | High | **Analog inputs unclamped.** A sensor wire (TPS, CLT, IAT, O2/AUX1-3, AFR) shorted to battery puts 9.2 V on its F407 pin; 15.4 V in a 24 V jump start. The pins are 5 V tolerant only as digital inputs; in analog mode the limit is about 3.6 V, and 7.3 V absolute. The hall inputs got clamps in rev 0.5; these didn't | A dual diode to +3V3 (BAT54S) or a 1N4148WS at each of the eight AN_ nodes, after the existing series resistor: about 1.9 mA into the clamp at 14.4 V, none into the MCU |
| N3 | High (inherited from FOME) | **LSU wires unprotected.** A cracked sensor or chafed harness that shorts an LSU signal wire to the heater's 12 V: LSU_VM puts about 2 A into F103 PA1/PA3 and the MCP6004 through R109 (10 Ω); LSU_UN goes straight to an MCP6004 input; LSU_IP and LSU_RT burn R110/R108. The wideband would be destroyed | Series resistance into F103 PA1 (LSU_VM is not sampled by the firmware: 10k, or no connection) and clamps to +3V3 on the sense nodes. The pump and Nernst paths can't take much series resistance without changing the analog design, so this needs care |
| N4 | Medium | **F407 brown-out window.** rusEFI sets BOR level 1 (about 2.1 V). In an ISO 16750-2 level II crank pulse with a worst-case AMS1117, or in a slow brown-out, the F407 runs for up to 93 ms with VDD between 2.1 and 2.7 V, below what its 5-wait-state flash setting at 168 MHz is specified for | Either set BOR level 3 (2.7 V) from the board code, so the ECU resets cleanly instead of running out of spec (a worst-case deep crank would then reset it), or the U4 change in N1, which keeps +3V3 above 2.7 V in a level II pulse |
| N5 | Medium | **Wideband heater warm-up vs the motherboard's F1 (2 A hold PTC).** At the start of the firmware's warm-up ramp, a cold heater draws 1.6-2.3 A rms (2.5-4 Ω cold resistance). The PTC's hold current derates to about 1.6 A at 60 °C, so it may trip during warm-up, and the controller then times out | A 3 A hold PTC in F1's footprint, or start the warm-up ramp lower in our wideband port (firmware only). Measure a real sensor's cold heater resistance either way |
| N6 | Medium | **Input resistors under-rated for shorts to battery.** Crank/cam: R62/R64 (1 kΩ 0603) take 88 mW at 14.4 V (62 mW rating) and 279 mW at 24 V; R61/R63 (4.7k pull-ups) 85 mW at 24 V. Analog inputs at 24 V: R27, R33, R36 66-134 mW | 0805 or 1206 parts in those positions (same values), or larger series values |
| N7 | Medium | **Knock input:** a knock wire shorted to battery couples a 14 V step through C44 into the LMV321's input diodes (about 1.2 A peak) | 1-10 kΩ in series with C44 |
| N8 | Medium | **Injector drivers at sustained high duty:** on 1989-93 each NCV8406A at 90 % duty reaches about 142 °C junction at 60 °C ambient and thermal shutdown at 85 °C ambient (about 20 mm² of tab copper). *Corrected in rev 0.7: the sequential years are worse, because each driver also absorbs its injector's turn-off energy (see Rev 0.7)* | More copper on the tabs (pour on both layers with vias), or convert to sequential |
| N9 | Low | **Switch inputs in a 35 V load dump** (battery-fed switch closed): 8.1 V on the FT pin, against 7.3 V abs max | 1N4148WS to +3V3, as on the hall inputs |
| N10 | Low | **AUX header J5:** UART TX/RX (PC6/PC7) and the AFR input (PC4) have no protection | Series resistors and clamps if the header is used with car wiring; fine for bench use |
| N11 | Low | **1989-93 2L** (manual-transmission idle switch, ground-switching) has no pull-up, so it can't be read. **1994-95 2L** (electrical-load signal), if it switches to battery, over-drives PC5 | 1989-93: a manual car has no throttle position sensor for the firmware to read instead; rusEFI treats the TPS as failed (open-loop idle, no TPS acceleration fuel, no overrun cut). Fixed by the stock-plug sensor conversion in motherboard rev 0.11 (see below); fit R27 only to keep the stock switch. 1994-95: check the signal level on a car before wiring it |
| N12 | **Wrong, withdrawn 2026-12-29: the simulation assumed 1.2 ms per half cycle, the firmware takes about 0.2 ms, so the sensor runs at about 776 °C, not 740. Do not apply a calibration.** Was: low (inherited from FOME) | **ESR reads 27 % low** (C102 droops within each ESR half period), so the sensor runs at about 740 °C instead of 780 °C | A firmware calibration in our wideband port, or leave it as FOME and rusEFI do |
| N13 | Low | **+5V at 3.9 V in a level II crank pulse:** the TC4427 and the SN74LVC4245A port A are rated from 4.5 V. Both still switch, with less drive | None needed; noted |

## Rev 0.7: fixes for the 2026-11-02 findings
**Boards:** daughterboard rev 0.7; motherboards 1989-93 and 1994-95 rev 0.7, 1996-97 / 1999-2000 / 2001-05 rev 0.5
(the motherboards change only F1). Existing designators are unchanged; new parts have new numbers. Everything below
was simulated again on the rev 0.7 design and its routed board: `circuit_sim_full.py` **64 OK / 28 CHECK / 1 REF /
0 FAIL** (rev 0.6: 53 / 29 / 2 / 8), and the copper and fault checks.

| # | Status | Change | Re-check on rev 0.7 |
|---|---|---|---|
| N1 | **Fixed** | **U4: ST LDL1117S33R** (C435835, same SOT-223 pinout, 0.15 V typical / 0.3 V max dropout, rated −40 to 125 °C) instead of the AMS1117-3.3. The LDO alone still left VDDA about 0.8 V ahead of VDD at key-off and in a slow brown-out (the REF3033 holds up while +3V3 falls), so **D30** (BAT54WS, C124205) now runs from the F103's VDDA to +3V3 | VDDA − VDD, worst case: power-up 104 mV (253 mV with a max-dropout LDO), key-off 244 mV, slow brown-out 243 mV. ST's limit is 300 mV; rev 0.6 reached 953 mV |
| N2 | **Fixed** | **D19-D26** (BAT54WS Schottky) from each of the eight AN_ nodes to +3V3, after the 5.6k series resistor. The series resistors and the CLT/IAT bias resistors are now 0603 | Sensor wire shorted to 14.4 V: pin 3.55 V, 0.1 nA into the MCU, 1.9 mA into +3V3, 21 mW in the series resistor. 24 V jump start: 3.57 V (fault model 3.63 V, a CHECK: 0.33 V over VDDA against ST's 0.3 V), 3.7 mA, 75 mW. **New CHECK, clamp leakage:** a Schottky leaks into the node when the sensor is near 0 V; with BAT54WS figures (2 µA max at 25 V, 25 °C; temperature and voltage scaling assumed) that reads 5 mV high at the sensor at 60 °C typical, up to 46 mV with a max-leakage part, and 26 / 260 mV at 85 °C. Check a TPS and CLT reading against a meter on a hot day |
| N3 | **Partly fixed** | **R137** (10k) between the LSU_UN wire and the Nernst buffer input (U101 pin 10). F103 PA1 is no longer wired to LSU_VM (the firmware never sampled it). R114 moved down the LSU_UN line beside C102 to make room | UN wire shorted to the 12 V heater feed: 1.1 mA into the MCP6004 input (2 mA allowed); 2.0 mA in a 24 V jump start. IP and RT shorted: 1.1 mA into the AD8628 inputs through R112 / R111. **Still open:** the pump and virtual-ground drive paths (IP, RT, VM) carry the pump current and can't take series resistance, so a short of one of those wires to battery still damages U101 and R108-R110 (and VM reaches F103 PA3 through R109), as on the FOME module. Protecting them needs a different front end (a CJ125-class interface IC) |
| N4 | **Fixed by N1** | BOR stays at rusEFI's level 1 | ISO 16750-2 level II crank: +3V3 holds 3.30 V (also with a max-dropout LDO); rev 0.6 fell to 2.60 V. Level III still resets the ECU, cleanly |
| N5 | **Fixed** | Motherboard **F1: 3 A hold PTC** (LUTE 2920L300/30GR, C22446884: 3 A hold, 5 A trip, 30 V) instead of the 2 A part, on every motherboard. No 1812 part holds 3 A above 8 V, so the footprint is now 2920 | Cold heater warm-up: 2.25 A rms worst (2.5 Ω). LUTE's derating table (2920L series datasheet, rev 2020) gives the 2920L300 2.26 A hold at 50 °C, 1.99 A at 60 °C and 1.34 A at 85 °C (this row said about 2.4 A at 60 °C until 2026-11-20). Above about 50 °C ambient the cold-start peak is over the hold current; the overload is small and the heater current falls as it warms (temperature in 13-14 s), so a trip is unlikely but not excluded. Log the heater current in a hot cabin; the 2920L400/30GR (C19078761; 2.65 A at 60 °C, 1.79 A at 85 °C) fits the same pads. **2026-12-15: F1 is now the 2920L500/30GR** (C19078763: 5 A hold, 10 A trip) on motherboards rev 0.23 / 0.19 / 0.20; at the series' derating ratios about 3.3 A at 60 °C and 2.2 A at 85 °C |
| N6 | **Fixed for a 14.4 V short; a 24 V jump start with a shorted wire still overloads some** | The hall 1k pull-ups R62/R64 are now 0603 (100 mW), standing beside their series resistors | Crank or cam wire shorted to 14.4 V: R62/R64 88 mW (CHECK, 88 % of rating; was over). **Still over in a 24 V jump start while a wire is shorted** (a double fault): R62/R64 279 mW, R61/R63 (4.7k, 0402) 85 mW, CLT/IAT bias R33/R36 134 mW. Thick-film parts take 2.5 × rated power for 5 s, so they survive a brief event, not a long one. 1206 parts would cover it; they don't fit the 2.54 mm column pitch |
| N7 | **Fixed** | **R138** (2.2k) ahead of the knock coupling cap C44 | Knock wire shorted to battery: 5.4 mA peak into the LMV321's input diode (was about 1.2 A). The 2.2k adds to the amplifier's input resistance: gain at 6.9 kHz now 4.52; 1 g gives 118 mV at the ADC, clipping above 14 g |
| N8 | **Improved, still a limit; wider than first reported** | OUT_INJ1-4 copper zones on both outer layers around Q1-Q4's tabs, stitched with 19-21 thermal vias each (`scripts/tab_copper.py`): 86-90 mm² per driver, about 65 mm² effective. The injectors are driven from the daughterboard on every year, so this applies to all five | Estimated RthJA 109 °C/W (was 130). **1989-93** (batch, two injectors per driver, TVS-clamped), 90 % duty: Tj 123 °C at 60 °C ambient (was 142 °C); thermal shutdown at 85 °C ambient. **Sequential years: the first report missed these.** Each driver absorbs its injector's turn-off energy in its own clamp (6 mJ per pulse, 0.36 W at 7200 rpm, with 8 mH injectors assumed). At 90 % duty and 7200 rpm a driver reaches thermal shutdown even at 60 °C ambient; at 80 % duty, typical Rds(on), 60 °C, it is still above 150 °C (128 °C if the injectors are 4 mH). Steady state; a short burst at full load is shorter than the board's thermal time constant. Proposed, not made: a TVS on each injector output on the sequential motherboards (as 1989-93 has), which takes the clamp energy off the drivers. Measure the injectors' inductance before deciding |
| N9 | **Fixed** | **D27-D29** (1N4148WS) from each switch input to +3V3, as on the hall inputs | Switch input at 35 V (load dump): 3.88 V at the FT pin (was 8.1 V; 7.3 V allowed); 24 V: 3.86 V |
| N10-N13 | Unchanged | As listed above: the AUX header is for bench use; 2L needs checking on a car; N12 was wrong (see its row); N13 needs nothing | — |

**Board checks on rev 0.7:**

| Check | Result |
|---|---|
| Schematic netlist against the design | 822 pads, 0 differences |
| DRC (`daughter_release.sh`) | 0 unconnected, 0 clearance errors. Courtyard overlaps 42 (rev 0.6: 11), all from the new clamps and the larger 0603 parts packed between existing ones. With every courtyard shrunk by 0.2 mm (about the part body) nothing overlaps |
| Copper rebuilt from geometry against the design (`board_copper.py`), all six boards | 0 opens, 0 shorts |
| Pin check (`check_pins.py`) | OK |
| Every harness cavity shorted to ground, 14.4 V and 24 V (`board_checks.py`) | 1481 OK / 109 CHECK / 215 FAIL (rev 0.6: 1463 / 59 / 284). The analog, switch and knock FAILs are gone. What remains: the sensor 5 V shorted to battery (it back-feeds every sensor), ignition and relay outputs shorted to battery (Minor list: unprotected outputs), the LSU drive wires (N3), the AUX header's UART (N10) and the 24 V double fault in N6 |
| Firmware-in-the-loop, two chips, in CI (`sim.yaml`) | Pass, after logging the sensor model every 50 ms (the per-step pump-current means were flaky) |

**How the board was re-routed.** Only the nets around the changed parts were routed again
(`scripts/route_eco.py` keeps the rev 0.6 copper everywhere else, then `route.py`'s finish passes route the rest), so
the proven layout elsewhere is unchanged. Two connections the router left open, the LED_ERR and LED_WARN lines from
the MCU to their status LEDs (ripped up by the finish passes), were routed by hand with `hand_route.py`; LED_WARN takes
several layer changes on its way.

**Not repeated:** the firmware-in-the-loop runs feed the MCU pins through models of the input stages, so the hardware
change doesn't alter them.

## Rev 0.8: driver temperature and protected outputs
**Boards:** daughterboard rev 0.8 (125 × 76 mm, was 125 × 60); motherboards 1989-93 and 1994-95 rev 0.8, 1996-97 /
1999-2000 / 2001-05 rev 0.6 (they carry the new protected sensor 5 V, V5_EXT, to the harness; 1989-93 also gets new
injector clamps). The parts and the reasons are in `boards/daughter/README.md` (What changed in rev 0.8). Everything below
was run again on the released, routed boards: `circuit_sim_full.py` **84 OK / 12 CHECK / 1 REF / 0 FAIL** (rev 0.7:
64 / 28 / 1 / 0), and `board_checks.py` **1587 OK / 270 CHECK / 4 FAIL** (rev 0.7: 1481 / 109 / 215). The CHECK count
went up because faults that used to FAIL now end in a CHECK (a protected part working as designed, with a wrong reading
while the fault lasts).

| Finding | Status | Change | Re-check on rev 0.8 |
|---|---|---|---|
| N8, driver temperature | **Fixed** (estimate) | Q1-Q8: **VND7NV04** (DPAK, 60 mΩ, 200 mJ clamp) in a new 16 mm strip above J1, each tab on a drain copper column on F.Cu, In2.Cu and B.Cu (65-102 + 113-118 + 95-108 mm²) with 28-34 thermal vias, most in the tab pad | RthJA estimated **48 °C/W** (rev 0.7: 109), from 178 mm² effective copper. Sequential injectors, 90 % duty, 7200 rpm, worst-case Rds(on), 8 mH assumed: **Tj 84 °C at 60 °C ambient, 110 °C at 85 °C** (rev 0.7: thermal shutdown). 1989-93 paired drivers: 65 / 91 °C. Idle valve 62 / 87 °C. The model is a copper-area fit, not a thermal simulation: measure on the bench |
| 1989-93 injector clamps | **Changed; CHECK** | D3/D4 **SMCJ30A** (C224048) instead of SMCJ40A, on copper islands on both layers (about 115 mm² each side) | The new drivers clamp at 40 V minimum, so a 40 V TVS could have left the energy in a driver; the 30 V part always clamps first (0 mW in the drivers, peak 38 V). D3/D4 take 1.55 W each at 7200 rpm: **137 °C at 60 °C ambient, 162 °C at 85 °C**, over the 150 °C rating in that corner (sustained 7200 rpm, 8 mH injectors assumed). Measure the injectors' inductance; at 4 mH the energy halves |
| Unprotected relay, lamp and tach outputs | **Fixed** | Seven **ZXMS6004FF** protected low sides (Q9-Q15) instead of the ULN2003, behind a second SN74LVC4245A (U12) on the shared enable | Every output shorted to 14.4 and 24 V: current-limited, no FAIL. Hottest load (VICS solenoid, 402 mA): Tj 102 °C at 85 °C ambient |
| Unprotected ignition outputs | **Fixed** | B5819W Schottky (D31-D34) after each 100 Ω (now 1206); ZXMS6004FF pull-downs (Q16-Q19) from a 74HCT04 (U13); R144-R147 **3.3k** 1206 | Coil wire shorted to 14.4 / 24 V: the Schottky blocks it; R144-R147 within rating at 24 V (2.2k was over: found by `board_checks.py`). Output shorted to ground with the driver on: R18 180 mW, 72 % of rating (CHECK) |
| Sensor 5 V shorted to battery | **Fixed; CHECK** | Second TLS115 (U14): **V5_EXT** on J1 pin 13 to the harness sensors and J5-14 (now J5-4). The first now feeds only the MAP sensor. Hall pull-ups from V5_EXT through D35 (BAT54A) | V5_EXT back-fed to 14.4 or 24 V: TLS115 protected (45 V rated), MAP sensor and the board's 5 V unaffected; the harness sensors read wrong while it lasts (CHECK) |
| N6, 24 V with a shorted wire | **Fixed** | V5_EXT and D35 (no back-feed into the pull-ups); 22k/10k switch dividers; R61/R63 0603 | No FAIL left in the crank/cam, CLT/IAT or switch cases |
| N3, LSU drive wires | **ICs protected; resistors sacrificial** | F2 (0.1 A PTC) in VM; Schottky clamps D40/D41 from the pump and virtual-ground drive nodes to +3V3; R108-R110 1206; R137 22k; +3V3 shunt clamp (below) | VM shorted: F2 trips in under 1 s, U101 and both MCUs protected. **Still 4 FAILs, all here:** RT or IP shorted to 14.4 / 24 V overloads R108 (2.3 W at 14.4 V; opens like a fuse) and R110 (0.57 W). U101, the F103 and the F407 survive; replace the resistors after such a fault. A PTC in those paths would change the pump loop: not done |
| Fault current into +3V3 | **New; CHECK** | U15 TL431 at 3.56 V + Q20 BCP53 shunt, C63 + C68 (2 × 100 µF) | 1 A pushed into +3V3: peak 3.93 V for microseconds, then 3.56 V (MCU absolute maximum 4.0 V: a 70 mV margin at the peak). In the worst board case (RT shorted to 24 V) Q20 sinks 341 mA, 1.22 W, above its 1 W rating until the fault clears |
| CAN at 24 V | **Fixed** (datasheet) | TCAN1042V-Q1 (U10, U106), ±58 V bus pins, −40 to 125 °C | A 24 V jump start is inside the bus pins' ±58 V rating (the SN65HVD230 allowed −4 to 16 V). The CAN wires go to the AUX header and the OBD/CAN wiring, not a harness cavity, so `board_checks.py` doesn't short them |
| N10, AUX UART | **Fixed** | R139/R140 **10k** and BAT54S clamps D36/D37 on PC6/PC7 | 4.7k was over its rating at 24 V (`board_checks.py`); 10k is inside it |
| Battery / ignition sense | **Fixed** | BAT54WS clamps D38/D39 | Ignition-sense cavity at 24 V: PA2 reads 3.60 V (clamped), OK on every year |
| Switch inputs at cranking | **Fixed** | 22k/10k dividers | 12 V signal at 9 V cranking: 2.81 V at the MCU, above ST's tested 2.31 V |

**Still CHECK in `circuit_sim_full.py`:** ISO 16750-2 level II/III cranks (level II: +5V 3.91 V, below the TC4427 and
shifter rating; level III resets the ECU cleanly), the NB alternator field (M5), the GM-type CLT/IAT option, the
analog clamps' leakage when hot (N2), the 1989-93 and 1994-95 harness inputs that need a car (2L), N12 (ESR, since withdrawn; inherited
from FOME), the shunt clamp's 3.93 V peak, the LSU drive resistors above, and the 1989-93 TVS temperature above.

**Board checks on rev 0.8:**

| Check | Result |
|---|---|
| Schematic netlist against the design | 958 pads, 0 differences |
| DRC (`daughter_release.sh`) | 0 unconnected, 0 clearance errors. Courtyard overlaps 97 (rev 0.7: 42), from the new parts packed between existing ones; with every courtyard shrunk by 0.2 mm (about the part body) nothing overlaps |
| Copper rebuilt from geometry against the design (`board_copper.py`), all six boards | 0 opens, 0 shorts |
| Stacking | All 80 J1/J2 pads land on JD1/JD2 on every motherboard (the daughterboard's new strip overhangs free motherboard space) |
| Pin check (`check_pins.py`) | OK (LEDs now PD12 / PC8 / PC9 / PD15) |
| Firmware-in-the-loop, two chips, in CI (`sim.yaml`) | Pass: all six model years 0 FAIL, and the ECU + wideband run (flash, CAN, lambda) 0 FAIL. The first run failed on the NA years: Renode wires every port's pin n to EXTI line n, so the LEDs' new PC8/PC9 toggled the cam (PE8) and VSS (PE9) lines. Silicon selects port E for those lines; the platform now leaves PC8/PC9 off the EXTI (`firmware/sim/README.md`, Renode gaps) |

**How the board was re-routed.** The rev 0.7 copper was moved down 16 mm and kept (`route_eco.py`), and only the nets
around the changed parts were routed again. Three connections (two LED lines and the wideband MCU's green LED and SWD
data) were left with no path. They were closed by hand: a few short wideband nets ripped up and rerouted in a better
order (`hand_route_all.py`), and the comms and warning LEDs moved from PD13/PD14 to the free PC8/PC9, which the
firmware follows. `hand_route.py` now keeps 0.2 mm from non-plated holes (the Tag-Connect's), and `clean_dangling.py`
removes the stubs and stacked vias the rip-ups leave.

### Rev 0.9: layout only
J1 back on the daughterboard's top edge with the driver strip below it, and the daughterboard 16 mm lower, centred on
every motherboard (JD2, the lower standoffs and the AUX header moved with it). The circuit is rev 0.8's. Re-run on
the re-routed boards: `circuit_sim_full.py` 84 OK / 12 CHECK / 1 REF / 0 FAIL (same as rev 0.8; drivers 48 °C/W from
187 mm² effective drain copper and 34-42 thermal vias each, sequential injectors 109 °C at 85 °C ambient),
`board_checks.py` 1587 OK / 270 CHECK / 4 FAIL (the same four LSU-wire cases), copper rebuilt from geometry 0 opens /
0 shorts on all six boards, all 80 J1/J2 pads on JD1/JD2 at the new (14.5, 42.0) mm offset, schematic netlist 958
pads / 0 differences, DRC 0 unconnected / 0 clearance errors on every board, `check_pins.py` OK.

**JLCPCB guidelines (2026-11-03).** All six boards checked against JLCPCB's recommended minimum spacing per
package pair (`scripts/jlc_spacing.py`) and its published PCB capabilities (`scripts/jlc_fab_check.py`). Changes on
the daughterboard: 14 parts moved 0.03-0.5 mm (R144/R146, F2, RN1, U13, C2/C5, C34/C35/C66/C67, D30, and U106 with
C118/C122 away from U102; `scripts/nudge_part.py`, positions recorded in `placement.py`), nine nets around U106
re-routed by hand (`hand_route.py` now keeps a via hole 0.47 mm from any other hole), four GND stitching vias removed
beside J1 holes (`scripts/via_hole_gap.py`), and the silkscreen raised to 0.15 mm lines / 1.0 mm text on every board
(`scripts/silk_jlc.py`; KiCad's library outlines are 0.12 mm). Result: 0 pairs under JLC's spacing, 0 fab-capability
issues, on all six boards; DRC 0 unconnected / 0 clearance errors.

### 1989-93 motherboard rev 0.11: throttle position sensor on the stock plug
The 1989-93 manual cars have a two-contact throttle switch, not a sensor, so the firmware had no TPS on those cars
(rusEFI's idle controller falls back to open loop when the TPS reads as failed: `IdleController::determinePhase`).
Rev 0.10 added a separate 4-pin lead (J6); rev 0.11 replaces it with the stock-wiring conversion that rusEFI's
Hellen NA6 board (0R links from 1N to the sensor 5 V and from 2L to the TPS input, read from its KiCad files) and MRE48
use, after rusEFI forum reports that the switch plug carries the idle contact on 1N, ground on 2D and the full-throttle
contact on 2L.

That also showed a fault in every earlier revision: 1N was wired straight to the protected sensor 5 V (from the Hellen
pin map, which is that board's converted setting). If 1N is the idle contact, a car with the stock switch shorts the 5 V
to ground at every idle; the TLS115 survives (current-limited), but the 5 V for the air flow meter (2K), the CLT/IAT
pull-ups and the AUX header collapses. Rev 0.11 leaves 1N open unless R28 is fitted.

Links (0805): R28 1N to V5_EXT (not fitted), R29 2L to IN_AUX1 (fitted), R30 2L to IN_TPS (not fitted). Hand-routed into
the rev 0.9 copper at the board's 0.2 mm clearance (`hand_route.py`, `CL=0.22`; it can now join a net's existing copper,
`COPPER`), the 2L run to AUX1 cut for R29, two GND stitching vias beside the links removed; nothing else moved.
Re-checked: DRC 0 unconnected / 0 clearance errors, schematic netlist 219 pads / 0 differences, `jlc_spacing.py`
0 pairs, `jlc_fab_check.py` OK, `board_checks.py` 1590 OK / 264 CHECK / 4 FAIL (1989-93 faults 124 OK / 37 CHECK,
was 121 / 43: the 1N-to-ground cases no longer pull down the sensor 5 V; the four FAILs are the LSU-wire cases),
copper rebuilt from geometry matches the design, `check_pins.py` OK. Still to check on a car: which plug wire reaches
1N, 2L and 2D.

### External review (2026-11-12)
An outside review read the design scripts, the board firmware and the routed boards, and checked the firmware against
the pinned rusEFI. Each finding was re-checked against rusEFI's source, ST and TI documents, other boards and forum
measurements before acting on it. The emulation and the unit tests had passed the first two because they encoded the
same assumptions as the design.

**Fixed in firmware (no board change; the ordered boards are fine):**
- **1989-95 would stall when the key left START.** 1C is the starter (START) signal, live only while cranking (Link's
  MX5 pinout: "Start Signal"; rusEFI's Hellen NA6 leaves it unconnected), not ignition-on. The 1989-93 and 1994-95
  presets used it as ignition sense, and rusEFI cuts fuel and spark 0.2 s after that input drops below 6 V
  (`IgnitionController`, `LimpManager`). The presets no longer set it, so rusEFI uses the battery voltage from the
  key-switched main relay (1B). The emulation now models 1C as live only while cranking (`run_ecu.py`, `vign='start'`),
  and `sim_report.py` no longer expects ignition sense on 1C.
- **Fuel pump output on PC14 would not be driven.** PC14 is also the 32 kHz oscillator's input. rusEFI's F4
  `mcuconf.h` enables that oscillator; ChibiOS sets LSEON at every boot, waits up to about a second for a crystal this
  board doesn't have, and never clears the bit. ST: while LSEON is set the oscillator owns PC14/PC15 whatever the GPIO
  mode. (rusEFI's S105 board notes PC14 "did not work for blinking"; Prometheus and Subaru EG33 turn the LSE off.)
  New `firmware/board/mcuconf.h` turns it off for the firmware and the OpenBLT bootloader (both read it, checked in
  their dependency files), RTC from the LSI; board start-up also clears LSEON in case an older image left it set. The
  boot-time wait is gone too. **Check on the first board:** TunerStudio's fuel pump test pulls J1 pin 6 low.
- **Every Burn dropped all fifteen low-side outputs for up to 50 ms** (injectors, pump, the 2003-05 main relay): the
  board hook disabled the drivers for a configuration change and only re-enabled them at the next slow tick. They are
  now re-enabled as soon as rusEFI has re-applied its pins (`miataBoardOnConfigurationChange`), still never before the
  start-up delay or during a fatal error.
- **NB alternator (M5):** the open question was the wrong one; see [Open items](#open-items). The output now runs at
  250 Hz, as the stock ECU.

**Fixed in the parts order:** the daughterboard sockets were tin (Sullins PPTC201LFBN-RC) on gold-flash header pins
(PRPC040SAAN-RC). Tin against gold corrodes and frets under vibration, on the pins that carry crank, cam and injector
signals. The hand-fit list now has a one-piece gold 1×40 socket, **Würth 61304011821** (8.50 mm insulation height,
in stock at DigiKey; alternatives Samtec SSQ-140-01-G-S or two gold Sullins PPPC201LFBN-RC end to end). The LCSC socket
in the board BOMs (C124412) is already gold.

**Confirmed, for the next board revision** (status as of 2026-11-19; the list itself is as written at the time):
- **Done in rev 0.10.** **CEL behind the shared driver enable:** it can't light while the drivers are off, so not on a fatal error.
- **Done in rev 0.10.** **Battery sense** is after D7 and F1: reads 0.4-0.6 V low, varying with load and temperature (firmware note 6).
  Sense VBAT_IN directly, with its own clamp.
- **Done in rev 0.10.** **R120 (wideband battery sense)** sits at the wideband end of 153 mm of 0.25 mm VBAT_IN track; move it to J1 so the
  long track is high impedance.
- **Done (by rev 0.20).** **1989-93 motherboard:** all of 1B's current (logic and LSU heater) ran through 46 mm of 0.6 mm track (about a
  20 °C rise at the heater's 2.3 A cold peak). 1B is VBAT_IN, now 1.0-1.2 mm wide everywhere (2026-11-30).
- **Done in rev 0.10** (1.1 A fuse, 7 A inductor). **F1 / L1 (logic supply, 0.5 A):** the buck draws about 0.45 A at 8 V while cranking, and a polymer PTC holds much
  less when hot. A hot car with a weak crank could trip it. A 1206 PTC of about 1 A hold and a matching 1210 inductor
  fit the same pads (hand rework is possible on the ordered boards); otherwise hot-soak test.
- **Done in rev 0.10** (C71). **Buck input capacitors** C17/C18 are 7.5 / 4.6 mm from VIN; add 100 nF 50 V at the pins.
- **Open.** **Analog clamp leakage when hot** (N2): change the diode type rather than leave it as a check.
- **Wideband layout:** since rev 0.3 it is our own layout, not FOME's; consider the module layout as a block.
- **Done in rev 0.10** (J5-19 / J5-20; now J5-11 / J5-1). **CAN on the AUX header** (it only reaches the terminator), for dashes and gauges.
- **Modelled since rev 0.10** (`board_thermal.py`); still to measure. **Driver temperature:** the 48 °C/W estimate is per driver; eight DPAKs in one strip heat each other. Measure.
- **MAP accuracy:** MPX5700AP ±2.5 % of span is about ±18 kPa worst case against a 30 kPa idle reading; the
  MPX4250AP (same case and pinout, 20-250 kPa) is about ±3.5 kPa. Kept for now; it's a hand-fit part, so a per-order
  choice for naturally aspirated cars.

**Not a problem:** R8 = 10k sets the LMR14020 to about 2.18 MHz by TI's formula; fine.

### Base tune and closed-loop fuel (2026-11-12)
A check of what each year button actually loads found the 1999-2005 buttons starting from rusEFI's generic fuel and
ignition tables, with an empty VVT target table: rusEFI compiles its NB tables only for its own Hellen boards. The
1989-97 buttons already loaded rusEFI's Miata tables.

**Changed in firmware (no board change):**
- **1999-2005 load rusEFI's NB tables** (`firmware/board/miata_nb_tune.cpp`, copied unchanged from rusEFI's
  `mazda_miata_vvt.cpp` at the pinned commit, GPL-3.0): fuel, ignition, injector dead time, cranking fuel, idle
  curves, and on 2001-05 the VVT target table.
- **Closed-loop fuel from the wideband is on in a fresh tune**, all years: idle and cruise ±10 %, under load +10 % /
  −5 % (a wrong lean reading can't take much fuel out). Set in the fresh-tune defaults, not the boot-time overrides,
  so a tuner can switch it off and it stays off.

| Check | Result |
|---|---|
| Board unit tests (`test_miata_ecu.cpp`): table corner values per year, VVT target only on 2001-05, trim limits | 18 passed; end-to-end, 117 firmware functions across 6 years |
| Firmware builds with the new file (offline compile check) | Links; 669 kB |
| Firmware-in-the-loop, all six model years (`run_ecu.py`) | 0 FAIL, 370 checks OK, as before the change. On 1999-2005 the skipped-spark warning (9009) of the earlier runs no longer appears |
| OpenBLT bootloader builds with the board sources | Failed in CI on the first push: the bootloader compiles every board file without the engine include paths, and the new file's includes sat outside its `EFI_BOOTLOADER` guard. Fixed; the firmware image is byte-identical apart from the build time stamp. The offline compile check now builds the bootloader too, so this is caught before a push |

**Not checked, and can't be without a car:** whether the tables suit a given engine. They were made on other cars,
the 1994-97 years run a fuel table made on a 1.6, and nothing is tuned above about 100 kPa. See
[firmware/README.md, Base tune](firmware/README.md#base-tune).

## Rev 0.10: six layers, injector clamps, card socket, two more inputs (2026-11-13)

Daughterboard rev 0.10 keeps the 125 × 76 mm outline and the J1/J2 pinout and goes from four copper layers to six.
Motherboards: 1989-95 rev 0.13 (one board for 1989-93 and 1994-95, set by jumpers), 1996-97, 1999-2000 and 2001-05
rev 0.9 (rev 0.12 / 0.8 until 2026-11-14, when the wideband connector was corrected: see
[Motherboards](#motherboards-rev-013--09)). Nothing has been built; everything below is reading, calculation and simulation.

What is new on the daughterboard:
- **Injector turn-off clamp, one per injector:** a fast diode (ES1D) from the driver's drain to a 16 V TVS that
  returns to the battery input. The injector's energy no longer goes through the driver's own clamp.
- **220 Ω in series with each of the eight low-side driver inputs** (ST's rating, see A1 below).
- **microSD socket** (Molex 47219-2001, hinged) on SPI2, for rusEFI's logging.
- **Two more inputs** on J2-24 / J2-25, the pins of the spare UART: flex-fuel sensor frequency (PC6) and nitrous arm
  switch (PC7), each 10 kΩ in series, filtered and clamped to 3.3 V.
- Check-engine lamp driven from its processor pin directly, not through the shared driver enable; battery voltage
  sensed at the battery input; logic-supply fuse 1.1 A and a matching inductor; 100 nF at the buck converter's input.

### The design's sources, read again
Before the layout, every figure the board relies on was checked against the maker's own document, and what could not be
checked is listed as such: [`research/rev0.10_design_audit.md`](research/rev0.10_design_audit.md). Findings that
changed the design:

| # | Finding | Action |
|---|---|---|
| A1 | The VND7NV04 drivers need at least 150 Ω in series with their input (ST, absolute maximum ratings); the board had none. **This applies to the ordered rev 0.9 boards** | 220 Ω per input. Rev 0.9 boards: see [below](#the-ordered-rev-09-boards) |
| A2 | The drivers' clamp starts to conduct at 36 V, not 40 V | The new clamp is sized against 36 V |
| A3 | Injector inductance is not known. 8 mH was assumed; a published fit for a similar injector gives 20 mH | Everything is sized for 20 mH. Measure an injector |
| A4 | A TVS to ground under 36 V conducts whenever the supply is above it (load dump), through the injectors | The clamp returns to the battery input: no DC path at any supply voltage, and 40 % less heat |
| A5 | The card socket first chosen was a push-pull type (friction only) | Hinged socket |
| A6 | SD cards want pull-ups on every line but the clock, in SPI mode too | 47 kΩ on all five |
| A7 | Logic fuse and inductor too small (0.5 A), as the external review said | 1.1 A fuse, 7 A inductor |
| A8 | Two parts first named could not be ordered reliably | Parts with stock named |
| A9 | The card socket is rated -20 to +85 °C | Stated as a limit; the engine does not depend on the card |
| A10 | Inner layers have less than half the copper of the outer ones | Current-carrying nets stay on the outer layers; new check, see [below](#track-width-against-current-layer-by-layer) |

Checked and found right: all 79 connected processor pads against ST's own pin data file (`firmware/tools/check_mcu_pins.py`,
with one EXTI line per interrupt input), the wideband processor's pins, and the datasheet figures of the drivers, the
regulators and the level shifters. The audit lists each with its source.

### Injector clamp
`firmware/tools/sim_inj_clamp.py` (ngspice) compares the driver's own clamp, a TVS to ground and the new clamp, from
5 to 20 mH. At 20 mH and 14.4 V:

| | Driver's own clamp (rev 0.9) | New clamp (rev 0.10) |
|---|---|---|
| Heat in the ECU per shot | 15.3 mJ | 8.8 mJ |
| Peak at the driver | 42.7 V | 31.9 V |
| Current down to 35 % | 0.41 ms | 0.57 ms |
| At 7200 rpm, sequential | 0.92 W in each driver | 0.50 W in each TVS |

- **The injector closes later:** the current takes about 0.16 ms longer to fall. The tune's injector dead time needs
  checking on the car.
- **Worst case** (TVS at the top of its range and hot, driver clamp at its 36 V minimum, 15.5 V supply): peak 35.7 V,
  nothing in the driver.
- **Faults:** TVS or diode open, the driver's own clamp takes over as in rev 0.9. TVS shorted, the injector closes
  slowly (1.6 ms). Diode shorted, the driver goes into current limit and that injector stays shut.
- **Supply held at 40-45 V** (an unsuppressed load dump): the drivers' own clamps conduct through the injectors for
  as long as it lasts, as in rev 0.9. The design still assumes the car limits a dump to about 35 V.
- **1989-93 (two injectors per wire):** since 2026-11-15 one driver and its clamp work each wire, and that clamp
  takes both injectors' energy at every opening: 2.0 W at 7200 rpm
  ([1989-93: one driver per injector wire](#1989-93-one-driver-per-injector-wire-2026-11-15)). Until then, and
  still with shunts on PAIR, two drivers and two clamps sit in parallel on each wire. Each injector fires
  once per revolution, so each TVS takes 1.0 W at 7200 rpm if the two share. They need not: with one TVS at the
  bottom of its breakdown range and the other at the top, the low one takes all of it, 2.0 W, and does not hand any
  over until it runs about 100 °C hotter than the other. A 185 °C part (Vishay TPSMC16A) was named for that reason.
  JLCPCB does not stock it, so since 2026-11-15 the fitted part is a 150 °C one, and what that covers on the paired
  wiring is stated under [Clamp TVS: what JLCPCB stocks](#clamp-tvs-what-jlcpcb-stocks-2026-11-15).

### Board temperature
Up to rev 0.9 each hot part was estimated on its own, from its copper area and a single-sided datasheet curve. That
leaves out the planes, the other layers and the neighbours. `firmware/tools/board_thermal.py` now models the board:
every copper layer rasterised from the board file, the laminate and every via between them, each part's loss fed in
at its pads, both faces cooled at 10 W/m²K. Two variants bracket the answer: without the 80 header pins as a heat
path (pessimistic), and with them leading into the motherboard (an estimate). Its self-test gives 54 °C/W for a DPAK-size
source on one square inch of copper, where datasheets quote 40-50 °C/W (as recalled, not re-read), so the model
errs warm if anything.

Rise above the air around the board, sustained 7200 rpm, 20 mH injectors (without pins / with pins). Re-run on the
rev 0.11 board, whose tab vias sit in the tab copper around the driver tabs instead of in the tab pads: the
1989-93 cases are 1-2 °C warmer at the drivers and 1 °C at the clamps than on rev 0.10, the rest unchanged.

| | Board, mean | Injector drivers | Clamp TVSs | Processor |
|---|---|---|---|---|
| Sequential (1994-2005), 5.9 W | 31 / 23 °C | 41 / 30 °C | 52 / 43 °C | 40 / 32 °C |
| 1989-93 as set up since 2026-11-15: one driver per wire, batch, 8.6 W | 46 / 34 °C | 73 / 56 °C | 117 / 104 °C | 56 / 45 °C |
| 1989-93, one driver per wire, sequential mode (one opening per cycle), 6.5 W | 34 / 25 °C | 55 / 42 °C | 72 / 62 °C | 43 / 35 °C |
| 1989-93 with shunts on PAIR (until 2026-11-15), clamps sharing, 8.0 W | 43 / 31 °C | 58 / 43 °C | 84 / 72 °C | 52 / 42 °C |
| 1989-93 with shunts on PAIR, one clamp of each pair taking all | 43 / 31 °C | 60 / 45 °C | 112 / 100 °C | 54 / 43 °C |

**Rev 0.13, soldered flat (2026-11-20).** The castellated module has no header pins and no free bottom face: it lies
0.1 mm over the motherboard. `board_thermal.py --flat <motherboard>` puts the motherboard's real copper under the module
in the model, two more layers below a 0.1 mm air gap, each castellation soldered to its land; it leaves out the
motherboard beyond the module's outline, so it errs warm. On the 1996-97 and 1989-95 motherboards alike (rise above
the air, pads / junction):

| | Board, mean | Injector drivers | Clamp TVSs | Processor |
|---|---|---|---|---|
| Sequential (1994-2005), 5.9 W | 35 °C | 41-43 / 42-43 °C | 45-47 / 52-54 °C | 36 / 43 °C |
| 1989-93, one driver per wire, batch, 8.6 W | 51 °C | 72-74 / 73-75 °C | 84-89 / 114-119 °C | 54 / 61 °C |
| 1989-93, one driver per wire, sequential mode, 6.5 W | 39 °C | 54-56 / 56-57 °C | 56-59 / 71-74 °C | 40 / 47 °C |

That is the old "without pins" column plus 1-5 °C (the module is also 5.5 mm narrower and lost its 40 edge stitching
vias), and none of the 9-13 °C the pins were estimated to take away. The motherboard's bottom face takes over from
the module's: had the gap insulated (`--hbot 0`), every rise would about double. The limits move accordingly: the
processor (105 °C junction) holds to about 62 °C air in sequential years and 44 °C on a stock-wired 1989-93 car; the
clamp TVSs (150 °C) to 96 °C air in sequential years and **31 °C** on a stock-wired 1989-93 car in batch mode (was
33-46 °C) and 76 °C in sequential mode (one opening per cycle; was 78-88 °C): on those cars, run sequential mode for
sustained high load.
**Unchecked:** measure the module on a motherboard in its case at load before relying on these figures.

**The current boards (2026-12-24).** The same model on daughterboard rev 0.16 soldered to motherboard 1989-95 rev 0.27 and to 1996-97
rev 0.22 gives the rev 0.13 table again, within 1 °C, on both. The 1999-2000 and 2001-05 boards were not run. Air around the board at
which a part reaches its rating:

| | Clamp TVS, 150 °C: 20 mH, 7200 rpm | 20 mH, 5000 rpm | 8 mH, 7200 rpm | Processor, 105 °C: 20 mH, 7200 rpm | 8 mH, 7200 rpm |
|---|---|---|---|---|---|
| Sequential (1994-2005, or one wire per injector) | 96 °C | 106 °C | 115 °C | 62 °C | 70 °C |
| 1989-93, one driver per wire, batch (as the year button sets it) | **31 °C** | 59 °C | 85 °C | 44 °C | 61 °C |
| 1989-93, one driver per wire, sequential mode | 76 °C | 90 °C | 103 °C | 58 °C | 67 °C |

**Rev 0.17, four layers (2026-12-28).** The drain and clamp copper is on two layers instead of four. Same model, soldered to motherboard 1989-95 rev
0.27; air around the board at which a part reaches its rating (this table replaces the one above for rev 0.17):

| | Clamp TVS, 150 °C: 20 mH, 7200 rpm | 20 mH, 5000 rpm | 8 mH, 7200 rpm | Processor, 105 °C: 20 mH, 7200 rpm | 8 mH, 7200 rpm |
|---|---|---|---|---|---|
| Sequential (1994-2005, or one wire per injector) | 93 °C | 104 °C | 114 °C | 62 °C | 70 °C |
| 1989-93, one driver per wire, batch (as the year button sets it) | **25 °C** | 54 °C | 82 °C | 43 °C | 61 °C |
| 1989-93, one driver per wire, sequential mode | 73 °C | 87 °C | 102 °C | 58 °C | 66 °C |

What that means (rev 0.11 figures, of the socketed module; for the current one use the table above):
- **The board as a whole warms by 23-46 °C at sustained high rpm.** The earlier, per-part estimates missed this. It
  matters most for the processor: the STM32F407VGT6 (like its alternate, the STM32F405VGT6) is the 85 °C grade (suffix 6: −40 to 85 °C ambient, 105 °C
  junction; suffix 7: −40 to 105 °C ambient, 125 °C junction, per ST's ordering information and ST's own forum). It is inside that up to about 65-73 °C air in sequential years and 49-60 °C on a stock-wired 1989-93 car. The
  STM32F407VGT7 (125 °C junction) fits the same pads and was in stock at LCSC on 2026-11-13 at about five times the price.
  Decided 2026-11-15: the standard grade stays, as on most other boards read (corrected 2027-01-01: Hellen's 1996-97 and 1999-2000 boards use suffix 7)
  ([research/other_miata_pnp_boards.md](research/other_miata_pnp_boards.md)).
- **Clamp TVSs** (150 °C since 2026-11-15): inside their rating to 98-107 °C air on sequential cars. On a
  stock-wired 1989-93 car, one driver per wire: to 33-46 °C in batch mode and 78-88 °C in sequential mode. With
  shunts on PAIR: to 66-78 °C when the two clamps on a wire share, and to 38-50 °C in the worst pairing. The
  185 °C part named first would add 35 °C to each figure; it cannot be bought at JLCPCB.
- **Drivers** (150 °C shutdown): 90 °C air or more, except with one driver per wire in batch mode: 77-94 °C.
- **With 8 mH injectors** (run on rev 0.10) the clamps take 0.8 W in total instead of 2.0 W (sequential). The processor is then 26-32 °C
  above the air in sequential years and 33-40 °C on a stock-wired 1989-93 car, and that car's hottest clamp 53-62 °C
  (inside a 150 °C rating to 88-97 °C air).
- "Air around the board" is the air inside the ECU case, which is warmer than the cabin.

Decided against (2026-11-15): moving the 1989-93 clamp heat to the motherboard (a diode and two TVSs per injector
wire there). It would take about 4 W off the daughterboard on those cars, for six parts and a re-route of that
motherboard. No other plug-in ECU read does it. The answer others give for the paired wiring is one wire per
injector, which the 1989-95 motherboard already supports and which removes the extra heat at its source: the steps
are in [INSTALL.md](INSTALL.md#one-wire-per-injector-on-a-199093-car-optional).

`circuit_sim_full.py` takes its driver and clamp temperatures from this model (the pessimistic variant).

### Track width against current, layer by layer
JLCPCB's standard six-layer board has 35 µm copper outside and 15.2 µm inside (read from its help pages), so a width
that was right on the four-layer board's outer layers is not right inside. The first six-layer routing put the 1.1 A
logic supply through 0.8 mm of inner track: 47 °C rise by IPC-2221. Since then:
- the router keeps the injector, valve, logic-supply and USB-supply nets on the outer layers, and routes the trunks
  of the battery input and of +5 V first, on the outer layers;
- `scripts/track_current.py` solves each such net as a resistor network (segments, vias, pads, pours) with its real
  loads and judges every piece of track against its own layer's thickness. It runs in the release script.

Released board: 34 nets, 41 load cases, 0 FAIL, 0 CHECK, worst rise 7.2 °C. The most an inner layer carries is 0.57 A:
the clamp return on the battery-input net, in 1.0 mm (`boards/daughter/fab/track_current.txt`).

### Layout
- **Stack:** F.Cu signal, In1 ground plane, In2 and In3 signal (crossing directions), In4 +3V3 plane, B.Cu signal.
  0.2 mm tracks, 0.15 mm clearance, 0.6 / 0.3 mm through vias, as before.
- **Every rev 0.9 part keeps its place** except the parts the new ones displaced (U14, F1, L1, the LED column, the debug
  pads J3 and the two input clamps D36/D37 with their resistors). The room came from the two extra signal layers, not from a new floor plan.
- **Routed from scratch** by `scripts/daughter_make.sh`: `route.py` in its six-layer mode, then a new finisher,
  `scripts/finish_route.py`. The grid router gives up on a pad it cannot reach on its 0.25 mm grid; the finisher works
  on the exact copper on a 0.05 mm grid, on all four signal layers, and joined every connection the router left
  (four on this board: HALL1, LED_RUN, SD_MISO and WB_PROG_TX). It also removes tracks the grid router left closer than the clearance (one: AN_AUX3 beside two diode pads, the spot that needed a hand fix in every revision since 0.5) and gives every ground
  and 3.3 V pad that nothing ties to its plane a via (none was needed on the released board: the router's own repair had placed them).
- **A bug found on the way:** the router's reserved area under the processor had been 16 mm too high since rev 0.8.
  Revisions 0.8 and 0.9 were routed as changes to older copper, which hid it; a from-scratch run could not reach
  the processor's supply pins until it was fixed.
- **Checks on the released board:** DRC 0 unconnected, 0 clearance errors; schematic against board 1024 pads, 0
  differences; 0 part pairs under JLCPCB's spacing; fabrication limits met; `board_checks.py` 1606 OK / 263 CHECK / 4 FAIL (the four FAILs
  are the known LSU-wire shorts, unchanged since rev 0.8); `circuit_sim_full.py` 93 OK / 11 CHECK / 1 REF / 0 FAIL.

### Firmware
One firmware serves rev 0.9 and rev 0.10 boards: the new pins are simply not connected on a rev 0.9 board.
- microSD on SPI2 (PB10, PB14, PB15, chip select PD13), logging on in a fresh tune.
- Flex sensor input PC6 and nitrous arm PC7 are defined and left unassigned / disabled until set up in TunerStudio.
- The check-engine lamp now lights on a fatal error (it sits outside the driver enable on rev 0.10).
- 1989-95: no tach output by default (the tach cavity question, see [Pinouts](#pinouts-findings)).
- Board tests: 18 pass in rusEFI's unit-test build; the firmware and bootloader compile and link;
  `check_pins.py` 41 defines / 39 connector entries; `sim_report.py` 115 firmware functions across six model-year
  settings reach the right harness cavities.

**Full-firmware emulation, run again 2026-11-14** (`sim.yaml` on GitHub: the firmware as rusEFI's own board build
makes it from this branch, on Renode):
- **As the bench stood** (run 43607389480): six model years 0 FAIL, 370 checks OK, the same count as before rev 0.10;
  ECU + wideband (a blank wideband processor flashed through the serial bootloader, CAN, lambda at 0.85 / 1.0 / 1.2)
  0 FAIL, 12 OK.
- **With the bench brought up to the rev 0.10 board** (run 43613618562). `run_ecu.py --board 0.10` puts the battery
  sense at the battery input, and each year has four new checks: the card socket's pins as the tune holds them
  (PB10, PB14, PB15, PD13 on SPI2), those three pins in alternate function 5 in the port registers, PD13 an output
  and high at the end of the run, and the flex input unassigned.

  | Bench | Model years | Battery reading for 12.4 V at the pin | ECU + wideband |
  |---|---|---|---|
  | Daughterboard rev 0.10 | six, 0 FAIL, 394 checks OK | 12.40 V | 0 FAIL, 12 OK |
  | Daughterboard rev 0.9 (the ordered boards), same firmware | six, 0 FAIL, 394 checks OK | 12.05 V | (run on the rev 0.10 bench) |

- **What the card check shows:** with no card model the firmware selects the card once a second, ten times, then
  stops and leaves the chip select high; the SPI pins are set up as designed. A card's data is not emulated, and
  the flex and nitrous inputs ship unassigned, so nothing in the run drives them.
- The eight CHECK rows (fuel demand against the injection window at 6500 rpm on the two 1989-95 settings) are as
  before.

### Motherboards rev 0.13 / 0.9
- **Wideband connector, corrected 2026-11-14:** J2 is a JST PUD side-entry header (S08B-PUDSS-1: two rows of four at
  2.0 mm) for AEM's X-Series sensor harness 30-3427. The first boards of this set (rev 0.12 / 0.8, never ordered)
  carried a Molex Micro-Fit 3.0 2 × 4, a guess, and wrong. AEM's instructions for the 30-0300 gauge say, in both
  editions (document 10-0300 of 2017 and 10-0400 of 2022): "Replacement pins are JST P/N SPUD-001T-P0.5 terminals for
  22-26 AWG wire". That terminal is the contact of JST's PUD series (housing PUDP-08V-S for eight circuits), which
  also has the ten-circuit housing of the gauge's other connector; a Micro-Fit header would not have taken the plug.
  The pin functions are as read on 2026-11-13 (1 trim, 2 heater −, 3 common, 5 pump current, 6 sense, 8 heater +),
  and each pin's wire colour is printed beside the connector. PUD contacts are rated 3 A and −25 to +85 °C.
  **Checked against a photograph (2026-11-15):** a product photo of the harness's gauge-end plug, sent by the owner,
  shows a natural-colour housing with two rows of four cavities and a lock lever on top, the cavities about one wire
  width apart: a JST PUDP-08V-S, not a 3 mm Micro-Fit. Six cavities hold terminals and two are empty. Seen from the
  mating face with the lock up, the empty ones are the left end of the lock-side row and the third from the left of
  the other row. With AEM's table (pins 4 and 7 unused) only one numbering gives that pattern: odd pins in the
  lock-side row, 7-5-3-1 from the left, and 8-6-4-2 below. That is JST's numbering as KiCad's footprints for this
  series have it, and the one the board uses; a 1-4 / 5-8 numbering, or the same numbering started from the other
  end, would put the empty cavities elsewhere. The wires agree: red, green and orange leave the lock-side row,
  brown, black and white the other.
  **Still not done:** a real harness plugged into a board, and the footprint's pad numbers are taken from KiCad's
  library, not checked against JST's drawing. With a harness in hand: hold the plug with the lock up and look where
  the wires go in. Top row, left to right: green, orange, red, empty. Bottom row: white, empty, black, brown.
- **A fault in the motherboard router, found while re-routing:** it raises the search limit for its long runs above
  the daughterboard's, and did so by position in the search function's argument list. The six-layer work added an
  argument after it, so the limit silently stayed at the daughterboard's value: three to seven nets failed on the two
  fuller boards and the retries did not recover them. It now sets the limit by name and stops if that did not take.
  All four boards then routed with no failed nets (8 to 21 minutes each).
- **Add-on header:** 2 × 10, for a ribbon cable: spare outputs, flex-fuel input with its 12 V and ground, nitrous arm,
  CAN, boost valve with a fused 12 V and a freewheel diode.
- **1989-95:** one board; jumpers select batch or sequential injection, the tach direction, and the pins that differ
  between 1989-93 and 1994-95. D3/D4 (the rev 0.9 injector clamps to ground) are not fitted with a rev 0.10
  daughterboard.
- **Ground:** on the 2001-05 board the injector and PCM ground pins 3A/3B had ended up joined to the ground pours only
  through the daughterboard; `scripts/mb_gnd_islands.py` now ties any such island on the board itself, and runs in
  the release. After the re-route the 2001-05 board has 15 pad faces on a single thermal spoke (DRC warnings; every
  pad is connected), most of them the daughterboard ground pins of JD1; a spoke is a 0.25 mm neck and carries their
  share of the return current without warming.
- All four (rev 0.13 / 0.9): schematic against board 0 differences (198 to 236 pads each), 0 unconnected, 0 part
  pairs under JLCPCB's spacing; DRC at the earlier baseline (the USB-C holes, thermal spokes), plus two warnings per
  board where J2's printed outline runs to the board edge. Heater tracks 1.0 mm on both layers.
  `board_checks.py` on the new boards: 1606 OK / 263 CHECK / 4 FAIL, as before; `circuit_sim_full.py` 93 OK / 11
  CHECK / 1 REF / 0 FAIL.

### Motherboards rev 0.16 / 0.12: lands for the castellated module (2026-11-20)
The four motherboards keep their rev 0.15 / 0.11 placement and copper except where the castellated module needs a
change: JD1 / JD2 become rows of SMD lands, the standoff holes go, and the parts that sat under the module move out
(`scripts/castellate_mb.sh`; the steps are listed at its top). What was checked on the finished boards:

| Check | 1989-95 | 1996-97 | 1999-2000 | 2001-05 |
|---|---|---|---|---|
| Pads whose net changed, against rev 0.15 / 0.11 (HD1-HD4 removed) | 0 | 0 | 0 | 0 |
| KiCad DRC errors / unconnected items | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Starved thermal reliefs (not counted as errors; rev 0.15 / 0.11 had) | 1 (9) | 3 (10) | 2 (7) | 2 (17) |
| Dangling tracks or vias | 0 | 0 | 0 | 0 |
| `jlc_fab_check.py` (no via in or within 0.1 mm of an SMD pad, edge) | OK | OK | OK | OK |

- **Bottom-copper tracks to the lands.** The lands are top copper only, so each track that met a socket pin on the
  bottom copper now ends at a via beside its land (`via_lands.py`), outside the land's solder mask opening.
- **Track widths.** Every re-routed join is at the board's rules (0.25 mm track, 0.2 mm clearance) or at its net's
  own width. A net is narrower than before only where it carries a few milliamps: on 1999-2000 the 12 V feed to the
  switch pull-ups R21 / R22 (0.25 mm, 11.6 mm; the fuses and the module's supply pins stay on the wide copper), and on
  2001-05 the tach output's two short joins (0.3 mm). The wideband heater's return, which ran along the old JD2 row,
  takes a new 1.0 mm way to it (96.7-104.3 mm).
- **Vias.** Each board's smallest via is now 0.5 mm with a 0.3 mm hole (the rule was 0.6 mm), used only where a
  0.6 mm one does not fit: the tach output's via between JD1 lands 11 and 12 on 2001-05 and two ground stitching
  vias. Vias stay tented under the module.
- **Rev 0.17 / 0.13, the same day:** J5's pin names on the silkscreen (`scripts/j5_labels.py`, checked against the
  nets on J5's pads); five ground stitching vias under the names moved 0.5-1.2 mm sideways. DRC and `jlc_fab_check.py`
  as above, silkscreen overlaps as before.
- **Rev 0.18 / 0.14, the same day:** the names move to both sides of J5, each next to its own row, with pin numbers
  1 / 2 and 19 / 20 at the shroud's ends (`scripts/j5_mb.sh`). R35 / R36 moved left of J5; the tracks round their
  old and new places and every via under a name were ripped and joined again by `finish_route.py`, which now takes
  a no-via file (`NOVIA`, written by `scripts/j5_clear.py` from the names' outlines). `j5_clear.py --check`: no via
  under a name on any board. KiCad DRC: no errors other than starved thermals (1 / 2 / 1 / 2; rev 0.16 / 0.12 had 1 / 3 / 2 / 2), nothing
  unconnected; silkscreen overlaps as at rev 0.16 / 0.12 (3 / 8 / 8 / 6); `jlc_fab_check.py` OK. 1999-2000's main
  relay output to J5 pin 5 takes a new 0.5 mm way (the old one ran under the RELAY name).
- **1989-95:** the tab pours of the injector clamps D3 / D4 stayed under the module when the clamps moved out, with
  nothing joined to them. They are gone; the clamps are not fitted with a rev 0.10 or later daughterboard.

### Verification run of 2026-12-21

Desk work only, at commit 7ea0412: daughterboard rev 0.15, motherboards rev 0.24 / 0.20 / 0.21 / 0.21. Nothing on the boards or in
the firmware was changed, and nothing found was fixed. Two commits landed while the run was going; neither touches a file under
test (94084ba, a note in TODO.md; fca415c, pictures and the viewer script).

- **How it was done.** The run followed [verification/README.md](verification/README.md). The tools ran once, under KiCad 9.0.9
  (`scripts/verify_tools.sh`). Five tracks then worked every point of their file, reading the makers' datasheets for the parts
  actually fitted. Every `FAIL`, and every `PASS` on a "check first" point, was then checked two more times, independently: a
  second, fresh check whose task was to refute it from the files and the datasheets, and the coordinator's own check of what was
  left.
- **The tools:** 44 checks exit 0 on all five boards: schematic against design 0 mismatches (1024 / 235 / 200 / 209 / 217 pads),
  KiCad DRC 0 errors and nothing unconnected, hole gaps, the board maker's spacing and fabrication rules, silkscreen and ground
  islands clean, pin checks OK, 409 part numbers 0 mismatches, daughterboard track currents 0 FAIL. The fault simulator exits 1
  with 1598 OK / 265 CHECK / 8 FAIL, as before (TOOL-03, WB-09). The repository was unchanged by the tools. As in the review
  above, no SPICE simulation, thermal model, unit test, emulation or firmware build was run, so nothing here is a result of those
  for the current boards.
- **States.** Before: 333 points, 316 OPEN, 17 FAIL. After: **351 points** (the tracks added 18): **50 FAIL, 29 PASS, 144 BENCH,
  66 CAR, 62 OPEN,** none ACCEPTED. None has been tested on hardware; the 210 BENCH and CAR points each now say what to measure
  and what result passes.

  | Track | Points | OPEN | PASS | FAIL | BENCH | CAR |
  |---|---|---|---|---|---|---|
  | 1: power, outputs, ignition | 79 | 15 | 7 | 4 | 39 | 14 |
  | 2: inputs, wideband | 67 | 10 | 3 | 6 | 30 | 18 |
  | 3: processor, firmware | 53 | 7 | 7 | 5 | 24 | 10 |
  | 4: motherboards, assembly, mechanical, thermal | 86 | 14 | 7 | 5 | 40 | 20 |
  | 5: tools, documents, sourcing, built boards | 66 | 16 | 5 | 30 | 11 | 4 |
  | **All** | 351 | 62 | 29 | 50 | 144 | 66 |

- **The three checks.** The tracks rated 52 points FAIL (the 17 already known and 35 new) and four "check first" points PASS. The
  second check upheld 32 of the 52 as written, upheld 19 with a correction (a wrong detail, number or scope, now written into each
  State line) and refuted one. It upheld all four PASSes. The coordinator's check agreed and changed two states: **MB-04**
  (harness headers "unavailable") is PASS: TE lists all three as Active and distributors hold stock; **PWR-18** (Q20 at 1.22 W) is
  BENCH: the figure is above the published ratings for single-sided boards, but that the part overheats on this board, in a fault
  that R108 ends, is not shown. **WB-27** (the AEM harness's wire gauge) is PASS: AEM answered on the day (22 AWG; 5 A inline fuse
  recommended; typically 3 A at most, in the heat cycle).
- **New FAILs on the current boards and firmware, each upheld three times:**
  - **IGN-01** An ignition pin that rusEFI releases while running (pin set to none, pin or mode changed) goes to input with
    pull-up and is not parked: against RN1 (10k) the line can sit at up to 0.86 V, above the 0.8 V both the TC4427A and the
    74HCT04 guarantee as low. A coil output could then stay on until the next restart. The fifteen low-side lines are parked; the
    four ignition lines are not.
  - **INP-01** (with PWR-01, known) V5_EXT also feeds the temperature sensors' bias, the flex pull-up, J5-4 and the NB alternator
    pull-up, so any of those wires shorted to ground stops the engine through the trigger pull-ups.
  - **WB-04, WB-05** J2's contacts are rated 3 A; F1 holds 5 A (3.32 A at 60 C) and only trips for certain at 10 A; the heater
    switch limits at 12 to 24 A and sits on the low side, so it protects only itself. AEM fuses the same harness with 5 A and
    gives 3 A as the heat-up peak.
  - **WB-09** (with WB-03, known) A trim or pump wire shorted to battery puts 2.3 W into R108 (0.25 W) and 0.57 W into R110. The
    record calls the resistors sacrificial; nobody has decided to keep it that way.
  - **MCU-05** The same bare pads as WB-24 (known): J102 on the module's underside lies over motherboard ground copper on all four
    boards.
  - **MCU-11** After a firmware update that changes the settings layout, a first Burn cut off by key-off brings any car back with
    the 1989-93 default tune (rusEFI returns the first copy's error when the second copy is merely of the old version).
  - **OUT-26** The purge solenoid (1989-95), the pressure-regulator solenoid (1994-95) and the VICS solenoid (1999-2000) are wired
    to drivers that no firmware preset uses.
  - **THM-03** The level shifters U11 / U12, the clamp reference U15 and the wideband processor U102 are rated to 85 C and are not
    in the thermal report. By the last recorded model they reach 85 C at about 50 C case air (34 C on a 1989-93 car in batch mode
    at sustained high load), below the limit the record gives for the main processor.
  - **ASM-08** The order notes name no surface finish. The module can be ENIG or OSP at JLCPCB (no HASL at six layers); OSP would
    be wrong for castellations soldered in a second heat cycle.
  - **ASM-23** The USB-C socket's locating holes are 0.194 mm from its own ground pads: 0.056 mm under the board's rule, 0.006 mm
    under JLCPCB's figure for tracks. KiCad's library footprint, unchanged.
  - **FW-23, FW-02** No firmware release or tuning definition is published; the whole-firmware emulation has no recorded run since
    2026-11-14 and would fail on its own air-temperature assertion (INV-05).
- **New FAILs on the boards ordered in November** (rev 0.9 module; all three were already in TODO.md and the bring-up notes):
  **NOV-01** R110 is 0.62 ohm instead of 62 ohm; **NOV-02** R21 / R22 are not fitted while the firmware reads the A/C and clutch
  inputs active low; **NOV-03** the injector and valve drivers' inputs have no series resistor (ST asks for at least 150 ohm).
- **New FAILs in sourcing:** **SRC-01** the MAP sensor MPX5700AP is marked "not recommended for new designs" by its maker and the
  boards take no other; **SRC-02** the harness headers are current parts, but LCSC holds few and two self-order lists do not give
  the LCSC number that exists.
- **New FAILs in documents and tools:** **MB-37** the 1989-95 pin table still names the jumpers JP1 to JP4 (0 ohm links R38 to R42
  since rev 0.19); **MCU-24, DOC-07, DOC-10** old part names and an old comment in the sources (ULN2003, SN65HVD230, TCAN1042, the
  nitrous relay on J5-18); **DOC-09** ORDERING.md still lists three things as missing that the boards now have (the alternator and
  tach pull-ups, pin 1B's 1.2 mm track); **DOC-12** the records say 18 unit tests and ask for a run that CI made on 2026-12-12 (19
  passed, INV-06); **SRC-07** the costed parts lists are a revision behind; **SAFE-01** the safety table rates the sensor 5 V
  short OK and has no row for a 3 to 10 A heater fault; **INV-08** documents disagree on what is released and tested; **TOOL-03**
  the fault simulator always exits 1 (four of its eight FAILs are its own misreading of J2); **TOOL-08** it models the NB
  alternator wire as a 4 ohm field; **TOOL-21** the firmware workflow has failed since 2026-11-24, most likely because the
  wideband image carries its build date, so a rebuild cannot match byte for byte; **TOOL-22** the placement check reports three
  turned parts on the module (J1, J2, J102) while README says none; **INV-04** no automatic check runs when a board changes;
  **INV-09** leftovers in the tools, and the release scripts leave out the part-number and silkscreen checks.
- **Check-first points now PASS,** each upheld three times: **PWR-15** and **PWR-16** (the +3V3 clamp's TL431AIDBZR and BCP53-16
  are wired as their makers' sheets number the pins: TI SLVS543S Table 5-1, NXP BCP53 Rev. 9 Table 3) and **FW-01** (rusEFI's own
  Miata presets are compiled only for Hellen boards, so nothing assigns pins after the board's own set-up). The other PASSes are
  PWR-04, PWR-17, PWR-27, OUT-15, OUT-30, INP-14, INP-28, MCU-04, MCU-08, MCU-15, FW-09, FW-11, FW-15, MB-23, MB-27, ASM-14,
  ASM-16, ASM-17, ASM-18, DOC-08, DOC-11, SRC-03, SRC-08 and INV-06, with their evidence in the track files.
- **Points the tracks added** (18): PWR-34, OUT-33, OUT-34, IGN-11, INP-34, WB-31, WB-32, WB-33, MCU-24, MCU-25, FW-28, MB-37,
  ASM-24, THM-11, TOOL-21, TOOL-22, DOC-12, SRC-10. Their text and states are in the track files.
- **Not checked.** Nothing on hardware. No simulation, thermal model, unit test, emulation or build (see the review above for
  why). From datasheets: the DC-bias curves of the 10 uF and 1 uF capacitors, the inductor's land pattern (the maker's sheet is a
  scanned catalogue), the 3.3 V regulator's stability plot, the ZXMS6004FF's pin names (a drawing; its land pattern was checked),
  Bosch's data for the LSU 4.9 heater, and the car makers' data for the harness terminals, igniters and coils. The cause given for
  TOOL-21 was read from the source, not proved by a rebuild.
- **What happens next.** Fixing is a separate step: every confirmed problem has gone to the owner in one review list, to be
  decided point by point.

### Review of everything that could be wrong, and the checklist (2026-12-21)

Desk work only, at commit 7673a5a: daughterboard rev 0.15, motherboards rev 0.24 / 0.20 / 0.21 / 0.21. Nothing on the boards or in
the firmware was changed.

- **What was done.** The repository was reviewed three times, independently, with one brief: list everything that could be wrong
  with the boards, electrically, in the firmware or otherwise. The three lists (about 600 points) were merged into 321. A fourth
  pass read what the repository already records about its own checks and added 10 points the reviews had not raised; writing the
  tool script below added 2. The 333 points are the checklist in [verification/](verification/README.md), in five tracks,
  each point with a state. That page also says how a verification run works the list.
- **How the points stand:** 17 are known to be wrong (below) and 316 are open. 64 were raised by all three reviews and 94 by
  two. None has been tested on hardware. The reviews quoted ratings and pinouts from memory and no datasheet was read, so those
  points are leads until a run has read the maker's documents. A point on the list is a question, not a verdict.
- **Known to be wrong, each confirmed in the files:**
  - **PWR-01** A short of the harness 5 V (V5_EXT) also removes the crank and cam pull-ups. Evidence: the design confirms it:
    the pull-up diodes D35 are fed from V5_EXT (scripts/design.py line 505), and VERIFICATION.md's safety table (row "Sensor 5 V
    shorted to ground") rates the short OK without naming the trigger inputs. The effect on a running engine has not been
    bench-tested.
  - **OUT-31** Stale comment: relay outputs described as ULN2003 inputs. Evidence: scripts/design.py lines 141-142 still
    describe ULN2003 inputs.
  - **WB-03** J2 pin 1 (trim resistor) sits directly beside pin 2 (heater -). Evidence: the pin order is as described (pin 1 RT
    beside pin 2 heater -), and the shorted-wire item in TODO.md reasons only about heater +. Whether to protect the pin is a
    decision still to make.
  - **WB-24** Debug pads J102 are bare copper on the module's underside, 0.1 mm above the motherboard. Evidence: in the board
    files the bare pads lie over the top-side ground pour on all four motherboards and the SWDIO pad overlaps a ground via at
    (222.0, 132.0); README.md calls J102 "a fallback".
  - **THM-10** VERIFICATION's thermal tables and header still name the F407 and daughterboard rev 0.10. Evidence:
    VERIFICATION.md line 6 (the header). The thermal tables were not re-read.
  - **TOOL-02** The release script does not stop on several checks it runs. Evidence: scripts/reexport.sh lines 37, 51 and 86
    pipe checks through head or tail with no pipefail, and it runs neither the fault simulator nor the thermal model; README.md
    ("Making a release") says it stops on a failure.
  - **TOOL-20** The board checks no longer run under KiCad 7, and the piece needed for KiCad 9 is not in the repository.
    Evidence: under kicad-cli 7.0.11 verify_tools.sh reports the KiCad DRC as NOT RUN, jlc_fab_check.py exits with "module
    'pcbnew' has no attribute 'ERROR_INSIDE'" and silk_clean.py with a PAD::GetEffectivePolygon error, on all five boards; under
    KiCad 9.0.9 with the shim all three run. No shim file is tracked in the repository.
  - **DOC-01** README's table of boards gives the daughterboard as rev 0.14. Evidence: README.md, the row "Daughterboard (all
    years)".
  - **DOC-02** BUILD.md (lines 74-75) says the MAP sensor's barb points toward the middle of the board. Evidence: BUILD.md lines
    74-75.
  - **DOC-03** firmware/README.md "First start" step 5 says the switch inputs have no pull-up and R20-R22 are not fitted.
    Evidence: firmware/README.md lines 252-254 against line 145 of the same file.
  - **DOC-04** A firmware comment cites a VERIFICATION section that does not exist. Evidence: firmware/board/miata_board.cpp
    line 164; VERIFICATION.md has no rev 0.12 section.
  - **DOC-05** VERIFICATION's safety review (the section "Safety review: current, faults and fuses") is several revisions stale.
    Evidence: the fuse table and the heater row of that section.
  - **DOC-06** VERIFICATION's header still says daughterboard rev 0.10, and it has no record of the rev 0.11-0.14 changes.
    Evidence: VERIFICATION.md line 6; no section records the rev 0.11-0.14 changes.
  - **INV-01** The fault simulator's fuse table is out of date. Evidence: firmware/tools/board_checks.py lines 1302-1304 against
    scripts/design.py line 221 and scripts/mb_common.py lines 43 and 104.
  - **INV-02** The four motherboard READMEs are titled "rev 0.3" and name rev0.0 fab files. Evidence: line 1 and the Files table
    of all four boards/mother/*/README.md.
  - **INV-03** The circuit simulation that CI runs is of the rev 0.5b / 0.6 circuit. Evidence: firmware/tools/circuit_sim.py
    names the NCV8406, SMCJ40A and ULN2003; .github/workflows/firmware.yaml line 177 runs it.
  - **INV-05** The emulation bench would fail as written. Evidence: firmware/sim/run_ecu.py lines 510-511 against
    firmware/board/miata_board.cpp lines 85-86.
- **The tools, run once on all five boards** by the new `scripts/verify_tools.sh` with KiCad 9.0.9. It works on scratch copies of
  the board files, keeps going after a failure and changes nothing. One line per check: the name, the tool's exit code and its
  last line.

  ```
  kicad-cli 9.0.9; daughterboard rev 0.15
  motherboards: rev0.24 rev0.20 rev0.21 rev0.21
  board_checks                       exit 1   TOTAL: 1598 OK, 265 CHECK, 8 FAIL
  check_pins                         exit 0   pins OK: 41 defines, 39 connector entries, LEDs, CAN, knock and wideband link match design.py; 6 year butt
  check_mcu_pins                     exit 0   OK: every pad matches
  check_lcsc                         exit 0   409 parts with an LCSC number checked against mpn.json: 0 mismatches
  placement_drift                    exit 0   mb_nb2: 0 of 36 parts moved since the build script placed them, 0 on one side only
  track_current_db                   exit 0   34 nets, 41 load cases: 0 FAIL, 0 CHECK, worst rise 7.2 C (IPC-2221)
  db_schematic_vs_design             exit 0   pads checked 1024 mismatches 0 extra 0 merged nets 0 split nets 0
  db_via_hole_gap                    exit 0   deleted stitching vias: 0  routed vias too close (net, x, y, gap): []
  db_drc_report                      exit 0   {'lib_footprint_mismatch': 168, 'lib_footprint_issues': 2, 'courtyards_overlap': 101}
  db_kicad_drc                       exit 0   errors 0 (courtyard overlaps and starved thermals listed above, not counted), unconnected 0, warnings 170
  db_jlc_spacing                     exit 0   []
  db_jlc_fab_check                   exit 0   miata_ecu_daughter.kicad_pcb: 6 layers, copper 0.30 mm from the edge at closest: OK
  db_silkscreen                      exit 0   silk_clean --check miata_ecu_daughter.kicad_pcb: 0 silkscreen items on a pad, a part, another item or the
  mb8995_schematic_vs_design         exit 0   pads checked 235 mismatches 0 extra 0 merged 0
  mb8995_via_hole_gap                exit 0   deleted stitching vias: 0  routed vias too close (net, x, y, gap): []
  mb8995_drc_report                  exit 0   {'lib_footprint_issues': 11, 'lib_footprint_mismatch': 1}
  mb8995_kicad_drc                   exit 0   errors 0 (courtyard overlaps and starved thermals listed above, not counted), unconnected 0, warnings 12
  mb8995_jlc_spacing                 exit 0   []
  mb8995_jlc_fab_check               exit 0   miata_mb_8995.kicad_pcb: 2 layers, copper 0.40 mm from the edge at closest: OK
  mb8995_silkscreen                  exit 0   silk_clean --check miata_mb_8995.kicad_pcb: 0 silkscreen items on a pad, a part, another item or the edge
  mb8995_gnd_islands                 exit 0   ground groups left unconnected: []
  mb9697_schematic_vs_design         exit 0   pads checked 200 mismatches 0 extra 0 merged 0
  mb9697_via_hole_gap                exit 0   deleted stitching vias: 0  routed vias too close (net, x, y, gap): []
  mb9697_drc_report                  exit 0   {'lib_footprint_issues': 9, 'lib_footprint_mismatch': 1}
  mb9697_kicad_drc                   exit 0   errors 0 (courtyard overlaps and starved thermals listed above, not counted), unconnected 0, warnings 10
  mb9697_jlc_spacing                 exit 0   []
  mb9697_jlc_fab_check               exit 0   miata_mb_9697.kicad_pcb: 2 layers, copper 0.40 mm from the edge at closest: OK
  mb9697_silkscreen                  exit 0   silk_clean --check miata_mb_9697.kicad_pcb: 0 silkscreen items on a pad, a part, another item or the edge
  mb9697_gnd_islands                 exit 0   ground groups left unconnected: []
  mb9900_schematic_vs_design         exit 0   pads checked 209 mismatches 0 extra 0 merged 0
  mb9900_via_hole_gap                exit 0   deleted stitching vias: 0  routed vias too close (net, x, y, gap): []
  mb9900_drc_report                  exit 0   {'lib_footprint_mismatch': 2, 'lib_footprint_issues': 9}
  mb9900_kicad_drc                   exit 0   errors 0 (courtyard overlaps and starved thermals listed above, not counted), unconnected 0, warnings 11
  mb9900_jlc_spacing                 exit 0   []
  mb9900_jlc_fab_check               exit 0   miata_mb_9900.kicad_pcb: 2 layers, copper 0.40 mm from the edge at closest: OK
  mb9900_silkscreen                  exit 0   silk_clean --check miata_mb_9900.kicad_pcb: 0 silkscreen items on a pad, a part, another item or the edge
  mb9900_gnd_islands                 exit 0   ground groups left unconnected: []
  mb0105_schematic_vs_design         exit 0   pads checked 217 mismatches 0 extra 0 merged 0
  mb0105_via_hole_gap                exit 0   deleted stitching vias: 0  routed vias too close (net, x, y, gap): []
  mb0105_drc_report                  exit 0   {'lib_footprint_issues': 11, 'lib_footprint_mismatch': 2}
  mb0105_kicad_drc                   exit 0   errors 0 (courtyard overlaps and starved thermals listed above, not counted), unconnected 0, warnings 13
  mb0105_jlc_spacing                 exit 0   []
  mb0105_jlc_fab_check               exit 0   miata_mb_0105.kicad_pcb: 2 layers, copper 0.40 mm from the edge at closest: OK
  mb0105_silkscreen                  exit 0   silk_clean --check miata_mb_0105.kicad_pcb: 0 silkscreen items on a pad, a part, another item or the edge
  mb0105_gnd_islands                 exit 0   ground groups left unconnected: []
  repository unchanged: yes
  ```

  The fault simulator exits 1 as before: four of its eight FAILs are its own misfit on J2 (TOOL-03) and four are the wideband wires
  shorted to battery (WB-09). Its fuse values are out of date (INV-01), so its rows on fused paths are not to be relied on until
  that is corrected. Under the system's KiCad 7.0.11 the DRC count, `jlc_fab_check.py` and `silk_clean.py` do not run (TOOL-20), and
  KiCad 7's DRC reports four hole-clearance errors at the USB-C socket on every motherboard that KiCad 9 does not (ASM-23).
- **Which earlier checks still count for the current boards** is tabled in [verification/README.md](verification/README.md#which-checks-model-the-current-boards):
  the fault simulator, the pin, part-number, netlist, board-maker and silkscreen checks and the DRC model the current boards; the circuit
  simulation CI runs models the rev 0.5b / 0.6 circuit (INV-03); the full circuit simulation, the thermal model and the track currents
  were last recorded on older revisions; the firmware emulation was last run on 2026-11-14 and would now fail as written (INV-05).
- **Not done:** no hardware, no datasheet read, no simulation re-run (ngspice and Renode are not on the machine used). Nothing found
  was fixed: fixes are a separate step.

### Motherboards rev 0.27 / 0.22 / 0.24 / 0.23: the add-on header on the bottom edge (2026-12-23)

Desk checks only: nothing of this revision has been built, and no plug has been tried in a case.

- **What changed:** J5 is a JST PUD side-entry header S20B-PUDSS-1 between J2 and the USB-C socket, with odd / even pin numbers. J2, F1 and F4 stand 6 mm further
  left. No other part moved (`placement_drift.py`: 0 parts differ from the design scripts on all four boards); same circuit, same parts otherwise.
- **Copper:** routed again from nothing (`scripts/mb_rev27.sh`), 0 connections open, no track placed by hand. Battery, heater, injector, valve and boost tracks
  have the same widths as before (1.2 / 1.0 / 0.8 mm); the +12 V to J5 is 16 to 36 mm longer. Every current-carrying via has a second one
  beside it, but for one on 2001-05 (OUT_INJ3), as on the board before.
- **Checks:** schematic against copper 0 mismatches (235 / 201 / 210 / 216 pads); KiCad DRC no errors, nothing unconnected (2001-05 keeps its three reviewed courtyard
  overlaps at the harness header); JLCPCB's spacing and printing rules pass.
- **Fault simulation** (`board_checks.py`): the same totals as before, 1598 OK, 265 CHECK, 8 FAIL (the known ones); only J5's pin numbers in the rows differ.
- **Printed cases:** `case/check.py` passes for all four boards, least room 0.5 mm; the way for each plug is free.
- **Not covered:** `track_current.py` knows only the daughterboard's currents, so the motherboards' tracks were compared with the boards before by width, not calculated.
- **To test:** see *Try the edge add-on header* in [TODO.md](TODO.md).

### Daughterboard rev 0.16 and motherboard 1989-95 rev 0.26 (2026-12-22)

Desk work only; nothing here has been tested on hardware.

- **What:** D35 (crank and cam pull-ups) from V5_EXT to +5V, 13 mm of new track; J102's six pads under solder mask (`scripts/daughter_rev16.py`).
  1989-95: 1.3 mm header holes with 1.8 mm pads, every track new (`scripts/mb_rev26.sh`).
- **Checks:** KiCad DRC no errors, nothing unconnected; schematic against copper 0 mismatches (1024 and 235 pads). Pad by pad against the revisions before,
  D35 pin 3 is the only one whose net changed, and none moved. The bottom mask file has 86 openings where it had 92. Track against current: 0 FAIL.
  All five current-carrying nets' vias on the 1989-95 board have a second one beside them.
- **Fault simulation** (`board_checks.py`): with the sensor 5 V shorted to ground the crank and cam inputs do not move, on every year (they fell by 3.4 V and
  the engine stopped). The same 10 FAIL rows as before (4 false misfits, TOOL-03; 6 of the wideband resistors R108 / R110, N3).
- **Side effect:** the pull-ups were part of the load on V5_EXT. A temperature sensor's wire shorted to a 14.4 V battery now lifts the sensor 5 V to 6.3 V (5.7 V before),
  and at 24 V to 10.5 V (8.7 V). Its regulator is rated to 45 V and the inputs stay clamped; what hangs on the add-on header's 5 V pin sees that voltage.
- **To test:** short J5-4 to ground with a trigger simulator running (PWR-01); try a TE 174917-6 in a bare board (MB-03).

### Daughterboard rev 0.11, 0.12 and 0.14 (2026-11-18 to 2026-11-23, written up 2026-12-24)

These three revisions had no record of their own here. Rev 0.13 is under [Board temperature](#board-temperature) and the
[lands for the castellated module](#motherboards-rev-016--012-lands-for-the-castellated-module-2026-11-20), rev 0.15 and 0.16 have their own sections. What each
changed is in the [daughterboard README](boards/daughter/README.md); the checks below were run on 2026-12-24 on the released
rev 0.16 board, which carries all three.

- **Rev 0.11: no via in or within 0.1 mm of an SMD pad; R110 is 62 ohm.** `jlc_fab_check.py` finds no via at a pad; the BOM lists C17971 for R110.
- **Rev 0.12: processor STM32F405VGT6** (C56621, before STM32F407VGT6) **and CAN transceivers TJA1042T/3** (C132227, before TCAN1042V-Q1).
  `check_mcu_pins.py` compares the pin map with ST's pin data for the F405, F407 and F427: no difference on any pin used. The firmware build is the
  F407 one. Results above that name the F407 or the TCAN1042 are of the boards before.
- **Processor STM32F407VGT6 again (2026-12-28,** C12345**), on the same rev 0.17 copper.** Only U1's name and order code changed.
  The Gerber and drill files come out the same apart from their dates. `check_mcu_pins.py` passes for it and for the alternate STM32F405VGT6; `board_checks.py`
  gives the same rows as before (0 FAIL); the export checks pass on the daughterboard and the four merged boards. Nothing has been tested on a rev 0.17 board.
- **With rev 0.12 the firmware reads the A/C request and the clutch switch active low,** and motherboards rev 0.15 (1989-95) / 0.11 (1996-2005) fit their
  pull-ups R21 and R22. The reason is the stock ECU's terminal tables: battery voltage with the switch open, under 2.5 V with it closed, for
  1989-95 1Q / 1V, 1996-97 1K and 2001-05 4F / 4I, and the 1999-2000 wiring diagram for 3I. **Those pages are not kept in this repository**, and
  1996-97 1L and 1999-2000 1P have no table and are taken to be the same. To check on each car: the wire goes to ground with the switch operated.
- **Rev 0.14: silkscreen only.** `silk_clean.py --check` finds nothing on a pad, a part, other print or the edge.

### Motherboards rev 0.24 / 0.20 / 0.21: AEM's harness connector again (2026-12-21)

Desk checks only: nothing of this revision has been built, and no harness has been plugged in.

- **What changed:** J2 is a JST PUD side-entry header (S08B-PUDSS-1) for AEM's sensor harness 30-3427, where the Micro-Fit 2x4
  stood (same place on the bottom edge, middle 45 mm from the left edge). Its nets, by AEM's table (manual 10-0300, connector B):
  1 RT, 2 heater -, 3 VM, 5 IP, 6 UN, 8 heater +; 4 and 7 empty. No other part moved: `placement_drift.py`, 0 parts differ from the
  design scripts on all four boards. The heater fuse F1 is the 5 A part of the boards before.
- **Not shown:** that AEM's pin numbers are JST's circuit numbers (AEM does not say; the photo evidence is under
  [rev 0.13 / 0.9](#motherboards-rev-013--09)), and that the plug latches in this header.
- **Copper:** every track and via was taken off and the board routed again from nothing (`scripts/mb_rev24.sh`), 0 connections
  open; no track was placed by hand. After the router, scripts add the second vias, cut in the router's 0.1 mm T-joints
  (`mb_tjoin.py`: 0 / 1 / 1 / 2) and give ground pads left on one spoke a ground track (`mb_spokes.py`: 0 / 0 / 2 / 3 pads).
  Against the boards before:

| | 1989-95 | 1996-97 | 1999-2000 | 2001-05 |
|---|---|---|---|---|
| Signal track, mm | 4963 -> 4992 | 4125 -> 4180 | 4735 -> 4755 | 4908 -> 4987 |
| Signal vias | 139 -> 156 | 126 -> 119 | 159 -> 179 | 169 -> 196 |
| Battery feed, mm (1.2 mm wide) | 290.4 -> 290.4 | 199.3 -> 198.1 | 204.8 -> 206.0 | 318.1 -> 317.7 |
| Battery-feed vias, all in threes | 6 -> 6 | 6 -> 6 | 6 -> 6 | 9 -> 9 |
| Injector vias without a twin | 1 -> 0 | 1 -> 0 | 2 -> 0 | 3 -> 1 |
| Sensitive track within 0.6 mm of a switching one, mm | 65 -> 60 | 71 -> 97 | 88 -> 105 | 85 -> 62 |

- **Injector outputs first:** `scripts/mb_rev24_nets.txt` routes the four injector outputs straight after the supply and the
  heater (all 0.8 mm wide, as before), which leaves room for the second via. Sixteen orders were tried on every board; this one
  doubles every injector via on 1989-2000. The one left single on 2001-05 is on injector 4's output at (181.0, 78.2): one
  injector, about 1 A, through a 0.35 mm hole.
- **Heater:** heater + is 12.5 mm of track and heater - 93.0 mm (were 9.4 and 90.4), both 1.0 mm wide, on the top side with no via.
- **Battery feed:** not computed again. The feed is the same copper to within 1.2 mm of length and its vias stand in the same
  groups of three, so the currents and drops of rev 0.22 / 0.18 / 0.19 below are taken to stand.
- **Close-running tracks:** the trim-resistor wire no longer runs beside heater - (27 mm on every board before). On 1996-97 the cam
  and crank inputs now run 24 to 45 mm beside ignition outputs, which are 5 V logic signals; on 1999-2000 the sense wire runs
  23 mm beside heater -. Not judged further: the figure is a count of length, not of coupled noise.
- **Checks:** schematic against layout 0 mismatches (235 / 200 / 209 / 217 pads); KiCad 9 DRC 0 errors, 0 unconnected, no starved
  thermals, no loose track ends (the only warnings are J2's widened silkscreen and footprints that differ from the library);
  `via_hole_gap.py`, `jlc_spacing.py`, `jlc_fab_check.py` (copper 0.40 mm from the edge), `silk_clean.py --check` and
  `mb_gnd_islands.py` clean; `check_lcsc.py` 409 parts, 0 mismatches. `board_checks.py`: 1598 OK, 265 CHECK, 8 FAIL, the same as
  the boards before (four of the FAILs are the tool's own misfit on J2, [TODO.md](TODO.md)).
- **Tool fault found:** `mb_spokes.py` looked a pad up by its number alone; the USB-C socket has four shell pegs numbered S1, so on
  1996-97 it repaired the wrong one and left a starved thermal. It now takes the pad nearest the reported place.

### Motherboards rev 0.22 / 0.18 / 0.19: parts away from the lands, J5 turned (2026-12-12)

Desk checks only: nothing of this revision has been built.

- **What moved:** D1-D4, R1, R6, R20-R22, R27-R30, R37 (each board has its share of them) and J5, turned 180 degrees in its
  place. `placement_drift.py`: 0 parts differ from the design scripts on all four boards. The nets are the same; on J5 the signal
  of pin n is now on pin 21 - n.
- **Copper:** every track and via was taken off and the board routed again (`scripts/mb_rev22.sh`), 0 connections open. Against
  the boards before:

| | 1989-95 | 1996-97 | 1999-2000 | 2001-05 |
|---|---|---|---|---|
| Signal track, mm | 4851 -> 4963 | 4061 -> 4125 | 4609 -> 4735 | 4855 -> 4908 |
| Signal vias | 139 -> 139 | 128 -> 126 | 131 -> 159 | 174 -> 169 |
| Most a battery-feed via carries | 1.2 A | 1.3 A | 1.2 A | 2.2 A |
| Battery feed's drop, everything on at once | 0.20 V | 0.33 V | 0.24 V | 0.50 V |
| Sensitive track within 0.6 mm of a switching one, mm | 94 -> 65 | 70 -> 71 | 71 -> 88 | 51 -> 85 |

- **Injector vias without a twin:** one on 1996-97, two on 1999-2000, three on 2001-05, one injector each, about 1 A. On
  1989-95 the only one leads to D3, which is not fitted.
- **Ground spokes:** KiCad 9 found ground pads held by one spoke on 1999-2005 (U4 pin 2, and R36 on 1999-2000).
  `scripts/mb_spokes.py` gives each a ground track or joins it to the pour without spokes.
- **Checks:** schematic against layout 0 mismatches; KiCad 9 DRC 0 errors, 0 unconnected, no starved thermals; `via_hole_gap.py`,
  `jlc_spacing.py`, `jlc_fab_check.py`, `silk_clean.py --check` and `mb_gnd_islands.py` clean; one 0.1 mm stub on 1996-97.
  `board_checks.py`: 1598 OK, 265 CHECK, 8 FAIL, the same as the boards before.

### Motherboards rev 0.21 / 0.17 / 0.18 and daughterboard rev 0.15: connectors, key, new routing (2026-12-12)

Desk checks only: nothing of this revision has been built.

- **What moved:** J2, J5 (new connectors), U2, C1-C3, F1, F4, D5 (into the module's notch), R35 / R36, and D6 / R43 on
  1999-2005. `placement_drift.py`: 0 parts differ from the design scripts on all four boards.
- **Copper:** every track and via was taken off and the board routed again by v3ai/router (`scripts/mb_rev21.sh`), 0
  connections open. Against the boards before:

| | 1989-95 | 1996-97 | 1999-2000 | 2001-05 |
|---|---|---|---|---|
| Signal track, mm | 5903 -> 4851 | 5221 -> 4061 | 5512 -> 4609 | 5754 -> 4855 |
| Signal vias | 212 -> 139 | 172 -> 128 | 202 -> 131 | 189 -> 174 |
| Most a battery-feed via carries | 4.4 -> 1.2 A | 4.4 -> 1.2 A | 5.4 -> 1.2 A | 6.4 -> 2.0 A |

- **Battery feed (VBAT_IN):** the via currents are from a copper-grid solve with everything at its worst at once (heater 2.3 A,
  add-on supply 1.1 A, module 1 A, idle and VVT valves 1 A each). Nobody had checked the vias before: KiCad's DRC does not.
  The router also changes layer through one via, so `scripts/mb_rev21_finish.py` doubles or triples them. Nine
  injector-output vias had no room for a twin (1996-97 2, 1999-2000 1, 2001-05 6); those carry one injector each, about 1 A.
  On 1989-93, where one output drives two injectors (about 1.8 A), all are doubled. The feed is at least 1.2 mm
  wide on every board (0.6-1.0 mm in places before); its drop is 0.20-0.48 V, as before or less, at that load.
- **Other widths:** heater 1.0 mm; injectors, valves and the add-on supply 0.8 mm; every output at least what it was, except
  IAC_12V on 1999-2000, 0.8 mm (1.0 before).
- **Sensitive against switching tracks** (closer than 0.6 mm, same layer): 94 / 69 / 70 / 48 mm in all, 47 / 48 / 95 / 80
  before. The longest is the sensor's trim-resistor wire beside the heater return, 29 mm. IN_MAP is longer, 93-99 mm (25), now
  that the sensor is back on the right.
- **Checks:** schematic against layout 0 mismatches; KiCad 9 DRC 0 errors, 0 unconnected, no starved thermals; `via_hole_gap.py`,
  `jlc_spacing.py`, `jlc_fab_check.py`, `silk_clean.py --check` and `mb_gnd_islands.py` clean; one 0.1 mm stub on
  1999-2000. `board_checks.py`: 1598 OK, 265 CHECK, 8 FAIL, the same as the boards before.
- **Daughterboard rev 0.15:** the notch took one ground via and its stub; the 2639 signal tracks and vias are unchanged. KiCad 9
  DRC 0 errors, 0 unconnected.
- **J2's pins are a guess** (TODO.md). With the wires in another order the heater's 12 V can reach LSU_IP or LSU_RT: the
  simulation then overheats R108 / R110 (N3).

### Motherboards rev 0.17, 1999-2000 and 2001-05: alternator control pull-up footprints (2026-11-30)

- **What:** open item M5's pull-up, as footprints, not fitted: D6 (1N4148W, SOD-123) from 5 V (V5_EXT, anode) to a
  new net ALT_PU, R43 (1k 1206) from ALT_PU to OUT_ALT (`scripts/mb_later.py`, `alt_pullup_parts`). With both fitted
  the wire is pulled to about 4.3 V through about 4.3 mA, as the MS3 and ECUMaster set-ups (1k to 5 V); the diode
  keeps a regulator that pulls the wire up itself out of the 5 V supply. They sit right of J5 at x 232 mm, above R35 /
  R36, where OUT_ALT climbs from J5 pin 4 and V5_EXT runs to R35 (`scripts/mb_altpu.py`).
- **Copper:** `scripts/mb_altpu.sh`: what DRC found too near the new pads was cut (2001-05: IN_FLEX, joined again,
  5.3 mm) and the three nets joined (OUT_ALT at 0.6 mm, V5_EXT 0.4 mm, ALT_PU 0.25 mm); nothing else moved.
- **Checks:** schematic against design: every pad's net matches (209 / 217 pads); KiCad DRC no errors other than the
  starved thermal 2001-05 already had (0 / 1), nothing unconnected; warnings as at rev 0.16 plus the library note for
  the two new footprints; `jlc_fab_check.py` OK, `jlc_spacing.py` 0 pairs; `silk_clean.py --check` 0 overlaps;
  `j5_clear.py --check` no via under a name. Not fitted, so the price is unchanged.

### Motherboards rev 0.20 / 0.16: the bottom edge (2026-11-29)

- **What moved:** the bottom edge carries, left to right, J2 (wideband), U2 (MAP sensor, barb to the edge), J4
  (USB-C) and J5, now a right-angle 2x10 box header (KiCad's `IDC-Header_2x10_P2.54mm_Horizontal`, On Shore 302-R201
  type) with its shroud face on the edge; F1, C1-C3, R35 / R36 and J2's legend moved to make room
  (`scripts/mb_rev20.py`). Same circuit: the sheets regenerate with no netlist change.
- **Copper:** everything below the daughterboard (y > 169 mm) was cleared and routed afresh (`scripts/mb_rev20.sh`):
  the supply feeds first at their widths, then the J5 VR pairs, the wideband signals, USB, the MAP sensor and the
  rest, with rip-up and reroute, a re-routing pass that keeps a shorter route (`scripts/improve_route.py`), and the
  ground stitching vias put back where they fit (`scripts/restitch.py`; 1989-95 / 1996-97 / 1999-2000 207 / 202 / 208
  of 244 / 242 / 241; 2001-05 kept its own). Each board was routed both with the strip's stitching vias cleared and
  kept; the clean one with less track and fewer vias was kept. Supply widths checked: VBAT_IN 1.2 mm, HTR_PWR and
  LSU_HTR_N 1.0 mm, AUX_VBAT (F4, 1.1 A hold) and J5's outputs at least 0.5 mm.
- **Ground pads' spokes (2026-11-30):** the re-routed strip first left 4 / 6 / 5 / 6 starved thermals (ground pads
  whose thermal spokes the new tracks cut, joined by one). `scripts/thermal_spokes.py`, now a step of
  `scripts/mb_rev20.sh` after `tidy_dangling.py`, gives each a short 0.3 mm ground track into the pour or to a ground
  pad or via nearby, the one KiCad's DRC then passes (C1 / C3, U4 pin 2, J4's ground pins and shield, J5 pin 18 on
  1996-97). J5 pin 16's bottom side was boxed in by the track under the header's lower row, which no short track
  crosses: on 1989-95 and 1999-2000 `scripts/pad_room.py` (`PAD_ROOM=J5.16:B.Cu`) took that track out of a 3.2 mm
  square round the pin and `finish_route.py` joined it again round the square (V5_EXT +0.9 mm, same vias; VR2_N
  +3.4 mm, 3 more vias). On 2001-05 the same took VR1_N (the crank sensor) 28 mm and 5 vias round, so its J5 pin 16
  keeps one spoke on the bottom: its top side keeps every spoke and the plated hole joins the two.
- **Checks:** KiCad DRC no errors other than starved thermals (0 / 0 / 0 / 1, rev 0.19 / 0.15 had 1 / 2 / 1 / 2),
  nothing unconnected; warnings as at rev 0.19 / 0.15 (library notes
  only); `jlc_fab_check.py` OK, `jlc_spacing.py` 0 pairs; `silk_clean.py --check` 0 overlaps; `j5_clear.py --check`
  no via under a name.

### What other Miata plug-in ECUs do (2026-11-15)
[research/other_miata_pnp_boards.md](research/other_miata_pnp_boards.md): the open designs read (rusEFI Hellen and
uaEFI, Speeduino's NA6 board) and the makers that publish a figure (Link, ME) use 85 °C-grade processors (corrected 2027-01-01: except Hellen's 1996-97 and 1999-2000 boards, which use the 105 °C grade); all
let the driver chip's own clamp take the injector turn-off energy, as this board did up to rev 0.9; and the answer
given for the 1990-93 paired wiring is a sequential conversion in the car, which the 1989-95 motherboard already
supports (JP1 and JP2 on SEQ, injectors 3 and 4 to pins 2Y and 2Z, manual cars only). Nothing in it was measured.

Decided on that basis (owner, 2026-11-15): the processor stays the standard STM32F407VGT6; the 1989-95 motherboard
gets no clamp parts, and 1990-93 cars used at sustained high rpm are converted to one wire per injector
([INSTALL.md](INSTALL.md#one-wire-per-injector-on-a-199093-car-optional)); AEM's harness stays as the wideband lead.
Later the same day: a stock-wired 1989-93 car is driven as the open designs drive it
([1989-93: one driver per injector wire](#1989-93-one-driver-per-injector-wire-2026-11-15)).

### Clamp TVS: what JLCPCB stocks (2026-11-15)
Asked: a clamp TVS for D46-D49 that JLCPCB has and that suits every car.

Source: JLCPCB's parts list as the jlcparts project copies it daily (github.com/yaqwsx/jlcparts, branch `gh-pages`,
commit 6f0dfff of 2026-11-15); it holds only parts that are in stock. 586 unidirectional TVSs with a 12-14.5 V
stand-off were in it. JLCPCB's own pages could not be opened from here; LCSC's page for the fitted part showed 1,705
the same day, so treat the figures as the order of magnitude and check at order time.

What the part has to do (`sim_inj_clamp.py`, section B): break down no lower than 14.6 V, or it conducts with the
battery reversed; no higher than 17.2 V, or a driver whose own clamp starts at its 36 V minimum takes the energy
instead once the TVS is hot. SMC package, the board's pads.

- **The part named until now is not there:** Vishay TPSMC16AHE3_B/H (C1982018, 185 °C).
- **No SMC part rated above 150 °C is stocked in a usable quantity.** Inside the voltage window: MCC SMLJ14AHE3-TP
  (175 °C), 10 pieces. Just below it (14.4 V minimum): ST SMC30J13A (175 °C), 37, and Vishay 5KASMC13AHM3_A/H
  (185 °C), 20.
- **The 150 °C parts are plentiful** (table).
- **The one part above 150 °C with stock is a larger package:** Littelfuse SLD8S14A (C1975823; 175 °C, 15.6-17.2 V,
  2,829 pieces at $2.65), DO-218AB, about 15 × 10 mm against the SMC's 8 × 6 mm. Four of them mean laying out and
  routing the injector corner again and about $10 more per board. Its rating alone would cover the worst pairing
  to 64-76 °C (its better heat path would add to that; not modelled). But the processor reaches its own limit at
  about 50-60 °C on the same cars either way (table below), so the larger part buys little.

| Part | LCSC | In stock | Breakdown | |
|---|---|---|---|---|
| Littelfuse 1.5SMC16A (**fitted**) | C1973780 | 2,709 | 15.2-16.8 V | 1.5 kW, 150 °C |
| Brightking SMDJ14A/TR13 | C310102 | 7,830 | 15.6-17.2 V | 3 kW, 150 °C |
| Diodes Inc. SMCJ14A-13-F | C135134 | 2,862 | 15.6-17.2 V | 1.5 kW, 150 °C |

Also in stock by the thousand: SMCJ14A and SMDJ14A from Jingdao and Yangjie (the latter AEC-Q101).

**Fitted now: Littelfuse 1.5SMC16A.** It has the Vishay part's breakdown range, so the clamp behaves as simulated:
typical peak 31.9 V; worst case 35.7 V, nothing in the driver (it was 35.5 V: this part's breakdown rises 0.1 %/°C,
Vishay's 0.078); it blocks a reversed battery. Its datasheet (read 2026-11-15): 150 °C junction, 15 °C/W junction
to lead. `board_checks.py` (1606 OK / 263 CHECK / 4 FAIL) and `circuit_sim_full.py` (93 OK / 11 CHECK / 1 REF /
0 FAIL) give the totals they gave before. The board's copper, drill and placement files are unchanged; the parts
list has one line changed.

**What a 150 °C clamp covers.** Air around the board at which the hottest clamp reaches 150 °C, at sustained 7200 rpm
(board model, without / with the header pins as a heat path), beside the same figure for the processor's 105 °C:

| | Clamp, 20 mH | Clamp, 8 mH | Processor, 20 mH |
|---|---|---|---|
| 1994-2005, and 1990-93 converted to one wire per injector | 98-107 °C | 117-124 °C | 65-73 °C |
| 1990-93 paired wiring, one driver per wire, batch (the setting since later the same day) | 34-47 °C | 88-97 °C | 49-60 °C |
| 1990-93 paired wiring, one driver per wire, sequential mode (one opening per cycle) | 79-89 °C | 105-113 °C | 62-70 °C |
| 1990-93 paired wiring, shunts on PAIR, the two clamps on a wire sharing | 66-78 °C | not run | 53-63 °C |
| 1990-93 paired wiring, shunts on PAIR, one clamp taking all | 39-51 °C | 93-101 °C | 51-62 °C |

- Where each injector has its own wire, and in sequential mode on the paired wiring, the processor reaches its
  limit before a clamp does. On the paired wiring in batch mode the clamp is first, unless two clamps on a wire
  share it well.
- How two clamps on one wire (shunts on PAIR) share: the split is steep. In the simulation a breakdown difference of 1 % while conducting gives
  1.45 / 0.54 W, 2 % gives 1.76 / 0.22 W, 3 % everything to one (20 mH, 7200 rpm). The hotter part's breakdown rises
  0.1 %/°C, which pulls the two together, so parts from one reel that start close will share partly; two at the ends
  of the datasheet range will not. Neither is guaranteed.
- With 8 mH injectors none of this matters: the worst pairing is covered to above 90 °C.

**One driver per wire, one opening per cycle.** If one driver works each paired wire and the wire opens once per
engine cycle with a full-length pulse (MegaSquirt calls this "2 squirts, alternating"), each injector still gets
its fuel, the board dissipates 6.5 W, and the one clamp on a wire takes 1.0 W (`sim_inj_clamp.py` "2 injectors,
1 driver": 2.3 A through the driver, peak 32.1 V, and 36.0 V in the worst case, where the driver's own clamp is
just reached). In rusEFI that is injection mode Sequential with the injectors still paired and no shunts on JP1
and JP2. With shunts on PAIR, or on the older 1989-93 motherboards whose pairing links are fixed, the same mode
opens every wire twice per cycle with full pulses: twice the fuel. It has not been run, even in emulation.

### 1989-93: one driver per injector wire (2026-11-15)
The owner's decision, after reading how the other plug-in ECUs fire the paired injectors
([research/other_miata_pnp_boards.md](research/other_miata_pnp_boards.md#how-the-others-fire-the-paired-injectors-2026-11-15)):
run a stock-wired 1989-93 car as the open designs do, with one driver for the two injectors on each wire and batch
firing (each wire opens once per revolution).

**What changed.** On a 1989-93 car JP1 and JP2 carry no shunt. Until now both sat on PAIR, which put a second
driver and its clamp on each wire. INJ1 works 2U and INJ2 works 2V; the INJ3 and INJ4 drivers switch with nothing
connected. The firmware does what it did (batch mode, four outputs assigned; only comments changed), and no board
changed: the 1989-95 motherboard's README, schematic notes, parts list and labelled pictures were regenerated, and
its copper and fabrication files are the same.

**What it does to the temperatures** (board model, 20 mH injectors, sustained 7200 rpm; rise above the air around
the board, without / with the header pins as a heat path):

| | Board, mean | Injector drivers | Hottest clamp TVS | Processor |
|---|---|---|---|---|
| One driver per wire (now), 8.6 W | 46 / 33 °C | 72 / 54 °C | 116 / 103 °C | 56 / 45 °C |
| Two drivers per wire (until now), 8.0 W | 43 / 31 °C | 58-60 / 43-44 °C | 84-111 / 72-99 °C | 52-54 / 42-43 °C |

- One clamp takes both injectors of its wire at every opening: 2.0 W at 7200 rpm. With two drivers per wire that
  was the worst pairing of tolerances; it is now every board. The clamp simulation for it (`sim_inj_clamp.py`,
  "2 injectors, 1 driver"): 2.28 A through the driver, peak 32.1 V; in the worst case 36.0 V, where the driver's
  own clamp is just reached and takes nothing.
- The driver beside that clamp carries both injectors: 0.55 W instead of 0.14 W.
- Air around the board at which a part reaches its rating, by sustained engine speed (20 mH; the socketed module of the time, for the
  soldered one see [Board temperature](#board-temperature)):

| Sustained rpm | Clamp TVS reaches 150 °C at | Processor reaches 105 °C at |
|---|---|---|
| 3000 | 86-95 °C | 64-72 °C |
| 4000 | 74-84 °C | 60-69 °C |
| 5000 | 61-72 °C | 57-66 °C |
| 6000 | 49-61 °C | 53-63 °C |
| 7200 | 34-47 °C | 49-60 °C |

  The drivers reach their 150 °C shutdown threshold at 78-96 °C (7200 rpm). With 8 mH injectors at 7200 rpm: clamp
  88-97 °C, processor 65-72 °C.
- **So with high-inductance injectors, a warm ECU and engine speeds held above about 5000-6000 rpm, the clamp TVS
  is outside its rating.** A TVS normally fails as a short. The clamp simulation's "TVS shorted" case then applies:
  the two injectors on that wire close slowly (1.6 ms) and their cylinders run rich.
- This re-opens finding M1 of the first review in part ("one driver carried two injectors"), which the paired
  drivers of motherboard rev 0.6 had answered. The difference from then: the turn-off energy goes into the clamp
  TVS and not into the driver, and the driver carries 2.3 to 2.6 A against a current limit of 5 A or more.

**Ways to lower it on a stock-wired car** (none tried):
- Injection mode **Sequential**: each wire opens once per cycle with a full-length pulse, the same fuel. Clamp
  1.0 W: inside its rating to 79-89 °C at 7200 rpm, processor to 62-70 °C. Right for fuel only without shunts on
  PAIR.
- One wire per injector ([INSTALL.md](INSTALL.md#one-wire-per-injector-on-a-199093-car-optional)): 98-107 °C.
- Shunts on PAIR, the setting until now, stay right for fuel in batch mode and are never hotter than no shunt: the
  two clamps on a wire share as far as their tolerances allow. Never with Sequential.
- Injectors that measure near 8 mH need none of this.

**Checked after the change.** `circuit_sim_full.py`: 93 OK / 11 CHECK / 1 REF / 0 FAIL; the 1989-93 injector row
stays a CHECK (clamp temperature, and the driver's at 85 °C air). `board_checks.py`: 1602 OK / 265 CHECK / 4 FAIL
(it was 1606 / 263 / 4): the two "drivers in parallel" rows are gone, and the firmware's injector 3 and 4 outputs,
which reach no cavity on these cars, are two notes. `sim_report.py` now expects those two outputs on no cavity.
The firmware's code is unchanged, so the full-firmware emulation was not run again.

### The ordered rev 0.9 boards
- **A1 applies.** They will switch injectors as designed; what ST does not guarantee without the series resistance is
  the drivers' behaviour when they clamp or protect themselves. To bring a board inside the rating by hand: lift the
  input lead (pin 1, left) of each of Q1-Q8 and bridge it to its pad with a 220 Ω 0603.
- **A3 applies.** With 20 mH injectors each injector driver takes about 1.06 W at sustained 7200 rpm instead of the
  documented 0.5 W. The board model puts its junction 60-86 °C above the air around the board (35-50 °C with 8 mH),
  and on the 1989-93 motherboard D3/D4 would take about 3.9 W each instead of 1.55 W. Measure an injector before
  trusting the temperatures published for rev 0.9, and keep sustained high rpm for after that.

### Not verified
- **Injector inductance**, on which every clamp and temperature figure here depends.
- **All temperatures:** a model, with the heat transfer to the air assumed.
- **Stock at JLCPCB** of the clamp TVS: read from a daily copy of JLCPCB's parts list, not from JLCPCB itself
  ([Clamp TVS: what JLCPCB stocks](#clamp-tvs-what-jlcpcb-stocks-2026-11-15)).
- **How two clamp TVSs on one wire share on real parts** (1989-93 paired wiring): the model gives the two ends.
- **The wideband connector against a real harness** (the series is from AEM's instructions; the pin numbering
  agrees with a photograph of the plug), the card socket's rotation in JLCPCB's placement preview, and the land pattern of the input inductor
  against its maker's drawing.
- **Load dump level** of a Miata alternator; **the consequence of A1** (the rule is ST's, what happens below 150 Ω is
  not stated).
- The full list is in the audit.

## Open items
The 2026-11-02 findings N1-N13 are listed in [New hardware findings](#new-hardware-findings-2026-11-02); what rev 0.7
fixed is in [Rev 0.7](#rev-07-fixes-for-the-2026-11-02-findings) and what rev 0.8 fixed in
[Rev 0.8](#rev-08-driver-temperature-and-protected-outputs). Still open from that list: the LSU drive resistors in an
IP or RT short (N3, the ICs are protected), N11 (1994-95 2L on a car; 1989-93 now takes a sensor on the stock plug), N12 (ESR, since withdrawn) and N13 (noted).

| # | Issue | What to do |
|---|---|---|
| A3 | **Injector inductance is not known** (rev 0.10 audit). Every clamp energy and board temperature scales with it. Nothing is published for the Miata's own; others of the type point to 9 to 17 mH ([sources](research/injector_clamps_and_inductance.md)) | Measure one injector, best from a current trace (an LCR meter does not read the working figure), before sustained high rpm. Near 8 mH: nothing to do. Near 20 mH on a 1989-93 car: see the next row |
| Heat | **Board temperature at sustained high rpm** (model of the soldered module, 20 mH injectors): the processor's 105 °C junction is reached at 62 °C air around the board (sequential years) or 44 °C (stock-wired 1989-93). On a stock-wired 1989-93 car the clamp TVS reaches its 150 °C first: at 31 °C at a sustained 7200 rpm, 59 °C at 5000 rpm | Decided 2026-11-15: the standard processor stays, the motherboard gets no clamps, and a stock-wired 1989-93 car has one driver per injector wire as on the open designs. For sustained high rpm on such a car: injection mode Sequential, or one wire per injector ([1989-93: one driver per injector wire](#1989-93-one-driver-per-injector-wire-2026-11-15)). Measure an injector's inductance, and a board's temperature at full load on the first car |
| A1 | **Ordered rev 0.9 daughterboards have no series resistor at the driver inputs** (ST asks for 150 Ω minimum) | Rework by hand, or accept it knowingly: [The ordered rev 0.9 boards](#the-ordered-rev-09-boards) |
| J2 | **No AEM harness has been plugged into a board.** The connector series (JST PUD) is from AEM's instructions, and a photograph of the plug agrees with the board's pin numbering | With a harness in hand, check the wire colours from the wire side (lock up: green, orange, red, empty over white, empty, black, brown) and against the print beside J2 |
| M5 | **NB alternator control wire: may need a pull-up.** Corrected 2026-11-12: 1O (NB1) / 3M (NB2) is a logic-level PWM input to the regulator inside the alternator, not the field coil (stock 1999 ECU scoped at 250 Hz; working MS3 and ECUMaster set-ups use a low side with a 1k pull-up to 5 V, about 5 mA). The old worry, 3-5 A of field current, doesn't apply: the VND7NV04 drives it easily. What isn't known is whether the alternator pulls the wire up itself. Firmware ships control off, at 250 Hz | Key on, ECU unplugged: measure 1O / 3M to ground. About 5 or 12 V: turn on "Alternator control". Near 0 V: fit D6 (1N4148W) and R43 (1k), right of the MAP sensor on the current boards (rev 0.17 and later; on an earlier board 1k + 1N4148 from AUX J5-14, 5 V, anode, to J5-4, OUT_ALT), then turn it on. First run: if the battery goes past about 15 V, switch it off and invert the output. The footprints are on the NB boards from rev 0.17 |
| M6 | ~~ULN2003 at full load~~ **Resolved in rev 0.8:** the relay, lamp and tach outputs are seven ZXMS6004FF protected low sides (hottest, the NB1 VICS solenoid: Tj 102 °C at 85 °C ambient) | — |
| Tach | 1989-95 tach cavity 2I: Hellen drives it as an output; the wiki tables call it an input | Treated as an input: the firmware sets no tach output on these years, and since rev 0.12 the board joins its tach driver to 2I only through jumper JP5, left open. Confirm on the wiring diagram |
| Switch inputs at cranking | ~~2.09 V at the MCU at 9 V~~ **Resolved in rev 0.8:** 22k/10k dividers give 2.81 V, above ST's tested 2.31 V | — |
| Supply | **MPX5700AP (MAP sensor, every motherboard) is NRND at ST**, which took over NXP's sensor line in 2026 (LCSC 191, Mouser 74 on 2026-10-31) | Kept for this revision: buy the sensors you need now. Next motherboard revision: add a connector for an external MAP sensor, fed from the protected 5 V sensor supply |
| Supply | **Harness headers.** Corrected 2026-12-21: 174917-6 (1989-95), 178780-1 (1996-2000) and 353830-5 (2001-05) are Active at TE; "not currently available" on TE's pages is its own web shop. Distributors held stock of all three that day; LCSC had 32 of C592838 and 18 of C5166246. The 64-position 176122-6 is no longer used | Stock is finite: buy the headers ahead ([ORDERING.md](ORDERING.md#1-before-you-order)) |

### Minor (not changed)
- **AMS1117:** rated 0 °C minimum (resolved in rev 0.7: U4 is now an LDL1117S33R, rated −40 °C).
- **Unprotected outputs** (resolved in rev 0.8): the ignition outputs have a Schottky and a protected pull-down per
  channel, the relay, lamp and tach outputs are protected low sides.
- **Knock amplifier:** clips above about 284 mV input (gain 5.7). Fine at light load; consider lower gain.
- **MPX5700AP:** the 15.6 kΩ divider loads it beyond its 0.1 mA typical source current above about 210 kPa. Only
  relevant with boost.
- **NB charge-warning lamp** (NB1 1Q, NB2 3U) is not driven.
- **CAN transceivers** (resolved in rev 0.8): TCAN1042V-Q1, −40 to 125 °C, bus pins ±58 V; since rev 0.12 NXP TJA1042T/3, ±58 V too.
- **PTC voltage ratings:** on the motherboards F1-F3 are 30 V parts and F4 a 33 V part, as is the daughterboard's F1. A PTC only sees the full voltage once tripped; the TVSs keep transients near 33-35 V.
- **O2 heater on OUT_VVT (1996-97, NB1)** is continuous DC. Its cold inrush (unverified) is likely within the
  driver's current limit (simulated: 4.6 A against the VND7NV04's 6 A minimum); if not, the driver limits it and the heater warms more slowly.
- **Floating MCU-side inputs:** while the MCU is in reset or a bootloader, the shifter's MCU-side inputs float. Its outputs are disabled then, so this only costs a little supply current. When a configuration change releases a control pin, rusEFI briefly sets it to pull-up before the board's hook parks it low again (well under a millisecond, far shorter than an injector's opening time).

## Safety review: current, faults and fuses
Brought up to the current boards on 2026-12-24 (daughterboard rev 0.16, motherboards rev 0.27 / 0.22 / 0.24 / 0.23).

**Fuses on the boards** (all resettable; hold / trip at 25 °C, less when hot):
| Fuse | Board | Protects |
|---|---|---|
| F1, 1.1 / 2.2 A, 33 V | daughterboard | logic supply: buck and the two sensor 5 V regulators |
| F1, 5 / 10 A, 30 V | every motherboard | LSU heater supply, J2-8 |
| F2, 2 A hold, 30 V | NB1, NB2 | idle valve +12 V feed |
| F3, 2 A hold, 30 V | NB2 | VVT valve +12 V feed |
| F4, 1.1 / 2.2 A, 33 V | every motherboard | add-on header +12 V pin, J5-15 |

Injector, coil and relay currents come from the car's own fused feeds (the EGI/ECU fuse and main relay, the relay and
lamp circuits). The ECU only switches their ground side, through current-limited drivers.

**Normal current:**
| Load | Current |
|---|---|
| ECU logic | about 0.25 A at 13.8 V, 0.45 A at 8 V while cranking (F1 holds 1.1 A; 0.71 A at 60 °C, 0.52 A at 85 °C) |
| LSU heater | about 0.6 A average once warm, ramped by the wideband firmware; highest while it warms up, typically 3 A by AEM (email, 2026-12-21), not measured (WB-07). F1 holds 5 A, 3.3 A at 60 °C |
| Injectors (through the ECU's grounds) | about 1 A each at peak, one per driver (stock-wired 1989-93: two per driver, about 2.3 A) |
| Idle valve, VVT valve | about 1 A each; turn-off energy goes into D1/D2 |
| Relays | about 0.18 A each through a ZXMS6004FF |

None of these exceed their path's rating, but the heater's warm-up is at the 3 A JST gives for J2's contacts.

**Faults:**
| Fault | What happens | Verdict |
|---|---|---|
| Sensor 5 V shorted to ground | TLS115 is current-limited. The throttle and temperature sensors read wrong until it is cleared. Since daughterboard rev 0.16 the crank and cam pull-ups are on the board's own 5 V and keep working; **up to rev 0.15 they lost their supply and the engine stopped** (PWR-01) | OK from rev 0.16, by design and simulation; not bench-tested |
| Sensor 5 V or a crank/cam wire shorted to battery | Since rev 0.8 the harness sensors have their own TLS115 (V5_EXT): it survives, the MAP sensor's supply is separate and unaffected. D13/D14 hold the MCU pins at 3.9 V (2-4 mA) | OK |
| Injector, idle, VVT, boost or alternator output shorted to battery | VND7NV04 (rev 0.8; NCV8406A before) current limit and thermal shutdown (cycles until the short is removed), driven at 5 V | OK |
| Relay, CEL or tach output shorted to battery | Rev 0.8: ZXMS6004FF current limit and thermal shutdown (the ULN2003 before had no limit) | OK |
| Ignition output shorted to battery | Rev 0.8: the B5819W in each channel blocks it; the ZXMS6004FF pull-down limits (before: R15-R18 burnt) | OK |
| Reverse battery | See below | Low risk; no change |
| Load dump, ISO pulse 2a, jump start | D6 on the input, then F1 and D12 after the series diodes: +12V peaks at 36.4 V (simulated, buck limit 44 V). **Corrected 2026-12-30:** that is before the coil L1. Behind it, at U2's own pin, newer calculations give 32 to 48 V for a +50 V pulse 2a and 59 to 82 V for +112 V, for a few microseconds. The rev 0.9 boards ordered in November 2026 have a coil with more resistance: 44 V at worst | **Not OK for a severe pulse 2a**; load dump and jump start OK. Fix in [TODO](TODO.md#known-faults-on-the-boards) |
| Sustained overvoltage (failed regulator) | Up to about 37 V nothing on +12V conducts. Above that D12 conducts and F1 trips. While tripped F1 sees most of the overvoltage, within its 33 V rating up to the 36.7 V D12 clamp; it is the same part Hellen uses on its 12 V input, and a sustained 39 V on a car with a battery connected is unlikely | OK |
| Key-off drain on 2003-05 | No path into the ECU: the relay drivers have no common clamp pin since rev 0.8 (the ULN2003 had one) | OK |
| Internal short on the daughterboard 12 V rail | F1 trips (2.2 A) | OK |
| Wideband heater wire shorted to ground | F1 trips above 10 A | OK |
| Wideband heater fault drawing 3 to 10 A (a chafed wire, a failing heater) | F1 holds 5 A and is only sure to trip at 10 A; the heater switch limits at 12-24 A and protects only itself. So nothing clears the fault for certain, and J2's contacts are rated 3 A (WB-04, WB-06) | **Not covered. Accepted 2026-12-22 (D3):** 5 A is the fuse AEM recommends for this harness |
| Wideband trim-resistor or pump wire shorted to battery (J2 pin 1 or 5) | R108 or R110 burns, the chips survive; no lambda reading until it is replaced ([BUILD.md](BUILD.md#6-flash-the-on-board-wideband)) | **Accepted 2026-12-22 (D4)** |
| Wideband reads lean by mistake while its reading counts as valid | Lambda protection, on by default, cuts fuel when the reading is more than 0.15 lean of the target for 0.5 s above 2500 rpm, 60 % load and 50 % throttle: the engine loses power at full load. A sensor that does not read never cuts | Open: compare with a reference wideband on a car (WB-25). It can be turned off in TunerStudio |
| 1999-2005 alternator control with the wrong polarity | The alternator overcharges until it is switched off: the first run is what finds the polarity | Ships off. Watch the battery at the first run, off above 15 V ([firmware/README.md](firmware/README.md#first-start), step 7; FW-16) |
| Short on the AUX +12 V pin | F4 trips | OK |
| USB-only bench power | USB 5 V → D10 → +5V. The buck's high-side body diode may lift +12V to about 4 V. Harmless | OK |
| MCU reset, or a fatal error | On any reset the enable pin floats, the pull-up disables the shifter and the pull-downs switch all eight low sides off, with no firmware involved. After a fatal error the firmware releases the enable itself. | OK |
| Processor hangs without a reset or an error | The outputs freeze as they are: an injector can stay open, a coil on, or the 2003-05 main relay on. rusEFI's independent watchdog resets the processor within about 0.5 s if its slow thread stops; a hang that leaves that thread running is not caught | By the code only; force one on the bench (MCU-01) |

**Reverse battery (for example, jump leads crossed).** Risk: **low**; the consequence is a blown EGI/ECU fuse.
- The ECU's logic is blocked by D7/D8.
- The input TVS D6 conducts forward and short-circuits the reversed supply, so the car's 15-30 A ECU fuse blows within
  milliseconds. D6 (200 A surge rating) normally survives. If it fails, it fails short, which is the safe direction.
- Until the fuse blows, current also flows backwards through the drivers' body diodes and the loads: injectors,
  idle valve, relays and the LSU heater. Every ECU with low-side drivers does this, OEM ones included. For a few
  milliseconds it does no harm.
- **The new freewheel diodes add one low-resistance path:** ground → the idle (and VVT) driver's body diode → D1/D2 →
  the valve's +12 V feed. It runs in parallel with D6 and has no load in it. Simulated with 40 mΩ of harness and fuse,
  it shares about 45 A of the roughly 200 A fault current until the fuse blows (a few milliseconds). The SS34 is
  rated 80-100 A for 8.3 ms, so it is fine. The low-side driver's body diode has no pulse rating in its datasheet,
  so a hard reversal could damage the idle or VVT driver. On NB boards F2/F3
  (2 A resettable) sit in this path and limit it further.
  - If that matters to you, a 1 Ω resistor (2512, 1 W) in series with D1/D2 cuts it to about 3 A and costs about
    1 V of freewheel voltage and up to 0.4 W at the idle valve. It isn't on the boards.
- **Adding a reverse-polarity MOSFET would make this worse, not better.** It could only block the ECU's own supply,
  not the load path through its ground pins. And with the crowbar gone, the fuse would no longer blow, so the
  injectors and relays would stay energised for as long as the battery was reversed. The TVS crowbar is the right
  protection here; keep the original fuse rating in the car.

**1989-93 paired injectors** (written for rev 0.6; since 2026-11-15 one driver works each wire again, with the turn-off energy in the
daughterboard's clamp TVS: [1989-93: one driver per injector wire](#1989-93-one-driver-per-injector-wire-2026-11-15), limits under
[Board temperature](#board-temperature)). Before rev 0.6 the risk was **moderate, at sustained high load**.
- Each driver carried about 2 A while open, against its 1.4 A continuous rating. On top of that went about 1 W of
  turn-off energy at 7000 rpm.
- At idle and cruise the duty cycle is low and the driver stays cool. At wide-open throttle and high rpm (80-90 % duty,
  for example on a track), the SOT-223 could reach its 165 °C thermal shutdown.
- The driver would then cut out and restart, and the engine would run lean exactly where lean does damage.
- Rev 0.6 halves the current per driver and moves the turn-off energy into a TVS rated for it. That removes the risk
  (simulated: 0.99 A per driver, no clamp energy in the drivers).
- The alternative is converting the harness to sequential, as on 1994-95 cars: new wires to 2Y/2Z, links moved, mode
  set to sequential.
- **Compatibility:** the firmware's 1989-93 preset now drives all four outputs. On a 1989-93 motherboard older than
  rev 0.6, INJ3/INJ4 go to 2Y/2Z, so 2Z (the A/T control unit's pin on automatics) would be pulsed. Use the rev 0.6
  board, or set injection pins 3 and 4 to none on an older one (firmware README).
- Costs of the fix: the 47 V TVS clamp closes the injectors a little more slowly than the drivers' own 65 V clamp, so
  check the injector dead time on the car. The two SMCJ40A take about 1 W each at 7000 rpm and high duty, well inside
  the SMC package.

## Not covered
- **Real hardware.** One board has been built, a 1996–97 motherboard rev 0.7 with a rev 0.9 daughterboard, and it
  starts and runs its car; none of the current revisions has been built. No measurement of these is written up here
  yet; they need a bench and a car:
  - analog accuracy;
  - wideband heater and pump-loop behaviour (the circuit is FOME's, but the layout is new);
  - CAN signal integrity;
  - thermal behaviour in the case;
  - EMC.
- **Cycle-accurate timing.** The firmware-in-the-loop runs are instruction-level: each instruction takes one clock,
  with no pipeline, flash wait states or bus contention (see
  [Full-firmware emulation](#full-firmware-emulation-expanded-circuit-and-board-checks-2026-11-02)). Peripheral timing
  runs at the real clock rates.
- **Load models.** Injector, idle-valve and alternator inductance and current are typical published values, not
  measured on Miata parts.
- **Two wires the sources can't settle:** the 1989-95 tach cavity (pinout finding 6) and the NB alternator field supply
  (M5). Both need a look at a car.
- **The new level shifter's enable timing** runs only on the real firmware (it isn't in the unit-test build). Check
  on the bench that the injector and idle outputs stay off from power-up until about 200 ms after the firmware starts.
