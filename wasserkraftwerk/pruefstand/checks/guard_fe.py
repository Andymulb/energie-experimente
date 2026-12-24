"""splash guard under a hand: finite elements (second-order tetrahedra, NGSolve) on the exact STEP shape of the basin. PLA E 2400 MPa, nu 0.36.
The upper half of one side wall with guard, bearing and generator frame, held at the cuts z 60 and x +-20. SUNLU gives 46 MPa for PLA+ without a direction, other PLA filaments break at 31 to 38 MPa across the layers.
The sharp inside corner between guard and bearing (y 73) gives a peak that grows with every finer mesh, so the tension 0.9 mm beside it counts.
usage: guard_fe.py [Becken.step ...]      (default: the basin of this design; needs ngsolve and numpy)"""
import sys, pathlib, time, numpy as np
from netgen.occ import OCCGeometry, Box, Pnt
from ngsolve import *
E, nu = 2400., .36; lam, mu = E*nu/(1+nu)/(1-2*nu), E/2/(1+nu)
def model(step, side):
    s = OCCGeometry(str(step)).shape; lo, hi = ((20, -60, 60), (60, 180, 140)) if side > 0 else ((-60, -60, 60), (-20, 180, 140)); s = s*Box(Pnt(*lo), Pnt(*hi))
    x0 = max(abs(v.p.x) for v in s.vertices if abs(v.p.y-20) < 40 and v.p.z > 95 and 49 < abs(v.p.x) < 53.5)      # outer face of the guard
    for f in s.faces: c = f.center; f.name = 'fix' if abs(c.z-60) < 1e-3 or abs(c.x-side*20) < 1e-3 else 'free'
    for q in (*s.vertices, *s.edges):
        c = q.p if hasattr(q, 'p') else q.center
        if (c.x-side*x0)**2+(c.y-73)**2+(c.z-113)**2 < 25: q.maxh = .35
    t = time.time(); m = Mesh(OCCGeometry(s).GenerateMesh(maxh=3.2, grading=.4)); fes = VectorH1(m, order=2, dirichlet='fix'); u, v = fes.TnT(); eps = lambda w: .5*(Grad(w)+Grad(w).trans); sig = lambda w: 2*mu*eps(w)+lam*Trace(eps(w))*Id(3)
    a = BilinearForm(InnerProduct(sig(u), eps(v))*dx).Assemble(); inv = a.mat.Inverse(fes.FreeDofs(), inverse='sparsecholesky'); print(f'{pathlib.Path(step).parent.parent.name}, {"right" if side > 0 else "left"} side: guard {x0-48.4:.1f} mm thick, {m.ne} tetrahedra, {fes.ndof} unknowns, {time.time()-t:.0f} s', flush=True); return m, fes, inv, sig, x0
def load(M, side, what, w, F):
    m, fes, inv, sig, x0 = M; v = fes.TestFunction(); A = Integrate(w*ds('free', bonus_intorder=6), m); f = LinearForm(fes); f += (w/A*F*side)*v[0]*ds('free', bonus_intorder=6); f.Assemble(); g = GridFunction(fes); g.vec.data = inv*f.vec
    d = np.abs(np.array(g[0](m(np.full(15, side*(x0-.8)), np.linspace(-4, 46, 15), np.full(15, 131.)))).ravel()).max(); rng = np.random.default_rng(0); n = 120000
    P = np.column_stack([side*rng.uniform(48.42, x0-.02, n), rng.uniform(60, 75.5, n), rng.uniform(96, 122, n)]); mp = m(P[:, 0], P[:, 1], P[:, 2]); k = mp['nr'] >= 0; P = P[k]; s = np.array(CF(sig(g))(mp[k])).reshape(-1, 3, 3); s1 = np.linalg.eigvalsh(s)[:, 2]
    q = (np.hypot(abs(P[:, 0])-x0, P[:, 1]-73) > .9) & (np.sqrt((abs(P[:, 0])-48.4)**2+(P[:, 1]-73.4)**2+(P[:, 2]-114.6)**2) > .9); t, z = np.percentile(s1[q], 99.9), np.percentile(s[q][:, 2, 2], 99.9)
    print(f'   {what}: bends {d:.1f} mm, tension {t:.0f} MPa (across the layers {z:.0f}), in the corner itself {s1.max():.0f}', flush=True); return d, t
if __name__ == '__main__':
    F = [pathlib.Path(a) for a in sys.argv[1:]] or [pathlib.Path(__file__).resolve().parent.parent/'step'/'Becken.step']; bad = 0
    for step in F:
        for side in (1, -1):
            M = model(step, side); x0 = M[-1]; spot = lambda y0, z0: IfPos(16-((x-side*(x0-1.2))**2+(y-y0)**2+(z-z0)**2), 1, 0); palm = IfPos(y, 1, 0)*IfPos(60-y, 1, 0)*IfPos(z-112, 1, 0)*IfPos(side*x-(x0-.02), 1, 0)
            r = [load(M, side, *q) for q in (('10 N outwards at y 20', spot(20, 134), 10.), ('10 N outwards at y 50', spot(50, 132), 10.), ('10 N inwards at y 50', spot(50, 132), -10.), ('30 N with the flat hand inwards', palm, -30.))]; bad += max(q[0] for q in r[:3]) > 2.5 or max(q[1] for q in r[:3]) > 12
    print('expected: 10 N at the edge bends the guard by at most 2.5 mm with at most 12 MPa. failed:', bad); sys.exit(int(bad > 0))
