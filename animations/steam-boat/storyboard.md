# Steam boat: storyboard

**The one idea:** The boat pushes water out and sucks the same amount back in. Only the water that leaves for good carries momentum away. That is why the boat moves forward.

Length 90.0 s, 1920x1080, 30 fps, 2700 frames, silent. The render holds no text. All words are in `strings.json`. Every number about this boat is calculated.

## Two traps this film must avoid

1. **"It moves because water is sucked in from all sides."** This describes the flow correctly but it is not the reason. Even with a nozzle that shapes the inflow the boat would still move. The complete reason is the momentum balance: the jet leaves the boat and keeps its momentum. The inflowing water is stopped inside the tube and hands its momentum back to the boat. Source: A. Jenkins, "Sprinkler head revisited", Eur. J. Phys. 2011, https://arxiv.org/abs/0908.3190, sections II, III and VI. So S7 shows the inflow from all sides (true, and nice to see) and then shows the tug and the return push that cancel.
2. **"Steam shoots out at the back."** Only water leaves the tube. Steam stays in the coil and the first centimetres of the legs. Never show bubbles or steam at the outlets.

Also: do not mention a Tesla valve. Do not call the cycle an explosion. Do not say "sucked by a vacuum": the pressure outside pushes the water in.

## Numbers used

Boat frame: x to starboard, y forward, z up from the keel, mm. Paths are relative to the project folder.

| Quantity | Value | Source or derivation |
|---|---|---|
| Thrust, one tea light | 2.5 mN (1.7 to 3.7), calculated | `dampfboot/checks/speed.py`, `docs/research/fast-boat.md` |
| Final speed | 12.3 cm/s, calculated. 11.2 to 13.9 from the friction model at 2.5 mN, 8.9 to 17.8 with the whole thrust range | `dampfboot/checks/results.txt` |
| Mass ready to run | 103 g | `dampfboot/checks/results.txt` |
| Pulses | about 11 per second, estimate | `docs/research/physics-dampfboot.md`, "Expect roughly 11 Hz". With this stroke that needs 10 to 13 kPa in the coil, real engines show 2 to 8 kPa. A real boat may pulse more slowly with a longer stroke. Thrust and jet speed stay the same as long as frequency x stroke does |
| Tube bore d | 2 mm, outside 3 mm | `dampfboot/checks/tube.py` |
| Water moved per tube end and pulse | 0.115 ml, stroke 36.5 mm = 18 bores | from T = pi rho (V f)^2 / d^2 per end, T = 1.25 mN, f = 11 Hz |
| Highest jet speed U | 1.26 m/s | U = pi f x stroke, sine motion |
| Peak Reynolds number | 2500 | U d / 1e-6 m2/s |
| Boat travel per pulse | 11 mm | 123 mm/s / 11 |
| Force that speeds up and stops the water column | up to about 33 to 43 mN per end, the jet pushes with 5 mN at most | rho A L x 2 pi f U, column length L 119 to 156 mm |
| Change of the boat speed by that force | about +-1 cm/s around 12.3, so the boat never runs backward | 2 rho A L U / 103 g |
| Steam against boiling water | about 1600 times the volume | 958 / 0.598 kg/m3 at 100 °C, 1 bar (steam tables) |
| Tube temperature from boiler to outlet | 100 °C, 48 after 7 % of the pipe, 41 after 18 %, 34 after 40 %, 29 at the outlet | measured on another small engine, `docs/research/fast-boat.md` |

The water moves almost as a sine. Gas pressure and gas volume are close to opposite phases: pressure is lowest when the steam has pushed the water furthest out. Steam condenses on the thin water film that the falling water column leaves on the cooler tube wall. Source: J.-Y. Renaud, "Pop-pop cycle, theory and practice", http://www.eclecticspace.net/poppop/jy/Pop_pop_cycle_V3.pdf

## Look

Bright studio, soft light from above left, background very light grey-blue `#E8EEF2`. Colours and materials come from `animations/lib/blender_common.py` (`WATER`, `HEAT`, `FORCE`, `PLASTIC`, `brass()`, `steam()`, `arrow()`), so all four films match. If that file changes, it wins over this table.

| Thing | Colour |
|---|---|
| Hull below / above z 21.8 mm | white `#E9ECEF` / graphite `#46525F`. Not the orange of the kit pictures: orange means heat |
| Brass | `#D9A441`, metallic |
| Heat | emission `#FF7A1A` on the tube, strength follows the temperature table: full at 100 °C, zero at 35 °C |
| Water in the basin | clear `#2E9BEA`, very transparent |
| Tracers from the basin / from the tube | pale `#BFE4FF` / deep blue `#0F5FB8` |
| Water inside the tube | deep blue `#0F5FB8` |
| Steam | white, alpha 0.6, slight emission |
| **Forces, always and only** | magenta `#D4145A` |

Flow is shown only by moving tracers, never by arrows. So an arrow always means a force. Safe area: the lowest 200 px stay calm for captions, the title area is x 120 to 1000, y 120 to 360 px.

**No flicker.** The real 11 pulses per second must not appear as flashing. In real-time shots show the time-averaged jet, a soft steady streak. No brightness change of a large area faster than 2 per second.

## Clock of the engine

One phase angle phi drives everything. Interface between steam and water, measured along the tube from the end of the coil: `s(phi) = 12.5 - 18.5 cos(phi)` mm, so it runs from -6 (just inside the hot coil) to +31. Jet speed at the outlet is proportional to `sin(phi)`: out for 0 to pi, in for pi to 2 pi. Both legs run in phase.

| Time | phi |
|---|---|
| 7.5 to 17.9 | 2 pi (t - 7.7) / 3.4, before 7.7 zero. Three whole pulses |
| 17.9 to 23.4 | 0 (first heating) |
| 23.4 to 29.8 | 0 to 0.85 pi, smoothstep |
| 29.8 to 35.7 | 0.85 pi to pi, ease out |
| 35.7 to 40.7 | pi to 2 pi, smoothstep |
| 40.7 to 47.3 | 0 to pi, linear |
| 47.3 to 60.3 | pi to 2 pi, linear |
| 60.3 to 66.0 | 0 to 4 pi, linear |

Slower than real, at 11 pulses per second: S2 about 37 times, S4 and S5 about 190, S6 145, S7 290, S8 31. The label "slow motion" stands over all of them. S3 is the opposite: heating up takes about one to two minutes in reality, so it has no label.

## Shots

Camera values in the boat frame, sensor 36 mm wide, 50 mm lens unless noted (the shared `camera()` has 55 as default, so pass `lens=50`). Boat moves to the right, camera on the starboard side (looking along -x). Cuts are hard unless noted.

### S1, 0.0 to 7.5: the boat runs
- **Idea:** a boat with one tea light and no propeller.
- **Picture:** a long shallow basin with a line on the floor every 100 mm. The boat enters from the left and crosses at its true speed, 12.3 cm/s, bow wave tiny. Flame alive, soft wake behind the two tube ends. Everything is visible: no hidden motor.
- **Camera:** width of view about 580 mm, 26 degrees above the water, moves along with 6.7 cm/s. The boat stays in the lower half, clear of the title at the top left.
- **Text:** title and subtitle 0.4 to 7.2 (fade 0.3). They need 5.4 s to read, so there is no caption in this shot and the captions begin with c02.
- **Physics:** steady motion, distance = 0.123 m/s x t.

### S2, 7.5 to 17.9: the puzzle
- **Idea:** out and in, and still forward.
- **Picture:** aquarium cut at the stern. The water ends in a clear front face at x = +50 mm (the hull is wider than 20 mm), so the camera sees above and below the surface. Deep blue water shoots out of both ends as a jet with a rolling ring at its head. Then pale tracers from the basin flow in from all around. Three calm pulses. The boat stays in frame, the floor lines slide slowly to the left. No arrows yet.
- **Camera:** from (235, -60, 14) to target (5, -55, 6), view 170 mm wide, slow push in by 10 %.
- **Text:** c02, c03, l01.
- **Physics:** simulation A. Stroke of 18 bores, far above the 0.5 bores a jet needs to form (`docs/research/physics-dampfboot.md`).

### S3, 17.9 to 23.4: heat
- **Idea:** the flame boils the water in the coil.
- **Picture:** the tube wall facing the camera fades away (gutter cut, see Geometry). Flame touches the lowest turn. Orange glow grows from there over the coil and fades along the legs. Small bubbles appear at the hot wall, grow and join until the coil is filled with steam.
- **Camera:** from (90, -30, 103.5) to target (0, 82, 43.5), about 118 mm wide, so that flame and wick stay above the caption, slow orbit by 8 degrees. The turns lie side by side along x. From straight starboard only the inside of the outermost turn can be seen (25 % of the coil), from here about 70 %.
- **Text:** c04, l02.
- **Physics:** boiling at 100 °C, heating up is shown faster than real. The coil holds 0.63 ml. Steam needs about 1600 times the room of the water it came from.

### S4, 23.4 to 29.8: steam pushes
- **Idea:** steam needs room and drives the water out.
- **Picture:** same cut, now coil, legs and outlets in one view. The white steam grows from the coil into both legs, the blue water column slides down and leaves as a jet. A magenta arrow on the interface of the near leg points down the tube.
- **Camera:** dolly back in 1.2 s to (290, 20, 40), target (0, 15, 28), about 210 mm wide.
- **Text:** c05, l03, l04, l06 (stays until 65.9).
- **Physics:** pressure above outside pressure accelerates the water column. Arrow length proportional to max(0, cos phi).

### S5, 29.8 to 40.7: steam cools
- **Idea:** cooling makes the pressure drop, the pressure outside pushes water back in.
- **Picture, part a (to 35.7):** close view of the upper leg between s = 0 and 45 mm. The water has left a thin wet film on the cooler wall. Fine droplets grow on it while the white steam gets thinner. The water column slows down and stops.
- **Picture, part b (from 35.7):** back to the wide cut. A magenta arrow at the outlet points into the tube. The water runs back up until it just touches the hot end of the coil. A few new bubbles start there: the cycle begins again.
- **Camera:** a: from (115, 58, 54) to target (5.5, 64, 49), 80 mm wide. b: camera of S4, 1 s move.
- **Text:** c06, l05, c07.
- **Physics:** condensation on the cooler wall, lowest pressure near the largest steam volume (Renaud). Outside pressure is the higher one then, net force on the column = (p_outside - p_steam) x bore area. Arrow length proportional to max(0, -cos phi), so it is long at the turning point and gone at mid stroke.

### S6, 40.7 to 47.3: out
- **Idea:** action and reaction.
- **Picture:** whole stern half of the boat and the free water behind it. One single stroke in extreme slow motion. The jet shoots to the left. Two arrows of equal length grow from the outlets: one on the water to the left, one on the boat to the right. The boat creeps forward against the floor lines. After the stroke the jet ring keeps travelling away.
- **Camera:** from (420, -30, 41) to target (0, -30, 16), about 268 mm wide. The same camera stays for S7.
- **Text:** c08, l07.
- **Physics:** thrust = momentum flux of the jet = rho A u^2, both arrows proportional to sin^2(phi). The mean over a whole cycle is rho A U^2 / 4 = 1.25 mN per end.

### S7, 47.3 to 60.3: in
- **Idea:** the inflow first holds the boat back, then gives the same push back.
- **Boat:** it keeps gliding forward against the floor lines during the whole shot, only a little slower in the middle. It must never move backward.
- **Magnifying glass:** the inflow region is only about 3 mm wide. From 47.6 to the end of the shot a glass at the top left shows a cut through the end of the tube, 5 times enlarged, with the same simulated tracers. The tails of the tracers show how fast they are.
- **Picture, first half (to 53.8):** pale tracers curve in from above, below, behind and even from the front along the outside of the tube. A magenta arrow on the boat points backward (left). It grows within 0.45 s, then shrinks as the water reaches full speed.
- **Picture, second half:** the glass shows how the water in the tube gets slower and stops. A second arrow points forward (right) from the same post and grows as the mirror image of the first. The first arrow remains as a pale outline. From 59.1 both shrink together and vanish in a small ring.
- **Text:** c09, l12, l08, c10, l09.
- **Physics:** the force of the column on the boat is minus the rate of change of its momentum, proportional to -cos(phi), positive means backward. Over the intake its sum is zero, because the column starts and ends at rest. This force is about 7 to 9 times larger than the jet force of S6. Drawn to that scale the arrow would leave the picture, so S7 has the same longest arrow as S6 and label l12 says that the arrows are drawn shorter. Suction measurement: a boat with a reversible pump ran 72 mm/s when blowing and less than 1 mm per minute when sucking (http://www.eclecticspace.net/poppop/jy/Proof_of_propulsive_dissymmetry_V2.pdf).

### S8, 60.3 to 66.0: what remains
- **Idea:** only the jet leaves the boat.
- **Picture:** from behind and above. Two pulses. Each leaves a pair of rings that stay behind in the water while the boat moves on. The forward arrow stays on the boat as a steady arrow, no backward arrow is left.
- **Camera:** from (330, -330, 215) to target (0, 6, 8), about 350 mm wide, slow rise. The steady arrow (38 mm) is not to the scale of S6.
- **Text:** c11.
- **Physics:** momentum of jet and boat add up to zero, the rings carry their part away.

### S9, 66.0 to 73.5: steady speed
- **Idea:** push and drag balance.
- **Picture:** real time, whole boat from the side, a new run shortly after the start. The camera sees above and below the water surface, floor lines pass by. The push arrow at the stern keeps its length. The drag arrow points backward, its tip stays just in front of the bow, and it grows until both are equal. Then the boat no longer gets faster.
- **Camera:** tracks the boat, from (680, 95, 60) to target (0, 95, 15), about 490 mm wide.
- **Text:** c12, l10, l11.
- **Physics:** m dv/dt = T - k v^2, so v = 12.3 cm/s x tanh((t - 66.0 + 2.77 s) / 5.05 s). The shot starts at half speed and ends at 97 %. Distance x = 0.621 m x ln(cosh(b) / cosh(0.549)) with b the bracket divided by 5.05 s. Drag arrow = push arrow x (v / 12.3)^2.

### S10, 73.5 to 79.8: try it
- **Idea:** feel the difference yourself, without fire.
- **Picture:** clean table. A drinking straw points at a strip of paper, 20 x 100 mm, that hangs from a small stand 80 mm in front of it. To 76.4: air tracers shoot out of the straw, the strip swings away as soon as they reach it. Then it falls back and does not swing past the middle, so nobody can think it is sucked in. From 77.1: air flows in from all sides around the straw end, the strip hangs still. No person, no mouth.
- **Camera:** from the side and a little from behind the straw, so that the paper is seen as a strip, about 268 mm wide, still. Dark wall behind the white tracers.
- **Text:** c13. The caption only asks, the picture answers.
- **Physics:** simulation A again with white tracers, scaled to a 6 mm straw, run once more without water passing by. This shows the shape of the two flows only. It is not the full reason for the boat, so no caption claims that. At 13 bores distance the suction speed is below 1/2000 of the speed in the straw (sink flow, (d/x)^2/16).

### S11, 79.8 to 90.0: safety and end
- **Picture:** the boat floats in the basin, the soft shadow of a parasol lies over basin and boat. The boat leaves slowly to the right, the rings spread. Last 0.5 s fade to the background colour.
- **Camera:** `dampfboot/img/hero.png` mirrored, so that the boat leaves to the right, slow pull back.
- **Text:** c14 to 86.0, credits 86.3 to 89.7.
- **Source of the rules:** `dampfboot/README.md`, section "Safety first: open flame".

## Geometry

| Part | How |
|---|---|
| Hull | `dampfboot/stl/Boot.stl`, mm, watertight, one body, 235000 triangles. Bounds x -43.0 to 43.0, y -7.97 (stern) to 227.08 (bow), z 0 to 36.02. Do not rotate it, bow is +y. Shade smooth by angle 22 degrees. Split the material at z = 21.8 |
| Tube | no STL. Run `tube()` and `legs()` from `dampfboot/checks/boat.py` with uv and save the points as npz for Blender. 1994 points, 500 mm. Starts at the outlet of the lower (port) leg (-5.55, -45.83, 4.98), ends at the upper (starboard) leg (5.55, -41.64, 3.18). The function already contains the 6 degrees the kit turns the tube by |
| Coil | centre (0, 86, 52.9), axis along x, centre line radius 9 mm, about 3.5 turns, pitch 3.1 mm, bore 2, outside 3 |
| Sleeves | two hoses, 5 mm outside, on the tube where -3.6 < y < 6.2 and z > 22, dark red |
| Tea light | cup 39 mm across, 16 high, bottom at z 7.4, centre (0, 86). Wax top z 20.4. Wick to z 26.4 |
| Felt pad | 33 mm across, z 1.4 to 7.4, dark grey |
| Flame | z 24.0 to 44.5, largest radius 3.2 mm, profile in `dampfboot/checks/pictures.py`. The lowest turn begins at z 42.4 |
| Straw, strip, stand, basin | simple shapes made in Blender |

**Floating position:** draught 8.9 mm at y = 86, stern deeper. Turn the boat by +0.74 degrees about x through (y 86, z 8.9), then lower it by 8.9 mm. The water surface is world z = 0. Check: keel at y = 0 lies 10.0 mm under water.

**Gutter cut:** sweep the tube as a ring with a 160 degree opening towards +x, not a full pipe. No booleans needed. The water inside is a half round (flat side towards +x) between interface and outlet, the steam the same shape between both interfaces. The +x opening shows the inside of the legs and of the outermost starboard turn, so from S4 on steam and bubbles matter only in that turn. In S1, S2, S8, S9 and S11 use the full pipe.

**Points on the upper (starboard) leg, boat frame:** s = 0 (5.4, 83.7, 61.6), 10 (5.6, 74.4, 58.5), 20 (5.6, 65.0, 55.2), 31 (5.6, 54.5, 51.6), 60 (5.6, 27.0, 42.2), 97 (5.6, -7.8, 30.1), outlet s = 150.

## Anchors for the labels

Empties, projected per frame to pixels. Offset the label so that it never covers the point, with a thin leader line.

| Anchor | Position |
|---|---|
| `hud_top_right` | parented to the camera, pixel (1640, 90), no leader line |
| `hud_top_right_2` | the same, pixel (1640, 140), second line under `hud_top_right`, only in S7 |
| `coil_top` | (0, 86, 63.5) |
| `steam_mid` | (5.2, 91, 60.4), upper end of the coil, filled with steam during all of S4 |
| `water_leg` | upper leg at s = 75 mm |
| `leg_cool` | upper leg at s = 20 mm |
| `arrow_boat_tip`, `arrow_tug_tip`, `arrow_return_tip` | tips of the moving arrows in S6 and S7. They stop at a smallest length so that the label does not jump |
| `arrow_thrust_tip`, `arrow_drag_tip` | S9 |

Arrows on the boat start at (0, 1, 68), 4 mm above the coil, with a thin grey post down to the tube holder. At most 32 mm long, so they stay clear of the labels at the top right. Lower down a forward arrow would cross the upper leg. The labels have fixed places (`pos` in `strings.json`). Arrow on the water: starts below the starboard outlet, 13 mm under the jet, because the port jet runs above it and the surface is only 7 mm away.

## Simulations

**A. Jet and inflow at one tube end (needed).** Rotationally symmetric flow, solved once, used for both ends, S2 to S8 and S10.
- Input: lengths in bores, speeds in U. Domain x -5 to 35, r 0 to 10, grid 0.1. Tube wall r 0.5 to 0.8 for x < 0. Plug flow sin(2 pi t / T) in the tube, T = pi x 18.3 = 57.3. Water passing by at 0.10 (boat speed over U). Re 800 instead of 2500, which keeps the jet smooth. Free outflow (p = 0) on the right and outer side.
- Method: staggered grid, semi-Lagrangian advection (cubic), explicit friction, pressure from one sparse LU that is reused, time step 0.1. NumPy and SciPy through uv.
- Tracers: about 6000 in the basin plus 1500 in the tube, midpoint rule, each with a fixed random angle around the axis. Refill at the left edge, along the tube and in the tube. Mark by origin (basin or tube).
- Output: npz with x, r, origin per tracer, 360 steps per cycle, 5 cycles, float32. Blender interpolates between steps. In a level view scale by 2 mm per bore.
- A test version of this method ran two cycles in 24 s on this Mac and gave the expected picture: a vortex ring with a jet behind it, then inflow from all around. Mean outward momentum per cycle at the mouth was 0.264 (theory 0.25). Two bores behind the mouth the mean flux was 0.47 while blowing and -0.04 while sucking.
- Fallback without a flow solver: jet with constant speed core for 6 bores, then 11.8 degrees half angle, inflow as sink d^2 u / (16 r^2) outside the tube.

**B. Engine (formula only).** s(phi) and arrows as above. Bubbles in S3: 60 seeded points on the coil wall, radius grows with the square root of time, joined by a steam fraction from 0 to 1.

**C. Boat (formula only).** S9 formula. Floor lines move by the distance travelled.

**D. Paper strip (formula only).** Blow: starts 0.78 s after the jet, angle 35 degrees x (1 - exp(-t / 0.25 s)) with a 1.5 degree flutter at 1.5 Hz. After blowing it falls back, critically damped with 0.08 s. Suck: below 0.5 degrees.

## What is simplified

- In the real engine the water column jerks the boat about 11 times per second with forces much larger than the mean thrust. Its speed changes by about 1 cm/s up and down, it never runs backward. This happens in the outflow half too and cancels over each cycle. S6 shows only the part that remains, S7 shows the pair. **Arrow lengths in S6 and S7 are not to the same scale**, label l12 says so in S7. The two arrows within one shot are.
- The first boiling empties the coil in reality in one go. S3 lets the bubbles fill it without showing the displaced water.
- Pressure and movement are drawn as clean sines. In a measured engine the overpressure was about twice as large as the underpressure (Renaud). The tug and the return push of S7 are exact mirror images only in the drawing, what must cancel is their sum over time. Condensing really goes on during the whole outward stroke. S5 shows it at its end, where it is easiest to see.
- Steam is invisible, it is drawn white. Air in the coil is left out. A real engine sometimes burps a few air bubbles out of the tube ends, they do not drive the boat.
- The jets of the two ends point 10 and 2 degrees upward. The port jet, 5.6 mm deep, would reach the surface after about 3 cm. In wide shots tracers are kept at least 1.5 mm below the surface. The flow model knows no water surface.
- Both legs pump the same amount. In a real coil they differ a little.
- Frequency and stroke are estimates. Only the product, about 1.26 ml per second and end, follows from the thrust.
- Tracers are bigger and fewer than anything you would see in water.

## Check list for the finished video

1. 90.0 s, 2700 frames, 1920x1080, 30 fps, no sound track, no text in the render without overlay.
2. S1: the boat crosses one floor line distance (100 mm) in 0.81 s, about 24 frames.
3. Bow points in the direction of travel. Jets go the other way.
4. No steam and no bubbles leave the tube ends at any time.
5. Flame touches the lowest turn. The tea light stands on the felt pad, not in the plastic.
6. Water line: 10 mm above the keel at the stern, both outlets under water, cockpit dry.
7. S2, S6 to S8: the boat never moves backward against the floor lines. Jets only while the interface moves down, inflow only while it moves up. Both legs in phase.
8. Inflow tracers come from all sides, also from in front of the tube end. Tracers never cross the tube wall.
9. S6: both arrows equal in every frame. S7: tug and return push are mirror images, l12 is on screen. No other object is magenta.
10. S7 leaves no doubt that the pair cancels. S8 shows no backward arrow.
11. S9: drag arrow reaches at least 93 % of the push arrow at the end and never passes it.
12. S10: the strip moves clearly when blowing and not visibly when sucking.
13. No flashing above 2 per second. Real-time shots show a steady wake.
14. Captions and labels: EN and DE fit in two lines, never cover arrow, outlet or interface, all umlauts right, no comma before "und".
15. Every number about the boat is marked as calculated. "Slow motion" is on screen in S2 and from S4 to S8, never in S1, S3 and S9 to S11. No Tesla valve anywhere.
16. One frame from the middle of each shot is understandable without the caption. Show it to someone who does not know the kit.
17. Watch it in greyscale: tracers, tube and arrows still differ.
18. No name, mail address or private path in any file or in the video metadata.
