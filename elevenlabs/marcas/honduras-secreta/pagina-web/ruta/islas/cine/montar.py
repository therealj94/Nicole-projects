#!/usr/bin/env python3
"""Montaje y mezcla de las cinemáticas de Islas de la Bahía (copia de ruta/cine/montar.py; solo cambia rutas y cómo se guarda cines.json).
uso: python3 montar.py CARPETA_TOMAS CARPETA_TRABAJO [id ...]
CARPETA_TOMAS contiene las tomas ya pasadas por logos.py (720p, 24 cuadros). Los tiempos están en edl.json.
EDL=ruta/al/edl.json usa otro guion de montaje; los sonidos y voces de Copán se buscan también en ruta/copan/audio/."""
import json, os, re, subprocess as sp, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); PW = os.path.abspath(AQUI + '/../../..')
sys.path.insert(0, PW + '/ruta/cine'); from onda import onda
sys.path.insert(0, AQUI); from lento import lento
CIN = AQUI + '/snd/'; SND = PW + '/borrador/snd/ruta/'; OUT = PW + '/borrador/vid/ruta/'; COP = PW + '/ruta/copan/audio/'
TOMAS, W = sys.argv[1], sys.argv[2]; os.makedirs(W, exist_ok=True); os.makedirs(OUT, exist_ok=True)
RE = os.path.abspath(os.environ.get('EDL', AQUI + '/edl.json')); EDL = json.load(open(RE))
VOC = {**(json.load(open(COP + 'voces.json')) if os.path.exists(COP + 'voces.json') else {}), **json.load(open(SND + 'voces.json'))}
for x in json.load(open(AQUI + '/voces_islas.json')):              # textos aprobados; las duraciones se miden del archivo
    if all(os.path.exists(f"{SND}{x['id']}_{l}.mp3") for l in ('es', 'en')): VOC.setdefault(x['id'], {**x, **{'dur_' + l: float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f"{SND}{x['id']}_{l}.mp3"])) for l in ('es', 'en')}})
def busca(*c): return next((x for x in c if os.path.exists(x)), c[0])
def fvoz(i, l): return f'{SND}{i}_{l}.mp3'
def fmus(n): return busca(f'{SND}mus/{n}.mp3', f'{COP}mus/{n}.mp3')
# Etalonaje común, suave: sombras hacia verde azulado, luces hacia ámbar. En RGB con matriz bt709 explícita para no torcer los rojos.
GRADO = ("scale=in_color_matrix=bt709:out_color_matrix=bt709,format=gbrp,curves=master='0/0 0.25/0.245 0.75/0.765 1/1',"
         "colorbalance=rs=-0.015:bs=0.02:rh=0.015:bh=-0.015,vignette=PI/11,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
         "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv")
def ff(*a): sp.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)
def dur(f): return float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))

def imagen(cid, c):
    segs = []
    for i, s in enumerate(c['tomas']):
        o = f'{W}/{cid}_{i}.mp4'; v = s.get('vel', 1.0)
        F = c.get('fps', 30); n = round((s['dur'] + s.get('funde', 0)) * F)          # funde: cola extra para el encadenado siguiente
        # Seedance entrega 24 fps. A 1,25x cada cuadro original es un cuadro a 30 fps: nítido y sin inventar nada (tomas de acción).
        # Las tomas lentas conservan su velocidad y se interpolan.
        # Las escenas con fps 24 usan cada cuadro tal como salió: es el ritmo del cine y no inventa cuadros en la lluvia.
        ent, ini = f"{TOMAS}/{s['f']}.mp4", s['ini']
        if F == 24 and v < 1: lento(ent, o + '.l.mp4', ini, n, v); ent, ini, v = o + '.l.mp4', 0, 1.0
        if F == 24: vf = [f"trim=start={ini}", f'setpts=(PTS-STARTPTS)/{v}', 'fps=24', 'scale=720:1280:flags=lanczos', 'setsar=1']
        elif v == 1.25: vf = [f"trim=start={s['ini']}", 'setpts=N/30/TB', 'fps=30', 'scale=720:1280:flags=lanczos', 'setsar=1']
        else: vf = [f"trim=start={s['ini']}", f"setpts=(PTS-STARTPTS)/{v}", 'scale=720:1280:flags=lanczos', 'setsar=1',
                    'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1']
        # zoom: recorte sobre la toma de 1080p, antes de reducir; foco = centro del recorte (0 a 1)
        if s.get('zoom'):
            z = s['zoom']; cx, cy = s.get('foco', [.5, .5]); x, y = (min(max(q - .5 / z, 0), 1 - 1 / z) for q in (cx, cy)); vf.insert(1, f'crop=iw/{z}:ih/{z}:iw*{x}:ih*{y}')
        vf += ['tpad=stop_mode=clone:stop=-1']
        if s.get('color'): vf += [s['color']]
        if s.get('onda'): vf += ['setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709']   # el color del pueblo se trabaja antes del etalonaje
        else: vf += [GRADO]
        ff('-i', ent, *(['-r', F] if F != 30 else []), '-vf', ','.join(vf), '-frames:v', n, '-an', '-c:v', 'libx264', '-crf', 8, '-preset', 'veryfast', '-pix_fmt', 'yuv420p', o)
        if s.get('onda'):
            onda(o, o + '.o.mp4', dict(s['onda'], fps=F, **({'voz': fmus(s['onda']['voz'][4:]) if s['onda']['voz'].startswith('mus/') else SND + s['onda']['voz']} if 'voz' in s['onda'] else {})))
            ff('-i', o + '.o.mp4', '-vf', GRADO, '-an', '-c:v', 'libx264', '-crf', 8, '-preset', 'veryfast', o)
        if os.path.exists(o + '.l.mp4'): os.remove(o + '.l.mp4')
        segs.append((o, s))
    inp = sum((['-i', o] for o, _ in segs), []); t = segs[0][1]['dur']
    fc = [f'[{i}]settb=1/{F},fps={F}[s{i}]' for i in range(len(segs))]; cur = '[s0]'
    for i in range(1, len(segs)):
        f = segs[i - 1][1].get('funde', 0)
        if f: fc.append(f"{cur}[s{i}]xfade=transition=fade:duration={f}:offset={t}[x{i}]")
        else: fc.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=1/{F},fps={F}[x{i}]")
        cur = f'[x{i}]'; t += segs[i][1]['dur']
    fin = []
    if c.get('entra'): fin.append(f"fade=t=in:d={c['entra']}")
    if c.get('negro'): fin.append(f"fade=t=out:st={c['negro'][0]}:d={c['negro'][1]}")
    fc.append(cur + ','.join(fin or ['null']) + '[v]')
    ff(*inp, '-filter_complex', ';'.join(fc), '-map', '[v]', '-t', c['dur'], '-c:v', 'libx264', '-crf', 8, '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'{W}/{cid}.mp4')

def grupo(i): return 'isla' if i.startswith(('cor_ivy', 'cor_junior', 'isla_')) else 'mama' if i.startswith('cor_mama') else 'resto'

def voces(c, l):
    """'corte' separa una voz en dos partes para calzar la pausa con el gesto; 'solo' usa nada más el principio de la frase."""
    o = []
    for v in c['voces']:
        if v.get('mudo'): continue                              # solo subtítulo: la voz de Rosa va como 'frase', sin procesar
        f = fvoz(v['id'], l)
        if not os.path.exists(f): print('falta la voz', v['id'], l); continue
        t = v.get('t_' + l, v['t']); g = v.get('g', 1); q = grupo(v['id'])
        if 'corte' in v:
            a, b = v['corte'][l]; o += [(f, t, 0, a, g, q), (f, v.get('t2_' + l, v['t2']), b, 99, g, q)]
        else: o.append((f, t, v.get('ini', 0), v['solo'][l] if 'solo' in v else 99, g, q))      # ini: salta el aire del principio
    return o

def audio(cid, c, l):
    """Mezcla y además deja pistas sueltas: cama (ambiente y música), resto (Colmillín y Don Guazalo), isla (Miss Ivy y Junior) y mama."""
    D = c['dur']; inp = []; fc = []; k = 0; vl = {'isla': [], 'mama': [], 'resto': []}; sl = []; ml = []; fl = []
    for f, t, a, b, g, q in voces(c, l):
        inp += ['-i', f]; ms = int(t * 1000); fin = min(b, dur(f))
        fc.append(f"[{k}]atrim={a}:{fin},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.01,"
                  f"afade=t=out:st={fin - a - .04}:d=0.04,highpass=f=80,acompressor=threshold=0.1:ratio=3:attack=8:release=120:makeup=1.6,volume={g},adelay={ms}|{ms},asetpts=N/SR/TB[v{k}]"); vl[q].append(f'[v{k}]'); k += 1
    for q, x in vl.items():
        fc.append((''.join(x) + f'amix=inputs={len(x)}:normalize=0,' if x else 'anullsrc=r=48000:cl=stereo,') + f'apad=whole_dur={D},atrim=0:{D},asplit=2[p_{q}][q_{q}]')
    fc.append('[q_isla][q_mama][q_resto]amix=inputs=3:normalize=0,asplit=2[vo][sc]')
    for x in c['fx']:
        p = busca(f"{CIN}{x['f']}.mp3", f"{SND}fx/{x['f']}.mp3", f"{COP}fx/{x['f']}.mp3")
        inp += (['-stream_loop', '-1'] if x.get('hasta') else []) + ['-i', p]
        ms = int(x['t'] * 1000); i0 = x.get('ini', 0); L = (x['hasta'] - x['t']) if x.get('hasta') else dur(p) - i0
        L = min(L, D - x['t']); e = min(x.get('cola', .25), L / 2)
        pit = f",asetrate=48000*{x['tono']},aresample=48000" if x.get('tono') else ''
        pit += ',' + x['filtro'] if x.get('filtro') else ''
        fc.append(f"[{k}]aresample=48000{pit},aformat=channel_layouts=stereo,atrim={i0}:{i0 + L},asetpts=PTS-STARTPTS,afade=t=in:d={x.get('sube', .005)},"
                  f"afade=t=out:st={L - e}:d={e},volume={x['v']},adelay={ms}|{ms},asetpts=N/SR/TB[f{k}]"); sl.append(f'[f{k}]'); k += 1
    fc.append(''.join(sl) + f'amix=inputs={len(sl)}:normalize=0,apad=whole_dur={D}[fx]')
    for m in c['musica']:
        inp += ['-i', fmus(m['f'])]; ms = int(m['t'] * 1000); L = m['hasta'] - m['t']; a = m.get('ini', .1)
        fc.append(f"[{k}]atrim={a}:{a + L * m.get('tono', 1)},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"{(f"asetrate=48000*{m['tono']},aresample=48000,atrim=0:{L}," if m.get('tono') else '') + m.get('filtro', 'anull')},afade=t=in:d={m.get('sube', .2)},afade=t=out:st={L - m.get('cola', .4)}:d={m.get('cola', .4)},volume={m['v']},adelay={ms}|{ms},asetpts=N/SR/TB[m{k}]"); (fl if m.get('frase') else ml).append(f'[m{k}]'); k += 1
    fc.append((''.join(ml) + f'amix=inputs={len(ml)}:normalize=0,' if ml else 'anullsrc=r=48000:cl=stereo,') + f'apad=whole_dur={D},atrim=0:{D}[mu]')
    # la frase va aparte: ahí se cambia el tarareo provisional por la grabación de quien habla ch'orti'
    fc.append((''.join(fl) + f'amix=inputs={len(fl)}:normalize=0,' if fl else 'anullsrc=r=48000:cl=stereo,') + f'apad=whole_dur={D},atrim=0:{D},asplit=2[fr][p_frase]')
    fc.append(f'[mu][fx]amix=inputs=2:normalize=0[cama];[cama][sc]sidechaincompress=threshold=0.07:ratio=2.2:attack=15:release=280,atrim=0:{D},asplit=2[duck][p_cama]')
    fc.append(f"[duck][vo][fr]amix=inputs=3:normalize=0,atrim=0:{D},afade=t=out:st={D - c.get('cola', .25)}:d={c.get('cola', .25)}[o]")
    pre = f'{W}/{cid}_{l}_pre.wav'; P = ('cama', 'resto', 'isla', 'mama', 'frase')
    ff(*inp, '-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', 48000, pre, *sum((['-map', f'[p_{q}]', '-ar', 48000, f'{W}/{cid}_{l}_{q}.wav'] for q in P), []))
    r = sp.run(['ffmpeg', '-hide_banner', '-i', pre, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    g = c.get('lufs', -16) - float(json.loads(re.search(r'\{[^{}]*\}\s*$', r).group())['input_i'])
    ff('-i', pre, '-af', f'volume={g}dB,alimiter=limit=0.82:level=disabled:attack=3:release=60', '-ar', 48000, f'{W}/{cid}_{l}.wav')
    if c.get('pistas'):
        DP = os.path.dirname(RE) + '/pistas'; os.makedirs(DP, exist_ok=True)
        for q in P:
            if q == 'cama' or (fl if q == 'frase' else vl[q]): ff('-i', f'{W}/{cid}_{l}_{q}.wav', '-af', f'volume={g}dB', '-c:a', 'aac', '-b:a', '128k', f'{DP}/{cid}_{l}_{q}.m4a')

def main():
    cines = {}
    for cid, c in EDL.items():
        subs = []                                               # el mismo tramo cubre la voz en español y en inglés
        for i, v in enumerate(c['voces']):
            ini = min(v['t'], v.get('t_en', v['t'])); x = VOC.get(v['id']) or v['prov']
            fin = v['fin'] if 'fin' in v else max(v['t'] + x['dur_es'], v.get('t_en', v['t']) + x['dur_en']) + .15
            sig = min(c['voces'][i + 1]['t'], c['voces'][i + 1].get('t_en', 99)) if i + 1 < len(c['voces']) else c['dur']
            subs.append({'t0': round(ini, 2), 't1': round(min(fin, sig, c['dur']), 2), 'es': v.get('es', x['es']), 'en': v.get('en', x['en'])})
        cines[cid] = {'dur': c['dur'], 'subs': subs}
        if len(sys.argv) > 3 and cid not in sys.argv[3:]: continue
        if not os.environ.get('SOLO_AUDIO'):
            if not (os.environ.get('REUSA') and os.path.exists(f'{W}/{cid}.mp4')): imagen(cid, c)      # REUSA=1: no repite la imagen ya armada
            kb = int((c['mb'] * 8e6 / c['dur'] - (96000 if c.get('pistas') else 128000)) / 1000)
            x = ['-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{kb}k', '-maxrate', f'{int(kb * 1.8)}k', '-bufsize', f'{kb * 2}k', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', c.get('fps', 30), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-passlogfile', f'{W}/{cid}']
            ff('-i', f'{W}/{cid}.mp4', *x, '-pass', 1, '-an', '-f', 'null', '/dev/null'); ff('-i', f'{W}/{cid}.mp4', *x, '-pass', 2, '-an', f'{W}/{cid}_v.mp4')
            ff('-ss', c['poster'], '-i', f'{W}/{cid}.mp4', '-frames:v', 1, '-q:v', 4, f'{OUT}{cid}.jpg')
        for l in ('es', 'en'):
            audio(cid, c, l)
            ff('-i', f'{W}/{cid}_v.mp4', '-i', f'{W}/{cid}_{l}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '96k' if c.get('pistas') else '128k', '-t', c['dur'], '-movflags', '+faststart', f'{OUT}{cid}_{l}.mp4')
        print(cid, 'listo', flush=True)
    # se relee justo antes de escribir: otros equipos también lo tocan. Solo se agregan o actualizan las entradas isl_, sin reordenar.
    todos = json.load(open(OUT + 'cines.json')); antes = [k for k in todos if not k.startswith('isl_')]
    todos.update(cines); assert [k for k in todos if not k.startswith('isl_')] == antes
    json.dump(todos, open(OUT + 'cines.json.isl', 'w'), ensure_ascii=False, indent=1); os.replace(OUT + 'cines.json.isl', OUT + 'cines.json')
main()
