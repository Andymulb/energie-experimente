# Test bench of 2025: measured

Basins, posts, nozzles and mounts of the first hydropower kit, measured from its files. The files of 2025 are not published, this page keeps what we learned from them.

## Parts

### Wasserkraftwerk - Becken (lower basin, STL only)

Catches the water, carries the four posts, the clip-on bearings and motor mount on its rim, and holds the pump in the front-left corner.

Printing: Printed floor down, fills the plate alone, no support. The 3 mm walls hold 2 lines per side and a 1.26 mm gap filled with 25 % gyroid; that infill alone takes 4.94 h (45 %).

| What | Value | Measured with |
|---|---|---|
| Envelope | body 100.0 x 240.0 x 93.0 mm; 101.0 mm across the rim beads. x -50..50, y -50..190, z -153..-60 | STL bounds and clustered facets; SolidCraft CLI: 267.55 cm3, closed |
| Cavity | 94.0 x 234.0 x 90.0 mm (x +-47, y -47..187, z -150..-60) | facet planes |
| Wall / floor | 3.0 mm / 3.0 mm | facet planes; ray thickness check, median 2.99 |
| Corners | vertical edges outside R5.0, inside R2.0, concentric (centres x +-45, y -45 and 185). Floor edges sharp inside and outside. No chamfers. Rim flat, 3.0 mm wide | horizontal sections, arc fit |
| Rim bead (long walls only, inside and outside) | arc R2.5, centre z -61.5 (1.5 mm below the rim), arc centres at x +-48 (outer) and x +-49 (inner). Stands 0.5 mm proud each side = 4.0 mm over the bead (x 46.5..50.5), from z -63 to -60. Outer bead y -44.5..184.5; inner bead y -38..28 and 50..186; none on the short walls | vertical sections at y 0, 39, 100; vertex extents |
| Rim free for 22 mm wide clips | clip centre y -27..17 or 61..173 | calculated from bead and socket block extents |
| Post sockets, 4 pcs | 16.0 x 6.0 mm, 20.0 deep (z -80..-60), blind, sharp, no lead-in. Front pair x +-(31..47), y -47..-41 (long side along x). Side pair x +-(41..47), y 31..47 (long side along y). Post centres (+-39, -44) and (+-44, +39) | facet planes |
| Socket blocks | 3.0 mm walls; block faces at x +-28 / y -38 (front) and x +-38 / y 28..50 (side). S-shaped corbel below from z -83 to -98, steepest 42 deg from vertical, prints without support. Thinnest wall 2.17 mm at the outer corner of the front sockets | facet planes, facet normals, calculated |
| Pump nest rib 1 | from the left wall, x -47..-29.6, y -21.2..-18.2, 3.0 thick, 12.0 high (z -150..-138), end R1.5, root fillets R2 | sections, arc fit |
| Pump nest rib 2 (hook shape) | from the front wall at x -8.4..-5.4 straight to y -41, then 90 deg arc about (-14.4, -41) with inner R6.0 and outer R9.0, then straight at y -35..-32 to a round tip (R1.5) at x -18.9; 3.0 thick, 12.0 high | sections, arc fit |
| Slots in both ribs | 2.0 mm wide, 4.0 mm high with R1 arch, from the floor; 4 in rib 1 (pitch 3.5 mm), 5 in rib 2. Water inlets to the pump | facets and section at z -148.5 |
| Clear space of the nest | 38.6 mm (x) x 25.8 mm (y) in total, but only 28.1 mm wide over the full depth; the right 10.5 mm are only 12.0 mm deep with a R6.0 corner. Largest standing cylinder about Ø25.6. Height 55-64 mm under the front-left socket block, otherwise open | polygon fitting on section z -140, ray test |
| Material split | floor 71.9 cm3, walls and ribs up to z -98 104.5 cm3, socket zone 91.1 cm3 (about 15.6 cm3 more than plain wall) | mesh boolean |
| Water volume over depth | 22.0 ml per mm. 10 mm 219 ml, 20 mm 439, 30 mm 659, 40 mm 879, 50 mm 1098, 60 mm 1317, 70 mm 1531, 80 mm 1743, brim 90 mm 1955 ml | integrated sections, pump not subtracted |
| Baseline print | 11.02 h, 235.6 g, 1161 layers of 0.08 mm | slicer |

### Wasserkraftwerk - Speicherbecken (upper reservoir)

Holds the water above the wheel; nozzle hole in the floor near the rear wall.

Printing: Floor down, no support. Sparse infill takes 4.14 h (53 %). 60 deg thread flanks overhang about 0.35 mm per layer at 0.2 mm layers (0.14 at 0.08), so this thread form works against thicker layers.

| What | Value | Measured with |
|---|---|---|
| Envelope | 100.0 x 100.0 x 100.0 mm; own frame x +-50, y +-50, z -10..90 | STEP faces |
| Cavity | 94.0 x 94.0 x 90.0 mm; wall 3.0 mm, floor 10.0 mm (z -10..0); corners outside R5.0, inside R2.0; plain flat rim, NO overflow, no bead | STEP faces |
| Post sockets from below, 4 pcs | 16.0 x 6.0 mm, 20.0 deep (z -10..10), same x/y as in the basin. They rise into the tank under humps 19 x 9 mm, 13 mm high above the floor, 3.0 mm walls and 3.0 mm roof, all hump edges R3 | STEP faces |
| Nozzle hole | axis x 0, y +37 (10 mm from the inner rear wall), through the 10 mm floor; 45 deg countersink Ø17.0 to Ø13.5 at both ends, 1.75 deep | STEP faces |
| Internal thread | 60 deg ISO form, right-hand, single start, pitch 2.5 mm, major Ø16.21, minor Ø13.50, depth 1.353, crest flat 0.625, root flat 0.313 (M16 x 2.5 form opened by about 0.2 mm) | exact B-rep section; handedness by mesh mating test |
| Material | 202.6 cm3, of which the 10 mm floor slab 94.2 cm3 (46 %), zone 0-16 mm 23.6, walls above 84.8 | STEP volume, mesh boolean |
| Water volume over depth | 8.83 ml per mm above 16 mm. 10 mm 81 ml, 20 mm 168, 30 mm 256, 45 mm 388, 60 mm 521, 75 mm about 653, brim 90 mm 786 ml | integrated sections |
| Baseline print | 7.78 h, 146.2 g, 1249 layers; the first 10 mm (floor) take 170 of 466 min | slicer, M73 marks in the G-code |

### Wasserkraftwerk - Pfosten (post, 4 identical)

Carry the reservoir 200 mm above the basin rim.

Printing: Flat on the 15.7 x 240 face, no support. 5.8 mm height holds 25 % gyroid and many solid layers (9 top, 7 bottom).

| What | Value | Measured with |
|---|---|---|
| Size | 15.7 x 5.8 x 240.0 mm, plain bar, all edges sharp | STEP faces |
| Free length when mounted | 200 mm (240 minus 2 x 20) | calculated from socket depths; photo camera fit agrees within about 3 px |
| Print | 4 pcs 3.08 h, 57.7 g (14.4 g each), 71 layers | slicer |

### Wasserkraftwerk - Füllstutzen (hose bracket)

Hooks over the front-left reservoir corner, holds the hose and turns the water down into the tank.

Printing: Printed upside down (flat top on the bed), no support.

| What | Value | Measured with |
|---|---|---|
| Envelope | 25.0 x 31.2 x 20.0 mm; CAD x -53.1..-28.1, y -65.1..-33.9, z 100..120 (seated: z 230..250) | STEP |
| Hook slot | 3.2 mm wide, 10.0 mm deep, L-shaped round the corner, flanks R5.1 (outer) and R1.9 (inner); both legs 3.0 mm thick; grips 21.9 mm of the front wall and 16.1 mm of the side wall; no snap | STEP faces |
| Channel | Ø6.0 throughout: 10 mm vertical at x -38.9, y -59.1; 90 deg bend with centreline R4.0; 11.2 mm horizontal, axis 4.0 mm and lowest point 1.0 mm above the reservoir rim | STEP cylinders and torus |
| Outlet pocket | 10.0 mm wide (x -43.9..-33.9), quarter round R7.0, turns the water down the inner wall; 3 mm lip in front, open on the +x side | STEP faces |
| Hose spigot | smooth taper without ridge, 10.0 long: Ø8.00 at the tip, 8.10 at 2 mm, 8.35 at 4, 8.65 at 6, 8.90 at 8, Ø9.00 at the root | mesh sections |
| Minimum walls round the channel | 1.0 mm at the spigot tip, 1.0 mm between channel and hook slot, 1.5 mm at the bend side and spigot root, 3.0 mm cover on top | ray casting from the channel surface |
| Room for the hose | spigot axis to outer hook leg 6.0 mm, so hose outside diameter max 12.0 mm | STEP coordinates |
| Volume | 6.91 cm3 | STEP |

### Wasserkraftwerk - Ablassstutzen (nozzle, 8 mm bore)

Screwed from below into the reservoir floor; forms the vertical jet.

Printing: Outlet down, thread up, 5 mm brim, no support.

| What | Value | Measured with |
|---|---|---|
| Length | 20.0 mm = 6.0 thread + 2.0 flange + 12.0 neck | STEP |
| Bore / outlet | Ø8.0 straight, square-edged inlet; outlet outside Ø10.0 (wall 1.0); L/D 2.5 | STEP |
| External thread | 60 deg, right-hand, single start, pitch 2.5, major Ø15.70, minor Ø12.99, crest flat 0.313, root flat 0.625; 45 deg lead from Ø12.0 to Ø15.7; runs into the flange without undercut | exact B-rep section |
| Flange | Ø18.0 x 2.0 mm, smooth, no grip | STEP |
| Neck outer diameter below the flange | 15.0 at 0.5 mm, 14.0 at 1, 12.8 at 2, 12.0 at 3, 11.4 at 4, 11.0 at 5, 10.4 at 7, 10.1 at 9, 10.0 from 11 | mesh sections |
| Volume / print | 1.65 cm3; alone 0.45 h at 0.08 mm, 0.26 h at 0.20 mm | STEP, own test slice |

### Wasserkraftwerk - Ablassstutzen 6 mm

Same nozzle for less flow.

Printing: As the 8 mm nozzle.

| What | Value | Measured with |
|---|---|---|
| Difference | bore Ø6.0 (L/D 3.33, outlet wall 2.0 mm); everything else identical; CAD axis at y 20; 2.09 cm3 | STEP face comparison |

### Wasserkraftwerk - Stopfen (plug)

Closes the 8 mm nozzle from below. It is a plain pin, not a screw plug, and does not fit the reservoir thread or the 6 mm nozzle.

Printing: Head down, brim, no support.

| What | Value | Measured with |
|---|---|---|
| Pin | Ø7.85 x 5.0 mm including 0.5 x 45 deg chamfer | STEP |
| Head | Ø12.0 x 2.0 mm with 18 lobes, valleys Ø10.8 | STEP, section |
| Volume | 0.445 cm3 | STEP |

### Neighbour parts used as reference (measured only as far as needed)

Fix the wheel axis and the free space.

Printing: Belongs to the wheel group.

| What | Value | Measured with |
|---|---|---|
| Bearing clip (Wellenlager) | 22.0 mm along the rim, x -53.65..-43.35, z -72.96..-43.85; slot 3.3 wide, legs 3.5 thick, groove R2.6; bore Ø10.5 at z -49.85, opening 9.8 | STEP |
| Journal | Ø10.0 x 10, shoulder Ø11; shaft ends at x +-57.0 | STEP and assembly |
| Wheel position across the bench | flanges at x +-13.9, clear width between the CDs 24.8 mm, axial play about 0.6 mm (CD taken as 1.2 mm) | calculated from STEP lengths |
| Large gear | Ø60, 7 mm wide, at \|x\| 34.9..41.9, lowest point z -80.2 | assembled meshes |
| Motor opening in the mount | 16.3 wide x 16.6 high x 9.15 mm deep, centre z -46.3 = 13.7 mm above the rim, fully open through the wall | STEP |

## Where parts meet

- **Post - basin socket** (sliding plug-in fit, no lock). Sizes: 15.7 x 5.8 in 16.0 x 6.0, 20 deep. Clearance: 0.30 x 0.20 mm in total (0.15 / 0.10 per side). Judgement: Easy to insert singly, but it wobbles: a post tilts 0.57 deg (thin way) or 0.86 deg (wide way) before it touches. No lead-in chamfer. Blind socket collects drips.
- **Post - reservoir socket** (sliding plug-in fit, no lock). Sizes: 15.7 x 5.8 in 16.0 x 6.0, 20 deep, roof 3 mm. Clearance: 0.30 x 0.20 mm in total. Judgement: Four loose post tops (each wandering about +-2 to 3 mm) must enter four blind sockets at once. The reservoir lifts off when someone carries the bench by it.
- **Nozzle thread - reservoir thread** (screw thread, 60 deg, right-hand, pitch 2.5, single start). Sizes: male Ø15.70/12.99, female Ø16.21/13.50. Clearance: 0.51 mm on every diameter (0.25 radial, 0.13 per flank), axial play 0.25-0.29 mm; mesh test: mates without overlap when seated. Judgement: Runs easily, but only 2.4 mm (about 1 turn) at full profile, about 1.7-2 turns including lead. Not a seal.
- **Nozzle flange - reservoir underside** (face seal without gasket). Sizes: flange Ø18.0 against countersink Ø17.0. Clearance: contact ring only 0.5 mm wide, 27.5 mm2. Judgement: Practically no sealing face. A 0.05 mm gap would leak about 1.3 ml/s, 0.02 mm about 0.08 ml/s (film-flow estimate). The drip lands in the basin.
- **Plug - 8 mm nozzle** (plain pin in bore). Sizes: Ø7.85 in Ø8.0, 4.5 mm engaged. Clearance: 0.15 mm on diameter. Judgement: Holds only if the print comes out tight. Water pushes with 56 mN plus 5 mN weight. Leak at nominal size about 0.2 ml/s (estimate).
- **Plug - 6 mm nozzle** (none). Sizes: Ø7.85 against Ø6.0. Clearance: does not enter. Judgement: The 6 mm nozzle cannot be closed.
- **Hose bracket - reservoir wall corner** (hook, plugged from above). Sizes: slot 3.2 on wall 3.0; R5.1/R1.9 on R5.0/R2.0; 10 deep. Clearance: 0.2 mm in total. Judgement: Good slide fit, but no latch: a pull on the hose lifts it off after 10 mm. Fits any of the four corners.
- **Hose bracket spigot - hose** (push-on, smooth taper). Sizes: Ø8.0 to 9.0 over 10 mm; geometry allows a hose up to Ø12.0 outside, which matches standard 9/12 mm aquarium hose; the green hose in the photo measures about 11-12 mm. Clearance: 9/12 hose: 0 to 1 mm loose, touches only at the root. 8/11 hose: up to 1 mm interference, still clears the hook. Judgement: With 9/12 hose nothing holds it, and the taper even favours slipping off. Hose size is inferred, not confirmed.
- **Hose - pocket in pump nest rib 2** (side support). Sizes: hose Ø12 in R6.0 corner, 12.0 mm deep pocket. Clearance: 0. Judgement: The pocket is shaped exactly for a vertical 12 mm hose at x -14.4, y -41.
- **Pump - pump nest** (loose location). Sizes: body max 28.1 x 25.8 mm plus outlet wing 10.5 x 12.0 mm (38.6 mm overall). Clearance: depends on the pump. Judgement: By listing or datasheet sizes: brushed 3-6 V pump (Ø24, 33 high, about 45 long, outlet 7.5 mm, 120 L/h) fits only upright. Brushless 3.5-9 V USB pump (39 x 38 x 28 mm, outlet 8 mm, 200 L/h, 0.4-1.5 m) has the right L-shape but is nominally 0.4 mm too long and 2.2 mm too deep. DC30A type (51 x 34 x 42.7) and 37.65 x 40 x 44 mm types do not fit. The real pump must be measured.
- **Pump cable - basin rim** (laid over the rim). Sizes: cable about 2.2-2.5 mm in the photo (suggests low voltage). Clearance: no notch. Judgement: Runs over the front-left corner, directly under the hose joint; no strain relief, no drip loop.
- **Bearing clip / motor mount - basin rim** (snap-on over the bead). Sizes: slot 3.3 over bead 4.0; groove R2.6 on R2.5. Clearance: 0.35 mm interference per leg while snapping, 0.1 mm seated. Judgement: Works and can slide along the rim. The clip straddles the rim, so water can creep over it to the outer leg.
- **Journal - bearing clip** (running fit, open on top). Sizes: Ø10.0 in Ø10.5, opening 9.8. Clearance: 0.5 mm; snap 0.1 per side. Judgement: Axis sits 0.25 mm low, plus about 0.1 mm seat play: wheel axis at z -50.2.
- **Large gear - side post and its socket block** (collision). Sizes: gear |x| 34.9-41.9 against block from |x| 38 and post from |x| 41.1. Clearance: overlap 3.9 mm in x. Judgement: With the gear fitted the wheel axis must be at y 78 or more (mesh boolean: 105 mm3 overlap with the basin and 62 mm3 with the post at y 71, none at y 78). The bearing position drawn in the CAD (y 71) is therefore impossible with the gear.
- **Wheel Ø120 - basin** (free space). Sizes: axis 99.8 mm above the basin floor. Clearance: 40 mm under the wheel, about 33 mm from CD to side wall, end wall reached at axis y 127. Judgement: Room for a bigger wheel; nozzle exit is 176 mm above the axis.
- **Jet - wheel** (free jet). Sizes: jet Ø8 or 6 at x 0, y 37, between CDs 24.8 mm apart. Clearance: wheel axis can slide y 78 to 93 for a full hit. Judgement: Lever arm only 41-56 mm, that is 43-69 deg past the top. No overshot position is possible. In the photo the axis stands at y 91-95 (camera fit, +-5), so the jet just catches the edge.

## Assembly

**Frame:** CAD frame of the basin, mm. x across, y along, z up. Table at z -153, so height above table = z + 153. All kit exports share this frame but are drawn exploded.

**Shifts** from export position to assembled position:

- Basin: none.
- Reservoir: z +150 (post bottoms at z -80, post tops at z 160 touch the socket roofs).
- Posts: exported lying (x 80..95.7, y 0..240, z 0..5.8). Upright from z -80 to 160: front pair centred (+-39, -44) with the 15.7 side along x; side pair centred (+-44, +39) with the 15.7 side along y.
- Hose bracket: z +130, hooked on corner (-50, -50). Spigot axis at x -38.9, y -59.1, tip z 230.
- Nozzle 8 mm: y +37, z +165. Nozzle 6 mm: y +17, z +165. Axis x 0, y 37.
- Plug: y +37, z +175 (head touches the nozzle exit).
- Bearing clips: CAD shows the left one at y 60..82; mirror it for the right. Must slide to centre y 78 or more once the gear is on.

The reservoir (y -50..50) stands over the front 100 mm of the 240 mm basin, not over the wheel. Its outer faces are flush with the basin on three sides (x +-50, y -50); only its rear edge is above open basin.

**Heights** above table (z in brackets):

- basin floor 3 (-150); socket bottom 73 (-80); basin rim 93 (-60)
- wheel axis 102.8 (-50.2), 9.8 mm above the rim; Ø120 wheel from 42.8 (-110.2) to 162.8 (9.8); large gear bottom 72.8 (-80.2)
- nozzle exit 279 (126); reservoir underside 293 (140); reservoir floor 303 (150); reservoir rim 393 (240)
- hose bracket channel axis 397 (244); bracket top 403 (250) = overall height

Nozzle exit is 176 mm above the wheel axis and 116 mm above the top of a 120 mm wheel.

Overall envelope about 114 (shaft ends) x 255 (bracket to rear wall) x 403 mm.

**Check:** posts, bracket and (with the right thread phase) nozzle assemble without mesh overlap. A camera fit of the bench photo reproduces the corners with mostly 1-5 px error (up to 8 px, at about 3.3 px/mm), so the assembled heights are confirmed.

## How it works

**How it works:** the pump lifts water through the hose and the 6 mm bracket channel into the reservoir. It leaves through the nozzle as a free vertical jet at x 0, y 37, hits the wheel between the two CDs and falls back into the basin.

**Nozzle flow.** Discharge coefficient Cd 0.80, an estimate for a short square-edged tube of L/D 2.5-3.3 (my loss calculation gives 0.77-0.83; +-0.05 changes flow by 6 %). Head H = water depth + 24 mm. Rule: Q [L/h] = 0.317 x d^2 x sqrt(H), d and H in mm.

- Full, 90 mm deep, H 114 mm, exit 1.20 m/s: 8 mm bore 217 L/h (3.61 L/min); 6 mm bore 122 L/h (2.03 L/min)
- Half, 45 mm, H 69 mm, 0.93 m/s: 168 L/h (2.81 L/min) and 95 L/h (1.58 L/min)
- Quarter, 22.5 mm, H 46.5 mm: 138 and 78 L/h
- A full reservoir runs empty in 18 s (8 mm) or 32 s (6 mm) without the pump.

**Jet on the wheel** (Ø120, axis y 78 to 93):

- lever arm 41 to 56 mm, hit point 43 to 69 deg past the top, z -6 to -29, i.e. 54 to 31 mm ABOVE the basin rim; free fall 132 to 155 mm
- speed at impact 2.0-2.1 m/s (full) or 1.9-2.0 (half). About two thirds of the jet energy comes from the free fall, so flow and drop height matter more than reservoir level.
- kinetic power, 8 mm: 121-134 mW full, 81-91 mW half. 6 mm: about 68-76 and 46-51 mW
- torque on a held wheel, 8 mm, full: 5.0-7.1 mNm; half 3.6-5.2 mNm

**Hydraulic power** from reservoir surface to wheel underside: 207 mW (8 mm, full), 140 (8 mm, half), 116 (6 mm, full), 79 (6 mm, half).

**Pump operating points** (estimate). Assumptions: static lift 0.364 m with 30 mm of water in the basin; bracket loss factor 2.4; 0.42 m of 9 mm hose; parabolic curves between listed maximum flow and head.

- 110 L/h / 0.7 m (typical at 5 V): delivers 68 L/h. The 8 mm nozzle never fills (depth 0), 6 mm holds 12 mm. Jet about 27-30 mW.
- 120 L/h / 1.1 m: 90 L/h. 8 mm: 0; 6 mm: 39 mm deep.
- 200 L/h / 1.5 m: 149 L/h. 8 mm: 30 mm deep, 69 mW; 6 mm: OVERFLOWS by 28 L/h.
- 240 L/h / 3.0 m: 201 L/h. 8 mm: 74 mm deep, 108 mW; 6 mm: OVERFLOWS by 79 L/h.
- The 6 mm bracket bore costs 0.26 m of 0.66 m total head at 149 L/h. A 9 mm bore would give 8-11 % more flow.

**Pump stronger than nozzle:** there is no overflow. The level rises to the plain rim and spills on whichever side is lowest. Any pump above 122 L/h does this with the 6 mm nozzle, above 217 L/h with the 8 mm. With the plug in, the 786 ml are full after 41 s at 68 L/h, 19 s at 149 L/h, 14 s at 201 L/h. Three of the four outer faces are flush with the basin, so spilled water runs down outside onto the 3 mm rim and the table, or down the posts into the blind sockets. When the pump stops, no back-siphon is possible, because the channel lies 1 mm above the rim.

### Water budget

- wheel starts to drag at 39.8 mm basin depth (874 ml in the basin)
- the large gear dips in at 69.8 mm (1.53 L at rest)
- basin brim 1.96 L, reservoir brim 0.79 L
- 1.0 L stands 46 mm deep at rest; 1.4 L 64 mm; 1.65 L 76 mm
- with 1.0-1.1 L the pump would run dry about when the plugged reservoir is full, so it could not spill much (assumes about 15 mm intake height)

**Tipping** (masses from slicing; wheel group 120 g, pump 80 g, hose 24 g estimated; footprint half-width 50 mm):

- reservoir full, basin empty: 1.24 kg, centre of mass 279 mm up, tips sideways at 10 deg, forwards at 13 deg; a side push of 1.5 N at the reservoir rim is enough
- reservoir full, 0.61 L in the basin: 2.07 kg, 180 mm up, 15 deg sideways, 24 deg forwards, 2.6 N
- all 1.4 L in the basin: 37 deg, 2.6 N
- dry bench: 18 deg, 0.6 N

**Posts** (E 2400 MPa, 25 % infill core, estimate): two posts work on the strong and two on the weak axis in each direction, about 8 N/mm sway stiffness. The socket play dominates: +-2.2 mm free movement of the reservoir. Buckling load about 97 N per post, no issue. Snapping a single post by hand over 200 mm takes about 50 N.

**Leakage risks:** 0.5 mm flange ring; loose hose spigot under up to about 0.26 m of head; loose plug; four post humps in the tank floor; walls with only two lines per side, so a leaking inner skin fills the hollow infill and comes out elsewhere.

**Splash:** impact is 31-54 mm above the rim with no guard. A drop leaving at 1 m/s and 45 deg from 50 mm above the rim lands about 140 mm away, while the CD is only 36 mm from the outer basin face.

### Water to motor or cable

- the motor sits 13.7 mm above the rim behind the wheel, on the side where the wheel moves upwards and throws water
- its opening goes straight through the mount without seal or drip edge; the gear carries water to the pinion once more than 1.53 L is in the basin
- water can creep along the shaft (ends 7 mm outside the wall) and over the rim under the clips
- the hose joint hangs 9.1 mm in front of the basin, so its drips fall on the table, near the cable

**Print time:** 26.8 h / 495 g for the whole kit: basin 11.02 h, reservoir 7.78, posts 3.08, plate with bracket, nozzles, plug and bearings 1.62, shafts 1.77, gears and motor mount 1.55. By feature: sparse infill 11.74 h (44 %), outer walls 5.09 (19 %), inner walls 3.02 (11 %), solid infill 2.38 (9 %), travel 2.07 (8 %), start-up 0.77, bridges 0.66, supports 0.22.

Causes, checked by my own test slices of the original bodies:

- basin, 0.08 mm: 11.1 h (matches the baseline). Same with 4 wall lines instead of infill 9.5 h. 0.20 mm: 6.15 h (6.70 h with 4 lines). 0.28 mm: 4.98 h
- reservoir 7.8 h, at 0.20 mm 4.1 h; four posts 3.2 h, at 0.20 mm 1.4 h
- filament profile: the black PLA+ is capped at 12 mm3/s, the PLA+ 2.0 profile at 22. Basin at 0.20 mm: 6.15 h against 5.21 h

So: the layer height nearly halves the time, then the 3 mm walls, the 10 mm floor and the flow cap decide.

Plain test trays with the same outlines, only solid lines, 0.20 mm, 22 mm3/s (wall/floor):

- basin: 0.87/1.0 mm 1.62 h, 91 g; 1.32/1.2 2.06 h, 130 g; 1.72/1.6 2.55 h, 170 g; 2.20/2.0 3.24 h, 209 g
- reservoir: 0.97 h, 51 g; 1.29 h, 74 g; 1.57 h, 97 g; 1.92 h, 120 g
- 1.72/1.6 at 0.28 mm: 2.21 h and 1.35 h. With the 12 mm3/s profile at 0.20 mm: 3.59 h and 2.15 h

## Weak points

- **No overflow: a pump stronger than the nozzle floods the table** (high). Plain rim in the STEP. Limit 122 L/h (6 mm) or 217 L/h (8 mm). A 200 L/h pump delivers about 149 L/h and spills 28 L/h with the 6 mm nozzle; with the plug the reservoir is full after 19 s. Outer faces are flush with the basin on three sides.
- **Tall, narrow and only plugged together** (high). 403 mm high on a 100 mm wide foot. With a full reservoir it tips at 10-15 deg or 1.5-2.6 N at the rim. The reservoir lifts off its posts without any lock.
- **Hose joint is insecure and hangs outside the basin** (high). Smooth taper Ø8-9 without ridge, 0-1 mm loose in a 9 mm hose, axis 9.1 mm in front of the basin wall, hook 10 mm deep without latch. If it slips, the pump sprays on the table and the cable.
- **Open splash zone next to an unprotected motor** (high). The jet hits 31-54 mm above the rim; no guard. The motor opening is 13.7 mm above the rim, open right through, on the up-going side of the wheel.
- **The jet can only reach the outer edge of the wheel** (high). The gear collides with side post and socket block below axis y 78, the jet is at y 37. Lever arm 41-56 mm, usable adjustment 15 mm. In the photo the axis is at y 91-95, almost missing the jet.
- **Very long print time** (high). 26.8 h; 44 % is gyroid infill squeezed into a 1.26 mm gap inside 3 mm walls at 0.08 mm layers.
- **Weak pumps cannot fill the reservoir** (medium). At 68-90 L/h the 8 mm nozzle runs partly empty and the 6 mm nozzle holds only 12-39 mm of water (estimate).
- **Reservoir floor is 10 mm thick only for the thread and sockets** (medium). 94 of 203 cm3 of plastic and 170 of 466 min print time.
- **Nozzle joint seals badly and is hard to turn** (medium). Contact ring 0.5 mm wide, no gasket, about one full turn of thread, smooth Ø18 x 2 mm flange.
- **60 deg thread needs fine layers** (medium). The flank steps out about 0.35 mm per 0.2 mm layer, about 80 % of a line width; 0.14 mm at 0.08.
- **Plug is only a loose pin** (medium). Ø7.85 in Ø8.0; must hold about 60 mN by friction; does not fit the 6 mm nozzle; only a 2 mm thick head to grip.
- **Fiddly tower assembly and wobble** (medium). Four posts in two orientations into four blind sockets at once, no chamfers, +-2.2 mm play at the reservoir.
- **Pump nest is tied to one pump and was probably not used** (medium). L-shaped space with a R6 hose pocket at x -14.4. In the photo the hose crosses the rim at about x +7 (camera fit, +-6 mm) and leans further right.
- **No fill marks although the water amount is critical** (medium). Above 874 ml in the basin the wheel drags; above 1.53 L at rest the gear carries water to the motor.
- **6 mm bracket bore throttles the pump** (low). 0.26 m of 0.66 m head at 149 L/h, 0.48 m of 0.90 m at 201 L/h (loss factor 2.4 estimated). Effect on flow 8-11 %.
- **Clips and shaft lead water out of the basin** (medium). Clip legs hang outside down to z -73, gap about 0.1-0.15 mm over the rim; shaft ends 7 mm outside the wall.
- **Hollow walls can fill with water** (medium). Two lines per side (0.87 mm), then open gyroid; one leaking seam wets the whole core and it never dries.
- **Awkward to empty, carry and store** (low). No spout or carry handle; the reservoir (100 mm) does not fit into the basin (94 mm inside). Black PLA in summer sun may soften (general material knowledge, not tested).

## Ideas

- **Built-in overflow back into the basin: a notch in the rear wall of the reservoir, or a standpipe leading down inside a post.** Benefit: Ends flooding with any pump and keeps the head constant for fair tests. Calculated: 200 L/h needs 8.5 mm over the crest of a 40 mm notch, or 8.9 mm over a 12 mm standpipe (capacity about 340 L/h). Risk: Costs 10-15 mm of usable depth; falling water adds splash near the wheel if not guided.
- **Match the water charge to the reservoir: MAX line at about 46 mm (1.0 L), or a reservoir that can hold the whole charge.** Benefit: Even with the plug in, the pump runs dry before the reservoir spills; wheel and gear stay clear of the water. Risk: Depends on the intake height of the real pump; a brushless pump should not run dry for long.
- **Walls made of whole lines without infill (about 1.3-1.7 mm), thin floor with local bosses, 0.20-0.28 mm layers, faster filament profile.** Benefit: Test trays: basin 2.1-2.6 h instead of 11 h, reservoir 1.3-1.6 h instead of 7.8 h. Risk: 1.7 mm walls bulge up to about 0.5 mm at 64 mm water depth (estimate), which changes clip fit and bearing distance; keep the rim stiff. Leak test needed.
- **Clip the hose itself over the rim so its open end hangs in the reservoir, instead of a printed channel.** Benefit: No joint, no pressure loss, no leak outside, tiny part. A position above the basin (rear corner) lets drips fall inside. Risk: Needs the hose diameter confirmed; the hose must be held firmly and must not kink.
- **Tower that locks: tapered or snap sockets with lead-in, all posts in one orientation, or two flat side frames instead of four posts; alternatively sawn installation pipe as seen on the workshop table.** Benefit: Assembly in seconds, no wobble, can be carried in one piece; pipe posts need almost no print time. Risk: Snap features in PLA tire; pipe diameters must be measured.
- **Clamp tab on the basin for the bar clamp visible on the workshop table, or outriggers.** Benefit: Solves tipping without a bigger basin. Risk: Extra step for the helpers; an outrigger is a trip and break point.
- **Move the outlet back by about 20-40 mm or make it adjustable, and take the side sockets out of the gear plane (|x| 34.9-41.9).** Benefit: Children can compare overshot and side-hit wheels; more lever arm choice. Risk: Shifts the reservoir load; the overhang needs a stiffer frame.
- **Nozzle with grip wings, quarter-turn or coarse 45 deg thread, rubber washer or O-ring; set of 5, 6, 7 and 8 mm bores.** Benefit: Tight, tool-free, printable at 0.2 mm. 7 mm suits a 149 L/h pump (69 mm water depth). Risk: Bought seals must be available; small parts can fall into the water.
- **Splash screens beside the wheel, motor outside behind a wall with drip nose and a slinger disc on the shaft, cable notch with drip loop.** Benefit: Dry table, motor and cable. Risk: Must not hide the wheel or block changing it quickly; consider open or clear screens.

## Still unknown

- Pump model, size, outlet, supply voltage and real flow. Everything about its fit and the operating points rests on marketplace listings and datasheets of common types. Please measure the pump and time how long it takes to fill 1 L at reservoir height.
- Hose size: 9/12 mm is inferred from the geometry (max Ø12 outside, R6 pocket) and the photo; not confirmed. Length about 0.35-0.42 m estimated.
- Whether the pump really is low voltage. The cable looks about 2.2-2.5 mm thick, which suggests it.
- Whether the pump nest was used; the photo suggests the pump stood further right.
- How much water was filled in, and whether the reservoir overflowed or the nozzle, plug or walls leaked in practice.
- Actual printed fits. All clearances are CAD values; real bores usually come out smaller, so the plug may well have held.
- Exact wheel position during use. The photo gives axis y 91-95 with about +-5 mm; the wheel was perhaps being adjusted.
- Motor type and body length, so how far it hangs outside and where its vents are.
- Real discharge coefficient of the printed nozzles (0.80 assumed) and loss factor of the bracket (2.4 assumed).
- Real stiffness and strength of the printed posts (E 2400 MPa assumed) and masses of wheel, motor, pump and hose (estimated).
- Meaning of a dark mark on the front wall in the photo at about x +13, z -75: hole, shadow or defect.
- Real print time and filament profile used at the time; the hours are slicer estimates at the stored project settings.
- How many benches are needed. That decides how much print time matters against sturdiness.
