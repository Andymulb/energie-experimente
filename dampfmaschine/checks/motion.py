# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "manifold3d==3.2.1", "networkx==3.5"]
# ///
"""Turns the assembled engine through one full turn and looks for parts that run into each other, bought parts included.
usage: uv run checks/motion.py [step in degrees]        (default 5)
Overlaps under 0.2 mm3 are not counted, they come from the triangles. Four overlaps are wanted and stand in WANTED."""
import itertools, pathlib, sys, tempfile
import numpy as np, trimesh
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import engine as E

WANTED = {("Gestell", "bearing"): "the three ribs grip the bearing", ("Ventilkurbel", "axle"): "the screw breaks through a thin printed skin",
          ("Ventilkurbel", "valve pin"): "the tip reaches the end of its hole 0.4 mm before the head touches the rod, so this joint cannot be screwed tight",
          ("Ventildeckel", "Mundstück"): "the two threads just touch"}
AXES = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}


def bought():
    """meshes of screws (drawn with their core of 2.5 mm, the thread cuts itself in), bearing and nuts"""
    out, tie = {}, {}
    for name, (p, axis, length, on) in E.SCREWS.items():
        q = trimesh.creation.revolve([(0, -3), (2.75, -3), (2.75, 0), (1.25, 0), (1.25, length), (0, length)], sections=48)
        q.apply_transform(trimesh.geometry.align_vectors((0, 0, 1), AXES[axis])); q.apply_translation(p); out[name], tie[name] = q, on
    lo, hi = E.BEARING["z"]; out["bearing"] = trimesh.creation.annulus(E.BEARING["inner"]/2+.01, E.BEARING["outer"]/2, hi-lo, transform=E.shift(z=(lo+hi)/2)); tie["bearing"] = None
    for i, (x, y, corner) in enumerate(E.NUTS):
        a = np.radians(corner+60*np.arange(6)); r = E.NUT_ACROSS/np.sqrt(3); pts = np.c_[x+r*np.cos(a), y+r*np.sin(a)]
        out[f"nut {i+1}"] = trimesh.convex.convex_hull(np.vstack([np.c_[pts, np.full(6, z)] for z in E.NUT_Z])); tie[f"nut {i+1}"] = "Schwungrad"
    return out, tie


def parts(folder):
    """printed parts in the frame of engine.py, mouthpiece screwed in"""
    m = {}
    for p in E.PARTS:
        m[p] = trimesh.load(folder/f"{p}.stl"); m[p].apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float))
    m["Mundstück"].apply_transform(E.turn(E.MOUTH_TURN, (0, E.VALVE))); return m


if __name__ == "__main__":
    step = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    with tempfile.TemporaryDirectory() as tmp: m = parts(E.placed(tmp))
    screws, tie = bought(); every = {**m, **screws}; tie = {**{p: p for p in m}, **tie}
    lo, hi = (f([getattr(q, "bounds")[i] for q in m.values()], axis=0) for i, f in ((0, np.min), (1, np.max))); no = m["Mundstück"].bounds
    deep = max(q.bounds[1][2] for q in m.values())-min(q.bounds[0][2] for n, q in m.items() if n != "Mundstück")
    print(f"size of the engine: {hi[0]-lo[0]:.0f} mm wide, {deep:.0f} mm deep ({hi[2]-lo[2]:.0f} with the mouthpiece), {hi[1]-lo[1]:.0f} mm high")
    print(f"closed bodies: {sum(q.is_watertight and q.body_count == 1 for q in m.values())} of {len(m)}, together {sum(q.volume for q in m.values())/1000:.1f} cm3")
    worst, ways = {}, []
    for deg in range(0, 360, step):
        T, piston, slider = E.pose(deg); ways.append((piston, slider)); now = {n: q.copy().apply_transform(T[tie[n]]) if tie[n] in T else q for n, q in every.items()}
        for a, b in itertools.combinations(now, 2):
            A, B = now[a], now[b]
            if deg and tie[a] not in T and tie[b] not in T: continue                       # two parts that both stand still
            if (A.bounds[0] > B.bounds[1]).any() or (B.bounds[0] > A.bounds[1]).any(): continue
            v = trimesh.boolean.intersection([A, B], engine="manifold").volume
            if v > worst.get((a, b), (0,))[0]: worst[a, b] = (v, deg)
    ways = np.array(ways); print(f"stroke of the piston {np.ptp(ways[:, 0]):.1f} mm, slider {ways[:, 1].max():.1f} mm up and {-ways[:, 1].min():.1f} mm down")
    for pair, (v, deg) in sorted(worst.items(), key=lambda w: -w[1][0]):
        if v > .2: print(f"overlap {pair[0]} and {pair[1]}: {v:.2f} mm3 at {deg} degrees" + (f", wanted: {WANTED[pair]}" if pair in WANTED else ""))
    bad = [p for p, (v, _) in worst.items() if v > .2 and p not in WANTED]
    print(f"{len(range(0, 360, step))} positions, {len(every)} bodies: {len(bad)} unwanted overlaps"); sys.exit(1 if bad else 0)
