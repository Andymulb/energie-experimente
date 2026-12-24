#!/usr/bin/env python3
"""Wasserkraftwerk - Prüfstand: builds the whole test bench natively in SolidCraft (headless command line).
usage: python3 build.py [OUTDIR] [--only=Becken,Speicherbecken,...] [--no-export]        --only needs an OUTDIR, it writes a design with these parts alone
Needs only the Python standard library and the installed SolidCraft app. All sizes in mm.
Frame: x across (+x = generator side), y along (tower at -y), z up from the table."""
import json, pathlib, subprocess, sys, tempfile
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps

SC = find_apps.solidcraft()
NAME = "Wasserkraftwerk - Prüfstand"
S2 = 0.7071067811865476


class Design:
    """Collects SolidCraft commands. Every sketch is drawn with expressions, so it follows the parameters."""
    def __init__(self): self.C = []; self.groups = 0; self.feats = []; self.start = 0
    def do(self, command, **params):
        if command == "sketch.create": params["name"] += " sketch"                # so a sketch never has the name of a feature
        for k in ("sketch", "path_sketch"):
            if k in params: params[k] += " sketch"
        if command == "sketch.create" or command.startswith("solid."):
            assert params["name"] not in self.feats, f"name used twice: {params['name']}"; self.feats.append(params["name"])
        self.C.append({"command": command, "params": params})
    def folder(self, title):
        """timeline folder with everything built since the last folder"""
        if self.feats[self.start:]: self.do("timeline.group", name=title, features=self.feats[self.start:]); self.start = len(self.feats)
    def par(self, name, expr, comment, **k): self.do("parameters.add", name=name, expression=expr, comment=comment, **({"favorite": True} if name in FAVOURITES else {}), **k)
    def group(self, name, names):
        self.groups += 1; self.do("parameters.group.create", name=name)
        for n in names: self.do("parameters.group.assign", name=n, group=self.groups)
    # --- planes
    @staticmethod
    def XY(z="0 mm"): return {"origin": [0, 0, z], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}          # normal +z
    @staticmethod
    def YZ(x="0 mm"): return {"origin": [x, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}          # normal +x
    @staticmethod
    def XZ(y="0 mm"): return {"origin": [0, y, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}          # normal -y
    # --- sketches
    def sketch(self, name, plane): self.do("sketch.create", name=name, plane=plane)
    def finish(self): self.do("sketch.solve"); self.do("sketch.finish")
    def poly(self, name, plane, pts, fillets=()):
        """closed polygon; fillets = [(corner numbers, radius)], corner 0 = first point"""
        self.sketch(name, plane); self.do("sketch.line", points=pts, closed=True); n = len(pts)
        for corners, r in fillets: self.do("sketch.fillet", points=[f"l{c if c else n}.end" for c in corners], radius=r)
        self.finish()
    def polys(self, name, plane, many):
        self.sketch(name, plane)
        for pts in many: self.do("sketch.line", points=pts, closed=True)
        self.finish()
    def rrect(self, name, plane, x0, y0, x1, y1, r):
        self.sketch(name, plane); self.do("sketch.rectangle.rounded", p0=[x0, y0], p1=[x1, y1], radius=r); self.finish()
    def circles(self, name, plane, many):
        self.sketch(name, plane)
        for cx, cy, r in many: self.do("sketch.circle.center", center=[cx, cy], radius=r)
        self.finish()
    # --- features
    def new(self, body, sketch, name, **k): self.do("solid.extrude", sketch=sketch, operation="new", name=name, body_name=body, **k)
    def join(self, body, sketch, name, **k): self.do("solid.extrude", sketch=sketch, operation="join", targets=[body], name=name, **k)
    def cut(self, body, sketch, name, **k): self.do("solid.extrude", sketch=sketch, operation="cut", targets=[body], name=name, **k)
    def component(self, name): self.do("component.create", name=name, parent="root", activate=True)


# ----------------------------------------------------------------------------------------------------------------------
def parameters(d):
    fixed = [("bw", "100 mm", "Width of basin and tank. FIXED: bearings, gears and wheel are made for it"),
             ("by0", "-50 mm", "Front edge of the basin (tower side). FIXED"), ("by1", "170 mm", "Rear edge of the basin. Range 165 to 190"),
             ("rim_z", "82 mm", "Height of the basin rim. FIXED"), ("axis_y", "84 mm", "Wheel axis, y. FIXED, the wheel design has the same value"),
             ("axis_z", "102 mm", "Wheel axis, height above the table. FIXED"), ("gear_c", "39 mm", "Distance of wheel axis and generator axis. FIXED by the gear pair"),
             ("motor_x", "46.4 mm", "Front face of the generator motor. FIXED"), ("pad_x", "45.5 mm", "Face of the thrust pads that guide the wheel sideways. FIXED: gear and nut end at 44.5, so the wheel has 1 mm play on each side"),
             ("nozzle_y", "38 mm", "Axis of the jet, y (x is 0): 46 mm beside the axle. Range 34 to 38; children's wheels run worse with less"), ("post_len", "250 mm", "Length of the four posts. Range 200 to 300; the jet gets weaker with short posts"),
             ("sock_z0", "50 mm", "Height at which the posts stand in the basin. Range 45 to 55")]
    bought = [("axle_d", "4 mm", "Diameter of the bought stainless axle: 3, 4 or 5"),
              ("pipe_d", "20 mm", "Outside diameter of the plastic installation pipe used as posts: 16, 20 or 25"),
              ("pipe_id", "17 mm", "Inside diameter of that pipe (measure it): 13 for pipe 16, 17 for 20, 21.5 for 25"),
              ("shaft_d", "2 mm", "Motor shaft, only drawn for reference"),
              ("hose_id", "8 mm", "Inside diameter of the pump hose: 6, 8 or 10. The hose outside must be at least 1 mm thinner than riser_id"), ("pump_d", "hose_id", "Outlet of the pump, only drawn for reference: the hose is pushed over it"),
              ("rf_d", "24.7 mm", "Pocket for the round motor RF-300 (24.4): motor diameter + 0.3. Range 22 to 25"), ("rf_l", "12.3 mm", "Length of that motor without shaft and boss. Range 10 to 35"),
              ("m130_d", "20.7 mm", "Pocket for the 130 motor, across the round sides: motor (20.4) + 0.3. Range 20 to 25"), ("m130_f", "15.7 mm", "Pocket for the 130 motor, across the flats: motor (15.4) + 0.3. Range 15 to 20"), ("m130_l", "25 mm", "Length of that motor without shaft and boss. Range 10 to 35")]
    walls = [("wall", "1.6 mm", "Walls that hold water: 1.6 (4 lines, tight and fastest) or 1.26 (3 lines, Arachne; lighter, not faster)"), ("floor_t", "1.2 mm", "Floor of the basin, 1.2 to 2"),
             ("tank_floor", "1.6 mm", "Floor of the upper tank, 1.2 to 2"), ("lip", "3 mm", "How far the basin rim stands out: grip and stiffness. 2 to 4"),
             ("guard_z", "134 mm", "Top of the splash guard left and right of the jet. Range 120 to 150"), ("front_z", "118 mm", "Top of the splash guard on the tower side, lower than guard_z. Range 95 to 128"),
             ("guard_t", "2.4 mm", "Thickness of the splash guard, it grows outwards. 2.4 = 6 lines, solid if the basin is printed with 3 wall loops. Range wall to 3"),
             ("screen_z", "120 mm", "Top of the screen at the generator. Range 118 to 140")]
    fits = [("slot_gap", "0.5 mm", "Play of the axle in its slot (diameter), 0.4 to 0.8"), ("rib_bite", "0.1 mm", "How deep each crush pip of the basin bites into the post (radius). Larger = tighter, 0 to 0.2. The Passprobe has the same value"),
            ("tank_bite", "0 mm", "The same for the tank, which only sits on the posts by its weight. -0.1 to 0.05"), ("cap_gap", "0.25 mm", "Play of the filling cap on the riser (radius), 0.2 to 0.4"),
            ("slide_gap", "0.15 mm", "Side play of the generator mount in its frame, 0.1 to 0.25")]
    water = [("tank_h", "82 mm", "Outside height of the upper tank. At least over_h + 20"), ("over_h", "60 mm", "Height of the overflow crest above the tank floor = water level of every test. Range 45 to 60"),
             ("riser_h", "72 mm", "Top of the riser pipe above the tank floor. At least over_h + 12"), ("riser_x", "0 mm", "Place of the riser (hose) in the tank, x. The pump stands right below it. Range -12 to 12"), ("riser_y", "-12 mm", "Place of the riser, y. Range -16 to -8"),
             ("bore_a", "8 mm", "Bore of the large nozzle, 7 to 9"), ("bore_b", "6 mm", "Bore of the small nozzle, 5 to 7"), ("run_max", "axis_z-66 mm", "Highest water level while the pump runs: 6 mm below the wheel"), ("run_min", "24 mm", "Lowest water level while the pump runs, so that the pump draws no air. 20 to 28")]
    derived = [("corner_r", "pipe_d/2+2 mm", "Outside corner radius of basin and tank; the posts stand in its centre"),
               ("post_c", "bw/2-corner_r", "Distance of the posts from the middle, in x and y"), ("bore_r", "corner_r-wall", "Radius of the post sockets: concentric with the corners, so all walls stay exactly 4 lines thick; the crush pips take up the play"),
               ("tab_x", "54.4 mm", "Outside face of the bearings. FIXED"), ("tank_z", "sock_z0+post_len-20 mm", "Underside of the tank above the table"),
               ("riser_id", "pipe_id-3.5 mm", "Inside diameter of the riser (hose) and of the overflow neck"), ("riser_w", "0.84 mm", "Wall of the riser: 2 lines"),
               ("gen_y", "axis_y+gear_c", "Generator axis, y"), ("gen_h", "15 mm", "Half width of the window for the generator mount. FIXED for all mounts"),
               ("groove", "1.5 mm", "Depth of the V groove that guides the generator mount"), ("frame_w", "3.1 mm", "Frame beside the generator window"), ("ring_w", "1.6 mm", "Wall of the post sockets in the basin: 1.6, 1.26 or 0.84"), ("ring_b", "3.2 mm", "Wall of the upper 10 mm of these sockets, where a push on the tank acts. 1.6 to 3.2"), ("window_w", "4 mm", "Width of the windows in the post sockets"),
               ("tab_top", "axis_z+14 mm", "Top of the bearings"), ("foot_out", "25 mm", "How far the feet stand out, 20 to 35")]
    for name, group in (("Fixed interfaces", fixed), ("Bought parts", bought), ("Walls", walls), ("Fits", fits), ("Water", water), ("Derived sizes", derived)):
        for p in group: d.par(*p)
        d.group(name, [p[0] for p in group])
    d.par("oct", "sqrt(2)-1", "Number for regular octagons", unit="")


OCT = "oct"


def octagon(a, top):
    """lower half of an octagon with apothem a around the generator axis, open to the top (y, z)"""
    y, z = "gen_y", "axis_z"
    return [[f"{y}-({a})", top], [f"{y}-({a})", f"{z}-({a})*{OCT}"], [f"{y}-({a})*{OCT}", f"{z}-({a})"], [f"{y}+({a})*{OCT}", f"{z}-({a})"], [f"{y}+({a})", f"{z}-({a})*{OCT}"], [f"{y}+({a})", top]]


def axial(px, py, dx=1, dy=0):
    """vertical plane through a post axis: sketch x = radius, sketch y = height above the table"""
    return {"origin": [px, py, 0], "x_dir": [dx, dy, 0], "y_dir": [0, 0, 1]}


PIPS = [(f"cos({a} deg)", f"sin({a} deg)") for a in (22.5, 112.5, 202.5, 292.5)]      # crush pips: turned by 22.5 deg, so an octagonal post with its flats parallel to the walls is held at its corners


def turned(d, body, name, px, py, pts, operation="cut", **k):
    """revolved feature around the vertical axis (px, py); pts = (radius, height)"""
    d.poly(name, axial(px, py), pts)
    t = {"body_name": body} if operation == "new" else {"targets": [body]}
    d.do("solid.revolve", sketch=name, axis="y", operation=operation, name=name, **t, **k)


# ----------------------------------------------------------------------------------------------------------------------
def becken(d):
    B = "Becken"; d.component(B)
    # block with rim: 45 deg flare and band
    d.rrect("Basin outline", d.XY(), "-bw/2", "by0", "bw/2", "by1", "corner_r")
    d.new(B, "Basin outline", "Basin block", distance="rim_z")
    d.do("solid.chamfer", edges=[[0, -50, 0]], distance="0.4 mm", body=B, name="Bed chamfer")
    d.join(B, "Basin outline", "Rim flare", start_offset="rim_z-1.2 mm-lip", distance="lip", taper="45 deg")
    d.rrect("Rim outline", d.XY("rim_z-1.2 mm"), "-bw/2-lip", "by0-lip", "bw/2+lip", "by1+lip", "corner_r+lip")
    d.join(B, "Rim outline", "Rim band", distance="1.2 mm")
    d.do("solid.fillet", edges=[[0, -53, 82]], radius="0.8 mm", body=B, name="Rim rounding")
    # bearings: the same tab left and right; the last 1.4 mm outside the rim start with a 45 deg slope
    y, t = "axis_y", "tab_top"
    d.poly("Bearing tab", d.YZ(), [[f"{y}-21 mm", "rim_z-1.1 mm"], [f"{y}+21 mm", "rim_z-1.1 mm"], [f"{y}+21 mm", "rim_z-0.6 mm"], [f"{y}+11 mm", "rim_z-0.6 mm"], [f"{y}+11 mm", t],
                                   [f"{y}-11 mm", t], [f"{y}-11 mm", "rim_z-0.6 mm"], [f"{y}-21 mm", "rim_z-0.6 mm"]], [((3, 6), "9.9 mm"), ((4, 5), "2.9 mm")])
    d.poly("Bearing face", d.YZ(), [[f"{y}-11 mm", "rim_z-1.1 mm"], [f"{y}+11 mm", "rim_z-1.1 mm"], [f"{y}+11 mm", t], [f"{y}-11 mm", t]], [((2, 3), "2.9 mm")])
    d.join(B, "Bearing tab", "Bearing right", start_offset="bw/2-3 mm", distance="lip+3 mm-0.1 mm")
    d.join(B, "Bearing tab", "Bearing left", start_offset="-bw/2-lip+0.1 mm", distance="lip+3 mm-0.1 mm")
    d.join(B, "Bearing face", "Bearing face right", start_offset="bw/2+lip-0.2 mm", distance="tab_x-bw/2-lip+0.2 mm", taper="-45 deg")
    d.join(B, "Bearing face", "Bearing face left", start_offset="-bw/2-lip+0.2 mm", direction="negative", distance="tab_x-bw/2-lip+0.2 mm", taper="-45 deg")
    # frame of the generator window: one 6 mm thick block with the right bearing, its rear post gets wider towards the rim
    fl, fr = "gen_y-gen_h-frame_w", "gen_y+gen_h+frame_w"
    F = [[f"{y}+7 mm", "rim_z-1.1 mm"], [fr+"+11 mm", "rim_z-1.1 mm"], [fr, "screen_z-4 mm"], [fr, "screen_z+1 mm"], [fl, "screen_z+1 mm"], [fl, f"{t}-2 mm"], [f"{y}+7 mm", f"{t}-2 mm"]]
    for n in ("Generator frame", "Generator frame face"): d.poly(n, d.YZ(), F, [((3, 4), "3 mm"), ((2,), "12 mm"), ((5,), "3 mm")])
    d.join(B, "Generator frame", "Generator frame", start_offset="bw/2-3 mm", distance="lip+3 mm-0.1 mm")
    d.join(B, "Generator frame face", "Generator frame face", start_offset="bw/2+lip-0.2 mm", distance="tab_x-bw/2-lip+0.2 mm", taper="-45 deg")
    # splash guard: the walls go on upwards on three sides of the tower, where the jet hits the wheel and drops fly off; behind the bearing only the generator is screened.
    # The low rim at the left and at the rear is the lowest edge of the basin, far away from the pump cable
    hi = "max(guard_z, screen_z)+6 mm"
    go = "(guard_t-wall)"      # so much it stands out over the wall below
    d.rrect("Guard outline", d.XY("rim_z-1.7 mm"), f"-bw/2-{go}", f"by0-{go}", f"bw/2+{go}", f"by1+{go}", f"corner_r+{go}")
    d.new("Guard", "Guard outline", "Splash guard", distance=f"{hi}-rim_z+1.7 mm")
    d.poly("Guard side view", d.YZ("-bw/2-5 mm"), [["by0-20 mm", "front_z"], ["by0+21 mm", "front_z"], ["by0+42 mm", "guard_z"], [f"{y}-33 mm", "guard_z"], [f"{y}-9 mm", f"{t}-2.5 mm"], [fl+"+1 mm", f"{t}-2.5 mm"], [fl+"+1 mm", "screen_z"], [fr+"-1 mm", "screen_z"],
                                                   [fr+"+8 mm", "rim_z-1.2 mm"], ["by1+5 mm", "rim_z-1.2 mm"], ["by1+5 mm", hi+"+2 mm"], ["by0-20 mm", hi+"+2 mm"]], [((1, 2), "18 mm"), ((3,), "24 mm"), ((4,), "10 mm"), ((5,), "6 mm")])
    d.cut("Guard", "Guard side view", "Guard side contour", distance="bw+10 mm")
    d.poly("Guard opening", d.XY("rim_z-1.2 mm"), [["-bw/2-5 mm", y], ["bw/2-20 mm", y], ["bw/2-20 mm", "by1+5 mm"], ["-bw/2-5 mm", "by1+5 mm"]])
    d.cut("Guard", "Guard opening", "Guard opening left and rear", distance=f"{hi}-rim_z+4 mm")
    d.do("solid.combine", target=B, tools=["Guard"], operation="join", name="Join guard")
    # hollow: the cavity is built as a tool with the sockets and their 45 deg corbels left out, then cut in one step
    d.rrect("Cavity outline", d.XY("floor_t"), "-bw/2+wall", "by0+wall", "bw/2-wall", "by1-wall", "corner_r-wall")
    d.new("Cavity", "Cavity outline", "Cavity tool", distance="max(guard_z, screen_z)+10 mm")
    d.do("solid.chamfer", edges=[[0, -48.4, 1.2]], distance="1.5 mm", body="Cavity", name="Floor chamfer")
    # post sockets: a ring with a 45 deg seat for the post end narrows to a tube that leans at 45 deg into the wall (overflow water and drops run through)
    n = "(pipe_id/2-0.5 mm)"; zs = "sock_z0+bore_r-pipe_d/2"; zn = f"{zs}-bore_r+{n}"
    for tag, sx, sy, dx, dy in (("front left", "-", "-", -S2, -S2), ("front right", "", "-", S2, -S2), ("rear left", "-", "", -1, 0), ("rear right", "", "", 1, 0)):
        px, py = sx+"post_c", sy+"post_c"
        turned(d, "Cavity", f"Socket {tag}", px, py, [["bore_r", "rim_z-1.2 mm"], ["bore_r", zs], [n, zn], [f"{n}+ring_w", zn], ["bore_r+ring_w", zs], ["bore_r+ring_w", "rim_z-10 mm-ring_b+ring_w"], ["bore_r+ring_b", "rim_z-10 mm"], ["bore_r+ring_b", "rim_z-0.6 mm"], ["bore_r+0.6 mm", "rim_z-0.6 mm"]])
        d.sketch(f"Socket path {tag}", {"origin": [px, py, 0], "x_dir": [dx, dy, 0], "y_dir": [0, 0, 1]})
        d.do("sketch.line", points=[["0", f"{zn}+0.25 mm"], [f"bore_r+{n}+ring_w", f"{zn}+0.25 mm-bore_r-{n}-ring_w"]]); d.finish()
        d.circles(f"Socket tube {tag}", d.XY(f"{zn}+0.25 mm"), [(px, py, n), (px, py, f"{n}+ring_w")])
        d.do("solid.sweep", sketch=f"Socket tube {tag}", path_sketch=f"Socket path {tag}", path=["l1"], orientation="parallel", operation="cut", targets=["Cavity"], name=f"Socket tube {tag}")
        d.do("browser.visibility", items=[f"Socket path {tag} sketch", f"Socket tube {tag} sketch"], visible=False)
    d.do("solid.combine", target=B, tools=["Cavity"], operation="cut", name="Hollow basin")
    four = [(sx+"post_c", sy+"post_c") for sx in ("", "-") for sy in ("", "-")]
    # the leaning tube is open below: a slot takes away its middle down to the wall, so no puddle stays behind. The slot has a 45 deg gable, so the tube closes above it like a pointed arch
    o, r, zd = "(bore_r-pipe_id/2+0.8 mm)", "(pipe_id/2-1 mm)", f"{zn}-1 mm"
    for tag, py, dx, dy in (("front left", "-post_c", -S2, -S2), ("rear left", "post_c", -1, 0)):
        d.sketch(f"Drain slot {tag}", d.XY(zd)); d.do("sketch.slot.center_to_center", p0=[f"-post_c+{o}*({dx})", f"{py}+{o}*({dy})"], p1=[f"-post_c-6 mm*({dx})", f"{py}-6 mm*({dy})"], width=f"2*{r}"); d.finish()
        d.new(f"Drain {tag}", f"Drain slot {tag}", f"Drain tool {tag}", direction="negative", distance="34 mm")
        d.poly(f"Drain gable {tag}", {"origin": ["-post_c", py, 0], "x_dir": [-dy, dx, 0], "y_dir": [0, 0, 1]}, [[f"-{r}-2 mm", f"{zd}-{r}-2 mm"], ["0", zd], [f"{r}+2 mm", f"{zd}-{r}-2 mm"], [f"{r}+2 mm", f"{zd}+2 mm"], [f"-{r}-2 mm", f"{zd}+2 mm"]])
        d.cut(f"Drain {tag}", f"Drain gable {tag}", f"Drain gable {tag}", direction="symmetric", distance="60 mm")
    d.do("solid.mirror", bodies=["Drain front left", "Drain rear left"], plane="YZ", name="Drains on the right")
    d.do("solid.combine", target=B, tools=["Drain front left", "Drain rear left", "Drain front left (2)", "Drain rear left (2)"], operation="cut", name="Socket drains")
    # windows towards the middle: less to print and easy to rinse. The thick upper ring and the foot stay closed
    for tag, q in (("A", 1), ("B", -1)):
        lo, up = "sock_z0+6.05 mm", "rim_z-11.6 mm"
        d.poly(f"Socket window {tag}", {"origin": [0, 0, 0], "x_dir": [-S2, q*S2, 0], "y_dir": [0, 0, 1]}, [["-window_w/2", lo], ["window_w/2", lo], ["window_w/2", f"{up}-window_w/2"], ["0", up], ["-window_w/2", f"{up}-window_w/2"]])
        d.cut(B, f"Socket window {tag}", f"Socket windows {tag}", direction="symmetric", distance="2*post_c*sqrt(2)")
    d.circles("Crush pips", d.XY("sock_z0+6 mm"), [(f"{x}+pip_r*{ax}", f"{yy}+pip_r*{ay}", "pip_w/2") for x, yy in four for ax, ay in PIPS])
    d.join(B, "Crush pips", "Crush pips low", direction="symmetric", distance="5 mm", taper="-12 deg")
    d.join(B, "Crush pips", "Crush pips high", direction="symmetric", start_offset="rim_z-sock_z0-11 mm", distance="5 mm", taper="-12 deg")
    # thrust pads, axle slots, drip channel under the axle
    for tag, s in (("right", ""), ("left", "-")):
        d.do("solid.cone", radius="bw/2-0.6 mm-pad_x+5 mm", top_radius="5 mm", height="bw/2-0.6 mm-pad_x", base=[f"{s}(bw/2-0.6 mm)", y, "axis_z"], axis=[1 if s else -1, 0, 0], operation="join", targets=[B], name=f"Thrust pad {tag}")
    sw = "(axle_d+slot_gap)/2"; zc = "axis_z+slot_gap/2"
    d.sketch("Axle slot", d.YZ("-bw/2-10 mm"))
    d.do("sketch.line", points=[[f"{y}-{sw}", zc], [f"{y}-{sw}", "axis_z+5 mm"], [f"{y}-5.2 mm", f"{t}-2.9 mm"]])
    d.do("sketch.arc.center_point", center=[f"{y}-8.1 mm", f"{t}-2.9 mm"], start=[f"{y}-5.2 mm", f"{t}-2.9 mm"], end=[f"{y}-8.1 mm", t])
    d.do("sketch.line", points=[[f"{y}-8.1 mm", t], [f"{y}-8.1 mm", f"{t}+3 mm"], [f"{y}+8.1 mm", f"{t}+3 mm"], [f"{y}+8.1 mm", t]])
    d.do("sketch.arc.center_point", center=[f"{y}+8.1 mm", f"{t}-2.9 mm"], start=[f"{y}+8.1 mm", t], end=[f"{y}+5.2 mm", f"{t}-2.9 mm"])
    d.do("sketch.line", points=[[f"{y}+5.2 mm", f"{t}-2.9 mm"], [f"{y}+{sw}", "axis_z+5 mm"], [f"{y}+{sw}", zc]])
    d.do("sketch.arc.center_point", center=[y, zc], start=[f"{y}-{sw}", zc], end=[f"{y}+{sw}", zc]); d.finish()
    d.cut(B, "Axle slot", "Axle slots", distance="bw+20 mm")
    d.polys("Drip channel", d.XZ(y), [[[f"{s}(tab_x-1.2 mm)", "axis_z-1 mm"], [f"{s}(tab_x-1.2 mm)", "axis_z-axle_d/2-1.2 mm"], [f"{s}(pad_x-1 mm)", "axis_z-axle_d/2-4.8 mm"], [f"{s}(pad_x-1 mm)", "axis_z-1 mm"]] for s in ("", "-")])
    d.cut(B, "Drip channel", "Drip channels", direction="symmetric", distance="1.8 mm")
    # window with V groove for the generator mount, with a dimple for its two spring arms
    d.poly("Window", d.YZ("bw/2"), octagon("gen_h", "screen_z+15 mm"))
    d.cut(B, "Window", "Generator window", start_offset="-6 mm", distance="14 mm")
    d.cut(B, "Window", "Groove inner flank", start_offset="-0.7 mm", distance="groove", taper="45 deg")
    d.cut(B, "Window", "Groove outer flank", start_offset="3.5 mm", direction="negative", distance="groove", taper="45 deg")
    d.poly("Groove ground", d.YZ("bw/2"), octagon("gen_h+groove", "screen_z+15 mm"))
    d.cut(B, "Groove ground", "Groove ground", start_offset="-0.7 mm+groove-0.2 mm", distance="4.6 mm-2*groove")
    d.circles("Snap dimples", d.YZ("bw/2"), [(f"gen_y{s}(gen_h+groove-0.9 mm)", "screen_z-1.5 mm", "snap_r") for s in "+-"])
    d.cut(B, "Snap dimples", "Snap dimples", start_offset="-0.7 mm+groove", distance="4.2 mm-2*groove")
    # rounded top edges of the guard, then the notch for the pump cable: it lies well above the low rim at the rear, so water never runs out along the cable
    d.do("solid.fillet", edges=[[0, -50.8, 118], [0, -48.4, 118]], radius="0.6 mm", body=B, name="Guard edge")
    d.poly("Cable notch", d.XZ("by0+wall-guard_t/2"), [["-19 mm", "front_z+3 mm"], ["-19 mm", "front_z-5 mm"], ["-13 mm", "front_z-5 mm"], ["-13 mm", "front_z+3 mm"]], [((1, 2), "2.9 mm")])
    d.cut(B, "Cable notch", "Cable notch outside", start_offset="-0.15 mm", distance="guard_t", taper="45 deg")
    d.cut(B, "Cable notch", "Cable notch inside", start_offset="0.15 mm", direction="negative", distance="guard_t", taper="45 deg")
    # feet: short gussets, so that the pad of a screw clamp finds 17 x 22 mm of flat plate
    F = "Foot"
    d.poly("Foot outline", d.XY(), [["bw/2-0.8 mm", "foot_y1-11 mm"], ["bw/2+foot_out", "foot_y1-11 mm"], ["bw/2+foot_out", "foot_y1+11 mm"], ["bw/2-0.8 mm", "foot_y1+11 mm"]], [((1, 2), "6 mm")])
    d.new(F, "Foot outline", "Foot plate", distance="2.4 mm")
    d.do("solid.chamfer", edges=[[75, -20, 0]], distance="0.4 mm", body=F, name="Foot bed chamfer")
    d.do("solid.fillet", edges=[[75, -20, 2.4]], radius="0.8 mm", body=F, name="Foot rounding")
    d.poly("Gusset", d.XZ("foot_y1"), [["bw/2-0.8 mm", "1.2 mm"], ["bw/2+8 mm", "1.2 mm"], ["bw/2+8 mm", "2.4 mm"], ["bw/2-0.8 mm", "11.2 mm"]])
    d.join(F, "Gusset", "Gusset front", start_offset="8.6 mm", distance="1.6 mm"); d.join(F, "Gusset", "Gusset rear", start_offset="-10.2 mm", distance="1.6 mm")
    d.do("solid.pattern.rectangular", bodies=[F], dir1=[0, 1, 0], count1=2, spacing1="foot_y2-foot_y1", name="Rear foot")
    d.do("solid.mirror", bodies=[F, "Foot (2)"], plane="YZ", name="Left feet")
    d.do("solid.combine", target=B, tools=[F, "Foot (2)", "Foot (3)", "Foot (2) (2)"], operation="join", name="Join feet")
    d.do("solid.fillet", edges=[[0, 168.4, 82]], radius="0.5 mm", body=B, name="Rim inner edge")
    # water marks on the right wall below the generator, where the low left rim leaves them in sight: one line for filling, one band for the running pump
    side = {"origin": ["bw/2-wall", 0, 0], "x_dir": [0, -1, 0], "y_dir": [0, 0, 1]}
    d.polys("Mark lines", side, [[["-mark_y-15.5 mm", f"{z}-1 mm"], ["-mark_y+15.5 mm", f"{z}-1 mm"], ["-mark_y+15.5 mm", z], ["-mark_y-15.5 mm", z]] for z in ("fill_max", "run_max", "run_min")])
    d.join(B, "Mark lines", "Mark lines", start_offset="-0.6 mm", distance="1.2 mm")
    d.sketch("Mark text", side)
    for txt, z, h in (("MAX", "fill_max+1.8 mm", "5.4 mm"), ("Pumpe aus", "fill_max-7.2 mm", "4.4 mm"), ("Pumpe an", "(run_max+run_min)/2-2.4 mm", "4.4 mm")): d.do("sketch.text", text=txt, at=["-mark_y", z], height=h, align="center")
    d.finish(); d.join(B, "Mark text", "Mark text", start_offset="-0.6 mm", distance="1.2 mm", touching="one_body")
    d.do("body.print_face", body=B, point=[0, 60, 0])

# ----------------------------------------------------------------------------------------------------------------------
def speicherbecken(d):
    B = "Speicherbecken"; d.component(B)
    tz, zf, zs, top = "tank_z", "tank_z+tank_floor", "tank_z+20 mm", "tank_z+tank_h"; ri, ro = "riser_id/2", "(riser_id/2+riser_w)"
    d.rrect("Tank outline", d.XY(tz), "-bw/2", "-bw/2", "bw/2", "bw/2", "corner_r")
    d.new(B, "Tank outline", "Tank block", distance="tank_h")
    d.do("solid.chamfer", edges=[[0, -50, 280]], distance="0.4 mm", body=B, name="Tank bed chamfer")
    d.join(B, "Tank outline", "Tank rim flare", start_offset="tank_h-tank_band-tank_lip/tan(25 deg)", distance="tank_lip/tan(25 deg)", taper="25 deg")
    d.rrect("Tank rim outline", d.XY(f"{top}-tank_band"), "-bw/2-tank_lip", "-bw/2-tank_lip", "bw/2+tank_lip", "bw/2+tank_lip", "corner_r+tank_lip")
    d.join(B, "Tank rim outline", "Tank rim band", distance="tank_band")
    d.do("solid.fillet", edges=[[0, -53, 362]], radius="0.7 mm", body=B, name="Tank rim rounding")
    # water space as a tool: inside prism minus everything that stands in it
    W, R, L = "Water space", "corner_r", f"{zf}-1 mm"; zc = f"{zs}-bore_r+pipe_d/2"      # zc: the 45 deg cone meets the post edge exactly 20 mm deep
    d.rrect("Water outline", d.XY(zf), "-bw/2+wall", "-bw/2+wall", "bw/2-wall", "bw/2-wall", "corner_r-wall")
    d.new(W, "Water outline", "Water space", distance="tank_h+5 mm")
    d.do("solid.chamfer", edges=[[0, -48.4, 281.6]], distance="1.5 mm", body=W, name="Tank floor chamfer")
    d.join(W, "Water outline", "Flared rim inside", start_offset="tank_h-tank_floor-tank_band-tank_lip/tan(25 deg)", distance="tank_lip/tan(25 deg)", taper="25 deg")
    d.rrect("Rim opening", d.XY(f"{top}-tank_band"), "-bw/2+wall-tank_lip", "-bw/2+wall-tank_lip", "bw/2-wall+tank_lip", "bw/2-wall+tank_lip", "corner_r-wall+tank_lip")
    d.join(W, "Rim opening", "Rim opening", distance="tank_band+5 mm")
    three = (("front left", "-post_c", "-post_c"), ("front right", "post_c", "-post_c"), ("rear right", "post_c", "post_c"))      # closed sockets; the fourth one (rear left) is the overflow
    for tag, px, py in three: turned(d, W, f"Hump {tag}", px, py, [["0", L], [R, L], [R, zc], ["2.5 mm", f"{zc}+corner_r-2.5 mm"], ["0", f"{zc}+corner_r-2.5 mm"]])
    turned(d, W, "Riser pipe", "riser_x", "riser_y", [["0", L], [f"{ro}+4 mm", L], [ro, f"{zf}+3 mm"], [ro, f"{zf}+riser_h"], ["0", f"{zf}+riser_h"]])
    turned(d, W, "Overflow shaft wall", "-post_c", "post_c", [["0", L], [R, L], [R, f"{zf}+over_h"], ["0", f"{zf}+over_h"]])
    turned(d, W, "Nozzle boss", "0", "nozzle_y", [["0", L], ["seat_d/2+1.6 mm-9.4 mm/12", L], ["seat_d/2+1.6 mm", f"{tz}+10 mm"], ["0", f"{tz}+10 mm"]])
    d.poly("Boss web", d.XY(L), [["-7 mm", "nozzle_y"], ["7 mm", "nozzle_y"], ["7 mm", "bw/2+1 mm"], ["-7 mm", "bw/2+1 mm"]]); d.cut(W, "Boss web", "Boss web", distance=f"10 mm-tank_floor+1 mm")      # no crevice between boss and wall
    d.do("solid.combine", target=B, tools=[W], operation="cut", name="Hollow tank")
    # sockets for the posts, from below. Overflow: a collar reaches into the post, so no water gets between post and socket; a 45 deg cone closes the gap above the post
    lead = [["bore_r+1.5 mm", f"{tz}-1 mm"], ["bore_r", f"{tz}+0.5 mm"]]
    for tag, px, py in three: turned(d, B, f"Tank socket {tag}", px, py, [["0", f"{tz}-1 mm"]] + lead + [["bore_r", zc], ["2.5 mm", f"{zc}+bore_r-2.5 mm"], ["0", f"{zc}+bore_r-2.5 mm"]])
    turned(d, B, "Tank socket rear left", "-post_c", "post_c", [[ro, f"{tz}-1 mm"]] + lead + [["bore_r", zc], [ro, f"{zc}+bore_r-{ro}"]])
    turned(d, B, "Riser bore", "riser_x", "riser_y", [["0", f"{tz}-1 mm"], [f"{ri}+2 mm", f"{tz}-1 mm"], [ri, f"{tz}+1 mm"], [ri, f"{zf}+riser_h+1 mm"], ["0", f"{zf}+riser_h+1 mm"]])
    turned(d, B, "Overflow bore", "-post_c", "post_c", [["0", f"{tz}-1 mm"], [ri, f"{tz}-1 mm"], [ri, f"{zs}+3.2 mm"], ["bore_r-0.01 mm", f"{zs}+3.2 mm+bore_r-0.01 mm-{ri}"],
                                                          ["bore_r-0.01 mm", f"{zf}+over_h+3 mm"], ["0", f"{zf}+over_h+3 mm"]])
    turned(d, B, "Nozzle seat", "0", "nozzle_y", [["0", f"{tz}-1 mm"], ["seat_d/2-11 mm/12", f"{tz}-1 mm"], ["seat_d/2+1 mm/12", f"{tz}+11 mm"], ["0", f"{tz}+11 mm"]])
    # three fins below the crest: the ball of the plug does not get into the overflow, water passes between them
    for i, (cx, cy) in enumerate(((S2, -S2), (0.2588190451, 0.9659258263), (-0.9659258263, -0.2588190451)), 1):
        zt = f"{zf}+over_h-1 mm"; d.poly(f"Overflow fin {i}", axial("-post_c", "post_c", cx, cy), [["fin_r", zt], ["bore_r+0.7 mm", zt], ["bore_r+0.7 mm", f"{zt}-5 mm-bore_r-0.7 mm+fin_r"], ["fin_r", f"{zt}-5 mm"]])
        d.join(B, f"Overflow fin {i}", f"Overflow fin {i}", direction="symmetric", distance="riser_w")
    # the tank only sits on the posts: two pips per socket, turned from socket to socket
    d.circles("Tank crush pips", d.XY(f"{tz}+6 mm"), [(f"{x}+tank_pip_r*{ax}", f"{yy}+tank_pip_r*{ay}", "pip_w/2") for x, yy, k in (("post_c", "post_c", 0), ("post_c", "-post_c", 1), ("-post_c", "post_c", 1), ("-post_c", "-post_c", 0)) for ax, ay in PIPS[k::2]])
    d.join(B, "Tank crush pips", "Tank crush pips", direction="symmetric", distance="5 mm", taper="-12 deg")
    # bead round the riser: the filling cap clicks over it
    zr = f"{zf}+riser_h"
    turned(d, B, "Riser bead", "riser_x", "riser_y", [[f"{ro}-0.4 mm", f"{zr}-7.8 mm"], [f"{ro}+0.4 mm", f"{zr}-8.6 mm"], [f"{ro}+0.4 mm", f"{zr}-9.2 mm"], [f"{ro}-0.4 mm", f"{zr}-10 mm"]], operation="join")
    d.do("solid.fillet", edges=[[0, -51.4, 362]], radius="0.5 mm", body=B, name="Tank rim inner edge")
    # hook for the plug on the wheel side: its finger ring hangs on it like a key, drops fall into the basin. Sketch in the y-z plane, the last 0.8 mm on both sides are bevelled
    e, w = f"({top})", "bw/2+tank_lip+plug_t"
    P = [["bw/2-0.8 mm", f"{e}-0.4 mm-tank_lip-plug_t-4.6 mm"], [f"{w}+3.8 mm", f"{e}-0.4 mm"], [f"{w}+3.8 mm", f"{e}+4.1 mm"], [f"{w}+1.4 mm", f"{e}+4.1 mm"], [f"{w}+0.8 mm", f"{e}-0.4 mm"], ["bw/2+tank_lip-0.8 mm", f"{e}-0.4 mm"], ["bw/2+tank_lip-0.8 mm", f"{e}-tank_band+0.2 mm"], ["bw/2-0.8 mm", f"{e}-tank_band-tank_lip/tan(25 deg)+0.2 mm"]]
    d.poly("Plug hook", d.YZ("hook_x"), P, [((2, 3), "0.9 mm"), ((4,), "0.8 mm")])
    d.join(B, "Plug hook", "Plug hook", direction="symmetric", distance="7.4 mm")
    for q, k in (("right", {}), ("left", {"direction": "negative"})): d.join(B, "Plug hook", f"Plug hook edge {q}", start_offset=("" if q == "right" else "-")+"3.7 mm", distance="0.8 mm", taper="-45 deg", **k)
    # mark on the side of the wheel, so that the tank is not put on the wrong way round
    m = {"origin": [0, "bw/2", 0], "x_dir": [-1, 0, 0], "y_dir": [0, 0, 1]}
    d.sketch("Direction mark", m); d.do("sketch.text", text="RAD", at=[0, f"{tz}+42 mm"], height="10 mm", align="center")
    d.do("sketch.line", points=[["-7 mm", f"{tz}+36 mm"], ["7 mm", f"{tz}+36 mm"], ["0", f"{tz}+27 mm"]], closed=True); d.finish()
    d.join(B, "Direction mark", "Direction mark", start_offset="-0.6 mm", distance="1.1 mm", touching="one_body")
    d.do("body.print_face", body=B, point=[0, 10, 280])


# ----------------------------------------------------------------------------------------------------------------------
def nozzle(d, B, bore, digit, at=(0, 0, 0)):
    """drop-in nozzle: taper body, flange with two ears, 45 deg inlet funnel, neck below the tank"""
    d.component(B); tz = "tank_z"; x0, y0 = f"{at[0]} mm", f"nozzle_y+{at[1]} mm"; zf = f"{tz}+11.5 mm"; zt = f"{tz}+14.5 mm"
    t = lambda z: f"seat_d/2-0.02 mm+({z})/12"        # radius of the taper at height z over the top of the boss
    turned(d, B, f"{B} body", x0, y0, [["0", f"{tz}-8 mm"], ["5.4 mm", f"{tz}-8 mm"], ["6 mm", f"{tz}-7.4 mm"], ["6 mm", f"{tz}+0.4 mm"], [t("-9.6 mm"), f"{tz}+0.4 mm"], [t("1.7 mm"), f"{tz}+11.7 mm"], ["0", f"{tz}+11.7 mm"]], operation="new")
    d.circles(f"{B} flange", d.XY(zf), [(x0, y0, "flange_d/2")]); d.join(B, f"{B} flange", f"{B} flange", distance="3 mm")
    d.sketch(f"{B} ears", d.XY(zf)); d.do("sketch.slot.center_to_center", p0=[f"{x0}-ear_c", y0], p1=[f"{x0}+ear_c", y0], width="ear_w"); d.finish()
    d.join(B, f"{B} ears", f"{B} ears", distance="3 mm")
    turned(d, B, f"{B} bore", x0, y0, [["0", f"{tz}-9 mm"], [f"{bore}/2", f"{tz}-9 mm"], [f"{bore}/2", f"{zt}-7 mm+{bore}/2"], ["7.5 mm", f"{zt}+0.5 mm"], ["0", f"{zt}+0.5 mm"]])
    d.sketch(f"{B} number", d.XY(zt))
    for q in "+-": d.do("sketch.text", text=digit, at=[f"{x0}{q}ear_c{q}0.6 mm", f"{y0}-3.6 mm"], height="7.2 mm", align="center")
    d.finish(); d.cut(B, f"{B} number", f"{B} number", direction="symmetric", distance="1.2 mm")
    d.do("body.print_face", body=B, point=[at[0], at[1]+38+8.6, 294.5])


def beside(d, body, x, y, z):
    """spare parts stand on the table beside the bench"""
    d.do("solid.move", bodies=[body], translate=[f"{x} mm", f"{y} mm", z], name=f"{body} beside the bench")


def stutzen8(d): nozzle(d, "Ablassstutzen 8 mm", "bore_a", "8")
def stutzen6(d): nozzle(d, "Ablassstutzen 6 mm", "bore_b", "6", (110, 0, 0)); beside(d, "Ablassstutzen 6 mm", 0, -40, "-(tank_z-8 mm)")


def fuellstutzen(d):
    """cap on the riser: the hose sits on the nipple inside the riser, the water turns by 180 deg and falls into the tank, away from the nozzle. Two spring tongues click over the bead of the riser"""
    B = "Füllstutzen"; d.component(B); px, py = "riser_x", "riser_y"; zr = "tank_z+tank_floor+riser_h"; zt = f"{zr}+duct_h"
    ro = "(riser_id/2+riser_w)"; ci = f"({ro}+cap_gap)"; co = f"({ci}+1.3 mm)"
    along = lambda z: {"origin": [px, py, z], "x_dir": [0, -1, 0], "y_dir": [1, 0, 0]}      # x = direction of the spout (to the front)
    across = {"origin": [px, py, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}
    d.poly("Spout", along(f"{zr}-2 mm"), [["0", "-spout_w/2"], [f"{co}+8.8 mm", "-spout_w/2"], [f"{co}+8.8 mm", "spout_w/2"], ["0", "spout_w/2"]], [((1, 2), "4 mm")])
    d.new(B, "Spout", "Spout", distance="duct_h+3.6 mm")
    d.poly("Spout duct", along(f"{zr}-3 mm"), [["5 mm", "-spout_w/2+1.4 mm"], [f"{co}+7.4 mm", "-spout_w/2+1.4 mm"], [f"{co}+7.4 mm", "spout_w/2-1.4 mm"], ["5 mm", "spout_w/2-1.4 mm"]], [((1, 2), "2.6 mm")])
    d.cut(B, "Spout duct", "Spout duct", distance="duct_h+3 mm")
    turned(d, B, "Cap core", px, py, [["0", f"{zr}-12 mm"], ["hose_id/2-0.3 mm", f"{zr}-12 mm"], ["hose_id/2", f"{zr}-11.2 mm"], ["hose_id/2+0.5 mm", f"{zr}"], [ci, f"{zr}"], [ci, f"{zr}-2.6 mm"], [f"{ci}+0.3 mm", f"{zr}-2.9 mm"], [f"{ci}+0.3 mm", f"{zr}-13 mm"], [co, f"{zr}-13 mm"], [co, f"{zt}+1.6 mm"], ["0", f"{zt}+1.6 mm"]], operation="join")
    turned(d, B, "Riser groove", px, py, [["hose_id/2+0.45 mm", f"{zr}-3 mm"], ["hose_id/2+0.5 mm", zr], [ci, zr], [ci, f"{zr}-3 mm"]])
    h = f"min(5.2 mm, {co}-1.6 mm-hose_id/2+0.75 mm)"
    turned(d, B, "Nipple bore", px, py, [["0", f"{zr}-13 mm"], ["hose_id/2-0.75 mm", f"{zr}-13 mm"], ["hose_id/2-0.75 mm", f"{zt}-{h}"], [f"hose_id/2-0.75 mm+{h}", zt], ["0", zt]])
    d.poly("Spout channel", across, [["-5.7 mm", zt], ["-5.7 mm", f"{zr}+7 mm"], ["-0.5 mm", f"{zr}+1.8 mm"], ["0.5 mm", f"{zr}+1.8 mm"], ["5.7 mm", f"{zr}+7 mm"], ["5.7 mm", zt]]); d.cut(B, "Spout channel", "Spout channel", distance=f"{co}+3 mm")
    # beads on the tongues, then the slits that set the tongues free (left and right of the spout)
    for i, q in enumerate((1, -1), 1):
        d.poly(f"Tongue bead {i}", {"origin": [px, py, 0], "x_dir": [q, 0, 0], "y_dir": [0, 0, 1]}, [[f"{ci}+0.7 mm", f"{zr}-9.15 mm"], [f"{ro}+0.1 mm", f"{zr}-10 mm"], [f"{ro}+0.1 mm", f"{zr}-10.6 mm"], [f"{ci}+0.7 mm", f"{zr}-12.3 mm"]])
        d.do("solid.revolve", sketch=f"Tongue bead {i}", axis="y", angle="34 deg", direction="symmetric", operation="join", targets=[B], name=f"Tongue bead {i}")
    d.polys("Tongue slits", along(f"{zr}-1.5 mm"), [[[f"{p}2.6 mm", f"{q}(riser_id/2-0.2 mm)"], [f"{p}3.8 mm", f"{q}(riser_id/2-0.2 mm)"], [f"{p}3.8 mm", f"{q}({co}+2 mm)"], [f"{p}2.6 mm", f"{q}({co}+2 mm)"]] for p in ("", "-") for q in ("", "-")])
    d.cut(B, "Tongue slits", "Tongue slits", direction="negative", distance="13 mm")
    d.do("body.print_face", body=B, point=[0, -20, 364.2])


def stopfen(d):
    """plug: a ball tip seals in the 45 deg funnel of both nozzles even when the stem leans; the guide pin stands in the bore and keeps the closed plug upright; the finger ring hangs on the hook of the tank"""
    B = "Stopfen"; d.component(B); zc = "(tank_z+14.5 mm-7 mm+ball_d/sqrt(2))"; top = "tank_z+tank_h"; zb = f"({top}+16.5 mm)"; y = "nozzle_y"
    pl = {"origin": [0, y, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}
    d.poly("Plug outline", pl, [["-4 mm", f"{zc}+3 mm"], ["4 mm", f"{zc}+3 mm"], ["4 mm", f"{zb}-12 mm"], ["16 mm", zb], ["16 mm", f"{zb}+19 mm"], ["-16 mm", f"{zb}+19 mm"], ["-16 mm", zb], ["-4 mm", f"{zb}-12 mm"]], [((4, 5), "3 mm"), ((3, 6), "4 mm"), ((2, 7), "4 mm")])
    d.new(B, "Plug outline", "Plug outline", direction="symmetric", distance="plug_t-1.6 mm")
    for n, k in (("front", {}), ("back", {"direction": "negative"})): d.join(B, "Plug outline", f"Plug edge {n}", start_offset=("" if n == "front" else "-")+"(plug_t/2-0.8 mm)", distance="0.8 mm", taper="-45 deg", **k)
    d.poly("Finger ring", pl, [["0", f"{zb}-8.9 mm"], ["11 mm", f"{zb}+2.1 mm"], ["11 mm", f"{zb}+14 mm"], ["-11 mm", f"{zb}+14 mm"], ["-11 mm", f"{zb}+2.1 mm"]], [((0,), "3 mm"), ((1, 2, 3, 4), "3 mm")])
    d.cut(B, "Finger ring", "Finger ring", direction="symmetric", distance="plug_t+2 mm")
    for n, k in (("front", {}), ("back", {"direction": "negative"})): d.cut(B, "Finger ring", f"Finger ring edge {n}", start_offset=("" if n == "front" else "-")+"(plug_t/2-0.8 mm)", distance="1 mm", taper="45 deg", **k)
    d.sketch("Ball tip", axial("0", y)); R = "ball_d/2"; e = "sqrt((ball_d/2)^2-(7.1 mm)^2)"; zp = f"{zc}-7.1 mm-pin_l"
    d.do("sketch.line", points=[["0", zp], ["pin_d/2-0.8 mm", zp], ["pin_d/2", f"{zp}+0.8 mm"], ["pin_d/2", f"{zc}-7.1 mm"], [e, f"{zc}-7.1 mm"]])
    d.do("sketch.arc.center_point", center=["0", zc], start=[e, f"{zc}-7.1 mm"], end=[R, zc])
    d.do("sketch.line", points=[[R, zc], ["3.5 mm", f"{zc}+{R}-3.5 mm"], ["0", f"{zc}+{R}-3.5 mm"], ["0", zp]]); d.finish()
    d.do("solid.revolve", sketch="Ball tip", axis="y", operation="join", targets=[B], name="Ball tip")
    d.do("body.print_face", body=B, point=[0, 38, 397.5])


def octa(af, z=None, y0="0 mm", z0="0 mm"):
    """octagon, af = distance across flats, flat side down"""
    a, b = f"({af})/2", f"({af})/2*{OCT}"
    return [[f"{y0}+{p}", f"{z0}+{q}"] for p, q in ((b, f"-{a}"), (a, f"-{b}"), (a, b), (b, a), (f"-{b}", a), (f"-{a}", b), (f"-{a}", f"-{b}"), (f"-{b}", f"-{a}"))]


def pfosten(d):
    """lies along x, so that four of them keep clear of the purge lines at the front of the printer bed"""
    B = "Pfosten"; d.component(B); af = "pipe_d*cos(22.5 deg)"; z = f"{af}/2"
    pl = {"origin": ["-post_len/2", "-90 mm", 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}
    d.poly("Post outline", pl, octa(af, z0=z)); d.new(B, "Post outline", "Post", distance="post_len")
    d.poly("Post channel", pl, octa(f"{af}-2*post_w", z0=z)); d.cut(B, "Post channel", "Post channel", start_offset="-1 mm", distance="post_len+2 mm")
    # 45 deg funnel at both ends: the thin collar in the overflow socket of the tank goes into the post
    d.cut(B, "Post channel", "Post funnel left", start_offset="0.6 mm", direction="negative", distance="1.1 mm", taper="45 deg"); d.cut(B, "Post channel", "Post funnel right", start_offset="post_len-0.6 mm", distance="1.1 mm", taper="45 deg")
    d.do("body.print_face", body=B, point=[0, -90, 0])


# ----------------------------------------------------------------------------------------------------------------------
def mount(d, B, pocket, depth, dx=0, label=""):
    """slide-in generator mount. The motor is pushed in from the basin side (with its pinion) until it touches the rear wall"""
    d.component(B); y, z = f"(gen_y+{dx} mm)" if dx else "gen_y", "axis_z"
    pl = lambda x: {"origin": [x, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}
    a, b, c, q = "(gen_h-slide_gap)", "(gen_h-0.03 mm)", "(gen_h-0.4 mm)", OCT       # sides with play, 45 deg seats exact, bottom free
    k = f"({b}*sqrt(2))"                                                                  # y + z on the seats
    def outline(g, top): return [[f"{y}-({a}+{g})", top], [f"{y}-({a}+{g})", f"{z}-({k}+{g}*sqrt(2)-{a}-{g})"], [f"{y}-({k}+{g}*sqrt(2)-{c}-{g})", f"{z}-({c}+{g})"], [f"{y}+({k}+{g}*sqrt(2)-{c}-{g})", f"{z}-({c}+{g})"], [f"{y}+({a}+{g})", f"{z}-({k}+{g}*sqrt(2)-{a}-{g})"], [f"{y}+({a}+{g})", top]]
    top, x0, x1 = "screen_z+14 mm", "bw/2-wall", f"motor_x+{depth}"
    d.poly(f"{B} plate", pl(x0), outline("0 mm", top), [((0, 5), "3 mm")])
    d.new(B, f"{B} plate", f"{B} block", distance=f"{x1}-({x0})")
    d.poly(f"{B} guide", pl("bw/2"), outline("0 mm", "screen_z-1.4 mm"))
    d.join(B, f"{B} guide", f"{B} guide inner flank", start_offset="-0.7 mm", distance="groove", taper="45 deg")
    d.join(B, f"{B} guide", f"{B} guide outer flank", start_offset="3.5 mm", direction="negative", distance="groove", taper="45 deg")
    d.poly(f"{B} guide edge", pl("bw/2"), outline("groove", "screen_z-1.4 mm+groove")); d.join(B, f"{B} guide edge", f"{B} guide edge", start_offset="-0.7 mm+groove-0.1 mm", distance="4.4 mm-2*groove")
    d.circles(f"{B} bumps", pl("bw/2"), [(f"{y}{s}({a}+groove+0.35 mm-snap_r)", "screen_z-1.5 mm", "snap_r") for s in "+-"]); d.join(B, f"{B} bumps", f"{B} bumps", start_offset="-0.7 mm+groove", distance="4.2 mm-2*groove")
    return y, z, pl, top, x0, x1


def slits(d, B, label, y, z, pl, top, x0, x1):
    """two spring arms: squeeze the top and the bumps leave the frame; two slots for a cable tie; label"""
    e = "(gen_h-slide_gap-arm_w-arm_slit/2)"
    rows = [(f"{y}{s}{e}", "axis_z+6.7 mm", f"{y}{s}{e}", f"{top}+3 mm") for s in "+-"]
    for i, (ya, za, yb, zb) in enumerate(rows, 1):
        d.sketch(f"{B} arm {i}", pl(x0)); d.do("sketch.slot.center_to_center", p0=[ya, za], p1=[yb, zb], width="arm_slit"); d.finish(); d.cut(B, f"{B} arm {i}", f"{B} arm slit {i}", start_offset="-3 mm", distance=f"{x1}-({x0})+6 mm")
    d.polys(f"{B} tie slots", pl(x0), [[[f"{y}{s}3.2 mm", f"{top}-9 mm"], [f"{y}{s}5.2 mm", f"{top}-9 mm"], [f"{y}{s}5.2 mm", f"{top}-4.6 mm"], [f"{y}{s}3.2 mm", f"{top}-4.6 mm"]] for s in "+-"])
    d.cut(B, f"{B} tie slots", f"{B} cable tie slots", start_offset="-3 mm", distance=f"{x1}-({x0})+6 mm")
    d.sketch(f"{B} label", {"origin": [x0, 0, 0], "x_dir": [0, -1, 0], "y_dir": [0, 0, 1]}); d.do("sketch.text", text=label, at=[f"-({y})", f"{z}+15.6 mm"], height="4.8 mm", align="center"); d.finish()
    d.cut(B, f"{B} label", f"{B} label", direction="symmetric", distance="1.2 mm")


def collar(d, B, y, z, pl, x0, r):
    d.circles(f"{B} collar", pl("motor_x"), [(y, z, r)]); d.join(B, f"{B} collar", f"{B} collar", distance=f"{x0}-motor_x+1 mm")


def lager_rf300(d):
    B = "Generatorlager RF-300"; t = mount(d, B, None, "rf_l+1.6 mm"); y, z, pl, top, x0, x1 = t
    collar(d, B, y, z, pl, x0, "rf_d/2+1.6 mm")
    d.circles(f"{B} pocket", pl("motor_x"), [(y, z, "rf_d/2")]); d.cut(B, f"{B} pocket", f"{B} pocket", start_offset="-1 mm", distance="rf_l+1 mm")
    d.circles(f"{B} rear", pl("motor_x"), [(y, z, "rf_d/2-2 mm")]); d.cut(B, f"{B} rear", f"{B} rear opening", distance="rf_l+8 mm")
    d.poly(f"{B} wires", pl("motor_x+rf_l-0.1 mm"), [[f"{y}-4 mm", z], [f"{y}+4 mm", z], [f"{y}+4 mm", f"{z}+rf_d/2-0.3 mm"], [f"{y}-4 mm", f"{z}+rf_d/2-0.3 mm"]]); d.cut(B, f"{B} wires", f"{B} wire notch", distance="5 mm")
    e = "(rf_d/2-0.2 mm+0.7 mm)*0.7071"
    d.circles(f"{B} ribs", pl("motor_x"), [(f"{y}{p}{e}", f"{z}{q}{e}", "rib_r") for p in "+-" for q in "+-"]); d.join(B, f"{B} ribs", f"{B} crush ribs", start_offset="2 mm", distance="rf_l-1.8 mm")
    slits(d, B, "RF-300", *t); d.do("body.print_face", body=B, point=[60.3, 123-13.6, 102])


def lager_130(d):
    B = "Generatorlager 130"; t = mount(d, B, None, "m130_l+1.6 mm", 60); y, z, pl, top, x0, x1 = t
    collar(d, B, y, z, pl, x0, "m130_d/2+1.65 mm")
    P = [[f"{y}-7.85 mm", f"{z}-6.745 mm"], [f"{y}+7.85 mm", f"{z}-6.745 mm"], [f"{y}+7.85 mm", f"{z}+6.745 mm"], [f"{y}-7.85 mm", f"{z}+6.745 mm"]]
    def flatround(name, r, f):
        d.sketch(name, pl("motor_x")); h = f"sqrt(({r})^2-({f})^2)"
        d.do("sketch.line", points=[[f"{y}-{f}", f"{z}+{h}"], [f"{y}-{f}", f"{z}-{h}"]]); d.do("sketch.arc.center_point", center=[y, z], start=[f"{y}-{f}", f"{z}-{h}"], end=[f"{y}+{f}", f"{z}-{h}"])
        d.do("sketch.line", points=[[f"{y}+{f}", f"{z}-{h}"], [f"{y}+{f}", f"{z}+{h}"]]); d.do("sketch.arc.center_point", center=[y, z], start=[f"{y}+{f}", f"{z}+{h}"], end=[f"{y}-{f}", f"{z}+{h}"]); d.finish()
    flatround(f"{B} pocket", "(m130_d/2)", "(m130_f/2)"); d.cut(B, f"{B} pocket", f"{B} pocket", start_offset="-1 mm", distance="m130_l+1 mm")
    flatround(f"{B} rear", "(m130_d/2-1.6 mm)", "(m130_f/2-1.6 mm)"); d.cut(B, f"{B} rear", f"{B} rear opening", distance="m130_l+5 mm")
    # sloped back: less material, drops run off
    d.poly(f"{B} slope", {"origin": [0, y, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, [["tab_x+0.4 mm", f"{top}+1 mm"], [f"{x1}+1 mm", f"{top}+1 mm"], [f"{x1}+1 mm", f"{top}-({x1}-tab_x+0.6 mm)*1.05"]])
    d.cut(B, f"{B} slope", f"{B} sloped back", direction="symmetric", distance="60 mm")
    slits(d, B, "130", *t)
    d.circles(f"{B} ribs", pl("motor_x"), [(f"{y}{p}(m130_f/2+rib_r-0.3 mm)", f"{z}{q}4 mm", "rib_r") for p in "+-" for q in "+-"]); d.join(B, f"{B} ribs", f"{B} crush ribs", start_offset="2 mm", distance="m130_l-1.8 mm")
    d.do("body.print_face", body=B, point=[73, 183-13.6, 102]); beside(d, B, 60, -116, "-(axis_z-gen_h-1.1 mm)")


def lager_original(d):
    B = "Generatorlager Original"; t = mount(d, B, None, "9.15 mm", 105); y, z, pl, top, x0, x1 = t
    collar(d, B, y, z, pl, x0, "gen_h-1.6 mm")
    d.sketch(f"{B} pocket", pl("motor_x")); w, f, h = "8.15 mm", "6.8 mm", "8.3 mm"
    d.do("sketch.line", points=[[f"{y}-{w}", f"{z}+{f}"], [f"{y}-{w}", f"{z}-{f}"]]); d.do("sketch.arc.three_point", start=[f"{y}-{w}", f"{z}-{f}"], end=[f"{y}+{w}", f"{z}-{f}"], through=[y, f"{z}-{h}"])
    d.do("sketch.line", points=[[f"{y}+{w}", f"{z}-{f}"], [f"{y}+{w}", f"{z}+{f}"]]); d.do("sketch.arc.three_point", start=[f"{y}+{w}", f"{z}+{f}"], end=[f"{y}-{w}", f"{z}+{f}"], through=[y, f"{z}+{h}"]); d.finish()
    d.cut(B, f"{B} pocket", f"{B} pocket", start_offset="-1 mm", distance="14 mm")
    for n, (p, q) in (("across", ("10.4 mm", "1.35 mm")), ("upright", ("1.35 mm", "10.51 mm"))):
        d.poly(f"{B} lugs {n}", pl("motor_x"), [[f"{y}-{p}", f"{z}-{q}"], [f"{y}+{p}", f"{z}-{q}"], [f"{y}+{p}", f"{z}+{q}"], [f"{y}-{p}", f"{z}+{q}"]]); d.cut(B, f"{B} lugs {n}", f"{B} lug notches {n}", start_offset="-1 mm", distance="3.2 mm")
    slits(d, B, "ORIG.", *t); d.do("body.print_face", body=B, point=[55.55, 228-13.6, 102]); beside(d, B, 60, -101, "-(axis_z-gen_h-1.1 mm)")


def passprobe(d):
    """fit gauge, printed before the long jobs. From left to right: riser for the filling cap, post socket (pipe or printed post), nozzle seat with the axle slot in front of it"""
    B = "Passprobe"; d.component(B); x, y = "gauge_x", "0 mm"; w, h, t = "ring_w", "14 mm", "gauge_t"; ro = "(riser_id/2+riser_w)"
    a = (f"{x}-14 mm", y); b = (f"{a[0]}+bore_r+{w}+ear_c+ear_w/2+0.6 mm", y); c = (f"{a[0]}-bore_r-{w}-{ro}-cap_gap-2.3 mm", y)      # room beside the socket for the ears of the nozzle and for the skirt of the cap
    d.rrect("Gauge plate", d.XY(), f"{c[0]}-{ro}-3 mm", f"{y}-bore_r-3 mm", f"{b[0]}+3 mm+seat_d/2", f"{y}+bore_r+3 mm", "6 mm"); d.new(B, "Gauge plate", "Gauge plate", distance=t)
    turned(d, B, "Gauge socket", *a, [["bore_r", "0.6 mm"], [f"bore_r+{w}", "0.6 mm"], [f"bore_r+{w}", h], ["bore_r+0.6 mm", h], ["bore_r", f"{h}-0.6 mm"]], operation="join")
    d.circles("Gauge pips", d.XY("8 mm"), [(f"{a[0]}+pip_r*{p}", f"{a[1]}+pip_r*{q}", "pip_w/2") for p, q in PIPS]); d.join(B, "Gauge pips", "Gauge pips", direction="symmetric", distance="5 mm", taper="-12 deg")
    turned(d, B, "Gauge riser", *c, [["riser_id/2", "0.6 mm"], [ro, "0.6 mm"], [ro, "6.4 mm"], [f"{ro}+0.4 mm", "7.2 mm"], [f"{ro}+0.4 mm", "7.8 mm"], [ro, "8.6 mm"], [ro, "16.4 mm"], ["riser_id/2", "16.4 mm"]], operation="join")
    turned(d, B, "Gauge nozzle seat", *b, [["0", f"{t}/2"], ["seat_d/2+1.6 mm-9.4 mm/12", f"{t}/2"], ["seat_d/2+1.6 mm", f"{t}+8.8 mm"], ["0", f"{t}+8.8 mm"]], operation="join")
    turned(d, B, "Gauge seat bore", *b, [["0", f"{t}-2.2 mm"], ["seat_d/2-11 mm/12", f"{t}-2.2 mm"], ["seat_d/2+1 mm/12", f"{t}+9.8 mm"], ["0", f"{t}+9.8 mm"]])
    d.poly("Gauge axle slot", d.XZ(f"{y}-bore_r-3 mm-0.8 mm"), [[f"{b[0]}-7 mm", "0 mm"], [f"{b[0]}+7 mm", "0 mm"], [f"{b[0]}+7 mm", "10 mm"], [f"{b[0]}+(axle_d+slot_gap)/2", "10 mm"], [f"{b[0]}+(axle_d+slot_gap)/2", "4 mm"], [f"{b[0]}-(axle_d+slot_gap)/2", "4 mm"], [f"{b[0]}-(axle_d+slot_gap)/2", "10 mm"], [f"{b[0]}-7 mm", "10 mm"]])
    d.join(B, "Gauge axle slot", "Gauge axle slot", start_offset="-2 mm", distance="6 mm")
    d.do("body.print_face", body=B, point=[-115, 0, 0])


def dichtprobe(d):
    """leak test: a cup with the wall, floor, corner and floor chamfer of the basin. Printed with the settings of the basin, filled for a day"""
    B = "Dichtprobe"; d.component(B); x0, x1, y0, y1 = "gauge_x-20 mm", "gauge_x+20 mm", "50 mm", "90 mm"
    d.rrect("Cup outline", d.XY(), x0, y0, x1, y1, "corner_r"); d.new(B, "Cup outline", "Cup block", distance="30 mm")
    d.do("solid.chamfer", edges=[[-115, 50, 0]], distance="0.4 mm", body=B, name="Cup bed chamfer")
    d.rrect("Cup space", d.XY("floor_t"), f"{x0}+wall", f"{y0}+wall", f"{x1}-wall", f"{y1}-wall", "corner_r-wall"); d.new("Cup space", "Cup space", "Cup space", distance="32 mm")
    d.do("solid.chamfer", edges=[[-115, 51.6, 1.2]], distance="1.5 mm", body="Cup space", name="Cup floor chamfer")
    d.do("solid.combine", target=B, tools=["Cup space"], operation="cut", name="Hollow cup"); d.do("body.print_face", body=B, point=[-115, 70, 0])


def kaufteile(d):
    """reference bodies, not printed: posts cut from installation pipe, hose, a typical pump (DC30A), motor, clear film as extra splash guard"""
    d.component("Kaufteile (nicht drucken)")
    for i, (sx, sy, n) in enumerate((("-", "-", "vorn links"), ("", "-", "vorn rechts"), ("-", "", "hinten links"), ("", "", "hinten rechts"))):
        d.circles(f"Pipe {i+1}", d.XY("sock_z0"), [(sx+"post_c", sy+"post_c", "pipe_d/2"), (sx+"post_c", sy+"post_c", "pipe_id/2")]); d.new(f"Rohr {n}", f"Pipe {i+1}", f"Pipe {i+1}", distance="post_len")
    # pump: body 34 x 40 x 26.5, outlet pointing up right below the riser, inlet towards the wheel; the hose reaches 15 mm over the outlet
    X, Y, Z = (lambda v: f"riser_x{v:+} mm"), (lambda v: f"riser_y{v:+} mm"), (lambda v: f"floor_t{v:+} mm")
    P = "Pumpe (Beispiel)"; d.rrect("Pump body", d.XY("floor_t"), X(-15.3), Y(-30.2), X(18.7), Y(9.8), "3 mm"); d.new(P, "Pump body", "Pump body", distance="26.5 mm")
    d.circles("Pump outlet", d.XY(Z(25.5)), [("riser_x", "riser_y", "pump_d/2")]); d.join(P, "Pump outlet", "Pump outlet", distance="17 mm")
    d.circles("Pump inlet", {"origin": [0, Y(8.8), 0], "x_dir": [-1, 0, 0], "y_dir": [0, 0, 1]}, [("-riser_x-6 mm", Z(13), "pump_d/2")]); d.join(P, "Pump inlet", "Pump inlet", distance="16.7 mm")
    d.circles("Hose", d.XY(Z(27.5)), [("riser_x", "riser_y", "hose_id/2+1.5 mm"), ("riser_x", "riser_y", "hose_id/2+0.5 mm")]); d.new("Schlauch", "Hose", "Hose", distance="tank_z+tank_floor+riser_h-0.5 mm-floor_t-27.5 mm")
    d.circles("Motor can", d.YZ("motor_x"), [("gen_y", "axis_z", "rf_d/2-0.15 mm")]); d.new("Motor RF-300", "Motor can", "Motor can", distance="rf_l")
    d.circles("Motor shaft", d.YZ("motor_x"), [("gen_y", "axis_z", "shaft_d/2")]); d.join("Motor RF-300", "Motor shaft", "Motor shaft", start_offset="-7 mm", distance="8 mm")
    # A4 film, bent round the tower between posts and guard; stands on the rings of the post sockets
    F = "Klarsichtfolie (Extra)"
    for g, n in (("1.7 mm", "Film"), ("1.9 mm", "Film inside")):
        d.rrect(n, d.XY("rim_z-0.6 mm"), f"-bw/2+{g}", f"by0+{g}", f"bw/2-{g}", "100 mm", f"corner_r-{g}")
        if n == "Film": d.new(F, n, "Film", distance="min(195 mm, tank_z-rim_z-3 mm)")
        else: d.cut(F, n, "Film inside", start_offset="-1 mm", distance="197 mm")
    d.poly("Film end", d.XY("rim_z-2 mm"), [["-bw/2", "56 mm"], ["bw/2", "56 mm"], ["bw/2", "110 mm"], ["-bw/2", "110 mm"]]); d.cut(F, "Film end", "Film end", distance="200 mm")


def extra_parameters(d):
    names = []
    for p in (("pip_w", "1.8 mm", "Width of the crush pips"), ("pip_r", "pipe_d/2-rib_bite+pip_w/2", "Middle of the crush pips in the basin, from the post axis"), ("tank_pip_r", "pipe_d/2-tank_bite+pip_w/2", "Middle of the crush pips in the tank, from the post axis"),
              ("snap_r", "1.5 mm", "Radius of the click bumps on the generator mount"), ("foot_y1", "-20 mm", "Middle of the front feet, y"), ("foot_y2", "150 mm", "Middle of the rear feet, y (keep them clear of the generator)"),
              ("water_a", "(bw-2*wall)*(by1-by0-2*wall)-(4-pi)*(corner_r-wall)^2", "Water surface of the empty basin box"),
              ("fill_max", "floor_t+(1150000 mm^3+7900 mm^3)/water_a", "Highest level for filling, pump off and tank empty: 1.15 l (the second number is what sockets and chamfer displace, measured)"), ("mark_y", "141.5 mm", "Middle of the water marks on the right wall, y"),
              ("tank_lip", "3 mm", "How far the tank rim flares out, 2 to 4"), ("tank_band", "2 mm", "Upright part of the tank rim"), ("fin_r", "6.4 mm", "Free radius between the fins in the overflow: smaller than the ball of the plug (7.8)"), ("hook_x", "-32 mm", "Place of the plug hook on the wheel side of the tank, x"),
              ("seat_d", "18 mm", "Taper seat of the nozzles: diameter at the top"), ("flange_d", "19.6 mm", "Flange of the nozzles. At most 2*(48.4 - nozzle_y) - 1"), ("ear_c", "13.5 mm", "Finger ears of the nozzles: distance from the axis"), ("ear_w", "13 mm", "Finger ears of the nozzles: width"),
              ("ball_d", "15.556 mm", "Ball tip of the plug: seals on a ring of 11 mm diameter in the funnels"), ("plug_t", "9 mm", "Thickness of the plug, 8 to 12. The hook of the tank follows"), ("pin_d", "min(5 mm, bore_b-0.8 mm)", "Guide pin of the plug, thinner than the small nozzle"), ("pin_l", "12 mm", "Length of the guide pin, 8 to 14"),
              ("spout_w", "16 mm", "Width of the spout of the filling cap"), ("duct_h", "9 mm", "Height of the water channel in the filling cap, 7 to 10"), ("arm_slit", "1.6 mm", "Slits beside the spring arms of the generator mount"), ("arm_w", "1.6 mm", "Thickness of the spring arms, 1.2 to 2"),
              ("rib_r", "0.7 mm", "Radius of the crush ribs in the motor pocket"), ("post_w", "1.4 mm", "Wall of the printed posts, 1.26 to 2"), ("gauge_x", "-115 mm", "Place of fit gauge and test cup beside the bench"), ("gauge_t", "1.2 mm", "Plate of the fit gauge")): d.par(*p); names.append(p[0])
    d.group("Details", names)


PARTS = {"Becken": becken, "Speicherbecken": speicherbecken, "Ablassstutzen 8 mm": stutzen8, "Ablassstutzen 6 mm": stutzen6, "Stopfen": stopfen, "Füllstutzen": fuellstutzen,
         "Generatorlager RF-300": lager_rf300, "Generatorlager 130": lager_130, "Generatorlager Original": lager_original, "Pfosten": pfosten, "Passprobe": passprobe, "Dichtprobe": dichtprobe, "Kaufteile": kaufteile}
COLOURS = {"Becken": "#3f7fa8", "Speicherbecken": "#3f7fa8", "Stopfen": "#c8452f", "Pfosten": "#c9ccce", "Passprobe": "#8a9aa3", "Dichtprobe": "#8a9aa3"}      # all other printed parts: orange
PIPES = ("Rohr vorn links", "Rohr vorn rechts", "Rohr hinten links", "Rohr hinten rechts")
REFERENCE = [(n, "#d9dcde", 1 if "rechts" in n else .55) for n in PIPES]+[("Schlauch", "#4f9f57", .8), ("Pumpe (Beispiel)", "#4a4f54", 1), ("Motor RF-300", "#5a5f63", 1), ("Klarsichtfolie (Extra)", "#9fd3e8", .2)]
CONTACTS = [("Becken", n, "press fit: eight crush pips hold the post") for n in PIPES]+[("Speicherbecken", n, "the tank sits on the post, two crush pips touch it") for n in PIPES]+[("Generatorlager RF-300", "Motor RF-300", "press fit: four crush ribs hold the motor")]
FAVOURITES = ("pipe_d", "pipe_id", "axle_d", "hose_id", "rf_d", "rf_l", "m130_l", "wall", "ring_w", "over_h", "riser_h", "tank_h", "post_len", "riser_x", "riser_y", "bore_a", "bore_b", "rib_bite", "tank_bite", "slide_gap", "slot_gap", "cap_gap",
              "guard_z", "front_z", "guard_t")      # the parameters of the table in README.md


def run(script, save):
    """runs the command script headless, saves the design and returns the result of every command"""
    with tempfile.TemporaryDirectory() as t:
        x, r = pathlib.Path(t)/"script.json", pathlib.Path(t)/"result.json"; x.write_text(json.dumps({"commands": script}))
        p = subprocess.run([SC, "run", str(x), "--save", str(save), "--results", "--json-out", str(r)], capture_output=True, text=True)
        if p.returncode: raise SystemExit(f"SolidCraft failed: {p.stdout[-600:]}{p.stderr[-1500:]}")
        return json.loads(r.read_text())      # SolidCraft keeps the previous design as .sc.bak


def report(script, results):
    bad = 0
    for i, (q, x) in enumerate(zip(script, results)):
        n = q["params"].get("name", "")
        if q["command"] == "sketch.solve" and (x["dof"] or x["status"] != "solved"): bad += 1; print("SKETCH", i, x)
        if isinstance(x, dict) and x.get("warning"): bad += 1; print("WARN", q["command"], n, x["warning"])
        if q["command"].startswith("solid.") and not (x.get("changed_bodies") or x.get("created_bodies")): bad += 1; print("NO EFFECT", q["command"], n)
    return bad


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; here = pathlib.Path(__file__).resolve().parent
    if any(x.startswith("--only") for x in sys.argv) and (not a or "--only" in sys.argv): raise SystemExit("use: build.py OUTDIR --only=Becken,...        (without an OUTDIR the design file would be replaced by one with these parts alone)")
    out = pathlib.Path(a[0]).resolve() if a else here; out.mkdir(parents=True, exist_ok=True)
    only = next((x.split("=", 1)[1].split(",") for x in sys.argv if x.startswith("--only=")), list(PARTS)); export = "--no-export" not in sys.argv
    d = Design(); parameters(d); extra_parameters(d)
    for p in only: PARTS[p](d); d.folder("Kaufteile (nicht drucken)" if p == "Kaufteile" else p)
    printed = [p for p in only if p != "Kaufteile"]
    for p in printed: d.do("appearance.assign", bodies=[p], color=COLOURS.get(p, "#e39a2d"))
    if "Kaufteile" in only:
        for n, colour, o in REFERENCE: d.do("appearance.assign", bodies=[n], color=colour, opacity=o)
        for a_, b_, why in CONTACTS:
            if a_ in only: d.do("assembly.intended_contact.add", a=a_, b=b_, reason=why)
    d.do("document.metadata.set", values={"project": "Wasserkraftwerk", "description": "Test bench for the children's CD water wheels: basin with bearings and generator mount, tower, upper tank with overflow, nozzles and plug. The wheel parts are in the design Wasserkraftwerk - Wasserrad."})
    d.do("component.activate", component="root"); d.do("inspect.measure"); i = len(d.C)-1; d.do("body.print_faces", bodies=printed)
    if export:      # STL lies in print orientation, STEP stands as modelled
        for f in ("stl", "step"): (out/f).mkdir(exist_ok=True)
        for p in printed: d.do("file.export", path=str(out/"stl"/f"{p}.stl"), bodies=[p], lay_on_print_faces=True, chord=.018 if p == "Becken" else .012); d.do("file.export", path=str(out/"step"/f"{p}.step"), bodies=[p])
    res = run(d.C, out/f"{NAME}.sc"); bad = report(d.C, res)
    for b in res[i]["bodies"]: print(f"{b.get('name', b.get('body'))}: closed {b['closed']}, {b['volume_mm3']/1000:.2f} cm3, faces {b['faces']}, bbox {[round(v, 2) for v in b['bbox']['min']]} .. {[round(v, 2) for v in b['bbox']['max']]}")
    print("commands", len(d.C), "problems", bad, "print faces set", res[i+1]["all_set"])
