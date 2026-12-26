"""How can breath run a steam engine? Scene of the film, 90 s. See storyboard.md for the idea of every shot and README.md for what is calculated and what is simplified.

World: millimetres of the kit, x to the right and z up seen from the wheel side, y to the back (mouthpiece). The shaft lies in the origin. motion.py moves every part, sim_air.py moves the air."""
import math, os, sys, tempfile
import bpy
import numpy as np
import blender_common as bc
from blender_common import Track

ID = "steam-engine"
DURATION = 90.0
SAMPLES = 24

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from motion import *
DATA = os.environ.get("STEAM_ENGINE_DATA") or os.path.join(tempfile.gettempdir(), "steam-engine-data")        # result of sim_air.py
FRESH, USED, FLOOR = "#0B6FD6", "#8496A3", -36.2
OPEN0, OPEN1 = 11.6, 14.2                                                    # the engine opens
rad, deg = math.radians, math.degrees


class during:
    """Everything made inside `with during((a, b), ...)` is visible and updated only in these intervals (seconds)."""
    def __init__(self, *iv): self.iv = iv
    def __enter__(self): self.n = len(bc._updaters); self.o = set(bpy.data.objects.keys())
    def __exit__(self, *e):
        if e[0]: return
        iv, obs = self.iv, [o for o in bpy.data.objects if o.name not in self.o and not o.get("own time")]
        on = lambda t: any(a <= t < b for a, b in iv)
        for o in obs: o["own time"] = 1
        def gate(t):
            h = not on(t)
            for o in obs: o.hide_render = h
        for i in range(self.n, len(bc._updaters)):
            f = bc._updaters[i]
            if not getattr(f, "gate", False): bc._updaters[i] = lambda t, f=f: f(t) if on(t) else None
        gate.gate = True; bc.on_frame(gate); gate(0)


# ---------------------------------------------------------------- movement

def lift(t): return (0, 0, float(piston(angle(t))))
def slide(t): return (0, 0, float(slider(angle(t))))
def spin(t): return (0, -deg(angle(t)) % 360, 0)
def _con(t):
    a = angle(t); x, z = -R * math.sin(a), R * math.cos(a); top = 42 + float(piston(a)); b = math.atan2(x, top - z); return b, (42 * math.sin(b), 0, top - 42 * math.cos(b))
def _val(t):
    a = angle(t); L = math.sqrt(VROD ** 2 - ECC ** 2); b = math.asin(ECC * math.cos(a) / VROD) - math.asin(ECC / VROD); return b, (L * math.sin(b), 0, L + float(slider(a)) - L * math.cos(b))
MOVE = dict(piston=dict(loc=lift), rod=dict(loc=lift), slider=dict(loc=slide), wheel=dict(rot=spin), crank=dict(rot=spin),
            conrod=dict(loc=lambda t: _con(t)[1], rot=lambda t: (0, -deg(_con(t)[0]), 0)), valverod=dict(loc=lambda t: _val(t)[1], rot=lambda t: (0, -deg(_val(t)[0]), 0)))


# ---------------------------------------------------------------- engine

COLOUR = dict(cylinder="white", cover="white", bottom="white", piston="yellow", rod="yellow", conrod="yellow", slider="violet", valverod="violet", crank="violet", wheel="teal", foot="teal", frame="graphite", chimney="graphite", mouth="green")
_npz = np.load(os.path.join(HERE, "engine.npz"))
def part(n): return bc.Geo(_npz[n + "_v"].astype(float), _npz[n + "_f"].astype(np.int64))

def screw(p, d, L):
    """M3 screw with a cylinder head: p = under the head, d = direction it points to"""
    g = bc.lathe([(0, 3), (1.3, 3), (1.3, 1.6), (1.35, 1.6), (1.35, 3), (2.5, 3), (2.75, 2.7), (2.75, 0), (1.45, 0), (1.45, -L), (0, -L)], 24); return turn(g, d).move(*p)
def turn(g, d):
    """from the direction -z to d"""
    return {(0, 0, -1): lambda: g, (0, 0, 1): lambda: g.rotate(x=180), (0, 1, 0): lambda: g.rotate(x=90), (0, -1, 0): lambda: g.rotate(x=-90), (1, 0, 0): lambda: g.rotate(y=-90), (-1, 0, 0): lambda: g.rotate(y=90)}[d]()
def total(gs):
    out = gs[0]
    for g in gs[1:]: out = out + g
    return out
def hardware():
    """bought parts in their places, grouped by the part they move with"""
    top = math.sqrt(VROD ** 2 - ECC ** 2); ring = lambda r0, r1, h, seg: bc.lathe([(r0, 0), (r1, 0), (r1, h), (r0, h), (r0, 0)], seg); nuts = []
    for i in range(6): q = rad(60 * i + 30); nuts.append((bc.lathe([(3.9, 0), (7.3, 0), (7.3, 6.4), (3.9, 6.4), (3.9, 0)], 6) + bc.lathe([(3.3, .1), (4.2, .1), (4.2, 6.3), (3.3, 6.3), (3.3, .1)], 40)).rotate(z=deg(q) + 30).rotate(x=-90).move(19.8 * math.cos(q), 5.0, 19.8 * math.sin(q)))
    still = [screw((s * 12, 12, 39), (0, 1, 0), 8) for s in (-1, 1)] + [screw((s * 24, 12, -27), (0, 1, 0), 8) for s in (-1, 1)] + [screw((s * 17.6, 0, 48), (0, 0, 1), 8) for s in (-1, 1)] + [screw((s * 13.3, 26.9, z), (0, -1, 0), 8) for s in (-1, 1) for z in (59, 91)]
    still += [ring(8.6, 11, 7, 48).rotate(x=-90).move(0, 13, 0), ring(4.02, 6, 7, 48).rotate(x=-90).move(0, 13, 0)]
    return dict(still=total(still), nuts=total(nuts), wheel=screw((0, -5, 10), (0, 1, 0), 16), crank=total([screw((0, 23.6, 0), (0, -1, 0), 16), screw((5, 29.9, 0), (0, -1, 0), 8)]), rod=screw((0, -5, 42), (0, 1, 0), 8), piston=screw((8, 0, 84.6), (-1, 0, 0), 16), slider=screw((0, 29.9, top), (0, -1, 0), 8))

def engine(name, cuts=None, normal=None, shine=None):
    """The whole engine. cuts: how far the cut plane has come (mm along normal), opens cylinder, cover, slider, piston and mouthpiece."""
    H = hardware(); steel = bc.metal(); out = {}
    for n, c in COLOUR.items():
        o = bc.add(f"{name} {n}", part(n), bc.plastic(c)); out[n] = o
        if cuts is not None and n in ("cylinder", "cover", "bottom", "piston", "slider", "mouth"): bc.cut(o, normal, cuts, bc.cut_face({"white": "teal"}.get(c, c), .2))
        if n in MOVE: bc.place(o, **MOVE[n])
    for n, g in H.items():
        mat = steel
        if n == "nuts" and shine: mat = bc.metal(); mat.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = bc._hex("#FFFFFF"); bc.animate_input(mat, "Emission Strength", shine)
        o = bc.add(f"{name} steel {n}", g, mat); out["steel " + n] = o
        if cuts is not None and n in ("still", "slider"): bc.cut(o, normal, cuts, bc.metal("#8E979E", .5))
        k = "wheel" if n == "nuts" else n
        if k in MOVE: bc.place(o, **MOVE[k])
    return out


# ---------------------------------------------------------------- air

def press(t):
    """1 = the air pushes from above, -1 = from below, 0 near the ends of the stroke"""
    s = math.sin(angle(t)); return math.copysign(float(ss(abs(s), .04, .30)), s)

def tint():
    """A light blue veil over every space that is open to the mouthpiece."""
    def veil(name, quads, on, colour="#5BB4F2"):
        m = bc._new_mat("veil " + name)[0]; m.surface_render_method = "BLENDED"; p = m.node_tree.nodes["Principled BSDF"]; bc._set(p, color=bc._hex(colour), rough=1, spec=0, emit=bc._hex(colour), emit_strength=.5); f = lambda t: .38 * on(t) * float(ss(t, OPEN1 - .4, OPEN1 + .5)); bc.animate_input(m, "Alpha", f)
        verts = lambda t: np.array([(.12, y, z) for y0, y1, z0, z1 in quads(t) for y, z in ((y0, z0), (y0, z1), (y1, z1), (y1, z0))], float); n = len(quads(0)); bc.animated_mesh("veil " + name, verts, np.arange(4 * n).reshape(-1, 4), m, shadow=False)
    s = lambda t: slide(t)[2]; d = lambda t: lift(t)[2]
    grey = lambda k: (lambda t: [(-12.95, 13, *((min(92 + d(t), 95.3), 95.4) if k > 0 else (54.35, max(78 + d(t), 54.5))))], lambda t: 1.1 * max(-k * press(t), 0))
    veil("used top", *grey(1), "#B4C0C8"); veil("used low", *grey(-1), "#B4C0C8")
    veil("in", lambda t: [(28, 57, 72.3, 77.7), (24.3, 28, 72, 78), (21.05, 24.25, 67 + s(t), 83 + s(t))], lambda t: 1.0)
    veil("top", lambda t: [(-12.95, 13, min(92 + d(t), 95.3), 95.4), (13, 18.6, 92, 95.4), (15.3, 18.6, 83.3, 92), (18.6, 21.0, 83.3, 87.7)], lambda t: max(press(t), 0))
    veil("low", lambda t: [(-12.95, 13, 54.35, max(78 + d(t), 54.5)), (13, 18.6, 54.6, 58), (15.3, 18.6, 58, 66.6), (18.6, 21.0, 62.3, 66.6)], lambda t: max(-press(t), 0))

def tint_front():
    for name, sign in (("top front", 1), ("low front", -1)):
        m = bc._new_mat("veil " + name)[0]; m.surface_render_method = "BLENDED"; p = m.node_tree.nodes["Principled BSDF"]; bc._set(p, color=bc._hex("#5BB4F2"), rough=1, spec=0, emit=bc._hex("#5BB4F2"), emit_strength=.5); bc.animate_input(m, "Alpha", lambda t, k=sign: .5 * max(k * press(t), 0))
        z = lambda t, k=sign: (min(92 + lift(t)[2], 95.3), 95.4) if k > 0 else (54.35, max(78 + lift(t)[2], 54.5))
        bc.animated_mesh("veil " + name, lambda t, z=z: np.array([(x, -.12, z(t)[i]) for x, i in ((-12.95, 0), (12.95, 0), (12.95, 1), (-12.95, 1))], float), np.array([(0, 1, 2, 3)]), m, shadow=False)

def air():
    f = os.path.join(DATA, "air.npz")
    if not os.path.exists(f): raise RuntimeError(f"{f} is missing. Run: uv run sim_air.py FOLDER, then set STEAM_ENGINE_DATA=FOLDER")
    d = np.load(f); p, v, s, x, t0 = d["p"], d["v"].astype(np.float32), d["s"].astype(np.float32), d["x"], float(d["t0"]); n = p.shape[1]
    q = np.empty((len(p), n, 3), np.float32); q[..., 0] = x; q[..., 1:] = p; T = t0 + np.arange(len(p)) / 30; s = s * .30 * ss(T, OPEN1 - .8, OPEN1 + .3)[:, None]; s = s * (1 - ss(q[..., 1], 70, 78)) * np.where(q[..., 1] > 57, .8, 1); s[~np.isfinite(s)] = 0
    # inside the round mouthpiece the dots stay within its bore
    q[..., 0] = np.where(q[..., 1] > 24.3, np.sqrt(np.maximum(2.5 ** 2 - (q[..., 2] - 75) ** 2, .01)) * (x / 2.4), q[..., 0]); q[~np.isfinite(p[..., 0])] = np.nan
    return bc.animated_points("air", q, s, value=v, colors=(USED, "#5F9CD0", FRESH), streak=2.2, start=t0, detail=1, emit=.35, jump=4)

def breath(name, t0, t1, on, n=70, size=.75):
    """Streaks that flow into the mouthpiece."""
    F = round((t1 - t0) * 30) + 2; T = t0 + np.arange(F) / 30; rng = np.random.default_rng(7); u = (rng.random(n) + np.cumsum([on(t) for t in T])[:, None] / 30 * 1.5) % 1; y = 108 - 52 * u; w = 2.3 + 5.0 * ss(y, 60, 108); a, r = rng.uniform(0, 2 * PI, n), np.sqrt(rng.random(n)); p = np.stack([r * w * np.cos(a), y, 75 + r * w * np.sin(a)], -1)
    R0 = size * np.array([min(1, on(t) * 1.5) for t in T])[:, None] * ss(u, 0, .2) * (1 - ss(u, .93, 1)); bc.animated_points(name, p.astype(np.float32), R0.astype(np.float32), value=1.0, colors=(USED, "#5F9CD0", FRESH), streak=2.6, start=t0, detail=1, emit=.35, jump=40)

def exhaust(name, t0, t1, n=900, size=.62, fast=False):
    """Used air above the chimney: as many dots as the piston pushes out."""
    F = round((t1 - t0) * 30) + 2; T = t0 + np.arange(F) / 30; A = np.array([angle(t) for t in T]); way = np.concatenate([[0], np.cumsum(np.abs(np.diff(piston(A))))]); rate = 3.2 if fast else 7.0; m = min(n, int(way[-1] * rate) + 1); born = np.interp((np.arange(m) + .5) / rate, way, T); rng = np.random.default_rng(9); L = 1.1 if fast else 2.2; a, r = rng.uniform(0, 2 * PI, m), np.sqrt(rng.random(m)); u = (T[:, None] - born) / L
    up = 40 * (1 - np.exp(-2.2 * np.clip(u, 0, 1))) / (1 - math.exp(-2.2)); w = 2.6 + .20 * up; p = np.stack([9.5 + r * w * np.cos(a) + .06 * up * np.sin(3 * u + a), 18 + r * w * np.sin(a) + .06 * up * np.cos(2.5 * u + a), 112 + up], -1); s = size * ss(u, 0, .12) * (1 - ss(u, .45, 1)) * (u > 0) * (u < 1)
    p[(u <= 0) | (u >= 1)] = np.nan; bc.animated_points(name, p.astype(np.float32), s.astype(np.float32), value=0.0, colors=(USED, USED), streak=1.5, start=t0, detail=1, emit=.35, jump=20)

def forces():
    """The push of the air on the piston, drawn on the piston."""
    L = 15.5
    with during((S3, S4)):
        def base(t): s = press(t); z = lift(t)[2]; return (-6.5, 0, 92.6 + z if s >= 0 else 78 + z)
        bc.arrow("push", base, lambda t: (0, 0, -L * press(t)), width=4.6)
    with during((S5, S7)):
        def b2(t): s = press(t); z = lift(t)[2]; return (0, -14.5, 92 + z if s >= 0 else 78 + z)
        bc.arrow("push2", b2, lambda t: (0, 0, -L * press(t)), width=4.6)
    bc.anchor("push_place", lambda t: (-6.5, 0, 85 + lift(t)[2]))


# ---------------------------------------------------------------- steam and book

def volumes():
    """S7: one cubic centimetre of water and the same water as steam, in the right size (1 : 1700)."""
    a = 1000 ** (1 / 3); b = 1.7e6 ** (1 / 3); cy = 0.0
    wood = bc.plastic("graphite")
    def frame_of(name, c, size, mat, r):
        e = [((x, y, 0), (x, y, 1)) for x in (0, 1) for y in (0, 1)] + [((x, 0, z), (x, 1, z)) for x in (0, 1) for z in (0, 1)] + [((0, y, z), (1, y, z)) for y in (0, 1) for z in (0, 1)]; P = np.array(e, float) - (.5, .5, 0)
        g = total([bc.tube(np.array([p, q]) * 100, r, seg=10) for p, q in P]); o = bc.add(name, g, mat, shadow=False); return bc.place(o, c, scale=lambda t: max(1e-3, size(t) / 100))
    grow = lambda t: a + (b - a) * float(ss(t, S7 + 1.5, S7 + 3.6)); left, right = (0, 92, FLOOR + .3), (0, -46, FLOOR + .3)
    bc.add("drop", bc.box((-a / 2, 92 - a / 2, FLOOR + .3), (a / 2, 92 + a / 2, FLOOR + .3 + a)), bc.water(inner=.55, edge=.9), shadow=False)
    frame_of("steam edges", right, grow, bc.plastic("white"), .55)
    m = bc._new_mat("vapour"); m[0].surface_render_method = "BLENDED"; bc._set(m[3], color=bc._hex("#FFFFFF"), rough=1, spec=0, emit=bc._hex("#FFFFFF"), emit_strength=.35); bc.animate_input(m[0], "Alpha", lambda t: .30 * float(ss(t, S7 + 1.4, S7 + 2.2)))
    o = bc.add("steam body", bc.box((-50, -50, 0), (50, 50, 100)), m[0], shadow=False); bc.place(o, right, scale=lambda t: max(1e-3, grow(t) / 100 * .995))
    w = bc.add("water start", bc.box((-50, -50, 0), (50, 50, 100)), bc.water(inner=.55, edge=.9), shadow=False); bc.place(w, right, scale=lambda t: max(1e-3, a / 100 * (1 - float(ss(t, S7 + 1.4, S7 + 2.0)))))
    rng = np.random.default_rng(5); n = 260; F = round((S8 - S7) * 30) + 2; T = S7 + np.arange(F) / 30; q = rng.uniform(-.47, .47, (n, 3)) + (0, 0, .5); k = 2 * PI * rng.integers(1, 3, (n, 3)) / 7; ph = rng.uniform(0, 2 * PI, (n, 3)); j = q[None] + .03 * np.sin(k[None] * T[:, None, None] * 2 + ph[None]); g = np.array([grow(t) for t in T])[:, None, None]; j = np.clip(j, (-.47, -.47, .03), (.47, .47, .97))
    bc.animated_points("vapour dots", (j * g + np.array(right)).astype(np.float32), (1.15 * ss(T, S7 + 1.4, S7 + 2.4))[:, None].astype(np.float32) * np.ones((1, n), np.float32), value=0, colors=("#FFFFFF", "#FFFFFF"), start=S7, detail=2, emit=.5)
    for k in range(-20, 21): bc.add(f"line {k}", total([bc.box((-160, 10 * k - .15 - .15 * (k % 10 == 0), FLOOR), (160, 10 * k + .15 + .15 * (k % 10 == 0), FLOOR + .12))]), bc.plastic("#8FA3B0"), shadow=False)
    bc.anchor("water_cube", (0, 92, FLOOR + a)); bc.anchor("steam_cube", lambda t: (0, right[1] + grow(t) * .3, FLOOR + grow(t) * .9))

def book():
    """S8: breath lifts a book. The bag gets a flat top under the book and round edges."""
    G = FLOOR + .2; blow = lambda t: float(ss(t, S8 + 2.0, S8 + 5.6)); h = lambda t: 1.6 + 30 * blow(t); A, B = 118.0, 88.0; nu, nv = 61, 49; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
    def surf(t, side):
        H = h(t); r = max(H * .62, 1.0); ex, ey = A * (1 - np.abs(u)), B * (1 - np.abs(v)); d = np.minimum(ex, ey) + .0; k = np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1)); corner = 1 - .55 * np.exp(-(ex + ey) / (r * 1.3 + 1e-6)); wave = 1 + .05 * blow(t) * np.sin(17 * u + 3 * v) * np.sin(13 * v) * np.exp(-d / 14)
        pull = 1 - .05 * blow(t); z = H / 2 + side * H / 2 * k * corner * np.where(d < 22, wave, 1); return np.stack([v * B * pull, u * A * pull, G + np.clip(z, 0, H)], -1).reshape(-1, 3)
    i = np.arange((nu - 1) * nv).reshape(nu - 1, nv)[:, :-1].ravel(); quad = np.stack([i, i + 1, i + nv + 1, i + nv], 1)
    m = bc.petg("#9CCBE6", .30, .92); N = nu * nv; bc.animated_mesh("bag", lambda t: np.vstack([surf(t, 1), surf(t, -1)]), np.vstack([quad[:, ::-1], quad[:, ::1] + N]), m, angle=60)
    lie = lambda t: (0, -6, G + h(t) + .1); cover = bc.plastic("teal", rough=.35); W, D, HB = 74.0, 105.0, 24.0
    c = total([bc.box((-W, -D, 0), (W, D, 2)), bc.box((-W, -D, HB - 2), (W, D, HB)), bc.box((-W, -D, 0), (-W + 2.5, D, HB))]); bc.place(bc.add("book cover", c, cover), lie); bc.place(bc.add("book pages", bc.box((-W + 2.5, -D + 3, 2), (W - 3, D - 3, HB - 2)), bc.plastic("#F3EEDF", rough=.8)), lie)
    lines = total([bc.box((W - 3.2, -D + 3, z), (W - 2.9, D - 3, z + .25)) for z in np.arange(3.2, HB - 2, 1.6)]); bc.place(bc.add("book lines", lines, bc.plastic("#CFC6AE"), shadow=False), lie)
    bc.place(bc.add("book sign", total([bc.box((-40, -62, HB), (-32, 62, HB + .4)), bc.box((-20, -40, HB), (-15, 40, HB + .4))]), bc.plastic("yellow"), shadow=False), lie)
    path = bc.smooth_path([(0, 104, G + 2.5), (0, 128, G + 5), (0, 165, G + 24), (0, 215, G + 62), (0, 262, G + 100)], 2.0); st = bc.add("straw", bc.tube(path, 3.6, 3.0, seg=28), bc.petg("#7CCB74", .35, .95)); tape = bc.add("tape", bc.box((-17, 105, G - .05), (17, 120, G + 7)), bc.plastic("white", rough=.6))
    F = round((S9 - S8) * 30) + 2; T = S8 + np.arange(F) / 30; sp = lambda t: 260.0 * float(ss(t, S8 + 1.6, S8 + 2.2)) * (1 - float(ss(t, S8 + 5.4, S8 + 5.9))); p, r = bc.flow_points(path[::-1], 60, F, lambda t: sp(S8 + t), spread=1.7, radius=1.0); on = np.array([min(1, sp(t) / 80) for t in T])[:, None]
    bc.animated_points("straw air", p, (r * on).astype(np.float32), value=1.0, colors=(USED, "#5F9CD0", FRESH), streak=2.0, start=S8, detail=1, emit=.35, jump=40)
    rng = np.random.default_rng(3); n = 420; q = np.c_[rng.uniform(-.9, .9, n), rng.uniform(-.92, .92, n), rng.uniform(.12, .88, n)]; fill = np.array([blow(t) for t in T]); born = np.sort(rng.random(n)) * .98; age = ss(fill[:, None] - born, 0, .08); come = np.clip((fill[:, None] - born) / .25, 0, 1); start = np.array((0, .95, .5)); X = start + (q[None] - start) * (1 - (1 - come[..., None]) ** 2); hh = np.array([h(t) for t in T])[:, None]
    P = np.stack([X[..., 0] * B * .9 + 1.6 * np.sin(1.7 * T[:, None] + 9 * q[:, 0]), X[..., 1] * A * .92 + 1.6 * np.cos(1.3 * T[:, None] + 7 * q[:, 1]), G + X[..., 2] * hh], -1); bc.animated_points("bag air", P.astype(np.float32), (1.25 * age).astype(np.float32), value=1.0, colors=(USED, "#5F9CD0", FRESH), start=S8, detail=1, emit=.35)
    for k, y in enumerate((-84, -42, 0, 42)): bc.arrow(f"lift{k}", lambda t, y=y: (W + 4, y, G + h(t) - 1), lambda t: (0, 0, 22 * float(ss(t, S8 + 2.4, S8 + 3.4)) * (1 - float(ss(t, S9 - .5, S9 - .1)) * 0)), width=4.6)
    bc.anchor("bag", lambda t: (W + 14, -98, G + h(t) * .5))


# ---------------------------------------------------------------- the film

def cam(target, az, el, width): return dict(target=tuple(map(float, target)), az=float(az), el=float(el), dist=width * 50 / 36, lens=50)
SIDE = cam((0, 44, 71), 180, 3, 166)
def view(t):
    """Camera of the moment, hard cuts at S5, S7, S8 and S9."""
    kf = lambda *q: (lambda u: {n: (tuple(v) if np.ndim(v) else float(v)) for n, v in {**{n: Track([(a, k[n]) for a, k in q])(u) for n in ("target", "az", "el", "dist")}, "lens": 50}.items()})
    if t < S4: return kf((0, cam((-34, 60, 60), 214, 13, 384)), (7.2, cam((-31, 57, 60), 211, 13, 372)), (11.0, cam((0, 30, 62), 192, 7, 236)), (15.2, dict(SIDE)), (30.6, dict(SIDE)), (32.4, cam((0, 44, 84), 180, 3, 170)), (S4 - .1, cam((0, 44, 84), 180, 3, 170)))(t)
    if t < S5: return kf((S4 - .1, cam((0, 44, 84), 180, 3, 170)), (S4 + 1.5, cam((0, 31, 74), 180, 2, 118)), (43.0, cam((0, 31, 74), 180, 2, 118)), (45.2, cam((0, 24, 33), 143, 9, 236)), (S5, cam((0, 24, 33), 139, 9, 230)))(t)
    if t < S7: return kf((S5, cam((0, 0, 21), 283, 6, 290)), (55.4, cam((0, 0, 21), 277, 6, 284)), (61.4, cam((0, 0, 21), 274, 5, 280)), (63.4, cam((0, 0, -2), 289, 9, 176)), (S7, cam((0, 0, -2), 293, 9, 172)))(t)
    if t < S8: return kf((S7, cam((0, 12, 6), 24, 15, 400)), (S8, cam((0, 12, 6), 19, 15, 385)))(t)
    if t < S9: return kf((S8, cam((0, 62, 8), 26, 15, 420)), (S9, cam((0, 58, 8), 22, 15, 405)))(t)
    return kf((S9, cam((-4, 22, 12), 216, 12, 404)), (END, cam((-4, 22, 12), 226, 12, 416)))(t)

def lineup():
    """S9: a mouthpiece for every child, standing in a row beside the engine."""
    g = part("mouth").move(0, -57, -75).rotate(x=-90); g = g.move(0, 0, -g.bounds[0][2])
    for i, (c, x, y) in enumerate((("coral", -72, 2), ("yellow", -66, 30), ("sky", -60, 58), ("violet", -54, 86))): bc.place(bc.add(f"mouth {i}", g, bc.plastic(c)), (x, y, FLOOR + .2))

def fade():
    w = bc._new_mat("fade"); w[0].surface_render_method = "BLENDED"; bc._set(w[3], color=(0, 0, 0, 1), spec=0, emit=bc._hex("#CDDAE3"), emit_strength=1.0, alpha=0.0); bc.animate_input(w[0], "Alpha", lambda t: float(ss(t, END - .5, END - 1 / 30)))
    q = bc.add("fade", bc.Geo(np.array([(-9, -6, 0), (9, -6, 0), (9, 6, 0), (-9, 6, 0)], float), np.array([(0, 1, 2), (0, 2, 3)])), w[0], shadow=False); q.parent = bpy.context.scene.camera; q.location = (0, 0, -.1)

def build():
    bc.studio(center=(0, 15, 40), size=230, view_az=0, floor_z=FLOOR); bc.camera([(n / bc.FPS, view(n / bc.FPS)) for n in range(round(DURATION * bc.FPS) + 1)], ease="linear", lens=50)
    # the lamps follow the side the camera looks from
    from mathutils import Matrix, Vector
    lamps = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o.type == "LIGHT"]; bpy.context.view_layer.update(); lamps = [(o, o.matrix_world.copy()) for o, _ in lamps]; c = Vector((0, 15, 40)) * bc.SCALE
    def follow(t):
        q = 200 if t < S5 else 280 if t < S7 else 22 if t < S9 else 220; M = Matrix.Translation(c) @ Matrix.Rotation(rad(q), 4, "Z") @ Matrix.Translation(-c)
        for o, m in lamps: o.matrix_world = M @ m
    bc.on_frame(follow); follow(0)
    with during((0, S2), (S9, END)): engine("whole")
    with during((S2, S5)): engine("side", Track([(OPEN0, 24), (OPEN1, 0)]), (-1, 0, 0)); tint(); air()
    with during((S5, S7)): engine("front", 0, (0, -1, 0), shine=lambda t: .10 * float(ss(t, 63.2, 63.8)) * (1 - float(ss(t, 65.8, 66.6)))); tint_front()
    blows = lambda t: float(ss(t, 1.7, 2.6)) if t < S2 else 1.0
    with during((0, 13.6)): breath("breath", 0, 13.6, lambda t: blows(t) * (1 - .75 * float(ss(t, S2, 10.6))) * (1 - float(ss(t, 12.6, 13.4))))
    with during((S9, END)): breath("breath end", S9, END, lambda t: 1.0); exhaust("used end", S9, END, fast=True); lineup()
    with during((0, S2 + 2.4)): exhaust("used start", 0, S2 + 2.4, n=1600, fast=True)              # runs on until the slow dots arrive
    with during((S2, S5)): exhaust("used", S2 + 2, S5)
    forces()
    with during((S7, S8)): volumes()
    with during((S8, S9)): book()
    top = math.sqrt(VROD ** 2 - ECC ** 2)
    bc.anchor("piston_side", lambda t: (-1, -6, 85 + lift(t)[2])); bc.anchor("piston_front", lambda t: (11, -1, 86 + lift(t)[2])); bc.anchor("fresh", (-1, 48, 76.5)); bc.anchor("used", (9.5, 18, 126)); bc.anchor("slider_side", lambda t: (-1, 22.6, 87 + slide(t)[2])); bc.anchor("crank2", lambda t: (5 * math.cos(angle(t)), 30, 5 * math.sin(angle(t))))
    bc.anchor("crank1", lambda t: (-10 * math.sin(angle(t)), -7, 10 * math.cos(angle(t)))); bc.anchor("mouthpieces", (-78, 30, FLOOR + 27)); fade()
    for o in bpy.data.objects:                                               # thousands of small shadows would only cost time
        if o.type == "MESH" and "value" in o.data.attributes: o.visible_shadow = False
