"""All checks of the wheel group on the finished files (../*.sc, ../stl). Expected values were written down before building.
run: uv run --no-project --python 3.13 --with numpy --with trimesh --with manifold3d --with scipy --with networkx --with shapely --with rtree python run_checks.py [--no-slice]
Writes only below this folder (tmp/)."""
import json, math, os, pathlib, subprocess, sys, itertools
import numpy as np, trimesh
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, translate
from shapely.geometry import LineString
from shapely.ops import unary_union
from meshcand import TE
from tp import outline as printed_outline, layer
from gearsim import theory, shift_gear, ratio, fat, Pair
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE.parent; TMP = HERE/"tmp"; TMP.mkdir(exist_ok=True)
SC = find_apps.solidcraft(); SLICE = pathlib.Path(os.environ.get("SLICE_TOOL", OUT.parent.parent/"tools"/"slice.py"))
DESIGN = OUT/"Wasserkraftwerk - Wasserrad.sc"; Y0, Z0, YG = 84.0, 102.0, 123.0
PAD, MOTOR, PLAY, GAP = 45.5, 46.4, 1.0, .40          # thrust pads and motor front of the bench, side play per side, mesh_gap of the design
R = []
def check(name, expected, measured, ok): R.append((bool(ok), name, expected, measured)); print("PASS" if ok else "FAIL", "|", name, "| expected", expected, "| measured", measured, flush=True)
B = {"Antriebswelle": "welle", "Spannmutter": "mutter", "Zahnrad Generator": "ritzel", "Nabe": "nabe", "Achse 4 mm": "achse", "CD generatorseitig (Kaufteil)": "cd1", "CD mutterseitig (Kaufteil)": "cd2"}
json.dump({"commands": [{"command": "file.export", "params": {"path": str(TMP/f"{f}.stl"), "bodies": [b], "quality": "fine"}} for b, f in B.items()] + [{"command": "file.export", "params": {"path": str(TMP/"exact.stl"), "bodies": ["Antriebswelle"], "chord": .002}}, {"command": "inspect.interference", "params": {}}, {"command": "document.inspect", "params": {"timeline": "summary", "bodies": "names"}}]}, open(TMP/"e.json", "w"))
r = subprocess.run([SC, "run", str(TMP/"e.json"), "--in", str(DESIGN), "--results", "--json-out", str(TMP/"e-r.json")], capture_output=True, text=True); assert r.returncode == 0, r.stderr
ER = json.load(open(TMP/"e-r.json")); M = {}
for f in B.values(): M[f] = trimesh.load(TMP/f"{f}.stl", force="mesh"); M[f].merge_vertices()
EXACT = trimesh.load(TMP/"exact.stl", force="mesh"); EXACT.merge_vertices()          # drive shaft with very short chords: the STL for printing makes a tooth 0.006 mm thinner

# ---- 1 design health and frame
D = ER[-1]; bad = [f["name"] for f in D["timeline"] if f.get("error") or f.get("warning")]; dof = [s["name"] for s in D["sketches"] if s.get("dof")]
check("features without error or warning, sketches fully defined", "0 and 0", f"{len(bad)} and {len(dof)} of {len(D['timeline'])} features, {len(D['sketches'])} sketches", not bad and not dof)
check("every body is one closed solid", "7 of 7", f"{sum(m.is_watertight and m.body_count == 1 for m in M.values())} of {len(M)}", all(m.is_watertight and m.body_count == 1 for m in M.values()))
iv = ER[-2]; un = [i for i in iv["interferences"] if not i["intent"].startswith("intended")]
check("overlaps of the assembled bodies", "none except the press fit rod/shaft", f"{len(un)} unintended, press fit {iv['interferences'][0]['volume_mm3']:.2f} mm3" if iv["interferences"] else "none", not un and not iv["unchecked"])
for f, lo, hi, w in (("welle", -26, 44.5, "drive shaft"), ("mutter", -44.5, -13.7, "nut"), ("ritzel", 36.5, 45.5, "pinion"), ("nabe", -13.6, 13.725, "hub"), ("achse", -56, 56, "rod")):
    b = M[f].bounds[:, 0]; check(f"{w}: place along x", f"{lo} to {hi}", f"{b[0]:.3f} to {b[1]:.3f}", abs(b[0]-lo) < .01 and abs(b[1]-hi) < .01)
def secx(m, x, cy=0., cz=0.):
    s = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]); P = [Polygon(np.c_[d[:, 1]-cy, d[:, 2]-cz]).buffer(0) for d in s.discrete]; o = None
    for q in sorted(P, key=lambda q: -q.area): o = q if o is None else o.symmetric_difference(q)
    return o
def radii(m, x, cy=Y0): v = m.vertices[abs(m.vertices[:, 0]-x) < 1e-4]; return np.hypot(v[:, 1]-cy, v[:, 2]-Z0)
c1, c2 = secx(M["welle"], 41, Y0, Z0).centroid, secx(M["ritzel"], 41, YG, Z0).centroid
check("axes: wheel y 84 z 102, generator y 123 z 102", "0.00 off", f"{math.hypot(c1.x, c1.y):.3f} and {math.hypot(c2.x, c2.y):.3f} mm off", max(math.hypot(c1.x, c1.y), math.hypot(c2.x, c2.y)) < .01)
for f, x, w in (("welle", 13.7, "flange"), ("mutter", -13.7, "nut")):
    q = radii(M[f], x); check(f"{w}: flat clamping ring at x {x}", "dia 16.4 to 24.0", f"dia {2*q.min():.2f} to {2*q.max():.2f}", abs(2*q.min()-16.4) < .02 and abs(2*q.max()-24) < .02)
flat, bore = radii(M["nabe"], -12.5), min(np.hypot(M["nabe"].vertices[:, 1]-Y0, M["nabe"].vertices[:, 2]-Z0)); cone = secx(M["nabe"], 12.5, Y0, Z0); rc = math.sqrt((cone.area+math.pi*np.hypot(*np.array(cone.interiors[0].coords).T).mean()**2)/math.pi)
check("hub: distance of the CD seats", "25.00 mm (flat shoulder x -12.5, cone dia 15.00 at x +12.5)", f"shoulder present {len(flat) > 0}, cone dia {2*rc:.3f}", len(flat) > 0 and abs(rc-7.5) < .01)
check("hub: bore on the mandrel dia 10", "10.5 mm = 0.25 play per side", f"{2*bore:.3f} mm", abs(bore-5.25) < .01)
g1, g2 = PAD-M["welle"].bounds[1][0], PAD+M["mutter"].bounds[0][0]
check("side play to the thrust pads at 45.5", "1.0 mm each side", f"{g1:.2f} and {g2:.2f} mm", abs(g1-PLAY) < .02 and abs(g2-PLAY) < .02)
tot = {(t, g): g1+g2-2*(t-1.2)-2*g for t in (1.1, 1.2, 1.5) for g in (0, .3)}
check("side play left in total with CDs of 1.1 to 1.5 mm, also with 0.3 mm of glue under each CD", "at least 0.5 mm", ", ".join(f"{t} mm: {tot[t, 0]:.1f} ({tot[t, .3]:.1f} with glue)" for t in (1.1, 1.2, 1.5))+" mm", min(tot.values()) >= .5)
def ring(x):
    """bore of the drive shaft at x: inscribed diameter, free diameter, smallest wall around it"""
    q = [np.hypot(d[:, 1]-Y0, d[:, 2]-Z0) for d in M["welle"].section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]).discrete]; i = min(q, key=lambda r: r.max()); o = min(r.min() for r in q if r.min() > i.max()+.3); return 2*i.min(), 2*i.max(), o-i.max()
crush, guide, thr = [ring(x) for x in (35.6, 38.5, 41.4)], [ring(x) for x in (-11.4, -10.5, -9.6)], [ring(x) for x in np.arange(-25.5, -13, .5)]
check("three crush ribs in the gear hold the rod", "dia 3.95 over 6 mm, wall at least 4.75 mm", f"dia {min(c[0] for c in crush):.3f} to {max(c[0] for c in crush):.3f}, wall {min(c[2] for c in crush):.2f} mm", all(abs(c[0]-3.95) < .012 and c[2] > 4.74 for c in crush))
check("three guide ribs below the thread centre the rod", "dia 4.10 over 2 mm, wall at least 2.7 mm", f"dia {min(c[0] for c in guide):.3f} to {max(c[0] for c in guide):.3f}, wall {min(c[2] for c in guide):.2f} mm", all(abs(c[0]-4.10) < .015 and c[2] > 2.7 for c in guide))
check("no rib in the thin threaded end", "free bore dia 4.5 (wall 1.6)", f"dia {min(c[0] for c in thr):.3f}, wall {min(c[2] for c in thr):.2f} mm", min(c[0] for c in thr) > 4.48)

# ---- 2 gear pair
def outer(p): return Polygon(p.exterior)
def tooth(poly, r, z): c = Point(0, 0).buffer(r, quad_segs=2000).exterior.intersection(poly); return sum(g.length for g in getattr(c, "geoms", [c]))/z
G, P = outer(secx(EXACT, 41, Y0, Z0)), outer(secx(M["ritzel"], 41, YG, Z0)); rG, rP = (np.hypot(*np.array(q.exterior.coords).T).max() for q in (G, P)); t20 = math.tan(math.radians(20))
XG = shift_gear(GAP); RT = 31.25+1.25*(1+XG)+.15; TT = 1.25*(math.pi/2+2*XG*t20)-.15
check("big gear: tip radius, tooth thickness at r 31.25", f"{RT:.3f} and {TT:.3f} mm (gap {GAP:.2f}, shift {XG:.3f})", f"{rG:.3f} and {tooth(G, 31.25, 50):.3f} mm", abs(rG-RT) < .01 and abs(tooth(G, 31.25, 50)-TT) < .005)
check("pinion: tip radius, tooth thickness at r 7.5", "9.125 and 2.086 mm", f"{rP:.3f} and {tooth(P, 7.5, 12):.3f} mm", abs(rP-9.125) < .01 and abs(tooth(P, 7.5, 12)-2.0865) < .005)
e1 = G.exterior.hausdorff_distance(rotate(theory(1.25, 50, XG, .15, .15), -90+3.6, origin=(0, 0)).exterior); e2 = P.exterior.hausdorff_distance(rotate(theory(1.25, 12, .3, .15), 90, origin=(0, 0)).exterior)
check("tooth form against the exact rack-generated involute", "under 0.01 mm off", f"big gear {e1:.4f}, pinion {e2:.4f} mm", max(e1, e2) < .01)
eps = ratio(rP, rG, 39.)
check("contact ratio at centre distance 39.0", "at least 1.3", f"{eps:.2f} (39.2: {ratio(rP, rG, 39.2):.2f})", eps >= 1.3)
Gs, Ps = G.simplify(.002), P.simplify(.001)
def mesh(p, g, a, n=37):
    t = TE(p, g, 12, 50, a, N=n); return None if t is None or isinstance(t, str) else (t["te_pp_deg"], math.radians(t["play_deg"][0])*31.25, math.radians(t["play_deg"][1])*31.25)
for o, a, lim in ((.07, 39.0, (.15, .50)), (0, 39.0, (.50, .70)), (.07, 38.8, (.05, .5)), (0, 39.3, (.15, 1.0))):
    q = mesh(fat(Ps, o) if o else Ps, fat(Gs, o) if o else Gs, a); check(f"mesh simulation, every surface {o:+.2f} mm, axes {a} mm apart", f"no jam, play {lim[0]} to {lim[1]} mm, error under 0.05 deg", "JAM" if q is None else f"play {q[1]:.2f} to {q[2]:.2f} mm, error {q[0]:.3f} deg", q is not None and q[0] < .05 and lim[0]-.005 <= q[1] and q[2] <= lim[1]+.005)

PF, PE = Pair(fat(G, .07), fat(P, .07)), Pair(G, P); q = {a: PF.run(a, .10, .05) for a in (38.8, 38.85, 38.9, 39.0, 39.2)}; txt = lambda d: ", ".join(f"{a}: {v[0]} jams, play {v[2]:.2f} to {v[3]:.2f}" for a, v in d.items())
check("two full turns with run-out 0.10 / 0.05 mm and every surface 0.07 mm fat", "no jam in 400 positions from 38.85 mm on", txt(q)+" mm", all(q[a][0] == 0 for a in (38.85, 38.9, 39.0, 39.2)))
q = {a: PE.run(a, .10, .05) for a in (38.8, 39.0, 39.2)}; check("the same with exact surfaces", "no jam, play at most 0.9 mm", txt(q)+" mm", all(v[0] == 0 and v[3] <= .9 for v in q.values()))

# ---- 3 lowering the wheel into the bench from above, pinion turns freely
s1, s2 = [[p.lower(39., shift=d) for d in (-.25, 0, .25)] for p in (PE, PF)]
check("wheel dropped in from above finds into mesh, axle 0.25 mm off to either side in its slot", "0 of 12 gear positions stuck (also with +0.07 mm)", f"{s1} and {s2} of 12", max(s1+s2) == 0)

# ---- 4 clamping and thread
def inter(a, b): q = trimesh.boolean.intersection([a, b], engine="manifold"); return 0. if q.is_empty else float(q.volume)
def moved(m, dx, rot): m = m.copy(); T = trimesh.transformations.rotation_matrix(math.radians(rot), [1, 0, 0], [0, Y0, Z0]); T[0, 3] += dx; m.apply_transform(T); return m
for t in (1.1, 1.2, 1.5, .7, 2.2):
    dx = -(2*t-2.4); v = inter(moved(M["mutter"], dx, dx/6*360), M["welle"]); check(f"nut clamps CDs of {t} mm", "thread free of overlap", f"{v:.3f} mm3", v < 1e-3)
v = inter(moved(M["mutter"], -.6, .6/6*360), M["welle"]); check("right-hand thread (turning about +x moves the nut to +x)", "the opposite sense collides", f"{v:.1f} mm3 overlap", v > 1)
free = None
for d in np.arange(3, 12, .25):
    if min(inter(moved(M["mutter"], -d, a), M["welle"]) for a in range(0, 180, 12)) < 1e-3 and min(inter(moved(M["mutter"], -d, a), M["welle"]) for a in (0, 45, 90, 135)) < 1e-3 and all(inter(moved(M["mutter"], -d, a), M["welle"]) < 1e-3 for a in (0, 30, 60, 90, 120, 150)): free = d; break
check("turns from first grip to tight", "about 1", f"nut is free after {free:.2f} mm = {free/6:.2f} turns", .8 <= free/6 <= 1.4)
fl = [d for d in range(-40, 41, 2) if inter(moved(M["mutter"], 0, d), M["welle"]) < 1e-3]; check("play in the thread", "0.28 mm radial = +-17 deg", f"free from {fl[0]} to {fl[-1]} deg = {(fl[-1]-fl[0])/360*6/2:.2f} mm axial each way", 12 <= fl[-1] <= 20)

# ---- 5 bench as simple solids, wheel group as swept envelope with side play
X = np.round(np.arange(-57, 57.01, .1), 1); env = np.zeros(len(X))
for n in ("welle", "mutter", "cd1", "cd2", "nabe"):
    m = M[n]; p = np.vstack([m.vertices, m.sample(300000, seed=1)]); i = np.clip(np.round((p[:, 0]-X[0])/.1).astype(int), 0, len(X)-1); np.maximum.at(env, i, np.hypot(p[:, 1]-Y0, p[:, 2]-Z0))
k = int(round(PLAY*10)); E = np.max([np.roll(env, s) for s in range(-k, k+1)], axis=0)
def cyl(r, h, c): m = trimesh.creation.cylinder(radius=r, height=h, sections=360); m.apply_translation([c[0], c[1], c[2]+h/2]); return m
bench = {"posts dia 20": [cyl(10, 250, (sx*38, sy*38, 50)) for sx in (1, -1) for sy in (1, -1)], "post sockets dia 23.7 up to z 90": [cyl(11.85, 40, (sx*38, sy*38, 50)) for sx in (1, -1) for sy in (1, -1)]}
exp = {"posts dia 20": 3.9, "post sockets dia 23.7 up to z 90": 4.0}
for nm, L in bench.items():
    g = min((lambda p: (np.hypot(p[:, 1]-Y0, p[:, 2]-Z0)-E[np.clip(np.round((p[:, 0]-X[0])/.1).astype(int), 0, len(X)-1)]).min())(np.vstack([m.vertices, m.sample(400000, seed=2)])) for m in L); check(f"turning wheel, with side play, to {nm}", f"about {exp[nm]} mm, at least 2", f"{g:.2f} mm", g >= 2)
gm = MOTOR-PAD; yaw = math.atan(.5/(2*PAD)); gc = gm-(rG-5)*math.sin(yaw)
check("big gear leaning on the pad: gap to the motor front at 46.4", "0.90 mm (46.4 - 45.5)", f"{MOTOR-(M['welle'].bounds[1][0]+g1):.2f} mm", abs(MOTOR-(M['welle'].bounds[1][0]+g1)-.9) < .01)
check("the same with the axle as crooked as its 4.5 mm slots allow", "at least 0.7 mm", f"{gc:.2f} mm (axle turned by {math.degrees(yaw):.2f} deg)", gc >= .7)
check("turning wheel to the side walls at 48.4", "at least 2.9 mm with full side play", f"{48.4-PAD:.2f} mm", 48.4-PAD > 2.89)
check("lowest point of the wheel above the basin floor", "z 42 against 1.2", f"z {M['cd1'].bounds[0][2]:.1f}", abs(M['cd1'].bounds[0][2]-42) < .1)
gx, px = M["welle"].bounds[1][0], M["ritzel"].bounds[:, 0]; ov = min(min(px[1], gx+s)-max(px[0], gx-7+s) for s in (-PLAY, 0, PLAY)); check("gears overlap sideways at every side play", "7 mm of 7", f"{ov:.1f} mm", ov >= 6.98)

# ---- 6 strength, friction, run-out (hand calculation)
rm = 4.5; lam = math.atan(6/(2*math.pi*rm)); rho = math.atan(.3*math.sqrt(2)); F = 300/(rm*math.tan(lam+rho)+.25*10.5); Tt = F*rm*math.tan(lam+rho); d, b = 10-.28-2, 4.5; A = math.pi/4*(d*d-b*b); W = math.pi/16*(d**4-b**4)/d; eq = math.hypot(F/A, math.sqrt(3)*Tt/W)
check("0.3 Nm hand torque: clamping force, stress in the mandrel core across the layers", "at least 40 N, at most 10 MPa", f"{F:.0f} N, {eq:.1f} MPa ({eq*1000/300:.0f} MPa at 1 Nm; PLA holds about 38)", F > 40 and eq < 10)
sh = F/(math.pi*2*4.14*5.1*2.5/3); check("0.3 Nm hand torque: shear in the thread", "at most 5 MPa", f"{sh:.1f} MPa", sh <= 5)
def plate(F, c, a=7.5, b=60., E=2300., nu=.37, t=1.2, N=1500):
    """CD pushed by the flange ring from radius c on, held at its hole edge (radius a) by the cone of the hub: bending stress, way of the free rim"""
    from scipy.sparse import lil_matrix; from scipy.sparse.linalg import spsolve
    D_ = E*t**3/12/(1-nu**2); r = np.linspace(a, b, N); dr = r[1]-r[0]; K = lil_matrix((N, N)); f = np.zeros(N)
    for i in range(1, N-1): K[i, i-1] = 1/dr**2-1/(2*dr*r[i]); K[i, i] = -2/dr**2-1/r[i]**2; K[i, i+1] = 1/dr**2+1/(2*dr*r[i]); f[i] = -(F/(2*math.pi*r[i]) if r[i] < c else 0)/D_
    K[0, 0] = -1/dr+nu/r[0]; K[0, 1] = 1/dr; K[N-1, N-1] = 1/dr+nu/r[-1]; K[N-1, N-2] = -1/dr; p = spsolve(K.tocsr(), f); dp = np.gradient(p, dr)
    return max(abs(D_*(dp+nu*p/r)).max(), abs(D_*(p/r+nu*dp)).max())*6/t**2, abs(np.trapezoid(p, r))
s, w = plate(F, 8.2); s0, w0 = plate(F, 9.0); check("0.3 Nm hand torque: bending of the CD on the cone end of the hub", "at most 10 MPa (polycarbonate yields at about 60)", f"{s:.0f} MPa, free rim moves {w:.1f} mm; with the ring from dia 18: {s0:.0f} MPa, {w0:.1f} mm", s <= 10)
check("clamped wheel transmits", "at least 20 times the 5 mNm of the jet", f"{2*F*.25*10.5:.0f} mNm", 2*F*.25*10.5 > 100)
vol = {n: M[n].volume/1000 for n in M}; mass = 19.4+6.8+3.0+vol["achse"]*7.9+2*vol["cd1"]*1.2+25+15; N = mass/1000*9.81
check("friction of the rod in the slots against a child wheel (2.2 to 3.7 mNm standing still)", "at most 0.7 mNm (old journals dia 10: 1.6)", f"{mass:.0f} g turning, {.15*N*2:.2f} mNm wet (mu 0.15) to {.3*N*2:.2f} mNm dry (mu 0.30); dia 10: {.3*N*5:.2f}", .3*N*2 <= .7)
check("run-out of a CD", "at most 0.5 mm", f"{bore-5+.125+.05:.2f} mm (hub on mandrel {bore-5:.2f}, CD on hub 0.125, rod in its guide ribs 0.05)", bore-5+.175 <= .5)

# ---- 7 slicing
if "--no-slice" not in sys.argv:
    def sl(tag, parts, *a):
        r = subprocess.run([sys.executable, str(SLICE), str(TMP/("s-"+tag)), *map(str, parts), *a], capture_output=True, text=True); l = [x for x in r.stdout.splitlines() if "plate_1" in x]
        if not l: print(r.stdout[-600:], r.stderr[-600:]); return 0, 0, "?"
        w = l[0].split(); return float(w[1]), float(w[3]), w[w.index("support")+1]
    S = OUT/"stl"; BENCH = [x for v in ("bottom_shell_layers=8", "inner_wall_speed=200", "internal_solid_infill_speed=200", "wall_generator=arachne") for x in ("--set", v)]; L8 = BENCH+["--set", "wall_loops=8"]; LOOPS = {"Antriebswelle": 8, "Spannmutter": 4, "Zahnrad Generator": 8}      # settings of ../../plates.json
    for n, k in LOOPS.items(): h, g, su = sl(n, [S/f"{n}.stl"], *BENCH, "--set", f"wall_loops={k}"); check(f"slicing {n}, {k} wall loops", "no support", f"{h:.2f} h, {g:.1f} g, support {su}", su == "0%")
    HUB = ["--set", "brim_type=outer_only", "--set", "brim_width=3", "--set", "brim_object_gap=0"]
    h, g, su = sl("nabe1", [S/"Nabe.stl"], *HUB); check("slicing one hub, outer brim 3 mm, brim gap 0", "no support", f"{h:.2f} h, {g:.1f} g, support {su}", su == "0%")
    h, g, su = sl("nabe20", [S/"Nabe.stl"], "--copies", "20", *HUB); check("20 hubs on one plate, outer brim 3 mm, brim gap 0", "at most 8 min and 5 g each", f"{h:.2f} h, {g:.1f} g = {h*3:.1f} min and {g/20:.1f} g each, support {su}", h*3 <= 8 and g/20 <= 5 and su == "0%")
    sl("nabe20tp", [S/"Nabe.stl"], "--copies", "20", *HUB, "--set", "enable_arc_fitting=0"); L1 = layer(TMP/"s-nabe20tp"/"plate_1.gcode", .2)
    lines = lambda L: unary_union([LineString([a, b]).buffer(w/2, quad_segs=6) for _, a, b, w in L])
    def pieces(L, grow=.08): u = lines(L).buffer(grow).buffer(-grow); return list(getattr(u, "geoms", [u]))          # lines up to 0.16 mm apart run together: the first layer is squeezed out by about 0.15 mm, that is what the foot compensation of the slicer is for
    feet, part, brim = pieces(L1), pieces([l for l in L1 if "rim" not in l[0]]), pieces([l for l in L1 if "rim" in l[0]]); L2 = pieces(layer(TMP/"s-nabe20tp"/"plate_1.gcode", .4)); mid = lambda f: np.array(Polygon(f.exterior).centroid.coords[0]); rad = lambda f, q: np.hypot(*(np.array(q.coords)-mid(f)).T)
    rb = max(rad(f, f.exterior).max() for f in feet); over = min(rad(l, l.exterior).mean()-min(rad(b, b.interiors[0]).mean() for b in brim if np.hypot(*(mid(b)-mid(l))) < 1) for l in L2)
    check("first layer of the 20 hubs", "20 feet, brim and hub joined, each at least 200 mm2, brim inside the 22 mm flange", f"{len(feet)} feet of {min(f.area for f in feet):.0f} to {max(f.area for f in feet):.0f} mm2 (hub alone {np.mean([f.area for f in part]):.0f} mm2), brim up to dia {2*rb:.1f} mm", len(feet) == 20 and min(f.area for f in feet) >= 200 and 2*rb < 22)
    check("second layer of the hubs lies on the edge of the brim", "at least 0.2 mm all around (0.13 mm with the standard brim gap)", f"{over:.2f} mm", over >= .2)
    p3 = [S/"Antriebswelle.stl", S/"Spannmutter.stl", S/"Zahnrad Generator.stl"]; h, g, su = sl("satz", p3, *L8); check("bench set (shaft, nut, pinion) on one plate, all with 8 wall loops", "at most 1.5 h", f"{h:.2f} h, {g:.0f} g, support {su}", h <= 1.5)
    h, g, su = sl("satz2", p3*2, *L8); print("     two bench sets on one plate:", f"{h:.2f} h, {g:.0f} g")
    for n, z in (("Antriebswelle", 50), ("Zahnrad Generator", 12)): sl("tp"+str(z), [S/f"{n}.stl"], *L8, "--set", "enable_arc_fitting=0")
    q = {}
    for z in (50, 12): o, _ = printed_outline(TMP/f"s-tp{z}"/"plate_1.gcode", 4.2); c = o.centroid; q[z] = translate(o, -c.x, -c.y).simplify(.003)
    t = mesh(q[12], q[50], 39.0, 25); check("mesh simulation with the printed lines of the slicer", "no jam, play 0.30 to 0.75 mm, error under 0.1 deg", "JAM" if t is None else f"play {t[1]:.2f} to {t[2]:.2f} mm, error {t[0]:.3f} deg", t is not None and t[0] < .1 and t[1] > .3 and t[2] < .75)
    def hole(z, path): u = unary_union([LineString([a, b]).buffer(w/2, quad_segs=8) for _, a, b, w in layer(path, z)]); c = Polygon(max(getattr(u, "geoms", [u]), key=lambda k: k.area).exterior).centroid; return 2*u.distance(c)
    gp = TMP/"s-tp50"/"plate_1.gcode"; b = [hole(z, gp) for z in (6.2, 40.2, 55.4, 64.2)]
    check("bore of the shaft as the slicer lays it, before shrinkage", "crush ribs 3.95, free 4.5, guide ribs 4.1, free 4.5, each +-0.1", ", ".join(f"{v:.2f}" for v in b), all(abs(v-e) <= .1 for v, e in zip(b, (3.95, 4.5, 4.1, 4.5))))
    def solid(path, z, r1, out, cy=0.):
        """as sliced: thickness of the closed ring of lines around the bore, share of the part inside `out` that is not solid (sparse infill counts as open)"""
        Q = [q for q in layer(path, z)]; u = unary_union([LineString([a, b]).buffer(w/2+.02, quad_segs=6) for f, a, b, w in Q if f != "Sparse infill"]); e = unary_union([LineString([a, b]).buffer(w/2, quad_segs=4) for _, a, b, w in Q]); c = Polygon(max(getattr(e, "geoms", [e]), key=lambda k: k.area).exterior).centroid
        t = next((r for r in np.arange(r1+.2, out, .05) if Point(c).buffer(r).difference(Point(c).buffer(r1)).difference(u).area > .6), out)-r1; d = Point(c).buffer(out).difference(Point(c).buffer(r1)); return t, 100*d.difference(u).area/d.area
    q = [solid(gp, z, 2.3, 7.) for z in (2.2, 3.2, 4.2, 5.2)]; check("shaft: solid ring of lines around the three crush ribs, layers 2.2 to 5.2", "at least 3 mm (1.65 with 4 wall loops)", ", ".join(f"{a:.2f}" for a, _ in q)+" mm", min(a for a, _ in q) >= 3)
    q = [solid(gp, z, 2.3, 6.9)[1] for z in (8.2, 12.2, 18.2)]; check("shaft: tube above the gear", "solid, at most 2 % open", ", ".join(f"{a:.1f} %" for a in q), max(q) <= 2)
    q = [solid(TMP/"s-tp12"/"plate_1.gcode", z, 1.3, 6.)[1] for z in (2.2, 4.2, 6.2)]; check("small gear: body below the teeth", "solid, at most 2 % open (about 30 % with 4 wall loops)", ", ".join(f"{a:.1f} %" for a in q), max(q) <= 2)
print(f"\n{sum(o for o, *_ in R)} of {len(R)} checks passed"); (HERE/"results.txt").write_text("\n".join(f"{'PASS' if o else 'FAIL'} | {n} | expected {e} | measured {m}" for o, n, e, m in R)+"\n")
