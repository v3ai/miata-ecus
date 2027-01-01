# 9: Independent check of the NA findings (1989-1998)

Checked on 2026-12-31 against reports 1, 3, 5, 7 (NA parts) and 8, the original sources, and the connector nets read from our board files.

Tags: [FACTORY] Mazda or a Mazda parts list; [MAKER] another ECU maker; [FORUM]; [SELLER]; [INFERRED] my own conclusion. "Seen" = I opened it. "Snippet only" = a search result I could not open.

Board files read (connector J201): `boards/drafts/one-board/one8993`, `one9495`, `one9697` (.kicad_pcb). On the released boards (`boards/mother/1989-95`, `1996-97`) I checked the cavities this report depends on: 2F is also ground, 1U is also the pump output, and 1V (1996-97) is also open.

Main local copies:
- European parts catalogue (catcar.info): `src/8/cc/AENA02`, `AENA03`, `AENA04_*.html`. General catalogue: `src/7/epc_AENA04.txt`.
- My own downloads: `src/9/`.

## 1. Short answers to the three extra questions

**(a) Which number means "no immobiliser" on the 90 PS 1.6? Report 8 is right; report 5 is wrong.**

| ECU label | Immobiliser | Crank signal (1.6) |
|---|---|---|
| **B6GP-18-881B**, then -881C from 1996-09-23 (chassis 310298) | **without** | 2E |
| **B6HA-18-881**, then -881A from 1996-11-01 (chassis 311134) | **with** | 2F |

- [FACTORY] catalogue AENA04, figure 6600, prints "W/O IMMOBILIZER" and "W/IMMOBILIZER" beside these numbers (seen).
- [SELLER] Autolink sells an ECU from a 1997 1.6 as a set with its Temic immobiliser. Its marks are "B6HBA B6HB EGI B6HA-18-881" (seen, `src/5/sh11.html`).
- [SELLER] A German seller of "B6HA 18 881 A" says it must be matched to the car's immobiliser and key by Mazda (seen, `src/5/sh6.html`).
- [FORUM] The owner of a 1996 1.6 with an immobiliser reads B6HA-18-881. The car cranked but did not start on a 1990-93 type unit ([thread 88380](https://www.miataturbo.net/ecus-tuning-54/removing-immobiliser-stock-ecu-88380/), posts 9-14, seen).
- "B6HB", "B6HBA" and "B6HBB" are marks on the case of the same immobiliser ECU, not a second version. Report 5 has no source for "B6HA = without".
- Customers can use the label with two cautions: a swapped ECU gives the wrong answer, and the 2E/2F wire-to-crank table comes from other sources than the catalogue (claim 1).

**(b) Four injector wires on the 1992-93 European 1.6: not supported. Short connector: supported, but no source shows what it joins.**
- Report 8's argument is that "engine harness" NA12-67-070E stayed the same from 1992 to August 1995. That is the wrong harness. Mazda's 1990 US wiring diagram (p. Z-28, seen) marks the ECU plug, crank sensor, igniter and idle valve **(F), front harness**, and the injectors (INJ). Only the main relay box on that page is (E), engine harness. I assume the European cars are built the same way; I have no European diagram.
- The front harness **did** change: NA12-67-010N (1992 catalogue) to NB35/NB36/NB72 (12/1994 catalogue). The injector branch changed too: NA01-67-080C to NA36-67-080. So the catalogue points to a wiring change between the 115 PS and the 90 PS car. [FACTORY numbers, INFERRED meaning]
- Alex Engineering and MS Labs both list the 115 PS car as two-wire batch. Treat it as two-wire. Measuring 2Y and 2Z on one car would settle it.
- The short connector is real [FACTORY]: figure 6701 lists NB45-67-SC0 "W/IMMOBILIZER" and NB46-67-SC0 "W/O IMMOBILIZER", both from 1995-09-01, one pair for the 1.6 and 1.8.
- The front harness is probably common to both kinds of car [INFERRED]. For each engine and brake type there are three front harness numbers before 1 September 1995 (no immobiliser existed) and three after. The immobiliser added no number.
- A car fits this exactly. On a 1996 1.6 **without** immobiliser, 2E and 2F both have wires, the crank sensor rings through to 2E, and the 2F wire is "a dead end, goes to a small connector near the ECU, with nothing connected" ([thread 56208](https://www.miataturbo.net/megasquirt-18/diypnp-install-inital-tuning-56208/), seen).
- **Meaning for 2F on cars without immobiliser:** 2F has a wire, but it stops at the short connector. Our ground on 2F then touches nothing, and the car should start with crank on 2E. So **a wire in 2F does not prove that the crank signal is there.** Measure it, or read the ECU label.
- Possible fix without touching our board: fit NB46-67-SC0 to an immobiliser car. On this theory it moves the crank signal to 2E on a 1.6, and the pump to 1U on a 1.8. **Untested. Do not advertise it.** The stock ECU would probably no longer run the car.

**(c) 1 September 1995 against "late 1995 two-plug cars": they agree.**
- [FACTORY] The ECU, ECU bracket, harnesses, immobiliser and short connector all change on 950901, at chassis NA18**300001 (older number series: NA18*2 207238).
- After that date the European 1.8 has the three-plug ECU, so the only two-plug car left is the 1.6. ME221's "some late 1995 two-plug cars" is therefore the 1.6 with immobiliser. It should say "September 1995 to the end", not "late 1995".
- It is a build date. A car first registered in late 1995 can be older. Use the chassis number or ECU label, not the registration year.
- One loose end: ME221 says 2E may have no wire "in some cases". The 1996 car had wires in both.

## 2. Verdict per claim

### Claim 1. European 1.6: crank on 2F, our board grounds 2F
**CONFIRMED for the 90 PS 1.6 with immobiliser. REFUTED for "all European 1.6 cars".**

For:
- [MAKER] Alex Engineering manual, pp. 3 and 19: "1.6 115HP or 90HP non-immo 2E; 1.6 / 90HP with immo 2F".
- [MAKER] ME221 1989-95 guide, C.2: swap 2E and 2F.
- [MAKER] MS Labs' printed board legend: a different crank jumper for "94-97 1.6L" only.
- [MAKER's staff] DIYAutoTune, 15 March 2011: move 2F to 2E; "only Euro market 94-97 Miatas with 1.6 and immobilizer".
- [FORUM] An owner of a 1997 1.6 traced the stock ECU, moved 2E to 2F, and it started ([thread 91334](https://www.miataturbo.net/megasquirt-18/ecu-pinout-1600-a-91334/)).

Against "all":
- MS Labs' builder once wrote that all European 1.6 cars use 2F, after a friend's "EU-spec 92". Their own later legend keeps 1990-93 cars on 2E. No short connector existed before September 1995. That one 1992 car stays unexplained (a later harness or a wrong year are possible).

Report 5 calls the non-immobiliser car in thread 56208 European. Its owner says it was sold by Mazda in the **Philippines**, as the European 90 hp type.

**What happens on our board:**
- 2F is GND on `one8993` and `one9495`. The crank signal is shorted to 0 V, and the engine cranks without starting.
- Damage is unlikely [INFERRED]. A traced stock ECU (KYOUTAN) pulls the sensor wire up to 5 V inside the ECU, so the sensor only switches to ground. Shorting that is harmless.
- **Caution:** the owner reports the 2F wire as white/red. Mazda also uses white/red for main relay 12 V (1B). Measure before grounding or joining it.

**Would freeing 2F upset other cars?**
- US 1989-93: 2F is empty. No effect.
- US 1994-95: 2F is the airflow meter's ground, but that wire also meets a grounded joint connector (X-35) in the harness (M95 pp. 8-9, seen). Leaving 2F open on the board is safe there.
- **Use a selector (crank from 2E or from 2F), as MS Labs does. Do not join 2E and 2F permanently:** nobody has shown what 2E carries on an immobiliser car.

### Claim 2. European three-plug 1.8: pump relay on 1V
**CONFIRMED for cars with immobiliser.**
- [FORUM] Owner of a 1997 1.8: 1V light green is the pump relay; 1U is light green/red and "car runs fine with it not connected" (threads 88380 and 89980, seen).
- [MAKER] ME221 1996-97 guide: "1U/1V ... (1V by FP_EURO)"; the hardware manual calls it "European Immobilised Fuel Pump".
- [MAKER] Bartune's Australian 1996-97 list: 1V pump, 1U blank. A second UK owner on mx5nutz: snippet only.
- **Against:** the Adaptronic NA8C list quoted in report 7 has 1U.
- **Without immobiliser (BPSA-18-881): 1U expected** [INFERRED from the short connector]. No car documented.
- **1U on immobiliser cars:** probably a dead end at the short connector [INFERRED]. Unknown.
- **On our board:** 1U drives the pump and 1V is open. The pump stays off: no start, no damage.
- **A link from 1U to 1V is safe on US cars** (1997: no wire at 1V, M97 p. 16, seen) **and on Japanese Series 2** (1V blank in GENGEN's table). Make it a choice of one, because 1U is unidentified on European cars.
- Report 5 says the immobiliser data wire's cavity is unknown. The same owner gives it: **1S, blue**. Our board leaves 1S open.

### Claim 3. 90 PS 1.6: four injector wires, otherwise like 1989-93
**CONFIRMED for the injectors. PLAUSIBLE for the rest.**
- Four injector wires, 2U 2V 2Y 2Z: Alex p. 19; MS Labs legend; DIYAutoTune staff. Mazda also gives this car its own injector branch number, the same before and after September 1995, so both 90 PS versions have it.
- Flap airflow meter, its pump relay, external igniter, fan switch and idle valve: the catalogue lists the same part numbers as for the 1992 1.6, not those of the 1.8. That supports the pump being switched by the airflow meter and the fan wire on 1R.
- Oxygen sensor: the catalogue gives the 1.8's sensor, not the 115 PS car's one-wire type. Report 5's "one-wire" is probably wrong.
- The 2008 pin table ([thread 19117](https://www.miataturbo.net/megasquirt-18/i-want-squirt-my-euro-mx5-90hp-questions-19117/)) has no source. It disagrees on 1L/1R (fan), 2T (pump relay) and 2F ("knock sensor ??"). Do not design from it alone.

### Claim 4. 1994-95 or 1996-97 units "will badly damage the ECU" in a 90 PS 1.6
**CANNOT TELL for the 1994-95 unit. Obvious for the 1996-97 unit.**
- 1994-95: the 2010 post names no cavity, and the same post wrongly called the moved wire the pump trigger (corrected in 2011). On our `one9495` I find no damaging path, only faults: crank on grounded 2F, and the fan driver on 1L instead of 1R. 2R, 2S and 2T depend on the unsourced 2008 table.
- 1996-97: it has a different set of plugs. Forced in, car 12 V and ground would meet the wrong pins.
- Keep the rule: **never the 1994-95 version in a 1.6.** Word it as "wrong version, will not run", not as a proven damage claim.

### Claim 5. Late 1995 three-wire coils: tachometer from the ECU on 2I (US) or 1F (Japan)
**1F in Japan: CONFIRMED by two independent sources. 2I in the US: PLAUSIBLE, makers only. Europe and Australia: 1F PLAUSIBLE.**
- 1F: GENGEN's adapter for the -881B ECU, built and run, joins 1F to the tachometer and has no 2I row; its -881 table uses 2I. Bartune (Australia): "2I or 1F". **ME221 (UK maker), C.1: "some late 1995 models ... pin 1F"**, a third source.
- 2I: DIYAutoTune/AMP manuals ("Tach Out on 4I (1995.5+ Miata only)"), Maxspark, MRE. No factory page found.
- Whether the US and Japan really differ is not settled. **On a three-wire US car check both 1F and 2I.**
- **How an owner can tell:** unplug a coil. Three wires and one empty place = the ECU must drive the tachometer. Four wires = the coils do. An ECU suffix "B" is a second hint.
- European dates [FACTORY]: ECU -A from 1994-12-05, front and injector harness 1995-02-01 (NA18*2 202204), coil 1995-04-03 (204899). They fit the US and Japanese early-1995 change.
- **On our board:** JP205 reaches 2I only; 1F is open. A 1F car gets a dead needle and nothing worse.

### Claim 6. 1993 California
| Item | Verdict | Evidence |
|---|---|---|
| Injectors 3 and 4 on 2Y, 2Z | **CONFIRMED**, no factory page | Owner (thread 32367: green/white 2Y, green 2Z); DIYAutoTune staff; Flyin' Miata Voodoo box manual: "2Y on 93 CA cars", "2Z on 93 CA cars" (seen) |
| Gearbox wire on 1I, others 2Z | **CONFIRMED** [FACTORY/Mitchell] | M93 p. 11: "2Z FEDERAL AND CANADA", "1I CALIFORNIA" (seen) |
| Defroster wire on 1T, California only | **CONFIRMED** | M93 p. 2 (seen). Open on our board |
| Anything else | None found | Purge valve is on 2X on all US cars |

With R238 and R239 in place, `one8993` fits this car.

### Claim 7. Japanese NA6CE: 2J grounded, 1T defroster, 2I pull-up
- **2J: CONFIRMED** (DODA: gearbox identification, 1.0 V or less on manuals; KYOUTAN: ground). Report 3's contrast with the US is shaky: Mazda's 1990 US voltage table also calls 2J "Ground", while its plug drawing shows no wire.
- **1T: PLAUSIBLE**, one source (KYOUTAN). DODA and Bartune do not list it.
- **2I pull-up: CONFIRMED** in one traced ECU: 2.2 kΩ to 12 V.
- None matters to the board: 2J and 1T are open, and 2I is open until JP205 is closed.

### Claim 8. Automatics: gearbox computer wires
**CONFIRMED, with one real conflict, on the 1989-93 board only.**

| Cars | Shared wires | On our board |
|---|---|---|
| 1990-93 US federal, Canada, Japan | **2Z**; also 1V, 1N, 2M, 2K | **Conflict: 2Z is driven by injector output 4 through R239, and the 1.6 firmware preset pulses it. Remove R239.** |
| 1993 California | 1I | Open. Keep R239: 2Z is injector 4 there (inferred for automatics) |
| 1990-93, all | 1N idle contact | 5 V through R228 (270 Ω) goes out on it. Leave R228 off |
| 1994-95 | 1I, 1V, 1N, 2M, 2K, 2D, 1M (M95 p. 8, seen) | No driver. 1I and 1N open. 12 V pull-ups on 1V and 1M only |
| 1996-97 | 1R, 1T, 4Y, 1L, 1M, 3F, 3I, 3L, 3O and **4F, crank** (M97 p. 60, seen) | No driver. 1R, 1T, 4Y and 3L open. Our 4F high level is about 4.56 V [calculated] against Mazda's 4.5-5.5 V: inside, but only just |

How the gearbox behaves when these wires go unanswered is **unknown** in every year. Do not sell to automatics as working.

### Claim 9. Japanese NA8C Series 2 (from August 1995)
**CONFIRMED.** I read both GENGEN adapter tables. Every wired cavity has the same job as on the US 1996-97 car; the rest are blank. Differences that touch us: 1E goes to the diagnosis plug, not a lamp; 1O is open on automatics. Both are harmless. 1U is the pump, 1V is blank.

### Claim 10. Conflict matrix
Every cavity not listed in a "differs" column carries the same signal as the US manual car, or nothing.

**1989-93 board (`one8993`)**

| Cavity | Board | US manual car | Cars that differ | Result |
|---|---|---|---|---|
| 1A, 1D, 1F, 1K, 1O, 1P, 1S, 1U | open | memory, diagnosis, brake, steering, blower, lights | none that matters | safe |
| 1B | supply in | main relay | none | OK |
| 1C | sense only | starter signal | pump feed trick of other makers | OK |
| 1E | lamp driver | lamp | Japan, Australia: no wire | OK, no lamp |
| 1G, 1H, 1J, 2W, 2X | ignition, A/C, idle, purge | same | none | OK |
| 1I | open | empty | 1993 California automatic: gearbox computer | safe |
| 1L | open | empty | 90 PS: fan relay per the 2008 table only | safe |
| 1M | input; optional 4.7k to 12 V | empty | 90 PS: speed. Japan: 180 km/h switch | OK |
| **1N** | 5 V through 270 Ω | idle contact | all with the stock switch | 19 mA at idle; off on automatics |
| 1Q, 1V | inputs, 5.1k to 12 V | A/C, clutch | automatic: 1V inhibitor/start wire | OK |
| 1R | fan driver | fan relay and thermoswitch | none proven | OK |
| 1T | open | empty | California 1993, perhaps Japan: defroster | safe |
| 2A-2D | ground | ground | none | OK |
| 2E | crank input | crank | 90 PS with immobiliser: unknown, W/L wire | see 2F |
| **2F** | **ground** | empty | **90 PS with immobiliser: crank** | **no start** |
| 2F | ground | empty | 90 PS, no immobiliser, from Sept 1995: dead-end wire | safe |
| 2G | cam input | cam | none | OK |
| 2H, 2J | open | state link | Japan: 2J ground | safe |
| 2I | JP205, open | igniter reply | none | safe; leave JP205 open |
| 2K | 5 V out | airflow meter supply | none | OK |
| 2L, 2M | joined, throttle input | 2L full-throttle switch | automatics: real sensor on 2M, 2L empty | OK |
| 2N, 2O, 2P, 2Q | analog inputs | same | none | OK |
| 2R, 2S | open | empty | solenoids per the 2008 table only | safe |
| 2T | pump driver | empty | 115 PS: pressure solenoid (2008 table only) | harmless |
| 2U, 2V | injectors | two each | California 1993, 90 PS: one each | OK |
| 2Y | injector 3 (R238) | empty | California 1993, 90 PS: injector 3 | OK |
| **2Z** | **injector 4 (R239)** | empty | California 1993, 90 PS: injector 4, OK. **Other automatics: gearbox computer** | **remove R239** |

**1994-95 board (`one9495`)**

| Cavity | Board | US manual car | Cars that differ | Result |
|---|---|---|---|---|
| 1E | lamp driver | lamp | Japan: diagnosis plug. Australia: none | OK |
| **1F** | open | empty | **late Japan, perhaps Australia and Europe: tachometer** | **dead needle** |
| 1I, 1N | open | empty, idle switch | automatic: gearbox computer | safe |
| 1K, 1O, 1R, 1T, 2H, 2J, 2L | open | link, brake, EGR, defroster | Japan, Australia: no EGR | safe |
| 1L | fan driver | fan relay | 90 PS 1.6: disputed | do not use in a 1.6 |
| 1M, 1V | inputs, pull-up | speed, clutch | automatic: shared with gearbox computer | no driver |
| 2F | ground | airflow meter ground | Japan: needed by the stock ECU too. 90 PS: crank | OK on every 1.8 |
| 2I | JP205, open | coil and tachometer wire | three-wire coils, US: ECU must drive it | close JP205 and set a tachometer output |
| 2R, 2S | pressure solenoid, condenser fan | same | Japan, Australia: 2R empty | OK |
| 2T, 2U, 2V, 2Y, 2Z | pump, injectors 1-4 | same | none on a 1.8 | OK |
| all others | as 1989-93 | same | none | OK |

**1996-97 board (`one9697`)**

| Cavity | Board | US manual car | Cars that differ | Result |
|---|---|---|---|---|
| **1U** | **pump driver** | pump relay | **Europe with immobiliser: unknown wire. Australia: blank** | **pump stays off** |
| **1V** | **open** | empty | **Europe with immobiliser, Australia: pump relay** | **needs a link** |
| 1S | open | empty | Europe: immobiliser data | safe |
| 1C, 1J, 4Z | open | 1996 or 1997 only | not in Japan | safe |
| 1E | lamp driver | lamp | Japan: diagnosis plug. Australia: none | OK |
| 1O | ground | grounded link | automatics: open | OK |
| 1R, 1T, 3L, 4Y | open | empty (3L idle switch) | automatic: gearbox computer | safe |
| 1L, 1M, 3F, 3I, 3O, 4F | inputs, 5 V, ground | same | automatic: shared | no driver; 4F level marginal |
| 3D, 3H, 3J, 3N, 4E, 4H, 4J, 4O, 4P | 3D input, rest open | O2, EGR, crank pulley | Japan: no wires | safe |
| 3M | O2 heater driver | heater | Japan, Australia: no wire | OK |
| 4L | tachometer, optional 2.2k to 12 V | tachometer | none | OK |
| all others | as the US car | | none | OK |

Limit of this matrix: where no list exists for a car (most European 1.8 cavities, all European 1.6 cavities outside the makers' tables), "none" means "none reported".

## 3. Corrections to the reports

**Report 5**
1. Rows 2 and 3, and years 1994-97: 90 PS **without** immobiliser is **B6GP**, not B6HA. "B6HA, then B6HB" in 1995 should read "B6GP, then B6GP or B6HA".
2. Immobiliser date: 1 September 1995 for all of Europe, not "UK ... later elsewhere".
3. Row 1 and the 1994 row give B66B-18-881B as a European 115 PS number. Reports 3 and 8 have it as the Japanese **automatic**. Remove it unless a label photograph shows otherwise.
4. Row 4: Mazda's numbers are BPF9-881A and BPJ1-881A/B (from 09/1993), then BPR5 and BPR6 (from 12/1994). "BPF8" is not in the catalogue.
5. Row 5 (1.8 without immobiliser) is a real car: BPSA-18-881. Expect the pump on 1U.
6. Row 6: also BPU1-18-881A, 1995-09-01 to 1996-07-01.
7. 1995 1.8 rows need a split at 1 September 1995: two-plug before, three-plug after. Cars from about February to April 1995 may have three-wire coils.
8. The 90 PS car is in the catalogue from 12/1994; the 09/1993 catalogue lists no 1.6. So "1994" can only mean the very end of 1994.
9. Immobiliser data wire: 1S. Thread 56208's car: Philippines.
10. Row 7 (European 1.8 automatic): I found no automatic in the European NA pages we hold. Not proof, but drop it from sales text.

**Report 8**
1. Four injector wires on 1992-93 cars: wrong harness, see 1(b). Remove the inference, keep the check.
2. "The same harness serves cars with and without": true of the engine harness, but the ECU plug is on the front harness. The conclusion still looks right, for the reason in 1(b).
3. US 1.8 1995 "Works": cars with BPL9-B need the tachometer change.
4. 1.8 before September 1995, "check crank wire 2E or 2F": not needed. No source puts it on 2F on any 1.8.
5. I could not find its source for 079700-6141 on B6GP in the saved files. Treat that Denso number as unproven.

**Report 7**
1. "B6HA from 11/1996" is wrong: B6HA-881 came first and ran **until** 1 November 1996, then -881A.
2. General export 1.6 is not "unknown": the Philippine car is one. Non-immobiliser wiring, crank on 2E.
3. General export 1.8 without immobiliser: expect 1U, not 1V.
4. 1.6 General cars share the European numbers, so treat them like European rows 2 and 3.

**Report 3**
1. 2J: the US table also says "Ground" (claim 7).
2. Row D (1F tachometer): raise to high; ME221 is a further source.
3. M2 1002 is listed "on sale 1992-11" but "built 1993-02 to 05". One is wrong, or it was only announced in 1992.
4. J-Limited II (784 built), S-Limited, G-Limited, VR-Limited, R2 and B2-Limited appear under two years with the full number each time. Count them once.
5. Built against announced: S-Limited 1,299 of 1,000, RS-Limited 798 of 500, SR-Limited 779 of 700. One owner list only; say "reported".

**Report 1**
1. Canadian and federal automatics: agreed. Its "R239 off" is the most important line in the report.
2. No wrong years or impossible gearboxes found.

**Our repo (not edited):** `viewer/pins.py` says 2F "has no wire" (1989-93) and 1V "Not used" (1996-97). Both are true only for the US.

## 4. Final verdict, one row per NA variant

| Variant | Board | Verdict | Stated change | Confidence |
|---|---|---|---|---|
| US manual 1990-93 (not California 1993) | 89-93 | **Works** | none | High |
| California 1993 manual | 89-93 | **Works with change** | R238 and R239 in place | High |
| Canada manual 1990-93 | 89-93 | **Works** | none | High |
| US and Canada automatic 1990-93 | 89-93 | Engine: **with change** | R239 and R228 off. Gearbox unknown | Medium |
| California 1993 automatic | 89-93 | Engine: **with change** | R238, R239 in; R228 off. Gearbox unknown | Low |
| US and Canada manual 1994 to early 1995 | 94-95 | **Works** | none | High |
| US "1995.5", three-wire coils | 94-95 | **Works with change** | JP205 closed, tachometer output set; check 1F too | Medium |
| US and Canada automatic 1994-95 | 94-95 | **Unknown** | no wiring conflict; gearbox untested | Low |
| US and Canada manual 1996, 1997 | 96-97 | **Works** | none | High |
| US and Canada automatic 1996-97 | 96-97 | **Unknown** | no driver conflict; crank line shared | Low |
| Japan NA6CE manual | 89-93 | **Works** | none (no lamp) | High |
| Japan NA6CE automatic | 89-93 | Engine: **with change** | R239 and R228 off. Gearbox unknown | Medium |
| Japan NA8C Series 1 manual | 94-95 | **Works** | none | High |
| Japan NA8C early to July 1995, -881B | 94-95 | **Works with change** | wire from tachometer output to 1F, or the needle is dead | Medium-high |
| Japan NA8C Series 1 automatic | 94-95 | **Unknown** | gearbox | Low |
| Japan NA8C Series 2 manual | 96-97 | **Works** | none | High |
| Japan NA8C Series 2 automatic | 96-97 | **Unknown** | gearbox | Low |
| Japan M2 1001, M2 1028 | as base car | **Unknown** | tuned engine: needs its own map | Low |
| Europe 1.6 115 PS | 89-93 | **Works**, check first | confirm crank on 2E | Medium |
| Europe 1.6 90 PS, **B6GP** | 89-93 | **Works with change** | R238, R239 in; one output per injector | Medium-high |
| Europe 1.6 90 PS, **B6HA** | 89-93 | **Must not be used as it is** | would work with crank taken from 2F and 2F not grounded, plus R238, R239 | High |
| Any 1.6 | 94-95 | **Must not be used** | wrong version | High |
| Europe 1.8 to Aug 1995 | 94-95 | **Works**, check first | from about Feb 1995: check coil wires, 1F, 2I | Medium |
| Europe 1.8 from Sept 1995, **BPS9, BPU1** | 96-97 | **Works with change** | pump output to 1V, 1U left open | High for the pump, medium overall |
| Europe 1.8 from Sept 1995, **BPSA** | 96-97 | **Unknown, probably works** | measure the pump wire: 1U expected | Low |
| Europe 1.8 automatic | - | **Unknown** | no proof that it existed | Low |
| UK BBR Turbo, Le Mans | 89-93 | **Must not be used** as it is | add-on computer in the harness | Medium |
| Australia 1.6 | 89-93 | **Works** | none (no lamp) | Medium |
| Australia 1.8 1993-95 manual | 94-95 | **Works** | tachometer on 2I or 1F | Medium |
| Australia 1.8 1996-97 manual | 96-97 | **Works with change** | pump output to 1V | Medium |
| Australia 1.8 automatic | both | **Unknown** | gearbox | Low |
| General export 1.6 (e.g. Philippines) | 89-93 | as Europe, by ECU label | B6GP or B6HA | Medium |
| General export 1.8 | by plug | as Europe, by ECU label | as the European rows | Low |
| New Zealand new, South Africa, Hong Kong, Taiwan, Singapore | - | **Unknown** | no wiring source | - |

## 5. Design changes this supports

1. **1989-95 board:** replace the fixed ground on 2F with a selector: open/ground, or crank input. Exclusive with 2E.
2. **1996-97 board:** a selector for the pump output, 1U or 1V.
3. **1989-95 board:** let the tachometer output reach 1F as well as 2I.
4. **Automatics 1990-93:** R239 and R228 off, except R239 on a 1993 California car.

## 6. Still unknown, and where to look by hand

- What NB45-67-SC0 and NB46-67-SC0 join: the European 1995-97 wiring diagram, or a meter on the two parts.
- What 2E (1.6) and 1U (1.8) carry on an immobiliser car.
- 2Y and 2Z on a 1990-93 European 1.6; 1L, 1R, 2R, 2S, 2T on the 90 PS 1.6.
- Factory proof of 2I against 1F on US cars with BPL9-18-881B, and its start date (30 January 1995 is snippet only).
- What "C.E.D." means.
- Pages to open by hand: mx5nutz.com threads 98048, 91757, 95102, 72653; the 1995 workshop manual supplement (manualslib or manualzz); catalogue figure 6701 from 5901 (BN22202), the picture; US 1993 and 1995 catalogue pages for the injector harness and ECU dates.

## 7. Source notes

- **catcar.info** refused connections from this machine during my work. I did not fetch from it; I used the copies reports 7 and 8 had saved.
- **wiki.speeduino.com:** I fetched one page in the same command as its robots.txt, which turned out to bar automated readers like this one. Not used as evidence.
- **mx5nutz.com** bars us in robots.txt: not fetched.
- The parts catalogue is Mazda's data on a third-party site, not a Mazda page.
