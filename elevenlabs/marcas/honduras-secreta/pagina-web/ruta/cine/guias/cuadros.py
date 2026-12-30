#!/usr/bin/env python3
"""Cuadros de los videos guía: pone el logo oficial en el parche del sombrero (la imagen generada deforma la letra chica) y arma la lámina.
uso: python3 cuadros.py CARPETA_CON_ORIGINALES     deja guia_*.jpg y lamina.jpg junto a este archivo.
Nodos de origen: inicio FvGyYuXiBdUu08Vxesp2, oak vRMzqvv0pu9PYFJ777El, copan vOvXo29bBlft43SvvLGc (flujo gTp0eagm71kCARoy9U9N); mosquitia WTQL1aYwOasdfvu6t3Bg (flujo CseMLodqVQMGerz94g8V)."""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; B = A + '/../../../borrador/'
L = cv2.imread(B + 'img/logo.png', -1).astype(np.float32) / 255; ys, xs = np.where(L[..., 3] > .1); L = L[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; L[..., :3] *= L[..., 3:]
print('logo', L.shape)
# esquinas donde va el logo (arriba izq, arriba der, abajo der, abajo izq)
Q = {'guia_inicio': [(479, 750), (748, 731), (762, 838), (496, 857)], 'guia_oak': [(652, 875), (867, 874), (867, 964), (652, 965)], 'guia_mosquitia': [(454, 886), (636, 870), (648, 945), (467, 961)]}
def pol(sh, q): m = np.zeros(sh[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.round(q))], 255); return m
T = [('guia_inicio', 'Inicio'), ('guia_oak', 'Oak Ridge'), ('guia_copan', 'Copán'), ('guia_mosquitia', 'La Mosquitia')]
for n, _ in T:
    I = cv2.imread(f'{D}/{n}.jpg')
    if n == 'guia_mosquitia':                      # sombra de un segundo parche detrás del bueno
        parche = pol(I.shape, [(431, 879), (640, 861), (671, 956), (447, 977)]); fan = pol(I.shape, [(425, 884), (440, 872), (470, 858), (510, 847), (560, 844), (605, 848), (650, 861), (640, 866), (431, 884)])
        J = cv2.inpaint(I, cv2.bitwise_or(cv2.dilate(fan, np.ones((5, 5))), parche), 6, cv2.INPAINT_TELEA); k = cv2.GaussianBlur(fan, (0, 0), 1.2)[..., None] / 255. * (parche[..., None] == 0)
        J = np.clip(J + np.random.default_rng(3).normal(0, 2.2, I.shape[:2])[..., None], 0, 255); I = (I * (1 - k) + J * k).astype(np.uint8)
    if n in Q:
        q = np.float32(Q[n]); c = q.mean(0); z = pol(I.shape, (q - c) * [1.04, 1.1] + c); h = cv2.cvtColor(I, cv2.COLOR_BGR2LAB).astype(float); base = np.median(h[z > 0], 0)
        m = ((np.abs(h - cv2.GaussianBlur(h, (0, 0), 25)).max(2) > 7) | (np.abs(h[..., 1:] - base[1:]).max(2) > 7) | (h[..., 0] < base[0] - 22)).astype(np.uint8) * 255 & z
        m = cv2.dilate(m, np.ones((7, 7))) & z; J = cv2.inpaint(I, m, 5, cv2.INPAINT_TELEA).astype(float); J = cv2.GaussianBlur(J, (0, 0), 2.5) + cv2.GaussianBlur(np.random.default_rng(1).normal(0, 7, I.shape[:2]), (0, 0), .8)[..., None]
        k = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] / 255.; I = I * (1 - k) + J * k
        H, W = L.shape[:2]; s = 4; x0, y0 = (q.min(0) - 4).astype(int); x1, y1 = (q.max(0) + 4).astype(int); M = cv2.getPerspectiveTransform(np.float32([(0, 0), (W, 0), (W, H), (0, H)]), (q - [x0, y0]).astype(np.float32) * s)
        l = cv2.resize(cv2.warpPerspective(L, M, ((x1 - x0) * s, (y1 - y0) * s), flags=cv2.INTER_AREA), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); f = I[y0:y1, x0:x1]
        luz = np.clip(cv2.GaussianBlur(f, (0, 0), 6) / 225., 0, 1.05); a = l[..., 3:] * .95; f[:] = f * (1 - a) + l[..., :3] * .95 * 255 * luz      # toma la luz de la tela
    Image.fromarray(np.clip(I, 0, 255).astype(np.uint8)[..., ::-1]).save(f'{A}/{n}.jpg', quality=93, subsampling=0)
F = lambda t: ImageFont.truetype(next(p for p in (B + 'fonts/Inter-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p)), t)
w, h = 540, 960; C = Image.new('RGB', (w * 4 + 100, h + 110), (15, 24, 27)); d = ImageDraw.Draw(C)
for i, (n, t) in enumerate(T): C.paste(Image.open(f'{A}/{n}.jpg').resize((w, h), Image.LANCZOS), (20 + i * (w + 20), 80)); d.text((22 + i * (w + 20), 22), f'{i + 1}. {t}', font=F(34), fill=(247, 201, 86))
C.save(A + '/lamina.jpg', quality=90)
