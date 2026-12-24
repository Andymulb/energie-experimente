"""Pictures for ../img. Run run_checks.py first, it leaves the assembled parts in tmp/.
run: uv run --no-project --python 3.13 --with numpy --with trimesh --with shapely --with pillow --with mapbox-earcut --with manifold3d --with scipy --with networkx python pictures.py"""
import subprocess,sys,math,pathlib,numpy as np,trimesh
from PIL import Image,ImageDraw,ImageFont
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
H=pathlib.Path(__file__).resolve().parent; T=str(H.parent.parent.parent/'tools'/'render.py'); A=H/'tmp'; O=A/'img'; O.mkdir(parents=True,exist_ok=True); IMG=H.parent/'img'; IMG.mkdir(exist_ok=True)
COL=dict(welle='#2f7f86',mutter='#e0832f',ritzel='#e0832f',nabe='#f0c040',achse='#9aa3aa',cd1='#cfd8e6',cd2='#cfd8e6',schaufel='#ffffff')
def render(out,parts,*a): subprocess.run(['uv','run','--no-project',T,str(out),*a,*parts],check=True,capture_output=True)
# example wheel of a child: 6 half pieces of installation pipe dia 20, 25 long, open side against the direction of travel (wheel turns about +x)
def blades(n=6):
    L=[]
    for k in range(n):
        th=2*math.pi*k/n; c=np.array([math.cos(th),math.sin(th)])*50        # y, z
        t=np.array([-math.sin(th),math.cos(th)])                              # direction of travel for a turn about +x
        ang=math.atan2(t[1],t[0]); a=np.linspace(ang-math.pi/2,ang+math.pi/2,25)   # closed side leads
        P=np.r_[np.c_[10*np.cos(a),10*np.sin(a)],np.c_[8.5*np.cos(a[::-1]),8.5*np.sin(a[::-1])]]+c
        from shapely.geometry import Polygon; m=trimesh.creation.extrude_polygon(Polygon(P),25); v=m.vertices.copy(); m.vertices=np.c_[v[:,2]-12.5,v[:,0]+84,v[:,1]+102]; m.fix_normals(); L.append(m)
    return trimesh.util.concatenate(L)
blades().export(O/'schaufel.stl')
def f(n): return str(O/'schaufel.stl') if n=='schaufel' else str(A/f'{n}.stl')
def font(s):
    for p in (find_apps.font(),):
        try: return ImageFont.truetype(p,s)
        except OSError: pass
    return ImageFont.load_default()
def sheet(out,tiles,cap,cols):
    I=[Image.open(t).convert('RGB') for t in tiles]; I=[i.crop((0,22,i.width,i.height)) for i in I]; w,h=I[0].size; rows=math.ceil(len(I)/cols); S=Image.new('RGB',(w*cols,(h+44)*rows),'white'); d=ImageDraw.Draw(S); F=font(26)
    for k,(i,c) in enumerate(zip(I,cap)): x,y=(k%cols)*w,(k//cols)*(h+44); S.paste(i,(x,y+44)); d.text((x+12,y+8),c,fill='#222222',font=F)
    S.save(out); print(out,S.size)
def shifted(n,dx):
    m=trimesh.load(f(n),force='mesh'); m.apply_translation([dx,0,0]); p=O/f'{n}_{dx}.stl'; m.export(p); return str(p)
def rod():
    m=trimesh.creation.cylinder(radius=2,height=112,sections=96); m.apply_translation([0,0,44.5]); p=O/'rod.stl'; m.export(p); return str(p)      # as pressed in: 11.5 mm below the gear
if __name__=='__main__':
    op=dict(cd1=':0.35',cd2=':0.35'); P=lambda n,dx=0: (shifted(n,dx) if dx else f(n))+':'+COL[n]+op.get(n,'')
    allp=[P(n) for n in ('welle','mutter','ritzel','nabe','achse','schaufel','cd1','cd2')]
    render(O/'a.png',allp,'--view=-40,25','--size','1100','--zoom','1.35'); render(O/'b.png',allp,'--view=-140,25','--size','1100','--zoom','1.35')
    render(O/'c.png',[P('welle'),P('achse'),P('ritzel')]+[P(n,-62) for n in ('nabe','cd1','cd2','schaufel')]+[P('mutter',-112)],'--view=-125,20','--size','1100','--zoom','1.45')
    render(O/'d.png',[P('cd1',40),P('nabe',0),P('schaufel',-28),P('cd2',-60)],'--view=-125,20','--size','1100','--zoom','1.12')
    sheet(IMG/'overview.png',[O/x for x in ('a.png','b.png','c.png','d.png')],['Assembled, generator side (example wheel with 6 half pipes)','Assembled, nut side','Changing the wheel: one turn of the nut, wheel off, next wheel on','What a child glues: CD, hub, blades, CD'],2)
    S=H.parent/'stl'
    for n,k,cuts,cap in (('Antriebswelle','welle',['y=0,flip','y=0,flip@-55,25'],None),('Spannmutter','mutter',['y=0,flip','y=0,flip@-55,25'],None),('Zahnrad Generator','ritzel',['y=0,flip','y=0,flip@-55,30'],None),('Nabe','nabe',['y=0,flip','y=0,flip@-55,25'],None)):
        s=str(S/f'{n}.stl')+':'+COL[k]; L=[]; cap5='cut'
        for j,a in enumerate(('--view=-50,28','--view=-50,-32','--view=top')+tuple('--cut='+c for c in cuts)+(('--view=front',) if n!='Zahnrad Generator' else ('--view=bottom',))): render(O/f'{k}{j}.png',[s],a,'--size','800','--zoom','1.0' if k=='welle' else '1.15'); L.append(O/f'{k}{j}.png')
        if n=='Antriebswelle':
            cap5='cut with the rod: held in the gear, only guided below the thread'; render(O/f'{k}4.png',[s,rod()+':'+COL['achse']],'--cut=y=0,flip@front','--size','800','--zoom','1.35','--focus=0,0,42,60')
        sheet(IMG/f'{n}.png',L,[f'{n}, as printed','from below (bed side)','from above','cut',cap5,'from the front' if n!='Zahnrad Generator' else 'bed side'],3)
