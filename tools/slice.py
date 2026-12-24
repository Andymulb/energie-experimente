"""Slice print-ready STL files headlessly with Bambu Studio (X1 Carbon, 0.4 mm nozzle) and report time and filament.

usage: python3 slice.py OUTDIR PART.stl [...] [--copies N] [--process "0.20mm Standard @BBL X1C"]
                        [--filament "SUNLU PLA+ 2.0 @BBL X1C"] [--set wall_loops=3] ...
All parts go on one plate, arranged by Bambu Studio. Settings come from its own profiles.
Never add --export-3mf: its previews open a window and can wait for an invisible dialog."""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import find_apps

BAMBU = find_apps.bambu()
PROFILES = find_apps.bambu_profiles()
MACHINE = "Bambu Lab X1 Carbon 0.4 nozzle"


def profile(kind, name):
    """A vendor profile with everything it inherits, as one flat dictionary."""
    hits = list((PROFILES / kind).rglob(f"{name}.json"))
    if not hits:
        raise SystemExit(f"no {kind} profile called {name}")
    own = json.loads(hits[0].read_text())
    flat = profile(kind, own["inherits"]) if own.get("inherits") else {}
    for inc in own.get("include") or []:
        flat.update({k: v for k, v in profile(kind, inc).items() if k not in ("name", "inherits", "type")})
    flat.update({k: v for k, v in own.items() if k not in ("inherits", "include")})
    return flat


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("parts", nargs="+")
    ap.add_argument("--copies", type=int, default=1)
    ap.add_argument("--process", default="0.20mm Standard @BBL X1C")
    ap.add_argument("--filament", default="SUNLU PLA+ 2.0 @BBL X1C")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve()
    if out.exists() and any(out.iterdir()) and not (out / "process.json").exists():
        raise SystemExit(f"{out} is not an old slicing folder, choose another one")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    conf = {"machine": profile("machine", MACHINE), "process": profile("process", a.process), "filament": profile("filament", a.filament)}
    for item in a.set:
        key, value = item.split("=", 1)
        target = conf["process"] if key in conf["process"] or key not in conf["filament"] else conf["filament"]
        target[key] = [value] * len(target[key]) if isinstance(target.get(key), list) else value
    for kind, data in conf.items():
        data.update({"type": kind, "from": "system"})
        (out / f"{kind}.json").write_text(json.dumps(data, indent=1))
    parts = [str(pathlib.Path(p).resolve()) for p in a.parts] * a.copies
    cmd = [BAMBU, "--debug", "1", "--datadir", str(out / "data"), "--load-settings", f"{out / 'machine.json'};{out / 'process.json'}",
           "--load-filaments", str(out / "filament.json"), "--curr-bed-type", "Cool Plate", "--arrange", "1", "--slice", "0", "--outputdir", str(out), *parts]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=out)
    (out / "log.txt").write_text(r.stdout + r.stderr)
    if r.returncode:
        raise SystemExit(f"Bambu Studio stopped with {r.returncode}:\n{(r.stdout + r.stderr)[-1500:]}")
    subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("sliceinfo.py")), str(out)])


if __name__ == "__main__":
    main()
