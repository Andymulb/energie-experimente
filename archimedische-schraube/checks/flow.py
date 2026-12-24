"""flow.py DIR [vox] : water per turn, scoop curve, pour points of the last bucket and where they land (final meshes as placed)"""
import sys, json, math, pathlib, subprocess, numpy as np, trimesh
from concurrent.futures import ProcessPoolExecutor
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from pump import Pump
D = pathlib.Path(sys.argv[1]); vox = float(sys.argv[2]) if len(sys.argv) > 2 else .35
SC = find_apps.solidcraft()
P = {q["name"]: q["value"] for q in json.loads(subprocess.run([SC, "eval", "--in", str(D/"Archimedische Schraube.sc")], capture_output=True, text=True).stdout)["params"]}; AH, TE = P["axis_h"], P["trough_end"]
def job(f): 
    global PU
    if "PU" not in globals(): PU = Pump(str(D/"Schraube.w.stl"), vox, 35., -8., TE+12, world=True)
    return f, PU.run(f, 40.)
if __name__ == "__main__":
    ph = list(range(0, 360, 15))
    with ProcessPoolExecutor(6) as ex: R = dict(ex.map(job, ph))
    mid = [o["V"] for f in ph for o in R[f] if o["smin"] > 18 and o["smax"] < TE-12]; print("water per turn, buckets in the middle: mean %.2f ml, min %.2f, max %.2f (%d values, voxel %.2f mm)" % (np.mean(mid), min(mid), max(mid), len(mid), vox))
    first = sorted({(round(o["W"]+AH, 1), o["V"]) for f in ph for o in R[f] if o["smin"] < 9.5 and o["V"] <= np.mean(mid)*1.02}); print("scoop: water level above the floor -> bucket", [(a, b) for a, b in first if a < 28])
    full = np.mean(mid); lv = np.array(first); print("level for 80 / 95 %% of a full bucket: %.1f / %.1f mm" % tuple(np.interp([.8*full, .95*full], np.maximum.accumulate(lv[:, 1]), lv[:, 0])))
    B = trimesh.load(D/"Becken.w.stl"); ray = lambda x, y, z: (lambda h: h[:, 2].max() if len(h) else None)(B.ray.intersects_location([[x, y, z]], [[0, 0, -1]], multiple_hits=True)[0])
    last = [(f, o) for f in ph for o in R[f] if o["smax"] > TE-3 and o["spill"]["s"] > TE-3]; seq = sorted(last, key=lambda t: -t[1]["V"]); prev = None; bad = 0
    print("last bucket (volume left, pour point, height of the bowl below, smallest bowl height within 5 mm around)")
    for f, o in seq:
        q = o["spill"]; x, y, z = q["x"], q["y"], q["h"]+AH; land = ray(x, y, z-.6)
        around = [ray(min(x+5*math.cos(a), P["tower_x"]-.2), y+5*math.sin(a), z-.6) for a in np.radians(range(0, 360, 30))]; lo = min(v if v is not None else -9 for v in around)
        wall = P["tower_x"]-x; ok = land and land > P["brook_z"]-1 and lo > P["brook_z"]-1; bad += not ok
        print("  turn %3d deg  %.2f ml  x %.1f y %+.1f z %.1f  bowl at %.1f (fall %.1f)  around %.1f  wall %.1f mm behind  %s" % (f, o["V"], x, y, z, land or -1, z-(land or 0), lo, wall, "ok" if ok else "OUTSIDE"))
    print("PASS" if np.mean(mid) >= 5.5 else "FAIL", "water per turn >= 5.5 ml;", "PASS" if not bad else "FAIL", "all pour points land in the bowl, at least 5 mm from its free edges")
