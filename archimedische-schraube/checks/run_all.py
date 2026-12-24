#!/usr/bin/env python3
"""runs the checks on the finished design and writes last-run.txt (results.txt is the record for the files in this folder).
usage: python3 run_all.py [--strength] [--slice] [--params]
--strength  finite elements of tower and spring arms (needs the graphics chip)     --slice  slices parts and plates, then checks seams, cavities and floor in the G-code
--params    rebuilds all parameter variants (long)                                 The water simulation is separate: water/README.txt"""
import json, pathlib, subprocess, sys, tempfile, shutil
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
H = pathlib.Path(__file__).resolve().parent; K = H.parent; SC = find_apps.solidcraft(); N = "Archimedische Schraube.sc"; out = []
def sh(title, cmd, keep=lambda l: True, cwd=None):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=cwd); lines = [l for l in r.stdout.splitlines() if l.strip() and keep(l) and not l.startswith("[Taichi]")] or [r.stderr[-600:]]
    out.append(f"\n=== {title}"); out.extend(lines); print(out[-len(lines)-1], *lines, sep="\n", flush=True); (H/"last-run.txt").write_text("\n".join(out).strip()+"\n")
D = pathlib.Path(tempfile.mkdtemp(dir=H)); shutil.copy(K/N, D/N)
for q in ("Becken", "Schraube"): subprocess.run([SC, "exec", "--in", str(D/N), "file.export", json.dumps({"path": str(D/f"{q}.w.stl"), "bodies": [q], "quality": "fine"})], capture_output=True)
P = {q["name"]: q["value"] for q in json.loads(subprocess.run([SC, "eval", "--in", str(D/N)], capture_output=True, text=True).stdout)["params"]}; U, G, F = H/"uvp.sh", H/"gpu.sh", H/"fe.sh"
sh("printability of the STL files", ["uv", "run", "--no-project", K.parent/"tools"/"printcheck.py", K/"stl/Becken.stl", K/"stl/Schraube.stl"])
sh("clearances, brook, tipping, spring arms", [U, H/"checks.py", D])
for g in ("0", "0.1", "0.15"): sh(f"lock of the crank, print growth {g} mm per face", [U, H/"lockfit.py", D, g])
sh("room for a finger between crank and tower", [U, H/"finger.py", D])
sh("insertion of the screw (all rigid but the spring arms)", [G, H/"insertion.py", D])
sh("full turn on the exact bodies (SolidCraft)", [SC, "exec", "--in", D/N, "motion.interference", '{"study":"Pumping, one turn","samples":61,"budget_s":900}'])
sh("water per turn, scoop, pour points (static model on the real meshes)", [U, H/"flow.py", D, "0.35"]); sh("water in the basin", [U, H/"levels.py", D]); sh("clinging water at slow turning", [U, H/"drip.py", D])
if "--strength" in sys.argv:
    mid = P["crank_s"]+24.6+P["handle_len"]/2; a = [K/"step/Becken.step", "--s0", P["bearing_s"], "--seat_r", P["seat_r"], "--handle", mid]; keep = lambda l: "MPa" in l or "N/mm" in l
    sh("strength of the tower, solid", [F, H/"strength.py", *a], keep); sh("strength of the tower as printed (1.6 mm skins, infill inside)", [F, H/"strength.py", *a, "--skin", "1.65"], keep)
    sh("spring arms", [F, H/"strength.py", *a, "--size", "0.6", "--coarse", "5", "--box", "105,121,-13,13,83,101", "--clip", f"{P['snap']},{P['nose_h']}"], keep)
if "--slice" in sys.argv:
    T = K.parent/"tools"/"slice.py"; b = ["--set", "wall_loops=4", "--set", "bottom_shell_layers=6"]; s = b+["--set", "wall_generator=arachne", "--set", "sparse_infill_pattern=lightning", "--set", "seam_position=random"]
    for n, p, q in (("Becken", "Becken", b), ("Schraube", "Schraube", s), ("Becken x3", "Becken", b+["--copies", "3"]), ("Becken x4", "Becken", b+["--copies", "4"]), ("Schraube x6", "Schraube", s+["--copies", "6"])): sh("slicing "+n, ["python3", T, D/n.replace(" ", ""), K/"stl"/f"{p}.stl", *q], lambda l: "plate_" in l)
    sh("seams of the water wall in the G-code", [U, "seams.py", D/"Becken/plate_1.gcode", D/"Beckenx3/plate_1.gcode", D/"Beckenx4/plate_1.gcode"], cwd=H/"gcode")
    sh("cavities and floor in the G-code", [U, "voids.py", K/"stl/Becken.stl", D/"Becken/plate_1.gcode", "becken"], cwd=H/"gcode"); sh("skin of the screw in the G-code", [U, "voids.py", K/"stl/Schraube.stl", D/"Schraube/plate_1.gcode", "schraube"], cwd=H/"gcode")
if "--params" in sys.argv: sh("parameter variants", ["python3", H/"params.py", D/N, D/"variants"])
shutil.rmtree(D)
