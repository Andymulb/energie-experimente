"""How does the steam boat move? Scene of the film, 90 s. See storyboard.md for the idea of every shot and README.md for what is calculated and what is simplified.

World: millimetres, the boat stands still at its place (y forward, x to starboard) and floats on z = 0. The basin with its lines slides past it to the left.
B(p) turns kit coordinates (z from the keel) into world coordinates. One phase phi(t) drives engine, water and arrows of all slow motion shots."""
import math, os, sys, tempfile
import bpy
import numpy as np
from mathutils import Vector
import blender_common as bc
from blender_common import Track

ID = "steam-boat"
DURATION = 90.0
SAMPLES = 24

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("STEAM_BOAT_DATA") or os.path.join(tempfile.gettempdir(), "steam-boat-data")       # results of sim_flow.py
S2, S3, S4, S5, S6, S7, S8, S9, S10, S11 = 7.5, 17.9, 23.4, 29.8, 40.7, 47.3, 60.3, 66.0, 73.5, 79.8; S5B, END = 35.7, 90.0
PI = math.pi; BORE = 2.0; TILT, KEEL = 0.74, 8.9; FLOOR = -48.0                                               # bore in mm, trim and draught from dampfboot/checks/results.txt
DEEP, PALE = "#0F5FB8", "#EAF7FF"
rad = math.radians
def ss(x, a=0.0, b=1.0): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)

def B(p):
    """Kit coordinates to world: +0.74 degrees about x through (y 86, z 8.9), then 8.9 mm down."""
    p = np.asarray(p, float); c, s = math.cos(rad(TILT)), math.sin(rad(TILT)); y, z = p[..., 1] - 86, p[..., 2] - KEEL; return np.stack([p[..., 0], y * c - z * s + 86, y * s + z * c], -1)
def BG(g): return bc.Geo(B(g.v), g.f)


# ---------------------------------------------------------------- clocks

def phi(t):
    """Phase of the engine: water flows out from 0 to pi and in from pi to 2 pi."""
    if t < 7.7: return 0.0
    if t < S3: return 2 * PI * (t - 7.7) / 3.4
    if t < S4: return 0.0
    if t < S5: return .85 * PI * float(ss(t, S4, S5))
    if t < S5B: u = (t - S5) / (S5B - S5); return PI * (.85 + .15 * (1 - (1 - u) ** 2))
    if t < S6: return PI * (1 + float(ss(t, S5B, S6)))
    if t < S7: return PI * (t - S6) / (S7 - S6)
    if t < S8: return PI * (1 + (t - S7) / (S8 - S7))
    if t < S9: return 4 * PI * (t - S8) / (S9 - S8)
    return 0.0
def face(t): return 12.5 - 18.5 * math.cos(phi(t))                          # place of the water surface in the tube, mm from the end of the coil
def travel(t):
    """Way of the boat in mm since the start of the shot. It only ever grows."""
    slow = lambda f: 1.78 * (f + .08 * (1 - math.cos(f)))                    # 11.2 mm per pulse, speed 12.3 cm/s +- 8 %: faster while the water goes out, slower while it comes in
    if t < S2: return 123 * t
    if t < S3 or S4 <= t < S9: return slow(phi(t))
    if S9 <= t < S10: b = lambda q: (q - S9 + 2.77) / 5.05; return 621 * math.log(math.cosh(b(t)) / math.cosh(.549))
    if t >= S11: return 621 * math.log(math.cosh((t - S11 + .6) / 5.05) / math.cosh(.6 / 5.05))          # starts from rest
    return 0.0
def watertime(t):
    """Time for the ripples: real in S1, S9 and S11, slow in the slow motion shots."""
    if t < S2: return t
    if t < S9: return 20 + (t - S2) * .12
    return t


# ---------------------------------------------------------------- shots

def _on(iv, t): return any(a <= t < b for a, b in iv)

class during:
    """Everything made inside `with during((a, b), ...)` is visible and updated only in these intervals (seconds)."""
    def __init__(self, *iv): self.iv = iv
    def __enter__(self): self.n = len(bc._updaters); self.o = set(bpy.data.objects.keys())
    def __exit__(self, *e):
        if e[0]: return
        iv, obs = self.iv, [o for o in bpy.data.objects if o.name not in self.o and not o.get("own time")]
        for o in obs: o["own time"] = 1                                      # an outer block leaves these alone
        def gate(t):
            h = not _on(iv, t)
            for o in obs: o.hide_render = h
        for i in range(self.n, len(bc._updaters)):
            f = bc._updaters[i]
            if not getattr(f, "gate", False): bc._updaters[i] = lambda t, f=f: f(t) if _on(iv, t) else None
        gate.gate = True; bc.on_frame(gate); gate(0)


# ---------------------------------------------------------------- tube

class Pipe:
    """Centre line of the kit tube in world coordinates with the direction of the opening of the cut. S runs from -150-half to 150+half, 0 is the middle of the coil."""
    def __init__(self):
        d = np.load(os.path.join(HERE, "tube.npz")); p, s = B(d["p"]), d["s"].astype(float); self.half = float(d["half"]); end = self.half + 150.3
        p = np.vstack([p[0] - (p[1] - p[0]) * .5, p, p[-1] + (p[-1] - p[-2]) * .5]); s = np.r_[-end, s, end]; self.p, self.s, self.end = p, s, end
        T = np.gradient(p, axis=0); self.T = T / np.linalg.norm(T, axis=1)[:, None]
        up = np.array((90, -112, 60.)); up /= np.linalg.norm(up); w = np.clip((self.half + 14 - np.abs(s)) / 14, 0, 1)[:, None]; w = w * w * (3 - 2 * w); o = up * w + np.array((1., 0, 0)) * (1 - w)       # coil: open towards the camera of S3, legs: to starboard
        o = o - (o * self.T).sum(1)[:, None] * self.T; self.O = o / np.linalg.norm(o, axis=1)[:, None]; self.W = np.cross(self.T, self.O)
    def at(self, S, A): return np.stack([np.interp(S, self.s, A[:, k]) for k in range(3)], -1)
    def pos(self, S, side=1): return self.at(np.atleast_1d(side * (self.half + np.asarray(S, float))), self.p)[0 if np.ndim(S) == 0 else slice(None)]      # S here from the end of the coil, side 1 is starboard

def strip_faces(n, k, closed=True, o=0):
    i = np.arange(n - 1)[:, None] * k; a = np.arange(k if closed else k - 1)[None]; b = (a + 1) % k; return o + np.stack([i + a, i + b, i + k + b, i + k + a], -1).reshape(-1, 4)

def brass_hot(strength, base=None):
    """Brass that glows orange where the vertex attribute 'heat' is above 0."""
    m = base or bc.brass(); N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; a = N.new("ShaderNodeAttribute"); a.attribute_name = "heat"; k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(a.outputs["Fac"], k.inputs[0])
    p.inputs["Emission Color"].default_value = bc._hex(bc.HEAT); L.new(k.outputs[0], p.inputs["Emission Strength"]); f = lambda t: setattr(k.inputs[1], "default_value", float(bc.at(strength, t))); bc.on_frame(f); f(0); return m

def heat_at(P, S):
    """0 to 1 for 35 to 100 degrees, table in docs/research/fast-boat.md."""
    d = np.maximum(np.abs(S) - P.half, 0) / 150; return np.clip((np.interp(d, [0, .035, .07, .18, .40, 1], [100, 68, 48, 41, 34, 29]) - 35) / 65, 0, 1)

def set_heat(o, v): me = o.data; me.attributes.new("heat", "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32))

def cut_tube(P, name, opening, strength):
    """The tube as a gutter. opening(t): half of the opening angle in degrees, 0 is a whole tube."""
    S = np.r_[-P.end, P.s[2:-2:4], P.end]; c, O, W = P.at(S, P.p), P.at(S, P.O), P.at(S, P.W); n, k = len(S), 30
    def verts(t):
        a = rad(max(float(opening(t)), .01)); q = np.linspace(a, 2 * PI - a, k); ro, ri = 1.5, 1.0; ring = lambda r, q: c[:, None] + r * (np.cos(q)[None, :, None] * O[:, None] + np.sin(q)[None, :, None] * W[:, None])
        out, inn = ring(ro, q), ring(ri, q); e1 = np.stack([inn[:, 0], out[:, 0]], 1); e2 = np.stack([out[:, -1], inn[:, -1]], 1); ends = [np.concatenate([out[i], inn[i]]) for i in (0, -1)]
        return np.vstack([out.reshape(-1, 3), inn.reshape(-1, 3), e1.reshape(-1, 3), e2.reshape(-1, 3)] + ends)
    m = n * k; fo = strip_faces(n, k, False); fi = strip_faces(n, k, False, m)[:, ::-1]; f1, f2 = strip_faces(n, 2, False, 2 * m), strip_faces(n, 2, False, 2 * m + 2 * n); e = 2 * m + 4 * n; a = np.arange(k - 1)
    g0 = np.stack([e + a + 1, e + a, e + k + a, e + k + a + 1], 1); e += 2 * k; g1 = np.stack([e + a, e + a + 1, e + k + a + 1, e + k + a], 1); F = np.vstack([fo, fi, f1, f2, g0, g1])
    o = bc.animated_mesh(name, verts, F, brass_hot(strength)); cm = bc.brass(.5); cm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = bc._hex("#A87A24"); o.data.materials.append(brass_hot(lambda t: .5 * strength(t), cm))
    mi = np.zeros(len(F), np.int32); mi[2 * len(fo):] = 1; o.data.polygons.foreach_set("material_index", mi)
    h = heat_at(P, S); set_heat(o, np.concatenate([np.repeat(h, k), np.repeat(h, k), np.repeat(h, 2), np.repeat(h, 2), np.zeros(4 * k)])); return o

def full_tube(P, name, strength):
    S = np.r_[-P.end, P.s[2:-2:4], P.end]; o = bc.add(name, bc.tube(P.at(S, P.p), 1.5, 1.0, seg=28), brass_hot(strength), angle=50); v = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / bc.SCALE
    d = np.concatenate([np.argmin(((v[i:i + 2000, None] - P.p[None, ::6]) ** 2).sum(2), 1) for i in range(0, len(v), 2000)]); set_heat(o, heat_at(P, P.s[::6][d])); return o

def half_round(P, name, rng, mat, r=.96, n=170, lift=0.0):
    """Filling of the gutter between two places. rng(t): (S0, S1) along the tube, the flat side looks at the camera."""
    q = np.linspace(PI / 2, 3 * PI / 2, 12)
    def verts(t):
        a, b = rng(t); S = np.linspace(a, max(b, a + .01), n); c, O, W = P.at(S, P.p), P.at(S, P.O), P.at(S, P.W); O = O / np.linalg.norm(O, axis=1)[:, None]; W = W / np.linalg.norm(W, axis=1)[:, None]; c = c + lift * O
        back = c[:, None] + r * (np.cos(q)[None, :, None] * O[:, None] + np.sin(q)[None, :, None] * W[:, None]); u = np.linspace(-1, 1, 5); front = c[:, None] + (r * u)[None, :, None] * W[:, None] + (.10 * (1 - u * u))[None, :, None] * O[:, None]
        caps = [np.concatenate([back[i], front[i]]) for i in (0, -1)]; return np.vstack([back.reshape(-1, 3), front.reshape(-1, 3)] + caps)
    f1 = strip_faces(n, 12, False); f2 = strip_faces(n, 5, False, 12 * n); e = 17 * n; ring = np.r_[np.arange(12), 12 + np.arange(5)]; fan = np.array([(ring[0], ring[i], ring[i + 1], ring[i + 1]) for i in range(1, 16)])
    tri = lambda o, flip: np.stack([o + fan[:, 0], o + fan[:, 1], o + fan[:, 2]], 1)[:, ::-1 if flip else 1]
    F = np.vstack([f[:, [0, 1, 2]] for f in (f1, f2)] + [f[:, [0, 2, 3]] for f in (f1, f2)] + [tri(e, True), tri(e + 17, False)]); return bc.animated_mesh(name, verts, F, mat, shadow=False)

def ribbon(P, name, S, alpha, r=.95, lift=.14):
    """Steam: a soft white band just in front of the middle of the tube. alpha(t): value per station."""
    m, N, L, p = bc._new_mat("steam band"); m.surface_render_method = "BLENDED"; m.use_transparency_overlap = False; bc._set(p, color=bc._hex("#FFFFFF"), rough=1, spec=0, emit=bc._hex("#F4F8FB"), emit_strength=.42); a = N.new("ShaderNodeAttribute"); a.attribute_name = "a"; L.new(a.outputs["Fac"], p.inputs["Alpha"])
    c, O, W = P.at(S, P.p), P.at(S, P.O), P.at(S, P.W); u = np.linspace(-1, 1, 7); v = (c + lift * O)[:, None] + (r * u)[None, :, None] * W[:, None] + (.22 * (1 - u * u))[None, :, None] * O[:, None]
    o = bc.animated_mesh(name, v.reshape(1, -1, 3), strip_faces(len(S), 7, False), m, shadow=False); at = o.data.attributes.new("a", "FLOAT", "POINT")
    def upd(t): o.data.attributes["a"].data.foreach_set("value", np.repeat(np.clip(alpha(t), 0, 1), 7).astype(np.float32)); o.data.update()
    bc.on_frame(upd); upd(0); return o


# ---------------------------------------------------------------- boat

def hull():
    """The kit part, white below and graphite above the filament change at 21.8 mm."""
    g = bc.stl("dampfboot/stl/Boot.stl"); lo, _ = bc.clip(g, (0, 0, 1), 21.8, capped=False); hi, _ = bc.clip(g, (0, 0, -1), -21.8, capped=False)
    v = np.vstack([lo.v, hi.v]); f = np.vstack([lo.f, hi.f + len(lo.v)]); _, i, inv = np.unique(np.round(v * 1e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1)[f]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])
    first = int(ok[:len(lo.f)].sum()); w = BG(bc.Geo(v[i], f[ok])); o = bc.add("hull", bc.box((0, 0, 0), (1, 1, 1)), bc.plastic("#E9ECEF")); o.data.materials.append(bc.plastic("graphite")); bc._fill(o.data, w, first, angle=22); return o, w

def tea_light():
    P = lambda *a, **k: BG(bc.lathe(*a, center=(0, 86, 0), **k)); bc.add("felt", BG(bc.cylinder(16.5, 1.45, 7.35, (0, 86))), bc.plastic("#33383D", rough=.95))
    bc.add("cup", P([(0, 7.4), (19.1, 7.4), (19.5, 7.8), (19.5, 23.4), (19.2, 23.4), (19.2, 19.0), (0, 19.0)]), bc.metal()); bc.add("wax", P([(0, 19.2), (19.1, 19.2), (19.1, 20.7), (18.4, 20.4), (1.5, 20.3), (0, 20.2)]), bc.plastic("#F3EEDF", rough=.3))
    bc.add("wick", BG(bc.tube(bc.smooth_path([(0, 86, 20), (0, 86, 24), (.4, 86.6, 26.4)], .5), .7)), bc.plastic("#241D1B", rough=.9)); return bc.flame("flame", tuple(B((0, 86, 23.4))), height=20.8, width=6.4)

def sleeves(P):
    for side in (1, -1):
        S = side * np.linspace(P.half + 60, P.half + 110, 400); p = P.at(S, P.p); y0, y1 = B((0, -3.6, 26))[1], B((0, 6.2, 30))[1]; k = (p[:, 1] > y0) & (p[:, 1] < y1); bc.add(f"sleeve{side}", bc.tube(p[k][::6], 2.5, 1.52, seg=32), bc.plastic("#8E2A25", rough=.5))


# ---------------------------------------------------------------- basin and water

YS = np.unique(np.round(np.r_[np.arange(-900, -60, 9.0), np.arange(-60, 232, 1.5), np.arange(232, 1300, 9.0)], 3))
def ripples(X, Y, t, amp=1.0):
    q = watertime(t); D = travel(t) if (t < S2 or t >= S9) else 0; y = Y + D                      # waves that run in the basin, not with the boat
    z = .22 * np.sin(X / 17 + y / 31 - 1.9 * q) + .18 * np.sin(y / 19 - X / 40 + 2.3 * q) + .12 * np.sin(X / 9 - y / 13 + 3.1 * q); return amp * z
def wake(X, Y, k):
    """Steady waves of the moving boat: a small one along the bow, two arms behind the stern."""
    ax = np.abs(X); bow, st = 214 - Y, -4 - Y; a = np.exp(-((ax - 6 - bow * .30) / 5.5) ** 2) * ss(bow, -2, 18) * np.exp(-np.maximum(bow, 0) / 130); b = np.exp(-((ax - 22 - st * .30) / 7) ** 2) * ss(st, 0, 25) * np.exp(-np.maximum(st, 0) / 170)
    c = np.exp(-(X / (16 + .1 * np.maximum(st, 0))) ** 2) * ss(st, 34, 70) * np.exp(-np.maximum(st - 60, 0) / 160) * np.sin(st / 7.5) * .45; return k * (1.0 * a - .5 * np.roll(a, 3, 0) + .8 * b + c)

def water(name, xs, hullgeo, amp, speed, mat):
    X, Y = np.meshgrid(xs, YS, indexing="ij"); U = np.full(X.shape, np.inf); j = np.where((YS > -14) & (YS < 232))[0]; i = np.where(np.abs(xs) < 46)[0]; U[np.ix_(i, j)] = bc.underside(hullgeo, X[np.ix_(i, j)], Y[np.ix_(i, j)]) + .2
    return bc.water_block(name, xs, YS, FLOOR, lambda t: np.minimum(ripples(X, Y, t, amp) + wake(X, Y, bc.at(speed, t)), U), mat, shadow=False)                       # a shadow of the water would make the floor flicker

def basin(front, wall, name):
    """Long shallow basin. front: x of the open front, wall: with a front wall."""
    wallm = bc.plastic("#A9C3D2", rough=.6); floorm = bc.plastic("#A9C3D2", rough=.6); L0, L1 = -900, 1300
    bc.add(name + " floor", bc.box((-118, L0, FLOOR - 6), (front, L1, FLOOR)), floorm); bc.add(name + " back", bc.box((-118, L0, FLOOR), (-112, L1, 14)), wallm)
    if wall: bc.add(name + " front", bc.box((front - 6, L0, FLOOR), (front, L1, 14)), wallm)
    x1 = front - 6 if wall else front; g = None; add = lambda a, b: b if a is None else a + b
    for k in range(-10, 15): y = 100. * k; g = add(add(g, bc.box((-112, y - 1.2, FLOOR), (x1, y + 1.2, FLOOR + .25))), bc.box((-112, y - 1.2, FLOOR), (-111.7, y + 1.2, 14.0)))
    for k in range(-50, 75):
        if k % 5: y = 20. * k; g = add(g, bc.box((-112, y - .6, FLOOR), (-111.7, y + .6, FLOOR + 9)))
    o = bc.add(name + " lines", g, bc.plastic("#3E6379", rough=.7), shadow=False); bc.place(o, lambda t: (0, -(travel(t) % 100), 0)); return o


# ---------------------------------------------------------------- tracers

_sim = {}
def sim(name):
    if name not in _sim:
        f = os.path.join(DATA, name + ".npz")
        if not os.path.exists(f): raise RuntimeError(f"{f} is missing. Run: uv run sim_flow.py FOLDER, then set STEAM_BOAT_DATA=FOLDER")
        d = np.load(f); d = {k: d[k] for k in d.files}; x, r = d["x"], d["r"]; d["deep"] = np.maximum.accumulate(((x < -3.5) & (r < .55)), axis=0) | (d["kind"][None] == 1); _sim[name] = d
    return _sim[name]

def lerp(a, i):
    j = np.clip(np.floor(i).astype(int), 0, len(a) - 2); u = np.clip(i - j, 0, 1)[:, None]; return a[j] * (1 - u) + a[j + 1] * u

def outlet(P, side):
    e = P.pos(150.3, side); d = e - P.pos(149, side); return e, d / np.linalg.norm(d)

def spread(P, side, x, r, a, k=BORE, flat=8.0):
    """Simulation coordinates (bores along the tube axis, bores from the axis, angle) to world. The jet leaves in the direction of the tube and soon runs level."""
    e, d = outlet(P, side); slope = d[2] / -d[1]; X = x * k; z = np.where(X > 0, slope * flat * (1 - np.exp(-np.maximum(X, 0) / flat)), slope * X); return np.stack([e[0] + r * k * np.cos(a), e[1] - X, e[2] + z + r * k * np.sin(a)], -1)

def tracers(P, name, t0, t1, phase, size=.30, streak=5, seed=3, cycles=3, basinsize=1.0, every=1):
    """Tracers of simulation A at both tube ends. Pale: from the basin, brighter and bigger where they are moved. Deep blue: from the tube."""
    d = sim("boat"); F = round((t1 - t0) * bc.FPS) + 2; T = t0 + np.arange(F) / bc.FPS; idx = np.array([phase(t) for t in T]) / (2 * PI) * float(d["period"]) / float(d["dt"]); born = d["born"]; per = float(d["period"] / d["dt"])
    use = np.where(born <= idx.max())[0]; rng = np.random.default_rng(seed); hide = rng.random(len(use)); x, r = lerp(d["x"][:, use], idx), lerp(d["r"][:, use], idx); deep = d["deep"][np.clip(idx.astype(int), 0, len(d["deep"]) - 1)][:, use].astype(np.float32); i2 = np.clip(idx + 2, 0, len(d["x"]) - 1); i1 = np.clip(idx - 2, 0, len(d["x"]) - 1); dt = ((i2 - i1) * float(d["dt"]))[:, None]
    v = np.hypot((lerp(d["x"][:, use], i2) - lerp(d["x"][:, use], i1)) / dt - float(d["uc"]), (lerp(d["r"][:, use], i2) - lerp(d["r"][:, use], i1)) / dt); w = ss(v, .012, .09)
    kind = d["kind"][use]; age = (idx[:, None] - born[use][None]) / per; young = np.where((kind == 1)[None] | (born[use] == 0)[None], (age >= 0) * 1.0, ss(age, 0, .09)); R0 = np.where(kind == 1, size, size * basinsize)[None] * young * np.where(deep > 0, 1, .55 + .55 * w)
    inside = (x < 0) & (r < .6); R0 = R0 * np.where(inside, 0, 1) * ss(x, -5.2, -3.6) * (1 - ss(x, 34, 44)) * np.where(kind == 1, 1, 1 - ss(r + 2.5 * hide[None], 3.2, 6.5)); C = np.where(deep > 0, 1.0, .5 * w); near = P.p[(P.p[:, 2] < 3)][::8]
    for side in (1, -1):
        a = rng.uniform(0, 2 * PI, len(use)); p = spread(P, side, x, r, a[None]); R = R0.copy()
        R *= 1 - ss(p[..., 2], -1.7, -1.0); R *= np.where((deep == 0) & (p[..., 0] * side < .15), 0, 1)
        k = p[..., 1] > -44; q = p[k]
        if len(q): dist = np.min([np.linalg.norm(q - c, axis=1) for c in near], 0); R[k] *= ss(dist, 1.45, 1.75)
        p[..., 2] = np.minimum(p[..., 2], -1.0)
        bc.animated_points(f"{name}{side}", p.astype(np.float32)[::every], R.astype(np.float32), value=C.astype(np.float32), colors=("#8FC4E8", PALE, DEEP), streak=streak, start=t0, detail=1, emit=.55, jump=6)


# ---------------------------------------------------------------- arrows

def arrow(name, base, vec, width=5.0, least=0.0, mat=None):
    """Force arrow with the anchor arrow_<name>_tip, which stops at the shortest length `least` so that a label does not jump."""
    o = bc.arrow("force " + name, base, vec, width=width, mat=mat); u = lambda t: np.asarray(bc.at(vec, t), float)
    def tip(t): v = u(t); L = np.linalg.norm(v); return np.asarray(bc.at(base, t), float) + (v if L >= least else v / max(L, 1e-9) * least if L > 1e-6 else 0 * v)
    bc.anchor(f"arrow_{name}_tip", tip); return o


# ---------------------------------------------------------------- the film

def eye(frm, to, width=None):
    """Camera keys from two points in kit coordinates. width: width of the view in mm at the target, changes the distance."""
    a, b = B(frm), B(to); d = a - b; L = float(np.linalg.norm(d)); return dict(target=tuple(b), az=math.degrees(math.atan2(d[1], d[0])), el=math.degrees(math.asin(d[2] / L)), dist=width * 50 / 36 if width else L, lens=50)

SIDE = eye((420, -30, 41), (0, -30, 16), 268)                                 # camera of S6 and S7
WIDE = eye((290, 20, 40), (0, 15, 28), 210)                                   # camera of S4 and the second half of S5
def eyepoint(c): a, e = rad(c["az"]), rad(c["el"]); return np.array(c["target"]) + c["dist"] * np.array((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
def in_front(p, c, x=53.0):
    """Moves a point along the line of sight to just before the water front, so that an arrow in the water keeps its colour. Returns the place and the factor for its size: on the screen nothing changes."""
    q = eyepoint(c); k = (q[0] - x) / (q[0] - p[0]); return q + (np.asarray(p) - q) * k, k

def view(t):
    """Camera of the moment. Every shot is its own list of keys, between two shots there is a hard cut."""
    kf = lambda *q: (lambda u: {n: (tuple(v) if np.ndim(v) else float(v)) for n, v in {**{n: Track([(a, k[n]) for a, k in q])(u) for n in ("target", "az", "el", "dist")}, "lens": 50}.items()})
    if t < S2: return dict(target=(0, 390 - 56 * t, 52), az=0, el=26, dist=800, lens=50)                       # glides with 6.7 cm/s, the boat with 12.3
    if t < S3: return kf((S2, eye((235, -60, 14), (5, -57, 6), 170)), (S3, eye((235, -60, 14), (5, -59, 6), 156)))(t)
    coil, wide = eye((90, -30, 103.5), (0, 82, 43.5), 118), dict(WIDE); coil2 = {**coil, "az": coil["az"] + 8}
    if t < S5: return kf((S3, coil), (S4, coil2), (S4 + 1.2, wide))(t)
    if t < S6: return kf((S5, eye((115, 58, 54), (5.5, 64, 49), 80)), (S5B, eye((115, 58, 54.5), (5.5, 64, 49.5), 74)), (S5B + 1, wide))(t)
    if t < S8: return dict(SIDE)
    if t < S9: return kf((S8, eye((330, -330, 215), (0, 6, 8), 350)), (S9, eye((330, -330, 250), (0, 0, 8), 360)))(t)
    if t < S10: return eye((680, 95, 60), (0, 95, 15), 490)
    if t < S11: return dict(target=(0, 0, -3), az=-27, el=9, dist=372, lens=50)
    h = eye((205, 428, 205), (0, 93, 20)); u = float(ss(t, S11, END)); return {**h, "target": (34, h["target"][1] + 62 - .16 * travel(t), h["target"][2]), "dist": h["dist"] * (1.25 + .15 * u)}      # the boat slowly leaves to the right

def inside(P):
    """S4 to S7: specks that ride with the water in the tube, the pressure arrows, drops on the cooler wall."""
    rng = np.random.default_rng(8); m = np.arange(-5, 152, 2.6) + rng.uniform(-.9, .9, 61); q = rng.uniform(-.55, .55, len(m)); F = round((S8 - S4) * 30) + 2; T = S4 + np.arange(F) / 30; D = np.array([face(t) + 6 for t in T])[:, None]; s = m + D
    for side in (1, -1):
        S = side * (P.half + s); p = P.at(S.ravel(), P.p) + .16 * P.at(S.ravel(), P.O) + (q[None] + 0 * s).ravel()[:, None] * P.at(S.ravel(), P.W); R = .24 * ss(s - D + 6, .5, 1.5) * (1 - ss(s, 148, 150))
        with during((S4, S8)): bc.animated_points(f"specks{side}", p.reshape(F, len(m), 3).astype(np.float32), R.astype(np.float32), value=0, colors=("#9CD0F5", "#9CD0F5"), start=S4, detail=1, emit=.5)
    down = P.pos(40) - P.pos(20); down /= np.linalg.norm(down); front = np.array((5.0, 0, 0)); L = 26.0
    with during((S4, S5)): arrow("steam", lambda t: P.pos(max(face(t), 2)) + front, lambda t: down * L * max(0.0, math.cos(phi(t))) * float(ss(t, S4 + .9, S4 + 1.7)), width=3.4)
    e, d = outlet(P, 1); far = lambda t: L * max(0.0, -math.cos(phi(t))) * float(ss(t, S5B + .7, S5B + 1.4))
    with during((S5B, S6)): k = in_front(e, WIDE)[1]; arrow("outside", lambda t: in_front(e + d * (1.2 + far(t)), WIDE)[0], lambda t: -d * far(t) * k, width=3.4 * k)
    n = 150; ds = rng.uniform(1, 29, n); w = rng.uniform(-.80, .80, n); o = P.half + ds; c = P.at(o, P.p) + (w * .95)[:, None] * P.at(o, P.W) + (.30 + .1 * (1 - w * w))[:, None] * P.at(o, P.O); b = rng.uniform(S5 + .2, S5 + 3.8, n); top = rng.uniform(.10, .24, n)
    G = round((S6 - S5) * 30) + 2; t = S5 + np.arange(G)[:, None] / 30; surf = np.array([face(x) for x in t[:, 0]])[:, None]; R = top * np.sqrt(np.clip((t - b) / 2.2, 0, 1)) * ss(surf - ds, .3, 1.2) * (1 - ss(t, S5B, S5B + 1.2))
    with during((S5, S6)): bc.animated_points("drops", np.broadcast_to(c.astype(np.float32), (G, n, 3)), R.astype(np.float32), value=0, colors=("#4FA9E8", "#4FA9E8"), start=S5, detail=2, emit=.25)

LONG = 32.0; POST = (0.0, 1.0, 68.0)                                          # longest arrow in S6 and S7, start of the arrows on the boat (kit coordinates)
def momentum(P):
    """S6 to S8. Forces on the boat, positive is forward: jet +sin^2(phi) while the water goes out, water column +cos(phi) while it comes in (first backward, then forward, sum zero)."""
    post = B(POST); fwd = np.array((0, 1.0, 0)); grey = bc.plastic("#7D8B96", rough=.5)
    with during((S6, S9)): bc.add("post", bc.tube(np.array([post - (0, 0, 32.6), post - (0, 0, .2)]), .6), grey, shadow=False); bc.add("knob", bc.lathe([(0, -1.6), (1.2, -1.2), (1.7, 0), (1.2, 1.2), (0, 1.6)], 24, tuple(post)), grey, shadow=False)
    push = lambda t: LONG * math.sin(phi(t)) ** 2 if S6 <= t < S7 else 0.0
    with during((S6, S7)):
        arrow("boat", post, lambda t: fwd * push(t), least=9); w, k = in_front(outlet(P, 1)[0] + (-5.6, 0, -13), SIDE); arrow("water", tuple(w), lambda t: -fwd * push(t) * k, width=5 * k)
    comes = lambda t: float(ss(t, S7, S7 + .45)); tug = lambda t: LONG * comes(t) * max(0.0, -math.cos(phi(t))) if t < S7 + 6.5 else 0.0
    gone = lambda t: 1 - float(ss(t, 59.1, 59.9)); back = lambda t: (LONG * max(0.0, math.cos(phi(min(t, 59.1)))) if t >= S7 + 6.5 else 0.0) * gone(t)
    pale = bc.plastic("#E7B9CA", rough=.6); pale.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .25; pale.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = bc._hex("#E7B9CA")
    with during((S7, S8)):
        arrow("tug", post, lambda t: -fwd * tug(t), least=11); arrow("return", post, lambda t: fwd * back(t), least=10)
        arrow("trace", tuple(post - (8, 0, 0)), lambda t: -fwd * LONG * comes(t) * (math.cos(phi(59.1)) if t > 59.1 else 1) * gone(t), mat=pale)
        ring = bc.add("cancel", bc.tube(np.array([(0, math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * PI, 65)]), .07), grey, shadow=False); bc.place(ring, tuple(post + (6, 0, 0)), scale=lambda t: max(1e-3, 2 + 9 * float(ss(t, 59.75, 60.25))) if t > 59.75 else 1e-3)
        lens(P)
    with during((S6, S8)): tracers(P, "s6 flow", S6, S8, lambda t: phi(t))
    with during((S4, S6)): tracers(P, "s4 flow", S4, S6, lambda t: phi(t))
    with during((S8, S9)): tracers(P, "s8 flow", S8, S9, phi, size=.42); arrow("steady", post, tuple(fwd * 38), width=5.5)

def lens(P):
    """Magnifying glass in S7: a cut through the end of the tube, about five times as large, with the tracers of the same simulation. First the water comes in, then it slows down and stops."""
    K, R, C = 5.2, 31.0, np.array((55.0, -104.0, 33.5)); k = K * BORE; hub = bpy.data.objects.new("lens", None); bpy.context.scene.collection.objects.link(hub); hub.location = Vector(C) * bc.SCALE; hub.rotation_mode = 'QUATERNION'; hub.rotation_quaternion = Vector(eyepoint(SIDE) - C).to_track_quat('X', 'Z'); grow = lambda t: max(1e-3, float(ss(t, S7 + .25, S7 + .95)))
    f = lambda t: setattr(hub, "scale", (grow(t),) * 3); bc.on_frame(f); f(0); own = lambda o: bc.parent(o, hub); circle = lambda r, x=0: np.array([(x, r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * PI, 97)])
    disc = bc.lathe([(0, 0), (R, 0), (R, 1), (0, 1)], 96).rotate(y=90).move(x=-13); m = bc.plastic("#3F7DA8", rough=.9); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = bc._hex("#3F7DA8"); b.inputs["Emission Strength"].default_value = .35; own(bc.add("lens back", disc, m, shadow=False)); rim = bc.plastic("#F4F7F9", rough=.4); own(bc.add("lens rim", bc.tube(circle(R + .6), 1.7), rim, shadow=False))
    off = 5.0; end = math.sqrt(R * R - 68) + .4; a = np.linspace(rad(80), rad(280), 40); ys = (off, end)                       # mouth right of the middle, tube comes in from the right
    ring = lambda r: np.concatenate([np.stack([r * np.cos(a), np.full(40, y), r * np.sin(a)], 1) for y in ys]); v = np.vstack([ring(1.5 * K), ring(1.0 * K)]); i = np.arange(39); q = [np.stack([i, i + 1, i + 41, i + 40], 1), np.stack([80 + i, 120 + i, 121 + i, 81 + i], 1), np.stack([i, 80 + i, 81 + i, i + 1], 1), np.array([(0, 40, 120, 80), (39, 119, 159, 79)])]; q = np.vstack(q)
    own(bc.add("lens tube", bc.Geo(v, np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])), bc.brass(), shadow=False)); w = bc.plastic(DEEP, rough=.4); own(bc.add("lens water", bc.box((-.5, off + .3, -.96 * K), (0, end, .96 * K)), w, shadow=False))
    d = sim("boat"); F = round((S8 - S7) * 30) + 2; TAIL = 16; T = S7 + np.arange(F) / 30; idx = np.array([phi(t) for t in T]) / (2 * PI) * float(d["period"] / d["dt"]); use = np.where(d["born"] <= idx.max())[0][::2]; x, r = lerp(d["x"][:, use], idx), lerp(d["r"][:, use], idx); a = np.random.default_rng(12).uniform(0, 2 * PI, len(use)); tube = (x < 0) & (r < .5)
    depth = np.where(tube, .6, r * k * np.cos(a) * .33); p = np.stack([depth, off - x * k, r * k * np.sin(a)], -1); young = np.where(d["born"][use] == 0, 1, ss(idx[:, None] - d["born"][use], 0, .09 * float(d["period"] / d["dt"]))); deep = d["kind"][use] == 1
    dx, dr = np.gradient(x, axis=0) * F / (idx[-1] - idx[0]) / float(d['dt']) - float(d['uc']), np.gradient(r, axis=0) * F / (idx[-1] - idx[0]) / float(d['dt']); mv = ss(np.hypot(dx, dr), .01, .10); size = np.where(deep, .45, .25 + .38 * mv) * young * (1 - ss(np.hypot(p[..., 1], p[..., 2]), R - 3.5, R - 1.5)); size = np.where(deep & tube, 0, size) * np.where(depth > -14, 1, 0)
    # no tracer and no tail lies on the cut wall or in front of the opening
    z = r * np.sin(a); sx, sz = np.diff(x, axis=0, prepend=x[:1]), np.diff(z, axis=0, prepend=z[:1]); free = np.full(x.shape, 9.0)
    for q in np.linspace(0, TAIL, 7): X, Z = x - q * sx, np.abs(z - q * sz); free = np.minimum(free, np.where(r < .5, np.maximum(X, .5 - Z), np.maximum(X, Z - .76)))
    size = size * ss(free, .04, .12)
    own(bc.animated_points("lens flow", p.astype(np.float32), size.astype(np.float32), value=np.where(deep, 1.0, .12 + .38 * mv).astype(np.float32), colors=("#8FC4E8", PALE, DEEP), streak=TAIL, start=S7, detail=2, emit=.6, jump=20))
    o, q = in_front(outlet(P, 1)[0] + (0, -1.8, .4), SIDE, 55.0); small = R / K * q; thin = bc.add("lens mark", bc.tube(circle(small) + o, .38), rim, shadow=False); u = C - o; L = math.hypot(u[1], u[2]); ang = math.atan2(u[2], u[1]); beta = math.acos((small - R) / L)
    for n, g in enumerate((ang + beta, ang - beta)):
        n1 = np.array((0, math.cos(g), math.sin(g))); A, Z = o + n1 * small, C + n1 * (R + 1.6); bc.add(f"lens line{n}", bc.tube(np.array([A, Z]), .3), rim, shadow=False)
    for o2 in [thin] + [bpy.data.objects[f"lens line{n}"] for n in (0, 1)]:
        f = lambda t, o2=o2: setattr(o2, "location", (0, 0, 0) if grow(t) > .97 else (0, 0, 1e3)); bc.on_frame(f); f(0)

def plume(P, name, t0, t1, speed, k=1.0):
    """Real time: the many pulses of the two jets blur into one soft wake that stays behind in the water."""
    F = round((t1 - t0) * 30) + 2; T = t0 + np.arange(F) / 30; way = np.array([speed(t) for t in T])[:, None]; rng = np.random.default_rng(6); n = 420; LEN = 190.0
    for side in (1, -1):
        X = (rng.uniform(0, LEN, n) + way) % LEN; a, u = rng.uniform(0, 2 * PI, n), rng.random(n) ** .6; r = u * (.8 + .065 * X); p = spread(P, side, X / BORE, r / BORE, a, flat=5.0); p[..., 2] = -np.abs(p[..., 2] + 1.0) - 1.0
        bc.animated_points(f"{name}{side}", p.astype(np.float32), (k * (.45 + .003 * X) * ss(X, 0, 5) * (1 - ss(X, 60, LEN)) * (1 - .4 * u)).astype(np.float32), value=np.clip(X / LEN * 1.3, 0, 1).astype(np.float32), colors=(DEEP, "#5AA7DE", "#8FC4E8"), streak=2.5, start=t0, detail=1, emit=.4, jump=40)

def steady(P):
    """S1 and S9: real time. S9: push against drag, drag grows with the square of the speed."""
    with during((0, S2)): plume(P, "s1 wake", 0, S2, travel)
    with during((S11, END)): plume(P, "s11 wake", S11, END, travel)
    with during((S9, S10)):
        plume(P, "s9 wake", S9, S10, lambda t: travel(t) + 40 * (t - S9)); fwd = np.array((0, 1.0, 0)); L = 62.0; v = lambda t: math.tanh((t - S9 + 2.77) / 5.05)
        arrow("thrust", (0, -86, 13), tuple(fwd * L), width=7); arrow("drag", lambda t: (0, 242 + L * v(t) ** 2, 13), lambda t: -fwd * L * v(t) ** 2, width=7)

def daylight():
    """The studio lamps burn normally before the last shot. In S1, S8 and S11 the rim lamp would mirror itself in the water."""
    lamps = [(q, q.data.energy) for q in bpy.data.objects if q.type == "LIGHT" and q.data.type == "AREA"]; bc.on_frame(lambda t: [setattr(q.data, "energy", e) for q, e in lamps] if t < S11 else None); bc.on_frame(lambda t: setattr(bpy.data.lights["rim"], "specular_factor", 0.0 if t < S2 or S8 <= t < S9 or t >= S11 else 1.0))

def straw():
    """S10: blowing makes a jet, sucking takes air from all around. Simulation A with a 6 mm straw."""
    D, Z, Y0, TOP, YP = 6.0, -12.0, -48.0, 56.0, 32.0; G = FLOOR - 6.2; go, stop, suck = 73.8, 76.4, 77.1; HIT, RATE = .78, 36
    def angle(t):
        q = 0.0
        if go + HIT < t < stop + .15: u = t - go - HIT; q = 35 * (1 - math.exp(-u / .25)) + 1.5 * math.sin(2 * PI * 1.5 * u) * float(ss(u, .3, .8))
        elif t >= stop + .15: u = t - stop - .15; q0 = 35 + 1.5 * math.sin(2 * PI * 1.5 * (stop + .15 - go - HIT)); q = q0 * math.exp(-u / .08) * (1 + u / .08) - .3 * float(ss(t, suck, suck + .5))        # falls back without swinging past the middle, or it would look as if it were sucked in
        return q
    n = 26; along = np.linspace(0, 100, n)
    def paper(t):
        th = np.radians(angle(t) * (.75 + .5 * along / 100)); m = np.r_[0, (th[1:] + th[:-1]) / 2]; ds = np.r_[0, np.diff(along)]; return YP + np.cumsum(np.sin(m) * ds), TOP - np.cumsum(np.cos(m) * ds)
    def verts(t): y, z = paper(t); return np.concatenate([np.stack([np.full(n, x), y + o, z], 1) for x, o in ((-10, 0), (10, 0), (10, .5), (-10, .5))]).reshape(4, n, 3).transpose(1, 0, 2).reshape(-1, 3)
    with during((S10, S11)):
        F = np.vstack([strip_faces(n, 4), [(3, 2, 1, 0), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]]); bc.animated_mesh("paper", verts, F, bc.plastic("#F4F1E8", rough=.8), angle=40); wood = bc.plastic("#46525F")
        bc.add("arm", bc.box((-34, YP - 2.5, TOP - 1), (13, YP + 3, TOP + 4)), wood); bc.add("post s10", bc.box((-40, YP - 3, G), (-34, YP + 3, TOP + 4)), wood); bc.add("foot", bc.box((-58, YP - 30, G), (-20, YP + 30, G + 4)), wood); bc.add("wall", bc.box((-150, -900, G), (-146, 900, 700)), bc.plastic("#56788F", rough=.9)); bc.add("table", bc.box((-146, -900, G - 1), (400, 900, G + .3)), bc.plastic("#C9D3D9", rough=.7))
        g = bc.tube(np.array([(0, y, Z) for y in np.linspace(-420, Y0, 200)]), 3.45, 3.0, seg=40); st = bc.add("straw", g, bc.plastic("teal", rough=.3))
        bc.add("holder", bc.box((-5, Y0 - 62, G), (5, Y0 - 52, Z - 3.4)), wood); bc.add("holder foot", bc.box((-18, Y0 - 76, G), (18, Y0 - 38, G + 4)), wood)
        for nm, t0, t1 in (("blow", go, stop + .3), ("suck", suck - .4, S11)):
            d = sim(nm); K = round((t1 - t0) * 30) + 2; T = t0 + np.arange(K) / 30; idx = np.clip((T - (go if nm == "blow" else suck)) * (RATE if nm == "blow" else 40), 0, None) / float(d["dt"]); x, r = lerp(d["x"], idx), lerp(d["r"], idx); kind = d["kind"]; a = np.random.default_rng(2).uniform(0, 2 * PI, x.shape[1])
            i2, i1 = np.clip(idx + 2, 0, len(d["x"]) - 1), np.clip(idx - 2, 0, len(d["x"]) - 1); v = np.hypot(lerp(d["x"], i2) - lerp(d["x"], i1), lerp(d["r"], i2) - lerp(d["r"], i1)) / np.maximum((i2 - i1) * float(d["dt"]), 1e-6)[:, None]; w = ss(v, .004, .06)
            y = Y0 + x * D; hit = np.array([np.interp(-(Z + ri * D * np.sin(a)), -zq, yq) for ri, (yq, zq) in zip(r, map(paper, T))])
            if nm == "blow": gap = hit - y; r = r * (1 + 1.7 * np.exp(-np.maximum(gap, 0) / 9)); size = np.where(kind == 1, np.random.default_rng(5).uniform(.2, .5, len(kind)), .4 * w * ss(gap, 8, 22) * (T < go + HIT + 1)[:, None]) * ss(gap, .8, 3); size = size * (1 - ss(T, stop, stop + .3))[:, None]
            else: size = (.28 + .36 * w) * ss(T, t0, suck)[:, None] * ss(np.abs(hit - y), 1, 3)
            p = np.stack([r * D * np.cos(a), y, Z + r * D * np.sin(a)], -1); size = size * np.where((x < .05) & (r < .5), 0, 1) * ss(p[..., 2], G + 1, G + 5)
            with during((t0, t1)): bc.animated_points("air " + nm, p.astype(np.float32), size.astype(np.float32), value=np.clip(w if nm == "suck" else 1, 0, 1) + np.zeros_like(size, np.float32), colors=("#A9C6D8", "#FFFFFF"), streak=1.2 if nm == "blow" else 4, start=t0, detail=1, emit=.5, jump=11 if nm == "blow" else 30)

def shade():
    """S11: sun from above, the shadow of a parasol lies over the basin. The parasol itself stays out of the picture. With finer shadow maps than 2 mm Blender leaves a sunny square beside the boat."""
    with during((S11, END)):
        d = bpy.data.lights.new("sun", "SUN"); d.energy = 3.7; d.shadow_maximum_resolution = .02; d.angle = rad(1.5); d.color = bc._hex("#FFF3DC")[:3]; o = bpy.data.objects.new("sun", d); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (rad(12), rad(10), 0)
        m = 320; a = np.linspace(0, 2 * PI, m, endpoint=False); R = 1 - .09 * np.abs(np.sin(6 * a)) ** .8; v = np.vstack([[(0, 0, 60)], np.stack([250 * R * np.cos(a), 760 * R * np.sin(a), np.zeros(m)], 1)]); i = np.arange(m); c = bc.add("parasol", bc.Geo(v, np.stack([np.zeros(m, int), 1 + i, 1 + (i + 1) % m], 1)), bc.plastic("white")); c.visible_camera = False; c.visible_glossy = False; c.visible_diffuse = False
        bc.place(c, lambda t: (40, 430 - travel(t), 420)); lamps = [(q, q.data.energy) for q in bpy.data.objects if q.type == "LIGHT" and q.data.type == "AREA"]; bc._updaters.append(lambda t: [setattr(q.data, "energy", e * .42) for q, e in lamps])
        # fades to the background colour in the last half second
        w = bc._new_mat("fade"); w[0].surface_render_method = "BLENDED"; bc._set(w[3], color=(0, 0, 0, 1), spec=0, emit=bc._hex("#CDDAE3"), emit_strength=1.0, alpha=0.0); bc.animate_input(w[0], "Alpha", lambda t: float(ss(t, END - .5, END - 1 / 30)))
        q = bc.add("fade", bc.Geo([(-9, -6, 0), (9, -6, 0), (9, 6, 0), (-9, 6, 0)], [(0, 1, 2), (0, 2, 3)]), w[0], shadow=False); q.parent = bpy.context.scene.camera; q.location = (0, 0, -.1)

def build():
    bc.studio(center=(0, 60, 0), size=300, view_az=0, floor_z=FLOOR - 6.3); bc.camera([(n / bc.FPS, view(n / bc.FPS)) for n in range(round(DURATION * bc.FPS) + 1)], ease="linear", lens=50)

    P = Pipe(); BOAT = ((0, S10), (S11, END)); CUT = ((S3, S8),); LEN = 150.2
    with during(*BOAT):
        _, hg = hull(); tea_light(); sleeves(P); bc.warm_light(tuple(B((0, 86, 38))), .8).data.specular_factor = 0.0
    with during((0, S3), (S8, S10), (S11, END)): full_tube(P, "tube", lambda t: .10)
    glow = Track([(18.3, 0), (21.5, 1.0), (S4, .85)])
    with during(*CUT): cut_tube(P, "tube cut", Track([(S3 + .15, 0), (S3 + 1.0, 80)]), glow)
    clear = lambda: bc.water(inner=.12, edge=.7, emit=.10)
    with during((0, S2), (S8, S9), (S11, END)): water("water", np.unique(np.r_[np.arange(-112, -50, 4), np.arange(-50, 50, 2.), np.arange(50, 110, 4), 110]), hg, 1.0, Track([(0, 1), (S8, 1), (S8 + .1, 1)]), clear()); basin(116, True, "basin")
    with during((S2, S8), (S9, S10)): water("water cut", np.unique(np.r_[np.arange(-112, -50, 4), np.arange(-50, 50.1, 2.)]), hg, .7, lambda t: .5 if t >= S9 else .25, clear()); basin(50, False, "tank")
    engine(P)
    with during((S2, S3)): tracers(P, "s2 flow", S2, S3, phi)
    inside(P); momentum(P); steady(P); straw(); daylight(); shade()
    for o in bpy.data.objects:                                               # thousands of small shadows would only cost time
        if o.type == "MESH" and "value" in o.data.attributes: o.visible_shadow = False

def engine(P):
    h = P.half; deep = bc.plastic(DEEP, rough=.25); deep.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .25; deep.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = bc._hex(DEEP)
    E = P.end - .15; cut_on = S3 + .2
    with during((cut_on, 23.0)): half_round(P, "water all", lambda t: (-E, E), deep, n=520)
    with during((23.0, S8)):
        for side in (1, -1): half_round(P, f"water {side}", lambda t, side=side: (h + face(t), E) if side > 0 else (-E, -h - face(t)), deep)
    # steam: first patches that grow from the places over the flame, then everything between the two water surfaces
    S = np.arange(-h - 40, h + 40.1, .5); p = P.at(S, P.p); foot = B((0, 86, 43.9)); c = B((0, 86, 52.9)); ang = np.abs(np.arctan2(p[:, 1] - c[1], -(p[:, 2] - c[2]))); mid = np.clip(1 - np.abs(p[:, 0]) / 5.5, 0, 1); start = 19.9 + 1.7 * ang / PI + .5 * (1 - mid)
    def alpha(t):
        edge = np.clip((h + face(t) - np.abs(S)) / .5 + .5, 0, 1); fill = ss(t, start, start + .9); dens = np.interp(t, [S5, S5B - .5, S5B + 1.5, S6 - .1, S6], [.93, .55, .72, .93, .93]); return edge * fill * dens
    with during((S3, S8)): ribbon(P, "steam", S, alpha)
    rng = np.random.default_rng(4); n = 170; bs = rng.uniform(-h + 3, h - 3, n); j = np.searchsorted(S, bs); t0 = start[j] - 1.0 + rng.uniform(-.35, .5, n); q = P.at(bs, P.p) + P.at(bs, P.O) * .22 + P.at(bs, P.W) * rng.uniform(-.75, .75, n)[:, None]
    F = round((S4 - S3) * 30) + 2; T = S3 + np.arange(F)[:, None] / 30; R = .62 * np.sqrt(np.clip((T - t0) / 1.7, 0, 1)) * (1 - ss(T, start[j] + .5, start[j] + 1.1)) * (T > cut_on + .3)
    with during((S3, S4)): bc.animated_points("bubbles", np.broadcast_to(q.astype(np.float32), (F, n, 3)), R.astype(np.float32), value=0, colors=("#FFFFFF", "#FFFFFF"), start=S3, detail=2, emit=.45)
    bc.anchor("coil_top", tuple(B((0, 86, 63.5)))); bc.anchor("steam_mid", tuple(B((5.6, 91, 60.4)))); bc.anchor("water_leg", tuple(P.pos(75) + (1, 0, 0))); bc.anchor("leg_cool", tuple(P.pos(20) + (1.2, 0, 0)))
