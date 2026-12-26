"""The scene for the pictures in img/, rendered by pictures.py. Every picture is one frame: 0 overview, 1 section, 2 to 7 the six steps of the assembly.
Lengths in mm in the frame of the design (z up, the wheel looks towards -y). The parts come from the folder in the variable ENGINE_PARTS."""
import os, pathlib, sys
import numpy as np
import blender_common as bc
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import engine as E

ID = "dampfmaschine"
DURATION = 0.2667
SAMPLES = 160
COLOUR = {"Zylinder": "white", "Zylinderboden": "white", "Ventildeckel": "white", "Kolben": "yellow", "Kolbenstange": "yellow", "Pleuel": "yellow", "Schieber": "violet", "Ventilstange": "violet", "Ventilkurbel": "violet",
          "Schwungrad": "teal", "Fuß": "teal", "Gestell": "graphite", "Kamin": "graphite", "Mundstück": "green"}
INSIDE = {"Zylinder": "teal", "Zylinderboden": "teal", "Ventildeckel": "teal", "Gestell": "graphite", "Kolben": "yellow", "Schieber": "violet", "Mundstück": "green"}      # cut open in the section, colour of the cut face
ALONG = {"+z": (90, 0, 0), "-z": (-90, 0, 0), "+y": (0, 0, 0), "-x": (0, -90, 0)}          # turns a screw that points up into the axis of engine.py
AXIS = {"+z": (0, -1, 0), "-z": (0, 1, 0), "+y": (0, 0, 1), "-x": (-1, 0, 0)}
A = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)              # engine.py -> design


def screw(length):
    """M3 with cylinder head, tip up, under the head at 0; grooves instead of a real thread"""
    rib = [(r, z) for z in np.arange(1, length-.6, .5) for r, z in ((1.24, z), (1.5, z+.25))]
    return bc.lathe([(0, -1.4), (1.25, -1.4), (1.35, -3), (2.45, -3), (2.75, -2.7), (2.75, 0), (1.5, 0), *rib, (1.2, length), (0, length)], 40)


def bearing():
    (z0, z1), ri, ro = E.BEARING["z"], E.BEARING["inner"]/2, E.BEARING["outer"]/2; w = (z1-z0)/2
    ring = lambda a, b: bc.lathe([(a, -w), (b, -w), (b, w), (a, w), (a, -w)], 96)
    shield = bc.lathe([(6, -w+.6), (9.2, -w+.6), (9.2, w-.6), (6, w-.6), (6, -w+.6)], 96)
    return (ring(ri, 6)+ring(9.2, ro)+shield).rotate(x=90).move(y=-(z0+z1)/2)


def nut(x, y, corner):
    a = np.radians(corner+60*np.arange(6)); r = E.NUT_ACROSS/np.sqrt(3); b = np.radians(np.arange(0, 360, 7.5)); n, m = 6, len(b); z0, z1 = E.NUT_Z
    ring = [(x+r*np.cos(t), -z, y+r*np.sin(t)) for z in (z0, z1) for t in a]+[(x+3.4*np.cos(t), -z, y+3.4*np.sin(t)) for z in (z0, z1) for t in b]; f = []
    for i in range(6): j = (i+1) % 6; f += [(i, j, n+j), (i, n+j, n+i)]
    i0, i1 = 2*n, 2*n+m
    for i in range(m): j = (i+1) % m; f += [(i0+i, i1+j, i0+j), (i0+i, i1+i, i1+j)]
    for o, inner, back in ((0, i0, True), (n, i1, False)):                                    # flat sides between hexagon and hole
        for i in range(m):
            j = (i+1) % m; h, k = int(((b[i]-a[0]) % (2*np.pi))/(np.pi/3)+.5) % 6, int(((b[j]-a[0]) % (2*np.pi))/(np.pi/3)+.5) % 6
            t = [(inner+i, inner+j, o+h)]+([(inner+j, o+k, o+h)] if k != h else []); f += [q if back else q[::-1] for q in t]
    return bc.Geo(ring, [q[::-1] for q in f])


class Shot:
    """one frame with its own copies of the parts"""
    mats, geos = {}, {}

    def __init__(self, n, degrees=0.0): self.n, self.pose = n, E.pose(degrees)[0]

    def _mat(self, colour):
        if colour not in self.mats: self.mats[colour] = bc.metal("#C9CED3", .4) if colour == "metal" else bc.plastic(colour)
        return self.mats[colour]

    def _add(self, name, geo, colour, move, tie):
        if tie in self.pose: m = A @ self.pose[tie] @ A.T; geo = bc.Geo(geo.v @ m[:3, :3].T+m[:3, 3], geo.f)
        o = bc.add(f"{self.n} {name}", geo.move(*move), self._mat(colour)); bc.show(o, (self.n-.5)/bc.FPS, (self.n+.5)/bc.FPS); return o

    def part(self, *names, move=(0, 0, 0)):
        for name in names:
            if name not in self.geos: self.geos[name] = bc.stl(os.path.join(os.environ["ENGINE_PARTS"], f"{name}.stl"))
            geo = self.geos[name]
            if name == "Mundstück": m = A @ E.turn(E.MOUTH_TURN, (0, E.VALVE)) @ A.T; geo = bc.Geo(geo.v @ m[:3, :3].T+m[:3, 3], geo.f)
            o = self._add(name, geo, COLOUR[name], move, name)
        return o

    def screw(self, *names, out=0.0, move=(0, 0, 0)):
        """out: how far the screw is pulled out of its hole"""
        for name in names:
            for full, (p, axis, length, tie) in E.SCREWS.items():
                if full == name or full.startswith(name+" "):
                    at = np.array(E.world(p))-out*np.array(AXIS[axis])+move; self._add(full, screw(length).rotate(*ALONG[axis]).move(*at), "metal", (0, 0, 0), tie)

    def bearing(self, move=(0, 0, 0)): return self._add("bearing", bearing(), "metal", move, None)
    def nuts(self, move=(0, 0, 0)):
        for i, q in enumerate(E.NUTS): self._add(f"nut {i}", nut(*q), "metal", move, "Schwungrad")

    def way(self, name, a, b):
        """thin dark line along which a part slides into its place"""
        a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.linalg.norm(b-a)/4)); self.mats.setdefault("line", bc.glow("#1D3B4A", .1)); g = None
        for i in range(n): q = bc.tube([a+(b-a)*(i+.0)/n, a+(b-a)*(i+.55)/n], .32, seg=10); g = q if g is None else g+q
        o = bc.add(f"{self.n} way {name}", g, self.mats["line"], shadow=False); bc.show(o, (self.n-.5)/bc.FPS, (self.n+.5)/bc.FPS)


def build():
    lights = bc.studio(center=(0, 0, 40), size=190, view_az=-60, floor_z=-36.2, strength=1.3); bc.show(lights[-1], 0, .5/bc.FPS)
    every = list(COLOUR); keys = []
    look = lambda n, **k: keys.append((n/bc.FPS, dict(dict(lens=85, roll=0), **k)))

    s = Shot(0, 62); s.part(*every); s.screw(*E.SCREWS); s.bearing(); s.nuts(); look(0, target=(3, 8, 39), az=-44, el=17, dist=790)

    s = Shot(1, 60)                                                                           # cut through the middle, seen from the left side
    for name in every:
        o = s.part(name)
        if name in INSIDE: bc.cut(o, (-1, 0, 0), 0, bc.cut_face(INSIDE[name]))
    o = s.bearing(); bc.cut(o, (-1, 0, 0), 0, bc.metal("#8E979F", .6)); s.nuts()
    s.screw("axle", "crank pin", "rod pin", "valve pin", "slider pin", "leg right", "foot right", "bottom right", "cover right"); look(1, target=(0, 12, 41), az=180, el=0, dist=1800, lens=200)
    _, piston, slider = E.pose(60)
    marks = {"mouthpiece": (0, 46, 80), "slider": (0, 22.6, 63), "piston": (0, -6, 85+piston), "cylinder": (0, -14.3, 62), "wheel": (0, 7, 14), "chimney": (9.5, 18, 108), "crank": (0, 24, -4), "rod": (0, 28, 22), "conrod": (0, -2.6, 26)}
    fresh = [(0, 64, 75), (0, 40, 75), (0, 25, 75), (0, 22.4, 78), (0, 20.5, 84.5), (0, 17, 87), (0, 16.5, 92), (0, 13, 93.8), (0, 5, 91.5)]                  # way of the air, drawn by pictures.py
    used = [(0, 5, 60), (0, 12, 56.3), (0, 16.5, 58), (0, 17, 62.5), (0, 20.5, 64.5)], [(9.5, 18, 119), (9.5, 18, 131)]
    marks |= {f"fresh {i}": p for i, p in enumerate(fresh)} | {f"used {i}": p for i, p in enumerate(used[0])} | {f"out {i}": p for i, p in enumerate(used[1])}
    for name, p in marks.items(): bc.anchor(name, p)

    s = Shot(2)                                                                               # bottom onto the rod, rod into the piston, screw
    s.part("Kolben", move=(0, 0, 22)); s.screw("piston screw", out=17, move=(0, 0, 22)); s.part("Kolbenstange"); s.part("Zylinderboden", move=(0, 0, 7))
    s.way("rod", (0, 0, 88.5), (0, 0, 99.5)); s.way("screw", (12, 0, 106.6), (23, 0, 106.6)); look(2, target=(2, 0, 80), az=-42, el=16, dist=405)

    s = Shot(3)                                                                               # piston into the cylinder, bottom with two screws
    s.part("Zylinder", move=(0, 0, 30)); s.part("Kolben", "Kolbenstange", move=(0, 0, -20)); s.screw("piston screw", move=(0, 0, -20)); s.part("Zylinderboden", move=(0, 0, -13)); s.screw("bottom", out=16, move=(0, 0, -13))
    look(3, target=(0, 2, 72), az=-52, el=-14, dist=560)

    s = Shot(4)                                                                               # slider and cover from the back
    s.part("Zylinder", "Zylinderboden", "Kolben", "Kolbenstange"); s.screw("bottom"); s.part("Schieber", move=(0, 26, 0)); s.part("Ventildeckel", move=(0, 52, 0)); s.screw("cover", out=13, move=(0, 52, 0))
    look(4, target=(0, 37, 68), az=38, el=16, dist=500)

    s = Shot(5)                                                                               # bearing, nuts, shaft and valve crank
    s.part("Gestell"); s.bearing(move=(0, 22, 0)); s.part("Schwungrad", move=(0, -52, 0)); s.nuts(move=(0, -34, 0)); s.part("Ventilkurbel", move=(0, 42, 0)); s.screw("axle", out=17, move=(0, 42, 0))
    s.way("shaft", (0, -28, 0), (0, 80, 0)); look(5, target=(0, 6, 2), az=38, el=20, dist=600)

    s = Shot(6)                                                                               # frame to cylinder and foot
    up = (0, 0, 0); s.part("Zylinder", "Zylinderboden", "Kolbenstange", "Schieber", "Ventildeckel", move=(0, 34, 0)); s.screw("bottom", "cover", move=(0, 34, 0)); s.part("Fuß", move=(0, 34, 0))
    s.part("Gestell", "Schwungrad", "Ventilkurbel"); s.bearing(); s.nuts(); s.screw("axle"); s.screw("leg", "foot", out=14); look(6, target=(0, 14, 34), az=-58, el=18, dist=720)

    s = Shot(7)                                                                               # rods, chimney, mouthpiece
    s.part("Zylinder", "Zylinderboden", "Kolben", "Kolbenstange", "Schieber", "Ventildeckel", "Fuß", "Gestell", "Schwungrad", "Ventilkurbel"); s.bearing(); s.nuts(); s.screw("bottom", "cover", "axle", "leg", "foot")
    s.part("Pleuel", move=(0, -26, 0)); s.screw("crank pin", "rod pin", out=18, move=(0, -26, 0)); s.part("Ventilstange", move=(0, 22, 0)); s.screw("valve pin", "slider pin", out=12, move=(0, 22, 0))
    s.part("Kamin", move=(0, 0, 20)); s.part("Mundstück", move=(0, 24, 0)); look(7, target=(0, 6, 50), az=24, el=14, dist=830)
    bc.camera(keys, ease="linear", lens=85)
