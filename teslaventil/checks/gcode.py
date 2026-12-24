"""Shared by the checks: slices the print project as it is and reads the printed lines of a plate in the frame of the STL file."""
import json, math, pathlib, re, shutil, subprocess, sys, tempfile
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

KIT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT.parent/"tools"))
import slice as slicer

AREA = math.pi*(1.75/2)**2
NUM = re.compile(r"([XYZEIJ])(-?\d*\.?\d+)")


def slice_project(project, out):
    """G-code of all plates of a .3mf, sliced from the command line exactly as stored (never with --export-3mf)"""
    out = pathlib.Path(out); shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
    r = subprocess.run([*find_apps.NICE, slicer.BAMBU, "--debug", "1", "--datadir", tempfile.mkdtemp(), "--outputdir", str(out), "--slice", "0", str(project)], capture_output=True, text=True, cwd=out)
    if r.returncode: raise SystemExit((r.stdout+r.stderr)[-1500:])
    return out


def read(gcode):
    """[(layer, feature, start, end, width, z, speed)] of all printed lines in bed coordinates, and the travel moves [(layer, start, end, retracted)]"""
    lines, travel, tops, feat, x, y, h, started, back, speed = [], [], [], "", 0.0, 0.0, 0.2, False, False, 0.0
    for row in open(gcode, errors="ignore"):
        if row[0] == ";":
            if row.startswith("; CHANGE_LAYER"): started = True
            elif row.startswith("; Z_HEIGHT:"): tops.append(float(row.split(":")[1]))
            elif row.startswith("; LAYER_HEIGHT:"): h = float(row.split(":")[1])
            elif row.startswith("; FEATURE:"): feat = row[10:].strip()
            continue
        if not started or row[:2] not in ("G0", "G1", "G2", "G3"): continue
        f = re.search(r"F(\d+\.?\d*)", row); speed = float(f[1])/60 if f else speed
        d = {k: float(v) for k, v in NUM.findall(row.split(";")[0][2:])}; nx, ny, e = d.get("X", x), d.get("Y", y), d.get("E", 0.0)
        if (nx, ny) != (x, y):
            if e > 0:
                if row[:2] in ("G2", "G3"):
                    cx, cy = x+d.get("I", 0), y+d.get("J", 0); r, a0, a1 = math.hypot(x-cx, y-cy), math.atan2(y-cy, x-cx), math.atan2(ny-cy, nx-cx)
                    da = (a1-a0) % (2*math.pi) if row[:2] == "G3" else -((a0-a1) % (2*math.pi)); k = max(1, int(abs(da)*r/0.3)); length = abs(da)*r
                    pts = [(cx+r*math.cos(a0+da*i/k), cy+r*math.sin(a0+da*i/k)) for i in range(k+1)]
                else: pts, length = [(x, y), (nx, ny)], math.hypot(nx-x, ny-y)
                w = e*AREA/length/h+h*(1-math.pi/4)                      # width of a strand with round sides, as the slicer counts it
                if feat != "Custom": lines += [(len(tops)-1, feat, a, b, w, tops[-1], speed) for a, b in zip(pts, pts[1:])]
                back = False
            else: travel.append((len(tops)-1, (x, y), (nx, ny), back))
        elif e < 0: back = True
        elif e > 0: back = False
        x, y = nx, ny
    return lines, travel, tops


def plate(spec, index):
    """(part, degrees, x, y) of the only part on plate index (from 0)"""
    key, deg, x, y = spec["plates"][index]["at"][0]; return spec["parts"][key], deg, x, y


def to_part(mesh, deg, x, y):
    """function from bed coordinates to the frame of the STL file, for a part placed by the centre of its outline"""
    v = mesh.vertices; c, s = round(math.cos(math.radians(deg)), 9), round(math.sin(math.radians(deg)), 9)
    bx, by = v[:, 0]*c-v[:, 1]*s, v[:, 0]*s+v[:, 1]*c; ox, oy = x-(bx.min()+bx.max())/2, y-(by.min()+by.max())/2
    nx, ny = map(float, slicer.profile("machine", slicer.MACHINE)["extruder_offset"][0].split("x")); ox, oy = ox-nx, oy-ny        # the nozzle sits 2 mm behind the zero of the X1C
    return lambda q: ((q[0]-ox)*c+(q[1]-oy)*s, -(q[0]-ox)*s+(q[1]-oy)*c)


SPEC = json.loads((KIT/"plates.json").read_text())
