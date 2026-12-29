# Drafts of a new layout

**Work in progress. Not finished, not built, not tested, not for ordering.** The boards to use are in [`../mother/`](../mother/),
[`../daughter/`](../daughter/) and [`../merged/`](../merged/). These files are replaced as the drafts improve.

**Current direction: [`one-board/`](one-board/README.md)**, the whole ECU on one PCB, one board per year range. It is the design in the
[3D viewer](https://singularityboards.com/viewer/). [`even-layout/`](even-layout/README.md) and [`short-layout/`](short-layout/README.md) are layouts of its daughterboard part.
Everything else here is kept for reference: [`aligned/`](aligned/), separate mother and daughterboards on one common grid, and the four one-board drafts below.

These four are the 1996-97 ECU on one board (154 x 159 mm, 4 layers), with a simpler circuit and a new arrangement.

| Draft | Idea | Stage | Footprints | Bottom plugs |
|---|---|---|---|---|
| [`dial/`](dial/) | Parts in rings round the processor, like the marks on a gauge; the wideband is a second, smaller dial. One engine cycle is drawn on the back | Second draft, set aside for now | 294 | Same order as the merged board |
| [`grid/`](grid/) | Sixteen equal columns under one row of drivers | First draft, set aside for now | 313 | New order: the case openings would change |
| [`temple/`](temple/) | A row of small drivers, big drivers as columns below, the processor on the centre line | First draft, set aside for now | 313 | New order: the case openings would change |
| [`river/`](river/) | Sensors on the left, outputs on the right, power down the middle | First draft, set aside for now | 313 | Same order as the merged board |

The merged board has 361 footprints (these counts include screw holes and net ties).

## Checked
- KiCad's design rules on each: no errors, nothing left unconnected.
- `dial`: every pad is on the same net as in the simplified circuit it was laid out from.

## Not done yet
- The design sources in `scripts/` and the schematics still describe the merged board, not these drafts. There are no fab files.
- The present firmware was checked against the `dial` circuit by reading its source only. It has not been run on it.
- `grid`, `temple` and `river` use an earlier version of the simpler circuit, which lacks the wideband's blue status light and two
  resistors for other oxygen sensors (R116, R119). The wideband firmware uses them.
- `dial`: heavy copper for a lasting 10 A, the track clean-up, the final print and an independent review are still to come.
