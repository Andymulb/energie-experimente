"""post fits on the final bodies: free play of pipes and of the printed octagonal post in the sockets, for every way of turning it; the plug in the overflow; the fit gauge with everything that is tried in it. usage: fits.py ASM_DIR"""
import trimesh, numpy as np, math, sys, shapely
from shapely.geometry import Polygon, Point
from shapely import affinity as sa
d=sys.argv[1]; L=lambda n: trimesh.load(f'{d}/{n}.stl',force='mesh'); bad=0
def loops(m,o,n,ax): s=m.section(plane_origin=o,plane_normal=n); return [Polygon(np.asarray(q)[:,ax]).buffer(0) for q in (s.discrete if s is not None else []) if len(q)>3]
def solid(P):
    a=Polygon()
    for p in sorted(P,key=lambda p:-p.area): a=a.symmetric_difference(p)
    return a
post=max(loops(L('Pfosten'),[0,-90,0],[1,0,0],[1,2]),key=lambda p:p.area); c=post.centroid; post=sa.translate(post,-c.x,-c.y); r=np.hypot(*np.array(post.exterior.coords).T); print(f'printed post: across flats {post.bounds[2]-post.bounds[0]:.2f}, corner radius {r.max():.2f}')
def hole(m,x,y,z): s=sa.translate(solid(loops(m,[0,0,z],[0,0,1],[0,1])),-x,-y); h=Point(0,0).buffer(11.5,quad_segs=90).difference(s); return max(getattr(h,'geoms',[h]),key=lambda g:g.area).buffer(1e-3)
def play(H,P):
    if not H.contains(P): return None
    out=[]
    for a in np.radians(np.arange(0,360,15)):
        lo,hi=0,2.
        for _ in range(10):
            t=(lo+hi)/2; lo,hi=(t,hi) if H.contains(sa.translate(P,t*math.cos(a),t*math.sin(a))) else (lo,t)
        out.append(lo)
    return max(out)
B,T=L('Becken'),L('Speicherbecken')
for n,m,zz in (('basin',B,(56.05,77.05)),('tank',T,(286.05,))):
    for x,y in ((-38,-38),(38,-38),(-38,38),(38,38)):
        for z in zz:
            H=hole(m,x,y,z); t=[(th,play(H,sa.rotate(post,th,origin=(0,0)))) for th in (0,5,11.25,22.5)]; p=[(q,play(H,Point(0,0).buffer(q/2,quad_segs=90))) for q in (20.,19.7)]; s=lambda v:'clamped' if v is None else f'{v:.2f}'
            good=t[0][1] is None or t[0][1]<.05 if n=='basin' else True; bad+=not good; print(('ok   ' if good else 'FAIL ')+f'{n} ({x},{y}) z {z}: printed post, flats parallel to the walls: {s(t[0][1])}; turned 5 deg {s(t[1][1])}, 11 deg {s(t[2][1])}, 22.5 deg {s(t[3][1])} mm play | pipe 20.0 {s(p[0][1])}, 19.7 {s(p[1][1])}')
# plug dropped into the overflow by mistake: does it reach the neck and close it? Lowest place over the shaft without overlap, then the open area around it
S=L('Stopfen'); c=trimesh.boolean.intersection([T,trimesh.creation.box(bounds=[[-49,27,284],[-27,49,350]])],engine='manifold'); q0=S.copy(); q0.apply_translation([-38,0,0]); lo,hi=-25.,80.
def hit(z,x=0,y=0): q=q0.copy(); q.apply_translation([x,y,z]); m=trimesh.boolean.intersection([q,c],engine='manifold'); return 0 if m.is_empty else m.volume
def lowest(x,y):      # lowered from above until something stops it (steps of 1 mm, then 0.1 mm)
    z=70.
    while z>-10 and hit(z-1,x,y)<.02: z-=1
    while z>-10 and hit(z-.1,x,y)<.02: z-=.1
    return z
P_=[(0,0)]+[(2.4*math.cos(a),2.4*math.sin(a)) for a in np.radians(np.arange(0,360,45))]; Z=[lowest(*v) for v in P_]; k=int(np.argmin(Z)); z=Z[k]; q=q0.copy(); q.apply_translation([*P_[k],z])
open_=min(Point(0,0).buffer(10.4,quad_segs=64).difference(sa.translate(solid(loops(q,[0,0,h],[0,0,1],[0,1])),38,-38)).difference(sa.translate(solid(loops(c,[0,0,h],[0,0,1],[0,1])),38,-38)).area for h in np.arange(341.7,352,.5) if h<q.bounds[1][2])
good=z>40 and open_>143; bad+=not good; print(('ok   ' if good else 'FAIL ')+f'plug put into the overflow: also pushed 2.4 mm to any side it stops at least {z:.1f} mm higher than in the nozzle, on the three fins; {open_:.0f} mm2 stay open around it (the neck below has 143 mm2)')
# fit gauge: the real bodies put into it. Riser at x -151.14, socket at -129, nozzle seat at -96.4, all at y 0
def ok(c,t): global bad; bad+=not c; print(('ok   ' if c else 'FAIL ')+t)
def cut(a,b): m=trimesh.boolean.intersection([a,b],engine='manifold'); return 0. if m.is_empty else m.volume
def at(m,x=0,y=0,z=0,turn=0,about=(0,0,0)): m=m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(turn),[0,0,1],about)); m.apply_translation([x,y,z]); return m
G=L('Passprobe'); O=L('Pfosten'); O.apply_translation([-O.bounds[0][0],90,-O.bounds[1][2]/2]); O.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[0,1,0]))      # printed post, upright, lower end at 0
v=cut(at(O,-129,0,1.21),G); ok(0<v<1.2,f'gauge, printed post pushed down to the plate, flats parallel to its edges: only the four pips bite, {v:.2f} mm3')
v=cut(at(O,-129,0,1.21,11.25),G); ok(v<.01,f'gauge, the same post turned by 11 degrees: loose, {v:.2f} mm3')
for di in (16.,17.): v=cut(at(trimesh.creation.annulus(r_min=di/2,r_max=10,height=250,sections=360),-129,0,126.21),G); ok(0<v<1.2,f'gauge, pipe 20 with {di:.0f} mm inside: only the pips bite, {v:.2f} mm3')
C=at(L('Füllstutzen'),-151.14,12,16.4-353.6); c0=(-151.14,0,0); r=[(cut(at(C,turn=a,about=c0),G),max(cut(at(C,z=h,turn=a,about=c0),G) for h in (1,1.5,2,3,6,12))) for a in range(0,360,30)]
ok(max(a for a,_ in r)<.02 and max(b for _,b in r)<4,f'gauge, cap pushed on with its spout to any side: seated {max(a for a,_ in r):.3f} mm3, on the way at most {max(b for _,b in r):.1f} mm3 (the click beads)')
v=max(cut(at(L('Ablassstutzen 8 mm'),-96.4,-38,-280,a,(0,38,0)),G) for a in range(0,180,30)); ok(v<.05,f'gauge, nozzle dropped into its seat, ears to any side: {v:.3f} mm3')
# the thin collar in the overflow socket goes into the post: how far may the post stand off when the tank comes down?
low=trimesh.boolean.intersection([T,trimesh.creation.box(bounds=[[-46,30,279],[-30,46,280.4]])],engine='manifold'); v=cut(at(O,-38,38,50.02),T); ok(v<.6,f'printed post seated in the overflow socket of the tank, round the collar: {v:.2f} mm3 (only the two pips)')
off=lambda q,x: max(e for e in np.arange(0,1.2,.05) if cut(at(q,-38+e,38,x),low)<.01); a,b=off(O,30.2),off(O,40.); ok(a>.7,f'collar meets the mouth of a printed post: it still goes in when the post stands {a:.2f} mm off, inside there are {b:.2f} mm of play per side')
print('failed:',bad); sys.exit(bad>0)
