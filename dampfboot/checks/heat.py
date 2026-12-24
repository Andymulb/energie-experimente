"""How warm does the plastic get?   usage: heat.py [draws]
Every guess (flame, radiation, cooling, felt, lake 18 to 28 C ...) is drawn from a wide range. Air 30 C. Rim distance and height are measured on the mesh of the boat."""
import sys
import numpy as np
from boat import FLAME_Y, FLOOR, mesh
from heat_model import F

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
v = mesh().vertices; r = np.hypot(v[:, 0], v[:, 1]-FLAME_Y); up = v[:, 2] > 12; beside = up & (abs(v[:, 1]-FLAME_Y) < 14)
R, H = r[beside].min(), v[beside & (r < 41)][:, 2].max(); screen = up & (v[:, 1] > FLAME_Y+35)
print(f"measured: cockpit wall {R:.1f} mm from the flame, rim there up to {H:.1f} mm over the keel; coloured plastic (over 21.8) from {r[v[:, 2] > 21.8].min():.1f} mm; windscreen (over 28) from {r[v[:, 2] > 28].min():.1f} mm, {v[screen][:, 2].max():.1f} high")
CASES = {"shade": {}, "shade, light 3 mm off the middle": dict(r=-3), "half sun (400 W/m2), white": dict(sun=400.), "half sun, one strip of kitchen foil": dict(sun=400., foil=10., afoil=.3, efoil=.2)}
print(f"{N} draws; middle / 95 % stay below / highest, in C")
for name, k in CASES.items():
    k = dict(k); rt = R+k.pop("r", 0); U = np.random.default_rng(3).uniform; L = []
    for _ in range(N):
        q = dict(skin=U(1.2, 1.6), Tw=U(18, 28), Q=U(1.3, 2.2), foot=U(.15, .4), P=U(30, 45), Lf=U(25, 38), chi=U(.14, .21), hair=U(.75, 1.2), hlake=U(150, 500), kpla=U(.13, .2), conv=U(2, 5), Wcoil=U(.2, .6), zcoil=U(24, 32), kfelt=U(.035, .08), kair=U(.03, .15), film=U(5., 6.2)); q["back"] = U(.1, .7)
        dry = dict(back=U(1, 5), Wcoil=U(3, 9), hlake=U(40, 150)); m = F(**{**q, **dict(r_tub=rt, r_out=rt+8, z_deck=H-FLOOR, ring=17.25), **k}); row = []
        for minutes, change, dt in ((30, {}, 60), (2, dry, 30), (18, {}, 60)):
            m.p.update(change); o = m.run(minutes, dt=dt); row += [max(o["wall"], o["edge"]), o["floor"], o["ring"], o["felt"], o["cup"]]
        L.append(row)
    L = np.array(L); print(name)
    for i, (s, goal) in enumerate((("30 min normal", 45), ("2 min dry coil", 50), ("20 min dry coil", 50))):
        w = L[:, 5*i:5*i+5]; print(f"  {s:16s}"+" | ".join(f"{p} {np.median(w[:, j]):.0f}/{np.quantile(w[:, j], .95):.0f}/{w[:, j].max():.0f}" for j, p in enumerate(("rim", "floor", "ring", "felt", "cup")))+f" | rim over {goal}: {np.mean(w[:, 0] > goal):.0%}", flush=True)
