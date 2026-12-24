# Hydropower bench: the bench (Prüfstand)

The test bench for water wheels that children build from CDs. Every wheel gets the same jet, extra water runs back by itself, and the generator sits dry outside the basin. The [front page of the kit](../README.md) has the experiment, the safety rules and the shopping list. The wheel parts (shaft, nut, gears, hub) are in [`../wasserrad`](../wasserrad/README.md). [`../gesamt`](../gesamt/README.md) shows both together, there you can turn the wheel.

Front is the side with the tower, rear the side with the wheel. Seen from the front, the generator is on the right.

Times and weights come from the slicer, all other numbers from calculation and simulation. Print plate 1 first and check the fit.

[Parts](#parts) · [Print settings](#print-settings) · [Buy](#buy) · [Power](#power) · [Assembly](#assembly) · [Rehearsal](#rehearsal-a-few-days-before) · [Use](#use) · [Empty and take apart](#empty-and-take-apart) · [Change it](#change-it) · [Limits](#limits)

![The assembled bench](img/overview.png)
![With the clear film, and cut open: pump, hose, cap, plug and nozzle](img/section.png)

## Parts

| Part | What it does | Alone |
|---|---|---|
| `Becken` (basin) | lower basin with bearings, post sockets, generator frame, splash guard and water marks | 4.4 h, 211 g |
| `Speicherbecken` (upper tank) | with overflow, pipe for the hose, nozzle seat and a hook for the plug | 2.1 h, 93 g |
| `Ablassstutzen 8 mm`, `6 mm` (nozzles) | dropped in from above. The number is on both ears | 0.3 h, 4 to 5 g each |
| `Stopfen` (plug) | has a long stem. Pull it and the jet starts | 0.85 h, 10 g |
| `Füllstutzen` (cap) | holds the hose and turns the water down into the tank | 0.3 h, 4 g |
| `Generatorlager RF-300`, `130`, `Original` (motor mounts) | slide-in mount for the motor. Print the one that fits yours. `Original` has a pocket of 16.3 x 16.6 mm for a small motor with flat sides | 0.35 to 0.6 h, 7 to 15 g |
| `Pfosten` (post) | only if you have no pipe, 4 pieces | 0.7 h, 24 g each |
| `Passprobe` (fit gauge) | shows whether pipe, cap, nozzle and axle fit | 0.3 h, 7 g |
| `Dichtprobe` (test cup) | for the leak test | 0.35 h, 10 g |

## Print settings

**Open `Wasserkraftwerk.3mf` from the [kit](https://github.com/Andymulb/energie-experimente/releases/latest/download/hydropower-kit.zip) in Bambu Studio.** It has all plates with every setting below. The settings are stored with each part, in Bambu Studio they are under Process > Objects. The Global tab keeps the standard values (2 wall loops, 3 bottom shell layers), that is fine. A part you add yourself, for example Generatorlager 130, needs the values of plate 2 set by hand. If you set up everything by hand: Bambu Lab X1 Carbon, 0.20 mm Standard, SUNLU PLA+ 2.0, no supports, STL files as they lie. Change only what stands here.

| Plate | Parts | Settings for the whole plate | Time |
|---|---|---|---|
| 1, first | Fit gauge, test cup, and the small gear from the wheel design | Bottom shell layers 8. Wall loops 3. Speed of inner wall and of internal solid infill 200 mm/s | 0.65 h, 19 g |
| 2 | Basin, both nozzles, plug, cap, motor mounts Original and RF-300 | The same | 5.8 h, 248 g |
| 3 | Upper tank, and shaft and nut from the wheel design | The same, but wall loops 4 and wall generator Arachne | 3.1 h, 118 g |

Three parts need their own values. Click on the part and change them there:

| Part | Its own settings |
|---|---|
| `Zahnrad Generator`, small gear (plate 1) | Wall loops 8, wall generator Arachne |
| `Stopfen`, plug (plate 2) | Wall loops 4, brim type "Outer brim only", brim width 5 mm, brim-object gap 0 |
| `Antriebswelle`, shaft (plate 3) | Wall loops 8 |

- **The 8 bottom layers are a must for both vessels.** With the default of 3 the slicer leaves a hollow duct under the walls, and only two lines keep the water in.
- **The basin needs 3 wall loops.** With 2 the splash guard is hollow inside. The third loop costs 5 minutes.
- **The shaft needs 8 wall loops.** The steel rod is pressed into it. With 4 the plastic around the rod is thin and hollow behind, it can crack.
- The two lower speeds keep the printer below the flow limit of the filament, so walls and floor get tight.
- Plug: with the standard gap the brim hardly holds the part. Keep at least 12 mm distance to the other parts, otherwise the brim grows onto them. Peel it off after printing.
- Printed posts: four on one plate take 2.5 h and 94 g with default settings. They lie across the bed. Keep them away from the front 30 mm, there the printer draws its purge lines.

Plates 1 to 3 together take 9.6 h and 385 g. Plate 4 of the project has 20 hubs (2.1 h, 60 g), plate 5 the printed posts.

## Why it is built this way

- **Walls** are solid, 1.6 mm (four lines).
- **Bearings, gear distance and jet** are fixed in the basin, so nothing can be set wrong. The jet hits 46 mm beside the axle. In the simulation this place gives a lot of torque and still works when blades are glued a little too deep.
- **Side play** of the wheel is 1 mm on each side. The big gear then stays 0.9 mm away from the motor, 0.75 mm at worst.
- **Overflow**: the rear left corner of the tank is a shaft with its edge 60 mm above the tank floor. Extra water falls through the hollow post back into the basin. Three small fins keep the plug out of this shaft.
- **Hose** hangs free in the middle of the tower, straight above the pump. If it leaks or slips, the water ends up in the basin.
- **Splash guard**: the walls go up to 118 mm on the tower side and to 134 mm left and right of the jet. A turning wheel then loses 1 to 5 ml of water per minute (simulation), with a low rim it would be about 25. A slow wheel or blades that stick out can lose up to 15 ml. The guard is 2.4 mm thick and solid. A push of 10 N at its top edge bends it by 2 mm.
- **Low rim** at the left and at the rear: the wheel comes out with a lift of 5 cm. This rim is also the lowest edge of the basin. The pump cable leaves at the front, 31 mm higher.
- **Water marks**: one line for filling, one band for the running pump, on the right wall below the generator.

![Water marks](img/water-marks.png)

- **Nozzle and plug** need no thread. The nozzle is a cone that the water presses into its seat. The plug has a ball tip that fits both nozzles. A pin below the ball keeps it upright.
- **Generator** hangs outside behind the wall. Its mount drops into a V groove, centres itself and clicks in. Squeeze the two arms at the top and pull to remove it.
- **Feet**: four flat feet make the bench wider and take the screw clamps.

## Buy

The [shopping list](../README.md#shopping-list) is on the front page of the kit. The drawing shows a pump with its outlet 42 mm above the floor.

## Power

- **Power:** use the 12 V battery pack or the power bank with the 12 V socket. A plug-in supply is only allowed if it is a 12 V DC adapter marked SELV (safety extra-low voltage). An ordinary power bank gives 5 V, that is not enough. A USB-C power bank must list 12 V and needs a 12 V trigger cable, otherwise it stays at 5 V.
- **Place:** at least 2 m away from the bench, never on the table and never on the floor below it. The switch stays there too, at the dry end of the cable.
- **Cable:** let it hang in a loop that is lower than its plug. Water that creeps along the cable then drips off.

The pump takes about 0.35 A. By calculation a power bank with 10,000 mAh runs it for about 7 hours.

## Assembly

1. Print plate 1. Put the fit gauge on a kitchen scale and push a pipe into the wide ring. It must hold, but go in with 5 kg at most. Too tight: lower `rib_bite` by 0.05 mm. Too loose: raise it. A printed post goes in the same way, flat sides parallel to the edges of the gauge. Try the axle in the slot and the small gear on the motor too. Fill the test cup with water and let it stand on dry paper for a day. If it weeps, print both vessels with flow ratio 1.03.
2. Print plate 2. Try the nozzle in the tapered ring of the fit gauge and the cap on the thin ring. Hold the gauge in your hand for that, the nozzle sticks out 8 mm at the bottom. If both fit, print plate 3.
3. Cut four pipes to exactly the same length and deburr them. Press them into the basin until they stand on their seat. Printed posts: flat sides parallel to the walls, only then they grip.
4. Cut the hose to 325 mm. Push one end onto the pump, about 15 mm deep, and secure it with a cable tie. Put the pump into the middle of the tower, hose pointing up. The length fits a pump with its outlet 42 mm above the floor. For another pump: 367 mm minus the height of its outlet.
5. Optional film: cut it to 297 x 195 mm, bend it round the front three sides of the tower and stand it between posts and splash guard.
6. Lead the hose through the thin pipe in the tank from below. Put the tank on the posts. The side with the word RAD (wheel) and the hook faces the wheel.
7. Pull the hose up until it sticks out of the pipe, push it onto the cap and click the cap on, spout to the front. The hose must hang straight and the pump must stand flat.
8. Lay the pump cable into the notch at the front. With the film: under the film and then up. Put the rubber band round film and posts below the tank. Join the pump cable and the long cable outside the basin. The joint must not hang at the lowest point, drops collect there.
9. Solder two wires to the motor. Press the small gear onto its shaft, recess towards the motor, with a gap of about 1 mm. For shaft and rod see [the wheel page](../wasserrad/README.md#put-together-once-for-each-shaft). Push the motor from the gear side into the mount until it stops. Hold the wires with a cable tie through the two slots. Slide the mount into its frame until it clicks.
10. Put the bench with its tower side at the edge of the table and clamp both front feet. One clamp holds only one side.

![Fit gauge: thin ring for the cap, wide ring for pipe or post, tapered ring for the nozzle, slot for the axle](img/Passprobe.png)

## Rehearsal, a few days before

There is then still time to print a part again.

1. Fill the basin to the line "MAX, Pumpe aus" (pump off). Let it stand on dry paper for some hours.
2. Put in the nozzle and the plug. Run the pump until water comes down the overflow, then switch it off. The tank stays full. Let it stand for some hours too. The walls must stay dry. Drops below the nozzle do no harm.
3. Run the whole bench with a wheel for one hour. Look under the basin, at the generator and along the cable. This also shows whether the power bank stays on.

On the day, lay a towel under the bench or put it into the flat tray. In the simulation a wheel throws 0.3 litres per hour over the walls, at worst 0.9.

## Use

1. **Fill** only with the pump off and the upper tank empty, up to the line "MAX, Pumpe aus", which means pump off (1.1 l). Pour at the rear left, where the rim is low.
2. Drop in the nozzle, close it with the plug, switch the pump on. When water runs down the overflow, the level is right.
3. **While the pump runs** the water in the basin must stand between the two lines "Pumpe an" (pump on). Top up only to the upper one.
4. Put the wheel into the two slots. Pull the plug and hang its ring on the hook of the tank. Drops then fall into the basin.
5. To change the wheel, close the plug first. The pump can keep running. Lift the wheel 5 cm and take it out to the rear.

- Never hold a wheel in the jet. A held wheel throws 1.4 litres per minute out of the bench, in the worst position 2.6. The film does not always stop that. Close the plug first.
- Change the nozzle only when the tank is empty.
- Put the multimeter at the rear right, behind the generator.
- Nobody leans on the tower or lifts the bench at the tank. The tank is only plugged on.

## Empty and take apart

1. Pump off, plug out. Wait until the tank has run empty. About 90 ml stay in it.
2. Take out wheel and generator.
3. Pull the cap off, then the hose off the cap. Lift the tank off and pour out the rest.
4. Take out the pump with its hose. Pour the basin out over the rear left corner.
5. Dry everything, the tank upside down.

## Change it

You need [SolidCraft](https://github.com/tangency-labs/solidcraft), a free CAD program. Open `Wasserkraftwerk - Prüfstand.sc`. The parameters worth changing are marked as favourites. The parts are sorted into folders in the timeline. "Tested on the model" means that the design rebuilds with these values without errors.

| Parameter | Tested on the model | Note |
|---|---|---|
| `pipe_d` with `pipe_id` | 16/13, 20/17, 25/21.5 | Posts, sockets, corners and riser follow. Pipe 16 needs a 6 mm hose |
| `axle_d` | 3, 4, 5 | Slots only. Change it in the wheel design too |
| `hose_id` | 6, 8, 10 | Cap only. The hose outside must stay 1 mm below `riser_id` (13.5) |
| `rf_d`, `rf_l` | 24.7/12.3, 24.3/27 | Pocket for a round motor: diameter plus 0.3 and length. Diameter 22 to 25 |
| `m130_l` | 20, 25 | Length of a 130 motor |
| `wall` with `ring_w` | 1.26, 1.6 | 1.26 is lighter, but not faster. The basin then needs wall generator Arachne too |
| `guard_z` with `front_z` | 120/100, 134/118, 150/128 | Height of the splash guard |
| `guard_t` | 1.6, 2.4, 3 | Thickness of the splash guard. 2.4 is solid with 3 wall loops |
| `over_h` with `riser_h`, `tank_h` | 50/62/72, 60/72/82 | Water level of the test |
| `post_len` | 200, 250 | A shorter tower gives a weaker jet. Cut hose and film shorter by the same length |
| `riser_x`, `riser_y` | 0/-12, -12/-14 | Place of the hose, for a pump with its outlet somewhere else |
| `bore_a`, `bore_b` | 7, 8 and 5, 6 | Nozzle bores. The printed number does not follow |
| `rib_bite`, `tank_bite`, `slide_gap`, `slot_gap`, `cap_gap` | 0.05/0.1, 0/0.05, 0.1/0.15, 0.4/0.5, 0.2/0.25 | Fits |

Leave the group "Fixed interfaces" alone, only `post_len` in it may be changed. The wheel design depends on the others.

Save the design and run `uv run tools/update.py wasserkraftwerk` in the main folder. `build.py` is not for that: it builds the design again with the default values. If you run it by mistake, the file before that is kept as `.sc.bak`. The scripts in `checks/` measure the parts, `checks/results.txt` holds the values of the files in this folder. Without SolidCraft you can start from the files in `step/`.

## Limits

- The nozzles should give 2.9 to 3.2 l/min (8 mm) and 1.6 to 1.8 l/min (6 mm). A 5 V mini pump with about 1 l/min cannot keep the level.
- Without clamps a push of 3.3 N at the tank rim tips the bench (1.0 l in it). With clamps on both front feet it takes more than 30 N.
- Measure your motor before you print plate 2. The plate has the mounts `RF-300` and `Original`. For a 130 motor print `stl/Generatorlager 130.stl` instead, with the settings of plate 2.
- The splash guard is no handle. Carry the bench at the rim of the basin.
- The test cup holds 29 mm of water, the tank up to 68 mm. Only the rehearsal tests the finished vessels.
- PLA softens at about 55 °C: cool water only, not in a hot car. Empty and dry the bench after use.
- Nozzles and cap are small enough to swallow. Not for children under three.
