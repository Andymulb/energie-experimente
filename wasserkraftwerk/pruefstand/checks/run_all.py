#!/usr/bin/env python3
"""runs all checks on the finished design and writes checks/results.txt.
usage: python3 checks/run_all.py [--wheel "../wasserrad/Wasserkraftwerk - Wasserrad.sc"] [--tools DIR] [--skip variants,...] [--log FILE]
Exports the bodies of both designs as they stand into a temporary folder and calls the single scripts (needs uv; for the slices also Bambu Studio and the folder tools with slice.py). About 15 minutes on a free machine."""
import json, os, pathlib, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
SC = find_apps.solidcraft(); here = pathlib.Path(__file__).resolve().parent; home = here.parent; design = home/"Wasserkraftwerk - Prüfstand.sc"
A = sys.argv[1:]; opt = lambda n: A[A.index(n)+1] if n in A else None; skip = (opt("--skip") or "").split(","); wheel = pathlib.Path(opt("--wheel") or home.parent/"wasserrad"/"Wasserkraftwerk - Wasserrad.sc").resolve(); tools = pathlib.Path(opt("--tools") or home.parent.parent/"tools").resolve()
DUMMY = '''import trimesh, numpy as np, sys
def cyl(x0, x1, r, y=84, z=102): m = trimesh.creation.cylinder(radius=r, height=x1-x0, sections=96); m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [0, 1, 0])); m.apply_translation([(x0+x1)/2, y, z]); return m
for k, a in dict(rod=(-56, 56, 2), gear=(37.5, 44.5, 32.28), pinion=(36.5, 45.5, 9.125, 123), cdL=(-13.7, -12.5, 60), cdR=(12.5, 13.7, 60), nut=(-44.5, -13.7, 14.5), shaft=(13.7, 37.5, 13)).items(): cyl(*a).export(f"{sys.argv[1]}/_{k}.stl")
'''
uv = lambda *p: ["uv", "run", "--no-project", "--python", "3.13"]+[x for q in p for x in ("--with", q)]+["python"]; UV = uv("numpy", "trimesh", "shapely", "scipy", "rtree", "networkx", "manifold3d", "matplotlib", "pillow"); PARTS = sorted((home/"stl").glob("*.stl")); PARTS = [p for p in PARTS if "Fuell" not in p.name]
def export(f, to):
    to.mkdir(); b = [x["name"] for x in json.loads(subprocess.run([SC, "eval", "--in", str(f)], capture_output=True, text=True, check=True).stdout)["bodies"]]; j = to/"_e.json"
    j.write_text(json.dumps({"commands": [{"command": "file.export", "params": {"path": str(to/f"{n}.stl"), "bodies": [n], "chord": .02}} for n in b]})); subprocess.run([SC, "run", str(j), "--in", str(f), "--quiet"], check=True, capture_output=True)
def job(cmd): t = time.time(); p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True); return p.returncode, p.stdout.rstrip()+(f"\n{p.stderr[-800:]}" if p.returncode else ""), time.time()-t
log = open(here/(opt("--log") or "results.txt"), "w", encoding="utf-8"); fails = []
def say(t): print(t, flush=True); log.write(t+"\n"); log.flush()
say(f'Checks on the design "{design.name}", {time.strftime("%d.%m.%Y")}. Everything here is calculation, simulation or slicing.')
with tempfile.TemporaryDirectory() as t:
    a, w, sl = pathlib.Path(t)/"bench", pathlib.Path(t)/"wheel", pathlib.Path(t).resolve()/"slices"; export(design, a); export(wheel, w); subprocess.run(UV+["-c", DUMMY, str(a)], check=True)
    r = json.loads(subprocess.run([SC, "exec", "--in", str(design), "inspect.interference", '{"budget_s": 7200}'], capture_output=True, text=True, check=True).stdout); q = [i for i in r["interferences"] if not str(i.get("intent", "")).startswith("intended")]
    say(f"\n=== overlaps between all bodies (SolidCraft)\n{len(r['interferences'])} found, {len(q)} of them not declared as intended, unchecked {r.get('unchecked')}"); [say(f"   {i['a']} / {i['b']}: {i['volume_mm3']:.2f} mm3, {i.get('intent')}") for i in r["interferences"]]; fails += ["interference"] if q or r.get("unchecked") else []
    py = lambda f, *x: UV+[here/f, *x]; J = {"measure": py("measure.py", a), "water": py("water.py", a), "fits": py("fits.py", a), "motion": py("motion.py", a), "clear": py("clear.py", a), "with_wheel (real parts of the wheel design)": py("with_wheel.py", a, w), "physics": py("physics.py", a), "guard_fe": uv("numpy", "ngsolve")+[here/"guard_fe.py"], "strength_fe": py("strength_fe.py", a), "wall_fe": py("wall_fe.py"), "spray": py("spray.py", a, here/"spray-data.npz"),
        "variants: parameter changes, each rebuilt from the saved design": [sys.executable, here/"variants.py", design], "step: STEP against STL (OpenCASCADE)": uv("build123d", "trimesh")+[here/"step.py"], "printcheck of the STL files": ["uv", "run", "--no-project", tools/"printcheck.py", *PARTS], "slices": [sys.executable, here/"slices.py", sl, "--tools", tools]}
    J = {k: v for k, v in J.items() if k.split(":")[0].split(" ")[0] not in skip}
    with ThreadPoolExecutor(5) as ex:
        for k, (code, out, s) in zip(J, ex.map(job, J.values())): say(f"\n=== {k}  [{s:.0f} s]\n{out}"); fails += [k] if code else []
    if any(k.startswith("slices") for k in J):
        S = home/"stl"; K = {"joint, basin": ("joint.py", S/"Becken.stl", sl/"plate_2", 14), "joint, tank": ("joint.py", S/"Speicherbecken.stl", sl/"plate_3", 16), "joint, test cup": ("joint.py", S/"Dichtprobe.stl", sl/"plate_1", 14), "guard": ("solid.py", S/"Becken.stl", sl/"plate_2", "-60,60,-120,12,82,134")}
        say("\n=== walls as sliced: open area between the lines at the joint of wall and floor, and in the splash guard")
        for k, x in K.items(): code, out, s = job(py(*x)); say(out); bad = code or (not out.rstrip().endswith("sum 0") if k != "guard" else float(out.split(" % of the section open")[0].split()[-1]) > .2); fails += [k] if bad else []
say(f"\nfailed: {fails or 'none'}"); sys.exit(bool(fails))
