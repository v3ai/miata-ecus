# Report 6: NB MX-5 sold in the UK and Europe, 1998-2005

> Kept as written on 2026-12-31. Some claims were corrected later: see [the NA check](9-check-na.md), [the NB check](10-check-nb.md) and [the findings](../README.md).

"NB1" = 1998 to 2000 (three plugs, 22+16+26). "NB2" = the facelift, sold from about 12/2000 to 2005 (72 pins, 17+24+31). German papers call the 1.8 a "1.9"; it is the same 1840 cc engine.

**Short answers**
- **Pump on 3P: confirmed.** On European NB1 cars with the factory immobiliser the pump relay is on 3P, and 3N is not used. Three ECU makers say so independently.
- **European NB2 cars, all years, need our "2001-02" button**, also the 2003-05 cars. Their plug has no wire in 3H or 4S. This rests on one workshop's reading of Mazda's 2003 diagrams, so look into the plug before relying on it.
- **The 1.6 uses the same plug and the same cavities as the 1.8.** VICS (3Q on NB1) and the VVT valve (4D/4R on NB2) are simply empty. Injectors and coils have other part numbers.
- **The immobiliser does not stop our ECU.** It does not cut the pump or the spark itself. On NB2 it can still block the starter.
- I found no cavity where a European car puts 12 V onto one of our ground or driver pins.

## Sources, tags, and the site-rule correction
Tags: [FACTORY] seen by me in a Mazda book; [MAKER] ECU maker or specialist workshop; [FORUM]; [SELLER] trader, importer, magazine or parts listing; [INFERRED].
**I saw no European Mazda book myself.** The only [FACTORY] pages here are from the US 2001 manual.

**⚑ = the site's robots.txt shuts out automated readers.** I had read these pages before the correction arrived, and have fetched none since. My early downloads also sent a browser-style user agent instead of a plain one, and fell back on the Wayback Machine when a site refused. You decide whether ⚑ facts may stay; where a clean source says the same, I give it too.

| ⚑ site | What I used from it | What falls if you drop it |
|---|---|---|
| fojiraceworks.co.uk (UK workshop; cell-by-cell sheets read from Mazda's UK diagrams) | the European pin lists | 1J, the empty-cavity lists, 3H/4S empty in 2003-05, 1E/1V/3T differences |
| forum.mx5oc.co.uk | immobiliser behaviour, automatic ECU number, some ECU numbers | UK automatics, BP6P, "NB1 always cranks" |
| ox.mx5oc.co.uk (through the Wayback Machine) | UK edition guide, used only to cross-check | nothing: T W White's guide gives the same numbers |
| speeduino.com forum | two 1998 UK cars with the pump on 3P; a 1.6 running on 1.8 wiring | owner confirmation only |
| mazda-forum.info, mx5forum.co.nz, exocet.uk | downloaded, nothing used | nothing |
| mx5parts.co.uk (403, then Wayback), mx5bitz.co.uk (robots.txt unreadable) | mx5parts: nothing. mx5bitz: dates for BP7PA/BP7PC | those two dates |
| forum.miata.net, mx5nutz.com, mx5france.com, mazdamenders.net | refused or not found; only search snippets, labelled | nothing |

linkecu.com's PDFs were gone from the live site, so I read archived copies; its robots.txt allows reading.

Main sources:
- **FOJI ⚑** https://www.fojiraceworks.co.uk/wiring/ecu-pinouts/mk2-nb/ and its two PDFs. They cite Mazda 5422-10-98A / 5421-10-98A (1998, right/left-hand drive) and the 1998 European manual supplement, PCM table F-37 to F-41; and for NB2 5521-1E-01B (2001), 5595/5596-1E-03I (2003), supplement 1698-1E-00H, F-75 to F-79.
- **Link** G4X plug-in manuals: https://linkecu.com/documentation/MX5XNB1.pdf p.15-16, and the NB2 manual p.15-16.
- **AMP EFI / MSPNP Pro** http://www.megasquirtpnp.com/docs/mspnp_gP_mm9900.php
- **ME221/ME442** install guides, MX5 99-00 and MX5 01-05, motorsport-electronics.co.uk
- **Alex Engineering** (Poland), NBFL Speeduino manual v3.07, and NB datasheet, alexengineering.pl
- **Adaptronic** NB8B/NB8C pinout (PDF)
- **Mazda US 2001 workshop manual** 1719-1U-01G, 09-02-1, and the immobiliser section 09-14-18 to -20 (quadesl.com/pdf/immoblizer.pdf)

## (a) Variants

| Variant | Dates | Chassis | Engine | Gearbox | Stock ECU | Plug | Against the US car our board was made for | Verdict | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| NB1 1.6 | 1998-2000 | NB6C, VIN from 100001 ⚑ | B6, 110 PS | 5-speed | B6ML, B6MM-18-881A | 22+16+26, same | Pump on 3P, 3N empty; immobiliser on 1J; 3I, 3J, 3V empty; 1E goes to the diagnosis box; 3Q empty; 1597 cc | **Works with a change:** pump to 3P, and a 1.6 tune | High on the pump, medium on the rest |
| NB1 1.8 | 1998-2000 | NB8C, VIN to 199999 | BP, 140 PS | 5-speed; 6-speed on some editions | BP5C / BP5D-18-881 | same | As above, but 3Q (VICS) is fitted | **Works with a change:** pump to 3P | High on the pump, medium on the rest |
| NB1 automatic | none official found | - | - | - | - | - | 1K and 1N, the automatic's cavities, are blank on the European sheet ⚑. UK Mk2 automatics are Japanese imports ⚑ | Not a European variant; see the Japan slice | Medium |
| NB2 1.6 | 12/2000-2005 | NB6C, VIN from 200001 | B6, 110 PS | 5-speed | B6MU-18-881B/C, B6MV; later B6NB, B6NA | 17+24+31, same | 3H, 4S empty; 4D/4R empty; immobiliser on 3S; 1597 cc | **Works with a change:** "2001-02" button, VVT off, 1.6 tune | Medium |
| NB2 1.8 VVT | 12/2000-2005 | NB8C, VIN from 200000 | BP VVT, 146 PS | 5-speed; 6-speed on Sport types | BP7P / BP7N-18-881A/C | same | 3H, 4S empty; immobiliser on 3S | **Works with a change:** "2001-02" button for every year | Medium-high |
| NB2 1.8 automatic | 2001-2003 | NB8C | BP VVT, 139 PS | 4-speed auto | BP6P ⚑ | same | 4AC/4Z carry gearbox wires, 4H/4I empty ⚑ | **Unknown:** our board leaves 4AC and 4Z open | Low |
| NB2, no immobiliser | unknown | NB6C/NB8C | 1.6/1.8 | unknown | unknown | same | Pump relay on 2O instead of 2M | **Works with a change:** join 2O to 2M | Cavity high, market unknown |
| NB1, no immobiliser | unknown | NB6C/NB8C | 1.6/1.8 | unknown | unknown | same | Pump relay on 3N, as in the US | Works as the US board | Low |
| Swiss "Kompressor" | 2003 | NB8C | supercharged 1.8, 204 PS | 6-speed | unknown | unknown | Supercharger by Bemani; extra electronics unknown | **Unknown** | Low |
| All other named editions | 1999-2005 | as base car | as base car | 5 or 6 | as base car | same | Trim only, as far as the lists say | As the base car | Medium |

## (b) Differences in detail

### NB1, 1998-2000
1. **Pump relay on 3P.**
   - Link: 3P "Fuel Pump Relay (Euro)", 3N "(JDM/USA)", chosen by jumper, "never connected to both" [MAKER, NB1 manual p.15-16].
   - AMP: "On European cars with a factory immobilizer, move the jumper to ... Europe w/ immob." [MAKER].
   - ME221 99-00 guide: pump on "3N/3P", chosen by a switch [MAKER].
   - FOJI ⚑: 3P, red/white; there is no wire in 3N on the UK plug [MAKER].
   - Owner on speeduino.com ⚑ (t=1364): 3P on two 1998 UK cars [FORUM]. mx5nutz 391241: the same on a 1999 1.6 [FORUM, snippet only].
   - One counter-example: a UK owner on the same Speeduino forum ⚑ used 3N. The origin of that car is not given; it could be an import.
   - On a US car 3P is unused, so a 3N-3P solder bridge on our board should suit both [INFERRED]. Japanese cars need checking first.
2. **Immobiliser line on 1J**, red/white; unused on US cars [MAKER ⚑, FOJI only]. Our board leaves 1J open.
3. **Empty on the UK plug:** 1K, 1M, 1N, 2A, 3I, 3J, 3K, 3N, 3S, 3U, 3V [MAKER ⚑]. Link agrees that 2A, 3J, 3K, 3S, 3T, 3U, 3V exist "only in some models" [MAKER].
4. **Clutch:** 1V carries one combined clutch/neutral signal, and 3I is empty [MAKER ⚑]. ME221 tells fitters to link 3I and 1V [MAKER]. Our board reads 3I, so it sees no clutch switch.
5. **1E** feeds the FEN terminal of the diagnosis box under the bonnet, not a dash lamp [MAKER ⚑]. Our check-engine output therefore lights nothing.
6. **3T** is the fuel-pressure regulator solenoid; on the US car it is the EGR boost sensor solenoid [MAKER ⚑]. Our board leaves it open.
7. **Emissions:** one heated front O2 (heater 1U), no rear O2 and no EOBD socket; EGR stepper (2M-2P) and purge (3L) are present; VICS (3Q) on the 1.8 only [MAKER ⚑]. Our board does not drive EGR or purge.

### NB2, 12/2000-2005
1. **No wire in 3H or 4S**, nor in 3D, 3E, 3K, 4J, 4AB, 4AD, 4AH, "incl. the 2003 diagrams" [MAKER ⚑].
   - Supporting: Link marks 3H and 4S "MS only" [MAKER, NB2 manual]. ME221 treats cars that stay powered through 4AF as a US/Mazdaspeed case, and only "very rare" cars need 4AF linked to 4S [MAKER].
   - Our 2003-05 button needs 4S to read "on". With no wire there, a European 2003-05 car gets no fuel or spark [INFERRED from our firmware/README.md]. The 2001-02 button uses neither pin.
2. **Pump on 2M** with immobiliser, **2O** without [MAKER: Adaptronic; FOJI ⚑]. ME221 drives both [MAKER]. Our board drives only 2M.
3. **Immobiliser line on 3S**, red/blue [MAKER: Link, Adaptronic, Alex Engineering; FOJI ⚑]. Our board leaves it open.
4. **1.6:** 4D and 4R (VVT valve) are empty [MAKER ⚑]; Alex marks 4R "1.8vvt only" [MAKER].
5. **VTCS on 2N: sources disagree.** FOJI ⚑ says 1.8 with automatic only; Alex Engineering says all 1.8 VVT [both MAKER]. Our board leaves 2N open.
6. **Emissions:** Euro 3 [SELLER, ADAC, 1.8]. Rear O2 on 4AA, its heater on 3P, front heater on 3J, EOBD line on 3Q, EGR stepper 2E/2F/2H/2I, purge 3C, barometric sensor 4AE [MAKER ⚑].
7. **Gearbox:** on manuals 4H is neutral and 4I clutch; on automatics both are empty and 4AC/4Z are used [MAKER ⚑].
8. **Place and case:** passenger footwell, under the carpet and kick plate. Some European cars have a **smaller ECU case**; ME221 has fitters snap a strip off the board and grind the case [MAKER, 01-05 guide]. Alex's board fits the 1.8 cases (BP7P, BP5D) [MAKER]. That the small case belongs to the NB2 1.6 is [INFERRED].

### The 1.6 against the 1.8
| Item | 1.6 | 1.8 | Source |
|---|---|---|---|
| Plug and cavities | same | same | One board for both: Alex Engineering, NB and NBFL [MAKER] |
| Crank/cam sensors, airflow meter | same as the 1.8, says a 1998 1.6 owner | - | speeduino.com t=1364 ⚑ [FORUM]. In t=1693 a 1.6 ran with a trigger angle near -5° where 5° ATDC was expected, so check with a timing light |
| Injector | B5C9-13-250 | BP4W-13-250 (NB1), BP6D-13-250A (NB2) | [SELLER] Mecatechnic for the 1.6; 1.8 numbers snippet only. Flow rates unknown |
| Coil | B6MC-18-10XB, all years | BP4W-18-10XB to VIN 199999; BP6D-18-100A from 200000, two per engine | [SELLER] Mecatechnic |
| Coil plug | unknown | usually 4-pin on NB1, 3-pin on NB2 VVT | [MAKER] ME360 harness guide |
| Idle valve | unknown | - | no part number found |

### Immobiliser
- **Parts:** a separate unit reads a chip in the key and talks to the ECU on one wire. The stock ECU does the cutting: the engine "starts once and soon stalls", and will not restart after the third try. Unit and ECU cannot be swapped between cars [FACTORY, US 2001 manual, 09-14-18 to -20].
- **Which cars:** every official UK NB has it, recognisable by the black ring round the key [FORUM ⚑, mx5oc]. T W White lists it on UK editions from 1999 on [SELLER]. For other countries I found no list.
- **With our ECU fitted:** the security lamp flashes, because nobody answers the unit. ME221 says to remove the bulb [MAKER].
- **Starter:** NB2 has a starter-cut relay worked by the immobiliser unit; NB1 does not, and always cranks [FORUM ⚑, mx5oc 81707, 103385]. Alex Engineering confirms the relay on NB2 (unit terminal K) [MAKER]. ME221's 99-00 guide says an NB1 is also stopped from cranking [MAKER], so the two disagree on NB1. The US unit has no wire on K [FACTORY].
- So a European NB2 with a dead unit or an unchipped key will not crank, whatever ECU is fitted.

### Turbo and supercharged cars
- **Switzerland 2003, "Kompressor":** 1.8 with a Bemani supercharger, 204 PS, 226 Nm, sold as a special model [SELLER, https://www.roadster.blog/2015/12/mazda-mx-5-kompressor.html]. Nothing found on its ECU.
- **UK BBR:** Mazda UK's approved turbo was for the Mk1 [SELLER, mazda.co.uk]. I found no dealer-approved NB kit.
- **Germany:** only tuner kits found (SPS, TÜV-approved in-house). No dealer special with its own ECU found.
- The Mazdaspeed turbo: no sign of official European sales.

### ECU numbers (read off labels by sellers and owners; no factory list)
- 1.6 NB1: B6ML-18-881A; B6MM-18-881A (Denso 279700-0111).
- 1.6 NB2: B6MU-18-881B (279700-1242), B6MU-18-881C (279700-1243), B6MV; about 2004 on: B6NB (279700-2101), B6NA-18-881A.
- 1.8 NB1: BP5C, BP5D-18-881A, BP5Y-18-881.
- 1.8 NB2 manual: BP7P, BP7N-18-881A (279700-2081), BP7N-18-881C (279700-2082). Mx5bitz ⚑ dates BP7PA to 2002-04 and BP7PC to 2004-05; an owner on mx5oc ⚑ (92959) thinks BP7PC came only in 2005.
- 1.8 NB2 automatic: BP6P ⚑ (mx5oc 102819). Others found listed without a clear car: BP6D, BP6J, BP6L, BP6M, BP6Z.
- Sources: actronics.co.uk, carlabimmo.com, ecudecode.co.uk [SELLER]; mx5oc ⚑ [FORUM].

## (c) Dangers
1. **NB1 board in a European NB1: no start, no damage.** The pump relay never pulls in, because the board drives 3N. Fix it with the 3N-3P bridge on the board, or by moving the wire at the plug.
2. **"2003-05" button on a European NB2: no fuel or spark.** Use "2001-02".
3. **VVT output on a 1.6 NB2:** 4R is empty, so nothing burns, but turn VVT off. The 1.8 tune is wrong for the 1.6 (1597 against 1840 cc, other injectors, possibly another timing offset): risk of a bad mixture or timing.
4. **Count the pins.** Some cars sold in 2000 already have the 72-pin plug ⚑. VIN 200000/200001 is the better break than the year.
5. **NB2 starter block** looks like a dead ECU but is the key or the immobiliser unit.
6. **Small European case:** our board may not fit, or its parts may touch the lid. Not measured.
7. **Imports:** many UK and Irish cars are Japanese (T W White alone brought in over 2,000, about 70% automatic [SELLER]; that figure includes Mk1s). They follow the Japan slice, with the pump on 3N.

## (d) Corrections for our repo
| Where | Now | Should say |
|---|---|---|
| R18, PIN-9900, research/pinouts_9605.md | 3P as European pump: medium/unknown | Confirmed by Link, AMP and ME221; wire red/white |
| R18 | immobiliser only suspected in Europe | Factory immobiliser on NB1; its line is on 1J (FOJI ⚑) |
| quickstart/1999-2000.md | no word on European cars | European cars need the pump on 3P; add a 3N-3P bridge step |
| quickstart/2001-05.md, lines 46-52 and 77 | year button by model year | "2003-05" is for US-type cars. Europe: "2001-02" for all years. Test: no wire in 3H and 4S |
| firmware/README.md, NB2 rows | 4S and 3H on "2003-05" cars | add "US-type cars only" |
| 1999-2000 notes on 1E, 1V, 3I, 3T | US use only | add the European use (section b) |
| Security-lamp text | lamp only | add the NB2 starter-cut relay |
| case/README.md, line 61 | stock header position "1999-2005 in Japan and Europe" | add: some European cars have a smaller case |
| TODO.md, line 45 (2O) | open | Adaptronic and FOJI ⚑ agree: 2O is the pump on cars without immobiliser |

## (e) Unknown, and where to look
**To look up by hand (sites closed to automated readers):** the FOJI NB sheets and their cited Mazda books; mx5oc 81707, 102819, 103385; mx5nutz 391241 and 107790 (workshop-manual links); ox.mx5oc.co.uk/guide-mx5old.htm (1.6/1.8 split per UK edition); mx5france.com t=6350 and t=40587 (French editions).

1. **3H and 4S on a real European 2003-05 car.** Two minutes with the plug off; the most useful check.
2. Countries that got cars **without** immobiliser (3N, 2O). Mazda's European parts catalogue, or owners in Eastern and Southern Europe.
3. Automatic: what 4AC and 4Z carry, and what the gearbox computer needs from the ECU. Mazda 5521-1E-01B.
4. 1.6: injector flow, coil plug, idle valve number, true timing offset.
5. Whether 1J or 3S ever sits at 12 V. Harmless while open, but check before using them for anything.
6. VTCS on manual 1.8 cars (2N).
7. Kompressor (Switzerland): ask Bemani or the Swiss MX-5 club.
8. Exact ECU numbers by VIN: Mazda's European parts catalogue.
9. Editions in Spain, Portugal, the Netherlands, Belgium, Scandinavia, Austria and Eastern Europe: almost nothing found.

## (f) Year by year
Notes:
- Years are sales years. Where a source gives only the launch year, the car is listed in that year only.
- "NB1 1.6", "NB2 1.8" and so on point to the rows in table (a). "unknown" in the number column means no figure found.
- Trims: the UK sold 1.6i, 1.8i and 1.8iS (renamed 1.8 Sport after the facelift) [SELLER, T W White].
- The UK list below has 17 editions, the same number Mazda UK gives [SELLER, mazda.co.uk].
- The NB1/NB2 change is placed at 12/2000 after ADAC (German 1.8: 12/00 to 08/05); other countries may differ by some months.
- Every 1.8 edition's ECU number is the base car's family, not read from that edition.

Source keys, all [SELLER] unless marked: **TWW** twwhiteandsons.co.uk/car-guides/mazda-mx-5/ · **HH** mx-5.hamburg Sondermodelle [FORUM/club] · **BD** bavariadirekt.de model list (engines and types, no dates) · **MT** mecatechnic.com NB blog · **AE** autoencyclopedie.com · **AS** automobile-sportive.com · **RC** ruoteclassiche.quattroruote.it · **MB** motorbox.com Collection 2003 / 2004 · **RB** roadster.blog · **AB** autobild.de · **CA** caradisiac.com · **AD** adac.de · **WP** Wikipedia, MX-5 (NB)

| Year | Market | Variant / edition | Chassis | Engine | Gearbox | Built / sold (dates) | Number | ECU no. | Electrics as | Source + tag |
|---|---|---|---|---|---|---|---|---|---|---|
| 1998 | Europe incl. UK | Standard 1.6 | NB6C | 1.6, 110 PS | 5-speed | 1998 to 2000 | unknown | B6ML / B6MM | NB1 1.6 | BD, TWW [SELLER] |
| 1998 | Europe incl. UK | Standard 1.8 (UK 1.8i and 1.8iS) | NB8C | 1.8, 140 PS | 5-speed | 1998 to 2000 | unknown | BP5C / BP5D | NB1 1.8 | BD, TWW, AD [SELLER] |
| 1998 | UK | Sport (1.8iS with body kit and hardtop) | NB8C | 1.8, 140 PS | unknown | 12/1998 to 12/1999 | 600 | BP5C / BP5D | NB1 1.8 | TWW [SELLER]; dates ox.mx5oc ⚑ |
| 1998 | Germany | 4 Season | NB6C / NB8C | 1.6, 110 PS or 1.8, 140 PS | unknown | NB1 years, exact dates unknown | unknown | B6ML / B6MM; BP5C / BP5D | NB1 1.6 or NB1 1.8 | BD [SELLER] |
| 1999 | Europe incl. UK | Standard 1.6 | NB6C | 1.6, 110 PS | 5-speed | 1998 to 2000 | unknown | B6ML / B6MM | NB1 1.6 | BD, TWW [SELLER] |
| 1999 | Europe incl. UK | Standard 1.8 (UK 1.8i and 1.8iS) | NB8C | 1.8, 140 PS | 5-speed | 1998 to 2000 | unknown | BP5C / BP5D | NB1 1.8 | BD, TWW, AD [SELLER] |
| 1999 | Europe incl. UK | 10th Anniversary | NB8C | 1.8, 140 PS | 6-speed | 1999 (HH says 1998) | 7,500 world; 3,700 Europe; UK 600; Portugal 20; France 34 | BP5C / BP5D | NB1 1.8 | WP [FORUM]; TWW, MT, AE [SELLER] |
| 1999 | UK | Sport (1.8iS with body kit and hardtop) | NB8C | 1.8, 140 PS | unknown | 12/1998 to 12/1999 | 600 | BP5C / BP5D | NB1 1.8 | TWW [SELLER]; dates ox.mx5oc ⚑ |
| 1999 | UK | SE (Special Equipment) | NB8C | 1.8, 140 PS | unknown | 1999 | 500 | BP5C / BP5D | NB1 1.8 | TWW [SELLER] |
| 1999 | Germany | Magic | NB6C / NB8C | 1.6, 110 PS or 1.8, 140 PS | unknown | 1999 | 1,900 (1.6: 1,500, 1.8: 400, snippet only) | B6ML / B6MM; BP5C / BP5D | NB1 1.6 or NB1 1.8 | HH [FORUM]; BD [SELLER] |
| 2000 | Europe incl. UK | Standard 1.6 | NB6C | 1.6, 110 PS | 5-speed | 1998 to 2000 | unknown | B6ML / B6MM | NB1 1.6 | BD, TWW [SELLER] |
| 2000 | Europe incl. UK | Standard 1.8 (UK 1.8i and 1.8iS) | NB8C | 1.8, 140 PS | 5-speed | 1998 to 2000 | unknown | BP5C / BP5D | NB1 1.8 | BD, TWW, AD [SELLER] |
| 2000 | Europe incl. UK | Facelift cars, first deliveries | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | 5-speed | from 12/2000 (Germany) | unknown | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | AD [SELLER] |
| 2000 | UK | Icon | NB8C | 1.8, 140 PS | 6-speed | 2000 | 750 | BP5C / BP5D | NB1 1.8 | TWW [SELLER] |
| 2000 | UK | California | NB6C | 1.6, 110 PS | 5-speed | 2000 | 500 | B6ML / B6MM | NB1 1.6 | TWW [SELLER] |
| 2000 | UK | Jasper Conran | NB8C | 1.8, 140 PS | unknown | 2000 | 500 (400 black, 100 silver) | BP5C / BP5D | NB1 1.8 | Mazda UK, TWW [SELLER] |
| 2000 | UK | Isola | NB6C | 1.6, 110 PS | 5-speed | 2000 | 500 | B6ML / B6MM | NB1 1.6 | TWW [SELLER] |
| 2000 | Germany | California | NB6C | 1.6, 110 PS | unknown | 2000 | 500 | B6ML / B6MM | NB1 1.6 | HH [FORUM]; MT [SELLER] |
| 2000 | Germany | Miracle (BD lists only the 1.6) | NB6C / NB8C | 1.6, 110 PS or 1.8, 140 PS | unknown | 2000 | 850 | B6ML / B6MM; BP5C / BP5D | NB1 1.6 or NB1 1.8 | HH [FORUM]; BD, MT [SELLER] |
| 2000 | France | Cuir et Bois | NB6C | 1.6, 110 PS | unknown | 2000 | 250 | B6ML / B6MM | NB1 1.6 | AE [SELLER] |
| 2000 | Italy | Miracle | NB6C / NB8C | 1.6, 110 PS or 1.8, 140 PS | unknown | 2000 | 200 | B6ML / B6MM; BP5C / BP5D | NB1 1.6 or NB1 1.8 | RC [SELLER] |
| 2000 | Switzerland | Collection (= Miracle) | NB6C / NB8C | 1.6, 110 PS or 1.8, 140 PS | unknown | 2000 | unknown | B6ML / B6MM; BP5C / BP5D | NB1 1.6 or NB1 1.8 | RC [SELLER] |
| 2000 | Austria | Elegance (= Miracle) | NB6C / NB8C | 1.6, 110 PS or 1.8, 140 PS | unknown | 2000 | unknown | B6ML / B6MM; BP5C / BP5D | NB1 1.6 or NB1 1.8 | RC [SELLER] |
| 2001 | Europe incl. UK | Standard 1.6 | NB6C | 1.6, 110 PS | 5-speed | 12/2000 to 08/2005 (Germany) | unknown | B6MU / B6MV | NB2 1.6 | BD, TWW [SELLER] |
| 2001 | Europe incl. UK | Standard 1.8 (UK 1.8i and 1.8 Sport) | NB8C | 1.8 VVT, 146 PS | 5-speed; 6-speed on UK Sport | 12/2000 to 08/2005 (Germany) | unknown | BP7P / BP7N | NB2 1.8 | BD, TWW, AD, RB [SELLER] |
| 2001 | UK | 1.8 automatic | NB8C | 1.8 VVT, 139 PS | 4-speed auto | 2001 to 2002 or 2003 | about 100, or about 350 (two owners disagree) | BP6P ⚑ | NB2 1.8 automatic | mx5oc 140160, 61372 ⚑ [FORUM] |
| 2001 | Germany | 1.9 Automatik, All Season Automatik | NB8C | 1.8 VVT, 139 PS | 4-speed auto | dates unknown; placed by the French dates | unknown | BP6P ⚑ | NB2 1.8 automatic | BD [SELLER] |
| 2001 | Germany | Memories | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2001 | 1,200 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | HH [FORUM]; BD [SELLER] |
| 2001 | Germany | All Season | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | NB2 years, exact dates unknown | unknown | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | BD [SELLER] |
| 2001 | Germany | Sportive, All Season Sportive | NB8C | 1.8 VVT, 146 PS | unknown | 2001 (MT, which says 140 PS; BD says 146 PS) | unknown | BP7P / BP7N | NB2 1.8 | BD, MT [SELLER] |
| 2001 | France | 1.8 automatic | NB8C | 1.8 VVT, 139 PS | 4-speed auto | 11/04/2001 to 08/02/2003 | unknown | BP6P ⚑ | NB2 1.8 automatic | CA, AE [SELLER] |
| 2001 | France | 1.8 SP trim | NB8C | 1.8 VVT, 146 PS | unknown | from 2001, end unknown | unknown | BP7P / BP7N | NB2 1.8 | AE [SELLER] |
| 2002 | Europe incl. UK | Standard 1.6 | NB6C | 1.6, 110 PS | 5-speed | 12/2000 to 08/2005 (Germany) | unknown | B6MU / B6MV | NB2 1.6 | BD, TWW [SELLER] |
| 2002 | Europe incl. UK | Standard 1.8 (UK 1.8i and 1.8 Sport) | NB8C | 1.8 VVT, 146 PS | 5-speed; 6-speed on UK Sport | 12/2000 to 08/2005 (Germany) | unknown | BP7P / BP7N | NB2 1.8 | BD, TWW, AD, RB [SELLER] |
| 2002 | UK | 1.8 automatic | NB8C | 1.8 VVT, 139 PS | 4-speed auto | 2001 to 2002 or 2003 | about 100, or about 350 (two owners disagree) | BP6P ⚑ | NB2 1.8 automatic | mx5oc 140160, 61372 ⚑ [FORUM] |
| 2002 | UK | Phoenix | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | from 03/2002 | 1,200 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | TWW [SELLER] |
| 2002 | UK | Arizona | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 06/2002 to 11/2002 | 1,000 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | TWW [SELLER] |
| 2002 | UK | Trilogy | NB8C | 1.8 VVT, 146 PS | unknown | 2002 | 333 | BP7P / BP7N | NB2 1.8 | Mazda UK, TWW [SELLER] |
| 2002 | UK | Montana | NB8C | 1.8 VVT, 146 PS | unknown | from 10/2002 | 500 | BP7P / BP7N | NB2 1.8 | TWW [SELLER] |
| 2002 | Germany | 1.9 Automatik, All Season Automatik | NB8C | 1.8 VVT, 139 PS | 4-speed auto | dates unknown; placed by the French dates | unknown | BP6P ⚑ | NB2 1.8 automatic | BD [SELLER] |
| 2002 | Germany | Phoenix | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | from 04/2002 | 2,500 (HH) or 2,200 (AB, snippet only) | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | HH [FORUM]; AB, BD [SELLER] |
| 2002 | Germany | Sunracer | unknown | unknown | unknown | 2002 | 500 | unknown | NB2 (engine unknown) | HH [FORUM] |
| 2002 | Germany | Trilogy | unknown | unknown | unknown | 2002 | 333 | unknown | NB2 (engine unknown) | HH [FORUM] |
| 2002 | Germany | Memories II | unknown | unknown | unknown | 2002 | 1,500 | unknown | NB2 (engine unknown) | HH [FORUM] |
| 2002 | Germany | Unplugged | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2002 | 2,200 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | HH [FORUM]; BD [SELLER] |
| 2002 | France | 1.8 automatic | NB8C | 1.8 VVT, 139 PS | 4-speed auto | 11/04/2001 to 08/02/2003 | unknown | BP6P ⚑ | NB2 1.8 automatic | CA, AE [SELLER] |
| 2002 | France | Phoenix (MT says both engines) | NB6C | 1.6, 110 PS | unknown | from 04/2002 | 125 (AS), 123 (AE) | B6MU / B6MV | NB2 1.6 | AS, AE, MT [SELLER] |
| 2002 | Italy | Phoenix | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | 5-speed | 2002 | unknown | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | RC [SELLER] |
| 2002 | Italy | Starry Blue | NB6C | 1.6, 110 PS | unknown | from 03/2002, a few months | about 300 worldwide, not certain | B6MU / B6MV | NB2 1.6 | RC [SELLER] |
| 2003 | Europe incl. UK | Standard 1.6 | NB6C | 1.6, 110 PS | 5-speed | 12/2000 to 08/2005 (Germany) | unknown | B6MU / B6MV | NB2 1.6 | BD, TWW [SELLER] |
| 2003 | Europe incl. UK | Standard 1.8 (UK 1.8i and 1.8 Sport) | NB8C | 1.8 VVT, 146 PS | 5-speed; 6-speed on UK Sport | 12/2000 to 08/2005 (Germany) | unknown | BP7P / BP7N | NB2 1.8 | BD, TWW, AD, RB [SELLER] |
| 2003 | UK | 1.8 automatic | NB8C | 1.8 VVT, 139 PS | 4-speed auto | 2001 to 2002 or 2003 | about 100, or about 350 (two owners disagree) | BP6P ⚑ | NB2 1.8 automatic | mx5oc 140160, 61372 ⚑ [FORUM] |
| 2003 | UK | Nevada | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 02/2003 to 03/2003 | 2,050 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | TWW [SELLER] |
| 2003 | UK | Indiana | NB8C | 1.8 VVT, 146 PS | unknown | 2003 | 250 | BP7P / BP7N | NB2 1.8 | TWW [SELLER] |
| 2003 | UK | Angels | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | 5-speed | 2003 | 500 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | TWW [SELLER] |
| 2003 | Germany | 1.9 Automatik, All Season Automatik | NB8C | 1.8 VVT, 139 PS | 4-speed auto | dates unknown; placed by the French dates | unknown | BP6P ⚑ | NB2 1.8 automatic | BD [SELLER] |
| 2003 | Germany | Silver Blues | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | from 03/2003 | 2,500 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | HH [FORUM]; AB, BD [SELLER] |
| 2003 | France | 1.8 automatic | NB8C | 1.8 VVT, 139 PS | 4-speed auto | 11/04/2001 to 08/02/2003 | unknown | BP6P ⚑ | NB2 1.8 automatic | CA, AE [SELLER] |
| 2003 | France | Red Passion, Green Passion | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2003 | not numbered | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | AS, AE [SELLER] |
| 2003 | France | Black Passion (replaced Red Passion) | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | late 2003 | unknown | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | AS, AE [SELLER] |
| 2003 | France | Etna | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 12/2003 (AS) or 2004 (AE); MT says 2003 to 2005 | 200 (AS, AE) or 250 (MT) | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | AS, AE, MT [SELLER] |
| 2003 | Italy | Collection 2003: Naked | unknown | unknown | unknown | 2003 | 1,200 for all seven together | unknown | NB2 (engine unknown) | MB [SELLER] |
| 2003 | Italy | Collection 2003: Rainbow | unknown | unknown | unknown | 2003 | 1,200 for all seven together | unknown | NB2 (engine unknown) | MB [SELLER] |
| 2003 | Italy | Collection 2003: Roma | unknown | unknown | unknown | 2003 | 110 | unknown | NB2 (engine unknown) | RC, MB [SELLER] |
| 2003 | Italy | Collection 2003: Challenge | NB8C | 1.8 VVT, 146 PS | 6-speed | 2003 | 50 | BP7P / BP7N | NB2 1.8 | RC, MB [SELLER] |
| 2003 | Italy | Collection 2003: Twins (= Silver Blues) | unknown | unknown | unknown | 2003 | 250 | unknown | NB2 (engine unknown) | RC, MB [SELLER] |
| 2003 | Italy | Collection 2003: Trilogy | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2003 | 333 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | RC, MB [SELLER] |
| 2003 | Italy | Collection 2003: The Bridge | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2003 | 120 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | mx5passionroma.it [FORUM]; RC, MB [SELLER] |
| 2003 | Italy | Missoni (charity one-off) | unknown | unknown | unknown | 2003 | 1 | unknown | NB2 (engine unknown) | RC [SELLER] |
| 2003 | Switzerland | Kompressor (Bemani supercharger) | NB8C | 1.8 supercharged, 204 PS | 6-speed | 2003 | unknown | unknown | unknown; base car NB2 1.8 | RB [SELLER] |
| 2004 | Europe incl. UK | Standard 1.6 | NB6C | 1.6, 110 PS | 5-speed | 12/2000 to 08/2005 (Germany) | unknown | B6NB / B6NA | NB2 1.6 | BD, TWW [SELLER] |
| 2004 | Europe incl. UK | Standard 1.8 (UK 1.8i and 1.8 Sport) | NB8C | 1.8 VVT, 146 PS | 5-speed; 6-speed on UK Sport | 12/2000 to 08/2005 (Germany) | unknown | BP7P / BP7N | NB2 1.8 | BD, TWW, AD, RB [SELLER] |
| 2004 | UK | Euphonic | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | 5-speed | 2004 | 2,000 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | TWW [SELLER] |
| 2004 | UK | Arctic | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2004 | 2,000 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | TWW [SELLER] |
| 2004 | France | Etna | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 12/2003 (AS) or 2004 (AE); MT says 2003 to 2005 | 200 (AS, AE) or 250 (MT) | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | AS, AE, MT [SELLER] |
| 2004 | Italy | Collection 2004: Vanity | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2004 | 1,000 for all six together | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | MB [SELLER]; range engines, not confirmed per edition |
| 2004 | Italy | Collection 2004: Unplugged | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2004 | 1,000 for all six together | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | MB [SELLER]; range engines, not confirmed per edition |
| 2004 | Italy | Collection 2004: Trilogy | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2004 | 1,000 for all six together | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | MB [SELLER]; range engines, not confirmed per edition |
| 2004 | Italy | Collection 2004: Murphy&Nye | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2004 | 1,000 for all six together | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | MB, RC [SELLER]; range engines, not confirmed per edition |
| 2004 | Italy | Collection 2004: Milestone | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2004 | 1,000 for all six together | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | MB [SELLER]; range engines, not confirmed per edition |
| 2004 | Italy | Collection 2004: Backstage | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 2004 | 1,000 for all six together | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | MB, RC [SELLER]; range engines, not confirmed per edition |
| 2005 | Europe incl. UK | Standard 1.6 | NB6C | 1.6, 110 PS | 5-speed | 12/2000 to 08/2005 (Germany) | unknown | B6NB / B6NA | NB2 1.6 | BD, TWW [SELLER] |
| 2005 | Europe incl. UK | Standard 1.8 (UK 1.8i and 1.8 Sport) | NB8C | 1.8 VVT, 146 PS | 5-speed; 6-speed on UK Sport | 12/2000 to 08/2005 (Germany) | unknown | BP7P / BP7N | NB2 1.8 | BD, TWW, AD, RB [SELLER] |
| 2005 | UK | Icon (second) | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | 5-speed | 2005 | 1,563 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | TWW [SELLER] |
| 2005 | Germany | Impuls | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | 5-speed | 2005 | 1,500 | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | HH [FORUM]; RB, BD [SELLER] |
| 2005 | Germany | Youngster | unknown | unknown | unknown | 2005 | 240 | unknown | NB2 (engine unknown) | HH [FORUM] |
| 2005 | France | Etna | NB6C / NB8C | 1.6, 110 PS or 1.8, 146 PS | unknown | 12/2003 (AS) or 2004 (AE); MT says 2003 to 2005 | 200 (AS, AE) or 250 (MT) | B6MU / B6MV; BP7P / BP7N | NB2 1.6 or NB2 1.8 | AS, AE, MT [SELLER] |

Notes on the list:
- **Italy 2003:** Motorbox says no standard MX-5 was sold that year, only the Collection cars. The "Europe" rows for 2003 therefore may not apply there.
- **Trilogy, 333 cars:** the same number is given for the UK, Germany and Italy. Whether that is 333 each or shared is unknown.
- **6-speed before the facelift:** T W White says only the 10th Anniversary had it, yet lists a 6-speed on the 2000 Icon.
- **Memories:** Mecatechnic says it was sold "regularly" from 1999 to 2005; the Hamburg club lists only 2001 and 2002.
- **Berkeley (UK, 1998, 400 cars)** is a Mk1, so it belongs to the NA slice.
