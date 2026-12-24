# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "pillow==11.3.0", "networkx==3.5", "rtree==1.4.1"]
# ///
"""Runs all checks one after the other and writes checks/results.txt: a table with expected and measured values, then the full output of every script.
usage: uv run checks/run_all.py [--quick]        (about 20 minutes, --quick leaves out the parameter ranges and the comparison of the PLA kits)
The expected values in EXPECT come from the task, from the research and from the present open valve (sizes, volume, times, ratio, free strands). Times, grams, the margin of 0.02 mm and
the hairs, the offset of the window lines and the free lines at the brim were set after the first slicing, as limits that later changes must keep."""
import json, math, os, pathlib, re, subprocess, sys, tempfile, time

import numpy as np, trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; KIT = HERE.parent
REPO = next(p for p in (KIT.parent, KIT.parent) if (p/"tools/printcheck.py").exists())
sys.path.insert(0, str(HERE))
import gcode as G

EXPECT = {
    "size": "240 x 46 x 31 mm, fits the 254 mm of the bed", "closed": "each part one closed body", "islands": "none, no bridge over 9 mm, no cantilever over 0.8 mm",
    "same": "ten loops in the channel", "mirror": "LEICHT reads the right way round from the window (L on the left)",
    "volume": "about 20 ml to the line, both cups", "easy": "4 to 5 s", "hard": "about 8 s", "ratio": "1.7 to 1.9", "start": "1.5 s or more from the brim to the line",
    "leak": "no way out for water with the lines as sliced", "margin": "still none with lines 0.02 mm narrower (5 % less flow)", "ridge": "strands under the channel roof free over 5 mm at most, half of them 1.1 mm or less", "cupridge": "strands under the ridge of the cups free over 3 mm",
    "hairs": "no move over the open channel without retraction", "time": "Fensterprobe about 1 h, Teslaventil about 4 h", "gram": "15 g and 60 g", "brim": "no outer line in the first three layers free over 0.8 mm or more (edge of the brims)", "slits": "lines of neighbouring window layers in the valve offset by 0.1 mm or more, no slit through two layers with lines 0.06 mm narrower",
    "jug": "300 ml in the jug are enough for 7 runs, poured at 12 ml/s or faster", "dry": "no puddle left with LEICHT on top", "params": "all ranges rebuild",}


def script(name, *args):
    t = time.time(); r = subprocess.run([*find_apps.NICE, "uv", "run", "-q", str(HERE/name), *map(str, args)], capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    print(f"{name}: {time.time()-t:.0f} s", flush=True); return r.stdout+(r.stderr[-1500:] if r.returncode else "")


def level(path, z):
    m = trimesh.load(path); m.merge_vertices(); s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]); acc = Polygon()
    for p in s.discrete: acc = acc.symmetric_difference(Polygon(p[:, :2]).buffer(0))
    return acc


def pattern(solid):
    """the channel between y = -70 and 70, shifted so that the middle of its ten islands lies at 0, 0 (the export moves the parts by up to 0.1 mm)"""
    from shapely.affinity import translate
    from shapely.geometry import box, MultiPolygon
    whole = box(-12, -90, 12, 90).difference(solid); isles = MultiPolygon([Polygon(r) for g in getattr(whole, "geoms", [whole]) for r in g.interiors if Polygon(r).area < 60]); c = isles.centroid
    return len(isles.geoms), translate(whole, -c.x, -c.y).intersection(box(-12, -70, 12, 70))


def main():
    quick, rows, log = "--quick" in sys.argv, [], []; add = lambda key, got, ok: rows.append((key, got, ok)); STL = KIT/"stl"
    m = {n: trimesh.load(STL/f"{n}.stl") for n in ("Teslaventil", "Fensterprobe")}; e = m["Teslaventil"].extents
    add("size", " x ".join(f"{v:.1f}" for v in (e[1], e[0], e[2]))+" mm", e[1] < 254)
    out = subprocess.run([*find_apps.NICE, "uv", "run", "-q", str(REPO/"tools/printcheck.py"), "--max-bridge", "9", *[str(STL/f"{n}.stl") for n in m]], capture_output=True, text=True).stdout; log.append(("printcheck.py", out))
    add("closed", f"{out.count('watertight True, bodies 1,')} of 2", out.count("watertight True, bodies 1,") == 2); add("islands", re.sub(r".*\| ", "", out.strip().split("\n")[0])+" / "+re.sub(r".*\| ", "", out.strip().split("\n")[-1]), out.count("OK  ") == 2)
    n, _ = pattern(level(STL/"Teslaventil.stl", 2.0)); add("same", f"{n} loops", n == 10)
    from shapely.geometry import box
    word = box(-21, 100, 21, 107).difference(level(STL/"Teslaventil.stl", 0.2)); letters = [g for g in word.geoms if g.area > 2]; x = [g.bounds for g in letters]; first, last = letters[int(np.argmax([b[2] for b in x]))], letters[int(np.argmin([b[0] for b in x]))]
    up = lambda g, x0, x1: g.intersection(box(x0, 90, x1, 120)).area/abs(x1-x0)/(g.bounds[3]-g.bounds[1]); l_, t_ = up(first, first.bounds[2]-0.8, first.bounds[2]-0.2), up(last, last.bounds[0]+0.2, last.bounds[0]+0.8)
    add("mirror", f"left letter: upright stroke at its left edge ({100*l_:.0f} % of the height), right letter: only the bar of the T ({100*t_:.0f} %)", l_ > 0.9 and t_ < 0.35)
    out = script("valve.py"); log.append(("valve.py", out)); ml = [float(v) for v in re.findall(r"\) ([\d.]+) ml, to the brim", out)]; d = [[float(v) for v in q] for q in re.findall(r"as drawn.*easy +([\d.]+) s, hard +([\d.]+) s, ratio ([\d.]+); brim to line ([\d.]+) s", out)]; d = np.array(d)
    span = lambda i: f"{d[:, i].min():.1f} to {d[:, i].max():.1f} s"
    add("volume", " and ".join(f"{v:.1f} ml" for v in ml), min(ml) > 19); add("easy", span(0), 4 <= d[:, 0].min() and d[:, 0].max() <= 5); add("hard", span(1), 7.3 <= d[:, 1].min() and d[:, 1].max() <= 8.7); add("ratio", f"{d[:, 2].min():.2f} to {d[:, 2].max():.2f}", 1.7 <= d[:, 2].min() and d[:, 2].max() <= 1.9); add("start", span(3)+" the easy way", d[:, 3].min() >= 1.5)
    with tempfile.TemporaryDirectory() as t:
        G.slice_project(KIT/"Teslaventil.3mf", pathlib.Path(t)/"g"); info = subprocess.run([sys.executable, str(KIT.parent/"tools/sliceinfo.py"), str(pathlib.Path(t)/"g")], capture_output=True, text=True).stdout; log.append(("slicing Teslaventil.3mf with Bambu Studio", info))
        use = script("use.py", pathlib.Path(t)/"g"); log.append(("use.py", use)); out = script("tight.py", pathlib.Path(t)/"g"); log.append(("tight.py", out))
    hg = [tuple(map(float, q)) for q in re.findall(r"plate_\d: +([\d.]+) h +([\d.]+) g", info)]; add("time", " and ".join(f"{h:.2f} h" for h, _ in hg), hg[0][0] < 1.3 and hg[1][0] < 4.5); add("gram", " and ".join(f"{g:.0f} g" for _, g in hg), hg[1][1] < 65)
    w = [[float(v) for v in re.findall(r"lines ([\d.]+) mm narrower than sliced: no way out", p)] for p in out.split("\n== ")[1:]]; add("leak", "none" if all(0.0 in v for v in w) else "LEAK", all(0.0 in v for v in w)); add("margin", "tight up to "+" and ".join(f"{max(v, default=-1):.2f} mm" for v in w)+" narrower", all(0.02 in v for v in w))
    r = [[float(v) for v in q] for q in re.findall(r"z +4\.6 Sparse infill +\d+ +([\d.]+) +([\d.]+) +([\d.]+) mm", out)]; add("ridge", f"longest {max(q[2] for q in r)} mm, median {max(q[0] for q in r)} mm", max(q[2] for q in r) <= 5 and max(q[0] for q in r) <= 1.1)
    r = [float(v) for v in re.findall(r"z (?:19\.2|29\.2) Sparse infill +\d+ +[\d.]+ +[\d.]+ +([\d.]+) mm", out)]; add("cupridge", f"longest {max(r)} mm", max(r) <= 3); h = re.findall(r"hairs\): (\d+) mm without retraction, (\d+) mm with", out); add("hairs", "; ".join(f"{a} mm without, {b} mm with retraction" for a, b in h), all(a == "0" for a, _ in h))
    free = re.findall(r"z +0\.[246] (?:Outer|Overhang) wall.*", out); add("brim", "none" if not free else "; ".join(free), not free)
    own = use.split(" Teslaventil\n")[1]; q = [float(v) for p in re.findall(r"4-5: ([\d., ]+) mm", own) for v in p.split(", ")]; two = float(re.search(r"5 layers: [\d.]+, ([\d.]+)", own)[1]); add("slits", f"offset {min(q):.2f} to {max(q):.2f} mm, {two:.3f} % open through two layers", min(q) >= 0.1 and two == 0)
    q = {int(a): int(b) for a, b in re.findall(r"poured at +(\d+) ml/s.* (\d+) ml for the series", dict(log)["valve.py"])}; add("jug", ", ".join(f"{b} ml at {a} ml/s" for a, b in q.items()), q[12] <= 300 and q[20] <= 300)
    q = [float(v) for v in re.findall(r"on top: ([\d.]+) ml", use)]; add("dry", f"{q[0]:.2f} ml with LEICHT on top, {q[1]:.2f} ml with SCHWER on top", q[0] == 0)
    if not quick:
        out = script("params.py"); log.append(("params.py", out)); add("params", out.strip().split("\n")[-1], "all rebuilt" in out)
    text = "All values are measured on the CAD model, read from the sliced file or calculated.\n\n"+"\n".join(f"{'pass' if ok else 'FAIL'}  expected: {EXPECT[k]}\n      measured: {got}" for k, got, ok in rows)
    text += f"\n\n{sum(ok for *_, ok in rows)} of {len(rows)} checks pass\n"; (HERE/"results.txt").write_text(text+"".join(f"\n\n{'='*20} {n}\n{o.rstrip()}\n" for n, o in log)); print(text)


main()
