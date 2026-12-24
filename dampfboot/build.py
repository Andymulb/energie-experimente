#!/usr/bin/env python3
"""Builds the steam boat kit natively in SolidCraft (headless, nothing imported).
usage: python3 build.py [output folder] [--no-export] [--boat-only] [--set name=value ...]       (standard library only; default folder: next to this script)
writes Dampfboot.sc (Boot, Biegehilfe, reference bodies) and stl/ and step/ of both parts.
The hull is one loft through five water lines, the whole deck with windscreen and tube holder is one smooth loft, the cockpit is a third one.
The tables PLAN, SHEER, CREST ... below are the lines of the boat; the parameters of the design stretch them."""
import json, math, pathlib, subprocess, sys
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

SC = find_apps.solidcraft()
HERE = pathlib.Path(__file__).resolve().parent


# ================================================================ small helpers around the command script
def c(command, **params):
    return {"command": command, "params": params}


def n(v):
    return f"{v:g}"


def mm(v):
    """a fixed size in a sketch; the helper parameter k1 (= 1) ties it to the design, so that the sketch is fully constrained"""
    return f"{v:g} mm*k1"


def parameters(table):
    """table: {group: [(name, expression, comment[, unit])]}; the parameters of the first group become favourites"""
    out = []
    for gid, (group, rows) in enumerate(table.items(), 1):
        out.append(c("parameters.group.create", name=group))
        for name, expression, comment, *unit in rows:
            out.append(c("parameters.add", name=name, expression=expression, comment=comment, **({"unit": unit[0]} if unit else {})))
            out.append(c("parameters.group.assign", name=name, group=gid))
            if gid == 1: out.append(c("parameters.favorite", name=name))
    return out


def sketch(name, plane, *cmds, offset=None):
    return [c("sketch.create", plane=plane, name=name, **({} if offset is None else {"offset": offset})), *cmds, c("sketch.solve"), c("sketch.finish")]


def line(points, closed=False):
    return c("sketch.line", points=points, closed=closed)


def poly(points):
    return line(points, True)


def arc(start, through, end):
    return c("sketch.arc.three_point", start=start, end=end, through=through)


def label(at, height, **p):
    """text in Arial Bold (on every Mac; the built-in font has no bold face, and thin strokes print badly)"""
    return c("sketch.text", at=at, height=height, font="Arial", bold=True, **p)


def feature(command, name, body, operation="join", **p):
    return c(command, name=name, **({"operation": "new", "body_name": body} if operation == "new" else {"operation": operation, "targets": [body]}), **p)


def tidy(cmds):
    """hide all sketches, so that the design opens with the finished parts only"""
    return cmds+[c("browser.visibility", visible=False, items=[q["params"]["name"] for q in cmds if q["command"] in ("sketch.create", "sketch.create3d")])]


def run(cmds, save, inp=None, extra=(), quiet=False):
    """run a command script and save the design; stops on any error, reports warnings and sketches that are not fully constrained"""
    save = pathlib.Path(save); script, report = save.with_suffix(".run.json"), save.with_suffix(".result.json")
    script.write_text(json.dumps({"commands": cmds}, indent=1))
    r = subprocess.run([SC, "run", str(script), *(["--in", str(inp)] if inp else []), "--save", str(save), "--results", "--json-out", str(report), *extra], capture_output=True, text=True)
    res = json.loads(report.read_text()) if report.exists() else []
    if r.returncode:
        raise SystemExit(f"build of {save.name} failed\n{r.stderr[-1500:]}\n{json.dumps(res.get('error') if isinstance(res, dict) else '', indent=1)[:1500]}")
    issues = []
    for q, x in zip(cmds, res):
        if not isinstance(x, dict): continue
        w = x.get("warning") or x.get("warnings")
        if w: issues.append(f"{q['command']} {q['params'].get('name', '')}: {w}")
        if q["command"] == "sketch.solve" and (x.get("dof") or x.get("status") != "solved"): issues.append(f"sketch not fully constrained: {x}")
    script.unlink(); report.unlink()
    if not quiet: print(f"{save.name}: {len(cmds)} commands, {len(issues)} warnings" + "".join("\n   " + i for i in issues))
    return res


# ================================================================ the lines of the boat. y runs forward (0 = tube holder, 86 = flame, bow at 222), x to starboard, z up from the keel
def curve(table):
    """smooth curve through (y, value) pairs that never overshoots (monotone cubic)"""
    X, Y = zip(*table); n_ = len(X); h = [X[i+1]-X[i] for i in range(n_-1)]; d = [(Y[i+1]-Y[i])/h[i] for i in range(n_-1)]
    m = [d[0]]+[0 if d[i-1]*d[i] <= 0 else 3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i]) for i in range(1, n_-1)]+[d[-1]]
    def f(x):
        if x <= X[0]: return Y[0]
        if x >= X[-1]: return Y[-1]
        i = max(k for k in range(n_-1) if X[k] <= x); t = (x-X[i])/h[i]
        return Y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+Y[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
    return f


step = lambda t: (lambda t: t*t*t*(t*(6*t-15)+10))(min(1, max(0, t)))
BEAM = 86.4
# control points (x, y) of the half water lines at five heights, stern to bow; the ends stand square to the centre plane, so both halves meet smoothly
PLAN = {
    0:  [(0, -3), (12, -3), (19, 0), (25, 20), (32.4, 50), (34, 80), (34, 108), (24, 146), (8, 176), (1.0, 193), (0, 193)],
    5:  [(0, -5), (14, -5), (22, -1.5), (30, 20), (37.4, 50), (39, 80), (39, 109), (28, 150), (10, 184), (1.2, 201.5), (0, 201.5)],
    12: [(0, -6.4), (15, -6.4), (24, -2.6), (32.7, 20), (40.2, 50), (41.8, 80), (41.8, 111), (30.7, 156), (11.5, 193), (1.3, 211.5), (0, 211.5)],
    20: [(0, -7.6), (15.5, -7.6), (25, -3.4), (34, 20), (41.4, 50), (43, 80), (43, 112), (32.3, 160), (12.6, 200), (1.4, 221), (0, 221)],
    30: [(0, -8.6), (16, -8.6), (25.6, -4.2), (34.6, 20), (42, 50), (43.6, 80), (43.6, 113), (33.2, 164), (13.4, 208), (1.5, 231), (0, 231)],
    44: [(0, -9.6), (16.4, -9.6), (26.2, -5), (35.2, 20), (42.6, 50), (44.2, 80), (44.2, 115), (34, 169), (14.4, 218), (1.6, 244), (0, 244)],
}
def along(P, y):
    """x at the place y on the cubic B-spline with the control points P (x, y), stern to bow"""
    n_ = len(P); kn = [0]*3+[i/(n_-3) for i in range(n_-2)]+[1]*3
    def point(u):
        k = min(max(i for i in range(3, n_) if kn[i] <= u), n_-1); d = [P[j] for j in range(k-3, k+1)]
        for r in range(1, 4):
            for j in range(3, r-1, -1): a = (u-kn[j+k-3])/(kn[j+1+k-r]-kn[j+k-3]); d[j] = tuple((1-a)*p+a*q for p, q in zip(d[j-1], d[j]))
        return d[3]
    lo, hi = 0.0, 1.0
    for _ in range(40): mid = (lo+hi)/2; lo, hi = (mid, hi) if point(mid)[1] < y else (lo, mid)
    return point(lo)[0]


def breadth(z, y):
    """half breadth of the hull at height z and place y, from the water lines"""
    zs = sorted(PLAN); a = max(q for q in zs if q <= z); b = zs[zs.index(a)+1]; return along(PLAN[a], y)+(along(PLAN[b], y)-along(PLAN[a], y))*(z-a)/(b-a)


_half = [(y, breadth(20, y)) for y in range(-7, 221)]
HALF = curve(_half)                                                                       # half breadth at the deck edge
SHEER = curve([(-8, 20.4), (12, 19.4), (40, 18.4), (75, 17.8), (110, 18.0), (140, 18.8), (170, 19.8), (200, 20.8), (222, 21.4)])                # height of the deck edge
CREST = curve([(-8, 22.8), (0, 23.8), (14, 23.8), (30, 23.5), (44, 23.1), (56, 22.5), (70, 21.8), (98, 21.8), (112, 21.9), (124, 22.4), (138, 23.4), (196, 23.4), (208, 23.0), (222, 22.0)])
SHOULDER = curve([(66, .84), (102, .84), (120, .68), (145, .45), (175, .42), (222, .3)])                     # share of the breadth where the deck begins to roll down
COLOUR = [(14, -9), (16.4, -4), (17.2, 8), (19, 22), (24.8, 36), (33.5, 49), (38, 64)]                      # aft of the cockpit instead: control points of the line where the deck passes the filament change
# half outline of the cockpit at the rim, control points of a closed curve
COCKPIT = [(0, 140), (12, 139), (29, 129), (38.4, 104), (37.8, 78), (31.5, 51), (17, 38), (0, 38)]
STATIONS = [-20, -13, -9, -6, -3, 0, 3, 6, 10, 14, 19, 26, 34, 44, 57, 71, 86, 99, 108, 116, 123, 129, 134, 139, 145, 152, 161, 172, 184, 196, 207, 216, 225, 246]
T = [0, .1, .2, .3, .4, .5, .6, .7, .78, .86, .93, 1, 1.08, 1.2, 1.45]


def bspline(points, k=60):
    """points on the closed curve of a half outline, to measure distances"""
    P = [(x, y) for x, y in points]+[(-x, y) for x, y in reversed(points[1:-1])]; out = []; N = len(P)
    for i in range(N):
        for j in range(k):
            t = j/k; w = ((1-t)**3/6, (3*t**3-6*t*t+4)/6, (-3*t**3+3*t*t+3*t+1)/6, t**3/6); q = [P[(i+m)%N] for m in range(4)]
            out.append((sum(a*b[0] for a, b in zip(w, q)), sum(a*b[1] for a, b in zip(w, q))))
    return out


RIM, EDGE = bspline(COCKPIT), bspline([(0, -7.6), *PLAN[20][1:-2], (3, 219), (0, 222)])


def outside(x, y, line):
    """distance from a closed line, negative inside"""
    inside = False
    for (x1, y1), (x2, y2) in zip(line, line[1:]+line[:1]):
        if (y1 > y) != (y2 > y) and x < x1+(y-y1)*(x2-x1)/(y2-y1): inside = not inside
    return (-1 if inside else 1)*min(math.hypot(x-a, y-b) for a, b in line)


def shoulder(y):
    """SHOULDER, or aft of the cockpit the value with which the deck passes 21.8 mm on the line COLOUR"""
    if y > 62: return SHOULDER(y)
    x = along(COLOUR, max(y, 4)); lo, hi = .08, .84
    for _ in range(30): mid = (lo+hi)/2; z, _s, h = deck(x, max(y, 4), mid); lo, hi = (mid, hi) if z+12.2*h < 21.8 else (lo, mid)
    return lo


def deck(x, y, t0):
    """(height without the raised parts, share of the windscreen height, share of the holder height) of the deck at a control point"""
    b = max(HALF(y), 1); q = 1-step((abs(x)/b-t0)/(1.06-t0)); z = SHEER(y)+(CREST(y)-SHEER(y))*q
    r = min(3.5, .5*b+.5); z -= .17*max(0, min(r+outside(x, y, EDGE), r+7))**2                                                            # soft roll over the gunwale
    s = step((y-98)/38)*(1-.30*(x/30)**2 if abs(x) < 50 else 0)*math.exp(-(max(0, outside(x, y, RIM))/9)**2) if 98 < y < 175 else 0
    f = lambda d, w: 1 if d <= 0 else math.exp(-(d/w)**2)
    h = f(abs(x)-10.4, 4.2)*f(y-4.5, 6.5)*f(-2.5-y, 4.5) if y < 60 else 0
    return z, s, h


# ================================================================ parameters of Dampfboot.sc
BOAT_PARAMS = {
    "1 Tea light and felt pad": [
        ("felt_d", "33 mm", "Round self-adhesive felt pad. The ring follows. 28 to 34"),
        ("felt_h", "6 mm", "Thickness of the felt pad. Measure it. The coil and the holder follow. 5 to 6.5"),
        ("ring_h", "3 mm", "Height of the ring that holds the pad, at least 2 below the cup. 2.5 to 3"),
        ("floor_t", "1.4 mm", "Bottom of the boat under the light. One skin that the lake cools. 1.2 to 1.6"),
        ("cup_d", "39 mm", "Tea light cup, only for the reference body"),
        ("cup_h", "16 mm", "Height of the tea light cup. The coil and the holder follow. 15 to 17"),
    ],
    "2 Boat": [
        ("beam", "86 mm", "Beam over the rub rail. Wider is steadier. 84 to 94, narrower brings the cockpit rim too close to the flame"),
        ("nose_l", "6 mm", "Extra length of the nose. -4 to 14"),
        ("screen_h", "10 mm", "Rise of the windscreen over the deck. 5 to 12"),
        ("holder_h", "12.2 mm", "Rise of the tube holder over the deck. It must reach over the middle of the upper sleeve"),
        ("start_no", "7", "Start number on the foredeck, 1 to 99", ""),
        ("colour_z", "21.8 mm", "Height of the filament change. The number field and the arrows are cut down to it"),
    ],
    "3 Tube, belongs to the Biegehilfe": [
        ("sleeve_d", "5 mm", "Outside diameter of the two silicone sleeves"),
        ("grip", "0.16 mm", "The seats are this much smaller than the sleeve. 0 to 0.3"),
        ("neck_w", "4.3 mm", "Width of the opening where the sleeves click in. 4 to 4.6"),
        ("coil_gap", "22 mm", "Lowest tube above the wax"),
        ("tube_turn", "6 deg", "The bent tube is turned this much about its coil, bow down, so that its ends lie just under water behind this low boat", "deg"),
        ("tube_d", "3 mm", "Outside diameter of the brass tube. Do not change it"),
        ("tube_wall", "0.5 mm", "Wall of the tube, only for the reference body"),
    ],
}
JIG_PARAMS = {
    "4 Bending jig, the same as in the kit Dampfboot": [
        ("turns", "3.5", "Coil turns, always ending in .5 so that both legs leave aft", ""), ("pin_d", "15 mm", "Inside diameter of the coil = winding pin"), ("tube_len", "500 mm", "Cut length of the tube"),
        ("plate_t", "3 mm", "Plate thickness"), ("jig_tab", "36.8 mm", "Free plate beside the pin for a screw clamp and two screws"),
        ("spring", "0.035", "How much further the hooks are bent than drawn, because the tube springs back a little", ""),
        ("soft_a", "30 deg", "Mark WEICH: how far the last turn goes past the finished position, soft brass", "deg"), ("hard_a", "55 deg", "Mark HART: the same for hard brass", "deg"),
        ("leg_gap", "0.2 mm", "Play between the tube and the low fence that keeps the leg straight while the coil is wound"), ("engrave", "0.6 mm", "Depth of lines and text"),
    ],
    "5 Derived, do not edit": [
        ("k1", "1", "helper, always 1: ties fixed sizes to the sketches", ""), ("fx", f"beam/{BEAM:g} mm", "scale of the lines across", ""),
        # tube in the frame of the jig and of the kit Dampfboot (a high boat); numbers that belong to the shape of the tube are fixed here
        ("light_y", "86 mm", "flame axis ahead of the tube holder"), ("coil_z", "64.5 mm", "tube shape: height of the coil axis"), ("seat_low", "30.08 mm", "tube shape: lower leg at y = 0"), ("outlet_gap", "0.2 mm", "tube shape: free height under the outlets"), ("bend_y", "-3 mm", "tube shape: where the legs start to bend down"),
        ("coil_r", "(pin_d+tube_d)/2", "centre line radius of the coil"), ("pitch", "tube_d+0.1 mm", "rise per coil turn, wound tight"), ("bend_r", "3.5*tube_d", "centre line radius of the bends"),
        ("rise_0", "coil_z-seat_low-0.75*tube_d", "estimate for seat_step"), ("slope_0", "atan2(rise_0,light_y)", "estimate for seat_step", "deg"),
        ("steep_0", "acos(max(0,(cos(slope_0)+1-(seat_low+0.25*tube_d-outlet_gap+bend_y*tan(slope_0))/bend_r)/2))", "estimate for seat_step", "deg"),
        ("tail_0", "9.8 mm-bend_y+bend_r*(2*sin(steep_0)-sin(slope_0))", "estimate for seat_step"),
        ("seat_step", "2*asin(coil_r/sqrt(light_y^2+rise_0^2))/1 rad*tail_0/(1+tail_0*light_y/(light_y^2+rise_0^2))", "the upper leg lies this much higher at y = 0"),
        ("seat_high", "seat_low+seat_step", "tube shape: upper leg at y = 0"),
        ("slope_low", "atan2(coil_z-seat_low,light_y)-asin(coil_r/sqrt(light_y^2+(coil_z-seat_low)^2))", "slope of the lower leg", "deg"),
        ("slope_high", "atan2(coil_z-seat_high,light_y)+asin(coil_r/sqrt(light_y^2+(coil_z-seat_high)^2))", "slope of the upper leg", "deg"),
        ("slope_mid", "(slope_low+slope_high)/2", "mean slope of the legs", "deg"), ("dev", "(slope_high-slope_low)/2", "each leg differs from the mean slope by this much", "deg"),
        ("tail_h", "seat_low-outlet_gap-tube_d/2+bend_y*tan(slope_low)", "drop from the first bend to the outlet"),
        ("steep_low", "acos(max(sin(dev),(cos(slope_low)+1-tail_h/bend_r)/2))", "steepest angle of the lower leg behind the boat", "deg"),
        ("steep", "steep_low+dev", "turn of the bend at the outlet", "deg"), ("turn", "steep-slope_mid", "turn of the bend behind the holder", "deg"),
        ("mid", "max(0.05 mm,(tail_h-bend_r*(cos(slope_low)+1-2*cos(steep_low)))/sin(steep_low))", "straight piece between the two bends"),
        ("hook_len", "bend_r*(steep+turn)/1 rad+mid", "tube in one hook without the level end"),
        ("leg_low", "(light_y+coil_r*sin(slope_low)-bend_y)/cos(slope_low)", "straight piece of the lower leg"), ("leg_high", "(light_y-coil_r*sin(slope_high)-bend_y)/cos(slope_high)", "straight piece of the upper leg"),
        ("coil_a", "turns*360 deg+2*dev", "angle wound round the pin", "deg"), ("coil_len", "coil_a/1 rad*sqrt(coil_r^2+(pitch/(2*pi))^2)", "tube in the coil"),
        ("level_end", "max(4 mm,(tube_len-coil_len-leg_low-leg_high-2*hook_len)/2)", "level end of each leg"),
        ("leg_total", "(leg_low+leg_high)/2+hook_len+level_end", "leg from the coil to the outlet"), ("helix", "atan(pitch/(2*pi*coil_r))", "slope of the winding", "deg"),
        ("leg_x", "coil_a/360 deg*pitch/2+60 mm*(1-cos(helix))", "distance of both legs from the centre plane"),
        # the same tube in this boat: the coil over the wax, the tube turned about the coil axis
        ("cup_z", "floor_t+felt_h", "bottom of the tea light"), ("wax_z", "cup_z+cup_h-3 mm", "height of the wax"), ("axis_z", "wax_z+coil_gap+tube_d/2+coil_r", "height of the coil axis in this boat"),
        ("tilt_low", "slope_low-tube_turn", "slope of the lower leg in this boat", "deg"), ("tilt_high", "slope_high-tube_turn", "slope of the upper leg in this boat", "deg"),
        *[(f"hold_{k}", f"axis_z+light_y*sin(tube_turn)+(seat_{k}-coil_z)*cos(tube_turn)-(light_y-light_y*cos(tube_turn)+(seat_{k}-coil_z)*sin(tube_turn))*tan(tilt_{k})", f"height of the {w} leg at y = 0 in this boat") for k, w in (("low", "lower"), ("high", "upper"))],
        ("seat_r", "(sleeve_d-grip)/2", "radius of the seats for the sleeves"),
        # bending jig, frame of the upper leg lying on the plate: u along the leg towards the stern, v = down in the boat = towards the user; u = v = 0 where the leg ends and the bend begins
        ("post_r", "bend_r-tube_d/2-max(0 mm,0.1*tube_d-0.3 mm)", "jig: radius of the bending posts, with a little play for thick tubes"), ("ring_w", "max(3.1 mm,1.63*tube_d-1.79 mm)", "jig: wall of the bending posts, thicker for thick tubes"), ("s_turn", "turn*(1+spring)", "jig: angle bent at station 2", "deg"), ("tilt", "steep-s_turn", "jig: how far the level end points up beside station 2", "deg"),
        ("p1u", "bend_r*sin(s_turn)", "jig: end of the transom bend"), ("p1v", "bend_r*(1-cos(s_turn))", "jig: end of the transom bend"),
        ("c2u", "p1u+mid*cos(s_turn)+bend_r*sin(s_turn)", "jig: centre of the outlet bend"), ("c2v", "p1v+mid*sin(s_turn)-bend_r*cos(s_turn)", "jig: centre of the outlet bend"),
        ("p3u", "c2u+bend_r*sin(tilt)", "jig: start of the level end"), ("p3v", "c2v+bend_r*cos(tilt)", "jig: start of the level end"),
        ("fence_w", "1.7*tube_d", "jig: width of the leg fence: bevel 0.2, flat top 0.5, slope at the back 1 x tube"),
        ("st1_v", "min(min(0 mm,c2v-post_r)-4.5 mm,-tube_d/2-leg_gap-fence_w-0.7 mm)-tube_d/2", "jig: tube line of station 1, behind the leg fence"), ("st1_u", "p1u+(post_r+tube_d/2+3 mm+(st1_v-bend_r-p1v)*cos(s_turn))/sin(s_turn)", "jig: post of station 1"),
        ("pin_u", "-leg_high", "jig: winding pin, touches the leg of station 2"), ("pin_v", "coil_r", "jig: winding pin"),
        ("jig_l", "leg_high+coil_r+tube_d/2+3 mm+jig_tab", "jig: left edge"), ("jig_t", "max(34 mm,bend_r+post_r+2.5 mm-st1_v)", "jig: upper edge"),
        ("jig_r", "max(st1_u+level_end+5 mm,p3u+level_end*cos(tilt)+3 mm)+10 mm", "jig: right edge"), ("jig_b", "max(max(pin_v+coil_r+tube_d/2+4 mm,c2v+bend_r+tube_d/2+2.5 mm),bend_r+post_r+2.5 mm)", "jig: lower edge"),
        ("jig_len", "jig_l+jig_r", "jig: length over all; 200 for the 3 mm tube, so it also serves for measuring"),
        ("jig_x", "jig_l-jig_len/2", "jig: place beside the boat"), ("jig_y", "-(50 mm+5*tube_d+jig_t)", "jig: place beside the boat"),
    ],
}


# ================================================================ Boot
def at(y):
    """y as an expression; the nose stretches with nose_l, the cockpit stays where the flame is"""
    c_ = max(0, (y-100)/122)**2; return f"{n(y)} mm+{n(round(c_, 5))}*nose_l"


def across(x):
    return f"{n(round(x, 3))} mm*fx"


def upright(y):
    return {"origin": [mm(0), y, mm(0)], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}


def mirrored(points):
    """two splines from the stern to the bow, starboard and port, as one closed outline"""
    side = lambda s: c("sketch.spline.control_point", degree=3, points=[[across(s*x), at(y)] for x, y in points])
    return [side(1), side(-1)]


def deck_section(i, y):
    """one station of the deck as a spline over the whole breadth, closed far above the boat"""
    b = max(HALF(y), 7.0)*1.03; t0 = shoulder(y); cv = lambda x: "{} mm*k1+{}*screen_h+{}*holder_h".format(*(n(round(v, 4)) for v in deck(x, y, t0)))
    half = [t*b for t in T]+[max(T[-1]*b+6, 64)]; pts = [[across(s*x), cv(x)] for s, xs in ((-1, half[:0:-1]), (1, half)) for x in xs]
    return sketch(f"Deck station {i:02d}", upright(at(y)), c("sketch.spline.control_point", degree=3, points=pts), line([pts[-1], [pts[-1][0], mm(70)], [pts[0][0], mm(70)], pts[0]]))


RAIL = 3.6        # the rub rail begins this far below the deck edge


def boat():
    B = "Boot"; C = [c("component.create", name="Boot", parent="root", activate=True)]
    # 1 hull: one loft through five water lines
    for z, points in PLAN.items(): C += sketch(f"Water line {z}", "XY", *mirrored(points), offset=mm(z))
    C += [feature("solid.loft", "Hull", B, "new", sections=[{"sketch": f"Water line {z}"} for z in PLAN])]
    # rub rail: the same lines 0.9 mm further out, only above a 45 degree underside that follows the sheer; it fades into the hull at both ends
    fade = lambda y: 1.2*step((y+6)/34)*step((216-y)/60)-.3
    for z in (5, 12, 20, 30, 44): C += sketch(f"Rail line {z}", "XY", *mirrored([(x+(fade(y) if x else 0), y+(.3 if y < 0 else -.3 if x < 2 else 0)) for x, y in PLAN[z]]), offset=mm(z))
    C += [feature("solid.loft", "Rail skin", "Rail", "new", sections=[{"sketch": f"Rail line {z}"} for z in (5, 12, 20, 30, 44)])]
    marks = [-20, -8, 10, 30, 52, 76, 100, 124, 146, 166, 184, 200, 214, 235]
    for i, y in enumerate(marks, 1):
        low = SHEER(y)-RAIL; b = breadth(low, min(max(y, -4), 205))
        C += sketch(f"Rail underside {i:02d}", upright(at(y)), poly([[mm(0), f"{n(round(low-b, 3))} mm*k1"], [across(70), f"{n(round(low+70-b, 3))} mm*k1"], [across(70), mm(120)], [across(-70), mm(120)], [across(-70), f"{n(round(low+70-b, 3))} mm*k1"]]))
    C += [feature("solid.loft", "Rail underside", "Rail", "intersect", sections=[{"sketch": f"Rail underside {i:02d}"} for i in range(1, len(marks)+1)]), c("solid.combine", target=B, tools=["Rail"], operation="join"), c("timeline.rename", feature="Combine1", name="Rub rail")]
    # 2 deck: one smooth surface from the stern to the nose, windscreen and tube holder grow out of it
    for i, y in enumerate(STATIONS, 1): C += deck_section(i, y)
    C += [feature("solid.loft", "Deck", B, "cut", sections=[{"sketch": f"Deck station {i:02d}"} for i in range(1, len(STATIONS)+1)])]
    # 3 cockpit: a bowl down to the single skin, the front leans back under the windscreen
    levels = [("floor_t", .80, 14, 11), ("floor_t+2.6 mm", .90, 6.5, 5), ("floor_t+8.6 mm", .965, 2.4, 1.6), (mm(20.6), 1, 0, 0), (mm(36), 1.01, 3.6, -3), (mm(52), 1.02, 8, -6)]
    for i, (z, s, f, a) in enumerate(levels, 1):
        ring = [(x*s, y-f*step((y-86)/45) if y > 86 else y+a*step((86-y)/40)) for x, y in COCKPIT]; full = ring+[(-x, y) for x, y in ring[-2:0:-1]]
        C += sketch(f"Cockpit line {i}", "XY", c("sketch.spline.control_point", degree=3, periodic=True, points=[[across(x), f"{n(round(y, 3))} mm*k1"] for x, y in full]), offset=z)
    C += [feature("solid.loft", "Cockpit", B, "cut", sections=[{"sketch": f"Cockpit line {i}"} for i in range(1, len(levels)+1)])]
    C += [c("solid.fillet", name="Cockpit rim", edges=[[-13.96, 38.97, 23.13]], radius="1.4 mm")]
    # 4 ring that holds the felt pad under the tea light
    r = "felt_d/2+0.75 mm"
    C += sketch("Pad ring section", upright("light_y"), poly([[r, "floor_t-0.6 mm"], [f"{r}+1.24 mm", "floor_t-0.6 mm"], [f"{r}+1.24 mm", "floor_t+ring_h-0.4 mm"], [f"{r}+0.84 mm", "floor_t+ring_h"], [f"{r}+0.5 mm", "floor_t+ring_h"], [r, "floor_t+ring_h-0.5 mm"]]))
    C += [feature("solid.revolve", "Pad ring", B, sketch="Pad ring section", axis="y")]
    # 5 two seats for the silicone sleeves: a round groove, a narrow opening where the sleeve clicks in, a bevel that leads it down; a funnel towards the bow keeps the plastic away from the tube
    for k, sg in (("low", -1), ("high", 1)):
        leg = "Lower leg" if k == "low" else "Upper leg"; za = lambda y: f"(hold_{k}+({y})*tan(tilt_{k}))"; x = lambda q: f"{sg}*leg_x+({q})"; axis = ["0", f"cos(tilt_{k})", f"sin(tilt_{k})"]; y0 = "-16 mm"
        C += sketch(leg+" direction", "YZ", line([[y0, za(y0)], [mm(26), za("26 mm")]]))
        lip, w = "sqrt(seat_r^2-neck_w^2/4)", "neck_w/2"; half = [[w, "0 mm"], [w, f"{lip}+0.5 mm"], *([["sleeve_d/2+0.2 mm", f"{lip}+1 mm+sleeve_d/2-{w}"], ["sleeve_d/2+0.2 mm", "16 mm"]] if k == "low" else [[f"{w}+15 mm", f"{lip}+15.5 mm"]])]        # the upper groove lies close under the top of the holder: there the bevel runs out through the top
        C += sketch(leg+" slot section", upright(y0), poly([[x(a), f"{za(y0)}+{b}"] for a, b in half]+[[x(f"-({a})"), f"{za(y0)}+{b}"] for a, b in reversed(half)]))
        C += [feature("solid.sweep", leg+" slot", B, "cut", sketch=leg+" slot section", path_sketch=leg+" direction", path=["l1"], orientation="parallel"),
              *[c("solid.fillet", name=f"{leg} round {i}", body=B, edges=[[sg*q, 0.0, z_]], radius="0.8 mm") for i, q, z_ in ((1, 2.85, 36.1), (2, 8.25, 35.7)) if k == "low"],
              feature("solid.cylinder", leg+" seat", B, "cut", radius="seat_r", height="42 mm", base=[f"{sg}*leg_x", y0, za(y0)], axis=axis),
              feature("solid.cone", leg+" funnel", B, "cut", radius="seat_r+0.3 mm", top_radius="seat_r+5.3 mm", height="12 mm", base=[f"{sg}*leg_x", "6 mm", za("6 mm")], axis=axis)]
    # 6 start number and three arrows, cut down to the first colour
    at_n = [mm(0), at(163)]; low = dict(start_offset="0 mm", distance="20 mm")
    C += sketch("Start number", "XY", c("sketch.circle.center", center=at_n, radius="9.4 mm*k1"), label(at_n, "9.5 mm", angle="180 deg", align="center", vertical_align="middle", text_expression="number(start_no,0)"), offset="colour_z-0.4 mm")
    C += [feature("solid.extrude", "Number field", B, "cut", sketch="Start number", **low)]
    for i, (y, w) in enumerate(((180.5, 7.0), (186.5, 5.6), (192.5, 4.2)), 1):
        v = lambda x, d: [mm(x), f"{at(y)}+{n(round(d, 3))} mm"]; b = 1.9
        C += sketch(f"Arrow {i}", "XY", poly([v(0, 0), v(w, -.62*w), v(w, -.62*w+b), v(0, b), v(-w, -.62*w+b), v(-w, -.62*w)]), offset="colour_z-0.4 mm") + [feature("solid.extrude", f"Arrow {i} cut", B, "cut", sketch=f"Arrow {i}", **low)]
    # 7 hole through the stem for a string
    C += [feature("solid.cylinder", "Towing eye", B, "cut", diameter="3.2 mm", height="40 mm", base=[mm(-20), at(204), "15.6 mm"], axis="X")]
    return C+[c("body.print_face", body=B, point=[0, 60, 0]), c("appearance.assign", bodies=[B], color="#f3f0e6")]


# ================================================================ reference bodies, not to be printed
def references():
    L, P, M, S = "Teelicht (nicht drucken)", "Filzgleiter (nicht drucken)", "Messingrohr (nicht drucken)", "Silikonhülse {} (nicht drucken)"; z, r = "cup_z", "cup_d/2"
    C = [c("component.create", name="Referenz (nicht drucken)", parent="root", activate=True)]
    C += sketch("Tea light section", upright("light_y"), poly([[mm(0), z], [f"{r}-1 mm", z], [r, f"{z}+1 mm"], [r, f"{z}+cup_h"], [f"{r}-0.4 mm", f"{z}+cup_h"], [f"{r}-0.4 mm", "wax_z"], [mm(.7), "wax_z"], [mm(.7), "wax_z+4 mm"], [mm(3), "wax_z+7.5 mm"], [mm(2.2), "wax_z+12 mm"], [mm(0), "wax_z+20 mm"]]))
    C += [feature("solid.revolve", "Tea light", L, "new", sketch="Tea light section", axis="y"), feature("solid.cylinder", "Felt pad", P, "new", diameter="felt_d", height="felt_h", base=[mm(0), "light_y", "floor_t"], axis="Z")]
    # the tube is drawn as the Biegehilfe makes it, then turned about the coil axis and set down over this light
    C += [feature("solid.coil", "Tube coil", M, "new", diameter="2*coil_r", revolutions="coil_a/360 deg", pitch="pitch", section="circular", section_size="tube_d", section_position="center", base=["-coil_a/360 deg*pitch/2", "light_y", "coil_z"], axis="X", start_angle="180 deg+slope_low")]
    for k, sg in (("low", -1), ("high", 1)):
        s, e = f"slope_{k}", f"({'-' if sg < 0 else ''}dev)"; a = f"(steep+{e})"; x = f"{sg}*leg_x"; z0 = f"(seat_{k}+bend_y*tan({s}))"
        # where the leg leaves the coil: it starts in the direction of the winding (small overlap) and turns into the plane of the leg
        w = lambda u, v: [f"{sg}*(coil_a/360 deg*pitch/2+{v})", f"light_y-({sg})*coil_r*sin({s})-({u})*cos({s})", f"coil_z+({sg})*coil_r*cos({s})-({u})*sin({s})"]
        T0, T1, T2 = w("-0.8 mm*cos(helix)", "(-0.8 mm*sin(helix))"), w("0 mm", "0 mm"), w("60 mm*(sin(helix)-sin(helix/2))", "60 mm*(cos(helix/2)-cos(helix))"); T3, P0 = w("60 mm*sin(helix)", "60 mm*(1-cos(helix))"), [x, "bend_y", z0]
        c1 = (f"(bend_y+bend_r*sin({s}))", f"({z0}-bend_r*cos({s}))"); b = lambda q: [x, f"{c1[0]}-bend_r*sin({q})", f"{c1[1]}+bend_r*cos({q})"]; F = b(a)
        G = [x, f"{F[1]}-mid*cos({a})", f"{F[2]}-mid*sin({a})"]; c2 = (f"({G[1]}-bend_r*sin({a}))", f"({G[2]}+bend_r*cos({a}))"); q = lambda w: [x, f"{c2[0]}+bend_r*sin({w})", f"{c2[1]}-bend_r*cos({w})"]
        H = q(e); name = ("Lower" if sg < 0 else "Upper")+" tube leg"
        C += [c("sketch.create3d", name=name+" path"), c("sketch.line3d", points=[T0, T1]), c("sketch.arc3d", start=T1, through=T2, end=T3), c("sketch.line3d", points=[T3, P0]), c("sketch.arc3d", start=P0, through=b(f"({s}+{a})/2"), end=F), c("sketch.line3d", points=[F, G]),
              c("sketch.arc3d", start=G, through=q(f"({a}+{e})/2"), end=H), c("sketch.line3d", points=[H, [x, f"{H[1]}-level_end*cos({e})", f"{H[2]}-level_end*sin({e})"]]), c("sketch.solve"), c("sketch.finish"),
              feature("solid.pipe", name, M, path_sketch=name+" path", path=[f"w{i}" for i in range(1, 8)], diameter="tube_d", wall="tube_wall")]
    C += [c("solid.move", bodies=[M], axis=[1, 0, 0], angle="-tube_turn", origin=[mm(0), "light_y", "coil_z"], translate=[mm(0), mm(0), "axis_z-coil_z"], name="Tube into the boat")]
    for k, sg, side in (("low", -1, "links"), ("high", 1, "rechts")):
        at_ = lambda y: [f"{sg}*leg_x", y, f"hold_{k}+({y})*tan(tilt_{k})"]; name = f"Sleeve {'port' if sg < 0 else 'starboard'}"
        C += [c("sketch.create3d", name=name+" path"), c("sketch.line3d", points=[at_("-3.7 mm"), at_("6 mm")]), c("sketch.solve"), c("sketch.finish"),
              feature("solid.pipe", name, S.format(side), "new", path_sketch=name+" path", path=["w1"], diameter="sleeve_d", wall="(sleeve_d-tube_d)/2"), c("appearance.assign", bodies=[S.format(side)], color="#c4524a")]
    return C+[c("appearance.assign", bodies=[L], color="#e8e4d8"), c("appearance.assign", bodies=[P], color="#2b2b2e"), c("appearance.assign", bodies=[M], color="#c9a03a")]


# ================================================================ Biegehilfe
def jig():
    B = "Biegehilfe"; P = lambda u, v: [f"jig_x+({u})", f"jig_y-({v})"]; up = "plate_t"; C = [c("component.create", name="Biegehilfe", parent="root", activate=True)]
    # plate, 0.4 mm bevel at the bed, 0.6 mm at the top
    C += sketch("Jig plate outline", "XY", poly([P("-jig_l+4 mm", "-jig_t"), P("jig_r-4 mm", "-jig_t"), P("jig_r", "-jig_t+4 mm"), P("jig_r", "jig_b-4 mm"), P("jig_r-4 mm", "jig_b"), P("-jig_l+4 mm", "jig_b"), P("-jig_l", "jig_b-4 mm"), P("-jig_l", "-jig_t+4 mm")]), offset="0.4 mm")
    C += [feature("solid.extrude", "Jig plate", B, "new", sketch="Jig plate outline", distance="plate_t-1 mm"), feature("solid.extrude", "Jig bed chamfer", B, sketch="Jig plate outline", distance="0.4 mm", direction="negative", taper="-45 deg"), feature("solid.extrude", "Jig top bevel", B, sketch="Jig plate outline", start_offset="plate_t-1 mm", distance="0.6 mm", taper="-45 deg")]
    # posts and pin: station 1 bends the hook at the outlet, station 2 the bend at the transom around the finished hook; the leg then touches the pin, and the coil is wound on without taking the tube out
    def turned(name, u, v, prof, operation="join"):
        return sketch(name+" section", {"origin": [*P(u, v), up], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, poly([[x, f"({y})*k1"] for x, y in prof])) + [feature("solid.revolve", name, B, operation, sketch=name+" section", axis="y")]
    h, bore = "tube_d+1.5 mm", "(post_r-ring_w)"
    for name, u, v in (("Post station 1", "st1_u", "st1_v-bend_r"), ("Post station 2 transom", "0 mm", "bend_r"), ("Post station 2 outlet", "c2u", "c2v")):
        C += turned(name, u, v, [[bore, "-0.6 mm"], ["post_r", "-0.6 mm"], ["post_r", f"{h}-0.6 mm"], ["post_r-0.6 mm", h], [f"{bore}+0.4 mm", h], [bore, f"{h}-0.4 mm"]])
        C += [feature("solid.cylinder", name+" bore", B, "cut", diameter="2*(post_r-ring_w)", height="plate_t+2 mm", base=[*P(u, v), "-1 mm"], axis="Z")]
    pin_h = "(turns+0.5)*pitch+tube_d+1 mm"
    C += turned("Winding pin", "pin_u", "pin_v", [[mm(0), "-0.6 mm"], ["pin_d/2", "-0.6 mm"], ["pin_d/2", f"{pin_h}-1 mm"], ["pin_d/2-1 mm", pin_h], [mm(0), pin_h]])
    # blind bore from below: it takes the walls of the pin through the plate down to the bed (without it the pin stands on the thin top skin of the plate) and leaves a solid wall of 6 lines of 0.62 mm; 45 degree tip
    core = "(pin_d/2-3.72 mm)"
    C += turned("Winding pin core", "pin_u", "pin_v", [[mm(0), "-plate_t-1 mm"], [f"{core}+1.4 mm", "-plate_t-1 mm"], [core, "-plate_t+0.4 mm"], [core, f"{pin_h}-1.4 mm-{core}"], [mm(.4), f"{pin_h}-1.8 mm"], [mm(0), f"{pin_h}-1.8 mm"]], "cut")
    # station 1: fence and stop for the tube end
    f, g = "st1_v+tube_d/2+0.15 mm", "st1_u+level_end"
    C += sketch("Stop station 1 outline", "XY", poly([P("st1_u+2 mm", f), P(g, f), P(g, "st1_v-tube_d/2-1 mm"), P(f"{g}+3.7 mm", "st1_v-tube_d/2-1 mm"), P(f"{g}+3.7 mm", f"{f}+4 mm"), P("st1_u+2 mm", f"{f}+4 mm")]), offset=up)
    C += [feature("solid.extrude", "Stop station 1", B, sketch="Stop station 1 outline", distance=f"{h}+0.6 mm", start_offset="-0.6 mm")]
    # low fence beside the pin, on the side away from the user: winding pushes the leg this way, so the leg needs its stop here and close to the pin. As high as the tube, so the free end passes over it.
    # The slope at the back lets the leg slide over it at station 2 and makes the foot strong, the bevel leads the leg down. Nothing may reach over the leg: the finished tube has to come out straight up
    w = "(tube_d/2+leg_gap)"; L = lambda q, z: [f"jig_y+{w}+({q})", f"plate_t+({z})"]; f0, f1 = "pin_u+7 mm", "pin_u+29 mm"
    C += sketch("Leg fence section", "YZ", poly([L("0 mm", "-0.9 mm"), L("0 mm", "0.8*tube_d"), L("0.2*tube_d", "tube_d"), L("fence_w-tube_d", "tube_d"), L("fence_w", "0 mm"), L("fence_w", "-0.9 mm")]), offset=f"jig_x+{f0}")
    C += sketch("Leg fence end bevels", {"origin": ["jig_x", f"jig_y+{w}+fence_w+1 mm", "plate_t+tube_d"], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, poly([[f"{f0}-0.5 mm", "-1.3 mm"], [f"{f0}+1.3 mm", "0.5 mm"], [f"{f0}-0.5 mm", "0.5 mm"]]), poly([[f"{f1}+0.5 mm", "-1.3 mm"], [f"{f1}-1.3 mm", "0.5 mm"], [f"{f1}+0.5 mm", "0.5 mm"]]))
    C += [feature("solid.extrude", "Leg fence", B, sketch="Leg fence section", distance=f"{f1}-({f0})"), feature("solid.extrude", "Leg fence ends", B, "cut", sketch="Leg fence end bevels", distance="fence_w+1.5 mm")]
    # four countersunk holes for wood screws of 4 mm
    for i, (u, v) in enumerate((("-jig_l+8 mm", "-jig_t+12 mm"), ("-jig_l+8 mm", "jig_b-8 mm"), ("jig_r-7 mm", "-jig_t+12 mm"), ("jig_r-6.5 mm", "jig_b-6.5 mm")), 1):
        C += turned(f"Screw hole {i}", u, v, [[mm(0), "-plate_t-1 mm"], [mm(2.2), "-plate_t-1 mm"], [mm(2.2), "-2.2 mm"], [mm(4.4), "0 mm"], [mm(4.4), "1 mm"], [mm(0), "1 mm"]], "cut")
    # engraving: grooves the tube drops into, finished upper leg, marks for the last turn, ruler, words
    cut = dict(start_offset="1 mm", direction="negative", distance="engrave+1 mm"); wide_cut = dict(thin=True, thickness="tube_d+0.3 mm", side="center", **cut); fine_cut = dict(thin=True, thickness="0.8 mm", side="center", **cut)
    tick = lambda at, w, l0, l1: c("sketch.rectangle.two_point", p0=P(f"-jig_l+{n(at-w/2)} mm", f"-jig_t+{n(l0)} mm"), p1=P(f"-jig_l+{n(at+w/2)} mm", f"-jig_t+{n(l1)} mm"))
    C += sketch("Ruler tick", "XY", tick(10, .8, -1, 3), offset=up) + sketch("Ruler 50 tick", "XY", tick(50, 1.4, 2.6, 5.5), offset=up)
    C += [feature("solid.extrude", "Tick 10", B, "cut", sketch="Ruler tick", **cut), feature("solid.extrude", "Tick 50", B, "cut", sketch="Ruler 50 tick", **cut),
          c("solid.pattern.rectangular", features=["Tick 10"], dir1=[1, 0, 0], count1="floor((jig_len-6 mm)/10 mm)", spacing1="10 mm", name="Ruler 10 mm"), c("solid.pattern.rectangular", features=["Tick 50"], dir1=[1, 0, 0], count1="floor((jig_len-6 mm)/50 mm)", spacing1="50 mm", name="Ruler 50 mm")]
    s1 = "steep*(1+spring)"; a1 = lambda ang: P(f"st1_u-bend_r*sin({ang})", f"st1_v-bend_r*(1-cos({ang}))"); s2 = lambda ang: P(f"bend_r*sin({ang})", f"bend_r*(1-cos({ang}))"); s3 = lambda ang: P(f"c2u-bend_r*sin({ang})", f"c2v+bend_r*cos({ang})")
    run1 = f"(st1_v-bend_r*(1-cos({s1}))+jig_t+2 mm)/sin({s1})"                                             # rest of the groove up to the edge of the plate
    C += sketch("Groove station 1 line", "XY", arc(a1("0 deg"), a1(f"{s1}/2"), a1(s1)), line([a1(s1), P(f"st1_u-bend_r*sin({s1})-{run1}*cos({s1})", "-jig_t-2 mm")]), offset=up)
    C += sketch("Groove station 2 line", "XY", line([P("pin_u+coil_r", "0 mm"), P("0 mm", "0 mm")]), arc(P("0 mm", "0 mm"), s2("s_turn/2"), s2("s_turn")), line([s2("s_turn"), s3("s_turn")]), arc(s3("s_turn"), s3("(s_turn-tilt)/2"), s3("-tilt")),
                line([s3("-tilt"), P("p3u+level_end*cos(tilt)", "p3v-level_end*sin(tilt)")]), offset=up)
    C += [feature("solid.extrude", q, B, "cut", sketch=q+" line", **wide_cut) for q in ("Groove station 1", "Groove station 2")]
    # leg after 'ang' beyond the finished position: it leaves the coil as a tangent, r0 to r1 from the coil
    leg = lambda ang, r0, r1: line([P(f"pin_u+coil_r*sin({ang})+({r})*cos({ang})", f"pin_v+coil_r*cos({ang})-({r})*sin({ang})") for r in (r0, r1)]); end = lambda ang, r: (f"pin_u+coil_r*sin({ang})+({r})*cos({ang})", f"pin_v+coil_r*cos({ang})-({r})*sin({ang})")
    r0 = lambda ang: f"(pin_v+coil_r*cos({ang})+tube_d/2+max(8.3 mm,leg_gap+fence_w+1.5 mm))/sin({ang})"      # the marks begin above the line of words and the leg fence
    C += sketch("Finished leg line", "XY", leg("2*dev", "coil_r+4 mm", "leg_high-post_r-26 mm"), offset=up) + sketch("Mark soft line", "XY", leg("2*dev+soft_a", r0("2*dev+soft_a"), r0("2*dev+soft_a")+"+21 mm"), offset=up) + sketch("Mark hard line", "XY", leg("2*dev+hard_a", r0("2*dev+hard_a"), r0("2*dev+hard_a")+"+17 mm"), offset=up)
    C += [feature("solid.extrude", "Finished leg", B, "cut", sketch="Finished leg line", **fine_cut), feature("solid.extrude", "Mark soft", B, "cut", sketch="Mark soft line", **{**fine_cut, "thickness": "1.2 mm"}), feature("solid.extrude", "Mark hard", B, "cut", sketch="Mark hard line", **{**fine_cut, "thickness": "1.2 mm"})]
    # arrow round the pin: the way to wind
    ra = "(coil_r+tube_d/2+4.5 mm)"; q = lambda ang, r=ra: P(f"pin_u-{r}*sin({ang})", f"pin_v-{r}*cos({ang})")
    C += sketch("Winding arrow line", "XY", arc(q("40 deg"), q("80 deg"), q("120 deg")), offset=up) + sketch("Winding arrow head", "XY", poly([q("118 deg", f"({ra}-3 mm)"), q("118 deg", f"({ra}+3 mm)"), q("145 deg")]), offset=up)
    C += [feature("solid.extrude", "Winding arrow", B, "cut", sketch="Winding arrow line", **{**fine_cut, "thickness": "1.4 mm"}), feature("solid.extrude", "Winding arrow tip", B, "cut", sketch="Winding arrow head", **cut)]
    text = lambda name, at, height, **t: sketch(name+" text", "XY", label(at, height, **t), offset=up) + [feature("solid.extrude", name, B, "cut", sketch=name+" text", **cut)]
    su, sv = end("2*dev+soft_a", r0("2*dev+soft_a")+"+21 mm"); hu, hv = end("2*dev+hard_a", r0("2*dev+hard_a")+"+17 mm")
    C += text("Label tube", P("pin_u+coil_r+tube_d/2+2 mm", "jig_b-2.5 mm"), "5 mm", text_expression="'ROHR ' + number(tube_d,0) + ' x ' + number(tube_len,0)")
    C += text("Label leg", P(f"{f1}+2.5 mm", "-tube_d/2-1.8 mm"), "5 mm", text_expression="'SCHENKEL ' + number(leg_total,0) + ' mm'")
    C += text("Label soft", P(f"{su}+2.5 mm", f"{sv}+5 mm"), "5 mm", text="WEICH") + text("Label hard", P(f"{hu}+2.5 mm", f"{hv}+3 mm"), "5 mm", text="HART")
    C += text("Number 1", P("st1_u+post_r+3 mm", "st1_v-bend_r+4 mm"), "8 mm", text="1") + text("Number 2", P("c2u+post_r+3.5 mm", "c2v+2 mm"), "8 mm", text="2") + text("Number 3", P("pin_u-coil_r-tube_d/2-16 mm", "pin_v+4 mm"), "8 mm", text="3")
    C += sketch("Turns text", "XY", label(P("pin_u", "pin_v"), "5 mm", align="center", vertical_align="middle", text_expression="number(turns-0.5,0) + ',5'"), offset=f"plate_t+{pin_h}") + [feature("solid.extrude", "Turns on the pin", B, "cut", sketch="Turns text", **cut)]
    return C + [c("body.print_face", body=B, point=[-60, -88, 0]), c("appearance.assign", bodies=[B], color="#d98f2b")]


# ================================================================ export
def export(design, body, stem, out):
    for sub, ext, opt in (("stl", "stl", {"lay_on_print_faces": body != "Boot", "quality": "fine"}), ("step", "step", {})):
        (out/sub).mkdir(exist_ok=True); p = out/sub/f"{stem}.{ext}"
        r = subprocess.run([SC, "exec", "--in", str(design), "file.export", json.dumps({"path": str(p), "bodies": [body], **opt})], capture_output=True, text=True)
        if r.returncode: raise SystemExit(f"export {p.name}: {r.stderr[-600:]}")
        print(f"   {sub}/{p.name} {p.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    args = sys.argv[1:]; new = dict(a.split("=", 1) for i, a in enumerate(args) if i and args[i-1] == "--set"); plain = [a for i, a in enumerate(args) if not a.startswith("--") and (not i or args[i-1] != "--set")]
    out = pathlib.Path(plain[0]).resolve() if plain else HERE; out.mkdir(parents=True, exist_ok=True); table = {g: [(r[0], new.pop(r[0], r[1]), *r[2:]) for r in rows] for g, rows in {**BOAT_PARAMS, **JIG_PARAMS}.items()}
    if new: raise SystemExit(f"no parameter called {', '.join(new)}")
    only = "--boat-only" in args; run(tidy(parameters(table)+boat()+([] if only else references()+jig())), out/"Dampfboot.sc")
    if "--no-export" not in args:
        for part in ("Boot",) if only else ("Boot", "Biegehilfe"): export(out/"Dampfboot.sc", part, part, out)
