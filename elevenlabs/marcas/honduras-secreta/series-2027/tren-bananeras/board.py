import json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
random.seed(3); np.random.seed(3)
W, H = 540, 960
HEN = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/hen/'
FM = HEN + 'PermanentMarker.ttf'
FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'; FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
FR = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
def F(p, s): return ImageFont.truetype(p, s)
def paper(col, w=W, h=H, amt=10):
    a = np.full((h, w, 3), col, np.float32)
    n = np.random.normal(0, amt, (h // 3 + 1, w // 3 + 1)); n = np.kron(n, np.ones((3, 3)))[:h, :w]
    fib = np.random.normal(0, 4, (h, w))
    a += (n + fib)[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
def cut(base, poly_fn, col, sh=6, tex=8):
    """dibuja una pieza de papel recortado con sombra"""
    m = Image.new('L', base.size, 0); d = ImageDraw.Draw(m); poly_fn(d)
    # bordes irregulares
    m = m.filter(ImageFilter.GaussianBlur(0.8)).point(lambda v: 255 if v > 120 else 0)
    shadow = Image.new('RGBA', base.size, (40, 25, 10, 0)); s = m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.45))
    shadow.putalpha(ImageChops.offset(s, sh // 2, sh)); base.alpha_composite(shadow)
    p = paper(col, base.size[0], base.size[1], tex); p.putalpha(m); base.alpha_composite(p)
def tag(base, x, y, txt, col=(230, 70, 60), size=54, rot=-5):
    f = F(FM, size); tw = int(f.getlength(txt)) + 50; th = size + 36
    t = Image.new('RGBA', (tw + 20, th + 20), (0, 0, 0, 0)); tp = paper(col, tw, th, 8); t.paste(tp, (10, 10))
    ImageDraw.Draw(t).text((10 + tw / 2, 10 + th / 2), txt, font=f, fill=(255, 250, 235), anchor='mm')
    sh = Image.new('RGBA', t.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((14, 18, tw + 14, th + 18), fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(4)); sh.alpha_composite(t); t = sh.rotate(rot, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(t, (int(x - t.width / 2), int(y - t.height / 2)))
def arrow(d, pts, col=(255, 255, 255), w=5):
    d.line(pts, fill=col, width=w, joint='curve')
    (x1, y1), (x2, y2) = pts[-2], pts[-1]; a = math.atan2(y2 - y1, x2 - x1)
    for s in (2.6, -2.6): d.line([(x2, y2), (x2 - 18 * math.cos(a + s / 6), y2 - 18 * math.sin(a + s / 6))], fill=col, width=w)
def train(base, x, y, s=1.0, cars=2, load=True):
    def loco(d):
        d.rounded_rectangle((x, y - 70 * s, x + 110 * s, y), 10, fill=255); d.rectangle((x + 60 * s, y - 115 * s, x + 110 * s, y - 60 * s), fill=255)
        d.rectangle((x + 10 * s, y - 105 * s, x + 32 * s, y - 68 * s), fill=255)
    cut(base, loco, (40, 45, 60))
    d = ImageDraw.Draw(base); d.rectangle((x + 68 * s, y - 105 * s, x + 100 * s, y - 80 * s), fill=(250, 210, 90))
    for i in range(cars):
        cx = x - (i + 1) * 120 * s
        cut(base, lambda d, cx=cx: d.rectangle((cx, y - 55 * s, cx + 108 * s, y), fill=255), (180, 60, 45))
        if load:
            for k in range(4):
                bx = cx + 12 * s + k * 24 * s
                cut(base, lambda d, bx=bx: d.ellipse((bx, y - 85 * s, bx + 26 * s, y - 45 * s), fill=255), (90, 170, 60), 3)
    for i in range(cars * 2 + 2):
        wx = x + 85 * s - i * 60 * s
        cut(base, lambda d, wx=wx: d.ellipse((wx - 14 * s, y - 14 * s, wx + 14 * s, y + 14 * s), fill=255), (25, 25, 30), 3)
    # humo
    for k, r in enumerate([20, 28, 36]):
        sx = x + 21 * s - k * 30 * s; sy = y - 125 * s - k * 30 * s
        cut(base, lambda d, sx=sx, sy=sy, r=r: d.ellipse((sx - r * s, sy - r * s, sx + r * s, sy + r * s), fill=255), (245, 240, 230), 4)
def star(d, x, y, r, col=(240, 180, 60)):
    pts = [(x + (r if k % 2 == 0 else r * .42) * math.cos(-math.pi / 2 + k * math.pi / 5), y + (r if k % 2 == 0 else r * .42) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=col)
def person(d, x, y, s=1.0, arms=None):
    d.ellipse((x - 16 * s, y - 120 * s, x + 16 * s, y - 88 * s), fill=255)
    d.rounded_rectangle((x - 22 * s, y - 86 * s, x + 22 * s, y - 30 * s), 10, fill=255)
    d.rectangle((x - 18 * s, y - 34 * s, x - 4 * s, y), fill=255); d.rectangle((x + 4 * s, y - 34 * s, x + 18 * s, y), fill=255)
    d.ellipse((x - 30 * s, y - 132 * s, x + 30 * s, y - 112 * s), fill=255); d.ellipse((x - 14 * s, y - 142 * s, x + 14 * s, y - 116 * s), fill=255)
    if arms: d.line(arms, fill=255, width=int(12 * s))

# ---------- panel 1: transición Lucía -> papel
def p1():
    g = Image.open('/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/guanc/sf/g02.png').convert('RGBA')
    g = g.resize((W, int(g.height * W / g.width))).crop((0, 0, W, H))
    pap = paper((244, 232, 205)); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    # borde rasgado diagonal
    pts = [(W, 0)]; 
    for yy in range(0, H + 40, 40): pts.append((W * 0.45 + 60 * math.sin(yy / 90) + random.randint(-14, 14) + yy * 0.18, yy))
    pts += [(W, H)]; d.polygon(pts, fill=255)
    sh = m.filter(ImageFilter.GaussianBlur(7)); shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.putalpha(ImageChops.offset(sh, -8, 4).point(lambda v: int(v * .5)))
    g.alpha_composite(shadow); pap.putalpha(m); g.alpha_composite(pap)
    dd = ImageDraw.Draw(g)
    for k in range(5):
        y = 300 + k * 95; dd.line([(W * 0.62, y), (W - 30, y)], fill=(170, 150, 120), width=2)
    tag(g, 400, 230, '¿Y a dónde', (60, 120, 200), 34, 4); tag(g, 410, 300, 'iba el tren?', (60, 120, 200), 34, -3)
    for i, (sx, sy) in enumerate([(380, 470), (440, 560), (360, 640)]):
        star(dd, sx, sy, 18)
    return g
# ---------- panel 2: mapa
def p2():
    b = paper((150, 205, 225)); gj = json.load(open('../geo/hnd.json'))['features'][0]['geometry']['coordinates'][0]
    lo0, lo1, la0, la1 = -89.45, -83.05, 12.8, 16.3; sc = (W - 24) / (lo1 - lo0)
    P = lambda lo, la: (30 + (lo - lo0) * sc, 520 - (la - la1) * -sc * -1 + 0)
    def P(lo, la): return (12 + (lo - lo0) * sc, 330 + (la1 - la) * sc)
    poly = [P(lo, la) for lo, la in gj]
    cut(b, lambda d: d.polygon(poly, fill=255), (120, 185, 95), 8, 10)
    # montañas
    for mx, my in [(-87.3, 14.6), (-86.5, 14.3), (-88.3, 14.6)]:
        x, y = P(mx, my); cut(b, lambda d, x=x, y=y: d.polygon([(x - 30, y + 20), (x, y - 25), (x + 30, y + 20)], fill=255), (95, 150, 80), 4)
    d = ImageDraw.Draw(b)
    route = [(-87.94, 15.84), (-88.03, 15.50), (-87.96, 15.23)]
    rest = [(-87.96, 15.23), (-87.7, 14.6), (-87.55, 13.9), (-87.6, 13.35)]
    rp = [P(*q) for q in route]; d.line(rp, fill=(60, 35, 25), width=7)
    for i in range(len(rp) - 1):
        (x1, y1), (x2, y2) = rp[i], rp[i + 1]; L = math.hypot(x2 - x1, y2 - y1)
        for t in np.arange(0, L, 12):
            px, py = x1 + (x2 - x1) * t / L, y1 + (y2 - y1) * t / L; nx, ny = -(y2 - y1) / L, (x2 - x1) / L
            d.line([(px - nx * 8, py - ny * 8), (px + nx * 8, py + ny * 8)], fill=(60, 35, 25), width=2)
    qp = [P(*q) for q in rest]
    for i in range(len(qp) - 1):
        (x1, y1), (x2, y2) = qp[i], qp[i + 1]; L = math.hypot(x2 - x1, y2 - y1)
        for t in np.arange(0, L, 18):
            px, py = x1 + (x2 - x1) * t / L, y1 + (y2 - y1) * t / L; d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 255))
    x, y = qp[-1]; d.text((x + 14, y - 10), '?', font=F(FM, 56), fill=(255, 255, 255), stroke_width=3, stroke_fill=(60, 35, 25))
    for lbl, q, ox, oy in [('Puerto Cortés', (-87.94, 15.84), 14, -34), ('San Pedro Sula', (-88.03, 15.50), 16, -6)]:
        x, y = P(*q); d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(230, 70, 60), outline=(255, 255, 255), width=3)
        d.text((x + ox, y + oy), lbl, font=F(FB, 20), fill=(30, 25, 20), stroke_width=3, stroke_fill=(255, 255, 255))
    d.text((W / 2, 300), 'Mar Caribe', font=F(FB, 24), fill=(255, 255, 255), anchor='mm')
    d.text((150, P(-88, 12.9)[1] + 30), 'Océano Pacífico', font=F(FB, 24), fill=(255, 255, 255), anchor='mm')
    x, y = P(-85.9, 14.6); train(b, x, y, 0.4, 1, False)
    tag(b, 150, 150, '1853', (230, 70, 60), 70, -6); tag(b, 400, 175, '1870', (240, 160, 40), 52, 5)
    return b
# ---------- panel 3: fincas
def p3():
    b = paper((250, 225, 160))
    cut(b, lambda d: d.ellipse((330, 130, 470, 270), fill=255), (250, 190, 60), 6)
    for i, (yy, col) in enumerate([(430, (130, 180, 90)), (520, (100, 160, 70))]):
        cut(b, lambda d, yy=yy: d.polygon([(0, yy), (120, yy - 40), (260, yy - 10), (400, yy - 50), (540, yy - 20), (540, H), (0, H)], fill=255), col, 6)
    for r in range(2):
        for k in range(6):
            x = 20 + k * 95 + r * 45; y = 600 + r * 70
            def plant(d, x=x, y=y):
                d.polygon([(x - 7, y), (x - 4, y - 80), (x + 4, y - 80), (x + 7, y)], fill=255)
                for a, h in ((-1, 0), (1, 6), (-1, 22), (1, 26)):
                    d.polygon([(x, y - 80 + h), (x + a * 30, y - 112 + h), (x + a * 62, y - 92 + h), (x + a * 58, y - 78 + h), (x + a * 22, y - 72 + h)], fill=255)
                d.polygon([(x - 6, y - 80), (x, y - 122), (x + 6, y - 80)], fill=255)
            cut(b, plant, (60, 130, 50) if r else (80, 150, 60), 4)
    cut(b, lambda d: d.rectangle((0, 790, W, 830), fill=255), (110, 80, 55), 4)
    d = ImageDraw.Draw(b)
    for k in range(0, W, 30): d.rectangle((k, 784, k + 14, 834), fill=(80, 55, 35))
    d.line([(0, 792), (W, 792)], fill=(70, 70, 80), width=4); d.line([(0, 822), (W, 822)], fill=(70, 70, 80), width=4)
    train(b, 330, 805, 0.75, 2, True)
    arrow(d, [(60, 880), (200, 880)], (255, 255, 255), 5); arrow(d, [(80, 905), (170, 905)], (255, 255, 255), 3)
    tag(b, 150, 220, 'Costa norte', (60, 120, 200), 42, -4)
    return b
# ---------- panel 4: puerto
def p4():
    b = paper((170, 215, 235))
    cut(b, lambda d: d.ellipse((60, 120, 170, 230), fill=255), (250, 200, 70), 5)
    def ship(d):
        d.polygon([(250, 560), (530, 560), (500, 640), (280, 640)], fill=255); d.rectangle((330, 480, 460, 560), fill=255); d.rectangle((370, 420, 400, 480), fill=255)
    cut(b, ship, (235, 235, 240), 7)
    d = ImageDraw.Draw(b)
    for k in range(4): d.ellipse((345 + k * 30, 505, 365 + k * 30, 525), fill=(90, 130, 170))
    cut(b, lambda d: d.rectangle((365, 410, 405, 425), fill=255), (230, 70, 60), 3)
    for i, col in enumerate([(70, 140, 200), (50, 115, 180), (35, 95, 160)]):
        y = 620 + i * 60
        cut(b, lambda d, y=y: d.polygon([(0, y)] + [(x, y + 18 * math.sin(x / 40 + i)) for x in range(0, W + 20, 20)] + [(W, H), (0, H)], fill=255), col, 5)
    cut(b, lambda d: d.rectangle((0, 600, 230, 640), fill=255), (150, 105, 65), 5)
    d = ImageDraw.Draw(b)
    for k in range(0, 230, 46): d.rectangle((k + 8, 640, k + 22, 760), fill=(110, 75, 45))
    train(b, 140, 600, 0.55, 1, True)
    pts = [(150, 520), (220, 400), (300, 380), (360, 470)]
    for t in np.linspace(0, 1, 5):
        x = (1 - t) ** 3 * pts[0][0] + 3 * (1 - t) ** 2 * t * pts[1][0] + 3 * (1 - t) * t ** 2 * pts[2][0] + t ** 3 * pts[3][0]
        y = (1 - t) ** 3 * pts[0][1] + 3 * (1 - t) ** 2 * t * pts[1][1] + 3 * (1 - t) * t ** 2 * pts[2][1] + t ** 3 * pts[3][1]
        cut(b, lambda d, x=x, y=y: d.ellipse((x - 14, y - 18, x + 14, y + 18), fill=255), (95, 170, 60), 3)
    d = ImageDraw.Draw(b)
    for k in range(4): d.arc((180 + k * 40, 370, 260 + k * 40, 470), 200, 250, fill=(255, 255, 255), width=3)
    tag(b, 380, 300, '¡Al barco!', (240, 160, 40), 44, 5)
    return b
# ---------- panel 5: 1954
def p5():
    b = paper((250, 200, 140))
    for i, (r, col) in enumerate([(330, (250, 170, 90)), (250, (250, 145, 70)), (170, (245, 120, 55))]):
        cut(b, lambda d, r=r: d.ellipse((W / 2 - r, 560 - r, W / 2 + r, 560 + r), fill=255), col, 4)
    cut(b, lambda d: d.rectangle((0, 620, W, H), fill=255), (110, 150, 80), 6)
    xs = [60, 140, 220, 300, 380, 460]
    def crowd(d):
        for i, x in enumerate(xs):
            person(d, x, 640, 0.95)
            if i < len(xs) - 1:
                m = (x + xs[i + 1]) / 2; d.line([(x + 18, 562), (m, 600), (xs[i + 1] - 18, 562)], fill=255, width=10, joint='curve')
    cut(b, crowd, (50, 35, 45), 7)
    tag(b, W / 2, 180, '1954', (230, 70, 60), 80, -4)
    tag(b, W / 2, 300, '¡Unidos!', (60, 120, 200), 46, 3)
    return b
# ---------- panel 6: Código 1959
def p6():
    b = paper((230, 220, 245))
    def doc(d): d.rounded_rectangle((90, 230, 450, 700), 14, fill=255)
    cut(b, doc, (252, 248, 235), 9, 5)
    d = ImageDraw.Draw(b)
    d.text((W / 2, 300), 'Código del', font=F(FM, 38), fill=(40, 40, 70), anchor='mm'); d.text((W / 2, 345), 'Trabajo', font=F(FM, 46), fill=(40, 40, 70), anchor='mm')
    for k in range(5):
        y = 420 + k * 55; d.rounded_rectangle((125, y - 16, 157, y + 16), 6, outline=(60, 160, 90), width=4)
        d.line([(131, y), (140, y + 10), (154, y - 10)], fill=(60, 160, 90), width=5); d.line([(180, y), (410, y)], fill=(170, 165, 180), width=6)
    tag(b, 420, 230, '1959', (240, 160, 40), 56, 8)
    def crowd(d):
        for i, x in enumerate([70, 150, 390, 470]): person(d, x, 880, 0.8)
    cut(b, crowd, (60, 45, 70), 6)
    for sx, sy in [(60, 160), (480, 120), (480, 760), (60, 720)]: star(d, sx, sy, 16)
    return b

PANELS = [
 (p1, '0:00 – 0:03', 'Transición', 'Lucía cierra los ojos: el video en 3D se rasga como una hoja y aparece su cuaderno de papel.', '"¿Y este tren a dónde iba?"'),
 (p2, '0:03 – 0:10', 'El sueño de 1853', 'Mapa real de Honduras. La vía se dibuja desde Puerto Cortés, el trencito avanza y el camino al Pacífico queda en puntitos con un "?".', '"Desde 1853 Honduras soñó con un tren de mar a mar… pero nunca llegó al Pacífico."'),
 (p3, '0:10 – 0:16', 'Las bananeras', 'Capas de papel con movimiento (parallax): las matas pasan, el tren cruza cargado de racimos y el sol rebota.', '"Las compañías bananeras construyeron vías por toda la costa norte."'),
 (p4, '0:16 – 0:22', 'Del tren al barco', 'Los racimos saltan uno a uno del vagón al barco; las olas de papel se mecen y el barco se aleja.', '"El tren llevaba el banano a los puertos… y en barco a otros países."'),
 (p5, '0:22 – 0:28', '1954: unidos', 'Las siluetas aparecen una por una y se toman de las manos; el sol crece detrás. Momento pacífico.', '"En 1954 miles de trabajadores se unieron y pidieron mejores condiciones."'),
 (p6, '0:28 – 0:34', 'Código del Trabajo', 'El documento se despliega y las casillas se marcan con un check, una por una. Luego el papel se rasga de vuelta al 3D.', '"Gracias a ellos, muchos derechos quedaron en el Código del Trabajo."'),
]
for i, (fn, *_r) in enumerate(PANELS): fn().convert('RGB').save(f'panel_{i + 1}.png')
# --- board
PW, PH = 360, 640; M = 40; cols = 3; rows = 2; CAPH = 250
BW = M + cols * (PW + M); BH = 230 + rows * (PH + CAPH + M) + 140
B = paper((246, 240, 228), BW, BH, 6).convert('RGB'); d = ImageDraw.Draw(B)
d.text((M, 50), 'El tren de las bananeras', font=F(FM, 64), fill=(40, 30, 60))
d.text((M, 140), 'Board de motion graphics · estilo papel recortado · "lo que imaginan los niños"', font=F(FB, 28), fill=(110, 90, 80))
def wrap(t, f, w):
    out, line = [], ''
    for wd in t.split():
        if f.getlength(line + ' ' + wd) > w and line: out.append(line); line = wd
        else: line = (line + ' ' + wd).strip()
    out.append(line); return out
for i, (fn, tm, ti, mv, vo) in enumerate(PANELS):
    r, c = divmod(i, cols); x = M + c * (PW + M); y = 220 + r * (PH + CAPH + M)
    im = Image.open(f'panel_{i + 1}.png').resize((PW, PH))
    sh = Image.new('RGBA', (PW + 30, PH + 30), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((10, 14, PW + 14, PH + 18), fill=(0, 0, 0, 80)); sh = sh.filter(ImageFilter.GaussianBlur(6))
    B.paste(sh, (x - 10, y - 10), sh); B.paste(im, (x, y))
    d.ellipse((x - 18, y - 18, x + 34, y + 34), fill=(230, 70, 60)); d.text((x + 8, y + 8), str(i + 1), font=F(FX, 30), fill='white', anchor='mm')
    yy = y + PH + 16; d.text((x, yy), f'{tm}  ·  {ti}', font=F(FX, 24), fill=(40, 30, 60)); yy += 38
    for ln in wrap(mv, F(FR, 20), PW): d.text((x, yy), ln, font=F(FR, 20), fill=(80, 70, 70)); yy += 26
    yy += 8
    for ln in wrap(vo, F(FB, 20), PW): d.text((x, yy), ln, font=F(FB, 20), fill=(46, 140, 150)); yy += 26
yy = BH - 120
for ln in wrap('Las escenas del museo (1, 2, 8 y 9) siguen en 3D con Kling. Esta parte (unos 30 s) se anima por código a partir de piezas sueltas, sin costo de Kling. Este es un boceto para mostrar la idea: las piezas finales se ilustran con Seedream en este mismo estilo.', F(FR, 24), BW - 2 * M):
    d.text((M, yy), ln, font=F(FR, 24), fill=(110, 90, 80)); yy += 32
B.save('Tren_board_motion_graphics.jpg', quality=90); B.save('Tren_board_motion_graphics.pdf', resolution=150)
print(B.size)
