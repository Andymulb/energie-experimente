# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "trimesh==4.8.3", "scipy==1.16.3"]
# ///
"""Writes tube.npz: the centre line of the bent tube exactly as the kit makes it (dampfboot/checks). Needed again only if the kit changes.
usage: uv run prep_tube.py"""
import pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE.parents[1] / "dampfboot/checks"))
from boat import legs, tube
p, l, P = tube(); s = np.cumsum(l) - l / 2 - l.sum() / 2                    # s = 0 in the middle of the coil, negative towards the port (lower) outlet
np.savez(HERE / "tube.npz", p=p.astype(np.float32), s=s.astype(np.float32), half=P["coil"] / 2)
print(len(p), "points, coil", round(P["coil"], 1), "mm, ends", p[0].round(2), p[-1].round(2))
for n, q, d in legs(): print(n, "leg", round(float(d[-1]), 1), "mm")
