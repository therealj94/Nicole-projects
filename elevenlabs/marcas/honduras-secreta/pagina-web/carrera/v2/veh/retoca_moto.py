"""Retoque de mototaxi.bin sin volver a hornear: espejos redondos, persianas enteras y marcas para el sombreador (skinIndex.z: 4 ojo, 5 luna del espejo, 6 carcasa, 7 persiana, 8 párpado).
python retoca_moto.py entrada_base salida_base   (lee entrada.bin/json). Ya aplicado al archivo publicado; se corre otra vez solo después de hacer.sh"""
import json, sys, numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
A, B = sys.argv[1:3]; J = json.load(open(A+'.json')); assert not J.get('retocado'), 'ya está retocado'; b = open(A+'.bin', 'rb').read(); n = J['v']; o = 0
def lee(t, k, m=n): global o; x = np.frombuffer(b, t, m*k, o).reshape(m, k); o += x.nbytes; return x.copy()
P = lee('<i2', 4)[:, :3]/32767*4; N = lee('i1', 4)[:, :3]/127; U = lee('<u2', 2)/65535; SI = lee('u1', 4); SW = lee('u1', 4); I = lee('<u2', 3, J['t']).astype(int)
_, w = np.unique(np.round(P, 3), axis=0, return_inverse=True); w = w.reshape(-1); f = w[I]; m = w.max()+1; k, l = connected_components(coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (m, m)), directed=False); l = l[w]; lt = l[I[:, 0]]
nrm = lambda x: x/np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9); cual = [i for i in range(k)]; caja = {i: (P[l == i].min(0), P[l == i].max(0), (lt == i).sum()) for i in cual}; fuera = np.zeros(k, bool); NV, NI, base = [], [], n; ojos = {-1: [], 1: []}; esp = {-1: [], 1: []}; per = []
for i, (a, z, t) in caja.items():
    c = (a+z)/2; h = SI[l == i][0, 0]; s = 1 if c[0] > 0 else -1
    if h == 9 and z[2] < -.41 and abs(c[1]-1.76) < .01 and .10 < abs(c[0]) < .24 and a[2] < -.57: ojos[s].append(i); SI[l == i, 2] = 4
    if h == 9 and z[2] < -.37 and abs(c[1]-1.76) < .01 and .10 < abs(c[0]) < .24 and -.55 < a[2] < -.52: SI[l == i, 2] = 8
    if h == 1 and abs(c[0]) > .66 and a[1] > 1.4 and z[1] < 1.9 and z[2] < -.44 and z[1]-a[1] > .35: esp[s].append(i); fuera[i] = 1
    if h == 1 and t == 3 and a[2] > 1.03 and z[2] < 1.07 and .25 < z[0]-a[0] < .27 and a[1] > .84: per.append(i); fuera[i] = 1
assert len(ojos[1]) == len(ojos[-1]) == 2 and len(esp[1]) == len(esp[-1]) == 2 and len(per) == 8, (ojos, esp, per)
def mete(V, F, uv, hueso, marca, refN=None):
    """caras planas o suaves según refN; hueso y peso iguales a la pieza vieja"""
    global base; V = np.asarray(V, float); F = np.asarray(F, int); q = np.zeros((len(V), 3)); g = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])
    for j in range(3): np.add.at(q, F[:, j], g)
    si = np.zeros((len(V), 4), 'u1'); si[:, :2] = hueso[0]; si[:, 2] = marca; sw = np.tile(hueso[1], (len(V), 1)); NV.append((V, nrm(q), np.tile(uv, (len(V), 1)), si, sw)); NI.append(F+base); base += len(V)
def tira(R):  # anillos -> triángulos
    m, k_ = len(R), len(R[0]); return np.concatenate(R), [t for i in range(m-1) for j in range(k_) for a, b_, c, d in [(i*k_+j, i*k_+(j+1) % k_, (i+1)*k_+j, (i+1)*k_+(j+1) % k_)] for t in ((a, b_, c), (b_, d, c))]
for s in (-1, 1):
    lu, ca = sorted(esp[s], key=lambda i: caja[i][2]); T = I[lt == lu]; nn = np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]]).sum(0); nn = nrm(nn); nn = nn*np.sign(nn[2]); x_ = P[l == ca]; c = (x_.min(0)+x_.max(0))/2; up = nrm(np.array([0, 1, 0])-nn*nn[1]); de = np.cross(up, nn); e = x_-c; ax, ay, d0, d1 = np.abs(e@de).max(), np.abs(e@up).max(), (e@nn).min(), (e@nn).max(); hu = (SI[l == ca][0, :2], SW[l == ca][0]); uv = U[l == ca].mean(0); print('espejo', s, c.round(3), 'ejes', ax.round(3), ay.round(3), 'fondo', d0.round(3), d1.round(3), 'normal', nn.round(2))
    ax = max(ax, .105); an = np.linspace(0, 2*np.pi, 22, endpoint=False); ani = lambda r, d: np.array([c+de*ax*r*np.cos(t)*(1-.10*np.sin(t))+up*ay*r*np.sin(t)+nn*d for t in an]); g = d1-d0; sen = 1 if np.dot(np.cross(de, up), nn) > 0 else -1; gi = lambda F: [(p, q, r) if sen > 0 else (p, r, q) for p, q, r in F]
    V, F = tira([ani(.001, d0+.05*g), ani(.45, d0+.12*g), ani(.78, d0+.34*g), ani(.95, d0+.62*g), ani(1, d0+.84*g), ani(.985, d0+.98*g), ani(.93, d0+1.0*g), ani(.90, d0+.90*g)]); mete(V, gi(F), uv, hu, 6)
    V, F = tira([ani(.905, d0+.915*g), ani(.45, d0+.905*g), ani(.01, d0+.90*g)]); mete(V, gi(F), uv, hu, 5)
for i in per:
    a, z, _ = caja[i]; q = l == i; hu = (SI[q][0, :2], SW[q][0]); uv = U[q].mean(0); z0 = 1.040; xs = np.array([0, .035, .5, .965, 1]); al = np.array([.55, 1, 1, 1, .55]); h_ = .0155; ym = (a[1]+z[1])/2; pf = [(1.0, 0), (.55, .013), (-.25, .021), (-.75, .016), (-1.0, 0)]
    V = [[a[0]+(z[0]-a[0])*x, ym+h_*y*k_, z0+d*k_] for y, d in pf for x, k_ in zip(xs, al)]; F = [t for r in range(4) for j in range(4) for p in [r*5+j] for t in ((p, p+5, p+1), (p+1, p+5, p+6))]; mete(V, F, uv, hu, 7)
I = np.concatenate([I[~fuera[lt]]]+NI); X = [np.concatenate([a_]+[v[j] for v in NV]) for j, a_ in enumerate((P, N, U, SI, SW))]; us = np.unique(I); re = np.zeros(len(X[0]), int); re[us] = np.arange(len(us)); I = re[I]; P, N, U, SI, SW = [x[us] for x in X]; n2 = len(us)
with open(B+'.bin', 'wb') as g:
    p = np.zeros((n2, 4), '<i2'); p[:, :3] = np.round(P/4*32767); g.write(p.tobytes()); q = np.zeros((n2, 4), 'i1'); q[:, :3] = np.round(N*127); g.write(q.tobytes()); g.write(np.round(np.clip(U, 0, 1)*65535).astype('<u2').tobytes()); g.write(SI.astype('u1').tobytes()); g.write(SW.astype('u1').tobytes()); g.write(I.astype('<u2').tobytes())
J.update(v=n2, t=len(I), retocado=1, ojos=[[-.167, 1.762, -.482], [.155, 1.761, -.482]]); json.dump(J, open(B+'.json', 'w')); print('vértices', n2, 'triángulos', len(I))
