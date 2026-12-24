"""Contact picture of the materials: a clear valve with water in it, plastics with a corner cut, brass, steam, flame, arrow. One second long."""
import numpy as np
import blender_common as bc
from blender_common import Track

ID = "materials"
DURATION = 1.0

def build():
    bc.studio(center=(0, 0, 15), size=260, view_az=-90)
    bc.camera([(0, dict(target=(0, 5, 18), az=-90, el=32, dist=520))])
    valve = bc.stl("teslaventil/stl/Teslaventil.stl").rotate(z=-90).move(0, 55, 0); bc.add("valve", valve, bc.petg())
    g = bc.cylinder(9, 0, 60, (0, 0)).rotate(y=90).move(-90, 55, 15); bc.add("water rod", g, bc.water())
    p, r = bc.flow_points([(-88, 55, 15), (-30, 55, 15)], 60, 30, speed=60, spread=7, radius=1.1); bc.animated_points("balls", p, r, value=np.linspace(0, 1, 60))
    for i, c in enumerate(("white", "teal", "yellow", "graphite", "green", "coral", "sky", "violet")):
        o = bc.add("cup " + c, bc.lathe([(0, 0), (11, 0), (12, 1), (12, 26), (11, 27), (9, 27), (9, 3), (0, 3)], center=(-108 + 31 * i, -10, 0)), bc.plastic(c))
        bc.cut(o, (0, -1, 0), 10, bc.cut_face(c), (1, 0, 0), -108 + 31 * i)
    bc.add("brass", bc.tube(bc.smooth_path([(-110, -50, 5), (-80, -60, 5), (-50, -45, 5)]), 4, 2.6), bc.brass()); bc.add("metal", bc.cylinder(12, 0, 14, (-25, -50)), bc.metal())
    bc.add("steam jet water", bc.box((55, -30, 0), (120, -18, 30)), bc.water())
    bc.flame("flame", (-25, -50, 14)); bc.arrow("force", (0, -55, 8), (45, 0, 0), width=6)
    rng = np.random.default_rng(3); q = rng.normal(size=(1, 60, 3)) * (11, 6, 9) + (82, -45, 26); bc.animated_points("steam", np.repeat(q, 30, 0), rng.uniform(5, 13, 60), mat=bc.steam(), detail=4)
