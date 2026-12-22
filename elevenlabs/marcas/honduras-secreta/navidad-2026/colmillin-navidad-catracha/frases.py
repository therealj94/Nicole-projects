# Pone la frase sobre cada imagen de "Colmillín: Navidad catracha".
# uso: python3 frases.py carpeta_imagenes carpeta_salida [num ...]
import sys, re, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
ONLY = set(sys.argv[3:])
LISTA = '/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/navidad-2026/colmillin-navidad-catracha/lista_30.md'
FB = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/navfonts/Baloo2.ttf'
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
W, H = 1080, 1920
NAVY = (14, 22, 52); CREAM = (255, 246, 228); GOLD = (255, 205, 95); RED = (205, 35, 45); GREEN = (25, 120, 70)
frases = {}
for l in open(LISTA):
    m = re.match(r'\|\s*(\d\d)\s*\|\s*([^|]+?)\s*\|', l)
    if m: frases[m.group(1)] = m.group(2)
def fnt(size, w=800):
    f = ImageFont.truetype(FB, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def wrap(d, txt, f, maxw):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines
def grad(im, top, h, a):
    g = Image.new('L', (1, 256))
    for i in range(256): g.putpixel((0, i), int(a * (1 - i / 255) ** 1.4) if top else int(a * (i / 255) ** 1.4))
    hh = int(H * h); ov = Image.new('RGBA', (W, hh), NAVY + (0,)); ov.putalpha(g.resize((W, hh)))
    im.alpha_composite(ov, (0, 0 if top else H - hh))
for n, frase in sorted(frases.items()):
    if ONLY and n not in ONLY: continue
    im = Image.open(f'{SRC}/n{n}.png').convert('RGB')
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - W) // 2; y = (im.height - H) // 2; im = im.crop((x, y, x + W, y + H)).convert('RGBA')
    grad(im, True, .30, 215); grad(im, False, .30, 225)
    d = ImageDraw.Draw(im)
    # cabecera: etiqueta de la serie
    f1 = fnt(40, 700); lab = 'COSAS DE CATRACHOS EN NAVIDAD'
    tw = d.textlength(lab, font=f1); pad = 28
    d.rounded_rectangle(((W - tw) / 2 - pad, 70, (W + tw) / 2 + pad, 140), 35, fill=RED)
    d.text((W / 2, 106), lab, font=f1, fill=CREAM, anchor='mm')
    # número
    d.text((W / 2, 215), f'#{int(n)}', font=fnt(80, 800), fill=GOLD, anchor='mm', stroke_width=6, stroke_fill=NAVY)
    # frase abajo
    size = 86
    while True:
        f2 = fnt(size, 800); lines = wrap(d, frase, f2, W - 140)
        if len(lines) <= 3 or size <= 60: break
        size -= 4
    lh = size * 1.08; y0 = 1585 - lh * (len(lines) - 1) / 2
    for i, ln in enumerate(lines):
        d.text((W / 2, y0 + i * lh), ln, font=f2, fill=CREAM, anchor='mm', stroke_width=9, stroke_fill=NAVY)
    # logo
    w = 260; l = LOGO.resize((w, int(LOGO.height * w / LOGO.width)))
    yl = H - l.height - 40
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 160), ((W - w) // 2 + 3, yl + 4), l.split()[3].filter(ImageFilter.GaussianBlur(6)))
    im.alpha_composite(sh); im.alpha_composite(l, ((W - w) // 2, yl))
    im.convert('RGB').save(f'{OUT}/Navidad_catracha_{n}.jpg', quality=92)
    print('ok', n, len(lines))
