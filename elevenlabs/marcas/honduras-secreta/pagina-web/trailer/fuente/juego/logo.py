#!/usr/bin/env python3
"""Repone el logo oficial en el parche del sombrero cuando la animación deformó las letras. Sigue el parche desde un cuadro clave.
uso: python3 logo.py ENTRADA SALIDA toma [toma ...] [hoja.jpg]"""
import os, subprocess as sp, sys
import numpy as np, cv2
A = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; cv2.setNumThreads(2)
# toma: [(cuadro clave, primer cuadro, último cuadro, esquinas del parche: arriba izq, arriba der, abajo der, abajo izq)]
Q = {'t1': [(8, 0, 66, [(510.7, 964.6), (597, 957), (607.5, 985), (523.5, 993.5)])],
     't4': [(38, 27, 68, [(514.7, 1085.1), (569.8, 1090.9), (546.8, 1122.2), (497.1, 1111.4)]), (96, 74, 119, [(566, 1119.6), (638.6, 1126.7), (650.7, 1166.4), (573.5, 1159.7)])],
     't2': [(36, 24, 52, [(816.5, 708.4), (869.5, 711.4), (867.4, 732.2), (813.5, 727.6)]), (78, 66, 92, [(797.5, 666.9), (866.1, 674.4), (863, 699.5), (794.7, 690.8)])]}
L = cv2.imread(A + '/../../../borrador/img/logo.png', -1).astype(np.float32) / 255; ys, xs = np.where(L[..., 3] > .1); L = L[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def lee(f): return np.frombuffer(sp.check_output(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']), np.uint8).reshape(-1, H, W, 3).copy()
def crece(q, k): c = q.mean(0); return (q - c) * k + c
def a33(m): return np.vstack([m, [0, 0, 1]])
def g(f): return cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1)

def sigue(V, k, a, b, q):
    """Del cuadro clave hacia adelante y hacia atrás: flujo entre vecinos y ajuste fino contra el cuadro clave."""
    g0 = g(V[k]); z = crece(q, 1.6); x0, y0 = z.min(0).astype(int); x1, y1 = z.max(0).astype(int); R = g0[y0:y1, x0:x1].astype(np.float32); L0 = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]])
    m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, z.astype(np.int32), 255); P0 = cv2.goodFeaturesToTrack(g0, 90, .005, 2, mask=m); out = {k: (np.eye(3), 1.)}
    for paso in (1, -1):
        M = np.eye(3); ant = g0; pts = P0.copy()
        for t in range(k + paso, (b if paso > 0 else a) + paso, paso):
            if not 0 <= t < len(V): break
            f = g(V[t]); n, st, _ = cv2.calcOpticalFlowPyrLK(ant, f, pts, None, winSize=(21, 21), maxLevel=4); r, s2, _ = cv2.calcOpticalFlowPyrLK(f, ant, n, None, winSize=(21, 21), maxLevel=4)
            ok = (st.ravel() == 1) & (s2.ravel() == 1) & (np.abs(r - pts).max((1, 2)) < 1); D = None
            if ok.sum() >= 5: D, _ = cv2.estimateAffine2D(pts[ok], n[ok], ransacReprojThreshold=1.5)
            if D is not None and .7 < np.linalg.det(D[:, :2]) < 1.4: M = a33(D) @ M
            c = 0
            try:
                c, K = cv2.findTransformECC(R, f.astype(np.float32), (M @ np.linalg.inv(L0))[:2].astype(np.float32), cv2.MOTION_AFFINE, (3, 80, 1e-5), None, 5); N = a33(K) @ L0
                if c > .75 and np.hypot(*((N - M) @ np.r_[q.mean(0), 1])[:2]) < 12: M = N
            except cv2.error: pass
            out[t] = (M.copy(), c); ant = f; pts = cv2.transform(P0, M[:2]).astype(np.float32)
    return out

def pega(f, q):
    """Tela del mismo color del parche, y encima el logo con la luz de la escena."""
    q = q.astype(np.float32); x0, y0 = np.maximum(q.min(0).astype(int) - 12, 0); x1, y1 = np.minimum(q.max(0).astype(int) + 12, (W, H)); w, h = int(x1 - x0), int(y1 - y0)
    if w < 10 or h < 10: return
    u = 4; v = f[y0:y1, x0:x1].astype(np.float32) / 255; s = np.float32((q - (x0, y0)) * u); m = np.zeros((h * u, w * u), np.float32); cv2.fillConvexPoly(m, (crece(s, .9)).astype(np.int32), 1)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 2.5), (w, h), interpolation=cv2.INTER_AREA)[..., None]; d = v[(m[..., 0] > .9)]
    if len(d) < 20: return
    l = d.sum(1); tela = np.median(d[l > np.percentile(l, 72)], axis=0)                                     # lo claro del parche es la tela
    HL, WL = L.shape[:2]; cx, cy = .07 * WL, .16 * HL; src = np.float32([[-cx, -cy], [WL + cx, -cy], [WL + cx, HL + cy], [-cx, HL + cy]]); X = cv2.getPerspectiveTransform(src, s)
    e = WL / max(np.hypot(*(s[1] - s[0])), 1); B = np.dstack([L[..., :3] * L[..., 3:], L[..., 3]]); B = cv2.GaussianBlur(B, (0, 0), max(e * .45, .3)); O = cv2.resize(cv2.warpPerspective(B, X, (w * u, h * u), flags=cv2.INTER_LINEAR), (w, h), interpolation=cv2.INTER_AREA)
    al = np.clip(O[..., 3:] * 1.25, 0, 1); r = tela * (1 - al) + O[..., :3] * 1.25 * (tela.mean() * .55 + .42) * (tela / tela.mean()) ** .5
    f[y0:y1, x0:x1] = (np.clip(v * (1 - m) + r * m, 0, 1) * 255 + .5).astype(np.uint8)

if __name__ == '__main__':
    E, S, *N = sys.argv[1:]; hoja = N.pop() if N[-1].endswith('.jpg') else None; H0 = []
    for n in N:
        V = lee(f'{E}/{n}.mp4')
        for k, a, b, q in Q[n]:
            q = np.array(q, np.float64); T = sigue(V, k, a, b, q); cs = [c for _, c in T.values()]; print(n, k, 'coincidencia mín', round(min(cs), 2), 'mediana', round(float(np.median(cs)), 2)); ks = sorted(T)
            Ms = np.array([T[t][0] for t in ks]); p = np.pad(Ms, ((1, 1), (0, 0), (0, 0)), 'edge'); Ms = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4; fila = []
            for t, M in zip(ks, Ms):
                qq = (M @ np.c_[q, np.ones(4)].T)[:2].T; pega(V[t], qq)
                if t in np.linspace(ks[0], ks[-1], 8).astype(int):
                    c = qq.mean(0).astype(int); r = V[t][max(c[1] - 75, 0):c[1] + 75, max(c[0] - 100, 0):c[0] + 100]; r = cv2.resize(cv2.copyMakeBorder(r, 0, 150 - r.shape[0], 0, 200 - r.shape[1], 0), (300, 225), interpolation=cv2.INTER_CUBIC); cv2.putText(r, f'{n} {t}', (5, 218), 0, .5, (0, 0, 255), 1); fila.append(r)
            H0.append(np.hstack((fila + [fila[0] * 0] * 8)[:8]))
        p = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-c:v', 'libx264', '-crf', '8', '-preset', 'fast', f'{S}/{n}.mp4'], stdin=sp.PIPE)
        for f in V: p.stdin.write(f.tobytes())
        p.stdin.close(); p.wait()
    if hoja: cv2.imwrite(hoja, np.vstack(H0))
