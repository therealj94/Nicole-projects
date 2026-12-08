# Montaje "Los secretos del Fuerte de Omoa"
import sys, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); os.makedirs('ov', exist_ok=True); os.makedirs('out', exist_ok=True)
W, H, FPS = 1080, 1920, 24
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
FM = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/hen/PermanentMarker.ttf'
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
YEL = (255, 214, 64)
EN = {'v01': 'A castle!', 'v02': "They call it that, but no kings ever lived here. It's the San Fernando de Omoa Fortress.",
 'v03': 'It\'s shaped like a triangle… with one curved side!', 'v04': 'They designed it that way to resist better.',
 'v05': 'It is made of brick and coral stone. They started it in 1759 and finished it in 1775.', 'v06': 'Who built it?',
 'v07': 'Indigenous workers and enslaved Africans. Their hands raised every wall.', 'v08': 'Spain wanted to protect the coast from the British, and the silver that left through this port.',
 'v09': 'And was it attacked?', 'v10': 'Yes! One night the British ships arrived…', 'v11': '…they climbed the wall at night and took the silver.',
 'v12': 'But a month later the British left, and the fort went back to Spain.', 'v13': 'You can still see the cannonball marks.',
 'v14': 'And these bars?', 'v15': 'Later it was a prison, until 1959. That year it was declared a National Monument.',
 'v16': "Today it's a museum, and it's on the list to become a World Heritage Site."}
# (cuadro, voces, sfx, vol, largo_sin_voz)
SEG = [('o01', ['v01'], 'waves', .3, 0), ('o02', ['v02'], 'waves', .2, 0), ('o03', ['v03', 'v04'], 'waves', .3, 0), ('o04', [], 'macaw', .6, 2.8),
 ('o05', ['v05'], 'waves', .15, 0), ('o06', ['v06', 'v07'], None, 0, 0), ('o07', ['v08'], 'waves', .15, 0), ('o08', ['v09', 'v10'], 'night', .45, 0),
 ('o09', [], 'cannon', .9, 2.7), ('o10', [], 'splash', .8, 2.6), ('o11', [], 'impact', .85, 2.6), ('o12', ['v11'], 'ladder', .5, 0),
 ('o13', ['v12'], 'waves', .25, 0), ('o14', ['v13'], 'waves', .15, 0), ('o15', ['v14', 'v15'], None, 0, 0), ('o16', ['v16'], 'waves', .25, 0)]
BATTLE = ('o08', 'o13')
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
    sh = Image.new('RGBA', (W, 700), (10, 10, 30, 255)); sh.putalpha(g.resize((W, 700))); im.alpha_composite(sh, (0, H - 700))
    d.text((W / 2, 1440), 'HONDURAS SECRETA', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(30, 15, 50))
    d.text((W / 2, 1560), 'Los secretos del', font=fit(d, 'Los secretos del', FM, 96), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    d.text((W / 2, 1680), 'Fuerte de Omoa', font=fit(d, 'Fuerte de Omoa', FM, 110), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    return im
def tag(text, y=1720):
    im = cv(); d = ImageDraw.Draw(im); f = ImageFont.truetype(FM, 56); w = d.textlength(text, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 30, y - 50, x + w + 30, y + 46), 10, fill=(246, 236, 214, 235)); d.text((x, y - 42), text, font=f, fill=(120, 60, 20))
    return im.rotate(-2, resample=Image.BICUBIC, center=(540, y))
def endcard():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im)
    d.text((W / 2, 700), '¡Gracias por acompañarnos!', font=fit(d, '¡Gracias por acompañarnos!', FM, 100), fill=YEL, anchor='mm')
    d.text((W / 2, 800), 'Thank you for joining us!', font=ImageFont.truetype(FB, 44), fill=(230, 230, 230), anchor='mm')
    d.text((W / 2, 960), '¿Qué secreto te sorprendió más?', font=fit(d, '¿Qué secreto te sorprendió más?', FX, 52), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 1030), 'Which secret surprised you the most?', font=ImageFont.truetype(FB, 40), fill=(46, 190, 186), anchor='mm')
    lw = 440; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); im.alpha_composite(lg, ((W - lw) // 2, 1230))
    d.text((W / 2, 1230 + lg.height + 60), '@honduras.secreta', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm')
    return im
segs = []; t = 0.0; PRE, GAP = 0.35, 0.3
for sid, vs, sfx, vol, fixed in SEG:
    cd = dur(f'clips/{sid}.mp4'); lines = []; x = PRE
    for v in vs:
        vd = dur(f'vo/{v}.wav'); lines.append((v, x, vd)); x += vd + GAP
    L = max(2.4, x - GAP + 0.5) if vs else min(cd - 0.05, fixed)
    segs.append(dict(id=sid, start=t, len=L, lines=lines, sfx=sfx, vol=vol)); t += L
END = 3.6; TOTAL = t + END
ovs = []
title().save('ov/title.png'); ovs.append(('ov/title.png', 0.3, segs[0]['len'] + segs[1]['len'] - 0.05))
g8 = [g for g in segs if g['id'] == 'o08'][0]; tag('Omoa, 1779').save('ov/tag1779.png'); ovs.append(('ov/tag1779.png', g8['start'] + 0.2, g8['start'] + g8['len'] - 0.1))
for g in segs:
    for v, a, vd in g['lines']:
        f = f'ov/sub_{v}.png'; sub(EN[v]).save(f); ovs.append((f, g['start'] + a, g['start'] + a + vd + 0.2))
endcard().save('ov/end.png'); ovs.append(('ov/end.png', t, TOTAL))
inp = []; fc = []
for i, g in enumerate(segs):
    inp += ['-i', f"clips/{g['id']}.mp4"]
    fc.append(f"[{i}:v]tpad=stop_mode=clone:stop_duration=3,trim=0:{g['len']:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{i}]")
n = len(segs); last = segs[-1]
inp += ['-ss', f"{min(last['len'], dur('clips/' + last['id'] + '.mp4')) - 0.1:.3f}", '-i', f"clips/{last['id']}.mp4"]
fc.append(f"[{n}:v]trim=0:0.05,setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration={END}[vend]")
fc.append(''.join(f'[v{i}]' for i in range(n)) + f'[vend]concat=n={n + 1}:v=1:a=0[base]')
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
b0 = [g for g in segs if g['id'] == BATTLE[0]][0]['start']; b1 = [g for g in segs if g['id'] == BATTLE[1]][0]['start']
ai += ['-i', 'au/musica.mp3']
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOTAL:.2f},volume='if(between(t,{b0:.2f},{b1:.2f}),0.34,0.16)':eval=frame,afade=in:d=1,afade=out:st={TOTAL - 2:.2f}:d=2[mus]")
af.append(''.join(f'[a{i}]' for i in range(m)) + f'[mus]amix=inputs={m + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[aout]')
cmd = ['ffmpeg', '-v', 'error', '-y'] + inp + ai + ['-filter_complex', ';'.join(fc + af), '-map', '[vout]', '-map', '[aout]',
       '-t', f'{TOTAL:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'out/Fuerte_Omoa_Secretos_vertical.mp4']
subprocess.run(cmd, check=True)
json.dump(segs, open('out/segs.json', 'w'), indent=0)
print('total', round(TOTAL, 2))
