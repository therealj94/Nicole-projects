# Montaje Pelicula Cap 8
import sys, os, subprocess, json
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); sys.path.insert(0, D)
from lib_ov import *
EN = {'c900a': "Quick, everyone to the pickup!", 'c900b': "Oh no, it started raining!",
 'c901a': "A tree is blocking the road!", 'c901b': "Copán is close... let's keep going on foot!",
 'c902a': "Let's hold hands!", 'c902b': "Don't let go of me, okay?",
 'c903a': "Boss, the drone can't fly in this rain.", 'c903b': "I don't need a drone! I'll follow them myself.",
 'c904a': "At last! Mine!", 'c904b': "Give it back!", 'c905': "No, the bridge won't hold!",
 'c906': "Help me!", 'c907': "Boss! We can't reach you!", 'c908a': "We have to help him.", 'c908b': "All together!",
 'c909': "Colmillín, the rope!", 'c910': "Garrobín, the map!", 'c911a': "Why did you save me?",
 'c911b': "Because that's what people do.", 'c912': "Boss... these kids saved us.",
 'c913a': "Go... I'll follow you. But this time, to help.", 'c913b': "Copán is waiting for us!",
 'c914': "Look! There's Copán!"}
import json as _j
OFF = {}
SFX = {'t00': ('lluvia', .3), 't01': ('lluvia', .35), 't02': ('trueno', .45), 't03': ('lodo', .4), 't04': ('lluvia', .35), 't05': ('rio', .4), 't06': ('puente', .55),
 't07': ('rio', .35), 't08': ('lluvia', .3), 't09': ('cuerda', .45), 't10': ('agarre', .45), 't11': ('lluvia', .2), 't12': ('lluvia', .15), 't13': ('amanecer', .35), 't14': ('amanecer', .3)}
FIX = {k[:-4].split('/')[-1]: round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',k]).decode())-0.15, 2) for k in __import__('glob').glob('clips/*.mp4')}
VO = {'t00': [('c900a', 0.5), 'c900b'], 't01': [('c901a', 0.6), 'c901b'], 't02': [('c902a', 0.6), 'c902b'], 't03': [('c903a', 0.6), 'c903b'],
 't04': [('c904a', 0.5), 'c904b'], 't05': [('c905', 1.0)], 't06': [('c906', 1.2)], 't07': [('c907', 1.0)], 't08': [('c908a', 0.6), 'c908b'],
 't09': [('c909', 0.8)], 't10': [('c910', 1.0)], 't11': [('c911a', 0.8), 'c911b'], 't12': [('c912', 1.0)], 't13': [('c913a', 0.8), 'c913b'], 't14': [('c914', 1.0)]}
ORD = ['t%02d' % i for i in range(0, 15)]
SEG = [(k, VO[k], SFX[k][0], SFX[k][1], FIX.get(k, 0)) for k in ORD]
TITLE = None; MUS = 'au/music.mp3'; OUT = 'out/Pelicula_Cap09.mp4'
TAGS = [('t14', 'Copán Ruinas')]; XF = {k: 0.5 for k in ORD[:-1]}; GOLD = ()
END_TXT = None
P = 'c9_'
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
sg = {g['id']: g for g in segs}; P = 'c9_'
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
