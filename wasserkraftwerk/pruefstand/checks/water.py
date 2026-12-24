"""water volumes: a block inside the walls minus the final bodies (posts, pump and hose in place) = the water; its volume over height; then every filling case that can go wrong.
usage: water.py ASM_DIR [MAX,run_max,run_min]   (bodies as they stand in the assembly, heights of the three marks)"""
import trimesh, numpy as np, sys
from shapely.geometry import box
d=sys.argv[1]; mark=[float(x) for x in (sys.argv[2] if len(sys.argv)>2 else '56.6,36,24').split(',')]; L=lambda n: trimesh.load(f'{d}/{n}.stl',force='mesh')
def block(x0,y0,x1,y1,r,z0,z1): m=trimesh.creation.extrude_polygon(box(x0+r,y0+r,x1-r,y1-r).buffer(r,quad_segs=48),z1-z0); m.apply_translation([0,0,z0]); return m
def curve(blk,parts,seed,zs):
    """litres below each height: the piece of (block minus parts) that holds the seed point, cut at the heights"""
    q=trimesh.boolean.difference([blk,*parts],engine='manifold'); w=next(c for c in q.split(only_watertight=True) if c.contains([seed])[0]); v=[]
    for z in zs: c=trimesh.intersections.slice_mesh_plane(w,[0,0,-1],[0,0,z],cap=True) if z<w.bounds[1][2]-1e-6 else w; v.append(c.volume/1e6)
    return np.array(v)
B,T,N=L('Becken'),L('Speicherbecken'),L('Ablassstutzen 8 mm'); pipes=[L('Rohr '+n) for n in ('vorn links','vorn rechts','hinten links','hinten rechts')]; h0=L('Schlauch'); c=h0.center_mass[:2]; hose=trimesh.creation.cylinder(radius=5.5,segment=[[*c,h0.bounds[0][2]],[*c,h0.bounds[1][2]]]); pump=L('Pumpe (Beispiel)')
zb=np.array([2,5,10,15,20,24,28,32,36,40,42,45,50,55,60,65,70,75,80,81.9]); rim=81.9; A=(-49.2,-49.2,49.2,169.2,11.2,.6,rim)
vb=curve(block(*A),[B]+pipes,[0,120,1.6],zb); vp=curve(block(*A),[B,pump,hose]+pipes,[0,120,1.6],zb)
zt=np.array([285,290,294.5,300,310,320,330,341.6]); vt=curve(block(-49.2,-49.2,49.2,49.2,11.2,280.8,341.6),[T,N],[20,0,283],zt)
Vb=lambda z: float(np.interp(z,zb,vb)); Zp=lambda v: float(np.interp(v,vp,zb)); Vt=lambda z: float(np.interp(z,zt,vt))+max(0,z-341.6)*8.7e-3; H=np.pi/4*.8**2*33/1000
print('basin without pump, l at z:',{float(z):round(float(v),3) for z,v in zip(zb,vb)}); print(f'pump and hose displace {1000*(vb[-1]-vp[-1]):.0f} ml; tank at the crest {Vt(341.6):.3f} l, below the nozzle flange {Vt(294.5)*1000:.0f} ml, below the boss {Vt(290)*1000:.0f} ml; hose {H*1000:.0f} ml')
print(f'MAX line z {mark[0]}: {Vb(mark[0]):.3f} l without the pump, {np.interp(mark[0],zb,vp):.3f} l with it | 1.15 l stands at z {np.interp(1.15,vb,zb):.2f} | up to the lowest rim (z 82): {vb[-1]:.3f} l, with the pump {vp[-1]:.3f} l')
R=[]
def case(name,level,limit): R.append(level<=limit); print(f"{'ok  ' if level<=limit else 'FAIL'} {name}: level z {level:.1f} (limit {limit:g})")
F=float(np.interp(mark[0],zb,vp))        # litres after filling to the MAX line with the pump standing in the water
case(f'filled to MAX ({F:.2f} l), pump on, overflow runs (tank 2.5 mm over the crest)',Zp(F-Vt(344.1)-H),mark[1]); case('same, weak pump, tank level only 39 mm: water below the wheel (42)',Zp(F-Vt(281.6+39)-H),42.); case('same, plug closed, tank 8 mm over the crest',Zp(F-Vt(349.6)-H),mark[1])
case('refill mistake: topped up to MAX while the upper tank is still full, then the plug is pulled',Zp(F+Vt(341.6)-Vt(294.5)),rim); case('topped up to the upper line "Pumpe an" while running, then pump off',Zp(float(np.interp(mark[1],zb,vp))+Vt(344.1)+H-Vt(294.5)),rim)
q=[float(np.interp(m,zb,vp))+Vt(344.1)+H for m in mark[:0:-1]]; print(f'the band "Pumpe an" (z {mark[2]:g} to {mark[1]:g}) stands for {q[0]:.2f} to {q[1]:.2f} l in the whole bench'); print(f'{sum(R)} of {len(R)} ok'); sys.exit(sum(R)<len(R))
