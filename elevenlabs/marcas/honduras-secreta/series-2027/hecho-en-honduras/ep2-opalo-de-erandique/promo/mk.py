# Portadas y historias promo · Hecho en Honduras Ep2 Ópalo
import sys
from PIL import Image, ImageDraw, ImageFont
H0 = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/hen/'
FM = H0 + 'PermanentMarker.ttf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'; FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
W, H = 1080, 1920; YEL = (255, 214, 64); INK = (30, 15, 50)
def base(src, top=0):
    im = Image.open(H0 + 'e2/sf/' + src).convert('RGB'); im = im.crop((0, top, im.width, im.height)); s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x = (im.width - W) // 2; y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H)).convert('RGBA')
def grad(im, top, bottom):
    for y0, y1, a0, a1 in [(0, top, 200, 0), (H - bottom, H, 0, 235)] if top else [(H - bottom, H, 0, 235)]:
        g = Image.new('RGBA', (W, y1 - y0)); d = ImageDraw.Draw(g)
        for i in range(y1 - y0): d.line([(0, i), (W, i)], fill=(12, 8, 24, int(a0 + (a1 - a0) * (i / (y1 - y0)) ** 1.2)))
        im.alpha_composite(g, (0, y0))
def txt(d, y, s, font, size, fill, stroke=8, maxw=980):
    f = ImageFont.truetype(font, size)
    while d.textlength(s, font=f) > maxw: size -= 2; f = ImageFont.truetype(font, size)
    d.text((W / 2, y), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=INK)
def logo(im, y, w=230):
    lg = LOGO.resize((w, int(LOGO.height * w / LOGO.width))); im.alpha_composite(lg, ((W - w) // 2, y))
def save(im, name): im.convert('RGB').save(H0 + 'promo2/' + name, quality=92); print(name)
# Portada Parte 1
im = base('c2.png'); grad(im, 0, 760); d = ImageDraw.Draw(im)
txt(d, 1330, 'HECHO EN HONDURAS', FX, 46, (255, 255, 255), 6)
txt(d, 1440, 'Ópalo de Fuego', FM, 112, YEL, 11); txt(d, 1560, 'y Chispita de Ópalo', FM, 86, YEL, 10)
txt(d, 1680, 'Parte 1 · La idea', FX, 54, (255, 255, 255), 7); logo(im, 1745, 220); save(im, 'Opalo_Portada_Parte1.jpg')
# Portada Parte 2
im = base('d9.png'); grad(im, 0, 700); d = ImageDraw.Draw(im)
txt(d, 1330, 'HECHO EN HONDURAS', FX, 46, (255, 255, 255), 6)
txt(d, 1440, 'Ópalo de Fuego', FM, 112, YEL, 11); txt(d, 1560, 'y Chispita de Ópalo', FM, 86, YEL, 10)
txt(d, 1680, 'Parte 2 · El taller y la pasarela', FX, 50, (255, 255, 255), 7); logo(im, 1745, 220); save(im, 'Opalo_Portada_Parte2.jpg')
# Historia 1 · avance
im = base('c1.png'); grad(im, 420, 700); d = ImageDraw.Draw(im)
txt(d, 130, '¿Sabías que en Honduras', FX, 60, (255, 255, 255), 7); txt(d, 210, 'hay piedras que guardan', FX, 60, (255, 255, 255), 7); txt(d, 300, 'un arcoíris?', FM, 92, YEL, 10)
txt(d, 1460, 'HECHO EN HONDURAS', FM, 96, YEL, 10); txt(d, 1570, 'Ep. 2 · El ópalo de Erandique', FX, 50, (255, 255, 255), 7)
txt(d, 1645, 'Muy pronto', FX, 46, (46, 190, 186), 6); logo(im, 1730, 220); save(im, 'Opalo_historia_1_avance.jpg')
# Historia 2 · estreno Parte 1
im = base('c3.png', 420); grad(im, 0, 720); d = ImageDraw.Draw(im)
txt(d, 1430, 'HOY · PARTE 1', FM, 104, YEL, 11); txt(d, 1545, 'Hecho en Honduras · Ópalo de Fuego', FX, 46, (255, 255, 255), 6)
txt(d, 1615, '¡Ya disponible!', FX, 50, (46, 190, 186), 6); logo(im, 1710, 220); save(im, 'Opalo_historia_2_estreno_parte1.jpg')
# Historia 3 · Parte 2
im = base('d7.png'); grad(im, 360, 720); d = ImageDraw.Draw(im)
txt(d, 140, '¿Cuál traje', FX, 66, (255, 255, 255), 7); txt(d, 240, 'te gustará más?', FM, 92, YEL, 10)
txt(d, 1430, 'PARTE 2', FM, 120, YEL, 11); txt(d, 1550, 'El taller y la pasarela · Mañana', FX, 48, (255, 255, 255), 6)
logo(im, 1640, 220); save(im, 'Opalo_historia_3_parte2.jpg')
