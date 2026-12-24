"""strength of tower and bearing bracket: linear elastic, quadratic tetrahedra on the exact STEP body, load of a hand at the crank.
Meshing and set-up on the CPU, the equations are solved on the graphics chip (Taichi, Metal; single precision with double precision correction).
run: uv run --no-project --python 3.11 --with taichi --with numpy --with scipy --with gmsh python strength.py Becken.step --s0 129 --handle 171.6 [--size 1.0] [--F 20]
The region x > 62, z > 24 is cut out and held at the cut faces. The force at the middle of the handle is carried by the lower socket (s = -4.5) and by the
rigid seat of the upper bearing (or, upwards, by its lips); a pull along the axis acts on the mouth of the seat (cone of the screw)."""
import sys, math, time, argparse, numpy as np, scipy.sparse as sp
ap = argparse.ArgumentParser(); ap.add_argument("step"); ap.add_argument("--s0", type=float, default=129.); ap.add_argument("--handle", type=float, default=171.6); ap.add_argument("--size", type=float, default=1.0); ap.add_argument("--coarse", type=float, default=4.0)
ap.add_argument("--F", type=float, default=20.); ap.add_argument("--seat", type=float, default=4.4); ap.add_argument("--seat_r", type=float, default=7.35); ap.add_argument("--mouth", type=float, default=.8); ap.add_argument("--box", default="100,126,-24,26,62,102"); ap.add_argument("--save"); ap.add_argument("--cases", default=""); ap.add_argument("--clip", default="", help="snap,nose_h: spread the two spring arms with 1 N each"); ap.add_argument("--skin", type=float, default=0., help="as printed: only this thickness under the surface is solid, the rest is infill"); ap.add_argument("--infill", type=float, default=.08, help="stiffness of the infill relative to solid"); a = ap.parse_args()
t0 = time.time(); CA, SA = math.cos(math.radians(35)), math.sin(math.radians(35)); AH = 14.6
import gmsh
gmsh.initialize(); o = gmsh.option.setNumber; o("General.Terminal", 0); o("General.NumThreads", 14); occ = gmsh.model.occ; v = occ.importShapes(a.step); b = occ.addBox(62, -60, 24, 120, 120, 100); r, _ = occ.intersect(v, [(3, b)]); occ.synchronize()
o("Mesh.ElementOrder", 2); o("Mesh.SecondOrderLinear", 1); o("Mesh.Algorithm3D", 10); o("Mesh.MeshSizeFromPoints", 0); o("Mesh.MeshSizeFromCurvature", 0); o("Mesh.MeshSizeExtendFromBoundary", 0); o("Mesh.MeshSizeMax", a.coarse); o("Mesh.MeshSizeMin", .35)
f = gmsh.model.mesh.field; f.add("Box", 1); f.setNumber(1, "VIn", a.size); f.setNumber(1, "VOut", a.coarse); f.setNumber(1, "Thickness", 25)
for k, x in zip(("XMin", "XMax", "YMin", "YMax", "ZMin", "ZMax"), map(float, a.box.split(","))): f.setNumber(1, k, x)
f.setAsBackgroundMesh(1); gmsh.model.mesh.generate(3); tag, xyz, _ = gmsh.model.mesh.getNodes(); con = gmsh.model.mesh.getElementsByType(11)[1]; mp = np.zeros(int(tag.max())+1, int); mp[tag.astype(int)] = np.arange(len(tag)); T = mp[con.astype(int)].reshape(-1, 10); X = xyz.reshape(-1, 3); gmsh.finalize()
u = np.unique(T); m = -np.ones(len(X), int); m[u] = np.arange(len(u)); X = X[u]; T = m[T]
# order the nodes along x, y, z cells: neighbours close together in memory
key = np.lexsort((X[:, 2], X[:, 1]//4, X[:, 0]//4)); inv = np.empty(len(X), int); inv[key] = np.arange(len(X)); X = X[key]; T = inv[T]; N = len(X); print("nodes", N, "tets", len(T), "%.0f s" % (time.time()-t0), flush=True)
E, nu = 2400., .35; la, mu = E*nu/((1+nu)*(1-2*nu)), E/(2*(1+nu)); C = np.diag([mu*2]*3+[mu]*3).astype(float); C[:3, :3] += la
P = X[T[:, :4]]; J = np.stack([P[:, 1]-P[:, 0], P[:, 2]-P[:, 0], P[:, 3]-P[:, 0]], 2); V = np.linalg.det(J)/6; iJ = np.linalg.inv(J); g = np.zeros((len(T), 4, 3)); g[:, 1:] = iJ; g[:, 0] = -iJ.sum(1)
A_, B_ = .58541020, .13819660; Q = np.array([[A_, B_, B_, B_], [B_, A_, B_, B_], [B_, B_, A_, B_], [B_, B_, B_, A_]]); ed = [(0, 1), (1, 2), (0, 2), (0, 3), (2, 3), (1, 3)]
def Bm(L):
    d = np.zeros((len(T), 10, 3))
    for i in range(4): d[:, i] = (4*L[i]-1)*g[:, i]
    for k, (i, j) in enumerate(ed): d[:, 4+k] = 4*(L[i]*g[:, j]+L[j]*g[:, i])
    M = np.zeros((len(T), 6, 30)); x, y, z = d[..., 0], d[..., 1], d[..., 2]
    M[:, 0, 0::3] = x; M[:, 1, 1::3] = y; M[:, 2, 2::3] = z; M[:, 3, 0::3] = y; M[:, 3, 1::3] = x; M[:, 4, 1::3] = z; M[:, 4, 2::3] = y; M[:, 5, 0::3] = z; M[:, 5, 2::3] = x; return M
fac = np.ones(len(T))
if a.skin > 0:                                                                          # surface = faces that belong to one tetrahedron only, without the cut faces
    from scipy.spatial import cKDTree
    fc = np.sort(np.concatenate([T[:, [0, 1, 2]], T[:, [0, 1, 3]], T[:, [0, 2, 3]], T[:, [1, 2, 3]]]), 1); uf, cn = np.unique(fc, axis=0, return_counts=True); sf = uf[cn == 1]; W3 = np.random.default_rng(1).dirichlet((1, 1, 1), 12)
    sp_ = (X[sf][None]*W3[:, None, :, None]).sum(2).reshape(-1, 3); ok = (sp_[:, 2] > 24.05) & (sp_[:, 0] > 62.05); dist, _ = cKDTree(np.vstack([sp_[ok], X[np.unique(sf)]])).query(X[T[:, :4]].mean(1)); fac = np.where(dist < a.skin, 1., a.infill); print("as printed: %.2f of %.2f cm3 are infill" % (np.abs(V)[fac < 1].sum()/1000, np.abs(V).sum()/1000))
BB = [Bm(q) for q in Q]; K = np.zeros((len(T), 30, 30))
for M in BB: K += np.einsum("eki,eko->eio", M, np.einsum("kl,elj->ekj", C, M)*(fac*np.abs(V)/4)[:, None, None], optimize=True)
Kb = K.reshape(len(T), 10, 3, 10, 3).transpose(0, 1, 3, 2, 4).reshape(-1, 3, 3); I = np.repeat(T, 10, 1).ravel(); Jn = np.tile(T, (1, 10)).ravel(); code = I.astype(np.int64)*N+Jn; uq, iv = np.unique(code, return_inverse=True); D = np.zeros((len(uq), 9)); 
for k in range(9): D[:, k] = np.bincount(iv.ravel(), Kb.reshape(-1, 9)[:, k], len(uq))
ri, ci = uq//N, uq % N; fixed = (X[:, 2] < 24.01) | (X[:, 0] < 62.01); keep = ~(fixed[ri] | fixed[ci]); ri, ci, D = ri[keep], ci[keep], D[keep]; ptr = np.r_[0, np.cumsum(np.bincount(ri, minlength=N))]; A64 = sp.bsr_matrix((D.reshape(-1, 3, 3), ci, ptr), shape=(3*N, 3*N)); dg = np.zeros((N, 3, 3)); dg[:] = np.eye(3); q = ri == ci; dg[ri[q]] = D[q].reshape(-1, 3, 3); iD = np.linalg.inv(dg); print("matrix blocks", len(D), "%.0f s" % (time.time()-t0), flush=True)
# ---- loads
ax, en = np.array([CA, 0, SA]), np.array([-SA, 0, CA]); q = X-[0, 0, AH]; s, h, y = q@ax, q@en, X[:, 1]; rr = np.hypot(h, y)
seat = (s > a.s0+.7) & (s < a.s0+a.seat) & (((np.abs(rr-a.seat_r) < .04) & (h < .05)) | ((np.abs(np.abs(y)-a.seat_r) < .04) & (h >= 0) & (h < 2.3)))
mouth = (s > a.s0-.05) & (s < a.s0+a.mouth+.05) & (np.abs(rr-(a.seat_r+a.mouth-(s-a.s0))) < .05) & (h < 1.); lip = (s > a.s0+.7) & (s < a.s0+a.seat) & (h > 2.0) & (h < 3.9) & (np.abs(y) < a.seat_r-.3) & (np.abs(y) > 5.8)
sc = a.s0+a.seat/2+.35; lev = (a.handle+4.5)/(sc+4.5); print("seat nodes", seat.sum(), "mouth", mouth.sum(), "lip", lip.sum(), "lever %.3f" % lev); lab, W = [], []
r2 = math.sqrt(.5); ALL = [("away from the basin (+x)", (1, 0, 0), 18), ("away and front", (r2, -r2, 0), 18), ("away and back", (r2, r2, 0), 18), ("sideways to the back (+y)", (0, 1, 0), 0), ("sideways to the front (-y)", (0, -1, 0), 0), ("down", (0, 0, -1), 0), ("towards the basin (-x)", (-1, 0, 0), 18), ("towards and front", (-r2, -r2, 0), 18), ("up", (0, 0, 1), 0), ("pulled along the axis", tuple(ax), 0), ("down and front", (0, -r2, -r2), 0), ("down and back", (0, r2, -r2), 0)]
for nm, d, rc in ALL:
    d = np.array(d, float); Fv = a.F*d; Fa, Fh, Fy = Fv@ax, Fv@en, Fv[1]; Rh, Ry = Fh*lev-Fa*rc/(sc+4.5), Fy*lev; f = np.zeros((N, 3))
    def put(mask, w, vec):
        w = np.where(mask, w, 0.)
        if w.sum() > 0: f[:] += (w/w.sum())[:, None]*vec
        else: print("   no load area for", nm)
    if Rh <= 1e-9 or not lip.any():
        U = math.hypot(Rh, Ry); put(seat, np.clip((h*Rh+y*Ry)/(np.maximum(rr, 1e-9)*U), 0, None), Rh*en+Ry*np.array([0, 1., 0]))
    else:                                                                               # upwards the lips hold, sideways the wall of the seat
        put(lip, np.ones(N), Rh*en)
        if abs(Ry) > .1: put(seat & (np.sign(y) == np.sign(Ry)), np.abs(y), Ry*np.array([0, 1., 0]))
    if Fa > 0: put(mouth, np.ones(N), ax*Fa)
    f[fixed] = 0; lab.append(nm); W.append(f)
if a.clip:
    sn, nh = map(float, a.clip.split(",")); nose = (s > a.s0+5.15) & (np.abs(np.abs(y)-(7-sn)) < .03) & (h > nh-.05) & (h < nh+.45); f = np.zeros((N, 3)); f[nose, 1] = np.sign(y[nose]); f /= (nose & (y > 0)).sum(); lab, W = ["arms spread, 1 N each"], [f]; print("nose nodes", nose.sum())
F64 = np.stack(W, 1); nc = len(lab)                                                    # (N, cases, 3)
# ---- solver: conjugate gradients on the graphics chip, preconditioned with the node blocks and with the rigid motions of small patches of the wall
import taichi as ti
Hg = 6.; ag = np.unique(np.floor((X-X.min(0))/Hg).astype(int)@np.array([1000000, 1000, 1]), return_inverse=True)[1].ravel(); na = ag.max()+1; cnt = np.bincount(ag, minlength=na); cc = np.stack([np.bincount(ag, X[:, k], na)/cnt for k in range(3)], 1); dl = X-cc[ag]; fr = (~fixed).astype(float)
rows, cols, vals = [], [], []
for k in range(3): rows.append(3*np.arange(N)+k); cols.append(6*ag+k); vals.append(fr)
for k, (i_, j_, s_) in enumerate(((1, 2, 1.), (2, 0, 1.), (0, 1, 1.))):                  # rotation k: e_k x d
    rows += [3*np.arange(N)+j_, 3*np.arange(N)+i_]; cols += [6*ag+3+k]*2; vals += [fr*dl[:, i_]*s_, -fr*dl[:, j_]*s_]
Pm = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(3*N, 6*na)); Ac = (Pm.T@(A64@Pm)).toarray(); Ac += np.eye(len(Ac))*1e-6*np.trace(Ac)/len(Ac); Ai = np.linalg.inv(Ac); Ai = (Ai+Ai.T)/2; print("patches", na, "%.0f s" % (time.time()-t0), flush=True)
oa = np.argsort(ag, kind="stable"); pa = np.r_[0, np.cumsum(cnt)]
ti.init(arch=ti.metal, default_fp=ti.f32, log_level=ti.ERROR, offline_cache=True); nb = len(D); pf = ti.field(ti.i32, N+1); cf = ti.field(ti.i32, nb); df = ti.Matrix.field(3, 3, ti.f32, nb); mf = ti.Matrix.field(3, 3, ti.f32, N); pf.from_numpy(ptr.astype(np.int32)); cf.from_numpy(ci.astype(np.int32)); df.from_numpy(D.reshape(-1, 3, 3).astype(np.float32)); mf.from_numpy(iD.astype(np.float32))
agf = ti.field(ti.i32, N); agf.from_numpy(ag.astype(np.int32)); oaf = ti.field(ti.i32, N); oaf.from_numpy(oa.astype(np.int32)); paf = ti.field(ti.i32, na+1); paf.from_numpy(pa.astype(np.int32)); dlf = ti.Vector.field(3, ti.f32, N); dlf.from_numpy(dl.astype(np.float32)); frf = ti.field(ti.f32, N); frf.from_numpy(fr.astype(np.float32)); nq = 6*na; Af_ = ti.field(ti.f32, (nq, nq)); Af_.from_numpy(Ai.astype(np.float32)); rcf = ti.field(ti.f32, (nq, nc)); ecf = ti.field(ti.f32, (nq, nc))
vec = lambda: ti.Vector.field(3, ti.f32, (N, nc)); x, r, p, z, w_ = (vec() for _ in range(5)); BL = 256; nbk = (N+BL-1)//BL; d1 = ti.field(ti.f32, (nbk, nc)); al = ti.field(ti.f32, nc); be = ti.field(ti.f32, nc); rho = ti.field(ti.f32, nc); rh0 = ti.field(ti.f32, nc); s1 = ti.field(ti.f32, nc)
@ti.kernel
def restrict():
    for a_, c in ti.ndrange(na, nc):
        t1, t2 = ti.Vector([0., 0., 0.]), ti.Vector([0., 0., 0.])
        for k in range(paf[a_], paf[a_+1]): i = oaf[k]; q = r[i, c]*frf[i]; t1 += q; t2 += dlf[i].cross(q)
        for k in ti.static(range(3)): rcf[6*a_+k, c] = t1[k]; rcf[6*a_+3+k, c] = t2[k]
@ti.kernel
def coarse():
    for i, c in ecf:
        s_ = 0.
        for k in range(nq): s_ += Af_[i, k]*rcf[k, c]
        ecf[i, c] = s_
@ti.kernel
def prolong():
    for i, c in z:
        a_ = 6*agf[i]; t1 = ti.Vector([ecf[a_, c], ecf[a_+1, c], ecf[a_+2, c]]); t2 = ti.Vector([ecf[a_+3, c], ecf[a_+4, c], ecf[a_+5, c]]); z[i, c] = mf[i]@r[i, c]+frf[i]*(t1+t2.cross(dlf[i]))
def precond(): restrict(); coarse(); prolong()
@ti.kernel
def zero():
    for i, c in x: x[i, c] = 0.
@ti.kernel
def first():
    for i, c in p: p[i, c] = z[i, c]
@ti.kernel
def mul():
    for i, c in p:
        q = ti.Vector([0., 0., 0.])
        for k in range(pf[i], pf[i+1]): q += df[k]@p[cf[k], c]
        w_[i, c] = q
@ti.kernel
def dot_pw():
    for b_, c in d1:
        q = 0.
        for i in range(b_*BL, ti.min(N, (b_+1)*BL)): q += p[i, c].dot(w_[i, c])
        d1[b_, c] = q
@ti.kernel
def dot_rz():
    for b_, c in d1:
        q = 0.
        for i in range(b_*BL, ti.min(N, (b_+1)*BL)): q += r[i, c].dot(z[i, c])
        d1[b_, c] = q
@ti.kernel
def total():
    for c in range(nc):
        q = 0.
        for b_ in range(nbk): q += d1[b_, c]
        s1[c] = q
@ti.kernel
def set_al():
    for c in range(nc): al[c] = rho[c]/s1[c] if s1[c] > 1e-30 else 0.
@ti.kernel
def set_be():
    for c in range(nc): be[c] = s1[c]/rho[c] if rho[c] > 1e-30 else 0.; rho[c] = s1[c]
@ti.kernel
def set_rho():
    for c in range(nc): rho[c] = s1[c]; rh0[c] = s1[c]
@ti.kernel
def step():
    for i, c in x: x[i, c] += al[c]*p[i, c]; r[i, c] -= al[c]*w_[i, c]
@ti.kernel
def turn():
    for i, c in p: p[i, c] = z[i, c]+be[c]*p[i, c]
X64 = np.zeros((N, nc, 3)); bn = np.sqrt((F64**2).sum((0, 2))); its = 0
for outer in range(12):
    Rs = F64-(A64@X64.transpose(0, 2, 1).reshape(3*N, nc)).reshape(N, 3, nc).transpose(0, 2, 1); Rs[fixed] = 0; res = np.sqrt((Rs**2).sum((0, 2)))/bn; print("   correction %d: residual %.1e, %d iterations, %.0f s" % (outer, res.max(), its, time.time()-t0), flush=True)
    if res.max() < 3e-5: break
    sc_ = np.sqrt((Rs**2).sum((0, 2))); r.from_numpy((Rs/sc_[None, :, None]).astype(np.float32)); zero(); precond(); first(); dot_rz(); total(); set_rho()
    for k in range(3000):
        mul(); dot_pw(); total(); set_al(); step(); precond(); dot_rz(); total(); set_be(); turn(); its += 1
        if k % 50 == 49 and np.sqrt(rho.to_numpy()/rh0.to_numpy()).max() < 3e-4: break
    X64 += x.to_numpy().astype(float)*sc_[None, :, None]
# ---- stresses
cen = X[T[:, :4]].mean(1); vol = np.abs(V); worst = (0, ""); near = (((cen-[0, 0, AH])@ax) > a.s0-.5) & (np.hypot((cen-[0, 0, AH])@en, cen[:, 1]) < a.seat_r+1.0); top = np.zeros(len(T)); allp = []
if a.clip:
    U = X64[:, 0]; a1 = (np.abs(U[nose, 1])).mean(); tip = (s > a.s0+5.15) & (np.abs(y) > 7.6) & (np.abs(y) < 10) & (h > nh+3.5) & (h < nh+4.2); ue = U[T].reshape(len(T), 30); Sg = np.stack([np.einsum("kl,elj,ej->ek", C, M, ue, optimize=True) for M in BB], 1)*fac[:, None, None]
    p_ = np.linalg.eigvalsh(np.stack([np.stack([Sg[..., 0], Sg[..., 3], Sg[..., 5]], -1), np.stack([Sg[..., 3], Sg[..., 1], Sg[..., 4]], -1), np.stack([Sg[..., 5], Sg[..., 4], Sg[..., 2]], -1)], -2))[..., 2].max(1); q = cen-[0, 0, AH]; arm = ((q@ax) > a.s0+5.) & ((q@en) < 1.) & (np.abs(cen[:, 1]) > 6); o_ = np.argsort(-np.where(arm, p_, -1)); k = o_[np.cumsum(vol[o_]) > .3][0]
    kk = 1/a1; print("stiffness at the nose %.2f N/mm; tip moves %.2f times as far as the nose; tension in the arm %.2f MPa per N (0.3 mm3), peak %.2f, at h %.1f" % (kk, np.abs(U[tip, 1]).mean()/a1 if tip.any() else 0, p_[k], p_[o_[0]], q[k]@en))
    for g in (0, .05, .1, .15):
        d0 = sn+1.5*g; d = np.linspace(0, d0, 400); cc_ = (7-d0+d)/7; tb = np.sqrt(np.maximum(1-cc_**2, 0))/cc_; o = [(2*kk*d*(tb+m)/(1-m*tb)).max() for m in (.2, .3, .4)]; ti_ = math.tan(math.radians(23)); inn = 2*kk*d0*(ti_+.3)/(1-.3*ti_); lj, lh = a.s0+7.6+4.5, a.handle+4.5
        print("  print growth %.2f mm per face: pull out %.1f / %.1f / %.1f N at the journal (friction .2/.3/.4) = %.1f N at the handle with the weight of the screw, push in %.1f N, tension %.1f MPa = strain %.2f %%" % (g, *o, (o[1]*lj+26)/lh, inn, p_[k]*kk*d0, p_[k]*kk*d0/E*100))
    sys.exit()
for c, nm in enumerate(lab):
    ue = X64[:, c][T].reshape(len(T), 30); Sg = np.stack([np.einsum("kl,elj,ej->ek", C, M, ue, optimize=True) for M in BB], 1)
    Sg *= fac[:, None, None]
    p_ = np.linalg.eigvalsh(np.stack([np.stack([Sg[..., 0], Sg[..., 3], Sg[..., 5]], -1), np.stack([Sg[..., 3], Sg[..., 1], Sg[..., 4]], -1), np.stack([Sg[..., 5], Sg[..., 4], Sg[..., 2]], -1)], -2))[..., 2]; pm = p_.max(1); zz = Sg[..., 2].max(1)
    k_ = ~near; o_ = np.argsort(-np.where(k_, pm, -1)); cum = np.cumsum(vol[o_]); k2, k05 = o_[cum > 2.0][0], o_[cum > .3][0]; oz = np.argsort(-np.where(k_, zz, -1)); kz = oz[np.cumsum(vol[oz]) > 2.0][0]
    print("%-27s seat moves %.2f mm | tension exceeded by 2 mm3 %5.1f MPa at %s, by 0.3 mm3 %5.1f at %s, peak %.1f | across the layers %.1f at %s" % (nm, np.linalg.norm(X64[seat, c].mean(0)), pm[k2], np.round(cen[k2], 1), pm[k05], np.round(cen[k05], 1), pm[o_[0]], zz[kz], np.round(cen[kz], 1)), flush=True); worst = max(worst, (pm[k2], nm)); top = np.maximum(top, np.where(k_, pm, 0)); allp.append(np.where(k_, pm, 0))
if a.save: np.savez_compressed(a.save, cen=cen, top=top, P=np.array(allp), lab=lab, vol=vol, X=X, T=T, U=X64)
print("WORST %.1f MPa (tension exceeded by 2 mm3), %s, %.0f N at the handle | %.0f s" % (*worst, a.F, time.time()-t0))
