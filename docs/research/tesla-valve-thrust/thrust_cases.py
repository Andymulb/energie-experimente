"""Compares the thrust of the boat with and without the Tesla valve at the bow.
run: uv run --no-project --python 3.13 --with numpy --with scipy --with numba python thrust_cases.py"""
from thrust_model import *
import itertools
V,f=0.5e-6,8
print('=== A grid: classic thrust and today valve, stern bore 4 / 5 / 3 mm')
for d in (4e-3,5e-3,3e-3):
    for v,ff in itertools.product((0.3e-6,0.5e-6,1.0e-6),(5,8,15)):
        c=case(v,ff,d=d,bow=None); a=case(v,ff,d=d); b=case(v,ff,d=d,blocked=True)
        print(f'd {d*1e3:.0f}  V {v*1e6:.1f}  f {ff:2d} | classic {net(c)*1e3:6.2f} mN  pk {c["pk"]/1e3:5.1f} kPa  u {c["u"]:.2f} | free: {100*net(a)/net(c):3.0f} % (Tb {a["Tb"]*1e3:.2f}) pumped {a["net"]*1e6:.2f} ml/s Re {a["Re"]:4.0f} | no net flow: {100*net(b)/net(c):3.0f} %  head {b["H"]:6.0f} Pa')
print('=== B variants, V 0.5 ml, 8 Hz, bore 4 mm'); c=case(V,f,bow=None); T0=net(c)
print('classic',T0*1e3)
for bow in ('ideal','open',(5,2e-3,24),(5,2e-3,16),(5,2e-3,12),(5,2e-3,8),(5,2e-3,4),(5,2e-3,2),(5,2e-3,0),(3,2e-3,24),(1,2e-3,24),(1,2e-3,8),(5,3e-3,16),(3,3e-3,16),(3,3e-3,5),(1,3e-3,5),(3,4e-3,12),(3,4e-3,4),(1,4e-3,12),(1,4e-3,4)):
    a=case(V,f,bow=bow,n=4000 if bow=='ideal' else 800); b=case(V,f,bow=bow,blocked=True) if bow!='ideal' else None
    print(f'{str(bow):18s} net {100*net(a)/T0:4.0f} %  Tb {a["Tb"]*1e3:.2f}  pumped {a["net"]*1e6:5.2f} ml/s = {100*a["net"]/(V*f):3.0f} % of V*f  Re {a["Re"]:5.0f} | no net flow {100*net(b)/T0 if b else float("nan"):4.0f} % head {b["H"] if b else float("nan"):6.0f} Pa')
r=case(V,f,rev=True); rb=case(V,f,rev=True,blocked=True); print(f'reversed valve      net {100*net(r)/T0:4.0f} %  pumped {r["net"]*1e6:.2f} | no net flow {100*net(rb)/T0:.0f} %')
print('=== C equal peak pressure (4 kPa) and equal indicated power (2 mW), own resonance, gas volume 2.5 ml')
for mode,tg in (('pk',4000.0),('W',2e-3)):
    base=None
    for name,bow,ex,bl in (('one stern exit',None,1,False),('two stern exits',None,2,False),('today free',(5,2e-3,24),1,False),('today no net flow',(5,2e-3,24),1,True),('5x2 8 loops',(5,2e-3,8),1,True),('3x3 mm 5 loops/layer x1',(3,3e-3,5),1,True),('1x4 mm 4 loops',(1,4e-3,4),1,True),('ideal check valve','ideal',1,False)):
        ff,v,T,rr=equal(mode,tg,bow,exits=ex,blocked=bl,n=3000 if bow=='ideal' else 800); base=base or T
        print(f'{mode:3s} {name:26s} f {ff:5.1f} Hz  stroke {v*1e6:.2f} ml  thrust {T*1e3:5.2f} mN = {100*T/base:4.0f} %  jet {rr["u"]:.2f} m/s  pumped {rr["net"]*1e6:.2f}')
print('=== D uncertainty of today valve, V 0.5 ml, 8 Hz: net thrust in % of classic (free / no net flow)')
for lab,kw in (('nominal',{}),('loss x0.7',dict(kscale=.7)),('loss x1.5',dict(kscale=1.5)),('diodicity excess x0.5',dict(dscale=.5)),('diodicity excess x2 (pulsation boost)',dict(dscale=2.)),('stern leg 80 mm',dict(Ls=.08)),('stern leg 180 mm',dict(Ls=.18)),('stern bore 5',dict(d=5e-3)),('stern bore 3',dict(d=3e-3)),('inertia of valve x0.8',dict(Leff=6.8)),('inertia x1.2',dict(Leff=10.2))):
    c=case(V,f,bow=None,**{k:v for k,v in kw.items() if k in('d','Ls')}); a=case(V,f,**kw); b=case(V,f,blocked=True,**kw)
    print(f'{lab:40s} {100*net(a)/net(c):4.0f} / {100*net(b)/net(c):4.0f} %   pumped {a["net"]*1e6:.2f} ml/s')
rng=np.random.default_rng(1); S=[]
for _ in range(400):
    kw=dict(kscale=rng.uniform(.7,1.4),dscale=rng.uniform(.6,1.8),Leff=rng.uniform(6.8,10.2),Ls=rng.uniform(.08,.18),d=rng.choice([4e-3,5e-3]),Kx=rng.uniform(1.5,5),Kb=rng.uniform(.5,2),Kin=rng.uniform(1.2,2.0)); v=rng.uniform(.3e-6,1e-6); ff=rng.uniform(5,15)
    c=case(v,ff,bow=None,**{k:kw[k] for k in('d','Ls','Kb','Kin')}); S.append((net(case(v,ff,**kw))/net(c),net(case(v,ff,blocked=True,**kw))/net(c)))
S=np.array(S)*100; print('Monte Carlo 400: free 5/50/95 %%: %s   no net flow: %s   max %s'%(np.round(np.percentile(S[:,0],[5,50,95])),np.round(np.percentile(S[:,1],[5,50,95])),np.round(S.max(0))))
