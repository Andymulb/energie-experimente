"""tipping, flow, overflow, pump choice, closing force, press fits and strength with the final geometry and sliced masses. Calculation only. g = 9.81. usage: physics.py ASM_DIR"""
import numpy as np, math, sys, trimesh
from scipy.optimize import brentq
from shapely.geometry import MultiPoint
g=9.81; d=sys.argv[1]; L=lambda n: trimesh.load(f'{d}/{n}.stl',force='mesh'); bad=0
def ok(c,t): global bad; bad+=not c; print(('ok   ' if c else 'FAIL ')+t)
# --- tipping: centres of mass from the bodies, masses from the slicer, foot print from the bodies
B=L('Becken'); foot=np.array(MultiPoint(B.vertices[B.vertices[:,2]<.6][:,:2]).convex_hull.buffer(-.4).exterior.coords)
M=[('Becken',.211),('Speicherbecken',.093),('Ablassstutzen 8 mm',.004),('Stopfen',.010),('Füllstutzen',.004),('Generatorlager RF-300',.009)]+[(f'Rohr {a} {b}',.0307) for a in ('vorn','hinten') for b in ('links','rechts')]
P=[(m,L(n).center_mass) for n,m in M]+[(.022,(52,123,102)),(.112,(8,84,102)),(.050,(0,-20,18)),(.030,(0,-12,190))]      # motor, wheel with shaft, pump, hose with water
def tip(tank,basin,zt,zb):
    Q=P+([(tank,(0,-2,(281.6+zt)/2+3))] if tank else [])+([(basin,(0,60,(1.2+zb)/2))] if basin else []); w=sum(m for m,_ in Q); c=sum(m*np.asarray(p,float) for m,p in Q)/w; F=[]
    for a,b in zip(foot[:-1],foot[1:]):
        t=b-a; n=np.array([t[1],-t[0]])/np.hypot(*t); e=(a-c[:2])@n; n,e=(n,e) if e>0 else (-n,-e); F.append((e*w*g/362,math.degrees(math.atan2(n[1],n[0])),math.degrees(math.atan(e/c[2]))))
    return w,c,min(F),min(f for f,a,_ in F if abs(abs(a)-90)>80),min(f for f,a,_ in F if abs(a+90)<10)
for n,a,lim in (('running, 1.0 l in the bench',(.51,.47,343,23.7),2.5),('running, filled to MAX (1.11 l)',(.51,.58,343,30.9),2.5),('all in the basin, MAX',(0,1.11,0,56.6),2.5),('tank full, basin empty (cannot happen with 1.0 l)',(.49,0,341.6,0),None)):
    w,c,f,s,fr=tip(*a); t=f'tipping, {n}: {w:.2f} kg, centre {c[2]:.0f} mm up; push at the tank rim: weakest {f[0]:.1f} N at {f[1]:.0f} deg, sideways {s:.1f}, to the front {fr:.1f} N; tilts at {f[2]:.0f} deg'
    ok(f[0]>=lim,t+' (aim 2.5 N)') if lim else print('     '+t)
# --- screw clamps on the feet, 200 N each, pad in the middle of the flat plate: the push at the tank rim that lifts the bench off the table (the bench itself taken as stiff)
def clamped(cl,only=lambda n: True):
    w,c,*_=tip(.51,.58,343,30.9); F=[]
    for a,b in zip(foot[:-1],foot[1:]):
        t=b-a; n=np.array([t[1],-t[0]])/np.hypot(*t); n=n if (a-c[:2])@n>0 else -n
        if only(n): F.append((((a-c[:2])@n*w*g+sum(200*((a-np.array(q))@n) for q in cl))/362,math.degrees(math.atan2(n[1],n[0]))))
    return min(F)
RF,LF=(66,-20),(-66,-20)
for n,cl,lim in (('no clamp',[],2.5),('one clamp, on the right front foot',[RF],None),('two clamps, on both front feet',[RF,LF],30)):
    f=clamped(cl); s_=clamped(cl,lambda n: abs(n[0])>.98); t=f'{n}: tips at {f[0]:.0f} N (towards {f[1]:.0f} deg), pushed sideways at {s_[0]:.0f} N' if cl else f'{n}: tips at {f[0]:.1f} N'
    ok(f[0]>=lim,t+f' (aim {lim} N)') if lim else print('     '+t)
print(f'     reach of the clamps when the tower side stands at the edge of the table: rim to the middle of the pad {-20+53} mm')
# --- jets
def Cd(q,L_=19.): return 1/math.sqrt(1+.15+.043*L_/q)
Q8=lambda h,cd=None:(cd or Cd(8))*math.pi/4*64e-6*math.sqrt(2*g*(69.6+h)/1e3)*6e4; Q6=lambda h,cd=None:(cd or Cd(6))*math.pi/4*36e-6*math.sqrt(2*g*(69.6+h)/1e3)*6e4
print(f'     jets at the overflow level (Cd 0.80 .. calculated): 8 mm {Q8(2,.8):.2f} .. {Q8(2):.2f} l/min, 6 mm {Q6(2,.8):.2f} .. {Q6(2):.2f} l/min; a change of the tank level by 3 mm changes the flow by {100*(1-math.sqrt(1-3/72.6)):.1f} %')
# --- overflow with three fins of 0.84 mm: they start 1 mm below the crest
lw=1.5*math.pi*11.2e-3-3*.84e-3
for Q,left in ((4,10),(6,8)): h=(Q/6e4/1.84/lw)**(2/3)*1e3; v=Q/6e4/(math.pi/4*.0135**2); ok(20.4-h>left and 1.5e3*v*v/2/g<38.4,f'overflow at {Q} l/min: {h:.1f} mm over the crest, {20.4-h:.1f} mm left to the rim (limit {left}); the neck needs {1.5e3*v*v/2/g:.0f} of 38 mm height')
# --- pump: curves from the maker's diagram, hose 0.32 m, new cap with 55 mm2 behind the nipple bore of 33 mm2
C={'12 V, 240 l/h, 3 m (DC30A-1230)':[(0,3.0),(1,2.62),(1.3,2.5),(2,2.13),(2.9,1.5),(3.4,1.0),(4,0)],'12 V, 200 l/h (DC30A-1227)':[(0,2.72),(1,2.33),(1.7,2.0),(2,1.84),(3,1.13),(3.85,0)],'12 V, 170 l/h (DC30A-1223)':[(0,2.32),(1,1.92),(2,1.34),(2.5,1.0),(3.48,0)],'9 V, 130 l/h (DC30A-0913)':[(0,1.33),(1,1.0),(2,.6),(2.98,0)],'5 V mini pump (DC30A-0507)':[(0,.72),(1,.42),(1.82,0)]}
def loss(Q,ach,L_): q=Q/6e4; A=np.pi/4*.008**2; v=q/A; Re=max(v*.008/1e-6,1); f=max(64/Re,.3164/Re**.25); return (f*L_/.008+.3)*v*v/2/g+1.34*(q/33e-6)**2/2/g+(q/ach)**2/2/g
lift=.3575-.030; print(f'     power supply: the 12 V, 240 l/h pump takes 4.2 W = {4.2/12:.2f} A (maker), 4 hours = {4.2*4:.0f} Wh; 2.5 m cable 2 x 0.5 mm2 loses {4.2/12*2*2.5*.0175/.5:.2f} V, 2 x 0.14 mm2 {4.2/12*2*2.5*.0175/.14:.2f} V'); print(f'     head the pump sees at 3.5 l/min: {lift+loss(3.5,55e-6,.32):.2f} m')
for n,c in C.items():
    c=np.array(c); q=brentq(lambda q:np.interp(q,c[:,0],c[:,1])-lift-loss(q,55e-6,.32),.01,c[-1,0]); q4=np.interp(-.4,-c[:,1],c[:,0]); print(f'     {n}: {q4:.1f} l/min at 0.4 m -> {q:.2f} l/min here; spare for the overflow with 8 mm {q-Q8(2):+.2f}, with 6 mm {q-Q6(2):+.2f} l/min')
need=lambda Qn: brentq(lambda q4:(lambda k:brentq(lambda q:3.0*(1-(q/k)**1.6)-lift-loss(q,55e-6,.32),.01,k*.999))(q4/(1-.4/3)**(1/1.6))-Qn-.3,.5,9); print(f'     needed at 0.4 m (pump of the 3 m class, 0.3 l/min spare): 8 mm nozzle {need(Q8(2)):.1f} l/min, 6 mm nozzle {need(Q6(2)):.1f} l/min')
# --- plug: closing force; printed with 4 walls it is nearly solid
S=L('Stopfen'); cut=lambda z0,z1:(lambda q:q.volume if not q.is_empty else 0)(trimesh.boolean.intersection([S,trimesh.creation.box(bounds=[[-60,-60,z0],[60,90,z1]])],engine='manifold')); m=.0100; Vw=cut(275,344); push=math.pi*5.5**2*(344-292.5)*1e-6*g
ok(m-Vw*1e-6>.003,f'plug: {1000*m:.0f} g, displaces {Vw/1000:.1f} cm3 when closed, so it sinks by itself with {1000*(m-Vw*1e-6):.1f} g; water presses with another {1000*push/g:.1f} g: closing force {1000*(m*g-Vw*1e-6*g+push):.0f} mN')
# --- press fits: crush curve of one pip (finite elements), in series with pipe and socket
D=np.arange(0,.25,.02); Fp=np.array([0,4.3,10.9,23.5,33.9,52,66,87.2,105,126.8,149.2,172.5,197.1]); k=1/(1/807+1/800)
def pip(b): return 0 if b<=0 else brentq(lambda F:np.interp(b-F/k,D,Fp,left=0)-F,0,300)
for p in (20.,19.85,19.7):
    r=[(s,pip((p-19.8+s)/2),pip((p-20+s)/2)) for s in (0,.2)]; print(f'     pipe {p:5.2f}: '+' | '.join(f'bore {s} mm small: post into the basin {8*a*.55:.0f} N, gauge {4*a*.55/g:.1f} kg, tank on four posts {8*b*.55:.0f} N' for s,a,b in r))
ok(8*pip(.1)*.55<100,f'tank on four posts of 20.0 mm with bores 0.2 mm small: {8*pip(.1)*.55:.0f} N')
# --- strength
def arm(b,t,L_,y): return 1.5*t*y/L_**2*100, 2300*b*t**3*y/4/L_**3
e,F=arm(5.2,1.0,9.1,.30); up=math.pi/4*8**2*.03; ok(e<.8 and 2*F*1.86>2*up,f'cap tongue: strain {e:.2f} % (limit 0.8 across layers), holds {2*F*1.86:.1f} N; a closed 3 m pump pushes {up:.1f} N')
e,F=arm(11.9,1.6,9.8,.20); ok(e<1.2,f'generator mount arm: strain {e:.2f} % (limit 1.2 in layer)')
W=math.pi/32*(15.18**4-13.5**4)/15.18; ok(20*60/W<10,f'riser standing free: 20 N at its top bend it with {20*72/W:.0f} MPa at the foot without and {20*60/W:.0f} MPa above the 3 mm cone (design 10)')
ok(30*8/(9*6**2/6)<10,f'plug hook 9 mm wide: 30 N in the middle: {30*8/(9*6**2/6):.1f} MPa; lip, 10 N outwards: {10*4.5/(9*2.6**2/6):.1f} MPa'); print(f'     plug stem 8 x 9 mm, 10 N sideways at the ring, held at the rim: {10*30/(9*64/6):.1f} MPa; guide pin 5 mm, 2 N at its tip: {2*12/(math.pi*125/32):.1f} MPa')
print('failed:',bad); sys.exit(bad>0)
