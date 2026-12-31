# Printed cases

ECU cases for 3D printing, shaped like the stock ones: one for each current motherboard and one for each motherboard ordered in November 2026.

**Rev 0.2, nothing has been printed or tried yet.** The shape comes from photographs of stock ECUs, not from a case in the hand. Print one, try it, then print more.

| Your board | Folder | Kind |
|---|---|---|
| Ordered 2026-11, 1989-93 and 1994-95 | [`ordered-1989-95`](ordered-1989-95) | frame, two lids |
| Ordered 2026-11, 1996-97 | [`ordered-1996-97`](ordered-1996-97) | shell, one lid |
| Ordered 2026-11, 1999-2000 | [`ordered-1999-2000`](ordered-1999-2000) | shell, one lid |
| Ordered 2026-11, 2001-05 | [`ordered-2001-05`](ordered-2001-05) | shell, one lid |
| Current 1989-95 (rev 0.27) | [`new-1989-95`](new-1989-95) | frame, two lids |
| Current 1996-97 (rev 0.22) and 1999-2000 (rev 0.24) | [`new-1996-2000`](new-1996-2000) | shell, one lid |
| Current 2001-05 (rev 0.23) | [`new-2001-05`](new-2001-05) | shell, one lid |
| Combined board drafts: 1989-93 and 1994-95, 1996-97 and 1999-2000, 2001-05 | [`one-1989-95`](one-1989-95), [`one-1996-2000`](one-1996-2000), [`one-2001-05`](one-2001-05) | as above, the hose hole 12.2 mm further left |

Each folder has the pieces as STL, already turned the way they print, `gauge.stl` to try the bracket holes first, and `assembly.step` with all pieces in place for changes in CAD.
The 3D viewer shows the combined boards' cases: tick *Case* (`viewer_export.py` makes its models).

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
| Lid screws | 3 of M4 x 12 and 1 of M4 x 8 pan head | 3 of M4 x 10 and 1 of M4 x 8 pan head | 7 of M4 x 10 and 1 of M4 x 8 countersunk |
| M5 heat-set inserts for the brackets, 6.4 mm hole, 5.8 mm long | up to 8 | up to 7 (1999-2000: 5) | up to 8 |

**The short screw** goes in the lower lid's corner beside the header, on the side with the notch (the heat-sink side). A bracket insert sits right next to it, so that corner's M4 insert must
be short too: 4 mm long in the shells for current boards, at most 6 mm in the others.

1. Melt the inserts in, flush.
2. Put the board in from below, header first, and screw it down.
3. Push the hose on the MAP sensor and lead it out. On the ordered boards the barb points sideways, so the hose turns inside the case: check that it is not kinked.
4. Screw the lid on. On the current 1996-2005 boards the four lid screws hold the board's corners too, as on the stock ECU.

**Openings:** the harness header, and at the other end the wideband plug, the add-on plug, USB-C and the hose. On the current boards the strips between the first three are
2 mm wide and easy to break while the lid is off; the add-on plug of the combined boards has 16 pins, so its opening is 4 mm shorter there and that strip is 6 mm; the JST plugs sit 1 to 3 mm inside the wall, and their latches are pressed with a small screwdriver. On the ordered boards: the sensor plug,
the air-temperature plug, USB-C and the hose, and beside them a thin spot, 0.8 mm, to cut out when the add-on header is used.

## Stock brackets

The pressed-steel holders screw to the stock ECU with M5 screws, in pairs, one high and one low. The cases have holes for M5 heat-set inserts in the same places:

| Pair | Stock bracket there | Case |
|---|---|---|
| Heat-sink side, near the header | US cars of all years | all |
| Rear, on the heat-sink side | US 1994-97 (one plate with the pair above) | all |
| Rear, on the other side | US 1999-2005 | current boards; ordered boards have only the high hole, the wideband plug is where the low one was |
| Left side, near the header | 1996-97 | `new-1996-2000`, `ordered-1996-97` |
| Header end, beside the header | 1989-95; 1999-2005 in Japan and Europe | the 1989-95 and 2001-05 cases; not 1999-2000, our wider header fills that spot |

Which car has which bracket is from photographs too, so look at yours. The inserts are needed only where your brackets screw on.

1. **Print `gauge.stl` first.** It is 2 mm copies of the walls with the bracket holes in them, a few grams. Hold each against your stock ECU, or screw it to the bracket, with the
   roof edge and the corner in line. The hole positions were solved from photographs of bare stock cases and are good to about 1 mm. The two holes of a pair matter most: the car end of the brackets has slots.
2. If they fit, melt the M5 inserts in flush with the outside, then screw the bracket on with **M5 x 8** screws. The stock screws may be longer; they must not go more than 8 mm into the case.
3. If they do not, measure where yours are, change the numbers at the top of `case.py` and run it again.

The 1989-95 case sticks out about 3 mm more than stock above and below the bracket. Tighten by hand: an insert in plastic holds much less than the aluminium did.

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
`check.py` moves every board and every part into its case from below and measures the gaps, the way for each plug, the screw heads, the walls, the meshes and the plastic round every bracket insert. For the three combined-board cases it also puts the real parts of the board drafts in, from the viewer's part boxes, 0.5 mm larger all round. Run on 2026-12-30: `one-1989-95` passes. `one-1996-2000` and `one-2001-05` clear every part, but fail on
thin plastic, 0.61 mm in one spot at a stock-bracket screw hole ([TODO](../TODO.md)); the released 1996-2005 cases have the same holes, and pass or fail by which points the check happens to pick. Otherwise the smallest
gap to a part is 0.5 mm. The harness headers' sizes are from TE's drawings (two-row) and measured on TE's pictures (72-way).
