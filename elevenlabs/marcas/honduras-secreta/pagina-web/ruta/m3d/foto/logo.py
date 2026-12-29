"""Pone el logo oficial sobre el parche del sombrero en los cuadros fijos (los generadores deforman las letras chicas) y deja aire alrededor."""
import numpy as np, cv2, os
O = os.path.normpath(os.path.dirname(os.path.abspath(__file__))+'/../../../../logo_honduras_secreta_oficial.png')
def logo(im, quad):
    """im BGR; quad: 4 esquinas del interior del parche (arriba izq., arriba der., abajo der., abajo izq.)"""
    g = cv2.imread(O, cv2.IMREAD_UNCHANGED).astype(np.float32); h, w = g.shape[:2]; mx, my = int(w*.035), int(h*.07); g = cv2.copyMakeBorder(g, my, my, mx, mx, cv2.BORDER_CONSTANT); h, w = g.shape[:2]; a = g[..., 3:]/255; q = np.float32(quad); g[..., :3] *= a
    esc = max(1, w/np.linalg.norm(q[1]-q[0])/1.5); g = cv2.GaussianBlur(g, (0, 0), esc*.45); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q); L = cv2.warpPerspective(g, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_AREA); m = cv2.GaussianBlur(cv2.fillConvexPoly(np.zeros(im.shape[:2], np.float32), q.astype(np.int32), 1.), (0, 0), 1.2)[..., None]
    f = im.astype(np.float32); y0, y1, x0, x1 = int(q[:, 1].min()), int(q[:, 1].max()), int(q[:, 0].min()), int(q[:, 0].max()); r = f[y0:y1, x0:x1]; claro = r.mean(-1) > np.percentile(r.mean(-1), 62); base = np.median(r[claro], 0); sh = base*(1+cv2.GaussianBlur(np.random.default_rng(1).normal(0, .05, im.shape[:2]).astype(np.float32), (0, 0), 1.1))[..., None]
    lum = float(base.mean()/225); a = np.clip(L[..., 3:]/255*1.35, 0, 1); col = L[..., :3]/np.maximum(L[..., 3:]/255, .02)*lum; n = sh*(1-a)+col*a; return np.clip(f*(1-m)+n*m, 0, 255).astype(np.uint8)
def aire(im, k=.82, dx=0, dy=0):
    h, w = im.shape[:2]; V = np.median(np.concatenate([im[:12].reshape(-1, 3), im[-12:].reshape(-1, 3)]), 0); s = cv2.resize(im, (int(w*k), int(h*k)), interpolation=cv2.INTER_AREA); o = np.zeros_like(im)+V.astype(np.uint8); y, x = int((h-s.shape[0])/2+dy*h), int((w-s.shape[1])/2+dx*w); o[y:y+s.shape[0], x:x+s.shape[1]] = s; b = 24
    m = np.zeros((h, w), np.float32); m[y+b:y+s.shape[0]-b, x+b:x+s.shape[1]-b] = 1; m = cv2.GaussianBlur(m, (0, 0), b/2.5)[..., None]; return (o*m+V*(1-m)).astype(np.uint8)
