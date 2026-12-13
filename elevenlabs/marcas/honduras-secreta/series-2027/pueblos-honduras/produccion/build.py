# Montaje Amapala
import sys, os, subprocess, json
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); sys.path.insert(0, D)
from lib_ov import *
EN = {'e01a': "Today we're going to talk about some of the ethnic groups we can find in Honduras!",
 'e01b': "Ethnic groups? What are ethnic groups?",
 'e01c': "They're peoples with their own history, customs and traditions.",
 'e02': "In the west live the Lenca and the Maya-Chortí.",
 'e03': "In the mountains of Yoro and Francisco Morazán, the Tolupanes.",
 'e04': "In Olancho and Colón live the Pech... and in Olancho, the Nahua.",
 'e05': "In La Mosquitia, among rivers and jungle, the Miskito and the Tawahka.",
 'e06': "And on the coast, the Garifuna!",
 'e07': "And in the Bay Islands, the English-speaking Afro-descendants.",
 'e08': "And some of these peoples still speak their own language!",
 'e09': "Many peoples... one single Honduras!"}
import json as _j
OFF = _j.load(open('offsets.json')) if os.path.exists('offsets.json') else {}
SFX = {'e01': ('lib', .25), 'e01c': ('magic', .2), 'e02': ('occ', .3), 'e03': ('yoro', .3), 'e04': ('olancho', .3), 'e05': ('mosq', .3),
       'e06': ('costa', .3), 'e07': ('islas', .3), 'e08': ('fly', .3), 'e09': ('cheer', .35)}
FIX = {}
def o(k, d): return (k, OFF.get(k, d))
VO = {'e01': [o('e01a', 0.4), o('e01b', 4.9)], 'e01c': [o('e01c', 0.3)]}
SEG = [(k, VO.get(k, [(k, OFF.get(k, 0.4))]), SFX[k][0], SFX[k][1], FIX.get(k, 0)) for k in ['e01','e01c','e02','e03','e04','e05','e06','e07','e08','e09']]
TITLE = ('Etnias', 'de Honduras'); MUS = 'au/music.mp3'; OUT = 'out/Etnias_Honduras_vertical.mp4'
TAGS = [('e02', 'Occidente'), ('e03', 'Yoro y Francisco Morazán'), ('e04', 'Olancho y Colón'), ('e05', 'La Mosquitia'), ('e06', 'Costa norte'), ('e07', 'Islas de la Bahía')]; XF = {'e02': 0.6, 'e03': 0.6, 'e04': 0.6, 'e05': 0.6, 'e06': 0.6, 'e07': 0.6, 'e08': 0.6}; GOLD = ()
END_TXT = ('¡Gracias por acompañarnos!', 'Thank you for joining us!', '¿Qué pueblo querés conocer primero?', 'Which people do you want to meet first?')
P = 'etn_'
def title2():
    im = cv(); d = ImageDraw.Draw(im); y0 = 1400
    d.text((W / 2, y0), 'HONDURAS SECRETA' , font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(30, 15, 50))
    for i, ln in enumerate(TITLE):
        d.text((W / 2, y0 + 105 + 115 * i), ln, font=fit(d, ln, FM, 104), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    return im
def endcard2():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im); a, b, c, e = END_TXT
    d.text((W / 2, 700), a, font=fit(d, a, FM, 110), fill=YEL, anchor='mm')
    d.text((W / 2, 810), b, font=ImageFont.truetype(FB, 44), fill=(230, 230, 230), anchor='mm')
    d.text((W / 2, 960), c, font=fit(d, c, FX, 54), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 1030), e, font=fit(d, e, FB, 40), fill=(46, 190, 186), anchor='mm')
    lw = 440; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); im.alpha_composite(lg, ((W - lw) // 2, 1230))
    d.text((W / 2, 1230 + lg.height + 60), '@honduras.secreta', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm')
    return im
segs = []; t = 0.0; PRE, GAP = 0.3, 0.25
for sid, vs, sfx, vol, fixed in SEG:
    lines = []; x = PRE
    for v in vs:
        if isinstance(v, tuple): v, x = v
        vd = dur(f'vo/{v}.wav'); lines.append((v, x, vd)); x += vd + GAP
    L = max(2.4, fixed, x - GAP + 0.45)
    segs.append(dict(id=sid, start=t, len=L, lines=lines, sfx=sfx, vol=vol)); t += L
END = 4.0; TOTAL = t + END
sg = {g['id']: g for g in segs}; P = 'etn_'
ovs = []; title2().save(f'ov/{P}title.png'); ovs.append((f'ov/{P}title.png', 0.3, 3.6))
for i, (sid, txt) in enumerate(TAGS):
    f = f'ov/{P}tag{i}.png'; tag(txt).save(f); ovs.append((f, max(sg[sid]['start'] + 0.4, 3.8), sg[sid]['start'] + sg[sid]['len'] - 0.3))
if GOLD:
    f = f'ov/{P}tag_m.png'; tag('Hace mucho tiempo').save(f); ovs.append((f, sg[GOLD[0]]['start'] + 0.5, sg[GOLD[-1]]['start'] + sg[GOLD[-1]]['len'] - 0.5))
for g in segs:
    for i, (v, a, vd) in enumerate(g['lines']):
        e = a + vd + 0.2
        if i + 1 < len(g['lines']): e = min(e, g['lines'][i + 1][1] - 0.02)
        f = f'ov/sub_{v}.png'; sub(EN[v]).save(f); ovs.append((f, g['start'] + a, g['start'] + e))
endcard2().save(f'ov/{P}end.png'); ovs.append((f'ov/{P}end.png', t, TOTAL))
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
fc.append(f"[{cur}]fade=in:st=0:d=0.4,fade=out:st={TOTAL - 0.5:.2f}:d=0.5,format=yuv420p[vout]")
ai = []; af = []; m = 0
for g in segs:
    for v, a, vd in g['lines']:
        ai += ['-i', f'vo/{v}.wav']; ms = int((g['start'] + a) * 1000)
        af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.25[a{m}]"); m += 1
    if g['sfx']:
        ai += ['-i', f"au/{g['sfx']}.mp3"]; ms = int(g['start'] * 1000)
        af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,aloop=loop=3:size=2e6,atrim=0:{g['len'] + 0.3:.2f},afade=in:d=0.15,afade=out:st={max(0.1, g['len'] - 0.3):.2f}:d=0.5,volume={g['vol']},adelay={ms}|{ms}[a{m}]"); m += 1
ai += ['-i', MUS]
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{TOTAL:.2f},volume='if(lt(t,3.6),0.40,if(gt(t,{t:.2f}),0.45,0.17))':eval=frame,afade=in:d=1,afade=out:st={TOTAL - 2.5:.2f}:d=2.5[mus]")
af.append(''.join(f'[a{i}]' for i in range(m)) + f'[mus]amix=inputs={m + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[aout]')
cmd = ['ffmpeg', '-v', 'error', '-y'] + inp + ai + ['-filter_complex', ';'.join(fc + af), '-map', '[vout]', '-map', '[aout]',
       '-t', f'{TOTAL:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT]
subprocess.run(cmd, check=True)
json.dump(segs, open('out/segs.json', 'w'), indent=0)
print('total', round(TOTAL, 2))
