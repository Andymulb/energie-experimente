"""What the multimeter should show: model of the wheel (half pipes between two CDs, water jet from above) coupled to the motor as generator.
The function run() is the quasi-static wheel model of the physics research (docs/research/physics-wasserrad.md), unchanged. Nothing here is measured.
run: uv run --no-project --python 3.13 --with numpy --with numba python voltage.py"""
# quasi-static model of an overshot/pitch-back wheel with half-tube buckets between two 120 mm discs
# frame: x to the right, z up, origin on the axis, wheel turns clockwise (right side goes down), vertical jet at x=e
import numpy as np, math
from numba import njit
g=9.81; rho=1000.0
@njit(cache=True)
def run(R,OD,wall,n,b,delta,e,zN,v0,Q,om,splash,nrev,nstep):
    ri=OD/2-wall; ro=OD/2; Rc=R-ro            # tube centre radius; chord is radial for delta=0
    m=np.zeros(n); Tsum=0.0; cap_sum=0.0; cnt=0; Tg=0.0; Ti=0.0; spilled=0.0; missed=0.0; inflow=0.0
    dth=2*math.pi/nstep; dt=dth/om; mdot=rho*Q
    amax=0.5*math.pi*ri*ri
    for k in range(nrev*nstep):
        ph=k*dth
        # find the bucket that meets the jet first (highest crossing)
        best=-1; zb=-1e9
        for i in range(n):
            th=ph+2*math.pi*i/n                 # angle from top, clockwise
            cx=Rc*math.sin(th); cz=Rc*math.cos(th)
            # opening normal: at theta the backward tangential direction rotated outward by delta
            # backward tangent = (-cos th, sin th); radial = (sin th, cos th)
            nx=-math.cos(th)*math.cos(delta)+math.sin(th)*math.sin(delta)
            nz= math.sin(th)*math.cos(delta)+math.cos(th)*math.sin(delta)
            # chord direction is perpendicular to n
            tx=-nz; tz=nx
            if abs(tx)<1e-9: continue
            s=(e-cx)/tx
            if abs(s)<=ri and nz>0.05:
                z=cz+s*tz
                if z>zb: zb=z; best=i
            else:
                # tube back (convex side or wall) blocks the jet: check the outer semicircle
                dx=e-cx
                if abs(dx)<=ro:
                    zt=cz+math.sqrt(ro*ro-dx*dx)
                    # point on the outer half circle opposite to the opening?
                    px=dx; pz=zt-cz
                    if px*nx+pz*nz<=0 and zt>zb:
                        zb=zt; best=-2
        T=0.0; tg=0.0; ti=0.0
        rec= k>=(nrev-1)*nstep
        if rec: inflow+=mdot*dt
        if best>=0 and zb<zN:
            v=math.sqrt(v0*v0+2*g*max(zN-zb,0.0))
            q=mdot*(1-splash)
            m[best]+=q*dt
            ti+=q*(e*v-om*(e*e+zb*zb))
        else:
            if rec: missed+=mdot*dt
        for i in range(n):
            if m[i]<=0: continue
            th=ph+2*math.pi*i/n
            cx=Rc*math.sin(th); cz=Rc*math.cos(th)
            nx=-math.cos(th)*math.cos(delta)+math.sin(th)*math.sin(delta)
            nz= math.sin(th)*math.cos(delta)+math.cos(th)*math.sin(delta)
            # effective gravity (gravity + centrifugal)
            gx=om*om*cx; gz=-g+om*om*cz
            ga=math.sqrt(gx*gx+gz*gz)
            c=-(nx*gx+nz*gz)/ga                 # cos of tilt between opening and 'up'
            if c<=0: A=0.0
            else:
                be=math.acos(min(1.0,c)); f=0.5*math.pi-be
                A=ri*ri*(f-math.sin(f)*math.cos(f))
            cap=rho*A*b
            if m[i]>cap:
                if rec: spilled+=(m[i]-cap)
                m[i]=cap
            # water centroid: from tube centre towards effective gravity by about 0.42 r (half full) -> use fill dependent approx
            fill=m[i]/(rho*amax*b)
            off=ri*(1.0-0.576*min(1.0,fill)**0.45)
            xw=cx+off*gx/ga
            tg+=m[i]*g*xw
        T=tg+ti
        if rec: Tsum+=T; Tg+=tg; Ti+=ti; cnt+=1
    return Tsum/cnt, Tg/cnt, Ti/cnt, missed/inflow, spilled/inflow

RATIO = 50/12
R, B = .060, .025; K = 60/(2*math.pi)
# bench: nozzle exit z 272, wheel axis z 102, jet 46 mm beside the axis, water about 75 mm above the nozzle exit (overflow edge 60 mm above the tank floor)
ZN, H0, E0 = .170, .075, .046
MOTORS = {                       # volts per rad/s, ohm, friction in Nm (catalogue values, see research)
    'RF-300 (RF-300CA-11440)': (.813e-3*K, 11.8, .14e-3), 'RF-300 (RF-300CA-09550)': (1.022e-3*K, 20.0, .113e-3),
    '130 (FA-130RA-14150)': (.317e-3*K, 3.33, .32e-3), '130 (FA-130RA-18100)': (.226e-3*K, 1.43, .30e-3), '130 long life (FF-130SH-11340)': (1.168e-3*K, 13.0, .32e-3)}
def curve(q, n=6, delta=15):     # torque of the ideal wheel over its speed
    v0 = .95*math.sqrt(2*g*H0); rp = np.arange(10, 321, 10); return rp, np.array([run(R, .020, .0015, n, B, math.radians(delta), E0, ZN, v0, q/60000, r/K, .15, 4, 720)[0] for r in rp])
def solve(rp, T, fric, motor, load, eg=.9):
    """load None = open circuit, else ohms in series (meter). Returns rpm of the wheel, volts of the motor, amps; None = the wheel does not turn"""
    ke, Rm, T0 = motor; w = np.linspace(10, 320, 3000); om = w/K; E = ke*RATIO*om; I = 0*E if load is None else E/(Rm+load); d = np.interp(w, rp, T)-(fric+RATIO*(T0+ke*I)/eg)
    if d[0] <= 0: return None
    k = int(np.argmax(d <= 0)) if (d <= 0).any() else len(d)-1; return w[k], E[k], I[k]
if __name__ == '__main__':
    for nozzle, q in (('8 mm nozzle, 3.0 l/min', 3.), ('6 mm nozzle, 1.7 l/min', 1.7)):
        rp, T = curve(q); print(f'### {nozzle}: ideal wheel stands still at {T[0]*1e3:.1f} mNm, best {max(T*rp/K)*1e3:.0f} mW at {rp[(T*rp).argmax()]} rpm')
        for who, f in (('weak wheel, 45 % of the model', .45), ('good wheel, 75 % of the model', .75)):
            print(' ', who)
            for m, v in MOTORS.items():
                s = []
                for fr in (.32e-3, .45e-3, .65e-3):
                    o, c = solve(rp, T*f, fr, v, None), solve(rp, T*f, fr, v, 1.); s.append(f'rod friction {fr*1e3:.2f} mNm: '+('stands still' if o is None else f'{o[0]:3.0f} rpm {o[1]:.2f} V open, '+('stands still' if c is None else f'{c[2]*1e3:3.0f} mA')+' shorted'))
                print(f'    {m:32s} '+' | '.join(s), flush=True)
