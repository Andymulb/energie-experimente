"""assembly paths and handling, simulated with the real bodies (exact mesh booleans). usage: motion.py ASM_DIR (with simple dummies of the wheel parts _gear, _nut ... from run_all.py)"""
import trimesh, numpy as np, sys
d=sys.argv[1]; L=lambda n: trimesh.load(f'{d}/{n}.stl',force='mesh'); R_=trimesh.transformations.rotation_matrix; bad=0
B,T,G,C,P,N8,N6=[L(n) for n in ('Becken','Speicherbecken','Generatorlager RF-300','Füllstutzen','Stopfen','Ablassstutzen 8 mm','Ablassstutzen 6 mm')]; pipes=[L('Rohr '+n) for n in ('hinten rechts','hinten links','vorn links','vorn rechts')]; N6=N6.copy(); N6.apply_translation(N8.bounds[0]-N6.bounds[0])
def vol(a,b,t=(0,0,0)):
    a=a.copy(); a.apply_translation(t); lo=np.maximum(a.bounds[0],b.bounds[0]); hi=np.minimum(a.bounds[1],b.bounds[1])
    if (lo>=hi).any(): return 0.
    m=trimesh.boolean.intersection([a,b],engine='manifold'); return 0. if m.is_empty else m.volume
def ok(c,t): global bad; bad+=not c; print(('ok   ' if c else 'FAIL ')+t)
pin=L('_pinion'); r=[(z,vol(G,B,(0,0,z)),vol(pin,B,(0,0,z))) for z in (0,1,2,3,5,8,14,24,34,42)]; ok(r[0][1]<.01 and max(v for _,v,_ in r)<.6 and max(v for *_,v in r)<.01 and all(v<.01 for z,v,_ in r if z>=5),'generator mount lifted out, overlap mm3: '+' '.join(f'{z:g}:{v:.2f}' for z,v,_ in r)+f' (only the click bumps) | pinion {max(v for *_,v in r):.2f}')
W=[L(n) for n in ('_rod','_gear','_nut','_shaft','_cdL','_cdR')]
for dx in (-.95,0,.95):
    for dy in (0,1.5,-1.5):
        q=[(z,round(sum(vol(p,o,(dx,dy if z>16 else 0,z)) for p in W for o in [B,G]+pipes[:2]),1)) for z in (0.02,2,5,9,14,17,22,30,45,70)]; q=[b for b in q if b[1]>.05]; ok(not q,f'wheel lowered, dx {dx:+.2f}, dy {dy:+.1f} above the slot: '+('free' if not q else str(q)))
# taken out to the rear: up by 46, then back over the low rear rim (with the old 120 mm wall this needed 80)
q=[(y,round(sum(vol(p,o,(0,y,z)) for p in W for o in [B,G]+pipes[:2]),1)) for y,z in ((0,46),(12,46),(30,46),(60,46),(90,46))]; q=[b for b in q if b[1]>.05]; ok(not q,'wheel lifted 46 mm and pulled out to the rear over the low rim: '+('free' if not q else str(q)))
ok(max(vol(P,o,(0,0,z)) for o in (N8,N6,T) for z in (0.03,2,10,40,90))<.02,'plug lifted out of both nozzles: free')
# plug: may it be put in at any angle? how far can it lean before the guide pin touches?
zc=280+7.5+11; q=[]
for a in range(0,180,15):
    p=P.copy(); p.apply_transform(R_(np.radians(a),[0,0,1],[0,38,0])); q.append(max(vol(p,o,(0,0,z)) for o in (T,N8,C) for z in (.03,8,30,70)))
ok(max(q)<.02,f'plug put in at any angle: largest overlap {max(q):.3f} mm3')
for n,o,lim in (('8 mm',N8,5.5),('6 mm',N6,2.5)):
    lean=next(th for th in np.arange(.5,20,.25) if (lambda p: vol(p,o)>.05)((lambda p:(p.apply_transform(R_(np.radians(th),[0,1,0],[0,38,zc+.02])),p)[1])(P.copy()))); ok(lean<=lim+.25,f'plug in the {n} nozzle: the guide pin stops it at {lean:.2f} deg (limit {lim})')
# hanging on the hook of the tank: the finger ring is put over the lip from outside, lowest place without overlap, then taken off again
xh=-32.; Tk=trimesh.boolean.intersection([T,trimesh.creation.box(bounds=[[-52,40,295],[-12,70,368]])],engine='manifold'); PT=P.bounds[1][2]; q=P.copy(); q.apply_translation([xh,57.9-38,0]); lo,hi=None,None
free=[z for z in np.arange(-36,-20,.25) if vol(q,Tk,(0,0,z))<.02]; hi=min(free) if free else 0; hp=q.copy(); hp.apply_translation([0,0,hi]); hp.export(f'{d}/_plug_hung.stl')
ok(bool(free) and hp.bounds[0][2]>200,f'plug hung on the hook: ring rests {-hi:.1f} mm lower than plugged, tip at z {hp.bounds[0][2]:.0f} (wheel top 162), free lift inside the ring {max(free)-hi:.1f} mm')
up=[z for z in free if vol(q,Tk,(0,3,z))<.02 and vol(q,Tk,(0,6,z))<.02 and vol(q,Tk,(0,10,z))<.02 and vol(q,Tk,(0,16,z))<.02]; ok(bool(up),f'plug taken off the hook: lift by {min(up)-hi if up else 0:.1f} mm, then outwards: free over a lift range of {max(up)-min(up) if up else 0:.1f} mm; a knock outwards without lifting is held by the lip: overlap {vol(q,Tk,(0,3,hi+.3)):.1f} mm3')
play=[max((e for e in np.arange(0,12,.5) if vol(q,Tk,(s*e,0,hi+.1))<.02),default=0) for s in (1,-1)]; ok(min(play)>2,f'play of the ring along the hook {play[0]:.1f} and {play[1]:.1f} mm'); ok(all(vol(hp,o)<.01 for o in [B]+pipes+W) and hp.bounds[0][1]>50 and hp.bounds[1][1]<168,f'hung plug touches neither posts nor wheel; drops fall into the basin (y {hp.bounds[0][1]:.0f} to {hp.bounds[1][1]:.0f}, x {hp.bounds[0][0]:.0f} to {hp.bounds[1][0]:.0f})')
r=[(z,vol(C,T,(0,0,z))) for z in (0,.3,1,2,3,4,6,10,14)]; ok(r[0][1]<.02 and max(v for _,v in r)<3,'cap pushed on, overlap mm3 (only the click beads): '+' '.join(f'{z:g}:{v:.2f}' for z,v in r))
print('failed:',bad); sys.exit(bad>0)
