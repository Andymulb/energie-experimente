# Print rules: time, walls, overhangs, fits, safety

Slicing tests on this printer profile and rules from published sources.

## Findings

**Layers of 0.20 mm instead of 0.08 mm alone, with the original geometry unchanged, cut the print time by 43 to 57 %.**

- Numbers: Totals for all plates of each project. Screw kit 11.07 h (0.08 mm, original) -> 6.35 h (0.20 mm) -> 5.41 h (0.28 mm, 22 mm3/s). Boat 10.65 -> 4.58 -> 3.61 h. Hydropower 26.82 -> 14.80 -> 10.70 h. Weights stay about the same (164, 101, 495 g). Slicing the originals a second time gave the same times.
- Source: Own slicing of copies of the original 3MF files, Bambu Studio 02.08.02.61 command line.
- Confidence: High.

**In the hydropower kit 44 % of the time is sparse infill squeezed into 3.0 mm thick basin walls. Such walls are slow and have a porous core.**

- Numbers: Sparse infill 11.74 h of 26.82 h (original), 5.26 h of 14.80 h at 0.20 mm. Measured wall thickness of lower basin (101 x 240 x 93 mm) and reservoir (100 x 100 x 100 mm): 3.0 mm; only 2 lines per side are printed, the 1.4 mm between them is 25 % gyroid.
- Source: Own slicing and mesh sections.
- Confidence: High.

**Wall thickness is the strongest lever for boxes. Solid 1.6 mm walls print about 3 to 5 times faster than the original way.**

- Numbers: Plain open box 100 x 100 x 100 mm, corner R6: 3.0 mm wall and floor, 25 % gyroid, 0.08 mm: 340 min, 127 g. Same at 0.20 mm: 189 min. 1.6 mm wall, 1.2 mm floor, 0.20 mm: 106 min at 12 mm3/s, 75.5 min at 22 mm3/s, 88 g. 2.4 mm wall: 150 / 101 min, 126 g. 1.2 mm wall: 86 / 65 min, 69 g. 0.8 mm wall: 64 / 52 min, 50 g. Plain box of the lower basin size 101 x 240 x 93 mm: 604 min (3.0 mm, 0.08 mm) -> 183 min (1.6 mm, 0.20 mm, 12 mm3/s) -> 151 min (15 mm3/s, flow 1.03) -> 129 min (22 mm3/s) -> 116 min (0.24 mm, 22 mm3/s); 154 g instead of 225 g.
- Source: Own slicing (slicer times, not printer times).
- Confidence: High.

**The two filament presets used in the projects differ almost by a factor of two in allowed melt flow. With the slower one, layers above about 0.16 to 0.20 mm bring nothing.**

- Numbers: Installed presets for the X1 Carbon: SUNLU PLA+ 12 mm3/s, SUNLU PLA+ 2.0 22 mm3/s, Bambu PLA Basic 21, Bambu PETG HF 21, Bambu ASA 18. Speed at the limit for a 0.45 mm line at 0.20 mm: 147 mm/s (12) or 270 mm/s (22). Box 100 mm with 1.6 mm wall at 0.20 / 0.24 / 0.28 mm: 106.3 / 103.0 / 102.8 min at 12 mm3/s; 75.5 / 67.2 / 63.5 min at 22 mm3/s. Rule of thumb from these runs: 1.2 min per gram at 12, 0.75 to 0.9 min per gram at 22. The originals needed 3.3 to 6.3 min per gram. SUNLU itself allows 100 to 200 mm/s at 215 to 245 C, which is 9 to 18 mm3/s at 0.20 x 0.45 mm (my conversion).
- Source: Preset files in /Applications/BambuStudio.app/Contents/Resources/profiles/BBL (read only), own slicing; formula flow = height x width x speed: https://wiki.bambulab.com/en/knowledge-sharing/volumetric-speed; https://sunlu.com/products/pla-plus-filament.
- Confidence: High.

**Only certain wall thicknesses are filled exactly with solid lines. In between, the slicer adds slow gap filling.**

- Numbers: Preset lines: outer 0.42 mm, inner 0.45 mm, wall generator classic. Fine sweep 0.76 to 2.50 mm, gap-free windows: at 0.20 mm layers 0.76-0.84, 1.50-1.64, 2.30-2.44 mm; at 0.24 mm 0.76-0.84, 1.50-1.60, 2.30-2.40; at 0.28 mm 0.76-0.84, 1.50-1.60, 2.20-2.36. Exact values at 0.20 mm: 0.80 (2 lines), 1.20 (3), 1.61 (4), 2.02 (5), 2.43 (6). Odd counts (1.2, 2.0 mm) need the Arachne generator to become real lines. Example: a 1.68 mm wall took 14.4 min where 1.60 mm took 11.8 min.
- Source: Own slicing.
- Confidence: High.

**Overhangs cost time long before they fail, and thick layers make 45 degree slopes slower, not faster.**

- Numbers: Conical shells, 1.26 mm wall, time relative to a vertical wall, angle from vertical. 0.20 mm layers: 15 deg x1.0, 25 deg x1.1, 30 deg x1.4, 40 deg x2.1, 45 deg x2.3, 50 deg x2.9, 55 deg x4.4, 60 deg x6.2. 0.28 mm layers: 15 deg x1.0, 25 deg x1.8, 30 deg x2.0, 40 deg x2.8, 45 deg x4.3, 50 deg x6.0. The 45 deg shell takes 26.4 min at 0.20 mm and 36.8 min at 0.28 mm. Cause: the preset prints wall lines that are 25-50 / 50-75 / 75-100 % unsupported at 50 / 30 / 10 mm/s instead of 200 mm/s.
- Source: Own slicing; mechanism: https://wiki.bambulab.com/en/software/bambu-studio/slow-down-for-overhang.
- Confidence: High.

**The support-free overhang limit depends on layer height. The printer maker's presets encode it as about 80 % unsupported line width.**

- Numbers: Preset support threshold, converted to degrees from vertical: 0.08 mm 75, 0.12 mm 70, 0.16 mm 65, 0.20 mm 60, 0.24 mm 55, 0.28 mm 50. Unsupported share = layer height x tan(angle) / 0.42 mm. 50 % unsupported is reached at 53 deg (0.16), 46 deg (0.20), 41 deg (0.24), 37 deg (0.28). Data sheet Bambu PLA Basic: max overhang 55 deg. Prusa: 45 to 60 deg clean. Hydra Research: under 50 deg. Test on an X1 Carbon at 0.20 mm: surfaces steeper than 40 deg from the bed are fine, at 30 deg from the bed slight defects begin.
- Source: Installed X1C presets; https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf; https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135; https://www.hydraresearch3d.com/design-rules; https://fabacademy.org/2026/labs/leon/students/beni-alvarez/machines/bambu_x1.html.
- Confidence: High.

**Bridges are safe to about 10 mm and work to about 20 mm on this printer. Free ledges fail much earlier.**

- Numbers: Hubs: no visible sag only below 5 mm. Hydra: under 10 mm. X1 Carbon tests: clean up to about 20 mm in two labs. Data sheet Bambu PLA Basic: maximum 30 mm. Free horizontal ledges on an X1C: 1 to 2 mm acceptable, from 3 mm clearly defective; Hydra: under 0.9 mm.
- Source: https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/; https://www.hydraresearch3d.com/design-rules; https://fabacademy.org/2026/labs/leon/students/beni-alvarez/machines/bambu_x1.html; https://fabacademy.org/2025/labs/singapore/group.assignments/wk05_group.html; https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf.
- Confidence: High.

**Small sections pay a minimum of 4 seconds per layer. Slender upright parts are slow alone, and lying down is far faster.**

- Numbers: Preset: minimum layer time 4 s, slowest speed 20 mm/s. Rod 8 mm x 100 mm upright at 0.20 mm (500 layers): 1 rod 30.6 min; 2 rods 19.0 each; 4 rods 10.9 each; 9 rods 7.8 each; 16 rods 7.6 each. The same rod lying on a flat: 4.9 min. To stay above 4 s a plate needs at least 240 mm2 printed area per 0.20 mm layer at 12 mm3/s, 440 mm2 at 22 mm3/s (calculated).
- Source: Own slicing; https://wiki.bambulab.com/en/software/bambu-studio/auto-cooling.
- Confidence: High.

**Vase mode, wide lines, rounded corners and fewer plates give further, smaller savings.**

- Numbers: Box 100 mm, open top, 0.20 mm. Vase mode with a 0.8 mm line: 57 min at 12 mm3/s, 47 min at 22 mm3/s, 48 g (0.8 mm wall with two lines: 64 / 52 min). 1.2 mm wall as two 0.62 mm lines instead of three: 51.5 instead of 65.1 min at 22 mm3/s, no gain at 12 mm3/s. Corner radius of a 1.6 mm wall box at 22 mm3/s: R0 83.9, R2 77.1, R6 75.5, R15 72.0, R20 70.5 min. Fixed start procedure per plate: 7 to 8 min. A 100 x 100 mm floor of 1.2 mm costs 18 min at 12 mm3/s, 14 min at 22 mm3/s.
- Source: Own slicing.
- Confidence: High.

**For PLA water vessels the number of perimeters matters most: at least 4, or a single wall in vase mode. Leaks come from the seam and from the joint between floor infill and wall.**

- Numbers: Test cylinders: minimum perimeters PLA 4, PETG 4, ABS/ASA/PP 2. One perimeter in vase mode was tight for all materials. Most parts tight with 4 to 6 perimeters (2 to 3 mm). 2 to 7 floor layers were all tight; recommended 5 or more. 0.05 mm layers best, 0.30 mm worst, 0.15 mm recommended; the help page accepts 0.20 mm. Flow 105 to 110 %, nozzle +5 to 10 C. PLA flower pots stayed tight over a long test.
- Source: https://blog.prusa3d.com/watertight-3d-printing-pt1-vases-cups-and-other-open-models_48949/; https://help.prusa3d.com/article/watertight-prints_112324.
- Confidence: High.

**Under-extrusion is the quickest way to a leaking PLA cup; wide lines help.**

- Numbers: 16 PLA cups, 40 mm outer diameter, 2 mm wall, 0.3 mm layers, water for 10 min plus immersion. Flow 85 and 90 %: mostly leaking, at the seam or at the floor-to-wall joint. Flow 96 to 102 % with 0.64 to 0.80 mm lines: fully tight. 0.40 mm lines were the weakest even at high flow. Bambu's own vase guide: flow +0.02 to +0.05, wider lines, thinner layers, concentric floor pattern, 2 to 4 wall loops; tissue still dry after 48 h.
- Source: https://reference-global.com/download/article/10.2478/bipcm-2025-0023.pdf; https://wiki.bambulab.com/en/filament/reduce-vase-leaking-guide.
- Confidence: High.

**Printed bodies are porous inside even at 100 % infill. Only the walls around a channel keep it tight, so infill between water channels does not separate them.**

- Numbers: Micro-CT and pressure tests at over 150 kPa, polypropylene, 0.4 mm class printing: void share in the channel wall 5.2 % at 0.06 mm layers, 14.0 % at 0.20 mm. Upright channels: tight at 0.10 mm and below with normal flow, at 0.15 mm only with 110 % flow. Lying channels needed 110 % flow at every layer height. For comparison, our water columns give only 0.2 kPa (20 mm) to 1 kPa (100 mm).
- Source: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12624528/.
- Confidence: Medium.

**Holes come out too small and pegs slightly too small on this printer type.**

- Numbers: X1 Carbon test: 10.00 mm inside dimension measured 9.70 mm, 20.00 mm outside measured 19.90 mm. A second X1C test found only 0.05 mm deviation. A PLA study needed 0.13 mm hole expansion per side to hit clearance fits. Guide value: +0.2 mm on a 4 mm upright hole.
- Source: https://fabacademy.org/2025/labs/singapore/group.assignments/wk05_group.html; https://fabacademy.org/2026/labs/leon/students/beni-alvarez/machines/bambu_x1.html; https://mdpi-res.com/d_attachment/processes/processes-11-02810/article_deploy/processes-11-02810.pdf; https://pollen.am/design_for_3d_printing_holes.
- Confidence: Medium.

**Moving fits on an X1 Carbon need 0.25 to 0.30 mm gap per side.**

- Numbers: Print-in-place joints on X1C, lab 1: 0.1 stuck, 0.2 stiff, 0.3 free. Lab 2: 0.15 fused, 0.2 stiff, 0.25 good, 0.3 loose. Lab guide for a Bambu H2D Pro, per side: press fit 0-0.05, alignment 0.10-0.15, removable by hand 0.15-0.20, sliding 0.15-0.20, free movement 0.2 or more. University guide for Prusa MK4/XL: snug 0.15-0.20, sliding 0.20-0.25, loose 0.30-0.40. Prusa: at least 0.3 mm for moving parts.
- Source: https://fabacademy.org/2026/labs/leon/students/beni-alvarez/machines/bambu_x1.html; https://fabacademy.org/2025/labs/singapore/group.assignments/wk05_group.html; https://wiki.cci.arts.ac.uk/books/digital-fabrication-lab/page/readme-design-the-clearance-and-tolerance; https://makerspace.uflib.ufl.edu/services/3dprocess/recommended-software-for-3d-printing/designing-for-3d-printing-tolerances-on-the-mk4-and-xl/; https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135.
- Confidence: High.

**All threads I could measure in the original parts have 60 degree metric flanks and fine pitch. That form is why they needed 0.08 mm layers.**

- Numbers: Flanks stand 60 deg from the axis, so 82 % of the line hangs free at 0.20 mm. Crank: pitch 2.0, shaft 5.63/8.00 mm, bore 6.40/8.69 mm, radial play 0.35-0.38 mm. Boat post and cap: pitch 1.5, post 8.00/10.00, bore 8.70/10.60, play 0.30-0.35 mm. Water wheel shafts: pitch 1.5, bore 13.50/15.18, centre shaft crest 14.80 mm, play at the crest 0.19 mm. Nozzle thread crest 15.70 mm, pitch about 2.4 to 2.5 mm.
- Source: Own axial sections of the meshes.
- Confidence: High.

**Threads with 45 degree flanks and coarse pitch slice cleanly at 0.20 and 0.24 mm layers.**

- Numbers: 9 pieces, 14 mm x 12 mm: smooth cylinder 17.6 min; trapezoid 45 deg, pitch 3: 22.4 min; 60 deg metric form, pitch 2: 29.2 min (0.20 mm layers). At 0.24 mm the slicer classes parts of the 60 deg flanks as free-hanging wall, the 45 deg form not. Guides: threads from M6 and pitch 1.0 mm up; custom coarse pitch 2 to 4 mm; layer height at most 1/6 to 1/8 of the pitch; radial clearance 0.10-0.20 mm as a start; 45 deg lead-in 0.8-1.5 mm; 3 to 5 perimeters. A widely used library for 0.30 mm layers uses pitch 3.5 and 5 mm with extra diameter play of 0.1 to 0.8 mm. BOSL2 adds 4 x slop (0.05-0.1 mm in its examples) to nuts and shows a 45 deg slope thread as print friendly. Hydra: no printed threads in lying holes.
- Source: Own slicing; https://www.sovol3d.com/blogs/news/3d-printing-threads-and-screws-how-to-design-reliable-fdm-fasteners; https://github.com/BalzGuenat/CustomThreads; https://raw.githubusercontent.com/wiki/BelfrySCAD/BOSL2/threading.scad.md; https://www.hydraresearch3d.com/design-rules.
- Confidence: High.

**The two gears of the hydropower kit do not have the same tooth pitch, so they cannot mesh cleanly.**

- Numbers: Large gear 30 teeth, tip 60.00, root 51.98 mm, pitch at mid tooth depth 5.86 mm, base pitch 5.49 mm (module about 1.86). Small gear 8 teeth, tip 20.00, root 11.96 mm, pitch at mid depth 6.28 mm, base pitch 5.97 mm (module about 2.02). Difference 7 to 8 %. Both slightly helical, about 11 deg, opposite hands; width 7.0 mm; ratio 3.75. The involute fit is exact to 0.06 mm (large) and only 0.15 mm (small).
- Source: Own involute fit on mesh sections.
- Confidence: Medium.

**Printable involute gears start at module 1; 1.5 to 2 is comfortable with a 0.4 mm nozzle. Very small tooth counts are undercut.**

- Numbers: No undercut from 17 teeth at 20 deg pressure angle; 14 is usually acceptable; below that use profile shift. Another guide: at least 12 to 14 teeth. Backlash: thin each flank 0.1-0.2 mm, 0.2-0.4 mm in total. Root fillet 0.3-0.5 x module, 4 to 6 perimeters, seam off the flanks, 0.5 mm x 45 deg chamfer at the bed. Measured profile error of printed SUNLU PLA gears (module 3, 21 teeth): 0.067 +/- 0.02 mm. Gears of module 1 with 50 teeth broke at 29.5 Nm, module 2 with 25 teeth at 44.7 Nm, far above our loads.
- Source: https://raw.githubusercontent.com/wiki/BelfrySCAD/BOSL2/gears.scad.md; https://www.sovol3d.com/blogs/news/3d-printing-gears-that-actually-work-backlash-orientation-and-material-tips; https://www.mdpi.com/2673-4591/113/1/38; https://howtomechatronics.com/how-it-works/how-to-3d-print-gears-the-ultimate-guide/.
- Confidence: Medium.

**Printed PLA is clearly weaker across the layers, above all against impact.**

- Numbers: Prusament PLA, 0.2 mm, 100 % infill: tensile yield 50.8 (flat), 59.3 (on edge), 37.6 +/- 4.0 MPa (across layers); strain at yield 2.9 / 3.2 / 1.9 %; impact 12.7 / 13.7 / 5.0 kJ/m2. Bambu PLA Basic: 39 against 35 MPa, impact 26.6 against 13.8 kJ/m2. Bambu PLA Tough: 36 against 31 MPa. SUNLU PLA+: 46 +/- 5 MPa, direction not stated.
- Source: https://cdn.shopify.com/s/files/1/1745/6181/files/PRUSA_PLA_TechSheet_ENG.pdf; https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf; https://cdn.shopify.com/s/files/1/0645/5876/0155/files/Bambu_PLA_Tough_Technical_Data_Sheet.pdf; https://sunlu.com/products/pla-plus-filament.
- Confidence: High.

**Thin upright rods and pins are weak spots in children's hands.**

- Numbers: The original crank pin was printed upright (plate height 18.76 mm = pin length), 4.9 mm thick in a 5.0 mm hole. Calculated breaking moment across layers at 37.6 MPa: pin 4.9 mm solid 0.43 Nm (about 29 N at 15 mm lever); rod 8 mm solid 1.9 Nm, with 2 lines and hollow 1.15 Nm; tube 14 mm with 1.6 mm wall 6.5 Nm with only 24 % more plastic than the 8 mm rod. Hubs: pins under 5 mm need a root fillet or a metal pin. Hydra: at least 1.8 mm.
- Source: Own section calculation with the Prusament value; https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/; https://www.hydraresearch3d.com/design-rules.
- Confidence: Medium.

**Snap arms can be dimensioned with the classic plastics formula if the low strain of PLA is respected.**

- Numbers: Deflection y = 0.67 x strain x length^2 / thickness for a straight arm; 1.09 instead of 0.67 if the arm tapers to half thickness. Force P = width x thickness^2 / 6 x E x strain / length. Allowed once: 70 % of yield strain; repeated: 60 % of that. With the Prusament data this gives for repeated use about 1.2 to 1.3 % lying flat and 0.8 % across layers. Examples at 1.2 %: arm 12 x 1.6 mm bends 0.72 mm; 15 x 2 mm 0.9 mm; 15 x 1.6 mm 1.13 mm; 20 x 2 mm 1.6 mm. A vendor table claims 4 to 8 % for PLA; that is not supported by the data sheets.
- Source: https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf (pages 9, 11, 12); https://cdn.shopify.com/s/files/1/1745/6181/files/PRUSA_PLA_TechSheet_ENG.pdf; https://www.fictiv.com/articles/how-to-design-snap-fit-components.
- Confidence: High.

**Rounded box corners help adhesion and time; proof that they reduce warping itself is weak.**

- Numbers: Hydra recommends corner radius over 4 mm on the bed. A controlled test (PLA and ABS prisms, 140 and 170 mm long, fillet 5 mm) found no significant effect of the fillet on warpage (p = 0.054 and 0.16); corners seemed to stick better. Length and height mattered far more.
- Source: https://www.hydraresearch3d.com/design-rules; https://escholarship.org/content/qt4hz237sk/qt4hz237sk.pdf.
- Confidence: Medium.

**The flared first layer is handled by a small chamfer plus the slicer's compensation.**

- Numbers: X1C presets already shrink the first layer by 0.15 mm. Hydra: chamfer about 0.3 mm (first layer plus one layer). Hubs: 45 deg chamfer on all bed edges. Fillets towards the bed start as steep overhang, so use chamfers there (Prusa).
- Source: https://wiki.bambulab.com/en/software/bambu-studio/parameter/elephant-foot; https://www.hydraresearch3d.com/design-rules; https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/; https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135.
- Confidence: High.

**PLA+ softens at practically the same temperature as normal PLA. PETG gains about 12 to 20 C, ASA about 40 C.**

- Numbers: Glass transition / heat deflection at 0.45 MPa. PLA: 55-60 / 55-57 C (Prusament, Bambu Basic). Tough PLA: 57 / 55 C. SUNLU PLA+: heat deflection 56 +/- 5 C, Vicat 54 C; its safety sheet says 52 C. PETG: 77-81 / 68-78 C. ASA: 98 / 93-103 C.
- Source: https://cdn.shopify.com/s/files/1/1745/6181/files/PRUSA_PLA_TechSheet_ENG.pdf; https://sunlu.com/products/pla-plus-filament; https://evelta.com/content/datasheets/506-SUNLU_PLA_PLUS_filament-SDS.pdf; https://cdn.shopify.com/s/files/1/1745/6181/files/PETG_TechSheet_ENG.pdf; https://cdn.shopify.com/s/files/1/0789/2979/files/PolyLite_PETG_TDS_V5.2.pdf; https://storage.googleapis.com/prusa3d-content-prod-14e8-wordpress-prusament-prod/2024/05/86987011-tds_prusament-asa_2024_de.pdf; https://cdn.shopify.com/s/files/1/0603/6609/files/PolyLite_ASA_TDS_V5.1.pdf.
- Confidence: High.

**PLA under load creeps visibly at 40 C and fails at 60 C.**

- Numbers: Creep test over 3 h, printed PLA, 33 mm parallel length, read from the figure: 10 MPa: 70 um at 25 C, 132 um (about 0.4 %) at 40 C, rupture after about 27 min at 60 C. 20 MPa: 290 um, 1840 um (about 5.6 %), rupture within 2 min. Tough PLA at 10 MPa: 34 um, 85 um, rupture after about 7 min at 60 C. The authors advise PLA only at room temperature and very low constant load. Stiffness of printed PLA strands: 1400 MPa at 30 C, 1143 at 40, 961 at 50, 350 at 60 C.
- Source: https://ojs30.sv-jme.eu/index.php/sv-jme/article/download/191/118/2454; https://uhra.herts.ac.uk/id/eprint/7027/1/PDF_Proof.PDF.
- Confidence: High.

**The wax in a tea light is hot in the middle and much cooler at the rim; the cup base can reach 85 C late in the burn.**

- Numbers: Tea light in aluminium cup, infrared, 10 mm from the wick: 64 C after 10 min, 61 C at 30, 68 C at 60, 78 C at 90, 70 C at 150 min. 20 mm from the wick (rim): 26, 29, 34, 39 and 47 C. Thermocouple under a cup in a wooden holder: peak just over 85 C, burn time just under 3.5 h (hobby test, single run). Size 38 mm x 17 mm, 12.5 g wax. Power about 43 W (one measured tea light; the same follows from 12.5 g x 43.8 kJ/g in 3.5 h). Fire service: the metal cups can melt through plastic. With a second wick or a match in the wax, the wax heats up to its flash point above 140 C.
- Source: https://patents.google.com/patent/US6802707B2/en (tables 1 and 2); https://www.ukworkshop.co.uk/threads/that-burning-question.20227/; https://patents.google.com/patent/US8439668B2/en; https://www.npl.co.uk/getattachment/adf234f6-5621-4d96-9f9d-cd3e74e059b7/MAH11-candle-power-REPORT.pdf?lang=en-GB; https://www.firescotland.gov.uk/at-home/candle-safety/.
- Confidence: Medium.

**Above the flame the heat is extreme over a narrow column; beside it, it is more than ten times weaker.**

- Numbers: Candle of 77 W, flame 42 mm. Heat flux at the flame tip 145 kW/m2; 18 and 38 mm above the tip 105 and 90 kW/m2; still about 10 kW/m2 at 260 mm above the candle. Hot column about 25 mm wide. At 11 mm beside the flame axis at most about 4 kW/m2 (read from the figure). 17 % of the power is radiated sideways. A tea light has roughly half this power.
- Source: https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=101159.
- Confidence: High.

**In the original boat the tea light sits directly on PLA above the water channels, and the printed cap is too close to the flame.**

- Numbers: Recess 39.0 mm, 1.0 mm deep. Only 1.5 to 1.8 mm plastic between cup and channels below, for 84 % of the recess. Distance from the flame axis: threaded post 26 mm, cap surface about 22 mm, side walls 28 to 31 mm. Tube bore 6.2 mm, so the brass tube is probably 6 mm.
- Source: Own mesh measurement.
- Confidence: High.

**ESTIMATE: an air gap of 5 mm under the cup keeps a PLA deck below about 40 to 50 C; direct contact brings it to 54 to 66 C.**

- Numbers: Conduction model with the cup temperatures above, water 20 C, air 22 C, hottest deck point after 30 to 60 min. Direct contact: 54-60 C if the deck is up to 3 mm thick with water beneath, 62-66 C on a thick or dry hull; 70-83 C if the cup reaches 85 C. Gap 3 mm on a thick hull: 42-46 C (85 C cup: 51-55). Gap 5 mm: 37-41 (44-47). Gap 10 mm: 32-35 (36-40). On a 30 C summer day add about 8 to 10 C. Vertical PLA wall beside the flame, 40 W tea light, room 22 C / 30 C: at 20 mm 74 / 82 C, 25 mm 55 / 63, 30 mm 45 / 53, 35 mm 39 / 47, 40 mm 35 / 43. Dry brass tube 6 x 0.5 mm, 100 C at the flame: 70 C after 30 mm, 51 C after 60 mm, 43 C after 80 mm; water inside lowers this by an unknown amount.
- Source: Own calculation; inputs from US6802707, the NIST candle paper and PLA conductivity 0.13 (40 % infill) to 0.18 W/mK (solid) from https://pmc.ncbi.nlm.nih.gov/articles/PMC12428860/.
- Confidence: Low.

**PLA tolerates cool water; warm water destroys it.**

- Numbers: Negligible degradation at 21 C, strong damage at 70 C. Zero tensile strength after 270 days in 37 C water, after 4 days at 65 C. Water uptake 0.3 to 0.45 % in air. Prusa saw no swelling problem or leak in PLA pots over a long test.
- Source: https://par.nsf.gov/servlets/purl/10634531 (cites earlier studies, preprint); https://blog.prusa3d.com/watertight-3d-printing-pt1-vases-cups-and-other-open-models_48949/; https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf.
- Confidence: Medium.

**The voltage limit for toys in Europe is 24 V DC. In water basins the installation standard is stricter.**

- Numbers: Toy Safety Directive 2009/48/EC, Annex II, part IV: nominal voltage and accessible parts not above 24 V DC or the AC equivalent. The new Regulation (EU) 2025/2509 applies from 1 August 2030; the Commission proposal keeps 24 V. IEC 60364-7-702 for swimming pools, inside the basin and 2 m around: only safety extra-low voltage up to 12 V AC or 30 V DC, power supply outside this area, equipment in the water IPX8. German school rules treat below 25 V AC or 60 V DC as not dangerous to touch.
- Source: https://www.legislation.gov.uk/eudr/2009/48/annex/II; https://www.intertek.com/products-retail/insight-bulletins/2025/1504-eu-published-the-regulation-on-the-safety-of-toys/; https://single-market-economy.ec.europa.eu/system/files/2023-07/COM_2023_462_1_EN_annexe_proposition_part1_v5.pdf; https://cdn.standards.iteh.ai/samples/15568/55937377c3c849748625f0eda59993aa/IEC-60364-7-702-2010.pdf; https://www.kmk.org/fileadmin/Dateien/veroeffentlichungen_beschluesse/1994/1994_09_09-Sicherheit-im-Unterricht.pdf.
- Confidence: High.

**The metal parts of the boat are hot enough to burn a child who touches them briefly.**

- Numbers: Contact time to assume: 2 s for ages 6 to 14, 4 s for ages 2 to 6. Burn threshold read from the figures: bare metal about 61 C at 2 s and 58 C at 4 s; plastic about 80 C at 2 s. Longer contact: metal 51 C for 1 min, all materials 48 C for 10 min. Hot water: full-depth burn in 1 s at 60 C, 10 s at 55 C, 5 min at 50 C.
- Source: https://boss.cenelec.eu/media/Guides/CLC/29_cenelecguide29.pdf; https://www.betterhealth.vic.gov.au/health/ConditionsAndTreatments/burns-and-scalds-children.
- Confidence: High.

**Nine loose original parts are small enough to choke a child under three; the rule binds toys for that age, but siblings are at home.**

- Numbers: Fit entirely into the test cylinder (31.7 mm wide, 25.4 to 57.1 mm deep): crank pin, boat cap, transom clip, both nozzles, plug, hose bracket, shaft bearing, motor mount and generator gear counted singly (ten part numbers with both nozzles). Crank, bending jigs, both water wheel shafts and the large gear do not fit. The directive requires that detachable parts of toys for under 36 months cannot be swallowed or inhaled.
- Source: Own geometric test; test method https://www.law.cornell.edu/cfr/text/16/1501.4; https://www.legislation.gov.uk/eudr/2009/48/annex/II . Cylinder size only seen in a search extract, page itself refused.
- Confidence: Medium.

**ESTIMATE: 1.6 mm basin walls are strong enough, but the 240 mm long side needs a stiff rim.**

- Numbers: 88 mm water depth, wall as a free cantilever (upper bound). 1.6 mm: 2.6 MPa bending stress across layers, rim bulge up to 2.3 mm. 2.4 mm: 1.2 MPa, 0.7 mm. 3.0 mm: 0.7 MPa, 0.35 mm. For the 100 mm reservoir sides the bulge is only about 0.1 to 0.2 mm.
- Source: Own plate and beam calculation, E = 2.2 GPa.
- Confidence: Low.

**The trough of the water screw cannot carry itself in upright printing because its slope is far too flat away from the shaft.**

- Numbers: 25 mm pitch gives a ramp of 45 deg at 4 mm radius, 21.7 deg at 10 mm, 12.5 deg at 18 mm and 9.8 deg at 23 mm, measured from horizontal. The original was printed lying (plate height 45.96 mm = outer diameter 46 mm) with supports.
- Source: Own calculation from the measured pitch and diameter; plate data from the baseline slicing.
- Confidence: High.

## Design rules

- **Layer height:** 0.20 mm for everything that holds water, has threads or slopes. 0.24 mm only for simple upright walls and only with the 22 mm3/s filament. Do not use 0.28 mm where 40 to 45 deg slopes occur. *Why:* At 12 mm3/s thicker layers save under 4 %; 45 deg slopes are slower at 0.28 mm (36.8 against 26.4 min); 0.30 mm layers leaked most.
- **Check the spool before planning time:** SUNLU PLA+ = 12 mm3/s, PLA+ 2.0 = 22 mm3/s in the presets. Plan 1.2 min per gram or 0.75-0.9 min per gram for thin-walled parts. *Why:* Above about 0.16 mm layers the melt flow sets the time, so plastic volume is what counts.
- **Wall thickness only in line multiples:** 0.8 / 1.6 / 2.4 mm with the classic generator. 1.2 and 2.0 mm only with Arachne. Set wall loops to 6 so that walls are always solid. *Why:* Other values create slow gap filling or infill between two thin skins.
- **Walls that hold water:** 1.6 mm (4 lines). 2.4 mm only where stiffness needs it. No protrusions, pockets or infill inside the water wall. *Why:* PLA needed at least 4 perimeters in tests; leaks start at seams and uneven spots.
- **Floors that hold water:** 1.2 mm = 6 layers at 0.20 mm, concentric floor pattern, 2 to 3 mm fillet or 45 deg chamfer inside at the wall. *Why:* 5 or more floor layers were tight; the floor-to-wall joint is the second leak spot. Each 100 cm2 of a 1.2 mm floor costs 14 to 18 min.
- **Slicer settings for water parts only:** Flow 1.02 to 1.05, nozzle 225 to 230 C, outer wall 150 to 200 mm/s, filament dried. Keep flow 1.00 for parts with fits. *Why:* Flow below 96 % leaked; extra flow narrows holes and threads.
- **Single wall as an alternative for plain vessels:** Vase mode with a 0.8 mm line, 1.0 to 1.2 mm floor; the shape must be one closed contour per layer. *Why:* One spiral wall has no seam and was tight for all materials; 47 to 57 min for a 100 mm cube box.
- **Vertical outer corners of boxes:** Outer radius 6 mm (minimum 4), inner radius = outer minus wall. *Why:* 10 % less time than sharp corners, better adhesion, no sharp edges. Do not count on it as a cure for warping.
- **Open box rim:** Outward rim about 6 mm wide with 45 deg underside on sides longer than 150 mm, or use post sockets as ribs. Estimate. *Why:* A 1.6 mm wall of 240 mm length may bulge up to 2.3 mm; the rim is also safer to hold.
- **Edges on the print bed:** Chamfer 0.4 to 0.5 mm x 45 deg on every bed edge, 0.8 to 1.0 mm at bores and threads. Never a fillet at the bed. *Why:* Removes the first-layer flare; a fillet begins as a flat overhang.
- **Maximum overhang without support:** 45 deg from vertical as design limit; 50 deg in exceptional spots; never beyond 60 deg at 0.20 mm. *Why:* At 45 deg half of the line rests on the layer below; 60 deg takes six times as long and droops.
- **Overhang that costs no time:** 25 deg from vertical at 0.20 mm, 15 deg at 0.28 mm. *Why:* Below that the slicer does not slow the outer wall.
- **Bridges and ledges:** Bridges up to 10 mm freely, up to 20 mm if hidden. Free ledges at most 1 mm; otherwise a 45 deg chamfer underneath. *Why:* X1C tests were clean to 20 mm; ledges from 3 mm failed.
- **Lying round holes and water channels:** Teardrop: circle plus 45 deg roof, tip 1.41 x radius above the centre, or cut flat at 1.1 x radius. For channels: square on its corner, side 0.89 x the round diameter for equal area. Up to about 6 mm a plain circle is possible with slight sag. *Why:* The top quarter of a circle is steeper than 45 deg.
- **Distance between neighbouring channels:** 1.6 or 2.4 mm solid, no sparse infill between them. *Why:* Infill is porous and connects the channels; only perimeters seal.
- **Upright holes:** Add 0.2 to 0.3 mm to the diameter for the hole shrinkage, then add the clearance of the fit; confirm on a coupon. *Why:* A 10.00 mm opening measured 9.70 mm on an X1C.
- **Clearance per side:** Press fit 0.05; locating 0.10 to 0.15; plug by hand 0.15 to 0.20; sliding 0.20 to 0.25; shaft turning in a wet bearing 0.30 to 0.35 mm. *Why:* X1C joints stuck at 0.15, stiff at 0.2, good at 0.25, free at 0.3 mm. The original 10 mm shaft in a 10.5 mm bearing had 0.25 nominal.
- **Thread form:** Trapezoid with 45 deg flanks, pitch 3 mm (2.5 to 4), depth 1.0 mm, crest and root 0.5 mm, axis upright, 4 lines behind the thread, diameter 10 mm or more. *Why:* Prints at 0.20 mm without slow or hanging flanks; the old 60 deg form with 1.5 to 2 mm pitch did not.
- **Thread play and entry:** 0.25 to 0.30 mm radial (0.5 to 0.6 on the diameter), 1 to 1.5 mm x 45 deg lead-in, no sharp thread start, 2 to 3 turns are enough. Leave out threads where a quarter turn or a plug does the job. *Why:* Children must start the thread at once; the old parts worked with 0.19 to 0.38 mm. Guides start at 0.10 to 0.20 mm.
- **Seal at the reservoir outlet:** Flat flange with an O-ring or silicone ring, not the thread. *Why:* Threads leak along the helix. Prusa names O-rings as the easiest reliable seal; groove size was not researched here.
- **Gears:** Same module on both gears, 1.5 to 2.0 mm, 20 deg pressure angle, small gear at least 12 to 14 teeth or profile shift (about +0.5 for 8 teeth), total backlash 0.2 to 0.3 mm, centre distance +0.1 mm, face width 6 to 8 mm, straight teeth, bed chamfer 0.5 mm. *Why:* The present pair differs by 7 to 8 % in pitch. Printed flank error is about 0.07 mm. An 8-tooth gear is undercut.
- **Snap arms:** Print them flat, bending within the layer. Length at least 8 x thickness, for example 15 x 1.6 mm for 1.1 mm deflection. Root fillet at least 0.8 mm, entry slope 30 deg. Strain limit 1.2 % flat, 0.8 % upright. *Why:* PLA yields at about 3 %, only 1.9 % across layers, and creeps when kept bent.
- **Shafts, cranks, handles:** Print lying with a 45 deg roof or a flat, or join from two flat halves. If they must stand: hollow, outer diameter at least 12 to 14 mm with 1.6 mm wall. *Why:* Lying: 4.9 instead of 30.6 min for one rod and no layer break. A 14 mm tube holds 3.5 times the moment of the 8 mm rod.
- **Pins:** At least 8 mm for handles, 5 mm for locating pins, root fillet 1 mm or more, printed lying where possible. *Why:* The upright 4.9 mm pin breaks at roughly 30 N.
- **Plate filling:** At least 240 mm2 (12 mm3/s) or 440 mm2 (22 mm3/s) printed area per layer; group equal heights; few full plates. *Why:* Below that the 4 s layer time slows the print; each plate start costs 7 to 8 min.
- **Seam:** Give shafts and bores a small V groove 0.5 mm deep to catch the seam; keep it off gear flanks and sealing faces. *Why:* The slicer prefers concave corners; a seam ridge jams 0.3 mm fits.
- **Tea light on a printed deck:** No contact under the middle of the cup. Carry it only at its outer 3 mm (radius 16 to 19 mm), air gap 5 mm at least, 10 mm better, open to the side, plus metal foil or a metal plate. Inner diameter of the holder 40 mm. *Why:* The middle reaches 60 to 85 C, the rim stays under 50 C for most of the burn. Values partly estimated.
- **Distance of PLA from the flame:** Beside: 35 mm from the flame axis (30 mm is the lower limit, only with a metal shield closer). Above: nothing printed within 300 mm height and 25 mm around the axis. *Why:* Estimated 39 to 47 C at 35 mm, 55 to 63 C at 25 mm; about 10 kW/m2 were still measured 260 mm above a candle.
- **Brass tube and plastic:** No PLA in contact with the tube within 60 to 80 mm of tube length from the flame. Closer in: silicone sleeve (rated to 200 C) or a part in ASA, second choice PETG. *Why:* A dry tube is still about 70 C after 30 mm (estimate). Silicone rating: https://www.polymax.co.uk/media/documents/Datasheet/Platinum_Cured_Silicone_Tubing.pdf.
- **Material:** PLA+ for all cool parts; ASA (or PETG) for the cap and tube holder near the flame; never PLA+ there because of the plus. *Why:* PLA+ softens at 52 to 56 C like PLA; PETG 68 to 78 C, ASA 93 to 103 C.
- **Permanent load and warmth:** Up to 5 MPa and 40 C for PLA parts under steady load (my margin, taken from the creep data). Do not leave the kits in a hot car or in the sun. *Why:* At 10 MPa and 60 C PLA ruptured within half an hour.
- **Water:** Cool tap water only; empty and dry after use; no dishwasher, no hot water. *Why:* Harmless at 21 C, destroyed within days at 65 C.
- **Electricity at the water bench:** 5 V USB pump, at most 12 V DC, submersible pump sealed for permanent immersion (IPX8). Power supply or power bank at least 2 m from the basin. No mains device on the table. *Why:* Below the toy limit of 24 V DC and within the 30 V DC limit for basins.
- **Touch protection:** Treat coil, cup and tube as hot: guard so that fingers cannot reach metal above 58 C, adults light the candle, handling only after cooling (check under 48 C). *Why:* Bare metal burns a child's skin from about 61 C in 2 s.
- **Small parts and edges:** Join small parts to larger ones where possible, for example a captive crank handle. Mark the souvenir as not for children under 3. Fillet touchable edges 1 mm or more. *Why:* Pin, plug, cap, clip and bearings fit into the choking test cylinder; broken PLA has sharp edges.
- **Candle handling:** One wick per cup, no matches or scraps in the wax, coil not closing off the flame, lid ready to smother; hair tied back. *Why:* A second wick can heat the wax above its flash point of about 140 C.
- **Test coupon before the first real part:** About 15 to 20 min: gaps 0.15 / 0.20 / 0.25 / 0.30 / 0.35 mm, holes 5 / 10 mm, thread 14 mm x pitch 3 with 0.20 and 0.30 mm play, slopes 45 to 60 deg, a 40 mm cup with 1.6 mm wall for a 24 h leak test. *Why:* Published clearances differ by 0.1 mm between labs; no source tested this printer with this filament for leaks.

## Recommendation

Rebuild every part around solid walls of 0.8, 1.6 or 2.4 mm, 0.20 mm layers and slopes of at most 45 degrees from vertical. That alone brings the kits from 48.5 h to the range the slicing tests show, without supports. All times below are slicer times for plain test bodies, not finished designs.

### General

- PLA+, 0.20 mm layers, lines 0.42/0.45 mm, 6 wall loops so that no infill gets into walls. First find out whether the spool is PLA+ (12 mm3/s) or PLA+ 2.0 (22 mm3/s); it changes the time by about 30 to 40 %.
- Bed edges: chamfer 0.5 mm. Box corners: radius 6 mm. Touchable edges: fillet 1 mm.
- Fits per side: 0.15-0.20 mm for plugging, 0.30-0.35 mm for shafts turning in water. Bores additionally 0.2-0.3 mm larger in diameter for shrinkage.
- Threads: 45 degree trapezoid, pitch 3 mm, depth 1.0 mm, radial play 0.25-0.30 mm. Replace threads by plug or bayonet joints wherever children assemble.
- Print the test coupon first.

**Water screw** (printed about 20 times)

- Grams and plate starts count most. At 12 mm3/s each gram costs about 1.2 min.
- If printed upright, the trough needs a conical underside rising 45 degrees outward, because the 25 mm pitch gives only 10 to 22 degrees slope away from the shaft. If it stays lying, it needs supports as before.
- Replace the 8 mm solid shaft by a tube, for example 14 mm outside with 1.6 mm wall: 3.5 times the breaking moment for 24 % more plastic.
- Basin 1.6 mm wall, 1.2 mm floor. The tower as a hollow 1.6 mm shell, not a block.
- Crank printed flat; handle at least 8 mm thick and captive, not a loose 4.9 mm pin.
- Print several screws at once so that each layer has at least 240 mm2.

### Steam boat

- Heat is the main defect of the present design. The cup stands directly on 1.5 to 1.8 mm of PLA above the channels, and the printed cap is only 22 mm from the flame axis.
- Carry the tea light at its outer rim only, with 5 to 10 mm of open air below and a metal sheet or foil on the deck. Keep printed walls 35 mm from the flame axis.
- Move the tube joint outward or print cap and tube clip in ASA, with a silicone sleeve on the brass tube.
- Channels as squares on their corner, 1.6 mm solid between them, printed with 3 to 4 lines around each channel.
- Confirm with a thermometer on the deck during a 30 min burn. If any PLA surface exceeds 45 C, enlarge the gap.

### Hydropower bench

- Walls 1.6 mm instead of 3.0 mm, floors 1.2 mm. A plain box of the lower basin size then takes 183 min (12 mm3/s) or 129 min (22 mm3/s) instead of 604 min; the 100 mm reservoir 106 or 75 min instead of 340 min.
- Give the 240 mm sides a stiff rim about 6 mm wide or use the post sockets as ribs. Allow 1 to 2 mm of bulge where bearings clip on.
- Outlet nozzle: flange with O-ring; thread 45 degrees, pitch 3 mm, or a tapered plug.
- Gears: both with the same module of 1.5 to 2.0 mm. The present pair (30 and 8 teeth) differs by 7 to 8 % in pitch. The ratio 3.75 can be kept, for example with 45 and 12 teeth at module 1.5.
- Posts and shafts printed lying. Bearings with 0.30-0.35 mm play per side. Clip arms at least 15 x 1.6 mm for 1.1 mm deflection, printed flat.
- Pump on 5 V USB, supply 2 m away from the basin.

## Still unknown

- Which spool will be used. The projects use SUNLU PLA+ (12 mm3/s) and PLA+ 2.0 (22 mm3/s) side by side. The real melt flow limit of either spool on this printer was not tested.
- All print times are Bambu Studio estimates for the X1 Carbon with 0.4 mm nozzle. None was compared with a real print.
- No measured temperature of a PLA deck under a tea light was found. The deck, wall and tube temperatures are my own simplified calculations; they ignore draughts, heat thrown back by the coil and cooling by water in the tube. A 30 min test with a thermocouple is needed.
- How much the brass coil above the flame heats the wax, and how hot the tube ends of such a boat really get, could not be determined.
- The scientific paper on tea light cup temperatures (Fire Safety Journal 2002) could not be opened. A search extract says cups with a second wick easily exceed 200 C; single-wick values are unknown to me.
- The candle standards EN 15493:2026 and EN 17885 could not be opened. A search extract gives 80 C as limit for contact surfaces of candle accessories; not verified.
- EN 71-1 itself was not opened. The size of the small-parts cylinder (31.7 x 25.4 to 57.1 mm) comes from a search extract; the test method was read in the US rule.
- The final text of the EU toy regulation 2025/2509 could not be opened. That it keeps 24 V is taken from the Commission proposal. Whether home-made workshop souvenirs legally count as toys was not examined.
- Watertightness data are for other PLA brands and printers (Prusament on a Prusa, generic PLA on an Ender 3 at 0.3 mm). No leak test of SUNLU PLA+ on an X1 Carbon was found.
- No measured rule for the maximum slenderness of upright prints was found, only general advice (brim, slower, connect tall thin parts).
- Thread clearance was not tested by anyone on an X1 Carbon with 45 degree flanks. The value given is derived from the old parts, from hinge tests and from guides.
- The pitch of the reservoir thread (about 2.4 to 2.5 mm) and the involute of the small gear could only be determined roughly.
- O-ring groove dimensions, friction of printed bearings and the influence of a thicker shaft on the pumped volume were not researched here.
