"""Lumped oscillating-flow model (numba). SI units; flow positive = out of the boiler.
Branch s = stern tube (open jet), branch b = bow port through the Tesla valve. Bubble volume V(t)=V0+dV/2 sin(wt) is imposed.
blocked=True: a slow hydrostatic restoring head keeps the net flow through the boiler at zero (steam bubble separates both water columns)."""
import numpy as np, json, os
from numba import njit
from scipy.special import jv
RHO, NU = 998.0, 1.0e-6
HERE = os.path.dirname(os.path.abspath(__file__))
TAB = json.load(open(HERE+'/loss_table.json'))
VISC = 230.0


def womersley(d, L, n, f):
    R = d/2; A = n*np.pi*R*R; w = 2*np.pi*f; z = R*np.sqrt(w/NU)*np.exp(3j*np.pi/4)
    F = 2*jv(1, z)/(z*jv(0, z)); Z = 1j*w*RHO*L/A/(1-F)
    return Z.real, Z.imag/w, 8*NU*RHO*L/(R*R)/A


@njit(cache=True)
def kloop(Re, LR, LK):
    l = np.log(Re)
    if l <= LR[0]: return np.exp(LK[0]-(l-LR[0])*0.95)
    if l >= LR[-1]: return np.exp(LK[-1])
    i = 0
    while LR[i+1] < l: i += 1
    t = (l-LR[i])/(LR[i+1]-LR[i]); return np.exp(LK[i]*(1-t)+LK[i+1]*t)


@njit(cache=True)
def tube_loss(Q, T):
    # T = d, A, R, L, Kb, Kin
    u = Q/T[1]; a = abs(u); Re = a*T[0]/1e-6+1e-9; v = T[2]*abs(Q)
    if Re > 2300: v = max(v, 0.316*Re**-0.25*T[3]/T[0]*0.5*998.0*u*u)
    return np.sign(Q)*(v+(T[4]+(T[5] if Q < 0 else 0.0))*0.5*998.0*u*u)


@njit(cache=True)
def valve_loss(Q, B, LRo, LKo, LRi, LKi):
    # B = D, A, N, Rlin, enh-1, Kx, Atube, kscale, Kin
    a = abs(Q)/B[1]; Re = a*B[0]/1e-6+1e-9
    k = kloop(Re, LRo, LKo) if Q > 0 else kloop(Re, LRi, LKi)
    K = B[7]*B[2]*(k+B[4]*230.0/Re)+B[5]+(B[8] if Q < 0 else 0.0)
    return B[3]*Q+np.sign(Q)*0.5*998.0*(K*a*a+(Q/B[6])**2)


@njit(cache=True)
def integ(dV, f, Is, T, Ib, B, LRo, LKo, LRi, LKi, kind, blocked, cyc, n):
    # kind 0: valve/tube at bow, 1: ideal check valve at bow, 2: bow is a plain tube with parameters B[:6]
    w = 2*np.pi*f; h = 1/(f*n); amp = np.pi*f*dV; I = Is+Ib; g = I*(0.08*w)**2 if blocked else 0.0
    q = amp*Ib/I; X = 0.0; Qs = np.empty(n); Qb = np.empty(n)
    for j in range(cyc*n):
        t = j*h
        def_q = 0.0
        k = np.zeros(4); m = np.zeros(4)
        for s in range(4):
            dt = 0.0 if s == 0 else (h if s == 3 else h/2)
            qq = q+(0.0 if s == 0 else dt*k[s-1]); XX = X+(0.0 if s == 0 else dt*m[s-1])
            Qt = amp*np.cos(w*(t+dt)); dQt = -amp*w*np.sin(w*(t+dt)); qb = Qt-qq
            lb = tube_loss(qb, B) if kind == 2 else valve_loss(qb, B, LRo, LKo, LRi, LKi)
            k[s] = (Ib*dQt+lb-tube_loss(qq, T)+g*XX)/I; m[s] = qb      # X = displaced volume of the bow column
        q = q+h/6*(k[0]+2*k[1]+2*k[2]+k[3]); X = X+h/6*(m[0]+2*m[1]+2*m[2]+m[3])
        Qt = amp*np.cos(w*(t+h))
        if kind == 1 and Qt-q > 0: q = Qt
        i = j % n; Qs[i] = q; Qb[i] = Qt-q
    return Qs, Qb, g*X


def case(dV, f, d=4e-3, Ls=0.12, bow=(5, 2e-3, 24), blocked=False, rev=False, kscale=1.0, dscale=1.0, Leff=8.5, Lt=0.055, Lm=0.10, Kx=3.0,
         Kb=1.0, Kin=1.5, tab=None, cyc=None, n=800, dt=None):
    """bow: None closed | 'open' plain tube like the stern | 'ideal' | (channels, bore, loops)"""
    A = np.pi*d*d/4; Rs, Is, _ = womersley(d, Ls, 1, f); T = np.array([d, A, Rs, Ls, Kb, Kin]); w = 2*np.pi*f
    if bow is None:
        t = np.arange(n)/n/f; q = np.pi*f*dV*np.cos(w*t); p = -Is*np.pi*f*dV*w*np.sin(w*t)+np.array([tube_loss(x, T) for x in q]); Qb = 0*q
        return dict(Ts=RHO*np.mean(np.maximum(q, 0)**2)/A, Tb=0.0, net=0.0, pk=np.abs(p).max(), W=np.mean(p*q), u=np.abs(q).max()/A, Re=0, H=0.0, I=Is, Qs=q, Qb=Qb)
    tb = tab or TAB; dt = dt or d
    if bow == 'open': B = np.r_[T, 0, 0, 0]; Ib = Is; kind = 2; Ab = A; D = d
    else:
        nn, D, N = (1, d, 0) if bow == 'ideal' else bow
        Ab = nn*np.pi*D*D/4; Rt, It, _ = womersley(dt, Lt, 1, f); Rm, Im, _ = womersley(max(4.47e-3, np.sqrt(nn)*D), Lm, 1, f)
        Rw, _, Rp = womersley(D, 1.0, nn, f)
        Ib = It+Im+RHO*(N*Leff*1e-3*(D/2e-3)+0.03)/Ab
        B = np.array([D, Ab, N, Rt+Rm, Rw/Rp-1, Kx if N else 1.0, np.pi*dt*dt/4, kscale, Kin]); kind = 1 if bow == 'ideal' else 0
    o, i = ('hard', 'easy') if not rev else ('easy', 'hard')
    Ko = np.array(tb[o][1]); Ki = np.array(tb[i][1])
    if dscale != 1.0:                                   # scale the diodicity excess of the hard direction
        kk = Ko if not rev else Ki; r = np.array(tb['hard'][0]); e = np.exp(np.interp(np.log(r), np.log(tb['easy'][0]), np.log(tb['easy'][1])))
        new = e+(np.array(tb['hard'][1])-e)*dscale
        if not rev: Ko = new
        else: Ki = new
    cyc = cyc or (90 if blocked else 40)
    Qs, Qb, H = integ(dV, f, Is, T, Ib, B, np.log(np.array(tb[o][0])), np.log(Ko), np.log(np.array(tb[i][0])), np.log(Ki), kind, blocked, cyc, n)
    h = 1/(f*n); dq = (np.roll(Qs, -1)-np.roll(Qs, 1))/(2*h); p = Is*dq+np.array([tube_loss(x, T) for x in Qs])
    return dict(Ts=RHO*np.mean(np.maximum(Qs, 0)**2)/A, Tb=RHO*np.mean(np.maximum(Qb, 0)**2)/Ab, net=-Qb.mean(), pk=np.percentile(np.abs(p-p.mean()), 98), W=np.mean(p*(Qs+Qb)),
                u=np.abs(Qs).max()/A, Re=np.abs(Qb).max()/Ab*D/NU, H=H, I=Is*Ib/(Is+Ib), Qs=Qs, Qb=Qb)


def net(r): return r['Ts']-r['Tb']


def equal(mode, target, bow, V0=2.5e-6, kappa=1.1, exits=1, **k):
    """stroke and resonance frequency at which the engine reaches the target peak pressure (mode 'pk') or indicated power (mode 'W')"""
    I = case(0.3e-6, 9.0, bow=bow, **k)['I']/exits; f = np.sqrt(kappa*1e5/(V0*I))/2/np.pi
    lo, hi = np.log(0.01e-6), np.log(6e-6)
    for _ in range(26):
        m = (lo+hi)/2; r = case(np.exp(m)/exits, f, bow=bow, **k); v = r[mode]*(exits if mode == 'W' else 1)
        if v > target: hi = m
        else: lo = m
    return f, np.exp(m), net(r)*exits, r
