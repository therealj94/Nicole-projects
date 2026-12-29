#!/usr/bin/env python3
"""Repone el logo oficial en los parches de las tomas: Seedance revuelve las letras al mover la tela.
Sigue cada parche cuadro a cuadro desde uno marcado a mano, limpia la tinta y vuelve a imprimir el logo con la luz original.
uso: python3 logos.py ENTRADA_DIR SALIDA_DIR [toma ...]"""
import cv2, json, os, subprocess as sp, sys
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); HS = os.path.abspath(A + '/../../../..') + '/'
L = cv2.imread(HS + 'logo_honduras_secreta_oficial.png', -1)[7:511, 8:1224].astype(np.float32) / 255
PW = 240; cv2.setNumThreads(2)
def lee(f):
    c = cv2.VideoCapture(f); o = []
    while True:
        ok, x = c.read()
        if not ok: return o
        o.append(x)
def sigue(F, k, q, paso, umbral, PH, rig=0):
    """homografía parche->cuadro; flujo óptico entre cuadros y ajuste ECC contra la plantilla"""
    P = np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]); H = cv2.getPerspectiveTransform(P, np.float32(q)); g = lambda i: cv2.cvtColor(F[i], cv2.COLOR_BGR2GRAY)
    rec = lambda i, M: cv2.warpPerspective(g(i), M, (PW, PH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    ref = rec(k, H); o = {k: (H, 1.)}; gx, gy = np.meshgrid(np.linspace(-14, PW + 14, 22), np.linspace(-10, PH + 10, 14)); pt = np.float32(np.stack([gx.ravel(), gy.ravel()], 1))[:, None]
    i = k; malo = 0
    while 0 <= i + paso < len(F):
        a = cv2.perspectiveTransform(pt, H); w = float(np.linalg.norm(H @ [PW, PH / 2, 1] / (H @ [PW, PH / 2, 1])[2] - H @ [0, PH / 2, 1] / (H @ [0, PH / 2, 1])[2])); v = (int(max(11, w / 5)) | 1,) * 2
        b, s, _ = cv2.calcOpticalFlowPyrLK(g(i), g(i + paso), a, None, winSize=v, maxLevel=3); c, s2, _ = cv2.calcOpticalFlowPyrLK(g(i + paso), g(i), b, None, winSize=v, maxLevel=3)
        ok = (s & s2).ravel().astype(bool) & (np.linalg.norm(a - c, axis=2).ravel() < 1.)
        if ok.sum() < 25: break
        if rig:                                                    # tela blanda: solo traslada, gira y escala; no se deforma
            M, _ = cv2.estimateAffinePartial2D(a[ok], b[ok], ransacReprojThreshold=1.2)
            if M is None: break
            M = np.vstack([M, [0, 0, 1]]) @ H
        else: M, _ = cv2.findHomography(pt[ok], b[ok], cv2.RANSAC, 1.2)
        if M is None: break
        cc = 0
        try:
            W = np.eye(3, dtype=np.float32)[:2 if rig else 3]; r = cv2.GaussianBlur(rec(i + paso, M), (0, 0), 1.5)
            cc, W = cv2.findTransformECC(cv2.GaussianBlur(ref, (0, 0), 1.5), r, W, cv2.MOTION_TRANSLATION if rig else cv2.MOTION_HOMOGRAPHY, (3, 40, 1e-4), None, 1)
            if cc > .6: M = M @ (np.vstack([W, [0, 0, 1]]) if rig else W)
        except cv2.error: pass
        H = M / M[2, 2]; i += paso; malo = malo + 1 if cc < umbral else 0; o[i] = (H, cc)
        if malo > 5 or w < 14:
            for j in range(malo): o.pop(i - j * paso, None)
            break
        if cc > .8: ref = np.uint8(.9 * ref + .1 * rec(i, H))
    return o
def pinta(f, H, PH, tela, alfa, piel, b):
    P = cv2.warpPerspective(f, H, (PW, PH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP).astype(np.float32); l = cv2.cvtColor(np.uint8(P), cv2.COLOR_BGR2LAB).astype(np.float32)
    med = np.median(l.reshape(-1, 3)[l[..., 0].ravel() >= np.percentile(l[..., 0], 45)], 0); ink = ((np.abs(l - med)[..., 1:].max(2) > 6) | (med[0] - l[..., 0] > 14)).astype(np.uint8); ink = cv2.dilate(ink, np.ones((5, 5)))
    w = 1. - ink; s = PW / 11; den = cv2.GaussianBlur(w, (0, 0), s) + .03; mp = np.median(P[ink == 0], 0) if (ink == 0).any() else P.mean((0, 1)); base = (cv2.GaussianBlur(P * w[..., None], (0, 0), s) + .03 * mp) / den[..., None]                # tela sin tinta, con su sombra
    m = 0. if tela else .1; lw = int(PW * (1 - 2 * m)); lh = int(lw * 504 / 1216)
    if lh > PH * .84 and not tela: lh = int(PH * .84); lw = int(lh * 1216 / 504)
    x, y = (PW - lw) // 2, max((PH - lh) // 2, 0); lo = cv2.resize(L, (lw, lh), interpolation=cv2.INTER_AREA)[:PH - y]; al = lo[..., 3:]; luz = base[y:y + lh, x:x + lw] / 235.
    N = base.copy(); N[y:y + lh, x:x + lw] = N[y:y + lh, x:x + lw] * (1 - al) + lo[..., :3] * 255 * np.clip(luz, .25, 1.05) * al
    b = 3 if tela else b; K = np.zeros((PH, PW), np.float32); K[b:PH - b, b:PW - b] = 1; K = cv2.GaussianBlur(K, (0, 0), 2.5)
    if piel:
        h = cv2.cvtColor(np.uint8(cv2.GaussianBlur(P, (0, 0), 2)), cv2.COLOR_BGR2HSV); z = ((h[..., 1] > 95) & (h[..., 2] < (215 if piel == 1 else piel)) & ((h[..., 0] < 16) | (h[..., 0] > 172))).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(z); z = np.isin(lab, [j for j in range(1, n) if st[j, 4] > PW * PH * .06]).astype(np.uint8); K *= 1 - cv2.GaussianBlur(cv2.dilate(z, np.ones((9, 9))).astype(np.float32), (0, 0), 2)
    # se pinta a 3x y se reduce, para que las letras queden limpias
    e = 3; q = cv2.perspectiveTransform(np.float32([[[0, 0], [PW, 0], [PW, PH], [0, PH]]]), H)[0]; x0, y0 = np.maximum(np.floor(q.min(0)) - 2, 0).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int) + 2; x1, y1 = min(x1, f.shape[1]), min(y1, f.shape[0])
    if x1 - x0 < 6 or y1 - y0 < 6: return f
    T = np.diag([e, e, 1.]) @ np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ H; R = np.dstack([N * K[..., None], K]); R = cv2.warpPerspective(R, T, ((x1 - x0) * e, (y1 - y0) * e), flags=cv2.INTER_LINEAR); R = cv2.resize(R, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA) * alfa
    f = f.copy(); f[y0:y1, x0:x1] = np.clip(f[y0:y1, x0:x1] * (1 - R[..., 3:]) + R[..., :3], 0, 255); return f
def toma(n):
    F = lee(f'{sys.argv[1]}/{n}.mp4'); out = [x for x in F]
    for t in J[n]:
        q = np.float32(t['q']); PH = int(PW * (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])))
        o = {**sigue(F, t['k'], q, -1, t.get('u', .7), PH, t.get('rig')), **sigue(F, t['k'], q, 1, t.get('u', .7), PH, t.get('rig'))}
        ks = [k for k in sorted(o) if t.get('de', 0) <= k <= t.get('a', 9999)]; P = np.float32([[[0, 0], [PW, 0], [PW, PH], [0, PH]]]); Q = np.array([cv2.perspectiveTransform(P, o[k][0])[0] for k in ks])
        Z = np.array([sum(Q[min(max(j + d, 0), len(Q) - 1)] * w for d, w in zip(range(-2, 3), (.06, .24, .4, .24, .06))) for j in range(len(Q))])
        for j, k in enumerate(ks):
            al = min(1, (j + 1) / 5 if ks[0] > 0 else 1, (len(ks) - j) / 5 if ks[-1] < len(F) - 1 else 1)
            out[k] = pinta(out[k], cv2.getPerspectiveTransform(P[0], np.float32(Z[j])), PH, t.get('tela'), al, t.get('piel'), t.get('b', 13))
        print(n, t.get('n', ''), 'cuadros', ks[0], '-', ks[-1], 'de', len(F), 'ajuste mínimo', round(min(o[k][1] for k in ks), 2), flush=True)
    h, w = F[0].shape[:2]; p = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', f'{sys.argv[2]}/{n}.mp4'], stdin=sp.PIPE)
    for x in out: p.stdin.write(x.tobytes())
    p.stdin.close(); p.wait()
J = json.load(open(A + '/logos.json'))
if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    for n in sys.argv[3:] or J: toma(n)
