"""Round heat model of the tea light on a felt pad in a dry cockpit: wax with melting, cup, felt, air, printed skin and wall, lake below, flame and coil above.
Taken over unchanged from the heat study (first class: base model, second class: felt pad, ring, shading by the cup rim). All values are calculated.
z = 0 is the inside of the floor. Lengths in mm in the interface, SI inside."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
SG=5.67e-8
VOID,WAX,AL,H2O,PLA,GAP=range(6)
D=dict(skin=1.4, film=0.5, bath=8.0, r_tub=27.0, wall=1.24, z_deck=17.0, r_out=48.0, wax=13.0, cup_h=16.0, cup_d=39.0,
       Q=1.6, foot=.25, back=.3, P=38.0, Lf=30.0, chi=.17, zf=None, Tw=25.0, Ta=30.0, Tcav=None, hlake=300.0, hair=1.0, sun=0.0, asun=.3, eps=.9, rh=.5,
       kpla=.17, kw=1.5, conv=3.0, T0=None, minutes=30.0, dt=15.0, under='lake', Wcoil=0.4, zcoil=28.0, wl=0.0, efoil=.05, afoil=.12, foil=0.0, bubble=0.0, airfilm=False)
def lay(*parts):
    e=[0.0]
    for w,h in parts:
        n=max(1,int(round(w/h))); e+=list(e[-1]+np.arange(1,n+1)*w/n)
    return np.array(e)
class M:
    def __init__(s,**k):
        p=s.p=dict(D); p.update(k); q=lambda n:p[n]
        rc=q('cup_d')/2; al=.15
        re=lay((rc-al,.8),(al,al),(q('r_tub')-rc,.75),(q('wall'),.62),(q('r_out')-q('r_tub')-q('wall'),1.3))
        # vertical edges: every special height is an edge
        f=q('film'); marks=sorted({0.0,f,f+al,f+al+q('wax'),f+q('cup_h'),q('z_deck')-q('wall'),q('z_deck'),*( [q('bath')] if q('bath')>0 else [])})
        ze=[-q('skin'),-q('skin')*2/3,-q('skin')/3,0.0]
        for a,b in zip(marks[:-1],marks[1:]):
            if b-a<1e-6: continue
            n=max(1,int(round((b-a)/.7))) if b-a>.2 else 1
            if a==0.0 and b==f: n=max(2,n)
            ze+=list(a+np.arange(1,n+1)*(b-a)/n)
        ze=np.array(ze); s.re,s.ze=re/1e3,ze/1e3
        r=(re[1:]+re[:-1])/2; z=(ze[1:]+ze[:-1])/2; s.r,s.z=r/1e3,z/1e3
        nr,nz=len(r),len(z); s.sh=(nr,nz); R,Z=np.meshgrid(r,z,indexing='ij')
        m=np.zeros((nr,nz),int); rt=q('r_tub'); zd=q('z_deck'); w=q('wall')
        m[(R>rc)&(R<rt)&(Z>0)&(Z<q('bath'))]=H2O
        under=(R<rc)&(Z>0)&(Z<f)
        m[under]=H2O if (q('bath')>f and not p['airfilm']) else GAP
        if p['bubble']>0: m[under&(R<p['bubble'])]=GAP
        m[(R<rc)&(Z>f)&(Z<f+al)]=AL
        m[(R>rc-al)&(R<rc)&(Z>f)&(Z<f+q('cup_h'))]=AL
        m[(R<rc-al)&(Z>f+al)&(Z<f+al+q('wax'))]=WAX
        m[(Z<0)&(R<rt+w)]=PLA
        m[(R>rt)&(R<rt+w)&(Z>0)&(Z<zd)]=PLA
        m[(R>rt)&(Z>zd-w)&(Z<zd)]=PLA
        m[(Z<0)]=PLA
        s.m=m; s.R,s.Z=R,Z
        # open air or cavity of the hull
        s.cav=(m==VOID)&(R>rt+w)&(Z>0)&(Z<zd-w)
        s.zfb=(f+al+q('wax')+4) if p['zf'] is None else p['zf']
        s.lam=q('chi')*q('P')/(q('Lf')/1e3)/(4*np.pi)
        T0=p['T0'] if p['T0'] is not None else p['Ta']
        s.T=np.full(m.shape,float(T0)); s.T[m==PLA]=min(T0,p['Ta']); s.t=0.0; s.hist=[]
        s.dr=np.diff(s.re); s.dz=np.diff(s.ze)
        s.Az=np.pi*(s.re[1:]**2-s.re[:-1]**2); s.V=s.Az[:,None]*s.dz[None,:]
        s.idx=-np.ones(m.shape,int); s.act=m!=VOID; s.idx[s.act]=np.arange(s.act.sum()); s.n=s.act.sum()
    # radiation of the flame (upright line source) on faces, W/m2
    def on_vertical(s,r,z):
        a=s.zfb/1e3-z; b=a+s.p['Lf']/1e3; F=lambda u:u/(r*r*np.hypot(r,u)); c=(s.zfb+s.p['zcoil'])/1e3-z; return s.p['chi']*s.p['P']/(s.p['Lf']/1e3)/(4*np.pi)*r*(F(b)-F(a))+s.p['Wcoil']/4/np.pi*r/np.hypot(r,c)**3
    def on_level(s,r,z):
        a=max(s.zfb/1e3-z,0); b=max(s.zfb/1e3-z+s.p['Lf']/1e3,0); c=max((s.zfb+s.p['zcoil'])/1e3-z,0); return s.p['chi']*s.p['P']/(s.p['Lf']/1e3)/(4*np.pi)*(1/np.hypot(r,a)-1/np.hypot(r,b))+s.p['Wcoil']/4/np.pi*c/np.hypot(r,c)**3
    def props(s):
        T,m,p=s.T,s.m,s.p; k=np.zeros_like(T); c=np.zeros_like(T)
        w=m==WAX; x=np.clip((T-52)/5,0,1)
        k[w]=(.23*(1-x)+.15*p['conv']*x)[w]; c[w]=(870*2200.+870*2.0e5/5*((T>52)&(T<57)))[w]
        k[m==AL]=200; c[m==AL]=2700*900; k[m==H2O]=.61*p['kw']; c[m==H2O]=4.18e6
        k[m==PLA]=p['kpla']; c[m==PLA]=1240*1800; k[m==GAP]=.03; c[m==GAP]=1200
        return k,c
    def step(s,dt,back=None):
        p,m=s.p,s.m; nr,nz=s.sh; k,c=s.props(); back=p['back'] if back is None else back
        T=s.T; Tcav=p['Tcav'] if p['Tcav'] is not None else (p['Ta']+p['Tw'])/2+3
        I,J,V=[],[],[]; dg=np.zeros(s.n); b=np.zeros(s.n); id=s.idx
        C=(c*s.V)[s.act]/dt; dg+=C; b+=C*T[s.act]
        # conduction
        for ax in (0,1):
            a=(slice(0,-1),slice(None)) if ax==0 else (slice(None),slice(0,-1)); d=(slice(1,None),slice(None)) if ax==0 else (slice(None),slice(1,None))
            ok=s.act[a]&s.act[d]
            if ax==0:
                g=2*np.pi*s.re[1:-1,None]*s.dz[None,:]/(s.dr[:-1,None]/2/np.maximum(k[a],1e-9)+s.dr[1:,None]/2/np.maximum(k[d],1e-9))
            else:
                g=s.Az[:,None]/(s.dz[None,:-1]/2/np.maximum(k[a],1e-9)+s.dz[None,1:]/2/np.maximum(k[d],1e-9))
            i,j,G=id[a][ok],id[d][ok],g[ok]
            I+=[i,j]; J+=[j,i]; V+=[-G,-G]; np.add.at(dg,i,G); np.add.at(dg,j,G)
        # surfaces
        top_wax=[]
        def surf(i,j,A,face,kind,rf,zf):
            """heat exchange of one face; surface resistance of half a cell is included"""
            n=id[i,j]; Ts=T[i,j]; mat=m[i,j]; q=0.0
            half=(s.dr[i] if face in('+r','-r') else s.dz[j])/2/k[i,j]
            if kind=='lake':
                if p['under']=='lake': h,Tx=p['hlake'],p['Tw']
                elif p['under']=='air': h,Tx=12.,p['Ta']
                else: h,Tx=p['under']
            elif kind=='cav' and face=='+r' and zf*1e3<p['wl']: h,Tx=p['hlake'],p['Tw']
            elif kind=='cav': h,Tx=3.0+.9*SG*4*(300+5)**3*.9,Tcav
            else:
                dT=max(abs(Ts-p['Ta']),.5); hc=p['hair']*1.32*(dT/.03)**.25
                e=.1 if mat==AL else (p['efoil'] if (p['foil'] and mat==PLA and s.r[i]<s.p['r_tub']/1e3+p['foil']/1e3) else p['eps'])
                hr=e*SG*4*((Ts+p['Ta'])/2+273)**3; h,Tx=hc+hr,p['Ta']
                a=e if mat!=AL else .15
                if p['foil'] and e==p['efoil']: a=p['afoil']
                if face=='+z': fl=s.on_level(rf,zf)
                elif face=='-r': fl=s.on_vertical(rf,zf)
                else: fl=0
                if mat==WAX: fl=0
                asu=p['asun'] if mat==PLA else (.5 if mat==H2O else .15)
                q=a*fl+(asu*p['sun'] if face=='+z' else asu*p['sun']*.4 if face=='-r' else 0)
                if mat==H2O:   # evaporation
                    rv=lambda t:611*np.exp(17.27*t/(t+237.3))/461.5/(t+273)
                    ev=hc/(1.17*1006*.9)*(rv(Ts)-p['rh']*rv(p['Ta']))*2.42e6
                    q-=max(ev,0)*.5; h+=max(ev,0)*.5/max(Ts-p['Ta'],1)   # half implicit
                    s.evap+=max(ev,0)/2.42e6*A*1e3
            U=1/(1/h+half); share=1-U*half if h>0 else 1   # flux enters at the surface node
            G=U*A; dg[n]+=G; b[n]+=G*Tx+q*A*(1/half)/(h+1/half)
        s.evap=0.0
        for i in range(nr):
            for j in range(nz):
                if not s.act[i,j]: continue
                if j==0: surf(i,j,s.Az[i],'-z','lake',s.r[i],s.ze[0])
                if j==nz-1 or not s.act[i,j+1]: surf(i,j,s.Az[i],'+z','cav' if j<nz-1 and s.cav[i,j+1] else 'open',s.r[i],s.ze[j+1])
                if j>0 and not s.act[i,j-1]: surf(i,j,s.Az[i],'-z','cav' if s.cav[i,j-1] else 'open',s.r[i],s.ze[j])
                if i<nr-1 and not s.act[i+1,j]: surf(i,j,2*np.pi*s.re[i+1]*s.dz[j],'+r','cav' if s.cav[i+1,j] else 'open',s.re[i+1],s.z[j])
                if i>0 and not s.act[i-1,j]: surf(i,j,2*np.pi*s.re[i]*s.dz[j],'-r','cav' if s.cav[i-1,j] else 'open',s.re[i],s.z[j])
        # flame on the wax
        js=np.where((m[0]==WAX))[0]
        if len(js):
            jt=js[-1]; w=np.where(m[:,jt]==WAX)[0]; g=np.exp(-s.r[w]**2/2/6e-3**2)*s.Az[w]; g/=g.sum()
            b[id[w,jt]]+=p['Q']*(1-p['foot'])*g+back*s.Az[w]/s.Az[w].sum()
            jb=js[0]-1; w2=np.where(s.r<5e-3)[0]; b[id[w2,jb]]+=p['Q']*p['foot']*s.Az[w2]/s.Az[w2].sum()
        A=sp.csc_matrix((np.concatenate(V+[dg]),(np.concatenate(I+[np.arange(s.n)]),np.concatenate(J+[np.arange(s.n)]))),shape=(s.n,s.n))
        s.T=T.copy(); s.T[s.act]=sl.spsolve(A,b); s.t+=dt
    def look(s):
        T,m,p=s.T,s.m,s.p; P=m==PLA; r,z=s.R,s.Z; rt=p['r_tub']; rc=p['cup_d']/2; f=p['film']
        o={}; mx=lambda k:float(T[k].max()) if k.any() else np.nan
        o['floor']=mx(P&(z<0)&(r<rt)); o['wall']=mx(P&(z>0)&(r<rt+p['wall'])&(z<p['z_deck']-p['wall'])); o['edge']=mx(P&(z>p['z_deck']-p['wall'])&(r<rt+p['wall'])); o['deck']=mx(P&(z>p['z_deck']-p['wall'])&(r>rt+p['wall']))
        o['pla']=mx(P); o['bath']=float((T*s.V)[m==H2O].sum()/s.V[m==H2O].sum()) if (m==H2O).any() else np.nan; o['bathmax']=mx(m==H2O)
        w=m==AL; o['cupbase']=mx(w&(z<f+.15)); o['cupwet']=mx(w&(r>rc-.15)&(z<max(p['bath'],3))); o['cuprim']=float(T[w][np.argmax(z[w])])
        W=m==WAX; jt=np.where(m[0]==WAX)[0][-1]; tp=T[:,jt][m[:,jt]==WAX]; rr=s.r[m[:,jt]==WAX]*1e3
        o['w10']=float(np.interp(10,rr,tp)); o['wrim']=float(tp[-1]); o['waxmean']=float((T*s.V)[W].sum()/s.V[W].sum()); o['molten']=float(s.V[W&(T>55)].sum()/s.V[W].sum()); o['pool']=float(np.interp(-55,-tp,rr)) if tp.max()>55 else 0.
        o['evap_g_h']=s.evap*3600; return o
    def run(s,minutes=None,back=None,dt=None,log=None):
        minutes=minutes or s.p['minutes']; dt=dt or s.p['dt']; n=int(round(minutes*60/dt))
        for i in range(n):
            s.step(dt,back)
            if log and (i+1)%log==0: s.hist.append((s.t,s.look()))
        return s.look()
KEYS=('floor','wall','edge','deck','bath','cupbase','cupwet','cuprim','w10','wrim','waxmean','molten','pool','evap_g_h')
def head(): print(f"{'':62s}"+' '.join(f'{k[:7]:>7s}' for k in KEYS))
def show(n,o): print(f'{n:62s}'+' '.join(f"{o[k]*(100 if k=='molten' else 1):7.1f}" for k in KEYS),flush=True)


FELT,AIR=6,7
DF=dict(bath=0.,film=6.,skin=1.4,r_tub=30.,r_out=40.,z_deck=18.,pad=16.5,frac=1.,ring=0.,ring_h=3.,kfelt=.05,cfelt=2.5e5,kair=.06,hrest=80.)
class F(M):
    def __init__(s,**k):
        q={**DF,**k}; ex={n:q.pop(n) for n in ('pad','frac','ring','ring_h','kfelt','cfelt','kair','hrest')}
        super().__init__(**q); p=s.p; p.update(ex); m,R,Z=s.m,s.R,s.Z; rc=p['cup_d']/2; f=p['film']
        if p['pad']>0: m[(m==GAP)&(R<p['pad'])]=FELT
        if p['ring']>0: m[(Z>0)&(Z<p['ring_h'])&(R>p['ring'])&(R<p['ring']+1.24)]=PLA
        top=min(p['z_deck'],f+p['cup_h']); m[(m==VOID)&(R>rc)&(R<p['r_tub'])&(Z>0)&(Z<top)]=AIR
        s.reidx(); s.faces()
    def reidx(s):
        s.act=s.m!=VOID; s.idx=-np.ones(s.m.shape,int); s.idx[s.act]=np.arange(s.act.sum()); s.n=int(s.act.sum())
    def view(s,r,z,face):
        """flux per W radiated of flame line and of coil on a face, with the cup rim as a shade"""
        zf,L=s.zfb,s.p['Lf']; zs=zf+(np.arange(12)+.5)/12*L; rc=s.p['cup_d']/2; zr=s.p['film']+s.p['cup_h']
        def one(h):
            if r>rc and z+(h-z)*(r-rc)/r<zr: return 0.
            d2=r*r+(h-z)**2; c=(r if face=='-r' else max(h-z,0.))/np.sqrt(d2); return c/(4*np.pi*d2*1e-6)
        return float(np.mean([one(h) for h in zs])),one(zf+s.p['zcoil'])
    def faces(s):
        nr,nz=s.sh; m=s.m; A=[]; B=[]
        for i in range(nr):
            for j in range(nz):
                if not s.act[i,j]: continue
                for face,ii,jj,ar,rf,zf in (('-z',i,j-1,s.Az[i],s.r[i],s.ze[j]),('+z',i,j+1,s.Az[i],s.r[i],s.ze[j+1]),('-r',i-1,j,2*np.pi*s.re[i]*s.dz[j],s.re[i],s.z[j]),('+r',i+1,j,2*np.pi*s.re[i+1]*s.dz[j],s.re[i+1],s.z[j])):
                    if ii<0 or ii>=nr: continue
                    ins=0<=jj<nz; nb=m[ii,jj] if ins else VOID; mat=m[i,j]; half=(s.dz[j] if 'z' in face else s.dr[i])/2; dz2=0.
                    if ins and nb!=VOID and nb!=AIR: continue
                    v=(0.,0.)
                    if mat in(PLA,AL) and face in('+z','-r'): v=s.view(rf*1e3,zf*1e3,face)
                    if nb==AIR:
                        if mat==PLA and v[0]+v[1]>0: B.append((i,j,ii,jj,ar,half,(s.dz[jj] if 'z' in face else s.dr[ii])/2,*v,face=='+z'))
                        continue
                    kind=0 if j==0 and face=='-z' else 1 if ins and s.cav[ii,jj] else 2
                    if kind==1 and face=='+r' and zf*1e3<s.p['wl']: kind=0
                    foil=bool(s.p['foil']) and mat==PLA and kind==2 and rf*1e3<s.p['r_tub']+s.p['foil']
                    if mat==WAX: v=(0.,0.)
                    A.append((i,j,ar,half,kind,mat,foil,*v,{'+z':1.,'-r':.4}.get(face,0.)))
        s.A=[np.array(x) for x in zip(*A)]; s.B=[np.array(x) for x in zip(*B)] if B else None
    def props(s):
        k,c=super().props(); p=s.p
        a=p['frac']; w=s.m==FELT; k[w]=a*p['kfelt']+(1-a)*.03; c[w]=p['cfelt']*a+1200; k[s.m==AIR]=p['kair']; c[s.m==AIR]=1200; return k,c
    def step(s,dt,back=None):
        p,m,T,id=s.p,s.m,s.T,s.idx; k,c=s.props(); back=p['back']; I,J,V=[],[],[]
        C=(c*s.V)[s.act]/dt; dg=C.copy(); b=C*T[s.act]
        for ax in (0,1):
            a=(slice(0,-1),slice(None)) if ax==0 else (slice(None),slice(0,-1)); d=(slice(1,None),slice(None)) if ax==0 else (slice(None),slice(1,None)); ok=s.act[a]&s.act[d]
            if ax==0: g=2*np.pi*s.re[1:-1,None]*s.dz[None,:]/(s.dr[:-1,None]/2/np.maximum(k[a],1e-9)+s.dr[1:,None]/2/np.maximum(k[d],1e-9))
            else: g=s.Az[:,None]/(s.dz[None,:-1]/2/np.maximum(k[a],1e-9)+s.dz[None,1:]/2/np.maximum(k[d],1e-9))
            i,j,G=id[a][ok],id[d][ok],g[ok]; I+=[i,j]; J+=[j,i]; V+=[-G,-G]; np.add.at(dg,i,G); np.add.at(dg,j,G)
        i,j,ar,hf,kind,mat,foil,v1,v2,su=s.A; Ts=T[i,j]; hs=hf/k[i,j]; Wf=p['chi']*p['P']; sh=p['afoil'] if p['foil'] else p['eps']
        Tcav=p['Tcav'] if p['Tcav'] is not None else (p['Ta']+p['Tw'])/2+3
        u={'lake':(p['hlake'],p['Tw']),'air':(12.,p['Ta']),'table':(2.5,p['Ta'])}[p['under']]
        hc=p['hair']*1.32*(np.maximum(np.abs(Ts-p['Ta']),.5)/.03)**.25; e=np.where(mat==AL,.1,np.where(foil,p['efoil'],np.where(mat==AIR,0.,p['eps'])))
        h=hc+e*SG*4*((Ts+p['Ta'])/2+273)**3; Tx=np.full(len(i),float(p['Ta'])); h=np.where(kind==0,u[0],np.where(kind==1,3+.9*SG*4*305**3*.9,h)); Tx=np.where(kind==0,u[1],np.where(kind==1,Tcav,Tx))
        ab=np.where(mat==AL,.15,np.where(foil,p['afoil'],p['eps'])); asu=np.where(mat==PLA,np.where(foil,.15,p['asun']),.15)*(mat!=AIR)
        q=np.where(kind==2,ab*(Wf*v1+p['Wcoil']*v2)+asu*p['sun']*su,0.)
        U=1/(1/h+hs); n=id[i,j]; np.add.at(dg,n,U*ar); np.add.at(b,n,U*ar*Tx+q*ar/(1+h*hs))
        if s.B:
            bi,bj,ai,aj,bar,h1,h2,w1,w2,up=s.B; ab2=p['afoil'] if p['foil'] else p['eps']; asb=.15 if p['foil'] else p['asun']
            qb=ab2*(Wf*w1+p['Wcoil']*w2)+asb*p['sun']*np.where(up,1.,.4); Ra,Rb=h1/k[bi,bj],h2/k[ai,aj]; x=Rb/(Ra+Rb)
            np.add.at(b,id[bi,bj],qb*bar*x); np.add.at(b,id[ai,aj],qb*bar*(1-x))
        jt=np.where(m[0]==WAX)[0]; wj=np.where(m[:,jt[-1]]==WAX)[0]; g=np.exp(-s.r[wj]**2/2/6e-3**2)*s.Az[wj]; g/=g.sum(); b[id[wj,jt[-1]]]+=p['Q']*(1-p['foot'])*g+back*s.Az[wj]/s.Az[wj].sum()
        w2_=np.where(s.r<5e-3)[0]; b[id[w2_,jt[0]-1]]+=p['Q']*p['foot']*s.Az[w2_]/s.Az[w2_].sum()
        M_=sp.csc_matrix((np.concatenate(V+[dg]),(np.concatenate(I+[np.arange(s.n)]),np.concatenate(J+[np.arange(s.n)]))),shape=(s.n,s.n))
        s.T=T.copy(); s.T[s.act]=sl.spsolve(M_,b); s.t+=dt
        s.Tsf=(h*Tx+q+s.T[i,j]/hs)/(h+1/hs)
        if s.B: s.Tsb=(qb+s.T[bi,bj]/Ra+s.T[ai,aj]/Rb)/(1/Ra+1/Rb)
    def look(s):
        T,m,p,r,z=s.T,s.m,s.p,s.R,s.Z; P=m==PLA; rt=p['r_tub']; f=p['film']; mx=lambda k:float(T[k].max()) if k.any() else np.nan
        S=T.copy(); np.maximum.at(S,(s.A[0],s.A[1]),np.where(s.A[5]==PLA,s.Tsf,-99))
        if s.B: np.maximum.at(S,(s.B[0],s.B[1]),s.Tsb)
        ms=lambda k:float(S[k].max()) if k.any() else np.nan; W=m==WAX; top=T[:,np.where(m[0]==WAX)[0][-1]]; w=m[:,np.where(m[0]==WAX)[0][-1]]==WAX; rr=s.r[w]*1e3; tp=top[w]
        return dict(floor=ms(P&(z<0)&(r<rt)),ring=ms(P&(z>0)&(r<rt-2)),wall=ms(P&(z>0)&(r>rt)&(r<rt+p['wall'])&(z<p['z_deck']-p['wall'])),edge=ms(P&(z>p['z_deck']-p['wall'])&(r>rt)),
            felt=mx(m==FELT),glue=float(T[(m==FELT)&(z<f/6)].max()) if (m==FELT).any() else np.nan,cup=mx((m==AL)&(z<f+.15)),cuprim=float(T[m==AL][np.argmax(z[m==AL])]),
            wax=float((T*s.V)[W].sum()/s.V[W].sum()),waxmax=mx(W),w10=float(np.interp(10,rr,tp)),wrim=float(tp[-1]),pool=float(np.interp(-55,-tp,rr)) if tp.max()>55 else 0.)
KEYS=('floor','ring','wall','edge','felt','glue','cup','cuprim','wax','waxmax','w10','wrim','pool')
DRY=dict(back=2.5,Wcoil=6.,hlake=80.)
