# Daughterboard key: half-moon notch and SMT post (mockup, 2026-12-09)

A way to make it physically impossible to solder the castellated daughterboard on turned 180 degrees.

**Why it matters.** The module's outline is a plain 125 x 70.5 mm rectangle, and both long edges carry 40 half-holes
at the same pitch, so it fits its lands either way round. Turned, its battery pins J1.1-2 land on the motherboard's
HTR_GND lands JD2.39-40, and its ground pins land on the battery lands, which puts the battery straight into ground.

**The key:**

- **On the daughterboard:** a half-moon notch is cut into its edge where there are no castellations. The radius is
  3.3 mm.
- **On the motherboard:** a post stands in the notch.
  - **Part:** an SMT round standoff, **Sinhoo SMTSO3030CTJ (LCSC C2915308)**. It copies PEM's SMTSO-M3-3ET: tin-plated
    brass, 5.56 mm across, 3 mm above the board.
  - **Footprint:** its shank sits in a 4.22 mm hole, with a 6.2 mm solder pad on GND.
  - **Assembly:** JLCPCB places and reflows it with the other SMT parts, so there is no hand soldering. It is an
    Extended part, about 53,600 in stock.
- **Turned 180 degrees:** the notch is no longer over the post. The post holds the module 3 mm up, off every land.
- **Two posts** (variant C) also locate the module on its lands in both directions. That helps when it is reflowed
  or hot-plated.

Made by [scripts/mockup_key.py](../../scripts/mockup_key.py) from the released daughterboard (rev 0.14) and the 1989-95
connector mockup ([../2026-12_1989-95](../2026-12_1989-95/README.md), not routed). The pictures come from
[scripts/render_key_fit.py](../../scripts/render_key_fit.py) and [scripts/render_area.py](../../scripts/render_area.py):

```
python3 scripts/mockup_key.py daughterboard/miata_ecu_daughter.kicad_pcb mockups/2026-12_1989-95/miata_mb_8995_mockup.kicad_pcb mockups/2026-12_module-key C
python3 scripts/render_key_fit.py mockups/2026-12_module-key/miata_mb_8995_keyC.kicad_pcb C mockups/2026-12_module-key/renders
```

## The variants

Daughterboard coordinates are its own. Motherboard coordinates are those + (14.5, 42), the module's place on every
motherboard.

| Variant | Notch on the daughterboard | Post on the motherboard | Files |
|---|---|---|---|
| **A** | right short edge, y 64 (upper right) | MP1 at (239.5, 106) | `miata_ecu_daughter_keyA` / `miata_mb_8995_keyA` |
| **B** | left short edge, y 104 (lower left) | MP1 at (114.5, 146) | `..._keyB` |
| **C** | both of the above | MP1 (114.5, 146), MP2 (239.5, 106) | `..._keyC` |

- **Why one notch is enough:** turned 180 degrees, a notch moves to the opposite short edge, where there is no post.
- **Why C's two notches don't match each other when turned:** they are not opposite each other. A turned module would
  need them at left y 72 and right y 92.

| | Right way round | Turned 180 degrees |
|---|---|---|
| A | ![A right](renders/fit_A_right.png) | ![A turned](renders/fit_A_turned.png) |
| B | ![B right](renders/fit_B_right.png) | ![B turned](renders/fit_B_turned.png) |
| C | ![C right](renders/fit_C_right.png) | ![C turned](renders/fit_C_turned.png) |

The notches on the daughterboard (variant C board):

| | Top and bottom copper | Inner planes (In1-In4) |
|---|---|---|
| Left, y 104 | ![](renders/daughter_notch_left_outer.png) | ![](renders/daughter_notch_left_inner.png) |
| Right, y 64 | ![](renders/daughter_notch_right_outer.png) | ![](renders/daughter_notch_right_inner.png) |

## How the places were chosen

Every possible notch centre was scanned in 0.5 mm steps: both short edges, and the ends of the long edges beyond the
castellations. Each was checked against:

- **On the daughterboard:** every track, via, pad, part and copper island on all six layers. The GND / +3V3 planes
  were left out, because they just pull back from a new edge.
- **On the motherboard:** every track, via and pad, apart from the lands, at the post's 6.2 mm pad.

GND stitching vias were counted but not treated as blocking, since they can move.

- **Right short edge around y 60-64:** nothing on the module within 3 mm. On the motherboard the nearest track
  (HARN_2Z, B.Cu) is 2.0 mm from the pad. At y 62 the pad touched JP6's BOOST label, so the notch is at y 64.
- **Left short edge at y 104:** 2.4 mm clear on the module (a V5_SENS track) and 2.6 mm on the motherboard (VBAT_IN on
  B.Cu).
- **Corners and long-edge ends:** they looked free, but a notch there runs into the 2 mm corner radius or the
  castellations' end pads. The right-hand corners are also next to the BOOT / RESET buttons.

**What it cost:**

- **Daughterboard:** 1 GND stitching via per right notch and 2 per left notch, then the planes were filled again. No
  signal copper moved.
- **Motherboard:** 4 GND stitching vias at the right post and 2 at the left one, and the module-outline silkscreen line
  is broken round each post. No signal track moved.

## Checks

- **Daughterboard (KiCad 7 DRC, each variant):** exactly the same result as the released daughterboard (101 courtyard
  overlaps, 199 library notes). The notches add nothing: no copper near the new edge, nothing dangling, nothing
  unconnected.
  - The 101 courtyard overlaps were already there; they belong to the open "parts too close" item in TODO.md.
- **Motherboard (each variant):** exactly the result of the connector mockup it is built on. The only addition is a
  "footprint not in a library" note for the post, whose footprint is now in `ecu_mb.pretty` here.
- **render_key_fit.py checks the geometry:** the right way round, no post touches the module; turned 180 degrees, every
  post lies under solid board (it stops if not).

## Open points before it goes into a revision

- **Footprint:**
  - Take the hole, pad and paste from Sinhoo's drawing for SMTSO3030CTJ. This mockup uses PEM's figures (4.22 mm hole,
    6.2 mm pad).
  - Check how JLCPCB wants the paste for a pad with a hole.
- **Clearance above the module:** the post stands 1.4 mm above the module's top face (3 mm post, 1.6 mm board). Nothing
  on the module is within 2.3 mm of either notch.
  - The SMTSO3020MTJ (2 mm, LCSC C2915633) would sit just 0.4 mm above it, still blocking a turned module.
- **Silkscreen on the motherboard:** add a half-moon to the module-outline marks, a matching mark on the module, and the
  "tack, then meter VBAT to GND" step in BUILD.md.
- **The other motherboards:** the module sits in the same place on all four, so check the same post places on the
  1996-97, 1999-2000 and 2001-05 boards' copper.
- **The daughterboard is shared:** whichever variant is chosen, every motherboard revision needs its post(s).
  - An older motherboard without posts still takes the notched module.
  - A notched module is also the only kind that fits a motherboard with posts.
