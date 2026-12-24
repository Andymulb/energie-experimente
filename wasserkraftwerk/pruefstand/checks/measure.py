"""measures the interfaces and details on the final bodies as they stand in the assembly; expected values were written down before drawing
(thrust pads 45.5, jet 46 mm beside the axle, riser out of the post, splash guard 2.4 mm, water marks, hook for the plug, riser of the fit gauge beside its socket, funnel in the printed posts). usage: measure.py ASM_DIR OUT.json"""
import trimesh, numpy as np, sys, json
from shapely.geometry import Polygon
d=sys.argv[1]; L=lambda n: trimesh.load(f'{d}/{n}.stl',force='mesh')
B,T,N8,N6,G,C,P,H,U=[L(n) for n in ('Becken','Speicherbecken','Ablassstutzen 8 mm','Ablassstutzen 6 mm','Generatorlager RF-300','Füllstutzen','Stopfen','Schlauch','Pumpe (Beispiel)')]; R=[]
def pts(m,o,v): h=np.sort((m.ray.intersects_location([o],[v],multiple_hits=True)[0]-np.array(o))@np.array(v,float)); return [round(float(x),3) for x in h]
def chk(name,exp,got,tol): ok=abs(got-exp)<=tol; R.append((name,exp,round(float(got),3),tol,bool(ok))); print(('ok   ' if ok else 'FAIL ')+f'{name}: expected {exp}, measured {got:.3f} (tol {tol})')
def sec(m,o,n): return [np.asarray(q) for q in m.section(plane_origin=o,plane_normal=n).discrete]
def down(m,x,y,z0=420.): h=pts(m,[x,y,z0],[0,0,-1]); return z0-h[0] if h else -1
print('--- basin'); x=pts(B,[-90,-3,30],[1,0,0]); chk('wall outside left x',-50,-90+x[0],.02); chk('wall inside left x',-48.4,-90+x[1],.02); chk('wall inside right x',48.4,-90+x[2],.02); chk('wall outside right x',50,-90+x[3],.02)
y=pts(B,[3,-90,30],[0,1,0]); chk('front outside y',-50,-90+y[0],.02); chk('rear inside y',168.4,-90+y[2],.02); chk('rear outside y',170,-90+y[3],.02); z=pts(B,[0,60,-5],[0,0,1]); chk('floor thickness',1.2,z[1]-z[0],.01); chk('rim z, left rear',82,down(B,-50.5,130),.02); chk('rim z, rear',82,down(B,0,170.5),.02)
o=max(sec(B,[0,0,30],[0,0,1]),key=lambda p:Polygon(p[:,:2]).area)[:,:2]; c=o[(o[:,0]>38.5)&(o[:,1]>158.5)]; chk('corner radius outside',12,np.linalg.norm(c-[38,158],axis=1).mean(),.02)
for s,n in ((1,'right'),(-1,'left')):
    v=[-s,0,0]; x=pts(B,[s*80,90.5,108],v); chk(f'bearing {n} outside |x|',54.4,80-x[0],.02); chk(f'bearing {n} inside |x|',48.4,80-x[1],.02); x=pts(B,[0,88.5,102.2],[s,0,0]); chk(f'thrust pad {n} |x|',45.5,x[0],.02)
    yy=pts(B,[s*54,84,104.5],[0,1,0]); y2=pts(B,[s*54,84,104.5],[0,-1,0]); chk(f'slot {n} width',4.5,yy[0]+y2[0],.02); chk(f'slot {n} centre y',84,84+(yy[0]-y2[0])/2,.02); chk(f'slot {n} bottom z (axle axis 2 higher)',100.0,down(B,s*54,84,110),.02)
    yy=pts(B,[s*52,84,113.1],[0,1,0]); chk(f'slot {n} entry width at z 113',10.4,2*yy[0],.1); chk(f'bearing {n} top z',116,down(B,s*51.2,75.9,130),.05)
    chk(f'splash guard {n} top at y 20',134,down(B,s*49.2,20),.05); chk(f'splash guard {n} top at y -38',118,down(B,s*49.2,-38),.05)
chk('splash guard front top',118,down(B,25,-49.2),.05); chk('cable notch bottom z',112.85,down(B,-16,-49.6),.05); chk('cable notch above the lowest rim',30.85,down(B,-16,-49.6)-82,.07)
for n,o,v in (('right',[0,20,100],[1,0,0]),('left',[0,20,100],[-1,0,0]),('front',[20,-20,100],[0,-1,0]),('right, near its top',[0,40,130],[1,0,0]),('right, beside the bearing',[0,70,105],[1,0,0])): x=pts(B,o,v); chk(f'splash guard {n}: thickness',2.4,x[1]-x[0],.02); chk(f'splash guard {n}: inner face',48.4,x[0]+abs(np.dot(o,v)),.02)
for n,o,v in (('right',[0,20,70],[1,0,0]),('front',[20,-20,70],[0,-1,0])): x=pts(B,o,v); chk(f'wall below the guard {n}: still 1.6',1.6,x[1]-x[0],.02)
for n,zz in (('MAX',56.62),('Pumpe an, upper',36.),('Pumpe an, lower',24.)): h=[z for z in np.arange(zz-2,zz+1,.02) if pts(B,[0,141.5,z],[1,0,0])[0]<48.]; chk(f'mark {n}: top edge z',zz,max(h) if h else 0,.04)
q=np.radians([22.5,112.5,202.5,292.5]); f=np.radians([0,90,180,270])
for sx in (-1,1):
    for sy in (-1,1):
        n=f'post {"right" if sx>0 else "left"} {"rear" if sy>0 else "front"}'; r=[pts(B,[38*sx,38*sy,66],[np.cos(t),np.sin(t),0])[0] for t in f]; chk(n+' socket radius',10.4,np.mean(r),.03); chk(n+' socket centre error',0,max(abs(r[0]-r[2]),abs(r[1]-r[3]))/2,.03)
        for zz in (56,77): w=[pts(B,[38*sx,38*sy,zz],[np.cos(t),np.sin(t),0])[0] for t in q]; chk(f'{n} pips at z {zz}, inscribed dia at 22.5 deg',19.8,(sum(w))/2,.03)
        chk(n+' upper ring wall',3.2,np.diff(pts(B,[38*sx,38*sy,77],[-sx*np.cos(.5),-sy*np.sin(.5),0])[:2])[0],.03); chk(n+' post stands at z',50.0,60-min(pts(B,[38*sx+10*np.cos(t),38*sy+10*np.sin(t),60],[0,0,-1])[0] for t in f),.03)
        chk(n+' post end in the tank z',300,279+min(pts(T,[38*sx+9.99*np.cos(t),38*sy+9.99*np.sin(t),279],[0,0,1])[0] for t in f),.03); w=sorted(pts(T,[38*sx,38*sy,286],[np.cos(t),np.sin(t),0])[0] if not (sx<0 and sy>0) else pts(T,[38*sx+8.5*np.cos(t),38*sy+8.5*np.sin(t),286],[np.cos(t),np.sin(t),0])[0]+8.5 for t in q); chk(n+' tank pips: two of them, inscribed dia',20.0,w[0]+w[1],.03); chk(n+' tank: the other two places are free, radius',10.4,w[2],.03)
print('--- tank'); x=pts(T,[-90,-30,320],[1,0,0]); chk('outside x',-50,-90+x[0],.02); chk('wall',1.6,x[1]-x[0],.01); z=pts(T,[20,0,270],[0,0,1]); chk('underside z',280,270+z[0],.01); chk('floor',1.6,z[1]-z[0],.01); chk('rim top z',362,down(T,52.2,0),.02)
crest=down(T,-38+11.2,38); chk('overflow crest above the floor',60.0,crest-281.6,.02); chk('freeboard above the crest (min 18)',20.4,362-crest,.05); chk('fins in the overflow, free radius',6.4,min(pts(T,[-38,38,338],[np.cos(t),np.sin(t),0])[0] for t in np.radians([-45,75,195])),.03)
z=[pts(T,[-38+r_,38,281],[0,0,1])[0]+281 for r_ in (9.99,8.5)]; chk('ceiling above the overflow post is a 45 deg cone: rise from r 10 to 8.5',1.49,z[1]-z[0],.03)
chk('riser top above the floor',72,down(T,7.1,-12)-281.6,.02); r=[pts(T,[0,-12,330],[s,0,0])[0] for s in (1,-1)]; chk('riser inside dia',13.5,sum(r),.03); chk('riser axis x',0,(r[0]-r[1])/2,.02); r=[pts(T,[0,-12,330],[0,s,0])[0] for s in (1,-1)]; chk('riser axis y',-12,-12+(r[0]-r[1])/2,.02)
r=[pts(T,[0,38,z],[1,0,0])[0] for z in (281,289)]; chk('nozzle seat dia at the top (z 290)',18.0,2*(r[1]+1/12),.03); chk('seat taper on the diameter 1:',6,8/(2*(r[1]-r[0])),.1); chk('wall behind the nozzle seat, thinnest',3.0,np.diff(pts(T,[0,38,289.9],[0,1,0])[:2])[0],.05)
print('--- nozzles'); chk('exit z',272,N8.bounds[0][2],.02); b=pts(N8,[0,38,280],[1,0,0]); b2=pts(N8,[0,38,280],[0,1,0]); chk('nozzle 8 bore',8.0,2*b[0],.02); chk('jet axis y = 46 mm beside the axle',38,38+(b2[0]-pts(N8,[0,38,280],[0,-1,0])[0])/2,.02); chk('neck dia',12,2*b[1],.03); chk('flange to the rear wall',.6,48.4-N8.bounds[1][1],.03)
c=N6.bounds.mean(0); chk('nozzle 6 bore',6.0,2*pts(N6,[c[0],c[1],8],[1,0,0])[0],.02)
print('--- generator'); a=np.radians(np.array([20,70,110,160,200,250,290,340])); k=np.array([[pts(G,[52,123,102],[0,np.cos(t),np.sin(t)])[0]*np.cos(t),pts(G,[52,123,102],[0,np.cos(t),np.sin(t)])[0]*np.sin(t)] for t in a]); chk('motor axis y',123,123+k[:,0].mean(),.03); chk('motor axis z',102,102+k[:,1].mean(),.03); chk('motor pocket dia',24.7,2*np.linalg.norm(k,axis=1).mean(),.03)
chk('mount front x = motor face',46.4,G.bounds[0][0],.01); chk('motor stop x (46.4 + 12.3)',58.7,47+pts(G,[47,123,102-11.4],[1,0,0])[0],.02); chk('gear at full side play to the motor face (46.4 - 45.5)',.9,G.bounds[0][0]-pts(B,[0,88.5,102.2],[1,0,0])[0],.03)
print('--- cap, hose, pump, plug'); chk('cap outlet above the tank floor, end z',351.6,340+pts(C,[0,-12-17.2,340],[0,0,1])[0],.05); s=C.section(plane_origin=[0,-17.2,0],plane_normal=[0,1,0]); mat=Polygon()
for p in sorted((Polygon(np.asarray(p)[:,[0,2]]).buffer(0) for p in s.discrete if len(p)>3),key=lambda g:-g.area): mat=mat.symmetric_difference(p)
free=Polygon([(-6.7,352),(6.7,352),(6.7,363),(-6.7,363)]).difference(mat); chk('cap: water channel in the core, free area mm2',55.0,max((g.area for g in getattr(free,'geoms',[free])),default=0),2)
chk('hose axis x = pump outlet x',0,np.hypot(*(H.center_mass[:2]-[0,-12])),.02); chk('hose length',324.4,H.extents[2],.05)
h=trimesh.boolean.intersection([U,B],engine='manifold'); chk('pump stands free in the basin, overlap mm3',0,0 if h.is_empty else h.volume,.01); chk('plug: lowest point (guide pin) z',279.4,P.bounds[0][2],.02); chk('plug: guide pin dia',5.0,2*pts(P,[0,38,284],[1,0,0])[0],.03)
print('--- fit gauge, printed post'); Q,O=L('Passprobe'),L('Pfosten'); c=-151.14
r=[pts(Q,[-129,0,z],[v,0,0])[0] for z in (3,8,12) for v in (1,-1)]; chk('gauge socket: inside radius, nothing stands in it',10.4,min(r),.03); chk('gauge riser: outside dia (as in the tank)',15.18,2*(pts(Q,[c-20,0,12],[1,0,0])[0]-20)*-1,.03)
x=pts(Q,[c,0,7.5],[1,0,0]); chk('gauge riser: click bead radius',7.99,x[1],.03); chk('gauge riser: room for the skirt of the cap (r 9.14) to the socket ring',1.0,x[2]-9.14,.03); chk('gauge riser top z',16.4,down(Q,c+7.1,0,60.),.02)
h=lambda x: float(np.ptp(max((p for p in sec(O,[x,0,0],[1,0,0]) if np.ptp(p[:,1])<18),key=lambda p:np.ptp(p[:,1]))[:,2])); chk('printed post: channel across flats in the middle',15.68,h(0),.02); chk('printed post: channel at the end face (0.6 mm funnel)',16.87,h(-124.995),.03); chk('printed post: the same at the other end',16.87,h(124.995),.03); chk('play of the overflow collar (r 7.59) at the mouth of a printed post, per side',.84,h(-124.995)/2-7.59,.03)
print(sum(r[-1] for r in R),'of',len(R),'ok'); json.dump(R,open(sys.argv[2],'w')) if len(sys.argv)>2 else None; sys.exit(sum(r[-1] for r in R)<len(R))
