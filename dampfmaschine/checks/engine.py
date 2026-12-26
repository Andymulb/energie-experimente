"""The engine for all checks and pictures: names, movement and bought parts. Only numpy is needed, so Blender can use it too.
Frame as in build.py: x to the right, y up, z towards the viewer (wheel side), shaft in the origin. world() turns a point into the frame of the design."""
import json, math, pathlib, subprocess, sys
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
import numpy as np

KIT = pathlib.Path(__file__).resolve().parents[1]
PARTS = ["Zylinder", "Zylinderboden", "Kolben", "Kolbenstange", "Pleuel", "Schwungrad", "Ventilkurbel", "Ventilstange", "Schieber", "Ventildeckel", "Mundstück", "Kamin", "Gestell", "Fuß"]
R, CON, ECC, VROD, VALVE = 10.0, 32.0, 5.0, 36.0, 75.0             # crank, connecting rod, valve crank, valve rod, height of the thread for the mouthpiece
PIN = math.sqrt(VROD**2-ECC**2)                                    # height of the slider's screw with the piston at the top
MOUTH_TURN = 270                                                   # the thread of the mouthpiece fits into the cover when the mouthpiece is turned by this angle (see thread.py)


def world(p): return (p[0], -p[2], p[1])


def placed(folder, parts=PARTS):
    """STL files of the parts as they stand in the design, piston at the top"""
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); script = folder/"export.json"
    script.write_text(json.dumps({"commands": [{"command": "file.export", "params": {"path": str(folder/f"{p}.stl"), "bodies": [p], "chord": .01}} for p in parts]}))
    r = subprocess.run([find_apps.solidcraft(), "run", str(script), "--in", str(KIT/"Dampfmaschine.sc"), "--quiet"], capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"SolidCraft could not export the parts:\n{(r.stdout+r.stderr)[-1500:]}")
    return folder


def turn(degrees, about=(0, 0)):
    """4 x 4 matrix: turn round an axis along z, counterclockwise seen from the wheel side"""
    a = math.radians(degrees); s, k = math.sin(a), math.cos(a); x, y = about
    return np.array([[k, -s, 0, x-k*x+s*y], [s, k, 0, y-s*x-k*y], [0, 0, 1, 0], [0, 0, 0, 1]], float)


def shift(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = (x, y, z); return m


def pose(degrees):
    """matrices of all moving parts, way of the piston and of the slider from the start; 0 = piston at the top"""
    a = math.radians(degrees); s, k = math.sin(a), math.cos(a)
    crank = (-R*s, R*k); piston = crank[1]+math.sqrt(CON**2-crank[0]**2)-(R+CON)
    valve = (ECC*k, ECC*s); slider = valve[1]+math.sqrt(VROD**2-valve[0]**2)-PIN
    rod = math.degrees(math.atan2(crank[0], CON+R+piston-crank[1])); vrod = math.degrees(math.asin(valve[0]/VROD)-math.asin(ECC/VROD))
    m = {"Kolben": shift(y=piston), "Kolbenstange": shift(y=piston), "Schwungrad": turn(degrees), "Ventilkurbel": turn(degrees), "Schieber": shift(y=slider),
         "Pleuel": shift(y=piston) @ turn(rod, (0, R+CON)), "Ventilstange": shift(y=slider) @ turn(vrod, (0, PIN))}
    return m, piston, slider


# Screws M3 with cylinder head: name -> (point under the head, axis and direction of the tip, length, printed part it moves with or None)
SCREWS = {"axle": ((0, 0, -23.6), "+z", 16, "Schwungrad"), "crank pin": ((0, R, 5), "-z", 16, "Schwungrad"), "rod pin": ((0, R+CON, 5), "-z", 8, "Kolbenstange"),
          "valve pin": ((ECC, 0, -29.9), "+z", 8, "Ventilkurbel"), "slider pin": ((0, PIN, -29.9), "+z", 8, "Schieber"), "piston screw": ((8, 84.6, 0), "-x", 16, "Kolben")}
for _i, _s in (("left", -1), ("right", 1)):
    SCREWS |= {f"leg {_i}": ((12*_s, 39, -12), "-z", 8, None), f"foot {_i}": ((24*_s, -27, -12), "-z", 8, None), f"bottom {_i}": ((17.6*_s, 48, 0), "+y", 8, None),
               f"cover {_i} low": ((13.3*_s, 59, -26.9), "+z", 8, None), f"cover {_i} high": ((13.3*_s, 91, -26.9), "+z", 8, None)}
JOINTS = ("crank pin", "rod pin", "valve pin", "slider pin")        # these four stay a quarter turn loose
BEARING = dict(z=(-20, -13), inner=8.0, outer=22.0)                 # bearing 608 round the shaft
NUTS = [(19.8*math.cos(math.radians(60*i+30)), 19.8*math.sin(math.radians(60*i+30)), 60*i) for i in range(6)]       # M8 in the wheel: x, y, angle of a corner
NUT_Z, NUT_ACROSS = (-11.4, -4.9), 12.9
