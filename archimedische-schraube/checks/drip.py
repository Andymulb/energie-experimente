"""drip.py DIR : very slow turning. A drop that clings to the outside of the trough slides down its outer surface; where does it fall off, and is the bowl below?
The drop starts at the lowest place of the outer edge of the cut trough end and follows the slope until the next lowest point."""
import sys, math, json, subprocess, pathlib, numpy as np, trimesh
from PIL import Image, ImageDraw
from scipy import ndimage as ni
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
D = pathlib.Path(sys.argv[1]); CA, SA = math.cos(math.radians(35)), math.sin(math.radians(35)); P = {q["name"]: q["value"] for q in json.loads(subprocess.run([find_apps.solidcraft(), "eval", "--in", str(D/"Archimedische Schraube.sc")], capture_output=True, text=True).stdout)["params"]}; AH, TE = P["axis_h"], P["trough_end"]
S = trimesh.load(D/"Schraube.w.stl"); q = S.vertices-[0, 0, AH]; own = trimesh.Trimesh(np.c_[-(q@[-SA, 0, CA]), q[:, 1], q@[CA, 0, SA]], S.faces, process=False)          # own frame: x = straight down at joint angle 0, y, z = along the axis
v = .15; lo = np.array([-25.6, -25.6, TE-26]); n = [int(51.2/v), int(51.2/v), int(30/v)]; G = np.zeros(n, bool); sec = own.section_multiplane([0, 0, 0], [0, 0, 1], lo[2]+(np.arange(n[2])+.5)*v)
for k, s in enumerate(sec):
    if s is None: continue
    T = s.metadata["to_3D"]; acc = np.zeros((n[1], n[0]), bool)
    for loop in s.discrete: p = np.asarray(loop)@T[:2, :2].T+T[:2, 3]; im = Image.new("1", (n[0], n[1]), 0); p = (p-lo[:2])/v-.5; ImageDraw.Draw(im).polygon([tuple(t) for t in p], fill=1); acc ^= np.asarray(im, bool)
    G[:, :, k] = acc.T
F = ((ni.distance_transform_edt(~G)-ni.distance_transform_edt(G))*v).astype(np.float32); F = ni.gaussian_filter(F, .7)
def look(p):
    u = (p-lo)/v-.5; i = np.floor(u).astype(int)
    if (i < 0).any() or (i >= np.array(n)-1).any(): return 9., np.array([0, 0, 1.])
    f = u-i; c = F[i[0]:i[0]+2, i[1]:i[1]+2, i[2]:i[2]+2]; w = [np.array([1-t, t]) for t in f]; d = np.array([-1., 1.]); g = np.array([np.einsum("ijk,i,j,k", c, d, w[1], w[2]), np.einsum("ijk,i,j,k", c, w[0], d, w[2]), np.einsum("ijk,i,j,k", c, w[0], w[1], d)]); return float(np.einsum("ijk,i,j,k", c, *w)), g/max(np.linalg.norm(g), 1e-9)
B = trimesh.load(D/"Becken.w.stl"); left = {240: 6.6, 255: 5.95, 270: 4.7, 285: 3.2, 300: 2.2, 315: 1.7, 330: 1.2, 345: .85, 360: .6, 375: .3, 390: .1}; bad = 0; ex = float(sys.argv[2]) if len(sys.argv) > 2 else .3
for th in range(240, 391, 6):
    a = math.radians(th); down = np.array([math.cos(a), math.sin(a), 0.]); side = np.array([-math.sin(a), math.cos(a), 0.])                     # own direction that points down / to +y at this turning angle
    W = lambda p: np.array([(p@[0, 0, 1])*CA+(p@down)*SA, p@side, AH+(p@[0, 0, 1])*SA-(p@down)*CA]); g = np.array([0, 0, -SA])+CA*down; best = None
    for t in np.radians(np.arange(0, 360, 1.)):
        for r in np.arange(24.6, 12., -.1):
            p = np.array([r*math.cos(t), r*math.sin(t), TE-.5])
            if look(p)[0] < .1:
                z = W(p)[2]; best = (z, p) if best is None or z < best[0] else best; break
    p = best[1]
    for _ in range(3000):
        d, m = look(p); p = p-m*(d-ex*.5); s = g-(g@m)*m; k = np.linalg.norm(s)
        if k < .15 or d > 5: break
        p = p+s/k*.05
    w = W(p); hit = B.ray.intersects_location([[w[0], w[1], w[2]-.8]], [[0, 0, -1]], multiple_hits=True)[0]; z = hit[:, 2].max() if len(hit) else -9; ok = z > P["brook_z"]+2; bad += not ok
    print("turn %d: starts at x %.1f z %.1f, falls off at x %.1f y %+.1f z %.1f (own s %.1f, r %.1f) -> %s; still in the bucket %.1f ml" % (th, *W(best[1])[[0, 2]], *w, p[2], math.hypot(p[0], p[1]), "bowl %.0f mm below" % (w[2]-z) if ok else "BESIDE THE BOWL", np.interp(th, list(left), list(left.values()))))
print("PASS" if not bad else "FAIL", "clinging water drips into the bowl at every turning angle"); sys.exit(bad > 0)
