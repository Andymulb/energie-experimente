"""Runs inside Blender, started by render.py: builds the scene, writes anchors.json or renders the frames of one chunk."""
import sys, os, json, time, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, blender_common as bc
j = json.load(open(sys.argv[sys.argv.index("--") + 1])); t0 = time.time()
sys.path.insert(0, os.path.dirname(j["scene"])); sp = importlib.util.spec_from_file_location("scene_script", j["scene"]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
bc.reset_scene(); s = bc.render_setup(m.DURATION, j["percent"], j["samples"] or getattr(m, "SAMPLES", 32), getattr(m, "MOTION_BLUR", 0.0)); m.build()
if not s.camera: raise RuntimeError("the scene has no camera")
print(f"@build {time.time() - t0:.1f}", flush=True)
if j["anchors"]: bc.export_anchors(j["anchors"]); print(f"@anchors {s.frame_end + 1}", flush=True)
if j.get("blend"): s.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=j["blend"], copy=True)
for f in j["frames"]:
    if f > s.frame_end: raise RuntimeError(f"frame {f} is after the end ({s.frame_end})")
    t = time.time(); s.frame_set(f); tmp = os.path.join(j["dir"], f".tmp_{f:05d}.png"); s.render.filepath = tmp; r = bpy.ops.render.render(write_still=True)
    if r != {"FINISHED"} or not os.path.exists(tmp): raise RuntimeError(f"frame {f} failed: {r}")
    os.replace(tmp, os.path.join(j["dir"], f"f_{f:05d}.png")); print(f"@frame {f} {time.time() - t:.2f}", flush=True)
print("@done", flush=True)
