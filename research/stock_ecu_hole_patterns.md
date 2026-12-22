# Stock ECU boards: outline and case screws, measured from photographs

Measured on 2026-12-22 from public photographs of opened stock ECUs. **These are estimates, not caliper readings:** check them on a real
case before ordering a board or drilling anything. The photographs belong to other people and are not in this repository.

## Result

There are two patterns, not four.

| Years | Stock pattern | Our motherboard |
|---|---|---|
| 1989-93, 1994-95 | Six case screws, notched corners | **Right.** Rev 0.24's six holes land on the stock ones |
| 1996-97, 1999-2000, 2001-05 | Rectangular board, a screw in each corner and one on a side edge | **Wrong.** The boards still have the 1990-95 outline and holes |

## The 1996-2005 pattern

Origin at the board's top left corner, seen from the component side with the harness header at the top, y down (as in `scripts/mb_na6.py`).

| Feature | x mm | y mm |
|---|---|---|
| Board outline | 0 to 154.0 | 0 to 159.1 |
| Corner holes, 5.08 mm, header end | 5.08 and 148.92 | 5.06 |
| Corner holes, 5.08 mm, far end | 5.08 and 148.92 | 154.04 |
| Side hole, 4.57 mm, on the edge with the heat sink | 148.9 (photographs: 149 to 150) | 71.0 |

The figures are a posted set for a 1999 ECU (letters A to H; the page refused access, so they were read from a search extract and its drawing was
not seen): 154.00, 159.10, 143.84, 83.00, 65.98, 5.00, holes 5.08, one hole 4.57. Reading them as outline, hole spacing (83.00 + 65.98 =
148.98 along) and edge distance is our inference; the photographs support it:

| Years | Boards photographed | Scale from | Corners across | Corners along | Side hole from the header-end corner |
|---|---|---|---|---|---|
| Posted, 1999 | | | 143.84 | 148.98 | 65.98 |
| 1996-97 | US BPS1B, one US unit without a visible label, Japan BPS5 | header pegs, 123.30 mm | 144.4 ± 0.4 | 149.4 ± 0.6 | 66.1 ± 0.3 |
| 1999-2000 | US BP5R, Japan BP5A and B6MS | the posted 143.84, so only the proportions are checked | (143.84) | 149.1 ± 0.4 | 66.1 ± 0.3 |
| 2001-05 | Japan BP6D and B6MW | header pegs, 56.80 mm | 142.7 ± 0.8 | 149.3 ± 2.2 | 66.2 ± 1.0 |

With the posted figures held fixed, the two 2001-05 boards fit within 0.7 mm at the worst point. Two open-source boards made for the 1999-2005 case
([Hellen NB1](https://github.com/rusefi/hellen-miata-NB1), [Hellen72](https://github.com/rusefi/hellen-miata-NB2)) use a 154 x 159 mm outline with
corner holes 144 mm apart across and 148 to 148.8 mm along.

**Where the stock header sits** (centres of its locating pegs, same origin; outline edge taken as 5 mm from the hole centres):

| Years | Stock pegs, x | Stock pegs, y | Ours, x | Ours, y |
|---|---|---|---|---|
| 1996-97 | 15.6 to 138.9 | 11.5 | 15.35 to 138.65 | 7.9 |
| 1999-2000 (64-way; ours is the 76-way) | 28.0, 93.3, 139.2 | 11.5 | 15.35, 49.8, 97.2, 138.65 | 7.9 |
| 2001-05 | 52.4 to 109.2 | 14.1 | 48.45 to 105.25 | 3.15 |

So a corrected board must move its header with the holes: about 3.6 mm further in on 1996-2000, and about 4 mm sideways and 11 mm further in on 2001-05
(each about ± 1 mm). The 1999-2000 middle peg does not fall where the 76-way header has one: compare the plug openings before fixing that board.

## What it means for the boards already made (1996-2005)

- **Drilling does not help.** All four stock corner screws fall in the notches cut out of our corners: there is no board there.
- The side screw's place is on the board, but copper and parts were not laid out for a hole there.
- Our outline is 161.5 mm long, 2.4 mm longer than the stock board.
- So these boards need another way to be held (an adapter plate, or a different enclosure), or a new revision.

## The 1989-95 pattern

- **1989-93:** a flatbed scan of a bare stock board (B63H, Japan, board 079721-2351), scaled by the header pegs (84.70 mm): all six holes within
  0.6 mm of ours across and 0.2 mm along. The difference grows evenly from the middle, which looks like scan scale.
- **1994-95:** US BPL9B and Japan BPF3: our pattern, unchanged, fits both within 0.7 mm at the worst hole (0.31 and 0.36 mm rms). An owner also
  [put a 1994-95 type board into a 1.6 case](https://cartune.me/notes/9B9AtAV5ps) and reports that the screw holes match.
- **Hole size:** five stock holes measure 5.5 mm and one, the recessed H1, 5.0 mm. Ours are 4.5 mm, which leaves little room for error.

## How it was measured, and what is not covered

- Pixel positions of the holes and header pegs were fitted with one board layout and a pinhole camera per photograph, so tilt is corrected. Lens
  distortion is not. The ± figures are the fit's own (1 sigma).
- The scale is the spacing of the header's 3.5 mm locating pegs from the maker's drawings, except for 1999-2000 as noted.
- No opened US 2001-05, US 1994, 1997 (BP3A), European or confirmed automatic unit was measured. Outside, the cases look the same.
- Height inside the case, wall thickness and the harness window were not measured.
