"""Tube path: coil with its axis across the boat over the tea light, two legs aft through the seats in the transom, hook down to almost level outlets. Pure Python.
Written independently of the expressions in the design; run_all.py compares both.  usage: tube.py [name=value ...]    names of path()"""

import math
import sys
from math import acos, asin, atan2, cos, hypot, pi, sin, tan


def path(d=3.0, wall=0.5, N=3.5, yl=86.0, pin=15.0, deck=13.0, air=6.0, cup_h=16.0, wax_below=3.0, gap=22.0, notch=28.0, sleeve=5.0, table=0.2, yb=-3.0, total=500.0, step=None, rho=8.5e-3):
    """step: height difference of the two seats; without it the value is found that brings both ends to the same lowest height"""
    R, rb, p = (pin+d)/2, 3.5*d, d+0.1
    zc = deck+air+cup_h-wax_below+gap+d/2+R             # coil axis
    zA = notch+1.04*(d+sleeve)/4                        # lower leg in its seat, at y = 0
    zlow = table+d/2                                    # lowest tube centre behind the boat

    def shape(dz):
        zB = zA+dz
        sA = atan2(zc-zA, yl)-asin(R/hypot(yl, zc-zA))
        sB = atan2(zc-zB, yl)+asin(R/hypot(yl, zc-zB))
        dev = (sB-sA)/2
        H = zA-zlow+yb*tan(sA)
        aA = acos(max(sin(dev), (cos(sA)+1-H/rb)/2))    # steepest angle of the lower leg; 90 deg for the mean of both legs if there is room
        mid = max(0.05, (H-rb*(cos(sA)+1-2*cos(aA)))/sin(aA))
        steep = aA+dev
        turn = steep-(sA+sB)/2
        coil = (2*pi*N+2*dev)*hypot(R, p/2/pi)
        LA, LB = (yl+R*sin(sA)-yb)/cos(sA), (yl-R*sin(sB)-yb)/cos(sB)
        level = max(4.0, (total-coil-LA-LB-2*(rb*(steep+turn)+mid))/2)
        z0 = zB+yb*tan(sB)
        zend = z0-rb*(cos(sB)-cos(steep+dev))-mid*sin(steep+dev)-rb*(cos(dev)-cos(steep+dev))-level*sin(dev)
        return dict(sA=sA, sB=sB, dev=dev, mid=mid, steep=steep, turn=turn, coil=coil, LA=LA, LB=LB, level=level, zB=zB, zend=zend)
    if step is None:
        lo, hi = 0.0, 4*d
        for _ in range(60):
            step = (lo+hi)/2
            lo, hi = (step, hi) if shape(step)["zend"] < zlow else (lo, step)
    q = shape(step)
    helix = math.atan(p/2/pi/R)
    half = (N+2*q["dev"]/2/pi)*p/2
    x = half+60*(1-cos(helix))
    P = dict(q, R=R, rb=rb, pitch=p, z_coil=zc, z_low=zc-R, z_high=zc+R, wax=deck+air+cup_h-wax_below, step=step, x=x, zA=zA, d=d, N=N, wall=wall)
    pts = []                                            # centre line: (x, y, z, length, name), from the outlet of the lower leg to the outlet of the upper leg

    def leg(s, sg, z_seat, L):
        a, e = q["steep"]+(-q["dev"] if sg < 0 else q["dev"]), (-q["dev"] if sg < 0 else q["dev"])
        ty, tz, z0, out = yl-sg*R*sin(s), zc+sg*R*cos(s), z_seat+yb*tan(s), []

        def add(f, length):
            n = max(2, int(length/0.25))
            out.extend((sg*x, *f((i+0.5)/n), length/n) for i in range(n))
        add(lambda t: (ty+t*(yb-ty), tz+t*(z0-tz)), L)
        c1 = (yb+rb*sin(s), z0-rb*cos(s))
        add(lambda t: (c1[0]-rb*sin(s+t*(a-s)), c1[1]+rb*cos(s+t*(a-s))), rb*(a-s))
        F = (c1[0]-rb*sin(a), c1[1]+rb*cos(a))
        G = (F[0]-q["mid"]*cos(a), F[1]-q["mid"]*sin(a))
        add(lambda t: (F[0]+t*(G[0]-F[0]), F[1]+t*(G[1]-F[1])), q["mid"])
        c2 = (G[0]-rb*sin(a), G[1]+rb*cos(a))
        add(lambda t: (c2[0]+rb*sin(a+t*(e-a)), c2[1]-rb*cos(a+t*(e-a))), rb*(a-e))
        E = (c2[0]+rb*sin(e), c2[1]-rb*cos(e))
        add(lambda t: (E[0]-t*q["level"]*cos(e), E[1]-t*q["level"]*sin(e)), q["level"])
        end = (E[0]-q["level"]*cos(e), E[1]-q["level"]*sin(e))
        return out, dict(slope=math.degrees(s), y_coil=ty, z_coil=tz, straight=L, outlet=(sg*x, *end), lowest=min(v[2] for v in out), tilt=math.degrees(e), total=L+rb*(q["steep"]+q["turn"])+q["mid"]+q["level"])
    low, P["low"] = leg(q["sA"], -1, zA, q["LA"])
    high, P["high"] = leg(q["sB"], 1, q["zB"], q["LB"])
    n = int(q["coil"]/0.25)
    a0, w = q["sA"], 2*pi*N+2*q["dev"]
    turns = [(-half+2*half*(i+0.5)/n, yl+R*sin(a0+w*(i+0.5)/n), zc-R*cos(a0+w*(i+0.5)/n), q["coil"]/n) for i in range(n)]
    pts = low[::-1]+turns+high
    L = sum(v[3] for v in pts)
    P.update(pts=pts, length=L, cg=[sum(v[i]*v[3] for v in pts)/L for i in range(3)], brass_g=L*pi/4*(d*d-(d-2*wall)**2)*rho, water_g=L*pi/4*(d-2*wall)**2*1e-3, boiler_ml=q["coil"]*pi/4*(d-2*wall)**2/1000)
    return P


def arguments(words):
    return {k: float(v) for k, v in (a.split("=") for a in words)}


if __name__ == "__main__":
    P = path(**arguments(sys.argv[1:]))
    print(f"coil: axis z {P['z_coil']:.1f}, lowest tube {P['z_low']-P['d']/2-P['wax']:.1f} mm above the wax, {P['N']+2*P['dev']/2/pi:.2f} turns, {P['coil']:.1f} mm, holds {P['boiler_ml']:.2f} ml")
    print(f"hook: {math.degrees(P['steep']):.1f} deg at the outlet, straight {P['mid']:.2f} mm, {math.degrees(P['turn']):.1f} deg at the transom, level end {P['level']:.2f} mm; upper seat {P['step']:.2f} mm higher")
    for k in ("low", "high"):
        g = P[k]
        print(f"{k} leg: slope {g['slope']:.2f} deg, straight {g['straight']:.2f} mm, coil to outlet {g['total']:.1f} mm, outlet at y {g['outlet'][1]:.1f} z {g['outlet'][2]:.2f}, lowest point z {g['lowest']-P['d']/2:.2f}, end tilted {g['tilt']:+.1f} deg")
    print(f"tube {P['length']:.1f} mm, brass {P['brass_g']:.1f} g, water {P['water_g']:.2f} g, centre of gravity y {P['cg'][1]:.1f} z {P['cg'][2]:.1f}")
