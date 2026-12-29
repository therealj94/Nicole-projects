#!/usr/bin/env python3
"""El muelle vacío: anima el cuadro fijo del lugar 10 (agua que ondula y acercamiento lento) sin gastar créditos.
uso: python3 muelle.py SALIDA.mp4 [segundos]"""
import os, subprocess as sp, sys
import numpy as np, cv2
A = os.path.dirname(os.path.abspath(__file__)); im = cv2.imread(A + '/../lugares/cuadros/l10.jpg'); W, H = 1080, 1920; N = int(float(sys.argv[2] if len(sys.argv) > 2 else 8) * 24)
im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
m = np.zeros((H, W), np.float32); m[int(.60 * H):] = 1; m[int(.5 * H):int(.70 * H), int(.34 * W):int(.65 * W)] = 0; m = cv2.GaussianBlur(m, (0, 0), 14)
k = m * np.clip((y / H - .55) / .35, 0, 1) ** .8
e = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '720x1280', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '8', '-preset', 'fast', sys.argv[1]], stdin=sp.PIPE)
for n in range(N):
    t = n / 24; z = 1 + .035 * n / N
    dx = k * (3.2 * np.sin(y / 9 - t * 2.1 + x / 160) + 1.8 * np.sin(y / 23 + t * 1.5 - x / 90)); dy = k * 1.6 * np.sin(x / 70 + y / 14 + t * 1.7)
    X = (x - W / 2) / z + W / 2; Y = (y - H * .55) / z + H * .55
    f = cv2.remap(im, X + cv2.remap(dx, X, Y, 1), Y + cv2.remap(dy, X, Y, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    e.stdin.write(cv2.resize(f, (720, 1280), interpolation=cv2.INTER_AREA).tobytes())
e.stdin.close(); sys.exit(e.wait())
