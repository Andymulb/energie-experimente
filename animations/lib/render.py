#!/usr/bin/env python3
"""Render a scene script to PNG frames. Only the standard library is needed.

usage: python3 render.py SCENE.py [--out DIR] [--frames 0-89,120,200-400:10] [--percent 50] [--samples N] [--chunk 300] [--force] [--anchors-only] [--no-anchors] [--blend FILE]

SCENE.py defines ID, DURATION (seconds) and build(). Result: DIR/anchors.json and DIR/frames<percent>/f_00000.png ... (DIR is build/ beside the scene by default).
Frames that are complete are skipped, so a stopped run continues where it was. After a change of the scene use --force or delete the folder, a warning tells you.
Only one Blender runs at a time (lock /tmp/anim-blender.lock), it is started afresh after every chunk. Exit code 0 only if every requested frame exists."""
import argparse, hashlib, json, os, re, shutil, struct, subprocess, sys, tempfile, time
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
HERE = os.path.dirname(os.path.abspath(__file__)); LOCK = os.path.join("/tmp" if os.path.isdir("/tmp") else tempfile.gettempdir(), "anim-blender.lock")
GUARD = next((g for g in (["lockf", "-t", "1800", LOCK], ["flock", "-w", "1800", "-E", "75", LOCK]) if shutil.which(g[0])), [])      # macOS, Linux; Windows has neither, so start only one there

def frame_list(spec, last):
    out = set()
    for p in spec.split(","):
        m = re.fullmatch(r"(\d+)(?:-(\d+)(?::(\d+))?)?", p.strip())
        if not m: sys.exit(f"bad frame range: {p!r}")
        a, b, k = int(m[1]), int(m[2] or m[1]), int(m[3] or 1); out |= set(range(a, b + 1, k))
    if out and max(out) > last: sys.exit(f"frame {max(out)} is after the last frame {last}")
    return sorted(out)

def complete(path, w, h):
    """True for a whole PNG of the right size."""
    try:
        with open(path, "rb") as f:
            a = f.read(24); f.seek(-12, 2); return a[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", a[16:24]) == (w, h) and f.read(12)[4:8] == b"IEND"
    except (OSError, struct.error): return False

def blender(job, tag, log):
    """One Blender run through the lock. Returns the exit code."""
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: json.dump(job, f)
    cmd = [*GUARD, find_apps.blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.join(HERE, "_run.py"), "--", f.name]
    n, secs, done, tail, total = 0, 0.0, False, [], len(job["frames"])
    try:
        with open(log, "a") as lf:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
            for line in p.stdout:
                lf.write(line); tail = (tail + [line])[-25:]
                if line.startswith("@frame"):
                    _, fr, s = line.split(); n += 1; secs += float(s)
                    if n in (1, total) or n % 10 == 0: print(f"{tag} frame {fr}: {s} s, {n}/{total}, about {(total - n) * secs / n / 60:.1f} min left in this run", flush=True)
                elif line.startswith("@done"): done = True
                elif line.startswith("@"): print(tag, line[1:].strip(), flush=True)
            rc = p.wait()
    finally: os.unlink(f.name)
    if rc == 75: print("the Blender lock was busy for 30 minutes", file=sys.stderr)
    elif rc or not done: print("".join(tail), file=sys.stderr)
    return rc or (0 if done else 1)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("scene"); ap.add_argument("--out"); ap.add_argument("--frames"); ap.add_argument("--percent", type=int, default=100)
    ap.add_argument("--samples", type=int, default=0); ap.add_argument("--chunk", type=int, default=300); ap.add_argument("--force", action="store_true"); ap.add_argument("--anchors-only", action="store_true"); ap.add_argument("--no-anchors", action="store_true")
    ap.add_argument("--blend", help="also save the scene as a .blend file to look at"); a = ap.parse_args()
    scene = os.path.abspath(a.scene); src = open(scene, encoding="utf-8").read(); m = re.search(r"^DURATION\s*=\s*([\d.]+)", src, re.M)
    if not m: sys.exit("the scene script needs a line DURATION = <seconds>")
    total = round(float(m[1]) * 30); out = os.path.abspath(a.out or os.path.join(os.path.dirname(scene), "build")); d = os.path.join(out, f"frames{a.percent}"); os.makedirs(d, exist_ok=True)
    w, h = 1920 * a.percent // 100, 1080 * a.percent // 100; want = [] if a.anchors_only else frame_list(a.frames or f"0-{total - 1}", total - 1); path = lambda f: os.path.join(d, f"f_{f:05d}.png")
    if a.force:
        for f in want:
            if os.path.exists(path(f)): os.unlink(path(f))
    todo = [f for f in want if not complete(path(f), w, h)]
    sig = hashlib.sha1((src + open(os.path.join(HERE, "blender_common.py"), encoding="utf-8").read()).encode()).hexdigest(); sf = os.path.join(d, "source.txt"); old = open(sf).read() if os.path.exists(sf) else None
    if old and old != sig and len(todo) < len(want): print(f"WARNING: the scene or the library changed after {len(want) - len(todo)} of these frames were rendered. Use --force to render them again.", file=sys.stderr)
    if want and (not old or len(todo) == len(want)): open(sf, "w").write(sig)
    print(f"{len(want)} frames wanted, {len(want) - len(todo)} complete, {len(todo)} to render", flush=True); t0 = time.time(); log = os.path.join(out, "render.log")
    job = dict(scene=scene, percent=a.percent, samples=a.samples, dir=d, anchors=None if a.no_anchors else os.path.join(out, "anchors.json"), blend=os.path.abspath(a.blend) if a.blend else None, frames=[])
    chunks = [todo[i:i + a.chunk] for i in range(0, len(todo), a.chunk)] or ([[]] if job["anchors"] or job["blend"] else [])
    for i, c in enumerate(chunks):
        for attempt in (1, 2):
            rc = blender({**job, "frames": [f for f in c if not complete(path(f), w, h)]}, f"[{i + 1}/{len(chunks)}]", log)
            if rc == 0: break
            print(f"Blender stopped with code {rc} (attempt {attempt}), see {log}", file=sys.stderr)
        else: sys.exit(1)
        job["anchors"] = job["blend"] = None
    bad = [f for f in want if not complete(path(f), w, h)]
    if bad: sys.exit(f"missing frames: {bad[:20]}")
    if todo: print(f"done: {len(todo)} frames in {time.time() - t0:.0f} s, {(time.time() - t0) / len(todo):.2f} s per frame with waiting and start")
if __name__ == "__main__": main()
