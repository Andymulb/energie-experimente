"""is a region of a part solid as sliced? Reads the G-code: every line with its true width, compared with the section of the part, layer by layer. Sparse infill does not count as material.
usage: solid.py PART.stl SLICE_DIR "x0,x1,y0,y1,z0,z1" [picture.png z]      region in mm; x and y from the middle of the part (its box, as it lies on the bed), z from the bed.
The part is found on the plate by its outline and size, any quarter turn. Prints the open area per layer (gaps under 0.12 mm width do not count) and the largest gaps."""
import sys, math, pathlib, numpy as np, trimesh, shapely
from shapely.geometry import box, Polygon, Point
from shapely import affinity as sa
def parse(f,kmax=10**9):
    """extrusions: layer, object, feature, width, x0, y0, x1, y1"""
    x=y=0.; feat=''; w=.42; k=-1; obj=-1; S=[]
    for l in open(f,errors='ignore'):
        if l[0]==';':
            if l.startswith('; FEATURE: '): feat=l[11:].strip()
            elif l.startswith('; LINE_WIDTH: '): w=float(l[14:])
            elif l.startswith('; CHANGE_LAYER'):
                k+=1
                if k>kmax: break
            elif l.startswith('; start printing object, unique label id: '): obj=int(l[42:])
            continue
        c=l[:3]
        if c not in ('G0 ','G1 ','G2 ','G3 '): continue
        p={}
        for t in l.split(';')[0].split()[1:]:
            try: p[t[0]]=float(t[1:])
            except ValueError: pass
        nx,ny=p.get('X',x),p.get('Y',y)
        if p.get('E',0)>0 and ('X' in p or 'Y' in p) and k>=0:
            if c in('G2 ','G3 '):
                cx,cy=x+p.get('I',0),y+p.get('J',0); r=math.hypot(x-cx,y-cy); a0=math.atan2(y-cy,x-cx); s=1 if c=='G3 ' else -1; da=((math.atan2(ny-cy,nx-cx)-a0)*s)%(2*math.pi) or 2*math.pi; n=max(2,int(da/math.radians(5))+1); q=[(cx+r*math.cos(a0+s*da*i/n),cy+r*math.sin(a0+s*da*i/n)) for i in range(1,n)]+[(nx,ny)]; u,v=x,y
                for a,b in q: S.append((k,obj,feat,w,u,v,a,b)); u,v=a,b
            else: S.append((k,obj,feat,w,x,y,nx,ny))
        x,y=nx,ny
    return S
class Sliced:
    """a part on a sliced plate: section(z) and lines(layer), both in the frame of the part (middle of its box at 0, z 0 = bed)"""
    def __init__(s,part,folder):
        s.m=trimesh.load(part,force='mesh'); s.m.apply_translation([-s.m.bounds.mean(0)[0],-s.m.bounds.mean(0)[1],-s.m.bounds[0][2]]); S=parse(pathlib.Path(folder)/'plate_1.gcode'); O={}
        for q in S:
            if q[2] not in('Brim','Skirt','Custom','Undefined'): O.setdefault(q[1],[]).append(q)
        best=None; f0=s.section(.5); fb=f0.bounds; g=(fb[2]-fb[0],fb[3]-fb[1]); h=round(s.m.bounds[1][2]/.2)
        for o,q in O.items():
            a=np.array([v[4:] for v in q if v[0]<=2]).reshape(-1,2)
            if not len(a): continue
            e=np.ptp(a,axis=0)+.42; top=max(v[0] for v in q)+1
            for t in (0,1): err=max(abs(e[0]-g[t]),abs(e[1]-g[1-t]))+.2*abs(top-h); best=min(best or (9e9,),(err,o,t),key=lambda v:v[0])
        s.err,s.obj,quarter=best; q=O[s.obj]; a=np.array([v[4:] for v in q if v[0]<=2]).reshape(-1,2); c=(a.min(0)+a.max(0))/2; K=min(12,h-1); fit=[]
        for rot in ((0,180) if not quarter else (90,270)):
            b=sa.rotate(f0,rot,origin=(0,0)).bounds; off=(c[0]-(b[0]+b[2])/2,c[1]-(b[1]+b[3])/2); d=sum(sa.translate(sa.rotate(s.section((k+.5)*.2),rot,origin=(0,0)),*off).symmetric_difference(s.union([v for v in q if v[0]==k and v[2]!='Sparse infill'],0)).area for k in (3,K,h//2)); fit.append((d,rot,off))
        _,s.rot,s.off=min(fit); r=math.radians(-s.rot); C,D=math.cos(r),math.sin(r); s.L={}
        for v in q: P=[((v[i]-s.off[0])*C-(v[i+1]-s.off[1])*D,(v[i]-s.off[0])*D+(v[i+1]-s.off[1])*C) for i in (4,6)]; s.L.setdefault(v[0],[]).append((v[2],v[3],*P[0],*P[1]))
        s.top=h
    def section(s,z):
        t=s.m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); a=Polygon()
        for g in sorted((Polygon(np.asarray(q)[:,:2]).buffer(0) for q in t.discrete if len(q)>3),key=lambda p:-p.area) if t is not None else []: a=a.symmetric_difference(g)
        return a
    @staticmethod
    def union(L,extra=.02):
        n=len(L[0])-4 if L else 0; return shapely.unary_union([shapely.LineString([v[n:n+2],v[n+2:n+4]]).buffer(v[n-1]/2+extra,quad_segs=4) if math.hypot(v[n]-v[n+2],v[n+1]-v[n+3])>1e-6 else Point(v[n:n+2]).buffer(v[n-1]/2) for v in L])
    def open(s,k,reg):
        """open spots of layer k in the box reg = x0,x1,y0,y1"""
        b=box(reg[0],reg[2],reg[1],reg[3]); a=s.section((k+.5)*.2).intersection(b); v=a.difference(s.union([q for q in s.L.get(k,[]) if q[0]!='Sparse infill'])).buffer(-.06).buffer(.06); return a.area,[g for g in getattr(v,'geoms',[v]) if g.area>.05]
def picture(P,z,reg,out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; C={'Outer wall':'#e67e22','Inner wall':'#f1c40f','Internal solid infill':'#8e44ad','Bottom surface':'#5b7fc0','Top surface':'#e74c3c','Sparse infill':'#c0392b','Floating vertical shell':'#7ed27e','Gap infill':'#34495e','Overhang wall':'#d35400','Bridge':'#1abc9c'}
    f,ax=plt.subplots(figsize=(9,9*min(1.4,max(.35,(reg[3]-reg[2])/(reg[1]-reg[0]))))); k=int(z/.2)
    for q in P.L.get(k,[]):
        g=shapely.LineString([q[2:4],q[4:6]]).buffer(q[1]/2,quad_segs=4)
        if not g.is_empty: ax.add_patch(plt.Polygon(np.array(g.exterior.coords),fc=C.get(q[0],'#777'),ec='k',lw=.25,alpha=.9))
    a=P.section((k+.5)*.2)
    for g in getattr(a,'geoms',[a]):
        for r in [g.exterior,*g.interiors]: ax.plot(*np.array(r.coords).T,color='k',lw=1.1)
    ax.set_xlim(reg[0],reg[1]); ax.set_ylim(reg[2],reg[3]); ax.set_aspect('equal'); ax.set_title(f'layer at z {(k+1)*.2:.1f} mm as sliced'); plt.tight_layout(); plt.savefig(out,dpi=85); plt.close()
if __name__=='__main__':
    P=Sliced(sys.argv[1],sys.argv[2]); r=[float(v) for v in sys.argv[3].split(',')]; tot=area=0; big=[]; rows={}
    for k in range(int(round(r[4]/.2)),min(P.top,int(round(r[5]/.2)))):
        a,v=P.open(k,r); s=sum(g.area for g in v); area+=a; tot+=s; rows[k]=s; big+=[(round(g.area,1),round((k+.5)*.2,1),*[round(c,1) for c in g.representative_point().coords[0]]) for g in v]
    n=[k for k,s in rows.items() if s>.5]; print(f'{pathlib.Path(sys.argv[1]).stem} in {pathlib.Path(sys.argv[2]).name} (object {P.obj}, turned {P.rot} deg, fit {P.err:.2f} mm), region {sys.argv[3]}: {len(rows)} layers, {100*tot/max(area,1e-9):.2f} % of the section open, {len(n)} layers with more than 0.5 mm2 open; largest gaps (mm2, z, x, y): '+(', '.join(str(b) for b in sorted(big,reverse=True)[:5]) or 'none'))
    if len(sys.argv)>4: picture(P,float(sys.argv[5]),r,sys.argv[4])
