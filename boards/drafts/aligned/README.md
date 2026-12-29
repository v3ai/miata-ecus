# Aligned mother and daughterboards (draft)

One daughterboard for all years and four motherboards, laid out again on a common grid. Outline, edge pins, screw holes, plugs and
harness header are where they are on the released boards, so the drafts and the released boards line up with each other.

| File | Board |
|---|---|
| `daughter_aligned.kicad_pcb` | daughterboard, 125 x 70.5 mm, 4 layers, all years |
| `mb8995_aligned.kicad_pcb` | motherboard 1989-95 |
| `mb9697_aligned.kicad_pcb` | motherboard 1996-97 |
| `mb9900_aligned.kicad_pcb` | motherboard 1999-2000 |
| `mb0105_aligned.kicad_pcb` | motherboard 2001-05 |

**Not for ordering.** Nothing here has been built or fitted. The schematics, parts lists and fabrication files in the repository still
describe the released boards.

Things to know:
- 1989-95: JP6 and JP7 are solder bridges, closed as delivered. Cut a bridge before closing the other side.
- 1989-93: the injector clamp diodes run close to their limit when each driver fires two injectors in batch mode, on the released board
  as well. Sequential mode roughly halves their heat.
- The knock wire is longer on the 2001-05 motherboard (208 mm, 162 mm released). Look at the signal on the first car.
