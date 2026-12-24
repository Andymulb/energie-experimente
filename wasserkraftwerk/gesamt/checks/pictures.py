"""pictures of ../img from the design itself, drawn by SolidCraft without its window. run: uv run --no-project --python 3.13 --with pillow python pictures.py"""
import json, pathlib, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
H = pathlib.Path(__file__).resolve().parent; SC = find_apps.solidcraft(); D = H.parent/"Wasserkraftwerk.sc"; O = H.parent/"img"; O.mkdir(exist_ok=True)
font = next((ImageFont.truetype(p, 26) for p in (find_apps.font(),) if pathlib.Path(p).exists()), ImageFont.load_default())
views = json.loads(subprocess.run([SC, "exec", "--in", str(D), "view.list", "{}"], capture_output=True, text=True, check=True).stdout)["views"]; N = 900; S = Image.new("RGB", (2*N, 2*(N+44)), "white"); d = ImageDraw.Draw(S)
with tempfile.TemporaryDirectory() as t:
    for k, v in enumerate(views):
        c = {q: v[q] for q in ("target", "yaw", "pitch", "distance")}; f = f"{t}/{k}.png"; subprocess.run([SC, "snapshot", "--in", str(D), "--out", f, "--width", str(N), "--height", str(N), "--no-grid", "--no-axes", "--camera", json.dumps(c)], check=True, capture_output=True); x, y = k % 2*N, k//2*(N+44); S.paste(Image.open(f).convert("RGB"), (x, y+44)); d.text((x+12, y+8), v["name"], fill="#222222", font=font)
S.save(O/"overview.png"); cam = {"target": [14, 100, 100], "yaw": 2.72, "pitch": .5, "distance": 235}
subprocess.run([SC, "exec", "--in", str(D), "motion.export_animation", json.dumps({"study": "Wheel turns once", "path": str(O/"wheel-turns.gif"), "samples": 151, "width": 520, "height": 450, "fps": 20, "grid": False, "axes": False, "camera": cam})], check=True, capture_output=True); print(*[f"{p.name} {p.stat().st_size/1e6:.1f} MB" for p in sorted(O.iterdir())])
