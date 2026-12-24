# /// script
# requires-python = "==3.13.*"
# dependencies = ["trimesh==4.8.3", "numpy==2.3.4", "scipy==1.16.3", "networkx==3.5"]
# ///
"""Checks that every STL file is a closed body, that its faces point outwards and that plates.json, STL and STEP files belong together.
usage: uv run tools/check_stl.py [part.stl ...]        without names: every STL file of the repository"""
import json
import pathlib
import sys

import trimesh

ROOT = pathlib.Path(__file__).resolve().parents[1]
files = [pathlib.Path(a) for a in sys.argv[1:]] or sorted(p for p in ROOT.glob("**/stl/*.stl"))
bad = []
for f in files:
    m = trimesh.load(f, force="mesh")
    why = [t for t, ok in (("has holes", m.is_watertight), ("has turned faces", m.is_winding_consistent), ("has no volume", m.volume > 0)) if not ok]
    if why:
        bad.append(f"{f.name}: {', '.join(why)}")
if not sys.argv[1:]:
    for spec in sorted(ROOT.glob("*/plates.json")):
        d = json.loads(spec.read_text(encoding="utf-8"))
        for p in [*d["parts"].values(), *d.get("extra", [])]:
            stl = spec.parent / p["stl"]
            for need in (stl, stl.parent.parent / "step" / f"{stl.stem}.step", spec.parent / p["design"]):
                if not need.is_file():
                    bad.append(f"{spec.parent.name}/plates.json names {need.name}, but it is missing")
print("\n".join(bad + [f"check_stl: {len(files)} files, {len(bad)} problems"]))
sys.exit(1 if bad or not files else 0)
