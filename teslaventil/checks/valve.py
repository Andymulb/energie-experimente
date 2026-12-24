# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "networkx==3.5", "rtree==1.4.1"]
# ///
"""Volume of the cups from the final mesh and running times with the simulated loss factors per loop,
but with the house-shaped channel section (area and hydraulic diameter) of the closed valve. usage: uv run checks/valve.py [Teslaventil.stl]"""
import math, pathlib, sys
import numpy as np, trimesh

m = trimesh.load(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]/"stl/Teslaventil.stl"); m.merge_vertices()
CH, SIDE, RIDGE, FILL, LOW = 3.0, 2.4, 1.0, 11.0, 0.5*(6+9*15+19.2)*3/math.sqrt(10)
BRIM = m.bounds[1][1]; LINE = BRIM-FILL
LOSS = {"A": ([50, 100, 200, 300, 400, 600, 800, 1000, 1300, 2000], [4.8, 2.75, 1.76, 1.42, 1.26, 1.09, 1.02, 0.98, 0.93, 0.9], [5.1, 3.8, 3.85, 4.0, 3.95, 3.8, 3.75, 3.7, 3.7, 3.7]),
        "B": ([69, 128, 235, 429, 803, 2000], [3.95, 2.55, 1.85, 1.5, 1.3, 1.2], [4.88, 4.14, 4.13, 4.45, 4.14, 4.1])}


def inside(y):
    """open area of the cup at height y"""
    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]); p, _ = s.to_2D()
    return sum(q.convex_hull.area-q.area if abs(y) > BRIM-0.7 else sum(trimesh.path.polygons.Polygon(r).area for r in q.interiors) for q in p.polygons_full)


STEP = 0.25; ys = np.arange(LOW-1, BRIM-0.7, STEP)+STEP/2; cups = {}
for name, sg in (("LEICHT", 1), ("SCHWER", -1)):
    V = np.array([inside(sg*y) for y in ys]); k = np.where(V < 12)[0][-1]+1; cups[name] = (ys, V, k); tot = np.cumsum(V[k:])*STEP/1000; at = lambda y: float(np.interp(y, ys[k:]+STEP/2, tot))
    print(f"cup {name}: begins at y {ys[k]:.1f}, to the line (y {LINE:.0f}) {at(LINE):.1f} ml, to the brim {tot[-1]+V[-1]*0.7/1000:.1f} ml, section of the full cup {V[-1]:.0f} mm2")


def flow(y, Re, K, area, dh, nu=1e-6):
    u = 0.4
    for _ in range(80):
        R = max(u*dh/1000/nu, 1); f = max(64/R, 0.3164/R**0.25)*0.9; u = 0.5*u+0.5*math.sqrt(2*9.81*(y+LOW)/1000/(10*np.interp(R, Re, K)+1.5+f*72/dh))
    return u*area*1e-6, u, R


def channel(sag=0.0, narrow=0.0):
    w, r, h = CH-narrow, RIDGE, SIDE+(CH-RIDGE)/2-sag; slope = (w-r)/2; area = w*(h-slope)+(w+r)/2*slope; return area, 4*area/(2*(h-slope)+w+r+2*slope*math.sqrt(2))


def times(name, Re, K, a, d):
    y, V, k = cups[name]; line = sum(V[i]*STEP*1e-9/flow(y[i], Re, K, a, d)[0] for i in range(k, len(y)) if y[i] < LINE); start = sum(V[i]*STEP*1e-9/flow(y[i], Re, K, a, d)[0] for i in range(k, len(y)) if y[i] > LINE)
    return line, start+V[-1]*0.7e-9/flow(BRIM, Re, K, a, d)[0], flow(LINE, Re, K, a, d)


for text, s, nr in (("as drawn", 0, 0), ("roof sags 0.3 mm", 0.3, 0), ("roof sags 0.6 mm", 0.6, 0), ("channel 0.2 mm narrower", 0, 0.2), ("both, 0.3 and 0.2 mm", 0.3, 0.2)):
    a, d = channel(s, nr)
    for q, (Re, Ke, Kh) in LOSS.items():
        e, h = times("LEICHT", Re, Ke, a, d), times("SCHWER", Re, Kh, a, d)
        print(f"{text:24s} {a:4.1f} mm2, loss set {q}: easy {e[0]:4.1f} s, hard {h[0]:4.1f} s, ratio {h[0]/e[0]:.2f}; brim to line {e[1]:.1f} s easy, {h[1]:.1f} s hard; Re {e[2][2]:.0f} and {h[2][2]:.0f}, flow {e[2][0]*1e6:.1f} and {h[2][0]*1e6:.1f} ml/s")

# water for the whole series: poured into an empty cup up to 5 mm above the line while it already runs out below
series = []
for rate in (8, 12, 20):
    got = []
    for name in cups:
        y, V, k = cups[name]; q = np.mean([[flow(v, Re, K, *channel())[0]*1e6 for v in y[k:]] for Re, K in ((r, (e if name == "LEICHT" else h)) for r, e, h in LOSS.values())], axis=0)      # ml/s
        up = y[k:] < LINE+5; got.append(sum(V[k:][up]*STEP/1000*rate/(rate-q[up])))
    series.append(3*sum(got)+max(got)); print(f"poured at {rate:2d} ml/s: {got[0]:.0f} ml for a run with LEICHT on top, {got[1]:.0f} ml with SCHWER on top, {series[-1]:.0f} ml for the series of 7 runs")
