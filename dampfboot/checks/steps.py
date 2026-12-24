# /// script
# requires-python = "==3.13.*"
# dependencies = ["mitsuba==3.6.4", "numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "networkx==3.5", "rtree==1.4.1", "pillow==11.3.0"]
# ///
"""img/Schritte.png: six pictures for the table. The words below them, in all languages, come from checks/captions.json.   usage: uv run checks/steps.py [samples]"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw
from boat import KIT
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import captions

SPP = sys.argv[1] if len(sys.argv) > 1 else "160"; W, H, CAP = 800, 560, 222; tmp = tempfile.mkdtemp()
STEPS = [
    ("click in the tube", dict(PARTS="boat,tube", TUBE_UP="20", DRY="1", CAM="-150,190,150;42,0,30;36"), [((640, 165), (640, 250))]),
    ("stick on the felt", dict(PARTS="felt,light", FELT_UP="20", LIGHT_AT="0,0,30,0", DRY="1", CAM="235,130,120;86,0,24;25"), [((600, 440), (600, 340))]),
    ("put in the tea light", dict(PARTS="boat,tube,felt,light", LIGHT_AT="-38,0,22,-20", DRY="1", CAM="250,240,170;84,0,22;32"), [((610, 330), (500, 300))]),
    ("fill the tube", dict(PARTS="boat,tube,felt,light,syringe", CAM="-190,250,190;12,0,10;40"), []),
    ("light it", dict(PARTS="boat,tube,felt,light,flame", CAM="260,200,120;84,0,24;27"), []),
    ("off it goes", dict(PARTS="boat,tube,felt,light,flame", CAM="330,-330,190;84,0,10;33"), []),
]
sheet = Image.new("RGB", (3*W, 2*(H+CAP)), "white"); d = ImageDraw.Draw(sheet)
for i, (_, env, arrows) in enumerate(STEPS):
    png = f"{tmp}/{i}.png"; subprocess.run([sys.executable, str(KIT/"checks/pictures.py"), png, "detail", str(W), str(H), SPP], env={**os.environ, **env}, check=True, stdout=subprocess.DEVNULL)
    im = Image.open(png).convert("RGB").resize((2*W, 2*H)); a = ImageDraw.Draw(im)
    for (x0, y0), (x1, y1) in arrows:                                                    # red arrow, drawn twice as large and scaled down
        L = ((x1-x0)**2+(y1-y0)**2)**.5; u, v = (x1-x0)/L, (y1-y0)/L; pt = lambda s, t: (2*(x0+u*s-v*t), 2*(y0+v*s+u*t)); a.polygon([pt(0, -7), pt(L-26, -7), pt(L-26, -19), pt(L, 0), pt(L-26, 19), pt(L-26, 7), pt(0, 7)], fill="#c8201c", outline="white", width=4)
    x, y = i % 3*W, i//3*(H+CAP); sheet.paste(im.resize((W, H), Image.LANCZOS), (x, y))
for k in (1, 2): d.line([(k*W, 0), (k*W, sheet.height)], fill="white", width=8)
(KIT/"img").mkdir(exist_ok=True); sheet.save(KIT/"img/Schritte.png"); print("img/Schritte.png", sheet.size); captions.main(KIT)
