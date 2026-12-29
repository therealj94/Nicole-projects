#!/usr/bin/env python3
"""Vuelve a poner el logo verdadero (el del cuadro fijo) donde el video lo deformó, siguiendo la gorra o la camiseta cuadro por cuadro.
uso: python3 logo.py TOMAS SALIDA toma [toma ...]      También apaga el brillo inventado del chaleco en r5."""
import os, subprocess as sp, sys
import numpy as np, cv2
A = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 720, 1280, 24
cv2.setNumThreads(2)
Q = {  # esquinas del parche en el cuadro fijo, a 720x1280: arriba izq, arriba der, abajo der, abajo izq
 'p1': [(346, 606.5), (374, 606.5), (374, 621.5), (346, 621.5)],
 'r1': [(181, 741), (207, 737), (215, 751), (185, 756)],
 'r2': [(207, 811), (243, 812.5), (252, 832), (210, 832)],
 'r3': [(253, 318), (293, 323), (297, 343), (254, 339)],
 'r5': [(497, 565), (549, 570), (544, 592), (492, 586)],
 'g1': [(241.7, 653.7), (313.7, 685.1), (298.7, 719.3), (227.4, 687.9)],
 'n4': [(457, 270), (485, 270), (483, 284), (455, 285)],
 'n5': [(557, 652.2), (607, 655.5), (608.8, 682), (558.7, 677.4)]}
MANO = {'n5'}                                      # tomas donde una mano pasa por delante del parche

def lee(f):
    b = sp.check_output(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'])
    return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)
def crece(q, k): c = q.mean(0); return (q - c) * k + c
def pol(q, sh=(H, W), s=1): m = np.zeros(sh, np.uint8); cv2.fillConvexPoly(m, np.round(q * s).astype(np.int32), 255); return m
def a33(m): return np.vstack([m, [0, 0, 1]])
def g(f): return cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), .8)

def sigue(V, q):
    """Afín del cuadro 0 a cada cuadro: flujo de un cuadro al siguiente y corrección contra el cuadro 0 para no acumular error."""
    g0 = g(V[0]); m0 = pol(crece(q, 1.9)); P = cv2.goodFeaturesToTrack(g0, 80, .004, 2, mask=m0); M = np.eye(3); out = [M[:2]]; cs = [1.]
    ant = g0; pts = P.copy(); src = P.copy(); x0, y0 = (crece(q, 1.45).min(0) - 2).astype(int); x1, y1 = (crece(q, 1.45).max(0) + 2).astype(int)
    T = g0[y0:y1, x0:x1].astype(np.float32)
    for f in V[1:]:
        a = g(f); n, st, _ = cv2.calcOpticalFlowPyrLK(ant, a, pts, None, winSize=(17, 17), maxLevel=3); b, s2, _ = cv2.calcOpticalFlowPyrLK(a, ant, n, None, winSize=(17, 17), maxLevel=3)
        ok = (st.ravel() == 1) & (s2.ravel() == 1) & (np.abs(b - pts).max((1, 2)) < .7); D = None
        if ok.sum() >= 5: D, _ = cv2.estimateAffinePartial2D(pts[ok], n[ok], ransacReprojThreshold=1.2)
        if D is not None: M = a33(D) @ M
        c = 0; af = a.astype(np.float32); L0 = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]); Li = np.linalg.inv(L0)
        cx, cy = (M @ np.r_[q.mean(0), 1])[:2]; w, h = x1 - x0, y1 - y0; R = 45      # segundo arranque: buscar el parche alrededor
        X0, Y0 = int(max(cx - w / 2 - R, 0)), int(max(cy - h / 2 - R, 0)); zona = af[Y0:Y0 + h + 2 * R, X0:X0 + w + 2 * R]; ini = [M @ Li]
        if zona.shape[0] > h and zona.shape[1] > w:
            for e in (.9, 1., 1.12):
                T2 = cv2.resize(T, None, fx=e, fy=e); r = cv2.matchTemplate(zona, T2, cv2.TM_CCOEFF_NORMED); _, _, _, lc = cv2.minMaxLoc(r); ini.append(np.array([[e, 0, X0 + lc[0]], [0, e, Y0 + lc[1]], [0, 0, 1.]]))
        for j, I0 in enumerate(ini):
            if j and c > .8: break
            try:                                   # ECC: del recorte del cuadro 0 al cuadro t
                c2, K = cv2.findTransformECC(T, af, I0[:2].astype(np.float32), cv2.MOTION_AFFINE, (3, 60, 1e-5), None, 5); N = a33(K) @ L0
                e2 = np.linalg.det(N[:2, :2]); d = np.hypot(*((N @ np.r_[q.mean(0), 1])[:2] - (cx, cy)))
                if c2 > max(c, .7) and .5 < e2 < 2.6 and d < R: M, c = N, c2
            except cv2.error: pass
        cs.append(c); out.append(M[:2].copy()); ant = a
        pts = cv2.transform(src, M[:2]).astype(np.float32)
    out = np.array(out); k = np.array([1, 2, 3, 2, 1.]); k /= k.sum(); pad = np.pad(out, ((2, 2), (0, 0), (0, 0)), 'edge')
    return sum(pad[i:i + len(out)] * k[i] for i in range(5)), cs

def sigue_borde(V, q):
    """Para un parche crema entero y visible (g1): sigue la silueta del parche, no el dibujo."""
    def sil(f, x0, y0, x1, y1):
        l = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2LAB).astype(np.int16); m = ((l[..., 0] > 105) & (l[..., 1] > 122) & (l[..., 2] < 150)).astype(np.uint8)
        return m
    c0 = q.mean(0); x0, y0 = (crece(q, 1.35).min(0)).astype(int); x1, y1 = (crece(q, 1.35).max(0)).astype(int)
    T = cv2.GaussianBlur(pol(q, (H, W))[y0:y1, x0:x1].astype(np.float32) / 255, (0, 0), 1.5); L0 = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]); M = np.eye(3); out = []; cs = []
    for f in V:
        p = (M @ np.c_[crece(q, 1.5), np.ones(4)].T)[:2].T; X0, Y0 = np.maximum(p.min(0).astype(int), 0); X1, Y1 = p.max(0).astype(int)
        m = sil(f, X0, Y0, X1, Y1); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
        n, l, st, ce = cv2.connectedComponentsWithStats(m); d = np.hypot(*(ce[1:] + (X0, Y0) - (M @ np.r_[c0, 1])[:2]).T); i = 1 + int(np.argmin(d - st[1:, 4] / 100))
        I = cv2.GaussianBlur((l == i).astype(np.float32), (0, 0), 1.5); K0 = np.array([[1, 0, -X0], [0, 1, -Y0], [0, 0, 1.]])
        try: c, K = cv2.findTransformECC(T, I, (K0 @ M @ np.linalg.inv(L0))[:2].astype(np.float32), cv2.MOTION_AFFINE, (3, 80, 1e-6), None, 5); M = np.linalg.inv(K0) @ a33(K) @ L0
        except cv2.error: c = 0
        cs.append(c); out.append(M[:2].copy())
    I0 = np.linalg.inv(a33(out[0])); out = [(a33(o) @ I0)[:2] for o in out]        # la silueta es curva: se mide contra el cuadro 0
    out = np.array(out); k = np.array([1, 2, 3, 4, 3, 2, 1.]); k /= k.sum(); pad = np.pad(out, ((3, 3), (0, 0), (0, 0)), 'edge')
    return sum(pad[i:i + len(out)] * k[i] for i in range(7)), cs

def main():
    E, S = sys.argv[1:3]
    for n in sys.argv[3:]:
        V = lee(f'{E}/{n}.mp4'); q = np.array(Q[n], np.float64); fijo = cv2.imread(f'{A}/cuadros/{n}.jpg'); z = fijo.shape[1] / W
        Ms, cs = (sigue_borde if n == 'g1' else sigue)(V, q); print(n, len(V), 'coincidencia', round(min(cs), 2), round(float(np.median(cs)), 2), 'cuadros sin corregir', sum(c < .7 for c in cs), flush=True)
        qi = crece(q, 1.0 if n == 'g1' else .9); mf = cv2.GaussianBlur(pol(qi, fijo.shape[:2], z), (0, 0), 1.6 * z / 2)
        vis = np.convolve(np.pad(np.clip((np.array(cs) - .6) / .15, 0, 1), 3, 'edge'), np.ones(7) / 7, 'valid')   # si no se reconoce el parche, no se pega nada
        esc = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf',
                        'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '6', '-preset', 'fast', f'{S}/{n}.mp4'], stdin=sp.PIPE)
        A0 = np.array([[1 / z, 0, 0], [0, 1 / z, 0], [0, 0, 1.]]); chal = None
        for t, f in enumerate(V):
            u = 3; X = np.diag([u, u, 1.]) @ a33(Ms[t]) @ A0; p = (a33(Ms[t]) @ np.c_[q, np.ones(4)].T)[:2].T
            x0, y0 = np.maximum(p.min(0).astype(int) - 14, 0); x1, y1 = np.minimum(p.max(0).astype(int) + 14, (W, H)); w, h = x1 - x0, y1 - y0
            o = f.astype(np.float32)
            if w > 8 and h > 8:
                X = np.array([[1, 0, -x0 * u], [0, 1, -y0 * u], [0, 0, 1.]]) @ X      # se deforma a triple tamaño y luego se reduce: letras limpias
                r = lambda im: cv2.resize(cv2.warpPerspective(im, X, (int(w * u), int(h * u)), flags=cv2.INTER_AREA), (int(w), int(h)), interpolation=cv2.INTER_AREA).astype(np.float32)
                C, m = r(fijo), r(mf) / 255 * vis[t]; v = o[y0:y1, x0:x1]
                m = np.maximum(m, 0); nm = np.maximum(cv2.GaussianBlur(m, (0, 0), 7), 1e-3)[..., None]
                bl = lambda i: cv2.GaussianBlur(i * m[..., None], (0, 0), 7) / nm
                k = np.clip((bl(v) + 4) / (bl(C) + 4), .3, 1.6)
                if n in MANO:                                                       # la piel es oscura y anaranjada; el parche, claro y crema
                    s = cv2.GaussianBlur(v, (0, 0), 1.6); piel = ((s[..., 2] - s[..., 0]) > 62) & (s.mean(2) < 165)
                    piel = cv2.morphologyEx(piel.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); piel = cv2.dilate(piel, np.ones((5, 5), np.uint8))
                    m = m * (1 - cv2.GaussianBlur(piel.astype(np.float32), (0, 0), 1)); k = np.clip(np.median(k[m > .6], axis=0) if (m > .6).any() else 1, .5, 1.3)
                o[y0:y1, x0:x1] = v * (1 - m[..., None]) + np.clip(C * k, 0, 255) * m[..., None]
            if n == 'r5':                                                           # el bordado del chaleco se encendía como lámpara: se queda en tela
                bx = (370, 965, 520, 1105); a, b, c, d = bx; v = o[b:d, a:c]
                hsv = cv2.cvtColor(v.astype(np.uint8), cv2.COLOR_BGR2HSV); viva = ((hsv[..., 2] > 125) & ((hsv[..., 1] > 90) | (hsv[..., 2] > 170))).astype(np.uint8)
                if chal is None or t < 24: chal = v.copy()
                else:
                    M2 = np.eye(2, 3, dtype=np.float32)
                    try: _, M2 = cv2.findTransformECC(cv2.cvtColor(chal, cv2.COLOR_BGR2GRAY), cv2.cvtColor(v, cv2.COLOR_BGR2GRAY), M2, cv2.MOTION_TRANSLATION, (3, 40, 1e-4), None, 5)
                    except cv2.error: pass
                    base = cv2.warpAffine(chal, M2, (c - a, d - b), borderMode=cv2.BORDER_REPLICATE)
                    z2 = np.zeros((d - b, c - a), np.float32); cv2.ellipse(z2, (int(441 - a), int(1036 - b)), (46, 46), 0, 0, 360, 1, -1); z2 = cv2.GaussianBlur(z2, (0, 0), 5)[..., None]
                    o[b:d, a:c] = v * (1 - z2) + base * z2
            esc.stdin.write((np.clip(o, 0, 255) + .5).astype(np.uint8).tobytes())
        esc.stdin.close(); esc.wait()
if __name__ == '__main__': main()
