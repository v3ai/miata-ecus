# To do

The project's open work in one list. Tick an item (`- [x]`), add the date and the commit, and move it to **Done**
when it is finished; add new items under the section they belong to. Details stay where they are written up: each
item links to them.

## To decide
Questions from the studies and checks of 2026-12-29, for the combined boards. Prices are per board at 30 boards. Also open, with their details under Next: how the 1989-93 injectors are fired, 2O on 2001-05,
R228 on 1989-93, marking the years so a 1999-2000 board cannot go into a 1996-97 car, the throttle input's resistors, the heater fuse F201, and the parts changes in the verification list.
- [ ] **The 80 holes that join the two halves (J1, J2).** (1) Keep 0.9 mm. (2) 0.5 mm in the same 1.6 mm circle, no rings on the inner layers: looks almost solid, more ground copper between the holes, same price,
  no track moves. (3) Solid circles on both sides with a small plugged via beside each: same price, about 45 new vias and short tracks per board. Suggested: 2.
- [x] **Injector drivers 3 and 4 stay on the 1989-93 board** (Q3, Q4 and their diodes; corrected 2026-12-30). The earlier suggestion to leave them off was wrong: 1993 California cars have one wire per injector and need all four
  (Mazda's 1993 wiring diagram and terminal table: injector 3 on 2Y, 4 on 2Z).
- [ ] **Leave Q6 off the 1996-2000 boards:** saves $1.56. It only heats the car's own front oxygen sensor, which our install guide replaces with the wideband.
- [ ] **Leave Q8 off the 1989-93 and 1996-97 boards:** saves $1.56. It is only a spare output there (add-on plug pin 4).
- [ ] **Q6 on 1989-95 (purge valve) and Q8 on 1994-95 (fuel pressure solenoid):** the firmware drives neither. Add presets, or leave the parts off ($1.56 each). Goes with D8 below.
- [ ] **V8 support: drop it for this board?** Nothing on the board is there for a V8, so nothing has to come out. Adding it would cost about $10 to 18 and make the board 16 to 29 mm taller. Suggested: drop it, and
  make a separate board if it is ever wanted.
- [ ] **Remove what nothing uses:** J2 holes 19-22 (old magnetic sensor inputs, or tie them to ground), R116 and R119 (other oxygen sensors). Saves cents, makes the board simpler. Suggested: yes.
- [ ] **Nitrous arming and external wideband inputs** (add-on plug pins 9 and 7): keep or drop? They cost $0.03, but we advertise them. Suggested: keep.
- [ ] **1996-97 and 1999-2000: one shared parts list for the two boards?** The parts are nearly the same. One board for both is not practical (about 35 solder bridges). Suggested: two boards, one list.
- [ ] **One board for 1989-95 with solder bridges only, or two boards?** On hold since 2026-12-29. About three bridges would do; the split into two boards is the current plan.
- [ ] **1989-93, a car without its airflow meter: run the fuel pump from the pump output?** JP206 now sends 2O to the boost output, so such a car loses boost control. Sending it to OUT_FP would free boost and
  need no pin change in TunerStudio. To be checked first.
- [ ] **Look up on a car, then decide:** does the 1996-2005 tachometer wire need the pull-up we leave empty (R237)? The same question for the alternator wire (R243, D206) is M5 below.

## Next
- **Decided 2026-12-29: only the combined one-board design is developed from here on** (motherboard and daughterboard circuits on one PCB, one
  board per year range). The separate daughterboard and motherboards stay in the repository for reference; new layouts are checked as the joined board.
- [ ] **Split 1989-95 into a 1989-93 and a 1994-95 board** (decided 2026-12-29). Drafts of both are in
  [boards/drafts/one-board/](boards/drafts/one-board/README.md). Left: the final daughterboard layout, schematics, parts lists,
  factory files, INSTALL and the website.
- [ ] **1989-93 complete kit: a real throttle sensor and an [aluminum bracket](additional-parts/tps-bracket/README.md)** (decided 2026-12-29). Print
  the bracket and fit it on a car, get a machining quote, then add both to the product page.
- [ ] **Throttle input draws more from the sensor than Bosch allows:** the 5.6k / 10k divider takes up to 0.27 mA from the wiper; the
  [data sheet](https://www.motofab.com/data/pdf/bosch_tps_1100_1150.pdf) limit for the 0 280 122 001 is 0.018 mA. Decide on the next
  daughterboard: larger resistors (about 280k in all, then clamp leakage when hot matters) or a buffer. Same input on every year.
- [ ] **Decide how the 1989-93 injectors are fired** (raised 2026-12-29, open). Two injectors share each wire and one clamp diode (D46, D47). Firing each
  pair twice per cycle (batch, as now) puts the clamps at an estimated 129 °C at a steady 7200 rpm with 20 mH injectors (limit 150 °C; closed case, 40 °C air outside it),
  146 °C at 60 °C air, and about 211 °C in the worst case (24 mH, 12 ohm). Once per cycle: 94 °C, worst case 137 °C ([temperatures](boards/drafts/one-board/verification/temperature.md)).
  Measure a stock injector's inductance and resistance first; weigh idle and low-load fuelling, where one long pulse per cycle spreads the fuel less evenly.
- [ ] **1996-2005 cases: thin plastic at the stock-bracket screw holes** (found 2026-12-29): 0.6 mm near the heat-sink side's upper corner, 0.28 mm at one point left of the harness header on
  1996-2000, where 1.5 mm is the aim. `case/check.py` samples 9000 random points, so it passed or failed by luck: make it test these places every time, then move the holes or thicken the wall.
- [x] 2026-12-30: **`case/check.py` tests the combined boards' real parts,** from the viewer's part boxes, each grown by 0.5 mm. It finds the old 1999-2000 board's F202, which touched the case (moved).
- [ ] **2003-05 cars without an immobiliser: the fuel pump may be on 2O, which the 2001-05 board leaves open** (found 2026-12-29). Mazda's 2003, 2004 and 2005 wiring
  diagrams run the pump relay from 2O (red) without an immobiliser and from 2M (red/white) with one; its voltage tables list 2M only. If the diagrams are right, the pump does not run on those cars.
  **To decide: join 2O to 2M on the 2001-05 board?** That covers both, and there is room for the track on the top copper (2O down between the pin columns to 2M).
  The released 2001-05 boards leave 2O open too. Check on a car.
- [ ] **1989-93 board, before ordering: R228 would be left off.** It is the 270 ohm feed of the kit's throttle sensor and has no order code. **To decide: fix it now?** Give R228 the code C17590
  (also item 4 of the [verification list](boards/drafts/one-board/verification/README.md)). R238 and R239 stay fitted, as the file has them (corrected 2026-12-30): 1993 California cars need them. On an automatic
  that is not a 1993 California car R239 must come off, because 2Z is its gearbox computer's wire: put that in the installation guide, or ship those boards without it.
- [ ] **Never let a 1999-2000 board go into a 1996-97 car:** the plugs fit each other, and the car's main 12 V (4B) meets the board's ground (3B): a short circuit, limited only by the car's
  fuse. The other way round the board has no power. Found 2026-12-29 while looking at one board for both years, which would need about 35 solder bridges. Mark the year clearly on board and case, or
  leave 3B open if the header's other ground pins can carry its current.
- [ ] **`firmware/tools/board_thermal.py` lets heat cross the gaps between two nets' copper** (found 2026-12-29), so it hides the effect of spreading copper and reads
  too cool for small copper areas: the 1989-93 clamps come out at 161 °C instead of the 98 to 134 °C reported before. Keep the nets apart in it, then rerun the released boards.
- [ ] **Carry out the findings of the 2026-12-29 simulation and verification** of the combined boards: 4 must-fix, 10 should-fix, firmware lines and
  measurements, in one [list](boards/drafts/one-board/verification/README.md).
- [ ] **Heater fuse F201 (F1 on the older motherboards): 5 A hold / 10 A trip does not look right** (raised 2026-12-29; reopens D3 below, which kept
  the 5 A part). It feeds only the wideband sensor's heater, through plug contacts rated 3 A, so a fault of 5 to 10 A can run without tripping it. Against
  a smaller resettable one: the 4 A part holds 2.65 A at 60 °C, under the 3 A warm-up. Look at a limit on the warm-up current in the firmware with a
  smaller fuse, a one-time or blade fuse (holds its rating better when hot), and an electronic high-side switch with a set current limit. **Suggested 2026-12-29: 2920L330/33GR (C19078757), 3.3 A hold / 5.5 A trip, same pads**; measure a hot warm-up (WB-07). The bench measurements WB-06 and WB-07 decide the size.
- [ ] **Buy sample throttle sensors** (Bosch 0 280 122 001 type, [list](additional-parts/tps-bracket/README.md#the-sensor)): two or three cheap makes and one Bosch, and sweep-test them.
- [ ] **Make the boards readable by OBD1 and OBD2 tools** (wanted 2026-12-30). Not a way through an emissions inspection: the self-tests those check do not run in our firmware, and must not be reported as passed.
  - [ ] **OBD2 over CAN, no board change:** rusEFI already answers live-data requests (rpm, coolant, MAP, throttle, timing, lambda, battery). Try it with a separate OBD2 socket on the add-on plug (CAN, 12 V, ground) and a phone adapter.
  - [ ] **Fault codes:** rusEFI's answer to the read-codes request is unfinished (`obd2.cpp`, `handleDtcRequest`). Write reading and clearing.
  - [ ] **1996-2005, the car's own port:** it uses the K-line, on 1D (1996-2000) and 3Q (2001-05), open on every board. Next board: a K-line transceiver with pull-up and surge protection, on the processor's free serial
    port (UART4, U1 pins 78 and 79). Firmware: ISO 9141-2 and KWP2000 start-up and messages; rusEFI's `kline.cpp` is for Honda only. Check on a car of each year which of the two the stock ECU speaks.
  - [ ] **1989-95, blink codes:** firmware only: translate rusEFI's codes to Mazda's two-digit ones (`custom_board_milCodeTranslator`); it already blinks its own on the check-engine lamp. Next board: connect the test pin
    of the diagnosis box as an input (1K on 1989-93, 2H on 1994-95), and on 1989-93 the fault-code wire 1F as an output for code readers.
- [ ] **Act on the 1989-95 link check of 2026-12-31** ([findings](boards/drafts/one-board/verification/links-1989-95.md)): what was new, what our documents have wrong, and what is only suspected.
  - [ ] **1994-95: the tachometer may stay dead,** because 2I has no pull-up on our boards. Fit R237, and try it on a car.
  - [ ] **1994-95: the speed wire needs its pull-up** (R220): it is a switch to ground.
  - [ ] **Correct the documents** listed there: the combine plan (2L's voltage is backwards, and a wrong setting can do damage), INSTALL's coil-on-plug tach wires for 1994-95, and the notes on JP205.
- [ ] **Act on the scan of every version, 1989-2005** (2026-12-31, [findings and list](variants/README.md)): 651 entries by year and market, from documents only.
  - [ ] **Decide the board changes:** pump to 1V (1996-97), 3P (1999-2000) and 2O (2001-05); 2F as crank input and the tachometer on 1F (1989-95); a link in the 4D feed (2001-05).
  - [ ] **Correct the documents** listed there. First: the Mazdaspeed hazard is 4D, not 4R, and the 2001-05 button goes by the voltage on 4AF, not by the year.
  - [ ] **Shop:** ask for market, engine, gearbox, ECU number and, for a European 1.6, the label (B6HA must not be used as it is).
  - [ ] **Check on cars:** a European or Japanese 72-pin car (4AF, 3H, 4S, 2M, 2O, 4D), a US car with three-wire coils (2I or 1F), and one automatic.
- [ ] **Support California cars** (wanted 2026-12-31). Partly done: on 1993 California cars, which have one wire per injector, injectors 3 and 4 get their own drivers through R238 and R239 (R38 and R39 on the released
  board). Never tried on a car. Left:
  - [ ] **1993, manual:** confirm 2Y = injector 3 and 2Z = injector 4 with a meter on a real car. Our guides quote Mazda's 1993 wiring diagram and terminal table without saying where to find them: add the source.
  - [ ] **1993, the rest of the plug:** these cars have a different ECU, so compare all 48 cavities. Found so far: 1T carries the rear defroster's relay wire on them and is empty on the others
    ([1993 diagrams](https://www.miataforumz.com/1990-200-Miata-Wiring/93sys.pdf), page 2, "California 1993 only"). Our board leaves 1T open, so that one does no harm.
  - [x] **1993, automatic:** settled 2026-12-31: its gearbox computer is on 1I, and on 2Z on federal and Canadian cars ([1993 diagrams](https://www.miataforumz.com/1990-200-Miata-Wiring/93sys.pdf), page 11). So the injector 4 link may be closed on it.
  - [ ] **If 1989-93 and 1994-95 become one board:** the injector 4 link must be closed on a 1993 California car and open on every other 1989-93 automatic. Say so on the board, in INSTALL and at order time.
  - [ ] **Injection mode:** the 1989-93 button fires in pairs (batch). Decide whether these cars get sequential injection, as Mazda fitted it, by a setting in the guide or a button of their own.
  - [ ] **The other years:** look for California differences. Found so far: 1990's 2H is a link to ground on California cars and open on the others (1990 workshop manual, page F-129; our board does not read it), and on 1999-2000
    the rear oxygen sensor is wired differently, but not at the ECU plug. 2001-05: no difference found. 1991, 1992 and 1994-97: nothing found yet.
  - [ ] **Shop:** the 1989-93 page says "1993 California cars: write to us first". Make it a choice when ordering.
  - [ ] **The law, apart from the wiring:** California wants an Executive Order from its Air Resources Board (CARB) for parts that change a car's emission controls
    ([CARB's advisory](https://ww2.arb.ca.gov/sites/default/files/2020-07/Advisory_292_7.10.20.pdf)). We have none. Find out what that means for selling there before advertising California support.
- [ ] **Confirm the base tune at full throttle with a wideband log** (2026-12-30). 1989-97: the fuel table is trimmed at high load and rpm, because rusEFI cut all fuel near the red line (110 % injector duty on 1989-93). 1999-2005: the
  table looks lean at full throttle (air for roughly 100 hp from a 140 hp engine); not changed, needs a log or a better table.
- [ ] **Shop page text on PayPal** (not in this repository): add "not for Mazdaspeed cars", "2003-05 without an immobiliser: check the pump wire first" and that the wideband plug is a Molex Micro-Fit, not AEM's.
- [ ] **The released 1989-95 board drives the wrong fan wire on early cars:** 1R is the main radiator fan's relay, not the second fan
  (Mazda 1990 workshop manual, page F-129), and 1L is empty. The car's own thermoswitch still runs the fan. Correct the 1R wording in the README and INSTALL.
- [ ] **Carry out the decisions on the first verification run's findings,** D1 to D18, all answered on 2026-12-22 except D8
  and D9 ([record](VERIFICATION.md#verification-run-of-2026-12-21);
  [checklist](verification/README.md): 351 points, 50 known wrong, 144 to measure on a bench and 66 in a car, 62 open, 29 right).
  The run fixed nothing: each fix is its own step. Each line gives the choices; "Suggested" is the run's recommendation. The faults
  are described under [Known faults on the boards](#known-faults-on-the-boards), by the same checklist numbers. "Run verification on
  the boards" means one such run.
  - [ ] **D3: heater fuse F1 (5 A) against the wideband plug's 3 A contacts** (WB-04, WB-05, WB-27). (1) Keep 5 A, as AEM fuses the
    same harness; record it as accepted and correct the comment in `scripts/mb_common.py`. (2) The 4 A part: it holds 2.65 A at 60
    °C, under AEM's 3 A warm-up figure, so it would trip. (3) Limit the warm-up current in the wideband firmware, then fit a smaller
    fuse. Suggested: 1, after two bench measurements: 5 A through J2 for 30 minutes (WB-06), and a cold-sensor warm-up with the
    board at 60 to 70 °C (WB-07), where the 5 A part itself holds only 3.3 to 2.9 A.
    **Reopened 2026-12-29** (F201, above). **Decided 2026-12-22:** option 1, keep 5 A. The comment is corrected (2026-12-24); the two bench measurements (WB-06, WB-07) stay to do.
  - [ ] **D4: a wideband sense wire shorted to battery burns R108 / R110** (WB-03, WB-09). (1) Accept it and write the repair into
    the build notes. (2) A small resettable fuse in each wire, once a simulation shows the pump circuit tolerates it. (3) Larger
    resistors, which only delay it. Suggested: 1, plus the bench check of Q20 in the same fault at 24 V (PWR-18).
    **Decided 2026-12-22:** option 1, accept it and write the repair down (done 2026-12-24, end of section 6 of [BUILD.md](BUILD.md#6-flash-the-on-board-wideband)); the bench check of
    Q20 stays to do.
  - [x] **D5: an ignition pin released while running is not held low** (IGN-01). (1) Add the four ignition pins to the firmware's
    parking list. (2) Lower RN1 to 4.7k. (3) Accept it and tell users to cycle the key after changing ignition pins. Suggested: 1.
    **Decided 2026-12-22:** option 1, in the firmware.
    **Done 2026-12-24** (1e83e99); on a board still to be measured (IGN-01).
  - [x] **D6: a first Burn cut off after a firmware update can bring the car back as a 1989-93** (MCU-11). (1) Correct the fallback
    in rusEFI's `readConfiguration()`, as a board patch and offered to rusEFI. (2) Write both copies once after an update, before
    the user can Burn. (3) Accept it, with a sentence in the update notes: first Burn with the key held on, then check the year.
    Suggested: 3 now, 1 with the next firmware work.
    **Decided 2026-12-22:** option 3 now, option 1 with the next firmware work.
    **Option 1 done 2026-12-24** (1803cf3), option 3 is in the release notes. To decide: offer the patch to rusEFI.
  - [ ] **D7: parts rated to 85 °C are not in the thermal report** (THM-03). (1) 125 °C-grade parts on the same footprints, where
    JLCPCB stocks them. (2) Add U11, U12, U15 and U102 to `board_thermal.py`'s report and the stated limits, and measure them in the
    closed case. (3) Accept 34 / 50 °C case air as the limit for sustained high load. Suggested: 2 now and price 1; if the parts
    cost little, change them in the same daughterboard revision as D1 and D2.
    **Decided 2026-12-22:** option 2 now, and price option 1.
  - [ ] **D8: three stock outputs that no preset drives** (OUT-26: purge 1989-95, pressure regulator 1994-95, VICS 1999-2000). (1)
    Add presets. (2) Describe in INSTALL.md how to set each up by hand in TunerStudio. (3) Accept, per year. Suggested: 2 now, 1
    after a car test, which the thresholds need.
    **Tabled 2026-12-22:** more research first: what each of the three solenoids does on the car, what is lost without it, and how
    it would be set up.
  - [ ] **D9: name the surface finish in ORDERING.md** (ASM-08): ENIG for the daughterboard, lead-free HASL (ENIG optional) for the
    motherboards. Suggested: yes.
    **Tabled 2026-12-22:** more research first: ENIG or HASL for the motherboards, whose lands carry the module, and the price
    difference.
  - [ ] **D10: USB-C socket's locating holes 0.194 mm from its own ground pads** (ASM-23). (1) Accept it with a recorded DRC
    exclusion. (2) Trim the corners of the four outer pads. Suggested: 1.
    **Decided 2026-12-22:** option 1, accept it and record the DRC exclusion.
  - [ ] **D11: no firmware release, and the Firmware workflow is red** (FW-23, TOOL-21). (1) Fix the build date in
    `firmware/wideband/build.sh`, rebuild the wideband image once, then push a `fw-v` tag to publish. (2) Publish now and repair the
    check later. (3) Keep sending the .ini by hand. Suggested: 1, and reword firmware/README.md until then.
    **Decided 2026-12-22:** option 1, and wider: a repeatable firmware build and the tune files, published together on GitHub and
    on the website.
    **2026-12-24:** the build date is fixed and the release is prepared. The Firmware workflow is green again. Left:
    `sim.yaml` by hand and a try on the 1996-97 car, then `git tag fw-v1 && git push origin fw-v1` (no dot in the tag), a link to the .ini on the
    website, and README.md's "none has been released yet".
  - [ ] **D12: November boards, R110 is 0.62 ohm** (NOV-01): replace it with 62 ohm (C17971) on every module before the wideband is
    used ([BRING-UP.md](ordered-boards/2026-11/BRING-UP.md) step 1). Suggested: yes.
    **Decided 2026-12-22:** yes, on every module.
  - [ ] **D13: November boards, R21 / R22 are not fitted** (NOV-02): fit the two 4.7k resistors (C23162; BRING-UP.md step 6).
    Suggested: yes.
    **Decided 2026-12-22:** yes, on every motherboard.
  - [ ] **D14: November boards, no series resistor at the injector and valve drivers' inputs** (NOV-03). (1) Accept it for these
    boards, written down. (2) Rework eight driver inputs per module by hand with 220 ohm. Suggested: 1.
    **Decided 2026-12-22:** option 1, accepted for these boards.
  - [ ] **D15: the MAP sensor MPX5700AP is "not recommended for new designs"** (SRC-01): buy the sensors for the next batch now; a
    connector for an external sensor at the next motherboard revision. Suggested: yes.
    **Decided 2026-12-22:** buy the sensors for the next batch now. No connector for an external sensor.
  - [x] **D16: harness headers** (SRC-02): buy them before the boards, and add LCSC C5166246 (TE 178780-1) to the 1996-97 and
    1999-2000 self-order lists. Suggested: yes.
    **Decided 2026-12-22:** add C5166246 to the two lists. Buying the headers first is not made a rule.
    **Done 2026-12-24.**
  - [x] **D17: one pass over the documents** that disagree with the boards (the *Documents* list under [Tooling and
    docs](#tooling-and-docs)). Suggested: yes; DOC-02, INV-02, MB-37, DOC-03 and the safety table first.
    **Decided 2026-12-22:** yes, in two passes over the documents.
    **Done 2026-12-24.** Left: the website when the current boards go on sale, and the costed BOMs (SRC-07), both below.
  - [x] **D18: one pass over the check tools and CI** (the *Tools and CI* list under [Tooling and docs](#tooling-and-docs)).
    Suggested: yes; INV-01 and TOOL-03 first, then run the fault simulator again.
    **Decided 2026-12-22:** yes, the whole pass, in the suggested order.
    **Done 2026-12-24;** the Boards workflow has run green on GitHub.
  - [x] **Also to decide:** redraw the shop photos and the install-guide pictures now, or when these boards go on sale (*Shop
    pictures and text* under [Tooling and docs](#tooling-and-docs)).
    **Decided 2026-12-22:** when the current boards go on sale. **Changed 2026-12-31:** done now, with the combined boards.
- [ ] **Board design service** ([design.html](https://singularityboards.com/design.html), text in
  [website/site/pages/pages.js](website/site/pages/pages.js)):
  - [ ] Check what the page promises: what $5,000 covers and what costs extra, payment before we have seen the idea (money back if it needs more than $5,000), changes after
    the schematic and after the layout, the customer gets the KiCad files, designs stay private.
  - [x] 2026-12-14: *Buy it now* button, through a PayPal Payment Link (`"design_link"` in [website/shop/shop.json](website/shop/shop.json)).
  - [ ] Decide the About page's opening line (`WHO` in `pages.js`).
  - [ ] Advertise it outside the website.

- **Decided 2026-12-31: the boards ordered in November 2026 are prototypes, not to be sold to others.** The shop is closed. The website shows the combined boards as designs in development.
  - [ ] **At PayPal: switch off the five boards' payment links** (they work without the website). Keep the board design link.
  - [ ] If anyone has bought one, write to them: the wideband fault (R110) and the rest of [BRING-UP.md](ordered-boards/2026-11/BRING-UP.md), and a refund.
- [ ] **When boards go on sale, at PayPal: ten links, one per board and package** (ECU only $350, Complete kit $550), so *Buy now* opens the exact
  checkout. Then put them in [shop.json](website/shop/shop.json) (that turns the package selector on), rename *Board only* to *ECU only*
  in [make_products.py](website/products/make_products.py), and switch the five shared links off.
- [ ] **When boards go on sale, at PayPal:** stock so that *Board only* and *Complete kit* together are no more than the boards there are; block non-US
  shipping addresses; an Alabama sales tax license
  ([website/shop/README.md](website/shop/README.md)).
- [ ] **Check the new case outline and holes on a real 1996-2005 case before any board is ordered.** Motherboards rev 0.21 (1996-97) and 0.22
  (1999-2005; 1999-2000 is 0.23 now) have the stock outline, screw holes and header place, measured from photographs
  ([research](research/stock_ecu_hole_patterns.md)). With calipers on a stock board or case: corner holes 143.84 x 148.98 mm apart, side
  hole 65.9 mm from the header-end corner hole, header pegs, plug opening, height inside. A 1:1 paper print laid in the case is a first check.
  - [ ] Side screw H3: measure the gap the stock heat sink's foot leaves, and name the washers.
  - [ ] 1999-2000 (rev 0.23): try the cut for the 76-position header on a real case, then correct the figures in [INSTALL.md](INSTALL.md), section 3, and add a picture.
    **Decided 2026-12-22:** no 64-position TE 176122-6 (hard to buy); the instructions say to cut the stock case.
- [ ] **Boards already made for 1996-2005 (November 2026) do not bolt into the stock case:** decide how they are held (adapter plate, other
  enclosure) for our own testing, and put it in the [installation guides](website/site/install/README.md).
- [ ] **Try the edge add-on header on a real plug and case** (J5, JST PUD, motherboards rev 0.27 / 0.22 / 0.24 / 0.23): crimp a PUDP-20V-S plug,
  plug it in beside the wideband and USB-C plugs, reach both latches with a small screwdriver, and see whether the 2 mm strips between the case openings hold.
- [ ] **Print the first case and try it** ([case/README.md](case/README.md), rev 0.2): the board, the harness plugs, the MAP hose (on the ordered
  boards it turns inside the case), the stock brackets (print `gauge.stl` first and hold it against a stock ECU: the M5 positions are from photographs), the space in the car, and how warm it gets inside.
- [ ] **Oxygen sensor leads for the complete kits:** Molex 43025-0600 at the board's end, made and metered by hand.
- [ ] **Make the prototypes ready for testing** (not for shipping, decided 2026-12-31): the rework under *Known faults on the boards* (R110 above all), then
  flash and bench-test ([list](website/shop/README.md#before-you-ship-a-board)). Only the 1996-97 board has run in a car.
- [ ] **Publish a firmware release:** the Releases page is empty, so nobody can download the TunerStudio definition (`.ini`) for a
  board. The [installation guides](https://singularityboards.com/install/) tell people to write to us for it.
- [ ] **Installation guides on the website:** correct them after each year's first install, and swap in real photos
  ([website/site/install/](website/site/install/README.md)).
- [ ] **Air-temperature connectors in the engine bay: make sure they are right, then put them on the BOMs.** Only for cars whose
  airflow meter (1990-97) or stock airbox (1999-2005) comes out. Details: [research](research/iat_adapter_connectors.md#still-open).
  - [ ] Buy one per year range and fit it to a real harness plug; ring out which cavities carry the two sensor wires (one on the
    1994-97 plug may be 5 V). Least sure: 1989, 1995-97, 1999-2005 other than the Mazdaspeed.
  - [ ] 1990-93, 7-way: Hummelink AFMNA6M (backorder on 2026-12-12), or the Speedy EFI 89-93 delete plug. Find the maker's own
    part number. The fuel pump needs its own wire once the meter is out.
  - [ ] 1994-97, 5-way: Ballenger CONN-100984, terminals CONN-100069, seals CONN-00145 (kit CONN-76059, pigtail CONN-86059), or
    the MiataSource 94-97 harness.
  - [ ] 1999-2005, 2-way: Ballenger CONN-85972 lead, or CONN-100305, CONN-100306, CONN-100005, CONN-00119 (kit CONN-75730,
    pigtail CONN-85730).
  - [ ] Sensor end, every year: GM sensor SNSR-02057PK (already on the BOMs), or plug CONN-51558, CONN-56468, CONN-56559.
  - [ ] Check price and stock at Ballenger (last read in November), then add the parts as optional, customer-fitted rows to each
    year's file in [bom/](bom/) and bom/ordered-2026-11/, and to `additional-parts/order_all_boards.csv`.

## Known faults on the boards
What is known to be wrong, collected on 2026-12-21 from the board checks, the reviews and the ordering guide. Things nobody has
tested yet are under *Build and test on hardware*.

### Current boards (daughterboard rev 0.17, motherboards rev 0.27 / 0.22 / 0.24 / 0.23)
- [ ] **A severe spike on the car's 12 V wire can take the 5 V regulator U2 past its 44 V limit** (found 2026-12-30 for these boards; item 2 of the combined boards'
  [list](boards/drafts/one-board/verification/README.md)). Calculated at U2's pin: 32 to 48 V for a +50 V ISO 7637-2 pulse 2a, 59 to 82 V for +112 V, for 2 to 7 microseconds. How big the spike is in a Miata is not known. Fix: 100 uF 50 V electrolytic
  from +12V_F to ground at U2 (C2983307): 30 to 34 V. Needs a new board revision. With it, decide on R7 (item 15 there). The rev 0.9 prototypes stay at 44 V or less. Items 7 (D8) and 11 (C61) of that list are on these boards too.
- [ ] **An ignition pin released while running is not held low** (IGN-01): fixed in the firmware on 2026-12-24
  (1e83e99), in no released build yet. Measure it on a board.
- [ ] **A first Burn cut off after a firmware update can bring the car back as a 1989-93** (MCU-11): fixed by a patch
  to rusEFI on 2026-12-24 (1803cf3), in no released build yet. Try it on a board. Builds before that: make the first
  Burn with the key held on, and check the year afterwards.
- [ ] **Parts rated to 85 °C are not in the thermal report** (THM-03): the level shifters U11 / U12, the clamp reference U15 and the
  wideband processor U102. By the last recorded model they reach 85 °C at about 50 °C case air (34 °C on a 1989-93 car in batch mode at
  sustained high load). Add them to `board_thermal.py`'s report, measure them in the closed case, and price 125 °C-grade parts.
- [x] 2026-12-28: **the surface finish is in the order notes** (ASM-08): lead-free HASL, possible since the daughterboard has four layers (rev 0.17).
- [ ] **The README's and the shop theme's pictures still show daughterboard rev 0.16** (the 3D viewer is up to date) (six layers; the parts are in the same places).
- [ ] **USB-C socket: locating holes 0.194 mm from its own ground pads** (ASM-23), under the board's 0.25 mm rule and 0.006 mm under
  JLCPCB's figure for tracks. KiCad's library footprint, unchanged. Accept it with a recorded DRC exclusion, or trim the pads' corners.
- [ ] **The wideband plug's contacts are rated below the heater fuse.** J2 is a JST PUD header again (for AEM's harness 30-3427): JST
  rates its contacts at 3 A, and F1 holds 5 A and trips at 10 A. In normal use the heater stays inside the rating (up to about 2.8 A
  for the first seconds from cold by our estimate, about 1 A warm), but a fault drawing 3 to 10 A is not switched off.
  **AEM's answer (by email, 2026-12-21):** the harness wires are 22 AWG; AEM recommends a 5 A inline fuse; the draw is highest
  during the heat cycle, typically 3 A; replacement pins are the ones listed in the instruction manual. So F1's 5 A is what AEM
  fuses this harness with, and AEM's own heat-up figure, 3 A through this same plug, is at JST's rating for the contacts.
  Decided 2026-12-22 (D3): keep 5 A as AEM does. Not chosen: a 4 A fuse (LUTE 2920L400/30GR, C19078761, same pads),
  which holds only 2.65 A at 60 °C, below
  AEM's 3 A heat-up figure; or the 3 A one with a gentler warm-up in the wideband firmware. (WB-04, WB-05, WB-27 in the checklist.
  The 5 A part itself holds 3.32 A at 60 °C and 2.92 A at 70 °C, close to AEM's 3 A: measure a warm-up on a hot board, WB-07. The heater
  switch Q101 limits at 12 to 24 A and sits on the low side, so it protects only itself.)
- [ ] **The November 2026 boards for 1996-97, 1999-2000 and 2001-05 do not bolt into the stock case:** they have the 1990-95 outline and holes
  (fixed on rev 0.21 / 0.22; see Next). On 1999-2000 boards of rev 0.8 to 0.21 the 76-position header also needs the case cut; the
  November 1999-2000 board (rev 0.7) has the 64-position one.
- [ ] **A wideband wire shorted to battery burns a resistor on the daughterboard** (N3). The only real failures left in
  `board_checks.py`: the trim-resistor wire (J2 pin 1) overloads R108 (47 ohm, 0.25 W: 2.3 W at 14.4 V), the pump wire (pin 5) R110
  (62 ohm: 0.57 W) and R108 (0.42 W). The chips survive; the wideband is dead until the resistors are replaced. In J2, heater + (pin 8)
  sits beside the sense wire (pin 6) and an empty position, not beside either of those two. But pin 1, the trim-resistor wire, sits beside
  pin 2, heater -, which is at battery voltage through the heater whenever the heater switch is off (WB-03, WB-09 in the checklist; PWR-18
  is the bench check of Q20 in the same fault at 24 V).
  Decided 2026-12-22 (D4): accept it. The repair is in [BUILD.md](BUILD.md#6-flash-the-on-board-wideband), end of section 6
  ([VERIFICATION.md](VERIFICATION.md#rev-08-driver-temperature-and-protected-outputs)).
- [x] **"The wideband runs its sensor about 40 °C cold" (N12) was wrong** (2026-12-29): the simulation assumed 1.2 ms per half cycle; the firmware's ADC
  settings give about 0.2 ms, so about 776 °C against 780. Do not apply a calibration ([wideband check](boards/drafts/one-board/verification/wideband.md)).
- [ ] **Processor's analog supply filter is in the wrong place:** C12 and ferrite FB1 are 8 to 9 mm from the processor's VDDA pin (U1 pin 22). The
  readings work; move them beside the pin at the next daughterboard layout ([NEXT-REV.md](review/2026-11/NEXT-REV.md)).
- [ ] **Stock outputs that nothing drives** (OUT-26): the purge solenoid on 1989-95 (2X), the pressure-regulator solenoid on 1994-95 (2R) and the
  VICS intake solenoid on 1999-2000 (3Q) are wired to a driver but the firmware gives them no function; the NB charge-warning lamp
  (1999-2000 1Q, 2001-05 3U) has no driver at all.
- [ ] **Small ones:** the knock amplifier clips above about 284 mV; the MAP sensor's divider loads it above about 210 kPa; in a 24 V jump
  start some analog pins sit at 3.6 to 3.9 V, just over what ST allows (no resistor is over its rating, N6); 1994-95 pin 2L needs
  checking on a car (N11) ([VERIFICATION.md](VERIFICATION.md#open-items)).

### Prototypes: the boards ordered in November 2026 (daughterboard rev 0.9), not for sale
The rework list is [BRING-UP.md](ordered-boards/2026-11/BRING-UP.md).
- [ ] **R110 is 0.62 ohm instead of 62 ohm** (NOV-01), so the wideband reads about lambda 1.0 whatever the mixture is. Replace it on every board (LCSC
  C17971), before lambda protection is used.
- [ ] **R21 and R22 are not fitted** (NOV-02): without them the current firmware reads the A/C request and clutch switches as pressed all the time.
  Fit 4.7k 0603 (C23162).
- [ ] **No series resistor at the injector and valve drivers' inputs** (NOV-03, A1; ST asks for at least 150 ohm): rework Q1 to Q8 by hand with 220 ohm, or
  accept it ([VERIFICATION.md](VERIFICATION.md#the-ordered-rev-09-boards); [why there are no clamp diodes either](research/injector_clamps_and_inductance.md)).
- [ ] **Heater fuse F1 can trip in a hot cabin:** the 3 A part holds about 2 A at 60 °C and a cold heater draws up to 2.25 A. If the wideband
  times out on a hot day, fit the 5 A part (2920L500/30GR, C19078763, same pads).
- [ ] **Vias in the solder pads may not have been filled** (about 470 of them): check the JLCPCB order record. If they were not, look at the Q1
  to Q8 tabs and the processor's pins for solder that ran down a hole.
- [ ] **Header holes are 1.1 mm on every motherboard:** test-fit the harness header before soldering it.

## Build and test on hardware
- [ ] **Write up the first install** (1996-97, motherboard rev 0.7 + daughterboard rev 0.9): the readings
  [quickstart/1996-97.md](quickstart/1996-97.md) asks for, and what was learned.
- [ ] **Build a castellated board** (daughterboard rev 0.17 on a current motherboard): [BUILD.md](BUILD.md) is
  unchecked until then.
- [ ] **Reflowing the two boards together:** figure out whether reflowing, a hot plate or hot air actually works for
  soldering the daughterboard onto the motherboard, or whether something gets messed up. [BUILD.md](BUILD.md) step 4
  describes it but nobody has done it. Check: the daughterboard's own parts going through a second reflow (heavy
  parts shifting, moisture-sensitive parts), the motherboard's plastic parts if the whole board sits on a hot plate
  (harness header, MAP sensor, USB-C, plugs, J5), the very different thermal mass of the 4-layer module and the
  2-layer motherboard, warping, and whether hot air from the top can melt the joints under the module's edges.
- [ ] **Make a test bench with connectors for all Miata years:** the mating ECU-side harness plugs for 1989-93,
  1994-95, 1996-97, 1999-2000 and 2001-05, so any motherboard can be plugged in and run on the bench.
- [ ] **Run each other year in a car:** 1989-93, 1994-95, 1999-2000, 2001-05 (each quickstart says "nothing here has
  been run in a car yet").
- [ ] **First measurements on the first built module** (picked by the verification run; each checklist point says what result
  passes): the heater path at 5 A for 30 minutes and a warm-up on a hot board (WB-06, WB-07, for D3); lambda against a reference
  instrument from 0.8 to 1.2 (WB-01, WB-25); a forced processor fault with loads on, outputs off within 0.6 s (MCU-01, FW-10); +3V3
  through a cranking dip, at least 2.7 V at the processor (MCU-10), and the +3V3 clamp with 0.25 to 1 A pushed in (INV-07, and
  PWR-18 for Q20); temperatures in the closed case at high load, the 85 °C parts included (TOOL-15, THM-03, for D7); each year's
  ignition output at the real igniter or coil, hot, at 7000 rpm (IGN-02); current and voltage drop in the single 12 V cavity
  (PWR-05); the output fuses' hold current when hot (OUT-22, PWR-24).
- [ ] **Measure an injector's inductance** (A3); it sets every clamp energy and board temperature
  ([VERIFICATION.md, Open items](VERIFICATION.md#open-items)). Best from a current trace: an LCR meter does not read the working figure. Searched
  2027-01-01: nothing published for the Miata's own; others of the type point to 9 to 17 mH ([what was found](research/injector_clamps_and_inductance.md)).
- [ ] **Board temperature at sustained high rpm** (Heat, N8): measure the module on a motherboard, in its case, at
  load ([VERIFICATION.md](VERIFICATION.md#open-items)).
- [ ] **Plug an AEM 30-3427 harness into J2** (nobody has): the plug must latch in the JST header, the wire colours must match the print
  beside it, and each J2 pin must reach the sensor-plug pin [INSTALL.md](INSTALL.md#header-pin-maps) gives. AEM's pin numbers are taken
  to be JST's circuit numbers; AEM does not say so. Measure the opening the plug needs in the case edge, and write it into INSTALL.md.
- [ ] **Try the daughterboard key:** measure D5's height on a real board (data sheets say 2.0-2.44 mm) and check that a module
  turned round cannot reach its lands.
- [ ] **NB alternator control wire (M5):** whether it needs the pull-up (not fitted by default).
- [x] **1989-95 tach cavity 2I:** settled 2026-12-31 from the diagrams: on stock cars it is an input, fed by the igniter (1990-93) or the coils (1994-95), not an output. Late 1995 may differ
  ([findings](boards/drafts/one-board/verification/links-1989-95.md)).
- [ ] **Unchecked steps in INSTALL.md:** paired-injector options for track use, the J5 add-on header, the fuel pump
  switching on NA6, the AUX plug ([INSTALL.md](INSTALL.md), each marked **Unchecked**).

## Hardware: next revisions
- [ ] **The MAP sensor's barb is longer than its footprint shows.** NXP's case drawing 867B-04 puts the tip 19.4 to 20.3 mm from the line through the mounting holes
  (half of 17.40-18.16, plus 10.67-11.18); the outline in `MPX5700AP_867B_Flat` ends at 18.9 mm. So the tip stands 0.1 to 1.0 mm past the board's bottom edge, not
  0.4 mm inside it. The holes and pads are right, and the cases have room. Correct the outline in `scripts/mk_map_fp.py` and the silkscreen with the next revision.
- [ ] **Decide whether to remove every shunt jumper (vibration problems):** a push-on shunt can work loose or go intermittent in a
  car.
  - [ ] Where they are: the current 1989-95 board only, JP5 (TACH COP, open on a stock car) and JP6 (2O: AFM or BOOST); the other
    current boards have none. The boards ordered in November each have JP1 (air-temperature source, STOCK or EXT).
  - [ ] What a lost shunt does: JP6 on BOOST runs the fuel pump relay on a 1989-93 car without its airflow meter; JP5 feeds the
    tachometer after a coil-on-plug conversion; JP1 is the air-temperature reading.
  - [ ] Options: 0R links or solder bridges, like the year links (R38-R42); choose by firmware; or keep the headers and lock the
    shunt (tight-fit shunt, a dab of silicone, or a soldered wire). An owner must still be able to change JP5 and JP6 later.
  - [ ] Say what to do about JP1 on the boards already made, and put it in the installation guides.
- [ ] **Decide whether we have the right microSD holder (daughterboard J4), and evaluate other options.** Now: Molex 47219-2001,
  hinged with a sliding lid (LCSC C164170, $0.67, 6,117 in stock on 2026-12-30), chosen over a push-pull type (Molex 104031-0811) that
  holds the card by friction only ([audit, A5](research/rev0.10_design_audit.md)).
  - [ ] Check this one: holds the card under vibration, heat (rated -20 to +85 °C), room to open the lid and reach the card in the
    closed case, height, stock.
  - [ ] Compare with a push-push (spring eject) holder, other hinged ones with a wider temperature range or more stock, and no
    holder at all (memory soldered on the board).
  - [ ] Pick one, and write down why; a different part means a new footprint, the BOM, and its model in
    [viewer/connectors.py](viewer/connectors.py).
- [ ] **F1 and F4 in a hot cabin:** resettable fuses hold less when hot (a similar 1.1 A part holds 0.52 A at 85 °C). F1 is 5 A
  hold since rev 0.23 / 0.19 / 0.20 (about 3.3 A at 60 °C, 2.2 A at 85 °C). Check both data sheets against the boost valve and
  the sensor's warm-up; on the first build, log the heater current with the board hot
- [ ] **Heater feed in a partial short:** F1 (5 A hold) trips only above 5 to 10 A, so a fault drawing 5 to 10 A runs on through
  the 1 mm heater track, the 1.2 mm battery track and J2's contacts (*Known faults*). Decide at the next layout whether to widen the tracks
  ([research](research/wire_and_connector_20awg_microfit.md)).
- [ ] **Raised plastic buttons:** swap BOOT (SW1) and RESET (SW2) for push buttons with a plastic button that stands up a bit more,
  easier to press. Today both are the low XKB TS-1187A SMD tactile switch (1.5 mm high, LCSC C318884, `BTN` in `scripts/design.py`).
  Asked for again on 2026-12-23. Check the height under the case lid. Pick one JLC stocks
  with the same footprint if possible, else update the footprint and the placement.
- [ ] **Are parts too close to each other, on every board?** Check the daughterboard and each motherboard. KiCad DRC
  passes, but that covers copper clearances; check part spacing too: courtyard overlaps (and whether the DRC rule
  for them is on), JLCPCB's assembly spacing rules, room for an iron or hot air to rework a part, tall parts
  beside connectors and the buttons, and hot parts (drivers, regulators) side by side.
- [ ] **MAP sensor MPX5700AP is NRND** (SRC-01, D15): buy the sensors for the next batch now; no connector for an external
  sensor (decided 2026-12-22) ([VERIFICATION.md](VERIFICATION.md#open-items), Supply).
- [ ] **Relay and ignition pull-down switch ZXMS6004FFTA (Q9-Q19) was out of stock on 2026-12-28**, all versions. Replacement
  NCV8402A (C77755) needs a new footprint ([component audit](research/component_audit_2026-12.md)).
- [ ] **Component audit, December 2026**: a verdict for every part, no board changed yet. Pick what goes into the next layout
  ([component audit](research/component_audit_2026-12.md)).
- [ ] **Harness headers: look the stock up again before an order** (SRC-02). They are current parts: TE lists 174917-6, 178780-1 and 353830-5 as
  Active ("not currently available" on TE's pages is TE's own web shop), and distributors held stock on 2026-12-21. LCSC holds few
  (32 of C592838 and 18 of C5166246 that day; 353830-5 has no LCSC number). Check a 174917-6 listing against the footprint:
  [ORDERING.md](ORDERING.md) warns of two pitches.

## Tooling and docs
- [ ] **Checklist points known to be wrong in the tools and documents** ([verification/](verification/README.md);
  `scripts/verification_status.py --list FAIL` lists them; the evidence is in the track files). No board or firmware change in any
  of them. Decisions D17 and D18 under [Next](#next).
  - **Documents** (D17, done 2026-12-24 but for these):
    - [ ] **FW-23:** firmware/README.md points to the empty Releases page (until D11).
    - [ ] **When the 1996-97 rev 0.22 goes on sale:** its product page may no longer say "this board has started and run a
      1996-97 car" (`RUN` in `website/products/make_products.py`); that is the November 2026 board.
    - [ ] **SRC-07, DOC-09:** the costed BOMs (the item below).
  - **Tools and CI** (D18):
    - [ ] **TOOL-08:** the fault simulator assumes the 1999-2005 alternator wire is a 5 mA input; measure it on a car.
    - [ ] **Emulation bench:** add the SYSCFG registers, without which it cannot run a Burn (every run of 2026-12-24
      passes, FW-02).
    - [ ] **OUT-34:** eight high-current nets on the daughterboard run in pours only, which the track-current check
      cannot rate; the motherboards' tracks are not covered at all.
    - [ ] **INV-03:** the extra CHECK `circuit_sim_full.py` gives since the last record (12, was 11): look at which
      row it is.
- [x] 2026-12-31: **Shop pictures and text** (`website/`) show the combined boards (`scripts/render_site.py`).
- [ ] **Website, when the combined boards change or are built:** run `scripts/render_site.py` again, and correct the installation guides and the *Tested* lines
  (`website/products/make_products.py`), which say that nothing has been built.
- [ ] **cEFI** ([v3ai/cefi](https://github.com/v3ai/cefi)): switch from rusEFI when it is mature enough. Compared on
  2026-12-08 ([research/cefi_vs_rusefi.md](research/cefi_vs_rusefi.md)): pin map right (53 of 53 on rev 0.14), same
  year presets, builds, tests pass, but never run on hardware. Next: bench it (cEFI milestone M0), then the 1996-97
  car; fix the five issues the note lists (gcc 13 test build, no CI, no tune layout version, wideband image not built
  in, heater rule).
- [ ] **`daughter_make.sh` end to end** after the pin-header change (about an hour of routing; needs the KiCad
  footprint library).
- [ ] **Renode bench in CI:** `sim.yaml` runs only by hand (`workflow_dispatch`); decide whether it should run on
  pushes.
- [ ] **Costed BOMs** (SRC-07; `bom/`, `*_costed_bom.csv`) are still for daughterboard rev 0.14: they come from a price snapshot
  outside the repository. Regenerate them for rev 0.16 / 0.27 / 0.22 / 0.24 / 0.23, and after each release
  ([README](README.md#making-a-release)).

## Competitors
- [ ] **From the stock ECUs and the other plug-ins** ([comparison, 2027-01-01](research/how_stock_and_other_ecus_drive_outputs.md)), to decide for the next revision: case to ground
  through capacitors instead of straight (first measure whether a stock case touches the body when bolted in); about 1 k pull-ups on the switch inputs (stock about 20 mA, ours about 3 mA);
  injector dead time in the base tunes matched to our 36 V clamp; reading back the idle and purge outputs to find a broken wire.
- [ ] **How competitors orient the MAP sensor** (ours: barb straight at the bottom edge).
- [ ] **Compare the ones not yet written up** (Beer Money, Haltech, Adaptronic, MS Labs) the way
  [research/other_miata_pnp_boards.md](research/other_miata_pnp_boards.md) does the others.

| ECU | Product | Written up |
|---|---|---|
| Link | [MX5Link (MX5NAX)](https://linkecu.com/collections/mazda-ecus/products/mx5link-mx5nax) | [research](research/other_miata_pnp_boards.md) (Link G4X plug-ins, MX5X) |
| Beer Money Motorsports | [Miata 96-97 standalone](https://www.beermoneymotorsports.com/products/miata-96-97-standalone-ecu) | no |
| DIY-EFI | [CORE4 MK1 MX5 3-plug PnP](https://diy-efi.co.uk/product/core4_mk1_mx5_3plug_pnp) | price only ([website/README.md](website/README.md)) |
| Speedy EFI (Speeduino) | [94-95 NA8 plug-and-play kit](https://speedyefi.com/product/94-95-na8-miata-plug-and-play-ecu-kit/) | [research](research/other_miata_pnp_boards.md) (Speeduino NA6 PNP) |
| MegaSquirt (MSPNP2) | [Gen2 PnP, 1994-95 manual](https://www.maperformance.com/products/megasquirt-gen2-pnp-ecu-1994-1995-mazda-mx-5-miata-manual-mspnp2-mm9495) | [research](research/other_miata_pnp_boards.md) (DIYAutoTune / AMP EFI) |
| AMP Engine Management | [AMP PNP ECU with wideband](https://trackdogracing.com/AMP-PNP-ECU-WB.aspx) | [research](research/other_miata_pnp_boards.md) (AMP EFI) |
| Haltech | [Elite 750 NA plug-and-play adaptor harness](https://www.miataspeed.com/products/elite-750-mazda-miata-mx-5-na-plugnplay-adaptor-harness-kit) | no |
| Motorsport Electronics | [ME221 plug-in](https://fab9tuning.com/mazda-mx-5-me221-plug-in-ecus/) | [research](research/other_miata_pnp_boards.md) (ME221 / ME442) |
| Adaptronic | [M1200 PnP Miata](https://fab9tuning.com/m1200-adaptronic-ecu-pnp-miata-system/) | no |
| MS Labs | [MS3 Mini plug-and-play](https://bofiracing.com/engine-performance/engine-electrical-ignition/ecus-engine-management/ms-labs-ms3-mini-plug-and-play-ecu/) | no |
| rusEFI Hellen (open source) | Hellen NA6 / Hellen64 / Hellen72 | [research](research/other_miata_pnp_boards.md) |

## Done
- [x] 2026-12-30: **electrical simulator of the 1996-97 car in the viewer**: every circuit of Mazda's 1996 wiring diagrams, solved live, with the stock ECU
  or ours (`viewer/electrical.html`). Motor and small-load currents are estimates; a clamp meter on a real car would replace them.
  Every circuit was checked a second time against Mazda's diagrams, and both ECUs' behaviour against Mazda's tables and our firmware; the errors found are fixed.
  The drawings zoom. Data sheets open in a window over the board (`viewer/datasheets.py` lists the PDFs).
- [x] 2026-12-24: **the documents agree with the boards** (D16, D17): the MAP barb points at the bottom edge in every guide, the board READMEs carry their own
  revision and the year links, the safety and temperature tables are for the current boards, and the 1996-2000 header's LCSC number is in the order lists
  ([checklist](verification/README.md)).
- [x] 2026-12-24: **check tools repaired** (D18): the fault simulator counts only new faults as failures (none), the release script stops on a failed
  check, KiCad 9's adapter is in the repository, and a Boards workflow runs every check on a board change ([checklist](verification/README.md)).
- [x] 2026-12-24: **firmware ready to publish** (D5, D6, D11): repeatable wideband image, ignition pins held low, the year kept after a cut-off Burn,
  [release notes](firmware/RELEASE_NOTES.md); every year, and ECU + wideband together, pass in emulation on the current firmware.
- [x] 2026-12-23: **the add-on header J5 is on the bottom edge** (JST PUD S20B-PUDSS-1 between the wideband plug and USB-C; motherboards rev 0.27 / 0.22 /
  0.24 / 0.23, [CHANGES.md](CHANGES.md)), chosen from two mockups, routed on all four boards; the printed cases have the opening.
- [x] 2026-12-22: **D1, D2 and the 1989-95 header holes** (daughterboard rev 0.16, 1989-95 motherboard rev 0.26, [CHANGES.md](CHANGES.md)): crank and cam
  pull-ups on the board's own 5 V, J102 under solder mask, 1.3 mm header holes. To test on hardware: short J5-14 to ground with a trigger simulator
  running (PWR-01) and try a TE 174917-6 in a bare board (MB-03).
- [x] 2026-12-22: **the stock cases' outline and holes are on the boards** (motherboards rev 0.25 / 0.21 / 0.22, [CHANGES.md](CHANGES.md)): new outline,
  five holes and header place on 1996-2005, 5.5 mm holes on 1989-95. Checked against photographs, not a case.
- [x] 2026-12-22: **review fixes merged:** branch `worktree-review-fixes` is contained in `main`
  ([review/2026-12/README.md](review/2026-12/README.md)).
- [x] 2026-12-21: **first verification run** ([record](VERIFICATION.md#verification-run-of-2026-12-21)): every point worked by five
  tracks with the makers' datasheets, every problem checked twice more. 351 points: 50 wrong, 29 right, 144 for the bench, 66 for a
  car, 62 open. One finding did not hold (the harness headers can be bought: TE lists them as active, distributors hold stock).
- [x] 2026-12-21: **firmware unit tests with the 2001-02 change**: ran in CI on 2026-12-12 (run 49003016947, commit 718b06d), 19
  passed, `Nb2VariantSurvivesResetFromStoredType` among them; the firmware has not changed since (INV-06).
- [x] 2026-12-21: **verification checklist** in [verification/](verification/README.md): three independent reviews and a pass over the
  earlier records merged into 333 points in five tracks, each with a state; how a verification run works; `scripts/verify_tools.sh`
  (every check tool, changing nothing) and `scripts/verification_status.py` (format and counts). Record in
  [VERIFICATION.md](VERIFICATION.md#review-of-everything-that-could-be-wrong-and-the-checklist-2026-12-21).
- [x] 2026-12-21: **the wideband plug J2 takes AEM's sensor harness 30-3427 again** (JST PUD header, AEM's pin order, its wire
  colours printed beside it) on every current motherboard, now rev 0.24 / 0.20 / 0.21; every motherboard track routed anew
  ([CHANGES.md](CHANGES.md)). This replaces the two Innovate-cable faults listed here before (pins 5 to 8, no trim-resistor wire).
- [x] 2026-12-15: **heater fuse F1 is 5 A hold** (LUTE 2920L500/30GR, C19078763) on every current motherboard, now rev 0.23 /
  0.19 / 0.20 ([CHANGES.md](CHANGES.md)). The November 2026 boards keep their 3 A part.
- [x] 2026-12-14: **[About](https://singularityboards.com/about.html) and [board design](https://singularityboards.com/design.html) pages**
  ($5,000 a board; it was $1,000 until later that day), in the menu, with a homepage panel and a link in the black bar on every page.
- [x] 2026-12-13: **new design for the [3D viewer](https://singularityboards.com/viewer/)**: the website's look and menu, numbered parts, search,
  details beside the board, phones, links to a part (`?board=1996-97&part=J1`).
- [x] 2026-12-13: **connectors and microSD holder modelled like the real parts** in the 3D viewer and the README and labelled
  pictures ([viewer/connectors.py](viewer/connectors.py)); the website keeps its earlier renders.
- [x] 2026-12-13: product pages have the first-run video, the installation guide; *Install* in the menu; a photo
  of the built board below the video on the homepage.
- [x] 2026-12-12: **installation guides in pictures** on the website, one per board on sale (`/install/`).
- [x] 2026-12-12: **the shop sells:** Buy now opens PayPal Payment Links; terms page ([website/shop/README.md](website/shop/README.md)).
- [x] 2026-12-12: **resistors and diodes away from the daughterboard's lands, J5 turned** (latch toward the daughterboard, new pin
  numbers), and the ground spokes of U4 and R36: motherboards rev 0.22 / 0.18 / 0.19 ([CHANGES.md](CHANGES.md),
  [mockup](mockups/2026-12_land-clearance/README.md)).
- [x] 2026-12-12: **20 AWG wire and Micro-Fit 3.0 for J5 and J2** (both have other connectors now)**:** they fit our loads, with thin-wall wire
  ([research](research/wire_and_connector_20awg_microfit.md)). Closes the 20-pin connector and O2 connector items.
- [x] 2026-12-12: **connector mockup and daughterboard key on all four motherboards, each rerouted from nothing:** motherboards rev
  0.21 / 0.17 / 0.18 and daughterboard rev 0.15 ([CHANGES.md](CHANGES.md)).
- [x] 2026-12-12: **1999-2000 J5.16 ground pad:** KiCad 9 finds nothing unconnected on any released board, so it was KiCad 7's
  fill; the pad is gone in rev 0.18 anyway. Motherboard schematic dates are right too.
- [x] 2026-12-08: the six review findings (docs on the first running board, 2001-02 engine type, netlist checks gate
  releases, schematic revision, from-scratch build and placement, stale bits): branch `worktree-review-fixes`,
  [review/2026-12/README.md](review/2026-12/README.md).
