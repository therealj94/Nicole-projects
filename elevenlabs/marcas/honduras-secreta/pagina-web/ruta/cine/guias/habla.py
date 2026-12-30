#!/usr/bin/env python3
"""Pistas de voz que guían el pico de Colmillín en cada toma hablada: voz/habla_LUGAR_IDIOMA.mp3 y habla.json (dónde empieza cada frase)."""
import json, os, subprocess as sp
A = os.path.dirname(os.path.abspath(__file__)) + '/'; O = {}
for n, L in dict(inicio=[('gui_ini_1', .3), ('gui_ini_2', .35), ('gui_ini_4', .7)], oak=[('gui_oak_1', .3), ('gui_prac', .7)], copan=[('gui_cop_1', .3), ('gui_prac', .7)], mosquitia=[('gui_mos_1', .3), ('gui_prac', .7)]).items():
    for l in ('es', 'en'):
        t = 0; e = []; i = []; f = []
        for k, (v, s) in enumerate(L):
            p = f'{A}voz/{v}_{l}.mp3'; d = float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p])); t += s; e.append([v, round(t, 3), round(d, 3)]); i += ['-i', p]; f.append(f'[{k}]aresample=48000,adelay={int(t * 1000)}:all=1[a{k}]'); t += d
        D = int(t + .5) + 1 if t + .5 > int(t + .5) else int(t + .5)
        sp.run(['ffmpeg', '-v', 'error', '-y', *i, '-filter_complex', ';'.join(f) + ';' + ''.join(f'[a{k}]' for k in range(len(L))) + f'amix={len(L)}:normalize=0,apad=whole_dur={D},atrim=0:{D}', '-ac', '1', '-b:a', '128k', '-map_metadata', '-1', f'{A}voz/habla_{n}_{l}.mp3'], check=True)
        O[f'{n}_{l}'] = dict(dur=D, frases=e); print(n, l, D, e)
json.dump(O, open(A + 'habla.json', 'w'), indent=1)
