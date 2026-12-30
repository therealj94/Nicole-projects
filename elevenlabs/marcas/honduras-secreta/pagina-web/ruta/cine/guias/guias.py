#!/usr/bin/env python3
"""Monta los videos guía. uso: guias.py TOMAS JUEGO SND SALIDA [es|en] [video ...]
TOMAS: toma hablada VIDEO_IDIOMA.mp4 (1080x1920, 24 cps, con el logo ya revisado). JUEGO: tomas reales del juego y toques.json. SND: borrador/snd/ruta.
Todo sale del cuadro: 720x1280 a 30 cps, voz clara, -16 LUFS, sin subtítulos quemados. También escribe SALIDA/cines.json."""
import json, os, subprocess as sp, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from mano import mano, aro, estela
A = os.path.dirname(os.path.abspath(__file__)) + '/'; W, H, FPS, HR = 720, 1280, 30, 230
HABLA = json.load(open(A + 'habla.json')); EDL = json.load(open(A + 'edl.json'))
def ff(*a): sp.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)
def dur(f): return float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def let(s, b='Black'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{b}.otf', s)
def suave(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lee(f, t0, n, vel=1., zoom=''):
    b = sp.check_output(['ffmpeg', '-v', 'error', '-ss', f'{t0:.4f}', '-i', f, '-vf', f'setpts=(PTS-STARTPTS)/{vel},fps={FPS},scale={W}:{H}:flags=lanczos:force_original_aspect_ratio=increase,crop={W}:{H}{zoom},tpad=stop_mode=clone:stop_duration=2', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)
def rotulo(t, s=80):
    """Texto grande de 2 a 4 palabras, arriba: blanco con borde oscuro, sin caja. Cabe en el 76 % central: en teléfonos altos se recortan los lados."""
    M = W * .76 - 16; cabe = lambda L, s: max(let(s).getlength(x) for x in L) <= M; L = [t]; p = t.split()
    while not cabe(L, s): s -= 2
    if s < 70 and len(p) > 1:                       # una sola línea quedaría chica: se parte donde queden más parejas
        L = min(([' '.join(p[:k]), ' '.join(p[k:])] for k in range(1, len(p))), key=lambda q: max(let(80).getlength(x) for x in q)); s = 72
        while not cabe(L, s): s -= 2
    P = [(x, HR / 2 + (k - (len(L) - 1) / 2) * s * 1.02) for k, x in enumerate(L)]; im = Image.new('RGBA', (W, HR), (0, 0, 0, 0)); o = im.copy(); d = ImageDraw.Draw(o)
    for x, y in P: d.text((W / 2, y), x, font=let(s), fill=(0, 0, 0, 150), stroke_width=12, stroke_fill=(0, 0, 0, 150), anchor='mm')
    im.alpha_composite(o.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(im)
    for x, y in P: d.text((W / 2, y), x, font=let(s), fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(16, 28, 44, 255), anchor='mm')
    return im
def pinta(f, t, seg, l, G):
    """Sobre un cuadro de juego: estela, mano, aro y texto. t: segundos dentro del tramo."""
    im = Image.fromarray(f).convert('RGBA'); D = seg['dur']
    if G:                                           # G: [{t, x, y, abajo}] del dedo, ya en segundos del tramo
        T = [g['t'] for g in G]; ab = [g['t'] for g in G if g['abajo']]
        X = lambda u: (float(np.interp(u, T, [g['x'] for g in G])), float(np.interp(u, T, [g['y'] for g in G])))
        baja = lambda u: float(np.interp(u, T, [g['abajo'] for g in G])); a = suave((t - T[0] + .35) / .25) * suave((T[-1] + .45 - t) / .3)
        P = [X(t - .02 * k) for k in range(16, -1, -1) if t - .02 * k >= T[0] and baja(t - .02 * k) > .5]
        if seg.get('gesto') != 'toca': estela(im, P)
        for i, g in enumerate(G):
            if g['abajo'] and (i == 0 or not G[i - 1]['abajo']): aro(im, g['x'], g['y'], (t - g['t']) / .55)
        mano(im, *X(t), a, baja(t))
    for r in seg.get('texto', []):
        a = suave((t - r.get('t0', .05)) / .15) * suave((r.get('t1', D) - t) / .12)
        if a > 0:
            z = rotulo(r[l], r.get('s', 80)); k = 1 + r.get('pop', .08) * (1 - suave((t - r.get('t0', .05)) / .2)); z = z.resize((round(W * k), round(HR * k)), Image.BICUBIC); z.putalpha(z.getchannel('A').point(lambda v: round(v * a)))
            c = Image.new('RGBA', im.size, (0, 0, 0, 0)); c.paste(z, (round((W - z.width) / 2), round(r.get('y', .2) * H - z.height / 2))); im.alpha_composite(c)
    return np.asarray(im.convert('RGB'))
def hacer(v, l, TOM, JUE, SND, OUT, TOQ):
    E = EDL[v]; h = HABLA[f'{v}_{l}']; f = [[a, E.get('mueve', {}).get(l, {}).get(str(k), b), c] for k, (a, b, c) in enumerate(h['frases'])];   # «mueve»: la frase cayó en otro momento de la toma
    os.makedirs(OUT + '/ruta', exist_ok=True); mudo = f'{OUT}/{v}_{l}_mudo.mp4'
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', mudo], stdin=sp.PIPE)
    t = 0.; voz = []; fx = []; n0 = 0; ant = None
    for seg in E['tramos']:
        if 'habla' in seg:                          # frases i..j de la toma hablada
            i, j = seg['habla']; K = f'{v}_{l}'; dt = h['dur']
            fin = seg.get('despues', .2)
            if l in seg.get('toma', {}): K, u, dt, fin = seg['toma'][l]; f[i][1] = u     # este tramo sale de otra toma: [archivo, segundo en que empieza la frase, duración, cola]
            a = max(0, f[i][1] - seg.get('antes', .3)); b = min(dt, f[j][1] + f[j][2] + fin); D = b - a
            voz += [(f[k][0], t + f[k][1] - a) for k in range(i, j + 1)]; n = round((t + D) * FPS) - n0; F = lee(f'{TOM}/{K}.mp4', a, n)
        else:
            dv = dur(f'{A}voz/{seg["voz"]}_{l}.mp3') if seg.get('voz') else 0; D = max(seg.get('min', 0), seg.get('vt', .2) + dv + seg.get('cola', .25)) if not seg.get('fijo') else seg['fijo']; seg['dur'] = D
            if seg.get('voz'): voz.append((seg['voz'], t + seg.get('vt', .2)))
            n = round((t + D) * FPS) - n0; F = []; H0 = seg.get('partes') or [seg]; U = [(x['u'][l] if isinstance(x.get('u'), dict) else x.get('u', 0)) for x in H0] + [D]
            for x, u0, u1 in zip(H0, U, U[1:]):     # un tramo puede tener varias tomas de juego seguidas
                K = x['juego'] + ('_en' if l == 'en' and os.path.exists(f"{JUE}/{x['juego']}_en.mp4") else ''); ini, vel = x.get('ini', 0), x.get('vel', 1); x['dur'] = u1 - u0; m0, m1 = round(u0 * FPS), (n if u1 == D else round(u1 * FPS)); C = lee(f'{JUE}/{K}.mp4', ini, m1 - m0, vel)
                G = [dict(g, t=(g['t'] - ini) / vel) for g in TOQ.get(K, TOQ.get(x['juego'], []))] if not x.get('sin_mano') else []; G = [g for g in G if -.6 < g['t'] < u1 - u0 + .6]
                F += [pinta(C[min(k, len(C) - 1)], k / FPS, x, l, G) for k in range(m1 - m0)]
            fx += [(x[0], t + x[1], x[2]) for x in seg.get('fx', [])]
        for k in range(n):
            q = F[min(k, len(F) - 1)]
            if ant is not None and k < 4: q = np.uint8(ant * (1 - (k + 1) / 5) + q * ((k + 1) / 5))      # empalme suave de 4 cuadros, sin corte brusco
            p.stdin.write(q.tobytes())
        ant = np.asarray(F[-1], np.float32); t += D; n0 += n
    p.stdin.close(); assert p.wait() == 0; T = n0 / FPS
    i = []; g = []; m = []
    for k, (x, u) in enumerate(voz): i += ['-i', f'{A}voz/{x}_{l}.mp3']; g.append(f'[{k}]aresample=48000,adelay={round(u * 1000)}:all=1[v{k}]')
    g.append(''.join(f'[v{k}]' for k in range(len(voz))) + f'amix={len(voz)}:normalize=0:duration=longest,apad=whole_dur={T:.3f},asplit=2[voz][llave]'); c = len(voz)
    for x, u, vol in [(E['amb'][0], 0, E['amb'][1])] + fx: loop = ['-stream_loop', '-1'] if x.endswith('_loop') else []; i += [*loop, '-i', f'{SND}/fx/{x}.mp3']; g.append(f'[{c}]aresample=48000,volume={vol},adelay={round(u * 1000)}:all=1,atrim=0:{T:.3f}[e{c}]'); m.append(f'[e{c}]'); c += 1
    i += ['-ss', str(E['mus'][1]), '-i', f'{SND}/mus/{E["mus"][0]}.mp3']; g.append(f'[{c}]aresample=48000,volume={E["mus"][2]},atrim=0:{T:.3f},afade=t=in:d=0.2,afade=t=out:st={T - .7:.3f}:d=0.7[mu]'); g.append('[mu][llave]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=300[mus]')
    g.append(f'[voz][mus]{"".join(m)}amix={2 + len(m)}:normalize=0:duration=first,alimiter=limit=.9[x]'); wav = f'{OUT}/{v}_{l}.wav'; ff(*i, '-filter_complex', ';'.join(g), '-map', '[x]', '-ac', 2, '-ar', 48000, wav)
    r = sp.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; q = json.loads(r[r.rindex('{'):])
    ln = f'loudnorm=I=-16:TP=-1.5:LRA=9:linear=true:measured_I={q["input_i"]}:measured_TP={q["input_tp"]}:measured_LRA={q["input_lra"]}:measured_thresh={q["input_thresh"]}:offset={q["target_offset"]}'
    o = f'{OUT}/ruta/guia_{v}_{l}'; lim = ['-map_metadata', '-1', '-fflags', '+bitexact']
    ff('-i', mudo, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', "-crf", 23, "-maxrate", "1500k", "-bufsize", "3000k", '-g', 60, '-pix_fmt', 'yuv420p', '-af', ln, '-ar', 48000, '-c:a', 'aac', '-b:a', '128k', *lim, '-movflags', '+faststart', o + '.mp4')
    ff('-i', wav, '-af', ln, '-ar', 44100, '-b:a', '96k', *lim, o + '.mp3'); os.remove(mudo); os.remove(wav)
    if l == 'es': ff('-ss', E.get('poster', .5), '-i', o + '.mp4', '-frames:v', 1, '-q:v', 3, f'{OUT}/ruta/guia_{v}.jpg')
    print(o, round(T, 2), 's', round(os.path.getsize(o + '.mp4') / 1e6, 2), 'MB'); return T, voz
if __name__ == '__main__':
    TOM, JUE, SND, OUT = sys.argv[1:5]; r = sys.argv[5:]; L = [x for x in r if x in ('es', 'en')] or ['es', 'en']; V = [x for x in r if x in EDL] or list(EDL); TOQ = json.load(open(JUE + '/toques.json')) if os.path.exists(JUE + '/toques.json') else {}
    C = OUT + '/tiempos.json'; Z = json.load(open(C)) if os.path.exists(C) else {}
    for v in V:
        for l in L: T, voz = hacer(v, l, TOM, JUE, SND, OUT, TOQ); Z[f'{v}_{l}'] = dict(dur=round(T, 2), voz=voz)
    json.dump(Z, open(C, 'w'), indent=1)
    TX = {a[0]: a[2:4] for a in (z.split('|') for z in open(A + '../../audio/guias.py').read().split('L="""')[1].split('"""')[0].split('\n'))}; R = {}
    for v in EDL:                                   # cines.json: t0/t1 en español; t0_en/t1_en porque las frases en inglés duran distinto
        a, b = Z.get(v + '_es'), Z.get(v + '_en')
        if not a: continue
        s = []
        for k, (x, u) in enumerate(a['voz']):
            q = dict(t0=round(u, 2), t1=round(u + dur(f'{A}voz/{x}_es.mp3'), 2), es=TX[x][0], en=TX[x][1])
            if b: w = b['voz'][k][1]; q.update(t0_en=round(w, 2), t1_en=round(w + dur(f'{A}voz/{x}_en.mp3'), 2))
            s.append(q)
        R['guia_' + v] = dict(dur=a['dur'], **(dict(dur_en=b['dur']) if b else {}), subs=s)
    json.dump(R, open(OUT + '/ruta/cines.json', 'w'), ensure_ascii=False, indent=1)
