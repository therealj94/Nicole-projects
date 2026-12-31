"""Láminas fotográficas (verde plano) -> láminas del juego con transparencia.
python3 lamina.py id foto_gira.jpg foto_vuelta.jpg lam/base celda salida [--toldo]      base = lam/col (…_gira.jpg, …_vuelta.jpg, .json)
--libre: el vehículo no tiene modelo 3D propio; se recorta solo por color (verde o magenta) y cada celda se apoya en las ruedas de la guía.
La silueta del modelo 3D manda: lo que el modelo de imagen pintó de más fuera de ella (sombra, piso) se descarta."""
import sys, json, numpy as np, cv2
id_, fg, fv, base, C, sal = sys.argv[1:7]; C = int(C); TOLDO = '--toldo' in sys.argv; LIBRE = '--libre' in sys.argv; J = json.load(open(base+'.json')); K = 512
def celda(foto, guia):
    n = foto.shape[0]; g = cv2.resize(guia, (n, n), interpolation=cv2.INTER_LINEAR) > 127; r = max(3, int(n*.012))
    k = cv2.dilate(g.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1)))
    f = foto.astype(np.float32); bg = np.median(np.concatenate([f[:6].reshape(-1, 3), f[-6:].reshape(-1, 3)]), 0); ex = bg[1]-max(bg[0], bg[2])
    e = f[..., 1]-np.maximum(f[..., 0], f[..., 2]); a = np.clip(1-(e-.10*ex)/(.78*ex), 0, 1)
    if TOLDO: a = np.where(cv2.erode(g.astype(np.uint8), np.ones((r, r))) > 0, np.where(np.linalg.norm(f-bg, axis=2) < 12, a, 1), a)      # dentro del modelo no hay huecos: el toldo tiene una franja verde
    a *= cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.2); c = f.copy(); s = np.maximum(f[..., 0], f[..., 2])
    ai = np.maximum(a, .15)[..., None]; c = np.where(a[..., None] < .99, (f-bg*(1-ai))/ai, f); bo = cv2.dilate((a < .97).astype(np.uint8), np.ones((7, 7))) > 0
    c[..., 1] = np.where(bo, np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2])), c[..., 1]); return np.dstack([np.clip(c, 0, 255), a*255]), g
def libre(foto, guia):
    n = foto.shape[0]; g = cv2.resize(guia, (n, n), interpolation=cv2.INTER_LINEAR) > 127; f = foto.astype(np.float32); bg = np.median(np.concatenate([f[:6].reshape(-1, 3), f[-6:].reshape(-1, 3)]), 0)
    if bg[1] > max(bg[0], bg[2]): ex = bg[1]-max(bg[0], bg[2]); e = f[..., 1]-np.maximum(f[..., 0], f[..., 2]); mag = False
    else: ex = min(bg[0], bg[2])-bg[1]; e = np.minimum(f[..., 0], f[..., 2])-f[..., 1]; mag = True
    a = np.clip(1-(e-.10*ex)/(.72*ex), 0, 1)
    m, lab, st, _ = cv2.connectedComponentsWithStats((a > .4).astype(np.uint8)); big = 1+int(np.argmax(st[1:, 4])); ok = np.isin(lab, [j for j in range(1, m) if j == big or st[j, 4] > st[big, 4]*.004])      # fuera las motas del fondo
    a *= cv2.dilate(ok.astype(np.uint8), np.ones((5, 5))); ai = np.maximum(a, .15)[..., None]; c = np.where(a[..., None] < .99, (f-bg*(1-ai))/ai, f); bo = cv2.dilate((a < .97).astype(np.uint8), np.ones((7, 7))) > 0
    if mag:
        t = np.minimum(c[..., 0], c[..., 2]); q = np.maximum(t-np.maximum(c[..., 1], 0), 0)*bo; c[..., 0] -= q; c[..., 2] -= q
    else: c[..., 1] = np.where(bo, np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2])), c[..., 1])
    c = np.dstack([np.clip(c, 0, 255), a*255])
    def base(M): y, x = np.nonzero(M); yb = np.percentile(y, 99.8); z = y > yb-(y.max()-y.min())*.25; return (x[z].min()+x[z].max())/2, yb, x.max()-x.min()
    A, B = base(a > .5), base(g); dx, dy = B[0]-A[0], B[1]-A[1]; AJ.append((dx/n, dy/n, A[2]/B[2])); lim = .05*n; dx, dy = np.clip(dx, -lim, lim)*GIRA, np.clip(dy, -lim, lim)*GIRA
    return cv2.warpAffine(c, np.float32([[1, 0, dx], [0, 1, dy]]), (n, n), flags=cv2.INTER_LINEAR), g
AJ = []; GIRA = 1
def arg(n): v = [a for a in sys.argv if a.startswith('--'+n+'=')]; return [q.split(':') for q in v[0].split('=')[1].split(',')] if v else []
ANG = {int(i): float(v) for i, v in arg('ang')}      # ángulo real de las celdas que salieron con otro giro (el juego elige por el ángulo escrito, no por el orden)
ESP = {int(i): int(j) for i, j in arg('espejo')}      # celda i = espejo de la celda j, con el ángulo contrario
def cerca(y): return int(np.argmin([abs((y-v+180) % 360-180) for v in J['yaw']]))
def hoja(foto, guia, cols, m):
    F = cv2.imread(foto); G = cv2.imread(guia[:-4]+'_sil.png', 0); r = -(-m//cols); w = F.shape[1]/cols; h = F.shape[0]/r; n = int(round(w)); L = []
    for i in range(m):
        gi = cerca(ANG[i]) if GIRA and i in ANG else i
        x, y = int(round(i % cols*w)), int(round(i//cols*h)); L.append((libre if LIBRE else celda)(cv2.resize(F[y:y+int(h), x:x+int(w)], (n, n)), G[gi//cols*K:(gi//cols+1)*K, gi % cols*K:(gi % cols+1)*K]))
    return L
L = hoja(fg, base+'_gira.jpg', 6, len(J['yaw'])); GIRA = 0; L += hoja(fv, base+'_vuelta.jpg', 4, len(J['volt'])); COP = [a for a in sys.argv if a.startswith('--copia=')]
for q in (COP[0][8:].split(',') if COP else []): L[int(q.split(':')[0])] = L[int(q.split(':')[1])]      # celda que salió con otro ángulo: se usa la vecina
for i, y in ANG.items(): J['yaw'][i] = y
for i, j in ESP.items(): L[i] = (L[j][0][:, ::-1].copy(), L[j][1][:, ::-1]); J['yaw'][i] = -J['yaw'][j]
cols = 8; O = np.zeros((-(-len(L)//cols)*C, cols*C, 4), np.uint8); err = []
for i, (c, g) in enumerate(L):
    p = c.copy(); p[..., :3] *= p[..., 3:]/255; p = cv2.resize(p, (C, C), interpolation=cv2.INTER_AREA); p[..., :3] /= np.maximum(p[..., 3:]/255, 1/255); O[i//cols*C:(i//cols+1)*C, i % cols*C:(i % cols+1)*C] = np.clip(p, 0, 255)
    q = c[..., 3] > 127; err.append((q & g).sum()/(q | g).sum())
print('coincidencia de silueta con el 3D: media %.3f, peor %.3f (celda %d)' % (np.mean(err), min(err), int(np.argmin(err))))
print('ajuste (dx, dy, ancho relativo) por celda:', [tuple(round(float(v), 3) for v in t) for t in AJ]) if AJ else None
cv2.imwrite(sal+'.png', O); cv2.imwrite(sal+'.webp', O, [cv2.IMWRITE_WEBP_QUALITY, 88])
cam = json.load(open(base+'_cam.json')); f = J['lado']/2/np.tan(np.radians(cam['fov']/2)); d = np.hypot(cam['pos'][2], cam['pos'][1]-cam['mira'][1]); e = C/J['recorte']
json.dump(dict(cols=cols, rows=O.shape[0]//C, cel=[C, C], ppm=round(f/d*e, 2), pie=[C/2, round(C/2+f*e*.86*np.cos(np.arctan2(cam['pos'][1]-.86, cam['pos'][2]))/(d+.86*np.sin(np.arctan2(cam['pos'][1]-.86, cam['pos'][2]))), 1)], centro=[C/2, C/2], centro_alto=.86, dist=round(float(d), 3), yaw=J['yaw'], volt=J['volt']), open(sal+'.json', 'w')); print(open(sal+'.json').read())
