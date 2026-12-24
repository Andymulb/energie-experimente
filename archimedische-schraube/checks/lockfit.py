"""lockfit.py DIR [growth] : the lock of the upper bearing, checked on sections of the real meshes square to the screw axis.
How far can the journal be lifted at every turning angle until it meets the rigid lips? growth = every printed face stands that much further out."""
import sys, math, json, subprocess, pathlib, numpy as np, trimesh, shapely
from shapely import affinity
from shapely.geometry import Polygon, box
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
D = pathlib.Path(sys.argv[1]); gr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.; CA, SA = math.cos(math.radians(35)), math.sin(math.radians(35)); ax, e = np.array([CA, 0, SA]), np.array([-SA, 0, CA])
SC = find_apps.solidcraft(); P = {q["name"]: q["value"] for q in json.loads(subprocess.run([SC, "eval", "--in", str(D/"Archimedische Schraube.sc")], capture_output=True, text=True).stdout)["params"]}; AH, s0 = P["axis_h"], P["bearing_s"]
B, S = trimesh.load(D/"Becken.w.stl"), trimesh.load(D/"Schraube.w.stl")
def cut(m, s):
    c = m.section(plane_origin=np.array([0, 0, AH])+ax*s, plane_normal=ax); g = Polygon()
    for p in c.discrete:
        q = Polygon(np.c_[p[:, 1], (p-[0, 0, AH])@e]).buffer(0); g = g.symmetric_difference(q)
    return g
win = box(-20, -16, 20, 12); hs = np.arange(-1, 12.01, .05)
class Sec:
    def __init__(self, s, shift=0.):
        self.b = cut(B, s).intersection(win).buffer(gr); q = cut(S, s-shift).buffer(0); self.s = shapely.simplify(q.buffer(gr/2), .003)
    def ov(self, roll, h, y=0.): return self.b.intersection(affinity.translate(affinity.rotate(self.s, -roll, origin=(0, 0)), y, h)).area      # roll clockwise seen from the crank
rig = [Sec(s) for s in np.arange(s0+1.0, s0+4.55, .5)]
def lift(roll):
    """highest place the journal reaches from its seat without cutting more than 0.02 mm2 anywhere, sideways play used"""
    ys = (0, .1, -.1, .2, -.2, .3, -.3); h = seat+.02
    while h < 11:
        if not any(all(q.ov(roll, h+.1, y) < .02 for q in rig) for y in ys): return h
        h += .1
    return 99.
seat = min(h for h in hs if all(q.ov(0, h) < .02 for q in rig)); print("growth %.2f mm: journal rests %.2f mm below the axis of the seat" % (gr, -seat))
turn = max(max(q.ov(r, seat+.02) for q in rig) for r in range(0, 360, 5)); print("seated journal over a full turn: largest overlap with seat and lips %.3f mm2" % turn)
A = sorted(set(list(range(0, 360, 10))+[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 172, 173, 174, 175, 176, 177, 178, 179, 181, 182, 183, 184, 185, 186, 187, 188])); L = {r: lift(r) for r in A}
print("angle of the crank (0 = down, 180 = up), free lift:", "  ".join("%d %s" % (r, "OUT" if L[r] > 90 else "%.1f" % L[r]) for r in A)); out = [r for r in A if L[r] > 90]; lock = [L[r]-seat for r in A if L[r] < 90 and min(r % 180, 180-r % 180) >= 15]
print("comes out only at", out, "| play when locked: up to %.2f mm" % max(lock))
arms = [Sec(s) for s in np.arange(s0+6.5, s0+P["bearing_len"]-.3, 1.)]; first = next(h for h in hs if h > seat and any(q.ov(90, h) > .01 for q in arms)); print("spring noses touch after %.2f mm of lift; free of the noses at rest: %s" % (first-seat, all(q.ov(r, seat) < .005 for q in arms for r in range(0, 360, 15))))
ok = turn < .03 and all(r in out for r in (0, 1, 2, 3, 177, 178, 179, 180, 181, 182, 183)) and all(min(r % 180, 180-r % 180) <= 14 for r in out) and max(lock) < 2.6; print("PASS" if ok else "FAIL", "lock: turns freely, blocked at every angle except crank straight up or down"); sys.exit(not ok)
