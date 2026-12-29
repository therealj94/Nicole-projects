#!/usr/bin/env python3
"""Comprueba dónde suena de verdad cada frase: correlaciona la grabación original con el archivo terminado.
uso: python3 verifica_voces.py edl.json CARPETA_DE_VIDEOS [ext=mp4] [id ...]   Sale con 1 si alguna frase se va más de 0,08 s."""
import json, os, subprocess as sp, sys
import numpy as np
from scipy.signal import fftconvolve
A = os.path.dirname(os.path.abspath(__file__)); SND = A + '/../../borrador/snd/ruta/'; R = 8000
EDL = json.load(open(sys.argv[1])); DIR = sys.argv[2]; ext = sys.argv[3] if len(sys.argv) > 3 else 'mp4'; ids = sys.argv[4:]
def lee(f): return np.frombuffer(sp.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(R), '-af', 'highpass=f=200', '-f', 'f32le', '-']), np.float32).astype(float)
mal = 0
for cid, c in EDL.items():
    if ids and cid not in ids: continue
    for l in ('es', 'en'):
        f = f'{DIR}/{cid}_{l}.{ext}'
        if not os.path.exists(f): print('NO ESTÁ', f); mal += 1; continue
        x = lee(f); cs = np.concatenate([[0], np.cumsum(x * x)])
        for v in c['voces']:
            if v.get('mudo'): continue
            g = f"{v['id']}_{l}.mp3"; y = lee(SND + g if os.path.exists(SND + g) else os.environ.get('VOCES', SND) + '/' + g); t = v.get('t_' + l, v['t'])
            if 'corte' in v: a, b = v['corte'][l]; P = [(t, 0, a), (v.get('t2_' + l, v['t2']), b, 99)]
            else: P = [(t, v.get('ini', 0), v['solo'][l] if 'solo' in v else 99)]
            for t0, a, b in P:
                q = y[int(a * R):int(b * R)]; q = q[:len(x)]; k = fftconvolve(x, q[::-1], 'valid')
                n = k / np.sqrt(np.maximum(cs[len(q):len(q) + len(k)] - cs[:len(k)], 1e-3) * (q @ q)); i = int(np.argmax(np.abs(n))); d = i / R - t0
                e = abs(d) > .08; mal += e
                print(f"{'MAL' if e else 'ok '} {cid} {l} {v['id']:18s} debe {t0:6.2f} suena {i / R:6.2f} ({d:+.2f}) parecido {abs(n[i]):.2f}")
sys.exit(bool(mal))
