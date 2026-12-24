"""The Tesla valve, 90 s, silent. Every picture is a function of time. storyboard.md says what is shown, parts.py holds the building blocks, flow.py calculates the water (run it first, see README.md)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, blender_common as bc
from blender_common import Track
import parts as P
ID = "tesla-valve"
DURATION = 90.0
SAMPLES = 64                                               # clear plastic in front of water needs them

XL, XR = -55.0, 55.0                                       # the two valves
T1, T2 = 5.2, 75.5                                         # start of the two races, in real time
S6, S6B, S7 = 55.5, 63.0, 68.4                             # cuts
T_OPEN = 16.3                                              # from here on the left valve is the one that opens
dist = lambda width: width / 36 * 55                       # distance for a picture that is `width` mm wide at the target

def glide(keys):
    """Camera keys for every frame. Between two keys the width of the picture changes by the same factor in the same time and one point of the picture stands still, so that a long zoom looks even."""
    full, last = [], {}
    for t, k in keys: last = {**last, **k}; full.append((t, last))
    out = [full[0]]; mix = lambda a, b, u: tuple(np.add(a, np.multiply(np.subtract(b, a), u)))
    for (t0, a), (t1, b) in zip(full, full[1:]):
        r = b["dist"] / a["dist"]; n = max(round((t1 - t0) * bc.FPS), 1)
        for i in range(1, n + 1):
            u = i / n; q = u ** 3 * (u * (6 * u - 15) + 10); w = q if abs(r - 1) < .02 else (r ** q - 1) / (r - 1)
            out.append((t0 + (t1 - t0) * u, dict(target=mix(a["target"], b["target"], w), dist=a["dist"] * r ** q, az=a["az"] + (b["az"] - a["az"]) * q, el=a["el"] + (b["el"] - a["el"]) * q)))
    return out

def visible(objs, *spans):
    """Show the objects only in these spans of time."""
    def upd(t):
        on = any(a <= t < b for a, b in spans)
        for o in objs: o.hide_render = not on
    bc.on_frame(upd); upd(0)

def build():
    lamps = bc.studio(center=(0, 0, -20), size=330, view_az=-90, floor_z=P.FLOOR); visible(lamps[-1:], (0, S6), (S7, 99)); P.calm_floor(lamps[-1])
    bc.camera(glide([(0, dict(target=(-165, 0, -44), az=-92, el=5, dist=dist(700))), (3.9, dict(target=(-165, 0, -44), az=-90)), (5.2, dict(target=(0, 0, -44))), (14.2, dict(az=-90)),
               (16.8, dict(target=(XL, 3, 0), az=-76, el=2, dist=dist(95))), (18.2, dict(az=-90, el=0)), (20.4, dict(target=(XL, 3, 0))), (21.7, dict(target=(XL, 3, 7), dist=dist(74))),
               (37.6, dict(target=(XL, 3, 7))), (39.0, dict(target=(XL + 1.5, 3, 4), dist=dist(48))), (44.3, dict(target=(XL + 1.5, 3, 4))), (45.6, dict(target=(XL + .9, 3, -2.8), dist=dist(36))), (51.0, dict(target=(XL + .9, 3, -2.8))), (53.7, dict(target=(XL, 3, -15), dist=dist(345))), (S6 - .02, dict(target=(XL, 3, -15))),
               (S6 - .01, dict(target=(0, 3, -1), dist=dist(130))), (S7 - .02, dict(target=(0, 3, -1))),
               (S7 - .01, dict(target=(60, 0, 74), az=-90, el=4, dist=dist(180))), (S7 + .8, dict(target=(60, 0, 74))), (72.1, dict(target=(60, 0, -120))), (72.4, dict(target=(60, 0, -120))),
               (74.1, dict(target=(0, 0, -24), dist=dist(830), el=5)), (75.3, dict(target=(0, 0, -24), dist=dist(830))), (77.0, dict(target=(0, 0, -44), dist=dist(700))), (86.7, dict(target=(0, 0, -44))), (90, dict(dist=dist(780)))]), ease="linear")
    race(); close(); pieces()
    P.fade_plane(Track([(S6B - .2, 0), (S6B, 1), (S6B + .2, 0), (89.4, 0), (89.97, 1)], "linear"))                  # soft change from S6a to S6b, where the camera stays, and the end

# ---------------------------------------------------------------- S1, S7, S8: two valves in their stands, real time

def race():
    stl, channel, bar = bc.stl("teslaventil/stl/Teslaventil.stl"), P.channel_geo(), bc.plastic("white"); outside = [(0, T_OPEN), (S7, 99)]; around = [(0, 19.0), (S7, 99)]; easy = P.Run("LEICHT", [T1, T2], {T2: (74.05, 75.2, 76.8)}, still=9)
    hard = P.Run("SCHWER", [T1, 68.0, T2], {T2: (74.05, 75.2, hard_level(74.05 - 68.0))}, still=9)
    more = {"easy": hard.volume(T2, S7) - easy.volume(T2, S7), "hard": 0}                                                       # the left bowl waits fuller in S7, so that both hold the same when the watches start
    for name, x, a, run, side in (("easy", XL, 0, easy, -1), ("hard", XR, 180, hard, 1)):
        rot = P.pose(a); valve = bc.add(name + " valve", stl, bc.petg()); paper = bc.add(name + " paper", bc.box((-10.5, -60, 5.7), (10.5, 60, 5.9)), P.white(.12)); cup = P.cup_water(name + " cup", run, run.level)
        full = bc.add(name + " channel", channel, bc.water(inner=.55)); bc.cut(full, (0, run.sign, 0), run.front, bc.water(inner=.55)); fill = bc.add(name + " filling", channel, bc.water(inner=.55)); bc.cut(fill, (0, -run.sign, 0), lambda t, r=run: -r.front(t), bc.water(inner=.55))
        ink = bc.add(name + " ink", P.ink_geo(), bc.plastic("#1F3B57", rough=.8), shadow=False)                                  # the engraving, coloured with a marker as the kit advises
        for o in (valve, paper, cup, full, fill, ink): bc.place(o, (x, 0, 0), rot)
        filling = lambda t, r=run: r.fill[0] <= t < r.fill[1]
        inside = lambda t: any(p <= t < q for p, q in outside)
        def upd(t, full=full, fill=fill, cup=cup, r=run): full.hide_render = filling(t, r) or r.front(t) < -76.5 or not inside(t); fill.hide_render = not filling(t, r); cup.hide_render = r.level(t) <= r.low + .05 or not inside(t)
        bc.on_frame(upd); upd(0)
        first = lambda t, r=run, m=more[name]: 2500 + (r.volume(t) if t < 60 else 5000 + m + r.volume(t, S7)); hit = x - side * -(run.mouth); wet = lambda t, r=run: min(r.flow(t - .12) / 2500, 1)
        glass, pool = P.bowl(name + " bowl", x, first, x + (-1 if run.sign > 0 else 1) * run.mouth, wet); fall = P.stream(name + " stream", run, x, lambda t, f=first: P.BOWL_Z + P.bowl_level(f(t)))
        st = P.stand(name + " stand", x, side, bar); visible([valve, paper, ink], *outside) if side < 0 else visible([valve, paper, ink], *around); visible([glass, pool, fall, st], *around)
    mug = bc.plastic("white", rough=.25)
    for name, x, run, side in (("easy", XL, easy, -1), ("hard", XR, hard, 1)):
        j, lip = P.jug(name + " jug", x, side, 73.3, 74.0, 75.2, 76.0, mug); P.pour(name + " pour", lip, side, run, 74.05, 75.17)
    for name, x, stop in (("watch_easy", -156, 4.24), ("watch_hard", 156, 7.67)): side = 1 if x > 0 else -1; visible(P.stopwatch(name, x, P.FLOOR + 38.5, T2, stop, Track([(73.1, 260 * side), (74.5, 0)])), (73.1, 99)); bc.anchor(name, (x, 0, P.FLOOR + 38.5 + 42))

def hard_level(dt): L = P.data("shapes")["SCHWER_level"]; return float(np.interp(dt, L[:, 0], L[:, 1]))

# ---------------------------------------------------------------- S2 to S5: one valve opened, slow motion

def close():
    stl, X = bc.stl("teslaventil/stl/Teslaventil.stl"), (XL, 0, 0); spans = [(T_OPEN, S6)]
    turn = Track([(28.95, 0), (30.55, 180)]); rot = lambda t: P.pose(turn(t)); valve = bc.add("open valve", stl, bc.petg()); edge = Track([(16.32, 125), (16.75, 34), (17.7, -34), (18.1, -125)], "flow")       # the window opens from the top to the bottom
    bc.cut(valve, (0, 0, -1), -P.CUT, P.white(), (0, 1, 0), edge); paper = bc.add("open paper", bc.box((-10.5, -60, 5.7), (10.5, 60, 5.9)), P.white(.12))
    front = Track([(17.5, 80), (18.5, -80)], "linear"); w = bc.clip(P.channel_geo(), (0, 0, -1), -P.FRONT)[0]; water = bc.add("open water", w, bc.water(inner=.30)); bc.cut(water, (0, -1, 0), lambda t: -front(t), bc.water(inner=.30))
    for o in (valve, paper, water): bc.place(o, X, rot)
    visible([valve, paper], *spans); visible([water], (17.55, S6))
    easy = P.fast_tracers("easy tracers", "easy", 18.2, 28.96, (-1, 0, 1), Track([(18.2, 0), (19.0, .15), (28.4, .15), (28.9, 0)]), share=.6)
    hard = P.fast_tracers("hard tracers", "hard", 30.6, S6, (-2, -1, 0, 1, 2), Track([(30.6, 0), (31.3, .15), (43.5, .15), (45.6, .12), (51.4, .12), (53.6, .25)]), share=.75)
    steady = P.Steady("SCHWER", 2700.0); cup = P.cup_water("open cup", steady, lambda t: 109.06, z_front=P.FRONT, mat=bc.water(inner=.30)); fall = P.stream("open stream", steady, XL, lambda t: -190.0, slow=40); visible([cup, fall], (45, S6))
    legs = [P.leg_tracers(f"leg {i}", p, 26, 7.35, 45, S6, Track([(45, .12), (51.4, .12), (53.6, .25)]), seed=i) for i, p in enumerate((((.45, -76.6), (2.75, -69.7)), ((2.0, 70.2), (3.9, 76.4))))]
    for o in (easy, hard, cup, *legs): bc.place(o, X, rot)
    at = lambda p, a: tuple(P.world(p, a, XL)); bc.anchor("loop_first", at((-5.6, 12.2, 2), 0)); bc.anchor("fork_mid", at((2.6, -10, 2), 180)); bc.anchor("loop_mid", at((5.8, -1, 2), 180)); bc.anchor("meet_mid", at((-1.1, 3.1, 2), 180))
# ---------------------------------------------------------------- S6: two pieces of the valve, slow water against fast water

def pieces():
    HALF, X = 22.0, 29.0; g = bc.stl("teslaventil/stl/Teslaventil.stl")
    for s in (1, -1): g = bc.clip(g, (0, s, 0), HALF)[0]
    way = Track([(S6, 0), (60.8, 5 * (60.8 - S6)), (61.1, 5 * (60.8 - S6) + .75), (S6B, 5 * (60.8 - S6) + .75), (S7, 5 * (60.8 - S6) + .75 + 5 * (S7 - S6B))], "linear")      # mm of a mean drop, stands still for the comparison
    glow = Track([(61.2, 0), (61.7, 1), (62.3, 1), (62.9, 0)]); turn = Track([(59.3, 180), (61.0, 0), (S6B - .02, 0), (S6B - .01, 180)])
    for name, x, a in (("left", -X, lambda t: 0 if t < S6B else 180), ("right", X, turn)):
        rot = lambda t, a=a: P.pose(a(t)); piece = bc.add(name + " piece", g, bc.petg()); bc.cut(piece, (0, 0, -1), -P.CUT, P.white()); paper = bc.add(name + " strip", bc.box((-10.5, -HALF + .1, 5.7), (10.5, HALF - .1, 5.9)), P.white(.12)); water = bc.add(name + " piece water", bc.box((-7.6, -HALF + .15, P.FRONT), (7.6, HALF - .15, 4.2)), bc.water(inner=.30))
        visible([piece, paper, water], (S6, S7)); things = [piece, paper, water]
        if name == "left": things += P.creeping("easy creep", S6, S6B, way, -1, glow=glow); things.append(P.fast_tracers("fast piece", "hard", S6B, S7, (-1, 0, 1), .15, first=60, lim=HALF - .4, share=.7))
        else: things += P.creeping("hard creep", S6, S7, way, 1, glow=glow)
        back = Track([(59.3, 0), (60.1, 1), (60.2, 1), (61.0, 0)]) if name == "right" else lambda t: 0                              # it steps back while it turns, so that its corners stay clear of the texts
        for o in things: bc.place(o, lambda t, x=x, b=back: (x, 46 * b(t), 1.5 * b(t)), rot)
        bc.anchor(f"pair_{name}_top", (x, 0, HALF - .6), visible=None if name == "left" else lambda t: not 59.35 < t < 60.95)
