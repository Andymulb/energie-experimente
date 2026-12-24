"""voxel finite elements on the real basin (helper vox.py): somebody pushes the frame of the generator window, or the tank while the basin is clamped (couple on the crush pips of a post socket).
usage: strength_fe.py ASM_DIR [voxel mm]. SUNLU gives 46 MPa for PLA+ without a direction, other PLA filaments break at 31 to 38 MPa across the layers; stresses close to the point loads (1.7 mm) do not count"""
import sys, os, numpy as np, trimesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode=True
from vox import Vox
d=sys.argv[1]; h=float(sys.argv[2]) if len(sys.argv)>2 else .8; B=trimesh.load(f'{d}/Becken.stl',force='mesh')
def crop(lo,hi): return trimesh.boolean.intersection([B,trimesh.creation.box(bounds=[[a-3 for a in lo],[a+3 for a in hi]])],engine='manifold')
def show(name,v,L):
    U,s1,sz=v.solve(L); ok=np.ones(v.ne,bool)
    for p,_ in L: ok&=np.linalg.norm(v.C-np.array(p),axis=1)>max(1.7,2.2*h)
    k=np.argmax(np.where(ok,s1,-1)); print(f'{name}: moves {v.move[0]:.2f} mm, tension {np.percentile(s1[ok],99.9):.0f} MPa (peak {s1[ok].max():.0f} at {np.round(v.C[k],0).tolist()}), across the layers {np.percentile(sz[ok],99.9):.0f} MPa',flush=True); return v.move
# frame of the generator window: rear and front post, 10 N at the top
lo,hi=[45.6,96.,72.],[55.2,168.,121.6]; v=Vox(crop(lo,hi),lo,hi,h,2300.,lambda P:(P[:,2]<72.05)|(P[:,1]<96.05))
for y,n in ((139.6,'rear post of the generator frame'),(106.4,'front post of the generator frame')):
    for t,f in (('outwards',(10,0,0)),('inwards',(-10,0,0)),('to the rear',(0,10,0))): show(f'{n}, 10 N {t} at its top',v,[((50.4,y,119.),np.array(f,float))])
# post socket rear right: 100 N on the upper pip and back on the lower one
lo,hi=[24.,20.,44.],[50.4,56.,82.4]; v=Vox(crop(lo,hi),lo,hi,h,2300.,lambda P:(P[:,1]<20.05)|(P[:,1]>55.95)|(P[:,2]<44.05))
for a,n in ((202.5,'left'),(292.5,'front'),(22.5,'right'),(112.5,'rear')):
    c=np.array([np.cos(np.radians(a)),np.sin(np.radians(a)),0]); m=show(f'post socket, tank pushed to the {n}, 100 N per pip',v,[(tuple(np.array([38,38,77])+9.95*c),100*c),(tuple(np.array([38,38,56])-9.95*c),-100*c)])
