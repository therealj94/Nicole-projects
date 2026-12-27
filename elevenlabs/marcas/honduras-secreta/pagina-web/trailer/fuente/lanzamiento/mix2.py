# Mezcla del tráiler de lanzamiento: música + voz de Colmillín + sonidos de la app (toques sacados de cap/*.taps.json)
import json, subprocess, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0]]
import render2 as R
APPS = R.APP + 'snd/'
TOTAL = R.TOTAL; END = R.END; GA0 = R.GA0
vo = json.load(open('vo_plan.json'))
sfx = []  # (archivo, t, volumen)
def a(f, t, g=1.0): sfx.append((f, t, g))
# toques reales de la grabación -> sonido "tap" de la app
for seg in R.S:
    if seg['kind'] != 'phone': continue
    scr = seg['screens']
    for j, (s0, s1, name, st, sp) in enumerate(scr):
        s1 = min(s1, seg['t1'] - seg['t0'])
        for n, x, y, kind in R.taps_of(name):
            if kind == 'drag': continue
            tt = seg['t0'] + s0 + (n / 30. - st) / sp
            if seg['t0'] + s0 <= tt < seg['t0'] + s1 - .05:
                a(APPS + 'tap.mp3', tt, .55)
                if name == 'cruza': a(APPS + 'pet/flap1.mp3', tt + .03, .6)
# cortes -> whoosh
for i, seg in enumerate(R.S[1:]):
    if seg['tin'] == 'flash': a('au/flash.mp3', seg['t0'] - .15, .6)
    else: a('au/whoosh1.mp3' if i % 2 else 'au/whoosh2.mp3', seg['t0'] - .3, .5)
for (t0, t1, txt, col, sub) in R.TITLES: a('au/pop.mp3', t0, .35)
a('au/impact.mp3', 0.0, .9); a('au/flash.mp3', 2.65, .7)
a(APPS + 'pet/munch1.mp3', 12.7, .8); a(APPS + 'pet/wear1.mp3', 13.8, .8); a(APPS + 'pet/shake1.mp3', 14.7, .7); a(APPS + 'pet/repic1.mp3', 15.45, .9)
a(APPS + 'pet/flap1.mp3', 21.0, .6); a(APPS + 'pet/flap2.mp3', 21.6, .6); a(APPS + 'pet/flap1.mp3', 22.3, .6)
a(APPS + 'pet/sparkle1.mp3', 23.3, .8); a(APPS + 'fanfare.mp3', 23.45, .6)
a(APPS + 'coin.mp3', 24.5, .7); a(APPS + 'coin.mp3', 27.1, .7)
a(APPS + 'pet/pop1.mp3', 28.2, .6); a(APPS + 'pet/pop2.mp3', 29.0, .6); a(APPS + 'pet/pop3.mp3', 29.7, .6)
a(APPS + 'pet/munch2.mp3', 31.0, .6); a(APPS + 'pet/munch3.mp3', 32.2, .6)
a(APPS + 'fanfare.mp3', 33.5, .6); a(APPS + 'pet/sparkle2.mp3', 37.6, .6)
a(APPS + 'pet/coins1.mp3', 53.4, .8); a('au/tickets.mp3', 56.3, .7)
a('au/impact.mp3', GA0, .6); a('au/tickets.mp3', GA0 + .3, .7); a(APPS + 'pet/sparkle3.mp3', GA0 + 1.4, .6)
a(APPS + 'pet/jingle1.mp3', 70.8, .5); a('au/flash.mp3', END - .1, .7); a(APPS + 'fanfare.mp3', END + .9, .6)
# Guardar en ¡Cruzá!
cz = [s for s in R.S if s['kind'] == 'phone' and s['land']][0]; st, sp = cz['screens'][0][3], cz['screens'][0][4]
tp = [n for n, x, y, k in R.taps_of('cruza')]
tg = cz['t0'] + (tp[-1] / 30. - st) / sp
a(APPS + 'pet/coins1.mp3', tg + .1, .9); a(APPS + 'pet/sparkle1.mp3', tg + .2, .7)
print('guardar en', round(tg, 2), 'sfx', len(sfx))

inp = ['-i', APPS + 'intro.mp3', '-i', 'au/music.mp3', '-i', 'au/music.mp3']; fc = []; n = 3
fc.append("[0]atrim=0:6.2,asetpts=PTS-STARTPTS,afade=t=out:st=5.4:d=0.8,volume=0.9[m0]")
fc.append("[1]atrim=0:44.6,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.6,afade=t=out:st=43.6:d=1.0,adelay=5200|5200[m1]")
fc.append("[2]atrim=27.6,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=1.0,adelay=48800|48800[m2]")
fc.append(f"[m0][m1][m2]amix=inputs=3:normalize=0,atrim=0:{TOTAL}[mus]")
vl = []
for v in vo:
    inp += ['-i', v['f']]; d = int(v['t'] * 1000)
    fc.append(f"[{n}]aresample=48000,aformat=channel_layouts=stereo,volume=1.0,adelay={d}|{d}[v{n}]"); vl.append(f"[v{n}]"); n += 1
fc.append("".join(vl) + f"amix=inputs={len(vl)}:normalize=0,asplit=2[vo][vsc0]"); fc.append(f"[vsc0]apad=whole_dur={TOTAL}[vsc]")
sl = []
for f, t, g in sfx:
    inp += ['-i', f]; d = max(0, int(t * 1000))
    fc.append(f"[{n}]aresample=48000,aformat=channel_layouts=stereo,volume={g * 0.5},adelay={d}|{d}[s{n}]"); sl.append(f"[s{n}]"); n += 1
fc.append("".join(sl) + f"amix=inputs={len(sl)}:normalize=0[sfx]")
fc.append("[mus]aresample=48000,aformat=channel_layouts=stereo,volume=0.85[mus2]")
fc.append("[mus2][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=450:makeup=1[duck]")
fc.append(f"[duck][vo][sfx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL - 1.0}:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=9[out]")
subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', 'out/mix.wav'], check=True)
