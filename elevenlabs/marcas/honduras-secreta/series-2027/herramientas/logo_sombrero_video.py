# Pega el logo oficial en el parche del sombrero de la guara en un VIDEO, siguiendo el movimiento.
# Uso: python3 logo_sombrero_video.py entrada.mp4 salida.mp4 WxH x1,y1 x2,y2 x3,y3 x4,y4 [cuadro_ini] [cuadro_fin]
#   WxH: tamaño de la imagen donde se midieron las esquinas (p. ej. 1536x2720, el cuadro fijo);
#   esquinas del parche en el primer cuadro del video: arriba-izq, arriba-der, abajo-der, abajo-izq.
#   cuadro_ini/cuadro_fin (opcional): solo se pega en ese rango (p. ej. si la guara sale de cuadro).
# Seguimiento: puntos KLT sobre el sombrero (ida y vuelta), afín parcial con RANSAC desde el cuadro 0,
# suavizado temporal; en cada cuadro se pega el parche con la misma receta que logo_sombrero.py.
import sys, os, cv2, numpy as np, subprocess
src, out = sys.argv[1], sys.argv[2]
RW, RH = [float(v) for v in sys.argv[3].split('x')]
Q0 = np.float32([[float(v) for v in p.split(',')] for p in sys.argv[4:8]])
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'logo_honduras_secreta_oficial.png')
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
n = len(F); H, W = F[0].shape[:2]
A0 = int(sys.argv[8]) if len(sys.argv) > 8 else 0; B0 = int(sys.argv[9]) if len(sys.argv) > 9 else n - 1
Q0 = Q0 * np.float32([W / RW, H / RH])
G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]
c0 = Q0.mean(0); w0 = np.linalg.norm(Q0[1] - Q0[0])
def region(c, s):
    m = np.zeros((H, W), np.uint8); r = w0 * s
    cv2.rectangle(m, (int(c[0] - 1.1 * r), int(c[1] - 1.0 * r)), (int(c[0] + 1.1 * r), int(c[1] + 0.6 * r)), 255, -1); return m
T = [None] * n; T[0] = np.array([[1, 0, 0], [0, 1, 0]], float)
ref = cv2.goodFeaturesToTrack(G[0], 150, 0.01, 3, mask=region(c0, 1)); cur = ref.copy()
for i in range(n - 1):
    p1, st, _ = cv2.calcOpticalFlowPyrLK(G[i], G[i + 1], cur, None, winSize=(21, 21), maxLevel=4)
    b, _, _ = cv2.calcOpticalFlowPyrLK(G[i + 1], G[i], p1, None, winSize=(21, 21), maxLevel=4)
    good = (st[:, 0] == 1) & (np.linalg.norm((b - cur).reshape(-1, 2), axis=1) < 1.0)
    if good.sum() < 6: T[i + 1] = T[i]; continue
    A, inl = cv2.estimateAffinePartial2D(ref[good], p1[good], method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if A is None: T[i + 1] = T[i]; continue
    T[i + 1] = A; keep = good.copy(); keep[good] = inl[:, 0].astype(bool)
    cur, ref = p1[keep].reshape(-1, 1, 2), ref[keep].reshape(-1, 1, 2)
    if len(cur) < 30:
        s = np.hypot(A[0, 0], A[1, 0]); c = A @ np.array([*c0, 1.0])
        new = cv2.goodFeaturesToTrack(G[i + 1], 150, 0.01, 3, mask=region(c, s))
        if new is not None:
            cur = np.concatenate([cur, new]); ref = np.concatenate([ref, cv2.transform(new, cv2.invertAffineTransform(A))])
P = np.array([[t[0, 2], t[1, 2], np.hypot(t[0, 0], t[1, 0]), np.arctan2(t[1, 0], t[0, 0])] for t in T])
k = 5; Ps = np.array([np.convolve(np.pad(P[:, c], k // 2, mode='edge'), np.ones(k) / k, mode='valid') for c in range(4)]).T
lg = cv2.imread(LOGO, cv2.IMREAD_UNCHANGED).astype(np.float32)
# color del parche medido en el cuadro 0
_m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(_m, Q0.astype(np.int32), 1); _m = cv2.erode(_m, np.ones((3, 3)))
_px = F[0][_m > 0].astype(np.float32); _l = _px.mean(1); base = np.median(_px[_l > np.percentile(_l, 60)], 0)
PW = int(w0 * 2.5); PH = int(np.linalg.norm(Q0[3] - Q0[0]) * 2.5)
patch = np.ones((PH, PW, 3), np.float32) * base
s = min((PW * .92) / lg.shape[1], (PH * .86) / lg.shape[0]); lw, lh = int(lg.shape[1] * s), int(lg.shape[0] * s)
l = cv2.resize(lg, (lw, lh), interpolation=cv2.INTER_AREA); a = l[..., 3:4] / 255
x0, y0 = (PW - lw) // 2, (PH - lh) // 2
patch[y0:y0 + lh, x0:x0 + lw] = patch[y0:y0 + lh, x0:x0 + lw] * (1 - a) + l[..., :3] * a
refl = float(cv2.cvtColor(np.uint8([[base]]), cv2.COLOR_BGR2GRAY)[0, 0])
def paste(im, Q):
    im = im.astype(np.float32)
    x, y, w, h = cv2.boundingRect(Q.astype(np.int32)); pad = 12
    x1, y1, x2, y2 = max(0, x - pad), max(0, y - pad), min(W, x + w + pad), min(H, y + h + pad)
    Ql = Q - np.float32([x1, y1]); sub = im[y1:y2, x1:x2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]), Ql)
    wp = cv2.warpPerspective(patch, M, (x2 - x1, y2 - y1), flags=cv2.INTER_AREA)
    mk = cv2.warpPerspective(np.ones((PH, PW), np.float32), M, (x2 - x1, y2 - y1))
    mk = cv2.GaussianBlur(cv2.erode(mk, np.ones((3, 3))), (0, 0), 1.0)[..., None]
    g = cv2.cvtColor(sub.astype(np.uint8), cv2.COLOR_BGR2GRAY)
    sz = max(3, int(np.linalg.norm(Q[1] - Q[0]) / 6) | 1)
    sh = cv2.GaussianBlur(cv2.medianBlur(g, sz | 1).astype(np.float32), (0, 0), sz / 2)
    sh = np.clip(sh / max(refl, 1), .6, 1.25)[..., None]
    wp = cv2.GaussianBlur(wp * sh, (0, 0), .45)
    im[y1:y2, x1:x2] = sub * (1 - mk) + wp * mk
    return np.clip(im, 0, 255).astype(np.uint8)
tmp = out + '.noaudio.mp4'
wr = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*'mp4v'), fps, (W, H))
for i, f in enumerate(F):
    if A0 <= i <= B0:
        tx, ty, sc, an = Ps[i]
        A = np.array([[sc * np.cos(an), -sc * np.sin(an), tx], [sc * np.sin(an), sc * np.cos(an), ty]])
        f = paste(f, cv2.transform(Q0[None], A)[0].astype(np.float32))
    wr.write(f)
wr.release()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], check=True)
os.remove(tmp); print('ok', out, n, 'cuadros')
