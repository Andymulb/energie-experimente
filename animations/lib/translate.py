#!/usr/bin/env python3
"""Writes the texts of a film into a simple table for translators and reads the filled table back. Only the standard library is needed.

usage: python3 translate.py export FILM/strings.json fr [table.csv]        the table, default FILM.fr.csv in this folder
       python3 translate.py import FILM/strings.json fr table.csv          puts the new texts into strings.json and checks them

"fr" stands for the new language (a code of two or three letters, such as fr, it, pl, uk). The table opens in LibreOffice, Excel or Google Sheets, save it as CSV in UTF-8:
  id            name of the text, please leave it
  kind          title, caption (bottom of the picture), label (at a part), credits (last card) or note
  English, German
  fr            the empty column to fill in
  max length    the longest text that still fits and can be read in time, in letters with spaces
A | means: new line here. Labels have at most 2 lines of 28 letters, captions at most 2 lines of 48. Without a | the lines break by themselves, in labels they do not.
Export again at any time: texts that exist already in the new language are filled in. import changes nothing if a text is missing or breaks a rule."""
import csv, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from check_strings import CPS, EXTRA, LINE, LINES, check, normalize
NAMES = {"en": "English", "de": "German"}
LABEL, LABEL_LINES = 28, 2


def rows(d, path):
    """(id, kind, the object that holds one text per language, longest text) for every text of strings.json"""
    n = normalize(d, path); dur = n["duration"]; read = lambda a, b: int((b - a - EXTRA) * CPS + 1e-6)
    longest = lambda t: max((len(t[l].replace("\n", " ")) for l in ("en", "de") if t.get(l)), default=0)
    def pair(key, kind, c, a, b):
        """a card: title and subtitle share the reading time"""
        both = [(k, c[k]) for k in ("title", "subtitle") if k in c]; spare = read(a, b) - sum(longest(t) + 1 for _, t in both) + 1
        for k, t in both: yield (key if k == "title" else key + " subtitle" if key != "title" else "subtitle"), kind, t, min(longest(t) + max(spare, 0) // len(both), 60)
    if isinstance(d.get("title"), dict):
        c = n["cards"][0]; yield from pair("title", "title", {k: d[k] for k in ("title", "subtitle") if k in d}, c["start"], c["end"])
    for i, c in enumerate(d.get("cards", []), 1): yield from pair(f"card {i}", "title", c, c["start"], c["end"])
    for key, kind, size in (("captions", "caption", LINE * LINES), ("labels", "label", LABEL * LABEL_LINES)):
        for i, c in enumerate(d.get(key, []), 1): yield c.get("id") or f"{kind} {i}", kind, c["text"] if isinstance(c.get("text"), dict) else c, min(size, read(c["start"], c["end"]))
    if d.get("credits"): a, b = d.get("credits_time") or (dur - 3.5, dur); sub = d.get("credits_subtitle"); yield "credits", "credits", d["credits"], min(60, read(a, b + d.get("credits_hold", 0)) - (longest(sub) + 1 if sub else 0))
    if d.get("voice_note"): yield "voice_note", "note", d["voice_note"], min(LABEL, read(.6, 4.0))      # times as in overlay.py
    for k in ("title", "subtitle"):
        if isinstance(d.get("poster", {}).get(k), dict): yield f"poster {k}", "title", d["poster"][k], 60


def export(path, lang, out):
    d = json.load(open(path, encoding="utf-8")); show = lambda t: t.replace("\n", " | "); n = words = 0
    with open(out, "w", encoding="utf-8-sig", newline="") as f:           # the mark at the start makes Excel show umlauts
        w = csv.writer(f); w.writerow(["id", "kind", "English", "German", lang, "max length"])
        for key, kind, t, size in rows(d, path): w.writerow([key, kind, show(t.get("en", "")), show(t.get("de", "")), show(t.get(lang, "")), size]); n += 1; words += len(t.get("en", "").split())
    print(f"{out}: {n} texts, {words} English words")


def table(path, lang):
    """{(kind, id): text} from a filled table. Commas, semicolons and tabs are understood."""
    raw = open(path, "rb").read()
    try: text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    except UnicodeDecodeError: sys.exit(f"{path} is not saved in UTF-8, so letters would get lost. Open your table again and save it as 'CSV UTF-8' (Excel) or as CSV with the character set UTF-8 (LibreOffice). Nothing was changed")
    text = unicodedata.normalize("NFC", text); head = text.split("\n", 1)[0]; sep = max(",;\t", key=head.count); r = csv.reader(text.splitlines(True), delimiter=sep); names = [h.strip().lower() for h in next(r)]; new = lang.lower()
    if any(x not in names for x in ("id", "kind", new)): sys.exit(f"{path}: the first line must name the columns id, kind and {lang}, it has: {', '.join(names)}")
    i, k, l = (names.index(x) for x in ("id", "kind", new)); return {(row[k].strip(), row[i].strip()): row[l].strip() for row in r if len(row) > max(i, k, l) and row[i].strip()}


def read_back(path, lang, source):
    raw = open(path, encoding="utf-8").read(); d = json.loads(raw); got = table(source, lang); E = []
    for key, kind, t, size in list(rows(d, path)):
        x = got.pop((kind, key), None); x = re.sub(r"\s*\|\s*", "\n", " ".join(x.split())) if x else ""
        if not x: E.append(f"{key} ({kind}): the text is missing"); continue
        if (n := len(x.replace("\n", ""))) > size: E.append(f"{key} ({kind}): {n} letters, at most {size}: {x!r}")
        t[lang] = x
    E += [f"{k[1]} ({k[0]}): there is no such text in {os.path.basename(path)}" for k in got]
    if "credits_subtitle" in d: d["credits_subtitle"].setdefault(lang, d["credits_subtitle"]["en"])          # the credit line stays the same in every language
    if "languages" in d and lang not in d["languages"]: d["languages"].append(lang)
    more = [e for e in check(normalize(d, path))[0] if f" {lang}" in e or lang not in d.get("languages", [lang])] if not E else []
    for e in E + more: print("ERROR:", e)
    if E or more: sys.exit("Nothing was changed. Correct the table and import it again")
    indent = len(re.match(r"\{\n( *)", raw)[1]) if re.match(r"\{\n( *)", raw) else 2
    with open(path + ".part", "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps(d, ensure_ascii=False, indent=indent) + "\n")
    os.replace(path + ".part", path); print(f"{path}: {lang} is in. Now: uv run overlay.py {path} {d.get('id', 'FILM')}.textless.mp4 --lang {lang}")


def main():
    a = sys.argv[1:]
    if len(a) not in (3, 4) or a[0] not in ("export", "import") or a[0] == "import" and len(a) != 4: sys.exit(__doc__)
    if not re.fullmatch(r"[a-z]{2,3}(-[A-Za-z]{2,4})?", a[2]): sys.exit(f"{a[2]} is not a language code such as fr, it or uk")
    if a[2] in NAMES: sys.exit(f"{NAMES[a[2]]} is there already, change it right in strings.json")
    if a[0] == "export": export(a[1], a[2], a[3] if len(a) > 3 else f"{os.path.basename(os.path.dirname(os.path.abspath(a[1])))}.{a[2]}.csv")
    else: read_back(a[1], a[2], a[3])


if __name__ == "__main__": main()
