# 1996–97 car in 3D

A 3D model of the whole car (US, left-hand drive, 1.8 BP engine, 5-speed manual, A/C, power steering, ABS, air bags, soft top). Every piece can be clicked and says what it is, how it works and how it is wired. The page is `viewer/car.html`; the wiring and the live values come from `viewer/electrical.js`.

## Files
- `hard.py`: the hard points every system must meet. `lib.py`: modelling helpers and the material names. `run.sh`: build and render. `check.py`: checks.
- `systems/<system>.py`: builds one system: `from lib import *`, `reset()`, then `part(id, objects…)` for each piece, at the end `export('<system>')`.
- `info/<system>.json`: the texts, one record per part.
- `viewer/car/`: what the page loads.

## Space
Metres. x+ = the car's LEFT (US driver's side). y = 0 at the front axle, growing to the REAR. z up, ground at 0. The front of the car therefore looks to −y. Model everything in its place on the car, not at the origin. Hard points in `hard.py` win over your own idea of a position; if one is clearly wrong against photos, tell the lead instead of moving on your own.

## Parts
- One object per piece a mechanic would name or order: a connecting rod, its bolts (one group), its bearing shells. Not one lump "engine". Left and right are separate (`_l`, `_r`), cylinders are numbered 1–4 from the front.
- Ids: `<prefix>_<what>[_n][_l|_r]`, lower case, unique over the whole car; the prefix is given per system.
- Repeats of one mesh (valves, lug nuts, rollers): `same()`.
- Real shapes: ribs, flanges, parting lines, bolt bosses, stamped beads, chamfers, radii on every visible edge (nothing in a car has a perfectly sharp edge), clips, labels where the real part has them. No floating pieces: everything touches what holds it.
- Hidden pieces count too: the user takes the car apart on screen.
- About 150,000–350,000 triangles per system unless told otherwise; spend them on what one sees. Tubes of 12–24 sides, big round parts 64–96.
- Materials only by the names in `lib.MATS` or `wire_<Mazda colour code>`, e.g. `wire_B/W`. Another one needed: ask the lead.

## Records: `info/<system>.json`
`{"parts": {"<id>": {…}}}` with
- `name`: what a mechanic calls it. `group`: the sub-assembly, e.g. "Valve train".
- `what`: one or two sentences: what it is and where it sits.
- `how`: two to five sentences: how it works, in plain words, exact, for this car. Not filler. Say what moves what.
- `fails` (optional): how it wears and what one notices.
- `specs` (optional): `[["Bore", "83.0 mm", "source"]]`. Only numbers you found in a source; the source is a short name ("Mazda 1996 manual", "parts maker listing"). Never invent a number.
- `with`: ids of the pieces it works with or bolts to (also of other systems, if you know them).
- `wire` (optional): ids from `viewer/electrical.js` PARTS that are this piece, e.g. `["inj1"]`. The page then shows its circuit, wires, pins and live volts. Use only ids that exist.
- `off`: unit vector `[x, y, z]` in which the piece comes off when the car is taken apart, and `step`: 1 = comes off first, higher = deeper inside.
- `sure`: "measured" (shape and size from published dimensions), "photos" (made after photos) or "estimate". Be honest.
- `anim` (optional): how it moves; the crank turns by angle A (degrees), all angles right-handed about `axis` through `at`:
  `{"k":"spin","of":"crank","ratio":1,"axis":[0,1,0],"at":[x,y,z]}`; `of` may be `crank`, `input` (gearbox input = crank with the clutch closed), `output` (after the chosen gear), `wheel` (left/right road wheels), `fan`, or a gear name (`g1`…`g5`, `gr`: turns with that gear's ratio);
  `{"k":"piston","cyl":1}`, `{"k":"rod","cyl":1}`; `{"k":"valve","cyl":1,"side":"in","dir":[x,y,z]}` (dir = opening direction; also for its lifter, and spring with `"squash":1`);
  `{"k":"swing","on":"<control>","axis":…,"at":…,"deg":[from,to]}` and `{"k":"slide","on":"<control>","by":[x,y,z]}`; controls: `hood trunk door_l door_r lids top window_l window_r steer throttle clutch_pedal brake_pedal shift_x shift_y wiper susp_fl susp_fr susp_rl susp_rr`; for the automatic (system `auto`, pieces `at_`) also `selector` (0 = P, in steps of .2 to 1 = the lowest position) and `at_button` (overdrive off, hold).
  The crank turns clockwise seen from the front of the car, which is right-handed about `[0,1,0]`: ratio +1.

## Motion rules (what the page does with `anim` and `ride`)
- **The position you model** is the one with every control at 0: crank angle 0 = cylinder 1 at top dead centre on its firing stroke, so pistons 1 and 4 at the top, 2 and 3 at the bottom, crank pins to match; all valves shut (the page opens them); cams turned as they stand at crank angle 0; doors, hood and trunk shut, lids down, windows shut, top up, wheels straight, lever in neutral, pedals up, wipers parked, needles at their lowest mark, normal ride height.
- Valve timing: the cams' records carry Mazda's lift as a table under `lift` (cam angle, lift in mm), and the page opens the valves by it. Only while that table is missing does the page use a plain curve of its own (240° of crank, 8 mm, fully open 110° from top dead centre). Firing order 1-3-4-2, so cylinder 1 / 3 / 4 / 2 fires at crank angle 0 / 180 / 360 / 540. The nose of each cam lobe points at its lifter at the moment of full lift.
- Slides that depend on the gear (sleeves, forks, rails) are described under `notes` in `info/gearbox.json`; a needle with a `needle` table (value, angle) follows that table instead of a plain 0 to 1.
- **`ride`** (optional): what the piece is mounted on. It then makes that thing's whole movement as well, before its own `anim`. Either a part id (`"ride": "bk_rod_1"`: rod bolts and cap; `"ride": "br_wheel_fl"`: lug nuts, valve) or the name of a control (`"ride": "door_l"`: glass, handle, lock, mirror, door card, seals on the door, door wiring). With a control's name the piece follows the first part whose own `anim` is on that control and which has no `ride` itself: the bonnet, boot lid and door outer panels in `body`, the lid skins, the steering wheel, the lower arm for `susp_…`. Rides may be chained: window glass = `ride: door_l` and its own `slide` on `window_l`. Everything on something that moves needs a `ride`, or it stays hanging in the air. `off` stays in car coordinates.
- A rod between two moving pins: `{"k":"link","from":["<part id>",[x,y,z]],"to":["<part id>",[x,y,z]]}`, points in the modelled position. The page moves each point with its part, puts the piece's `from` point on the first and aims it at the second; no `ride`. A part id of null means a point fixed to the car. For headlight lid links, wiper links, damper bodies and rods (each its own link), tie rods, half shafts (add a `spin` before it in the list), anti-roll bar links. With `"squash":1` the piece is also scaled along its line so that it ends at both points (springs, bellows, rack boots).
- `anim` may also be a list of such records; the first in the list is done first (innermost).
- One-sided controls run 0 to 1: `hood trunk door_l door_r lids top window_l window_r throttle clutch_pedal brake_pedal park_brake wiper antenna key`, and the needles `tach speedo temp fuel oil` (0 = lowest mark, 1 = highest mark). `deg` is `[at 0, at 1]`, so the first number is 0. For `slide`, `by` is the whole way at 1.
- `"ease": "crank"` (optional, on a `swing` or `slide`): the piece follows (1 − cos(180° · u)) / 2 instead of the control u itself, for things pushed by an evenly turning crank, such as the headlight lids. Pieces that `ride` on it inherit that.
- `"round": 1` (optional, on a `swing` with `wiper` or `lids`): the motor turns one way only. While the control goes back from 1 to 0 the piece turns on from 180° to 360° instead of back.
- `"with": "<part id>"` (optional, on a `motor` spin): the engine drives it through that part, at that part's speed, while the current in its own `wire` holds its clutch shut (A/C clutch plate and what rides on it). `ratio` is then only its speed in the explanations.
- `of` may also be `six`: the main shaft of the six-speed gearbox, turned by the gear of the same name as the one that is in.
- After every change of a movement: `node scripts/test_motion.mjs` (direction, ratio and amount of the important movements, no page needed).
- `"span": [a, b]` (optional, on a `swing` or `slide`): the piece makes its whole movement while the control goes from a to b, e.g. the latches of the top first, then its rails. `"gear": [front, rear]` on a `shift_y` slide: it moves only while the lever stands in the plane of those two gears.
- A toothed belt has no `anim` but a field `belt`: `path` (closed line of (x, z) points in running order), `advance` (metres per crank turn). The page moves every point of the belt along that line.
- Two-sided controls run −1 to 1: `steer` (+1 = full left), `shift_x` (+1 = towards the car's left: gears 1/2, 0 = 3/4, −1 = 5/R), `shift_y` (+1 = back: 2, 4, R; −1 = forward: 1, 3, 5), `susp_fl susp_fr susp_rl susp_rr` (+1 = wheel fully up, −1 = fully down). `deg` is `[at −1, at +1]`, e.g. `[-33, 33]`; `by` is the way at +1.
- `spin` `of`: `wheel` is positive when the car drives forward, right-handed about `[1, 0, 0]`. `input` is the gearbox input shaft; the countershaft is `input` with a negative ratio. `g1`…`g5`, `gr` turn with the input shaft divided by that gear's ratio. New: `motor` = turns whenever the motor named in the part's own `wire` draws current (fans, blower, pumps, starter, window motors); `ratio` sets its speed (1 = 600 rpm on screen).
- Lamps: a part with a lamp in `wire` lights up. Its `lens_red`, `lens_amber`, `lens_clear`, `glass_clear`, `reflector` and `filament` faces glow in the colour of the lamps named, so give the lens and the bulb the ids of the lamps behind them, e.g. rear lamp lens left: `["tl_l", "b_l", "t_rl", "r_l"]`.

## Truth
Work from real pictures and Mazda's data. The picture library for this work holds 1,157 of them, sorted by system, with an index and a table of dimensions; use it first. Do not fetch from charm.li: its robots.txt shuts automated visitors out of the manual pages. The same goes for every other site whose robots.txt refuses (check it before the first request). Look at several pictures of a part before you model it. Copyrighted pictures may be looked at, never copied into the repository or used as textures. Texts in your own words. If two sources disagree, say so in `specs` or leave the number out. Compare your render with photos and correct until a Miata owner would say "yes, that is it".

## Work rules
- Read `car3d/JOINTS.md` and `hard.py` again before your last build and before you report: they change without a message.
- The section "Clashes to clear" in JOINTS.md lists pieces that run into each other: clear those with your system's name.
- Edit only your own files. No git commands that change anything. Do not touch other folders of the repository. Pictures and scratch files go to your own scratch folder.
- The machine is shared by many: build and render only through `car3d/run.sh` (it queues), one call at a time, each under a minute or two; `samples=12` is enough.
- Stop only programs you started.
- Nothing that lands in a file may mention who or what wrote it, or contain local paths.

## Who builds what
| system | prefix | pieces |
|---|---|---|
| `body` | `bd_` | outer painted panels: bonnet (hinges, latch, prop, inner frame), front wings, doors (outer skin, inner frame, hinges, latch, handles, beam), rear quarters, boot lid (hinges, torsion bars, latch, lock), front and rear bumper covers with their beams and absorbers, headlight lids' painted skins, cowl panel, sill outer skins, windscreen frame (A posts, header), fuel door, badges |
| `shell` | `sh_` | unibody under the skin: floor, tunnel, firewall, inner wings, spring towers, sills' inside, bulkhead, rear shelf, boot floor, rails, radiator support, seat mounts, underbody braces, splash shields, wheel-arch liners, undercoating, jacking points, drain plugs |
| `glass` | `gl_` | windscreen, door glass and its regulators and motors, soft top complete (fabric, plastic rear window, zip, bows, latches, rain rail), all weatherstrips and seals, door mirrors, wind-screen mouldings, sun visors, inside mirror, tow hooks, licence plate |
| `lights` | `li_` | pop-up headlights complete (sealed beam, bezel, linkage, motor, hand knob, mounts), front turn/parking lamps, side markers, fog lights, rear lamp units with bulbs, sockets, high brake light, licence and boot lamps, horn(s), wipers complete (motor, linkage, arms, blades), washer bottle, pump, hoses, nozzles, power antenna |
| `block` | `bk_` | cylinder block, caps, bearings, crankshaft, rods, pistons, rings, pins, oil pump, pick-up, pan, filter, cooler if fitted, dipstick, rear seal, flywheel, ring gear, knock sensor if fitted, engine mounts and brackets, crank pulley, crank sensor and wheel (1996 on) |
| `head` | `hd_` | cylinder head, gasket, cams, lifters, valves, springs, retainers, keepers, guides, seats, seals, cam caps, cam cover, gasket, oil cap, PCV, cam pulleys, timing belt, tensioner, idler, timing covers, water pump, cam angle sensor, spark plugs, head bolts, thermostat and housings, coolant sensors on the head |
| `intake` | `in_` | air box, filter, airflow meter, crossover tube, resonator, throttle body, throttle sensor and cable, idle valve, manifold with its support, fuel rail, injectors, regulator and its solenoid, coil packs with bracket, plug wires, EGR valve and solenoids, purge valve, charcoal canister, vacuum hoses |
| `exhaust` | `ex_` | exhaust manifold, heat shields, gaskets, down pipe, both oxygen sensors, catalyst, mid pipe, silencer, hangers; fuel tank, pump and sender, filler neck, cap, filter, fuel lines and hoses |
| `cooling` | `co_` | radiator, cap, fans with shrouds and motors, hoses, overflow bottle, heater hoses and heater pipes; alternator, starter, power steering pump, their brackets and belts, A/C compressor, condenser, drier, pipes; heater and blower unit and evaporator under the dash |
| `gearbox` | `gb_` | clutch (disc, cover, bearing, fork), master and slave cylinder and line, bell housing, gearbox cases, input, main and counter shafts, all gears, synchronisers, sleeves, forks, rails, bearings, seals, shift lever, turret, boots, gearbox mount, reverse and neutral switch, speedometer drive |
| `driveline` | `dr_` | propeller shaft with joints, power plant frame, differential (case, cover, ring and pinion, Torsen or open unit, bearings, flanges, mounts), half shafts with joints and boots |
| `suspension` | `su_` | front and rear subframes, upper and lower arms, bushes, ball joints, eccentric bolts, uprights, hubs and wheel bearings, dampers, springs, top mounts, bump stops, anti-roll bars and links, steering rack (inside too), tie rods, boots, steering shaft, column |
| `brakes` | `br_` | discs, calipers, pistons, pads, shields, hoses, hard lines, master cylinder, reservoir, booster, vacuum hose, ABS unit, sensors and wheels, parking brake lever and cables; pedals with bracket and switches; road wheels, tyres, valves, lug nuts, centre caps |
| `cabin` | `ca_` | dashboard, cluster (each gauge, needles, bulbs), vents, ducts, heater panel, radio, switches, centre console, glove box, steering wheel, air bags, clock spring, stalks, key switch, column covers, shifter knob and boot trim, ash tray, lighter |
| `trim` | `tr_` | seats complete (frame, rails, foam, cover, speakers in the headrests), belts and buckles, carpets, door cards with handles, pulls, speakers, window switches, sill plates, kick panels, rear trim, boot lining, spare wheel, jack and tools |
| `electric` | `el_` | battery with tray and cables, main fuse box, cabin fuse box, all relays, ECU (shown opened: the stock one and our board), air bag computer, ABS relays, flasher, cruise unit, grounds, data link connector, every wiring harness with its wires in Mazda's colours and its plugs, branches to every consumer |

Fasteners belong to the piece they hold. The one who builds a piece builds its electrical plug's fixed half; `electric` builds the harness side.
