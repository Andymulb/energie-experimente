# Water wheel: storyboard

**The one idea:** Energy travels. It goes from the battery into raised water, into a fast jet, into a turning wheel and into electric voltage. It changes its form at every step, some of it ends up as heat every time and nothing is ever added. So the wheel cannot run its own pump.

**The question at the start:** Can a water wheel run its own pump? The picture invites a "yes": the water goes round in a circle, the wheel makes electricity and the pump needs electricity.

Length 90.0 s, 1920x1080, 30 fps, 2700 frames, silent. The render holds no text. All words are in `strings.json`. Every number about the bench is calculated.

## Traps this film must avoid

1. **"The weight of the water turns the wheel."** That is true for slow, large bucket wheels. Here the jet does it. The kit's wheel model (`wasserrad/checks/voltage.py`) gives at 240 rpm 1.51 mNm from the push and 0.00 from the weight, at standstill 3.92 and 0.97. The bead model of simulation A, run with and without weight on the blade, gives 1.15 and 0.99 mNm, so the weight adds about a seventh there. "Helps only a little" fits both, "does nothing" would be too strong. At 240 rpm the water is thrown outward with about 3 g, it does not rest in the blades. Gravity did most of its work earlier, during the fall.
2. **"The water shoots out of the tank fast."** It leaves the nozzle with only about 1 m/s. It doubles its speed in the free fall.
3. **"Magnets make electricity."** A magnet at rest next to a coil at rest does nothing. The field through the coil has to *change*.
4. **"Energy gets used up."** It ends up as heat. Say "turns into heat", never "disappears".
5. **"With better parts it would run by itself."** Even a perfect bench could only return what went in. Better parts bring the 2 closer to 1000, never above. So c09 speaks of the best wheel, not only of this one.
6. **"The gears make energy."** The small gear turns faster, but with less torque.
7. A voltmeter takes almost no current. So S6 and S7 say voltage. The "2 of 1000" in S8 is for the best electrical load, not for the multimeter.
8. **"Hydropower wastes almost everything."** The 2 of 1000 belong to a small pump and a small model wheel. Large hydropower plants turn about 90 % of the water's energy into electricity. Say this in the text that goes with the video, there is no room for it in the film.

## Numbers used

Paths are relative to `wasserkraftwerk/` unless noted.

| Quantity | Value | Source or derivation |
|---|---|---|
| Flow of the 8 mm nozzle | 3.0 l/min (2.86 to 3.19) | `pruefstand/checks/results.txt`, physics |
| Speed at the nozzle | 0.995 m/s, label "about 1 m/s" | flow / bore area, 5.0e-5 m3/s / 5.03e-5 m2 |
| Speed at the wheel (z 115) | 2.02 m/s, label "about 2 m/s" | v = sqrt(v0^2 + 2 g h), h = 0.157 m |
| Jet diameter there | 5.6 mm instead of 8 | same flow, d = 8 sqrt(v0 / v) |
| Fall time to the wheel | 0.104 s | (v - v0) / g |
| Speed in the hose | 1.16 m/s | 3.5 l/min through 8 mm |
| Wheel speed shown | 240 rpm, ratio to the jet 0.57 at the jet | inside 219 to 277 rpm for a good wheel with an RF-300, `wasserrad/checks/results-voltage.txt` |
| Gear pair | 50 and 12 teeth, ratio 4.17, axes 39.0 mm apart | `gesamt/checks/results.txt` |
| Motor speed | 1000 rpm | 240 x 50 / 12 |
| Voltage | 0.81 V, label "about 0.8 V" | 0.81 V per 1000 rpm, RF-300CA-11440, `docs/research/physics-wasserrad.md`. README range for a good wheel 0.7 to 1.2 V |
| Mean push of the jet | about 24 to 33 mN | 1.1 to 1.5 mNm / 46 mm |

**Energy budget in S8** (8 mm nozzle, good wheel, best electrical load, all calculated):

| Station | Power | Of 1000 |
|---|---|---|
| Battery to pump | 4200 mW, maker value of the example pump (12 V, 240 l/h, 3 m), `docs/research/physics-wasserrad.md` | 1000 |
| Raised water | 178 mW = 3.5 l/min x g x 0.312 m (basin level z 31 to tank level z 343) | 42 |
| Jet at the wheel | 102 mW = 0.05 kg/s x v^2 / 2. The rest: overflow, nozzle, and height below the wheel | 24 |
| Wheel shaft | 30 mW, "good wheel" = 75 % of the model | 7 |
| Electricity | 5.2 to 7.8 mW, so "at best about 2" (7.8 mW only with the better motor and little friction) | 1.2 to 1.9 |

The last two lines come from `curve()` and `solve()` in `wasserrad/checks/voltage.py` with a load of 23 to 42 ohm.

**Outside sources**
- Motor as generator, voltage proportional to speed: OpenStax College Physics 23.6, https://openstax.org/books/college-physics-ap-courses-2e/pages/23-6-back-emf ("The motor thus acts as a generator whenever its coil rotates").
- Changing flux makes the voltage, e = N B A w sin(w t): OpenStax University Physics 2, 13.6, https://openstax.org/books/university-physics-volume-2/pages/13-6-electric-generators-and-back-emf
- Three coils on the rotor, fixed magnets, brushes as the usual small motor: https://www.precisionmicrodrives.com/a-short-illustrated-primer-on-brushed-dc-motors
- The sun drives the water cycle: USGS, https://www.usgs.gov/water-science-school/science/sun-and-water-cycle
- Large hydropower plants turn about 90 % of the water's energy into electricity: chapter at IntechOpen, https://www.intechopen.com/online-first/1189098. Read only as a search summary, check it before you quote the number. Background for teachers.
- Pumping up always costs more than comes back, also in real power stations (USA 2011: 29 billion kWh in, 6 billion kWh of them lost): EIA, https://www.eia.gov/todayinenergy/detail.php?id=11991. Background for teachers, not in the film.

## Look

Use `animations/lib/blender_common.py`: `studio()`, `plastic()`, `water()`, `arrow()`, `animated_points()`. Its palette wins over the names here.

| Thing | Material |
|---|---|
| Basin, tank, hub | `plastic("white")`, cut faces `cut_face("white")` darker so that the walls read |
| Shaft with big gear, nut | `plastic("teal")` |
| Small gear, nozzle, cap | `plastic("violet")` |
| Pump, motor case, plug, multimeter, battery | `plastic("graphite")` |
| Motor mount | `petg()`, so that the motor shows |
| Posts, hose | `glass()` |
| CDs | Real CDs are not clear. The CD on the generator side (x 12.5..13.7) is always light, shiny silver. The other one is silver in S1 and S6 and `glass()` with a visible rim in S2 to S4, so that the blades show |
| Blades | opaque white, matt |
| Water | `water()`, `WATER` |
| **Energy** | small glowing beads `#FFD23F`, radius 2.2 mm, in S8 3 mm. `glow("#FFD23F")` keeps the yellow. The label "energy" in S2 says once what they are |
| **Heat** | the same beads turned `HEAT`. They also rise, shrink and vanish, so heat can be told apart without colour |
| **Force** | `FORCE`, only the one arrow in S4. Nothing else is crimson |

The kit pictures use blue for the bench and orange for small parts. Here blue means water and orange means heat, so do not copy those colours.

**The energy beads are the thread of the film.** A few of them ride along with the water in S2 and S3, with the wheel in S4, with the gears in S5 and through the wires in S6. In S8 the viewer already knows them and can count.

Lowest 200 px stay calm for captions, a caption of two lines begins at about y 866 px. The title area (x 120 to 1100, y 100 to 340 px) stays calm in S1. No flicker faster than 2 per second.

## Clock

| Shots | 1 s of film is | Wheel | Small gear and motor |
|---|---|---|---|
| S1 to S6 | 0.04 s real (25 times slower) | 57.6 deg/s, one turn in 6.25 s | 240 deg/s |
| S7 | 0.01 s real (100 times slower) | | 60 deg/s |
| S8, S9 | no scale, diagram | | |
| S10 | real time, slow hand movement | | |

Water, wheel and gears always share the same clock. At real speed the wheel would turn 48 degrees per frame and seem to run backwards. At 25 times slower the big gear moves 1.92 degrees per frame, about a quarter of a tooth (7.2 degrees), so it reads in the right direction. **Do not run it faster than 2.4 degrees per frame.** Motion blur is not needed.

**Directions** (kit frame: x to the generator, y from the tower to the wheel, z up): the wheel turns with a positive angle about +x. The jet side (y 38) goes down. The small gear turns with -50/12 times that angle.

## Shots

Cameras as in `bc.camera`: target in mm, az, el, dist, lens 55. The width of the picture at the target is 0.655 x dist, the height 0.368 x dist. Adjust until the framing described is reached. Cuts are hard. In S1 to S7 the camera moves slowly, never more than 12 degrees or 15 % of the distance per shot, except where noted.

### S1, 0.0 to 7.1: a circle of water
- **Idea:** the question.
- **Picture:** the whole bench runs. Water rises in the clear hose, the jet falls, the wheel turns, water collects below. The multimeter stands at the rear right. The pump cable leaves over the front edge and runs out of the picture. From 3.5 s a dashed yellow line grows from the generator to the pump, as if the bench could feed itself. It pulses twice, slowly.
- **Camera:** target (109, 190, 190), az 140, el 24, dist 1500, slow push in to 1420. The bench then stands right of the title (tank at x 1236 to 1534 px), the multimeter below it (tested).
- **Text:** title and subtitle 0.4 to 6.8 at the top left over the clear picture. l01.
- **Physics:** steady state. Pump 3.5 l/min, jet 3.0 l/min, the rest goes down the overflow. Levels stay constant: basin z 31, tank z 343.

### S2, 7.1 to 13.5: raised water stores energy
- **Idea:** lifting costs energy, the water keeps it.
- **Picture:** the bench cut open at x = 0 (the half x < 0 is gone, the wheel stays whole). Pump, hose, cap and tank in section. The water in the hose rises. Energy beads come out of the pump, ride up in the hose and spread out in the tank, where they stay and glow softly.
- **Camera:** target (0, 40, 150), az 200, el 11, dist 1500, slow push in to target z 158, dist 1400. The basin floor stays above the captions (tested).
- **Text:** c01, l03, l04, l26 at one bead in the hose.
- **Physics:** E = m g h. One litre lifted by 0.31 m holds 3.1 J. The energy belongs to water and Earth together, a detail for teachers. Hose speed on film 46 mm/s, so a bead needs 7 s for the way up. Start some beads higher up.

### S3, 13.5 to 19.6: falling makes it fast
- **Idea:** height turns into speed.
- **Picture:** close to nozzle and jet, still in section. Bright rings mark the water every 0.02 s real time (0.5 s of film). Below the nozzle they lie 22 mm apart, near the wheel 38 mm. The jet gets thinner on its way down. Three energy beads travel in it.
- **Camera:** target (0, 45, 205), az 188, el 5, dist 780. Slides down to z 190.
- **Text:** c02, l05, l06.
- **Physics:** z(t) = 272 - 995 t - 4905 t^2 (mm, real s). Rings at z 272, 250, 224, 195, 161, 123. d = 8 sqrt(v0 / v). Air drag is ignored.

### S4, 19.6 to 28.4: the push
- **Idea:** the jet is stopped by the blade and so it pushes the blade.
- **Picture:** straight from the side into the wheel. A blade swings into the jet and cuts it. The water shoots into the half pipe, is turned round, leaves at the rim and falls. A crimson arrow points down from the blade that is being hit. The next blade takes over, about one every 1.04 s.
- **First part (to 24.55):** no arrow. The labels name the CD and a piece of pipe. This says what the children build with.
- **Second part (from 24.55):** the arrow, from the moment a new blade takes over the jet.
- **Camera:** target (0, 64, 88), az 184, el 4, dist 520. In this view the jet is on the right and the wheel turns clockwise.
- **Text:** c03, l07, l08, l09.
- **Physics:** force = change of momentum per time, F = m' (v_in - v_out). Torque = F x 46 mm. Blade at the jet 1.16 m/s, jet 2.0 m/s: the blade runs away from the jet but the jet is faster. Arrow length = 0.62 mm per mN x the push from simulation A, smoothed over 0.4 s of film. Then the tip stays above the caption. Below about 6 mN there is no arrow, up to 15 mN it fades in, so it is gone for 0.1 to 0.3 s between two blades.

### S5, 28.4 to 37.0: gears
- **Idea:** many teeth drive few teeth, so the small gear is faster.
- **Picture:** big and small gear from the generator side. Basin cut open at x = 20, motor and mount hidden. The energy beads ride along the spokes to the small gear. One tooth of each gear has a white dot. At 28.4 both dots are as near to the meeting point as the teeth allow, a tooth always meets a gap. When the big gear has gone round once (34.65), the small one has gone round 4.17 times. Each full turn of the small gear leaves a small white tick on an arc beside it: four ticks. Then the labels appear.
- **Camera:** target (41, 100, 97), az 20, el 13, dist 340.
- **Text:** c04, l10 to l13.
- **Physics:** teeth passing per second are equal, n2 = n1 x 50 / 12. In return the torque is divided by the same number.

### S6, 37.0 to 44.7: a motor in reverse
- **Idea:** surprise, this is an ordinary motor.
- **Picture:** seen from the generator side and the rear. From the wheel side the wall and the small gear hide the motor (tested). The motor in its clear mount fades in and slides to the small gear. The basin is whole again. Two wires run to the multimeter. Beads run from the gears into the motor and on through the wires. The display lights up at 41.0. The display itself stays empty, the value comes from the overlay.
- **Camera:** target (48, 120, 104), az 68, el 24, dist 330 until 39.5, then to target (85, 150, 85), az 75, dist 560 at 41.0. Now motor, both gears, wires and display are in the picture and the display stays above the caption (tested).
- **Text:** c05, l14, l15.
- **Physics:** U = k x speed, 0.81 V per 1000 rpm x 1000 rpm.

### S7, 44.7 to 53.7: inside the motor
- **Idea:** a changing magnetic field in a coil makes voltage.
- **Picture:** the motor alone and large, a quarter of its case cut away. Outside two curved magnets that stand still, inside a rotor with three coils that turns. Pale violet lines run from one magnet through the rotor to the other. When a coil turns, the number of lines through it changes. The coil glows yellow, strongest while the change is fastest and dark for a moment when most lines go through it. Beads leave through the brushes into the wires.
- **Camera:** target (52.5, 123, 102), az 32, el 16, dist 135, slow orbit by 8 degrees.
- **Text:** c06, l02, l16, l17.
- **Physics:** flux in coil k: P cos(a - 120 deg k), voltage: proportional to w sin(a - 120 deg k), glow = |sin|. Most flux means *no* voltage in that coil. The brushes pick up the largest difference between the coils, so the output only ripples by 13 % and never drops to zero.

### S8, 53.7 to 71.3: the honest account
- **Idea:** 1000 in, at most about 2 out.
- **Picture:** clean diagram stage, bench hidden. Five stations from left to right: battery, raised water with the pump before it, jet, wheel, motor. 1000 beads stand as a block of 10 x 10 x 10 on the battery, 6.5 mm from bead to bead.
  - 54.0 to 58.5: the beads flow off. At the pump a great orange cloud rises (958), 42 go on into the tank and are there at 55.5. After it 18, 17 and 5 beads turn orange, so 24 reach the jet (56.6), 7 the wheel (57.7) and 2 the motor (58.5). Each label comes 0.1 s after its beads, never before.
  - Where beads have been, pale grey balls without glow stay behind, 42, 24 and 7 of them, and thin outlines of the block on the battery. So the numbers can still be compared when the beads have moved on. Heat never leaves a ghost.
  - 58.7 to 65.4: calm. Two bright beads lie at the motor, 12 mm apart, so that they do not hide each other.
  - 65.7 to 71.0: the two beads fly along the dashed yellow line from S1 back to the battery and drop into the empty block with its 1000 places (there by 67.8). They look lost there. The dashed line fades to grey and falls off.
- **Camera:** target (0, 0, 42), az -90, el 12, dist 1130, still. The stations then stand in the middle of the picture, with room for labels above and the caption below. From 65.7 push in to the block, there at 67.8: target (-280, 0, 20), dist 520, so the caption stays below the block (tested). l18 to l22 end at 65.4, before the push. A label whose anchor is outside the picture for more than 40 % of its time is an error in `lib/overlay.py`.
- **Text:** c07, c08, c09, l18 to l22, l27.
- **Physics:** energy budget above. Sum check at each step: heat + useful = what came in. 958 + 18 + 17 + 5 + 2 = 1000.

### S9, 71.3 to 79.0: who lifts the water outside?
- **Idea:** in nature the sun does the work of the pump.
- **Picture:** a small model landscape on a white base, same studio. Sun, sea, hills, river. Yellow beads come from the sun to the sea. Pale points rise from the water, form a cloud, drift to the hills and fall as rain. The river runs down past a small power plant and back to the sea. At 74.4 the power plant lights up a window.
- **Camera:** target (0, 0, 70), az -90, el 15, dist 1050, slow push in.
- **Text:** c10, l23.
- **Physics:** the sun's energy evaporates water and moves the air. Rain gives back height only for the part that falls on high ground.

### S10, 79.0 to 90.0: try it
- **Idea:** everyone can test this with any small motor.
- **Picture:** motor with the small gear on its shaft, held in the mount. The mount stands on a plain white block (x 44..62, y 104..142, z 0..85.8), or it would float. Two wires to the multimeter. A neutral grey hand holds the gear with thumb and finger. From 80.8 to 84.0 it turns a third of a turn one way, rests, from 84.3 to 87.2 back again. A real hand cannot do more without a new grip. The display glows while it turns.
- **Camera:** target (100, 165, 70), az 68, el 32, dist 520, still, pulls back slowly from 87.2. The display stays above the caption (tested).
- **Text:** c11, l24, l25, credits as a card 87.3 to 90.0. No extra fade at the end, the text needs the full 2.7 s.
- **Physics:** the other direction gives the other sign. Faster gives more. For teachers: 2 V range, DC. A toy motor turned by hand gives little, an RF-300 at 1 turn per second about 0.05 V. Motors with electronics inside (brushless) do not show this.

## Geometry

All sizes in mm. The STL files lie in print position. **Checked:** p' = R p + T puts them on the bench, the bounds agree with the assembled design (`gesamt/Wasserkraftwerk.sc`) within 0.005 mm. The gears then mesh without overlap. I = unchanged.

| STL | R (rows) | T | On the bench: x / y / z |
|---|---|---|---|
| `pruefstand/stl/Becken.stl` | I | (1.55, 46.73, 0) | -75..75 / -53..173 / 0..134 |
| `pruefstand/stl/Speicherbecken.stl` | I | (-2.30, 2.56, 280) | -53..53 / -53..65.8 / 280..366.1 |
| `pruefstand/stl/Ablassstutzen 8 mm.stl` | [1,0,0] [0,-1,0] [0,0,-1] | (0, 38, 294.5) | -20..20 / 28.2..47.8 / 272..294.5 |
| `pruefstand/stl/Füllstutzen.stl` | [1,0,0] [0,-1,0] [0,0,-1] | (0, -14.37, 364.2) | -9.1..9.1 / -29.9..-2.9 / 340.6..364.2 |
| `pruefstand/stl/Stopfen.stl` | [1,0,0] [0,-1,0] [0,0,-1] | closed (0, 38, 397.5), hanging on the hook (-32, 57.9, 366.7) | hanging: -48..-16 / 50..66 / 249..367 |
| `pruefstand/stl/Generatorlager RF-300.stl` | [0,0,-1] [0,1,0] [1,0,0] | (60.3, 123, 115.25) | 46.4..60.3 / 106.3..139.7 / 85.9..134 |
| `wasserrad/stl/Antriebswelle.stl` | [0,0,-1] [0,1,0] [1,0,0] | (44.5, 84, 102) | -26..44.5 / 51.9..116.1 / 69.9..134.1 |
| `wasserrad/stl/Spannmutter.stl` | [0,0,-1] [0,1,0] [1,0,0] | (-13.7, 84, 102) | -44.5..-13.7 / 70.9..97.1 / 87.5..116.5 |
| `wasserrad/stl/Nabe.stl` | [0,0,-1] [0,1,0] [1,0,0] | (13.73, 84, 102) | -13.6..13.7 / 73.6..94.4 / 91..113 |
| `wasserrad/stl/Zahnrad Generator.stl` | [0,0,1] [0,1,0] [-1,0,0] | (36.5, 123, 102) | 36.5..45.5 / 114.1..131.9 / 93.1..110.9 |

The file names use real umlauts, possibly in decomposed form on macOS. Compare names after Unicode normalisation. The STL files together have about 1.7 million triangles. Thin them out (shaft, small gear, nut, hub, basin and tank) to about 600,000, but not the tooth flanks visibly.

**Moulded letters must go.** Four parts carry German words or numbers. Cut or fill them with these boxes after placing the parts (tested with trimesh and manifold3d, parts stay watertight):

| Part | Letters | Box |
|---|---|---|
| Becken | "MAX, Pumpe aus / an", raised | subtract (47, 122, 21) to (48.42, 158, 67) |
| Speicherbecken | "RAD" and arrow, raised | subtract (-18, 49.98, 303) to (18, 51, 336) |
| Generatorlager | "RF-300", engraved | add (48.38, 111.5, 116.2) to (49.8, 134.5, 123.2) |
| Ablassstutzen | "8" on both ears, engraved | add (10, 33.9, 293.4) to (18, 42.1, 294.52) and its mirror image in x |

Do not simply push the letters flat, their outlines stay visible.

**Bought parts, made in Blender**

| Part | Shape |
|---|---|
| Axis of wheel / motor | parallel to x through (y 84, z 102) / (y 123, z 102) |
| Rod | diameter 4, x -56..56 |
| Two CDs | diameter 120, hole 15, x -13.7..-12.5 and 12.5..13.7 |
| Six blades | half pipes, outside 20, wall 1.5, x -12.5..12.5, pipe centres 50 mm from the wheel axis, every 60 degrees, first one at +y. The closed side goes ahead: material at local angles 0 to 180 degrees, counted from the outward direction in the direction of rotation. At the jet (y 34) the opening points up |
| Four posts | outside 20, inside 17, at x and y +-38, z 50..300 |
| Hose | outside 11, inside 8, centre (0, -12), z 28.7..353.1 |
| Pump | block about 34 x 37 x 28 at the bottom under the hose, outlet to z 43.7 |
| Motor | diameter 24.4, x 46.4..58.7, shaft diameter 2 from x 39.4 |
| Multimeter | 75 x 140 x 35, lying, turned by -20 degrees about x so that the end towards the pump is higher, centre (150, 215, 36). Empty display 56 x 32 near the higher end, centre (150, 180, 68). A simple own shape, no brand |
| Battery pack | 120 x 60 x 40, plain. Only on the diagram stage of S8. The kit asks for at least 2 m between battery and bench, so never show it beside the water |
| Inside of the motor | drawing, not the real part: two magnet half shells radius 8.6 to 11.2, rotor with three T-shaped poles up to radius 8, coils on the arms, three-part commutator, two brushes |

Turning together: shaft, nut, hub, rod, CDs, blades. The gear teeth fit at angle 0 of both gears.

**Water at rest:** basin z 1.2..31 inside x +-48.4, y -48.4..168.4. Tank z 281.6..343 inside x and y +-48.4. The corners hide in sockets and posts. In S2 to S4 both blocks start at x = 0.

## Simulations

**A. Jet and wheel (needed, S1, S3, S4).** Own bead model in Python with numpy through uv, no fluid solver.
- *Input:* 240 rpm, 3.0 l/min, wheel and blades as above, nozzle end z 272, jet axis y 38, x 0, start speed 995 mm/s, 8 mm wide.
- *Free beads:* fall freely. Draw them closer to the jet axis with sqrt(v0 / v), so the jet gets thinner.
- *Hit on the inside of a blade* (radius 8.5 around the pipe centre): the bead loses the part of its speed that goes into the wall and keeps the part along it, both measured against the moving blade. Then it slides: r phi'' = (gravity + centrifugal) along the wall - 4/s x r phi'. The Coriolis force acts only across the wall.
- *It leaves* at an edge of the half pipe, or when the wall would have to pull it. It takes its own speed plus that of the blade.
- *Hit on the outside:* bounces off with 15 % of its speed across the wall.
- *Push for the arrow:* sum of the momentum the beads give to the blades, per time. Also save the torque.
- *Steps:* 0.02 ms real. Run 0.35 s to settle, then save. Save 0.38 s real (9.5 s of film) for S4. S1, S2 and S3 use the same data from its start, with the wheel at the matching angle. No loop needed.
- *Width:* spread the beads in x over the jet width, then slowly towards +-11 while they slide. They stay between the CDs until they leave the wheel.
- *Stack them:* beads in a blade must not lie in one line. Lift each one off the wall by the thickness of the water film (volume of its neighbours / area).
- *Output:* npz with position, state (free, on a blade, gone) and push for every film frame. 1200 beads per second of film, about 5000 alive, radius 1.3 mm. NaN hides a bead.
- *Tested:* a small version ran in about 20 s. The blades cut the jet, scoop the water and throw it off at the rim. It gave 1.1 mNm at 240 rpm. The kit's model says 1.5, so shape and size of the push are plausible.
- *Drawing:* the unbroken jet is a tube with d(z) and tiny ripples. The blades cut it, so use up to four falling pieces with an upper and lower end from the simulation. Beads take over after the hit.
- *Fallback:* without sliding, let each bead leave the rim after 15 ms with the speed of the blade.

**B. Water surface (formula).** Basin: rings around the places where beads land, 1 mm high, plus slow waves. Tank: waves below 0.5 mm, slight dip over the nozzle.

**C. Beads in S8 (formula).** 1000 paths with fixed random seeds: rest, flow along a smooth line, then either on to the next station or orange, up by 80 mm and shrink to nothing within 2 s. Exact counts as in the table. Works with `animated_points` (value 0 = energy, 1 = heat).

**D. Landscape in S9 (formula).** 400 points on closed paths: sea, up, cloud, rain, river.

**E. Coil glow in S7 (formula).** As in S7.

## Anchors for the labels

| Anchor | Point |
|---|---|
| `hud_top_right` | fixed to the picture at pixel (1640, 90), no leader line. `lib/overlay.py` places it, the scene needs no anchor for it |
| `bead_hose` | one energy bead in the hose, moves with it, about z 120 to 260 from 10.2 to 13.1 |
| `pump_side` | (0, -30, 22) |
| `tank_water` | (0, 10, 325) |
| `jet_nozzle` / `jet_wheel` | on the left edge of the jet at z 262 / z 150, labels on the free left side |
| `cd_face` | on the printed face of the rear CD, does not turn with the wheel: (12.4, 88, 136) |
| `blade_far` | turns with the wheel: outer edge of the blade that is at the bottom at 21.0 and goes up on the free left side |
| `arrow_push_mid` | middle of the push arrow, smoothed. Between two arrows it glides to the next one |
| `gear_big` / `gear_small` | fixed points on the ring of teeth, radius 30.4 at 128 degrees / radius 6.4 at 75 degrees |
| `motor_body` | (58.9, 123, 109), on the end of the motor |
| `meter_display` | centre of the display in S6, (150, 180, 68) |
| `motor_coil` / `motor_magnet` | centre of one coil, turning / a fixed point on the upper magnet |
| `st_battery`, `st_tank`, `st_jet`, `st_wheel`, `st_motor` | at each station in S8, x = -280, -140, 0, 140, 280. `st_jet` lies on the jet itself |
| `plant` | roof of the power plant in S9 |
| `meter_plus`, `meter_minus` | upper part of the display in S10, the label sits below it on the display |

## Texts for the overlay

`lib/overlay.py` and `lib/check_strings.py` read `strings.json` as it is. `title_time`, `credits_time`, `poster` and a fixed place (`pos`) for each label stand in the file. The places fit the cameras: if a camera changes, look at the labels of that shot again. A label needs at least 24 pixels between its box and its point, or `lib/overlay.py` stops with a layout error. All texts pass the check.

## What is simplified

- The wheel speed, the voltage and the budget belong to a well-built wheel. A weak wheel gives about 0.4 to 0.9 V. The kit's own notes say that real values can differ by a third.
- The water at the wheel is a particle model with a smooth skin around it (`water.py`, `surface.py`). It replaces the bead model sketched under simulation A. Real water splashes more and leaves a film.
- The water data has 330 frames, 250 of them are 8 blade steps. S1 to S5 run through it once. Only the hard cut before S6 goes back by 250 frames, so no shot has a jump.
- The jet is drawn with 1.0 m/s at the nozzle from the calculated flow. Real nozzles vary by about 10 %.
- One of the two CDs is drawn clear, so that the blades can be seen.
- The overflow is not visible: it runs through the closed rear left post, in the part that is cut away.
- The inside of the motor is a drawing of a common small motor. Field lines are an aid for thinking, not threads.
- The energy beads are symbols. "Turns into heat" includes friction in pump, bearings and brushes, resistance in the wires and splashing water that comes to rest.
- In S8 the battery side starts at the pump cable. Losses inside the battery are left out.
- S8 uses the pump of the shopping list, which is far from efficient. With a better pump more would come back, but always less than went in.
- The landscape has no scale.

## Check list for the finished video

1. 90.0 s, 2700 frames, 1920x1080, 30 fps, no sound track.
2. No letters or digits in the render without overlay, also not on basin, tank, mount, nozzle and multimeter.
3. The jet side of the wheel goes down, the open sides of the blades point up there.
4. Big and small gear turn in opposite directions, the teeth never overlap. 1 turn against 4.17.
5. Neither wheel nor gears seem to run backwards at normal playback.
6. Water, wheel and gears run on one clock from S1 to S6. No jump in speed within a shot.
7. The jet starts slowly, gets faster and thinner. The rings in S3 lie further apart further down.
8. No water passes through a blade or a CD. No bead starts outside the jet.
9. The arrow in S4 points down, starts at a blade that is being hit and is the only crimson thing in the film.
10. S7: magnets stand still, coils turn. A coil is darkest when most lines go through it.
11. S8: count the beads. 1000 at the start, 42, 24, 7 and 2 after the steps. No bead vanishes without turning orange.
12. The answer "no" is clear without reading the caption: two beads in an empty block with 1000 places.
13. No sentence and no picture suggests that the bench runs without the battery.
14. Numbers about the bench carry "calculated" / "berechnet": speeds, voltage, 2 of 1000. The numbers in the labels of S8 are covered by the caption c08 and by l27.
15. Every caption: at most 2 lines of 48 characters, on screen at least characters / 13 + 1 s, in both languages.
16. German: real umlauts, decimal comma, no comma before "und".
17. A label with a number never appears before the thing it counts. Labels do not cover the jet, the arrow tip, the gear contact or each other. Check S8 with five labels in both languages.
18. Heat and energy beads can be told apart in greyscale by their movement.
19. One frame from the middle of each shot makes sense without its caption. Show it to a child who does not know the kit.
20. No name, mail address or private path in any file or in the video metadata.
