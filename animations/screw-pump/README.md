# Film: the Archimedes screw

![Preview](video/screw-pump.poster.en.png)

**Watch it:** [in English](https://www.energie-tacherting.de/en/experiments/archimedes-screw/), [auf Deutsch](https://www.energie-tacherting.de/experimente/archimedische-schraube/) | **Download:** [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump.en.mp4), [auf Deutsch](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump.voice.de.mp4) | [The kit: screw pump](../../archimedische-schraube/README.md)

It shows how a screw that only turns on the spot carries water up: each turn has a lowest point, the water lies there as a pocket and this point travels up.

| File | What it is |
|---|---|
| `storyboard.md` | the plan: idea of every shot, numbers with sources, wrong explanations to avoid |
| `strings.json` | all words, in every language |
| `scene.py` | the picture, without any text |
| `simulate.py` | shapes of the water, started by `scene.py` when needed (about 1 minute, then kept in the cache folder) |

## What is calculated

All numbers about the kit are calculated or estimated.

- **Pockets.** The water surface is flat. It stands at the lower one of two overflow heights: back round the core or over the lip. `simulate.py` cuts the inside of the trough at this level. Full pocket 6.65 ml, the check on the real STL files gives 6.67 ml.
- **Movement.** One turn moves a pocket 36 mm along the axis, 20.6 mm up. This is pure geometry. The water mesh is only pushed along the axis, it is never turned.
- **Pouring.** 101 shapes of the last pocket. The stream in the bowl and the depth in the brook follow from the water that leaves it.
- **Tilt.** 81 shapes from 35 to 55 degrees: 6.7, 2.9 and 0.5 ml.
- **Hose and big screw.** Same method: 4.1 ml per turn in the hose. The big screw has 3 flights, 2 m across, 30 degrees.
- **Water that misses the brook.** 19 % at one turn per second, 35 % at two, from the water simulation of the kit.

## What is simplified

- The water is at rest in each pocket, as in slow turning. At 2 turns per second a real pocket would slosh.
- The level in the basin stays the same. In the kit it sinks a little by calculation.
- The paths of single drops and of the white dots in the close-up are drawn. They show the direction, not a measured speed.
- The water lands in the bowl a little steeper than calculated, so that it does not run into the tower wall.
- The weight and push arrows have the true ratio (0.065 to 0.026 N) without friction. In a real pump friction makes the push larger.
- The violet ball keeps its place in the pocket. A real ball would touch the wall now and then.
- The clear front half of the screw in the close-up and the clear piece of the brook are only there to look inside.
- The stand in "too steep" is made up. The real kit is fixed at 35 degrees.
- The landscape with the big screw is a small model. Pump and power plant share it.

## Build it again

Needs the tools of `../lib` (see its README). In the folder `animations`:

```sh
python3 lib/render.py screw-pump/scene.py --out BUILD                     # 2700 frames
uv run lib/overlay.py screw-pump/strings.json BUILD                       # the videos, in BUILD/video/
```

For a quick look: `--percent 33 --frames 0-2699:3` and then `overlay.py ... --percent 33 --sheet 24`. The folder for the water shapes is `ANIM_CACHE`, by default in the temporary folder. `uv run simulate.py test.npz` prints the volumes beside the values of the kit check.

## Add a language

You need neither Blender nor a new render. Get `screw-pump.textless.mp4` from the [release](https://github.com/Andymulb/energie-experimente/releases/latest) and follow [Add a language](../lib/README.md#add-a-language). In short, in the folder `animations/lib`:

```sh
python3 translate.py export ../screw-pump/strings.json fr                       # writes the table screw-pump.fr.csv
python3 translate.py import ../screw-pump/strings.json fr screw-pump.fr.csv   # after you filled it in
uv run overlay.py ../screw-pump/strings.json screw-pump.textless.mp4 --lang fr
```
