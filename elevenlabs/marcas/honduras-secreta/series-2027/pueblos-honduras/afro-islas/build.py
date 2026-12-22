# Montaje Wanaragua
import sys, os, subprocess, json
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); sys.path.insert(0, D)
from lib_ov import *
EN = {'i01a': "We made it to Roatán!", 'i01b': "Turquoise water and hat ready!",
 'i02a': "Good morning, children!", 'i02b': "English? But aren't we in Honduras?",
 'i03': "Of course, my love. This is Honduras... and here many families have always spoken English.",
 'i04a': "It's our island English. I learned it from my grandmother, before Spanish.", 'i04b': "It's her mother tongue!",
 'i05a': "The elders tell that long ago, ships came from the Cayman Islands...", 'i05b': "...with families looking for a free life by the sea.",
 'i06': "Granny, I'm back! Hi! Do you want to learn to fish?",
 'i07a': "This is how my grandparents fished. My family lives from the sea.", 'i07b': "Traditional fishing!",
 'i08': "Hey! This hat is a collector's item!",
 'i09a': "Who wants coconut bread? Warm coconut bread!", 'i09b': "Me, me, me!",
 'i10a': "And do you celebrate your culture?", 'i10b': "Every August 1st we celebrate the day of English-speaking Afro-descendants.",
 'i11': "In Honduras we speak Spanish, native languages... and island English too!",
 'i12a': "Thank you, Miss Ivy! ...Did I say it right?", 'i12b': "Perfect, my dear!"}

SFX = {'i01':('lancha',.3),'i02':('gaviotas',.3),'i03':('pasos',.35),'i04':('mecedora',.25),'i05':('maqueta',.3),'i06':('remo',.35),'i07':('gaviotas',.25),'i08':('salpica',.45),'i09':('puerta',.35),'i10':('risa',.2),'i11':('atardecer',.3),'i12':('atardecer',.25)}
FIX = {}

VO = {'i01':['i01a','i01b'],'i02':['i02a','i02b'],'i03':['i03'],'i04':['i04a','i04b'],'i05':['i05a','i05b'],'i06':['i06'],'i07':['i07a','i07b'],'i08':[('i08',0.8)],'i09':['i09a','i09b'],'i10':['i10a','i10b'],'i11':['i11'],'i12':['i12a','i12b']}
SEG = [(k, VO[k], SFX[k][0], SFX[k][1], FIX.get(k, 0)) for k in ['i01','i02','i03','i04','i05','i06','i07','i08','i09','i10','i11','i12']]
TITLE = ('Los isleños:', 'Honduras también habla inglés'); MUS = 'au/music.mp3'; OUT = 'out/Islenos_vertical.mp4'
TAGS = [('i01', 'Roatán · Islas de la Bahía'), ('i05', 'Cuentan los abuelos')]; XF = {'i01':0.5,'i03':0.5,'i05':0.6,'i06':0.6,'i09':0.5,'i11':0.6}; GOLD = ()
END_TXT = ('¡En Honduras también se habla inglés isleño!', 'Honduras speaks island English too!', '¿Sabías que en las islas se habla inglés?', 'Did you know island English is spoken here?')
P = 'isl_'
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
sg = {g['id']: g for g in segs}; P = 'isl_'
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
