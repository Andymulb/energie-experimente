"""voids.py PART.stl GCODE [becken|schraube] : what is not filled inside the part? Printed lines (true width) are subtracted from the section of the part, layer by layer.
becken: cavities behind the water walls (floor corner, walls, duct along brook and bowl) and number of solid layers in the floor; schraube: skin under water"""
import sys, numpy as np, trimesh, shapely
from shapely.geometry import Polygon
from gcread import read, C, F, FEAT
def sections(m, zs):
    out = []
    for s in m.section_multiplane([0, 0, 0], [0, 0, 1], zs):
        P = Polygon()
        if s is not None:
            T = s.metadata["to_3D"]; R = [shapely.make_valid(Polygon(np.asarray(l)@T[:2, :2].T+T[:2, 3])) for l in s.discrete if len(l) >= 4]
            for g in sorted(R, key=lambda g: -g.area): P = P.symmetric_difference(g)
        out.append(P)
    return out
def printed(q): return shapely.union_all(shapely.buffer(shapely.linestrings(np.stack([q[:, 3:5], q[:, 5:7]], 1)), q[:, C["w"]]/2, quad_segs=4)) if len(q) else Polygon()
stl, gfile, what = sys.argv[1:4]; m = trimesh.load(stl, force="mesh"); m.apply_translation([0, 0, -m.bounds[0][2]]); s, h = read(gfile); o = [k for k in np.unique(s[:, C["obj"]]) if k >= 0]; s = s[(s[:, C["obj"]] == o[0]) & (s[:, C["feat"]] != F["Brim"])].copy()
# one part, only shifted (or turned by 90 deg steps) by the slicer: fit the outer wall box and the outline
k = s[:, C["feat"]] == F["Outer wall"]; X = np.r_[s[k][:, 3:5], s[k][:, 5:7]]; lo, hi = m.bounds[0][:2], m.bounds[1][:2]; best = None; zl = 30.; S1 = sections(m, [zl])[0]; q = s[np.abs(s[:, 1]-zl-.1) < .11]
for a in range(4):
    R = np.array([[0, -1], [1, 0]]); Q = np.linalg.matrix_power(R, a); Y = X@Q.T; t = (lo+hi)/2-(Y.min(0)+Y.max(0))/2; e = np.abs((Y.max(0)-Y.min(0))-(hi-lo)).max()
    w = q[q[:, C["feat"]] == F["Outer wall"]]; d = shapely.distance(S1.boundary, shapely.points(w[:, 3:5]@Q.T+t)).mean() if len(w) else 9
    if best is None or d+e < best[0]: best = (d+e, Q, t)
Q, t = best[1:]; s[:, 3:5] = s[:, 3:5]@Q.T+t; s[:, 5:7] = s[:, 5:7]@Q.T+t; print("fit of the outline %.2f mm" % best[0], h.get("total estimated time"), h.get("total filament weight [g]"), "g")
Z = sorted(set(np.round(s[:, 1], 3))); top = 60 if what == "becken" else 40; Z = [z for z in Z if z <= top]; SC = sections(m, [z-.1 for z in Z]); rows = {}; solid = None; x0, y0, x1, y1 = SC[3].bounds
if what == "becken":
    zones = {"floor corner, z < 3.4": (0, 3.4), "walls below the water level": (3.4, 30), "duct along brook and bowl": (30, 56)}; wall = SC[int(np.searchsorted(Z, 15))]; W = max((g for g in getattr(wall, "geoms", [wall])), key=lambda g: g.area); ring = shapely.Polygon(W.exterior); inner = shapely.Polygon(max(W.interiors, key=lambda r: shapely.Polygon(r).area)); core = inner.buffer(-14)          # only what belongs to the outer walls
    for z, sec in zip(Z, SC):
        P = printed(s[np.abs(s[:, 1]-z) < .001]); v = sec.buffer(-.03).difference(P).buffer(-.05).buffer(.05); v = v.difference(core) if z > 1.3 else v; nm = next(n for n, (a, b) in zones.items() if a <= z < b) if z < 56 else None
        if nm is None: continue
        w = max([2*shapely.maximum_inscribed_circle(g, tolerance=.02).length for g in getattr(v, "geoms", [v]) if g.area > .1], default=0); r = rows.setdefault(nm, [0, 0]); r[0] += v.area*.2; r[1] = max(r[1], w)
    for nm, r in rows.items(): print("  %-32s unfilled %.1f mm3, widest %.2f mm" % (nm, *r))
    g = .5; gx, gy = np.meshgrid(np.arange(x0, x1, g), np.arange(y0, y1, g)); pt = shapely.points(gx.ravel(), gy.ravel()); inside = shapely.contains(inner, pt); cnt = np.zeros(inside.sum(), int); run = np.ones(inside.sum(), bool)
    for z in Z[:12]:
        P = printed(s[np.abs(s[:, 1]-z) < .001]); shapely.prepare(P); run &= shapely.contains(P, pt[inside]); cnt += run
    print("  floor inside the walls: solid layers in a row from the bed ->", {int(k): "%.0f mm2" % ((cnt == k).sum()*g*g) for k in np.unique(cnt) if k < 6}, "| at least 6 layers on %.1f %%" % (100*(cnt >= 6).mean()))
else:
    cx, cy = (SC[3].bounds[0]+SC[3].bounds[2])/2, (SC[3].bounds[1]+SC[3].bounds[3])/2; c = shapely.Point(cx, cy); lay = 0
    for z, sec in zip(Z, SC):
        P = printed(s[np.abs(s[:, 1]-z) < .001]); full = P.intersection(c.buffer(10)).area/(np.pi*100)
        if full > .97 and lay == round(z/.2)-1: lay += 1
    P = printed(s[np.abs(s[:, 1]-Z[np.searchsorted(Z, 5.)]) < .001]); a = np.radians(np.arange(0, 360, 2)); th = []
    for b in a: L = shapely.LineString([(cx, cy), (cx+12*np.cos(b), cy+12*np.sin(b))]).intersection(P); th.append(L.length)
    print("  screw: %d solid layers at the lower end = %.1f mm, wall of the hollow core %.2f mm (thinnest place %.2f)" % (lay, lay*.2, np.median(th), min(th)))
