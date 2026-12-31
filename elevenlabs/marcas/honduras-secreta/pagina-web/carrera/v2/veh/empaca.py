"""Junta malla y hojas horneadas en los archivos del juego: mototaxi{suf}.bin/json y las hojas webp (color y rugosidad/metal).
Uso: python empaca.py carpeta_trabajo carpeta_salida [sufijo]"""
import sys, json, numpy as np; from PIL import Image; from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
C, SAL = sys.argv[1:3]; suf = sys.argv[3] if len(sys.argv) > 3 else ''; J = json.load(open(f'{C}/malla{suf}.json')); n = J['v']; b = open(f'{C}/malla{suf}.bin', 'rb').read(); o = 0
def f(k): global o; x = np.frombuffer(b, '<f4', n*k, o).reshape(n, k).astype(float); o += n*k*4; return x
P, N, U, UA, CO, SI, SW = [f(k) for k in (3, 3, 2, 2, 3, 2, 2)]; I = np.frombuffer(b, '<u4', -1, o).reshape(-1, 3).astype(int); H = {h: i for i, h in enumerate(J['huesos'])}; PV = {k: np.array(v) for k, v in J['piv'].items()}
ss = lambda a, b_, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b_-a), 0, 1)); G = J['grupos']; sl = lambda k: slice(G[k][0], G[k][0]+G[k][1])
# proporciones: personaje grande y vehículo chico, techo más alto para que se vea entero
ALZA, EP, CA = .27, 1.32, 1.17; c = sl(0); P[c, 1] += (ALZA+.20*np.clip((1.0-P[c, 2])/1.5, 0, 1.05))*ss(1.24, 1.86, P[c, 1]); as_ = PV['piloto']+np.array([0, .02, 0]); baja = np.array([0, -.03, -.02])
esc = lambda x: (x-as_)*np.array([EP*.96, EP, EP])+as_+baja
for k in (2, 3, 5, 6): P[sl(k)] = esc(P[sl(k)])
pc = esc(PV['cabeza']); 
for k in (3, 5, 6): P[sl(k)] = (P[sl(k)]-pc)*CA+pc-[0, .075, 0]
piv = {'raiz': [0, 0, 0], 'cuerpo': [0, .45, .1], 'techo': [0, 1.35, .2], 'bandera': [-.51, 1.25, .99], 'direccion': [0, PV['rd'][1], PV['rd'][2]], 'rueda_d': PV['rd'], 'rueda_ti': PV['td']*[-1, 1, 1], 'rueda_td': PV['td'], 'piloto': as_+baja, 'cabeza': pc-[0, .05, 0], 'ala_i': esc(PV['piloto']+[-.19, .27, 0]), 'ala_d': esc(PV['piloto']+[.19, .27, 0]), 'cola': esc(PV['piloto']+[0, .02, .20])}
padre = dict(raiz=None, cuerpo='raiz', techo='cuerpo', bandera='techo', direccion='raiz', rueda_d='direccion', rueda_ti='raiz', rueda_td='raiz', piloto='cuerpo', cabeza='piloto', ala_i='piloto', ala_d='piloto', cola='piloto')
# tres llantas con la misma hoja
r = sl(1); Pr, Nr = P[r], N[r]; f0 = J['t'][0]; Ir = I[f0:f0+J['t'][1]]-G[1][0]; V = [[P[c], N[c], U[c], SI[c], SW[c]]]; Is = [I[:f0]]; base = G[0][1]
for h, d, e in (('rueda_td', PV['td'], [1, 1, 1]), ('rueda_ti', PV['td']*[-1, 1, 1], [-1, 1, -1]), ('rueda_d', PV['rd'], [.84, 1, 1])):
    e = np.array(e, float); q = Nr/e; V.append([Pr*e+d, q/np.linalg.norm(q, axis=1, keepdims=True), U[r], np.full((len(Pr), 2), [H[h], 0]), np.tile([1., 0], (len(Pr), 1))]); Is.append(Ir+base); base += len(Pr)
for k in range(2, len(G)): a = G[k][0]; m = I[sum(J['t'][:k]):sum(J['t'][:k+1])]-a; q = sl(k); V.append([P[q], N[q], U[q], SI[q], SW[q]]); Is.append(m+base); base += G[k][1]
P, N, U, SI, SW = [np.concatenate(x) for x in zip(*V)]; I = np.concatenate(Is); assert base < 65536
w = np.round(SW*255); w[:, 1] = 255-w[:, 0]; w4 = np.zeros((base, 4), 'u1'); w4[:, :2] = w; i4 = np.zeros((base, 4), 'u1'); i4[:, :2] = SI
with open(f'{SAL}/mototaxi{suf}.bin', 'wb') as g:
    p = np.zeros((base, 4), '<i2'); p[:, :3] = np.round(P/4*32767); g.write(p.tobytes()); m = np.zeros((base, 4), 'i1'); m[:, :3] = np.round(N*127); g.write(m.tobytes()); u = U.copy(); u[:, 1] = 1-u[:, 1]; g.write(np.round(np.clip(u, 0, 1)*65535).astype('<u2').tobytes()); g.write(i4.tobytes()); g.write(w4.tobytes()); g.write(I.astype('<u2').tobytes())
json.dump(dict(v=int(base), t=int(len(I)), radio=.38, huesos=[[h, None if padre[h] is None else H[padre[h]], [round(float(x), 4) for x in piv[h]]] for h in J['huesos']]), open(f'{SAL}/mototaxi{suf}.json', 'w')); print('vértices', base, 'triángulos', len(I), 'caja', P.min(0).round(2), P.max(0).round(2))
# hojas
a = np.asarray(Image.open(f'{C}/color{suf}.png').convert('RGB')).astype(float)/255; va = lambda x: (x[..., 0] > .9) & (x[..., 1] < .05) & (x[..., 2] > .9)
m = va(a); L = len(a); i = edt(m, return_distances=False, return_indices=True); m2 = edt(~m) < 1.5; i = edt(m | m2, return_distances=False, return_indices=True); a = a[i[0], i[1]]
l = a@[.3, .59, .11]; a = l[..., None]+(a-l[..., None])*1.18; g = np.asarray(Image.open(f'{C}/grupo{suf}.png').convert('RGB'))[..., 0].astype(float)/255; g = g[i[0], i[1]] > .5; mx, mn = a.max(2), a.min(2); ro = g & (a[..., 0] > a[..., 1]*1.12) & (a[..., 0] > a[..., 2]*1.12) & (np.abs(a[..., 1]-a[..., 2]) < .10) & (l > .12); fu = np.clip(gf(ro.astype(float), 1.2), 0, 1)[..., None]*np.clip((l[..., None]-.12)*5, 0, 1); a = a*(1-fu*[.12, .42, .42])   # la pintura roja lavada por el cielo de la foto vuelve a ser roja
a = np.clip(a, 0, 1); FR = J['franja']; lo = Image.open(__file__.rsplit('/', 1)[0]+'/../../m3d/ref/calcomania.webp').convert('RGB').resize((round(FR*2.02), FR-8), Image.LANCZOS); lo = np.asarray(lo)/255*[.93, .91, .86]; a[L-FR:] = np.array([.80, .77, .70]); a[L-FR+4:L-4, 4:4+lo.shape[1]] = lo; Image.fromarray((a*255).astype('u1')).save(f'{SAL}/veh3d_colmillin{suf}.webp', quality=92, method=6)
q = np.asarray(Image.open(f'{C}/orm{suf}.png').convert('RGB')).astype(float)/255; m = va(q); i = edt(m, return_distances=False, return_indices=True); q = q[i[0], i[1]]; g2 = np.asarray(Image.open(f'{C}/grupo{suf}.png').convert('RGB'))[..., 0][i[0], i[1]] > 128; q[..., 2] *= g2; de = l-gf(l, 6); q[..., 1] = np.clip(q[..., 1]-de*.9, np.where(g2, .16, .72), 1); q[..., 0] = 1; q[L-J['franja']:] = [1, .72, 0]; Image.fromarray((q*255).astype('u1')).resize((L//2,)*2, Image.LANCZOS).save(f'{SAL}/veh3d_colmillin{suf}_orm_n.webp', quality=88, method=6)
