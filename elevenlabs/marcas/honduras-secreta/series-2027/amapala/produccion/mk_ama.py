# Portadas y historias promo · Moneda
import sys
from PIL import Image, ImageDraw, ImageFont
H0 = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/hen/'
FM = H0 + 'PermanentMarker.ttf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'; FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
W, H = 1080, 1920; YEL = (255, 214, 64); INK = (30, 15, 50)
def base(src, top=0):
    im = Image.open('../amapala/promo/' + src).convert('RGB'); im = im.crop((0, top, im.width, im.height)); s = max(W / im.width, H / im.height)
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
def save(im, name): im.convert('RGB').save('out_ama/' + name, quality=92); print(name)
im = base('a06_30.png'); grad(im, 0, 640); d = ImageDraw.Draw(im)
txt(d, 1430, 'El volcán en el mar', FM, 118, YEL, 12)
txt(d, 1550, '¡Honduras tuvo una capital en una isla!', FX, 50, (255, 255, 255), 7); logo(im, 1640, 210); save(im, 'Amapala_Miniatura.jpg')
im = base('a04_0.png'); grad(im, 0, 640); d = ImageDraw.Draw(im)
txt(d, 1410, '¿Sabías que Honduras tuvo', FX, 64, (255, 255, 255), 7); txt(d, 1495, 'una capital en una isla?', FX, 64, (255, 255, 255), 7)
txt(d, 1600, 'El volcán en el mar', FM, 84, YEL, 10)
txt(d, 1700, 'Muy pronto', FX, 54, (46, 190, 186), 6); logo(im, 1760, 190); save(im, 'Amapala_historia_avance.jpg')
im = base('a09_10.png'); d = ImageDraw.Draw(im)
txt(d, 330, '¡YA DISPONIBLE!', FM, 104, YEL, 11); txt(d, 440, 'El volcán en el mar', FX, 60, (255, 255, 255), 7)
txt(d, 520, 'Mira el episodio completo', FX, 46, (255, 255, 255), 6); logo(im, 1760, 190); save(im, 'Amapala_historia_estreno.jpg')
