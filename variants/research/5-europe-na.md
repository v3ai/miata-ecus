# Report 5: the NA MX-5 in the UK and Europe, 1990-1998

> Kept as written on 2026-12-31. Some claims were corrected later: see [the NA check](9-check-na.md), [the NB check](10-check-nb.md) and [the findings](../README.md).

Written 2026-12-31. Nothing was measured on a car. **No European Mazda wiring diagram was read:** the one document that would settle everything exists online, but sits behind sites that refuse automated readers (section e). The findings below rest on ECU makers' published pin tables and jumper legends that agree with each other, plus owners who moved the wires and got the car running.

## Short answer
1. **The 1.6 question is settled as far as makers can settle it: the European 90 PS 1.6 (1994/95-1998) has one wire per injector, on 2U, 2V, 2Y and 2Z.** Both of our statements were half right. Injectors are wired like the 1994-95 1.8; the rest (flap airflow meter, pump switched by the meter, throttle switch, fan wire) is like the US 1990-93 car.
2. **A 90 PS 1.6 with the factory immobiliser has its crank signal on 2F, not 2E. Our 1989-95 board ties 2F to ground.** The engine cannot start on it, and the sensor's output is shorted to ground. This is the most important finding.
3. **A 1996-98 European 1.8 with the factory immobiliser has its fuel pump relay on 1V, not 1U.** Our 1996-97 board drives 1U and leaves 1V open: the pump does not run, and the board pulls a wire of unknown purpose (light green/red) to ground.
4. The factory immobiliser works only through the stock ECU. It does not cut the pump, coils or starter itself, so an aftermarket ECU runs the car; only the lamp flashes.

## (a) Variants
"Board" = our current boards: 1989-95 rev 0.27 (version 1989-93 or 1994-95) and 1996-97.

| # | Variant | Dates | Chassis | Engine | Gearbox | ECU number | Plug | Differences from our board's US car | Verdict | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | UK and Europe 1.6, 115 PS | spring 1990 to early 1994 | NA6C(E) | B6-ZE, 85 kW | 5-speed manual | case code B64E, label B64F-18-881, Denso 079700-3032 ("EUROPE, MANUAL"); also B66B-18-881B, 079700-3051 (1994) | 48 | None confirmed. Open: 2F on one Greek-serviced 1992 car (b2); pin list shows a pressure solenoid on 2T (b5) | Works as the US 1989-93 board; check 2E/2F first | medium |
| 2 | Europe 1.6, 90 PS (88 bhp), **no** factory immobiliser | 1994 or 1995 to about Sept 1995 in the UK; later elsewhere | NA6C / NA18 VIN | B6, 66 kW | 5-speed manual | B6HA-18-881 (suffix unknown) | 48 | 2Y, 2Z = injectors 3, 4. Speed signal on 1M. Crank on 2E | **Works with a change:** 1989-93 version plus R38 and R39 and sequential injection | medium-high |
| 3 | Same, **with** factory immobiliser | UK from about Sept 1995 to 1998; also Norway, Spain | same | same | 5-speed manual | case B6HB / B6HBA, label B6HA-18-881; case B6HBB, label B6HA-18-881A, 079700-6152 | 48 | As 2, and **crank signal on 2F instead of 2E** | **Must not be used as it is** (2F is grounded on the board). Works once 2F is freed and joined to 2E | high for 2F; medium for the rest |
| 4 | UK and Europe 1.8, 2-plug ECU | late 1993 / spring 1994 to 1995 | NA8C / NA18 VIN | BP-ZE, 128-133 PS as quoted | 5-speed manual | BPF8 (UK), BPF9-18-881A (mainland Europe) | 48 | None found. Makers sell one unit for all 1994-95 1.8 cars | Works as the US 1994-95 board | medium |
| 5 | Europe 1.8, 3-plug ECU, **no** immobiliser | 1996-97 | same | BP-ZE, 131-133 PS | 5-speed manual | unknown | 64 | None found | Probably works as the US 1996-97 board | low: no such car documented |
| 6 | UK and Europe 1.8, 3-plug ECU, **with** immobiliser | 1996-98 | same | same | 5-speed manual | case BPU2, label BPS9-18-881A / -881B | 64 | **Fuel pump relay on 1V; 1U has another wire (light green/red)** | **Works with a change:** pump output to 1V, 1U left open | high for 1V |
| 7 | 1.8 automatic, mainland Europe | 1994-98, if sold | unknown | BP-ZE | 4-speed automatic | unknown | unknown | unknown | Unknown. German Wikipedia lists it as an option with its own test figures; UK editions were manual only | low |
| 8 | UK BBR Turbo and Le Mans | 1990/91 | NA6C | B6-ZE turbo, 150 bhp | 5-speed manual | stock 1.6 ECU plus BBR add-on computer | 48 | Add-on computer spliced into the harness; how is unknown | **Not plug-in** until the BBR harness is removed | medium |
| 9 | Grey-import Eunos cars in the UK | any | NA6CE, NA8C | see the Japan slice | manual or automatic | B63H (1.6), others | 48 or other | Never had Mazda's factory immobiliser; may carry aftermarket alarms | As the Japanese car | medium |

Sale dates of the 90 PS car disagree: German Wikipedia says from 01/1995 (115 PS built until 01/1994); English Wikipedia and a French encyclopedia say 1994; an MX-5 Owners Club post says it arrived in the UK in 1995 with the immobiliser. MS Labs labels it "94-97". The plug, not the year, has to decide.

## (b) Evidence for each difference

### b1. Injectors on the 90 PS 1.6: four wires
- [MAKER] Alex Engineering (Poland), Speeduino NA manual 2.09, pin table p. 19: 2U "115HP 1+3", 2V "115HP 2+4", **2Y and 2Z "1.6 90HP / 1.8"**. https://alexengineering.pl/wp-content/uploads/2025/11/speeduino-pnp-na-v2-16-18-manual-bt-upgrade-calib-pinout-2.09.pdf
- [MAKER] MS Labs (Greece), legend printed on the Mini MS3 v3 board: "94-97 1.6L" uses the same sequential setting (JP10, JP11) as "94-95 1.8L"; "90-93 1.6L" uses batch. Manual item 35: injectors 1-4 = 2U, 2V, 2Y, 2Z. https://www.mslabs.gr/en/product?product=78 (third picture)
- [FORUM, maker's staff] DIYAutoTune thread "MSPNP on 94+ 1.6", 15 March 2011: "Euro-spec 1.6s after 93, i.e. 94-97, also have sequential injection from the factory". https://www.miataturbo.net/mspnp-55/important-compatibility-info-mspnp-94-1-6-a-45600/
- [FORUM] A pin table headed "1995-98 1.6 90hp / 1989-93 1.6 115hp / 1993-98 1.8" (posted from Norway in 2008): injectors 1-4 on 2U, 2V, 2Y, 2Z. Its origin is not stated. https://www.miataturbo.net/megasquirt-18/i-want-squirt-my-euro-mx5-90hp-questions-19117/
- [FORUM] mxfive.at (Austria): sequential injection is "the only difference" of the 90 PS engine. https://mxfive.at/das-steuergeraet/
- **The other source** (AMP/DIYAutoTune: wiring "similar to the 90-93 US 1.6") is not wrong: it refers to the whole harness, and its 1990-93 unit already had all four injector outputs (same thread, Aug 2010). ME221's "2Y/2Z only on 1995+ loom" fits too.

### b2. Crank signal on 2F
- [MAKER] Alex Engineering p. 3: "CKP source: 1.6 115HP or 90HP non-immo 2E; 1.6 / 90HP with immo 2F". Cam stays on 2G.
- [MAKER] MS Labs legend: CAS jumper differs for "94-97 1.6L" from both other rows (it does not separate cars with and without immobiliser).
- [MAKER] ME221 guide, C.2: "Some late 1995 two-plug cars have one of the CAS signal wires in a different pin ... swap the wires running into pins 2E & 2F. In some cases 2E may not have a wire". https://motorsport-electronics.co.uk/wp-content/uploads/2023/09/ME221_ME442-MX58995-Install-Guide.pdf
- [FORUM, maker's staff] DIYAutoTune, 15 March 2011, correcting its earlier claim that it was the pump wire: "The wire that needs to be moved is wire 2F. It needs to be moved to 2E ... the CKP wire from the CAS ... only Euro market 94-97 with 1.6 and immobilizer."
- [FORUM] Owner of a 1997 1.6 traced it on the ECU's own board, moved 2E to 2F and the engine started. https://www.miataturbo.net/megasquirt-18/ecu-pinout-1600-a-91334/
- **Disagreements:** MS Labs' builder says *all* European 1.6 cars use 2F, after a "friend's EU-spec 92" (quoted in https://www.miataturbo.net/megasquirt-18/diypnp-install-inital-tuning-56208/). In that same thread a 1996 car without immobiliser had the crank on 2E, and its 2F wire ended in an unused small connector near the ECU. So: **never decide by year; test which of 2E and 2F reaches the cam angle sensor.**
- What 2E carries on immobiliser cars is unknown. Some have no wire there. It may be the immobiliser's data wire [INFERRED from the unused connector; not confirmed].

### b3. Fuel pump on 1V (1996-98 1.8)
- [MAKER] ME221 96-97 guide, 2.1 and pin table: "If you do not have fuel pump operation, you may have a Euro spec ECU ... solder bridge labelled FP_EURO"; "1U/1V Fuel Pump Relay (1V by FP_EURO)". https://motorsport-electronics.co.uk/wp-content/uploads/2023/09/ME221_ME442-MX59697-Install-Guide.pdf
- [MAKER] ME221 9697 hardware manual, heading "European Immobilised Fuel Pump": move the wire in 1V to 1U, "swap these wires if one is already in 1U". It calls this rare. https://motorsport-electronics.co.uk/wp-content/uploads/2023/09/ME221_MX5_9697-Hardware-Manual.pdf
- [MAKER] MS Labs Basic MS3 96-97: "Selectable low-side fuel pump (w/immobiliser; w/o immobiliser)". https://mslabs.gr/en/product?product=13
- [FORUM] Swedish 1997 1.8 with Temic immobiliser: 1U was light green/red, the pump relay was on 1V (light green); moving it made the car start. https://www.miataturbo.net/ecus-tuning-54/removing-immobiliser-stock-ecu-88380/
- US cars have no wire on 1V (viewer/pins.py). The purpose of the light green/red wire on 1U is unknown.

### b4. Immobiliser
- **Parts:** Temic unit BH4A-675-G2 / -G2A / -G2B (3x0980) or KB94-675-G2 (3x3998), on Mazdas of 1995 to about 1998. [SELLER] https://ecu.eu/mazda/immobilizer-ecu/immobilizer-system-temic-272. ECU, unit and key are coded as a set. [SELLER] https://www.autolinkmx5.com/ecu-b6hb-with-temic-immobiliser-set-mazda-mx-5-mk1-16-8304-p.asp
- **How it acts:** the ECU cuts fuel and spark. Without an answer the stock ECU starts and dies after 2-4 seconds. [FORUM: thread 88380; MX-5 Owners Club 74151*] [snippet only, Mazda's 1995 supplement] the unit "actuates the ECM to carry out the fuel cut-off and the ignition cut-off".
- **With another ECU:** the car runs; the lamp may flash. Unplug the unit, or cut the blue/black wire from unit terminal M to cluster 2N. [MAKER, Alex Engineering p. 15; FORUM 88380]
- **Wire to the ECU:** blue, screened with grey, per one owner*. Cavity unknown. On the 2001 system Mazda lists battery voltage on this line with the key on (terminal A) [FACTORY, 2001 MX-5 manual section 09-14, http://www.quadesl.com/pdf/immoblizer.pdf; a later system, not the Temic one].
- **Dates:** a club member who phoned Thatcham reports certification of the Temic system in September 1995; before that Mazda UK fitted a touch-key unit at its import centre (from about 1994), which is separate from the ECU as far as described*. Another post gives serial 300001 onwards*. Code P1602 = no communication between ECU and unit, and cars of this age flash four-digit codes*.

### b5. Other cavities on the 90 PS 1.6
| Cavity | What sources say | Agreement |
|---|---|---|
| 1C | Starter signal, and the makers feed the pump from here after pulling the ST SIGN fuse, as on 1990-93 (Alex p. 19, MS Labs "FPUMP" same as 90-93) | Conflict: the 2008 table puts a fuel pump relay on **2T** |
| 1R / 1L | Fan relay on 1R, as on 1990-93 (Alex, MS Labs, ME221) | Conflict: the 2008 table has the relay on 1L and a temperature switch on 1R |
| 1M | Speed signal (Alex: "1.6 90HP / 1.8 130HP"; 2008 table) | Agree. US 1990-93 has no wire |
| 1N, 2L | Idle and full-throttle switches, no sensor on manual cars | Agree |
| 2N | One-wire oxygen sensor, red/blue (MS Labs manual item 34) | The 2008 table says heated |
| 2O, 2P | Flap meter with seven wires, air temperature inside it (MS Labs manual) | Agree |
| 2H, 2R | 2008 table: two fuel pressure solenoids, high and low temperature | Single source |
| 2F | 2008 table: "Knock sensor ??" | Its author did not know; b2 explains it |
| 2S | 2008 table: intake air control solenoid, also on the 115 PS car | Single source; US cars have no wire |
| 2T on the **115 PS** car | 2008 table: fuel pressure solenoid | Single source; US cars have no wire. If true, our pump output would drive that solenoid, not the pump |
| A/C | Stock 90 PS ECU "does not support A/C" (Alex product page) | Single source |
| Tachometer | Some late-1995 2-plug cars need it on 1F (ME221 C.1) | Single source |

### b6. What was asked and not found
- **No catalytic converter / oxygen sensor; Swiss, Swedish versions; dim-dip; rear fog lights:** no source found that ties any of them to the ECU. Unknown, not "no difference". An Austrian site notes that the European B64E ECU has a barometric sensor on its board that Japanese ones lack (mxfive.at): no effect on the plug.
- **BBR:** the kit used a piggyback ECU for fuel control; about 850 cars in 1990-91 [snippet only, carandclassic.com C1422065; 850 also at twwhiteandsons.co.uk]. An owners' post says 500*. Its wiring is undocumented in what I found.

\* From forum.mx5oc.co.uk, read before the site-rules correction arrived; see section e.

## (c) Dangers
1. **1989-95 board, either version, in a 90 PS 1.6 with immobiliser: 2F is ground on the board, crank signal on the car.** No start. Our README calls the sensor output open collector, so a short to ground should not hurt it [INFERRED; not tested]. **Proposal:** make 2F a link: ground for the 1994-95 1.8 only, crank input for these cars. Never ground it on 1.6 cars.
2. **1989-93 version in any 90 PS 1.6:** injectors 3 and 4 stay shut, because R38 and R39 are not fitted. Two cylinders run without fuel. Fit both and select sequential. INSTALL's warning that 2Z is a gearbox wire on automatics still holds for other cars.
3. **1996-97 board in an immobiliser 1.8:** the pump output pulls 1U down. If that wire has 12 V straight from a feed, the driver is shorted; its purpose is unknown, so cut or unpin 1U. **Proposal:** a link that moves the pump output from 1U to 1V.
4. **1.8-type units in a 90 PS 1.6:** DIYAutoTune says its 1994-95 or 1996-97 unit "will badly damage the ECU" in one of these cars, without giving the reason. I compared our 1994-95 version cavity by cavity and found no such path except 2F, but the sources conflict on 1L, 1R, 2R, 2S and 2T. Treat our 1994-95 version as not allowed there.
5. **Two-plug unit on a three-plug harness:** SPS Motorsport warns of immediate destruction. Sell by plug count, never by year: 1.6 cars kept two plugs to the end, while 1.8 cars changed for 1996.
6. **ST SIGN fuse:** ME221 and MS Labs say their ECU is damaged if this fuse stays in. That is because their pump output sits on 1C. Our board only senses 1C, so it does not apply to us [INFERRED from our README].
7. **BBR cars:** an unknown computer is spliced into the harness. Do not plug in.

## (d) Corrections for our documents
| Where | Problem |
|---|---|
| boards/mother/1989-95/README.md, 2F "AFM ground", tied to GND for every version | Wrong for European immobiliser 1.6 cars: crank signal. Needs a link or a clear exclusion |
| same, 2Z "never fit R39 there" and 2Y "empty until the car has one wire per injector" | Add: the European 90 PS 1.6 comes with one wire per injector from the factory |
| INSTALL.md line 316, quickstart/1996-97.md line 76 ("the ECU switches it on 1U") | Not on European immobiliser cars: 1V |
| INSTALL.md line 328 ("may flash its security light") | True, but incomplete: on NA cars the immobiliser also means a moved wire (2F or 1V) |
| review/2026-11/kb/pinouts/PIN-9697-B, item 8 and PIN-9697-A, item 7 ("no immobiliser") | US only. European 1996-98 cars have one, tied to the ECU |
| Year labels in README.md and the quick starts | "1989-93 = pairs, 1994-95 = 1.8" fails in Europe, where a two-plug 1.6 was sold until 1998 |

## (e) Unknowns, and what to look up by hand
**Most valuable single document:** Mazda's MX-5 Workshop Manual Supplement of 1995 (49 pages; it has B6 and BP sections, each with a system wiring diagram and ECM terminal voltages, and says the ECM was changed for the immobiliser). Search excerpts only; the pages were not read.
- https://www.manualslib.com/manual/827399/Mazda-Mx-5.html (the 1995 supplement), /805260 (120 pages), /814242 (743 pages)
- https://manualzz.com/doc/6286234/mazda-mx-5-1995-workshop-manual
- Its index names Mazda's own wiring books: **5333-10-94L and 5360-10-95 (Europe), 5334-10-94L and 5361-10-95 (UK)**, and the immobiliser manual **1503-10-95A**. Worth buying second-hand.

Questions for those pages: (1) 2E and 2F on the 1.6 with immobiliser; (2) 1U and 1V on the 1.8, and what light green/red is; (3) 1L, 1R, 2H, 2J, 2R, 2S, 2T on the 90 PS 1.6; (4) the same for the 115 PS car; (5) whether the last two-plug 1.8 cars had an immobiliser; (6) oxygen sensors, pulley crank sensor and EGR on the European 1996-98 1.8; (7) any automatic.

Other pages to open by hand, because the site shuts out automated readers or refused the request: mx5nutz.com thread 360938 "Pinout Ecu 90 Hp"; mighty5s.com thread 2271 (a 1997 UK car with the 1U/1V swap, excerpt only); MX-5 Owners Club threads 37150, 79514, 90133, 83088, 93393, 98209, 81296; partsouq.com and amayama.com for the ECU numbers; miata.net showthread 492297.

**Use of sites that shut out automated readers.** Before the correction I read pages from forum.mx5oc.co.uk (threads 74151, 68786, 135677, 102837, 91403 and search result lines), and requested pages from manualslib.com, forum.miata.net, mx5nutz.com and mighty5s.com. The last four gave no usable content. Facts from the club forum are marked *; none of them carries a pin finding. Pages fetched but not yet read were deleted. I also looked in the Wayback Machine's index for the manualzz page and for mellens.net: the first lookup listed no manualzz copy, the second was refused (too many requests). No archived page was opened.

## (f) Year by year
"Electrics as" gives the row number in table (a). Rows 2/3 and 5/6 split on the immobiliser, which in the UK starts about September 1995. All manual unless stated. Sources: **W** = T W White & Sons, UK dealer, twwhiteandsons.co.uk [SELLER]; **D** = de.wikipedia.org/wiki/Mazda_MX-5_NA; **E** = en.wikipedia.org NA article; **F** = autoencyclopedie.com; **H** = hagerty.co.uk; **M** = mx5global.com; **G** = search excerpt only.

| Year | Market | Variant / edition | Chassis | Engine | Gearbox | Built / sold (dates) | Number | ECU no. | Electrics as | Source + tag |
|---|---|---|---|---|---|---|---|---|---|---|
| 1990 | UK, Europe | 1.6 (base) | NA6C(E) | 1.6, 115 PS | 5-speed manual | on sale from spring 1990 | unknown | B64E (B64F-18-881) | 1 | D, H [FORUM] |
| 1990 | UK | BBR Turbo (dealer conversion) | NA6C(E) | 1.6 turbo, 150 bhp | 5-speed manual | 1990-91 | 850 (W, G); 500 per an owner* | stock + BBR add-on | 8 | W [SELLER], G |
| 1991 | UK, Europe | 1.6 (base) | NA6C(E) | 1.6, 115 PS | 5-speed manual | all year | unknown | B64E (B64F-18-881) | 1 | D, H [FORUM] |
| 1991 | UK | BBR Turbo (dealer conversion) | NA6C(E) | 1.6 turbo, 150 bhp | 5-speed manual | 1990-91 | 850 (W, G); 500 per an owner* | stock + BBR add-on | 8 | W [SELLER], G |
| 1991 | UK | Limited Edition (green, tan leather) | NA6C(E) | 1.6, 115 PS | 5-speed manual | 1991 | 250 | unknown | 1 | W, M |
| 1991 | Europe | Limited Edition, all markets | NA6C(E) | 1.6, 115 PS | 5-speed manual | 1991 | 2,290 | unknown | 1 | F |
| 1991 | Germany | Limited Edition | NA6C(E) | 1.6, 115 PS | 5-speed manual | 1991 | 500 | unknown | 1 | D; number G |
| 1991 | UK | Le Mans (BBR turbo) | NA6C(E) | 1.6 turbo, 150 bhp | 5-speed manual | 1991 | 24 (another count: 22) | stock + BBR add-on | 8 | W, M, E |
| 1992 | UK, Europe | 1.6 (base) | NA6C(E) | 1.6, 115 PS | 5-speed manual | all year | unknown | B64E (B64F-18-881) | 1 | D, H [FORUM] |
| 1992 | UK | SE | NA6C(E) | 1.6, 115 PS | 5-speed manual | 1992 | unknown | unknown | 1 | W |
| 1992 | Germany | Limited Edition, second run | NA6C(E) | 1.6, 115 PS | 5-speed manual | 1992 | 750; other sources know only the 500 of 1991 | unknown | 1 | G |
| 1993 | UK, Europe | 1.6 (base) | NA6C(E) | 1.6, 115 PS | 5-speed manual | all year | unknown | B64E (B64F-18-881) | 1 | D, H [FORUM] |
| 1993 | France | Cuir et Bois (black, BBS wheels) | NA6C(E) | 1.6, 115 PS | 5-speed manual | 1993 | unknown | unknown | 1 | F |
| 1993 | UK | 1.8i, 1.8iS | NA8C / NA18 VIN | 1.8, 132 bhp | 5-speed manual | late 1993 per H; 1994 per others | unknown | BPF8 | 4 | H |
| 1994 | Europe | 1.6, 115 PS (last cars) | NA6C(E) | 1.6, 115 PS | 5-speed manual | built until 01/1994 | unknown | B64E; B66B-18-881B | 1 | D; number G |
| 1994 | Europe | 1.6, 90 PS | NA6C / NA18 VIN | 1.6, 90 PS | 5-speed manual | 1994 per E, F; 01/1995 per D | unknown | B6HA | 2 | E, F against D |
| 1994 | UK | 1.8i, 1.8iS | NA8C / NA18 VIN | 1.8, 130 bhp | 5-speed manual | all year | unknown | BPF8 | 4 | H |
| 1994 | Europe | 1.8 | NA8C / NA18 VIN | 1.8, 131 PS | 5-speed manual | from 02/1994 | unknown | BPF9-18-881A | 4 | D; number G |
| 1994 | Mainland Europe | 1.8 automatic | unknown | 1.8, 131 PS | 4-speed automatic | optional, dates unknown | unknown | unknown | 7 | D |
| 1995 | UK, Europe | 1.6, 90 PS | NA6C / NA18 VIN | 1.6, 90 PS (88 bhp) | 5-speed manual | from early 1995 | unknown | B6HA, then B6HB (B6HA-18-881) | 2, then 3 | D |
| 1995 | UK, Europe | 1.8i, 1.8iS (UK names) | NA8C / NA18 VIN | 1.8, 131 PS | 5-speed manual | all year | unknown | BPF8 (UK), BPF9 (EU) | 4 | D, H |
| 1995 | Mainland Europe | 1.8 automatic | unknown | 1.8, 131 PS | 4-speed automatic | optional, dates unknown | unknown | unknown | 7 | D |
| 1995 | UK | California (yellow) | NA8C / NA18 VIN | 1.8, 130 bhp | 5-speed manual | 1995 | 300 (Mazda UK says 100 sold, G) | unknown | 4 | W |
| 1995 | UK | Gleneagles | NA8C / NA18 VIN | 1.8, 130 bhp | 5-speed manual | 1995 | 400 | unknown | 4 | W |
| 1995 | Germany, Switzerland | Sunracer (yellow) | NA6C / NA18 VIN | 1.6, 90 PS | 5-speed manual | 1995 | 500 (Germany), G | unknown | 2 or 3 | D; engine, number G |
| 1995 | Austria | Yellow | unknown | unknown | 5-speed manual | 1995 | unknown | unknown | 2 or 3 | G |
| 1996 | UK | 1.6i | NA6C / NA18 VIN | 1.6, 88 bhp | 5-speed manual | all year | unknown | B6HB (B6HA-18-881) | 3 | autolinkmx5.com [SELLER] |
| 1996 | Mainland Europe | 1.6, 90 PS | NA6C / NA18 VIN | 1.6, 90 PS | 5-speed manual | all year | unknown | B6HA-18-881 / -881A | 3 (2 if no immobiliser) | D; nipponteile.de [SELLER] |
| 1996 | UK | 1.8i, 1.8iS | NA8C / NA18 VIN | 1.8, 131 PS | 5-speed manual | all year | unknown | BPU2 (BPS9-18-881) | 6 | autolinkmx5.com [SELLER] |
| 1996 | Mainland Europe | 1.8 | NA8C / NA18 VIN | 1.8, 131 PS | 5-speed manual | all year | unknown | unknown | 6 (5 if no immobiliser) | D |
| 1996 | Mainland Europe | 1.8 automatic | unknown | 1.8, 131 PS | 4-speed automatic | optional, dates unknown | unknown | unknown | 7 | D |
| 1996 | UK | Monaco | NA6C / NA18 VIN | 1.6, 88 bhp | 5-speed manual | 1996 | 450 | unknown | 3 | W |
| 1996 | UK | Merlot | NA8C / NA18 VIN | 1.8 | 5-speed manual | 1996 | 600 | unknown | 6 | W |
| 1996 | Germany | Cosmo (Merlot Mica) | unknown | unknown | 5-speed manual | 1996 | about 500, G | unknown | 3 or 6 | D |
| 1996 | France | Novamag | NA6C / NA18 VIN | 1.6, 90 PS | 5-speed manual | 1996 | 50 | unknown | 2 or 3 | F (M found no proof of any French edition) |
| 1997 | UK | 1.6i | NA6C / NA18 VIN | 1.6, 88 bhp | 5-speed manual | to the end of production | unknown | B6HB (B6HA-18-881) | 3 | autolinkmx5.com [SELLER] |
| 1997 | Mainland Europe | 1.6, 90 PS | NA6C / NA18 VIN | 1.6, 90 PS | 5-speed manual | all year | unknown | B6HA-18-881 / -881A | 3 (2 if no immobiliser) | D; nipponteile.de [SELLER] |
| 1997 | UK | 1.8i, 1.8iS | NA8C / NA18 VIN | 1.8, 131 PS | 5-speed manual | all year | unknown | BPU2 (BPS9-18-881) | 6 | autolinkmx5.com [SELLER] |
| 1997 | Mainland Europe | 1.8 | NA8C / NA18 VIN | 1.8, 131 PS | 5-speed manual | all year | unknown | unknown | 6 (5 if no immobiliser) | D |
| 1997 | Mainland Europe | 1.8 automatic | unknown | 1.8, 131 PS | 4-speed automatic | optional, dates unknown | unknown | unknown | 7 | D |
| 1997 | UK | Dakar | NA8C / NA18 VIN | 1.8 | 5-speed manual | 1997 | 400 | unknown | 6 | W |
| 1997 | UK | Harvard | NA8C / NA18 VIN | 1.8 | 5-speed manual | 1997 | 500 | BPU2, read on a 1997 car | 6 | W; autolinkmx5.com [SELLER] |
| 1997 | UK | Monza | NA6C / NA18 VIN | 1.6, 88 bhp | 5-speed manual | May to Sept 1997 | 800 | unknown | 3 | W |
| 1997 | UK | Classic | NA8C / NA18 VIN | 1.8 | 5-speed manual | 1997 | 400 | unknown | 6 | W |
| 1997 | Germany | Classic (night blue, silver, black) | unknown | unknown | 5-speed manual | 1997 | unknown | unknown | 3 or 6 | D |
| 1997 | France | Jazz Festival | unknown | unknown | 5-speed manual | 1997 | unknown | unknown | 3 or 6 | F |
| 1998 | UK | Berkeley | NA8C / NA18 VIN | 1.8 | 5-speed manual | 1998, last NA cars | 400 | unknown | 6 | W, E, M |
| 1998 | Europe | 1.6, 90 PS and 1.8, remaining stock | as 1997 | as 1997 | 5-speed manual | D gives 04/1998 as the end | unknown | as 1997 | 3, 6 | D |

**Gaps in this list:** editions in Italy, Spain, the Netherlands, Belgium, Scandinavia and Ireland were not found. Base-model numbers per country were not found. Which editions had which ECU is inferred from engine and year, except the Harvard.
