# Montaje Pelicula Cap 6
import sys, os, subprocess, json
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); sys.path.insert(0, D)
from lib_ov import *
EN = {'c601': "The Río Plátano Reserve has been a World Heritage Site since 1982.", 'c602': "Pana! In Miskito, pana means friend.",
 'c603': "My name is Apawsa. I've waited years for someone with that map.", 'c604': "My mom, Pankira, told me there used to be so many of us... now there are very few.",
 'c605': "Then this map is also for taking care of you.", 'c606': "Drone up, boss. I'm following them.",
 'c607a': "Boss, there's a nest here...", 'c607b': "Those macaws are worth a fortune!", 'c608': "My nest!",
 'c609': "No, boss. Not that.", 'c610a': "Well done, Tencha.", 'c610b': "Traitors! Both of you!",
 'c611': "They're okay!", 'c612a': "The one who knows everything is grandpa volcano, in the Gulf of Fonseca.",
 'c612b': "It's the island of Amapala!", 'c613': "We'll take care of you, Apawsa!", 'c614': "Let's head south!", 'c602b': "Apawsa! She's the special friend I told you about.", 'c604b': "The great green macaw is endangered... because of logging and because they're caught to be sold.", 'c608b': "This way! Follow Apawsa's call!", 'c611b': "Thank you, panas. You took care of my babies.", 'c612c': "Moski and I will stay to protect the nest. You follow the map.", 'c614b': "They're heading south! That treasure is still mine!"}
import json as _j
OFF = {}
SFX = {'t01': ('rio', .35), 't02': ('alas', .4), 't03': ('rio', .25), 't04': ('triste', .3), 't05': ('selva', .25), 't06': ('dron', .4), 't07': ('dron', .35), 't08': ('alas', .4), 't09': ('dron', .2), 't10': ('comico', .35), 't11': ('selva', .3), 't12': ('magia', .35), 't13': ('rugido', .4), 't14': ('noche', .35), 't02b': ('rio', .3), 't04b': ('triste', .25), 't08b': ('selva', .35), 't11b': ('selva', .25), 't12b': ('selva', .2), 't14b': ('noche', .35)}
FIX = {k[:-4].split('/')[-1]: round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',k]).decode())-0.15, 2) for k in __import__('glob').glob('clips/*.mp4')}
VO = {'t01': [('c601', 0.8)], 't02': [('c602', 1.2)], 't03': [('c603', 0.6)], 't04': [('c604', 0.6)], 't05': [('c605', 0.8)],
 't06': [('c606', 1.2)], 't07': [('c607a', 0.8), 'c607b'], 't08': [('c608', 1.0)], 't09': [('c609', 1.6)], 't10': [('c610a', 0.8), 'c610b'],
 't11': [('c611', 1.4)], 't12': [('c612a', 0.6), 'c612b'], 't13': [('c613', 1.2)], 't14': [('c614', 1.6)], 't02b': [('c602b', 0.8)], 't04b': [('c604b', 0.6)], 't08b': [('c608b', 1.0)], 't11b': [('c611b', 0.8)], 't12b': [('c612c', 0.6)], 't14b': [('c614b', 1.0)]}
ORD = ['t01','t02','t02b','t03','t04','t04b','t05','t06','t07','t08','t08b','t09','t10','t11','t11b','t12','t12b','t13','t14','t14b']
SEG = [(k, VO[k], SFX[k][0], SFX[k][1], FIX.get(k, 0)) for k in ORD]
TITLE = None; MUS = 'au/music.mp3'; OUT = 'out/Pelicula_Cap06.mp4'
TAGS = [('t02', 'Biosfera del Río Plátano')]; XF = {k: 0.5 for k in ORD[:-1]}; GOLD = ()
END_TXT = None
P = 'c6_'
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
sg = {g['id']: g for g in segs}; P = 'c6_'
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
