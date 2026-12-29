# 1989-93 and 1994-95 as two boards (draft)

The shared 1989-95 board becomes two. Each is one PCB with the motherboard and daughterboard on it. **Not for ordering:** nothing here
has been built, the parts lists and schematics still describe the shared board, and the daughterboard part is due to be laid out again.

| | `one8993` | `one9495` | shared board |
|---|---|---|---|
| Links between years | none | none | 5 |
| Solder jumpers | 2 (tachometer, airflow meter wire) | 1 (tachometer) | 3 |
| Parts | 298 | 294 | 303 |

**1989-93**
- The main radiator fan's relay wire is 1R (1L is empty in Mazda's 1990 table, page F-129), so the fan output goes to 1R. The shared
  board drove 1R as a second fan. The second fan output is not connected.
- Throttle sensor: 1N carries 5 V through R28, now 270 ohm, and 2L joins 2M as the throttle signal. There is nothing to set: a manual car
  with the kit's sensor uses 1N, 2D and 2L, an automatic its own sensor on 2M. On an automatic 1N is a contact that closes to ground at idle;
  R28 then limits it to 19 mA. With the kit's 2 kohm sensor the signal tops out near 4.2 V, which the throttle calibration takes care of.
- R38 and R39 (injectors 3 and 4 on 2Y and 2Z) stay as empty places, for a car wired with one wire per injector. Never fit R39 on an automatic.

**1994-95**
- Injectors 3 and 4, the condenser fan (2S) and the pressure regulator solenoid (2R) are plain tracks.
- 1N (idle contact), 1R (EGR solenoid) and 2L (rear defroster relay) are not connected. The shared board tied 2L to an analog input.
- From a redrawn 1994 wiring diagram; no Mazda original has been found for 1994-95.

Checked on both: no open connections, netlist against the circuit, spacing, track currents (all under 10 C rise).
