#!/usr/bin/env python3
"""Montaje y mezcla de las cinemáticas de Ruta Catracha, capítulo 1.
uso: python3 montar.py CARPETA_TOMAS CARPETA_TRABAJO [id ...]
CARPETA_TOMAS contiene ap_1.mp4 … fi_4.mp4 (1080p de Seedance). Los tiempos están en edl.json."""
import json, os, re, subprocess as sp, sys
from onda import onda
AQUI = os.path.dirname(os.path.abspath(__file__)); PW = os.path.abspath(AQUI + '/../..')
SND = PW + '/borrador/snd/ruta/'; OUT = PW + '/borrador/vid/ruta/'
TOMAS, W = sys.argv[1], sys.argv[2]; os.makedirs(W, exist_ok=True); os.makedirs(OUT, exist_ok=True)
EDL = json.load(open(AQUI + '/edl.json')); VOC = json.load(open(SND + 'voces.json'))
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
        n = round((s['dur'] + s.get('funde', 0)) * 30)          # funde: cola extra para el encadenado siguiente
        # Seedance entrega 24 fps. A 1,25x cada cuadro original es un cuadro a 30 fps: nítido y sin inventar nada (tomas de acción).
        # Las tomas lentas conservan su velocidad y se interpolan.
        if v == 1.25: vf = [f"trim=start={s['ini']}", 'setpts=N/30/TB', 'fps=30', 'scale=720:1280:flags=lanczos', 'setsar=1']
        else: vf = [f"trim=start={s['ini']}", f"setpts=(PTS-STARTPTS)/{v}", 'scale=720:1280:flags=lanczos', 'setsar=1',
                    'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1']
        if s.get('zoom'): vf += [f"crop=iw/{s['zoom']}:ih/{s['zoom']}", 'scale=720:1280:flags=lanczos', 'setsar=1']
        vf += ['tpad=stop_mode=clone:stop=-1']
        if s.get('color'): vf += [s['color']]
        if s.get('onda'): vf += ['setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709']   # el color del pueblo se trabaja antes del etalonaje
        else: vf += [GRADO]
        ff('-i', f"{TOMAS}/{s['f']}.mp4", '-vf', ','.join(vf), '-frames:v', n, '-an', '-c:v', 'libx264', '-crf', 8, '-preset', 'fast', '-pix_fmt', 'yuv420p', o)
        if s.get('onda'):
            onda(o, o + '.o.mp4', s['onda'])
            ff('-i', o + '.o.mp4', '-vf', GRADO, '-an', '-c:v', 'libx264', '-crf', 8, '-preset', 'fast', o)
        segs.append((o, s))
    inp = sum((['-i', o] for o, _ in segs), []); t = segs[0][1]['dur']
    fc = [f'[{i}]settb=1/30,fps=30[s{i}]' for i in range(len(segs))]; cur = '[s0]'
    for i in range(1, len(segs)):
        f = segs[i - 1][1].get('funde', 0)
        if f: fc.append(f"{cur}[s{i}]xfade=transition=fade:duration={f}:offset={t}[x{i}]")
        else: fc.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=1/30,fps=30[x{i}]")
        cur = f'[x{i}]'; t += segs[i][1]['dur']
    fin = []
    if c.get('entra'): fin.append(f"fade=t=in:d={c['entra']}")
    if c.get('negro'): fin.append(f"fade=t=out:st={c['negro'][0]}:d={c['negro'][1]}")
    fc.append(cur + ','.join(fin or ['null']) + '[v]')
    ff(*inp, '-filter_complex', ';'.join(fc), '-map', '[v]', '-t', c['dur'], '-c:v', 'libx264', '-crf', 8, '-preset', 'fast', '-pix_fmt', 'yuv420p', f'{W}/{cid}.mp4')

def voces(c, l):
    """'corte' separa una voz en dos partes para calzar la pausa con el gesto."""
    o = []
    for v in c['voces']:
        if not os.path.exists(f"{SND}{v['id']}_{l}.mp3"): print('falta la voz', v['id'], l); continue
        f = f"{SND}{v['id']}_{l}.mp3"; t = v.get('t_' + l, v['t']); g = v.get('g', 1)
        if 'corte' in v:
            a, b = v['corte'][l]; o += [(f, t, 0, a, g), (f, v['t2'], b, 99, g)]
        else: o.append((f, t, 0, 99, g))
    return o

def audio(cid, c, l):
    D = c['dur']; inp = []; fc = []; k = 0; vl = []; sl = []; ml = []
    for f, t, a, b, g in voces(c, l):
        inp += ['-i', f]; ms = int(t * 1000); fin = min(b, dur(f))
        fc.append(f"[{k}]atrim={a}:{fin},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.01,"
                  f"afade=t=out:st={fin - a - .04}:d=0.04,highpass=f=80,acompressor=threshold=0.1:ratio=3:attack=8:release=120:makeup=1.6,volume={g},adelay={ms}|{ms}[v{k}]"); vl.append(f'[v{k}]'); k += 1
    if not vl: fc.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{D}[v_]'); vl = ['[v_]']
    fc.append(''.join(vl) + f'amix=inputs={len(vl)}:normalize=0,apad=whole_dur={D},asplit=2[vo][sc]')
    for x in c['fx']:
        p = f"{SND}fx/{x['f']}.mp3"; inp += (['-stream_loop', '-1'] if x.get('hasta') else []) + ['-i', p]
        ms = int(x['t'] * 1000); L = (x['hasta'] - x['t']) if x.get('hasta') else dur(p)
        L = min(L, D - x['t']); e = min(x.get('cola', .25), L / 2)
        pit = f",asetrate=48000*{x['tono']},aresample=48000" if x.get('tono') else ''
        fc.append(f"[{k}]aresample=48000{pit},aformat=channel_layouts=stereo,atrim=0:{L},asetpts=PTS-STARTPTS,afade=t=in:d={x.get('sube', .005)},"
                  f"afade=t=out:st={L - e}:d={e},volume={x['v']},adelay={ms}|{ms}[f{k}]"); sl.append(f'[f{k}]'); k += 1
    fc.append(''.join(sl) + f'amix=inputs={len(sl)}:normalize=0,apad=whole_dur={D}[fx]')
    for m in c['musica']:
        inp += ['-i', f"{SND}mus/{m['f']}.mp3"]; ms = int(m['t'] * 1000); L = m['hasta'] - m['t']; a = m.get('ini', .1)
        fc.append(f"[{k}]atrim={a}:{a + L},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"{m.get('filtro', 'anull')},afade=t=in:d={m.get('sube', .2)},afade=t=out:st={L - m.get('cola', .4)}:d={m.get('cola', .4)},volume={m['v']},adelay={ms}|{ms}[m{k}]"); ml.append(f'[m{k}]'); k += 1
    fc.append(''.join(ml) + f'amix=inputs={len(ml)}:normalize=0,apad=whole_dur={D}[mu]')
    fc.append('[mu][fx]amix=inputs=2:normalize=0[cama];[cama][sc]sidechaincompress=threshold=0.07:ratio=2.2:attack=15:release=280[duck]')
    fc.append(f"[duck][vo]amix=inputs=2:normalize=0,atrim=0:{D},afade=t=out:st={D - c.get('cola', .25)}:d={c.get('cola', .25)}[o]")
    pre = f'{W}/{cid}_{l}_pre.wav'
    ff(*inp, '-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', 48000, pre)
    r = sp.run(['ffmpeg', '-hide_banner', '-i', pre, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    g = -16 - float(json.loads(re.search(r'\{[^{}]*\}\s*$', r).group())['input_i'])
    ff('-i', pre, '-af', f'volume={g}dB,alimiter=limit=0.82:level=disabled:attack=3:release=60', '-ar', 48000, f'{W}/{cid}_{l}.wav')

def main():
    cines = {}
    for cid, c in EDL.items():
        subs = []                                               # el mismo tramo cubre la voz en español y en inglés
        for i, v in enumerate(c['voces']):
            ini = min(v['t'], v.get('t_en', v['t'])); x = VOC.get(v['id']) or v['prov']
            fin = v['fin'] if 'corte' in v else max(v['t'] + x['dur_es'], v.get('t_en', v['t']) + x['dur_en']) + .15
            sig = min(c['voces'][i + 1]['t'], c['voces'][i + 1].get('t_en', 99)) if i + 1 < len(c['voces']) else c['dur']
            subs.append({'t0': round(ini, 2), 't1': round(min(fin, sig, c['dur']), 2), 'es': x['es'], 'en': x['en']})
        cines[cid] = {'dur': c['dur'], 'subs': subs}
        if len(sys.argv) > 3 and cid not in sys.argv[3:]: continue
        if not os.environ.get('SOLO_AUDIO'):
            imagen(cid, c)
            kb = int((c['mb'] * 8e6 / c['dur'] - 128000) / 1000)
            x = ['-c:v', 'libx264', '-preset', 'slower', '-b:v', f'{kb}k', '-maxrate', f'{int(kb * 1.8)}k', '-bufsize', f'{kb * 2}k', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', 30, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-passlogfile', f'{W}/{cid}']
            ff('-i', f'{W}/{cid}.mp4', *x, '-pass', 1, '-an', '-f', 'null', '/dev/null'); ff('-i', f'{W}/{cid}.mp4', *x, '-pass', 2, '-an', f'{W}/{cid}_v.mp4')
            ff('-ss', c['poster'], '-i', f'{W}/{cid}.mp4', '-frames:v', 1, '-q:v', 4, f'{OUT}{cid}.jpg')
        for l in ('es', 'en'):
            audio(cid, c, l)
            ff('-i', f'{W}/{cid}_v.mp4', '-i', f'{W}/{cid}_{l}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-t', c['dur'], '-movflags', '+faststart', f'{OUT}{cid}_{l}.mp4')
        print(cid, 'listo', flush=True)
    json.dump(cines, open(OUT + 'cines.json', 'w'), ensure_ascii=False, indent=1)
main()
