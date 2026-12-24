# Tables for translators

One table per film with all texts in English and German and an empty column `xx` for a new language. How to fill it in is described in [How to help](../../CONTRIBUTING.md#translate-a-film-without-blender).

To put a filled table into a film, replace `xx` in its first line by the code of the language, for example `fr`. Save it as "CSV UTF-8". Then continue at step 3 of [Add a language](../lib/README.md#add-a-language).

After a change in a `strings.json` write the table again, in the folder `animations/lib`:

```sh
python3 translate.py export ../steam-boat/strings.json xx ../translate/steam-boat.csv
```
