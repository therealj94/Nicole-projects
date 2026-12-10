# Montaje Río Plátano (Parte 1 / Parte 2).  uso: python3 build_part.py 1|2
import sys, os, subprocess, json
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); sys.path.insert(0, D)
from lib_ov import *
PART = sys.argv[1]
EN = {'p1_01': "This is my home... the Río Plátano rainforest.",
 'p1_02': "Pana! In Miskito, pana means friend.",
 'p1_03a': "Cousin! You're a macaw too!",
 'p1_03b': "In Miskito, macaw is apawa... that's why my name is Apawsa.",
 'p1_04': "And you are a limi... a jaguar.",
 'p1_04ba': "And that red feather?",
 'p1_04bb': "It belongs to someone very special... I'll tell you later.",
 'p1_05': "My river is born in the mountains and runs to the Caribbean Sea... and its whole rainforest is protected.",
 'p1_06a': "It's the Río Plátano Biosphere Reserve! A World Heritage Site since 1982.",
 'p1_06b': "And it's the largest protected area in Honduras!",
 'p1_07': "Li... water. Here the river forms lagoons, swamps and mangroves.",
 'p1_08a': "Pech, Tawahka, Miskito and Garifuna peoples live here.",
 'p1_08b': "This tasba, this land, belongs to everyone.",
 'p1_09a': "Drawings on the rocks!",
 'p1_09b': "People who lived here long ago left them.",
 'p1_10': "Rauha... parrot. And up there, a scarlet macaw, like my cousin Colmillín!",
 'p1_10b': "Now I want to take you to a very special place for me... the tree where I was born.",
 'p2_00': "I promised to tell you about my feather...",
 'p2_11': "I was born in a giant tree... with my mom.",
 'p2_12': "Back then, the sky was full of great green macaws.",
 'p2_13': "My tree was right here...",
 'p2_14': "They cut down the forest to make pastures for cattle... and sometimes they take macaws to sell them as pets.",
 'p2_15a': "The great green macaw is critically endangered! Fewer than a thousand adults are left in the world... and very few in Honduras.",
 'p2_15b': "And each pair has only one or two chicks a year.",
 'p2_16': "I don't want you to disappear!",
 'p2_16b': "My mom's name was Pankira... which in Miskito means beautiful.",
 'p2_17': "We can help: protect the forest, never buy wild birds, and report it if we see one in a cage.",
 'p2_18': "Yu... the sun. My home is beautiful. Help me keep it alive."}
if PART == '1':
    SEG = [('p1_01', ['p1_01'], 'jungle', .3, 4.6), ('p1_02', [('p1_02', 1.6)], 'wings', .45, 0), ('p1_03', [('p1_03a', 0.05), ('p1_03b', 2.5)], 'river', .25, 0),
           ('p1_04', [('p1_04ba', 0.6), ('p1_04bb', 2.45), ('p1_04', 6.3)], 'purr', .4, 0), ('p1_05', ['p1_05'], 'paddle', .35, 0), ('p1_06', ['p1_06a', 'p1_06b'], 'river', .25, 0),
           ('p1_07', [('p1_07', 2.2)], 'lagoon', .35, 0), ('p1_08', [('p1_08a', 0.3), ('p1_08b', 6.6)], 'village', .3, 0), ('p1_09', ['p1_09a', 'p1_09b'], 'glow', .4, 0),
           ('p1_10', ['p1_10'], 'parrots', .35, 0), ('p1_11', ['p1_10b'], 'wings', .35, 0)]
    TITLE = ('Apawsa, la voz', 'del río Plátano'); MUS = 'au/musica_p1.mp3'; OUT = 'out/Rio_Platano_Parte1_vertical.mp4'
    TAGS = [('p1_02', 'Río Plátano, La Mosquitia')]; XF = {'p1_06': 1.0, 'p1_07': 1.0}; GOLD = ()
    END_TXT = ('Continuará...', 'To be continued...', '¿Qué esconde la pluma de Apawsa?', "What is Apawsa's feather hiding?")
else:
    SEG = [('p1_11', ['p2_00'], 'wings', .35, 3.6), ('p2_11', ['p2_11'], 'leaves', .3, 0), ('p2_12', ['p2_12'], 'parrots', .35, 0),
           ('p2_13', [('p2_13', 3.4)], 'wind', .45, 0), ('p2_14', ['p2_14'], 'wind', .35, 0), ('p2_15', ['p2_15a', 'p2_15b'], 'wind', .25, 0),
           ('p2_16', [('p2_16', 1.4), ('p2_16b', 3.75)], 'leaves', .25, 0), ('p2_17', ['p2_17'], 'river', .3, 0), ('p2_18', ['p2_18'], 'jungle', .3, 0)]
    TITLE = ('La pluma', 'de Pankira'); MUS = 'au/musica_p2.mp3'; OUT = 'out/Rio_Platano_Parte2_vertical.mp4'
    TAGS = []; XF = {'p1_11': 1.0, 'p2_12': 1.0}; GOLD = ('p2_11', 'p2_12')
    END_TXT = ('¡Gracias por acompañarnos!', 'Thank you for joining us!', '¿Cómo cuidarías tú la selva?', 'How would you protect the rainforest?')
def title2():
    im = cv(); d = ImageDraw.Draw(im); y0 = 1400
    d.text((W / 2, y0), 'HONDURAS SECRETA' + ('  ·  PARTE 2' if PART == '2' else ''), font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(30, 15, 50))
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
sg = {g['id']: g for g in segs}; P = 'p' + PART + '_'
ovs = []; title2().save(f'ov/{P}title.png'); ovs.append((f'ov/{P}title.png', 0.3, 3.6))
for i, (sid, txt) in enumerate(TAGS):
    f = f'ov/{P}tag{i}.png'; tag(txt).save(f); ovs.append((f, sg[sid]['start'] + 0.4, sg[sid]['start'] + sg[sid]['len'] - 0.3))
if GOLD:
    f = f'ov/{P}tag_m.png'; tag('Recuerdo').save(f); ovs.append((f, sg[GOLD[0]]['start'] + 0.5, sg[GOLD[-1]]['start'] + sg[GOLD[-1]]['len'] - 0.5))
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
json.dump(segs, open(f'out/segs_p{PART}.json', 'w'), indent=0)
print('total', round(TOTAL, 2))
