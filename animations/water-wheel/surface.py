# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "numba==0.62.1", "scipy==1.16.2", "scikit-image==0.25.2"]
# ///
"""Step 3: puts one smooth skin around the water particles of every frame, so that the film shows water and not balls.

usage: uv run surface.py [DATA] [--cell 0.75] [--frames 0-329]

Reads DATA/water.npz, writes DATA/skin_v.npy (all vertices in mm, one after the other), skin_f.npy (triangles, numbers count from the first vertex of the frame), skin_vs.npy and skin_fs.npy (where
each frame begins). The undisturbed jet is drawn with its calculated diameter d(z) = 8 mm sqrt(v0 / v) and ripples of a tenth of a millimetre that travel down with the water."""
import argparse, math, os, sys, time
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bench as B
VOL, REACH, R_MIN = .5, 2.3, .62                                           # mm3 per particle (as in water.py), mm: how far a particle is felt, radius of a lonely particle

@njit(cache=True)
def splat(P, lo, h, W, X, reach):
    nx, ny, nz = W.shape
    for i in range(len(P)):
        a = [int(math.ceil((P[i, k] - reach - lo[k]) / h)) for k in range(3)]; b = [int(math.floor((P[i, k] + reach - lo[k]) / h)) for k in range(3)]
        for x in range(max(a[0], 0), min(b[0] + 1, nx)):
            dx = lo[0] + x * h - P[i, 0]
            for y in range(max(a[1], 0), min(b[1] + 1, ny)):
                dy = lo[1] + y * h - P[i, 1]
                for z in range(max(a[2], 0), min(b[2] + 1, nz)):
                    dz = lo[2] + z * h - P[i, 2]; q = (dx * dx + dy * dy + dz * dz) / (reach * reach)
                    if q >= 1: continue
                    w = (1 - q) ** 3; W[x, y, z] += w; X[x, y, z, 0] += w * dx; X[x, y, z, 1] += w * dy; X[x, y, z, 2] += w * dz

def ripple(ang, z, t):
    """Small waves on the jet. They depend on the moment when the water left the nozzle, so they fall with it and grow a little on the way."""
    v = np.sqrt(B.JET_V0 ** 2 + 2 * B.G * np.maximum(B.NOZZLE_Z - z, 0)); born = (t - (v - B.JET_V0) / B.G) * 1000; k = np.clip((B.NOZZLE_Z - z) / 120, 0, 1)
    return k * (.10 * np.sin(born * 1.05) + .08 * np.sin(born * .62 + 1.3 + 2 * ang) + .06 * np.sin(born * 1.73 + .4 - ang) + .05 * np.sin(born * .29 + 3 * ang))

def skin(P, st, t, h):
    lo = np.floor(np.minimum(P.min(0), (-6, 30, 40)) - 3); lo[2] = max(lo[2], 28.0); hi = np.maximum(P.max(0) + 3, (6, 46, B.NOZZLE_Z + 3)); n = np.ceil((hi - lo) / h).astype(int) + 1
    # where the whole cross section still falls freely the calculated shape stands for the particles
    j = P[st == 0]; full = lambda z: np.pi * B.jet_radius(z) ** 2 * 2.6 / VOL; whole = lambda z: z > 163 or ((j[:, 2] > z - 1.3) & (j[:, 2] < z + 1.3)).sum() > .6 * full(z)
    zs = lo[2] + np.arange(n[2]) * h; on = np.array([whole(z) for z in zs]); inside = np.array([on[max(i - 3, 0):i + 4].all() for i in range(len(zs))]); P = P[~((st == 0) & inside[np.clip(np.round((P[:, 2] - lo[2]) / h).astype(int), 0, len(zs) - 1)])]
    zt = int((168 - lo[2]) / h); nz = n[2]; W = np.zeros((n[0], n[1], zt), np.float32); X = np.zeros((*W.shape, 3), np.float32); splat(P.astype(np.float64), lo, h, W, X, REACH)
    with np.errstate(divide="ignore", invalid="ignore"): d = np.sqrt((X ** 2).sum(-1)) / W
    phi = np.where(W > 0, d - R_MIN, REACH - R_MIN); phi = np.where(W > 0, phi, 1.2).clip(-1.2, 1.2); phi = gaussian_filter(phi, .55, mode="nearest")
    F = np.full(tuple(n), 1.2, np.float32); F[:, :, :zt] = phi
    x, y = np.arange(n[0]) * h + lo[0], np.arange(n[1]) * h + lo[1]; a = slice(int((-7 - lo[0]) / h), int((7 - lo[0]) / h)); b = slice(int((31 - lo[1]) / h), int((45 - lo[1]) / h)); XX, YY, ZZ = np.meshgrid(x[a], y[b], zs, indexing="ij")
    r = np.hypot(XX, YY - B.JET_Y); jet = r - (np.array([B.jet_radius(z) for z in zs])[None, None] + ripple(np.arctan2(YY - B.JET_Y, XX), ZZ, t)); far = np.full(nz, 9.0); k = np.arange(nz)
    if on.any(): on[zs > B.NOZZLE_Z + 1.2] = False; edge = np.array([np.abs(k[~on] - i).min() if on[i] else -np.abs(k[on] - i).min() + 1 for i in k]) * h; far = -(edge - .5 * h)
    F[a, b] = np.minimum(F[a, b], np.maximum(jet, far[None, None]).clip(-1.2, 1.2))
    v, f, _, _ = marching_cubes(np.pad(F, 1, constant_values=1.2), 0.0); v = (v - 1) * h + lo; return v.astype(np.float32), f[:, ::-1].astype(np.int32)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("data", nargs="?"); ap.add_argument("--cell", type=float, default=.75); ap.add_argument("--frames"); a = ap.parse_args()
    d = B.data_folder(a.data); w = np.load(os.path.join(d, "water.npz")); pos, st, start = w["pos"], w["state"], w["start"]; n = len(start) - 1; r = range(n); t0 = time.time()
    if a.frames: p, q = map(int, a.frames.split("-")); r = range(p, min(q + 1, n))
    V, F = [], []
    for i in r:
        s = slice(start[i], start[i + 1]); v, f = skin(pos[s], st[s], i / 750, a.cell); V.append(v); F.append(f)
        if len(V) % 50 == 1: print(f"frame {i}: {len(v)} vertices, {len(f)} triangles, {time.time() - t0:.0f} s", flush=True)
    for n, x in dict(v=np.concatenate(V), f=np.concatenate(F), vs=np.r_[0, np.cumsum([len(x) for x in V])], fs=np.r_[0, np.cumsum([len(x) for x in F])]).items(): np.save(os.path.join(d, f"skin_{n}.npy"), x)
    print(f"{len(V)} frames, {sum(len(x) for x in F) / len(F):.0f} triangles each, {time.time() - t0:.0f} s")
if __name__ == "__main__": main()
