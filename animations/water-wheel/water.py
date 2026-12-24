# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "numba==0.62.1"]
# ///
"""Step 2: calculates how the jet hits the wheel. A small particle model of the water (position based fluid) with the real sizes, speeds and gravity.

usage: uv run water.py [DATA] [--frames 330] [--no-weight] [--quick]

The undisturbed jet follows the laws of free fall exactly. From the first contact with a blade on, every particle feels gravity, the pressure of its neighbours, surface tension
and the walls (turning half pipes, CDs, hub, hose, posts, basin). The wheel turns at a fixed 240 rpm. Result: DATA/water.npz with the particles, the push on every blade and the
waves in the basin for each frame of the film (1/750 s). --no-weight leaves out gravity on water that touches the wheel, to see how much its weight adds to the torque."""
import argparse, math, os, sys, time
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bench as B

VOL = 0.5                                                           # mm3 of water per particle
S = VOL ** (1 / 3); H = 2.3 * S; RP = .42 * S                       # spacing, reach of the forces, distance of the particle centre from a wall
DT = 5e-5; Z_IN = 165.0; Z_OUT = 29.5
OMEGA = 240 * 2 * math.pi / 60                                      # rad/s
SETTLE = 6 / 24                                                     # s, a whole number of blade steps, so the first frame has the blades at 0, 60, 120 ... degrees
TENSION, CURVE, VISC, WALL, PUSH = 1.5e6, 7e3, .05, 15.0, .008                                # surface tension (scaled so that a drop swings as fast as real water), smoothing, slowing down along walls (1/s)
POSTS = np.array([(38., 38.), (-38., 38.), (38., -38.), (-38., -38.)])

@njit(cache=True)
def grid(P, n, lo, dims, head, nxt):
    head[:] = -1
    for i in range(n):
        c = 0
        for k in range(3): c = c * dims[k] + min(max(int((P[i, k] - lo[k]) / H), 0), dims[k] - 1)
        nxt[i] = head[c]; head[c] = i

@njit(parallel=True, cache=True)
def neighbours(P, n, lo, dims, head, nxt, NB, NN, reach):
    m = NB.shape[1]
    for i in prange(n):
        a = min(max(int((P[i, 0] - lo[0]) / H), 0), dims[0] - 1); b = min(max(int((P[i, 1] - lo[1]) / H), 0), dims[1] - 1); c = min(max(int((P[i, 2] - lo[2]) / H), 0), dims[2] - 1); q = 0
        for x in range(max(a - 1, 0), min(a + 2, dims[0])):
            for y in range(max(b - 1, 0), min(b + 2, dims[1])):
                for z in range(max(c - 1, 0), min(c + 2, dims[2])):
                    j = head[(x * dims[1] + y) * dims[2] + z]
                    while j >= 0:
                        if j != i and q < m:
                            d = (P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 + (P[i, 2] - P[j, 2]) ** 2
                            if d < reach * reach: NB[i, q] = j; q += 1
                        j = nxt[j]
        NN[i] = q

@njit(cache=True)
def w6(r): return 315 / (64 * math.pi * H ** 9) * (H * H - r * r) ** 3 if r < H else 0.0
@njit(cache=True)
def dspiky(r): return -45 / (math.pi * H ** 6) * (H - r) ** 2 if r < H else 0.0
@njit(cache=True)
def cohesion(r):
    if r >= H: return 0.0
    k = 32 / (math.pi * H ** 9); a = (H - r) ** 3 * r ** 3; return k * a if 2 * r > H else k * (2 * a - H ** 6 / 64)

@njit(parallel=True, cache=True)
def forces(P, V, st, n, NB, NN, A, N, tension, curve):
    """Surface tension after Akinci 2013 as an acceleration: neighbours attract each other and the surface pulls itself flat."""
    for i in prange(n):
        x = y = z = 0.0
        for q in range(NN[i]):
            j = NB[i, q]; dx, dy, dz = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1], P[i, 2] - P[j, 2]; r2 = dx * dx + dy * dy + dz * dz
            if r2 < H * H: k = -945 / (32 * math.pi * H ** 9) * (H * H - r2) ** 2 * VOL * H; x += k * dx; y += k * dy; z += k * dz
        N[i, 0] = x; N[i, 1] = y; N[i, 2] = z
    for i in prange(n):
        ax = ay = az = 0.0
        if st[i] == 1:
            for q in range(NN[i]):
                j = NB[i, q]; dx, dy, dz = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1], P[i, 2] - P[j, 2]; r = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
                if r >= H: continue
                k = -tension * cohesion(r) / r; ax += k * dx - curve * (N[i, 0] - N[j, 0]); ay += k * dy - curve * (N[i, 1] - N[j, 1]); az += k * dz - curve * (N[i, 2] - N[j, 2])
        A[i, 0] = ax; A[i, 1] = ay; A[i, 2] = az

@njit(parallel=True, cache=True)
def resting(P, n, NB, NN, rho0, rest):
    """Water that is already too dense may only expand slowly, otherwise small overlaps would turn into speed. The last entry keeps the real density."""
    for i in prange(n):
        rho = w6(0.0)
        for q in range(NN[i]):
            j = NB[i, q]; rho += w6(math.sqrt((P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 + (P[i, 2] - P[j, 2]) ** 2))
        rest[i] = max(rho0, rho * .996)
    rest[-1] = rho0

@njit(parallel=True, cache=True)
def pressure(X, st, n, NB, NN, lam, D, rest):
    """One pass of the density constraint: only pushes apart, so the water is as good as incompressible."""
    rho0 = rest[-1]
    for i in prange(n):
        rho = w6(0.0); gx = gy = gz = s2 = 0.0
        for q in range(NN[i]):
            j = NB[i, q]; dx, dy, dz = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1], X[i, 2] - X[j, 2]; r = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            if r >= H: continue
            rho += w6(r); g = dspiky(r) / r / rho0; gx += g * dx; gy += g * dy; gz += g * dz; s2 += g * g * r * r
        c = rho / rest[i] - 1; lam[i] = -c / (s2 + gx * gx + gy * gy + gz * gz + .02) if c > 0 else 0.0
    for i in prange(n):
        ax = ay = az = 0.0
        if st[i] == 1:
            for q in range(NN[i]):
                j = NB[i, q]; dx, dy, dz = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1], X[i, 2] - X[j, 2]; r = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
                if r >= H: continue
                k = (lam[i] + (lam[j] if st[j] == 1 else lam[i])) * dspiky(r) / r / rho0; ax += k * dx; ay += k * dy; az += k * dz
        D[i, 0] = ax; D[i, 1] = ay; D[i, 2] = az
    for i in prange(n):
        if st[i] == 1:
            for k in range(3): X[i, k] += min(max(D[i, k], -PUSH), PUSH)

@njit(cache=True)
def walls(X, P, st, n, a, touch, push, spot, collect):
    """Keep the particles out of everything solid. push: sum of the shifts per blade (y, z and moment), spot: where they hit."""
    ci, ro = B.BLADE_IN, B.BLADE_OUT
    for i in range(n):
        if st[i] < 0: continue
        touch[i] = 0; y, z = X[i, 1] - B.AXLE[0], X[i, 2] - B.AXLE[1]; r = math.sqrt(y * y + z * z); x = X[i, 0]
        if r < B.CD_R + 1:                                          # the CDs left and right of the blades, the hub on the axle
            if abs(x) < 13.1:
                if abs(x) > B.HALF - RP: X[i, 0] = math.copysign(B.HALF - RP, x)
            elif abs(x) < 13.7 + RP: X[i, 0] = math.copysign(13.7 + RP, x)
            if r < 10.5 and r > 0: y *= 10.5 / r; z *= 10.5 / r
        hit = -1; y0, z0 = y, z
        if 35 < r < 65 and abs(X[i, 0]) < B.HALF + .1:
            for b in range(B.BLADES):
                th = b * math.pi / 3 + a; c, s = math.cos(th), math.sin(th); u = y * c + z * s - B.BLADE_R; v = -y * s + z * c; q = math.sqrt(u * u + v * v)      # u outward, v ahead
                if q > ro + RP or q < ci - RP: continue
                if v > 0:                                           # beside the curved wall
                    k = (ci - RP) / q if q < (ci + ro) / 2 else (ro + RP) / q; u, v = u * k, v * k
                else:                                               # round edges of the half pipe
                    e = math.copysign((ci + ro) / 2, u); d = math.sqrt((u - e) ** 2 + v * v); R = (ro - ci) / 2 + RP
                    if d >= R: continue
                    u, v = e + (u - e) * R / d, v * R / d
                y, z = (u + B.BLADE_R) * c - v * s, (u + B.BLADE_R) * s + v * c; hit = b; break
        if hit >= 0:
            touch[i] = 1
            if collect: dy, dz = y0 - y, z0 - z; push[hit, 0] += dy; push[hit, 1] += dz; push[hit, 2] += y * dz - z * dy; m = math.sqrt(dy * dy + dz * dz); spot[hit, 0] += m; spot[hit, 1] += m * (y + B.AXLE[0]); spot[hit, 2] += m * (z + B.AXLE[1])
        X[i, 1], X[i, 2] = y + B.AXLE[0], z + B.AXLE[1]
        d = math.sqrt(X[i, 0] ** 2 + (X[i, 1] + 12) ** 2)           # hose
        if d < 5.5 + RP and d > 0: X[i, 0] *= (5.5 + RP) / d; X[i, 1] = -12 + (X[i, 1] + 12) * (5.5 + RP) / d; touch[i] = 2
        for q in range(4):
            dx, dy = X[i, 0] - POSTS[q, 0], X[i, 1] - POSTS[q, 1]; d = math.sqrt(dx * dx + dy * dy)
            if 0 < d < 10 + RP: X[i, 0] = POSTS[q, 0] + dx * (10 + RP) / d; X[i, 1] = POSTS[q, 1] + dy * (10 + RP) / d; touch[i] = 2
        if abs(X[i, 0]) > 48: X[i, 0] = math.copysign(48, X[i, 0]); touch[i] = 2
        if X[i, 1] < -48 or X[i, 1] > 168: X[i, 1] = min(max(X[i, 1], -48), 168); touch[i] = 2

@njit(cache=True)
def wake(P, V, st, n, NB, NN, X, a):
    """The undisturbed jet stays a calculated free fall until it meets a blade or water that no longer falls with it."""
    for i in range(n):
        if st[i] != 0: continue
        y, z = X[i, 1] - B.AXLE[0], X[i, 2] - B.AXLE[1]
        for b in range(B.BLADES):
            th = b * math.pi / 3 + a; c, s = math.cos(th), math.sin(th); u = y * c + z * s - B.BLADE_R; v = -y * s + z * c; q = math.sqrt(u * u + v * v)
            if (v > -1 and B.BLADE_IN - .9 < q < B.BLADE_OUT + .5): st[i] = 1
        if st[i] == 0:
            for q in range(NN[i]):
                j = NB[i, q]
                if st[j] == 1 and (P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 + (P[i, 2] - P[j, 2]) ** 2 < (1.15 * S) ** 2 and (V[i, 0] - V[j, 0]) ** 2 + (V[i, 1] - V[j, 1]) ** 2 + (V[i, 2] - V[j, 2]) ** 2 > 350.0 ** 2: st[i] = 1; break

def run(frames, weight=True, log=print, settle=SETTLE, tension=TENSION):
    cap = int((B.jet_speed(Z_IN) * math.pi * B.jet_radius(Z_IN) ** 2 / VOL) * .5) + 2000; P = np.zeros((cap, 3)); V = np.zeros((cap, 3)); X = np.zeros((cap, 3)); st = np.full(cap, -1, np.int64); off = np.zeros((cap, 2)); ident = np.zeros(cap, np.int64)
    NB = np.zeros((cap, 90), np.int32); NN = np.zeros(cap, np.int64); lam = np.zeros(cap); rest = np.zeros(cap + 1); D = np.zeros((cap, 3)); A = np.zeros((cap, 3)); NV = np.zeros((cap, 3)); touch = np.zeros(cap, np.int64)
    lo = np.array([-50., -50., 25.]); dims = np.array([int(100 / H) + 2, int(220 / H) + 2, int(170 / H) + 2]); head = np.zeros(int(dims.prod()), np.int64); nxt = np.zeros(cap, np.int64)
    # rest density: a regular grid with one particle per VOL
    g = np.stack(np.meshgrid(*[np.arange(-4, 5) * S] * 3, indexing="ij"), -1).reshape(-1, 3); rho0 = 1.06 * sum(w6(float(r)) for r in np.linalg.norm(g, axis=1))
    r_in, v_in = B.jet_radius(Z_IN), B.jet_speed(Z_IN); layer = int(round(math.pi * r_in ** 2 * S / VOL)); dt_layer = layer * VOL / (math.pi * r_in ** 2 * v_in); k = np.arange(layer)
    rr, aa = (r_in - .45 * S) * np.sqrt((k + .5) / layer), k * 2.399963
    n = born = 0; t = 0.0; next_layer = 0.0; out, push_out, spot_out, moment, lands = [], [], [], [], []; push, spot = np.zeros((6, 3)), np.zeros((6, 3)); T0 = time.time(); steps_per_frame = 1 / 750 / DT; saved = count = 0; kin = 1 / (DT * DT) * VOL * 1e-6   # kg mm / s2 = mN
    drag = 1 - math.exp(-WALL * DT)
    while saved < frames:
        a = OMEGA * t
        while next_layer <= t:
            if n + layer > cap:                                     # remove what has gone
                m = np.flatnonzero(st[:n] >= 0); c = len(m)
                for arr in (P, V, st, off, ident, touch): arr[:c] = arr[m]
                st[c:] = -1; n = c
            if n + layer > cap: raise RuntimeError("too many particles")
            late = t - next_layer; s = slice(n, n + layer); turn = born * 1.1; off[s, 0], off[s, 1] = rr * np.cos(aa + turn) / r_in, rr * np.sin(aa + turn) / r_in
            z = Z_IN - v_in * late; P[s] = np.c_[off[s, 0] * B.jet_radius(z), B.JET_Y + off[s, 1] * B.jet_radius(z), np.full(layer, z)]; V[s] = (0, 0, -B.jet_speed(z)); st[s] = 0; ident[s] = np.arange(layer) + born * layer; n += layer; born += 1; next_layer += dt_layer
        if saved < frames and t >= settle + saved / 750 - DT / 2:
            if saved:
                f = push[:, :2] / count * kin; push_out.append(f); moment.append(push[:, 2] / count * kin * 1e-3); spot_out.append(np.where(spot[:, :1] > 0, spot[:, 1:] / np.maximum(spot[:, :1], 1e-12), np.nan))
            push[:] = 0; spot[:] = 0; count = 0; m = st[:n] >= 0; out.append((ident[:n][m].astype(np.int32), P[:n][m].astype(np.float32), st[:n][m].astype(np.int8), V[:n][m].astype(np.float32))); saved += 1
            if saved % 60 == 1: log(f"frame {saved}, {int(m.sum())} particles, {time.time() - T0:.0f} s", flush=True)
        # one step
        grid(P, n, lo, dims, head, nxt); neighbours(P, n, lo, dims, head, nxt, NB, NN, H * 1.05); resting(P, n, NB, NN, rho0, rest); forces(P, V, st, n, NB, NN, A, NV, tension, CURVE)
        dyn = st[:n] == 1; fall = st[:n] == 0
        g = np.full(n, -B.G)
        if not weight: g[(touch[:n] == 1)] = 0
        V[:n][dyn] += (A[:n][dyn] + np.c_[np.zeros(dyn.sum()), np.zeros(dyn.sum()), g[dyn]]) * DT
        X[:n] = P[:n] + V[:n] * DT
        if fall.any():
            z = P[:n][fall, 2]; v = np.sqrt(B.JET_V0 ** 2 + 2 * B.G * (B.NOZZLE_Z - z)); z = z - v * DT - B.G * DT * DT / 2; v = np.sqrt(B.JET_V0 ** 2 + 2 * B.G * (B.NOZZLE_Z - z)); r = B.NOZZLE_D / 2 * np.sqrt(B.JET_V0 / v)
            q = np.flatnonzero(fall); X[q, 0], X[q, 1], X[q, 2] = off[q, 0] * r, B.JET_Y + off[q, 1] * r, z; V[q] = np.c_[np.zeros((len(q), 2)), -v]
        a1 = a + OMEGA * DT; wake(P, V, st, n, NB, NN, X, a1); fall = st[:n] == 0
        walls(X, P, np.where(st[:n] == 1, 1, -1), n, a1, touch, push, spot, True)
        for _ in range(3): pressure(X, st, n, NB, NN, lam, D, rest); walls(X, P, np.where(st[:n] == 1, 1, -1), n, a1, touch, push, spot, True)
        count += 1 if saved else 0; dyn = st[:n] == 1; V[:n][dyn] = (X[:n][dyn] - P[:n][dyn]) / DT
        c = np.flatnonzero(touch[:n] == 1)                          # friction against the turning blades
        if len(c): vw = OMEGA * np.c_[np.zeros(len(c)), -(X[c, 2] - B.AXLE[1]), X[c, 1] - B.AXLE[0]]; V[c] += (vw - V[c]) * drag * .5
        smooth(V, st, n, NB, NN, P); sp = np.linalg.norm(V[:n], axis=1); fast = sp > 4500; V[:n][fast] *= (4500 / sp[fast])[:, None]
        P[:n] = X[:n]; gone = (P[:n, 2] < Z_OUT) & (st[:n] >= 0)
        if gone.any(): lands += [(t, *P[i], V[i, 2]) for i in np.flatnonzero(gone)]; st[:n][gone] = -1
        t += DT
    return out, np.array(push_out), np.array(moment), np.array(spot_out), np.array(lands), dict(settle=settle)

@njit(parallel=True, cache=True)
def _smooth(V, st, n, NB, NN, P, D):
    for i in prange(n):
        D[i, 0] = D[i, 1] = D[i, 2] = 0.0
        if st[i] != 1: continue
        w0 = 0.0
        for q in range(NN[i]):
            j = NB[i, q]
            if st[j] != 1: continue
            r = math.sqrt((P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 + (P[i, 2] - P[j, 2]) ** 2); w = w6(r); w0 += w
            for k in range(3): D[i, k] += w * (V[j, k] - V[i, k])
        if w0 > 0:
            for k in range(3): D[i, k] *= VISC / w0 * min(1.0, w0 / w6(0.0))
    for i in prange(n):
        for k in range(3): V[i, k] += D[i, k]
_D = np.zeros((1, 3))
def smooth(V, st, n, NB, NN, P):
    global _D
    if len(_D) < len(V): _D = np.zeros((len(V), 3))
    _smooth(V, st, n, NB, NN, P, _D)

def basin_waves(lands, frames, settle):
    """Height of the water in the basin: wave equation with damping, every particle that lands pushes the surface down a little. Returns xs, ys, h (frames, nx, ny) in mm."""
    d = 2.0; xs, ys = np.arange(-48.4, 48.5, 2.2), np.arange(-48.4, 168.5, 2.0084); h = np.zeros((len(xs), len(ys))); v = np.zeros_like(h); dt = 1 / 3000; c2 = 330.0 ** 2; out = []; lands = lands[np.argsort(lands[:, 0])]; p = 0; t = 0.0
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    while len(out) < frames:
        if t >= settle + len(out) / 750 - dt / 2: out.append(h.astype(np.float32).copy())
        while p < len(lands) and lands[p, 0] <= t:
            q = p
            while q < len(lands) and lands[q, 0] <= t and q - p < 60: q += 1
            for l in lands[p:q:3]: v += 3 * l[4] * .00025 * VOL * np.exp(-((X - l[1]) ** 2 + (Y - l[2]) ** 2) / (2 * 3.2 ** 2))
            p = q
        e = np.pad(h, 1, mode="edge"); lap = (e[2:, 1:-1] + e[:-2, 1:-1] + e[1:-1, 2:] + e[1:-1, :-2] - 4 * h) / d ** 2; w = np.pad(v, 1, mode="edge"); lv = (w[2:, 1:-1] + w[:-2, 1:-1] + w[1:-1, 2:] + w[1:-1, :-2] - 4 * v)
        v += (c2 * lap - 22 * v) * dt + .012 * lv; v -= v.mean(); h += v * dt; h -= h.mean(); t += dt
    return xs, ys, np.array(out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("data", nargs="?"); ap.add_argument("--frames", type=int, default=330); ap.add_argument("--no-weight", action="store_true"); ap.add_argument("--quick", action="store_true"); a = ap.parse_args()
    d = B.data_folder(a.data); fr = 64 if a.quick else a.frames; out, push, mom, spot, lands, info = run(fr, not a.no_weight); k = len(mom) // 31.25; T = mom.sum(1)
    n = int(31.25 * int(len(T) / 31.25)); print(f"mean torque {T[:n].mean():.2f} mNm, mean downward push {-push[:n, :, 1].sum(1).mean():.1f} mN, over {n} frames")
    if a.no_weight: return
    xs, ys, h = basin_waves(lands, fr, info["settle"]); print(f"waves in the basin: {h.min():.2f} to {h.max():.2f} mm, typical {h.std():.2f}")
    counts = np.array([len(o[0]) for o in out]); np.savez(os.path.join(d, "water.npz"), start=np.r_[0, counts.cumsum()], ident=np.concatenate([o[0] for o in out]), pos=np.concatenate([o[1] for o in out]), state=np.concatenate([o[2] for o in out]), vel=np.concatenate([o[3] for o in out]), push=push, moment=mom, spot=spot, wave_x=xs, wave_y=ys, wave=h, lands=lands.astype(np.float32))
    print(os.path.join(d, "water.npz"))
if __name__ == "__main__": main()
