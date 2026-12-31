# Where systems meet
MASTER for all positions seen from the side: photos/whole/jp95_xray_side.png, Mazda's own see-through side elevation of the 1.8 car, true to scale (2254 px wide version: 1.831 mm per px; y = (px - 478) * 0.001831, z = (713 - row) * 0.001831). Where any number here or in hard.py differs from it by more than 1 cm, the drawing wins: tell the lead. For x (across) use whole/jp95_fourview.png and the bay photo.
Points from the 1990 underbody table: y = station - 0.621, so points noted earlier with - 0.638 move 0.017 to the rear.
Metres, car coordinates. Working values (estimates) unless a source is named. The owner of the piece named first decides; a change goes through the lead.

ENGINE POSITION FINAL (Mazda's side elevation): cylinder 1 at y -0.045, bell housing face at 0.305. All y values below are the new ones. To stay safe against another move, write engine points as CYL_Y[i] or BELL_Y plus an offset.

## Head and intake (`head` owns the head, `intake` the manifold); measured on Mazda's drawings of the BP head, +-3 mm
- Intake face: plane x = -0.084 (the rail under the cam cover overhangs it to -0.110). Port centres (-0.084, CYL_Y[i], 0.6045), ovals 50 mm along y, 30 mm high. Gasket 1 mm.
- Manifold fasteners M8: upper z 0.6325 at y = -0.09, 0.0005, 0.0915, 0.1825, 0.273; lower z 0.5765 at y = CYL_Y.
- Injectors sit in the head above the ports: axis through (-0.080, CYL_Y[i], 0.620) along (-0.53, 0, 0.85), bore 14 mm, seat 12 mm down from that point.
- Plug wells x = 0, y = CYL_Y; plug terminal z about 0.650, boot cap z about 0.745.
- Cam cover: outer edge x -0.112 and +0.110. PCV valve at (-0.104, 0.115, 0.735), pointing (-1, 0, 0.2); breather nipple (0.112, -0.028, 0.738), pointing +x.
- Coil bracket bolts behind the head: y about 0.33, x -0.12 to 0.02, z 0.63 to 0.76.
- Cam angle sensor: on the EXHAUST cam, rear end of the head: axis x = CAM_X[1], z = CAM_Z, body y about 0.305 to 0.365, plug on its rear upper side (Mazda 1997 manual). The 1990-93 1.6 has it on the other cam.
- Valve timing (Mazda 1996 manual): intake opens 5 before, shuts 48 after; exhaust opens 56 before, shuts 14 after the dead centres.

## Head and exhaust manifold (`head` owns the head, `exhaust` manifold, studs, nuts)
- Exhaust face: plane x = 0.082. Port centres (0.082, CYL_Y[i], 0.610), ovals 46 mm along y, 30 mm high. Gasket 1.2 mm, flange 11 mm, y -0.08 to 0.263, z 0.575 to 0.646.
- Nine M8 studs along +x: upper z 0.634 at y = -0.068, 0.0275, 0.1555, 0.251; lower z 0.586 at y = -0.068, -0.012, 0.0915, 0.195, 0.251.

## EGR (`exhaust` owns the nipple, `intake` the pipe)
- Threaded nipple (about M22) on the cylinder 3 runner, pointing to the rear: sealing end (0.122, 0.198, 0.572), axis (0, 1, 0). The pipe goes round the back of the head. Built (`intake`): 14 mm pipe behind the head at y BELL_Y + 0.030, axis z 0.553 between x -0.10 and 0.06 (31 mm clear below the heater outlet), clamp bolt into the head's rear face at (-0.020, BELL_Y + 0.02, 0.526).

## Exhaust and shell
- Beside the bell housing the tunnel flares for the front pipe: left wall at x 0.23 or more for y 0.35 to 0.60 below z 0.30, narrowing to 0.17 at y 1.00.
- The fuel tank has no straps: it hangs by its welded flange, bolted to the body.
- Tank, traced from Mazda's side elevation (whole/jp95_xray_side), settled between `exhaust` and `shell`: TILTED. Flange (outer x +-0.337, y 1.771 to 2.265) from (y 1.773, z 0.344) up to (2.263, 0.468); `shell`'s land lies on it. M8 bolts at right angles to the flange, from below: (+-0.150, 1.782), (+-0.326, 1.930), (+-0.326, 2.130), (0, 2.255). Body above it x +-0.31 at the flange, +-0.28 at the top; top z = 0.573 + (y - 1.930) * 0.1926, y 1.95 to 2.18. Below the flange a sump in two lobes, x 0.052 to 0.280 and -0.280 to -0.147, y 1.807 to 2.000, lowest point z 0.260 at y 1.856: propeller shaft and power plant frame pass between them, roof there z 0.346 at y 1.81 rising to the rear. Pump plate centre (0.110, 2.025), vapour valve (-0.045, 2.012); hoses on it reach z 0.645.
- Tank land (`shell`, agreed with `exhaust`): faces down, z = 0.3465 + (y - 1.773) * 0.2531; opening x +-0.314, y 1.795 to 2.242; outer edges x +-0.339, y 1.739 to 2.268; gap at the right front corner (x -0.339 to -0.290, y 1.74 to 1.80) for the fuel pipes. M8 weld nuts at right angles to the land: (+-0.150, 1.782), (+-0.326, 1.930), (+-0.326, 2.130), (0, 2.255).
- Hump of the floor sheet: underside z = 0.590 + (y - 1.930) * 0.1926 for |x| < 0.28, y 1.93 to 2.23; down to the flat sheet (z 0.549) at x +-0.318, y 1.862 and 2.347. Pump opening x -0.120 to 0.200, y 1.945 to 2.100, zinc cover 45 mm high above it. Filler hose hole (0.300, 2.150, 0.593) r 0.033 with the breather's notch at (0.300, 2.121, 0.622). Pipe hole in the flat sheet (-0.300, 1.835), 32 x 24 mm.
- Filler cap: centre (0.612, 2.493, 0.792), axis (0.20, 0.09, 0.98), 40 mm below the middle of the fuel door (skin.py). Neck from (0.500, 2.335, 0.600), inboard of the wheel arch; its foot stands on the shelf sheet, screw at (0.470, 2.405, 0.556).
- Three fuel pipes climb at the tank's right front corner through a gap in land and flange (x -0.29 to -0.34, y 1.768 to 1.80), at (x -0.298 to -0.323, y 1.786, z 0.345), and pass the shelf through a rubber at (-0.299, 1.835, 0.548); they lie on the hump up to the pump opening.
- Filler hose: leaves the tank to the left, middle (0.300, 2.150, 0.593), 50 mm thick, then back over the left rail to the neck. Breather pipe (13 mm) at (0.300, 2.121, 0.628).
- Fuel lines under the right floor inside the rail: x -0.297 vapour, -0.325 supply, -0.337 return, z 0.190, y 0.80 to 1.67 (the brake pipe runs between them at x -0.312); at y 0.62 to 0.64 they pass below it (z 0.178) inboard to x -0.232, climb inside the tunnel mouth ((-0.204, 0.48, 0.42), (-0.188, 0.37, 0.52)) and run along the firewall at z 0.541 to 0.565, then x -0.326 (supply), -0.348 (vapour), -0.362 (return) forward to y 0.12 to 0.19.
- Silencer (side elevation): round, axis from (0.092, 2.654, 0.284) to (-0.352, 2.728, 0.284), radius 0.095 to 0.102; heat shield under the boot floor at z 0.412. Tail pipe end (-0.525, 2.988, 0.267). Pipe left of shaft and differential: (0.112, 1.79, 0.172), (0.182, 2.19, 0.157), (0.186, 2.50, 0.240). Catalyst y 1.045 to 1.375 at x 0.085, z 0.19. Front pipe: (0.208, 0.379, 0.269), (0.200, 0.555, 0.170), (0.178, 0.850, 0.170). Body hooks bolt to the underside at (-0.215, 1.411, 0.202), and z 0.4155 at (0.20, 2.72), (-0.47, 2.68), (-0.405, 2.86).

## Timing belt
- 145 teeth x 8 mm = 1160 mm, 22 mm wide (parts listings). Crank sprocket 23 teeth, cam wheels 46 (pitch radii 0.02929, 0.05857); idler and tensioner run on the belt's back.

## Cooling and head (`head` owns necks, inlet pipe and pump; `cooling` the hoses and the heater return pipe); estimates from drawings and photos
End centre, direction, outer diameter:
- Thermostat cover neck: (-0.092, -0.19, 0.612), (-0.86, -0.50, 0), 32 mm.
- Water inlet pipe, from the pump behind the steering pump and ahead of the exhaust manifold: (0.232, -0.116, 0.588), (0.97, -0.24, -0.10), 32 mm.
- The inlet pipe's trunk runs up beside the pump: x 0.084 to 0.114, y -0.126 to -0.092, z 0.45 to 0.60, then left above the steering pump with its centre at z 0.595 (radius 0.016). Keep brackets and belts out of it.
- Heater outlet at the rear of the head below the cam angle sensor: (0.052, 0.32, 0.600), (0.98, 0.20, 0), 17 mm. The EGR pipe keeps 15 mm clear of it and its hose.
- Heater return: steel pipe along the exhaust side of the block, ends in an O-ring socket (made by `head`) in the inlet pipe at (0.098, -0.086, 0.488), pointing +y.
- Water pump pulley: 4 ribs, outer radius 0.064, mid-plane y = ALT_BELT_Y.
- No heater water valve on this car: the temperature is set by the blend door alone (Mazda's drawings).

## Body and lights (`body` owns the skin and openings, `lights` the units); measured on Mazda's side elevation and four-view drawing, +-1 cm; skin.py replaces these once it has them
- Left headlight lid, shut, corners (x, y): front inner (0.371, -0.571), front outer (0.628, -0.531), rear inner (0.383, -0.290), rear outer (0.659, -0.270). Height: front edge z 0.665 inner, 0.643 outer; rear edge 0.758 inner, 0.742 outer. Right side mirrored.
- Lid hinge: axis [1, 0, 0] through (x, -0.330, 0.717), swing on `lids`, deg [0, -54], ease crank (same values in skin.json, body.json, lights.json). With the pivot at y -0.332 to -0.328 and z 0.717 the lid touches neither bonnet, nose nor wing; higher it meets the wing, lower or further back the bonnet.
- Headlight motors: behind the lamps, on the front rail. Each with cover, knob, plug and bolts within x +-(0.401 to 0.463), y -0.265 to -0.170, z 0.527 to 0.708; crank shaft at (y -0.220, z 0.580). Crank and link swing in x +-(0.382 to 0.394), y -0.39 to -0.175, z 0.545 to 0.70. Plug mouths (+-0.447, -0.244, 0.666), axis (0, -0.148, 0.989).
- Lid underside: 6 mm under the skin is free for frame and bezel; the bezel's cheeks stand 3 mm inside the lid's side edges.
- Rear lamp opening, left: oval, x 0.335 (y 3.004) round to x 0.690 (y 2.816), 0.156 high, centre z 0.656. Plan of the tail at that height: (0, 3.022), (0.20, 3.018), (0.335, 3.004), (0.45, 2.974), (0.55, 2.930), (0.63, 2.876), (0.69, 2.816), (0.735, 2.745).
- Front turn lamp, left: x 0.326 to 0.626, z 0.535 to 0.597, centre z 0.566; the opening's shallow recess is included. Plan of the nose at that height: (0, -0.752), (0.33, -0.722), (0.45, -0.686), (0.55, -0.640), (0.63, -0.592), (0.68, -0.540).
- Side markers, 0.146 x 0.040 with their recess: front centre y -0.460, z 0.447; rear centre y 2.715, z 0.442.
- High brake light: slot 0.178 x 0.045 in the boot lid, centre line, z 0.787, y about 2.99. Antenna base: right rear wing, about (-0.60, 2.40, 0.867) (photo only: the drawings show no antenna).

- Across the car, read from whole/jp95_fourview.png (+-10 mm, measured, not published): turn lamp x 0.32 to 0.63, z 0.50 to 0.57; lid x 0.355 to 0.635; nose opening to x 0.38, z 0.22 to 0.37; tail lamp x 0.335 to 0.68, z 0.57 to 0.72; boot lid edge x 0.52; high brake lamp to x 0.08, z 0.745 to 0.790; tail pipe notch x -0.494, radius 0.047; windscreen frame x 0.57 at the top corner, 0.71 at the base; mirror outer end x 0.875, z 0.79 to 0.94; seat about 0.46 wide.
- Along the car, top view (+-20 mm): bonnet front edge on the centre line y -0.58, rear edge 0.44; lid rear edge -0.25; rear edge of the folded top's cover 2.39; boot lid front edge 2.50.
- Overhangs published by Mazda: 805 front, 880 rear.

## Suspension, steering and shell (see susp_if.py; Mazda 1990 manual, underbody dimensions, +-15 mm in y and z)
- All of it stands in susp_if.py, which follows Mazda's side elevation: import it, do not copy numbers.
- Frame rails x 0.400, underside z 0.160 (floor part). Front subframe studs (0.406, -0.029) and (0.406, 0.041); its rear bolts (0.300, 0.396, 0.267) and (0.300, 0.518, 0.183) in the sloping rail; rear subframe studs (0.400, 2.072) and (0.400, 2.446); front roll bar bracket y -0.273.
- Steering shaft: lower joint (0.271, 0.064, 0.331), upper joint (0.350, 0.345, 0.519), then on the column's axis through the firewall (y 0.40 to 0.46, z 0.54 to 0.56, x 0.350, free radius 0.036): 30 mm radius stays free round the whole line.
- Column brackets: upper (0.350, 0.725, 0.650), lower (0.350, 0.500, 0.572) on the pedal bracket; ignition lock (0.350, 0.916, 0.716).
- Engine perch = mount foot (0.178, 0.148, 0.253).
- The shallow front of the oil pan runs above the steering rack: above z 0.245 for y -0.145 to 0.095 (|x| under 0.19); its deep part starts behind the cross beam, y 0.100. The rack's valve housing reaches (0.256, 0.035, 0.293): keep |x| under 0.20 there.
- `shell` builds the rear brace of 1994-97 (three tubes from the rear subframe to the rails); `suspension` the front performance rod.

## Firewall (`shell`); from the 1995 bay photo, +-0.03
- Upper part (z 0.55 to 0.85) at y about 0.395 (FIREWALL_Y), toe board sloping back to y 0.560 (TOE_Y) at the floor. Behind the cam angle sensor (to y 0.365) and the heater outlet it must leave room: recess there if photos show one.
- Profile of the wall (Mazda's underbody drawing, side view, +-0.015), y at z: 0.395 from 0.763 down to 0.400; 0.405 at 0.348; 0.457 at 0.293; 0.518 at 0.248; 0.575 at 0.206. Above it the cowl front panel goes on 4 mm further forward, up to z 0.800 in the middle and 0.788 at x 0.655. Recess 13 mm deep behind the cam angle sensor: x -0.017 to 0.107, z 0.65 to 0.73. Tunnel mouth: half width 0.238 at z 0.30, 0.204 at 0.50, top z 0.53.
- Other holes: steering column (0.350, 0.536) r 0.036; heater pipes HEATER_PIPES r 0.017; throttle cable (0.278, 0.391, 0.755) r 0.0095 along (0.024, 0.020, -0.026), with rubber ring; passenger side (-0.330, 0.628) r 0.021, A/C pipes (-0.265, 0.675) 60 x 52 mm, harness (-0.560, 0.690) r 0.017 and (0.587, 0.700) r 0.015, speedometer cable (0.205, 0.672) r 0.013, evaporator drain (-0.262, 0.410) r 0.013 (goes on through the box in front of it at y 0.35 to 0.39), vapour line slot x -0.186, z 0.505 to 0.563, wiper motor shaft (-0.440, 0.790) r 0.018 (cowl front and the box behind it), (-0.372, 0.600) r 0.014, (-0.545, 0.610) r 0.042.
- Booster: mounting face y 0.395, centre (0.41, 0.640) (side elevation), four M8 studs at +-38 / +-40 mm, rod hole 50 mm. Pedal bracket behind it, face z 0.585 to 0.690, pivot (y 0.475, z 0.670). Clutch master cylinder at (0.545, 0.640).
- ABS unit (`brakes`, with its relays and control unit): centre (-0.458, 0.210), relay box at y 0.283. Main fuse box (`electric`): centre (-0.564, 0.244).

## Floor and rails (`shell`; Mazda 1990 manual, underbody drawing; * printed, the rest scaled, +-10 mm)
- Floor sheet z 0.205 (rails below it, underside 0.160*), flat from y 0.56 to 1.66. Carpets, pedals, console stand on z 0.206.
- Seat cross member y 1.04 to 1.155, top z 0.250. Seat bolts M8: front (0.212 and 0.532, 1.090), rear (0.212 and 0.575, 1.510), top z 0.243.
- Rear bulkhead leans: foot y 1.66 at z 0.205, top y 1.806 at z 0.548. Shelf and rear floor sheet z 0.551.
- Front side members x 0.346 to 0.454, z 0.435* to 0.520; rear ones x 0.341 to 0.449, z 0.454* to 0.548.
- Tail panel y 2.93* (bumper bolts x 0.332, z 0.519*). Spare wheel well x +-0.33, y 2.50 to 2.90, floor z 0.420.
- Sill pinch weld: lower edge x 0.672, z 0.150.
- Upper edge of the inner wing (front wing bolts on): x 0.625* at y -0.275*, 0.642 at y 0, 0.665 at y 0.487*; z about 0.72, 0.77, 0.79.

## Shell surfaces to keep clear of (`shell`, as built; mirror for the right side)
- Inner wing, side towards the engine, x at height z 0.55 / 0.60 / 0.65 / 0.70: at y -0.44: 0.611 / 0.619 / - / -; y -0.24: 0.553 / 0.574 / 0.604 / 0.629; y -0.15: 0.504 / 0.530 / 0.582 / 0.622; y -0.07 to 0.14: 0.473 / 0.495 / 0.529 / 0.579; y 0.23: 0.504 / 0.524 / 0.549 / 0.592; y 0.32: 0.565 / 0.576 / 0.588 / 0.605; y 0.39: 0.608 / 0.612 / 0.617 / 0.623. Harness, hoses and tanks stay inboard of it, never behind it: the wheel and its liner are there.
- Flat land in the bay: top z 0.5205, from x 0.346 out to the inner wing. Air box, canister, tanks and brackets stand on it.
- Front tower: plate x 0.430 to 0.552, y -0.045 to 0.099, top z 0.644; box below it to x 0.40 at the land; two gusset ears at y -0.061 and 0.115 reach in to x 0.352, their upper edge falls from the tower's top to z 0.545.
- Water box under the windscreen: floor z 0.744 to 0.752, from the firewall to y 0.46 in the middle (rear wall up to y 0.485), 0.62 at x 0.60; heater unit and evaporator in the cabin stay below z 0.740 in front of that wall; opening for the blower's intake x -0.624 to -0.468, y 0.480 to 0.584. Wiper links stay above z 0.756.
- Tunnel roof z 0.507 at y 0.43, 0.495 at 0.58, 0.491 at 0.82, 0.482 at 1.12, 0.478 at 1.5; its flat top is 0.035 narrower on each side than the walls (half width 0.188 at y 0.58, 0.142 at 1.12). Things lying on it need z + 0.002.
- Shelf cover behind the seats: top z 0.584 to 0.606, y 1.82 to 1.92; under it a free gap z 0.553 to 0.578. Side floor under the battery: z 0.541 for |x| 0.485 to 0.63, but 0.551 inside |x| 0.47.
- Sill tread z 0.40, its upright flange x 0.6945, up to z 0.416 (welt and door seal grip it). Rear wheel arch: radius 0.385 round the wheel centre, for |x| from 0.54 outwards.
- Washer filler pipe: opening of radius 0.026 along the line (0.640, -0.260, 0.546) to (0.609, -0.185, 0.662), left side only. Right rear wheel housing: hollow for the aerial drive round (-0.590, 2.418), 0.042 deep. Rear lamps: window in the tail panel |x| 0.348 to 0.576, z 0.588 to 0.712.
- Openings for the brakes (rubber edge where round): wheel housings (+-0.490, 2.083, 0.489) r 0.017, parking cables (+-0.525, 1.983, 0.243) r 0.013, cross pipe on the right; tunnel (0.116, 1.352, 0.353) r 0.011; cross member (-0.240, 1.60 to 1.67, 0.192) r 0.009; front towers (+-0.563, 0.090) r 0.013; right inner wing (-0.545, 0.108, 0.663) r 0.021; left inner wing hollowed at y 0.25 to 0.39, z 0.61 to 0.68.
- Battery cable through the boot floor: (-0.300, 2.350) r 0.015; not at y 2.316, where the wall of the hump over the tank stands (its foot ends at y 2.325). Pocket for the main fuse block in the right inner wing: y 0.136 to 0.324, z about 0.65 to 0.73, 3.6 cm deep; hole for its wires below it at (-0.56, 0.238, 0.634) r 0.027. The two harness holes in the firewall are open: `electric` draws their rings.
- Rear side member: dented to |x| 0.424 round the rear damper (y 2.258 to 2.364).
- Boot partition: from the hump at y 2.13 up to z 0.70 at y 2.18, nearly level at z 0.70 to 0.735 to y 2.45, then upright to z 0.80.

## Tunnel, parking brake, console (side elevation; bulge seen on a stripped 1996 car, cabin/bat96_91_087)
- Parking brake on the driver's side (left) of the tunnel: body x 0.115 to 0.141, outline y 1.170 to 1.318, z 0.340 to 0.537, round lower end (1.270, 0.385) r 0.045; grip tip (0.090, 1.055, 0.556). The tunnel's left side has the pocket for it, the carpet is cut open there.
- Console top about z 0.50 beside the lever, 0.535 on the arm rest.

## Clashes to clear (the owner fixes it and deletes the line)
- Against `shell` (its last build; the full list with boxes is clash.txt in the scratch folder w_shell):
- From `suspension` (finished; its parts stay where they are):
- From `exhaust` (finished; its parts stay where they are):
- From `block` (finished; its parts stay where they are):

## Known simplifications
- The sill's top at z 0.416 is probably 6 to 8 cm too high (in photos the door card ends near z 0.36), so the door cards are lower than the real ones.
- The spare wheel's centre is at x -0.165; photos suggest about -0.26, where the battery's bracket stands in the model. The seats stand 33 mm forward to clear the brace bar behind them.
- The tunnel's top is at z 0.480; photos of the console suggest 0.44 to 0.445 there. The console's trays are therefore too shallow (the real one is about 45 mm deep).
- The fuel tank holds 43.7 litres in the model, 48 in the car (published): its outline beside the shaft is not known exactly.
- The spare wheel sits 15 cm further back than in Mazda's side elevation, so that it clears the hump over the tank; the photos of the boot show it on the right with its front edge under the ledge.
- Engine and gearbox are modelled level. In Mazda's side elevation they lean down to the rear by about 3 degrees (gearbox tail near z 0.32, front propeller shaft joint near 0.306, against 0.345 here), and the engine as a whole may sit about 15 mm lower.
- Front end of the power plant frame: two nuts on top of the gearbox at y 0.772 and 0.827, frame top there about z 0.405 on the drawing; `driveline` and `gearbox` place it on the modelled tail housing.
- Gearbox: the sources disagree. Across the shafts, bearing sizes give the section drawing a scale of about 0.71 mm per px (shaft distance 68.5 mm, second-hand); along them, Mazda's side elevation gives 0.65. The model keeps radii, gears and shaft distance at bearing size and shortens lengths by 9 % to fit 0.783 m from bell face to lever. The bell face itself may lie 10 to 30 mm further forward (y 0.275 to 0.295).

## Intake, final places (`intake`); from Mazda's bay photo, fitted to tower, side member and brake cylinder
- Air box: x 0.222 to 0.426, y -0.165 to 0.10, z 0.533 (bottom) to 0.737; ahead of y -0.085 and for x below 0.33 its floor is at z 0.6135, so the water inlet and its hose pass below.
- Crossover tube in front of the engine: centre (y -0.305, z 0.692), 62 mm high (56 mm at its right end), 90 mm deep, x -0.27 to 0.15; top z 0.723, underside 0.661 to 0.667. The neck to the throttle body, x -0.273 to -0.199 from y -0.29 to -0.19, has its underside at z 0.649: the upper radiator hose stays under z 0.645 there (its middle, near (-0.21, -0.285), at z 0.625 or lower).
- Manifold support: two bolts into the block at (-0.062, CYL_Y[0] + 0.164 and + 0.187, 0.533).
- Charcoal canister: centre (-0.388, -0.124), radius 49 mm, z 0.536 to 0.728. Solenoids and boost sensor on a plate at x -0.556 to -0.479, y -0.033 to 0.087, z 0.688, standing on the right spring tower.
- Mouths of the sockets for `electric` (point, direction the plug comes from): injectors (-0.129, CYL_Y[i], 0.653), (-0.96, 0, -0.28); airflow meter (0.261, -0.098, 0.731), -x; idle valve (-0.282, -0.173, 0.580), (0, -0.45, -0.89); coils (-0.081 for 1/4 and -0.023 for 2/3, 0.362, 0.714), up; fuel pressure solenoid (-0.186, -0.034, 0.739), (-0.87, 0, 0.50); EGR solenoids (-0.511, 0.005 vacuum and -0.027 vent, 0.708), +x; purge valve (-0.466, -0.047, 0.708), (0.92, -0.40, 0); boost sensor (-0.538, 0.073, 0.705), from below; EGR position sensor (-0.239, 0.244, 0.733), (0.05, 0.99, -0.11); throttle sensor (-0.178, -0.167, 0.640), (0, -0.24, -0.97).
- Small water nipple for the throttle body's coolant hose: rear face of the head at (-0.066, 0.306, 0.590), pointing +y (made by `intake` as part of the hose, 9 mm; place estimated). The other end sits on the oil cooler's upper pipe.
