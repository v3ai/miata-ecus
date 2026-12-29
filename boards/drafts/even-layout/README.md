# Evened-out daughterboard layout (draft)

The aligned layout with its empty space spread out. **Not for ordering:** the wiring is a quick test, without the wide power copper.

- Not moved: processor, the eight low-side drivers Q1-Q8, the three rows of small parts bottom left, buttons, microSD card, lights.
- Similar parts keep their original tight spacing; only whole groups moved, so the empty space is shared between groups.
- Injector clamps D46-D49 and their diodes D42-D45 moved 11.5 mm right as one block, centred between the ignition parts and the card.

Checked: all 697 connections routed, no spacing errors, no overlapping parts, only 45 and 90 degree tracks. 4.45 m of track, 614 vias.
Still weak: 23 edge pins join the ground plane through too few spokes; to be fixed in the full routing.
