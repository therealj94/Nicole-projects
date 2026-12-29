#!/usr/bin/env python3
"""Tráiler de Colmillín: Ruta Catracha. 1080x1920, 30 cuadros por segundo. CORTE=45 (por defecto) o CORTE=20.
uso: python3 montar.py TOMAS TRABAJO SALIDA.mp4 [borrador]
TOMAS trae las tomas originales de Seedance (NOMBRE.mp4). Un nombre que falta se reemplaza: los cuadros nuevos (t1..t5) por su imagen fija
con un acercamiento, y las capturas del juego (juego_NOMBRE) por un aviso. Con 'borrador' esos reemplazos van rotulados; sin 'borrador', si falta algo se detiene."""
import json, os, re, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); PW = os.path.abspath(A + '/../../..'); sys.path.insert(0, PW + '/ruta/cine')
import onda as O
O.W, O.H = 1080, 1920
TOM, W, SAL = sys.argv[1:4]; BOR = 'borrador' in sys.argv; os.makedirs(W, exist_ok=True)
F = 30; SND = A + '/snd/'; JS = PW + '/borrador/snd/ruta/'; CIN = PW + '/ruta/cine/snd/'
NUEVO = {'t1': '1_tiburon', 't2': '2_persecucion', 't3': '3_mototaxi', 't4': '4_ola', 't5': '5_roatan'}
# Cada corte: tomas (entra, toma, segundo de la toma, extras), voces, efectos, letreros. A 120 pulsos por minuto todo cae en medios segundos.
ABUE = {'modo': 'pared', 't0': -.2, 't1': 1.9, 'r0': -.1, 'r1': .8, 'borde': .09, 'curva': 1.0, 'fuera': [[0, .585, .2, .86], [.18, .585, .42, .7]]}
QUIEBRE = 5.45                                    # segundo de o_1 en que el corazón se abre
FJ, FT = JS + 'fx/', SND
CORTES = {
 '45': {'D': 47.5, 'mus': 'tr_musica46', 'tomas': [
   (0, 't4', 1.18, {}), (1.5, 'negro', 0, {}),
   (2.0, 'pr_b', 2.6, {'zoom': 1.5, 'foco': [.2, .5], 'empuje': .07, 'entra': .3}), (3.6, 'pr_b', 5.6, {'zoom': 1.6, 'foco': [.76, .52], 'empuje': .07}), (4.95, 'pr_c', 3.0, {'onda': ABUE, 'empuje': .08}),
   (7.5, 'o_1', QUIEBRE - .5, {}),
   (9.0, 'ga_3', 1.5, {'vel': 1.5}), (9.75, 'gm_a', .5, {'vel': 1.5}), (10.5, 'b2m', .5, {'vel': 1.8}),
   (11.0, 't2', 1.1, {'frio': 1}), (12.0, 'tabla', .1, {'une': 'x+'}), (13.5, 'ga_1', 0, {}), (14.5, 'ola', 2.3, {'une': 'y-'}), (15.5, 'ol_a', .1, {'vel': 1.4, 'une': 'y+'}), (16.5, 't2', 2.9, {'frio': 1, 'une': 'agua'}),
   (17.5, 'b_2', .1, {'une': 'x+'}), (18.5, 'moto', 1.9, {}), (20.0, 'g_2', .4, {'vel': 1.3}), (20.5, 'girasoles', .55, {}), (21.5, 't3', .9, {'une': 'y+'}),
   (23.5, 'r3', 3.3, {'une': 'x+'}), (24.5, 'pipante', .2, {'une': 'agua'}), (26.0, 'r3', 1.0, {'zoom': 1.75, 'foco': [.28, .3], 'une': 'y-'}), (26.5, 'vuelo', .4, {'une': 'y-'}),
   (27.5, 'tabla', 2.6, {'une': 'y+'}), (28.0, 'girasoles', 2.6, {'une': 'x+'}), (28.5, 'vuelo', 3.3, {'une': 'y-'}),
   (29.0, 't1', .3, {'une': 'y+'}), (31.0, 't4', 3.3, {'une': 'agua'}), (32.5, 'negro', 0, {}),
   (33.0, 'n4', .2, {'zoom': 1.6, 'foco': [.33, .72], 'entra': .3}), (36.5, 't5', 4.3, {}), (41.0, 'cierre', 0, {}), (44.5, 'ro_c', .2, {'zoom': 1.5, 'foco': [.5, .42]})],
  'voces': [(FT + 'tr_col_olvido_b.mp3', 2.2, 0, 1.0, ['Cuando dejamos de contar nuestras historias,', 'los lugares pierden el color.'], 2.75),
   (JS + 'oak_golpe_2_es.mp3', 15.5, 0, 1.2, ['¡La olla de mi mamá no!'], 0),
   (JS + 'mos_color_1_es.mp3', 33.3, 1.2, 1.1, ['No era que no quería oírla. Era que sí.'], 0),
   (FT + 'tr_col_sorteo_b.mp3', 36.65, 0, 1.0, [], 0), (FT + 'tr_col_titulo_ya_b.mp3', 41.05, 0, 1.0, [], 0),
   (FT + 'tr_guaz_olla.mp3', 44.6, .08, 1.35, ['…¿Y mi olla también puede ir?'], 0)],
  'fx': [(FT + 'tr_ola_gigante.mp3', 0, 1.6, .9), (CIN + 'lluvia.mp3', 2.0, 5.5, 1.6), (FJ + 'pueblo_apaga.mp3', 5.4, 1.8, .4), (FJ + 'jade.mp3', 7.98, 1.8, .4), (FJ + 'rafaga.mp3', 9.0, 1.6, .4),
   (FJ + 'lancha_pasa.mp3', 11.0, 1.0, .7), (FJ + 'tabla_rapida_loop.mp3', 12.0, 1.5, .5), (FJ + 'cohete_revienta.mp3', 13.5, 1.6, .7), (FJ + 'explosion.mp3', 13.5, 1.8, .5), (FJ + 'salto.mp3', 14.5, .9, .6), (FJ + 'salpicon_grande.mp3', 16.2, 1.2, .7),
   (FJ + 'llanta_charco.mp3', 17.7, 1.2, .9), (FJ + 'mototaxi_rapido_loop.mp3', 18.5, 3.0, .5), (FJ + 'mototaxi_bocina.mp3', 20.0, .5, .3), (FT + 'tr_mototaxi_aire.mp3', 21.5, 1.8, .9),
   (FJ + 'corriente_loop.mp3', 23.5, 2.6, .5), (FJ + 'salpicon_grande.mp3', 24.2, 1.2, .8), (FJ + 'rafaga.mp3', 25.9, 1.0, .5), (FJ + 'planeo_rapido_loop.mp3', 26.3, 1.2, .5), (FJ + 'salpicon_grande.mp3', 30.75, 1.0, .5), (FT + 'tr_tiburon_lento.mp3', 29.0, 2.1, .9), (FT + 'tr_ola_gigante.mp3', 30.9, 1.6, .9),
   (FT + 'tr_respiro.mp3', 32.65, .9, .7), (FJ + 'mos_laguna_loop.mp3', 33.0, 3.5, .22), (FJ + 'planeo_suave_loop.mp3', 36.5, 4.5, .3), (FJ + 'muelle_loop.mp3', 44.5, 3.0, .3)],
  'letras': [('grande', 9.0, 10.95, ['3 LUGARES REALES', 'DE HONDURAS', '-Oak Ridge · Copán · La Mosquitia'], 1290), ('palabra', 27.5, 28.0, ['SURFEÁ.'], 0), ('palabra', 28.0, 28.5, ['MANEJÁ.'], 0), ('palabra', 28.5, 29.0, ['VOLÁ.'], 0),
   ('grande', 36.7, 40.95, ['JUGÁ Y ENCONTRÁ', 'BOLETOS', '-para el sorteo de un viaje a Roatán'], 1290), ('chica', 36.7, 40.95, ['Sorteo 30 de enero de 2027. Gratis, sin compra. Aplican bases.'], 1665)]},
 '20': {'D': 20.0, 'mus': 'tr_musica20', 'tomas': [
   (0, 't4', 1.18, {}), (1.5, 'negro', 0, {}), (2.0, 't2', 1.1, {'frio': 1}), (3.0, 'tabla', .1, {'une': 'x+'}), (4.0, 'moto', 2.3, {'une': 'x+'}), (5.0, 't3', .9, {'une': 'y+'}), (6.0, 'r3', 3.3, {'une': 'x+'}), (7.0, 'pipante', .6, {'une': 'agua'}),
   (8.0, 'ola', 2.8, {'une': 'x+'}), (8.5, 'girasoles', 2.6, {'une': 'x+'}), (9.0, 'vuelo', 3.3, {'une': 'y-'}), (9.5, 't1', .3, {'une': 'y+'}), (11.5, 't5', 4.3, {'une': 'y-'}), (16.0, 'cierre', 0, {})],
  'voces': [(FT + 'tr_col_sorteo_b.mp3', 11.65, 0, 1.0, [], 0), (FT + 'tr_col_titulo_ya_b.mp3', 16.05, 0, 1.0, [], 0)],
  'fx': [(FT + 'tr_ola_gigante.mp3', 0, 1.6, .9), (FJ + 'lancha_pasa.mp3', 2.0, 1.0, .7), (FJ + 'tabla_rapida_loop.mp3', 3.0, 1.0, .5), (FJ + 'mototaxi_rapido_loop.mp3', 4.0, 1.0, .5), (FT + 'tr_mototaxi_aire.mp3', 5.0, 1.2, .9),
   (FJ + 'corriente_loop.mp3', 6.0, 2.0, .5), (FJ + 'salpicon_grande.mp3', 6.7, 1.2, .8), (FT + 'tr_tiburon_lento.mp3', 9.5, 2.1, .9), (FJ + 'planeo_suave_loop.mp3', 11.5, 4.5, .3)],
  'letras': [('grande', 2.1, 5.9, ['3 LUGARES REALES', 'DE HONDURAS', '-Oak Ridge · Copán · La Mosquitia'], 1290), ('palabra', 8.0, 8.5, ['SURFEÁ.'], 0), ('palabra', 8.5, 9.0, ['MANEJÁ.'], 0), ('palabra', 9.0, 9.5, ['VOLÁ.'], 0),
   ('grande', 11.7, 15.95, ['JUGÁ Y ENCONTRÁ', 'BOLETOS', '-para el sorteo de un viaje a Roatán'], 1290), ('chica', 11.7, 15.95, ['Sorteo 30 de enero de 2027. Gratis, sin compra. Aplican bases.'], 1665)]}}
C = CORTES[os.environ.get('CORTE', '45')]; D = C['D']; TOMAS, VOCES, FX = C['tomas'], C['voces'], C['fx']
JUEGO = {'tabla', 'ola', 'moto', 'girasoles', 'pipante', 'vuelo'}    # capturas reales: juego_NOMBRE.mp4, sin retoque de color ni efectos
GRADO = ("scale=in_color_matrix=bt709:out_color_matrix=bt709,format=gbrp,curves=master='0/0 0.25/0.235 0.75/0.772 1/1',colorbalance=rs=-0.02:bs=0.025:rh=0.02:bh=-0.02,"
         "vignette=PI/9,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv")
def ff(*a): sp.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)
def dur(f): return float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def let(s, b='Bold'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{b}.otf', s)
def espaciado(d, cx, y, t, f, fill, e):
    x = cx - (sum(d.textlength(c, font=f) for c in t) + e * (len(t) - 1)) / 2
    for c in t: d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + e

def cierre(o):
    im = Image.open(f'{A}/cuadros/5_roatan.jpg').convert('RGB').crop((0, 0, 1530, 700)).resize((1080, 1920)).filter(ImageFilter.GaussianBlur(70))
    im = Image.blend(im, Image.new('RGB', im.size, (255, 253, 248)), .9); L = Image.open(PW + '/borrador/img/logo.png').convert('RGBA'); L = L.crop(L.getbbox()); L = L.resize((960, 960 * L.height // L.width), Image.LANCZOS)
    L.putalpha(L.split()[3].point(lambda v: min(255, int(v * 2.2))))                     # bordes firmes: el color del logo sale pleno
    im.paste(L, (60, 330), L); d = ImageDraw.Draw(im); n = (14, 28, 46)
    espaciado(d, 540, 810, 'COLMILLÍN', let(136, 'Black'), n, 6); espaciado(d, 540, 968, 'RUTA CATRACHA', let(88, 'Black'), (200, 40, 34), 8)
    espaciado(d, 540, 1110, 'YA DISPONIBLE', let(74, 'Black'), n, 10); d.text((540, 1222), 'Jugá gratis en', font=let(50, 'SemiBold'), fill=n, anchor='ma'); d.text((540, 1282), 'hondurassecreta.online', font=let(80, 'ExtraBold'), fill=n, anchor='ma')
    for y, t in ((1440, 'Sorteo 30 de enero de 2027.'), (1490, 'Gratis, sin compra. Aplican bases.')): d.text((540, y), t, font=let(38, 'SemiBold'), fill=(40, 56, 74), anchor='ma')
    im.save(o)
def aviso(o, n):
    im = Image.new('RGB', (1080, 1920), (16, 40, 46)); d = ImageDraw.Draw(im); d.text((540, 880), 'AQUÍ VA JUEGO REAL', font=let(78, 'Black'), fill=(245, 178, 40), anchor='ma')
    d.text((540, 990), n, font=let(50), fill=(240, 240, 235), anchor='ma'); im.save(o)

# Solo para el avance: mientras no está la captura, su lugar lo ocupa una escena ya aprobada, rotulada.
RELLENO = {'tabla': ('t2', 1.9), 'ola': ('t2', 3.9), 'moto': ('t3', 2.6), 'girasoles': ('t3', 0), 'pipante': ('r3', 4.3), 'vuelo': ('t5', 4.0)}

def toma(i):
    t, n, a, x = TOMAS[i]; fin = TOMAS[i + 1][0] if i + 1 < len(TOMAS) else D; N = round(fin * F) - round(t * F); o = f'{W}/s{i:02d}.mp4'; v = x.get('vel', 1); src = f'{TOM}/juego_{n}.mp4' if n in JUEGO else f'{TOM}/{n}.mp4'
    if os.environ.get('REUSA') and n != 'cierre' and os.path.exists(o): return o          # REUSA=1: solo rehace la tarjeta final, los letreros y el sonido
    falta = n in JUEGO and not os.path.exists(src) and BOR
    if falta: n, a = RELLENO[n]; src = f'{TOM}/{n}.mp4'; x = {k: q for k, q in x.items() if k == 'une'}; v = 1; a = min(a, dur(src) - N / F - .05)
    cod = ['-an', '-c:v', 'libx264', '-crf', 9, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-r', F]
    if n == 'negro': ff('-f', 'lavfi', '-i', f'color=black:s=1080x1920:r={F}', '-frames:v', N, *cod, o); return o
    if os.path.exists(src):
        vf = [f'trim=start={a}', f'setpts=(PTS-STARTPTS)/{v}', f'fps={F}']
        if x.get('zoom'):
            z = x['zoom']; c = [min(max(q - .5 / z, 0), 1 - 1 / z) for q in x['foco']]; vf.append(f'crop=iw/{z}:ih/{z}:iw*{c[0]}:ih*{c[1]}')
        vf += ['scale=1080:1920:flags=lanczos', 'setsar=1', 'tpad=stop_mode=clone:stop=-1']; ent = ['-i', src]
        if x.get('onda'):
            ff(*ent, '-vf', ','.join(vf + ['setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709']), '-frames:v', N, *cod, o + '.a.mp4'); O.onda(o + '.a.mp4', o + '.b.mp4', dict(x['onda'], fps=F)); ent = ['-i', o + '.b.mp4']; vf = []
        if x.get('frio'): vf.append('colorbalance=rm=-0.05:bm=0.05:rh=-0.03:bh=0.03')   # acerca el atardecer a la luz de día del juego
        if n not in JUEGO: vf.append(GRADO)
    else:
        if n != 'cierre' and not BOR: raise SystemExit(f'falta la toma {n}')
        img = f'{A}/cuadros/{NUEVO[n]}.jpg' if n in NUEVO else f'{W}/{n}.png'
        if n == 'cierre': cierre(img)
        elif n not in NUEVO: aviso(img, n)
        ent = ['-i', img]; k = .10 if n in NUEVO else .03
        vf = [f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+{k}*on/{N}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={N}:s=1080x1920:fps={F}", 'setsar=1'] + ([] if n == 'cierre' else [GRADO])
        if n in NUEVO: vf.append("drawtext=text='cuadro fijo, falta animar':fontfile=/usr/share/fonts/opentype/inter/Inter-Medium.otf:fontsize=26:fontcolor=white@0.75:x=40:y=60")
    if x.get('empuje'):                        # acercamiento lento
        vf.append(f"scale=2160:3840:flags=lanczos,zoompan=z='1+{x['empuje']}*on/{N}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps={F},setsar=1")
    if falta: vf.append("drawtext=text='AVANCE · aquí va juego real':fontfile=/usr/share/fonts/opentype/inter/Inter-Bold.otf:fontsize=40:fontcolor=0xF5B228:borderw=4:bordercolor=black@0.7:x=(w-tw)/2:y=170")
    if x.get('entra'): vf.append(f"fade=t=in:d={x['entra']}")
    if n == 'cierre': vf.append('fade=t=in:d=0.35:color=white')
    ff(*ent, '-vf', ','.join(vf), '-frames:v', N, *cod, o); return o

def empalmes(S):
    """Une las tomas por movimiento (union.py): solo toca los cuadros pegados al corte."""
    import cv2, union as U
    def lee(p):
        c = cv2.VideoCapture(p); o = []
        while True:
            ok, f = c.read()
            if not ok: return o
            o.append(f)
    def uno(i):                                # cada toma recibe el agua o el barrido de su entrada y de su salida
        ini = TOMAS[i][3].get('une'); sal = TOMAS[i + 1][3].get('une') if i + 1 < len(TOMAS) else None
        if not ini and not sal: return S[i]
        if os.environ.get('REUSA') and os.path.exists(S[i].replace('.mp4', 'u.mp4')): return S[i].replace('.mp4', 'u.mp4')
        f = lee(S[i])
        if ini: f = U.unir(f[:1], f, ini)[1]
        if sal: f = U.unir(f, f[-1:], sal)[0]
        o = S[i].replace('.mp4', 'u.mp4'); q = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(F), '-i', '-', '-vf', 'scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv', '-c:v', 'libx264', '-crf', '9', '-preset', 'fast', '-r', str(F), o], stdin=sp.PIPE)
        for z in f: q.stdin.write(z.tobytes())
        q.stdin.close(); assert q.wait() == 0; return o
    return [uno(i) for i in range(len(S))]

def rotulos():
    """Cada letrero es un PNG transparente: subtítulos chicos abajo, el título y la letra chica del sorteo."""
    o = []
    def pon(t0, t1, dib, f=.12): im = Image.new('RGBA', (1080, 1920)); dib(ImageDraw.Draw(im)); p = f'{W}/r{len(o):02d}.png'; im.save(p); o.append((p, t0, t1, f))
    def sub(t, y=1560):
        def g(d): d.text((540, y), t, font=let(46, 'SemiBold'), fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 190), anchor='ma'); assert d.textlength(t, font=let(46, 'SemiBold')) < 1000, t
        return g
    for f, t, a, v, s, sep in VOCES:
        if not s: continue
        e = t + dur(f) - a + .15; pon(t, t + sep if len(s) > 1 else e, sub(s[0]))
        if len(s) > 1: pon(t + sep, e, sub(s[1]))
    def linea(d, y, t, f, e=6): espaciado(d, 540, y, t, f, (255, 255, 255, 255), e)
    for tipo, a, b, L, y in C['letras']:
        def g(d):
            if tipo == 'chica': d.text((540, y), L[0], font=let(29, 'SemiBold'), fill=(255, 255, 255, 255), anchor='ma'); return
            if tipo == 'palabra': linea(d, 1430, L[0], let(190, 'Black'), 4); return
            q = y
            for t in L:
                if t[0] == '-': d.text((540, q + 14), t[1:], font=let(50, 'Bold'), fill=(255, 214, 92, 255), anchor='ma'); q += 70
                else:
                    k = 150 if t == 'BOLETOS' else 92; linea(d, q, t, let(k, 'Black')); q += round(k * 1.12)
        im = Image.new('RGBA', (1080, 1920)); g(ImageDraw.Draw(im)); al = im.split()[3]; so = Image.new('RGBA', im.size)      # sombra ancha y suave: se lee sobre cualquier fondo
        so.putalpha(al.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.5)))); im = Image.alpha_composite(Image.alpha_composite(so, so), im)
        p = f'{W}/r{len(o):02d}.png'; im.save(p); o.append((p, a, b, .0 if tipo == 'palabra' else .15))
    return o

def sonido():
    inp = ['-i', SND + C['mus'] + '.mp3']; fc = [f'[0]aresample=48000,aformat=channel_layouts=stereo,volume=0.9,apad=whole_dur={D}[mu]']; vo = []; fx = []; k = 1
    for f, t, a, v, *_ in VOCES:
        inp += ['-i', f]; ms = int(t * 1000)
        fc.append(f'[{k}]atrim={a},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.01,highpass=f=80,acompressor=threshold=0.1:ratio=3:attack=8:release=120:makeup=1.8,volume={v},adelay={ms}|{ms},asetpts=N/SR/TB[v{k}]'); vo.append(f'[v{k}]'); k += 1
    for f, t, l, v in FX:
        lp = ['-stream_loop', -1] if '_loop' in f or 'lluvia' in f else []; inp += [*lp, '-i', f]; ms = int(t * 1000); L = l if lp else min(l, dur(f)); c = .04 if any(abs(t + l - z) < .11 for z in (1.5, 32.5, 11.5)) else min(.5, L / 3)
        fc.append(f'[{k}]atrim=0:{L},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={L - c}:d={c},volume={v},adelay={ms}|{ms},asetpts=N/SR/TB[x{k}]'); fx.append(f'[x{k}]'); k += 1
    fc += [''.join(vo) + f'amix=inputs={len(vo)}:normalize=0,apad=whole_dur={D},asplit=2[vo][sc]', ''.join(fx) + f'amix=inputs={len(fx)}:normalize=0,apad=whole_dur={D}[fx]',
           '[mu][fx]amix=inputs=2:normalize=0[ca];[ca][sc]sidechaincompress=threshold=0.05:ratio=4:attack=15:release=300[du]', f'[du][vo]amix=inputs=2:normalize=0,atrim=0:{D},afade=t=out:st={D - .3}:d=0.3[o]']
    ff(*inp, '-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', 48000, f'{W}/pre.wav')
    r = sp.run(['ffmpeg', '-hide_banner', '-i', f'{W}/pre.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    g = -15 - float(json.loads(re.search(r'\{[^{}]*\}\s*$', r).group())['input_i'])
    ff('-i', f'{W}/pre.wav', '-af', f'volume={g}dB,alimiter=limit=0.82:level=disabled:attack=3:release=80', '-ar', 48000, f'{W}/mezcla.wav')

if __name__ == '__main__':
    with ThreadPoolExecutor(3) as e: S = list(e.map(toma, range(len(TOMAS))))
    S = empalmes(S)
    open(f'{W}/l.txt', 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in S)); ff('-f', 'concat', '-safe', 0, '-i', f'{W}/l.txt', '-c', 'copy', f'{W}/v.mp4')
    sonido(); R = rotulos(); fc = []; c = '[0]'
    for i, (p, a, b, f) in enumerate(R):
        d = b - a; fu = f'fade=t=in:st=0:d={f}:alpha=1,fade=t=out:st={d - f}:d={f}:alpha=1' if f else 'null'
        fc.append(f'[{i + 1}]format=rgba,{fu},setpts=PTS+{a}/TB[r{i}];{c}[r{i}]overlay=eof_action=pass:format=yuv420[c{i}]'); c = f'[c{i}]'
    n = len(R) + 1
    ff('-i', f'{W}/v.mp4', *sum((['-loop', 1, '-framerate', F, '-t', round(b - a, 3), '-i', p] for p, a, b, _ in R), []), '-i', f'{W}/mezcla.wav', '-filter_complex', ';'.join(fc), '-map', c, '-map', f'{n}:a', '-t', D, '-c:v', 'libx264', '-preset', 'slow', '-crf', 18,
       '-maxrate', '14M', '-bufsize', '20M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', 48000, '-map_metadata', -1, '-movflags', '+faststart', SAL)
    print(SAL, dur(SAL))
