# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "pyvista==0.46.3", "pillow==11.3.0"]
# ///
"""Contact sheet of shaded views and cutaways.
usage: render.py OUT.png --view iso --view front --cut x=0 --cut z=12.5,flip [--size 700] [--cols 3] [--zoom 1.0] [--plain] PART[:color[:opacity]] ...
views: iso, iso2 (from behind), under, front(-y), back, left, right, top, bottom, or az,el in degrees. A --cut view is seen along the cut normal, or add @VIEW (z=5@iso). --plain leaves out the names of the views."""
import sys, argparse, math
import numpy as np, pyvista as pv
from PIL import Image, ImageDraw
pv.OFF_SCREEN = True
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("parts", nargs="+")
ap.add_argument("--view", action="append", default=[]); ap.add_argument("--cut", action="append", default=[])
ap.add_argument("--size", type=int, default=700); ap.add_argument("--cols", type=int, default=3); ap.add_argument("--zoom", type=float, default=1.0)
ap.add_argument("--focus", default=""); ap.add_argument("--noedges", action="store_true"); ap.add_argument("--plain", action="store_true"); a = ap.parse_args()
COL = ["#8fb8a8", "#d9a441", "#7d9bd1", "#c97b63", "#a58bc4", "#b9b9b9", "#6fae5f", "#d47fa6"]
V = dict(iso=(-45, 30), iso2=(135, 30), under=(-45, -35), front=(-90, 0), back=(90, 0), left=(180, 0), right=(0, 0), top=(-90, 89.99), bottom=(-90, -89.99))
parts = []
for i, p in enumerate(a.parts):
    t = p.split(":"); m = pv.read(t[0]).clean()
    parts.append((m, t[1] if len(t) > 1 and t[1] else COL[i % len(COL)], float(t[2]) if len(t) > 2 else 1.0))
b = np.array([m.bounds for m, _, _ in parts]); lo, hi = b[:, ::2].min(0), b[:, 1::2].max(0); c = (lo+hi)/2; R = np.linalg.norm(hi-lo)/2
if a.focus: f = [float(x) for x in a.focus.split(",")]; c = np.array(f[:3]); R = f[3]
def cam(pl, name):
    az, el = V[name] if name in V else map(float, name.split(","))
    az, el = math.radians(az), math.radians(el); d = np.array([math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)])
    up = (0, 0, 1) if abs(d[2]) < .999 else (0, 1, 0)
    pl.camera.position = c + d*R*6; pl.camera.focal_point = c; pl.camera.up = up; pl.camera.parallel_projection = True; pl.camera.parallel_scale = R*1.03/a.zoom; pl.reset_camera_clipping_range()
def draw(cut=None, view="iso"):
    pl = pv.Plotter(off_screen=True, window_size=(a.size, a.size)); pl.set_background("#eef1f3")
    for m, col, op in parts:
        if cut:
            ax, val, flip = cut; n = np.zeros(3); n[ax] = 1; o = np.zeros(3); o[ax] = val
            lo_, hi_ = m.bounds[2*ax], m.bounds[2*ax+1]
            half = m.clip(normal=n if not flip else -n, origin=o) if lo_ < val < hi_ else (m if ((hi_ <= val) != flip) else None)
            if half is None or half.n_points == 0: continue
            pl.add_mesh(half, color=col, opacity=op, smooth_shading=False, ambient=.25, diffuse=.75, specular=.1)
            if lo_ < val < hi_:
                s = m.slice(normal=n, origin=o)
                if s.n_points:
                    try:
                        poly = s.strip(max_length=100000); face = cap(poly, ax, val)
                        if face is not None: pl.add_mesh(face, color="#e4572e" if len(parts) == 1 else col, ambient=.75, diffuse=.25)
                    except Exception as e: print("cap:", e)
                    pl.add_mesh(s, color="black", line_width=1.6)
        else: pl.add_mesh(m, color=col, opacity=op, smooth_shading=False, ambient=.25, diffuse=.75, specular=.15)
        if not a.noedges:
            src = half if cut else m
            e = src.extract_surface().extract_feature_edges(feature_angle=28, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
            if e.n_points: pl.add_mesh(e, color="#222222", line_width=1.0, opacity=min(1, op+.1))
    cam(pl, view); im = Image.fromarray(pl.screenshot(return_img=True)); pl.close(); return im
def cap(poly, ax, val):
    """Even-odd filled cross-section."""
    import vtk
    from vtk import vtkContourTriangulator
    t = vtkContourTriangulator(); t.SetInputData(poly); t.Update(); o = pv.wrap(t.GetOutput()); return o if o.n_cells else None
tiles = []
for v in (a.view or ([] if a.cut else ["iso", "iso2", "under", "front", "right", "top"])): tiles.append((v, draw(None, v)))
for s in a.cut:
    spec, _, view = s.partition("@"); spec, *fl = spec.split(","); ax, val = spec.split("="); ax = "xyz".index(ax); flip = "flip" in fl
    view = view or {0: ("right", "left"), 1: ("back", "front"), 2: ("top", "bottom")}[ax][flip]
    tiles.append((f"cut {s}", draw((ax, float(val), flip), view)))
cols = min(a.cols, len(tiles)); rows = math.ceil(len(tiles)/cols); W = a.size; T = 0 if a.plain else 22                      # strip with the name of the view above every picture
sh = Image.new("RGB", (W*cols, (W+T)*rows), "white"); d = ImageDraw.Draw(sh)
for i, (n, im) in enumerate(tiles): x, y = (i % cols)*W, (i//cols)*(W+T); sh.paste(im, (x, y+T)); a.plain or d.text((x+6, y+5), n, fill="black")
sh.save(a.out); print(a.out, sh.size, "bounds", np.round(lo, 2), np.round(hi, 2))
