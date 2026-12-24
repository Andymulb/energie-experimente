# Tesla valve: storyboard

**The one idea:** Fast water wants to keep going straight. In the easy direction, straight on leads past the loops. In the hard direction, straight on leads into a loop, and the loop throws this water in the way of the rest.

Length 90.0 s, 2700 frames, 1920x1080, 30 fps, silent. The render holds no added text. All words are in `strings.json`. The words LEICHT and SCHWER are engraved in the real part and stay visible. English viewers get the labels "easy way" and "hard way".

Every number about the kit is calculated.

## Traps this film must avoid

1. **"The loop blocks the water."** It does not. The valve leaks all the time, it is only slower. Tesla himself wrote that it "acts as a slightly leaking valve" (US patent 1,329,559, granted 1920). His "200 or more" was a theoretical value. Measured on his shape: "for Re = 300-1500 we find Di = 2" (approximately; Nguyen, Abouezzi, Ristroph, Nature Communications 12, 2884, 2021, https://www.nature.com/articles/s41467-021-23009-y). Do not mention the 200.
2. **"Two equal halves of the stream hit each other head-on."** Not in this part. In the test simulation three quarters of the water take the loop and one quarter the short cut. The loop water meets the short-cut stream crosswise, at about 75 degrees (simulation: directions 191 and 116 degrees). It has even turned a little against the direction of travel, 120 degrees away from the next leg. So the caption says "in the way of", not "against". It also says "the rest", not "the main stream": most of the water is in the loop, so the main stream IS the loop water.
3. **"The way is longer, therefore slower."** The creeping case has the same two ways and shows no difference at all. The speed matters.
4. **"The water takes the easiest way."** Water has no plan. It has inertia.
5. **"It is a one-way valve."** Never say so.
6. No heat colour. The lost energy does become heat, but the water warms by less than 0.001 degrees (g x 0.185 m / 4186 J/(kg K) = 0.0004 K).

## Numbers used

Paths are relative to the project folder.

| Quantity | Value | Source |
|---|---|---|
| Water from the line to the empty cup | 20 ml (19.8 and 20.0) | `teslaventil/checks/results.txt` |
| Time with LEICHT on top | 4.0 to 4.5 s, calculated | same |
| Time with SCHWER on top | 7.5 to 7.9 s, calculated | same |
| Ratio of the times | 1.74 to 1.88, shown as "1.7 to 1.9" | same |
| Flow at the line | easy 4.5 to 5.1 ml/s, hard 2.6 to 2.8 ml/s | same |
| Mean speed in the channel (section 9.2 mm2) at the line | easy 0.49 to 0.56 m/s, hard 0.29 to 0.30 m/s | `teslaventil/checks/valve.py`, printed by its `flow()` |
| Reynolds number (hydraulic diameter 3.16 mm) | easy 1562 to 1771, hard 906 to 954 | `results.txt` |
| Loss per loop K | easy 0.9 to 1.3, hard 3.7 to 4.1 at these speeds | `valve.py`, sets A and B. Set B from `docs/research/physics-dampfboot.md` |
| Effect needs speed | begins at Re 100 to 300 in Tesla's shape, about 100 in this shape | Nature paper above, `physics-dampfboot.md` |
| Share of the water that takes the loop | hard 76 %, easy 3 to 4 %, creeping 33 % both ways | test runs for this storyboard, table below |

The times of the film are the middle of both loss sets: 4.24 s and 7.67 s. The labels say "about 4.2 s" and "about 7.7 s". Do not round them to 4 and 8: that would look like a ratio of 2 right beside the caption with 1.7 to 1.9.

## Test runs behind this plan

A 3D lattice Boltzmann test was run on the real channel (two loops, endless chain), with the section cut from the STL layer by layer.

| Case | Cells per 3 mm | Re | K per loop | Share in the loop |
|---|---|---|---|---|
| hard, fast | 18 | 915 | 4.14 | 76 % |
| easy, fast, same drive and same water | 18 | 1521 | 1.50 | 3 to 4 % |
| hard, medium | 14 | 172 | 4.23 | 63 % |
| easy, medium | 14 | 266 | 1.78 | 8 % |
| hard, creeping | 12 | below 1 | - | 33 % |
| easy, creeping | 12 | below 1 | - | 33 %, same flow as hard within 0.01 % |

- The two fast runs hit the Reynolds numbers of the kit without tuning them one by one. Their flow ratio is 1.66. The kit calculation says 1.74 to 1.88.
- K agrees with the earlier project simulation (hard 4.13 at Re 188, easy 1.85 at Re 235). At Re 1521 the easy K is higher than sets A and B (0.9 to 1.3). A coarse grid makes the easy way look a bit worse than it is.
- **Where the energy goes** (second run with the loss per cell added up, the sum agrees with the work of the drive within 1 %): hard way, about 65 % in the area around the mouth of the loop (STL x -4.6 to 1.2, y -2.5 to 4.5, about a third of the channel area), about 15 % just before the fork, 20 to 25 % in the loop, 2 % in the short cut (the areas overlap a little). The easy way loses about half of its much smaller K in the same area. In numbers: 0.65 x 4.14 = 2.7 against 0.49 x 1.50 = 0.7, so about three quarters of the extra loss of the hard way arises there and c07 points at the right place. For the easy run the sum of the losses is 16 % above the work of the drive, so its share is rough. The loss is strongest where the loop stream squeezes round the sharp corner into the next leg. The slow eddy sits just behind it, centre at STL (-1.1, 3.1).
- Reynolds numbers in this table use a hydraulic diameter of 3.22 mm. With the 3.16 mm of the kit they are 2 % lower.
- **A flat 2D simulation is not good enough here.** It was tried first. It sent all water into the loop (100 to 120 %, the short cut even ran backwards) and made the easy way 2.8 times faster. The real channel is about as deep as wide, so floor and roof matter. Use 3D. One run took under 3 minutes on this Mac.

## Look

Use `../lib/blender_common.py`: `studio`, `petg`, `cut_face("white")`, `water`, `animated_points`.

| Thing | Colour |
|---|---|
| Valve | `petg()`, clear |
| Paper strip behind the channel | white, 21 x 120 mm. The kit uses one too. It makes the water easy to see |
| Water | the library colour `WATER` |
| Tracers | default colours of `animated_points`. `value` = speed / 0.9 m/s, the same scale for both directions. Slow is pale, fast is dark blue |
| Cut face | white with a glow of its own: `plastic("#F7F9FA", rough=.9)` with emission white, strength 0.35 (tested, looks clean white). Not `cut_face("white")`: that is a mid grey. Plain `plastic("white")` also turns out grey from the front |
| Stopwatches | graphite case, white dial, teal hand and teal sector |

**No arrows.** In all four films an arrow means a force. This film shows only movement, so moving tracers do the work. No orange, no crimson anywhere.

Keep the lowest 200 px calm for captions and the corner at the top right free for the slow motion label. The title stands at the top left over the clear picture, as in the other films: x 120 to 1060, y 100 to 360 px stay empty until 4.2 s.

## Geometry

Load only `teslaventil/stl/Teslaventil.stl`: mm, watertight, one body, 54116 triangles. Checked bounds: x -22.78 to 22.82, y -119.94 to 120.06, z 0 to 30.6. The STL lies 0.02 mm (x) and 0.06 mm (y) beside the design origin. All values below are STL values.

- **z = 0 is the window.** The viewer looks along +z. With LEICHT on top x is mirrored on the screen, with SCHWER on top it is not. The roofs of the cups point away from the viewer.
- **+y is the end LEICHT, -y the end SCHWER.** Water poured into LEICHT runs to -y: the easy direction.
- Channel: floor z 1.0, upright sides to z 3.4, roof at 45 degrees to z 4.4, ridge 1 mm, width 3 mm. Back of the waist z 5.6, rails to z 10.
- Ten loops. Bends of the zigzag at y = -70.24 + 14.23 k for k = 0 to 9, x = +2.4 and -2.4 in turn. Two loops repeat every 28.46 mm. Five islands lie at x 0.81 to 4.37, five at x -4.32 to -0.77.
- **The round end of every loop points to LEICHT, the tip of every island to SCHWER.** With LEICHT on top the round ends are up. With SCHWER on top they are down.
- Channel mouths: LEICHT (3.7, 76.0), SCHWER (0.5, -76.0). Fill lines at y = 109.06 and -108.94.

**Upright pose** for `place()` (rotation x, then y, then z): `rot=(90, a, 180)` with a = 0 for LEICHT on top and a = 180 for SCHWER on top. Turning a from 0 to 180 is the flip that children do with their hands. Camera from az -90. Check: the word at the top reads correctly from left to right.

**Water in a cup** (no STL, make it by formula). Hollow of the upper cup, with s = y for LEICHT and s = -y for SCHWER:
`|x| < 21` for z 1.4 to 9.4, above that `|x| < 30.4 - z`, z at most 29.0, and
`s > 76.0 + max(0, |x - x0| - 1.5) tan 20 + (z - 1.4) tan 25`, x0 = 3.7 (LEICHT) or 0.5 (SCHWER).
This gives 19.9 and 20.0 ml up to the line. Build it as `animated_mesh`: a column grid over (x, z), bottom from the formula, top at the level, columns below the bottom collapse. Keep 0.1 mm distance from the walls.

**Water in the channel:** outline of the hollow from the section at z = 2.2 (two outer outlines and ten islands), as a slab, `water(inner=.15)`. In the cut shots a plain box behind the cut face is enough (x -7.6 to 7.6, z 2.05 to 4.3), because the opaque cut face hides the rest (tested). If fast and slow tracers look too alike in the water, lower `inner`.

**Cutaway** for the close shots: `cut(valve, (0, 0, -1), Track(...), cut_face("white"))`, from 0 to -1.9, so that the window and the first 0.9 mm of the channel disappear. Draw the tracers flat, between z 2.1 and 2.7, and let the radius fade from full to 0 between a true z of 3.2 and 3.6. A hard limit would make tracers pop in and out.

**Simple shapes made in Blender:** two plain stands that grip the rails, two glass bowls, two stopwatches.

**Stopwatch:** dial 60 mm across, one turn = 10 s, ten long marks, no digits. Hand and a teal sector that grows. Easy stops at 4.24 s = 153 degrees, hard at 7.67 s = 276 degrees.

## As built

Changes against the plan below, made while building and reviewing. Where the two differ, this list is right.

- **S1, S8:** 700 mm wide instead of 640, so that two-line captions stay clear of the bowls.
- **S2:** the camera starts at 14.2 and arrives at 16.8. The window opens as a cut from top to bottom (16.3 to 18.1), then the empty channel fills (17.5 to 18.5).
- **Long zooms** (S1 to S2, S5, S7 to S8): the width changes by the same factor in the same time. The pull back in S5 runs from 51.0 to 53.7, the one after S7 from 72.4 to 74.1.
- **S6:** 130 mm wide. The right piece steps back while it turns, so that its corners stay clear of the caption. Its label is gone during the turn. Part a changes into part b with a short fade (62.8 to 63.2) because the camera stands still.
- **S7:** 180 mm wide.
- **S8:** the jugs pour above the line while water already runs out below, the watches start when the level passes the line. Both bowls hold the same amount at that moment, so they are equally full at the end.
- **Labels:** all have a fixed place in `strings.json`, none lies on the channel.

## Shots

Camera values are widths of the picture in mm. Lens 55 unless noted. Hard cuts only where noted, otherwise the camera glides.

### S1, 0.0 to 14.9: the race
- **Idea:** same part, same water, very different speed.
- **Picture:** two valves upright in stands, side by side, 110 mm apart, each over a bowl. Left LEICHT on top, right SCHWER on top. Both cups are blue up to the dashed line, both channels are full. Nothing moves until 5.2 (soft turntable of 4 degrees only). At 5.2 both start in real time. The left cup is empty at 9.44, the right one at 12.87. A thin stream falls into each bowl. When a cup is empty, its channel drains within 0.6 s.
- **Camera:** front, el 5, 640 mm wide (3 px per mm). The valves are then 720 px high and there is room for bowls and caption. At 480 mm valve and bowl do not fit. Until 4.0 the target is 147 mm to the left, so both valves stand right of the title. From 4.0 to 5.2 it glides to the middle.
- **Text:** title 0.0 to 4.2 at the top left. c01, c02 ("Why?" comes while the right one still runs).
- **Physics:** level over time from simulation B. Stream below the channel: speed v = sqrt(u^2 + 2 g d) after a fall d, section = flow / v, so it gets thinner on its way down.

### S2, 14.9 to 21.6: nothing moves
- **Idea:** no flap, no ball, only a channel.
- **Picture:** the right valve fades by moving out to the right. The camera goes to the left one. From 16.0 to 18.0 the window opens (cutaway). The channel with its ten loops lies open, filled with clear blue water. From 18.2 the first tracers run down, the same slow motion as in S3. The plastic stands still, so the picture shows what c03 says.
- **Camera:** from 640 to 95 mm wide (three to four loops in view), centre (0, y 0), slight orbit from az -75 to -90, so that the depth of the channel shows.
- **Text:** c03, l01 at the third loop from the top, l02 (stays until 28.6).

### S3, 21.7 to 28.9: the easy way
- **Idea:** straight on leads past the loops.
- **Picture:** three loops in view, water runs down. The dark blue stream swings gently from side to side and passes every loop. In the loops pale tracers creep in small eddies. Let the picture run for 0.2 s before the caption.
- **Camera:** 74 mm wide and 42 mm high, centre y = 7, straight from the front, still. Tracers move about 13 mm/s on this scale, 340 px per second.
- **Text:** c04.
- **Physics:** simulation A easy. Mean speed 0.53 m/s, shown 40 times slower. The next leg turns by only 37 degrees. The fast core is up to 1.7 times the mean.

### S4, 28.9 to 44.8: the hard way
- **Idea:** straight on leads into the loop.
- **Picture:** 28.9 to 30.6: the tracers fade (radius to 0), the open valve turns round by 180 degrees in front of the standing camera. SCHWER is now on top, the round ends are down. 30.6: tracers start, again downwards. At the tip of each island the stream splits. Three of four tracers go straight on into the loop, one takes the short cut. From 37.9 the camera moves closer to one loop: water comes round the bend and shoots crosswise into the leg.
- **Camera:** first the frame of S3. From 37.6 to 39.0 in to 48 mm wide around the loop at y = -5 (STL).
- **Text:** c05, l04, c06, l05, l03 stays until 55.2.
- **Physics:** simulation A hard. Mean speed 0.29 m/s, the same 40 times slower, so the viewer sees that it is really slower. Reason: turning a stream needs a sideways force of the size rho u^2. At speed the pressure at the fork cannot turn all the water by 37 degrees, so most of it goes straight on. In the loop the wall turns it by about 120 degrees (from 72 to 191). At the mouth it has to turn by the same amount back again, round a sharp corner. The easy stream only ever turns by 37 degrees.

### S5, 44.8 to 55.5: swirls cost energy
- **Idea:** order becomes disorder, and that at every loop.
- **Picture:** to 51.2: the meeting place, 36 mm wide, centre STL (-1, 2) (tested, one mouth and both legs in view. At 26 mm the fast core would cross the picture in about one second). The two streams meet, tracers whirl and change from dark to pale. The tracer tails show the direction. The dark stream squeezes round the corner, the restless pale spot lies just behind it. From 51.2 to 53.2 pull back to all ten loops, 345 mm wide with the target at height z = -15, so that the last loop stays above the caption. Use a larger tracer radius there (about 0.25 mm). Hold.
- **Text:** c07, l06, c08.
- **Physics:** pressure loss per loop dp = K rho u^2 / 2. With 4.14 against 1.50 in the same simulation the same push gives 1.66 times less speed. About 65 % of the loss happens at the place shown here. The energy of the ordered flow goes into eddies and in the end into a tiny bit of heat.

### S6, 55.5 to 68.4: it needs speed
- **Idea:** without speed there is no difference.
- **Picture, part a (to 62.8):** two open **pieces** of the valve side by side, 44 mm long with three loops each (`clip` at y = 22 and -22, centres 58 mm apart), left LEICHT on top, right SCHWER on top. Creeping water, smooth calm threads with long tails, equally fast on both sides. Only pieces have room to turn: a whole valve of 240 mm would sweep through its neighbour. From 59.3 to 61.0 the right piece turns by 180 degrees and stops beside the left one in the same pose. It is still the hard way: the water still enters at the end SCHWER. Its threads now run upwards, but they lie on exactly the same lines. From 61.0 on the tracers stand still for this comparison and the lines glow up softly once.
- **Picture, part b (from 63.0, hard cut):** both valves SCHWER on top. Left fast water, right creeping water. Left most of it shoots past the turn into the loop, right most of it takes the turn. No eddies on the right.
- **Camera:** 115 mm wide, target 6 mm below the middle, still (tested: both pieces stay in the picture while one turns). Hide tracers in the last 1.5 mm at the cut ends, or their tails stick out.
- **Text:** c09, l07, l08, l09. Then c10, l10, l11.
- **Physics:** Re = u d / nu compares inertia with stickiness. Far below 1 the flow is reversible: turn the push round and every drop goes back on its own path. At speed 76 % take the loop, creeping 33 %.
- **Scale:** creeping water at Re 0.1 moves 0.03 mm/s. Shown at 5 mm/s it is a time lapse of about 160. In part b left is slow motion and right is time lapse, about 6000 times apart. On the screen both seem similarly fast, so l10 and l11 must say it.

### S7, 68.4 to 73.5: honest
- **Idea:** it only slows.
- **Picture:** the whole valve with SCHWER on top, window closed again, in the stand over the bowl. Water runs through all the time and falls into the bowl. The level in the cup sinks. Real time.
- **Camera:** 220 mm wide, slow move down along the channel to the falling stream.
- **Text:** c11.

### S8, 73.5 to 90.0: try it
- **Idea:** measure it yourself.
- **Picture:** the set of S1, now with a stopwatch beside each valve. 73.5 to 75.4: both cups fill up to the line from two small jugs that move in from above and leave. 75.5: both watches and both valves start. The easy watch stops at 79.74, the hard one at 83.17. Both sectors stay, so the difference can be seen without reading. From 86.7 slow pull back, last 0.5 s fade to the background.
- **Camera:** as S1 after 5.2, 640 mm wide. The watches stand on the outer sides, so everything is about 330 mm wide.
- **Text:** c12, c13, l12, l13, credits 86.9 to 90.0. The question stays open: children's own times decide.

## Anchors for the labels

| Anchor | Position |
|---|---|
| `hud_top_right` | fixed to the camera, pixel (1640, 90), no line |
| `loop_first` | middle of the bend of a loop at the upper third of the picture |
| `fork_mid` | just before the tip of an island, where the water splits, STL (2.6, -10). The tip itself is at (2.39, -8.57) |
| `loop_mid` | outer bend of the same loop, STL (5.8, -1) |
| `meet_mid` | the slow eddy just behind the mouth of the loop, STL (-1.1, 3.1). Not (-1, 0): there runs the fastest and smoothest part of the stream |
| `pair_left_top`, `pair_right_top` | above the two valves in S6. They do not turn with the valve |
| `watch_easy`, `watch_hard` | lower rim of each stopwatch |

Labels never cover the fork, the mouth of the loop or a hand.

## Simulations

### A. Flow in the channel (3D, needed)
- **Shape:** tile of two loops, y -14.00 to 14.46, x -7.8 to 7.8, z 1.0 to 4.4. Cells are solid if their centre lies in the solid section of the STL at that height. Periodic in y.
- **Method:** lattice Boltzmann D3Q19, regularised collision, Smagorinsky term with Cs 0.1, bounce-back at the walls, constant drive along y (Guo force). Only fluid cells with a neighbour table. NumPy and Numba, one core, run with uv and pinned versions.
- **Values that ran stable:** 18 cells per 3 mm (cell 0.1664 mm, 129803 fluid cells), drive +1e-5 (hard) and -1e-5 (easy), viscosity 4.3e-4, all in lattice units. Mean speeds 0.0203 and 0.0338. Mach number stays below 0.15. Creeping: 12 cells, drive 1e-6, viscosity 0.15, 8000 steps. A larger drive of 3e-3 blew up.
- **Same drive and same water both ways.** That is the experiment: same height of water. Do not tune the two directions to equal speed.
- **Start-up:** throw away the first 12000 steps.
- **Tracers move inside the solver**, trilinear interpolation, midpoint rule, every step. About 1200 per tile, spread evenly over the volume, unwrapped y. No random refilling needed, the water is periodic.
- **Time scale:** the speeds are scaled so that the mean equals the calculated kit speeds (0.527 and 0.294 m/s). One step is 1.07e-5 s (easy) and 1.15e-5 s (hard). At 40 times slow motion one video frame is 8.33e-4 s, so 78 steps (easy) and 73 steps (hard).
- **Length:** easy 330 frames = 25800 steps (S2 and S3 in one take). Hard 760 frames = 55500 steps (S4 and S5 in one take). About 24000 steps took 165 s, so about 8 minutes for the long one. Run it in the background with `nice`.
- **Output:** `.npy` (frames, n, 3) in STL mm for `animated_points`, plus speed (frames, n) divided by 0.9 m/s. Fold into the tiles m = -2 to 2 (y + 28.46 m). For the two end pieces beyond y -70.9 and 71.4 use `flow_points` along the centre line with the mean speed.
- **Creeping:** steady field, tracers afterwards. The easy field is the hard field with the opposite sign. Do not use one for the other silently: run both and check that they agree.
- **Acceptance:** share in the loop at mid height of the islands hard 70 to 80 %, easy below 8 %, creeping 33 % +/- 2. Flow ratio easy/hard 1.5 to 2.0. Creeping flow equal within 1 %. No tracer more than half a cell inside the plastic. Checked with tracers in the solver: 76 % of them take the loop.
- **Fallback:** if memory is short, 14 cells per 3 mm. The picture stays right, the eddies get softer.

### B. Level in the cups (formula)
`Q = A sqrt(2 g H / (10 K(Re) + 1.5 + f L / d))`, H = level above the lower mouth, dy/dt = -Q / (open section of the cup). Exactly as in `teslaventil/checks/valve.py` (functions `flow` and `times`), mean of loss sets A and B. Level in mm of STL y (without sign):

| t in s | 0 | 0.5 | 1 | 1.5 | 2 | 2.5 | 3 | 3.5 | 4 | 4.24 |
|---|---|---|---|---|---|---|---|---|---|---|
| LEICHT | 109.1 | 105.9 | 102.8 | 99.8 | 96.8 | 93.8 | 90.8 | 87.8 | 83.8 | 76.9 |

| t in s | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 7.5 | 7.67 |
|---|---|---|---|---|---|---|---|---|---|---|
| SCHWER | 109.1 | 105.5 | 102.1 | 98.7 | 95.3 | 92.0 | 88.7 | 84.9 | 81.4 | 76.9 |

### C. Falling stream, stopwatches, jugs
Formulas above, no solver.

## What is simplified

- The flow is calculated for an endless chain of loops and repeated along the channel. In the real part the first loops see calmer water.
- The simulation is coarse. Small eddies are modelled, not resolved.
- Tracers are drawn in one flat layer, though their paths come from the 3D flow. Real water shows no such dots.
- In the close shots the front of the channel is cut away. The flow is calculated with the window closed.
- S1 and S8 start with both cups exactly at the line and full channels. In the real experiment water already runs out while you pour, so you fill above the line and start the watch when the level passes it.
- S1, S7 and S8 show a free stream in the lower cup. The mouth of the channel lies close to the window, so real water will partly run down along the inside of the window.
- S1 and S8 show two valves. One valve is enough: measure, turn it round, measure again.
- The film leaves out bubbles, hairs in the channel and the drops that stay in the loops.
- The word "calculated" stands in the slow motion label, at both times and in c13.

## Texts and overlay tool

`lib/overlay.py` and `lib/check_strings.py` read `strings.json` as it is. `title_time`, `credits_time`, `poster`, `chip` and `source` stand in the file. All texts pass the check without errors or warnings.

## Tested for this plan

Stills of S4, S5 and S6 with the real STL, the cutaway and 6000 tracers from the simulation rendered in 0.6 to 1.0 s per frame at full size with 32 samples. The pose, the cut from 0 to -1.9 and the direction of the loops are right. Not tested: cups with water, falling stream, stands, stopwatches and the closed window with `petg` (the library advises 48 samples for it).

## Check list for the finished video

1. 90.0 s, 2700 frames, 1920x1080, 30 fps, no sound track.
2. The only words in the bare render are the engraved ones. The word at the top of each valve reads correctly.
3. S1: left cup empty at 9.4 s, right at 12.9 s. S8: 79.7 and 83.2 s. Both cups start at the dashed line.
4. Water always runs down on the screen, except in the turned valve of S6a.
5. LEICHT on top: round ends of the loops up. SCHWER on top: round ends down.
6. S3: fewer than 1 of 10 tracers enters a loop. S4: about 3 of 4 do. Count 40 tracers.
7. S3 and S4 use the same slow motion. The hard stream is visibly slower, about 1.8 times.
8. No tracer crosses plastic, pops in or out or jumps at the seam of a tile. Look at the seams frame by frame.
9. S4: the water leaves the loop crosswise and pushes the short-cut stream aside. It never stops the flow completely.
10. S5: swirls can be recognised in a still picture. No heat glow.
11. S6a: after the turn the lines of both valves cover each other. S6b: right side without eddies, both labels say slow motion and time lapse.
12. S7: water runs through during the whole shot.
13. No arrows, no orange, no crimson.
14. Captions and labels in both languages: at most two lines, nothing covered, umlauts right, no comma before "und".
15. Every time and ratio is marked as calculated. The times of the labels fit the ratio in the caption (7.7 / 4.2 = 1.8). No "one-way valve", no "blocks", no factor 200.
16. One frame from the middle of each shot is understandable without the caption. Show it to someone who does not know the kit.
17. In greyscale fast and slow tracers still differ.
18. No name, mail address or private path in any file or in the video metadata.
