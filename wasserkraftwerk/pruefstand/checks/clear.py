"""clearances of the bench to the wheel group (simple bodies in its place) and to the bought parts. usage: clear.py ASM_DIR (with the dummies _gear, _nut ... from run_all.py)"""
import trimesh, numpy as np, sys
from scipy.spatial import cKDTree
d=sys.argv[1]; L=lambda n: trimesh.load(f'{d}/{n}.stl',force='mesh'); bad=0
B,G,T=L('Becken'),L('Generatorlager RF-300'),L('Speicherbecken'); pipes={n:L('Rohr '+n) for n in ('vorn links','vorn rechts','hinten links','hinten rechts')}
def dist(a,b,n=60000):
    p=trimesh.sample.sample_surface(a,n,seed=1)[0]; q=trimesh.sample.sample_surface(b,4*n,seed=2)[0]; return cKDTree(q).query(p)[0].min()
def hit(a,b):
    m=trimesh.boolean.intersection([a,b],engine='manifold'); return 0 if m.is_empty else m.volume
for dx in (-.98,0,.98):         # side play 1.0 mm per side
    for n in ('_gear','_cdL','_cdR','_nut','_shaft','_rod'):
        w=L(n); w.apply_translation([dx,0,0]); r=[]
        for name,o in [('Becken',B),('Generatorlager',G)]+list(pipes.items()):
            if n=='_rod' and name=='Becken': continue
            v=hit(w,o); bad+=v>.01; r.append(f'{name} '+('HIT %.1f mm3'%v if v>0.01 else '%.1f'%dist(w,o)))
        print(f'dx {dx:+.2f} {n[1:]:6s}', ' | '.join(r))
p=L('_pinion'); v=(hit(p,B),hit(p,G)); bad+=max(v)>.01; print('pinion',*v,'gap to mount %.2f'%dist(p,G),'to basin %.2f'%dist(p,B)); print('failed:',bad); sys.exit(bad>0)
