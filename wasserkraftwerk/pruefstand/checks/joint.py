"""is the wall solid where it meets the floor? Reads the sliced G-code: every line with its true width, compared with the section of the part, layer by layer, in a 3.5 mm wide band along the outer wall.
usage: joint.py PART.stl SLICE_DIR [last layer] [picture.png].  Open area = material of the part that gets no solid line (sparse infill does not count). The part is found on the plate by its outline and size."""
import sys, math, pathlib, numpy as np, trimesh, shapely
from shapely.geometry import box, Polygon, Point
from shapely import affinity as sa
part,sl=sys.argv[1:3]; K=int(sys.argv[3]) if len(sys.argv)>3 else 14; pic=sys.argv[4] if len(sys.argv)>4 else None
def parse(f,kmax):
    x=y=0.; feat=''; w=.42; k=-1; obj=-1; S=[]
    for l in open(f,errors='ignore'):
        if l[0]==';':
            if l.startswith('; FEATURE: '): feat=l[11:].strip()
            elif l.startswith('; LINE_WIDTH: '): w=float(l[14:])
            elif l.startswith('; CHANGE_LAYER'):
                k+=1
                if k>kmax: break
            elif l.startswith('; OBJECT_ID: '): obj=int(l[13:])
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
S=parse(pathlib.Path(sl)/'plate_1.gcode',K); m=trimesh.load(part,force='mesh'); m.apply_translation([-m.bounds.mean(0)[0],-m.bounds.mean(0)[1],-m.bounds[0][2]]); ext=m.extents[:2]
objs={}
for s in S:
    if s[2] not in('Brim','Skirt','Custom','Undefined'): objs.setdefault(s[1],[]).append(s)
best=None
for o,q in objs.items():
    a=np.array([s[4:] for s in q if s[0]<=2]).reshape(-1,2) if any(s[0]<=2 for s in q) else np.zeros((1,2)); lo,hi=a.min(0),a.max(0); e=hi-lo; foot=np.array(m.section(plane_origin=[0,0,.5],plane_normal=[0,0,1]).bounds); f=foot[1][:2]-foot[0][:2]
    for rot in (0,90,180,270):
        g=f if rot%180==0 else f[::-1]; err=np.abs(e+.42-g).max()
        if best is None or err<best[0]-1e-3: best=(err,o,rot,(lo+hi)/2)
def section(z,rot,c):
    s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); a=Polygon()
    for g in sorted((Polygon(np.asarray(q)[:,:2]).buffer(0) for q in s.discrete if len(q)>3),key=lambda p:-p.area): a=a.symmetric_difference(g)
    return a
def place(g,rot,off): return sa.translate(sa.rotate(g,rot,origin=(0,0)),*off)
err,o,rot,c=best; q=objs[o]; f0=section(.5,0,0); r0=place(f0,rot,(0,0)); b=r0.bounds; off=(c[0]-(b[0]+b[2])/2,c[1]-(b[1]+b[3])/2)
def lines(k,feats=None): return [s for s in q if s[0]==k and s[2]!='Sparse infill']
def union(L,extra=.02): return shapely.unary_union([shapely.LineString([(s[4],s[5]),(s[6],s[7])]).buffer(s[3]/2+extra,quad_segs=4) if math.hypot(s[4]-s[6],s[5]-s[7])>1e-6 else Point(s[4],s[5]).buffer(s[3]/2) for s in L])
# choose the turn (0/180) that fits best in a layer well above the floor
def misfit(rot):
    r=place(f0,rot,(0,0)).bounds; off=(c[0]-(r[0]+r[2])/2,c[1]-(r[1]+r[3])/2); k=min(K,12); return place(section((k+.5)*.2,0,0),rot,off).symmetric_difference(union(lines(k),0)).area,off
rot,off=min(((r,misfit(r)) for r in (rot,(rot+180)%360)),key=lambda t:t[1][0])[0],None; off=misfit(rot)[1]; tot=0; V={}
for k in range(1,K+1):
    s=place(section((k+.5)*.2,0,0),rot,off); outer=max(getattr(s,'geoms',[s]),key=lambda g:g.area); wall=Polygon(outer.exterior).buffer(-12).buffer(12); band=wall.difference(wall.buffer(-3.5)); v=s.intersection(band).difference(union(lines(k))).buffer(-.06).buffer(.06); A=[g.area for g in getattr(v,'geoms',[v]) if g.area>.3]; V[k]=sum(A); tot+=sum(A)
print(f'{pathlib.Path(part).stem} in {pathlib.Path(sl).name} (object {o}, turned {rot} deg, fit {err:.2f} mm): open area in the band along the wall, mm2 per layer: '+' '.join(f'{k+1}:{v:.0f}' for k,v in V.items())+f' | sum {tot:.0f}')
if pic:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f,ax=plt.subplots(figsize=(9,6)); C={'Outer wall':'#e67e22','Inner wall':'#f1c40f','Internal solid infill':'#8e44ad','Bottom surface':'#5b7fc0','Top surface':'#e74c3c','Sparse infill':'#c0392b','Floating vertical shell':'#7ed27e','Gap infill':'#7f8c8d'}
    # cut across the wall: every line that crosses y = c is drawn as a rounded box of its width
    hb=place(section(1.5,0,0),rot,off).bounds; ycut=(hb[1]+hb[3])/2+7.3; X=[]
    for s in q:
        (x0,y0,x1,y1)=s[4:]
        if (y0-ycut)*(y1-ycut)<=0 and abs(y1-y0)>1e-9:
            xc=x0+(x1-x0)*(ycut-y0)/(y1-y0); X+=[xc] if s[0]>8 else []; w=min(s[3]*math.hypot(x1-x0,y1-y0)/abs(y1-y0),1.2); ax.add_patch(plt.matplotlib.patches.FancyBboxPatch((xc-w/2+.04,s[0]*.2+.04),w-.08,.12,boxstyle='round,pad=.04',fc=C.get(s[2],'#777'),ec='k',lw=.4))
    lo=min(X); ax.set_xlim(lo-1,lo+7); ax.set_ylim(0,(K+1)*.2); ax.set_aspect('equal'); ax.set_title(f'{pathlib.Path(part).stem}: cut through floor and wall as sliced'); ax.set_xlabel('mm'); plt.tight_layout(); plt.savefig(pic,dpi=80)
