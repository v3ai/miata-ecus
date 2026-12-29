# Throttle sensor bracket, 1989-93

Holds a real throttle position sensor (Bosch 0 280 122 001 or a copy of it, below) on the 1.6 throttle body in place of the stock
switch. Machined aluminum, 65.5 x 77.5 x 10.2 mm, 44 g. Goes in the 1989-93 complete kit with the sensor and its screws.

| File | What it is |
|---|---|
| `tps_bracket.step` | the part, for the machine shop |
| `tps_bracket_drawing.pdf` | the drawing: material, sizes, threads |
| `tps_bracket_test_print.stl` | the same shape for a 3D printer, to try the fit first |
| `make_bracket.py` | makes the three files above |

## The sensor
Kia's $50 part (0K24718911, 0K01118911, 0K30A18911) is listed as interchangeable with the **Bosch 0 280 122 001**, fitted to Volvo, Opel,
Saab, Peugeot, Fiat, Hyundai and Kia cars. Bosch's [data sheet](https://www.motofab.com/data/pdf/bosch_tps_1100_1150.pdf) gives the sizes this
bracket is made to: M4 screws 30.5 and 24.5 mm from the shaft, 15.1 mm nose, 8 mm shaft; and 2 kohm +-20 %, -40 to +130 C, 2 million cycles.
Prices found on 2026-12-29, shipping not included:

| Sensor | Price each |
|---|---|
| Unbranded, Alibaba, 50 to 100 pieces | $1.42 to $3.50 (search results, listings not opened) |
| NTY ECP-AR-013 | $2.53 [cars245](https://cars245.com/en/item/bosch-0280122001-sensor-throttle-position/), EUR 4.47 [Trodo](https://www.trodo.com/sensor-throttle-position-nty-ecp-ar-013) |
| Automega 150061510 | $3.36 (cars245) |
| Topran 205 631 | $7.33 (cars245) |
| Delphi SS10992-12B1 | $8.81 (cars245) |
| Made-in-China, for Hyundai 35170-22010 | $8.00 from 10, $7.50 from 100, $6.00 from 500 [China Runtong](https://china-runtong.en.made-in-china.com/product/gtwpaSqOfUcs/China-Throttle-Position-Sensor-TPS-480ee1008051-471q1l1107800-35170-22001-35170-22010-35170-23000.html) |
| Famous Brand ECC1099, closeout, 30-day warranty | $12.95 [RockAuto](https://www.rockauto.com/en/catalog/kia,2000,sportage,2.0l+l4,1434280,fuel+&+air,throttle+position+sensor+(tps),5136) |
| Holstein 2TPS0087 | $19.36 (RockAuto) |
| Walker 2001332 | $23.79 (RockAuto) |
| Standard TH291, Beck/Arnley 1580486, Wells 5S5504 | $30.79, $31.89, $33.99 (RockAuto) |
| Bosch 0 280 122 001 | $24.76 (cars245) |
| Kia 0K24718911 | about $50 |

Not at DigiKey, Mouser, Newark or Arrow, going by a search. RockAuto's SKP SKTH366 and Dorman 977404 are listed for other Hyundai numbers: do not assume they fit.

Buyers of cheap BMW-type sensors report noisy signals. Try samples first, against a genuine Bosch: sweep each one slowly and look for jumps
or dropouts, cold and hot. Then sweep every sensor before it goes in a kit.

## Does it fit the stock throttle body?
**Very likely, but not proven: nobody has fitted this aluminum part yet.** What each fit rests on:

| Fit | Ours | Evidence |
|---|---|---|
| Sensor to bracket | 30.5 / 24.5 mm, M4 | Bosch's data sheet; the printed mount has 30.48 / 24.51 |
| Bracket to throttle body | screws 69.8 mm apart, slots 5.2 mm wide | an adapter [tested on an NA6 throttle body](https://www.thingiverse.com/thing:4773854) has 69.82, the printed mount 69.78, [another](https://www.thingiverse.com/thing:4861803) 68.96. One [rough plate](https://www.thingiverse.com/thing:2217150) has 76.2; its sensor holes are 3 % off as well |
| Shaft into the sensor | keyed | "the right shaft fitting", "fits the shaft end" ([owner, 2013](https://www.miataturbo.net/megasquirt-18/another-tps-option-90-93mt-tps4185-75375/)) |
| Shaft length | sensor 10.16 mm off the throttle body | bolted straight on, the shaft is too long (same thread); two separately drawn mounts, both pictured on cars, use 10.16 |
| Plug | stock plug, no rewiring | pictured plugged in; a 1990 car ran it with 5 V on 1N, ground on 2D and the signal on 2L, as our board does (same thread, page 2) |

## Before ordering any in metal
Print the STL and try it on a 1.6 manual throttle body, with the sensor that will be in the kit:
1. Measure on the throttle body: spacing of the two switch screws, how far the shaft sticks out, its diameter and its flat.
2. Bolt it on by hand. It must sit flat with nothing forced, and the shaft must not touch the bracket or the end of the sensor.
3. **Safety: the sensor must never stop the throttle.** It has internal end stops 95 degrees apart. Before starting the engine, work the throttle slowly from closed to
   fully open: it must reach both of its own stops and snap shut freely. If it does not, turn the bracket in its slots.
4. Read the sensor in TunerStudio: a smooth sweep, not pinned at either end. The signal may fall as the throttle opens; the calibration handles that.
5. Tighten and repeat 3 and 4. Sensor screws M4 x 12; stock switch screws 1.6 to 2.4 Nm (Mazda's 1990 manual, page F-137).

Compared with the printed original: same bore, slot position and thickness; wider and longer slots; Bosch's own hole spacing; tapped M4 holes instead of pockets for hex nuts, and
a plainer outline that stays inside the original's, so all of it can be cut from one side.

Adapted from [Mazda Miata NA Variable TPS Mount](https://www.thingiverse.com/thing:3414132) by nicholaschase29, licensed under
[Creative Commons Attribution](https://creativecommons.org/licenses/by/3.0/).
