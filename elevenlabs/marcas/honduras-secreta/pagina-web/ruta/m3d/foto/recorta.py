"""Personaje fotorrealista: del video sobre verde a cuadros recortados y hojas WebP para js/ruta3-heroe.js.
La máscara sale de cuánto verde hay de más; en el borde se despega el fondo (color = (visto - (1-a)·verde)/a) y se quita el tinte."""
import numpy as np, cv2, json, os, subprocess
def cuadros(mp4, d):
    os.makedirs(d, exist_ok=True); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp4, d+'/%04d.png'], check=True); return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.png'))
def recorta(im, lo=.10, hi=.62, jade=False):
    """im BGR u1 -> BGRA float 0..1 sin premultiplicar; jade=True respeta el resplandor verde claro de la olla"""
    f = im.astype(np.float32)/255; h, w = f.shape[:2]; m = 10; b = np.concatenate([f[:m].reshape(-1, 3), f[-m:].reshape(-1, 3), f[:, :m].reshape(-1, 3), f[:, -m:].reshape(-1, 3)]); V = np.median(b, 0)
    ex = f[..., 1]-np.maximum(f[..., 0], f[..., 2]); e0 = V[1]-max(V[0], V[2]); a = 1-np.clip((ex/e0-lo)/(hi+.28-lo), 0, 1)
    # lo de adentro es macizo: el verde de las plumas no abre huecos salvo que sea verde de fondo de verdad
    fondo = (ex/e0 > .80).astype(np.uint8); cerca = cv2.dilate(fondo, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); a = np.where((cerca > 0) | (ex/e0 > .32), a, 1.)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8)); 
    if n > 1: g = 1+np.where(st[1:, 4] > .015*st[1:, 4].max())[0]; ok = cv2.dilate(np.isin(lab, g).astype(np.uint8), np.ones((7, 7))); a = a*ok  # fuera la basura suelta (la tabla en el aire si se queda)
    c = (f-(1-a[..., None])*V)/np.maximum(a[..., None], .12); c = np.clip(c, 0, 1); tope = np.maximum(c[..., 0], c[..., 2]); borde = cv2.dilate((a < .98).astype(np.uint8), np.ones((5, 5))) > 0
    med = (c[..., 0]+c[..., 2])/2; lim = np.where(borde, np.where(c[..., 2] > c[..., 0]*1.15, np.maximum(c[..., 1]*0+c[..., 2]*.9, med), med*1.05), np.inf); c[..., 1] = np.minimum(c[..., 1], lim)
    if jade: q = np.minimum(f[..., 0], f[..., 2]); j = ((q > .40) & (ex > .10)).astype(np.uint8); j = cv2.dilate(cv2.morphologyEx(j, cv2.MORPH_OPEN, np.ones((7, 7))), np.ones((3, 3))).astype(np.float32); j = cv2.GaussianBlur(j*np.clip((cv2.GaussianBlur(q, (0, 0), 2)-.40)/.20, 0, 1), (0, 0), 1.5); a = np.maximum(a, j); c = c*(1-j[..., None])+np.maximum(f, np.array([.55, .85, .45]))*j[..., None]
    # color de los vecinos macizos hacia afuera, para que la transparencia no traiga orilla
    k = (a > .92).astype(np.float32); cc = cv2.GaussianBlur(c*k[..., None], (0, 0), 2.2); kk = cv2.GaussianBlur(k, (0, 0), 2.2); ex_ = cc/np.maximum(kk, 1e-4)[..., None]; t = np.clip((.92-a)/.5, 0, 1)[..., None]*(kk > .004)[..., None]; c = c*(1-t)+ex_*t
    return np.dstack([c, a])
def caja(L): M = np.max([x[..., 3] for x in L], 0) > .02; y = np.where(M.any(1))[0]; x = np.where(M.any(0))[0]; return x[0], y[0], x[-1]+1, y[-1]+1
def hojas(celdas, sal, cols, filas, cel, calidad=82, alfa=90):
    """celdas: BGRA float cuadradas; devuelve nombres"""
    from PIL import Image
    por = cols*filas; N = []
    for h in range(0, len(celdas), por):
        o = np.zeros((cel*filas, cel*cols, 4), np.float32); g = celdas[h:h+por]
        for i, c in enumerate(g):
            p = c.copy(); p[..., :3] *= p[..., 3:]; p = cv2.resize(p, (cel-12, cel-12), interpolation=cv2.INTER_AREA); q = p.copy(); q[..., :3] /= np.maximum(p[..., 3:], 1e-3); q[..., :3] = np.where(p[..., 3:] > .004, q[..., :3], 0); y, x = (i//cols)*cel+6, (i % cols)*cel+6; o[y:y+cel-12, x:x+cel-12] = q
        u = (np.clip(o, 0, 1)*255+.5).astype(np.uint8)[..., [2, 1, 0, 3]]; n = '%s_%s.webp' % (sal, 'abcdefgh'[h//por]); Image.fromarray(u).save(n, quality=calidad, alpha_quality=alfa, method=6); N.append(os.path.basename(n))
    return N
