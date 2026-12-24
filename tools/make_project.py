# /// script
# requires-python = "==3.13.*"
# dependencies = ["pyvista==0.46.3", "pillow==11.3.0"]
# ///
"""Build a Bambu Studio project with several named plates and settings per part from print-ready STL files.

usage: uv run tools/make_project.py KIT/plates.json "KIT/Kit.3mf"        (after a change in SolidCraft use update.py, it exports the parts first)
plates.json (paths relative to that file):
  {"title": "...",
   "parts":  {"key": {"stl": "stl/Teil.stl", "design": "Kit.sc", "name": "Teil", "color": "#2f7f7c", "pad": 5, "settings": {"wall_loops": "4"}}},
   "plates": [{"name": "1 Probe", "items": [["key", count, rotation_in_degrees], ...], "spacing": 6},
              {"name": "2 Serie", "at": [["key", rotation_in_degrees, centre_x, centre_y], ...]}]}
"items" are laid out in rows, "pad" is free space around a part (for its brim). "at" places parts by the centre of their outline.
"design" (with "body", "row", "chord" and "lay": false for a part that already lies right, if needed) and the list "extra" are only for update.py.
Optional, for a kit that is not printed in SUNLU PLA+ 2.0 on the Cool Plate:
   "filament": "Bambu PETG Translucent @BBL X1C"              a vendor preset by its name; without it SUNLU PLA+ 2.0 with 60 degrees on the plate
   "filament_settings": {"nozzle_temperature": "250"}         changes to that preset
   "bed": "High Temp Plate"                                   Cool Plate (standard), Engineering Plate, High Temp Plate (= smooth PEI), Textured PEI Plate
Keep clear of the front left corner (18 x 28 mm, blocked) and of the purge and calibration lines (y below 15 mm). The base is 0.20 mm Standard on the X1 Carbon with
0.4 mm nozzle, Cool Plate. A filament preset of your own called OWN_FILAMENT (see below) is used if it exists. Bambu Studio slices every plate as a final check."""
import json
import math
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET
import zipfile
from xml.sax.saxutils import escape

import slice as slicer
import find_apps

BED, STEP = 256.0, 256 * 1.2
PROCESS, FILAMENT, OWN_FILAMENT = "0.20mm Standard @BBL X1C", "SUNLU PLA+ 2.0 @BBL X1C", "SUNLU PLA+ 2.0 60 Deg"
BEDS = {"Cool Plate": "cool_plate_temp", "Engineering Plate": "eng_plate_temp", "High Temp Plate": "hot_plate_temp", "Textured PEI Plate": "textured_plate_temp"}
PRESETS = find_apps.bambu_presets()
CORE = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06"'
XML = '<?xml version="1.0" encoding="UTF-8"?>\n'
REL = "http://schemas.openxmlformats.org/package/2006"
HELP = "Change the places in plates.json or take this plate out there, then run the command again. The .3mf file still holds the old parts."


def read_stl(path):
    data = pathlib.Path(path).read_bytes()
    count = struct.unpack("<I", data[80:84])[0]
    if len(data) != 84 + 50 * count:
        raise SystemExit(f"{path} is not a binary STL")
    index, points, faces = {}, [], []
    for i in range(count):
        f = struct.unpack_from("<9f", data, 96 + 50 * i)
        t = []
        for p in (f[:3], f[3:6], f[6:]):
            if p not in index:
                index[p] = len(points)
                points.append(p)
            t.append(index[p])
        if len(set(t)) == 3:
            faces.append(t)
    return points, faces


def filament(spec):
    """(settings, name, names of changed settings, vendor preset it comes from)"""
    if "filament" in spec:
        data, changed = slicer.profile("filament", spec["filament"]), spec.get("filament_settings", {})
        for key, value in changed.items():
            if key not in data:
                raise SystemExit(f"filament preset {spec['filament']} has no setting {key}")
            data[key] = [value] * len(data[key]) if isinstance(data[key], list) else value
        return data, spec["filament"], sorted(changed), spec["filament"]
    data = slicer.profile("filament", FILAMENT)
    own = list(PRESETS.glob(f"*/filament/{OWN_FILAMENT}.json"))
    if not own:
        changed = {"cool_plate_temp": ["60"], "cool_plate_temp_initial_layer": ["60"]}
        data.update(changed)
        return data, FILAMENT, sorted(changed), FILAMENT
    skip = {"name", "inherits", "from", "type", "version", "setting_id", "filament_settings_id", "base_id", "filament_id"}
    changed = {k: v for k, v in json.loads(own[0].read_text()).items() if k in data and data[k] != v and k not in skip}
    data.update(changed)
    return data, OWN_FILAMENT, sorted(changed), FILAMENT


def reach(points, deg, x, y):
    """how far a part on the bed goes in each of 360 directions"""
    out = []
    for a in range(360):
        c, s, u, v = math.cos(math.radians(a - deg)), math.sin(math.radians(a - deg)), math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(max(p[0] * c + p[1] * s for p in points) + x * u + y * v)
    return out


def outer(points):
    """the corners of the convex outline seen from above"""
    pts, hull = sorted({(p[0], p[1]) for p in points}), []
    for run in (pts, pts[::-1]):
        side = []
        for p in run:
            while len(side) > 1 and (side[-1][0] - side[-2][0]) * (p[1] - side[-2][1]) <= (side[-1][1] - side[-2][1]) * (p[0] - side[-2][0]):
                side.pop()
            side.append(p)
        hull += side[:-1]
    return hull


def own_changes(project, spec):
    """settings that somebody changed in the project file in Bambu Studio and that plates.json does not know"""
    known = {p["name"]: p.get("settings", {}) for p in spec["parts"].values()}
    found = []
    try:
        with zipfile.ZipFile(project) as z:
            objects = ET.fromstring(z.read("Metadata/model_settings.config")).findall("object")
            process = (json.loads(z.read("Metadata/project_settings.config")).get("different_settings_to_system") or [""])[0]
    except (zipfile.BadZipFile, KeyError, ET.ParseError, ValueError):
        return ["the file could not be read"]
    for o in objects:
        data = {m.get("key"): m.get("value") for m in o.findall("metadata")}
        name = data.pop("name", "?")
        data.pop("extruder", None)
        if name not in known:
            found.append(f"{name}: this part is not in plates.json")
            continue
        found += [f"{name}: {k} = {v}" for k, v in data.items() if v is not None and str(known[name].get(k)) != v]
        found += [f"{name}: {k} was taken out" for k in known[name] if k not in data]
    return found + [f"all parts: {k}" for k in process.split(";") if k]


def layout(plate, parts):
    """Rows of parts, deepest first; returns [(key, degrees, x, y)] for the part origins on a bed from 0 to 256."""
    def outline(key, deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        xs = [p[0] * c - p[1] * s for p in parts[key]["points"]]
        ys = [p[0] * s + p[1] * c for p in parts[key]["points"]]
        return max(xs) - min(xs), max(ys) - min(ys), (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    if "at" in plate:
        placed, reaches, hulls = [], [], {}
        for key, deg, x, y in plate["at"]:
            w, d, mx, my = outline(key, deg)
            if min(x - w / 2, y - d / 2) < 1 or max(x + w / 2, y + d / 2) > BED - 1 or (x - w / 2 < 18 and y - d / 2 < 28):
                raise SystemExit(f"plate '{plate['name']}': {key} at {x}, {y} leaves the usable bed. {HELP}")
            placed.append((key, deg, x - mx, y - my))
            mine = reach(hulls.setdefault(key, outer(parts[key]["points"])), deg, x - mx, y - my)
            for (k, _, u, v), other in zip(plate["at"], reaches):
                if max(-mine[a] - other[a - 180] for a in range(360)) < 0:
                    raise SystemExit(f"plate '{plate['name']}': {key} at {x}, {y} overlaps {k} at {u}, {v}. {HELP}")
            reaches.append(mine)
        return placed
    gap, boxes = plate.get("spacing", 6), []
    for key, count, deg in plate["items"]:
        w, d, mx, my = outline(key, deg)
        pad = 2 * parts[key].get("pad", 0)
        boxes += [(key, deg, w + pad, d + pad, mx, my)] * count
    boxes.sort(key=lambda b: (-b[3], -b[2]))
    rows = []
    for b in boxes:
        row = next((r for r in rows if r["width"] + gap + b[2] <= BED - 6), None)
        if row:
            row["boxes"].append(b)
            row["width"] += gap + b[2]
        else:
            rows.append({"boxes": [b], "width": b[2], "depth": b[3]})
    depth = sum(r["depth"] for r in rows) + gap * (len(rows) - 1)
    if depth > BED - 6 or any(r["width"] > BED - 2 for r in rows):
        raise SystemExit(f"plate '{plate['name']}' is too full: {depth:.0f} mm deep, rows {[round(r['width']) for r in rows]} mm wide. {HELP}")
    placed, y = [], (BED - depth) / 2 + plate.get("shift_y", 0)
    for r in rows:
        x = (BED - r["width"]) / 2
        for key, deg, w, d, mx, my in r["boxes"]:
            placed.append((key, deg, x + w / 2 - mx, y + r["depth"] / 2 - my))
            x += w + gap
        y += r["depth"] + gap
    return placed


def preview(placed, parts, png, size=512):
    import pyvista as pv
    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, window_size=(size, size))
    pl.set_background("#eef1f3")
    pl.add_mesh(pv.Box((0, BED, 0, BED, -1.5, -0.2)), color="#d5dadd")
    for key, deg, x, y in placed:
        m = pv.read(parts[key]["path"])
        m.rotate_z(deg, inplace=True, point=(0, 0, 0))
        m.translate((x, y, -m.bounds[4]), inplace=True)
        pl.add_mesh(m, color=parts[key].get("color", "#2f7f7c"), ambient=0.25, diffuse=0.75, specular=0.1)
    pl.camera_position = [(BED / 2 - 330, -420, 430), (BED / 2, BED / 2, 30), (0, 0, 1)]
    pl.camera.parallel_projection = True
    pl.camera.parallel_scale = 190
    pl.screenshot(str(png))
    pl.close()


def main(spec_file, out):
    spec_file, out = pathlib.Path(spec_file).resolve(), pathlib.Path(out).resolve()
    spec = json.loads(spec_file.read_text())
    parts = spec["parts"]
    for i, p in enumerate(parts.values()):
        p["path"] = str(spec_file.parent / p["stl"])
        p["points"], p["faces"] = read_stl(p["path"])
        p["mesh"], p["object"], p["bottom"] = 2 * i + 1, 2 * i + 2, min(v[2] for v in p["points"])
    fil, fil_name, fil_changes, vendor = filament(spec)
    bed = spec.get("bed", "Cool Plate")
    if bed not in BEDS or fil[BEDS[bed]][0] == "0":
        raise SystemExit(f"{fil_name} is not made for the plate '{bed}'. Possible: {', '.join(k for k, v in BEDS.items() if fil[v][0] != '0')}")
    config = {}
    for block in (slicer.profile("machine", slicer.MACHINE), slicer.profile("process", PROCESS), fil):
        config.update({k: v for k, v in block.items() if k not in ("type", "from", "name", "inherits", "instantiation", "setting_id", "compatible_printers", "compatible_prints", "description", "filament_id")})
    config.update({"from": "project", "name": "project_settings", "version": "02.08.02.61", "printer_settings_id": slicer.MACHINE,
                   "print_settings_id": PROCESS, "filament_settings_id": [fil_name], "filament_ids": [fil.get("filament_id", "")], "filament_colour": [spec.get("color", "#1F572F")], "curr_bed_type": bed,
                   "different_settings_to_system": ["", ";".join(fil_changes), ""], "inherits_group": ["", vendor if fil_name != vendor else "", ""]})

    tmp = pathlib.Path(tempfile.mkdtemp())
    cols = math.ceil(math.sqrt(len(spec["plates"])))
    items, plates, copies = [], [], dict.fromkeys(parts, 0)
    for i, plate in enumerate(spec["plates"]):
        placed, members = layout(plate, parts), []
        preview(placed, parts, tmp / f"plate_{i + 1}.png")
        preview(placed, parts, tmp / f"plate_{i + 1}_small.png", 128)
        for key, deg, x, y in placed:
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            x, y = x + (i % cols) * STEP, y - (i // cols) * STEP
            items.append(f'<item objectid="{parts[key]["object"]}" transform="{c:.9g} {s:.9g} 0 {-s:.9g} {c:.9g} 0 0 0 1 {x:.6g} {y:.6g} {-parts[key]["bottom"]:.6g}" printable="1"/>')
            members.append((parts[key]["object"], copies[key]))
            copies[key] += 1
        plates.append((plate["name"], members))

    draft = tmp / "project.3mf"
    with zipfile.ZipFile(draft, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", XML + f'<Types xmlns="{REL}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="png" ContentType="image/png"/></Types>')
        z.writestr("_rels/.rels", XML + f'<Relationships xmlns="{REL}/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
                   f'<Relationship Target="/Metadata/plate_1.png" Id="rel-2" Type="{REL}/relationships/metadata/thumbnail"/></Relationships>')
        z.writestr("3D/_rels/3dmodel.model.rels", XML + f'<Relationships xmlns="{REL}/relationships">' + "".join(
            f'<Relationship Target="/3D/Objects/object_{p["mesh"]}.model" Id="rel-{p["mesh"]}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>' for p in parts.values()) + "</Relationships>")
        z.writestr("3D/3dmodel.model", XML + f'<model unit="millimeter" xml:lang="en-US" {CORE} xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" requiredextensions="p">\n'
                   f' <metadata name="Application">BambuStudio-02.08.02.61</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{escape(spec["title"])}</metadata>\n <resources>\n'
                   + "".join(f'  <object id="{p["object"]}" p:UUID="{uuid.uuid4()}" type="model"><components><component p:path="/3D/Objects/object_{p["mesh"]}.model" objectid="{p["mesh"]}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/></components></object>\n' for p in parts.values())
                   + f' </resources>\n <build p:UUID="{uuid.uuid4()}">\n  ' + "\n  ".join(items) + "\n </build>\n</model>\n")
        for p in parts.values():
            z.writestr(f'3D/Objects/object_{p["mesh"]}.model', XML + f'<model unit="millimeter" xml:lang="en-US" {CORE} requiredextensions="p">\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
                       f' <resources><object id="{p["mesh"]}" p:UUID="{uuid.uuid4()}" type="model"><mesh><vertices>\n' + "\n".join(f'<vertex x="{v[0]:.6g}" y="{v[1]:.6g}" z="{v[2]:.6g}"/>' for v in p["points"])
                       + "\n</vertices><triangles>\n" + "\n".join(f'<triangle v1="{t[0]}" v2="{t[1]}" v3="{t[2]}"/>' for t in p["faces"]) + "\n</triangles></mesh></object></resources><build/>\n</model>\n")
        meta = ["<config>"]
        for p in parts.values():
            meta += [f'  <object id="{p["object"]}">', f'    <metadata key="name" value="{escape(p["name"])}"/>', '    <metadata key="extruder" value="1"/>']
            meta += [f'    <metadata key="{k}" value="{escape(str(v))}"/>' for k, v in p.get("settings", {}).items()]
            meta += [f'    <part id="{p["mesh"]}" subtype="normal_part">', f'      <metadata key="name" value="{escape(p["name"])}"/>', '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>', "    </part>", "  </object>"]
        for i, (name, members) in enumerate(plates, 1):
            meta += ["  <plate>", f'    <metadata key="plater_id" value="{i}"/>', f'    <metadata key="plater_name" value="{escape(name)}"/>', '    <metadata key="locked" value="false"/>', f'    <metadata key="thumbnail_file" value="Metadata/plate_{i}.png"/>']
            for obj, k in members:
                meta += ["    <model_instance>", f'      <metadata key="object_id" value="{obj}"/>', f'      <metadata key="instance_id" value="{k}"/>', "    </model_instance>"]
            meta.append("  </plate>")
            for png in (f"plate_{i}.png", f"plate_{i}_small.png"):
                z.write(tmp / png, f"Metadata/{png}")
        z.writestr("Metadata/model_settings.config", XML + "\n".join(meta + ["</config>"]))
        z.writestr("Metadata/project_settings.config", json.dumps(config, indent=1, ensure_ascii=False))

    check = tmp / out.stem
    check.mkdir()
    r = subprocess.run([slicer.BAMBU, "--debug", "1", "--datadir", str(tmp / "data"), "--outputdir", str(check), "--slice", "0", str(draft)], capture_output=True, text=True, cwd=check)
    if r.returncode:
        raise SystemExit(f"Bambu Studio refused the project ({r.returncode}):\n{(r.stdout + r.stderr)[-1500:]}\nkept in {tmp}")
    out.parent.mkdir(parents=True, exist_ok=True)
    lost = own_changes(out, spec) if out.exists() else []
    if out.exists():
        shutil.copyfile(out, out.with_name(out.name + ".bak"))
    shutil.copyfile(draft, out)
    if lost:
        print(f"NOT CARRIED OVER, changed in Bambu Studio and not in {spec_file.name}:", *lost, sep="\n  ")
        print(f'Write them into {spec_file.name} under "settings" of the part and run the command again. The project before that is kept as {out.name}.bak.')
    print(f"{out.name}: {out.stat().st_size / 1e6:.1f} MB, plates {[p[0] for p in plates]}")
    subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("sliceinfo.py")), str(check)])
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
