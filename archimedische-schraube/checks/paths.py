# /// script
# requires-python = "==3.13.*"
# dependencies = ["pillow==11.3.0"]
# ///
"""paths.py SLICEDIR OUT.png z1,z2,... [--box x0,y0,x1,y1 relative to the part centre] : draw the extrusion lines of single layers in true width"""
import sys, re, math, glob
from PIL import Image, ImageDraw
g=sorted(glob.glob(sys.argv[1]+'/plate_*.gcode'))[0]; zs=[float(v) for v in sys.argv[3].split(',')]; bx=[float(v) for v in sys.argv[5].split(',')] if len(sys.argv)>5 else None
COL={'Outer wall':'#d9541e','Inner wall':'#e8b23a','Sparse infill':'#8a4fbf','Internal solid infill':'#3f7fd1','Top surface':'#c03a5b','Bottom surface':'#3aa0a0','Gap infill':'#222222','Bridge':'#1f9e4a','Overhang wall':'#1040ff','Floating vertical shell':'#58b0e8','Brim':'#999999'}
L=[];z=0;cur='';w=.42;x=y=0.;lay={};rel=True;allp=[]
for line in open(g,errors='ignore'):
    if line.startswith('; Z_HEIGHT:'): z=round(float(line.split(':')[1]),2)
    elif line.startswith('; FEATURE:'): cur=line.split(':')[1].strip()
    elif line.startswith('; LINE_WIDTH:'): w=float(line.split(':')[1])
    elif line[:3] in('G1 ','G2 ','G3 ','G0 '):
        m=dict(re.findall(r'([XYEIJ])(-?[\d.]+)',line)); nx,ny=float(m.get('X',x)),float(m.get('Y',y)); e=float(m.get('E',0))
        if e>0 and ('X' in m or 'Y' in m) and cur and cur!='Custom':
            pts=[(x,y),(nx,ny)]
            if line[1] in '23' and 'I' in m:
                cx,cy=x+float(m['I']),y+float(m.get('J',0)); r=math.hypot(x-cx,y-cy); a0=math.atan2(y-cy,x-cx); a1=math.atan2(ny-cy,nx-cx); da=(a1-a0)%(2*math.pi) if line[1]=='3' else -((a0-a1)%(2*math.pi)); k=max(2,int(abs(da)*r/.3)); pts=[(cx+r*math.cos(a0+da*i/k),cy+r*math.sin(a0+da*i/k)) for i in range(k+1)]
            lay.setdefault(z,[]).append((cur,w,pts)); 
            if z>1 and cur!='Brim': allp+=[pts[0],pts[-1]]
        x,y=nx,ny
cx=(min(p[0] for p in allp)+max(p[0] for p in allp))/2; cy=(min(p[1] for p in allp)+max(p[1] for p in allp))/2; print('centre',round(cx,1),round(cy,1),'size',round(max(p[0] for p in allp)-min(p[0] for p in allp),1),round(max(p[1] for p in allp)-min(p[1] for p in allp),1))
S=[]; 
for zq in zs:
    k=min(lay,key=lambda v:abs(v-zq)); b=bx or [min(p[0] for p in allp)-cx-1,min(p[1] for p in allp)-cy-1,max(p[0] for p in allp)-cx+1,max(p[1] for p in allp)-cy+1]; sc=900/max(b[2]-b[0],b[3]-b[1]); im=Image.new('RGB',(int((b[2]-b[0])*sc),int((b[3]-b[1])*sc)),'white'); d=ImageDraw.Draw(im)
    for f,wd,pts in lay[k]: d.line([((p[0]-cx-b[0])*sc,im.height-(p[1]-cy-b[1])*sc) for p in pts],fill=COL.get(f,'#555555'),width=max(1,round(wd*sc*.92)),joint='curve')
    d.text((6,4),'z %.2f'%k,fill='black'); S.append(im)
W=sum(i.width for i in S)+10*len(S); o=Image.new('RGB',(W,max(i.height for i in S)),'#dddddd'); x=0
for i in S: o.paste(i,(x,0)); x+=i.width+10
o.save(sys.argv[2]); print(o.size)
