# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "pillow==11.3.0"]
# ///
"""Simulation A: water (or air) at the end of a tube, rotationally symmetric, with tracers. Lengths in bores D, speeds in the highest jet speed U.
usage: uv run sim_flow.py [OUT]      OUT: folder for the results, default $STEAM_BOAT_DATA or <temp>/steam-boat-data
Writes boat.npz (three pulses, water passes by at the speed of the boat), blow.npz and suck.npz (drinking straw) and a picture of each.

Staggered grid, semi-Lagrangian advection, explicit friction, pressure from one sparse LU. Re 800 keeps the jet smooth (the real peak is about 2500).
Tracers: x along the tube axis (mouth at 0, tube at x < 0), r from the axis, born (step from which the tracer is shown), kind 0 from the basin, 1 from the tube."""
import os, pathlib, sys, tempfile, time
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.ndimage import map_coordinates as mc
from PIL import Image

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("STEAM_BOAT_DATA") or os.path.join(tempfile.gettempdir(), "steam-boat-data")); OUT.mkdir(parents=True, exist_ok=True)
h, X0, nx, nr, Re, dt = .1, -5.0, 500, 100, 800., .1; i0 = round(-X0 / h); a, b = 5, 8      # mouth, inner and outer wall in cells
STROKE = 18.3; T = np.pi * STROKE                                                           # length of the water column that leaves per pulse, period
sol = np.zeros((nx, nr), bool); sol[:i0, a:b] = True; rc = (np.arange(nr) + .5) * h; rf = np.arange(nr + 1) * h
fu = np.ones((nx + 1, nr), bool); fu[:-1] &= ~sol; fu[1:] &= ~sol; fv = np.ones((nx, nr + 1), bool); fv[:, :-1] &= ~sol; fv[:, 1:] &= ~sol; fv[:, 0] = False

def poisson():
    idx = -np.ones((nx, nr), int); I, J = np.nonzero(~sol); idx[I, J] = np.arange(len(I)); n = len(I); R, C, V, diag = [], [], [], np.zeros(n); k = idx[I, J]
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ii, jj = I + di, J + dj; w = np.ones(n) if dj == 0 else rf[J + (dj > 0)] / rc[J]; inside = (ii >= 0) & (ii < nx) & (jj >= 0) & (jj < nr); s = np.zeros(n, bool); s[inside] = sol[ii[inside], jj[inside]]
        nb = inside & ~s; R.append(k[nb]); C.append(idx[ii[nb], jj[nb]]); V.append(w[nb]); diag[k[nb]] -= w[nb]; op = (ii >= nx) | (jj >= nr); diag[k[op]] -= 2 * w[op]     # open side: p = 0 on the face
    return sl.splu(sp.csc_matrix((np.concatenate(V + [diag]), (np.concatenate(R + [np.arange(n)]), np.concatenate(C + [np.arange(n)]))), (n, n)))
LU = poisson(); gu = np.mgrid[0:nx + 1, 0:nr].astype(float); gv = np.mgrid[0:nx, 0:nr + 1].astype(float)
samp = lambda f, x, y, o=1: mc(f, [x, y], order=o, mode="nearest")
lap = lambda f, r: (lambda g: (g[2:, 1:-1] + g[:-2, 1:-1] + g[1:-1, 2:] + g[1:-1, :-2] - 4 * f) / h / h + (g[1:-1, 2:] - g[1:-1, :-2]) / (2 * h) / np.maximum(r, h / 2))(np.pad(f, 1, mode="edge"))

def run(name, jet, Uc, steps, every, px, pr, kind, born):
    """jet(t): speed in the tube, positive is out. Tracers are carried from the step `born` on."""
    u = np.full((nx + 1, nr), Uc); u[~fu] = 0; u[:i0 + 1, :b] = 0; v = np.zeros((nx, nr + 1)); X, Rr, M, t0 = [], [], [], time.time(); px, pr = px.copy(), pr.copy()
    def vel(x, y): return samp(u, x, y - .5), samp(v, x - .5, y)
    def back(x, y): p, q = vel(x, y); p, q = vel(x - p * dt / h / 2, np.abs(y - q * dt / h / 2)); return x - p * dt / h, np.abs(y - q * dt / h)
    def tracer(x, y):
        p, q = vel((x - X0) / h, y / h); far = x < X0; p = np.where(far, np.where(y < .5, jet(t), Uc), p); return p, np.where(far, 0, q)
    A2 = 2 * np.pi * rc * h
    for s in range(steps):
        t = s * dt; Uj = jet(t)
        if s % every == 0: X.append(px.astype(np.float32)); Rr.append(pr.astype(np.float32))
        x, y = back(gu[0], gu[1] + .5); un = samp(u, x, y - .5, 1); x, y = back(gv[0] + .5, gv[1]); vn = samp(v, x - .5, y, 1)
        un += dt / Re * lap(u, rc[None]); vn += dt / Re * (lap(v, rf[None]) - v / np.maximum(rf[None], h / 2) ** 2)
        def walls(): un[~fu] = 0; vn[~fv] = 0; un[0, :a] = Uj; un[0, b:] = Uc
        walls(); div = (un[1:] - un[:-1]) / h + (rf[1:] * vn[:, 1:] - rf[:-1] * vn[:, :-1]) / rc / h; p = np.zeros((nx, nr)); p[~sol] = LU.solve(div[~sol] * h * h) / h
        un[1:-1] -= p[1:] - p[:-1]; un[-1] += 2 * p[-1]; vn[:, 1:-1] -= p[:, 1:] - p[:, :-1]; vn[:, -1] += 2 * p[:, -1]; walls(); u, v = un, vn
        on = born <= s; p, q = tracer(px, pr); p2, q2 = tracer(px + p * dt / 2, np.abs(pr + q * dt / 2)); px = px + on * p2 * dt; pr = np.abs(pr + on * q2 * dt)
        M.append((t / T, Uj, (u[i0, :a] * np.abs(u[i0, :a]) * A2[:a]).sum() / (np.pi / 4), ((u[i0 + 20] - Uc) * np.abs(u[i0 + 20] - Uc) * A2).sum() / (np.pi / 4)))
    M = np.array(M); X, Rr = np.array(X), np.array(Rr); out, inn = M[:, 1] > 0, M[:, 1] < 0
    print(f"{name}: {steps} steps in {time.time() - t0:.0f} s, highest speed {np.abs(u).max():.2f}, momentum flux 2 bores behind the mouth: out {M[out, 3].mean() if out.any() else 0:.3f}, in {M[inn, 3].mean() if inn.any() else 0:.3f}", flush=True)
    np.savez(OUT / f"{name}.npz", x=X, r=Rr, kind=kind.astype(np.int8), born=(born / every).astype(np.float32), dt=every * dt, period=T, uc=Uc)
    rng = np.random.default_rng(5); sg = rng.choice([-1, 1], len(px)); K = 20; rows = []
    for q in np.linspace(.06, .97, 8):
        i = int(q * len(X)); im = np.full((200, 1000, 3), 235, np.uint8); im[100 - 16:100 - 10, :100] = 90; im[100 + 10:100 + 16, :100] = 90; ok = born / every <= i
        for k, c in ((0, (60, 130, 200)), (1, (200, 40, 40))): m = ok & (kind == k); xx = ((X[i][m] + 5) * K).astype(int); yy = (100 + sg[m] * Rr[i][m] * K).astype(int); g = (xx >= 0) & (xx < 999) & (yy >= 0) & (yy < 199); im[yy[g], xx[g]] = c; im[yy[g] + 1, xx[g]] = c
        rows.append(im)
    Image.fromarray(np.vstack([np.hstack(rows[i:i + 2]) for i in range(0, 8, 2)])).save(OUT / f"{name}.png")

rng = np.random.default_rng(1)
def ball(n, R, step): c = rng.uniform(-1, 1, n); d = R * rng.random(n) ** .5; x, r = d * c, d * np.sqrt(1 - c * c); bad = (x < .15) & (r < .95); x[bad] = rng.uniform(.2, 2, bad.sum()); return x, r, np.zeros(n), np.full(n, float(step))
def column(n, L, step): return rng.uniform(-L, -.1, n), .47 * rng.random(n) ** .6, np.ones(n), np.full(n, float(step))
def basin(n, lo, hi, R): x, r = rng.uniform(lo, hi, n), R * rng.random(n) ** .6; bad = (x < .1) & (r < .95); r[bad] = rng.uniform(.95, R, bad.sum()); return x, r, np.zeros(n), np.zeros(n)
pack = lambda *g: [np.concatenate(q) for q in zip(*g)]
CY = round(T / dt)
which = sys.argv[2:] or ["boat", "blow", "suck"]
if "boat" in which: run("boat", lambda t: np.sin(2 * np.pi * t / T), .10, round(3.02 * CY), 2, *pack(basin(3600, -24, 44, 6), *[column(1400, STROKE + .6, k * CY) for k in range(3)], *[ball(1100, 3.6, (k + .40) * CY) for k in range(3)]))
ease = lambda t, a: min(t / a, 1) ** 2 * (3 - 2 * min(t / a, 1))
if "blow" in which: run("blow", lambda t: ease(t, 6), 0., 1500, 2, *pack(column(5200, 150, 0), basin(700, -4, 30, 6)))
if "suck" in which: run("suck", lambda t: -ease(t, 6), 0., 1300, 2, *pack(ball(2600, 6, 0), basin(900, -5, 16, 9)))
