# Complete BOMs with prices

One CSV per year range. Each has three sections:

1. **Daughterboard**: every part on the daughterboard (the same board in every file).
2. **Motherboard**: every part on that year's motherboard.
3. **Extra parts**: what it takes to put the board in a car: wideband oxygen sensor, sensor lead, MAP hose, USB cable, and the optional air-temperature, throttle-position and tuning-software items.

Every line gives the component, how many, the unit price, the total price, the manufacturer and part number, where to buy it, who fits it, whether it is required, stock, and where the price came from. The two board sections also carry the bare PCB and JLCPCB's assembly fees. Each section ends with a subtotal and the file ends with a total.

## Daughterboard rev 0.14 (two revisions back)

**Not priced yet for the current boards** (daughterboard rev 0.16, motherboards rev 0.27 / 0.22 / 0.24 / 0.23). There J5 is a JST
PUD header instead of the ribbon-cable one and the heater fuse F1 is a 5 A part; J2 and the AEM sensor harness are the ones
in these files. The 1999-2000 boards ordered in November have the 64-position header TE 176122-6; the current one has the 178780-1. The
processor is now the STM32F407VGT6 ($4.05 at 30 boards on 2026-12-28; these files have the STM32F405VGT6 at $5.92). The current parts, without prices, are in [order_all_boards.csv](../additional-parts/order_all_boards.csv).

| Years | Motherboard | Daughterboard parts | Daughterboard PCB and assembly | Motherboard parts | Motherboard PCB and assembly | Extra parts | Total |
|---|---|---|---|---|---|---|---|
| [1989-93](1989-93.csv) | 1989-95 rev 0.20, 1989-93 version | $42.33 | $11.28 | $41.87 | $3.32 | $117.49 | **$216.28** |
| [1994-95](1994-95.csv) | 1989-95 rev 0.20, 1994-95 version | $42.33 | $11.28 | $41.88 | $3.32 | $118.04 | **$216.85** |
| [1996-97](1996-97.csv) | 1996-97 rev 0.16 | $42.33 | $11.28 | $42.85 | $3.31 | $118.04 | **$217.81** |
| [1999-2000](1999-2000.csv) | 1999-2000 rev 0.17 | $42.33 | $11.28 | $42.96 | $3.42 | $117.32 | **$217.30** |
| [2001-05](2001-05.csv) | 2001-05 rev 0.17 | $42.33 | $11.28 | $39.06 | $3.42 | $117.32 | **$213.41** |

## Boards ordered in November 2026 (Daughterboard rev 0.9)

| Years | Motherboard | Daughterboard parts | Daughterboard PCB and assembly | Motherboard parts | Motherboard PCB and assembly | Extra parts | Total |
|---|---|---|---|---|---|---|---|
| [1989-93](ordered-2026-11/1989-93.csv) | 1989-93 rev 0.11 | $39.70 | $8.20 | $38.81 | $3.42 | $117.30 | **$207.42** |
| [1994-95](ordered-2026-11/1994-95.csv) | 1994-95 rev 0.9 | $39.70 | $8.20 | $38.32 | $3.30 | $117.85 | **$207.37** |
| [1996-97](ordered-2026-11/1996-97.csv) | 1996-97 rev 0.7 | $39.70 | $8.20 | $44.98 | $3.30 | $117.85 | **$214.03** |
| [1999-2000](ordered-2026-11/1999-2000.csv) | 1999-2000 rev 0.7 | $39.70 | $8.20 | $46.72 | $3.41 | $117.13 | **$215.15** |
| [2001-05](ordered-2026-11/2001-05.csv) | 2001-05 rev 0.7 | $39.70 | $8.20 | $41.23 | $3.41 | $117.13 | **$209.67** |

These boards are already bought, so the JLCPCB invoice has their real PCB and assembly figures. The lines here use the same batch-of-30 basis as the current design for comparison; the actual order was a handful of boards, where the per-order fees weigh far more on each board.

## How the prices work

- Prices are in USD for a **batch of 30 board sets**: each unit price is the quantity tier that applies when buying that part for 30 boards. JLCPCB and LCSC prices and stock were read on 2026-11-17.
- Each board section ends with five fabrication lines: the bare PCB, and JLCPCB's assembly fees (setup, stencil, the loading fee for each extended part, and placement per solder joint). The per-order fees are divided across the 30 boards, so they rise sharply for a smaller batch: the daughterboard's fixed fees are about $123 per order.
- The bare-PCB price is an **estimate, +-40 %**. JLCPCB publishes no price table, so it is scaled from one published anchor; use the quote on the order page. The assembly fees are computed from JLCPCB's published fee table.
- Within each section the lines are sorted by total price, highest first; lines with no price come last.
- Subtotals and totals count **required lines only**. Lines marked Optional, Alternative or Manual cars are listed with a price but not added in.
- Still left out: the 35 % US duty JLCPCB collects (about $19 per set on the cost model, if it also applies to the parts JLCPCB buys), freight from JLCPCB (a guess of about $2.50 per set), and the labour to hand-fit the through-hole parts. The cost model is in [`review/2026-11/REPORT.md`](../review/2026-11/REPORT.md), section S3.
- **Price type** says how far to trust a price: `live` was read from the seller; `computed` comes from a published fee table; `snapshot` is distributor data from an aggregator, not checked live; `estimate` is a guess; `not priced` means no price was found.
- A supplier part marked `(candidate)` is a hand-fitted part the design lists without a part number; the part named is a matching one found at LCSC, not a tested choice.
- The **Notes** column carries review remarks. In the November 2026 files R110 is listed with the wrong part, as ordered (0.62 ohm; it needs 62 ohm, C17971).

## Caveats

- Prices and stock move daily. Check them again on the day of an order.
- The MAP hose is priced as a Turbosmart 4 mm, 3 m pack ($17.99 at three US shops). A seller buying for a batch can cut it from a 30 m roll for about $7.41 per car (SFS Performance, listed as an alternative), but that ships from Lithuania and the shipping and duty are not included.
- Harness-header prices were converted from CAD and not checked live.
- No lead or hose length has been measured on a car, and the sensor thread fit to the stock bung has not been checked.
