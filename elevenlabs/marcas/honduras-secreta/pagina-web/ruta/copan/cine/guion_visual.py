#!/usr/bin/env python3
"""Hoja de cuadros clave de Copán, ya corregidos y animados. Uso: guion_visual.py carpeta_de_cuadros salida.jpg"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../cine'))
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

def brilla(n, cx, cy, r, k=.5):
    """La luz del jade, como quedará en el montaje."""
    f = lee(n); y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((x - cx * W) / H, (y - cy * H) / H)
    g = np.exp(-(d / r) ** 2)[..., None] * k; return 1 - (1 - f) * (1 - g * np.array([.25, .7, 1], np.float32))
CUADROS = {'c1': lambda: mezcla('c1', .5, .75, .34, .06, True)}
FILAS = [
 [('Cine 1 · Prólogo', 'Amanece en la cocina de Doña Mina', [
    ('p1', 'Doña Mina muele y tararea. Beto: “¿Y eso qué dice, abuela?”', 'Es la canción con que la dormían de niña.'),
    ('p2', '“Así me cantaba mi mamá.”', 'Se ríe, va a contestar… y no sabe qué dice.'),
    ('p4', 'Colmillín: “Mi abuela decía que las palabras…”', 'Él tampoco se acuerda cómo sigue.'),
    ('p3', 'En el techo, unas tejas se ponen grises', 'Recordá esta casa con humo: es la clave.')])],
 [('Cine 2 · El robo', 'La Escalinata, al amanecer', [
    ('r1', 'El jade se está apagando', 'Don Guazalo lo mira preocupado. Nadie lo nota todavía.'),
    ('r2', 'Colmillín: “¿Otra vez vos?”', 'Parece un robo. El pasto se va quedando gris.')]),
  ('Cine 3 · Prestado', 'Beto le presta el mototaxi', [
    ('b1', 'Beto: “¡Pero me lo devolvés!”', 'Lo acaba de lavar.'),
    ('b2', 'Colmillín al volante', 'Primer charco. Adiós lavada.')])],
 [('Cine 4 · Los girasoles', 'Paseo de los Girasoles, La Estanzuela', [
    ('g2', 'Don Guazalo pasa con el jade', 'Lo lleva abrazado, no escondido.'),
    ('g3', 'Todos los girasoles voltean a verlo', 'Hasta las flores saben que ahí va una voz.'),
    ('g1', 'El gris viene fila por fila detrás del mototaxi', 'El lugar más alegre empieza a apagarse.'), ])],
 [('Cine 5 · El libro de piedra', 'Dato real, frente a la Escalinata', [
    ('l1', 'El texto maya más largo que se conoce', 'Lo escribieron para que no se olvidara.'),
    ('l2', '“Cuando se cayó, la volvieron a armar sin poder leerla toda.”', 'La mira desde afuera de la cuerda. Nadie la toca.')]),
  ('Cine 6 · Lo alcanza', 'Se acabó la persecución', [
    ('a1', 'Don Guazalo, sin aire: “No es para mí.”', 'Le enseña el jade. Casi no le queda luz.'),
    ('a2', 'Iba hacia la casa con humo', 'No lo estaba robando. Corría a entregarlo.')])],
 [('Cine 7 · La voz', 'El corazón del capítulo', [
    ('v1', 'El jade habla. Nadie entiende la frase', 'Doña Mina deja de moler: “Es mi mamá.”'),
    ('v2', 'El recuerdo: su mamá le hacía la trenza', 'Es la misma trenza que usa hoy. Nunca se ve el rostro.'),
    ('v3', '“Así se le habla a alguien que uno quiere.”', 'Doña Mina: “…Entonces sí le entendí.”')])],
 [('Cine 8 · El color', 'Vuelve teja por teja', [
    ('c0', 'Beto repite la frase. Doña Mina se la corrige', 'La segunda vez le sale bien. Y la pared se pinta sola.'),
    ('c1', 'Las casas se encienden una por una', 'El color baja de la cocina al pueblo.'),
    ('c2', 'Colmillín también quiere probar', 'Se le traba la lengua. A comer y después practicar.'),
    ('c3', 'Don Guazalo guarda el jade en la olla', 'Su olla ahora cuida las voces. El gris va hacia La Mosquitia.')])],
 [('Cine 8 · El remate', 'Y el mototaxi…', [
    ('c4', '“Eh… ¿cuánto es sin un rayón?”', 'Lodo, flores y un macetero de recuerdo.')]),
  ('Si perdés · Derrota', 'Y se vuelve a intentar', [
    ('d1', 'El jade se apaga a media frase', 'Doña Mina se queda sin oír el final.')]),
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
hoja = Image.new('RGB', (AN, 11000), FON); d = ImageDraw.Draw(hoja); y = M
d.text((M, y), 'Ruta Catracha · Capítulo 2 · Copán Ruinas', CRE, fu('Bold', 62)); y += 84
d.text((M, y), 'Los cuadros ya corregidos y animados. Se leen de izquierda a derecha.', SUA, fu('Regular', 34)); y += 90
n = 0
for fila in FILAS:
    col = sum(len(e[2]) if e and e[2] else 1 if e else 2 for e in fila); w = (AN - 2 * M - G * (col - 1)) // col; h = w * 16 // 9; x = M; bajo = 0
    for e in fila:
        if e is None:
            cw = 2 * w + G
            ty = y + 118 + h // 2 - 170
            d.text((x + 50, ty - 70), 'Cierre', ORO, fu('Bold', 40))
            for l in parte(d, '“¿Qué palabra de tu abuela ya no dice nadie en tu casa?”', fu('SemiBold', 58), cw - 100):
                d.text((x + 50, ty), l, CRE, fu('SemiBold', 58)); ty += 78
            d.text((x + 50, ty + 14), 'Pantalla limpia, sin imagen.', SUA, fu('Regular', 30)); continue
        tit, sub, cs = e
        if cs is None:
            ty = y + 112 + h // 2 - 260
            d.text((x + 24, ty - 76), tit, ORO, fu('Bold', 46))
            for l in parte(d, 'Creímos que era un ladrón. Al jade se le estaba apagando la voz, y él corría a llevárselo a la única persona que la puede reconocer.', fu('SemiBold', 44), w - 48):
                d.text((x + 24, ty), l, CRE, fu('SemiBold', 44)); ty += 60
            x += w + G; continue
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
