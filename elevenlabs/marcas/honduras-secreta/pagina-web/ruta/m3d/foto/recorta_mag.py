"""Recorte sobre fondo magenta (para personajes con verde: Apawsa, Dulce, el chaleco). Misma salida que recorta.py: BGRA 0..1 sin premultiplicar."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recorta import *
def recorta_m(im, lo=.08, hi=.82, chico=.004):
    f = im.astype(np.float32)/255; V = np.median(np.concatenate([f[:10].reshape(-1, 3), f[-10:].reshape(-1, 3), f[:, :10].reshape(-1, 3), f[:, -10:].reshape(-1, 3)]), 0)
    ex = np.minimum(f[..., 0], f[..., 2])-f[..., 1]; e0 = min(V[0], V[2])-V[1]; q = ex/e0; a = 1-np.clip((q-lo)/(hi-lo), 0, 1)
    fondo = (q > .80).astype(np.uint8); cerca = cv2.dilate(fondo, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); a = np.where((cerca > 0) | (q > .5), a, 1.)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8))
    if n > 1: g = 1+np.where(st[1:, 4] > chico*st[1:, 4].max())[0]; a = a*cv2.dilate(np.isin(lab, g).astype(np.uint8), np.ones((7, 7)))
    c = np.clip((f-(1-a[..., None])*V)/np.maximum(a[..., None], .12), 0, 1); borde = cv2.dilate((a < .98).astype(np.uint8), np.ones((25, 25))) > 0
    s = np.where(borde, np.clip(np.minimum(c[..., 0], c[..., 2])-c[..., 1]*1.04, 0, 1), 0); c[..., 0] -= s; c[..., 2] -= s
    k = (a > .92).astype(np.float32); cc = cv2.GaussianBlur(c*k[..., None], (0, 0), 2.2); kk = cv2.GaussianBlur(k, (0, 0), 2.2); t = np.clip((.92-a)/.5, 0, 1)[..., None]*(kk > .004)[..., None]
    return np.dstack([c*(1-t)+cc/np.maximum(kk, 1e-4)[..., None]*t, a])
