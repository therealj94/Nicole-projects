#!/usr/bin/env python3
"""Portada 1080x1920 del tráiler, sobre el cuadro aprobado del tiburón. uso: portada.py SALIDA.jpg"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); f = lambda s, b='Black': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{b}.otf', s)
im = Image.open(A + '/cuadros/1_tiburon.jpg').convert('RGB').resize((1080, 1920), Image.LANCZOS).convert('RGBA')
L = Image.open(A + '/../../../borrador/img/logo.png').convert('RGBA'); L = L.crop(L.getbbox()); L = L.resize((600, 600 * L.height // L.width), Image.LANCZOS); L.putalpha(L.split()[3].point(lambda v: min(255, int(v * 2.2))))
g = Image.new('L', im.size); ImageDraw.Draw(g).ellipse((130, 0, 950, 330), fill=235); g = g.filter(ImageFilter.GaussianBlur(55)); im.paste(Image.new('RGBA', im.size, (255, 250, 238, 255)), (0, 0), g); im.alpha_composite(L, (240, 50))
t = Image.new('RGBA', im.size); d = ImageDraw.Draw(t)
def esp(y, s, k, c, e):
    F = f(k); x = 540 - (sum(d.textlength(q, font=F) for q in s) + e * (len(s) - 1)) / 2
    for q in s: d.text((x, y), q, font=F, fill=c); x += d.textlength(q, font=F) + e
esp(1555, 'COLMILLÍN', 150, (255, 255, 255, 255), 6); esp(1712, 'RUTA CATRACHA', 98, (255, 205, 70, 255), 7); esp(1828, 'YA DISPONIBLE · JUGÁ GRATIS', 46, (255, 255, 255, 255), 6)
s = Image.new('RGBA', im.size); s.putalpha(t.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.6))))
for c in (s, s, t): im.alpha_composite(c)
im.convert('RGB').save(sys.argv[1], quality=93)
