"""Empalmes por movimiento entre dos tomas ya cortadas: barrido de cámara ('x+','x-','y+','y-') o agua que tapa el lente ('agua').
y- = la cámara sube; y+ = la cámara baja; x+ = la cámara va a la derecha. No mezcla ni inventa contenido: solo mueve y moja los cuadros del borde."""
import os, cv2, numpy as np
H, W = 1920, 1080
def barrido(f, p, vel, eje, s):
    """p: desplazamiento (0..1 del cuadro), vel: largo del desenfoque en la misma dirección."""
    n = W if eje == 'x' else H; d = int(round(p * n * s)); k = max(1, int(abs(vel) * n)) | 1
    g = np.concatenate([f, f[:, ::-1]], 1) if eje == 'x' else np.concatenate([f, f[::-1]], 0)
    g = np.roll(g, -d, 1 if eje == 'x' else 0)
    m = np.concatenate([g, g], 1 if eje == 'x' else 0)[:, :3 * W] if eje == 'x' else np.concatenate([g, g], 0)
    m = cv2.blur(m, (k, 1) if eje == 'x' else (1, k), borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)
    return m[:, W * 2:W * 3] if eje == 'x' and m.shape[1] >= 3 * W else (m[:H, :] if eje == 'x' else m[H * 2:H * 3])
_c = {}
def _prep():
    r = np.random.default_rng(7); f = lambda cx, cy: cv2.resize(r.random((cy, cx)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    t = cv2.imread(os.path.dirname(os.path.abspath(__file__)) + '/cuadros/agua.jpg'); t = cv2.resize(t, (int(t.shape[1] * 1.9), int(t.shape[0] * 1.9)), interpolation=cv2.INTER_CUBIC)[:, 400:400 + W]
    t = t[:t.shape[0] * 3 // 4]; t = np.maximum(t, cv2.GaussianBlur(t, (0, 0), 60) - 14) if t.dtype != np.uint8 else np.maximum(t, cv2.subtract(cv2.GaussianBlur(t, (0, 0), 60), 14))
    n = t.shape[0]; t = np.concatenate([t if i % 2 == 0 else t[::-1] for i in range(2 * H // n + 2)], 0)[:2 * H]          # espuma real del rápido (toma r3)
    _c.update(a=f(5, 6), b=f(13, 20), c=f(48, 80), t=t)
def agua(f, q, t, entra):
    """q: hasta dónde sube la espuma (0..1). Entra desde abajo y cae hacia abajo; el borde se rompe en gotas y refracta lo de atrás."""
    if not _c: _prep()
    if q <= 0: return f
    z = 1 + (.25 if entra else .10) * q; M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H * .7]]); g = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    Y = np.linspace(0, 1, H, dtype=np.float32)[:, None]; h = .55 * _c['a'] + .27 * _c['b'] + .18 * _c['c']; e = Y - (1.32 - 1.75 * q) + (h - .5) * 1.1
    borde = np.clip(1 - np.abs(e) * 7, 0, 1); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=5) * 260; gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=5) * 260
    X2, Y2 = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); g = cv2.remap(g, X2 + np.clip(gx, -34, 34) * borde, Y2 + np.clip(gy, -34, 34) * borde, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    y = int(max(0, 700 - t * 1500)); T = cv2.blur(_c['t'][y:y + H], (1, 41)).astype(np.float32)
    lum = T.mean(2) / 255; k = np.clip(e * 4.5 + .5 + (lum - .75) * 2.2, 0, 1) * np.clip(.80 + q * .25, 0, 1); k = cv2.GaussianBlur(cv2.blur(k, (1, 75)), (0, 0), 5)[..., None]
    return np.clip(g * (1 - k) + T * .97 * k, 0, 255).astype(np.uint8)
def unir(A, B, tipo):
    """A y B: listas de cuadros BGR (los últimos de una toma, los primeros de la otra). Cambia los que tocan el corte."""
    A, B = list(A), list(B)
    if tipo == 'agua':
        n = min(7, len(A)); m = min(9, len(B))
        for i in range(n): u = (i + 1) / n; A[len(A) - n + i] = agua(A[len(A) - n + i], .9 * u ** 1.5, i / 30, True)
        for i in range(m): u = 1 - i / m; B[i] = agua(B[i], .9 * u, (n + i) / 30, False)
        return A, B
    eje, s = tipo[0], 1 if tipo[1] == '+' else -1; n = min(5, max(1, len(A) // 5)); m = min(6, max(1, len(B) // 5))
    pa = [((i + 1) / n) ** 2.4 * .8 for i in range(n)]; pb = [-(1 - i / m) ** 2.4 * .8 for i in range(m)]
    va = np.diff([0] + pa); vb = np.diff(pb + [0])
    for i in range(n): j = len(A) - n + i; A[j] = barrido(A[j], pa[i], va[i] * .7, eje, s)
    for i in range(m): B[i] = barrido(B[i], pb[i], vb[i] * .7, eje, s)
    return A, B
