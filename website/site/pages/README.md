# About and board design pages

`pages.js` has the text of [/about.html](https://singularityboards.com/about.html) and
[/design.html](https://singularityboards.com/design.html) (board design for other people, $5,000 a board), and the homepage panel and
the line in the black bar that point at it. `preview/render.js` builds them into the website.

The pictures are our own boards:
- `design-layout-*.png`: the whole daughterboard rev 0.9 ([ordered-boards/2026-11/](../../../ordered-boards/2026-11/)), its top copper
  without the ground fill (`kicad-cli`, black and white). Not a cut from a bigger board: tracks that run off the edge look broken.
- `design-board.jpg`: the 1996-97 combined board in 3D (`scripts/render_site.py`).
- `design-schematic.png`: the 5 V supply, from the schematic of daughterboard rev 0.9 ([ordered-boards/2026-11/](../../../ordered-boards/2026-11/)).
