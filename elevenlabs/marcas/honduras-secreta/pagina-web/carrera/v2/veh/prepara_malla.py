"""Toma el mototaxi modelado, lo aligera, le da un mapa nuevo sin piezas repetidas y le asigna huesos. Sale malla.bin + malla.json para hornea.html.
Uso: python prepara_malla.py carpeta_salida [sufijo cuerpo llanta piloto cabeza lado]"""
import ctypes, json, struct, sys, os, numpy as np, meshoptimizer as mo, xatlas
D = os.path.dirname(os.path.abspath(__file__)); SAL = sys.argv[1]; suf = sys.argv[2] if len(sys.argv) > 2 else ''; META = [int(x) for x in sys.argv[3:7]] or [5000, 860, 2600, 1700]; LADO = int(sys.argv[7]) if len(sys.argv) > 7 else 2048
b = open(D+'/../../../borrador/m3d/carrera/veh_colmillin.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); O = 28+n
TY = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype(TY[a['componentType']]); k = NC[a['type']]; st = v.get('byteStride') or t.itemsize*k; o = O+v.get('byteOffset', 0)+a.get('byteOffset', 0)
    x = np.stack([np.frombuffer(b, t, a['count'] if False else 1, o+r*st+c*t.itemsize) for r in range(a['count']) for c in range(k)]).reshape(a['count'], k)
    return x/float(np.iinfo(t).max) if a.get('normalized') else x.astype(np.float64)
def lee(i, w):
    p = J['meshes'][i]['primitives'][0]; A = p['attributes']; P = acc(A['POSITION'])+w; N = acc(A['NORMAL']); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); U = acc(A['TEXCOORD_0']); C = acc(A['COLOR_0'])[:, :3] if 'COLOR_0' in A else np.ones_like(P); return [P, N, U, C, acc(p['indices']).astype(int).reshape(-1, 3)]
no = J['nodes']; tr = lambda i: np.array(no[i].get('translation', [0, 0, 0])); C0 = tr(0); PART = [lee(0, C0), lee(2, 0*C0), lee(4, C0+tr(4)), lee(5, C0+tr(4)+tr(5))]; PIV = dict(cuerpo=C0, rd=C0+tr(1), td=C0+tr(2), piloto=C0+tr(4), cabeza=C0+tr(4)+tr(5))
_f = mo.simplifier.lib.meshopt_simplifyWithAttributes; _p, _z = ctypes.c_void_p, ctypes.c_size_t; _f.argtypes = [_p, _p, _z, _p, _z, _z, _p, _z, _p, _z, _p, _z, ctypes.c_float, ctypes.c_uint, _p]; _f.restype = _z
def reduce(M, meta):
    P, N, U, C, F = M; V = np.concatenate([P, N, U, C], 1).astype(np.float32).copy(order='C'); f = F.reshape(-1).astype(np.uint32)
    if len(F) <= meta: return M
    out = np.zeros_like(f); p_, n_, w_ = V[:, :3].copy(order='C'), V[:, 3:6].copy(order='C'), np.array([.25]*3, np.float32); r = _f(out.ctypes.data, f.ctypes.data, len(f), p_.ctypes.data, len(p_), 12, n_.ctypes.data, 12, w_.ctypes.data, 3, None, meta*3, .05, 0, None); k = int(r); g = out[:k].reshape(-1, 3).astype(int); u, i = np.unique(g, return_inverse=True); print('triángulos', len(F), '->', len(g)); return [P[u], N[u], U[u], C[u], i.reshape(-1, 3)]
# calcomanías aparte y nítidas: placa y parches del sombrero (adelante y atrás) comparten el logo oficial de la franja de abajo
def calco(M, reg, lado, n=(6, 4), o=.004):
    from scipy.interpolate import griddata; P, N, U = M[:3]; x0, x1, y0, y1 = reg; m = (U[:, 0] > x0-1e-3) & (U[:, 0] < x1+1e-3) & (U[:, 1] > y0-1e-3) & (U[:, 1] < y1+1e-3) & (lado(P)); u, v = U[m, 0], U[m, 1]; x0, x1, y0, y1 = u.min(), u.max(), v.min(), v.max(); g = np.array([[a, b_] for b_ in np.linspace(y0, y1, n[1]) for a in np.linspace(x0, x1, n[0])]); q = np.stack([u, v], 1)
    f = lambda A: np.where(np.isnan(k := griddata(q, A[m], g, 'linear')), griddata(q, A[m], g, 'nearest'), k); X, Y = f(P), f(N); Y /= np.linalg.norm(Y, axis=1, keepdims=True); F = [t for j in range(n[1]-1) for i in range(n[0]-1) for a in [j*n[0]+i] for t in ((a, a+n[0], a+1), (a+1, a+n[0], a+n[0]+1))]; F = np.array(F)
    if np.einsum('ij,ij->', np.cross(X[F[:, 1]]-X[F[:, 0]], X[F[:, 2]]-X[F[:, 0]]), Y[F[:, 0]]) < 0: F = F[:, ::-1]
    print('calcomanía', m.sum(), X.min(0).round(2), X.max(0).round(2)); return X+Y*o, Y, np.stack([(g[:, 0]-x0)/(x1-x0), (g[:, 1]-y0)/(y1-y0)], 1), F
zc = np.median(PART[3][0][:, 2]); CAL = [(calco(PART[0], (.763, .860, .560, .597), lambda P: P[:, 2] > .9, (2, 2), .002), 0), (calco(PART[3], (.707, .939, .945, .9995), lambda P: P[:, 2] < zc), 3), (calco(PART[3], (.707, .939, .945, .9995), lambda P: P[:, 2] > zc), 3)]
PART = [reduce(m, t) for m, t in zip(PART, META)]; ESC = [1., 1.35, 1.75, 1.9]
FR = LADO//10; at = xatlas.Atlas()
for (P, N, U, C, F), e in zip(PART, ESC): at.add_mesh((P*e).astype(np.float32), F.astype(np.uint32), N.astype(np.float32))
co, po = xatlas.ChartOptions(), xatlas.PackOptions(); co.max_iterations = 2; co.normal_deviation_weight = 1.5; po.resolution = LADO; po.padding = max(2, LADO//512); po.bruteForce = False; lo, hi = 20., 2000.
for _ in range(9):                                                              # la mayor densidad que quepa en una sola hoja
    po.texels_per_unit = (lo+hi)/2; at.generate(co, po)
    if at.atlas_count > 1 or max(at.width, at.height) > LADO: hi = po.texels_per_unit
    else: lo = po.texels_per_unit
po.texels_per_unit = lo; at.generate(co, po); print('hoja', at.width, at.height, 'puntos por metro', round(lo), 'uso', round(at.utilization, 2), 'islas', at.chart_count)
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def comp(P, F):
    """componentes por posición"""
    _, w = np.unique(np.round(P, 4), axis=0, return_inverse=True); w = w.reshape(-1); from_ = np.concatenate([w[F[:, 0]], w[F[:, 1]]]); to = np.concatenate([w[F[:, 1]], w[F[:, 2]]]); import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; k, l = cc(sp.coo_matrix((np.ones(len(from_)), (from_, to)), shape=(w.max()+1,)*2)); return l[w]
HU = ['raiz', 'cuerpo', 'techo', 'bandera', 'direccion', 'rueda_d', 'rueda_ti', 'rueda_td', 'piloto', 'cabeza', 'ala_i', 'ala_d', 'cola']; H = {h: i for i, h in enumerate(HU)}
sale, grupos, base = [], [], 0; ids = []
for k in range(4):
    vm, F, uv = at[k]; P, N, U, C, _ = PART[k]; P, N, U, C = P[vm], N[vm], U[vm], C[vm]; n = len(P); si = np.zeros((n, 2)); sw = np.zeros((n, 2)); sw[:, 0] = 1
    uv = uv*np.array([at.width/LADO, at.height/LADO*(LADO-FR-4)/LADO])      # la franja de abajo queda para el logo
    if k == 0:
        si[:] = H['cuerpo']; c = comp(P, F)
        w = ss(1.28, 1.95, P[:, 1]); si[:, 1] = H['techo']; sw[:, 1] = w; sw[:, 0] = 1-w
        for q in np.unique(c):
            m = c == q; a, z = P[m].min(0), P[m].max(0); ce = (a+z)/2
            if a[2] > .945 and z[1] > 1.6 and z[0] < -.25 and a[1] > .9 and (z-a)[0] < .5 and ce[0] < -.3:   # mástil y bandera
                h = ss(1.0, 2.2, P[m][:, 1]); si[m] = [H['cuerpo'], H['bandera']]; sw[m] = np.stack([1-h, h], 1)
            elif z[2] < -.62 and z[1] < .86 and abs(ce[0]) < .22: si[m] = [H['direccion'], 0]; sw[m] = [1, 0]   # salpicadera, horquilla y resortes de adelante
            elif abs(ce[2]-.70) < .12 and z[1] < .52: si[m] = [H['raiz'], 0]; sw[m] = [1, 0]                    # eje trasero
    if k == 1: si[:, 0] = H['rueda_td']
    if k == 2:
        si[:] = H['piloto']; L = P-PIV['piloto']; ax = np.abs(L[:, 0])
        w = ss(.20, .34, ax)*(L[:, 1] > -.05); si[:, 1] = np.where(L[:, 0] < 0, H['ala_i'], H['ala_d']); t = ss(.22, .5, L[:, 2])*(ax < .3); m = t > w; si[m, 1] = H['cola']; w = np.maximum(w, t); cu = ss(.30, .5, L[:, 1])*(ax < .2); m = cu > w; si[m, 1] = H['cabeza']; w = np.maximum(w, cu); sw[:, 1] = w; sw[:, 0] = 1-w
    if k == 3: si[:, 0] = H['cabeza']
    sale.append([P, N, uv, U, C, si, sw]); grupos.append([base, n]); ids.append(F+base); base += n
for (X_, N_, U_, F_), k in CAL:
    n = len(X_); w = np.zeros((n, 2)); w[:, 0] = 1; si = np.full((n, 2), float(H['cuerpo'] if k == 0 else H['cabeza'])); uv = np.stack([(4+U_[:, 0]*FR*2.02)/LADO, (LADO-FR+4+U_[:, 1]*(FR-8))/LADO], 1); grupos.append([base, n]); sale.append([X_, N_, uv, U_*0, U_*0+1 if 0 else np.ones((n, 3)), si, w]); ids.append(F_+base); base += n
X = [np.concatenate(q) for q in zip(*sale)]; I = np.concatenate(ids); ng = [len(f) for f in ids]
with open(f'{SAL}/malla{suf}.bin', 'wb') as f:
    for x in X[:5]: f.write(x.astype('<f4').tobytes())
    f.write(X[5].astype('<f4').tobytes()); f.write(X[6].astype('<f4').tobytes()); f.write(I.astype('<u4').tobytes())
json.dump(dict(v=int(base), t=ng, grupos=grupos, huesos=HU, piv={k: [round(float(q), 4) for q in v] for k, v in PIV.items()}, lado=LADO, franja=FR), open(f'{SAL}/malla{suf}.json', 'w')); print('vértices', base, 'triángulos', ng, sum(ng)+2*ng[1], 'franja', FR)
