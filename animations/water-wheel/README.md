# Film: can a water wheel run its own pump?

![Preview](video/water-wheel.poster.en.png)

**Watch it:** [in English](https://www.energie-tacherting.de/en/experiments/water-wheel/), [auf Deutsch](https://www.energie-tacherting.de/experimente/wasserrad/) | **Download:** [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/water-wheel.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/water-wheel.en.mp4), [auf Deutsch](https://github.com/Andymulb/energie-experimente/releases/latest/download/water-wheel.voice.de.mp4) | [The kit: hydropower bench](../../wasserkraftwerk/README.md)

The film follows the energy: battery, raised water, jet, wheel, gears, motor, voltage. At every step a part of it turns into heat. Of 1000 beads of energy at best about 2 come back. So the wheel cannot run its own pump. In nature the sun lifts the water.

| File | What it is |
|---|---|
| `storyboard.md` | the plan: shots, numbers with sources, misconceptions to avoid, check list |
| `strings.json` | all texts with times and sources |
| `parts.py` | step 1: puts the printed parts of the kit in place and removes the moulded German words |
| `water.py` | step 2: calculates the water at the wheel |
| `surface.py` | step 3: puts a smooth skin around the calculated water |
| `scene.py` | the ten shots |
| `bench.py`, `tools3d.py` | sizes and clock, extra shapes |

## Calculated and simplified

All numbers about the kit are calculated or estimated.

- **Kit parts** are the STL files of the kit in their places. Pipes, hose, pump, motor, CDs, blades and multimeter are drawn in the sizes of the shopping list. One CD is drawn clear in some shots, so that the blades can be seen.
- **Jet:** free fall from the nozzle with 1.0 m/s (3.0 l/min through 8 mm). It gets faster and thinner exactly as calculated, about 2 m/s at the wheel. Air drag is left out.
- **Water at the wheel:** an own particle model with real gravity, sizes and speeds and with surface tension. Half a cubic millimetre of water per particle, 240 turns per minute. It gives a torque of 1.32 mNm. The kit's own model (`wasserkraftwerk/wasserrad/checks/voltage.py`) says 1.5, so shape and size of the push are plausible. Thin films, air and the finest spray are missing.
- **Push arrow:** 0.62 mm for each mN, smoothed over 0.4 seconds of film. Pushes below about 6 mN are not drawn, up to 15 mN the arrow fades in.
- **Hand in the last shot:** it turns exactly with the small gear, a third of a turn one way, then back.
- **Clock:** water, wheel and gears share one clock from shot 1 to 6, 25 times slower than real. The inside of the motor is 100 times slower.
- **Speeds, voltage and the 2 of 1000** are calculated. The table is in `storyboard.md`.
- **Drawings:** the inside of the motor, the five stations with the 1000 beads and the landscape have no scale. The beads are symbols for energy, the violet lines are an aid for thinking.
- The 2 of 1000 belong to a small pump and a small model wheel. Large hydropower plants turn about 90 % of the water's energy into electricity.

## Build it again

Needs what `../lib/README.md` lists. The calculated data is large (about 350 MB) and lies outside the project. Choose a folder for it:

```sh
export WATER_WHEEL_DATA=/path/to/a/data/folder      # default: anim-cache/water-wheel in the temporary folder
uv run parts.py                                     # seconds
uv run water.py                                     # about 6 minutes
uv run surface.py --cell 0.6                        # about 1 minute
python3 ../lib/render.py scene.py --out BUILD       # about 1 to 2 seconds per frame, 2700 frames, can be stopped and continued
uv run ../lib/overlay.py strings.json BUILD         # videos, subtitles and posters in BUILD/video/
```

A quick look at single pictures: `python3 ../lib/render.py scene.py --out BUILD --percent 50 --frames 165,300,800`.

`uv run water.py --no-weight` calculates the same without gravity on the water that touches the blades. It writes nothing, it only prints the torque. So you can see how little the weight of the water does.

## Add a language

You need neither Blender nor a new render. Get `water-wheel.textless.mp4` from the [release](https://github.com/Andymulb/energie-experimente/releases/latest) and follow [Add a language](../lib/README.md#add-a-language). In short, in the folder `animations/lib`:

```sh
python3 translate.py export ../water-wheel/strings.json fr                       # writes the table water-wheel.fr.csv
python3 translate.py import ../water-wheel/strings.json fr water-wheel.fr.csv   # after you filled it in
uv run overlay.py ../water-wheel/strings.json water-wheel.textless.mp4 --lang fr
```
