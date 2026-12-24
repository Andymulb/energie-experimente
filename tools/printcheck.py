# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "pillow==11.3.0", "networkx==3.5", "rtree==1.4.1"]
# ///
"""Layer-by-layer printability check of STL parts that lie in print orientation (z up, lowest point = bed).
Every layer is compared with the layer below. Material without support from below is classified as
  island      starts in mid-air (always a defect)
  bridge      spans between supported material at both ends (size = span)
  cantilever  attached on one side only (size = reach into the air)
usage: uv run --no-project printcheck.py part.stl [...] [--layer 0.2] [--max-angle 50] [--rotate-x 180] [--json out.json]
exit code 1 if a part is not watertight, has islands, bridges over --max-bridge or cantilevers over --max-reach."""
import argparse, json, sys
import numpy as np, trimesh
from PIL import Image, ImageDraw
from scipy import ndimage

def masks(mesh, zs, x0, y0, nx, ny, p):
    secs = mesh.section_multiplane([0, 0, 0], [0, 0, 1], zs)
    for s in secs:
        acc = np.zeros((ny, nx), bool)
        if s is not None:
            T = s.metadata["to_3D"]
            for loop in s.discrete:
                q = np.asarray(loop); q = q @ T[:2, :2].T + T[:2, 3]
                img = Image.new("1", (nx, ny), 0); ImageDraw.Draw(img).polygon([((x-x0)/p, (y-y0)/p) for x, y in q], fill=1); acc ^= np.asarray(img, bool)
        yield acc
def runs(u, s, p, axis):
    if axis == 0: u, s = u.T, s.T
    ln = np.zeros(u.shape, np.float32); ok = np.zeros(u.shape, bool)
    for r in np.where(u.any(axis=1))[0]:
        d = np.diff(np.r_[0, u[r].astype(np.int8), 0])
        for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]): ln[r, a:b] = (b-a)*p; ok[r, a:b] = (a > 0 and s[r, a-1]) and (b < u.shape[1] and s[r, b])
    return (ln.T, ok.T) if axis == 0 else (ln, ok)
def analyse(path, layer=0.2, max_angle=50.0, min_area=0.4, rotx=0.0):
    m = trimesh.load(path, force="mesh"); m.merge_vertices()
    if rotx: m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(rotx), [1, 0, 0]))
    m.apply_translation([0, 0, -m.bounds[0][2]]); lo, hi = m.bounds; ext = hi-lo; p = 0.1 if max(ext[:2]) < 130 else 0.15
    x0, y0 = lo[0]-1, lo[1]-1; nx, ny = int(np.ceil((ext[0]+2)/p)), int(np.ceil((ext[1]+2)/p)); g = max(1, int(round(layer*np.tan(np.radians(max_angle))/p)))
    yy, xx = np.ogrid[-g:g+1, -g:g+1]; disc = xx*xx+yy*yy <= g*g+0.5
    zs = np.arange(layer/2, ext[2], layer); prev = None; F = []; first = 0
    for z, cur in zip(zs, masks(m, zs, x0, y0, nx, ny, p)):
        if prev is None: prev, first = cur, cur.sum()*p*p; continue
        sup = ndimage.binary_dilation(prev, structure=disc); un = cur & ~sup
        if un.sum()*p*p >= min_area:
            lab_c, _ = ndimage.label(cur); held = set(np.unique(lab_c[cur & sup])) - {0}
            anchor = cur & sup; lx, ax = runs(un, anchor, p, 1); ly, ay = runs(un, anchor, p, 0)
            br = un & (ax | ay); span = np.where(ax & ay, np.minimum(lx, ly), np.where(ax, lx, ly)); ca = un & ~br
            reach = ndimage.distance_transform_edt(~(cur & ~ca))*p
            for kind, mask, size in (("bridge", br, span), ("cantilever", ca, reach)):
                lab, n = ndimage.label(mask)
                for k, sl in enumerate(ndimage.find_objects(lab), 1):
                    mm = lab[sl] == k; a = mm.sum()*p*p
                    if a < min_area: continue
                    isl = not (set(np.unique(lab_c[sl][mm])) & held); y, x = np.where(mm)
                    F.append(dict(kind="island" if isl else kind, z=round(float(z), 2), size=round(float(size[sl][mm].max()), 2), area=round(float(a), 1),
                                  x=[round(float(x0+(sl[1].start+x.min())*p), 1), round(float(x0+(sl[1].start+x.max()+1)*p), 1)], y=[round(float(y0+(sl[0].start+y.min())*p), 1), round(float(y0+(sl[0].start+y.max()+1)*p), 1)]))
        prev = cur
    return dict(part=path.split("/")[-1], watertight=bool(m.is_watertight), bodies=int(m.body_count), size=[round(float(v), 2) for v in ext], volume_cm3=round(float(m.volume)/1000, 2), bed_contact_mm2=round(float(first)), findings=F)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stl", nargs="+"); ap.add_argument("--layer", type=float, default=0.2); ap.add_argument("--max-angle", type=float, default=50)
    ap.add_argument("--max-bridge", type=float, default=12); ap.add_argument("--max-reach", type=float, default=0.8); ap.add_argument("--rotate-x", type=float, default=0); ap.add_argument("--json"); a = ap.parse_args(); bad = False; R = []
    for f in a.stl:
        r = analyse(f, a.layer, a.max_angle, rotx=a.rotate_x); R.append(r); q = r["findings"]; by = lambda k: [i for i in q if i["kind"] == k]
        isl, hb, hc = by("island"), [i for i in by("bridge") if i["size"] > a.max_bridge], [i for i in by("cantilever") if i["size"] > a.max_reach]
        ok = r["watertight"] and not isl and not hb and not hc; bad |= not ok
        print(f"{'OK  ' if ok else 'FAIL'} {r['part']}: size {r['size']}, {r['volume_cm3']} cm3, watertight {r['watertight']}, bodies {r['bodies']}, bed contact {r['bed_contact_mm2']} mm2 | islands {len(isl)}, bridges {len(by('bridge'))} (longest {max([i['size'] for i in by('bridge')], default=0)}), cantilevers {len(by('cantilever'))} (reach {max([i['size'] for i in by('cantilever')], default=0)})")
        for i in (isl[:6] + sorted(hb, key=lambda i: -i['size'])[:5] + sorted(hc, key=lambda i: -i['size'])[:8]): print(f"       {i['kind']:10} size {i['size']} area {i['area']} at z {i['z']}, x {i['x']}, y {i['y']}")
    if a.json: json.dump(R, open(a.json, "w"), indent=1)
    sys.exit(bad)
