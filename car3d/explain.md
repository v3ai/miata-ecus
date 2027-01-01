# "See how it works": the moving explanations of car.html

Files: `viewer/car_explain.js` (the list: key, title, which pieces lead to it, file, group; loaded with the page), `car_explain_run.js` (the player), `car_explain_fx.js` (drawing blocks), `car_explain_<area>.js` (what each one shows), `viewer/car/explain.json` (middle lines of pipes and leads). Everything but the list loads with the first click. Direct link: `car.html?explain=brake`.

After every `pack.py` run `CAR_OUT=... python3 car3d/explain.py`: it bakes the middle lines of the pieces in `explain_paths.json` again. If one is missing, the explanation still runs, without the flow in that pipe.
Test: `python3 scripts/test_explain.py [key ...] [--width 1100,390]`; calls with different keys can run side by side.

What turns or slides in an explanation follows the real thing: the crankshaft and camshafts clockwise seen from the front, wheels rolling forward, arrows and beads the way the real thing moves. The page's own movements are held by `node scripts/test_motion.mjs` (no browser). `K.hold({wiper: x})` and `lids` go from 0 to 2: from 1 to 2 the motor turns on in the same direction and the piece comes back.

## One explanation

```js
{ glass: [ids], solid: [ids],            // see-through housings, working pieces; `*` stands for any letters, `?` for one digit
  plain: [ids],                          // glass without the black outline
  tints: {name: ['#colour', [ids]]},     // coloured pieces; make() sets the strength with K.tint(name, 0..1)
  cut: [nx, ny, nz, d],                  // cut open: all with n.p > d goes
  view: {dir: [x, y, z], fit: [ids or points], side: .25},   // from where; what must be in the picture; room for labels left and right
  ctl: {kind: 'slider' | 'free' | 'pick' | 'hold', label, ...},   // what the user moves; one or a list
  make(K) { ...build shapes...; return S => { ...draw the state S... } },
  steps: [{n: 'Name', k: 'key for make', dur: seconds, x: [from, to] or u => x, over: [a, b], still: .7,
           say: 'One or two sentences' or S => text, labels: [[text or S => text, id or [id, point] or S => point]],
           view, cut (`false`: whole again), solid, glass, hide, plain, plot, values, note, wait}],
  values: [[name, S => text]], plot: {unit, x, y, ticks, lines: [{f, color}], at: S => x}, note: 'What is drawn larger, slower or is an aid' }
```

All is drawn from the state `S`: step `i`, share of the step `u`, running time `t`, control `x`, further controls `o`. So steps can be played, paused, taken one by one and moved by hand. With reduced motion the step stands at `still`.
`K` has the drawing blocks (`K.fx`), `K.box(id)`, `K.c(id)` (middle at rest), `K.now(id, point)` (where it is now), `K.path(id)` (middle line), `K.move(id, {by, axis, at, deg})`, `K.hold({control: value})`, `K.tint`. Coordinates are the car's: x left, y back, z up, metres.

Drawing blocks in `car_explain_fx.js`: `run` (beads or arrow heads along a line: current, air), `field` (field lines), `fill` and `chain` (fluid with a pressure front), `dots`, `spray`, `spark`, `arrow`, `gas` (a coloured cylinder of gas or fluid), `lathe`, `tube`, `box`, `ball`, `cylinder` (gas in an engine cylinder with its stroke), `helix`, `loop`.

## Other model years
- The list in `car_explain.js` can name the years a component is about: `[1994, 2005]`. Some years need another explanation for the same job (`coils` and `coils16`, `maf` and `flap`, `tps` and `tswitch`, `crank`, `cas` and `crank99`, `coils16`, `coils` and `onplug`, `fuelpump` and `fuel99`, `abs3`, `abs` and `abs99`, `idle16`, `idle` and `idle99`, `egr` and `egr99`, `lids` and `lamp`, `aircon` and `scroll`). `vvt` is only about 2001-05, `turbo` only about the turbo car of 2004-05. `gearbox6` and the two kinds of limited slip (`torsen` 1999-2002 and turbo, `cone` 2003-05) show extras. `off: true` in an explanation withdraws it, for what the year alone cannot decide.
- For a year other than 1996-97 every explanation is checked first: it is offered only if all its pieces exist and are where they were (3 mm), or have all been moved by the same way. In that case it moves along by itself. `window.car.explains` lists what is offered.
- `knows: [first, last]`: the explanation was looked at for these years and may show changed pieces. `maybe: [ids]`: pieces it can do without.
- `frame`, for the whole explanation or for one step: `{piece, at}` (the explanation was written with the middle of this piece at `at`; it stays right when the piece is moved later, in any year), or `{at: point of 1996-97, to: where it is now, turn: [axis, degrees]}` when it also lies differently. With `piece` and `was` added, `to` holds for the piece's middle at `was` and moves on with it. The name of a piece alone compares with 1996-97 and is wrong as soon as the piece is moved in 1996-97 too: use `{piece, at}`. `frame: null` in a step: true places of this year. Everything written in the places of 1996-97 is carried along: drawn shapes, labels, movements, cuts, the frame of the picture. `K.at(point)` turns a true place of this year's car into such a place; anything drawn in the cylinders takes its place from the piston (`K.c('bk_piston_1')`), not from `CYL_Y`, when the explanation has a frame.
- `K.ratio(id)` reads from the movement of a piece how often it turns for one turn of its driver, so pulley sizes are written down once only.
- `K.path(id)` gives nothing when the shown year has no such piece: that is how the brake explanation finds the way of the pipes without the anti-lock unit (1990-93). An anim point that did not move with its piece shows at once as a part flying off its axis: give the piece a record of its own in the file of that year.
- `K.year` and `window.carYear` say which year is shown; sentences that hold only for some years ask for it.
- Look at every step of a year before adding `knows`: `scripts/test_explain.py --year 1990`.

## What is a drawing aid

Every explanation says it in its own note. In general: movements are slow; dots, arrows, field lines and colours are aids; pad gaps, valve gaps and the clutch gap are drawn larger; numbers come from the texts in `info/` and from `viewer/electrical.js`.
