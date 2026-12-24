"""small voxel finite element helper (8-node bricks with Wilson modes, direct solver)"""
import numpy as np, trimesh, time
import scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy import ndimage
from PIL import Image, ImageDraw
sg=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
class Vox:
    def __init__(s,mesh,lo,hi,h,E,fix,nu=.36):
        lo,hi=np.array(lo,float),np.array(hi,float); n=np.round((hi-lo)/h).astype(int); zs=lo[2]+h*(np.arange(n[2])+.5); V=np.zeros(n[::-1],bool)
        for k,q in enumerate(mesh.section_multiplane([0,0,0],[0,0,1],zs)):
            if q is None: continue
            T=q.metadata['to_3D']; a=np.zeros((n[1]*4,n[0]*4),bool)
            for loop in q.discrete:
                p=np.asarray(loop)@T[:2,:2].T+T[:2,3]; im=Image.new('1',(n[0]*4,n[1]*4),0); ImageDraw.Draw(im).polygon([((x-lo[0])/h*4,(y-lo[1])/h*4) for x,y in p],fill=1); a^=np.asarray(im,bool)
            V[k]=a.reshape(n[1],4,n[0],4).mean((1,3))>.5
        lab,m=ndimage.label(V); V=lab==np.argmax(np.bincount(lab[lab>0])); el=np.argwhere(V); s.ne=ne=len(el); nn=n+1; nid=lambda k,j,i:(k*nn[1]+j)*nn[0]+i; k,j,i=el.T
        con=np.stack([nid(k,j,i),nid(k,j,i+1),nid(k,j+1,i+1),nid(k,j+1,i),nid(k+1,j,i),nid(k+1,j,i+1),nid(k+1,j+1,i+1),nid(k+1,j+1,i)],1); used,inv=np.unique(con,return_inverse=True); con=inv.reshape(con.shape); s.N=N=len(used)
        s.P=np.c_[used%nn[0],(used//nn[0])%nn[1],used//(nn[0]*nn[1])]*h+lo; s.C=lo+(el[:,::-1]+.5)*h; s.h=h
        c=E/((1+nu)*(1-2*nu)); s.D=np.zeros((6,6)); s.D[:3,:3]=c*nu; s.D[range(3),range(3)]=c*(1-nu); s.D[range(3,6),range(3,6)]=c*(1-2*nu)/2
        g=1/3**.5; K=np.zeros((33,33))
        for a in(-g,g):
            for b in(-g,g):
                for d in(-g,g): M=s.B(a,b,d); K+=M.T@s.D@M*(h/2)**3
        s.K=K; Ke=K[:24,:24]-K[:24,24:]@np.linalg.solve(K[24:,24:],K[24:,:24]); s.ed=ed=(3*con[:,:,None]+np.arange(3)).reshape(ne,24)
        A=sp.csr_matrix((np.tile(Ke.ravel(),ne),(np.repeat(ed,24,1).ravel(),np.tile(ed,(1,24)).ravel())),(3*N,3*N)); f=fix(s.P); s.fr=np.setdiff1d(np.arange(3*N),(3*np.where(f)[0][:,None]+np.arange(3)).ravel()); t=time.time()
        s.LU=sl.splu(A[s.fr][:,s.fr].tocsc(),permc_spec='MMD_AT_PLUS_A',options=dict(SymmetricMode=True)); print(f'[{ne} voxels of {h} mm, {len(s.fr)} dof, {f.sum()} nodes held, {time.time()-t:.0f} s]',flush=True)
    def B(s,a,b,c):
        h=s.h; d=np.stack([sg[:,0]*(1+sg[:,1]*b)*(1+sg[:,2]*c),sg[:,1]*(1+sg[:,0]*a)*(1+sg[:,2]*c),sg[:,2]*(1+sg[:,0]*a)*(1+sg[:,1]*b)],1)/8*2/h; M=np.zeros((6,33))
        def put(q,x,y,z): M[0,q]=x; M[1,q+1]=y; M[2,q+2]=z; M[3,q]=y; M[3,q+1]=x; M[4,q+1]=z; M[4,q+2]=y; M[5,q]=z; M[5,q+2]=x
        for q in range(8): put(3*q,*d[q])
        for q,v in enumerate(((-4*a/h,0,0),(0,-4*b/h,0),(0,0,-4*c/h))): put(24+3*q,*v)
        return M
    def solve(s,loads,m=8):
        f=np.zeros(3*s.N); s.at=[]
        for p,v in loads:
            q=np.argsort(np.linalg.norm(s.P-np.array(p),axis=1))[:m]; s.at.append(q)
            for c in range(3): f[3*q+c]+=v[c]/m
        u=np.zeros(3*s.N); u[s.fr]=s.LU.solve(f[s.fr]); al=-np.linalg.solve(s.K[24:,24:],s.K[24:,:24]@u[s.ed].T).T; q=np.c_[u[s.ed],al]; best=np.full(s.ne,-1e9); bz=best.copy()
        for face in ((0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            S=(q@s.B(*face).T)@s.D; T=np.zeros((s.ne,3,3)); T[:,0,0],T[:,1,1],T[:,2,2]=S[:,0],S[:,1],S[:,2]; T[:,0,1]=T[:,1,0]=S[:,3]; T[:,1,2]=T[:,2,1]=S[:,4]; T[:,0,2]=T[:,2,0]=S[:,5]; best=np.maximum(best,np.linalg.eigvalsh(T)[:,2]); bz=np.maximum(bz,S[:,2])
        U=u.reshape(-1,3); s.move=[float(np.dot(U[a].mean(0),np.array(v)/np.linalg.norm(v))) for a,(p,v) in zip(s.at,loads)]; return U,best,bz
