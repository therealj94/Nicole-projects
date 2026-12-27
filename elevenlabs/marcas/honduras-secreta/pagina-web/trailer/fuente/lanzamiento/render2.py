# Montaje del tráiler Honduras Secreta: compone cada cuadro con numpy/cv2/PIL y lo manda a ffmpeg.
import numpy as np, cv2, subprocess, math, json, os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
# ---- bloque GIVEAWAY (editar aquí para cambiar nivel/fecha) ----
END = 79.6                          # inicio de la tarjeta final
TOTAL = float(os.environ.get('TOTAL', 86.7))
ONLY = os.environ.get('ONLY')  # "t0,t1" para renderizar un tramo
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/video.mp4'
FB = 'fonts/baloo2800.ttf'; FN = 'fonts/nunito900.ttf'
LOGO = '/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/img/logo.png'
COL = dict(g=(65, 146, 74), m=(203, 25, 78), o=(236, 122, 14), y=(246, 190, 0), b=(30, 88, 157), p=(138, 63, 168), c=(42, 159, 216))
STRIPES = [COL['g'], COL['m'], COL['o'], COL['y'], COL['b']]

def clamp(v, a=0., b=1.): return max(a, min(b, v))
def eo(t): t = clamp(t); return 1 - (1 - t) ** 3
def eio(t): t = clamp(t); return t * t * (3 - 2 * t)
def eback(t, s=1.7):
    t = clamp(t) - 1; return 1 + (s + 1) * t ** 3 + s * t ** 2

# ---------- lectores de video ----------
class Reader:
    def __init__(s, path, start=0., speed=1., size=(W, H), fit='cover'):
        s.path, s.start, s.speed, s.size = path, start, speed, size
        w, h = size
        vf = f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},"
        vf += (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}" if fit == 'cover' else f"scale={w}:{h}:flags=lanczos")
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               stdout=subprocess.PIPE, bufsize=10 ** 8)
        s.i, s.last = -1, None
    def get(s, k):
        k = max(0, k)
        while s.i < k:
            b = s.p.stdout.read(s.size[0] * s.size[1] * 3)
            if len(b) < s.size[0] * s.size[1] * 3: s.i = 10 ** 9; break
            s.last = np.frombuffer(b, np.uint8).reshape(s.size[1], s.size[0], 3); s.i += 1
        return s.last
    def close(s):
        try: s.p.kill()
        except Exception: pass

class Still:
    def __init__(s, path, size):
        im = Image.open(path).convert('RGB')
        s.img = np.array(im.resize(size, Image.LANCZOS))
    def get(s, k): return s.img
    def close(s): pass

READERS = {}
def reader(key, maker):
    if key not in READERS: READERS[key] = maker()
    return READERS[key]
def drop_readers(active):
    for k in list(READERS):
        if k not in active: READERS[k].close(); del READERS[k]

# ---------- utilidades de imagen ----------
def zoom(img, s, cx=.5, cy=.5):
    if abs(s - 1) < 1e-3: return img
    h, w = img.shape[:2]
    M = np.float32([[s, 0, (1 - s) * w * cx], [0, s, (1 - s) * h * cy]])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def over(dst, rgba, x, y, alpha=1.):
    """pega rgba (h,w,4 uint8) en dst con esquina en x,y"""
    h, w = rgba.shape[:2]; H_, W_ = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if x0 >= x1 or y0 >= y1: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = src[..., 3:4].astype(np.float32) / 255. * alpha
    d = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (d * (1 - a) + src[..., :3].astype(np.float32) * a).astype(np.uint8)

def transform_rgba(rgba, scale, ang, cx, cy):
    """rota/escala un rgba alrededor de su centro y lo coloca centrado en cx,cy; devuelve (img, x, y)"""
    h, w = rgba.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, scale)
    c, s_ = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * s_ + w * c) + 4, int(h * c + w * s_) + 4
    M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    pm = rgba.astype(np.float32); pm[..., :3] *= pm[..., 3:4] / 255.
    o = cv2.warpAffine(pm, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = o[..., 3:4]; rgb = np.where(a > 0, o[..., :3] * 255. / np.maximum(a, 1e-3), 0)
    out = np.concatenate([np.clip(rgb, 0, 255), a], 2).astype(np.uint8)
    return out, int(cx - nw / 2), int(cy - nh / 2)

def font(path, size): return ImageFont.truetype(path, size)

# ---------- textos ----------
_cache = {}
def pill(text, size=92, bg=COL['m'], fg=(255, 255, 255), padx=46, pady=18, sub=None, subsize=46, subbg=(255, 255, 255), subfg=None):
    key = ('pill', text, size, bg, sub)
    if key in _cache: return _cache[key]
    f = font(FB, size); lines = text.split('\n')
    bbs = [f.getbbox(l) for l in lines]; lw = [b[2] - b[0] for b in bbs]; lh = int(size * 1.02)
    w = max(lw) + padx * 2; h = lh * len(lines) + pady * 2
    sw = sh = 0
    if sub:
        fs = font(FN, subsize); sb = fs.getbbox(sub); sw = sb[2] - sb[0] + 56; sh = int(subsize * 1.45) + 10
    Wc = max(w, sw) + 60; Hc = h + (sh + 14 if sub else 0) + 60
    im = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0 = (Wc - w) // 2; y0 = 30
    sh_ = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh_)
    ds.rounded_rectangle((x0 + 6, y0 + 12, x0 + w + 6, y0 + h + 12), radius=h // 2 if len(lines) == 1 else 44, fill=(0, 0, 0, 110))
    if sub: ds.rounded_rectangle(((Wc - sw) // 2 + 4, y0 + h + 14 + 8, (Wc + sw) // 2 + 4, y0 + h + 14 + sh + 8), radius=sh // 2, fill=(0, 0, 0, 90))
    sh_ = sh_.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(sh_)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=h // 2 if len(lines) == 1 else 44, fill=bg + (255,), outline=(255, 255, 255, 255), width=7)
    for i, l in enumerate(lines):
        tx = x0 + (w - lw[i]) // 2 - bbs[i][0]; ty = y0 + pady + i * lh - int(size * 0.12)
        d.text((tx, ty + 4), l, font=f, fill=(0, 0, 0, 70)); d.text((tx, ty), l, font=f, fill=fg)
    if sub:
        sx0 = (Wc - sw) // 2; sy0 = y0 + h + 14
        d.rounded_rectangle((sx0, sy0, sx0 + sw, sy0 + sh), radius=sh // 2, fill=subbg + (255,))
        d.text((sx0 + 28 - sb[0], sy0 + (sh - subsize) // 2 - int(subsize * .18)), sub, font=fs, fill=(subfg or bg))
    arr = np.array(im); _cache[key] = arr; return arr

def subtitle_img(text):
    key = ('sub', text)
    if key in _cache: return _cache[key]
    f = font(FN, 54); maxw = 940
    words = text.split(); lines = []; cur = ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if f.getlength(t) > maxw and cur: lines.append(cur); cur = w_
        else: cur = t
    lines.append(cur)
    lh = 68; Wc = 1040; Hc = lh * len(lines) + 40
    im = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        lw = f.getlength(l); x = (Wc - lw) / 2; y = 14 + i * lh
        d.text((x, y), l, font=f, fill=(255, 255, 255), stroke_width=7, stroke_fill=(20, 16, 40))
    sh = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for i, l in enumerate(lines):
        lw = f.getlength(l); ds.text(((Wc - lw) / 2 + 3, 14 + i * lh + 6), l, font=f, fill=(0, 0, 0, 150), stroke_width=9, stroke_fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(6)); sh.alpha_composite(im)
    arr = np.array(sh); _cache[key] = arr; return arr

def plain_text(text, size, fg=(255, 255, 255), fontp=FN, stroke=0):
    key = ('pt', text, size, fg, stroke)
    if key in _cache: return _cache[key]
    f = font(fontp, size); bb = f.getbbox(text); w = bb[2] - bb[0] + 60; h = int(size * 1.5) + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((30 - bb[0] + 3, 20 + 5), text, font=f, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    d.text((30 - bb[0], 20), text, font=f, fill=fg, stroke_width=stroke, stroke_fill=(20, 16, 40))
    sh.alpha_composite(im); arr = np.array(sh); _cache[key] = arr; return arr

def place_anim(frame, rgba, cx, cy, t, t0, t1, ang=-2.5, kind='pop'):
    """entrada con rebote, salida rápida"""
    if t < t0 or t > t1: return
    a_in = clamp((t - t0) / .38); a_out = clamp((t1 - t) / .22)
    s = (0.2 + 0.8 * eback(a_in)) * (0.85 + 0.15 * a_out)
    alpha = clamp(a_in * 3) * a_out
    breath = 1 + 0.012 * math.sin((t - t0) * 3.2)
    img, x, y = transform_rgba(rgba, s * breath, ang + 4 * (1 - eo(a_in)), cx, cy + 40 * (1 - eo(a_in)))
    over(frame, img, x, y, alpha)

# ---------- teléfono ----------
SW, SH_ = 640, int(640 * 1992 / 1170)  # pantalla
BZ = 22; PR = 92
def phone_template():
    w, h = SW + BZ * 2, SH_ + BZ * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=PR, fill=(18, 18, 24, 255))
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=PR - 3, outline=(90, 90, 105, 255), width=3)
    m = Image.new('L', (SW, SH_), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, SW - 1, SH_ - 1), radius=PR - BZ, fill=255)
    return np.array(im), np.array(m)[..., None].astype(np.float32) / 255.
PHONE, SMASK = phone_template()
def phone_rgba(screen):
    ph = PHONE.copy()
    sc = cv2.resize(screen, (SW, SH_), interpolation=cv2.INTER_AREA) if screen.shape[1] != SW else screen
    reg = ph[BZ:BZ + SH_, BZ:BZ + SW]
    reg[..., :3] = (reg[..., :3] * (1 - SMASK) + sc * SMASK).astype(np.uint8)
    # brillo de vidrio
    g = np.linspace(0.10, 0, SH_)[:, None, None] * SMASK
    reg[..., :3] = np.clip(reg[..., :3] + 255 * g * 0.6, 0, 255).astype(np.uint8)
    # isla
    return ph

def shadow_under(frame, cx, cy, w, h, ang, alpha=.55):
    m = np.zeros((H // 4, W // 4), np.float32)
    box = cv2.boxPoints(((cx / 4 + 8, cy / 4 + 14), (w / 4, h / 4), -ang))
    cv2.fillPoly(m, [box.astype(np.int32)], 1.)
    m = cv2.GaussianBlur(m, (0, 0), 9); m = cv2.resize(m, (W, H))[..., None] * alpha
    frame[:] = (frame.astype(np.float32) * (1 - m)).astype(np.uint8)

# ---------- partículas ----------
class Sparks:
    def __init__(s, seed, n, t0, cx, cy, spread, life=1.6, cols=None, up=False, area=None):
        r = random.Random(seed); s.p = []
        for i in range(n):
            a = r.uniform(0, 2 * math.pi); v = r.uniform(.3, 1) * spread
            if area: x0, y0 = r.uniform(area[0], area[2]), r.uniform(area[1], area[3]); vx, vy = r.uniform(-30, 30), r.uniform(-140, -40)
            else: x0, y0 = cx, cy; vx, vy = math.cos(a) * v, math.sin(a) * v - (120 if up else 0)
            s.p.append((x0, y0, vx, vy, t0 + r.uniform(0, .35 if not area else life), r.uniform(5, 13), (cols or [(255, 240, 180)])[i % len(cols or [1])], r.uniform(.6, 1) * life))
    def draw(s, frame, t):
        lay = None
        for x0, y0, vx, vy, ts, sz, c, lf in s.p:
            u = t - ts
            if u < 0 or u > lf: continue
            k = u / lf; x = x0 + vx * u; y = y0 + vy * u + 120 * u * u
            a = (1 - k) * min(1, u * 8)
            if lay is None: lay = np.zeros_like(frame, np.float32)
            r_ = sz * (1 - .5 * k)
            cv2.circle(lay, (int(x), int(y)), int(r_ * 2.6), tuple(float(v) * a * .35 for v in c), -1, cv2.LINE_AA)
            cv2.line(lay, (int(x - r_ * 2.2), int(y)), (int(x + r_ * 2.2), int(y)), tuple(float(v) * a for v in c), 3, cv2.LINE_AA)
            cv2.line(lay, (int(x), int(y - r_ * 2.2)), (int(x), int(y + r_ * 2.2)), tuple(float(v) * a for v in c), 3, cv2.LINE_AA)
            cv2.circle(lay, (int(x), int(y)), max(2, int(r_ * .6)), tuple(255. * a for _ in c), -1, cv2.LINE_AA)
        if lay is not None:
            lay = cv2.GaussianBlur(lay, (0, 0), 1.2)
            frame[:] = np.clip(frame.astype(np.float32) + lay, 0, 255).astype(np.uint8)


logo_im = Image.open(LOGO).convert('RGBA')
def logo_rgba(width):
    """logo.png original, más saturado y con más contraste; contorno blanco fino + sombra oscura suave (sin placa blanca)"""
    key = ('logo', width)
    if key in _cache: return _cache[key]
    from PIL import ImageEnhance
    lw = width; lh = int(logo_im.height * lw / logo_im.width)
    lg = logo_im.resize((lw, lh), Image.LANCZOS)
    r, g, b, al = lg.split()
    rgb = Image.merge('RGB', (r, g, b))
    rgb = ImageEnhance.Color(rgb).enhance(1.45); rgb = ImageEnhance.Contrast(rgb).enhance(1.18)
    al = al.point(lambda v: min(255, int(v * 2.2)))           # bordes semitransparentes -> sólidos (no se lava con el fondo)
    lg = Image.merge('RGBA', (*rgb.split(), al))
    pad = 90; im = Image.new('RGBA', (lw + pad * 2, lh + pad * 2), (0, 0, 0, 0))
    m = Image.new('L', im.size, 0); m.paste(al.point(lambda v: 255 if v > 40 else 0), (pad, pad))
    shadow = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .75))
    sh = Image.new('RGBA', im.size, (25, 10, 45, 0)); sh.putalpha(shadow)
    im.alpha_composite(sh, (0, 10))
    outline = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2))
    ol = Image.new('RGBA', im.size, (255, 255, 255, 0)); ol.putalpha(outline)
    im.alpha_composite(ol); im.alpha_composite(lg, (pad, pad))
    arr = np.array(im); _cache[key] = arr; return arr

def logo_old(width):
    lw = width; lh = int(logo_im.height * lw / logo_im.width)
    lg = logo_im.resize((lw, lh), Image.LANCZOS)
    pad = 120; im = Image.new('RGBA', (lw + pad * 2, lh + pad * 2), (0, 0, 0, 0))
    a = Image.new('L', im.size, 0); a.paste(lg.split()[3].point(lambda v: 255 if v > 10 else 0), (pad, pad))
    a = a.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(26))
    glow = Image.new('RGBA', im.size, (255, 255, 255, 0)); glow.putalpha(a.point(lambda v: int(v * .92)))
    im.alpha_composite(glow); im.alpha_composite(lg, (pad, pad))
    return np.array(im)

def sky_dark(f, cy, strength):
    """oscurece suavemente el cielo justo detrás del logo"""
    yy_ = (np.arange(H)[:, None] - cy) / 260.; xx_ = (np.arange(W)[None, :] - W / 2) / 620.
    m = (np.exp(-(xx_ ** 2 + yy_ ** 2) * 1.6) * strength)[..., None]
    f[:] = (f.astype(np.float32) * (1 - m)).astype(np.uint8)

EMO = 'https://dummy'
def emoji(ch, size):
    key = ('emo', ch, size)
    if key in _cache: return _cache[key]
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((8, 8), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
    arr = np.array(im); _cache[key] = arr; return arr

def with_icon(rgba, icon, gap=14):
    key = ('wi', id(rgba), id(icon))
    if key in _cache: return _cache[key]
    h = max(rgba.shape[0], icon.shape[0]); w = rgba.shape[1] + icon.shape[1] + gap
    out = np.zeros((h, w, 4), np.uint8)
    over_rgba(out, icon, 0, (h - icon.shape[0]) // 2); over_rgba(out, rgba, icon.shape[1] + gap, (h - rgba.shape[0]) // 2)
    _cache[key] = out; return out

def over_rgba(dst, src, x, y):
    h, w = src.shape[:2]; a = src[..., 3:4].astype(np.float32) / 255.
    d = dst[y:y + h, x:x + w].astype(np.float32)
    rgb = d[..., :3] * (1 - a) + src[..., :3] * a; al = d[..., 3:4] * (1 - a) + 255 * a
    dst[y:y + h, x:x + w] = np.concatenate([rgb, al], 2).astype(np.uint8)

def calendar(day, month, label):
    key = ('cal', day, month, label)
    if key in _cache: return _cache[key]
    w, h = 300, 330; im = Image.new('RGBA', (w + 40, h + 50), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((26, 34, w + 26, h + 34), 36, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 36, fill=(255, 255, 255, 255), outline=(255, 255, 255, 255))
    d.rounded_rectangle((20, 20, w + 20, 120), 36, fill=COL['m'] + (255,)); d.rectangle((20, 80, w + 20, 120), fill=COL['m'] + (255,))
    for x in (95, w - 55): d.ellipse((x, 6, x + 26, 40), fill=(60, 60, 70, 255))
    fm = font(FB, 52); tw = fm.getlength(month); d.text((20 + (w - tw) / 2, 34), month, font=fm, fill=(255, 255, 255))
    fd = font(FB, 170); s_ = str(day); tw = fd.getlength(s_); d.text((20 + (w - tw) / 2, 92), s_, font=fd, fill=(40, 30, 70))
    fl = font(FN, 40); tw = fl.getlength(label); d.text((20 + (w - tw) / 2, h - 44), label, font=fl, fill=COL['m'])
    arr = np.array(im); _cache[key] = arr; return arr

def sponsor_chip():
    key = ('sponsor',)
    if key in _cache: return _cache[key]
    lg = Image.fromarray(logo_rgba(270)); lg = lg.crop(lg.getbbox())
    ft = font(FN, 42); txt = 'Patrocina:'; tw = int(ft.getlength(txt))
    w = 40 + tw + 20 + lg.width + 30; h = max(lg.height, 60) + 26
    im = Image.new('RGBA', (w + 30, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((18, 24, w + 18, h + 24), h // 2, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, w + 12, h + 12), h // 2, fill=(255, 255, 255, 250), outline=COL['y'] + (255,), width=5)
    d.text((12 + 40, 12 + (h - 42) // 2 - 8), txt, font=ft, fill=(60, 30, 90))
    im.alpha_composite(lg, (12 + 40 + tw + 20, 12 + (h - lg.height) // 2))
    arr = np.array(im); _cache[key] = arr; return arr


# ---------- transiciones ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
DIAG = (xx * 0.8 + (H - yy) * 0.45); DIAG = (DIAG - DIAG.min()) / (DIAG.max() - DIAG.min())
TD = .26
def wipe_in(frame, p):   # p 0->1 cubre
    for i, c in enumerate(STRIPES):
        e = eio(p) * (1.0 + .5) - i * .12
        m = DIAG < e
        frame[m] = c
def wipe_out(frame, p):  # p 0->1 descubre
    for i, c in reversed(list(enumerate(STRIPES))):
        e = eio(p) * 1.5 - (len(STRIPES) - 1 - i) * .12
        m = DIAG > e
        if i < len(STRIPES):
            pass
    out = frame
    for i, c in enumerate(STRIPES):
        e = eio(p) * 1.5 - (len(STRIPES) - 1 - i) * .12 - 0.0
        m = DIAG >= e
        out[m] = c
    return out

def flash(frame, a, warm=True):
    if a <= 0: return
    c = np.array((255, 246, 225) if warm else (255, 255, 255), np.float32)
    frame[:] = (frame.astype(np.float32) * (1 - a) + c * a).astype(np.uint8)


# ======================= TRÁILER DE LANZAMIENTO =======================
APP = '/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/'
INTRO = APP + 'video/intro.mp4'
V = 'v/'; C = 'cap/'
SCX = SW / 390.  # px de pantalla del teléfono por px CSS

# --- teléfono acostado (¡Cruzá!) ---
LSW, LSH = 972, int(972 * 390 / 844)
def phone_land_template():
    w, h = LSW + BZ * 2, LSH + BZ * 2; R = 70
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=R, fill=(18, 18, 24, 255))
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=R - 3, outline=(90, 90, 105, 255), width=3)
    m = Image.new('L', (LSW, LSH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, LSW - 1, LSH - 1), radius=R - BZ, fill=255)
    return np.array(im), np.array(m)[..., None].astype(np.float32) / 255.
LPHONE, LMASK = phone_land_template()
def phone_land_rgba(screen):
    ph = LPHONE.copy(); reg = ph[BZ:BZ + LSH, BZ:BZ + LSW]
    reg[..., :3] = (reg[..., :3] * (1 - LMASK) + screen * LMASK).astype(np.uint8)
    return ph

# --- toques (círculos donde toca el dedo) ---
TAPS = {}
def taps_of(name):
    if name not in TAPS:
        f = f'{C}{name}.taps.json'
        TAPS[name] = json.load(open(f)) if os.path.exists(f) else []
    return TAPS[name]
def draw_taps(img, name, frame_f, sx, sy):
    for n, x, y, kind in taps_of(name):
        age = (frame_f - n) / 30.
        if kind == 'drag':
            if 0 <= age < .12:
                cv2.circle(img, (int(x * sx), int(y * sy)), int(30 * sx / 1.64), (255, 255, 255), 3, cv2.LINE_AA)
            continue
        if not (0 <= age < .45): continue
        k = age / .45; r = int((14 + 34 * eo(k)) * sx / 1.64); a = 1 - k
        ov = img.copy()
        cv2.circle(ov, (int(x * sx), int(y * sy)), r, (255, 255, 255), max(2, int(6 * (1 - k))), cv2.LINE_AA)
        cv2.circle(ov, (int(x * sx), int(y * sy)), int(r * .45), (255, 255, 255), -1, cv2.LINE_AA)
        img[:] = cv2.addWeighted(ov, a * .75, img, 1 - a * .75, 0)

S = []
def clip(t0, t1, path, start=0., speed=1., z0=1.06, z1=1.0, cy=.5, tin='wipe', cx=.5):
    S.append(dict(t0=t0, t1=t1, kind='clip', path=path, start=start, speed=speed, z0=z0, z1=z1, cy=cy, cx=cx, tin=tin))
def phone(t0, t1, bg, screens, bgstart=0., tin='zoom', tint=COL['b'], land=False):
    S.append(dict(t0=t0, t1=t1, kind='phone', bg=bg, bgstart=bgstart, screens=screens, tin=tin, tint=tint, land=land))
# screens: (a, b, nombre_clip, inicio_s, velocidad)
clip(0.0, 2.7, INTRO, 0.25, 1.0, z0=1.25, z1=1.02, tin='flash', cx=.5)
clip(2.7, 5.3, INTRO, 5.2, 1.0, z0=1.0, z1=1.06, tin='flash', cx=.5)
clip(5.3, 6.8, V + 'v05.mp4', 0.3, 1.0, z0=1.10, z1=1.0)
phone(6.8, 12.2, V + 'v05.mp4', [(0, 2.2, 'tur', 0.7, 1.0), (2.2, 9, 'chat', 0.9, 1.6)], bgstart=1.5, tint=COL['g'])
phone(12.2, 16.0, V + 'vA.mp4', [(0, 1.2, 'feed', 0.4, 1.6), (1.2, 2.4, 'ward', 0.6, 2.0), (2.4, 9, 'box', 1.3, 2.2)], bgstart=0.5, tint=COL['m'])
phone(16.0, 20.6, V + 'vB.mp4', [(0, 1.6, 'sala', 0.3, 1.5), (1.6, 9, 'reto', 0.6, 1.6)], bgstart=0.0, tint=COL['g'], tin='wipe')
phone(20.6, 33.4, V + 'v01.mp4', [(0, 2.8, 'vuelo', 1.4, 2.0), (2.8, 3.7, 'vuelo', 9.4, 1.0), (3.7, 6.7, 'trivia', 1.6, 1.5),
                                  (6.7, 9.4, 'memoria', 1.3, 2.0), (9.4, 13, 'atrapa', 2.2, 1.5)], bgstart=0.0, tint=COL['b'], tin='zoom')
phone(33.4, 40.0, V + 'v03.mp4', [(0, 2.0, 'memoria', 7.9, 1.0), (2.0, 4.0, 'trivia', 0.25, 0.4), (4.0, 9, 'rank', 0.4, 1.0)], bgstart=0.5, tint=COL['m'], tin='wipe')
phone(40.0, 49.0, V + 'v06.mp4', [(0, 9, 'cruza', 0.5, 1.3)], bgstart=0.5, tint=COL['o'], tin='wipe', land=True)
phone(49.0, 61.2, V + 'v04.mp4', [(0, 5.0, 'wallet', 0.5, 1.15), (5.0, 7.1, 'shop', 2.6, 1.0), (7.1, 13, 'shop', 0.5, 0.17)], bgstart=0.3, tint=COL['p'], tin='wipe')
phone(61.2, 64.0, V + 'v05.mp4', [(0, 9, 'gw', 0.3, 1.0)], bgstart=0.0, tint=COL['c'], tin='zoom')
clip(64.0, 70.6, V + 'v05.mp4', 0.4, 0.8, z0=1.12, z1=1.02, cy=.45, tin='flash')
phone(70.6, 74.8, V + 'v03.mp4', [(0, 9, 'inv', 0.3, 0.9)], bgstart=2.0, tint=COL['g'], tin='wipe')
clip(74.8, 77.2, V + 'v08.mp4', 0.2, 1.0, z0=1.08, z1=1.0)
phone(77.2, END, V + 'v08.mp4', [(0, 9, 'lead', 0.9, 1.3)], bgstart=3.0, tint=COL['g'])
clip(END, TOTAL, V + 'v09.mp4', 0.0, 0.85, z0=1.0, z1=1.06, tin='flash')

TITLES = [  # (t0, t1, texto, color, sub)
    (0.25, 2.55, '¿LISTO?', COL['o'], None),
    (5.5, 8.9, 'DESCUBRE HONDURAS', COL['g'], 'Destinos · Hoteles · Tours'),
    (9.0, 12.05, 'COLMILLÍN, TU GUÍA', COL['p'], 'Pregúntale por chat o por voz'),
    (12.3, 13.35, 'CUÍDALO', COL['o'], 'Dale de comer y báñalo'),
    (13.45, 14.55, 'VÍSTELO', COL['c'], 'Sombreros, ropa y más'),
    (14.65, 15.9, 'CAJA MISTERIOSA', COL['m'], 'Premios para Colmillín'),
    (16.1, 17.5, 'SALA DE JUEGOS', COL['g'], '4 juegos de habilidad'),
    (17.7, 20.5, 'MODO RETO', COL['m'], 'Fácil · Medio · Hardcore'),
    (20.75, 24.25, 'VUELO', COL['g'], 'Toca para volar y esquiva'),
    (24.4, 27.25, 'TRIVIA', COL['m'], 'Responde bien y rápido'),
    (27.4, 29.95, 'MEMORIA', COL['b'], 'Encuentra las parejas'),
    (30.1, 33.3, 'ATRAPA', COL['o'], 'Atrapa comida, esquiva piedras'),
    (33.55, 36.3, 'GANA EL QUE\nJUEGA MEJOR', COL['m'], 'Aquí no gana la suerte'),
    (36.45, 39.9, 'SUPERA TU RÉCORD', COL['b'], 'Niveles · Récords · Rankings'),
    (40.15, 48.9, '¡NUEVO!\n¡CRUZÁ, COLMILLÍN!', COL['o'], 'Salta y decide cuándo Guardar'),
    (49.2, 53.9, 'DE TOKENS A CACAO', COL['p'], '10 tokens = 1 cacao'),
    (54.1, 56.0, 'PREMIOS DE VERDAD', COL['o'], 'Sticker 300 · Llavero 800 · Peluche 1500'),
    (56.1, 58.5, 'EL PREMIO ESTRELLA', COL['c'], '3000 cacao = 1 boleto'),
    (58.6, 61.05, 'MÁS BOLETOS,\nMÁS CHANCES', COL['m'], 'Sorteo del viaje a Roatán'),
    (61.35, 63.9, 'GIVEAWAY ROATÁN', COL['m'], 'Sorteo: 30 de enero'),
    (70.8, 74.7, 'INVITA AMIGOS', COL['g'], '10 amigos que juegan = 1 boleto'),
    (75.0, 77.1, '¿TIENES UN NEGOCIO?', COL['g'], None),
    (77.35, END - .05, 'SÚMATE COMO ALIADO', COL['m'], 'Hoteles · Tours · Restaurantes'),
]
ICONS = {'EL PREMIO ESTRELLA': '⭐', 'MÁS BOLETOS,\nMÁS CHANCES': '🎟️', 'SALA DE JUEGOS': '🎮', 'MODO RETO': '🎯', 'VUELO': '🦜', 'TRIVIA': '❓', 'MEMORIA': '🃏', 'ATRAPA': '🫓', 'INVITA AMIGOS': '🤝',
         'GIVEAWAY ROATÁN': '🏝️', 'PREMIOS DE VERDAD': '🎁', 'DE TOKENS A CACAO': '🔄', 'SUPERA TU RÉCORD': '🏆'}
GA0, GA1 = 64.0, 70.6

VO = json.load(open('vo_plan.json'))
SUBS = []
for v in VO:
    words = v['txt'].split(); chunks = []; cur = ''
    for w_ in words:
        t_ = (cur + ' ' + w_).strip()
        if len(t_) > 34 and cur: chunks.append(cur); cur = w_
        else: cur = t_
    chunks.append(cur)
    tot = sum(len(c) + 4 for c in chunks); a = v['t']; span = v['dur']
    for c in chunks:
        d = span * (len(c) + 4) / tot; SUBS.append((a, a + d, c)); a += d

SPARKS = [Sparks(1, 46, 2.72, 540, 560, 900, 1.8, [(255, 236, 160), (255, 255, 255), (255, 180, 90)]),
          Sparks(2, 40, END + .2, 540, 470, 850, 1.9, [(255, 236, 160), (255, 255, 255), (255, 170, 210)]),
          Sparks(3, 30, 40.05, 0, 0, 0, 2.0, [(255, 230, 160), (255, 255, 255)], area=(80, 300, 1000, 1700)),
          Sparks(4, 36, 54.1, 0, 0, 0, 2.4, [(255, 215, 90), (255, 250, 200)], area=(60, 200, 1020, 1500)),
          Sparks(6, 30, 56.1, 0, 0, 0, 2.4, [(255, 215, 90), (255, 255, 255), (120, 220, 255)], area=(40, 110, 1040, 470)),
          Sparks(5, 40, GA0 + .3, 0, 0, 0, 2.4, [(255, 215, 90), (255, 255, 255), (120, 220, 255)], area=(60, 150, 1020, 700))]

# ---------- render por segmento ----------
def seg_at(t):
    for i, s in enumerate(S):
        if s['t0'] <= t < s['t1']: return i, s
    return len(S) - 1, S[-1]

def screen_frame(seg, lt):
    land = seg['land']; size = (LSW, LSH) if land else (SW, SH_)
    for sc in seg['screens']:
        a, b, name, st, sp = sc
        if a <= lt < b or sc is seg['screens'][-1]:
            key = (id(seg), a)
            r = reader(key, lambda: Reader(f'{C}{name}.mp4', st, sp, size, fit='fill'))
            k = int((lt - a) * FPS); img = r.get(k).copy()
            ff = (st + (lt - a) * sp) * 30.
            draw_taps(img, name, ff, size[0] / (844. if land else 390.), size[1] / (390. if land else 664.))
            return img
    return None

def render_seg(i, seg, t):
    lt = t - seg['t0']; k = int(round(lt * FPS)); dur = seg['t1'] - seg['t0']
    if seg['kind'] == 'clip':
        r = reader(('c', i), lambda: Reader(seg['path'], seg['start'], seg['speed']))
        f = r.get(k).copy()
        u = lt / dur; z = seg['z0'] + (seg['z1'] - seg['z0']) * eo(u * 1.4) if seg['z0'] > seg['z1'] else seg['z0'] + (seg['z1'] - seg['z0']) * u
        return zoom(f, z, seg['cx'], seg['cy'])
    r = reader(('bg', i), lambda: Reader(seg['bg'], seg['bgstart'], 0.6, (W // 4, H // 4)))
    bg = r.get(k)
    bg = cv2.GaussianBlur(bg, (0, 0), 6); bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR)
    bg = zoom(bg, 1.12 + 0.05 * lt / dur)
    tint = np.array(seg['tint'], np.float32); yy = np.linspace(0, 1, H)[:, None, None]
    grad = tint * (0.55 + 0.45 * yy) + np.array([255, 240, 200], np.float32) * 0.18 * (1 - yy)
    f = np.clip(bg.astype(np.float32) * 0.42 + grad * 0.62, 0, 255).astype(np.uint8)
    scr = screen_frame(seg, lt)
    if seg['land']:
        ph = phone_land_rgba(scr); s = 0.62 + 0.38 * eback(lt / .6, 1.3)
        ang = 8 * (1 - eo(lt / .6)) + 1.2 * math.sin(lt * .8); cx = W / 2 + 6 * math.sin(lt * 1.1); cy = 1010 + 300 * (1 - eo(lt / .6)) + 8 * math.sin(lt * 1.7)
    else:
        ph = phone_rgba(scr); s = 0.62 + 0.42 * eback(lt / .6, 1.3)
        ang = -10 * (1 - eo(lt / .6)) + (-3 + 5 * lt / dur) * 0.6
        cx = W / 2 + 10 * math.sin(lt * 1.1); cy = 1085 + 360 * (1 - eo(lt / .6)) + 10 * math.sin(lt * 1.7)
    shadow_under(f, cx, cy, ph.shape[1] * s, ph.shape[0] * s, ang, .6)
    img, x, y = transform_rgba(ph, s, ang, cx, cy); over(f, img, x, y)
    return f

TALK_START = 0
def render(t):
    i, seg = seg_at(t); lt = t - seg['t0']
    f = render_seg(i, seg, t)
    nxt = S[i + 1] if i + 1 < len(S) else None
    if nxt is not None and seg['t1'] - t < TD:
        p = 1 - (seg['t1'] - t) / TD
        if nxt['tin'] == 'wipe': wipe_in(f, p)
        elif nxt['tin'] == 'zoom': f = zoom(f, 1 + .25 * p * p)
        elif nxt['tin'] == 'flash': flash(f, p ** 2 * .9)
    if i > 0 and lt < TD + .05:
        p = lt / TD
        if seg['tin'] == 'wipe': wipe_out(f, clamp(p))
        elif seg['tin'] == 'zoom': flash(f, (1 - clamp(p)) * .35, False)
        elif seg['tin'] == 'flash': flash(f, (1 - eo(clamp(lt / .45))) * .95)
    if i == 0: flash(f, (1 - eo(clamp(lt / .5))) * 1.0)
    return f

def chip(text, size=44, bg=(255, 255, 255), fg=(40, 30, 70), icon=None, border=None):
    key = ('chip', text, size, bg, fg, icon, border)
    if key in _cache: return _cache[key]
    f = font(FN, size); tw = int(f.getlength(text)); ic = emoji(icon, int(size * 1.15)) if icon else None
    iw = ic.shape[1] + 14 if ic is not None else 0
    w = tw + iw + 64; h = int(size * 1.75)
    im = Image.new('RGBA', (w + 40, h + 44), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((24, 30, w + 24, h + 30), h // 2, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), h // 2, fill=bg + (255,), outline=(border or (255, 255, 255)) + (255,), width=5)
    if ic is not None: im.alpha_composite(Image.fromarray(ic), (20 + 32, 20 + (h - ic.shape[0]) // 2))
    bb = f.getbbox(text); d.text((20 + 32 + iw, 20 + (h - (bb[3] - bb[1])) // 2 - bb[1]), text, font=f, fill=fg)
    arr = np.array(im); _cache[key] = arr; return arr

def giveaway(f, t):
    a, b = GA0, GA1; u = t - a
    g = (np.clip((np.arange(H) - 1380) / 420., 0, 1) ** 1.2 * .62 * clamp(u / .5))[:, None, None]
    f[:] = (f.astype(np.float32) * (1 - g)).astype(np.uint8)
    g2 = (np.clip((520 - np.arange(H)) / 420., 0, 1) * .35 * clamp(u / .5))[:, None, None]
    f[:] = (f.astype(np.float32) * (1 - g2)).astype(np.uint8)
    place_anim(f, with_icon(pill('GIVEAWAY', 92, COL['m']), emoji('🎁', 112)), W / 2, 170, t, a + .1, b - .05, ang=-3)
    place_anim(f, pill('VIAJE A ROATÁN', 84, COL['c']), W / 2, 330, t, a + .55, b - .05, ang=2)
    cal = calendar(30, 'ENERO', 'SORTEO')
    place_anim(f, cal, 215, 1712, t, a + 1.0, b - .05, ang=-4)
    items = [('Ferry ida y vuelta', '⛴️'), ('3 días y 2 noches de hotel', '🏨'), ('Desayuno incluido', '🍳'), ('Traslado al aeropuerto', '🚐')]
    for j, (tx, ic) in enumerate(items):
        place_anim(f, chip(tx, 38, icon=ic), 668, 1548 + j * 92, t, a + 1.4 + j * .35, b - .05, ang=0)
    place_anim(f, plain_text('Gratis, sin compra. Aplican bases.', 30, fg=(235, 235, 245), stroke=3), W / 2, 1900, t, a + 2.0, b - .05, ang=0)

def overlays(f, t):
    if 2.7 <= t < 5.35:
        u = t - 2.7; lg = logo_rgba(860); sky_dark(f, 600, .38 * clamp(u * 4) * clamp((5.35 - t) / .25))
        s = 0.25 + 0.75 * eback(u / .55, 1.9); a = clamp(u * 6) * clamp((5.35 - t) / .25)
        img, x, y = transform_rgba(lg, s * (1 + .03 * u), 0, W / 2, 560); over(f, img, x, y, a)
        if .55 < u < 1.25:
            g = (u - .55) / .7
            xs = np.arange(img.shape[1])[None, :] + np.arange(img.shape[0])[:, None] * .5
            cxb = -200 + g * (img.shape[1] + 400); band = np.exp(-((xs - cxb) / 60) ** 2) * (img[..., 3] / 255.)
            sub = f[max(0, y):y + img.shape[0], max(0, x):x + img.shape[1]].astype(np.float32)
            bb = band[max(0, -y):max(0, -y) + sub.shape[0], max(0, -x):max(0, -x) + sub.shape[1]][..., None]
            f[max(0, y):y + img.shape[0], max(0, x):x + img.shape[1]] = np.clip(sub + 255 * bb * .9 * a, 0, 255).astype(np.uint8)
        place_anim(f, pill('¡YA LLEGÓ LA APP!', 78, COL['m']), W / 2, 1640, t, 3.35, 5.3, ang=-3)
    if 43.4 <= t < 49.0:
        place_anim(f, chip('Juega con tokens, nunca con dinero real', 42, bg=(255, 246, 214), fg=(110, 60, 0), icon='✅', border=COL['y']), W / 2, 1395, t, 43.5, 48.95, ang=0)
    if GA0 <= t < GA1 + .05: giveaway(f, t)
    if t >= END:
        u = t - END
        dark = clamp(u / .8) * .35; m = (np.linspace(0, 1, H) ** 1.6)[:, None, None] * dark
        f[:] = (f.astype(np.float32) * (1 - m)).astype(np.uint8)
        sky_dark(f, 470, .38 * clamp((u - .1) * 4)); lg = logo_rgba(820); s = 0.3 + 0.7 * eback((u - .2) / .55, 1.8); a = clamp((u - .2) * 6)
        img, x, y = transform_rgba(lg, s, 0, W / 2, 470)
        if u > .2: over(f, img, x, y, a)
        place_anim(f, pill('Instálala gratis', 70, COL['m']), W / 2, 905, t, END + .7, TOTAL + 1, ang=-2)
        place_anim(f, pill('hondurassecreta.online', 76, (255, 255, 255), fg=COL['m']), W / 2, 1060, t, END + 1.1, TOTAL + 1, ang=0)
        place_anim(f, plain_text('Agrégala a tu pantalla de inicio', 48, stroke=5), W / 2, 1195, t, END + 1.7, TOTAL + 1, ang=0)
        fade = clamp((TOTAL - t) / .6)
        if fade < 1: f[:] = (f.astype(np.float32) * fade).astype(np.uint8)
    for (a, b, txt, col, sub) in TITLES:
        if a - .1 <= t <= b + .1:
            multi = '\n' in txt; ry = 250 if not multi else 285
            im_ = pill(txt, 86 if len(txt) < 20 else 74, col, sub=sub, subsize=44 if sub and len(sub) < 34 else 38)
            if txt in ICONS: im_ = with_icon(im_, emoji(ICONS[txt], 104))
            place_anim(f, im_, W / 2, ry, t, a, b)
    for sp in SPARKS: sp.draw(f, t)
    if not (GA0 <= t < GA1) and t < END:
        for (a, b, txt) in SUBS:
            if a <= t < b:
                im = subtitle_img(txt); al = clamp((t - a) / .08) * clamp((b - t) / .08 + .4)
                yb = 1790 if not (40.0 <= t < 49.0) else 1640
                over(f, im, (W - im.shape[1]) // 2, yb - im.shape[0] // 2, min(1, al)); break
    elif t >= END:
        for (a, b, txt) in SUBS:
            if a <= t < b:
                im = subtitle_img(txt); over(f, im, (W - im.shape[1]) // 2, 1640 - im.shape[0] // 2, min(1, clamp((t - a) / .08))); break
    return f

if __name__ == '__main__':
    t0, t1 = 0, TOTAL
    if ONLY: t0, t1 = map(float, ONLY.split(','))
    n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    if OUT.endswith('.jpg'):
        for k in range(n0, n1): fr = overlays(render(k / FPS), k / FPS)
        Image.fromarray(fr).save(OUT, quality=92); sys.exit()
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    last_seg = None
    for k in range(n0, n1):
        t = k / FPS; i, _ = seg_at(t)
        if i != last_seg:
            keep = set(x for x in READERS if (isinstance(x, tuple) and x[0] in ('c', 'bg') and x[1] in (i, i + 1)) or (isinstance(x, tuple) and isinstance(x[0], int) and x[0] == id(S[i])))
            drop_readers(keep); last_seg = i
        fr = overlays(render(t), t)
        enc.stdin.write(fr.tobytes())
        if k % 150 == 0: print(f'{t:.1f}s', flush=True)
    enc.stdin.close(); enc.wait()
