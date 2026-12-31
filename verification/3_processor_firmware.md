# Track 3: processor and firmware

Part of the verification checklist. How to read an item, what the states mean and how a verification run works are in [README.md](README.md). This file belongs to one track: during a run only that track edits it.

## Processor, clocks, boot, USB, CAN, microSD

- **MCU-01 Main processor watchdog.** Nothing in the board build sets one up, and whether the pinned rusEFI enables it
  for this build was not confirmed. A hang with the drivers enabled holds an injector open (flooded cylinder,
  hydrolock, fuel in oil), a coil on, or the 2003-05 main relay on. Check: rusEFI at the pinned commit; force a hang
  on the bench or in emulation. In the repo: accepted in the safety table "as on any ECU", never checked. Raised in 2
  of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Desk part settled: rusEFI 1374bd07 does start the independent watchdog in
  this build. hw_layer/ports/stm32/stm32f4/cfg/halconf.h "#define HAL_USE_WDG TRUE"; mcuconf_common_f4_f7.h
  "STM32_WDG_USE_IWDG TRUE"; rusefi.cpp runRusEfi() lines 190-193 setWatchdogResetPeriod(100) + startWatchdog(),
  default 500 ms (mpu_watchdog.h WATCHDOG_TIMEOUT_MS); fed only by tryResetWatchdog() at the end of
  doPeriodicSlowCallback() (controllers/engine_controller.cpp line 201); 5 s while a settings sector is written
  (storage_flash.cpp lines 88-91, mcuCanFlashWhileRunning() is false on F4). The board's mcuconf.h touches only the
  LSE and RTC source. A hang of the slow thread resets within 0.5 s; a hang that leaves the slow thread running is not
  caught. Measure: engine simulator or a lamp load on INJ1 and IGN1, outputs active, type the console commands
  "hard_fault" and "chibi_fault" (error_handling.cpp line 145-147); passes if INJ1 and IGN1 go off within 0.6 s, the
  board restarts, and the next boot reports the fault. After such a reset rusEFI keeps the engine off (MCU-25).
- **MCU-02 The firmware is built for an F407 and has never run on a real F405.** Only the emulator (an F407 model) ran
  the image; the car board had an F407. Check: one real F405: boot, USB, CAN2, ADC3, SPI2. In the repo: noted in
  board.mk, open. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Confirmed: board.mk builds STM32F407xx for the F405 (lines 1-2, 8); the only
  emulation models an F407 (firmware/sim/run_ecu.py line 371, stm32f407_ecu.repl) and the one built board has an F407
  (verification/README.md). DS8626 Rev 12 covers both parts in one datasheet. Measure on the first rev 0.15 module
  (F405VGT6): boot to rusEFI, USB enumeration and a TunerStudio session, CAN2 traffic with the wideband (lambda
  shown), knock input on ADC3 (PA3) responding to a tap, a card on SPI2 mounted and a log written; passes if all five
  work.
- **MCU-03 STM32F427 named as a second source on the same pads:** different die and flash layout on an F407 build; may
  not boot or may mishandle flash sectors. In the repo: recorded as "bench it before shipping", not done. Raised in 1
  of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Desk part: rusEFI 1374bd07 places the settings at 0x080E0000 / 0x080C0000
  for every part with at most 1 MB of flash ("Same for single and dual bank modes",
  hw_layer/ports/stm32/stm32f4/mpu_util.cpp lines 31-70), so an F427VG uses the F407 layout. ChibiOS 48ec439 (rusEFI's
  submodule) writes PWR_CR = STM32_VOS = 0xC000 (scale 1) for the F40x build at 168 MHz (hal_lld_type1.h lines
  1654-1658, 340-342; hal_lld.c line 178), which on an F427 is also scale 1, so the core voltage is not left at scale
  3. Not checked: errata and the OpenBLT flash driver on the F427 die. Measure on one STM32F427VGT6 module: boot,
  Burn, power cycle and read the tune back, update the firmware through the OpenBLT bootloader, run 30 min on the
  engine simulator at 6500 rpm; passes if all succeed with no error.
- **MCU-04 BOOT0 runs 14 mm on the module's bottom copper, 0.1 mm above motherboard tracks** (on 1996-97 injector,
  main-relay and switch tracks pass under it). An injector edge coupled into it during a brown-out reset could start
  the ROM bootloader: ECU silent until power-cycled. Check: layout, scope BOOT0 with injectors firing. In the repo:
  not examined. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): pcbnew, rev 0.15 module: /MCU/BOOT0 has 14.19 mm on B.Cu (plus 18.84 mm F.Cu,
  43.37 mm In2.Cu), B.Cu segments at motherboard (224.5, 139.45)-(221.0, 135.95)-(221.0, 135.2)-(215.0, 129.2) after
  the (+14.5, +41.7) overlay. Sampled every 0.25 mm on all four motherboards: under it is F.Cu GND pour (11.7-12.7 mm)
  or a GND track (0.5-0.7 mm) everywhere; no F.Cu signal track comes within 0.3 mm (net_overlay.py). Only 0.7-1.0 mm
  of it crosses motherboard B.Cu tracks (AUX_VBAT, OUT_BOOST), with the ground pour and 1.6 mm of board between. The
  injector, main-relay and switch tracks named in the item do not run under it at these revisions; BOOT0 also has R1
  10k to GND (scripts/design.py line 192).
- **MCU-05 Twelve other pads with bottom-side mask openings on the module sit over motherboard copper,** and
  bottom-side via tenting is not confirmed in the order notes. Shorts under the module cannot be inspected. Check:
  list the openings and overlay each motherboard. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-22): changed since the check below; check again in the next run. Daughterboard rev 0.16 has J102's six pads under solder mask
  (scripts/daughter_rev16.py).
  Before that, FAIL (2026-12-21, 7ea0412): pcbnew on boards/daughter/miata_ecu_daughter.kicad_pcb: besides the 80 J1/J2
  castellations, 12 pads open B.Mask: J3's three 0.99 mm NPTH holes, J102's three 0.99 mm NPTH holes (no copper), and
  J102's six 0.79 mm SMD pads on B.Cu (+3V3, WB_SWDIO, WB_NRST, WB_SWCLK, GND, one unconnected). The B_Mask gerber
  in fab/...rev0.15_jlcpcb_gerbers.zip has 92 flashes (80 + 12) and no via openings, so bottom vias are tented (board
  setting tent front/back True). Overlay (+14.5, +41.7), checked on J1 pad 1 -> JD1 pad 1 (127.5, 94.45): on all
  four motherboards the six J102 pads lie over F.Cu GND pour, and the GND via at (222.0, 132.0) overlaps the SWDIO
  pad in plan by 0.026 mm; only the motherboard's mask and a 0.1 mm gap separate +3V3 / SWDIO from ground. Same
  fault as WB-24. The six NPTH holes expose no module copper (J3's lie over IN_TPS / IN_CLT tracks, harmless).
- **MCU-06 Crystal circuits (both MCUs):** 33 pF load capacitors for a 20 pF crystal assume about 4 pF stray; no
  start-up margin was computed from the crystal's ESR. Slow or failed start when cold; frequency error matters for CAN
  and USB. Check: ST AN2867 calculation, cold start, measure ppm. In the repo: a formula only. Raised in 3 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Crystal Y1 and Y101 C115962 = YXC X50328MSB2GI; YXC YSX530GA series sheet
  (LCSC copy, one page): CL 20 pF, C0 5 pF max, ESR 80 ohm max at 8-16 MHz, -40 to +85 C. Load caps 33 pF C0G
  (C13/C14, C119/C120). AN2867 gm_crit = 4 x ESR x (2 pi f)^2 x (C0 + CL)^2 with CL = 33/2 + Cs: Cs 4 pF gives CL 20.5
  pF and 0.53 mA/V; ST's own estimate Cs 10 pF (DS8626 Rev 12 page 103) gives CL 26.5 pF and 0.80 mA/V. STM32F405:
  Gmcritmax 1 mA/V (DS8626 Rev 12 Table 32, page 103): met with 20 % margin at the worst case. STM32F103: gm 25 mA/V
  min (DS5319 Rev 20 Table 22, page 52): margin over 30. Measure: both crystals, at -40 C after a 1 h soak and at +85
  C, 20 power-ups each; passes if every start runs on the HSE (rusEFI boots without a clock error, the wideband
  answers on CAN) and the 8 MHz measured with a counter through a 1 pF probe on OSC_OUT is within +-100 ppm at 25 C.
- **MCU-07 PC13 / PC14 (backup-domain pins) drive the main relay (2003-05) and the fuel pump.** The low-speed
  oscillator is disabled in the firmware; the bootloader must be built the same way. In the repo: recorded, "check on
  the first board" open. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Firmware side confirmed: board/mcuconf.h sets STM32_LSE_ENABLED FALSE and
  RTC from LSI; the board directory (BOARDINC) is ahead of CONFDIR in the OpenBLT build too (rusEFI 1374bd07
  firmware/bootloader/Makefile lines 127-128, 257-266), so the bootloader is built the same way;
  miataBoardInitHardware() clears RCC_BDCR.LSEON before any output (board_configuration.cpp lines 102-108). PC13 /
  PC14 drive only U12 inputs (scripts/design.py lines 285-294), within DS8626 Rev 12 Table 7 note 3 (page 61: 3 mA
  switch, 2 MHz, 30 pF, no current source). Measure on a built module: after a first power-up with the backup domain
  blank, after a reset, and after a firmware update through OpenBLT, switch the fuel pump and main relay outputs from
  the bench test; passes if both follow every time.
- **MCU-08 Clock from the internal low-speed oscillator:** log time stamps drift by several percent. Nuisance. Raised
  in 2 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): The SD log time stamps do not come from the RTC: rusEFI 1374bd07
  console/binary_mlg_log/binary_mlg_logging.cpp lines 139-152 take getTimeNowUs() / getTimeNowMs(), the system timer
  clocked from the HSE crystal. Only the RTC calendar runs from the LSI (board/mcuconf.h), and the LSI is 17-47 kHz
  (DS8626 Rev 12 Table 35, page 105), so the calendar can be tens of percent off, not several; it is also lost at
  every power-down because VBAT (pin 6) is tied to +3V3 (scripts/design.py line 136). Log timing is unaffected.
- **MCU-09 Output-enable line at reset:** PA8's pull-up to 5 V against the MCU's pull-down during the supply ramp, and
  the JTAG pins PB3 / PB4 (idle valve, injector 4) at reset, are covered only by the shifter enable; its timing is
  unchecked (see OUT-11). In the repo: recorded, bench check open. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Facts: R71 10k pulls DRV_EN_N (PA8) to +5V (scripts/design.py line 473); U11
  / U12 OE is pin 22 (lines 285, 350). PA8 is a 5 V tolerant pin whose limit is VDD + 4 V (DS8626 Rev 12 Table 11,
  page 80), so with +5V up and +3V3 below 1 V the pin is over its rating through 10k; positive injection is not
  allowed on FT pins (Table 12). On 1999-2005 motherboards DRV_EN_N runs on the module's bottom copper over OUT_IGN3 /
  OUT_IGN4 and signal tracks for up to about 17 mm (pcbnew overlay). Measure with a 4-channel scope: +5V, +3V3, PA8
  and INJ4 / IACV gate (U11 outputs) at key-on, during a held RESET, in DFU mode and at key-off, 10 times each; passes
  if V(PA8) - V(+3V3) stays below 4 V and no low-side gate rises above 1 V at any time.
- **MCU-10 Brown-out level at 168 MHz (N4):** fixed by the regulator change, in simulation only. Raised in 1 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Facts: rusEFI 1374bd07 sets BOR level 1
  (hw_layer/ports/stm32/stm32_common.cpp line 241), 2.13-2.24 V falling (DS8626 Rev 12, page 85); 168 MHz with 5 wait
  states needs VDD 2.7-3.6 V (Table 17, page 83); between about 2.2 and 2.7 V the core runs out of its rating. The rev
  0.6 result (N4, VERIFICATION.md line 535) was simulated with U4 LDL1117S33R, still the part (scripts/design.py line
  261). Measure: engine simulator running, apply an ISO 16750-2 starting profile level II and then III to the battery
  input; passes if +3V3 at U1 stays at or above 2.7 V through level II, and level III either stays above 2.7 V or ends
  in a clean reset and restart.
- **MCU-11 A tune write (Burn) interrupted by key-off** on 1989-2002, where power drops instantly: if settings
  corrupt, rusEFI may fall back to the build default, the 1989-93 preset, on any car. Check: rusEFI's settings
  redundancy on F4. In the repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-24, b2f3387): firmware/patches/0001-settings-fallback-keeps-engine-type.patch corrects
  readConfiguration(); both workflows apply it. rusEFI's own functions compiled on a PC: 14 of 14 cases right (first
  copy damaged and second old: the year stays), 6 wrong without the patch. If a later rusEFI changes the settings'
  size, the year could still be lost. Measure on a board: load an older build with a 1996-97 tune, update, cut the
  power during the first Burn. Passes if it comes back as 1996-97.
  Before: FAIL (2026-12-21, 7ea0412): Redundancy exists but has one hole. rusEFI 1374bd07 keeps two copies on F4
  with 1 MB: sector 11 at 0x080E0000 and sector 10 at 0x080C0000 (stm32f4/mpu_util.cpp lines 31-70);
  writeToFlashNowImpl() writes copy 1, then the backup, each erased, written and compared (flash_main.cpp lines
  108-128, storage_flash.cpp lines 77-147); readConfiguration() takes the second copy only if it is fully valid, and
  otherwise returns the first copy's status (flash_main.cpp lines 169-186), on which readFromFlash() loads
  DEFAULT_ENGINE_TYPE, the 1989-93 preset (lines 193-201; board.mk line 13). Normally one interrupted Burn leaves a
  good copy. But after a firmware update that changes the settings layout both copies are of the old version until the
  next Burn (the version reset at lines 202-206 writes nothing); if that first Burn is cut during copy 1, copy 1 fails
  its CRC or reads blank and copy 2 is IncompatibleVersion, so any car comes back as 1989-93. On F4 the write waits
  until the engine has stopped (storage.cpp lines 37-53), so the cut is a key-off within the few seconds of the write.
- **MCU-12 Debug and recovery access:** the main debug pads J3 are on top with no retention (bench only); the BOOT /
  RESET buttons are reachable only with the case open, including recovery from a bad bootloader update. In the repo:
  recorded (TODO: taller buttons). Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): Facts confirmed: J3 is a Tag-Connect TC2030-NL footprint (no legs, no
  retention; scripts/design.py line 196); SW1 / SW2 are the 1.5 mm XKB TS-1187A (C318884, mpn.json); TODO.md line 172
  "Taller buttons" is open. Whether this is kept as a limit is the owner's decision; nothing to measure.
- **MCU-13 No fiducials and no test points:** harder bring-up and production test. In the repo: recorded in the
  earlier review, open. Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): Facts confirmed: no footprint named Fiducial or TestPoint and no TP reference
  on the module or on any of the four motherboards (grep of the five .kicad_pcb files: 0). ORDERING.md leaves
  fiducials to the board maker's edge rails. Missing: the owner's decision to accept this or add them.
- **MCU-14 USB shell tied straight to ground, and a cable left plugged in and run to the glovebox:** ground-loop
  current with a laptop on a charger or inverter, link drops while cranking, strain and vibration on the socket
  joints, a long antenna on the USB pins. Check: car test with a charger, pull test. In the repo: not examined. Raised
  in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Confirmed: the USB-C shell S1 is GND on every motherboard
  (scripts/mb_common.py line 83), no RC or ferrite to the shell. Measure in a car: laptop on a 12 V charger or
  inverter, 2 m cable to the board, 10 cranks and 15 min running with fans and lights switching, then a 20 N pull on
  the cable at the socket; passes if TunerStudio never disconnects, the DC current in the cable shield is under 100 mA
  (clamp meter), and the socket shows no movement or cracked joints under a loupe.
- **MCU-15 USB VBUS is not wired to the MCU:** relies on rusEFI's "no VBUS sense" setting. Works on the built board.
  Low. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): PA9 (pin 68) is not wired (absent from the mcu dict, scripts/design.py lines
  134-176). rusEFI 1374bd07 hw_layer/ports/stm32/stm32f4/board.h lines 33-34 define BOARD_OTG_NOVBUSSENS TRUE, the
  board directory has no board.h of its own, and ChibiOS 48ec439 OTGv1 hal_usb_lld.c lines 54-67 then leave VBUS
  sensing off (GCCFG_NOVBUSSENS on stepping 1, no VBDEN on stepping 2).
- **MCU-16 USB data path:** protection only on the motherboard, then two castellations with no impedance control. Full
  speed is tolerant; check enumeration with a 2 m cable. In the repo: safety table closed for D10 / protection; path
  not examined. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Path confirmed: USBLC6-2SC6 on the motherboard (scripts/mb_common.py line
  88), two castellations, then USB_DM 33.9 mm and USB_DP 22.2 mm on the module's bottom copper. That bottom run lies
  over motherboard F.Cu tracks, overlapping in plan with a 0.1 mm gap: OUT_BOOST (1989-95), V5_SENS (1996-97), IN_MAP,
  OUT_ALT and V5_SENS (1999-2000); nothing on 2001-05 (pcbnew overlay, net_overlay.py). Measure on each motherboard:
  enumerate 20 times through a 2 m cable, then 30 min of TunerStudio with the alternator and boost outputs switching
  PWM; passes if every enumeration succeeds and the session shows no reconnects.
- **MCU-17 USB-C socket peg items in the design-rule report.** In the repo: recorded in the earlier review, open.
  Raised in 1 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): Same point as ASM-23. KiCad 9.0.9 DRC of this run lists only
  "lib_footprint_issues" warnings at J4 (180.0, 207.6) on all four motherboards (tools/mb*_drc_report_full.txt), 0
  errors; the hole-clearance items appear under KiCad 7 only. Missing: the board maker's minimum from an unplated hole
  to copper and GCT's USB4105 land pattern.
- **MCU-18 CAN termination:** one terminator (R1 + link R6) on the motherboard. With a dash that also terminates plus
  a third node there are too many; with R6 removed and no other terminator the bus is unterminated and the wideband
  reading is lost. Check: bench with R6 out. In the repo: instructions recorded, behaviour not examined. Raised in 3
  of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Confirmed: R1 120 ohm in series with link R6 0R between CAN_H and CAN_L on
  every motherboard (scripts/mb_common.py lines 30-33); the module has none; INSTALL.md line 427 asks for the second
  120 ohm at the dash. Measure, power off, across J5 CAN_H / CAN_L: 120 ohm alone, 60 ohm with a terminated dash; then
  running, with R6 fitted and no other node, with a terminated dash, and with R6 removed and no other node: read the
  rusEFI CAN error counters and the wideband lambda for 10 min each. Passes if the first two show 0 errors and live
  lambda; the third is expected to fail and INSTALL.md must say so.
- **MCU-19 CAN2-only use on the F405** has been emulated, not run on silicon (see WB-20). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Desk part: rusEFI 1374bd07 maps PB12 / PB13 to CAND2
  (hw_layer/ports/stm32/stm32_can.cpp lines 263-319) with STM32_CAN_USE_CAN1 and CAN2 both TRUE
  (mcuconf_common_f4_f7.h lines 52-57); the board puts them on its first bus (miata_board.cpp lines 47-51). Measure on
  a real F405 module: 30 min running on the engine simulator; passes if the wideband's lambda and status update at its
  normal rate throughout and the CAN error counters stay 0.
- **MCU-20 microSD logging and key-off:** no hold-up on 1989-2002, so a write in progress corrupts the card or loses
  the last log. Check: pull power while logging. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Confirmed: the module has no hold-up for the card (C69 100n, C70 10u on +3V3
  only, scripts/design.py lines 528-529), and 1989-2002 cut power with the key. Measure: log to a card, cut the 12 V
  supply mid-log 20 times; passes if the card mounts every time, earlier log files are intact, and at most the last
  file is short.
- **MCU-21 Card insertion inrush** on +3V3 (10 uF local) can dip the MCU rail with the engine running. In the repo:
  not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Measure: engine simulator running at 3000 rpm, insert and remove a microSD
  card 20 times while scoping +3V3 at U1; passes if +3V3 stays above 3.0 V, no reset occurs and no output glitches.
- **MCU-22 microSD holder:** rated -20 to +85 C, reach in the closed case, vibration. In the repo: recorded (TODO,
  A9), open. Raised in 3 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): The only temperature rating in the repo is LCSC's listing (scripts/mpn.json
  C164170: "-20 to +85 C"). Molex's drawing for 47219-2001 could not be read: molex.com refused the connection, and
  the two LCSC-hosted PDFs carry no extractable text here. Reach in the closed case and vibration are Track 4 / CAR.
- **MCU-23 SD card on SPI2 with 47k pull-ups:** card data was never emulated. Low. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Files: J4 pinout as Molex 47219-2001 in SPI mode, 47k pull-ups on CS, MISO,
  MOSI, DAT1, DAT2 (scripts/design.py lines 524-534); SPI2 on PB10 / PB14 / PB15, CS PD13 (miata_pins.h,
  miata_board.cpp lines 55-60). Measure: with three different cards (2, 16 and 32 GB), log for 10 min and read the
  files over USB; passes if every card mounts and every log opens complete.
- **MCU-24 The processor section of scripts/design.py still describes the ULN2003 on PC13 / PC14.** Lines 141-144
  read "relay/lamp outputs from the top of the left edge (ULN2003 sits up-left)" and work out the backup-domain
  current from "the two ULN2003 inputs draw at most ~0.72 mA each". Since rev 0.8 these lines drive SN74LVC4245A U12
  inputs and the relays sit on ZXMS6004FF drivers (lines 276-294), so the design script's own check of DS8626's 3 mA
  limit for PC13-PC15 is of the wrong load (firmware/board/miata_pins.h line 34 has it right). In the repo: not
  examined. Raised by the verification run of 2026-12-21.
  **State: PASS** (2026-12-24, 7e181b4): scripts/design.py's comment gives U12's CMOS inputs as the load on PC13 /
  PC14, no load to speak of against the 3 mA limit; it agrees with the U12 section of the same file and with
  miata_pins.h.
  Before: FAIL (2026-12-21, 7ea0412): scripts/design.py lines 141-144 as quoted; lines 281-294 put FP_CTL /
  MAINRLY_CTL (PC14 / PC13) on U12 B inputs. The real load (CMOS inputs) is within DS8626 Rev 12 Table 7 note 3, so
  only the record is wrong.
- **MCU-25 After a watchdog reset rusEFI keeps the engine off until the ECU loses power.** rusEFI 1374bd07
  errorHandlerRaiseWatchdogResetError() latches the fatal error "Watchdog Reset detected!" right after
  initHardware(), "to keep the engine from running until a human has looked at the ECU" (error_handling.cpp lines
  162-186, engine_controller.cpp lines 799-802). A hang caught by the watchdog (MCU-01) therefore strands the car
  rather than restarting it. With a laptop on USB, D10 feeds +5V from VBUS (scripts/design.py line 250), so a key
  cycle does not clear it either. In the repo: not examined. Raised by the verification run of 2026-12-21.
  **State: BENCH** (2026-12-21, 7ea0412): Measure on the engine simulator: console "hard_fault" while running, then a
  key cycle with USB unplugged, then again with USB plugged in; passes if after the reset no output fires and the CEL
  is lit, and the key cycle without USB restores normal running. Whether stranding the car is acceptable is the
  owner's decision.

## Firmware configuration, behaviour, build and releases

- **FW-01 rusEFI's year presets may assign pins after the board's own pin setup,** which is not applied again
  afterwards. The fault simulator assumes the opposite: it reads miata_board.cpp by pattern matching, counts any `if`
  but one as true, and does not evaluate the rusEFI presets at all, so a pin a preset assigns is invisible to it. Only
  a run of the real image covers this. Check: the presets at the pinned commit for pin writes; the unit-test build's
  log. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): Order at rusEFI 1374bd07 engine_configuration.cpp resetConfigurationExt():
  defaults, setDefaultBasePins(), custom_board_DefaultConfiguration (miata setOutputs/setInputs) and ConfigOverrides,
  then applyEngineType() -> (MAZDA_MIATA_* cases exist only under "#if HW_HELLEN", engine_type_impl.cpp lines
  172-191) custom_board_applyUnknownType -> custom_board_AfterTuneDefaults. So a preset does run after the board's
  pins, but the presets it calls write no pins in this build: mazda_miata_1_6.cpp miataNAcommonEngineSettings() and
  setMazdaMiataNA94() assign pins only under HW_HELLEN_UAEFI (lines 121-132) and HW_HELLEN_MIATA_NA6 (287-289),
  neither defined by board.mk; setMazdaMiataNA6() and mazda_miata_na8.cpp setMazdaMiata96() assign none;
  mazda_miata_base_maps.cpp and the board's miata_nb_tune.cpp none. setDefaultBasePins() writes only the UART pins
  under TS_SECONDARY_UxART_PORT. The fault simulator's row "the board code assigns every pin after them"
  (board_checks.txt line 114) is wrong in wording (setOutputs() runs before the preset) but harmless at this commit.
- **FW-02 The full-firmware emulation was last run on 2026-11-14,** before the switch polarity, the protections, the
  2001-02 engine type and the processor change. In the repo: not recorded as stale. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-24, b2f3387): both emulations run on the current firmware, Renode 1.15.3. run_ecu.py: all
  six years on the rev 0.10 and the rev 0.9 setting, 12 complete runs, 0 FAIL (4 CHECK each on 1989-93 and 1994-95).
  run_system.py (2003-05): 0 FAIL; the wideband flashed through the ECU (flash content = image), both CAN controllers
  at 500 kbit/s, lambda read 1.004 / 0.845 / 1.201 at 1.0 / 0.85 / 1.2. It took 6 hours here, past the script's own
  time limit, so its supervisor was paused until the emulator had finished all 40 s. The bench has no SYSCFG
  registers, so it cannot run a Burn. Emulation only: says nothing about a built board.
  Before: FAIL (2026-12-21, 7ea0412): The last recorded run is VERIFICATION.md line 903 "Full-firmware emulation,
  run again 2026-11-14" (runs 43607389480 / 43613618562); no later run is recorded. Changed since, per git log on
  firmware/board: 163744c 2026-11-19 (active-low A/C and clutch, protections), 2e6a23d 2026-11-19 (STM32F405),
  2789cd9 2026-12-08 (2001-02 engine type), 0de562d 2026-12-12. The bench still models an F407
  (run_ecu.py line 371 "stm32f407_ecu.repl") and asserts the GM air-temperature curve (run_ecu.py lines 510-511,
  "GM 28146") while miata_board.cpp setMazdaIat() sets 16000 ohm at -20 C, so it would fail as written (INV-05).
  sim.yaml runs only on workflow_dispatch. Now recorded as stale (VERIFICATION.md line 1119, verification/README.md
  table), but the current firmware has had no emulation run.
  Checked twice more (2026-12-21); two corrections. 2026-11-14 is the last recorded run; GitHub's run history was not
  searched for a later one. The F407 model is not a fault of the bench: the F405 is built and run as STM32F407xx
  (board.mk) on the same die.
- **FW-03 Unit tests:** the 2001-02 change was never run locally (CI only on pull requests), and the unit-test build
  compiles the ignition cut out. In the repo: recorded (TODO, VERIFICATION limits), open. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): Confirmed: TODO.md line 17 still lists "Run the firmware unit tests with the
  2001-02 change" (test Nb2VariantSurvivesResetFromStoredType, test_miata_ecu.cpp line 785) and no run is recorded
  since 2789cd9; this run could not build them (NOT_RUN.txt). firmware.yaml runs the tests on every push touching
  firmware/** (lines 5-11), not only on pull requests as TODO.md says, but no result is in the repo. The test passes
  engine type 200, not 42, into resetConfigurationExt (lines 76-80, 792), so rusEFI's own dispatch of UNUSED42 is not
  exercised. The ignition-sense cut is outside the unit-test build (VERIFICATION.md line 158). Missing: a recorded run
  of the unit tests at this commit.
- **FW-04 Protections and trims act on an unproven wideband from the first start:** lambda protection (WB-25) and
  closed-loop fuel (+/-10 %, -5 % under load) on a sensor running 40 C cold (withdrawn 2026-12-29, see WB-10: it runs at about 776 C). In the repo: recorded as a decision; the
  hazard is not examined. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Facts confirmed: miata_board.cpp miataBoardDefaultConfiguration() sets
  fuelClosedLoopCorrectionEnabled = true, maxAdd 10 in every region, maxRemove 10 (idle, cruise) and 5 (power);
  setProtections() (after every preset) sets lambdaProtectionEnable = true, deviation 0.15. rusEFI 1374bd07 gates:
  default_fuel.cpp setDefaultStftSettings() startupDelay 60 s, minClt 60 C, AFR 12-17; closed_loop_fuel.cpp lines
  88-111 skip correction before the delay, below 60 C, or with no / out-of-range reading. So a sensor that reads
  wrong but valid steers fuel by up to -10 % at idle and cruise and -5 % under load. Whether the sensor reads right is
  WB-01 / WB-25. Measure: warm engine, on-board wideband logged against a calibrated reference wideband in the same
  exhaust, idle, 2000-4000 rpm cruise and full-throttle pulls to 6500 rpm; passes if the two agree within 0.03 lambda
  everywhere and no lambda-protection cut occurs.
- **FW-05 Default engine at first boot is 1989-93** (see MB-08): a 1996-2005 car started before a year button is
  pressed gets batch fire, the NA trigger and a pump prime. Check: one emulation run per year on the default. In the
  repo: not examined. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Confirmed: board.mk lines 11-15 default to MAZDA_MIATA_NA6, used by rusEFI
  on a blank or unreadable tune (flash_main.cpp line 201). Measure on a bench module with a blank tune, feeding each
  year's crank / cam signals (the NA CAS and NB2 captures the unit tests use) at cranking speed and at 900 rpm; passes
  if on the 1999-2005 signals no injector or coil output fires (no sync on the NA trigger) and on the 1994-97 signals
  the injector pulse is no shorter than the 1994-97 preset gives at the same rpm and MAP.
- **FW-06 2001-02 uses a borrowed rusEFI engine-type slot (UNUSED42).** A rusEFI update that reuses the slot silently
  loads a wrong preset; after an update that changes the settings layout, 2001-02 cars come back as 2003-05. Check: a
  test that fails on reassignment. In the repo: recorded (miata_board.h, TODO release notes), open. Raised in 3 of 3
  reviews.
  **State: OPEN** (2026-12-21, 7ea0412): Partly settled at 1374bd07: miata_board.h lines 29-31 static_assert UNUSED42
  == 42 and < 128, so a rename or renumbering stops the build; UNUSED42 is handled by rusEFI only under "#if
  HW_PROTEUS || EFI_SIMULATOR" (engine_type_impl.cpp lines 233-245, where it already shares proteusLuaDemo), so this
  build reaches custom_board_applyUnknownType; an IncompatibleVersion reset keeps the stored type (flash_main.cpp
  lines 202-206), which is now 42 for 2001-02. Missing: a check that fails when a rusEFI update handles 42 for
  non-Proteus builds; the unit test routes engine type 200, not 42 (test_miata_ecu.cpp line 80).
- **FW-07 Writing the tune (Burn) with the engine running:** all fifteen low-side outputs drop during the
  reconfiguration, including the 2003-05 main relay (stumble or stall); ignition outputs stay live meanwhile; the
  watchdog timeout during flash writes on this board is unknown. In the repo: partly recorded; duration on silicon not
  measured. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Code: StopHardware disables the drivers before rusEFI releases pins, and
  OnConfigurationChange re-parks and re-enables them in the same call (board_configuration.cpp lines 117-132; rusEFI
  hardware.cpp applyNewHardwareSettings() lines 139-199, then engine_configuration.cpp line 144). IGN1-IGN4 are not
  behind the shifters. On F4 the settings write itself is held until the engine has stopped (rusEFI storage.cpp lines
  37-53), and the watchdog is 5 s only during that write (storage_flash.cpp lines 88-91), so no flash stall happens
  while running. Measure at 3000 rpm on the engine simulator: Burn 10 times; scope DRV_EN_N, INJ1, FP and the 2003-05
  main relay output; passes if the drivers are off for under 10 ms each time and the main relay contact never opens.
- **FW-08 Drivers are enabled about 200 ms after start** (4 slow ticks) and re-enabled on a configuration change. In
  the repo: bench check recorded as open (OUT-11). Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Code: drivers enabled on the fifth slow tick (board_configuration.cpp lines
  140-144); the slow callback is 20 Hz (rusEFI main_loop.h line 48), so about 250 ms after the periodic tasks start;
  re-enabled at once after a configuration change (lines 126-132). Measure from key-on: time to DRV_EN_N low and the
  state of every low-side gate until then; passes if no gate rises before DRV_EN_N goes low and the delay is under 1
  s.
- **FW-09 Parking of unused pins:** a read-modify-write of port E's mode registers every slow tick, shared with the
  ignition pins; any rusEFI code changing those modes without the lock races it. No check that parked pins exclude an
  output an owner option uses. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): Read at 7ea0412: parkUnusedLowSideInputs() (board_configuration.cpp lines
  62-81) skips any pin that has an owner in rusEFI's pin repository (getPinFunction(pin) != nullptr), so a pin an
  option uses is never parked; it writes only a pin not already input + pull-down, inside chSysLock(). In steady
  running it writes nothing. rusEFI's efiSetPadMode() is not locked (hw_layer/io_pins.cpp lines 65-100), so a race
  needs a park write and an unlocked mode change on the same port at the same instant; during rusEFI's own pin restart
  the board skips parking (reconfiguring flag, lines 117-138) and holds the drivers off. A lost park is redone on the
  next 50 ms tick.
- **FW-10 Check-engine lamp on a fatal error:** forced by a raw pin mode while rusEFI also owns the pin, and only from
  the slow callback, so a hard fault or an OS halt leaves it dark. In the repo: not examined. Raised in 2 of 3
  reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Code: rusEFI turns the CEL pin on in a fatal error
  (controllers/system/efi_gpio.cpp line 927, turnAllPinsOff); the board also forces PE4 high from its slow callback
  (board_configuration.cpp lines 86-93, 144-147), which rusEFI calls whatever the error state (engine.cpp line 207).
  The CEL gate is outside the shifter (R160, scripts/design.py line 303). A hard fault or OS halt stops the slow
  callback, but the watchdog then resets the MCU within 0.5 s and rusEFI latches "Watchdog Reset detected"
  (error_handling.cpp lines 175-186), which lights it again. Measure with a lamp on the CEL output: console
  "soft_fault", then "hard_fault", then "chibi_fault"; passes if the lamp is lit within 1.5 s each time and stays lit.
- **FW-11 Warnings are made to expire every slow tick:** check that a persistent real fault still lights the lamp. In
  the repo: not examined. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): miataPeriodicSlowCallback() calls only rusEFI's refreshTs() (miata_board.cpp
  lines 443-445), which calls refresh(): it drops a code only when it has not been raised for max(3 s, warningPeriod)
  (malfunction_central.cpp lines 128-140). A fault that persists is raised again by its check, and warningVA() resets
  that code's timer even when it is already listed (error_handling.cpp lines 644-648), so it stays listed and the MIL
  keeps blinking it (modules/malfunction_indicator/malfunction_indicator.cpp onSlowCallback). The board adds no expiry
  of its own; it only runs rusEFI's at 20 Hz instead of when TunerStudio polls.
- **FW-12 Hard-acceleration trigger warnings light the lamp** (see INP-07). In the repo: recorded. Raised in 2 of 3
  reviews.
  **State: CAR** (2026-12-21, 7ea0412): As INP-07 (Track 2, CAR). Measure on a car: five wide-open-throttle shifts and
  five hard throttle blips from idle; passes if no trigger error code is logged and the CEL stays off.
- **FW-13 Cold-engine rev limit:** an open coolant sensor reads about -40 C and caps the engine at 4000 rpm with no
  warning (INP-27). In the repo: not examined. Raised in 3 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): The item's mechanism differs at 1374bd07: an open sensor reads above 98 % of
  the model and is invalid (see INP-27), the rev limit then uses Sensor::getOrZero(Clt) = 0 C (limp_manager.cpp lines
  69-71), i.e. 4500 rpm from the board's table (miata_board.cpp lines 218-221), and SensorChecker raises a CLT fault
  code after 5 s with the ignition on (sensor_checker.cpp lines 170-200), which lights the CEL. Measure: engine
  simulator, unplug the CLT sensor, then short it; passes if each time a CLT code appears within 6 s, the CEL lights
  and the hard cut happens at 4500 +- 100 rpm.
- **FW-14 Overboost cut at 170 kPa on every year:** cuts turbo cars tuned above it, or falsely with the MAP sensor's
  +/-18 kPa. In the repo: not examined. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Confirmed: boostCutPressure = 170 kPa on every year (miata_board.cpp line
  213), cut only on a valid MAP reading (limp_manager.cpp lines 165-176); the code comment says to raise it with a
  boost tune. For a false cut on a normally aspirated car the MAP would have to read 65-70 kPa above a full-throttle
  100-105 kPa, far beyond the item's +-18 kPa. Measure: log MAP at full throttle from 2000 to 7000 rpm near sea level;
  passes if the peak is under 120 kPa and no "Boost pressure fuel cut" warning appears.
- **FW-15 Rev limiter overshoot:** fuel is fully cut at 7600 rpm against a 7200 rpm limit. Check the limiter mode and
  whether spark cut is used. In the repo: recorded as a fact, not judged. Raised in 1 of 3 reviews.
  **State: PASS** (2026-12-21, 7ea0412): The 7600 rpm figure is the test's drive speed, not the cut point:
  test_miata_ecu.cpp lines 847-882 run the engine at 7600 rpm and expect the cut. The limit is 7200 rpm
  (miata_board.cpp line 268; rusEFI mazda_miata_1_6.cpp line 108) with useCltBasedRpmLimit taking min(table, 7200);
  rusEFI 1374bd07 default_base_engine.cpp lines 433-435 set hysteresis 50 rpm and cut both fuel and spark at the limit
  (limp_manager.cpp, allowFuel / allowSpark cleared on HardLimit); no preset or board code changes those flags.
- **FW-16 NB alternator control:** 250 Hz, polarity unknown; the first-run procedure accepts an overcharge to find it
  ("invert if it climbs past 15 V"); the 14.0 V target is measured at the board, after the harness drop (see MB-18,
  PWR-05). In the repo: recorded, open. Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Confirmed: alternator control ships off (miata_board.cpp line 310), 250 Hz,
  target 14.0 V at the board's VBATT input. Measure on an NB car: wire level with the ECU unplugged and key on (per
  the code comment), then enable control and log battery terminal voltage and ECU VBATT at idle and 3000 rpm with
  lights and fans on; passes if the battery stays 13.8-14.6 V, never above 15.0 V during the polarity check, and ECU
  VBATT is within 0.3 V of the battery.
- **FW-17 Fuel-system constants per year:** NB2 at a fixed 400 kPa rail, NB injector flow 256 / 265 cc: check against
  Mazda's data (10-15 % fuel error if wrong). In the repo: not examined. Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Values match rusEFI's own NB presets (mazda_miata_vvt.cpp lines 363-365: 265
  cc, 400 kPa, fixed rail; line 462: 256 cc). Mazda's workshop data was not obtained. Measure: rail pressure gauge on
  a 2001-05 car at idle and with the vacuum line off; warm cruise STFT on a calibrated wideband for each NB year;
  passes if pressure is 380-420 kPa and the average trim at cruise is within +-5 %.
- **FW-18 Base tune:** taken from other cars; the 1994-97 fuel table comes from a 1.6; nothing tuned above about 100
  kPa and the 1989-97 table stops at 128 kPa; no boost tune. In the repo: recorded, open. Raised in 3 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Confirmed by firmware/README.md lines 106-110 (tables from a 1.6 and an NB,
  nothing tuned above about 100 kPa). Measure on a dyno per year with a reference wideband: passes if full-load lambda
  is 0.82-0.90 and part-load 0.97-1.03 across 1000-6500 rpm before any trim.
- **FW-19 Default tune asks for over 95 % injector duty at 6500 rpm on 1989-95.** In the repo: recorded (CHECK rows).
  Raised in 2 of 3 reviews.
  **2026-12-30:** confirmed in the unit tests (up to 110 % at 7150 rpm on 1989-93, where rusEFI cuts all fuel) and the tables trimmed at full load: 92, 90 and 88 % at most
  (test `MiataLimits.FullThrottleStaysUnderTheInjectorDutyCut`). The measurement on a car stays.
  **State: CAR** (2026-12-21, 7ea0412): Recorded only in the 2026-11 emulation (VERIFICATION.md lines 415-418: 9.8 ms
  against a 9.2 ms window on 1989-93, 17.6 against 18.5 ms on 1994-95), which is stale (FW-02). Measure on a 1989-95
  car with the default tune: log injector duty and lambda at full throttle to 6500 rpm; passes if duty stays at or
  below 90 % with lambda at or below 0.90.
- **FW-20 1989-93 "sequential on paired wiring" was never run, even in emulation,** and doubles fuel with shunts or
  old boards. In the repo: recorded. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Confirmed: the 1989-93 preset uses batch mode (miata_board.cpp line 391);
  sequential on that wiring is only the documented alternative (VERIFICATION.md lines 1336-1342). Measure on a 1989-95
  motherboard, JP1 / JP2 open, injection mode Sequential: scope 2U and 2V; passes if each opens once per 720 degrees
  with the computed pulse. Repeat with shunts on PAIR: two openings per 720 degrees confirm the warning the docs must
  carry.
- **FW-21 The NA idle controller uses the 1996-97 numbers,** never run on a 1989-95 car. In the repo: not examined.
  Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): Confirmed: setNaIdlePid() copies the 1996-97 values (miata_board.cpp lines
  182-190; rusEFI mazda_miata_na8.cpp lines 28-34). Measure on a 1989-95 car: warm idle 15 min, A/C on and off, lights
  and fan, clutch-in coast-downs from 3000 rpm; passes if idle stays within 50 rpm of target and it never stalls.
- **FW-22 Knock defaults on NB** (see INP-33); **speed ratio** (INP-11); **outputs without a function** (OUT-26).
  Raised in 2 of 3 reviews.
  **State: CAR** (2026-12-21, 7ea0412): A pointer item: knock (INP-33) and speed ratio (INP-11) are CAR in Track 2;
  the outputs without a function are OUT-26, FAIL in Track 1. Measure as those items say.
- **FW-23 No firmware release and no published tuning definition (.ini).** In the repo: recorded in TODO, open. Raised
  in 2 of 3 reviews.
  **State: FAIL** (2026-12-24, b2f3387): still no release. The workflow is ready to publish the bundle, .bin, .dfu,
  .hex, .ini, checksums and firmware/RELEASE_NOTES.md on a tag fw-v1 (no dot in the tag: the console could not find
  the .ini), once build, wideband and simulate are green.
  Before: FAIL (2026-12-21, 7ea0412): TODO.md line 42 "Publish a firmware release: the Releases page is empty"; no
  fw-v* tag exists in this clone (git tag -l: none). The release job (firmware.yaml lines 84-103) runs only on such a
  tag. The .ini exists only as a CI artefact (firmware.yaml lines 62-66).
- **FW-24 First flash:** dfu-util at 0x08000000 needs the merged bootloader + application image; BUILD.md names a file
  without saying which. An application-only image there never boots. Check: CI artefact names against BUILD.md. In the
  repo: not examined. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): BUILD.md line 116 and firmware/README.md lines 40-46 now name
  rusefi_miata-ecu.bin as the merged bootloader + rusEFI image at 0x08000000, and CI checks the merged layout of
  deliver/rusefi.bin (firmware.yaml lines 51-54, check_image.py). But rusEFI's action uploads deliver/rusefi*.bin
  under the artefact name rusefi_miata-ecu.bin (custom-board-build/action.yaml lines 464-467), so the file a user
  unpacks or that a release publishes keeps its deliver/ name (rusefi*.bin), not the name in the dfu-util line, and
  openblt_miata-ecu.bin sits beside it (firmware.yaml lines 100-101 copy both into a release). Measure: blank module,
  follow BUILD.md section 5 with a CI artefact; passes if it boots into rusEFI and enumerates.
- **FW-25 Wideband flashing only through the main MCU** (WB-23); the button text says about 15 s where VERIFICATION
  says 6-8 s. Raised in 2 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Texts disagree: board_popular_vehicles.ini line 7 and firmware/README.md
  line 190 say about 15 s; VERIFICATION.md line 205 says 6-8 s. Estimate: image 26,736 bytes, written and read back in
  256-byte blocks at 115200 baud 8E1 (wideband_uart_flash.cpp lines 63, 71, 297), about 59 kB on the wire, 5.6 s plus
  erase and acknowledgements. Measure the time from the button to "done" on a module; passes if it is within the time
  the button states. Flashing only through the main MCU is WB-23.
- **FW-26 Bootloader update path ran only in emulation on an F407;** the merge tool fills gaps with leftover data
  (harmless). In the repo: recorded. Raised in 1 of 3 reviews.
  **State: BENCH** (2026-12-21, 7ea0412): Measure on a real F405 module: update the firmware three times through the
  rusEFI console (OpenBLT), once with power cut mid-transfer; passes if each completed update boots with the tune
  kept, and after the cut the bootloader stays in update mode and a second update succeeds.
- **FW-27 rusEFI is pinned at 1374bd07 and the wideband firmware at prod-2026-01:** upstream safety fixes since then
  are not tracked. In the repo: partly recorded. Raised in 2 of 3 reviews.
  **State: OPEN** (2026-12-21, 7ea0412): Confirmed: firmware/ext/rusefi is 1374bd07 (git ls-files -s), dated
  2026-10-30; the wideband source is rusEFI's submodule at prod-2026-01 27e115b (firmware/wideband/README.md line 25).
  No procedure or TODO entry for reviewing upstream fixes was found (grep of TODO.md). Missing: the owner's decision
  on tracking.
- **FW-28 A Burn made with the engine running is written to flash only once the engine has stopped.** rusEFI
  1374bd07 storage.cpp lines 37-53: on F4 the settings write waits for rpmCalculator.isStopped(). On 1989-2002 the
  key switches the main relay, so the board loses power at key-off before the engine reads as stopped; unless USB
  still powers it (D10), the pending write is lost and the next start runs the previous tune with no warning. In the
  repo: not examined. Raised by the verification run of 2026-12-21.
  **State: BENCH** (2026-12-21, 7ea0412): Measure on a 1989-2002 motherboard with a running engine simulator: change
  one visible value, Burn, unplug USB, stop the stimulus and cut the 12 V within 0.5 s, power up and read the value;
  passes if the change was kept. If it was not, TunerStudio or the docs must say that a Burn needs the engine stopped.
