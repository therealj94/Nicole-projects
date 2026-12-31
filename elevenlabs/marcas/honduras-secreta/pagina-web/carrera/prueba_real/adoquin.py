"""Adoquín parejo, chico y gris para el plano (repite cada 6 m a lo ancho y 6 m a lo largo). python3 adoquin.py salida -> _c.jpg _n.png _r.png"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
S = 2048; r = np.random.default_rng(4); H = np.zeros((S, S), np.float32); nf = 15; yy = np.cumsum(r.uniform(.85, 1.15, nf)); yy = np.r_[0, yy/yy[-1]*S]
def ruido(e, s): a = np.random.default_rng(s).standard_normal((S, S)); a = nd.gaussian_filter(a, e, mode='wrap'); return (a/a.std()).astype(np.float32)
Y, X = np.mgrid[0:S, 0:S].astype(np.float32); wx = X+ruido(26, 1)*3.2+ruido(90, 2)*5; wy = Y+ruido(26, 3)*3.2+ruido(90, 5)*7; J = np.full((S, S), 99., np.float32); T = np.zeros((S, S, 3), np.float32)
for f in range(nf):
    a, b = yy[f], yy[f+1]; n = int(r.integers(9, 12)); xx = np.cumsum(r.uniform(.72, 1.28, n)); xx = xx/xx[-1]*S; xx = np.r_[xx[-1]-S, xx]+r.uniform(0, S)
    for i in range(n):
        cx = (xx[i]+xx[i+1])/2; hw = (xx[i+1]-xx[i])/2-3.2; cy = (a+b)/2; hh = (b-a)/2-3.2+r.uniform(-1.5, .8); dx = (wx-cx+S/2) % S-S/2; dy = (wy-cy+S/2) % S-S/2; R = r.uniform(12, 24)
        qx, qy = np.abs(dx)-hw+R, np.abs(dy)-hh+R; d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-R; m = d < 0
        h = np.clip(-d/20, 0, 1); h = 1-(1-h)**2.4; H = np.where(m, np.maximum(H, h*.9+r.uniform(-.08, .1)+(dx/hw*r.uniform(-.05, .05)+dy/hh*r.uniform(-.05, .05))), H); J = np.minimum(J, np.maximum(d, 0)); T[m] = np.array([1.0, .98, .945])*r.normal(100, 9)+r.normal(0, .8, 3)
suelo = J > 0; g = ruido(1.2, 7)*3+ruido(5, 8)*5+ruido(40, 9)*7; C = np.where(suelo[..., None], np.array([74, 66, 56], np.float32), T)+g[..., None]; C *= (.80+.20*np.clip(H/.5, 0, 1))[..., None]; al = nd.gaussian_filter(C, (1.1, 1.1, 0), mode='wrap')
Hh = H+ruido(3, 11)*.018+ruido(14, 12)*.04; gy, gx = np.gradient(nd.gaussian_filter(Hh, 1.5, mode='wrap')); Nn = np.dstack([-gx*9, gy*9, np.ones_like(gx)]); Nn /= np.linalg.norm(Nn, axis=2, keepdims=True); ch = np.clip(ruido(150, 21)*.5+.1, 0, 1); ro = np.clip(np.where(suelo, .55, .62)-ch*.38+ruido(8, 22)*.03, .12, 1)
Image.fromarray(np.clip(al, 0, 255).astype(np.uint8)).save(sys.argv[1]+'_c.jpg', quality=92); Image.fromarray(((Nn*.5+.5)*255).astype(np.uint8)).save(sys.argv[1]+'_n.png'); Image.fromarray((ro*255).astype(np.uint8)).convert('RGB').save(sys.argv[1]+'_r.png')
