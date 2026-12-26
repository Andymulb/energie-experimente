# Film: how can breath run a steam engine?

![Preview](video/steam-engine.poster.en.png)

**Watch it:** [in English](https://www.energie-tacherting.de/en/experiments/steam-engine/), [auf Deutsch](https://www.energie-tacherting.de/experimente/dampfmaschine/) | **Download:** [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-engine.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-engine.en.mp4), [auf Deutsch](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-engine.voice.de.mp4) | [The kit: steam engine](../../dampfmaschine/README.md)

**The engine in this film runs on breath only.** Never connect steam, compressed air or a pump. Every child uses its own mouthpiece. For the experiment with the bag every child uses its own straw. Never pull the bag over the head. Read the [safety rules](../../SAFETY.md#steam-engine) first.

**The idea:** Your breath always flows in the same direction. A slider sends it first above the piston, then below it. The engine moves this slider itself. A crank turns the up and down into rotation, and a heavy wheel carries it over the two points where the air cannot help.

| Time | What it shows |
|---|---|
| 0 to 8.6 s | Someone blows, the wheel turns, used air leaves through the chimney |
| to 17.8 s | The engine opens. The air flows one way, the piston goes up and down |
| to 30.3 s | Slow motion: air above the piston pushes it down, air below pushes it up |
| to 36.7 s | The used air leaves through the chimney |
| to 43.1 s | The slider sends the air up or down |
| to 50.0 s | A second crank on the same shaft moves the slider |
| to 55.3 s | The big crank turns the up and down into rotation |
| to 66.8 s | At the very top and bottom the air cannot turn the wheel. The heavy wheel carries on |
| to 74.4 s | 1 cm³ of water and the same water as steam, in the right proportion |
| to 81.2 s | An experiment without a printer: breath lifts a book |
| to 90.0 s | One mouthpiece each, only breath, credits |

## What is calculated, what is simplified

All numbers about the kit are calculated. `storyboard.md` has every number with its source.

- **From the files of the kit:** the shape of every part, the way of the piston, the slider and both cranks.
- **Calculated:** the paths of the air in the cut (`sim_air.py`). It is a calm flow without friction, compression or whirls, in one flat cut through the middle. Real air swirls.
- **Drawn, not calculated:** the breath in front of the closed engine and the used air above the chimney. Only the amount of used air follows the piston.
- **Slow motion:** one stroke takes 6.3 seconds up to 50 s in the film, after that about 2 seconds. A label marks these shots.
- **Film paused:** from 57.0 to 61.6 s the film stands still with the piston at the top. In reality the wheel runs through this point. If it really stops there, it needs a push.
- **The start:** in the film the wheel starts by breath alone. Give the real wheel a small push first, counterclockwise seen from the wheel side.
- **The way to the chimney** lies behind the cut. The grey dots disappear at the slider and come out again at the chimney.
- **How fast the real engine turns is not known.** The film shows about 1.4 turns per second at the start and a little less at the end.
- **Blue** is fresh air, **grey** is used air. In reality you see neither.
- **Arrows** always mean a force. Their length has no scale.
- At the very top and bottom the slider closes both ways for a moment. The film shows this, but does not explain it.
- Steam is invisible too. The white dots only show that the water has spread out.
- The book lifts more evenly than a real one.

## Rebuild it

```sh
cd animations
# only if the kit changes, needs SolidCraft: write the parts in their places into FOLDER, then pack them into engine.npz
uv run --with numpy python3 -c "import sys; sys.path.insert(0, '../dampfmaschine/checks'); import engine; engine.placed('FOLDER')"
uv run steam-engine/prep_parts.py FOLDER
uv run steam-engine/sim_air.py DATA                 # less than 1 minute, writes air.npz into the folder DATA
export STEAM_ENGINE_DATA=DATA                       # absolute path, default is steam-engine-data in the temporary folder
python3 lib/render.py steam-engine/scene.py --out BUILD
uv run lib/overlay.py steam-engine/strings.json BUILD
```

`lib/REFERENCE.md` explains the options, for example small pictures for a quick look.

| File | What for |
|---|---|
| `storyboard.md` | shots, numbers, sources, check list |
| `scene.py` | the scene, one function per group of shots |
| `motion.py` | the clock and the movement of piston, slider and cranks |
| `sim_air.py`, `prep_parts.py`, `engine.npz` | the air, the shapes of the parts |
| `strings.json` | every word of the film |
| `narration.json` | the spoken text with its times |
| `anchors.json` | places of the labels, needed for translations |
| `video/` | subtitles and preview pictures |

## Add a language

You need neither Blender nor a new render. Get `steam-engine.textless.mp4` from the [release](https://github.com/Andymulb/energie-experimente/releases/latest) and follow [Add a language](../lib/README.md#add-a-language). In short, in the folder `animations/lib`:

```sh
python3 translate.py export ../steam-engine/strings.json fr                       # writes the table steam-engine.fr.csv
python3 translate.py import ../steam-engine/strings.json fr steam-engine.fr.csv   # after you filled it in
uv run overlay.py ../steam-engine/strings.json steam-engine.textless.mp4 --lang fr
```
