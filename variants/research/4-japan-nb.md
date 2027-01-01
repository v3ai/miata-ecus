# 4 - Japan, NB Roadster (マツダ ロードスター NB6C and NB8C), 1998-2005

> Kept as written on 2026-12-31. Some claims were corrected later: see [the NA check](9-check-na.md), [the NB check](10-check-nb.md) and [the findings](../README.md).

**In short**
- The plug does not follow the US model years. The **1.6 kept the 64-pin plug until about June 2002**; the 1.8 went to the 72-pin plug in July 2000. A 2001 NB6C needs the 1999-2000 board, a 2001 NB8C the 2001-05 board.
- On the 1998-2000 1.8 every cavity in use has the same job as on the US 1999-2000 car. Nothing found there damages a car or board.
- On Japanese 72-pin cars the **fuel pump relay is reported on 2O, not 2M**. The 2001-05 board leaves 2O open, so the pump would not run.
- The 2004 Roadster Turbo must not get the 2001-05 board.

**How the evidence was read.** Mazda's books and the ECU labels were read by me from photos in Yahoo auction listings. "FACTORY" below means the page itself is legible in the photo. I saw one full ECU terminal page only: NB8C BP-ZE (1998-2000).
I did **not** see the B6-ZE page or any BP-VE page. Photos are in `src/4/img/<auction id>_<n>.jpg`; the listing is `https://auctions.yahoo.co.jp/jp/auction/<auction id>`. Press releases are `https://newsroom.mazda.com/ja/publicity/release/<path>.html`, copies in `src/4/rel/`.
"[FACTORY press]" = Mazda press release.

Series names used here (Japanese owners' usage): NB1 = frames 100001 on, NB2 = 200001 on, NB3 = 300001 on, NB4 = 400001 on.

## (a) Variants

| # | Variant | Dates | Chassis / engine | Gearbox | ECU number (Denso number) | Plug | Differences from the US board's car | Verdict | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| A | NB1 1.6 | 1998-01 to 2000-07 | GF-NB6C, B6-ZE 125 PS | 5MT, 4AT | B6MC-18-881B (279700-0071), MT and AT | 64-pin, as US 1999-2000 | Speed, tach, ignition feed, ground and an injector wire match. Its own ECU page not seen | 1999-2000 board **with stated changes**: a 1.6 tune; clutch input (see b2) | Plug high, cavities medium |
| B | NB1 1.8 | 1998-01 to 2000-07 | GF-NB8C, BP-ZE 145 PS | 6MT, 4AT | BP5A-18-881B (279700-0061), MT and AT | 64-pin, as US | All used cavities same as US. Missing: EGR, rear O2, fuel vapour extras, fuel level, O2 heater on 1U. Clutch is on 1V | 1999-2000 board **with stated changes**: clutch input; check fuel pressure (b6) | High (manual), medium (AT) |
| C | NB2 1.6 | 2000-07 to 2002-06 | GF-NB6C, B6-ZE 125 PS | 5MT, 4AT | B6MS-18-881B (279700-1192), MT and AT | **Still 64-pin** | Not seen on paper; plug confirmed on photos | **1999-2000 board**, changes as A. The 2001-05 board does not fit | Plug high, cavities low |
| D | NB2 1.8 | 2000-07 to 2002-06 | GF-NB8C, BP-VE with S-VT 160 PS (AT 154 PS, from the 2003 Coupe Type E release) | 6MT, 4AT | BP6D-18-881B (279700-1182), later BP6D-18-881C (-1183) | 72-pin, as US 2001-05 | Gauge makers' tables match US. No immobiliser. Pump cavity not proven for these frames | 2001-05 board **after checking 2O / 2M** | Plug high, pump unknown |
| E | NB3 and NB4 1.6 | 2002-06 to 2005 | GH-NB6C, B6-ZE 125 PS | 5MT, 4AT | B6MW-18-881C (279700-1943), B6MW-18-881D (-1944) | **72-pin** | No variable valve timing, so 4D and 4R are unproven. Pump probably 2O. EGR valve fitted | **Unknown** until one car's wiring is checked | Plug high, cavities low |
| F | NB3 and NB4 1.8 | 2002-06 to 2005 | GH-NB8C, BP-VE | 6MT, 4AT | BP6Z-18-881B (279700-1932), BP6Z-18-881D (-1933) | 72-pin | **Pump on 2O**, EGR fitted, returnless fuel | 2001-05 board **with 2O joined to 2M**, after a wire check | Medium |
| G | Roadster Turbo | on sale 2004-02, built from about frame NB8C-400270 | GH-NB8C, BP-ZET 172 PS | 6MT | Prefix looks like BP8K, rest unreadable | Not seen; 72-pin expected | Wastegate valve, second air temperature sensor | **Must not be used** | Medium |
| H | Roadster Coupe (four versions) | from 2003-10 | NB6C and NB8C, modified | 5MT, 6MT, 4AT | unknown | 72-pin expected | As E (1.6) or F (1.8) | As E or F | Low |

All the limited editions share the electrics of one of these rows; see (f).

Gearbox computer, separate from the ECU: B6MT-18-9E1 on a 2001 NB6C automatic [SELLER] (https://auctions.yahoo.co.jp/jp/auction/k1144076992).

## (b) Details and sources

**b1. Which plug when**
- 64-pin, green, two rows: seen on B6MC, BP5A **and B6MS** [SELLER photos] (n1238186963, x1200260904, p1228756330, c1251745962; q1237883976, k1244954918, o1250908887; j1186195500, g1248443928, f1246336448, b1253648872, b1250899868).
  The B6MS cars include frame NB6C-202006, a 2001 YS Limited and a car sold as a 2002 SP.
- 72-pin, white, three rows: seen on BP6D, BP6Z **and B6MW** [SELLER photos] (k1238905409, g1240547782; k1249195543, d1236387794; p1251267405, s1245432605, d1256172875). Compared side by side, all three show the same dividers and keys.
- An owner gives the same split on their own: NB6C is B6MC (NB1), B6MS (NB2), B6MW (NB3 and NB4), the same for MT and AT; MC and MS plugs look alike, MW is "completely different" [FORUM] (https://minkara.carview.co.jp/userid/2399806/blog/46191452/).
- The change date for the 1.6 is the new frame series 300001, June 2002 [INFERRED: new wiring manual and parts book start there, and every B6MW seen is described as NB3 or NB4].
- **Disagreement:** an NB8C owner writes that GF- and GH- ECUs do not interchange and that the plug shape differs [FORUM] (https://minkara.carview.co.jp/userid/704857/blog/43577981/). The photos show the same header on BP6D (GF) and BP6Z (GH). The plug part is probably wrong for the 1.8; the "not interchangeable" part may well be right, so **don't assume rows D and F are wired alike**.

**b2. NB8C BP-ZE, 1998-2000: the full ECU page** [FACTORY] WD4024 (1997-12), page 20, section B-1b, connector B1-01 (https://auctions.yahoo.co.jp/jp/auction/l1232213546, photo 4). Plug 22+16+26, colours as in the US except 1E (white, no blue stripe).

| Cavity | US 1999-2000 | Japan | Effect with our board |
|---|---|---|---|
| 1M | not used | **MT: black wire.** AT: empty | None: the board has nothing there. Probably a ground that tells the shared ECU it is a manual [INFERRED] |
| 1V | neutral switch, violet | **MT: brown/white, neutral and clutch switches in parallel**, either one pulls it to ground. AT: empty | Board sees "neutral or clutch", never clutch alone |
| 3I | clutch switch | empty | Clutch-only functions (launch, flat shift) don't work |
| 1K, 1N | gearbox computer (AT) | same wires, AT only | Same limits as a US automatic |
| 1U | front O2 heater | empty | Heater not switched by the ECU. Where it is fed from: not seen |
| 2A, 3K, 3U | tank pressure, fuel level, canister valve | empty | None |
| 2M, 2N, 2O, 2P, 3S, 3T | EGR valve, EGR sensor, its valve | empty: no EGR | None |
| 3J, 3V | rear O2 and heater | empty: no rear sensor | None; turn its fault codes off |

  The same as US, read off the page: 1H memory feed, 1B ignition feed, 1I and 1R fans, 1O alternator field, 1T alternator sense, 1Q and 1G switches, 2F knock, 2H cam, 2J crank, 2L airflow, 2K tach, 2D speed, 3A-3C grounds, 3G and 3H coils, 3L purge, 3N fuel pump relay, 3Q VICS, 3W-3Z four separate injector wires.
  So: crank, cam, knock, VICS, purge, alternator control, fans and sequential injectors are as on the US car.

**b3. NB6C 1.6 on the 64-pin plug**
- Speed 2D, tach 2K, ignition feed 1B, ground 3B, an injector on 3Y, the same for NB6C and NB8C [MAKER]: Pivot (https://pivotjp.com/download/img/pdf/e-nenpi-signal.pdf p8-9; https://pivotjp.com/download/pdf/wiring/rpm-signal_csg.pdf p12); Defi (https://defi.nippon-seiki.co.jp/wp-content/uploads/2025/03/guide-201007.pdf p32-34).
  These tables list the engines as sold from 1997-12; none has a separate line for the 72-pin NB6C.
- Plug-in ECUs made for the US-type 64-pin car have run on the NB6C: MegaSquirt MSPNP2, "coupler-on", but its 1.8 base map was useless [FORUM] (https://minkara.carview.co.jp/userid/3141877/blog/44899580/); ME442, whose NB6C file is the 1.8 map [FORUM] (https://minkara.carview.co.jp/userid/387838/car/295886/10477546/parts.aspx). The second owner also had cold-idle trouble and needed a dyno tune.
  Link plug-in ECU on an NB6C race car [MAKER/press] (https://motor-fan.jp/article/1469261/).
- Ignition is wasted spark, 1-4 and 2-3 [FORUM] (https://minkara.carview.co.jp/userid/1130267/car/3127391/7888787/note.aspx). Coil pack B6MC-18-10XC and airflow meter FS1E-13-215, both taken off an NB3 1.6 [FORUM] (https://minkara.carview.co.jp/userid/2783822/blog/47778383/).
- Crank and cam sensors sit at the timing belt end as on the 1.8; the NA's cam-driven sensor is gone [FORUM] (https://minkara.carview.co.jp/userid/198877/blog/47503174/).
- Injectors B5C9-13-250 / 199550-3030 [SELLER, title only] (k1228775730).
- VICS: a removed NB6C manifold is one plain plenum with no flap drive visible, so probably none [INFERRED from photos u1252952733]. Knock sensor: **unknown**.

**b4. 72-pin cars: fuel pump on 2O**
- An owner fitting another ECU to a VVT NB8C found the pump relay on **2M abroad but 2O in Japan**. A reader confirmed it from Mazda's diagram for NB8C 300000-series, PDF page 34, grid B3. The owner then connected 2O [FORUM quoting FACTORY] (https://minkara.carview.co.jp/userid/248373/blog/43068964/).
- This agrees with our TODO.md: Mazda's 2003-05 US diagrams use 2O on cars without an immobiliser.
- Japanese cars have **no immobiliser** chapter in the wiring manuals of 1997-12, 2000-6 and 2003-8 [FACTORY, contents pages] (l1232213546, c1232193099, u1232312550). The unit sold as an "immobiliser" (c1246339142) is labelled KEYLESS UNIT.
- Against it: a 2003 VS Combination B (NB3) started on an Adaptronic eSel039 plug-in for the overseas car "in about 10 minutes" [FORUM] (https://minkara.carview.co.jp/userid/216258/blog/35611204/). That ECU may drive both cavities; not known.
- For frames 200001 to 299999 (row D): unknown which cavity.

**b5. 72-pin cars: what else is known**
- 2A injector 1, 3T speed, 3O tach, 3A ground, 4AF ignition feed, 4AG battery on NB8C BP-VE: all as US [MAKER] Pivot and Defi, pages above. In Pivot's table the speed and injector labels look swapped; the cavities match the US car.
- A knock sensor is fitted on a BP-VE: cutting into its wire lit the warning lamp [FORUM] (https://minkara.carview.co.jp/userid/656813/car/575721/1181141/note.aspx).
- GH- cars have an EGR valve, an exhaust manifold with built-in catalyst, and an OBD-II socket; GF- cars do not [FORUM] (https://minkara.carview.co.jp/userid/704857/blog/43577981/). An EGR valve was replaced on a GH-NB6C [FORUM] (https://minkara.carview.co.jp/userid/133887/car/80115/7364350/note.aspx). On the US plug it is 2E, 2F, 2H, 2I; the board does not drive it, so it stays closed.
- Main relay on 3H and key on 4S (US 2003-05 only): **unknown** for Japanese 300001 and 400001 frames.
- NB2, NB3 and NB4 1.8 share the printed engine code BP-VE; 160 PS at 7000 rpm [FACTORY press] 2000/200007/0718c.

**b6. Fuel pressure**
- From 2002-6 both engines are returnless, about 390 kPa [FACTORY] WM4054 (o1232190492). GF- cars have a return pipe [FORUM, 704857 above]. Their pressure: not seen.
- If it is lower than on the car the 1999-2000 base tune was made for, the engine runs **lean** with that tune. Measure the pressure and set it before driving hard [INFERRED].
- The 1.6 takes regular fuel, the BP-VE premium [FACTORY] WM4054.

**b7. Roadster Turbo**
- Engine BP-ZET, 126 kW, wastegate valve, tumble solenoid, air bypass valve; frames from about NB8C-400270; 6MT only [FACTORY] WM4057 (2003-12) (m1232186791, t1075027430). The same kinds of parts as the US Mazdaspeed, so the same cavity changes are expected [INFERRED].
- ECU label on a 2004 turbo engine set reads roughly "?P8K", so BP8K-18-881 [INFERRED, blurred photo r1237239130_7]. US Mazdaspeed numbers are BP8J and BP8P [SELLER, snippet only].

**b8. Speed limiter:** the stock ECU has one. HKS and Pivot limiter-cut units are fitted to the NB in the speed wire at the ECU [FORUM] (https://minkara.carview.co.jp/userid/285419/car/324016/2912215/note.aspx, https://minkara.carview.co.jp/userid/459331/car/2234430/4164122/note.aspx). The speed it cuts at was not stated there. With our board the stock limiter is gone.

## (c) Dangers
1. **Roadster Turbo with the 2001-05 board: do not.** On the US turbo car 4D feeds the wastegate valve, 4E is the wastegate valve and 4R is a second air temperature sensor. The board feeds 4D and switches 4R, so it would drive a sensor wire and leave boost uncontrolled: engine and board at risk. [INFERRED for Japan from the same hardware]
2. **Late 1.6 (72-pin, GH-NB6C) with the 2001-05 board: not yet.** The plug fits, the engine has no VVT valve, and nobody has shown what 4D and 4R carry there. The board puts battery voltage on 4D. Check both for wires first.
3. **Lean running.** Wrong fuel pressure or the 1.8 tune on a 1.6 (b6, b3). No electrical damage, but it can hurt the engine.
4. **Ordering by model year.** A 1998-2002 NB6C has the plug family of our 1996-97 board too. TODO.md already records that a 1999-2000 board in a 1996-97 car shorts the main 12 V (4B) to ground (3B). Ask Japanese customers for the chassis code, frame number **and ECU number**, never the year alone.
5. **No damage, but no start:** pump on 2O (b4).

No 12 V-to-ground clash was found between Japanese and US cars on the 1.8 64-pin plug; every cavity of page 20 was compared.

## (d) Errors and gaps in our repo's documents
- `research/pinouts_9605.md` ties the plug to years (1999-2000 = 64, 2001-05 = 72). True for the US, wrong for Japan's 1.6 (64-pin to mid 2002) and 1.8 (72-pin from July 2000).
- `viewer/pins.py`, 1999-2000 car: 1M "not used" and 3I "clutch switch" hold for the US only. 1V is neutral **or** clutch on Japanese manuals.
- `TODO.md`, 2O item: this report adds a second, Japanese source. It strengthens the case for joining 2O to 2M on the 2001-05 board. A wire check on a car is still needed.
- R18 and R19 list the stock ECU's maker and teardown as not found. The Japanese ones are **Denso 279700-xxxx**; board photos: n1238186963, j1186195500 (64-pin), g1240547782 (72-pin).
- R19 leaves the immobiliser in other markets open: Japan has none (b4).
- `research/pinouts_9605.md` still calls 1H unclear and 3K not connected on the 1999-2000 plug; R18 and `viewer/pins.py` have it right.

## (e) Unknown, and where to look
| Question | Best place |
|---|---|
| NB6C B6-ZE ECU page, 64-pin (knock, VICS, O2 heater) | WD4024 p24 on, WD4028 B6-ZE section |
| NB8C BP-VE ECU page, frames 200001 on: 2O or 2M | WD4028 p18 on |
| NB6C and NB8C 72-pin pages, frames 300001 on: 2O, 2M, 3H, 4S, 4D, 4R, 3J | WD4030 and WD4031: BP p18 on, B6 p26 on |
| Turbo ECU number and cavities | WD4031 BP-ZET part; parts book |
| Exact frame where BP6D became BP6Z | Parts book ANNA08-01 (2002-12) |
| Return-line fuel pressure, GF- cars | WM4039, WM4049 |
| Last NB build date; Coupe ECU numbers | Parts book, Coupe supplement |

One purchase settles most of it: WD4024, WD4028 and WD4031 turn up used on Yahoo Auctions.

**To look up by hand** (automated readers are shut out, or the site refused)
- **http://do-da.co.jp/wiring_diagram/** - first choice. Scans of Mazda's wiring books, including NB1, NB2 and an "NB8C 300000-series" PDF; the pump is on its page 34, grid B3. The links quoted on minkara are `nb2/scan-2-1.jpg` and `nb2/scan-2-2.jpg`.
- charm.li, lemon-manuals.la, miata.net, mx5world.com, mx5oc.co.uk.
- Parts catalogues amayama, partsouq, 7zap, nengun (answered 403), epc-data (no answer), japan-parts.eu (507): ECU numbers by frame.

**Site rules: what I did outside them**
- Before the correction reached me I ran about 10 Yahoo Auctions searches with an `n=` page-size setting, which its robots.txt excludes. Later searches used the allowed form.
- I made single test requests to the parts catalogues above; nothing was read from them.
- do-da.co.jp: I fetched robots.txt and the index page in one command, then saw the rule against `/wiring_diagram/`. I deleted the page and opened no diagram. The facts in b4 come from the minkara post, not from that site.
- Yahoo's image host gave 401 for its robots.txt; I did load listing photos from it.
- I used nothing from charm.li, miata.net, mx5world.com or mx5oc.co.uk.

## (f) Year by year, Japan
"Electrics as" uses the letters of table (a). ECU numbers follow from the series unless a label was seen on that grade, so read them as [INFERRED] for single editions. "base" = Mazda's release names the donor grade.
No "VR" grade was found for the NB. Dealer specials beyond those listed: none found, which does not prove there were none.

| Year | Market | Variant / edition | Chassis | Engine | Gearbox | Built / sold (dates) | Number | ECU no. | Electrics as | Source + tag |
|---|---|---|---|---|---|---|---|---|---|---|
| 1998 | Japan | 1600 base car (also without A/C) | NB6C | B6-ZE | 5MT | from 1998-01-08 | unknown | B6MC-18-881B | A | [FACTORY press] 1998/9801/980108 |
| 1998 | Japan | 1600 M Package | NB6C | B6-ZE | 5MT, 4AT | from 1998-01-08 | unknown | B6MC-18-881B | A | [FACTORY press] 1998/9801/980108 |
| 1998 | Japan | 1600 Special Package | NB6C | B6-ZE | 5MT, 4AT | from 1998-01-08 | unknown | B6MC-18-881B | A | [FACTORY press] 1998/9801/980108 |
| 1998 | Japan | 1800 S | NB8C | BP-ZE | 6MT, 4AT | from 1998-01-08 | unknown | BP5A-18-881B | B | [FACTORY press] 1998/9801/980108 |
| 1998 | Japan | 1800 RS | NB8C | BP-ZE | 6MT | from 1998-01-08 | unknown | BP5A-18-881B | B | [FACTORY press] 1998/9801/980108 |
| 1998 | Japan | 1800 VS | NB8C | BP-ZE | 6MT, 4AT | from 1998-01-08 | unknown | BP5A-18-881B | B | [FACTORY press] 1998/9801/980108 |
| 1999 | Japan | 1600 base car (also without A/C) | NB6C | B6-ZE | 5MT | all year | unknown | B6MC-18-881B | A | [FACTORY press] 1998/9801/980108 |
| 1999 | Japan | 1600 M Package | NB6C | B6-ZE | 5MT, 4AT | all year | unknown | B6MC-18-881B | A | [FACTORY press] 1998/9801/980108 |
| 1999 | Japan | 1600 Special Package | NB6C | B6-ZE | 5MT, 4AT | all year | unknown | B6MC-18-881B | A | [FACTORY press] 1998/9801/980108 |
| 1999 | Japan | 1800 S | NB8C | BP-ZE | 6MT, 4AT | all year | unknown | BP5A-18-881B | B | [FACTORY press] 1998/9801/980108 |
| 1999 | Japan | 1800 RS | NB8C | BP-ZE | 6MT | all year | unknown | BP5A-18-881B | B | [FACTORY press] 1998/9801/980108 |
| 1999 | Japan | 1800 VS | NB8C | BP-ZE | 6MT, 4AT | all year | unknown | BP5A-18-881B | B | [FACTORY press] 1998/9801/980108 |
| 1999 | Japan | 10th Anniversary (base 1800 RS; weight-matched pistons and rods) | NB8C | BP-ZE | 6MT | from 1999-01-04 | 500 Japan (7,500 world) | BP5A-18-881B | B | [FACTORY press] 1998/9812/981215c |
| 2000 | Japan | 1600 base car (also without A/C) | NB6C | B6-ZE | 5MT | to 2000-07 | unknown | B6MC-18-881B | A | [FACTORY press] 1998/9801/980108 |
| 2000 | Japan | 1600 M Package | NB6C | B6-ZE | 5MT, 4AT | to 2000-07 | unknown | B6MC-18-881B | A | [FACTORY press] 1998/9801/980108 |
| 2000 | Japan | 1600 Special Package | NB6C | B6-ZE | 5MT, 4AT | to 2000-07 | unknown | B6MC-18-881B | A | [FACTORY press] 1998/9801/980108 |
| 2000 | Japan | 1800 S | NB8C | BP-ZE | 6MT, 4AT | to 2000-07 | unknown | BP5A-18-881B | B | [FACTORY press] 1998/9801/980108 |
| 2000 | Japan | 1800 RS | NB8C | BP-ZE | 6MT | to 2000-07 | unknown | BP5A-18-881B | B | [FACTORY press] 1998/9801/980108 |
| 2000 | Japan | 1800 VS | NB8C | BP-ZE | 6MT, 4AT | to 2000-07 | unknown | BP5A-18-881B | B | [FACTORY press] 1998/9801/980108 |
| 2000 | Japan | NR Limited (base 1800 S) | NB8C | BP-ZE | 6MT | from 2000-01-18 | 500 | BP5A-18-881B | B | [FACTORY press] 1999/9912/991216 |
| 2000 | Japan | 1600 M | NB6C | B6-ZE | 5MT, 4AT | from 2000-07-18 | unknown | B6MS-18-881B | C | [FACTORY press] 2000/200007/0718c |
| 2000 | Japan | 1600 SP | NB6C | B6-ZE | 5MT, 4AT | from 2000-07-18 | unknown | B6MS-18-881B | C | [FACTORY press] 2000/200007/0718c |
| 2000 | Japan | 1800 S | NB8C | BP-VE | 6MT, 4AT | from 2000-07-18 | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2000 | Japan | 1800 RS | NB8C | BP-VE | 6MT | from 2000-07-18 | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2000 | Japan | 1800 RS-II | NB8C | BP-VE | 6MT | from 2000-07-18 | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2000 | Japan | 1800 VS | NB8C | BP-VE | 6MT, 4AT | from 2000-07-18 | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2000 | Japan | YS Limited (base 1600 M) | NB6C | B6-ZE | 5MT, 4AT | from 2000-12-22 | 700 | B6MS-18-881B | C | [FACTORY press] 2000/200012/1222 |
| 2001 | Japan | 1600 M | NB6C | B6-ZE | 5MT, 4AT | all year | unknown | B6MS-18-881B | C | [FACTORY press] 2000/200007/0718c |
| 2001 | Japan | 1600 SP | NB6C | B6-ZE | 5MT, 4AT | all year | unknown | B6MS-18-881B | C | [FACTORY press] 2000/200007/0718c |
| 2001 | Japan | 1800 S | NB8C | BP-VE | 6MT, 4AT | all year | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2001 | Japan | 1800 RS | NB8C | BP-VE | 6MT | all year | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2001 | Japan | 1800 RS-II | NB8C | BP-VE | 6MT | all year | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2001 | Japan | 1800 VS | NB8C | BP-VE | 6MT, 4AT | all year | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2001 | Japan | YS Limited | NB6C | B6-ZE | 5MT, 4AT | from 2000-12-22 | 700 in all | B6MS-18-881B | C | [FACTORY press] 2000/200012/1222; label j1186195500 [SELLER] |
| 2001 | Japan | web-tuned@Roadster (built to order on the web) | NB6C / NB8C | B6-ZE / BP-VE | as the donor | from 2001-02-02 | 370 with S-Wagon, to 2002-04 | unknown | C or D | [FACTORY press] 2001/200102/0201, 2002/200209/0920 |
| 2001 | Japan | Mazdaspeed Roadster (base 1800 RS; exhaust and dampers, release names no ECU change) | NB8C | BP-VE | 6MT | from 2001-05-24 | 200 | BP6D-18-881B/C | D | [FACTORY press] 2001/200105/0524 |
| 2001 | Japan | NR-A (bigger radiator) | NB6C | B6-ZE | 5MT | from 2001-12-13 | unknown | B6MS-18-881B | C | [FACTORY press] 2001/200112/1213 |
| 2001 | Japan | MV Limited (base 1600 SP) | NB6C | B6-ZE | 5MT, 4AT | from 2001-12-18 | 300 planned | B6MS-18-881B | C | [FACTORY press] 2001/200112/1218 |
| 2002 | Japan | 1600 M | NB6C | B6-ZE | 5MT, 4AT | to 2002-06/07 | unknown | B6MS-18-881B | C | [FACTORY press] 2000/200007/0718c |
| 2002 | Japan | 1600 SP | NB6C | B6-ZE | 5MT, 4AT | to 2002-06/07 | unknown | B6MS-18-881B | C | [FACTORY press] 2000/200007/0718c |
| 2002 | Japan | 1800 S | NB8C | BP-VE | 6MT, 4AT | to 2002-06/07 | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2002 | Japan | 1800 RS | NB8C | BP-VE | 6MT | to 2002-06/07 | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2002 | Japan | 1800 RS-II | NB8C | BP-VE | 6MT | to 2002-06/07 | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2002 | Japan | 1800 VS | NB8C | BP-VE | 6MT, 4AT | to 2002-06/07 | unknown | BP6D-18-881B/C | D | [FACTORY press] 2000/200007/0718c |
| 2002 | Japan | NR-A | NB6C | B6-ZE | 5MT | to 2002-06/07 | unknown | B6MS-18-881B | C | [FACTORY press] 2001/200112/1213 |
| 2002 | Japan | MV Limited | NB6C | B6-ZE | 5MT, 4AT | from 2001-12-18 | 300 in all | B6MS-18-881B | C | [FACTORY press] 2001/200112/1218 |
| 2002 | Japan | web-tuned@Roadster (built to order on the web) | NB6C / NB8C | B6-ZE / BP-VE | as the donor | to 2002-04; again from 2002-09-20 | see 2001 | unknown | C or D, then E or F | [FACTORY press] 2002/200209/0920 |
| 2002 | Japan | 1600 M | NB6C | B6-ZE | 5MT, 4AT | from 2002-07-09 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2002 | Japan | 1600 NR-A | NB6C | B6-ZE | 5MT | from 2002-07-09 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2002 | Japan | 1600 SP | NB6C | B6-ZE | 5MT, 4AT | from 2002-07-09 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2002 | Japan | 1800 S | NB8C | BP-VE | 6MT, 4AT | from 2002-07-09 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2002 | Japan | 1800 RS | NB8C | BP-VE | 6MT | from 2002-07-09 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2002 | Japan | 1800 RS-II | NB8C | BP-VE | 6MT | from 2002-07-09 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2002 | Japan | 1800 VS Combination A and B | NB8C | BP-VE | 6MT, 4AT | from 2002-07-09; from August | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2002 | Japan | SG Limited 1600 (base NR-A; an open car) | NB6C | B6-ZE | 5MT | from 2002-12-16 | 400 with the 1800 | B6MW-18-881C/D | E | [FACTORY press] 2002/200212/1216a; parts book A-2 |
| 2002 | Japan | SG Limited 1800 (base RS) | NB8C | BP-VE | 6MT | from 2002-12-16 | 400 with the 1600 | BP6Z-18-881B/D | F | [FACTORY press] 2002/200212/1216a; parts book A-2 |
| 2003 | Japan | 1600 M | NB6C | B6-ZE | 5MT, 4AT | to 2003-09 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2003 | Japan | 1600 NR-A | NB6C | B6-ZE | 5MT | to 2003-09 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2003 | Japan | 1600 SP | NB6C | B6-ZE | 5MT, 4AT | to 2003-09 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2003 | Japan | 1800 S | NB8C | BP-VE | 6MT, 4AT | to 2003-09 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2003 | Japan | 1800 RS | NB8C | BP-VE | 6MT | to 2003-09 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2003 | Japan | 1800 RS-II | NB8C | BP-VE | 6MT | to 2003-09 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2003 | Japan | 1800 VS Combination A and B | NB8C | BP-VE | 6MT, 4AT | to 2003-09 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2002/200207/0709; parts book A-2 [FACTORY] j1235841950 |
| 2003 | Japan | SG Limited 1600 (base NR-A; an open car) | NB6C | B6-ZE | 5MT | from 2002-12-16 | 400 with the 1800 | B6MW-18-881C/D | E | [FACTORY press] 2002/200212/1216a; parts book A-2 |
| 2003 | Japan | SG Limited 1800 (base RS) | NB8C | BP-VE | 6MT | from 2002-12-16 | 400 with the 1600 | BP6Z-18-881B/D | F | [FACTORY press] 2002/200212/1216a; parts book A-2 |
| 2003 | Japan | 1600 M | NB6C | B6-ZE | 5MT, 4AT | from 2003-09-18 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2003/200309/0918 |
| 2003 | Japan | 1600 NR-A | NB6C | B6-ZE | 5MT | from 2003-09-18 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2003/200309/0918 |
| 2003 | Japan | 1600 SP | NB6C | B6-ZE | 5MT, 4AT | from 2003-09-18 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2003/200309/0918 |
| 2003 | Japan | 1800 RS | NB8C | BP-VE | 6MT | from 2003-09-18 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2003/200309/0918 |
| 2003 | Japan | 1800 RS-II | NB8C | BP-VE | 6MT | from 2003-09-18 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2003/200309/0918 |
| 2003 | Japan | 1800 VS Combination A and B | NB8C | BP-VE | 6MT, 4AT | from 2003-09-18 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2003/200309/0918 |
| 2003 | Japan | Roadster Coupe (base 1600 SP) | NB6C | B6-ZE | 5MT | from 2003-10-09 | 179 coupes in all | B6MW-18-881C/D | E | [FACTORY press] 2003/200310/1009; total from ja.wikipedia |
| 2003 | Japan | Roadster Coupe Type S (base 1800 RS) | NB8C | BP-VE | 6MT | from 2003-10-09 | 179 coupes in all | BP6Z-18-881B/D | F | [FACTORY press] 2003/200310/1009; total from ja.wikipedia |
| 2003 | Japan | Roadster Coupe Type A (base 1800 RS) | NB8C | BP-VE | 6MT | from 2003-10-09 | 179 coupes in all; limit 200 | BP6Z-18-881B/D | F | [FACTORY press] 2003/200310/1009; total from ja.wikipedia |
| 2003 | Japan | Roadster Coupe Type E (base 1800 VS B) | NB8C | BP-VE | 4AT | from 2003-10-09 | 179 coupes in all; limit 150 | BP6Z-18-881B/D | F | [FACTORY press] 2003/200310/1009; total from ja.wikipedia |
| 2003 | Japan | web-tuned@Roadster (built to order on the web) | NB6C / NB8C | B6-ZE / BP-VE | as the donor | all year; NB4 version from 2003-10-24 | unknown | unknown | E or F | [FACTORY press] 2003/200310/1015b |
| 2004 | Japan | 1600 M | NB6C | B6-ZE | 5MT, 4AT | all year | unknown | B6MW-18-881C/D | E | [FACTORY press] 2003/200309/0918 |
| 2004 | Japan | 1600 NR-A | NB6C | B6-ZE | 5MT | all year | unknown | B6MW-18-881C/D | E | [FACTORY press] 2003/200309/0918 |
| 2004 | Japan | 1600 SP | NB6C | B6-ZE | 5MT, 4AT | all year | unknown | B6MW-18-881C/D | E | [FACTORY press] 2003/200309/0918 |
| 2004 | Japan | 1800 RS | NB8C | BP-VE | 6MT | all year | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2003/200309/0918 |
| 2004 | Japan | 1800 RS-II | NB8C | BP-VE | 6MT | all year | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2003/200309/0918 |
| 2004 | Japan | 1800 VS Combination A and B | NB8C | BP-VE | 6MT, 4AT | all year | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2003/200309/0918 |
| 2004 | Japan | Roadster Coupe (base 1600 SP) | NB6C | B6-ZE | 5MT | from 2003-10-09 | 179 coupes in all | B6MW-18-881C/D | E | [FACTORY press] 2003/200310/1009; total from ja.wikipedia |
| 2004 | Japan | Roadster Coupe Type S (base 1800 RS) | NB8C | BP-VE | 6MT | from 2003-10-09 | 179 coupes in all | BP6Z-18-881B/D | F | [FACTORY press] 2003/200310/1009; total from ja.wikipedia |
| 2004 | Japan | Roadster Coupe Type A (base 1800 RS) | NB8C | BP-VE | 6MT | from 2003-10-09 | 179 coupes in all; limit 200 | BP6Z-18-881B/D | F | [FACTORY press] 2003/200310/1009; total from ja.wikipedia |
| 2004 | Japan | Roadster Coupe Type E (base 1800 VS B) | NB8C | BP-VE | 4AT | from 2003-10-09 | 179 coupes in all; limit 150 | BP6Z-18-881B/D | F | [FACTORY press] 2003/200310/1009; total from ja.wikipedia |
| 2004 | Japan | Roadster Turbo | NB8C | BP-ZET | 6MT | on sale from 2004-02 (announced 2003-12-24) | 350 planned; 300 delivered per ja.wikipedia | unknown | G | [FACTORY press] 2003/200312/1224b; WM4057 [FACTORY] |
| 2004 | Japan | web-tuned@Roadster (built to order on the web) | NB6C / NB8C | B6-ZE / BP-VE | as the donor | end date unknown | unknown | unknown | E or F; G for the Turbo | [FACTORY press] 2003/200310/1015b, 2003/200312/1224b |
| 2005 | Japan | 1600 M | NB6C | B6-ZE | 5MT, 4AT | to 2005; last build date unknown, NC on sale 2005-08-25 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2003/200309/0918 |
| 2005 | Japan | 1600 NR-A | NB6C | B6-ZE | 5MT | to 2005; last build date unknown, NC on sale 2005-08-25 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2003/200309/0918 |
| 2005 | Japan | 1600 SP | NB6C | B6-ZE | 5MT, 4AT | to 2005; last build date unknown, NC on sale 2005-08-25 | unknown | B6MW-18-881C/D | E | [FACTORY press] 2003/200309/0918 |
| 2005 | Japan | 1800 RS | NB8C | BP-VE | 6MT | to 2005; last build date unknown, NC on sale 2005-08-25 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2003/200309/0918 |
| 2005 | Japan | 1800 RS-II | NB8C | BP-VE | 6MT | to 2005; last build date unknown, NC on sale 2005-08-25 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2003/200309/0918 |
| 2005 | Japan | 1800 VS Combination A and B | NB8C | BP-VE | 6MT, 4AT | to 2005; last build date unknown, NC on sale 2005-08-25 | unknown | BP6Z-18-881B/D | F | [FACTORY press] 2003/200309/0918 |
| 2005 | Japan | Roadster Coupe (left-over orders) | NB6C / NB8C | B6-ZE / BP-VE | as the donor | unknown | within the 179 | unknown | E or F | ja.wikipedia [FORUM]: paint shop fire in 2004-12 ended production |

Notes on (f)
- The change from C to E and from D to F follows the new frame series (300001, June 2002 production), a few weeks before the release of 2002-07-09. A car first registered in summer 2002 can be either: go by the frame number.
- A 2005-03 registered NR-A carried B6MW-18-881D [SELLER] (d1256172875); a 2000-09 registered RS carried BP6D-18-881B [SELLER] (k1238905409).
- ja.wikipedia page used: https://ja.wikipedia.org/wiki/マツダ・ロードスター
