# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "networkx==3.5", "opencv-python-headless==4.13.0.92"]
# ///
"""Reads the sliced plates line by line. Three questions:
1  Is there a way for water through the plastic? Every line is drawn with its width on a grid of 0.025 mm. Everything not covered by a line, layer upon layer, is
   followed from the water in channel and cups. If it reaches the outside, there is a gap. Then again with every line made narrower, until it leaks.
2  How well are window, walls and roof covered, and is there enough plastic to fill them?
3  Which strands hang free, that is, have no line of the layer below within 0.1 mm of their middle, and over what length?
usage: uv run checks/tight.py FOLDER_WITH_GCODE [--quick]        (plates and settings from plates.json)"""
import collections, math, pathlib, sys
import cv2, numpy as np, trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import gcode as G

P, SHIFT = 0.025, 6
cv2.setNumThreads(1)
disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))


def drawing(lines, T, frame, less=0.0):
    """what the lines cover, as 0 and 1. The drawing program fills up to half a cell too much on each side, therefore one cell is taken off the width"""
    x0, y0, nx, ny = frame; im = np.zeros((ny, nx), np.uint8); k = 1 << SHIFT
    for _, _, a, b, w, *_ in lines:
        (ax, ay), (bx, by) = T(a), T(b); ax, ay, bx, by = (ax-x0)/P-.5, (ay-y0)/P-.5, (bx-x0)/P-.5, (by-y0)/P-.5; r = max((w-less)/2/P-.5, .5); l = math.hypot(bx-ax, by-ay)
        if l > 0:
            ux, uy = (bx-ax)/l*r, (by-ay)/l*r; cv2.fillConvexPoly(im, np.round(np.array([(ax-uy, ay+ux), (bx-uy, by+ux), (bx+uy, by-ux), (ax+uy, ay-ux)])*k).astype(np.int32), 1, cv2.LINE_8, SHIFT)
        for cx, cy in ((ax, ay), (bx, by)): cv2.circle(im, (round(cx*k), round(cy*k)), round(r*k), 1, -1, cv2.LINE_8, SHIFT)
    return im


def section(mesh, z, frame):
    """the solid of the drawing at height z, as 0 and 1"""
    x0, y0, nx, ny = frame; acc = np.zeros((ny, nx), np.uint8); s = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    for loop in s.discrete if s else []:
        one = np.zeros((ny, nx), np.uint8); cv2.fillPoly(one, [np.round(((loop[:, :2]-[x0, y0])/P-.5)*(1 << SHIFT)).astype(np.int32)], 1, cv2.LINE_8, SHIFT); acc ^= one
    return acc


def water_cells(cad, mouth, frame):
    """channel and cups in one layer: what is not solid, but closed in by it when the mouths are shut"""
    shut = cad.copy()
    for y in np.where(mouth)[0]:
        x = np.flatnonzero(cad[y])
        if len(x): shut[y, x[0]:x[-1]+1] = 1
    air = cv2.copyMakeBorder(1-shut, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1); cv2.floodFill(air, None, (0, 0), 0)
    hollow = air[1:-1, 1:-1]*(1-cad); lab = cv2.connectedComponents(hollow, connectivity=4)[1]; middle = lab[round(-frame[1]/P), round(-frame[0]/P)-160:round(-frame[0]/P)+160]
    if abs(frame[1]) > 100 and hollow.sum()*P*P > 0 and (middle > 0).all(): hollow[lab == middle[0]] = 0      # the pocket between rails and cups on the back lies outside
    return cv2.erode(hollow, disc(8)).astype(bool)


def leaks(layers, wet, mouth, T, tops, frame, less):
    """follows the uncovered cells from the water. Returns the height and place where water first touches a cell that belongs to the outside, or None"""
    offset, a_, b_, water, outside, before, place = 1, [], [], set(), set(), None, {}
    for k in range(len(tops)):
        free = 1-drawing(layers[k], T, frame, less); free[mouth] = 0
        count, lab, stats, _ = cv2.connectedComponentsWithStats(free, connectivity=4, ltype=cv2.CV_32S); lab = np.where(lab > 0, lab+offset, 0)
        for i in range(1, count): place[i+offset] = (tops[k], stats[i, 0]*P+frame[0], stats[i, 1]*P+frame[1], stats[i, 4]*P*P)
        inner = np.flatnonzero(~mouth); outside.add(int(lab[inner[len(inner)//2], 0]))
        if k in (0, len(tops)-1): outside |= set(np.unique(lab).tolist())                     # below the first layer and above the last one is outside
        water |= set(np.unique(lab[wet[k]]).tolist())
        if before is not None:
            both = (lab > 0) & (before > 0); pair = np.unique(lab[both].astype(np.int64)*(1 << 32)+before[both]); a_ += (pair >> 32).tolist(); b_ += (pair & 0xffffffff).tolist()
        before, offset = lab, offset+count
    water.discard(0); outside.discard(0); m = coo_matrix((np.ones(len(a_), bool), (a_, b_)), shape=(offset+1, offset+1)); _, comp = connected_components(m, directed=False)
    bad = {comp[i] for i in water} & {comp[i] for i in outside}
    if not bad: return None
    small = sorted((v for i, v in place.items() if comp[i] in bad and v[3] < 20), key=lambda v: v[0]); return small[:4]


def main(folder, quick):
    for i in range(len(G.SPEC["plates"])):
        part, deg, bx, by = G.plate(G.SPEC, i); m = trimesh.load(G.KIT/part["stl"]); m.merge_vertices(); T = G.to_part(m, deg, bx, by); lo, hi = m.bounds
        lines, travel, tops = G.read(pathlib.Path(folder)/f"plate_{i+1}.gcode"); layers = [[] for _ in tops]
        for q in lines: layers[q[0]].append(q)
        frame = (lo[0]-1, lo[1]-1, int((hi[0]-lo[0]+2)/P), int((hi[1]-lo[1]+2)/P)); x0, y0, nx, ny = frame; ys = np.arange(ny)*P+y0
        mouth = ys > hi[1]-2.0
        if part["name"] == "Teslaventil": mouth |= ys < lo[1]+2.0
        out = np.array([T(q[3]) for q in lines if "Outer" in q[1]])
        print(f"\n== {part['name']}: {len(tops)} layers, {len(lines)} lines\n   middle of the outer lines x {out[:, 0].min():.2f} to {out[:, 0].max():.2f}, y {out[:, 1].min():.2f} to {out[:, 1].max():.2f}; part x {lo[0]:.2f} to {hi[0]:.2f}, y {lo[1]:.2f} to {hi[1]:.2f}", flush=True)
        cads = [section(m, z-0.1, frame) for z in tops]; wet = [water_cells(c, mouth, frame) if z > 1.0 else np.zeros_like(c, bool) for c, z in zip(cads, tops)]      # below 1 mm the closed-in cells are the letters, open to the outside
        # ---- 1 ways for the water
        for less in (0.0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.15)[:2 if quick else 9]:
            bad = leaks(layers, wet, mouth, T, tops, frame, less)
            print(f"   lines {less:.2f} mm narrower than sliced: " + ("no way out" if not bad else "WATER FINDS A WAY OUT, first spots " + ", ".join(f"z {z:.1f} x {x:.1f} y {y:.1f} ({a:.2f} mm2)" for z, x, y, a in bad)), flush=True)
            if bad: break
        # ---- 2 cover, 3 free strands
        rows, strands, below, worst = collections.defaultdict(list), collections.defaultdict(list), None, collections.defaultdict(lambda: (0,))
        for k, z in enumerate(tops):
            got, cad = drawing(layers[k], T, frame), cads[k]; core = cv2.erode(cad, disc(6)); gap = core & (1-got)
            count, lab, stats, _ = cv2.connectedComponentsWithStats(gap, connectivity=4); wide = 2*cv2.distanceTransform(gap, cv2.DIST_L2, 5).max()*P
            vol = sum(math.dist(q[2], q[3])*(q[4]-0.2*(1-math.pi/4)) for q in layers[k])
            zone = "window, layers 1 to 5" if z < 1.05 else "beside the channel" if z < 4.45 else "roof of the channel" if z < 5.65 else "cups and rails"
            big = stats[1:, 4].max()*P*P if count > 1 else 0; rows[zone].append((gap.sum()/max(core.sum(), 1), big, wide, vol/(cad.sum()*P*P)))
            if count > 1: j = 1+int(stats[1:, 4].argmax()); worst[zone] = max(worst[zone], (big, z, stats[j, 0]*P+x0, stats[j, 1]*P+y0))
            if below is not None:
                for q in layers[k]:
                    (ax, ay), (cx, cy) = T(q[2]), T(q[3]); L = math.hypot(cx-ax, cy-ay)
                    if L < 0.3: continue
                    t = np.arange(0, L, 0.05); X, Y = ax+(cx-ax)*t/L, ay+(cy-ay)*t/L; free = below[np.clip(((Y-y0)/P).astype(int), 0, ny-1), np.clip(((X-x0)/P).astype(int), 0, nx-1)] == 0
                    d = np.diff(np.r_[0, free.astype(int), 0])
                    for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
                        if (b-a)*0.05 >= 0.3: strands[round(z, 1), q[1]].append(((b-a)*0.05, X[a], Y[a], round(q[6])))
            below = cv2.dilate(got, disc(4))
        for zone, r in rows.items():
            r = np.array(r); w = worst[zone]; print(f"   {zone:22s} not covered: {100*r[:, 0].max():.3f} % of a layer at most, largest spot {r[:, 1].max():.3f} mm2, widest {r[:, 2].max():.2f} mm" + (f" (largest at z {w[1]:.1f}, x {w[2]:.1f}, y {w[3]:.1f})" if len(w) > 1 else "") + f"; plastic laid / drawn {r[:, 3].min():.3f} to {r[:, 3].max():.3f}")
        print("   free strands of 0.3 mm or more: layer top, kind, number, median, 95 %, longest; where the longest begins; speed")
        for (z, f), v in sorted(strands.items()):
            q = np.array([s[0] for s in v]); w = max(v)
            if q.max() >= 0.8: print(f"     z {z:4.1f} {f:22s} {len(q):5d}  {np.median(q):5.2f} {np.percentile(q, 95):5.2f} {q.max():5.2f} mm   x {w[1]:6.1f} y {w[2]:6.1f}, {w[3]} mm/s")
        way = [0.0, 0.0]
        for k, a, b, back in travel:
            if not 1.0 < tops[k] <= 4.6: continue
            (ax, ay), (cx, cy) = T(a), T(b); L = math.hypot(cx-ax, cy-ay); t = np.arange(0, L, 0.1); X, Y = ax+(cx-ax)*t/max(L, 1e-9), ay+(cy-ay)*t/max(L, 1e-9)
            way[back] += wet[k][np.clip(((Y-y0)/P).astype(int), 0, ny-1), np.clip(((X-x0)/P).astype(int), 0, nx-1)].sum()*0.1
        print(f"   nozzle moving across the open channel or cup up to z 4.6 (possible hairs): {way[0]:.0f} mm without retraction, {way[1]:.0f} mm with retraction", flush=True)


def selftest():
    """two parallel lines 0.45 mm wide with their middles 0.42 mm (touching) and 0.50 mm (slit of 0.05 mm) apart, straight and at an angle: the slit must be seen, the touching pair must be closed"""
    seen = []
    for ang in (0, 17, 45, 90):
        for d in (0.42, 0.50):
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); q = lambda u, v: (5+u*c-v*s, 5+u*s+v*c)
            im = drawing([(0, "", q(-4, v), q(4, v), 0.42+0.03) for v in (0, d)], lambda p: p, (0, 0, 400, 400)); lo, hi = [np.array(q(u, d/2))/P for u in (-2, 2)]; t = np.linspace(0, 1, 400)[:, None]; at = (lo+(hi-lo)*t).astype(int); seen.append((d, im[at[:, 1], at[:, 0]].mean()))
    print("test of the method, covered share between two lines that overlap by 0.03 mm and that leave a slit of 0.05 mm:", " ".join(f"{100*v:.0f}%" for d, v in seen if d < 0.45), "and", " ".join(f"{100*v:.0f}%" for d, v in seen if d > 0.45))


if __name__ == "__main__":
    selftest(); main(sys.argv[1], "--quick" in sys.argv)
