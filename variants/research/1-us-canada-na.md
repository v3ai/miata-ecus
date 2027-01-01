# Slice 1: the NA sold in the USA and Canada, 1989-1997

> Kept as written on 2026-12-31. Some claims were corrected later: see [the NA check](9-check-na.md), [the NB check](10-check-nb.md) and [the findings](../README.md).

Written 2026-12-31. Nothing here was measured on a car. "Our board" means the released boards as the repo documents them.

**Short names for the sources**

| Name | What it is |
|---|---|
| M90, M91, M92, M93, M95 | Mitchell diagram sets, miataforumz.com/1990-200-Miata-Wiring/90sys.pdf ... 95sys.pdf. Local: mz/dl/ (95sys.pdf is one folder up) |
| M94, M97 | Mitchell sets from mellens.net/mazda/Mazda-Miata-1994/ and -1997/. Local: mz/wiring.pdf and .../variants/src/1/m97/wiring.pdf. Each drawing is on the page before its caption |
| WM-Z | Mazda's own wiring section "Z", bound at the back of the 1990 US workshop manual (mz/wm1990.pdf, PDF p. 811 on). It covers automatics, ABS and Canada |
| A91 | Mazda's 1991 terminal table and diagram, archive.org item `mx-5-service-1990_202607` ("J pin voltage charts", "L wiring diagrams") |
| CEG | Mitchell collision estimating guide, Miata 1990-97, printed pp. 220-231, archive.org item `mazda-miata-na-6-service-manuals` |
| T97 | Mazda 1997 automatic gearbox diagnosis, .../src/1/m97/auto_trans_diagnosis.pdf, pp. 26-30 |
| B92, B93, B94, B96, B97 | US sales brochures, archive.org; text in .../src/1/ia/V05_*.txt |

Tags: [FACTORY] = read by me in a Mazda or Mitchell document. Mitchell redraws Mazda's diagrams and makes slips; where I rely on Mitchell alone the source name says so.

## (a) Variants

All cars: 48-cavity plug 1A-1V + 2A-2Z to 1995, then 1A-1V + 3A-3P + 4A-4Z in 1996-97. Chassis: NA6CE (1.6) and NA8C (1.8) are the usual codes; I did not see them in the US documents, whose VINs read NA35x. ECU numbers are written without the sales suffix.

| # | Variant | Dates (model years) | Chassis | Engine | Gearbox | ECU number | Plug | Differences from the US board's car | Verdict | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | USA, manual, all states 1990-92, federal 1993 | 1990-93 | NA6CE | B6 1.6 | 5-speed | B61P-18-881 | 48 | None. This is the board's car. 2H is a grounded link or open, by state | Works as the US board | High |
| 2 | **California 1993, manual** | 1993 | NA6CE | B6 1.6 | 5-speed | B6AW-18-881 (seller) | 48 | Injector 3 on 2Y, injector 4 on 2Z; 2U and 2V carry one injector each; 1T = defroster wire | Works with a change: fit R238 and R239, set one output per injector | High on the wires, medium on the ECU number |
| 3 | USA (not 1993 California), automatic | 1990/91-93 | NA6CE | B6 1.6 | 4-speed N4A-HL | B64J-18-881 | 48 | 2M = real throttle sensor; 2L empty; **2Z = gearbox computer**; 1V from the START wire | Engine: works with a change (R239 off, R228/R28 and R30 off). Gearbox: unknown | High on wires, none on behaviour |
| 4 | **California 1993, automatic** | 1993 | NA6CE | B6 1.6 | 4-speed | Unknown | 48 | As 3, but the gearbox wire is on **1I**; injector 4 on 2Z (inferred); 1T = defroster | Engine: works with a change (R238 and R239 fitted). Gearbox: unknown | 1I and 1T high; injectors medium |
| 5 | Canada, manual | 1990-93 | NA6CE | B6 1.6 | 5-speed | Unknown if its own | 48 | 2H always empty. Other ground points; separate daytime-light unit, no wire to the ECU | Works as the US board | High for 1990-91, medium 1992-93 |
| 6 | Canada, automatic | 1990/91-93 | NA6CE | B6 1.6 | 4-speed | Unknown if its own | 48 | As 3. Gearbox wire on 2Z in every year, 1993 included | As 3 | High on wires |
| 7 | USA and Canada, manual, 1994 to early 1995 | 1994 to about Jan 1995 | NA8C | BP 1.8 | 5-speed | 1994 BPE8-18-881 (seller); 1995 BPL9-18-881 | 48 | The 1994-95 board's car. Four-wire coils drive the tachometer | Works as the US board (needle may need JP205 closed) | High |
| 8 | **"1995.5", manual** | about 30 Jan 1995 to end of 1995 | NA8C | BP 1.8 | 5-speed | **BPL9-18-881B** | 48 | **Three-wire coils; the ECU drives the tachometer on 2I** | Works with a change: JP205 closed and a tach output set | Medium: no factory page |
| 9 | 1994 to early 1995, automatic | as 7 | NA8C | BP 1.8 | 4-speed electronic | Unknown | 48 | 1I and 1V go to the gearbox computer, which also shares 1N, 2M, 2K, 2D, 1M; 1O (brake) empty; 1K differs | Engine: works as the board. Gearbox: unknown. Keep 5 V off 1N | High on wires |
| 10 | "1995.5", automatic | as 8 | NA8C | BP 1.8 | 4-speed electronic | BPL9-18-881B also sold as "AT" (seller) | 48 | 8 and 9 together | As 8 and 9 | Low |
| 11 | USA and Canada, manual, 1996 | 1996 | NA8C | BP 1.8 OBD2 | 5-speed | BPS1-18-881 | 1/3/4 | 1C starter signal and 1J defroster signal present; rear sensor heater not on the ECU | Works as the US board | High |
| 12 | USA and Canada, manual, 1997 | 1997 | NA8C | BP 1.8 OBD2 | 5-speed | BP3A-18-881 | 1/3/4 | 1C and 1J empty; **4Z = rear oxygen sensor heater** | Works as the US board (rear heater stays cold) | High |
| 13 | 1996-97, automatic | 1996-97 | NA8C | BP 1.8 OBD2 | 4-speed NC4A-EL | No separate number listed | 1/3/4 | 1R, 1T, 4Y, 1L to the gearbox computer, which also shares **4F (crank signal)**, 3F, 3I, 3L, 3O, 1M | Engine: works as the board. Gearbox: unknown | High on wires (1997) |

No variant in this slice has to be marked "must not be used". Rows 3 and 6 are the ones where a wrongly fitted link does harm.
Special editions: I found no electrical difference at the ECU plug in any of them (section f).

## (b) Detail

### 1993 California against federal
- **Gearbox computer: 1I in California, 2Z elsewhere. Confirmed.** M93 p. 11 (drawing 70507) prints, beside the light green wire to gearbox-unit terminal H, "2Z FEDERAL AND CANADA" and "1I CALIFORNIA". [FACTORY] This is the source our notes said did not exist.
- **1T = rear defroster.** Blue/black wire from the defroster relay coil, "CALIFORNIA 1993 ONLY". 12 V with the defroster off, 0 V on. M93 p. 2. [FACTORY] The 1992 set prints the same drawing with the same note, so the 1992 California car does not have it. M92 p. 2. [FACTORY]
- **Injector 3 on 2Y and injector 4 on 2Z: confirmed by makers and a car, still no factory page.**
  - Flyin' Miata's Voodoo Box instructions: green/white wire "not used, except 2Y on 93 CA cars", brown/white "not used, except 2Z on 93 CA cars". [MAKER] https://s3.us-west-1.amazonaws.com/instructions.flyinmiata/ecu/Voodoo_Box_new.pdf
  - An owner found green/white on 2Y and green on 2Z, and ran for months with an add-on ECU on injectors 1 and 2 only while the stock ECU ran 3 and 4. Their advice: wire the injectors as on a 1994-95. [FORUM] https://www.miataturbo.net/megasquirt-18/warning-before-you-add-ms-your-93-miata-32367/
  - The owner of a 1993 California car with a rusEFI board moved its jumpers to the 1994 setting and selected sequential; the car then "started right up". [FORUM] https://rusefi.com/forum/viewtopic.php?t=1884&start=30
  - AMP EFI and DIYAutoTune say the same in their manuals (already in the repo). [MAKER]
  - Moving the gearbox wire off 2Z only makes sense if 2Z was needed for something else. [INFERRED]
- **ECU number B6AW-18-881:** a seller's listing calls it "California". [SELLER, snippet only] A miata.net thread says the ECU and the injector harness have their own part numbers. [FORUM, snippet only] CEG lists no separate California ECU. [FACTORY]
- **Every other cavity:** I found no 1993 California engine diagram or terminal table, so the rest of that plug is **unknown**. The cooling-fan (M93 p. 1), starting (p. 10) and defroster pages mark only 1T and 1I.
- **How to recognise the car:** the emission label under the bonnet, or wires in 2Y and 2Z.

### California 1990, 1991, 1992
- The only difference found is **2H**, a link to ground in the harness. Sources disagree on who has it:
  - ground = California, open (about 2 V) = federal and Canada: Mazda's terminal tables (1990 section F; WM-Z PDF pp. 843-844; A91). [FACTORY]
  - M91's diagram says "CALIFORNIA ONLY". [FACTORY]
  - Mazda's 1990 diagram marks the link "FEDERAL & CALIFORNIA" (WM-Z PDF p. 837 on). [FACTORY]
  - All agree that Canada has none. Our board leaves 2H open, so it does not matter.
- **Purge valve: not a California item.** On 2X for all cars in WM-Z and in A91. [FACTORY]
- The ECU number is the same in CEG. Only the emission label has "with" and "without California" versions, for 1990-91, 1992 and 1993. [FACTORY]

### California 1994-97
- **No California version found.** CEG lists one US emission label per year (NA75-69-036, NB11-69-036, NB38-69-036) after listing two for every earlier year. [FACTORY] M94, M95 and M97 carry no California note on the engine pages. [FACTORY]

### Automatics 1990-93 (gearbox N4A-HL, mostly hydraulic)
| Cavity | Manual | Automatic | Source |
|---|---|---|---|
| 1V | BR/W, clutch and neutral switches to ground | B/L, from the ignition switch's START wire. 0 V in P/N, **battery voltage while cranking**, about 12 V from the ECU's own pull-up in gear | WM-Z p. 837, A91, M93 p. 10 [FACTORY] |
| 2L | LG/W, full-throttle switch | Empty | WM-Z [FACTORY] |
| 2M | Empty | R/B, throttle sensor wiper, 0.5 V closed, 4.0 V open | WM-Z, A91 [FACTORY] |
| 2K | 5 V, airflow meter only | The same 5 V also feeds the throttle sensor | WM-Z [FACTORY] |
| 1N | Idle contact | Idle contact as well, in the 4-pin sensor | WM-Z [FACTORY] |
| 2Z | Empty | LG, ECU output to the gearbox unit, about 0 V key on. "Always 12 V" means ECU fault. On 1I in 1993 California | WM-Z pp. 843-844, 871-873; M93 p. 11 [FACTORY] |
| 1K | Diagnosis connector | Same | WM-Z [FACTORY] |

What Mazda sends on 2Z is not stated. With our output off, or R239 removed, nothing holds that wire at 0 V, so the gearbox computer may read it as "12 V". [INFERRED] The effect is unknown.

### Automatics 1994-95 (electronic, its own computer)
- 1I L/W, ECU to gearbox computer 1N: below 1 V with the coolant under 60 °C. 1V BR/W from gearbox computer 1D. M94 p. 62, M95 pp. 8 and 30. [FACTORY]
- Shared wires: idle switch 1N, throttle signal 2M, 5 V 2K, sensor ground 2D, speed 1M. Same pages. [FACTORY]
- 1O (brake light) is drawn "M/T only". M95 p. 8. [FACTORY]
- **1K, sources disagree.** 1994: black to ground, manual only. 1995 diagram: B/LG to ground on **both**, through different pins of one joint connector (M95 p. 9). [FACTORY] The voltage table used for our viewer says battery voltage on an automatic. Our board leaves 1K open.
- 2Z is injector 4 on these automatics, and 2Y injector 3. No conflict. [FACTORY]
- Mitchell's cluster page shows the tachometer wire on "transmission control module 2I" (M95 p. 17). On its own gearbox page 2I of that computer is a solenoid. I read it as a slip for the engine ECU's 2I. [INFERRED]

### Automatics 1996-97 (NC4A-EL)
| ECU cavity | Gearbox computer | Meaning | Our board |
|---|---|---|---|
| 1R | 1C | Fault signal from the gearbox | Open: no lamp for gearbox faults |
| 1T | 1E | Test signal from the ECU, battery voltage normally | Open |
| 4Y | 1K | Below 1.5 V under 50 °C, battery voltage over 60 °C | Open: probably read as "warm" [INFERRED] |
| 1L | 1D | Below 2.5 V in P/N, battery voltage otherwise | Read as the clutch switch |
| **4F** | 1N | Crank signal, 0 or 4.5-5.5 V; 2-3 V at idle | Shared with the board's trigger input and its pull-up |
| 3F, 3I, 3O, 3L | 2T, 2A, ground, 1O | Throttle signal, 5 V, sensor ground, idle switch | 3F, 3I and 3O connected; 3L open |

Source: T97 pp. 26-30, M97 p. 60. [FACTORY] The gearbox therefore depends on our board's 5 V and crank pull-up. Whether it still sees the idle contact on 3L depends on a pull-up in the gearbox computer: unknown.

### Canada
- WM-Z marks Canada on every sheet. At the ECU plug only 2H differs (empty). [FACTORY]
- Main relay, clutch and neutral switches, circuit-opening relay and A/C relay ground at another body point; no airbag wire in the diagnosis connector. PDF pp. 831, 837. [FACTORY]
- **Daytime lights:** a separate unit that runs the front turn signals. Not wired to the ECU, 1990 (PDF p. 859), 1994 (M94 p. 20), 1995 (M95 pp. 11, 14, 17). [FACTORY] 1U sees the tail-light fuse, so it stays at 0 V with only the daytime lights on. [INFERRED]
- VIN: 8th digit "1" = USA, "2" = Canada (NA351 / NA352), in the 1990-91 set. [FACTORY]
- **Canadian ECU number: unknown.** CEG gives one number per year with no Canada line. That could mean "same" or "not covered".
- 1994-97: the engine diagrams carry no Canada note. [FACTORY] That is absence of a note, not proof.

### Build-date breaks
| Break | What changes | Evidence |
|---|---|---|
| Early 1990 against later | Nothing found at the ECU plug. First VINs: NA351 L0 100001 (USA), NA352 L0 100001 (Canada). The first manual (March 1989) covers manual cars only | [FACTORY] |
| 1991 | ABS fuse appears. No ECU change found | Fuse lists, A91 [FACTORY] |
| 1992 | Rear defroster and trunk fuse box appear | Fuse lists [FACTORY] |
| 1993 to 1994 | New engine, ECU, four single injector wires, hot-wire airflow meter, coils with built-in igniters, ECU-driven fuel pump, speed wire, EGR, real throttle sensor on all cars. 1T, 1L, 1M, 2L, 2R, 2S, 2T, 2Y, 2Z change use | M94 pp. 16, 18 [FACTORY] |
| **January 1995 ("1995.5")** | ECU BPL9-18-881 to BPL9-18-881B, four-wire to three-wire coils, tachometer driven by the ECU | See below |
| 1995 to 1996 | OBD2, new plug, second oxygen sensor, crank pulley sensor | M97, repo notes |
| 1996 to 1997 | ECU BPS1 to BP3A; 1C and 1J lose their wires; rear sensor heater moves to 4Z | See below |

**The 1995.5 car is real, and a date exists.**
- Maxspark: cars of "1994- early 1995" have a black/white wire on each coil plug; "1995.5 models with 3 wires on the coil connectors have an ECU controlled tach". [MAKER] Read in full from a Wayback copy, step notes before "Step-by-Step", diyautotune.com/wp-content/uploads/Maxspark-mm90-05-Installation-Instructions.pdf
- A car **built 3/95**: harness plugs with three wires, one oxygen sensor, no OBD2 socket. With a BPL9-18-881 and four-pin coils fitted by someone, it started and died after two seconds. Diagnosis in the thread: it needs BPL9-18-881**B**; the two are "not interchangeable". [FORUM] https://www.miataturbo.net/general-miata-chat-9/can-anyone-post-pic-94-95-5-coil-harness-plug-95447/ (posts 7-8)
- Split at **29/30 January 1995** between the two numbers: go-parts.com; two seller pages also say "thru 1/29/1995" and "01/1995". [SELLER, snippet only: those sites refuse automated readers]
- M95 draws only the four-wire car (p. 8), so the factory set does not show the later one. The later cars' 2I wire therefore has no factory source. MSPNP and rusEFI list 2I as the tach output on 1995.5 cars. [MAKER, repo notes]
- CEG gives one coil number for 1994-95 and another for 1996-97, with no mid-1995 split. [FACTORY]

**The stock ECU stalls without the tachometer signal.** Two owners report "starts, then dies" on 1994-95 cars when the coils give no signal. [FORUM] Same thread, and https://www.miataturbo.net/ecus-tuning-54/tach-signal-relation-94-01vvt-swap-76994/ This concerns the stock ECU, not ours; it matters to anyone swapping coils or going back to stock.

**1996 against 1997.**
- 1C, starter signal: the starting diagrams in M95 and M97 label the ECU wire "(1995, 1996)" (M95 pp. 27-28, M97 p. 54), and 1C is empty on the 1997 engine page (M97 p. 16). [FACTORY]
- 1J, defroster: 1996 has a wire (repo's 1996 diagram). 1997: 1J empty, and the defroster page has no ECU wire (M97 pp. 14, 16). [FACTORY]
- 4Z, violet, rear sensor heater: 1997 (M97 p. 16-18). [FACTORY] Empty on the 1996 diagram.
- This agrees with the 1996-97 table already in viewer/pins.py.

### ECU numbers
| Years | Manual | Automatic | Source |
|---|---|---|---|
| 1990-93 | B61P-18-881R | B64J-18-881R | CEG [FACTORY]. Used units read B61P-18-881, A, B and B64J-18-881 [SELLER, snippet only] |
| 1993 California | B6AW-18-881 | Unknown | [SELLER, snippet only] |
| 1994 | ZPC2-18-881R; used units BPE8-18-881 | Not listed apart | CEG; [SELLER, repo notes] |
| 1995 | ZPC1-18-881R; used units BPL9-18-881, then BPL9-18-881B | Not listed apart | CEG; [FORUM], [SELLER] |
| 1996 | BPS1-18-881R-0B | Not listed apart | CEG |
| 1997 | BP3A-18-881R-0B | Not listed apart | CEG |

The R numbers, and ZPC1/ZPC2, look like exchange units rather than the number on the car's own ECU. [INFERRED] Do not use them to identify a car. Denso number seen: 079700-6021 on a BPL9-18-881. [SELLER, snippet only]

## (c) Dangers, worst first

1. **R239 (R39) fitted on a 1990-93 automatic that is not a 1993 California car.** Injector driver 4 then pulls the gearbox computer's wire 2Z to ground with every pulse. Canada included, 1993 included. Loading 1994-95 settings on such a car does the same. Damage to the gearbox computer is not proven; wrong gearbox behaviour is likely. [INFERRED from FACTORY wiring]
2. **The opposite mistake on a 1993 California car.** Without R238 and R239, cylinders 3 and 4 get no fuel. Worse is a mixed set-up with an add-on ECU: a mixture correction then leans out cylinders 1 and 2 only. [FORUM, happened]
   - So "automatic = R239 off" is wrong for a California 1993, and "1993 = R239 off" is wrong too. Ask for the emission label, or look at 2Y.
3. **5 V fed into 1N (R228 / R28) on a car with a contact there.** Automatics, and manual cars that keep the stock switch, close 1N to ground at idle: about 19 mA through 270 Ω, for as long as the pedal is up. With R28 as a plain 0 Ω link it is a short of the 5 V supply. On 1994-95 automatics the gearbox computer is on that wire as well.
4. **1995.5 cars: dead tachometer.** Nothing drives 2I, because the coils no longer do. No damage.
   - Setting a tach output on an early four-wire car puts two drivers on one wire. Both pull to ground only, so a wrong needle is likelier than damage. [INFERRED]
5. **Battery voltage where a switch-to-ground is expected.** 1V on 1990-93 automatics while cranking; 2L on 1994-95 with the defroster off; 1T on 1993 California. 1V goes to a 12 V divider: fine. 1T is open: fine. 2L is the known INP-15. Never reuse 1T as an output or a 5 V input on a 1993 California car.
6. **1996-97 automatics live on our 5 V and crank wires.** A short or a missing pull-up there takes the gearbox with it. Changing the crank pull-up changes what the gearbox computer sees.
7. **"1995 ECU" as a donor or for going back to stock.** BPL9-18-881 and -881B look alike; the wrong one is reported to start and die within two seconds. [FORUM]

## (d) Errors and gaps in our documents

| Where | It says | Found |
|---|---|---|
| boards/drafts/one-board/verification/links-1989-95.md, "Suspected, not settled" | The gearbox wire on 1I in 1993 California "has no other source" | M93 p. 11 prints it |
| same | 1995.5 "if the three-wire cars exist"; Maxspark read only as an excerpt | They exist: full Maxspark text, one 3/95 car, two ECU numbers |
| same | Injector wires of the 1993 California car rest on AMP EFI | Also Flyin' Miata's wire list and two owners' cars. Factory page still missing |
| viewer/pins.py, 1989-93, 1I | "Not used" | Gearbox computer on 1993 California automatics |
| same, 1T | "Not used" | Defroster relay on 1993 California cars, 12 V |
| same, 1V | Automatic: near 0 V in N or P | Add: battery voltage while cranking |
| same, 2L | Does not mention automatics | Empty on automatics |
| same, 2U and 2V | "Two injectors on one wire" | Not on 1993 California: injector 1 and injector 2 alone |
| same, 1994-95, 2I | "Igniter reply", no exception | An output on 1995.5 cars |
| same, 1994-95, 1K and 1O | 1K battery voltage on an automatic; 1O no gearbox note | M95 draws 1K grounded on both gearboxes; 1O manual only |
| review/2026-11/kb/pinouts/PIN-8993-B | Automatic 1V is ignition-switch 12 V with the key on | It is the START terminal: 12 V only while cranking |
| same | 1U not traced | Tail-light fuse: 12 V with the lights on (WM-Z) |
| review/2026-11/kb/pinouts/PIN-9495-B | M94's engine diagrams are blank pages | They render; each sits on the page before its caption (pp. 16, 18, 62) |
| same | 2L "switch input" | It is the relay coil's wire, 12 V when off (already corrected in links-1989-95.md) |
| review/2026-11/kb/pinouts/PIN-9697-B | 4Z not used; rear heater not on the ECU | True for 1996, wrong for 1997 |
| research/pinouts_9605.md, 1996-97 | 1C and 1J not used; 3L "ground"; 4Y unknown | 1C and 1J used in 1996; 3L = idle contact; 4Y = gearbox computer |
| review/2026-11/kb/research/R17 | No California split "found" for 1994-97, unverified | CEG's single emission label supports "none" |
| Notes that call the 1991 tables and the wiring for automatics not found | | A91 on archive.org; WM-Z is inside our own wm1990.pdf from PDF p. 811 |

## (e) Unknown, and where to look

1. **The full 1993 California plug**, and a factory page for 2Y/2Z. Best place, by hand: charm.li > Mazda > 1993 > "MX-5 Miata L4-1597cc 1.6L DOHC" > Powertrain Management > Computers. Or the printed 1993 workshop manual.
2. **What the 1990-93 gearbox computer does** when 2Z is not held at 0 V, and what the signal means. Measure, or read the 1991-93 gearbox section.
3. **1995.5:** a factory page for 2I and the coil plug, and the exact date. Count the wires on a car built after January 1995. Mazda's parts catalogue by VIN would settle the date.
4. **ECU numbers** for Canada, the 1993 California automatic and the 1994-95 automatics: Mazda parts catalogue, or photos of labels.
5. **1996 automatic:** I read only the 1997 gearbox pages.
6. **1990 model-year automatic:** CEG lists automatic parts for 1990-93, Hagerty's guide says the automatic came in 1991 (snippet only). WM-Z covers it, but that section is undated.
7. Canada 1992-97: no Canadian document found.

**Sites left alone.** Their robots.txt shuts out automated readers: charm.li and lemon-manuals.la (manual pages), miata.net and its forum, go-parts.com, partrequest.com, mx5world.com, clubroadster.net, carbuzz.com, Yahoo Autos. Before I had checked, I had opened three index pages on the first two, sent requests to miata.net (refused, 403), and fetched one page each from mx5world and clubroadster. Those two are deleted and nothing here rests on them. Facts marked "snippet only" came from the search engine, not the pages.

## (f) Year by year

"Electrics as" points to the rows of table (a). Numbers are from Wikipedia, "Mazda MX-5 (NA)", and Jalopnik's list of US editions [FORUM-level; they share a source and mostly agree]. Options come from the US brochures [FACTORY]. No Canadian brochure was found: Canadian rows say only what a source says. "Dates" are model years unless a date is given.
Any edition whose gearbox is not given can be either; use the row that fits the gearbox. In 1993, USA rows follow the California rows (2, 4) when the car has a California label.

| Year | Market | Variant / edition | Chassis | Engine | Gearbox | Built / sold (dates) | Number | ECU no. | Electrics as | Source + tag |
|---|---|---|---|---|---|---|---|---|---|---|
| 1990 | USA | Base; packages A and B | NA6CE | B6 1.6 | 5-speed | On sale from May 1989 | unknown | B61P-18-881 | 1 | CEG [FACTORY]; Wikipedia [FORUM] |
| 1990 | USA | Base, automatic | NA6CE | B6 1.6 | 4-speed auto | Start disputed: 1990 or 1991 | unknown | B64J-18-881 | 3 | CEG, WM-Z [FACTORY]; Hagerty [snippet only] |
| 1990 | Canada | Base | NA6CE | B6 1.6 | 5-speed | On sale from May 1989 | unknown | unknown | 5 | WM-Z [FACTORY]; Wikipedia [FORUM] |
| 1990 | Canada | Base, automatic | NA6CE | B6 1.6 | 4-speed auto | Start unknown | unknown | unknown | 6 | WM-Z [FACTORY] |
| 1991 | USA | Base; packages A and B; ABS optional | NA6CE | B6 1.6 | 5-speed | Model year | unknown | B61P-18-881 | 1 | CEG, fuse list [FACTORY] |
| 1991 | USA | The same, automatic | NA6CE | B6 1.6 | 4-speed auto | Model year | unknown | B64J-18-881 | 3 | CEG, fuse list [FACTORY] |
| 1991 | USA | Special Edition, British Racing Green | NA6CE | B6 1.6 | 5-speed, auto optional | Model year | 3,997 | as gearbox | 1 or 3 | Wikipedia, Jalopnik [FORUM] |
| 1991 | Canada | Special Edition, British Racing Green | NA6CE | B6 1.6 | unknown | Model year | 1,051 | unknown | 5 or 6 | Wikipedia [FORUM] |
| 1991 | Canada | Base; packages unknown | NA6CE | B6 1.6 | 5-speed | Model year | unknown | unknown | 5 | WM-Z (1990-91) [FACTORY] |
| 1991 | Canada | Base, automatic | NA6CE | B6 1.6 | 4-speed auto | Model year | unknown | unknown | 6 | WM-Z; M93 p. 11 [FACTORY] |
| 1992 | USA | Base; packages A and B; ABS optional | NA6CE | B6 1.6 | 5-speed | Model year | unknown | B61P-18-881 | 1 | CEG, B92 [FACTORY] |
| 1992 | USA | The same, automatic | NA6CE | B6 1.6 | 4-speed auto | Model year | unknown | B64J-18-881 | 3 | CEG, B92 [FACTORY] |
| 1992 | USA | Sunburst Yellow (colour option) | NA6CE | B6 1.6 | either | Model year | 1,519 | as gearbox | 1 or 3 | Wikipedia, Jalopnik [FORUM] |
| 1992 | Canada | Sunburst Yellow | NA6CE | B6 1.6 | unknown | Model year | 503 | unknown | 5 or 6 | Wikipedia [FORUM] |
| 1992 | USA | Black Miata ("Black and Tan"), package C offered | NA6CE | B6 1.6 | either | Model year | 4,625 | as gearbox | 1 or 3 | Wikipedia, Jalopnik [FORUM] |
| 1992 | Canada | Base; packages unknown | NA6CE | B6 1.6 | 5-speed | Model year | unknown | unknown | 5 | WM-Z (1990-91) [FACTORY] |
| 1992 | Canada | Base, automatic | NA6CE | B6 1.6 | 4-speed auto | Model year | unknown | unknown | 6 | WM-Z; M93 p. 11 [FACTORY] |
| 1993 | USA | Base; packages A, B and C; ABS optional (not California) | NA6CE | B6 1.6 | 5-speed | Model year | unknown | B61P-18-881 | 1 | CEG, B93 [FACTORY] |
| 1993 | USA | The same, automatic (not California) | NA6CE | B6 1.6 | 4-speed auto | Model year | unknown | B64J-18-881 | 3 | CEG, B93 [FACTORY] |
| 1993 | USA, California | **California emission version**, same packages | NA6CE | B6 1.6 | 5-speed | Model year | unknown | B6AW-18-881 | **2** | M93 [FACTORY]; number [SELLER, snippet only] |
| 1993 | USA, California | **California emission version**, automatic | NA6CE | B6 1.6 | 4-speed auto | Model year | unknown | unknown | **4** | M93 p. 11 [FACTORY] |
| 1993 | USA | Limited Edition, black with red leather | NA6CE | B6 1.6 | unknown | Model year | 1,505 (1,500 in the same article's text) | as gearbox and state | 1, **2**, 3 or **4** | B93 [FACTORY]; Wikipedia, Jalopnik [FORUM] |
| 1993 | Canada | Limited Edition | NA6CE | B6 1.6 | unknown | Model year | 300 | unknown | 5 or 6 | Wikipedia [FORUM] |
| 1993 | Canada | Base; packages unknown | NA6CE | B6 1.6 | 5-speed | Model year | unknown | unknown | 5 | WM-Z (1990-91) [FACTORY] |
| 1993 | Canada | Base, automatic | NA6CE | B6 1.6 | 4-speed auto | Model year | unknown | unknown | 6 | WM-Z; M93 p. 11 [FACTORY] |
| 1994 | USA | Base; packages A, B and C; ABS optional | NA8C | BP 1.8 | 5-speed | Model year | unknown | BPE8-18-881 | 7 | B94, CEG [FACTORY] |
| 1994 | USA | The same, automatic | NA8C | BP 1.8 | 4-speed auto | Model year | unknown | unknown | 9 | B94, CEG [FACTORY] |
| 1994 | USA | M Edition, Montego Blue | NA8C | BP 1.8 | unknown | Model year | 3,000 | as date and gearbox | 7 or 9 | Wikipedia, Jalopnik [FORUM] |
| 1994 | USA | R Package (no automatic) | NA8C | BP 1.8 | 5-speed | Model year (from early 1994) | 1,218 | BPE8-18-881 | 7 | B94 [FACTORY]; Jalopnik [FORUM] |
| 1994 | USA | Laguna Blue with tan leather (not an official edition) | NA8C | BP 1.8 | unknown | Model year | 341 | as date and gearbox | 7 or 9 | Jalopnik [FORUM] |
| 1994 | Canada | Base; a leather package existed | NA8C | BP 1.8 | 5-speed | Model year | unknown | unknown | 7 | Daytime-light diagrams [FACTORY]; leather package [FORUM, snippet only] |
| 1994 | Canada | Base, automatic (not confirmed for Canada) | NA8C | BP 1.8 | 4-speed auto | Model year | unknown | unknown | 9 | [INFERRED] from the US range |
| 1995 | USA | Base; Popular Equipment and Leather packages | NA8C | BP 1.8 | 5-speed | To about 29 Jan 1995 [snippet only] | unknown | BPL9-18-881 | 7 | miata.net [snippet only]; M95 [FACTORY] |
| 1995 | USA | The same, automatic | NA8C | BP 1.8 | 4-speed auto | To about 29 Jan 1995 [snippet only] | unknown | unknown | 9 | miata.net [snippet only]; M95 [FACTORY] |
| 1995 | USA | **"1995.5"**, three-wire coils | NA8C | BP 1.8 | 5-speed | From about 30 Jan 1995 [snippet only] | unknown | BPL9-18-881B | **8** | Maxspark [MAKER]; miataturbo 95447 [FORUM] |
| 1995 | USA | **"1995.5"**, automatic | NA8C | BP 1.8 | 4-speed auto | From about 30 Jan 1995 [snippet only] | unknown | BPL9-18-881B | **10** | eBay [SELLER, snippet only] |
| 1995 | USA | M Edition, Merlot | NA8C | BP 1.8 | unknown | Model year | 3,500 | as date and gearbox | 7 or 9, **8 or 10** after January | Wikipedia, Jalopnik [FORUM] |
| 1995 | USA | R Package (no automatic) | NA8C | BP 1.8 | 5-speed | Model year | 465 | BPL9-18-881 or -881B | 7 or **8** | Jalopnik [FORUM] |
| 1995 | USA | Laguna Blue with tan leather (not an official edition) | NA8C | BP 1.8 | unknown | Model year | 122 | as date and gearbox | 7 or 9, **8 or 10** after January | Jalopnik [FORUM] |
| 1995 | Canada | Base (also early and late 1995); a leather package existed | NA8C | BP 1.8 | 5-speed | Model year | unknown | unknown | 7 or **8** | Daytime-light diagrams [FACTORY]; leather package [FORUM, snippet only] |
| 1995 | Canada | Base, automatic (not confirmed for Canada) | NA8C | BP 1.8 | 4-speed auto | Model year | unknown | unknown | 9 or **10** | [INFERRED] from the US range |
| 1996 | USA | Base; Power Steering, Popular Equipment and Leather packages; ABS optional | NA8C | BP 1.8 | 5-speed | Model year | unknown | BPS1-18-881 | 11 | B96, CEG [FACTORY] |
| 1996 | USA | The same, automatic | NA8C | BP 1.8 | 4-speed auto | Model year | unknown | BPS1-18-881 | 13 | B96, CEG [FACTORY] |
| 1996 | USA | M Edition, Starlight Blue | NA8C | BP 1.8 | unknown | Model year | 3,000, or 2,968 | as date and gearbox | 11 or 13 | Wikipedia, Jalopnik [FORUM] |
| 1996 | USA | R Package (no automatic) | NA8C | BP 1.8 | 5-speed | Model year | 111 | BPS1-18-881 | 11 | B96 [FACTORY]; Jalopnik [FORUM] |
| 1996 | Canada | Base; a leather package existed | NA8C | BP 1.8 | 5-speed | Model year | unknown | unknown | 11 | Daytime-light diagrams [FACTORY]; leather package [FORUM, snippet only] |
| 1996 | Canada | Base, automatic (not confirmed for Canada) | NA8C | BP 1.8 | 4-speed auto | Model year | unknown | unknown | 13 | [INFERRED] from the US range |
| 1997 | USA | Base; packages as 1996 (not confirmed) | NA8C | BP 1.8 | 5-speed | Model year | unknown | BP3A-18-881 | 12 | CEG, M97 [FACTORY] |
| 1997 | USA | The same, automatic | NA8C | BP 1.8 | 4-speed auto | Model year | unknown | BP3A-18-881 | 13 | CEG, M97 [FACTORY] |
| 1997 | USA | M Edition, Marina Green | NA8C | BP 1.8 | unknown | Model year | 3,000 | as date and gearbox | 12 or 13 | Wikipedia, Jalopnik [FORUM] |
| 1997 | USA | R Package (no automatic) | NA8C | BP 1.8 | 5-speed | Model year | 47 | BP3A-18-881 | 12 | Jalopnik [FORUM] |
| 1997 | USA | STO (Special Touring Option), Twilight Blue | NA8C | BP 1.8 | 5-speed, auto optional | End of the model year | 1,500 | BP3A-18-881 | 12 or 13 | B97 [FACTORY]; Wikipedia, Jalopnik [FORUM] |
| 1997 | Canada | Speedster Edition, Marina Green | NA8C | BP 1.8 | unknown | Model year | 150 | unknown | 12 or 13 | Wikipedia [FORUM] |
| 1997 | Canada | Base; a leather package existed | NA8C | BP 1.8 | 5-speed | Model year | unknown | unknown | 12 | Daytime-light diagrams [FACTORY]; leather package [FORUM, snippet only] |
| 1997 | Canada | Base, automatic (not confirmed for Canada) | NA8C | BP 1.8 | 4-speed auto | Model year | unknown | unknown | 13 | [INFERRED] from the US range |

Notes
- The R Package has no power steering, so 1P (1994-95) or 3P (1996-97) has nothing to report. Base cars without power steering are the same: WM-Z draws the 1P wire only on cars with it. [FACTORY for 1990-91, INFERRED later]
- Wikipedia's text gives 1,841 R Packages in total, which matches the four yearly numbers.
- Package C in 1992: B92 lists only A and B, yet Wikipedia and Jalopnik say many Black Miatas had C. It may have come after the brochure was printed. [INFERRED]
- A search summary gave 1,805 for the 1993 Limited Edition. That is 1,505 for the USA plus 300 for Canada.
