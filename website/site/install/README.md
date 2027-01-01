# Installation guides (`/install/` on the website)

One page per prototype (the boards ordered in November 2026, not for sale), in pictures: `guide.js` has the steps and what is special about
each year, `pictures.js` the line drawings (schematic), `install-*.jpg` the renders of the boards, `boards.json` where the parts are
in them. `preview/render.js` builds the pages, and puts the same guide under the product on its page.

The facts come from [ordered-boards/2026-11/](../../../ordered-boards/2026-11/) (INSTALL.md and BRING-UP.md) and
[firmware/README.md](../../../firmware/README.md): change them there too. When newer boards go on sale, the case openings, the jumper
and the plugs are different, and so are the pictures.

**The renders:** `render_boards.py` takes them from the 3D viewer, with the hose, zip tie, jumper cap and plugs added. It needs the
viewer of the ordered state (`git archive 5e8cde8 viewer scripts mb motherboards daughterboard`), its board models built by
today's `viewer/pcb3d.py` and `viewer/connectors.py` with `MASK=black FINISH=enig`, three.js 0.160.0 and Playwright; `crop.py` then makes the JPEGs and `boards.json`.
