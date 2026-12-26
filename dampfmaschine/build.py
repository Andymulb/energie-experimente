#!/usr/bin/env python3
# /// script
# requires-python = "==3.13.*"
# dependencies = ["shapely==2.1.2"]
# ///
"""Builds the steam engine that runs on breath natively in SolidCraft (headless, nothing imported).
usage: uv run build.py [output folder] [--no-export]        (default folder: next to this script)
writes Dampfmaschine.sc (all parts in place, piston at the top, second piston beside it) and stl/ and step/ of every part.
Pictures come from checks/pictures.py, the print project from ../tools/update.py.

Drawing frame of this script: x to the right, y up (axis of the cylinder), z towards the viewer (axis of the shaft), shaft in the origin.
Frame of the design and of all files: X = x, Y = -z, Z = y. The wheel is in front, the mouthpiece at the back."""
import json, math, pathlib, subprocess, sys
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

SC = find_apps.solidcraft()
HERE = pathlib.Path(__file__).resolve().parent

C = 75.0                       # height of the air valve's centre above the shaft
BACK = -24.3                   # back face of the cylinder block, the cover seals on it
R, ECC = 10.0, 5.0             # radius of the crank (half the stroke) and of the valve crank
CON, VROD = 32.0, 36.0         # length of the connecting rod and of the valve rod, hole to hole
TAP, FREE = 2.7, 3.3           # hole in which an M3 screw cuts its own thread, hole in which it is loose
SPARE = 60.0                   # the second piston stands this far to the right of the engine

PARAMS = {
    "1 Fits": [
        ("bore", "26 mm", "Bore of the cylinder. 25.9 to 26.2"),
        ("piston_d", "25.9 mm", "Piston. It must drop to the closed end of the empty cylinder by its own weight. 25.7 to 25.95"),
        ("piston2_d", "25.8 mm", "Second piston for a cylinder that came out tight. 25.6 to 25.9"),
        ("shaft_d", "7.95 mm", "Shaft of the flywheel in the 608 bearing (8 mm). 7.85 to 8"),
        ("bearing_d", "22.1 mm", "Seat of the 608 bearing (22 mm). 22 to 22.3"),
        ("gland_d", "6.2 mm", "Hole that guides the piston rod (6 mm). 6.1 to 6.4"),
    ],
    "2 Helper, do not edit": [("k1", "1", "always 1: ties fixed sizes to the sketches", "")],
}
WHITE, YELLOW, VIOLET, TEAL, GRAPHITE, GREEN = "#D6DADD", "#F5B92E", "#8A7BD0", "#1FA79B", "#46525F", "#6DBB63"      # the colours of the film


# ================================================================ small helpers around the command script (the same idea as in dampfboot/build.py)
def c(command, **params):
    return {"command": command, "params": params}


def mm(v):
    """a fixed size in a sketch; the helper parameter k1 (= 1) ties it to the design, so that the sketch is fully constrained"""
    return f"{v:g} mm*k1"


def parameters(table):
    """table: {group: [(name, expression, comment[, unit])]}; the parameters of the first group become favourites"""
    out = []
    for gid, (group, rows) in enumerate(table.items(), 1):
        out.append(c("parameters.group.create", name=group))
        for name, expression, comment, *unit in rows:
            out += [c("parameters.add", name=name, expression=expression, comment=comment, **({"unit": unit[0]} if unit else {})), c("parameters.group.assign", name=name, group=gid)]
            if gid == 1: out.append(c("parameters.favorite", name=name))
    return out


class Part:
    """collects the commands of one body, all sizes in the drawing frame; the first shape makes the body, the next ones join it or cut it"""
    count = 0

    def __init__(self, body, colour):
        self.body, self.colour, self.cmds, self.made = body, colour, [], False

    def _op(self, op, label):
        Part.count += 1
        name = f"{self.body}: {label} {Part.count}"
        if self.made: return dict(name=name, operation=op, targets=[self.body])
        self.made = True; return dict(name=name, operation="new", body_name=self.body)

    def _plane(self, axis, span):
        a, b = span
        return {"z": dict(origin=[0, -a, 0], x_dir=[1, 0, 0], y_dir=[0, 0, 1]), "y": dict(origin=[0, 0, b], x_dir=[1, 0, 0], y_dir=[0, -1, 0]), "x": dict(origin=[b, 0, 0], x_dir=[0, -1, 0], y_dir=[0, 0, 1])}[axis]

    def box(self, x, y, z, op="join", label="box"):
        self.cmds.append(c("solid.box", length=x[1]-x[0], width=z[1]-z[0], height=y[1]-y[0], corner=[x[0], -z[1], y[0]], **self._op(op, label))); return self

    def cyl(self, axis, at, span, d, op="join", label="cylinder"):
        """axis 'x', 'y' or 'z'; at = the two other coordinates in the order x, y, z; span = (from, to) along the axis; d = number or expression"""
        a, b = span
        base, direction = {"x": ([a, -at[1], at[0]], "X"), "y": ([at[0], -at[1], a], "Z"), "z": ([at[0], -b, at[1]], "Y")}[axis]
        self.cmds.append(c("solid.cylinder", diameter=d, height=b-a, base=base, axis=direction, **self._op(op, label))); return self

    def prism(self, axis, points, span, op="join", label="profile"):
        """polygon with an extent along the axis: 'z' takes (x, y) points, 'y' takes (x, z), 'x' takes (z, y)"""
        kw = self._op(op, label); sk = kw["name"]+" sketch"
        self.cmds += [c("sketch.create", plane=self._plane(axis, span), name=sk), c("sketch.line", points=[[mm(p), mm(q)] for p, q in points], closed=True), c("sketch.solve"), c("sketch.finish"),
                      c("solid.extrude", distance=span[1]-span[0], **kw)]
        return self

    def shape(self, axis, outline, span, op="join", label="outline"):
        """any flat outline from shapely, holes included, with an extent along the axis: 'z' takes (x, y), 'y' takes (x, z)"""
        for g in getattr(outline, "geoms", [outline]):
            kw = self._op(op, label); sk = kw["name"]+" sketch"; self.cmds.append(c("sketch.create", plane=self._plane(axis, span), name=sk))
            for ring in (g.exterior, *g.interiors):
                self.cmds.append(c("sketch.line", points=[[round(u, 4), round(v, 4)] for u, v in list(ring.simplify(.004).coords)[:-1]], closed=True))
            self.cmds += [c("sketch.finish"), c("solid.extrude", distance=span[1]-span[0], **kw)]
        return self

    def turned(self, axis, at, points, op="join", label="turned"):
        """points (radius, position along the axis) turned round the axis 'y' (at = x, z) or 'z' (at = x, y)"""
        kw = self._op(op, label); sk = kw["name"]+" sketch"
        origin, y_dir, along = ([at[0], -at[1], 0], [0, 0, 1], [0, 0, 1]) if axis == "y" else ([at[0], 0, at[1]], [0, -1, 0], [0, 1, 0])
        self.cmds += [c("sketch.create", plane=dict(origin=origin, x_dir=[1, 0, 0], y_dir=y_dir), name=sk), c("sketch.line", points=[[round(u, 4), round(v, 4)] for u, v in points], closed=True),
                      c("sketch.finish"), c("solid.revolve", axis=dict(origin=origin, dir=along), **kw)]
        return self

    def thread(self, point, start, clearance=.2):
        """M14 x 3 with wide flanks of 90 degrees: prints without supports and is easy for children; point = on the round face, start = on the axis where the thread begins"""
        Part.count += 1; world = lambda p: [p[0], -p[2], p[1]]
        self.cmds.append(c("solid.thread", faces=[dict(body=self.body, point=world(point))], designation="Custom 14x3x90", series="custom", modeled=True, clearance=clearance, **{"from": world(start)}, name=f"{self.body}: thread {Part.count}"))
        return self

    def fillet(self, points, r, label="round"):
        Part.count += 1
        self.cmds.append(c("solid.fillet", edges=[[x, -z, y] for x, y, z in points], radius=r, body=self.body, name=f"{self.body}: {label} {Part.count}")); return self

    def done(self, face):
        """face = a point on the side that lies on the print bed"""
        return self.cmds+[c("appearance.assign", bodies=[self.body], color=self.colour), c("body.print_face", body=self.body, point=[face[0], -face[2], face[1]])]


def disc(x, y, r): return Point(x, y).buffer(r, quad_segs=24)
def soft(g, r): return g.buffer(-r, quad_segs=10).buffer(2*r, quad_segs=10).buffer(-r, quad_segs=10)       # round all corners
def fill(g, r): return g.buffer(r, quad_segs=10).buffer(-r, quad_segs=10)                                 # round inside corners only
def hexagon(x, y, across, turn=0): return Polygon([(x+across/math.sqrt(3)*math.cos(math.radians(60*i+turn)), y+across/math.sqrt(3)*math.sin(math.radians(60*i+turn))) for i in range(6)])


# ================================================================ cylinder and air valve
def cylinder():
    """cylinder, closed top, seat of the slider, air ways and legs in one piece; printed standing on its closed top"""
    p = Part("Zylinder", WHITE).cyl("y", (0, 0), (50.5, 97.5), 30.4)
    p.shape("y", box(-16, BACK, 16, -8).buffer(-2.5).buffer(2.5), (50.5, 97.5), label="valve block").cyl("y", (0, 0), (94.5, 97.5), 34, label="top band")
    for s in (-1, 1):
        p.prism("z", [(s*12, 69), (s*21.8, 59.2), (s*21.8, 50.5), (s*12, 50.5)], (-4.5, 4.5), label="ear")
        p.box(sorted((s*8, s*16)), (34, 50.5), (BACK, -16.1), label="leg")
    p.fillet([(s*21.8, 54.8, t*4.5) for s in (-1, 1) for t in (-1, 1)], 4)
    p.cyl("y", (0, 0), (50.4, 95.5), "bore", "cut", "bore")
    for lo, hi, a, b in ((92, 95.5, C+8.3, 95.5), (54.5, 58, 54.5, C-8.3)):                         # slot into the bore, way behind the wall, port under the slider
        port = (C+8.3, C+12.8) if lo > C else (C-12.8, C-8.3)
        p.box((-3.25, 3.25), (lo, hi), (-18.7, -12), "cut", "slot").box((-3.25, 3.25), (a, b), (-18.7, -15.2), "cut", "air way").box((-3.25, 3.25), port, (-21.1, -15.2), "cut", "port")
    p.box((-5.15, 5.15), (C-20, C+20), (BACK-.1, -21), "cut", "slider bed").box((-2.7, 2.7), (50.4, C-19.9), (BACK-.1, -21), "cut", "slider way out")
    p.prism("z", [(-5.15, C-19.9), (-5.15, C-20), (-2.7, C-22.45), (2.7, C-22.45), (5.15, C-20), (5.15, C-19.9)], (BACK-.1, -21), "cut", "slope to the slider way")
    p.box((6.6, 10.6), (C-14, 98), (-21.5, -15.6), "cut", "exhaust")                                  # pockets with a slope of 45 degrees: no support needed
    for pts in ([(5, C-20), (10.6, C-14.4), (10.6, C-13.9), (5, C-13.9)], [(5, C+13.6), (10.6, C+19.2), (5, C+19.2)]): p.prism("z", pts, (BACK-.1, -15.6), "cut", "exhaust pocket")
    p.cyl("y", (9.5, -18), (94.5, 98), 9.2, "cut", "chimney seat").turned("y", (9.5, -18), [(0, 94.6), (4, 94.6), (4, 94.5), (1.1, 91.6), (0, 91.6)], "cut", "slope above the chimney seat")
    p.prism("x", [(BACK-.1, 96.9), (BACK-.1, 97.6), (BACK+.6, 97.6)], (-17, 17), "cut", "bevel, keeps the first layer off the sealing face")
    for s in (-1, 1):
        p.cyl("y", (s*17.6, 0), (50.4, 59), TAP, "cut", "screw").cyl("z", (s*12, 39), (-22, -16), TAP, "cut", "leg screw")
        for y in (C-16, C+16): p.cyl("z", (s*13.3, y), (BACK-.1, -16.2), TAP, "cut", "cover screw")
    return p.done((0, 97.5, 0))


def bottom():
    """closes the cylinder and guides the piston rod"""
    outline = unary_union([disc(0, 0, 15.5), disc(17.6, 0, 4.2), disc(-17.6, 0, 4.2), box(-17.6, -4.2, 17.6, 4.2)])
    p = Part("Zylinderboden", WHITE).shape("y", fill(outline, 4), (48, 50.5)).cyl("y", (0, 0), (50.5, 54.3), "bore-0.2 mm", label="spigot").turned("y", (0, 0), [(6, 51.5), (11, 51.5), (11, 54.4), (6, 54.4)], "cut", "hollow")
    p.cyl("y", (0, 0), (47.9, 54.4), "gland_d", "cut", "rod hole")
    for z0, z1 in ((2.5, 4), (-4, -2.5)): p.box((-4, 4), (48, 54.3), (z0, z1), label="flat side")
    for s in (-1, 1): p.cyl("y", (s*17.6, 0), (47.9, 50.6), FREE, "cut", "screw")
    return p.done((0, 48, 10))


def slider():
    """flat plate with a window: fresh air goes in through the middle, used air leaves round both ends"""
    dy = math.sqrt(VROD**2-ECC**2)-VROD
    g = unary_union([box(-5, C-13.1, 5, C+13.1).difference(box(-3.6, C-8, 3.6, C+8)), box(-2.5, VROD, 2.5, C-13), disc(0, VROD, 4.5)])
    p = Part("Schieber", VIOLET).shape("z", translate(fill(g, .3), 0, dy), (-24.25, -21.05)).cyl("z", (0, VROD+dy), (-25.25, -24.25), 9, label="eye").cyl("z", (0, VROD+dy), (-25.3, -21), TAP, "cut", "pin")
    return p.done((0, 50, -21.05))


def cover():
    """flat sealing face on the print bed, round boss with the thread for the mouthpiece"""
    p = Part("Ventildeckel", WHITE).shape("z", box(-16, 50.5, 16, 97.5).buffer(-2.5).buffer(2.5), (-26.9, BACK)).cyl("z", (0, C), (-35, -26.9), 19.6, label="boss")
    p.cyl("z", (0, C), (-35.1, -27.1), 14, "cut", "thread hole").cyl("z", (0, C), (-27.2, -24.2), 6, "cut", "air in")
    for s in (-1, 1):
        for y in (C-16, C+16): p.cyl("z", (s*13.3, y), (-27, -24.2), FREE, "cut", "screw")
    return p.thread((7, C, -31), (0, C, -35)).done((0, 95, BACK))


def mouthpiece():
    """printed standing on the end for the lips"""
    lips = [(8.75, -36.6), (7.9, -37.9), (6.9, -39.4), (6.2, -41.2), (5.7, -44), (5.5, -51), (5.7, -52.6), (6.4, -54), (6.4, -55.6), (5.6, -57)]
    p = Part("Mundstück", GREEN).turned("z", (0, C), [(0, -28), (6.2, -28), (7, -28.8), (7, -35.1), (8.75, -35.1), *lips, (0, -57)]).cyl("z", (0, C), (-57.1, -27.9), 5.4, "cut", "bore")
    return p.thread((7, C, -31), (0, C, -28)).done((0, C+4, -57))


def chimney():
    """way out for the used air"""
    outline = [(0, 94.6), (4.5, 94.6), (4.5, 97.5), (5.4, 98.4), (5.4, 99.6), (4.4, 101), (4.1, 112), (5.6, 114.5), (5.6, 116), (4.9, 117.5), (0, 117.5)]
    return Part("Kamin", GRAPHITE).turned("y", (9.5, -18), outline).cyl("y", (9.5, -18), (94.5, 117.6), 6.4, "cut", "flue").done((9.5+4, 94.6, -18))


# ================================================================ piston, rods, wheel
def piston(name, d, x=0.0):
    p = Part(name, YELLOW).cyl("y", (x, 0), (78, 92), d)
    p.shape("y", translate(disc(0, 0, 3.075).intersection(box(-4, -2.475, 4, 2.475)), x), (77.9, 88.2), "cut", "rod hole")
    p.cyl("x", (84.6, 0), (x+3, x+14), FREE, "cut", "screw").cyl("x", (84.6, 0), (x+8, x+14), 6.2, "cut", "screw head").cyl("x", (84.6, 0), (x-9.5, x), TAP, "cut", "screw thread")
    return p.done((x+8, 92, 5))


def rod():
    """printed lying on its flat side, so that it is strong along its length"""
    p = Part("Kolbenstange", YELLOW).shape("y", disc(0, 0, 3).intersection(box(-4, -2.4, 4, 2.4)), (47.2, 88))
    p.shape("z", fill(unary_union([disc(0, 42, 4.5), box(-3, 42, 3, 48)]), 2), (-2.4, 1), label="eye").cyl("z", (0, 42), (-2.5, 1.1), TAP, "cut", "pin").cyl("x", (84.6, 0), (-4, 4), 3.1, "cut", "screw")
    return p.done((0, 60, -2.4))


def conrod():
    g = fill(unary_union([disc(0, R+CON, 4.5), disc(0, R, 5.5), Polygon([(-3.6, R), (3.6, R), (2.6, R+CON), (-2.6, R+CON)])]), 6)
    p = Part("Pleuel", YELLOW).shape("z", g, (.2, 5)).cyl("z", (0, R), (-3.4, .2), 9, label="spacer").cyl("z", (0, R+CON), (.1, 1.2), 10.4, "cut", "room for the eye of the piston rod")
    return p.cyl("z", (0, R), (-3.5, 5.1), 3.25, "cut", "crank pin").cyl("z", (0, R+CON), (0, 5.1), 3.25, "cut", "rod pin").done((0, 25, 5))


def wheel():
    """flywheel and shaft in one piece; six M8 nuts make it heavy"""
    nuts = [(19.8*math.cos(math.radians(60*i+30)), 19.8*math.sin(math.radians(60*i+30))) for i in range(6)]
    g = fill(unary_union([disc(0, 0, 30).difference(disc(0, 0, 26.8)), disc(0, 0, 13.6), *(disc(x, y, 9) for x, y in nuts)]), .8)
    p = Part("Schwungrad", TEAL).shape("z", g, (-11.6, -3.6)).cyl("z", (0, 0), (-13, -11.6), 11, label="shoulder").cyl("z", (0, 0), (-22.1, -13), "shaft_d", label="shaft")
    p.box((2.9, 6), (-5, 5), (-22.2, -20), "cut", "flat side of the shaft").cyl("z", (0, 0), (-22.2, -6.4), TAP, "cut", "axle screw").cyl("z", (0, R), (-11.7, -3.5), TAP, "cut", "crank pin")
    for x, y in nuts: p.shape("z", hexagon(x, y, 13, 30+math.degrees(math.atan2(y, x))), (-11.7, -4.8), "cut", "M8 nut").cyl("z", (x, y), (-4.9, -3.5), 9.5, "cut", "window")
    return p.done((0, 28.5, -3.6))


def crank():
    """moves the slider; the flat side of the shaft holds it a quarter turn behind the crank: this slider lets fresh air in through its middle, so it has to follow the piston"""
    p = Part("Ventilkurbel", VIOLET).cyl("z", (0, 0), (-26.7, -20.4), 19).cyl("z", (0, 0), (-20.4, -20), 11, label="shoulder")
    p.shape("z", disc(0, 0, 4.1).intersection(box(-5, -5, 3.02, 5)), (-22.3, -19.9), "cut", "shaft").cyl("z", (0, 0), (-23.4, -20), FREE, "cut", "axle screw").cyl("z", (0, 0), (-26.8, -23.6), 5.9, "cut", "screw head")
    return p.cyl("z", (ECC, 0), (-26.8, -22.3), TAP, "cut", "valve pin").done((-6, 0, -26.7))


def valve_rod(x=ECC):
    g = translate(fill(unary_union([disc(0, 0, 4.2), disc(0, VROD, 4.5), box(-2.4, 0, 2.4, VROD)]), 5), x, 0)
    g = rotate(g, math.degrees(math.asin(x/VROD)), origin=(x, 0)); top = (0, math.sqrt(VROD**2-x**2))
    p = Part("Ventilstange", VIOLET).shape("z", g, (-29.9, -26.9)).cyl("z", top, (-26.9, -25.6), 9, label="spacer")
    return p.cyl("z", (x, 0), (-30.8, -26.8), 3.25, "cut", "valve pin").cyl("z", top, (-30.8, -24.5), 3.25, "cut", "slider pin").done((x-1, 6, -29.9))


# ================================================================ frame and foot
def frame():
    legs = [LineString([(s*12, 39), (s*17, 2), (s*24, -29)]).buffer(4.2) for s in (-1, 1)]
    g = unary_union([box(-16, 35, 16, 43), disc(0, 0, 14), box(-18, -4, 18, 4), *legs]).intersection(box(-40, -33, 40, 43)).union(unary_union([box(s*24-5, -33, s*24+5, -22) for s in (-1, 1)]))
    p = Part("Gestell", GRAPHITE).shape("z", soft(g, 1.8), (-16, -12)).cyl("z", (0, 0), (-20, -12), 28, label="bearing ring")
    p.cyl("z", (0, 0), (-13.1, -11.9), 17, "cut", "window").cyl("z", (0, 0), (-20.1, -13), "bearing_d", "cut", "bearing")
    for i in range(3):
        t = math.radians(120*i+90); p.cyl("z", (11.65*math.cos(t), 11.65*math.sin(t)), (-19, -12.5), 1.5, label="rib that holds the bearing")
    for s in (-1, 1): p.cyl("z", (s*12, 39), (-16.1, -11.9), FREE, "cut", "cylinder screw").cyl("z", (s*24, -27), (-16.1, -11.9), FREE, "cut", "foot screw")
    return p.done((0, 39, -12))


def foot():
    outside = box(-32, -42, 32, 18).buffer(-9).buffer(9); pads = [(s*23, z) for s in (-1, 1) for z in (9, -33)]
    g = unary_union([outside.difference(outside.buffer(-6.5)).union(box(-31, -22.5, 31, -11)), *(disc(x, z, 5.8) for x, z in pads)]).intersection(outside)
    p = Part("Fuß", TEAL).shape("y", fill(g, 3), (-36, -33))
    for x, z in pads: p.cyl("y", (x, z), (-36.1, -32.9), 4.5, "cut", "wood screw")
    for s in (-1, 1): p.box(sorted((s*19, s*29)), (-33, -22), (-21.1, -16.1), label="tab").cyl("z", (s*24, -27), (-21.2, -16), TAP, "cut", "screw")
    return p.done((0, -36, 15))


# ================================================================ run and export
PARTS = {"Zylinder": cylinder, "Zylinderboden": bottom, "Kolben": lambda: piston("Kolben", "piston_d"), "Kolben 25.8": lambda: piston("Kolben 25.8", "piston2_d", SPARE), "Kolbenstange": rod, "Pleuel": conrod,
         "Schwungrad": wheel, "Ventilkurbel": crank, "Ventilstange": valve_rod, "Schieber": slider, "Ventildeckel": cover, "Mundstück": mouthpiece, "Kamin": chimney, "Gestell": frame, "Fuß": foot}


def run(cmds, save):
    """run a command script and save the design; stops on any error, reports warnings and sketches that are not fully constrained"""
    script, report = save.with_suffix(".run.json"), save.with_suffix(".result.json"); script.write_text(json.dumps({"commands": cmds}, indent=1))
    r = subprocess.run([SC, "run", str(script), "--save", str(save), "--results", "--json-out", str(report)], capture_output=True, text=True); res = json.loads(report.read_text()) if report.exists() else []
    if r.returncode: raise SystemExit(f"build of {save.name} failed\n{r.stderr[-1500:]}\n{json.dumps(res.get('error') if isinstance(res, dict) else '', indent=1)[:1500]}")
    issues = []
    for q, x in zip(cmds, res):
        if not isinstance(x, dict): continue
        if (w := x.get("warning") or x.get("warnings")) and q["command"] != "file.export": issues.append(f"{q['command']} {q['params'].get('name', '')}: {w}")
        if q["command"] == "sketch.solve" and (x.get("dof") or x.get("status") != "solved"): issues.append(f"sketch not fully constrained: {x}")
    script.unlink(); report.unlink(); print(f"{save.name}: {len(cmds)} commands, {len(issues)} warnings" + "".join("\n   " + i for i in issues))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; out = pathlib.Path(args[0]).resolve() if args else HERE; out.mkdir(parents=True, exist_ok=True)
    cmds = parameters(PARAMS)+[q for part in PARTS.values() for q in part()]
    cmds.append(c("browser.visibility", visible=False, items=[q["params"]["name"] for q in cmds if q["command"] == "sketch.create"]))      # the design opens with the finished parts only
    if "--no-export" not in sys.argv:
        for sub in ("stl", "step"): (out/sub).mkdir(exist_ok=True)
        for b in PARTS:                                                                                                                 # STL as it lies on the bed, STEP as placed in the design
            cmds += [c("file.export", path=str(out/"stl"/f"{b}.stl"), bodies=[b], chord=.01, lay_on_print_faces=True), c("file.export", path=str(out/"step"/f"{b}.step"), bodies=[b])]
    run(cmds, out/"Dampfmaschine.sc")
