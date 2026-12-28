# Miata ECU — daughterboard rev 0.17 (routed, unverified)

125 × 70.5 mm, **4 layers**, a **castellated module**. All parts are on top. J1 (top edge: power and outputs) and
J2 (bottom edge: inputs, comms and the LSU 4.9 wideband sensor) are rows of 40 plated half-holes along the long edges,
2.54 mm apart. The module lies flat on the year-specific motherboard and is soldered to its lands JD1 / JD2, by
reflow or with an iron: no connectors, standoffs or screws.

## What changed in rev 0.17
Four layers instead of six. Same circuit, parts, places, outline and pinout as rev 0.16, so it goes on the same motherboards
(`scripts/daughter_rev17.sh`).
- **Layers:** the two inner signal layers are gone. F.Cu signals, In1 ground, In2 +3V3, B.Cu signals; both planes are unbroken.
- **Routed again:** 141 of 230 nets, on the outer layers. Every ground and +3V3 pad kept its own via, and the drivers, the clamps, the buck
  converter's switch node and the wideband heater kept their outer copper. The ground stitching is new.
- **Processor (2026-12-28):** U1 is the STM32F407VGT6 (C12345) again, as up to rev 0.11: JLCPCB has the most of it, and it is the cheapest. The STM32F405VGT6 is
  the first approved alternate ([ORDERING.md](../../ORDERING.md#4-check-stock-on-the-day)). Same pads, copper and firmware; only the parts list changed.
- **Ordering:** no filled or capped vias are needed (no via sits in or against a solder pad), and lead-free HASL is possible.
- **Heat:** the drain and clamp copper is on two layers instead of four.
  By the heat model at sustained 7200 rpm, soldered to a motherboard, the injector drivers reach 45 °C and the clamp TVSs 57 °C above the air (43 and 54 before).
  On a stock-wired 1989–93 car in batch mode at that load the clamps stay inside their rating up to 25 °C air (31 before), so the advice to
  run those cars sequentially matters more ([VERIFICATION.md](../../VERIFICATION.md#board-temperature)).
- Not built or tested.

## What changed in rev 0.16
Same parts, placement, pinout and motherboards as rev 0.15 (`scripts/daughter_rev16.py`).
- **A short on a sensor's 5 V wire no longer stops the engine.** The crank and cam pull-ups (through D35) hang on the board's own +5V.
  They hung on the protected harness 5 V (V5_EXT) with the throttle sensor, the temperature sensors and the add-on header's 5 V pin, so
  one chafed wire took the trigger signals too. D35 still blocks a crank or cam wire shorted to battery.
- **J102 is under solder mask.** The wideband processor's SWD pads are on the underside, 0.1 mm above the motherboard's ground copper, and were
  bare. They stay connected. To use them on a loose module, scrape the mask off.
- **Copper:** 13 mm of new +5V track with two vias, and D35's old feed is gone. Nothing else moved. Not tested on hardware.

## What changed in rev 0.15
A half-round notch in the middle of the right edge, so the module cannot be soldered on turned round. Same parts,
placement, pinout and signal routing as rev 0.14 (`scripts/daughter_rev15.py`).
- **How it works:** the notch has a 3.3 mm radius. The motherboard's D5 (SS34, about 2 mm tall) stands in it. Turned 180
  degrees, the module comes down on D5 and stays about 2 mm off its lands.
- **Copper:** one ground via and its stub were in the way and are gone, and the pours stop short of the notch. No signal
  track or via moved.
- **Motherboards:** it goes with rev 0.21 or later (1989-95), 0.17 or later (1996-97) and 0.18 or later (1999-2005), which have D5 there. It also fits the
  castellated motherboards before them, without the protection. **A rev 0.14 module does not fit the new motherboards:**
  D5 is under its edge.
- **Unchecked:** D5's height on a real board (data sheets say 2.0-2.44 mm), and nobody has tried a module the wrong way
  round ([mockup](../../mockups/2026-12_module-key/README.md)).

## What changed in rev 0.14
Silkscreen only: same copper, parts, placement and pinout as rev 0.13.
- **The status lights are named:** RUN (D1, green), COMM (D2, blue), WARN (D3, yellow), ERR (D4, red) and PWR (D5,
  green, the 3.3 V supply), each under its light, and so are the buttons, BOOT (SW1) and RESET (SW2); their
  references are on the assembly drawing (F.Fab).
- **No silkscreen on a pad, a part, other silkscreen or the board edge** (it had 404 such items, 125 of them KiCad
  silkscreen overlaps and 72 silkscreen on copper): references moved beside their parts, the rest to F.Fab, part
  outlines cut back where they met pads, other parts or text, and pin-1 marks on a pad moved to F.Fab
  (`scripts/daughter_rev14.sh`, `scripts/silk_clean.py`; the release check now fails a board with any). J4's
  reference, printed upside down, is upright.

## What changed in rev 0.13
- **Castellated edges instead of pin headers.** The long edges were cut through the centres of the J1 / J2 pin rows,
  so the 80 plated header holes (1.0 mm) are now plated half-holes on the edge, and the board is 125 × 70.5 mm
  (was 125 × 76). Each castellation's pad, on the top and bottom copper, is 1.6 mm along the edge and reaches 1.3 mm in
  from it; seven (J1-16, J2-6, -7, -8, -14, -15, -25) reach 0.85 mm, where a part or track sits close inside.
- **No headers, standoffs or mounting holes:** J1 / J2 were 1×40 male headers (C2977586) on the bottom, plugged into
  8.5 mm sockets on four M3 × 11 mm standoffs; H1-H4 were in the strips the cut removed. The module now sits about
  0.1 mm above the motherboard, on its solder joints.
- **Same parts, placement and routing as rev 0.12;** the JLC BOM and placement file are identical. The cut removed the
  40 GND stitching vias along the old edges, and 15 track ends that entered the pins were pulled in to keep 0.3 mm
  from the new edge (`scripts/castellate_daughter.sh`: `castellate_daughter.py`, `castellate_copper.py`,
  `backport_copper.py`). KiCad DRC: no errors, nothing unconnected; `jlc_fab_check.py` checks JLCPCB's castellation
  rules (0.6 mm drill, 0.6 mm between holes, 0.25 mm ring).
- **J102** (the wideband controller's SWD pads) stays on the bottom, so it can be reached only before the module is
  soldered down. It is a fallback: the wideband controller is programmed through the main processor and its ROM
  bootloader (rev 0.4 on). J3, the main processor's SWD pads, is on top.
- **Order with castellated holes** ([ORDERING.md](../../ORDERING.md)). Rev 0.13 goes with motherboard rev 0.16 or later (1989-95)
  or 0.12 or later (1996-2005), which have the lands. It does not fit the earlier, socketed motherboards, and an earlier
  daughterboard does not fit these.
- **Temperature:** the board model now includes the motherboard under the module (`board_thermal.py --flat`). The
  module runs 1-5 °C warmer than the old free-air figure, and the 9-13 °C the header pins were estimated to take away
  are gone: at sustained 7200 rpm, the processor is +43 °C on sequential cars and the hottest clamp TVS +119 °C on a
  stock-wired 1989-93 car in batch mode (+74 °C in sequential mode). Figures and limits:
  [VERIFICATION.md](../../VERIFICATION.md#board-temperature). Unmeasured.

## What changed in rev 0.12
- **Processor STM32F405VGT6** (C56621) instead of the STM32F407VGT6, for JLCPCB stock: the same die and datasheet
  without Ethernet and the camera port, neither used here. The rusEFI build is unchanged; the pin map is checked against
  ST's pin data for the F405 and for the F407 and F427, which fit the same pads (`firmware/tools/check_mcu_pins.py`).
- **CAN transceivers U10 / U106: NXP TJA1042T/3** (C132227) instead of the TCAN1042, pin for pin.
- Same routing, placement, outline and pinout as rev 0.11. Rev 0.12 went with motherboard rev 0.15 (1989-95) or 0.11
  (1996-2005); it fits the socketed motherboards from rev 0.13 / 0.9 on.

## What changed in rev 0.11
- **No via in or within 0.1 mm of any SMD pad.** The 200 vias that sat in the eight driver tab pads are now in the
  tabs' drain copper around the pads, and the other in-pad vias moved beside their pads with stubs as wide as the
  track they continue (`scripts/via_out_of_pad.py`, then `scripts/via_ripup.py` and `scripts/finish_route.py` where a
  via had no free spot). No filled vias are needed. `scripts/jlc_fab_check.py` now fails a release with a via in a pad.
- **R110 is 62 Ω (C17971),** not the 0.62 Ω part (C25341) that rev 0.9 and rev 0.10 list.
- Otherwise the same board as rev 0.10: same parts, placement, outline and pinout. Rev 0.11 goes with motherboard
  rev 0.14 (1989-95) or 0.10 (1996-2005).
- The change list behind this revision: [review/2026-11/NEXT-REV.md](../../review/2026-11/NEXT-REV.md).

## What changed in rev 0.10
Same outline, same J1/J2 pinout except J2-24 / J2-25; **six layers** instead of four. A rev 0.10 daughterboard goes
with motherboard rev 0.13 (1989-95) or 0.9 (1996-2005); it also fits the earlier motherboards, without the new
inputs. Background and numbers: `VERIFICATION.md`, [Rev 0.10](../../VERIFICATION.md#rev-010-six-layers-injector-clamps-card-socket-two-more-inputs-2026-11-13),
and the audit in `research/rev0.10_design_audit.md`.
- **Injector clamp per injector** (D42-D45 ES1D, D46-D49 1.5SMC16A): a fast diode from each injector driver's drain to
  a 16 V TVS that returns to the battery input. The turn-off energy goes there instead of through the driver's own
  clamp: 8.8 mJ per shot instead of 15.3 mJ with 20 mH injectors, peak 32 V instead of 43 V. The injector current
  takes about 0.16 ms longer to fall, so **check the injector dead time in the tune**. The TVS is Littelfuse's
  1.5SMC16A since 2026-11-15 (15.2-16.8 V, 150 °C junction): Vishay's TPSMC16A, the same voltages with a 185 °C
  junction, was named first but JLCPCB had none, nor any other part of this package rated above 150 °C. What that
  means for 1989-93 cars is under [Before ordering](#before-ordering), item 8.
- **1989-93 cars: one driver per injector wire** (2026-11-15, no board change). On the stock harness INJ1 and INJ2
  each work a wire with two injectors; INJ3 and INJ4 are not connected on the motherboard (its links R38 / R39 not
  fitted; up to rev 0.18, no shunts on JP1 and JP2). Before, a second driver sat in parallel on each wire.
- **220 Ω in series with each low-side driver input** (R152-R159): ST's VND7NV04 rating asks for at least 150 Ω.
- **microSD socket** J4 (Molex 47219-2001, hinged lid) on SPI2 with 47 kΩ pull-ups on every line but the clock.
  Rated -20 to +85 °C.
- **Two more inputs on J2-24 and J2-25** (a spare UART up to rev 0.9): flex-fuel sensor frequency (PC6, 10 µs filter)
  and nitrous arm (PC7, 100 µs filter), each through 10 kΩ and clamped to 3.3 V. The motherboard adds the sensor's
  pull-up and the switch's pull-down.
- **Check-engine lamp** driven from its processor pin directly (R160), outside the shared driver enable, so the
  firmware can light it on a fatal error.
- **Battery voltage** sensed at the battery input itself (was after the reverse diode and fuse, 0.3-0.4 V low).
- **Logic supply:** fuse F1 1.1 A hold (was 0.5 A), inductor L1 2.2 µH 7 A moulded, 100 nF (C71) at the buck
  converter's input pins.
- **Six layers:** F.Cu, ground plane, two inner signal layers, +3V3 plane, B.Cu. Every rev 0.9 part keeps its place
  except U14, F1, L1, the LED column (1.5 mm lower), the debug pads J3 and the two input clamps D36/D37 with their
  resistors. Inner copper is 15 µm against 35 µm outside, so the injector, valve, logic-supply and USB-supply nets
  stay on the outer layers; `scripts/track_current.py` checks every current-carrying track against its layer.
- **Heat:** each clamp TVS stands under its driver on its own copper column on all four signal layers (about
  176-196 mm² effective). A model of the whole board (`firmware/tools/board_thermal.py`) puts the board 23-31 °C
  above the air around it at sustained 7200 rpm with 20 mH injectors, the injector drivers 30-41 °C, the clamp TVSs
  43-52 °C and the processor 32-40 °C (sequential; 1989-93 cars run warmer, see `VERIFICATION.md`).
- **Routed from scratch** (`scripts/daughter_make.sh`): `route.py` in six-layer mode, then the new exact-geometry
  finisher `scripts/finish_route.py` for the connections and plane vias the grid router left. DRC: 0 unconnected,
  0 clearance errors.

## What changed in rev 0.9
Layout only; the circuit is rev 0.8's.
- **J1 back on the top edge, J2 on the bottom edge**, as up to rev 0.7, with the four mounting holes in the corners.
  The 16 mm strip of output drivers that rev 0.8 put above J1 now sits just below it: each VND7NV04 (Q1-Q8) stands
  with its tab up against its own J1 pin and its leads facing the level shifters, and the relay switches, the
  ignition diodes and pull-down switches and their resistors are mirrored the same way. Everything else keeps its
  rev 0.8 place and copper.
- **Drain copper** per driver: 84-100 mm² on F.Cu and 95-108 mm² on each of In2.Cu and B.Cu (the column now runs from the board edge down past the driver's leads), joined by 34-42 thermal vias (most in the tab pad; order them filled and
  capped). Estimated junction to ambient 48 °C/W, as in rev 0.8 (sequential injectors at 90 % duty, 7200 rpm, 85 °C ambient: 109 °C).
- **On the motherboards** the daughterboard sits 16 mm lower, centred top to bottom (42 mm from the top edge, as up to
  rev 0.7): JD1 and the upper standoffs are at their rev 0.7 places, JD2, the lower standoffs and the AUX header 16 mm
  lower. A rev 0.9 daughterboard needs a motherboard of rev 0.9 or later (1989-95; 1989-93 is now rev 0.11) or 0.7 (1996-2005).
- **Re-routed incrementally:** the rev 0.8 copper was kept everywhere except the nets of the moved parts
  (`route_eco.py`), which `route.py` routed again; four connections were finished by hand (`hand_route_all.py`).
  DRC: 0 unconnected, 0 clearance errors.

## What changed in rev 0.8
Fixes for what the rev 0.7 checks still flagged (`VERIFICATION.md`, [Rev 0.8](../../VERIFICATION.md#rev-08-driver-temperature-and-protected-outputs)):
driver temperature, unprotected relay and ignition outputs, the sensor 5 V, the LSU drive wires, the CAN transceivers
and the AUX UART. Existing designators are unchanged where the part stays; new parts have new numbers.
- **Board 16 mm taller (125 × 76 mm).** The new strip along the top edge, above J1, sits over free motherboard space
  on every year (nothing on any motherboard is under it). J1, J2 and the four holes keep their places relative to each
  other, so the motherboards' sockets and standoffs don't move.
- **Low-side drivers Q1-Q8: ST VND7NV04** (DPAK, C155605) instead of the NCV8406A (SOT-223): 60 mΩ instead of 90-210,
  a 200 mJ clamp rating and 2.1 °C/W junction to case. They stand in the new strip, each with its tab down onto its
  own J1 pin, on a column of drain copper on F.Cu, In2.Cu and B.Cu (about 300 mm² per driver over the three layers)
  joined by 28-34 thermal vias, most of them inside the tab pad (`scripts/tab_copper.py`). Estimated junction to
  ambient 48 °C/W (rev 0.7: 109). Sequential injectors at 90 % duty, 7200 rpm, worst-case Rds(on): 84 °C at 60 °C
  ambient, 110 °C at 85 °C (rev 0.7: thermal shutdown). This is the "heat sink": copper and vias, no bolt-on part,
  since the board sits flat in the stock case. **Order the board with the vias epoxy-filled and capped** (JLC's
  via-in-pad process) so solder doesn't wick away from the tabs.
- **Relay, lamp and tach outputs: seven ZXMS6004FF protected low sides** (Q9-Q15, Diodes IntelliFET: current limit,
  thermal shutdown, 60 V clamp) instead of the ULN2003, driven at 5 V by a second SN74LVC4245A (U12) on the same
  enable as the other drivers, with 10k pull-downs (RN2, RN3). A relay or lamp wire shorted to battery now limits
  instead of burning a ULN channel.
- **Ignition outputs protected:** each TC4427 channel sources through its 100 Ω (now 1206) and a B5819W Schottky
  (D31-D34), and a ZXMS6004FF (Q16-Q19, gates from a 74HCT04, U13) pulls the output low. A coil wire shorted to battery
  just reverse-biases the Schottky. R144-R147 (3.3k, 1206) give the spark edge a defined fall with the pull-down off;
  3.3k keeps them inside their rating with a coil wire held at 24 V.
- **Protected harness 5 V:** a second TLS115 (U14) tracking +5V, out on J1 pin 13 (was a ground pin) to the harness's
  sensor 5 V cavities and the AUX header. The first TLS115 now feeds only the MAP sensor on the motherboard, so a
  sensor 5 V wire shorted to battery no longer takes the MAP reading or back-feeds the board. CLT/IAT bias from it;
  the hall pull-ups from it through a common-anode Schottky pair (D35), so a crank or cam wire shorted to battery
  puts nothing into its pull-up.
- **+3V3 shunt clamp:** a TL431 (U15) at 3.56 V drives a BCP53 PNP (Q20) that sinks fault current pushed into +3V3
  through the input clamps, with 2 × 100 µF bulk (C63, C68). Simulated with 1 A pushed in: 3.93 V peak for the first
  microseconds, then 3.56 V (the MCUs' absolute maximum is 4.0 V).
- **LSU drive wires:** F2 (0.1 A PTC) in the VM wire, Schottky clamps from the pump (D40) and virtual-ground (D41)
  drive nodes to +3V3, R108-R110 in 1206 and R137 22k. A short of IP, RT or VM to battery no longer reaches U101's
  outputs or the F103; the 1206 resistors take the short while it lasts (check or replace them after one).
  Firmware: VM_RESISTOR_VALUE 11.6 Ω (R109 + F2).
- **CAN: TI TCAN1042V-Q1** (U10, U106) instead of the SN65HVD230: ±58 V bus fault protection and −40 to 125 °C.
  Supplied from +5V (C67, C122), with 3.3 V I/O.
- **AUX UART:** 10k series resistors (R139, R140) and BAT54S clamps (D36, D37) on PC6/PC7.
- **Battery and ignition sense:** BAT54WS clamps D38/D39 on the dividers' ADC nodes.
- **Switch inputs: 22k/10k dividers** (was 33k): a 12 V signal at 9 V cranking now gives 2.81 V at the MCU, above ST's
  tested 2.31 V threshold. The hall series resistors R61/R63 are 0603.
- **Status LEDs:** comms and warning moved from PD13/PD14 to PC8/PC9 (PD12 run and PD15 error unchanged); the four
  adjacent PD pins left no way out for the fourth LED line. The board firmware is updated to match.
- **Re-routed incrementally** from the rev 0.7 copper (the old layout moved down 16 mm, `scripts/route_eco.py`), then
  `route.py`'s finish passes. The last connections around the wideband MCU and the LED lines were routed by hand
  (`scripts/hand_route.py`, chained by `hand_route_all.py`; a few short nets ripped up and rerouted in a better order),
  and `scripts/clean_dangling.py` removed the stubs that left. DRC: 0 unconnected, 0 clearance errors.

## What changed in rev 0.7
Fixes for the findings of the 2026-11-02 expanded circuit simulation and fault checks (`VERIFICATION.md`, findings
N1-N9). Existing designators are unchanged; new parts have new numbers.
- **U4 is an ST LDL1117S33R** (low dropout, same SOT-223 pinout) instead of the AMS1117-3.3. With about 1 V of dropout,
  the AMS1117 let the wideband MCU's VDDA (REF3033) run up to 0.95 V above its VDD while +5V rose or fell (power-up,
  key-off, crank dips; ST allows 0.3 V). The new part also keeps +3V3 up through an ISO 16750-2 level II crank, and
  is rated from -40 C.
- **D30 (BAT54WS) from the wideband MCU's VDDA to +3V3.** The low-dropout regulator alone still let VDDA lead VDD by
  about 0.8 V at key-off and in a slow brown-out, when the REF3033 holds up longer than +3V3; the Schottky caps the
  difference at about 0.25 V in every case simulated.
- **Clamps on the eight analog inputs:** D19-D26 (BAT54WS Schottky) from each AN_ node to +3V3, after the 5.6k. A
  sensor wire shorted to battery put 9.2 V on its MCU pin; now about 3.55 V, with 1.9 mA into +3V3 instead of the
  MCU. The 5.6k series and the CLT/IAT 2.7k bias resistors are now 0603. A Schottky leaks a little into the input
  when the sensor reads near 0 V, more when hot: estimated 5 mV at the sensor at 60 °C (up to about 46 mV with a
  worst-case part). Compare TPS and CLT readings with a meter on a hot day.
- **Clamps on the three 12 V switch inputs:** D27-D29 (1N4148WS) to +3V3, as on the hall inputs (a battery-fed switch
  closed during a load dump overdrove the pin). D27/D28 stand between the series resistors; D29 lies below the VR2
  parts.
- **Hall input resistors in 0603:** a crank/cam wire shorted to 14.4 V puts 88 mW into its 1k pull-up. The pull-ups
  now stand vertically beside their 4.7k series resistors to fit the larger size.
- **Knock input:** R138 (2.2k) ahead of the coupling cap C44, so a knock wire shorted to battery no longer couples a
  14 V step straight into the op-amp's input diodes.
- **Wideband sense inputs:** R137 (10k) feeds the Nernst buffer (U101 pin 10) from the LSU_UN wire, and F103 PA1 is no
  longer wired to LSU_VM (the firmware never sampled it). A UN or VM wire shorted to battery no longer reaches those
  inputs directly. The pump and virtual-ground drive paths can't take series resistance, so a short of IP, RT or VM
  to battery still damages U101 (inherited from the FOME module).
- **Injector driver copper:** OUT_INJ1-4 copper zones on both outer layers around Q1-Q4's tabs (86-90 mm² each), with
  17-21 thermal vias each. Estimated junction-to-ambient 109 °C/W instead of 130. This helps but doesn't remove the
  limit: at sustained 90 % injector duty a driver still reaches thermal shutdown at 85 °C ambient (1989-93), and on
  the sequential years, where each driver also absorbs its injector's turn-off energy, already at 60 °C near 7200 rpm.
  See VERIFICATION.md, N8.
- **Re-routed incrementally:** only the nets around the changed parts were routed again; the rest of the rev 0.6
  copper is unchanged. DRC: 0 unconnected, 0 clearance.

## What changed in rev 0.6
- **Wideband MCU: STM32F103C8T6** (U102, LQFP-48) instead of the STM32F042K6T6, which has been scarce for years and
  was down to about 100 at JLCPCB/LCSC; the F103C8T6 has over 200k there. The module's analog front end is unchanged.
  - Pins: ESR drives and LEDs face left, heater PWM / battery sense / pump PWM / BOOT1 right, CAN and the
    programming UART up, analog inputs down (`scripts/wideband.py`, U2_PADS).
  - New parts: an 8 MHz crystal Y101 with 33 pF loads C119/C120 (the same crystal as the main MCU's; keeps CAN
    timing in spec over temperature), R135 holds BOOT1 low, C121 decouples the third VDD pin.
  - Programming link unchanged: PD8/PD9 to the F103's USART1 (PA10/PA9), PD10 to BOOT0, PD11 to NRST.
  - Firmware: rusEFI's wideband controller with this board's port (`firmware/wideband/miata_f1`), carried by the
    main firmware and written with "Flash on-board wideband". rusEFI's own over-CAN wideband update is for the F042
    module and does not apply.

## What changed in rev 0.5
The fixes from the verification review (`VERIFICATION.md` in the repository root). Existing designators are unchanged;
new parts have new numbers.
- **Parts JLCPCB stocks (rev 0.5b).** JLCPCB's BOM check found ten lines short of stock. The replacements fit the
  same footprints; details in `VERIFICATION.md`.
  - Q1-Q8: onsemi **NCV8406A** (SOT-223, same pinout, 60-70 V active clamp, current limit and thermal shutdown)
    instead of the AUIPS2041L.
  - F1: TECHFUSE nSMD050-33V (33 V rating). D11/D12: Littelfuse SMAJ33A. L1: FH CMI322513U2R2KT.
    Status LEDs: Hubei KENTO KT-0603 G/B/Y. C103: YAGEO 33 nF 50 V. R110: 62 Ω (was 61.9 Ω, inside its 1 % tolerance).
  - VR inputs (spares, no Miata year uses a VR sensor): U9 is now a **LM2903** dual comparator (TI, onsemi, UMW and
    others make it) instead of the MAX9926, which is out of stock everywhere. Each input gets a BAT54S clamp to GND
    and +5V and 100k to a 1.65 V bias, and each output 1M of hysteresis (D15-D18, R73-R80, C60). The board was
    re-routed for these parts; `scripts/daughter_patch.py` adds the one track the autorouter left open (HALL1,
    through a via under the MCU) and nudges AN_AUX3 clear of the new clamps.
  - `fab/jlcpcb_cpl.csv` now uses the gerbers' own coordinates (no offset), with JLC's rotation corrections for
    SOT-223, TO-252, SOT-23, SOIC, TSSOP, LQFP and the resistor arrays, read off JLC's placement preview.
  - From the parts-availability review: D6 is now Littelfuse's SMCJ30A and D9 a Diodes B360A (both mainstream
    parts stocked at JLCPCB and US distributors; same footprints and ratings).
  - U105's footprint is named SOT-23-5 to match the AD8628ARTZ (identical pads), and SW1/SW2 share one BOM line.
- **5 V drive for the low-side drivers.** The rev 0.4 drivers (AUIPS2041) are specified at a 4-5.5 V input, and
  rev 0.4 drove them at 3.3 V.
  - U11 (SN74LVC4245A, DIR low: B → A) now drives Q1-Q8 from the MCU's control pins.
  - Its output enable is pulled up (R71), so the injectors, idle valve, VVT, boost and alternator stay off through
    reset, boot, the bootloader and DFU. The firmware enables them on **PA8** (open drain, active low) once every
    output is configured. This also covers PB3/PB4's power-up states (SWO trace, JTAG pull-up).
  - R19-R26 now pull the driver side low. The firmware parks unused control pins with the MCU's pull-downs
    (rusEFI's own idea of an unused pin is a pull-up, which would turn the driver on).
- **BOOT1 (PB2) pulled low** (R72), so ST's USB DFU bootloader starts reliably.
- **No relay back-feed.** The ULN2003's COM pin goes to an SMAJ33A TVS (D11, 36.7-40.6 V breakdown) instead of
  +12V. A battery-fed relay coil (the 2003-05 main relay) can no longer power the ECU through the clamp diodes with
  the key off. Relay kick-back clamps at 43 V at most (ULN2003 limit 50 V), and the TVS stays off through a 35 V load
  dump on the relay feeds.
- **Fused, clamped logic supply.** D7 (battery) and D8 (ignition wake) feed F1 (0.5 A PTC), then D12 (SMAJ33A) on +12V.
  - This keeps the buck under its 44 V maximum in load-dump and ISO pulse tests, and clamps the ignition path too.
    D12's breakdown sits above the 35 V load-dump clamp, so the input TVS D6 takes that energy and D12 only sees fast
    spikes.
  - An internal short trips F1 instead of waiting on the car's fuse.
  - C16 is now 10 µF / 50 V, D9 is a 60 V 3 A Schottky (Diodes B360A), and C59 adds buck output capacitance.
- **Crank/cam input clamps.** D13/D14 (1N4148WS) clamp PE7/PE8 to +3V3. These 5 V-tolerant pins have no clamp of
  their own, so a crank/cam wire shorted to battery would otherwise destroy them.
- **Buck inductor L2** is now a Sunlord MWSA0603S-100MT (7 × 6.6 mm, 5.5 A saturation), above the LMR14020's
  3.8 A maximum current limit. The old 5 × 5 mm part saturated at 3.5 A.
- **Crystal load caps** C13/C14 are 33 pF (were 22 pF) to match the 20 pF crystal.
- The Tag-Connect SWD pads J3 moved right of the MCU to make room for U11.

## What changed in rev 0.4
- **Both MCUs flash over the one USB-C port.** The main MCU now has a programming link to the wideband MCU (U102):
  | Main MCU (U1, STM32F407) | Wideband MCU (U102, STM32F042) | Job |
  |---|---|---|
  | PD8 (USART3 TX) | PA10 (USART1 RX) | data to the wideband's ROM bootloader |
  | PD9 (USART3 RX) | PA9 (USART1 TX) | data back |
  | PD10 | BOOT0 (10k pull-down kept) | high = start ST's ROM bootloader at the next reset |
  | PD11 (open drain) | NRST | reset |

  The F042's built-in ST bootloader listens on USART1 (PA9/PA10), pins the FOME firmware doesn't use. The main MCU raises
  BOOT0, pulses reset and then speaks ST's serial bootloader protocol (AN3155) to write the FOME firmware.
  - **Flow:**
    1. Flash rusEFI to the main MCU over USB-C (hold BOOT, tap RESET: ST's DFU bootloader).
    2. With the engine off, press "Flash on-board wideband" in TunerStudio (Popular Vehicles) or type
       `wbo_uart_flash` in the rusEFI console. rusEFI writes the wideband image it carries and reads it back.
    3. After that, rusEFI keeps PD10 low and PD11 released, and the wideband runs normally on CAN.
  - **Firmware:** `firmware/board/wideband_uart_flash.cpp` in the miata-ecus repository (compiles, not yet run on
    hardware).
  - **Fallback:** the J102 Tag-Connect SWD pads stay as a fallback.

## What changed in rev 0.3
- **Wideband controller laid out in this board's own style.** Rev 0.2 copied the FOME module's layout as a framed
  block (dense, mixed part angles, its own track style). Rev 0.3 keeps the identical circuit, parts, values and refs,
  but places and routes them like the rest of the board:
  - every part at 0 / 90°, in rows and columns next to the IC pins they serve;
  - the MCU (U102) at 90° so its analog pins face the analog front end, its CAN pins face the transceiver (U106,
    above it) and its heater-PWM / battery-sense pins face right;
  - the quad op-amp (U101) and its network directly above J2's LSU pins 33–36, with the op-amp feedback parts
    standing across the two pins they join; the current-sense amp (U105) right of the MCU;
  - the heater switch (Q101) over J2 37–40 with hand-planned 1 mm copper: its source lead straight onto pin 40, the
    drain from the tab between the leads onto pin 38; pins 37/38 and 39/40 are paired on the bottom layer;
  - routed by the same router as the rest of the board; the silkscreen frame and "WIDEBAND" title are gone.
- **Labels:** the block's ICs show their references like the rest of the board; the LEDs keep their HTR / OK / ACT
  labels. The BOOT / RESET switch labels moved below the switches (they overlapped the status-LED labels).
- **Bottom-side SMD pads** (the J102 Tag-Connect) now get their own plane vias from the router.

## What changed in rev 0.2
- **On-board wideband controller.** The complete FOME / rusEFI open-source wideband controller (MIT licence, github.com/mck1117/wideband, `board_module` rev C) is now on this board.
  - Its proven 4-layer layout was transplanted as a block. The parts, tracks, vias and heater pours are rotated into place, and its pad geometry was copied exactly.
  - Its stack-up matches this board: In1 GND, In2 +3V3.
  - The module's sensor-side header row lands exactly above J2 pins 33–40, so the LSU lines drop straight down into the header.
  - Changes to the module:
    - It runs from this board's +3V3 plane, so its LDO and power LED are removed.
    - The CAN ID straps are left open (rusEFI sets the index over CAN).
    - The pump-loop 33 nF cap is X7R instead of Y5V.
    - An SN65HVD230 (U106) puts it on the same CAN bus as the main MCU.
  - Refs are the module refs + 100. Module R31 is R131 here, so the block reads straight against the FOME schematic.
- **J2 pins 33–40** are now the LSU 4.9 group, listed below.
  - These pins came from SWD, BOOT0, +3V3 and +5V, which were removed from the header, and from two GND pins.
  - SWD stays on the Tag-Connect pads (J3), and BOOT/RESET are on the buttons.
- **F407 SWD pads (J3)** moved to the MCU's top-right corner. BOOT/RESET moved under the LED column.
- **LCSC fixes from a full part-number check:**
  - 2.7k 0402: C25770 was a 270k part. It is now C25885.
  - FB1: now C80165, the BLM18PG221SN1D.
  - U3: now C3743696, the TLS115B0EJ.
  - L1: now C223413, the Taiyo Yuden LBC3225T2R2MR (930 mA). The old part was a 320 mA signal inductor.

| J2 pin | Signal | | J2 pin | Signal |
|---|---|---|---|---|
| 33 | LSU_UN (Nernst cell) | | 37, 38 | LSU_HTR_N (heater low side) |
| 34 | LSU_RT (trim) | | 39, 40 | HTR_GND (heater current return; the motherboard ties it to GND) |
| 35 | LSU_VM (virtual ground) | | | |
| 36 | LSU_IP (pump current) | | | |

## Files
| Path | What |
|---|---|
| `miata_ecu_daughter.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 7.0.11 project: root schematic, board (opens in 8/9) |
| `mcu / power / outputs / inputs / connectors / wideband .kicad_sch` | Schematic sub-sheets, one per functional block |
| `miata_ecu_daughter_schematic.pdf` | All schematic pages as a PDF |
| `fab/miata-ecu-daughterboard-rev0.17_jlcpcb_gerbers.zip` | Gerbers + drill files for JLCPCB (4-layer, castellated holes) |
| `fab/miata-ecu-daughterboard-rev0.17_jlcpcb_bom.csv`, `fab/miata-ecu-daughterboard-rev0.17_jlcpcb_cpl.csv` | JLC assembly BOM and placement file: every part |
| `fab/miata-ecu-daughterboard-rev0.17_self_order_bom.csv` | What you order and fit yourself: nothing since rev 0.13 (J1 / J2 are castellated edges), so it has only its header row |
| `fab/drc_report.txt`, `fab/track_current.txt` | KiCad DRC; track width against current, layer by layer (`scripts/track_current.py`) |
| `miata_ecu_daughterboard_parts.xlsx` | Parts list by function, J1/J2 pinout, MCU pin map |
| `../scripts/` (repo top level) | The design source: `design.py` (parts + netlist), `placement.py`, `build_pcb.py`, `route.py`, `wideband.py` (the wideband circuit, mapped from the FOME module in `wideband_ref/` under its MIT licence), `wb_clean.py` (its rev 0.3 placement and heater copper; `wb_preview.py` draws a placement preview), `wb_build.py` (the rev 0.2 transplant, kept for reference), `daughter_finish.py`, `tab_copper.py` (the drivers' drain copper), `hand_route.py` / `hand_route_all.py` / `clean_dangling.py` (the rev 0.8 hand routes and cleanup) |

The schematic and the board are both generated from `scripts/design.py`. The schematic's exported
netlist was checked pad-by-pad against the board's netlist (1024 pads, 0 differences), and every
footprint on the board is linked to its schematic symbol, so Update PCB from Schematic and
cross-probing work.

The schematic is drawn with real wires. Each local circuit is wired out the way you would draw it by
hand: input dividers, driver channels, the buck converter, the LDOs, the knock amp, the VR
conditioner, the crystal, reset and BOOT0, the LEDs and the decoupling banks. Every MCU supply pin is
tied to a +3V3 or GND rail. Net labels are only used where a signal leaves its block, i.e. at MCU
pins, header pins and signals going to another sheet. Global labels (flag shape) cross sheets; plain
labels stay within one sheet. Board nets carry the same names (sheet-local nets show up as e.g.
`/Power/BUCK_FB`), so Update PCB from Schematic changes nothing.

Rebuild: `LAYERS=6 scripts/daughter_make.sh <workdir>` (build, route, the exact-geometry finisher, header flip,
finishing, DRC; about an hour), then
`scripts/daughter_release.sh <workdir>/finished.kicad_pcb <outdir>` (wired schematic, schematic-vs-design netlist
check, board relinked to the schematic, DRC, JLC files, PDF, parts workbook, renders).
Rev 0.10 was routed from scratch by that script, with no hand work: `route.py` in its six-layer mode leaves a few
connections, and `finish_route.py` joins them on the real copper. The released board is that run's output.
Rev 0.9 was routed from the finished rev 0.8 copper (`route_eco.py` against the rev 0.8 placement, keeping every net
whose parts didn't move), then finished the same way. Rev 0.8 was not routed from scratch: `route_eco.py` (with `DY=16`) carried the rev 0.7 copper over, `route.py` finished
it, then `flip_headers.py`, `daughter_finish.py`, the hand routes (`hand_route_all.py` with the open connections DRC
lists), `clean_dangling.py` and `daughter_patch.py`. A from-scratch `daughter_make.sh` run gives a different layout
that needs the same hand finishing.

## Stack-up and rules
- **Layers:** F.Cu signal / In1.Cu solid GND / In2.Cu solid +3V3 / B.Cu signal, 1.6 mm, JLCPCB's standard four-layer
  stack. GND pours fill the free area of the two signal layers.
- **Copper:** 1 oz outside, 0.5 oz inside (JLCPCB's default, 15 µm finished). The track-current check assumes that:
  don't order thinner, and thicker inner copper only helps.
- **Tracks:** 0.2 mm signal track with 0.15 mm clearance. Power tracks are 0.4–1.0 mm (injector and solenoid outputs
  0.8 mm). The injector, valve, logic-supply and USB-supply nets run on the outer layers only.
- **Vias:** 0.6 mm with a 0.3 mm drill, all through vias. Rev 0.10 has vias in the DPAK tabs and in the clamp TVS
  pads and relies on JLCPCB's fill and cap; from rev 0.11 no via sits in or against an SMD pad, so plain tented vias
  do.
- **Ground and 3.3 V connections:** every GND and +3V3 SMD pad drops to its plane through its own via (from rev 0.11
  beside the pad, on a short stub).
  - The MCU supply pins go inward to vias under the package.
  - About 240 GND stitching vias sit on a 3 mm grid.
- **DRC:** 0 clearance errors, 0 unconnected items. Warnings remaining:
  - Courtyard overlaps (101) on tightly packed parts. The copper clearances pass and no pair of parts is under
    JLCPCB's recommended spacing (`scripts/jlc_spacing.py`).
  - Notes that a footprint differs from the library's copy, or that the library is not installed.

## Circuit summary (topologies follow rusEFI hellen-one modules)
| Block | Parts |
|---|---|
| MCU | STM32F407VGT6 (1 MB flash, rusEFI F4 target; [approved alternates](../../ORDERING.md#4-check-stock-on-the-day)), 8 MHz crystal, 4 status LEDs (PD12, PC8, PC9, PD15), BOOT/RESET buttons, Tag-Connect TC2030 SWD pads |
| Power | SMCJ30A load-dump TVS → SS34 reverse diode (and B5819W ignition wake) → 1.1 A PTC → SMAJ33A TVS → 2.2 µH → LMR14020 5 V buck. Two TLS115 protected 5 V supplies (MAP sensor; harness sensors on V5_EXT). LDL1117 3.3 V (low dropout), TL431 + BCP53 shunt clamp on +3V3. USB VBUS can power it on the bench. |
| Injectors / IACV / VVT / boost / alternator | 8× VND7NV04 protected low sides (DPAK, 60 mΩ) on drain copper columns with thermal vias, driven at 5 V by an SN74LVC4245A through 220 Ω each. Its output enable (PA8) is pulled off until the firmware runs; pull-downs on both sides. Each injector driver has a turn-off clamp: ES1D to a 1.5SMC16A that returns to the battery input |
| Relays, CEL, tach, spare | 7× ZXMS6004FF protected low sides (current limit, thermal shutdown, 60 V clamp) driven at 5 V by a second SN74LVC4245A on the same enable; the check-engine lamp's switch takes its gate from the processor pin directly |
| Ignition (COP / smart coils) | 2× TC4427 sourcing through 100 Ω and a B5819W Schottky per channel; a ZXMS6004FF per channel (gates from a 74HCT04) pulls low, 3.3k to ground. Pulled down at the inputs |
| Crank / cam | LM2903 dual comparator for VR sensors (two 5.1k resistors per leg, 1 nF differential, BAT54S clamps, 1.65 V bias, 1M hysteresis). Spare: Miatas use hall/optical sensors on the hall inputs |
| Sensors | 8× 0–5 V inputs with a 5.6k/10k divider, 10 nF and a Schottky clamp to 3.3 V. CLT and IAT have 2.7k pull-ups to sensor 5 V. |
| Knock | 2.2k series, then an LMV321 AC-coupled gain stage (≈5.7×), biased at 1.65 V |
| Digital inputs | 2 hall (1k pull-up from the board's +5V through a Schottky, rev 0.16; from V5_EXT before, 4.7k series, clamped to 3.3 V), 3 switch inputs (12 V → 22k/10k, clamped to 3.3 V), flex-fuel frequency and nitrous arm (10k series, 1 nF / 10 nF, clamped to 3.3 V) |
| Comms | TJA1042T/3 CAN (TCAN1042V-Q1 in rev 0.8 to 0.11), USB FS |
| Logging | microSD socket (Molex 47219-2001) on SPI2, 47k pull-ups, 10 µF + 100 nF at the socket |
| Wideband (LSU 4.9) | FOME/rusEFI controller circuit with an STM32F103C8 (8 MHz crystal) running rusEFI's wideband firmware (board port in `firmware/wideband`), MCP6004 (virtual ground, pump driver, Nernst sense and buffer), AD8628 pump-current sense, REF3033 reference, VND14NV04 protected heater low side, TJA1042T/3 on the shared CAN bus. Rev 0.8: PTC in the VM wire, Schottky clamps on the pump and virtual-ground drive |

## rusEFI board-config notes
- **Analog inputs:** divider ratio 1.56 on the eight sensor inputs. The battery and ignition dividers are (33k + 6.8k)/6.8k = 5.85.
- **Knock:** PA3 (ADC3_IN3).
- **CAN:** CAN2 on PB12 (RX) and PB13 (TX).
- **Flex fuel / nitrous:** PC6 (J2-24) takes a flex sensor's frequency, PC7 (J2-25) the nitrous arm switch. Up to rev 0.9 these pins were USART6.
- **microSD:** SPI2 on PB10 (SCK), PB14 (MISO), PB15 (MOSI), chip select PD13.
- **USB:** PA11 / PA12.
- **Crank/cam:** VR1 (crank) on PE13, VR2 (cam) on PE12. The comparator output is high while the harness − leg is above the + leg, which is why the legs are swapped on J2. Wire VR sensors with both legs to the ECU (not one grounded at the engine).
- **Low-side enable:** PA8, open drain, low = enabled (the board firmware handles it).
- **Pin map:** the full pin map is in the spreadsheet's "MCU Pin Map" tab.
- **Wideband:** in TunerStudio, enable the rusEFI CAN wideband. The controller answers at index 0, the default.
  - Flashing goes through the main MCU: USART3 on PD8 (TX) / PD9 (RX) to the F103's ROM bootloader, PD10 = its BOOT0,
    PD11 = its reset (open drain); its BOOT1 is held low by R135. In normal running, keep PD10 low and PD11 released.
  - The firmware is rusEFI's wideband controller built for this board (`firmware/wideband`). If a flash fails, flash again: the
    F103's ROM bootloader cannot be erased. SWD (J102, on the bottom) needs a loose module, and the mask scraped off its pads (rev 0.16).

## Before ordering
1. **LCSC numbers.** Every number was looked up against LCSC/JLCPCB in rev 0.2, and three wrong ones were fixed; the rev 0.10 parts were looked up on 2026-11-13 (`research/rev0.10_design_audit.md`). Still check stock for the extended parts when you order. **The clamp TVS D46-D49 is Littelfuse 1.5SMC16A (C1973780): 2,709 in JLCPCB's stock list on 2026-11-15.** If it is out, any SMCJ14A or SMDJ14A fits the same pads and passes the same simulation (15.6-17.2 V, 150 °C): Diodes Inc. SMCJ14A-13-F (C135134, 2,862) or Brightking SMDJ14A/TR13 (C310102, 7,830). Not a 13 V or 15 V type: the first conducts with the battery reversed, the second clamps too late. Vishay's TPSMC16AHE3_B/H (C1982018, 185 °C) can be fitted by hand where it can be bought; JLCPCB had none (`VERIFICATION.md`, Rev 0.10).
2. **Part rotations.** Check every rotation in JLC's assembly preview ([ORDERING.md](../../ORDERING.md#3-check-the-placement-preview) lists the ones not yet seen). JLC's footprint orientation differs from KiCad's for some packages (SOT-223, SOIC, QSOP). New in rev 0.10 and never checked there: the card socket J4, the clamp TVSs and diodes.
3. **Ignition outputs.** The 10 nF caps from the hellen ignition outputs were left off to keep the column tidy. If you want them back, add them on the motherboard next to the coil connector.
4. **Castellated holes.** Choose castellated holes on the order page (an extra charge); without it the fab may route the
   edges plain and leave no plating in the half-holes. JLCPCB's castellation rules: 0.6 mm minimum drill (these are
   1.0 mm), 0.6 mm between holes (1.54 mm here), 0.25 mm ring. Check in their preview that the 80 half-holes on the long
   edges show as castellations, and that their four-layer process offers the option on the day.
5. **Schematic and layout review.** No person has reviewed the schematic yet. The wideband *circuit* is the proven FOME design, but since rev 0.3 its *layout* is new to this board, so it no longer inherits the module's proven layout. Bring up the wideband on the first boards before relying on it (heater control, pump current, and lambda reading against a known sensor).
6. **Wideband first flash.** It goes through the main MCU (rev 0.4), so no extra cable is needed: the board's rusEFI firmware has the programming feature (`wbo_uart_flash`). If it fails, run it again.
7. **JLCPCB guidelines.** Every board passes JLCPCB's recommended part-to-part spacing per package pair
   (`scripts/jlc_spacing.py`; no two parts' pads closer than 0.25 mm) and its published PCB capabilities
   (`scripts/jlc_fab_check.py`: track width, via and hole sizes, PTH rings, 0.45 mm from a pad hole to any other hole,
   copper 0.2 mm from the edge except the castellations, silkscreen lines 0.15 mm and text 1.0 mm, applied by `scripts/silk_jlc.py`). Both run
   in the release scripts. KiCad still reports courtyard overlaps (101) where small parts sit closer than their
   courtyards allow; the bodies clear and the pad spacing meets JLC's table. When ordering assembly, let JLC add the
   edge rails and fiducials (the boards have none of their own), and look at their DFM report and 3D preview.
8. **Temperature at full load.** A model of the module soldered to its motherboard puts the injector drivers 45 °C, the clamp TVSs 57 °C and the processor 43 °C above the air around the board at sustained 7200 rpm with 20 mH injectors (sequential; more on 1989-93 cars: [`VERIFICATION.md`](../../VERIFICATION.md#board-temperature)). The clamp TVSs are 150 °C parts: on 1994-2005 cars, and on 1989-93 cars converted to one wire per injector (`INSTALL.md`), they stay inside that to 96 °C around the board. On a stock-wired 1989-93 car one driver and one clamp work each pair of injectors (as on rusEFI's and Speeduino's boards), and that clamp takes both injectors' energy twice per cycle: the model gives 31 °C at a sustained 7200 rpm and 59 °C at 5000 rpm with 20 mH injectors, 85 °C at 7200 rpm with 8 mH. Sequential mode on that wiring gives 76 °C. It is a model: measure a board at full load before track use. **Measure one injector's inductance** (LCR meter, injector unplugged): the clamp heat scales with it, and it is not known for Miata injectors.
9. **Filled vias (rev 0.10 only; rev 0.11 has no via in a pad).** The board has vias in the DPAK tab pads and in the clamp TVS pads. JLCPCB fills and caps the vias of a six-layer board by default; check that the order says so (epoxy filled and capped). Open vias in those pads would wick solder away.
10. **After an LSU wire short to battery,** check R108 (47 Ω, C17969) and R110 (62 Ω, C17971), both 1206: they burn so that U101 doesn't, and the wideband is dead until they are replaced ([BUILD.md](../../BUILD.md#6-flash-the-on-board-wideband)).
11. **Four-layer order:** 1.6 mm, JLCPCB's standard four-layer stack, 1 oz outer and 0.5 oz inner copper, lead-free HASL, vias **Plugged**.
