"""params.py DESIGN.sc OUTDIR [names...] [--light] : rebuild the saved design with changed parameters, check health, printability and clearances (--light: rebuild and health only)"""
import sys, json, subprocess, pathlib, re
from concurrent.futures import ThreadPoolExecutor
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
SC = find_apps.solidcraft(); W = pathlib.Path(__file__).resolve().parent; PRINTCHECK = W.parents[1]/"tools"/"printcheck.py"
light = "--light" in sys.argv; sys.argv = [a for a in sys.argv if a != "--light"]; src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); only = sys.argv[3:]
V = [("default", {}), ("lead28", {"lead": "28 mm"}), ("lead32", {"lead": "32 mm"}), ("turns3", {"turns": "3"}), ("turns45", {"turns": "4.5"}), ("lead32x4", {"lead": "32 mm", "turns": "4"}), ("wall084", {"trough_t": "0.84 mm"}),
     ("clear-", {"clear_low": "0.30 mm", "clear_up": "0.25 mm", "snap": "0.30 mm"}), ("clear+", {"clear_low": "0.50 mm", "clear_up": "0.45 mm", "snap": "0.50 mm"}), ("low045", {"clear_low": "0.45 mm"}), ("low048", {"clear_low": "0.48 mm"}), ("lock116", {"lock_w": "11.6 mm", "arm_slot": "1.0 mm"}), ("lock122", {"lock_w": "12.2 mm", "arm_slot": "1.4 mm"}),
     ("neck12", {"neck": "12 mm"}), ("plate20", {"plate_len": "20 mm"}), ("plate30", {"plate_len": "30 mm"}), ("levels", {"water_min": "24 mm", "water_max": "29 mm"}), ("brookz38", {"brook_z": "38 mm"}), ("brookz33", {"brook_z": "33 mm"}), ("slope7", {"brook_slope": "0.07"}), ("slope12", {"brook_slope": "0.12"}),
     ("front28", {"front_y": "28 mm"}), ("front36", {"front_y": "36 mm"}), ("rim38", {"rim_h": "38 mm"}), ("rim45", {"rim_h": "45 mm"}), ("crank15", {"crank_r": "15 mm"}), ("crank20", {"crank_r": "20 mm"}), ("handle9", {"handle_d": "9 mm", "handle_len": "25 mm"}), ("handle12", {"handle_d": "12 mm", "handle_len": "14 mm"}),
     ("bend12", {"bend_r": "12 mm"}), ("bend75", {"bend_r": "7.5 mm"}), ("foot2", {"foot_w": "2 mm"}), ("foot6", {"foot_w": "6 mm"}), ("floor16", {"floor_t": "1.6 mm"}), ("wallh9", {"wall_h": "9 mm"}), ("wallh12", {"wall_h": "12 mm"}), ("lip4", {"lip": "4 mm"}), ("lip6", {"lip": "6 mm"}), ("root3", {"root_r": "3 mm"}), ("root15", {"root_r": "1.5 mm"}),
     ("rimr04", {"rim_r": "0.4 mm"}), ("rimr075", {"rim_r": "0.75 mm"}), ("brookw8", {"brook_w": "8 mm"}), ("brookx15", {"brook_x": "15 mm"}), ("brookx45", {"brook_x": "45 mm"})]
def one(v):
    name, ch = v; d = out/name; d.mkdir(exist_ok=True); sc = d/"Archimedische Schraube.sc"; js = d/"r.json"
    r = subprocess.run([SC, "run", "--in", str(src), "--save", str(sc), "--json-out", str(js)]+sum([["--param", f"{k}={x}"] for k, x in ch.items()], []), capture_output=True, text=True)
    if r.returncode: return f"{name:12s} REBUILD FAILED {r.stderr.strip()[-400:]}"
    warn = [w["warning"][:120] for w in json.loads(subprocess.run([SC, "exec", "--in", str(sc), "document.inspect", '{"measure":false,"timeline":"summary"}'], capture_output=True, text=True).stdout).get("timeline", []) if w.get("warning") or w.get("error")]
    m = json.loads(subprocess.run([SC, "eval", "--in", str(sc)], capture_output=True, text=True).stdout); b = [(q["name"], q["closed"], round(q["volume_mm3"]/1000, 1), q["kernel"]["shells"]) for q in m["bodies"]]
    ip = json.loads(subprocess.run([SC, "exec", "--in", str(sc), "inspect.interference", "{}"], capture_output=True, text=True).stdout)["count"]; good = len(b) == 2 and all(q[1] and q[3] == 1 for q in b) and not warn and ip == 0
    if light: s = f"{name:12s} {'clean' if good else 'PROBLEM'}  {b}  interference {ip}  (rebuild only)"; return s+"".join("\n      warning: "+l for l in warn)
    for q in ("Becken", "Schraube"):
        subprocess.run([SC, "exec", "--in", str(sc), "file.export", json.dumps({"path": str(d/f"{q}.w.stl"), "bodies": [q]})], capture_output=True, text=True); subprocess.run([SC, "exec", "--in", str(sc), "file.export", json.dumps({"path": str(d/f"{q}.stl"), "bodies": [q], "lay_on_print_faces": True})], capture_output=True, text=True)
    pc = subprocess.run(["uv", "run", "--no-project", str(PRINTCHECK), str(d/"Becken.stl"), str(d/"Schraube.stl")], capture_output=True, text=True).stdout.strip().splitlines()
    if any(not l.startswith(("OK", " ")) for l in pc):          # the checker's raster can lose one outline where a layer meets a mesh corner: look again with layers shifted by 0.0001 mm
        again = subprocess.run(["uv", "run", "--no-project", str(PRINTCHECK), str(d/"Becken.stl"), str(d/"Schraube.stl"), "--layer", "0.1999"], capture_output=True, text=True).stdout.strip().splitlines()
        if all(l.startswith("OK") for l in again): pc = again
    ck = subprocess.run([str(W/"uvp.sh"), str(W/"checks.py"), str(d), "--fast"], capture_output=True, text=True); fails = [l for l in ck.stdout.splitlines() if l.startswith("FAIL")]; ok = "failed: []" in ck.stdout
    lk = subprocess.run([str(W/"uvp.sh"), str(W/"lockfit.py"), str(d)], capture_output=True, text=True); fg = subprocess.run([str(W/"uvp.sh"), str(W/"finger.py"), str(d)], capture_output=True, text=True); fails += [l for l in (lk.stdout+fg.stdout).splitlines() if l.startswith("FAIL")]; ok &= lk.returncode == 0 and fg.returncode == 0
    good &= all(l.startswith("OK") for l in pc if not l.startswith("  "))
    s = f"{name:12s} {'clean' if good else 'PROBLEM'}  {b}  interference {ip}  geometry, lock and finger checks {'all pass' if ok else 'FAILED'}"
    for l in warn: s += "\n      warning: "+l
    for l in pc:
        if not l.startswith("OK"): s += "\n      print: "+l
    for l in fails: s += "\n      "+l
    if not ok and not fails: s += "\n      "+(ck.stdout+ck.stderr+lk.stderr+fg.stderr)[-400:]
    return s
with ThreadPoolExecutor(5) as ex:
    for s in ex.map(one, [v for v in V if not only or v[0] in only]): print(s, flush=True)
