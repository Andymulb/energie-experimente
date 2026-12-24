#!/usr/bin/env python3
"""Builds "Wasserkraftwerk - Wasserrad": drive shaft, clamping nut, generator pinion, wheel hub.

usage: python3 build.py [OUTPUT_FOLDER]        (default: the folder of this script)

Standard library only. Writes the SolidCraft design (.sc), one STL per part in print orientation and one STEP per part as modelled.
World frame = frame of the test bench: x across (+x = generator side), y along, z up, table at z 0, wheel axis parallel to x through y 84, z 102."""
import json, os, pathlib, subprocess, sys, time
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

SC = find_apps.solidcraft()
KIT = "Wasserkraftwerk - Wasserrad"
PRINTED = ["Antriebswelle", "Spannmutter", "Zahnrad Generator", "Nabe"]
BOUGHT = ["Achse 4 mm", "CD generatorseitig (Kaufteil)", "CD mutterseitig (Kaufteil)"]

C = []                                   # the command script
def cmd(command, /, **params): C.append({"command": command, "params": params})
def group(title, start):                 # timeline folder around everything built since `start`
    cmd("timeline.group", name=title, features=FEAT[start:])

# ---------------------------------------------------------------- parameters
A, B, D, G = "1 Change these", "2 Interfaces with the bench (keep)", "3 Shape details", "4 Gear calculation (follows)"
for g in (A, B, D, G): cmd("parameters.group.create", name=g)
def par(g, name, expr, comment, unit=None, fav=False):
    p = dict(name=name, expression=expr, comment=comment)
    if unit is not None: p["unit"] = unit
    if fav: p["favorite"] = True
    cmd("parameters.add", **p); cmd("parameters.group.assign", name=name, group=(A, B, D, G).index(g) + 1)

par(A, "wheel_w", "25 mm", "Clear distance between the two CDs = length of the hub body. 20 to 30 mm. Hub, drive shaft and nut follow.", fav=True)
par(A, "axle_d", "4 mm", "Diameter of the bought stainless rod. 3, 4 or 5 mm. The slots of the basin must match (its parameter axle_d).", fav=True)
par(A, "axle_fit", "-0.05 mm", "Press fit of the rod in the gear: diameter over the three crush ribs minus axle_d. -0.15 (very tight) to 0.15 (loose). Printed holes come out another 0.1 to 0.2 smaller.", fav=True)
par(A, "motor_shaft_d", "2 mm", "Diameter of the motor shaft. 2.0 or 1.5 mm.", fav=True)
par(A, "pinion_fit", "0.05 mm", "Press fit of the pinion: width across flats of the hexagonal bore minus motor_shaft_d. -0.05 (tight) to 0.20 (loose).", fav=True)
par(A, "gear_module", "1.25 mm", "Tooth size of both gears. 1.0 to 1.5 mm. Number of teeth and profile shift of the big gear follow, the centre distance stays.", fav=True)
par(A, "mesh_gap", "0.4 mm", "Room between the teeth of the two gears, 0.25 to 0.55 mm. The axes stay where they are, only the big gear gets slimmer. Larger if the gears run stiff.", fav=True)
par(A, "pinion_teeth", "12", "Teeth of the generator pinion, whole number 12 to 16. More teeth = less speed at the generator. Below 12 the teeth are undercut.", unit="", fav=True)
par(A, "thread_play", "0.14 mm", "Radial play of the clamping thread per part, 0.10 to 0.20 mm. Larger if the nut runs stiff.", fav=True)
par(A, "hub_play", "0.5 mm", "Bore of the hub minus mandrel diameter, 0.3 to 0.7 mm. Larger if the wheels do not slide on easily.", fav=True)
par(A, "nut_d", "29 mm", "Diameter of the nut over its six grip lobes, 27 to 36 mm.", fav=True)

par(B, "axis_y", "84 mm", "Wheel axis, y in the bench frame. Interface.")
par(B, "axis_z", "102 mm", "Wheel axis, height above the table. Interface.")
par(B, "gen_y", "123 mm", "Generator axis, y in the bench frame. Interface.")
par(B, "pad_x", "45.5 mm", "Thrust pads of the basin stand at x = +-45.5. The gear leans on the pad before it can reach the motor (its front stands at x = 46.4). Interface.")
par(B, "side_play", "1 mm", "Side play of the wheel on each side, 0.8 to 1.5 mm. Thick CDs and glue under a CD use up part of it.")
par(B, "gear_w", "7 mm", "Face width of the big gear.")
par(B, "pinion_x2", "45.5 mm", "Motor-side face of the pinion (the motor face stands at x = 46.4).")
par(B, "pinion_w", "9 mm", "Face width of the pinion, 2 mm more than the big gear: with a side play of 1 mm the teeth always meet over their full width.")
par(B, "axle_len", "112 mm", "Length of the rod. Interface.")
par(B, "cd_t", "1.2 mm", "Thickness of one CD in the drawing. The nut clamps everything from 0.7 to 2.2 mm without a change here.")
par(B, "cd_d", "120 mm", "Diameter of a CD (standard).")
par(B, "cd_hole", "15 mm", "Centre hole of a CD (standard 15.0 to 15.1 mm).")
par(B, "ring_di", "16.4 mm", "Flat clamping rings on flange and nut, inner diameter. Close to the CD hole: the CD is not bent where it sits on the cone of the hub.")
par(B, "ring_do", "24 mm", "Flat clamping rings on flange and nut, outer diameter.")

par(D, "mandrel_d", "10 mm", "Mandrel that carries the wheel, 10 to 12 mm. Thread, nut and hub follow. 10 leaves the hub a foot that sticks to the bed.")
par(D, "thread_pitch", "3 mm", "Distance from thread to thread. Two starts: one turn moves the nut twice this far.")
par(D, "thread_starts", "2", "Number of thread starts, 1 or 2. Two = the nut is tight after about one turn.", unit="")
par(D, "thread_depth", "1 mm", "Depth of the trapezoidal thread with 45 deg flanks, a third of the pitch.")
par(D, "mandrel_end", "wheel_w/2 + 13.5 mm", "Tip of the mandrel, distance from the wheel plane.")
par(D, "flange_x", "wheel_w/2 + cd_t", "Outer face of the CD = clamping face of flange and nut, distance from the wheel plane.")
par(D, "flange_d", "26 mm", "Diameter of the clamping flange on the drive shaft.")
par(D, "tube_d", "14 mm", "Diameter of the shaft between flange and gear.")
par(D, "recess_d", "ring_di - 0.6 mm", "Recess inside the clamping rings, room for the hub end and for drops of glue.")
par(D, "recess_t", "1.4 mm", "Depth of this recess.")
par(D, "gear_x2", "pad_x - side_play", "Outer face of the big gear and of the nut, distance from the wheel plane.")
par(D, "gear_x1", "gear_x2 - gear_w", "Inner face of the big gear.")
par(D, "spokes", "6", "Spokes of the big gear, whole number 5 to 8.", unit="")
par(D, "spoke_w", "3 mm", "Width of a spoke.")
par(D, "rim_t", "2.4 mm", "Rim of the big gear below the teeth.")
par(D, "gear_hub_d", "20 mm", "Solid centre of the big gear.")
par(D, "window_r", "2 mm", "Corner radius of the openings between the spokes.")
par(D, "bed_ch", "0.4 mm", "45 deg chamfer on edges that lie on the print bed.")
par(D, "tooth_ch", "0.3 mm", "The same on the tooth flanks: takes away the flare of the first layer.")
par(D, "bore_play", "0.5 mm", "Bore around the rod minus axle_d, away from the ribs.")
par(D, "axle_guide", "0.15 mm", "Three short guide ribs below the thread: this much wider (diameter) than the crush ribs in the gear, 0.1 to 0.25 mm. They only centre the rod and follow axle_fit. Keep them loose, the wall is thinner there.")
par(D, "spigot_d", "cd_hole - 0.25 mm", "Ends of the hub that centre the CDs.")
par(D, "spigot_l", "1.1 mm", "Length of these ends, not more than the thinnest CD.")
par(D, "nut_grip", "14 mm", "Length of the grip of the nut, 12 to 16 mm.")
par(D, "boss_d", "7.5 mm", "Recess in the pinion for the bearing boss of the motor: diameter.")
par(D, "boss_t", "1.6 mm", "Recess in the pinion for the bearing boss of the motor: depth.")
par(D, "hub_flange_d", "22 mm", "Diameter of the two hub flanges, 20 to 26 mm.")
par(D, "hub_wall", "1.3 mm", "Wall of the hub between its two flanges.")
par(D, "hub_notches", "6", "Notches in the hub flanges for drops of glue. They also mark the places of the blades. Whole number 3 to 8.", unit="")

par(G, "centre_distance", "gen_y - axis_y", "Distance of the two axes, fixed by the bench.")
par(G, "tooth_thinning", "0.15 mm", "Every tooth is thinner than nominal by this much, on both gears.")
par(G, "alpha", "20 deg", "Pressure angle.")
par(G, "gear_teeth", "floor(2*(centre_distance - 0.2 mm)/gear_module) - pinion_teeth", "Teeth of the big gear: as many as fit the centre distance.", unit="")
par(G, "alpha_w", "acos(gear_module*(pinion_teeth + gear_teeth)*cos(alpha)/(2*(centre_distance - mesh_gap)))", "Working pressure angle.", unit="deg")
par(G, "shift_pinion", "0.3", "Profile shift of the pinion, avoids undercut at 12 teeth.", unit="")
par(G, "shift_gear", "(pinion_teeth + gear_teeth)*((tan(alpha_w) - alpha_w/(1 rad)) - (tan(alpha) - alpha/(1 rad)))/(2*tan(alpha)) - shift_pinion", "Profile shift of the big gear that makes the pair fit the centre distance.", unit="")
par(G, "tip_extra", "0.15 mm", "Extra tooth height of the big gear, wins back overlap lost by mesh_gap. With more than 0.15 the tips can touch the root of the pinion.")

def gear_parameters(k, teeth, shift, tip, what):
    """Rack-generated involute tooth: radii, involute and root fillet (trochoid) in closed form."""
    q = lambda n, e, c, u=None: par(G, k+n, e, f"{what}: {c}", unit=u)
    q("r", f"gear_module*{teeth}/2", "pitch radius"); q("rb", f"{k}r*cos(alpha)", "base radius")
    q("ra", f"{k}r + gear_module*(1 + {shift}){tip}", "tip radius"); q("hf", f"gear_module*(1.25 - {shift})", "tooth depth below the pitch circle"); q("rf", f"{k}r - {k}hf", "root radius")
    q("rho", "0.38*gear_module", "tip radius of the cutter"); q("hc", f"{k}hf - {k}rho", "depth of the cutter's tip centre")
    q("ep", f"pi*gear_module/4 + tooth_thinning/2 - {shift}*gear_module*tan(alpha)", "half tooth space at the pitch circle")
    q("ec", f"{k}ep - {k}hc*tan(alpha) - {k}rho/cos(alpha)", "offset of the cutter's tip centre")
    q("beta", f"{k}ep/{k}r - (tan(alpha) - alpha/(1 rad))", "half angle of the space at the base circle, rad", "")
    q("t0", f"tan(alpha) - ({k}hc/sin(alpha) + {k}rho)/{k}rb", "start of the involute, rad", ""); q("t2", f"sqrt((({k}ra + 0.8 mm)/{k}rb)^2 - 1)", "end of the involute, 0.8 mm outside the tip, rad", "")
    q("u1", f"{k}hc/tan(alpha)/(1 mm)", "end of the root fillet", "")
gear_parameters("g_", "gear_teeth", "shift_gear", " + tip_extra", "Big gear")
gear_parameters("p_", "pinion_teeth", "shift_pinion", "", "Pinion")

# ---------------------------------------------------------------- sketch helpers
FEAT = []                                # every timeline feature in order
def axial(name, points, axis_y="axis_y"):
    """Closed outline in the axial plane: first coordinate = world x, second = radius."""
    cmd("sketch.create", plane={"origin": [0, axis_y, "axis_z"], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=name)
    cmd("sketch.line", points=points, closed=True); cmd("sketch.solve"); cmd("sketch.finish"); FEAT.append(name)
def cross(name, x, axis_y="axis_y"):
    """Opens a sketch across the axis at world x: sketch x = world y, sketch y = world z, normal +x."""
    cmd("sketch.create", plane={"origin": [x, axis_y, "axis_z"], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, name=name); FEAT.append(name)
def done(): cmd("sketch.solve"); cmd("sketch.finish")
def feat(command, name, /, **p): cmd(command, name=name, **p); FEAT.append(name)
def axis(y="axis_y"): return {"origin": [0, y, "axis_z"], "dir": [1, 0, 0]}
def revolve(sketch, name, op, body, **p):
    feat("solid.revolve", name, sketch=sketch, axis="x", operation=op, **({"body_name": body} if op == "new" else {"targets": [body]}), **p)
def pattern(names, count, name, y="axis_y"): feat("solid.pattern.circular", name, features=names, axis=axis(y), count=count)

def tooth_space(k, turn, name, plane_x, y):
    """One tooth space (involutes, trochoid root fillets, root arc), its middle turned clockwise from +z by `turn`."""
    cross(name, plane_x, y); q = "(1 rad)"
    for s, d in (("", "+"), ("-", "-")):                                   # right and left involute flank
        a = f"(({k}beta + t)*{q} {d} ({turn}))"
        cmd("sketch.equation_curve", x=f"{s}{k}rb*(sin{a} - t*cos{a})", y=f"{k}rb*(cos{a} + t*sin{a})", start=f"{k}t0", end=f"{k}t2", tolerance=0.002)
    f = f"(1 + {k}rho/(1 mm)/sqrt(t^2 + ({k}hc/(1 mm))^2))"; qx, qy = f"(t*(1 mm)*{f})", f"({k}r - {k}hc*{f})"
    for s, d in (("", "-"), ("-", "+")):                                   # right and left root fillet
        a = f"((t*(1 mm) - {k}ec)/{k}r*{q} {d} ({turn}))"
        cmd("sketch.equation_curve", x=f"{s}({qx}*cos{a} - {qy}*sin{a})", y=f"{qx}*sin{a} + {qy}*cos{a}", start="0", end=f"{k}u1", tolerance=0.002)
    cmd("sketch.arc.center_point", center=[0, 0], start="s3.start", end="s4.start"); cmd("sketch.line", points=["s1.end", "s2.end"]); done()
def tooth_space_polygon(k, turn, name, plane_x, y):
    """The same space as a coarse polygon, 0.1 mm smaller: start of the 45 deg bed chamfer."""
    cross(name, plane_x, y); q, d = "(1 rad)", "0.1 mm"; P = []
    for s, w in ((1, "+"), (-1, "-")):
        side = []
        for u in ("0", f"0.4*{k}u1"):
            f = f"(1 + {k}rho/(1 mm)/sqrt(({u})^2 + ({k}hc/(1 mm))^2))"; qx, qy = f"(({u})*(1 mm)*{f})", f"({k}r - {k}hc*{f} + {d})"
            a = f"((({u})*(1 mm) - {k}ec)/{k}r*{q} {'-' if s > 0 else '+'} ({turn}))"; side.append([f"{'' if s > 0 else '-'}({qx}*cos{a} - {qy}*sin{a})", f"{qx}*sin{a} + {qy}*cos{a}"])
        for t in (f"{k}t0", f"(({k}t0 + {k}t2)/2)", f"{k}t2"):
            a = f"(({k}beta - {d}/{k}rb + {t})*{q} {w} ({turn}))"; side.append([f"{'' if s > 0 else '-'}{k}rb*(sin{a} - {t}*cos{a})", f"{k}rb*(cos{a} + {t}*sin{a})"])
        P += side if s > 0 else side[::-1]
    cmd("sketch.line", points=P, closed=True); done()

def lobes(name, x, r, depth, count, power, outer):
    """Ring between a wavy outline and a circle outside it: cuts smooth grip lobes or notches."""
    cross(name, x); w = f"({r} - {depth}*((1 + cos({count}*t*(1 rad)))/2)^{power})"
    cmd("sketch.equation_curve", x=f"{w}*cos(t*(1 rad))", y=f"{w}*sin(t*(1 rad))", start="0", end="360 deg", tolerance=0.005)
    cmd("sketch.circle.center", center=[0, 0], radius=outer); done()

# ================================================================ 1 drive shaft
n0 = len(FEAT); B1 = "Antriebswelle"
axial("Gear blank section", [["gear_x1", "0 mm"], ["gear_x1", "g_ra - 0.5 mm"], ["gear_x1 + 0.5 mm", "g_ra"], ["gear_x2 - 0.5 mm", "g_ra"], ["gear_x2", "g_ra - 0.5 mm"], ["gear_x2", "0 mm"]])
revolve("Gear blank section", "Gear blank", "new", B1)
TURN = "90 deg - 180 deg/gear_teeth"      # a tooth points at the pinion
tooth_space("g_", TURN, "Gear tooth space", "gear_x1", "axis_y"); tooth_space_polygon("g_", TURN, "Gear tooth space, bed chamfer", "gear_x2", "axis_y")
feat("solid.extrude", "Gear tooth cut", sketch="Gear tooth space", distance="gear_w + 2 mm", start_offset="-1 mm", operation="cut", targets=[B1])
feat("solid.extrude", "Gear tooth bed chamfer", sketch="Gear tooth space, bed chamfer", distance="tooth_ch + 0.3 mm", start_offset="-tooth_ch - 0.1 mm", taper="45 deg", operation="cut", targets=[B1])
pattern(["Gear tooth cut", "Gear tooth bed chamfer"], "gear_teeth", "Gear teeth")

# openings between the spokes: 2 arcs, 2 straight sides, 4 corner arcs, all points in closed form
W = {"R": "(g_rf - rim_t)", "ri": "(gear_hub_d/2)", "h": "(spoke_w/2)", "f": "window_r"}
def window(name, x):
    R, ri, h, f = W["R"], W["ri"], W["h"], W["f"]; so = f"sqrt(({R} - {f})^2 - ({h} + {f})^2)"; si = f"sqrt(({ri} + {f})^2 - ({h} + {f})^2)"
    cross(name, x); an = "(180 deg/spokes)"
    def pt(s, n, side, k="1"):          # s along the spoke, n away from it; side = +1 right, -1 left
        X, Y = f"({s}*sin{an} - ({n})*cos{an})*{k}", f"({s}*cos{an} + ({n})*sin{an})*{k}"; return [X if side > 0 else f"-({X})", Y]
    o = {}
    for sd in (1, -1):
        o[sd] = dict(Co=pt(so, f"{h} + {f}", sd), T1=pt(so, h, sd), T2=pt(so, f"{h} + {f}", sd, f"{R}/({R} - {f})"), Ci=pt(si, f"{h} + {f}", sd), T3=pt(si, h, sd), T4=pt(si, f"{h} + {f}", sd, f"{ri}/({ri} + {f})"))
    r, l = o[1], o[-1]
    cmd("sketch.arc.center_point", center=[0, 0], start=r["T2"], end=l["T2"])                               # a1 outer arc
    cmd("sketch.arc.center_point", center=l["Co"], start="a1.end", end=l["T1"])                             # a2
    cmd("sketch.line", points=["a2.end", l["T3"]])                                                          # l1
    cmd("sketch.arc.center_point", center=l["Ci"], start="l1.end", end=l["T4"])                             # a3
    cmd("sketch.arc.center_point", center=[0, 0], start="a3.end", end=r["T4"], clockwise=True)              # a4 inner arc
    cmd("sketch.arc.center_point", center=r["Ci"], start="a4.end", end=r["T3"])                             # a5
    cmd("sketch.line", points=["a5.end", r["T1"]])                                                          # l2
    cmd("sketch.arc.center_point", center=r["Co"], start="l2.end", end="a1.start"); done()                  # a6
window("Spoke opening", "gear_x1")
feat("solid.extrude", "Opening cut", sketch="Spoke opening", distance="gear_w + 2 mm", start_offset="-1 mm", operation="cut", targets=[B1])
feat("solid.extrude", "Opening bed chamfer", sketch="Spoke opening", distance="bed_ch + 0.3 mm", start_offset="gear_w - bed_ch", taper="45 deg", operation="cut", targets=[B1])
feat("solid.extrude", "Opening inner chamfer", sketch="Spoke opening", distance="bed_ch + 0.3 mm", start_offset="bed_ch", direction="negative", taper="45 deg", operation="cut", targets=[B1])
pattern(["Opening cut", "Opening bed chamfer", "Opening inner chamfer"], "spokes", "Openings")

# shaft: hub cone, tube, flange with clamping ring and recess, mandrel with tip chamfer (up in print = towards -x)
axial("Shaft section", [["gear_x1 + 1 mm", "0 mm"], ["gear_x1 + 1 mm", "tube_d/2 + 1.5 mm"], ["gear_x1", "tube_d/2 + 1.5 mm"], ["gear_x1 - 1.5 mm", "tube_d/2"],
    ["flange_x + 2 mm + (flange_d - tube_d)/2", "tube_d/2"], ["flange_x + 2 mm", "flange_d/2"], ["flange_x + (flange_d - ring_do)/2", "flange_d/2"], ["flange_x", "ring_do/2"], ["flange_x", "ring_di/2"],
    ["flange_x + (ring_di - recess_d)/2", "recess_d/2"], ["flange_x + recess_t", "recess_d/2"], ["flange_x + recess_t", "mandrel_d/2 + 1 mm"], ["flange_x + recess_t - 1 mm", "mandrel_d/2"],
    ["-(wheel_w/2 + 0.5 mm)", "mandrel_d/2"], ["-(wheel_w/2 + 0.5 mm) - thread_play", "mandrel_d/2 - thread_play"], ["-mandrel_end + thread_depth + 0.2 mm", "mandrel_d/2 - thread_play"], ["-mandrel_end", "mandrel_d/2 - thread_play - thread_depth - 0.2 mm"], ["-mandrel_end", "0 mm"]])
revolve("Shaft section", "Shaft with flange and mandrel", "join", B1)

# clamping thread, two starts, right hand: groove section swept along the helix, runs in from outside the tip
def groove(name, x0, r_floor, r_open, way):
    """Trapezoid groove, floor 1/6 pitch wide at r_floor, 45 deg flanks out to r_open; way = +1 opens outwards (male), -1 inwards (female)."""
    w = f"(({r_open}) - ({r_floor}))" if way > 0 else f"(({r_floor}) - ({r_open}))"
    axial(name, [[f"{x0} - thread_pitch/12", r_floor], [f"{x0} + thread_pitch/12", r_floor], [f"{x0} + thread_pitch/12 + {w}", r_open], [f"{x0} - thread_pitch/12 - {w}", r_open]])
def helix(sketch, name, length, body, direction=1):
    feat("solid.coil", name, sketch=sketch, axis=[direction, 0, 0], base=["0 mm", "axis_y", "axis_z"], pitch="thread_pitch*thread_starts", revolutions=f"({length})/(thread_pitch*thread_starts)", operation="cut", targets=[body])
    cmd("browser.visibility", items=[sketch], visible=False)          # a coil leaves its sketch visible
groove("Male thread groove section", "(-mandrel_end - thread_pitch/2)", "mandrel_d/2 - thread_play - thread_depth", "mandrel_d/2 - thread_play + 0.6 mm", 1)
helix("Male thread groove section", "Male thread groove", "mandrel_end - wheel_w/2 - 0.5 mm", B1)
pattern(["Male thread groove"], "thread_starts", "Male thread")

# bore for the rod with entry chamfers
feat("solid.cylinder", "Rod bore", diameter="axle_d + bore_play", height="gear_x2 + mandrel_end + 2 mm", base=["-mandrel_end - 1 mm", "axis_y", "axis_z"], axis=[1, 0, 0], operation="cut", targets=[B1])
feat("solid.cone", "Rod bore chamfer, gear side", radius="(axle_d + bore_play)/2 - 0.3 mm", top_radius="(axle_d + bore_play)/2 + 1.1 mm", height="1.4 mm", base=["gear_x2 - 0.9 mm", "axis_y", "axis_z"], axis=[1, 0, 0], operation="cut", targets=[B1])
feat("solid.cone", "Rod bore chamfer, mandrel side", radius="(axle_d + bore_play)/2 - 0.3 mm", top_radius="(axle_d + bore_play)/2 + 1.1 mm", height="1.4 mm", base=["-mandrel_end + 0.9 mm", "axis_y", "axis_z"], axis=[-1, 0, 0], operation="cut", targets=[B1])
# the rod is held by three crush ribs inside the gear, where the wall is thick; three short ribs below the thread only guide it, nothing presses on the thin threaded end
RB = "(axle_d + bore_play)/2 + 0.3 mm"
for what, x0, r, flat in (("Crush rib", "gear_x2 - 10 mm", "(axle_d + axle_fit)/2", "6 mm"), ("Guide rib", "-wheel_w/2", "(axle_d + axle_fit + axle_guide)/2", "2 mm")):
    axial(f"{what} section", [[x0, RB], [f"{x0} + 1 mm", r], [f"{x0} + 1 mm + {flat}", r], [f"{x0} + 2 mm + {flat}", RB]])
    revolve(f"{what} section", what, "join", B1, angle="18 deg", direction="symmetric")
    pattern([what], 3, f"{what}s")
group("Antriebswelle", n0)

# ================================================================ 2 clamping nut, clamping face at x = -flange_x (lies on the bed)
n0 = len(FEAT); B2 = "Spannmutter"
nx = lambda s: f"-flange_x - ({s})"      # s = distance from the clamping face
LN = "(gear_x2 - flange_x)"; RI, RD = "(mandrel_d/2 - thread_depth + thread_play)", "(axle_d/2 + 0.5 mm)"; NE, SL = "4.5 mm", f"({LN} - 6.2 mm)"
TE = "(mandrel_end - flange_x + 1.5 mm)"  # end of the thread chamber, 1.5 mm behind the mandrel tip
RX, TR = "(mandrel_d/2 + thread_play + 0.1 mm)", "(mandrel_end - flange_x - thread_depth - 0.4 mm)"  # relief behind the thread: thin discs still clamp
RC = f"({RX} + {TE} - nut_grip + 3 mm)"
axial("Nut section", [[nx("0 mm"), "ring_di/2"], [nx("0 mm"), "ring_do/2"], [nx("(nut_d - ring_do)/2 + 0.3 mm"), "nut_d/2 + 0.3 mm"], [nx("nut_grip - (nut_d - ring_do)/2 - 0.3 mm"), "nut_d/2 + 0.3 mm"], [nx("nut_grip"), "ring_do/2"],
    [nx("nut_grip"), RC], [nx(f"nut_grip + {RC} - {NE}"), NE], [nx(f"{SL} - 3.5 mm"), NE], [nx(SL), "8 mm"], [nx(f"{SL} + 0.6 mm"), "8 mm"], [nx(f"{SL} + 4.1 mm"), NE], [nx(f"{LN} - 0.6 mm"), NE], [nx(LN), "3.9 mm"],
    [nx(LN), f"{RD} + 0.4 mm"], [nx(f"{LN} - 0.4 mm"), RD], [nx(f"{TE} + {RX} - {RD}"), RD], [nx(TE), RX], [nx(f"{TR} + {RX} - {RI}"), RX], [nx(TR), RI], [nx(f"recess_t + recess_d/2 - {RI}"), RI], [nx("recess_t"), "recess_d/2"], [nx("(ring_di - recess_d)/2"), "recess_d/2"]])
revolve("Nut section", "Nut body", "new", B2)
lobes("Grip outline", nx("0 mm"), "nut_d/2", "min(2.6 mm, (nut_d - ring_do)/2 - 0.2 mm)", 6, 1, "nut_d/2 + 3 mm")
feat("solid.extrude", "Grip lobes", sketch="Grip outline", distance="nut_grip + 2 mm", start_offset="-nut_grip - 1 mm", operation="cut", targets=[B2])
groove("Female thread groove section", "(-mandrel_end)", "mandrel_d/2 + thread_play", f"{RI} - 0.6 mm", -1)    # half a pitch off the male groove: the ridge of the mandrel stands in it
helix("Female thread groove section", "Female thread groove", f"{TE} - thread_pitch/2 - recess_t", B2)
pattern(["Female thread groove"], "thread_starts", "Female thread")
group("Spannmutter", n0)

# ================================================================ 3 generator pinion, bed side = wheel side
n0 = len(FEAT); B3 = "Zahnrad Generator"; PX = "(pinion_x2 - pinion_w)"
axial("Pinion blank section", [[PX, "0 mm"], [PX, "p_ra - 0.5 mm"], [f"{PX} + 0.5 mm", "p_ra"], ["pinion_x2 - 0.5 mm", "p_ra"], ["pinion_x2", "p_ra - 0.5 mm"], ["pinion_x2", "0 mm"]], "gen_y")
revolve("Pinion blank section", "Pinion blank", "new", B3)
tooth_space("p_", "-90 deg", "Pinion tooth space", PX, "gen_y"); tooth_space_polygon("p_", "-90 deg", "Pinion tooth space, bed chamfer", PX, "gen_y")
feat("solid.extrude", "Pinion tooth cut", sketch="Pinion tooth space", distance="pinion_w + 2 mm", start_offset="-1 mm", operation="cut", targets=[B3])
feat("solid.extrude", "Pinion tooth bed chamfer", sketch="Pinion tooth space, bed chamfer", distance="tooth_ch + 0.3 mm", start_offset="tooth_ch + 0.1 mm", direction="negative", taper="45 deg", operation="cut", targets=[B3])
pattern(["Pinion tooth cut", "Pinion tooth bed chamfer"], "pinion_teeth", "Pinion teeth", "gen_y")
AF = "(motor_shaft_d + pinion_fit)"
cross("Shaft hexagon", PX, "gen_y")
cmd("sketch.line", points=[[f"{AF}/sqrt(3)*cos({30 + 60*i} deg)", f"{AF}/sqrt(3)*sin({30 + 60*i} deg)"] for i in range(6)], closed=True); done()
feat("solid.extrude", "Press bore", sketch="Shaft hexagon", distance="pinion_w + 2 mm", start_offset="-1 mm", operation="cut", targets=[B3])
feat("solid.cylinder", "Recess for the motor boss", diameter="boss_d", height="boss_t + 1 mm", base=["pinion_x2 - boss_t", "gen_y", "axis_z"], axis=[1, 0, 0], operation="cut", targets=[B3])
feat("solid.cone", "Entry of the press bore", radius=f"{AF}/2 - 0.3 mm", top_radius=f"{AF}/2 + 1 mm", height="1.3 mm", base=["pinion_x2 - boss_t - 0.7 mm", "gen_y", "axis_z"], axis=[1, 0, 0], operation="cut", targets=[B3])
feat("solid.cone", "Bed chamfer of the press bore", radius=f"{AF}/2 - 0.3 mm", top_radius=f"{AF}/2 + 1.2 mm", height="1.5 mm", base=[f"{PX} + 0.7 mm", "gen_y", "axis_z"], axis=[-1, 0, 0], operation="cut", targets=[B3])
group("Zahnrad Generator", n0)

# ================================================================ 4 hub, one per child; cone end on the bed
n0 = len(FEAT); B4 = "Nabe"
HX = "(wheel_w/2 + spigot_l + (cd_hole - spigot_d)/2)"; hx = lambda h: f"{HX} - ({h})"           # h = height above the bed
HC, HT = "((hub_flange_d - spigot_d)/2 + 0.3 mm)", "(spigot_l + (cd_hole - spigot_d)/2 + wheel_w)"         # cone width; height of the flat shoulder
HB, HW = "(mandrel_d/2 + hub_play/2)", "(spigot_d/2 - hub_wall)"      # guiding bore at both ends; wider bore between them
axial("Hub section", [[hx("0 mm"), HB + " + 0.2 mm"], [hx("0 mm"), "spigot_d/2 - bed_ch"], [hx("bed_ch"), "spigot_d/2"], [hx("spigot_l"), "spigot_d/2"], [hx(f"spigot_l + {HC}"), "hub_flange_d/2 + 0.3 mm"], [hx(f"spigot_l + {HC} + 0.8 mm"), "hub_flange_d/2 + 0.3 mm"],
    [hx(f"spigot_l + {HC} + 3 mm"), "spigot_d/2"], [hx(f"{HT} - 1.2 mm - {HC}"), "spigot_d/2"], [hx(f"{HT} - 1.2 mm"), "hub_flange_d/2 + 0.3 mm"], [hx(f"{HT} - 0.4 mm"), "hub_flange_d/2 + 0.3 mm"], [hx(HT), "hub_flange_d/2 - 0.1 mm"],
    [hx(HT), "spigot_d/2"], [hx(f"{HT} + spigot_l - 0.4 mm"), "spigot_d/2"], [hx(f"{HT} + spigot_l"), "spigot_d/2 - 0.4 mm"], [hx(f"{HT} + spigot_l"), HB + " + 0.4 mm"], [hx(f"{HT} + spigot_l - 0.4 mm"), HB],
    [hx(f"{HT} - 1.5 mm"), HB], [hx(f"{HT} - 1.5 mm - ({HW} - {HB})"), HW], [hx("3.5 mm"), HW], [hx("3 mm"), HB], [hx("0.2 mm"), HB]])
revolve("Hub section", "Hub body", "new", B4)
lobes("Hub outline", hx("0 mm"), "hub_flange_d/2", "1.7 mm", "hub_notches", 3, "hub_flange_d/2 + 3 mm")
feat("solid.extrude", "Glue notches", sketch="Hub outline", distance=f"{HT} + 4 mm", start_offset=f"-{HT} - 2 mm", operation="cut", targets=[B4])
group("Nabe", n0)

# ================================================================ 5 bought parts, for reference only (never print)
n0 = len(FEAT); R1, R2, R3 = BOUGHT
axial("Rod section", [["-axle_len/2", "0 mm"], ["-axle_len/2", "axle_d/2 - 0.5 mm"], ["-axle_len/2 + 0.5 mm", "axle_d/2"], ["axle_len/2 - 0.5 mm", "axle_d/2"], ["axle_len/2", "axle_d/2 - 0.5 mm"], ["axle_len/2", "0 mm"]])
revolve("Rod section", "Rod", "new", R1)
for nm, x0, tag in ((R2, "wheel_w/2", "generator side"), (R3, "-wheel_w/2 - cd_t", "nut side")):
    cross(f"CD outline, {tag}", x0); cmd("sketch.circle.center", center=[0, 0], diameter="cd_d"); cmd("sketch.circle.center", center=[0, 0], diameter="cd_hole"); done()
    feat("solid.extrude", f"CD, {tag}", sketch=f"CD outline, {tag}", distance="cd_t", operation="new", body_name=nm)
group("Kaufteile (nicht drucken)", n0)

# ================================================================ looks, print faces, checks
for b, c in ((B1, "#2f7f86"), (B2, "#e0832f"), (B3, "#e0832f"), (B4, "#f0c040")): cmd("appearance.assign", bodies=[b], color=c)
cmd("appearance.assign", bodies=[R1], color="#b8bec4"); cmd("material.assign", bodies=[R1], material="Steel")
cmd("appearance.assign", bodies=[R2, R3], color="#cfd8e6", opacity=0.35)
cmd("body.print_face", body=B1, point=[44.5, 84, 102 + 28.2]); cmd("body.print_face", body=B2, point=[-13.7, 84, 102 + 10.5])
cmd("body.print_face", body=B3, point=[36.5, 123 + 4, 102]); cmd("body.print_face", body=B4, point=[13.725, 84, 102 + 6.7])
cmd("document.metadata.set", values={"project": "Wasserkraftwerk", "description": "Wheel group of the hydropower test bench: drive shaft with big gear, clamping nut, generator pinion and the hub that every child gets. Drawn in the frame of the bench."})
cmd("body.print_faces", bodies=PRINTED)
cmd("assembly.intended_contact.add", a=R1, b=B1, reason="press fit: three crush ribs inside the big gear hold the rod")
cmd("inspect.interference")

# ================================================================ run and export
def run(out):
    out = pathlib.Path(out).resolve(); [(out/d).mkdir(parents=True, exist_ok=True) for d in ("stl", "step")]
    steps = list(C) + [{"command": "inspect.measure", "params": {}}]
    for b in PRINTED:
        steps.append({"command": "file.export", "params": {"path": str(out/"stl"/f"{b}.stl"), "bodies": [b], "quality": "fine", "lay_on_print_faces": True}})
        steps.append({"command": "file.export", "params": {"path": str(out/"step"/f"{b}.step"), "bodies": [b]}})
    script, report = out/"commands.json", out/"report.json"; script.write_text(json.dumps({"commands": steps}, indent=1)); t = time.time()
    r = subprocess.run([SC, "run", str(script), "--save", str(out/f"{KIT}.sc"), "--results", "--json-out", str(report)], capture_output=True, text=True)
    res = json.loads(report.read_text()) if report.exists() else {}
    script.unlink(); report.unlink(missing_ok=True)      # SolidCraft keeps the previous design as .sc.bak
    if r.returncode: raise SystemExit(f"SolidCraft stopped: {r.stderr.strip()}\n{json.dumps(res.get('error') if isinstance(res, dict) else '', indent=1)}")
    bad = 0
    for c, x in zip(steps, res):
        if not isinstance(x, dict): continue
        if x.get("warning"): print("WARNING", x.get("name"), x["warning"]); bad += 1
        if c["command"] == "sketch.solve" and x.get("dof"): print("SKETCH NOT FULLY DEFINED", x); bad += 1
        if c["command"] == "body.print_faces" and not x["all_set"]: print("PRINT FACE MISSING", x); bad += 1
        if c["command"] == "inspect.interference":
            for i in x["interferences"]:
                if not str(i.get("intent", "")).startswith("intended"): print("OVERLAP", i.get("a"), i.get("b"), i.get("volume_mm3")); bad += 1
            if x.get("unchecked"): print("OVERLAP NOT CHECKED", x["unchecked"]); bad += 1
        if c["command"] == "inspect.measure":
            for b in x["bodies"]:
                lo, hi = b["bbox"]["min"], b["bbox"]["max"]; bad += not b["closed"]
                print(f"{b['name']:32} closed {b['closed']}, {b['volume_mm3']/1000:6.2f} cm3, x {lo[0]:.2f}..{hi[0]:.2f}, y {lo[1]:.2f}..{hi[1]:.2f}, z {lo[2]:.2f}..{hi[2]:.2f}")
    print(f"{KIT}.sc: {len(FEAT)} features, {time.time()-t:.0f} s, {'no problems' if not bad else str(bad) + ' problems, see above'}")

if __name__ == "__main__": run(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent)
