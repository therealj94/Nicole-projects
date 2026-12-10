# Portadas y historias promo · Río Plátano
import sys
from PIL import Image, ImageDraw, ImageFont
H0 = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/hen/'
FM = H0 + 'PermanentMarker.ttf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'; FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
W, H = 1080, 1920; YEL = (255, 214, 64); INK = (30, 15, 50)
def base(src, top=0):
    im = Image.open('../guanc/promo/' + src).convert('RGB'); im = im.crop((0, top, im.width, im.height)); s = max(W / im.width, H / im.height)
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
def save(im, name): im.convert('RGB').save('out_gua/' + name, quality=92); print(name)




im = base('g06_100.png'); grad(im, 0, 700); d = ImageDraw.Draw(im)
txt(d, 1420, 'El Guancasco', FM, 130, YEL, 12)
txt(d, 1550, '¡Un pacto de paz entre pueblos!', FX, 58, (255, 255, 255), 7); logo(im, 1640, 220); save(im, 'Guancasco_Miniatura.jpg')
im = base('g05_40.png'); grad(im, 0, 700); d = ImageDraw.Draw(im)
txt(d, 1360, '¿Sabías que hay pueblos que', FX, 66, (255, 255, 255), 7); txt(d, 1450, 'celebran un pacto de paz?', FX, 62, (255, 255, 255), 7)
txt(d, 1560, 'El Guancasco', FM, 92, YEL, 10)
txt(d, 1670, 'Muy pronto', FX, 54, (46, 190, 186), 6); logo(im, 1735, 200); save(im, 'Guancasco_historia_avance.jpg')
im = base('g09_12.png'); grad(im, 0, 560); d = ImageDraw.Draw(im)
txt(d, 1480, '¡YA DISPONIBLE!', FM, 104, YEL, 11); txt(d, 1590, 'El Guancasco, un pacto de paz', FX, 54, (255, 255, 255), 6)
txt(d, 1665, 'Mira el episodio completo', FX, 44, (46, 190, 186), 6); logo(im, 1730, 200); save(im, 'Guancasco_historia_estreno.jpg')
