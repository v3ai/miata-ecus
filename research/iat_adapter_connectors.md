# Air-temperature adapter leads: the connectors that plug into the stock harness

An adapter lead lets a GM open-element air-temperature sensor (Delphi 25036751 type) use the car's own IAT wires
without cutting the harness: one end plugs into the harness plug that normally goes to the airflow meter (1990–97) or
to the airbox IAT sensor (1999–2005), the other end takes the GM sensor's plug. Speedy EFI, MiataSource and Ballenger
sell such leads. This page lists the parts for the end that plugs into the car.

**The end we need is the meter's or sensor's own half**, with male blades. Repair pigtails sold for these cars
("air flow meter connector", "IAT connector") are copies of the harness side, the wrong half, though they identify the
connector family.

**Nothing here has been test-fitted yet.** Each part below is sold for this job or for a connector named as the same,
but nobody on this project has plugged one into a Miata harness. Before building a batch: fit one to a real harness
plug, and ring out which cavities carry the IAT wires (no source maps the wire colours to cavity positions; the sensor
has no polarity, so swapping signal and ground doesn't matter).

Researched 2026-11-28.

| Car | Harness plug | Mating part (meter / sensor side) | IAT wires at the plug | Confidence |
|---|---|---|---|---|
| 1990–93, 1.6 vane airflow meter | 7-way sealed, family not identified | Hummelink "1.6 Mx-5 Miata AFM Connector (Intake Air Temp)", P/N AFMNA6M: housing, yellow face seal, 7 flat-blade terminals, 7 wire seals; EUR 15.12, backordered when read | G (red/green) signal to ECU 2P; C (black/light green) ground to ECU 2D (1990 wiring diagram) | Good: the housing in Hummelink's photos matches the one on Speedy EFI's 1989–93 adapter (same ribs, latches and yellow face seal). Maker and its own P/N unknown. 1989 not checked |
| 1994–97, 1.8 airflow meter with built-in IAT | Yazaki 090II 5-way: Ballenger's plug housing CONN-100680 lists "1994 Mazda Miata" | Ballenger CONN-100984, 5-way 090II receptacle ("mate to Toyota/Subaru MAF ... break out the air intake temperature signal to a remote IAT without cutting into the factory harness"), $5.99; terminals CONN-100069 (Sumitomo TS male, 20–16 AWG); seals CONN-00145; kit CONN-76059; ready-made pigtail CONN-86059 | red/black signal, black/blue ground (1994 diagram) | Good for 1994; 1995–97 inferred (MiataSource sells one adapter for 1994–97; no 1996–97 diagram read) |
| 1999–2005, separate sensor in the air filter box | 2-way, the common Japanese boost-solenoid connector | Ballenger CONN-85972 "Mazda IAT to GM Delphi / Packard IAT Adapter Harness" (Mazdaspeed Miata), complete lead, $12.99, 6–36 in. Its Mazda end on its own: 2-way receptacle CONN-100305, retainer CONN-100306, Econoseal J male terminals CONN-100005 (1.8 mm tab, 20–16 AWG), seals CONN-00119 (kit CONN-75730, pigtail CONN-85730) | pink/blue signal to ECU 2B, black/red ground to 3F (2000 diagram); 4N / 4O on 2001–05 | Good for the Mazdaspeed. Other years inferred: one Mazda sensor P/N (BP4W-18-845, per a dealer parts site) covers all 1999–2005 Miatas |

The GM end of every lead is the Delphi/Packard GT150 2-way plug (Ballenger CONN-51558, terminals CONN-56468, seals
CONN-56559), or the GM sensor's own pigtail spliced on.

## 1990–93: the fuel pump
The vane meter also holds the fuel-pump contact (plug terminals A and B on the 1990 diagram). With the meter gone the
pump doesn't run unless something else switches it: see INSTALL.md section 7, "Taking the airflow meter out". The
7-way adapter is a convenient place for that section's link between the pump-contact cavity and the old signal
cavity. Speedy EFI fits a pump jumper only on request.

## Still open
- Fit each part to a real harness plug; map wire colours to cavity positions.
- 1989 against 1990–93; 1996–97 against 1994–95.
- The 1.6 connector's maker, pitch and terminal part number; Mazda's own part numbers for the plugs.

## Sources
- https://hummelink-modifications.nl/1-6-mx-5-miata-afm-connector-intake-air-temp
- https://speedyefi.com/product/89-93-mazda-miata-vaf-maf-delete-plug/
- https://miata-source.com/products/90-93-afm-to-iat-harness , https://miata-source.com/products/94-97-maf-to-iat-harness
- Ballenger Motorsports, bmotorsports.com product pages: CONN-100680 (products_id 3235), CONN-100984 (4325),
  CONN-85972 (4224), CONN-100306 (1872, the receptacle's description), CONN-100005 (793)
- https://www.mazdapartsnow.com/genuine/mazda~air-temperature-sensor~bp4w18845
- Mazda 1990 and 2000 wiring diagrams; 1994 service manual (via Mitchell) for the IAT wire colours
