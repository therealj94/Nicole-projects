#!/usr/bin/env python3
"""Pega el logo oficial del cuadro aprobado sobre una toma hablada que lo escribió mal, siguiendo el parche cuadro por cuadro.
uso: logo_toma.py CUADRO.jpg TOMA.mp4 SALIDA.mp4 x,y x,y x,y x,y   (esquinas del parche en el cuadro, a 1080x1920: arriba izq, arriba der, abajo der, abajo izq)"""
import subprocess as sp, sys
import numpy as np, cv2
W, H = 1080, 1920; C, T, O = sys.argv[1:4]; Q = np.float32([list(map(float, p.split(','))) for p in sys.argv[4:8]])
V = np.frombuffer(sp.check_output(['ffmpeg', '-v', 'error', '-i', T, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']), np.uint8).reshape(-1, H, W, 3)
S = cv2.resize(cv2.imread(C), (W, H), interpolation=cv2.INTER_AREA); g = lambda f: cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1.2)
c = Q.mean(0); cre = lambda k: (Q - c) * k + c; x0, y0 = (cre(1.5).min(0)).astype(int); x1, y1 = (cre(1.5).max(0)).astype(int); w, h = x1 - x0, y1 - y0
def pol(q, a, b): m = np.zeros((b, a), np.uint8); cv2.fillConvexPoly(m, np.int32(np.round(q)), 255); return m
L = np.float32([[1, 0, x0], [0, 1, y0], [0, 0, 1]]); R = g(S)[y0:y1, x0:x1].astype(np.float32); m = pol(cre(1.42) - (x0, y0), w, h)   # borde del parche, costura y gorra: lo que no cambió de letra
alt = Q - (x0, y0); med = np.float32([alt[0] * .42 + alt[3] * .58, alt[1] * .42 + alt[2] * .58, alt[1] * .1 + alt[2] * .9, alt[0] * .1 + alt[3] * .9]); m[pol(med, w, h) > 0] = 0
sift = cv2.SIFT_create(contrastThreshold=.01); emp = cv2.BFMatcher(); GC = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
def ajusta(R, KR, DR, m, f, M):                     # varios arranques (el anterior, puntos que coinciden y giros chicos); gana el que más se parece
    c0 = np.float32([[[w / 2, h / 2]]]); ct = cv2.perspectiveTransform(c0, M)[0, 0]; X0, Y0 = np.maximum(ct - 260, 0).astype(int); K, D = sift.detectAndCompute(GC(f)[Y0:Y0 + 520, X0:X0 + 520], None); ini = [M]
    b = [p for p, q in emp.knnMatch(DR, D, k=2) if p.distance < .8 * q.distance]
    if len(b) > 4:
        N, _ = cv2.estimateAffinePartial2D(np.float32([KR[p.queryIdx].pt for p in b]), np.float32([K[p.trainIdx].pt for p in b]) + (X0, Y0), ransacReprojThreshold=3)
        if N is not None and .8 < np.linalg.det(N[:, :2]) < 1.25: ini.insert(0, np.float32(np.vstack([N, [0, 0, 1]])))
    for ang in (-5, 5): ini.append(np.float32(np.vstack([cv2.getRotationMatrix2D(tuple(map(float, ct)), ang, 1), [0, 0, 1]])) @ M)
    mejor = (0, M); F = g(f).astype(np.float32)
    for i, I in enumerate(ini):
        if i > 1 and mejor[0] > .97: break
        try: k, N = cv2.findTransformECC(R, F, np.float32(I[:2]), cv2.MOTION_AFFINE, (3, 200, 1e-6), cv2.warpPerspective(m, np.float32(I), (W, H), flags=cv2.INTER_NEAREST), 3)
        except cv2.error: continue
        if k > mejor[0]: mejor = (k, np.float32(np.vstack([N, [0, 0, 1]])))
    return mejor
k0, M0 = ajusta(R, *sift.detectAndCompute(GC(S)[y0:y1, x0:x1], m), m, V[0], L.copy())                                                 # del cuadro aprobado al primero de la toma
m1 = pol(cre(1.12) - (x0, y0), w, h); g0 = cv2.warpPerspective(V[0], np.linalg.inv(M0), (w, h)); K0, D0 = sift.detectAndCompute(GC(g0), m1); R0 = g(g0).astype(np.float32); M = M0.copy(); Ms = []; cs = []
for f in V: k, M = ajusta(R0, K0, D0, m1, f, M); cs.append(k); Ms.append(M.copy())                                                  # del primero a cada uno: mismas letras, se sigue mejor
print('primer cuadro', round(k0, 3))
P = np.array([cv2.perspectiveTransform((Q - (x0, y0)).reshape(-1, 1, 2), X)[:, 0] for X in Ms]); k = np.array([1, 2, 1.]) / 4; pad = np.pad(P, ((1, 1), (0, 0), (0, 0)), 'edge'); P = sum(pad[i:i + len(P)] * k[i] for i in range(3))
q0 = Q - (x0, y0); A = cv2.GaussianBlur(pol((q0 - q0.mean(0)) * .93 + q0.mean(0), w, h), (0, 0), 2).astype(np.float32) / 255; rec = S[y0:y1, x0:x1].astype(np.float32)
e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', T, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '10', '-pix_fmt', 'yuv420p', '-c:a', 'copy', O], stdin=sp.PIPE)
for f, p in zip(V, P):
    X = cv2.getPerspectiveTransform(np.float32(q0), np.float32(p)); a = cv2.warpPerspective(A, X, (W, H), flags=cv2.INTER_LINEAR)[..., None]; r = cv2.warpPerspective(rec, X, (W, H), flags=cv2.INTER_AREA)
    b = a[..., 0] > .5; tela = lambda z: np.percentile(z[b], 85, axis=0); nit = cv2.Laplacian(g(f), cv2.CV_32F)[b].std() / max(cv2.Laplacian(cv2.cvtColor(cv2.GaussianBlur(np.uint8(r), (0, 0), 1.2), cv2.COLOR_BGR2GRAY), cv2.CV_32F)[b].std(), 1e-3)
    if nit < .8: r = cv2.GaussianBlur(r, (0, 0), 1.6 * (1 - nit) + .4)                 # si la gorra va movida, el logo también
    r = np.clip(r * (tela(f.astype(np.float32)) / np.maximum(tela(r), 1)), 0, 255); e.stdin.write(np.uint8(f * (1 - a) + r * a).tobytes())
e.stdin.close(); e.wait(); print('por cuadro', ' '.join(f'{x:.2f}' for x in cs[::6])); print('parecido mínimo', round(min(cs), 3), 'en el cuadro', int(np.argmin(cs)))
