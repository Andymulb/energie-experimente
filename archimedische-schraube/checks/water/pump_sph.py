"""Particle simulation (weakly compressible SPH, 1 mm spacing) of the whole pump with the real geometry.
usage: pump_sph.py GRIDS.npz OUTDIR turns_per_s seconds level_mm [--dx 1.0] [--sigma 0]"""
import taichi as ti, numpy as np, math, sys, time, json, pathlib
ap=[a for a in sys.argv[1:] if not a.startswith("--")]; op={a.split("=")[0][2:]:a.split("=")[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
G=np.load(ap[0]); out=pathlib.Path(ap[1]); out.mkdir(parents=True,exist_ok=True); rps,Tend,level=float(ap[2]),float(ap[3]),float(ap[4]); dx=float(op.get("dx",1.)); rim=float(op.get("rim",40.)); coh=float(op.get("coh",0.))
ti.init(arch=ti.metal,default_fp=ti.f32,random_seed=1)
CA,SA=math.cos(math.radians(35)),math.sin(math.radians(35)); AH=14.6; g=9810.
R=2.3*dx; h=R/2; c0=6000.; dt=.25*h/c0; V0=dx**3; al=float(op.get("alpha",.03)); kw=float(op.get("kw",4.)); Bp=c0*c0/7
# half space seen by a particle at distance d: kernel share and its derivative
def Wn(r):
    q=r/R; s=8/(math.pi*R**3); return s*np.where(q<=.5,6*(q**3-q**2)+1,np.where(q<1,2*(1-q)**3,0))
nd=256; dd=np.linspace(-R,R,nd); zz=np.linspace(0,R,2001); area=np.array([np.trapezoid(2*np.pi*np.sqrt(np.maximum(0,(np.linspace(z,R,400))**2-z*z))*Wn(np.linspace(z,R,400))*np.linspace(z,R,400)/np.maximum(np.sqrt(np.maximum((np.linspace(z,R,400))**2-z*z,1e-12)),1e-6),np.linspace(z,R,400)) for z in zz])
cum=np.concatenate([[0],np.cumsum((area[1:]+area[:-1])/2*np.diff(zz))]); half=cum[-1]; lam=np.where(dd>=0,half-np.interp(np.abs(dd),zz,cum),half+np.interp(np.abs(dd),zz,cum))/(2*half)
dlam=np.gradient(lam,dd); LT=ti.field(ti.f32,nd); LT.from_numpy(lam.astype(np.float32)); LD=ti.field(ti.f32,nd); LD.from_numpy(dlam.astype(np.float32))
SS=ti.field(ti.f32,G["S"].shape); SS.from_numpy(G["S"]); SB=ti.field(ti.f32,G["B"].shape); SB.from_numpy(G["B"]); ls=ti.Vector(list(map(float,G["ls"]))); lb=ti.Vector(list(map(float,G["lb"]))); vs,vb=float(G["vs"]),float(G["vb"])
# start: water at rest up to the level
def samp(F,lo,v,P):
    from numpy import floor
    u=(P-lo)/v-.5; i=np.clip(np.floor(u).astype(int),0,np.array(F.shape)-2); f=np.clip(u-i,0,1); r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): r=r+F[i[:,0]+a,i[:,1]+b,i[:,2]+c]*np.where(a,f[:,0],1-f[:,0])*np.where(b,f[:,1],1-f[:,1])*np.where(c,f[:,2],1-f[:,2])
    return r
X=np.stack(np.meshgrid(np.arange(-20+dx/2,120.2,dx),np.arange(-30+dx/2,35,dx),np.arange(dx/2,level,dx),indexing="ij"),-1).reshape(-1,3)
px=np.maximum(np.maximum(0-X[:,0],X[:,0]-100.213),0); py=np.maximum(np.maximum(-10-X[:,1],X[:,1]-15),0); X=X[np.hypot(px,py)<20-dx*.45]
q=X-[0,0,AH]; Q=np.c_[q[:,1],q@np.array([-SA,0,CA]),q@np.array([CA,0,SA])]; X=X[(samp(G["B"],G["lb"],vb,X)>.45*dx)&(samp(G["S"],G["ls"],vs,Q)>.45*dx)]
VV=None; phi0=0.; t00=0.
if "start" in op:
    Z=np.load(op["start"]); Z=Z[Z[:,3]==1]; q=Z[:,:3]-[0,0,AH]; sa=q@np.array([CA,0,SA]); rr=np.hypot(q[:,1],q@np.array([-SA,0,CA])); smin=float(op.get("smin",40)); Z=Z[(sa>smin)&(rr<22.9)]
    f=int(op.get("refine",1)); o=(np.arange(f)+.5)/f-.5; o=np.stack(np.meshgrid(o,o,o,indexing="ij"),-1).reshape(-1,3)*dx*f
    X=(Z[:,None,:3]+o[None]).reshape(-1,3); VV=np.repeat(Z[:,4:7],len(o),0) if Z.shape[1]>=7 else np.tile(np.array([CA,0,SA])*36*rps,(len(X),1)); phi0=float(op["phi0"]); t00=1.
N=len(X)
x=ti.Vector.field(3,ti.f32,N); v=ti.Vector.field(3,ti.f32,N); a=ti.Vector.field(3,ti.f32,N); rho=ti.field(ti.f32,N); pr=ti.field(ti.f32,N); st=ti.field(ti.i32,N); tag=ti.field(ti.i32,N); pt=ti.field(ti.i32,N); db=ti.field(ti.f32,N); ds=ti.field(ti.f32,N); nb=ti.Vector.field(3,ti.f32,N); ns=ti.Vector.field(3,ti.f32,N)
x.from_numpy(X.astype(np.float32)); st.fill(1)
if VV is not None: v.from_numpy(VV.astype(np.float32))
top="start" in op; lo=ti.Vector([20.,-62.,20.] if top else [-32.,-62.,-8.]); n=(int((150 if top else 204)/R)+1,int((120 if top else 136)/R)+1,int((95 if top else 140)/R)+1); CAP=48; gn=ti.field(ti.i32,n); gl=ti.field(ti.i32,n+(CAP,)); cnt=ti.field(ti.i32,16); ev=ti.Vector.field(4,ti.f32,40000)
print("particles",N,"= %.1f ml"%(N*V0/1000),"dt %.2e"%dt,"cells",n,flush=True)
@ti.func
def tri(F,sh,u):
    i=ti.floor(u).cast(ti.i32); r=ti.f32(6.)
    if i[0]>=0 and i[1]>=0 and i[2]>=0 and i[0]<sh[0]-1 and i[1]<sh[1]-1 and i[2]<sh[2]-1:
        f=u-i; r=0.
        for A in ti.static(range(2)):
            for B_ in ti.static(range(2)):
                for C in ti.static(range(2)): r+=F[i[0]+A,i[1]+B_,i[2]+C]*(f[0] if A else 1-f[0])*(f[1] if B_ else 1-f[1])*(f[2] if C else 1-f[2])
    return r
shB,shS=G["B"].shape,G["S"].shape
@ti.func
def sB(p): return tri(SB,shB,(p-lb)/vb-.5)
@ti.func
def sS(p): return tri(SS,shS,(p-ls)/vs-.5)
@ti.func
def toS(p,c,s):
    q=p-ti.Vector([0.,0.,AH]); y=q[1]; hh=-SA*q[0]+CA*q[2]; sa=CA*q[0]+SA*q[2]
    return ti.Vector([c*y+s*hh,-s*y+c*hh,sa])            # turned back by phi
@ti.func
def fromS(n0,c,s):
    y=c*n0[0]-s*n0[1]; hh=s*n0[0]+c*n0[1]; return ti.Vector([-SA*hh+CA*n0[2],y,CA*hh+SA*n0[2]])
@ti.func
def wall(p,w):
    q=p-ti.Vector([0.,0.,AH]); y=q[1]; hh=-SA*q[0]+CA*q[2]; vy=-w*hh; vh=w*y; return ti.Vector([-SA*vh,vy,CA*vh])
@ti.func
def cell(p): return ti.max(ti.Vector([0,0,0]),ti.min(ti.Vector([n[0]-1,n[1]-1,n[2]-1]),((p-lo)/R).cast(ti.i32)))
@ti.kernel
def build():
    gn.fill(0)
    for i in range(N):
        if st[i]>0:
            c=cell(x[i]); k=ti.atomic_add(gn[c],1)
            if k<CAP: gl[c,k]=i
@ti.func
def tab(T,d):
    u=(ti.min(ti.max(d,-R),R*.9999)+R)/(2*R)*(nd-1); i=ti.min(int(u),nd-2); f=u-i; return T[i]*(1-f)+T[i+1]*f
sW=8/(math.pi*R**3)
@ti.func
def Wk(r):
    q=r/R; w=0.
    if q<=.5: w=6*(q*q*q-q*q)+1
    elif q<1: w=2*(1-q)**3
    return sW*w
@ti.func
def dW(r):
    q=r/R; w=0.
    if q<=.5: w=6*(3*q*q-2*q)
    elif q<1: w=-6*(1-q)**2
    return sW*w/R
@ti.kernel
def dens(c:ti.f32,s:ti.f32):
    e=.2
    for i in range(N):
        if st[i]>0:
            p=x[i]; C=cell(p); r=V0*Wk(0.)
            for A in range(ti.max(0,C[0]-1),ti.min(n[0],C[0]+2)):
                for B_ in range(ti.max(0,C[1]-1),ti.min(n[1],C[1]+2)):
                    for D in range(ti.max(0,C[2]-1),ti.min(n[2],C[2]+2)):
                        for k in range(ti.min(gn[A,B_,D],CAP)):
                            j=gl[A,B_,D,k]
                            if j!=i:
                                d2=(p-x[j]).norm_sqr()
                                if d2<R*R: r+=V0*Wk(ti.sqrt(d2))
            d=sB(p); db[i]=d
            if d<R:
                gr=ti.Vector([sB(p+ti.Vector([e,0.,0.]))-sB(p-ti.Vector([e,0.,0.])),sB(p+ti.Vector([0.,e,0.]))-sB(p-ti.Vector([0.,e,0.])),sB(p+ti.Vector([0.,0.,e]))-sB(p-ti.Vector([0.,0.,e]))]); nb[i]=gr/(gr.norm()+1e-6); r+=tab(LT,d)
            q=toS(p,c,s); d=sS(q); ds[i]=d
            if d<R:
                gr=ti.Vector([sS(q+ti.Vector([e,0.,0.]))-sS(q-ti.Vector([e,0.,0.])),sS(q+ti.Vector([0.,e,0.]))-sS(q-ti.Vector([0.,e,0.])),sS(q+ti.Vector([0.,0.,e]))-sS(q-ti.Vector([0.,0.,e]))]); ns[i]=fromS(gr/(gr.norm()+1e-6),c,s); r+=tab(LT,d)
            rho[i]=r; pr[i]=ti.max(0.,Bp*(r**7-1))
@ti.kernel
def force(w:ti.f32):
    for i in range(N):
        if st[i]>0:
            p=x[i]; C=cell(p); ac=ti.Vector([0.,0.,-g]); pi=pr[i]/(rho[i]*rho[i]); vi=v[i]
            for A in range(ti.max(0,C[0]-1),ti.min(n[0],C[0]+2)):
                for B_ in range(ti.max(0,C[1]-1),ti.min(n[1],C[1]+2)):
                    for D in range(ti.max(0,C[2]-1),ti.min(n[2],C[2]+2)):
                        for k in range(ti.min(gn[A,B_,D],CAP)):
                            j=gl[A,B_,D,k]
                            if j!=i:
                                e=p-x[j]; d2=e.norm_sqr()
                                if d2<R*R and d2>1e-8:
                                    r=ti.sqrt(d2); gw=dW(r)*e/r; vd=(vi-v[j]).dot(e); f=pi+pr[j]/(rho[j]*rho[j])
                                    mu=h*vd/(d2+.01*h*h); f-=al*c0*mu*2/(rho[i]+rho[j])*(1. if vd<0 else .15)
                                    ac-=V0*f*gw
                                    if coh>0: ac-=coh*V0*Wk(r)*e/r
            if db[i]<R:
                ac-=(pi+pr[i])*tab(LD,db[i])*nb[i]
                if db[i]<dx: u=vi; ac-=kw*(u-u.dot(nb[i])*nb[i])
            if ds[i]<R:
                ac-=(pi+pr[i])*tab(LD,ds[i])*ns[i]
                if ds[i]<dx: u=vi-wall(p,w); ac-=kw*(u-u.dot(ns[i])*ns[i])
            a[i]=ac
@ti.kernel
def move(c:ti.f32,s:ti.f32,w:ti.f32,tt:ti.f32,dampv:ti.f32):
    e=.2; dm=.3*dx
    for i in range(N):
        if st[i]>0:
            v[i]+=dt*a[i]
            if dampv>0: v[i]=v[i]*(1-dampv)+dampv*ti.Vector([CA,0.,SA])*36.*rps
            sp=v[i].norm()
            if sp>2500.: v[i]*=2500./sp
            p=x[i]+dt*v[i]; d=sB(p)
            if d<dm:
                gr=ti.Vector([sB(p+ti.Vector([e,0.,0.]))-sB(p-ti.Vector([e,0.,0.])),sB(p+ti.Vector([0.,e,0.]))-sB(p-ti.Vector([0.,e,0.])),sB(p+ti.Vector([0.,0.,e]))-sB(p-ti.Vector([0.,0.,e]))]); m=gr/(gr.norm()+1e-6); p+=(dm-d)*m; vn=v[i].dot(m)
                if vn<0: v[i]-=vn*m
            q=toS(p,c,s); d=sS(q)
            if d<dm:
                gr=ti.Vector([sS(q+ti.Vector([e,0.,0.]))-sS(q-ti.Vector([e,0.,0.])),sS(q+ti.Vector([0.,e,0.]))-sS(q-ti.Vector([0.,e,0.])),sS(q+ti.Vector([0.,0.,e]))-sS(q-ti.Vector([0.,0.,e]))]); m=fromS(gr/(gr.norm()+1e-6),c,s); p+=(dm-d)*m; vn=(v[i]-wall(p,w)).dot(m)
                if vn<0: v[i]-=vn*m
            x[i]=p
            # where does the poured water go: 1 poured over the end, 2 reached the brook, 3 fell back beside bowl and brook
            sn=CA*p[0]+SA*(p[2]-AH); hq=-SA*p[0]+CA*(p[2]-AH); rq=ti.sqrt(p[1]*p[1]+hq*hq)
            if pt[i]==0 and sn>126. and rq<30. and p[2]>58.: pt[i]=1; ti.atomic_add(cnt[8],1)
            if pt[i]==1 and p[1]>25.2 and p[0]<98. and p[2]>41.: pt[i]=2; ti.atomic_add(cnt[9],1)
            if pt[i]==1 and p[2]<41. and p[1]<25.: 
                pt[i]=3
                if p[1]<-12.: ti.atomic_add(cnt[10],1)
                elif p[1]>18.: ti.atomic_add(cnt[12],1)
                else: ti.atomic_add(cnt[11],1)
            # outside the outline of the basin?
            qx=ti.max(ti.max(0.-p[0],p[0]-100.213),0.); qy=ti.max(ti.max(-10.-p[1],p[1]-15.),0.); ro=ti.sqrt(qx*qx+qy*qy)
            if ro>21.8 and st[i]==1:
                st[i]=2; ti.atomic_add(cnt[0],1); m=ti.atomic_add(cnt[4],1)
                if m<40000: ev[m]=ti.Vector([p[0],p[1],p[2],tt])
            if ro<20.0 and st[i]==2: st[i]=1; ti.atomic_add(cnt[0],-1)
            if p[2]<-3. or ro>45.: 
                if st[i]==1: ti.atomic_add(cnt[3],1)                # through the floor: would be a numerical leak
                st[i]=0
            if p[1]>25.3 and p[2]>37. and p[0]>30. and p[0]<60.: tag[i]=1
            if tag[i]==1 and p[0]<24.: tag[i]=0; ti.atomic_add(cnt[1],1)
            if tag[i]==1 and p[1]<24.5 and p[0]>25.: tag[i]=0; ti.atomic_add(cnt[2],1)      # over the lip of the brook
settle=float(op.get("settle",0)); phi=phi0; t=0.; k=0; log=[]; t0=time.time(); nst=int(round(.02/dt)); every=int(round(float(op.get("snap",.05))/.02)); cnt.fill(0); outw=[]
while t<Tend:
    w=-2*math.pi*rps*min(1.,(t+t00)/.3)
    for _ in range(nst):
        c,s=math.cos(phi),math.sin(phi); build(); dens(c,s); force(w); phi+=w*dt; c,s=math.cos(phi),math.sin(phi); move(c,s,w,t,(.05 if t<settle*.5 else .01) if t<settle else 0.); t+=dt
    k+=1; P=x.to_numpy(); S_=st.to_numpy(); C=cnt.to_numpy(); q=P-[0,0,AH]; sa=q@np.array([CA,0,SA]); hh=q@np.array([-SA,0,CA]); r=np.hypot(P[:,1],hh); up=(S_==1)&(r<23)&(P[:,2]>42)
    row=dict(t=round(t,3),turn=round(-phi/2/math.pi,2),out=float(C[0]*V0/1000),brook=float(C[1]*V0/1000),overlip=float(C[2]*V0/1000),leak=int(C[3]),lifted=float(up.sum()*V0/1000),vmax=float(np.linalg.norm(v.to_numpy(),axis=1)[S_>0].max()),rho99=float(np.percentile(rho.to_numpy()[S_>0],99)),over=int((gn.to_numpy()>CAP).sum()),poured=float(C[8]*V0/1000),tobrook=float(C[9]*V0/1000),miss_front=float(C[10]*V0/1000),miss_mid=float(C[11]*V0/1000),miss_corner=float(C[12]*V0/1000)); log.append(row)
    if k%every==0: np.save(out/f"p{k:04d}.npy",np.c_[P,S_,v.to_numpy()].astype(np.float32)); json.dump(dict(rps=rps,dx=dx,N=N,rows=log),open(out/"log.json","w")); print(row,"%.0f s"%(time.time()-t0),flush=True)
json.dump(dict(rps=rps,dx=dx,N=N,rows=log),open(out/"log.json","w"))
np.save(out/"events.npy",ev.to_numpy()[:min(40000,int(cnt.to_numpy()[4]))])
