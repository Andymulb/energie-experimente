# Tesla valve (Teslaventil)

A channel without moving parts that lets water through faster one way than the other. You measure it with a stopwatch. The valve is one closed piece of clear PETG. Nothing has to be put together.

[Experiment](#the-experiment) · [Safety](#safety) · [Shopping list](#shopping-list) · [Print it](#print-it) · [Check the test strip](#check-the-test-strip) · [Change it](#change-it) · [Limits](#limits)

![Window side with blue water, back, and the test strip](img/overview.png)

**[Download the kit](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve-kit.zip)** (print project, STL, STEP, sheets) | [Sheet for the table](Tesla%20valve%20experiment.pdf) (PDF, one page) | [Blatt für den Tisch](Versuch%20Teslaventil.pdf) (PDF, German) | [Film about it](../animations/tesla-valve/README.md)

| | |
|---|---|
| What it shows | Fast water wants to go straight on. The shape of the channel makes one way hard and one way easy |
| For whom | children from about 9 years, three at each valve |
| To print | 4.1 hours and 60 g for one valve, plus 1.1 hours and 15 g for a test strip. One or two valves are enough for a group |
| Material | clear PETG and a smooth print plate |

Numbers are calculated. Print the test strip first and check whether it is clear and tight.

The words on the valve are German: **LEICHT** means easy, **SCHWER** means hard. PROBE on the strip means test.

## The experiment

**Question for the children:** Both ends look almost the same. Does the water run through equally fast both ways?

![The four steps](img/Versuch%20-%20Schritte.en.png)

Cut a strip of white paper, 21 x 120 mm, and tape it between the two rails on the back. The blue water then shows up much better.

1. Hold the valve upright over a bowl, window to the front, SCHWER on top. Hold it by the two rails.
2. Pour in coloured water quickly from a small jug until it stands well above the line. Water already runs out while you pour.
3. Start the watch when the water passes the line. Stop when the cup is empty.
4. Turn it round and do the same with LEICHT on top.

The first run does not count, it pushes out the air. Then measure each way three times. The sheet has a table for the times.

**What to look for**

- By calculation it takes 4 to 5 seconds the easy way and about 8 seconds the hard way. The hard way takes 1.7 to 1.9 times as long.
- If you get less than 1.5 times, a loop is probably blocked by a hair or a bubble. Tap the valve gently and rinse it from both ends under the tap. A few drops of dish soap in the jug help against bubbles.
- Between the brim and the line you have about 1.7 seconds the easy way and 3 seconds the hard way.

**What happens there:** the easy way the water runs almost straight past the loops. The hard way most of the water shoots into each loop, is turned round and gets in the way of the rest. That costs energy, ten times in a row. The valve never closes, it only slows the water. When water creeps very slowly, both ways are the same.

**Empty and dry it.** The channel holds 3 ml and some of that stays in the loops. Rinse with clear water, shake it hard and let it stand upright **with LEICHT on top**, best for a day or two. That way every loop drains downwards. It cannot be opened, so do not put it away wet.

## Safety

- Do not drink the water that ran through the valve.
- Food colouring leaves stains, so lay a tray and a cloth under it.
- Not above 60 °C, not in the dishwasher.
- For an adult: varnish only outdoors or with open windows, and let it dry before children use the valve.

More in [SAFETY.md](../SAFETY.md).

## Shopping list

To print: clear PETG, about 80 g for strip and valve. A **smooth PEI plate**. Liquid glue for print plates or a glue stick.

For the table: small jug with a spout, 300 ml of water, bowl, stopwatch, food colouring (blue or red, start with about 30 drops), dish soap, white paper, tape, cloth, tray. One run takes about 30 to 40 ml. If the jug is empty, pour the water from the bowl back into it.

For checking: a little modelling clay. Clear acrylic varnish in case the part sweats.

## Print it

The window is the side that lies on the plate, and it takes over its surface. On a textured plate it comes out frosted.

1. Dry the filament for 8 hours at 65 °C and print it straight from the dry box. Moist PETG gives bubbles, a cloudy window and hairs in the channel.
2. Wipe the plate clean. Spread a thin, even film of glue on it. Without it PETG can tear off the coating. Never use PETG on a plate made only for PLA, such as the old Cool Plate, it sticks too hard.
3. Open `Teslaventil.3mf` from the kit in Bambu Studio and print. Plate 1 is the test strip, plate 2 the valve. Check that "Smooth PEI Plate / High Temp Plate" is selected.
4. Let the plate cool down to room temperature before you take the part off.

| Part | What for | Position | Time | Plastic |
|---|---|---|---|---|
| `Fensterprobe` (test strip) | shows clarity, tightness and roof, 76 x 31 x 21 mm | window down | 1.13 h | 15 g |
| `Teslaventil` (valve) | the experiment, 240 x 46 x 31 mm | window down | 4.10 h | 60 g |

No supports, no brim. The settings are stored in the project. To set them by hand, start from "0.20mm Standard @BBL X1C" and "Bambu PETG Translucent @BBL X1C":

| Setting | Value | Why |
|---|---|---|
| Nozzle temperature | 250 °C (preset 245) | lines melt together better |
| Flow ratio | 1.0 (preset 0.95) | leaks in lying channels come from too little plastic, not from too few walls |
| Infill | 100 %, Aligned Rectilinear, direction 90° for the valve, 0° for the strip | all lines run **across** the valve. Only then does the roof hang free over 1 mm instead of 10 mm |
| Top and bottom layers, their thickness | 0 | otherwise some layers turn by 90° |
| Infill/wall overlap | 30 % | closes the seam between walls and infill |
| Wall loops, generator | 3, Arachne | |
| Seam | random | seams do not lie on top of each other |
| Avoid crossing walls | on | fewer hairs in the channel |
| Speed | infill and outer wall 40, inner wall 60, first layer 25 mm/s | clear lines without bubbles |

If you turn the valve on the plate, turn the infill direction with it. With another brand of PETG choose its preset, or write its name into `plates.json` under `filament`, and keep the flow about 5 % above the preset. Temperature and flow are a compromise from published tests with other printers, so adjust them with the test strip.

## Check the test strip

![Test strip from the back and the front, cut through the channel, cut lengthwise](img/Fensterprobe.png)

The strip has the same window, walls and roofs as the valve, two loops, a small cup and a channel that comes up again beside it. It is closed below, so it can stand full of water.

1. **Clarity.** Lay it on a newspaper, window up. You should be able to read the headlines. Fine stripes are normal. It will not look like glass.
2. **Roof.** Hold it against a lamp. In the channel you should see no strand hanging down and no plug. A few hairs are fine.
3. **Tightness.** Fill the cup with blue water up to the line until the water also stands in the narrow channel beside it. Stand it in a dry glass on kitchen paper for 30 minutes. No blue spot: good. Look closely for damp places, because the strip stands under less than half of the water pressure of the valve.
4. **Word and line.** PROBE and the dashed line should be readable from the front. If they are too pale, draw them in with a permanent marker from outside.

If it sweats: brush one thin coat of clear acrylic varnish on the outside, or raise the flow to 1.03. If the window is cloudy: dry the filament again, then varnish. If strands hang in the channel: 245 °C and more fan.

Check the valve in the same way: close the lower end of the channel with a bit of modelling clay, fill it and stand it on kitchen paper.

## Why it is built this way

![Cut lengthwise, through the channel and through a cup](img/section.png)

- **The window is the first layer.** A layer pressed onto a smooth plate is the clearest surface such a printer makes. It is 1.0 mm thick over the channel and 1.4 mm at the cups.
- **The channel has a roof like a house.** The sides slope at 45 degrees and leave a ridge of 1 mm. In the sliced file half of the strands under it hang free over 1.05 mm or less, 95 % over 2.3 mm or less, the longest over 4.85 mm at a loop.
- **The words are engraved in the outside of the window** in mirror writing, so they read correctly from the front. 1 mm of window is left behind them.
- **No gap in the sliced file.** A check followed the water through all printed lines from layer to layer and found no way out. It stays closed when all lines come out 0.04 mm (9 %) narrower. At 0.06 mm narrower it would leak.
- **Two rails on the back** make it stiff, give the hand a grip outside the window and hold the paper.

It takes long to print because everything is solid and the nozzle moves slowly.

## Change it

You need [SolidCraft](https://github.com/tangency-labs/solidcraft), a free CAD program. Open `Teslaventil.sc`. Bodies marked "nicht drucken" (water, paper) only show how it is used.

"Tested on the model" means that the design rebuilds and both parts stay closed and printable without supports.

| Name | Now | Tested on the model | Effect |
|---|---|---|---|
| valve_l | 240 mm | 236 to 246 | length, 18 to 22 ml |
| cup_hw | 21 mm | 19 to 22 | half width of the cups, 17 to 21 ml |
| fill_y | 11 mm | 9 to 14 | line below the brim, 21 to 17 ml, time to start the watch |
| waist, rail_h | 30, 10 mm | 29 to 36, 8 to 14 | grip |
| win_t, cup_win | 1.0, 1.4 mm | 0.8 to 1.2, 1.4 and 1.6 | window. Thicker is tighter and cloudier |
| ch | 3 mm | 2.8 with ch_side 2.5, 3.2 with ch_side 2.3 | channel and whole pattern |
| ch_side, ridge | 2.4, 1 mm | 2.2 to 2.8, 0.8 (with ch_side 2.5) to 1.4 | channel section |
| cup_side, cup_ridge | 8, 2.8 mm | 6 to 10, 2 to 4.8 | cup section |
| wall, roof_t, cup_roof | 1.8, 1.2, 1.6 mm | 1.7 to 2, 1 to 1.6, 1.4 to 2 | thickness |
| fall_z, fall_x | 25, 20 degrees | 20 to 35, 15 to 30 | slope of the cup bottom |
| strip_hw, strip_cup | 11, 26 mm | 10 to 13, 20 to 35 | cup of the test strip |

Keep heights at multiples of 0.2 mm, the layer height. Save the design and run `uv run tools/update.py teslaventil` in the main folder. It exports both parts and builds the print project again, with the settings from `plates.json`.

- `uv run checks/run_all.py` repeats all checks (about 20 minutes). `checks/results.txt` holds the values of the files in this folder.
- `uv run checks/pictures.py` draws the pictures. The words under the four steps are in `checks/captions.json`, `uv run tools/captions.py teslaventil` in the main folder writes them. `uv run checks/sheet.py` makes the two PDF sheets.
- `python3 build.py` builds everything again from scratch with the default values and overwrites `Teslaventil.sc`. The engraved words stand in this file too.

Without SolidCraft you can start from the files in `step/`. They have no parameters.

To send us a change, see [Change a part](../CONTRIBUTING.md#change-a-part).

## Limits

- Clarity, tightness and hairs cannot be calculated. The check of the sliced file shows that no gap is planned. It does not show that every line sticks.
- All layers of the window run in the same direction because of the roof. In the valve neighbouring layers are offset by 0.13 to 0.20 mm, about half a line, so the next layer covers a slit. In the test strip the offset is only 0.01 to 0.19 mm. For the window the strip is therefore the harder test.
- The nozzle crosses the open channel often (2.4 m in all) and pulls the filament back every time. PETG can still leave hairs.
- The engraved words are clear on clear. Without a marker they show only as frosted strokes.
- The times assume smooth walls. If the roof sags by 0.3 mm they grow by about a tenth, the ratio stays.
- 20 ml run through in a few seconds. The loops are best seen with strongly coloured water and white paper.
