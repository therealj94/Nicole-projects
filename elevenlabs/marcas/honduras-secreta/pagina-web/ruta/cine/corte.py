#!/usr/bin/env python3
"""Corte continuo para mostrar y hoja de revisión. uso: python3 corte.py CARPETA_TRABAJO (la misma de montar.py)"""
import json, os, subprocess as sp, sys
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1]; EDL = json.load(open(A + '/edl.json'))
inp = []; fc = []; n = 0
for c, e in EDL.items():
    inp += ['-i', f'{W}/{c}.mp4', '-i', f'{W}/{c}_es.wav']; d = e['dur']
    fc.append(f"[{2*n}:v]fade=t=in:d=0.2,fade=t=out:st={d-.25}:d=0.25,tpad=stop_duration=0.3:stop_mode=add,settb=1/30,setsar=1[v{n}];[{2*n+1}:a]afade=t=out:st={d-.25}:d=0.25,apad=whole_dur={d+.3}[a{n}]"); n += 1
fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]')
sp.run(['ffmpeg', '-y', '-v', 'error', '-filter_complex_threads', '1', *inp, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-threads', '3', '-preset', 'medium', '-crf', '19', '-maxrate', '3200k', '-bufsize', '5M', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', f'{A}/cap1_cinematicas_es.mp4'], check=True)
w, h = 216, 384; N = 10; o = Image.new('RGB', (N * w, 4 * (h + 26)), (18, 18, 26)); dr = ImageDraw.Draw(o); f = ImageFont.load_default(18)
for r, (c, e) in enumerate(EDL.items()):
    for i in range(N):
        t = (i + .5) * e['dur'] / N
        b = sp.check_output(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', f"{A}/../../borrador/vid/ruta/{c}_es.mp4", '-frames:v', '1', '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        o.paste(Image.frombytes('RGB', (w, h), b), (i * w, r * (h + 26) + 26))
        dr.text((i * w + 4, r * (h + 26) + 2), (c + '  ' if i == 0 else '') + f'{t:.1f}s', font=f, fill=(255, 255, 255))
o.save(A + '/revision.jpg', quality=88)
