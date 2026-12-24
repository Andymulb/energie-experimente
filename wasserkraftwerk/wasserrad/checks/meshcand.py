# generate gears by rack cutting (true undercut included), thin the teeth for backlash, check transmission error like for the original
import math, numpy as np
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
def gear(m,z,al,x,thin,ha=1.0,hf=1.25,nstep=60):
    a=math.radians(al); r=m*z/2; ra=r+m*(ha+x)
    blank=Point(0,0).buffer(ra,quad_segs=400)
    # rack cutter: teeth cut the gaps; reference line at distance r+x*m from the gear centre; cutter tooth thickness at ref line pi*m/2+thin
    p=math.pi*m; hc=hf*m; ht=(ha+0.3)*m+abs(x)*m
    half=p/4+thin/2
    tooth=Polygon([(-half+hc*math.tan(a),-hc),(half-hc*math.tan(a),-hc),(half+ht*math.tan(a),ht),(-half-ht*math.tan(a),ht)])
    cut=[]
    span=1.6*m*4
    n=int(2*nstep)
    ph=np.linspace(-1.15*math.pi*3/z*1.4,1.15*math.pi*3/z*1.4,n)
    for f in ph:
        t=translate(tooth,f*r,r+x*m)        # rack moves as the gear rolls
        cut.append(rotate(t,math.degrees(f),origin=(0,0)))
    gap=unary_union(cut)
    g=blank.difference(unary_union([rotate(gap,360*k/z,origin=(0,0)) for k in range(z)]))
    return g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area)
def TE(P,G,z1,z2,a,tol=1e-3,N=33):
    def ov(p1,p2): return rotate(G,math.degrees(p2),origin=(0,0)).intersection(translate(rotate(P,math.degrees(p1),origin=(0,0)),a,0)).area
    g0=None
    for k in np.linspace(0,2*math.pi/z2,120):
        if ov(0,k)<tol: g0=k;break
    if g0 is None: return None
    res=[]; guess=g0; ph=np.linspace(0,2*math.pi/z1,N)
    for p1 in ph:
        step=math.radians(.03); best=None
        for k in range(0,150):
            for s in (1,-1):
                if ov(p1,guess+s*k*step)<tol: best=guess+s*k*step;break
            if best is not None:break
        if best is None: return 'jams at %.1f deg'%math.degrees(p1)
        lim=[]
        for s in (1,-1):
            hi=best
            while ov(p1,hi)<tol and abs(hi-best)<2*math.pi/z2: hi+=s*step
            lo=hi-s*step
            for _ in range(13):
                mid=(lo+hi)/2
                if ov(p1,mid)<tol: lo=mid
                else: hi=mid
            lim.append(lo)
        res.append((p1,min(lim),max(lim))); guess=(min(lim)+max(lim))/2-(ph[1]-ph[0])*z1/z2
    r=np.array(res); ideal=-r[:,0]*z1/z2
    e=np.degrees(r[:,1]-ideal); play=np.degrees(r[:,2]-r[:,1])
    return dict(te_pp_deg=round(float(np.ptp(e)),4),play_deg=(round(float(play.min()),3),round(float(play.max()),3)))
if __name__=='__main__':
    for nm,m,z1,z2,al,x1,x2,thin,das in (('m1.25 12/72 20deg x.3',1.25,12,72,20,.3,-.3,.10,(0,.1,.3,.5,.8)),('m1.25 12/72 25deg x0',1.25,12,72,25,0,0,.10,(0,.1,.3,.5)),('m2 8/30 20deg x0 (textbook, undercut)',2,8,30,20,0,0,.10,(0,.3,.6)),('m1.0 12/72 20 x.3',1.0,12,72,20,.3,-.3,.10,(0,.3,.5))):
        P=gear(m,z1,al,x1,thin); G=gear(m,z2,al,x2,thin); a0=m*(z1+z2)/2
        print(nm,'pinion area %.1f gear area %.1f'%(P.area,G.area))
        for d in das: print('   centre distance %.2f (+%.1f):'%(a0+d,d),TE(P,G,z1,z2,a0+d))
