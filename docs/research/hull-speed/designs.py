import pathlib, numpy as np, drag as d
from drag import *
from scipy.optimize import brentq
RHOP=1.24e-3 # g/mm3
def present(mass=87.):
    P=np.load(pathlib.Path(__file__).with_name("present.npz")); zs,V=P["z"],P["volume"]   # hull of the 2025 boat: heights (mm), volume up to there (ml)
    n=int(np.interp(mass,V[:26],np.arange(26)))+1
    x=np.linspace(-59.5,74.3,181)   # fin (y<-60) left out
    f=P["half_breadth"][:n].T*1e-3; z=(zs[:n]-zs[n-1])*1e-3
    return Hull(x*1e-3,z,f)
def solve_draft(mass,make):   # mass per hull in g, make(D)->Hull
    D=brentq(lambda D:make(D).vol*1e6*0.998-mass,.002,.12); return make(D)
def steady(T0,S,h,ys,tube,mode="mid",**k):
    f=lambda U:thrust(T0,U,S)-total(h,U,ys,mode,tube,**k)["tot"]
    us=np.arange(.02,1.0,.02); v=[f(u) for u in us]
    i=next((i for i in range(len(v)) if v[i]<0),None)
    if i is None: return 1.
    if i==0: return us[0]
    return brentq(f,us[i-1],us[i])
def run(T0,S,h,ys,tube,m,U):
    """time for 1 m from rest, time to 90 % of final speed"""
    us=np.linspace(0,U,40); R=[0]+[total(h,u,ys,"mid",tube)["tot"] for u in us[1:]]
    t=x=u=0.; t1=t9=None; dt=.01; M=m*1e-3*1.1
    while (t1 is None or t9 is None) and t<120:
        u+=dt*(thrust(T0,u,S)-np.interp(u,us,R))/M; x+=u*dt; t+=dt
        if t1 is None and x>=1: t1=t
        if t9 is None and u>=.9*U: t9=t
    return t1,t9
BORE=lambda d,n=2: n*np.pi/4*(d*1e-3)**2
ENG={2:BORE(2),6:BORE(2),12:BORE(3),24:BORE(4),35:BORE(4)}
