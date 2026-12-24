# Screw pump of 2025: measured

Our first kit, measured from its STEP files and print project, with its weak points and first ideas. The files of 2025 are not published, this page keeps what we learned from them.

## Parts

### Screw (Schraube)

Open helical trough on a shaft. It carries one water bucket per turn from the basin up to the funnel. Frame used here: screw axis = z, crank end = +z, trough starts at angle 0 (+x) with its underside at z = 0.

Printing: Printed LYING, axis horizontal and diagonal on the bed, angle-0 direction (+x) up. 573 layers of 0.08 mm, height 46 mm, 4.30 h including 8 min preparation, 57.5 g. Only 26 mm2 of the model touches the bed. Overhang flatter than 45 deg: 5,650 mm2 (12.5 % of the surface): trough outside near the bed 2,466, trough inside of the upper half 1,916, shaft underside 1,163, collar and flare 87, thread 17. Tree support from the bed. Slicer time shares: outer walls 26 %, travel 23 %, support 14 % (36.6 min), solid infill 13 %, inner walls 12 %, gap infill 6 %. About 20,500 un-retractions. By region (own estimate from path length/speed scaled to the slicer total): trough 158 min, support with its travel 69 min, shaft 18 min, collar/flare/thread 5 min. Printed upright the original trough would have 9,300 mm2 flatter than 45 deg, so it cannot be printed upright without support either.

| What | Value | Measured with |
|---|---|---|
| Overall size | length 218.0 (z -15 to 203), largest diameter 46.0; volume 48.05 cm3; surface 451 cm2; STL has 837,776 triangles | STEP B-rep faces (OpenCASCADE) and mesh, both agree |
| Lower collar | dia 10.0, z -15 to -10; concave fillet R1.0 down to dia 8.0, ending at z -9 | STEP cylinder R5.000 and torus R5/r1 |
| Shaft | dia 8.0, z -9 to 185 | STEP cylinders R4.000 |
| Flare and shoulder | dia 8.0 to 10.0 between z 185 and 193, cubic Bezier in (r,z): (4,185) (4,189) (5,189) (5,193); flat ring shoulder dia 10 at z 193 | STEP B-spline poles |
| Crank thread | z 193 to 203 (10 mm, 5 turns), right-hand, pitch 2.0, 60 deg profile; major dia 8.00 (crest flat 0.25), minor dia 5.62 at the rounded root (straight flanks end at dia 5.83). Lead-in: chamfer dia 8 to dia 6 over the last 0.5 mm. No relief groove at the shoulder | mesh sections at 0/90/180/270 deg; crest climbs 0.5 mm per +90 deg |
| Trough helix | right-hand, single start, lead 25.000 mm, exactly 6 turns: angle 0 to 2160 deg, underside z 0 to 150. Both ends are cut flat in the half-plane angle 0 (y=0, x>0), end faces 60.5 mm2 | mesh sections every 30 deg (z rises 2.08 mm per 30 deg); STEP planes at y=0 |
| Trough cross-section in the plane THROUGH the axis (r, z', with z' = z - 25*angle/360) | floor from r=4 to r=14, z' 0 to 2; then arcs around centre (14, 9): outer R9, inner R7, from -90 deg to +55 deg; lip cut radially at 55 deg from (19.162,16.372) to (18.015,14.734). Area 60.48 mm2, centroid (16.21, 5.13) | mesh section polyline matches this construction within 0.02 mm; voxel volume differs from the real mesh by 0.02 % |
| Same section as polyline | outer: (4,0) (14,0) (16.33,0.31) (18.50,1.21) (20.36,2.64) (21.79,4.50) (22.69,6.67) (23,9) (22.69,11.33) (21.79,13.50) (20.36,15.36) (19.162,16.372); inner back: (18.015,14.734) (18.95,13.95) (20.06,12.50) (20.76,10.81) (21,9) (20.76,7.19) (20.06,5.50) (18.95,4.05) (17.50,2.94) (15.81,2.24) (14,2) (4,2) | computed from the arcs. In the CAD the section must stay in the axial plane during the sweep, it is not the section normal to the path |
| Real wall thickness (normal to surface) | 1.4 mm right at the shaft, median 1.61 at r 4.3-6, 1.79 at r 6-9, 1.91 at r 12-14, 1.98-2.00 at r 18-23 | ray casting on the mesh; 1.42 at r=4 from helix angle 44.8 deg |
| Helix slope of the floor | 44.8 deg at r 4, 15.9 deg at r 14, 10.7 deg at r 21 | atan(25/(2 pi r)) |
| Open slot between lip and next turn | 9.4 mm clear in the section | distance lip corner to next outer arc |
| Trough content if filled to the lip on a vertical axis | 200.8 mm2 inner area, 15.1 ml per turn | Pappus, centroid r 11.94 |
| Mass | 51.7 g part + 5.5 g support; centre of mass on the axis at z 83.0 | summed extrusion of the baseline G-code including arcs (density 1.21) |

### Crank (Kurbel)

Lever screwed onto the shaft end. Frame: thread axis = z, arm along +x, z=0 = top of the arm on the boss side.

Printing: Printed flat, boss up, 595 mm2 on the bed, no support needed; only the 60 deg thread flanks overhang (163 mm2, 30 to 45 deg from horizontal). Crank and pin share one plate: 0.49 h, 3.5 g, 233 layers.

| What | Value | Measured with |
|---|---|---|
| Arm | 4.0 thick (z -4 to 0), 10.0 wide from x 15 to 45, end radius 5 at (45,0); hub disc R7.5 at (0,0); edge curve cubic Bezier (0,7.5) (5,7.5) (10,5) (15,5), mirrored in y | STEP faces and poles |
| Crank radius | 45.0 mm; arm tip at radius 50 | STEP axis positions |
| Threaded boss | height 11 (z 0 to 11), profile Bezier (r,z): (7.5,0) (7.5,3.676) (5.0,7.324) (5.0,11); fillet R5 towards the arm (x 6.88 to 11.67) | STEP poles; circle fit on mesh section |
| Internal thread | right-hand, pitch 2.0, 60 deg; minor dia 6.40 (crest flat 0.5), major dia 8.69 (rounded root); z 0 to 11 = 5.5 turns, blind, 4 mm solid below; no lead-in chamfer | STEP cylinder R3.200, mesh sections |
| Wall between thread root and outside of the boss | 0.66 at the mouth (z 11), 0.79 at z 9.4, 1.09 at z 8.1, 1.40 at z 7, 2.10 at z 4.9, 2.5 at z 3.6, 3.16 at z 0 | mesh section at 90 deg minus 4.345 |
| Pin hole | centre (45,0): through dia 5.00 for z -4 to -2, counterbore dia 7.00 x 2.0 deep, open towards the boss/screw side | STEP cylinders R2.5 and R3.5 |
| Volume and mass | 3.29 cm3, 2.73 g, centre of mass (12.9, 0, 0.4) | STEP, G-code |

### Handle pin (Pin)

Pushed through the crank from the screw side; it is the handle.

Printing: Printed standing on its head, 37 mm2 on the bed plus brim, no overhang. Layers run across the bending direction.

| What | Value | Measured with |
|---|---|---|
| Pin | shaft dia 4.90 x 17.0 with 0.5 x 45 deg end chamfer; head dia 6.90 x 1.80; total 18.8; volume 0.386 cm3; 0.46 g | STEP faces, G-code |
| Usable handle length | 15.0 mm beyond the outer crank face | 17.0 minus 2.0 mm remaining crank thickness |

### Basin - tub

Water reservoir and base plate. Basin frame: inner floor = z 0, tub centre = (0,0), tower on +x, gutter on -y.

Printing: Printed upright as used, turned 45 deg on the bed. 1,572 layers of 0.08 mm, height 126 mm, 6.28 h including 8 min preparation, 102.6 g. Overhang flatter than 45 deg: 2,506 mm2 (3.5 %): underside of the gutter 2,388, roof of the gutter mouth at the funnel 118, nothing else; so the gutter alone causes the support (4.0 g, 26.6 min slicer time, about 55 min with travel). A small support tree (0.06 g) stands INSIDE the covered gutter mouth (x 91-96, y -52 to -42) and must be picked out. Time by region (own estimate scaled to 368 min): tub walls 100, support 55, gutter 51, funnel 50, strut and clip 41 (for 2.6 g, minimum layer time), tower 34, floor 31, cradle 8. Slicer shares: outer walls 23 %, sparse infill 22 %, travel 16 %, inner walls 15 %, solid infill 11 %, support 7 %.

| What | Value | Measured with |
|---|---|---|
| Outline | stadium: half circles centred at (+-50, 0), outer R27.5, inner R25; outside 155 x 55, inside 150 x 50 | STEP cylinders and planes |
| Heights and walls | floor 2.5 thick (z -2.5 to 0), walls 2.5 thick, rim z 40.0 | STEP planes |
| Whole basin part | 193.3 x 116.7 x 126.1 (x -77.5 to 115.84, y -89.21 to 27.5, z -2.5 to 123.56); 142.2 cm3 STEP (141.3 mesh); printed 98.2 g + 4.0 g support; centre of mass (35.4, -8.4, 30.3) | STEP, G-code with the 2 mm extruder offset corrected |
| Volume by region (cm3) | floor 19.7, tub walls 36.2, cradle 2.5, tower below funnel 48.1, funnel 18.6, strut and clip 6.0, gutter 9.5 | integrated mesh sections every 0.5 mm |
| Printed mass by region (g) | floor 17.5, walls 36.9, cradle 1.8, tower 14.8, funnel 14.5, strut and clip 2.6, gutter 10.1 | G-code |

### Basin - lower cradle

Holds the collar of the screw, carries the axial load.

Printing: No overhang problem, open pocket with about 27 % of its section filled with water when the tub is used.

| What | Value | Measured with |
|---|---|---|
| Block | 15 x 15 (x -57.5 to -42.5, y +-7.5), z 0 to 17. Top cut by a plane parallel to the axis, 4.0 mm above it, from (-57.5, 11.40) to (-49.5, 17.0); flat top z 17 for x -49.5 to -46.5; front face perpendicular to the axis from (-46.5, 17) to (-42.5, 11.29) | STEP planes |
| Axis and end wall | axis through (-54.378, 0, 8.683), direction (cos 35, 0, sin 35); this point is the pocket end wall (screw z -15) | STEP cylinder axes |
| Collar pocket | dia 10.50, 5.5 long along the axis; then rounded nose R1 (torus R5.25) to the seat; neck 9.90 wide from 1.75 to 3.5 mm above the axis; 0.5 x 45 deg lead-in | STEP |
| Shaft seat | dia 8.50, about 4.7 long (6.5 to 11.2 mm from the end wall); neck 7.90 wide starting 1.57 above the axis; 0.5 x 45 deg lead-in | STEP |
| Wall behind the collar | 3.1 horizontal at axis height, about 1.1 at the top edge | section y=0 |

### Basin - strut and upper clip

Carries the upper end of the screw behind the funnel.

Printing: Leans at most 35 deg from vertical, no support, but 36 mm tall and thin: every layer runs at the minimum layer time.

| What | Value | Measured with |
|---|---|---|
| Clip block | 14 wide (y +-7), 10 long along the axis (screw z 170 to 180), from 6.3 below to 3.7 above the axis; corner points in y=0: (95.04,117.83) (103.24,123.56) (108.97,115.37) (100.78,109.63) | STEP planes |
| Bore and neck | dia 8.60; neck 7.90 wide, straight for 2.0 mm from 1.70 to 3.70 above the axis; arms 3.05 thick; 2.0 web under the bore; NO lead-in chamfer | STEP |
| Strut | loft from the back rim of the funnel. Thickness in y=0: 6.1 at z 72.5, 6.3 at 80, 6.8 at 90, 8.2 at 100, 11.5 at 110; x of the inner/outer face: 109.1/115.2, 109.1/115.3, 108.7/115.5, 106.6/114.8, 100.5/112.0. Width in y: 21.4 at z 88, 18.6 at 96, 16.0 at 104, 14 at the clip | mesh sections |

### Basin - tower

Solid column carrying funnel and strut.

Printing: 48 cm3 of closed volume (a third of the part), filled with 15 % grid.

| What | Value | Measured with |
|---|---|---|
| Loft of ellipses, centre (x,y) and half axes (x by y) | z -2.5: (81.5, 0) 9.0 x 11.0; z 10: (83.5,-1.0) 9.7 x 12.5; z 20: (86.7,-2.7) 11.3 x 16.1; z 30: (89.4,-4.5) 13.2 x 20.9; z 40: (91.1,-6.3) 15.4 x 25.7; z 50: (92.0,-8.0) 17.4 x 30.1; z 60: (92.5,-9.3) 19.1 x 33.2; z 72.5: (92.5,-10) 20.0 x 35.0 | least-squares ellipse fit on mesh sections, error up to 0.5 mm; first and last exact |
| Foot | ellipse 18 x 22 mm, reaches 13 mm beyond the tub (x 77.5 to 90.5); small blends to the tub wall not measured in detail | section at z -2.45 |

### Basin - funnel

Catches the lifted water.

Printing: Bowl skin is 9 top layers = 0.72 mm above the hollow infill of the tower: possible slow leak into the tower (not verified).

| What | Value | Measured with |
|---|---|---|
| Wall | ellipse centred (92.5, -10): inside half axes 17.5 x 32.5, outside 20 x 35, 2.5 thick, vertical from z 72.5 to the rim 87.5 | STEP, mesh |
| Bowl | lower half of an ellipsoid, half axes 17.5 x 32.5 x 17.5, centre (92.5, -10, 72.5); lowest point z 55.0 | fits section widths: z 56 +-5.8, 58 +-9.8, 60 +-12.2, 64 +-15.2, 68 +-16.9 in x |
| Cut-out for the screw | cylinder R25 around the screw axis; rounded crest of the wall, lowest overflow point z 68.76 at y -2; overflow runs back into the tub | STEP cylinder, sections every 1 mm in y |
| Volume | 3.9 ml to z 60, 8.8 to z 64, 15.0 to z 68, 16.2 ml to the overflow crest | integrated mesh sections |

### Basin - return gutter

Returns the water from the funnel to the tub in a horseshoe on the -y side. It is a U-shaped channel, not a spiral.

Printing: Its underside is the only area of the basin that needs support.

| What | Value | Measured with |
|---|---|---|
| Covered part | elliptical tube, centre height z 59.1, inside 18 wide, invert falls from z 55.05 (y -11) to 53.10 (y -52) = 4.8 % slope; roofed until about y -46.5 in the middle and y -51 at the sides | STEP iso-curves, sections |
| Open cross-section | ellipse half axes 9 x 6 inside and 11.5 x 8.5 outside (wall 2.5), cut 2 mm above the ellipse centre: 8.0 deep, 18 wide, inner edges R1, area 120 mm2 | STEP, section at y -52 |
| Centreline of the invert (x, y, z; local slope) | (92.50,-52.00,53.10; 0.00) (92.14,-56.93,52.95; .07) (91.00,-61.55,52.51; .12) (89.11,-65.77,51.82; .18) (86.54,-69.48,50.91; .23) (83.37,-72.59,49.80; .27) (79.72,-75.01,48.54; .31) (75.68,-76.69,47.16; .33) (71.40,-77.58,45.67; .35) (66.99,-77.66,44.13; .35) (62.56,-76.92,42.55; .35) (58.25,-75.37,40.97; .34) (54.15,-73.03,39.43; .32) (50.36,-69.95,37.94; .29) (46.94,-66.16,36.56; .25) (43.94,-61.68,35.30; .21) (41.41,-56.56,34.19; .17) (39.37,-50.79,33.28; .13) (37.85,-44.36,32.59; .08) (36.89,-37.28,32.15; .04) (36.51,-29.51,32.00; 0.00) | STEP surface evaluated at 21 equal parameter steps v; height = 53.10 - 21.10*(3v^2 - 2v^3) |
| Length and drop | open part 106 mm long, 21.1 mm drop; with covered part and wall passage 151 mm, 23.05 mm | integrated centreline |
| Mouth in the tub wall | x 27.5 to 45.5, invert z 32.0, level through the wall from y -29.5 to -25; rim of the channel z 40 | STEP, section y -26.2 |

## Where parts meet

- **Screw collar / cradle pocket** (radial bearing and axial stop, snap from above). Sizes: dia 10.0 in dia 10.5; collar 5.0 long in pocket 5.5 long; neck 9.90. Clearance: radial 0.25; axial play 0.50 (screw lying on the seat) to 0.53 (concentric); neck interference 0.10 on diameter; 1.04 lift before the neck touches. Judgement: The end face of the collar on the inclined end wall is the ONLY thing that stops the screw sliding down (axial load 0.31 N). Upwards the collar shoulder hits the rounded nose. Works, but the hold against popping out is weak.
- **Screw shaft / cradle seat** (plain bearing, open at the top). Sizes: dia 8.0 in dia 8.5, seat 4.7 long, neck 7.90. Clearance: radial 0.25; 0.94 lift before the neck touches; neck interference 0.10. Judgement: Turns freely, rattles; submerged as soon as the water is about 5 mm deep.
- **Screw shaft / upper clip** (plain bearing, snap from above). Sizes: dia 8.0 in dia 8.6, 10 long, neck 7.90, arms 3.05 thick. Clearance: radial 0.30; 1.07 lift before the neck touches; neck interference 0.10. Judgement: Very stiff arms with a tiny interference and no lead-in: printed result depends on 0.1 mm tolerance, anything from no hold to very hard to press in (snap force not measurable from the files).
- **Shaft thread / crank thread** (right-hand screw joint, 60 deg, pitch 2). Sizes: external dia 8.00/5.62, 10 long; internal dia 8.69/6.40, 11 deep. Clearance: 0.345 radial at the crests, 0.39 at the roots, 0.33 axial flank play in total; 1.0 left at the hole bottom. Judgement: Loose but printable. Boolean check: no overlap at the seated phase. Pumping direction (clockwise seen from the crank) tightens it, turning backwards loosens it.
- **Shaft shoulder / crank boss end** (axial stop). Sizes: both dia 10; bearing ring only dia 8.69 to 10 = 19 mm2. Clearance: contact when tight (crank z 11 on screw z 193). Judgement: Thin ring with 0.66 mm wall: first place to crack when over-tightened.
- **Handle pin / crank hole** (push fit). Sizes: dia 4.90 in dia 5.00 over 2.0 mm; head dia 6.90 x 1.80 in counterbore dia 7.00 x 2.00. Clearance: radial 0.05 (shaft and head); head sits 0.2 below the face. Judgement: Only 2 mm guide length and 0.05 play: after printing either stuck or loose. A loose pin can fall out towards the screw; no rotation of the handle is provided for.
- **Rotating trough / tub floor** (running gap). Sizes: swept radius 23.0. Clearance: 1.98 (at screw z 2.6). Judgement: Fine; still inner floor of the trough dips only to 3.98 mm above the tub floor.
- **Rotating trough / side walls** (running gap). Sizes: swept radius 23.0 in half width 25.0. Clearance: 2.00 on both sides; 8.1 to the round end wall. Judgement: Enough for the play of the bearings.
- **Rotating trough / funnel cut-out** (running gap). Sizes: R23 in R25 around the same axis. Clearance: 2.00. Judgement: Good, drips fall into tub or funnel.
- **Rotating trough / strut and clip** (running gap). Sizes: trough end at screw z 166.4. Clearance: 1.89 to the strut (point 106.4, 6.8, 98.4); 3.63 axial to the clip; trough start 3.78 axial to the cradle face. Judgement: Smallest gap of the assembly but larger than the axial play.
- **Crank and pin / basin** (running gap). Sizes: arm sweep radius 50, handle circle radius 45. Clearance: arm 24.0, boss 13.0, pin 34 to the nearest basin point. Judgement: No collision; boolean intersection of the real meshes at 6 rotation angles gives 0 mm3.
- **Basin / table** (free standing). Sizes: contact area 8,131 mm2; support outline 168 x 55, only 18 x 22 under the tower. Clearance: handle circle lies 21 to 73 mm outside the footprint in x. Judgement: Critical, see tipping.

## Assembly

**Axis:** The screw axis lies in the plane y = 0 and is inclined 35.0 deg to the table (STEP direction 0.8192, 0, 0.5736; NOT 36 deg). Line: z = 46.759 + 0.70021 * x. The bores of cradle and clip are collinear. Mapping from screw coordinate zs to the basin frame: x = -42.090 + 0.81915*zs, z = 17.287 + 0.57358*zs.

**Stations** on the axis (zs -> x, z): collar end on the pocket wall -15 -> -54.38, 8.68; trough start 0 -> -42.09, 17.29; trough end 150 -> 80.78, 103.32; lip end 166.37 -> 94.19, 112.71; clip 170 to 180 -> 97.16, 114.80 to 105.36, 120.53; flare 185 to 193; shoulder 193 -> 116.00, 127.99; thread end 203 -> 124.20, 133.72; outer crank face 208 -> 128.29, 136.59; pin end 223 -> 140.58, 145.20. Crank: zs = 204 - zc (boss towards the screw). Handle centre at zs 219.5, radius 45: (163.5, 0, 106.3) lowest, (137.7, +-45, 143.2) sideways, (111.9, 0, 180.0) highest.

**Order:** crank can be screwed on first; the screw is pressed into both U-shaped seats from above, perpendicular to the axis; pin inserted from the screw side.

**Axial:** play 0.50 to 0.53 mm (computed with the real cradle mesh against the collar profile). Sliding down is stopped only by the collar end face on the cradle end wall. The clip gives no axial hold; if the collar were not seated the flare would reach the clip only after about 8 mm.

**Clearances** of the turning trough (swept body of revolution against 2.5 million surface points): floor 1.98, side walls 2.00, low end wall 8.1, funnel cut-out 2.00, strut 1.89, clip face 3.63, cradle face 3.78 mm.

**Outlet:** the trough end is over the funnel. Lowest inner edge of the end face by angle before bottom: 50 deg -> (90.8, 14.3, 95.7), 40 -> (92.7, 12.3, 93.7), 30 -> (94.2, 9.7, 92.2), 20 -> (95.3, 6.7, 91.0), 10 -> (96.0, 3.4, 90.3), 0 -> (96.1, 0, 90.0). The last bucket starts to pour about 48 deg before the end reaches the bottom (water level 94.9) and is empty about 10 deg before it. So the water leaves at x 91 to 96, y +14 to +3, height 95 to 90; that is 2.5 to 7.5 mm above the funnel rim (87.5) and 35 to 40 mm above the bowl bottom (55). It leaves on the +y side (right-hand side for a child at the crank) moving towards +y, while funnel centre (y -10) and gutter are on the -y side; the +y funnel wall is only about 8 mm away.

**Direction:** right-hand helix, so the pump lifts when the crank is turned CLOCKWISE seen from the crank; this also tightens the right-hand crank thread.

Overall assembled size about 241 x 140 x 187 mm (x -77.5 to 163.5, height with the crank up).

## How it works

**Method for the pump:** the real screw mesh was voxelised (0.25 mm, z 47 to 112), tilted, and filled to the lowest spill point with a 3D priority flood; repeated every 30 deg over a full revolution. Cross-check with the analytic trough: spill level from a fine 2D flood on the inner surface, volume integrated at 0.1 mm.

**Volume per turn** at the real 35.0 deg: 1.69 ml (analytic), 1.72 to 1.76 ml (voxel on the real mesh, constant over the revolution; voxel values read 1 to 4 % high). Single start, so one bucket = one crank turn. Largest water depth 7.0 mm, largest water section 80 mm2, water spans -68 to +46 deg around the bottom. That is 11 % of the 15.1 ml the trough could hold. The LIP limits it: water spills over the 55 deg lip while the pass back to the previous turn over the shaft is still 4.6 mm higher.

**Same screw at other angles** (analytic / voxel, ml per turn; outlet invert height above tub floor with the same pivot):

- 25 deg: 1.13 / 1.11-1.13; 62.5 mm (lip limits)
- 30 deg: 1.38 / 1.38-1.42; 76.6 mm (lip)
- 35 deg: 1.69 / 1.72-1.76; 90.0 mm (lip)
- 36 deg: 1.77 / 1.79-1.84; 92.6 mm (lip)
- 40 deg: 2.16 / 2.17-2.19; 102.8 mm (lip)
- 45 deg: 2.35 / 2.40-2.45; 114.8 mm (now the pass over the shaft limits); 50 deg: 1.66. Best near 42 deg (2.39).

**Flow:** 1.7 ml/s at 1 turn/s, 3.4 ml/s at 2 turns/s; 100 ml need about 60 turns. The six turns together hold about 10 ml. Static fill is a fair upper value up to 2 turns/s: friction tilts the water surface by only about 0.5 to 1 % (estimate). Sloshing from jerky cranking is not included.

**Lift:** from the tub level to the pouring level 90 to 95 mm above the floor: about 81 mm at 14 mm water depth, about 63 mm at 32 mm. 35 mm of that is lost again as free fall into the bowl.

**Water level for scooping** (first turn at constant pool level, 5 deg steps; mm above tub floor -> ml per turn): below 4.0 nothing; 5 -> 0.005; 6 -> 0.04; 7 -> 0.10; 8 -> 0.23; 9 -> 0.39; 10 -> 0.59; 11 -> 0.84; 12 -> 1.12; 13 -> 1.43; 14 and more -> full 1.69.

**Tub content** with the screw in place: 8 mm 53.8 ml, 10 mm 67.1, 12 mm 80.4, 14 mm 93.7, 16 mm 107, 20 mm 134, 25 mm 167, 30 mm 200, 32 mm (gutter invert) 213, 40 mm (rim) 265 ml. So 94 ml must stand in the tub for full buckets; about 110 ml must be poured in because roughly 13 ml are on the way in screw, funnel and gutter.

**Funnel:** 16.2 ml to the overflow crest, about 9.6 turns of the pump. With a free gutter it never fills.

**Gutter** (Darcy-Weisbach, laminar/turbulent, real ellipse section, channel 8 mm deep): at 1.7 ml/s the depth is 1.3 mm on the flattest long stretch (4.8 % slope, 0.17 m/s) and 0.7 mm on the steepest (35 %, 0.40 m/s); at 3.4 ml/s 1.6 and 0.9 mm; at 10 ml/s 2.8 and 1.7; at 20 ml/s 3.9 and 2.3; at 40 ml/s 5.5 and 3.2 mm. Brim-full capacity 77 ml/s at the flat stretch, 221 at the steepest. It carries the flow easily and is 20 to 45 times oversized. Only the last 5.5 mm have less than 2 % slope.

**Force needed** (estimate, friction 0.3): bearings about 0.8 Nmm, water about 0.2 Nmm, together about 1 Nmm = 0.02 N at the 45 mm handle. The long crank is not needed for force.

**Tipping** (masses and centres from the G-code; z above table): empty 153 g, centre (34.3, -5.4), 46 mm high, 22.1 mm to the nearest support edge, tips at 25 deg tilt. With 100 ml 253 g, (20.9, -3.2), 32 mm, 24.3 mm. With 200 ml 353 g, (15.2, -2.3), 30 mm, 25.2 mm. Brim-full 418 g, (12.9, -2.0), 31 mm, 25.5 mm. Smallest handle force that tips it, worst handle position, empty / 100 ml / 200 ml: sideways to -y 0.18 / 0.33 / 0.48 N; sideways to +y 0.27 / 0.42 / 0.57; tangential in pump direction 0.27 / 0.41 / 0.56; away from the tub +x 0.46 / 0.94 / 1.43; towards the tub 0.91 / 1.33 / 1.75; straight down 0.78 / 1.66 / 2.55; pull along the axis 0.56 / 1.18 / 1.80. Half width of the support outline: 25.6 at x 60, 19.8 at x 70, 13.4 at x 80, 10.2 at x 85, 3.6 at x 90. Rule: tipping force = weight x distance to edge / handle height. A child cannot crank it without holding the tub.

**Bearing loads:** 1 N across the handle gives 1.24 N at the clip and lifts the lower end with 0.24 N; about 0.9 N downwards on the handle lifts the lower end off its seat (weight share there about 0.21 N, estimate).

**Print time,** baseline 0.08 mm: screw 4.30 h / 57.5 g, crank and pin 0.49 h / 3.5 g, basin 6.28 h / 102.6 g = 11.07 h and 164 g per kit; 20 kits = 221 h and 3.3 kg. Main driver is the layer height: mean flow is only 3.1 (screw) and 3.8 mm3/s (basin). Scaling the same paths to 0.20 mm layers gives about 108 + 218 + 9 min = 5.6 h (estimate; sliced later: 6.35 h, see [print-rules](print-rules.md)); the rest must come from geometry. Support is 9.6 % of the filament for the screw and 3.9 % for the basin.

**Extra data for the redesign** (voxel flood, idealised sections, +-3 %, ml per revolution at 30/35/40 deg; shaft r 4 unless noted):

Original section with the lip extended to 65 deg 2.0/2.4/3.0; 75 deg 2.7/3.2/3.4; 85 deg 3.5/4.1/3.4; 95 deg 4.2/4.3/3.4.

Closed tube, outer R23, flat blade, pitch 25: one start 9.4/7.2/5.3, two starts 12.2/10.6/8.9.

Closed tube R23, blade falling outward at 45 deg: pitch 25 one start 14.2/13.1/12.0, two starts 16.1/15.7/15.1; pitch 35 one start 14.7/12.8/10.6, two starts 19.5/18.4/16.7.

Closed tube R18, 45 deg blade: pitch 25 one start 7.0/6.1/5.2, two starts 8.6/8.1/7.5; R15 pitch 20 one start 3.9/3.4/2.9, two starts 4.6/4.4/4.0.

Intake of such a closed tube at 35 deg, rim 2 mm above the floor, by water depth 14/16/20/24/28 mm: R23 pitch 25 0.6/1.1/2.5/4.6/7.1; R18 pitch 25 0.5/0.8/2.0/3.7/5.9; R15 pitch 20 0.5/0.9/1.9/3.2/3.3 ml.

Open trough that prints upright without support (floor rising outward 45 deg from a dia 16 core, wall w parallel to the axis, lip leaning 45 deg inward by l, 1.3 thick, R23, pitch 25): w8/l4 3.5/4.3/3.1 with about 8 mm open slot; w12/l4 5.4/5.3/3.1 with about 4 mm slot. With a thin dia 10 core only 3.7/2.4/0.9.

## Weak points

- **The pump lifts very little water: 1.7 ml per turn, a trickle in the gutter** (high). Static fill on the real mesh 1.69 to 1.76 ml at 35 deg = 11 % of the trough volume; spills over the 55 deg lip although the pass to the previous turn is 4.6 mm higher; film in the 8 mm deep gutter is about 1.3 mm.
- **Tips over at the slightest sideways push on the crank** (high). 0.18 N empty, 0.33 N with 100 ml, 0.48 N with 200 ml at the handle; handle circle 109 to 182 mm above the table and 21 to 73 mm outside the footprint; tower foot only 18 x 22 mm.
- **Far too long to print for a give-away** (high). 11.07 h and 164 g per kit, 221 h for 20 kits; 573 + 233 + 1,572 layers at 0.08 mm; mean flow 3.1 to 3.8 mm3/s.
- **Screw must be printed lying with support and hardly touches the bed** (high). 26 mm2 bed contact, 5,650 mm2 overhang flatter than 45 deg, 5.5 g support, 37 min support extrusion (about 69 min with travel); support marks on trough, bearing surface and thread.
- **Horseshoe gutter causes all the basin support, widens the part and pulls it to one side** (high). 2,388 mm2 underside flatter than 45 deg, 4.0 g support, 51 min gutter + about 55 min support; part 116.7 mm wide instead of 55; centre of mass at y -8.4; 20 to 45 times more capacity than needed; a support tree stands inside the covered mouth.
- **Crank boss is paper-thin at the thread mouth** (high). 0.66 mm wall at the end that is pressed against the shoulder, 19 mm2 contact ring, layers across the load.
- **Lower end of the screw can jump out while cranking** (medium). Both seats are open at the top, 0.94 to 1.07 mm lift before the 0.10 mm neck interference acts; about 0.9 N down on the handle lifts the lower end.
- **Snap fits depend on 0.1 mm and have no flexible arms** (medium). Neck 7.90 for a dia 8.0 shaft, clip arms 3.05 thick, no lead-in at the clip.
- **Handle is too thin and short for children and its fit is a gamble** (medium). Dia 4.9 x 15 mm, does not turn, 0.05 mm radial play over 2 mm length, can fall out on the screw side.
- **Small M8 x 2 thread is fiddly and the weakest section of the shaft** (medium). Root dia 5.62: about 13 MPa bending at 10 N on the handle before notch effect (calculated); 0.33 mm flank play, loosens when turned backwards.
- **More than a third of the lift is wasted** (medium). Outlet at 90 to 95 mm, bowl bottom at 55 mm: 35 to 40 mm free fall; each screw turn costs 25 mm length and 14.3 mm height, so about 2.4 turns plus tower height do nothing.
- **Solid tower and thin strut cost time without function** (medium). Tower 48 cm3 = 1/3 of the part volume, 14.8 g, 34 min; strut and clip 41 min for 2.6 g because of the minimum layer time.
- **Funnel is placed off-centre to the wrong side** (low). Water leaves at y +3 to +14 moving to +y, funnel spans y -42.5 to +22.5. Estimated stream (up to 0.25 m/s) hits the +y wall only about 6 mm below the rim at 1 turn/s, splashes likely when cranked fast.
- **Needs a lot of standing water and has no fill mark** (low). Full buckets only from 14 mm = 94 ml in the tub; 0.23 ml per turn at 8 mm; 27 ml below 4 mm can never be pumped.
- **Water may seep into the hollow tower** (low). Funnel bowl skin is only 9 x 0.08 = 0.72 mm above 15 % infill (possible, not verified).

## Ideas

- **Closed-tube screw: shaft, outer tube and a helical blade that falls outward at 45 deg, printed upright.** Benefit: No support in either upright direction, watertight and stiff. At 35 deg: dia 46 13.1 ml per turn (7.8 times today), dia 36 6.1 ml, dia 30 (pitch 20) 3.4 ml = still twice today with much less material. Risk: Water is hidden unless printed in translucent filament; needs deeper water (dia 36: 2.0 ml at 20 mm depth, 3.7 at 24, 5.9 at 28) or an open scoop at the lower end; tall print.
- **Open trough that supports itself: thick core (dia 16), floor rising outward at 45 deg, short wall, lip leaning 45 deg inward, printed upright.** Benefit: Children still see the water; 4.3 ml per turn at 35 deg with an 8 mm slot, 5.3 ml with a 4 mm slot (2.5 to 3 times today), no support. Risk: Slender upright print on a small foot, needs a brim or wide end collar; quality of long 45 deg overhangs; a thin core ruins the capacity.
- **If the original look must stay: only extend the lip from 55 to 75-85 deg.** Benefit: 3.2 to 4.1 ml per turn instead of 1.7 at the same outer size and pitch. Risk: Still needs support when printed lying; trough harder to look into and to clean.
- **Shorten the lift: let the trough end only 10 to 15 mm above the bowl, i.e. drop about 1.5 turns.** Benefit: About 37 mm shorter screw, about 21 mm lower crank and tower: less time, less tipping. Risk: Less impressive height; the bowl must stay high enough for the return channel (today 23 mm drop).
- **Replace the horseshoe by a short chute on the +y side, inside the footprint, with a 45 deg V-shaped underside; move the catch bowl to y +5 to +15.** Benefit: Removes all basin support (4 g, about 55 min) and most of the gutter time (51 min), part about 55 to 60 mm wide instead of 117 so several fit on one plate, water runs in with its own momentum. Risk: Loses the playful loop; the stream must not hit the turning screw; 5 % slope is enough hydraulically but small streams may bead on PLA.
- **Give the base a wide flat foot under the crank with a place for the second hand, and shorten the crank to 15-20 mm radius.** Benefit: Tipping force grows with weight x edge distance / handle height; only about 1 Nmm is needed, so a small crank is enough (0.05 to 0.07 N). Risk: Foot adds plate area and first-layer time; geometry alone does not reach 2 N, holding by hand stays necessary.
- **Replace thread and pin by a form-fit push joint (square, hex or D) with a click, or print the crank as one piece with the shaft; handle knob about dia 12 x 25-30 mm.** Benefit: No thread for small hands, nothing loosens when turned backwards, fewer loose parts, no 0.66 mm wall. Risk: Fit needs a printed tolerance test; one-piece crank conflicts with upright printing of the screw.
- **Lower bearing as a blind socket into which the shaft end is slid first, upper bearing as a snap with slim flexible arms, lead-in and 0.3 to 0.4 mm real interference.** Benefit: Lower end cannot jump out, snap feels the same on every printer, still tool-free. Risk: Needs room to tilt the screw in; thin arms can break if printed across the layers.
- **Open or shell-like tower whose back wall grows directly into the upper bearing instead of a solid column plus thin strut.** Benefit: Attacks 34 min tower + 41 min strut and 17 g; no cavity that can fill with water. Risk: Stiffness against sideways cranking must be checked.
- **Walls in whole line widths (0.84, 1.26 or 1.68 mm) and 0.20 to 0.28 mm layers.** Benefit: Same geometry at 0.20 mm: about 5.6 h instead of 11 h (estimate; sliced later: 6.35 h). Avoids solid and gap infill in 2.0 and 2.5 mm walls (49 min in the screw alone). Risk: Watertightness must be tested at 0.84 mm; coarser steps on shallow channel floors.
- **Smaller and lower tub with a moulded fill mark.** Benefit: Today 110 ml are enough but the tub holds 265 ml; walls cost 100 min and 37 g; a mark at 16 to 20 mm (107 to 134 ml) guarantees full buckets. Risk: Less water means less ballast against tipping; low walls splash more.

## Still unknown

- Real snap and push-fit behaviour: the files show 0.10 mm neck interference and 0.05 mm pin play, but not how the printed parts turned out or whether pins were glued.
- Whether the printed basins leaked (tub walls, funnel bowl into the hollow tower) and whether the support inside the covered gutter mouth was always removed.
- How much water was used in the workshop, whether children held the tub, and whether pumps actually tipped over.
- Real delivery at 1 to 2 turns per second: all volumes are static; sloshing, jerky cranking and drops staying on the plastic were not simulated or measured.
- Wetting of PLA by the thin stream (bead or film) in the gutter and on new, coarser layers.
- Friction of the bearings and of the base on the table; torque values assume a coefficient of 0.3.
- Forces a child really applies to the crank; only the tipping limits are computed, not the load.
- Print time at other layer heights was scaled from the baseline paths, not re-sliced; time per region is my own allocation from path length and speed, scaled to the slicer total.
- The baseline was sliced with a newer Bambu Studio (02.08) than the project file (02.01); the real print times of the original parts are not documented.
- Exact loft curves of tower and strut and the small blends between tower and tub were only captured as section dimensions (ellipse fit error up to 0.5 mm); they carry no function.
- Intake level for the open self-supporting trough variant was not computed; for the closed tube it was, with a plain cut end only.
