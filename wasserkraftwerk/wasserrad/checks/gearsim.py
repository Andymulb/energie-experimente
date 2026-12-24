"""Gear pair with run-out, own simulation.
For one angle of the big gear every point of its outline near the pinion forbids the pinion angles at which a pinion tooth would cover that point.
What is left over is the play. If nothing is left over, the pair jams. Both gears may sit off their axis (run-out) and may be printed too fat.
Exact outlines come from theory() (same closed form as the design) or from sections of the finished parts.
run alone: uv run --no-project --python 3.13 --with numpy --with shapely python gearsim.py   -> comparison of gap and tooth height"""
import math, numpy as np
from shapely.geometry import Polygon

AL = math.radians(20); inv = lambda a: math.tan(a)-a
def shift_gear(gap, m=1.25, z1=12, z2=50, x1=.3, C=39.):
    aw = math.acos(m*(z1+z2)*math.cos(AL)/(2*(C-gap))); return (z1+z2)*(inv(aw)-inv(AL))/(2*math.tan(AL))-x1
def theory(m, z, x, thin, tipx=0., n=60):
    """rack-generated involute gear with trochoid root, one tooth space centred on +y"""
    r = m*z/2; rb = r*math.cos(AL); ra = r+m*(1+x)+tipx; hf = m*(1.25-x); rho = .38*m; hc = hf-rho; ep = math.pi*m/4+thin/2-x*m*math.tan(AL); ec = ep-hc*math.tan(AL)-rho/math.cos(AL); be = ep/r-inv(AL); t0 = math.tan(AL)-(hc/math.sin(AL)+rho)/rb; P = []
    for u in np.linspace(0, hc/math.tan(AL), n): k = 1+rho/math.hypot(u, hc); qx, qy, th = u*k, r-hc*k, (u-ec)/r; P.append((qx*math.cos(th)-qy*math.sin(th), qx*math.sin(th)+qy*math.cos(th)))
    for t in np.linspace(t0, math.sqrt((ra/rb)**2-1), n): P.append((rb*(math.sin(be+t)-t*math.cos(be+t)), rb*(math.cos(be+t)+t*math.sin(be+t))))
    gap = [(-p, q) for p, q in reversed(P)]+P; A = []
    for k in range(z): w = -2*math.pi*k/z; A += [(p*math.cos(w)-q*math.sin(w), p*math.sin(w)+q*math.cos(w)) for p, q in gap]
    return Polygon(A)
def fat(p, o): return p.buffer(o, join_style=2, mitre_limit=2) if o else p
def ratio(ra1, ra2, C, m=1.25, z1=12, z2=50):
    b1, b2 = m*z1/2*math.cos(AL), m*z2/2*math.cos(AL); aw = math.acos((b1+b2)/C); return (math.sqrt(ra1**2-b1**2)+math.sqrt(ra2**2-b2**2)-C*math.sin(aw))/(math.pi*m*math.cos(AL))

class Pair:
    def __init__(s, G, P, z1=12, z2=50, step=.03):
        """G big gear, P pinion: shapely polygons around their own axis"""
        s.z1, s.z2, s.zp = z1, z2, 2*math.pi/z1; s.G = np.array(G.exterior.segmentize(step).coords)[:-1]; q = np.array(P.exterior.segmentize(.01).coords)[:-1]
        r, a = np.hypot(*q.T), np.arctan2(q[:, 1], q[:, 0]); top = r > r.max()-.02; s.ph = np.angle(np.mean(np.exp(1j*z1*a[top])))/z1; d = np.abs((a-s.ph+s.zp/2) % s.zp-s.zp/2)     # d = angle from the middle of the nearest tooth
        s.ra1, s.ra2 = r.max(), np.hypot(*s.G.T).max(); s.R = np.linspace(r.min(), r.max(), 500); k = np.clip(np.searchsorted(s.R, r), 1, 499); lo = np.full(500, np.inf); np.minimum.at(lo, k, d); hi = np.zeros(500); np.maximum.at(hi, k, d)
        ok = np.isfinite(lo); H = np.interp(s.R, s.R[ok], ((lo+hi)/2)[ok]); s.H = H; s.r0 = r.min()
    def free(s, phi, C, e1=0., e2=0., psi=0., al=0.):
        """free range (from, to) of the pinion angle for big gear angle phi; e1, e2 = the outlines sit this far off their axis; al = pinion angle of the step before"""
        c, q = math.cos(phi), math.sin(phi); X = (s.G[:, 0]+e1)*c-s.G[:, 1]*q-C-e2*math.cos(al+psi); Y = (s.G[:, 0]+e1)*q+s.G[:, 1]*c-e2*math.sin(al+psi); r = np.hypot(X, Y); k = r < s.ra1
        if not k.any(): return al-s.zp/2, al+s.zp/2
        if (r[k] < s.r0).any(): return None                                   # tip of the big gear stands in the root of the pinion
        h = np.interp(r[k], s.R, s.H); a = np.arctan2(Y[k], X[k])-s.ph; lo = (a-h-al+s.zp/2) % s.zp; o = np.argsort(lo); lo = lo[o]; hi = lo+2*h[o]; E = np.maximum.accumulate(np.r_[hi.max()-s.zp, hi])
        st = np.r_[lo, lo[0]+s.zp]; g = st-E; E[-1] = max(E[-1], hi.max()); g[-1] = st[-1]-E[-1]; i = int(g.argmax())
        return None if g[i] <= 0 else (E[i]+al-s.zp/2, st[i]+al-s.zp/2)
    def run(s, C, e1=0., e2=0., turns=2, per=4, psi=.7):
        """full turns of the big gear: jammed positions, smallest and largest play at the pitch circle of the pinion (mm), position error of the pinion while it is driven (deg)"""
        n = turns*s.z2*per; dp = 2*math.pi/s.z2/per; rp = C*s.z1/(s.z1+s.z2); al = 0.; W = []; jam = 0; T = []; f = None
        for a0 in np.linspace(0, s.zp, 13)[:-1]:                              # start: any free position
            f = s.free(0., C, e1, e2, psi, a0)
            if f: al = (f[0]+f[1])/2; break
        for i in range(n):
            phi = i*dp; f = s.free(phi, C, e1, e2, psi, al)
            if f is None: jam += 1; W.append(0.)
            else: mid = (f[0]+f[1])/2; mid += s.zp*round((al-mid)/s.zp); W.append((f[1]-f[0])*rp); T.append(mid-(f[1]-f[0])/2+phi*s.z2/s.z1); al = mid
            al -= dp*s.z2/s.z1
        W = np.array(W); return jam, n, W.min(), W.max(), math.degrees(np.ptp(T)) if T else float('nan')

    def lower(s, C=39., start=30., dz=.1, turns=12, shift=0.):
        """the big gear comes down from above beside the freely turning pinion: number of start angles (of `turns` over one tooth) at which it gets stuck; shift = sideways offset of the axle"""
        A = np.arange(360)*s.zp/360; stuck = 0
        for phi in np.arange(turns)*2*math.pi/s.z2/turns:
            c, q = math.cos(phi), math.sin(phi); X0 = s.G[:, 0]*c-s.G[:, 1]*q-C-shift; Y0 = s.G[:, 0]*q+s.G[:, 1]*c; ok = None
            for h in np.r_[np.arange(start, 0, -dz), 0]:
                r = np.hypot(X0, Y0+h); k = r < s.ra1; f = np.ones(360, bool)
                if k.any():
                    a = np.arctan2(Y0[k]+h, X0[k])-s.ph; w = np.interp(r[k], s.R, s.H); w[r[k] < s.r0] = s.zp; f = (np.abs((A[:, None]-a+s.zp/2) % s.zp-s.zp/2) >= w).all(1)
                if ok is None: ok = f; continue
                new = (ok | np.roll(ok, 1) | np.roll(ok, -1)) & f                   # angles that can be reached from the step before by turning a little
                while True:
                    g = (new | np.roll(new, 1) | np.roll(new, -1)) & f
                    if (g == new).all(): break
                    new = g
                if not new.any(): stuck += 1; break
                ok = new
        return stuck

if __name__ == '__main__':
    P = theory(1.25, 12, .3, .15); rp = 9.125
    print('mesh_gap tip_extra | tip radius, clearance to the root of the pinion | jams of 400 and play, every surface +0.07 mm, run-out 0.10 / 0.05 mm, at 38.8 38.9 39.0 39.2 | exact surfaces, run-out, at 39.0 39.2 | position error at 39.0 without run-out | contact ratio at 39.0 39.2 39.35')
    for gap, tip in ((.25, .15), (.40, .15), (.40, .20), (.40, .25), (.40, .30), (.35, .20), (.45, .30), (.50, .30)):
        x = shift_gear(gap); G = theory(1.25, 50, x, .15, tip); F, E = Pair(fat(G, .07), fat(P, .07)), Pair(G, P); ra = 31.25+1.25*(1+x)+tip; a = [F.run(C, .1, .05) for C in (38.8, 38.9, 39., 39.2)]; b = [E.run(C, .1, .05) for C in (39., 39.2)]; c = [E.run(C, turns=1, per=24)[4] for C in (39., 39.3)]
        print(f'{gap:.2f} {tip:.2f} | {ra:.3f} {39-6.3125-ra:.2f} | '+'  '.join(f'{q[0]:3d}: {q[2]:.2f}-{q[3]:.2f}' for q in a)+' | '+'  '.join(f'{q[0]}: {q[2]:.2f}-{q[3]:.2f}' for q in b)+f' | {c[0]:.3f} {c[1]:.3f} deg | '+' '.join(f'{ratio(rp, ra, C):.2f}' for C in (39., 39.2, 39.35)), flush=True)
