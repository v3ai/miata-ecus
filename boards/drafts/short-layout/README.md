# How short can the daughterboard part get? (draft)

Layout [`even-layout`](../even-layout/README.md) made shorter from top to bottom, the width unchanged. **Not for ordering:** quick wiring tests only.
Parts of one kind stay packed as they were; the groups move as whole boxes, some a little sideways.

| Height | Wires left open | Track | Vias |
|---|---|---|---|
| 70.5 mm (`even-layout`) | 0 | 4.45 m | 614 |
| **64 mm (`h64`)** | 0 | 4.26 m | 607 |
| 62 mm (`h62`) | 0 | 4.54 m | 660 |
| **60 mm (`h60`), used in [`one-board`](../one-board/README.md)** | 0 | 4.18 m | 588 (592 with four more for ground) |
| 58 mm | 5, one arrangement | 4.07 m | 585 |
| 56 mm | 8, one arrangement; two parts touch | 4.12 m | 615 |

`h60`, `h62` and `h64`: no spacing errors, no overlapping parts, only 45 and 90 degree tracks. The whole one-board ECU stays 161.6 mm long, because the
stock case's screws and the openings at its rear edge fix that; a shorter daughterboard part leaves more room for the motherboard's wiring.
