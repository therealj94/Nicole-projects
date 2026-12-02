# Historias y miniatura de Shorts para "¿Llueven peces en Yoro?"
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); os.makedirs('promo', exist_ok=True)
W, H = 1080, 1920
FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'; FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
FM = os.path.join(D, '..', 'fonts', 'PermanentMarker.ttf')
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
YEL = (255, 214, 64); TEAL = (46, 214, 200); INK = (30, 15, 50)
def bg(path):
    im = Image.open(path).convert('RGB'); s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); x = (im.width - W) // 2; y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H)).convert('RGBA')
def grad(im, top, h, a):
    g = Image.new('L', (1, h)); [g.putpixel((0, i), int(a * ((1 - i / h) if top else (i / h)) ** 1.2)) for i in range(h)]
    o = Image.new('RGBA', (W, h), (8, 10, 30, 255)); o.putalpha(g.resize((W, h))); im.alpha_composite(o, (0, 0 if top else H - h))
def lines(im, y, items):
    d = ImageDraw.Draw(im)
    for t, f, s, col in items:
        d.text((W / 2, y), t, font=ImageFont.truetype(f, s), fill=col, anchor='mm', stroke_width=max(5, s // 9), stroke_fill=INK); y += s * 1.2
def logo(im, y=1790, w=300):
    lg = LOGO.resize((w, int(LOGO.height * w / LOGO.width))); im.alpha_composite(lg, ((W - w) // 2, y - lg.height // 2))
def save(im, n): im.convert('RGB').save(f'promo/{n}.jpg', quality=93)
# 1 avance
im = bg('sf/a1.png'); grad(im, True, 600, 210); grad(im, False, 700, 230)
lines(im, 200, [('¿Sabías que en Honduras', FX, 66, (255, 255, 255)), ('hay un pueblo donde', FX, 66, (255, 255, 255)), ('dicen que llueven peces?', FX, 66, YEL)])
lines(im, 1520, [('RUTAS SECRETAS', FM, 96, YEL), ('Nuevo episodio · Muy pronto', FX, 46, (255, 255, 255))]); logo(im); save(im, 'Yoro_historia_1_avance')
# 2 estreno parte 1
im = bg('sf/a3.png'); grad(im, True, 640, 215); grad(im, False, 640, 230)
lines(im, 150, [('HOY · 6:00 P.M.', FX, 62, YEL), ('¡Amanecieron peces', FX, 64, (255, 255, 255)), ('en la calle!', FX, 64, (255, 255, 255)), ('¿De dónde salieron?', FX, 56, TEAL)])
lines(im, 1560, [('PARTE 1', FM, 104, YEL), ('¿Llueven peces en Yoro? · La leyenda', FB, 40, TEAL)]); logo(im); save(im, 'Yoro_historia_2_estreno_parte1')
# 3 parte 2
im = bg('sf/b4.png'); grad(im, True, 560, 215); grad(im, False, 640, 230)
lines(im, 170, [('¿Milagro', FX, 76, (255, 255, 255)), ('o ciencia?', FX, 76, YEL)])
lines(im, 1560, [('PARTE 2', FM, 104, YEL), ('El misterio · Mañana', FB, 44, TEAL)]); logo(im); save(im, 'Yoro_historia_3_parte2')
# miniatura YouTube Shorts (9:16)
im = bg('thumb_art3.png'); grad(im, True, 760, 225)
d = ImageDraw.Draw(im)
d.text((W / 2, 150), 'RUTAS SECRETAS', font=ImageFont.truetype(FX, 46), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=INK)
for i, t in enumerate(['¿LLUEVEN', 'PECES', 'EN YORO?']):
    d.text((W / 2, 300 + i * 150), t, font=ImageFont.truetype(FM, 150), fill=YEL if i != 1 else (255, 255, 255), anchor='mm', stroke_width=14, stroke_fill=INK)
save(im, 'Yoro_miniatura_Shorts')
