# Water wheel: jet, torque, gears, generator, pump

Model of the children's wheels under the jet, bearing friction, gear pair, motors as generator, overflow and pump.

## Findings

**KIT GEOMETRY (measured, basis for all physics below). The jet falls vertically; the wheel axis can sit anywhere along the rim, so the horizontal jet-to-axis offset is not defined in the original kit.**

- Numbers: Heights above the lower basin rim: wheel axis +10.15 mm, motor axis +13.66, wheel top +70.15 (120 mm CD), wheel bottom -49.85, basin floor -90, tank underside +200, tank floor +210, nozzle end +186, tank rim +300. Nozzle end is 175.85 mm above the wheel axis and 115.85 mm above the wheel top. Nozzle hole centre y=+37.0 (tower frame). Bearing clip is 22 mm long and cannot come closer than y=61 because of the post pockets, so offset is at least 24 mm and otherwise free. Lower basin inside 94x234x90 mm: 0.22 L per 10 mm, 1.98 L full. Tank inside 94x94x90 mm: 0.088 L per 10 mm, 0.80 L full. Nozzles 8.0 and 6.0 mm bore, 20 mm long. Discs 24.8 mm apart. Bearing bore 10.5 mm for a 10.0 mm shaft, snap opening 9.8 mm.
- Source: Own measurement with trimesh and OpenCASCADE on the STEP and STL files of the bench of 2025.
- Confidence: High.

**The original motor mount does not fit a 130-size motor, nor any body I found in the 86-page Mabuchi catalogue.**

- Numbers: Opening: two flats 16.3 mm apart, top and bottom arcs R 22.9 mm, 16.6 mm high in the middle, four notches about 2.7 mm wide and 2.2 mm deep, 9.15 mm deep in total. A 130 needs 15.1 x 20.1 mm, an RF-300 needs 24.4 mm round. Pinion bore 1.90 mm, so the motor shaft is nominally 2.0 mm. Motor type unknown.
- Source: Own measurement of Wasserkraftwerk - Generatorlager.step and Wasserrad - Zahnrad Generator.stl, compared with https://mikrocontroller.net/attachment/641472/Mabuchi_Motors_Complete.pdf.
- Confidence: High.

**Overshot gravity wheels keep constant efficiency up to a critical speed and lose power linearly above it. Scaled to 120 mm this is about 80 to 90 rpm.**

- Numbers: N_cr = 31.3/sqrt(D) (lab wheel) or 27.2/sqrt(D), practical 30/sqrt(D), D in m: 90, 79, 87 rpm for D=0.12. Weight equals centrifugal force at 42.3/sqrt(D) = 122 rpm. Lab wheel D=1.46 m, 24 buckets: critical 26 rpm, runaway 38 to 43 rpm, which Froude-scales to 91 and 133 to 150 rpm. Upper speed ratio u/v 0.6 to 0.75. Efficiency about 80 %, max 85 %, at that size.
- Source: Quaranta thesis, read as archived copy https://web.archive.org/web/2022id_/https://iris.polito.it/retrieve/handle/11583/2674225/154354/tesi_Emanuele%20Quaranta.pdf; review https://web.archive.org/web/2022id_/https://iris.polito.it/retrieve/handle/11583/2712517/207382/1-s2.0-S1364032118306178-main%20%281%29.pdf.
- Confidence: High.

**Bucket geometry rules that scale with size: fill only a third to a half, make the opening slightly wider than the jet, and keep depth and spacing proportional to the radius. The common count rules (n = 16R, 18R) are only for wheels of several metres and are useless at 120 mm.**

- Numbers: Filling 30 to 50 % (0.23 to 0.5 measured). Bucket depth 0.05 to 0.26 R = 3 to 16 mm for R=60. Spacing l = 1.25 x depth, so 12 to 20 mm and 19 to 33 buckets for depths of 16 to 9 mm. The scaled design flow of the lab wheel (0.05 m3/s per m width) gives 1.75 L/min for a 25 mm wide 120 mm wheel, up to about 2.5 L/min before inflow losses grow.
- Source: Same review and thesis (sections 2.8, 3.1, 4.1); Froude scaling is my own calculation.
- Confidence: Medium.

**A wheel made of semicircular half-tube buckets hit by a jet is a proven impulse wheel, including one at nearly the kit size.**

- Numbers: 20 half-tubes, bucket diameter/wheel diameter 0.137 (16.4 mm at 120 mm), wheel 876 mm: 52.7 % efficiency at blade speed/jet speed 0.31, theory 53.2 %. A 190 mm model with optimised blade shape reached 67 %. Flat-blade stream wheels are limited to about 29.5 % in theory.
- Source: Mueller et al., The impulse wheel as hydropower converter for irrigation systems, archived copy https://web.archive.org/web/2023id_/https://eprints.soton.ac.uk/454153/1/The_impulse_wheel_as_hydropower_converter_for_irrigation_systems.pdf.
- Confidence: High.

**Best vertical jet position is about 56 to 60 degrees from the top on the down-going side. That means about 50 mm beside the axis for a 120 mm wheel.**

- Numbers: 0.5 m wheel tested from 0 to 112.5 deg: highest speed at 56.25 deg, and the shortest nozzle (30 mm) was best. A second study found 60 deg best (18 % efficiency, semicircular blades, quoted in the source). sin(56.25) x 60 = 49.9 mm. My model gives, for 3 L/min: offset 25 mm 14 mW, 35 mm 20 mW, 40 mm 35 mW, 45 mm 40 mW, 50 mm 47 mW, 52 mm 49 mW, 55 mm 45 mW.
- Source: https://dergipark.org.tr/en/download/article-file/148144; https://dinamika.unram.ac.id/index.php/DTM/article/download/970/pdf; own model.
- Confidence: High.

**Published small wheels with half-pipe blades reach 14 to 25 %, a carefully built 450 mm bucket wheel 23 to 57 %, and efficiency falls as flow rises.**

- Numbers: Five blades from 4-inch pipe, 240 mm runner, vertical jet, 1.65 m head, 0.9 L/s: 3.79 W at 82 rpm, 25.1 % with the jet on the inner bucket half, 14.2 % at the outer edge. Wheel 450 mm with 16 blades: 57 % at 1 m3/h, 14 % at 10 m3/h; plain version 23 %. My momentum formula with 15 % splash loss gives 3.91 W for the first case against 3.79 W measured.
- Source: https://dinamika.unram.ac.id/index.php/DTM/article/download/970/pdf; https://e-jurnal.pnl.ac.id/polimesin/article/download/6543/4715.
- Confidence: High.

**Expected power, torque and speed on today's tower height (nozzle 176 mm above the axis, 84 mm water above the nozzle end). Real child-built wheels are taken as 45 to 75 % of the model.**

- Numbers: 8 mm nozzle, 3.0 L/min: model stall 5.3 mNm, best 42 to 47 mW at 180 to 190 rpm with 2.2 to 2.4 mNm, runaway above 300 rpm. Realistic: 19 to 35 mW, stall 2.4 to 4.0 mNm. 6 mm nozzle, 1.75 L/min: model stall 3.6 mNm, best 25 mW at 180 rpm with 1.3 mNm. Realistic: 11 to 19 mW, stall 1.6 to 2.7 mNm. Efficiency on the full 320 mm drop: about 30 % model, 12 to 23 % realistic. (1 mNm = 1 Nmm).
- Source: Own quasi-static model (half-tube capacity with centrifugal tilt, jet momentum, 15 % splash).
- Confidence: Medium.

**Expected values with only 150 or 200 mm between tank level and the lowest point of the wheel, nozzle 8 to 10 mm above the wheel top. Taller towers give clearly more power.**

- Numbers: 200 mm: 1.5/2/3/4 L/min give 49/65/98/131 mW water power and 17/22/30/38 mW model shaft power at 100 to 110 rpm, torque 1.5/1.9/2.9/3.6 mNm, efficiency 35/34/31/29 %. 150 mm: 14/18/24/30 mW at 90 rpm. Realistic is 45 to 75 % of this, i.e. 13 to 26 % efficiency. With 100 mm head a 120 mm wheel cannot be overshot; undershot with half-tubes (jet 1.4 m/s, u/v 0.3 to 0.4) means 80 to 105 rpm and roughly 15 to 25 mW at 3 L/min.
- Source: Own model; undershot values use the speed ratio and 53 % from the impulse wheel paper above, derated to 30 to 50 % (estimate).
- Confidence: Medium.

**Bucket count hardly matters once the jet always finds an open bucket. Disc distance hardly matters either.**

- Numbers: Half-tubes 20 mm outside diameter, jet 48 mm off axis, 3 L/min: n=3 26 mW (42 % of positions without an open bucket), n=4 35 mW (23 %), n=5 43 mW (4 %), n=6 44 mW (0 %), n=8 42 mW, n=12 39 mW. For a low gravity tower 12 to 16 buckets are 5 to 10 % better than 8. Disc distance 15/25/35/45 mm changes jet-driven power by less than 1 %, low-tower power 24.6/28.4/30.6/32.1 mW.
- Source: Own model.
- Confidence: Medium.

**The no-load current decides whether a small motor works as generator here: friction power = no-load current x generated voltage. A 130-size toy motor is unsuitable, RF-300 types are right.**

- Numbers: Calculated from catalogue values (V per 1000 rpm / friction torque / winding resistance): FA-130RA-14150 0.32 V / 0.33 mNm / 3.3 ohm (110 mA); FA-130RA-2270 0.15 / 0.29 / 0.7 (200 mA); FF-130SH-11340 1.17 / 0.33 / 13 (30 mA); RE-260RA-18130 0.41 / 0.29 / 2.1 (75 mA); RF-300CA-11440 0.81 / 0.14 / 11.8 (18 mA); RF-300CA-09550 1.02 / 0.12 / 20 (12 mA); RF-300FA-12350 0.81 / 0.17 / 7.7 (22 mA); RF-370CA-12560 3.1 / 0.54 / 26 (18 mA); RF-500TB-12560 2.1 / 0.40 / 17 (20 mA); RF-330TK-07800 1.58 / 0.06 / 60 (4 mA).
- Source: https://mikrocontroller.net/attachment/641472/Mabuchi_Motors_Complete.pdf (pages 82, 69, 46, 41, 39, 33, 29, 34).
- Confidence: High.

**The 24 mm solar motor starts most easily. Independent sources confirm its low breakaway torque and voltage constant.**

- Numbers: Shop data for a bare 300-size solar motor: starts at 180 mV and 8 mA, about 6000 rpm at 6 V; with roughly 9 mNm/A that is about 0.07 mNm breakaway including cogging. Measured fischertechnik solar motor (2 V, 2300 rpm, 12 mA, stall 151 mA, 1.1 mNm): 0.80 V per 1000 rpm, 0.09 mNm friction. With a 27:1 gearbox it starts at 0.4 V and 25 mA.
- Source: https://www.voelkner.de/products/820933/Sol-Expert-90002L-SOL300-Solarmotor.html; https://ftcommunity.de/knowhow/bauteildaten/motoren/ft69205_neu.pdf; https://www.rapidonline.com/sol-expert-solar-motor-with-drive-voltage-range-0-4-5-9v-60-3847.
- Confidence: Medium.

**The best speed-up ratio with an RF-300 type is 5 to 6. The larger RF-500 stalls weak wheels at that ratio, and a red LED cannot be lit directly by an RF-300CA-11440.**

- Numbers: 3 L/min, wheel at 75 % of model, bearing 0.1 mNm, open-circuit voltage: RF-300CA-11440 0.91 V (3.75:1), 1.12 V (5:1), 1.25 V (6:1), 1.42 V (8:1); maximum electrical power 9.5 mW at 5 to 6:1. Weak wheel (45 %): 0.74, 0.83, 0.86, 0.83 V. FA-130 at 3.75:1: 0.25 V, weak wheel 0.14 V. RF-500TB weak wheel: 0.70 V at 3.75:1, stalls at 6:1. With a 0.45 mNm bearing: RF-300 0.95 V at 5:1, weak 0.58 V. Small red LEDs need about 1.8 to 2 V. RF-300CA-09550 at 8:1 gives 2.0 V only with a good wheel.
- Source: Own coupling of wheel model and motor data.
- Confidence: Medium.

**General generator rules from a motor maker match this: precious-metal brushes for small currents, gear up slow drives with a spur stage, and expect voltage sag with high winding resistance.**

- Numbers: Rule 4: use gearing for very low speeds, back-drivable spur or at most two planetary stages. Rule 5: precious metal brushes for small currents and a load of several kOhm for measuring.
- Source: https://support.maxongroup.com/hc/de/article_attachments/360006376480.
- Confidence: High.

**The original gear pair does not mesh as gears should. It is not only the 8 teeth: the two outlines are not conjugate.**

- Numbers: Large gear 30 teeth, outside diameter 60.0, root 52.0 mm; pinion 8 teeth, 20.0 / 12.0 mm; ratio 3.75; both 7 mm wide. Simulated from the real outlines: teeth jam below 36.9 mm centre distance. At 37.0 mm the gear position error is 1.16 deg peak to peak on every tooth, i.e. 0.57 mm at the pitch circle; at 38.0 mm 1.31 deg with 1.3 to 1.6 mm free play. The same test on correct involute pairs gives 0.003 to 0.005 deg.
- Source: Own mesh simulation.
- Confidence: High.

**Why very low tooth numbers run badly: undercut starts below 17 teeth at 20 degrees and eats the usable flank, so contact ratio falls towards 1 and the drive hands over with a jerk.**

- Numbers: Undercut-free z = 2(1-x)/sin2(alpha); 17 teeth at 20 deg, 11.2 at 25 deg. Shift needed at 20 deg: x = 1 - (z/2) sin2(alpha) = +0.30 for 12 teeth, +0.42 for 10, +0.53 for 8. Textbook 8/30 pair at 20 deg without shift: effective contact ratio only 1.12. 12/60 with x = +0.3/-0.3: 1.52.
- Source: KHK Gear Technical Reference, equations 3.4, 3.7, 3.9, 3.10: https://khkgears.us/media/izojpong/gear_guide1.pdf; contact ratios own calculation.
- Confidence: High.

**Printable gear values: module 1.5 to 2 is the easy range with a 0.4 mm nozzle, 1.0 the lower limit for light loads. Printed PLA flanks are off by about 0.07 mm, so backlash must be built in.**

- Numbers: Guide: module 1.0 lower limit, 12 to 14 teeth minimum at 20 deg, offset each flank 0.1 to 0.2 mm per gear, total 0.2 to 0.4 mm, print flat. Measured profile deviation of printed PLA gears 0.067 +/- 0.02 mm. Simulation, 12/60, teeth thinned 0.15 mm per gear, every surface printed 0.07 mm too fat: jams at nominal distance, 0.16 mm play at +0.2 mm, 0.23 mm at +0.3 mm; 0.53 mm play at +0.3 mm if the print is perfect.
- Source: https://www.sovol3d.com/blogs/news/3d-printing-gears-that-actually-work-backlash-orientation-and-material-tips; https://www.mdpi.com/2673-4591/113/1/38; own check.
- Confidence: Medium.

**Without an overflow the test is unfair: tank level changes flow and jet power strongly.**

- Numbers: Nozzle flow with discharge coefficient 0.80 at 34/64/84/114 mm head above the nozzle end (10/40/60/90 mm water in the tank): 8 mm 1.97/2.70/3.10/3.61 L/min, 6 mm 1.11/1.52/1.74/2.03 L/min, 5 mm 0.77/1.06/1.21/1.41 L/min. Level 50 mm lower from 84 mm: flow -36 %, jet power at the nozzle -74 %. Level 2 mm lower: flow -1.2 %, jet power -3.6 %. Literature coefficient for a short tube is 0.82 to 0.855.
- Source: Own calculation; coefficient https://www.codecogs.com/page/1391.
- Confidence: High.

**Overflow standpipe sizing: the water stands only a few millimetres above the rim and the flow follows a weir law of the pipe perimeter.**

- Numbers: Q = 2/3 C pi D h sqrt(2 g h), C = 0.54 + 0.91 h/D for pipes standing up into the tank. Level above rim for 1/2/3/4/6 L/min: inside diameter 16 mm 2.9/4.3/5.4/6.3/7.8 mm; 20 mm 2.6/4.0/5.0/5.8/7.3 mm; 25 mm 2.4/3.6/4.5/5.3/6.7 mm; 30 mm 2.1/3.3/4.2/4.9/6.2 mm. A straight 60 mm wall notch is no better: 2.9/4.5/6.0/7.3/9.6 mm. Pipe data come from larger pipes; surface tension may add 2 to 3 mm at very small flow (estimate).
- Source: Padulano and Del Giudice 2018, equations 3a and 4, archived copy https://web.archive.org/web/2023id_/https://iris.unina.it/retrieve/e268a732-02be-4c8f-e053-1705fe0a812c/2018_Vertical%20Drain%20and%20Overflow%20Pipes%20Literature%20Review%20and%20New%20Experimental%20Data.pdf; table own calculation.
- Confidence: Medium.

**The drop pipe must stay an open film-flow drain, otherwise it gulps and the level pumps up and down. For 6 L/min this needs at least 20 mm inside diameter.**

- Numbers: Rule Q = 27.8 r^(5/3) D^(8/3) (US gpm, inch, r = filled share). At r = 1/4: 16 mm 3.0, 18 mm 4.2, 20 mm 5.5, 22 mm 7.1, 25 mm 10.0, 30 mm 16.3 L/min; at r = 7/24: 20 mm 7.1, 25 mm 12.9 L/min. The formula was made for 75 mm drains and larger, so it is an extrapolation. A university head tank keeps the level 2 to 3 mm above its overflow pipe for constant head.
- Source: https://nvlpubs.nist.gov/nistpubs/Legacy/MONO/nbsmonograph31.pdf (equation 53); https://web.archive.org/web/2023id_/https://uta.pressbooks.pub/appliedfluidmechanics/chapter/experiment-6/.
- Confidence: Medium.

**The plain 10 mm printed shaft in a printed bearing uses up about as much torque as a wheel delivers at its best point. This is the biggest avoidable loss of the bench.**

- Numbers: Rotating weight about 107 g = 1.05 N (shafts 20.6 g from the slicer, gear 15 g, two CDs 31 g, tube pieces 25 g, water 15 g; estimate). Friction torque = mu W r: 10 mm printed on printed 1.1 / 1.6 / 2.6 mNm for mu 0.2/0.3/0.5; 6 mm journal 0.6 to 1.6; 4 mm stainless pin in plastic 0.3 to 0.7; 3 mm pin 0.24 to 0.55; shaft lying on two printed 22 mm rollers with 3 mm pins 0.25 to 0.36 mNm.
- Source: Own calculation; friction: printed PLA on steel, dry, static force 9 N at 30 N load = 0.30, PETG 0.27, https://tribology.rs/journals/2024/2024-1/9-1546.pdf; oiled PLA at most 0.18, dry PLA 0.3 to 0.6, https://scidar.kg.ac.rs/bitstream/123456789/22509/1/184.pdf.
- Confidence: Medium.

**Plastic against steel runs with less friction and wear than the same plastic against itself, so a steel pin in a printed bearing beats a printed shaft.**

- Numbers: Shown for acetal: against steel both wear rate and friction of the unmodified grade are much lower than against itself.
- Source: https://www.emcoplastics.com/assets/pdf/delrin/Delrin%20Low%20Wear%20Low%20Friction%20Brochure%20Dupont.pdf.
- Confidence: High.

**Open or shielded ball bearings have practically no friction here, but rubber-sealed 608-2RS bearings would stop the wheel completely.**

- Numbers: SKF model: seals M = 0.028 ds^2.25 + 2 with ds = 10.55 mm gives 7.6 Nmm per 608-2RSH, about 15 mNm for two, against 2 to 5 mNm stall torque of a wheel. Open 608, 6800 or 688 at 0.5 N and 100 rpm: 0.01 to 0.02 mNm with grease, 0.001 mNm in water. Two 22 mm rollers on such bearings under a 10 mm shaft: below 0.02 mNm. A 10 mm shaft needs 6800 (10x19x5), not 608 (8x22x7) or 688 (8x16x5).
- Source: https://cdn.skfmediahub.skf.com/api/public/0901d1968065e9e7; ds from https://www.coolenbearings.com/skf/ball-bearings/deep-groove/608-2rsh; calculation.
- Confidence: High.

**Standard chrome-steel bearings rust in wet use. Stainless (440 / X65Cr13) is suitable for fresh water, polymer bearings with glass or stainless balls do not rust.**

- Numbers: Chrome steel 52100: poor corrosion resistance, needs an oil film. 440 grade: usable in fresh water and weak chemicals, load capacity about 20 % lower, irrelevant here.
- Source: https://www.smbbearings.com/firebrick/ckeditor/plugins/upload/Uploads/Documents/Steel_bearings_guide.pdf; https://igus.co.uk/info/why-plastic-ball-bearings.
- Confidence: High.

**Common brushless mini pump family with 8 mm hose stubs: only the 12 V versions can feed the 8 mm nozzle at the height of this bench.**

- Numbers: DC30A: overall 55.7 x 42.5 x 50.5 mm with bracket, body about 40 x 25 to 26.5 x 34 mm, 50 g, inlet and outlet stub 8.0 mm outside, 16 mm long. Flow at 0.40 m head read from the maker's diagram (+/-0.05): 4.5 V 0.73, 5 V (0.55 W) 1.03, 6 V 1.30, 7 V 1.89, 9 V (1.26 W) 2.35, 12 V 2.2 W 2.60, 12 V 2.76 W 3.16, 12 V 4.2 W 3.82 L/min; maximum head 0.6 to 3.0 m. On this bench (0.38 m lift, 0.55 m of 8 mm hose, 8 mm bracket bore): 5 V 1.0, 9 V 2.2, 12 V 2.2 W 2.4, 12 V 4.2 W 3.6 L/min.
- Source: https://m.made-in-china.com/product/Mini-Water-Pump-DC-Water-Pump-875254385.html (table, curve and drawing images); operating points own calculation.
- Confidence: Medium.

**Other pump classes for the pump pocket and hose choice.**

- Numbers: Small brushed pump 3 V, 100 mA: body 23.5 mm diameter x 45 to 46 mm. DFRobot 3 to 6 V, 150 to 370 mA: 80 to 100 L/h, lift only 0.25 to 0.45 m, 5 mm hose (almost no flow at 0.4 m). 5 V USB brushless: 3.5 to 9 V, 350 mA, max 200 L/h, lift 0.4 to 1.5 m. Caravan pump 12 V, 40 W: 38 mm diameter x 105 mm, 10 L/min, 10 to 12 mm hose. The original pump pocket is 25.8 mm wide and up to 38.6 mm long with 2 x 5 mm inlet slots; the original pump type is not known.
- Source: https://www.adafruit.com/product/4546; https://www.farnell.com/datasheets/4558745.pdf; https://littlebirdelectronics.com.au/products/5v-brushless-portable-submersible-pump.md; https://www.reimo.com/camping-shop/wasser-sanitaer-campingtoilette/tauchpumpe-12v-zubehoer/13766/tauchpumpe-10-l/min; pocket own measurement.
- Confidence: Medium.

**The 6 mm bore with a sharp bend in the original hose bracket wastes more head than the lift itself at higher flow.**

- Numbers: Extra head for hose plus bracket: bore 6 mm 48/121/210/460/804 mm at 1/1.5/2/3/4 L/min; bore 8 mm 23/66/113/242/416 mm. Loss factor 2.0 for the bracket is an estimate.
- Source: Own calculation; geometry of Wasserkraftwerk - Füllstutzen.step.
- Confidence: Medium.

**Safe supply: stay at or below 12 V DC from batteries or a power bank. Toys are limited to 24 V, school rules treat up to 25 V AC / 60 V DC as harmless to touch, and phone or laptop chargers are mostly not accepted as safely separated.**

- Numbers: 24 V DC maximum for toys, transformer never part of the toy. German accident insurer: at most 25 V AC or 60 V DC; suitable sources are safety transformers, rechargeable batteries, batteries, solar modules; chargers for phones or laptops mostly lack safe separation and are therefore unsuitable.
- Source: https://www.legislation.gov.uk/eudr/2009/48/annex/II/division/IV; https://publikationen.dguv.de/widgets/pdf/download/article/2603.
- Confidence: High.

**CD dimensions by standard. The disc is flat and reliably supported only between 26 and 33 mm diameter; outside 33 mm it may bulge by 0.4 mm. The original 35 mm flange and 18 mm inner shoulder both miss this zone.**

- Numbers: Outside 120.0 +/-0.3 mm; hole 15.0 +0.1/-0 mm; thickness 1.2 +0.3/-0.1 mm (1.1 to 1.5); clamping zone 26 to 33 mm diameter; between 15 and 26 mm the surface may be 0.2 to 0.4 mm lower; between 33 and 44 mm it may stand 0.4 mm proud; mass 14 to 33 g.
- Source: https://ecma-international.org/wp-content/uploads/ECMA-130_2nd_edition_june_1996.pdf (sections 8.2 to 8.7).
- Confidence: High.

**Exact motor dimensions for the mounts.**

- Numbers: FA-130: 20.1 mm across the round sides, 15.1 mm across flats, case 25.0 mm long, front boss 6.15 x 1.7 mm, rear boss 10.0 x 2.3 mm, shaft 2.0 mm, 9.4 mm out of the case face, overall 38.0 mm, 17 g. FF-130: 20.4 x 15.4 x 25.1 mm, boss 6.15 x 1.6, shaft 2.0 x 11.55 mm. RE-260: 23.8 mm round, 26.9 mm, shaft 2.0 x 8.6 mm. RF-300: 24.4 mm round, 12.3 mm long (12.8 with rear boss), front boss 6.45 x max 1.0, shaft 2.0 mm, 6.05 mm (CA) or 7.0 mm (FA/EA) out, six M1.7 holes on 16.5 mm circle, screw depth max 1.1 mm, 22 g; the school version has a 10 mm long shaft. RF-500TB: 32.0 mm round, case 17.5 mm (19.5 to 22.8 with rear parts), boss 6.2 x 1.9, shaft 2.0 x 10.7 mm, two M2.6 holes 22.0 mm apart, 45 g.
- Source: https://mikrocontroller.net/attachment/641472/Mabuchi_Motors_Complete.pdf; https://asset.conrad.com/media10/add/160267/c1/-/gl/003414403DS00/karta-katalogowa-3414403-sol-expert-51505-150-ma-5v-mit-rf300l-modul-solarny.pdf.
- Confidence: High.

**Clear PVC hose sizes. The original nipple belongs to an 8 mm hose.**

- Numbers: 6x9: wall 1.5 mm, 44 g/m, 7.5 bar, bend radius 81 mm. 8x11: wall 1.5 mm, 6 bar, Shore A 77. 8x10: wall 1.0 mm, 35 g/m. Usable -15 to +50 or 60 C depending on maker. Original nipple: cone 8.0 mm at the tip to 9.0 mm at the base over 10 mm, bore 6.0 mm, so 0 to 12 % stretch on an 8 mm hose. No tolerance table found.
- Source: https://docs.rs-online.com/4c59/A700000007656918.pdf; https://shop.hansa-flex.de/de_DE/compressed-air-technology/hoses-and-tubes/soft-pvc-hoses/pvc-hoses-clear/psk-08-1-5/p/PSK08-1-5; https://www.bevo.com/datasheet/download/f195bd43e5941355739abc0f90bdd8b0; nipple own measurement.
- Confidence: High.

**The children's buckets are pieces of white plastic pipe and rectangular cable duct (photo). Standard conduit has 16, 20 or 25 mm outside diameter.**

- Numbers: Pipe pieces look about 16 to 20 mm in diameter and 25 to 30 mm long (estimate from a blurred photo). Conduit outside diameters 16/20/25/32 mm, sold in 2 and 3 m lengths.
- Source: Photo of the workshop table; https://shop.e2.at/daten/artikel/pdf/Datenblatt_E-Rohrstarr-L_3001000xx150x.pdf.
- Confidence: Medium.

## Design rules

- **Fix the wheel axis at one indexed position relative to the jet:** 50 mm horizontal distance jet to axis, tolerance +/-2 mm (axis at y = 87 in the tower frame, nozzle at y = 37). *Why:* Power changes from 14 mW at 25 mm to 47 mW at 50 mm offset. A freely sliding bearing clip changes the result more than the child's wheel does. Two published tests put the best jet at 56 to 60 degrees from the top.
- **Keep the tower height, do not lower it:** Nozzle end 170 to 200 mm above the wheel axis (176 today). *Why:* The jet pushes the buckets, so fall height is power: 42 to 47 mW against 28 mW with the nozzle only 15 mm above the wheel, both at 3 L/min in the model.
- **Reference wheel for the instructions:** 6 to 8 half-tubes, 20 or 25 mm outside diameter, edge at the CD rim, opening pointing straight up when the bucket is at 3 o'clock on the jet side; at least 5 pieces; disc distance 25 mm is enough. *Why:* From 5 to 6 pieces on the jet always finds an open bucket and the wheel starts from any position. More pieces add nothing in jet operation.
- **Speed the parts must allow:** 90 to 250 rpm under generator load, above 300 rpm free running; best speed ratio bucket/jet 0.3 to 0.5 at a jet of about 2 m/s. *Why:* Sets gear ratio, balance and splash guard.
- **Friction budget at the wheel shaft:** Bearings at most 0.3 mNm, bearings plus gears plus generator at most 1.0 mNm. *Why:* A weak wheel on the 6 mm nozzle stalls at about 1.6 mNm. Today's bearing alone takes an estimated 1.1 to 2.6 mNm.
- **Bearing type:** 4 mm stainless axle in open plastic U slots 4.4 to 4.6 mm wide, or the shaft laid on two 22 mm rollers at +/-45 degrees per side; no snap lips; 1 to 2 mm side play. *Why:* Friction falls with journal radius: 4 mm pin 0.3 to 0.7 mNm, rollers 0.25 mNm or less. The wheel can be dropped in without tools.
- **If ball bearings are used:** Open or metal-shielded (ZZ), stainless or polymer, grease washed out; 6800 for a 10 mm shaft, 608 or 688 for 8 mm. Never 2RS. *Why:* Rubber seals cost about 7.6 mNm per bearing, more than a wheel can deliver. Chrome steel rusts.
- **Generator:** RF-300 solar motor, no-load current at most 20 mA, about 0.8 to 1.0 V per 1000 rpm; pocket 24.7 mm diameter, clearance for the 6.45 x 1 mm boss, splash cover. *Why:* Breakaway about 0.07 to 0.19 mNm against 0.3 mNm for a 130 motor, and 2.5 times the voltage.
- **If a 130-size motor must also fit:** Pocket 20.7 mm across the round sides x 15.7 mm across flats. *Why:* Covers FA-130 (20.1 x 15.1) and FF-130 (20.4 x 15.4). Expect only 0.1 to 0.25 V.
- **Gear ratio:** 5:1, acceptable 4:1 to 6:1. *Why:* Gives the most voltage from weak wheels and still 90 % of the best value for good ones. 8:1 and more stalls weak wheels.
- **Gear pair:** Involute, 20 degrees, 12/60 teeth, module 1.0: centre distance 36.0 nominal, build 36.3 mm, outside diameters 14.6 and 61.4 mm. Alternative module 1.25: 45.0 nominal, build 45.3 mm, 18.25 and 76.75 mm. *Why:* The module 1.0 pair takes almost the same space as the original (60 mm gear, about 37 mm distance). The module 1.25 gear would touch the post pockets if it sits further out than 38 mm from the centre plane.
- **Profile shift and minimum teeth:** Pinion x = +0.30, gear x = -0.30; never fewer than 12 teeth without checking, 10 only with x = +0.42. *Why:* Removes the undercut and gives contact ratio 1.52 instead of 1.12.
- **Backlash:** Thin the teeth of each gear by 0.15 mm and add 0.3 mm to the centre distance; fixed motor position, no sliding. *Why:* Leaves 0.23 mm play even if every printed surface is 0.07 mm too large, 0.53 mm if the print is exact.
- **Overflow standpipe in the tank:** Inside diameter 25 mm (minimum 20), rim 60 mm above the tank floor, at least 20 mm freeboard above the rim, open top, drop pipe ends in air above the lower water level. *Why:* Level stays within 2.4 to 6.7 mm above the rim for 1 to 6 L/min. A pump change from 6 to 4 L/min with the 8 mm nozzle open changes the nozzle flow by about 1.4 %.
- **Nozzle and pump must match:** Pump at least 1.2 times nozzle flow at working height. Nozzle flow at 60 mm water: 5 mm 1.2, 6 mm 1.75, 7 mm 2.4, 8 mm 3.1 L/min. *Why:* Only a running overflow keeps the head constant. A 5 V / 110 L/h pump (about 1.0 L/min here) cannot even hold the 6 mm nozzle.
- **Bore of the whole water path:** At least 8 mm, bend radius at least 8 mm. *Why:* The 6 mm bracket costs 0.46 m of head at 3 L/min including hose, 8 mm costs 0.24 m.
- **Water levels:** Fill 1.3 to 1.4 L. In operation lower basin at most 38 mm deep, tank 60 mm deep (0.53 L). *Why:* The wheel hangs 40 mm above the basin floor and must not dip. With the pump off the lower level rises to about 64 mm, still below the 90 mm rim.
- **CD hub:** Spigot 14.7 to 14.8 mm; both clamp faces ring-shaped from 26 to 32 mm diameter; accept 1.1 to 1.5 mm disc thickness. *Why:* This is the only flat zone defined by the standard. The original 35 mm flange sits on the possible 0.4 mm ridge.
- **Hose nipple:** For 8 mm hose 8.0 to 9.0 mm cone over 10 to 12 mm, bore 6.5 mm or more. For 6 mm hose 6.0 to 7.0 mm. *Why:* Same fit as the proven original, with more bore.
- **Supply voltage:** 12 V DC or less from battery pack or power bank, no mains charger at the basin. *Why:* Toy limit is 24 V; chargers are mostly not safely separated.

## Recommendation

Keep the principle and the tower height, and change six things. 1) Make the bearing position fixed: notch or socket so that the wheel axis stands 50 mm beside the vertical jet and about 176 mm below the nozzle end. This alone makes tests comparable and can give up to three times more power than the closest clip position. 2) Replace the 10 mm printed journals: a 4 mm stainless axle dropped into open U slots (4.4 to 4.6 mm wide, 1 to 2 mm side play) is the cheap solution; two 22 mm rollers per side is the better one. No rubber-sealed bearings. 3) Use a 24.4 mm RF-300 solar motor in a 24.7 mm pocket with a splash cover. The original pocket (16.3 x 16.6 mm) fits neither this motor nor a 130, so the old motor has to be measured first. 4) Replace the gears: involute, 20 degrees, 12/60 teeth, module 1.0, shift +0.3/-0.3, teeth thinned 0.15 mm per gear, centre distance 36.3 mm, fixed. This pair fits the space of the old one. If module 1.0 proves too fine in a test print, use module 1.25 at 45.3 mm and keep the gear within 38 mm of the centre plane. 5) Print a 25 mm inside diameter overflow standpipe into the tank, rim 60 mm above the floor, tank inside height about 85 mm, drop pipe ending above the lower water level. Always refill with the plug in, then pull the plug. 6) Use at least 8 mm bore from pump to tank and choose the pump by flow at 0.4 m: 12 V, 240 L/h class (about 3.6 L/min here) for the 8 mm nozzle, 12 V 200 L/h or 9 V 170 L/h class (2.2 to 2.4 L/min) for the 6 mm nozzle. Clamp the CDs only between 26 and 32 mm diameter. Expected result at 3 L/min with an RF-300 at 5:1: about 0.5 to 0.8 V open circuit for a weak wheel and 0.9 to 1.1 V for a good one, against roughly 0.1 V or a standstill with a 130 motor and printed 10 mm bearings (all model values). Measure with a multimeter in the 2 V range; do not promise a directly lit LED. Before the final print, test one gear pair, one bearing pair and the standpipe.

## Still unknown

- Which motor the bench of 2025 had: its pocket matches no catalogue size I checked.
- Which pump and supply it had. The pocket is 25.8 x 38.6 mm.
- What is measured in the workshop (voltage, current, a lamp, speed). This decides whether RF-300 at 5:1 is enough or a boost circuit is needed.
- Cogging torque of these motors: no published measurement found. Only the breakaway estimate from the starting current (0.07 to 0.19 mNm for 300-size motors). Quick test: a 1 g weight on a 10 mm arm equals 0.098 mNm.
- Friction of wet PLA on PLA: no study found. The 1.1 to 2.6 mNm for the old bearing is an estimate from dry values and an estimated 107 g rotating mass.
- My wheel model is not verified at 120 mm. It matches one published 240 mm wheel within 4 %, but surface tension, splash and crooked hand-built buckets can change results by 30 to 40 % or more. The 45 to 75 % range for children's wheels is a judgement, not a measurement.
- The overflow formulas come from much larger pipes. Level offsets of 2 to 3 mm from surface tension on a printed rim are possible and need a test.
- Pump curves are maker values read from a diagram. Real pumps of this class may deliver less, and power banks may switch off at small loads (not checked).
- Exact pipe and cable duct sizes the children use, and their inside diameters.
- Hose tolerances: no maker table found for the three sizes; only nominal dimensions are confirmed.
- A low-friction alternative motor (RF-330TK-07800, 4 to 6 mA no-load, 1.58 V per 1000 rpm, 1.5 mm shaft) would light an LED in the model, but I found no shop that sells it.
- Several original papers block direct download. I read public Internet Archive copies of the same repository files; the links given are those copies.
