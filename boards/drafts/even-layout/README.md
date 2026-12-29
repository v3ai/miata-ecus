# Evened-out daughterboard layout (draft)

The aligned layout with its empty space spread out. **Not for ordering:** the wiring is a quick test, without the wide power copper.

- Not moved: processor, the eight low-side drivers Q1-Q8, the three rows of small parts bottom left, buttons, microSD card, lights.
- Injector clamps D46-D49 and their diodes D42-D45: centred between the ignition parts and the card, 11.4 mm apart (were 7.6).
- Also spread: power corner, ignition column, injector logic, the wideband rows and the parts under the card.

Checked: all 697 connections routed, no spacing errors, no overlapping parts, only 45 and 90 degree tracks. 4.41 m of track, 611 vias.
Still weak: 23 edge pins join the ground plane through too few spokes; to be fixed in the full routing.
