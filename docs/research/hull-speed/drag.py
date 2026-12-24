"""Resistance of small hulls, 0.15-0.30 m, 0.05-0.7 m/s, fresh water.
R = viscous (laminar..turbulent) + immersed base (transom) + bow bluntness + waves (thin ship, gravity + capillary, any number of hulls) + tube ends"""
import numpy as np
g=9.81; rho=998.; nu=1.0e-6; gam=0.072/rho
class Hull:
    """wall-sided-ish thin hull: half breadth f(x,z) on grid, x forward... stern x=-L/2"""
    def __init__(s,x,z,f,dead_bottom=True):   # z<=0 , f[ix,iz]
        s.x,s.z,s.f=x,z,f; s.L=x[-1]-x[0]
        dz=np.gradient(z); 
        s.Ax=2*np.trapezoid(f,z,axis=1)            # section area
        s.vol=np.trapezoid(s.Ax,x); s.Awp=2*np.trapezoid(f[:,-1],x)
        fx=np.gradient(f,x,axis=0)
        s.S=2*np.trapezoid(np.trapezoid(np.sqrt(1+fx**2),z,axis=1),x)+2*np.trapezoid(f[:,0],x)
        s.Iwp=2/3*np.trapezoid(f[:,-1]**3,x)
        s.Abase=s.Ax[0]; s.Abow=s.Ax[-1]; s.Am=s.Ax.max(); s.D=z[-1]-z[0]; s.B=2*f.max()
        s.zb=np.trapezoid(np.trapezoid(f*z,z,axis=1),x)*2/s.vol
def lens(L,B,D,n=2.0,transom=0.,entry=None,nx=121,nz=11,taper=0.):
    """flat bottom hull, waterline B/2*(1-|2x/L|^n); transom=width share left at stern"""
    x=np.linspace(-L/2,L/2,nx); z=np.linspace(-D,0,nz); u=2*x/L
    sh=np.where(u>=0,1-np.abs(u)**(entry or n),1-(1-transom)*np.abs(u)**n)
    return Hull(x,z,np.outer(B/2*sh,1-taper*(-z/D)))
def Rwave(h,U,ys=(0.,),cap=True,nth=700):
    """linear thin-ship wave resistance incl. surface tension; reduces to Michell for gam=0"""
    gm=gam if cap else 1e-12
    fx=np.gradient(h.f,h.x,axis=0)
    fx=fx.copy()
    # closing sources at finite bow / stern are spread by gradient only inside; add end jumps
    c2=U*U; cosmin2=0. 
    # need U^2 cos^2 >= 2 sqrt(g gm)
    c_min2=2*np.sqrt(g*gm)
    if c2<=c_min2: return 0.
    tm=np.arccos(np.sqrt(c_min2/c2))
    s=(np.arange(nth)+.5)/nth; th=tm*(1-(1-s)**2); w=tm*2*(1-s)/nth     # cluster toward tm (sqrt singularity)
    a=c2*np.cos(th)**2; disc=np.sqrt(np.maximum(a*a-4*g*gm,0))
    tot=0.
    for k in ((a-disc)/(2*gm) if cap else g/a, (a+disc)/(2*gm) if cap else None):
        if k is None: continue
        ok=k<2500.
        k_=k[ok]; t_=th[ok]; w_=w[ok]
        if len(k_)==0: continue
        ez=np.exp(np.outer(k_,h.z)); 
        # integrate in z
        dz=np.gradient(h.z); dz[0]*=.5; dz[-1]*=.5
        xg=h.x; dx=np.gradient(xg); dx[0]*=.5; dx[-1]*=.5
        ky=k_*np.sin(t_)
        ph=np.exp(1j*np.outer(k_*np.cos(t_),xg))
        if h.B/h.L<0.15:                             # thin: sources on the centre plane
            F=(ez*dz)@fx.T
        else:                                        # beamy: sources on the real hull sides y=+-f
            cy=np.cos(ky[:,None]*h.f[:,-1][None,:]); F=((ez*dz)@fx.T)*cy
        H=(F*ph)@dx
        sc=lambda e:np.sinc(ky*h.f[e,-1]/np.pi)      # end faces spread over their width
        H=H-((ez*dz)@h.f[-1])*sc(-1)*ph[:,-1]+((ez*dz)@h.f[0])*sc(0)*ph[:,0]*TR
        inter=np.abs(sum(np.exp(1j*k_*np.sin(t_)*y) for y in ys))**2
        Dp=np.abs(g+3*gm*k_**2-2*c2*k_*np.cos(t_)**2)
        Dp=np.maximum(Dp,0.03*g)          # damping rounds the peak at the minimum wave speed
        # viscous damping: finite boundary layer hides very short waves: exp(-k*delta) 
        dl=1.72*np.sqrt(nu*h.L/U)*DAMP
        tot+=4*np.sum(w_*(k_*np.cos(t_))**3/Dp*np.abs(H)**2*inter*np.exp(-2*k_*dl))
    return rho*c2*c2/np.pi*tot
TR=0.5   # share of transom closure that acts as wave source (rest hidden by the wake)
DAMP=1.0
def Cf(Re,mode):
    lam=1.328/np.sqrt(Re)+2.3/Re; tur=0.075/(np.log10(Re)-2)**2
    return lam if mode=="lam" else max(lam,tur) if mode=="tur" else .5*(lam+max(lam,tur))
def Rvisc(h,U,mode="mid",rough=1.0,CDbow=0.8):
    q=.5*rho*U*U; t=h.B/h.L
    # three-dimensional form factor for a surface body, Hoerner streamlined body, eq. thickness
    k=1.0*t*1.2+60*(t*.5)**4*0+K0
    cf=Cf(U*h.L/nu,mode)*rough; F=q*h.S*cf
    Rb=0.
    if h.Abase>1e-8:
        cfb=F/(q*h.Abase); Rb=q*h.Abase*max(0.029/np.sqrt(cfb),CPB)
    Rbow=q*h.Abow*CDbow
    return F*(1+k),Rb,Rbow
K0=0.25
CPB=0.25   # base suction of a wet transom at Re_base ~ 1e3-1e4, calibrated with the toy boat
def Rtube(U,d,dep,ang=90.,n=2,Cd=1.15):
    """tube legs piercing the surface, angle to the flow in degrees; cross-flow principle + skin friction"""
    q=.5*rho*U*U; a=np.radians(ang); l=dep/np.sin(a)
    return n*q*d*l*(Cd*np.sin(a)**3+np.pi*0.02*np.cos(a)**2)
def total(h,U,ys=(0.,),mode="mid",tube=None,rough=1.0,cap=True,wave=1.0):
    F,b,bo=Rvisc(h,U,mode,rough); n=len(ys)
    w=Rwave(h,U,ys,cap)*wave
    t=Rtube(U,**tube) if tube else 0.
    return dict(fric=F*n,base=(b+bo)*n,wave=w,tube=t,tot=F*n+(b+bo)*n+w+t)
def thrust(T0,U,S):
    """pulsed jet: T = T0 - rho*S*vp/pi*U with T0 = rho S vp^2/4 (S = total bore area)"""
    return T0-2/np.pi*np.sqrt(T0*rho*S)*U
