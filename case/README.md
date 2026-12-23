# Printed cases

ECU cases for 3D printing, shaped like the stock ones: one for each current motherboard and one for each motherboard ordered in November 2026.

**Rev 0.1, nothing has been printed or tried yet.** The shape comes from photographs of stock ECUs, not from a case in the hand. Print one, try it, then print more.

| Your board | Folder | Kind |
|---|---|---|
| Ordered 2026-11, 1989-93 and 1994-95 | [`ordered-1989-95`](ordered-1989-95) | frame, two lids |
| Ordered 2026-11, 1996-97 | [`ordered-1996-97`](ordered-1996-97) | shell, one lid |
| Ordered 2026-11, 1999-2000 | [`ordered-1999-2000`](ordered-1999-2000) | shell, one lid |
| Ordered 2026-11, 2001-05 | [`ordered-2001-05`](ordered-2001-05) | shell, one lid |
| Current 1989-95 (rev 0.27) | [`new-1989-95`](new-1989-95) | frame, two lids |
| Current 1996-97 (rev 0.22) and 1999-2000 (rev 0.24) | [`new-1996-2000`](new-1996-2000) | shell, one lid |
| Current 2001-05 (rev 0.23) | [`new-2001-05`](new-2001-05) | shell, one lid |

Each folder has the pieces as STL, already turned the way they print, and `assembly.step` with all of them in place for changes in CAD.
The 3D viewer shows the current boards' cases: tick *Case* on a complete ECU (`viewer_export.py` makes its models).

<img src="pictures/ordered-1996-97.jpg" width="49%" alt="The case for the ordered 1996-97 board, apart and closed"> <img src="pictures/new-1989-95.jpg" width="49%" alt="The case for the current 1989-95 board, apart and closed">

## Printing

- **Material: ASA, ABS, PC or nylon (PA12 from a print service).** Not PLA or PETG: a closed car in the sun gets hotter than they stand.
- 0.2 mm layers, four walls, 30 % infill. The pieces are up to 160 x 175 mm: a 180 mm bed is enough.
- As they lie in the files. Support only where the slicer sees the sunk corners (shell) and the four screw corners (lids).
- About 190 cm3 for a shell and its lid, 220 cm3 for a frame and two lids, if solid.

## Parts and assembly

| | Shell cases, current boards | Shell cases, ordered boards | Frame cases |
|---|---|---|---|
| M4 heat-set inserts, 5.6 mm hole, up to 8 mm long | 5 | 8 (2001-05: 10) | 14 |
| Board screws, M4 x 8 pan head | 1 | 4 (2001-05: 6) | 6 |
| Lid screws | 4 of M4 x 12 pan head | 4 of M4 x 10 pan head | 8 of M4 x 10 countersunk |

1. Melt the inserts in, flush.
2. Put the board in from below, header first, and screw it down.
3. Push the hose on the MAP sensor and lead it out. On the ordered boards the barb points sideways, so the hose turns inside the case: check that it is not kinked.
4. Screw the lid on. On the current 1996-2005 boards the four lid screws hold the board's corners too, as on the stock ECU.

**Openings:** the harness header, and at the other end the wideband plug, the add-on plug, USB-C and the hose. On the current boards the strips between the first three are
2 mm wide and easy to break while the lid is off; the JST plugs sit 1 to 3 mm inside the wall, and their latches are pressed with a small screwdriver. On the ordered boards: the sensor plug,
the air-temperature plug, USB-C and the hose, and beside them a thin spot, 0.8 mm, to cut out when the add-on header is used.

**Brackets:** the wall is 8 mm solid near the corners where the stock brackets screw on (6.4 mm at the back of the ordered boards' shells). Hold your bracket against the case, mark the
holes, drill 4.2 mm and use M5 screws for plastic, at most 8 mm deep from the outside. The small dimples at the back of the shells are where the stock holes are in
photographs, give or take 2 mm. They are marks to compare with, not places to drill blindly.

## How close to stock

| | Stock, from photographs | Printed |
|---|---|---|
| 1989-95, across x along x high | about 160 x 172 x 29 mm | 160 x 172 x 35 mm |
| 1996-2005 | about 158 x 168 x 33 mm | 160 x 169 x 34 mm; ordered boards 160 x 175 mm |

Along is from the header end to the other. Differences on purpose:

- The 1989-95 case is about 6 mm higher: plastic lids are thicker than pressed steel, and our boards have parts under them that need the room. Check the space in your car.
- The shells for the ordered 1996-2005 boards are 6 mm longer, because those boards are. They have the stock look and the stock corners outside, with posts for the 1989-95 hole pattern inside.
- On the ordered 2001-05 board the header stands about 4 mm out of the case: it sits that much further forward on the board.

Sizes come from a flatbed scan of an open 1989-93 case (its scale agrees between the header and the board's screw holes) and, for 1996-2005, from photographs scaled by the header and
the lid screws. Call them good to 1 or 2 mm outside. The inside is drawn from our own board files, so it does not depend on the photographs.

## What a plastic case does not do

- **Heat:** the stock case is aluminium and spreads heat; plastic does not. With freely moving air our board model puts the hottest copper about
  48 °C above the air around it (5.9 W, 7200 rpm); with half that cooling, closer to a
  closed plastic case, 82 °C above, and the processor's chip 77 °C above. In a hot cabin that is too much for parts rated to 125 °C. Both figures are for
  steady full revs and are estimates, not measurements: check it on the first one
  (engine running, lid on, a thermometer on the daughterboard) before relying on it.
- **Shielding:** the metal case also keeps radio noise in and out. Plastic does not.
- It is not sealed. Neither is the stock one.

## Files

`case.py` draws the cases (CadQuery), `boards.py` takes outlines, holes and part heights from the board files into `boards.json`, `check.py` tests the result, `render.py` makes the pictures.
`check.py` moves every board and every part into its case from below and measures the gaps, the way for each plug, the screw heads, the walls and the meshes. All seven cases pass; the smallest
gap to a part is 0.5 mm. The harness headers' sizes are from TE's drawings (two-row) and measured on TE's pictures (72-way).
