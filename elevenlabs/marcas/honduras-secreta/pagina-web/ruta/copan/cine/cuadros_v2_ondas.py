#!/usr/bin/env python3
"""Cuadros a medio color de la versión 2, hechos con los cuadros generados. Uso: cuadros_v2_ondas.py carpeta_v2"""
import sys, os
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../cine'))
from onda import gris, suave
N = sys.argv[1]; W, H = 1080, 1920
def lee(n): return cv2.resize(cv2.imread(f'{N}/{n}.jpg'), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def pon(n, f): cv2.imwrite(f'{N}/{n}.jpg', (np.clip(f, 0, 1) * 255).astype(np.uint8), [1, 90])
def recorta(f, x, y, z): w, h = int(W / z), int(H / z); a, b = int(x * W), int(y * H); return cv2.resize(f[b:b + h, a:a + w], (W, H), interpolation=cv2.INTER_LANCZOS4)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); X /= W; Y /= H
R = cv2.resize(cv2.GaussianBlur(np.random.default_rng(3).normal(size=(H // 8, W // 8)).astype(np.float32), (0, 0), 6), (W, H)); R /= R.std()
elip = lambda cx, cy, rx, ry, b=.12: 1 - suave(1 - b, 1 + b, np.hypot((X - cx) / rx, (Y - cy) / ry))
def une(a, b, d, k=.12):
    """a donde d < 0, b donde d > 0, con una orilla de luz."""
    m = suave(-.02, .02, d)[..., None]; return a * (1 - m) + b * m + np.exp(-(d / .012) ** 2)[..., None] * k * np.array([.35, .75, 1], np.float32)
g = lee('k2'); c = lee('k1'); m = elip(.49, .437, .085, .058, .25)[..., None]; c = c * (1 - m) + g * m        # la cara es la de k2: ya no tararea
pon('k_medio', recorta(une(g, c, X - .135 + R * .008), 0, .335, 1.6))       # se calla: las flores a la mitad
f = lee('kn'); r = np.hypot((X - .47) * W / H, Y - .70) + R * .006                           # el jade canta: el color vuelve alrededor
gente = np.maximum.reduce([elip(.49, .52, .24, .19), elip(.83, .60, .17, .12), elip(.84, .87, .2, .16), elip(.10, .42, .1, .07)])
m = np.maximum(1 - suave(.165, .195, r), gente)[..., None]; pon('k_voz', gris(f) * .92 * (1 - m) + f * m)
f = lee('gm'); pon('g_medio', une(f, gris(f), X - .52 + (Y - .5) * .25 + R * .008))          # las guacamayas recuperan el color
f = lee('o2'); m = (1 - suave(.385, .41, Y)) * (1 - suave(.27, .33, Y) * np.maximum(1 - suave(.36, .40, X), suave(.68, .72, X)))   # sobre las montañas ya no hay color
m *= 1 - elip(.52, .334, .035, .022, .5); m = m[..., None]; pon('o2_gris', f * (1 - m) + gris(f) * .86 * m)
