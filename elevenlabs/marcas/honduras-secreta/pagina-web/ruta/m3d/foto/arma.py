"""Junta las tomas recortadas de un personaje en hojas WebP y su JSON.  Uso: arma.py receta.json carpeta_tomas carpeta_salida
receta: {id, mpp (metros por pixel de la toma) o alto (metros de la celda), cel, cols, filas, calidad, hunde, jade,
 tomas:{gira:{mp4, n, grados, medio}, bote:{mp4, bucle:[cuadros], derecho:[grados que hay que enderezar], angulos:[...]}, otro:{mp4, cuadros:[...], fps, una}}}"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recorta import *
def suave(x, k=9): p = np.pad(x, k//2, mode='edge'); return np.convolve(p, np.ones(k)/k, 'valid')
def recorrido(R):
    """cuánto cambia la imagen a lo largo de la toma (para repartir los cuadros parejo) y cuál es el cuadro más simétrico (el recto)"""
    S = [cv2.resize(r[..., :3]*r[..., 3:], (160, 160), interpolation=cv2.INTER_AREA) for r in R]; d = np.array([0]+[float(np.abs(S[i]-S[i-1]).mean()) for i in range(1, len(S))]); d = np.maximum(d-np.percentile(d[1:], 5)*.8, 0); A = [cv2.resize(r[..., 3], (240, 240), interpolation=cv2.INTER_AREA) for r in R]; o = []
    for a in A: x = np.where(a[int(np.where(a.max(1) > .5)[0][-1])-8:].max(0) > .5)[0]; c = int(round((x[0]+x[-1])/2)); m = min(c, 239-c); w = a[:, c-m:c+m+1]; o.append(np.abs(w-w[:, ::-1]).sum())
    return np.cumsum(d), int(np.argmin(suave(np.array(o), 5)))
def orla(r, k=14):
    """si una punta de ala toca el borde de la toma, se desvanece en vez de cortarse recta"""
    h, w = r.shape[:2]; f = lambda n: np.clip((np.minimum(np.arange(n), n-1-np.arange(n))-1)/k, 0, 1); r[..., 3] *= np.minimum(f(h)[:, None], f(w)[None]); return r
def rota(r, g, p):
    M = cv2.getRotationMatrix2D(p, g, 1); q = r.copy(); q[..., :3] *= q[..., 3:]; q = cv2.warpAffine(q, M, r.shape[1::-1], flags=cv2.INTER_CUBIC); q = np.clip(q, 0, 1); q[..., :3] /= np.maximum(q[..., 3:], 1e-3); return np.clip(q, 0, 1)
def main():
    rec = json.load(open(sys.argv[1])); TO, SA = sys.argv[2], sys.argv[3]; os.makedirs(SA, exist_ok=True); R = {}; est = {}; cel = []; pie = rec.get('pie_px')
    for n, t in rec['tomas'].items():
        if 'igual' in t: est[n] = t; continue
        c = cv2.VideoCapture(TO+'/'+t['mp4']); F = []
        while 1:
            k, f = c.read()
            if not k: break
            F.append(f)
        rc = lambda f: orla(recorta(f, jade=rec.get('jade', False))); giro0 = t.get('centro')
        if 'grados' in t:
            X = [rc(f) for f in F]; q, im_ = recorrido(X); g = t['grados']; im_ = t.get('medio', im_); obj = np.linspace(-1, 1, t['n']); ang = np.interp(q, [q[0], q[im_], q[-1]], [-1, 0, 1]); idx = [int(np.argmin(abs(ang-o)+np.arange(len(q))*1e-7)) for o in obj]; print(n, 'recto', im_, 'cuadros', idx); est[n] = {'angulos': [round(float(o*g), 2) for o in obj], 'fps': 10}; R[n] = [X[i] for i in idx]
            if pie is None: r = X[im_]; a = r[..., 3] > .5; yb = np.where(a.any(1))[0][-1]; pie = [int(np.median(np.where(a[yb-12:yb+1])[1])), yb-rec.get('hunde', 0)]
            if giro0: C = cv2.VideoCapture(TO+'/'+giro0['mp4']); L = []
            while giro0:
                k, f = C.read()
                if not k: break
                L.append(f)
            if giro0: k = t['n']//2; Y = [rc(L[i]) for i in giro0['cuadros']]; R[n][k:k+1] = Y; est[n].update(fps=giro0['fps'], medio=(k, len(Y)))
        elif 'bucle' in t:
            B = [rc(F[i]) for i in t['bucle']]; B = [rota(b, g, tuple(map(float, pie))) for b, g in zip(B, t['derecho'])]; R[n] = [rota(b, -g, tuple(map(float, pie))) for g in t['angulos'] for b in B]; est[n] = {'angulos': [round(g*t.get('escala', 1), 2) for g in t['angulos']], 'fps': t.get('fps', 12), 'grupo': len(B)}
        else: R[n] = [rc(F[i]) for i in t['cuadros']]; est[n] = {'fps': t.get('fps', 12), **({'una': 1} if t.get('una') else {})}
    if 'corte' in rec: # bote: lo que va bajo el agua se funde en la linea de flotacion
        y, x = np.mgrid[:R['gira'][0].shape[0], :R['gira'][0].shape[1]]; K = np.clip((pie[1]+rec['corte']*(1-((x-pie[0])/220)**2)-y)/7, 0, 1)
        for v in R.values():
            for r in v: r[..., 3] *= K
    # misma ventana para todo: cuadrada y centrada en el pie
    x0, y0, x1, y1 = caja([r for v in R.values() for r in v]); px, py = pie; m = max(px-x0, x1-px)+3; l = max(2*m, y1-y0+6); X0 = px-l//2; Y0 = (y0+y1)//2-l//2
    for n, v in R.items():
        k = len(cel); H, W = v[0].shape[:2]
        for r in v: c = np.zeros((l, l, 4), np.float32); a, b = max(0, Y0), min(H, Y0+l); s, e = max(0, X0), min(W, X0+l); c[a-Y0:b-Y0, s-X0:e-X0] = r[a:b, s:e]; cel.append(c)
        u = est[n].pop('grupo', 1); md = est[n].pop('medio', None); est[n]['cuadros'] = [list(range(k+i, k+i+u)) for i in range(0, len(v), u)] if 'angulos' in est[n] else list(range(k, k+len(v)))
        if md: c_, m_ = md; est[n]['cuadros'] = [[k+i] for i in range(c_)]+[list(range(k+c_, k+c_+m_))]+[[k+i] for i in range(c_+m_, len(v))]
    for n in est:
        if 'igual' in est[n]: est[n] = est[est[n]['igual']]
    cl = rec['cel']; f6 = lambda q: (q*(cl-12)+6)/cl; alto = rec.get('alto') or rec['mpp']*l*cl/(cl-12); N = hojas(cel, SA+'/'+rec['id'], rec['cols'], rec['filas'], cl, rec.get('calidad', 82), rec.get('alfa', 90))
    J = {'hojas': N, 'cols': rec['cols'], 'filas': rec['filas'], 'alto': round(float(alto), 3), 'pie': [round(f6((px-X0)/l), 4), round(f6((py-Y0)/l), 4)], 'estados': est}; json.dump(J, open(SA+'/'+rec['id']+'.json', 'w'), separators=(',', ':')); print('ventana', l, 'pie', pie, len(cel), 'celdas', [os.path.getsize(SA+'/'+q)//1024 for q in N], 'KB', 'alto', J['alto'])
main()
