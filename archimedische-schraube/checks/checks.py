"""checks.py DIR [--fast] : checks on the exported meshes DIR/Becken.w.stl and DIR/Schraube.w.stl (both as placed in the design)"""
import sys, math, json, subprocess, pathlib
import numpy as np, trimesh, shapely
from shapely.geometry import Polygon, Point, box
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
np.set_printoptions(precision=2, suppress=True); D = pathlib.Path(sys.argv[1]); fast = "--fast" in sys.argv
SC = find_apps.solidcraft(); GRAMS = (70.0, 43.0)                       # sliced weights, Becken and Schraube
ev = json.loads(subprocess.run([SC, "eval", "--in", str(D/"Archimedische Schraube.sc")], capture_output=True, text=True).stdout); P = {q["name"]: q["value"] for q in ev["params"]}
B, S = trimesh.load(D/"Becken.w.stl"), trimesh.load(D/"Schraube.w.stl"); c, n = math.cos(math.radians(35)), math.sin(math.radians(35)); AH = P["axis_h"]
R = np.array([[n, 0, -c], [0, 1, 0], [c, 0, n]])                       # world -> screw frame (x = straight down at joint angle 0, z = axis)
loc = lambda p: (np.asarray(p)-[0, 0, AH]) @ R.T; wor = lambda q: np.asarray(q) @ R+[0, 0, AH]
res = []
def chk(name, exp, got, ok): res.append((name, exp, got, bool(ok))); print(("PASS " if ok else "FAIL ")+name, "| expected", exp, "| measured", got, flush=True)
print("parameters", {k: round(P[k], 3) for k in ("lead", "turns", "trough_t", "trough_end", "tower_x", "tower_h", "front_h", "back_h", "chan_a", "chan_b", "chan_c", "bearing_s", "crank_s")})
for b in ev["bodies"]: print("body", b["name"], "closed", b["closed"], "volume", round(b["volume_mm3"]/1000, 2), "cm3, shells", b["kernel"]["shells"])
# ---- 2 clearances over a full turn: basin surface against the swept (s, r) silhouette of the screw
sv = loc(np.vstack([S.vertices, trimesh.sample.sample_surface(S, 1200000, seed=1)[0]])); ss, rr = sv[:, 2], np.hypot(sv[:, 0], sv[:, 1])
st = .1; bins = np.arange(ss.min(), ss.max()+st, st); k = np.digitize(ss, bins); rm = np.zeros(len(bins)+2); np.maximum.at(rm, k, rr); rm = rm[1:]
from scipy import ndimage as ni
GS, GR, GV = (-60., 300.), 120., .04; gs = GS[0]+(np.arange(int((GS[1]-GS[0])/GV))+.5)*GV; gr = (np.arange(int(GR/GV))+.5)*GV
def swept(lo, hi):
    """distance grid (s, r) of the space swept by the part of the screw between lo and hi"""
    r_ = np.where((gs >= lo) & (gs < hi), rm[np.clip(((gs-bins[0])/st).astype(int), 0, len(bins)-1)], 0.); r_[(gs < bins[0]) | (gs > bins[-1])] = 0; return (ni.distance_transform_edt(~(gr[None, :] < r_[:, None]))*GV).astype(np.float32)
def look(G, s_, r_): i, j = ((s_-GS[0])/GV).astype(int), (r_/GV).astype(int); ok = (i >= 0) & (i < G.shape[0]) & (j < G.shape[1]); return np.where(ok, G[np.clip(i, 0, G.shape[0]-1), np.clip(j, 0, G.shape[1]-1)], 99.)
bp = np.vstack([B.vertices, trimesh.sample.sample_surface(B, 1500000 if not fast else 300000, seed=2)[0]]); q = loc(bp); x, y, z = bp.T
xw = P["tower_x"]; soc = (q[:, 2] < -1.5) & (x < 12) & (z < 32) & (z > .05); brg = (z > P["tower_h"]-15) & (np.abs(y) < P["clip_w"]+13) & (x < xw-.02) & (q[:, 2] > P["bearing_s"]-.2); floor = np.abs(z) < .05; low = z < -.05
chan = (z > P["brook_z"]-6) & (z < P["tower_h"]) & ~brg & (y < P["back_y"]-.05) & (y > -P["front_y"]+.5) & (x < xw-.1) & (x > P["brook_x"]-1) & (z > 28.5)
cove = (z < 2.05) & (z > .05); wall = ~(soc | brg | floor | chan | cove | low) & (x < xw+.05)
rq = np.hypot(q[:, 0], q[:, 1]); dt = look(swept(0, P["trough_end"]), q[:, 2], rq); dc = look(swept(P["crank_s"], 1e3), q[:, 2], rq)
for nm, m, ex in (("floor", floor, 2.6), ("floor cove", cove, 2), ("walls", wall, 3.7), ("bowl and brook", chan, 2.3), ("bearing block", brg, 2.3), ("socket", soc, 2)):
    i = np.where(m)[0]; j = i[np.argmin(dt[i])]; chk(f"2 turning trough to {nm}", ">= 2.0 mm (planned %.1f)" % ex, "%.2f mm at %s" % (dt[j], np.round(bp[j], 1)), dt[j] >= 2.0-.02)
m = (x > xw+.3) & (z > 5); i = np.where(m)[0]; j = i[np.argmin(dc[i])]; chk("2b turning crank to the tower wall", ">= 9 mm, a 12 mm finger fits (finger.py)", "%.2f mm at %s" % (dc[j], np.round(bp[j], 1)), dc[j] >= 9.0-.02)
i = np.where(brg)[0]; j = i[np.argmin(dc[i])]; print("     crank to the bearing block (bearing, for information): %.2f mm at %s" % (dc[j], np.round(bp[j], 1)))
# ---- 4 brook: normal depth with Manning for the real section
w, cv, lip = P["brook_w"], P["cove"], P["lip_up"]
def sec(h): zz = np.linspace(0, h, 400); wid = np.minimum(zz, cv)+np.minimum(zz, w-cv); A = np.trapezoid(wid, zz); per = math.hypot(1, 1)*(min(h, cv)+min(h, w-cv))+max(0, h-cv)+max(0, h-(w-cv)); return A, per
def depth(Q, i, nM=.011):
    lo, hi = .1, 30
    for _ in range(60):
        h = (lo+hi)/2; A, U = sec(h); v = (A/U/1000)**(2/3)*math.sqrt(i)/nM*1000; lo, hi = (h, hi) if A*v < Q*1000 else (lo, h)
    return h, Q*1000/sec(h)[0]/1000
full = w-cv+lip; i0 = P["brook_slope"]; h, v = depth(15, i0); chk("4 brook slope", ">= 7 %", "%.1f %%" % (100*i0), i0 >= .07); chk("4 brook at 15 ml/s: freeboard", ">= 2 mm", "%.1f mm (depth %.1f of %.1f mm, %.2f m/s)" % (full-h, h, full, v), full-h >= 2)
h2, v2 = depth(15, P["bowl_slope"]); chk("4 bowl channel at 15 ml/s: depth", "<= %.1f mm (lip of the corner)" % full, "%.1f mm" % h2, h2 <= full); chk("4 end of the brook above MAX", ">= 4 mm", "%.1f mm, MAX %.0f" % (P["brook_z"], P["water_max"]), P["brook_z"] >= P["water_max"]+4)
print("     brook at one turn per second (6.5 ml/s): %.1f mm deep" % depth(6.5, i0)[0])
# ---- 6 tipping
mB, mS = GRAMS; cB = B.center_mass; sh = loc(S.triangles_center); ar = S.area_faces; cS = wor([(sh*ar[:, None]).sum(0)/ar.sum()])[0]
sec0 = B.section(plane_origin=[0, 0, B.bounds[0][2]+.02], plane_normal=[0, 0, 1]); hull = shapely.MultiPoint(np.vstack([d[:, :2] for d in sec0.discrete])).convex_hull; zt = B.bounds[0][2]
def water(V):
    """level and centre of V ml in the basin with the screw in it (inner outline minus screw and socket sections)"""
    lev, vol, mom = 0., 0., np.zeros(3); dz = .5; x1, x2, y1, y2, r = -P["low_x"], xw, -P["front_y"], P["back_y"], P["corner_r"]; tub = box(x1+r, y1+r, x2-r, y2-r).buffer(r, quad_segs=32)
    while vol < V*1000:
        zz = lev+dz/2; A = tub
        for M in (S, B):
            s = M.section(plane_origin=[0, 0, zz], plane_normal=[0, 0, 1])
            if s is None: continue
            g = None
            for d in s.discrete:
                if len(d) > 3: p = Polygon(d[:, :2]).buffer(0); g = p if g is None else g.symmetric_difference(p)
            A = A.difference(g)
        a = A.area*dz; vol += a; mom += a*np.array([A.centroid.x, A.centroid.y, zz]); lev += dz
    return lev, mom/vol
g = 9.81e-3
def tip(V, sp):
    if V: lev, cW = water(V); M = mB+mS+V; C = (mB*cB+mS*cS+V*cW)/M
    else: lev, M = 0., mB+mS; C = (mB*cB+mS*cS)/M
    best = {}
    for a in range(0, 360, 5):
        p = wor([[P["crank_r"]*math.cos(math.radians(a)), P["crank_r"]*math.sin(math.radians(a)), sp]])[0]
        for nm, f in (("sideways", (0, -1, 0)), ("sideways", (0, 1, 0)), ("away (+x)", (1, 0, 0)), ("towards the basin (-x)", (-1, 0, 0)), ("down", (0, 0, -1)), ("up", (0, 0, 1))):
            lo, hi = 0., 60.
            for _ in range(40):
                F = (lo+hi)/2; fv = np.array(f)*F; W = np.array([0, 0, -M*g]); N = -(W+fv)[2]
                if N <= 0: hi = F; continue
                mo = np.cross(C-[0, 0, zt], W)+np.cross(p-[0, 0, zt], fv); cop = Point(mo[1]/N, -mo[0]/N); lo, hi = (F, hi) if hull.contains(cop) else (lo, F)
            if nm not in best or lo < best[nm][0]: best[nm] = (lo, a, p[2]-zt)
    return lev, best
mid, end = P["crank_s"]+24.6+P["handle_len"]/2, P["crank_s"]+24.6+P["handle_len"]; show = lambda t: ", ".join("%s %.2f N" % (k, v[0]) for k, v in t.items())
lev, t = tip(220, mid); print("     masses %.0f + %.0f + 220 g, level %.1f mm, foot x %.1f..%.1f y %.1f..%.1f, handle %.0f mm high" % (mB, mS, lev, *[hull.bounds[k] for k in (0, 2, 1, 3)], t["sideways"][2])); print("     force that tips it, 220 ml, middle of the handle:", show(t))
_, t2 = tip(220, end); print("     force that tips it, 220 ml, end of the handle:", show(t2)); _, t3 = tip(0, end); print("     force that tips it, empty, end of the handle:", show(t3))
chk("6 sideways force at the handle that tips it, 220 ml", ">= 0.8 N", "%.2f N" % t["sideways"][0], t["sideways"][0] >= .8); chk("6b hand resting on the end of the handle, 220 ml", ">= 12 N straight down (a child's arm)", "%.1f N" % t2["down"][0], t2["down"][0] >= 12)
# ---- 10 spring arms: stiffness and stress from the finite elements of the real clip (strength.py --clip), scaled with the parameters
K0, SIG0, T0, L0, W0 = 13.73, 2.80, 2.4, 15., 4.7; tt, L, W = P["arm_t"], P["arm_len"], P["bearing_len"]-5.3; kk = K0*(W/W0)*(tt/T0)**3*(L0/L)**3; sg = SIG0*(W0/W)*(T0/tt)**2*(L/L0)
def hold(gr, mu=.3):
    d0 = P["snap"]+1.5*gr; d = np.linspace(0, d0, 400); rj = P["journal_d"]/2; q_ = (rj-d0+d)/rj; t_ = np.sqrt(np.maximum(1-q_**2, 0))/q_; o = (2*kk*d*(t_+mu)/(1-mu*t_)).max(); b_ = math.tan(math.radians(23)); return (o*(P["bearing_s"]+12.1)+26)/(mid+4.5), 2*kk*d0*(b_+mu)/(1-mu*b_), sg*kk*d0/2400
a0, a1 = hold(0), hold(.1); chk("10 strain in the spring arms", "<= 0.8 % as drawn, <= 1.3 % with 0.1 mm print growth", "%.2f %% / %.2f %%" % (100*a0[2], 100*a1[2]), a0[2] <= .0081 and a1[2] <= .013)
chk("10b clip holds the crank in the open position", ">= 2.0 N at the handle", "%.1f N (%.1f N with 0.1 mm growth); push in %.1f to %.1f N" % (a0[0], a1[0], a0[1], a1[1]), a0[0] >= 2.0)
json.dump(res, open(D/"checks.json", "w"), indent=1); print("failed:", [r[0] for r in res if not r[3]])
