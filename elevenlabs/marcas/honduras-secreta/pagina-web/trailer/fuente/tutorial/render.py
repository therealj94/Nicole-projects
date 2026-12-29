# Tutorial "Cómo participar por el viaje a Roatán" (TikTok 9:16).
# Montaje POR SEGMENTOS: cada segmento se renderiza a seg/NN_nombre.mp4 (+ .wav con voz y efectos).
# final.py une los segmentos en orden, agrega la música y saca las versiones finales.
# Para insertar un segmento nuevo (p. ej. "nuevas formas de ganar boletos") basta con agregarlo a SEGS
# en el lugar marcado "RANURA" y correr:  python3 render.py <nombre>  y luego  python3 final.py
import numpy as np, cv2, subprocess, json, os, sys, re, math, unicodedata
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
# Zona segura de TikTok: nada importante en el 12 % de arriba, el 20 % de abajo ni en los 140 px de la derecha
SX0, SX1, SY0, SY1 = 40, 940, 232, 1530
CX = (SX0 + SX1) // 2
FB, FN, FE = 'fonts/baloo2800.ttf', 'fonts/nunito900.ttf', 'fonts/NotoColorEmoji.ttf'
LOGO = '/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/img/logo.png'
APPSND = '/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/snd/'
COL = dict(g=(65, 146, 74), m=(203, 25, 78), o=(236, 122, 14), y=(246, 190, 0), b=(30, 88, 157), p=(138, 63, 168), c=(18, 150, 200), w=(255, 255, 255), k=(25, 20, 40))
VO = {x['k']: x for x in json.load(open('lines.json'))}
NTEMPO = 1.10                          # la narradora se acelera un poco para el ritmo de TikTok
def vofile(k): return f'vo_f/{k}.wav'
def vodur(k):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vofile(k)], capture_output=True, text=True).stdout)
def prep_vo():
    os.makedirs('vo_f', exist_ok=True)
    for k, x in VO.items():
        if os.path.exists(vofile(k)) and os.path.getmtime(vofile(k)) > os.path.getmtime(f'vo/{k}.mp3'): continue
        af = f'atempo={NTEMPO}' if x['v'] == 'N' else 'anull'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'vo/{k}.mp3', '-af', af, '-ac', '1', '-ar', '48000', vofile(k)], check=True)

def clamp(v, a=0., b=1.): return max(a, min(b, v))
def eo(t): t = clamp(t); return 1 - (1 - t) ** 3
def eio(t): t = clamp(t); return t * t * (3 - 2 * t)
def eback(t, s=1.7): t = clamp(t) - 1; return 1 + (s + 1) * t ** 3 + s * t ** 2

# ---------------- lectura de video ----------------
class Reader:
    def __init__(s, path, start=0., speed=1., size=(W, H), fit='cover'):
        w, h = size; s.size = size
        vf = f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},"
        vf += (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}" if fit == 'cover' else f"scale={w}:{h}:flags=lanczos")
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        s.i, s.last = -1, None
    def get(s, k):
        k = max(0, k); n = s.size[0] * s.size[1] * 3
        while s.i < k:
            b = s.p.stdout.read(n)
            if len(b) < n: s.i = 10 ** 9; break
            s.last = np.frombuffer(b, np.uint8).reshape(s.size[1], s.size[0], 3); s.i += 1
        return s.last
    def close(s):
        try: s.p.kill()
        except Exception: pass
def clipdur(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout)

def over(dst, rgba, x, y, alpha=1.):
    h, w = rgba.shape[:2]; H_, W_ = dst.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if x0 >= x1 or y0 >= y1 or alpha <= 0: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = src[..., 3:4].astype(np.float32) / 255. * alpha
    d = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (d * (1 - a) + src[..., :3].astype(np.float32) * a).astype(np.uint8)
def scaled(rgba, s):
    if abs(s - 1) < 1e-3: return rgba
    h, w = rgba.shape[:2]; return cv2.resize(rgba, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_LINEAR)
def over_c(dst, rgba, cx, cy, s=1., alpha=1.):
    im = scaled(rgba, s); h, w = im.shape[:2]; over(dst, im, cx - w / 2, cy - h / 2, alpha)

# ---------------- texto con emoji ----------------
_c = {}
def font(p, s):
    k = (p, s)
    if k not in _c: _c[k] = ImageFont.truetype(p, s)
    return _c[k]
def is_emo(ch): return ord(ch) >= 0x1F000 or ch in '⛴⏳✅✍⚠⭐☀✨▶⛵' or unicodedata.category(ch) == 'So'
def emoji(ch, size):
    k = ('e', ch, size)
    if k in _c: return _c[k]
    im = Image.new('RGBA', (180, 180), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), ch, font=font(FE, 109), embedded_color=True)
    bb = im.getbbox(); im = im.crop(bb) if bb else im
    im = im.resize((size, int(size * im.height / max(1, im.width))), Image.LANCZOS); _c[k] = im; return im
def runs(t):
    out = []; t = t.replace('\ufe0f', '')
    for ch in t:
        e = is_emo(ch)
        if out and out[-1][0] == e and not e: out[-1][1] += ch
        else: out.append([e, ch])
    return out
def text_img(t, fp, size, fill=(255, 255, 255), stroke=0, scol=(0, 0, 0)):
    """una línea de texto (con emoji a color) -> RGBA PIL"""
    f = font(fp, size); R = runs(t); parts = []; wsum = 0
    asc, desc = f.getmetrics(); hh = asc + desc + stroke * 2
    for e, s in R:
        if e: im = emoji(s, int(size * .95)); parts.append(('e', im, im.width + int(size * .12)))
        else:
            w = int(f.getlength(s)) + stroke * 2; parts.append(('t', s, w))
        wsum += parts[-1][2]
    im = Image.new('RGBA', (max(1, wsum + 4), hh + 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 0
    for k, v, w in parts:
        if k == 'e': im.alpha_composite(v, (x + int(size * .06), max(0, int((hh - v.height) / 2) + 2)))
        else: d.text((x + stroke, stroke), v, font=f, fill=fill, stroke_width=stroke, stroke_fill=scol)
        x += w
    return im
def wrap(t, fp, size, maxw):
    words = t.split(); lines = []; cur = ''
    for w_ in words:
        nt = (cur + ' ' + w_).strip()
        if cur and text_img(nt, fp, size).width > maxw: lines.append(cur); cur = w_
        else: cur = nt
    if cur: lines.append(cur)
    return lines
def pill(t, bg, fg=(255, 255, 255), size=58, fp=FB, pad=(34, 14), maxw=860, border=(255, 255, 255), bw=6, radius=None, tilt=0):
    k = ('pill', t, bg, fg, size, fp, pad, maxw, border, bw, tilt)
    if k in _c: return _c[k]
    lines = wrap(t, fp, size, maxw - pad[0] * 2); ims = [text_img(l, fp, size, fg) for l in lines]
    tw = max(i.width for i in ims); lh = ims[0].height; th = lh * len(ims) - int(size * .12) * (len(ims) - 1)
    w, h = tw + pad[0] * 2, th + pad[1] * 2; r = radius if radius is not None else min(h // 2, 44)
    m = 24; im = Image.new('RGBA', (w + m * 2, h + m * 2), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((m, m + 8, m + w, m + h + 8), r, fill=120); sh = sh.filter(ImageFilter.GaussianBlur(9))
    s2 = Image.new('RGBA', im.size, (10, 5, 30, 0)); s2.putalpha(sh); im.alpha_composite(s2)
    d = ImageDraw.Draw(im); d.rounded_rectangle((m, m, m + w, m + h), r, fill=bg + (255,), outline=border + (255,) if border else None, width=bw if border else 0)
    y = m + pad[1] - int(size * .08)
    for i in ims: im.alpha_composite(i, (m + (w - i.width) // 2, y)); y += lh - int(size * .12)
    if tilt: im = im.rotate(tilt, resample=Image.BICUBIC, expand=True)
    a = np.array(im); _c[k] = a; return a

# ---------------- logo ----------------
def logo_rgba(width):
    k = ('logo', width)
    if k in _c: return _c[k]
    from PIL import ImageEnhance
    lg0 = Image.open(LOGO).convert('RGBA'); lw = width; lh = int(lg0.height * lw / lg0.width)
    lg = lg0.resize((lw, lh), Image.LANCZOS); r, g, b, al = lg.split()
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(Image.merge('RGB', (r, g, b))).enhance(1.4)).enhance(1.15)
    al = al.point(lambda v: min(255, int(v * 2.2))); lg = Image.merge('RGBA', (*rgb.split(), al))
    pad = 60; im = Image.new('RGBA', (lw + pad * 2, lh + pad * 2), (0, 0, 0, 0))
    m = Image.new('L', im.size, 0); m.paste(al.point(lambda v: 255 if v > 40 else 0), (pad, pad))
    sh = Image.new('RGBA', im.size, (25, 10, 45, 0)); sh.putalpha(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .7)))
    im.alpha_composite(sh, (0, 8)); ol = Image.new('RGBA', im.size, (255, 255, 255, 0)); ol.putalpha(m.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(1.2)))
    im.alpha_composite(ol); im.alpha_composite(lg, (pad, pad)); a = np.array(im); _c[k] = a; return a

# ---------------- teléfono ----------------
PH = 960                                     # alto de la pantalla del teléfono (vertical)
def phone_geom(land):
    if land: sw = 880; sh = int(sw * 780 / 1688); return sw, sh, CX - sw // 2, 900 - sh // 2
    sh = PH; sw = int(sh * 780 / 1328); return sw, sh, CX - sw // 2, 446
def phone_frame(sw, sh):
    k = ('pf', sw, sh)
    if k in _c: return _c[k]
    b = 16; r = 52; m = 40; w, h = sw + b * 2, sh + b * 2
    im = Image.new('RGBA', (w + m * 2, h + m * 2), (0, 0, 0, 0))
    s = Image.new('L', im.size, 0); ImageDraw.Draw(s).rounded_rectangle((m, m + 18, m + w, m + h + 18), r + b, fill=150); s = s.filter(ImageFilter.GaussianBlur(22))
    s2 = Image.new('RGBA', im.size, (5, 0, 20, 0)); s2.putalpha(s); im.alpha_composite(s2)
    d = ImageDraw.Draw(im); d.rounded_rectangle((m, m, m + w, m + h), r + b, fill=(22, 22, 30, 255), outline=(90, 90, 110, 255), width=3)
    d.rounded_rectangle((m + b, m + b, m + b + sw, m + b + sh), r, fill=(0, 0, 0, 0))
    hole = Image.new('L', im.size, 255); ImageDraw.Draw(hole).rounded_rectangle((m + b, m + b, m + b + sw, m + b + sh), r, fill=0)
    a = np.array(im); a[..., 3] = np.minimum(a[..., 3], np.array(hole)); mask = 255 - np.array(hole)[m + b:m + b + sh, m + b:m + b + sw]
    _c[k] = (a, mask, m + b); return _c[k]

def arrow_img(size=150, ang=0):
    k = ('arr', size, int(ang))
    if k in _c: return _c[k]
    im = Image.new('RGBA', (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size
    # flecha apuntando hacia la derecha (la punta en el borde derecho del centro)
    pts = [(c - size * .9, c - size * .16), (c + size * .05, c - size * .16), (c + size * .05, c - size * .42), (c + size * .9, c), (c + size * .05, c + size * .42), (c + size * .05, c + size * .16), (c - size * .9, c + size * .16)]
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).polygon([(x + 4, y + 8) for x, y in pts], fill=140); sh = sh.filter(ImageFilter.GaussianBlur(6))
    s2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); s2.putalpha(sh); im.alpha_composite(s2)
    d.polygon(pts, fill=(255, 205, 0, 255), outline=(255, 255, 255, 255), width=9)
    im = im.rotate(ang, resample=Image.BICUBIC); a = np.array(im); _c[k] = a; return a
def ring(dst, x, y, t, col=(255, 230, 0)):
    """círculo que se expande en un toque (t de 0 a 1)"""
    if not 0 <= t <= 1: return
    r = int(28 + 60 * eo(t)); a = (1 - t)
    lay = dst[max(0, y - r - 8):y + r + 8, max(0, x - r - 8):x + r + 8].copy()
    ov = lay.copy(); cv2.circle(ov, (x - max(0, x - r - 8), y - max(0, y - r - 8)), r, col, 9, cv2.LINE_AA)
    cv2.circle(ov, (x - max(0, x - r - 8), y - max(0, y - r - 8)), max(6, int(22 * (1 - t))), (255, 255, 255), -1, cv2.LINE_AA)
    dst[max(0, y - r - 8):y + r + 8, max(0, x - r - 8):x + r + 8] = cv2.addWeighted(ov, a * .9, lay, 1 - a * .9, 0)
def hl_circle(dst, x, y, t, r=70):
    """círculo que marca un elemento (aparece y late)"""
    if t < 0: return
    a = clamp(t / .25); rr = int(r * (1 + .06 * math.sin(t * 9)) * (.7 + .3 * eo(t / .3)))
    lay = dst.copy(); cv2.circle(lay, (x, y), rr, (255, 210, 0), 10, cv2.LINE_AA); cv2.circle(lay, (x, y), rr + 7, (255, 255, 255), 4, cv2.LINE_AA)
    dst[:] = cv2.addWeighted(lay, a, dst, 1 - a, 0)

# ---------------- subtítulos ----------------
def clean(t): return re.sub(r'\[[^\]]*\]\s*', '', t).replace('hondurassecreta punto online', 'hondurassecreta.online').replace('…', '… ').replace('  ', ' ').strip()
def chunks(t, n=30):
    words = clean(t).split(); out = []; cur = ''
    for w_ in words:
        if cur and len(cur) + 1 + len(w_) > n: out.append(cur); cur = w_
        else: cur = (cur + ' ' + w_).strip()
        if cur.endswith(('.', '?', '!', ':')) and len(cur) > 12: out.append(cur); cur = ''
    if cur: out.append(cur)
    return out
def sub_img(t, colm=False):
    k = ('sub', t, colm)
    if k in _c: return _c[k]
    size = 52; lines = wrap(t, FN, size, 840); ims = [text_img(l, FN, size, (255, 236, 90) if colm else (255, 255, 255), stroke=6, scol=(20, 10, 35)) for l in lines]
    w = max(i.width for i in ims); h = sum(i.height for i in ims) - 6 * (len(ims) - 1)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for i in ims: im.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height - 6
    a = np.array(im); _c[k] = a; return a

# ---------------- definición del montaje ----------------
CAP = 'cap/'; GEN = 'gen/'
def taps(name):
    f = f'{CAP}{name}.taps.json'
    return [t for t in json.load(open(f)) if t[3] != 'drag'] if os.path.exists(f) else []

def seg_gancho():
    return dict(name='gancho', beats=[('n01', .10, .25), ('c01', .0, .45)],
        bg=('A_llegada', 0.0, 5.0),
        chips=[(0.0, 'b1', '¿Quieres ganarte un viaje a Roatán? 🏝️', COL['m'], 1235, 66, 'big'),
               (0.35, 99, '🎁 Sorteo: 30 de enero', COL['c'], 290, 52, 'chip'),
               ('b1', 99, '¡Te enseño paso a paso! 👇', COL['o'], 1300, 60, 'big')],
        sfx=[(0.0, 'au/impact.mp3', .7), (0.05, APPSND + 'pet/sparkle1.mp3', .6)], tin='none')
def seg_trans(i):
    return dict(name=f'trans{i}', beats=[(None, 0.7, 0)], bg=('E_trans', 0.3, 2.3), sfx=[(0.0, 'au/whoosh1.mp3' if i % 2 else 'au/whoosh2.mp3', .8)], tin='none', nosub=True)
def seg_paso1():
    return dict(name='paso1', beats=[('n02', .15, .45)], bgblur=('E_trans', 3.0), tint=COL['c'],
        step=('PASO 1', 'Entra, instala y crea tu cuenta'),
        phone=[('home', 0.0, 'fit', None)],
        chips=[(0.25, 3.0, '🌐 hondurassecreta.online', COL['m'], 1345, 50, 'chip')],
        arrows=[('home', 50)], tin='pop')
def seg_paso2():
    gm = [('vuelo', 2.2, 1.15), ('trivia', 3.0, 1.15), ('memoria', 2.1, 1.25), ('atrapa', 3.2, 1.15), ('cruza', 2.2, None)]
    return dict(name='paso2', beats=[('n03', .15, .2), ('n04', .05, .45), ('n05', .05, .25), ('n06', .05, .25), ('n07', .05, .25), ('n08', .05, .35)],
        bgblur=('A_llegada', 1.0), tint=COL['g'], step=('PASO 2', 'Junta tokens'),
        phone=[('epi', 0.0, 'fit', 0), ('miss', 0.7, 'fit', 1), ('games', gm, 'games', 2), ('reto', 0.0, 'fit', 3), ('daily', 0.0, 'fit', 4), ('feed', 0.2, 'fit', 5)],
        bchips={0: '▶️ Episodios: 1 token por minuto', 1: '📋 Misiones del día', 3: '🎯 Modo Reto: tokens + cacao', 4: '🎁 Regalo del día + racha', 5: '💛 Cuida a Colmillín'},
        gchips=['🦜 Vuelo', '❓ Trivia', '🃏 Memoria', '🫓 Atrapa', '🐾 ¡Cruzá, Colmillín!'],
        arrows=[('miss', 10), ('reto', 118), ('daily', 26)], tin='pop')
def seg_paso3():
    return dict(name='paso3', beats=[('n09', .15, .4)], bgblur=('C_hotel', 2.0), tint=COL['p'], step=('PASO 3', 'Cambia tokens por cacao'),
        phone=[('wallet', 0.0, 'fit', None)], chips=[(3.2, 99, '🔄 10 tokens = 1 cacao · sin tope', COL['o'], 1345, 46, 'chip')],
        arrows=[('wallet', 20), ('wallet', 65), ('wallet', 131)], sfx_cap=[('wallet', 131, APPSND + 'coin.mp3', .8)], tin='pop')
def seg_paso4():
    return dict(name='paso4', beats=[('n10', .15, .35), ('c02', .0, .4)], bgblur=('D_boleto', 1.0), tint=COL['m'], step=('PASO 4', 'Compra boletos con cacao'),
        phone=[('buy', 0.0, 'fit', None)], chips=[(1.0, 99, '🎟️ 3000 cacao = 1 boleto', COL['y'], 1345, 50, 'chipd')],
        arrows=[('buy', 40), ('buy', 120)], sfx_cap=[('buy', 122, APPSND + 'fanfare.mp3', .7), ('buy', 124, 'au/tickets.mp3', .6)], tin='pop')
def seg_boletos():
    return dict(name='boletos', beats=[('n11', .15, .25), ('n12', .1, .45)], bgblur=('D_boleto', 3.0), tint=COL['b'], step=('MIS BOLETOS', 'Revisa tus números'),
        phone=[('tickets', 0.3, 'fit', None)],
        chips=[(0.6, 'b1', '🎟️ Máx. 20 comprados · hasta el 29 ene', COL['b'], 1345, 38, 'chip'),
               ('b1', 99, '⚠️ Nivel 15 para meterlos al sorteo', COL['m'], 1345, 46, 'chip')],
        arrows=[('tickets', 120), ('tickets', 212)], sfx_cap=[('tickets', 236, 'au/tickets.mp3', .6)], tin='pop')
def seg_paso5():
    return dict(name='paso5', beats=[('n13', .15, .45)], bgblur=('B_ferry', 1.5), tint=COL['g'], step=('PASO 5', 'Invita amigos'),
        phone=[('inv', 0.0, 'fit', None)], chips=[(1.6, 99, '🤝 10 amigos que jueguen = 1 🎟️', COL['g'], 1345, 44, 'chip')],
        marks=[('inv', 98, 165, 196, 268), ('inv', 200, 230, 107, 238), ('inv', 200, 230, 120, 449)],
        mlabels=[('inv', 200, 230, '✅ Ya jugó · ⏳ Falta jugar')], tin='pop')
def seg_premio():
    return dict(name='premio', beats=[('n14', .15, .2), ('n15', .1, .45)],
        bgseq=[(0, 'B_ferry', 0.0, 4.6), ('h1x', 'C_hotel', 0.2, 5.0), ('b1', 'D_boleto', 0.3, 4.9)],
        chips=[(0.3, 'b1', '🏆 EL PREMIO', COL['o'], 1090, 60, 'big'),
               (0.9, 'h1', '⛴️ Ferry ida y vuelta', COL['c'], 1240, 50, 'chip'),
               ('h1', 'h2', '🏨 3 días y 2 noches de hotel con desayuno', COL['p'], 1240, 48, 'chip'),
               ('h2', 'b1', '🚐 Transporte ida y vuelta al aeropuerto', COL['g'], 1240, 48, 'chip')],
        cal=('b1', 99), tin='flash', sfx=[(0.0, 'au/flash.mp3', .6)])
def seg_cierre():
    return dict(name='cierre', beats=[('n16', .15, .35), ('c03', .05, .9)],
        bgseq=[(0, 'E_trans', 2.4, 5.0), ('b1', 'D_boleto', 0.6, 4.9)],
        card=(0.1, 'b1', ['Gratis, sin compra', 'Se juega con tokens, nunca con dinero real', 'Aplican bases']),
        chips=[('b1', 99, '¡Entra ya!', COL['o'], 1180, 60, 'big'), ('b1', 99, 'hondurassecreta.online', COL['m'], 1300, 58, 'big')],
        logo=('b1', 99), tin='none', sfx=[('b1', APPSND + 'fanfare.mp3', .6), ('b1', APPSND + 'pet/sparkle2.mp3', .6)])

def seg_nuevas():
    return dict(name='nuevas', beats=[('n17', .15, .3), ('n18', .1, .45)], bgblur=('C_hotel', 3.5), tint=COL['o'], step=('¡MÁS BOLETOS!', 'Fotos y boleto dorado'),
        phone=[('fotos', 0.4, 'fit', 0), ('oro2', 0.0, 'fit', 1)],
        bchips={0: '📸 5 fotos aprobadas = 1 🎟️ (máx. 4)', 1: '🎟️ ¡Boletos dorados en los juegos!'},
        chips=[('m1', 99, '🏁 Máximo 35 boletos por persona', COL['m'], 1345, 46, 'chip')],
        rects=[('fotos', 64, 128, 195, 160, 356, 62)],
        arrows=[('fotos', 150)], sfx_cap=[('fotos', 190, APPSND + 'fanfare.mp3', .55), ('oro2', 36, APPSND + 'pet/sparkle1.mp3', .6), ('oro2', 82, APPSND + 'pet/sparkle1.mp3', .6), ('oro2', 227, 'au/tickets.mp3', .6)], tin='pop')
# ORDEN DEL VIDEO. 'nuevas' (fotos y boleto dorado) va justo antes de 'premio'; otro segmento nuevo se agrega igual.
SEGS = [seg_gancho(), seg_trans(1), seg_paso1(), seg_trans(2), seg_paso2(), seg_trans(3), seg_paso3(), seg_paso4(), seg_boletos(),
        seg_trans(4), seg_paso5(), seg_nuevas(), seg_premio(), seg_cierre()]

# ---------------- tiempos ----------------
def timing(S):
    """beats -> lista de (inicio_vo, dur_vo, inicio_beat, fin_beat); duración total"""
    t = 0.; out = []
    for k, lead, tail in S['beats']:
        if k is None: out.append((None, 0, t, t + lead)); t += lead; continue
        if S['name'] != 'cierre' or k != 'c03': lead, tail = lead * .5, tail * .5
        d = vodur(k); b0 = t; v0 = t + lead; t = v0 + d + tail; out.append((k, d, b0, t, v0))
    return out, t

def resolve(S, v, B):
    if isinstance(v, str):
        if v.startswith('b'): return B[int(v[1:])][2]
        if v == 'm1': k, d, b0, b1, v0 = B[1]; return v0 + d * .62
        if v.startswith('h'):   # mitad de la narración del beat 0 (para las líneas del premio)
            k, d, b0, b1, v0 = B[0]; return v0 + d * (.42 if v == 'h1' else .74)
    return v

def render_seg(S, out):
    B, T = timing(S); N = int(round(T * FPS)); S['_T'] = T
    pf = None; sw = sh = px = py = 0
    readers = {}
    def R(key, mk):
        if key not in readers: readers[key] = mk()
        return readers[key]
    # fondo borroso fijo animado (para segmentos con teléfono)
    bgblur = None
    if 'bgblur' in S:
        g, st = S['bgblur']; bgblur = Reader(GEN + g + '.mp4', st, max(.05, 4.5 / max(T, 1)), (135, 240), 'cover')
    # plan del teléfono: por beat o completo
    plan = []
    for ent in S.get('phone', []):
        name, st, sp, bi = ent
        if bi is None: t0, t1 = 0, T
        else: t0, t1 = B[bi][2], (B[bi + 1][2] if bi + 1 < len(B) else T)
        plan.append((name, st, sp, t0, t1))
    # tiempos de cada toque en la línea del segmento
    def cap_time(name, frame):
        for (nm, st, sp, t0, t1) in plan:
            if nm == name:
                speed = speeds[(nm, t0)]; return t0 + (frame / 30. - st) / speed
        return None
    speeds = {}
    for (nm, st, sp, t0, t1) in plan:
        if sp == 'games': continue
        if sp == 'fit': speeds[(nm, t0)] = max(.2, (clipdur(CAP + nm + '.mp4') - st - .05) / (t1 - t0))
        else: speeds[(nm, t0)] = sp
    # subtítulos
    subs = []
    if not S.get('nosub'):
        for b in B:
            if b[0] is None: continue
            k, d, b0, b1, v0 = b; ch = chunks(VO[k]['t']); L = sum(len(c) for c in ch)
            tt = v0
            for c in ch: dd = d * len(c) / L; subs.append((tt, tt + dd, c, VO[k]['v'] == 'C')); tt += dd
    # flechas: (tiempo del toque, x, y)
    arrows = []
    for name, fr in S.get('arrows', []):
        tp = [t for t in taps(name) if t[0] == fr]
        if tp: tt = cap_time(name, fr); arrows.append((tt, tp[0][1], tp[0][2], name))
    ring_ev = []
    for (nm, st, sp, t0, t1) in plan:
        if sp == 'games': continue
        for fr, x, y, kd in taps(nm):
            tt = t0 + (fr / 30. - st) / speeds[(nm, t0)]
            if t0 <= tt < t1: ring_ev.append((tt, x, y, nm))
    proc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', str(FPS), out], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS; f = None
        # ---- fondo
        if 'bg' in S:
            g, s0, s1 = S['bg']
            f = R(('bg', g), lambda: Reader(GEN + g + '.mp4', s0, max(.2, (s1 - s0) / T))).get(i).copy()
        elif 'bgseq' in S:
            Q = S['bgseq']
            def tk(v):
                if v == 'h1x': return resolve(S, 'h1', B) - .35
                return resolve(S, v, B) if isinstance(v, str) else (0. if v == 0 else B[v][2])
            for j, (k0_, g, s0, s1) in enumerate(Q):
                a0 = tk(k0_); a1 = tk(Q[j + 1][0]) if j + 1 < len(Q) else T
                if a0 <= t < a1 or j == len(Q) - 1:
                    sp = max(.2, (s1 - s0) / (a1 - a0)); f = R(('bgs', j), lambda: Reader(GEN + g + '.mp4', s0, sp)).get(int((t - a0) * FPS)).copy()
                    if t - a0 < .25 and j: f = (f.astype(np.float32) * eo((t - a0) / .25) + 255 * (1 - eo((t - a0) / .25))).astype(np.uint8)
                    break
        else:
            small = bgblur.get(i); small = cv2.GaussianBlur(small, (0, 0), 6)
            f = cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            tint = np.array(S.get('tint', COL['b']), np.float32)
            f = (f * .42 + tint * .30 + 18).clip(0, 255).astype(np.uint8)
            # viñeta suave
            if 'vig' not in _c:
                yy, xx = np.mgrid[0:H, 0:W]; d = ((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2; _c['vig'] = (1 - .45 * np.clip(d, 0, 1))[..., None].astype(np.float32)
            f = (f * _c['vig']).astype(np.uint8)
        # ---- teléfono
        cur = None
        for (nm, st, sp, t0, t1) in plan:
            if t0 <= t < t1 or (t >= t1 and (nm, st, sp, t0, t1) == plan[-1]): cur = (nm, st, sp, t0, t1)
        if cur:
            nm, st, sp, t0, t1 = cur
            if sp == 'games':
                # montaje rápido de juegos
                n = len(st); seg_d = (t1 - t0); share = [1, 1, 1, 1, 1.4]; tot = sum(share); acc = t0; gi = 0
                for gi_, s_ in enumerate(share):
                    d_ = seg_d * s_ / tot
                    if t < acc + d_ or gi_ == n - 1: gi = gi_; break
                    acc += d_
                gname, gst, gsp = st[gi]; land = gname == 'cruza'
                sw, sh, px, py = phone_geom(land)
                if gsp is None: gsp = 1.0
                fr = R(('g', gname), lambda: Reader(CAP + gname + '.mp4', gst, gsp, (sw, sh), 'fill')).get(int((t - acc) * FPS))
                lt = t - acc; chip = S['gchips'][gi]
            else:
                land = False; sw, sh, px, py = phone_geom(False)
                fr = R(('p', nm, t0), lambda: Reader(CAP + nm + '.mp4', st, speeds[(nm, t0)], (sw, sh), 'fill')).get(int((t - t0) * FPS)); lt = t - t0; chip = None
            pa, mask, off = phone_frame(sw, sh)
            # entrada del teléfono
            k0 = eback((t - 0.0) / .45) if S.get('tin') == 'pop' else 1.
            sc = .86 + .14 * k0 if t < .45 else 1.
            scr = np.zeros((sh, sw, 3), np.uint8) if fr is None else fr
            # cruce suave al cambiar de pantalla (blanco breve)
            if lt < .18 and t0 > 0: scr = (scr.astype(np.float32) * eo(lt / .18) + 255 * (1 - eo(lt / .18))).astype(np.uint8)
            ph = pa.copy(); m3 = (mask[..., None] / 255.).astype(np.float32)
            reg = ph[off:off + sh, off:off + sw]
            reg[..., :3] = (reg[..., :3] * (1 - m3) + scr * m3).astype(np.uint8); reg[..., 3] = np.maximum(reg[..., 3], mask)
            pw = ph.shape[1]; phh = ph.shape[0]
            over_c(f, ph, px + sw / 2, py + sh / 2, sc, clamp(t / .2) if S.get('tin') == 'pop' else 1.)
            S['_geom'] = (sw, sh, px, py)
            # toques (círculo) y flechas
            css = sw / (844 if land else 390)
            for (tt, x, y, nm2) in ring_ev:
                if nm2 == nm and sp != 'games': ring(f, int(px + x * css), int(py + y * css), (t - tt) / .45)
            if sp == 'games' and gname in ('trivia', 'memoria', 'cruza'):
                for fr2, x, y, kd in taps(gname):
                    tt = acc + (fr2 / 30. - gst) / gsp
                    if acc <= tt: ring(f, int(px + x * css), int(py + y * css), (t - tt) / .45)
            for (tt, x, y, nm2) in arrows:
                if nm2 != nm: continue
                a = t - (tt - .95)
                if 0 <= a <= 1.05:
                    X, Y = px + x * css, py + y * css
                    left = X > CX + 60                       # si el botón está a la derecha, la flecha llega desde la izquierda
                    ang = 0 if left else 180
                    bob = 14 * math.sin(a * 12)
                    ai = arrow_img(130, ang)
                    dx = -110 - bob if left else 110 + bob
                    alpha = clamp(a / .15) * clamp((1.05 - a) / .15)
                    over_c(f, ai, X + dx, Y, eback(a / .3) * .9 + .1, alpha)
            for (nm2, a0, a1, x, y) in S.get('marks', []):
                if nm2 == nm:
                    ta = t0 + (a0 / 30.) / speeds[(nm, t0)]; tb = t0 + (a1 / 30.) / speeds[(nm, t0)]
                    if ta <= t <= tb + .4: hl_circle(f, int(px + x * css), int(py + y * css), t - ta, 64)
            for (nm2, a0, a1, x, y, rw, rh) in S.get('rects', []):
                if nm2 == nm:
                    ta = t0 + ((a0 / 30.) - st) / speeds[(nm, t0)]; tb = t0 + ((a1 / 30.) - st) / speeds[(nm, t0)]
                    if ta <= t <= tb:
                        al = clamp((t - ta) / .2) * clamp((tb - t) / .2); X, Y = px + x * css, py + y * css; ww, hh = rw * css / 2 + 10, rh * css / 2 + 10
                        pulse = 1 + .03 * math.sin((t - ta) * 9); ww *= pulse; hh *= pulse
                        lay = f.copy(); cv2.rectangle(lay, (int(X - ww), int(Y - hh)), (int(X + ww), int(Y + hh)), (255, 40, 90), 10, cv2.LINE_AA)
                        f[:] = cv2.addWeighted(lay, al, f, 1 - al, 0)
            for (nm2, a0, a1, txt) in S.get('mlabels', []):
                if nm2 == nm:
                    ta = t0 + (a0 / 30.) / speeds[(nm, t0)]
                    if t >= ta: over_c(f, pill(txt, COL['k'], size=40, fp=FN), CX, 1345, eback((t - ta) / .35))
            if chip:
                a = lt; over_c(f, pill(chip, COL['y'], (40, 20, 10), size=46), CX, 1345, eback(a / .3))
            bi_now = max([j for j, b in enumerate(B) if b[2] <= t] or [0])
            if S.get('bchips') and bi_now in S['bchips'] and not any(resolve(S, c[0], B) <= t < resolve(S, c[1], B) and c[4] == 1345 for c in S.get('chips', [])):
                a = t - B[bi_now][2]; over_c(f, pill(S['bchips'][bi_now], COL['y'], (40, 20, 10), size=46), CX, 1345, eback(a / .3))
        # ---- título de paso
        if S.get('step'):
            st_, sub_ = S['step']; a = t - .05
            over_c(f, pill(st_, COL['y'], (60, 20, 0), size=76, border=(255, 255, 255), bw=7, tilt=2), CX, 292, eback(a / .4))
            over_c(f, pill(sub_, COL['w'], COL['m'], size=44, fp=FN, bw=0, border=None), CX, 392, eback((a - .12) / .4))
        # ---- chips de texto
        for (a0, a1, txt, col, y, size, kind) in S.get('chips', []):
            a0 = resolve(S, a0, B); a1 = resolve(S, a1, B)
            if a0 <= t < a1:
                a = t - a0; out_ = clamp((a1 - t) / .2) if a1 < 90 else 1
                fg = (40, 20, 10) if kind == 'chipd' else (255, 255, 255)
                im = pill(txt, col, fg, size=size, fp=FB if kind == 'big' else FN, maxw=880 if kind == 'big' else 860, tilt=-2 if kind == 'big' else 0)
                over_c(f, im, CX, y, eback(a / .35) * (.85 + .15 * out_), out_)
        # ---- tarjeta de calendario (premio)
        if S.get('cal'):
            a0 = resolve(S, S['cal'][0], B)
            if t >= a0:
                a = t - a0
                cal = _c.get('cal')
                if cal is None:
                    im = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                    d.rounded_rectangle((10, 18, 350, 350), 40, fill=(255, 255, 255, 255), outline=(203, 25, 78, 255), width=8)
                    d.rounded_rectangle((10, 18, 350, 118), 40, fill=(203, 25, 78, 255)); d.rectangle((10, 80, 350, 118), fill=(203, 25, 78, 255))
                    f1 = font(FB, 64); f2 = font(FB, 170); f3 = font(FN, 40)
                    for txt_, ff, yy, col in [('ENERO', f1, 30, (255, 255, 255)), ('30', f2, 92, (30, 20, 40)), ('SORTEO', f3, 290, (203, 25, 78))]:
                        w_ = ff.getlength(txt_); d.text(((360 - w_) / 2, yy), txt_, font=ff, fill=col)
                    cal = np.array(im.rotate(-4, resample=Image.BICUBIC, expand=True)); _c['cal'] = cal
                over_c(f, cal, CX, 1075, eback(a / .45) * .82)
                over_c(f, pill('¡Más boletos = más chances! 🎟️', COL['o'], size=54, tilt=-2), CX, 1325, eback((a - .3) / .4))
        # ---- tarjeta de reglas (cierre)
        if S.get('card'):
            a0 = resolve(S, S['card'][0], B); a1 = resolve(S, S['card'][1], B)
            if a0 <= t < a1:
                a = t - a0; out_ = clamp((a1 - t) / .25)
                for j, txt in enumerate(S['card'][2]):
                    im = pill(('✅ ' if j < 2 else '📜 ') + txt, COL['w'] if j < 2 else COL['b'], COL['k'] if j < 2 else COL['w'], size=52 if j < 2 else 46, fp=FN, maxw=860, border=(246, 190, 0) if j < 2 else (255, 255, 255))
                    over_c(f, im, CX, 560 + j * 210, eback((a - j * .35) / .4) * out_, out_)
        if S.get('logo'):
            a0 = resolve(S, S['logo'][0], B)
            if t >= a0: over_c(f, logo_rgba(620), CX, 360, eback((t - a0) / .5))
        # ---- subtítulos
        for (s0, s1, txt, colm) in subs:
            if s0 <= t < s1 + .05:
                im = sub_img(txt, colm); a = clamp((t - s0) / .08)
                over_c(f, im, CX, 1466, .94 + .06 * eo((t - s0) / .12), a)
        # ---- destello de entrada
        if S.get('tin') == 'flash' and t < .25: f = (f.astype(np.float32) * eo(t / .25) + 255 * (1 - eo(t / .25))).astype(np.uint8)
        proc.stdin.write(f.tobytes())
    proc.stdin.close(); proc.wait()
    for r in readers.values():
        try: r.close()
        except Exception: pass
    if bgblur: bgblur.close()
    # ---- audio del segmento (voz + efectos), sin música
    ev = []
    for b in B:
        if b[0]: ev.append((b[4], vofile(b[0]), 1.0))
    for (a0, path, g) in S.get('sfx', []): ev.append((resolve(S, a0, B), path, g))
    for (a0, a1, txt, col, y, size, kind) in S.get('chips', []):
        tt = resolve(S, a0, B)
        if tt < T - .1: ev.append((tt, 'au/pop.mp3', .35))
    if S.get('step'): ev.append((0.05, 'au/pop.mp3', .5))
    for (tt, x, y, nm) in ring_ev: ev.append((tt, APPSND + 'tap.mp3', .45))
    for (nm, fr, path, g) in S.get('sfx_cap', []):
        tt = cap_time(nm, fr)
        if tt is not None and 0 <= tt < T: ev.append((tt, path, g))
    inp = []; fc = []; L = []
    for j, (tt, path, g) in enumerate(ev):
        inp += ['-i', path]; d = max(0, int(tt * 1000))
        fc.append(f'[{j}]aresample=48000,aformat=channel_layouts=mono,volume={g},adelay={d}|{d}[a{j}]'); L.append(f'[a{j}]')
    fc.append(''.join(L) + f'amix=inputs={len(L)}:normalize=0,apad=whole_dur={T:.3f},atrim=0:{T:.3f}[o]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', '48000', '-ac', '1', out.replace('.mp4', '.wav')], check=True)
    json.dump({'T': T, 'vo': [(b[0], b[4]) for b in B if b[0]], 'subs': subs}, open(out.replace('.mp4', '.json'), 'w'), ensure_ascii=False)
    return T

if __name__ == '__main__':
    prep_vo(); os.makedirs('seg', exist_ok=True)
    only = sys.argv[1:]
    for i, S in enumerate(SEGS):
        if only and S['name'] not in only: continue
        out = f'seg/{i:02d}_{S["name"]}.mp4'
        T = render_seg(S, out); print(out, round(T, 2), flush=True)
