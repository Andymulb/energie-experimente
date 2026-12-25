# Film: how does the steam boat move?

![Preview](video/steam-boat.poster.en.png)

**Watch it:** [in English](https://www.energie-tacherting.de/en/experiments/steam-boat/), [auf Deutsch](https://www.energie-tacherting.de/experimente/dampfboot/) | **Download:** [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat.en.mp4), [auf Deutsch](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat.voice.de.mp4) | [The kit: steam boat](../../dampfboot/README.md)

**The film shows a boat with an open flame. If you build one, read the [safety rules](../../SAFETY.md#steam-boat) first.** Adults light it and stay beside it, only on the water and in the shade, with a fresh tea light and for at most 30 minutes.

**The idea:** The boat pushes water out and draws the same amount back in. Only the jet leaves the boat for good. Its push is what remains, so the boat moves forward.

| Time | What it shows |
|---|---|
| 0 to 7.5 s | The boat crosses the basin at its true speed. The lines are 100 mm apart |
| to 17.9 s | Slow motion at the stern: out as a jet, in from all around, and still forward |
| to 23.4 s | The flame boils the water in the coil |
| to 29.8 s | Steam needs room and drives the water out |
| to 40.7 s | The steam cools on the cooler tube, the pressure drops, the pressure outside pushes water back in |
| to 47.3 s | Out: the boat pushes the water, the water pushes the boat just as hard |
| to 60.3 s | In: the water first holds the boat back, then gives the same push back. Both cancel |
| to 66.0 s | Only the jet is left. The rings stay behind, the boat moves on |
| to 73.5 s | Push and drag become equal: steady speed |
| to 79.8 s | An experiment without fire: blow, then suck |
| to 90.0 s | Safety rules and credits |

## What is calculated, what is simplified

All numbers about the kit are calculated or estimated.

`storyboard.md` has every number with its source.

- **Calculated:** thrust (2.5 mN), final speed (12.3 cm/s), floating position, tube shape (from the files of the kit), jet and inflow (`sim_flow.py`, a simulation of the flow at one tube end), speeding up in the last part (push against drag).
- **Estimated:** about 11 pulses per second. Only the product of pulse rate and amount of water follows from the thrust.
- **Drawn as clean sine waves:** pressure and movement of the water. Real engines are less even.
- **Steam is white and heat is orange.** In reality you see neither.
- **Arrows** always mean a force. Two arrows in one shot have the same scale, arrows of different shots do not. The tug and the return push of the inflow are really 7 to 9 times larger than the push of the jet. A label says so.
- The speed of the boat goes up and down by about 8 % within a pulse. It never moves backward.
- The flow model knows no water surface. The jets are bent level so that they stay below it.
- The magnifying glass enlarges the end of the tube about 5 times. It shows a cut with the same simulated tracers, their tails show the speed.
- In real time the pulses are too fast to see, so the film shows a soft wake.
- The straw shows the shape of both flows. It is not the full reason why the boat moves. For that you need the momentum of the water in the tube, as in the part from 47 to 60 s.

## Rebuild it

```sh
cd animations
uv run steam-boat/prep_tube.py                      # only if the kit changes, writes tube.npz
uv run steam-boat/sim_flow.py DATA                  # about 1 minute, writes 3 files into the folder DATA
export STEAM_BOAT_DATA=DATA                         # absolute path, default is steam-boat-data in the temporary folder
python3 lib/render.py steam-boat/scene.py --out BUILD
uv run lib/overlay.py steam-boat/strings.json BUILD
```

`lib/REFERENCE.md` explains the options, for example small pictures for a quick look.

| File | What for |
|---|---|
| `storyboard.md` | shots, numbers, sources, check list |
| `scene.py` | the scene, one function per group of shots |
| `sim_flow.py`, `prep_tube.py`, `tube.npz` | the flow, the shape of the tube |
| `strings.json` | every word of the film |

## Add a language

You need neither Blender nor a new render. Get `steam-boat.textless.mp4` from the [release](https://github.com/Andymulb/energie-experimente/releases/latest) and follow [Add a language](../lib/README.md#add-a-language). In short, in the folder `animations/lib`:

```sh
python3 translate.py export ../steam-boat/strings.json fr                       # writes the table steam-boat.fr.csv
python3 translate.py import ../steam-boat/strings.json fr steam-boat.fr.csv   # after you filled it in
uv run overlay.py ../steam-boat/strings.json steam-boat.textless.mp4 --lang fr
```
