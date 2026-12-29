#!/usr/bin/env python3
"""Hoja numerada con los cuadros nuevos de Oak Ridge y Copán. Uso: cuadros_v2.py carpeta_v2 salida.jpg"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
T, SAL = sys.argv[1:3]
fu = lambda n, t: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf', t)
FILAS = [
 ('Oak Ridge', 'Solo faltaban dos. Lo demás queda como ya lo viste, con voz nueva que explica el jade y el Olvido.', [
  ('o1', 'El Corazón de Jade guarda las voces de Honduras. Se quebró en seis pedazos.'),
  ('o2_gris', 'Al final, el gris cruza el mar. Don Guazalo: “Va para Copán.” Allá hay otro pedazo.')]),
 ('Copán · Por qué se va el color', 'La misma cocina, antes y después. Se entiende aunque no haya voz.', [
  ('k1', 'Doña Mina tararea el Himno. Toda la cocina tiene color.'),
  ('k_medio', 'Se calla: “Ya se me olvidó la letra.” Las flores se empiezan a apagar.'),
  ('k2', 'Todo queda gris. Beto: “¡Abuela… los colores!”')]),
 ('Copán · Los girasoles', 'El color sigue al jade.', [
  ('s1', 'El jade canta cerca: los girasoles están vivos.'),
  ('s2', 'El jade se aleja: solo donde él va queda color.')]),
 ('Copán · El motivo', 'Don Guazalo no andaba robando.', [
  ('a3', '“La oí tararear por la ventana. No le salía la letra… y esta piedra se la sabe.”')]),
 ('Copán · La voz', 'El jade canta con la voz de Rosa.', [
  ('k_voz', 'Misma cocina, en gris. El jade canta y el color vuelve alrededor.'),
  ('v4', 'Doña Mina: “Así la cantaba mi mamá.” La tararea llorando.'),
  ('v5', 'Beto: “¿Y todavía hay quien la hable?” Colmillín: “Sí. Se llama Rosa.”')]),
 ('Copán · Vuelve el color', 'Cada verso devuelve uno: tejas, flores, girasoles y guacamayas.', [
  ('g_medio', 'Las guacamayas recuperan el color en pleno vuelo.'),
  ('kf', '“No te dé pena, mijo.” Cantan juntos y la cocina vuelve a la vida.')]),
]
w, h, G, M = 600, 1067, 36, 60; AN = 2 * M + 3 * w + 2 * G
FON, ORO, CRE, SUA = (14, 24, 26), (232, 186, 92), (246, 240, 226), (168, 184, 180)
hoja = Image.new('RGB', (AN, 12000), FON); d = ImageDraw.Draw(hoja); y = M
def parte(t, f, an):
    o, l = [], ''
    for p in t.split():
        if d.textlength((l + ' ' + p).strip(), f) > an: o.append(l); l = p
        else: l = (l + ' ' + p).strip()
    return o + [l]
d.text((M, y), 'Ruta Catracha · Cuadros nuevos para aprobar', CRE, fu('Bold', 58)); y += 82
d.text((M, y), 'Son 13. Si te gustan, los animamos.', SUA, fu('Regular', 36)); y += 96
def bloque(x, y, tit, sub, cs, n, an):
    d.text((x, y), tit, ORO, fu('Bold', 46)); yy = y + 62
    for l in parte(sub, fu('Regular', 30), an): d.text((x, yy), l, SUA, fu('Regular', 30)); yy += 38
    ya = y + 62 + 38 * 2 + 14; bajo = 0
    for k, t in cs:
        n += 1; im = Image.open(f'{T}/{k}.jpg').convert('RGB').resize((w, h), Image.LANCZOS); hoja.paste(im, (x, ya))
        d.rounded_rectangle((x + 14, ya + 14, x + 88, ya + 74), 14, FON); d.text((x + 51, ya + 44), str(n), CRE, fu('Bold', 38), anchor='mm')
        ty = ya + h + 18
        for l in parte(t, fu('SemiBold', 32), w - 10): d.text((x, ty), l, CRE, fu('SemiBold', 32)); ty += 42
        bajo = max(bajo, ty); x += w + G
    return bajo, n
n = 0; i = 0
while i < len(FILAS):
    x, bajo, col = M, 0, 0
    while i < len(FILAS) and col + len(FILAS[i][2]) <= 3:
        t, s, c = FILAS[i]; b, n = bloque(x, y, t, s, c, n, len(c) * w + (len(c) - 1) * G); bajo = max(bajo, b); x += len(c) * (w + G); col += len(c); i += 1
    y = bajo + 70
d.text((M, y), 'Cierre: el video real de Rosa cantando, sin animación. Ya está montado aparte.', SUA, fu('Regular', 34)); y += 90
hoja.crop((0, 0, AN, y)).save(SAL, quality=88, optimize=True, progressive=True); print(n, AN, y, os.path.getsize(SAL) // 1024, 'KB')
