"""Láminas de objetos (caja, llanta, cáscara, lodo) desde una hoja de 4x4 fotos sobre magenta: python3 objetos.py hoja.jpg carpeta
Una fila por objeto. Cada vista se apoya en el piso (pie) y lleva sus metros reales (ppm)."""
import sys, json, numpy as np, cv2
F = cv2.imread(sys.argv[1]).astype(np.float32); n = F.shape[0]//4; C = 256; sal = sys.argv[2]
# fila, metros de alto o de ancho que mide de verdad, eje, celdas (columna, espejo) y su ángulo. La llanta rueda hacia adelante: a 0 grados se le ve la banda.
O = dict(caja=(0, 1.75, 'x', [(k % 4, 0, k*22.5) for k in range(16)]), llanta=(1, 1.7, 'y', [(c, e, a+180*v) for v in (0, 1) for c, e, a in ((3, 0, 0), (2, 0, 30), (1, 1, 60), (0, 0, 90), (1, 0, 120), (2, 1, 150))]),
         platano=(2, 1.9, 'x', [(k % 4, 0, k*22.5) for k in range(16)]), lodo=(3, 4.1, 'x', [(k % 4, k//4 % 2, k*22.5) for k in range(16)]))
def corta(f, c):
    p = F[f*n:(f+1)*n, c*n:(c+1)*n]; bg = np.median(p[:8].reshape(-1, 3), 0); ex = min(bg[0], bg[2])-bg[1]; e = np.minimum(p[..., 0], p[..., 2])-p[..., 1]; a = np.clip(1-(e-.10*ex)/(.72*ex), 0, 1)
    m, lab, st, _ = cv2.connectedComponentsWithStats((a > .4).astype(np.uint8)); ok = np.isin(lab, [j for j in range(1, m) if st[j, 4] > st[1:, 4].max()*.0008]); a *= cv2.dilate(ok.astype(np.uint8), np.ones((5, 5)))
    ai = np.maximum(a, .15)[..., None]; q = np.where(a[..., None] < .99, (p-bg*(1-ai))/ai, p); bo = cv2.dilate((a < .97).astype(np.uint8), np.ones((9, 9))) > 0; q[..., (0, 2)] -= (np.maximum(np.minimum(q[..., 0], q[..., 2])-np.maximum(q[..., 1], 0), 0)*bo)[..., None]
    y, x = np.nonzero(a > .5); return np.dstack([np.clip(q, 0, 255)*a[..., None], a*255]), (x.min(), x.max(), y.min(), y.max())
for id_, (f, metros, eje, celdas) in O.items():
    V = [corta(f, c) for c in range(4)]; b = V[0][1]; ref = (b[1]-b[0]) if eje == 'x' else (b[3]-b[2])      # la escala sale de la primera vista y vale para las cuatro
    W = max(v[1][1]-v[1][0] for v in V); H = max(v[1][3]-v[1][2] for v in V); esc = min((C-16)/W, (C-24)/H); ppm = ref*esc/metros; pie = C-14; cols = 4; rows = -(-len(celdas)//4); L = np.zeros((rows*C, cols*C, 4), np.uint8)
    for k, (c, esp, _) in enumerate(celdas):
        q, (x0, x1, y0, y1) = V[c]; base = (y1-(y1-y0)*.42) if id_ == 'lodo' else (y1-(y1-y0)*.10 if id_ != 'llanta' else y1); M = np.float32([[esc, 0, C/2-(x0+x1)/2*esc], [0, esc, pie-(C*.35 if id_ == 'lodo' else 14)-base*esc]])
        g = cv2.GaussianBlur(q, (0, 0), max(.01, .42/esc)); r = cv2.warpAffine(g, M, (C, C), flags=cv2.INTER_LINEAR); r[..., :3] /= np.maximum(r[..., 3:]/255, 1/255); r = r[:, ::-1] if esp else r; L[k//cols*C:(k//cols+1)*C, k % cols*C:(k % cols+1)*C] = np.clip(r, 0, 255)
    cv2.imwrite(sal+'/obj_%s.webp' % id_, L, [cv2.IMWRITE_WEBP_QUALITY, 88]); cv2.imwrite('ob_%s.png' % id_, L)
    json.dump(dict(cols=cols, rows=rows, cel=[C, C], ppm=round(float(ppm), 2), pie=[C/2, round(pie-(C*.35 if id_ == 'lodo' else 14), 1)], yaw=[a for *_, a in celdas], volt=[]), open(sal+'/obj_%s.json' % id_, 'w')); print(id_, round(float(ppm), 1), 'px por metro', L.shape)
