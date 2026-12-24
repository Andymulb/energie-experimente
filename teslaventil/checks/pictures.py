# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "trimesh==4.8.3", "pillow==11.3.0", "scipy==1.16.3", "shapely==2.1.2", "networkx==3.5"]
# ///
"""Draws all pictures in img/ again from the design. The words under the four steps, in all languages, come from checks/captions.json.
usage: uv run checks/pictures.py        (needs SolidCraft; TOOLS points to the folder with the shared render.py if it is not beside the kit)"""
import json, math, os, pathlib, subprocess, sys, tempfile

import numpy as np, trimesh
from PIL import Image, ImageDraw, ImageFont
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import captions, find_apps

sys.dont_write_bytecode = True
KIT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(KIT))
import build as kit

IMG = KIT/"img"; TOOLS = pathlib.Path(os.environ.get("TOOLS") or next(p for p in (KIT.parent/"tools", KIT.parent/"tools") if (p/"render.py").exists()))
BOLD = find_apps.font(True)
CLEAR, WATER, PAPER = "#bcd9e2", "#1f5fd0", "#ffffff"


def render(out, parts, *args):
    r = subprocess.run([*find_apps.NICE, "uv", "run", "-q", str(TOOLS/"render.py"), str(out), *args, *[":".join(map(str, p)) for p in parts]], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-1500:])
    return Image.open(out).convert("RGB")


def water(tmp, top):
    """the water with SCHWER or LEICHT on top, exported from the design with the two boxes for the ends changed over"""
    cmds = kit.parameters(kit.PARAMS)+kit.valve(); h = "valve_l/2"
    for q in cmds:
        if top == "SCHWER" and q["params"].get("name") == "Water ends at the line": q["params"]["corner"][1] = f"-({h}-fill_y)-40 mm"
        if top == "SCHWER" and q["params"].get("name") == "Lower cup is empty": q["params"]["corner"][1] = "pat_l/2"
    kit.run(cmds, tmp/f"{top}.sc", quiet=True); out = tmp/f"water {top}.stl"
    subprocess.run([kit.SC, "exec", "--in", str(tmp/f"{top}.sc"), "file.export", json.dumps({"path": str(out), "bodies": [kit.WATER]})], check=True, capture_output=True)
    m = trimesh.load(out); m.apply_translation([0, 0, 0.15]); m.export(out)      # a little behind the window, otherwise the two faces lie in one plane and the picture shows speckles
    return out


def turned(path, out, axis=(0, 0, 1)):
    m = trimesh.load(path); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, axis)); m.export(out); return out


def main():
    IMG.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=KIT/"tmp" if (KIT/"tmp").exists() else None) as t:
        tmp = pathlib.Path(t); valve, probe = KIT/"stl/Teslaventil.stl", KIT/"stl/Fensterprobe.stl"
        easy, hard = water(tmp, "LEICHT"), water(tmp, "SCHWER"); print("water in cup and channel", *[f"{n}: {trimesh.load(p).volume/1000:.1f} ml" for n, p in (("LEICHT", easy), ("SCHWER", hard))])
        paper = trimesh.creation.box((21.8, 120, 0.2)); paper.apply_translation([0, 0, 7]); paper.export(tmp/"paper.stl"); paper = tmp/"paper.stl"
        # overview: from the window side with water, from the back, and the test strip
        S = 1100; full = [(valve, CLEAR, 0.38), (easy, WATER), (paper, PAPER)]
        a = render(tmp/"a.png", full, "--view", "bottom", "--size", str(S), "--plain", "--zoom", "1.0").crop((S//2-190, 0, S//2+190, S))
        b = render(tmp/"b.png", [(valve, CLEAR)], "--view=-62,38", "--size", str(S), "--plain", "--zoom", "1.12").crop((130, 0, S-130, S))
        c = render(tmp/"c.png", [(probe, CLEAR, 0.45)], "--view", "bottom", "--view=118,34", "--cols", "1", "--size", "550", "--plain")
        W = a.width+b.width+c.width+40; sheet = Image.new("RGB", (W, S+70), "white"); d = ImageDraw.Draw(sheet); f = ImageFont.truetype(BOLD, 30); x = 0
        for im, w in ((a, "Window side"), (b, "Back"), (c, "Test strip (Fensterprobe)")): sheet.paste(im, (x, 70)); d.text((x+14, 18), w, fill="black", font=f); x += im.width+20
        sheet.save(IMG/"overview.png")
        # sections
        cut = [(valve, CLEAR)]; one = lambda n, *q: render(tmp/f"{n}.png", cut, *q, "--plain")
        long = one("s1", "--cut", "x=1.0", "--size", "1500").crop((0, 560, 1500, 940)); flat = one("s2", "--cut", "z=2.2@top", "--size", "1500").rotate(-90, expand=True).crop((0, 560, 1500, 940))
        cupc = one("s3", "--cut", "y=100", "--size", "740", "--focus", "0,100,15,27").crop((0, 90, 740, 650)); mid = one("s4", "--cut", "y=10.5", "--size", "740", "--focus", "0,10,5,17").crop((0, 90, 740, 650))
        sheet = Image.new("RGB", (1500, 60+380+60+380+60+560), "white"); d = ImageDraw.Draw(sheet); y = 0
        for w, im in (("Cut lengthwise: window below, roof above", long), ("Cut through the channel, seen from the back", flat)): d.text((14, y+14), w, fill="black", font=f); sheet.paste(im, (0, y+60)); y += 440
        d.text((14, y+14), "Cup", fill="black", font=f); d.text((774, y+14), "Channel with its roof and two rails", fill="black", font=f); sheet.paste(cupc, (0, y+60)); sheet.paste(mid, (760, y+60)); sheet.save(IMG/"section.png")
        # parts
        render(IMG/"Teslaventil.png", [(valve, CLEAR)], *"--view=-60,40 --view=bottom --view=right --cut x=1 --cut z=2.2 --cut y=100 --cols 3 --size 760 --plain".split())
        render(IMG/"Fensterprobe.png", [(probe, CLEAR)], *"--view=118,34 --view=bottom --cut z=2.2 --cut x=0 --cols 4 --size 620 --plain".split())
        # steps of the experiment, seen from the window
        half = trimesh.intersections.slice_mesh_plane(trimesh.load(hard), [0, 1, 0], [0, -92, 0], cap=False); half.export(tmp/"half.stl")
        P, H = 520, 1000; sheet = Image.new("RGB", (4*P+60, H+200), "white")
        for i, (w, top) in enumerate(((hard, "SCHWER"), (tmp/"half.stl", "SCHWER"), (easy, "LEICHT"), (None, "LEICHT"))):
            parts = [(valve, CLEAR, 0.38), *([(w, WATER)] if w else []), (paper, PAPER)]
            if top == "SCHWER": parts = [(turned(p[0], tmp/f"t{i}{k}.stl"), *p[1:]) for k, p in enumerate(parts)]
            im = render(tmp/f"step{i}.png", parts, "--view", "bottom", "--size", str(H), "--plain").crop((H//2-P//2, 0, H//2+P//2, H)); x = i*(P+20); sheet.paste(im, (x, 0))
        sheet.save(IMG/"Versuch - Schritte.png"); captions.main(KIT)
    print("drawn:", ", ".join(sorted(f.name for f in IMG.glob("*.png"))))


if __name__ == "__main__": main()
