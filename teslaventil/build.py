#!/usr/bin/env python3
"""Builds the closed Tesla valve for clear PETG natively in SolidCraft (headless, nothing imported).
usage: python3 build.py [output folder] [--no-export]        (standard library only; default folder: next to this script)
writes Teslaventil.sc (Teslaventil, Fensterprobe and two reference bodies, water and paper) and stl/ and step/ of both parts.
Every size is a parameter of the design; the table below holds names, values and ranges. Pictures and the sheet come from checks/pictures.py and
../docs/sheets/make_sheets.py, the print project from ../tools/update.py.

How it lies: the window is the plate side, z = 0. The channel lies above it and the roof is on the back, z up. Whoever looks at the window looks along +z and
sees x mirrored, so every word is drawn on a plane whose x runs to the left (WINDOW below). LEICHT is the end at +y, SCHWER the end at -y."""
import json, pathlib, subprocess, sys
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

SC = find_apps.solidcraft()
HERE = pathlib.Path(__file__).resolve().parent
VALVE, STRIP, WATER, PAPER = "Teslaventil", "Fensterprobe", "Wasser (nicht drucken)", "Papierstreifen (nicht drucken)"


# ================================================================ small helpers around the command script (the same as in dampfboot/build.py)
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


def spline(points):
    return c("sketch.spline.control_point", degree=3, points=points)


def label(at, height, **p):
    """text in Arial Bold (on every Mac; the built-in font has no bold face, and thin strokes print badly)"""
    return c("sketch.text", at=at, height=height, font="Arial", bold=True, **p)


def feature(command, name, body, operation="join", **p):
    return c(command, name=name, **({"operation": "new", "body_name": body} if operation == "new" else {"operation": operation, "targets": [body]}), **p)


def tidy(cmds):
    """hide all sketches, so that the design opens with the finished parts only"""
    return cmds+[c("browser.visibility", visible=False, items=[q["params"]["name"] for q in cmds if q["command"] == "sketch.create"])]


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


# ================================================================ parameters
PARAMS = {
    "1 Main sizes": [
        ("valve_l", "240 mm", "Length over all. 236 to 246 (the bed takes 254)"),
        ("cup_hw", "21 mm", "Half of the inside width of the cups. 19 to 22. Wider holds more and makes the cup 1 mm higher per mm"),
        ("waist", "30 mm", "Width of the part between the cups, where the hand holds it. 29 to 36"),
        ("win_t", "1 mm", "Window over the channel, 5 layers of 0.20. 0.8 to 1.2: thinner may leak, thicker is cloudier"),
        ("cup_win", "1.4 mm", "Window of the cups. engrave + 1 mm, so that 1 mm is left behind the letters"),
        ("engrave", "0.4 mm", "Depth of words and lines in the window, 2 layers"),
        ("fill_y", "11 mm", "Fill line below the brim. The water above it gives time to start the watch. 9 to 14"),
        ("rail_h", "10 mm", "Height of the two rails on the back. They make the waist stiff and good to hold. 8 to 14"),
    ],
    "2 Channel": [
        ("ch", "3 mm", "Channel width. 2.8 (with ch_side 2.5) to 3.2 (with ch_side 2.3); the whole valve pattern scales with it"),
        ("ch_side", "2.4 mm", "Height of the upright channel sides. 2.2 to 2.8. Above them the roof slopes at 45 degrees. ch_side + (ch - ridge)/2 must be a multiple of 0.2 mm, the layer height"),
        ("ridge", "1 mm", "Flat ceiling left at the ridge of the channel. 0.8 (with ch_side 2.5) to 1.4: this is what hangs free in print"),
        ("roof_t", "1.2 mm", "Solid roof above the ridge, 6 layers. 1 to 1.6"),
    ],
    "3 Cups": [
        ("wall", "1.8 mm", "Wall of the cups, measured square to it. 1.7 to 2"),
        ("cup_side", "8 mm", "Height of the upright cup sides. 6 to 10. Above them the gable slopes at 45 degrees"),
        ("cup_ridge", "2.8 mm", "Flat ceiling left at the ridge of the cups. 2 to 4.8, cup_hw - cup_ridge/2 should be a multiple of 0.2 mm"),
        ("cup_roof", "1.6 mm", "Thickness at the ridge of the cups, 8 layers"),
        ("fall_z", "25 deg", "The bottom of the cup falls to the window. 20 to 35", "deg"),
        ("fall_x", "20 deg", "The bottom of the cup falls to the channel from both sides. 15 to 30", "deg"),
        ("bev", "0.6 mm", "Bevel at the brim, inside and outside"),
    ],
    "4 Fensterprobe": [
        ("strip_hw", "11 mm", "Half of the inside width of the small cup. 10 to 13"),
        ("strip_cup", "26 mm", "Height of the small cup from the channel to the brim. 20 to 35"),
        ("strip_x", "75 mm", "Place of the strip beside the valve in the design"),
    ],
    "5 Derived, do not edit": [
        ("k1", "1", "helper, always 1: ties fixed sizes to the sketches", ""), ("leg", "5*ch", "main channel from loop to loop"), ("ux", "1/sqrt(10)", "direction of the zigzag across", ""), ("uy", "3/sqrt(10)", "direction of the zigzag along", ""),
        ("run_in", "2*ch", "channel before the first loop"), ("run_out", "6.4*ch", "channel after the last loop"),
        ("pat_l", "(run_in+9*leg+run_out)*uy", "length of the valve pattern with 10 loops"), ("strip_l", "(run_in+leg+run_out)*uy", "length of the pattern with 2 loops"),
        ("ch_h", "ch_side+(ch-ridge)/2", "height of the channel at the ridge"), ("plate_h", "win_t+ch_h+roof_t", "thickness of the waist"),
        ("gable_z", "cup_win+cup_side", "here the gable begins"), ("shift", "wall*sqrt(1+tan(fall_z)^2+tan(fall_x)^2)", "wall below the cup, measured along the valve"),
        ("ret_x", "strip_hw+wall+ch/2", "middle of the return channel of the strip"), ("rail_w", "3.6 mm", "width of the rails, 8 lines of 0.45"),
    ],
}

WINDOW = {"origin": [mm(0), mm(0), mm(0)], "x_dir": [-1, 0, 0], "y_dir": [0, 1, 0]}      # seen from the window side: x runs to the left, the normal points at the reader
CUT = dict(start_offset="1 mm", direction="negative", distance="engrave+1 mm")           # from 1 mm outside the window into it


# ================================================================ channel
def apex(k, length):
    """bend number k of the zigzag"""
    return f"({1 if k % 2 else -1})*leg*ux/2", f"(-{length}/2+(run_in+{k-1}*leg)*uy)"


def ends(count, length):
    """where the zigzag leaves the first and the last bend: below (SCHWER) and above (LEICHT)"""
    (x1, y1), (xn, yn) = apex(1, length), apex(count, length)
    return (f"({x1}-run_in*ux)", f"({y1}-run_in*uy)"), (f"({xn}+run_out*ux)", f"({yn}+run_out*uy)")


def channel(tag, body, count, length, before, after, dx="0 mm"):
    """The hollow of the channel as a new body: upright sides, then a house-shaped roof with a narrow flat ridge.
    At every bend a branch runs straight on for 3.5 channel widths, turns round at radius 1 width and meets the next leg against the flow."""
    at = lambda q: [f"({dx})+{q[0]}", q[1]]; start, end = ends(count, length)
    paths = {"Main": [line([at(q) for q in (*before, start, *[apex(k, length) for k in range(1, count+1)], end, *after)])]}
    for side, ks in (("Loops right", range(1, count+1, 2)), ("Loops left", range(2, count+1, 2))):
        paths[side] = []
        for k in ks:
            (ax, ay), s = apex(k, length), 1 if k % 2 else -1; p = lambda a, b: at((f"{ax}+({s})*(({a})*ux-({b})*uy)", f"{ay}+({a})*uy+({b})*ux"))      # a along the branch, b across it towards the next leg
            paths[side] += [line([p("0*ch", "0*ch"), p("3.5*ch", "0*ch")]), arc(p("3.5*ch", "0*ch"), p("4.5*ch", "ch"), p("3.5*ch", "2*ch")), line([p("3.5*ch", "2*ch"), p("ch*8/3", "2*ch")])]
    C = []
    for i, (name, cmds) in enumerate(paths.items()):
        wall = dict(sketch=f"{tag} {name} line", thin=True, side="center", thickness="ch")
        C += sketch(f"{tag} {name} line", "XY", *cmds, offset="win_t")
        C += [feature("solid.extrude", f"{tag} {name}", body, "join" if i else "new", distance="ch_side", **wall)]
        C += sketch(f"{tag} {name} eaves", "XY", *cmds, offset="win_t+ch_side")
        C += [feature("solid.extrude", f"{tag} {name} roof", body, distance="(ch-ridge)/2", taper="-45 deg", **{**wall, "sketch": f"{tag} {name} eaves"})]
    return C


# ================================================================ cups
def cup(tag, body, inside, tip, sgn, brim, hw, dx="0 mm"):
    """One cup as a new body, its hollow (inside) or its outer shape: a prism with the cross-section of a house along the valve, its bottom cut slanted.
    tip: (x, y) where the channel enters, sgn: which way the cup opens, brim: distance of its rim from y = 0"""
    X = lambda x: f"({dx})+({x})"; top = f"(gable_z+{hw}-cup_ridge/2)"
    if inside: prof = [(f"-{hw}", "cup_win"), (hw, "cup_win"), (hw, "gable_z"), ("cup_ridge/2", top), ("-cup_ridge/2", top), (f"-{hw}", "gable_z")]
    else:
        w, z1, x2 = f"({hw}+wall)", "gable_z+wall*(sqrt(2)-1)", "(cup_ridge/2+wall*sqrt(2)-cup_roof)"
        prof = [(f"-{w}+0.25 mm", mm(0)), (f"{w}-0.25 mm", mm(0)), (w, mm(.5)), (w, z1), (x2, f"{top}+cup_roof"), (f"-{x2}", f"{top}+cup_roof"), (f"-{w}", z1), (f"-{w}", mm(.5))]
    inward, outward = ("negative", "positive") if sgn > 0 else ("positive", "negative")
    C = sketch(f"{tag} section", "XZ", poly([[X(x), f"-({z})"] for x, z in prof]), offset=f"({sgn})*({brim}-bev)")
    C += [feature("solid.extrude", tag, body, "new", sketch=f"{tag} section", distance=f"{brim}-bev-({sgn})*({tip[1]})+20 mm", direction=inward),
          feature("solid.extrude", f"{tag} brim", body, sketch=f"{tag} section", distance="bev+1 mm" if inside else "bev", direction=outward, taper="45 deg" if inside else "-45 deg")]
    # foot of the brim: the bevel of 45 degrees steps back 0.2 mm per layer, so the outer line of the second layer would hang free over the whole brim (45 mm).
    # Up to 0.4 mm the brim therefore goes straight up, 0.25 mm behind the rim, like the steep bevel along the sides
    if not inside:
        C += [feature("solid.box", f"{tag} brim foot", body, corner=[X(f"-({hw}+wall-bev)"), f"{brim}-bev" if sgn > 0 else f"-({brim})+0.25 mm", "0 mm"], length=f"2*({hw}+wall-bev)", width="bev-0.25 mm", height="0.4 mm")]
    # the slanted bottom: it falls to the channel from both sides and to the window, so the cup runs empty
    half, back = f"({hw}+wall+3 mm)", "0 mm" if inside else "shift"; y = lambda x, z: f"{tip[1]}+({sgn})*(({x})*tan(fall_x)+(({z})-cup_win)*tan(fall_z)-({back}))"; far = f"({sgn})*({brim}+3 mm)"
    cut = lambda z: poly([[X(f"{tip[0]}-ch/2"), y("0 mm", z)], [X(f"{tip[0]}+ch/2"), y("0 mm", z)], [X(half), y(f"{half}-({tip[0]})-ch/2", z)], [X(half), far], [X(f"-{half}"), far], [X(f"-{half}"), y(f"{half}+({tip[0]})-ch/2", z)]])
    C += sketch(f"{tag} bottom low", "XY", cut("-1 mm"), offset="-1 mm") + sketch(f"{tag} bottom high", "XY", cut(f"{top}+4 mm"), offset=f"{top}+4 mm")
    return C+[feature("solid.loft", f"{tag} bottom", body, "intersect", sections=[{"sketch": f"{tag} bottom low"}, {"sketch": f"{tag} bottom high"}])]


def engraving(tag, body, words, sgn, brim, size, half, dx="0 mm", arrow=True, dashes=8):
    """dashed line, word and arrow in the window. sgn = -1 turns them round, so that they stand upright when this end is on top.
    The line is dashed because the strands of the next layer run along it: a full line would leave one hanging free over 39 mm"""
    far = lambda dy: f"({sgn})*({brim}-fill_y-({dy}))"; X = lambda x: f"-({dx})+({x})"
    dash = f"((2*({half})+1.4 mm)/{dashes}-1.4 mm)"; x0 = lambda i: f"-({half})+{i}*({dash}+1.4 mm)"
    C = sketch(f"{tag} fill line", WINDOW, *[c("sketch.rectangle.two_point", p0=[X(x0(i)), far("0.6 mm")], p1=[X(f"{x0(i)}+{dash}"), far("-0.6 mm")]) for i in range(dashes)])
    C += sketch(f"{tag} word", WINDOW, label([X(mm(0)), far(f"{n(size+2.6)} mm")], mm(size), text=words, align="center", angle=0 if sgn > 0 else 180))
    C += [feature("solid.extrude", f"{tag} {q} cut", body, "cut", sketch=f"{tag} {q}", **CUT) for q in ("fill line", "word")]
    if arrow:                                                                             # drawn with thin strokes: the strands of the next layer cross nothing wider than 3 mm
        P = lambda x, v: [X(mm(x)), far(f"{n(size+4.4+v)} mm")]
        C += sketch(f"{tag} arrow", WINDOW, line([P(0, 0), P(0, 8)]), line([P(-3.6, 4), P(0, 8), P(3.6, 4)]))
        C += [feature("solid.extrude", f"{tag} arrow cut", body, "cut", sketch=f"{tag} arrow", thin=True, thickness="1.4 mm", side="center", **CUT)]
    return C


# ================================================================ Teslaventil
def valve():
    B, w, k, e, h = VALVE, "(cup_hw+wall)", "waist/2", "pat_l/2", "valve_l/2"; start, end = ends(10, "pat_l"); C = [c("component.create", name=B, parent="root", activate=True)]
    # the bevel at the bed is steep (0.5 mm high, 0.25 mm wide), so that the outer line of the second layer still rests on the first
    # waist: a plate shaped like an hourglass, two rails on its back; it ends inside the cups
    side = lambda x, y: [[f"({x})*({p[0]})", f"({y})*({p[1]})"] for p in ((w, f"{e}+6 mm"), (w, f"{e}-6 mm"), (k, f"{e}-6 mm"), (k, f"{e}-18 mm"))]; tail = lambda x, y: [f"({x})*{w}", f"({y})*({e}+20 mm)"]
    edge = lambda x: [line([tail(x, 1), side(x, 1)[0]]), spline(side(x, 1)), line([side(x, 1)[3], side(x, -1)[3]]), spline(side(x, -1)), line([side(x, -1)[0], tail(x, -1)])]
    C += sketch("Waist outline", "XY", *edge(1), line([tail(1, -1), tail(-1, -1)]), *edge(-1), line([tail(-1, 1), tail(1, 1)]))
    C += [feature("solid.extrude", "Waist", B, "new", sketch="Waist outline", distance="plate_h")]
    for x, nm in ((1, "right"), (-1, "left")):
        C += sketch(f"Rail {nm} line", "XY", *edge(x), offset="plate_h-1 mm")
        C += [feature("solid.extrude", f"Rail {nm}", B, sketch=f"Rail {nm} line", distance="rail_h-plate_h+1 mm", thin=True, thickness="rail_w", side="outside")]
    C += [c("solid.chamfer", name="Rail bevels", body=B, distance="1 mm", edges=[[15, 0, 10], [-15, 0, 10], [11.4, 0, 10], [-11.4, 0, 10]]), c("solid.chamfer", name="Window bevel", body=B, distance="0.5 mm", distance2="0.25 mm", edges=[[15, 0, 0], [-15, 0, 0]])]
    # cups: outer shapes first, then the hollow of channel and cups in one piece
    for tag, tip, sgn in (("Cup leicht", end, 1), ("Cup schwer", start, -1)):
        C += cup(tag+" outside", tag, False, tip, sgn, h, "cup_hw"); C += [c("solid.combine", name=f"Join {tag}", target=B, tools=[tag], operation="join")]
    hollow = WATER; C += channel("Channel", hollow, 10, "pat_l", [(start[0], f"{start[1]}-4 mm")], [(end[0], f"{end[1]}+4 mm")])
    for tag, tip, sgn in (("Cup leicht", end, 1), ("Cup schwer", start, -1)):
        C += cup(tag+" inside", tag+" hollow", True, tip, sgn, h, "cup_hw"); C += [c("solid.combine", name=f"Join {tag} hollow", target=hollow, tools=[tag+" hollow"], operation="join")]
    C += [c("solid.combine", name="Hollow", target=B, tools=[hollow], operation="cut", keep_tools=True)]
    C += engraving("Leicht", B, "LEICHT", 1, h, 6, "cup_hw-1.5 mm") + engraving("Schwer", B, "SCHWER", -1, h, 6, "cup_hw-1.5 mm")
    for x, words, size in ((1, "TESLAVENTIL", 5.4), (-1, "LEICHT ODER SCHWER?", 5.4)):                                # on the outer faces of the rails
        nm = "Title" if x > 0 else "Question"
        C += sketch(nm+" text", {"origin": [f"({x})*waist/2", mm(0), mm(0)], "x_dir": [0, x, 0], "y_dir": [0, 0, 1]}, label([mm(0), "rail_h/2"], mm(size), text=words, align="center", vertical_align="middle"))
        C += [feature("solid.extrude", nm, B, "cut", sketch=nm+" text", start_offset="1 mm", direction="negative", distance="1.4 mm")]
    # reference: water up to the line of LEICHT and down to the end of the channel; white paper between the rails
    C += [c("solid.box", name="Water ends at the line", operation="cut", targets=[hollow], corner=["-60 mm", f"{h}-fill_y", "-5 mm"], length="120 mm", width="40 mm", height="60 mm"),
          c("solid.box", name="Lower cup is empty", operation="cut", targets=[hollow], corner=["-60 mm", f"-{h}-10 mm", "-5 mm"], length="120 mm", width=f"{h}-pat_l/2+10 mm", height="60 mm"),
          c("solid.box", name="Paper", operation="new", body_name=PAPER, corner=["-(waist/2-rail_w-0.5 mm)", "-60 mm", "plate_h"], length="waist-2*rail_w-1 mm", width="120 mm", height="0.2 mm")]
    return C+[c("body.print_face", body=B, point=[0, 0, 0]), c("appearance.assign", bodies=[B], color="#cfe3ea", opacity=0.45), c("appearance.assign", bodies=[hollow], color="#1f5fd0"), c("appearance.assign", bodies=[PAPER], color="#ffffff")]


# ================================================================ Fensterprobe
def strip():
    """Short piece with two loops, a small cup and a channel that comes up again beside it: closed below, so it can stand full of water. Same window, roof and walls as the valve"""
    B, dx, brim, hw = STRIP, "strip_x", "(strip_l/2+strip_cup)", "strip_hw"; start, end = ends(2, "strip_l"); X = lambda x: f"{dx}+({x})"
    left, right, low, high, r = f"-({hw}+wall)", "ret_x+ch/2+2.6 mm", f"-(strip_l/2+12.2 mm)", f"{brim}-bev", mm(3); q = f"{mm(3)}*(1-sqrt(0.5))"
    C = [c("component.create", name=B, parent="root", activate=True)]
    C += sketch("Strip outline", "XY", arc([X(left), f"{low}+{r}"], [X(f"{left}+{q}"), f"{low}+{q}"], [X(f"{left}+{r}"), low]), line([[X(f"{left}+{r}"), low], [X(f"{right}-{r}"), low]]), arc([X(f"{right}-{r}"), low], [X(f"{right}-{q}"), f"{low}+{q}"], [X(right), f"{low}+{r}"]),
                line([[X(right), f"{low}+{r}"], [X(right), f"{high}-{r}"]]), arc([X(right), f"{high}-{r}"], [X(f"{right}-{q}"), f"{high}-{q}"], [X(f"{right}-{r}"), high]), line([[X(f"{right}-{r}"), high], [X(left), high], [X(left), f"{low}+{r}"]]))
    C += [feature("solid.extrude", "Strip", B, "new", sketch="Strip outline", distance="plate_h"), c("solid.chamfer", name="Strip bevel", body=B, distance="0.5 mm", distance2="0.25 mm", edges=[[93.4, 0, 0]])]
    C += cup("Small cup outside", "Small cup", False, end, 1, brim, hw, dx) + [c("solid.combine", name="Join small cup", target=B, tools=["Small cup"], operation="join")]
    # the way back runs at 45 degrees: a stretch straight across the strip would lie along the strands of the roof, and they would hang free over its whole length
    turn = [(f"({start[0]}+ret_x)/2", f"({start[1]}-(ret_x-{start[0]})/2)"), ("ret_x", start[1])]
    C += channel("Strip channel", "Strip hollow", 2, "strip_l", [("ret_x", f"{brim}+1 mm"), *turn[::-1]], [(end[0], f"{end[1]}+4 mm")], dx)
    C += cup("Small cup inside", "Small cup hollow", True, end, 1, brim, hw, dx) + [c("solid.combine", name="Strip hollow in one", target="Strip hollow", tools=["Small cup hollow"], operation="join"), c("solid.combine", name="Strip hollow cut", target=B, tools=["Strip hollow"], operation="cut")]
    C += engraving("Probe", B, "PROBE", 1, brim, 4, "strip_hw-1.5 mm", dx, arrow=False, dashes=4)
    return C+[c("body.print_face", body=B, point=[75, 0, 0]), c("appearance.assign", bodies=[B], color="#cfe3ea", opacity=0.45)]


# ================================================================ export
def export(design, body, stem, out):
    for sub, ext, opt in (("stl", "stl", {"lay_on_print_faces": True, "quality": "fine"}), ("step", "step", {})):
        (out/sub).mkdir(exist_ok=True); p = out/sub/f"{stem}.{ext}"
        r = subprocess.run([SC, "exec", "--in", str(design), "file.export", json.dumps({"path": str(p), "bodies": [body], **opt})], capture_output=True, text=True)
        if r.returncode: raise SystemExit(f"export {p.name}: {r.stderr[-600:]}")
        print(f"   {sub}/{p.name} {p.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; out = pathlib.Path(args[0]).resolve() if args else HERE; out.mkdir(parents=True, exist_ok=True)
    run(tidy(parameters(PARAMS)+valve()+strip()), out/"Teslaventil.sc")
    if "--no-export" not in sys.argv:
        for b in (VALVE, STRIP): export(out/"Teslaventil.sc", b, b, out)
