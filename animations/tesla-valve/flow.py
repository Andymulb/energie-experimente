# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "numba==0.62.1", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "networkx==3.5", "rtree==1.4.1"]
# ///
"""Everything that is calculated before the film "tesla-valve" can be rendered. The geometry always comes from the STL file of the kit.

usage: uv run flow.py CASE [--data DIR]      CASE: hard, easy, creep, shapes, check (in this order, "all" does everything one after the other)

hard, easy   fast water in two loops of an endless channel, 3D lattice Boltzmann, with tracers that swim along inside the solver
creep        creeping water both ways, steady, and lines along the flow
shapes       outline of the channel for the water behind the closed window, level of the water over time (from teslaventil/checks/valve.py)
check        compares the results with the limits in storyboard.md, exit code 1 if one is missed

DIR is $ANIM_DATA or "anim-tesla-valve" in the temporary folder. All positions are in mm of the STL file."""
import argparse, contextlib, io, os, pathlib, runpy, sys, tempfile, time
import numpy as np, shapely, trimesh
from shapely.geometry import Polygon
from numba import njit
KIT = pathlib.Path(__file__).resolve().parents[2]/"teslaventil"; STL = KIT/"stl/Teslaventil.stl"
W, Y0, X0 = 3.0, -14.0, 7.8; PER = 2*5*W*3/np.sqrt(10)            # channel width, start of the tile, half its width, length of two loops
FPS, SLOW, MEAN = 30, 40, dict(hard=.294, easy=.527)              # slow motion of the film, mean speed in the channel in m/s (valve.py, mean of both loss sets)
C = np.array([(0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(1,1,0),(-1,-1,0),(1,-1,0),(-1,1,0),(1,0,1),(-1,0,-1),(1,0,-1),(-1,0,1),(0,1,1),(0,-1,-1),(0,1,-1),(0,-1,1)], np.int64)
WT = np.array([1/3]+[1/18]*6+[1/36]*12); OP = np.array([0,2,1,4,3,6,5,8,7,10,9,12,11,14,13,16,15,18,17]); CX, CY, CZ = C.T.copy()


def solid(m, z):
    """Plastic in the plane z as a polygon."""
    U = Polygon()
    for l in m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete: U = U.symmetric_difference(Polygon(l[:, :2]).buffer(0))
    return U


class Tile:
    """Grid over two loops with n cells across the channel. Solid where the cell centre lies in plastic. Periodic in y."""
    def __init__(self, n):
        m = trimesh.load(STL); m.merge_vertices(); NY = round(PER/W*n); h = self.h = PER/NY; NX, NZ = round(2*X0/h), int(np.ceil(3.4/h))+2
        self.x, self.y, self.z = (np.arange(NX)+.5)*h-X0, (np.arange(NY)+.5)*h+Y0, 1+(np.arange(NZ)-.5)*h; X, Y = np.meshgrid(self.x, self.y); S = self.S = np.ones((NZ, NY, NX), bool)
        for k in range(1, NZ-1):
            if self.z[k] < 4.4: S[k] = shapely.contains_xy(solid(m, self.z[k]), X.ravel(), Y.ravel()).reshape(X.shape)
        S[:, :, 0] = S[:, :, -1] = True; self.cells = np.argwhere(~S).astype(np.int64); self.N = len(self.cells); self.idx = -np.ones(S.shape, np.int64); self.idx[~S] = np.arange(self.N); self.nb = np.empty((self.N, 19), np.int64)
        for q in range(19): p = self.cells+np.array([CZ[q], CY[q], CX[q]]); p[:, 1] %= NY; self.nb[:, q] = self.idx[p[:, 0], p[:, 1], p[:, 2]]
    def mm(self, p): return np.stack([(p[..., 0]+.5)*self.h-X0, (p[..., 1]+.5)*self.h+Y0, 1+(p[..., 2]-.5)*self.h], -1).astype(np.float32)
    def field(self, a): F = np.zeros(self.S.shape+a.shape[1:], np.float32); F[~self.S] = a; return F


@njit(fastmath=True)
def speed(a, b, c, idx, u):
    """Speed at one point between the cells, zero inside the plastic."""
    fx, fy, fz = np.floor(a), np.floor(b), np.floor(c); vx = vy = vz = 0.
    for dx in range(2):
        for dy in range(2):
            for dz in range(2):
                i = idx[int(fz)+dz, (int(fy)+dy) % idx.shape[1], int(fx)+dx]
                if i >= 0: w = (1-abs(a-fx-dx))*(1-abs(b-fy-dy))*(1-abs(c-fz-dz)); vx += w*u[i, 0]; vy += w*u[i, 1]; vz += w*u[i, 2]
    return vx, vy, vz


@njit(fastmath=True)
def run(f, nb, idx, steps, g, nu, warm, P, every, out, outv, acc, flux):
    """D3Q19, regularised collision, Smagorinsky Cs 0.1, bounce-back walls, drive g along y (Guo). Tracers P move with the midpoint rule after `warm` steps."""
    N = nb.shape[0]; f2 = f.copy(); u = np.zeros((N, 3)); tau0 = 3*nu+.5; fe, F = np.empty(19), np.empty(19); fr = 0
    for t in range(steps):
        fl = 0.
        for i in range(N):
            r = a = b = e = 0.
            for q in range(19): v = f[i, q]; r += v; a += CX[q]*v; b += CY[q]*v; e += CZ[q]*v
            a /= r; b = (b+.5*g)/r; e /= r; u[i, 0], u[i, 1], u[i, 2] = a, b, e; fl += b; uu = 1.5*(a*a+b*b+e*e); xx = yy = zz = xy = xz = yz = 0.
            for q in range(19):
                X, Y, Z = CX[q], CY[q], CZ[q]; cu = 3*(X*a+Y*b+Z*e); fe[q] = WT[q]*r*(1+cu+.5*cu*cu-uu); F[q] = WT[q]*3*((Y-b)+cu*Y)*g; d = f[i, q]-fe[q]+.5*F[q]
                xx += X*X*d; yy += Y*Y*d; zz += Z*Z*d; xy += X*Y*d; xz += X*Z*d; yz += Y*Z*d
            Q = np.sqrt(xx*xx+yy*yy+zz*zz+2*(xy*xy+xz*xz+yz*yz)); om = 1-1/(.5*(tau0+np.sqrt(tau0*tau0+18*1.4142*.01*Q/r))); tr = (xx+yy+zz)/3
            for q in range(19):
                X, Y, Z = CX[q], CY[q], CZ[q]; o = fe[q]+om*WT[q]*4.5*(X*X*xx+Y*Y*yy+Z*Z*zz+2*(X*Y*xy+X*Z*xz+Y*Z*yz)-tr)+.5*F[q]; j = nb[i, q]
                if j < 0: f2[i, OP[q]] = o
                else: f2[j, q] = o
            if t >= warm: acc[i, 0] += a; acc[i, 1] += b; acc[i, 2] += e
        f, f2 = f2, f; flux[t] = fl
        if t >= warm:
            save = (t-warm) % every == 0 and fr < out.shape[0]
            for p in range(P.shape[0]):
                a, b, c = P[p]; vx, vy, vz = speed(a, b, c, idx, u); vx, vy, vz = speed(a+.5*vx, b+.5*vy, c+.5*vz, idx, u); P[p, 0] += vx; P[p, 1] += vy; P[p, 2] += vz
                if save: out[fr, p, 0], out[fr, p, 1], out[fr, p, 2] = P[p]; outv[fr, p] = np.sqrt(vx*vx+vy*vy+vz*vz)
            if save: fr += 1
    return u


def share(T, U, y):
    """Part of the water that takes the loop at height y (mm). The two ways lie on both sides of the island."""
    j = int((y-Y0)/T.h); row = U[:, j, :, 1].sum(0); I = T.S[len(T.z)//2, j]; edge = np.flatnonzero(np.diff(I.astype(int))); mid = (edge[1]+edge[2])//2; a, b = row[:mid].sum(), row[mid:].sum(); outer = b if y < 0 else a; return outer/(a+b)


def fast(name, frames, warm=12000, n=18, tracers=1200):
    T = Tile(n); g, nu = (1e-5 if name == "hard" else -1e-5), 4.3e-4; every = dict(hard=73, easy=78)[name]; steps = warm+every*frames; t0 = time.time(); rng = np.random.default_rng(1)
    P = T.cells[rng.permutation(T.N)[:tracers], ::-1]+rng.random((tracers, 3))-.5; out, outv, acc, flux = np.zeros((frames, tracers, 3), np.float32), np.zeros((frames, tracers), np.float32), np.zeros((T.N, 3)), np.zeros(steps)
    run(np.tile(WT, (T.N, 1)), T.nb, T.idx, steps, g, nu, warm, P, every, out, outv, acc, flux); U = T.field(acc/(steps-warm)); area = 9.2/T.h**2; ub = abs(flux[warm:].mean())/len(T.y)/area; dt = ub*T.h/1000/MEAN[name]
    K = abs(g)*len(T.y)/2/(.5*ub*ub); s = [share(T, U, y) for y in (-4.7, 9.53)]
    print(f"{name}: {T.N} cells, {steps} steps, {time.time()-t0:.0f} s | mean speed {ub:.4f}, Re {ub*3.16/T.h/nu:.0f}, K per loop {K:.2f}, share in the loop {s[0]:.2f} {s[1]:.2f} | one step is {dt:.2e} s, slow motion {1/FPS/(every*dt):.1f}")
    np.savez(DATA/f"{name}.npz", pos=T.mm(out), v=(outv/ub*MEAN[name]).astype(np.float32), U=U/ub, S=T.S, x=T.x, y=T.y, z=T.z, ub=ub, K=K, share=s, flux=flux[::100]/len(T.y)/area, slow=1/FPS/(every*dt))


@njit
def line(p, idx, u, step, n, sgn):
    out = np.empty((n, 3)); a, b, c = p
    for i in range(n):
        out[i, 0], out[i, 1], out[i, 2] = a, b, c; k = sgn*step
        x1, y1, z1 = speed(a, b, c, idx, u); x2, y2, z2 = speed(a+.5*k*x1, b+.5*k*y1, c+.5*k*z1, idx, u); a += k*x2; b += k*y2; c += k*z2
    return out


def creep(n=12, steps=8000):
    """Steady creeping flow both ways. Lines: through points spread evenly over the water that passes the middle of the tile, in steps of equal time."""
    T = Tile(n); R = {}
    for name, g in (("hard", 1e-6), ("easy", -1e-6)):
        P = np.zeros((0, 3)); acc = np.zeros((T.N, 3)); flux = np.zeros(steps); u = run(np.tile(WT, (T.N, 1)), T.nb, T.idx, steps, g, .15, steps-1, P, 1, np.zeros((1, 0, 3), np.float32), np.zeros((1, 0), np.float32), acc, flux)
        R[name] = (u, flux[-1]/len(T.y)/(9.2/T.h**2)); print(f"creeping {name}: mean speed {flux[-1]/len(T.y)/(9.2/T.h**2):.6e}, share in the loop {share(T, T.field(u), -4.7):.3f} {share(T, T.field(u), 9.53):.3f}")
    u, ub = R["hard"]; diff = np.abs(R["hard"][0]+R["easy"][0]).max()/np.abs(u).max(); print(f"largest difference between the hard and the turned easy field: {100*diff:.3f} %")
    # start points: cross section y = -11.5 (one single leg), middle layers, equal water between neighbours
    j = int((-11.5-Y0)/T.h); k = [i for i in range(len(T.z)) if 1.9 < T.z[i] < 2.9]; F = T.field(u)[k][:, j, :, 1].mean(0); cum = np.cumsum(F)/F.sum(); q = (np.arange(15)+.5)/15; xs = np.interp(q, cum, np.arange(len(F))+.5)-0; lines = []
    dt = .02; M = 6000                                             # time in units of "mm at the mean speed": after dt a mean drop has moved dt mm
    for x in xs:
        p = np.array([x, j, (2.35-1)/T.h+.5]); a = line(p, T.idx, u/ub, dt/T.h, M, -1.); b = line(p, T.idx, u/ub, dt/T.h, M, 1.); lines.append(np.vstack([a[::-1], b[1:]]))
    np.savez(DATA/"creep.npz", lines=T.mm(np.array(lines)), dt=dt, U=T.field(u/ub), share=[share(T, T.field(R[n][0]), y) for n in ("hard", "easy") for y in (-4.7, 9.53)], flow=[R["hard"][1], R["easy"][1]], S=T.S, x=T.x, y=T.y, z=T.z)


def prism(poly, z0, z1):
    """Upright walls over a polygon with holes, as (vertices, triangles)."""
    parts = [np.array(t.exterior.coords)[:3] for g in getattr(poly, "geoms", [poly]) for t in shapely.constrained_delaunay_triangles(g).geoms]; V, F = np.unique(np.round(np.vstack(parts), 6), axis=0, return_inverse=True); F = F.reshape(-1, 3)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; neg = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]) < 0; F[neg] = F[neg][:, ::-1]
    E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]).tolist(); has = {tuple(e) for e in E}; rim = np.array([e for e in E if (e[1], e[0]) not in has]); n = len(V)
    return np.vstack([np.c_[V, np.full(n, z0)], np.c_[V, np.full(n, z1)]]), np.vstack([F[:, ::-1], F+n, np.c_[rim[:, 0], rim[:, 1], rim[:, 1]+n], np.c_[rim[:, 0], rim[:, 1]+n, rim[:, 0]+n]])


def shapes():
    m = trimesh.load(STL); m.merge_vertices(); hollow = shapely.box(-14, -76.6, 14, 76.6).difference(solid(m, 2.2)); hollow = max(getattr(hollow, "geoms", [hollow]), key=lambda p: p.area).buffer(-.04)
    d = {"islands": len(hollow.interiors)}; d["v"], d["f"] = prism(hollow, 1.08, 3.38)
    s = solid(m, .2); s = shapely.union_all([Polygon(g.exterior) for g in getattr(s, "geoms", [s])]).difference(s); s = shapely.MultiPolygon([g for g in getattr(s, "geoms", [s]) if g.area > .05]); d["ink_v"], d["ink_f"] = prism(s, .22, .36); print(f"engraving: {len(s.geoms)} pieces, y {s.bounds[1]:.1f} to {s.bounds[3]:.1f}")
    # level over time, with the numbers of the kit itself
    with contextlib.redirect_stdout(io.StringIO()): argv, sys.argv = sys.argv, ["valve.py", str(STL)]; k = runpy.run_path(str(KIT/"checks/valve.py")); sys.argv = argv
    A, dh = k["channel"]()
    for name, col in (("LEICHT", 1), ("SCHWER", 2)):
        y, V, first = k["cups"][name]; tr = []
        for ls in "AB":                                            # time needed for each slice of water, from the brim down
            L = k["LOSS"][ls]; q = np.array([k["flow"](v, L[0], L[col], A, dh)[0]*1e9 for v in y]); tr.append((V*k["STEP"]/q, q))
        sec = (tr[0][0]+tr[1][0])/2; yy, t, q = [], [0.], []
        for i in range(len(y)-1, first-1, -1): yy.append(y[i]+k["STEP"]/2); q.append((tr[0][1][i]+tr[1][1][i])/2); t.append(t[-1]+sec[i])
        yy.append(y[first]-k["STEP"]/2); q.append(q[-1]); t = np.array(t); yy = np.array(yy); line_t = np.interp(-(y[y < k["LINE"]][-1]+k["STEP"]/2), -yy, t); d[name+"_level"] = np.c_[t-line_t, yy, q]        # seconds after the line, level in mm, flow in mm3/s
        print(f"{name} on top: line at {k['LINE']:.2f}, empty after {t[-1]-line_t:.2f} s, flow at the line {np.interp(line_t, t, q)/1000:.2f} ml/s")
    np.savez(DATA/"shapes.npz", **d)


def check():
    bad = 0
    def ok(text, value, lo, hi): nonlocal bad; good = lo <= value <= hi; bad += not good; print(f"{'ok  ' if good else 'FAIL'} {text}: {value:.3f} (wanted {lo} to {hi})")
    h, e, c, s = [np.load(DATA/f"{n}.npz") for n in ("hard", "easy", "creep", "shapes")]
    for x in h["share"]: ok("hard, share in the loop", x, .70, .80)
    for x in e["share"]: ok("easy, share in the loop", x, 0, .08)
    for x in c["share"]: ok("creeping, share in the loop", x, .31, .35)
    ok("flow easy / hard", e["ub"]/h["ub"], 1.5, 2.0); ok("creeping flow easy / hard", -c["flow"][1]/c["flow"][0], .99, 1.01); ok("slow motion hard", h["slow"], 39, 41); ok("slow motion easy", e["slow"], 39, 41); ok("islands in the outline", s["islands"], 10, 10)
    for n, d in (("hard", h), ("easy", e)):
        p = d["pos"]; H = d["x"][1]-d["x"][0]; q = np.stack([(p[..., 0]+X0)/H-.5, ((p[..., 1]-Y0)/H-.5), (p[..., 2]-1)/H+.5], -1); from scipy.ndimage import distance_transform_edt; D = np.pad(distance_transform_edt(d["S"]), 0); i = np.round(q).astype(int)
        depth = D[np.clip(i[..., 2], 0, D.shape[0]-1), i[..., 1] % D.shape[1], np.clip(i[..., 0], 0, D.shape[2]-1)]; ok(f"{n}, share of tracer places deeper than one cell in plastic", float((depth > 1).mean()), 0, .001)
        # counted with the tracers themselves: crossings of the middle of the islands
        cnt = np.zeros(2)
        for y0, sg in ((-4.7, 1), (9.53, -1)): t = np.floor((p[..., 1]-y0)/PER); dn = np.diff(t, axis=0); L = p[:-1, :, 0]*sg > 2.6; cnt += (dn*L).sum(), (dn*~L).sum()
        ok(f"{n}, share of the tracers through the loop", cnt[0]/cnt.sum(), *((.68, .82) if n == "hard" else (-.01, .1))); ok(f"{n}, fastest tracer in m/s", float(d["v"].max()), .3, 1.6)
    for n, t in (("LEICHT", 4.24), ("SCHWER", 7.67)): ok(f"{n} on top, cup empty after s", s[n+"_level"][-1, 0], t-.03, t+.03)
    return bad


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("case", choices=["hard", "easy", "creep", "shapes", "check", "all"]); ap.add_argument("--data")
a = ap.parse_args(); DATA = pathlib.Path(a.data or os.environ.get("ANIM_DATA") or os.path.join(tempfile.gettempdir(), "anim-tesla-valve")); DATA.mkdir(parents=True, exist_ok=True)
if a.case in ("hard", "all"): fast("hard", 780)                    # S4 and S5 in one take, the start again in S6
if a.case in ("easy", "all"): fast("easy", 345)                    # S2 and S3 in one take
if a.case in ("creep", "all"): creep()
if a.case in ("shapes", "all"): shapes()
if a.case in ("check", "all"): sys.exit(1 if check() else 0)
