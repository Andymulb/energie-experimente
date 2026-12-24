"""Shared by all checks: the boat as a mesh, the bent tube in its place, the masses. x to starboard, y forward (0 = tube holder, 86 = flame), z up from the keel, mm and g."""
import math, os, pathlib, sys
import numpy as np, trimesh

KIT = pathlib.Path(__file__).resolve().parents[1]
REPO = KIT.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(KIT/"checks"))
from tube import path as tube_path                                                       # the tube exactly as the Biegehilfe makes it

FLOOR, FELT, CUP_H, CUP_D, FLAME_Y, TURN, COLOUR_Z = 1.4, 6.0, 16.0, 39.0, 86.0, 6.0, 21.8        # as in build.py
CUP_Z = FLOOR+FELT
WAX_Z = CUP_Z+CUP_H-3
STL = pathlib.Path(os.environ.get("BOAT_STL", KIT/"stl/Boot.stl"))


def mesh():
    m = trimesh.load(STL)
    m.merge_vertices()
    return m


def tube(turn=TURN, wax=WAX_Z):
    """centre line of the tube in the boat (points, length of each piece, data of the tube); it begins at the outlet of the lower leg (port)"""
    P = tube_path(); a = math.radians(turn); c, s = math.cos(a), math.sin(a)
    p = np.array([q[:3] for q in P["pts"]]); u, v = p[:, 1]-86, p[:, 2]-P["z_coil"]
    return np.c_[p[:, 0], u*c+v*s+FLAME_Y, -u*s+v*c+wax+22+1.5+9], np.array([q[3] for q in P["pts"]]), P


def legs():
    """both legs from the coil to the outlet: name, points, distance along the tube from the coil"""
    p, l, P = tube(); n = len(p)
    for name, q, d in (("lower", p[:n//2][::-1], l[:n//2][::-1]), ("upper", p[n//2:], l[n//2:])):
        s = np.cumsum(d)-P["coil"]/2; k = s > 0
        yield name, q[k], s[k]


def masses(plastic_g, light_g=14.0):
    """(name, g, centre). The plastic is spread over the skin of the mesh, because the boat is printed as a shell with little infill"""
    m = mesh(); c = (m.triangles_center*m.area_faces[:, None]).sum(0)/m.area; p, l, P = tube(); t = (p*l[:, None]).sum(0)/l.sum()
    return [("boat", plastic_g, c), ("tea light", light_g, np.array([0, FLAME_Y, CUP_Z+6.5])), ("felt pad", 1.2, np.array([0, FLAME_Y, FLOOR+3])), ("tube", P["brass_g"], t), ("water in the tube", P["water_g"], t), ("two sleeves", .3, np.array([0, 1, 31]))]
