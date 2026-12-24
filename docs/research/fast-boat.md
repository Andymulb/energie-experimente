# Fast boat, cool plastic, clear valve

> This page collects research. It is no guide for burning candles. The rules for the boat are in [SAFETY.md](../../SAFETY.md#steam-boat).

Research from December 2026, after two facts from the workshop of 2025: our first boat ran, and its ABS soon began to melt. It corrects [physics-dampfboot](physics-dampfboot.md) where the two differ, above all in the heat estimates and in the thrust to expect from a tea light. Nothing here was measured on the kits. The hull model is in `hull-speed/`.

## What decided the designs

- **No one-way valve gives a great gain.** A perfect valve gives 1.2 to 1.6 times the thrust, together with a perfectly smooth jet at most 2.3 times. Speed grows with the square root of that.
- **A tea light gives an engine about 2.5 mN** (2 to 5). The 12 to 17 mN in published tests came from an electrically heated, insulated coil after hours.
- **Two small engines beat one big one.** Twice the heat in one engine gave 1.4 times the thrust, two engines give about twice.
- **Really fast means a propeller:** a thermoelectric element over a tea light, cooled by the water, with motor. Likely about 30 cm/s (16 to 55), not tested, not a steam boat.
- **Heat:** a foil tart case with its bottom in the water works, but it is too complicated for a workshop. The boat now has a felt pad under the tea light on a thin floor that the lake cools, see `dampfboot/README.md`.

## What a sceptic refuted

- **Thrust of the electrically heated, insulated coil carries over to tea lights (basis for 8 mN with two lights, and for the 12 to 35 mN hull targets).** I opened the originals. The 2 x 17 mN at 50 W and 2 x 12 mN at 25 W came from a soldering iron with the coil in rock wool, in a test of more than 4 hours. The same author measured 2 mN with a 28 W candle on a toy boat and quotes 18 mN for 2 g of wax in 5 minutes. His 140 W for that uses half the usual energy of wax, so it is 0.06 to 0.13 mN per W burnt. Sources: http://www.eclecticspace.net/poppop/jy/Thrust_of_a_pop-pop_vs_heating_power_V3.pdf and http://www.eclecticspace.net/poppop/jy/Efficiency_of_a_pop-pop_engine.pdf. Limit: the candle values come from drum or flat-boiler toys, not coils. One larger diaphragm engine reached up to 12 mN on one candle of unknown size (http://www.eclecticspace.net/poppop/jy/Diaphragm_engine_PPVG.pdf).
- **The best steam drive is one 4 x 0.5 mm coil, 2.5 long turns over two tea lights.** Measured: twice the heat in one engine raised thrust from 24 to 34 mN, factor 1.4. Thrust is proportional to the number of pipes, so two engines give about 2 (http://www.eclecticspace.net/poppop/jy/Thrust_vs_dimensions_and_number_of_pipes.pdf). 'Several small engines are preferable to a single big one' is the author's own sentence (http://www.eclecticspace.net/poppop/jy/Pop-pop_engine-hull_adaptation_V4.pdf). The long coil over two flames was never tested by anyone, needs a new jig, and contradicts the heat researcher's rule of one coil per light.
- **The minimum heating power scales with the bore (6 to 10 W for the 3 mm tube, 13 to 18 W for 4 mm).** The same scaling asks for 36 to 38 W for the 6 mm tube with two ends. A tea light releases only 27 to 43 W in total, yet our 6 mm boat of 2025 ran on one. So the scaling cannot be trusted as a hard limit. The 23 to 27 W are electrical watts of a test bench, including its losses. The good side: a 4 mm tube over ONE light may run and is worth a bench test.
- **Push 1 ml of air into one tube end and let it rise into the coil.** In an upright tube filled with water a long bubble rises by itself only above about 5 mm bore (surface tension limit, calculated). In 2 or 3 mm bore it stays where it is. It has to be pushed: air first, then a measured amount of water behind it. For the 3 mm engine that is 0.3 ml air, then 0.4 ml water. The benefit of air is measured, but only on larger, electrically heated engines.
- **The steam boat will reach 15 to 30 cm/s and be 1.5 to 2 times faster.** With candle-based thrust the present design comes out at about 10 cm/s and the twin boat at about 14 cm/s. Speed grows roughly with the square root of thrust, so twice the thrust can never give more than about 1.4 times, and the extra weight takes some of that. 30 cm/s would need about 24 mN, two to five times what two tea lights probably give.
- **The Peltier boat will reach 30 to 45 cm/s because the propeller gives 25 mN.** 25 mN is the pull at standstill. A propeller with fixed power pulls less as the boat moves. With 5 mW useful power it pulls 33 mN standing and reaches about 28 cm/s. The range is wide: 16 cm/s with a poor motor, 55 with a very good one. The 180 to 320 mW were measured with a fan run from an external supply; without the fan only 80 to 100 mW (https://notes.tiefpunkt.com/projects/files/candle2led.pdf). It still remains the only candle drive with a real chance of about three times the speed.
- **A slender catamaran makes the boat fast.** At equal thrust the present hull is as fast: about 17 cm/s at 6 mN for both. The hull researcher says so himself. The twin hull is justified only by heat and stability: it leaves room for two water-cooled lights. It must not be sold as the reason for more speed.
- **Two or three lights in a row along the boat between hulls 120 mm apart, with separate beams and a metal wire frame.** The legs need about 125 mm behind the flame. The front legs would run into the rear light unless the lights stand 130 mm apart, and then boat and tubes become too long for the 256 mm bed. It also means five or more parts to join. Side by side in one printed piece works in my study model.
- **The present design with a 6 mm air gap is safe in PLA.** I agree with the heat researcher. The four PLA posts touch the cup, and insurers' tests show that insulation under the cup makes the wax hotter, not cooler. My foil check supports the change to metal in water. No PLA boat should be lit with the posts touching the cup. The two-rod repair is a second choice, because it does not cool the wax.
- **Every coil engine reaches its rated thrust.** Measured: the same engine under apparently the same conditions varied 'from one to five or even more', and five starts in a row failed before one test worked (http://www.eclecticspace.net/poppop/jy/Coil_engine_performances_V2.pdf and http://www.eclecticspace.net/poppop/jy/Thrust_of_a_pop-pop_vs_time_V2.pdf). With 20 children expect large differences between boats. One run of one boat proves nothing.

## Drives: coils, valves, steam jets, propeller

No valve can give a great gain. The bottleneck is turning heat into water motion (0.02 to 0.1 %), not backflow. Calculated: a perfect valve gives 1.2 to 1.6 times the thrust. A perfect valve plus a perfectly smoothed jet gives at most 2.3 times, so 1.5 times the speed. No working example was found.

Best STEAM drive: one coil of 4 x 0.5 mm brass tube, 2.5 long turns over two tea lights, both ends at the stern, with about 1 ml of air added on purpose. Expected thrust 8 mN (range 4 to 20), against 1 to 4 mN for a one-light coil. Speed about 15 to 30 cm/s, so 1.5 to 2 times faster. This is calculated, not tested.

Probably clearly better, but not steam: a thermoelectric generator over one tea light, cooled by the water, with motor and propeller. Measured electrical output is 180 to 320 mW from one tea light. I estimate 25 mN (7 to 70) and 30 to 45 cm/s. It has no boiling water and no stalling coil. A commercial kit works this way, but it costs 35 to 60 EUR and is sold for age 14 and up.

If "really great speed" is essential, bench-test the thermoelectric drive first. Open steam jets give only 0.3 to 1 mN.

**Measured coil engine with 4 mm bore: enough heat brings 12 to 17 mN per pipe, but below a minimum power there is no pulsing at all.**

- Numbers: Copper 6x1. 2 x 12 mN at 25 W, 2 x 17 mN at 50 W, efficiency 0.02-0.03 %. The insulated 7-turn, two-pipe engine stops between 23 and 27 W. A 3-turn half engine with one pipe needs about half of that. Thrust per pipe is roughly 12 mN + 0.2 mN/W as printed in the source, but that line does not pass through its own 17 mN at 50 W, so use the measured points. Electric heating with rock wool, not a candle.
- Source: http://www.eclecticspace.net/poppop/jy/Thrust_of_a_pop-pop_vs_heating_power_V3.pdf ; http://www.eclecticspace.net/poppop/jy/Efficiency_of_a_pop-pop_engine.pdf ; http://www.eclecticspace.net/poppop/jy/Various_types_of_pop-pop_engines.pdf
- Confidence: High.

**Air put into the coil on purpose is the cheapest known gain. Without it the thrust climbs over an hour, with it the engine runs at full thrust very soon.**

- Numbers: The author expected only about 1 mN in a candle-length test, against 12 mN after more than an hour at the same 50 W. Gas found inside at full thrust was 1.7-1.8 ml in a hot volume of 4.85 ml, about 35 %. Another engine rose from 5 to 32 mN within 50 minutes after air was added. Too much air stops the engine.
- Source: http://www.eclecticspace.net/poppop/jy/Thrust_of_a_pop-pop_vs_time_V2.pdf ; http://www.eclecticspace.net/poppop/jy/Performances_of_an_immersed_poppop_V2_1.pdf ; http://www.eclecticspace.net/poppop/jy/Performances_according_to_gas_volume_inside_the_engine.pdf
- Confidence: High.

**Thrust grows with the number of pipes and only linearly with the bore. Several small engines beat one big one.**

- Numbers: Selected from more than 100 engines. Read from the graph per pipe: 10-16 mN at 3.6 mm, 17 mN at 4 mm (coil), 26 mN at 4.3 mm, 44 mN at 6 mm. Two outliers: 70 mN at 6.5 mm and 140 mN at 7.55 mm, heat input not stated. The best engines have a drum, not a coil.
- Source: http://www.eclecticspace.net/poppop/jy/Thrust_vs_dimensions_and_number_of_pipes.pdf ; http://www.eclecticspace.net/poppop/jy/Pop-pop_engine-hull_adaptation_V4.pdf
- Confidence: High.

**Flat boilers with a metal diaphragm are louder and tolerate more heat, but give less thrust than rigid engines. They also need a tight soldered or glued seam.**

- Numbers: 6 mm bore: up to 22 mN with brass diaphragms and 12-14 mN with mylar or aluminium (torch or candle), 30 mN at 100 W electric. A commercial two-pipe toy with 3 mm pipes gives about 6 mN and 20 cm/s (figure from the project's own file).
- Source: http://www.eclecticspace.net/poppop/jy/Diaphragm_engine_PPVG.pdf ; http://www.eclecticspace.net/poppop/jy/Efficiency_of_a_pop-pop_engine.pdf ; https://www.ias.ac.in/article/fulltext/reso/009/06/0066-0073
- Confidence: High.

**The heat window is narrow. More flames help only if tube and legs are large enough.**

- Numbers: University student project, glass bulb 2 cm with two 4 mm pipes of 11 cm: one wick did not reach 100 C and gave no drive; two wicks drove; three wicks ran dry at about 200 C. Measured boat speed 4.9 cm/s, 11-18 Hz.
- Source: https://praktikum.physik.ruhr-uni-bochum.de/wp-content/uploads/sites/8/2023/07/Plakat_Gruppe_A.pdf
- Confidence: High.

**Our boat of 2025 ran with a 6 mm tube on one tea light. So the 5-8 W of captured heat used in physics-dampfboot.md is probably too low for a coil. This is inferred, not measured.**

- Numbers: A one-outlet engine of 4 mm bore needs about 12-13 W by the measured data. The boat pulsed with one jet at the stern, so its coil probably took up 10-14 W. That matches the 14 W simulated in the boat README and the 13-14 W of the best collectors in the patent, where the same candle gave only 5 W with a plain collector.
- Source: observation in the workshop of 2025; https://patents.google.com/patent/US9564572B2/en ; http://www.eclecticspace.net/poppop/jy/Various_types_of_pop-pop_engines.pdf
- Confidence: Medium.

**Swept water per watt is a useful yardstick for judging any claimed pop-pop thrust.**

- Numbers: 1 W makes at most 0.74 ml/s of steam. The best measured engines sweep 0.63-0.65 ml/s per W, others 0.19-0.37. That is 0.3-1 mN per W of absorbed heat. Calculated from measured thrusts.
- Source: own calculation (section 1)
- Confidence: Medium.

**Expected thrust of candle-heated coils (total of all outlets).**

- Numbers: Low / middle / high in mN, with 8-13 W absorbed per light. 3x0.5 mm, 1 light: 1.7 / 3.7 / 8.8. 4x0.5, 1 light: 1.0 / 3.9 / 11.7 (close to the minimum power). 4x0.5, 2 lights: 3.7 / 8.4 / 19.7. 5x0.5, 2 lights: 2.3 / 8.8 / 26. 5x0.5, 3 lights: 5 / 15 / 35 (brass and water 60-70 g, heavy). 6x0.5 with one live outlet, 1 light: 0.7 / 2.8 / 8.4, before the valve loss. The project estimated 0.5-3 mN for the 3 mm coil, so use the lower half.
- Source: own calculation (section 2)
- Confidence: Low.

**Honest limit for any one-way valve (ball, flap, duckbill, Tesla): it can save at most the energy lost while sucking in, and smooth the jet. It cannot raise the thermal efficiency.**

- Numbers: At equal hydraulic power a perfect valve gives x1.2-1.6 thrust if suction loses 30-100 % as much energy as the jet. A perfect valve plus a perfectly steady jet gives x1.4-2.3 thrust, so x1.2-1.5 speed. The project model gave +12 to +26 % for a perfect valve and 46-72 % of the closed-bow thrust for the 2025 Tesla valve. Real valves add friction, inertia, air pockets and lime.
- Source: own calculation (section 3)
- Confidence: High.

**In practice no valved pop-pop boat with a proven gain was found.**

- Numbers: One builder with ball shuttle valves reported much less power than a normal engine, then valves that worked for one cycle only. I saw this as a search extract, the page itself did not load.
- Source: https://www.instructables.com/How-Not-to-Build-A-Valved-Pop-Pop-Boat/
- Confidence: Medium.

**Other heat-driven pumps (fluidyne, pulsometer, Minto wheel) bring no advantage at candle size and are much bulkier.**

- Numbers: A small laboratory fluidyne pumped 0.0976 gal/min against 0.825 ft (thesis figure seen only in a search extract, heat input not seen). That is about 15 mW hydraulic, about 14 mN through an ideal nozzle: the same class as a coil, but with a large glass or tube apparatus and check valves. Pulsometer and Minto wheel: judged unsuitable (steam reservoir with valves, or a large slow wheel); no data found.
- Source: https://core.ac.uk/download/36711685.pdf (extract only) and own conversion
- Confidence: Low.

**A tube around the jet (augmentor) works in air, but is not worth it on this boat.**

- Numbers: Measured in air at standstill: 1.32 (resonance tube) and up to 1.9-2 (pulsejets), only if pulse length matches the vortex formation length. Here the stroke is about 17 bores (70 mm in 4 mm), far too long. The gain falls when the boat moves and the tube adds drag. One reader of a build page measured about half the speed (project file).
- Source: https://ntrs.nasa.gov/api/citations/20050214754/downloads/20050214754.pdf ; https://ntrs.nasa.gov/api/citations/20030003722/downloads/20030003722.pdf
- Confidence: Medium.

**An open steam jet in air is the weakest drive and the riskiest for children.**

- Numbers: Calculated at 10 W: 4.4 mg/s steam, 0.26 mN at 1 kPa, 0.57 mN at 5 kPa, 1.1 mN at 20 kPa through a 0.19 mm hole. At 25 W: 0.6-2.8 mN. A build page says its steam jet boat (cigar tube with pinhole) is slower than the putt-putt boat and unsuitable for small kids. The pinhole can clog, then it is a closed pressure vessel.
- Source: https://discmaster.textfiles.com/file/29463/1999%20CD%203%20(black).iso/Web/Mechanical%20Toys/www.nfra.nl/~mgoris/mechtoys/jetboat.html?html=true ; own drives.py (section 4)
- Confidence: High.

**One tea light makes 80 to 320 mW of electricity with two cheap Peltier modules in series.**

- Numbers: Two TEC1-12706 between heat sinks: about 320 mW at 1.6-1.7 V with a strong flame, 180 mW with a weaker flame, 80-100 mW without the cooling fan. No load 3.2 V. The solder melts at 138 C, so the hot side must stay well below that. Water should cool at least as well as the fan (assumption).
- Source: https://notes.tiefpunkt.com/projects/files/candle2led.pdf
- Confidence: High.

**With motor and propeller this should give more thrust than any candle coil. The thrust itself is estimated, not measured.**

- Numbers: Ideal-disc calculation with 30-35 mm propeller: 17 mN (80 mW, bad motor), 72 mN (180 mW, motor 30 %), 199 mN (320 mW, optimistic, ignored). Scaled down from a measured toy propeller drive (30 mN at 1 W): only 6-14 mN. Plan 25 mN, range 7-70. The same source gives propeller drive about 230 times better use of energy than a pop-pop engine.
- Source: own calculation (section 5) ; http://www.eclecticspace.net/poppop/jy/Efficiency_of_a_pop-pop_engine.pdf
- Confidence: Low.

**A thermoelectric tea light boat is sold as a kit, so the principle runs on one tea light.**

- Numbers: Kraul candle boat, about 20 x 10 x 10 cm, one side of the element heated by the tea light, the other cooled by water, screwdriver and pliers needed, 35-61 EUR, age 14 and up. No speed is published.
- Source: https://pilzessin.at/en/products/kerzenboot ; https://www.magicforestshop.com/en-de/products/kraul-candle-boat-kit
- Confidence: High.

**Measured and reported speeds of small steam boats are low.**

- Numbers: 4.9 cm/s (student foam boat), 11.6 cm/s with 19 mN (badly shaped test craft), 20 cm/s with 6 mN (light commercial toy), 10-20 cm/s for coil boats with a spirit burner (encyclopedia). A long-time researcher states that no pop-pop hull could reach 1 m/s.
- Source: http://www.eclecticspace.net/poppop/jy/The%20flying%20pop-pop.pdf ; http://www.eclecticspace.net/poppop/jy/Dream_on.pdf ; https://de.wikipedia.org/wiki/Knatterboot ; https://www.ias.ac.in/article/fulltext/reso/009/06/0066-0073
- Confidence: High.

**Speed grows only with the square root of thrust, so hull and thrust must be improved together.**

- Numbers: With a drag area of 3-5 cm2: 1 mN 6-8 cm/s, 3 mN 11-14, 8-10 mN 18-26, 20 mN 28-37, 30 mN 34-45. Wave limit about 0.49 m/s at 15 cm and 0.56 m/s at 20 cm waterline length. The test craft with 11.6 cm/s at 19 mN shows how much a bad hull costs.
- Source: own calculation (section 6)
- Confidence: Medium.

**The leg length rule holds, and too short legs cause dry running.**

- Numbers: Tested on 5.4 mm bore, 610 mm shortened in 50 mm steps: optimum 460 mm. The same author's general law from many other engines is about 62 times the bore from hot zone to outlet. That is 124 mm for 2 mm, 186 mm for 3 mm, 248 mm for 4 mm bore. Shorter legs: less thrust, narrower heat window, more burn-outs.
- Source: http://www.eclecticspace.net/poppop/jy/Optimum_length_of_a_pop-pop_engine_V1.pdf
- Confidence: High.

**Parts and cost per boat (my guess, prices not looked up).**

- Numbers: Steam coil: 780 mm brass tube, 2 silicone sleeves, 2 tea lights, foil or thin sheet: about 4-7 EUR. Thermoelectric: 2 modules, small low-voltage motor, propeller, shaft, 2 aluminium plates, paste, clamps: about 12-20 EUR.
- Source: Own estimate, no source
- Confidence: Low.

Still unknown:

- Nothing here was built or measured by me. All candle thrusts are scaled from electrically heated, insulated engines.
- How many watts a tea light really puts into a coil: 5-8 W from plain metal targets, 13-14 W from good collectors, and our running boat of 2025 fits the upper value. Bore and turns of that tube are unknown.
- Whether two tea lights 50 mm apart overheat each other's wax.
- Whether adding air works as well over a candle as with steady electric heating.
- Racetrack coils over two flames were not found in any measurement, only round coils over one source.
- Real thrust of a thermoelectric boat with a cheap motor and propeller. The two estimates differ by a factor of five to fifteen. No speed of the commercial kit was found.
- Whether water cooling through a flat plate reaches the 180-320 mW that were measured with a fan-cooled heat sink.
- Heat input of the two exceptional single-pipe engines (70 and 140 mN). They would show what a drum engine can do at best.
- The thesis on the small fluidyne pump and the valved-boat page could not be opened, their figures come from search extracts.
- Whether children enjoy the silent electric boat as much as a pulsing steam boat.

## Heat: cup, coil, plastic

Hang each tea light in its own thin foil tart case, in an open gap between two hulls, with the case bottom 4 mm in the water. My calibrated model puts the rim on the PLA at about 30 C. This holds with a dry coil too, and the foil sees about 60 C in a wax fire. Everything hot then stands on water-cooled metal.

Why the old ABS melted: most likely at the cap and tube joint. With a dry coil the tube there reaches 100 to 130 C within 1 to 2 minutes. Second is the deck under the cup: about 40 C while the channels hold water, but 70 C, and 115 C with heat thrown back, once they are dry.

The present new boat fails the 55 C target. Its four PLA ledges touch the cup and reach 60 to 75 C in normal burning, about 115 C with a dry coil. The 6 mm gap protects only the deck and makes the cup hotter. Fix: remove the ledges, rest the cup on two 2 mm stainless rods in silicone hose, leave 10 mm of air and tape the walls and deck with aluminium. This is good for normal running. It is marginal with a dry coil and not safe in a wax fire.

Two lights: separate cases, cups at least 30 mm apart, one coil each. Three close together: no.

Nothing here was measured on a boat. Do a thermocouple test first.

**MEASURED (web): a normal tea light in its aluminium cup has hot wax near the wick and much cooler wax at the rim. A light that gets more heat into the wax has a rim almost as hot as the middle.**

- Numbers: Normal cup: 10 mm from the wick 64 C early, 78 C at 90 min; 20 mm from the wick 26 C rising to 42 C. Finned heat-plate version: 98 C at 10 mm and 79 C at 20 mm after 80 min. Infrared, converted from F.
- Source: https://patents.google.com/patent/US6802707B2/en (tables 1 and 2)
- Confidence: High.

**MEASURED (web, hobby, one run): the underside of a tea light cup in a wooden holder peaked just over 85 C. Side and rim were logged too, but only in a graph I could not open.**

- Numbers: 85 C, burn time just under 3.5 h
- Source: https://www.ukworkshop.co.uk/threads/that-burning-question.20227/
- Confidence: Medium.

**MEASURED (web, abstract only): with a second wick the aluminium casing quickly passes 200 C. The single-wick values are behind a paywall and stay unknown.**

- Numbers: over 200 C, still air and air flow, Fire Safety Journal 37 (2002) 329-336
- Source: https://discovery.dundee.ac.uk/en/publications/measurement-of-temperature-rise-over-time-for-commercially-availa/
- Confidence: Medium.

**Insurance fire lab: a tea light on a heat-insulating base, or many lights too close together, can heat the whole cup until all the wax burns like a torch. The risk is highest when the cup is almost empty. A photo shows a lab test where a light too close to others did this. So 'air below the cup' protects the deck but does not cool the wax.**

- Numbers: wax melts at 59 C, flash point above 190 C
- Source: https://www.schadenprisma.de/wp-content/uploads/sp_2017_4_3.pdf
- Confidence: High.

**Spacing advice differs: a maker's guide asks for 3 cm between tea lights, a fire brigade says never group them and names 10 cm as an example from a package. The maker's guide also says a metal holder cools the cup, leaves solid wax at the edge and is equally safe. It adds that wicks glued to the cup stop them sliding to the side and overheating the light.**

- Numbers: 3 cm; 10 cm; at least 50 cm free above; maximum candle height 2 cm
- Source: https://www.ikea.com/in/en/files/pdf/50/76/50762f37/all_about_candle_safety_a6.pdf ; https://www.nuernberg.de/internet/feuerwehr/kerzen_teelichter.html
- Confidence: High.

**MEASURED (web): in a running engine the pipe is hot only right at the boiler. The drop is steep, so tube seats far down the leg are safe while the engine pulses.**

- Numbers: Small engine, bore 3.5 mm, thermocouple, read from the graph: 100 C at the boiler, 47-49 C after 7 % of the pipe, 41 C after 18 %, 34 C after 40 %, 28-30 C at the outlet. A big engine showed 118-135 C at the boiler.
- Source: http://www.eclecticspace.net/poppop/jy/Temperature_gradient_along_pipe_of_pop-pop.pdf
- Confidence: High.

**Reported (web): when a coil engine burns out, the whole coil is overheated and the pipe is still at 100 C at the bends. With strong burners whole-copper boilers reached about 800 C. A boat with one plate-warmer candle was too weak; with two wicks it ran 21 min until all wax was liquid and one wick sank.**

- Numbers: 100 C at the bends (water drops); about 800 C (author's estimate); 10 min warm-up, 21 min run
- Source: http://www.eclecticspace.net/poppop/jy/Thrust_of_a_pop-pop_vs_time_V2.pdf ; http://www.eclecticspace.net/poppop/jy/Various_types_of_pop-pop_engines.pdf ; http://www.eclecticspace.net/poppop/jy/Rescue%20boat%20SNSM_V2.pdf
- Confidence: Medium.

**CALCULATED, check against the evidence, place 1 (most likely): cap and post of the old boat. The metal tube sat bare in the cap, about 27 mm of tube from the hot coil. With a dry coil it passes the glass transition of ABS within 1 to 2 minutes. Even in normal running, steam at 100 C can reach the post. Flame radiation alone heats the cap side to about 76 C.**

- Numbers: Tube at the cap, 14 W: 84 C after 1 min, 103 after 2 min, 113 steady; if the flame also licks 15 mm of the leg 100 / 122 / 132 C. At 8 W: 88 or 101 C steady. Coil 130-176 C. Assumed: 6 x 0.5 mm tube, 232 mm of coil, cap end insulated.
- Source: own script own calculation
- Confidence: Medium.

**CALCULATED, place 2: the 1.5 mm skin under the cup. Water in the channels cooled it well. If the channels held air or steam, or the coil sat low and threw heat back, it passed 100 C. An old boat should show a round 39 mm mark if this place melted, and a tilted cap if it was place 1.**

- Numbers: Cup base with water in the channels: 39 C normal, 56 C with 2 W back, 81 C with 5 W back. Channels dry: 71 C normal, 117 C with 2 W back, 187 C with 5 W back.
- Source: own script own calculation (cup model in cup2d.py, fitted to the two measurements above)
- Confidence: Medium.

**Why the earlier estimates were too low: they took the cup temperature of a free-standing light on a cool table (rim under 50 C) as fixed. They left out three things: the coil 12 to 22 mm above throws heat back into the wax, plastic or still air under the cup keeps the heat in, and a dry coil at the assumed gap adds roughly 2 to 5 W to a cup that normally takes only 1.4 to 1.8 W. They also counted the edge of the cup as cool, but thin aluminium levels the base to within about 5 K.**

- Numbers: Cup base with 0 / 2 / 5 W back, open on a table: 63 / 108 / 174 C. Difference centre to edge 4-6 K (up to 10 K at the end of the burn).
- Source: own script own calculation and scenarios.py
- Confidence: Medium.

**The present new boat would soften at the four PLA ledges that carry the cup, even in normal burning on a 30 C day. The deck below is fine normally. The tube seats at 84 mm are fine.**

- Numbers: Cup edge normal 71 C -> ledge about 68 C (55 C cup gives 53, 85 C gives 81); end of burn 89 C -> about 85 C; dry coil 120 C -> about 114 C. Deck under 6 mm of air: 44 C normal, 61 C with a 120 C cup. Tube seats with a dry coil: 47 C at 14 W, 54 C at 28 W, 58 C at 40 W, before the drop across the silicone. Coil maximum 254 / 336 / 380 C (the README says about 200 C).
- Source: own scripts scenarios.py, fixes.py and tube_dish.py in own calculation ; geometry from dampfboot/checks/results.txt
- Confidence: Medium.

**Best solution: foil case hung by its rim, bottom in the water. The PLA only touches metal at water temperature. The flame does not drown: the liquid pool gets smaller and a ring of wax stays unburnt, so the light lasts shorter. The wax stays far below its flash point.**

- Numbers: Rim on the PLA: 29 C normal, 30 C with 5 W back, 62 C if 30 W of a wax fire went into the case. Cup base 33-41 C normal, 38-57 C with 2 W back. Pool radius 12-13 mm, 14-22 % of the wax molten. Out of the water: rim 51 C normal, 82 C with a dry coil, so never burn it on the table.
- Source: own scripts tube_dish.py (section 6) and fixes.py (section 8) in the same folder
- Confidence: Medium.

**A suitable foil case is an ordinary disposable tart or mince pie case. Read from a search extract, the shop page itself was refused.**

- Numbers: 76 mm over the rim, 65 mm inner top, 49 mm base, 22 mm deep. A shallower one: 77 / 68 / 46-49 / 11 mm.
- Source: https://www.cater4you.co.uk/acatalog/76mm-dia.-Medium-Depth-Mince-Pie-or-Jam-Tart-Foil.html
- Confidence: Medium.

**Comparison of the carriers. Case hung dry in the air: too warm at the rim. Case with a little water in it: works only until it has dried out. Bare tea light in the water: only about 3 mm of rim left, it swamps. Steel screws: conduct too well when short. Metal shield with air gap: protects the deck, but the wax gets hotter. Thin stainless rods with a long free length: good without water, but they do nothing against a wax fire.**

- Numbers: PLA at the end of a 45 mm free length, metal at 75 / 120 / 200 C, air 30 C: stainless 2 mm 40 / 51 / 69 C, stainless 3 mm 45 / 60 / 87 C, plain steel 2 mm 55 / 81 / 126 C. Zinc-plated M3 screw with 20 mm free length: 66 C at a 70 C tray, 102 C at 110 C. Foil 0.08 mm, 40 mm: 46 C at 70 C, 63 C at 110 C.
- Source: own scripts tube_dish.py (section 7) and fixes.py (section 9) in the same folder
- Confidence: Medium.

**The water case cannot simply be cut into the present hull: the hole takes away too much buoyancy. It belongs in the new two-hull boat.**

- Numbers: Hole 35 cm2 of about 84 cm2 mean hull area: draught about 17 mm instead of 10.5 mm, the deck lies at 13 mm
- Source: own script fixes.py (section 10) in the same folder
- Confidence: Medium.

**Radiation beside the flame, line-source model. It gives exactly the flux that NIST measured beside a 77 W candle.**

- Numbers: Check: 3.99 kW/m2 calculated, about 4.0 measured at 11 mm. Hottest point of a 1.6 mm PLA wall in still air of 30 C, without sun / white in the sun: one light 30 mm 50 / 58 C, 39 mm 43 / 52, 45 mm 40 / 50. Two merged flames (85 W assumed) 45 mm 50 / 58, 60 mm 42 / 51. Three merged (140 W assumed) 60 mm 48 / 57, 80 mm 41 / 51. With clean aluminium tape in the sun 36-45 C from 22 mm on.
- Source: own script scenarios.py (section 3) in the same folder; measurement: https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=101159
- Confidence: Medium.

**The sun matters as much as the flame. Dark PLA goes above 55 C in the summer sun without any candle. A forum user measured a PLA tag at 77 C outdoors.**

- Numbers: Calculated for 800 W/m2 at 30 C in still air: dark wall about 60 C, white wall about 43 C. Forum: 77 C, deformed in under an hour.
- Source: own script scenarios.py ; https://forum.bambulab.com/t/help-high-outdoor-temperatures-are-melting-my-3d-prints/94765
- Confidence: Medium.

**If the wax of one cup catches fire, no distance on a small boat keeps PLA cool for long. It must be prevented, not survived.**

- Numbers: Assumed 500 W, flame 140 mm: 3.8 kW/m2 at 39 mm, bare PLA warms by about 1 K per second, so 55 C after about half a minute. With aluminium tape about 50 C.
- Source: own script scenarios.py (section 3) in the same folder
- Confidence: Low.

**Wind leans the hot column over the rim. Walls must stay low rather than far away.**

- Numbers: Lean 29 deg at 0.5 m/s, 48 deg at 1 m/s, 66 deg at 2 m/s; axis of the hot column 40 mm to the side: 72, 36 and 18 mm above the wick. Rise speed 0.9 m/s assumed.
- Source: own script scenarios.py (section 4) in the same folder
- Confidence: Low.

**A metal heat shield round the flame raises the heat capture, but it also sends heat back into the wax. It should only be used with the water-cooled case.**

- Numbers: Patent: 23 % captured without, 30 % with heat shield (5 W -> 6.4 W), up to 60 % with fins round the flame
- Source: https://patents.google.com/patent/US9564572B2/en (from the existing project research, not opened again)
- Confidence: Medium.

Still unknown:

- Where the old boat really melted. A photo would settle it: a round 39 mm mark means the cup, a leaning cap or wide bore means the tube.
- How much heat the coil throws back into the wax. The 2 and 5 W are my assumptions, estimated from a coil at about 400 C. This decides the dry-coil cup temperatures.
- The cup model has no better check than two published measurements. Expect about 15 K of error in normal burning and more in the abnormal cases.
- The gas temperature round the coil (750 C) and the share of the tube bathed by the flame are assumed. The dry coil values (250 to 380 C) can be off by 100 K.
- The single-wick cup temperatures of the 2002 Fire Safety Journal paper, the side and rim curves of the hobby test, and any measured temperature of several tea lights side by side. The press report of 250 C names no measuring point.
- How strongly neighbouring flames feed each other. The 85 W and 140 W for two and three merged lights and the 500 W for a wax fire are guesses.
- Whether the water-cooled light gives full flame power over 45 minutes and how long it burns. The liquid pool is smaller, so test it before buying. If the flame gets weak, a little less contact, for example two rings of wire under the cup, makes the wax warmer.
- The real size and foil thickness of the tart cases sold locally. My sizes come from one shop entry, the 0.08 mm thickness is assumed.
- Whether the 1 mm hose rings hold the cup when a child bumps the boat, and whether the rod positions fit the present hull. Neither was drawn in CAD or tested.
- How a clean aluminium strip behaves after an hour of soot. A sooty strip protects much less, so wipe it between runs.

## Hull and speed

Thrust decides the speed, not the hull. Speed grows roughly with the square root of thrust, so double speed needs three to four times the thrust.

Calculated speeds for a catamaran of 167 to 210 g are about 8, 17, 25, 31 and 38 cm/s at 2, 6, 12, 24 and 35 mN (model range about -10 to +18 %). The first metre from rest takes about 18, 10, 7, 5 and 4.5 s. The present hull reaches 9, 17, 23, 28 and 33 cm/s, because it is lighter but blunt. Above about 23 cm/s it starts to make waves.

So a new hull on today's engine gains nothing. With 12 mN the boat would run 2 to 4 times as fast as the 6 to 12 cm/s calculated for today's 1 to 3 mN (itself an estimate). With 24 to 35 mN it would be 3 to 6 times.

I recommend a catamaran: two closed hulls 250 x 27 mm, centre lines 120 mm apart, burner in the open gap over water. A slender monohull is 1 to 3 cm/s faster but top-heavy with the burner on board. A trimaran is no faster and puts the flame above plastic.

Two hulls slice at 1.13 h and 70 g without support. All of this is calculated. The model matches one published towing test within 0 to 30 % and one toy boat within 10 %.

**Speed against thrust at equal total mass of 160 g. The hull types differ far less than the thrust levels do.**

- Numbers: cm/s at 2 / 6 / 12 / 24 / 35 mN static thrust, mid values. Monohull 250x60, pointed stern: 10/20/28/36/43. Same with 70 % wide immersed transom: 8/16/22/29/36. Monohull 290x55: 11/21/28/37/45. Catamaran 2x 250x25: 9/17/25/34/41. Catamaran 2x 290x30: 9/18/25/34/42. Trimaran 290x40 plus 2x 140x14: 9/17/25/33/40. Present hull at 87 g: 9/17/23/28/33, at 125 g: 8/16/22/26/29. Typical model range for the catamaran -10 to +18 %.
- Source: Own model: own calculation (drag.py, designs.py)
- Confidence: Medium.

**Time for the first metre from a standing start, which is what children see. Acceleration takes several seconds, so a 1 m run never shows full speed.**

- Numbers: Catamaran 160 g at 2/6/12/24/35 mN: 1 m in 17/9.4/6.7/4.8/3.9 s; 90 % of final speed after 13.5/8.7/6.2/4.1/3.4 s. Present hull 87 g: 14.3/7.9/5.6/4.3/3.6 s; 90 % after 7.3/4.6/2.7/1.7/1.4 s. Once at speed, the catamaran covers 1 m in about 11/5.7/4.0/3.0/2.4 s.
- Source: Own model: own calculation
- Confidence: Medium.

**Realistic builds with their own mass (closed 1.2 mm hulls 76 g, beams 16 g, burner frame 8 to 12 g, sleeves 2 g). Whether each engine really delivers the thrust shown is not settled by this work.**

- Numbers: A: 1 tea light, 3x0.5 brass 500 mm, 134 g: 2 mN 10 cm/s (1 m in 15.8 s), 6 mN 19 cm/s (8.7 s). B: 2 lights, 4x0.5 650 mm, 167 g: 6 mN 17 cm/s (9.6 s), 12 mN 25 cm/s (6.8 s). C: 3 lights, 6x0.5 650 mm, 208 g: 12 mN 23 cm/s (7.5 s), 24 mN 31 cm/s (5.3 s), 35 mN 38 cm/s (4.4 s). C with 6x1 copper, 247 g: 24 mN 30 cm/s, 35 mN 36 cm/s. Walls of 0.8 or 1.6 mm change the mass by -22 or +22 g and the speed by only 1 cm/s.
- Source: Own model: own calculation
- Confidence: Medium.

**Today's hull with today's engine is slow because of the engine.**

- Numbers: 87 g hull with two 2 mm bores: 6.1 cm/s at 1 mN, 9.1 at 2 mN, 11.6 at 3 mN, 17 at 6 mN, 23 at 12 mN. The 1 to 3 mN is the project's own estimate, not a measurement. The project notes gave 4 to 11 cm/s for 0.5 to 3 mN, which agrees.
- Source: Own model: own calculation docs/research/physics-dampfboot.md
- Confidence: Medium.

**Validation 1, towing test of a 3D-printed hull of the same size (180 x 30 x 25 mm wetted): the drag model agrees well, and its middle friction setting is on the high side.**

- Numbers: Measured total drag (read from two papers' graphs) at 0.40/0.53/0.66/0.80/1.33 m/s: 10-12 / 38-39 / 81-84 / 99-106 / 147-167 mN. Model: 14.0/43.3/97/116/133 mN. Friction plus form drag at 0.40 m/s, measured in a wind tunnel: 8.2 mN; model 7.2 (laminar) and 10.2 (middle). Below 0.4 m/s there are no towing data.
- Source: https://arxiv.org/pdf/2003.00502 and https://arxiv.org/pdf/1902.07574; own script own calculation
- Confidence: High.

**Validation 2, commercial toy boat: the model gives 18 to 19.5 cm/s for the measured 20 cm/s. This is not fully independent, because the suction behind the transom was set with this boat and its hull size had to be derived.**

- Numbers: Measured: 600 mg over a pulley (about 6 mN), about 20 cm/s, 16 Hz. The paper's plate drag of 0.88 mN implies about 56 cm2 wetted area and 14 cm length. The real drag is therefore about 6 times plain plate friction.
- Source: https://www.ias.ac.in/article/fulltext/reso/009/06/0066-0073 (read through web.archive.org); own script own calculation
- Confidence: Medium.

**Blunt boxes are extremely slow, even with strong thrust.**

- Numbers: Test boat with an electric pump, 591 cm2 wetted area, 1 litre in 64 s through 4.4 mm: 16 mN static thrust (calculated from the flow) but only 7.2 cm/s measured. That is a drag coefficient of 0.95 on the frontal area. The model gives a slender catamaran 26 to 28 cm/s at that thrust.
- Source: http://www.eclecticspace.net/poppop/jy/Proof_of_propulsive_dissymmetry_V2.pdf; own calculation
- Confidence: High.

**Below 0.23 m/s a steadily moving boat makes practically no waves, and drag is friction and form only. Above that, slender hulls add little and the bluff present hull adds a lot.**

- Numbers: Lowest wave speed 0.23 m/s, wavelength 17 mm. Wave drag of the catamaran 2x 250x27 at 167 g: 0.6 mN at 0.30, 2.5 at 0.40, 7.3 at 0.50 m/s. Friction and form at the same speeds: 12, 19 and 28 mN. Present hull by thin-ship theory: 16 mN at 0.25 and 37 mN at 0.30 m/s. That theory overshoots for bluff hulls, so I used 60 % of it (my assumption). With 0 to 100 % of it the present hull reaches 24 to 23 cm/s at 12 mN and 33 to 26 cm/s at 24 mN.
- Source: Threshold: https://arxiv.org/pdf/cond-mat/9909148; the rest own model, drag.py and design3.py in own calculation
- Confidence: Medium.

**The distance between the catamaran hulls hardly matters for speed, so it can be chosen for heat and stability.**

- Numbers: Centre lines 60 to 400 mm apart: 24.5 to 24.6 cm/s at 12 mN, 33.1 to 33.2 at 24 mN, 40.2 to 40.8 at 35 mN. This is wave interference theory only, no twin-hull measurement at this size was found.
- Source: Own model: own calculation
- Confidence: Medium.

**The best proportions form a broad optimum. Length helps a little, and a beam of about 1.3 to 2.5 times the draught is best.**

- Numbers: 170 g, 24 mN: 180x27 31.2, 220x33 32.5, 250x27 33.1, 250x33 33.2, 290x27 33.5, 290x33 33.5 cm/s. Too narrow costs speed: 250x18 with 28 mm draught 31.3.
- Source: Own model: own calculation
- Confidence: Medium.

**Tube ends standing upright in the water cost up to a fifth of the speed. A flat slope of about 20 degrees costs much less.**

- Numbers: Two ends 15 mm deep, 170 g catamaran. 4 mm tube at 12 mN: 26.0 cm/s without tube drag, 24.5 at 20 degrees, 23.2 at 45, 21.5 upright. 6 mm tube at 24 mN: 36.1 / 33.7 / 31.2 / 28.2.
- Source: Own model: own calculation
- Confidence: Medium.

**The jet loses thrust as the boat gets faster. At equal static thrust several thin bores are slightly better than one wide one, and at these speeds the loss is moderate.**

- Numbers: At 24 mN: 36.6 cm/s with 2x 2 mm bore, 35.6 with 2x 3 mm, 34.6 with 2x 4 mm, 33.5 with 2x 5 mm, 37.3 with no loss (all with the tube drag of a 4 mm tube). The source states that no hull with a pop-pop engine can reach 1 m/s.
- Source: http://www.eclecticspace.net/poppop/jy/Pop-pop_propulsion_and_momentum_theory_V2_5.pdf; http://www.eclecticspace.net/poppop/jy/Pop-pop_engine-hull_adaptation_V4.pdf; http://www.eclecticspace.net/poppop/jy/Dream_on.pdf; own design3.py
- Confidence: Medium.

**Only the multihulls are safely stable with a hot load. The faster slender monohulls would fall over without ballast.**

- Numbers: Metacentric height at 150 g, centre of gravity assumed 34 mm (mono) or 38 mm (multi) above the keel. Monohulls 250x45: -18 mm, 250x60: -13, 250x70: -6, 200x70: -9. Trimaran: +60. Catamaran 120 mm apart: +188 across, +157 along. Catamaran 167 g with 50 g on the outer edge of one hull: heel 5.5 degrees, that hull sinks 11 mm. One closed hull displaces 160 cm3, almost the whole loaded boat.
- Source: Own calculation: design2.py, design3.py and hullmesh.py in own calculation
- Confidence: High.

**Mass budget. The tube is the item that grows fastest.**

- Numbers: Tea light 14 g each (assumed in the project). Tube with water: 3x0.5 brass 500 mm 18 g; 4x0.5 brass 535 mm 29 g, 650 mm 35 g; 6x0.5 brass 650 mm 60 g; 6x1 copper 650 mm 100 g. Pair of closed hulls 250x27x30 mm, calculated: 0.8 mm 54 g, 1.2 mm 76 g, 1.6 mm 97 g. Beams 16 g and burner frame 8 to 12 g are assumed. Boat sinks 1.1 mm per 10 g. 100 g more costs about 3 cm/s at 24 mN.
- Source: Own calculation: mass.py and design2.py in own calculation
- Confidence: Medium.

**Closed hulls with a 45 degree gable roof slice in one piece without support and faster than the present boat per set.**

- Numbers: Bambu Studio command line, SUNLU PLA+ 2.0. Two hulls 250x27x43.5 mm: 1.13 h, 69.7 g with two 0.62 mm lines and no infill; 1.42 h, 93.9 g with three lines; 1.50 h, 88.9 g with two lines and 5 % infill; 1.11 h, 55.4 g with two standard lines (0.8 mm wall). One hull 290x30: 0.69 h, 40.9 g. Support 0 %. Tightness not tested.
- Source: Own slicing: folders sl_* and demihull.stl in own calculation
- Confidence: High.

**In the catamaran the tea lights stand over open water and no plastic lies under them. Side heat on the hulls still decides the gap, and two or three lights in a row need more distance than one.**

- Numbers: Hull walls 39 mm from the flame axis at 105 mm centre distance, 46.5 mm at 120 mm. Three lights 45 mm apart give roughly 1.6 times the side heat of one. Scaled from the project's unproven single-flame estimate (wall 13 K above air at 40 mm), three lights at 45 mm give about 16 K. The 2025 boat melted although comparable parts were ABS, so do not rely on this without a thermometer test.
- Source: Own estimate from docs/research/print-rules.md
- Confidence: Low.

Still unknown:

- Whether an engine for children can deliver 12 to 35 mN with tea lights. The 24 to 34 mN in the project notes was measured on a test bench with 25 to 50 W put into the coil. This question was not part of my task.
- No published towing data for hulls of this size below 0.4 m/s and none for small twin hulls were found. In exactly our range the model rests on theory plus one toy boat.
- Hull length, beam and mass of the commercial toy boat are not stated in the part of the paper I could read. I derived about 14 cm and 56 cm2 from its plate drag figure.
- How strong the waves of the bluff present hull really are between 23 and 35 cm/s. The factor of 0.6 is my assumption.
- The effect of the pulsing thrust, of steering errors and of dirt or soap on the water surface was not modelled. They probably make a real boat a little slower.
- Side heat on PLA hulls beside two or three tea lights, and how tea lights burn with a cold draught over water. Only rough estimates, and the 2025 boat shows that such estimates can be too kind.
- Beam joints, burner frame and tube holder were given assumed masses and were not designed or sliced.
- Tightness of a 1.24 mm wall over an afternoon. Published tests found PLA tight only from about 4 lines or with a single spiral wall.
- Slicer times are not printer times. Fit, tightness and speed are calculated.

## Closed Tesla valve in transparent PETG

Yes, one piece in clear PETG works on paper and slices without support.

Print it lying flat, with the smooth plate side as the window: 1.0 mm floor, channel above it, roof hidden at the back. Do not put a flat roof on the present part. The channel is 3 mm wide, but at the loops flat roof strands hang free for up to 10 mm. A house-shaped roof with a 1 mm ridge cuts that to about 1 mm typically and 4.7 mm at worst. The open cups must become gabled cups behind the window plate.

My concept body is 240 x 44 x 27.5 mm, 47 g and 3.6 h. Its cups hold only 14.5 ml to the line and should be enlarged to 20 ml.

Honest visibility: a clear, slightly striped window, not glass. Coloured water right behind 1 mm of PETG should show well. Clear water will hardly show. Use strongly coloured water and white paper behind.

It should seal, because the water pressure is only about 2.4 kPa. But lying channels leaked at normal flow in the best published test, so raise the flow, keep the walls solid and give the outside one coat of clear varnish.

Print the 26 x 152 mm test strip (1.1 h) first. Fallback: the present open part with 1 mm clear silicone sheet, 3 mm acrylic and screws.

**MEASURED ON THE GEOMETRY: the present part cannot simply get a flat lid. The channel is 3 mm wide, but at the loops it is wider, and strands laid in one direction hang free much further than 3 mm.**

- Numbers: Largest circle that fits into the channel plan: 4.53 mm (at the junctions). Free strand length with a flat roof, strands across the valve: median 3.2 mm, 95 % 10.2 mm, longest 10.4 mm. The best single direction (35 degrees) still gives 9.3 mm. The slicer uses one bridge direction for the whole connected channel.
- Source: Own calculation and chords.py; pattern formulas from dampfboot/build.py
- Confidence: High.

**MEASURED ON THE GEOMETRY: a house-shaped roof (45 degrees, left flat at the ridge) solves the roof span. A 1.0 mm ridge is a good compromise.**

- Numbers: Flat ceiling width / longest strand / 95 % / median, strands across: 3.0 mm: 10.4 / 10.2 / 3.2. 2.2 mm: 9.5 / 5.2 / 2.3. 1.8 mm: 6.6 / 4.1 / 1.9. 1.4 mm: 5.8 / 3.0 / 1.5. 1.0 mm: 4.9 / 2.1 / 1.1. 0.6 mm: 3.8 / 1.3 / 0.6. In the sliced file with the 1.0 mm ridge: 726 strands, median 1.01, 95 % 2.06, longest 4.73 mm.
- Source: Own scripts petg/chords.py and petg/gc.py on petg/house.stl in the working folder
- Confidence: High.

**MEASURED IN THE SLICER: a closed 3 mm channel slices cleanly without support, lying and standing. No layer starts in mid-air.**

- Numbers: Strip 26 x 152 mm with all 10 loops, preset Bambu PETG Translucent, 0.20 mm. Rectangular channel 0.76 h, 13.7 g. House channel 0.82 h, 14.6 g. Standing 2.02 h, 13.9 g, 760 layers. Support 0 % in all. printcheck: 0 islands, 0 cantilevers. Longest bridge 9.75 mm (rectangular), 1.5 mm (house), 2.7 mm (standing).
- Source: Own slicing with tools/slice.py and tools/printcheck.py; bodies from petg/bodies.py
- Confidence: High.

**MEASURED IN THE SLICER: the maker's recipe for clear parts (100 % infill, no top and bottom shells) must not be copied blindly. If the infill alternates by 90 degrees, the roof layer can run along the channel, and the slicer does not treat the roof as a bridge.**

- Numbers: Pattern zig-zag alternating 0/90 degrees with infill_direction 90, flat roof: free strands median 9.4 mm, longest 17.5 mm. Pattern alignedrectilinear with infill_direction 0 (strands across the valve in every layer) plus house roof: median 1.0 mm, longest 4.7 mm. The standard profile with house roof laid a strand 28 mm long along the ridge.
- Source: Own slicing, petg/out/wiki_rect, out/al_house, out/std_house; direction per layer from petg/dirs.py
- Confidence: High.

**Settings for clarity from the printer maker: slow, one direction, 100 % infill, no shells, dry filament, little cooling.**

- Numbers: 0.1 mm layers, 0.5 mm line width, 1 wall loop, top and bottom shells 0, infill 100 % at 0 or 90 degrees, all speeds 20 mm/s, higher nozzle temperature and flow, fans off, 0.8 mm nozzle recommended. The page refused direct access, so this comes from a search extract.
- Source: https://wiki.bambulab.com/en/knowledge-sharing/transparent-petg
- Confidence: Medium.

**PUBLISHED MEASUREMENT: printed PETG of 1 mm thickness lets most light through, and 0.20 mm layers were better than 0.10 mm. This contradicts the maker's 0.1 mm advice, so 0.20 mm is a sound and faster choice.**

- Numbers: Samples 30 x 50 x 1 mm, 0.4 mm nozzle, 230 C, bed 70 C, all strands parallel. Read from the curves at 600 nm: layers 0.1 / 0.2 / 0.3 mm about 79 / 89 / 84 %; flow 100 / 110 / 120 % about 88 / 91 / 85 %. 40 mm/s was better than 30 and 20 mm/s (fewer bubbles). In the photo, letters directly behind the sample are readable but crossed by fine stripes. The sample seems to have been printed standing (height 50 mm); the paper does not say so clearly. Transmittance is not the same as a sharp view.
- Source: https://bioresources.cnr.ncsu.edu/wp-content/uploads/2023/11/BioRes_19_1_500_Wang_J_Effect_Slicing_Param_Light_FDM_3D_Printed_PETG_23056.pdf
- Confidence: High.

**The first layer pressed onto a smooth plate is the clearest surface a filament printer makes. Channels with such a window have been printed in one piece in PETG and stayed tight.**

- Numbers: First layer 0.10 mm on glass, then 0.05 mm layers with strands at 90 degrees. Closed channels from 0.4 x 0.4 mm. A 0.1 mm window held up to about 3 MPa. No leak at 10 ml/min for 30 min. Colour could be told apart up to 0.6 mm deep, with the clear PETG t-Glase at 0.7 mm and more.
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC6538390
- Confidence: High.

**A roof-shaped channel top is the published cure for sagging. Square and round closed channels sagged strongly.**

- Numbers: PMMA, 0.4 mm nozzle, channels 0.3 to 1 mm: height of the roof-shaped channel matched the drawing down to 0.3 mm, square and round deviated strongly. They also cut the bridge flow to 0.4 at 30 mm/s. No sag values in micrometres in the text.
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC7570108
- Confidence: High.

**Watertightness: lying channels are the harder case. The leaks sit in the solid layers above and below the channel, and extra flow is the lever, not more wall loops.**

- Numbers: Polypropylene, 1.5 mm round channel: lying channels leaked at 100 % flow at 0.06 and 0.15 mm layers; at 110 % flow 0.06 mm was tight and 0.15 mm leaked only at raised pressure. The test pressure was above 150 kPa. Our valve held upright has at most 240 mm of water, that is 2.4 kPa, about 60 times less. This corrects print-rules.md, which counts on perimeters: for floor and roof of a lying channel they do not help.
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC12624528/
- Confidence: Medium.

**PETG bridging: 3 to 5 mm is no problem in general guides, but PETG strings and sags more than PLA. I found no measured sag for PETG at 3 to 6 mm.**

- Numbers: Guides give up to 20 mm for PETG (general table, no test) and 20 to 30 mm/s bridge speed.
- Source: https://help.prusa3d.com/article/bridging_1802 and https://qidi3d.com/blogs/news/3d-printing-bridging-techniques-guide
- Confidence: Low.

**CALCULATED: a sagging roof slows the water in both directions but does not spoil the difference between easy and hard way.**

- Numbers: House channel 9.2 mm2, concept cups with 14.5 ml: easy 2.9 to 3.3 s, hard 5.5 to 5.8 s, ratio 1.73 to 1.86. Roof sagging 0.3 mm: 3.2 to 3.6 and 5.9 to 6.2 s. 0.6 mm: 3.5 to 3.9 and 6.5 to 6.8 s, same ratio. A hair or lump in one single branch is not covered by this model.
- Source: Own script petg/full.py with the loss factors of dampfboot/checks/valve.py
- Confidence: Medium.

**MEASURED IN THE SLICER: strings inside the channel come from travel moves over it. The nozzle retracts on nearly all of them, and avoiding walls cuts the travel over the channel by more than half.**

- Numbers: Travel over the channel in the strip: 4458 mm with retraction and 8 mm without; with reduce_crossing_wall = 1 it is 1722 mm and 8 mm. Standard infill (grid): 7362 mm.
- Source: Own script petg/travel.py
- Confidence: High.

**MEASURED IN THE SLICER: a complete closed valve in one piece, window on the plate, prints without support. The present cups cannot just be closed, because their 42 mm opening would need a flat roof. Cups with a 45 degree gable behind the window plate work.**

- Numbers: Concept 240 x 43.6 x 27.5 mm, 36 cm3, watertight, 1 body, bed contact 7919 mm2, 0 islands, longest bridge 1.5 mm. 0.20 mm, 40 mm/s, 100 % infill: 3.59 h, 47 g. At 20 mm/s 6.4 h. At 0.10 mm layers 6.5 h. Plain standard settings 1.7 h, 33 g. Clear settings only up to 5.8 mm height: about 3.2 h (155 + 35 min).
- Source: Own model petg/full.py, petg/full.stl, picture petg/full.png; slicing petg/out/full_clear
- Confidence: High.

**Smooth plate and PETG: a release layer is a must. PETG can bond so strongly that it tears the coating.**

- Numbers: The maker asks for glue stick or liquid glue for everything but PLA on the smooth plate. The old Cool Plate is for PLA only. In the installed PETG presets the Cool Plate temperature is 0 (not allowed), all other plates 70 C.
- Source: Search extracts of https://wiki.bambulab.com/en/general/how-to-use-bbl-liquid-glue and https://wiki.bambulab.com/en/filament-acc/acc/plates (pages refused direct access); preset files in /Applications/BambuStudio.app/Contents/Resources/profiles/BBL
- Confidence: Medium.

**Drying decides over clouds and hairs. Moist PETG makes bubbles in the strand.**

- Numbers: 65 C for 8 h for Bambu PETG Translucent. Preset: 245 C, flow 0.95, at most 6 mm3/s, fan 10 to 30 %. Heat deflection 74 C.
- Source: https://www.gigaparts.com/bambu-lab-petg-translucent-3d-printer-filament.html ; preset file as above
- Confidence: High.

**A coat of clear varnish makes the outside clearer and closes fine pores. Even wetting the surface has a similar effect.**

- Numbers: Single user report with one coat of clear glaze on transparent PETG on a Bambu printer. The same thread reports a view through about 15 mm of material with a slow profile (18 mm/s). No measurement.
- Source: https://forum.bambulab.com/t/transparent-petg-basic-any-tips/33191
- Confidence: Low.

**Alternatives: a screwed clear plate gives the best view and can be opened for cleaning, but needs a wider part and about a dozen screws. Film with silicone glue is the weakest option.**

- Numbers: Guide for acrylic: screw spacing 4 to 8 times the plate thickness, that is 12 to 24 mm for 3 mm. For the 150 mm channel that is about 8 to 14 screws per side (my conversion). Silicone sealant on PETG seals but holds poorly, according to a user forum. Published hobby Tesla valves usually have an open top and a separate clear lid; I found no documented one-piece clear PETG valve.
- Source: https://industrialmonitordirect.com/blogs/knowledgebase/o-ring-vs-gasket-for-acrylic-water-sealing-applications ; https://forum.prusa3d.com/forum/original-prusa-i3-mk3s-mk3-general-discussion-announcements-and-releases/best-method-to-seal-and-bond-two-pieces-of-petg-to-be-watertight ; https://www.myminifactory.com/object/3d-print-tesla-valve-see-through-124052
- Confidence: Low.

Still unknown:

- Clarity, tightness and roof sag of this exact part are predictions from slicing, geometry and published tests with other filaments and printers.
- A smooth PEI plate or another smooth plate approved for PETG is needed for the clear window.
- No source gives measured sag of a PETG roof over 3 to 6 mm, and none tested leaks of a lying PETG channel at 2 kPa.
- Transmittance curves of the PETG study were read from its figures by eye (about +/- 1 to 2 %). It measured total light, not sharpness. How it was oriented on the printer is not stated clearly.
- The maker's wiki pages (transparent PETG, PETG guide, plates) refused access; their values come from search extracts. Only a summary of the Prusa transparency article was read, and it uses 0.05 mm layers, 112 % flow, fan off and 20 % speed for PETG.
- Whether strands stacked in one direction in all 5 floor layers leave a fine leak path. If the strip sweats through the floor, varnish it or print layers 2 and 4 of the floor crosswise with a height range modifier (slightly less clear). The roof layer at 4.6 mm must stay across the valve.
- How much food colour stains PETG, and how well children see the flow in the loops from 1 m away.
- The concept model is a study with plain shapes. Fill line, labels, grips, edge chamfers, bigger cups and the native SolidCraft version still have to be made. The slicer runs used the Cool Plate setting at 70 C only to get times; choose the real plate in Bambu Studio.
- The running times assume smooth walls and the simulated loss factors of the project. A single hair or lump in one branch can change one direction more than the other.
