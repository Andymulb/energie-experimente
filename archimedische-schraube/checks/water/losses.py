"""losses.py RUNDIR... : water over the walls per turn (without the first moments, which stem from the start state), where it leaves, and what share of the poured water reaches the brook"""
import sys,json,numpy as np
for d in sys.argv[1:]:
    e=np.load(d+"/events.npy"); L=json.load(open(d+"/log.json")); r=L["rows"]
    if r[-1]["t"] < .5: print(d, "run too short, at least 0.5 s needed"); continue
    V=L["dx"]**3/1000; x,y,z,t=e.T if len(e) else np.zeros((4,0)); T=np.array([q["t"] for q in r]); N=np.array([q["turn"] for q in r]); t0=.32; a=np.interp(t0,T,N); b=N[-1]; k=np.floor(b-a) or b-a; tu=np.interp(t,T,N); s=(tu>a)&(tu<=a+k)
    fr=(x>100.2)&(y<-10)&(z>60); ends=(x>100)&~fr
    print("%-6s %.1f turns/s, %.0f turns counted: out per turn %.3f ml (front corner %.3f, rest of the tower %.3f, elsewhere %.3f) = %.2f ml/s"%(d.split("/")[-1],L["rps"],k,s.sum()*V/k,(s&fr).sum()*V/k,(s&ends).sum()*V/k,(s&~fr&~ends).sum()*V/k,s.sum()*V/k*L["rps"]))
    if "poured" in r[0]:
        i0=int(np.searchsorted(T,.3)); g=lambda n:r[-1][n]-r[i0][n]; m=[g(n) for n in ("miss_front","miss_mid","miss_corner")]; q=g("tobrook"); tot=q+sum(m); print("        poured water: to the brook %.0f %%, beside it: front end %.0f %%, inner edge %.0f %%, brook corner %.0f %%   (%.1f ml followed)"%(100*q/tot,*[100*v/tot for v in m],tot))
