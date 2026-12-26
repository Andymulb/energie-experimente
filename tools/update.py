# /// script
# requires-python = "==3.13.*"
# dependencies = ["pyvista==0.46.3", "pillow==11.3.0"]
# ///
"""Brings changes made in SolidCraft into the print files of a kit.

usage: uv run tools/update.py KIT        KIT = dampfmaschine, archimedische-schraube, wasserkraftwerk, dampfboot or teslaventil

Save the design in SolidCraft first. This exports every part named in KIT/plates.json to stl/ (as it lies on the bed) and step/ (as placed in the
design) and then builds the print project again with all plates and settings. The design files are only read. build.py is not used: it would
bring back the default values."""
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

import make_project
import find_apps

SC = find_apps.solidcraft()


def active_row(design):
    """name of the row of the configuration table with which the design was saved"""
    r = subprocess.run([SC, "exec", "--in", str(design), "config.table", "{}"], capture_output=True, text=True)
    return json.loads(r.stdout).get("active") if not r.returncode else None


def main(kit):
    kit = pathlib.Path(kit).resolve()
    spec = json.loads((kit / "plates.json").read_text())
    jobs = {}
    for part in [*spec["parts"].values(), *spec.get("extra", [])]:
        jobs.setdefault((part["design"], part.get("row")), []).append(part)
    changed = []
    with tempfile.TemporaryDirectory() as tmp:
        for (design, row), parts in jobs.items():
            # activating a row sets its values again, so the active row must be left alone: it may hold a value that was just changed
            commands = [{"command": "config.activate", "params": {"row": row, "reply": "short"}}] if row and row != active_row(kit / design) else []
            before = {}
            for p in parts:
                stl = kit / p["stl"]
                step = stl.parent.parent / "step" / f"{stl.stem}.step"
                before[stl] = hashlib.sha256(stl.read_bytes()).digest() if stl.exists() else b""
                mesh = {"chord": p["chord"]} if "chord" in p else {"quality": "fine"}
                body = [p.get("body", p["name"])]
                commands += [{"command": "file.export", "params": {"path": str(stl), "bodies": body, "lay_on_print_faces": p.get("lay", True), **mesh}},
                             {"command": "file.export", "params": {"path": str(step), "bodies": body}}]
            script = pathlib.Path(tmp) / "export.json"
            script.write_text(json.dumps({"commands": commands}))
            r = subprocess.run([SC, "run", str(script), "--in", str(kit / design), "--quiet"], capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(f"SolidCraft could not export from {design}:\n{(r.stdout + r.stderr)[-1500:]}")
            changed += [stl.name for stl, old in before.items() if hashlib.sha256(stl.read_bytes()).digest() != old]
    print("changed parts:", ", ".join(changed) or "none")
    if (kit / "project.py").exists():  # a kit with its own last step, for example a filament change by height
        project = kit / f"{spec['title']}.3mf"
        if project.exists():
            project.with_name(project.name + ".bak").write_bytes(project.read_bytes())
        raise SystemExit(subprocess.run([sys.executable, str(kit / "project.py")]).returncode)
    make_project.main(kit / "plates.json", kit / f"{spec['title']}.3mf")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
