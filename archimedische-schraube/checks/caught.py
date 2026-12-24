"""share of each bucket that lands in the bowl, from the spill points in 5 degree steps"""
import sys, json, subprocess, pathlib, numpy as np, trimesh
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from pump import Pump
SC = find_apps.solidcraft()
for d in map(pathlib.Path, sys.argv[1:]):
    P = {q["name"]: q["value"] for q in json.loads(subprocess.run([SC, "eval", "--in", str(d/"Archimedische Schraube.sc")], capture_output=True, text=True).stdout)["params"]}; TE = P["trough_end"]; B = trimesh.load(d/"Becken.w.stl")
    pu = Pump(str(d/"Schraube.w.stl"), .4, 35., TE-75, TE+10, world=True); seq = []
    for f in range(0, 720, 5):
        o = [q for q in pu.run(f % 360, 20.) if q["smax"] > TE-3 and q["smin"] > TE-75+3]; o = o[-1] if o else None
        if o: seq.append((f, o))
    # follow one bucket: take the run in which the volume falls from full to empty
    best = max(range(len(seq)), key=lambda i: seq[i][1]["V"] if seq[i][0] < 360 else -1); full = seq[best][1]["V"]; V = full; caught = lost = 0
    for f, o in seq[best+1:]:
        if o["V"] > V+.3: break
        dv = max(V-o["V"], 0); q = o["spill"]; hit = B.ray.intersects_location([[q["x"], q["y"], q["h"]+P["axis_h"]-.6]], [[0, 0, -1]], multiple_hits=True)[0]; z = hit[:, 2].max() if len(hit) else -9
        if z > P["brook_z"]-1: caught += dv
        else: lost += dv
        V = o["V"]
    print(d.name, "trough length %.0f mm: bucket %.2f ml, lands in the bowl %.2f ml, beside it %.2f ml, rest %.2f ml" % (TE, full, caught, lost, V), flush=True)
