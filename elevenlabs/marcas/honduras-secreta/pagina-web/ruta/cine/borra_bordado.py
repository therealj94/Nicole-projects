#!/usr/bin/env python3
"""Borra el bordado de colores que el modelo inventa en el chaleco de Don Guazalo (letras deformadas).
Uso: borra_bordado.py entrada.mp4 salida.mp4 claves.json
claves: [[t, cx, cy, medio_ancho, medio_alto, tono_min_verde, (entera)], ...] en 1080x1920; se interpola entre claves; entera=1 rellena la caja completa.
Dentro de la caja, lo que no es tela oliva, piel ni pelo se rellena con la tela de alrededor."""
import json, subprocess as sp, sys
import numpy as np, cv2
ent, sal, cl = sys.argv[1:4]; K = np.array(json.load(open(cl)), float); W, H = 1080, 1920
L = sp.Popen(['ffmpeg', '-v', 'error', '-i', ent, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
O = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv',
              '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', sal], stdin=sp.PIPE)
n = 0; G = np.random.default_rng(1).normal(0, 3, (400, 500))[..., None]
while True:
    b = L.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); t = n / 24; n += 1
    if K[0, 0] <= t <= K[-1, 0]:
        cx, cy, a, d, hv = (np.interp(t, K[:, 0], K[:, i]) for i in range(1, 6)); m = 20
        X0, X1, Y0, Y1 = (int(v) for v in (cx - a - m, cx + a + m, cy - d - m, cy + d + m)); R = f[Y0:Y1, X0:X1]
        hsv = cv2.cvtColor(R, cv2.COLOR_BGR2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        k = ((h > hv) & (h < 178) & (s > 58)) | ((h < 22) & (s > 128) & (v > 30)) | ((h >= 22) & (h < 30) & (s > 165) & (v > 95))
        q = np.zeros(k.shape, bool); q[m:-m, m:-m] = True; k = cv2.morphologyEx((k & q).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        k = cv2.dilate(cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8)), np.ones((15, 15), np.uint8))
        if K.shape[1] > 6 and np.interp(t, K[:, 0], K[:, 6]) > .5: k = q.astype(np.uint8)
        rel = cv2.inpaint(R, k, 7, cv2.INPAINT_TELEA); al = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.8)[..., None]
        f[Y0:Y1, X0:X1] = np.clip(R * (1 - al) + (rel + G[:R.shape[0], :R.shape[1]]) * al, 0, 255).astype(np.uint8)
    O.stdin.write(f.tobytes())
O.stdin.close(); O.wait()
