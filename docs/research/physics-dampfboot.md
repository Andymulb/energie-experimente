# Steam boat: thrust, Tesla valve, heat

> This page collects research. It is no guide for burning candles. The rules for the boat are in [SAFETY.md](../../SAFETY.md#steam-boat).

Why the boat moves, what the Tesla valve does to the thrust and how hot everything gets. The thrust model is in `tesla-valve-thrust/`.

> This page was written without knowing that our boat of 2025 did run and that its ABS plastic soon began to melt. The heat estimates below were too low. [fast-boat](fast-boat.md) has the newer ones.

## Findings

**VERDICT: the Tesla valve in the bow branch does not help the boat. Even a perfect check valve would add only a little thrust, and the real valve costs roughly a third to a half of the thrust of the same engine with the bow port closed.**

- Numbers: Net thrust of today's valve as a share of the closed-bow boat, same bubble stroke, stern bore 4 mm: 52-64 % if water could be pumped freely through the boiler, 46-53 % if the steam bubble blocks net flow. Bore 5 mm: 62-72 % / 58-63 %. Bore 3 mm: 39-50 % / 32-40 %. Same peak pressure: 75 / 65 %. Same mechanical power: 63 / 53 %. Perfect check valve at the bow: +12 % (same stroke or power), +26 % (same pressure). Monte Carlo over 400 parameter sets: 5/50/95 percentiles 51/65/76 % (free) and 38/54/67 % (blocked), best single draw 83 %.
- Source: Own lumped model in tesla-valve-thrust/, thrust_model.py and thrust_results.txt (inertia, Womersley and Blasius friction, quadratic losses, valve losses from own 3D flow simulation).
- Confidence: Medium.

**Reason: thrust comes only from the ejected jet. Water sucked in, whether at bow or stern, gives practically no force, so moving the intake to the bow gains nothing, while the leaky valve lets part of the ejected water escape forwards.**

- Numbers: Test boat with reversible pump, bore 4.4 mm, 1 litre in 64 s: 72 mm/s when blowing, below 1 mm/min when sucking. In a 45 mm/s counter-stream, bow suction gave 0 mN. In my model today's valve loses 21 % of the ejected volume through the bow (0.5 ml, 8 Hz).
- Source: http://www.eclecticspace.net/poppop/jy/Proof_of_propulsive_dissymmetry_V2.pdf; leak share: own model.
- Confidence: High.

**The researcher who ran those tests had the same idea (suck at the bow, blow at the stern) and dropped it as useless. An experienced builder says valved engines can be made to run, but not with more power. A builder with ball check valves got one cycle and then stalling. He then chose a thrust augmentor because the Tesla conduit was too complex to make; one reader who tried an augmentor measured about half the original speed.**

- Numbers: No quantified success of any valved pop-pop boat was found.
- Source: https://www.instructables.com/How-Not-to-Build-A-Valved-Pop-Pop-Boat/ and https://web.archive.org/web/2016/http://www.instructables.com/id/How-To-Make-a-Valved-Pop-Pop-Boat/?ALLSTEPS (article and reader comments).
- Confidence: Medium.

**Each channel has 24 loops.**

- Numbers: 5 parallel channels x 3 stacked layers x 8 loops = 24 loops in series per channel, 120 in total. Channel round, 2.00 mm bore (3.14 mm2), layer centres z = -3, 0, +3 mm, lateral pitch 8 mm. Loop pitch 10.0 mm along the path (9.487 mm along the boat), main line zigzags +/-18.4 deg, loop centreline radius 2.0 mm (inner 1.0, outer 3.0), loop turns 158 deg and meets the main line about 59 deg off it (derived), teardrop island 5.11 x 2.37 mm.
- Source: Measured: mesh sections of Teslaventil - Boot.stl.
- Confidence: High.

**The valve is installed the right way round for its idea: the easy direction is bow to boiler in all three layers. The tips of the teardrop islands point in the easy direction.**

- Numbers: Path: bow slots, layer z=-3 aft, z=0 forward, z=+3 aft, stern U-turn, collector 4.47 mm bore (15.7 mm2, equal to 5 channels), two risers about 3.2 mm, post bore 4.47 mm, cap bore 6.20 mm. Bow slots open forwards and downwards, so leakage pushes the boat back.
- Source: Measured geometry, confirmed by own flow simulation.
- Confidence: High.

**The kit is made for a 6 mm outside diameter tube bent on a 15 mm pin. The tube bore is not documented.**

- Numbers: Cap bore 6.20 mm, bending jig gap 6.2 mm, pin 15.0 mm diameter and 20 mm long (room for at most 3 turns), stern clip bore about 6.4 mm. Coil outside diameter about 27 mm. Tea light recess 39.0 mm diameter, 1.0 mm deep, centre at y = 24.5, only 59 mm ahead of the transom (y = 83.5). Deck z = 6.5.
- Source: Measured.
- Confidence: High.

**The valve makes priming hard and drives the hull print time.**

- Numbers: Water volume inside the hull 10.9 ml, about 16 ml with cap and tube (estimate for 4 mm bore), against 1.6 ml for a 500 mm tube of 2 mm bore. Capillary force holds an air plug in a 2 mm channel with roughly 80-140 Pa each (estimate), and once one of five parallel channels has filled, the others are no longer flushed reliably. Hull baseline: 8.79 h, 69.1 g, 1770 layers, printed standing on the transom.
- Source: Own measurement; slicing of the original project; capillary estimate 2*sigma/r.
- Confidence: Medium.

**Loss coefficients per loop of the actual valve, steady flow. As a valve it is good: it starts to pay off at about Re 100 and reaches a resistance ratio (diodicity) of about 3.**

- Numbers: K = pressure drop per loop / (0.5 rho u2), u in the 2 mm channel. Easy: 3.95 at Re 69, 2.55 at 128, 1.85 at 235, 1.50 at 429, 1.30 at 803. Hard: 4.88 at 66, 4.14 at 113, 4.13 at 188, 4.45 at 319, 4.14 at 611. Diodicity 1.23 / 1.42 / 1.76 / 2.07 / 2.6 / 2.8 / 3.0 at Re 70 / 100 / 150 / 200 / 300 / 400 / 600. Finer grid (32 instead of 24 cells): easy 6-9 % lower, hard 1-3 % lower, thrust verdict unchanged within 1 point.
- Source: Own 3D lattice-Boltzmann simulation of the CAD channel (periodic, endless chain of loops); straight-pipe check 4-16 % high on laminar friction.
- Confidence: Medium.

**Pulsating flow gives no bonus for this valve at boat conditions.**

- Numbers: Zero-mean oscillating pressure, 2 mm channel in water: net flow as a share of the swept flow 11 % (peak Re 215, 8 Hz), 25 % (Re 600, 8 Hz), 24 % (Re 595, 14 Hz), 28 % (Re 640, 5 Hz), 33 % (Re 1283, 8 Hz). That is 0.68 to 1.09 times the quasi-steady prediction. Inertial length 0.74-0.85 of the path length.
- Source: Own simulation.
- Confidence: Medium.

**Mean stern jet thrust of the classic boat (bow closed, one stern exit, 4 mm bore, sinusoidal bubble): T = pi*rho*(V*f)^2/d^2.**

- Numbers: 0.3 ml: 0.44 / 1.13 / 3.97 mN at 5 / 8 / 15 Hz. 0.5 ml: 1.22 / 3.14 / 11.0 mN. 1.0 ml: 4.9 / 12.5 / 44 mN. Needed peak pressure: 1.6 / 4.0 / 13.7, 2.7 / 6.7 / 22.8, 5.4 / 13.5 / 46 kPa. Real engines show about 2 to 8 kPa, so large strokes at 15 Hz are unrealistic. A tea light level is about 0.2 ml at 10-12 Hz and about 1 mN (estimate, 2 mW).
- Source: Formula: http://www.eclecticspace.net/poppop/jy/Pop-pop_propulsion_and_momentum_theory_V2_5.pdf; numbers: own model.
- Confidence: Medium.

**Today's valve would pump water from bow to stern only if water could flow freely through the hot coil. The flame cannot heat that much, so in reality the steam bubble blocks it or the coil gets flooded.**

- Numbers: Pumped flow in the model: 0.12 / 0.25 / 0.62 ml/s (0.3 ml at 5 / 8 / 15 Hz), 0.29 / 0.56 / 1.17 (0.5 ml), 0.76 / 1.28 / 2.46 (1.0 ml), that is 8-16 % of V*f. 5-8 W can heat only 0.015-0.024 ml/s from 20 to 100 C. If blocked, the valve builds a one-sided head of 50-600 Pa for 0.3-0.5 ml at 5-8 Hz up to 0.3 ml at 15 Hz (5-60 mm water), similar to the coil's height above water, which pushes the bubble out of the flame zone.
- Source: Own model.
- Confidence: Medium.

**Wider or shorter valves are worse for thrust. The fewer and wider the channels, the more water escapes forwards. Only throttling the bow towards closed brings thrust back.**

- Numbers: V 0.5 ml, 8 Hz, bore 4 mm, net thrust in % of closed bow (free / blocked), then pumped flow in % of V*f: 5x2 mm 24 loops 58/48, 14. 12 loops 48/36, 15. 8 loops 42/31, 15. 4 loops 34/24, 12. 2 loops 28/20, 10. 1x4 mm 12 loops 60/49, 13. 1x4 mm 8 loops 53/42, 14. 1x4 mm 4 loops 41/31, 12. 3x4 mm 4 loops 21/15, 10. 1x3 mm 8 loops 60/49, 12.5. 1x2 mm 8 loops 75/68, 8.5. 1x2 mm 24 loops 87/83, 6. Plain open bow tube like the stern 0/0. Today's valve reversed 41/47, pumps backwards.
- Source: Own model.
- Confidence: Medium.

**Measured coil engine: thrust, frequency and stroke.**

- Numbers: Copper 6x1 (bore 4 mm), 4 turns on 12 mm, legs about 190 mm: 2 x 12 mN at 25 W, 2 x 17 mN at 50 W, efficiency 0.02-0.03 %. Frequency 7-8 Hz, product of frequency and stroke volume 7 cm3/s per pipe, stroke about 70 mm. Test bench thrusts are 10-40 % too high by his own statement.
- Source: https://sciencetoymaker.org/wp-content/uploads/2018/04/Article-Efficiency-of-a-pop-pop-engine.pdf; http://www.eclecticspace.net/poppop/jy/Thrust_of_a_pop-pop_vs_time_V2.pdf; http://www.eclecticspace.net/poppop/jy/Coil_engine_performances_V2.pdf.
- Confidence: High.

**A coil engine has a minimum heating power below which it does not pulse at all. This is the biggest practical risk of today's 6 mm tube over one tea light.**

- Numbers: 4 mm bore, 7 turns, two pipes, insulated, electric heating: stops somewhere between 23 and 27 W. A 3-turn half engine with one pipe needs about half. Thrust then rises slowly, T = 12 mN + 0.2 mN/W. With a candle the author would have expected only about 1 mN in a short test.
- Source: http://www.eclecticspace.net/poppop/jy/Thrust_of_a_pop-pop_vs_heating_power_V3.pdf; http://www.eclecticspace.net/poppop/jy/Various_types_of_pop-pop_engines.pdf; http://www.eclecticspace.net/poppop/jy/Thrust_of_a_pop-pop_vs_time_V2.pdf.
- Confidence: High.

**A tea light gives about 25-32 W in total, of which only about 5-8 W reach a simple metal target.**

- Numbers: 0.37 g wax in 10 min = 26 W, 29 % into 100 ml water in a tin = 7.6 W. Patent: 20-25 W typical, collector 5 W (23 %), 6.4 W with heat shield (30 %), about 13 W (60 %) with fins around the flame. Wikipedia: about 32 W. Paraffin 43.8 kJ/g; a taper candle gives 77 +/- 9 W.
- Source: https://www.instructables.com/Calculate-the-efficiency-of-your-DIY-camping-stove/; https://patents.google.com/patent/US9564572B2/en; https://en.wikipedia.org/wiki/Tealight; https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=101159.
- Confidence: Medium.

**Estimate: a 6 mm tube engine is under-powered by one tea light, a 2 mm bore tube sits right at the limit.**

- Numbers: Coil heat-up to 100 C at 8 to 5 W, losses ignored: 6 mm brass 2.8-4.8 min, 3x0.5 mm brass 1.2-2.0 min. Conduction loss per leg: 6 mm brass 1.1-1.5 W, 3 mm brass 0.5 W. Threshold scaled with bore^1.5 to 2 (my assumption) from about 9-10 W net per 4 mm pipe: about 11-12 W for two 3 mm bores, 5-7 W for two 2 mm bores.
- Source: Own calculation, using the measured threshold and capture figures above.
- Confidence: Low.

**Practice agrees: coil boats are short of heat with a plain candle.**

- Numbers: Workshop design for children from 6 years: tube 3 mm outside, 2 mm bore, 500 mm, 4 turns on 20 mm, both ends astern. With a simple candle it stops after a while, a double wick helps a lot but not completely, soot reduces heat transfer; he uses Esbit tablets (10 min each). Another builder: candles do not work with 3 mm copper, 2 turns on 25 mm. A third prefers alcohol burners. On the other side, several German-language workshop guides run thin coil tubes with one tea light.
- Source: https://www.instructables.com/Pop-pop-or-put-put-steamboat-made-easy-for-childre/; http://www.nmia.com/~vrbass/pop-pop/; https://sciencetoymaker.org/wp-content/uploads/2017/12/build-Steam-Shoe-edited.doc; https://www.science.lu/de/knatter-boot/baue-ein-boot-das-mit-einer-kerze-angetrieben-wird; https://null-ev.de/knatterboot/.
- Confidence: High.

**Side-by-side tests of small coils: 4 mm tube with three turns pulled best.**

- Numbers: Copper 3 and 4 mm outside diameter, 2 / 3 / 4 turns, coil about 12 mm (1/2 inch), alcohol burner: 4 mm beat 3 mm, 3 turns beat 2 and 4. Leg length 120-150 mm for 3-4 mm tubes, 500 mm total. Thrust was judged by eye and by tug-of-war, not measured.
- Source: https://sciencetoymaker.org/putt-putt-boat/experiments-with-coil-engines/.
- Confidence: Medium.

**Sizing rules from many measured rigid engines.**

- Numbers: Leg length from hot zone to outlet about 62 x bore (2 mm: 124 mm, 3 mm: 186 mm, 4 mm: 248 mm). Frequency about 25 / bore in mm. Boiler volume per tube end about 0.07 x bore^2.44 ml (2 mm: 0.38, 3 mm: 1.0, 4 mm: 2.1 ml). Shorter legs give less thrust, a narrower heat window and more burn-outs. A gas-spring formula gives 8-9 Hz for the 4 mm coil engine measured at 7-8 Hz.
- Source: http://www.eclecticspace.net/poppop/jy/Optimum_length_of_a_pop-pop_engine_V1.pdf; http://www.eclecticspace.net/poppop/jy/Frequency_of_a_pop-pop_engine_V3.1.pdf; http://www.eclecticspace.net/poppop/jy/Boiler_volume_vs_tube_ID.pdf; check: own calculation.
- Confidence: High.

**The jet theory is backed by measurement: thrust depends on the outflow half of the cycle, and the water moves almost sinusoidally.**

- Numbers: Steady to oscillating flow ratio for equal thrust: measured 1.554 (average over the tested nozzles), theory pi/2 = 1.571. Steady suction up to 42 ml/s through a 6 mm nozzle gave no measurable force a few mm away. A jet forms above a stroke of 0.5 diameters; here the stroke is several diameters or more.
- Source: http://www.eclecticspace.net/poppop/jy/Ratio_between_Qa_and_Qc_for_the_same_thrust_V2.pdf; http://www.eclecticspace.net/poppop/jy/Working_principle_of_a_pulsed_waterjet.pdf; https://ntrs.nasa.gov/api/citations/20040003799/downloads/20040003799.pdf.
- Confidence: High.

**Commercial two-pipe toy boat with flat boiler and candle, for comparison.**

- Numbers: Two 3 mm pipes: 16 Hz, thrust about 6 mN (600 mg over a pulley), 20 cm/s. Pipes 30 mm longer: 13 Hz, 11 cm/s. One pipe plugged: little thrust and it could not keep running (another author found it did keep pulsing). The quoted jet speed of 0.41 m/s does not fit 6 mN: that thrust needs about 1.3 m/s peak, so I do not use the jet speed.
- Source: https://www.ias.ac.in/article/fulltext/reso/009/06/0066-0073; http://www.nmia.com/~vrbass/pop-pop/aapt/crane.htm.
- Confidence: High.

**Unequal branches harm coil engines and make them act as weak pumps, which is exactly what a valve on one side provokes.**

- Numbers: Observed one-sided flow up to 5 ml per minute, level differences 8-14 mm, pressure difference up to 1.4 mbar. Asymmetry reduced thrust and sometimes stopped pulsation.
- Source: http://www.eclecticspace.net/poppop/jy/Pulsed_water_jet_or_pump_V2.pdf; http://www.eclecticspace.net/poppop/jy/Various_types_of_pop-pop_engines.pdf.
- Confidence: High.

**Tesla's original conduit: effect switches on at Re 100-300, about factor 2 above; pulsation boosts it only in larger, faster channels.**

- Numbers: 11 units, 30 cm long, 0.9 x 1.9 cm, hydraulic diameter 0.8 cm, water. Diodicity about 2 for Re 300-1500. In a four-valve bridge up to 50 % effective, up to 2.5 x the quasi-steady prediction at high frequency number and small amplitude, but below 1 at the smallest amplitudes and frequencies. The boat sits near that weak corner (frequency number Wo2 about 50 at 8 Hz in 2 mm, amplitude 1-3 diameters).
- Source: https://www.nature.com/articles/s41467-021-23009-y.
- Confidence: High.

**Number of stages and spacing: more stages help only at higher Re, with falling returns, and loops should sit as close as possible.**

- Numbers: Correlation Di = 1 + 4.78e-5 * N^0.16 * Re^1.72 (Re 25-200, N 1-20, spacing 0.675 diameters). Re 50: 2 stages are enough. Re 200: about 10 stages, Di 1.9 against 1.5 for one. Spacing of 2 diameters or more cancels the benefit of extra stages. Square section best below Re 500 (cited there from Zhang 2007).
- Source: Thompson, Paudel, Jamal, Walters 2014, J. Fluids Eng. 136, 081102, doi 10.1115/1.4026620 (read in an Internet Archive copy).
- Confidence: High.

**Newer 3D simulation, 0.1 mm square channels, confirms the trend.**

- Numbers: Diodicity for N = 2 / 3 / 6 / 10: 1.01-1.05 at Re 50; 1.17 / 1.33 / 1.55 / 1.77 at Re 200; 1.28 / 1.59 / 2.03 / 2.51 at Re 300; 1.44 / 2.03 / 2.77 / 3.59 at Re 450.
- Source: https://doi.org/10.3390/mi16121329.
- Confidence: High.

**Best published single loop shape (optimised and tested).**

- Numbers: In channel widths: loop outer radius 2.35, outlet channel angle 41.9 deg, return-loop angle 71.7 deg, inlet length 1.60, outlet length 2.94. Measured diodicity average 1.93, maximum 2.17 over Re 0-2000 (width 0.83 mm). The common T45-R reference: average 1.20, maximum 1.29. In 3D simulation at Re 2000: T45-R 1.49, D-valve 1.94, GMF valve peaks at 1.82 (Re 800) and falls to 1.35.
- Source: http://faculty.washington.edu/forster/forsterpubs/gamboa04c.pdf; https://doi.org/10.3390/fluids9120294.
- Confidence: High.

**A simpler shape beats Tesla's original: S-shaped baffles forming dead-end pockets.**

- Numbers: Diodicity read from the graph: about 2.6 at Re 900 and 3.4 at Re 2000, Tesla's shape 1.8-2.3, same size and 11 units.
- Source: https://arxiv.org/pdf/2103.14813.
- Confidence: Medium.

**Air is the usual reason a running engine dies: gas comes out of the heated water and collects at the highest point.**

- Numbers: Gas release measured at 0.23-0.42 mm3/s (14-25 mm3/min). Some gas helps: the 4 mm coil was strongest with about 1.7 ml inside. Too much gas means burn-out (dry, overheated coil). Good engines burp bubbles, helped by outlets that rise slightly.
- Source: http://www.eclecticspace.net/poppop/jy/Gas_in_a_pop-pop_engine_V1.pdf; https://sciencetoymaker.org/putt-putt-boat/putt-putt-boat-innovators/jeff-bindon/; http://www.eclecticspace.net/poppop/jy/Thrust_of_a_pop-pop_vs_time_V2.pdf.
- Confidence: High.

**How to prime, and other causes of failure.**

- Numbers: Fill with a syringe (10 ml in a school kit) through one tube end until water leaves the other end without bubbles, tube ends up, tap the boiler, set in water at once. Start after about 30 s to 1 min. Stops because of: weak flame, wind, tube ends out of the water, kinks, soot on the coil, trapped air. Dry coil: drip water on it or refill.
- Source: https://www.winklerschulbedarf.com/Documents/Anleitungen_Werkpackungen/PDF_Ger/101406.pdf; https://www.instructables.com/Pop-pop-or-put-put-steamboat-made-easy-for-childre/; https://www.science.lu/de/knatter-boot/baue-ein-boot-das-mit-einer-kerze-angetrieben-wird; http://www.eclecticspace.net/poppop/jy/Coil_engine_performances_V2.pdf.
- Confidence: High.

**PLA is too soft next to the coil, at the screw cap that holds the hot tube, and possibly under the tea light cup.**

- Numbers: Bambu PLA Basic: glass transition 60 C, heat deflection 57 C (0.45 MPa), 54 C (1.8 MPa). Wax around the wick 82-85 C. Tube: over 100 C at the coil, water column top about 60-70 C, cold in the lower part.
- Source: https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf; https://www.mmscience.eu/journal/issues/march-2021/articles/experimental-analysis-of-temperature-resistance-of-3d-printed-pla-components/download; https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=101159; http://www.eclecticspace.net/poppop/jy/The_ideal_pop-pop_V3.pdf; http://www.eclecticspace.net/poppop/jy/Pop_pop_cycle_V3.pdf.
- Confidence: High.

**Heat flux is highest at the flame tip and the hot plume is narrow, so coil height and width matter.**

- Numbers: Taper candle, flame 42 mm: 145 kW/m2 at the tip, about 88 halfway up the flame, about 103 at 1.5 and 87 at 2 flame heights. Plume about 25 mm wide.
- Source: https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=101159.
- Confidence: High.

**Outlet shape: free, thin and unthrottled.**

- Numbers: Tube should project at least 3 bores past the stern, with a thin or sharpened lip. A 13 % area reduction (6-7 % in diameter) may help slightly; outlets of 7 and 6 mm on an 8.7 mm pipe gave less thrust and soon burned out.
- Source: http://www.eclecticspace.net/poppop/jy/Shape_of_the_nozzle_V2.pdf.
- Confidence: High.

## Design rules

- **Both tube ends go astern, bow port removed:** Two equal, parallel outlets; no channel through the hull. *Why:* In every comparison the valve branch gave less thrust than a closed bow, and equal branches keep a coil engine pulsing. Two ends give the same thrust as one at equal power and make priming simple.
- **Tube size for one tea light:** 3 mm outside, 2 mm bore, brass or soft copper, 500 mm long. Bench-test 4 mm outside / 3 mm bore as an alternative only with stronger heat. *Why:* 5-8 W reach the coil. A 2 mm bore pair needs about 5-7 W (estimate); a 4 mm bore engine stopped below 23-27 W (measured, two pipes, insulated).
- **Coil:** 4 turns on the existing 15 mm pin (3-4 turns on 12-20 mm is proven), outside diameter 25 mm or less. *Why:* 4 turns give 0.71 ml boiler volume; the rule for two 2 mm ends asks for 0.76 ml. The hot plume is about 25 mm wide.
- **Leg length, coil to outlet:** About 62 x bore = 120-125 mm for 2 mm bore, both legs equal within a few mm. *Why:* Measured optimum. Shorter legs mean less thrust and more burn-outs.
- **Tea light position:** Centre about 95 mm ahead of the transom (today 59 mm). *Why:* With about 45 mm height difference and about 10 mm projection this gives the 120 mm leg without a long tail.
- **Coil height:** Lowest turn at the flame tip, start with 20-25 mm above the wax surface, adjustable by a few mm. *Why:* Heat flux peaks at the tip. The tea light value is an estimate and needs a trial.
- **Outlets:** At least 10 mm under water at full load, projecting 6-10 mm past the transom, last 15-20 mm level or rising 2-5 degrees, cut square, deburred, no nozzle. *Why:* Free inflow, no sucked-in air, gas bubbles can escape, no lost thrust.
- **Tube run:** Falls steadily from coil to outlet, about 15 degrees or more, wide bends, no kinks, coil is the only high point. *Why:* Air collects at high points; a kink stops the engine.
- **Plastic near the tube:** Clamp the tube only in the lower third of the leg (80 mm or more from the coil) or through a silicone sleeve; no printed screw cap on the hot tube. *Why:* PLA softens at 57-60 C, the upper leg reaches 60-100 C, and a softened joint leaks air.
- **Under the tea light:** 3 mm air gap on small ribs or a second metal cup, keep the 39 mm pocket as a guide. *Why:* Liquid wax reaches 82-85 C near the wick, PLA is rated 57 C. Cup temperature itself was not measured.
- **If a valve is used anywhere: direction:** Easy direction = bow to boiler, which is how it is built today. The tips of the teardrop islands point in the easy direction. *Why:* The other way round it pumps backwards and net thrust stays at 41-47 %.
- **If a valve is used: number of loops:** 8-12 per channel. *Why:* Pumped flow peaks at 8-16 loops (15 % of V*f), 4 loops give 12 %, 24 loops give 14 %. Published data saturate near 10 at Re 200.
- **If a valve is used: channel size:** One 4 mm channel instead of five 2 mm channels, peak Re above 300. *Why:* Same rectification and thrust as today, peak Re about 700-1300 instead of 300-600, no parallel channels that trap air.
- **If the valve must stay in the boat's drive:** One 2 mm channel, 8 loops, one layer, 76 mm long. *Why:* Least harm of the functional versions: about 57-75 % of closed-bow thrust against 46-58 % today.
- **Loop shape for a demonstration valve:** Keep today's proportions, scaled: loop centreline radius 1.0 bore, loop pitch 5 bores, main line +/-18.4 degrees. *Why:* Simulated diodicity 2.1 at Re 200 and 3.0 at Re 600, better than Tesla's original at the same Re.
- **Priming:** 10 ml syringe with a soft tube on one end, outlets up, until the other end runs without bubbles, then straight into the water; about 1.6 ml fills the engine. *Why:* Trapped air is the most common cause of failure; today's boat needs about 16 ml through 120 loops.
- **Handling in the workshop:** Fresh tea light with a strong flame, no wind, wipe soot off the coil between runs, stop when the sound or motion fades and refill, water 20-30 mm deep or more, adult supervision at the flame. *Why:* All of these are named as causes of stopping in workshop instructions.

## Recommendation

Take the Tesla valve out of the drive and build the classic coil boat with both tube ends astern. The idea of sucking at the bow and blowing at the stern gains nothing, because sucked-in water gives no force; the real valve only lets part of the jet escape forwards. My model puts today's boat at about half to three quarters of the thrust it would have with the bow slots closed. The size of the loss is uncertain, the direction is not: direct experiments with a boat that sucks at the bow say the same.

A short test on the existing boat checks this: time 1 m three times, let everything cool down, fill the engine again, close the five bow slots with aluminium tape and time it again. If it is faster or equal with tape, the valve is confirmed useless. If it is clearly faster without tape, my conclusion is wrong and the valve deserves a second look.

Dimensions to start from:

- Tube 3 mm outside, 2 mm bore, brass or soft copper, 500 mm. 4 turns on the existing 15 mm jig pin (jig gap changes from 6.2 to 3.2 mm). Boiler volume 0.71 ml.
- Both legs about 120-125 mm from coil to outlet, falling all the way, last 15-20 mm level or slightly rising, outlets 10 mm or more under water and 6-10 mm behind the transom.
- Tea light centre about 95 mm ahead of the transom instead of 59 mm. Lowest coil turn 20-25 mm above the wax, adjustable. 3 mm air gap under the cup.
- Hold the tube only in its cool lower third, or in a silicone sleeve. No screw post, no printed cap on the hot tube.
- Without inner channels the hull no longer needs 0.08 mm layers or printing upright (today 8.8 h, 69 g).
- Expect roughly 11 Hz, about 0.5-3 mN and 4-11 cm/s (estimates).

Heat is the second weak point. A 6 mm tube over one tea light is probably under-powered. Bench-test one boat with 3x0.5 mm tube and the exact tea light type before ordering for 20 children. If it stops after a few minutes, try a double wick or a metal wind and heat shield around the flame first.

The Tesla valve is worth keeping as its own hands-on experiment, not as part of the drive: one flat 4 mm channel with 6-8 loops (114-152 mm long), clear cover, 100 mm water head. By my loss figures 100 ml runs through in about 17-20 s one way and 29-33 s the other way, a difference children can time themselves.

If the valve must stay inside the boat, use one 2 mm channel with 8 loops in one layer, easy direction from bow to boiler, and accept about 25-45 % less thrust.

## Still unknown

- Whether today's boat has ever run on a tea light, for how long and how fast. The files do not say. If it runs well with the 6 mm tube, that outweighs my heat estimate.
- Bore, wall, length and number of turns of the brass tube used so far. Only the 6 mm outside diameter and the 15 mm coil core can be read from the parts. My tables use 4 mm bore, 120 mm stern leg and 2.5 ml gas volume as assumptions.
- The real stroke volume and frequency of this engine. The 0.3-1 ml and 5-15 Hz range is an assumption; at tea light level I expect about 0.2 ml.
- How much of the tea light's heat this coil really absorbs. The 5-8 W come from other targets. A test with a weighed tea light and a measured warm-up would settle it.
- Whether net flow really passes the boiler or is blocked by the steam bubble. The two cases differ by about 5-15 points of thrust; neither beats the closed bow.
- The minimum heating power for 2 and 3 mm bores. I scaled it from one measured 4 mm engine.
- Accuracy of my flow simulation: endless periodic chain of loops, smooth walls, no entry effects. Printed 2 mm channels are rougher and often tighter, which would raise losses in both directions.
- Temperature of the tea light cup bottom on a PLA deck and of the tube at the clamp. The one paper on tea light base temperatures was not accessible.
- Not opened, only known through the papers that cite them: Truong and Nguyen 2003, Zhang, Winoto and Low 2007, Thompson, Ma and Wilson 2011, de Vries and others 2017 (a valve in a pulsating heat pipe with 25 % velocity difference between directions, quoted in https://journals.indexcopernicus.com/api/file/viewByFileId/1223442.pdf).
- Boat speed figures use a drag coefficient of 0.045 from the literature and my measured wetted area of 113 cm2 at an estimated 120 g total weight. They are rough.
