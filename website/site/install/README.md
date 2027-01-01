# Installation guides (`/install/` on the website)

One page per combined board ([boards/drafts/one-board/](../../../boards/drafts/one-board/README.md)), in pictures. **Drafts:** none of these boards has been built, so nobody has done the steps.
`guide.js` has the steps and what is special about each year, `pictures.js` the line drawings (schematic), `install-*.jpg` the renders of the boards, `boards.json` where the parts are
in them. `preview/render.js` builds the pages, and puts the same guide under the product on its page.

The facts come from [INSTALL.md](../../../INSTALL.md), [firmware/README.md](../../../firmware/README.md), the combined boards' README and the case openings in [case/case.py](../../../case/case.py): change them there too.
The guide for the boards ordered in November 2026 is [ordered-boards/2026-11/INSTALL.md](../../../ordered-boards/2026-11/INSTALL.md); the website showed a picture guide for them until 2026-12-31 (in git: commit `3b7cca7`).

**The renders:** `scripts/render_site.py` takes them from the 3D viewer as it is, with the hose, zip tie, sensor lead and USB cable added, and writes `boards.json`.
