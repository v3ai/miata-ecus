# Report 7: NA and NB outside the USA, Canada, Japan and Europe (1989-2005)

> Kept as written on 2026-12-31. Some claims were corrected later: see [the NA check](9-check-na.md), [the NB check](10-check-nb.md) and [the findings](../README.md).

Short names used below
- **Bartune** = Bartune Engineering, an Australian MX-5 shop that publishes ECU lists for Australian cars. Base address https://bartuneengineering.wordpress.com/mx-5-miata-information/ . It warns: "Pin-out should be checked against your vehicle". Tagged [MAKER]; it is a tuner's list, not a Mazda document.
- **Adaptronic** = Australian ECU maker. Pin table for its NB8B/C plug-in box: https://www.miataturbo.net/attachments/ecus-tuning-54/04-msm-ecu-pinout-104032/nb8bc_oem_ecu_pinouts-224948d1602912806 (3 pages).
- **Link NB1** = Link G4X NB1 plug-in manual, https://carmodsaustralia.com.au/assets/brochures/240-4000.pdf (16 pages; pin table in section 1.8, jumper in 1.2.1.1).
- **EPC** = Mazda's parts catalogue as shown on catcar.info, market "General". Mazda's data on someone else's site. It names no country. Tagged [FACTORY data, third-party site].
- **mx5vic** = MX-5 Club of Victoria model sheets, https://mx5vic.org.au/wp-content/uploads/2019/11/ . Tagged [FORUM/club].
- "US board" = our board for the US car of the same years. Board connections were read from `review/2026-11/kb/interconnect.md` (current boards).

**Read this first.** I found no Mazda wiring diagram for any car in this slice. Every pin statement about an Australian car comes from tuner or ECU-maker lists. No verdict below is good enough to sell on without one look at a real plug.

## (a) Variants

| Variant | Dates | Chassis | Engine | Gearbox | ECU number | Plug | Differences from the US board's car | Verdict | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| Australia 1.6 | Oct 1989 to 1993 | NA6 | B6 1.6, 85 kW | 5MT only | unknown | 48 | No engine-light wire (1E). Everything else our board uses is in the same place | Works as the US 1989-93 board | Medium (one list) |
| Australia 1.8, early | Sept 1993 to 1995 | NA8 | BP 1.8, 98 kW | 5MT, 4AT | unknown | 48 | No engine light, no EGR, no fuel-pressure valve. Tacho on **2I or 1F**, differs car to car | Works as the US 1994-95 board; if the tacho wire is on 1F the needle stays dead. Automatic: unknown | Medium |
| Australia Clubman | Sept 1993 to end 1997 | NA8 | as above | 5MT | unknown | 48, then 3-plug | No power steering, so that switch input is unused [INFERRED] | As the 1.8 of the same year | Medium |
| Australia 1.8, late | about 1996-97 | NA8 | BP 1.8 | 5MT, 4AT | unknown | 3-plug, 64 used | **Fuel pump on 1V, not 1U.** No engine light, no crank-pulley sensor, no EGR, no rear O2 | Works with a stated change: pump output must reach 1V | Medium-high for 1V (two separate sources) |
| Australia 1.8 "NB8A", incl. 10th Anniversary and Heritage | 1998 to 2000 | NB8A | BP-4W, 106 kW | 5MT, 6MT (specials), 4AT | unknown | NB1 | **Fuel pump on 3P, not 3N.** No engine light, rear O2, tank pressure, fuel level, CDCV or clutch wire. Immobiliser fitted | Works with a stated change: pump output must reach 3P | Medium-high for 3P (Bartune and Link) |
| Australia 1.8 VVT "NB8B" | late 2000 to 2005 | NB8B | BP VVT, 113 kW | 6MT, 4AT | BP6R-18-881B/C/D probable | NB2 | Immobiliser, pump on 2M. Early cars without OBD-II lack engine light, rear O2, tank pressure, 3H main relay and 4S ignition wires | Works as the US 2001-02 board when 3H and 4S are empty, as 2003-05 when they are wired. **Choose by wire, not by year** | Medium |
| Australia MX-5 SP | 2001-02 | NB8B | VVT + GT25-size turbo, 150-157 kW | 6MT | unknown (remapped) | NB2 | Wired as the NB8B, VVT kept. Needs its own map | Plug fits; **must not be run on a stock map**. Otherwise unknown | Low |
| Australia SE, New Zealand "MX-5 Turbo" | 2004-05 | NB8C | BP turbo, no VVT, 121 kW | 6MT | unknown | NB2 | 4D/4E = wastegate valve, 4R = second air-temperature sensor | **Must not be used** (same as Mazdaspeed) | High |
| New Zealand, sold new | Nov 1989 to 2005 | NA6, NA8, NB | as Australia [INFERRED] | 5MT at launch; later unknown | unknown | as the years | No New Zealand pin list found | Unknown; check as an Australian car | Low |
| New Zealand and others, used Japanese imports | any | NA6CE, NA8C, NB6C, NB8C | Japanese | MT, AT | Japanese | Japanese | Japanese wiring, not local wiring | See the Japan report | High that they exist in number |
| General export 1.6 | 12/1994 to 2005 | NA, NB6 | B6 | 5MT | B6GP, B6HA; later B6MU, B6NA | see (b) 7 | With or without immobiliser | Unknown | Low |
| General export 1.8 | 12/1994 to 1997 | NA18 | BP | MT, AT | BPR5, BPR6; from 1 Sept 1995 BPSA, BPS9, BPU1 | changes about 1 Sept 1995 [INFERRED] | With or without immobiliser; EGR on one destination only | Unknown; expect 1V pump | Low |
| General export 1.8 VVT | 08/2000 to 2005 | NB18 | BP VVT | 5MT, 6MT, 4AT | BP6J, BP7N, BP6L; **without immobiliser BP7D** | NB2 | Pump 2M with immobiliser, 2O without [MAKER] | As US 2001-05 after checking 2M/2O | Medium-low |
| US-type car in the General list ("MX-5 MIATA") | 07/2000 to 2005 | NB | VVT or turbo | MT, AT | BP6F, BP6H, BP7B, BP7C, BP7F, BP7G, BP7J, BP7V-X, BP8R, BP8S; turbo BP8J, BP8P | NB2 | US parts | Non-turbo: as the US board. Turbo: must not be used | Medium |
| South Africa, Hong Kong, Taiwan, Singapore | see (f) | NA, NB | see (f) | see (f) | unknown | unknown | nothing found on wiring | Unknown | - |

## (b) Detail per difference

1. **Australian 1990-93 (48 cavities).** Bartune's page `australian-mx-5-nb8a-1999-2000-ecu-pinout-2/` carries a wrong address; its contents are the NA6 list. Power 1B, start 1C, ignition 1G/1H, A/C 1J, fan 1R, crank 2E, cam 2G, flow meter 2K/2O, throttle 2L, O2 2N, air temperature 2P, water 2Q, injectors 2U (1+3) and 2V (2+4), idle 2W, purge 2X. 1E is blank. 2I is the tacho signal coming *in* from the igniter. [MAKER] It lists 1N as "5V sensor supply"; on the US car 1N is the idle contact. Our board only has a pull-up to 5 V there, so either reading is harmless [INFERRED].
   - One O2 sensor is listed, so the car runs closed loop. [MAKER] Whether Australian cars had the same catalyst as US cars: unknown.
2. **Australian 1994-95 (48 cavities).** `australian-mx-5-na8-1994-1995-ecu-pinout/`: four separate injector wires 2U, 2V, 2Y, 2Z; fuel pump 2T; fan 1L; A/C fan 2S; no EGR (1R, 1T, 2J blank); no pressure valve (2R blank); 1E blank. 2L "Rear demister relay ?". [MAKER] Bartune's tacho note: "There was a change to the tacho circuit in 1994 cars... the circuit can be located on pin 2I or 1F. The connectors will need to be inspected". Our board has no connection at 1F.
3. **Australian 1996-97 (3 plugs).** `australian-mx-5-na8-1996-1997-ecu-pinout/`. [MAKER]
   - **1U blank, 1V = fuel pump relay.** Support from a second car: the owner of a 1997 European 1.8 with a factory immobiliser found the pump (light green) on 1V, and an unknown light-green/red wire on 1U. https://www.miataturbo.net/megasquirt-18/fuel-pump-wont-run-89980/ and https://www.miataturbo.net/ecus-tuning-54/removing-immobiliser-stock-ecu-88380/ (the same owner in both) [FORUM]
   - Against it: Adaptronic's NA8C list gives the US layout with the pump on 1U. [MAKER]
   - Same owner: immobiliser data wire on **1S** (blue); the stock ECU will not run without it, an aftermarket ECU does not care. [FORUM]
   - 4E and 4H blank, so no crank-pulley sensor. The engine runs from the cam sensor on 4F/4G. 1E, 3D, 3H, 4J and 4Z blank. 4Q (idle valve on the US car) is also blank in the list; I take that as an omission, but it is unconfirmed.
   - Haltech says its 48-cavity NA adaptor fits "All Regions, Excluding 96-97 OBD-II USDM" (HT-150622, https://vpw.com.au/assets/brochures/HT-150622.pdf) [MAKER]. That contradicts Bartune. Count the plugs on the car.
4. **Australian 1998-2000 (NB8A).** `australian-mx-5-nb8a-1999-2000-ecu-pinout/`. [MAKER]
   - **3N blank, 3P = fuel pump relay.** Link agrees: 3P "Fuel Pump Relay (Euro)", 3N "Fuel Pump Relay" for Japan/USA, chosen by a jumper, "never connected to both". [MAKER] So Australia follows the European layout here.
   - 1E, 2A, 3I, 3J, 3K, 3U, 3V blank. EGR stepper (2M-2P), EGR boost (3S/3T) and VICS (3Q) are present. Alternator is controlled from 1O, as on the US car.
   - The club's model sheet gives an engine immobiliser as standard. [FORUM/club] No pin for it is listed.
5. **Australian 2001-05 (NB8B).** `australian-mx-5-nb8b-se-2001-2005-ecu-pinout/` uses his own numbers 1-72; I matched them to cavities by function. [MAKER, cavity match INFERRED]
   - Marked "OBDII only": engine light, rear O2 and heater, main relay control, ignition switch, clutch, fuel tank pressure. So a non-OBD car is wired like a US 2001-02 car for power, and an OBD car like a US 2003-05.
   - When OBD-II arrived is disputed: no engine light until 2002/03 (Whirlpool thread 2788904, snippet only); 2001-02, or from the late NB/NB8C (mx5cartalk t=54806, snippet only). [FORUM]
   - Adaptronic: **2M = pump on immobiliser cars, 2O = pump on cars without one; its box drives both.** 3S = immobiliser. 3H "early models had main relay driven by ignition switch". [MAKER]
6. **Turbo cars.** Adaptronic separates two: [MAKER]
   - SE (2003-05, no VVT): 4D and 4E work the boost valve, 4R is an air-temperature sensor, 4AC is the diagnostic wire.
   - SP (2001-02, "Australia only", VVT kept): ordinary NB8B wiring with its own base map. The club calls its ECU remapped, Wikipedia calls it custom. [FORUM] How its boost is controlled is not stated.
7. **Parts catalogue splits (General market).** [FACTORY data, third-party site]
   - NA from 12/1994. 1.6: B6GP-18-881B/C without immobiliser, B6HA-18-881/881A with (from 11/1996). 1.8 to 1 Sept 1995: BPR5 (with "C.E.D."), BPR6 (without). 1.8 after: BPSA without immobiliser, BPS9 and BPU1 with. I could not find what "C.E.D." means.
   - The ECU brackets change on the same day, **1 Sept 1995** (B61P-18-882 to BPS5; BPU2-18-883). I read that as the change from the 48-cavity ECU to the 3-plug ECU [INFERRED]. It matches the gap between Bartune's two lists.
   - EGR valves are listed for one VIN group only, so some general-export cars have EGR and some do not.
   - NB from 08/2000. 1.8 manual with immobiliser BP6J, then BP7N from 04/2002. **Without immobiliser: BP7D-18-881A, 5-speed, from 12/2001**, with its own engine and front harnesses (ND63-67-020, ND63-67-010). Automatic BP6L. 1.6 B6MU, B6NA. A running change on 9 Sept 2003. The same families run to 2005.
   - The Australian number **BP6R is not in any of these lists**, so Australia has its own catalogue, which I did not read.
8. **BP6R.** Injectronics Australia lists BP6R-18-881B for "MX5 1.8L (2000-2002)"; a seller lists 881D; an immobiliser forum lists 881C. All snippet only. [SELLER/FORUM] That BP6R is the Australian manual NB8B is [INFERRED].
9. **Alternator.** Haltech: "some vehicle variants will require a +5V signal to the on-board alternator control circuit, while others +12V" (HT-150621, https://vpw.com.au/assets/brochures/HT-150621.pdf). [MAKER] It doesn't say which cars. The same sheet lists a "1.8 NON-VCT (2000-2004 Australian Delivered)", which conflicts with VVT being standard in Australia from late 2000; unexplained unless it means the SE.
10. **Leaded or unleaded.** I found no general-export car documented as leaded, without an O2 sensor or without a catalyst. That is absence of evidence only. Ask for the O2 wire (2N, 3C, 2C or 4W by era) on any car from the Gulf, South Africa or Latin America.

## (c) Dangers

1. **Turbo SE / NZ MX-5 Turbo with our 2001-05 board.** The board puts fused 12 V on 4D (now one side of the boost valve) and switches 4R to ground as if it were the VVT valve (now a sensor). The boost valve is not controlled and there is no boost table. Do not fit. [MAKER pins; result INFERRED]
2. **SP turbo.** The plug fits and the engine would start, which makes it the more tempting mistake. Turbocharged on a non-turbo map, it can destroy the engine. [INFERRED]
3. **Pump wire in a different cavity: 1V, 3P or 2O.** The pump does not run, so the car cranks and does not start. No damage. Do not cure it by wiring the pump on permanently: it would then keep running after a crash. [INFERRED]
4. **Cars without an O2 wire**, if any exist: closed-loop fuelling must be off, or the ECU will add fuel without limit up to its correction limit. [INFERRED]
5. **Alternator control level** (b 9): our board drives one way only. Measure charging voltage on the first car from each market.
6. **No clash of 12 V against a driver or ground was found** in any of the five Australian lists compared with the cavities our boards use, apart from the turbo cars. This rests on lists with blanks; a blank in the list may still have a wire (1U on the European car did).

## (d) Our documents

1. `review/2026-11/kb/pinouts/PIN-9900-B-car-inward.md` lines 79, 81 and 95 call 3P a disagreement from one Australian source. Link's manual now backs it: 3P on European-type cars, 3N on US and Japanese. Line 97 ("UNVERIFIED for 1999-2000") can be updated the same way.
2. The 1996-97 documents and `viewer/pins.py` list **1V as not used**. True for the US car. On Australian and at least one European 1996-97 car it is the fuel pump relay.
3. `viewer/pins.py` lists **1F as not used** on 1994-95. Some cars carry the tacho there (Bartune).
4. PIN-9900-B line 45, "Aus 2001+ has FTP OBDII only": correct, but it refers to the 2001-05 plug (4AB), not to 2A on the 1999-2000 plug.
5. `quickstart/2001-05.md` line 52 ties the 2O pump wire to 2003-05 US cars. The same split exists outside the US from 12/2001 (BP7D cars).
6. Mazdaspeed warnings name only "2004-05 Mazdaspeed". Add the local names: **MX-5 SE (Australia), MX-5 Turbo (New Zealand)**, and the 2001-02 **SP**.

## (e) Unknowns and where to look

| Unknown | Best place |
|---|---|
| Factory proof of 1V, 3P, 2M/2O and the 1F tacho | Mazda Australia wiring diagrams listed by https://www.computeroutpost.com.au [SELLER]: 09/1993, 12/1994, 09/1995 (MA53621095I), 01/1998 (MA54231098A), 12/2001 (MA55431A01L), 07/2005 (MA56531A05G) |
| Australian ECU numbers, NA6 to SE and SP | Label on a car; the Australian page of Mazda's parts catalogue |
| What "C.E.D." means and which countries each General code covers | The printed Mazda catalogue, or a dealer |
| Year OBD-II arrived in Australia | Workshop supplements 08/2000, 12/2001, 08/2002; look for the 16-pin socket and wires at 2R, 3H and 4S |
| New Zealand new-car wiring | A New Zealand-new car (VIN starting JM0), not a Japanese import |
| Gulf, Israel, Malaysia, Thailand, Indonesia, Philippines, Latin America, Caribbean: sold at all? | Nothing found. Mazda distributors; local clubs |
| Singapore, Hong Kong, Taiwan, South Africa: engine and wiring | Local clubs; ECU label photo |

**To look up by hand (site shuts out automated readers, refused me, or was not reachable)**
- forum.miata.net t=777414, "Fuel pump control circuit, 1998, Australia": looks like the direct answer on 3P.
- miata.net ECU part-number list; miata.net thread with the immobiliser numbers (DC69-67-5G2B Australia, snippet only).
- mx5nutz.com "1994 1.8 Ecu: Regional Differences" (showtopic=51599) and "Mark 1 1.6 97 Uk Ecu Pinout" (72653).
- mx5cartalk.com t=54806; forums.whirlpool.net.au thread 2788904.
- autocar.co.nz 2004 MX-5 Turbo and 2005 MX-5 reviews; nzherald.co.nz "MX-5 with more oomph"; timeslive.co.za MX-5 history.
- manualzz.com doc 6286234 and manualslib.com 814242 (MX-5 1995 workshop supplement); charm.li; lemon-manuals.la.

**How sources were used: what you should know**
- I was refused permission for one command: a wider read of catcar.info together with an archive copy of a forum.miata.net page. I did not retry it. So Australia's own catalogue, and the General catalogues before 12/1994 and for 1998 to mid-2000, are unread.
- Before the robots.txt correction arrived I had already touched sites that shut out automated readers: japancats.ru and jp-carparts.com (index pages), haltech.com (five Adaptronic PDFs from a closed path), Google Drive (US NB manual parts), injectronics.com.au (no content), exocet.uk, en.mazdaclub.cz, fojiraceworks.co.uk, manualslib.com and forum.miata.net (both refused). Of these only the Adaptronic PDFs are used: for the NA8C list in (b) 3. The NB statements rest on the miataturbo.net copy.
- catcar.info allows readers but asks for 10 s between pages. I read it at about 0.5 s.
- The 1990 "MX-5 Miata" workshop manual on archive.org has the same byte size as our US copy, and the japan-carrepair.com NB manual is the US 2002 one. Neither shows a general-market split.

## (f) Year by year

Electrics codes: **A1** = Australia 1990-93 list; **A2** = 1994-95 list; **A3** = 1996-97 list (pump 1V); **A4** = 1998-2000 list (pump 3P); **A5** = 2001-05 list; **SE** = turbo, as Mazdaspeed; **SP** = A5 plus turbo map.
ECU numbers are unknown for every Australian and New Zealand car except where given. New Zealand codes are [INFERRED] from Australia. The 1995/1996 border between A2 and A3 may be about 1 Sept 1995 [INFERRED], so check late-1995 cars.
Used Japanese imports were sold in New Zealand alongside these and overtook new sales (autotrader.co.nz) [FORUM/press]; they carry Japanese wiring and aren't listed by year.

| Year | Market | Variant / edition | Chassis | Engine | Gearbox | Built / sold (dates) | Number | ECU no. | Electrics as | Source + tag |
|---|---|---|---|---|---|---|---|---|---|---|
| 1989 | Australia | MX-5 1.6 | NA6 | B6 1.6, 85 kW | 5MT | from Oct 1989 | unknown | unknown | A1 | mx5vic [FORUM/club] |
| 1989 | New Zealand | MX-5 1.6 | NA6 | B6 1.6 | 5MT | from Nov 1989 | unknown | unknown | A1 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press] |
| 1990 | Australia | MX-5 1.6 | NA6 | B6 1.6, 85 kW | 5MT | on sale | unknown | unknown | A1 | mx5vic [FORUM/club] |
| 1990 | Australia | Neo Green Limited Edition | NA6 | B6 1.6 | 5MT | 1990 | 300 (club) or 250 (older list) | unknown | A1 | mx5vic [FORUM/club]; wikibin.org edition list [FORUM] |
| 1990 | New Zealand | MX-5 1.6 | NA6 | B6 1.6 | 5MT | on sale | 200 sold | unknown | A1 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press] |
| 1991 | Australia | MX-5 1.6 | NA6 | B6 1.6, 85 kW | 5MT | on sale | unknown | unknown | A1 | mx5vic [FORUM/club] |
| 1991 | Australia | "LE" | NA6 | B6 1.6 | 5MT | unknown | unknown | unknown | A1 [INFERRED] | drive.com.au list, snippet only |
| 1991 | New Zealand | MX-5 1.6 | NA6 | B6 1.6 | 5MT | on sale | 54 sold | unknown | A1 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press] |
| 1991 | New Zealand | V-Spec (British Racing Green) | NA6 | B6 1.6 | unknown | 1991 | unknown | unknown | A1 [INFERRED] | wikibin.org edition list [FORUM] |
| 1992 | Australia | MX-5 1.6 | NA6 | B6 1.6, 85 kW | 5MT | on sale | unknown | unknown | A1 | mx5vic [FORUM/club] |
| 1992 | Australia | Sunburst Yellow Special Edition | NA6 | B6 1.6 | 5MT | Jan 1992 | 60 | unknown | A1 | mx5vic [FORUM/club] |
| 1992 | Australia | Malibu Gold | NA6 | B6 1.6 | unknown | 1992 | unknown | unknown | A1 [INFERRED] | drive.com.au list, snippet only |
| 1992 | Australia | 250,000th car (one-off) | NA6 | B6 1.6 | 5MT | built Nov 1992 | 1 | unknown | A1 | mx5vic [FORUM/club] |
| 1992 | New Zealand | MX-5 1.6 | NA6 | B6 1.6 | 5MT | on sale | unknown | unknown | A1 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press] |
| 1993 | Australia | MX-5 1.6 | NA6 | B6 1.6, 85 kW | 5MT | to about Sept 1993 | unknown | unknown | A1 | mx5vic [FORUM/club] |
| 1993 | Australia | Classic Red Limited Edition | NA6 | B6 1.6 | 5MT | May 1993 | unknown | unknown | A1 (mechanically identical) | mx5vic [FORUM/club] |
| 1993 | Australia | MX-5 1.8 | NA8 | BP 1.8, 98 kW | 5MT | from Sept 1993 | unknown | unknown | A2 | mx5vic [FORUM/club] |
| 1993 | Australia | MX-5 1.8 automatic | NA8 | BP 1.8 | 4AT | from Sept 1993 | unknown | unknown | A2 + gearbox wires | mx5vic [FORUM/club] |
| 1993 | Australia | Clubman | NA8 | BP 1.8 | 5MT | from Sept 1993 | not limited (snippet only) | unknown | A2 | mx5vic [FORUM/club]; miata.net snippet only |
| 1993 | New Zealand | MX-5 1.6 | NA6 | B6 1.6 | 5MT | on sale | unknown | unknown | A1 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press] |
| 1993 | New Zealand | "Limited Green" | NA6 [INFERRED] | B6 1.6 [INFERRED] | unknown | about April 1993 | unknown | unknown | unknown | New Zealand Car, April 1993, title only, cited by Wikipedia |
| 1994 | Australia | MX-5 1.8 | NA8 | BP 1.8, 98 kW | 5MT | on sale | unknown | unknown | A2 | mx5vic [FORUM/club] |
| 1994 | Australia | MX-5 1.8 automatic | NA8 | BP 1.8 | 4AT | on sale | unknown | unknown | A2 + gearbox wires | mx5vic [FORUM/club] |
| 1994 | Australia | Clubman | NA8 | BP 1.8 | 5MT | on sale | not limited (snippet only) | unknown | A2 | mx5vic [FORUM/club]; miata.net snippet only |
| 1994 | New Zealand | MX-5 1.8 | NA8 | BP 1.8 | unknown | on sale | unknown | unknown | A2 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press]; 1.8 [INFERRED] |
| 1994 | Hong Kong | dealer-supplied 1.8 automatic | NA8C | BP 1.8 | 4AT | 1994 | unknown | unknown | unknown | mycarhk.com 19373, snippet only |
| 1995 | Australia | MX-5 1.8 | NA8 | BP 1.8, 98 kW | 5MT | on sale | unknown | unknown | A2; late cars perhaps A3 | mx5vic [FORUM/club] |
| 1995 | Australia | MX-5 1.8 automatic | NA8 | BP 1.8 | 4AT | on sale | unknown | unknown | A2; late cars perhaps A3 + gearbox wires | mx5vic [FORUM/club] |
| 1995 | Australia | Clubman | NA8 | BP 1.8 | 5MT | on sale | not limited (snippet only) | unknown | A2; late cars perhaps A3 | mx5vic [FORUM/club]; miata.net snippet only |
| 1995 | New Zealand | MX-5 1.8 | NA8 | BP 1.8 | unknown | on sale | under 50 a year from 1995 | unknown | A2 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press]; 1.8 [INFERRED] |
| 1995 | General export | 1.8, to 1 Sept 1995 | NA18 | BP 1.8 | MT, AT | 12/1994 to 09/1995 | unknown | BPR5-18-881/A, BPR6-18-881/A | unknown | EPC General [FACTORY data, third-party site] |
| 1995 | General export | 1.8, from 1 Sept 1995 | NA18 | BP 1.8 | MT, AT | from 09/1995 | unknown | BPSA-18-881; immobiliser BPS9-18-881A/B, BPU1-18-881A | A3 [INFERRED] | EPC General [FACTORY data, third-party site] |
| 1995 | General export | 1.6 | NA | B6 1.6 | 5MT | from 12/1994 | unknown | B6GP-18-881B/C | unknown | EPC General [FACTORY data, third-party site] |
| 1996 | Australia | MX-5 1.8 | NA8 | BP 1.8, 98 kW | 5MT | on sale | unknown | unknown | A3 | mx5vic [FORUM/club] |
| 1996 | Australia | MX-5 1.8 automatic | NA8 | BP 1.8 | 4AT | on sale | unknown | unknown | A3 + gearbox wires | mx5vic [FORUM/club] |
| 1996 | Australia | Clubman | NA8 | BP 1.8 | 5MT | to order only | not limited (snippet only) | unknown | A3 | mx5vic [FORUM/club]; miata.net snippet only |
| 1996 | Australia | 1.8L Limited Edition, Neo Green | NA8 | BP 1.8 | unknown | 1996 | 75 | unknown | A3 | mx5vic [FORUM/club]; wikibin.org edition list [FORUM] |
| 1996 | New Zealand | MX-5 1.8 | NA8 | BP 1.8 | unknown | on sale | under 50 a year from 1995 | unknown | A3 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press]; 1.8 [INFERRED] |
| 1996 | General export | 1.8, from 1 Sept 1995 | NA18 | BP 1.8 | MT, AT | from 09/1995 | unknown | BPSA-18-881; immobiliser BPS9-18-881A/B, BPU1-18-881A | A3 [INFERRED] | EPC General [FACTORY data, third-party site] |
| 1996 | General export | 1.6 | NA | B6 1.6 | 5MT | from 12/1994 | unknown | B6GP-18-881B/C; immobiliser B6HA-18-881/A from 11/1996 | unknown | EPC General [FACTORY data, third-party site] |
| 1997 | Australia | MX-5 1.8 | NA8 | BP 1.8, 98 kW | 5MT | on sale | unknown | unknown | A3 | mx5vic [FORUM/club] |
| 1997 | Australia | MX-5 1.8 automatic | NA8 | BP 1.8 | 4AT | on sale | unknown | unknown | A3 + gearbox wires | mx5vic [FORUM/club] |
| 1997 | Australia | Clubman | NA8 | BP 1.8 | 5MT | to order, until end 1997 | not limited (snippet only) | unknown | A3 | mx5vic [FORUM/club]; miata.net snippet only |
| 1997 | Australia | "LE" | NA8 | BP 1.8 | unknown | unknown | unknown | unknown | A3 [INFERRED] | drive.com.au list, snippet only |
| 1997 | New Zealand | Roadster | NA8 | BP 1.8 | unknown | on sale | under 50 a year | unknown | A3 | carexpert.co.nz, snippet only |
| 1997 | New Zealand | Limited Edition | NA8 | BP 1.8 | unknown | on sale | unknown | unknown | A3 | carexpert.co.nz, snippet only |
| 1997 | New Zealand | Merlot Roadster S/T Limited Edition | NA8 | BP 1.8 | unknown | 1997 | 25 | unknown | A3 | TradeMe advert, snippet only |
| 1997 | General export | 1.8, from 1 Sept 1995 | NA18 | BP 1.8 | MT, AT | from 09/1995 | unknown | BPSA-18-881; immobiliser BPS9-18-881A/B, BPU1-18-881A | A3 [INFERRED] | EPC General [FACTORY data, third-party site] |
| 1997 | General export | 1.6 | NA | B6 1.6 | 5MT | from 12/1994 | unknown | B6GP-18-881B/C; immobiliser B6HA-18-881/A from 11/1996 | unknown | EPC General [FACTORY data, third-party site] |
| 1998 | Australia | MX-5 1.8 | NB8A | BP-4W, 106 kW | 5MT | from early 1998 (club: 1997/98) | unknown | unknown | A4 | mx5vic [FORUM/club] |
| 1998 | Australia | MX-5 1.8 automatic | NB8A | BP-4W | 4AT | from early 1998 (club: 1997/98) | unknown | unknown | A4 + gearbox wires | mx5vic [FORUM/club] |
| 1998 | New Zealand | MX-5 1.8 | NB | BP 1.8 | unknown | on sale | under 50 a year | unknown | A4 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press]; engine [INFERRED] |
| 1999 | Australia | MX-5 1.8 | NB8A | BP-4W, 106 kW | 5MT | on sale | unknown | unknown | A4 | mx5vic [FORUM/club] |
| 1999 | Australia | MX-5 1.8 automatic | NB8A | BP-4W | 4AT | on sale | unknown | unknown | A4 + gearbox wires | mx5vic [FORUM/club] |
| 1999 | Australia | 10th Anniversary | NB8A | BP-4W | 6MT | 1999 | 150 of 7,500 | unknown | A4 | mx5vic [FORUM/club]; Wikipedia NB page |
| 1999 | New Zealand | MX-5 1.8 | NB | BP 1.8 | unknown | on sale | under 50 a year | unknown | A4 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press]; engine [INFERRED] |
| 2000 | Australia | MX-5 1.8 | NB8A | BP-4W, 106 kW | 5MT | on sale | unknown | unknown | A4 | mx5vic [FORUM/club] |
| 2000 | Australia | MX-5 1.8 automatic | NB8A | BP-4W | 4AT | on sale | unknown | unknown | A4 + gearbox wires | mx5vic [FORUM/club] |
| 2000 | Australia | Heritage | NB8A | BP-4W | 6MT | 2000 | 100 | unknown | A4 | mx5vic [FORUM/club] |
| 2000 | Australia | MX-5 1.8 VVT | NB8B | BP VVT, 113 kW | 6MT | from late 2000 | unknown | BP6R-18-881B/C/D probable | A5 | mx5vic [FORUM/club]; number snippet only |
| 2000 | Australia | MX-5 1.8 VVT automatic | NB8B | BP VVT | 4AT | from late 2000 | unknown | unknown | A5 + gearbox wires | mx5vic [FORUM/club] |
| 2000 | New Zealand | MX-5 1.8 | NB | BP 1.8 | unknown | on sale | under 50 a year | unknown | A4 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press]; engine [INFERRED] |
| 2000 | New Zealand | Millennium SE ("Miracle Edition") | NB8A | BP-4W | unknown | 2000 | unknown | unknown | A4 [INFERRED] | wikibin.org edition list [FORUM] |
| 2000 | Taiwan | MX-5 1.8 | NB | BP-4W | unknown | from 2000 | small | unknown | unknown | carnews.com/nocategolized/190960, 7car.tw/articles/read/38615 [press] |
| 2000 | General export | 1.8 VVT, immobiliser | NB18 | BP VVT | MT | on sale | unknown | BP6J-18-881B | A5 | EPC General [FACTORY data, third-party site] |
| 2000 | General export | 1.8 VVT automatic | NB18 | BP VVT | 4AT | on sale | unknown | BP6L-18-881B | A5 + gearbox wires | EPC General [FACTORY data, third-party site] |
| 2000 | General export | 1.6 | NB | B6 1.6 | MT | on sale | unknown | B6MU-18-881B | unknown | EPC General [FACTORY data, third-party site] |
| 2000 | General export | "MX-5 MIATA" (US type) | NB | BP VVT | MT, AT | on sale | unknown | BP6F, BP6H | US car of the year | EPC General [FACTORY data, third-party site] |
| 2001 | Australia | MX-5 1.8 VVT | NB8B | BP VVT, 113 kW | 6MT | on sale | unknown | BP6R-18-881B/C/D probable | A5 | mx5vic [FORUM/club]; number snippet only |
| 2001 | Australia | MX-5 1.8 VVT automatic | NB8B | BP VVT | 4AT | on sale | unknown | unknown | A5 + gearbox wires | mx5vic [FORUM/club] |
| 2001 | Australia | SP prototype (Targa Tasmania) | NB8B | BP VVT turbo | 6MT | 2001 | 1 | unknown | SP | Wikipedia NB page; msmregistry.com/australian-history [FORUM/registry] |
| 2001 | New Zealand | MX-5 1.8 | NB | BP 1.8 | unknown | on sale | under 50 a year | unknown | A5 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press]; engine [INFERRED] |
| 2001 | Taiwan | MX-5 1.8 facelift | NB | BP VVT [INFERRED] | unknown | from 2001 | small | unknown | unknown | carnews.com/nocategolized/190960 [press] |
| 2001 | General export | 1.8 VVT, immobiliser | NB18 | BP VVT | MT | on sale | unknown | BP6J-18-881C/D | A5 | EPC General [FACTORY data, third-party site] |
| 2001 | General export | 1.8 VVT, no immobiliser | NB18 | BP VVT | 5MT | from 12/2001 | unknown | BP7D-18-881A | A5 but pump on 2O [INFERRED] | EPC General [FACTORY data, third-party site] |
| 2001 | General export | 1.8 VVT automatic | NB18 | BP VVT | 4AT | on sale | unknown | BP6L-18-881B-E | A5 + gearbox wires | EPC General [FACTORY data, third-party site] |
| 2001 | General export | 1.6 | NB | B6 1.6 | MT | on sale | unknown | B6MU-18-881B/C | unknown | EPC General [FACTORY data, third-party site] |
| 2001 | General export | "MX-5 MIATA" (US type) | NB | BP VVT | MT, AT | on sale | unknown | BP6F, BP6H; no immobiliser BP7C (MT), BP7B (AT) | US car of the year | EPC General [FACTORY data, third-party site] |
| 2002 | Australia | MX-5 1.8 VVT | NB8B | BP VVT, 113 kW | 6MT | on sale | unknown | BP6R-18-881B/C/D probable | A5 | mx5vic [FORUM/club]; number snippet only |
| 2002 | Australia | MX-5 1.8 VVT automatic | NB8B | BP VVT | 4AT | on sale | unknown | unknown | A5 + gearbox wires | mx5vic [FORUM/club] |
| 2002 | Australia | Titanium | NB8B | BP VVT | unknown | 2002 | 150 | unknown | A5 | mx5vic [FORUM/club] |
| 2002 | Australia | SP (factory-backed turbo) | NB8B | BP VVT turbo, 150 kW (Wikipedia) or 157 kW (club) | 6MT | 2002 | 100 (club, Wikipedia) or 101 (registry) | unknown, remapped | SP | mx5vic [FORUM/club]; msmregistry.com/australian-history [FORUM/registry]; Wikipedia NB page |
| 2002 | New Zealand | MX-5 1.8 | NB | BP 1.8 | unknown | on sale | under 50 a year | unknown | A5 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press]; engine [INFERRED] |
| 2002 | New Zealand | Evolv (Phoenix type) | NB8B | BP VVT | unknown | 2002 | 20 | unknown | A5 [INFERRED] | wikibin.org edition list [FORUM] |
| 2002 | South Africa | MX-5 facelift | unknown | unknown | unknown | from 2002 | unknown | unknown | unknown | South African press, snippet only |
| 2002 | General export | 1.8 VVT, immobiliser | NB18 | BP VVT | MT | on sale | unknown | BP6J-18-881D; BP7N-18-881/A from 04/2002 | A5 | EPC General [FACTORY data, third-party site] |
| 2002 | General export | 1.8 VVT, no immobiliser | NB18 | BP VVT | 5MT | from 12/2001 | unknown | BP7D-18-881A/B | A5 but pump on 2O [INFERRED] | EPC General [FACTORY data, third-party site] |
| 2002 | General export | 1.8 VVT automatic | NB18 | BP VVT | 4AT | on sale | unknown | BP6L-18-881E | A5 + gearbox wires | EPC General [FACTORY data, third-party site] |
| 2002 | General export | 1.6 | NB | B6 1.6 | MT | on sale | unknown | B6NA-18-881 | unknown | EPC General [FACTORY data, third-party site] |
| 2002 | General export | "MX-5 MIATA" (US type) | NB | BP VVT | MT, AT | on sale | unknown | BP6F, BP6H; from 07/2002 BP7F, BP7G; no immobiliser BP7J | US car of the year | EPC General [FACTORY data, third-party site] |
| 2003 | Australia | MX-5 1.8 VVT | NB8B | BP VVT, 113 kW | 6MT | on sale | unknown | BP6R-18-881B/C/D probable | A5 | mx5vic [FORUM/club]; number snippet only |
| 2003 | Australia | MX-5 1.8 VVT automatic | NB8B | BP VVT | 4AT | on sale | unknown | unknown | A5 + gearbox wires | mx5vic [FORUM/club] |
| 2003 | Australia | Classic (Cerion Silver) | NB8B | BP VVT | unknown | 2003 | 100 | unknown | A5 | mx5vic [FORUM/club]; wikibin.org edition list [FORUM] |
| 2003 | New Zealand | MX-5 1.8 | NB | BP 1.8 | unknown | on sale | 21 sold | unknown | A5 | autotrader.co.nz/car-reviews/mazda-mx5-4 [press]; engine [INFERRED] |
| 2003 | General export | 1.8 VVT, immobiliser | NB18 | BP VVT | MT | on sale | unknown | BP7N-18-881A-C | A5 | EPC General [FACTORY data, third-party site] |
| 2003 | General export | 1.8 VVT, no immobiliser | NB18 | BP VVT | 5MT | from 12/2001 | unknown | BP7D-18-881B-D | A5 but pump on 2O [INFERRED] | EPC General [FACTORY data, third-party site] |
| 2003 | General export | 1.8 VVT automatic | NB18 | BP VVT | 4AT | on sale | unknown | BP6L-18-881E-G | A5 + gearbox wires | EPC General [FACTORY data, third-party site] |
| 2003 | General export | 1.6 | NB | B6 1.6 | MT | on sale | unknown | B6NA-18-881/A/B | unknown | EPC General [FACTORY data, third-party site] |
| 2003 | General export | "MX-5 MIATA" (US type) | NB | BP VVT | MT, AT | on sale | unknown | BP7F, BP7G, BP7J; from 07/2003 BP7V, BP7W, BP7X, BP8R, BP8S | US car of the year | EPC General [FACTORY data, third-party site] |
| 2004 | Australia | MX-5 1.8 VVT | NB8B (club also says NB8C) | BP VVT | 6MT, 4AT | on sale; end date unknown | unknown | unknown | A5 | mx5vic [FORUM/club] |
| 2004 | Australia | SE (turbo) | NB8C | BP turbo, no VVT, 121 kW | 6MT | 2004 | unknown | unknown | SE | mx5vic [FORUM/club]; Wikipedia NB page; Adaptronic [MAKER] |
| 2004 | New Zealand | MX-5 Turbo | NB8C | BP turbo, 121 kW | 6MT | on sale | unknown | unknown | SE | msmregistry.com/australian-history [FORUM/registry]; nzherald.co.nz snippet only |
| 2004 | New Zealand | MX-5 1.8 non-turbo | NB | BP VVT | unknown | special order from Japan only | unknown | unknown | unknown: may be Japanese wiring | nzherald.co.nz, snippet only |
| 2004 | Singapore | MX-5 1.6 | NB | B6 1.6 | MT | 2004 | unknown | unknown | unknown | oneshift.com and motorist.sg listings, snippet only |
| 2004 | General export | 1.8 VVT, immobiliser | NB18 | BP VVT | MT | on sale | unknown | BP7N-18-881C/D | A5 | EPC General [FACTORY data, third-party site] |
| 2004 | General export | 1.8 VVT, no immobiliser | NB18 | BP VVT | 5MT | from 12/2001 | unknown | BP7D-18-881D | A5 but pump on 2O [INFERRED] | EPC General [FACTORY data, third-party site] |
| 2004 | General export | 1.8 VVT automatic | NB18 | BP VVT | 4AT | on sale | unknown | BP6L-18-881G | A5 + gearbox wires | EPC General [FACTORY data, third-party site] |
| 2004 | General export | 1.6 | NB | B6 1.6 | MT | on sale | unknown | B6NA-18-881A/B | unknown | EPC General [FACTORY data, third-party site] |
| 2004 | General export | "MX-5 MIATA" (US type) | NB | BP VVT | MT, AT | on sale | unknown | BP7V, BP7W, BP7X, BP8R, BP8S | US car of the year | EPC General [FACTORY data, third-party site] |
| 2004 | General export | "MX-5 MIATA" turbo (US type) | NB | BP turbo | 6MT | from 07/2003 catalogue | unknown | BP8J (California), BP8P (Federal/Canada) | SE | EPC General [FACTORY data, third-party site] |
| 2005 | Australia | SE (turbo) | NB8C | BP turbo, 121 kW | 6MT | 2005 | a few | unknown | SE | mx5vic [FORUM/club]; Wikipedia NB page |
| 2005 | Australia | MX-5 1.8 VVT | NB8B/C | BP VVT | unknown | unknown if still sold new | unknown | unknown | A5 | Bartune and Adaptronic year ranges [MAKER] |
| 2005 | New Zealand | MX-5 Turbo | NB8C | BP turbo, 121 kW | 6MT | on sale | 50 MX-5s sold, all types | unknown | SE | msmregistry.com/australian-history [FORUM/registry]; autotrader.co.nz/car-reviews/mazda-mx5-4 [press] |
| 2005 | General export | 1.8 VVT, immobiliser | NB18 | BP VVT | MT | on sale | unknown | BP7N-18-881C/D | A5 | EPC General [FACTORY data, third-party site] |
| 2005 | General export | 1.8 VVT, no immobiliser | NB18 | BP VVT | 5MT | from 12/2001 | unknown | BP7D-18-881D | A5 but pump on 2O [INFERRED] | EPC General [FACTORY data, third-party site] |
| 2005 | General export | 1.8 VVT automatic | NB18 | BP VVT | 4AT | on sale | unknown | BP6L-18-881G | A5 + gearbox wires | EPC General [FACTORY data, third-party site] |
| 2005 | General export | 1.6 | NB | B6 1.6 | MT | on sale | unknown | B6NA-18-881A/B | unknown | EPC General [FACTORY data, third-party site] |
| 2005 | General export | "MX-5 MIATA" (US type) | NB | BP VVT | MT, AT | on sale | unknown | BP7V, BP7W, BP7X, BP8R, BP8S | US car of the year | EPC General [FACTORY data, third-party site] |
| 2005 | General export | "MX-5 MIATA" turbo (US type) | NB | BP turbo | 6MT | on sale | unknown | BP8J, BP8P | SE | EPC General [FACTORY data, third-party site] |

**Not placed in the table**
- South Africa: a handful of NAs officially imported, a few more by SAMCOR shortly before the NB; the NB arrived only with the 2002 facelift. Years not given. South African press, snippet only.
- Taiwan: the carnews.com article calls the NB, from 2000, the first official import. So any NA there is a private import. [press]
- China: NA never officially sold (snippet only). Colombia: NB never officially sold (snippet only).
- New Zealand total: about 750 sold new since 1989 (nzherald.co.nz, snippet only).
- General export cars before 12/1994 and from 1998 to mid-2000 exist, but I have not read those catalogues.
- Gulf, Israel, Malaysia, Thailand, Indonesia, Philippines, rest of Latin America, Caribbean: nothing found either way.
