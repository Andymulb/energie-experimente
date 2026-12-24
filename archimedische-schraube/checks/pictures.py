# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "pyvista==0.46.3", "pillow==11.3.0"]
# ///
"""pictures.py DIR OUTDIR : all pictures of the kit from the meshes DIR/Becken.w.stl, DIR/Schraube.w.stl (as placed) and DIR/stl/Schraube.stl (upright)"""
import sys, math, numpy as np, pyvista as pv
from PIL import Image, ImageDraw, ImageFont
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
pv.OFF_SCREEN = True; D, O = sys.argv[1], sys.argv[2]; TEAL, ORANGE = "#2f7f8f", "#f2a33a"; CA, SA = math.cos(math.radians(35)), math.sin(math.radians(35)); ax, en, A0 = np.array([CA, 0, SA]), np.array([-SA, 0, CA]), np.array([0, 0, 14.6])
load = lambda f: pv.read(f).clean(); B, S, U = load(D+"/Becken.w.stl"), load(D+"/Schraube.w.stl"), load(D+"/stl/Schraube.stl")
b = np.array(U.bounds); low = U.points[U.points[:, 2] < 3]; U = U.translate(-np.r_[(low.min(0)+low.max(0))[:2]/2, 0])
def font(s):
    for f in (find_apps.font(),):
        try: return ImageFont.truetype(f, s)
        except OSError: pass
    return ImageFont.load_default()
def shot(parts, view, focus, R, size=(900, 900), cut=None):
    """parts: (mesh, colour); view: azimuth, elevation; cut: (axis, value, keep the upper side?)"""
    pl = pv.Plotter(off_screen=True, window_size=size); pl.set_background("#eef1f3"); az, el = map(math.radians, view); d = np.array([math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)])
    for m, c in parts:
        q = m
        if cut:
            a, v, up = cut; n = np.zeros(3); n[a] = 1; o = n*v; lo, hi = m.bounds[2*a], m.bounds[2*a+1]
            if lo < v < hi:
                q = m.clip(normal=-n if up else n, origin=o); s = m.slice(normal=n, origin=o)
                import vtk; t = vtk.vtkContourTriangulator(); t.SetInputData(s.strip(max_length=100000)); t.Update(); f = pv.wrap(t.GetOutput())
                if f.n_cells: pl.add_mesh(f, color=c, ambient=.8, diffuse=.2)
                pl.add_mesh(s, color="black", line_width=1.5)
        pl.add_mesh(q, color=c, smooth_shading=False, ambient=.27, diffuse=.73, specular=.12); e = q.extract_surface().extract_feature_edges(feature_angle=30, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
        if e.n_points: pl.add_mesh(e, color="#20303a", line_width=1.1, opacity=.8)
    f = np.array(focus, float); pl.camera.position = f+d*1200; pl.camera.focal_point = f; pl.camera.up = (0, 0, 1) if abs(d[2]) < .999 else (0, 1, 0); pl.camera.parallel_projection = True; pl.camera.parallel_scale = R; pl.enable_anti_aliasing("ssaa"); pl.reset_camera_clipping_range(); im = Image.fromarray(pl.screenshot(return_img=True)); pl.close(); return im
def sheet(tiles, cols, name, fs=30):
    w, h = tiles[0][1].size; rows = math.ceil(len(tiles)/cols); im = Image.new("RGB", (w*cols, (h+fs+22)*rows), "white"); d = ImageDraw.Draw(im)
    for k, (t, p) in enumerate(tiles): x, y = (k % cols)*w, (k//cols)*(h+fs+22); im.paste(p, (x, y+fs+22)); d.text((x+14, y+9), t, fill="black", font=font(fs))
    im.save(f"{O}/{name}"); print(name, im.size)
def pose(m, tilt, d=0., roll=0., lift=0.):
    t = math.radians(tilt); R = np.array([[math.cos(t), 0, -math.sin(t)], [0, 1, 0], [math.sin(t), 0, math.cos(t)]]); r = math.radians(roll); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Q = np.eye(3)+math.sin(r)*K+(1-math.cos(r))*K@K; pv_ = A0-4.5*ax
    M = np.eye(4); M[:3, :3] = R@Q; M[:3, 3] = pv_-R@pv_+R@(A0-Q@A0)+d*(R@ax)+lift*(R@en); return m.transform(M, inplace=False)
up = pose(S, 0, roll=180)                                                                     # crank straight up
shot([(B, TEAL), (S, ORANGE)], (-52, 26), (62, 0, 44), 78, (1500, 1120)).save(O+"/overview.png"); print("overview.png")
shot([(B, TEAL), (S, ORANGE)], (-90, 0), (71, 0, 55), 60, (1700, 1000), (1, 0, True)).save(O+"/section.png"); print("section.png")
sheet([("1  Lower end into the socket, crank held steep", shot([(B, TEAL), (pose(S, 18, 24, 180), ORANGE)], (-52, 22), (64, 0, 77), 106, (900, 800))), ("2  Slide it down. Crank straight up, lower it into the clip", shot([(B, TEAL), (pose(S, 7, 0, 180), ORANGE)], (-52, 22), (64, 0, 77), 106, (900, 800))),
       ("3  Hold the plate, press between clip and crank: click", shot([(B, TEAL), (up, ORANGE)], (-52, 22), (64, 0, 77), 106, (900, 800)))], 3, "assembly.png", 28)
sheet([("From the front", shot([(B, TEAL)], (-52, 26), (66, 0, 38), 90)), ("From the crank side", shot([(B, TEAL)], (28, 22), (62, 0, 38), 80)), ("Top", shot([(B, TEAL)], (-90, 89.99), (61, 2, 0), 92)), ("Cut at the screw axis", shot([(B, TEAL)], (-90, 0), (61, 0, 45), 88, cut=(1, 0, True))),
       ("Clip: seat with rigid lips, behind it the two spring arms", shot([(B, TEAL)], (150, 38), (112, 0, 88), 20)), ("Socket for the lower end", shot([(B, TEAL)], (-20, 35), (-2, 0, 13), 23, cut=(1, -26, True))), ("Bowl, brook and level marks", shot([(B, TEAL)], (-100, 40), (60, 20, 42), 55, cut=(1, -22, True))), ("Hold-down plate for the second hand", shot([(B, TEAL)], (0, 55), (133, 2.5, 5), 34))], 4, "Becken.png")
sheet([("As printed", shot([(U, ORANGE)], (-55, 12), (0, 0, 98), 104, (640, 900))), ("Cut (the slicer hollows it)", shot([(U, ORANGE)], (-90, 0), (0, 0, 98), 104, (640, 900), (1, 0, True))), ("Lower end: journal and scoop", shot([(U, ORANGE)], (-20, 14), (0, 0, 22), 32)), ("Upper end: flats for the lock, drip nose", shot([(U, ORANGE)], (-75, 28), (0, 0, 143), 32)), ("Trough end from behind", shot([(U, ORANGE)], (150, 32), (0, 0, 138), 30))], 5, "Schraube.png")
