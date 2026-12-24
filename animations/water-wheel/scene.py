"""Water wheel: can it run its own pump? 90 seconds, ten shots. What the film shows and why is in storyboard.md, how to build it is in README.md.
Needs the results of parts.py, water.py and surface.py (see README.md). The render holds no text."""
import math, os
import numpy as np
import bpy
import blender_common as bc
from blender_common import Track
import bench as B
import tools3d as T
from tools3d import Shot, when, ENERGY

ID = "water-wheel"
DURATION = 90.0
SAMPLES = 32
S = [0, 7.1, 13.5, 19.6, 28.4, 37.0, 44.7, 53.7, 71.3, 79.0, 90.0]                                      # start of every shot, end of the film
FR = [round(s * 30) for s in S]
P = lambda *a: bc.plastic(*a)
smooth = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0.0), 1.0))

def shot(t):
    f = round(t * 30); return max(i for i in range(10) if f >= FR[i])
def in_shots(*k): return lambda t: shot(t) + 1 in k                                                       # shots count from 1 as in the storyboard

# ---------------------------------------------------------------- clock of the bench: one frame is 1.92 degrees of the wheel and one frame of the water

STEP = B.WHEEL / 30
def tick(t):
    """Number of the wheel frame. S1 to S4 start at 0, S5 and S6 run through."""
    k = shot(t); return round(t * 30) - FR[4 if k == 5 else min(k, 4)]
def water_frame(t):
    """330 frames are calculated, 250 of them are 8 blade steps: the only jump lies in the cut before S6. Without the bench (S7 to S10) frame 0, a number outside the data would stop all other movements."""
    k = shot(t); return tick(t) if k < 5 else tick(t) - 250 if k == 5 else 0
def wheel_angle(t): return tick(t) * STEP
def pinion_angle(t): return -wheel_angle(t) * B.RATIO

def load():
    d = B.data_folder(); need = ["parts.npz", "water.npz", "skin_v.npy"]; miss = [n for n in need if not os.path.exists(os.path.join(d, n))]
    if miss: raise SystemExit(f"{miss} not found in {d}. Run parts.py, water.py and surface.py first (README.md), or set WATER_WHEEL_DATA.")
    p = np.load(os.path.join(d, "parts.npz")); parts = {n[:-2]: bc.Geo(p[n], p[n[:-2] + "_f"]) for n in p.files if n.endswith("_v")}; w = np.load(os.path.join(d, "water.npz")); return d, parts, {k: w[k] for k in w.files}


# ---------------------------------------------------------------- the bench

def half_pipe(i):
    """Blade i around the axle at the origin: the closed side goes ahead."""
    return T.ring_sector(B.BLADE_IN, B.BLADE_OUT, 0, 180, -B.HALF + .15, B.HALF - .15, 36, .25).move(0, B.BLADE_R, 0).rotate(x=60 * i)

def bench(d, parts, W):
    white = P("white"); teal = P("teal"); violet = P("violet"); graphite = P("graphite"); glass = bc.glass(); water = bc.water(); cw = bc.cut_face("white"); cv = bc.cut_face("violet"); cg = bc.glass()
    whole, half, gear = in_shots(1, 6), in_shots(2, 3, 4), in_shots(5)
    for n, m, c in (("basin", white, cw), ("tank", white, cw), ("nozzle", violet, cv), ("cap", violet, cv)):
        g = parts[n]; when(bc.add(n, g, m), whole)
        o = bc.add(n + " in section", bc.Geo(g.v, g.f), m); bc.cut(o, (-1, 0, 0), .25, c); when(o, half)
        if n == "basin": o = bc.add("basin at the gears", bc.Geo(g.v, g.f), m); bc.cut(o, (1, 0, 0), 20.2, c); when(o, gear)
    for x in (-38, 38):
        for y in (-38, 38): when(bc.add(f"post {x} {y}", bc.tube([(x, y, 50), (x, y, 175), (x, y, 300)], 10, 8.5, 48), glass), in_shots(1, 5, 6) if x < 0 else in_shots(1, 2, 3, 4, 6))
    hose = bc.tube([(0, -12, 28.7), (0, -12, 190), (0, -12, 353.1)], 5.5, 4, 48); when(bc.add("hose", hose, glass), in_shots(1, 5, 6)); when(bc.add("hose in section", bc.clip(hose, (-1, 0, 0), .1)[0], glass), half)
    col = bc.cylinder(3.9, 44, 352, (0, -12), 40); when(bc.add("water in the hose", col, water), in_shots(1, 5, 6)); when(bc.add("water in the hose, section", bc.clip(col, (-1, 0, 0), 0)[0], water), half)
    # pump with its outlet and the cable that leaves over the front edge
    when(bc.add("pump", T.rounded_box((-17, -36, 1.4), (17, 1, 29), 4) + bc.cylinder(7, 28, 43.7, (0, -12)) + bc.cylinder(9, 28, 32, (0, -12)), graphite), in_shots(1, 2, 3, 4, 5, 6))
    cable = bc.smooth_path([(10, -34, 20), (10, -43, 26), (10, -45.8, 60), (10, -45.8, 108), (10, -46.8, 117), (10, -50.5, 121.5), (10, -54.8, 119), (10, -57, 111), (10.5, -58.5, 90), (12, -62, 50), (16, -72, 12), (24, -100, 2.2), (40, -160, 2.2), (60, -260, 2.2), (80, -420, 2.2), (95, -700, 2.2)], 1.5)
    when(bc.add("pump cable", bc.tube(cable, 2.0), graphite), in_shots(1, 2, 3))
    # water at rest: basin with the calculated waves, tank with slow small ones
    xs, ys, wave = W["wave_x"], W["wave_y"], W["wave"]; h = xs >= -1e-6
    level = lambda t: B.BASIN_Z + 1.3 * np.tanh(wave[water_frame(t)] / 1.3)
    side = (-48.4, 48.4, -48.4, 168.4); g = xs < 20
    when(T.basin_block("basin water", xs, ys, 1.4, level, water, sides=side), in_shots(1, 6)); when(T.basin_block("basin water, section", xs[h], ys, 1.4, lambda t: level(t)[h], water, sides=side), half); when(T.basin_block("basin water at the gears", xs[g], ys, 1.4, lambda t: level(t)[g], water, sides=side), gear)
    tx, ty = np.linspace(-48.4, 48.4, 45), np.linspace(-48.4, 48.4, 45); X, Y = np.meshgrid(tx, ty, indexing="ij")
    def tank(t): r = np.hypot(X, Y - B.JET_Y); q = np.hypot(X, Y + 25); return B.TANK_Z - .7 * np.exp(-(r / 13) ** 2) + .25 * np.sin(X / 9 + 1.1 * t) * np.sin(Y / 11 - .8 * t) + .5 * np.exp(-q / 16) * np.sin(q / 3.2 - 5 * t)
    k = tx >= -1e-6; when(T.basin_block("tank water", tx, ty, 281.8, tank, water), in_shots(1, 6)); when(T.basin_block("tank water, section", tx[k], ty, 281.8, lambda t: tank(t)[k], water), half)
    # water from the cap into the tank and inside the nozzle
    fall = bc.tube(bc.smooth_path([(0, -12, 350), (0, -12.4, 356), (0, -18.4, 359.4), (0, -25, 355), (0, -25.5, 347), (0, -25.5, 340)], 1), 3.2, seg=24)
    when(bc.add("water in the cap", fall, water), whole); when(bc.add("water in the cap, section", bc.clip(fall, (-1, 0, 0), .05)[0], water), half)
    bore = bc.cylinder(3.9, B.NOZZLE_Z + .3, 282.2, (0, B.JET_Y), 40); when(bc.add("water in the nozzle", bore, water), whole); when(bc.add("water in the nozzle, section", bc.clip(bore, (-1, 0, 0), 0)[0], water), half)
    # everything that turns, built around the axle at the origin
    blade = bc.plastic("#E9ECEE", .5); lit = Track([(S[3] + 1.2, 0), (S[3] + 1.6, .22), (S[3] + 2.4, .22), (S[3] + 3.0, 0)]); bc.animate_input(blade, "Emission Color", "#FFFFFF"); bc.animate_input(blade, "Emission Strength", lit)
    axle = (0, *B.AXLE); turn = []; mv = lambda g: g.move(0, -B.AXLE[0], -B.AXLE[1]); wheel = in_shots(1, 2, 3, 4, 5, 6)
    turn.append(bc.add("shaft with the big gear", mv(parts["shaft"]), teal)); turn.append(bc.add("nut", mv(parts["nut"]), teal)); turn.append(bc.add("hub", mv(parts["hub"]), white)); turn.append(bc.add("rod", bc.cylinder(2, -56, 56).rotate(y=90), bc.metal()))
    turn += [bc.add(f"blade {i}", half_pipe(i), blade) for i in range(B.BLADES)]
    turn.append(bc.add("CD on the gear side", T.disc_x(7.5, B.CD_R, 12.5, 13.7), T.silver(center=axle)))
    for o in turn: when(o, wheel)
    a = bc.add("CD on the nut side", T.disc_x(7.5, B.CD_R, -13.7, -12.5), T.silver("CD left", center=axle)); when(a, in_shots(1, 5, 6)); rim = bc.petg("#DDEBF2", .07, .85); b = bc.add("CD on the nut side, clear", T.disc_x(7.5, B.CD_R, -13.7, -12.5), rim); when(b, half); turn += [a, b]
    bc.animate_input(rim, "Emission Color", "#FFFFFF"); bc.animate_input(rim, "Emission Strength", Track([(S[3] + .4, 0), (S[3] + .8, .5), (S[3] + 1.2, .5), (S[3] + 1.8, 0)]))
    for o in turn: bc.place(o, axle, lambda t: (wheel_angle(t), 0, 0))
    pin = bc.add("small gear", parts["pinion"].move(0, -B.MOTOR[0], -B.MOTOR[1]), violet); bc.place(pin, (0, *B.MOTOR), lambda t: (pinion_angle(t), 0, 0)); when(pin, wheel)
    T.frames_mesh("falling water", d, water_frame, T.wet(bc.water(color="#3FA6F0", inner=.55, edge=.92, emit=.08))); when(bpy.data.objects["falling water"], wheel)
    return dict(parts=parts, turn=turn, graphite=graphite, violet=violet, white=white, water=water, glass=glass)

# way of an energy bead: pump, hose, cap, down into the tank
LIFT = bc.smooth_path([(-1.5, -14, 24), (-1.5, -12, 40), (-1.5, -12, 60), (-1.5, -12, 200), (-1.5, -12, 348), (-1.5, -13, 355), (-1.5, -18.4, 358.6), (-1.5, -24.5, 354), (-1.5, -25.5, 345), (-2.4, -28, 332)], 1)
LIFT_S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(LIFT, axis=0), axis=1))]

def lifted(gap=.62, speed=46.0, seed=4):
    """Beads that ride up in the hose at the speed of the water and spread out in the tank. Returns pos(t), radius(t), n and the path length of bead k."""
    rng = np.random.default_rng(seed); L = LIFT_S[-1]; n = 24; first = -14; spots = []
    for tries in range(20000):                                      # places at the cut face of the tank water, beside the tube of the hose, not too close together
        p = np.array((rng.uniform(-3.2, -1.6), rng.uniform(-44, 28), rng.uniform(288, 338)))
        if abs(p[1] + 13) > 11 and all(np.linalg.norm(p - q) > 7.5 for q in spots): spots.append(p)
        if len(spots) == n: break
    n = len(spots)
    spots = np.array(spots); start = S[1] + (np.arange(n) + first) * gap
    def pos(t):
        s = (t - start) * speed; out = np.full((n, 3), np.nan); m = s > 0; q = np.minimum(s[m], L); out[m] = np.stack([np.interp(q, LIFT_S, LIFT[:, k]) for k in range(3)], 1)
        for i in np.flatnonzero(s > L): u = 1 - math.exp(-(s[i] - L) / speed / .9); w = t * .7 + i; out[i] = out[i] * (1 - u) + (spots[i] + (.6 * math.sin(w), 1.2 * math.sin(1.3 * w), 1.0 * math.sin(.9 * w + 1))) * u
        return out
    return pos, lambda t: 2.2 * np.clip((t - start) / .25, 0, 1), n, start

def fall_z(tau): return B.NOZZLE_Z - B.JET_V0 * tau - B.G / 2 * tau * tau                                  # tau in real seconds

class Riders:
    """Energy beads that fall with the jet, are stopped by a blade and ride with the wheel towards the shaft."""
    def __init__(self, W, k, births, x=0.0):
        self.x, self.births, self.t0 = x, births, S[k]; self.hit = []
        for b in births:
            found = None
            for f in range(FR[k] - 90, FR[k + 1] + 1):
                t = f / 30; z = fall_z((t - b) / B.SLOW) if t >= b else 999
                if z > 145: continue
                for i in range(B.BLADES):
                    th = math.radians(60 * i + (f - FR[k]) * STEP); y, zz = B.JET_Y - B.AXLE[0], z - B.AXLE[1]; u, v = y * math.cos(th) + zz * math.sin(th) - B.BLADE_R, -y * math.sin(th) + zz * math.cos(th)
                    if v > 0 and math.hypot(u, v) > B.BLADE_IN - 2.6 and math.hypot(u, v) < B.BLADE_OUT: found = (t, i, u, v); break
                if found or z < 34: break
            self.hit.append(found)
    def pos(self, t):
        out = np.full((len(self.births), 3), np.nan)
        for n, (b, h) in enumerate(zip(self.births, self.hit)):
            if t < b: continue
            if h is None or t < h[0]:
                z = fall_z((t - b) / B.SLOW)
                if z > 33: out[n] = (self.x, B.JET_Y, z)
                continue
            t1, i, u, v = h; q = t - t1; keys = Track([(0, (u, v)), (.5, (0, 2.5)), (.9, (-3, -3.0)), (2.6, (-35.5, -1.0))], "flow"); u, v = keys(q)
            th = math.radians(60 * i + (tick(t)) * STEP); r = B.BLADE_R + u; out[n] = (self.x, B.AXLE[0] + r * math.cos(th) - v * math.sin(th), B.AXLE[1] + r * math.sin(th) + v * math.cos(th))
        return out
    def radius(self, t): return np.array([2.2 * smooth((t - b) / .2) * (1 - smooth((t - h[0] - 2.5) / .5) if h else 1) for b, h in zip(self.births, self.hit)])

def jet_there(W):
    """there[frame, z]: is the jet undisturbed at this height?"""
    n = len(W["start"]) - 1; out = np.zeros((n, 300), bool)
    for i in range(n): s = slice(W["start"][i], W["start"][i + 1]); z = W["pos"][s][W["state"][s] == 0, 2]; c = np.histogram(z, np.arange(301))[0]; out[i] = c > 25
    out[:, 163:] = True; return out

# ---------------------------------------------------------------- shots 1 to 4

def s1(M):
    with Shot(S[0], S[1]):
        bc.studio(center=(0, 60, 150), size=430, view_az=140, floor_z=-.2)
        flow_up(S[0], S[1]); meter(M, on=0); wires(M)
        pulse = lambda t: 1 + .35 * max(0, math.sin(2 * math.pi * (t - 4.9) / 1.0)) ** 2 * (4.9 <= t <= 6.9)
        T.dashes("question", [(60, 123, 136), (62, 120, 165), (48, 92, 214), (24, 50, 232), (-4, 8, 212), (-14, -6, 170), (-15, -9, 120), (-12, -14, 50)], bc.glow(ENERGY, .9), Track([(3.5, 0), (4.9, 1)]), 2.2, 11, 8, pulse)

def flow_up(a, b, n=26, x=0.0):
    p, r = bc.flow_points([(x, -12, 46), (x, -12, 200), (x, -12, 350)], n, round((b - a) * 30) + 1, speed=46, spread=2.7, radius=.5, seed=8, fade=10); return bc.animated_points(f"bubbles {a}", p, r, value=0, colors=("#CFEAFB", "#CFEAFB"), streak=0, start=a, detail=2)

def s2(M):
    pos, rad, n, start = lifted()
    with Shot(S[1], S[2]):
        bc.studio(center=(0, 60, 150), size=430, view_az=200, floor_z=-.2); flow_up(S[1], S[2], x=-.6); T.beads("lifted energy", pos, n, rad)
    k = int(np.argmin(abs((10.2 - start) * 46 - 118))); bc.anchor("bead_hose", lambda t: np.nan_to_num(pos(t)[k], nan=30.0))
    bc.anchor("pump_side", (-17, -30, 22)); bc.anchor("tank_water", (0, 26, 318))

def s3(M, W):
    there = jet_there(W); births = [S[2] + .5 * k for k in range(-6, 13)]; look = Track([(S[2], 0), (S[2] + .4, 1)])
    ride = Riders(W, 2, [S[2] - 1.15, S[2] + .85, S[2] + 2.85, S[2] + 4.85], x=-2.6)
    with Shot(S[2], S[3]):
        bc.studio(center=(0, 50, 200), size=300, view_az=188, floor_z=-.2); mat = bc.glow("#FFFFFF", .9); g = T.torus(1.0, .16)
        for i, b in enumerate(births):
            o = bc.add(f"ring {i}", g, mat, shadow=False); z = lambda t, b=b: fall_z((t - b) / B.SLOW) if t >= b else 999.0
            def size(t, z=z): q = z(t); ok = 33 < q <= B.NOZZLE_Z and there[water_frame(t), int(q)]; return (B.jet_radius(q) + .1) * smooth((B.NOZZLE_Z - q) / 3) if ok else 0.0
            bc.place(o, lambda t, z=z: (0, B.JET_Y, min(z(t), 280)), scale=size)
        T.beads("falling energy", ride.pos, len(ride.births), ride.radius); flow_up(S[2], S[3], x=-.6)
    bc.anchor("jet_nozzle", (0, B.JET_Y + 2.6, 262)); bc.anchor("jet_wheel", (0, B.JET_Y + 1.8, 150))

def push_series(W):
    """Push of the water on each blade in mN (torque / lever of the jet), smoothed over 0.4 s of film, and the place where it acts."""
    f = np.maximum(W["moment"] / 46.0 * 1000, 0); k = np.hanning(15)[1:-1]; k /= k.sum(); g = np.stack([np.convolve(np.pad(f[:, b], 6, mode="edge"), k, "valid") for b in range(B.BLADES)], 1); return g

def s4(M, W):
    F = push_series(W); on = lambda t: float(t >= 24.55); ride = Riders(W, 3, [S[3] - 1.0, S[3] + .9, S[3] + 2.8, S[3] + 4.7, S[3] + 6.6], x=-4)
    with Shot(S[3], S[4]):
        bc.studio(center=(0, 70, 95), size=230, view_az=184, floor_z=-.2); T.beads("energy on the wheel", ride.pos, len(ride.births), ride.radius)
        def base(b):
            def f(t): th = math.radians(60 * b + wheel_angle(t)); c = np.array((B.AXLE[0] + B.BLADE_R * math.cos(th), B.AXLE[1] + B.BLADE_R * math.sin(th))); return (-19.0, B.JET_Y * .6 + c[0] * .4, c[1] - 9.2)
            return f
        G = 0.62 * F * np.clip((F - 6) / 9, 0, 1); size = lambda b, t: G[min(tick(t), len(G) - 1), b] * on(t)
        for b in range(B.BLADES): bc.arrow(f"push {b}", base(b), lambda t, b=b: (0, 0, -size(b, t)), width=5.5)
    def middle(t): b = int(np.argmax(F[min(tick(t), len(F) - 1)])); return np.add(base(b)(t), (0, 0, -.5 * max(size(b, t), 9)))          # a point inside the arrow, between two arrows it glides to the next one
    q = np.arange(-3, 4); bc.anchor("arrow_push_mid", lambda t: np.mean([middle(min(max(t + i / 30, 24.62), S[4] - 1 / 30)) for i in q], 0))
    bc.anchor("cd_face", (12.4, B.AXLE[0] + 4, B.AXLE[1] + 34)); f0 = tick(21.0) * STEP; b = min(range(B.BLADES), key=lambda i: abs((60 * i + f0 + 100 + 180) % 360 - 180))   # the blade that is at the bottom at 21.0: it goes up on the free side of the wheel
    bc.anchor("blade_far", lambda t: (-12.5, B.AXLE[0] + 59 * math.cos(math.radians(60 * b + wheel_angle(t))), B.AXLE[1] + 59 * math.sin(math.radians(60 * b + wheel_angle(t)))))


# ---------------------------------------------------------------- motor, meter, wires

METER = (150, 215, 36)
def meter(M, on=0.0, glowing=True):
    """A plain multimeter without any sign. on: brightness of the display, constant or animated."""
    g = lambda x: x.rotate(x=-20).move(*METER); bc.add("multimeter", g(T.rounded_box((-37.5, -70, -17.5), (37.5, 70, 17.5), 7)), M["graphite"]); bc.add("frame of the display", g(T.rounded_box((-32, -64, 14), (32, -24, 18.6), 2)), P("#2B343E"))
    d, N, L, p = bc._new_mat("display"); bc._set(p, color=bc._hex("#8FA79B"), rough=.35, emit=bc._hex("#CFF7DE")); bc.animate_input(d, "Emission Strength", on if callable(on) else (lambda t: on)); bc.add("display", g(T.rounded_box((-28, -60, 17), (28, -28, 19.2), .8)), d)
    bc.add("dial", g(bc.cylinder(17, 17, 20, (0, 8), 64, 1) + T.rounded_box((-3.4, -6, 18), (3.4, 22, 26), 2)), P("#5E6B78")); bc.add("sockets", g(bc.cylinder(5.5, 17, 19.5, (-16, 50)) + bc.cylinder(5.5, 17, 19.5, (16, 50))), P("#2B343E"))

WIRE = [[(59.5, 119, 99), (66, 118, 97), (80, 116, 80), (100, 121, 40), (122, 131, 34), (138, 141, 52), (140, 151, 59.5)], [(59.5, 127, 99), (67, 127.5, 98), (86, 126, 84), (112, 128, 52), (138, 132, 38), (156, 140, 51), (160, 151, 59.5)]]
def wires(M):
    for i, w in enumerate(WIRE): bc.add(f"wire {i}", bc.tube(bc.smooth_path(w, 1), 1.25, seg=16), P("teal") if i == 0 else P("#2B343E"))

def motor_outside(M, parts, d):
    m = P("graphite", .35); can = bc.cylinder(12.2, 46.4, 58.7, seg=96, bevel=.8) + bc.cylinder(4, 58.6, 60.2) + bc.cylinder(3.2, 45.6, 46.6); g = can.rotate(y=90).move(0, *B.MOTOR); a = bc.add("motor", g, m); b = bc.add("motor shaft", bc.cylinder(1, 39.4, 47).rotate(y=90).move(0, *B.MOTOR), bc.metal()); c = bc.add("motor mount", parts["mount"], bc.petg()); return a, b, c, m


def along(path, step=1.0):
    """Function s (mm from the start) -> point on a smooth path, and its length."""
    p = bc.smooth_path(path, step); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return (lambda q: np.array([np.interp(q, s, p[:, k]) for k in range(3)])), s[-1]

def on_spoke(k):
    """Start of an energy bead, so that it moves along a spoke of the big gear and not through the gaps: spoke k points to the small gear when the bead gets there."""
    return S[4] + k * 60 / B.WHEEL - 2.3

def on_gears(births, x=(47.2, 48.2)):
    """Energy beads that ride on the big gear from the shaft to the teeth, change to the small gear where the teeth meet and go to its shaft. Returns pos(t), radius(t) and the time when
    each bead reaches the motor shaft."""
    T1, T2 = 2.3, .8; births = np.array(births)
    def pos(t):
        out = np.full((len(births), 3), np.nan)
        for i, b in enumerate(births):
            q = t - b
            if 0 <= q < T1: a, r = math.radians(-B.WHEEL * (T1 - q)), 11 + (31.0 - 11) * smooth(q / T1); out[i] = (x[0], B.AXLE[0] + r * math.cos(a), B.AXLE[1] + r * math.sin(a))
            elif T1 <= q < T1 + T2: u = (q - T1) / T2; a, r = math.radians(180 - B.WHEEL * B.RATIO * (q - T1)), 8.0 * (1 - smooth(u)); out[i] = (x[0] + (x[1] - x[0]) * u, B.MOTOR[0] + r * math.cos(a), B.MOTOR[1] + r * math.sin(a))
        return out
    return pos, lambda t: 2.2 * np.array([smooth((t - b) / .3) * (1 - smooth((t - b - T1 - T2 + .2) / .2)) for b in births]), births + T1 + T2

# ---------------------------------------------------------------- shot 5: gears

def s5(M):
    ax, mo = (0, *B.AXLE), (0, *B.MOTOR)
    with Shot(S[4], S[5]):
        bc.studio(center=(41, 95, 95), size=170, view_az=22, floor_z=-.2); dot = bc.glow("#FFFFFF", .75); y, z = B.AXLE
        a = bc.add("dot on the big gear", bc.cylinder(1.35, 44.45, 44.9, bevel=.1).rotate(y=90).move(0, 29.7, 0), dot, shadow=False); bc.place(a, ax, lambda t: (wheel_angle(t), 0, 0)); q = math.radians(165)
        b = bc.add("dot on the small gear", bc.cylinder(1.0, 45.45, 45.9, bevel=.1).rotate(y=90).move(0, 7.35 * math.cos(q), 7.35 * math.sin(q)), dot, shadow=False); bc.place(b, mo, lambda t: (pinion_angle(t), 0, 0))
        # one tick for each full turn of the small gear on an arc beside it
        tick_mat = P("#22303C"); bc.add("arc", T.ring_sector(13.2, 13.7, -44, 44, 45.4, 45.8, 40).move(*mo), tick_mat, shadow=False)
        for i in range(4):
            w = -33 + 22 * i; g = T.rounded_box((45.2, 12.2, -1.0), (46.6, 18.6, 1.0), .5).rotate(x=w); c = (46, 15 * math.cos(math.radians(w)), 15 * math.sin(math.radians(w))); t0 = S[4] + (i + 1) * 360 / (B.WHEEL * B.RATIO)
            bc.place(bc.add(f"tick {i}", g.move(*[-v for v in c]), tick_mat, shadow=False), (46, mo[1] + c[1], mo[2] + c[2]), scale=lambda t, t0=t0: max(smooth((t - t0) / .18) * (1 + .5 * math.exp(-((t - t0 - .2) / .15) ** 2)), 1e-3))
        pos, rad, _ = on_gears([on_spoke(k) for k in (0, 2, 4, 6, 8)], x=(46.6, 47.8)); T.beads("energy on the gears", pos, 5, rad)
    bc.anchor("gear_big", (44.5, 84 + 30.4 * math.cos(math.radians(128)), 102 + 30.4 * math.sin(math.radians(128)))); bc.anchor("gear_small", (45.5, 123 + 6.4 * math.cos(math.radians(75)), 102 + 6.4 * math.sin(math.radians(75))))

# ---------------------------------------------------------------- shot 6: a motor in reverse

def s6(M, parts):
    slide = lambda t: (45 * (1 - smooth((t - S[5]) / .95)), 0, 0)
    with Shot(S[5], S[6]):
        bc.studio(center=(70, 135, 90), size=260, view_az=72, floor_z=-.2); on = Track([(40.85, 0), (41.15, .85)])
        for o in motor_outside(M, parts, None)[:3]: bc.place(o, slide)
        meter(M, on=on); flow_up(S[5], S[6]); ways = []
        for i, w in enumerate(WIRE): f, L = grow_tube(f"wire {i}", w, 1.25, P("teal") if i == 0 else P("#2B343E"), lambda t: smooth((t - 38.0) / 1.5)); ways.append((f, L))
        births = [on_spoke(k) for k in (9, 11, 13, 15)]; pos, rad, arrive = on_gears(births, x=(47.4, 48.4)); T.beads("energy on the gears 2", pos, 4, rad)
        out = [a + .45 for a in arrive]; n = 2 * len(out)
        def wpos(t):
            r = np.full((n, 3), np.nan)
            for i, b in enumerate(out):
                for j in (0, 1):
                    q = (t - b - .25 * j) * 62
                    if 0 <= q <= ways[j][1]: r[2 * i + j] = ways[j][0](q)
            return r
        T.beads("energy in the wires", wpos, n, 2.2)
    bc.anchor("motor_body", (58.9, 123, 109)); bc.anchor("meter_display", (150, 179.3, 67.6))

def grow_tube(name, path, r, mat, grow, seg=16):
    """Tube that grows along its path. Returns the path function and its length."""
    p = bc.smooth_path(path, 1.0); g = bc.tube(p, r, seg=seg); n = len(p); V = g.v.copy(); c = np.vstack([np.repeat(p, seg, 0), p[:1], p[-1:]]); k = np.r_[np.repeat(np.arange(n), seg), 0, n - 1]; off = V - c
    def verts(t): q = min(bc.at(grow, t), 1) * (n - 1); i = np.minimum(k, q); m = np.stack([np.interp(i, np.arange(n), p[:, a]) for a in range(3)], 1); return m + off * (1.0 if q > .5 else 0.0)
    bc.animated_mesh(name, verts, g.f, mat); return along(path)

# ---------------------------------------------------------------- shot 7: inside the motor

def s7(M):
    x0, y0, z0 = 0, *B.MOTOR; mo = (x0, y0, z0); SPIN = B.WHEEL * B.RATIO * B.SLOW / 100                     # 100 times slower: 60 degrees per second
    ang = lambda t: 90 - SPIN * (t - S[6]) + 20                                                              # direction of the first pole, from +y to +z
    with Shot(S[6], S[7]):
        bc.studio(center=(52, 123, 102), size=62, view_az=36, floor_z=None); case = P("graphite", .35)
        shell = T.ring_sector(11.3, 12.3, 80, 350, 46.4, 58.4, 90, .15) + T.disc_x(1.6, 12.2, 46.0, 46.9); wall, first = bc.corner_cut(T.disc_x(1.6, 12.2, 46.0, 46.9), (0, 1, 0), 99, (0, 0, 1), 99)
        o = bc.add("case", T.ring_sector(11.3, 12.3, 82, 352, 46.4, 58.4, 90, .15).move(*mo), case); bc.add("front of the case", T.disc_x(1.6, 12.2, 45.8, 46.9).move(*mo), case)
        bc.add("upper magnet", T.ring_sector(8.7, 11.2, 28, 152, 47.6, 57.4, 60, .35).move(*mo), P("violet")); bc.add("lower magnet", T.ring_sector(8.7, 11.2, 208, 332, 47.6, 57.4, 60, .35).move(*mo), P("#B9AEE8"))
        turn = [bc.add("motor shaft", bc.cylinder(1, 38, 63).rotate(y=90), bc.metal())]; iron = P("#C3CBD2", .35); copper = bc.brass
        for k in range(3):
            pole = T.rounded_box((48.4, 0, -1.25), (56.4, 6.8, 1.25), .25) + T.ring_sector(6.3, 8.05, -47, 47, 48.2, 56.6, 30, .2); turn.append(bc.add(f"pole {k}", pole.rotate(x=-120 * k), iron))
            m, N, L, p = bc._new_mat(f"coil {k}"); bc._set(p, color=bc._hex("#B4703A"), metal=.25, rough=.35, emit=bc._hex(ENERGY)); bc.animate_input(m, "Emission Strength", lambda t, k=k: 0.45 * abs(math.sin(math.radians(ang(t) - 120 * k - 90))) ** 1.3)
            bc.animate_input(m, "Base Color", lambda t, k=k: tuple(np.array(bc._hex("#8E5226")) + (np.array(bc._hex("#F2B93A")) - np.array(bc._hex("#8E5226"))) * abs(math.sin(math.radians(ang(t) - 120 * k - 90)))))
            coil = None
            for j in range(6):
                h = 2.55 + .62 * j; e = .55 * min(j, 2) + .1; x1, x2, w = 47.9 - .1, 56.9 + .1, 1.75 + e; c = [(x1 + 1, h, -w), (x2 - 1, h, -w), (x2, h, -w + 1), (x2, h, w - 1), (x2 - 1, h, w), (x1 + 1, h, w), (x1, h, w - 1), (x1, h, -w + 1), (x1 + 1, h, -w), (x1 + 2, h, -w)]
                g = bc.tube(bc.smooth_path(c, .35), .36, seg=10); coil = g if coil is None else coil + g
            turn.append(bc.add(f"coil {k}", coil.rotate(x=-120 * k), m)); turn.append(bc.add(f"commutator {k}", T.ring_sector(1.1, 2.1, -52, 52, 59.2, 62.0, 24, .15).rotate(x=-120 * k + 60), P("#D9A441", .3)))
        for o in turn: bc.place(o, mo, lambda t: (ang(t), 0, 0))
        # brushes touch the commutator from both sides, their wires lead away
        br = P("#59636E"); ways = []
        for i, s in enumerate((1, -1)):
            bc.add(f"brush {i}", T.rounded_box((59.8, 2.15, -.8), (61.4, 5.2, .8), .25).rotate(x=0 if s > 0 else 180).move(*mo), br); w = [(60.6, y0 + s * 4.9, z0), (60.6, y0 + s * 12, z0 - .6), (61, y0 + s * 19, z0 - 5), (62, y0 + s * 27, z0 - 14), (63, y0 + s * 33, z0 - 27), (64, y0 + s * 36, z0 - 44)]
            bc.add(f"wire of brush {i}", bc.tube(bc.smooth_path(w, .5), .75, seg=16), P("teal") if s < 0 else P("#2B343E")); ways.append(along(w, .5))
        n = 5; sp = 9.0
        def out(t):
            r = np.full((2 * n, 3), np.nan)
            for j, (f, L) in enumerate(ways):
                for i in range(n): q = ((t - S[6]) * sp + (i + .5 * j) * L / n) % L; r[j * n + i] = f(q)
            return r
        def size(t): return np.array([1.15 * min(1, ((t - S[6]) * sp + (i + .5 * j) * ways[j][1] / n) % ways[j][1] / 1.5) for j in (0, 1) for i in range(n)])
        T.beads("energy from the motor", out, 2 * n, size)
        # lines of the magnetic field: from one magnet to the other, they stand still
        fl = bc.glow("#CFC6F5", .55)
        for y in (-6.6, -4.4, -2.2, 0, 2.2, 4.4, 6.6): zz = math.sqrt(8.7 ** 2 - y * y); bc.add(f"field line {y}", bc.tube(bc.smooth_path([(57.7, y, -zz), (57.7, y * .93, -zz * .5), (57.7, y * .9, 0), (57.7, y * .93, zz * .5), (57.7, y, zz)], .5), .13, seg=10).move(*mo), fl, shadow=False)
    c = lambda t: ang(t)
    bc.anchor("motor_magnet", (57.5, y0 + 10 * math.cos(math.radians(118)), z0 + 10 * math.sin(math.radians(118)))); bc.anchor("motor_coil", lambda t: (57.2, y0 + 4.4 * math.cos(math.radians(c(t) - 240)), z0 + 4.4 * math.sin(math.radians(c(t) - 240))))


# ---------------------------------------------------------------- shot 8: the honest account

FLOOR = -56.0
STATION = dict(battery=-280, tank=-140, jet=0, wheel=140, motor=280)

def account():
    """The 1000 beads. Every bead has a list of legs; 958, 18, 17 and 5 of them turn into heat at the pump, the nozzle, the wheel and the motor, 2 come through. Returns functions of time."""
    rng = np.random.default_rng(12); g = np.arange(10); I, J, K = [a.ravel() for a in np.meshgrid(g, g, g, indexing="ij")]
    block = np.stack([-280 + (I - 4.5) * 6.5, (J - 4.5) * 6.5, -12.8 + 6.5 * K], 1)
    tank = np.array([(-140 + (a - 3) * 7.2, -18.6, 21 + 6.9 * b) for b in range(6) for a in range(7)]); jet = np.array([((a - 1) * 6.4, -10.5, -49 + 6.6 * b) for b in range(8) for a in range(3)])
    wheel = np.array([(140, -31, -14)] + [(140 + 31 * math.cos(math.radians(60 * k + 30)), -14, -14 + 31 * math.sin(math.radians(60 * k + 30))) for k in range(6)], float); motor = np.array([(274, 0, 9.5), (286, 0, 9.5)], float)
    # who goes how far
    order = rng.permutation(1000); near = np.argsort(-K + rng.random(1000) * 2.5); far = np.sort(rng.choice(420, 42, replace=False)); useful = near[far]; heat1 = np.setdiff1d(np.arange(1000), useful)
    rank = np.empty(1000); rank[near] = np.arange(1000) / 1000; t0 = 54.0 + .60 * rank
    PUMP = np.array((-206, 0, -36.0)); top = lambda a: a + (0, 0, 14)
    def curve(pts): f, L = along(pts, 1.0); return lambda u: f(u * L)
    lift = curve([(-206, 0, -36), (-206, 0, 10), (-206, 0, 66), (-198, 0, 78), (-184, 0, 80), (-168, -8, 77), (-160, -18.8, 64)]); pipe = curve([(-116, -18.6, 22), (-106, -8, 21), (-94, -1, 20), (-60, 0, 20), (-16, 0, 20), (-3, 0, 17), (0, 0, 8), (0, 0, 2)])
    legs = {}                                                       # bead -> [(start, end, function of 0..1)]
    ease = lambda u: u * u * (3 - 2 * u); lerp = lambda a, b: (lambda u: a + (b - a) * ease(u))
    arc = lambda a, b, h: (lambda u: a + (b - a) * ease(u) + np.array((0, 0, 4 * h * u * (1 - u))))
    ends = {}
    for k in range(1000):
        spread = rng.normal(size=3) * (3, 3, 2); legs[k] = [(t0[k], t0[k] + .42, arc(block[k], PUMP + spread, 22))]; ends[k] = t0[k] + .42
    path2 = rng.permutation(42); n2 = [useful[q] for q in path2]    # places in the tank are filled from below
    for q, k in enumerate(useful):
        a = legs[k][0][2](1.0); goal = tank[q]; s = ends[k]; e = 55.02 + .43 * q / 41; legs[k] += [(s, e - .28 + .0, lambda u, a=a: lift(ease(u)) + (a - lift(0)) * (1 - u) ** 4), (e - .28, e, lerp(lift(1.0), goal))]; ends[k] = e
    def second(sel, places, start, stop, via, bend):
        for q, k in enumerate(sel):
            pass
    keep = list(rng.permutation(42)); go3 = keep[:24]; lost2 = keep[24:]
    for q, j in enumerate(keep):
        k = useful[j]; s = 55.70 + .30 * q / 41; e = s + .42; jitter = rng.normal(size=3) * (0, 1.2, 1.2); legs[k] += [(s, s + .12, lerp(tank[j], np.array((-116, -18.6, 22.)))), (s + .12, e, lambda u, jt=jitter: pipe(u) + jt * math.sin(math.pi * u))]; ends[k] = e
        if j in go3: g3 = go3.index(j); legs[k].append((e, e + .10 + .012 * (23 - g3) , lerp(np.array((0, 0, 2.)), jet[g3]))); ends[k] = legs[k][-1][1]
    keep3 = list(rng.permutation(24)); go4 = keep3[:7]
    for q, j in enumerate(keep3):
        k = useful[go3[j]]; s = 56.85 + .26 * q / 23; goal = wheel[go4.index(j)] if j in go4 else np.array((103, -10, 6.)) + rng.normal(size=3) * (3, 3, 4); e = s + .55; legs[k].append((s, e, arc(jet[j], goal, 26))); ends[k] = e
    keep4 = list(rng.permutation(7)); go5 = keep4[:2]
    for q, j in enumerate(keep4):
        k = useful[go3[go4[j]]]; s = 57.9 + .06 * q; goal = motor[go5.index(j)] if j in go5 else np.array((256, -6, 6.)) + rng.normal(size=3) * (3, 3, 3); e = s + .22 + .05 * q; e = min(e, 58.48); legs[k].append((s, e, arc(wheel[j], goal, 30))); ends[k] = e
    last = [useful[go3[go4[j]]] for j in go5]; heat = np.ones(1000, bool); heat[last] = False
    back = curve([(280, 0, 9.5), (262, -30, 60), (190, -48, 114), (70, -50, 138), (-80, -50, 138), (-200, -48, 114), (-262, -38, 82), (-280, -29, 58)]); final = np.array([(-280 - .5 * 6.5, -4.5 * 6.5, -12.8), (-280 + 2.5 * 6.5, -4.5 * 6.5, -12.8)])
    for q, k in enumerate(last):
        s = 65.75 + .28 * q; legs[k] += [(s, s + 1.45, lambda u, m=motor[q]: back(ease(u)) + (m - back(0)) * (1 - u) ** 3), (s + 1.45, s + 1.75, lambda u, f=final[q]: back(1.0) + (f - back(1.0)) * np.array((u, u, u * u)))]
    drift = rng.normal(size=(1000, 3)) * (13, 9, 0); up = rng.uniform(75, 135, 1000); life = rng.uniform(1.3, 1.95, 1000); T_end = np.array([ends[k] for k in range(1000)]); swing = rng.uniform(0, 6.28, 1000)
    few = np.ones(1000, bool); few[heat1] = False; up[few] = rng.uniform(62, 90, few.sum()); drift[few] = drift[few] * (.7, .8, 0)
    P_end = np.array([legs[k][-1][2](1.0) if heat[k] else legs[k][0][2](0.0) for k in range(1000)])
    def pos(t):
        out = np.empty((1000, 3))
        for k in range(1000):
            if heat[k] and t >= T_end[k]:
                u = (t - T_end[k]) / life[k]
                if u >= 1: out[k] = np.nan; continue
                w = 1 - (1 - u) ** 1.6; out[k] = P_end[k] + (drift[k, 0] * w + 2.5 * math.sin(swing[k] + 4 * u), drift[k, 1] * w, up[k] * w); continue
            L = legs[k]
            if t <= L[0][0]: out[k] = block[k]; continue
            for a, b, f in reversed(L):
                if t >= a: out[k] = f(min((t - a) / (b - a), 1.0)); break
        return out
    def radius(t): u = np.clip((t - T_end) / life, 0, 1) * heat; r = 3.0 * (1 - u ** 1.7); r[last] = 3.0 + 1.0 * smooth((t - 58.5) / .3); return r
    def value(t): return np.where(heat, np.clip((t - T_end + .10) / .16, 0, 1), 0.0)
    leave = lambda who, n: np.array([legs[k][n][0] for k in who])
    ghosts = [(tank, np.array([legs[useful[j]][3][0] for j in range(42)])), (jet, np.array([legs[useful[go3[j]]][-1][0] if j not in go4 else [l for l in legs[useful[go3[j]]] if l[0] > 56.8][0][0] for j in range(24)])), (wheel, np.array([[l for l in legs[useful[go3[go4[j]]]] if l[0] > 57.85][0][0] for j in range(7)]))]
    count = lambda t: (int((heat & (t >= T_end)).sum()), int((~(heat & (t >= T_end))).sum())); return pos, radius, value, block, ghosts, back, count

def s8(M):
    pos, radius, value, block, ghosts, back, count = account(); F = FLOOR; tray = P("white")
    for t, a in ((53.7, 1000), (55.6, 42), (56.7, 24), (57.8, 7), (58.6, 2), (70, 2)):
        if count(t)[1] != a: raise RuntimeError(f"S8: {count(t)[1]} beads at {t} s, expected {a}")
    with Shot(S[7], S[8]):
        bc.studio(center=(0, 0, 10), size=430, view_az=-90, floor_z=F - .2); g = M["graphite"]; water = bc.water(inner=.24); light = bc.water(inner=.12, tint="#D3EBFA", emit=.05)
        T.beads("the 1000 beads", pos, 1000, radius, value)
        # battery with the places of the 1000 beads
        cell = bc.lathe([(0, -49), (17, -49), (19, -47), (19, 44), (17, 46), (7, 46), (7, 50), (6, 51), (0, 51)], 72).rotate(y=90).move(-281, 0, F + 19); bc.add("battery", cell, g); bc.add("band of the battery", bc.cylinder(19.25, 22, 40, bevel=.2).rotate(y=90).move(-281, 0, F + 19), P("yellow")); bc.add("pole of the battery", bc.cylinder(7.2, 46, 52).rotate(y=90).move(-281, 0, F + 19), bc.metal())
        bc.add("tray", T.rounded_box((-314, -34, F + 38.2), (-246, 34, F + 40), .7), tray); lo, hi = block.min(0) - 3.6, block.max(0) + 3.6; e = None
        for a in range(3):
            for p in (0, 1):
                for q in (0, 1): c = np.array((lo, hi)); u, v = (a + 1) % 3, (a + 2) % 3; A = np.zeros(3); A[a], A[u], A[v] = lo[a], c[p][u], c[q][v]; Z = A.copy(); Z[a] = hi[a]; k = bc.tube([A, (A + Z) / 2, Z], .42, seg=10); e = k if e is None else e + k
        bc.add("outline of the block", e, P("#7C8A97"), shadow=False); bc.animated_points("places", block[None], .62, 0, colors=("#93A1AD", "#93A1AD"), detail=1, emit=.1)
        for i, (p, t0) in enumerate(ghosts): T.beads(f"ghosts {i}", p, len(p), lambda t, t0=t0: 2.75 * np.clip((t - t0) / .12, 0, 1), colors=("#AEB8C1", "#AEB8C1"), emit=.05)
        # pump, hose, tank on posts
        bc.add("pump 8", T.rounded_box((-220, -14, F), (-192, 14, F + 27), 4) + bc.cylinder(6.5, F + 26, F + 33, (-206, 0)), g); bc.add("cable 8", bc.tube(bc.smooth_path([(-230, 0, F + 19), (-226, 0, F + 17), (-222, -1, F + 13), (-217, -2, F + 11)], 1), 1.6), P("#2B343E"))
        hp = bc.smooth_path([(-206, 0, F + 28), (-206, 0, 10), (-206, 0, 66), (-198, 0, 78), (-184, 0, 80), (-172, -2, 76), (-166, -5, 66)], 1.5); bc.add("hose 8", bc.tube(hp, 5.4, 4.6, 32), M["glass"]); bc.add("water in hose 8", bc.tube(hp[:-2], 4.3, seg=24), light)
        x0, x1, z0, z1 = -170, -110, 13, 70; bc.add("tank 8", T.rounded_box((x0 - 2, -18, z0 - 2.5), (x1 + 2, 18, z0), .8) + T.rounded_box((x0 - 2, -18, z0 - 1), (x0, 18, z1), .8) + T.rounded_box((x1, -18, z0 - 1), (x1 + 2, 18, z1), .8) + T.rounded_box((x0 - 1, 16, z0 - 1), (x1 + 1, 18, z1), .8), tray)
        xs, ys = np.linspace(x0 + .2, x1 - .2, 30), np.linspace(-17.6, 15.8, 14); X, Y = np.meshgrid(xs, ys, indexing="ij"); bc.water_block("water 8", xs, ys, z0 + .1, lambda t: 62 + .35 * np.sin(X / 5 + 1.7 * t) * np.cos(Y / 6 - 1.2 * t), water, shadow=False)
        for x in (x0 + 5, x1 - 5):
            for y in (-11, 11): bc.add(f"post 8 {x} {y}", bc.tube([(x, y, F), (x, y, -20), (x, y, z0 - 2.5)], 4.5, 3.6, 28), M["glass"])
        # nozzle and jet
        pp = bc.smooth_path([(-109, 0, 20), (-60, 0, 20), (-16, 0, 20), (-4, 0, 17), (0, 0, 9), (0, 0, 5)], 1); bc.add("pipe 8", bc.tube(pp, 5.4, 4.6, 32), M["glass"]); bc.add("water in pipe 8", bc.tube(pp, 4.3, seg=24), light); bc.add("nozzle 8", bc.lathe([(5.6, 9), (8, 9), (8.6, 8), (13, 2), (13, -1), (11.4, -1), (11.4, 1.5), (5.6, 8)], 64), M["violet"])
        zz = np.linspace(-1, F + 3, 40); bc.add("jet 8", bc.lathe([(0, F + 3)] + [(11 * (1 + (-1 - z) / 60) ** -.18, z) for z in zz[::-1]] + [(0, -1)], 48), water); bc.add("bowl 8", bc.lathe([(0, F), (24, F), (27, F + 9), (25, F + 9), (22.5, F + 2), (0, F + 2)], 72), tray); bc.add("water in bowl 8", bc.cylinder(23.6, F + 2.1, F + 5, seg=72, bevel=.1), water)
        # the wheel of the kit, smaller, seen from the side; it stands still like everything in this drawing
        k = .60; cw = (140, 0, -14.0); W3 = [("shaft with the big gear", P("teal")), ("nut", P("teal")), ("hub", tray)] + [(f"blade {i}", tray) for i in range(6)]
        cds = [bc.add("CD 8", T.disc_x(7.5, B.CD_R, 12.5, 13.7), T.silver("CD 8", 0)), bc.add("clear CD 8", T.disc_x(7.5, B.CD_R, -13.7, -12.5), bc.petg("#DDEBF2", .07, .85))]
        for o in cds: bc.place(o, cw, (30, 0, 90), k)
        for n, m in W3:
            o = bpy.data.objects.new(n + " 8", bpy.data.objects[n].data); bpy.context.scene.collection.objects.link(o); o.visible_shadow = "clear" not in n; bc.place(o, cw, (0, 0, 90), k)
        for o in [o for o in bpy.data.objects if o.name.endswith(" 8") and o.data and o.data.name in [w[0] for w in W3]]: o.rotation_euler = (math.radians(30), 0, math.radians(90))
        bc.add("stand 8", T.rounded_box((132, 24, F), (148, 32, -8), 2) + T.rounded_box((112, 12, F), (168, 40, F + 6), 2) + bc.cylinder(2.4, -8, 30).rotate(x=-90).move(140, 0, -14), tray)
        # motor
        q = 2.0; can = (bc.cylinder(12.2, -6.2, 6.2, seg=96, bevel=.8) + bc.cylinder(4, 6, 7.6) + bc.cylinder(3.2, -7.4, -6)).rotate(y=90).scale(q).move(280, 0, -18); bc.add("motor 8", can, g); bc.add("shaft 8", bc.cylinder(1, -15, -6).rotate(y=90).scale(q).move(280, 0, -18), bc.metal())
        pin = bc.add("small gear 8", M["parts"]["pinion"].move(-41, -B.MOTOR[0], -B.MOTOR[1]).scale(q * .8).move(255, 0, -18), M["violet"]); bc.add("cradle 8", T.rounded_box((266, -17, F), (294, 17, -38), 2), tray)
        # the dashed line from shot 1, back from the motor to the battery
        mat = bc.glow(ENERGY, .9); y0, y1 = np.array(bc._hex(ENERGY)), np.array(bc._hex("#8D99A4")); fade = lambda t: smooth((t - 68.3) / .5); bc.animate_input(mat, "Base Color", lambda t: tuple(y0 + (y1 - y0) * fade(t))); bc.animate_input(mat, "Emission Color", lambda t: tuple(y0 + (y1 - y0) * fade(t))); bc.animate_input(mat, "Emission Strength", lambda t: .9 - .85 * fade(t))
        line = [tuple(back(u)) for u in np.linspace(.035, .985, 40)]; objs = T.dashes("way back", line, mat, Track([(65.45, 0), (66.3, 1)]), 1.7, 12, 9); rng = np.random.default_rng(5)
        for n, (o, c) in enumerate(objs):
            d = 68.8 + .035 * (len(objs) - 1 - n) + rng.uniform(0, .25); spin = rng.uniform(-70, 70)
            def drop(t, o=o, c=c, d=d, spin=spin): u = max(t - d, 0); z = c[2] - 330 * u * u; o.location = bc.Vector((c[0], c[1], max(z, F + 2))) * bc.SCALE; o.rotation_euler = (0, math.radians(spin * min(u, .7)), 0); o.scale = tuple(np.array(o.scale) * (1 - smooth((t - d - .55) / .35))) if t > d + .55 else o.scale
            bc.on_frame(drop)
    for n, z in (("battery", 51), ("tank", 72), ("jet", -6.1), ("wheel", 26), ("motor", 16)):
        x = STATION[n]
        if n == "battery": bc.anchor("st_battery", lambda t: (-280, -4.5 * 6.5, 51) if t < 66 else (-276, -4.5 * 6.5, -9))
        elif n == "jet": bc.anchor("st_jet", (3.2, -11.5, z))        # on the jet itself, between the beads
        else: bc.anchor("st_" + n, (x, 0, z))

# ---------------------------------------------------------------- shot 9: the sun as the pump

RIVER = [(150, 34, 78), (128, 20, 62), (104, 22, 49), (80, 8, 37), (56, -10, 27), (30, -14, 18), (4, -30, 11), (-24, -34, 5.5), (-46, -43, 1.5), (-60, -47, -1.6), (-72, -50, -5)]
def terrain(X, Y, river):
    bump = lambda x, y, h, a, b: h * np.exp(-((X - x) / a) ** 2 - ((Y - y) / b) ** 2)
    h = -9 + 13 / (1 + np.exp(-(X + 58 + 10 * np.sin(Y / 30)) / 7)) + bump(150, 45, 92, 48, 42) + bump(95, 78, 58, 45, 30) + bump(205, 10, 60, 40, 55) + bump(60, 62, 30, 50, 30) + bump(120, -75, 26, 60, 26) + 2.2 * np.sin(X / 13 + 1) * np.sin(Y / 11) * (X > -40)
    q = river[::3]; D = np.stack([np.hypot(X - p[0], Y - p[1]) for p in q]); d = D.min(0); g = np.exp(-(D ** 2 - d ** 2) / (2 * 9.0 ** 2)); bed = (g * q[:, 2, None, None]).sum(0) / g.sum(0) - 1.8; w = np.clip((d - 7) / 34, 0, 1); w = w * w * (3 - 2 * w); return bed * (1 - w) + h * w

def s9(M):
    river = bc.smooth_path(RIVER, 2.0); frames = FR[9] - FR[8] + 1; rng = np.random.default_rng(3)
    with Shot(S[8], S[9]):
        bc.studio(center=(0, 0, 60), size=420, view_az=-90, floor_z=-20.2); bc.add("base", T.rounded_box((-240, -112, -20), (240, 112, -9.5), 5), P("white"))
        xs, ys = np.arange(-234, 234.1, 2.6), np.arange(-106, 106.1, 2.6); X, Y = np.meshgrid(xs, ys, indexing="ij"); Z = terrain(X, Y, river); n, m = X.shape; i = np.arange(n * m).reshape(n, m); f = np.vstack([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)])
        rim = np.r_[i[:, 0], i[-1, 1:], i[::-1, -1][1:], i[0, ::-1][1:-1]]; V = np.stack([X, Y, Z], -1).reshape(-1, 3); up = V[rim].copy(); sk = up.copy(); sk[:, 2] = -10; hue = np.r_[(V[:, 2] + 9) / 105, np.full(2 * len(rim), .06)]; sk = np.vstack([up, sk]); rim = np.arange(len(rim)) + n * m; low = rim + len(rim); r2, l2 = np.roll(rim, -1), np.roll(low, -1); f = np.vstack([f, np.stack([rim, low, l2], 1), np.stack([rim, l2, r2], 1)])
        mat, N, L, p = bc._new_mat("land"); bc._set(p, rough=.75, spec=.2); at, ramp = N.new("ShaderNodeAttribute"), N.new("ShaderNodeValToRGB"); at.attribute_name = "value"; e = ramp.color_ramp.elements; e[0].color = bc._hex("#CDBf93"); e[1].color = bc._hex("#F7FAFC")
        for q, c in ((.12, "#D9CC9E"), (.17, "#9CC873"), (.42, "#6DAF5E"), (.62, "#7FA277"), (.72, "#A7A9A2"), (.84, "#C9CED0")): x = e.new(q); x.color = bc._hex(c)
        L.new(at.outputs["Fac"], ramp.inputs[0]); L.new(ramp.outputs[0], p.inputs["Base Color"]); land = bc.add("land", bc.Geo(np.vstack([V, sk]), f), mat, angle=60); v = land.data.attributes.new("value", "FLOAT", "POINT"); v.data.foreach_set("value", hue.astype(np.float32))
        sx, sy = np.arange(-233.6, -33, 4.0), np.arange(-105.6, 106, 4.0); A, C = np.meshgrid(sx, sy, indexing="ij"); bc.water_block("sea", sx, sy, -9, lambda t: .45 * np.sin(A / 9 + 1.3 * t) + .35 * np.sin(C / 7 - 1.1 * t + A / 20), bc.water(inner=.55, emit=.14), shadow=False)
        # river: a ribbon that lies in its bed down to the shore, with light streaks that run down
        river = river[:int(np.argmax(river[:, 2] < .3))]
        Tn = np.gradient(river, axis=0); Q = np.stack([-Tn[:, 1], Tn[:, 0]], 1); Q /= np.linalg.norm(Q, axis=1)[:, None]; w = np.linspace(3.6, 8.5, len(river))[:, None]; cr = np.array([-1, -.5, 0, .5, 1]); RV = np.array([[(*(river[k, :2] + Q[k] * w[k] * c), river[k, 2] + .5 - .5 * c * c) for c in cr] for k in range(len(river))]).reshape(-1, 3); a = np.arange(len(river) * 5).reshape(-1, 5)
        blue, _, _, bp = bc._new_mat("river"); bc._set(bp, color=bc._hex("#3E9FE6"), rough=.12, spec=.6, emit=bc._hex(bc.WATER), emit_strength=.12); bc.add("river", bc.Geo(RV, np.vstack([np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:]], -1).reshape(-1, 3), np.stack([a[:-1, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 3)])), blue, shadow=False, angle=None)
        fp, fr = bc.flow_points(river + (0, 0, .8), 60, frames, speed=26, spread=0, radius=.55, seed=2); sidew = rng.uniform(-.7, .7, 60); fp[..., 1] += sidew * 3.5; bc.animated_points("river streaks", fp, fr, colors=("#EAF7FF", "#EAF7FF"), streak=7, start=S[8])
        # trees
        tree = None; k = 0
        for tries in range(20000):
            if k == 85: break
            x, y = rng.uniform(-30, 225), rng.uniform(-98, 98); zt = float(terrain(np.array([[x]]), np.array([[y]]), river)[0, 0]); d = np.hypot(river[:, 0] - x, river[:, 1] - y).min()
            if zt > 52 or zt < 5 or d < 15 or np.hypot(x - 33, y + 44) < 36: continue
            s = rng.uniform(.75, 1.25); g = (bc.lathe([(0, 0), (1, 0), (1, 3), (0, 3)], 8) + bc.lathe([(0, 2.4), (4, 2.6), (0, 13)], 10)).scale(s).move(x, y, zt - .4); tree = g if tree is None else tree + g; k += 1
        bc.add("trees", tree, P("#3F8F55"))
        # small power plant: weir, house with a window that lights up, water runs through
        wall = P("white"); hx, hy = 33, -40; hz = 17.0; bc.add("house", T.rounded_box((hx - 17, hy - 12, hz - 16), (hx + 17, hy + 12, hz + 19), .8), wall); roof = T.extrude([(-15, 0), (15, 0), (0, 11.5)], -19.5, 19.5).rotate(x=90, z=90).move(hx, hy, hz + 18.6); bc.add("roof", roof, P("violet")); bc.add("weir", T.rounded_box((hx - 9, -29, 8), (hx - 5, 4, 23.5), .8), wall)
        win = bc.glow(ENERGY, 1); on = Track([(74.4, 0), (74.7, 1)]); dark, lite = np.array(bc._hex("#46525F")), np.array(bc._hex(ENERGY)); bc.animate_input(win, "Base Color", lambda t: tuple(dark + (lite - dark) * on(t))); bc.animate_input(win, "Emission Strength", lambda t: 1.1 * on(t)); bc.add("window", T.rounded_box((hx - 12, hy - 12.6, hz + 2), (hx - 3, hy - 11.6, hz + 13), .3) + T.rounded_box((hx + 3, hy - 12.6, hz + 2), (hx + 12, hy - 11.6, hz + 13), .3), win, shadow=False)
        # sun and its energy
        sun = np.array((-176, 40, 186.0)); bc.add("sun", bc.Geo(bc._ico(5)[0] * 21 + sun, bc._ico(5)[1]), bc.glow("#FFCB2E", 1.15), shadow=False); nb = 26; goal = np.stack([rng.uniform(-215, -85, nb), rng.uniform(-80, 60, nb), np.full(nb, 1.0)], 1); phase = (np.arange(nb) + rng.random(nb) * .5) / nb; period = 2.6
        def rays(t): u = ((t - S[8]) / period + phase) % 1; d = (goal - sun); d /= np.linalg.norm(d, axis=1)[:, None]; a = sun + d * 23; return a + (goal - a) * u[:, None]
        T.beads("sunlight", rays, nb, lambda t: 2.3 * np.minimum(np.clip((((t - S[8]) / period + phase) % 1) / .08, 0, 1), np.clip((1 - ((t - S[8]) / period + phase) % 1) / .05, 0, 1)))
        # vapour rises, drifts to the hills, rain falls and the river takes it back
        nv = 230; per = 8.0; ph = rng.random(nv); sx0, sy0 = rng.uniform(-205, -80, nv), rng.uniform(-75, 75, nv); ex, ey = rng.uniform(78, 196, nv), rng.uniform(2, 82, nv); ez = terrain(ex[:, None], ey[:, None], river)[:, 0]; zc = rng.uniform(148, 168, nv)
        def cyc(t):
            u = ((t - S[8]) / per + ph) % 1; r = np.zeros((nv, 3)); a = u / .34; b = (u - .34) / .40; c = (u - .74) / .26; ea = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
            r[:, 0] = sx0 + 22 * np.clip(a, 0, 1) ** 2 + (ex - sx0 - 22) * ea(b); r[:, 1] = sy0 + (ey - sy0) * ea(b); r[:, 2] = np.where(u < .34, zc * (1 - (1 - np.clip(a, 0, 1)) ** 1.35), np.where(u < .74, zc, zc + (ez - zc) * np.clip(c, 0, 1) ** 1.3)); return r, u
        pts, val, rad = [], [], []
        for q in range(frames): r, u = cyc(S[8] + q / 30); pts.append(r); val.append(np.clip((u - .72) / .05, 0, 1)); rad.append(np.where(u < .74, 1.7 * np.clip(u / .05, 0, 1) * np.where(u > .34, .6, 1), 1.0) * np.clip((1 - u) / .01, 0, 1))
        pts, rad, rain = np.array(pts), np.array(rad), np.array(val) > .5
        for n, m, c, k in (("vapour", ~rain, "#F6FBFF", 0), ("rain", rain, "#2F8FE0", 2.2)): bc.animated_points(n, np.where(m[..., None], pts, np.nan), rad, colors=(c, c), streak=k, start=S[8], jump=30)
        nc = 46; c0 = np.stack([rng.normal(0, 40, nc).clip(-72, 72), rng.normal(0, 16, nc).clip(-30, 30), np.abs(rng.normal(0, 9, nc)).clip(0, 22)], 1); cr = rng.uniform(13, 24, nc) * (1 - .45 * abs(c0[:, 0]) / 72); cx = Track([(S[8] - 1, 108), (S[9], 144)], "linear")
        cl = np.array([c0 + (cx(S[8] + q / 30), 42, 158) + np.stack([1.5 * np.sin(q / 40 + np.arange(nc)), 0 * cr, 1.0 * np.sin(q / 33 + 2 * np.arange(nc))], 1) for q in range(frames)]); bc.animated_points("cloud", cl, cr, start=S[8], mat=bc.steam("#FFFFFF", .62), detail=4)
    bc.anchor("plant", (33, -40, 47))

# ---------------------------------------------------------------- shot 10: try it

STROKES = [(80.8, 84.0, -1), (84.3, 87.2, 1)]            # a third of a turn between finger and thumb, one way, then back

def roll(t):
    """Angle of the gear in degrees, position of the hand (1 to -1) and how far finger and thumb are open (0 closed)."""
    a = 0.0; ramp = .18
    for s, e, d in STROKES: u = min(max((t - s) / (e - s), 0), 1); w = (u * u / 2 / ramp if u < ramp else 1 - ramp - (1 - u) ** 2 / 2 / ramp if u > 1 - ramp else u - ramp / 2) / (1 - ramp); a += 120 * d * w   # even speed, soft start and end
    return a, 1 + a / 60, 1 - smooth((t - 80.3) / .4) + smooth((t - STROKES[-1][1]) / .5)

def s10(M, parts):
    with Shot(S[9], S[10]):
        bc.studio(center=(95, 160, 60), size=260, view_az=68, floor_z=-.2); motor_outside(M, parts, None); wires(M); bc.add("block", T.rounded_box((44, 104, 0), (62, 142, 85.8), 2), M["white"])
        speed = lambda t: abs(roll(t + 1 / 30)[0] - roll(t - 1 / 30)[0]) * 15 / 40; k = np.arange(-7, 8); meter(M, on=lambda t: .95 * min(1.0, float(np.mean([speed(t + q / 30) for q in k])) ** .7))
        pin = bc.add("small gear by hand", parts["pinion"].move(0, -B.MOTOR[0], -B.MOTOR[1]), M["violet"]); bc.place(pin, (0, *B.MOTOR), lambda t: (roll(t)[0], 0, 0))
        # the hand turns with the gear, like a wrist: a third of a turn, then it opens, goes back and grips again
        for o in T.hand("hand", 8.4, P("#A9B3BC", .6), P("#CBD3DA", .3), lambda t: 6 * roll(t)[2]): bc.place(o, (35.0, *B.MOTOR), lambda t: (60 * roll(t)[1], 0, 0))
    bc.anchor("meter_plus", (150, 169.2, 71.3)); bc.anchor("meter_minus", (150, 169.2, 71.3))


def build():
    d, parts, W = load(); keys = []
    def cam(k, a, b, mid=()): keys.append((S[k] , a)); keys.extend(mid); keys.append((S[k + 1] - .002, b))
    cam(0, dict(target=(109, 190, 190), az=140, el=24, dist=1500, lens=55, roll=0), dict(dist=1420))
    cam(1, dict(target=(0, 40, 150), az=200, el=11, dist=1500), dict(target=(0, 40, 158), dist=1400))
    cam(2, dict(target=(0, 45, 188), az=188, el=5, dist=780), dict(target=(0, 45, 174)))
    cam(3, dict(target=(0, 64, 88), az=184, el=4, dist=520), dict(dist=505))
    cam(4, dict(target=(41, 100, 97), az=20, el=13, dist=340), dict(az=24))
    cam(5, dict(target=(48, 120, 104), az=68, el=24, dist=330), dict(target=(85, 150, 85), az=76, el=24, dist=555), [(39.5, dict(az=69)), (41.0, dict(target=(85, 150, 85), az=75, dist=560))])
    cam(6, dict(target=(52.5, 123, 102), az=32, el=16, dist=135), dict(az=40))
    cam(7, dict(target=(0, 0, 42), az=-90, el=12, dist=1130), dict(target=(-280, 0, 20), dist=520), [(65.7, dict(dist=1130)), (67.8, dict(target=(-280, 0, 20), dist=520))])
    cam(8, dict(target=(0, 0, 56), az=-90, el=15, dist=1050), dict(target=(0, 0, 58), dist=1000))
    cam(9, dict(target=(100, 165, 70), az=68, el=32, dist=520), dict(dist=600), [(87.2, dict(dist=520))])
    bc.camera(keys)
    M = bench(d, parts, W); mv = in_shots(1, 6)
    for o in motor_outside(M, parts, d)[:3]: when(o, in_shots(1, 2, 3))
    s1(M); s2(M); s3(M, W); s4(M, W); s5(M); s6(M, parts); s7(M); s8(M); s9(M); s10(M, parts)
