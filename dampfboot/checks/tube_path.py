"""Does the bent tube of the Biegehilfe fit? Air to the plastic, sleeves, ends under water, clicking in from above, and the way of the tea light under the coil.
usage: tube_path.py [height of the water at the stern in mm]"""
import collections, sys
import numpy as np, shapely.geometry as sg
from shapely import affinity
from trimesh.proximity import closest_point, signed_distance
from boat import CUP_D, CUP_H, CUP_Z, FELT, FLAME_Y, FLOOR, WAX_Z, legs, mesh, tube

water = float(sys.argv[1]) if len(sys.argv) > 1 else 9.8; m = mesh(); p, _, P = tube(); coil = p[abs(p[:, 1]-FLAME_Y) < 3]
over = p[abs(p[:, 1]-FLAME_Y) < .4]
print(f"coil: lowest turn {over[:, 2].min()-1.5-WAX_Z:.1f} mm over the wax at the wick, wax {WAX_Z:.1f} mm over the keel, tube {P['length']:.0f} mm")
for name, q, s in legs():
    k = q[:, 1] < 78; d = closest_point(m, q[k][::2])[1]-1.5; S = s[k][::2]; at = lambda a, b: d[(S >= a) & (S < b)].min()
    near = S[d < 1.05]; print(f"{name} leg: air to the plastic at least {at(0, 60):.1f} mm up to 60 mm of tube from the coil, {at(60, 70):.1f} up to 70, {at(70, 78):.1f} up to 78; sleeve and holder begin after {near[0]:.0f} mm and end after {near[-1]:.0f} mm")
    print(f"   outlet {water-q[-1, 2]:.1f} mm under water (middle of the tube), lowest point {q[:, 2].min()-1.5:.2f} mm over the table")
low = min(signed_distance(m, p[::4]+[0, 0, dz]).max() for dz in (0,)); block = max(signed_distance(m, p[::4]+[0, 0, dz]).max()+1.5 for dz in np.arange(0, 13, 1.))
print(f"clicked in from above: the bare tube has at least {-block:.2f} mm of air on its whole way down; the sleeve (5.0) is pressed through an opening of 4.3 mm into a round seat of 4.84 mm")
# tea light with its pad, seen along the boat: can it be tilted in sideways under the coil?
s = m.section([0, 1, 0], [0, FLAME_Y, 0]); hull = max((sg.Polygon(q[:, [0, 2]]) for q in s.discrete), key=lambda a: a.area); bar = sg.box(-7.2, coil[:, 2].min()-1.5, 7.2, 70); wall = hull.union(bar)
cup = sg.box(-CUP_D/2, 0, CUP_D/2, CUP_H).union(sg.box(-16.5, -FELT, 16.5, 0)); start = (0, round(CUP_Z+.4), 0); seen, todo, free = {start}, collections.deque([start]), None
while todo and free is None:
    x, z, a = todo.popleft()
    if x > 58: free = True
    for n in ((x+1, z, a), (x-1, z, a), (x, z+1, a), (x, z-1, a), (x, z, a+1), (x, z, a-1)):
        if n in seen or not (-5 <= n[0] < 62 and 5 <= n[1] < 60 and abs(n[2]) <= 14): continue
        seen.add(n)
        if not affinity.translate(affinity.rotate(cup, n[2]*3, origin=(0, 5)), n[0], n[1]).buffer(-.25).intersects(wall): todo.append(n)
print("tea light with its pad under the built-in coil: "+("goes in and out sideways, tilted" if free else "DOES NOT PASS, take the tube out first"))
