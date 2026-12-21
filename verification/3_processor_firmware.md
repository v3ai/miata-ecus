# Track 3: processor and firmware

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Processor, clocks, boot, USB, CAN, microSD

- **MCU-01 Main processor watchdog.** Nothing in the board build sets one up, and whether the pinned rusEFI enables it
  for this build was not confirmed. A hang with the drivers enabled holds an injector open (flooded cylinder,
  hydrolock, fuel in oil), a coil on, or the 2003-05 main relay on. Check: rusEFI at the pinned commit; force a hang
  on the bench or in emulation. In the repo: accepted in the safety table "as on any ECU", never checked. Raised in 2
  of 3 reviews.
  **State: OPEN**
- **MCU-02 The firmware is built for an F407 and has never run on a real F405.** Only the emulator (an F407 model) ran
  the image; the car board had an F407. Check: one real F405: boot, USB, CAN2, ADC3, SPI2. In the repo: noted in
  board.mk, open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MCU-03 STM32F427 named as a second source on the same pads:** different die and flash layout on an F407 build; may
  not boot or may mishandle flash sectors. In the repo: recorded as "bench it before shipping", not done. Raised in 1
  of 3 reviews.
  **State: OPEN**
- **MCU-04 BOOT0 runs 14 mm on the module's bottom copper, 0.1 mm above motherboard tracks** (on 1996-97 injector,
  main-relay and switch tracks pass under it). An injector edge coupled into it during a brown-out reset could start
  the ROM bootloader: ECU silent until power-cycled. Check: layout, scope BOOT0 with injectors firing. In the repo:
  not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MCU-05 Twelve other pads with bottom-side mask openings on the module sit over motherboard copper,** and
  bottom-side via tenting is not confirmed in the order notes. Shorts under the module cannot be inspected. Check:
  list the openings and overlay each motherboard. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MCU-06 Crystal circuits (both MCUs):** 33 pF load capacitors for a 20 pF crystal assume about 4 pF stray; no
  start-up margin was computed from the crystal's ESR. Slow or failed start when cold; frequency error matters for CAN
  and USB. Check: ST AN2867 calculation, cold start, measure ppm. In the repo: a formula only. Raised in 3 of 3
  reviews.
  **State: OPEN**
- **MCU-07 PC13 / PC14 (backup-domain pins) drive the main relay (2003-05) and the fuel pump.** The low-speed
  oscillator is disabled in the firmware; the bootloader must be built the same way. In the repo: recorded, "check on
  the first board" open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MCU-08 Clock from the internal low-speed oscillator:** log time stamps drift by several percent. Nuisance. Raised
  in 2 of 3 reviews.
  **State: OPEN**
- **MCU-09 Output-enable line at reset:** PA8's pull-up to 5 V against the MCU's pull-down during the supply ramp, and
  the JTAG pins PB3 / PB4 (idle valve, injector 4) at reset, are covered only by the shifter enable; its timing is
  unchecked (see OUT-11). In the repo: recorded, bench check open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MCU-10 Brown-out level at 168 MHz (N4):** fixed by the regulator change, in simulation only. Raised in 1 of 3
  reviews.
  **State: OPEN**
- **MCU-11 A tune write (Burn) interrupted by key-off** on 1989-2002, where power drops instantly: if settings
  corrupt, rusEFI may fall back to the build default, the 1989-93 preset, on any car. Check: rusEFI's settings
  redundancy on F4. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MCU-12 Debug and recovery access:** the main debug pads J3 are on top with no retention (bench only); the BOOT /
  RESET buttons are reachable only with the case open, including recovery from a bad bootloader update. In the repo:
  recorded (TODO: taller buttons). Raised in 2 of 3 reviews.
  **State: OPEN**
- **MCU-13 No fiducials and no test points:** harder bring-up and production test. In the repo: recorded in the
  earlier review, open. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MCU-14 USB shell tied straight to ground, and a cable left plugged in and run to the glovebox:** ground-loop
  current with a laptop on a charger or inverter, link drops while cranking, strain and vibration on the socket
  joints, a long antenna on the USB pins. Check: car test with a charger, pull test. In the repo: not examined. Raised
  in 3 of 3 reviews.
  **State: OPEN**
- **MCU-15 USB VBUS is not wired to the MCU:** relies on rusEFI's "no VBUS sense" setting. Works on the built board.
  Low. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MCU-16 USB data path:** protection only on the motherboard, then two castellations with no impedance control. Full
  speed is tolerant; check enumeration with a 2 m cable. In the repo: safety table closed for D10 / protection; path
  not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **MCU-17 USB-C socket peg items in the design-rule report.** In the repo: recorded in the earlier review, open.
  Raised in 1 of 3 reviews.
  **State: OPEN**
- **MCU-18 CAN termination:** one terminator (R1 + link R6) on the motherboard. With a dash that also terminates plus
  a third node there are too many; with R6 removed and no other terminator the bus is unterminated and the wideband
  reading is lost. Check: bench with R6 out. In the repo: instructions recorded, behaviour not examined. Raised in 3
  of 3 reviews.
  **State: OPEN**
- **MCU-19 CAN2-only use on the F405** has been emulated, not run on silicon (see WB-20). Raised in 1 of 3 reviews.
  **State: OPEN**
- **MCU-20 microSD logging and key-off:** no hold-up on 1989-2002, so a write in progress corrupts the card or loses
  the last log. Check: pull power while logging. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **MCU-21 Card insertion inrush** on +3V3 (10 uF local) can dip the MCU rail with the engine running. In the repo:
  not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **MCU-22 microSD holder:** rated -20 to +85 C, reach in the closed case, vibration. In the repo: recorded (TODO,
  A9), open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **MCU-23 SD card on SPI2 with 47k pull-ups:** card data was never emulated. Low. Raised in 1 of 3 reviews.
  **State: OPEN**

## Firmware configuration, behaviour, build and releases

- **FW-01 rusEFI's year presets may assign pins after the board's own pin setup,** which is not applied again
  afterwards. The fault simulator assumes the opposite: it reads miata_board.cpp by pattern matching, counts any `if`
  but one as true, and does not evaluate the rusEFI presets at all, so a pin a preset assigns is invisible to it. Only
  a run of the real image covers this. Check: the presets at the pinned commit for pin writes; the unit-test build's
  log. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-02 The full-firmware emulation was last run on 2026-11-14,** before the switch polarity, the protections, the
  2001-02 engine type and the processor change. In the repo: not recorded as stale. Raised in 1 of 3 reviews.
  **State: OPEN**
- **FW-03 Unit tests:** the 2001-02 change was never run locally (CI only on pull requests), and the unit-test build
  compiles the ignition cut out. In the repo: recorded (TODO, VERIFICATION limits), open. Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-04 Protections and trims act on an unproven wideband from the first start:** lambda protection (WB-25) and
  closed-loop fuel (+/-10 %, -5 % under load) on a sensor running 40 C cold. In the repo: recorded as a decision; the
  hazard is not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-05 Default engine at first boot is 1989-93** (see MB-08): a 1996-2005 car started before a year button is
  pressed gets batch fire, the NA trigger and a pump prime. Check: one emulation run per year on the default. In the
  repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-06 2001-02 uses a borrowed rusEFI engine-type slot (UNUSED42).** A rusEFI update that reuses the slot silently
  loads a wrong preset; after an update that changes the settings layout, 2001-02 cars come back as 2003-05. Check: a
  test that fails on reassignment. In the repo: recorded (miata_board.h, TODO release notes), open. Raised in 3 of 3
  reviews.
  **State: OPEN**
- **FW-07 Writing the tune (Burn) with the engine running:** all fifteen low-side outputs drop during the
  reconfiguration, including the 2003-05 main relay (stumble or stall); ignition outputs stay live meanwhile; the
  watchdog timeout during flash writes on this board is unknown. In the repo: partly recorded; duration on silicon not
  measured. Raised in 3 of 3 reviews.
  **State: OPEN**
- **FW-08 Drivers are enabled about 200 ms after start** (4 slow ticks) and re-enabled on a configuration change. In
  the repo: bench check recorded as open (OUT-11). Raised in 1 of 3 reviews.
  **State: OPEN**
- **FW-09 Parking of unused pins:** a read-modify-write of port E's mode registers every slow tick, shared with the
  ignition pins; any rusEFI code changing those modes without the lock races it. No check that parked pins exclude an
  output an owner option uses. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-10 Check-engine lamp on a fatal error:** forced by a raw pin mode while rusEFI also owns the pin, and only from
  the slow callback, so a hard fault or an OS halt leaves it dark. In the repo: not examined. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **FW-11 Warnings are made to expire every slow tick:** check that a persistent real fault still lights the lamp. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **FW-12 Hard-acceleration trigger warnings light the lamp** (see INP-07). In the repo: recorded. Raised in 2 of 3
  reviews.
  **State: OPEN**
- **FW-13 Cold-engine rev limit:** an open coolant sensor reads about -40 C and caps the engine at 4000 rpm with no
  warning (INP-27). In the repo: not examined. Raised in 3 of 3 reviews.
  **State: OPEN**
- **FW-14 Overboost cut at 170 kPa on every year:** cuts turbo cars tuned above it, or falsely with the MAP sensor's
  +/-18 kPa. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-15 Rev limiter overshoot:** fuel is fully cut at 7600 rpm against a 7200 rpm limit. Check the limiter mode and
  whether spark cut is used. In the repo: recorded as a fact, not judged. Raised in 1 of 3 reviews.
  **State: OPEN**
- **FW-16 NB alternator control:** 250 Hz, polarity unknown; the first-run procedure accepts an overcharge to find it
  ("invert if it climbs past 15 V"); the 14.0 V target is measured at the board, after the harness drop (see MB-18,
  PWR-05). In the repo: recorded, open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **FW-17 Fuel-system constants per year:** NB2 at a fixed 400 kPa rail, NB injector flow 256 / 265 cc: check against
  Mazda's data (10-15 % fuel error if wrong). In the repo: not examined. Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-18 Base tune:** taken from other cars; the 1994-97 fuel table comes from a 1.6; nothing tuned above about 100
  kPa and the 1989-97 table stops at 128 kPa; no boost tune. In the repo: recorded, open. Raised in 3 of 3 reviews.
  **State: OPEN**
- **FW-19 Default tune asks for over 95 % injector duty at 6500 rpm on 1989-95.** In the repo: recorded (CHECK rows).
  Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-20 1989-93 "sequential on paired wiring" was never run, even in emulation,** and doubles fuel with shunts or
  old boards. In the repo: recorded. Raised in 1 of 3 reviews.
  **State: OPEN**
- **FW-21 The NA idle controller uses the 1996-97 numbers,** never run on a 1989-95 car. In the repo: not examined.
  Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-22 Knock defaults on NB** (see INP-33); **speed ratio** (INP-11); **outputs without a function** (OUT-26).
  Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-23 No firmware release and no published tuning definition (.ini).** In the repo: recorded in TODO, open. Raised
  in 2 of 3 reviews.
  **State: OPEN**
- **FW-24 First flash:** dfu-util at 0x08000000 needs the merged bootloader + application image; BUILD.md names a file
  without saying which. An application-only image there never boots. Check: CI artefact names against BUILD.md. In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN**
- **FW-25 Wideband flashing only through the main MCU** (WB-23); the button text says about 15 s where VERIFICATION
  says 6-8 s. Raised in 2 of 3 reviews.
  **State: OPEN**
- **FW-26 Bootloader update path ran only in emulation on an F407;** the merge tool fills gaps with leftover data
  (harmless). In the repo: recorded. Raised in 1 of 3 reviews.
  **State: OPEN**
- **FW-27 rusEFI is pinned at 1374bd07 and the wideband firmware at prod-2026-01:** upstream safety fixes since then
  are not tracked. In the repo: partly recorded. Raised in 2 of 3 reviews.
  **State: OPEN**
