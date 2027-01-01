# 8: ECU part numbers across all markets, and what makers of plug-in ECUs say fits

> Kept as written on 2026-12-31. Some claims were corrected later: see [the NA check](9-check-na.md), [the NB check](10-check-nb.md) and [the findings](../README.md).

Paper research, 2026-12-31. Nothing was measured on a car.

**How the sources were read**
- **CATCAR** = Mazda's parts catalogue as shown on catcar.info, which allows readers. I read Europe 08/1992 to 12/1997. The site then stopped answering, so Europe NB, all US years, "general" markets and its Japan section are **not read**. Early on I fetched pages about every 5 s, faster than the 10 s the site asks for; I later slowed to 10-15 s.
- **JP-CARPARTS** = Mazda's Japanese parts catalogue on jp-carparts.com. I read about 200 pages **before** checking its robots.txt, which shuts out automated readers. I stopped when I found out. Facts resting on it are marked **[FACTORY, by hand]**: confirm them by hand before relying on them.
- **"snippet only"** = I saw a search result, not the page.
- Mazda's catalogue dates are YYMMDD; "NA18**300001" are the catalogue's European chassis numbers.

## (a) Variants

Reports 1-7 have the cavity detail. This table joins ECU number, dates and verdict.

| Variant | Dates, chassis | Engine, gearbox | ECU number (Denso) | Plug | Differences from the US board's car | Verdict | Confidence |
|---|---|---|---|---|---|---|---|
| US 1.6 manual | 1989-93 | B6 | B61P-18-881, 881A, 881B (B: 079700-2385) | 48 | None | Works | High |
| US California 1993 | 1993 | B6 | B6AW-18-881 | 48 | One wire per injector, 2Y and 2Z used | Works with a change | High on wires |
| US 1.6 automatic | 1990-93 | B6 | B64J-18-881 | 48 | 2M throttle sensor, 2Z gearbox computer | Works with a change; gearbox unknown | High on wires |
| US 1.8 | 1994 / 1995 | BP | BPE8 (079700-4562, -5461) / BPL9, BPL9-B | 48 | 1995.5: tachometer from the ECU | Works | High |
| US 1.8 OBD2 | 1996 / 1997 | BP | BPS1-A, B (B: 079700-6732) / BP3A-A, B (079700-8091, -8093) | 1/3/4 | None | Works | High |
| US 1.8 | 1999 / 2000 | BP-4W | BP4W-A, B, C, BP4X-B AT (our R18) / BP5R federal MT, BP5T California MT (279700-0891), BP5S AT | 1/2/3 | None | Works | High |
| US VVT, Mazdaspeed | 2001-05 | BP-Z3, turbo | BP6F for 2001-02 (report 2); I found no catalogue page | 72 | Turbo: 4D, 4E and 4R differ | See report 2 | - |
| Japan NA6CE manual | 1989-06 to 1993-07 | B6 120 PS | B63H-18-881B to 1990-04-04 (chassis 115977), then 881C | 48 | Small; see report 3 | Works | High |
| Japan NA6CE automatic | 1990-93 | B6 | B66B-18-881B, plus gearbox computer B64J-18-780A, then 780B | 48 | As US automatic | Works with a change | High on number |
| Japan NA8C Series 1, 1.5 | 1993-08 to 1995-07 | BP 130 PS, **MT and AT share one ECU** | BPF3-18-881, A, B | 48 | Tach on 1F late in the run (report 3) | Works, with a tach change late | High |
| Japan NA8C Series 2 | 1995-08 to 1997 | BP, MT and AT | BPS5-18-881A (079700-6741) | 1/3/4 | Fewer wires | Works | High |
| Japan NB6C, NB8C 1998-2000 | 1997-12 to 2000-06 | 1.6, 1.8 | B6MC-881B (279700-0071); BP5A-881B (279700-0061) | 1/2/3, green | See report 4 | See report 4 | High on number |
| Japan NB6C 2000-07 on | 2000-06 to 2002 | 1.6 | **B6MS-881B (279700-1192): still the old plug** | 1/2/3, green | Not the 2001-05 plug | **Use the 1999-2000 family, never the 2001-05 board** | Medium-high |
| Japan NB6C later | to 2005 | 1.6 | B6MW-C, D (279700-1943, -1944) | 72, white | No VVT | See report 4 | Medium |
| Japan NB8C 2000-07 on | 2000-2005 | BP-VE VVT | BP6D-B, C (279700-1183), BP6Z-B (279700-1932) | 72, white | See report 4 | See report 4 | Medium-high |
| Europe 1.6, 115 PS | 08/1992 to 1993 | B6 | **B64F-18-881A** (B64F-881: 079700-3030) | 48 | Same sensor and coil family as US 1.6. Two injector wires or four: **unknown** | Probably works; check 2Y and 2Z | Medium |
| Europe 1.6, no immobiliser, to 1995-08 | 12/1994 to 1995-09-01 | B6 90 PS | **B6GP-18-881B** (079700-6141) | 48 | Flap airflow meter. Report 5: four injector wires | Works with a change | Medium |
| Europe 1.6, 1995-09 on | chassis 300001 on | B6 90 PS | No immobiliser: B6GP-B, C. Immobiliser: **B6HA-18-881, A** | 48 | New harness; crank signal on **2F** with immobiliser (report 5) | **Not without a change: our board grounds 2F** | Medium-high |
| Europe 1.8 | 09/1993 to 1994 | BP | **BPF9-A** ("CED"), **BPJ1-A, B** ("except CED") | 48 | Hot-wire meter, same sensors as US 1994 | Probably works | Medium |
| Europe 1.8 | 12/1994 to 1995-09-01 | BP | **BPR5, A** ("with C.E.D."), **BPR6, A** ("without") | 48 | As above | Probably works; check crank wire 2E or 2F | Medium |
| Europe 1.8, immobiliser | 1995-09-01 to 1997 | BP | **BPS9-A, B**; **BPU1-A** to 1996-07 ("without C.E.D.") | 1/3/4 | Fuel pump on **1V**, not 1U; immobiliser data on 1S | **Needs a fuel pump change** | High |
| Europe 1.8, no immobiliser | 1995-09-01 to 1997 | BP | **BPSA-18-881** | 1/3/4 | Pump cavity not proven | Check 1U and 1V with a meter | Medium |
| Australia 1.8 | 1996-97 | BP | Unknown | 1/3/4 | Pump on **1V**, 1U empty, **no immobiliser wire listed** | **Needs a fuel pump change** | Medium: one tuner's table |
| Europe NB 1998-2000 | 1998-2000 | 1.6, 1.8 | B6MM-A (279700-0111); BP5D-A, B (A: 279700-0101) | 1/2/3 | Pump on **3P**, not 3N | **Needs a fuel pump change** | High |
| Europe NB 2001-05 | 2001-05 | 1.6, 1.8 VVT | B6MU-B (279700-1242), B6NA (279700-2100); BP6J-B, C (C: 279700-1223) | 72 | Pump on 2M; main relay differs (report 6) | See report 6 | Medium, numbers from sellers |

## (b1) Stock ECU numbers: sources

### Europe, NA. All [FACTORY], CATCAR, figure 6600

| Catalogue | Number | Mazda's note | Dates and chassis |
|---|---|---|---|
| AENA02, from 08/1992, 1.6 | B64F-18-881A | none | whole catalogue |
| AENA03, from 09/1993, 1.8 | BPF9-18-881A | "EGI-CED" | whole |
| | BPJ1-18-881A, replaced by 881B | "EGI-EXC.CED" | whole |
| AENA04, from 12/1994, 1.6 | B6GP-18-881B, replaced by C | without immobiliser | B to 1996-09-23 (310298), then C |
| | B6HA-18-881, replaced by A | with immobiliser | to 1996-11-01 (311134), then A |
| AENA04, 1.8 | BPR5-18-881, then A | with C.E.D. | change 1994-12-05 (200022); ends 1995-09-01 |
| | BPR6-18-881, then A | without C.E.D. | same |
| | BPS9-18-881A, replaced by B | with immobiliser | A 1995-09-01 to 1997-01-06 (312661), then B |
| | BPU1-18-881A | with immobiliser, without C.E.D. | 1995-09-01 to 1996-07-01 (308512) |
| | BPSA-18-881 | without immobiliser | 1995-09-01 (300001) on |

- **What "C.E.D." means is unknown.** It separates two 1.8 ECUs from 1993 to 1996. The body, harness and sensors I checked do not split the same way, so it looks like an emission or tuning version, not a wiring one [INFERRED].
- The catalogue shows no automatic ECU for these European cars.
- No European catalogue before 08/1992 is on the site, so I have no Mazda listing for the 1990-92 European 1.6. Report 5 gives B64F-18-881 (079700-3032) from labels.

### The European break of 1 September 1995 [FACTORY], CATCAR, figures 0900, 6600, 6701
Three things change on one day, at chassis NA18**300001 / NA18*2207238:
1. The immobiliser appears: unit KB94-67-5G2A (now BH4A-67-5G2B), antenna coil BD7F-66-939A.
2. The engine harness changes: 1.6 from NA12-67-070E / NB58-67-070A to NB45-67-070B; 1.8 from NB17-67-070B to NB47-67-070A.
3. The ECU changes: see above.

**The same harness serves cars with and without an immobiliser.** The only part that differs is a small "short connector": NB45-67-SC0 with, NB46-67-SC0 without. So the harness probably carries both sets of wires, and the short connector joins the right ones [INFERRED]. That fits an owner's 1997 car with a wire on both 1U (light green/red) and 1V (light green), where the pump was on 1V ([miataturbo](https://www.miataturbo.net/megasquirt-18/fuel-pump-wont-run-89980/)) [FORUM]. Report 2 found the same pattern on US 2003-05 cars (2O and 2M). Report 5 cites a 1996 car without immobiliser whose 2F wire ended in an unused small connector, which also fits: the short connector may move the crank signal between 2E and 2F.

### European 1.6: same engine harness from 1992 to 1995
NA12-67-070E (no ABS) is listed both in the 08/1992 catalogue with ECU B64F, and in the 12/1994 one until 1995-09-01 with ECU B6GP [FACTORY], figure 6701. The separate injector branch did change: NA01-67-080C, then NA36-67-080. If the later car has four injector wires at the ECU plug (report 5), the 1992-93 car's engine harness may have them too, **as the 1993 California car does** [INFERRED]. Check 2Y and 2Z on a 1992-93 European 1.6.

### Japan, NA [FACTORY, by hand], JP-CARPARTS
- **B63H-18-881B to 881C:** 1990-04-04, chassis NA6CE-115977.
- **B66B-18-881B:** automatic, all years. Gearbox computer B64J-18-780A to 1990-04-01 (115771), then 780B.
- **BPF3-18-881, A, B:** same number for manual and automatic; the automatic adds its own computer BPF4-18-9E1A.
- **BPS5-18-881A:** Series 2, 1995-08 on.
- Supported by labels and an owner's list: [sat-robotics](https://sat-robotics.com/roadster_ecu_info/) [FORUM].
- One number can hide different boards: an owner found two circuit boards (079721-6521 and 079721-8090) in ECUs both labelled BPS5-18-881A ([minkara](https://minkara.carview.co.jp/userid/105378/blog/47755748/)) [FORUM].

### NB and US, not from a catalogue
- **US:** B61P, BPE8, BPL9, BPS1, BP4W, BP5R, BP5T, BP5S and chassis ranges come from a miata.net thread, **snippet only**. BP5R federal and BP5T California both start at chassis NB353*138751.
- **Japan NB labels:** from report 4's photographs. An owner ran a 2001 NB6C ECU (B6MS-881B) in a 1998 car made for B6MC-881B without changes ([minkara](https://minkara.carview.co.jp/userid/1876755/car/1401452/5975674/note.aspx)) [FORUM], which confirms the same plug.
- **Conflict:** the sat-robotics list gives NB2-era 1.6 manuals a white plug and automatics a green one. Report 4's label shows B6MS for both on the green plug. Look at the plug before choosing a board.
- **Europe NB:** B6MM, B6MU, B6NA, BP5D, BP6J with Denso numbers: German and Portuguese sellers, **snippet only** [SELLER]. BP5D and B6MM are also named as the stock cases in [Alex Engineering's NB manual](https://alexengineering.pl/wp-content/uploads/2025/11/speeduino-pnp-nb-manual-eng-bt-upgrade-calibration-pinout-2.09.pdf) [MAKER]. A carlabimmo thread has a 2002 1.6 with B6MM, so B6MM may run later than 2000 [FORUM].
- **Sold for the wrong cars:** B64E-18-881A is advertised as an NB 1.6 ECU, but report 5 finds B64E on the case of the first European NA 1.6 (label B64F-18-881). BP01-18-881 advertised as 2004-05 does not fit the pattern either [SELLER, snippet only].

## (b2) Other parts that show electrical changes

| Part | On 1.6 cars | On 1.8 cars to 1997 | What it tells us |
|---|---|---|---|
| Airflow meter | B6S7-13-210A flap: Japan NA6CE, Europe 1.6 1992-93 | B6BF-13-215 hot wire: Europe 1.8 | Europe and Japan use the same two types |
| Throttle sensor | B630-18-911 (switch type): Japan NA6CE MT, Europe 1.6. Automatic: B6S8-18-911 | JE50-18-911 | European and Japanese 1.6 manuals have the on/off switch |
| Crank/cam sensor | B61P-18-230, then 230A (Japan: 1992-04-08, chassis 164693) | BPE8-18-230 | Same sensor in every market I read |
| Coil pack | B61P-18-10XB, XC (1990-05-21), XD (1991-08-01) | BPE8-18-10XA, then XB, XC | XA four wires, XB three wires (snippet only). Three wires means the ECU drives the tachometer |
| Injector | B6S7-13-250 | BP06-13-250 | Same in every market I read |
| Oxygen sensor | B61R-18-861A | BPE8-18-861A, then BP3A-18-861 on 1996-07-30 in Japan **and** Europe | One sensor only |
| Fuel pump relay | N236-18-821 | B577-18-821A | Same in every market I read |
| Main relay | B6S8-18-811, then B5B4-18-811 on 1996-07-01 in Japan and Europe | same | Worldwide running change |

I read Japan and Europe only, not the US pages. Japan: [FACTORY, by hand]; Europe: [FACTORY], CATCAR figures 1330, 1364, 1800, 6600.

**Japanese harness changes, 1.6:** manual N002-67-070F, G (1989-12-01, 108336), N007-67-070 (1991-08-01, about 150229), 070A (1992-05-01, 165595). Automatic N005-67-070A, N011-67-070 (1991-08-01), 070A (1992-05-01). Series 2: new main relay 1996-07-01, new alternator 1996-11-01, separate regulator 1997-02-01. [FACTORY, by hand] I cannot say which of these touch the ECU plug.

## (b3) What the ECU makers say

| Maker | Fits, in its own words | Excludes | Per-market change |
|---|---|---|---|
| **ME221 / ME442** [MAKER] | 1989-95, 1996-97, 1999-2000, 2001-05 incl. turbo; 1.6 and 1.8 | - | 1996-97: pump 1U, or **1V on European cars**. 1999-2000: **3N or 3P**, "Immob / No Immob". 2001-05: drives 2M and 2O together. **US cars: cut wire 4AF**, or the engine runs on. Late 1995: crank wire on **2E or 2F** |
| **AMP / MSPNP** [MAKER] | 1990-93 unit also for Japanese and European 1.6 of 1994-97; 1994-95; 1996-97; 1999-2000; 2001-05; separate turbo unit | Automatics in all years. 1994-95 and 1996-97 units not for the 1.6 | 1999-2000 jumper "Europe w/ immob." Says 1993 California and 1994-97 European 1.6 are sequential |
| **MS Labs** (Greece) [MAKER] | [90-97 1.6 and 94-95 1.8](https://www.mslabs.gr/documentation/ms3/basic/instructions_90979495_v32_fw14.pdf); 96-97 1.8; 99-00 and 01-05, 1.6 and 1.8 | - | Older guide: some **Japanese cars need the fuel pump wire moved**, with a plug supplied for it |
| **Haltech** [MAKER] | [NA 1.6 and 1.8, all regions, two-plug](https://www.haltech.com/product/ht-186336-nexus-s2-s3-plug-n-play-adapter-harness/); [NB 2000-04 Australia, 2001-05 US](https://www.haltech.com/product/ht-186337-nexus-s2-s3-plug-n-play-adapter-harness/), turbo included | Automatics. US 1996-97 OBD2. "Special Edition SE and Anniversary" | 1.6 / 1.8 jumper for the fan. 1.6 manual: **remove the throttle switch or the ECU is damaged**; join wires 1 and 6 at the airflow meter for the pump. NB: alternator control jumper, 5 V or 12 V. Factory immobiliser not supported |
| **Link** [SELLER, MAKER snippets] | NA 1989-97 two-plug; [NB 1998-2000 1.8](https://boostedintl.com/product/mx5link-mx5nb1x/); [NB 2001-05 VVT or turbo](https://boostedintl.com/product/mx5link-mx5nb2x/) | Automatics; no NB 1.6 listed | None found |
| **Adaptronic** [MAKER copy] | [NB 2001-05](https://www.miataturbo.net/attachments/ecus-tuning-54/04-msm-ecu-pinout-104032/nb8bc_oem_ecu_pinouts-224948d1602912806), US turbo, **Australian SP turbo with VVT** | - | 2M "immobiliser cars", 2O "no immobiliser". Early cars: key feeds the main relay. Jumper for 4R |
| **Alex Engineering** (Poland) [MAKER] | NB 1998-2000 1.6 and 1.8; 2001-05 1.6 and VVT | - | Drives **3P and 3N together**. Unplug the EGR valve on US cars, or drivers on 2O and 2P are damaged |
| **Hellen / rusEFI / FOME** [MAKER] | NA6 and NA8 to 1995, 1996-97, NB1, NB2 | - | NB1 pump on two cavities, US and Europe. NB2: jumper R9 (2003) or R10 (2002) |
| **DIY-EFI CORE4** [MAKER] | [1989-95 48-pin](https://diy-efi.co.uk/knowledge-base/core4-mx5-8995-guide); 2001-05 | - | Late two-plug cars have a cam/crank wire on another pin. 1.8 with heated rear window may need wire 2L cut |
| **Freedom** (Japan) [SELLER] | [NA6CE, NA8C early and late, NB8C early and VVT](https://www.maruhamotors.co.jp/parts/freedam.php) | No NB6C unit listed there | Series 2 needs an adapter plug |
| **Apexi Power FC** [MAKER] | **None.** [Apexi's own list](https://www.apexi.co.jp/pdf/products/p_fc.pdf) has only the RX-7 under Mazda | All Roadsters | - |
| **ECUMaster** | 1999-2000 manual adapter (our R05) | - | - |
| **Omex** | NB 1.8 looms for transplanted engines, snippet only | - | Not a plug-in for the car |
| **MaxxECU, Emerald, DTAfast, HKS, Mazdaspeed** | Nothing found that states a fit | - | Unknown |

Notes:
- **I found no maker that claims an automatic fits.** AMP, Haltech and Link say manual only. ME221, MS Labs and the Speeduino makers state no gearbox limit in the pages I read.
- **Haltech says 2000-04 for Australian cars with the later plug, 2001-05 for US.** So the plug change came earlier outside the US, which fits Japan's 2000-07 change. Choose the board by the plug, not the year.
- Haltech gives no reason for excluding 1996-97 and the "SE and Anniversary" cars. The first has the three-site plug.
- Sources for AMP, ME221 and Hellen: guides and files in `src/8/mk/` and `src/8/fw/`.

## (c) Dangers, worst first

1. **Crank signal on a grounded cavity.** European 1.6 cars with immobiliser have it on 2F (report 5); ME221 and DIY-EFI say the same of some late-1995 two-plug cars. Our 1989-93 board ties 2F to ground and the 1994-95 board uses it as sensor ground (`viewer/pins.py` lines 109 and 159). The engine will not run. Whether the sensor survives is not known.
2. **Injectors wired singly.** On four-wire cars our 1.6 board must drive 2Y and 2Z as well. If it does not, two cylinders get no fuel and run dead.
3. **On/off throttle switch on 1.6 manuals, all markets.** It can short the sensor supply to ground. Haltech warns of ECU damage; a Hellen owner reports a damaged board. Check that our 1N survives a permanent short.
4. **Fuel pump on another cavity.** Europe 1996-97 and Australia 1996-97: 1V. Europe 1998-2000: 3P. 2001-05: 2M or 2O by immobiliser. Our US boards leave 1V and 3P open, so the pump stays off: no start, no damage.
5. **2001-05 main relay.** ME221 says US cars can keep the ECU powered through 4AF after key-off. Hellen warns that the wrong jumper between 2002 and 2003 cars can damage the board.
6. **EGR coils on US 1999-2000 cars, cavities 2M-2P.** Any board using them as spare outputs must not be plugged into a car with the valve. European and Japanese cars have no wires there (reports 4 and 6).
7. **Turbo cars, 4D, 4E, 4R, 4N.** 4D feeds a boost valve, and 4R is an air temperature sensor instead of a valve. The Australian SP is turbo **and** VVT, so neither the US turbo nor the US VVT map can be assumed.

## (d) Errors or gaps in our repo's documents

| Where | What it says | Problem |
|---|---|---|
| `viewer/pins.py` line 203 | 1996-97, 1V "Not used" | True only for the US. It is the fuel pump in Europe and Australia |
| `viewer/pins.py` line 301 | 1999-2000, 3P "Not used" | True only for the US. It is the fuel pump in Europe |
| `viewer/pins.py` line 109 | 1989-93, 2F "The car has no wire here" | Not true of European 1.6 cars with immobiliser (report 5) |

Not errors: B64J-18-881 for the US automatic (B64J is also the prefix of its other parts), and BP4X for the 1999 automatic (BP5S looks like the 2000 number, as BP4W became BP5R and BP5T) [INFERRED].

## (e) Unknown, and where to look

1. **Europe NB, all US years, Australia: catalogue pages not read.** catcar.info, figure 6600: catalogues AENA05-08 (Europe), AUNA01-10 (US), and "general" AENA04, 06, 07, 08. Try again another day, 10 s or more between pages.
2. European 1.6 of 1990-92: a Mazda listing for the ECU number.
3. What "C.E.D." means.
4. Whether European 1.6 cars of 1992-93 have four injector wires.
5. Which wires the short connectors NB45-67-SC0 and NB46-67-SC0 join. Mazda's European wiring diagrams for 1995-97 would settle 1U/1V and 2E/2F together.
6. Which Japanese cars had the fuel pump wire on another cavity, as MS Labs says.
7. Australian SP turbo: ECU number and wiring.
8. Canada: no catalogue seen.
9. HKS lists its harness fits in Excel files on hks-power.co.jp; not opened.

**To look up by hand (sites that shut out automated readers):**
- jp-carparts.com, Roadster, figure 1880 area: all Japanese numbers above
- forum.miata.net threads 401219, 8480 (ECU numbers), 643161 (Japanese ECU in an immobiliser car), 694591
- mx5nutz.com threads 95102 (UK and Japanese pinouts differ) and 72653 (UK 1997 1.6 pinout)
- forum.mx5oc.co.uk threads 81707 and 98209; mazdamenders.net topic 7857
- ecu.de MX-5 pages (Denso numbers); eBay and Yahoo Auctions label photographs
- fojiraceworks.co.uk Mk2 pinouts; speeduino.com and its wiki, MX-5 pages
- Link's MX5X and MX5NB1 manuals; amayama, partsouq, 7zap, realmazdaparts

**Pages used that should not have been, or only slightly:** jp-carparts.com (about 200 pages, before checking); fab9tuning.com (one page, not relied on); japan-parts.eu (one index page, twice, not used). miata.net was seen only as search snippets.
