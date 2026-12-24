"""How hard does the pressed-in rod push the drive shaft apart, and how well does it sit? Voxel finite elements (vox.py) on ../stl/Antriebswelle.stl.
Every rib is squeezed between rod and wall: force = crush curve of the rib in series with the give of the wall.
Crush curve: one rib 0.62 mm wide, 0.275 mm high, 6 mm long, elastic-plastic finite elements, PLA+ yields at 55 MPa.
run: uv run --no-project --python 3.13 --with numpy --with trimesh --with scipy --with shapely --with networkx --with pillow --with rtree python rodfit.py [other.stl thin-end]"""
import math, pathlib, sys, numpy as np, trimesh
from vox import Vox
HERE = pathlib.Path(__file__).resolve().parent; STL = HERE.parent/"stl"/"Antriebswelle.stl"
BITE = np.r_[0, np.linspace(.01, .16, 12)]; FORCE = np.array([0, 128.8, 289.3, 360.3, 385.8, 407.9, 428.6, 448.7, 467.9, 486.6, 504.5, 522.2, 538.7])   # mm, N on 6 mm
STRONG = 46.                                             # MPa, lower value of PLA+ along the layers
def ribs(m, z):
    """angles of the ribs at height z above the bed"""
    q = min((np.asarray(d)[:, :2] for d in m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete), key=lambda p: np.hypot(*p.T).max()); r = np.hypot(*q.T); a = np.degrees(np.arctan2(q[:, 1], q[:, 0])) % 360; k = np.sort(a[r < r.min()+.02])
    d = np.diff(np.r_[k, k[0]+360]); i = int(d.argmax())+1; k = np.r_[k[i:], k[:i]+360]                 # start behind the widest gap, so that a rib at 0 degrees counts once
    g = np.split(k, np.where(np.diff(k) > 30)[0]+1); return [float((v[0]+v[-1])/2) % 360 for v in g], 2*r.min()
def wall(m, z0, L, lo, hi, w, h, hold):
    """100 N outwards on each of the three ribs that lie between z0 and z0+L: give of the wall (N/mm), tension in the wall, tension across the layers"""
    A, d = ribs(m, z0+L/2); v = Vox(m, [-w, -w, lo], [w, w, hi], h, 2300., (lambda Q: Q[:, 2] < lo+.01) if hold == "low" else (lambda Q: Q[:, 2] > hi-.01)); n = max(3, int(round(L))+1); T = []
    for b in A:
        e = np.array([math.cos(math.radians(b)), math.sin(math.radians(b)), 0])
        for z in np.linspace(z0+.25, z0+L-.25, n): T.append(((2.05*e[0], 2.05*e[1], z), 100/n*e))
    U, s1, sz = v.solve(T); ok = np.hypot(v.C[:, 0], v.C[:, 1]) > 2.4; return dict(ribs=len(A), dia=d, k=100/np.mean(v.move), s=np.percentile(s1[ok], 99.9)/100, sz=np.percentile(sz[ok], 99.9)/100, L=L)
def squeeze(q, shrink, rod=4.0):
    """force on one rib when the printed bore is `shrink` mm smaller in diameter than drawn"""
    b = (rod-(q["dia"]-shrink))/2
    if b <= 0: return 0.
    lo, hi = 0., 600.
    for _ in range(50):
        F = (lo+hi)/2; lo, hi = (F, hi) if np.interp(F*6/q["L"], FORCE, BITE)+F/q["k"] < b else (lo, F)
    return lo
if __name__ == "__main__":
    R = []
    def check(n, e, m, ok): R.append(bool(ok)); print("PASS" if ok else "FAIL", "|", n, "| expected", e, "| measured", m, flush=True); LOG.append(f"{'PASS' if ok else 'FAIL'} | {n} | expected {e} | measured {m}")
    LOG = []; m = trimesh.load(STL, force="mesh"); m.merge_vertices(); S = (0, .1, .2, .3)
    g = wall(m, 3., 6., 0., 14.4, 10.2, .6, "high"); d = wall(m, 54., 2., 46.4, 64., 5.2, .4, "low")
    Fg, Fd = [squeeze(g, s) for s in S], [squeeze(d, s) for s in S]; row = lambda V, f="{:.0f}": " / ".join(f.format(v) for v in V)
    check("crush ribs in the gear, bore as drawn / 0.1 / 0.2 / 0.3 mm smaller: tension in the wall", "at most 35 MPa (PLA+ holds 46 to 59)", f"rib force {row(Fg)} N, tension {row([f*g['s'] for f in Fg])} MPa, across the layers {row([f*g['sz'] for f in Fg])} MPa", max(Fg)*g["s"] <= 35 and g["ribs"] == 3)
    H = [3*f*.3 for f in Fg]; check("the three crush ribs hold the rod alone", "at least 100 N", f"{row(H)} N along the axis, {row([h*2/1000 for h in H], '{:.2f}')} Nm against turning", min(H) >= 100)
    check("guide ribs below the thread: tension in the wall", "no more than a touch (10 N) until the bore is 0.1 mm smaller, then at most 25 MPa", f"rib force {row(Fd)} N, tension {row([f*d['s'] for f in Fd])} MPa, across the layers {row([f*d['sz'] for f in Fd])} MPa", max(Fd)*d["s"] <= 25 and Fd[1] < 10 and d["ribs"] == 3)
    if len(sys.argv) > 1:
        o = trimesh.load(sys.argv[1], force="mesh"); o.merge_vertices(); t = wall(o, 61.5, 6., 56., 70.4, 5.2, .4, "low"); Ft = [squeeze(t, s) for s in S]; l = f"     | for comparison, ribs in the thin threaded end instead: rib force {row(Ft)} N, tension {row([f*t['s'] for f in Ft])} MPa"; print(l); LOG.append(l)
    (HERE/"results-rod.txt").write_text("\n".join(LOG)+"\n"); print(f"{sum(R)} of {len(R)} checks passed")
