# Hydropower bench: the complete model

One SolidCraft design with the whole bench as assembled and an example wheel in it. Turn the wheel, and the small gear on the generator turns with it.

![Turning the wheel](img/wheel-turns.gif)

This file is for looking, turning and trying out. To print, use the kit, see [the bench](../README.md). The pages [`../pruefstand`](../pruefstand/README.md) and [`../wasserrad`](../wasserrad/README.md) explain parts, settings and assembly.

## Turn the wheel

Open `Wasserkraftwerk.sc` in [SolidCraft](https://github.com/tangency-labs/solidcraft).

- SOLID > ASSEMBLE > Drive Joints, joint "Water wheel", type an angle. Positive angles are the way the water turns it. The small gear follows, 4.17 times as far and the other way round.
- SOLID > ASSEMBLE > Motion Study: "Wheel turns once" is a whole turn.
- Named views: "Whole bench", "Wheel and gears", "Gears", "Tank from above".

![Named views](img/overview.png)

**Question for children who look at the model:** the big gear has 50 teeth, the small one 12. How often does the small gear turn when the wheel turns once?

## What is in it

- The features and parameters of both designs, without the spare parts named below. There are no links, the file needs no other file.
- Bodies with "(nicht drucken)" in their name are bought or found parts, do not print them: pipes, hose, pump, motor, rod, CDs and the six blades. The clear film is there too, but hidden. Click its eye in the Browser to see it.
- "Wasserrad (dreht sich)" holds everything that turns together: shaft, nut, hub, rod, CDs and blades. "Zahnrad Generator (dreht sich)" is the small gear. All other parts stand still.
- Not in it: the second nozzle, the other two motor mounts, the printed posts, fit gauge and test cup.

## Try out other sizes

The parameters stand in two groups, "Prüfstand" (bench) and "Wasserrad" (wheel). Sizes that both share exist only once. `axle_d` for example moves slots, rod and shaft together. So you see at once whether everything still fits. A change takes up to two minutes to calculate. It does not reach the two single designs. Make it there too before you print.

`python3 build.py` builds this file again from the `build.py` files of the two single designs. It looks for them in `../pruefstand` and `../wasserrad`, or where `--bench` and `--wheel` point. It reads these scripts, not the design files, so changes made in the app do not reach it. Changes that rebuild without errors and collisions: axle 5 mm, module 1.5 with a 30 mm wide wheel, 15 teeth with a thinner guard and a lower tank.

## Checked on the model

- Gears over three teeth in 73 positions, with the exact shapes: no collision, 0.28 mm of room on each side at least.
- A whole turn in 121 positions against the bench: no collision.
- Every part has the same shape and place as in the single designs.

All values are in `checks/results.txt`. They were made from the command line.
