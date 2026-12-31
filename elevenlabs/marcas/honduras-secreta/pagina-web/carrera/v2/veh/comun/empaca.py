"""Junta malla y hojas de un corredor: <p>.bin/json, veh3d_<p>.webp y veh3d_<p>_orm_n.webp (texturas chicas: la cara conserva detalle, lo demás va más apretado). python empaca.py personaje trabajo salida"""
import sys, json, numpy as np; from PIL import Image; from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
Q, C, SAL = sys.argv[1:4]; J = json.load(open(f'{C}/{Q}.json')); n = J['v']; b = open(f'{C}/{Q}.bin', 'rb').read(); o = 0
def f(k): global o; x = np.frombuffer(b, '<f4', n*k, o).reshape(n, k).astype(float); o += n*k*4; return x
P, N, U, CO, SI, SW, MA = [f(k) for k in (3, 3, 2, 3, 2, 2, 1)]; I = np.frombuffer(b, '<u4', -1, o).reshape(-1, 3).astype(int); MA = MA[:, 0]; H = J['huesos']; hi = {h: i for i, h in enumerate(H)}; gt = np.repeat(J['g'], J['t'])
ll = I[gt == 1].reshape(-1, 3); I = I[gt != 1]; u = np.unique(ll); m = np.full(n, -1); X = [[x] for x in (P, N, U, SI, SW, MA)]; II = [I]; ba = n        # una llanta, todas las copias
for r in J['ruedas']:
    es = r[3] if len(r) > 3 else 1; S = np.array([r[2], 1, 1]); m[u] = np.arange(len(u))+ba; ba += len(u); s2 = SI[u].copy(); s2[:, 0] = hi[r[1]]
    for L, x in zip(X, (P[u]*S*es+np.array(r[0]), N[u]*S, U[u], s2, SW[u], MA[u])): L.append(x)
    q = m[ll]; II.append(q if r[2] > 0 else q[:, ::-1])
P, N, U, SI, SW, MA = [np.concatenate(x) for x in X]; I = np.concatenate(II); u, i = np.unique(I, return_inverse=True); I = i.reshape(-1, 3); P, N, U, SI, SW, MA = [x[u] for x in (P, N, U, SI, SW, MA)]; n = len(P)
w = np.zeros((n, 4), 'u1'); w[:, 0] = np.round(SW[:, 0]*255); w[:, 1] = 255-w[:, 0]; s = np.zeros((n, 4), 'u1'); s[:, :2] = SI; s[:, 2] = np.where(MA == 1, 1, np.where(MA == 3, 2, 0))
with open(f'{SAL}/{Q}.bin', 'wb') as g:
    p = np.zeros((n, 4), '<i2'); p[:, :3] = np.round(P/4*32767); p[:, 3] = s[:, 0]+(s[:, 1].astype(int)+32*s[:, 2])*256; g.write(p.tobytes()); q = np.zeros((n, 4), 'i1'); q[:, :3] = np.round(N*127); q[:, 3] = np.round(SW[:, 0]*127); g.write(q.tobytes()); g.write(np.round(np.c_[U[:, 0], 1-U[:, 1]]*65535).astype('<u2').tobytes());   # 16 bytes por punto: los huesos y la marca de cara viajan en los huecos
    g.write(I.astype('<u2').tobytes())
PA = J['padre']; json.dump(dict(v=n, t=len(I), quien=Q, W=J['W'], H=J['H'], ojos=J.get('ajuste', {}).get('ojos', [0, 0, 0]), radio=J['R'], esc={r[1]: (r[3] if len(r) > 3 else 1) for r in J['ruedas']}, eje=[round(x, 4) for x in J['eje']], huesos=[[h, None if PA[h] is None else hi[PA[h]], [round(x, 4) for x in J['piv'][h]]] for h in H]), open(f'{SAL}/{Q}.json', 'w')); print(Q, 'vértices', n, 'triángulos', len(I), 'caja', P.min(0).round(2), P.max(0).round(2))
# ---- hojas ----
ab = lambda k: np.asarray(Image.open(f'{C}/{Q}_{k}.png')).astype(float)/255; h = [ab(f'h{k}') for k in range(4)]; W = 2048; A = h[0].copy(); y0 = (J['H']-J['FR'])*2; pc = W//4; A[y0:] = 0; AJ = J.get('ajuste', {})
for k in range(4): A[y0:, k*pc:(k+1)*pc] = h[k][y0:, :pc]
a, al = A[..., :3], A[..., 3].copy(); mo_ = (np.minimum(a[..., 0], a[..., 2]) > a[..., 1]*1.25+.02) & (a[..., 2] > a[..., 0]*.62) if J.get('quien') in ('beto', 'apawsa', 'dulce') else np.zeros_like(al, bool); al[edt(~mo_) < 2.5 if mo_.any() else mo_] = 0; m = al < .75; fijo = al >= .75; Z = np.zeros_like(al, bool); Z[y0:] = 1     # lo que no salió en ninguna foto toma el color de guía
rg = np.random.default_rng(2); n2 = lambda s: (lambda x: x/x.std())(gf(rg.normal(size=al.shape), s)); mt = ab('mat'); gu = np.clip(mt[..., :3]/.8, 0, 1); go = mt[..., 3] > .5; gi = edt(~go, return_distances=False, return_indices=True); gu = gu[gi[0], gi[1]]
TA = J['tabla']; gc = np.array([t[0] for t in TA])/255; kk = np.stack([((gu-c)**2).sum(-1) for c in gc]).argmin(0); tag = lambda t: np.isin(kk, [i for i, x in enumerate(TA) if x[3] == t]) & ~Z
yy, xx = np.mgrid[0:len(al)-y0, 0:W]; nx = ((xx % pc)/2-4)/248-.5; ny = (yy/2-4)/280-.5; va = al < .2; va[y0:] = al[y0:] < .75; bueno = fijo.copy()
for i in range(len(TA)):          # medianas de foto por material: el relleno sale de la foto y no de la guía
    z = (kk == i) & fijo & ~Z; md = np.median(a[z], 0) if z.sum() > 200 else gc[i]*.7; re = (kk == i) & (al > .01) & m & ~Z; a[re] = md*.82*np.clip(1+.10*n2(1.6)[re], .7, 1.3)[..., None]
    if TA[i][3] == 'tinta': z = (kk == i) & ~Z; a[z] = np.array([.05, .045, .045])
for c, tol, r_, *os in AJ.get('limpia', []):       # manchas de otro material que la foto dejó encima: vuelven al color propio
    z = (np.abs(gu-np.array(c)/255).max(-1) < .03) & ~Z; md = np.median(a[z & fijo], 0); lu = a@[.3, .59, .11]; q = a/np.maximum(lu, .04)[..., None]-md/max(md@[.3, .59, .11], .04); mal = z & (np.abs(q).max(-1) > tol); mal = mal & (gf(mal.astype(float), r_) > .62) if r_ else mal; mal = mal | (z & (lu < os[0]*(md@[.3, .59, .11]))) if os else mal; x_ = np.clip(gf(mal.astype(float), 1.5)*1.6, 0, 1)*z; a = a*(1-x_[..., None])+(md*np.clip(1+(.22 if os else .5)*(lu/max(md@[.3, .59, .11], .04)-1), .90 if os else .7, 1.25)[..., None])*x_[..., None]; print('limpia', c, int(mal.sum()))
for c, v_ in AJ.get('plano', []): a[(np.abs(gu-np.array(c)/255).max(-1) < .03) & ~Z] = np.array(v_)/255
if 'frente' in AJ: va[y0:] |= ny < AJ['frente']
i = edt(va, return_distances=False, return_indices=True); a = a[i[0], i[1]]; vv = va & Z; bl = np.stack([gf(a[..., c], 5) for c in range(3)], -1); a[vv] = bl[vv]; l = a@[.3, .59, .11]
pin = tag('pintura') | tag('casco'); q_ = gf(l*pin, 26)/np.maximum(gf(pin.astype(float), 26), 1e-3); fa = np.clip(.55*(np.median(l[pin]) if pin.any() else 1)/np.maximum(q_, .05)+.45, .7, 1.35) if pin.any() else 1; a = np.where(pin[..., None], a*np.asarray(fa)[..., None], a)      # sin brillos pintados: los pone la luz del juego
pol = np.clip(n2(26)*.5+n2(7)*.30-.15, 0, 1.4); ray = np.zeros_like(al)                    # pintura vivida: polvo, rayones y saltaduras
for _ in range(700): x0, y_, an, L_ = rg.uniform(0, W), rg.uniform(0, y0), rg.uniform(0, 3.14), rg.uniform(14, 90); t_ = np.linspace(0, 1, int(L_*1.5)); ray[np.clip(y_+np.sin(an)*L_*t_, 0, y0-1).astype(int), np.clip(x0+np.cos(an)*L_*t_+4*t_*t_, 0, W-1).astype(int)] = rg.uniform(.3, 1)
ray = np.clip(gf(ray, .7)*1.8, 0, 1); sal = np.clip((n2(2.2)*.7+n2(9)*.6-2.55)*2.5, 0, 1); pt = pin*1.; des = pt*np.clip(pol*.8+ray*.7+sal, 0, 1.3)
for x, k, c in ((pol, .20, (.46, .40, .32)), (ray, .26, (.72, .70, .66)), (sal, .6, (.45, .36, .30))): q = (pt*x*k)[..., None]; a = a*(1-q)+q*np.array(c)
l = a@[.3, .59, .11]; a = l[..., None]+(a-l[..., None])*np.where(Z, AJ.get('sat_cara', 1.0), AJ.get('sat', 1.08))[..., None]; a = a*np.where(Z, AJ.get('cara', 1.0), AJ.get('cuerpo', 1.0))[..., None]
for c, g_ in AJ.get('claro', []): a = np.where(((np.abs(gu-np.array(c)/255).max(-1) < .03) & ~Z)[..., None], a**g_, a)
for c, k_ in AJ.get('neutro', []): z = (np.abs(gu-np.array(c)/255).max(-1) < .03) & ~Z; a[z] = (np.clip(l*k_, .02, .30)[..., None]*np.array([1.04, 1., .98]))[z]
l = a@[.3, .59, .11]; de = l-gf(l, 5); a = np.clip(a*(1+.40*np.clip(de/np.maximum(l, .08), -.5, .5))[..., None], 0, 1); im = Image.fromarray((a*255).astype('u1')); AW = AJ.get('ancho', 1280); AH = AW*J['H']//J['W']//4*4; im.resize((AW, AH), Image.LANCZOS).save(f'{SAL}/veh3d_{Q}.webp', quality=95, method=6); im.save(f'{C}/{Q}_grande.png')
R_ = np.array([t[1] for t in TA])[kk]; M_ = np.array([t[2] for t in TA], float)[kk]; R_ = np.clip(R_-de*.7, .08, 1)
ox = tag('oxido') | (M_ > .3); her = ox*np.clip((a[..., 0]-a[..., 2]-.10)*4, 0, 1); M_ = M_*(1-.8*her); R_ = R_*(1-her)+.88*her        # donde la foto trae óxido, mate y sin metal
R_[y0:] = AJ.get('piel', .64); lz = l[y0:]; oj = AJ.get('ojos'); 
if oj: cx, cy, ra = oj; e_ = ((np.hypot(nx-cx, (ny-cy)*1.12) < ra) | (np.hypot(nx+cx, (ny-cy)*1.12) < ra)) & ((lz > .72) | (lz < .14)); R_[y0:][e_] = .14
M_[y0:] = 0; R_ = gf(np.clip(R_+des*.34, 0, 1), 1.2); q = np.stack([np.ones_like(R_), R_, M_], -1); Image.fromarray((np.clip(q, 0, 1)*255).astype('u1')).resize((AW//2, AH//2//4*4), Image.LANCZOS).save(f'{SAL}/veh3d_{Q}_orm_n.webp', quality=88, method=6)
