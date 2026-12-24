"""seams.py GCODE... : where do the four wall lines of the basin have their seams, and how many lines are unbroken at the weakest place of each layer below the brook"""
import sys,numpy as np
from gcread import read,C,F,FEAT
for p in sys.argv[1:]:
    s0,h=read(p); objs=[o for o in np.unique(s0[:,C['obj']]) if o>=0]
    for o in objs:
        s=s0[s0[:,C['obj']]==o]; order=np.r_[0,np.flatnonzero(np.diff(s[:,C['path']]))+1,len(s)]; P={}
        q=s[(s[:,1]>5)&(s[:,1]<30)&(s[:,C['feat']]==F['Outer wall'])]
        if not len(q): continue
        x0,x1,y0,y1=min(q[:,3].min(),q[:,5].min()),max(q[:,3].max(),q[:,5].max()),min(q[:,4].min(),q[:,6].min()),max(q[:,4].max(),q[:,6].max())
        for a,b in zip(order[:-1],order[1:]):
            q=s[a:b]
            if FEAT[int(q[0,C['feat']])] not in ('Outer wall','Inner wall') or not 1.3<q[0,1]<=41: continue
            L=np.hypot(q[:,5]-q[:,3],q[:,6]-q[:,4]).sum()
            if L>250: P.setdefault(round(q[0,1],2),[]).append((L,(q[0,3]+q[-1,5])/2,(q[0,4]+q[-1,6])/2))
        if len(P)<50: continue
        W=[];D=[];pos=[]
        for z,g in sorted(P.items()):
            g=sorted(g)
            if len(g)<4 or z>32.2: continue
            X=np.array([t[1:] for t in (g[:2]+g[-2:])]); W.append(4-max(sum(np.hypot(*(X[j]-X[k]))<2.2 for k in range(4)) for j in range(4))); D.append(min(np.hypot(*(X[i]-X[j])) for i in (0,1) for j in (2,3))); pos.append((z,*X.ravel()))
        W=np.array(W); D=np.array(D); pos=np.array(pos); mir=x1-x0>y1-y0
        print(p.split('/')[-2],"object",int(o),"layers",len(W),"| unbroken lines at the weakest place:",{k:int((W==k).sum()) for k in range(5)},"| smallest distance between inner and outer seams: min %.1f median %.1f mm"%(D.min(),np.median(D)))
        for a,b in ((1.3,10),(10,20),(20,32.2)):
            q=pos[(pos[:,0]>a)&(pos[:,0]<=b)]; print("    z %4.1f-%4.1f inner seam at x %.0f y %.0f, outer at x %.0f y %.0f  (part centre 0,0; box %.0f x %.0f)"%(a,b,*(np.median(q[:,1])-(x0+x1)/2,np.median(q[:,2])-(y0+y1)/2,np.median(q[:,7])-(x0+x1)/2,np.median(q[:,8])-(y0+y1)/2),x1-x0,y1-y0))
