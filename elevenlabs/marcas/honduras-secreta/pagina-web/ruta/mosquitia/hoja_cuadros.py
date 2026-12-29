#!/usr/bin/env python3
"""Hoja numerada del capítulo 3. Uso: hoja_cuadros.py salida.jpg (lee cine/cuadros y lugares/cuadros)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.abspath(__file__)); SAL = sys.argv[1]
CAMBIO = set('p1 p2 p3 r1 r2 r3 r4 r5 r7 n2 n4 l05 l06'.split())  # corregidos en la versión 2
fu = lambda n, t: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf', t)
SEC = [
 ('La historia', 'Llevar a Apawsa río abajo antes de que se le olvide la voz del papá de Nely.', 'cine', [
  ('p1', 'Cada tarde, el papá de Nely llegaba silbando.'),
  ('p2', 'Se fue a trabajar lejos. Apawsa repite su voz… y a Nely le duele.'),
  ('p3', '“Callate, Apawsa.” Él se va con el jade, y el Olvido apaga todo.'),
  ('r1', 'Río arriba lo hallan mudo, con las plumas apagándose.'),
  ('r2', 'Don Guazalo viaja con ellos por primera vez. Se cree capitán.'),
  ('r3', 'El jade salta en los rápidos. ¡Lo atrapa con la olla!'),
  ('r4', 'Ante las piedras grabadas, nadie habla y nadie toca.'),
  ('r5', 'Vio dos ojos en la noche y se desmayó. Era Moski.'),
  ('r6', 'Apawsa: “¿Y si un día la repito mal?”'),
  ('r7', 'La laguna, gris. Apawsa ya no puede: ahora silbás vos.'),
  ('n1', 'Nely contesta: “Ese silbido es de mi papá.”'),
  ('n2', 'El jade se abre y suena la voz de su papá, en miskito.'),
  ('n3', 'Muy lejos, él silba lo mismo hacia la costa.'),
  ('n4', 'Con cada silbido vuelve el color.'),
  ('n5', 'El tercer pedazo va a la olla. Apawsa imita a Don Guazalo.'),
  ('e1', 'En la costa, un tambor garífuna se calla. Sigue el capítulo 4.'),
  ('d1', 'Si perdés: Apawsa queda gris y olvida la voz.')]),
 ('Los lugares que se juegan', 'Diez tramos río abajo, de la montaña al mar. Van sin personajes: el juego los pone encima.', 'lugares', [
  ('l01', 'Río alto. Aprendés a repetir el silbido.'),
  ('l02', 'La garganta. Agachate bajo las piedras gigantes.'),
  ('l03', 'Los rápidos. Avisos seguidos y mucha agua.'),
  ('l04', 'Las piedras grabadas. Se cruza en silencio.'),
  ('l05', 'Las copas. A volar bajo el aguacero.'),
  ('l06', 'Caño de noche. Se juega de oído.'),
  ('l07', 'Sabana de pinos. A correr con Moski.'),
  ('l08', 'La boca del río. Viento, espuma y el mar.'),
  ('l09', 'La laguna. Silbás de memoria… y alguien contesta.'),
  ('l10', 'La casa de Nely. Llegada sin peligro.')]),
]
w, h, G, M, C = 600, 1067, 36, 60, 4; AN = 2 * M + C * w + (C - 1) * G
FON, ORO, CRE, SUA = (14, 24, 26), (232, 186, 92), (246, 240, 226), (168, 184, 180)
hoja = Image.new('RGB', (AN, 12000), FON); d = ImageDraw.Draw(hoja); y = M; n = 0
def parte(t, f, an):
    o, l = [], ''
    for p in t.split():
        if d.textlength((l + ' ' + p).strip(), f) > an: o.append(l); l = p
        else: l = (l + ' ' + p).strip()
    return o + [l]
d.text((M, y), 'Ruta Catracha · Capítulo 3: La Mosquitia', CRE, fu('Bold', 62)); y += 86
d.text((M, y), '“El que repite” · Cuadros fijos para aprobar. Versión 2: los corregidos llevan etiqueta. Nada está animado.', SUA, fu('Regular', 38)); y += 100
for tit, sub, car, cs in SEC:
    d.text((M, y), tit, ORO, fu('Bold', 50)); y += 68
    d.text((M, y), sub, SUA, fu('Regular', 34)); y += 66
    for i in range(0, len(cs), C):
        bajo = 0
        for j, (k, t) in enumerate(cs[i:i + C]):
            n += 1; x = M + j * (w + G)
            hoja.paste(Image.open(f'{B}/{car}/cuadros/{k}.jpg').convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
            d.rounded_rectangle((x + 14, y + 14, x + 88, y + 74), 14, FON); d.text((x + 51, y + 44), str(n), CRE, fu('Bold', 38), anchor='mm')
            if k in CAMBIO:
                d.rounded_rectangle((x + 100, y + 18, x + 288, y + 70), 12, ORO); d.text((x + 194, y + 44), 'corregido', FON, fu('Bold', 30), anchor='mm')
            ty = y + h + 18
            for l in parte(t, fu('SemiBold', 33), w - 10): d.text((x, ty), l, CRE, fu('SemiBold', 33)); ty += 43
            bajo = max(bajo, ty)
        y = bajo + 44
    y += 30
hoja.crop((0, 0, AN, y)).save(SAL, quality=86, optimize=True, progressive=True); print(n, AN, y, os.path.getsize(SAL) // 1024, 'KB')
