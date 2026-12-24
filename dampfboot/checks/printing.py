"""Printability of the STL files and print time of the boat with the settings from plates.json.   usage: printing.py"""
import json, subprocess, sys, tempfile
from boat import KIT, REPO

for part in ("Boot", "Biegehilfe"):
    r = subprocess.run(["uv", "run", "-q", str(REPO/"tools/printcheck.py"), str(KIT/f"stl/{part}.stl")], capture_output=True, text=True); print(r.stdout.strip() or r.stderr[-500:])
same = (KIT/"stl/Biegehilfe.stl").read_bytes() == (REPO/"dampfboot/stl/Biegehilfe.stl").read_bytes(); print("Biegehilfe.stl is", "byte for byte the file of the kit Dampfboot" if same else "DIFFERENT from the kit Dampfboot")
spec = json.loads((KIT/"plates.json").read_text())["parts"]["boot"]["settings"]
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, str(REPO/"tools/slice.py"), t+"/s", str(KIT/"stl/Boot.stl"), *(a for k, v in spec.items() for a in ("--set", f"{k}={v}"))], capture_output=True, text=True); print("one boat:"+(r.stdout or r.stderr).split("==")[-1].split("\n", 1)[-1].rstrip())
