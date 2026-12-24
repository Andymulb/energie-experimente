# Steam boat (Dampfboot)

A small boat with a steam engine that has no moving parts. A tea light heats a coil of brass tube. The water in it boils and pushes itself out at the stern in quick pulses. This kind of engine is known as a pop-pop or putt-putt boat.

[Safety](#safety-first-open-flame) · [Experiment](#the-experiment) · [Shopping list](#shopping-list) · [Print it](#print-it) · [Put it together](#put-it-together) · [Check the first boat](#check-the-first-boat) · [Change it](#change-it)

![The boat](img/hero.png)

**[Download the kit](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat-kit.zip)** (print project, STL, STEP, sheets) | [Guide](dampfboot-guide-en.pdf) (PDF, two pages) | [Anleitung](dampfboot-anleitung.pdf) (PDF, German) | [Film about it](../animations/steam-boat/README.md)

## Safety first: open flame

**This kit burns a candle in a plastic boat. Read these rules before you print it.**

1. **Adults light it and stay beside it** as long as a light burns.
2. **Only outdoors, on the water, in the shade and without wind.** Never on a table. Use a basin in which you can always reach the boat, not a pond or a lake. The water cools the floor of the boat, and the sun would heat the plastic.
3. **A fresh tea light for every run. Blow it out after 30 minutes at the latest.**
4. **The cup must never burn nearly empty.** The felt pad under it holds back the heat. When little wax is left, all of it can catch fire at once and burn like a torch.
5. **When the boat stops puttering, blow the light out after two minutes at the latest.** The coil is then dry and gets much hotter.
6. **Wait five minutes every time you blow out the light** before you touch the tube or lift the boat out. Coil, tube and cup are hot. Pull the boat only by its string.
7. **Burning wax: never use water.** Cover it with a fire blanket. It lies ready at the basin before the first light is lit.
8. **Both ends of the tube stay open.** Never close, squeeze or kink the tube, or pressure builds up. Before lighting, check with the syringe that water runs through.
9. No water in the cockpit. If some slops in, blow the light out, let it cool down and empty the boat. Throw away felt pads that are wet or waxy.

These rules are also on the guide for helpers and in [SAFETY.md](../SAFETY.md), there in German too. Print the guide and lay it on the table.

## At a glance

| | |
|---|---|
| What it shows | Steam needs room and pushes water. The boat pushes the water back, the water pushes the boat forward |
| For whom | children from about 9 years. Adults light it, stay beside every burning boat and help with bending the tube |
| To print | 1.4 hours and 69 g for one boat. One bending jig for each table |
| Speed | about 12 cm/s |

Numbers are calculated. Print one boat first and check the fit. Run this first boat with adults only.

## The experiment

**Question for the children:** The boat pushes water out and then draws the same amount back in. So why does it move forward?

Before the boat runs, without fire: hang up a strip of paper. Blow at it through a straw. Then suck. What does the paper do?

Then let the boat run and watch:

- How long does it take until it putters? One to two minutes are normal.
- What does the water behind the stern do? Can you hear the pulses?
- Take the time for one metre. How fast is it? The calculation says about 8 seconds.

**What happens there:** water leaves the tube as a narrow jet but flows back in from all sides. While it flows in, it first holds the boat back and then gives the same push back when it stops in the tube. Both cancel out. Only the jet leaves the boat for good, and its push moves the boat. The film shows this in slow motion.

## Shopping list

For each boat:

- brass tube, 3 mm outside, 0.5 mm wall, 500 mm long, soft if you can get it
- silicone hose, 3 mm inside, 5 mm outside, two pieces of 12 mm
- one round self-adhesive felt pad, 33 mm wide and 6 mm thick. A 28 mm pad works too, then set `felt_d` to 28
- tea lights in aluminium cups, about 38 mm wide and 15 to 17 mm high, a new one for every run

For the group:

- tube cutter, file, 2 mm drill bit to clear the inner burr by hand, scissors
- for each bending jig a board, four screws 4 x 16 mm and two clamps
- 10 ml syringe with 5 cm of the silicone hose
- string, water basin, long lighter
- **fire blanket**

**Test the felt pad:** an adult holds a spare one into a flame with tongs, outdoors. If it drips, it is plastic. Then be extra strict with the two minutes.

## Print it

Open `Dampfboot.3mf` from the kit in Bambu Studio. Plate 1 is one boat with the bending jig, plate 2 has two boats. The settings are stored: 0.20 mm layers, 3 walls of 0.62 mm, random seam, 5 bottom and 4 top layers, 10 % lightning infill, no supports.

| | |
|---|---|
| `Boot` (boat) | 235 x 86 x 36 mm, 1.4 h, 69 g |
| `Biegehilfe` (bending jig) | one for each table |
| Plate 1 | 2.5 h, 109 g, with the filament change |
| Plate 2 | 2.8 h, 141 g, with the filament change |

- **Filament:** PLA, white below and a colour above. The change at 21.8 mm height is stored: slot 1 is white, slot 2 is the colour. Look at it once in Bambu Studio before you print. The lower part is white because dark plastic gets much hotter in the sun.
- **Without a multi-colour unit:** open `Dampfboot-Pause.3mf` from the kit. The printer then stops at 21.8 mm and you change the filament by hand. In another slicer set a filament change at 21.8 mm yourself, an STL file cannot hold it.
- **Print plate:** the project is set to the Cool Plate. Choose the one that is in your printer.
- **If a hull leaks,** print it with 4 walls (1.6 h, 81 g).

## Put it together

**Bend the tube** with the jig. The words on it are German: ROHR = tube, SCHENKEL = leg, WEICH = soft, HART = hard.

![Bending the tube, six steps](img/Biegehilfe%20-%20Schritte.en.png)

**Build the boat.** Click both sleeves in flush with the front of the holder. The wick stands exactly under the coil.

![Building and starting the boat, six steps](img/Schritte.en.png)

**If it does not run well**

- It does not putter: blow the light out, let it cool down and fill the tube again. Keep the wind away.
- It goes round in circles to the left: bend both tube ends a little to the right. And the other way round.

## Check the first boat

1. Do the sleeves click in and hold? If not, change `neck_w` (4.0 to 4.6 mm) or `grip`.
2. Float the boat for an hour, without a light. Weigh it before and after. One gram more means a leak.
3. Press on the edge. By calculation the cockpit stays dry up to about 25 g, 40 mm off the middle.
4. Run it with adults only and hold a thermometer at the rim beside the flame. Compare with the table below.

## Calculated numbers

| | |
|---|---|
| Ready to run | 103 g, floats 8.9 mm deep |
| Cockpit full of water | still floats upright, as long as the hull is tight |
| Speed with one tea light | about 12 cm/s (11 to 14) |
| Tube | lowest turn about 22 mm over the wax. The ends are 5 to 7 mm under water |

Temperatures in the shade at 30 °C air. 200 cases were calculated. The first number is the middle, 95 % of the cases stay below the second one.

| Place | 30 minutes, running | 2 minutes with a dry coil | 20 minutes with a dry coil |
|---|---|---|---|
| Cockpit rim beside the flame | 40 / 43 °C | 44 / 48 °C | 50 / 56 °C |
| Floor under the light | 26 / 30 °C | 28 / 32 °C | 33 / 40 °C |
| Felt | 53 / 58 °C | 54 / 59 °C | 86 / 114 °C |

PLA gets soft at about 55 °C. So the plastic stays cool enough in the shade, but not with a dry coil for a long time and not in the sun. These numbers do not cover burning wax, a tea light that is nearly empty or strong wind.

One strip of kitchen foil on the cockpit wall and over the rim keeps the rim cooler. In half sun it brings 45 °C down to 38 °C by calculation. It does not replace the shade.

A valve in the tube does not make a steam boat much faster, not even a perfect one. The reasons are in [fast-boat](../docs/research/fast-boat.md).

## Change it

You need [SolidCraft](https://github.com/tangency-labs/solidcraft), a free CAD program. Open `Dampfboot.sc` and change values under Parameters, the ranges are in the comments. Bodies marked "(nicht drucken)" only show how things fit, do not print them. Save, then run `uv run tools/update.py dampfboot` in the main folder. It exports the parts and builds the print project again, with the filament change.

- **Another start number:** change `start_no`. Or run `python3 build.py /some/folder --boat-only --set start_no=12`.
- `uv run checks/run_all.py` repeats the checks. Do this after every change near the flame.
- `build.py` draws everything from scratch with the default values.
- `python3 project.py --pause Dampfboot-Pause.3mf` in this folder builds the project with the pause again.
- The words under the step pictures are in `checks/captions.json`. `uv run tools/captions.py dampfboot` in the main folder writes them into the pictures. `uv run docs/sheets/make_sheets.py` in the main folder makes the PDF sheets.

Without SolidCraft you can start from the files in `step/`. They have no parameters.

To send us a change, see [Change a part](../CONTRIBUTING.md#change-a-part).
