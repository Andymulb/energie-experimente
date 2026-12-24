"""trace.py RUNDIR : follow every particle that is poured over the trough end; where does the missed water cross the height of the bowl edge, and had it been in the bowl before?"""
import sys,json,glob,numpy as np
CA,SA=np.cos(np.radians(35)),np.sin(np.radians(35))
for d in sys.argv[1:]:
    F=sorted(glob.glob(d+"/p*.npy")); X=np.stack([np.load(f)[:,:3] for f in F]); V=json.load(open(d+"/log.json"))["dx"]**3/1000; n=X.shape[1]; T,N=X.shape[:2]; x,y,z=X[...,0],X[...,1],X[...,2]; s=CA*x+SA*(z-14.6); h=-SA*x+CA*(z-14.6); r=np.hypot(h,y)
    pour=(s>126)&(r<30)&(z>58); t0=np.where(pour.any(0),pour.argmax(0),9999); idx=np.arange(T)[:,None]; after=idx>t0; brook=after&(y>25.2)&(x<98)&(z>41-2); miss=after&(z<39)&(y<25)
    tb=np.where(brook.any(0),brook.argmax(0),9999); tm=np.where(miss.any(0),miss.argmax(0),9999); M=np.flatnonzero((tm<9999)&(tm<tb)&(t0>14)); G=np.flatnonzero((tb<9999)&(tb<tm)&(t0>14)); print(d,"poured after 0.3 s: missed %.2f ml, brook %.2f ml"%(len(M)*V,len(G)*V))
    # had the missed water been deep in the channel (within 8 mm of the wall and below z 62)?
    wallx=120.2-x; inb=np.zeros(len(M),bool); cross=[]; pre=[]
    for k,i in enumerate(M):
        a,b=t0[i],tm[i]; seg=slice(a,b+1); inb[k]=((wallx[seg,i]<8)&(z[seg,i]<62)).any() or ((y[seg,i]>20)&(z[seg,i]<58)&(np.hypot(np.maximum(x[seg,i]-100.2,0),np.maximum(y[seg,i]-15,0))>12)).any()
        j=a+np.argmax(z[seg,i]<54); cross.append((x[j,i],y[j,i])); pre.append((x[a,i],y[a,i],z[a,i]))
    cross=np.array(cross); pre=np.array(pre); print("   of the missed water %.0f %% had already been in the channel, %.0f %% never reached it"%(100*inb.mean(),100*(1-inb.mean())))
    for nm,m in (("had been in the channel",inb),("never in the channel",~inb)):
        c=cross[m]; H,_,_=np.histogram2d(c[:,0],c[:,1],bins=[[0,95,100,103,106,109,112,121],[-31,-20,-12,-4,4,12,20,36]]); print("  ",nm,"- place where it falls through z 54, ml (rows x 0..95..100..103..106..109..112..121, columns y -31 -20 -12 -4 4 12 20 36)"); print("     "+"\n     ".join(" ".join("%5.2f"%(v*V) for v in q) for q in H))
    print("   poured from: x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f"%(*np.percentile(pre[:,0],[5,95]),*np.percentile(pre[:,1],[5,95]),*np.percentile(pre[:,2],[5,95])))
