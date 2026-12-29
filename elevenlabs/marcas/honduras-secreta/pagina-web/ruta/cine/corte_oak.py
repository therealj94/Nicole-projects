#!/usr/bin/env python3
"""Video seguido de Oak Ridge para mostrar (7 escenas, subtítulos en español, tarjeta final) y hoja de revisión.
uso: python3 corte_oak.py CARPETA_TRABAJO (la misma de montar.py)"""
import json, os, shutil, subprocess as sp, sys
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1]; OUT = A + '/../../borrador/vid/ruta/'
EDL = json.load(open(A + '/edl.json')); CIN = json.load(open(OUT + 'cines.json'))
# NUEVO: carpeta con escenas nuevas aún sin publicar (con su cines.json); su guion de montaje va en EDL_NUEVO
NV = os.environ.get('NUEVO'); NC = json.load(open(NV + '/cines.json')) if NV else {}; CIN.update(NC)
if NV: EDL.update(json.load(open(os.environ['EDL_NUEVO'])))
def esc(c): return f'{NV}/{c}_es.mp4' if c in NC else f'{OUT}{c}_es.mp4'
E = ['inicio_corazon', 'oak_prologo', 'oak_robo', 'oak_cortina', 'oak_naufrago', 'oak_olla', 'oak_voz', 'oak_color']; N = .5; FIN = 6.0; MB = 23.5
hms = lambda t: f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
t0 = 0; ev = []; inp = []; fc = []
for n, c in enumerate(E):
    d = EDL[c]['dur']; v, w = f'{W}/{c}.mp4', f'{W}/{c}_es.wav'; inp += ['-i', v, '-i', w] if os.path.exists(v) and os.path.exists(w) else ['-i', esc(c)] * 2
    for s in CIN[c]['subs']: ev.append(f"Dialogue: 0,{hms(t0 + s['t0'])},{hms(t0 + s['t1'])},S,,0,0,0,,{{\\fad(120,150)}}{s['es']}")
    fc += [f'[{2*n}:v]fps=24,fade=t=in:d=0.25,fade=t=out:st={d-.35}:d=0.35,tpad=stop_duration={N}:stop_mode=add:color=black,setsar=1,format=yuv420p[v{n}]', f'[{2*n+1}:a]apad=whole_dur={d+N},atrim=0:{d+N}[a{n}]']; t0 += d + N
k = len(E); inp += ['-f', 'lavfi', '-t', str(FIN), '-i', 'color=black:s=720x1280:r=24', '-f', 'lavfi', '-t', str(FIN), '-i', 'anullsrc=r=48000:cl=stereo']
fc += [f'[{2*k}:v]setsar=1,format=yuv420p[v{k}]', f'[{2*k+1}:a]anull[a{k}]']
ev.append(f'Dialogue: 0,{hms(t0 + .6)},{hms(t0 + FIN - .2)},C,,0,0,0,,{{\\fad(900,700)}}¿Hace cuánto no le pedís\\Nuna historia a alguien\\Nque querés?')
open(W + '/sub.ass', 'w').write('''[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Inter SemiBold,37,&H00FFFFFF,&H0,&H50000000,&H90000000,0,0,0,0,100,100,0,0,1,2.4,1.5,2,58,58,150,1
Style: C,Inter Medium,46,&H00F2F6FA,&H0,&H0,&H0,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' + '\n'.join(ev) + '\n')
fc.append(''.join(f'[v{i}][a{i}]' for i in range(k + 1)) + f'concat=n={k+1}:v=1:a=1[x][a];[x]ass={W}/sub.ass[v]')
T = t0 + FIN; kb = int((MB * 8e6 / T - 160000) / 1000); g = f'{W}/corte.mkv'
sp.run(['ffmpeg', '-y', '-v', 'error', '-filter_complex_threads', '1', *inp, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-r', '24', '-c:a', 'pcm_s16le', g], check=True)
x = ['-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{kb}k', '-maxrate', '3500k', '-bufsize', '6M', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-passlogfile', f'{W}/corte']
sp.run(['ffmpeg', '-y', '-v', 'error', '-i', g, *x, '-pass', '1', '-an', '-f', 'null', '/dev/null'], check=True)
sp.run(['ffmpeg', '-y', '-v', 'error', '-i', g, *x, '-pass', '2', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', f'{W}/oak_historia_es.mp4'], check=True)
# se escribe fuera del repo, se comprueba y se copia ya terminado: un git pull --autostash a medias lo deja cortado
sp.run(['ffmpeg', '-v', 'error', '-xerror', '-i', f'{W}/oak_historia_es.mp4', '-f', 'null', '-'], check=True); shutil.copy(f'{W}/oak_historia_es.mp4', f'{A}/oak_historia_es.mp4')
w, h = 216, 384; K = 10; R = E + ['oak_pierde']; o = Image.new('RGB', (K * w, len(R) * (h + 26)), (18, 18, 26)); dr = ImageDraw.Draw(o); f = ImageFont.load_default(18)
for r, c in enumerate(R):
    for i in range(K):
        t = (i + .5) * EDL[c]['dur'] / K
        b = sp.check_output(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', esc(c), '-frames:v', '1', '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        o.paste(Image.frombytes('RGB', (w, h), b), (i * w, r * (h + 26) + 26)); dr.text((i * w + 4, r * (h + 26) + 2), (c + '  ' if i == 0 else '') + f'{t:.1f}s', font=f, fill=(255, 255, 255))
o.save(A + '/revision_oak.jpg', quality=86)
