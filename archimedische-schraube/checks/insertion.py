"""insertion.py DIR : is there a free way for the screw into its bearings? All poses (tilt 0..20 deg, pushed along the axis, lifted) are tested on the real meshes; then a
connected way is searched from the tilted position outside down to the seated one, for several turning angles of the crank. Spring arms give way, so they are left out; everything else is rigid.
run with: uv run --no-project --python 3.11 --with taichi --with numpy --with scipy --with trimesh --with shapely --with networkx --with rtree --with pillow python insertion.py DIR"""
import sys, math, json, subprocess, pathlib, heapq, numpy as np, trimesh
from PIL import Image, ImageDraw
from scipy import ndimage as ni
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
D = pathlib.Path(sys.argv[1]); SC = find_apps.solidcraft(); CA, SA = math.cos(math.radians(35)), math.sin(math.radians(35))
P = {q["name"]: q["value"] for q in json.loads(subprocess.run([SC, "eval", "--in", str(D/"Archimedische Schraube.sc")], capture_output=True, text=True).stdout)["params"]}; AH, s0 = P["axis_h"], P["bearing_s"]
B, S = trimesh.load(D/"Becken.w.stl"), trimesh.load(D/"Schraube.w.stl"); ax, en, O = np.array([CA, 0, SA]), np.array([-SA, 0, CA]), np.array([0, 0, AH])
def grid(lo, hi, v):
    n = [int(round((hi[k]-lo[k])/v)) for k in range(3)]; G = np.zeros(n, bool); zs = lo[2]+(np.arange(n[2])+.5)*v
    for k, s in enumerate(B.section_multiplane([0, 0, 0], [0, 0, 1], zs)):
        if s is None: continue
        T = s.metadata["to_3D"]; acc = np.zeros((n[1], n[0]), bool)
        for loop in s.discrete:
            q = np.asarray(loop)@T[:2, :2].T+T[:2, 3]; im = Image.new("1", (n[0], n[1]), 0); p = (q-np.array(lo[:2]))/v-.5; ImageDraw.Draw(im).polygon([(a, b) for a, b in p], fill=1); acc ^= np.asarray(im, bool)
        G[:, :, k] = acc.T
    c = np.stack(np.meshgrid(*[lo[k]+(np.arange(n[k])+.5)*v for k in range(3)], indexing="ij"), -1)-O; s, h = c@ax, c@en
    G &= ~((s > s0+4.9) & (np.abs(c[..., 1]) < P["seat_r"]+.15+P["arm_t"]+.05) & (h > -(P["arm_len"]-P["nose_h"]-.2)+.6) & (h < P["arm_top"]))                # spring arms out
    return ((ni.distance_transform_edt(~G)-ni.distance_transform_edt(G))*v).astype(np.float32), np.array(lo, float), v, n
tx, th, by, fy = P["tower_x"], P["tower_h"], P["back_y"], P["front_y"]
Gs = [grid([-28, -fy-4, -1.5], [tx+4, by+5, th+21], .5), grid([tx-21, -17, th-13], [tx+4, 17, th+21], .15), grid([-22, -18, -1.4], [10, 18, 33.], .15)]; print("grids", [g[3] for g in Gs], flush=True)
p = trimesh.sample.sample_surface(S, 260000, seed=1)[0]; q = p-O; s = q@ax; w = (s < P["crank_s"]+30); e = trimesh.sample.sample_surface(S, 1500000, seed=2)[0]; se = (e-O)@ax; near = ((se > s0-4) & (se < s0+P["bearing_len"]+1.5)) | (se < 3); pts = np.vstack([p[w], e[near]]).astype(np.float32); print("points", len(pts), flush=True)
import taichi as ti
ti.init(arch=ti.metal, log_level=ti.ERROR); F = []
for d, lo, v, n in Gs: f = ti.field(ti.f32, n); f.from_numpy(d); F.append((f, ti.Vector(lo.tolist()), v, n))
N = len(pts); X = ti.Vector.field(3, ti.f32, N); X.from_numpy(pts); MP = 4096; A = ti.Matrix.field(3, 4, ti.f32, MP); out = ti.field(ti.f32, MP)
@ti.func
def look(f, lo, v, n, x):
    u = (x-lo)/v-.5; i = ti.floor(u).cast(ti.i32); r = 9.; ok = i[0] >= 0 and i[1] >= 0 and i[2] >= 0 and i[0] < n[0]-1 and i[1] < n[1]-1 and i[2] < n[2]-1
    if ok:
        t = u-i; r = 0.
        for a in ti.static(range(2)):
            for b in ti.static(range(2)):
                for c in ti.static(range(2)): r += f[i[0]+a, i[1]+b, i[2]+c]*(t[0] if a else 1-t[0])*(t[1] if b else 1-t[1])*(t[2] if c else 1-t[2])
    return r, ok
@ti.kernel
def run(m: ti.i32):
    for k in range(m): out[k] = 9.
    for k, j in ti.ndrange(m, N):
        M = A[k]; x = ti.Vector([M[0, 0]*X[j][0]+M[0, 1]*X[j][1]+M[0, 2]*X[j][2]+M[0, 3], M[1, 0]*X[j][0]+M[1, 1]*X[j][1]+M[1, 2]*X[j][2]+M[1, 3], M[2, 0]*X[j][0]+M[2, 1]*X[j][1]+M[2, 2]*X[j][2]+M[2, 3]])
        d1, o1 = look(F[1][0], F[1][1], F[1][2], F[1][3], x); d2, o2 = look(F[2][0], F[2][1], F[2][2], F[2][3], x); d0, o0 = look(F[0][0], F[0][1], F[0][2], F[0][3], x); d = d1 if o1 else (d2 if o2 else d0-.15); ti.atomic_min(out[k], d)
def dist(Ms):
    r = []
    for i in range(0, len(Ms), MP): q = Ms[i:i+MP]; buf = np.zeros((MP, 3, 4), np.float32); buf[:len(q)] = q; A.from_numpy(buf); run(len(q)); r.append(out.to_numpy()[:len(q)])
    return np.concatenate(r)
pv = O-4.5*ax; Kx = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
def pose(tilt, d, h, roll, y=0.):
    t = math.radians(tilt); R = np.array([[math.cos(t), 0, -math.sin(t)], [0, 1, 0], [math.sin(t), 0, math.cos(t)]]); r = math.radians(roll); Q = np.eye(3)+math.sin(r)*Kx+(1-math.cos(r))*Kx@Kx; M = R@Q
    return np.hstack([M, (pv-R@pv+R@(O-Q@O)+d*(R@ax)+h*(R@en)+[0, y, 0])[:, None]])
print("seated at rest, all turning angles: smallest distance %.2f mm (accuracy of the grid 0.15 mm; exact sections: lockfit.py)" % dist([pose(0, .1, -.25, r) for r in range(0, 360, 10)]).min())
tl = np.r_[np.arange(0, 6, .25), np.arange(6, 20.01, .5)]; dl = np.r_[np.arange(0, 2.01, .2), np.arange(2.5, 12.1, .5), np.arange(14, 41, 2)]; hl = np.arange(-.45, 1.96, .15); yl = (0., .2, -.2); need = -.06; bad = 0; res = {}
def way(roll):
    M = np.array([[[max_y(t, d, h, roll) for h in hl] for d in dl] for t in tl]) if False else None
    E = np.max([dist([pose(t, d, h, roll, y) for t in tl for d in dl for h in hl]) for y in yl], 0).reshape(len(tl), len(dl), len(hl))
    best = np.full(E.shape, -9.); hq = []                                                # widest way from "outside" (steep, far up) to every pose
    for i in range(len(tl)):
        for k in range(len(hl)):
            if tl[i] >= 14 and E[i, -1, k] > need: best[i, len(dl)-1, k] = E[i, -1, k]; heapq.heappush(hq, (-E[i, -1, k], i, len(dl)-1, k))
    while hq:
        w, i, j, k = heapq.heappop(hq); w = -w
        if w < best[i, j, k]: continue
        for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 1), (-1, 0, -1), (1, 0, -1), (-1, 0, 1), (1, 1, 0), (-1, -1, 0), (1, -1, 0), (-1, 1, 0)):
            u, v, z = i+a, j+b, k+c
            if 0 <= u < len(tl) and 0 <= v < len(dl) and 0 <= z < len(hl):
                n_ = min(w, E[u, v, z])
                if n_ > best[u, v, z]+1e-6: best[u, v, z] = n_; heapq.heappush(hq, (-n_, u, v, z))
    goal = best[0, :4, :][:, hl < .2].max(); low = [float(tl[i]) for i in range(len(tl)) if best[i].max() > need]; return goal, (min(low) if low else 99.), E
for roll in (0, 180, 4, 176, 8, 172, 15, 30, 60, 90, 135, 165, 195, 270, 345):
    g, low, E = way(roll); inn = g > need; res[roll] = inn; name = {0: "crank straight down", 180: "crank straight up"}.get(roll, "crank at %d deg" % roll); print("%-20s %s" % (name, "goes in; tightest place on the way %.2f mm" % g if inn else "stays out: rests on the lips at a tilt of %.2f deg = %.1f mm above the seat" % (low, math.radians(low)*(s0+7))), flush=True)
ok = res[0] and res[180] and not any(res[r] for r in (15, 30, 60, 90, 135, 165, 195, 270, 345)); print("PASS" if ok else "FAIL", "insertion: free way in with the crank straight up or down, blocked at every other angle (values below 0.1 mm are contact within the accuracy of the grid)"); sys.exit(not ok)
