# Which cars the boards fit: every version, 1989 to 2005

Scan of 2026-12-31: 651 entries, one for each version in each year, in every market we could find. NA and NB cars, limited editions, both gearboxes.
**Everything here comes from documents and our board files. No car was tested.**

- [years.md](years.md): the list, year by year
- [variants.csv](variants.csv): the same rows, for a spreadsheet
- [chart/](chart/index.html): the list as a page with filters. It loads its data, so serve it: `python3 -m http.server -d variants/chart`
- [research/](research/): the ten reports behind it, and the script that builds the list (`python3 variants/research/merge.py`).
  Reports: [1 US and Canada NA](research/1-us-canada-na.md), [2 US and Canada NB](research/2-us-canada-nb.md), [3 Japan NA](research/3-japan-na.md), [4 Japan NB](research/4-japan-nb.md),
  [5 Europe NA](research/5-europe-na.md), [6 Europe NB](research/6-europe-nb.md), [7 rest of the world](research/7-rest-of-world.md), [8 ECU numbers and makers](research/8-ecu-numbers.md),
  and the checks of [NA](research/9-check-na.md) and [NB](research/10-check-nb.md). Where a report and a check differ, the check holds

| Verdict | Entries | Meaning |
|---|---|---|
| Fits | 192 | Plugs in, at most with a setting or a check named in the row |
| Fits after a change | 170 | Needs a wire joined, parts fitted or its own tune |
| Depends on the car | 49 | The year and name do not decide it: read the ECU label, count the plugs or look at a wire |
| Gearbox untested | 151 | Automatic: nobody has tried how the gearbox behaves |
| Unknown | 61 | No wiring source, or the car may not have existed |
| Must not be used | 28 | Does not run as it is, or endangers the engine |

Reading it:

- A car sold for five years has five rows. North American rows use model years (there was no 1998 model year), the others sales years.
- Limited editions are judged as their base car: no source showed different engine wiring. Where a run spans years its number is repeated; count it once.
- Used Japanese imports have Japanese wiring, wherever they are now.
- "Unknown" in the number column means no figure was found. Nothing was estimated.
- "Restricted source" marks rows with a detail from a site that asks automated readers to stay out. Confirm those by hand. No "fits" verdict rests only on one.
- Mazda built 431,506 NA and 290,123 NB cars, 721,629 together ([Wikipedia](https://en.wikipedia.org/wiki/Mazda_MX-5)).

## Cars that must not get a board as it is

| Car | Why |
|---|---|
| Mazdaspeed 2004-05, MX-5 SE (Australia), MX-5 Turbo (New Zealand), Roadster Turbo (Japan; same parts, plug not seen) | 4D is the wastegate valve. The 2001-05 board puts steady 12 V there, which holds the valve open whenever it has power; boost most likely rises |
| European and export 1.6, 90 PS, with immobiliser (ECU label B6HA, built from 1 September 1995) | The crank signal is on 2F, which the 1989-95 board grounds. No start; damage is unlikely |
| Any 1.6 with the 1994-95 version | Wrong version, will not run |
| UK BBR Turbo and Le Mans | An add-on computer is spliced into the harness |
| MX-5 SP (Australia), Kompressor (Switzerland) | Need their own map; the Kompressor's wiring is unknown |

**Automatics, 1990-93:** R239 and R228 come off before the board goes in, because 2Z is a gearbox computer wire. Only on 1993 California automatics does R239 stay: their gearbox wire is on 1I.

## How to tell cars apart

| Question | Test |
|---|---|
| European 1.6, 90 PS: immobiliser or not? | ECU label. **B6HA** = with, **B6GP** = without (Mazda's export catalogue). Assumes the ECU was never swapped |
| 2001-05: "2001-02" or "2003-05" button? | ECU unplugged, key on, 4AF to ground. 12 V = "2001-02", 0 V = "2003-05". From the diagrams; not tried on a car. The year is not a safe guide outside North America |
| 1995: who drives the tachometer? | Wires on a coil plug. Four = the coils. Three = the ECU: on 1F in Japan; on 2I in the US according to other ECU makers, no factory page |
| Japanese 1.6: which plug? | Count the pins. It kept the 64-pin plug to mid 2002, while the 1.8 changed in July 2000 |
| US 2002-05: immobiliser or not? | US cars without one start on 1 December 2001: ECU BP7C or BP7B, later BP7J or BP7X |

## What differs by market

| Cars | Difference from the US car | Status |
|---|---|---|
| Europe 1.8 from September 1995 with immobiliser (BPS9, BPU1); Australia 1.8 1996-97 | Fuel pump on 1V, not 1U | Confirmed in Europe; medium in Australia |
| The same without immobiliser (BPSA) | Pump expected on 1U | Not proven |
| Europe and Australia 1998-2000 | Fuel pump on 3P, not 3N | Confirmed in Europe (three ECU makers); one list in Australia |
| 2001-05 cars without immobiliser, all Japanese ones included | Fuel pump on 2O, not 2M | Confirmed in the US; likely in Japan |
| Europe 2001-05 | 3H and 4S empty: the key runs the main relay | Likely |
| Europe 1.6, 90 PS | One wire per injector: 2Y and 2Z are injectors 3 and 4 | Confirmed |
| 1993 California | 2Y and 2Z as above; 1T rear defroster; 1I gearbox computer | Confirmed; no factory page found for 2Y and 2Z |
| Later California cars, and Canada | None at the ECU plug | Confirmed for 1999-2000, likely for 2001-05 |
| Japan and Europe 1998-2000 | No clutch switch on 3I: it reads "not pressed". Only clutch-based launch and flat-shift are affected | Confirmed in Japan |

## Board changes this supports

Not decided. Each was compared with the documented cars that use that plug.

| Board | Change | Covers |
|---|---|---|
| 1989-95 | 2F selectable: ground or open, or crank input. Do not join it permanently to 2E | European 1.6 with immobiliser |
| 1989-95 | Tachometer output able to reach 1F as well as 2I | Late 1995 cars |
| 1996-97 | Pump output selectable: 1U or 1V | Europe, Australia |
| 1999-2000 | Join 3N to 3P. Mazda's tables show 3P empty on US, Canadian and Japanese 1.8 cars; the Japanese 1.6 page was not seen | Europe, Australia |
| 2001-05 | Join 2O to 2M. Proven safe on US cars, likely elsewhere | Cars without immobiliser |
| 2001-05 | A link in the 12 V feed to 4D | 1.6 cars, where 4D has not been checked |
| One-board drafts | Mark R243, D206, R237 and R220 "do not fit" on the NB boards. R243 and D206 may make the alternator overcharge while its control is off | 1999-2005 |

## Wrong or incomplete in our documents

Nothing below has been corrected yet.

| Where | Problem |
|---|---|
| `quickstart/2001-05.md` | Year button by model year: wrong for Europe and Australia. "Look which of 2O and 2M has a wire": both may have one; test which one reaches the F/P terminal of the diagnosis box. Cars without immobiliser start in December 2001, not 2003 |
| `quickstart/2001-05.md`, README, INSTALL, `scripts/mb_nb2.py` | Mazdaspeed: the hazard is 4D, not 4R. Name the SE, MX-5 Turbo and SP too |
| `quickstart/1999-2000.md` | Says nothing about the pump on 3P |
| `quickstart/1996-97.md`, INSTALL | Pump on 1U: not on European cars with immobiliser, nor on Australian ones |
| `boards/mother/1989-95/README.md` | 2F as ground in every version: excludes European 1.6 cars with immobiliser. 2Y and 2Z: add the European 90 PS 1.6 |
| README and quick starts, year labels | "1989-93 = 1.6, 1994-95 = 1.8" fails in Europe, where a two-plug 1.6 was sold until 1998 |
| `viewer/pins.py` | True only for the US: 2F "no wire" (1989-93), 1V "not used" (1996-97), 3P "not used" (1999-2000), 1F "not used" (1994-95). On 1993 California cars 1T and 1I are used. 4E is not the wastegate valve but its monitor wire. 1994-95, 2I: an output on three-wire-coil cars |
| `research/pinouts_9605.md` | Ties the plug to years: wrong for Japan. 2O is used on cars without immobiliser. 1996 cars use 1C and 1J |
| `review/2026-11/kb/pinouts/PIN-9697-B` | 4Z "not used": it is the rear oxygen sensor heater on 1997 cars. "No immobiliser": US only |

## Still unknown

- Japanese 1.6 from mid 2002: wiring of the 72-pin plug.
- New Zealand, Taiwan, Hong Kong and South Africa: any wiring source. Gulf, Israel, Latin America, Thailand, Malaysia, Indonesia, Philippines: whether new cars were sold.
- Flow of the 1.6 NB injectors, needed for its tune.
- Gearbox behaviour, every automatic.
- Whether a European NA automatic existed.
- US three-wire-coil cars: 2I or 1F.

One European or Japanese 72-pin car with its ECU unplugged would settle most of the 2001-05 questions: voltage on 4AF, and which of 3H, 4S, 2M, 2O and 4D have wires.

## Main sources

- US: Mazda's 1990 workshop manual and the Mitchell wiring diagrams for 1990-95 ([1993 set](https://www.miataforumz.com/1990-200-Miata-Wiring/93sys.pdf)); Mazda's 1999-2005 wiring diagrams
- Japan: Mazda's [press releases](https://newsroom.mazda.com/ja/publicity/release/), wiring manual WD4024, labels on ECUs for sale
- Export cars: Mazda's parts catalogue, read on a third-party site that stopped answering partway, so the ECU numbers are incomplete
- Other ECU makers: [ME221 hardware manual](https://motorsport-electronics.co.uk/wp-content/uploads/2023/09/ME221_MX5_9697-Hardware-Manual.pdf), [Link](https://linkecu.com/documentation/MX5XNB1.pdf), [MS Labs](https://www.mslabs.gr/documentation/ms3/basic/instructions_90979495_v32_fw14.pdf)
- Australia: [Bartune's pin lists](https://bartuneengineering.wordpress.com/mx-5-miata-information/), MX-5 Club of Victoria
- Editions and numbers: clubs, dealers and press lists, named in each row
