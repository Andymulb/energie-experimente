# Tools for the explainer films

Two things you can do here:

- **Bring a film into your language.** You need no Blender, see [Add a language](#add-a-language).
- **Make or change a film.** You need Blender, see [REFERENCE.md](REFERENCE.md).

A scene script draws the picture, without any text. A strings file holds every word, in all languages. The overlay puts both together. So all languages share one render.

| File | What it does |
|---|---|
| `blender_common.py` | toolbox for scene scripts: light, materials, STL parts, cutaways, water, points, arrows, camera, anchors |
| `render.py` | renders a scene script to PNG frames, can be stopped and continued |
| `overlay.py` | draws title, captions and labels, writes the MP4, SRT and poster files |
| `check_strings.py` | checks the texts |
| `translate.py` | writes the texts into a table for translators and reads it back, see [Add a language](#add-a-language) |
| `voice.py` | gives a finished film a spoken explanation, see [Voice](REFERENCE.md#voice) |
| `font/` | the font Inter with its licence |
| `_run.py` | the part of `render.py` that runs inside Blender |
| `demo/` | `demo.py` with `strings.json` uses every feature, `materials.py` shows all materials |

**What you need:** for a new language Python 3, [uv](https://docs.astral.sh/uv/) and [ffmpeg](https://ffmpeg.org/) with x264. To render the pictures also [Blender 4.4](https://www.blender.org/download/releases/4-4/). Everything was made on a Mac, Windows and Linux are not tested. `python3 tools/find_apps.py` in the main folder shows what was found. Other places: set `BLENDER` and `ANIM_FONT`. The STL cache lies in the temporary folder, or in `ANIM_CACHE`.

## Add a language

This example brings the film about the Tesla valve into French (`fr`). For another film use `steam-engine`, `steam-boat`, `screw-pump` or `water-wheel`, for another language its code of two or three letters, such as `it`, `pl` or `uk`.

If you only want to translate, take a ready table from [`../translate/`](../translate), fill it in and send it to us, see [CONTRIBUTING.md](../../CONTRIBUTING.md). To make the film yourself, follow these steps.

1. Download this repository (green button "Code", then "Download ZIP", about 120 MB) and open a terminal in the folder `animations/lib`.
2. Write the table:

   ```sh
   python3 translate.py export ../tesla-valve/strings.json fr
   ```

   This makes `tesla-valve.fr.csv` with the English and German texts, an empty column for French and the maximum length of each text.
3. Open the table in LibreOffice, Excel or Google Sheets, fill in the empty column and save it as CSV again. In Excel choose "CSV UTF-8", the plain "CSV" can lose letters. Leave the column `id` as it is. A `|` starts a new line. A label has at most 2 lines of 28 letters, a caption at most 2 lines of 48.
4. Read the table back:

   ```sh
   python3 translate.py import ../tesla-valve/strings.json fr tesla-valve.fr.csv
   ```

   This checks the texts and puts them into `strings.json`. If a text is missing or too long, it says which one and changes nothing.
5. Get [`tesla-valve.textless.mp4`](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve.textless.mp4), the film without texts (about 50 MB, the others about 40 MB), from the release and put it into this folder. For the other films only the name changes.
6. Look at an overview of the film with your texts:

   ```sh
   uv run overlay.py ../tesla-valve/strings.json tesla-valve.textless.mp4 --lang fr --sheet 12
   ```

7. Make the film. The same command without `--sheet 12` writes the film, the subtitles and the poster into `../tesla-valve/build/video/`.
8. Watch the whole film once. Best ask somebody else who speaks the language too. Then attach the changed `strings.json`, packed as a zip, to the form [Translate a film](https://github.com/Andymulb/energie-experimente/issues/new?template=translate-a-film.yml), or send a pull request.

The places of the labels come from `anchors.json` beside `strings.json`, you do not have to touch it.

**Good to know**

- Translate the meaning, not word by word. The storyboard of each film lists wrong explanations to avoid.
- Inter covers Latin, Greek and Cyrillic. For another script set `ANIM_FONT` to a font that has its letters.
- The letters are drawn one by one. So scripts with vowel signs or joined letters (such as Hindi, Bengali, Thai or Arabic) and scripts from right to left do not work yet. The import and the film script stop and say so.
- `voice.py` speaks only English and German so far. A new language gets texts and subtitles.

## Font

The texts use Inter, licensed under the SIL Open Font License 1.1 (rsms.me/inter). The font and the text of its licence are in `font/`. `overlay.py` uses it by itself.
