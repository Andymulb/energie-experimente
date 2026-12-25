# Screw pump (Archimedische Schraube)

A water pump with a crank, in two printed parts. Turn the crank clockwise: the screw scoops water from the basin and lifts it to the tower. There it pours out and runs back as a small brook along the back wall.

[Experiment](#the-experiment) · [Safety](#safety) · [Print it](#print-it) · [Put it together](#put-it-together) · [Check the first pump](#check-the-first-pump) · [Change it](#change-it) · [Limits](#limits)

![The pump](img/overview.png)

**[Download the kit](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump-kit.zip)** (print project, STL, STEP, sheets) | [Guide](archimedische-schraube-guide-en.pdf) (PDF, one page) | [Anleitung](archimedische-schraube-anleitung.pdf) (PDF, German) | [Film about it](../animations/screw-pump/README.md)

| | |
|---|---|
| What it shows | Water can climb when a screw turns. Archimedes' screw has been used for over two thousand years |
| For whom | children from about 9 years, one or two at each pump, with an adult nearby |
| To buy | nothing, only filament |
| To print | 3.1 hours and 113 g for one pump |
| Water | 230 ml for each pump |

Numbers are calculated. Print one pump first and check the fit.

## The experiment

**Question for the children:** Water flows downhill. So how does it climb up here?

1. Fill in cold water up to the line MAX.
2. Lay one hand flat on the plate with the hand symbol. It keeps the pump down.
3. Turn the crank slowly, in the direction of the arrow. Look at one spot of water in the screw. Where does it go? And where does the wall of the screw go?
4. Turn faster. Does more water come? Where does the rest go?
5. Turn backwards until the screw is empty. Then count the turns until water comes out at the top, once slowly and once fast.

**What to look for**

- The screw only turns on the spot. The lowest point of each turn moves up, and the water always slides back to this lowest point. So it lies in separate pockets and travels up with them.
- By calculation one turn lifts 6.7 ml. At one turn per second about 80 % of it runs down the brook. The rest falls back into the basin.
- At two or three turns per second only about 65 % reaches the brook. More water comes per second, but more is lost.
- The energy comes from the hand. Work is weight times height.

**To go on:** wind a clear hose around a pipe, dip one end into water, tilt it and turn. This is a screw pump too.

## Safety

- Nobody reaches into the basin while the screw turns. A finger up to 12 mm thick fits everywhere between crank and tower by calculation. Thicker fingers can be squeezed, so adults take care too.
- Without a hand on the plate a sideways push of about 90 g at the crank tips the full pump.
- Cold water only. No dishwasher and not in a hot car, PLA gets soft at about 55 °C.
- Lay a towel or a tray under it.

More in [SAFETY.md](../SAFETY.md).

## Print it

Open `Archimedische-Schraube.3mf` from the kit in Bambu Studio. Plate 1 is one complete pump, plate 2 has four basins, plate 3 has six screws. All settings are stored with each part. The project is set to the Cool Plate, choose the print plate that is in your printer.

If you set it up by hand: both STL files already lie as they must be printed, without supports. The settings are for a Bambu Lab X1 Carbon with a 0.4 mm nozzle, the profile "0.20mm Standard" and SUNLU PLA+ 2.0. With another printer or another PLA start with the same values and check the fits.

| Part | Settings that differ from the profile | Alone | Full plate |
|---|---|---|---|
| `Becken` (basin) | wall loops 4, bottom shell layers 6 | 1.65 h, 70 g | 4 pieces: 6.1 h, 279 g |
| `Schraube` (screw), crank up | wall loops 4, bottom shell layers 6, wall generator Arachne, infill pattern Lightning, seam position Random | 1.63 h, 43 g | 6 pieces: 7.7 h, 256 g |

- **These settings are needed.** They fill the corners, close the hollow screw against water and make the bearing strong enough. Without them the parts look the same but can take in water. The random seam keeps the four wall lines from starting at the same place under water.
- **Brim: leave it on Auto.** The slicer then puts about 13 mm around the tall screw. A 5 mm brim is too small.
- **Six screws on a plate:** 3 x 2 with 65 mm from centre to centre. The automatic arrangement puts them too close together.
- **After printing:** remove the brim of the screw completely and scrape the edge smooth. This end turns in the socket.
- **For a group:** 20 basins and 22 screws take about 59 h and 2.3 kg. Print two spare screws. Crank and screw are one part, so a broken crank ends the pump.
- **Stronger crank, if you like:** height range 140 to 196 mm with infill density 100 % and infill pattern Rectilinear (answer Yes if Bambu Studio offers to switch). It costs 5 g and 2 to 3 minutes for each screw.

## Put it together

![Three steps](img/assembly.png)

1. Hold the screw by the crank, steeper than it will lie later. Put the lower end into the socket on the floor and let it slide down.
2. Turn the crank straight up and lower it between the two lips. It only goes in when the crank points straight up or straight down.
3. Hold the plate with the hand symbol. With the thumb, press the shaft down between the clip and the crank until it clicks.

To take the screw out, turn the crank straight up, hold the plate down and pull the crank up. Carry the pump by its walls, not by the crank. Empty and dry it after use.

## Check the first pump

- **Basin:** fill it to MAX and let it stand on kitchen paper for one hour, better overnight. The paper must stay dry.
- **Screw:** weigh it, hold it under water for 30 minutes, dry it and weigh it again. It floats, so put something heavy on it. The weight must be the same.
- **Bearings:** the screw turns freely. The clip clicks. The crank cannot be lifted out unless it points straight up or down.
- **Brook:** at one turn per second it should run about 4 mm deep.

If a part leaks, dry the filament and print it again with 3 % more flow and a nozzle 5 to 10 °C hotter. If the clip is too hard or too loose, change `snap`. If the screw turns stiffly, change `clear_low` or `clear_up`. These three values only change the basin.

## Why it is built this way

![Cut open](img/section.png)

- **The trough** has a floor sloped by 45 degrees on a thick core and a lip that leans inwards. So it holds much water and prints upright without supports.
- **The top of the trough** is cut off flat, so every pocket pours at the same spot, close to the tower.
- **Crank and screw are one part.** There is no thread and no pin that can get lost.
- **The crank locks.** The shaft has two flats. Two rigid lips hold it at every angle except straight up and down. Two spring arms give the click.
- **The brook runs inside the basin,** so drips fall back into it.
- **The front corner is high.** It keeps the water in when a child cranks fast. In the simulation almost nothing gets over it at three turns per second.
- **Load on the tower.** 20 N at the crank, in any direction, give about 9 MPa in the tower (calculated, single points up to 15 MPa). Data sheets of PLA filaments give 31 to 38 MPa across the layers.
- **Two small ribs** at the low end guide the seams. At every height at least two of the four wall lines run through without a break.

The physics behind it is in [physics-schraube](../docs/research/physics-schraube.md).

## Change it

You need [SolidCraft](https://github.com/tangency-labs/solidcraft), a free CAD program. Open `Archimedische Schraube.sc`. Play the study "Pumping, one turn" to see it move. Change values in the parameter groups 1 to 5. Most comments give the range in which the model still builds cleanly. Groups 8 and 9 are fixed or calculated. The basin follows the screw.

- `turns`, `lead`: size and lift. Keep lead x turns between 108 and 165 mm.
- `clear_low`, `clear_up`, `snap`, `lock_w`: the fits.
- `plate_len`: hold-down plate. Longer stands firmer.
- `trough_t`: 0.84 mm makes the screw lighter, but less sturdy.
- `crank_r`, `handle_d`, `handle_len`: the crank for smaller or bigger hands.
- `water_max`, `brook_z`, `brook_slope`: fill level and brook.

Save the design and run `uv run tools/update.py archimedische-schraube` in the main folder. It exports both parts and builds the print project again, with the settings from `plates.json`.

If the basin gets longer than 176 mm or wider than 77 mm, four of them no longer fit on plate 2. Then replace the four `becken` lines of plate 2 in `plates.json` by `["becken", 0, 128, 54], ["becken", 0, 128, 134.5], ["becken", 0, 128, 215]` and run the command again.

`python3 checks/run_all.py` repeats the checks on your design and writes `checks/last-run.txt`. Add `--strength --slice --params` for the long ones. `checks/results.txt` holds the values of the files in this folder.

`python3 build.py` draws the design from scratch with the default values. Do not run it after you changed something in the app. If it happens, the file before that is kept as `.sc.bak`.

Without SolidCraft you can start from the files in `step/`. They have no parameters.

To send us a change, see [Change a part](../CONTRIBUTING.md#change-a-part).

## Limits

- When the water sinks below MIN while pumping, the pockets are less than 80 % full. Refill to MAX.
- At 4 turns per second some water flies over the tower.
- The force of the clip depends on how exactly the printer hits the gaps. The lock itself also works if every face prints 0.15 mm too thick.
- With lead x turns below 108 mm the bowl misses a little water (at 98 mm about a seventh).
- Inclination, core and outer diameter belong together. Changing them needs a new calculation.
