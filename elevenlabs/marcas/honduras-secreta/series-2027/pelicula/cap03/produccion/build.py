# Montaje Pelicula Cap 3
import sys, os, subprocess, json
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); sys.path.insert(0, D)
from lib_ov import *
EN = {'c301a': "Are we there yet?", 'c301b': "I can see the sea!",
 'c302': "This fort was built to protect the coast from English ships.",
 'c303': "It's made of brick... and black coral stone.",
 'c304a': "Did pirates live here?", 'c304b': "No! Soldiers who guarded the coast lived here.",
 'c305': "Drone in the air, boss.", 'c306': "Got them. They're heading for the big cannon.",
 'c307': "Chepe! Untangle me!", 'c308a': "It points toward the islands!",
 'c308b': "It's pointing to Roatán, in the Bay Islands!", 'c309': "Watch out! They're spying on us!",
 'c310': "My drone! Rude seagull!", 'c311': "Those kids are brave...",
 'c312': "To the islands, quick! Before those kids!", 'c313a': "The boat to Roatán leaves tomorrow.",
 'c313b': "They're following us... but they won't catch us."}
import json as _j
OFF = _j.load(open('offsets.json')) if os.path.exists('offsets.json') else {}
SFX = {'t01': ('carretera', .3), 't02': ('olas', .35), 't03': ('viento', .25), 't04': ('olas', .25), 't05': ('viento', .25), 't06': ('dron', .3), 't07': ('persecucion', .35), 't08': ('raspar', .3), 't09': ('dron', .3), 't10': ('gaviota', .4), 't11': ('viento', .2), 't12': ('lancha', .35), 't13': ('atardecer', .3)}
FIX = {k[:-4].split('/')[-1]: round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',k]).decode())-0.15, 2) for k in __import__('glob').glob('clips/*.mp4')}
VO = {'t01': [('c301a', 0.8), ('c301b', 2.4)], 't02': [('c302', 1.2)], 't03': [('c303', 1.0)], 't04': [('c304a', 0.6), ('c304b', 2.5)],
 't05': [('c305', 2.2)], 't06': [('c306', 1.0)], 't07': [('c307', 0.6)], 't08': [('c308a', 1.2), ('c308b', 3.0)], 't09': [('c309', 0.8)],
 't10': [('c310', 1.4)], 't11': [('c311', 1.4)], 't12': [('c312', 0.6)], 't13': [('c313a', 0.6), ('c313b', 3.2)]}
SEG = [(k, VO[k], SFX[k][0], SFX[k][1], FIX.get(k, 0)) for k in [f't{i:02d}' for i in range(1,14)]]
TITLE = None; MUS = 'au/music.mp3'; OUT = 'out/Pelicula_Cap03.mp4'
TAGS = [('t02', 'Fortaleza de San Fernando de Omoa, Cortés')]; XF = {f't{i:02d}': 0.5 for i in range(1,13)}; GOLD = ()
END_TXT = None
P = 'c3_'
def title2():
    im = cv(); g = Image.new('L', (1, 420)); [g.putpixel((0, i), int(200 * (i / 420) ** 1.3)) for i in range(420)]
    im.paste(Image.new('RGBA', (W, 420), (8, 10, 20, 255)), (0, H - 420), g.resize((W, 420))); d = ImageDraw.Draw(im)
    d.text((W / 2, 790), 'HONDURAS SECRETA', font=ImageFont.truetype(FX, 52), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(30, 15, 50))
    d.text((W / 2, 890), TITLE[0], font=fit(d, TITLE[0], FM, 120), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    d.text((W / 2, 1000), TITLE[1], font=ImageFont.truetype(FX, 54), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(30, 15, 50))
    return im
def endcard2():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im); a, b, c, e = END_TXT
    d.text((W / 2, 290), a, font=fit(d, a, FM, 120), fill=YEL, anchor='mm')
    d.text((W / 2, 390), b, font=ImageFont.truetype(FB, 44), fill=(230, 230, 230), anchor='mm')
    d.text((W / 2, 510), c, font=fit(d, c, FX, 54), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 575), e, font=fit(d, e, FB, 40), fill=(46, 190, 186), anchor='mm')
    lw = 360; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); im.alpha_composite(lg, ((W - lw) // 2, 660))
    d.text((W / 2, 660 + lg.height + 50), '@honduras.secreta', font=ImageFont.truetype(FX, 40), fill=(255, 255, 255), anchor='mm')
    return im
segs = []; t = 0.0; PRE, GAP = 0.3, 0.25
for sid, vs, sfx, vol, fixed in SEG:
    lines = []; x = PRE
    for v in vs:
        if isinstance(v, tuple): v, x = v
        vd = dur(f'vo/{v}.wav'); lines.append((v, x, vd)); x += vd + GAP
    L = max(2.4, fixed, x - GAP + 0.45)
    segs.append(dict(id=sid, start=t, len=L, lines=lines, sfx=sfx, vol=vol)); t += L
END = 0.05; TOTAL = t + END
sg = {g['id']: g for g in segs}; P = 'c3_'
ovs = []
for i, (sid, txt) in enumerate(TAGS):
    f = f'ov/{P}tag{i}.png'; tag(txt).save(f); ovs.append((f, sg[sid]['start'] + 0.4, sg[sid]['start'] + sg[sid]['len'] - 0.3))
if GOLD:
    f = f'ov/{P}tag_m.png'; tag('Hace mucho tiempo').save(f); ovs.append((f, sg[GOLD[0]]['start'] + 0.5, sg[GOLD[-1]]['start'] + sg[GOLD[-1]]['len'] - 0.5))
for g in segs:
    for i, (v, a, vd) in enumerate(g['lines']):
        e = a + vd + 0.2
        if i + 1 < len(g['lines']): e = min(e, g['lines'][i + 1][1] - 0.02)
        f = f'ov/sub_{v}.png'; sub(EN[v]).save(f); ovs.append((f, g['start'] + a, g['start'] + e))

inp = []; fc = []
GR = ',colorbalance=rs=0.10:gs=0.03:bs=-0.10:rm=0.06:bm=-0.06,eq=saturation=0.85:brightness=0.03,vignette=PI/4.5'
ext = {}
for i, g in enumerate(segs):
    if g['id'] in XF: ext[i] = ext.get(i, 0) + XF[g['id']] / 2; ext[i + 1] = ext.get(i + 1, 0) + XF[g['id']] / 2
for i, g in enumerate(segs):
    need = g['len'] + ext.get(i, 0); cd = dur(f"clips/{g['id']}.mp4"); sp = max(1.0, need / (cd - 0.05))
    inp += ['-i', f"clips/{g['id']}.mp4"]
    fc.append(f"[{i}:v]setpts={sp:.4f}*PTS,tpad=stop_mode=clone:stop_duration=2,trim=0:{need:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1{GR if g['id'] in GOLD else ''}[v{i}]")
n = len(segs); last = segs[-1]
inp += ['-sseof', '-0.15', '-i', f"clips/{last['id']}.mp4"]
fc.append(f"[{n}:v]trim=0:0.05,setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration={END}[vend]")
outs = []; i = 0
while i < n:
    cur_l = f'[v{i}]'; cur_len = segs[i]['len'] + ext.get(i, 0)
    while segs[i]['id'] in XF and i + 1 < n:
        d = XF[segs[i]['id']]; nl = segs[i + 1]['len'] + ext.get(i + 1, 0)
        fc.append(f"{cur_l}[v{i + 1}]xfade=transition=fade:duration={d}:offset={cur_len - d:.3f}[x{i}]")
        cur_l = f'[x{i}]'; cur_len = cur_len + nl - d; i += 1
    outs.append(cur_l); i += 1
fc.append(''.join(outs) + f"[vend]concat=n={len(outs) + 1}:v=1:a=0[base]")
cur = 'base'; k = n + 1
for j, (f, a, b) in enumerate(ovs):
    inp += ['-loop', '1', '-t', f'{TOTAL:.2f}', '-i', f]
    fc.append(f"[{k}:v]format=rgba,fade=in:st={a:.2f}:d=0.2:alpha=1,fade=out:st={max(a, b - 0.2):.2f}:d=0.2:alpha=1[o{j}]")
    fc.append(f"[{cur}][o{j}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[c{j}]"); cur = f'c{j}'; k += 1
fc.append(f"[{cur}]format=yuv420p[vout]")
ai = []; af = []; m = 0
for g in segs:
    for v, a, vd in g['lines']:
        ai += ['-i', f'vo/{v}.wav']; ms = int((g['start'] + a) * 1000)
        af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.25[a{m}]"); m += 1
    if g['sfx']:
        ai += ['-i', f"au/{g['sfx']}.mp3"]; ms = int(g['start'] * 1000)
        af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,aloop=loop=3:size=2e6,atrim=0:{g['len'] + 0.3:.2f},afade=in:d=0.15,afade=out:st={max(0.1, g['len'] - 0.3):.2f}:d=0.5,volume={g['vol']},adelay={ms}|{ms}[a{m}]"); m += 1
ai += ['-i', MUS]
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{TOTAL:.2f},volume=0.17,afade=in:d=0.6,afade=out:st={TOTAL - 1.2:.2f}:d=1.2[mus]")
af.append(''.join(f'[a{i}]' for i in range(m)) + f'[mus]amix=inputs={m + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[aout]')
cmd = ['ffmpeg', '-v', 'error', '-y'] + inp + ai + ['-filter_complex', ';'.join(fc + af), '-map', '[vout]', '-map', '[aout]',
       '-t', f'{TOTAL:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT]
subprocess.run(cmd, check=True)
json.dump(segs, open('out/segs.json', 'w'), indent=0)
print('total', round(TOTAL, 2))
