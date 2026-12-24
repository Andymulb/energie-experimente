"""Shared toolbox for the explainer animations. Imported by scene scripts inside Blender 4.4.

Units: every length, position and size in this API is in MILLIMETRES in kit coordinates (Z up), angles are in degrees, times are in seconds.
Inside Blender 1 unit is 100 mm (SCALE). Frame n shows the time t = n / FPS, the first frame is 0.

Everything that moves is a function of time: a constant, a Track or any callable t -> value. Nothing depends on the previous frame, so frames may be
rendered in any order. See REFERENCE.md for the full description."""
import bpy, math, os, json, hashlib, tempfile
import numpy as np
from mathutils import Matrix, Vector, Euler
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

SCALE = 0.01            # Blender units per millimetre
FPS = 30
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # project folder with the kits
CACHE = os.environ.get("ANIM_CACHE") or os.path.join(tempfile.gettempdir(), "anim-cache")

# One palette for all videos. Meaning first: water is blue, heat is orange, forces are always FORCE.
WATER, HEAT, FORCE = "#2E9BEA", "#FF7A1A", "#D4145A"
PLASTIC = dict(white="#D6DADD", teal="#1FA79B", yellow="#F5B92E", graphite="#46525F", green="#6DBB63", coral="#EE6A5B", sky="#8CC7E8", violet="#8A7BD0")

_updaters, _anchors, _state = [], {}, dict(light=False)


# ---------------------------------------------------------------- time

class Track:
    """Value over time from keys [(t, value), ...]. value: number or tuple. ease: 'smooth' rests at every key, 'flow' glides through them, 'linear'."""
    def __init__(self, keys, ease="smooth"):
        keys = sorted(keys, key=lambda k: k[0])
        self.t = np.array([k[0] for k in keys], float); self.v = np.array([np.atleast_1d(k[1]) for k in keys], float)
        self.scalar = np.ndim(keys[0][1]) == 0; self.ease = ease
        if len(self.t) > 1 and (np.diff(self.t) <= 0).any(): raise ValueError("Track: key times must increase")
        if ease == "flow" and len(self.t) > 1:              # monotone cubic (Fritsch-Carlson), never overshoots
            h = np.diff(self.t)[:, None]; d = np.diff(self.v, axis=0) / h; m = np.zeros_like(self.v)
            same = d[:-1] * d[1:] > 0; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
            with np.errstate(divide="ignore", invalid="ignore"): m[1:-1] = np.where(same, (w1 + w2) / (w1 / d[:-1] + w2 / d[1:]), 0)
            self.m = np.nan_to_num(m)
    def __call__(self, t):
        T, V = self.t, self.v
        if t <= T[0]: r = V[0]
        elif t >= T[-1]: r = V[-1]
        else:
            i = int(np.searchsorted(T, t, "right") - 1); h = T[i + 1] - T[i]; u = (t - T[i]) / h
            if self.ease == "flow":
                r = (2*u**3 - 3*u**2 + 1) * V[i] + (u**3 - 2*u**2 + u) * h * self.m[i] + (3*u**2 - 2*u**3) * V[i + 1] + (u**3 - u**2) * h * self.m[i + 1]
            else:
                if self.ease == "smooth": u = u * u * u * (u * (6 * u - 15) + 10)
                r = V[i] * (1 - u) + V[i + 1] * u
        return float(r[0]) if self.scalar else r

def at(x, t):
    """Value of a constant or callable at time t."""
    return x(t) if callable(x) else x

def on_frame(fn):
    """Register fn(t). Called for every frame before it is evaluated, in the order of registration."""
    _updaters.append(fn); return fn

def _handler(scene, *_):
    t = scene.frame_current_final / FPS
    for fn in _updaters: fn(t)


# ---------------------------------------------------------------- scene and render

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _updaters.clear(); _anchors.clear()
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(_handler)

def render_setup(duration, percent=100, samples=32, motion_blur=0.0, raytracing=True):
    """EEVEE Next, 1920x1080, 30 fps. motion_blur: shutter in frames (0 is off, 0.5 looks natural)."""
    s = bpy.context.scene; r = s.render
    r.engine = "BLENDER_EEVEE_NEXT"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, percent
    r.fps, r.fps_base = FPS, 1.0; s.frame_start, s.frame_end = 0, round(duration * FPS) - 1
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth, r.image_settings.compression = "PNG", "RGB", "8", 15
    r.dither_intensity = 1.0; r.use_motion_blur = motion_blur > 0; r.motion_blur_shutter = motion_blur or 0.5
    r.use_persistent_data = False                            # with True a frame differs slightly depending on the frames before it
    for k in dir(r):                                        # no file names, dates or machine names inside the PNG files
        if k.startswith("use_stamp"): setattr(r, k, False)
    s.display_settings.display_device = "sRGB"; s.view_settings.view_transform = "Khronos PBR Neutral"; s.view_settings.look = "None"
    e = s.eevee; e.taa_render_samples = samples; e.use_raytracing = raytracing; e.ray_tracing_options.resolution_scale = "2"
    e.use_shadows = True; e.shadow_ray_count = 1; e.shadow_step_count = 6; e.shadow_resolution_scale = 1.0; e.use_shadow_jitter_viewport = True
    return s

def _hex(c, a=1.0):
    """'#rrggbb' (sRGB) or linear tuple to linear RGBA."""
    if not isinstance(c, str): return (*c[:3], a)
    c = [int(c.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], a)

def _mix(a, b, k): a, b = _hex(a), _hex(b); return tuple(a[i] * (1 - k) + b[i] * k for i in range(3))

def studio(center=(0, 0, 0), size=250, view_az=-60, floor_z=0, strength=1.0, top="#BCCDD9", bottom="#DDE6EB", floor_color="#B9C7D0"):
    """Soft studio light for a subject of about `size` mm around `center`, mainly seen from azimuth view_az (-90 is the front, looking along +y).
    The background is a gradient fixed to the picture, the floor melts into it. floor_z=None leaves the floor out."""
    s = bpy.context.scene; w = bpy.data.worlds.new("studio"); s.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear()
    tc, sep, ramp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"; ramp.color_ramp.elements[0].color = _hex(bottom); ramp.color_ramp.elements[1].color = _hex(top); ramp.color_ramp.elements[1].position = .85
    cam, env, mix, lp, out = N.new("ShaderNodeBackground"), N.new("ShaderNodeBackground"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeLightPath"), N.new("ShaderNodeOutputWorld")
    env.inputs[0].default_value = _hex("#E6EEF5"); env.inputs[1].default_value = .34 * strength
    L.new(tc.outputs["Window"], sep.inputs[0]); L.new(sep.outputs["Y"], ramp.inputs[0]); L.new(ramp.outputs[0], cam.inputs[0])
    L.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); L.new(env.outputs[0], mix.inputs[1]); L.new(cam.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0])
    c = Vector(center) * SCALE; k = size * SCALE
    def area(name, az, el, dist, sz, power, col, spec=1.0):
        d = bpy.data.lights.new(name, "AREA"); d.shape = "DISK"; d.size = sz * k; d.energy = power * k * k * strength; d.color = _hex(col)[:3]; d.specular_factor = spec
        o = bpy.data.objects.new(name, d); s.collection.objects.link(o); a, e = math.radians(view_az + az), math.radians(el)
        o.location = c + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * dist * k
        o.rotation_euler = (c - o.location).to_track_quat("-Z", "Y").to_euler(); return o
    lights = [area("key", -42, 52, 2.4, 1.1, 57, "#FFF4E6"), area("fill", 55, 25, 2.8, 2.6, 12, "#E3EEFF", .4), area("rim", 160, 42, 2.6, 1.2, 46, "#FFFFFF")]
    if floor_z is not None:
        m = bpy.data.materials.new("floor"); m.use_nodes = True; m.surface_render_method = "DITHERED"; N, L = m.node_tree.nodes, m.node_tree.links
        p = N["Principled BSDF"]; p.inputs["Base Color"].default_value = _hex(floor_color); p.inputs["Roughness"].default_value = .55; p.inputs["Specular IOR Level"].default_value = .25
        g, mp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapRange"); ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; mp.interpolation_type = "SMOOTHERSTEP"
        mp.inputs[1].default_value = .8 * k; mp.inputs[2].default_value = 3.2 * k; mp.inputs[3].default_value = 1; mp.inputs[4].default_value = 0
        L.new(g.outputs["Object"], ln.inputs[0]); L.new(ln.outputs["Value"], mp.inputs[0]); L.new(mp.outputs[0], p.inputs["Alpha"])
        n = 6 * k; me = bpy.data.meshes.new("floor"); me.from_pydata([(-n, -n, 0), (n, -n, 0), (n, n, 0), (-n, n, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m)
        o = bpy.data.objects.new("floor", me); s.collection.objects.link(o); o.location = (c.x, c.y, floor_z * SCALE); lights.append(o)
    return lights

def camera(keys, ease="smooth", lens=55, fstop=None):
    """Orbit camera. keys: [(t, dict(target=(x, y, z), az=-60, el=25, dist=500, lens=55)), ...]; a value left out keeps its last value.
    az -90 looks from the front along +y, 0 from the right along -x. fstop: depth of field focused on the target (about 4 is soft, None is off)."""
    full, last = [], dict(target=(0, 0, 0), az=-60, el=25, dist=500, lens=lens, roll=0)
    for t, k in sorted(keys, key=lambda k: k[0]):
        bad = set(k) - set(last)
        if bad: raise ValueError(f"camera: unknown keys {bad}")
        last = {**last, **k}; full.append((t, (*last["target"], last["az"], last["el"], last["dist"], last["lens"], last["roll"])))
    tr = Track(full, ease); d = bpy.data.cameras.new("camera"); o = bpy.data.objects.new("camera", d); s = bpy.context.scene
    s.collection.objects.link(o); s.camera = o; d.sensor_width = 36; d.clip_start = .02; d.clip_end = 500
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop * SCALE * 10
    def upd(t):
        x, y, z, az, el, dist, f, roll = tr(t); a, e = math.radians(az), math.radians(el)
        v = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))); c = Vector((x, y, z)) * SCALE
        # explicit axes instead of to_track_quat, so that a view straight from above keeps its azimuth
        right = Vector((-math.sin(a), math.cos(a), 0)); up = v.cross(right)
        m = Matrix((right, up, v)).transposed().to_4x4(); m = m @ Matrix.Rotation(math.radians(roll), 4, "Z"); m.translation = c + v * dist * SCALE
        o.matrix_world = m; d.lens = f; d.dof.focus_distance = dist * SCALE
    _updaters.insert(0, upd); upd(0); return o              # first in the list: others may ask for the camera of the same frame


# ---------------------------------------------------------------- materials

def _new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = "DITHERED"; return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]

def _set(p, **k):
    names = dict(color="Base Color", rough="Roughness", metal="Metallic", alpha="Alpha", spec="Specular IOR Level", coat="Coat Weight", coat_rough="Coat Roughness", emit="Emission Color",
                 emit_strength="Emission Strength", ior="IOR", transmission="Transmission Weight", sss="Subsurface Weight", sss_scale="Subsurface Scale")
    for a, v in k.items(): p.inputs[names[a]].default_value = v

def _edge_alpha(N, L, p, inner, edge, power=2.5):
    """More opaque towards the silhouette, like real clear material."""
    lw, pw, mp = N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeMath"), N.new("ShaderNodeMapRange"); lw.inputs[0].default_value = .5
    pw.operation = "POWER"; pw.inputs[1].default_value = power; mp.inputs[3].default_value = inner; mp.inputs[4].default_value = edge
    L.new(lw.outputs["Facing"], pw.inputs[0]); L.new(pw.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], p.inputs["Alpha"])

def plastic(color="teal", rough=.42, alpha=1.0):
    """Printed plastic. color: a name from PLASTIC or '#rrggbb'."""
    c = PLASTIC.get(color, color); m, N, L, p = _new_mat("plastic " + str(color)); _set(p, color=_hex(c), rough=rough, spec=.45, alpha=alpha, coat=.12, coat_rough=.3); m.diffuse_color = _hex(c); return m

def cut_face(color="teal", emit=.12):
    """Colour of a cut through plastic: the same hue, deeper, matt, a little self-lit so that it reads as a drawing."""
    c = _mix(PLASTIC.get(color, color), "#16283A", .62); m, N, L, p = _new_mat("cut " + str(color)); _set(p, color=_hex(c), rough=.8, spec=.1, emit=_hex(c), emit_strength=emit); return m

def petg(tint="#BFE0EC", inner=.16, edge=.9):
    """Clear printed PETG. Parts, water and points behind it stay visible."""
    m, N, L, p = _new_mat("petg"); _set(p, color=_hex(tint), rough=.12, spec=.8, coat=.6, coat_rough=.06); _edge_alpha(N, L, p, inner, edge, 1.8); m["clear"] = 1; return m

def glass(): m = petg("#E4F0F4", .04, .6); m.name = "glass"; return m

def brass(rough=.24): m, N, L, p = _new_mat("brass"); _set(p, color=_hex("#EDBB57"), metal=1.0, rough=rough); return m

def metal(color="#C9CED3", rough=.3): m, N, L, p = _new_mat("metal"); _set(p, color=_hex(color), metal=1.0, rough=rough); return m

def water(color=WATER, tint="#A9DBFA", inner=.30, edge=.85, emit=.12):
    """Clear blue water: tints what is behind it and gets denser and shinier towards flat angles. inner: haze seen straight on, 0 is perfectly clear.
    Water is the only material that is blended instead of dithered: it has no noise, but two water objects behind each other are not sorted."""
    m, N, L, p = _new_mat("water"); m.surface_render_method = "BLENDED"; m.use_transparency_overlap = False
    _set(p, color=_hex(color), rough=.08, spec=.5, emit=_hex(color), emit_strength=emit)
    lw, pw, mp, tr, mix = N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeMath"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"); lw.inputs[0].default_value = .5; tr.inputs[0].default_value = _hex(tint)
    pw.operation = "POWER"; pw.inputs[1].default_value = 2.2; mp.inputs[3].default_value = inner; mp.inputs[4].default_value = edge; mp.name = "haze"
    L.new(lw.outputs["Facing"], pw.inputs[0]); L.new(pw.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(p.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], N["Material Output"].inputs[0]); return m

def steam(color="#FFFFFF", density=.34):
    """Soft white puffs for animated_points with big round points: they fade out at the rim and are sorted from back to front, so there is no noise."""
    m, N, L, p = _new_mat("steam"); m.surface_render_method = "BLENDED"; m.use_transparency_overlap = True; m.use_backface_culling = True
    _set(p, color=_hex(color), rough=1, spec=0, emit=_hex(color), emit_strength=.3); lw, inv, pw, mu = N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath"); lw.inputs[0].default_value = .5
    inv.operation, pw.operation, mu.operation = "SUBTRACT", "POWER", "MULTIPLY"; inv.inputs[0].default_value = 1; pw.inputs[1].default_value = 1.7; mu.inputs[1].default_value = density; mu.name = "density"
    L.new(lw.outputs["Facing"], inv.inputs[1]); L.new(inv.outputs[0], pw.inputs[0]); L.new(pw.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], p.inputs["Alpha"]); m["clear"] = 1; m["sort"] = 1; return m

def glow(color=HEAT, strength=1.0): m, N, L, p = _new_mat("glow"); _set(p, color=_hex(color), rough=.6, spec=.2, emit=_hex(color), emit_strength=strength); return m

def arrow_mat(color=FORCE): m, N, L, p = _new_mat("arrow"); _set(p, color=_hex(color), rough=.35, spec=.4, coat=.3, coat_rough=.2, emit=_hex(color), emit_strength=.35); return m

def flame_mat():
    m, N, L, p = _new_mat("flame"); tc, sep, r = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].color = _hex("#5B7CFF"); e[1].position = 1; e[1].color = _hex("#FF7A1A")
    for pos, c in ((.12, "#FF9A3D"), (.38, "#FFE9A8"), (.7, "#FFC04A")): x = e.new(pos); x.color = _hex(c)
    L.new(tc.outputs["Generated"], sep.inputs[0]); L.new(sep.outputs["Z"], r.inputs[0]); L.new(r.outputs[0], p.inputs["Emission Color"])
    _set(p, color=(0, 0, 0, 1), rough=1, spec=0, emit_strength=1.35); _edge_alpha(N, L, p, .95, .15, 1.6); m["clear"] = 1; return m

def animate_input(mat, socket, value):
    """Animate one input of the Principled shader, e.g. animate_input(m, 'Alpha', Track(...)). Colours as linear RGBA tuples or '#rrggbb'."""
    s = mat.node_tree.nodes["Principled BSDF"].inputs[socket]
    for l in list(s.links): mat.node_tree.links.remove(l)
    def upd(t): v = at(value, t); s.default_value = _hex(v) if isinstance(v, str) else (v if np.ndim(v) == 0 else tuple(v))
    on_frame(upd); upd(0)


# ---------------------------------------------------------------- geometry (numpy, millimetres)

class Geo:
    """Triangle mesh in mm: v (n, 3) float, f (m, 3) int. All methods return a new Geo."""
    def __init__(self, v, f): self.v, self.f = np.asarray(v, float).reshape(-1, 3), np.asarray(f, np.int64).reshape(-1, 3)
    def move(self, x=0, y=0, z=0): return Geo(self.v + (x, y, z), self.f)
    def rotate(self, x=0, y=0, z=0, about=(0, 0, 0)):
        """Degrees, first about x, then y, then z."""
        R = np.array(Euler([math.radians(a) for a in (x, y, z)]).to_matrix()); return Geo((self.v - about) @ R.T + about, self.f)
    def scale(self, k): return Geo(self.v * k, self.f)
    def __add__(self, o): return Geo(np.vstack([self.v, o.v]), np.vstack([self.f, o.f + len(self.v)]))
    @property
    def bounds(self): return self.v.min(0), self.v.max(0)

def stl(path):
    """Read a binary STL (path relative to the project folder or absolute), welded and cached."""
    path = path if os.path.isabs(path) else os.path.join(KIT, path); st = os.stat(path)
    os.makedirs(CACHE, exist_ok=True); c = os.path.join(CACHE, hashlib.sha1(f"{path}|{st.st_mtime_ns}|{st.st_size}".encode()).hexdigest()[:16] + ".npz")
    if os.path.exists(c): d = np.load(c); return Geo(d["v"], d["f"])
    b = open(path, "rb").read(); n = int.from_bytes(b[80:84], "little")
    if len(b) != 84 + 50 * n: raise ValueError(f"not a binary STL: {path}")
    tri = np.frombuffer(b, np.dtype([("f", "<f4", (4, 3)), ("a", "<u2")]), n, 84)["f"][:, 1:].reshape(-1, 3)
    _, i, inv = np.unique(np.round(tri * 1e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    tmp = c[:-4] + f".{os.getpid()}.npz"; np.savez(tmp, v=tri[i], f=f); os.replace(tmp, c); return Geo(tri[i], f)

def box(lo, hi):
    (a, b, c), (d, e, g) = lo, hi; v = [(x, y, z) for x in (a, d) for y in (b, e) for z in (c, g)]
    return Geo(v, [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])

def lathe(profile, seg=64, center=(0, 0, 0)):
    """Closed solid of revolution about z. profile: closed or open outline [(r, z), ...] from bottom to top on the outside."""
    p = np.array(profile, float); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); n = len(p)
    v = np.stack([p[:, 0:1] * np.cos(a), p[:, 0:1] * np.sin(a), np.repeat(p[:, 1:2], seg, 1)], -1).reshape(-1, 3); f = []
    for i in range(n if not np.allclose(p[0], p[-1]) and p[0, 0] > 1e-9 and p[-1, 0] > 1e-9 else n - 1):
        j = (i + 1) % n; k = np.arange(seg); l = (k + 1) % seg; a0, a1, b0, b1 = i * seg + k, i * seg + l, j * seg + k, j * seg + l
        f += [np.stack([a0, a1, b1], 1), np.stack([a0, b1, b0], 1)]
    return _weld(Geo(v + np.array(center), np.vstack(f)))

def cylinder(r, z0, z1, center=(0, 0), seg=64, bevel=0.4):
    b = min(bevel, r / 3, abs(z1 - z0) / 3); return lathe([(0, z0), (r - b, z0), (r, z0 + b), (r, z1 - b), (r - b, z1), (0, z1)], seg, (*center, 0))

def _weld(g):
    _, i, inv = np.unique(np.round(g.v * 1e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1)[g.f]
    return Geo(g.v[i], f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])])

def smooth_path(points, step=1.0):
    """Even polyline through the points (Catmull-Rom), about `step` mm between neighbours."""
    P = np.array(points, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; u = np.linspace(0, 1, 24, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (3 * b - a - 3 * c + d) * u**3))
    p = np.vstack(out + [P[-1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(round(s[-1] / step)) + 1); q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, p[:, k]) for k in range(3)], 1)

def tube(path, r_out, r_in=0, seg=24):
    """Tube along a polyline (use smooth_path first). r_in > 0 makes a real bore, so a cut shows the wall."""
    p = np.array(path, float); n = len(p); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); U = [u]
    for i in range(1, n): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); U.append(u)          # parallel transport, no twist
    U = np.array(U); W = np.cross(T, U); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); k = np.arange(seg); l = (k + 1) % seg
    ring = lambda r: (p[:, None] + r * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3)
    def wall(o, flip): f = np.vstack([np.vstack([np.stack([o + i*seg + k, o + i*seg + l, o + (i+1)*seg + l], 1), np.stack([o + i*seg + k, o + (i+1)*seg + l, o + (i+1)*seg + k], 1)]) for i in range(n - 1)]); return f[:, ::-1] if flip else f
    e = (n - 1) * seg
    if r_in > 0:
        o = n * seg; ends = [np.stack([l, k, o + k], 1), np.stack([l, o + k, o + l], 1), np.stack([e + k, e + l, o + e + l], 1), np.stack([e + k, o + e + l, o + e + k], 1)]
        return Geo(np.vstack([ring(r_out), ring(r_in)]), np.vstack([wall(0, False), wall(o, True)] + ends))
    v = np.vstack([ring(r_out), p[:1], p[-1:]]); return Geo(v, np.vstack([wall(0, False), np.stack([l, k, np.full(seg, n * seg)], 1), np.stack([e + k, e + l, np.full(seg, n * seg + 1)], 1)]))

def clip(geo, normal, at_mm, capped=True):
    """Remove everything with normal . x > at_mm. Returns (Geo, first triangle of the cut face). The cut face has its own vertices, so its edge stays crisp."""
    n = np.asarray(normal, float); n = n / np.linalg.norm(n); v, f = geo.v, geo.f; s = v @ n - at_mm; s = np.where(np.abs(s) < 1e-6, -1e-6, s); out = s[f] > 0; c = out.sum(1)
    keep = f[c == 0]; one = f[c == 2]; two = f[c == 1]
    if not len(one) and not len(two): return Geo(v, keep), len(keep)
    def roll(tri, m): k = m.argmax(1); r = np.arange(len(tri)); return tri[r, k], tri[r, (k + 1) % 3], tri[r, (k + 2) % 3]
    a, b, d = roll(one, ~out[c == 2]); g, h, i = roll(two, out[c == 1])                 # a is the kept corner, g the removed one
    E = np.vstack([np.stack([a, b], 1), np.stack([a, d], 1), np.stack([g, h], 1), np.stack([g, i], 1)]); E.sort(axis=1)
    U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(-1) + len(v); w = (s[U[:, 0]] / (s[U[:, 0]] - s[U[:, 1]]))[:, None]; nv = v[U[:, 0]] * (1 - w) + v[U[:, 1]] * w
    p, q = len(one), len(two); ab, ad, gh, gi = inv[:p], inv[p:2*p], inv[2*p:2*p+q], inv[2*p+q:]
    faces = np.vstack([keep, np.stack([a, ab, ad], 1), np.stack([h, i, gi], 1), np.stack([h, gi, gh], 1)]); V = np.vstack([v, nv]); first = len(faces)
    if capped:
        seg = np.vstack([np.stack([ab, ad], 1), np.stack([gh, gi], 1)]) - len(v); cv, cf = _cap(nv, seg, n)
        if len(cf): faces = np.vstack([faces, cf + len(V)]); V = np.vstack([V, cv])
    return Geo(V, faces), first

def _cap(p, seg, n):
    """Fill closed outlines lying in a plane (even-odd rule, holes stay open)."""
    u = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(n, u); c = p.mean(0); P = np.stack([(p - c) @ u, (p - c) @ w], 1)
    r = delaunay_2d_cdt([Vector(x) for x in P], [tuple(map(int, e)) for e in seg if e[0] != e[1]], [], 0, 1e-5); Q = np.array([tuple(x) for x in r[0]], float).reshape(-1, 2); T = np.array(r[2], np.int64).reshape(-1, 3)
    if not len(T): return np.zeros((0, 3)), np.zeros((0, 3), np.int64)
    m = Q[T].mean(1); A, B = P[seg[:, 0]], P[seg[:, 1]]; inside = np.zeros(len(m), bool)
    for i in range(0, len(m), 2000):
        x, y = m[i:i+2000, 0:1], m[i:i+2000, 1:2]
        with np.errstate(divide="ignore", invalid="ignore"): hit = ((A[:, 1] > y) != (B[:, 1] > y)) & (x < (B[:, 0] - A[:, 0]) * (y - A[:, 1]) / (B[:, 1] - A[:, 1]) + A[:, 0])
        inside[i:i+2000] = hit.sum(1) % 2 == 1
    T = T[inside]; a, b, d = Q[T[:, 0]], Q[T[:, 1]], Q[T[:, 2]]; flip = (b[:, 0]-a[:, 0])*(d[:, 1]-a[:, 1]) - (b[:, 1]-a[:, 1])*(d[:, 0]-a[:, 0]) < 0; T[flip] = T[flip][:, ::-1]
    return c + Q[:, :1] * u + Q[:, 1:] * w, T

def corner_cut(geo, n1, at1, n2, at2):
    """Remove the wedge where n1 . x > at1 AND n2 . x > at2 (a quarter for a round part). Returns (Geo, first triangle of the cut faces)."""
    A, fa = clip(geo, n1, at1); capA = Geo(A.v, A.f[fa:]); shellA = Geo(A.v, A.f[:fa])
    rest, _ = clip(geo, [-x for x in n1], -at1, capped=False); B, fb = clip(rest, n2, at2, capped=False)
    # the cap of the second plane comes from the whole part, then loses what the first plane keeps
    whole, fw = clip(geo, n2, at2); capB, _ = clip(Geo(whole.v, whole.f[fw:]), [-x for x in n1], -at1, capped=False); capA, _ = clip(capA, [-x for x in n2], -at2, capped=False)
    s = shellA + B; return s + capA + capB, len(s.f)

def underside(geo, X, Y, none=np.inf, inset=1):
    """Height of the lowest surface of a part above each point of the grid X, Y (mm). Used to press a hull into water: top = np.minimum(level, underside(...)).
    inset: grid cells by which the hole stays inside the outline, so that no ragged edge shows outside the hull."""
    b = BVHTree.FromPolygons(geo.v.tolist(), geo.f.tolist()); z0 = geo.v[:, 2].min() - 10; out = np.full(X.shape, float(none)); up = Vector((0, 0, 1))
    for i in np.ndindex(X.shape):
        h = b.ray_cast(Vector((X[i], Y[i], z0)), up)
        if h[0] is not None: out[i] = h[0].z
    for _ in range(inset):
        p = np.pad(out, 1, mode="edge"); out = np.max([p[a:a + X.shape[0], b:b + X.shape[1]] for a in range(3) for b in range(3)], axis=0)
    return out


# ---------------------------------------------------------------- objects

def _fill(me, geo, caps_from=None, angle=32):
    """Write a Geo into a Blender mesh. Triangles from index caps_from on get the second material."""
    me.clear_geometry(); v = geo.v * SCALE; used = np.unique(geo.f); lut = np.full(len(v), -1); lut[used] = np.arange(len(used)); f = lut[geo.f]; v = v[used]
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.loops.add(3 * len(f)); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, 3 * len(f), 3, dtype=np.int32))
    if caps_from is not None: k = np.zeros(len(f), np.int32); k[caps_from:] = 1; me.polygons.foreach_set("material_index", k)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.update(calc_edges=True); me.validate(clean_customdata=False)
    if angle is not None: me.set_sharp_from_angle(angle=math.radians(angle))
    me.update()

def add(name, geo, mat, shadow=True, angle=32):
    """Put a Geo into the scene. angle: edges sharper than this stay sharp."""
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); _fill(me, geo, angle=angle)
    o.visible_shadow = shadow and not mat.get("clear"); o["geo_name"] = name; _geo[name] = geo; return o

_geo = {}

def cut(obj, normal, at_mm, cut_mat, normal2=None, at2=0):
    """Cutaway with a filled cut face. Everything with normal . x > at_mm (part coordinates, mm) disappears. at_mm may be a Track: the cut then moves.
    With normal2 only the wedge beyond both planes disappears."""
    geo = _geo[obj["geo_name"]]; obj.data.materials.append(cut_mat); last = [None]
    def upd(t):
        k = (round(float(at(at_mm, t)), 3), round(float(at(at2, t)), 3))
        if k == last[0]: return
        last[0] = k; g, first = corner_cut(geo, normal, k[0], normal2, k[1]) if normal2 is not None else clip(geo, normal, k[0]); _fill(obj.data, g, first); obj["cut_version"] = obj.get("cut_version", 0) + 1
    if callable(at_mm) or callable(at2): on_frame(upd)
    upd(0); return obj

def place(obj, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Position (mm), rotation (degrees, x then y then z) and scale, each constant or animated."""
    def upd(t): obj.location = Vector(at(loc, t)) * SCALE; obj.rotation_euler = [math.radians(a) for a in at(rot, t)]; k = at(scale, t); obj.scale = (k,) * 3 if np.ndim(k) == 0 else k
    if callable(loc) or callable(rot) or callable(scale): on_frame(upd)
    upd(0); return obj

def parent(child, par): child.parent = par; return child

def show(obj, start=0, end=1e9):
    """Visible only from start to end (seconds), hard switch. For soft changes animate Alpha or the scale."""
    def upd(t): obj.hide_render = not (start <= t < end)
    on_frame(upd); upd(0); return obj

def warm_light(pos, power=1.0, color=HEAT, radius=4):
    """Small light, for example inside a flame. power: constant or animated, about 0.5 to 3."""
    d = bpy.data.lights.new("warm", "POINT"); d.color = _hex(color)[:3]; d.shadow_soft_size = radius * SCALE; o = bpy.data.objects.new("warm", d); bpy.context.scene.collection.objects.link(o); place(o, pos)
    def upd(t): d.energy = 2.0 * at(power, t)
    on_frame(upd); upd(0); return o

def flame(name, base, height=22, width=None, size=1.0):
    """Candle flame standing on `base`, gently moving. size: constant or animated (0 is out)."""
    w = (width or height * .3) / 2; z = np.linspace(0, 1, 40); r = w * np.sin(np.pi * z ** .62) ** .9 * (1 - z ** 6); r[0] = r[-1] = 0
    g = lathe(np.stack([r, z * height], 1), 40); o = add(name, g, flame_mat(), shadow=False, angle=None); rest = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", rest); rest = rest.reshape(-1, 3); H = height * SCALE
    def upd(t):
        k = max(float(at(size, t)), 1e-4); u = rest[:, 2] / H; c = rest.copy()
        c[:, 0] += H * .05 * u**2 * (math.sin(5.1 * t) + .6 * math.sin(11.3 * t + 1)); c[:, 1] += H * .04 * u**2 * (math.sin(4.3 * t + 2) + .5 * math.sin(9.7 * t)); c[:, 2] *= 1 + .05 * math.sin(7.7 * t) + .03 * math.sin(16.1 * t + .5)
        o.data.vertices.foreach_set("co", (c * k).ravel()); o.data.update()
    on_frame(upd); upd(0); place(o, base); return o

def arrow(name, base, vec, color=FORCE, width=5.0, mat=None, max_head=None):
    """Arrow from `base` along `vec` (both mm, constant or animated). The shaft grows with the length, the head keeps its size. Shorter than 0.5 mm it disappears.
    Also makes the anchors name_tip, name_mid and name_base."""
    seg = 40; head_r, head_l = width * 1.25, (max_head or width * 2.4); mat = mat or arrow_mat(color)
    def prof(L):
        k = min(1.0, L / (1.45 * head_l)); R, r, hl = head_r * k, width / 2 * k, head_l * k; s = L - hl; b = .12 * R
        return np.array([(0, 0), (r * .75, 0), (r, r * .25), (r, s * .5), (r, s), (R - b, s), (R, s + b * .6), (R - b * .3, s + b * 1.9), (R * .12, L - hl * .05), (0, L)])
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False); g = prof(50); n = len(g)
    def verts(t):
        v = np.array(at(vec, t), float); L = np.linalg.norm(v); d = v / L if L > 1e-9 else np.array((0, 0, 1.)); p = prof(max(L, 1e-3)) if L >= .5 else np.zeros((n, 2))
        x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x)
        return (np.array(at(base, t), float) + p[:, None, 1:] * d + p[:, None, :1] * (np.cos(a)[None, :, None] * x + np.sin(a)[None, :, None] * y)).reshape(-1, 3)
    k = np.arange(seg); l = (k + 1) % seg; f = np.vstack([np.vstack([np.stack([i*seg + k, i*seg + l, (i+1)*seg + l], 1), np.stack([i*seg + k, (i+1)*seg + l, (i+1)*seg + k], 1)]) for i in range(n - 1)])
    o = animated_mesh(name, verts, f, mat, angle=40); on = lambda t: np.linalg.norm(at(vec, t)) >= .5
    for part, q in (("base", 0), ("mid", .45), ("tip", 1)): anchor(f"{name}_{part}", lambda t, q=q: np.array(at(base, t), float) + q * np.array(at(vec, t), float), visible=on)
    return o


# ---------------------------------------------------------------- animated data

def _load(x): return np.load(x, mmap_mode="r") if isinstance(x, str) else np.asarray(x)

def _sample(a, t, start, loop, jump=None):
    """Linear interpolation in the first axis (frames). Rows that move further than `jump` between two frames are not blended."""
    n = len(a); x = (t - start) * FPS; x = x % n if loop else min(max(x, 0), n - 1); i = int(math.floor(x + 1e-6)); u = x - i; A = np.array(a[i], np.float32)
    if u < 1e-4: return A, i
    j = (i + 1) % n if loop else min(i + 1, n - 1); B = np.array(a[j], np.float32); d = B - A
    if jump is not None: d[~(np.linalg.norm(d, axis=-1) < jump)] = 0
    return A + u * d, i

def animated_mesh(name, verts, faces, mat, start=0.0, loop=False, angle=None, shadow=True):
    """Mesh with fixed faces and moving vertices (mm). verts: array or .npy (frames, n, 3), one entry per video frame from time `start` on, or a callable t -> (n, 3).
    faces: (m, 3) or (m, 4). Edges sharper than `angle` stay sharp (measured once, at the first shape). The surface must not change its topology."""
    data = verts if callable(verts) else _load(verts); get = (lambda t: np.asarray(verts(t), np.float32)) if callable(verts) else (lambda t: _sample(data, t, start, loop)[0])
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); faces = np.asarray(faces, np.int32); k = faces.shape[1]
    v = get(0.0); me.vertices.add(len(v)); me.vertices.foreach_set("co", (v * SCALE).ravel()); me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool)); me.update(calc_edges=True)
    if angle is not None: me.set_sharp_from_angle(angle=math.radians(angle))
    me.materials.append(mat); o.visible_shadow = shadow and not mat.get("clear")
    def upd(t):
        if not _state["light"]: me.vertices.foreach_set("co", (get(t) * SCALE).astype(np.float32).ravel()); me.update()
    on_frame(upd); return o

def water_block(name, xs, ys, bottom, height, mat=None, shadow=True):
    """Block of water with a moving surface. xs, ys: grid lines in mm; bottom: z of the flat underside; height: array (len(xs), len(ys)) or callable t -> array.
    Cells pressed down to `bottom` (see underside) vanish visually. Edges are crisp."""
    X, Y = np.meshgrid(np.asarray(xs, float), np.asarray(ys, float), indexing="ij"); nx, ny = X.shape; idx = np.arange(nx * ny).reshape(nx, ny)
    top = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); rims = [idx[:, 0], idx[-1, :], idx[::-1, -1], idx[0, ::-1]]; faces, n, order = [top], nx * ny, []
    for r in rims: m = len(r); a = n + np.arange(m - 1); faces.append(np.stack([a + m, a + m + 1, a + 1, a], -1)); order.append(r); n += 2 * m
    c = np.array([(xs[0], ys[0]), (xs[-1], ys[0]), (xs[-1], ys[-1]), (xs[0], ys[-1])], float); faces.append(np.array([[n + 3, n + 2, n + 1, n]]))
    def verts(t):
        Z = np.maximum(np.broadcast_to(np.asarray(at(height, t), float), X.shape), bottom); P = np.stack([X, Y, Z], -1).reshape(-1, 3); out = [P]
        for r in order: q = P[r].copy(); q2 = q.copy(); q2[:, 2] = bottom; out += [q, q2]
        return np.vstack(out + [np.c_[c, np.full(4, bottom)]])
    o = animated_mesh(name, verts, np.vstack(faces), mat or water()); o.visible_shadow = shadow; return o

def _ico(detail):
    g = (1 + 5 ** .5) / 2; v = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v = [np.array(x) / np.linalg.norm(x) for x in v]
    for _ in range(detail - 1):
        mid, nf = {}, []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: p = v[a] + v[b]; v.append(p / np.linalg.norm(p)); mid[k] = len(v) - 1
            return mid[k]
        for a, b, c in f: x, y, z = m(a, b), m(b, c), m(c, a); nf += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        f = nf
    return np.array(v, np.float32), np.array(f, np.int32)

def animated_points(name, points, radius=1.0, value=0.0, colors=("#E8F6FF", "#3FA9F5", "#0B4F9E"), streak=0.0, start=0.0, loop=False, detail=2, emit=.45, mat=None, jump=None):
    """Many small balls or streaks. points: array or .npy (frames, n, 3) in mm, one entry per video frame from `start` on. NaN hides a point.
    radius (mm) and value (0 to 1, picks from `colors`): number, (n,) or (frames, n), also as .npy. streak: tail length in frames of movement (0 gives balls, 3 to 6 gives streaks).
    A step further than `jump` mm in one frame counts as a restart and draws no tail (default: 8 times the typical step). mat: own material, e.g. steam()."""
    P = _load(points); F, n = P.shape[:2]; tv, tf = _ico(detail); m = len(tv); R, C = _load(radius), _load(value)
    if jump is None:
        i = np.linspace(0, max(F - 2, 0), min(F, 12)).astype(int); d = np.linalg.norm(np.asarray(P[np.minimum(i + 1, F - 1)]) - np.asarray(P[i]), axis=-1); d = d[np.isfinite(d) & (d > 0)]; jump = 8 * float(np.median(d)) if len(d) else 1e9
    if mat is None:
        mat, N, L, p = _new_mat("points " + name); _set(p, rough=.35, spec=.4, emit_strength=emit); at_, r = N.new("ShaderNodeAttribute"), N.new("ShaderNodeValToRGB"); at_.attribute_name = "value"; e = r.color_ramp.elements
        e[0].color, e[1].color = _hex(colors[0]), _hex(colors[-1])
        for q, c in enumerate(colors[1:-1], 1): x = e.new(q / (len(colors) - 1)); x.color = _hex(c)
        L.new(at_.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"]); L.new(r.outputs[0], p.inputs["Emission Color"])
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); f = (tf[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, 3).astype(np.int32)
    me.vertices.add(n * m); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.update(calc_edges=True); me.attributes.new("value", "FLOAT", "POINT"); me.materials.append(mat); o.visible_shadow = not mat.get("clear")
    per = lambda a, t: (_sample(a, t, start, loop)[0] if a.ndim == 2 else np.broadcast_to(a, (n,)).astype(np.float32))
    def upd(t):
        if _state["light"]: return
        p, i = _sample(P, t, start, loop, jump); r = np.array(per(R, t)); c = per(C, t); bad = ~np.isfinite(p).all(1); r[bad] = 0; p[bad] = p[~bad].mean(0) if (~bad).any() else 0; q = tv[None] * r[:, None, None]
        if streak > 0:
            j = (i - 1) % F if loop else max(i - 1, 0); a, b = (np.array(P[j]), np.array(P[i])) if j != i else (np.array(P[i]), np.array(P[min(i + 1, F - 1)]))
            d = np.nan_to_num(b - a); L = np.linalg.norm(d, axis=1); ok = (L > 1e-6) & (L < jump) & ~bad; u = np.where(ok[:, None], d / np.maximum(L, 1e-9)[:, None], 0); s = np.einsum("vk,pk->pv", tv, u)     # -1 at the tail, 1 at the head
            back = np.clip(-s, 0, 1); q = q * (1 - .75 * back[..., None]) - (back * (L * streak * ok * (r > 0))[:, None])[..., None] * u[:, None]
        if mat.get("sort"):                                 # back to front, and the origin close to the camera so that Blender draws it after the water
            cam = np.array(bpy.context.scene.camera.matrix_world.translation) / SCALE; k = np.argsort(-np.linalg.norm(p - cam, axis=1)); p, q, c = p[k] - cam * .9, q[k], c[k]; o.location = Vector(cam * .9) * SCALE
        me.vertices.foreach_set("co", ((p[:, None] + q) * SCALE).astype(np.float32).ravel()); me.attributes["value"].data.foreach_set("value", np.repeat(c, m).astype(np.float32)); me.update()
    on_frame(upd)
    if not mat.get("sort"): upd(0)
    return o

def flow_points(path, n, frames, speed, spread=0.0, seed=1, radius=1.0, fade=6.0):
    """Points that travel along a polyline (mm) for ever, evenly spread, deterministic. speed: mm per second, constant or animated (negative runs backwards).
    spread: sideways scatter in mm. Returns (points, radius) for animated_points; the balls grow and shrink over `fade` mm at both ends."""
    p = np.array(path, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; rng = np.random.default_rng(seed); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    U = np.cross(T, (0.13, 0.31, 1.0)); U /= np.linalg.norm(U, axis=1)[:, None]; W = np.cross(T, U); a, b = rng.random(n) * 2 * np.pi, np.sqrt(rng.random(n)) * spread
    dist = np.r_[0, np.cumsum([at(speed, k / FPS) / FPS for k in range(frames - 1)])]; q = ((np.arange(n) + rng.random(n) * .8) / n * s[-1] + dist[:, None]) % s[-1]; I = lambda A: np.stack([np.interp(q, s, A[:, k]) for k in range(3)], -1)
    pts = I(p) + (b * np.cos(a))[None, :, None] * I(U) + (b * np.sin(a))[None, :, None] * I(W); r = radius * np.clip(np.minimum(q, s[-1] - q) / fade, 0, 1); return pts.astype(np.float32), r.astype(np.float32)


# ---------------------------------------------------------------- anchors

def anchor(name, pos, parent=None, visible=None, occluders=()):
    """Named point for labels. pos: mm, constant or callable; with parent in the coordinates of that object.
    visible: optional callable t -> bool. occluders: objects that hide the anchor when they lie between it and the camera (more than 1.5 mm in front of it)."""
    if name in _anchors: raise ValueError(f"anchor {name!r} exists already")
    _anchors[name] = dict(pos=pos, parent=parent, visible=visible, occ=list(occluders))

def _project(a, t, cam, res, trees):
    p = Vector(at(a["pos"], t)) * SCALE
    if a["parent"]: p = a["parent"].matrix_world @ p
    q = cam.matrix_world.inverted() @ p; d = cam.data
    if q.z > -d.clip_start: return -1.0, -1.0, 0
    f = d.lens / d.sensor_width * res[0]; x, y = res[0] / 2 + q.x / -q.z * f, res[1] / 2 - q.y / -q.z * f; v = 0 <= x < res[0] and 0 <= y < res[1]
    if v and a["visible"]: v = bool(a["visible"](t))
    for o in a["occ"] if v else ():
        k = (o.name, o.get("cut_version", 0))
        if k not in trees: trees[k] = BVHTree.FromPolygons([x.co for x in o.data.vertices], [x.vertices[:] for x in o.data.polygons])
        inv = o.matrix_world.inverted(); s, e = inv @ cam.matrix_world.translation, inv @ p; L = (e - s).length; h = trees[k].ray_cast(s, (e - s).normalized(), L)
        if h[0] is not None and h[3] < L - 1.5 * SCALE: v = False; break
    return x, y, int(v)

def export_anchors(path):
    """Pixel position (1920x1080, origin top left) and visibility of every anchor in every frame."""
    s = bpy.context.scene; res = (1920, 1080); out = {n: dict(x=[], y=[], v=[]) for n in _anchors}; trees = {}; _state["light"] = True
    try:
        for f in range(s.frame_start, s.frame_end + 1):
            s.frame_set(f)
            for n, a in _anchors.items():
                x, y, v = _project(a, f / FPS, s.camera, res, trees); o = out[n]; o["x"].append(round(x, 2)); o["y"].append(round(y, 2)); o["v"].append(v)
    finally: _state["light"] = False
    tmp = path + ".tmp"
    with open(tmp, "w") as h: json.dump(dict(width=res[0], height=res[1], fps=FPS, frames=s.frame_end + 1, anchors=out), h, separators=(",", ":"))
    os.replace(tmp, path)
