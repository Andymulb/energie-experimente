# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "networkx==3.5", "opencv-python-headless==4.13.0.92"]
# ///
"""Two questions about the use of the parts:
1  Do the slits between the lines of the window lie on top of each other from layer to layer? Read from the G-code, over the channel.
2  Which end must be on top while it dries, so that no puddle stays? The hollow is cut into cells of 0.3 mm and flooded from the lower mouth: a cell stays wet if
   every way out leads over a higher place. Surface tension is not in it, so some drops stay either way.
usage: uv run checks/use.py FOLDER_WITH_GCODE"""
import heapq, math, pathlib, sys
import numpy as np, shapely, trimesh
from scipy import ndimage
import gcode as G, tight


def window(folder):
    print("strands of the window over the channel, layers 1 to 5: distance of each strand from the nearest one of the layer below (0 = slits on top of each other, half the spacing = best)")
    for i in range(len(G.SPEC["plates"])):
        part, deg, bx, by = G.plate(G.SPEC, i); m = trimesh.load(G.KIT/part["stl"]); T = G.to_part(m, deg, bx, by); lines, _, tops = G.read(pathlib.Path(folder)/f"plate_{i+1}.gcode")
        print(f" {part['name']}")
        rows = []                                                                          # y of every strand where it crosses the middle of the channel pattern; the strands of both parts run along x
        for k in range(5):
            p = []
            for q in lines:
                if q[0] != k or "infill" not in q[1]: continue
                a, b = T(q[2]), T(q[3])
                if min(a[0], b[0]) <= 0 < max(a[0], b[0]) and abs(a[1]-b[1]) < 0.01: p.append(a[1])
            rows.append(np.sort(p))
        for lo, hi in ((-70, -35), (-35, 0), (0, 35), (35, 70)) if part["name"] == "Teslaventil" else ((-30, -25), (-25, -20), (-20, -15), (-15, -5), (-5, 5), (5, 15)):
            use = [r[(r > lo) & (r < hi)] for r in rows]; out = [f"{np.median(np.abs(b[:, None]-a[None]).min(1)):.2f}" for a, b in zip(rows, use[1:])]
            print(f"   y {lo:3d} to {hi:3d}: spacing {np.median(np.diff(use[2])):.3f} mm, layers 1-2, 2-3, 3-4, 4-5: {', '.join(out)} mm")
        # how much of the window over the channel is open straight through several layers when all lines come out 0.06 mm narrower
        box = (-10, 10, -40, 40) if part["name"] == "Teslaventil" else (-10, 10, -25, 20); P = tight.P; frame = (box[0], box[2], int((box[1]-box[0])/P), int((box[3]-box[2])/P)); free = [1-tight.drawing([q for q in lines if q[0] == k], T, frame, 0.06) for k in range(5)]
        run = lambda n: max(100*np.logical_and.reduce(free[k:k+n]).mean() for k in range(6-n)); print("   lines 0.06 mm narrower, open straight through 1, 2, 3, 4, 5 layers: "+", ".join(f"{run(n):.3f}" for n in range(1, 6))+" % of the area")


def drying(S=0.3):
    m = trimesh.load(G.KIT/"stl/Teslaventil.stl"); m.merge_vertices(); lo, hi = m.bounds; ax = [np.arange(lo[i]-2*S, hi[i]+2*S, S)+S/2 for i in range(3)]; X, Y = np.meshgrid(ax[0], ax[1]); solid = np.zeros((len(ax[2]), *X.shape), bool)
    for k, z in enumerate(ax[2]):
        s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        for loop in s.discrete if s else []: poly = shapely.Polygon(loop[:, :2]); shapely.prepare(poly); solid[k] ^= shapely.contains_xy(poly, X, Y)
    shut = solid.copy(); shut[:, (ax[1] > hi[1]-1) | (ax[1] < lo[1]+1)] = True; lab, _ = ndimage.label(~shut); size = np.bincount(lab.ravel()); size[0] = 0; mid = np.argsort(size)
    hollow = lab == next(i for i in mid[::-1] if i != lab[0, len(ax[1])//2, 0]); print(f"\ndrying: hollow of {hollow.sum()*S**3/1000:.1f} ml in cells of {S} mm")
    for name, sg in (("LEICHT", 1), ("SCHWER", -1)):
        h = hollow if sg > 0 else hollow[:, ::-1]; rows = np.flatnonzero(h.any((0, 2))); level = np.full(h.shape, 10**6); heap = []
        for z, x in np.argwhere(h[:, rows[0]]): level[z, rows[0], x] = rows[0]; heap.append((int(rows[0]), int(z), int(rows[0]), int(x)))
        heapq.heapify(heap)
        while heap:
            v, z, y, x = heapq.heappop(heap)
            for dz, dy, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                p = (z+dz, y+dy, x+dx)
                if h[p] and level[p] == 10**6: level[p] = max(v, p[1]); heapq.heappush(heap, (int(level[p]), *p))
        wet = h & (level > np.arange(h.shape[1])[None, :, None]); _, n = ndimage.label(wet); print(f"   {name} on top: {wet.sum()*S**3/1000:.2f} ml stay as puddles, in {n} places")


if __name__ == "__main__": window(sys.argv[1]); drying()
