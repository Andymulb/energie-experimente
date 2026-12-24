"""fit with the real parts of the wheel design: seated, at full side play, lifted and taken out to the rear. usage: with_wheel.py ASM_DIR WHEEL_DIR (bodies of both designs as they stand)"""
import trimesh, numpy as np, sys
d,w=sys.argv[1:3]; L=lambda p: trimesh.load(p,force='mesh'); bad=0
O={n:L(f'{d}/{n}.stl') for n in ('Becken','Generatorlager RF-300','Rohr hinten rechts','Rohr hinten links','Motor RF-300','Speicherbecken','Ablassstutzen 8 mm')}; M={n:L(f'{w}/{n}.stl') for n in ('Antriebswelle','Spannmutter','Zahnrad Generator','Achse 4 mm','CD generatorseitig (Kaufteil)','CD mutterseitig (Kaufteil)')}
for n,m in M.items(): print('    ',n,'x %.2f..%.2f'%tuple(m.bounds[:,0]))
def vol(a,b,t):
    a=a.copy(); a.apply_translation(t); lo=np.maximum(a.bounds[0],b.bounds[0]); hi=np.minimum(a.bounds[1],b.bounds[1])
    if (lo>=hi).any(): return 0.
    m=trimesh.boolean.intersection([a,b],engine='manifold'); return 0. if m.is_empty else m.volume
def ok(c,t): global bad; bad+=not c; print(('ok   ' if c else 'FAIL ')+t)
pad=45.5; play=min(pad-M['Antriebswelle'].bounds[1][0],pad+M['Spannmutter'].bounds[0][0]); ok(abs(play-1)<.03,f'side play {play:.2f} mm per side (wanted 1.0); gear front to the motor at full side play {O["Generatorlager RF-300"].bounds[0][0]-M["Antriebswelle"].bounds[1][0]-play:.2f} mm')
for dx in (-play+.03,0,play-.03):
    r={(n.split()[0],o):round(vol(m,O[o],(dx if n!='Zahnrad Generator' else 0,0,.03)),2) for n,m in M.items() for o in O if not (n=='Zahnrad Generator' and o=='Motor RF-300')}; r={k:v for k,v in r.items() if v>.02}; ok(not r,f'seated, shifted {dx:+.2f}: {r or "no overlap"}')
for t,name in (((0,0,3),''),((.8,0,8),''),((-.8,0,14),''),((0,0,25),''),((0,0,46),'lifted 46 mm'),((0,30,46),'pulled back'),((0,90,46),'over the rear rim')):
    r={(n.split()[0],o):round(vol(m,O[o],t),2) for n,m in M.items() if n!='Zahnrad Generator' for o in O}; r={k:v for k,v in r.items() if v>.02}; ok(not r,f'moved by {t} {name}: {r or "free"}')
print('failed:',bad); sys.exit(bad>0)
