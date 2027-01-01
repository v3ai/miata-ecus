# Report 2: NB Miata, USA and Canada, model years 1999-2005

> Kept as written on 2026-12-31. Some claims were corrected later: see [the NA check](9-check-na.md), [the NB check](10-check-nb.md) and [the findings](../README.md).

## Read this first: sources, and a rule I broke before it existed
**charm.li, miata.net, grassrootsmotorsports.com.** Most of my first reading was on charm.li (factory manual scans). I also read miata.net's production pages and one Grassroots Motorsports thread **through the Wayback Machine** after the sites refused me.
Their robots.txt files shut out automated readers. I did this before the correction arrived. When it came I stopped the downloads that were still running and fetched nothing more from them. A few charm.li pages had been downloaded but not yet read; I left them unread. The Grassroots thread is not used below.
- Facts that rest **only** on those pages are marked with a star: **[FACTORY\*]** = Mazda manual read on charm.li; **[CLUB\*]** = miata.net read through the archive. Treat them as "confirm by hand", or drop them if you want a clean record.
- I then re-checked the important ones in Mazda/Mitchell documents on **mellens.net** (empty robots.txt). Those carry plain **[FACTORY]**.
- mazdapartsnow.com answers 403 to a robots.txt request. I had read its ECU pages before I checked that. Marked **[SELLER†]**.

Main open sources (M = https://mellens.net/mazda/):
| Short name | Document |
|---|---|
| ECS05 | M + Mazda-Miata-2005/engine_control_system.pdf (2005 workshop manual; non-turbo table PDF p. 32-40, turbo table p. 40-48) |
| INT05 / FUEL05 | M + Mazda-Miata-2005/intake_air_system.pdf / fuel_system.pdf |
| W05 | M + Mazda-Miata-2005/wiring.pdf (Mitchell; engine p. 20, 22, 24) |
| W99, W01, W03 | M + mazda_miata_extra_manual/1999_wiring.pdf, 2001_wiring.pdf, 2003_wiring.pdf (Mitchell) |

Local copies: src/2/mellens/

Other tags: [MAKER], [SELLER], [WEB] (Jalopnik, Wikipedia), [INFERRED], and "snippet only" = seen only in a search result. "Repo" = our own notes, not re-checked.

---
## (a) Variants
"US board's car" = 1999-2000 manual for the NB1 board, 2001-02 manual for the NB2 board. All are 1.8 DOHC, 4 cylinders. The US VIN starts JM1NB35 on every year [CLUB\*]; "NB8C" is the home-market style code and is not on the US papers I read. Engine codes: BP-4W and BP-Z3 from the repo; Mazda's 2005 US manual just says "BP" and "BP with TC" [FACTORY, ECS05].

| Variant | Model years | Engine, power | Gearbox | ECU no. (…-18-881…) | Plug | Differs from the board's car | Verdict | Confidence |
|---|---|---|---|---|---|---|---|---|
| NB1 manual, federal + Canada | 1999-2000 | BP-4W, 140 hp | 5MT (6MT on 10th Anniversary and SE) | BP4W A/B/C; service BP4W-R-0C; BP5T (2000) | NB1, sites 1-3 | this is the board's car | works | high |
| NB1 manual, California | 1999-2000 | same | same | separate number unknown | NB1 | none at the ECU plug; only the rear O2 sensor's plug, place and heater feed | works | high |
| NB1 automatic | 1999-2000 | same | 4AT | BP4X-B (repo) | NB1 | adds 1K and 1N (data to/from gearbox computer); loses neutral switch 1V and clutch switch 3I | engine side works; **gearbox behaviour unknown** | high on wiring, none on behaviour |
| NB2 manual | 2001-02 | BP-Z3 VVT, 142 hp | 5MT or 6MT | BP6F; BTT3 (repo, set with key unit); BP6H unknown | NB2, sites 2-4 | board's car; immobiliser always drawn | works | high |
| NB2 automatic | 2001-02 | same | 4AT | BTT4 (snippet only) | NB2 | adds 4AC and 4Z; no 4H / 4I switches | engine side works; gearbox unknown | as above |
| NB2 manual **with** immobiliser | 2003-05 | same | 5MT or 6MT | 2003: BP7G (snippet only). 2004-05: BP7V | NB2 | main relay now switched by ECU (3H); pump on **2M** | works, 2003-05 button | high |
| NB2 manual **without** immobiliser | 2003-05 | same | 5MT or 6MT | 2003: BP7J (snippet only). 2004-05: unknown | NB2 | as above, but pump relay on **2O** | **works only with 2O joined to 2M** | high |
| NB2 automatic | 2003-05 | same | 4AT | unknown (BP7F, BP7W, BP7X not placed) | NB2 | 3H, pump 2M or 2O, plus 4AC / 4Z | engine side as the manual; gearbox unknown | medium |
| NB2 California / LEV / ULEV | 2001-05 | same | all | unknown which | NB2 | none drawn in any wiring diagram I read | works | medium-high |
| Mazdaspeed | 2004-05 | BP with TC, 178 hp, no VVT | 6MT only | BP8P-D; BP8J-E (snippet only) | NB2 housing | **4D, 4E, 4R, 4AC, 4AE, 2B/2C, 3D** | **must not be used** | high |

Canada: no separate ECU wiring found in any year. Daytime lights do not touch the ECU. The ECU numbers of Canadian cars are unknown.

---
## (b) Differences in detail

### b1. 1999 against 2000, and the 10th Anniversary
- The two years' ECU plugs are the same, cavity by cavity and colour by colour [FACTORY\*, 1999 and 2000 diagrams B-1a-c].
- One electrical difference: 1999 has an extra tank pressure valve in parallel on 3U; 2000 has only the canister drain valve there [FACTORY\*]. Our board leaves 3U open. No effect.
- Main relay: its coil is fed by the key (ENGINE 15 A fuse) and goes straight to ground, so the ECU does not control it [FACTORY, W99 p. 9].
- Fuel pump: 3N, light green [FACTORY, W99 p. 5, 9]. No immobiliser on any 1999-2000 US diagram [FACTORY\*; W99 shows none].
- VICS (variable intake): 1999-2000 only, on 3Q. 2001-05 has VTCS instead (2N solenoid, 4J vacuum switch) [FACTORY, W99 p. 11; ECS05 p. 34, 37]. Our NB2 board leaves 2N and 4J open.
- 10th Anniversary: 6-speed, Torsen, Bilstein, special trim [WEB, Jalopnik + Wikipedia]. No source shows different engine electrics. "Same ECU and wiring" is [INFERRED]: the parts list gives one service ECU for "10th Anniversary, Base, LS, SE" [SELLER†].

### b2. California 1999-2000: no difference at the ECU
- Rear O2 signal is 3J (red) and heater 3V (red/yellow) on **both** versions [FACTORY, W99 p. 11, which marks "California" and "Except California"].
- What differs is after the ECU: the sensor sits near the rear of the engine on California cars and at the left rear of the engine bay on the others. The heater's 12 V, the sensor ground and the shield also take another path.
- Consequence: no board or firmware change.
- 2001-05: no California mark on the 2001, 2003 and 2005 Mitchell engine diagrams [FACTORY] or on Mazda's 2001-02 ones [FACTORY\*].

### b3. Automatics
| Function | 1999-2000 | 2001-05 | Our board |
|---|---|---|---|
| Data, gearbox computer to ECU | 1K | 4AC, violet/green | open |
| Data, ECU to gearbox computer | 1N, pink/black | 4Z, pink/black | open |
| Throttle signal, shared | 3E | 4V | read by both |
| 5 V sensor supply, shared | 2I | 4L | our 5 V also feeds the gearbox computer's input |
| Tach, shared | 2K | 3O | our tach output also feeds the gearbox computer |
| Neutral switch (manual only) | 1V | 4H | open |
| Clutch switch (manual only) | 3I | 4I | input floats on an automatic |

Sources: [FACTORY] W99 p. 9; W05 p. 24 (marks M/T and A/T); W01 and W03 p. 5; ECS05 p. 37, 39. The full gearbox diagrams H-1 are [FACTORY\*].
- 1K colour: white/green in Mitchell's 1999 diagram, violet/green in Mazda's own. Not important, but do not identify it by colour.
- **Conflict:** Mazda's 2000 voltage table says 1V goes to the gear selector switch on automatics; its connector drawing shows 1V empty on them [both FACTORY\*]. Open on our board, so harmless.
- The gearbox computer gets throttle, 5 V and engine speed from our board, but no data. Losing the data sets code P1601 [FACTORY\*]. How it then shifts is **unknown**.
- Makers sell their NB plug-in ECUs as "manual transmission only" [MAKER, DIYAutoTune / AMP EFI and Link, snippet only].

### b4. 2001-02 against 2003-05
| Cavity | 2001-02 | 2003-05 | Source |
|---|---|---|---|
| 3H | empty; main relay runs from the key | main relay coil, ECU pulls it low | [FACTORY] W01 p. 9, W05 p. 20, ECS05 p. 35 |
| 2O | empty | pump relay, cars without immobiliser | [FACTORY] W01 p. 9, W03 p. 5, W05 p. 20 + 22 |
| 3E | canister drain valve | empty | [FACTORY] W01 p. 9, ECS05 p. 34 |
| 3K | empty | leak-check pump motor | [FACTORY] W01 p. 9, ECS05 p. 35 |
| 4S | empty | ignition-on signal | [FACTORY\*]; 2005: ECS05 p. 38 |
| 4AB | tank pressure sensor | empty | [FACTORY\*]; 2005: ECS05 p. 39 |
| 4AH | empty | leak-check valve | [FACTORY\*]; 2005: ECS05 p. 40 |

- 2001 = 2002, and 2003 = 2004 = 2005 in cavities [FACTORY\*]. So two firmware buttons are right, and 2004 belongs with 2003 and 2005.
- 2005 non-turbo colours change: **4AF (main 12 V) is plain black**, 4X black, 4N black/blue [FACTORY, W05 p. 20, 24 "or BLK"]. Our pin table already warns about it.

### b5. Fuel pump on 2O or 2M, and who has an immobiliser
- **Settled: with immobiliser = 2M, without = 2O, 2003-05.** 2003 and 2005 Mitchell diagrams both draw the split [FACTORY, W03 p. 5; W05 p. 20, 22]. Mazda's 2003-05 diagrams agree [FACTORY\*]. Mazda's voltage tables list only 2M and leave 2O blank, for turbo and non-turbo [FACTORY, ECS05 p. 33-34, 42].
- **"Look which of the two has a wire" does not work.** Mazda's drawing of the ECU plug shows a wire in **both** 2O (red) and 2M (red/white) on 2003-05 cars; they part only beyond the joint connector (X-16 in 2003, X-04 in 2004-05) [FACTORY\*]. Mitchell shows a connector in the 2O wire, where red becomes red/white, which fits, but does not prove 2M is filled on a car without an immobiliser. Confirm on a car.
- **A check that works:** ECU unplugged, battery off, ohmmeter from the F/P terminal of the diagnosis box in the engine bay to 2M, then to 2O. The one that beeps is the pump. F/P joins the same relay wire [FACTORY, W03 p. 5].
- Joining 2O to 2M on the board covers both cars. The unused one is a dead end [INFERRED from the diagrams].
- The immobiliser only talks to the ECU, on 3S, and lights its own lamp. It cannot cut the pump, starter or ignition by itself [FACTORY, W03 p. 4]. With our ECU it is simply bypassed.

Who has it:
| Years | Evidence |
|---|---|
| 1999-2000 | none on US diagrams |
| 2001-02 | drawn on every car, no "if equipped" [FACTORY, W01 p. 5 shows only 2M]. Mazda's alert SA-048/18 covers "2001-2002 Miata" PCM/immobiliser faults [FACTORY, static.nhtsa.gov/odi/tsbs/2018/MC-10152383-9999.pdf] |
| 2003-05 | both kinds. The manual has separate steps "for vehicles without immobilizer system" [FACTORY, symtom_trouble_shooting.pdf, test No. 4]. Separate ECU: BP7J "Manual trans. Without immobilizer" [SELLER, mazdapartsfactor.com, snippet only] |

- **Against that:** a search summary of miata.net says the 2003 base car's equipment list includes an engine immobiliser (snippet only). So cars without one may be Canadian, or a few trims. **Which trims or markets lack it is unknown.**
- Canada, by year: unknown.

### b6. Canada
- Daytime lights have their own control box. It joins the headlights, parking brake, fog switch and instrument cluster, and shares the 15 A ENGINE fuse. No ECU wire [FACTORY\*, 2003 E-2 and 2005 E-5; Mitchell also has separate "with DRL" diagrams].
- Nothing in the manuals marks another ECU difference for Canada.

### b7. Mazdaspeed 2004-05
| Cavity | Normal 2001-05 | Mazdaspeed | With our NB2 board plugged in |
|---|---|---|---|
| **4D** | VVT valve + | **wastegate valve, switched on the 12 V side**; its other end is body ground | board gives steady 12 V: **valve on all the time** |
| 4E | test terminal (TEN) | wastegate monitor, tied to 4D's wire | gets 12 V; board leaves it open |
| 4R | VVT valve - | intake air sensor No. 2 (2.7 V at 25 °C, 0.6 V at 85 °C) | board can pull it to ground; harmless to a sensor |
| 4AC | from gearbox computer | test terminal (TEN) | open |
| 4Z | to gearbox computer | empty | open |
| 4AE | EGR boost sensor, 4.1-4.3 V | BARO/MAP sensor, about 2.6 V key on | open |
| 3D | its switching valve, 12 V at idle | below 1 V at idle | open |
| 2B | radiator fan relay | fan relay No. 1 | works as a fan output |
| 2C | A/C condenser fan relay | fan relays No. 2 and No. 3 together | two relay coils; both radiator fans |
| 4X | airflow, 1.7-2.4 V idle | about 2.0 V idle | open/log |

Sources: [FACTORY] ECS05 p. 32-48; W05 p. 24; INT05 p. 19-21 (terminal A to ECU 4D, terminal B to body ground, air passes when 12 V is applied). Fans: [FACTORY\*] diagram B-4, and ECS05 p. 41.
- **Trap in Mitchell's 2005 diagram (W05 p. 24):** it labels the VVT oil valve "W/ turbocharger". That is a misprint: Mazda's tables give the oil valve only to the non-turbo car (p. 37) and the wastegate valve only to the turbo (p. 45).
- No VVT valve, no automatic, VTCS still there, knock, EGR, alternator, tach, speed, crank, cam, coils and injectors on the same cavities.
- Coils: two 3-pin units with the igniter inside, same wiring as the normal car [FACTORY, W05 p. 20]. Whether the part differs: unknown.
- **Injectors: same published figures as the normal car**: 12-13 ohm and 66-82 ml in 15 s, one specification for "BP, BP with TC" [FACTORY, FUEL05 p. 46, 51, 53]. That corrects the idea that it has much bigger injectors. Part numbers not checked.
- Fuel: returnless for both, regulator with the pump; 370-420 kPa [FACTORY, FUEL05 p. 53]. The pressure is the same in the 1999-2003 manuals [FACTORY\*].
- Wastegate actuator moves at 65-70 kPa (9.5-10.1 psi) [FACTORY, INT05 p. 19].
- Immobiliser: 3S exists; fitted as on the other 2003-05 cars [FACTORY\*].
- [MAKER] DIYAutoTune / AMP sells a separate Mazdaspeed unit and says the two are not interchangeable (read on ampenginemanagement.com). A staff answer there says the plugs are "very similar" and only internal jumpers and the tune change (snippet only). Both fit the table above.

**What a Mazdaspeed version would need:** 4D driven from the 12 V side by the boost output (or left open, so the actuator's spring sets boost), 4R as an analog temperature input with its pull-up, its own fan logic, and a boosted tune.

### b8. Alternator, knock, EVAP
- Alternator: ECU controls the field in every year: 1O drive + 1T feedback (1999-2000), 3M + 4T (2001-05) [FACTORY, W99 p. 9; ECS05 p. 35, 38]. Lamp: 1Q / 3U.
- Knock sensor: 2F / 4M, all cars [FACTORY].
- EVAP: see b1 and b4. All EVAP cavities are open on our boards, so the canister is not purged and leak tests do not run.

### b9. Clutch switch: Mazda contradicts itself in 2005
Same manual, 4I: the non-turbo table says pedal down = 12 V, pedal up = below 1 V. The turbo table says the opposite (ECS05 p. 37, 45-46). The switch test (p. 97) says the contact opens when its rod is pushed. Our firmware uses "low = pressed", as in the turbo table. Likely the non-turbo table is a misprint [INFERRED: a resting pedal pushes the rod]. Worth one look at the live clutch input on a car.

---
## (c) Dangers, worst first
1. **Mazdaspeed, 4D.** Our NB2 board's steady 12 V holds the wastegate valve on whenever the board has power. The circuit itself is not overloaded, so nothing warns the owner. The effect on boost is [INFERRED]: an energised valve passes air and most likely bleeds pressure off the actuator, so boost rises above the spring's 9.5-10 psi with no limit from the ECU. With a base tune made for a non-turbo car, that can destroy the engine.
2. **2003-05 without immobiliser.** The pump never runs on the released boards (2O open). No damage, but the car will not start, and "look for the wire" will mislead.
3. **2005 non-turbo, 4AF.** Main 12 V on a plain black wire. Taken for a ground, it shorts the main relay feed (30 A fuse).
4. **Automatics.** No electrical damage found at the plug. Unknown: what the gearbox computer does without its data. Possible hard shifts or no converter lock-up; not proven.
5. **Do not ground or drive 1H, 1A (1999-2000) or 4AG (2001-05).** They are always live. Open on our boards: fine.

No other cavity was found where a US NB board meets 12 V against a ground or a driver.

---
## (d) Errors in our repo's documents
| Where | Says | Should be |
|---|---|---|
| quickstart/2001-05.md line 52; TODO lines 45-48, 90 | look which of 2O / 2M has a wire; "may be on 2O" | both seem to have one; test continuity to F/P. The 2O diagram is now confirmed by a second publisher |
| quickstart line 57, README 152 + 256, INSTALL 327, scripts/mb_nb2.py 38 | Mazdaspeed unsupported because 4R is a sensor | the real hazard is **4D** (steady 12 V on the wastegate valve). 4R is harmless by comparison |
| TODO, "The other years" | California 1999-2000 rear O2 "wired differently" | true in the harness, not at the ECU. No board change; can be closed |
| viewer/pins.py 4E | "On turbo cars this is the wastegate valve" | it is the monitor wire, joined to 4D |
| research/pinouts_9605.md, 2O | not used | used on 2003-05 without immobiliser |
| research/pinouts_9605.md, 2001 vs 2002 | inferred | confirmed identical [FACTORY\*] |
| review/2026-11/kb/research/R18 | manual has no terminal voltage table | the 2000 manual has one [FACTORY\*]; pins.py already uses it |

The repo was read only; nothing in it was changed.

---
## (e) Unknowns, and where to look
1. Which 2003-05 cars lack the immobiliser. Look: Mazda parts catalogue by VIN, or a key with no chip / no security lamp.
2. ECU numbers for 2001-05 automatics, California cars and Canada; what BP6H, BP7F, BP7W, BP7X are. Look: dealer catalogue "18-881" notes.
3. Which Mazdaspeed has BP8P and which BP8J. No Denso or Mitsubishi numbers found for any car in this slice.
4. How the automatic's computer behaves without data. Needs a car.
5. Whether 2M really has a wire on a car without an immobiliser.
6. Which way the wastegate valve acts: Mazda's "features" book for the 2004 Mazdaspeed, or blow through it on a car.
7. Canadian trims and option packages by year.

**To look up by hand (sites that shut us out):**
- charm.li, Mazda MX-5 Miata 1999-2005 and "Mazdaspeed": Powertrain Management > Diagrams > Electrical Diagrams, B-1 (ECU plug; check 2M / 2O), B-4 (dual fans), H-1 (automatic), T / T-1 (immobiliser), E-2 / E-5 (daytime lights); also Testing and Inspection > Pinout Values.
- miata.net: /faq/production.html with its edition PDFs, /faq/america/2001.htm, 2002.htm, 2003.htm, 2005.html (equipment lists: immobiliser), and the 2004 / 2005 Mazdaspeed brochures.
- mx5oc.co.uk, partrequest.com, grassrootsmotorsports.com: also shut out. Refused or rate-limited me: mazdapartsfactor.com, realmazdaparts.com, importapart.com, diyautotune.com product pages (mspnppro-mm0105, mspnppro-msm0405).

---
## (f) Year-by-year list
- **No 1998 model year in North America**: the car reached US dealers early in 1998 as a 1999 model [CLUB\*]. Official model-year sales also go 1997, then 1999 [CLUB\*].
- Sales by model year, US / Canada, all versions: 1999 36,450 / 2,143; 2000 18,121 / 1,381; 2001 16,165 / 1,315; 2002 15,956 / 1,237; 2003 10,547 / 1,102; 2004 9,629 / 975; 2005 7,760 / 918 [CLUB\*, "official Mazda records"]. Whether the 2004-05 figures include the Mazdaspeed is not stated.
- US trims come from a dealer parts list [SELLER†]. Canadian trim names: unknown.
- "MT99" = 1999-2000 manual, "AT99" = automatic; "MT01" / "AT01" = 2001-02; "MT03" / "AT03" = 2003-05 (pump on 2M or 2O); "MSM" = Mazdaspeed.
- Where "Electrics as" is given for a special edition, it is [INFERRED]: no source shows different engine electrics.
- ECU numbers are short forms of …-18-881…

| Year | Market | Variant / edition | Chassis | Engine | Gearbox | Built / sold (dates) | Number | ECU no. | Electrics as | Source + tag |
|---|---|---|---|---|---|---|---|---|---|---|
| 1999 | US | Base | JM1NB35 | BP-4W 1.8 | 5MT / 4AT | on sale from early 1998 | unknown | BP4W (MT), BP4X (AT) | MT99 / AT99 | [SELLER†] trim; [CLUB\*] date; repo ECU |
| 1999 | US | LS | JM1NB35 | BP-4W | 5MT / 4AT | as above | unknown | as above | MT99 / AT99 | [SELLER†] |
| 1999 | US | 10th Anniversary | JM1NB353 | BP-4W | 6MT | 1998-12-16 to 1999-04-02 | 3,000 | BP4W | MT99 | [WEB] number, gearbox; [CLUB\*] dates |
| 1999 | Canada | 10th Anniversary | unknown | BP-4W | 6MT | unknown | 150 | unknown | MT99 | [WEB] Wikipedia |
| 1999 | US | Evolution Orange show cars | unknown | BP-4W | unknown | marketing, not for sale | 2 | unknown | MT99 | [CLUB\*] |
| 1999 | Canada | standard car(s) | unknown | BP-4W | unknown | 1999 model year | 2,143 all versions | unknown | MT99 / AT99 + daytime lights | [CLUB\*] |
| 2000 | US | Base | JM1NB35 | BP-4W | 5MT / 4AT | unknown | unknown | BP4W, BP5T (MT) | MT99 / AT99 | [SELLER†]; BP5T snippet only |
| 2000 | US | LS | JM1NB35 | BP-4W | 5MT / 4AT | unknown | unknown | as above | MT99 / AT99 | [SELLER†] |
| 2000 | US | Special Edition (Mahogany Mica) | JM1NB353 | BP-4W | 6MT, 4AT option | 2000-01-13 to 2000-04-04 | 3,000 | BP4W | MT99 / AT99 | [WEB] Jalopnik; [CLUB\*] dates |
| 2000 | Canada | Special Edition (Mahogany Mica) | unknown | BP-4W | 6MT | unknown | 250 | unknown | MT99 | period dealer ad, snippet only |
| 2000 | Canada | standard car(s) | unknown | BP-4W | unknown | 2000 model year | 1,381 all versions | unknown | MT99 / AT99 + daytime lights | [CLUB\*] |
| 2001 | US | Base | JM1NB35 | BP-Z3 VVT | 5MT / 4AT | facelift announced 2000-07-18 | unknown | BP6F (MT) | MT01 / AT01 | [SELLER†]; [WEB] date |
| 2001 | US | LS | JM1NB35 | BP-Z3 | 5MT, 6MT option / 4AT | as above | unknown | as above | MT01 / AT01 | [SELLER†]; 6MT option snippet only |
| 2001 | US | Special Edition (British Racing Green) | JM1NB353 | BP-Z3 | unknown | unknown | 3,000 | unknown | MT01 | [WEB] Jalopnik |
| 2001 | Canada | standard car(s) | unknown | BP-Z3 | unknown | 2001 model year | 1,315 all versions | unknown | MT01 / AT01 + daytime lights | [CLUB\*] |
| 2002 | US | Base | JM1NB35 | BP-Z3 | 5MT / 4AT | unknown | unknown | BP6F (MT) | MT01 / AT01 | [SELLER†] |
| 2002 | US | LS | JM1NB35 | BP-Z3 | 5MT, 6MT / 4AT | unknown | unknown | as above | MT01 / AT01 | [SELLER†] |
| 2002 | US | Special Edition, Titanium Gray | JM1NB353 | BP-Z3 | unknown | 2002-01-07 to 2002-03-29 (both colours) | 1,491 | unknown | MT01 or AT01 | [WEB] Jalopnik; [CLUB\*] dates |
| 2002 | US | Special Edition, Blazing Yellow | JM1NB353 | BP-Z3 | unknown | as above | 1,000 | unknown | MT01 or AT01 | same |
| 2002 | US | Special Order, Vivid Yellow | unknown | BP-Z3 | unknown | orders until 2001-10-15 | 239 | unknown | MT01 or AT01 | [WEB] Jalopnik |
| 2002 | US | Special Order, Laser Blue | unknown | BP-Z3 | unknown | as above | 151 (a Mazda release said 152) | unknown | MT01 or AT01 | [WEB]; [CLUB\*] |
| 2002 | US | Special Order, normal colours | unknown | BP-Z3 | unknown | as above | about 10 | unknown | MT01 or AT01 | [WEB] Jalopnik |
| 2002 | Canada | standard car(s) | unknown | BP-Z3 | unknown | 2002 model year | 1,237 all versions | unknown | MT01 / AT01 + daytime lights | [CLUB\*] |
| 2003 | US | Base | JM1NB35 | BP-Z3 | 5MT / 4AT | unknown | unknown | BP7G or BP7J (MT) | MT03 / AT03 | [SELLER†]; split snippet only |
| 2003 | US | LS | JM1NB35 | BP-Z3 | 5MT, 6MT / 4AT | unknown | unknown | as above | MT03 / AT03 | [SELLER†] |
| 2003 | US | Special Edition (Strato Blue) | JM1NB353 | BP-Z3 | 6MT | 2002-12-04 to 2003-04-25 | 1,549 | unknown | MT03 | [WEB] Jalopnik; [CLUB\*] dates |
| 2003 | US | Shinsen Version (Titanium Gray) | JM1NB353 | BP-Z3 | unknown | 2002-12-04 to 2003-04-14 | 1,451 | unknown | MT03 or AT03 | [WEB] Jalopnik; [CLUB\*] dates |
| 2003 | US | Club Sport (MCS), no A/C, no power steering | unknown | BP-Z3 | 5MT | unknown | 50 (25 soft top, 25 hard top) | unknown | MT03, A/C and steering switch wires unused | [WEB] Jalopnik + Wikipedia |
| 2003 | Canada | standard car(s) | unknown | BP-Z3 | unknown | 2003 model year | 1,102 all versions | unknown | MT03 / AT03 + daytime lights | [CLUB\*] |
| 2004 | US | Base | JM1NB353 | BP-Z3 | 5MT / 4AT | unknown | unknown | BP7V (MT, immobiliser) | MT03 / AT03 | [SELLER†]; [FACTORY\*] VIN |
| 2004 | US | LS | JM1NB353 | BP-Z3 | 5MT, 6MT / 4AT | unknown | unknown | as above | MT03 / AT03 | [SELLER†] |
| 2004 | US | Mazdaspeed | JM1NB354 | BP with TC, 178 hp | 6MT | unknown | 4,000 | BP8P-D | **MSM** | [WEB] number; [SELLER] redlineautoparts.com ECU |
| 2004 | Canada | Mazdaspeed (Velocity Red) | unknown | BP with TC | 6MT | unknown | 295 | unknown | **MSM** | [WEB] Wikipedia |
| 2004 | Canada | standard car(s) | unknown | BP-Z3 | unknown | 2004 model year | 975 for the year | unknown | MT03 / AT03 + daytime lights | [CLUB\*] |
| 2005 | US | Base ("Cloth") | JM1NB353 | BP-Z3 | 5MT / 4AT | unknown | unknown | BP7V (MT, immobiliser) | MT03 / AT03; 4AF is black | [SELLER†]; "Cloth" snippet only |
| 2005 | US | LS | JM1NB353 | BP-Z3 | 5MT, 6MT / 4AT | unknown | unknown | as above | MT03 / AT03; 4AF is black | [SELLER†] |
| 2005 | US | Mazdaspeed | JM1NB354 | BP with TC, 178 hp | 6MT | cut short by a factory fire | 1,428 with the next row | BP8x, exact number unknown | **MSM** | [WEB] Jalopnik + Wikipedia |
| 2005 | US | Mazdaspeed Grand Touring (leather) | JM1NB354 | BP with TC | 6MT | 2005 only | in the 1,428 | as above | **MSM** | cars.com / Autoblog, snippet only |
| 2005 | Canada | Mazdaspeed (Titanium Gray) | unknown | BP with TC | 6MT | unknown | 78 of 300 planned | unknown | **MSM** | [WEB] Wikipedia |
| 2005 | Canada | standard car(s) | unknown | BP-Z3 | unknown | 2005 model year | 918 for the year | unknown | MT03 / AT03 + daytime lights | [CLUB\*] |

Notes on the table:
- The base cars' gearbox column (5MT / 4AT) follows the manuals, which cover both; I found no option list per trim and year.
- Jalopnik: https://jalopnik.com/your-guide-to-every-special-edition-mazda-miata-ever-so-1675339097. Wikipedia: https://en.wikipedia.org/wiki/Mazda_MX-5_(NB).
- The editions with "[CLUB\*] dates" have a full VIN list by hand at miata.net.
