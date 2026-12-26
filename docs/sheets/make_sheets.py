# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==11.3.0", "segno==1.6.6"]
# ///
"""Makes the A4 instruction sheets (PDF) for the five kits.

usage: uv run docs/sheets/make_sheets.py [--films <folder with the films without text>] [--pictures-only]

Needs: typst (0.13 or newer) and pdfinfo (poppler), with --films also ffmpeg. The words are in the .typ files, the common design is in common.typ.
Every sheet is written into the folder of its kit.
The pictures of the kits are cropped again every time.
--films   folder with <film>.textless.mp4 from the release. Without it the film pictures already in img/ are used again.
"""
import argparse
import pathlib
import subprocess

import segno
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ROOT, IMG = HERE.parents[1], HERE / "img"
SITE = "https://www.energie-tacherting.de/"
PAGES = {  # pages on the website, the last part is also the kit in the .typ files
    "de": ("experimente/", ("dampfmaschine", "teslaventil", "archimedische-schraube", "wasserrad", "dampfboot")),
    "en": ("en/experiments/", ("steam-engine", "tesla-valve", "archimedes-screw", "water-wheel", "steam-boat")),
}
SHEETS = [  # source, language, result, pages
    ("dampfmaschine", "de", "dampfmaschine-anleitung.pdf", 2),
    ("teslaventil", "de", "teslaventil-anleitung.pdf", 1),
    ("archimedische-schraube", "de", "archimedische-schraube-anleitung.pdf", 1),
    ("wasserrad", "de", "wasserrad-anleitung.pdf", 1),
    ("dampfboot", "de", "dampfboot-anleitung.pdf", 2),
    ("dampfmaschine", "en", "dampfmaschine-guide-en.pdf", 2),
    ("teslaventil", "en", "teslaventil-guide-en.pdf", 1),
    ("archimedische-schraube", "en", "archimedische-schraube-guide-en.pdf", 1),
    ("wasserrad", "en", "wasserrad-guide-en.pdf", 1),
    ("dampfboot", "en", "dampfboot-guide-en.pdf", 2),
]
# name: (film, second, box in the 1920 x 1080 frame)
FRAMES = {
    "tesla-hero": ("tesla-valve", 77, (395, 55, 1565, 879)),
    "tesla-easy": ("tesla-valve", 22, (590, 40, 1170, 1040)),
    "tesla-hard": ("tesla-valve", 38, (590, 40, 1170, 1040)),
    "screw-hero": ("screw-pump", 1, (260, 20, 1700, 1034)),
    "screw-run": ("screw-pump", 8, (300, 100, 1800, 1080)),
    "screw-cut": ("screw-pump", 24, (320, 20, 1440, 930)),
    "wheel-hero": ("water-wheel", 3, (820, 90, 1700, 1000)),
    "wheel-start": ("water-wheel", 3, (985, 130, 1695, 1025)),
}
# name: (file in the kits folder, box)
STEPS = "dampfboot/img/Schritte.png"
ENGINE = "dampfmaschine/img/schritte.png"  # six pictures of 800 x 700, 12 apart
ENGINE_BOXES = ((72, 55, 758, 665), (60, 28, 780, 668), (98, 47, 784, 657), (79, 50, 765, 660), (102, 38, 788, 648), (55, 36, 800, 698))
CROPS = {
    "engine-hero": ("dampfmaschine/img/overview.png", (290, 70, 1330, 1160)),
    **{f"engine-cut-{l}": (f"dampfmaschine/img/section{'' if l == 'de' else '.en'}.png", (50, 0, 1283, 697)) for l in ("de", "en")},
    **{f"engine-{i+1}": (ENGINE, (812 * (i % 3) + a, 712 * (i // 3) + b, 812 * (i % 3) + c, 712 * (i // 3) + d)) for i, (a, b, c, d) in enumerate(ENGINE_BOXES)},
    **{f"screw-{i+1}": ("archimedische-schraube/img/assembly.png", (x, 55, x + 660, 825)) for i, x in enumerate((135, 1035, 1935))},
    **{f"tesla-{i+1}": ("teslaventil/img/Versuch - Schritte.png", (540 * i + 130, 5, 540 * i + 390, 995)) for i in range(4)},
    "wheel-gauge": ("wasserkraftwerk/pruefstand/img/Passprobe.png", (25, 110, 505, 430)),
    "wheel-tower": ("wasserkraftwerk/pruefstand/img/section.png", (1235, 150, 1760, 915)),
    "wheel-tank": ("wasserkraftwerk/gesamt/img/overview.png", (1040, 1080, 1680, 1887)),
    "wheel-gears": ("wasserkraftwerk/gesamt/img/overview.png", (215, 1060, 795, 1790)),
    "wheel-child": ("wasserkraftwerk/wasserrad/img/overview.png", (1155, 1325, 2150, 2160)),
    "boat-hero": ("dampfboot/img/hero.png", (120, 110, 1420, 1000)),
    **{f"boat-{i+1}": (STEPS, (800 * (i % 3) + 8, 782 * (i // 3) + 2, 800 * (i % 3) + 792, 782 * (i // 3) + 556)) for i in range(6)},
    **{f"bend-{i+1}-{l}": (f"dampfboot/img/Biegehilfe - Schritte{'' if l == 'de' else '.en'}.png",
                          (1000 * (i % 2) + 4, 826 * (i // 2) + 20, 1000 * (i % 2) + 996, 826 * (i // 2) + 530)) for i in range(6) for l in ("de", "en")},
}


def save(im, name, width=1100):
    im = im.convert("RGB")
    im.thumbnail((width, 2000), Image.LANCZOS)
    im.save(IMG / f"{name}.jpg", quality=88, optimize=True)


def film_pictures(films):
    for name, (film, second, box) in FRAMES.items():
        tmp = IMG / "frame.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(second), "-i", films / f"{film}.textless.mp4", "-frames:v", "1", tmp], check=True)
        with Image.open(tmp) as im:
            save(im.crop(box), name)
        tmp.unlink()


def kit_pictures():
    for name, (file, box) in CROPS.items():
        with Image.open(ROOT / file) as im:
            if file == ENGINE:  # the sheet sets its own numbers, so cover the ones in the picture with the background beside them
                for x in range(0, im.width, 812):
                    for y in range(0, im.height, 712):
                        im.paste(im.crop((x + 110, y + 18, x + 200, y + 112)), (x + 20, y + 18))
            save(im.crop(box), name)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--films", type=pathlib.Path)
    p.add_argument("--pictures-only", action="store_true")
    a = p.parse_args()
    IMG.mkdir(parents=True, exist_ok=True)
    if a.films:
        film_pictures(a.films)
    kit_pictures()
    for folder, kits in PAGES.values():
        for kit in kits:
            segno.make(f"{SITE}{folder}{kit}/", error="m", micro=False).save(IMG / f"qr-{kit}.svg", border=2, dark="#003324", light="#ffffff")
    if a.pictures_only:
        return
    for source, lang, result, pages in SHEETS:
        out = ROOT / ("wasserkraftwerk" if source == "wasserrad" else source) / result
        subprocess.run(["typst", "compile", "--root", HERE, "--ignore-system-fonts", "--font-path", ROOT / "animations/lib/font", "--creation-timestamp", "1798070400",
                        "--input", f"lang={lang}", "--pdf-standard", "ua-1", HERE / f"{source}.typ", out], check=True)
        n = subprocess.run(["pdfinfo", out], check=True, capture_output=True, text=True).stdout
        n = int(next(l.split()[1] for l in n.splitlines() if l.startswith("Pages:")))
        print(f"{result}: {n} page(s), {out.stat().st_size / 1e6:.2f} MB")
        if n != pages:
            raise SystemExit(f"{result} should have {pages} page(s)")


if __name__ == "__main__":
    main()
