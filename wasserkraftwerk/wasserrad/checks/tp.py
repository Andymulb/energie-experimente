"""printed outline of one layer from the toolpaths: every extrusion line as a strip with the width that follows from the extruded volume"""
import re, math, numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
def layer(path,z,h=.2):
    x=y=0.0; on=False; feat=''; segs=[]; cur=None
    for l in open(path,errors='ignore'):
        if l.startswith('; Z_HEIGHT:'): on=abs(float(l.split(':')[1])-z)<1e-6; continue
        if l.startswith('; FEATURE:'): feat=l.split(':')[1].strip()
        if l.startswith('; WIPE_START'): wipe=True
        if not l.startswith('G1'): continue
        d=dict((k,float(v)) for k,v in re.findall(r'([XYZEF])(-?\d*\.?\d+)',l)); nx,ny=d.get('X',x),d.get('Y',y)
        if on and d.get('E',0)>0 and (nx!=x or ny!=y):
            L=math.hypot(nx-x,ny-y); A=d['E']*math.pi*1.75**2/4/L; w=A/h+h*(1-math.pi/4); segs.append((feat,(x,y),(nx,ny),w))
        x,y=nx,ny
    return segs
def outline(path,z,feats=None):
    S=layer(path,z); P=[LineString([a,b]).buffer(w/2,quad_segs=6) for f,a,b,w in S if feats is None or f in feats]
    u=unary_union(P); g=max(u.geoms,key=lambda q:q.area) if u.geom_type!='Polygon' else u
    return Polygon(g.exterior), S
