# Film: the Tesla valve

![Preview](video/tesla-valve.poster.en.png)

**Watch it:** [in English](https://www.energie-tacherting.de/en/experiments/tesla-valve/), [auf Deutsch](https://www.energie-tacherting.de/experimente/teslaventil/) | **Download:** [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve.en.mp4), [auf Deutsch](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve.voice.de.mp4) | [The kit: Tesla valve](../../teslaventil/README.md)

It shows why water runs through the printed valve faster one way than the other: fast water keeps going straight. In the easy direction that leads past the loops, in the hard direction into them.

| File | What it is |
|---|---|
| `storyboard.md` | the plan: idea, shots, numbers with sources, mistakes to avoid, check list |
| `strings.json` | every word, in all languages |
| `flow.py` | calculates the water, needed once before rendering |
| `scene.py` | the film, shot by shot |
| `parts.py` | building blocks: tracers, water, stream, stand, bowl, jug, stopwatch |

## Rebuild

Run in this folder. `DATA` and `BUILD` are folders outside the project, together they need about 6 GB. The tools are described in `../lib/REFERENCE.md`.

```sh
export ANIM_DATA=DATA                       # flow.py writes here, scene.py reads here
uv run flow.py all                          # about 15 minutes, ends with a check of the results
python3 ../lib/render.py scene.py --out BUILD
uv run ../lib/overlay.py strings.json BUILD
```

`uv run flow.py hard`, `easy`, `creep` and `shapes` do single parts, the first three may run side by side. `check` compares the results with the limits of the storyboard. For a quick look: `render.py ... --percent 30 --samples 16 --frames 0-2699:3`, then `overlay.py ... --percent 30 --sheet 24`.

A change in `parts.py` or in the data does not trigger the warning of `render.py` about old frames. Use `--force` after it.

## What comes from the kit, what is calculated

All numbers about the kit are calculated or estimated.

- **From the kit:** the valve comes from `teslaventil/stl/Teslaventil.stl`. The channel of the simulation, the water in the channel and the coloured engraving are cut from the same file.
- **Calculated flow:** 3D lattice Boltzmann simulation of two loops of an endless chain, 18 cells across the channel, the same drive and the same water both ways. The dots swim along in this simulation. Their colour is their speed, on one scale for the whole film: pale is slow, dark is fast (0.9 m/s). Creeping water is a second simulation.
- **Calculated times:** the level in the cups over time comes from the formula in `teslaventil/checks/valve.py`, mean of its two sets of losses: 4.24 s and 7.67 s from the line to the empty cup. The race and the stopwatches run in real time.

| Result of the simulation | easy | hard | creeping, both ways |
|---|---|---|---|
| share of the water in the loop | 3 to 4 % | 77 % | 33 % |
| Reynolds number | 1490 | 890 | below 0.01 |
| loss per loop K | 1.50 | 4.19 | |

The easy way is 1.67 times as fast here. The formula of the kit says 1.74 to 1.88 for the times.

## What is simplified

- The first loops of the kit see calmer water than the endless chain. At both ends of the channel, outside the ten loops, simple moving dots take over.
- Small eddies are modelled, not resolved.
- The dots come from the whole depth of the channel but are drawn in one flat layer. Dots close to floor and roof are left out, and in some shots a part of the others, so that single ones can be followed. Real water shows no dots.
- In the close shots the front of the valve is cut away. The flow is calculated with the window closed.
- In the first race both cups wait full at the line. Really the water already runs out while you pour. The end of the film shows it that way: pour above the line, start the watch when the level passes it.
- When the opened valve fills with water, and when a channel runs empty, the edge of the water is a straight line. That is drawn, not calculated.
- The free stream below the channel gets faster and thinner by formula. Really a part of the water will run down along the window.
- Words, arrows and lines of the engraving are drawn dark, as if coloured with a marker. The stand, bowls, jugs and stopwatches are not part of the kit. One valve is enough: measure, turn it round, measure again.
- Bubbles, hairs in the channel and drops that stay in the loops are missing.

## Add a language

You need neither Blender nor a new render. Get `tesla-valve.textless.mp4` from the [release](https://github.com/Andymulb/energie-experimente/releases/latest) and follow [Add a language](../lib/README.md#add-a-language). In short, in the folder `animations/lib`:

```sh
python3 translate.py export ../tesla-valve/strings.json fr                       # writes the table tesla-valve.fr.csv
python3 translate.py import ../tesla-valve/strings.json fr tesla-valve.fr.csv   # after you filled it in
uv run overlay.py ../tesla-valve/strings.json tesla-valve.textless.mp4 --lang fr
```

The words LEICHT (easy) and SCHWER (hard) are engraved in the part and stay in the picture. Explain them in your labels, as the English film does.
