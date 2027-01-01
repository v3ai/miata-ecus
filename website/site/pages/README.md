# About and board design pages

`pages.js` has the text of [/about.html](https://singularityboards.com/about.html) and
[/design.html](https://singularityboards.com/design.html) (board design for other people, $5,000 a board), and the homepage panel and
the line in the black bar that point at it. `preview/render.js` builds them into the website.

The pictures are our own boards:
- `design-layout-*.png`: the 1996-97 combined board's top copper without the ground fill. Zones deleted with `pcbnew`, then `kicad-cli pcb export svg -l F.Cu,Edge.Cuts --black-and-white --page-size-mode 2`,
  drawn 2400 wide, the rows 560 to 2020.
- `design-board.jpg`: the same board in 3D (`scripts/render_site.py`).
- `design-schematic.png`: the 5 V supply, from the schematic of daughterboard rev 0.9 ([ordered-boards/2026-11/](../../../ordered-boards/2026-11/)).
