# Montaje "La ciudad escondida en la selva" (Ciudad Blanca)
import sys, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); os.makedirs('ov', exist_ok=True); os.makedirs('out', exist_ok=True)
W, H, FPS = 1080, 1920, 24
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
FM = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/hen/PermanentMarker.ttf'
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
YEL = (255, 214, 64)
EN = {'v01': "We're flying over the rainforest of La Mosquitia, in Gracias a Dios!",
 'v02': "For years people said there was a lost city in this jungle... the White City!",
 'v03': "Welcome to La Mosquitia! I'm Dulce, and this is Moski, my best friend.",
 'v04': "Hahaha! Colmillín is scared of a kitty!",
 'v05': "In 2012, a plane with a laser called LiDAR saw through the trees... and under the jungle there were pyramids and plazas!",
 'v06': "Animals here have almost never seen people.",
 'v07': "Look! Moski's spots... are glowing!",
 'v08': "In 2015 they found stone sculptures here. This is a jaguar head! That's why they call it the City of the Jaguar.",
 'v09': "Did the Maya build it?",
 'v10': "No. It was a people from here who still have no name. My grandma says our ancestors lived nearby.",
 'v11': "More than five hundred years ago, this city was full of life.",
 'v12': "Today this place is protected. You look... but you don't touch.",
 'v13': "Come back soon! The jungle will be waiting for you."}
SEG = [('c00', [], 'heli', .5, 4.6), ('c01', ['v01'], 'cabin', .3, 0), ('c02', ['v02'], 'jungle', .3, 0),
 ('c03', ['v03'], 'river', .3, 0), ('c04', ['v04'], 'growl', .5, 0), ('c05', ['v05'], 'laser', .3, 0),
 ('c06', ['v06'], 'monkeys', .35, 0), ('c07', ['v07'], 'glow', .45, 0), ('c08', ['v08'], 'jungle', .25, 0),
 ('c09', ['v09', 'v10'], 'jungle', .2, 0), ('c10', ['v11'], 'village', .3, 0), ('c11', ['v12'], 'purr', .45, 0),
 ('c12', ['v13'], 'river', .3, 0)]

def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def cv(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def sub(text, y=.075, size=44):
    im = cv(); d = ImageDraw.Draw(im); f = ImageFont.truetype(FB, size); lines = [text]
    if d.textlength(text, font=f) > 960:
        words = text.split(); best = None
        for i in range(1, len(words)):
            a, b = ' '.join(words[:i]), ' '.join(words[i:]); m = max(d.textlength(a, font=f), d.textlength(b, font=f))
            if best is None or m < best[0]: best = (m, [a, b])
        lines = best[1]
        if best[0] > 960:
            best3 = None
            for i in range(1, len(words) - 1):
                for j in range(i + 1, len(words)):
                    ls = [' '.join(words[:i]), ' '.join(words[i:j]), ' '.join(words[j:])]; m = max(d.textlength(l, font=f) for l in ls)
                    if best3 is None or m < best3[0]: best3 = (m, ls)
            lines = best3[1]
    while max(d.textlength(l, font=f) for l in lines) > 1000: size -= 2; f = ImageFont.truetype(FB, size)
    hs = size * 1.2; yy = y * H - hs * len(lines) / 2
    for ln in lines:
        w = d.textlength(ln, font=f); d.text(((W - w) / 2, yy), ln, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 235)); yy += hs
    return im
def fit(d, text, path, size, maxw=W - 90):
    while d.textlength(text, font=ImageFont.truetype(path, size)) > maxw: size -= 2
    return ImageFont.truetype(path, size)
def title():
    im = cv(); d = ImageDraw.Draw(im)
    g = Image.new('L', (1, 700)); [g.putpixel((0, i), int(190 * (i / 700) ** 1.4)) for i in range(700)]
    
    d.text((W / 2, 150), 'HONDURAS SECRETA', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(30, 15, 50))
    d.text((W / 2, 255), 'La ciudad escondida', font=fit(d, 'La ciudad escondida', FM, 104), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    d.text((W / 2, 370), 'en la selva', font=fit(d, 'en la selva', FM, 104), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    return im
def tag(text, y=1720):
    im = cv(); d = ImageDraw.Draw(im); f = fit(d, text, FM, 56, W - 160); w = d.textlength(text, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 30, y - 50, x + w + 30, y + 46), 10, fill=(246, 236, 214, 235)); d.text((x, y - 42), text, font=f, fill=(120, 60, 20))
    return im.rotate(-2, resample=Image.BICUBIC, center=(540, y))
def endcard():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im)
    d.text((W / 2, 700), '¡Gracias por acompañarnos!', font=fit(d, '¡Gracias por acompañarnos!', FM, 100), fill=YEL, anchor='mm')
    d.text((W / 2, 800), 'Thank you for joining us!', font=ImageFont.truetype(FB, 44), fill=(230, 230, 230), anchor='mm')
    d.text((W / 2, 960), '¿Qué nombre le pondrías a este pueblo?', font=fit(d, '¿Qué nombre le pondrías a este pueblo?', FX, 52), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 1030), 'What name would you give this people?', font=ImageFont.truetype(FB, 40), fill=(46, 190, 186), anchor='mm')
    lw = 440; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); im.alpha_composite(lg, ((W - lw) // 2, 1230))
    d.text((W / 2, 1230 + lg.height + 60), '@honduras.secreta', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm')
    return im
segs = []; t = 0.0; PRE, GAP = 0.35, 0.3
for sid, vs, sfx, vol, fixed in SEG:
    cd = dur(f'clips/{sid}.mp4'); lines = []; x = PRE
    for v in vs:
        vd = dur(f'vo/{v}.wav'); lines.append((v, x, vd)); x += vd + GAP
    L = max(2.4, fixed, x - GAP + 0.5)
    segs.append(dict(id=sid, start=t, len=L, lines=lines, sfx=sfx, vol=vol)); t += L
END = 3.6; TOTAL = t + END
ovs = []
title().save('ov/title.png'); ovs.append(('ov/title.png', 0.3, 3.4))
sg = {g['id']: g for g in segs}
tag('La Mosquitia, Gracias a Dios').save('ov/tag0.png'); ovs.append(('ov/tag0.png', sg['c02']['start'] + 0.3, sg['c02']['start'] + sg['c02']['len'] - 0.2))
tag('2012').save('ov/tag1.png'); ovs.append(('ov/tag1.png', sg['c05']['start'] + 0.6, sg['c05']['start'] + sg['c05']['len'] - 0.4))
tag('Hace más de 500 años').save('ov/tag2.png'); ovs.append(('ov/tag2.png', sg['c10']['start'] + 0.6, sg['c10']['start'] + sg['c10']['len'] - 0.4))
for g in segs:
    for v, a, vd in g['lines']:
        f = f'ov/sub_{v}.png'; sub(EN[v]).save(f); ovs.append((f, g['start'] + a, g['start'] + a + vd + 0.2))
endcard().save('ov/end.png'); ovs.append(('ov/end.png', t, TOTAL))
inp = []; fc = []
GR = ',colorbalance=rs=0.10:gs=0.03:bs=-0.10:rm=0.06:bm=-0.06,eq=saturation=0.8:brightness=0.03,vignette=PI/4.5'
XF = {'c04': 1.0, 'c05': 1.0, 'c09': 1.0, 'c10': 1.0}  # fundido suave de este cuadro al siguiente
ext = {}
for i, g in enumerate(segs):
    if g['id'] in XF: ext[i] = ext.get(i, 0) + XF[g['id']] / 2; ext[i + 1] = ext.get(i + 1, 0) + XF[g['id']] / 2
for i, g in enumerate(segs):
    inp += ['-i', f"clips/{g['id']}.mp4"]
    fc.append(f"[{i}:v]tpad=stop_mode=clone:stop_duration=3,trim=0:{g['len'] + ext.get(i, 0):.3f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1{GR if g['id'] in ('c10',) else ''}[v{i}]")
n = len(segs); last = segs[-1]
inp += ['-ss', f"{min(last['len'], dur('clips/' + last['id'] + '.mp4')) - 0.1:.3f}", '-i', f"clips/{last['id']}.mp4"]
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
        af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{g['len'] + 0.3:.2f},afade=in:d=0.1,afade=out:st={max(0.1, g['len'] - 0.2):.2f}:d=0.5,volume={g['vol']},adelay={ms}|{ms}[a{m}]"); m += 1
ai += ['-i', 'au/musica.mp3']
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{TOTAL:.2f},volume='if(lt(t,4.6),0.42,if(between(t,{sg["c05"]["start"]:.2f},{sg["c05"]["start"]+sg["c05"]["len"]:.2f})+between(t,{sg["c10"]["start"]:.2f},{sg["c10"]["start"]+sg["c10"]["len"]:.2f}),0.28,0.17))':eval=frame,afade=in:d=1,afade=out:st={TOTAL - 2.5:.2f}:d=2.5[mus]")
af.append(''.join(f'[a{i}]' for i in range(m)) + f'[mus]amix=inputs={m + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[aout]')
cmd = ['ffmpeg', '-v', 'error', '-y'] + inp + ai + ['-filter_complex', ';'.join(fc + af), '-map', '[vout]', '-map', '[aout]',
       '-t', f'{TOTAL:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'out/Ciudad_Blanca_vertical.mp4']
subprocess.run(cmd, check=True)
json.dump(segs, open('out/segs.json', 'w'), indent=0)
print('total', round(TOTAL, 2))
