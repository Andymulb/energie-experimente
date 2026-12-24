#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Writes the captions under the step pictures of a kit, in every language of its checks/captions.json. The drawings stay as they are.

usage: uv run tools/captions.py dampfboot            all languages
       uv run tools/captions.py dampfboot en         one language

The German picture is the source of the drawings, so it must exist. "NAME.png" is German, "NAME.en.png" English and so on.
To add a language, write its code beside every "en" in checks/captions.json. The letters get smaller by themselves if a text is long."""
import json
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

import find_apps

ROOT = pathlib.Path(__file__).resolve().parents[1]


def lines(draw, words, font, width):
    rows, row = [], ""
    for w in words.split():
        if row and draw.textlength(f"{row} {w}", font=font) > width:
            rows.append(row)
            row = w
        else:
            row = f"{row} {w}".strip()
    return rows + [row]


def write(kit, name, spec, lang):
    source = kit / "img" / f"{name}.png"
    im = Image.open(source).convert("RGB")
    d = ImageDraw.Draw(im)
    (w, h), (dx, dy), cols, pad, edge = spec["picture"], spec["step"], spec["columns"], spec["pad"], spec.get("edge", 0)
    title = ImageFont.truetype(find_apps.font(True), spec["title"])
    room = dy - h - edge - pad // 2 - round(1.3 * spec["title"])
    for size in range(spec["text"], 15, -1):  # the largest letters that fit under every picture of this sheet
        font = ImageFont.truetype(find_apps.font(), size)
        wrapped = [lines(d, s[lang][1], font, w - 2 * pad) for s in spec["steps"]]
        if max(map(len, wrapped)) * 1.27 * size <= room:
            break
    else:
        raise SystemExit(f"{name}, {lang}: a caption is too long")
    for i, (s, rows) in enumerate(zip(spec["steps"], wrapped)):
        x, y = i % cols * dx + spec.get("left", 0), i // cols * dy + h
        d.rectangle([x, y, x + w - edge - 1, y + dy - h - edge - 1], fill="white")
        head = f"{i + 1}  {s[lang][0]}"
        if d.textlength(head, font=title) > w - 2 * pad:
            raise SystemExit(f"{name}, {lang}: the title {s[lang][0]!r} is too long")
        d.text((x + pad, y + pad // 2), head, font=title, fill="#1d3b4a")
        for k, row in enumerate(rows):
            d.text((x + pad, y + pad // 2 + round(1.3 * spec["title"] + k * 1.27 * size)), row, font=font, fill="#222222")
    for label in spec.get("labels", []):  # names inside a drawing: the new box covers the old one
        x0, y0, x1, y1 = label["box"]
        font = ImageFont.truetype(find_apps.font(True), spec["label"])
        wide, mid = max(x1 - x0, round(d.textlength(label[lang], font=font)) + 14), (x0 + x1) / 2
        d.rectangle([round(mid - wide / 2), y0, round(mid + wide / 2), y1], fill="white", outline="black", width=2)
        d.text((mid, (y0 + y1) / 2), label[lang], font=font, fill="black", anchor="mm")
    out = source if lang == "de" else source.with_name(f"{name}.{lang}.png")
    im.save(out, optimize=True)
    print(f"{out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}: {size} px letters")


def main(kit, only=None):
    kit = pathlib.Path(kit)
    kit = kit if (kit / "checks/captions.json").is_file() else ROOT / kit
    for name, spec in json.loads((kit / "checks/captions.json").read_text(encoding="utf-8")).items():
        for lang in [only] if only else sorted(set(spec["steps"][0])):
            write(kit, name, spec, lang)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    main(*sys.argv[1:])
