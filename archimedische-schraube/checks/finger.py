"""finger.py DIR [diameter] : can a finger be squeezed between crank and tower? A ball of 12 mm is laid on every place of the tower top that it can reach
(it must not cut the basin nor the journal, which is always there); then the crank turns past. Room left = distance of the ball to the space swept by the crank"""
import sys, math, json, subprocess, pathlib, numpy as np, trimesh, shapely
from shapely.geometry import Polygon
from scipy.spatial import cKDTree
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
D = pathlib.Path(sys.argv[1]); R = (float(sys.argv[2]) if len(sys.argv) > 2 else 12.)/2; CA, SA = math.cos(math.radians(35)), math.sin(math.radians(35)); SC = find_apps.solidcraft()
P = {q["name"]: q["value"] for q in json.loads(subprocess.run([SC, "eval", "--in", str(D/"Archimedische Schraube.sc")], capture_output=True, text=True).stdout)["params"]}; AH, cs, s1 = P["axis_h"], P["crank_s"], P["bearing_s"]+P["bearing_len"]
B, S = trimesh.load(D/"Becken.w.stl"), trimesh.load(D/"Schraube.w.stl"); f = lambda p: ((p-[0, 0, AH])@[CA, 0, SA], np.hypot((p-[0, 0, AH])@[-SA, 0, CA], p[:, 1]))
p = np.vstack([S.vertices, trimesh.sample.sample_surface(S, 1500000, seed=1)[0]]); s, r = f(p); k = s > cs-.05; g = np.arange(cs, s.max()+.1, .1); o = np.zeros(len(g)+2); np.maximum.at(o, np.digitize(s[k], g), r[k]); o = o[1:-1]; w = o > 0
sweep = Polygon(np.r_[np.c_[g[w], o[w]], [[g[w][-1], 0], [g[w][0], 0]]]).buffer(0)
q, fi = trimesh.sample.sample_surface(B, 900000, seed=2); n = B.face_normals[fi]; T = cKDTree(q); k = (q[:, 2] > P["tower_h"]-14) & (q[:, 0] > 95); q, n = q[k], n[k]; c = q+n*(R+.02)
free = np.ones(len(c), bool); d, _ = T.query(c, distance_upper_bound=R); free &= ~(d < R-.12); s, r = f(c); on_j = (s > P["bearing_s"]-1) & (s < cs) & (r < P["journal_d"]/2+R-.1); free &= ~on_j; free &= s > s1-4                       # outside, behind or above the bearing
c, q, s, r = c[free], q[free], s[free], r[free]; room = shapely.distance(sweep, shapely.points(s, r))-R; i = np.argsort(room)[:1][0]
print("places tried %d; least room for a finger of %.0f mm: %.2f mm, lying at x %.1f y %.1f z %.1f" % (len(c), 2*R, room[i], *q[i])); e = np.abs(q[:, 1]) < 14; m = (q[:, 0] > P["tower_x"]+.2) & (q[:, 2] > P["tower_h"]-1.5); print("   on the edge of the tower: %.2f mm" % (room[m].min() if m.any() else -1))
a = np.vstack([B.vertices, trimesh.sample.sample_surface(B, 600000, seed=3)[0]]); s, r = f(a); m = (a[:, 0] > P["tower_x"]) & (a[:, 2] > P["tower_h"]-26); dd = shapely.distance(sweep, shapely.points(s[m], r[m])); j = dd.argmin(); print("   smallest distance of the turning crank to the tower wall and badge: %.2f mm at %s" % (dd[j], np.round(a[m][j], 1)))
ok = room[i] >= -.05; print("PASS" if ok else "FAIL", "a finger of %.0f mm is never squeezed" % (2*R)); sys.exit(not ok)
