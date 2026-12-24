"""how much water leaves the bench over the walls? Based on a particle simulation of the jet on a turning CD wheel (own SPH program, run once, not part of this folder).
spray-data.npz holds every drop that crossed a wall plane: for each run the kind of plane, the place in m and the ml/min that one drop stands for.
They are compared with the real top edge of the basin, measured by rays from above. usage: spray.py ASM_DIR spray-data.npz"""
import numpy as np, sys, trimesh
d=sys.argv[1]; DATA=np.load(sys.argv[2]); B=trimesh.util.concatenate([trimesh.load(f'{d}/{n}.stl',force='mesh') for n in ('Becken','Generatorlager RF-300')])
def top(P):
    P=np.asarray(P,float); o=np.c_[P,np.full(len(P),300.)]; loc,ri,_=B.ray.intersects_location(o,np.tile([0.,0.,-1.],(len(o),1)),multiple_hits=True); h=np.zeros(len(o)); np.maximum.at(h,ri,loc[:,2]); return h
ys=np.arange(-47.5,168,1.); xs=np.arange(-47.5,48,1.); H={'left':(ys,top([(-49.3,y) for y in ys])),'right':(ys,top([(49.3,y) for y in ys])),'front':(xs,top([(x,-49.3) for x in xs])),'rear':(xs,top([(x,169.3) for x in xs]))}
for k,(s,h) in H.items(): print(f'{k:6s} top edge at', ' '.join(f'{a:.0f}:{np.interp(a,s,h):.0f}' for a in ((-45,-30,-15,0,20,40,60,70,100,120,140,150,160) if k in('left','right') else (-40,-16,0,40))))
def old(k,s): return {'right':np.where(s>95,120,np.where(s>73,116,82)),'left':np.where((s>73)&(s<=95),116,82),'rear':np.interp(s,[-42,-18],[82,120]),'front':np.full_like(s,82.)}[k]
def new(k,s): return np.interp(s,*H[k])
def film(k,s): return np.where(s<56,276.,new(k,s)) if k in('left','right') else (np.full_like(s,276.) if k=='front' else new(k,s))
def cross(tags):
    A=[]
    for t in tags:
        if t in DATA: A.append(np.c_[DATA[t],np.full(len(DATA[t]),DATA[t+'_ml'])])
    n=len(A)
    if not n: return None,None,None,None,0
    A=np.concatenate(A); X=A[:,1:4]*1e3; w=A[:,4]/n; kind=np.where(X[:,0]>48.3,'right',np.where(X[:,0]<-48.3,'left',np.where(X[:,1]<0,'front','rear'))); return kind,np.where((kind=='left')|(kind=='right'),X[:,1],X[:,0]),X[:,2],w,n
RUN=[('good wheel, jet 46 mm beside the axle: %d rpm'%r,[f'n_r{r}']) for r in (50,100,150,200,250)]+[(n,[t]) for n,t in (('blades 3 mm proud, 150 rpm','n_proud3'),('blades 3 mm proud, 80 rpm','n_r80p3'),('blades the wrong way round, 100 rpm','n_flip'),('3 mm out of round','n_ecc3'),('only 4 half pipes','n_n4'),('half pipes dia 16','n_od16'),('half pipes dia 25','n_od25'),('blades 4 mm too deep','n_deep4'),('6 mm nozzle, 100 rpm','n_q6'),('jet 3 mm off the middle','n_jx3'))]+[('wheel held still, mean of 20 positions',['st38_%02d'%i for i in range(20)])]
print(f"{'ml/min over the walls':52s}{'low rim':>8s}{'guard':>8s}{'+film':>8s}   guard: left right front rear"); M=[]
for g,tags in RUN:
    kind,s,z,w,n=cross(tags); q=[]
    if not n: continue
    for f in (old,new,film): q.append({k:float(w[(kind==k)][z[kind==k]>f(k,s[kind==k])].sum()) for k in('left','right','front','rear')})
    t=[sum(o.values()) for o in q]; print(f'{g:52s}{t[0]:8.1f}{t[1]:8.1f}{t[2]:8.1f}   '+' '.join(f'{v:6.1f}' for v in q[1].values()))
    if 'held' not in g: M.append(t)
print(f"{'mean of the turning wheels':52s}"+''.join(f'{v:8.1f}' for v in np.mean(M,0)))
V=[]      # the wheel held still in each of the 20 positions
for i in range(20): kind,s,z,w,n=cross(['st38_%02d'%i]); V.append([sum(float(w[(kind==k)][z[kind==k]>f(k,s[kind==k])].sum()) for k in('left','right','front','rear')) for f in (old,new,film)])
print(f"{'wheel held still, worst of the 20 positions':52s}"+''.join(f'{v:8.1f}' for v in np.max(V,0)))
