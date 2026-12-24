#!/usr/bin/env python3
"""Builds Dampfboot.3mf from stl/ and plates.json and stores the filament change in it ("change" in plates.json: height and second colour).
usage: python3 project.py [--pause] [output.3mf]       (standard library only; --pause: one filament and a pause, for a printer without an AMS)
tools/make_project.py cannot store a change by height, so this script adds it afterwards. Then Bambu Studio slices both plates, and the script looks up the change in the result."""
import json, pathlib, re, shutil, subprocess, sys, tempfile, zipfile
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
TOOLS = HERE.parent/"tools"; sys.path.insert(0, str(TOOLS))
import slice as slicer

pause = "--pause" in sys.argv; out = pathlib.Path(next((a for a in sys.argv[1:] if not a.startswith("--")), HERE/"Dampfboot.3mf")).resolve()
spec = json.loads((HERE/"plates.json").read_text()); z, colour = spec["change"]["z"], spec["change"]["color"]; tmp = pathlib.Path(tempfile.mkdtemp()); plain, new = tmp/"plain.3mf", tmp/"new.3mf"
subprocess.run([*find_apps.NICE, "uv", "run", "-q", str(TOOLS/"make_project.py"), str(HERE/"plates.json"), str(plain)], check=True, stdout=subprocess.DEVNULL)


def second_filament(c):
    """the same filament twice, each list written once per filament, as Bambu Studio saves it"""
    keys = set(slicer.profile("filament", "SUNLU PLA+ 2.0 @BBL X1C")) | {"filament_settings_id", "filament_ids", "filament_colour", "pre_start_fan_time"}
    for k in keys:
        if isinstance(c.get(k), list): c[k] = c[k]*2
    n = len(c["filament_extruder_variant"])//2
    c.update(filament_colour=[spec["color"], colour], filament_self_index=["1"]*n+["2"]*n, filament_map=["1", "1"], flush_volumes_matrix=["0", "280", "280", "0"], flush_volumes_vector=["140"]*4, flush_multiplier=["1"])
    for k in ("different_settings_to_system", "inherits_group"): process, filament, printer = c[k]; c[k] = [process, filament, filament, printer]
    return c


plates = range(1, len(spec["plates"])+1)
layer = f'<layer top_z="{z}" type="1" extruder="1" color="" extra="" gcode="M400 U1"/>\n<mode value="SingleExtruder"/>' if pause else f'<layer top_z="{z}" type="2" extruder="2" color="{colour}" extra="" gcode="tool_change"/>\n<mode value="MultiAsSingle"/>'
with zipfile.ZipFile(plain) as a, zipfile.ZipFile(new, "w", zipfile.ZIP_DEFLATED) as b:
    for i in a.namelist():
        d = a.read(i)
        if i == "Metadata/project_settings.config" and not pause: d = json.dumps(second_filament(json.loads(d)), indent=1, ensure_ascii=False).encode()
        b.writestr(i, d)
    b.writestr("Metadata/custom_gcode_per_layer.xml", '<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n'+"".join(f'<plate>\n<plate_info id="{p}"/>\n{layer}\n</plate>\n' for p in plates)+"</custom_gcodes_per_layer>\n")

check = tmp/"check"; check.mkdir()
r = subprocess.run([*find_apps.NICE, slicer.BAMBU, "--debug", "1", "--datadir", str(tmp/"data"), "--outputdir", str(check), "--slice", "0", str(new)], capture_output=True, text=True, cwd=check)
if r.returncode: raise SystemExit(f"Bambu Studio refused the project ({r.returncode}):\n{(r.stdout+r.stderr)[-1500:]}\nkept in {tmp}")
for p in plates:
    height, found, text = None, [], (check/f"plate_{p}.gcode").read_text()
    for l in text.split("\n"):
        if l.startswith("; Z_HEIGHT:"): height = float(l.split(":")[1])
        elif height and re.match(r"M400 U1" if pause else r"T[01]\b", l): found.append((l.split()[0] if not pause else "pause", height))
    if [h for _, h in found] != [z]: raise SystemExit(f"plate {p}: the change should come once at {z} mm, found {found}. Kept in {tmp}")
    t = re.search(r"total estimated time: (.*)", text)[1]; g = re.search(r"total filament weight \[g\] : (.*)", text)[1].split(",")
    print(f"plate {p}: {found[0][0]} at {found[0][1]} mm, {t}, "+" + ".join(f"{float(v):.0f} g" for v in g))
    if "--gcode" in sys.argv: shutil.copy(check/f"plate_{p}.gcode", out.parent)
shutil.copyfile(new, out); shutil.rmtree(tmp, ignore_errors=True); print(f"{out.name}: {out.stat().st_size/1e6:.1f} MB")
