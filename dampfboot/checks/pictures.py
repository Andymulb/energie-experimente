# /// script
# requires-python = "==3.13.*"
# dependencies = ["mitsuba==3.6.4", "numpy==2.3.4", "scipy==1.16.3", "trimesh==4.8.3", "shapely==2.1.2", "networkx==3.5", "rtree==1.4.1", "pillow==11.3.0"]
# ///
"""Path-traced pictures of the boat (Mitsuba).   usage: uv run checks/pictures.py OUT.png hero|side|stern|top|detail [width height samples]
Same light, water and colours as the concept picture. The boat is drawn level, at its calculated draught.
Environment for the step pictures (see steps.py): PARTS (boat,tube,felt,light,flame,syringe), DRY=1, CAM=from;to;angle, TUBE_UP=mm, LIGHT_AT=x,y,z,tilt, FELT_UP=mm, DRAUGHT=mm."""
import math, os, pathlib, sys, tempfile
import numpy as np, shapely, shapely.geometry as sg, trimesh
import mitsuba as mi
mi.set_variant("scalar_rgb")
from boat import COLOUR_Z, CUP_D, CUP_H, CUP_Z, FLAME_Y, FLOOR, WAX_Z, legs, mesh, tube

out, view = sys.argv[1], sys.argv[2]; W, H, SPP = (int(v) for v in (sys.argv[3:6] or (1600, 1000, 256)))
WL = float(os.environ.get("DRAUGHT", 8.9)); PARTS = os.environ.get("PARTS", "boat,tube,felt,light,flame").split(","); WATER = view != "side" and not os.environ.get("DRY")
D = pathlib.Path(tempfile.mkdtemp()); T4 = mi.ScalarTransform4f
turn = lambda p: np.c_[np.asarray(p)[:, 1], -np.asarray(p)[:, 0], np.asarray(p)[:, 2]]            # picture frame: x forward, y to port


def ply(name, V, F, N=None):
    trimesh.Trimesh(V, F, vertex_normals=N, process=False).export(D/f"{name}.ply", vertex_normal=N is not None); return str(D/f"{name}.ply")


def shaded(m, angle=22):
    """corners with their own normals: smooth where neighbours differ by less than the angle, sharp elsewhere"""
    F, fn = m.faces, m.face_normals; w = fn[:, None, :]*m.face_angles[:, :, None]; c = F.ravel(); f = np.repeat(np.arange(len(F)), 3); w = w.reshape(-1, 3); order = np.argsort(c, kind="stable"); cs = c[order]; N = np.zeros((len(c), 3)); s0 = np.searchsorted(cs, np.arange(len(m.vertices)+1)); cnt = np.diff(s0)[c]; lim = math.cos(math.radians(angle))
    for k in range(cnt.max()):
        i = np.where(cnt > k)[0]; j = order[s0[c[i]]+k]; ok = (fn[f[i]]*fn[f[j]]).sum(1) > lim; N[i[ok]] += w[j[ok]]
    N /= np.linalg.norm(N, axis=1)[:, None]; return m.vertices[c], np.arange(len(c)).reshape(-1, 3), N


def sweep(P, r, name, k=24):
    P = np.asarray(P); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t[0], [0, 1, .01]); a = np.arange(k)*2*np.pi/k; V, N = [], []
    for p, q in zip(P, t):
        u = u-q*np.dot(u, q); u /= np.linalg.norm(u); n = np.cos(a)[:, None]*u+np.sin(a)[:, None]*np.cross(q, u); V.append(p+r*n); N.append(n)
    F = [f for i in range(len(P)-1) for j in range(k) for f in ([i*k+j, i*k+(j+1) % k, (i+1)*k+j], [i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j])]; return ply(name, np.vstack(V), F, np.vstack(N))


pl = lambda c, sp=.5, ro=.35: {"type": "principled", "base_color": {"type": "rgb", "value": c}, "roughness": ro, "specular": sp}
lin = lambda h: [((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4)]
two = lambda b: {"type": "twosided", "b": b}; rgb = lambda v: {"type": "rgb", "value": v}; shape = lambda file, bsdf: {"type": "ply", "filename": file, "bsdf": bsdf}
sc = {"type": "scene", "integrator": {"type": "volpath", "max_depth": 14}}
m = mesh(); m.vertices = turn(m.vertices); V, F, N = shaded(m)
for name, s, colour in () if "boat" not in PARTS else (("lo", -1, os.environ.get("C1", "f3f0e6")), ("hi", 1, os.environ.get("C2", "f2561d"))):          # cut the skin at the filament change, normals are carried over
    q = trimesh.Trimesh(V, F, process=False); v, f, uv = trimesh.intersections.slice_faces_plane(V, F, [0, 0, s], [0, 0, COLOUR_Z])
    z = V[F][:, :, 2]*s; whole = (z >= COLOUR_Z*s).all(1); cut = (z > COLOUR_Z*s).any(1) & ~whole; vv, ff, nn = [V[F[whole]].reshape(-1, 3)], [], [N[F[whole]].reshape(-1, 3)]
    for i in np.where(cut)[0]:
        P, M, d = V[F[i]], N[F[i]], (V[F[i]][:, 2]-COLOUR_Z)*s; poly = []
        for a in range(3):
            b = (a+1) % 3
            if d[a] >= 0: poly.append((P[a], M[a]))
            if d[a]*d[b] < 0: t = d[a]/(d[a]-d[b]); poly.append((P[a]+t*(P[b]-P[a]), M[a]+t*(M[b]-M[a])))
        for a in range(1, len(poly)-1): vv.append(np.array([poly[0][0], poly[a][0], poly[a+1][0]])); nn.append(np.array([poly[0][1], poly[a][1], poly[a+1][1]]))
    vv, nn = np.vstack(vv), np.vstack(nn); sc[name] = shape(ply(name, vv, np.arange(len(vv)).reshape(-1, 3), nn), two(pl(lin(colour))))
brass = two({"type": "roughconductor", "material": "none", "specular_reflectance": rgb([.90, .62, .26]), "alpha": .16}); alu = lambda: two({"type": "roughconductor", "material": "Al", "alpha": .22})
LIFT = np.array([0, 0, float(os.environ.get("TUBE_UP", 0))])
if "tube" in PARTS:
    p = turn(tube()[0])+LIFT; sc["tube"] = shape(sweep(np.vstack([p[::3], p[-1:]]), 1.5, "tube"), brass)
if "tube" in PARTS:
    for i, (_, p, _) in enumerate(legs()):
        q = p[(p[:, 1] < 6.2) & (p[:, 1] > -3.6) & (p[:, 2] > 22)]; sc[f"sl{i}"] = shape(sweep(turn(q[[0, len(q)//2, -1]])+LIFT, 2.5, f"sl{i}", 32), two(pl([.62, .06, .05], .3, .5)))
# tea light and felt pad, moved and tilted together for the step pictures
lx, ly, lz, tilt = (float(v) for v in os.environ.get("LIGHT_AT", "0,0,0,0").split(",")); TL = T4().translate([FLAME_Y+ly, -lx, CUP_Z+lz]).rotate([1, 0, 0], tilt); FD = float(os.environ.get("FELT_UP", 0))
cyl = lambda r, z0, z1, b: {"type": "cylinder", "to_world": TL, "p0": [0, 0, z0], "p1": [0, 0, z1], "radius": r, "bsdf": b}; disc = lambda r, z, b: {"type": "disk", "to_world": TL @ T4().translate([0, 0, z]).scale(r), "bsdf": b}; felt = lambda: two(pl([.05, .05, .055], .05, .95))
if "felt" in PARTS: sc["felt"], sc["felt2"], sc["felt3"] = cyl(16.5, FLOOR-CUP_Z+.05-FD, -.05-FD, felt()), disc(16.5, -.05-FD, felt()), disc(16.5, FLOOR-CUP_Z+.05-FD, felt())
if "light" in PARTS:
    sc["cup"], sc["cupin"], sc["cupfloor"] = cyl(CUP_D/2, 0, CUP_H, alu()), cyl(CUP_D/2-.3, .1, CUP_H, alu()), disc(CUP_D/2, 0, alu())
    sc["wax"] = disc(CUP_D/2-.3, WAX_Z-CUP_Z, two(pl([.93, .90, .80], .6, .25))); sc["wick"] = {**cyl(.7, WAX_Z-CUP_Z, WAX_Z-CUP_Z+6, two(pl([.03, .02, .02]))), "p1": [.8, 0, WAX_Z-CUP_Z+6]}
if "syringe" in PARTS:                                                                   # hose on the outlet of the lower leg, syringe with water behind it
    e = turn(tube()[0][:1])[0]; d = turn(tube()[0][:1]-tube()[0][20:21])[0]; d /= np.linalg.norm(d); q = e+d*22+np.array([0, 0, 2]); w = np.array([-.86, .30, .42]); w /= np.linalg.norm(w); g = q+w*24
    t = np.linspace(0, 1, 40)[:, None]; a0, a1, a2, a3 = e-d*7, e+d*16, g-w*18, g; sc["hose"] = shape(sweep((1-t)**3*a0+3*t*(1-t)**2*a1+3*t*t*(1-t)*a2+t**3*a3, 2.6, "hose"), two(pl([.75, .82, .85], .5, .3)))
    rod = lambda r, u, v, b: {"type": "cylinder", "p0": list(g+w*u), "p1": list(g+w*v), "radius": r, "bsdf": b}; cap = lambda r, u, b: {"type": "disk", "to_world": T4().look_at(origin=list(g+w*u), target=list(g+w*(u+1)), up=[0, 0, 1]).scale(r), "bsdf": b}; white = lambda: two(pl([.88, .90, .92], .5, .3)); blue = lambda: two(pl([.10, .42, .70], .4, .3))
    sc.update(sy0=rod(8, 0, 52, blue()), sy1=cap(8, 0, blue()), sy2=cap(8, 52, blue()), sy3=rod(8.05, 34, 52, white()), sy4=rod(3.2, 52, 82, white()), sy5=rod(9, 82, 85, white()), sy6=cap(9, 85, white()), sy7=rod(12, 50, 52.5, white()), sy8=cap(12, 52.5, white()), sy9=cap(12, 50, white()))
if "flame" in PARTS:                                                                     # bands of constant colour: bluish foot, bright yellow middle, orange tip
    hh = np.linspace(0, 1, 81); rr = 3.2*np.interp(hh, [0, .06, .18, .32, .5, .7, .87, 1], [.30, .62, .92, 1, .86, .55, .24, .02]); a = np.arange(32)*2*np.pi/32
    for k in range(80):
        h = (k+.5)/80; col = [float(np.interp(h, [0, .10, .25, .45, .75, 1], c)) for c in ([.25, .8, 3.6, 4.6, 3.6, 1.9], [.22, .4, 2.0, 2.7, 1.35, .40], [.7, .35, .55, .8, .20, .04])]
        ring = lambda i: np.c_[rr[i]*np.cos(a)+FLAME_Y+.6+.8*hh[i]**2, rr[i]*np.sin(a), np.full(32, WAX_Z+3.6+20.5*hh[i])]
        f = [q for j in range(32) for q in ([j, (j+1) % 32, 32+j], [(j+1) % 32, 32+(j+1) % 32, 32+j])]; sc[f"fl{k}"] = {**shape(ply(f"fl{k}", np.vstack([ring(k), ring(k+1)]), f), {"type": "diffuse", "reflectance": rgb([0, 0, 0])}), "emitter": {"type": "area", "radiance": rgb(col)}}
rect = lambda t, b, **k: {"type": "rectangle", "to_world": t, "bsdf": b, **k}
if WATER:                                                                                # lake with small waves, cut out inside the hull, pale ground
    axis = lambda lo, hi, a, b, fine: np.unique(np.r_[np.arange(a, b, fine), a-np.geomspace(fine, a-lo, 150), b+np.geomspace(fine, hi-b, 150)]); gx, gy = axis(-2500, 2500, -20, 224, .7), axis(-2500, 2500, -46, 46, .7); X, Y = np.meshgrid(gx, gy, indexing="ij")
    rng = np.random.default_rng(3); Z = np.zeros_like(X); Dx, Dy = Z.copy(), Z.copy()
    for _ in range(24):
        k = 2*np.pi/rng.uniform(40, 190); a = rng.uniform(0, 6.28); p = k*(X*np.cos(a)+Y*np.sin(a))+rng.uniform(0, 6.28); A = .0055/k; Z += A*np.sin(p); Dx += A*k*np.cos(p)*np.cos(a); Dy += A*k*np.cos(p)*np.sin(a)
    hole = max((sg.Polygon(d[:, :2]) for d in m.section([0, 0, 1], [0, 0, WL]).discrete), key=lambda q: q.area).buffer(-.85); n1, n2 = X.shape; i = np.arange(n1*n2).reshape(n1, n2)
    f = np.vstack([np.c_[i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel()], np.c_[i[:-1, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()]]); v = np.c_[X.ravel(), Y.ravel(), WL+.35*Z.ravel()]; c = v[f].mean(1); n = np.c_[-Dx.ravel(), -Dy.ravel(), np.ones(X.size)]; n /= np.linalg.norm(n, axis=1)[:, None]
    sc["lake"] = shape(ply("lake", v, f[~shapely.contains_xy(hole, c[:, 0], c[:, 1])], n), {"type": "thindielectric", "int_ior": 1.33, "specular_transmittance": rgb([.55, .83, .88])}); sc["ground"] = rect(T4().translate([95, 0, -70]).scale(3000), two({"type": "diffuse", "reflectance": rgb([.16, .46, .56])}))
elif view == "side":                                                                     # aquarium: cut water behind and in front of the boat
    up = lambda y, z, s: T4().translate([95, y, z]).rotate([1, 0, 0], -90).scale([3000, s, 1])
    sc["back"] = rect(up(-420, WL-2000, 2000), two({"type": "diffuse", "reflectance": rgb([.10, .42, .56])})); sc["edge"] = rect(up(90.2, WL, .22), two({"type": "diffuse", "reflectance": rgb([.9, .97, 1])}))
    sc["pane"] = rect(up(90, WL-2000, 2000), {"type": "mask", "opacity": 1.0, "b": {"type": "thindielectric", "int_ior": 1.0001, "specular_transmittance": rgb([.50, .80, .88])}})
else: sc["ground"] = rect(T4().translate([95, 0, -.02]).scale(3000), two({"type": "diffuse", "reflectance": rgb([.62, .68, .72])}))
sc["sky"] = {"type": "constant", "radiance": rgb([.62, .70, .80])}; area = lambda o, s, v: {"type": "rectangle", "to_world": T4().look_at(origin=o, target=[95, 0, 20], up=[0, 0, 1.001]).scale(s), "emitter": {"type": "area", "radiance": rgb(v)}}
sc["key"], sc["rim"] = area([420, 430, 620], [110, 110, 1], [25, 23, 20]), area([-260, -700, 900], [170, 170, 1], [4.2, 4.4, 4.8])
VIEW = dict(hero=([428, 205, 205], [93, 0, 20], 29), side=([90, 6000, WL+.01], [90, 0, WL], 2.75), stern=([-275, 150, 150], [66, 0, 8], 36), top=([88, 0, 1000], [88, 0, 0], 16.5), detail=([-150, 95, 150], [18, 0, 24], 28))
o, t, fov = [[float(v) for v in q.split(",")] for q in os.environ["CAM"].split(";")] if "CAM" in os.environ else VIEW[view]; fov = fov[0] if isinstance(fov, list) else fov
sc["cam"] = {"type": "perspective", "fov": fov, "fov_axis": "x", "to_world": T4().look_at(origin=o, target=t, up=[0, 1, 0] if view == "top" else [0, 0, 1]), **({"principal_point_offset_y": .03} if view == "side" else {}),
             "film": {"type": "hdrfilm", "width": W, "height": H, "rfilter": {"type": "gaussian"}, "pixel_format": "rgb"}, "sampler": {"type": "independent", "sample_count": SPP}}
mi.Thread.set_thread_count(3) if hasattr(mi.Thread, "set_thread_count") else __import__("drjit").set_thread_count(3)
scene = mi.load_dict(sc); K = 8 if SPP >= 160 else 1; im = np.stack([np.array(mi.render(scene, spp=SPP//K, seed=k)) for k in range(K)]); im = np.sort(im, axis=0)[2:6].mean(0) if K > 1 else im[0]        # the middle passes only: no bright sparks
x = np.clip(im*.62, 0, None); x = np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14), 0, 1); x = np.where(x < .0031308, 12.92*x, 1.055*np.maximum(x, 1e-9)**(1/2.4)-.055)
from PIL import Image
Image.fromarray((x*255).astype(np.uint8)).save(out); print(out)
