# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "manifold3d==3.2.1"]
# ///
"""Step 1: takes the printed parts of the kit, puts them where they belong on the bench, removes the moulded words and thins out the meshes.

usage: uv run parts.py [DATA]      DATA: folder for the results, default WATER_WHEEL_DATA or anim-cache/water-wheel in the temporary folder

The STL files are only read. Result: DATA/parts.npz. The table is the one from storyboard.md ("Geometry"): p' = R p + T."""
import os, sys, unicodedata
import numpy as np
from manifold3d import Manifold, Mesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from bench import data_folder
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "wasserkraftwerk")
I, DOWN, X, PINION = [[1,0,0],[0,1,0],[0,0,1]], [[1,0,0],[0,-1,0],[0,0,-1]], [[0,0,-1],[0,1,0],[1,0,0]], [[0,0,1],[0,1,0],[-1,0,0]]

# name: (file, R, T, bounds in y/z/x to check, tolerance of the thinning in mm)
PARTS = {
    "basin":  ("pruefstand/stl/Becken.stl", I, (1.55, 46.73, 0), .03),
    "tank":   ("pruefstand/stl/Speicherbecken.stl", I, (-2.30, 2.56, 280), .03),
    "nozzle": ("pruefstand/stl/Ablassstutzen 8 mm.stl", DOWN, (0, 38, 294.5), .01),
    "cap":    ("pruefstand/stl/Füllstutzen.stl", DOWN, (0, -14.37, 364.2), .01),
    "plug":   ("pruefstand/stl/Stopfen.stl", DOWN, (-32, 57.9, 366.7), .01),
    "mount":  ("pruefstand/stl/Generatorlager RF-300.stl", X, (60.3, 123, 115.25), .01),
    "shaft":  ("wasserrad/stl/Antriebswelle.stl", X, (44.5, 84, 102), .012),
    "nut":    ("wasserrad/stl/Spannmutter.stl", X, (-13.7, 84, 102), .015),
    "hub":    ("wasserrad/stl/Nabe.stl", X, (13.73, 84, 102), .015),
    "pinion": ("wasserrad/stl/Zahnrad Generator.stl", PINION, (36.5, 123, 102), .008),
}
EXPECTED = {   # x, y, z from..to on the bench, storyboard.md
    "basin": (-75, 75, -53, 173, 0, 134), "tank": (-53, 53, -53, 65.8, 280, 366.1), "nozzle": (-20, 20, 28.2, 47.8, 272, 294.5), "cap": (-9.1, 9.1, -29.9, -2.9, 340.6, 364.2), "plug": (-48, -16, 50.1, 65.7, 248.6, 366.7),
    "mount": (46.4, 60.3, 106.3, 139.7, 85.9, 134), "shaft": (-26, 44.5, 51.9, 116.1, 69.9, 134.1), "nut": (-44.5, -13.7, 70.9, 97.1, 87.5, 116.5), "hub": (-13.6, 13.7, 73.6, 94.4, 91, 113), "pinion": (36.5, 45.5, 114.1, 131.9, 93.1, 110.9)}
# moulded words and numbers: (cut or fill, boxes)
WORDS = {
    "basin": ("cut", [((47, 122, 21), (48.42, 158, 67))]), "tank": ("cut", [((-18, 49.98, 303), (18, 51, 336))]), "mount": ("fill", [((48.38, 111.5, 116.2), (49.8, 134.5, 123.2))]),
    "nozzle": ("fill", [((10, 33.9, 293.4), (18, 42.1, 294.52)), ((-18, 33.9, 293.4), (-10, 42.1, 294.52))])}

def find(path):
    """The names use real umlauts, macOS may store them decomposed."""
    d, n = os.path.split(os.path.join(KIT, path)); nf = lambda s: unicodedata.normalize("NFC", s)
    return next(os.path.join(d, f) for f in os.listdir(d) if nf(f) == nf(n))

def read(path):
    b = open(path, "rb").read(); n = int.from_bytes(b[80:84], "little"); return np.frombuffer(b, np.dtype([("f", "<f4", (4, 3)), ("a", "<u2")]), n, 84)["f"][:, 1:].reshape(-1, 3).astype(float)

def solid(tri):
    _, i, inv = np.unique(np.round(tri * 1e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    m = Manifold(Mesh(tri[i].astype(np.float32), f.astype(np.uint32)))
    if m.status().name != "NoError" or m.is_empty(): sys.exit(f"not a closed solid: {m.status()}")
    return m

def main():
    out, total = {}, 0; d = data_folder(sys.argv[1] if len(sys.argv) > 1 else None)
    for name, (path, R, T, tol) in PARTS.items():
        tri = read(find(path)) @ np.array(R, float).T + T; m = solid(tri); before = m.num_tri(); v0 = m.volume()
        if name in WORDS:
            how, boxes = WORDS[name]
            for lo, hi in boxes: b = Manifold.cube(tuple(np.subtract(hi, lo)), False).translate(tuple(map(float, lo))); m = m - b if how == "cut" else m + b
        m = m.simplify(tol); g = m.to_mesh(); v, f = np.asarray(g.vert_properties)[:, :3].astype(float), np.asarray(g.tri_verts).astype(np.int64)
        got = np.stack([v.min(0), v.max(0)], 1).ravel(); err = np.abs(got - EXPECTED[name]).max()
        print(f"{name:7} {before:7} -> {len(f):6} triangles, volume {v0:9.0f} -> {m.volume():9.0f} mm3, bounds within {err:.2f} mm")
        if err > .11: sys.exit(f"{name} does not lie where the storyboard says: {got.round(2)}")
        out[name + "_v"], out[name + "_f"] = v, f; total += len(f)
    np.savez_compressed(os.path.join(d, "parts.npz"), **out); print(f"{total} triangles in {os.path.join(d, 'parts.npz')}")
if __name__ == "__main__": main()
