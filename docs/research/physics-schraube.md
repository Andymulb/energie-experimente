# Screw pump: how much water can it lift?

Bucket model of an open trough, checked against published screws, and the search for a shape that prints without supports.

## Findings

**Published optimum for the classic screw (flat flights, closed outer cylinder): the best core radius is 0.54 of the outer radius for any number of flights; the best pitch depends on inclination and number of flights. More flights give more water per turn.**

- Numbers: Table 1 of the paper (radius ratio rho, pitch ratio lambda = P*tan(theta)/(2*pi*Ro), lambda*nu, filled share nu): 1 flight 0.5358 / 0.1285 / 0.0361 / 0.2811; 2 flights 0.5369 / 0.1863 / 0.0512 / 0.2747; 3 flights 0.5357 / 0.2217 / 0.0598 / 0.2697. Volume per turn = 2*pi^2*Ro^3/tan(theta)*(lambda*nu). My conversion for OD 46 mm, zero wall thickness, 35 deg: core dia 24.6 mm; 1 flight P 26.5 mm 12.4 ml; 2 flights P 38.4 mm 17.6 ml; 3 flights P 45.8 mm 20.5 ml. One flight at 25/30/40/45 deg: P 39.8/32.2/22.1/18.6 mm, 18.6/15.0/10.3/8.7 ml. This is the theoretical ceiling, only reachable with a closed tube. Buckets exist only while P < 2*pi*Ro/tan(theta).
- Source: Rorres 2000, The Turn of the Screw, J. Hydraul. Eng. 126(1) 72-80, full text read: https://math.nyu.edu/Archimedes/Screw/optimal/screw.pdf.
- Confidence: High.

**Nagel's Screw Pump Handbook (read only as cited by others) gives larger pitches than today's 25 mm.**

- Numbers: Core radius/outer radius 0.45 to 0.55. Pitch 2.4 Ro below 30 deg, 2.0 Ro at 30 deg, 1.6 Ro above 30 deg; for Ro 23 mm that is 55 / 46 / 37 mm. Maximum speed n = 50/D^(2/3) rpm (D in m) = 389 rpm for D 46 mm, so it does not limit hand cranking.
- Source: Rorres 2000 p.73 and 77 (URL above); YoosefDoost and Lubitz 2021 eq. 5 and 15: https://www.mdpi.com/1996-1073/14/22/7812/htm.
- Confidence: High.

**Steep inclination costs capacity; the usual range is 22 to 40 deg, about 30 deg being the common value.**

- Numbers: Manufacturer table, 17 sizes D 400 to 5000 mm: capacity at 35 deg = 0.78 and at 38 deg = 0.67 of the 30 deg value (mean, my calculation). My model for 3 flights gives 0.84/0.72 at P/D 1.0 and 0.74/0.58 at P/D 1.2, so it brackets the industry data. The 2020 review warns that capacity falls markedly above about 30 deg and that below about 20 deg the screw gets long.
- Source: https://www.spaansbabcock.com/products/screw-pumps/quick-selection/; brochure (22 to 40 deg) https://spaansbabcock.com/de/spaans-babcock-schneckenpumpe-de-2; review https://www.mdpi.com/2071-1050/12/18/7352/htm.
- Confidence: High.

**Filling point: buckets fill completely only when the lower water level reaches the top edge of the core at the start of the flights. More water does not help, and air must be able to enter.**

- Numbers: Brochure drawing: FP (filling point) = 100 % capacity, level with the top edge of the core tube at the lower end of the flights; TP (touch point) = 0 %. KSB: submerge at least half the diameter of the first screw passage. Bernoulli 1738, sect. IX, art. VII: immerse up to the highest point of the first winding, not the whole base, or air cannot enter the channel.
- Source: https://spaansbabcock.com/de/spaans-babcock-schneckenpumpe-de-2 p.7; https://www.ksb.com/en-global/centrifugal-pump-lexicon/article/archimedean-screw-pump-1117986; https://www.17centurymaths.com/contents/danielbernoulli/hydrodynamics9.pdf.
- Confidence: High.

**At this size a screw turning in a fixed trough would leak about as much as it lifts. A trough that is part of the screw has no gap leakage at all, so the present principle is right.**

- Numbers: Nagel: Q_gap = 2.5*G*D^1.5 (m, m3/s). For D 46 mm: G 0.2 mm 296 ml/min, 0.4 mm 592 ml/min; Nagel's usual gap 0.0045*sqrt(D) = 0.97 mm gives 1435 ml/min. The recommended screw lifts 395 ml/min at 60 rpm. Gap flow grows with R^2, total flow with R^3, so small screws suffer most. The formula is for full-size screws; using it at 46 mm is an extrapolation.
- Source: Review eq. 13 and 14: https://www.mdpi.com/2071-1050/12/18/7352/htm; scaling statement: Straalsund, Harding, Nuernbergk, Rorres, https://www.osti.gov/servlets/purl/1608812.
- Confidence: Medium.

**In a closed tube a flight that climbs outwards holds slightly less water than a flat one, and a flight that falls outwards slightly more. The 45 deg cone is therefore a print-driven choice, not a hydraulic one.**

- Numbers: Published volume per turn (4 flights, Ro 95.7, Ri 47.8, pitch 191.4 mm, 24 deg, blade 5.1 mm): strake 1.911 l, flat 1.873 l, reverse strake 1.780 l. My model: falling outwards 1.916, flat 1.865, climbing outwards 1.776 l (+0.3 / -0.4 / -0.2 %), which also shows which way each shape leans.
- Source: https://www.osti.gov/servlets/purl/1608812 Table 1 and 2; strake equations from https://patents.google.com/patent/US10030627B2/en.
- Confidence: High.

**My static bucket model is validated: it reproduces the published dimensionless optimum of the classic screw and agrees with an independent 3-D voxel flood fill for open troughs.**

- Numbers: Rorres 1 flight at his optimum: lambda*nu 0.03612 against 0.0361 (+0.06 %), nu 0.2811 against 0.2811; my own search finds the optimum at rho 0.5358, lambda 0.1285 (identical). 2, 3, 4, 8 flights within 0.08 %. Vitruvius screw 0.1703 against 0.1703. Hall 2024 (Caltech): blade screw 0.04604 against 0.0460 m3 (+0.08 %), round tube 1.039 against 1.041 Rc^3 (-0.15 %, with his elliptical section). Voxel flood fill (0.28 to 0.45 mm) of 16 open or closed sections: wall-limited cases within about 2 % (original section 6 %, coarse grid); shaft-limited cone cases read up to 26 % high on coarse grids and converge on refinement (1.21 against 1.23 ml; 1.44 against 1.39 ml). Not reproduced exactly: the patent's gain of 6.2 % for a 2-flight optimum strake (mine 7.3 %).
- Source: Hall 2024, Caltech CE Report 2024-02: https://authors.library.caltech.edu/records/y9skc-3z683; Rorres 2000; own calculation.
- Confidence: High.

**The existing screw can lift only about 1.7 ml per turn, because its low curled wall overflows. The pitch is not the main problem.**

- Numbers: Measured from STEP: right-handed, 1 start, pitch 25.0, 6 turns (z 0 to 150), shaft dia 8, OD 46, wall 2.0 mm, flat floor r 4 to 14, inner curl r 7 about (r 14, z 9), lip inner edge r 18.0/z 14.7, outer edge r 19.2/z 16.4; axial gap between turns 8.63 mm; solid volume 48.05 cm3; axis inclination in the basin exactly 35.000 deg. Model at 35 deg: 1.69 ml/turn, overflows at the lip, deepest water 7.0 mm; 30 deg 1.38, 40 deg 2.16, 45 deg 2.35 ml. A meniscus standing 1 or 2 mm above the lip would give 2.16 or 2.70 ml. Full from a basin level 3.8 mm below the axis at the trough start. Printed lying down today: 4.30 h, 57.5 g at 0.08 mm layers. Basin free water area 6963 mm2 (10 ml = 1.44 mm of level).
- Source: STEP and STL of the kit (read only), slicing of the original project, own calculation.
- Confidence: High.

**Volume per turn with TODAY'S 8 mm shaft (OD 46, wall 1.26, wall as high as a 6 mm axial gap allows): the round tube is best at every inclination, and the 45 deg cone is very poor because water runs back along the wedge at the thin shaft.**

- Numbers: ml/turn as a flat / b cone 45 / c round tube, for 25 | 30 | 35 | 40 | 45 deg. P16: .25/.55/3.45 | .34/.94/3.36 | .45/1.63/3.25 | .59/1.02/3.13 | .77/.14/3.00. P20: .63/1.31/6.31 | .87/2.18/6.05 | 1.15/1.89/5.76 | 1.50/.56/5.43 | 1.95/0/5.02. P25: 1.43/2.81/8.80 | 1.96/3.14/8.14 | 2.61/1.23/7.33 | 3.41/.18/6.24 | 3.40/0/4.96. P30: 2.64/4.97/8.74 | 3.62/2.39/7.82 | 4.82/.73/6.63 | 4.03/.09/5.28 | 2.92/0/3.89. P36: 4.70/4.24/8.37 | 6.47/1.67/7.20 | 4.82/.45/5.81 | 3.46/.06/4.35 | 2.41/0/2.95. P40: 6.49/3.65/8.12 | 6.31/1.30/6.77 | 4.43/.38/5.27 | 3.11/.04/3.77 | 2.11/0/2.39. P45: 8.51/3.02/7.75 | 5.72/1.08/6.22 | 3.98/.31/4.62 | 2.71/.03/3.09 | 1.78/0/1.78. Best (b) with the 8 mm shaft: 5.17 ml P30.5 h24 | 3.46 P23 h16.5 | 2.24 P17.5 h11 | 1.30 P14 h7.5 | 0.30 P14 h7.5.
- Source: Own model.
- Confidence: High.

**Volume per turn when the core diameter may be chosen freely (same OD, wall and 6 mm gap, straight wall).**

- Numbers: ml/turn a / b / c for 25 | 30 | 35 | 40 | 45 deg. P16: .25/.55/3.15 | .34/.94/3.07 | .45/1.63/2.97 | .59/2.44/2.87 | .77/2.99/2.75. P20: .63/1.31/6.14 | .87/2.18/5.89 | 1.15/3.32/5.61 | 1.50/4.07/5.29 | 1.95/4.18/4.91. P24: 1.24/2.46/8.28 | 1.70/3.90/7.76 | 2.26/5.04/7.15 | 2.96/5.23/6.40 | 3.86/4.65/5.39. P30: 2.64/4.97/8.74 | 3.62/6.63/7.82 | 4.82/6.96/6.75 | 6.01/5.84/5.66 | 5.42/4.04/4.57. P36: 4.70/7.85/8.37 | 6.47/8.71/7.25 | 7.85/7.27/6.10 | 6.42/4.97/4.96 | 4.46/3.29/3.85. P40: 6.49/9.56/8.12 | 8.72/9.27/6.90 | 8.25/6.65/5.70 | 5.75/4.45/4.53 | 3.89/2.86/3.42. P45: 9.24/11.34/7.76 | 10.32/8.91/6.47 | 7.38/5.92/5.22 | 5.00/3.84/4.03 | 3.26/2.38/2.93. Best core radius for (b) grows with P and angle: at 35 deg 5.5 mm (P20), 8 (P24), 11.5 (P30), 15 (P36).
- Source: Own model; maxima at 30 and 35 deg confirmed by voxel flood fill.
- Confidence: High.

**Which cross-section gives the most water per turn: with the thin 8 mm shaft the round tube; with a free core the flat flight at 30 to 45 deg and the cone at 25 deg. The cone is only 10 to 15 % behind the flat flight and, unlike it, prints upright without support.**

- Numbers: Best values 25/30/35/40/45 deg. (a) flat: 9.24 / 10.32 / 8.37 / 6.74 / 5.56 ml. (b) cone 45: 11.34 / 9.28 / 7.43 / 5.84 / 4.70 ml. (c) round tube: 8.98 / 8.20 / 7.33 / 6.45 / 5.58 ml (tube OD 19 / 19 / 18.3 / 17 / 16, P 26 / 26 / 25 / 23.5 / 22.5). Values at P45 are at the edge of the calculated pitch range. A true round tube is not support-free: a strip 11 to 15 mm wide on its underside is flatter than 45 deg.
- Source: Own model.
- Confidence: High.

**Best pitch and wall height for (b), cone 45 deg with a straight wall and a gap of at least 6 mm. The maximum needs very tall walls and as much plastic as today's screw, so a lower wall is the sensible choice.**

- Numbers: Maximum volume, h = wall height above the corner of floor and wall: 25 deg 11.3 ml P45 core 22 h38.5; 30 deg 9.28 ml P42 core 28 h35.5; 35 deg 7.43 ml P34 core 28 h27.5; 40 deg 5.84 ml P30 core 30 h23.5; 45 deg 4.70 ml P25 core 30 h18.5. These need 43 to 47 cm3 per 150 mm at wall 1.26. Sensible: at 35 deg, P40, core 24, wall 0.84: h 8 1.05 ml, h 12 2.24, h 16 3.72, h 20 5.49, h 24 5.71, h 28 5.71 ml; above about h 21 water runs back round the core and extra wall is useless. h 20 needs 23.7 cm3 per 150 mm and leaves a 19.7 mm gap. At 30 deg: h 16 2.82, h 20 4.28, h 24 5.97, h 28 7.86 ml.
- Source: Own model.
- Confidence: High.

**A lip that leans inwards at 45 deg at the top of the wall is the most effective printable feature: at the same total height it adds 44 to 96 % water for no extra plastic.**

- Numbers: P40, core 24, total height 16 mm, wall 0.84: straight wall 2.82 ml (30 deg), 3.72 ml (35 deg); 11 mm vertical + 5 mm lip 5.53 ml (30 deg), 5.37 ml (35 deg); plastic 21.9 against 22.4 cm3 per 150 mm. Lip 3 / 5 / 7 mm at 30 deg: 4.54 / 5.53 / 6.28 ml. Closing the roof completely to the core (a printable closed tube) adds only 0 to 5 % and hides the water.
- Source: Own model.
- Confidence: High.

**The core diameter decides whether the cone section works; pitch hardly matters as long as the lip and not the core sets the water level.**

- Numbers: P40, wall 11+5 lip, 35 deg, core dia 8 / 12 / 16 / 20 / 22 / 24 / 26 / 28: 0.42 / 0.99 / 2.44 / 4.08 / 4.79 / 5.37 / 5.75 / 5.23 ml. Same at 30 deg: 1.40 / 2.97 / 4.89 / 6.27 / 5.91 / 5.53 / 5.12 / 4.66 ml. Pitch 25 to 50 mm at 30 deg (core 24): 5.45 to 5.61 ml, practically constant; at 35 deg 6.2 ml up to P34, then 5.37 at P40 and 4.65 at P45. Floor angle 30 / 40 / 45 / 50 deg at 30 deg inclination: 4.66 / 5.19 / 5.53 / 5.95 ml. Wall 0.84 / 1.26 / 2.0 mm: 5.53 / 5.31 / 4.91 ml.
- Source: Own model.
- Confidence: High.

**Water per plastic: for the same lift, inclinations from 25 to 35 deg are about equal, two starts bring nothing at low plastic, and the printable cone section with lip and fillet matches or beats a round tube.**

- Numbers: Best ml/turn for a lift of 86 mm, wall 0.84, trough and core, at most 20 cm3 | 25 cm3: 25 deg 4.40 | 7.17; 30 deg 4.64 | 7.06; 35 deg 4.53 | 6.33; 40 deg 4.14 | 5.58; 45 deg 3.65 | 4.88. Two starts 25 cm3: 6.70 ml (30 deg), 6.35 ml (35 deg); an advantage only from about 30 cm3. Round tube P24 OD 17.4: 7.88 ml at 29.5 cm3 per 150 mm (35 deg); cone with lip and 2 mm fillet: 8.60 ml at 30 cm3.
- Source: Own model; plastic = wall area times wall thickness, not sliced.
- Confidence: Medium.

**Verified round-number section: OD 46, hollow core dia 22, lead 36, floor cone 45 deg, root fillet r 2, wall 11 mm vertical plus 5 mm lip at 45 deg.**

- Numbers: Wall 0.84: 6.59 ml/turn at 35 deg (3.9 times today), 5.72 ml at 30 deg; wall 1.26: 6.33 / 5.50 ml. Voxel check 6.50 / 5.63 ml. Against inclination 20/25/28/30/32/35/36/38/40/45/50 deg: 4.12 / 4.91 / 5.39 / 5.72 / 6.05 / 6.59 / 6.58 / 5.74 / 4.92 / 2.99 / 1.51 ml. Against lead at 35 deg 28/32/36/38/40/44: 6.50 / 6.54 / 6.59 / 6.63 / 6.38 / 5.76 ml. Axial gap 14.7 mm at the lip edge, 24.7 mm at the outside. Deepest water 13.2 mm. Plastic for 150 mm of screw incl. core: 25.0 cm3 (0.84) or 36.2 cm3 (1.26). 4.2 turns per 150 mm. Water torque 0.21 N mm per bucket, below 1 N mm in total, so friction decides the cranking force.
- Source: Own model and voxel check.
- Confidence: High.

**The basin level is a strong lever: with water only up to the axis the recommended screw lifts less than half a bucket.**

- Numbers: Recommended section at 35 deg, basin level relative to the axis height at the start of the trough: -6 mm 0.5 ml, -3 1.35, 0 2.5, +3 3.9, +6 5.3, +9.1 mm full 6.6 ml. At 30 deg full from +3.5 mm (0: 3.9 ml). Lowest point of the trough is 12.6 mm below that axis point, so with 2 mm clearance the axis sits 14.6 mm above the floor there and full buckets need 23.7 mm of water while running (20.0 mm at 30 deg). About 28 ml in 4.2 buckets lowers the present basin by about 4 mm, plus funnel and gutter content. Confirmed by following one bucket through a turn (within about 1 %).
- Source: Own model.
- Confidence: High.

**Hand speed is far below the handbook limit, but the static fill becomes optimistic above roughly 100 to 120 rpm at this small radius.**

- Numbers: Rim speed at 60/90/120 rpm 0.145/0.217/0.289 m/s; possible run-up v^2/2g 1.1/2.4/4.3 mm; centrifugal/gravity 0.09/0.21/0.37. Static flow of the recommended section: 395 ml/min at 60 rpm, 790 ml/min at 120 rpm. The threshold is my estimate, not a measurement.
- Source: Own calculation; limit formula from Rorres 2000 and https://www.mdpi.com/1996-1073/14/22/7812/htm.
- Confidence: Medium.

**A sharp 45 deg wedge between core and floor is close to wicking water along the corner; a 2 mm fillet removes the risk and allows a better core/pitch choice.**

- Numbers: Water climbs along a corner of opening angle a when contact angle + a/2 < 90 deg, i.e. below 67.5 deg for a 45 deg wedge. PLA measured 70.7 +/- 2.4 deg (intrinsic), 71 to 84 deg on printed top faces: only about 3 deg margin on clean PLA, detergent would remove it. Fillet r 2 at equal plastic: 5.44 instead of 5.12 ml (21.5 cm3) and 6.89 instead of 6.29 ml (25 cm3) at 35 deg after re-optimising; r 4 and more loses water.
- Source: https://arxiv.org/pdf/1903.11522 eq. 1; Kingman and Dymond 2022 https://cris.brighton.ac.uk/ws/files/32619332/1_s2.0_S2405830022000568_main.pdf; own calculation.
- Confidence: Medium.

**The 45 deg cone section with 45 deg lip prints upright without support; the helix slope even helps a little.**

- Numbers: Facet check on swept test meshes (P34 core 24 and P40 core 20): steepest overhang 44.3 and 44.1 deg from vertical, 0 % of the area above 46 deg, meshes watertight. A flat radial flight would be about 80 deg from vertical at the rim. Orientation: right-handed helix, so turning the crank clockwise as seen from the crank end lifts the water.
- Source: Own calculation; rotation sense consistent with Rorres 2000 p.74.
- Confidence: High.

**Alternative that holds more water per plastic but hides it: closed outer tube with diamond windows and a floor falling outwards at 45 deg (printable because the tube carries the floor).**

- Numbers: 35 deg, P45, core only 8 mm, wall 0.84, tube wall closed up to 34 mm above the floor corner, window band about 9 mm: 8.35 ml/turn (voxel 8.24), about 25 cm3 per 150 mm, full from 0.8 mm below the axis. Only about a fifth of the outside is open.
- Source: Own model.
- Confidence: Medium.

## Design rules

- **Core diameter:** 22 mm, hollow (20 to 24 mm allowed); taper at 45 deg down to the bearing journals. *Why:* With the 8 mm shaft water runs back along the wedge between shaft and cone: 0.4 ml instead of about 5 ml per turn at P40 and 35 deg.
- **Lead (pitch):** 36 mm, single start, right-handed; 28 to 38 mm is equally good at 35 deg (6.5 to 6.6 ml), 40 mm costs 3 %, 44 mm 13 %. *Why:* The lip sets the water level, so a longer pitch costs no water but saves turns and plastic and opens the view. Beyond about 38 mm water runs back round the core.
- **Floor:** Cone climbing outwards at 45 deg, wall thickness measured normal to the cone, root fillet r 2 mm at the core (not more than 3). *Why:* Steepest overhang about 44 deg from vertical, so no support. The fillet stops water wicking along the sharp corner and reduces the notch at the core.
- **Outer wall:** 11 mm vertical above the inner corner of floor and wall, then a lip leaning inwards 5 mm and rising 5 mm (45 deg). *Why:* The lip nearly doubles the water at the same height at 30 deg and adds 44 % at 35 deg. Without a lip use a straight wall of 20 mm (5.5 ml at 35 deg, P40, core 24); more than about 21 mm is useless there.
- **Viewing gap:** At least 6 mm; the recommended section leaves 14.7 mm at the lip edge and 24.7 mm at the outside. *Why:* Children look over the lip onto the water. Filling the gap down to 6 mm would only buy water with much more plastic.
- **Wall thickness:** 0.84 mm (2 lines) to 1.26 mm (3 lines). *Why:* Water per turn changes only 4 % (6.59 against 6.33 ml), plastic changes from 25 to 36 cm3 per 150 mm. Tightness and strength should decide, not hydraulics.
- **Inclination:** Keep 35 deg (30 to 36 deg is safe); do not exceed 36 deg with this section. *Why:* 5.7 ml at 30, 6.6 at 35, then about 0.4 ml less per degree (4.9 at 40, 3.0 at 45). At equal lift and plastic 30 deg gives no real advantage and needs a longer basin.
- **Number of starts:** One. *Why:* Two starts only pay above about 30 cm3 of plastic, and a single spiral is easier to follow by eye.
- **Trough and screw:** One part, no fixed trough. *Why:* No gap leakage. A 0.4 mm gap would leak roughly 600 ml/min by the handbook formula, more than the 395 ml/min lifted at 60 rpm.
- **Basin water level:** At least 9 mm above the axis at the start of the trough = 24 mm deep with 2 mm clearance under the screw (35 deg); plan about 30 mm at rest. *Why:* At axis height the bucket is only 40 % full. Each mm of level is worth about 0.4 to 0.5 ml per turn. Water in the buckets, funnel and gutter lowers the basin by several mm.
- **Start of the trough:** As far down as possible; the axis can be 14.6 mm above the floor at the trough start (35 deg). *Why:* The cone lifts the rim away from the floor, so the screw can sit lower than today and needs less water depth.
- **Outlet position:** At 35 deg the water leaves at a lowest point 11.8 mm below and 21.9 mm beyond (horizontally, towards the tower) the axis point where the trough root ends. *Why:* The funnel rim must lie lower than this point and reach far enough. The trough end swings through this position on every turn.
- **Trough length:** Length = lift / sin(35 deg); 150 mm gives 86 mm lift and 4.2 turns. *Why:* Extra turns add no flow, only lift and plastic.
- **Flow for sizing funnel and gutter:** About 400 ml/min at 60 rpm, 800 ml/min at 120 rpm. *Why:* Four times the water of the present screw; the present return gutter must be checked against it.
- **Crank and shaft load:** Water torque below 1 N mm in total. *Why:* Bearing friction and children's side loads decide the design, not the water. A 22 mm core is far stiffer than the 8 mm rod.

## Recommendation

Rebuild the screw as one upright-printed part with an open gutter on a thick hollow core: OD 46 mm, core OD 22 mm, right-handed, one start, lead 36 mm, floor as a 45 deg cone climbing outwards, 2 mm fillet at the core, outer wall 11 mm vertical plus a 5 x 5 mm lip leaning inwards at 45 deg, wall 0.84 to 1.26 mm. At the existing 35 deg it lifts 6.6 ml per turn (0.84 mm wall) or 6.3 ml (1.26 mm) in the static model, against 1.7 ml for the present screw, about four times as much. It needs 25 or 36 cm3 of plastic for 150 mm of screw including the core (present screw 48 cm3 solid volume), leaves 14.7 mm of clear view between the turns and needs no support.

Do not simply swap the present flat floor for a 45 deg cone on the 8 mm shaft: that would lift only 0.4 ml at a 40 mm pitch and at best 2.2 ml (pitch 17.5, wall 11 mm), because the water runs back along the shaft.

Variants at 35 deg, wall 0.84, fillet 2: lighter = lead 40, core 22, wall 9+5: 5.6 ml, 22.4 cm3, gap 21 mm. More water = lead 36, core 22, wall 13+5: 7.3 ml, 25.9 cm3, gap 13 mm. Simplest shape without a lip = lead 40, core 24, straight wall 20 mm, no fillet: 5.5 ml, 23.7 cm3, gap 20 mm. If the basin is redesigned for 30 deg anyway: lead 40, core 20, wall 11+5: 6.1 ml, 22.7 cm3, and only 21 mm of water depth.

Design the basin around the water level, because that decides whether the buckets fill: water at least 9 mm above the axis at the trough start while running (24 mm deep with 2 mm clearance under the screw), about 30 mm at rest. Place the funnel under the point 12 mm below and 22 mm beyond the upper end of the trough root. Before printing 20 pieces, print one screw and weigh the water of 20 turns at about 60 rpm; 110 to 130 ml would confirm the model.

## Still unknown

- No measurement exists for a screw of this size: all volumes are static fill (slow turning). Loss from sloshing, late filling and water left clinging inside is not modelled; the 100 to 120 rpm threshold is an estimate.
- Nagel's handbook and Nuernbergk and Rorres 2013 could not be opened (paywalled or not online). Nagel is quoted from Rorres 2000 and two open reviews; from the 2013 paper I have only the bibliographic details and other authors' descriptions, no numbers.
- A lab study of small screw pumps (J. Hydraul. Eng., DOI 10.1061/(ASCE)HY.1943-7900.0001786) and a 2025 study on gap leakage in a lab-scale pump were not accessible (403, bot check), so I cannot say how far small screws deviate from the static model in practice.
- Nagel's leakage formula is empirical for full-size screws; the 592 ml/min at a 0.4 mm gap is an extrapolation and only shows the order of magnitude.
- Surface tension: a meniscus may hold water 1 to 2 mm above the lip, which would add water (the original would rise from 1.7 to 2.2 or 2.7 ml). It is not included in any table.
- Print times were not calculated. Plastic figures are wall area times thickness without bearing ends, crank thread and infill. The recommended part still has to be sliced.
- Watertightness and strength of 0.84 mm walls in PLA+ were not examined here. [print-rules](print-rules.md) covers the choice between 0.84 and 1.26 mm, the kit uses 1.26 mm.
- The transition from the 22 mm core to the bearing journals, the exact end cuts of the trough and the bottom bearing position are not worked out. They influence how deep the screw can sit.
- Pitches above 45 mm were only scanned for the plastic trade-off. At 30 deg and below, longer leads (48 to 60 mm) save a little more plastic, at the price of fewer visible turns.
- The present funnel and return gutter were not checked for the fourfold flow.
