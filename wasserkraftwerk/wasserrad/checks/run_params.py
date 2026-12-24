"""Parameter tests on the finished design: every change must rebuild without error or warning, keep one closed solid per part, stay printable (tools/printcheck.py) and keep the fits.
run: uv run --no-project --python 3.13 --with numpy --with trimesh --with manifold3d --with scipy --with networkx --with shapely --with rtree python run_params.py [JOBS]   (JOBS at a time, default 4)"""
import json, math, pathlib, shutil, subprocess, sys, numpy as np, trimesh
from concurrent.futures import ThreadPoolExecutor
from shapely.geometry import Polygon
from gearsim import Pair, fat, ratio
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE.parent; TMP = HERE/"tmp"/"params"; shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir(parents=True)
SC = find_apps.solidcraft(); PC = OUT.parent.parent/"tools"/"printcheck.py"; DESIGN = OUT/"Wasserkraftwerk - Wasserrad.sc"
B = {"Antriebswelle": "welle", "Spannmutter": "mutter", "Zahnrad Generator": "ritzel", "Nabe": "nabe"}; ALL = dict(B, **{"Achse 4 mm": "achse", "CD generatorseitig (Kaufteil)": "cd1", "CD mutterseitig (Kaufteil)": "cd2"})
SETS = [["axle_d=3 mm"], ["axle_d=5 mm"], ["motor_shaft_d=1.5 mm"], ["wheel_w=20 mm"], ["wheel_w=30 mm"], ["gear_module=1 mm"], ["gear_module=1.5 mm"], ["pinion_teeth=15"], ["mandrel_d=12 mm"], ["thread_starts=1"], ["cd_t=1.5 mm", "wheel_w=30 mm"], ["nut_d=36 mm", "hub_flange_d=26 mm", "hub_notches=8", "spokes=8"], ["thread_play=0.2 mm", "hub_play=0.7 mm", "axle_fit=0.15 mm"],
        ["mesh_gap=0.25 mm"], ["mesh_gap=0.55 mm"], ["side_play=1.5 mm", "axle_guide=0.25 mm", "axle_fit=-0.15 mm"]]
def loops(m, x, cy): return [np.c_[d[:, 1]-cy, d[:, 2]-102] for d in m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]).discrete]
def sec(m, x, cy): return Polygon(max((Polygon(q).buffer(0) for q in loops(m, x, cy)), key=lambda q: q.area).exterior)
def hole(m, x): return 2*min((np.hypot(*q.T) for q in loops(m, x, 84)), key=lambda r: r.max()).min()
def test(S):
    d = TMP/"_".join(s.replace("=", "").replace(" mm", "") for s in S); d.mkdir(exist_ok=True); name = ", ".join(S)
    K = [{"command": "document.inspect", "params": {"timeline": "summary", "bodies": "names"}}, {"command": "parameters.list", "params": {}}, {"command": "inspect.interference", "params": {}}]
    K += [{"command": "file.export", "params": {"path": str(d/f"{f}.stl"), "bodies": [b], "quality": "fine"}} for b, f in B.items()] + [{"command": "file.export", "params": {"path": str(d/f"print-{f}.stl"), "bodies": [b], "quality": "standard", "lay_on_print_faces": True}} for b, f in B.items()]
    json.dump({"commands": K}, open(d/"e.json", "w")); r = subprocess.run([SC, "run", str(d/"e.json"), "--in", str(DESIGN), "--results", "--json-out", str(d/"r.json")]+[x for s in S for x in ("--param", s)], capture_output=True, text=True)
    if r.returncode: return False, f"FAIL | {name} | {r.stderr.strip()[:300]}"
    J = json.load(open(d/"r.json")); bad = [f["name"] for f in J[0]["timeline"] if f.get("error") or f.get("warning")]; dof = [k for k in J[0]["sketches"] if k.get("dof")]; p = {q["name"]: q["value"] for q in J[1]["parameters"]}; un = [(i["a"], i["b"]) for i in J[2]["interferences"] if not i["intent"].startswith("intended")]
    M = {f: trimesh.load(d/f"{f}.stl", force="mesh") for f in B.values()}; [m.merge_vertices() for m in M.values()]; solid = all(m.is_watertight and m.body_count == 1 for m in M.values())
    pc = subprocess.run(["uv", "run", "--no-project", str(PC)]+[str(d/f"print-{f}.stl") for f in B.values()], capture_output=True, text=True); pr = pc.returncode == 0
    a, m = p["centre_distance"], p["gear_module"]; z1, z2 = int(p["pinion_teeth"]), int(p["gear_teeth"]); G, P = sec(M["welle"], p["gear_x1"]+3.5, 84), sec(M["ritzel"], p["gear_x1"]+3.5, 123); g = []
    for o in (0, .07): q = Pair(fat(G, o), fat(P, o), z1, z2); g.append((q.run(a, turns=1, per=8), q.run(a, .10, .05, turns=1)))
    jam = sum(q[0] for w in g for q in w); r1, r2 = (np.hypot(*np.array(q.exterior.coords).T).max() for q in (P, G)); eps = ratio(r1, r2, a, m, z1, z2); post = 84-48-r2
    c1, c2 = hole(M["welle"], p["gear_x2"]-6), hole(M["welle"], -p["wheel_w"]/2+2); fit = abs(c1-p["axle_d"]-p["axle_fit"]) < .015 and abs(c2-p["axle_d"]-p["axle_fit"]-p["axle_guide"]) < .02 and c2 > c1
    face = max(abs(M["welle"].bounds[1][0]-(45.5-p["side_play"])), abs(M["mutter"].bounds[0][0]+45.5-p["side_play"])) < .01
    ok = not bad and not dof and not un and solid and pr and not jam and g[1][0][2] > .1 and eps >= 1.15 and post > 2 and fit and face
    return ok, (f"{'PASS' if ok else 'FAIL'} | {name} | features with problems {len(bad)}, open sketches {len(dof)}, unintended overlaps {len(un)}, closed solids {solid}, printcheck {'OK' if pr else 'FAIL'} | gears {z1}/{z2}, jams {jam}, play {g[0][0][2]:.2f} mm, with +0.07 mm on every surface {g[1][0][2]:.2f} mm, with run-out as well {g[1][1][2]:.2f} mm, contact ratio {eps:.2f}, {post:.1f} mm to the posts"
        f" | rod in the crush ribs dia {c1:.2f}, in the guide ribs {c2:.2f} | shaft x {M['welle'].bounds[0][0]:.1f}..{M['welle'].bounds[1][0]:.1f}, nut x {M['mutter'].bounds[0][0]:.1f}..{M['mutter'].bounds[1][0]:.1f}, hub {M['nabe'].extents[0]:.2f} long")
if __name__ == "__main__":
    def safe(S):
        try: r = test(S)
        except Exception as e: r = (False, f"FAIL | {', '.join(S)} | {type(e).__name__}: {e}")
        print(r[1], flush=True); return r
    with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as ex: R = list(ex.map(safe, SETS))
    (HERE/"results-params.txt").write_text("\n".join(l for _, l in R)+"\n"); print(f"{sum(o for o, _ in R)} of {len(R)} parameter sets passed")
