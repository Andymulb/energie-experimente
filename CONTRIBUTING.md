# How to help

Du kannst auch auf Deutsch schreiben.

You need no special knowledge for most of this. We are volunteers and read everything, but an answer can take two weeks. Please be friendly, and let adults write for children.

**No GitHub account?** Use the [contact page](https://www.energie-tacherting.de/kontakt/). The page is in German, but you can write in English. You cannot attach files there. Write to us first and we tell you where to send them.

## Print a kit and report

1. Read the [safety rules](SAFETY.md) and print plate 1 of a kit first.
2. Fill in the form [I printed it](https://github.com/Andymulb/energie-experimente/issues/new?template=i-printed-it.yml). Say what fits, what leaks and what you measured. Failed prints are useful too.
3. Photos help a lot. **Please send no photos with recognisable children.**

## Translate a film without Blender

1. Get the table of a film: [steam engine](animations/translate/steam-engine.csv), [screw pump](animations/translate/screw-pump.csv), [water wheel](animations/translate/water-wheel.csv), [steam boat](animations/translate/steam-boat.csv) or [Tesla valve](animations/translate/tesla-valve.csv). Use the download button on that page and open the file in LibreOffice, Excel or Google Sheets.
2. Write your language into the empty column `xx`. Keep each text within the number in `max length`, so that it fits and can be read in time. A `|` starts a new line. In Excel save the table as "CSV UTF-8" or as an Excel file (.xlsx). The plain "CSV" of Excel can lose letters.
3. Attach the table to the form [Translate a film](https://github.com/Andymulb/energie-experimente/issues/new?template=translate-a-film.yml).

We make the film from it and show it to you before it is published. New languages get texts and subtitles, but no voice yet. Scripts with vowel signs or joined letters, such as Hindi or Arabic, do not work in the films yet. Ask us first if you want to help with one of them. If you want to make the film yourself, you need only uv and ffmpeg, see [Add a language](animations/lib/README.md#add-a-language).

## Change a part

**In SolidCraft.** [SolidCraft](https://github.com/tangency-labs/solidcraft) is open source and free. We use version 0.68.

1. Change the `.sc` file and run `tools/update.py`, as described under [Change a part](README.md#change-a-part).
2. Print the changed part and check the fit.
3. Run `python3 tools/slim_sc.py`. It takes the cache out of the design, so that the file stays small.
4. Send a pull request with the `.sc`, STL and STEP files. Say what you changed, why, and how the print turned out. The `.3mf` file does not belong into git, we build it for the release.

**In another CAD program.** Change the STEP file of the part and attach it, packed as a zip, to the form [Mistake or idea](https://github.com/Andymulb/energie-experimente/issues/new?template=mistake-or-idea.yml). The `.sc` file stays the source, so we take good changes over into SolidCraft.

Every pull request is checked automatically: links, film texts, closed STL files and nothing private. For a larger change please ask first.

## Correct a mistake

A wrong number, a sentence that is hard to understand or a dead link: use the form [Mistake or idea](https://github.com/Andymulb/energie-experimente/issues/new?template=mistake-or-idea.yml) or send a pull request. For facts, please add a source. Write short, plain sentences.

## Licence of your contribution

What you send gets the same licences as the rest: CC BY 4.0, and MIT for `.py` and `.sh` files. Send only what you made yourself or what may be passed on under these licences. Please say so if AI made a large part of it.
