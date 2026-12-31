"""Piezas livianas en numpy para los corredores: formas suaves por distancia, tubos, láminas, recorte de triángulos, mapa único y archivos. Y arriba, frente -Z, metros."""
import ctypes, json, numpy as np, meshoptimizer as mo, xatlas
from skimage.measure import marching_cubes
V = lambda *a: np.array(a, float); nrm = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9); ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
_f = mo.simplifier.lib.meshopt_simplifyWithAttributes; _p, _z = ctypes.c_void_p, ctypes.c_size_t; _f.argtypes = [_p, _p, _z, _p, _z, _z, _p, _z, _p, _z, _p, _z, ctypes.c_float, ctypes.c_uint, _p]; _f.restype = _z
def reduce(P, N, F, meta, peso=.25, err=.08):
    f = F.reshape(-1).astype(np.uint32)
    if len(F) <= meta: return P, N, F
    out = np.zeros_like(f); p = np.array(P, np.float32, order='C'); n = np.array(N, np.float32, order='C'); w = np.array([peso]*3, np.float32); r = _f(out.ctypes.data, f.ctypes.data, len(f), p.ctypes.data, len(p), 12, n.ctypes.data, 12, w.ctypes.data, 3, None, meta*3, err, 0, None); g = out[:int(r)].reshape(-1, 3).astype(int); u, i = np.unique(g, return_inverse=True); return P[u], N[u], i.reshape(-1, 3)
# ---- distancias ----
def cap(a, b, ra, rb=None, pl=None):
    """cápsula cónica; pl=(eje, factor) la aplana en ese eje"""
    a, b = V(*a), V(*b); rb = ra if rb is None else rb
    def d(P):
        A, B, Q = a, b, P
        if pl: e, k = nrm(V(*pl[0])), pl[1]; s = lambda x: x+np.multiply.outer((x-a)@e, e)*(1/k-1); Q = s(P); B = s(b)
        ab = B-A; t = np.clip((Q-A)@ab/(ab@ab+1e-12), 0, 1); return np.linalg.norm(Q-A-t[..., None]*ab, axis=-1)-(ra+(rb-ra)*t)
    return d
def eli(c, r, R=None):
    c, r = V(*c), V(*r)
    def d(P): Q = P-c; Q = Q@R if R is not None else Q; k0 = np.linalg.norm(Q/r, axis=-1); k1 = np.linalg.norm(Q/(r*r), axis=-1); return k0*(k0-1)/np.maximum(k1, 1e-6)
    return d
def caja(c, h, r=.01, R=None):
    c, h = V(*c), V(*h)-r
    def d(P): Q = P-c; Q = Q@R if R is not None else Q; q = np.abs(Q)-h; return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-r
    return d
def une(ds, k=.02):
    def d(P):
        x = None
        for f in ds:
            y = f(P)
            if x is None: x = y; continue
            if k <= 0: x = np.minimum(x, y); continue
            h = np.clip(.5+.5*(y-x)/k, 0, 1); x = y+(x-y)*h-k*h*(1-h)
        return x
    return d
def quita(a, b, k=.0):
    def d(P):
        x, y = a(P), -b(P)
        if k <= 0: return np.maximum(x, y)
        h = np.clip(.5-.5*(y-x)/k, 0, 1); return y+(x-y)*h+k*h*(1-h)
    return d
def malla(d, lo, hi, paso, meta, peso=.25):
    lo, hi = V(*lo), V(*hi); n = np.ceil((hi-lo)/paso).astype(int)+1; G = np.stack(np.meshgrid(*[lo[i]+paso*np.arange(n[i]) for i in range(3)], indexing='ij'), -1); v, f, _, _ = marching_cubes(d(G), 0, spacing=(paso,)*3); v = v+lo; f = f[:, ::-1]; N = gra(d, v)
    if np.einsum('ij,ij->', np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), N[f[:, 0]]) < 0: f = f[:, ::-1]
    p, _, g = reduce(v, N, f, meta, peso); return p, gra(d, p), g
def gra(d, v, e=.002): return nrm(np.stack([d(v+e*np.eye(3)[i])-d(v-e*np.eye(3)[i]) for i in range(3)], -1))
# ---- piezas duras ----
def cierra(P, F, duro=38):
    """parte los vértices donde el canto es duro y calcula normales"""
    P = np.asarray(P, float); F = np.asarray(F, int); n = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); ok = np.linalg.norm(n, axis=1) > 1e-10; F, n = F[ok], n[ok]; u = nrm(n); _, w = np.unique(np.round(P, 5), axis=0, return_inverse=True); w = w.reshape(-1); T = w[F]; inc = {}
    for i, t in enumerate(T):
        for q in t: inc.setdefault(q, []).append(i)
    c = np.cos(np.radians(duro)); NN = np.zeros((len(F), 3, 3))
    for i, t in enumerate(T):
        for k, q in enumerate(t): js = inc[q]; m = [j for j in js if u[j]@u[i] > c]; NN[i, k] = n[m].sum(0)
    NN = nrm(NN); X = np.concatenate([P[F].reshape(-1, 3), NN.reshape(-1, 3)], 1); q, i = np.unique(np.round(X, 5), axis=0, return_inverse=True); return q[:, :3], nrm(q[:, 3:]), i.reshape(-1, 3)
def suave(P, n):
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; from scipy.interpolate import PchipInterpolator as I; return I(t, P)(np.linspace(0, t[-1], n))
def tubo(P, r, k=6, n=0, tapa=True, pl=None):
    P = suave(P, n) if n else np.asarray(P, float); r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, np.size(r)), np.ravel(r)); T = nrm(np.gradient(P, axis=0)); up = V(0, 1, 0) if abs(T[0][1]) < .9 else V(1, 0, 0); X = nrm(np.cross(T[0], up)); v = []
    for p, t, q in zip(P, T, r): X = nrm(X-t*(X@t)); Y = np.cross(t, X); v += [p+q*(X*np.cos(a)+Y*np.sin(a)) for a in np.arange(k)*2*np.pi/k]
    f = [t for i in range(len(P)-1) for j in range(k) for a, b in [(i*k+j, i*k+(j+1) % k)] for t in ((a, b, b+k), (a, b+k, a+k))]
    if tapa: m = (len(P)-1)*k; f += [(0, j+1, j) for j in range(1, k-1)]+[(m, m+j, m+j+1) for j in range(1, k-1)]
    v = np.array(v); f = np.array(f); g = f[:k]; c = v[g].mean(1)-P[0]; n_ = np.cross(v[g[:, 1]]-v[g[:, 0]], v[g[:, 2]]-v[g[:, 0]]); f = f[:, ::-1] if (c*n_).sum() < 0 else f; return cierra(v, f, 60)
def torno(prof, c, eje=(1, 0, 0), k=16, duro=40):
    e = nrm(V(*eje)); a = nrm(np.cross(e, (0, 0, 1) if abs(e[2]) < .9 else (1, 0, 0))); b = np.cross(e, a); m = len(prof); v = [V(*c)+e*y+r*(a*np.cos(t)+b*np.sin(t)) for r, y in prof for t in np.arange(k)*2*np.pi/k]; f = [t for i in range(m-1) for j in range(k) for p, q in [(i*k+j, i*k+(j+1) % k)] for t in ((p, q, q+k), (p, q+k, p+k))]; v = np.array(v); f = np.array(f); C = v[f].mean(1)-V(*c); n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); f = f[:, ::-1] if np.einsum('ij,ij->', C, n) < 0 else f; return cierra(v, f, duro)
def lamina(G, g=.012, duro=50):
    """rejilla de puntos con grosor"""
    G = np.asarray(G, float); m, k = G.shape[:2]; du, dv = np.gradient(G, axis=1), np.gradient(G, axis=0); N = nrm(np.cross(du, dv)); H = G-N*g; f = []
    for i in range(m-1):
        for j in range(k-1): a = i*k+j; f += [(a, a+1, a+k+1), (a, a+k+1, a+k)]
    n = m*k; f += [tuple(q+n for q in t[::-1]) for t in f]; bd = list(range(k))+[i*k+k-1 for i in range(1, m)]+[(m-1)*k+i for i in range(k-2, -1, -1)]+[i*k for i in range(m-2, 0, -1)]
    for i in range(len(bd)): a, b = bd[i], bd[(i+1) % len(bd)]; f += [(b, a, a+n), (b, a+n, b+n)]
    v = np.concatenate([G.reshape(-1, 3), H.reshape(-1, 3)]); f = np.array(f); c = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); vol = np.einsum('ij,ij->', v[f[:, 0]]-v.mean(0), c); return cierra(v, f[:, ::-1] if vol < 0 else f, duro)
rx = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); ry = lambda a: np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); rz = lambda a: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
class Modelo:
    """grupos de piezas con color de guía y huesos"""
    def __init__(s, huesos): s.h = huesos; s.i = {n: i for i, n in enumerate(huesos)}; s.p = []
    def add(s, g, m, col, hu, espejo=False, uv=None, marca=0):
        """hu: nombre, o función(P)->[(nombre, peso)…] ya normalizada"""
        P, N, F = m; n = len(P); S, W = np.zeros((n, 2)), np.zeros((n, 2)); W[:, 0] = 1
        if callable(hu): r = hu(P); S[:, 0], S[:, 1], W[:, 0], W[:, 1] = r
        else: S[:, 0] = s.i[hu]
        C = np.array([col(p) for p in P]) if callable(col) else np.tile(np.array(col, float), (n, 1)); s.p.append([g, P, N, F, C/255, S, W, uv, marca])
        if espejo:
            e = V(-1, 1, 1); L = [i for i in range(len(s.h))]
            for a, q in s.i.items():
                if a.endswith('_d') and a[:-2]+'_i' in s.i: L[q] = s.i[a[:-2]+'_i']
            s.p.append([g, P*e, N*e, F[:, ::-1], C/255, np.array(L)[S.astype(int)], W, uv, marca])
    def cuenta(s): return {g: sum(len(p[3]) for p in s.p if p[0] == g) for g in sorted({p[0] for p in s.p})}
def empaqueta(M, W, H, esc, pad=2):
    """un solo mapa W x H para las piezas sin uv propia; esc[g] = densidad relativa"""
    at = xatlas.Atlas(); L = [p for p in M.p if p[7] is None]
    for p in L: at.add_mesh((p[1]*esc[p[0]]*V(1, 1, 1)).astype(np.float32), p[3].astype(np.uint32), p[2].astype(np.float32))
    co, po = xatlas.ChartOptions(), xatlas.PackOptions(); co.max_iterations = 2; po.resolution = W; po.padding = pad; lo, hi = 10., 2000.
    for _ in range(10):
        po.texels_per_unit = (lo+hi)/2; at.generate(co, po)
        if at.atlas_count > 1 or max(at.width, at.height) > W: hi = po.texels_per_unit
        else: lo = po.texels_per_unit
    po.texels_per_unit = lo; at.generate(co, po); print('puntos por metro', round(lo), 'uso', round(at.utilization, 2), 'islas', at.chart_count); j = 0
    for p in M.p:
        if p[7] is not None: continue
        vm, F, uv = at[j]; j += 1; p[1], p[2], p[4], p[5], p[6] = [x[vm] for x in (p[1], p[2], p[4], p[5], p[6])]; p[3] = F.astype(int); p[7] = uv*V(at.width/W, at.height/W*W/H)
def guarda(M, f, extra):
    M.p.sort(key=lambda p: p[0]); base = 0; I = []; tri = []; gr = []
    for p in M.p: I.append(p[3]+base); base += len(p[1]); tri.append(len(p[3])); gr.append(p[0])
    c = lambda k: np.concatenate([p[k] for p in M.p]); X = [c(1), c(2), c(7), c(4), c(5), c(6), np.concatenate([np.full((len(p[1]), 1), p[8]) for p in M.p])]; I = np.concatenate(I)
    with open(f+'.bin', 'wb') as o:
        for x in X: o.write(x.astype('<f4').tobytes())
        o.write(I.astype('<u4').tobytes())
    json.dump(dict(v=int(base), t=tri, g=gr, huesos=M.h, **extra), open(f+'.json', 'w')); print('vértices', base, 'triángulos', M.cuenta(), len(I))
# ---- comunes a los corredores de cuatro ruedas ----
def pesos(M, pr, k=.022):
    """reparte cada punto entre los dos huesos más cercanos; pr = [(hueso, distancia)…]"""
    def h(P):
        d = np.stack([f(P) for _, f in pr]); w = np.exp(-np.maximum(d, -.03)/k); L = sorted({n for n, _ in pr}); A = np.stack([w[[i for i, (n, _) in enumerate(pr) if n == b]].max(0) for b in L]); o = np.argsort(-A, 0)[:2]; a = np.take_along_axis(A, o, 0); a /= a.sum(0); I = np.array([M.i[b] for b in L])
        if len(L) == 1: return I[o[0]], I[o[0]], np.ones(len(P)), np.zeros(len(P))
        return I[o[0]], I[o[1]], a[0], a[1]
    return h
espejo = lambda f: lambda P: f(P*V(-1, 1, 1))
def rueda(M, r, w, ri, hule, rin, k=20, hu='rueda_td'):
    """llanta centrada en el origen, cara de afuera hacia +x; se repite cuatro veces al empacar"""
    pr = [(ri, -w*.42), (r*.93, -w/2), (r, -w*.24), (r, w*.24), (r*.93, w/2), (ri, w*.42)]; v = []
    for j, (q, x) in enumerate(pr):
        for i in range(k): a = i*2*np.pi/k; z = q+(.010 if (i//2+(x > 0)) % 2 == 0 else -.003)*(1 <= j <= 4); v.append((x, z*np.cos(a), z*np.sin(a)))
    f = [t for j in range(len(pr)-1) for i in range(k) for a, b in [(j*k+i, j*k+(i+1) % k)] for t in ((a, b, b+k), (a, b+k, a+k))]; v = np.array(v); f = np.array(f); n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); f = f[:, ::-1] if (n*v[f].mean(1)).sum() < 0 else f
    M.add(1, cierra(v, f, 45), hule, hu); M.add(1, torno([(ri+.004, w*.42), (ri*.86, w*.30), (ri*.50, w*.18), (ri*.42, w*.36), (0, w*.40)], (0, 0, 0), k=12), rin, hu); M.add(1, torno([(ri+.004, -w*.42), (0, -w*.10)], (0, 0, 0), k=8), hule, hu)
def manos(M, wr, col, ab=(1, 1, 1)):
    """puño cerrado en cada mano y mano izquierda abierta para saludar"""
    e = V(-1, 1, 1); mn = une([eli(wr+V(.004, -.005, -.045), (.050, .034, .052)), cap(wr+V(-.034, .012, -.080), wr+V(.040, .012, -.080), .029), cap(wr+V(-.032, -.018, -.088), wr+V(.036, -.018, -.088), .025), cap(wr+V(-.040, .0, -.04), wr+V(-.056, .012, -.085), .020, .017)], .012); M.add(2, malla(mn, wr-V(.12, .09, .15), wr+V(.12, .1, .05), .010, 100), col, 'mano_d', espejo=True)
    w = wr*e+V(0, 0, -.03); q = [eli(w+V(0, .0, -.045), (.050, .026, .050))]+[cap(w+V(x, 0, -.075), w+V(x*1.65, .0, -.075-l), .0155, .013) for x, l in ((-.036, .070), (-.012, .084), (.013, .080), (.037, .062))]+[cap(w+V(.036, 0, -.03), w+V(.088, .0, -.072), .018, .014)]; M.add(2, malla(une(q, .008), w-V(.12, .06, .20), w+V(.13, .06, .04), .0085, 150), tuple(min(255, c*1.25) for c in col), 'abierta', marca=2)
def cara(M, m, HC, col, W, HT, hu='cabeza', filtro=None):
    """cara con mapa propio visto de frente: cuatro cuadros de expresión en la franja de abajo"""
    P, N, F = m; ok = N[F].mean(1)[:, 2] < .75
    if filtro is not None: ok &= filtro(P[F].mean(1), N[F].mean(1))
    F = F[ok]; u, i = np.unique(F, return_inverse=True); P, N, F = P[u], N[u], i.reshape(-1, 3); uv = np.stack([(4+(P[:, 0]-HC[0]+.26)/.52*248)/W, (W+4+(HC[1]+.29-P[:, 1])/.585*280)/HT], 1); M.add(3, (P, N, F), col, hu, uv=uv, marca=1)
def huesos4(sh, el, wr, CD, TO, NK, DI, RU, extra={}):
    """pivotes: x derecha positivo"""
    e = V(-1, 1, 1); p = dict(raiz=V(0, 0, 0), cuerpo=V(0, .42, 0), volante=DI, rueda_dd=RU[0], rueda_di=RU[0]*e, rueda_td=RU[1], rueda_ti=RU[1]*e, cadera=CD, torso=TO, cabeza=NK, hombro_d=sh, codo_d=el, mano_d=wr, hombro_i=sh*e, codo_i=el*e, mano_i=wr*e, abierta=wr*e); p.update(extra); return {k: list(map(float, v)) for k, v in p.items()}
HU4 = ['raiz', 'cuerpo', 'volante', 'rueda_di', 'rueda_dd', 'rueda_ti', 'rueda_td', 'cadera', 'torso', 'cabeza', 'hombro_i', 'codo_i', 'mano_i', 'hombro_d', 'codo_d', 'mano_d', 'abierta']
PA4 = dict(raiz=None, cuerpo='raiz', volante='cuerpo', rueda_di='raiz', rueda_dd='raiz', rueda_ti='raiz', rueda_td='raiz', cadera='cuerpo', torso='cadera', cabeza='torso', hombro_i='torso', codo_i='hombro_i', mano_i='codo_i', hombro_d='torso', codo_d='hombro_d', mano_d='codo_d', abierta='codo_i')
def corta(m, y):
    """parte la malla por un plano horizontal: devuelve (arriba, abajo) con borde limpio"""
    P, N, F = m; out = []
    for s in (1, -1):
        VV, NN, FF = list(P), list(N), []
        for t in F:
            d = [(P[i][1]-y)*s for i in t]; pol = []
            for a in range(3):
                b = (a+1) % 3
                if d[a] >= 0: pol.append(t[a])
                if d[a]*d[b] < 0: k = d[a]/(d[a]-d[b]); VV.append(P[t[a]]*(1-k)+P[t[b]]*k); NN.append(nrm(N[t[a]]*(1-k)+N[t[b]]*k)); pol.append(len(VV)-1)
            FF += [(pol[0], pol[k], pol[k+1]) for k in range(1, len(pol)-1)]
        F2 = np.array(FF); u, i = np.unique(F2, return_inverse=True); Q, M_ = np.array(VV)[u], np.array(NN)[u]; q, a, b = np.unique(np.round(np.c_[Q, M_], 5), axis=0, return_index=True, return_inverse=True); F2 = b.reshape(-1)[i.reshape(-1)].reshape(-1, 3); F2 = F2[(F2[:, 0] != F2[:, 1]) & (F2[:, 1] != F2[:, 2]) & (F2[:, 0] != F2[:, 2])]; out.append((Q[a], M_[a], F2))
    return out
def hueco_llanta(c, r, x):
    return lambda P: np.maximum(np.hypot(P[..., 1]-c[1], P[..., 2]-c[2])-r, x-np.abs(P[..., 0]))
