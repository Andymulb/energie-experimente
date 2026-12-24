# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "pillow==11.3.0", "networkx==3.5", "rtree==1.4.1"]
# ///
"""Changes the parameters in the finished design one by one to both ends of their range, and a few together. Every time: no feature fails, both parts are one closed body,
no islands, no strand over 9 mm without support, and the volume of the cups. printcheck.py works on a grid of 0.1 mm, where a 45 degree roof can show a stripe one cell wide by
rounding. A long bridge is therefore measured again with the exact outlines of the two layers, and counts only if more than 0.02 mm2 of it is really unsupported. usage: uv run checks/params.py"""
import json, os, pathlib, subprocess, sys, tempfile

import numpy as np, trimesh
from shapely.geometry import Polygon, box
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

sys.dont_write_bytecode = True
KIT = pathlib.Path(__file__).resolve().parents[1]; SC = find_apps.solidcraft()
TOOLS = pathlib.Path(os.environ.get("TOOLS") or next(p for p in (KIT.parent/"tools", KIT.parent/"tools") if (p/"printcheck.py").exists())); sys.path.insert(0, str(TOOLS))
import printcheck

RANGES = [("valve_l", 236, 246), ("cup_hw", 19, 22), ("waist", 29, 36), ("win_t", 0.8, 1.2), ("fill_y", 9, 14), ("rail_h", 8, 14), ("ch_side", 2.2, 2.8), ("roof_t", 1.0, 1.6), ("wall", 1.7, 2.0),
          ("cup_side", 6, 10), ("cup_ridge", 2, 4.8), ("cup_roof", 1.4, 2), ("strip_hw", 10, 13), ("strip_cup", 20, 35), ("fall_z", 20, 35), ("fall_x", 15, 30)]
CASES = [("as delivered", {})]+[(f"{n} = {v:g}", {n: f"{v} {'deg' if n.startswith('fall') else 'mm'}"}) for n, a, b in RANGES for v in (a, b)]
CASES += [("ch 2.8, ch_side 2.5", dict(ch="2.8 mm", ch_side="2.5 mm")), ("ch 3.2, ch_side 2.3", dict(ch="3.2 mm", ch_side="2.3 mm")), ("ridge 0.8, ch_side 2.5", dict(ridge="0.8 mm", ch_side="2.5 mm")), ("ridge 1.4", dict(ridge="1.4 mm")), ("bigger cups: cup_hw 22, valve_l 246, fill_y 9", dict(cup_hw="22 mm", valve_l="246 mm", fill_y="9 mm")), ("thicker window everywhere: win_t 1.2, cup_win 1.6", dict(win_t="1.2 mm", cup_win="1.6 mm"))]


def volume(m, fill):
    """ml from the bottom of the cup LEICHT to the line"""
    top = m.bounds[1][1]; tot = 0
    for y in np.arange(top-fill-0.5, 60, -1.0):
        s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]); p = s.to_2D()[0]; a = sum(trimesh.path.polygons.Polygon(r).area for q in p.polygons_full for r in q.interiors)
        if a < 14: break
        tot += a
    return tot/1000


def real(path, f):
    """is the bridge f there with the exact outlines too? same rule as printcheck.py: further than 0.2 mm * tan(50 degrees) from the layer below"""
    m = trimesh.load(path); m.merge_vertices(); m.apply_translation([0, 0, -m.bounds[0][2]]); layer = []
    for z in (f["z"], f["z"]-0.2):
        a = Polygon()
        for loop in m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete: a = a.symmetric_difference(Polygon(loop[:, :2]).buffer(0))
        layer.append(a)
    left = layer[0].difference(layer[1].buffer(0.2*np.tan(np.radians(50)))).intersection(box(f["x"][0]-0.1, f["y"][0]-0.1, f["x"][1]+0.1, f["y"][1]+0.1)).area
    print(f"     {os.path.basename(path)}: bridge of {f['size']} mm at z {f['z']}, x {f['x']}, y {f['y']} on the grid, with exact outlines {left:.4f} mm2 unsupported: {'real' if left > 0.02 else 'rounding of the grid, not counted'}"); return left > 0.02


bad = 0
with tempfile.TemporaryDirectory() as t:
    for name, change in CASES:
        out = []; ok = True; design = pathlib.Path(t)/"d.sc"
        r = subprocess.run([*find_apps.NICE, SC, "run", "--in", str(KIT/"Teslaventil.sc"), *[x for k, v in change.items() for x in ("--param", f"{k}={v}")], "--save", str(design)], capture_output=True, text=True)
        if r.returncode: print(f"FAIL {name}: {r.stderr[-300:]}"); bad += 1; continue
        for body in ("Teslaventil", "Fensterprobe"):
            stl = pathlib.Path(t)/f"{body}.stl"; subprocess.run([SC, "exec", "--in", str(design), "file.export", json.dumps({"path": str(stl), "bodies": [body], "lay_on_print_faces": True})], capture_output=True, check=True)
            q = printcheck.analyse(str(stl)); isl = [f for f in q["findings"] if f["kind"] == "island"]; br = max([f["size"] for f in q["findings"] if f["kind"] == "bridge" and (f["size"] <= 9 or real(str(stl), f))], default=0); reach = max([f["size"] for f in q["findings"] if f["kind"] == "cantilever"], default=0)
            fine = q["watertight"] and q["bodies"] == 1 and not isl and br <= 9 and reach <= 0.8; ok &= fine; out.append(f"{body} {q['size'][0]:.1f} x {q['size'][1]:.1f} x {q['size'][2]:.1f}, {q['volume_cm3']:.1f} cm3, bridge {br:.1f}")
            if body == "Teslaventil": out.append(f"to the line {volume(trimesh.load(stl), float(change.get('fill_y', '11').split()[0])):.1f} ml")
        bad += not ok; print(f"{'ok  ' if ok else 'FAIL'} {name}: "+"; ".join(out), flush=True)
print("all rebuilt and printable" if not bad else f"{bad} cases failed")
