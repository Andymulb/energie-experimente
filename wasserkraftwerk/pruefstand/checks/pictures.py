"""pictures for README.md. usage: pictures.py ASM_DIR WHEEL_DIR ../../../tools/render.py (bodies of both designs as they stand in the assembly; run motion.py on ASM_DIR first, it leaves the hanging plug there). Needs numpy, trimesh, shapely"""
import subprocess, sys, pathlib, math, numpy as np, trimesh
from shapely.geometry import Polygon
a,w,R=sys.argv[1:4]; img=pathlib.Path(__file__).resolve().parent.parent/'img'; B,O,RED,G='#3f7fa8','#e39a2d','#c8452f','#8fbf7f'
p=lambda n,c,o='': f'{a}/{n}.stl:{c}'+(f':{o}' if o else ''); q=lambda n,c,o='': f'{w}/{n}.stl:{c}'+(f':{o}' if o else '')
def go(out,args,parts): subprocess.run(['uv','run','--no-project',R,str(img/out),'--plain',*args,*parts],check=True,capture_output=True); print(out,flush=True)
# example wheel: six half pipes between the CDs, closed side ahead
def blade(k):
    th=math.pi*k/3; c=np.array([math.cos(th),math.sin(th)])*50; u=np.linspace(th,th+math.pi,33); m=trimesh.creation.extrude_polygon(Polygon(np.r_[np.c_[10*np.cos(u),10*np.sin(u)],np.c_[8.5*np.cos(u[::-1]),8.5*np.sin(u[::-1])]]+c),25); v=m.vertices.copy(); m.vertices=np.c_[v[:,2]-12.5,v[:,0]+84,v[:,1]+102]; m.fix_normals(); return m
trimesh.util.concatenate([blade(k) for k in range(6)]).export(f'{w}/_blades.stl')
wheel=[q('_blades','#f4f4f0'),q('Nabe','#f0c040'),q('Antriebswelle',G),q('Spannmutter',G),q('Zahnrad Generator',G),q('Achse 4 mm','#bbbbbb'),q('CD generatorseitig (Kaufteil)','#cfcfe0','.45'),q('CD mutterseitig (Kaufteil)','#cfcfe0','.45')]
bench=[p('Becken',B),p('Speicherbecken',B),p('Stopfen',RED),p('Füllstutzen',O),p('Ablassstutzen 8 mm',O),p('Generatorlager RF-300',O),p('Motor RF-300','#5a5f63'),p('Schlauch','#4f9f57'),p('Pumpe (Beispiel)','#4a4f54')]+[p('Rohr '+n,'#d9dcde') for n in ('vorn links','vorn rechts','hinten links','hinten rechts')]
go('overview.png',['--view=-50,24','--view=140,28','--cols','2','--size','1000'],bench+wheel)
go('section.png',['--cut','x=-0.01@right','--view=-150,38','--cols','2','--size','1000'],bench+wheel+[p('Klarsichtfolie (Extra)','#9fd3e8','.22')])
go('Becken.png',['--view=-60,40','--view=150,32','--cut','x=0@-30,18','--cut','x=38@right','--cols','2','--size','760'],[p('Becken',B)])
go('Speicherbecken.png',['--view=-60,45','--view=130,30','--view','under','--cut','x=-38@right','--cut','x=0@right','--cut','y=38@back','--cols','3','--size','640'],[p('Speicherbecken',B)])
hung=pathlib.Path(a)/'_plug_hung.stl'
go('Stopfen.png',['--view=-60,20','--cut','x=0@right','--cols','2','--size','700'],[p('Stopfen',RED),p('Ablassstutzen 8 mm',O)])
if hung.exists(): go('plug-on-hook.png',['--view=125,18','--cut','x=-32@right','--cols','2','--size','800','--focus=-20,45,310,75'],[p('Speicherbecken',B),f'{hung}:{RED}',p('Ablassstutzen 8 mm',O),p('Füllstutzen',O)])
go('Füllstutzen.png',['--view=-60,35','--view=-60,-35','--cut','x=0@right','--cols','3','--size','560'],[p('Füllstutzen',O)])
for n in ('Ablassstutzen 8 mm','Ablassstutzen 6 mm'): go(f'{n}.png',['--view=-60,40','--view=-60,-25','--view','top','--cols','3','--size','480'],[p(n,O)])
for n in ('Generatorlager RF-300','Generatorlager 130','Generatorlager Original'): go(f'{n}.png',['--view=30,20','--view=150,20','--view','left','--cols','3','--size','480'],[p(n,O)])
go('Pfosten.png',['--view=-155,22','--cut','y=-90@back','--cols','2','--size','560','--focus=-111,-90,9.2,17'],[p('Pfosten','#c9ccce')]); go('Passprobe.png',['--view=-60,40','--view','top','--cut','y=0,flip@front','--cols','3','--size','520'],[p('Passprobe','#8a9aa3')]); go('Dichtprobe.png',['--view=-60,35','--cut','x=-115@right','--cols','2','--size','480'],[p('Dichtprobe','#8a9aa3')])
go('water-marks.png',['--view=-150,40','--cut','x=20,flip@left','--cols','2','--size','700','--focus','48,141,45,34'],[p('Becken',B)])
