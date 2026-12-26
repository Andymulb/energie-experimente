# Explainer films

Five short films about the physics behind the 3D-printed kits, for children from about 9 years, parents and teachers. Each film is 95 seconds long, 90 seconds and 5 more for the credits (1920 x 1080, 30 frames per second), in English and German, with a spoken explanation or silent.

| Film | Question | Watch | Download in English | Auf Deutsch laden |
|---|---|---|---|---|
| [Steam engine](steam-engine/README.md) | How can breath run a steam engine? | [in English](https://www.energie-tacherting.de/en/experiments/steam-engine/), [auf Deutsch](https://www.energie-tacherting.de/experimente/dampfmaschine/) | [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-engine.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-engine.en.mp4) | [mit Stimme](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-engine.voice.de.mp4), [ohne Ton](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-engine.de.mp4) |
| [Tesla valve](tesla-valve/README.md) | Why is one valve so much slower when both are the same part? | [in English](https://www.energie-tacherting.de/en/experiments/tesla-valve/), [auf Deutsch](https://www.energie-tacherting.de/experimente/teslaventil/) | [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve.en.mp4) | [mit Stimme](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve.voice.de.mp4), [ohne Ton](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve.de.mp4) |
| [Steam boat](steam-boat/README.md) | Why does the boat move forward if the same water flows back in? | [in English](https://www.energie-tacherting.de/en/experiments/steam-boat/), [auf Deutsch](https://www.energie-tacherting.de/experimente/dampfboot/) | [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat.en.mp4) | [mit Stimme](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat.voice.de.mp4), [ohne Ton](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat.de.mp4) |
| [Screw pump](screw-pump/README.md) | Water flows downhill, so how does it climb up here? | [in English](https://www.energie-tacherting.de/en/experiments/archimedes-screw/), [auf Deutsch](https://www.energie-tacherting.de/experimente/archimedische-schraube/) | [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump.en.mp4) | [mit Stimme](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump.voice.de.mp4), [ohne Ton](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump.de.mp4) |
| [Water wheel](water-wheel/README.md) | Can a water wheel run its own pump? | [in English](https://www.energie-tacherting.de/en/experiments/water-wheel/), [auf Deutsch](https://www.energie-tacherting.de/experimente/wasserrad/) | [with voice](https://github.com/Andymulb/energie-experimente/releases/latest/download/water-wheel.voice.en.mp4), [silent](https://github.com/Andymulb/energie-experimente/releases/latest/download/water-wheel.en.mp4) | [mit Stimme](https://github.com/Andymulb/energie-experimente/releases/latest/download/water-wheel.voice.de.mp4), [ohne Ton](https://github.com/Andymulb/energie-experimente/releases/latest/download/water-wheel.de.mp4) |

## In the classroom

- Stop the film after the question at the start. Let the children guess first.
- The silent version works well if you want to explain it yourself.
- Every film ends with something to try. The kits belong to the films, but the films also work without a kit.
- All numbers in the films are calculated or estimated. Measure and compare.

## Help with another language

You can bring a film into your language without Blender and without knowing how to program. You fill in a table with about 30 to 40 short texts, and a script puts them into the film. The steps are in [Add a language](lib/README.md#add-a-language). If you only want to translate, take a ready table from [`translate/`](translate), fill it in and send it to us. We do the rest. How to send it is in [CONTRIBUTING.md](../CONTRIBUTING.md).

New languages get texts and subtitles at first, no voice.

## Files

The films are in the [release](https://github.com/Andymulb/energie-experimente/releases/latest). Each has about 35 to 50 MB:

- `<name>.voice.en.mp4` and `<name>.voice.de.mp4`: with voice and texts
- `<name>.voice.en.srt` and `<name>.voice.de.srt`: the spoken words as subtitles
- `<name>.en.mp4` and `<name>.de.mp4`: silent, with English or German texts
- `<name>.textless.mp4`: without texts, for other languages

In this folder, for each film:

| File | What it is |
|---|---|
| `README.md` | what is calculated, what is simplified, how to build the film again |
| `storyboard.md` | the plan: idea of every shot, numbers with sources, wrong explanations to avoid |
| `strings.json` | every text on the screen, in all languages |
| `narration.json` | the spoken text |
| `anchors.json` | the places of the labels in every frame |
| `scene.py` and others | the picture and its calculations, for Blender |
| `video/` | subtitles of the silent films (`<name>.en.srt`, to use with the textless film) and preview pictures (`<name>.poster.en.png`) |

The tools for all films are in [`lib/`](lib/README.md).

## The voice

- The voice is AI-generated.
- The films show "Voice: AI-generated" or "Stimme: KI-generiert" for the first seconds. Please also say so in the description when you publish a film.
- To change a sentence, edit `narration.json` and follow [Voice](lib/REFERENCE.md#voice). Use `overlay.py ... --voice` for the picture, so that the AI note is shown.

## Licence

Films, texts and pictures are under CC BY 4.0, the scripts under MIT, the font Inter under the SIL Open Font License, see [LICENSES.md](../LICENSES.md). Please name the source: Energiestammtisch Tacherting, https://www.energie-tacherting.de, CC BY 4.0.
