# Daughterboard key: half-moon notch with D5 in it (mockup, 2026-12-09)

> **Built into the boards on 2026-12-12:** daughterboard rev 0.15 has the notch, and motherboards rev 0.21 / 0.17 / 0.18 have D5 in
> it. The spot was clear on all four years. Still to do: measure D5's height and try a module turned round.

A way to make it physically impossible to solder the castellated daughterboard on turned 180 degrees, without
buying another part.

**Why it matters.** The module's outline is a plain 125 x 70.5 mm rectangle, and both long edges carry 40 half-holes
at the same pitch, so it fits its lands either way round. Turned, its battery pins J1.1-2 land on the motherboard's
HTR_GND lands JD2.39-40, and its ground pins land on the battery lands, which puts the battery straight into ground.

**The key:**

- **On the daughterboard:** a half-moon notch, radius 3.3 mm, in the middle of its right edge at (225, 88). That edge
  has no castellations.
- **On the motherboard:** **D5**, a part every motherboard already has, moves into the notch.
  - **What it is:** the boost valve's freewheel diode, an SS34 in SMA (DO-214AC, LCSC C8678, about 2.0-2.4 mm tall),
    from OUT_BOOST to AUX_VBAT. It is added in `scripts/mb_common.py`, so it is on the BOM of every year: no new part
    and no new BOM line.
  - **Where:** centre (240.22, 130), 0 degrees. It straddles the module's edge (x 239.5). Its cathode pad (AUX_VBAT)
    and the inner 1.63 mm of its body are inside the notch. Its anode pad (OUT_BOOST) is outside the module, toward
    JP6, where OUT_BOOST already runs (JD1.37 to JP6.3).
- **Right way round:** the notch's edge clears D5's body and pads by 0.61 mm.
- **Turned 180 degrees:** the right edge has no notch. The module comes down on D5's body (5 mm² of it under solid
  board) and stands about 2 mm up, off every land, so it cannot be soldered that way.
- **Why the radius is 3.3 mm:** it was 3.0 mm, made 10% bigger for more room round D5 (D5 stayed put, so its gap
  doubled and the turned module still lands on the same 1.63 mm of its body). The daughterboard's microSD socket J4
  and status LEDs come to 3.3 and 3.7 mm from the middle of the edge, so 3.3 mm is about as big as it can get there.
  That is why D5 straddles the edge rather than sitting wholly inside the notch: its footprint's body is 4.7 x 3.1 mm and its pads 6.5 mm end to end, which would
  need a radius of about 4.5 mm.

Made by [scripts/mockup_key.py](../../scripts/mockup_key.py) from the released daughterboard (rev 0.14) and the 1989-95
connector mockup ([../2026-12_1989-95](../2026-12_1989-95/README.md), not routed). The pictures come from
[scripts/render_key_fit.py](../../scripts/render_key_fit.py) and [scripts/render_area.py](../../scripts/render_area.py):

```
python3 scripts/mockup_key.py boards/daughter/miata_ecu_daughter.kicad_pcb mockups/2026-12_1989-95/miata_mb_8995_mockup.kicad_pcb mockups/2026-12_module-key
python3 scripts/render_key_fit.py mockups/2026-12_module-key/miata_mb_8995_key.kicad_pcb mockups/2026-12_module-key/renders
```

Files: `miata_ecu_daughter_key.kicad_pcb` (the daughterboard with its notch) and `miata_mb_8995_key.kicad_pcb` (the
1989-95 motherboard with D5 moved). Daughterboard coordinates are its own; motherboard coordinates are those +
(14.5, 42), the module's place on every motherboard.

## Pictures

The module's outline is drawn over the motherboard (green the right way round, red turned 180 degrees). D5's body is
filled in, orange where it is clear and red where the module comes down on it; its pads are outlined in black.

| | Right way round | Turned 180 degrees |
|---|---|---|
| Whole board | ![right](renders/fit_right.png) | ![turned](renders/fit_turned.png) |
| Close-up | ![right, close-up](renders/fit_right_closeup.png) | ![turned, close-up](renders/fit_turned_closeup.png) |

The notch on the daughterboard:

| Top and bottom copper | Inner planes (In1-In4) |
|---|---|
| ![](renders/daughter_notch_outer.png) | ![](renders/daughter_notch_inner.png) |

## Why D5

The candidates were the parts fitted on both 1989-95 BOMs. The year links R38-R42 are fitted on only one build, so
they can't serve.

| Part | Package, height | Nets | For it | Against it |
|---|---|---|---|---|
| **D5** (chosen) | SS34, SMA, ~2.1 mm | AUX_VBAT / OUT_BOOST | tall; OUT_BOOST already passes the spot; a freewheel diode doesn't mind a longer loop | AUX_VBAT needs a track of 70 mm or more from J5.8 |
| D1, D2 | SS34, SMA, ~2.1 mm | VBAT_IN / OUT_IACV, OUT_VVT | same height | they sit by their module pins at the top (y 90.6); moving them costs two longer tracks each |
| F4 | 1812 PTC, height not checked | VBAT_IN / AUX_VBAT | — | lower, and a PTC heats |
| F1 | 2920 PTC | VBAT_IN / HTR_PWR | — | 6 x 9 mm, too big for a notch here |
| R29 | 0805 0R | HARN_2L / IN_AUX1 | — | about 0.5 mm tall: a turned module would still nearly touch its lands |

## What changed

- **Daughterboard:** the right edge's Edge.Cuts line is split round a 3.3 mm arc at y 88. One GND stitching via
  near it is taken out, with the 0.5 mm F.Cu stub from the RUN LED's GND pad to it (the pad stays on the F.Cu GND
  pour). The planes are filled again and pull back from the new edge.
- **Motherboard:**
  - D5 moved from (145, 178.7) to (240.22, 130), its reference to (242.1, 127.4), clear of the module outline.
  - The IN_AUX3 track along y 130 (module to JP6.1) and one GND stitching via under D5 are taken out. IN_AUX3 has to be
    routed round D5 again, or under it on B.Cu.
  - The module outline's silkscreen line is broken where D5 crosses it.
  - D5's tracks are left to routing (ratsnest only).

## Checks

- **Geometry** (`check_geometry()` in mockup_key.py and the assert in render_key_fit.py):
  - every corner of D5's body and pads on the module's side of the edge is at least 0.3 mm inside the notch;
  - the turned module's outline overlaps D5's body.
- **DRC (KiCad 7):**
  - The daughterboard has exactly the released board's baseline, 101 courtyards_overlap and 199 lib_footprint_issues,
    so the notch adds no clearance errors.
  - The motherboard is compared with the connector mockup it was made from:

| DRC item | Connector mockup | With the key | Why |
|---|---|---|---|
| hole_clearance | 4 | 4 | J4 (USB-C), as on the released board |
| starved_thermal | 2 | 2 | J4, as on the released board |
| lib_footprint_issues / _mismatch | 36 / 2 | 36 / 2 | library paths, as on the mockup |
| track_dangling | 17 | 17 | the mockup's stripped bottom strip |
| unconnected_items | 55 | **56** | +1: IN_AUX3, its track along y 130 taken out |
| via_dangling | 8 | **10** | +2: the vias at the two ends of that IN_AUX3 track |

  No clearance, edge or silkscreen errors are added. D5's own pads were never routed in the mockup (it is in the
  unrouted bottom strip there), so it adds no new unconnected item.

## Open points before it goes into a revision

- **Measure D5's height** on a real board. SMA data sheets give 2.0-2.44 mm. Anything much under 2 mm and a turned
  module might still just touch the lands once paste is on them.
- **Check the other motherboard years** (1996-97, 1999-2000, 2001-05) for clearance at (240.22, 130). They have D5,
  but not the same parts round that spot. Move the notch along the edge if one of them is blocked.
- **Route AUX_VBAT** to D5 (from J5.8, the nearest point on it), and IN_AUX3 round it. F4 is a 1.1 A PTC, so a 0.5 mm track is plenty.
- **Silkscreen:** add a note by the notch, such as "D5 IN NOTCH", so whoever fits the module knows why it rocks when
  turned.
- **Rework:** D5's cathode pad sits in the open notch, so it can still be reached with an iron with the module on.

The SMT-standoff version of this key (variants A/B/C with a Sinhoo SMTSO3030CTJ post) misread the idea and has been
taken out. It is in git history at commit 7773f12.
