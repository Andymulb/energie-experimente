"""Hub foot and brim as the slicer lays them, for several brim settings: do they touch in layer 1, how far does layer 2 lie over the brim?
run: uv run --no-project --python 3.13 --with numpy --with shapely python brimgap.py"""
import sys, subprocess, pathlib, concurrent.futures as cf
HERE=pathlib.Path(__file__).resolve().parent
import numpy as np
from tp import layer
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
SL=str(HERE.parent.parent.parent/'tools'/'slice.py'); STL=str(HERE.parent/'stl'/'Nabe.stl')
V={'standard (gap 0.1, foot compensation 0.15)':[], 'brim gap 0':['brim_object_gap=0'], 'brim gap 0, foot compensation 0':['brim_object_gap=0','elefant_foot_compensation=0'], 'foot compensation 0':['elefant_foot_compensation=0'], 'no brim':None}
def one(kv):
    n,s=kv; d=HERE/'tmp'/'brim'/n.replace(' ','_').replace('(','').replace(')','').replace(',','').replace('.','')
    a=['--set','enable_arc_fitting=0']+(['--set','brim_type=outer_only','--set','brim_width=3']+[x for q in s for x in ('--set',q)] if s is not None else ['--set','brim_type=no_brim'])
    r=subprocess.run([sys.executable,SL,str(d),STL,*a],capture_output=True,text=True); g=d/'plate_1.gcode'; t=[l for l in r.stdout.splitlines() if 'plate_1' in l]; o=[]
    L1=layer(g,.2); part=[l for l in L1 if 'rim' not in l[0]]; brim=[l for l in L1 if 'rim' in l[0]]
    u=lambda S: unary_union([LineString([a,b]).buffer(w/2,quad_segs=8) for _,a,b,w in S]); P=u(part); c=Polygon(max(getattr(P,'geoms',[P]),key=lambda q:q.area).exterior).centroid; R=lambda q: np.hypot(*(np.array(q.coords)-[c.x,c.y]).T)
    ext=max(getattr(P,'geoms',[P]),key=lambda q:q.area); ro=R(ext.exterior); ri=R(ext.interiors[0]); o.append(f'hub ring r {ri.mean():.2f} to {ro.mean():.2f} ({P.area:.0f} mm2)')
    bi=None
    if brim:
        B=u(brim); bi=B.distance(c); bo=max(R(q.exterior).max() for q in getattr(B,'geoms',[B])); o.append(f'brim r {bi:.2f} to {bo:.2f} ({B.area:.0f} mm2), gap {bi-ro.mean():+.2f} mm, all lines {B.union(P).area:.0f} mm2')
    for z in (.4,.6,.8):
        Q=u(layer(g,z)); q=max(getattr(Q,'geoms',[Q]),key=lambda k:k.area); r=R(q.exterior).mean(); o.append(f'layer at {z}: out to {r:.2f}'+(f' = {r-bi:+.2f} over the brim' if bi and z==.4 else ''))
    return n,' | '.join(o),(t[0].strip()[:60] if t else r.stdout[-300:]+r.stderr[-300:])
with cf.ThreadPoolExecutor(5) as ex: L=[f'{n} | {o}' for n,o,t in ex.map(one,V.items())]
print('\n'.join(L)); (HERE/'results-brim.txt').write_text('Hub with outer brim 3 mm, radii in mm. The first layer is squeezed out by about 0.15 mm, so a gap up to that size closes in the print.\n'+'\n'.join(L)+'\n')
