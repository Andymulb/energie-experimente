# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.5.5", "trimesh==5.2.6", "manifold3d==4.0.0", "shapely==2.2.0", "mapbox_earcut==2.1.0", "networkx==3.7", "scipy==1.18.1"]
# ///
"""Shapes of the water in the three screws of the film, calculated with a level surface (no fluid solver).

usage: uv run simulate.py OUT.npz        (scene.py starts this by itself if the file is missing)

Why this is exact for slow turning: turning a helix by phi is the same as pushing it along its axis by lead * phi / 360. So the shape of the water in one
turn never changes, it only travels along the axis. The surface level is the lower one of two overflow heights: the crest over which water runs back round
the core into the lower turn, and the lowest point of the lip. Only at the ends of the screw the shape changes, there it is calculated in small steps.

Every mesh has its origin on the axis, at the place where the trough root is straight below the axis (b = 0), and stands in room coordinates (z up), mm.
Written meshes: gap to the walls so that water and plastic never lie in the same plane. Printed volumes: without gap."""
import math, sys
import numpy as np, trimesh, manifold3d as m3, mapbox_earcut as ec
from shapely.geometry import Polygon

LEAD, TIP = 36.0, (17.185, 28.967, .63)
AXIS_Z, END = 14.6, 126.0                       # height of the axis at the start of the trough, end of the trough along the axis
CUT = .25                                       # the cut half of the water starts this far behind the cut plane

def kit_section():
    """Inside of the trough of the kit as (radius, distance along the axis), from build.py: core 11, fillet 2, 45 degree floor, wall, 45 degree lip."""
    t = np.radians(np.linspace(180, 315, 14)); s0 = 1.782 + 2 + 2 * math.sqrt(2)
    return [(13 + 2 * math.cos(a), s0 + 2 * math.sin(a)) for a in t] + [(21.74, 12.522), (21.74, 23.522), (16.74, 28.522), (16.74, 41.74), (11, 36)]

def floor_height(sec, lead, tilt, B):
    """Lowest point of the section at every angle b (radians), relative to the origin of the pocket."""
    P = np.array(sec); th = math.radians(tilt); return np.array([((P[:, 1] + lead * b / (2 * math.pi)) * math.sin(th) - P[:, 0] * math.cos(b) * math.cos(th)).min() for b in B])

def level(sec, lead, tilt, tip=None):
    """Full pocket: surface level and wet range of b in radians."""
    B = np.radians(np.arange(-300, 301, .5)); fl = floor_height(sec, lead, tilt, B); th = math.radians(tilt); s0 = lead * B / (2 * math.pi)
    i = int(np.argmin(np.where(abs(B) < 2.2, fl, 1e9))); j = i
    while j and fl[j - 1] >= fl[j]: j -= 1
    k = i
    while k < len(B) - 1 and fl[k] < fl[j]: k += 1
    W = fl[j]
    if tip: W = min(W, ((tip[1] + s0[j:k]) * math.sin(th) - tip[0] * np.cos(B[j:k]) * math.cos(th)).min() + tip[2])
    return W, B[j], B[k], B[i]

def solid(sec, lead, tilt, W, b0, b1, gap=0., end=None, step=2.):
    """Water in the trough from b0 to b1 (radians) up to the level W. end: trough cut off flat, measured from the origin of the pocket."""
    th = math.radians(tilt); ax, dn, y = np.array([math.cos(th), 0, math.sin(th)]), np.array([math.sin(th), 0, -math.cos(th)]), np.array([0, 1., 0])
    q = np.array(Polygon(sec).buffer(-gap).exterior.coords)[:-1]; n = len(q); m = max(3, int(round((b1 - b0) / math.radians(step))) + 1); B = np.linspace(b0, b1, m)
    V = np.array([ax * (s + lead * b / (2 * math.pi)) + r * (math.cos(b) * dn + math.sin(b) * y) for b in B for r, s in q])
    F = [f for i in range(m - 1) for a in range(n) for c in [(a + 1) % n] for f in ([i*n+a, i*n+c, i*n+n+c], [i*n+a, i*n+n+c, i*n+n+a])]
    t = ec.triangulate_float64(q, np.array([n], np.uint32)).reshape(-1, 3); T = trimesh.Trimesh(V, np.vstack([F, t[:, ::-1], t + (m - 1) * n]), process=False); trimesh.repair.fix_normals(T)
    M = m3.Manifold(m3.Mesh(T.vertices.astype(np.float32), T.faces.astype(np.uint32))).trim_by_plane([0, 0, -1.], -(W - gap * .2))
    if end is not None: M = M.trim_by_plane(list(-ax), -end)
    parts = M.decompose(); return max(parts, key=lambda p: p.volume()) if parts else M

out = {"section": np.array(kit_section())}
def put(name, M):
    m = M.to_mesh(); out[name + "_v"] = np.array(m.vert_properties)[:, :3].astype(np.float32); out[name + "_f"] = np.array(m.tri_verts).astype(np.int32)
def half(M): return M.trim_by_plane([0, 1, 0], CUT)
ml = lambda M: M.volume() / 1000

def kit():
    sec = kit_section()
    # A: one full pocket for every inclination of shot 6
    tilts = np.arange(35, 55.01, .25); vol = []
    for i, d in enumerate(tilts):
        W, b0, b1, _ = level(sec, LEAD, d, TIP); vol.append(ml(solid(sec, LEAD, d, W, b0, b1))); M = solid(sec, LEAD, d, W, b0, b1, .2); put(f"tilt{i}", half(M))
        if d == 35: put("full", M); out["full_W"] = W; out["full_range"] = np.degrees([b0, b1]); print(f"full pocket: level {W:.2f}, wet from {math.degrees(b0):.0f} to {math.degrees(b1):.0f} deg")
        if d % 5 == 0: print(f"A  tilt {d:.0f} deg: {vol[-1]:.2f} ml, level {W:.2f} mm")
    out["tilts"], out["tilt_ml"] = tilts, np.array(vol)
    # B: the pocket at the top end, crank angle 240 to 390 (pour heights from archimedische-schraube/checks/results.txt)
    W, b0, b1, _ = level(sec, LEAD, 35, TIP); s35 = math.sin(math.radians(35)); phis = np.arange(240, 390.1, 1.5); vol = []; want = {240: 6.68, 255: 5.92, 270: 4.70, 285: 3.21, 300: 2.17, 315: 1.68, 330: 1.21, 345: .83, 360: .60, 375: .28, 390: .10}
    for i, p in enumerate(phis):
        sr = 72 + p / 10; Z = np.interp(p, [240, 255, 270, 285, 300, 390], [72.4, 72.2, 71.3, 69.9, 69.1, 69.1]); w = min(W, Z - AXIS_Z - sr * s35)
        vol.append(ml(solid(sec, LEAD, 35, w, b0, b1, 0, END - sr))); M = solid(sec, LEAD, 35, w, b0, b1, .2, END - sr - .05); put(f"pour{i}", M); put(f"pourhalf{i}", half(M))
        if p in want: print(f"B  crank {p:.0f} deg: {vol[-1]:.2f} ml, results.txt {want[p]:.2f}")
    vol = np.minimum.accumulate(vol); out["pour_phi"], out["pour_ml"] = phis, vol

def hose():
    # G: hose with 7.6 mm bore, centre line at radius 22, 6 turns with a lead of 24 mm, 35 degrees
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; sec = [(22 + 3.8 * math.cos(x), 3.8 * math.sin(x)) for x in a]; lead, tilt = 24., 35; W, b0, b1, bm = level(sec, lead, tilt); s = math.sin(math.radians(tilt))
    print(f"G  hose: {ml(solid(sec, lead, tilt, W, b0, b1)):.2f} ml per turn, level {W:.2f}, wet from {math.degrees(b0):.0f} to {math.degrees(b1):.0f} deg"); put("hose", solid(sec, lead, tilt, W, b0, b1, .35, step=4))
    # lower mouth: while it is under water the hose is filled to the level of the bowl. At sr0 the mouth leaves the water with exactly a full pocket behind it
    sr0 = -lead * math.degrees(b0) / 360; out["hose_sr0"], out["hose_W"] = sr0, W; srs = np.arange(sr0 - 13, sr0, .5); n = []
    for i, sr in enumerate(srs):
        w = W + (sr0 - sr) * s; start = -2 * math.pi * sr / lead; B = np.radians(np.arange(-300, 301, .5)); fl = floor_height(sec, lead, tilt, B); k = int(np.argmin(abs(B - bm)))
        while k < len(B) - 1 and fl[k] < w and B[k] < math.radians(178): k += 1
        M = solid(sec, lead, tilt, w, start, B[k], .35, step=4) if start < B[k] - .1 else m3.Manifold(); ok = M.volume() > 5; n.append(ok); put(f"scoop{i}", M if ok else m3.Manifold())
    out["scoop_sr"] = srs
    # upper mouth: b_end is the angle of the hose end seen from the pocket, it comes closer while the pipe turns
    ends = np.arange(math.degrees(b1), math.degrees(bm), -3.); vol = []; full = ml(solid(sec, lead, tilt, W, b0, b1))
    for i, e in enumerate(ends):
        w = min(W, floor_height(sec, lead, tilt, [math.radians(e)])[0] + .01); M0 = solid(sec, lead, tilt, w, b0, math.radians(e), 0, step=4); vol.append(ml(M0)); put(f"drip{i}", solid(sec, lead, tilt, w, b0, math.radians(e), .35, step=4))
    out["drip_end"], out["drip_ml"] = ends, np.minimum.accumulate(vol); print(f"   {len(ends)} steps at the upper mouth, from {vol[0]:.2f} to {vol[-1]:.2f} ml of {full:.2f}")

def big():
    # G: screw of 2 m, core 1.08 m, three flights, lead 2 m, 30 degrees. One chamber is a third of the lead. Model scale 20 mm = 1 m
    k = 20 / 1000; sec = [(540 * k, 0), (1000 * k, 0), (1000 * k, 640 * k), (540 * k, 640 * k)]; lead, tilt = 40., 30; W, b0, b1, bm = level(sec, lead, tilt)
    print(f"G  big screw: {solid(sec, lead, tilt, W, b0, b1).volume() * 50 ** 3 / 1e6:.0f} litres in one chamber, level {W:.2f} mm in the model, wet from {math.degrees(b0):.0f} to {math.degrees(b1):.0f} deg"); put("big", solid(sec, lead, tilt, W, b0, b1, .12)); out["big_W"] = W
    # upper end: from the moment when its surface is as high as the upper canal. x is the way since then
    xs = np.arange(0, 40.1, .5); L0 = 0
    V = out["big_v"]; ax = np.array([math.cos(math.radians(tilt)), 0, math.sin(math.radians(tilt))]); L0 = float((V @ ax).max()); out["big_reach"] = L0
    for i, x in enumerate(xs):
        w = W - x * math.sin(math.radians(tilt)); M = solid(sec, lead, tilt, w, b0, b1, .12, L0 - x) if x < L0 + 25 else m3.Manifold(); put(f"bigend{i}", M if M.volume() > 3 else m3.Manifold())
    out["bigend_x"] = xs; print(f"   highest reach of a full chamber along the axis {L0:.1f} mm, volumes at the end", [round(float(len(out[f'bigend{i}_f']))) for i in (0, 20, 40, 60, 80)])

if __name__ == "__main__":
    kit(); hose(); big(); np.savez_compressed(sys.argv[1], **out); print("written", len(out), "arrays")
