"""Reads a Bambu Studio G-code file into numpy arrays: one row per extruding (or travelling) straight piece, arcs flattened."""
import re, math, pathlib, sys
import numpy as np

FEAT = ["Custom", "Brim", "Bottom surface", "Inner wall", "Outer wall", "Overhang wall", "Gap infill", "Internal solid infill", "Floating vertical shell", "Sparse infill", "Bridge", "Top surface", "Internal Bridge", "Support", "Skirt", "Other"]
F = {n: i for i, n in enumerate(FEAT)}
COLS = ["layer", "z", "h", "x0", "y0", "x1", "y1", "w", "feat", "e", "speed", "obj", "path"]
C = {n: i for i, n in enumerate(COLS)}

def read(path, travel=False):
    """returns (segments array, header dict). speeds in mm/s. path = running number of the continuous extrusion"""
    cache = pathlib.Path(str(path)+(".t" if travel else "")+".npz")
    if cache.exists() and cache.stat().st_mtime > pathlib.Path(path).stat().st_mtime:
        d = np.load(cache, allow_pickle=True); return d["s"], d["h"].item()
    rows, head = [], {}
    x = y = z = 0.0; f = 0.0; layer = -1; zz = hh = 0.0; w = 0.42; feat = 0; obj = -1; pid = 0; extr = False; started = False
    num = re.compile(r"([XYZEFIJPR])(-?\d*\.?\d+)")
    for line in open(path, errors="ignore"):
        if line[0] == ";":
            if line.startswith("; CHANGE_LAYER"): layer += 1; started = True
            elif line.startswith("; Z_HEIGHT:"): zz = float(line.split(":")[1])
            elif line.startswith("; LAYER_HEIGHT:"): hh = float(line.split(":")[1])
            elif line.startswith("; LINE_WIDTH:"): w = float(line.split(":")[1])
            elif line.startswith("; FEATURE:"): feat = F.get(line.split(":", 1)[1].strip(), F["Other"]); extr = False
            elif line.startswith("; OBJECT_ID:"): obj = int(line.split(":")[1])
            else:
                m = re.match(r"; (total estimated time|model printing time|total layer number|total filament weight \[g\]|max_z_height)\s*[:=]\s*([^;]*)", line)
                if m and m.group(1) not in head: head[m.group(1)] = m.group(2).strip()
                m = re.search(r"total estimated time: (.+)", line)
                if m: head["total estimated time"] = m.group(1).strip()
            continue
        c = line.split(" ", 1)[0].strip()
        if c not in ("G0", "G1", "G2", "G3"): continue
        q = dict((a, float(b)) for a, b in num.findall(line.split(";")[0]))
        if "F" in q: f = q["F"]/60
        nx, ny = q.get("X", x), q.get("Y", y); e = q.get("E", 0.0)
        if "Z" in q: z = q["Z"]
        if started and (nx != x or ny != y or "I" in q or "J" in q):
            ok = e > 0
            if ok and not extr: pid += 1
            extr = ok
            if ok or travel:
                if c in ("G0", "G1"): pts = [(x, y), (nx, ny)]
                else:
                    i, j = q.get("I", 0), q.get("J", 0); cx, cy = x+i, y+j; r = math.hypot(i, j)
                    a0, a1 = math.atan2(y-cy, x-cx), math.atan2(ny-cy, nx-cx)
                    if c == "G3":
                        if a1 <= a0+1e-9: a1 += 2*math.pi
                    else:
                        if a1 >= a0-1e-9: a1 -= 2*math.pi
                    if "Z" in q and not ok:                                                      # spiral lift, ignore
                        x, y = nx, ny; continue
                    n = max(2, int(abs(a1-a0)/(2*math.acos(max(0.5, 1-0.004/max(r, .01)))))+1); t = np.linspace(a0, a1, n+1)
                    pts = [(x, y)]+[(cx+r*math.cos(a), cy+r*math.sin(a)) for a in t[1:-1]]+[(nx, ny)]
                L = [math.dist(p, q_) for p, q_ in zip(pts, pts[1:])]; T = sum(L) or 1
                for (p0, p1), l in zip(zip(pts, pts[1:]), L):
                    if l > 0: rows.append((layer, zz, hh, *p0, *p1, w, feat if ok else -1, e*l/T, f, obj, pid if ok else -1))
        elif "E" in q and q["E"] < 0: extr = False
        elif "Z" in q: extr = False
        x, y = nx, ny
    s = np.array(rows, float); np.savez_compressed(cache, s=s, h=np.array(head, object)); return s, head

if __name__ == "__main__":
    for p in sys.argv[1:]:
        s, h = read(p); print(p, s.shape, h)
        for i, n in enumerate(FEAT):
            m = s[:, C["feat"]] == i
            if m.any():
                L = np.hypot(s[m, 5]-s[m, 3], s[m, 6]-s[m, 4]); print(f"   {n:24} length {L.sum()/1000:8.2f} m  filament {s[m, 9].sum():8.1f} mm  layers {len(np.unique(s[m, 0]))}  widths {np.round(np.percentile(s[m, 7], [0, 5, 50, 95, 100]), 2)}")
