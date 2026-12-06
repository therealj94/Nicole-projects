# Pega el logo oficial en el parche del sombrero de la guara en un VIDEO, siguiendo el movimiento.
# Uso: python3 logo_sombrero_video.py entrada.mp4 salida.mp4 WxH x1,y1 x2,y2 x3,y3 x4,y4 [cuadro_ini] [cuadro_fin]
#   WxH: tamaño de la imagen donde se midieron las esquinas (p. ej. 1536x2720, el cuadro fijo);
#   esquinas del parche en el primer cuadro del video: arriba-izq, arriba-der, abajo-der, abajo-izq.
#   cuadro_ini/cuadro_fin (opcional): solo se pega en ese rango (p. ej. si la guara sale de cuadro).
# Seguimiento: puntos KLT dentro del parche (ida y vuelta), homografía cuadro a cuadro, re-siembra cada 6 cuadros,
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
def qmask(Q, grow):
    c = Q.mean(0); Qg = (c + (Q - c) * grow).astype(np.int32)
    m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, Qg, 255); return m
# seguimiento del propio parche: puntos dentro del parche (ampliado un poco), homografía cuadro a cuadro
def track(i0, Qi, i1):
    """Sigue el parche desde el cuadro i0 (esquinas Qi) hasta i1 (hacia adelante o atrás); devuelve {cuadro: Q}."""
    out = {i0: Qi.copy()}; Q = Qi.copy(); d = 1 if i1 >= i0 else -1
    pts = cv2.goodFeaturesToTrack(G[i0], 80, 0.005, 2, mask=qmask(Q, 1.25)); c = 0
    for i in range(i0, i1, d):
        j = i + d; c += 1
        if pts is None or len(pts) < 8:
            pts = cv2.goodFeaturesToTrack(G[i], 80, 0.003, 2, mask=qmask(Q, 1.25))
        if pts is not None:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(G[i], G[j], pts, None, winSize=(15, 15), maxLevel=3)
            b, _, _ = cv2.calcOpticalFlowPyrLK(G[j], G[i], p1, None, winSize=(15, 15), maxLevel=3)
            good = (st[:, 0] == 1) & (np.linalg.norm((b - pts).reshape(-1, 2), axis=1) < 0.8)
            if good.sum() >= 8:
                Hm, inl = cv2.findHomography(pts[good], p1[good], cv2.RANSAC, 1.5)
                if Hm is not None:
                    Q = cv2.perspectiveTransform(Q[None], Hm)[0]
                    pts = p1[good][inl[:, 0] > 0].reshape(-1, 1, 2)
            elif good.sum() >= 3:
                dd = np.median((p1[good] - pts[good]).reshape(-1, 2), 0); Q = Q + dd; pts = p1[good].reshape(-1, 1, 2)
        out[j] = Q.astype(np.float32).copy()
        if c % 6 == 0: pts = cv2.goodFeaturesToTrack(G[j], 80, 0.003, 2, mask=qmask(Q, 1.25))
    return out
# Claves opcionales (variable de entorno KEYS = archivo JSON {"cuadro": [[x,y]x4]} en píxeles del VIDEO):
# entre dos claves se mezcla el seguimiento hacia adelante desde la primera y hacia atrás desde la segunda.
K = {0: Q0}
if os.environ.get('KEYS'):
    import json
    K.update({int(k): np.float32(v) for k, v in json.load(open(os.environ['KEYS'])).items()})
# SKIP (variable de entorno, p. ej. "8-15,60-62"): cuadros con mucho barrido donde no se pega nada;
# si un tramo entre claves tiene cuadros omitidos, antes se usa solo el seguimiento hacia adelante y después solo hacia atrás.
SK = set()
for r in filter(None, os.environ.get('SKIP', '').split(',')):
    a_, b_ = [int(x) for x in r.split('-')]; SK.update(range(a_, b_ + 1))
ks = sorted(K); Qs = [None] * n
for a, b in zip(ks, ks[1:]):
    fw, bw = track(a, K[a], b), track(b, K[b], a)
    gap = [i for i in range(a, b + 1) if i in SK]
    for i in range(a, b + 1):
        if gap: w = 0.0 if i < gap[0] else 1.0
        else: w = (i - a) / (b - a); w = w * w * (3 - 2 * w)
        Qs[i] = (fw[i] * (1 - w) + bw[i] * w).astype(np.float32)
last = track(ks[-1], K[ks[-1]], n - 1)
for i in range(ks[-1], n): Qs[i] = last[i]
Qa = np.array(Qs).reshape(n, 8); k = 5
Qa = np.array([np.convolve(np.pad(Qa[:, c], k // 2, mode='edge'), np.ones(k) / k, mode='valid') for c in range(8)]).T.reshape(n, 4, 2).astype(np.float32)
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
    if A0 <= i <= B0 and i not in SK:
        f = paste(f, Qa[i])
    wr.write(f)
wr.release()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], check=True)
os.remove(tmp); print('ok', out, n, 'cuadros')
