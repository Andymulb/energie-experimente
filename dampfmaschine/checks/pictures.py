# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "pillow==11.3.0"]
# ///
"""Draws the pictures in img/ again from the design: overview.png, section.png (German words), section.en.png and schritte.png (six steps with numbers, no words).
usage: uv run checks/pictures.py        (under a minute if no other Blender is running, needs SolidCraft and Blender 4.4)
The scene is in scene.py, the words in labels.json."""
import json, os, pathlib, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import engine as E, find_apps

IMG = HERE.parent/"img"; LANGUAGES = {"de": "section.png", "en": "section.en.png"}
PERCENT = 150; K = PERCENT/100                                      # frames of 2880 x 1620
INK, FRESH, USED = "#1d3b4a", "#0b6fd6", "#5d6f7c"                  # blue and grey as in the film
RIGHT = {"chimney": 110, "cylinder": 330, "piston": 215, "conrod": 830, "wheel": 990}; LEFT = {"slider": 560, "rod": 800, "crank": 960, "mouthpiece": 250}            # height of the labels in section.png


def smooth(points, n=24):
    """even curve through the points (Catmull-Rom)"""
    p = np.vstack([2*points[0]-points[1], points, 2*points[-1]-points[-2]]); out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        u = np.linspace(0, 1, n, endpoint=False)[:, None]; out.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3))
    return np.vstack([*out, points[-1:]])


def arrow(d, points, colour, width, tip=True):
    q = smooth(points, 80); end = q[-1]; head = 2.6*width                          # dots close together give a smooth edge
    left = np.r_[np.linalg.norm(np.diff(q, axis=0), axis=1)[::-1].cumsum()[::-1], 0]; body = q[left >= (head*.8 if tip else 0)]
    u = end-body[-1]; u /= max(np.linalg.norm(u), 1e-9); v = np.array([-u[1], u[0]])
    for more, c in ((width*.35, "white"), (0, colour)):                               # white rim below, colour above
        for p in body: d.ellipse([*(p-width/2-more), *(p+width/2+more)], fill=c)
        if tip: d.polygon([tuple(end+1.7*more*u), tuple(end-(head+more)*u+(head*.62+1.6*more)*v), tuple(end-(head+more)*u-(head*.62+1.6*more)*v)], fill=c)


def section(frame, anchors, lang, words):
    side = 1620; x0 = (frame.width-side)//2; S = 2; im = frame.crop((x0, 0, x0+side, side)).resize((side*S, side*S), Image.LANCZOS); d = ImageDraw.Draw(im)       # drawn twice as big, then made smaller
    at = lambda name: np.array([(anchors[name]["x"][1]*K-x0)*S, anchors[name]["y"][1]*K*S]); font = ImageFont.truetype(find_apps.font(True), 44*S)
    for group, colour, tip in (("fresh", FRESH, True), ("used", USED, True), ("out", USED, True)):
        arrow(d, np.array([at(n) for n in sorted((n for n in anchors if n.startswith(group+" ")), key=lambda n: int(n.split()[1]))]), colour, 11*S, tip)
    def label(text, x, y, target, colour=INK, right=False):
        w = d.textlength(text, font=font); a = x-w if right else x; start = (a+w+14*S if right else a-14*S, y)
        if target is not None:
            for wide, c in ((9*S, "white"), (4*S, colour)): d.line([start, tuple(target)], fill=c, width=wide)
            for r, c in ((11*S, "white"), (8*S, colour)): d.ellipse([target[0]-r, target[1]-r, target[0]+r, target[1]+r], fill=c)
        d.text((a, y), text, font=font, fill=colour, anchor="lm")
    for name, y in RIGHT.items(): label(words[name][lang], 1190*S, y*S*side/1500, at(name))
    for name, y in LEFT.items(): label(words[name][lang], 430*S, y*S*side/1500, at(name), right=True)
    p = at("fresh 0"); label(words["fresh"][lang], p[0]-30*S, p[1], None, FRESH, True); p = at("out 1"); label(words["used"][lang], p[0]-40*S, p[1]+20*S, None, USED, True)
    im.resize((1500, 1500), Image.LANCZOS).save(IMG/LANGUAGES[lang], optimize=True)


def steps(frames):
    w, h, gap = 800, 700, 12; sheet = Image.new("RGB", (3*w+2*gap, 2*h+gap), "white"); d = ImageDraw.Draw(sheet); font = ImageFont.truetype(find_apps.font(True), 54)
    for i, f in enumerate(frames):
        cut = round(f.height*w/h); x, y = i % 3*(w+gap), i//3*(h+gap); sheet.paste(f.crop(((f.width-cut)//2, 0, (f.width+cut)//2, f.height)).resize((w, h), Image.LANCZOS), (x, y))
        d.ellipse([x+24, y+24, x+104, y+104], fill=INK); d.text((x+64, y+64), str(i+1), font=font, fill="white", anchor="mm")
    sheet.save(IMG/"schritte.png", optimize=True)


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["ENGINE_PARTS"] = str(E.placed(pathlib.Path(tmp)/"parts"))
        subprocess.run([sys.executable, str(HERE.parents[1]/"animations/lib/render.py"), str(HERE/"scene.py"), "--out", tmp, "--percent", str(PERCENT)], check=True)
        frames = [Image.open(f"{tmp}/frames{PERCENT}/f_{i:05d}.png").convert("RGB") for i in range(8)]; anchors = json.loads(pathlib.Path(tmp, "anchors.json").read_text())["anchors"]
    f = frames[0]; w = f.height*4//3; f.crop(((f.width-w)//2, 0, (f.width+w)//2, f.height)).resize((1600, 1200), Image.LANCZOS).save(IMG/"overview.png", optimize=True)
    for lang in LANGUAGES: section(frames[1], anchors, lang, json.loads((HERE/"labels.json").read_text(encoding="utf-8"))["section"])
    steps(frames[2:]); print("img/:", *sorted(p.name for p in IMG.glob("*.png")))
