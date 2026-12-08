# Montaje del comercial "Perfiles" de Luxury Bella Spa (ES / EN).
# uso: python3 montaje.py ES|EN clips_dir fonts_dir salida.mp4
import sys, json, subprocess, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

LANG, CL, FD, OUT = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
GOLD, IVORY, BLACK = (201, 168, 96), (246, 240, 228), (12, 11, 12)
OFF = 0.35  # la narración empieza a los 0.35 s

cortes = json.load(open(f'{HERE}/voz/cortes.json'))[LANG]
words = json.load(open(f'{HERE}/voz/palabras_{LANG}.json'))
voz = f'{HERE}/voz/Narradora_{LANG}_completa.mp3'
logo = Image.open(f'{HERE}/../logo/logo_luxury_bella_spa_transparente.png').convert('RGBA')

TXT = {
 'ES': {'cta': 'RESERVA TU CITA', 'addr': '191 Islip Ave · Islip, NY 11751'},
 'EN': {'cta': 'BOOK YOUR APPOINTMENT', 'addr': '191 Islip Ave · Islip, NY 11751'}}[LANG]
PHONES = '(631) 365-6004  ·  (631) 569-1648'

def font(name, size, wght=None):
    f = ImageFont.truetype(f'{FD}/{name}', size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

F_CAP = font('Montserrat%5Bwght%5D.ttf', 50, 600)
F_CTA = font('Cinzel%5Bwght%5D.ttf', 50, 700)
F_ADDR = font('Montserrat%5Bwght%5D.ttf', 36, 500)
F_PH = font('Montserrat%5Bwght%5D.ttf', 44, 700)

# --- secciones: (clips, inicio, fin) en tiempo de video
n = lambda k: (cortes[k][0] + OFF, cortes[k][1] + OFF)
secs = [('gancho', ['V00']), ('obrero', ['V01', 'V02', 'V03']), ('enfermera', ['V04', 'V05', 'V06']),
        ('maestra', ['V07', 'V08', 'V09']), ('mama', ['V11', 'V12', 'V13']), ('cierre', ['V10'])]
bounds = [0.0]
for i in range(1, len(secs)):
    prev_end = n(secs[i - 1][0])[1]; nxt = n(secs[i][0])[0]
    bounds.append((prev_end + nxt) / 2)
END_NARR = n('cierre')[1]
TOTAL = END_NARR + 4.2
CARD_T = END_NARR - 0.4
bounds.append(TOTAL)

def clip_frames(name):
    cap = cv2.VideoCapture(f'{CL}/{name}.mp4'); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    return fr, fps

timeline = []  # lista de (frames, fps, dur_asignada)
for (k, clips), a, b in zip(secs, bounds[:-1], bounds[1:]):
    D = b - a
    data = [clip_frames(c) for c in clips]
    lens = [len(f) / fps for f, fps in data]
    if len(clips) == 1:
        alloc = [D]
    else:  # tratamiento (central) recibe más tiempo
        wts = [1, 1.5, 1]; s = sum(wts); alloc = [D * w / s for w in wts]
    for (f, fps), L, d, c in zip(data, lens, alloc, clips):
        timeline.append((f, fps, d, k, c))

# --- subtítulos por frase (zona superior, sin tapar rostros)
frases, cur = [], []
for w in words:
    cur.append(w)
    if w['text'][-1] in '.:,' and (w['text'][-1] in '.:' or len(cur) >= 5):
        frases.append((cur[0]['start'] + OFF, cur[-1]['end'] + OFF + 0.15, ' '.join(x['text'] for x in cur)))
        cur = []
if cur: frases.append((cur[0]['start'] + OFF, cur[-1]['end'] + OFF, ' '.join(x['text'] for x in cur)))

def wrap(txt, f, maxw):
    out, line = [], ''
    for wd in txt.split():
        t = (line + ' ' + wd).strip()
        if f.getlength(t) > maxw and line: out.append(line); line = wd
        else: line = t
    out.append(line); return out

def caption_layer(t):
    for a, b, txt in frases:
        if a <= t <= b and t < END_NARR - 0.1 + 0.2:
            if bounds[-2] <= t: return None  # sin subtítulo durante el cierre (va la tarjeta)
            im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            lines = wrap(txt, F_CAP, W - 160); y = 150
            for ln in lines:
                tw = F_CAP.getlength(ln); x = (W - tw) / 2
                d.rounded_rectangle((x - 22, y - 10, x + tw + 22, y + 64), 16, fill=(12, 11, 12, 150))
                d.text((x, y), ln, font=F_CAP, fill=IVORY)
                y += 80
            return im
    return None

# --- tarjeta de cierre
def logo_light(width):
    lg = logo.resize((width, int(logo.height * width / logo.width)), Image.LANCZOS)
    a = np.array(lg); a[..., :3] = IVORY; return Image.fromarray(a)

LOGO = logo_light(520)
def card_layer(p):  # p 0..1 aparición
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); a = int(255 * p)
    lg = LOGO.copy(); al = np.array(lg); al[..., 3] = (al[..., 3] * p).astype(np.uint8); lg = Image.fromarray(al)
    ly = int(H * 0.30); im.alpha_composite(lg, ((W - lg.width) // 2, ly))
    y = ly + lg.height + 26
    for txt, f, col in [(TXT['cta'], F_CTA, GOLD), (PHONES, F_PH, IVORY), (TXT['addr'], F_ADDR, IVORY)]:
        tw = f.getlength(txt); d.text(((W - tw) / 2, y), txt, font=f, fill=col + (a,))
        y += f.size + 30
        if f is F_CTA:
            d.line(((W - 240) / 2, y - 12, (W + 240) / 2, y - 12), fill=GOLD + (a,), width=2)
    return im

# --- render
tmp = OUT + '.v.mp4'
pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                       '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', tmp],
                      stdin=subprocess.PIPE)
t0, gi = 0.0, 0
XF = 0.25  # fundido corto entre secciones
INICIO = {'V11', 'V13'}  # clips que se usan desde el inicio
LIMITE = {'V11': 1.15}  # solo el saludo de frente (luego se da la vuelta), en cámara lenta
prev_last = None
for idx, (fr, fps, d, k, cn) in enumerate(timeline):
    nfr = int(round(d * FPS)); L = len(fr) / fps
    speed = min(1.0, L / d) if d > 0 else 1  # si el clip es más corto, se ralentiza un poco
    if cn in LIMITE: speed = min(speed, LIMITE[cn] / d)
    start = max(0.0, L - d * speed) * 0.5 if k != 'cierre' and cn not in INICIO else 0.0
    for i in range(nfr):
        t = t0 + i / FPS
        src = start + (i / FPS) * speed
        j = min(len(fr) - 1, int(src * fps)); f = fr[j]
        if prev_last is not None and i < int(XF * FPS):
            al = i / (XF * FPS); f = cv2.addWeighted(prev_last, 1 - al, f, al, 0)
        # gradación cálida suave
        f = cv2.convertScaleAbs(f, alpha=1.03, beta=2)
        p = np.clip((t - CARD_T) / 0.8, 0, 1) if k == 'cierre' else 0
        if p > 0:  # fondo desenfocado y oscurecido bajo la tarjeta
            bl = (cv2.GaussianBlur(f, (0, 0), 18) * 0.55).astype(np.uint8)
            f = cv2.addWeighted(f, 1 - p, bl, p, 0)
        im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert('RGBA')
        if k == 'cierre':
            if p > 0: im.alpha_composite(card_layer(p))
        else:
            c = caption_layer(t)
            if c: im.alpha_composite(c)
        if t < 0.4:  # fundido de entrada
            im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, t / 0.4)
        if t > TOTAL - 0.5:
            im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), min(1, (t - (TOTAL - 0.5)) / 0.5))
        pr.stdin.write(cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR).tobytes())
    prev_last = fr[min(len(fr) - 1, int((start + (nfr / FPS) * speed) * fps))]
    t0 += nfr / FPS
pr.stdin.close(); pr.wait()

# --- audio: narración + música con ducking, -14 LUFS
mus = f'{HERE}/voz/musica_spa.mp3'
fc = (f"[1:a]adelay={int(OFF*1000)}|{int(OFF*1000)},apad,atrim=0:{t0:.2f},volume=1.0,asplit=2[v][v2];"
      f"[2:a]atrim=0:{t0:.2f},afade=t=out:st={t0-1.5:.2f}:d=1.5,volume=0.55[m];"
      f"[m][v]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[md];"
      f"[md][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-i', voz, '-i', mus, '-filter_complex', fc,
                '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', OUT], check=True)
os.remove(tmp)
print(OUT, round(t0, 2))
