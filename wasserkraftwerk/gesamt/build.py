#!/usr/bin/env python3
"""Builds "Wasserkraftwerk.sc": the complete hydropower test bench as assembled, with a wheel that turns and drives the small gear.

usage: python3 build.py [OUTPUT_FOLDER] [--bench ../pruefstand/build.py] [--wheel ../wasserrad/build.py]

Standard library only. It runs the command lists of the two single designs in one script, so this file holds the same features and parameters and needs no other file.
Left out: the spare parts that stand beside the bench in the single design (second nozzle, two more motor mounts, printed post, fit gauge, test cup)."""
import importlib.util, json, pathlib, re, subprocess, sys, tempfile, time
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
HERE = pathlib.Path(__file__).resolve().parent
SC = find_apps.solidcraft(); NAME = "Wasserkraftwerk"
WHEEL, GEAR, BOUGHT = "Wasserrad (dreht sich)", "Zahnrad Generator (dreht sich)", "Kaufteile (nicht drucken)"      # components
PARTS = ("Becken", "Speicherbecken", "Ablassstutzen 8 mm", "Stopfen", "Füllstutzen", "Generatorlager RF-300", "Kaufteile")
# reference bodies say in their name that they are not printed
NOT_PRINTED = {**{f"Rohr {n}": f"Rohr {n} (nicht drucken)" for n in ("vorn links", "vorn rechts", "hinten links", "hinten rechts")}, "Schlauch": "Schlauch (nicht drucken)", "Pumpe (Beispiel)": "Pumpe, Beispiel (nicht drucken)", "Motor RF-300": "Motor RF-300 (nicht drucken)",
               "Klarsichtfolie (Extra)": "Klarsichtfolie, Extra (nicht drucken)", "Achse 4 mm": "Achse 4 mm (nicht drucken)", "CD generatorseitig (Kaufteil)": "CD generatorseitig (nicht drucken)", "CD mutterseitig (Kaufteil)": "CD mutterseitig (nicht drucken)"}
BLADES = [f"Schaufel {i} (nicht drucken)" for i in range(1, 7)]


def option(name, default):
    a = sys.argv; return pathlib.Path(a[a.index(name)+1] if name in a else default).resolve()


def module(path, name):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def replaced(x, names, words):
    """copy of a command's parameters: whole strings from `names`, single words of expressions from `words`"""
    if isinstance(x, str): return names[x] if x in names else re.sub(r"\b("+"|".join(words)+r")\b", lambda m: words[m.group(1)], x) if words else x
    if isinstance(x, list): return [replaced(v, names, words) for v in x]
    return {k: replaced(v, names, words) for k, v in x.items()} if isinstance(x, dict) else x


def script(bench, wheel):
    """the whole command list"""
    sys.dont_write_bytecode = True; b, w = module(bench, "bench_build"), module(wheel, "wheel_build"); d = b.Design(); C = []
    def do(command, **p): C.append({"command": command, "params": p})
    # --- parameters: one group per single design. Names that mean the same in both exist once
    b.parameters(d); b.extra_parameters(d); K = d.C; have = {c["params"]["name"]: c["params"]["expression"] for c in K if c["command"] == "parameters.add"}; n = sum(c["command"] == "parameters.group.create" for c in K)
    mine = {c["params"]["name"]: c["params"]["expression"] for c in w.C if c["command"] == "parameters.add"}; same = {"axis_y", "axis_z", "gen_y", "pad_x", "axle_d"}
    assert same <= set(have) & set(mine), "shared parameters changed in the single designs"
    words = {k: f"wheel_{k}" for k in set(have) & set(mine) - same}                              # today only flange_d: nozzle and drive shaft both have a flange
    do("parameters.group.create", name="Prüfstand"); do("parameters.group.create", name="Wasserrad")
    def shifted(c, by, parent):      # group numbers behind the two parents
        p = dict(c["params"])
        if c["command"] == "parameters.group.create": p["parent"] = parent
        if c["command"] == "parameters.group.assign": p["group"] += by
        return {"command": c["command"], "params": p}
    C.extend(shifted(c, 2, 1) for c in K); at = len(d.C)
    for c in w.C:
        if not c["command"].startswith("parameters."): continue
        if c["params"]["name"] in same: continue
        C.append(shifted({"command": c["command"], "params": replaced(c["params"], {}, words)}, 2+n, 2))
    do("parameters.change", name="shaft_d", expression="motor_shaft_d")                            # the drawn motor shaft follows the bore of the small gear
    # --- bench: each part is a component of its own
    for p in PARTS: b.PARTS[p](d); d.folder(BOUGHT if p == "Kaufteile" else p)
    C.extend({"command": c["command"], "params": replaced(c["params"], NOT_PRINTED, {})} for c in d.C[at:])
    printed = [p for p in PARTS if p != "Kaufteile"]
    for p in printed: do("appearance.assign", bodies=[p], color=b.COLOURS.get(p, "#e39a2d"))
    for m, colour, o in b.REFERENCE: do("appearance.assign", bodies=[NOT_PRINTED[m]], color=colour, opacity=o)
    # --- wheel: everything that turns together is one component, the small gear another one
    do("component.activate", component="root"); do("component.create", name=WHEEL, parent="root", activate=True)
    for c in w.C:
        q, p = c["command"], c["params"]
        if q.startswith("parameters.") or q in ("document.metadata.set", "body.print_faces", "inspect.interference", "assembly.intended_contact.add"): continue
        if p.get("name") == "Pinion blank section": do("component.create", name=GEAR, parent="root", activate=True)
        if p.get("name") == "Hub section": do("component.activate", component=WHEEL)
        p = replaced(p, NOT_PRINTED, words)
        if q == "timeline.group" and p["name"].startswith("Kaufteile"): p["name"] = "Achse und CDs (nicht drucken)"
        C.append({"command": q, "params": p})
    # example blades as a child glues them: six half pipes at the notches of the hub, closed side ahead, so on the tower side they are open to the top
    for q in (("blade_d", "20 mm", "Example wheel: outside diameter of the plastic pipe the blades are cut from"), ("blade_w", "1.5 mm", "Example wheel: wall of that pipe")): do("parameters.add", name=q[0], expression=q[1], comment=q[2]); do("parameters.group.assign", name=q[0], group=2)
    y, r, i = "(cd_d/2 - blade_d/2)", "blade_d/2", "(blade_d/2 - blade_w)"
    do("component.activate", component=WHEEL); do("sketch.create", name="Blade section", plane={"origin": ["-wheel_w/2", "axis_y", "axis_z"], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]})
    do("sketch.arc.center_point", center=[y, 0], start=[f"{y} + {r}", 0], end=[f"{y} - {r}", 0]); do("sketch.line", points=["a1.end", [f"{y} - {i}", 0]])
    do("sketch.arc.center_point", center=[y, 0], start="l1.end", end=[f"{y} + {i}", 0], clockwise=True); do("sketch.line", points=["a2.end", "a1.start"]); do("sketch.solve"); do("sketch.finish")
    do("solid.extrude", sketch="Blade section", distance="wheel_w", operation="new", name="Blade", body_name=BLADES[0])
    do("solid.pattern.circular", name="Blades", bodies=[BLADES[0]], axis={"origin": [0, "axis_y", "axis_z"], "dir": [1, 0, 0]}, count=6, body_name_start=2, body_name_template="Schaufel {i} (nicht drucken)")
    do("timeline.group", name="Schaufeln, Beispiel (nicht drucken)", features=["Blade section", "Blade", "Blades"]); do("appearance.assign", bodies=BLADES, color="#f4f4f0")
    do("component.activate", component="root")
    # --- looks, contacts that are meant to be
    for a_, b_, why in b.CONTACTS:
        if a_ in PARTS: do("assembly.intended_contact.add", a=a_, b=NOT_PRINTED[b_], reason=why)
    do("assembly.intended_contact.add", a=NOT_PRINTED["Achse 4 mm"], b="Antriebswelle", reason="press fit: three crush ribs inside the big gear hold the rod")
    do("assembly.intended_contact.add", a=NOT_PRINTED["Achse 4 mm"], b="Becken", reason="the rod rests on the round bottom of the two slots")
    do("browser.visibility", items=[NOT_PRINTED["Klarsichtfolie (Extra)"]], visible=False)            # an extra, one click on its eye in the Browser shows it
    # --- joints: the bench stands still, wheel and small gear turn, linked by the numbers of teeth
    for p in (*printed, BOUGHT): do("occurrence.ground", occurrence=f"{p}:1", grounded=True)
    axis = lambda occ, y_: {"occurrence": f"{occ}:1", "point": [0, y_, 102], "z": [1, 0, 0]}
    do("joint.create", type="revolute", name="Water wheel", flip=True, a=axis("Becken", 84), b=axis(WHEEL, 84)); do("joint.create", type="revolute", name="Generator gear", flip=True, a=axis("Generatorlager RF-300", 123), b=axis(GEAR, 123))
    do("joint.gear", a="Water wheel", b="Generator gear", ra="gear_teeth", rb="pinion_teeth")
    do("motion.study", name="Wheel turns once", steps=120, keys=[{"joint": "Water wheel", "points": [[0, 0], [120, 360]]}])
    # what you see first: the bench from the wheel side. yaw = heading of the line of sight (0 = along +y), pitch = height of the eye, both in radians
    home = {"target": [0, 60, 190], "yaw": 2.27, "pitch": 0.45, "distance": 640}; do("view.set_home", camera=home)
    for n_, cam in (("Whole bench", home), ("Wheel and gears", {"target": [5, 100, 100], "yaw": 2.27, "pitch": 0.6, "distance": 340}), ("Gears", {"target": [30, 100, 104], "yaw": 2.85, "pitch": 0.5, "distance": 200}), ("Tank from above", {"target": [0, 0, 330], "yaw": 2.6, "pitch": 0.95, "distance": 260})): do("view.save", name=n_, camera=cam)
    do("document.metadata.set", values={"project": "Wasserkraftwerk", "description": "The complete test bench for the children's CD water wheels as assembled, to look at and to turn. Bodies with \"nicht drucken\" in their name are bought or found parts. The parts to print are in the designs Wasserkraftwerk - Prüfstand and Wasserkraftwerk - Wasserrad."})
    return C, printed+["Antriebswelle", "Spannmutter", "Nabe", "Zahnrad Generator"], {"kept": sorted(same), "renamed": words}


def run(commands, save, results):
    with tempfile.TemporaryDirectory() as t:
        x, r = pathlib.Path(t)/"script.json", pathlib.Path(t)/"result.json"; x.write_text(json.dumps({"commands": commands}))
        p = subprocess.run([SC, "run", str(x), "--save", str(save), "--results", "--json-out", str(r)], capture_output=True, text=True); res = json.loads(r.read_text()) if r.exists() else {}
        if p.returncode: raise SystemExit(f"SolidCraft stopped: {p.stderr.strip()[-1500:]}\n{json.dumps(res.get('error') if isinstance(res, dict) else '', ensure_ascii=False)}")
        return res


if __name__ == "__main__":
    bench, wheel = option("--bench", HERE/"../pruefstand/build.py"), option("--wheel", HERE/"../wasserrad/build.py"); a = [x for i, x in enumerate(sys.argv[1:], 1) if not x.startswith("--") and sys.argv[i-1] not in ("--bench", "--wheel")]
    out = pathlib.Path(a[0]).resolve() if a else HERE; out.mkdir(parents=True, exist_ok=True); t = time.time(); C, printed, names = script(bench, wheel); n = len(C)
    C += [{"command": "inspect.measure", "params": {}}, {"command": "body.print_faces", "params": {"bodies": printed}}, {"command": "joint.list", "params": {}}, {"command": "inspect.interference", "params": {"budget_s": 900}}, {"command": "document.inspect", "params": {"timeline": "summary", "bodies": "names"}}]
    res = run(C, out/f"{NAME}.sc", True); bad = 0      # SolidCraft keeps the previous design as .sc.bak
    def problem(*t): global bad; bad += 1; print("PROBLEM", *t)
    for q, x in zip(C, res):
        if q["command"] == "sketch.solve" and (x["dof"] or x["status"] != "solved"): problem("sketch", x)
        if isinstance(x, dict) and (x.get("warning") or x.get("warnings")): problem(q["command"], q["params"].get("name", ""), x.get("warning") or x.get("warnings"))
    m, faces, joints, hits, doc = res[n:n+5]
    for f in doc["timeline"]:
        if f.get("error") or f.get("warning"): problem("feature", f)
    for q in m["bodies"]: print(f"{q['name']}: closed {q['closed']}, {q['volume_mm3']/1000:.2f} cm3"); q["closed"] or problem("open body", q["name"])
    if not faces["all_set"]: problem("print faces", faces)
    for i in hits["interferences"]:
        if not str(i.get("intent", "")).startswith("intended"): problem("overlap", i["a"], i["b"], round(i["volume_mm3"], 3))
    if hits["unchecked"]: problem("overlap not checked", hits["unchecked"])
    if joints["conflicts"] or joints["floating"]: problem("joints", joints["conflicts"], joints["floating"])
    print("shared parameters", names["kept"], "renamed", names["renamed"]); print("joints", [(j["name"], j["type"]) for j in joints["joints"]], "links", [(k["a"], k["b"], k.get("ratio")) for k in joints["links"]], "degrees of freedom", joints["dof"])
    print(f"{NAME}.sc: {(out/f'{NAME}.sc').stat().st_size/1e6:.1f} MB, {len(doc['timeline'])} features, {len(m['bodies'])} bodies, {len(hits['interferences'])} overlaps, all meant to be, {time.time()-t:.0f} s, problems {bad}"); sys.exit(bad > 0)
