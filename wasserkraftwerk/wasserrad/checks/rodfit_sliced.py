"""The same press fit as in rodfit.py, but with the plastic as the slicer lays it: a closed ring of lines around the bore, grid infill (15 %) behind it, solid lines again at the outside.
Exact shapes, second-order finite elements (NGSolve). Kept here so that the choice of 8 wall loops can be followed.
run: uv run --no-project --python 3.13 --with numpy --with ngsolve python rodfit_sliced.py      (adds its lines to results-rod.txt)"""
import pathlib, sys, numpy as np
from netgen.occ import Cylinder, Glue, OCCGeometry, Pnt, Z
from ngsolve import *
E0, nu = 2300., .36; HERE = pathlib.Path(__file__).resolve().parent
BITE = np.r_[0, np.linspace(.01, .16, 12)]; FORCE = np.array([0, 128.8, 289.3, 360.3, 385.8, 407.9, 428.6, 448.7, 467.9, 486.6, 504.5, 522.2, 538.7])   # crush curve of one rib, 6 mm long (rodfit.py)
def ring(r0, r1, z0, z1): return Cylinder(Pnt(0, 0, z0), Z, r=r1, h=z1-z0)-Cylinder(Pnt(0, 0, z0-1), Z, r=r0, h=z1-z0+2)
# radii read from the sliced layers: s = solid lines, i = infill; hub of the gear z 0 to 7, tube above it
LAYOUT = {"drawn solid": [((2.25, 10, 0, 7), "s"), ((2.25, 7, 7, 18), "s")],
          "4 wall loops": [((2.25, 3.9, 0, 18), "s"), ((3.9, 8.3, 0, 1.6), "s"), ((3.9, 8.3, 1.6, 6), "i"), ((8.3, 10, 0, 7), "s"), ((3.9, 8.3, 6, 6.2), "s"), ((5.3, 8.3, 6.2, 7), "s"), ((3.9, 5.3, 6.2, 18), "i"), ((5.3, 7, 7, 18), "s")],
          "8 wall loops": [((2.25, 5.5, 0, 7), "s"), ((5.5, 6.6, 0, 1.6), "s"), ((5.5, 6.6, 1.6, 6), "i"), ((5.5, 6.6, 6, 7), "s"), ((6.6, 10, 0, 7), "s"), ((2.25, 7, 7, 18), "s")]}
def solve(parts, Einf):
    S = []
    for q, m in parts: s = ring(*q); s.mat(m); S.append(s)
    g = Glue(S)
    for f in g.faces:
        if abs(f.center.z-18) < 1e-4: f.name = "fix"
    m = Mesh(OCCGeometry(g).GenerateMesh(maxh=.55, grading=.5)); m.Curve(2); E = m.MaterialCF({"s": E0, "i": Einf}, default=E0); lam, mu = E*nu/(1+nu)/(1-2*nu), E/2/(1+nu)
    fes = VectorH1(m, order=2, dirichlet="fix"); u, v = fes.TnT(); eps = lambda w: .5*(Grad(w)+Grad(w).trans); sig = lambda w: 2*mu*eps(w)+lam*Trace(eps(w))*Id(3)
    inv = BilinearForm(InnerProduct(sig(u), eps(v))*dx).Assemble().mat.Inverse(fes.FreeDofs(), inverse="sparsecholesky"); f = LinearForm(fes); r = sqrt(x*x+y*y); zone = IfPos(2.3-r, 1, 0)*IfPos(z-3, 1, 0)*IfPos(9-z, 1, 0); P = CF((0, 0, 0))
    for k in range(3): c, s = float(np.cos(2*np.pi*k/3)), float(np.sin(2*np.pi*k/3)); w = zone*IfPos(x*c+y*s, 1, 0)*IfPos(.31**2-(-x*s+y*c)**2, 1, 0); A = Integrate(w*ds(bonus_intorder=8), m); f += (100/A)*w*(c*v[0]+s*v[1])*ds(bonus_intorder=8); P = P+(w/A)*CF((c, s, 0))
    f.Assemble(); gf = GridFunction(fes); gf.vec.data = inv*f.vec; d = Integrate(InnerProduct(P, gf)*ds(bonus_intorder=8), m)/3; rng = np.random.default_rng(0); n = 60000; R, T, H = rng.uniform(2.4, 3.85, n), rng.uniform(0, 2*np.pi, n), rng.uniform(1, 12, n)
    s = np.array(CF(sig(gf))(m(R*np.cos(T), R*np.sin(T), H))).reshape(-1, 3, 3); return 100/d, np.percentile(np.linalg.eigvalsh(s)[:, 2], 99.9)/100
def force(k, shrink):
    b = (4-(3.95-shrink))/2; lo, hi = 0., 700.
    for _ in range(50): F = (lo+hi)/2; lo, hi = (F, hi) if np.interp(F, FORCE, BITE)+F/k < b else (lo, F)
    return lo
if __name__ == "__main__":
    L, bad = [], 0
    for n, lim in (("drawn solid", 35), ("4 wall loops", None), ("8 wall loops", 35)):
        k, s = solve(LAYOUT[n], .05*E0); F = [force(k, q) for q in (.1, .2, .3)]; T = [f*s for f in F]; ok = lim is None or max(T) <= lim; bad += not ok
        L.append(f"{'     ' if lim is None else 'PASS ' if ok else 'FAIL '}| rod in the gear, {n}: bore 0.1 / 0.2 / 0.3 mm smaller | expected {'at most 35 MPa' if lim else 'for comparison'} | measured tension around the bore {' / '.join(f'{t:.0f}' for t in T)} MPa, rib force {' / '.join(f'{f:.0f}' for f in F)} N, the ribs hold {' / '.join(f'{3*f*.3:.0f}' for f in F)} N"); print(L[-1], flush=True)
    p = HERE/"results-rod.txt"; old = [l for l in p.read_text().splitlines() if "rod in the gear, " not in l] if p.exists() else []; p.write_text("\n".join(old+L)+"\n"); sys.exit(bad)
