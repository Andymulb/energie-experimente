# Hydropower bench (Wasserkraftwerk)

Children build water wheels from two old CDs and pieces of plastic pipe. The bench gives every wheel exactly the same jet of water. The wheel turns a small motor as a generator, and a multimeter shows the voltage. So the wheels can be compared.

[Experiment](#the-experiment) · [Safety](#safety) · [Shopping list](#shopping-list) · [Print it](#print-it) · [Build and use it](#build-and-use-it) · [Change it](#change-it)

![The complete bench](gesamt/img/overview.png)

**[Download the kit](https://github.com/Andymulb/energie-experimente/releases/latest/download/hydropower-kit.zip)** (print project, STL, STEP, sheets) | [Guide](wasserrad-guide-en.pdf) (PDF, one page) | [Anleitung](wasserrad-anleitung.pdf) (PDF, German) | [Film about it](../animations/water-wheel/README.md)

| | |
|---|---|
| What it shows | Raised water holds energy. A jet can turn a wheel, and a wheel can make electricity |
| For whom | children from about 9 years. An adult builds the bench and stays beside it |
| To print | 9.6 hours and 385 g for one bench, plus 6 minutes for the hub of each wheel |
| To buy | small pump, 12 V battery pack, four pipes, hose, steel rod, motor, multimeter |

Numbers are calculated. Print plate 1 first (40 minutes). It shows whether pipes and motor fit and whether your printer makes tight walls.

## The experiment

**Question for the children:** The jet is the same for everyone. Whose wheel makes the most voltage, and why?

1. Every child builds a wheel, see [What a child does](wasserrad/README.md#what-a-child-does). The hub shows six places for blades. Try something else too: fewer blades, thinner or thicker pipe, blades further out or further in.
2. Before the wheel runs: guess which wheel will win.
3. Put the wheel in and pull the plug. Read the voltage after the wheel has reached its speed.
4. Write down the wheel and its voltage. Then the next wheel.

**What to look for**

- The jet pushes the blades. The weight of the water does very little here, because a fast wheel throws the water off.
- Crooked blades and splashing water can change the voltage by a third. A wheel that rubs loses power too.
- With an RF-300 motor and the 8 mm nozzle the calculation gives 0.4 to 0.9 V for a weak wheel and 0.7 to 1.2 V for a good one. All values are [here](wasserrad/README.md#what-the-multimeter-should-show).

**Second question:** The wheel makes electricity and the pump needs electricity. Can the wheel run its own pump? No. At every step some energy turns into heat. Here at best about 2 parts of 1000 come back by calculation. The film follows them. Large hydropower plants turn about 90 % of the energy of the water into electricity. In nature the sun lifts the water.

## Safety

- **Only battery power.** Use a 12 V battery pack or a power bank with a 12 V socket, no plug-in power supply. Never connect or measure anything at a wall socket.
- **Keep the battery dry:** at least 2 m away from the bench, never on the table and never on the floor below it. The cable hangs in a loop that is lower than its plug.
- **Close the plug before you touch the wheel.** Never hold a wheel in the jet, it then throws water out of the bench.
- **Clamp the bench** to the table with both front feet. Nobody leans on the tower or lifts the bench at the tank.
- Nozzles, cap, hub, nut and small gear are small enough to swallow. Not for children under three.
- Adults cut the pipes and the rod and solder the wires. Use a low temperature glue gun.
- Cool water only. PLA gets soft at about 55 °C, so do not leave the bench in a hot car.

More in [SAFETY.md](../SAFETY.md).

## Shopping list

| Item | Size |
|---|---|
| 4 posts | plastic installation pipe M20, 250 mm each (20 mm outside, about 17 mm inside). Or print them |
| Hose | soft, 8 mm inside, at most 12.5 mm outside, 0.4 m |
| Pump | sits under water, 12 V DC, about 240 litres per hour, 3 m class, outlet pointing up. At 0.4 m height it must deliver 3.8 l/min for the 8 mm nozzle or 2.1 l/min for the 6 mm nozzle |
| Power | 12 V battery pack, at least 0.5 A, or a power bank with a round 12 V DC socket. An ordinary power bank gives 5 V, that is not enough. A USB-C power bank must list 12 V and needs a 12 V trigger cable |
| Cable | two-core, 2.5 m, with a switch |
| Generator | small DC motor of size RF-300 (24.4 mm round, 2 mm shaft), two wires, solder |
| Multimeter | with a 2 V DC range |
| Rod | stainless steel, 4 mm, 112 mm long, one for each shaft |
| Fixing | two cable ties, two screw clamps that reach 4 cm onto the table |
| Against splashes | towel or flat tray, if you like one clear A4 film and a rubber band |
| For each wheel | two old CDs, three pieces of plastic pipe, 20 mm outside and 25 mm long, cut lengthwise into six halves, glue |

## Print it

Open `Wasserkraftwerk.3mf` from the kit in Bambu Studio. All settings are stored with the parts: Bambu Lab X1 Carbon, 0.4 mm nozzle, 0.20 mm layers, SUNLU PLA+ 2.0, no supports. The project is set to the Cool Plate, choose the print plate that is in your printer.

| Plate | Parts | Time |
|---|---|---|
| 1, first | fit gauge, test cup and small gear | 0.65 h, 19 g |
| 2 | lower basin, nozzles, plug, cap, two motor mounts | 5.8 h, 248 g |
| 3 | upper tank, shaft, nut | 3.1 h, 118 g |
| 4 | 20 hubs, one for each wheel | 2.1 h, 60 g |
| 5 | four posts, only if you have no pipe | 2.5 h, 94 g |

To set it up by hand, see the settings in [`pruefstand/`](pruefstand/README.md#print-settings) and [`wasserrad/`](wasserrad/README.md#parts-and-print-settings). They matter: with the standard settings the vessels can leak and the shaft can crack.

## Build and use it

| Page | What is in it |
|---|---|
| [`pruefstand/`](pruefstand/README.md) | the bench: parts, settings, [assembly](pruefstand/README.md#assembly), [rehearsal](pruefstand/README.md#rehearsal-a-few-days-before), [use](pruefstand/README.md#use), emptying |
| [`wasserrad/`](wasserrad/README.md) | the wheel: shaft, nut, small gear and hubs, what a child does, changing a wheel, voltages |
| [`gesamt/`](gesamt/README.md) | everything together as a model to look at. Turn the wheel and watch the gears |

Some parts have German words: **RAD** (wheel) shows the side of the tank that faces the wheel. **MAX, Pumpe aus** is the fill line with the pump off. **Pumpe an** marks the level while the pump runs. All part names are translated in [Parts](pruefstand/README.md#parts).

## Change it

The print project holds its own copies of the parts. Change the size in the design in `pruefstand/` or `wasserrad/` with [SolidCraft](https://github.com/tangency-labs/solidcraft), save it and run `uv run tools/update.py wasserkraftwerk` in the main folder. It exports all parts and builds the project again, with the settings from `plates.json`. Settings you changed in Bambu Studio itself are not carried over, the command names them.

To send us a change, see [Change a part](../CONTRIBUTING.md#change-a-part).

The physics behind the bench is in [physics-wasserrad](../docs/research/physics-wasserrad.md).
