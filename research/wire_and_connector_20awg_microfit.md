# Do 20 AWG wire and Micro-Fit 3.0 suit J5 and J2?

**Superseded 2026-12-23:** J2 (since rev 0.24 / 0.20 / 0.21) and J5 (since rev 0.27 / 0.22 / 0.24 / 0.23) are JST PUD headers now: 22 to 26 AWG wire,
3 A a contact, other pin numbers ([INSTALL.md](../INSTALL.md#header-pin-maps)). The currents below still hold; every one of J5's is under 3 A.

Researched 2026-12-12 for motherboards rev 0.21 / 0.17 / 0.18; J5's pin numbers here are those of rev 0.22 / 0.18 / 0.19, where the header is turned. J5 (add-on header) is a Molex Micro-Fit 3.0 2x10,
43045-2012; J2 (wideband) a Micro-Fit 3.0 2x4, 43045-0802. Their plugs are 43025-2000 and 43025-0800 with 43030
terminals.

## Answer

**Yes, both fit our loads.** The connector and 20 AWG copper carry every current on J5 and J2 with room to spare.
Four conditions come with it:

1. **Buy thin-wall wire.** The terminals take insulation up to **1.85 mm** across. 20 AWG GXL (2.1-2.4 mm) does not
   fit. 20 AWG TXL is 1.78 mm nominal but may be 1.90 mm, so measure the reel. Sure fits: **M22759/16 20 AWG**
   (1.47-1.57 mm) or **FLRY-B 0.5 mm²** (1.4-1.6 mm).
2. **Match the plating.** J5's header is tin: use tin terminals (43030-0007 loose, -0001 reel). J2's header is gold:
   use gold terminals (43030-0009 loose, -0003 reel). Mating tin to gold is not recommended.
3. **Keep J5 for signals and small loads.** Fuel pump, fans and coil power go through a relay with its own heavier wire.
4. **Twist or shield the sensitive pairs** (CAN, VR, knock), and give the sensors a ground of their own.

This is a desk study. No crimp has been made, pulled or heated, and the connector is not rated to an automotive
standard (its specification cites UL, CSA, IEC and EIA tests, not USCAR-2 or LV 214). It is unsealed: cabin use only.

## Current

Micro-Fit rating with every circuit loaded and a 30 °C rise, tin terminals, 20 AWG: 5.5 A at 6 circuits, 5 A at 12,
4.5 A at 24 (Molex PS-43045-001 rev P4, "reference only"). Molex gives no row for 8 or 20 circuits; between its rows
that is about **5.3 A (J2)** and **4.7 A (J5)**. The tin parts' limit is 105 °C including the rise.

| Circuit | Most it carries | Share of the rating | 20 AWG? |
|---|---|---|---|
| J2 heater pair (pins 3, 4) | about 2.3 A warming up, 1 A steady; 3 A fuse F1 | under 60 % | Yes |
| J2 signals (1, 2, 5, 6) | milliamps | - | Yes, 22 AWG is enough |
| J5-13 +12 V | 1.1 A, fuse F4 | 23 % | Yes |
| J5-19 boost valve | 0.45 A (MAC 35A, 5.4 W), 0.54 A at 14.4 V | 12 % | Yes |
| J5-18, J5-9 relay coils | 0.12-0.17 A | 4 % | Yes |
| J5-20, J5-10 coil triggers, flex, 0-5 V, +5 V | milliamps to 0.15 A | - | Yes, 22 AWG is enough |

Wire heating at those currents is about 5 °C at 2.2 A and 9 °C at 3 A in a bundle (calculated from the FAA's AC 43.13
curves). Use insulation rated 105 °C or more; common 80 °C hook-up wire is not enough if a fuse sits just under its
trip current in a hot cabin.

**The fuses are the weaker link.** Resettable fuses hold less when hot. Littelfuse's 1.1 A part of this type holds
0.71 A at 60 °C and 0.52 A at 85 °C, and its 3 A part 2.35 A and 1.98 A. Those are not our exact parts, but a boost
valve on F4, or the sensor's warm-up on F1, could trip in a very hot cabin. Check F1's and F4's own data sheets.

## Voltage drop

20 AWG is about 37 mΩ per metre cold, 47 at 85 °C. (Calculated.)

- **Heater:** 2.3 A over 3 m each way loses 0.5-0.65 V. Harmless: the controller regulates the heater's effective voltage.
- **Shared grounds are the real risk.** 1.1 A through 4 m of a ground that sensors also use shifts them by
  160-205 mV, 3-4 % of a 0-5 V sensor. Use **J5-3 for sensors only** and J5-12 for anything that draws power.

## Signals

- **CAN (J5-11, J5-1):** must be a twisted pair, about 120 Ω. The board terminates its end, so run the pair to the dash
  as the bus itself, with the other terminator there, not as a long stub. The two pins face each other in the header.
- **VR (17 / 7, 16 / 6) and knock (8):** shielded pair, shield grounded at the ECU end only.
- **Wideband:** Bosch's own controller (LT4) asks for no more than 1.5 m between sensor and controller, and twists UN
  with VM and the pump pair. Bosch's LT2 harness is 20 AWG throughout; MoTeC asks for at least 20 AWG and sells a
  2.5 m lead. Keep ours as short as the car allows.

## The connector itself

- 30 mating cycles; a terminal holds at least 24.5 N in its housing, the latch at least 58 N.
- Leave 12.7 mm (J2) or 25.4 mm (J5) of free wire behind the plug before the first tie (Molex).
- Crimp tool: Molex 63819-0000, about $495. Molex validates its crimps with its own tools only. Pre-crimped 20 AWG leads
  avoid the tool: 79758-0010 (tin, 300 mm) for J5 and 79758-0012 (gold) for J2, terminal on both ends: cut in half.
- LCSC on 2026-12-12: 43045-2012 C485575 (657 in stock, $2.92), 43045-0802 C505074 (1,315, $1.59), 43025-2000 C485324,
  43025-0800 C127351, 43030-0007 C293530.
- Others using it: Innovate's LM-2 sensor port (user reports) and an open microRusEFI wideband add-on. rusEFI's uaEFI
  uses Mini-Fit Jr instead.

## If it has to change

**Mini-Fit Jr** (4.2 mm) takes insulation of 1.3-3.1 mm, so TXL and GXL both fit, and 9 A. It costs board area we do
not have under J5 today, and Innovate's plug would not fit J2. TE Micro MATE-N-LOK is worse (1.52 mm insulation).

## Innovate's own cable

Its wire gauge is not published; one user says 24 AWG. At 24 AWG the heater drop over 2.5 m is about 1 V at 2.3 A
(calculated), still harmless. Its terminal plating is unknown, so J2's gold header may be the wrong match. The pin
order on J2 is a guess until a cable has been metered: [TODO.md](../TODO.md).

## Sources

Read: Molex [PS-43045-001 rev P4](https://static.chipdip.ru/lib/023/DOC030023688.pdf) (a distributor's copy; a later
revision may exist), [ATS-639104500](https://www.farnell.com/datasheets/3436059.pdf) (crimp and insulation limits),
[catalogue pages with the suffixes](https://datasheet.octopart.com/43045-1012-Molex-datasheet-7585644.pdf);
Prysmian [TXL](https://na.prysmian.com/sites/na.prysmian.com/files/media/documents/DB-F-043H2008%20TXL.pdf) and
[FLRY-B](https://na.prysmian.com/sites/na.prysmian.com/files/media/documents/DB-F-049V2000%20FLRY-B%20ISO%20Chrysler%20Ford%20GMW%20LV.pdf);
NASA on [M22759/16](https://nepp.nasa.gov/npsl/wire/22759/22759_16.htm); FAA
[AC 43.13-1B chapter 11](https://www.faasafety.gov/files/events/SO/SO35/2020/SO35100907/AC_43.13_Chapter_11_Electrical.pdf);
AMP's [rules for tin contacts](https://www.mikrocontroller.net/attachment/388232/Amp_-_Zinnkontakte_sncomrep.pdf);
Bosch Motorsport's [LT4 data sheet](https://cdn.shopify.com/s/files/1/0057/7712/9587/files/Lambdatronic_LT4_Datasheet.pdf) and
[LT2 guide](https://www.bosch-motorsport.com/media/downloads/lambdatronic_lt2_sport_quickstart_guide.pdf); TI
[SLLA270](https://www.ti.com/lit/pdf/slla270) on CAN.
Seen only in search results, not read: the LM-2's connector, the 24 AWG claim, the crimp tool's price.
