# /// script
# requires-python = "==3.13.*"
# ///
"""Runs all checks one after the other and writes checks/results.txt: a table with expected and measured values, then the full output of every script.
usage: uv run checks/run_all.py        (about 3 minutes, needs SolidCraft and Bambu Studio)"""
import pathlib, re, subprocess, sys, tempfile
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

HERE = pathlib.Path(__file__).resolve().parent; KIT = HERE.parent; TOOLS = KIT.parent/"tools"; full, rows = "", []


def run(title, *command):
    global full
    r = subprocess.run([*find_apps.NICE, *map(str, command)], capture_output=True, text=True); full += f"\n\n==================== {title}\n{r.stdout}{r.stderr[-1500:] if r.returncode else ''}"; print(title, "ended with", r.returncode, flush=True)
    return r.stdout, not r.returncode


def row(expected, measured, ok): rows.append((bool(ok), expected, measured))
def find(pattern, text): return (re.search(pattern, text) or [""])[0]


out, ok = run("motion.py", "uv", "run", "-q", HERE/"motion.py")
row("about 64 x 75 x 154 mm with the mouthpiece", find(r"\d+ mm wide.*", out), "64 mm wide, 60 mm deep (75 with the mouthpiece), 154 mm high" in out)
row("each part one closed body", find(r"\d+ of \d+", out), "14 of 14" in out)
row("stroke 20 mm, slider about 5 mm to each side", find(r"stroke.*", out), "stroke of the piston 20.0 mm" in out)
row("nothing runs into anything else in one full turn, screws, nuts and bearing included", find(r"\d+ positions.*", out), ok)
out, ok = run("airways.py", "uv", "run", "-q", HERE/"airways.py"); row("fresh air above the piston on the way down and below it on the way up, the other side open to the chimney, both closed at the two turning points", find(r"12 angles.*", out), ok)
out, ok = run("thread.py", "uv", "run", "-q", HERE/"thread.py"); row("mouthpiece runs freely in its thread over two turns (under 1 mm3), right-handed", find(r"unscrewed.*", out), ok)
out, ok = run("breath.py", sys.executable, HERE/"breath.py"); row("about 2.7 N on the piston at 50 mbar", find(r"50 mbar.*g,", out).rstrip(","), "2.7 N from above" in out)
# --max-reach 0.9: one corner of each leg, 0.9 mm2 in one layer, hangs out by 0.85 mm where the rounded valve block begins
out, ok = run("printcheck.py", "uv", "run", "-q", "--no-project", TOOLS/"printcheck.py", *sorted((KIT/"stl").glob("*.stl")), "--max-reach", "0.9")
row("no islands, no bridge over 9 mm, no cantilever over 0.9 mm", f"{len(re.findall('^OK', out, re.M))} of {len(re.findall('islands', out))} parts, longest bridge {max(map(float, re.findall(r'longest ([\d.]+)', out)))} mm, longest reach {max(map(float, re.findall(r'reach ([\d.]+)', out)))} mm", ok)
with tempfile.TemporaryDirectory() as tmp: out, ok = run("make_project.py", "uv", "run", "-q", TOOLS/"make_project.py", KIT/"plates.json", pathlib.Path(tmp)/"Dampfmaschine.3mf")
plates = [(float(h), float(g)) for h, g in re.findall(r"plate_\d+: +([\d.]+) h +([\d.]+) g", out)]
if len(plates) == 6:
    hours, grams = (5*sum(p[i] for p in plates[1:5])+plates[5][i] for i in (0, 1))
    row("one engine about 2.25 h and 64 g", f"{plates[0][0]} h and {plates[0][1]:.0f} g", abs(plates[0][0]-2.25) < .1 and abs(plates[0][1]-64) < 2)
    row("20 engines about 43 h and 1.2 kg", f"{hours:.0f} h and {grams:.0f} g (plates 2 to 5 five times, plate 6 once)", abs(hours-43) < 1.5 and abs(grams-1220) < 40)
else: row("six plates", f"{len(plates)} plates", False)
row("no supports", find(r"support \d+%", out), "support 0%" in out and not re.search(r"support [1-9]", out))
good = sum(r[0] for r in rows)
table = "".join(f"{'pass' if ok else 'FAIL'}  expected: {e}\n      measured: {m}\n" for ok, e, m in rows)+f"\n{good} of {len(rows)} checks pass\n"
(HERE/"results.txt").write_text("All values are measured on the CAD model, read from the slicer or calculated.\n\n"+table+full, encoding="utf-8"); print(table); sys.exit(good != len(rows))
