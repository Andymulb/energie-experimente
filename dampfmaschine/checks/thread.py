# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "manifold3d==3.2.1", "networkx==3.5"]
# ///
"""Does the mouthpiece screw into the valve cover? Looks for the turn at which the two threads fit, then unscrews the mouthpiece by two turns, once each way.
usage: uv run checks/thread.py"""
import pathlib, sys, tempfile
import trimesh
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import engine as E, motion

PITCH = 3.0
with tempfile.TemporaryDirectory() as tmp: m = motion.parts(E.placed(tmp))
cover, mouth = m["Ventildeckel"], m["Mundstück"]; mouth.apply_transform(E.turn(-E.MOUTH_TURN, (0, E.VALVE)))
overlap = lambda deg, out: trimesh.boolean.intersection([cover, mouth.copy().apply_transform(E.shift(z=-out) @ E.turn(deg, (0, E.VALVE)))], engine="manifold").volume
turns = {d: overlap(d, 0) for d in range(0, 360, 15)}; best = min(turns, key=turns.get)
print(f"overlap over one turn on the spot: least {turns[best]:.2f} mm3 at {best} degrees, most {max(turns.values()):.1f} mm3 at {max(turns, key=turns.get)} degrees")
# seen from the lips a right-hand thread comes out counterclockwise, seen from the wheel side that is clockwise
right, left = (max(overlap(best+s*30*k, PITCH*k/12) for k in range(25)) for s in (-1, 1))
print(f"unscrewed by two turns: right-hand {right:.2f} mm3, left-hand {left:.1f} mm3")
ok = best == E.MOUTH_TURN and right < 1 < left
print("the thread is right-handed and runs freely" if ok else "the thread does not fit"); sys.exit(0 if ok else 1)
