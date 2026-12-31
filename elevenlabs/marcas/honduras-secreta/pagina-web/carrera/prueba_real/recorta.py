"""Recorta el vehículo del fondo verde de estudio (con degradado y sombra): color de fondo por tono, sin confundir la franja verde del toldo."""
import numpy as np, cv2
def recorta(im):
    """im BGR uint8 -> BGRA float (color sin verde, alfa 0..1)"""
    f = im.astype(np.float32)/255; h, w = f.shape[:2]; L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); a, b = L[..., 1]-128, L[..., 2]-128; l = L[..., 0]+1
    b_, g, r = f[..., 0], f[..., 1], f[..., 2]; s = f.sum(2)+1e-3; cr = np.dstack([b_/s, g/s, r/s])                       # tono sin brillo: aguanta la sombra
    bo = np.zeros((h, w), bool); m = int(h*.02); bo[:m] = bo[-m:] = True; bo[:, :m] = bo[:, -m:] = True; bo &= g > np.maximum(r, b_)*1.15
    # fondo: polinomio suave del tono, ajustado con lo que ya se sabe que es fondo y ampliado dos veces
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = xx/w-.5, yy/h-.5; B = np.dstack([np.ones_like(x), x, y, x*y, x*x, y*y]); k = bo.copy()
    for t in (.030, .026, .024):
        q = np.flatnonzero(k)[::max(1, k.sum()//40000)]; co, *_ = np.linalg.lstsq(B.reshape(-1, 6)[q], cr.reshape(-1, 3)[q], rcond=None); F = B@co; d = np.linalg.norm(cr-F, axis=2); k = (d < t) & (g > np.maximum(r, b_)*1.08)
    al = np.clip((d-.022)/.050, 0, 1); al[(g < np.maximum(r, b_)*1.02)] = 1
    lum = f@np.array([.114, .587, .299], np.float32)
    al = np.where((lum < .10), 1, al)
    # lo chiquito suelto no cuenta; huecos de verdad (entre postes) sí
    n, lb, st, _ = cv2.connectedComponentsWithStats((al > .5).astype(np.uint8)); g_ = lb == (1+np.argmax(st[1:, 4])); al = np.where(cv2.dilate(g_.astype(np.uint8), np.ones((5, 5))) > 0, al, 0)
    n, lb, st, _ = cv2.connectedComponentsWithStats((al < .5).astype(np.uint8)); 
    for i in range(1, n):
        if st[i, 4] < h*w*.00035: al[lb == i] = np.maximum(al[lb == i], 1)
    al = cv2.GaussianBlur(al, (0, 0), .8); al = np.clip((al-.12)/.80, 0, 1)
    # quita el reflejo verde del borde y de los vidrios
    borde = cv2.dilate((al < .98).astype(np.uint8), np.ones((9, 9))) > 0; c = f.copy(); lim = np.maximum(r, b_)*.98; c[..., 1] = np.where(borde, np.minimum(g, lim), g)
    return np.dstack([c, al])
