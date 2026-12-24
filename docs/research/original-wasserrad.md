# Shafts and gears of 2025: measured

The turning parts of the first hydropower kit, measured from its files. The files of 2025 are not published, this page keeps what we learned from them.

## Parts

### Wasserrad - Lagerwelle (bearing shaft / bell nut), 2 per bench, same part on both sides

Screws onto the centre shaft from outside, clamps one CD with its flange, carries the running journal; on the -x side it also carries the large gear on a spline. f = distance from the flange face (f = local z - 100).

Printing: Printed standing on the flange, no support. About 31 min each at 0.08 mm layers (plate total split by path time). Journal layer rings run in sliding direction, good. Section modulus at the neck 119 mm3: 50 N sideways at the journal gives only 6.5 MPa across the layers.

| What | Value | Measured with |
|---|---|---|
| overall length / volume / mass | 43.1 mm / 7.62 cm3 / 6.83 g as sliced (25 % gyroid) | STEP B-rep; mass from baseline G-code per object |
| clamping flange | dia 35.0 x 3.0 (f 0..3), sharp edges, no grip | B-rep |
| body | dia 22.0, f 3..11 | B-rep |
| bell outside | f 11..21, cubic smoothstep R(t) = 11 - 4(3t^2-2t^3); R 10.886 at f 12, 9.000 at f 16, 7.114 at f 20, 7.0 at f 21 | exact axial section, formula checked against 10 points |
| spline on shaft | 8 teeth, major dia 14.0, minor dia 11.0, tooth 25 deg, gap 20 deg, flanks are radial planes; tooth arc 3.054 at r 7 and 2.727 at r 6.25; gap arc 2.443 at r 7 and 2.182 at r 6.25 | B-rep planes plus section |
| spline length | full teeth f 21..26 (5.0 mm), then 45 deg chamfer R 7 to 5.5 up to f 27.5 | B-rep |
| neck behind spline | dia 11.0, f 21..33.1 | B-rep |
| thrust shoulder | at f 33.1, only 0.5 mm high (dia 11.0 to 10.0) | B-rep |
| running journal | dia 10.0, f 33.1..42.1, then 1 x 45 deg chamfer to f 43.1 (end face dia 8.0) | B-rep |
| entry bore | dia 15.0 x 3.0 deep, smooth | B-rep |
| thread lead-in | cone dia 15.0 to 13.5, 35 deg half angle, f 3.0..4.07 | B-rep |
| internal thread | right-hand, single start, pitch 1.5, 60 deg ISO form (30 deg per flank); minor dia 13.50, major dia 15.124 (15.218 at the rounded root), pitch dia 14.150, thread depth 0.812, crest flat 0.375, root flat 0.1875 | exact axial section at 0 and 90 deg (z shift +0.375 per +90 deg = right-hand, lead 1.5) |
| internal thread length | full profile f 4.07..9.25 (5.18 mm = 3.45 turns), thread cut from f 3.13 to 10.1 | section |
| relief behind thread | 45 deg cone dia 13.5 to 16 at f 9.25..10.5, dia 16.0 to f 11.0 | B-rep |
| inner cavity | f 11..21 smoothstep R 8 to 3, then f 21..33.1 smoothstep R 3 to 0 (closed point) | section |
| wall thickness | minimum 2.50 at f 21 (cavity R 3.0 against spline root R 5.5); 3.0 at f 11; 4.25 at the thread | minimum distance of section contours |

### Wasserrad - Mittelwelle (centre shaft)

Distance tube between the two CDs with a male thread at each end. Captive in the glued wheel: the dia 18 body cannot pass the 15 mm CD hole. So EVERY CHILD needs one; it stays in the wheel.

Printing: Printed standing. The lower shoulder (1.6 mm overhang, 11 mm above the bed) forces tree support from 0 to 10.9 mm plus an outer brim: footprint 41 x 42 mm each, only 6 x 5 fit loosely. About 36 min each, so 20 pieces cost about 12 h and 132 g. This is the most expensive part of the wheel group.

| What | Value | Measured with |
|---|---|---|
| quantity evidence | 19 pieces on one plate, plus 1 in the project = 20 | object list of an old plate in Wasserkraftwerk.3mf (Metadata/plate_5.json); the photo shows a finished wheel with the white threaded stub sticking out |
| overall length / volume / mass | 46.8 mm / 6.91 cm3 / 6.59 g including 0.66 g support and brim | B-rep, G-code |
| body | dia 18.0 x 24.8 long = distance between the CD inner faces | B-rep |
| thread ends | 11.0 mm beyond each shoulder; 9.8 mm stands out of a 1.2 mm CD | B-rep |
| external thread | right-hand on both ends, single start, pitch 1.5, 60 deg; major dia 14.80, minor dia 13.176 at the flat / 13.014 at the rounded root, pitch dia 13.826, depth 0.812, crest flat 0.1875, root flat 0.375 | exact axial section |
| thread length | full profile 8.0 mm from the tip, run-out to 9.07 mm | section |
| smooth seat for the CD | dia 14.8, last 1.93 mm before the shoulder fully smooth | section |
| tip chamfer | dia 14.8 to 13.3 over 0.375 mm | B-rep |
| shoulder that carries the CD | flat ring dia 14.8..18.0; real CD contact dia 15..18 = 1.5 mm wide, 77.8 mm2 | B-rep, computed |
| bore | dia 8.8 through; wall 2.1 mm under the thread root | B-rep |

### Wasserrad - Zahnrad Antriebswelle (large gear)

Drives the generator pinion; pushed onto the spline of the -x bearing shaft.

Printing: Printed flat, no support, about 51 min and 10.4 g: longest print of the bench-side wheel parts.

| What | Value | Measured with |
|---|---|---|
| teeth | 30, helical, LEFT-hand | B-rep face count, sections at 5 heights |
| tip / root diameter, tooth height | 60.0 / 52.0, 4.0 mm | B-rep |
| flank form | NOT an involute. Exact circular arc R 6.000 that starts radially at the root circle (arc centre on radius 26.683 = sqrt(26^2+6^2)); deviation below 0.00001 mm. Best involute fits miss by 0.02 to 0.09 mm | circle fit of the section, end-face edges |
| root fillet / tip land | R 0.5 / 0.974 mm, no tip relief | end-face edges |
| module as drawn | looks like m = 2 (tip 60 = 2 x (28+2)) but carries 30 teeth instead of 28; tip dia / (z+2) would be 1.875. No meaningful profile shift or base circle exists | derived |
| flank angle to the radius (local pressure angle) | sin a = (r^2-26^2)/(12 r): 18.8 deg at r 28, 28.3 deg at r 29, 38.5 deg at the tip | derived from the arc |
| tooth thickness (arc) | 3.015 at r 28 (space 2.849, pitch 5.864); 2.740 at r 28.42; 0.974 at r 30 | section |
| helix | 3.000 deg twist over 7 mm: 11.83 deg at r 28, 12.65 deg at the tip | tip centre at 5 heights |
| face width / volume / mass | 7.0 mm / 16.25 cm3 (mesh) / 10.42 g, solid disc without web or spokes | B-rep, STL, G-code |
| spline bore | 8 grooves, major dia 14.18, minor dia 11.18, internal tooth 2.00 mm wide at r 6.25; exactly the shaft profile offset by 0.09 mm; through 7.0 mm, no lead-in chamfer | B-rep, section |

### Wasserrad - Zahnrad Generator (pinion)

Pressed on the motor shaft, meshes with the large gear.

Printing: Printed flat, no support, about 9 min.

| What | Value | Measured with |
|---|---|---|
| teeth | 8, helical, RIGHT-hand | B-rep, sections |
| tip / root diameter, tooth height | 20.0 / 12.0, 4.0 mm (m = 2 for 8 teeth, no root clearance) | B-rep |
| flank form | same arc R 6.000, centre on radius 8.485; root fillet R 0.5; tip land 1.621 | end-face edges, circle fit |
| flank angle to the radius | 17.0 deg at r 8, 32.2 deg at the tip | derived |
| tooth thickness (arc) | 2.923 at r 8 (space 3.361, pitch 6.283); 3.004 at r 7.275 | section |
| helix | 9.03 deg twist over 7 mm: 10.21 deg at r 8. For a match with the large gear it would have to be 11.25 deg (3 x 30/8) | tip centre at 5 heights |
| bore | dia 1.90, blind: 6.0 mm deep from the motor side including 0.5 x 45 deg chamfer; closed end 1.0 mm thick | B-rep |
| face width / mass | 7.0 mm / 1.21 g | B-rep, G-code |

### Wasserkraftwerk - Wellenlager (snap bearing with rim clip), 2 per bench

Clips on the basin rim and holds one journal. Symmetric about its middle, so one part serves both walls (turn by 180 deg).

Printing: Printed lying on its side (y vertical), about 18 min, support up to 16.2 mm under the upper arm: scars in the neck and on one side of the bore. The loaded bore bottom is a vertical wall there and stays clean, but its layer lines cross the sliding direction.

| What | Value | Measured with |
|---|---|---|
| overall size / mass | 10.3 (x) x 22.0 (y) x 29.112 (z) mm / 3.67 g including 0.34 g support | B-rep, G-code |
| bearing block | x 47.0..53.65 (6.65 wide), 13.0 high above the inner step (z -56.85 to -43.85) | B-rep, absolute x |
| bore | dia 10.5, centre z -49.85 = 10.15 mm above the rim top and 6.0 below the part top | B-rep |
| opening | 9.8 mm wide, parallel neck from z -47.965 to -43.85 (4.1 mm long), no lead-in chamfer | B-rep |
| arms | 5.75 mm at the bore, 6.1 mm at the neck | B-rep |
| rim slot | 3.3 wide, 13.11 deep (z -72.962 to -59.85), legs 3.5 thick both sides, sharp corners at the slot root | B-rep |
| detent | two arcs R 2.6, centres 0.5 mm off the slot middle, at z -61.5; slot 4.2 wide there; edges at z -62.962 and -60.038 | B-rep |

### Wasserkraftwerk - Generatorlager (motor mount with rim clip)

Same rim clip as the bearing, holds the DC motor that works as generator.

Printing: Printed lying on its side, about 25 min, support up to 19 mm inside the pocket and notches.

| What | Value | Measured with |
|---|---|---|
| overall size / mass | 10.3 x 22.0 x 38.112 mm / 4.74 g including 0.52 g support | B-rep, G-code |
| rim clip | identical to the Wellenlager (slot 3.3, depth 13.11, detent R 2.6 at z -61.5) | B-rep |
| motor block | 9.15 thick (x 44.5..53.65), z -56.85 to -34.85 | B-rep, absolute x |
| pocket axis | z -46.340 = 13.66 mm above the rim, 3.510 mm higher than the wheel axis | B-rep |
| pocket shape | through hole 16.30 wide (y), flat sides 13.60 high, top and bottom crowned by 1.50 (arc R 22.891), total height 16.60 in the middle | B-rep |
| four lug notches at 90 deg | 2.70 wide, 2.20 deep from the inner face (\|x\| 44.5..46.7); span 20.80 across (y) and 21.02 (z) | B-rep |
| thin spots | 0.60 mm behind the two side notches, 0.98 mm above the top notch; frame sides 2.85, top 3.19 | B-rep |

## Where parts meet

- **Mittelwelle thread and Lagerwelle thread** (M15 x 1.5 like, right-hand, single start, 60 deg). Sizes: external major 14.80 / pitch 13.826 / minor 13.18; internal major 15.12 / pitch 14.150 / minor 13.50. Clearance: 0.162 mm radial everywhere = 0.324 on the pitch diameter = only 0.081 normal to each flank; axial play 0.187. Judgement: Fits without overlap in one phase (3D boolean check). Engaged 5.2 mm full profile = 3.45 turns, overlap 6.45 mm = 4.3 turns to unscrew. Far stronger than needed (about 1 MPa shear at 170 N). But so fine that it needs 0.08 mm layers and careful starting; crest is only 0.19 mm wide.
- **CD hole and Mittelwelle seat** (loose centring). Sizes: CD hole 15.0 +0.1/-0 (ECMA-130), seat dia 14.8. Clearance: 0.10 to 0.15 mm radial. Judgement: Good enough: at most 0.15 mm eccentric, no cone or centring lip.
- **CD, shoulder of the Mittelwelle and flange of the Lagerwelle** (screw clamp). Sizes: inside ring dia 15..18, outside flange dia 15..35; CD 1.2 +0.3/-0.1 thick in its clamping zone dia 26..33. Clearance: clamped. Judgement: The two rings do not face each other. The standard lets the area dia 15..20 lie up to 0.2 mm lower (up to 0.4 mm for dia 20..26) and dia 33..44 deviate by 0.4 mm. So the disc is bent and seated on a small dia 18 base: rim wobble about 0.4 to 0.7 mm (estimate), disc bending about 25 MPa at 0.2 Nm and 63 MPa at 0.5 Nm hand torque (estimate, close to polycarbonate yield).
- **Lagerwelle entry bore and Mittelwelle seat** (clearance). Sizes: dia 15.0 x 3.0 against dia 14.8. Clearance: 0.10 mm radial. Judgement: Does not align the shaft (only thread crests and run-out sit there); alignment comes from the flange face on the CD. Expected journal run-out 0.2 to 0.3 mm (estimate).
- **Lagerwelle spline and large gear** (sliding spline, 8 teeth). Sizes: 14.0 / 11.0 against 14.18 / 11.18. Clearance: 0.09 mm on every surface; 1.65 deg free rotation. Judgement: Turns torque safely, but knocks and has no chamfer on the gear side. Engaged 5.0 mm plus chamfer.
- **large gear and Lagerwelle, axial** (one-sided stop). Sizes: inside: internal teeth rest on 8 small faces at f 21 (about 22 mm2). Outside: nothing. Clearance: 5.1 mm free to the journal shoulder. Judgement: Nothing holds the gear outwards. It first rubs on the inner clip leg of the bearing (see below).
- **journal and Wellenlager bore** (plain running fit PLA on PLA). Sizes: dia 10.0 in dia 10.5, 6.65 wide. Clearance: 0.25 mm radial; the axis sinks to z -50.10. Judgement: Pressure below 0.01 MPa, wear is no issue. Friction is: large radius 5 mm.
- **journal and Wellenlager opening** (snap). Sizes: dia 10.0 through 9.8. Clearance: 0.10 mm interference per side. Judgement: Arms are very stiff: 56 N side force per arm at the entry, 121 N at the end of the neck (2D FE, E 2800 MPa), so roughly 40 to 75 N push and pull per bearing. At -0.1 mm print error it doubles, at +0.1 mm there is no snap at all.
- **Lagerwelle shoulder and Wellenlager inner face** (axial stop of the whole wheel). Sizes: shoulder ring dia 10..11 against bore edge dia 10.5. Clearance: 0.3 mm per side, 0.6 mm total at 1.2 mm CDs; 0.8 at 1.1 mm; 0.0 at 1.5 mm CDs. Judgement: Works, but the contact is only a crescent 0.5 mm high, 7.8 mm2. Thick discs or a badly seated clip use up the play and brake the wheel.
- **Wellenlager / Generatorlager and basin rim** (snap clip on wall with bead). Sizes: wall 3.00 (|x| 47..50), bead 4.00 wide (|x| 46.5..50.5), arc R 2.5, z -63..-60; slot 3.3, detent R 2.6. Clearance: 0.15 per side at the wall, 0.10 per side at the bead, 0.15 above the rim. Judgement: Snapped on it is loose: slides freely along y, tilts +-1.25 deg (+-0.25 mm at the wheel axis, +-0.33 mm at the motor axis). Getting it on is brutal: the bead must open the slot by 0.35 mm per side until 3.1 mm before the slot root; linear 2D FE gives 57 to 69 N per leg at the mouth, 270 to 310 N at 6 mm and 735 to 808 N at 3.5 mm from the root, with strain peaks above 6 % at the sharp corners. Real parts must have yielded or been printed wide.
- **large gear and pinion** (helical spur pair, 30 : 8 = 3.75). Sizes: tip dia 60 and 20, root dia 52 and 12. Clearance: turns only from centre distance C = 37.43 mm (36.95 without the helix mismatch; 37.70 if teeth print 0.1 mm fat per flank). Play at the pitch circle: C 37.5: 0.09-0.77 mm; 37.75: 0.40-1.00; 38.0: 0.73-1.28; 38.5: 1.50-1.98; 39.0: 2.40-2.86. Teeth can skip from about C 39.6. Judgement: Not a real gear pair. Blocked at the drawn 36 mm. Verified three ways: profile simulation, polygon overlap of the STEP sections, 3D boolean of the STL.
- **pinion bore and motor shaft** (press fit). Sizes: dia 1.90 bore, 5.5 mm grip. Clearance: -0.10 on a 2.0 mm shaft (printed holes come out smaller still). Judgement: Meant for a 2.0 mm shaft. 5 mm of solid wall, so no crack risk. 1.5 mm shafts (FF-030, FF-050, FF-110, RF-020) would be loose, 1.0 mm (N20, N30) far too thin.
- **motor body and Generatorlager pocket** (push fit plus four lugs, inserted from the basin side). Sizes: pocket 16.30 x 16.60 (corners 13.60), notches span 20.80 / 21.02, 2.70 wide, 2.20 deep. Clearance: unknown, motor not identified. Judgement: Lugs stop the motor outwards and against rotation; inwards only friction holds it. No screw, clamp or strain relief. Common motors do not fit, see function analysis.
- **large gear outer face and inner clip leg of the -x Wellenlager** (running gap). Sizes: gear at |x| 41.6, clip leg at |x| 43.35 (z below -56.85). Clearance: 1.75 mm centred, 1.45 mm at full side play. Judgement: This leg is what really stops a walking gear: it then rubs at 7 to 25 mm radius.
- **large gear and mid post / post socket on the -x wall** (collision risk). Sizes: gear |x| 34.6..41.6, R 30; post |x| 41.1..46.9, y 31..47; socket |x| 38..47, y 28..50, top z -60. Clearance: free only if the wheel axis is at y >= 78.3. Judgement: At the CAD position y 71 the gear overlaps the post by 39 mm3 and the socket by 94 mm3.
- **CD wheel dia 120 and basin** (free space). Sizes: interior 94 x 234 mm, floor z -150, end wall y 187. Clearance: 39.9 mm to the floor, 33.4 mm from each CD to the side walls, 32 mm to the end wall at axis y 95. Judgement: Plenty. Up to about 880 ml of water in the basin the wheel does not drag.

## Assembly

**Frame.** Only the basin-mounted parts (Becken, Wellenlager, Generatorlager) share a real frame: x across, y along the basin, z up. Shafts and gears are modelled standing along z at arbitrary places (Mittelwelle z 39..85.8, Lagerwelle z 100..143.1, gears z 160..167, pinion at x -50), not assembled.

**Basin** (STL, measured): outside 100 x 240, x -50..50, y -50..190, z -153..-60; walls 3.0, floor top z -150; rim top z -60; bead on the two long walls only, crest from y -44.5 to 184.5, centre z -61.5. Mid post sockets: pocket |x| 41..47, y 31..47, z -80..-60, outer block |x| 38..47, y 28..50. Post 240 long, so the reservoir frame sits at +150: underside z 140, nozzle axis x 0, y 37, nozzle tip z 126.

**Wheel shaft** (axis parallel to x, height z -49.85 nominal, -50.10 when the journals rest in the bores; CD thickness 1.2). Absolute x, both sides equal:

- 0..12.4 Mittelwelle body (24.8 between the CDs); 12.4..13.6 CD; 13.6 flange face (27.2 between flange faces)
- 13.6..16.6 flange dia 35; 34.6 spline seat; 34.6..41.6 large gear (-x side only); spline teeth end at 39.6, chamfer at 41.1
- 46.7 journal shoulder (93.4 shoulder to shoulder); 47.0 bearing inner face (94.0 between bearings); 53.65 bearing outer face; 56.7 shaft end (113.4 total), 3.05 mm protrusion
- largest possible distance of the flange faces at zero side play: 27.8.

**Position along the rim.** Free, nothing indexes it. CAD shows the wheel bearing at y 71 (clip y 60..82) and the generator at y 111 (100..122). That state does not work: the gear cuts post and socket, and the centre distance is 40.15 mm (dy 40.00, dz 3.51), so tip circles (30 + 10) do not even touch. Lowest possible axis y is 78.3. In the photo a camera fit on 12 known corners (2.7 px rms, post edges recovered within 1 to 5 mm) puts the +x bearing at y about 96 (edges 85 and 108); shaft end and gear outline point to 90 to 95. I take y 93..97, +-5 mm, as really used, gear on the -x side.

**Motor.** Axis z -46.34, 3.51 mm above the bore axis (3.76 above the sunk shaft), on the +y side of the wheel. Needed clip-to-clip gap: 15.3 mm for C 37.5, 15.8 for C 38.0, 16.3 for C 38.5, 16.8 for C 39.0. A 15.8 mm spacer block between the two clips would set the existing parts correctly. Motor front at |x| 44.5, body points outwards, shaft inwards. Pinion closed face lies at |x| = 44.5 - shaft length - 1.0: with a 9.4 mm shaft it covers 34.1..41.1, axial overlap with the gear 6.5 of 7.0 mm; with 10.0 mm it is 5.9 mm; full overlap needs 8.9 mm.

**Wheel envelope.** Lowest point z -110.1, top z +9.9, 116 mm below the nozzle tip.

## How it works

**How it works.** The child glues tube pieces between two CDs with the Mittelwelle already inside. On the bench both Lagerwellen are screwed on, clamping the CDs, and the shaft is pressed into the two rim bearings. The jet at y 37 hits the side of the wheel towards the reservoir and pushes it down, so the rotation vector points to +x. The gear on the -x side drives the pinion 3.75 times faster.

**Gear mesh** (rigid simulation with the true profile and twist)

- The large gear has a 28-tooth blank with 30 teeth. Pitch at the drawn circles is 5.864 against 6.283 mm. The natural distance for 30 + 8 teeth at m 2 is 38 mm, not 36. At C 38 the operating pitch circles are r 30.0 and 8.0: the pitch circle of the large gear is its own tip circle.
- Usable window about C 37.5 to 39.3 as drawn; about 37.7 to 39.3 with real print tolerance. Best setting of the old parts: 37.8 to 38.2.
- Rotation error per tooth 0.66 mm at C 37.5, 0.73 at 38, 0.94 at 39; momentary generator speed swings by about -20 to +70 percent, so the voltage ripples and it rattles.
- Effective contact ratio is 1: a tooth pair stays within 0.1 mm of its leading position for only 0.30 pitch, then the next takes over with a jerk. A pair can touch at all over 1.6 to 1.8 pitches at C 38, but about half of each pitch is the pinion tip corner scraping on the gear flank.
- Helix mismatch: contact at one face end only, wedge gap about 0.3 mm over 7 mm. Overlap ratio about 0.25, so the helix brings nothing.
- For comparison a true involute pair m 2, 20 deg, z 30/8, shift -0.5/+0.5, C 38 has a contact ratio of 1.34.

**Forces** (5 mNm at the wheel shaft): 167 mN tangential, 37 mN axial. The left-hand driving gear is pushed towards -x, off its seat towards the bearing. Spline friction (about 240 mN at mu 0.3) normally holds it, vibration can move it. The motor clip is pushed away with 57 to 130 mN while only 65 to 85 mN friction (22 to 29 g) hold it, so the mesh can open by itself.

**Water and torque** (estimates, Cd 0.8, 40 mm water in the reservoir): 8 mm nozzle 1.12 m/s and 2.7 l/min, 6 mm nozzle 1.5 l/min; 8 mm at 80 mm water 3.4 l/min. Jet speed at the wheel 2.0 to 2.1 m/s, force about 90 mN, power 87 to 100 mW. Stall torque by axis position: y 71: 3.0; 78.3: 3.7; 85: 4.3; 90: 4.9; 95: 5.5 mNm. Beyond y 93 part of the 8 mm jet passes outside the 120 mm wheel. Upper speed limit 350 to 450 rpm.

**Friction.** Rotating mass about 100 g (parts 30 g from G-code, CDs 2 x 15.5, blades, glue and water estimated). Bearing friction at r 5 mm: 1.0 / 1.7 / 2.4 mNm for mu 0.2 / 0.35 / 0.5. At working speed the jet delivers only about half its stall torque, so the bearings eat a third to well over half of the useful torque. Halving the journal radius halves that. This is the biggest functional lever besides the teeth.

**Generator motor.** Compared with 86 maker drawings (https://mikrocontroller.net/attachment/641472/Mabuchi_Motors_Complete.pdf):

- FA-130: can 20.1 x 15.1 x 25.0, shaft 2.0 x 9.4, 17 g: does not pass. FF/FK-130 20.4 x 15.4 x 25.1 and FF/FK-180 20.4 x 15.4 x 32.1, shaft 2.0: do not pass.
- RE-140: body dia 21.0, nose dia 16.0 x 4.0, shaft 2.0 x 10.0: only the nose fits.
- RF-020 / RF-130: 17.1 x 12.1, shaft 1.5: does not pass. RF-300 family dia 24.4: far too big.
- FF-030 / FF-050 15.5 x 12, shaft 1.5 and FF-100 / FF-110 dia 16.0 x 13, shaft 1.5: pass loosely but the shaft is too thin for the pinion.
- FF-N20 / N30 12 x 10, shaft 1.0: far too small.

None fits pocket and pinion together. The pocket suggests a body of about 16.0 x 16.3 mm with four lugs (about 2.5 wide, up to 2.2 thick, about 20.5 across) and a 2.0 mm shaft at least 9 mm long.

Voltage check from catalogue speeds: an FA-130 class motor gives only 0.09 to 0.27 V at 150 rpm wheel speed and 0.19 to 0.54 V at 300 rpm, not enough for an LED directly.

**Threads.** Self-locking (lead angle 1.95 deg). With the gear on the -x side the generator load turns the right-hand thread in the loosening direction; on the +x side it would tighten. Load is only 5 mNm against some 200 mNm hand torque, so harmless if tightened.

**Wheel change** (estimate): pull two stiff snaps, unscrew 2 x 4.3 turns, screw on 2 x 4.3 turns, press in, find the gear mesh again: 60 to 90 s per child, about 20 to 30 min for 20 children.

**Print baseline** at 0.08 mm: bench-side parts (2 Lagerwelle, large gear, pinion, 2 Wellenlager, Generatorlager) about 3 h and 37 g; plus 20 Mittelwellen about 12 h and 132 g.

CD data: ECMA-130, https://www.ecma-international.org/wp-content/uploads/ECMA-130_2nd_edition_june_1996.pdf (hole 15.0 +0.1/-0, outer dia 120 +-0.3, 1.2 +0.3/-0.1 thick, clamping zone dia 26..33, 14 to 33 g).

## Weak points

- **The two gears are not a matching pair: arc flanks instead of involutes, 30 teeth on a 28-tooth blank, helix angles that do not match.** (high). Flanks are exact arcs R 6.000; pitch 5.864 against 6.283 mm; twist 3.00 deg against 9.03 deg where 11.25 would match. Blocked below C 37.43 mm although drawn for 36. Speed ripple about -20 to +70 percent per tooth, half of the pitch is corner contact.
- **Nothing sets the gear centre distance. Bearing and motor mount are two separate clips that slide freely on the rim.** (high). 0.10 to 0.15 mm clearance per side; CAD positions give C 40.15 (no contact); usable window only about 1.8 mm; separating force 57 to 130 mN against 65 to 85 mN holding friction.
- **Nothing sets where the wheel stands under the jet, and the CAD position is impossible.** (high). At y 71 the gear overlaps post (39 mm3) and socket (94 mm3); free from y 78.3. The photo shows about y 95, where the jet arm is 58 mm and part of the jet misses a 60 mm radius.
- **The rim clip is far too stiff and has sharp inner corners.** (high). Legs 3.5 mm thick, 0.35 mm opening per side needed until 3.1 mm from the slot root. FE: 270 to 310 N per leg at 6 mm, 735 to 808 N at 3.5 mm from the root, strain peaks above 6 % (linear, rigid bead).
- **The Mittelwelle is the mass part (one per child) and needs support, brim and a fine thread at both ends.** (high). 19 on the leftover plate plus 1; 1.6 mm shoulder overhang causes tree support 0 to 10.9 mm; about 36 min and 6.6 g each, about 12 h per event.
- **Wheel change is slow and fiddly for children.** (high). 4.3 turns on each side, off and on, fine 1.5 mm pitch, smooth 35 mm flange without grip, two stiff snaps, gear mesh to be found again: 60 to 90 s (estimate).
- **High bearing friction from the thick journals.** (medium). Dia 10 PLA on PLA: 1.0 to 2.4 mNm against 3.7 to 5.5 mNm jet stall torque (estimate).
- **The large gear is not secured outwards.** (medium). 5.1 mm free travel on the spline, thrust points outwards; after 1.45 to 1.75 mm it rubs on the inner clip leg of the bearing at 7 to 25 mm radius.
- **CDs are clamped on rings that do not face each other and lie outside the standard clamping zone.** (medium). Inside dia 15..18, outside up to dia 35, standard zone dia 26..33. Disc bending 25 to 63 MPa for 0.2 to 0.5 Nm (estimate), wobble about 0.4 to 0.7 mm at the rim (estimate).
- **Side play depends on the disc thickness and can vanish.** (medium). 0.6 mm at 1.2 mm discs, 0.0 at 1.5 mm, which the CD standard still allows.
- **The bearing snap relies on 0.1 mm per side.** (medium). 56 to 121 N per arm at nominal size; normal print scatter of 0.1 mm doubles it or removes the snap. Support scars in the neck.
- **The motor is held only by a push fit, and the mount has paper-thin spots.** (medium). 0.60 mm walls behind the side notches, 0.98 mm above the top notch; no clamp, no cable relief, no splash guard although the wheel throws water next to it.
- **Thread too fine for fast printing.** (medium). Depth 0.81, crest 0.19, flank gap 0.081 mm; at 0.2 mm layers only 7.5 layers per turn.
- **Large gear is a solid 7 mm disc.** (low). 16.25 cm3, 10.4 g, about 51 min; it also adds bearing load.
- **Generator load turns the gear-side thread in the loosening direction.** (low). Rotation vector +x, gear on the -x side, right-hand thread. Load about 5 mNm against about 200 mNm hand torque, so rarely a real problem.
- **Loose spline without lead-in.** (low). 1.65 deg free rotation, no chamfer in the gear bore.

## Ideas

- **Replace the pair by a true involute spur pair, for example m 2, 20 deg, 30 and 8 teeth, profile shift -0.5 / +0.5, C 38.0 mm, with about 0.2 to 0.3 mm designed play. No helix.** Benefit: Smooth running, contact ratio 1.34, no axial thrust, same ratio 3.75 and nearly the same size. Risk: Old and new gears must not be mixed. Tip diameters become 62 and 22 mm, so check post, socket and clip clearances.
- **One common rim bracket for the -x bearing and the motor, with both axes in one part.** Benefit: Centre distance is fixed for good, one part less, no adjusting by children, mesh cannot open. Risk: Motor must be identified first. Longer part (about 60 mm); a wrong tolerance can no longer be adjusted, so print a test pair.
- **Give the bearings a defined place on the rim, for example a stop against the mid post socket at y 50 or notches in the bead, with the wheel axis at about y 85 to 90.** Benefit: Jet arm 48 to 53 mm, whole jet hits the wheel, gear clears the post by 7 mm or more, both bearings automatically opposite each other. Risk: Other wheel diameters may want another place; offer two notches.
- **Redesign the Mittelwelle as a support-free light part: 45 deg chamfer under the shoulder or a two-shell design, coarse thread (pitch 3 to 4 mm, 1.5 to 2 turns, 0.2 mm or more flank gap) or no thread at all, just a plain sleeve that a through bolt clamps.** Benefit: Printed 20 times, so it decides the total time: 0.2 to 0.28 mm layers, no support and brim, roughly 36 min down to about 6 to 12 min each (estimate). Risk: Not compatible with old wheels; a sleeve needs a safe torque path (hex, slot or friction on the CD).
- **Keep the axle in the bench and change only the wheel: through axle with one fixed clamping flange and one quick nut or bayonet on the free side.** Benefit: One side to open instead of two, gear mesh stays set, about 15 to 20 s per change (estimate). Risk: One bearing must open or the axle must slide out; the free side needs a clear end.
- **Simple alternative: print one or two extra pairs of bearing shafts.** Benefit: The next wheel is prepared while the current one runs. 6.8 g and about 31 min each even at the old settings. Risk: Each set on the gear side also needs its own large gear.
- **Smaller journals: 4 to 5 mm metal rod or small ball bearings, or printed journals of 6 mm where strength allows.** Benefit: Friction torque halved or better, wheel starts with less water, more power for the generator. Risk: Bought item, rust with plain steel; a printed upright 6 mm journal is weak across the layers.
- **New rim clip: longer thinner legs (about 2 mm), radius at the slot root, one flexible leg only, lead-in chamfer, shallower detent (0.15 to 0.2 mm).** Benefit: Can be pressed on by hand, no cracks, holds its place better. Risk: Too soft would let the bearing tilt; test one clip on the real rim first.
- **Clamp the CDs on both sides in the standard zone dia 26 to 33 with equal rings and a small centring cone for the 15 mm hole.** Benefit: No bending of the disc, true running wheel, works with 1.1 to 1.5 mm discs. Risk: Hub gets bigger than 18 mm; keep it as a thin flange to save time.
- **Secure the gear: snap ring, clip or a bayonet on the spline, or make gear and bearing shaft one part.** Benefit: No walking, no rubbing on the clip leg, fewer parts. Risk: One-piece version prints with an overhang under the gear unless the gear lies on the bed.
- **Put the gear on the +x side or use a left-hand thread at the gear end.** Benefit: Generator load then tightens the thread. Risk: Two thread hands confuse children; swapping sides moves the cable to the other wall.
- **Quick help for the existing kit: a printed 15.8 mm spacer block between bearing clip and motor clip.** Benefit: Sets C 38.0 in seconds, no new bench parts needed. Risk: Only improves the setting, the rattling tooth form stays.

## Still unknown

- Motor type: not identified. Please measure the real motor with calipers: body width and height, length, four lugs (width, thickness, span), shaft diameter and free length, weight, and the volts it gives at a known speed.
- What the generator drives (LED, meter, small motor) and which voltage is wanted. This decides whether 3.75 is enough ratio.
- The centre distance really used at the workshop. Only the wheel position could be estimated from the photo (y 93..97, +-5 mm); the motor mount is hidden.
- How the stiff rim clips were put on, and whether slots, bearings or notch walls deformed or cracked. The forces are linear 2D estimates with an assumed E of 2800 MPa.
- Real print accuracy of the old parts (threads, 1.9 mm bore, 9.8 mm opening). All sizes here are CAD sizes.
- Tube pieces: diameter, wall, number and length per wheel. The CAD only fixes 24.8 mm between the CDs. Blade and water mass in the friction estimate are assumptions.
- Friction value of wet PLA+ on PLA+; the range 0.2 to 0.5 is assumed.
- Pump flow and the normal water level in the reservoir; jet numbers assume 40 mm water and a discharge coefficient of 0.8.
- Real thickness and hub shape of the CDs in use; only the standard's limits are known.
- Whether wheels made in earlier years must still fit the new bench. If yes, the M15 x 1.5 style thread has to stay on the bearing shafts.
- Per-part print times are the slicer's plate totals split by path time, so about +-10 percent; I did not slice parts one by one.
- Whether with 19 centre shafts was one full production run or one of several.
