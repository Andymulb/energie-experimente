"""Floats level? Load on the edge? What happens when the cockpit is full of water?   usage: floating.py [weight of the print in g]
The boat is turned into two height maps (underside, top). For every load the sinkage, trim and heel are found where weight and buoyancy balance.
The cockpit counts as dry until the water finds a way over its rim."""
import sys
import numpy as np
from scipy import ndimage, optimize
from boat import FLAME_Y, mesh, masses

RHO, STEP = .998e-3, 1.0


def maps():
    m = mesh(); lo, hi = m.bounds; xs = np.arange(lo[0]-3+STEP/2, hi[0]+3, STEP); ys = np.arange(lo[1]-3+STEP/2, hi[1]+3, STEP)
    X, Y = np.meshgrid(xs, ys, indexing="ij"); o = np.c_[X.ravel(), Y.ravel()]; out = []
    for z, d in ((-10, 1), (90, -1)):
        h, r, _ = m.ray.intersects_location(np.c_[o, np.full(len(o), z)], np.tile([0, 0, d], (len(o), 1)), multiple_hits=False)
        a = np.full(len(o), np.nan); a[r] = h[:, 2]; out.append(a.reshape(X.shape))
    return X, Y, out[0], out[1]


X, Y, LOW, TOP = maps()
HULL = ~np.isnan(LOW); PIT = HULL & ((X/36.5)**2+((Y-88)/50)**2 < 1) & (TOP < 17); LOW0, TOP0 = np.where(HULL, LOW, 0), np.where(HULL, TOP, -99)
lab, _ = ndimage.label(PIT); PIT = lab == lab[np.argmin(abs(X[:, 0])), np.argmin(abs(Y[0]-FLAME_Y))]


def flooded(plane):
    """does the water find a way over the rim into the cockpit?"""
    lab, _ = ndimage.label(plane > TOP0); return lab[0, 0] in np.unique(lab[PIT])


def balance(loads, full=False):
    """loads: [(g, (x, y, z))]; returns the water plane z = d+a*x+b*y in the boat, whether water comes in"""
    W = sum(g for g, _ in loads); G = sum(g*np.array(p) for g, p in loads)/W

    def state(v):
        plane = v[0]+v[1]*X+v[2]*Y; top = TOP0 if full else np.where(PIT, 999, np.maximum(TOP0, np.where(ndimage.binary_dilation(PIT, iterations=8), 40, 0)))
        h = np.where(HULL, np.clip(np.minimum(plane, top)-LOW0, 0, None), 0); V = h.sum()*STEP**2; z = (h*(LOW0+h/2)).sum()/h.sum()
        return plane, V*RHO, np.array([(h*X).sum()/h.sum(), (h*Y).sum()/h.sum(), z])

    def f(v):
        _, w, B = state(v); d = G-B; n = np.array([-v[1], -v[2], 1]); q = d-n*d[2]; return [(w-W)/10, q[0], q[1]/10]
    best = None
    for a in (0, .1*np.sign(G[0]), .3*np.sign(G[0])):
        r = optimize.root(f, [10, a, 0], method="hybr", options=dict(eps=1e-3))
        if r.success and (best is None or abs(r.x[1]) < abs(best[1])): best = r.x
    if best is None: return None
    plane, _, B = state(best); return best, plane, flooded(plane), B


if __name__ == "__main__":
    g = float(sys.argv[1]) if len(sys.argv) > 1 else 55.0; M = masses(g); base = [(w, p) for _, w, p in M]; W = sum(w for w, _ in base); G = sum(w*p for w, p in base)/W
    print("masses: "+", ".join(f"{n} {w:.1f}" for n, w, _ in M)+f" = {W:.1f} g; centre of gravity y {G[1]:.1f}, z {G[2]:.1f}")
    v, plane, wet, B = balance(base); wl = HULL & (plane > LOW0); L = np.ptp(Y[wl])+STEP; b = np.ptp(X[wl])+STEP
    rim = min(z for z in np.linspace(v[0], v[0]+20, 201) if flooded(v[0]+(z-v[0])+v[1]*X+v[2]*Y))
    print(f"floats: draught {v[0]+v[2]*FLAME_Y:.1f} mm at the light, {v[0]+v[2]*200:.1f} at the bow, {v[0]:.1f} at the stern; trim {np.degrees(np.arctan(v[2])):+.2f} deg (+ bow down), heel {np.degrees(np.arctan(v[1])):+.2f} deg")
    print(f"water line {L:.0f} x {b:.0f} mm; the cockpit rim is {rim-v[0]:.1f} mm above the water")
    s = [balance(base+[(1e-6, (0, 0, 0)), (1, (x, FLAME_Y, 20))])[0][1] for x in (-40, 40)]; print(f"heel for 1 g at 40 mm: {np.degrees(s[1]-s[0])/2:.2f} deg, metacentric height {40/(W+1)/((s[1]-s[0])/2):.0f} mm")
    for x in (30, 40):
        last = 0
        for load in range(5, 81, 1):
            r = balance(base+[(load, (x, FLAME_Y, 19))])
            if r is None or r[2]: break
            last = load
            if load in (15, 25): print(f"  {load} g pressed on the edge at {x} mm: heel {np.degrees(np.arctan(r[0][1])):.1f} deg, dry")
        print(f"  at {x} mm off the middle the cockpit stays dry up to {last} g")
    for y in (20, 50, 120, 150):                                                         # other places on the edge, 3 mm inside
        k = HULL & (abs(Y-y) < .6); x = X[k].max()-3; last = 0
        for load in range(5, 81, 1):
            r = balance(base+[(load, (x, y, 19))])
            if r is None or r[2]: break
            last = load
        print(f"  on the edge at y = {y} mm ({x:.0f} mm off the middle): dry up to {last} g")
    r = balance(base, full=True)                                                         # cockpit full: only the closed hull carries; the light and the pad lose nothing here (safe side)
    if r is None: print("cockpit full of water: SINKS")
    else: print(f"cockpit full of water: still floats, water at z {r[0][0]+r[0][2]*FLAME_Y:.1f} at the light; closed volume up to the deck {((TOP0-LOW0)[HULL]).sum()*STEP**2*1e-3:.0f} cm3")
