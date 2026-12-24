#!/usr/bin/env python3
"""Check the texts of one or more videos. Only the standard library is needed.

usage: python3 check_strings.py strings.json [more.json ...] [--quiet]

Errors: a missing language, a comma before "und", too little time to read (13 characters per second plus 1 second), overlapping captions or cards,
more than 2 lines or 48 characters per line, times outside the video, a script that overlay.py cannot draw. Warnings: numbers without a "source", umlauts written as ae, oe, ue.
Exit code 1 if there is an error. overlay.py runs the same check before it draws anything."""
import json, os, re, sys, unicodedata
CPS, EXTRA, LINE, LINES = 13.0, 1.0, 48, 2

def wrap(text, width=LINE):
    """Break a text into balanced lines. A line break in the text (\\n) is kept."""
    if "\n" in text: return [l.strip() for l in text.split("\n")]
    if len(text) <= width: return [text]
    w = text.split(); best = None
    for i in range(1, len(w)):
        a, b = " ".join(w[:i]), " ".join(w[i:]); cost = max(len(a), len(b)) + .35 * abs(len(a) - len(b)) - (6 if a[-1] in ".,:;?!" else 0) + (1000 if max(len(a), len(b)) > width else 0)
        if best is None or cost < best[0]: best = (cost, [a, b])
    return best[1] if best else [text]

def normalize(d, path=None):
    """One inner form for both ways of writing the file: {"en": .., "de": ..} directly in an entry or under "text", title and credits as own keys or as cards."""
    if not isinstance(d, dict): raise ValueError("the file must hold one object")
    d = json.loads(json.dumps(d)); T = d.get("title") if isinstance(d.get("title"), dict) else None
    if not d.get("languages") and T: d["languages"] = list(T)
    if not d.get("id") and path: d["id"] = os.path.basename(os.path.dirname(os.path.abspath(path)))
    L, dur = d.get("languages") or [], d.get("duration")
    for kind in ("captions", "labels"):
        for c in d.get(kind, []):
            if "text" not in c and any(l in c for l in L): c["text"] = {l: c.pop(l) for l in L if l in c}
    cards = d.setdefault("cards", []); num = isinstance(dur, (int, float))
    if T:
        first = min((c["start"] for c in d.get("captions", []) if isinstance(c.get("start"), (int, float))), default=7.2); a, b = d.get("title_time") or (0, first - .2)
        cards.insert(0, {"start": a, "end": b, "title": T, "style": d.get("title_style", "corner"), **({"subtitle": d["subtitle"]} if "subtitle" in d else {})})
    if d.get("credits") and num: a, b = d.get("credits_time") or (dur - 3.5, dur); cards.append({"start": a, "end": b, "title": d["credits"], "style": "credits", "hold": d.get("credits_hold", 0), **({"subtitle": d["credits_subtitle"]} if "credits_subtitle" in d else {})})
    if cards and num: d["poster"] = {"t": round(dur * .3, 2), "title": cards[0].get("title"), **({"subtitle": cards[0]["subtitle"]} if "subtitle" in cards[0] else {}), **(d.get("poster") or {})}
    return d

def undrawable(text):
    """overlay.py draws letter by letter. Vowel signs, joined letters and right-to-left scripts would come out wrong."""
    return [c for c in unicodedata.normalize("NFC", text) if unicodedata.category(c)[0] == "M" or unicodedata.bidirectional(c) in ("R", "AL")]

def need(text): return len(text.replace("\n", "")) / CPS + EXTRA

def items(d):
    """(kind, name, item, key of the text) of everything that is shown."""
    for i, c in enumerate(d.get("cards", [])):
        yield "card", f"card {i + 1} title", c, "title"
        if "subtitle" in c: yield "card", f"card {i + 1} subtitle", c, "subtitle"
    for i, c in enumerate(d.get("captions", [])): yield "caption", f"caption {i + 1}", c, "text"
    for i, c in enumerate(d.get("labels", [])): yield "label", f"label {i + 1} ({c.get('anchor', 'no anchor')})", c, "text"
    if "poster" in d: yield "poster", "poster title", d["poster"], "title"

def check(d):
    """Returns (errors, warnings) for the normalized content of a strings.json."""
    E, W = [], []; langs = d.get("languages") or []; dur = d.get("duration")
    if not langs: E.append("languages is missing or empty")
    if not d.get("id"): E.append("id is missing")
    if not isinstance(dur, (int, float)): E.append('duration is missing, add for example "duration": 90.0'); dur = float("inf")
    for kind, name, c, key in items(d):
        t = c.get(key)
        if not isinstance(t, dict): E.append(f"{name}: {key} must hold one text per language"); continue
        a, b = c.get("start"), c.get("end")
        if kind == "poster":
            if not 0 <= c.get("t", -1) < dur: E.append(f"poster: t is outside the video")
        elif not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or a >= b: E.append(f"{name}: start and end are missing or in the wrong order"); a = None
        elif a < 0 or b > dur + 1e-6: E.append(f"{name}: {a} to {b} s is outside the video (0 to {dur} s)")
        for l in langs:
            x = t.get(l)
            if not x or not x.strip(): E.append(f"{name}: language {l} is missing"); continue
            if bad := undrawable(x): E.append(f"{name} {l}: this script does not work yet (vowel signs, joined letters or right to left): {x!r}"); continue
            if l == "de" and re.search(r",\s+und\b", x, re.I): E.append(f"{name} de: comma before \"und\": {x!r}")
            if l == "de" and re.search(r"\b(fuer|ueber\w*|waerme|koennen|muessen|druecken|drueckt|stroem\w*|laeuft|groess\w*|schoen)\b", x, re.I): W.append(f"{name} de: write real umlauts: {x!r}")
            if kind in ("caption", "card") and a is not None:
                both = max(need(x), need(x + " " + c.get("subtitle", {}).get(l, ""))) if key == "title" and "subtitle" in c else need(x)
                if b - a + c.get("hold", 0) + 1e-6 < both: E.append(f"{name} {l}: {b - a + c.get('hold', 0):.1f} s is too short, {len(x)} characters need {both:.1f} s")
            if kind == "caption":
                ls = wrap(x)
                if len(ls) > LINES or max(map(len, ls)) > LINE: E.append(f"{name} {l}: more than {LINES} lines of {LINE} characters: {ls}")
            if kind == "label":
                if max(map(len, x.split("\n"))) > 28 or x.count("\n") > 1: E.append(f"{name} {l}: a label has at most 2 lines of 28 characters: {x!r}")
                if a is not None and b - a + 1e-6 < need(x): E.append(f"{name} {l}: {b - a:.1f} s is too short, needs {need(x):.1f} s")
            if re.search(r"\d", x) and not c.get("source") and c.get("style") != "credits": W.append(f"{name} {l}: number without \"source\": {x!r}")
        for l in set(t) - set(langs): W.append(f"{name}: text for {l}, but {l} is not in languages")
    for kind in ("captions", "cards"):
        c = sorted((c for c in d.get(kind, []) if isinstance(c.get("start"), (int, float)) and isinstance(c.get("end"), (int, float))), key=lambda c: c["start"])
        for p, q in zip(c, c[1:]):
            if q["start"] < p["end"] - 1e-6: E.append(f"{kind}: {p['start']} to {p['end']} s overlaps {q['start']} to {q['end']} s")
    return E, W

def main():
    files = [a for a in sys.argv[1:] if not a.startswith("-")]; bad = 0
    if not files: sys.exit(__doc__)
    for f in files:
        try: E, W = check(normalize(json.load(open(f, encoding="utf-8")), f))
        except (OSError, ValueError) as x: E, W = [f"cannot be read: {x}"], []
        bad += len(E)
        for e in E: print(f"{f}: ERROR {e}")
        for w in W:
            if "--quiet" not in sys.argv: print(f"{f}: warning {w}")
        print(f"{f}: {len(E)} errors, {len(W)} warnings")
    sys.exit(1 if bad else 0)
if __name__ == "__main__": main()
