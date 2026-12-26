# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.3.3", "scipy==1.16.2"]
# ///
"""Air in the engine: usage: uv run sim_air.py FOLDER (about one minute). Writes air.npz with moving dots for the cut shots.

The cut at x = 0 is a flat map (y to the back, z up, millimetres of the kit). For 240 positions of a full turn the calm flow (potential flow) through all open ways is solved: the piston makes room,
the air follows from the mouthpiece or leaves round the end of the slider. Dots ride on this flow. No friction, no compression, no jets."""
import math, os, sys
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sl
from scipy import ndimage
from motion import *

H, Y0, Z0, NY, NZ, NP = .35, -13.3, 52.15, 262, 128, 240          # size of a cell, corner, cells, positions of a turn
Y, Z = Y0 + H * (np.arange(NY) + .5), Z0 + H * (np.arange(NZ) + .5); YY, ZZ = np.meshgrid(Y, Z, indexing="ij")
FPS, DOTS = 30, 1.15                                             # dots per square millimetre
box = lambda y0, y1, z0, z1: (YY > y0) & (YY < y1) & (ZZ > z0) & (ZZ < z1)
FIX = (box(27.9, 90, 72.3, 77.7) | box(27.1, 28.1, 68.2, 81.8) | box(24.2, 27.2, 72, 78)
       | box(15.2, 21.1, 83.3, 87.8) | box(15.2, 18.7, 83.3, 95.5) | box(12.5, 18.7, 92, 95.5)
       | box(15.2, 21.1, 62.2, 66.7) | box(15.2, 18.7, 54.5, 66.7) | box(12.5, 18.7, 54.5, 58))
SINK = box(21, 24.3, 55, 97)                                    # slider bed; the used air leaves it sideways through the exhaust pocket


def solve(a):
    """velocity per radian on the cells for one position"""
    dp, s = piston(a), slider(a); top, low = 92 + dp, 78 + dp; vp = (piston(a + 1e-3) - piston(a - 1e-3)) / 2e-3
    up, down = box(-13, 13, top, 95.5), box(-13, 13, 54.3, low); window = box(21, 24.3, 67 + s, 83 + s); solid = box(21, 24.3, 61.9 + s, 88.1 + s) & ~window
    free = FIX | up | down | window | (SINK & ~solid); lab, n = ndimage.label(free); q = np.zeros(free.shape)
    # the face of the piston gives or takes air
    for zone, z, sign in ((up, top, -1), (down, low, 1)):
        j = np.argmin(np.where(zone.any(0), np.abs(Z - z), 9e9)); q[zone[:, j], j] += sign * vp / H        # + brings air into the cell
    ids = np.full(free.shape, -1); fresh = lab[np.argmin(abs(Y - 40)), np.argmin(abs(Z - 75))]; vy, vz = np.zeros(free.shape), np.zeros(free.shape)
    bed = SINK & ~solid; ok = np.zeros(free.shape, bool)
    for k in range(1, n + 1):
        m = lab == k; need = -q[m].sum()
        if m.sum() < 4: continue
        exits = (m & (YY > Y[-1] - H)) if k == fresh else (m & bed)
        if not exits.any():
            continue                                             # shut in at the end of the stroke
        q[exits] += need / exits.sum(); idx = np.flatnonzero(m); ids[m] = np.arange(len(idx)); rows, cols, val = [], [], []; diag = np.zeros(len(idx))
        for ax in (0, 1):
            A = np.moveaxis(ids, ax, 0)[:-1]; B = np.moveaxis(ids, ax, 0)[1:]; M = (np.moveaxis(m, ax, 0)[:-1] & np.moveaxis(m, ax, 0)[1:]); i, j = A[M], B[M]
            rows += [i, j]; cols += [j, i]; val += [np.ones(len(i))] * 2; np.add.at(diag, i, 1); np.add.at(diag, j, 1)
        L = sp.csr_matrix((np.concatenate(val), (np.concatenate(rows), np.concatenate(cols))), (len(idx),) * 2) - sp.diags(diag); b = -q[m] * H * H; keep = np.arange(1, len(idx)); phi = np.zeros(len(idx)); phi[1:] = sl.spsolve(L[keep][:, keep].tocsc(), b[keep]); P = np.zeros(free.shape); P[m] = phi
        for ax, v in ((0, vy), (1, vz)):
            g = np.diff(P, axis=ax) / H; both = np.take(m, range(m.shape[ax] - 1), ax) & np.take(m, range(1, m.shape[ax]), ax); g = np.where(both, g, 0); pad = [(0, 0), (0, 0)]; pad[ax] = (1, 1); g = np.pad(g, pad); v[m] = ((np.take(g, range(g.shape[ax] - 1), ax) + np.take(g, range(1, g.shape[ax]), ax)) / 2)[m]
        ok |= m
    return vy, vz, free, lab == fresh, ok


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(4); A = 2 * PI * np.arange(NP) / NP; F = [solve(a) for a in A]
    VY, VZ, FREE, FRESH = (np.stack([f[i] for f in F]) for i in range(4))
    down = (A > 0) & (A < PI); w = np.abs(np.gradient(piston(A), A)); print("largest speed, piston = 1:", round(float(np.hypot(VY, VZ).max() / w.max()), 1))
    t0, t1 = S2, S6 + 12; n = round((t1 - t0) * FPS) + 1; cap = 2600
    pos = np.full((cap, 2), np.nan); age = np.zeros(cap); col = np.zeros(cap); keep = np.full((n, cap, 2), np.nan, np.float32); val = np.zeros((n, cap), np.float32); size = np.zeros((n, cap), np.float32); gone = np.full(cap, -1.0); debt = 0.0
    def cell(p): return np.clip(((p[:, 0] - Y0) / H).astype(int), 0, NY - 1), np.clip(((p[:, 1] - Z0) / H).astype(int), 0, NZ - 1)
    def fill(k):
        """start: all open cells full of dots"""
        i, j = np.nonzero(FREE[k]); m = int(len(i) * H * H * DOTS); c = rng.integers(0, len(i), m); return np.c_[Y0 + H * (i[c] + rng.random(m)), Z0 + H * (j[c] + rng.random(m))]
    a = angle(t0); p = fill(int(round(a / (2 * PI) * NP)) % NP); pos[:len(p)] = p; age[:] = 1; sub = 6
    for f in range(n):
        for _ in range(sub if f else 1):
            t = t0 + f / FPS; a1 = angle(t) if f == 0 else angle(t - (1 - (_ + 1) / sub) / FPS); da = a1 - a; k = int(round(a1 / (2 * PI) * NP)) % NP; live = np.isfinite(pos[:, 0]); q = pos[live]
            if len(q):
                i, j = cell(q); v = np.c_[VY[k][i, j], VZ[k][i, j]]; mid = q + v * da / 2; i, j = cell(mid); q2 = q + np.c_[VY[k][i, j], VZ[k][i, j]] * da + rng.normal(0, .035, q.shape) * min(1, abs(da) * 60)
                dp0, dp1 = piston(a), piston(a1); inb = np.abs(q2[:, 0]) < 13; up = inb & (q2[:, 1] > 85 + dp0); lo = inb & ~up
                q2[up, 1] = np.clip(q2[up, 1], 92.25 + dp1, 95.3); q2[lo, 1] = np.clip(q2[lo, 1], 54.5, 77.75 + dp1)
                i, j = cell(q2); bad = ~FREE[k][i, j] & ~inb; q2[bad] = q[bad]; i, j = cell(q2); stuck = ~FREE[k][i, j] & ~inb; q2[inb, 0] = np.clip(q2[inb, 0], -12.8, 13)
                pos[live] = q2; idx = np.flatnonzero(live); pos[idx[stuck]] = np.nan; i, j = cell(q2)
                fresh = FRESH[k][i, j]; side = fresh | (inb & ((q2[:, 1] > 85 + dp1) == (np.sin(a1) > 0))); col[idx] += (side - col[idx]) * min(1, abs(da) * 9)
                s = slider(a1); bed = (q2[:, 0] > 21.2) & ((q2[:, 1] > 88.1 + s) | (q2[:, 1] < 61.9 + s)); start = bed & (gone[idx] < 0); gone[idx[start]] = 0; act = gone[idx] >= 0; gone[idx[act]] += abs(da); dead = gone[idx] > .22; pos[idx[dead]] = np.nan; gone[idx[dead]] = -1
            dv = abs(piston(a1) - piston(a)) * 26; debt += dv * DOTS; m = int(debt); debt -= m; empty = np.flatnonzero(np.isnan(pos[:, 0]))[:m]
            pos[empty] = np.c_[Y[-1] - H * rng.random(len(empty)) * 3, 72.5 + 5.0 * rng.random(len(empty))]; age[empty] = 0; col[empty] = 1; gone[empty] = -1; age += abs(da); a = a1
        keep[f] = pos; val[f] = col; size[f] = np.clip(age / .05, 0, 1) * np.where(gone >= 0, np.clip(1 - gone / .22, 0, 1), 1)
        jump = np.zeros(cap, bool)
    alive = np.isfinite(keep[:, :, 0]).sum(1); print("dots:", alive.min(), "to", alive.max(), "of", cap)
    depth = rng.uniform(.35, 2.3, cap).astype(np.float32); np.savez_compressed(os.path.join(out, "air.npz"), p=keep, v=val.astype(np.float16), s=size.astype(np.float16), x=depth, t0=t0)


if __name__ == "__main__": main()
