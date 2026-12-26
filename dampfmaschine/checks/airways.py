# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "manifold3d==3.2.1", "networkx==3.5", "shapely==2.1.2", "rtree==1.4.1"]
# ///
"""Where can the air go? Fills the hollow space of the engine with cells of 0.5 mm at 12 angles and looks which spaces hang together:
mouthpiece, chimney, space above and space below the piston. Between two angles the slider only opens or closes.
usage: uv run checks/airways.py
The gaps round piston, rod and slider (0.05 to 0.15 mm) are closed for this, so leaks do not count here. They have to be tried on a printed engine."""
import pathlib, sys, tempfile
import numpy as np, shapely
from scipy import ndimage
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import engine as E, motion

H = .5; X, Y, Z = np.arange(-20.13, 20, H), np.arange(48.6, 120, H), np.arange(-35.6, 16, H); XX, ZZ = np.meshgrid(X, Z, indexing="ij")
LAY = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)          # x stays, z becomes the second coordinate of the section


def solid(mesh):
    """cells that lie inside the part, cut layer by layer"""
    grid = np.zeros((len(Y), len(X), len(Z)), bool)
    for i, y in enumerate(Y):
        if not mesh.bounds[0, 1] < y < mesh.bounds[1, 1]: continue
        cut = mesh.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
        if cut is None: continue
        flat, _ = cut.to_2D(to_2D=LAY-np.array([[0]*4, [0]*4, [0, 0, 0, y], [0]*4]))
        for outline in flat.polygons_full: grid[i] |= shapely.contains_xy(outline, XX, ZZ)
    return grid


def cell(x, y, z): return np.abs(Y-y).argmin(), np.abs(X-x).argmin(), np.abs(Z-z).argmin()


with tempfile.TemporaryDirectory() as tmp: m = motion.parts(E.placed(tmp))
fixed = solid(m["Zylinder"]) | solid(m["Zylinderboden"]) | solid(m["Ventildeckel"]) | solid(m["Kamin"])
for i, y in enumerate(Y): fixed[i] |= (XX**2+(y-E.VALVE)**2 < 100) & (ZZ < -34)                                      # a lid on the inlet, where the mouthpiece sits
bad = 0
for deg in range(0, 360, 30):
    T, piston, slider = E.pose(deg); grid = fixed.copy()
    for part in ("Kolben", "Kolbenstange", "Schieber"):
        q = m[part].copy()
        if part == "Schieber": q.vertices[:, 2] = np.where(q.vertices[:, 2] < -22.6, -24.32, -20.98); q.vertices[:, 0] *= 1.03       # touches seat and cover
        else: q.apply_scale((1.012, 1, 1.012) if part == "Kolben" else (1.05, 1, 1.05))
        grid |= solid(q.apply_transform(T[part]))
    rooms, _ = ndimage.label(~grid); mouth, top, below, out = (rooms[cell(*p)] for p in ((0, E.VALVE, -30), (0, 94, 0), (8.5, 53, 0), (9.5, 110, -18)))
    name = lambda room: "fresh air" if room == mouth else "chimney" if room == out else "closed"
    want = ("closed", "closed") if deg % 180 == 0 else ("fresh air", "chimney") if deg < 180 else ("chimney", "fresh air"); right = (name(top), name(below)) == want and mouth != out; bad += not right
    print(f"{deg:4d} degrees, piston {piston:6.1f} mm, slider {slider:5.1f} mm | above the piston: {name(top):9s} | below: {name(below):9s} | {'as wanted' if right else 'WRONG'}")
print(f"12 angles, {bad} wrong. Air never gets from the mouthpiece straight into the chimney" if not bad else f"12 angles, {bad} wrong"); sys.exit(1 if bad else 0)
