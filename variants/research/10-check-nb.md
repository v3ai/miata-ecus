# Report 10: independent check of the NB part (1998-2005)

**In short**
- Nothing I opened shows a non-turbo NB, in any market, where our board puts 12 V on a ground or grounds a 12 V wire. The turbo cars are the exception (4D).
- Two joints on the boards fix most foreign cars and are safe on every car I could check: **3N+3P** (1999-2000 board) and **2M+2O** (2001-05 board).
- **Ask customers for a voltage, not a year.** Unplug the ECU, key on, measure 4AF. 12 V = "2001-02" button. 0 V = "2003-05" button (claim 3).
- **New:** US-type cars **without** an immobiliser exist from 1 December 2001, not from 2003. Report 2 says 2001-02 cars always have one.
- **New:** do not fit the optional alternator pull-up (R243, D206) while alternator control is off. It may cause full charging (claim 8).
- Least certain: Japanese 72-pin cars (pump, 3H, 4S), any 1.6 with 72 pins, and how a gearbox computer behaves without its data wires.

## How I checked
Tags as in the brief. I opened every page below myself unless it says "report N".
**Not opened:** charm.li, miata.net, FOJI, mx5oc, mx5bitz, speeduino.com, do-da.co.jp, including the copies the other reports had saved. Facts that rest only on those are marked ⚑.

| Short name | What it is |
|---|---|
| WD2000 | Mazda's own 2000 wiring diagram, Form 5455-1U-99G, mellens.net `2000_wiring.pdf`. [FACTORY]. **No report cites it** |
| WM99 | Mazda 1999-2001 workshop manual, mellens.net, 736 scanned pages. [FACTORY]. **No report cites it** |
| W99, W01, W03, W05 | Mitchell wiring diagrams 1999, 2001, 2003, 2005, mellens.net. [FACTORY, redrawn] |
| ECS05, INT05 | Mazda 2005 manual, engine control and intake, mellens.net. [FACTORY] |
| IMM01 | Mazda 2001 manual, immobiliser section, quadesl.com PDF. [FACTORY] |
| WD4024 | Japanese wiring book, 1.8 page 20, auction photo l1232213546 no. 4. [FACTORY] |
| EPC | Mazda parts catalogue on catcar.info, as saved for report 7: AUNA08/09/10 = US type from 07/2000, 07/2002, 07/2003; AENA06/07/08 = "General" market, same dates. [FACTORY data, third-party site] |
| Link, ME221, MSPNP, Adaptronic, Alex, Haltech, Bartune | Makers' manuals and pin tables, as cited in reports 6, 7 and 8. [MAKER] |
| Board | `one9900.kicad_pcb`, `one0105.kicad_pcb`, header J201, read from the files |

My renders are in `src/10/`. No board was powered and no car was seen.

---
## 1. Verdict per claim

### 1. 1999-2000 pump on 3P in Europe and Australia, 3N empty
**CONFIRMED for Europe with immobiliser. PLAUSIBLE for Australia. Stands without the ⚑ sites.**
- Europe: Link NB1 manual p15-16 (3P "Euro", 3N "JDM/USA"), MSPNP ("Europe w/ immob" jumper), ME221 99-00 guide (3N/3P jumper). Three separate makers.
- Australia: Bartune's list only (3N blank, 3P pump). Link names only Euro.
- "3N has no wire" in Europe is ⚑ (FOJI). It doesn't matter for the joint.

**Is joining 3N+3P safe? CONFIRMED for the US, Canada and the Japanese 1.8. PLAUSIBLE for the 1.6.**
- US and Canada: 3P is marked "no wire" in WD2000 (B-1, PDF p21-25) and is absent in W99.
- Japan 1.8: 3P is marked "no wire", 3N is light green, in WD4024.
- Alex Engineering already ships a board that drives 3P and 3N together (NB manual, pin table).
- The 1.6's own ECU page has not been seen in any market.

### 2. 2001-05 pump on 2M with immobiliser, 2O without
**CONFIRMED. Stands without the ⚑ sites.**
- W03 p9 and W05 p20 + 22 draw the split. Adaptronic says the same in words. Link and ME221 drive both from one output.
- Japan: **2O**. Three sources: an owner and a reader quoting Mazda's 300000-series diagram (minkara 248373, blog 43068964), and Bartune's table, which lists a second "Fuel pump relay (JDM only)". Bartune uses own numbers; I match it to 2O by its place in the table [INFERRED].

**"Mazda's US drawing shows a wire in both": CANNOT TELL from the drawing (⚑), but PLAUSIBLE from another source.**
- EPC lists **one** emission harness (ND30-67-020A) for US non-turbo cars from 07/2002, with and without immobiliser. Only the front harness differs. In WD4024 the 2x plug belongs to that harness type, so both wires are probably there [INFERRED].
- The General-market cars have different emission harnesses with and without, so they may have only one wire.
- So the line in `quickstart/2001-05.md`, "look which of the two has a wire", can mislead. Use the continuity test.

**Is joining 2O+2M safe?**
| Cars | Verdict | Why |
|---|---|---|
| US 2003-05 | CONFIRMED | both lead to the same relay wire (W03, W05) |
| US 2001-02 with immobiliser | CONFIRMED | 2O empty (W01 p5, p9) |
| Mazdaspeed | no conflict | 2O is blank in ECS05's turbo table |
| Europe, Australia | PLAUSIBLE | Link, ME221 and Adaptronic do it; no car seen |
| Japan, frames 300001 on | PLAUSIBLE | pump on 2O; nothing found that puts anything else on 2M |
| Japan 1.8, frames 200001-299999, and all 72-pin 1.6 | PLAUSIBLE, weaker | no page seen |

So **yes, join them**. I found no source that puts anything but the pump on either cavity. I can't say it is proven for all Japanese 72-pin cars.

**F/P continuity test:** CONFIRMED on US 1999, 2001, 2003 and 2005 diagrams. CANNOT TELL elsewhere. If it fails there, measure from the pump relay's coil wire instead.

### 3. European VVT cars have 3H and 4S empty every year
**PLAUSIBLE, fairly strong for the UK and Europe. CANNOT TELL for Japan. REFUTED as a year rule for Australia.**
- The only direct reading is ⚑ (FOJI). Without it:
  - ME221 hardware manual (Aug 2018), Appendix C: some US 01-05 cars stay on with the key out; "This is not the case with UK/Euro Cars." That ECU is fed from 4AF only, so those cars must have a key-switched main relay.
  - Link NB2 p15-16 marks 3H and 4S "MS Only".
  - Alex (European cars) feeds from 4AF, uses 3H only "if necessary", and never uses 4S.
- Australia: Bartune marks both "OBDII only", so later cars may have them.
- Japan: GH- cars (06/2002 on) have an OBD-II socket (report 4), so they may have them too. Nobody has looked.

**What they do on US 2003-05 cars** [FACTORY]
- 3H: the ECU grounds the main relay's coil. The coil's other end is always live (W03 p9; ECS05 p35).
- 4S: 12 V from the ENGINE fuse with the key on (W05; ECS05 p38).

**What the wrong button does** [from the board file and `firmware/README.md`]
| Car | Button | Result |
|---|---|---|
| 3H and 4S wired | 2001-02 | ECU wakes through 4S, but never pulls the relay. 4AF stays dead. No start |
| 3H and 4S empty | 2003-05 | 4S reads "key off". No fuel, no spark |

Neither does damage.

**Best way to choose: a voltage.** ECU unplugged, key on, meter from 4AF to ground:
- **12 V:** the key runs the relay. Use "2001-02".
- **0 V:** the ECU must run the relay. Use "2003-05". Confirm with 12 V on 4S.

This follows from W01 and W03 [INFERRED, not tried on a car]. It needs no year, market or wire colour.

**Better still, drop the choice.** One NB2 setting could pull 3H whenever the key is on, and use 4S as the key signal only after it has once been seen high. Where 3H and 4S are empty this changes nothing. It needs a firmware change and a test.

### 4. Mazdaspeed, SE, MX-5 Turbo
**CONFIRMED: must not be used.**
- 4D feeds the wastegate valve; its other end is body ground (ECS05 turbo table; INT05 Fig. 17-18). Adaptronic and Link agree.
- Board: 4D = battery voltage through F203 (2 A). Firmware cannot switch it off. **The valve is open whenever the board has power.**
- Effect: INT05 says air passes only when the valve has 12 V. Mazda's hose drawing (INT05 p4, Fig. 4) shows the valve on a branch of the actuator hose. So an open valve most likely bleeds the actuator and **raises** boost above the 65-70 kPa spring [INFERRED; the drawing is not clear enough to prove where the second hose ends].

| Also wrong | Effect |
|---|---|
| 4E | tied to 4D in the car, so it gets 12 V. Board leaves it open: no harm |
| 4R | second air temperature sensor. Our VVT driver can pull it low: no damage, no reading |
| 2C | pulls two fan relays instead of one. Within the driver's rating |
| Tune | non-turbo VVT base tune on a turbo engine with no VVT. This is the real engine risk |
| Button | US cars need "2003-05" |

The firmware's 170 kPa overboost cut would still act, but is no substitute for boost control.
Australian SP (2001-02): turbo **with** VVT. Plug as the normal car, so nothing warns the owner. Must not run on our tune.

### 5. The 1.6 NB
| Point | Verdict | Evidence |
|---|---|---|
| Same plug type as the 1.8 of that market and date, outside Japan | CONFIRMED | Alex sells a 72-pin adapter for "1.6 and 1.8 VVT" 2001-05 and a 64-pin one for both 1999-2000 engines |
| Same engine harness, 1.6 and 1.8 manual | CONFIRMED for the General market | EPC: NC82-67-070A for both. Emission harness differs: NC85-67-020A for the 1.6 |
| 4D and 4R empty | PLAUSIBLE | Alex marks 4R "1.8vvt only". 4D empty is ⚑ |
| No VICS on 3Q | PLAUSIBLE | ⚑, plus report 4's manifold photo |
| No VTCS | CONFIRMED for the General market | EPC: no flap parts on the 1.6 |
| Same crank and cam sensor, knock sensor, idle valve, alternator, fuel regulator | CONFIRMED, General market from 08/2000 | EPC: the same part numbers for both engines |
| Coil | different part, B6MC-18-10XB/C, igniter inside | EPC calls it "COIL & IGNITER", so our logic-level drive is the right kind |
| Injector | different part, B5C9-13-250. **Flow unknown** | EPC; a web search found no figure |

So the 1.6 needs its own fuel table, injector flow and displacement (1597 cc). Nothing electrical stands in the way.

### 6. Immobiliser
- Wire on 3S (72-pin): CONFIRMED (W01, ECS05, Link, Adaptronic, Alex). On 1J (64-pin): ⚑ only; WD2000 and WD4024 show 1J empty. Both are open on our boards.
- **What it cuts:** the stock ECU does the cutting. "The engine starts once and soon stalls" and won't start after the third try (IMM01, 09-02-2).
- **Our ECU runs regardless: CONFIRMED** in principle (ME221, Alex, Haltech all say so). The security lamp flashes.
- **Cranking:** the US starter circuit has no immobiliser relay (W03 p29). On European 72-pin cars the unit also holds a starter relay: Alex tells fitters to ground the unit's K terminal to get past it. So a European car with a dead unit or wrong key will not crank, whatever ECU is fitted. ME221 says cranking is stopped on 1999-2000 cars too; mx5oc ⚑ says not. Unsettled.

### 7. California, federal, Canada
**CONFIRMED: no difference at the plug, 1999-2000.** WD2000 and W99 both show the rear sensor on 3J and its heater on 3V for both versions.
**PLAUSIBLE for 2001-05.** No California mark on W01, W03 or W05. EPC gives California its own ECU numbers from 07/2004 (BP7V, BP7W) but lists no separate harness that I found.
Canada: daytime lights have their own control unit (WD2000, E-2). No ECU wire.

### 8. Alternator, 5 V or 12 V
**CANNOT TELL which car needs 12 V. Probably none of the 2001-05 cars.**
- Haltech (HT-150621): default 5 V; try 12 V "if the alternator control is not functioning correctly". No car is named.
- EPC lists **one** alternator, BP6D-18-300A, for US, US turbo, General 1.8 and General 1.6, 2000 to 2005.
- **Our board:** 1O / 3M is a switch to ground. With R243 and D206 fitted it is also pulled to about 4.3 V. Those two are optional and not in the parts order. So as ordered, the wire is either grounded or floating; it never gives 12 V.
- **Right wire: CONFIRMED.** WM99 (01-40-4): 1O = field duty, 1T = output voltage. ECS05 agrees for 3M / 4T. But WD2000's charging page (PDF p19) draws the two the other way round. That page is most likely wrong: two Mazda tables and four ECU makers go against it.
- **Warning:** Mazda says 1O is 0 % with the key on and rises with load, and terminal D reads near 0 V, then rises. So **high probably means more charge**. With control off and the pull-up fitted, the wire sits high all the time: possible overcharging [INFERRED]. Fit the pull-up only together with switching control on, and watch the voltmeter.

### 9. Automatics
**CONFIRMED: no damage at the plug.**

| Shared with the gearbox computer | Board | Problem? |
|---|---|---|
| 2I / 4L, 5 V | we supply it | no; it only reads it (WM99 05-13-18) |
| 2K / 3O, tach | we switch it | needs a proper signal. Stock reads 4-6.4 V. If the tach needs the R237 pull-up, so does the gearbox computer |
| 3E / 4V, throttle | we read it | no |
| 1K, 1N / 4AC, 4Z, data | open | data lost |

- **Report 2 is wrong that the clutch input floats.** R222 (5.1 k) pulls 3I / 4I up. It reads "not pressed".
- **Shifting: PLAUSIBLE that it still works.** The gearbox computer has its own wires for range, throttle, turbine speed, output speed and engine speed (WM99 05-13-18/19). The fail-safe table (05-01-25) lists only solenoid and output-speed faults, not lost data. What the data wires add, such as easing torque during shifts, is unknown. Keep "untested".

### 10. 2005 black main 12 V, and clutch polarity
- **4AF black: CONFIRMED that it happens, CANNOT TELL which cars.** W05 prints "WHT/RED (OR BLK)". That the non-turbo cars are the black ones is ⚑. Never identify 4AF by colour.
- **Clutch: CONFIRMED, pressed = low.** WM99 (cruise table 01-20-2: pedal down 0 V, else B+), WD2000, ECS05's switch test p97 and turbo table. The 2005 non-turbo table says the opposite and is a misprint.

---
## 2. The extra claims

**(a) Japanese 1.6 of 2000-07 to 2002-06 keeps the 64-pin plug: CONFIRMED on photos.** I looked at the B6MS-18-881B board (green header, old type) and at B6MW-18-881C and D (white 72-pin). It needs the 1999-2000 board.
**European 1.6 of the same dates differ: CONFIRMED that the facelift 1.6 has 72 pins** (Alex, above). The exact change month is not proven. The General catalogue starts B6MU with the facelift in 08/2000; report 6 says 12/2000 for Germany. One thread has B6MM, the old number, in a "2002" car (report 8). **So: count the pins on every 1.6.**

**(b) Clutch on 1V, 3I empty (Japan, Europe, Australia manuals): CONFIRMED for Japan** (WD4024: 1V brown/white with both switches, 3I empty).
- Our board: 1V open. 3I is pulled up by R222, so it reads **"not pressed", steadily**. It does not float.
- Does it matter? Not for starting, idling or driving. Clutch-based launch or flat-shift features won't trigger.
- Fix for those who want them: link 1V to 3I at the plug, as ME221 advises. Then neutral also counts as "pressed". **Don't put that link on the board:** on US cars 1V is neutral only.

**(c) 4D and 4R on 72-pin cars without VVT**
- Board file: **4D = battery voltage from 4AF through F203** (2 A resettable fuse), always on. It also goes to diode D202. **4R = driver Q6, a switch to ground**, with D202 from 4R up to 4D. Nothing else.
- Both empty: 12 V sits on a pin with no wire. Harmless. Turn VVT off.
- 4D wired to a ground: F203 trips. Wired to a sensor or ECU-type input: that part gets 12 V and may die. Wired to a valve grounded at the other end: valve always on, as on the turbo.
- **No non-turbo car with anything else on 4D was found.** For the European 1.6, 4R is clean-sourced and 4D is ⚑. For the Japanese 1.6 (B6MW) nothing is known.
- Test before plugging in: ECU out, look at 4D. Empty is fine. Better on the board: a solder link in the 4D feed, open for the 1.6 and the turbo.

**EGR on 2M-2P, US 1999-2000: CONFIRMED** (WM99 01-16-10 and 01-40-7). **Our 1999-2000 board leaves all four open.** It neither drives nor grounds them. The valve stays closed.

---
## 3. Conflict matrix
What our board does on each cavity, and every NB variant where the car has something else there. "Same" = same job in every source opened.
Columns: **Board** / **Car differs** / **Result**.

### 1999-2000 board (64-pin, J201)
| Cavity | Board | Car differs | Result |
|---|---|---|---|
| 1B | 12 V in | same everywhere | OK |
| 1E | switch to ground, engine lamp | Europe: diagnosis box ⚑. Australia: blank. Japan: white wire | lamp does not light; no harm |
| 1I, 1R, 1S | switch to ground, fans and A/C relay | same | OK |
| 1O | switch to ground, alternator | same | OK, see claim 8 |
| 1P | input, A/C | same | OK |
| 1U | switch to ground, front O2 heater | Japan 1.8: empty | nothing happens |
| 2B, 2C, 2E, 2F, 2H, 2J, 2L | sensor inputs | same | OK |
| 2D | input, speed | same | OK |
| 2I | 5 V out | automatics: also feeds the gearbox computer | OK |
| 2K | switch to ground, tach | automatics: also gearbox computer | OK |
| 3A, 3B, 3C, 3F | ground | same | OK |
| 3E | input, throttle | automatics: shared | OK |
| 3G, 3H | coil drive | 1.6: other coil, igniter inside | OK |
| 3I | input with pull-up, clutch | Japan, Europe, Australia manuals and all automatics: empty | reads "not pressed" |
| 3J | input, rear O2 | Japan, Europe, Australia: empty | no reading |
| 3M, 3O | idle valve: switch, and steady 12 V | same | OK |
| **3N** | switch to ground, pump | **Europe with immobiliser, Australia: pump is on 3P** | **no start, no damage. Join 3N+3P** |
| 3Q | switch to ground, VICS, not driven | 1.6: empty | OK |
| 3W-3Z | injectors | same | OK |

Open on the board but live or driven in some car, so **never use as spare outputs**: 1A and 1H (constant 12 V), 1F (brake, 12 V), 1J (immobiliser ⚑), 1K and 1N (gearbox data), 1M (black wire, Japan manuals), 1Q, 1T, 2A, 2M-2P (EGR coils), 3K, 3L, 3P, 3S, 3T, 3U, 3V.

### 2001-05 board (72-pin, J201)
| Cavity | Board | Car differs | Result |
|---|---|---|---|
| 2A, 2D, 2G, 2J | injectors | same | OK |
| 2B, 2C, 2K | switch to ground, fans and A/C | turbo: 2C runs two relays | OK |
| **2M** | switch to ground, pump | **no immobiliser, and Japan: pump is on 2O** | **no start, no damage. Join 2O+2M** |
| 2P, 2Q | idle valve: steady 12 V, and switch | same | OK |
| 2R | switch to ground, engine lamp | Australia before OBD-II: empty | no lamp |
| 3A, 3B, 4A, 4O | ground | same | OK |
| 3F, 3I | coil drive | same; 1.6 other coil | OK |
| **3H** | switch to ground, main relay | US 2001-02, Europe ⚑, early Australia: empty. Japan: unknown | harmless; pick the right button |
| 3M | switch to ground, alternator | same | OK, see claim 8 |
| 3O | switch to ground, tach | automatics: shared | OK |
| 3T, 3V, 3Y | inputs: speed, cam, crank | same | OK |
| 4AA | input, rear O2 | some Australian: empty | no reading |
| 4AF | 12 V in | black wire on some 2005 cars | OK at the plug; a trap by colour |
| **4D** | **steady 12 V** | **turbo: wastegate valve. 1.6: empty. Japanese 1.6: unknown** | **turbo: valve held open. 1.6: harmless if empty** |
| 4F | input, A/C | same | OK |
| 4I | input with pull-up, clutch | automatics: empty. Australia: "OBD" cars only | reads "not pressed" |
| 4L | 5 V out | automatics: shared | OK |
| 4M, 4N, 4P, 4V, 4W, 4X | sensor inputs | 4V shared on automatics | OK |
| **4R** | switch to ground, VVT | **turbo: air temperature sensor.** 1.6: empty | turbo: reading lost, no damage |
| **4S** | input, and powers the ECU | as 3H | pick the right button |

Open but live or driven in some car: 2E, 2F, 2H, 2I (EGR), 2N (VTCS), **2O (pump)**, 3C, 3D, 3E, 3J, 3K, 3P, 3Q, 3S (immobiliser), 3U, 4AB, 4AC and 4Z (gearbox data), **4AG (constant 12 V)**, 4AE, 4AH, 4B (brake, 12 V), 4C, 4E (wastegate monitor on turbo), 4H, 4J, 4K, 4T.

**Wrong board in the right-looking car:** the Japanese 1.6 to mid 2002 has the 64-pin plug, so the 2001-05 board will not fit. That is safe, but it is a wrong sale.

---
## 4. Corrections to the reports

**Report 2 (US, Canada)**
1. "Immobiliser always on 2001-02" is wrong. EPC AUNA08 lists **BP7C (manual) and BP7B (automatic) "W/O IMMOBILIZER" from 1 December 2001**, from frame NB35**223944, with their own front and emission harness. So 2002 model-year cars can lack it. Their pump is probably on 2O [INFERRED].
2. Unknown no. 1, who lacks it: in AUNA08 and AUNA09, no harness marked for daytime lights is also marked "W/O IMMOBILIZER". **So they look like US cars, not Canadian ones** [INFERRED]. This reverses report 2's guess.
3. ECU numbers for 2003: **BP7F = manual with, BP7G = automatic with, BP7J = manual without.** Report 2 gives BP7G as the manual.
4. BP6F = 2001-02 manual, BP6H = automatic. 2004-05: BP7V manual and BP7W automatic (California from 07/2004), BP8R manual and BP8S automatic (federal and Canada from 07/2004), BP7X manual without immobiliser.
5. Unknown no. 3: **BP8J = California, BP8P = federal and Canada** Mazdaspeed.
6. "Input floats on an automatic": wrong, it is pulled up (claim 9).
7. Automatic wiring is marked FACTORY* only; W99 p31, W03 p31 and WM99 05-13 are clean sources.
8. 1999-2000: BP4X (automatic) against BP5S in report 8. Probably 1999 and 2000 numbers. Not proven.

**Report 4 (Japan)**
1. Danger 1 says the board "feeds 4D and switches 4R, so engine and **board** at risk". The board is not at risk; the engine is.
2. The return-line note (GF- cars) is one forum post. The General cars of the same dates use the US pressure regulator, BP4W-13-280B (EPC). Measure the pressure.
3. Row G, NB3/NB4 and coupe: ECU numbers in (f) are inferred from the series, as the report says. Don't quote them as read.

**Report 6 (Europe)**
1. VTCS, "sources disagree": EPC settles it for the General market. The flap parts are for the **automatic only**. Europe's own catalogue was not read.
2. Chassis "NB6C / NB8C" in list (f) are Japanese codes. The General catalogue uses **NB18** frames for both engines. Ask European customers for the engine size, not NB6C.
3. UK 2000 Icon with 6 speeds clashes with its own source, which says only the 10th Anniversary had one before the facelift. Mark the gearbox unknown.
4. Trilogy, 333 cars, appears for the UK, Germany and Italy. Count it once until someone proves three batches.
5. Editions listed in several years (Etna 2003-05, UK Sport 1998-99) are one batch each. Don't add the numbers up. Etna is 200 or 250.
6. Facelift "12/2000" is the German date. General cars start 08/2000, Japan 07/2000, Australia late 2000.
7. "No clutch switch" (claim b) also applies to our instructions, which assume 3I.

**Report 7 (rest of the world)**
1. "US-type" rows are right, and they answer report 2's open questions. Link the two.
2. Row 2001 "no immobiliser BP7C, BP7B" starts 12/2001, so it is the 2002 model year.
3. "General export, no immobiliser, pump on 2O" is inferred. EPC proves the cars exist, not the cavity.
4. New Zealand non-turbo 2004: a special order from Japan. Treat as Japanese wiring, pump on 2O.
5. Haltech lists an Australian "1.8 NON-VCT 2000-2004". No other source has it, except as the turbo SE.

**Report 8 (ECU numbers and makers)**
1. Danger 6, "European and Japanese cars have no wires" on 2M-2P: **wrong for Europe and Australia.** Report 6 and Bartune both list the EGR valve there. Right for Japan (WD4024).
2. The US 1999-2000 EGR statement itself is right.

**Numbers I could not check:** US and Canadian sales totals and edition build dates (miata.net ⚑), 2004 Mazdaspeed "4,000", Canada 295 and 78. Single sources.

**Our repo**
| Where | Change |
|---|---|
| `quickstart/2001-05.md` line 50-52 | choose the button by the voltage on 4AF. The 2O note applies from December 2001, not 2003 |
| `quickstart/2001-05.md`, Mazdaspeed line | the main hazard is 4D, not 4R |
| `viewer/pins.py` 3P | pump in Europe and Australia |
| One-board parts | mark R243, D206, R237, R220 "do not fit"; note the alternator warning |

---
## 5. Final verdict per variant
"Join" = the solder joint on our board. Tune = own fuel and spark tables needed.

### 64-pin plug: 1999-2000 board
| Variant | Verdict | Confidence |
|---|---|---|
| US, Canada 1999-2000 manual, all states, 10th Anniversary, SE | works | high |
| US, Canada 1999-2000 automatic | engine works; gearbox untested | medium |
| Europe 1.8, 1998-2000 | works with 3N+3P joined | high |
| Europe 1.6, 1998-2000 | works with 3N+3P joined, and 1.6 tune | medium-high |
| Australia, New Zealand 1.8, 1998-2000 | works with 3N+3P joined | medium |
| Australia automatic, 1998-2000 | as above; gearbox untested | low-medium |
| Japan 1.8 (BP-ZE) manual, 1998-2000 | works; no clutch input; check fuel pressure | high |
| Japan 1.8 automatic, 1998-2000 | engine works; gearbox untested | medium |
| Japan 1.6, 1998 to mid 2002 | works with 1.6 tune; its ECU page not seen | medium |

### 72-pin plug: 2001-05 board
| Variant | Verdict | Confidence |
|---|---|---|
| US, Canada 2001-02 manual with immobiliser | works, "2001-02" | high |
| US 2002 (from 12/2001) without immobiliser | works with 2O+2M joined, "2001-02"; cavity inferred | medium |
| US, Canada 2003-05 manual with immobiliser | works, "2003-05" | high |
| US 2003-05 without immobiliser | works with 2O+2M joined, "2003-05" | high |
| US, Canada 2001-05 automatic | engine as the manual; gearbox untested | medium |
| Europe 1.8 VVT manual, facelift to 2005 | works, button by 4AF voltage (expect "2001-02") | medium-high |
| Europe 1.8 VVT automatic | engine probably as above; gearbox untested | low-medium |
| Europe 1.6, facelift to 2005 | works with VVT off and 1.6 tune, button by 4AF voltage; look at 4D | medium |
| Australia 1.8 VVT | works, button by 4AF voltage | medium |
| General export 1.8 VVT | works with 2O+2M joined, button by 4AF voltage | medium-low |
| General export 1.6, Singapore | as Europe 1.6 | low-medium |
| Japan 1.8 VVT, 07/2000 to 06/2002 | works with 2O+2M joined, button by 4AF voltage | medium |
| Japan 1.8 VVT, 06/2002 to 2005, and Coupe 1.8 | works with 2O+2M joined, button by 4AF voltage | medium |
| Japan 1.6, 06/2002 to 2005, NR-A, Coupe 1.6 | **unknown.** Check 4D, 4R and the pump wire on one car first | low |
| Mazdaspeed, Australia SE, NZ MX-5 Turbo | **must not be used** | high |
| Japan Roadster Turbo | **must not be used** | medium: same parts, plug not seen |
| Australia SP turbo | **must not be used** with our tune | medium |
| Swiss Kompressor | **must not be used** with our tune; wiring unknown | low |
| Taiwan, South Africa, Hong Kong | unknown | - |

## 6. What would settle the rest
1. Any European or Japanese 72-pin car, ECU out, key on: voltage on 4AF, and wires at 3H, 4S, 2M, 2O, 4D. Five minutes.
2. Mazda WD4028 and WD4031 (Japan), for the 72-pin and 1.6 pages.
3. One 1.6 injector on a flow bench.
4. One automatic, driven with our ECU.
5. A scope on 1O or 3M, to learn whether high means more charge.
