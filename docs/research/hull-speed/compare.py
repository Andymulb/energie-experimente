from designs import *
import sys
T3=dict(d=.003,dep=.015,ang=20); T4=dict(d=.004,dep=.015,ang=20); T6=dict(d=.006,dep=.018,ang=20)
TT={2:T3,6:T3,12:T4,24:T6,35:T6}
UG=np.concatenate([np.arange(.02,.22,.02),np.arange(.22,.8,.02)])
class Curve:
    def __init__(s,parts):          # parts: list of (hull, ys)
        s.parts=parts; s.v={m:[] for m in("lam","mid","tur")}; s.w=[]
        for U in UG:
            for m in s.v:
                s.v[m].append(sum(sum(Rvisc(h,U,m))*len(ys) for h,ys in parts))
            s.w.append(sum(Rwave(h,U,ys) for h,ys in parts))   # different hulls: no cross interference
        s.w=np.array(s.w); s.blunt=max(h.B/h.L for h,_ in parts)>.18
    def R(s,U,m,w,tube):
        if s.blunt: w=w*.6           # thin-ship theory overshoots for bluff hulls at low Froude numbers
        t=Rtube(max(U,1e-4),**tube) if tube else 0
        return np.interp(U,UG,s.v[m])*(1 if U>=UG[0] else U/UG[0])+w*np.interp(U,UG,s.w)+t
    def speed(s,T0,m="mid",w=1.,tube=None,S=None):
        S=S or ENG[T0]; tube=tube or TT[T0]
        f=lambda U:thrust(T0*1e-3,U,S)-s.R(U,m,w,tube)
        for a,b in zip(UG[:-1],UG[1:]):
            if f(b)<0<=f(a): return brentq(f,a,b)
        return UG[-1]
    def run(s,T0,mass,dist=1.,tube=None):
        U=s.speed(T0,tube=tube); M=mass*1e-3*1.1; u=x=t=0.; t1=t9=None; dt=.01; tb=tube or TT[T0]
        while (t1 is None or t9 is None) and t<90:
            u+=dt*(thrust(T0*1e-3,u,ENG[T0])-s.R(u,"mid",1.,tb))/M; x+=u*dt; t+=dt
            if t1 is None and x>=dist: t1=t
            if t9 is None and u>=.9*U: t9=t
        return t1,t9
def cat(L,b,m,s,n=2.0,nx=121): h=solve_draft(m/2,lambda D:lens(L,b,D,n)); return [(h,(-s/2,s/2))]
def mono(L,b,m,n=2.0,tr=0.): h=solve_draft(m,lambda D:lens(L,b,D,n,transom=tr)); return [(h,(0.,))]
def tri(L,b,m,la,ba,ma,s): 
    return [(solve_draft(m-2*ma,lambda D:lens(L,b,D)),(0.,)),(solve_draft(ma,lambda D:lens(la,ba,D)),(-s/2,s/2))]
def tab(name,parts,m,Ts=(2,6,12,24,35)):
    c=Curve(parts); out=[]
    for T0 in Ts:
        r=[c.speed(T0),c.speed(T0,"tur",1.3),c.speed(T0,"lam",.7)]; t1,t9=c.run(T0,m)
        out.append("%3.0f(%.0f-%.0f) %4.1fs %4.1fs"%(r[0]*100,r[1]*100,r[2]*100,t1,t9))
    print("%-30s D%4.1f S%4.0f | "%(name,parts[0][0].D*1e3,sum(h.S*1e4*len(y) for h,y in parts))+" | ".join(out),flush=True); return c
if __name__=="__main__":
    print("cm/s mid(low-high), time for the first metre from rest, time to 90 % speed; thrust 2,6,12,24,35 mN")
    for m in (87,125): tab("present hull %d g"%m,[(present(m),(0.,))],m)
    for m in (120,160,200,250):
        print("--- total mass",m)
        for L,b in ((.2,.07),(.25,.06),(.29,.055)): tab("mono %.0fx%.0f"%(L*1e3,b*1e3),mono(L,b,m),m)
        tab("mono 250x60 transom .7",mono(.25,.06,m,2.2,.7),m)
        for L,b in ((.2,.025),(.25,.025),(.25,.03),(.29,.025),(.29,.03)): tab("cat 2x %.0fx%.0f s105"%(L*1e3,b*1e3),cat(L,b,m,.105),m)
        tab("tri 290x40 + 2x 140x14",tri(.29,.04,m,.14,.014,12,.14),m)
