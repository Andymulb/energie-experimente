"""Small additions to lib/blender_common.py that only this film needs: shots that switch themselves on and off, extra shapes, the CD, the skin of the water."""
import math, os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import blender_common as bc
from blender_common import Geo, SCALE, FPS

ENERGY = "#FFD23F"

class Shot:
    """Everything made inside `with Shot(a, b):` exists only from a to b seconds and costs no time outside of it."""
    def __init__(self, a, b): self.a, self.b = round(a * FPS), round(b * FPS)
    def on(self, t): return self.a <= round(t * FPS) < self.b
    def __enter__(self): self.n, self.old = len(bc._updaters), set(bpy.data.objects); return self
    def __exit__(self, *e):
        if e[0]: return
        new = [o for o in bpy.data.objects if o not in self.old]; fns = bc._updaters[self.n:]; del bc._updaters[self.n:]
        def upd(t):
            on = self.on(t)
            for o in new: o.hide_render = not on
            if on:
                for f in fns: f(t)
        bc.on_frame(upd); upd(self.a / FPS)

def when(obj, fn):
    """Visible while fn(t) is true."""
    bc.on_frame(lambda t: setattr(obj, "hide_render", not fn(t))); return obj

def rounded_box(lo, hi, r=3.0, n=4):
    """Box with round edges."""
    lo, hi = np.array(lo, float), np.array(hi, float); r = min(r, (hi - lo).min() / 2 - 1e-3); c = r * (1 - np.cos(np.linspace(0, np.pi / 2, n + 1))); V, F, k = [], [], 0
    L = [np.unique(np.r_[lo[a] + c, hi[a] - c]) for a in range(3)]
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3; A, B = np.meshgrid(L[u], L[v], indexing="ij"); m, q = A.shape; i = np.arange(m * q).reshape(m, q); f = np.vstack([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)])
        for side in (lo, hi):
            p = np.zeros((m * q, 3)); p[:, u], p[:, v], p[:, a] = A.ravel(), B.ravel(), side[a]; inner = np.clip(p, lo + r, hi - r); d = p - inner; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
            V.append(inner + r * d); F.append((f if side is hi else f[:, ::-1]) + k); k += m * q
    return bc._weld(Geo(np.vstack(V), np.vstack(F)))

def ring_sector(r0, r1, a0, a1, h0, h1, seg=40, bevel=0.0):
    """Curved bar around the x axis: radius r0..r1, angles a0..a1 (degrees from +y to +z), length h0..h1 along x."""
    a = np.radians(np.linspace(a0, a1, seg + 1)); b = bevel; prof = [(h0, r0), (h1, r0), (h1, r1), (h0, r1)] if not b else [(h0 + b, r0), (h1 - b, r0), (h1, r0 + b), (h1, r1 - b), (h1 - b, r1), (h0 + b, r1), (h0, r1 - b), (h0, r0 + b)]
    m = len(prof); V = np.array([[(x, r * math.cos(t), r * math.sin(t)) for x, r in prof] for t in a]).reshape(-1, 3); F = []
    for i in range(seg):
        for k in range(m): p, q, s, u = i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k; F += [(p, s, q), (p, u, s)]
    e = seg * m
    for k in range(1, m - 1): F += [(0, k, k + 1), (e, e + k + 1, e + k)]
    g = Geo(V, F); return g if signed_volume(g) > 0 else Geo(V, np.array(F)[:, ::-1])

def signed_volume(g): a, b, c = (g.v[g.f[:, k]] for k in range(3)); return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)

def disc_x(r0, r1, x0, x1, seg=128):
    """Flat ring around the x axis."""
    b = .15; return bc.lathe([(r0, x0), (r1 - b, x0), (r1, x0 + b), (r1, x1 - b), (r1 - b, x1), (r0, x1)], seg).rotate(y=90)

def torus(r, thick, seg=48, sides=12):
    a, b = np.linspace(0, 2 * np.pi, seg, endpoint=False), np.linspace(0, 2 * np.pi, sides, endpoint=False); A, B = np.meshgrid(a, b, indexing="ij"); R = r + thick * np.cos(B); V = np.stack([R * np.cos(A), R * np.sin(A), thick * np.sin(B)], -1).reshape(-1, 3)
    i = np.arange(seg * sides).reshape(seg, sides); j = np.roll(i, -1, 0); k = np.roll(i, -1, 1); l = np.roll(j, -1, 1); return Geo(V, np.vstack([np.stack([i, j, l], -1).reshape(-1, 3), np.stack([i, l, k], -1).reshape(-1, 3)]))

def extrude(outline, z0, z1):
    """Prism with a simple, closed outline [(x, y), ...] (counter-clockwise)."""
    from mathutils.geometry import tessellate_polygon
    P = np.array(outline, float); n = len(P); T = np.array(tessellate_polygon([[Vector((x, y, 0)) for x, y in P]])); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; flip = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) < 0; T[flip] = T[flip][:, ::-1]
    k = np.arange(n); l = (k + 1) % n; return Geo(np.vstack([np.c_[P, np.full(n, z0)], np.c_[P, np.full(n, z1)]]), np.vstack([T[:, ::-1], T + n, np.stack([k, l, l + n], 1), np.stack([k, l + n, k + n], 1)]))

def silver(name="CD", rainbow=.35, center=None):
    """Bright mirror side of a CD. The faint rainbow stays where the light is while the disc turns below it (center: the axis, a point in mm)."""
    m, N, L, p = bc._new_mat(name); bc._set(p, color=bc._hex("#E9EEF2"), metal=.55, rough=.22, spec=.6, emit=bc._hex("#DDE6EC"), emit_strength=.10)
    if center is not None and rainbow:
        e = bpy.data.objects.new("light of " + name, None); bpy.context.scene.collection.objects.link(e); e.location = Vector(center) * SCALE; tc, sep, at = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMath"); tc.object = e; at.operation = "ARCTAN2"
        ramp, mix = N.new("ShaderNodeValToRGB"), N.new("ShaderNodeMixRGB"); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = -math.pi, math.pi; mix.inputs[0].default_value = rainbow; mix.inputs[1].default_value = bc._hex("#E9EEF2"); el = ramp.color_ramp.elements
        W = "#E9EEF2"; stops = []
        for c in (.14, .64): stops += [(c - .10, W), (c - .06, "#9FB4F0"), (c - .03, "#93DDE6"), (c, "#A9EBB4"), (c + .03, "#F4EFA0"), (c + .06, "#F5B9A6"), (c + .10, W)]
        el[0].position, el[0].color = 0, bc._hex(W); el[1].position, el[1].color = 1, bc._hex(W)
        for q, c in stops: x = el.new(q); x.color = bc._hex(c)
        L.new(tc.outputs["Object"], sep.inputs[0]); L.new(sep.outputs["Z"], at.inputs[0]); L.new(sep.outputs["Y"], at.inputs[1]); L.new(at.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], ramp.inputs[0]); L.new(ramp.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], p.inputs["Base Color"])
    return m

def wet(mat, shine=1.0):
    """Gives flowing water (a material from bc.water) the look of a smooth wet surface: a white glint on the side of the light and a bright edge on the other side, where real water
    collects the light. Both depend only on the direction of the surface to the camera, so they are free of noise."""
    N, L = mat.node_tree.nodes, mat.node_tree.links; p = N["Principled BSDF"]; geo, vt, sep = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeVectorTransform"), N.new("ShaderNodeSeparateXYZ"); vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "CAMERA"; L.new(geo.outputs["Normal"], vt.inputs[0]); L.new(vt.outputs[0], sep.inputs[0])
    def math_(op, a, b): n = N.new("ShaderNodeMath"); n.operation = op; [L.new(v, n.inputs[i]) if hasattr(v, "links") else setattr(n.inputs[i], "default_value", v) for i, v in enumerate((a, b))]; return n.outputs[0]
    def bell(cx, wx, cy, wy):
        a, b = (math_("POWER", math_("ABSOLUTE", math_("SUBTRACT", sep.outputs[k], c), 0), 2.0) for k, c in ((0, cx), (1, cy))); return math_("EXPONENT", math_("MULTIPLY", math_("ADD", math_("DIVIDE", a, wx), math_("DIVIDE", b, wy)), -1.0), 0)
    glint, back = bell(-.48, .012, .22, .16), bell(.80, .03, -.25, .22); e = math_("ADD", math_("MULTIPLY", glint, .95 * shine), math_("ADD", math_("MULTIPLY", back, .30 * shine), .08)); L.new(e, p.inputs["Emission Strength"])
    mix = N.new("ShaderNodeMixRGB"); mix.inputs[1].default_value = bc._hex("#63C3FF"); mix.inputs[2].default_value = (1, 1, 1, 1); L.new(glint, mix.inputs[0]); L.new(mix.outputs[0], p.inputs["Emission Color"])
    haze = N["haze"]; out = [l.to_socket for l in haze.outputs[0].links]; m = math_("MAXIMUM", haze.outputs[0], math_("MULTIPLY", glint, .95)); [L.new(m, s) for s in out]; return mat

def frames_mesh(name, folder, index, mat, keep=None):
    """The skin of the water from surface.py: another mesh in every frame. index(t): number of the frame in the file. The origin lies near the camera, so that Blender draws it after
    the water at rest."""
    v, f, vs, fs = (np.load(os.path.join(folder, f"skin_{k}.npy"), mmap_mode="r") for k in ("v", "f", "vs", "fs")); me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o.visible_shadow = True; last = [None]
    def upd(t):
        if bc._state["light"]: return
        i = index(t); V = np.array(v[vs[i]:vs[i + 1]], np.float32); F = np.array(f[fs[i]:fs[i + 1]], np.int32); cam = np.array(bpy.context.scene.camera.matrix_world.translation) / SCALE * .9
        if keep is not None: ok = keep(V)[F].all(1); F = F[ok]
        if last[0] != i:
            me.clear_geometry(); me.vertices.add(len(V)); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); last[0] = i
        me.vertices.foreach_set("co", ((V - cam) * SCALE).astype(np.float32).ravel()); me.update(calc_edges=True); o.location = Vector(cam) * SCALE
    bc.on_frame(upd); return o

def basin_block(name, xs, ys, bottom, height, mat, corner=12.0, sides=(-48.4, 48.4, -48.4, 48.4)):
    """Like bc.water_block, but with the round corners of the printed basins. sides: x and y of the walls; a side of the grid that ends before them stays straight."""
    X, Y = np.meshgrid(np.asarray(xs, float), np.asarray(ys, float), indexing="ij"); x0, x1, y0, y1 = sides; r = corner; dx = np.maximum(X - (x1 - r), 0) - np.maximum((x0 + r) - X, 0); dy = np.maximum(Y - (y1 - r), 0) - np.maximum((y0 + r) - Y, 0); d = np.hypot(dx, dy); k = np.where((dx != 0) & (dy != 0) & (d > r), r / np.maximum(d, 1e-9), 1.0); X, Y = X - dx * (1 - k), Y - dy * (1 - k)
    nx, ny = X.shape; idx = np.arange(nx * ny).reshape(nx, ny); quad = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); rim = np.r_[idx[:, 0], idx[-1, :], idx[::-1, -1], idx[0, ::-1]]; faces, n, order = [quad], nx * ny, []
    for q in (idx[:, 0], idx[-1, :], idx[::-1, -1], idx[0, ::-1]): m = len(q); a = n + np.arange(m - 1); faces.append(np.stack([a + m, a + m + 1, a + 1, a], -1)); order.append(q); n += 2 * m
    faces.append(quad[:, ::-1] + n)
    def verts(t):
        P = np.stack([X, Y, np.asarray(bc.at(height, t), float) * np.ones_like(X)], -1).reshape(-1, 3); out = [P]
        for q in order: a = P[q].copy(); b = a.copy(); b[:, 2] = bottom; out += [a, b]
        low = P.copy(); low[:, 2] = bottom; return np.vstack(out + [low])
    o = bc.animated_mesh(name, verts, np.vstack(faces), mat); o.visible_shadow = False; return o

def limb(path, radii, seg=40):
    """Round body along a path whose radius changes: radii at even steps from the tip on. The tip is closed by a half ball."""
    p = bc.smooth_path(path, 1.0); n = len(p); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii); r = np.convolve(np.pad(r, 8, mode="edge"), np.ones(17) / 17, "valid"); d = p[0] - p[1]; d /= np.linalg.norm(d); a = np.linspace(math.pi / 2, 0, 14)[:-1]
    p = np.vstack([p[0] + d * r[0] * np.sin(a)[:, None], p]); r = np.r_[r[0] * np.cos(a), r]; r[0] = 1e-3; g = bc.tube(p, 1.0, seg=seg); k = np.arange(len(p) * seg) // seg; v = g.v.copy(); v[:len(k)] = p[k] + (g.v[:len(k)] - p[k]) * r[k][:, None]; return Geo(v, g.f)

def hand(name, grip, mat, nail_mat, open_):
    """Hand that holds something of radius `grip` between finger and thumb. The turning axis is x, the hand lies at x < 0, the finger tips at x = 0. One closed smooth skin (overlapping
    limbs, remeshed and smoothed). open_(t) -> mm that finger and thumb move away from the axis. Returns the objects, to be placed and turned together."""
    i, m = grip + 7.4, grip + 8.4
    limbs = [([(0, 0, i), (-20, -1, i + 5), (-42, -4, i + 14), (-64, -8, i + 17), (-88, -12, i + 12), (-125, -14, 14), (-168, -14, 4)], [7.4, 8.2, 8.8, 9.4, 10.5, 13, 16, 18, 18]),
             ([(0, 0, -m), (-16, 0, -m - 2), (-34, -1, -m - 8), (-62, -4, -m - 8), (-96, -9, -14), (-132, -13, -4), (-168, -14, 2)], [8.4, 9.6, 10, 10.4, 12, 15, 18, 19, 18]),
             ([(-46, -22, 0), (-33, -23, 7), (-33, -25, 22), (-50, -26, i + 11), (-88, -29, i + 9), (-168, -18, 4)], [7.6, 8.2, 8.8, 9.6, 11, 13, 16, 18]),
             ([(-54, -38, -3), (-41, -39, 4), (-41, -41, 17), (-57, -43, 28), (-93, -44, 25), (-168, -21, 3)], [7.4, 8.0, 8.6, 9.4, 11, 13, 16, 18]),
             ([(-66, -53, -5), (-55, -54, 1), (-55, -56, 11), (-70, -58, 20), (-99, -57, 17), (-168, -23, 2)], [6.6, 7.2, 7.8, 8.6, 10, 13, 16, 18]),
             ([(-88, -26, 2), (-125, -24, 3), (-170, -17, 3), (-240, -17, 0), (-420, -17, -14)], [14, 20, 22, 23, 26, 30, 34, 37])]
    g = None
    for p, r in limbs: b = limb(p, r); g = b if g is None else g + b
    o = bc.add(name, g, mat); q = o.modifiers.new("skin", "REMESH"); q.mode, q.voxel_size, q.use_smooth_shade = "VOXEL", 1.5 * SCALE, True; q = o.modifiers.new("even", "SMOOTH"); q.factor, q.iterations = .5, 14
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; me.materials.clear(); me.materials.append(mat); objs = [o]
    # nails: small patches that lie on the skin, found by looking from outside along z
    n = len(me.vertices); v = np.empty(3 * n, np.float32); me.vertices.foreach_get("co", v); tree = BVHTree.FromPolygons([Vector(x) for x in v.reshape(-1, 3) / SCALE], [tuple(x.vertices) for x in me.polygons])
    rho, phi = np.linspace(0, 1, 11), np.linspace(0, 2 * np.pi, 48, endpoint=False)
    for side in (1, -1):
        V = [];  F = []
        for a in rho:
            for b in phi:
                x, y = -.8 + 5.8 * a * math.cos(b), 4.1 * a * math.sin(b); hit = tree.ray_cast(Vector((x, y, side * 60)), Vector((0, 0, -side)))[0]; V.append((x, y, hit.z + side * (.5 * (1 - a ** 6) - .12)))
        for a in range(10):
            for b in range(48): c = (b + 1) % 48; p, q, r, s = a * 48 + b, a * 48 + c, a * 48 + 48 + c, a * 48 + 48 + b; F += [(p, s, r), (p, r, q)] if side > 0 else [(p, r, s), (p, q, r)]
        objs.append(bc.add(f"{name} nail {side}", bc._weld(Geo(V, F)), nail_mat, angle=None))
    for k in objs:
        v = np.empty(3 * len(k.data.vertices), np.float32); k.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / SCALE; w = np.clip((v[:, 0] + 95) / 95, 0, 1); w = w * w * (3 - 2 * w) * np.clip((v[:, 1] + 17) / 8, 0, 1) * np.sign(v[:, 2])   # only finger and thumb open
        def upd(t, k=k, v=v, w=w): u = v.copy(); u[:, 2] += w * bc.at(open_, t); k.data.vertices.foreach_set("co", (u * SCALE).astype(np.float32).ravel()); k.data.update()
        bc.on_frame(upd)
    return objs

def beads(name, pos, n, radius=2.2, value=0.0, colors=(ENERGY, bc.HEAT), detail=3, emit=.75):
    """Glowing balls. pos(t) -> (n, 3) with NaN for hidden ones, radius(t) and value(t) -> (n,) or numbers. value picks the colour: 0 energy, 1 heat."""
    tv, tf = bc._ico(detail); m = len(tv); mat, N, L, p = bc._new_mat("beads " + name); bc._set(p, rough=.4, spec=.35, emit_strength=emit); a, r = N.new("ShaderNodeAttribute"), N.new("ShaderNodeValToRGB"); a.attribute_name = "value"; e = r.color_ramp.elements
    e[0].color, e[1].color = bc._hex(colors[0]), bc._hex(colors[-1])
    for q, c in enumerate(colors[1:-1], 1): x = e.new(q / (len(colors) - 1)); x.color = bc._hex(c)
    L.new(a.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"]); L.new(r.outputs[0], p.inputs["Emission Color"])
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); f = (tf[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, 3).astype(np.int32)
    me.vertices.add(n * m); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.update(calc_edges=True); me.attributes.new("value", "FLOAT", "POINT"); me.materials.append(mat)
    def upd(t):
        if bc._state["light"]: return
        p = np.array(bc.at(pos, t), float).reshape(n, 3); rr = np.broadcast_to(np.asarray(bc.at(radius, t), float), (n,)).copy(); c = np.broadcast_to(np.asarray(bc.at(value, t), float), (n,)); bad = ~np.isfinite(p).all(1); rr[bad] = 0; p[bad] = p[~bad].mean(0) if (~bad).any() else 0
        me.vertices.foreach_set("co", ((p[:, None] + tv[None] * rr[:, None, None]) * SCALE).astype(np.float32).ravel()); me.attributes["value"].data.foreach_set("value", np.repeat(c, m).astype(np.float32)); me.update()
    bc.on_frame(upd); return o

def dashes(name, path, mat, grow, width=1.6, dash=9.0, gap=7.0, extra=None):
    """Dashed line that grows along a path. grow(t): 0 to 1. extra(t) -> scale of the width."""
    p = bc.smooth_path(path, 1.0); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, round((s[-1] + gap) / (dash + gap))); gap = (s[-1] - n * dash) / (n - 1); at = lambda q: np.stack([np.interp(q, s, p[:, k]) for k in range(3)], -1); objs = []
    for i in range(n):
        a = i * (dash + gap); q = np.linspace(a, min(a + dash, s[-1]), 7); g = bc.tube(at(q), width, seg=16); c = at(np.array([a + dash / 2]))[0]; o = bc.add(f"{name} {i}", g.move(*-c), mat, shadow=False)
        def size(t, a=a): k = min(max((bc.at(grow, t) * (s[-1] + dash) - a) / dash, 0), 1); return max(k, 1e-3) * (bc.at(extra, t) if extra else 1)
        bc.place(o, tuple(c), scale=size); objs.append((o, c))
    return objs
