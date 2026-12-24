"""Slices the print project ../../Wasserkraftwerk.3mf and every part alone with Bambu Studio: time, filament, support.
The settings of every part come from ../../plates.json, the same file the project was made from.
usage: slices.py OUTDIR [--tools DIR]      G-code: OUTDIR/plate_2/plate_1.gcode for plate 2 and so on, OUTDIR/<part>/plate_1.gcode for a part alone"""
import json
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

KIT = pathlib.Path(__file__).resolve().parents[2]
ARGS = sys.argv[1:]
TOOLS = pathlib.Path(ARGS[ARGS.index("--tools") + 1] if "--tools" in ARGS else KIT.parent / "tools").resolve()
OUT = pathlib.Path(ARGS[0]).resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(TOOLS))
import slice as slicer  # noqa: E402

SPEC = json.loads((KIT / "plates.json").read_text())
SETTINGS = {p["name"]: p.get("settings", {}) for p in SPEC["parts"].values()}
SETTINGS["Generatorlager 130"] = SETTINGS["Generatorlager RF-300"]  # on no plate, only for owners of a 130 motor
STL = {f.stem: f for folder in ("pruefstand", "wasserrad") for f in (KIT / folder / "stl").glob("*.stl")}


def rows(folder):
    """(hours, grams, support share) of every plate in an output folder"""
    text = subprocess.run([sys.executable, str(TOOLS / "sliceinfo.py"), str(folder)], capture_output=True, text=True).stdout
    words = [line.split() for line in text.splitlines() if line.strip().startswith("plate_")]
    return [(float(w[1]), float(w[3]), w[w.index("support") + 1]) for w in words]


def project():
    folder = OUT / "project"
    folder.mkdir()
    r = subprocess.run([slicer.BAMBU, "--debug", "1", "--datadir", str(folder / "data"), "--outputdir", str(folder), "--slice", "0", str(KIT / "Wasserkraftwerk.3mf")],
                       capture_output=True, text=True, cwd=folder)
    if r.returncode:
        raise SystemExit(f"Bambu Studio refused the project ({r.returncode}):\n{(r.stdout + r.stderr)[-900:]}")
    result = rows(folder)
    for i, plate in enumerate(SPEC["plates"], 1):
        target = OUT / f"plate_{plate['name'].split()[0]}"
        target.mkdir()
        (folder / f"plate_{i}.gcode").rename(target / "plate_1.gcode")
    return result


def alone(name):
    options = [x for k, v in SETTINGS[name].items() for x in ("--set", f"{k}={v}")]
    r = subprocess.run([sys.executable, str(TOOLS / "slice.py"), str(OUT / name), str(STL[name]), *options], capture_output=True, text=True)
    return rows(OUT / name)[0] if not r.returncode else (r.stdout + r.stderr)[-600:]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if any(OUT.iterdir()):
        raise SystemExit(f"{OUT} is not empty")
    if set(SETTINGS) != set(STL):
        raise SystemExit(f"plates.json and the stl folders do not match: {set(SETTINGS) ^ set(STL)}")
    failed = 0
    plates = project()
    for plate, (hours, grams, support) in zip(SPEC["plates"], plates, strict=True):
        failed += support != "0%"
        print(f"{'ok  ' if support == '0%' else 'FAIL'} plate {plate['name']:42} {hours:5.2f} h {grams:6.1f} g, support {support}")
    print(f"     plates 1 to 3 together {sum(p[0] for p in plates[:3]):.1f} h, {sum(p[1] for p in plates[:3]):.0f} g")
    with ThreadPoolExecutor(4) as pool:
        singles = dict(zip(sorted(STL), pool.map(alone, sorted(STL))))
    for name, r in singles.items():
        if isinstance(r, str):
            failed += 1
            print("FAIL", name, r)
            continue
        failed += r[2] != "0%"
        print(f"{'ok  ' if r[2] == '0%' else 'FAIL'} {name:24} {r[0]:5.2f} h {r[1]:6.1f} g, support {r[2]} | " + (", ".join(f"{k}={v}" for k, v in SETTINGS[name].items()) or "nothing changed"))
    print("failed:", failed)
    sys.exit(failed > 0)


if __name__ == "__main__":
    main()
