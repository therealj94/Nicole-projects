#!/usr/bin/env python3
"""Hoja de cuadros clave para aprobar antes de animar. Uso: guion_visual.py carpeta_de_cuadros salida.jpg"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onda import gris, suave, ruido, W, H
T, SAL = sys.argv[1:3]
I = '/usr/share/fonts/opentype/inter/Inter-'
def fu(n, t): return ImageFont.truetype(I + n + '.otf', t)

def lee(n): return cv2.resize(cv2.imread(f'{T}/{n}.jpg'), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def mezcla(n, cx, cy, r, borde, color_dentro):
    """Cuadro con media escena sin color, como quedará la onda en el montaje."""
    f = lee(n); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((x - cx * W) / H, (y - cy * H) / H) + ruido() * .012
    m = 1 - suave(r - borde, r + borde, d); m = (m if color_dentro else 1 - m)[..., None]
    return gris(f) * (1 - m) + f * m
def recorta(n, x, y, z):
    f = lee(n); w, h = W / z, H / z; x0, y0 = int((W - w) * x), int((H - h) * y)
    return cv2.resize(f[y0:y0 + int(h), x0:x0 + int(w)], (W, H), interpolation=cv2.INTER_CUBIC)

CUADROS = {
 'c2b': lambda: mezcla('c2b0', .5, 1.0, .51, .05, False),
 'c5a': lambda: recorta('c5a', .6, .9, 1.3),
 'c6b': lambda: mezcla('c6b', .12, .55, .34, .05, True),
}
FILAS = [
 [('Cine 1 · Prólogo', 'Una noche de lluvia en Oak Ridge', [
    ('c1a', 'Miss Ivy: “…and that night the whole sea was shinin’, Junior.”', '…y esa noche todo el mar brillaba, Junior.'),
    ('c1b', 'Miss Ivy: “…Never mind.”', '…No importa. La pared empieza a perder el color.')]),
  ('Cine 2 · El robo', 'Amanece en el muelle', [
    ('c2a', 'Don Guazalo arranca el jade', 'Todos creemos que es solo un ladrón.'),
    ('c2b', 'El gris corre por las casas', 'Sin sus voces, el pueblo pierde el color.')])],
 [('Cine 3 · La cortina', 'Desaparece en el manglar', [
    ('c3a', 'Se va tarareando, con la mano en la olla', 'Da miedo. Todavía no sabemos qué canción es.'),
    ('c3b', 'Colmillín se asoma entre los bejucos', 'Se apaga la luz. Solo queda la tonada.')]),
  ('Cine 4 · El náufrago', 'El refugio de Philip Ashton', [
    ('c4a', 'Colmillín: “Estuvo solo aquí…”', 'Historia real, de 1723.'),
    ('c4b', '“…y lo sabemos porque la contó.”', 'El joven de espaldas, frente al mar.')])],
 [('Cine 5 · La voz', 'El giro: el ladrón solo quería oír a su mamá', [
    ('c5a', 'Soltó el jade para salvar la olla de su mamá', 'El jade queda atrás, brillando en el agua. Silencio.'),
    ('c5b', '“Mijo… vení, ya está la comida. Se te va a enfriar.”', 'Don Guazalo: “Así sonaba… Ya se me estaba olvidando.”'),
    ('c5c', 'Colmillín se quita el sombrero', 'No dice nada. Es la única vez que se lo quita.')])],
 [('Cine 6 · El color', 'Vuelve casa por casa', [
    ('c6a', 'Don Guazalo: “Guardala vos. Yo ya la oí.”', 'Él mismo devuelve el jade.'),
    ('c6b', 'De cada casa sale una voz contando algo', 'Donde alguien cuenta, regresa el color.'),
    ('c6c', 'Junior: “Granny… tell me it again?”', 'Abuela… ¿me la contás otra vez?')])],
 [('Si perdés · Derrota', 'Y se vuelve a intentar', [
    ('d1', 'La voz de Miss Ivy se corta a media frase', 'La silla de Junior está vacía.'),
    ('d2', 'Colmillín, solo en el pueblo gris', 'Reintento inmediato.')]),
  None],
]
M, G, AN = 60, 24, 2040
FON, ORO, CRE, SUA = (14, 24, 26), (232, 186, 92), (246, 240, 226), (168, 184, 180)

def parte(d, t, f, an):
    o, l = [], ''
    for p in t.split():
        if d.textlength((l + ' ' + p).strip(), f) > an: o.append(l); l = p
        else: l = (l + ' ' + p).strip()
    return o + [l]
hoja = Image.new('RGB', (AN, 9000), FON); d = ImageDraw.Draw(hoja); y = M
d.text((M, y), 'Ruta Catracha · Capítulo 1 · Oak Ridge', CRE, fu('Bold', 62)); y += 84
d.text((M, y), 'Cuadros para aprobar antes de animar. Se leen de izquierda a derecha.', SUA, fu('Regular', 34)); y += 90
n = 0
for fila in FILAS:
    col = sum(len(e[2]) if e else 2 for e in fila); w = (AN - 2 * M - G * (col - 1)) // col; h = w * 16 // 9; x = M; bajo = 0
    for e in fila:
        if e is None:
            cw = 2 * w + G
            ty = y + 118 + h // 2 - 170
            d.text((x + 50, ty - 70), 'Cierre', ORO, fu('Bold', 40))
            for l in parte(d, '“¿Hace cuánto no le pedís una historia a alguien que querés?”', fu('SemiBold', 58), cw - 100):
                d.text((x + 50, ty), l, CRE, fu('SemiBold', 58)); ty += 78
            d.text((x + 50, ty + 14), 'Pantalla limpia, sin imagen.', SUA, fu('Regular', 30)); continue
        tit, sub, cs = e
        d.text((x, y), tit, ORO, fu('Bold', 42)); d.text((x, y + 56), sub, SUA, fu('Regular', 30))
        for k, a, b in cs:
            n += 1; f = CUADROS[k]() if k in CUADROS else cv2.imread(f'{T}/{k}.jpg').astype(np.float32) / 255
            im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)[..., ::-1]).resize((w, h), Image.LANCZOS)
            hoja.paste(im, (x, y + 112)); d.rounded_rectangle((x + 12, y + 124, x + 72, y + 172), 10, FON); d.text((x + 42, y + 148), str(n), CRE, fu('Bold', 30), anchor='mm')
            ty = y + 112 + h + 16
            for l in parte(d, a, fu('SemiBold', 28), w - 8): d.text((x, ty), l, CRE, fu('SemiBold', 28)); ty += 36
            for l in parte(d, b, fu('Regular', 26), w - 8): d.text((x, ty + 4), l, SUA, fu('Regular', 26)); ty += 33
            bajo = max(bajo, ty); x += w + G
    y = bajo + 60
hoja.crop((0, 0, AN, y)).save(SAL, quality=88, optimize=True, progressive=True); print(n, 'cuadros', AN, y, os.path.getsize(SAL) // 1024, 'KB')
