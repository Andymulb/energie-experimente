# Hydropower bench: the wheel (Wasserrad)

The turning parts of the bench: a drive shaft with the big gear, a clamping nut, a small gear for the generator, and one hub for every wheel. The children build the wheels themselves from two CDs and pieces of plastic pipe. The [front page of the kit](../README.md) has the experiment, the safety rules and the shopping list, [`../pruefstand`](../pruefstand/README.md) explains the bench. [`../gesamt`](../gesamt/README.md) shows both together, there you can turn the wheel.

Times and weights come from the slicer, all forces from calculation. Print the small gear first and check the fit.

![Assembled, wheel change, what a child glues](img/overview.png)

## Parts and print settings

**Open `Wasserkraftwerk.3mf` from the [kit](https://github.com/Andymulb/energie-experimente/releases/latest/download/hydropower-kit.zip) in Bambu Studio,** the settings are built in: small gear on plate 1, shaft and nut on plate 3, 20 hubs on plate 4. By hand: Bambu Lab X1 Carbon, 0.4 mm nozzle, SUNLU PLA+ 2.0, profile "0.20mm Standard". No supports. Only the hubs get a brim. The STL files already lie the right way.

| Part | How many | On the bed | Changed settings | Alone | Weight |
|---|---|---|---|---|---|
| `Antriebswelle` (drive shaft) | 1 for each bench, better 2 | outer gear face | wall loops 8, wall generator Arachne | 1.1 h | 19 g |
| `Spannmutter` (clamping nut) | 1 for each shaft | clamping face | wall loops 4, wall generator Arachne | 23 min | 7 g |
| `Zahnrad Generator` (small gear) | 1 for each bench, plus 1 spare | flat side, recess up | wall loops 8, wall generator Arachne | 15 min | 2 g |
| `Nabe` (hub) | 1 for each wheel | cone end | brim type "Outer brim only", width 3 mm, brim-object gap 0 mm | 6 min each on a plate of 20 | 3 g |

- Shaft, nut and small gear also get the three values of the bench plates: bottom shell layers 8, speed of inner wall and of internal solid infill 200 mm/s.
- **Print the small gear first**, on plate 1 of the bench together with fit gauge and test cup. Try it on the motor. Shaft and nut are on plate 3 with the upper tank.
- **The shaft needs 8 wall loops.** The rod is pressed into its gear. With 8 the plastic around the rod is 3.3 mm thick and holds by calculation with a good reserve. With 4 it is only 1.6 mm thick with hollow infill behind it, it can crack.
- A second set on a plate of its own, all three parts with 8 wall loops: 1.4 h, 30 g. Two sets: 2.6 h, 60 g.
- 20 hubs on one plate: 2.1 h, 60 g, brim included.
- Always print the hubs with the brim. A hub stands on a ring only 1.5 mm wide (56 mm²). The brim makes it more than 200 mm² and costs two minutes for all 20. Set the brim-object gap to 0. With the standard value the brim hardly touches the hub. Peel the brim off before the workshop. Small leftovers do no harm, they sit below the seat of the CD.

## Why it is built this way

- **Wheel change:** one nut, one turn.
- **Gears:** a matching pair with 12 and 50 teeth at a fixed distance. The teeth have enough room to keep running when a print comes out a little fat or the small gear sits slightly off centre.
- **Bearing:** a 4 mm steel rod. By calculation the friction is at most 0.66 mNm. A child's wheel delivers 2.2 to 3.7 mNm at standstill.
- **Rod:** three ribs inside the big gear hold it, where the plastic is thick. Three short ribs below the thread only guide it. Nothing presses on the thin end with the thread.
- **Hub:** it centres both CDs and keeps them 25 mm apart. The six notches hold drops of glue and show where the blades go.
- **Nut:** the water tightens it while the wheel turns. The ring near its end throws off water before it reaches the bearing.

## Put together once for each shaft

1. Cut the rod to 112 mm and round both ends with a file.
2. Lay ten CDs on top of each other and stand the shaft on them, gear down. Drive the rod in from above with light hammer blows until it touches the table. At first it goes easily. The last 2 cm are tight, there the gear grips it. It now sticks out 12 mm below the gear, 11.5 mm would be exact.
   - Too tight: open the hole in the gear with a 4 mm drill, by hand.
   - Too loose: one drop of superglue in the gear.
3. Press the small gear onto the motor shaft, recess towards the motor. Leave a gap of about 1 mm.

## What a child does

1. Lay the first CD on the table, printed side down. Glue holds on the shiny side, on the printed side it can peel off.
2. Put the hub into the hole, flat end first. Put a drop of glue into each notch.
3. Glue the blades near the rim, where the notches point. Six half pipes, 25 mm long, all open to the same side.
4. Put glue on the blades and into the upper notches. Set the second CD on top, shiny side down. The cone finds the hole.

Keep the outside of both CDs free of glue around the hole, about as wide as a 2 euro coin. The nut presses there. Use a low temperature glue gun, PLA gets soft at 55 °C.

## Change a wheel

1. Close the plug, the pump can keep running. Lift the wheel 5 cm and take it out to the rear, rod and all.
2. Turn the nut to the left, about one turn. Take off nut and wheel.
3. Push the next wheel on, turn the nut to the right until hand tight.
4. Drop it into the slots with the gear on the generator side. Then pull the plug again.

On the tower side the open side of the blades must point up, the water pushes this side down. If they point down, turn the wheel around on the shaft. It fits both ways.

The wheel must slide 1 to 2 mm from side to side between the two pads. If it sticks there, a CD does not sit flat on its hub because glue has run under it.

With two shafts the next child mounts a wheel while the first one is running. Then a change is quick.

## What the multimeter should show

Set the meter to 2 V DC and connect it straight to the motor, with nothing else attached.

| Motor | Nozzle | Weak wheel | Good wheel |
|---|---|---|---|
| RF-300 | 8 mm | 0.4 to 0.9 V | 0.7 to 1.2 V |
| RF-300 | 6 mm | 0.1 to 0.5 V | 0.4 to 0.8 V |
| 130 | 8 mm | under 0.1 V | about 0.2 V |
| 130 | 6 mm | stands still | under 0.1 V |

These are model values. They come from the wheel model in [physics-wasserrad](../../docs/research/physics-wasserrad.md), calculated for this gear pair (4.17 : 1) with `checks/voltage.py`. A good wheel reaches 75 % of an ideal one, a weak wheel 45 %. Crooked blades and splashing water can change the values by a third. So compare the wheels with each other, not with this table.

If you measure current instead (200 mA range), an RF-300 with the 8 mm nozzle gives about 15 to 20 mA with a weak wheel and 25 to 35 mA with a good one.

## Change it

You need [SolidCraft](https://github.com/tangency-labs/solidcraft), a free CAD program. Open `Wasserkraftwerk - Wasserrad.sc`. The values worth changing are in the group "1 Change these". Everything else follows.

| Name | Now | Range | Use |
|---|---|---|---|
| wheel_w | 25 mm | 20 to 30 | distance between the CDs |
| axle_d | 4 mm | 3 to 5 | rod, change axle_d in the bench file too |
| axle_fit | -0.05 mm | -0.15 to 0.15 | smaller = rod sits tighter |
| motor_shaft_d | 2 mm | 1.5 or 2 | motor shaft |
| pinion_fit | 0.05 mm | -0.05 to 0.2 | smaller = small gear sits tighter |
| gear_module | 1.25 mm | 1 to 1.5 | tooth size. Number of teeth follows, 1.0 gives 5.4 : 1, 1.5 gives 3.3 : 1 |
| mesh_gap | 0.4 mm | 0.25 to 0.55 | larger if the gears run stiff, then print only the shaft again |
| pinion_teeth | 12 | 12 to 16 | more teeth = slower generator |
| thread_play | 0.14 mm | 0.1 to 0.2 | larger if the nut runs stiff |
| hub_play | 0.5 mm | 0.3 to 0.7 | larger if wheels slide on badly |
| nut_d | 29 mm | 27 to 36 | size of the nut |

A new tooth size takes up to a minute to calculate, all other changes a few seconds.

Leave the group "2 Interfaces with the bench" alone. The basin is made for these values: pads at 45.5 mm, side play 1 mm on each side.

## Limits

- The small gear on the motor and the rod in the shaft are press fits. Both depend on the printer. If the gear does not fit, change `pinion_fit`. For the rod see "Put together once for each shaft".
- When the wheel leans to the generator side as far as it can, the gear runs 0.9 mm beside the motor. With the axle crooked in its slots it is 0.75 mm.
- Tighten the nut by hand only, never with pliers. Loosen it before you store a wheel.
- Hub, nut and small gear are small enough to swallow. Not for children under three.

The checks with expected and measured values are in `checks/`: `results.txt` (parts), `results-params.txt` (changed values), `results-rod.txt` (rod, also as sliced), `results-bench.txt` (together with the bench), `results-brim.txt` (brim settings) and `results-voltage.txt` (forecast for the multimeter).

To print a changed size, save the design and run `uv run tools/update.py wasserkraftwerk` in the main folder. `build.py` is not for that: it builds the design again with the default values. If you run it by mistake, the file before that is kept as `.sc.bak`.
