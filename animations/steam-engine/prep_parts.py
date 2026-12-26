# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.3.3", "trimesh==4.8.2"]
# ///
"""Packs the assembled engine into engine.npz (kit coordinates, piston at the top). Only needed when the kit changes.
usage: uv run prep_parts.py FOLDER     FOLDER holds one STL per part in its place, written by placed() in dampfmaschine/checks/engine.py"""
import pathlib, sys, unicodedata
import numpy as np, trimesh

ENGLISH = {"Zylinder": "cylinder", "Zylinderboden": "bottom", "Kolben": "piston", "Kolbenstange": "rod", "Pleuel": "conrod", "Schwungrad": "wheel", "Ventilkurbel": "crank", "Ventilstange": "valverod", "Schieber": "slider",
           "Ventildeckel": "cover", "Mundstück": "mouth", "Mundstueck": "mouth", "Kamin": "chimney", "Gestell": "frame", "Fuß": "foot", "Fuss": "foot"}
out = {}
for f in sorted(pathlib.Path(sys.argv[1]).glob("*.stl")):
    n = ENGLISH.get(unicodedata.normalize("NFC", f.stem))
    if n: m = trimesh.load(f); m.merge_vertices(); out[n + "_v"] = m.vertices.astype(np.float32); out[n + "_f"] = m.faces.astype(np.uint16 if len(m.vertices) < 65536 else np.uint32); print(f"{n:9s} {len(m.faces):6d} triangles, watertight {m.is_watertight}, {m.bounds.round(1).tolist()}")
np.savez_compressed(pathlib.Path(__file__).with_name("engine.npz"), **out)
