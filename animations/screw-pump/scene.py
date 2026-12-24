"""Film "The Archimedes Screw": how a turning screw carries pockets of water up. See storyboard.md for the idea of every shot and README.md for what is
calculated and what is simplified. No text in the picture, all words are in strings.json.

Every frame is a function of the time alone. The shapes of the water come from simulate.py (level surface in the tilted, turning helix)."""
import hashlib, math, os, shutil, subprocess
import bpy
import numpy as np
from mathutils import Matrix, Vector
import blender_common as bc
from blender_common import Track

ID = "screw-pump"
DURATION = 90.0
SAMPLES = 40
HERE = os.path.dirname(os.path.abspath(__file__)); K = bc.SCALE

# ---------------------------------------------------------------- shots
CUTS = [("s1", 0), ("s2", 9.5), ("s3", 18.5), ("s4a", 29.3), ("s4b", 35.3), ("s4c", 41.6), ("s5", 46.6), ("s6", 51.2), ("s7", 58.0), ("s8", 64.3), ("s9", 70.6), ("s10", 80.9)]
def shot(t): return [n for n, a in CUTS if t >= a - 1e-6][-1]
CUTVIEW = ("s3", "s4a", "s4c", "s5", "s6", "s7", "s8"); KITCUT = tuple(s for s in CUTVIEW if s != "s6")

def ease(u): u = min(max(u, 0), 1); return u * u * u * (u * (6 * u - 15) + 10)
def ramp_way(t, v0, v1, a, b):
    """Way covered since a, while the speed goes evenly from v0 to v1 between a and b."""
    T = b - a; u = min(max(t - a, 0), T); s = v0 * u + (v1 - v0) * u * u / (2 * T); return s + (v0 * (t - a) if t < a else v1 * (t - b) if t > b else 0)

def crank(t, s=None):
    """Crank angle phi of the kit in degrees, it grows in the lifting direction (clockwise seen from the crank)."""
    s = s or shot(t)
    if s in ("s1", "s2") or (s == "s3" and t < 18.8): return 180 + 86 * (min(t, 18.2) - 9.5) + ramp_way(max(t, 18.2), 86, 0, 18.2, 18.8)
    if s == "s3": return 954.
    if s == "s4a": return 954 + 360 * Track([(29.4, 0), (30.4, .1), (34.2, .9), (35.2, 1)], "flow")(t)
    if s == "s4b": return 1314 + 20 * (t - 35.3)
    if s == "s4c": return 1440 + ramp_way(t, 0, 300 / 4.4, 41.6, 42.8)
    if s == "s5": return 232 + 46 * (t - 46.6)
    if s == "s7": return 180 + ramp_way(t, 360, 720, 60.85, 61.15) - ramp_way(58., 360, 720, 60.85, 61.15)
    if s == "s8": return 170 + 125 * (t - 64.3)
    return 180.

# ---------------------------------------------------------------- places (mm, basin frame of the kit)
A0 = np.array([0, 0, 14.6]); Y = np.array([0, 1., 0]); LEAD, END = 36., 126.; BASIN = 26.9; FORM = 16.7      # pocket appears when its root is 16.7 mm up the axis
def axes(tilt): a = math.radians(tilt); return np.array([math.cos(a), 0, math.sin(a)]), np.array([math.sin(a), 0, -math.cos(a)])
AX, DN = axes(35)
def pose(phi, tilt=35):
    """Rotation matrix: part coordinates of the upright screw to the room."""
    ax, dn = axes(tilt); p = math.radians(phi); c, s = math.cos(p), math.sin(p); return np.array([dn, Y, ax]).T @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])
def polar(s, r, b, tilt=35, o=A0):
    """Point beside the axis: s mm along it, r mm away, b degrees round it (0 straight below, 90 to the back wall)."""
    ax, dn = axes(tilt); b = np.radians(np.asarray(b, float)); s, r = np.asarray(s, float), np.asarray(r, float); return o + ax * s[..., None] + r[..., None] * (np.cos(b)[..., None] * dn + np.sin(b)[..., None] * Y)
def matrix(R, o): return Matrix([[*map(float, R[i]), float(o[i] * K)] for i in range(3)] + [[0, 0, 0, 1]])

def water_data():
    """Meshes of simulate.py, calculated once and kept in the cache folder."""
    src = os.path.join(HERE, "simulate.py"); h = hashlib.sha1(open(src, "rb").read()).hexdigest()[:12]; os.makedirs(bc.CACHE, exist_ok=True); p = os.path.join(bc.CACHE, f"screw-pump-{h}.npz")
    if not os.path.exists(p):
        uv = next((u for u in (shutil.which("uv"), os.path.expanduser("~/.local/bin/uv"), "/opt/homebrew/bin/uv") if u and os.path.exists(u)), "uv"); env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}; tmp = p[:-4] + ".part.npz"
        subprocess.run([uv, "run", "--no-project", src, tmp], check=True, env=env); os.replace(tmp, p)
    return np.load(p)

# ---------------------------------------------------------------- helpers for the picture
def heavy(fn):
    """fn(t) for the pictures only, not while the anchors are written."""
    def f(t):
        if not bc._state["light"]: fn(t)
    bc.on_frame(f); return f

_shows = []
def only(obj, *shots, a=0, b=1e9): _shows.append((obj, set(shots), a, b)); return obj
def visible(t):
    s = shot(t)
    for o, S, a, b in _shows: o.hide_render = not (s in S and a - 1e-6 <= t < b - 1e-6)

def origin(obj, p):
    """Move the origin of an object to p (mm). Clear things are drawn in the order of the distance of their origins."""
    me = obj.data; n = len(me.vertices); v = np.empty(3 * n, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) - np.array(p) * K; me.vertices.foreach_set("co", v.ravel().astype(np.float32)); me.update(); obj.location = Vector(p) * K; return obj

def clear(tint, inner, edge, power=1.8, half=None):
    """Clear plastic without grain: only its nearest surface is drawn. half: horizontal direction (x, y), only the side of the axis facing there is shown."""
    m = bc.petg(tint, inner, edge); m.surface_render_method = "BLENDED"; m.use_transparency_overlap = False; m.name = "clear"
    mp = next(n for n in m.node_tree.nodes if n.type == "MAP_RANGE"); mp.name = "haze"
    if half is not None: _side(m, half, True)
    return m

def _side(m, d, front):
    """Show a material only on one side of the vertical plane through the axis of the screw."""
    N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; g, dot, cmp_, mul = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeVectorMath"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
    dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = (*d, 0); cmp_.operation = "GREATER_THAN" if front else "LESS_THAN"; cmp_.inputs[1].default_value = 0; mul.operation = "MULTIPLY"
    L.new(g.outputs["Position"], dot.inputs[0]); L.new(dot.outputs["Value"], cmp_.inputs[0]); L.new(cmp_.outputs[0], mul.inputs[0]); a = p.inputs["Alpha"]
    if a.links: L.new(a.links[0].from_socket, mul.inputs[1])
    else: mul.inputs[1].default_value = a.default_value
    L.new(mul.outputs[0], a)

def solid_water(color=bc.WATER, top="#8FD2FF", emit=.16):
    """Water of the pockets: opaque blue with a lighter surface, so that the flat level is the first thing to see."""
    m = bc.plastic(color, .12); N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; g, sep, st, mix = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMath"), N.new("ShaderNodeMix")
    st.operation = "GREATER_THAN"; st.inputs[1].default_value = .97; mix.data_type = "RGBA"; mix.inputs[6].default_value = bc._hex(color); mix.inputs[7].default_value = bc._hex(top); L.new(g.outputs["True Normal"], sep.inputs[0]); L.new(sep.outputs["Z"], st.inputs[0])
    L.new(st.outputs[0], mix.inputs[0]); L.new(mix.outputs[2], p.inputs["Base Color"]); L.new(mix.outputs[2], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit; return m

def flat(color):
    """Even colour without light, for drawn lines."""
    m, N, L, p = bc._new_mat("flat " + color); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = bc._hex(color); L.new(e.outputs[0], N["Material Output"].inputs[0]); m["clear"] = 1; return m

def campos(): return np.array(bpy.context.scene.camera.matrix_world.translation) / K

def drawn(name, n, fn, mat, shots, dash=None):
    """Drawn line that always lies on top of the picture: a ribbon close to the camera, exactly in front of its true place. fn(t) -> (points (n, 3), width in mm) or None.
    dash: number of points per dash and gap."""
    i = np.arange(n - 1); i = i[(i // dash) % 2 == 0] if dash else i; f = np.stack([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2], 1); near = .15
    def verts(t):
        r = fn(t) if shot(t) in shots else None
        if r is None: return np.zeros((2 * n, 3)) + (0, 0, -900)
        p, w = np.asarray(r[0], float), np.broadcast_to(np.asarray(r[1], float), (n,)); c = campos(); d = p - c; T = np.gradient(p, axis=0); u = np.cross(d, T); L = np.linalg.norm(u, axis=1); u = u / np.maximum(L, 1e-9)[:, None]
        return (c + near * np.stack([d - u * w[:, None] / 2, d + u * w[:, None] / 2], 1)).reshape(-1, 3)
    return only(bc.animated_mesh(name, verts, f, mat, shadow=False), *shots)

def line(a, b, n=2): return np.linspace(np.asarray(a, float), np.asarray(b, float), n)

def stream(name, n, fn, mat, shots, seg=12):
    """Round stream of water. fn(t) -> (path (n, 3), radius (n,)) or None."""
    k = np.arange(seg); l = (k + 1) % seg; f = np.vstack([np.stack([i * seg + k, i * seg + l, (i + 1) * seg + l, (i + 1) * seg + k], 1) for i in range(n - 1)]); a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    f = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]], np.stack([l, k, np.full(seg, n * seg)], 1), np.stack([k + (n - 1) * seg, l + (n - 1) * seg, np.full(seg, n * seg + 1)], 1)])
    def verts(t):
        r = fn(t) if shot(t) in shots else None
        if r is None: return np.zeros((n * seg + 2, 3)) + (0, 0, -900)
        p, w = np.asarray(r[0], float), np.asarray(r[1], float); T = np.gradient(p, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; u = np.cross(T, (.31, .87, .2)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(T, u)
        return np.vstack([(p[:, None] + w[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None])).reshape(-1, 3), p[:1], p[-1:]])
    return only(bc.animated_mesh(name, verts, f, mat), *shots)

def carve(geo, planes):
    """Split a part: inside of all planes (normal . x < at) and the rest."""
    inside, rest = geo, []
    for n, at in planes: rest.append(bc.clip(inside, [-x for x in n], -at, capped=False)[0]); inside = bc.clip(inside, n, at, capped=False)[0]
    out = rest[0]
    for r in rest[1:]: out = out + r
    return inside, out

def prism(xz, y0, y1, holes=None):
    """Outline in the x-z plane pulled along y."""
    p = np.array(xz, float); n = len(p); v = np.vstack([np.c_[p[:, 0], np.full(n, y0), p[:, 1]], np.c_[p[:, 0], np.full(n, y1), p[:, 1]]]); i = np.arange(n); j = (i + 1) % n
    seg = np.stack([i, j], 1); cv, cf = bc._cap(v[:n], seg, np.array([0, -1., 0])); side = np.vstack([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)])
    area = np.sum(p[i, 0] * p[j, 1] - p[j, 0] * p[i, 1])
    if area < 0: side = side[:, ::-1]
    return bc.Geo(np.vstack([v, cv, cv + (0, y1 - y0, 0)]), np.vstack([side, cf + 2 * n, cf[:, ::-1] + 2 * n + len(cv)]))

def ground_mat(top, side, z=.6):
    m = bc.plastic(side, .95); N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Coat Weight"].default_value = 0; g, sep, st, mix = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMath"), N.new("ShaderNodeMix")
    st.operation = "GREATER_THAN"; st.inputs[1].default_value = z; mix.data_type = "RGBA"; mix.inputs[6].default_value = bc._hex(side); mix.inputs[7].default_value = bc._hex(top)
    L.new(g.outputs["True Normal"], sep.inputs[0]); L.new(sep.outputs["Z"], st.inputs[0]); L.new(st.outputs[0], mix.inputs[0]); L.new(mix.outputs[2], p.inputs["Base Color"]); return m

# ---------------------------------------------------------------- camera
def camera():
    """Orbit camera with hard cuts between the shots. w: width of the picture at the target in mm."""
    def key(t, target, az, el, w, lens=55): return (t, (*target, az, el, w * lens / 36, lens))
    mid = lambda sr: tuple(A0 + AX * sr)
    whole = ((76, 0, 58), -90, 8, 306)
    T = {
        "s1": Track([key(0, (56, 0, 48), -104, 42, 275), key(10.6, (60, 0, 42), -60, 35, 218)]), "s2": Track([key(0, (56, 0, 48), -104, 42, 275), key(10.6, (60, 0, 42), -60, 35, 218)]),
        "s3": Track([key(18.5, (60, 0, 42), -60, 35, 218), key(20.6, *whole)]),
        "s4a": Track([key(0, *whole)]), "s4c": Track([key(0, *whole)]),
        "s4b": Track([key(35.3, mid(59.4), -75, 14, 160 * 36 / 55), key(41.6, mid(72.), -75, 14, 160 * 36 / 55)], "linear"),
        "s5": Track([key(0, (100, 0, 58), -90, 12, 118)]),
        "s6": Track([key(0, (62, 0, 41), -90, 20, 356)]),
        "s7": Track([key(0, (85, 0, 48), -90, 12, 156)]),
        "s8": Track([key(0, (78, 0, 58), -90, 28, 312)]),
        "s9": Track([key(70.6, (32, 0, 47), -60, 25, 356), key(80.9, (32, 0, 47), -50, 25, 356)], "linear"),
        "s10": Track([key(80.9, (66, 0, 50), -60, 22, 334), key(86.5, (66, 0, 50), -63, 22, 344)]),
    }
    o = bc.camera([(0, dict())])
    def upd(t):
        x, y, z, az, el, dist, f = T[shot(t)](t); a, e = math.radians(az), math.radians(el); v = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))); right = Vector((-math.sin(a), math.cos(a), 0))
        m = Matrix((right, v.cross(right), v)).transposed().to_4x4(); m.translation = Vector((x, y, z)) * K + v * dist * K; o.matrix_world = m; o.data.lens = f
    bc.on_frame(upd); upd(0)

# ---------------------------------------------------------------- flow at the upper end
class Pour:
    """Water that leaves the last pocket: rate at the lip, depth in bowl and brook. From the volumes of simulate.py and the crank angle, so it is exact in time."""
    SHOTS = ("s1", "s2", "s3", "s4a", "s4c", "s5", "s7", "s8"); V = 350.     # speed of the water in the brook in mm/s
    PHI = [240, 255, 270, 285, 300, 315, 330, 345, 360, 375, 390]; X = [110.6, 113.3, 114.0, 114.9, 115.5, 115.5, 115.5, 115.5, 115.4, 115.5, 115.5]; YY = [-4.1, 6.6, 7.7, 6.4, 1.7, -1.7, -.4, .4, -3.2, .7, -.4]; Z = [72.4, 72.2, 71.3, 69.9, 69.1, 69.2, 69.1, 69.1, 69.3, 69.1, 69.1]
    def __init__(self, d):
        self.phi, self.ml = d["pour_phi"], d["pour_ml"]; self.tab = {}; rate = -np.gradient(self.ml, self.phi); dt = 1 / 240; ends = dict(zip([n for n, _ in CUTS], [a for _, a in CUTS[1:]] + [DURATION]))
        for n, a in CUTS:
            if n not in self.SHOTS: continue
            t = np.arange(a - 3, ends[n] + .2, dt); p = np.array([crank(x, n) for x in t]); w = np.gradient(p, dt); q = np.interp((p - 240) % 360 + 240, self.phi, rate, right=0) * w
            k = np.exp(-np.arange(0, 1.2, dt) / .11); k = np.convolve(k, k)[:len(k)]; k /= k.sum(); self.tab[n] = (t, q, np.convolve(q, k)[:len(t)])
        dd = np.linspace(0, 9, 200); self.area = dd ** 2 / 2 + np.where(dd < 2.5, dd ** 2 / 2, 2.5 * dd - 3.125); self.dd = dd
    def q(self, t, n): T, q, _ = self.tab[n]; return np.interp(t, T, q)
    def depth(self, t, n): T, _, q = self.tab[n]; return np.interp(np.interp(t, T, q) * 1000 / self.V, self.area, self.dd)
    def lip(self, phi):
        p = (np.asarray(phi, float) - 240) % 360 + 240; return np.stack([np.interp(p, self.PHI, a) for a in (self.X, self.YY, self.Z)], -1)

def channel_path():
    """Bowl along the tower wall, corner, brook along the back wall (numbers from archimedische-schraube/build.py): points on the wall, direction inwards, height of the deepest line, widest water."""
    P = [(120.2, y, -1, 0, 44.66 + .1 * (15 - y), 15.) for y in np.arange(-10, 15, 1.)]
    for g in np.linspace(0, 90, 24): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); P.append((100.2 + 20 * c, 15 + 20 * s, -c, -s, 44.66 - 3.14 * g / 90, 15 - 6.7 * min(g / 25, 1)))
    P += [(x, 35, 0, -1, 34 + .1 * (x - 25), 8.3) for x in np.linspace(99, 25.2, 50)]; return np.array(P)

# ---------------------------------------------------------------- the kit
def kit(D):
    screw = bc.stl("archimedische-schraube/stl/Schraube.stl").move(.8074, .1534, -7); basin = bc.stl("archimedische-schraube/stl/Becken.stl").move(65.966, 3.188, -1.2)
    low, top = bc.clip(screw, (0, 0, 1), 127, capped=False)[0], bc.clip(screw, (0, 0, -1), -127, capped=False)[0]; yellow, ycut, white, wcut = bc.plastic("yellow"), bc.cut_face("yellow"), bc.plastic("white"), bc.cut_face("white")
    amber = bc._hex("#D9820F"); bc._set(next(x for x in ycut.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), color=amber, emit=amber)  # clean amber: the shared mix with navy turns yellow into brown
    plane = Track([(18.7, -25.), (20.4, 0.)])               # cut plane: everything with a smaller y is taken away
    swept = lambda t: shot(t) == "s3" and t < 20.4

    # ---- screw: whole, or lower part cut anew for every frame because the plane stays in the room
    whole = only(bc.add("screw", screw, yellow), "s1", "s2"); part = only(bc.add("screw cut", low, yellow), *CUTVIEW); part.data.materials.append(ycut); shaft = only(bc.add("crank", top, yellow), *CUTVIEW)
    view = (math.cos(math.radians(-75)), math.sin(math.radians(-75))); shell = only(bc.add("screw clear", screw, clear("#FFD75E", .10, .85, half=view)), "s4b"); my = bc.plastic("yellow"); _side(my, view, False); behind = only(bc.add("screw behind", screw, my, shadow=False), "s4b")
    core = only(bc.add("core", bc.cylinder(11.04, 1, 126, seg=96), yellow), "s4b"); last = [None]
    def turn(t):
        s = shot(t); tilt = TILT(t) if s == "s6" else 35; R = pose(crank(t), tilt); M = matrix(R, A0)
        for o in (whole, part, shaft, shell, behind, core): o.matrix_world = M
        if s not in CUTVIEW: return
        at = -plane(t) if s == "s3" else 0.; key = (round(crank(t) % 360, 4), round(at, 4))
        if key != last[0]: last[0] = key; p = math.radians(crank(t)); g, first = bc.clip(low, (math.sin(p), -math.cos(p), 0), at); bc._fill(part.data, g, first)
    heavy(turn)

    # ---- basin. front: the part that fades in shot 2, brook: the part that is clear in shots 5 and 7
    front, back = carve(basin, [((0, 1, 0), -12), ((0, 0, -1), -.4)])
    o = only(bc.add("basin back", back, white), "s1", "s2", "s3", b=20.4); bc.cut(o, (0, -1, 0), lambda t: 40. if t < 18.7 else -plane(t), wcut)
    fm = clear("#D6DADD", .25, .8); haze = fm.node_tree.nodes["haze"]; fade = Track([(9.5, 1.), (10.4, 0)]); gone = Track([(18.5, 1.), (19.0, 0)])
    o = only(bc.add("basin front", front, fm), "s1", "s2", "s3", b=19.0); origin(o, (60, -60, 40)); o.visible_shadow = False
    def f(t): k = fade(t); haze.inputs[3].default_value = (.1 + .9 * k) * gone(t); haze.inputs[4].default_value = (.6 + .4 * k) * gone(t)
    bc.on_frame(f)
    half, first = bc.clip(basin, (0, -1, 0), 0)
    def cutaway(name, geo, k): o = bc.add(name, geo, white); o.data.materials.append(wcut); bc._fill(o.data, geo, k); return o
    only(cutaway("basin cut", half, first), "s3", "s4a", "s4c", "s8", a=20.4)
    lip, rest = carve(basin, [((-1, 0, 0), -24.6), ((1, 0, 0), 101), ((0, -1, 0), -24.6), ((0, 1, 0), 32.45), ((0, 0, -1), -30)]); half2, first2 = bc.clip(rest, (0, -1, 0), 0)
    only(cutaway("basin cut open brook", half2, first2), "s5", "s7"); only(bc.add("brook clear", lip, clear("#E8EEF2", .10, .7)), "s5", "s7").visible_shadow = False

    # ---- water in the basin, level held at 26.9 mm. Its flat surface also runs through the open turns of the screw
    c = [(x + 19.7 * math.cos(a), y + 19.7 * math.sin(a)) for x, y, a0 in ((100.2, 15, 0), (0, 15, 90), (0, -10, 180), (100.2, -10, 270)) for a in np.radians(np.linspace(a0, a0 + 90, 16))]; n = len(c); i = np.arange(n); j = (i + 1) % n
    v = np.vstack([np.c_[c, np.full(n, .4)], np.c_[c, np.full(n, BASIN)]]); f = np.vstack([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1), np.stack([np.zeros(n - 2, int), i[2:], i[1:-1]], 1), np.stack([np.full(n - 2, n), n + i[1:-1], n + i[2:]], 1)]); pool = bc.Geo(v, f)
    wm = bc.water(inner=.34); hz = wm.node_tree.nodes["haze"].inputs[3]; w = only(bc.add("basin water", pool, wm, angle=20), "s1", "s2", *KITCUT); origin(w, (0, 0, 0)); lw = [None]
    w.visible_shadow = False                                # shadows of clear water are sampled at random: the basin floor would flicker
    def fw(t):
        hz.default_value = Track([(9.5, .34), (10.4, .16), (18.5, .16), (20.2, .86)])(t); at = 40. if t < 18.7 else (-plane(t) - .45 if swept(t) else -.45)
        if at != lw[0]: lw[0] = at; g, k = bc.clip(pool, (0, -1, 0), at); bc._fill(w.data, g, angle=20)
    heavy(fw)

    # ---- pockets
    mesh = lambda n: bc.Geo(D[n + "_v"], D[n + "_f"]); full = mesh("full"); fullhalf = mesh("tilt0"); blue, light = solid_water(), solid_water("#62C1FF", "#C4E9FF", .42); slots = []
    for k in range(4): o = only(bc.add(f"pocket {k}", full, blue), "s1", "s2", "s3", "s4a", "s4b", "s4c", "s5", "s7", "s8"); slots.append([o, None])
    tilted = [only(bc.add(f"tilted pocket {k}", fullhalf, blue), "s6") for k in range(3)]; lt = [None]
    MARK = {"s4a": 59.4 - 95.4, "s8": 0.}                   # the pocket that is followed: root position minus phi / 10
    def pockets(t):
        s = shot(t)
        if s == "s6":
            i = int(round((TILT(t) - 35) / .25)); g = mesh(f"tilt{i}")
            for k, o in enumerate(tilted):
                if i != lt[0]: bc._fill(o.data, g)
                o.location = Vector(A0 + axes(TILT(t))[0] * (18 + 36 * k)) * K
            lt[0] = i; return
        if s in ("s9", "s10"): return
        base = crank(t) / 10; k0 = math.ceil((FORM - base) / LEAD)
        for o, _ in slots: o.hide_render = True
        for k in range(k0, k0 + 4):
            sr = base + LEAD * k
            if sr >= 111: continue
            slot = slots[k % 4]; o = slot[0]; o.hide_render = False; o.location = Vector(A0 + AX * sr) * K; iscut = s in CUTVIEW and s != "s3" or s == "s3" and not swept(t)
            if sr <= 96: name = "tilt0" if iscut else "full"
            else: name = ("pourhalf" if iscut else "pour") + str(int(np.clip(round((sr * 10 - 720 - 240) / 1.5), 0, 100)))
            if swept(t): name += f"|{-plane(t) - .25:.3f}"
            m = light if s in MARK and abs(sr - base - MARK[s]) < 1 else blue
            if slot[1] != (name, m): slot[1] = (name, m); g = mesh(name.split("|")[0]); g = bc.clip(g, (0, -1, 0), float(name.split("|")[1]))[0] if "|" in name else g; bc._fill(o.data, g); o.data.materials[0] = m
    heavy(pockets)
    lm = next(n for n in light.node_tree.nodes if n.type == "MIX"); lp = light.node_tree.nodes["Principled BSDF"]; hx = lambda c: np.array(bc._hex(c))
    def glow_up(t):                                         # the followed pocket gets lighter softly, not at once
        u = Track([(29.3, 0), (30.0, 1)])(t) if shot(t) == "s4a" else 1.; lm.inputs[6].default_value = tuple(hx(bc.WATER) * (1 - u) + hx("#62C1FF") * u); lm.inputs[7].default_value = tuple(hx("#8FD2FF") * (1 - u) + hx("#C4E9FF") * u); lp.inputs["Emission Strength"].default_value = .16 + .26 * u
    bc.on_frame(glow_up)

    # ---- pouring, bowl, brook
    P = Pour(D); wet = solid_water(); cutshots = ("s3", "s4a", "s4c", "s5", "s7", "s8")
    def fall(t):
        n = shot(t); tau = np.linspace(-.012, .066, 14); T = t - np.maximum(tau, 0); q = P.q(T, n); p = P.lip([crank(x, n) for x in T]); u = np.maximum(tau, 0)
        p = p + np.stack([np.where(tau < 0, 420 * tau, 60 * tau), 0 * tau, -9810 / 2 * u ** 2], 1); r = np.minimum(np.sqrt(np.maximum(q, 0) * 1000 / (np.pi * (150 + 9810 * u))), 2.4); r[q < .12] = 0; r = r * np.interp(tau, [-.012, .004], [.3, 1])
        if q.max() < .12: return None
        on = p[r > 0, 2]; r = r * np.clip(((np.ptp(on) if len(on) else 0) - 9) / 7, 0, 1)   # the last bit of a stream gets thin and leaves no spike
        p[:, 2] -= 1.1 * r
        if n in cutshots: p[:, 1] = np.maximum(p[:, 1], r + .5)
        for _ in range(2): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
        return p, r
    stream("pour", 14, fall, wet, P.SHOTS)
    C = channel_path(); way = np.r_[0, np.cumsum(np.hypot(*np.diff(C[:, :2], axis=0).T))]; way = np.maximum(way - 12, 0); m = len(C)
    def chan(t):
        n = shot(t)
        if n not in P.SHOTS: return np.zeros((m * 5, 3)) + (0, 0, -900)
        d = P.depth(t - .06 - way / P.V, n); d = np.where(d < .5, -.8, d); c = C.copy()
        if n in cutshots: c[:, 1] = np.maximum(c[:, 1], .3)
        u0, u1 = np.maximum(2.5 - np.maximum(d, 0), .12), np.minimum(2.5 + np.maximum(d, 0), c[:, 5]); lift = .15
        sec = [(u0, d + lift), (u0, np.maximum(2.5 - u0, 0) * (d > 0) + lift + np.minimum(d, 0)), (0 * u0 + 2.5, 0 * d + lift + np.minimum(d, 0)), (u1, np.minimum(u1 - 2.5, np.maximum(d, 0)) + lift + np.minimum(d, 0)), (u1, d + lift)]
        return np.stack([np.stack([c[:, 0] + c[:, 2] * u, c[:, 1] + c[:, 3] * u, c[:, 4] + z], 1) for u, z in sec], 1).reshape(-1, 3)
    k = np.arange(5); l = (k + 1) % 5; f = np.vstack([np.stack([i * 5 + k, (i + 1) * 5 + k, (i + 1) * 5 + l, i * 5 + l], 1) for i in range(m - 1)] + [[[0, 1, 2, 3], [3, 4, 0, 0]]]).tolist()
    f = np.array([q if len(set(q)) == 4 else q for q in f]); tri = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 2] != tri[:, 0])]
    o = only(bc.animated_mesh("brook", chan, tri, wet), *P.SHOTS); o.data.polygons.foreach_set("use_smooth", np.zeros(len(tri), bool))
    def end(t):
        n = shot(t); tau = np.linspace(0, .042, 8); d = P.depth(t - .06 - way[-1] / P.V - tau, n)
        if d.max() < .3: return None
        return np.stack([25.6 - 330 * tau, 0 * tau + 32.4, 34.2 + d * .5 - 9810 / 2 * tau ** 2], 1), np.where(d < .25, 0, np.minimum(d * .62, 2.6))
    stream("brook end", 8, end, wet, P.SHOTS)
    drops(P, wet, cutshots)

    # ---- black dots on the wall of the trough: they go in circles, the water does not
    a = np.arange(-180, 1260, 30.); s = LEAD * a / 360 + 18; keep = (s > 20) & (s < 118)      # below 20 mm the trough has no wall yet
    a, s = a[keep], s[keep]; tv, tf = bc._ico(3); black = bc.plastic("#111317", .5)
    def dots(t):
        n = shot(t); size = Track([(29.3, 0), (30.0, 1)])(t) if n == "s4a" else 1.
        if n not in ("s4a", "s4b", "s4c", "s5", "s7", "s8"): return np.zeros((len(a) * len(tv), 3)) + (0, 0, -900)
        p = polar(s, np.full(len(s), 22.37), a - crank(t)); r = 1.75 * size * (np.ones(len(s)) if n == "s4b" else np.clip(p[:, 1] / 1.75, 0, 1) * np.clip((p[:, 2] - BASIN) / 2, 0, 1)); return (p[:, None] + r[:, None, None] * tv[None]).reshape(-1, 3)
    only(bc.animated_mesh("wall dots", dots, (tf[None] + (np.arange(len(a)) * len(tv))[:, None, None]).reshape(-1, 3), black), "s4a", "s4b", "s4c", "s5", "s7", "s8")
    return dict(P=P, black=black)

def drops(P, mat, cutshots):
    """Drops: small splashes where the water lands in the bowl, and the water that misses it. Share that falls back into the basin: 19 % at one turn per second, 35 % at two
    (water simulation in archimedische-schraube/checks/results.txt). The paths of the single drops are drawn, their fall is exact."""
    F = round(DURATION * bc.FPS); N = 260; X = np.full((F, N, 3), np.nan, np.float32); R = np.zeros((F, N), np.float32); rng = np.random.default_rng(7); ends = dict(zip([n for n, _ in CUTS], [a for _, a in CUTS[1:]] + [DURATION]))
    def throw(t0, p, v, r, bottom, n, end):
        f0 = max(math.ceil(t0 * bc.FPS), 1); free = np.flatnonzero((R[f0 - 1:f0 + 12] == 0).all(0))
        if not len(free): return
        slot = free[0]
        for f in range(f0, F):
            u = f / bc.FPS - t0; q = p + v * u + np.array([0, 0, -9810 / 2 * u * u])
            if q[2] < bottom(q) or q[0] > 118.6 or f / bc.FPS >= end - 1e-6: break
            X[f, slot] = q; R[f, slot] = r
    for n, a in CUTS:
        if n not in P.SHOTS: continue
        T, q, _ = P.tab[n]; T, q = T[::4], q[::4]; dt = T[1] - T[0]; back = splash = 0.
        for t, x in zip(T, q):
            if t < a - .3 or t > ends[n] or x < .1: continue
            w = (crank(t + .01, n) - crank(t - .01, n)) / .02 / 360; share = np.interp(w, [.4, 1, 2], [0, .19, .35]); splash += x * dt * 7; back += x * dt * share / .012; land = P.lip(crank(t, n)) + (3.5, 0, 0)
            if n in cutshots: land[1] = max(land[1], 2.5)
            while splash > 1:
                splash -= 1; p = land + (rng.normal(0, 1.5), rng.normal(0, 1.5), 0); p[2] = 45 + (120.2 - p[0]) * .9; v = np.array([rng.normal(-40, 70), rng.normal(60, 90), rng.uniform(150, 330)])
                if n in cutshots: v[1] = abs(v[1])
                throw(t + .06, p, v, rng.uniform(.45, .85), lambda q: 43.5 + max(120.2 - q[0], 0) * .95 if q[0] > 105 else BASIN, n, ends[n])
            while back > 1:                                 # 0.012 ml each, over the free edge of the bowl at x = 105.8
                back -= 1; p = np.array([rng.uniform(103.5, 107), rng.uniform(1.5, 15), rng.uniform(54.5, 57.5)]); v = np.array([rng.uniform(-420, -40), rng.uniform(-20, 90), rng.uniform(-80, 260)]); throw(t + rng.uniform(.05, .11), p, v, rng.uniform(.65, 1.25), lambda q: BASIN - 1, n, ends[n])
    only(bc.animated_points("drops", X, R, streak=.35, detail=2, mat=mat, jump=80), *P.SHOTS)

# ---------------------------------------------------------------- drawn helpers of the shots with the kit
INK = "#22303E"
def notes(D, W):
    ink, white = flat(INK), flat("#FFFFFF"); full = D["tilt0_v"]; face = full[full[:, 1] < .26]; surf = face[face[:, 2] > face[:, 2].max() - .05]; X0, X1 = surf[:, 0].min(), surf[:, 0].max(); level = float(D["full_W"])
    # S2: ring of the dot, line of the ball
    SD, AD = 72., 180.; DOT = lambda t, r=23.: polar(SD, r, AD - crank(t))                      # half a turn round, so that it is in view when its caption starts
    dot = only(bc.add("dot", bc.lathe([(0, -2.6), *[(2.6 * math.cos(x), 2.6 * math.sin(x)) for x in np.linspace(-1.4, 1.4, 16)], (0, 2.6)], 32), W["black"]), "s2", "s3", b=18.8); bc.place(dot, lambda t: DOT(t), scale=lambda t: max(.01, Track([(9.5, 0), (9.95, 1)])(t) * Track([(18.4, 1), (18.8, 0)])(t)))
    BALL = lambda t: A0 + AX * (crank(t) / 10) + (24, -10, 4.5); ball = only(bc.add("ball", bc.lathe([(2.9 * math.cos(x), 2.9 * math.sin(x)) for x in np.linspace(-1.57, 1.57, 24)], 40), bc.plastic("#8F5BE8", .35)), "s2", "s3", b=19.2); bc.place(ball, BALL, scale=Track([(9.5, .01), (9.95, 1), (18.6, 1), (19.1, .01)]))
    grow = Track([(9.6, 0), (10.2, 1)]); shrink = Track([(18.4, 1), (18.8, 0)])
    def ring(front):
        def f(t):
            b = -np.linspace(0, 360, 240); p = polar(np.full(240, SD), np.full(240, 23.), b); d = campos() - p; n = p - (A0 + AX * SD); see = (d * n).sum(1) > 0; return p, np.where((see == front) & (-b <= crank(t) - AD), (1.0 if front else .7) * grow(t) * shrink(t), 0)
        return f
    drawn("ring", 240, ring(True), ink, ("s2", "s3")); drawn("ring behind", 240, ring(False), ink, ("s2", "s3"), dash=4)
    drawn("ball line", 40, lambda t: (line(A0 + AX * 18 + (24, -10, 4.5), BALL(t) - AX * 3.0 * min(1, (t - 9.5) * 2), 40), 1.0 * grow(t) * shrink(t)), white, ("s2", "s3"))
    # S3: level lines, then the lowest point of every pocket
    for k, sr in enumerate((None, 23.4, 59.4, 95.4)):
        o = A0 + AX * (sr or 0); z = BASIN if sr is None else o[2] + level; x0, x1 = (-20, 120) if sr is None else (o[0] + X0 - 7, o[0] + X1 + 9); on = Track([(20.6 + .65 * k, 0), (21.5 + .65 * k, 1)]); off = Track([(29.3, 1), (29.8, 0)])
        drawn(f"level {k}", 2, lambda t, x0=x0, x1=x1, z=z, on=on, off=off: (line((x0, 0, z), (x0 + (x1 - x0) * on(t), 0, z)), .75 * off(t)) if on(t) > .01 and off(t) > .01 else None, ink, ("s3", "s4a"))
    LOW = lambda sr: A0 + AX * (sr + 12.52) + DN * 21.6
    def low(k):
        def f(t):
            size = Track([(24.2 + .25 * k, 0), (24.7 + .25 * k, 1)])(t); sr = crank(t) / 10 + LEAD * (k - 3 if shot(t) == "s4a" or shot(t) == "s3" else k - 4)
            if size < .01 or sr < FORM or sr > 100: return None
            tip = LOW(sr); return line(tip + (0, 0, 6.2 * size), tip, 2), [6.0 * size, .05]
        return f
    for k in range(5): drawn(f"lowest {k}", 2, low(k), white, ("s3", "s4a", "s4c"))
    bc.anchor("pocket_mid_lowest", LOW(59.4))
    # S4a: outline of the start, step between the old and the new surface
    sec = D["section"]; h = lambda p: p[1] * AX[2] + p[0] * DN[2]; q = []
    for p0, p1 in zip(sec, np.roll(sec, -1, 0)):
        if h(p0) <= level: q.append(p0)
        if (h(p0) <= level) != (h(p1) <= level): u = (level - h(p0)) / (h(p1) - h(p0)); q.append(p0 + u * (p1 - p0))
    q = np.array(q + [q[0]]); pt = A0 + AX * (59.4 + q[:, 1:2]) + DN * q[:, :1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pt, axis=0), axis=1))]; u = np.linspace(0, s[-1], 121); pt = np.stack([np.interp(u, s, pt[:, k]) for k in range(3)], 1)
    vis = Track([(29.5, 0), (30.1, 1)]); drawn("start", 121, lambda t: (pt, .8 * vis(t)), white, ("s4a",), dash=3); z0 = A0[2] + AX[2] * 59.4 + level; XB = lambda t: (A0 + AX * (crank(t) / 10 - 36))[0] + X1 + 7; Z1 = lambda t: A0[2] + AX[2] * (crank(t) / 10 - 36) + level
    drawn("old level", 2, lambda t: (line(((A0 + AX * 59.4)[0] + X0, 0, z0), (XB(t) + 3, 0, z0)), .7 * vis(t)), ink, ("s4a",))
    drawn("new level", 2, lambda t: (line((XB(t) - 7 - 3, 0, Z1(t)), (XB(t) + 3, 0, Z1(t))), .7 * vis(t)), ink, ("s4a",)); measure("step", lambda t: ((XB(t), 0, z0), (XB(t), 0, Z1(t))) if Z1(t) - z0 > .6 else None, ink, ("s4a",))
    bc.anchor("lift_mark", lambda t: (XB(t), 0, (z0 + Z1(t)) / 2))
    bc.anchor("pour_point", lambda t: W["P"].lip(np.clip((crank(t) - 240) % 360 + 240, 240, 390)) * (1, 0, 1) + (1, 0, -1))
    # S8: weight, push, height
    MID = lambda t: A0 + AX * (crank(t) / 10 + 14.5) + DN * 15.5; on = lambda t: ease((t - 64.5) / .5) * (shot(t) == "s8"); r, s1 = 18., 193.
    HAND = lambda t: polar(s1, r, -crank(t)); DIR = lambda t: polar(0., 1., -crank(t) - 90) - A0
    bc.arrow("weight", lambda t: MID(t) + (0, -4, 6), lambda t: np.array([0, 0, -24.]) * on(t), width=3.2); bc.arrow("push", lambda t: HAND(t) - DIR(t) * 2, lambda t: DIR(t) * 9.7 * on(t), width=3.2)
    drawn("hand circle", 90, lambda t: (polar(np.full(90, s1), np.full(90, r), np.linspace(0, 360, 90)), .55 * on(t)), ink, ("s8",), dash=2)
    bc.anchor("weight_arrow", lambda t: MID(t) + (0, -4, -16)); bc.anchor("hand_arrow", lambda t: HAND(t) + DIR(t) * 6)
    XH = 137.; drawn("height low", 2, lambda t: (line((118, 0, BASIN), (XH + 4, 0, BASIN)), .8 * on(t)), ink, ("s8",)); drawn("height high", 2, lambda t: (line((114, 0, 72.4), (XH + 4, 0, 72.4)), .8 * on(t)), ink, ("s8",))
    measure("height", lambda t: ((XH, 0, BASIN), (XH, 0, BASIN + (72.4 - BASIN) * on(t))) if on(t) > .02 else None, ink, ("s8",)); bc.anchor("height_mark", (XH, 0, (BASIN + 72.4) / 2))

def measure(name, ends, mat, shots, width=.9):
    """Thin line with a small arrow head at both ends, for lengths."""
    def f(t):
        e = ends(t)
        if e is None: return None
        a, b = np.array(e[0], float), np.array(e[1], float); L = np.linalg.norm(b - a); d = (b - a) / L; h = min(3.4, L * .4); return np.array([a, a + d * h, a + d * (h + 1e-3), b - d * (h + 1e-3), b - d * h, b]), [.02, h * .8, width, width, h * .8, .02]
    drawn(name, 6, f, mat, shots)

# ---------------------------------------------------------------- S4b: water and wall
def slip(D):
    """Tracers in the middle pocket: at the front wall they are dragged up for a short way, then they slide back along the surface. Drawn closed loops, no measured speeds."""
    rng = np.random.default_rng(3); n = 90; F = round((41.6 - 35.3) * bc.FPS) + 1; level = float(D["full_W"]); s0, c0 = AX[2], -DN[2]; P = np.zeros((F, n, 3), np.float32)
    hi = rng.uniform(-112, -42, n); lo = rng.uniform(12, 48, n); lane = rng.uniform(0, 1, n); u0 = rng.uniform(0, 1, n); per = (lo - hi) / 20 * 1.9
    for f in range(F):
        t = 35.3 + f / bc.FPS; u = (u0 + (t - 35.3) / per) % 1; sr = crank(t, "s4b") / 10 - 72.; up = u < .55; w = np.where(up, u / .55, (u - .55) / .45); w = w * w * (3 - 2 * w) * .3 + w * .7; b = np.where(up, lo + (hi - lo) * w, hi + (lo - hi) * w)
        cb = np.cos(np.radians(b)); sh = LEAD * b / 360; top = lambda r: (level + r * cb * c0) / s0 - sh              # place along the axis where the surface is, at radius r
        rw = np.full(n, 21.45); sw = np.minimum(13.2 + 9 * lane, top(rw) - .5); rs = 14.5 + 5.5 * lane; ss = np.minimum(top(rs) + .1, 27.5); k = np.clip(np.minimum(u, np.abs(u - .55)) / .07, 0, 1); k = np.where(u > .93, np.clip((1 - u) / .07, 0, 1), k); k = k * k * (3 - 2 * k) * .5 + .5
        r = np.where(up, rs + (rw - rs) * k, rw + (rs - rw) * k); s = np.where(up, ss + (sw - ss) * k, sw + (ss - sw) * k); s = np.minimum(s, top(r) + .1); P[f] = polar(sr + s + sh, r, b)
    only(bc.animated_points("tracers", P, .62, streak=0, start=35.3, colors=("#FFFFFF", "#FFFFFF"), emit=.5, detail=2), "s4b")

# ---------------------------------------------------------------- S6: too steep
TILT = Track([(53.3, 35.), (53.85, 45.), (55.65, 45.), (56.15, 55.)])
def steep(D):
    g = bc.plastic("graphite"); FL = -20.; wood = bc.plastic("#C9CED3", .6)
    only(bc.add("post", bc.box((-4.5, -20, FL + 2), (4.5, -15, 14.6)) + bc.cylinder(4.5, 14.9, 20.1).rotate(x=90).move(0, 0, 14.6), g), "s6"); only(bc.add("pin", bc.cylinder(2.2, .2, 16).rotate(x=90).move(0, 0, 14.6), bc.metal()), "s6")
    only(bc.add("base", bc.box((-42, -26, FL), (128, 34, FL + 2)), g), "s6")
    ring = bc.lathe([(7.3, 130.5), (10.5, 130.5), (10.5, 135.5), (7.3, 135.5), (7.3, 130.5)], 64); ring = only(bc.add("ring clamp", ring, g), "s6"); arm = only(bc.add("clamp arm", bc.cylinder(2.4, -30, -9.8).rotate(x=90), g), "s6")
    foot = np.array([98, 27, FL + 2.]); lower = only(bc.add("leg", bc.cylinder(3.6, 0, 78), g), "s6"); upper = only(bc.add("leg inside", bc.cylinder(2.3, -84, 0), bc.metal()), "s6")
    only(bc.add("foot", bc.box((90, 21, FL + 1.9), (106, 33, FL + 7)), g), "s6")
    def f(t):
        if shot(t) != "s6": return
        T = TILT(t); R = pose(0, T); ring.matrix_world = matrix(R, A0); p = A0 + axes(T)[0] * 133; arm.location = Vector(p) * K; q = p + (0, 27, 0); d = Vector(q - foot).normalized(); rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        for o, x in ((lower, foot), (upper, q)): m = rot.copy(); m.translation = Vector(x) * K; o.matrix_world = m
    bc.on_frame(f)
    # dish for the water that runs out at the bottom
    cx, cy = -10., 9.; only(bc.add("dish", bc.lathe([(0, FL + 2), (22, FL + 2), (26, FL + 9), (24.6, FL + 9), (21, FL + 3.5), (0, FL + 3.5)], 96, (cx, cy, 0)), bc.plastic("white")), "s6")
    # water that no longer fits: from the crest round the back of the core into the next turn, at the lowest place of the trough
    B = np.radians(np.linspace(-181, -338, 40)); sec = np.array(D["section"]); wet = solid_water(); vol, tilts = D["tilt_ml"], D["tilts"]; tt = np.arange(51.2, 58.3, 1 / 240); lost = -np.gradient(np.interp([TILT(x) for x in tt], tilts, vol), 1 / 240); ker = np.exp(-np.arange(0, 3, 1 / 240) / .34); ker /= ker.sum(); rate = np.convolve(lost, ker)[:len(tt)]
    dense = np.vstack([line(a, b, 12)[:-1] for a, b in zip(sec, np.roll(sec, -1, 0))])
    def path(k, t):
        T = math.radians(TILT(t)); h = lambda b: (dense[:, 1] * math.sin(T) - dense[:, 0] * math.cos(b) * math.cos(T)); q = np.array([(lambda w: (w[:, None] * dense).sum(0) / w.sum())(np.exp(-(lambda e: e - e.min())(h(b)) / .35)) for b in B])
        return polar(18 + 36 * k + q[:, 1] + 36 * np.degrees(B) / 360, q[:, 0] + .9, np.degrees(B), TILT(t)), 18 + 36 * k + q[:, 1] + 36 * np.degrees(B) / 360
    size = lambda k, t: min(math.sqrt(max(float(np.interp(t, tt, rate)), 0) * (3 - k) * 1000 / (np.pi * 200)), 3.0)
    for k in (1, 2):
        def run(t, k=k):
            r = size(k, t)
            if r < .35: return None
            p, _ = path(k, t); return p, np.full(len(p), r)
        stream(f"run back {k}", 40, run, wet, ("s6",))
    pale = flat("#D8F1FF")
    for k in (1, 2):
        def hidden(t, k=k):
            r = size(k, t)
            if r < .35: return None
            p, _ = path(k, t); u = np.linspace(2, 39, 90); p = np.stack([np.interp(u, np.arange(40), p[:, c]) for c in range(3)], 1); w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
            top = float(D[f"tilt{int(round((TILT(t) - 35) / .25))}_v"][:, 2].max()) + (A0 + axes(TILT(t))[0] * (18 + 36 * (k - 1)))[2]
            return p, np.where(((w - 26 * t) % 5.2 < 3.3) & (p[:, 2] > top), min(1.5, r * .7), 0)
        drawn(f"hidden way {k}", 90, hidden, pale, ("s6",))
    def out(t):
        r = size(0, t)
        if r < .35: return None
        p, s = path(0, t); i = int(np.argmax(s < .3)) or len(s) - 1; e = p[i] - axes(TILT(t))[0] * .8; j = np.linspace(0, i, 18); on = np.stack([np.interp(j, np.arange(len(p)), p[:, c]) for c in range(3)], 1); z = np.linspace(0, 1, 22); fall = np.stack([e[0] - 2.5 * np.sqrt(z), 0 * z + e[1], e[2] + (FL + 5 - e[2]) * z], 1); return np.vstack([on, fall]), np.r_[np.full(18, r), r * (1 - .45 * z)]
    stream("run out", 40, out, wet, ("s6",)); total = np.cumsum(rate) / 240 * 3
    disc = only(bc.add("dish water", bc.cylinder(23.2, 0, 1.2, (cx, cy), 96, .02), wet), "s6"); bc.place(disc, lambda t: (0, 0, FL + 3.7 + np.interp(t, tt, total) / 18.4 * 4))
    # angle
    ink = flat(INK); R = 141.; drawn("flat line", 90, lambda t: (line(A0 + (6, 0, 0), A0 + (R + 8, 0, 0), 90), .8), ink, ("s6",), dash=2); arc = lambda a: A0 + R * np.stack([np.cos(a), 0 * a, np.sin(a)], -1)
    drawn("tilt arc", 60, lambda t: (arc(np.linspace(0, math.radians(TILT(t)) - .03, 60)), 1.2), ink, ("s6",)); drawn("tilt tip", 2, lambda t: (arc(np.radians([TILT(t) - 2.2, TILT(t)])), [5., .05]), ink, ("s6",))
    bc.anchor("tilt_angle", lambda t: arc(np.array(math.radians(TILT(t) * .5))))

# ---------------------------------------------------------------- S9: the big ones (model scale 20 mm = 1 m)
def bigphi(t): return ramp_way(t, 144, -144, 76.0, 77.0) - ramp_way(70.6, 144, -144, 76.0, 77.0) + 60
def big(D):
    B0, L = np.array([-38., 0, 15.]), 150.; ax, dn = axes(30); W = float(D["big_W"]); reach = float(D["big_reach"]); ZL, ZU = 18., B0[2] + (L - reach) * ax[2] + W; form = (ZL - B0[2] - W) / ax[2]; BOT = -16.
    earth, conc = ground_mat("#7DBB62", "#8D7862"), bc.plastic("#B4B9BC", .85); q = lambda s, n: (B0[0] + ax[0] * s - dn[0] * n, B0[2] + ax[2] * s - dn[2] * n)       # n: up from the axis
    slope = lambda z, n: q((z - q(0, n)[1]) / ax[2], n); hill = [(-112, BOT), (178, BOT), (178, 88), (127, 88), (127, 68), (93, 68), (93, 88), slope(88, -5), slope(-8, -5), (-78, -8), (-78, 25), (-112, 25)]
    low = [(-112, BOT), (178, BOT), (178, 88), (127, 88), (127, 68), (100, 68), (90, 60), slope(56, -27.9), slope(-8, -27.9), (-78, -8), (-78, 25), (-112, 25)]
    only(bc.add("hill", prism(hill, -72, -27) + prism(hill, 27, 72) + prism(low, -27.1, 27.1), earth), "s9")
    # concrete trough: block with a round groove
    a = np.radians(np.linspace(-92, 92, 60)); pr = [(-27, 2.), *[(20.45 * math.sin(x), -20.45 * math.cos(x)) for x in a], (27, 2.), (27, -28), (-27, -28)]; pr[1] = (-20.45, 2.); pr[60] = (20.45, 2.); g = prism(pr, 0, 1); v = g.v
    P3 = B0 + ax * np.where(v[:, 1:2] > .5, L, -6.) + Y * v[:, :1] - dn * v[:, 2:]; only(bc.add("trough", bc.Geo(P3, g.f), conc), "s9")
    # screw: core, three flights, shaft
    def flight(j):
        s = np.linspace(.2, L - .9, 460); a = 2 * np.pi * (s - 40 / 3 * j) / 40; r0, r1, d = 10.6, 20., .5; V = np.stack([np.stack([r * np.cos(a), r * np.sin(a), s + z], 1) for r, z in ((r0, -d), (r1, -d), (r1, 0), (r0, 0))], 1).reshape(-1, 3); n = len(s); k = np.arange(4); l = (k + 1) % 4
        f = [np.stack([i * 4 + k, i * 4 + l, (i + 1) * 4 + l], 1) for i in range(n - 1)] + [np.stack([i * 4 + k, (i + 1) * 4 + l, (i + 1) * 4 + k], 1) for i in range(n - 1)]; e = 4 * (n - 1); return bc.Geo(V, np.vstack(f + [[(0, 2, 1), (0, 3, 2), (e, e + 1, e + 2), (e, e + 2, e + 3)]]))
    scr = bc.cylinder(10.75, -1, L - .5, seg=96) + bc.cylinder(3.2, L - 2, L + 44) + flight(0) + flight(1) + flight(2); so = only(bc.add("big screw", scr, bc.plastic("yellow")), "s9")
    def f(t): so.matrix_world = matrix(pose(bigphi(t), 30), B0)
    bc.on_frame(f)
    # upper bearing on a beam, house with the motor or generator, lamp
    c = B0 + ax * (L + 4); only(bc.add("beam", bc.box((-4, -34, -8), (4, 34, -3.4)).rotate(y=-30).move(*c) + bc.box((-5, -34, -22), (3, -28, -7)).move(*c) + bc.box((-5, 28, -22), (3, 34, -7)).move(*c), conc), "s9"); block = bc.lathe([(3.5, -3.5), (7, -3.5), (7, 3.5), (3.5, 3.5), (3.5, -3.5)], 48); o = only(bc.add("upper bearing", block, bc.plastic("graphite")), "s9"); o.matrix_world = matrix(pose(0, 30), c)
    e = B0 + ax * (L + 44); hx, hz = e[0] + 9, 88.; only(bc.add("house", bc.box((hx - 13, -13, hz - .5), (hx + 13, 13, e[2] + 9)), bc.plastic("#C9C2B4", .8)), "s9"); only(bc.add("roof", prism([(hx - 16, e[2] + 9), (hx + 16, e[2] + 9), (hx, e[2] + 18)], -16, 16), bc.plastic("graphite")), "s9")
    pole = (hx - 2, -46); top = e[2] + 10; only(bc.add("lamp post", bc.cylinder(1., hz - .5, top, pole) + bc.lathe([(0, top - 1), (6.5, top - 1), (2, top + 4), (0, top + 4)], 48, (*pole, 0)), bc.plastic("graphite")), "s9")
    gm = bc.glow("#FFF6D8", 0.); only(bc.add("lamp", bc.lathe([(3.6 * math.cos(x), 3.6 * math.sin(x)) for x in np.linspace(-1.57, 1.57, 24)], 40, (*pole, top - 3.6)), gm, shadow=False), "s9"); win = bc.glow('#FFDC73', 0.); only(bc.add('windows', bc.box((hx - 9, -13.4, hz + 13), (hx - 2, -12.8, hz + 23)) + bc.box((hx + 2, -13.4, hz + 13), (hx + 9, -12.8, hz + 23)), win), 's9')
    lit = lambda t: Track([(76.55, 0), (77.2, 1)])(t) * (shot(t) == "s9")
    bc.animate_input(gm, "Emission Strength", lambda t: .05 + 5 * lit(t)); bc.animate_input(win, "Base Color", lambda t: tuple(np.array([.05, .08, .11, 1]) * (1 - lit(t)) + np.array(bc._hex("#FFDC73")) * lit(t))); bc.animate_input(win, "Emission Strength", lambda t: 1.1 * lit(t)); bc.warm_light((pole[0], pole[1] - 6, top - 5), lambda t: 3.5 * lit(t), "#FFE9B0")
    # field
    rows = [(x, y) for x in np.arange(131, 177, 7.) for y in np.arange(-68, 70, 6.) if not -36 < y < 21]; tuft = bc.lathe([(0, 87.5), (1.7, 88.2), (2.5, 89.6), (2.1, 91.), (.9, 91.9), (0, 92)], 12); V = [tuft.v + (x, y, 0) for x, y in rows]; F = [tuft.f + i * len(tuft.v) for i in range(len(rows))]; only(bc.add("plants", bc.Geo(np.vstack(V), np.vstack(F)), bc.plastic("#4FA63C", .8)), "s9")
    only(bc.add("soil", bc.box((128, -71, 87.9), (177, -35.5, 88.35)) + bc.box((128, 21, 87.9), (177, 71, 88.35)), bc.plastic("#6B4A32", .95)), "s9")
    # water: canals and chambers
    wet = solid_water(); lowp = [(-77.8, -7.8), slope(-7.8, -5), slope(ZL, -5), (-77.8, ZL)]; lowm = [(-77.8, -7.8), (-20, -7.8), (4, ZL), (-77.8, ZL)]; up = [(93.2, 68.2), (126.8, 68.2), (126.8, ZU), (93.2, ZU)]
    mid = bc.clip(prism(up, -20.4, 20.4), -ax, -(L + ax @ B0) - .1)[0]; only(bc.add("canals", prism(lowp, -71.8, -27.1) + prism(lowp, 27.1, 71.8) + prism(lowm, -27.05, 27.05) + prism(up, -71.8, -27.1) + prism(up, 27.1, 71.8) + mid, wet, angle=20), "s9")
    ch = [[only(bc.add(f"chamber {k}", bc.Geo(D["big_v"], D["big_f"]), wet), "s9"), None] for k in range(16)]
    def fill(t):
        if shot(t) != "s9": return
        base = 40 * bigphi(t) / 360; p = 40 / 3; k0 = math.ceil((form - base) / p)
        for o, _ in ch: o.hide_render = True
        for k in range(k0, k0 + 16):
            sr = base + p * k; x = sr - (L - reach); name = "big" if x <= 0 else f"bigend{int(round(x / .5))}"
            if x > 39.5 or name != "big" and not len(D[name + "_f"]): continue
            s = ch[k % 16]; s[0].hide_render = False; s[0].location = Vector(B0 + ax * sr) * K
            if s[1] != name: s[1] = name; bc._fill(s[0].data, bc.Geo(D[name + "_v"], D[name + "_f"]))
    heavy(fill); bc.anchor("big_screw_top", c)

# ---------------------------------------------------------------- S10: hose and pipe
def hosephi(t): return 172 + ramp_way(t, 170, 0, 85.9, 86.5) - ramp_way(80.9, 170, 0, 85.9, 86.5)
def home(D):
    O, lead, turns, r = np.array([0, 0, 29.]), 24., 6, 22.; ax, dn = axes(35); sr0, W = float(D["hose_sr0"]), float(D["hose_W"]); LV = O[2] + sr0 * ax[2] + W; E = lead * turns
    pipe = only(bc.add("pipe", bc.lathe([(14.6, -10), (17, -10), (17, 172), (14.6, 172), (14.6, -10)], 96), bc.plastic("#8E979F", .5)), "s10"); a = np.radians(np.arange(0, 360 * turns + 1, 4)); coil = np.stack([r * np.cos(a), r * np.sin(a), lead * a / (2 * np.pi)], 1)
    hose = only(bc.add("hose", bc.tube(coil, 5, 3.8, 28), clear("#D9EEF6", .08, .75)), "s10"); tape = bc.plastic("#F4F4F0", .7); bands = only(bc.add("tape", sum((bc.lathe([(17.02, z - 4), (17.5, z - 4), (17.5, z + 4), (17.02, z + 4), (17.02, z - 4)], 64) for z in (-5.5, 156)), start=bc.box((0, 0, 0), (0, 0, 0))), bc.plastic("yellow")), "s10"); marks = only(bc.add("marks", sum((bc.lathe([(0, -1.9), *[(1.9 * math.cos(x), 1.9 * math.sin(x)) for x in np.linspace(-1.3, 1.3, 10)], (0, 1.9)], 20).move(17 * math.cos(g), 17 * math.sin(g), 24 * g / (2 * math.pi) + 12) for g in np.radians(np.arange(0, 1801, 60))), start=bc.box((0, 0, 0), (0, 0, 0))), bc.plastic("#111317", .5)), "s10")
    def f(t):
        for o in (pipe, hose, bands, marks): o.matrix_world = matrix(pose(hosephi(t), 35), O)
    bc.on_frame(f)
    # bowl of water, glass, stand
    cx = 20.; z = np.linspace(0, 1, 20); R = 38 + 21 * z ** .55; H = 52.; prof = [(0, 0), *zip(R, 0 + z * H), *zip(R[::-1] - 2.2, 2.6 + z[::-1] * (H - 2.6)), (0, 2.6)]; bowl = only(bc.add("bowl", bc.lathe(prof, 128, (cx, 0, 0)), clear("#E4F0F4", .10, .62)), "s10"); origin(bowl, (cx, -90, 30))
    zz = np.linspace(2.9, LV, 24); RR = np.interp(zz, 2.6 + z * (H - 2.6), R - 2.5); o = only(bc.add("bowl water", bc.lathe([(0, 2.9), *zip(RR, zz), (0, LV)], 128, (cx, 0, 0)), bc.water(inner=.26), angle=25), "s10"); origin(o, (cx, -60, 30))
    gx, gy = 128., 9.; g = only(bc.add("glass", bc.lathe([(0, 0), (22, 0), (25.5, 62), (24, 62), (20.6, 3.5), (0, 3.5)], 96, (gx, gy, 0)), clear("#E4F0F4", .08, .6)), "s10"); origin(g, (gx, -90, 30)); wet = solid_water()
    sx = O + ax * 164; base = bc.box((sx[0] - 26, 34, 0), (sx[0] + 26, 80, 3))      # behind the glass
    rod = bc.cylinder(2.6, 2, sx[2] + 9, (sx[0], 42)); only(bc.add("stand", base + rod + bc.cylinder(2.2, -42, -19.5).rotate(x=90).move(*sx) + bc.box((-5, 37, -5), (5, 47, 5)).move(*sx), bc.plastic("graphite")), "s10")
    o = only(bc.add("ring", bc.lathe([(17.6, -3), (20, -3), (20, 3), (17.6, 3), (17.6, -3)], 96), bc.plastic("graphite")), "s10"); o.matrix_world = matrix(pose(0, 35), sx)
    # water in the hose
    ends, vol, srs = D["drip_end"], D["drip_ml"], D["scoop_sr"]; slots = [[only(bc.add(f"hose water {k}", bc.Geo(D["hose_v"], D["hose_f"]), wet), "s10"), None] for k in range(8)]
    def fill(t):
        if shot(t) != "s10": return
        base = lead * hosephi(t) / 360; k0 = math.ceil((srs[0] - base) / lead)
        for o, _ in slots: o.hide_render = True
        for k in range(k0, k0 + 8):
            sr = base + lead * k; be = 360 * turns - 360 * sr / lead
            if sr < sr0: name = f"scoop{int(np.clip(round((sr - srs[0]) / .5), 0, len(srs) - 1))}"
            elif be >= ends[0]: name = "hose"
            elif be > ends[-1]: name = f"drip{int(np.clip(round((ends[0] - be) / 3), 0, len(ends) - 1))}"
            else: continue
            if not len(D[name + "_f"]): continue
            s = slots[k % 8]; s[0].hide_render = False; s[0].location = Vector(O + ax * sr) * K
            if s[1] != name: s[1] = name; bc._fill(s[0].data, bc.Geo(D[name + "_v"], D[name + "_f"]))
    heavy(fill)
    tt = np.arange(80.0, 90.1, 1 / 240); be = np.array([(360 * turns - hosephi(x)) for x in tt]); left = np.interp(-(be % 360), -ends, vol, left=vol[0], right=0); be = be % 360; q = np.interp(ends[0] - be, ends[0] - ends, np.maximum(-np.gradient(vol, 3.), 0), left=0, right=0) * np.maximum(-np.gradient(np.unwrap(np.radians(be)), 1 / 240) * 180 / np.pi, 0); ker = np.exp(-np.arange(0, .8, 1 / 240) / .09); ker /= ker.sum(); q = np.convolve(q, ker)[:len(tt)]; got = np.cumsum(q) / 240
    level = lambda t: 14 + np.interp(t, tt, got) * 1000 / 1450
    def drip(t):
        tau = np.linspace(0, .13, 16); T = t - tau; Q = np.interp(T, tt, q)
        if Q.max() < .25: return None
        p = polar(np.full(16, E - .5), np.full(16, r + 1.5), np.array([(360 * turns - hosephi(x)) % 360 for x in T]), 35, O) + np.stack([40 * tau, 0 * tau, -9810 / 2 * tau ** 2], 1); rr = np.minimum(np.sqrt(np.maximum(Q, 0) * 1000 / (np.pi * (170 + 9810 * tau))), 2.6); rr[(Q < .25) | (p[:, 2] < level(t) - 2)] = 0; p[:, 2] = np.maximum(p[:, 2], level(t) - 2); return p, rr
    stream("drip", 16, drip, wet, ("s10",)); inner = lambda z: 20.45 + (z - 3.5) * 3.4 / 58.5; a = np.linspace(0, 2 * np.pi, 96, endpoint=False); i = np.arange(96); j = (i + 1) % 96
    def body(t): ring = lambda z: np.c_[gx + inner(z) * np.cos(a), gy + inner(z) * np.sin(a), np.full(96, z)]; l = level(t); return np.vstack([ring(3.7), ring(l), ring(l), [[gx, gy, l]]])
    o = only(bc.animated_mesh("glass water", body, np.vstack([np.stack([i, j, j + 96], 1), np.stack([i, j + 96, i + 96], 1), np.stack([i + 192, j + 192, np.full(96, 288)], 1)]), wet), "s10")
    bc.anchor("hose_top", lambda t: polar((hosephi(t) - 75 + 720) * lead / 360, r, -75., 35, O)); bc.anchor("hose_mouth", O + polar(0., r, -70., 35, np.zeros(3)) * (1, 1, 0) + (0, 0, LV - O[2] - 1))

# ---------------------------------------------------------------- everything together
def build():
    D = water_data(); D = {k: D[k] for k in D.files}; _shows.clear()
    lights = bc.studio(center=(62, 0, 48), size=240, view_az=-75, floor_z=-1.4); floor = lights[-1]; bc.on_frame(visible); camera()
    def fl(t): floor.location.z = {"s6": -20.2, "s9": -16.2, "s10": -.2}.get(shot(t), -1.4) * K
    bc.on_frame(fl); W = kit(D); notes(D, W); slip(D); steep(D); big(D); home(D)
