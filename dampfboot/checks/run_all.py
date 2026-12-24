# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "networkx==3.5", "rtree==1.4.1"]
# ///
"""Runs all checks and writes results.txt (about 6 minutes).   usage: uv run checks/run_all.py"""
import pathlib, re, subprocess, sys
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

HERE = pathlib.Path(__file__).resolve().parent; text = "All values are calculated or sliced.\n"


def run(name, *args):
    global text
    r = subprocess.run([*find_apps.NICE, sys.executable, "-B", str(HERE/name), *map(str, args)], capture_output=True, text=True); text += f"\n=== {name} {' '.join(map(str, args))}\n{r.stdout}{r.stderr[-800:] if r.returncode else ''}"; print(r.stdout, r.stderr[-800:] if r.returncode else "", flush=True); return r.stdout


out = run("printing.py"); g = re.search(r"([\d.]+) g ", out).group(1)
out = run("floating.py", g); d, stern = re.search(r"draught ([\d.]+) mm at the light, [\d.]+ at the bow, ([\d.]+) at the stern", out).groups()
run("tube_path.py", stern); run("speed.py", d); run("heat.py", 200)
(HERE/"results.txt").write_text(text)
