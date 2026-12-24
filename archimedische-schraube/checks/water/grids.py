"""grids.py Becken.w.stl Schraube.w.stl OUT.npz : signed distance grids for the water simulation; screw in its own frame (y, h, s), basin in the world frame"""
import sys, math, numpy as np, trimesh
from PIL import Image, ImageDraw
from scipy import ndimage as ni
CA, SA = math.cos(math.radians(35)), math.sin(math.radians(35)); AH = 14.6
def raster(mesh, lo, hi, vox):
    n = [int(round((hi[k]-lo[k])/vox)) for k in range(3)]; G = np.zeros(n, bool); zs = lo[2]+(np.arange(n[2])+.5)*vox
    for k, s in enumerate(mesh.section_multiplane([0, 0, 0], [0, 0, 1], zs)):
        if s is None: continue
        T = s.metadata["to_3D"]; acc = np.zeros((n[1], n[0]), bool)
        for loop in s.discrete:
            q = np.asarray(loop)@T[:2, :2].T+T[:2, 3]; im = Image.new("1", (n[0], n[1]), 0); p = (q-np.array(lo[:2]))/vox-.5; ImageDraw.Draw(im).polygon([(a, b) for a, b in p], fill=1); acc ^= np.asarray(im, bool)
        G[:, :, k] = acc.T
    return G
def grid(m, lo, hi, vox, ss=2):
    G = raster(m, lo, hi, vox/ss); D = (ni.distance_transform_edt(~G)-ni.distance_transform_edt(G))*(vox/ss); n = [k//ss for k in D.shape]; return D[:n[0]*ss, :n[1]*ss, :n[2]*ss].reshape(n[0], ss, n[1], ss, n[2], ss).mean((1, 3, 5)).astype(np.float32)
b, s = trimesh.load(sys.argv[1]), trimesh.load(sys.argv[2]); q = s.vertices-[0, 0, AH]; s2 = trimesh.Trimesh(np.c_[q[:, 1], q@[-SA, 0, CA], q@[CA, 0, SA]], s.faces, process=False)
ls, vs = np.array([-25.55, -25.55, -9.]), .35; lb, vb = np.array([-27., -37., -3.]), .5
np.savez(sys.argv[3], S=grid(s2, ls, [25.55, 25.55, 152.], vs), ls=ls, vs=vs, B=grid(b, lb, [128., 42., 102.], vb), lb=lb, vb=vb)
