# Sobrepone la goleta (alfa por diferencia alineada) en la toma 0:09, con seguimiento de cámara
import cv2, numpy as np, sys
SEG, OUT = sys.argv[1], sys.argv[2]
X0, Y0 = 700, 420
a = np.load('alpha.npy'); spr = cv2.GaussianBlur(cv2.imread('edw.png').astype(np.float32), (0, 0), 0.9)
n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.3).astype(np.uint8))
k = np.argmax(st[1:, 4]) + 1; a = a * cv2.dilate((lab == k).astype(np.float32), np.ones((5, 5)))
ys = np.arange(a.shape[0])[:, None]; a = a * np.clip((252 - ys) / 20.0, 0, 1)      # agua bajo el casco se funde
a = cv2.GaussianBlur(a, (0, 0), 0.7)[..., None]
f0 = cv2.imread('f0.png'); g0 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY)
rm = np.zeros_like(g0); rm[300:720, :] = 255; rm[420:700, 760:1000] = 0
p0 = cv2.goodFeaturesToTrack(g0, 300, 0.01, 7, mask=rm)
cap = cv2.VideoCapture(SEG); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4)); N = int(cap.get(7))
vw = cv2.VideoWriter(OUT, cv2.VideoWriter_fourcc(*'mp4v'), fps, (W, H)); i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    p1, s, _ = cv2.calcOpticalFlowPyrLK(g0, g, p0, None, winSize=(21, 21), maxLevel=3)
    A, _ = cv2.estimateAffinePartial2D(p0[s[:, 0] == 1], p1[s[:, 0] == 1], method=cv2.RANSAC)
    t = i / max(N - 1, 1)
    dx = -24 * t; dy = 1.0 * np.sin(2 * np.pi * i / 44)
    M = A.copy(); M[:, 2] += A[:, :2] @ np.array([X0 + dx, Y0 + dy])
    w = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR)
    al = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    out = fr.astype(np.float32) * (1 - al) + w * al
    vw.write(np.clip(out, 0, 255).astype(np.uint8)); i += 1
vw.release(); print('frames', i)
