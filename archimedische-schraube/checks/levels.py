"""levels.py DIR : water in the basin against its level (screw in place), and what a sponge held in the brook must weigh after 5 turns at one turn per second"""
import sys, json, subprocess, pathlib, numpy as np, trimesh
from shapely.geometry import Polygon, box
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
D = pathlib.Path(sys.argv[1]); B, S = trimesh.load(D/"Becken.w.stl"), trimesh.load(D/"Schraube.w.stl")
P = {q["name"]: q["value"] for q in json.loads(subprocess.run([find_apps.solidcraft(), "eval", "--in", str(D/"Archimedische Schraube.sc")], capture_output=True, text=True).stdout)["params"]}
r = P["corner_r"]; tub = box(r-P["low_x"], r-P["front_y"], P["tower_x"]-r, P["back_y"]-r).buffer(r, quad_segs=32); dz = .25; Z, V = [0.], [0.]
while Z[-1] < P["rim_h"]:
    A = tub
    for M in (S, B):
        s = M.section(plane_origin=[0, 0, Z[-1]+dz/2], plane_normal=[0, 0, 1])
        if s is None: continue
        g = None
        for d in s.discrete:
            if len(d) > 3: p = Polygon(d[:, :2]).buffer(0); g = p if g is None else g.symmetric_difference(p)
        A = A.difference(g)
    Z.append(Z[-1]+dz); V.append(V[-1]+A.area*dz/1000)
for l in sorted({20, 25, 30, P["water_min"], P["water_max"], P["rim_h"]}): print("level %.0f mm: %.0f ml%s" % (l, np.interp(l, Z, V), "  MIN" if l == P["water_min"] else "  MAX" if l == P["water_max"] else ""))
lev, buc = np.array([9.4, 11.8, 14.4, 17.4, 19.9, 22.4, 24.4, 25.9, 26.8, 30]), np.array([.417, .958, 1.862, 3.125, 4.219, 5.289, 6.127, 6.578, 6.65, 6.67])       # bucket against the level, from flow.py
v = np.interp(P["water_max"], Z, V)-3.2*6.4-9; got = 0.; row = []                              # screw, bowl and brook are filled first
print("while pumping from MAX: level %.1f mm" % np.interp(v, V, Z))
for k in range(5): b = np.interp(np.interp(v, V, Z), lev, buc); got += b; v -= b; row.append(round(float(b), 1))
print("5 turns with a sponge in the brook: buckets", row, "ml = %.0f ml lifted; %.0f to %.0f g in the sponge if 75 to 95 %% reach the brook (80 %% in the water simulation)" % (got, .75*got, .95*got))
