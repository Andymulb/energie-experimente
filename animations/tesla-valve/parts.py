"""Building blocks for scene.py of the film "tesla-valve": tracers with bent tails, water in cup and channel, falling stream, stand, bowl, jug, stopwatch.
Lengths in mm. "Part coordinates" are those of the STL file: z = 0 is the window, +y the end LEICHT, -y the end SCHWER."""
import math, os, tempfile
import bpy, numpy as np
import blender_common as bc
from blender_common import Track, at

DATA = os.environ.get("ANIM_DATA") or os.path.join(tempfile.gettempdir(), "anim-tesla-valve")
CUT, FRONT = 1.9, 2.32                                  # the cutaway removes everything in front of z = CUT, the water behind it begins at FRONT, tracers swim between
G = 9810.0                                              # mm/s2

def data(name):
    p = os.path.join(DATA, name + ".npz")
    if not os.path.exists(p): raise RuntimeError(f"{name}.npz is missing in the data folder. Run flow.py first (see README.md) and set ANIM_DATA to the same folder.")
    return np.load(p)

def pose(a): return (90, a, 180)
def world(p, a, x=0.0):
    """Part coordinates to scene coordinates for a valve at x. a = 0: LEICHT on top, 180: SCHWER on top."""
    p = np.asarray(p, float); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u, w = -p[..., 0], p[..., 1]; return np.stack([x + u * c - w * s, p[..., 2], u * s + w * c], -1)


# ---------------------------------------------------------------- materials

def white(emit=.35):
    m = bc.plastic("#F7F9FA", rough=.9); p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value = (1, 1, 1, 1); p.inputs["Emission Strength"].default_value = emit; p.inputs["Coat Weight"].default_value = 0; return m

RAMP = [(0, "#F4FBFF"), (.18, "#BFE0F8"), (.38, "#4E9DE0"), (.62, "#0F56A8"), (1, "#062A66")]
def tracer_mat(name="tracer"):
    """Flat colours without light and shadow, so that the colour only means speed."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = "DITHERED"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    a, r, e, o = N.new("ShaderNodeAttribute"), N.new("ShaderNodeValToRGB"), N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial"); a.attribute_name = "value"; k = r.color_ramp.elements
    k[0].color, k[1].color = bc._hex(RAMP[0][1]), bc._hex(RAMP[-1][1])
    for q, c in RAMP[1:-1]: x = k.new(q); x.color = bc._hex(c)
    L.new(a.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); return m


# ---------------------------------------------------------------- tracers

def ribbons(name, n, k, points, mat, head=10):
    """n flat ribbons in the plane of the channel. points(t) -> (path (n, k, 2) head first, half width (n, k), z (n,), value (n,)) or None if nothing is to be seen."""
    m = 2 * k + head; ang = np.linspace(0, 2 * np.pi, head, endpoint=False); ci = np.stack([np.cos(ang), np.sin(ang)], 1); i = np.arange(k - 1)
    f = np.vstack([np.stack([i, i + 1, k + i + 1], 1), np.stack([i, k + i + 1, k + i], 1), np.stack([np.full(head - 2, 2 * k), 2 * k + np.arange(1, head - 1), 2 * k + np.arange(2, head)], 1)])
    faces = (f[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, 3).astype(np.int32); me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.vertices.add(n * m); me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel()); me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 3, dtype=np.int32))
    me.update(calc_edges=True); me.attributes.new("value", "FLOAT", "POINT"); me.materials.append(mat); o.visible_shadow = False
    def upd(t):
        if bc._state["light"]: return
        r = points(t); o.hide_render = r is None
        if r is None: return
        P, w, z, v = r; T = np.empty_like(P); T[:, 1:-1] = P[:, :-2] - P[:, 2:]; T[:, 0] = P[:, 0] - P[:, 1]; T[:, -1] = P[:, -2] - P[:, -1]; L = np.linalg.norm(T, axis=-1, keepdims=True); T = np.where(L > 1e-6, T / np.maximum(L, 1e-6), 0)
        S = np.stack([-T[..., 1], T[..., 0]], -1) * w[..., None]; V = np.empty((n, m, 3), np.float32); V[:, :k, :2] = P + S; V[:, k:2 * k, :2] = P - S; V[:, 2 * k:, :2] = P[:, :1] + ci[None] * w[:, :1, None]; V[..., 2] = z[:, None]
        me.vertices.foreach_set("co", (V * bc.SCALE).ravel()); me.attributes["value"].data.foreach_set("value", np.repeat(v, m).astype(np.float32)); me.update()
    bc.on_frame(upd); return o

def levels(n): return CUT + .05 + .34 * ((np.arange(n) * 7919) % n) / n              # own depth for every tracer, so that crossing ones do not flicker

def fast_tracers(name, case, start, end, tiles, radius, first=0, tail=8, lim=None, share=1.0, scale=1.0):
    """Tracers of the fast simulation, one entry per video frame from time `start` on. tiles: which copies of the two loops. radius: mm, animated. lim: |y| at which they fade out.
    share: part of the tracers, animated (soft)."""
    d = data(case); pos, spd = d["pos"], d["v"]; n0 = pos.shape[1]; tiles = np.array(tiles); n = n0 * len(tiles); per = float(d["y"][-1] - d["y"][0] + d["y"][1] - d["y"][0]); off = tail + first; z = np.tile(levels(n0), len(tiles)); f0 = round(start * bc.FPS); rank = np.random.default_rng(3).permutation(n0) / n0
    lim = lim or (tiles.min() * per - 14.0, (tiles.max() + 1) * per - 14.0); lo, hi = lim if np.ndim(lim) else (-lim, lim)
    def points(t):
        r = at(radius, t)
        if not start <= t < end or r <= 0: return None
        i = round(t * bc.FPS) - f0 + off; P = np.array(pos[i - tail:i + 1])[::-1].transpose(1, 0, 2)          # (n0, tail + 1, 3), head first
        shift = np.floor((P[:, 0, 1] + 14.0) / per) * per; P[..., 1] -= shift[:, None]; s = np.array(spd[max(i - 3, 0):i + 1]).mean(0); q = at(share, t)
        h = P[:, 0, 2]; w = r * np.clip((3.6 - h) / .4, 0, 1) * np.clip((h - 1.12) / .25, 0, 1) * np.clip((q - rank) / .06 + 1, 0, 1) * (.35 + .65 * np.clip(s / .1, 0, 1)); w = w[:, None] * (1 - np.linspace(0, 1, tail + 1) ** 1.6 * .92)
        Q = np.concatenate([P[..., :2] + (0, m * per) for m in tiles]); w = np.tile(w, (len(tiles), 1)); w = w * np.clip(np.minimum(Q[..., 1] - lo, hi - Q[..., 1]) / 1.2, 0, 1)
        return Q, w, z, np.tile(np.clip(s / .9, 0, 1), len(tiles))
    return ribbons(name, n, tail + 1, points, tracer_mat())

def leg_tracers(name, path, n, speed, start, end, radius, tail=8, seed=1):
    """Tracers along a straight piece of channel (the two ends of the zigzag, which the simulation does not contain). speed: mean in mm of film picture per second."""
    A, B = np.array(path[0], float), np.array(path[1], float); L = np.linalg.norm(B - A); u = (B - A) / L; s = np.array([-u[1], u[0]]); rng = np.random.default_rng(seed); e = np.linspace(-.93, .93, n); rng.shuffle(e); v = speed * 1.6 * (1 - e ** 4); p0 = rng.random(n) * L; z = levels(n)
    def points(t):
        r = at(radius, t)
        if not start <= t < end or r <= 0: return None
        h = (p0 + v * t) % L; q = h[:, None] - v[:, None] * np.arange(tail + 1) / bc.FPS; P = A + q[..., None] * u + (e * 1.45)[:, None, None] * s; w = r * np.clip(np.minimum(q, L - q) / 1.0, 0, 1) * (1 - np.linspace(0, 1, tail + 1) ** 1.6 * .92)
        return P, w, z, np.clip(v * 40 / 900, 0, 1)
    return ribbons(name, n, tail + 1, points, tracer_mat())

def creeping(name, start, end, phase, sign, radius=.24, thread=.05, glow=0.0, lim=22.0, gap=3.4, tail=1.5):
    """Creeping water: thin threads along the flow lines and drops that run along them. phase: way of a mean drop in mm, animated. sign: +1 towards LEICHT (hard way), -1 towards SCHWER.
    Both directions use the same lines, because the creeping flow only turns its sign round (checked in flow.py)."""
    d = data("creep"); LN, dt = d["lines"][::2], float(d["dt"]); nl, M = LN.shape[:2]; g = int(round(gap / dt)); K = 12; idx = [np.arange(-(M // g) - 1, M // g + 2) for _ in range(nl)]; use = []
    for l in range(nl): y = LN[l, :, 1]; inside = np.flatnonzero(np.abs(y) < lim); use.append((max(inside[0] - 5, 0), min(inside[-1] + 5, M - 1)))
    cnt = [(b - a) // g + 2 for a, b in use]; own = np.repeat(np.arange(nl), cnt); num = np.concatenate([np.arange(c) for c in cnt]); n = len(own); a0 = np.array([u[0] for u in use])[own]; b0 = np.array([u[1] for u in use])[own]; z = levels(n) * .5 + (CUT + .39) * .5 - .01; ph = (np.random.default_rng(5).random(nl) * g)[own]; back = np.linspace(0, tail / dt, K)
    def sample(l, x):
        x = np.clip(x, 0, M - 1.001); i = x.astype(int); u = (x - i)[..., None]; return LN[l, i, :2] * (1 - u) + LN[l, i + 1, :2] * u
    def drops(t):
        if not start <= t < end: return None
        x = a0 + num * g + (ph + sign * at(phase, t) / dt) % g; q = x[:, None] - sign * back; P = sample(own[:, None], q); w = radius * (1 - np.linspace(0, 1, K) ** 1.6 * .9) * np.clip((lim - .3 - np.abs(P[..., 1])) / 1.2, 0, 1) * ((q > a0[:, None]) & (q < b0[:, None]))
        return P, w, z, np.zeros(n)
    N = 260; TH = np.stack([sample(np.full(N, l), np.linspace(a, b, N)) for l, (a, b) in enumerate(use)]); base = np.clip((lim - .15 - np.abs(TH[..., 1])) / .3, 0, 1)
    def threads(t): return (TH, base * thread * (1 + 1.3 * at(glow, t)), np.linspace(CUT + .30, CUT + .38, nl), np.full(nl, .17 * (1 - at(glow, t)))) if start <= t < end else None
    return ribbons(name + " drops", n, K, drops, tracer_mat()), ribbons(name + " threads", nl, N, threads, tracer_mat())


# ---------------------------------------------------------------- water that runs out

class Run:
    """Water of one valve over the whole film, in real time. top: LEICHT or SCHWER.
    starts: times at which the level passes the line downwards. hold: until the first start the water stands still at the line. pours: {start: (first water, end of pouring, level before)}"""
    def __init__(self, top, starts, pours={}, still=0.0, t_end=90.0, drained=()):
        L = data("shapes")[top + "_level"]; T, Y, Q = L.T; self.sign = 1 if top == "LEICHT" else -1; self.x0 = 3.7 if top == "LEICHT" else .5; self.mouth = .5 if top == "LEICHT" else 3.7; self.empty = T[-1]; self.low = Y[-1]
        self.t = np.arange(0, t_end + .01, 1 / 120); lv = np.full(len(self.t), self.low); q = np.zeros(len(self.t)); fr = np.full(len(self.t), -77.0); self.spans = []; self.fill = (-1, -1)
        for s in starts:
            p = pours.get(s); a = p[0] if p else s; b = s + self.empty + .6; k = (self.t >= a) & (self.t < b); x = self.t[k] - s; lv[k] = np.interp(x, T, Y); q[k] = np.where(x < self.empty, np.interp(x, T, Q), Q[-1] * np.clip(1 - (x - self.empty) / .6, 0, 1) ** 1.3)
            fr[k] = np.where(x < self.empty, 77.0, 77 - 154 * np.clip((x - self.empty) / .6, 0, 1) ** 1.25)
            if not p: k = (self.t < s) & (self.t >= s - still); lv[k] = np.interp(0, T, Y); fr[k] = 77.0
            else:
                full, before = p[1], p[2]; k = (self.t >= a) & (self.t < full); u = (self.t[k] - a) / (full - a); lv[k] = before + (np.interp(full - s, T, Y) - before) * u
                if before <= self.low + .1: k = (self.t >= a) & (self.t < a + .22); u = (self.t[k] - a) / .22; fr[k] = 77 - 154 * u; q[k] = 0; self.fill = (a, a + .22); a += .22
                else: a = self.spans.pop()[0]                      # the stream has never stopped
            self.spans.append((a, b))
        self.lv, self.q, self.fr = lv, q, fr; self.out = np.cumsum(q) / 120
    def level(self, t): return float(np.interp(t, self.t, self.lv))
    def flow(self, t): return float(np.interp(t, self.t, self.q))
    def front(self, t): return float(np.interp(t, self.t, self.fr))
    def volume(self, t, since=0.0): return float(np.interp(t, self.t, self.out) - np.interp(since, self.t, self.out))


def cup_water(name, run, level, z_front=1.5, mat=None):
    """Water in the upper cup: columns between the sloping bottom of the hollow and the level. Part coordinates."""
    xs = np.unique(np.r_[np.linspace(-20.9, 20.9, 33), run.x0 - 1.5, run.x0 + 1.5]); zs = np.unique(np.r_[np.linspace(z_front, 28.9, 20), 9.4]); X, Z = np.meshgrid(xs, zs, indexing="ij"); half = np.minimum(20.9, 30.3 - Z); X = np.clip(X, -half, half); nx, nz = X.shape
    B = 76.1 + np.maximum(0, np.abs(X - run.x0) - 1.5) * math.tan(math.radians(20)) + (Z - 1.4) * math.tan(math.radians(25)); i = np.arange(nx * nz).reshape(nx, nz); n = nx * nz
    q = lambda i: np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); f = [q(i), q(i)[:, ::-1] + n]
    for r in (i[:, 0], i[-1, :], i[::-1, -1], i[0, ::-1]): f.append(np.stack([r[:-1], r[:-1] + n, r[1:] + n, r[1:]], -1))
    def verts(t): top = np.maximum(level(t), B); return np.vstack([np.stack([X, run.sign * top, Z], -1).reshape(-1, 3), np.stack([X, run.sign * np.minimum(B, top), Z], -1).reshape(-1, 3)])
    return bc.animated_mesh(name, verts, np.vstack(f), mat or bc.water(inner=.45), angle=40)

def channel_geo(): d = data("shapes"); return bc.Geo(d["v"], d["f"])
def ink_geo(): d = data("shapes"); return bc.Geo(d["ink_v"], d["ink_f"])

class Steady:
    """Stands in for Run where the water simply keeps running (slow motion)."""
    def __init__(self, top, q): self.sign = 1 if top == "LEICHT" else -1; self.x0, self.mouth = (3.7, .5) if self.sign > 0 else (.5, 3.7); self.spans = [(-9, 999)]; self.flow = lambda t: q

def stream(name, run, x, zfloor, slow=1.0, mat=None):
    """Free stream from the lower mouth into the bowl, in scene coordinates. It gets faster and thinner on its way: v = sqrt(u^2 + 2 g d), section = flow / v."""
    N, S = 46, 20; a = np.linspace(0, 2 * np.pi, S, endpoint=False); X = x + (-1 if run.sign > 0 else 1) * run.mouth; Yc = 2.7; i = np.arange(N - 1)[:, None] * S; k = np.arange(S); l = (k + 1) % S
    f = np.stack([i + k, i + S + k, i + S + l, i + l], -1).reshape(-1, 4)
    def verts(t):
        d0 = d1 = 0.0; u = 300.0
        for s, e in run.spans:
            if s <= t < e + .35: u = max(run.flow(min(t, e - .02)) / 9.2, 60.0); d1 = u * (t - s) + G / 2 * (t - s) ** 2; d0 = 0 if t < e else u * (t - e) + G / 2 * (t - e) ** 2
        w = t / slow; drop = -75.2 - at(zfloor, t); d0, d1 = min(d0, drop), min(d1, drop); d = np.linspace(d0, d1, N); q = max(run.flow(t), u * 9.2 * .25); v = np.sqrt(u * u + 2 * G * d); r = np.sqrt(q / v / np.pi)
        if d1 - d0 < .5: r = r * 0
        r = r * (1 + .07 * np.sin(d / 3.1 - w * 61) * np.clip(d / 30, 0, 1) + .05 * np.sin(d / 7.3 - w * 47 + 1)); cap = np.sqrt(np.clip(np.minimum(d - d0 if d0 > 0 else 9, d1 - d if d1 < drop else 9), 0, 2) / 2); r = r * cap
        cx = X + .35 * np.clip(d / 60, 0, 1) * np.sin(d / 23 - w * 9); return np.stack([cx[:, None] + r[:, None] * np.cos(a), Yc + r[:, None] * np.sin(a), np.repeat((-75.2 - d)[:, None], S, 1)], -1).reshape(-1, 3)
    return bc.animated_mesh(name, verts, f, mat or bc.water(inner=.62, edge=.95), shadow=False)


# ---------------------------------------------------------------- things around the valve

def slab(lo, hi, bevel=1.0):
    """Box with bevelled long edges in front view (x, z), so that it catches light."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi; b = min(bevel, (x1 - x0) / 3, (z1 - z0) / 3, (y1 - y0) / 3); ring = lambda e, y: [(x0 + e, y, z0 + e + (b - e)), (x0 + e + (b - e), y, z0 + e), (x1 - b, y, z0 + e), (x1 - e, y, z0 + b), (x1 - e, y, z1 - b), (x1 - b, y, z1 - e), (x0 + b, y, z1 - e), (x0 + e, y, z1 - b)]
    R = [ring(b * .6, y0), ring(0, y0 + b * .6), ring(0, y1 - b * .6), ring(b * .6, y1)]; v = np.array([p for r in R for p in r]); f = []
    for i in range(3):
        for k in range(8): l = (k + 1) % 8; f += [(i * 8 + k, i * 8 + l, i * 8 + 8 + l), (i * 8 + k, i * 8 + 8 + l, i * 8 + 8 + k)]
    f += [(0, k + 1, k) for k in range(1, 7)] + [(24, 24 + k, 25 + k) for k in range(1, 7)]; return bc.Geo(v, f)

FLOOR, BOWL_Z = -158.0, -154.0
def stand(name, x, side, mat):
    """Post on the outer side with two arms. Each arm runs behind the rails and holds them with two clips. side: -1 post on the left, 1 on the right."""
    p = 56 * side; g = slab((min(p + 14 * side, -34 * side), -26, FLOOR), (max(p + 14 * side, -34 * side), 36, BOWL_Z), 1.5) + bc.cylinder(4, BOWL_Z - 1, 54, (p, 13)) + bc.cylinder(4.6, 53, 57, (p, 13))
    for z in (-45, 45):
        a, b = sorted((-19.0 * side, p)); g = g + slab((a, 10.4, z - 3.5), (b, 15.5, z + 3.5)) + bc.cylinder(7, z - 5.5, z + 5.5, (p, 13))
        for s in (-1, 1): e = sorted((15.25 * s, 19.0 * s)); g = g + slab((e[0], -3.0, z - 3.5), (e[1], 11, z + 3.5), .8); e = sorted((13.4 * s, 19.0 * s)); g = g + slab((e[0], -3.2, z - 3.5), (e[1], -.35, z + 3.5), .8)
    o = bc.add(name, g, mat); bc.place(o, (x, 0, 0)); return o

BOWL = np.array([(0, 2.0), (15, 2.0), (21, 3.2), (26, 7), (29.5, 13), (31.5, 20), (32.6, 29)])           # inside: radius, height above the tray
_h = np.linspace(2.0, 29, 400); _r = np.interp(_h, BOWL[1:, 1], BOWL[1:, 0]); _v = np.r_[0, np.cumsum(np.pi * _r[1:] ** 2 * np.diff(_h))]
def bowl_level(vol): return float(np.interp(vol, _v, _h))                                               # mm3 -> height of the water
def bowl(name, x, vol, hit, busy):
    """Glass bowl with water. vol(t) in mm3, hit: x of the stream, busy(t): 0 to 1, strength of the rings on the water."""
    prof = [(0, 0)] + [(16, 0), (22.5, 1.2), (27.8, 5.6), (31.4, 12), (33.5, 19.5), (34.6, 29.5), (33.6, 30.2)] + [(r, z) for r, z in BOWL[::-1]]; o = bc.add(name, bc.lathe(prof, 72, (x, 2.7, BOWL_Z)), bc.glass())
    S, K = 72, 22; a = np.linspace(0, 2 * np.pi, S, endpoint=False); u = np.linspace(0, 1, K); i = np.arange(K - 1)[:, None] * S; k = np.arange(S); l = (k + 1) % S; f = np.stack([i + k, i + S + k, i + S + l, i + l], -1).reshape(-1, 4); n = K * S; J = 9; j = n + np.arange(J - 1)[:, None] * S; f = np.vstack([f, np.stack([j + k, j + S + k, j + S + l, j + l], -1).reshape(-1, 4)])
    def verts(t):
        h = bowl_level(vol(t)); R = float(np.interp(h, BOWL[1:, 1], BOWL[1:, 0])) - .15; r = u * R; X, Y = r[:, None] * np.cos(a), r[:, None] * np.sin(a); d = np.hypot(X - (hit - x), Y); amp = busy(t) * min((h - 2.0) / 3, 1) * .55; Z = h + amp * np.exp(-d / 14) * np.sin(d / 1.9 - t * 30) * np.clip(1 - u[:, None] ** 6, 0, 1)
        zz = np.linspace(h, 2.05, J); rr = np.interp(zz, BOWL[1:, 1], BOWL[1:, 0]) - .15; side = np.stack([rr[:, None] * np.cos(a), rr[:, None] * np.sin(a), np.repeat(zz[:, None], S, 1)], -1)
        return np.vstack([np.stack([X, Y, Z], -1).reshape(-1, 3), side.reshape(-1, 3)]) + (x, 2.7, BOWL_Z)
    w = bc.animated_mesh(name + " water", verts, f, bc.water(inner=.38), shadow=False); return o, w

def stopwatch(name, x, z, start, stop, slide=lambda t: 0):
    """One turn is 10 s. slide: sideways way from its place, animated. The hand stops at `stop` seconds after `start`, the sector behind it shows the time that has passed."""
    y = 0.0; case = bc.lathe([(0, -7), (30, -7), (34, -4), (34.6, 0), (34.6, 4), (33, 6.4), (30.6, 6.8), (30.0, 5.2), (0, 5.2)], 96).rotate(x=90) + bc.lathe([(0, 33), (3.2, 33), (3.2, 37), (5.6, 37.4), (5.6, 42), (4.8, 42.8), (0, 42.8)], 32)
    foot = slab((-19, -9, -38.5), (19, 12, -32.2), 1.2); o = [bc.add(name + " case", case + foot, bc.plastic("graphite")), bc.add(name + " dial", bc.lathe([(0, 5.0), (30.2, 5.0), (30.2, 5.35), (0, 5.35)], 96).rotate(x=90), white(.25))]
    marks = None
    for i in range(50):
        big = i % 5 == 0; r0, w = (22.5, .85) if big else (26.2, .32); g = bc.box((-w, -5.62, r0), (w, -5.3, 28.6)).rotate(y=360 * i / 50); marks = g if marks is None else marks + g
    o.append(bc.add(name + " marks", marks, bc.plastic("graphite"))); angle = lambda t: 36 * min(max(t - start, 0), stop); K = 120
    def fan(t): b = np.radians(np.linspace(0, max(angle(t), .01), K)); return np.vstack([[(0, -5.45, 0)], np.stack([21 * np.sin(b), np.full(K, -5.45), 21 * np.cos(b)], 1)])
    m = bc.plastic("teal", rough=.7); p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = bc._hex("#7CCFC6"); o.append(bc.animated_mesh(name + " sector", fan, np.array([(0, i, i + 1) for i in range(1, K)]), m, shadow=False))
    hand = bc.Geo(np.array([(-1.5, y0, -6) for y0 in (-6.9, -6.1)] + [(1.5, y0, -6) for y0 in (-6.9, -6.1)] + [(.55, y0, 25.5) for y0 in (-6.9, -6.1)] + [(-.55, y0, 25.5) for y0 in (-6.9, -6.1)], float), [(0, 2, 4), (0, 4, 6), (1, 5, 3), (1, 7, 5), (0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4), (4, 5, 7), (4, 7, 6), (6, 7, 1), (6, 1, 0)])
    h = bc.add(name + " hand", hand + bc.cylinder(3, 6.0, 7.6, seg=32).rotate(x=90), bc.plastic("#0F7F75")); loc = lambda t: (x + slide(t), y, z); bc.place(h, loc, lambda t: (0, angle(t), 0))
    for q in o: bc.place(q, loc)
    return o + [h]

def jug(name, x, side, t_in, t_pour, t_end, t_out, mat):
    """Small jug that comes from above, pours into the cup and leaves. side: 1 stands to the right of the cup. Returns the jug and its stream."""
    prof = [(0, 0), (17, 0), (18.4, 1.4), (19.5, 12), (18.2, 28), (15.6, 38), (17.4, 46), (16.2, 46.4), (14.2, 38), (16.8, 28), (18.0, 12), (16.8, 2.6), (0, 2.6)]; body = bc.lathe(prof, 80)
    v = body.v.copy(); az = np.arctan2(v[:, 1], v[:, 0]); k = np.clip((v[:, 2] - 37) / 9, 0, 1) ** 1.5 * np.exp(-(az / .38) ** 2); v[:, 0] += 7 * k; v[:, 2] += 1.5 * k; body = bc.Geo(v, body.f)
    body = body + bc.tube(bc.smooth_path([(-15.6, 0, 39), (-24, 0, 40), (-30.5, 0, 32), (-29, 0, 20), (-19, 0, 11)], 1), 2.4)
    lip = np.array([23.6, 0, 47.4]); target = np.array([x + 7 * side, 13.0, 131.0]); tilt = Track([(t_in + .1, 8), (t_pour, 84), (t_end, 104), (t_out, 25)]); up = Track([(t_in, 130), (t_pour - .12, 0), (t_end + .05, 0), (t_out, 150)])
    def rot(t): return (0, tilt(t), 0 if side < 0 else 180)
    def loc(t):
        a = math.radians(tilt(t)); p = np.array([lip[0] * math.cos(a) + lip[2] * math.sin(a), 0, -lip[0] * math.sin(a) + lip[2] * math.cos(a)]); p[0] *= -side; return tuple(target - p + (12 * side * up(t) / 130, 0, up(t)))
    o = bc.add(name, body, mat); bc.place(o, loc, rot); bc.show(o, t_in, t_out); return o, target

def pour(name, start_pos, side, run, t0, t1):
    """Water from the lip of the jug into the cup."""
    N, S = 30, 18; a = np.linspace(0, 2 * np.pi, S, endpoint=False); i = np.arange(N - 1)[:, None] * S; k = np.arange(S); l = (k + 1) % S; f = np.stack([i + k, i + S + k, i + S + l, i + l], -1).reshape(-1, 4); p = np.array(start_pos) + (2.5 * side, 0, 2.2)
    def verts(t):
        lv = max(run.level(t), 78.0); T = math.sqrt(2 * (p[2] - lv) / G); a0, a1 = min(max(t - t1, 0), T), min(max(t - t0 + T, 0), T); s = np.linspace(a0, a1, N); r = np.sqrt(22000 / np.pi / np.sqrt(380 ** 2 + (G * s) ** 2)) * (1 + .06 * np.sin(s * 160 - t * 55))
        if a1 - a0 < .004: r = r * 0
        c = np.stack([p[0] - side * 110 * s, np.full(N, p[1]), p[2] - G / 2 * s * s], 1); r = r * np.clip((s - a0) / .01 + (.0 if a0 > 0 else 1), 0, 1) * np.clip((a1 - s) / .01 + (.0 if a1 < T else 1), 0, 1)
        return np.stack([c[:, :1] + r[:, None] * np.cos(a), c[:, 1:2] + r[:, None] * np.sin(a), np.repeat(c[:, 2:], S, 1)], -1).reshape(-1, 3)
    o = bc.animated_mesh(name, verts, f, bc.water(inner=.62, edge=.95), shadow=False); bc.show(o, t0 - .2, t1 + .25); return o

def _background(N, L):
    """The gradient of the studio background as an emission shader."""
    n = lambda k: N.new("ShaderNode" + k); tc, sep, ramp, em = n("TexCoord"), n("SeparateXYZ"), n("ValToRGB"), n("Emission"); e = ramp.color_ramp; e.interpolation = "EASE"; e.elements[0].color, e.elements[1].color, e.elements[1].position = bc._hex("#DDE6EB"), bc._hex("#BCCDD9"), .85
    L.new(tc.outputs["Window"], sep.inputs[0]); L.new(sep.outputs["Y"], ramp.inputs[0]); L.new(ramp.outputs[0], em.inputs[0]); return em

def calm_floor(floor):
    """The floor of the studio melts into the background with alpha, which is grainy. Here it changes its colour instead."""
    m = floor.data.materials[0]; N, L = m.node_tree.nodes, m.node_tree.links; a = N["Principled BSDF"].inputs["Alpha"]; fac = a.links[0].from_socket; L.remove(a.links[0]); a.default_value = 1; mix = N.new("ShaderNodeMixShader")
    L.new(fac, mix.inputs[0]); L.new(_background(N, L).outputs[0], mix.inputs[1]); L.new(N["Principled BSDF"].outputs[0], mix.inputs[2]); L.new(mix.outputs[0], N["Material Output"].inputs[0])

def fade_plane(amount):
    """Lets the picture melt into the background of the studio. amount: 0 to 1, animated."""
    m = bpy.data.materials.new("fade"); m.use_nodes = True; m.surface_render_method = "BLENDED"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); tr, mix, out = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    L.new(tr.outputs[0], mix.inputs[1]); L.new(_background(N, L).outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0]); o = bc.add("fade", bc.box((-60, -60, -20.1), (60, 60, -20)), m, shadow=False); o.parent = bpy.context.scene.camera
    def upd(t): mix.inputs[0].default_value = at(amount, t); o.hide_render = at(amount, t) <= 0
    bc.on_frame(upd); upd(0); return o
