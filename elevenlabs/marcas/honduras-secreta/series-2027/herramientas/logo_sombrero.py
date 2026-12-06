# Pega el logo oficial de Honduras Secreta en el parche del sombrero de la guara (cuadros fijos).
# Uso: python3 logo_sombrero.py entrada.png salida.png x1,y1 x2,y2 x3,y3 x4,y4
#   esquinas del parche en orden: arriba-izq, arriba-der, abajo-der, abajo-izq (píxeles del cuadro).
import sys, cv2, numpy as np, os
src, out = sys.argv[1], sys.argv[2]
Q = np.float32([[float(v) for v in p.split(',')] for p in sys.argv[3:7]])
LOGO = os.path.join(os.path.dirname(__file__), '..', '..', 'logo_honduras_secreta_oficial.png')
im = cv2.imread(src).astype(np.float32)
_m = np.zeros(im.shape[:2], np.uint8); cv2.fillConvexPoly(_m, Q.astype(np.int32), 1); _m = cv2.erode(_m, np.ones((5, 5)))
_px = im[_m > 0]; _lum = _px.mean(1); base = np.median(_px[_lum > np.percentile(_lum, 60)], 0)  # color del parche (zonas claras, sin letras)
lg = cv2.imread(LOGO, cv2.IMREAD_UNCHANGED).astype(np.float32)
# parche crema con el logo centrado (márgenes como en el sombrero oficial)
PW = int(np.linalg.norm(Q[1] - Q[0]) * 2); PH = int(np.linalg.norm(Q[3] - Q[0]) * 2); cream = base.astype(np.float32)
patch = np.ones((PH, PW, 3), np.float32) * cream
s = min((PW * .92) / lg.shape[1], (PH * .86) / lg.shape[0]); lw, lh = int(lg.shape[1] * s), int(lg.shape[0] * s)
l = cv2.resize(lg, (lw, lh), interpolation=cv2.INTER_AREA); a = l[..., 3:4] / 255
x0, y0 = (PW - lw) // 2, (PH - lh) // 2
patch[y0:y0 + lh, x0:x0 + lw] = patch[y0:y0 + lh, x0:x0 + lw] * (1 - a) + l[..., :3] * a
# perspectiva
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]), Q)
H, W = im.shape[:2]
warp = cv2.warpPerspective(patch, M, (W, H), flags=cv2.INTER_CUBIC)
mask = cv2.warpPerspective(np.ones((PH, PW), np.float32), M, (W, H))
mask = cv2.GaussianBlur(cv2.erode(mask, np.ones((3, 3))), (0, 0), 1.2)[..., None]
# luz: sombreado del parche original (luminancia muy suavizada) relativa al crema
g = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
sz = max(3, int(np.linalg.norm(Q[1] - Q[0]) / 6) | 1)
shade = cv2.GaussianBlur(cv2.medianBlur(g.astype(np.uint8), sz | 1).astype(np.float32), (0, 0), sz / 2)
ref = float(cv2.cvtColor(np.uint8([[base]]), cv2.COLOR_BGR2GRAY)[0, 0])
shade = np.clip(shade / max(ref, 1), .6, 1.25)[..., None]
warp = warp * shade
# grano y nitidez parecidos al cuadro
sc = np.linalg.norm(Q[1] - Q[0]) / PW
warp = cv2.GaussianBlur(warp, (0, 0), .45)
res = im * (1 - mask) + warp * mask
cv2.imwrite(out, np.clip(res, 0, 255).astype(np.uint8)); print('ok', out)
