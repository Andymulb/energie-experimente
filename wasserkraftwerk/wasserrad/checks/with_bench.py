"""Wheel group against the real test bench (read only): touches nothing except the thrust pads, gap between big gear and motor, dropping in from above.
run: uv run --no-project --python 3.13 --with numpy --with trimesh --with scipy --with networkx --with shapely --with rtree python with_bench.py FOLDER
FOLDER holds the bench parts as STL in assembled position (Becken, Generatorlager RF-300, Motor RF-300 and whatever else stands on the bench). Run run_checks.py first, it leaves the wheel parts in tmp/."""
import math, pathlib, sys, numpy as np, trimesh
HERE = pathlib.Path(__file__).resolve().parent; T = HERE/"tmp"; F = pathlib.Path(sys.argv[1]); Y0, Z0 = 84., 102.; LOG = []; R = []
def check(n, e, m, ok): R.append(bool(ok)); LOG.append(f"{'PASS' if ok else 'FAIL'} | {n} | expected {e} | measured {m}"); print(LOG[-1], flush=True)
def L(p): m = trimesh.load(p, force="mesh"); m.merge_vertices(); return m
def pts(m, n=400000): return np.vstack([m.vertices, trimesh.sample.sample_surface(m, n, seed=1)[0]])
B = {f.stem: L(f) for f in sorted(F.glob("*.stl")) if not f.stem.startswith("_")}; BP = {n: pts(m) for n, m in B.items()}; assert {"Becken", "Generatorlager RF-300", "Motor RF-300"} <= set(B), "bench parts missing"
W = {n: L(T/f"{n}.stl") for n in ("welle", "mutter", "cd1", "cd2")}
# thrust pads: faces of the basin near the axle that look inwards
b = B["Becken"]; c = b.triangles_center; near = (np.hypot(c[:, 1]-Y0, c[:, 2]-Z0) < 5.2) & (abs(c[:, 0]) < 48); xp = sorted({round(float(v), 2) for v in c[near & (b.face_normals[:, 0] < -.99) & (c[:, 0] > 0)][:, 0]}); xm = sorted({round(float(v), 2) for v in c[near & (b.face_normals[:, 0] > .99) & (c[:, 0] < 0)][:, 0]})
pad = (min(xp), max(xm)); g1, g2 = pad[0]-W["welle"].bounds[1][0], W["mutter"].bounds[0][0]-pad[1]
check("thrust pads of the bench", "x +-45.5, side play 1.0 mm each side", f"x {pad[0]:.2f} and {pad[1]:.2f}, side play {g1:.2f} and {g2:.2f} mm", abs(pad[0]-45.5) < .02 and abs(pad[1]+45.5) < .02)
# envelope of everything that turns: largest radius for each x, moved by the side play
X = np.round(np.arange(-60, 60.01, .05), 2); env = np.zeros(len(X)); ix = lambda x: np.clip(np.round((x-X[0])/.05).astype(int), 0, len(X)-1)
for m in W.values(): p = pts(m); np.maximum.at(env, ix(p[:, 0]), np.hypot(p[:, 1]-Y0, p[:, 2]-Z0))
k1, k2 = int(round(g1/.05)), int(round(g2/.05)); E = np.max([np.roll(env, s) for s in range(-k2, k1+1)], axis=0)
for n, p in BP.items():
    r = np.hypot(p[:, 1]-Y0, p[:, 2]-Z0); q = p
    if n == "Becken": k = r > 8.5; q, r = p[k], r[k]                                            # pads and slots around the axle are meant to be there
    d = r-E[ix(q[:, 0])]; i = int(d.argmin()); check(f"turning wheel with full side play to {n}", "at least 2 mm from its path" if n not in ("Motor RF-300", "Generatorlager RF-300") else "not in its path", f"{d[i]:.2f} mm (x {q[i][0]:.1f}, y {q[i][1]:.1f}, z {q[i][2]:.1f})", d[i] >= (2 if n not in ("Motor RF-300", "Generatorlager RF-300") else 0))
rg = np.hypot(W["welle"].vertices[:, 1]-Y0, W["welle"].vertices[:, 2]-Z0).max(); front = {n: min(q[:, 0].min() for q in [BP[n][(np.hypot(BP[n][:, 1]-Y0, BP[n][:, 2]-Z0) < rg) & (np.hypot(BP[n][:, 1]-123, BP[n][:, 2]-Z0) > 4)]]) for n in ("Motor RF-300", "Generatorlager RF-300")}
check("big gear leaning on the pad: gap to motor and mount", "0.90 mm", ", ".join(f"{n} {v-pad[0]:.2f} mm" for n, v in front.items()), min(front.values())-pad[0] >= .89)
wall = BP["Becken"]; q = wall[(np.hypot(wall[:, 1]-Y0, wall[:, 2]-Z0) < rg+.3) & (np.hypot(wall[:, 1]-Y0, wall[:, 2]-Z0) > 8.5) & (wall[:, 0] > 40)]; check("big gear leaning on the pad: gap to the inner wall of the basin", "at least 2 mm", f"{q[:, 0].min()-pad[0]:.2f} mm", q[:, 0].min()-pad[0] >= 2)
# wheel, axle and all, lifted straight out: every bench point must stay outside of the turning body while it moves up
env2 = env.copy(); q = pts(L(T/"achse.stl")); np.maximum.at(env2, ix(q[:, 0]), np.hypot(q[:, 1]-Y0, q[:, 2]-Z0)); n1, n2 = k1-1, k2-1; E2 = np.max([np.roll(env2, i) for i in range(-n2, n1+1)], axis=0); low = {}
for lo, hi in ((.1, 1.), (1., 80.)):
    best = (9e9, "", 0)
    for n, p in BP.items():
        q = p[(abs(p[:, 1]-Y0) < 62) & (p[:, 2] > 40)]; e = E2[ix(q[:, 0])]
        for h in np.arange(lo, hi, .1 if hi <= 1 else .5):
            if len(q): best = min(best, (float((np.hypot(q[:, 1]-Y0, q[:, 2]-Z0-h)-e).min()), n, round(float(h), 1)))
    low[hi] = best
check("wheel lifted straight out by 80 mm, shifted sideways up to 0.95 mm", "touches nothing on its way: at least 0.2 mm (axle in its slots)", f"{low[80.][0]:.2f} mm to {low[80.][1]} at {low[80.][2]} mm of lift; in the first millimetre {low[1.][0]:.2f} mm", low[80.][0] >= .2 and low[1.][0] > 0)
(HERE/"results-bench.txt").write_text("\n".join(LOG)+"\n"); print(f"{sum(R)} of {len(R)} checks passed")
