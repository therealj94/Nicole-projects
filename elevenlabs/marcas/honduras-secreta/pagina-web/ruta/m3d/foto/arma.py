"""Junta las tomas recortadas de un personaje en hojas WebP y su JSON.  Uso: arma.py receta.json carpeta_tomas carpeta_salida
receta: {id, alto (m de la celda), cel, cols, filas, calidad, tomas:{gira:{mp4, n, grados}, otro:{mp4, desde, hasta, n, fps, una}}}"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from recorta import *
def suave(x, k=9): p = np.pad(x, k//2, mode='edge'); return np.convolve(p, np.ones(k)/k, 'valid')
def recorrido(R):
    """cuánto cambia la imagen a lo largo de la toma (para repartir los cuadros parejo) y cuál es el cuadro más simétrico (el recto)"""
    S = [cv2.resize(r[..., :3]*r[..., 3:], (160, 160), interpolation=cv2.INTER_AREA) for r in R]; d = [0]+[max(0, float(np.abs(S[i]-S[i-1]).mean())) for i in range(1, len(S))]; d = np.array(d); d = np.maximum(d-np.percentile(d[1:], 5)*.8, 0); A = [cv2.resize(r[..., 3], (240, 240), interpolation=cv2.INTER_AREA) for r in R]; o = []
    for a in A: x = np.where(a[int(np.where(a.max(1) > .5)[0][-1])-8:].max(0) > .5)[0]; c = int(round((x[0]+x[-1])/2)); m = min(c, 239-c); w = a[:, c-m:c+m+1]; o.append(np.abs(w-w[:, ::-1]).sum())
    return np.cumsum(d), int(np.argmin(suave(np.array(o), 5)))
def main():
    rec = json.load(open(sys.argv[1])); TO, SA = sys.argv[2], sys.argv[3]; os.makedirs(SA, exist_ok=True); R = {}; est = {}; cel = []
    for n, t in rec['tomas'].items():
        d = TO+'/_'+n; L = cuadros(TO+'/'+t['mp4'], d); L = L[t.get('desde', 0):t.get('hasta', len(L))]; X = [recorta(cv2.imread(f)) for f in L]; [os.remove(f) for f in os.listdir(d) and [os.path.join(d, q) for q in os.listdir(d)]]; os.rmdir(d)
        if 'grados' in t:
            q, im_ = recorrido(X); lo, hi = q[0], q[-1]; g = t['grados']; im_ = t.get('medio', im_); m = q[im_]; obj = np.linspace(-1, 1, t['n']); ang = np.interp(q, [lo, m, hi], [-1, 0, 1]); idx = [int(np.argmin(abs(ang-o)+np.arange(len(q))*1e-7)) for o in obj]; print(n, 'recto', im_, 'cuadros', idx); est[n] = {'angulos': [round(float(o*g), 2) for o in obj], 'fps': 10}
        else: idx = np.linspace(0, len(X)-1, t['n']+(0 if t.get('una') else 1)).round().astype(int)[:t['n']]; est[n] = {'fps': t.get('fps', 12), **({'una': 1} if t.get('una') else {})}
        R[n] = [X[i] for i in idx]
    # misma ventana para todo: cuadrada, centrada en el pie de la tabla recta
    x0, y0, x1, y1 = caja([r for v in R.values() for r in v]); px, py = rec.get('pie_px') or (None, None)
    if px is None: r = R['gira'][len(R['gira'])//2]; a = r[..., 3] > .5; yb = np.where(a.any(1))[0][-1]; px = int(np.median(np.where(a[yb-12:yb+1])[1])); py = yb-rec.get('hunde', 0)
    m = max(px-x0, x1-px)+3; l = max(2*m, y1-y0+6); X0 = px-l//2; Y0 = (y0+y1)//2-l//2; print('ventana', l, X0, Y0, 'pie', px, py)
    for n, v in R.items():
        k = len(cel); H, W = v[0].shape[:2]
        for r in v: c = np.zeros((l, l, 4), np.float32); a, b = max(0, Y0), min(H, Y0+l); s, e = max(0, X0), min(W, X0+l); c[a-Y0:b-Y0, s-X0:e-X0] = r[a:b, s:e]; cel.append(c)
        est[n]['cuadros'] = [[k+i] for i in range(len(v))] if 'angulos' in est[n] else list(range(k, k+len(v)))
    cl = rec['cel']; f6 = lambda q: (q*(cl-12)+6)/cl; N = hojas(cel, SA+'/'+rec['id'], rec['cols'], rec['filas'], cl, rec.get('calidad', 82), rec.get('alfa', 90)); J = {'hojas': N, 'cols': rec['cols'], 'filas': rec['filas'], 'alto': rec['alto'], 'pie': [round(f6((px-X0)/l), 4), round(f6((py-Y0)/l), 4)], 'estados': est}; json.dump(J, open(SA+'/'+rec['id']+'.json', 'w'), separators=(',', ':')); print(len(cel), 'celdas', [os.path.getsize(SA+'/'+q)//1024 for q in N], 'KB', J['pie'])
main()
