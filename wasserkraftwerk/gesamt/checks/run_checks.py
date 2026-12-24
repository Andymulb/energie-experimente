#!/usr/bin/env python3
"""Checks of the complete bench (../Wasserkraftwerk.sc). Expected values were written down first. Standard library and the SolidCraft command line only; takes about 15 minutes.
usage: python3 run_checks.py [--bench "../../pruefstand/Wasserkraftwerk - Prüfstand.sc"] [--wheel "../../wasserrad/Wasserkraftwerk - Wasserrad.sc"]      results: results.txt"""
import json, math, pathlib, shutil, subprocess, sys, tempfile
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
H = pathlib.Path(__file__).resolve().parent; SC = find_apps.solidcraft(); D = H.parent/"Wasserkraftwerk.sc"; opt = lambda n, d: pathlib.Path(sys.argv[sys.argv.index(n)+1] if n in sys.argv else d).resolve()
BENCH, SINGLE = opt("--bench", H.parent.parent/"pruefstand"/"Wasserkraftwerk - Prüfstand.sc"), opt("--wheel", H.parent.parent/"wasserrad"/"Wasserkraftwerk - Wasserrad.sc")
WHEEL, GEAR = "Wasserrad (dreht sich):1", "Zahnrad Generator (dreht sich):1"; STILL = [f"{n}:1" for n in ("Becken", "Speicherbecken", "Ablassstutzen 8 mm", "Stopfen", "Füllstutzen", "Generatorlager RF-300", "Kaufteile (nicht drucken)")]; R = []
def check(name, expected, measured, ok): R.append(bool(ok)); l = f"{'PASS' if ok else 'FAIL'} | {name} | expected {expected} | measured {measured}"; print(l, flush=True); LOG.append(l)
LOG = []
def run(design, commands, *params):
    with tempfile.TemporaryDirectory() as t:
        x, r = pathlib.Path(t)/"x.json", pathlib.Path(t)/"r.json"; x.write_text(json.dumps({"commands": [{"command": c, "params": p} for c, p in commands]})); p = subprocess.run([SC, "run", str(x), "--in", str(design), "--results", "--json-out", str(r)]+[v for q in params for v in ("--param", q)], capture_output=True, text=True)
        if p.returncode: raise SystemExit(f"{p.stderr[-1500:]}")
        return json.loads(r.read_text())
INSPECT = ("document.inspect", {"timeline": "summary", "bodies": "names"}); healthy = lambda d: (sum(bool(f.get("error") or f.get("warning")) for f in d["timeline"]), sum(bool(s.get("dof")) for s in d["sketches"]))
turn = lambda q: (lambda a: a["angle_deg"]*a["axis"][0])(q["placement"]["in_parent"])      # angle about +x
# 1 the file alone in an empty folder
with tempfile.TemporaryDirectory() as t:
    f = pathlib.Path(t)/"allein.sc"; shutil.copy2(D, f); d, links, j, m, i = run(f, [INSPECT, ("component.links", {}), ("joint.list", {}), ("inspect.measure", {}), ("inspect.interference", {"budget_s": 900})])
e = healthy(d); check("file on its own in an empty folder", "opens without a feature error, no open sketch, no link to another file, below 60 MB", f"{e[0]} errors or warnings in {len(d['timeline'])} features, {e[1]} open sketches of {len(d['sketches'])}, {len(links['links'])} links, {D.stat().st_size/1e6:.1f} MB", e == (0, 0) and not links["links"] and D.stat().st_size < 60e6)
check("bodies", "27, each one closed", f"{len(m['bodies'])}, closed {sum(b['closed'] for b in m['bodies'])}", len(m["bodies"]) == 27 == sum(b["closed"] for b in m["bodies"]))
un = [q for q in i["interferences"] if not q["intent"].startswith("intended")]; check("overlaps as assembled", "only the six press fits", f"{len(i['interferences'])} declared ones, {len(un)} others, {len(i['unchecked'])} not checked", len(i["interferences"]) == 6 and not un and not i["unchecked"])
free = sum(q["dof"] == 1 for q in j["dof"]); check("joints", "wheel and small gear turn, everything else stands, ratio -50/12 = -4.1667", f"{free} parts with 1 degree of freedom, {sum(q['dof'] == 0 for q in j['dof'])} with 0, conflicts {len(j['conflicts'])}, loose chains {len(j['floating'])}, ratio {j['links'][0]['ratio']:.4f}", free == 2 and len(j["dof"]) == 10 and not j["conflicts"] and not j["floating"] and abs(j["links"][0]["ratio"]+50/12) < 1e-9)
# 2 the same parts as in the two single designs
a = {}; [a.update({b["name"]: b for b in run(f, [("inspect.measure", {})])[0]["bodies"]}) for f in (BENCH, SINGLE)]; worst = (0, ""); n = 0
for b in m["bodies"]:
    o = a.get(b["name"]) or a.get(b["name"].replace(" (nicht drucken)", "")) or a.get(b["name"].replace(" (nicht drucken)", " (Kaufteil)")) or a.get({"Pumpe, Beispiel (nicht drucken)": "Pumpe (Beispiel)", "Klarsichtfolie, Extra (nicht drucken)": "Klarsichtfolie (Extra)"}.get(b["name"], ""))
    if o: n += 1; worst = max(worst, (max(abs(b["volume_mm3"]-o["volume_mm3"])/o["volume_mm3"], *[abs(p-q) for k in ("min", "max") for p, q in zip(b["bbox"][k], o["bbox"][k])]), b["name"]))
check("shape and place of every part against the two single designs", "21 parts, no difference above 0.001", f"{n} parts, largest difference {worst[0]:.6f} ({worst[1]})", n == 21 and worst[0] < 1e-3)
# 3 turning
r = run(D, [x for v in (14.4, 100, 360) for x in (("joint.drive", {"joint": "Water wheel", "value": v}), ("occurrence.properties", {"occurrence": WHEEL}), ("occurrence.properties", {"occurrence": GEAR}))]); T = []
for v, q in zip((14.4, 100, 360), (r[0:3], r[3:6], r[6:9])):
    w, g = turn(q[1]), turn(q[2]); T.append((v, w, g, max(abs((w-v+180) % 360-180), abs((g+v*50/12+180) % 360-180), abs(q[2]["bodies"][0]["center_of_mass"][1]-123), abs(q[2]["bodies"][0]["center_of_mass"][2]-102))))
check("wheel driven by 14.4, 100 and 360 degrees", "small gear turns -60, -416.67 and -1500 degrees about its own axis", ", ".join(f"wheel {w:.2f}, small gear {g:.2f}" for _, w, g, _ in T)+f" (within one turn), largest error {max(t[3] for t in T):.1e}", max(t[3] for t in T) < 1e-6 and all(q["moved"] for q in (r[0], r[3], r[6])))
S = ("motion.study", {"name": "Three teeth", "steps": 72, "keys": [{"joint": "Water wheel", "points": [[0, 0], [72, 21.6]]}]})
r = run(D, [S, ("motion.interference", {"study": "Three teeth", "occurrences": [WHEEL], "against": [GEAR], "samples": 73, "budget_s": 1800}), ("motion.interference", {"study": "Wheel turns once", "occurrences": [WHEEL, GEAR], "against": STILL, "samples": 121, "budget_s": 1800}), ("joint.sweep", {"joint": "Water wheel", "from": 0, "to": 21.6, "step": .3, "occurrences": [WHEEL], "against": [GEAR], "report_gaps": True, "budget_s": 900})])
p, q, s = r[1:]; check("gears over three teeth, exact shapes", "no collision at any of 73 positions", f"clear {p['clear']}, {p['samples']} positions, collisions {len(p['collisions'])}, stopped early {p['truncated']}", p["clear"] and p["samples"] == 73)
g = [v["min_gap_mm"] for v in s["samples"]]; check("smallest gap between the teeth over three teeth", "about 0.3 mm on each side (half of the play of 0.6), never 0", f"{min(g):.2f} to {max(g):.2f} mm at {len(g)} positions, contact {s['stopped_by']}", s["stopped_at"] is None and .2 < min(g) and max(g) < .4)
check("whole turn of wheel and small gear against the bench", "no collision at any of 121 positions", f"clear {q['clear']}, {q['samples']} positions, collisions {[(c['a'], c['b'], c['first_step']) for c in q['collisions']]}, stopped early {q['truncated']}", q["clear"] and q["samples"] == 121)
# 4 changed parameters: one change moves both kits, the joints follow
for P, ratio in ((("axle_d=5 mm",), 50/12), (("gear_module=1.5 mm", "wheel_w=30 mm"), 39/12), (("pinion_teeth=15", "guard_t=1.6 mm", "over_h=50 mm", "riser_h=62 mm", "tank_h=72 mm"), 47/15)):
    d, j, i, _, k = run(D, [INSPECT, ("joint.list", {}), ("inspect.interference", {"budget_s": 900}), S, ("motion.interference", {"study": "Three teeth", "occurrences": [WHEEL], "against": [GEAR], "samples": 25, "budget_s": 900})], *P); e = healthy(d); un = [(q["a"], q["b"]) for q in i["interferences"] if not q["intent"].startswith("intended")]; z = j["links"][0]["ratio"]
    check("changed: "+", ".join(P), f"rebuilds clean, ratio {-ratio:.4f}, no overlap, gears free", f"{e[0]} errors, {e[1]} open sketches, ratio {z:.4f}, conflicts {len(j['conflicts'])}, overlaps {un or 'none'}, gears clear {k['clear']} at {k['samples']} positions", e == (0, 0) and abs(z+ratio) < 1e-9 and not j["conflicts"] and not un and k["clear"])
print(f"{sum(R)} of {len(R)} checks passed"); (H/"results.txt").write_text("\n".join(LOG)+"\n", encoding="utf-8"); sys.exit(sum(R) < len(R))
