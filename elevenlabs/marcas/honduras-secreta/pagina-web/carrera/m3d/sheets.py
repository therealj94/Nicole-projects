"""Mosaicos de materiales: recorta las hojas fotografiadas, quita brillos y luz de estudio, y arma un atlas con color, relieve y rugosidad."""
import numpy as np, cv2, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
class Hojas:
    def __init__(s, **f): s.h = {k: Image.open(v).convert('RGB') for k, v in f.items()}
    def __call__(s, h, c, r, n=4, m=26, w=512, alto=None, gira=False):
        im = s.h[h]; q = im.width/n; a = im.crop((int(c*q+m), int(r*q+m), int((c+1)*q-m), int((r+1)*q-m))); a = a.transpose(Image.ROTATE_90) if gira else a; return np.array(a.resize((w, alto or w), Image.LANCZOS)).astype(float)
def parejo(a, s=70, guarda=None):
    """quita luz y brillos de estudio. guarda: 'x' conserva el degradado a lo ancho, 'y' a lo alto"""
    l = a.mean(-1); b = gf(l, 9); br = np.clip((l-np.percentile(l, 88))/40, 0, 1)*np.clip(1-(a.max(-1)-a.min(-1))/170, 0, 1); L = np.stack([gf(a[..., c], s, mode='nearest') for c in range(3)], -1)
    obj = np.median(L, 0, keepdims=True) if guarda == 'x' else np.median(L, 1, keepdims=True) if guarda == 'y' else np.median(L, (0, 1), keepdims=True); d = a-L; k = np.percentile(np.abs(d), 97)*1.6; return np.clip(np.clip(d, -k*1.4, k)+obj, 0, 255)
class Atlas:
    def __init__(s, n): s.n = n; s.a = np.zeros((n, n, 3))+110; s.h = np.zeros((n, n)); s.r = np.full((n, n), .7); s.t = {}
    def pon(s, nom, im, x, y, w, h, rug=.7, rel=1., fino=1.2, gr=10, pad=7):
        q = cv2.resize(im, (w-2*pad, h-2*pad), interpolation=cv2.INTER_AREA); q = np.pad(q, ((pad, pad), (pad, pad), (0, 0)), 'edge'); s.a[y:y+h, x:x+w] = q; l = q.mean(-1); d = np.clip((gf(l, .7)-gf(l, gr))/28, -1.2, 1.2); s.h[y:y+h, x:x+w] = d*rel; s.r[y:y+h, x:x+w] = np.clip(rug-.10*d+.03, .05, 1); s.t[nom] = ((x+pad+1)/s.n, (y+pad+1)/s.n, (x+w-pad-1)/s.n, (y+h-pad-1)/s.n)
    def uv(s, nom, u, v): t = s.t[nom]; return np.stack([t[0]+(t[2]-t[0])*np.clip(u, 0, 1), t[1]+(t[3]-t[1])*np.clip(v, 0, 1)], -1)
    def tex(s, k=1.6, ln=1024, lo=512, q=(82, 72, 74)):
        gx = np.gradient(s.h, axis=1)*k; gy = np.gradient(s.h, axis=0)*k; n = np.stack([-gx, gy, np.ones_like(s.h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); o = []
        for a, l, c in ((s.a, s.n, q[0]), (n*127.5+127.5, ln, q[1]), (np.stack([np.ones_like(s.r), s.r, s.r*0], -1)*255, lo, q[2])): i = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((l, l), Image.LANCZOS); i.q = c; o.append(i)
        return o
pp = lambda x: 1-np.abs((np.asarray(x, float) % 2)-1)            # ida y vuelta: repite sin costura
