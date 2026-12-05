# Portada e historias · Cosas de abuela catracha
import os
from PIL import Image, ImageDraw, ImageFont
H0 = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/hen/'
FM = H0 + 'PermanentMarker.ttf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
W, H = 1080, 1920; YEL = (255, 214, 64); INK = (60, 20, 50); TEAL = (46, 190, 186); WH = (255, 255, 255)
OUT = os.path.dirname(os.path.abspath(__file__))
def base(src):
    im = Image.open(H0 + 'ab/sf/' + src).convert('RGB'); s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x = (im.width - W) // 2; y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H)).convert('RGBA')
def grad(im, top, bottom):
    for y0, y1, a0, a1 in ([(0, top, 200, 0)] if top else []) + [(H - bottom, H, 0, 235)]:
        g = Image.new('RGBA', (W, y1 - y0)); d = ImageDraw.Draw(g)
        for i in range(y1 - y0): d.line([(0, i), (W, i)], fill=(25, 10, 30, int(a0 + (a1 - a0) * (i / (y1 - y0)) ** 1.2)))
        im.alpha_composite(g, (0, y0))
def txt(d, y, s, font, size, fill, stroke=8, maxw=980):
    f = ImageFont.truetype(font, size)
    while d.textlength(s, font=f) > maxw: size -= 2; f = ImageFont.truetype(font, size)
    d.text((W / 2, y), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=INK)
def logo(im, y, w=220):
    lg = LOGO.resize((w, int(LOGO.height * w / LOGO.width))); im.alpha_composite(lg, ((W - w) // 2, y))
def save(im, name): im.convert('RGB').save(os.path.join(OUT, name), quality=92); print(name)
# Portada del reel
im = base('s32.png'); grad(im, 0, 700); d = ImageDraw.Draw(im)
txt(d, 1375, 'HONDURAS SECRETA PRESENTA', FX, 44, WH, 6)
txt(d, 1485, 'COSAS DE', FM, 100, YEL, 11); txt(d, 1610, 'ABUELA CATRACHA', FM, 116, YEL, 12)
txt(d, 1715, '¿Cuál hace la tuya?', FX, 50, WH, 7); logo(im, 1770, 200); save(im, 'AbuelaCatracha_Portada_Reel.jpg')
# Historia 1 · avance
im = base('n03.png'); grad(im, 420, 720); d = ImageDraw.Draw(im)
txt(d, 130, 'Si tu abuela te pregunta', FX, 62, WH, 7); txt(d, 225, '“¿Ya comiste?”', FM, 96, YEL, 10)
txt(d, 1450, 'COSAS DE ABUELA CATRACHA', FM, 92, YEL, 10); txt(d, 1560, 'Un nuevo video de Honduras Secreta', FX, 46, WH, 6)
txt(d, 1635, 'Muy pronto', FX, 50, TEAL, 6); logo(im, 1710, 220); save(im, 'AbuelaCatracha_historia_1_avance.jpg')
# Historia 2 · estreno
im = base('s10.png'); grad(im, 0, 720); d = ImageDraw.Draw(im)
txt(d, 1440, '¡YA DISPONIBLE!', FM, 110, YEL, 11); txt(d, 1555, 'Cosas de abuela catracha', FX, 54, WH, 7)
txt(d, 1630, 'Vaporú, frijoles en el bote de helado y más', FX, 40, TEAL, 6); logo(im, 1700, 220); save(im, 'AbuelaCatracha_historia_2_estreno.jpg')
# Historia 3 · interactiva
im = base('s31.png'); grad(im, 460, 760); d = ImageDraw.Draw(im)
txt(d, 130, '¿Cuál de estas', FX, 66, WH, 7); txt(d, 235, 'hace tu abuela?', FM, 96, YEL, 10)
for i, s in enumerate(['¿Ya comiste?  ·  Vaporú pa’ todo', 'El bote de helado con frijoles', '¡Ponete suéter, que cae el sereno!']):
    txt(d, 1360 + i * 78, s, FX, 46, WH, 6)
txt(d, 1625, 'Contanos en los comentarios', FX, 48, TEAL, 6); logo(im, 1700, 220); save(im, 'AbuelaCatracha_historia_3_tu_abuela.jpg')
