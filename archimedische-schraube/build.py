#!/usr/bin/env python3
"""Archimedische Schraube: hand-cranked water pump in two printed parts (Schraube, Becken).

Builds the SolidCraft design from scratch and writes
    Archimedische Schraube.sc                 the design, screw in place on a revolute joint
    stl/Becken.stl, stl/Schraube.stl          print orientation, quality fine
    step/Becken.step, step/Schraube.step      as placed in the design
usage: python3 build.py [output folder]       (standard library only)
       python3 build.py DIR --before="Brook"  build up to a feature, for debugging

Frames  Becken = world: inner floor z = 0, screw axis in the plane y = 0, rising 35 deg towards +x, crank at +x.
        Schraube = own component: axis = z, z = 0 where the trough starts. In the basin frame a place on the axis is
        (s, h): s along the axis from the trough start, h square to it upwards."""
import json, math, pathlib, re, subprocess, sys
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

SC = find_apps.solidcraft()
DESIGN = "Archimedische Schraube"
CA, SA = math.cos(math.radians(35)), math.sin(math.radians(35))

# ---------------------------------------------------------------- parameters: name, expression, comment with the tested range, unit
PARAMETERS = [
 ("1 Pump screw", [
  ("lead", "36 mm", "Rise of the trough per turn. Range 28 to 36 mm, the water per turn hardly changes. Keep lead x turns between 108 and 165 mm; down to 96 mm it still builds, but the bowl then misses up to a sixth of the water"),
  ("turns", "3.5", "Turns of the trough. Range 3 to 4.5. Sets the lift; tower, bowl and brook follow", ""),
  ("trough_t", "1.26 mm", "Wall of the trough. 0.84 mm (2 lines, lighter) to 1.26 mm (3 lines, sturdier)"),
  ("wall_h", "11 mm", "Height of the straight trough wall. Range 9 to 12 mm"),
  ("lip", "5 mm", "Inward lip at 45 deg, it holds almost half of the water. Range 4 to 6 mm"),
  ("root_r", "2 mm", "Fillet between core and trough floor, stops water creeping back. Range 1.5 to 3 mm")]),
 ("2 Crank", [
  ("crank_r", "18 mm", "Crank radius. Range 15 to 20 mm. More: easier to turn, easier to tip"),
  ("bend_r", "8 mm", "Bends of the crank rod, centre line. Range 7.5 to 12 mm"),
  ("handle_d", "10.5 mm", "Handle diameter at the top. Range 9 to 12 mm"),
  ("handle_len", "17 mm", "Straight part of the handle, the bend adds about 6 mm of grip. Range 14 to 25 mm"),
  ("neck", "8.5 mm", "Free journal between bearing and crank: a 12 mm finger fits behind the bearing, nothing gets pinched. Not below 8.5 mm")]),
 ("3 Fits", [
  ("clear_low", "0.40 mm", "Lower bearing, clearance per side. Range 0.30 to 0.50 mm"),
  ("clear_up", "0.35 mm", "Upper bearing, clearance per side. Range 0.25 to 0.45 mm"),
  ("lock_w", "12 mm", "Width of the upper journal across its two flats: the crank goes in and out only while it points straight up or down. Range 11.6 to 12.2 mm"),
  ("snap", "0.40 mm", "Snap of the two spring arms per side. Range 0.30 to 0.50 mm. More: harder click"),
  ("arm_slot", "1.2 mm", "Free travel behind the spring arms. Not below 1.0 mm, printed gaps come out narrower"),
  ("run_gap", "2.3 mm", "Free space around the turning trough. Not below 2 mm")]),
 ("4 Basin", [
  ("floor_t", "1.2 mm", "Floor, 6 layers. Range 1.2 to 1.6 mm"),
  ("rim_h", "40 mm", "Rim above the inner floor. Range 38 to 45 mm"),
  ("rim_r", "0.7 mm", "Rounding of the rim. Range 0.4 to 0.75 mm"),
  ("front_y", "30 mm", "Screw axis to the front wall. Range 28 to 36 mm. More: stands firmer, needs more water"),
  ("foot_w", "max(3 mm, (trough_end-90 mm)/12)", "Foot rim around the base, grows with a longer screw: stands firmer, holds better on the bed. Range 2 to 6 mm"),
  ("plate_len", "22 mm", "Hold-down plate in front of the tower, beyond the foot rim: place for the second hand, keeps the pump from tipping. Range 20 to 30 mm"),
  ("water_min", "22 mm", "MIN mark: when the water sinks below it while pumping, the buckets are less than 80 % full"),
  ("water_max", "28 mm", "MAX mark, fill up to here before cranking. More water slops over the rim when the pump rocks. Keep it 4 mm below brook_z")]),
 ("5 Bowl and brook", [
  ("brook_z", "34 mm", "Height at which the brook pours back into the basin. Range 33 to 38 mm"),
  ("brook_x", "25 mm", "Where the brook ends, measured from the trough start. Range 15 to 45 mm"),
  ("brook_slope", "0.10", "Fall of the brook, 0.10 = 10 %. Range 0.07 to 0.12", ""),
  ("brook_w", "8.5 mm", "Inner width of the brook. Range 8 to 8.5 mm, wider would touch the screw")]),
 ("8 Fixed sizes, built around each other", [
  ("od", "46 mm", "Outer diameter of the trough"),
  ("core_d", "22 mm", "Core diameter. A thinner core lets the water run back"),
  ("journal_d", "14 mm", "Upper journal diameter"),
  ("low_len", "7 mm", "Length of the lower journal"),
  ("axis_h", "14.6 mm", "Height of the screw axis above the floor at the trough start; the trough then clears the floor by 2.6 mm"),
  ("back_y", "35 mm", "Screw axis to the back wall, 10 mm of it carry the brook"),
  ("low_x", "20 mm", "Trough start to the low end wall"),
  ("corner_r", "20 mm", "Corner radius of the basin, inside"),
  ("tower_gap", "17 mm", "End of the trough to the tower wall, room for the water to fall"),
  ("wall_t", "1.6 mm", "Water walls, 4 lines"),
  ("bearing_len", "10 mm", "Length of the upper bearing: 4.6 mm rigid seat with lips, then the spring arms"),
  ("arm_top", "8 mm", "Top of the clip above the screw axis"),
  ("arm_t", "2.4 mm", "Thickness of the spring arms, 6 lines"),
  ("arm_len", "15 mm", "Spring arms from the root to the nose. Longer: softer, less strain"),
  ("lip_h", "3.6 mm", "Lower corner of the rigid lips above the screw axis"),
  ("lip_len", "2.8 mm", "Height of the straight part of the lips. More: the crank has to stand more exactly upright to come out"),
  ("bowl_w", "17 mm", "Width of the bowl sheet; the free space of the screw trims it"),
  ("sheet_t", "1.6 mm", "Bowl and brook sheet, measured level (4 lines); 1.14 mm thick"),
  ("lip_t", "1.2 mm", "Inner lip of the brook, thickness"),
  ("lip_up", "4.5 mm", "Inner lip of the brook, height above the sheet"),
  ("cove", "2.5 mm", "45 deg cove between wall and sheet"),
  ("bowl_slope", "0.10", "Fall of the bowl channel along the tower wall", ""),
  ("pin", "0 mm", "Zero. Holds sketch points that sit at a plain number, do not change")]),
 ("9 Derived, do not edit", [
  ("cos_a", "cos(35 deg)", "Inclination 35 deg, fixed: the trough section is made for it", ""),
  ("sin_a", "sin(35 deg)", "Inclination 35 deg", ""),
  ("floor_ax", "trough_t*sqrt(2)", "Trough floor, thickness along the axis"),
  ("corner_s", "od/2-trough_t-core_d/2+floor_ax", "Inner corner of trough floor and wall, above the root"),
  ("lip_top", "corner_s+wall_h+lip+trough_t/sqrt(2)", "Top of the lip above the root"),
  ("trough_end", "lead*turns", "Where the trough is cut off flat, along the axis"),
  ("bearing_s", "trough_end+run_gap+0.7 mm", "Front face of the upper bearing; the gap lets the trough end pass when the screw is lowered in"),
  ("cone_s", "bearing_s-(core_d-journal_d)/2", "Start of the 45 deg cone from core to journal; the cone stops the screw from sliding up"),
  ("crank_s", "bearing_s+bearing_len+neck", "Start of the crank"),
  ("seat_r", "journal_d/2+clear_up", "Radius of the upper bearing seat"),
  ("lip_y", "lock_w/2+clear_up", "Rigid lips, half the gap between them: wider than the flats, narrower than the round journal"),
  ("nose_h", "sqrt((journal_d/2+0.1 mm)*(journal_d/2+0.1 mm)-(journal_d/2-snap)*(journal_d/2-snap))", "Lower corner of the spring noses above the axis: 0.1 mm off the centred journal, 0.25 mm off the resting one"),
  ("clip_w", "seat_r+0.15 mm+arm_t+arm_slot+2.4 mm", "Half the width of the bearing bracket: arm, slot, cheek"),
  ("socket_r", "core_d/2+clear_low", "Radius of the lower bearing socket"),
  ("tower_x", "cos_a*trough_end+tower_gap", "Inner face of the tower wall"),
  ("corner_x", "tower_x-corner_r", "Where the tower corners begin"),
  ("tower_h", "axis_h+sin_a*crank_s-cos_a*journal_d/2+(sin_a-cos_a)/(cos_a+sin_a)*(tower_x+wall_t-cos_a*crank_s-sin_a*journal_d/2)-12.5 mm", "Top of the tower wall, 12.5 mm below the turning crank: room for a finger"),
  ("bowl_drop", "bowl_slope*corner_r*pi/2", "Fall of the channel round the tower corner"),
  ("chan_a", "brook_z+brook_slope*(corner_x-brook_x)", "Channel height where the brook starts"),
  ("chan_b", "chan_a+bowl_drop", "Channel height where the bowl ends"),
  ("chan_c", "chan_b+bowl_slope*(back_y+front_y-2*corner_r)", "Channel height where the bowl enters the front corner"),
  ("front_h", "tower_h-0.75*corner_r*pi*50/180", "Front edge where the tower corner begins. The wall stays level round the first 40 deg of this corner, then falls by 75 %: fast cranking throws water this way"),
  ("back_h", "chan_a+brook_w+4 mm+(tower_h-chan_a-brook_w-4 mm)/8", "Back edge where the tower corner begins")])]


class Build:
    """collects commands and remembers which feature belongs to which folder"""
    def __init__(self):
        self.c, self.stages, self.combines = [], [], []
        self.env = {"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan, "pi": math.pi, "max": max, "min": min}
    def __call__(self, command, **params):
        self.c.append({"command": command, "params": params})
        if params.get("name") and (command.startswith("solid.") or command == "sketch.create"): self.stages[-1][1].append(params["name"])
    def stage(self, name): self.stages.append((name, []))
    def sketch(self, name, plane, *draw, **kw):
        """one closed (or path) sketch, every point pinned by an expression"""
        self("sketch.create", plane=plane, name=name, **kw)
        for command, params in draw: self("sketch."+command, **params)
        self("sketch.solve"); self("sketch.finish")
    def combine(self, name, target, tool, operation="join"):
        self("solid.combine", target=target, tools=[tool], operation=operation); self.combines.append(name); self.stages[-1][1].append(name)
    def num(self, e):
        """value of an expression at the default parameters; only for points that pick an edge"""
        if not isinstance(e, str): return e
        return eval(re.sub(r"([\d.]+)\s*deg", r"(\1*pi/180)", re.sub(r"([\d.]+)\s*mm", r"\1", e)), {}, self.env)
    def at(self, s, y, h):
        """world point of the place (s, y, h) on the screw axis, for picking edges"""
        s, y, h = self.num(s), self.num(y), self.num(h); return [CA*s-SA*h, y, self.num("axis_h")+SA*s+CA*h]


# ---------------------------------------------------------------- drawing helpers
def line(pts, closed=False): return "line", {"points": pts, **({"closed": True} if closed else {})}
def arc(center, start, end, cw=False): return "arc.center_point", {"center": center, "start": start, "end": end, "clockwise": cw}
def arc3(start, through, end): return "arc.three_point", {"start": start, "end": end, "through": through}
def conic(start, apex, end, rho=0.45): return "conic", {"start": start, "end": end, "apex": apex, "rho": rho}
def rounded(p0, p1, r): return "rectangle.rounded", {"p0": p0, "p1": p1, "radius": r}
def fix(e): return f"{e}+pin"                                                              # a plain number that still pins its sketch point

AXIAL = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}                      # screw frame: sketch x = radius, y = along the axis
def level(z): return {"origin": [0, 0, z], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}         # seen from above
def side(y): return {"origin": [0, y, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}          # sketch (x, z), normal -y
def X(s, h="0 mm"): return f"(cos_a*({s})-sin_a*({h}))"                                    # basin frame: x and z of the place (s, h)
def Z(s, h="0 mm"): return f"(axis_h+sin_a*({s})+cos_a*({h}))"
def across(s): return {"origin": [X(s), 0, Z(s)], "x_dir": [0, 1, 0], "y_dir": [-SA, 0, CA]}   # square to the screw axis, sketch (y, h), normal up the axis


def parameters(b):
    """adds the parameters in an order in which every expression only uses known names"""
    rows = [(g, r) for g, q in PARAMETERS for r in q]; names = {r[0] for _, r in rows}; done = set()
    while rows:
        i = next(i for i, (_, r) in enumerate(rows) if not (set(re.findall(r"[a-z_]\w*", r[1])) & names)-done); g, r = rows.pop(i); done.add(r[0])
        b("parameters.add", name=r[0], expression=r[1], comment=r[2], favorite=g[0] in "12345", **({"unit": r[3]} if len(r) > 3 else {})); b.env[r[0]] = b.num(r[1])


# ================================================================ Becken
RIM = [("-5 mm", "-(rim_r+11.4 mm)"), ("0 mm", "-rim_r"), ("0.293*rim_r", "-0.293*rim_r"), ("rim_r", "0 mm")]      # half of the rounded rim: (across the wall, height)

def rim_cutter(b, name, plane, u0="0 mm"):
    """section of a cutter that leaves a wall top with a rounded rim. Plane origin = inner wall face at rim height, sketch x = outwards through the wall"""
    low = [[f"{u0}+{fix(u)}", fix(z)] for u, z in RIM]+[[f"{u0}+wall_t-({u})", fix(z)] for u, z in reversed(RIM)]
    b.sketch(name, plane, line([*low, [f"{u0}+wall_t+5 mm", "tower_h"], [f"{u0}+{fix('-5 mm')}", "tower_h"]], True))

def corner_plane(a, z, y0="-front_y+corner_r"):
    """vertical plane through the axis of the front tower corner, a degrees round it from the crank side towards the front; sketch x = outwards"""
    return {"origin": ["corner_x", y0, z], "x_dir": [math.cos(math.radians(a)), -math.sin(math.radians(a)), 0], "y_dir": [0, 0, 1]}

def basin_walls(b):
    b.stage("Basin: walls and rounded rim")
    b("component.create", name="Becken", parent="root", activate=True)
    b.sketch("Outline outside", level("-floor_t"), rounded(["-low_x-wall_t", "-front_y-wall_t"], ["tower_x+wall_t", "back_y+wall_t"], "corner_r+wall_t"))
    b("solid.extrude", sketch="Outline outside", distance="tower_h+1 mm+floor_t", operation="new", name="Outer block", body_name="Becken")
    b.sketch("Foot outline", level("-floor_t"), rounded(["-low_x-wall_t-foot_w", "-front_y-wall_t-foot_w"], ["tower_x+wall_t+foot_w", "back_y+wall_t+foot_w"], "corner_r+wall_t+foot_w"))
    b("solid.extrude", sketch="Foot outline", distance="floor_t", operation="join", targets=["Becken"], name="Foot rim")
    ym = "(back_y-front_y)/2"
    b.sketch("Hold-down plate outline", level("-floor_t"), rounded(["tower_x-8 mm", f"{ym}-30 mm"], ["tower_x+wall_t+foot_w+plate_len", f"{ym}+30 mm"], "10 mm"))
    b("solid.extrude", sketch="Hold-down plate outline", distance="floor_t+0.8 mm", operation="join", targets=["Becken"], name="Hold-down plate")
    b.sketch("Outline inside", level(0), rounded(["-low_x", "-front_y"], ["tower_x", "back_y"], "corner_r"))
    b("solid.extrude", sketch="Outline inside", distance="tower_h+2 mm", operation="cut", targets=["Becken"], name="Inside")
    # The top edge is cut in pieces that meet smoothly. Tower: level along the end wall and 40 deg round the front corner, where fast cranking
    # throws the water; from there a slope and a curve down to the level rim. Back: an edge that follows the brook, higher than its lip, then the rim.
    sh, lx, yf, yb = "tower_h", "(corner_r-low_x)", "-front_y+corner_r", "back_y-corner_r"; k1, k2 = "0.75", f"(({sh}-back_h)/(corner_r*pi/2))"; at = lambda y0: {"origin": ["corner_x", y0, 0], "dir": [0, 0, -1]}
    rim_cutter(b, "Tower crown section", {"origin": ["tower_x", yb, sh], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]})
    b("solid.extrude", sketch="Tower crown section", distance="back_y+front_y-2*corner_r", operation="cut", targets=["Becken"], name="Tower crown")
    rim_cutter(b, "Front corner crown section", corner_plane(0, sh), "corner_r")
    b("solid.revolve", sketch="Front corner crown section", axis={"origin": ["corner_x", yf, 0], "dir": [0, 0, 1]}, angle="40 deg", operation="cut", targets=["Becken"], name="Front corner crown")
    rim_cutter(b, "Front shoulder section", corner_plane(40, sh), "corner_r")
    b("solid.coil", sketch="Front shoulder section", axis=at(yf), pitch=f"{k1}*2*pi*corner_r", revolutions="50/360", clockwise=False, operation="cut", targets=["Becken"], name="Front shoulder")
    rim_cutter(b, "Back shoulder section", {"origin": ["corner_x", yb, sh], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "corner_r")
    b("solid.coil", sketch="Back shoulder section", axis=at(yb), pitch=f"4*({sh}-back_h)", revolutions=0.25, clockwise=True, operation="cut", targets=["Becken"], name="Back shoulder")
    xe = f"corner_x-1.55*(front_h-rim_h)/{k1}"                                                                 # far end of the front curve
    b.sketch("Front edge path", side("-front_y"), conic(["corner_x", "front_h"], [f"corner_x-(front_h-rim_h)/{k1}", "rim_h"], [xe, "rim_h"], 0.42), line([[xe, "rim_h"], [lx, "rim_h"]]))
    rim_cutter(b, "Front edge section", {"origin": ["corner_x", "-front_y", "front_h"], "x_dir": [0, -1, 0], "y_dir": [0, 0, 1]})
    b("solid.sweep", sketch="Front edge section", path_sketch="Front edge path", path=["n1", "l1"], orientation="parallel", operation="cut", targets=["Becken"], name="Front edge")
    top = lambda x: f"(brook_z+brook_slope*({x}-brook_x)+brook_w+4 mm)"                                          # back wall beside the brook
    x1 = "corner_x-26 mm"; xa = f"(corner_x-(back_h-{top('corner_x')})/({k2}-brook_slope))"                       # apex: brook line meets shoulder line
    s1 = "(brook_x-1 mm)"; a0, a1 = f"({lx}+0.35*({s1}-{lx}))", f"({lx}+0.65*({s1}-{lx}))"; sm, zm = f"({lx}+{s1})/2", f"(rim_h+{top(a1)})/2"      # S curve, joint in the middle of its apexes
    b.sketch("Back edge path", side("back_y"), conic(["corner_x", "back_h"], [xa, top(xa)], [x1, top(x1)]), line([[x1, top(x1)], [s1, top(s1)]]), conic([s1, top(s1)], [a1, top(a1)], [sm, zm]), conic([sm, zm], [a0, "rim_h"], [lx, "rim_h"]))
    rim_cutter(b, "Back edge section", {"origin": ["corner_x", "back_y", "back_h"], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]})
    b("solid.sweep", sketch="Back edge section", path_sketch="Back edge path", path=["n1", "l1", "n2", "n3"], orientation="parallel", operation="cut", targets=["Becken"], name="Back edge")
    b.sketch("Low rim path", level("rim_h"), arc([lx, yf], [lx, "-front_y"], ["-low_x", yf], cw=True), line([["-low_x", yf], ["-low_x", yb]]), arc([lx, yb], ["-low_x", yb], [lx, "back_y"], cw=True))
    rim_cutter(b, "Low rim section", {"origin": [lx, "-front_y", "rim_h"], "x_dir": [0, -1, 0], "y_dir": [0, 0, 1]})
    b("solid.sweep", sketch="Low rim section", path_sketch="Low rim path", path=["a1", "l1", "a2"], operation="cut", targets=["Becken"], name="Low rim")
    # Two small ribs on the low end wall, one inside, one outside, 12 mm apart. The slicer puts the seams of the two inner wall lines on one and the
    # seams of the two outer lines on the other, so they never lie on top of each other: no leak right through the wall
    for nm, x, k, y, z in (("inside", "-low_x", "+", f"({ym}-6 mm)", "1.2 mm"), ("outside", "-low_x-wall_t", "-", f"({ym}+6 mm)", "-0.2 mm")):
        o = "-" if k == "+" else "+"
        b.sketch(f"Seam rib {nm} section", level(z), line([[f"{x}{o}0.4 mm", f"{y}-1 mm"], [x, f"{y}-1 mm"], [f"{x}{k}0.5 mm", f"{y}-0.35 mm"], [f"{x}{k}0.5 mm", f"{y}+0.35 mm"], [x, f"{y}+1 mm"], [f"{x}{o}0.4 mm", f"{y}+1 mm"]], True))
        b("solid.extrude", sketch=f"Seam rib {nm} section", distance=f"rim_h-rim_r-0.1 mm-({z})", operation="join", targets=["Becken"], name=f"Seam rib {nm}")

def bowl_and_brook(b):
    """one open channel: bowl along the tower wall, round the corner, brook along the back wall. The 45 deg sheet prints without support"""
    b.stage("Basin: bowl and brook")
    e, top, c, yc, yf = "-1.2 mm", "brook_w-cove+lip_up", "0.35 mm", "(back_y-corner_r)", "(-front_y+corner_r)"                      # sections: (from the wall inwards, above the channel line)
    foot = [(e, f"{e}-cove-sheet_t"), (e, "cove"), ("0 mm", "cove"), ("cove", "0 mm")]
    bowl = foot+[("bowl_w", "bowl_w-cove"), ("bowl_w", "bowl_w-cove-sheet_t")]
    brook = foot+[("brook_w", "brook_w-cove"), ("brook_w", f"{top}-{c}"), (f"brook_w+{c}", top), (f"brook_w+lip_t-{c}", top), ("brook_w+lip_t", f"{top}-{c}"), ("brook_w+lip_t", "brook_w+lip_t-cove-sheet_t")]
    b.sketch("Brook section", {"origin": ["corner_x", "back_y", "chan_a"], "x_dir": [0, -1, 0], "y_dir": [0, 0, 1]}, line([[fix(u), fix(z)] for u, z in brook], True))
    b.sketch("Brook path", side("back_y"), line([["corner_x", "chan_a"], ["brook_x", "brook_z"]]))
    b("solid.sweep", sketch="Brook section", path_sketch="Brook path", path=["l1"], orientation="parallel", operation="new", name="Brook", body_name="Channel")
    b.sketch("Corner section", {"origin": ["corner_x", yc, "chan_a"], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, line([[f"corner_r-({u})", fix(z)] for u, z in brook], True))
    b("solid.coil", sketch="Corner section", axis={"origin": ["corner_x", yc, 0], "dir": [0, 0, 1]}, pitch="4*bowl_drop", revolutions=0.25, clockwise=True, operation="join", targets=["Channel"], name="Corner channel")
    b.sketch("Bowl section", {"origin": ["tower_x", yc, "chan_b"], "x_dir": [-1, 0, 0], "y_dir": [0, 0, 1]}, line([[fix(u), fix(z)] for u, z in bowl], True))
    b.sketch("Bowl path", {"origin": ["tower_x-5 mm", 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, line([[yc, "chan_b"], [yf, "chan_c"]]))
    b("solid.sweep", sketch="Bowl section", path_sketch="Bowl path", path=["l1"], orientation="parallel", operation="join", targets=["Channel"], name="Bowl")
    A1 = 50                                                                                                      # the bowl goes on for 50 deg round the front corner, still rising
    b.sketch("Front bowl section", corner_plane(0, "chan_c"), line([[f"corner_r-({u})", fix(z)] for u, z in bowl], True))
    b("solid.coil", sketch="Front bowl section", axis={"origin": ["corner_x", yf, 0], "dir": [0, 0, 1]}, pitch="bowl_slope*2*pi*corner_r", revolutions=f"{A1}/360", clockwise=True, operation="join", targets=["Channel"], name="Bowl round the front corner")
    u0 = "brook_w+lip_up"                                                                                          # here the sheet is as high as the lip of the brook
    b.sketch("Bowl taper", level(0), line([[f"tower_x-({u0})", yc], [f"tower_x-({u0})", f"{yc}+1 mm"], ["tower_x-bowl_w-1 mm", f"{yc}+1 mm"], ["tower_x-bowl_w-1 mm", f"{yc}-8 mm"]], True))
    b("solid.extrude", sketch="Bowl taper", distance="tower_h", operation="cut", targets=["Channel"], name="Bowl tapered to the brook")
    end = [(e, "11.5 mm"), ("9 mm", "11.5 mm"), ("12.4 mm", "10.2 mm"), ("16 mm", "13.8 mm"), ("16 mm", "16 mm-cove-sheet_t"), (e, f"{e}-cove-sheet_t")]; ze = f"(chan_c+bowl_slope*corner_r*pi*{A1-1}/180)"
    b.sketch("Bowl end section", corner_plane(A1-1, ze), line([[f"corner_r-({u})", fix(z)] for u, z in end], True))
    b("solid.extrude", sketch="Bowl end section", distance="1.6 mm", operation="join", targets=["Channel"], name="Bowl end")
    n = b.num; q = math.radians(A1-1); tip = lambda u, d, w: [n("corner_x")+(n("corner_r")-u)*math.cos(q)-w*math.sin(q), n(yf)-(n("corner_r")-u)*math.sin(q)-w*math.cos(q), n(ze)+11.5-d]
    b("solid.chamfer", edges=[tip(u, d, w) for w in (0, 1.6) for u, d in ((4, 0), (10.7, .65))], distance="0.5 mm", body="Channel", name="Bowl end edges broken")
    b("solid.chamfer", edges=[[n("brook_x"), n("back_y-brook_w-lip_t"), n(f"brook_z+{top}-1.5 mm")]], distance="0.8 mm", body="Channel", name="Lip corner broken")
    b.sketch("Channel limit", level(0), rounded(["-low_x-wall_t/2", "-front_y-wall_t/2"], ["tower_x+wall_t/2", "back_y+wall_t/2"], "corner_r+wall_t/2"))
    b("solid.extrude", sketch="Channel limit", distance="tower_h+20 mm", operation="new", name="Channel limit block", body_name="Limit")
    b.combine("Channel ends inside the walls", "Channel", "Limit", "intersect")
    b("solid.cylinder", radius="od/2+run_gap+0.2 mm", height="trough_end+run_gap+20 mm", base=[X("-20 mm"), 0, Z("-20 mm")], axis=[CA, 0, SA], operation="new", name="Free space of the screw", body_name="Free")
    b("solid.cylinder", radius="od/2+run_gap+1.2 mm", height="run_gap+9 mm", base=[X("trough_end-9.5 mm"), 0, Z("trough_end-9.5 mm")], axis=[CA, 0, SA], operation="join", targets=["Free"], name="Free space of the drip nose")          # only matters for short screws
    b.combine("Channel clear of the turning screw", "Channel", "Free", "cut")
    b.combine("Channel joined to the basin", "Becken", "Channel")

def upper_bearing(b):
    """bracket on the tower wall, widening towards the wall. In front a rigid U seat, also the stop for the cone of the screw; its two lips let
    the journal pass only with the flats upright, that is with the crank straight up or down. Behind it two spring arms for the click,
    protected by the cheeks. Outside a badge with the turning arrow"""
    b.stage("Basin: upper bearing with lock and clip, badge")
    n = b.num; s0, s1, ht, hb, hw = "bearing_s", "(bearing_s+bearing_len)", "arm_top", "(seat_r+2.4 mm)", "clip_w"; xe, xo = "(tower_x+wall_t-0.25 mm)", "(tower_x+wall_t+1.2 mm)"
    f = "(arm_len-nose_h-0.2 mm)"; z3 = f"({Z(s0, f'-{hb}')}-({xe}-{X(s0, f'-{hb}')}))"                     # f: depth of the pocket floor below the axis; the 45 deg underside meets the wall at z3
    back = f"({f}+0.8 mm)"
    b.sketch("Bracket side view", side(0), line([[X(s0, ht), Z(s0, ht)], [X(s0, f"-{hb}"), Z(s0, f"-{hb}")], [xe, z3], [xe, "tower_h"], [X(s1, f"-{back}"), Z(s1, f"-{back}")], [X(s1, ht), Z(s1, ht)]], True))
    b("solid.extrude", sketch="Bracket side view", distance=f"2*{hw}", direction="symmetric", operation="new", name="Bearing bracket", body_name="Bearing")
    mid = lambda p, q: [(i+j)/2 for i, j in zip(p, q)]; w0 = n(hw); both = lambda q: [[q[0], w0, q[2]], [q[0], -w0, q[2]]]
    front, rear, tops = mid(b.at(s0, 0, f"-{hb}"), b.at(s0, 0, ht)), mid(b.at(s1, 0, f"-{back}"), b.at(s1, 0, ht)), b.at(f"{s0}+bearing_len/2", 0, ht)
    b("solid.fillet", edges=both(front)+both(rear)+both(tops), radius="2 mm", body="Bearing", name="Bracket edges rounded")
    sh = lambda q: [[X(s, h), Z(s, h)] for s, h in q]
    b.sketch("Clip top edges", side(0), *(line(sh([(f"{s}{i}0.2 mm", f"{ht}-0.8 mm"), (f"{s}{o}0.8 mm", f"{ht}+0.2 mm"), (f"{s}{i}0.2 mm", f"{ht}+0.2 mm")]), True) for s, i, o in ((s0, "-", "+"), (s1, "+", "-"))))
    b("solid.extrude", sketch="Clip top edges", distance=f"2*{hw}+4 mm", direction="symmetric", operation="cut", targets=["Bearing"], name="Clip top edges broken")
    # root: seen from above it widens towards the wall and carries the load round into the tower corners; same 45 deg underside
    xf, yr = f"({X(s0, f'-{hb}')}+3 mm)", f"({hw}+12.5 mm)"
    b.sketch("Root side view", side(0), line([[f"{xf}-1 mm", "tower_h-rim_r-0.2 mm"], [f"{xf}-1 mm", f"{Z(s0, f'-{hb}')}-2 mm"], [xe, z3], [xe, "tower_h-rim_r-0.2 mm"]], True))
    b("solid.extrude", sketch="Root side view", distance=f"2*({yr}+4 mm)", direction="symmetric", operation="new", name="Bracket root", body_name="Root")
    b.sketch("Root seen from above", level(f"{z3}-5 mm"), line([[xf, f"-({hw}-0.5 mm)"], [xf, f"{hw}-0.5 mm"], [f"{xf}+9 mm", yr], [f"{xe}+5 mm", yr], [f"{xe}+5 mm", f"-{yr}"], [f"{xf}+9 mm", f"-{yr}"]], True))
    b("solid.extrude", sketch="Root seen from above", distance="40 mm", operation="intersect", targets=["Root"], name="Root widening to the wall")
    b.sketch("Root limit", level(f"{z3}-6 mm"), rounded(["-low_x-0.8*wall_t", "-front_y-0.8*wall_t"], ["tower_x+0.8*wall_t", "back_y+0.8*wall_t"], "corner_r+0.8*wall_t"))
    b("solid.extrude", sketch="Root limit", distance="45 mm", operation="intersect", targets=["Root"], name="Root ends in the wall")
    b.sketch("Root top line", {"origin": [f"{xf}-3 mm", 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, line([[f"-{yr}-5 mm", f"{z3}-8 mm"], [f"{yr}+5 mm", f"{z3}-8 mm"], [f"{yr}+5 mm", "tower_h-11.5 mm"], [f"{hw}-0.5 mm", "tower_h-rim_r-0.2 mm"], [f"-{hw}+0.5 mm", "tower_h-rim_r-0.2 mm"], [f"-{yr}-5 mm", "tower_h-rim_r-1.7 mm"]], True))
    b("solid.extrude", sketch="Root top line", distance="25 mm", operation="intersect", targets=["Root"], name="Root stays below the shoulders")
    b.combine("Root joined to the bracket", "Bearing", "Root")
    lead = f"(lip_y+0.7*({ht}+0.6 mm-lip_h-lip_len))"; seat = [("seat_r", fix("0 mm")), ("seat_r", "lip_h-(seat_r-lip_y)"), ("lip_y", "lip_h"), ("lip_y", "lip_h+lip_len"), (lead, f"{ht}+0.6 mm")]
    b.sketch("Seat section", across(f"{s0}-1 mm"), line([[y, h] for y, h in seat]+[[f"-{y}", h] for y, h in reversed(seat)]), arc([0, 0], ["-seat_r", fix("0 mm")], ["seat_r", fix("0 mm")]))
    b("solid.extrude", sketch="Seat section", distance="5.8 mm", operation="cut", targets=["Bearing"], name="Seat with lips")
    axis = {"origin": [0, 0, "axis_h"], "dir": [CA, 0, SA]}; r0 = "(seat_r+0.8 mm)"
    b.sketch("Mouth section", side(0), line([[X(f"{s0}-1 mm"), Z(f"{s0}-1 mm")], [X(f"{s0}-1 mm", f"-({r0}+1 mm)"), Z(f"{s0}-1 mm", f"-({r0}+1 mm)")], [X(f"{s0}+2 mm", f"-({r0}-2 mm)"), Z(f"{s0}+2 mm", f"-({r0}-2 mm)")], [X(f"{s0}+2 mm"), Z(f"{s0}+2 mm")]], True))
    b("solid.revolve", sketch="Mouth section", axis=axis, operation="cut", targets=["Bearing"], name="Mouth for the cone")
    w = f"({hw}-2.4 mm)"
    b.sketch("Spring pocket section", across(f"{s0}+4.6 mm"), line([[f"-{w}", f"-{f}"], [w, f"-{f}"], [w, f"{ht}-1.2 mm"], [f"{w}+1.8 mm", f"{ht}+0.6 mm"], [f"-{w}-1.8 mm", f"{ht}+0.6 mm"], [f"-{w}", f"{ht}-1.2 mm"]], True))
    b("solid.extrude", sketch="Spring pocket section", distance="bearing_len", operation="cut", targets=["Bearing"], name="Spring pocket")
    ai, ao, yn, hn, ha = "(seat_r+0.15 mm)", "(seat_r+0.15 mm+arm_t)", "(journal_d/2-snap)", "nose_h", f"({ht}-1.2 mm)"      # the nose slopes 23 deg for the way in; the root is rounded on the side that is stretched
    arm = [(f"{ai}-3 mm", f"-{f}"), (f"{ai}-1.4 mm", f"-{f}+0.55 mm"), (f"{ai}-0.45 mm", f"-{f}+1.6 mm"), (ai, f"-{f}+3.6 mm"), (ai, f"{hn}-({ai}-{yn})"), (yn, hn), (yn, f"{hn}+0.4 mm"), (f"{yn}+0.425*({ha}-0.4 mm-{hn})", ha), (f"{ao}-0.9 mm", ha), (f"{ao}-0.5 mm", f"{ha}-0.4 mm"),
           (ao, "2 mm+pin"), (ao, f"-{f}+0.8 mm"), (f"{ao}+0.8 mm", f"-{f}"), (f"{ao}+0.8 mm", f"-{f}-0.8 mm"), (f"{ai}-3 mm", f"-{f}-0.8 mm")]
    b.sketch("Spring arm section", across(f"{s0}+5.2 mm"), line([[y, h] for y, h in arm], True), line([[f"-({y})", h] for y, h in arm], True))
    b("solid.extrude", sketch="Spring arm section", distance="bearing_len-5.3 mm", operation="join", targets=["Bearing"], name="Spring arms")
    b.sketch("Drain groove section", across(f"{s0}-6 mm"), line([[fix("-1.5 mm"), f"-{f}-0.3 mm"], [fix("1.5 mm"), f"-{f}-0.3 mm"], [fix("1.5 mm"), fix("0 mm")], [fix("-1.5 mm"), fix("0 mm")]], True))
    b("solid.extrude", sketch="Drain groove section", distance="11.2 mm", operation="cut", targets=["Bearing"], name="Drain groove")          # rinses the pocket and drains it into the bowl
    b.combine("Bearing joined to the tower", "Becken", "Bearing")
    # badge: seen from the crank, turn clockwise
    xi, zb = "(tower_x+0.2 mm)", "(tower_h-25 mm)"; yz = lambda x: {"origin": [x, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}; r1, r2 = 6, 2; w = f"({hw}+0.4 mm)"; y = lambda k, v: f"{k}{w}+{v:g} mm" if v >= 0 else f"{k}{w}-{-v:g} mm"
    b.sketch("Badge outline", yz(xi), line([[y("", -r1), zb], [y("-", r1), zb]]), arc([y("-", r1), f"{zb}+{r1} mm"], [y("-", r1), zb], [y("-", 0), f"{zb}+{r1} mm"], cw=True), line([[y("-", 0), f"{zb}+{r1} mm"], [y("-", 0), f"tower_h-{r2} mm"]]),
             arc([y("-", r2), f"tower_h-{r2} mm"], [y("-", 0), f"tower_h-{r2} mm"], [y("-", r2), "tower_h"], cw=True), line([[y("-", r2), "tower_h"], [y("", -r2), "tower_h"]]), arc([y("", -r2), f"tower_h-{r2} mm"], [y("", -r2), "tower_h"], [y("", 0), f"tower_h-{r2} mm"], cw=True),
             line([[y("", 0), f"tower_h-{r2} mm"], [y("", 0), f"{zb}+{r1} mm"]]), arc([y("", -r1), f"{zb}+{r1} mm"], [y("", 0), f"{zb}+{r1} mm"], [y("", -r1), zb], cw=True))
    b("solid.extrude", sketch="Badge outline", distance=f"{xo}-{xi}", operation="new", name="Badge plate", body_name="Badge")
    b("solid.chamfer", edges=[[n(xo), 0, n(zb)]], distance="1.15 mm", body="Badge", name="Badge bevelled")
    q = lambda r, a: [fix(f"{r*math.cos(math.radians(a)):.4f} mm"), f"tower_h-13 mm+({r*math.sin(math.radians(a)):.4f} mm)"]
    b.sketch("Arrow", yz(xo), arc3(q(7.6, 215), q(7.6, 120), q(7.6, 25)), line([q(7.6, 25), q(9.6, 25), q(6.6, -14), q(3.6, 25), q(5.6, 25)]), arc3(q(5.6, 25), q(5.6, 120), q(5.6, 215)), line([q(5.6, 215), q(7.6, 215)]))
    b("solid.extrude", sketch="Arrow", distance="0.6 mm", direction="negative", operation="cut", targets=["Badge"], name="Turning arrow")
    b.combine("Badge joined to the tower", "Becken", "Badge")

def lower_bearing(b):
    """socket on the floor: a leaning ring with a pointed roof and a wide mouth. Behind it a half-ring ledge carries the end of the screw
    close to its wall; it is open in the middle, so nothing collects there"""
    b.stage("Basin: lower bearing")
    n = b.num; bt, r, ro = "52 deg", "socket_r", "(socket_r+3.2 mm)"; rt, s0, s1 = f"({ro}*1.19)", "-(low_len+0.4 mm)", "-1.9 mm"                       # bt: half angle of the roof
    yt = f"({ro}-{rt}*sin({bt}))/cos({bt})"; roof = lambda k: (f"{k}*{ro}", f"({ro}-{abs(k)}*{ro}*cos({bt}))/sin({bt})")
    b.sketch("Socket outline", across(s0), line([[f"-{ro}", fix("-17 mm")], [ro, fix("-17 mm")], [ro, f"{ro}*tan({bt}/2)"], [yt, rt], [f"-{yt}", rt], [f"-{ro}", f"{ro}*tan({bt}/2)"]], True))
    b("solid.extrude", sketch="Socket outline", distance="low_len-1.5 mm", operation="new", name="Socket ring", body_name="Socket")
    tr, tl = [f"{r}*cos({bt})", f"{r}*sin({bt})"], [f"-{r}*cos({bt})", f"{r}*sin({bt})"]
    b.sketch("Socket hole", across(f"{s0}-1 mm"), line([tr, [fix("0 mm"), f"{r}/sin({bt})"], tl]), arc([0, 0], tl, tr))
    b("solid.extrude", sketch="Socket hole", distance="low_len+5 mm", operation="cut", targets=["Socket"], name="Socket hole cut")
    ra, a = n(r), math.radians(52); ym, hm = .5*ra*math.cos(a), .5*(ra*math.sin(a)+ra/math.sin(a))
    b("solid.chamfer", edges=[b.at(s1, 0, -ra), b.at(s1, ym, hm), b.at(s1, -ym, hm)], distance="2.2 mm", body="Socket", name="Wide mouth")
    b("solid.chamfer", edges=[b.at(s, y, h) for s in (s0, s1) for y, h in ((ro, "-3 mm"), (f"-{ro}", "-3 mm"), roof(.55), roof(-.55), ("0", rt))], distance="min(0.6 mm, 1.85 mm-3*clear_low)", body="Socket", name="Socket edges broken")      # 0.6 mm does not fit beside the wide mouth above clear_low 0.44
    w, u = f"({ro}-0.6 mm)", "(socket_r-3.4 mm)"
    b.sketch("Ledge section", across("-(low_len+3.1 mm)"), line([[f"-{w}", fix("-17 mm")], [w, fix("-17 mm")], [w, fix("0.5 mm")], [u, fix("0.5 mm")], [u, fix("0 mm")]]), arc([0, 0], [u, fix("0 mm")], [f"-{u}", fix("0 mm")], cw=True),
             line([[f"-{u}", fix("0 mm")], [f"-{u}", fix("0.5 mm")], [f"-{w}", fix("0.5 mm")], [f"-{w}", fix("-17 mm")]]))
    b("solid.extrude", sketch="Ledge section", distance="3 mm", operation="join", targets=["Socket"], name="Thrust ledge")
    b("solid.box", length="70 mm", width="50 mm", height="40 mm", corner=[-50, -25, "-40 mm-floor_t/2"], operation="cut", targets=["Socket"], name="Socket ends in the floor")
    b.combine("Socket joined to the floor", "Becken", "Socket")

LETTERS = {  # own block letters, 4.2 mm high, strokes about 0.9 mm (width, outlines): thick enough for the nozzle, no installed font needed
    "M": (4.4, [[(0, 0), (.9, 0), (.9, 2.6), (2.2, 1), (3.5, 2.6), (3.5, 0), (4.4, 0), (4.4, 4.2), (3.5, 4.2), (2.2, 2.6), (.9, 4.2), (0, 4.2)]]),
    "I": (.9, [[(0, 0), (.9, 0), (.9, 4.2), (0, 4.2)]]),
    "N": (3.8, [[(0, 0), (.9, 0), (.9, 2.4), (2.9, 0), (3.8, 0), (3.8, 4.2), (2.9, 4.2), (2.9, 1.8), (.9, 4.2), (0, 4.2)]]),
    "A": (4.4, [[(0, 0), (1, 0), (1.35, .95), (3.05, .95), (3.4, 0), (4.4, 0), (2.75, 4.2), (1.65, 4.2)], [(1.65, 1.85), (2.75, 1.85), (2.2, 3.35)]]),
    "X": (4.2, [[(0, 0), (1.15, 0), (2.1, 1.35), (3.05, 0), (4.2, 0), (2.75, 2.1), (4.2, 4.2), (3.05, 4.2), (2.1, 2.85), (1.15, 4.2), (0, 4.2), (1.45, 2.1)]])}

def basin_details(b):
    """floor cove, bed chamfer and the level marks inside the back wall, readable over the front rim"""
    b.stage("Basin: floor edges and level marks")
    n = b.num; x, y = n("brook_x"), -n("front_y")
    b("solid.chamfer", edges=[[x, y, 0]], distance="2 mm", body="Becken", name="Floor cove")
    xp, ym = n("tower_x+wall_t+foot_w+plate_len"), n("(back_y-front_y)/2")
    b("solid.chamfer", edges=[[x, y-n("wall_t+foot_w"), -n("floor_t")], [xp, ym, -n("floor_t")]], distance="0.4 mm", body="Becken", name="Bed chamfer")
    b("solid.chamfer", edges=[[x, y-n("wall_t+foot_w"), 0]], distance="0.35 mm", body="Becken", name="Foot rim edge broken")
    b("solid.chamfer", edges=[[xp, ym, .8]], distance="0.6 mm", body="Becken", name="Plate edge broken")
    finger = lambda v, top: [(9, v-1.15), (top-.8, v-1.15), (top, v-.5), (top, v+.5), (top-.8, v+1.15), (9, v+1.15)]                # left hand from above: (from the wrist to the fingertips, across)
    hand = [(0, -4.4), (1.5, -5.5), *finger(-4.8, 14.4), *finger(-1.6, 16.9), *finger(1.6, 17.9), *finger(4.8, 16.5), (7, 6.2), (10.1, 8.4), (10.5, 9.4), (9.8, 10.3), (8.6, 10.1), (2, 6.1), (0, 4.4)]
    b.sketch("Hand symbol", level("1.2 mm"), line([[f"tower_x+wall_t+(foot_w+plate_len)/2+{9-u:g} mm", f"(back_y-front_y)/2+{v-2.1:g} mm"] for u, v in hand], True))
    b("solid.extrude", sketch="Hand symbol", distance="0.8 mm", direction="negative", operation="cut", targets=["Becken"], name="Hand symbol engraved")
    for text, lv in (("MIN", "water_min"), ("MAX", "water_max")):
        draw, u = [line([[fix("3.5 mm"), f"{lv}-0.8 mm"], [fix("8.5 mm"), f"{lv}-0.8 mm"], [fix("8.5 mm"), lv], [fix("3.5 mm"), lv]], True)], 9.6          # bar, its top edge is the water level
        for ch in text:
            w, loops = LETTERS[ch]; draw += [line([[fix(f"{u+p:.2f} mm"), f"{lv}+({v-2.5:.2f} mm)"] for p, v in loop], True) for loop in loops]; u += w+.8
        b.sketch(f"{text} mark", {"origin": [0, "back_y+0.4 mm", 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, *draw)
        b("solid.extrude", sketch=f"{text} mark", distance="1 mm", operation="join", targets=["Becken"], name=f"{text} mark raised")
    b("body.print_face", body="Becken", point=[60, 0, -n("floor_t")])


# ================================================================ Schraube
def screw(b):
    b.stage("Screw: shaft and trough")
    b("component.create", name="Schraube", parent="root", activate=True)
    r, j, c = "core_d/2", "journal_d/2", "2 mm"; e = f"cone_s+{r}-{j}"; k = f"{c}*(1-1/sqrt(2))"                        # lower journal, core, 45 deg cone, upper journal with a 2 mm fillet
    b.sketch("Shaft profile", AXIAL, line([[f"{j}+{k}", f"{e}-{k}"], [r, "cone_s"], [r, "-low_len+0.8 mm"], [f"{r}-0.8 mm", "-low_len"], [0, "-low_len"], [0, "crank_s"], [j, "crank_s"], [j, f"{e}+{c}*(sqrt(2)-1)"]]),
             arc([f"{j}+{c}", f"{e}+{c}*(sqrt(2)-1)"], [j, f"{e}+{c}*(sqrt(2)-1)"], [f"{j}+{k}", f"{e}-{k}"]))
    b("solid.revolve", sketch="Shaft profile", axis="Z", operation="new", name="Shaft", body_name="Schraube")
    # trough section: 45 deg floor, straight wall, 45 deg lip with a round edge, root fillet. Swept along the helix it runs out into the cone
    t, ri = "trough_t", "od/2-trough_t"; rl, q = f"{ri}-lip", f"floor_ax+root_r*(1+sqrt(2))"
    f1, f2, fc = [r, q], [f"{r}+root_r*(1+1/sqrt(2))", "floor_ax+root_r*(1+1/sqrt(2))"], [f"{r}+root_r", q]; lo, li = [f"{rl}+{t}/sqrt(2)", "lip_top"], [rl, "corner_s+wall_h+lip"]
    b.sketch("Trough section", AXIAL, line([f1, [f"{r}-3 mm", q], [f"{r}-3 mm", fix("-3 mm")], ["od/2", "od/2-core_d/2"], ["od/2", f"corner_s+wall_h+{t}*(sqrt(2)-1)"], lo]), arc3(lo, [rl, "lip_top"], li),
             line([li, [ri, "corner_s+wall_h"], [ri, "corner_s"], f2]), arc(fc, f2, f1, cw=True))
    b("solid.coil", sketch="Trough section", axis="Z", pitch="lead", revolutions="turns+1.6 mm/lead", operation="new", name="Trough helix", body_name="Trough")
    # drip nose: near the end the outer face of the lip runs on 1 mm beyond the wall. Water that clings to the outside of the trough drips off there,
    # above the bowl, instead of running back under the trough
    zl, sa = f"(corner_s+wall_h+{t}*(sqrt(2)-1))", "(trough_end-8.5 mm)"
    b.sketch("Drip nose section", AXIAL, line([["od/2+1 mm", f"{zl}-1 mm"], ["od/2-0.3 mm", f"{zl}+0.2 mm"], ["od/2-0.6 mm", f"{zl}-0.4 mm"], ["od/2-0.6 mm", f"{zl}-1.6 mm"], ["od/2-0.3 mm", f"{zl}-2.3 mm"]], True))
    b("solid.coil", sketch="Drip nose section", axis="Z", pitch="lead", revolutions="turns+1.6 mm/lead", operation="new", name="Drip nose helix", body_name="Nose")
    b.sketch("Drip nose limit", AXIAL, line([["od/2-2 mm", fix("-20 mm")], ["od/2+6 mm", fix("-20 mm")], ["od/2+6 mm", f"{sa}+6 mm"], ["od/2-2 mm", f"{sa}-2 mm"]], True))
    b("solid.revolve", sketch="Drip nose limit", axis="Z", operation="cut", targets=["Nose"], name="Drip nose only at the end")
    b.combine("Drip nose joined to the trough", "Trough", "Nose")
    b("solid.cylinder", diameter="od+10 mm", height="lead+60 mm", base=[0, 0, "trough_end"], operation="cut", targets=["Trough"], name="Trough end cut flat")
    # the outer edge of the cut face is broken all round (the inner edge, over which the water pours, stays sharp): the wall with a 45 deg chamfer,
    # the thin 45 deg edge of the floor, which runs from the wall to the core in a spiral, with a facet 0.4 mm high
    b.sketch("End chamfer section", AXIAL, line([["od/2-0.4 mm", "trough_end+0.1 mm"], ["od/2-0.4 mm", "trough_end"], ["od/2+2 mm", "trough_end-2.4 mm"], ["od/2+2 mm", "trough_end+0.1 mm"]], True))
    b("solid.revolve", sketch="End chamfer section", axis="Z", operation="cut", targets=["Trough"], name="Trough end, wall edge broken")
    turn = lambda u: f"((trough_end-{u:g} mm)/lead*360 deg)"; ring = lambda u, r: [f"({r})*cos({turn(u)})", f"({r})*sin({turn(u)})"]; U = [12-12*i/24 for i in range(25)]          # u = height of the floor edge above its root
    b.sketch("End facet outline", level("trough_end+0.3 mm"), line([ring(u, f"core_d/2+{u:g} mm-0.4 mm") for u in U]+[ring(u, f"core_d/2+{u:g} mm+2.5 mm") for u in reversed(U)], True))
    b("solid.extrude", sketch="End facet outline", distance="1 mm", direction="negative", operation="cut", targets=["Trough"], name="Trough end, floor edge blunted")
    y2, z1, z2 = "11 mm", "od/2-core_d/2+2 mm", "(lip_top+0.2 mm+0.11*lead)"                                      # scoop: the leading corner of wall and lip rounded off in one curve
    b.sketch("Scoop curve", {"origin": [5, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, line([[fix(y2), z2], [fix(y2), f"{z2}+0.8 mm"], [fix("-3 mm"), f"{z2}+0.8 mm-0.33*14 mm"], [fix("-3 mm"), z1], [fix("0 mm"), z1]]),
             conic([fix("0 mm"), z1], [fix("0 mm"), f"{z2}-0.33*{y2}"], [fix(y2), z2], 0.42))
    b("solid.extrude", sketch="Scoop curve", distance="od/2", operation="new", name="Scoop cutter", body_name="Scoop")
    b("solid.cylinder", diameter="core_d+8.4 mm", height="80 mm", base=[0, 0, 0], operation="cut", targets=["Scoop"], name="Scoop cutter clears the core")
    b.combine("Scoop rounded", "Trough", "Scoop", "cut")
    b.combine("Trough joined to the shaft", "Schraube", "Trough")
    b.stage("Screw: crank")                                                                                      # a bent rod, 45 deg at most, that tapers from journal to handle
    a, h = "bend_r*(1-cos(45 deg))", "bend_r*sin(45 deg)"; d = f"(crank_r-2*{a})"; z4 = f"crank_s+2*{h}+{d}"
    p1, p2, p3, p4 = [0, "crank_s"], [a, f"crank_s+{h}"], [f"crank_r-{a}", f"crank_s+{h}+{d}"], ["crank_r", z4]
    b.sketch("Crank path", AXIAL, arc(["bend_r", "crank_s"], p1, p2, cw=True), line([p2, p3]), arc(["crank_r-bend_r", z4], p3, p4), line([p4, ["crank_r", f"{z4}+handle_len"]]))
    b.sketch("Crank section", "XY", ("circle.center", {"center": [0, 0], "diameter": "journal_d"}), offset="crank_s")
    b("solid.sweep", sketch="Crank section", path_sketch="Crank path", path=["a1", "l1", "a2", "l2"], scale="handle_d/journal_d", operation="join", targets=["Schraube"], name="Crank")
    b("solid.fillet", edges=[[b.num("crank_r+handle_d/2"), 0, b.num(f"{z4}+handle_len")]], radius="4 mm", body="Schraube", name="Handle top rounded")
    lf, s0 = "(lock_w/2)", "bearing_s"                                                                          # two flats, parallel to the crank: with the crank up or down the journal passes the lips
    b.sketch("Lock flats section", {"origin": [0, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, *(line([[f"{k}{lf}", f"{s0}-1.2 mm"], [f"{k}{lf}", f"{s0}+4.8 mm"], [f"{k}({lf}+3 mm)", f"{s0}+7.8 mm"], [f"{k}({lf}+8 mm)", f"{s0}+7.8 mm"], [f"{k}({lf}+8 mm)", f"{s0}-1.2 mm"]], True) for k in ("", "-")))
    b("solid.extrude", sketch="Lock flats section", distance="core_d+4 mm", direction="symmetric", operation="cut", targets=["Schraube"], name="Lock flats")
    b("body.print_face", body="Schraube", point=[0, 0, -b.num("low_len")])


# ================================================================ assembly, housekeeping, export
def assembly(b):
    """screw in its place, free to turn about its axis"""
    b("component.activate", component="root"); b("occurrence.ground", occurrence="Becken:1", grounded=True)
    h = b.num("axis_h"); b("occurrence.move", occurrence="Schraube:1", space="world", axis=[0, 1, 0], angle="55 deg", origin=[0, 0, 0], translate=[0, 0, h])
    o = lambda name: {"occurrence": name, "point": [0, 0, h], "z": [CA, 0, SA]}
    b("joint.create", type="revolute", name="Crank turns the screw", flip=True, a=o("Becken:1"), b=o("Schraube:1"))
    b("material.assign", bodies=["Becken", "Schraube"], material="PLA")
    b("appearance.assign", bodies=["Becken"], color="#2f7f8f"); b("appearance.assign", bodies=["Schraube"], color="#f2a33a")

def run(commands, out, save, source=None):
    """runs a command list, reports failures, warnings and open sketches; returns the results"""
    js, rj = out/"commands.tmp.json", out/"results.tmp.json"; js.write_text(json.dumps({"commands": commands})); rj.unlink(missing_ok=True)
    p = subprocess.run([SC, "run", str(js), "--save", str(save), "--results", "--json-out", str(rj)]+(["--in", str(source)] if source else []), capture_output=True, text=True)
    R = json.loads(rj.read_text()) if rj.exists() else {}; results = R.get("results", []) if isinstance(R, dict) else R; notes = 0
    if isinstance(R, dict) and R.get("error"): raise SystemExit("step {step} ({command}): {error}".format(**R["error"]))
    if p.returncode: raise SystemExit(p.stderr[-1500:])
    for q, c in zip(results, commands):
        if not isinstance(q, dict) or c["command"].startswith("file.export"): continue                       # an export only warns about narrow mesh triangles
        if q.get("warning") or q.get("warnings"): notes += 1; print("warning:", c["command"], c["params"].get("name", ""), q.get("warning") or q.get("warnings"))
        if c["command"] == "sketch.solve" and (q.get("dof") or q.get("status") != "solved"): notes += 1; print("sketch not fully defined:", q)
    js.unlink(); rj.unlink(); return results, notes

def finish(b, out, sc):
    """names, folders, parameter groups, a study that turns the crank; then the meshes in print orientation"""
    c = [("timeline.rename", {"feature": f"Combine{i}", "name": name}) for i, name in enumerate(b.combines, 1)]+[("timeline.group", {"name": name, "features": f}) for name, f in b.stages]
    c += [("parameters.group.create", {"name": g}) for g, _ in PARAMETERS]
    c += [("motion.study", {"name": "Pumping, one turn", "steps": 60, "keys": [{"joint": "Crank turns the screw", "points": [[0, 0], [60, -360]]}]}), ("browser.visibility", {"folder": "sketches", "visible": False}),
          ("document.metadata.set", {"values": {"description": "Hand-cranked Archimedean screw pump, two printed parts: Schraube (screw with crank) and Becken (basin with bowl and brook). Turn clockwise seen from the crank."}})]
    results, n = run([{"command": k, "params": p} for k, p in c], out, sc, sc); ids = [q["group"]["id"] for q in results if isinstance(q, dict) and isinstance(q.get("group"), dict)]
    c = [("parameters.group.assign", {"name": r[0], "group": i}) for i, (_, rows) in zip(ids, PARAMETERS) for r in rows]
    c += [("file.export", {"path": str(out/"stl"/f"{q}.stl"), "bodies": [q], "lay_on_print_faces": True, "quality": "fine"}) for q in ("Becken", "Schraube")]
    c += [("file.export", {"path": str(out/"step"/f"{q}.step"), "bodies": [q]}) for q in ("Becken", "Schraube")]
    return n+run([{"command": k, "params": p} for k, p in c], out, sc, sc)[1]

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; out = pathlib.Path(args[0] if args else pathlib.Path(__file__).resolve().parent).resolve(); sc = out/f"{DESIGN}.sc"
    for d in (out, out/"stl", out/"step"): d.mkdir(parents=True, exist_ok=True)
    before = sc.read_bytes() if sc.exists() else None
    b = Build(); parameters(b); basin_walls(b); bowl_and_brook(b); upper_bearing(b); lower_bearing(b); basin_details(b); screw(b)
    stop = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--before=")), None)
    if stop: run(b.c[:next(i for i, q in enumerate(b.c) if q["params"].get("name") == stop)], out, sc); raise SystemExit(f"built up to {stop}")
    assembly(b); notes = run(b.c, out, sc)[1]+finish(b, out, sc)
    if before: sc.with_name(sc.name+".bak").write_bytes(before)      # the design as it was; SolidCraft's own backup only holds the state before its last save
    m = json.loads(subprocess.run([SC, "eval", "--in", str(sc)], capture_output=True, text=True).stdout)["bodies"]
    for q in m: print(f"{q['name']}: closed {q['closed']}, {q['kernel']['shells']} shell, {q['volume_mm3']/1000:.2f} cm3")
    print(f"done, {notes} warnings: {sc}")
