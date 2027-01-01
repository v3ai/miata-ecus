# 3: Japan, Eunos Roadster, 1989-1997 (NA6CE, NA8C)

> Kept as written on 2026-12-31. Some claims were corrected later: see [the NA check](9-check-na.md), [the NB check](10-check-nb.md) and [the findings](../README.md).

Paper research, 2026-12-31. Nothing was measured on a car. I did not find a Mazda wiring diagram for a Japanese car. The cavity data comes from Japanese workshops and owners who worked from Mazda's books, a traced stock ECU, and two tuning-parts makers. Where they overlap they agree, except where I say so.

## (a) Variants

"US board" means the board for the matching US years.

| | Variant | Dates and chassis numbers | Engine, gearbox | ECU number | Plug | Differences from the US board's car | Verdict | Confidence |
|---|---|---|---|---|---|---|---|---|
| A | NA6CE manual | 1989-09 to 1993-07. NA6CE-100001 on; from about 1992-08, 200001 on | B6-ZE 1.6, 120 PS, 5MT | B63H-18-881B up to chassis 115977, then -881C. A rarer B61P type exists | 48 cavities, yellow, same as US 1990-93 | 1M = 180 km/h switch. 1T = rear defroster (one source). 2J grounded in the harness. 1E empty: no check-engine lamp wire. 2H empty. Injectors in pairs, separate igniter, flap airflow meter, throttle switch: as US | Works as the US 1989-93 board. Leave the speed input off | High |
| B | NA6CE automatic | 1990-03 to 1993-07 | 1.6, 110 PS, 4AT | B66B-18-881B | same | As A, plus: a real throttle sensor on 2M, 2L empty, gearbox computer on 2Z, no brake wire on 1O | Works with the change a US automatic needs: R239 off | High for 2M, 2L. Medium for 2Z |
| C | NA8C Series 1 | 1993-07 or 08 to early 1995. NA8C-100016 on; "Series 1.5" from 300001, about 1994-08 | BP-ZE 1.8, 130 PS, 5MT or 4AT | BPF3-18-881 (Denso 079700-4511, -4512, -4513) | 48 cavities, yellow or black, same as US 1994-95 | No EGR (1R, 1T, 2J empty), no fuel pressure solenoid (2R empty). 1E goes to the diagnosis plug, not to a lamp. Four wires in each coil plug, tachometer on 2I | Works as the US 1994-95 board | High |
| D | NA8C late Series 1 | early 1995 to 1995-07. ECU from chassis 304398 or 304921, coil from 305972 | as C | BPF3-18-881-B (079700-4515) | 48, grey or black | Coil plugs with three wires, no tachometer output. 2I is dead. **The ECU drives the tachometer on 1F** | Runs, but the tachometer stays dead until a wire joins the board's tach output to 1F | Medium-high: two independent sources for 1F |
| E | NA8C Series 2 | 1995-08 to 1997. NA8C-400001 or 400007 on | 1.8, 5MT or 4AT, 16-bit ECU | BPS5-18-881A | 26 + 16 + (empty 12) + 22: same as US 1996-97 | Same cavities, fewer wires. One oxygen sensor on 3C. No crank pulley sensor, EGR, pressure sensors, fuel pressure solenoid, second oxygen sensor, heater wires or K-line | Works as the US 1996-97 board | High |
| F | M2 1001 | 1992, NA6CE (modified) | 1.6 tuned, 130 PS, 5MT | its own number, not found | 48 [INFERRED] | Pistons, cams, exhaust and ECU tune. No wiring change found | As A, with its own tune | Low |
| G | M2 1028 | 1994, NA8C (modified) | 1.8 tuned, 140 PS, 5MT | own ECU, number not found | 48 [INFERRED] | Pistons, cams, exhaust and ECU tune. No wiring change found | As C, with its own tune | Low |
| H | M2 1002 and all other named editions | see (f) | stock | as the base car | as the base car | Trim, wheels, axle ratio. No source reports an ECU change | As the base car | Medium |
| I | Police and driving-school cars | no evidence that they had their own ECU | | | | | Unknown | |

## (b) Details and sources

### Main sources

| Short name | What it is | Tag |
|---|---|---|
| **DODA** | [Workshop's ECU voltage table for NA6CE and NA8C Series 1](https://do-da.co.jp/data/na_tansidenatu.html). The page says the copyright is Mazda's, so it is a retyped Mazda table | second-hand [FACTORY] |
| **KYOUTAN** | [NA6CE terminal table and traced circuit of a stock ECU](https://kyoutan.jpn.org/uts/car/NA6CE_ECU_Schematic.pdf), 3 pages, 2011; [waveforms](https://kyoutan.jpn.org/uts/car/NA6CE_CrankAngleSensor.pdf). The traced ECU was an automatic's | [FORUM], measured |
| **GENGEN** | [Series 1 to Series 2 adapter tables](https://gengen.jp/2004/04/24/259), one for BPF3-881 and one for BPF3-881B; [Series 2 with Link](https://gengen.jp/2021/01/10/2517); [NA6 with Link](https://gengen.jp/2019/01/03/2189). The tables are pictures; I read them by eye. The adapters were built and ran | [FORUM], built |
| **FIRE** | [Series 2 on a Series 1 ECU](https://www.asahi-net.or.jp/~vs6n-mrym/romtune/sr2romtune.html), [ECU numbers by chassis](https://www.asahi-net.or.jp/~vs6n-mrym/romtune/ecu.html), [measured signals](https://www.asahi-net.or.jp/~vs6n-mrym/romtune/hard.html), 1998 | [FORUM], measured |
| **APEXI** | [AFC neo wiring by car](https://cdn.shopify.com/s/files/1/1406/5370/files/Apexi_AFC_Neo_Wiring_Diagram.pdf), PDF p. 44, 46, 47 (Z5-a, Z5-c, Z6-a) | [MAKER] |
| **DEFI** | [Meter wiring guide](https://defi.nippon-seiki.co.jp/wp-content/uploads/2025/03/guide-201007.pdf), PDF p. 33 and 34 (MA-6, MA-33) | [MAKER] |
| **SAT** | [NA and NB ECU list](https://sat-robotics.com/roadster_ecu_info/) | [FORUM] |
| **BARTUNE** | [Australian 1994-95 pinout](https://bartuneengineering.wordpress.com/mx-5-miata-information/australian-mx-5-na8-1994-1995-ecu-pinout/) | [MAKER], small tuner |

### NA6CE, every cavity that matters

| Cavity | Japanese car | US 1990-93 | Source |
|---|---|---|---|
| 1C | Starter signal, about 10 V cranking | same | DODA, KYOUTAN |
| 1D, 1F, 1K | Diagnosis plug: MEN, FEN (codes), TEN | same | DODA, KYOUTAN |
| 1E | No function in DODA; not connected inside the traced ECU | check-engine lamp | DODA, KYOUTAN |
| 1I, 1L | No wire. Inside the ECU, 1L is joined to 1M | no wire | GENGEN, KYOUTAN |
| 1M | 180 km/h switch: battery voltage below 180 km/h, under 1.0 V above it. The ECU pulls it up to 12 V through 680 ohm. Defi calls its speed meter "not applicable" to this car | no wire | DODA, KYOUTAN, DEFI |
| 1O | Brake switch. Not on automatics; the traced automatic ECU has nothing on it | brake switch | DODA, KYOUTAN |
| 1R | Cooling fan relay, also to TFA on the diagnosis plug. An **input** with a 2.2k pull-up to 12 V | same | DODA, KYOUTAN |
| 1T | Rear defroster switch: "battery voltage when on" (KYOUTAN). Missing from DODA; empty in GENGEN. The ECU has a pull-up here, which suits a switch to ground, so the stated polarity is doubtful [INFERRED] | empty, except 1993 California | KYOUTAN |
| 2F, 2H, 2R, 2S, 2T, 2Y | No function | 2H has a wire | KYOUTAN, GENGEN |
| 2I | Igniter reply (input). Stock pull-up: **2.2k to 12 V** (R510). Pulse: battery voltage, about 1.5 ms after each spark | input | KYOUTAN |
| 2J | Gearbox identification: grounded on manuals. DODA does not limit this to the 1.6, but the 1.8 uses 1K for it | no wire | DODA, KYOUTAN |
| 2L / 2M | Manual: full-throttle switch on 2L, nothing on 2M. Automatic: sensor on 2M, 0.5 to 4.0 V | same | DODA, APEXI (the manual is drawn "without throttle signal") |
| 2N | One oxygen sensor | same | DODA |
| 2O, 2P | Flap airflow meter, 3.8 V key on, 3.3 V idle; air temperature inside it | same | DODA |
| 2U, 2V | Injectors 1+3 and 2+4, 16.5 ohm each | same | DODA, KYOUTAN |
| 2X | Purge valve | same | DODA, KYOUTAN |
| 2Z | Automatic: coolant signal to the gearbox computer, under 1.0 V cold, battery voltage warm. Empty inside KYOUTAN's traced automatic ECU, so the two disagree | same as DODA | DODA |

- **Fuel pump:** switched by the airflow meter, as on US cars. An owner fitting a Link ECU had to bridge two pins of the meter's plug ([minkara](https://minkara.carview.co.jp/userid/790372/car/1081441/4694335/note.aspx)) [FORUM].
- **Manual and automatic ECUs:** KYOUTAN ran a manual car on the automatic's ECU. The maps differ, the circuit is almost the same [FORUM].
- **Cam sensor:** 2G gives two pulses per cam turn, **one long and one short**, 360 crank degrees apart; 2E gives four. Two owners measured this separately (FIRE, KYOUTAN) [FORUM]. KYOUTAN adds that the long pulse marks cylinder 1: 2G is still high when 2E falls. It matches what our firmware expects.

### NA8C Series 1

- DODA matches the US 1994-95 table at 1A-1D, 1G-1Q, 1S, 1U, 1V, 2A-2I, 2K-2Q and 2S-2Z.
- **Empty or different:** 1R and 1T (EGR on US cars), 2J (EGR position), 2R (fuel pressure solenoid). GENGEN and BARTUNE show them empty too.
- **1E:** DODA calls it the code output to FEN on the diagnosis plug. No lamp is mentioned.
- **2I:** 10.55 V key on, 11.58 V idle. That agrees with Mazda's US 1995 manual and not with the 1994 one (below 0.5 V and about 1 V).
- **2L:** rear defroster, battery voltage when off, under 1.0 V when on, as on US cars.
- **2W:** idle valve, 2.7 falling to 1.6 V key on, about 10 V at idle. US table: 7 V and 9 V. Not explained.
- **Speed, 1M:** sensor pulses, under 1.0 V or about 4 V stopped, 2.5 V average moving (DODA, DEFI MA-6).
- **Airflow:** hot wire on 2O; its ground on 2F. A Series 1 ECU would not start until 2F was grounded (GENGEN).
- **Throttle:** a non-linear linkage on early cars; the normal one came back in "Series 1.5" (FIRE). No wiring change found.

### Late Series 1: the coil change

FIRE quotes a change list. Its wording looks like a Mazda service notice, but the page does not name the source:

| Chassis | Change |
|---|---|
| NA8C-304398 on | ECU |
| NA8C-304978 on | front harness |
| NA8C-305972 on | ignition coil: "B terminal of the coil dropped", "code for IGf dropped" |

- FIRE also gives 304921 as the first car with the -B ECU, and notes that the two figures do not agree. It dates the change to early 1995.
- **Where the tachometer goes:** GENGEN's 881B table joins 1F on the ECU to the tachometer wire, and has no row for 2I. BARTUNE says of Australian cars that the tachometer circuit "can be located on pin 2I or 1F". Two independent sources.
- [An owner](http://hiro-yy.cocolog-nifty.com/blog/2015/09/na-0d61.html) who changed from 079700-4513 to BPF3-18-881B (079700-4515) reports a working tachometer with aftermarket coils [FORUM].
- An older ECU does not run on these cars: it waits for the reply on 2I, and cuts the injectors without it (FIRE). Our board does not need that reply.
- Count the wires in each coil plug: four is the old type, three is the new one ([a Series 2 plug](https://minkara.carview.co.jp/userid/1490773/car/1094113/5613575/note.aspx): 12 V, blank, ground, signal). [One owner](https://minkara.carview.co.jp/userid/2518797/blog/41245002/) says both types turn up on Series 2 cars [FORUM].

### NA8C Series 2 against the US 1996-97 plug

| Group | Cavities | Result |
|---|---|---|
| Same as US | 1A, 1B, 1G, 1H, 1I, 1J, 1K, 1L, 1M, 1O, 1P, 1Q, 1U, 3B, 3C, 3F, 3G, 3I, 3K, 3L, 3O, 3P, 4A, 4B, 4C, 4D, 4F, 4G, 4I, 4L, 4N, 4Q, 4R, 4T, 4U-4X, 4Y | GENGEN |
| Checked by a second source | 3B, 3F, 4A, 4B, 4L (APEXI Z6-a); 1M, 4B, 4D, 4L (DEFI MA-33) | agree |
| Same cavity, other job | 1E: diagnosis plug, not a lamp | GENGEN |
| No wire in Japan | 1C starter; 1D K-line; 1R, 1T gearbox computer; 3D, 4Z rear oxygen sensor; 3M front sensor heater; 3H, 3N pressure; 3J, 4O, 4P EGR; 4E, 4H crank sensor; 4J fuel pressure | GENGEN |

- **Plug:** four sites, one empty, in APEXI's drawing and SAT's text. FIRE bought matching parts: grey header for Series 2, yellow plug for Series 1.
- **16-bit ECU:** confirmed by FIRE, SAT and others. [An owner's article](https://minkara.carview.co.jp/userid/198877/blog/45737593/) says Japanese and European cars did not get OBD-II [FORUM].
- **Automatics:** 1O is open instead of grounded; 4Y goes to the gearbox computer (GENGEN).

### Things asked about that do not touch the ECU

- **Exhaust temperature warning:** the sensor feeds the lamp in the dash, not the ECU, says [an owner who read the diagram](https://detail.chiebukuro.yahoo.co.jp/qa/question_detail/q12242017802) [FORUM]. No cavity list shows it either. Another answer on that page says it affects fuelling; nothing supports that.
- **Speed limiter:** the 1.6 uses the switch on 1M. The 1.8 has the speed signal [INFERRED: the ECU cuts from that]. Our board has no limiter unless one is set up.
- **Oxygen sensor heater:** no heater wire reaches the ECU on any version. I found no wire count for the sensor itself.

## (c) Dangers

I found **no cavity that would damage our US board or a Japanese car**, provided the board matches the plug. Points to respect:

1. **Late Series 1 (D):** do not connect the tach output to 2I and expect a needle. It is on 1F, which our 1989-95 board leaves open.
2. **Our board on a car with an old coil (A, B, C):** keep JP5 open. 2I is driven by the igniter or coil.
3. **2L on every NA8C Series 1:** 12 V through the defroster relay with the defroster off. Same issue as on US 1994-95 cars.
4. **Automatic NA6CE:** 2Z belongs to the gearbox computer. Take R239 off, or the injector driver pulls on that wire.
5. **For the combined 1989-95 board:**
   - 2J is grounded on Japanese manual 1.6 cars. Never put 5 V or an output on it.
   - 1T may carry 12 V on the Japanese 1.6. Keep it open.
   - 1F has three uses: diagnosis plug (1.6), nothing (1.8), tachometer (late 1.8). A tach link to 1F must be open by default.
   - 1M on the 1.6 is a switch, not pulses. A speed input would read zero, or one pulse at 180 km/h.
6. **Series 2 automatics:** 1O is open in the car and ground on our board. Harmless.

## (d) Corrections to our repo's documents

| Where | It says | Sources here say |
|---|---|---|
| `links-1989-95.md`, "Late-1995 tachometer" and New no. 1 | If the three-wire cars exist, close JP205 and use the tach output on 2I | They exist in Japan, and the tachometer is on **1F** there; an Australian tuner says 2I or 1F. MSPNP and MRE say 2I for US 1995.5 cars. Check a US car at 1F before giving instructions |
| same, R237 "the voltage is open: 5 V or 12 V" | open | The stock 1.6 ECU uses 2.2k to **12 V**, and the 1.8 reads 10.5 to 11.6 V. This supports 12 V |
| `viewer/pins.py`, 1994-95, 2I | "Below 0.5 V key on, about 1 V at idle" | That is the 1994 manual. The 1995 manual (R17, line 67) and DODA give about 10 and 11 V |
| `viewer/pins.py`, 1994-95, 1F | "Not used" | The tachometer on late cars with three-pin coils, at least in Japan |
| `viewer/pins.py`, 1996-97, 4G | Two pulses, one short and one long, "not confirmed on a car" | Measured on the NA6CE twice. The 1996-97 sensor itself is still unmeasured |
| `R16`, line 40 | "Automatic and Japan/Europe numbers not found" | Manual B63H-18-881B and -C, automatic B66B-18-881B |

## (e) Unknown, and where to look

| Question | Best place |
|---|---|
| Mazda's own Japanese diagrams | Mazda 電気配線図 books for NA6CE and NA8C (used books, Yahoo Auctions, the National Diet Library) |
| First chassis number and date with the 1F tachometer | The Mazda service notice FIRE quotes; otherwise a late Series 1 car |
| ECU numbers of M2 1001 and M2 1028 | The M2 owners' club. [A workshop](https://ameblo.jp/speedclub2014/entry-12801555617.html) confirms that the 1001's number differs, without giving it |
| ECU suffixes for 1.8 automatics | Parts catalogue by chassis number. Amayama refused automated access. A UK seller lists one BPF3 for manual and automatic |
| Whether 1T and 2Z are wired on NA6CE | A continuity check on one car |
| Where B61P was fitted in Japan | FIRE has only its ROM, and never saw the ECU |
| Police and driving-school cars | One search, no result |
| rs501.com, the source of the adapter table | Wayback Machine; it was rate-limited today |

## (f) Year by year

- **Sources:** grades, gearboxes and on-sale months from [nextage](https://www.nextage.jp/carcatalog/eunos/eunos_roadster/). Build dates and numbers from an owner's count in Mazda's parts catalogue, [part 1](https://minkara.carview.co.jp/userid/9438/car/93696/1669732/photo.aspx) and [part 2](https://minkara.carview.co.jp/userid/9438/car/93696/1670097/photo.aspx). Also [ja.wikipedia](https://ja.wikipedia.org/wiki/マツダ・ロードスター) and [Mazda's SR-Limited release](https://newsroom.mazda.com/ja/publicity/release/1997/9708/970822.html).
- **Years** are calendar years of sale. A few cars were sold from stock until 1998-01.
- **ECU numbers** follow from the base variant [INFERRED]; nobody listed them per edition.
- **Letters** refer to table (a). "C or D" means the car was built around the coil change.
- Build dates for the SR-Limited are left out: the owner's list repeats the R2-Limited's dates.

| Year | Market | Variant / edition | Chassis | Engine | Gearbox | Built / sold (dates) | Number | ECU no. | Electrics as | Source + tag |
|---|---|---|---|---|---|---|---|---|---|---|
| 1989 | Japan | Standard car | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | from 1989-09 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage, [FORUM] ja.wikipedia |
| 1989 | Japan | Special Package (option set: power steering, windows, alloys) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | from 1989-09 | unknown | B63H-18-881B or -C | A: NA6CE manual | [FORUM] ja.wikipedia |
| 1990 | Japan | Standard car | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | on sale all year | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1990 | Japan | Special Package | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | manual all year; automatic from 1990-03 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage, [FORUM] ja.wikipedia |
| 1990 | Japan | Special Package | NA6CE | 1.6 B6-ZE, 110 PS | 4AT | manual all year; automatic from 1990-03 | unknown | B66B-18-881B | B: NA6CE automatic | [SELLER] nextage, [FORUM] ja.wikipedia |
| 1990 | Japan | V-Special (Neo Green) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | from 1990-07 or 08 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage, [FORUM] ja.wikipedia |
| 1990 | Japan | V-Special (Neo Green) | NA6CE | 1.6 B6-ZE, 110 PS | 4AT | from 1990-07 or 08 | unknown | B66B-18-881B | B: NA6CE automatic | [SELLER] nextage, [FORUM] ja.wikipedia |
| 1991 | Japan | Standard car | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | revised 1991-08 and 1992-08 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1991 | Japan | Special Package | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | revised 1991-08 and 1992-08 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1991 | Japan | Special Package | NA6CE | 1.6 B6-ZE, 110 PS | 4AT | revised 1991-08 and 1992-08 | unknown | B66B-18-881B | B: NA6CE automatic | [SELLER] nextage |
| 1991 | Japan | V-Special (black added 1991-08) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | revised 1991-08 and 1992-08 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1991 | Japan | V-Special (black added 1991-08) | NA6CE | 1.6 B6-ZE, 110 PS | 4AT | revised 1991-08 and 1992-08 | unknown | B66B-18-881B | B: NA6CE automatic | [SELLER] nextage |
| 1991 | Japan | J-Limited (yellow) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | built 1991-08-01 to 11-04 | 800 announced; 668 built | B63H-18-881B or -C | A: NA6CE manual | [FORUM] minkara list, [SELLER] nextage |
| 1991 | Japan | J-Limited (yellow) | NA6CE | 1.6 B6-ZE, 110 PS | 4AT | built 1991-08-01 to 11-04 | 800 announced; 132 built | B66B-18-881B | B: NA6CE automatic | [FORUM] minkara list, [SELLER] nextage |
| 1992 | Japan | Standard car | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | revised 1991-08 and 1992-08 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1992 | Japan | Special Package | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | revised 1991-08 and 1992-08 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1992 | Japan | Special Package | NA6CE | 1.6 B6-ZE, 110 PS | 4AT | revised 1991-08 and 1992-08 | unknown | B66B-18-881B | B: NA6CE automatic | [SELLER] nextage |
| 1992 | Japan | V-Special (black added 1991-08) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | revised 1991-08 and 1992-08 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1992 | Japan | V-Special (black added 1991-08) | NA6CE | 1.6 B6-ZE, 110 PS | 4AT | revised 1991-08 and 1992-08 | unknown | B66B-18-881B | B: NA6CE automatic | [SELLER] nextage |
| 1992 | Japan | M2 1001 | NA6CE (modified) | 1.6 B6-ZE tuned, 130 PS | 5MT | announced 1991-11/12; built 1992-01-31 to 07-16 | 300 announced; 305 found | own number, not found | A for the wiring, [INFERRED]; engine and ECU tune differ | [FORUM] minkara list, [SELLER] nextage |
| 1992 | Japan | S-Special | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | from 1992-07 to 09 (sources differ) | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage, [FORUM] ja.wikipedia |
| 1992 | Japan | S-Limited (black, red cabin) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | built 1992-11-30 to 1993-03-25 | 1,000 announced; 1,299 built | B63H-18-881B or -C | A: NA6CE manual | [FORUM] minkara list |
| 1992 | Japan | M2 1002 | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | on sale 1992-11; built 1993-02 to 05 | 300 planned; 100 built | B63H-18-881B or -C | A: NA6CE manual | [FORUM] minkara list, [SELLER] nextage |
| 1993 | Japan | S-Limited (black, red cabin) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | built 1992-11-30 to 1993-03-25 | 1,000 announced; 1,299 built | B63H-18-881B or -C | A: NA6CE manual | [FORUM] minkara list |
| 1993 | Japan | M2 1002 | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | on sale 1992-11; built 1993-02 to 05 | 300 planned; 100 built | B63H-18-881B or -C | A: NA6CE manual | [FORUM] minkara list, [SELLER] nextage |
| 1993 | Japan | Standard car (1.6) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | until the 1.8 replaced it, 1993-07 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1993 | Japan | Special Package (1.6) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | until the 1.8 replaced it, 1993-07 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1993 | Japan | Special Package (1.6) | NA6CE | 1.6 B6-ZE, 110 PS | 4AT | until the 1.8 replaced it, 1993-07 | unknown | B66B-18-881B | B: NA6CE automatic | [SELLER] nextage |
| 1993 | Japan | V-Special (1.6) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | until the 1.8 replaced it, 1993-07 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1993 | Japan | V-Special (1.6) | NA6CE | 1.6 B6-ZE, 110 PS | 4AT | until the 1.8 replaced it, 1993-07 | unknown | B66B-18-881B | B: NA6CE automatic | [SELLER] nextage |
| 1993 | Japan | S-Special (1.6) | NA6CE | 1.6 B6-ZE, 120 PS | 5MT | until the 1.8 replaced it, 1993-07 | unknown | B63H-18-881B or -C | A: NA6CE manual | [SELLER] nextage |
| 1993 | Japan | Standard car, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1993 | Japan | Special Package, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1993 | Japan | Special Package, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 4AT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [SELLER] nextage |
| 1993 | Japan | S-Special, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1993 | Japan | V-Special, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1993 | Japan | V-Special, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 4AT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [SELLER] nextage |
| 1993 | Japan | V-Special Type II (tan roof), Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1993 | Japan | V-Special Type II (tan roof), Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 4AT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [SELLER] nextage |
| 1993 | Japan | Tokyo Limited (dealer edition) | NA8C | 1.8 BP-ZE, 130 PS | 5MT | built 1993-11-01 to 11-11 | 23 of 40 | BPF3-18-881 | C: NA8C Series 1 | [FORUM] minkara list |
| 1993 | Japan | Tokyo Limited (dealer edition) | NA8C | 1.8 BP-ZE, 130 PS | 4AT | built 1993-11-01 to 11-11 | 17 of 40 | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [FORUM] minkara list |
| 1993 | Japan | J-Limited II (yellow) | NA8C | 1.8 BP-ZE, 130 PS | 5MT | built 1993-12-01 to 1994-01-31 | 800 announced; 709 built | BPF3-18-881 | C: NA8C Series 1 | [FORUM] minkara list |
| 1993 | Japan | J-Limited II (yellow) | NA8C | 1.8 BP-ZE, 130 PS | 4AT | built 1993-12-01 to 1994-01-31 | 800 announced; 75 built | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [FORUM] minkara list |
| 1994 | Japan | Standard car, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1994 | Japan | Special Package, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1994 | Japan | Special Package, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 4AT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [SELLER] nextage |
| 1994 | Japan | S-Special, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1994 | Japan | V-Special, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1994 | Japan | V-Special, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 4AT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [SELLER] nextage |
| 1994 | Japan | V-Special Type II (tan roof), Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881 | C: NA8C Series 1 | [SELLER] nextage |
| 1994 | Japan | V-Special Type II (tan roof), Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 4AT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [SELLER] nextage |
| 1994 | Japan | J-Limited II (yellow) | NA8C | 1.8 BP-ZE, 130 PS | 5MT | built 1993-12-01 to 1994-01-31 | 800 announced; 709 built | BPF3-18-881 | C: NA8C Series 1 | [FORUM] minkara list |
| 1994 | Japan | J-Limited II (yellow) | NA8C | 1.8 BP-ZE, 130 PS | 4AT | built 1993-12-01 to 1994-01-31 | 800 announced; 75 built | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [FORUM] minkara list |
| 1994 | Japan | M2 1028 | NA8C (modified) | 1.8 BP-ZE tuned, 140 PS | 5MT | on sale 1994-02; built 1994-03 to 09 | 300 | own ECU, number not found | C for the wiring, [INFERRED]; engine and ECU tune differ | [FORUM] minkara list, [SELLER] nextage |
| 1994 | Japan | RS-Limited (4.3 axle) | NA8C | 1.8 BP-ZE, 130 PS | 5MT | built 1994-07-30 to 11-01 | 500 announced; 798 built | BPF3-18-881 | C: NA8C Series 1 | [FORUM] minkara list |
| 1994 | Japan | G-Limited (blue) | NA8C | 1.8 BP-ZE, 130 PS | 5MT | built 1994-11-22 to 1995-03-01 | 1,500 announced; 1,208 built | BPF3-18-881 | C: NA8C Series 1 | [FORUM] minkara list |
| 1994 | Japan | G-Limited (blue) | NA8C | 1.8 BP-ZE, 130 PS | 4AT | built 1994-11-22 to 1995-03-01 | 1,500 announced; 276 built | BPF3 (suffix for automatics unknown) | C: NA8C Series 1, automatic | [FORUM] minkara list |
| 1995 | Japan | Standard car, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881, or -B on late cars | C or D: check the chassis number and the coil plugs | [SELLER] nextage |
| 1995 | Japan | Special Package, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881, or -B on late cars | C or D: check the chassis number and the coil plugs | [SELLER] nextage |
| 1995 | Japan | Special Package, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 4AT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3 (suffix unknown) | C or D, automatic: check the car | [SELLER] nextage |
| 1995 | Japan | S-Special, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881, or -B on late cars | C or D: check the chassis number and the coil plugs | [SELLER] nextage |
| 1995 | Japan | V-Special, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881, or -B on late cars | C or D: check the chassis number and the coil plugs | [SELLER] nextage |
| 1995 | Japan | V-Special, Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 4AT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3 (suffix unknown) | C or D, automatic: check the car | [SELLER] nextage |
| 1995 | Japan | V-Special Type II (tan roof), Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 5MT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3-18-881, or -B on late cars | C or D: check the chassis number and the coil plugs | [SELLER] nextage |
| 1995 | Japan | V-Special Type II (tan roof), Series 1 | NA8C | 1.8 BP-ZE, 130 PS | 4AT | 1993-07 to 1995-07; linear throttle from about 1994-08 | unknown | BPF3 (suffix unknown) | C or D, automatic: check the car | [SELLER] nextage |
| 1995 | Japan | G-Limited (blue) | NA8C | 1.8 BP-ZE, 130 PS | 5MT | built 1994-11-22 to 1995-03-01 | 1,500 announced; 1,208 built | BPF3-18-881, or -B on late cars | C or D: check the chassis number and the coil plugs | [FORUM] minkara list |
| 1995 | Japan | G-Limited (blue) | NA8C | 1.8 BP-ZE, 130 PS | 4AT | built 1994-11-22 to 1995-03-01 | 1,500 announced; 276 built | BPF3 (suffix unknown) | C or D, automatic: check the car | [FORUM] minkara list |
| 1995 | Japan | R-Limited (blue or white, red cabin) | NA8C | 1.8 BP-ZE, 130 PS | 5MT | built 1995-02-02 to 04-24 | 1,000 announced; 997 built (891 blue, 106 white) | BPF3-18-881, or -B on late cars | C or D: check the chassis number and the coil plugs | [FORUM] minkara list |
| 1995 | Japan | Standard car, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1995 | Japan | M Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1995 | Japan | M Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1995 | Japan | Special Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1995 | Japan | Special Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1995 | Japan | S-Special Type I, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1995 | Japan | S-Special Type II, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1995 | Japan | V-Special, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1995 | Japan | V-Special, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1995 | Japan | V-Special Type II, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1995 | Japan | V-Special Type II, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1995 | Japan | VR-Limited Combination A (red, tan roof) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | built 1995-12-01 to 1996-03-29 | 700 | BPS5-18-881A | E: NA8C Series 2 | [FORUM] minkara list |
| 1995 | Japan | VR-Limited Combination B (green) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | built 1995-12-01 to 1996-04-25 | 800 | BPS5-18-881A | E: NA8C Series 2 | [FORUM] minkara list |
| 1996 | Japan | Standard car, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1996 | Japan | M Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1996 | Japan | M Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1996 | Japan | Special Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1996 | Japan | Special Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1996 | Japan | S-Special Type I, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1996 | Japan | S-Special Type II, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1996 | Japan | V-Special, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1996 | Japan | V-Special, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1996 | Japan | V-Special Type II, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1996 | Japan | V-Special Type II, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1996 | Japan | VR-Limited Combination A (red, tan roof) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | built 1995-12-01 to 1996-03-29 | 700 | BPS5-18-881A | E: NA8C Series 2 | [FORUM] minkara list |
| 1996 | Japan | VR-Limited Combination B (green) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | built 1995-12-01 to 1996-04-25 | 800 | BPS5-18-881A | E: NA8C Series 2 | [FORUM] minkara list |
| 1996 | Japan | R2-Limited (white, red seats) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | built 1996-11-30 to 1997-02-28 | 500 announced; 329 built | BPS5-18-881A | E: NA8C Series 2 | [FORUM] minkara list |
| 1996 | Japan | B2-Limited (blue, blue roof) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | built 1996-11-30 to 1997-02-28 | 1,000 announced; 492 built | BPS5-18-881A | E: NA8C Series 2 | [FORUM] minkara list |
| 1996 | Japan | B2-Limited (blue, blue roof) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | built 1996-11-30 to 1997-02-28 | 1,000 announced; 174 built | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [FORUM] minkara list |
| 1997 | Japan | Standard car, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1997 | Japan | M Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1997 | Japan | M Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1997 | Japan | Special Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1997 | Japan | Special Package, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1997 | Japan | S-Special Type I, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1997 | Japan | S-Special Type II, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1997 | Japan | V-Special, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1997 | Japan | V-Special, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1997 | Japan | V-Special Type II, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5-18-881A | E: NA8C Series 2 | [SELLER] nextage |
| 1997 | Japan | V-Special Type II, Series 2 | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | 1995-08 to late 1997; prices revised 1996-12 | unknown | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [SELLER] nextage |
| 1997 | Japan | R2-Limited (white, red seats) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | built 1996-11-30 to 1997-02-28 | 500 announced; 329 built | BPS5-18-881A | E: NA8C Series 2 | [FORUM] minkara list |
| 1997 | Japan | B2-Limited (blue, blue roof) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | built 1996-11-30 to 1997-02-28 | 1,000 announced; 492 built | BPS5-18-881A | E: NA8C Series 2 | [FORUM] minkara list |
| 1997 | Japan | B2-Limited (blue, blue roof) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | built 1996-11-30 to 1997-02-28 | 1,000 announced; 174 built | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [FORUM] minkara list |
| 1997 | Japan | SR-Limited (green or white) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 5MT | on sale 1997-08-22 | 700 announced; 598 built | BPS5-18-881A | E: NA8C Series 2 | [FACTORY] Mazda release 1504; [FORUM] minkara list |
| 1997 | Japan | SR-Limited (green or white) | NA8C | 1.8 BP-ZE, 130 PS (owners quote 133) | 4AT | on sale 1997-08-22 | 700 announced; 181 built | BPS5 (suffix unknown) | E: NA8C Series 2, automatic | [FACTORY] Mazda release 1504; [FORUM] minkara list |
