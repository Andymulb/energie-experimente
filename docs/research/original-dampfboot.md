# Steam boat of 2025: measured

Hull, hidden Tesla valve, cap and bending jigs, measured from its files. The files of 2025 are not published, this page keeps what we learned from them.

**Do not build the hull described here.** Its plastic began to melt beside the flame. The boat to print is in [dampfboot](../../dampfboot/README.md).

## Parts

### Boot (hull with Tesla valve)

Floating hull. Open well with tea light and threaded post; the solid-looking block under the deck contains the water valve: 5 bow slots -> 5 Tesla channels in 3 layers -> collector -> post bore. Only a mesh exists (3MF), there is no STEP of this part.

Printing: Printed standing on the transom, bow up (print axis = -y), 142 mm high, 0.08 mm layers, 2 walls, 15 % grid, tree support, brim: 8.79 h, 69.1 g, 1770 layers. In this position the post lies horizontally: a tree support about 85 mm high stands in the well and touches the thread on its stern side. Mesh 3,573,636 triangles, 178.7 MB.

| What | Value | Measured with |
|---|---|---|
| Frame used below | y from bow (-) to stern (+), z up, x to port (right-handed). Origin = bow end of the middle channel, middle layer. All mm. | CAD coordinates of the exported mesh |
| Overall size | length 141.97 (y -58.47..83.50), beam 66.2 (x -33.12..33.09, widest at y 28), depth 31.41 (keel z -13.27 at y 31, rim z 18.144 everywhere) | mesh bounds |
| Volumes and areas | material 99.64 cm3; channel void 10.95 cm3 (+0.11 in the post top); envelope below deck 102.4 cm3, up to the rim 188.8 cm3; surface 454 cm2, of which 192.6 cm2 are channel walls | mesh integral; void from 0.2 mm voxels |
| Printed mass and centre of gravity | 66.6 g without brim and support (slicer total 69.1 g, support 2.0 g); CG x ~0, y 28.9, z 0.94 | summed from every extrusion in plate_1.gcode, density 1.21 |
| Walls, deck, transom | sides, stem and transom 2.0 normal to the surface. Deck z 6.5, sharp inner corner, well 11.64 deep. Transom flat and vertical, y 81.5..83.5. PLA between deck and top channel 2.5, under the tea light recess only 1.5 | plane sections |
| Snap bead inside the transom | round bead r 1.500, centre y 82.618 z 17.144, stands 0.382 proud of the inner face y 81.5, between z 16.144 and 18.144, runs across the whole transom (\|x\| < 28.1) | circle fit, error 0.0002 |
| Stem | straight, 60 deg to the horizontal from (y -58.47, z 18.14) to (-46.5, -2.6); forefoot radius ~4; stem edges rounded r 4.0 outside, r 2.0 inside; inner stem line (-56.17, 18.14) to (-49.44, 6.5) | section x=0 and circle fits in plan |
| Bottom, chine, sides | V bottom, deadrise 10.0 deg at the transom, 10.2 amidships, 9.6-9.8 at y -20..-30, 11.6 at y -40. Chine rounded r 4.0. Sides are arcs, radius 82-87 for y -20..83.5, 89-113 for y -25..-40 | line and circle fits per station |
| Loft table: y: keel z / sharp chine (x,z) before the r 4 fillet / rim half beam x at z 18.14 | -40: -5.73/(6.76,-4.34)/13.77; -35: -7.03/(10.25,-5.18)/16.82; -30: -8.14/(13.30,-5.84)/19.71; -25: -9.09/(15.86,-6.39)/22.43; -20: -9.89/(18.05,-6.83)/24.91; -15: -10.58/(19.91,-7.18)/27.08; -10: -11.18/(21.49,-7.50)/28.89; 0: -12.13/(24.05,-7.93)/31.31; 10: -12.79/(25.83,-8.20)/32.47; 20: -13.15/(26.94,-8.32)/33.01; 30: -13.27/(27.48,-8.30)/33.09; 40: -13.14/(27.46,-8.19)/32.87; 50: -12.84/(27.02,-7.99)/32.41; 60: -12.40/(26.22,-7.69)/31.79; 70: -11.85/(25.18,-7.34)/31.06; 80: -11.22/(24.00,-6.98)/30.28; 83.5: -11.00/(23.59,-6.84)/30.00 | intersection of fitted bottom line and side arc |
| Station y -58 | outer (0,17.32)(0.90,17.53)(1.75,18.14); solid | exact plane section, half outline (x,z), reduced with 0.04 tolerance; same for all stations |
| Station y -55 | outer (0,12.12)(1.22,12.45)(2.39,13.61)(3.09,14.93)(4.24,18.14) \| inner (0,16.1)(1.76,18.14) | plane section |
| Station y -50 | outer (0,3.46)(0.83,3.55)(1.61,3.95)(2.41,4.77)(3.00,5.73)(4.09,8.29)(5.38,11.69)(7.46,18.14) \| inner (1.18,8)(2.16,10)(2.92,12)(3.66,14)(4.33,16)(5.00,18.14) | plane section |
| Station y -45 | outer (0,-4.13)(1.36,-3.82)(2.13,-3.48)(3.01,-2.78)(3.62,-1.90)(5.67,2.70)(7.56,7.72)(8.41,10.28)(9.60,14.20)(10.65,18.14) \| inner (4.53,6.5)(5.79,10)(7.05,14)(8.22,18.14) | plane section |
| Station y -40 | outer (0,-5.72)(4.30,-4.85)(5.76,-4.33)(6.87,-3.45)(7.85,-1.63)(8.85,0.87)(9.78,3.43)(10.64,6.07)(12.12,11.21)(13.77,18.14) \| inner (8.24,6.5)(9.31,10)(10.39,14)(11.37,18.14) | plane section |
| Station y -30 | outer (0,-8.14)(11.12,-6.21)(12.49,-5.63)(13.49,-4.73)(14.90,-1.59)(15.86,1.15)(16.72,4.01)(17.46,6.81)(18.43,11.09)(19.71,18.14) \| inner (14.99,6.5)(15.82,10)(16.65,14)(17.40,18.14) | plane section, slot notch removed |
| Station y -20 | outer (0,-9.89)(15.86,-7.20)(17.16,-6.70)(18.16,-5.88)(19.84,-2.46)(21.40,1.88)(22.27,4.84)(23.28,8.92)(23.97,12.30)(24.91,18.14) \| inner (20.45,6.5)(21.26,10)(22.02,14)(22.67,18.14) | plane section, slot notches removed |
| Station y -10 | outer (0,-11.19)(19.37,-7.86)(20.99,-7.16)(22.24,-5.70)(23.97,-1.72)(25.10,1.40)(26.05,4.44)(27.26,9.08)(27.92,12.14)(28.89,18.14) \| inner (24.46,6.5)(25.32,10)(26.12,14)(26.77,18.14) | plane section |
| Station y 0 | outer (0,-12.14)(21.98,-8.29)(23.98,-7.25)(24.88,-6.01)(26.02,-3.27)(27.10,-0.39)(28.55,4.21)(29.38,7.37)(30.09,10.51)(30.85,14.71)(31.31,18.14) \| inner (27.06,6.5)(27.90,10)(28.68,14)(29.27,18.14) | plane section |
| Station y 10 | outer (0,-12.79)(23.71,-8.58)(25.29,-7.90)(26.51,-6.52)(27.34,-4.50)(28.70,-0.58)(30.07,4.10)(30.84,7.28)(31.66,11.46)(32.19,15.14)(32.47,18.14) \| inner (28.60,6.5)(29.34,10)(30.02,14)(30.46,18.14) | plane section |
| Station y 20 | outer (0,-13.16)(24.87,-8.69)(26.42,-8.01)(27.64,-6.59)(28.38,-4.61)(29.66,-0.63)(30.92,4.07)(31.67,7.49)(32.45,12.01)(33.01,18.14) \| inner (29.42,6.5)(30.10,10)(30.68,14)(31.00,18.14) | plane section |
| Station y 30 | outer (0,-13.27)(25.39,-8.68)(26.88,-8.02)(28.06,-6.68)(28.66,-5.16)(30.03,-0.64)(31.13,3.70)(31.88,7.28)(32.54,11.38)(33.09,18.14) \| inner (29.69,6.5)(30.32,10)(30.84,14)(31.10,18.14) | plane section |
| Station y 40 | outer (0,-13.15)(25.34,-8.58)(26.94,-7.86)(28.21,-6.24)(29.08,-3.56)(29.94,-0.54)(30.72,2.56)(31.42,5.74)(31.99,8.94)(32.44,12.08)(32.87,18.14) \| inner (29.53,6.5)(30.14,10)(30.63,14)(30.87,18.14) | plane section |
| Station y 50 | outer (0,-12.83)(24.90,-8.36)(26.38,-7.72)(27.53,-6.48)(27.96,-5.46)(29.47,-0.40)(30.61,4.28)(31.51,9.00)(32.27,15.20)(32.41,18.14) \| inner (29.03,6.5)(29.63,10)(30.14,14)(30.41,18.14) | plane section |
| Station y 60 | outer (0,-12.39)(24.14,-8.06)(25.67,-7.36)(26.79,-6.08)(27.36,-4.60)(28.71,-0.20)(29.87,4.42)(30.81,9.10)(31.61,15.24)(31.79,18.14) \| inner (28.29,6.5)(28.91,10)(29.47,14)(29.78,18.14) | plane section |
| Station y 70 | outer (0,-11.85)(23.07,-7.72)(24.61,-7.04)(25.73,-5.80)(26.35,-4.30)(27.75,0.02)(28.97,4.58)(29.79,8.32)(30.75,14.46)(31.06,18.14) \| inner (27.36,6.5)(28.05,10)(28.67,14)(29.06,18.14) | plane section |
| Station y 80 | outer (0,-11.22)(21.99,-7.33)(23.93,-6.27)(24.69,-5.23)(25.49,-3.21)(26.63,0.11)(27.97,4.75)(28.89,8.69)(29.92,14.71)(30.28,18.14) \| inner (26.34,6.5)(27.10,10)(27.79,14)(28.27,18.14) | plane section |
| Station y 83.5 (transom) | outer (0,-11.00)(21.49,-7.21)(23.50,-6.15)(24.27,-5.11)(25.31,-2.51)(26.76,1.81)(27.61,4.81)(28.36,7.85)(29.25,12.35)(29.69,15.31)(30.00,18.14) | plane section at y 83.45 |
| Channel network, topology | 6 openings: 5 bow slots and the post bore. 5 separate channels at x0 = -16, -8, 0, 8, 16, each with 24 loops in series (8 per layer), 120 loops in total. One more closed ring comes from the two risers. Everything is connected, no dead end, no constriction: bore 2.00 all along | 0.2 mm voxels, skeleton graph (cycle rank 121); surface genus 126 = 120 + 1 + 5 agrees; perpendicular mesh sections 3.14 mm2 |
| Order of the path from the bow | slot -> bottom layer z -3 towards the stern -> tight U bend -> middle layer z 0 towards the bow -> tight U bend -> top layer z +3 towards the stern -> wide U bend -> branch at z -6 -> collector z -7.24 towards the bow -> two risers -> post bore. About 350-360 mm per channel up to the riser split (estimate from the pieces) | skeleton path and sections |
| Tesla module, exact recipe | bore 2.0. Zigzag legs 10.000 long at +/-18.435 deg to y (atan 1/3), so 9.487 in y and 3.162 in x per leg, 8 legs per layer from apex (x0, 75.895) to (x0, 0). At every apex a branch runs straight on for 7.000, turns 180 deg at centre-line r 2.000 (inner r 1, outer r 3) and runs 1.667 back into the next leg, hitting it 6.667 after the apex at 143.1 deg against the flow. Loop path 14.95 against 6.67 on the direct leg | line and arc fits; rebuilding a layer from these numbers differs from the mesh section by 0.03 mm2 of 332 mm2 |
| Pattern per layer | bottom (z -3) and top (z +3) identical: first leg from the stern apex goes to x0-3.162, first loop lies on the +x side. Middle layer = same pattern turned 180 deg about (x0, 37.95). Pattern width 9.8, channel pitch 8.0, so neighbours interlock | same comparison for all three layers |
| U bends | two tight ones r 1.5 (z -3 to 0 at the stern, axis to y 76.8; z 0 to +3 at the bow, axis to y -0.9), one wide r 4.5 at the stern (z +3 to -6, axis to y 80.26). They leave in the direction of the loop branch (18.4 deg to y); the wide one ends parallel to y | sections and centre-line points |
| Easy direction | bow -> post -> tube -> stern (suction through the bow) is easy. Post -> bow is hard: the flow then meets every pointed junction first and shoots straight into the loop. All 24 loops of a channel point the same way | loop orientation in all layers, confirmed by flow simulation |
| Intake runs | bore 2.0, identical for x0 = -16,-8,0,8,16. Axis points (dx,y,z): (0,0,-3)(0.27,-1,-3)(0.51,-3,-3)(0.49,-5,-3.23)(0.43,-7,-3.93)(0.34,-9,-4.99)(0.24,-11,-6.20)(0.14,-13,-7.40)(0.06,-15,-8.35)(0,-18.2,-9), then horizontal towards the bow at z -9. Steepest slope 31.8 deg. Closed length 20.4 middle, 15.2 at +/-8, 12.9 at +/-16 | centroids of station sections |
| Bow slots (openings in the bottom skin) | middle x 0: y -30.55..-19.20, 11.4 x 2.0, 18.0 mm2, skin z -8.04..-10.0. x +/-8: y -23.3..-14.6, 8.7 x 2.0, 13.9 mm2, z -8.0..-9.3. x +/-16: y -16.15..-12.35, 3.85 x 2.0, 6.0 mm2, z -7.7..-8.25. Total 57.7 mm2. Skin normal points down (0.98) and 7-10 deg forward; the bores themselves point forward to the bow, so the slots are long grazing cuts with feather edges | column casting from below at 0.05 mm |
| Collector | 5 branches at z -6, bore 2.0 for y 78..71, x0 as the channels; then they widen and converge. Axis \|x\| of outer/inner branch: y 70 15.87/7.93, y 66 14.98/7.44, y 62 12.85/6.33, y 58 9.72/4.82, y 55 7.18/3.61; middle bore 2.3 at y 66, 2.6 at 62, 2.9 at 58, 3.2 at 55. Merge at y 55-45. Single bore 4.47 (15.71 mm2 = 5 channels) from y 42 to 12, axis x 0, z -7.24 | station sections |
| Risers to the post | split at y 10..4 into two bores 3.16 (7.85 mm2 each), run at z -7 to y -2, bend up with r 4.0, vertical at (x -3.5, y -6) and (4.5, -6) between the intake runs, lean together and join at z ~1.4, narrow to bore 4.47 at z 6 | station and horizontal sections |
| Threaded post | axis x 0, y -6. Neck dia 8.0 z 6.5..7.0, thread z 7.0..12.5: M10x1.5 right-hand, major 10.00, root 8.21, 60 deg flanks, crest flat 0.19, 45 deg chamfers to dia 8 at both ends. Bore 4.472, open at the top at z 12.5. Wall under the thread root 1.87 | profile read from the axial section; crest height rises counter-clockwise |
| Tea light recess | dia 39.0, depth 1.0 (floor z 5.5), centre x 0, y 24.5 | circle fit r 19.498 |
| Thinnest walls | 1.0 between layers and between collector and bottom layer; 0.99 between neighbouring channels in a layer; collector to bottom skin ~3.4; wide U bend to transom face 2.24; outer loops to side skin 4.0-5.7; feather edges at junctions and slots | polygon distances in sections |

### Aufsatz (cap)

Screws onto the post, takes the vertical front end of the brass tube.

Printing: Printed thread side up. Together with the clip 0.47 h, 3.9 g; about 7.6 min of that is machine start.

| What | Value | Measured with |
|---|---|---|
| Body | cylinder dia 16.2, height 15.8, volume 2.53 cm3, no grip surface | mesh |
| Internal thread | M10x1.5 right-hand with 0.3 clearance: minor 8.70, root 10.41, z 0..5.3 from the open end; entry chamfer 45 deg from dia 10.6 to 8.7 (0.95 deep); relief dia 10.6 z 5.3..5.8; shoulder at z 5.8 | axial section |
| Tube bore | dia 6.20 through, z 5.8..15.8, 10.0 long, for a 6 mm tube | axial section |
| Printed mass | 2.04 g | G-code sum |

### Halterung (stern clip)

Pushed over the transom from above, holds the tube vertically 5.3 mm behind the transom.

Printing: Printed upside down (slot opening up) with brim.

| What | Value | Measured with |
|---|---|---|
| Body | 14.65 (along the boat) x 14.0 (across) x 11.06 high, 1.71 cm3, 1.38 g printed | mesh, G-code |
| Slot, own frame x aft / z up | x 0..2.10, open downwards, 7.06 deep, top at z 1.281; inner leg 5.0 thick, outer leg 2.0 at the thinnest point next to the tube seat | section |
| Snap groove | in the inner leg, r 1.70, centre x 1.118 z 0, 0.582 deep | section and fit |
| Tube seat | vertical dia 6.40, centre x 7.30, open aft, mouth 5.80 wide, lips 4.1 thick, side walls 3.8 | circle fit r 3.200 |

### Biegehilfe Links / Rechts (bending jigs)

Mirrored formers for bending the 6 mm tube by hand.

Printing: 50 % infill, 1.39 h and 28.4 g for the pair. No feature for screws or clamps; a screw clamp is visible in the workshop photo.

| What | Value | Measured with |
|---|---|---|
| Base | 30.0 x 29.2 x 15.0 | mesh |
| Pin | dia 15.0, 20.0 high (z 15..35), flush with the front edge and with one side edge. Left pin axis x 25, right pin axis x 0 in the shared frame | circle fit r 7.499 |
| Fence and tube channel | fence 8.0 thick, 8.0 high (z 15..23), inner face y 13.7; gap to the pin 6.2 for the 6 mm tube | section |
| Bend | inside radius 7.5, centre-line radius 10.5 = 1.75 x tube diameter | computed |
| Mass | 18.6 cm3 and 14.05 g each | mesh, G-code |

## Where parts meet

- **Aufsatz - post (thread)** (screw M10x1.5 right-hand). Sizes: outside 10.00 / 8.21, inside 10.41 / 8.70, about 3 turns engaged. Clearance: 0.32 on diameter at the flanks, 0.19 axial play. Judgement: Clearance is fine for PLA, but nothing seals: no gasket, no cone. The post thread is printed lying down with support on one side, so expect a rough, slightly oval thread.
- **Aufsatz shoulder - post top** (flat face contact). Sizes: contact ring dia 6.2..8.0, 0.9 wide; the cap rim then sits 0.2 above the deck (z 6.7). Clearance: 0. Judgement: The only sealing face, PLA on PLA with layer lines, less than 1 mm wide. Will leak air on the suction stroke.
- **Aufsatz - brass tube** (slide fit). Sizes: bore 6.20 x 10 long, tube 6.0. Clearance: 0.20 on diameter in CAD, printed holes usually come out smaller. Judgement: Loose to snug, not tight. Computed leak through a 0.1 mm ring gap at 2 kPa: about 0.3 ml/s cold water (estimate), and far more if air is sucked in. Needs sealant, O-ring or hose.
- **Brass tube end - post top** (butt). Sizes: tube 6.0/5.0 on post bore 4.47. Clearance: 0. Judgement: Tube stands on the PLA edge around the bore. Hot metal in direct contact with PLA.
- **Halterung slot - transom** (snap over the rim). Sizes: slot 2.10, transom 2.00, bead 0.382 proud (total 2.38). Clearance: 0.10 on the wall; slot must open 0.28 to pass the bead; groove r 1.7 on bead r 1.5; 0.28 air above the rim. Judgement: Too stiff to snap: 5 mm thick leg, only 7 mm long. Estimated opening force 100 N (15 % infill) to 350 N (solid). Can be pushed anywhere along the transom.
- **Halterung seat - brass tube** (side snap). Sizes: seat 6.40, mouth 5.80, tube 6.0. Clearance: 0.40 in the seat, 0.20 interference in the mouth. Judgement: Tube rattles in the seat but is hard to press through the stiff lips.
- **Tea light - recess** (loose locating recess). Sizes: 39.0 x 1.0 deep, cup about 37.5-38 (typical size, not measured). Clearance: about 1 to 1.5 on diameter. Judgement: Locates but does not hold: at 1 mm depth the light slides out when the boat is tipped. Full contact of cup and PLA.
- **Tea light cup - Aufsatz** (free gap). Sizes: cup edge y 5.5, cap edge y 2.1. Clearance: 3.4. Judgement: Too close for PLA next to a hot metal cup.
- **Biegehilfe - brass tube** (bending channel). Sizes: gap 6.2, pin 15.0. Clearance: 0.2. Judgement: Guide fits. Radius is very tight for a 0.5 mm wall.

## Assembly

Shared frame = hull frame (y aft, z up, x to port).

- Hull: rim z 18.144, deck z 6.5, keel z -13.27, inner transom face y 81.5, outer y 83.5.
- Aufsatz: axis vertical at x 0, y -6. Own z 0 goes to hull z 6.7 when its shoulder sits on the post top (z 12.5). Top at z 22.5, i.e. 4.4 above the rim. Tube axis = post axis.
- Tea light: centre x 0, y 24.5, floor z 5.5. 30.5 from the post axis, 57 from the transom.
- Halterung: own x + 81.5 = hull y, own z + 17.144 = hull z (bead in groove), own y runs across the boat and is free. Then y 76.5..91.15, z 11.36..22.42. Tube axis vertical at y 88.8, 5.3 behind the transom, 2.3 air between tube and transom.
- Brass tube: vertical at both ends. It therefore needs a 90 deg bend above the cap, one above the clip and one below the clip so that it blows aft. With r 10.5 the horizontal part cannot be lower than z 33 (cap top 22.5 + 10.5).
- Tube path I assumed for all calculations: horizontal run at z 36, racetrack coil with 25 between the bend centres above the tea light, outlet at z -8 pointing aft. No turn = 169 mm, one turn 285 mm, two turns 401 mm. So 'about 400 mm' matches two turns.
- Jigs: in CAD the right jig has its pin at (0,0), the left one at (25,0), 10 mm gap between the blocks. Reading (inferred, not documented): tube lies along both fences behind the pins and is wound around both pins, layer on layer, to a racetrack coil 52 x 27 outside; one turn takes 116 mm, the pin height is enough for 3 layers. Each jig alone makes left-hand or right-hand 90 deg bends.

## How it works

Pop-pop principle: steam in the coil pushes water out at both tube ends, then condenses and sucks water back. The Tesla valve in the front branch is meant to let water in at the bow easily and to block it on the way out. Its orientation is correct for forward travel.

**Hydrostatics** (0.2 mm voxel envelope, dry well, fresh water)

Masses: hull 66.6, water in channels 11.1, cap 2.0, clip 1.4, tea light 14 (assumed CG z 12), brass tube 401 mm 6x0.5 29.5 (density 8.5), water in it 7.9. Total 132.4 g. Each 100 mm of filled tube weighs 9.3 g.

Complete boat, coil centre line z 36:

- displacement 132.7 cm3, draught from keel 23.9 amidships, trim 4.35 deg stern down
- waterline z 4.4 at y -55, 8.1 at the post, 10.7 at y 28, 14.9 at the transom
- freeboard: bow 13.9, amidships 7.5, transom only 3.3
- the outside water stands 3.9 above the deck at the tea light and 8.2 at the transom
- KG z 10.8, KB z 0.85, BM 15.6, GM 5.6 mm. Coil at z 41: GM 4.3, transom freeboard 2.9
- bow slots lie 15-16 mm below the waterline, post top 4.4 above it

20 g on the rim amidships: the complete boat has no equilibrium, it capsizes. The largest weight on the rim before water comes over the transom corner is about 2 g. Without tube (hull, channel water, cap, clip, tea light): 12 g. Empty dry hull: 17 g; at 20 g it heels 27.7 deg with the rim 2.2 mm under water.

Coil sideways: CG of the tube 2 mm off centre gives 5.6 deg and 0.3 mm freeboard, 3 mm swamps it, 6.1 mm (a flat coil beside the centre line) capsizes it.

Variants, GM / transom freeboard: tube 285 mm 8.0/4.8; tube 4x0.5, 400 mm 8.6/6.6; same shape with 40 g hull without channels and the 6 mm tube 400 mm 2.5/10.1; 40 g hull and tube 4x0.5, 285 mm 9.9/14.6. A lighter hull alone raises freeboard but halves GM, because the coil sits high. Tube mass and height must come down too.

### Hydraulics

I simulated two loops of the measured channel (own 3D lattice Boltzmann solver, 20 cells per bore; test on a straight bore: flow 1.4 % low at Re 100, 4.5 % low at Re 600). Loss factor K per loop, based on the mean speed in the 2 mm bore, hard/easy: Re 50 5.4/4.8; 100 4.0/2.75; 200 4.1/1.76; 300 4.25/1.42; 400 4.2/1.26; 600 4.05/1.09; 800 3.98/1.02; 1000 3.95/0.98; 1300 3.93/0.93. A finer grid (30 cells) at Re 600 gave 3.82/1.09, so hard values are about 6 % high. Loop diodicity is 1.1 at Re 50, 2.3 at 200, about 3.5 at 600. In the hard direction 75-80 % of the water goes through the loops, in the easy direction under 5 % from Re 400 on. Published tests on the original planar Tesla shape show the effect starting at Re ~200 and about 2 at Re 500 (https://www.nature.com/articles/s41467-021-23009-y); this round, sharper shape comes out higher in my steady model.

Whole valve (loops with the 6 % correction, plus bends, collector, risers, entry and exit by handbook factors) against 400 mm brass tube, bore 5.0, in kPa:

- 20 C, 2 ml/s (Re channel 254): hard 0.91, easy 0.44, tube 0.10
- 20 C, 5 ml/s (Re 634): hard 5.2, easy 1.9, tube 0.37
- 20 C, 10 ml/s (Re 1268): hard 20, easy 6.6, tube 1.15
- 60 C, 2 / 5 / 10 ml/s (Re 537 / 1343 / 2686): hard 0.84 / 5.0 / 20, easy 0.32 / 1.6 / 5.9, tube 0.06 / 0.28 / 0.89

So the valve costs 4-7 times the whole brass tube in the easy direction and 9-22 times in the hard one. The loops cause 85-90 % of the hard loss. Total diodicity is 2.1-3.4. Uncertainty about +/-15 %; the last case is beyond the simulated range.

Water inertia of the valve 2.0e7 kg/m4, equal to 400 mm of the tube. ESTIMATE of a cycle at 7 Hz (generic value, https://en.wikipedia.org/wiki/Pop_pop_boat) and 5 ml/s peak, simple two-branch model: 19 % of a stroke leaves at the bow, 29 % is sucked in there, net bow-to-stern flow 10 % of a stroke or about 10 ml/min. The valve works, but it mainly throttles the front branch. Propulsion still comes from the single stern jet.

### Heat

Cup stands directly on PLA, 1.5 mm above water channels (some cooling when filled). Cup to cap wall 3.4, cup to well sides 10.6 at deck level, flame axis to cap 22, to rim sides 31. Assumed coil: underside z 33, about 12 above a 15 mm tea light and 10.5 above the cap top. Only about 27 mm of tube lies between flame zone and cap, about 60 mm to the clip. ESTIMATE: if the coil runs dry at 200 C the tube reaches about 135 C at the cap (fin model, h 15 W/m2K); when wet, hot water pulses past the cap. Standard PLA softens at 55-60 C (HDT 57 C, https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf). A non-scientific source gives over 65 C for the cup bottom late in the burn. Cap, post and recess are therefore at or above the limit.

### Why 3.6 million triangles

98.8 % (3,532,332) sit on the channel walls, 74 % on the 120 loops alone. The export used about 268 facets around a 2 mm bore (1.3 deg, 0.023 mm each). The whole outer hull and deck need 12,654 triangles, the post 30,596.

### Why 8.8 hours

0.08 mm layers on a 142 mm high standing part = 1770 layers. In the channel zone (y 74..4) a layer takes 26.5 s because of 16-35 small separate holes and about 72 path starts; at the bow without channels 4-8 s with 2-3 starts. 75,000 retract/hop/restart cycles in total; 84 % of the path starts, 38 % of the extruded length and 24 g of the 66.6 g lie within 1 mm of a channel. Travel is 28 % of the time, outer walls 23 %, inner walls 17 %, sparse infill 11 %, gap fill 10 %. ESTIMATE, not sliced: channels cost about 5.4 h; without them about 3.4 h at 0.08 mm and about 1.4 h at 0.2 mm.

Whole kit as sliced: 10.65 h, 101 g.

## Weak points

- **The loaded boat floats too deep and is barely stable** (high). 132 g total, transom freeboard 3.3 mm, trim 4.35 deg, GM 5.6 mm; about 2 g on the rim brings water over the transom, 20 g capsizes it; a coil 3 mm off centre swamps it (computed, 400 mm tube 6x0.5, coil at z 36).
- **Almost no reserve when swamped** (high). Material volume of hull, cap, clip and tube about 107 cm3 against 99.5 g mass without tea light and channel water: 7 g reserve, and only while the infill stays dry.
- **PLA parts sit at the heat source** (high). Tea light in full contact with PLA (1.5 mm floor), cap 3.4 mm from the cup, hot tube clamped in PLA cap and standing on the PLA post; PLA softens at 55-60 C.
- **Steam/water circuit has no seal** (high). Tube bore clearance 0.2, thread clearance 0.32, only a 0.9 mm wide PLA-on-PLA ring; air drawn in on the suction stroke stops a pop-pop engine. A TPU filament is loaded in the project but no part uses it.
- **Print time and mass are spent on the valve** (high). 8.79 h and 69 g per hull; about 5.4 h (estimate), 24 g of PLA and 11 g of water belong to the channels.
- **Valve throttles the front branch in both directions** (medium). At 5 ml/s 1.9 kPa easy and 5.2 kPa hard against 0.37 kPa for the whole tube; estimated net gain only about 10 % of each stroke.
- **Hard to fill and vent** (medium). 11 ml spread over 120 parallel loops of 2 mm bore; a trapped bubble needs about 140 Pa to move but its buoyancy gives only about 20 Pa (estimate). The coil top lies about 28 mm above the waterline, so the system does not fill by itself. Channels cannot be inspected or cleaned.
- **Clip cannot be snapped on by a child** (medium). 0.28 mm interference on a 5 mm thick, 7 mm long leg: 100-350 N (estimate); tube mouth 5.8 for a 6.0 tube with stiff lips.
- **Bend radius of the jigs is too tight for hand bending** (medium). Centre-line radius 10.5 = 1.75 x D at D/t 12. Generic guides name about 4 x D without mandrel and treat below 2 x D as special tooling; kinking or flattening likely unless the tube is annealed and filled.
- **Post thread is printed lying, on support** (medium). Print axis is -y, post axis is horizontal; support reaches y -1.7 and touches z 7..13.3, i.e. the full thread height.
- **Tea light is not held** (medium). Recess 1.0 mm deep, no rim or clip.
- **Well collects water below the outside level and has no drain** (medium). Deck z 6.5, outside water z 10.7 amidships and 14.9 at the transom.
- **Mesh is absurdly fine** (low). 3.57 million triangles, 179 MB STL, 0.023 mm facets on a 2 mm bore.
- **Jigs are heavy for their job and cannot be fixed** (low). 28.4 g and 1.39 h for the pair, no holes or clamping lugs.

## Ideas

- **Hull as an open thin shell instead of an infilled block with channels.** Benefit: Removes 24 g PLA, 11 g water and most of the 8.8 h; a 40 g hull has 10 mm transom freeboard with the old tube. Risk: GM falls to 2.5 mm if the 6 mm tube and high coil stay; needs a lighter or lower tube or more beam.
- **Shorter or thinner tube, e.g. one turn (285 mm) and/or 4 x 0.5 mm.** Benefit: Computed GM 8.0 (one turn, 6 mm) or 9.9 with 40 g hull and 4 mm tube, freeboard up to 14.6 mm. Risk: Smaller steam volume and more friction; thrust must be tested.
- **Far fewer loops with a larger bore, e.g. 3 channels x 4 loops at 3 mm.** Benefit: By the measured K values the loop loss at 5 ml/s drops to roughly a tenth while each loop keeps its diode effect; far fewer small print paths; fewer air pockets. Risk: Scaling estimate only; total diodicity falls because entry, bends and tube weigh more.
- **Make the valve a separate flat plate or cartridge, or leave it out and lead both tube ends to the stern.** Benefit: Children can see the valve; hull becomes simple. Two stern jets would push instead of one. Risk: Extra joint to seal, or loss of the Tesla demonstration.
- **Silicone hose piece or O-ring between tube and hull instead of threaded PLA cap.** Benefit: Airtight, tolerates heat, seconds to assemble, no thread to print. Risk: One bought item per boat; hose must grip a smooth tube.
- **Keep metal and flame off the PLA: air gap or thin metal/cork disc under the tea light, more distance to the front joint.** Benefit: Removes the softening risk at 55-60 C. Risk: Raises the centre of gravity by the thickness of the gap; use a higher-temperature filament only if really needed.
- **Deck at or above the loaded waterline, with drain openings, and a deeper seat for the light.** Benefit: Splash water runs out, light stays put. Risk: Higher centre of gravity.
- **Clip with a thin springing tongue and 0.2-0.3 clearance, tube held by a slot from above.** Benefit: Fits by hand, prints flat without support. Risk: Tongue can break if layers run across it.
- **One bending jig with both pins, radius 12 or more, clamping edge and length stop.** Benefit: Fewer parts, less kinking, repeatable coils. Risk: Larger coil needs more tube and more height or length over the flame.

## Still unknown

- Whether the boat ever ran, how long, and how fast. No photo or note of it was in the files.
- Real tube: length, wall, number of turns, coil shape and height, whether the coil lies flat or stands. 6 x 0.5 mm, 400 mm and two turns at z 36 are assumed. All stability numbers depend on it.
- How the joints were sealed in practice (glue, silicone, tape) and how the system was filled with water.
- How the jigs were really held and used; the pair layout is inferred from the CAD positions.
- Real channel bore after printing. CAD says 2.00; printed holes are usually 0.1-0.2 smaller, which would raise friction by up to about 50 % in the slow, laminar range.
- Real temperatures at cup, cap and post. My figures are estimates; no reliable measured cup temperature was found.
- Flow numbers are steady-state. At about 7 Hz the flow in a 2 mm bore is not quasi-steady (Womersley number about 7), so real losses are higher and the diode effect may differ.
- Whether infill cavities take up water over an afternoon.
- Print time without channels is estimated from layer times, not sliced. The whole kit at 0.20 mm layers was sliced: 4.58 h (see [print-rules](print-rules.md)).
- Exact CAD construction of the hull (loft guides) is not recoverable from the mesh; station polylines are accurate to about 0.04 mm, forefoot radius only to about 0.4 mm.
- Tea light mass 14 g is assumed; cup diameter 38 and height 15 are typical values, not measured.
