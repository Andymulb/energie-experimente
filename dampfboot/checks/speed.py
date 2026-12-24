"""Speed in calm water with the hull model of docs/research/hull-speed.   usage: speed.py draught_mm"""
import os, sys
import numpy as np, shapely.geometry as sg
from boat import REPO, mesh

T = float(sys.argv[1]); m = mesh(); os.chdir(REPO/"docs/research/hull-speed"); sys.path.insert(0, ".")
from compare import Curve, Hull

LIGHT = 2.5                                                                              # mN, research value for one tea light; 1.7 weak, 3.7 strong
zz = np.linspace(.05, T, 12); P = [max((sg.Polygon(d[:, :2]) for d in m.section([0, 0, 1], [0, 0, z]).discrete), key=lambda p: p.area) for z in zz]
y = np.linspace(P[-1].bounds[1]+.01, P[-1].bounds[3]-.01, 161)
f = np.array([[p.intersection(sg.LineString([(-60, v), (60, v)])).length/2e3 for p in P] for v in y])
h = Hull(y*1e-3, (zz-T)*1e-3, f); C = Curve([(h, (0.,))])
print(f"under water: {h.vol*1e6:.0f} cm3, wetted {h.S*1e4:.0f} cm2, {np.ptp(y):.0f} mm long")
for t in (1.7, LIGHT, 3.7):
    a = [100*C.speed(t, k, w, tube=dict(d=.003, dep=.006, ang=70), S=2*np.pi*1e-6) for k, w in (("mid", 1), ("tur", 1.3), ("lam", .7))]
    print(f"thrust {t} mN: {a[0]:.1f} cm/s ({a[1]:.1f} to {a[2]:.1f})")
