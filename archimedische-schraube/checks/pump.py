"""Static water model on the real screw mesh.
The STL stands upright (screw axis = z, x = y = 0 on the axis). It is rasterised to voxels, tilted by the inclination and
turned by phi; a priority flood gives for every air voxel the level at which water there finds a way out.
Every pool = one bucket: volume, spill level and the point where it runs over (in the frame of the basin).
usage: pump.py screw.stl [--vox .35] [--theta 35] [--phis 0,30,...] [--z0 -8] [--z1 160] [--zbase bottom of the screw in s]"""
import sys, math, argparse, json, time, os
import numpy as np, trimesh, heapq
from numba import njit
from PIL import Image, ImageDraw
from scipy import ndimage as ni

def raster(mesh, vox, Rm, z0, z1):
    n = int(math.ceil(2*Rm/vox)); nz = int(round((z1-z0)/vox)); ax = (np.arange(n)-(n-1)/2)*vox; az = z0+(np.arange(nz)+.5)*vox
    S = np.zeros((n, n, nz), bool); ss = 3                                   # polygons drawn 3x finer, majority vote
    secs = mesh.section_multiplane([0, 0, 0], [0, 0, 1], az)
    for k, s in enumerate(secs):
        if s is None: continue
        T = s.metadata["to_3D"]; acc = np.zeros((n*ss, n*ss), bool)
        for loop in s.discrete:
            q = np.asarray(loop) @ T[:2, :2].T + T[:2, 3]; img = Image.new("1", (n*ss, n*ss), 0)
            p = (q-(ax[0]-vox/2))/vox*ss-.5; ImageDraw.Draw(img).polygon([(a, b) for a, b in p], fill=1); acc ^= np.asarray(img, bool)
        S[:, :, k] = (acc.reshape(n, ss, n, ss).sum((1, 3)) >= 5).T            # image rows = y
    return S, ax, az

@njit(cache=True)
def flood(solid, h, seed):
    nx, ny, nz = solid.shape; N = ny*nz; lev = np.full(solid.shape, np.float32(1e9), np.float32)
    par = np.full(solid.shape, np.int32(-1), np.int32); done = np.zeros(solid.shape, np.uint8); heap = [(np.float32(0), 0)]; heap.pop()
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                if seed[i, j, k] and not solid[i, j, k]: lev[i, j, k] = h[i, j, k]; done[i, j, k] = 1; heapq.heappush(heap, (lev[i, j, k], i*N+j*nz+k))
    while len(heap):
        l, c = heapq.heappop(heap); i = c//N; j = (c-i*N)//nz; k = c-i*N-j*nz
        for a in range(-1, 2):
            for b in range(-1, 2):
                for d in range(-1, 2):
                    ii, jj, kk = i+a, j+b, k+d
                    if ii < 0 or jj < 0 or kk < 0 or ii >= nx or jj >= ny or kk >= nz: continue
                    if solid[ii, jj, kk] or done[ii, jj, kk]: continue
                    v = h[ii, jj, kk]
                    if v < l: v = l
                    lev[ii, jj, kk] = v; done[ii, jj, kk] = 1; par[ii, jj, kk] = c; heapq.heappush(heap, (v, ii*N+jj*nz+kk))
    return lev, par

class Pump:
    def __init__(self, stl, vox=.35, theta=35., z0=-8., z1=170., zshift=0., Rm=24.6, Rout=23.25, world=False):
        m = trimesh.load(stl, force="mesh")
        if world:                                                                    # part as placed in the design: back to the screw's own frame
            c, n = math.cos(math.radians(35)), math.sin(math.radians(35)); m.apply_translation([0, 0, -14.6]); T = np.eye(4); T[:3, :3] = [[n, 0, -c], [0, 1, 0], [c, 0, n]]; m.apply_transform(T)
        m.apply_translation([0, 0, zshift]); self.vox = vox; self.th = math.radians(theta)
        z1 = min(z1, m.bounds[1][2]+3); self.S, ax, az = raster(m, vox, Rm, z0, z1); self.ax, self.az = ax, az
        self.X, self.Y, self.Z = np.meshgrid(ax.astype(np.float32), ax.astype(np.float32), az.astype(np.float32), indexing="ij")
        R = np.hypot(self.X, self.Y); self.seed = R > Rout; self.seed[:, :, 0] = True; self.seed[:, :, -1] = True; self.R = R
    def run(self, phi, vmin=60.):
        """phi: turning angle in deg, positive = lifting direction (clockwise seen from the crank). Heights are relative to the axis point s = 0."""
        st, ct, p = math.sin(self.th), math.cos(self.th), math.radians(phi)
        # screw material angle a sits at space angle b = a - phi (b measured right-handed about the axis, 0 = straight down)
        B = np.arctan2(self.Y, self.X)-p; up = -self.R*np.cos(B); side = self.R*np.sin(B)          # side = +y of the basin frame
        h = (self.Z*st+up*ct).astype(np.float32); lev, par = flood(self.S, h, self.seed); wet = (~self.S) & (lev > h+1e-4) & (lev < 1e8)
        L, n = ni.label(wet, structure=np.ones((3, 3, 3))); v = np.bincount(L.ravel()); v[0] = 0; out = []; N = L.shape[1]*L.shape[2]; nz = L.shape[2]
        for i in np.argsort(-v)[:14]:
            if v[i]*self.vox**3 < vmin: continue
            m = L == i; dep = np.where(m, lev-h, -1); q = np.unravel_index(int(np.argmax(dep)), dep.shape); W = float(lev[q]); c = q[0]*N+q[1]*nz+q[2]; best = None
            while c >= 0:                                                            # walk the escape path; the last point at the spill level is the edge
                a, b, d = c//N, (c % N)//nz, c % nz
                if h[a, b, d] >= W-1e-3: best = (a, b, d)
                c = par[a, b, d]
            a, b, d = best if best else q; s, u, y = float(self.Z[a, b, d]), float(up[a, b, d]), float(side[a, b, d])
            out.append(dict(V=round(float(v[i]*self.vox**3)/1000, 3), W=round(W, 2), depth=round(float(dep.max()), 2), zc=round(float(self.Z[m].mean()), 1), smin=round(float(self.Z[m].min()), 1), smax=round(float(self.Z[m].max()), 1),
                            spill=dict(s=round(s, 1), r=round(math.hypot(u, y), 1), x=round(s*ct-u*st, 1), y=round(y, 1), h=round(s*st+u*ct, 1))))
        return sorted(out, key=lambda o: o["zc"])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stl"); ap.add_argument("--vox", type=float, default=.35); ap.add_argument("--theta", type=float, default=35.); ap.add_argument("--phis", default="0,45,90,135,180,225,270,315")
    ap.add_argument("--z0", type=float, default=-8.); ap.add_argument("--z1", type=float, default=170.); ap.add_argument("--zshift", type=float, default=0.); ap.add_argument("--world", action="store_true"); a = ap.parse_args(); t = time.time()
    P = Pump(a.stl, a.vox, a.theta, a.z0, a.z1, a.zshift, world=a.world); print("raster %.0f s, grid" % (time.time()-t), P.S.shape, flush=True)
    for f in a.phis.split(","):
        r = P.run(float(f)); print("phi", f, "%.0fs" % (time.time()-t))
        for o in r: print("   V %.2f ml  level %.1f  depth %.1f  s %.0f..%.0f  spills at s %.1f r %.1f -> x %.1f y %.1f h %.1f" % (o["V"], o["W"], o["depth"], o["smin"], o["smax"], *[o["spill"][k] for k in ("s", "r", "x", "y", "h")]), flush=True)
