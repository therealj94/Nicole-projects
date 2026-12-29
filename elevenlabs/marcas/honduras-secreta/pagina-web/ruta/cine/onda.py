#!/usr/bin/env python3
"""El color del pueblo: se va cuando se llevan el jade y vuelve en una onda. Se hace en montaje para que sea exacto y siempre igual.
onda(entrada, salida, cfg) con cfg:
  modo   'vuelve' (gris -> color), 'quita' (color -> gris) o 'limpia' (deja en gris lo que ya casi no tiene color)
         'pared' (solo la pared verde se apaga, de arriba hacia abajo; no toca a los personajes; fuera = zonas [x0,y0,x1,y1] que se respetan)
         'late' (la luz cálida del jade sube y baja con la voz: voz = archivo, tv = segundo en que empieza, zona = [x0,y0,x1,y1])
         'apaga' (el verde del jade se va apagando: k = [[segundo, fuerza 0-1], ...], zona = [x0,y0,x1,y1])
  forma  'radial' desde (cx, cy) o 'baja' (de arriba hacia abajo, como pintura que escurre)
  t0, t1 inicio y fin del recorrido; r0, r1 radio inicial y final (en alturas de cuadro; aplana = achatado por la perspectiva)
  gente  elipses [[cx, cy, rx, ry], ...] que conservan su color aunque alrededor esté gris
  luz    color de la cresta en BGR (por defecto verde y oro)
  verde  True conserva el verde brillante del jade"""
import subprocess as sp
import numpy as np, cv2
W, H, FPS = 720, 1280, 30
cv2.setNumThreads(3)

def suave(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

def ruido(sem=4):
    r = np.random.default_rng(sem); o = np.zeros((H, W), np.float32)
    for n, k in ((5, 1.), (11, .5), (24, .25)):
        o += k * cv2.resize(r.random((n * 16 // 9 + 1, n), np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return (o - o.mean()) / o.std()

def gris(f):
    """Plata fría: las luces cálidas de las ventanas también se apagan. f en BGR 0-1."""
    l = f @ np.array([.0722, .7152, .2126], np.float32); calido = np.clip(f[..., 2] - f[..., 0], 0, 1)
    l = l * (1 - .38 * calido * suave(.45, .9, l)) * .93
    g = np.dstack([l * 1.03, l * 1.005, l * .975])
    return g * .95 + f * .05

def late(c, FPS):
    a = np.frombuffer(sp.check_output(['ffmpeg', '-v', 'error', '-i', c['voz'], '-f', 'f32le', '-ac', '1', '-ar', '24000', '-']), np.float32); k = 24000 // FPS
    e = np.array([np.sqrt((a[i:i + k] ** 2).mean()) for i in range(0, len(a) - k, k)]); e = np.convolve(e / np.percentile(e, 92), np.ones(5) / 5, 'same')
    return np.clip(e, 0, 1.1)

def onda(ent, sal, c):
    FPS = c.get('fps', 30)
    if c['modo'] == 'late': env = late(c, FPS)
    lee = sp.Popen(['ffmpeg', '-v', 'error', '-i', ent, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
    esc = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-threads', '4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv',
                    '-c:v', 'libx264', '-crf', '8', '-preset', 'fast', sal], stdin=sp.PIPE)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); rn = ruido()
    if c['modo'] not in ('limpia', 'late', 'apaga'):
        if c['modo'] == 'pared' or c.get('forma') == 'baja': d = y / H + rn * .028
        else: d = np.hypot((x - c['cx'] * W) / H, (y - c['cy'] * H) / H / c.get('aplana', 1.)) + rn * .012
        borde = c.get('borde', .06)
    zona = np.ones((H, W), np.float32)
    for x0, y0, x1, y1 in c.get('fuera', []): zona[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 0
    zona = cv2.GaussianBlur(zona, (0, 0), 6); n = 0
    gente = np.zeros((H, W), np.float32)                          # elipses [cx, cy, rx, ry] que siempre conservan su color
    for cx, cy, rx, ry in c.get('gente', []): gente = np.maximum(gente, 1 - suave(.86, 1.14, np.hypot((x / W - cx) / rx, (y / H - cy) / ry)))
    while True:
        b = lee.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255; g = gris(f); t = n / FPS; n += 1
        if c['modo'] == 'apaga':
            k = float(np.interp(t, *zip(*c['k']))); x0, y0, x1, y1 = c['zona']; v = f[..., 1] - np.maximum(f[..., 0], f[..., 2])
            q = np.zeros((H, W), np.float32); q[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1; q = cv2.GaussianBlur(q, (0, 0), 25)
            m = (cv2.GaussianBlur(suave(.05, .22, v) * suave(.42, .7, f[..., 1]), (0, 0), 5) * q * k)[..., None]
            f = f * (1 - m) + (f @ np.array([.0722, .7152, .2126], np.float32))[..., None] * np.array([.42, .58, .40], np.float32) * m
            esc.stdin.write((np.clip(f, 0, 1) * 255 + .5).astype(np.uint8).tobytes()); continue
        if c['modo'] == 'late':
            i = int((t - c['tv']) * FPS); v = env[i] if 0 <= i < len(env) else 0; x0, y0, x1, y1 = c['zona']
            w = suave(.12, .5, f[..., 2] - f[..., 0]) * suave(.45, .85, f[..., 2]); q = np.zeros_like(w); q[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1
            w = cv2.GaussianBlur(w * cv2.GaussianBlur(q, (0, 0), 20), (0, 0), 5); halo = cv2.GaussianBlur(w, (0, 0), 55)
            f = np.clip(f + (w * .22 + halo * .9)[..., None] * np.array([.12, .42, .72], np.float32) * v, 0, 1)
            esc.stdin.write((f * 255 + .5).astype(np.uint8).tobytes()); continue
        mx, mn = f.max(2), f.min(2); sat = (mx - mn) / (mx + 1e-3)
        if c['modo'] == 'limpia':
            m = suave(c.get('s0', .3), c.get('s1', .5), sat); m = cv2.GaussianBlur(m, (0, 0), 1.5); brillo = 0
        else:
            p = np.clip((t - c['t0']) / (c['t1'] - c['t0']), 0, 1); p = p ** c.get('curva', 1.4)
            r = c['r0'] + (c['r1'] - c['r0']) * p
            dentro = 1 - suave(r - borde, r + borde, d); m = dentro if c['modo'] == 'vuelve' else 1 - dentro
            if c['modo'] == 'pared':
                h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)[..., 0]
                h0, h1, h2, h3 = c.get('tonos', [70, 95, 182, 198]); pared = cv2.GaussianBlur((suave(h0, h1, h) * (1 - suave(h2, h3, h))) * suave(.07, .16, sat), (0, 0), 2) * zona
                m = 1 - dentro * pared * c.get('fuerza', .92)
            viva = suave(0, .06, p) * (1 - suave(.93, 1, p))
            brillo = np.exp(-((d - r) / (borde * .8)) ** 2) * viva
        m = np.maximum(m, gente)
        if c['modo'] in ('vuelve', 'quita') and c.get('fuera'): m = np.maximum(m, 1 - zona)
        if c.get('verde'):
            v = suave(.05, .2, f[..., 1] - np.maximum(f[..., 0], f[..., 2])) * suave(.5, .75, f[..., 1])
            m = np.maximum(m, cv2.GaussianBlur(v, (0, 0), 4))
        o = g + (f - g) * m[..., None]
        if c['modo'] == 'vuelve':                                 # cresta de luz verde y oro, y el color entra vivo y se asienta
            o += brillo[..., None] * np.array(c.get('luz', [.16, .42, .30]), np.float32) * (.35 + .65 * f.max(2, keepdims=True))
        elif c['modo'] == 'quita': o *= 1 - .16 * brillo[..., None]
        esc.stdin.write((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    esc.stdin.close(); lee.wait()
    if esc.wait(): raise SystemExit('onda: falló el codificador')
