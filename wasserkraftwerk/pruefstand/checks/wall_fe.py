"""Bending of the basin walls under 1.4 l of water and under a finger: Kirchhoff plate elements (ACM, 12 dof) on one flat wall.
Left long wall y -38..158 (flat part), z 1.2..82, bottom clamped in the floor, ends held by the corners (w = 0, rotation free = pessimistic),
post ring at y 26..50 as stiff support above z 48, bearing tab 6 mm thick at y 73..95. Rim belt as beam on the top edge."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, sys
E, nu = 2200., .36
def acm(a, b, D):       # rectangular element 2a x 2b, dof w, dw/dy, -dw/dx per node; numerical integration of the 12-term polynomial
    P = lambda x, y: np.array([1,x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3,x**3*y,x*y**3])
    Px = lambda x, y: np.array([0,1,0,2*x,y,0,3*x*x,2*x*y,y*y,0,3*x*x*y,y**3]); Py = lambda x, y: np.array([0,0,1,0,x,2*y,0,x*x,2*x*y,3*y*y,x**3,3*x*y*y])
    B = lambda x, y: -np.array([[0,0,0,2,0,0,6*x,2*y,0,0,6*x*y,0],[0,0,0,0,0,2,0,0,2*x,6*y,0,6*x*y],[0,0,0,0,2,0,0,4*x,4*y,0,6*x*x,6*y*y]])
    N = [(-a,-b),(a,-b),(a,b),(-a,b)]; C = np.array([f(x,y) for x,y in N for f in (P,Px,Py)]); Ci = np.linalg.inv(C)
    Dm = D*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]]); K = np.zeros((12,12)); F = np.zeros(12); g, w = np.polynomial.legendre.leggauss(4)
    for i in range(4):
        for j in range(4): Bq = B(a*g[i], b*g[j])@Ci; K += w[i]*w[j]*a*b*Bq.T@Dm@Bq; F += w[i]*w[j]*a*b*(P(a*g[i], b*g[j])@Ci)
    return K, F
def solve(I_rim, t=1.6, level=69., load='water', at=(125., 82.), P=10., tab=True, ring=True, h=2.0, y0=-38., y1=158., z0=1.2, z1=82., tabt=6.0):
    ny, nz = int(round((y1-y0)/h)), int(round((z1-z0)/h)); dy, dz = (y1-y0)/ny, (z1-z0)/nz; nid = lambda i, j: j*(ny+1)+i; nd = 3*(ny+1)*(nz+1)
    R, C, V = [], [], []; F = np.zeros(nd); cache = {}
    for j in range(nz):
        for i in range(ny):
            yc, zc = y0+(i+.5)*dy, z0+(j+.5)*dz; th = tabt if tab and 73 < yc < 95 and zc > 79 else t
            if th not in cache: cache[th] = acm(dy/2, dz/2, E*th**3/12/(1-nu**2))
            K, Fe = cache[th]; n = [nid(i,j), nid(i+1,j), nid(i+1,j+1), nid(i,j+1)]; d = np.array([[3*k, 3*k+1, 3*k+2] for k in n]).ravel()
            R += np.repeat(d, 12).tolist(); C += np.tile(d, 12).tolist(); V += K.ravel().tolist()
            if load == 'water' and zc < level: F[d] += Fe*9.81e-6*(level-zc)
    # rim beam on the top edge: bending in w (dof w, dw/dy)
    EI = E*I_rim; k = EI/dy**3*np.array([[12,6*dy,-12,6*dy],[6*dy,4*dy*dy,-6*dy,2*dy*dy],[-12,-6*dy,12,-6*dy],[6*dy,2*dy*dy,-6*dy,4*dy*dy]])
    for i in range(ny):
        a, b = nid(i, nz), nid(i+1, nz); d = np.array([3*a, 3*a+1, 3*b, 3*b+1]); R += np.repeat(d, 4).tolist(); C += np.tile(d, 4).tolist(); V += k.ravel().tolist()
    fix = set()
    for i in range(ny+1): fix |= {3*nid(i,0), 3*nid(i,0)+1, 3*nid(i,0)+2}
    for j in range(nz+1): fix |= {3*nid(0,j), 3*nid(ny,j)}
    if ring:
        for i in range(ny+1):
            for j in range(nz+1):
                if 27 < y0+i*dy < 49 and z0+j*dz > 48: fix.add(3*nid(i,j))
    if load == 'point': i, j = int(round((at[0]-y0)/dy)), int(round((at[1]-z0)/dz)); F[3*nid(i,j)] = P
    K = sp.csr_matrix((V, (R, C)), shape=(nd, nd)); free = np.setdiff1d(np.arange(nd), list(fix)); u = np.zeros(nd); u[free] = sl.spsolve(K[free][:, free].tocsc(), F[free])
    w = u[::3].reshape(nz+1, ny+1); g = lambda y, z: w[int(round((z-z0)/dz)), int(round((y-y0)/dy))]; return w, g
def belt(lip, band=1.2, strip=20, t=1.6):   # second moment of wall strip + 45 deg flare + band, bending sideways
    A = [(strip*t, t/2, strip*t**3/12), (lip*lip/2, t+lip/3, lip*lip**3/36), (lip*band, t+lip/2, band*lip**3/12)]; S = sum(a for a,_,_ in A); c = sum(a*x for a,x,_ in A)/S; return sum(i+a*(x-c)**2 for a,x,i in A) - strip*t**3/12
def guard(at, P=10., t=1.6, tg=None, lip=3., h=2., y0=-38., y1=158., z0=1.2, front=118., top=134., tabt=6.):
    """long wall with the splash guard on top of it: same plate elements, contour of the guard as in the design, tg = thickness above the rim, rim belt as beam at z 82, post ring as support; finger P at the top edge at y = at.
    Returns the deflection there and the largest bending stress with its place"""
    zt = lambda y: np.interp(y, [y0, -29., -8., 51., 73., 95., 95.1], [front, front, top, top, 114., 116., 82.])
    ny, nz = int(round((y1-y0)/h)), int(round((top+1.2-z0)/h)); dy, dz = (y1-y0)/ny, (top+1.2-z0)/nz; J, I = np.meshgrid(np.arange(nz), np.arange(ny), indexing='ij'); yc, zc = y0+(I+.5)*dy, z0+(J+.5)*dz
    on = zc < np.maximum(82., zt(yc)); I, J, yc, zc = I[on], J[on], yc[on], zc[on]; n0 = J*(ny+1)+I; N = np.stack([n0, n0+1, n0+ny+2, n0+ny+1], 1); dof = (3*N[:, :, None]+np.arange(3)).reshape(len(N), 12); th = np.where((yc > 73) & (yc < 95) & (zc > 79), tabt, np.where(zc > 81, tg or t, t)); D = E*th**3/12/(1-nu**2); K1 = acm(dy/2, dz/2, 1.)[0]
    R, C, V = [np.repeat(dof, 12, 1).ravel()], [np.tile(dof, (1, 12)).ravel()], [(D[:, None]*K1.ravel()[None]).ravel()]
    k = E*belt(lip)/dy**3*np.array([[12,6*dy,-12,6*dy],[6*dy,4*dy*dy,-6*dy,2*dy*dy],[-12,-6*dy,12,-6*dy],[6*dy,2*dy*dy,-6*dy,4*dy*dy]]); a = int(round((81.2-z0)/dz))*(ny+1)+np.arange(ny); d = np.stack([3*a, 3*a+1, 3*a+3, 3*a+4], 1); R.append(np.repeat(d, 4, 1).ravel()); C.append(np.tile(d, (1, 4)).ravel()); V.append(np.tile(k.ravel(), ny))
    nd = 3*(ny+1)*(nz+1); K = sp.csr_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C))), shape=(nd, nd)); jj, ii = np.divmod(np.arange((ny+1)*(nz+1)), ny+1); y, z = y0+ii*dy, z0+jj*dz; m = np.arange(len(y))
    fix = np.concatenate([3*m[jj == 0], 3*m[jj == 0]+1, 3*m[jj == 0]+2, 3*m[(ii == 0) | (ii == ny)], 3*m[(y > 27) & (y < 49) & (z > 48) & (z < 81.5)]]); used = np.unique(dof); q = np.intersect1d(m[ii == int(round((at-y0)/dy))], N); q = q[np.argmax(z[q])]
    F = np.zeros(nd); F[3*q] = P; free = np.setdiff1d(used, fix); u = np.zeros(nd); u[free] = sl.spsolve(K[free][:, free].tocsc(), F[free])
    f = [lambda x, y: np.array([1,x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3,x**3*y,x*y**3]), lambda x, y: np.array([0,1,0,2*x,y,0,3*x*x,2*x*y,y*y,0,3*x*x*y,y**3]), lambda x, y: np.array([0,0,1,0,x,2*y,0,x*x,2*x*y,3*y*y,x**3,3*x*y*y])]; A, B_ = dy/2, dz/2
    c = u[dof]@np.linalg.inv(np.array([g(x, w) for x, w in ((-A,-B_),(A,-B_),(A,B_),(-A,B_)) for g in f])).T; M = D[:, None]*np.abs(np.stack([2*c[:, 3]+nu*2*c[:, 5], 2*c[:, 5]+nu*2*c[:, 3]], 1)); S = 6*M.max(1)/th**2; w = np.argmax(S); return u[3*q], S[w], yc[w], zc[w]
if __name__ == '__main__':
    # check of the element: clamped strip, triangular load: w = p0 h^4/(30 D)
    w, g = solve(0, tab=False, ring=False, y0=-300., y1=300., h=4.); D = E*1.6**3/12/(1-nu**2); H = 67.8; print(f'check: strip {g(0, 69):.3f} mm, formula {9.81e-6*H*H**4/30/D:.3f} mm')
    for lip in (0, 2, 2.4, 3, 4.4):
        I = belt(lip) if lip else 0; w, g = solve(I); y = [f'y{a:.0f} {g(a, 82):.2f}' for a in (0, 62, 84, 125)]
        k = [10/solve(I, load='point', at=(a, 82.))[1](a, 82) for a in (0, 125)]
        print(f'lip {lip}: I {I:5.1f} mm4 | 1.4 l: bulge at the rim', ', '.join(y), f'mm, largest anywhere {w.max():.2f} | finger 10 N at the rim: y0 {10/k[0]:.1f} mm, y125 {10/k[1]:.1f} mm')
    for t, tg in ((1.6, 1.6), (1.6, 2.4), (1.26, 2.4), (1.6, 3.)): print(f'wall {t} mm, splash guard {tg} mm thick, finger 10 N at its top edge:', ', '.join(f'y {y:g}: {w:.1f} mm, {q:.0f} MPa at y {a:.0f} z {b:.0f}' for y in (-25, 20, 50) for w, q, a, b in [guard(y, t=t, tg=tg)]))
