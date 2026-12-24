"""Demo of the library: the steam boat cut open in a block of water. The tube is simplified, it only shows how the tools are used."""
import math
import numpy as np
import blender_common as bc
from blender_common import Track

ID = "demo"
DURATION = 5.0
LEVEL = 8.9                                                         # water line in mm, from dampfboot/README.md

def build():
    frames = round(DURATION * bc.FPS)
    bc.studio(center=(0, 100, 20), size=260, view_az=-12, floor_z=-45.2)
    bc.camera([(0, dict(target=(0, 92, 12), az=-34, el=24, dist=560, lens=52)), (3.2, dict(target=(0, 92, 8), az=-14, el=13, dist=480))], ease="smooth")

    # kit part from the STL file, the cut opens while the camera moves
    hull = bc.stl("dampfboot/stl/Boot.stl"); boat = bc.add("boat", hull, bc.plastic("teal"))
    bc.cut(boat, (1, 0, 0), Track([(0.4, 44), (2.2, 0.3)]), bc.cut_face("teal"))

    # tea light, flame, brass tube with a real bore
    cup = bc.lathe([(0, 7.2), (18.5, 7.2), (19, 7.7), (19, 23), (18.4, 23), (18.4, 20.2), (0, 20.2)], center=(0, 86, 0)); bc.add("tea light", cup, bc.metal())
    bc.add("wax", bc.cylinder(18.2, 8, 20.6, (0, 86)), bc.plastic("white")); bc.flame("flame", (0, 86, 21), height=20); bc.warm_light((0, 86, 36), Track([(0, 1.0), (5, 1.4)]))
    a = np.linspace(0, 2 * np.pi * 3.5, 90); coil = np.stack([-5.4 + a / (2 * np.pi) * 3.1, 86 - 9 * np.sin(a), 53 - 9 * np.cos(a)], 1)
    aft = lambda x, z0: [(x, 60, z0), (x, 20, z0 - 9), (x, -8, z0 - 16), (x, -20, z0 - 25), (x, -30, 2.5), (x, -40, 2.0)]
    path = np.vstack([bc.smooth_path(aft(-5.4, 41)[::-1] + [tuple(coil[0])], 1.0)[:-1], coil, bc.smooth_path([tuple(coil[-1])] + aft(5.4, 52), 1.0)[1:]])
    bc.add("tube", bc.tube(path, 1.5, 1.0), bc.brass())

    # water with small waves, pressed down by the hull
    xs, ys = np.arange(-120, 0.1, 1.5), np.arange(-95, 262, 1.5); X, Y = np.meshgrid(xs, ys, indexing="ij"); under = bc.underside(hull, X, Y) + .15
    def level(t):
        r = np.hypot(X + 4, Y + 42); wake = 1.1 * np.exp(-r / 45) * np.sin(r / 5.5 - 9 * t); return np.minimum(LEVEL + .35 * np.sin(X / 13 + 1.6 * t) + .35 * np.sin(Y / 17 - 2.2 * t) + wake, under)
    bc.water_block("water", xs, ys, -45, level)

    # moving water behind the tube as streaks, colour shows the speed
    jet = bc.smooth_path([(-3, -40, 2), (-3, -65, -2), (-3, -92, -8)], 1); p, r = bc.flow_points(jet, 90, frames, speed=70, spread=6, radius=1.0)
    bc.animated_points("jet", p, r, value=np.linspace(0, 1, 90), streak=4)

    # force on the boat
    bc.arrow("thrust", (6, 100, -20), Track([(2.2, (0, 0, 0)), (3.2, (0, 75, 0))]), width=7)
    bc.anchor("flame", (0, 86, 36)); bc.anchor("coil", (4, 95, 53)); bc.anchor("hull", (0, 180, 20))
