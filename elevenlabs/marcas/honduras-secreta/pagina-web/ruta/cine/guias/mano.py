#!/usr/bin/env python3
"""La mano que enseña el gesto (dibujo propio) para las tomas de juego: mano(), aro() y estela() sobre 720x1280.
Las posiciones van en fracción de la pantalla, como en el registro de toques del juego."""
import math
from PIL import Image, ImageDraw, ImageFilter
K = 4
def _guante(alto=230):
    """Mano con el índice hacia arriba; la yema queda en (PX, PY) de la imagen."""
    W, H = 270, 290; m = Image.new('L', (W * K, H * K)); d = ImageDraw.Draw(m); r = lambda x0, y0, x1, y1, q, f=255, D=d: D.rounded_rectangle([v * K for v in (x0, y0, x1, y1)], q * K, fill=f)
    r(66, 10, 98, 150, 16)                                                    # índice
    for x, y in ((96, 84), (124, 92), (150, 104)): r(x, y, x + 32, 180, 16)   # dedos doblados
    r(66, 110, 182, 214, 40)                                                  # palma
    p = Image.new('L', m.size); q = ImageDraw.Draw(p); r(28, 104, 62, 190, 17, 255, q); p = p.rotate(24, center=(45 * K, 180 * K), resample=Image.BICUBIC); m.paste(255, (8 * K, 0), p)   # pulgar
    r(84, 200, 166, 240, 12)
    o = m.filter(ImageFilter.MaxFilter(4 * K + 1)).filter(ImageFilter.MaxFilter(4 * K + 1)).filter(ImageFilter.GaussianBlur(K))
    im = Image.new('RGBA', m.size, (0, 0, 0, 0)); im.paste((26, 34, 48, 255), (0, 0), o); im.paste((255, 255, 255, 255), (0, 0), m); d = ImageDraw.Draw(im)
    for x in (99, 127, 153): d.line([(x * K, 112 * K), (x * K, 146 * K)], fill=(26, 34, 48, 255), width=3 * K)
    d.rounded_rectangle([82 * K, 212 * K, 168 * K, 242 * K], 9 * K, fill=(245, 178, 40, 255), outline=(26, 34, 48, 255), width=4 * K)     # puño dorado
    e = alto / 250; return im.resize((round(W * e), round(H * e)), Image.LANCZOS), 82 * e, 14 * e
G, PX, PY = _guante()
def mano(im, x, y, a=1., aprieta=0.):
    """aprieta 0..1: la mano baja y se achica un poco al tocar."""
    if a <= 0: return
    e = 1 - .1 * aprieta; g = G.resize((round(G.width * e), round(G.height * e)), Image.LANCZOS).rotate(12, resample=Image.BICUBIC, center=(PX * e, PY * e), expand=False)
    g.putalpha(g.getchannel('A').point(lambda v: round(v * a))); z = Image.new('RGBA', im.size, (0, 0, 0, 0)); pos = (round(x * im.width - PX * e), round(y * im.height - PY * e + 14 * (1 - aprieta)))
    s = Image.new('RGBA', g.size, (0, 0, 0, 0)); s.putalpha(g.getchannel('A').point(lambda v: v * 2 // 5)); z.paste(s, (pos[0] + 8, pos[1] + 12)); im.alpha_composite(z.filter(ImageFilter.GaussianBlur(7)))
    z = Image.new('RGBA', im.size, (0, 0, 0, 0)); z.paste(g, pos); im.alpha_composite(z)
def aro(im, x, y, k):
    """k 0..1: aro dorado que se abre al tocar."""
    if not 0 <= k < 1: return
    t = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(t); r = 24 + 74 * (1 - (1 - k) ** 2); a = round(255 * (1 - k)); c = (x * im.width, y * im.height)
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=(255, 205, 80, a), width=9); im.alpha_composite(t.filter(ImageFilter.GaussianBlur(.8)))
def estela(im, P, a=.8):
    """P: puntos recientes del dedo, del más viejo al más nuevo."""
    if len(P) < 2: return
    t = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(t); n = len(P)
    for i in range(1, n):
        f = i / n; q = [(p[0] * im.width, p[1] * im.height) for p in (P[i - 1], P[i])]; w = 4 + 16 * f; d.line(q, fill=(255, 214, 92, round(255 * a * f)), width=round(w)); d.ellipse([q[1][0] - w / 2, q[1][1] - w / 2, q[1][0] + w / 2, q[1][1] + w / 2], fill=(255, 214, 92, round(255 * a * f)))
    im.alpha_composite(t.filter(ImageFilter.GaussianBlur(1)))
if __name__ == '__main__':
    import sys
    im = Image.new('RGBA', (720, 640), (60, 130, 140, 255)); estela(im, [(.2 + .02 * i, .3) for i in range(16)]); mano(im, .5, .3); aro(im, .8, .3, .4); mano(im, .8, .3, 1, 1); im.convert('RGB').save(sys.argv[1])
