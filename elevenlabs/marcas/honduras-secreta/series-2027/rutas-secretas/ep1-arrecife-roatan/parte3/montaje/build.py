# Montaje Roatán Parte 3 "La bandera de la isla" — vertical + _movil
import os, subprocess, json
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); os.makedirs('ov', exist_ok=True); os.makedirs('out', exist_ok=True)
VO = '../p3vo'; W, H, FPS = 1080, 1920, 24
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
FM = '../fonts/PermanentMarker.ttf'
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
YEL = (255, 214, 64)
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
def title():
    im = cv(); d = ImageDraw.Draw(im)
    g = Image.new('L', (1, 700)); [g.putpixel((0, i), int(190 * (i / 700) ** 1.4)) for i in range(700)]
    sh = Image.new('RGBA', (W, 700), (10, 10, 30, 255)); sh.putalpha(g.resize((W, 700))); im.alpha_composite(sh, (0, H - 700))
    d.text((W / 2, 1480), 'RUTAS SECRETAS', font=ImageFont.truetype(FM, 104), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    d.text((W / 2, 1610), 'La bandera de la isla · Parte 3', font=ImageFont.truetype(FX, 50), fill=(255, 255, 255), anchor='mm', stroke_width=7, stroke_fill=(30, 15, 50))
    d.text((W / 2, 1680), 'The island flag · Part 3', font=ImageFont.truetype(FB, 38), fill=(120, 225, 220), anchor='mm', stroke_width=6, stroke_fill=(30, 15, 50))
    return im
def place(text, y=1720):
    im = cv(); d = ImageDraw.Draw(im); s = 56; f = ImageFont.truetype(FM, s)
    while d.textlength(text, font=f) > 900: s -= 2; f = ImageFont.truetype(FM, s)
    w = d.textlength(text, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 30, y - 50, x + w + 30, y + 46), 10, fill=(246, 236, 214, 235)); d.text((x, y - 42), text, font=f, fill=(120, 60, 20))
    return im.rotate(-2, resample=Image.BICUBIC, center=(540, y))
def endcard():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im)
    d.text((W / 2, 700), 'CONTINUARÁ…', font=ImageFont.truetype(FM, 120), fill=YEL, anchor='mm')
    d.text((W / 2, 800), 'To be continued…', font=ImageFont.truetype(FB, 44), fill=(230, 230, 230), anchor='mm')
    d.text((W / 2, 960), 'Parte 4: ¿por qué «caracoles»?', font=ImageFont.truetype(FX, 54), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 1030), 'Part 4: why "caracoles"?', font=ImageFont.truetype(FB, 40), fill=(46, 190, 186), anchor='mm')
    lw = 440; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); im.alpha_composite(lg, ((W - lw) // 2, 1230))
    d.text((W / 2, 1230 + lg.height + 60), '@honduras.secreta', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm')
    return im
# escena 06 re-cronometrada para que la imagen siga a las voces aprobadas
if not os.path.exists('clip06.mp4'):
    segs6 = [(0, .68, 1), (.68, 3.4, 1.25), (3.4, 5.16, 1), (5.16, 6.94, 2.62 / 1.78), (6.94, 10.04, 1)]
    fc = []; 
    for i, (a, b, k) in enumerate(segs6):
        fc.append(f'[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{k:.4f}[s{i}]')
    fc.append(''.join(f'[s{i}]' for i in range(len(segs6))) + f'concat=n={len(segs6)}:v=1:a=0,fps={FPS}[v]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'raw06.mp4', '-filter_complex', ';'.join(fc), '-map', '[v]', '-c:v', 'libx264', '-crf', '14', 'clip06.mp4'], check=True)
# (clip, duración usada, voces [(wav, inicio, [(sub_en, t0_rel, t1_rel)])], cartel)
S = [
 ('logo01.mp4', 4.2, [('01_guara', .12, [("That ship? I saw it sail away this morning…", 0, None)])], None),
 ('logo02.mp4', 10.04, [('02_samuel', .04, [("Kevin! I told you I'd come back… and I'm not alone.", 0, None)]),
                        ('02_keila', 5.0, [("I'm Keila.", 0, 1.3), ("I come from the future to tell you my great-great-grandparents' story.", 1.3, None)])], None),
 ('logo03.mp4', 6.8, [('03_kevin', .34, [("What's happening?", 0, None)]), ('03_keila', 1.92, [("Hold on tight: we're going to 1852!", 0, None)])], None),
 ('raw04.mp4', 9.6, [('04_keila', .5, [("Many families had come from the Cayman Islands.", 0, 3.4), ("They grew plantains, yams and pineapples,", 3.4, 6.35), ("and shipped them by schooner to New Orleans.", 6.35, None)])], 'Coxen Hole, Roatán · 1852'),
 ('logo05.mp4', 4.6, [('05_guara', .70, [("Look, Kevin! I can stand like a soldier too!", 0, None)])], None),
 ('clip06.mp4', 10.5, [('06_samuel', .60, [("That day they said the islands were an English colony.", 0, None)]),
                       ('06_kevin', 3.96, [("And what did Honduras say?", 0, None)]), ('06_keila', 5.78, [("That they were hers. And she never forgot.", 0, None)])], None),
 ('raw07.mp4', 8.9, [('07_keila', .6, [("Years later, Great Britain and Honduras signed the Wyke–Cruz Treaty.", 0, 5.4), ("The islands were coming home.", 5.4, None)])], 'Tratado Wyke–Cruz · 22 de abril de 1861'),
 ('logo08.mp4', 6.0, [('08_keila', .70, [("That day the island changed flags… but the people stayed.", 0, None)])], None),
 ('raw09.mp4', 6.8, [('09_keila', .8, [("“The islands you inhabit have been restored to Honduras, their rightful owner…”", 0, None)])], 'Comayagua · 24 de abril de 1861'),
 ('logo10.mp4', 12.04, [('10_keila', .08, [("Ever since, we are islanders… and we are Hondurans.", 0, None)]),
                        ('10_samuel', 4.56, [("And do you know why some of us islanders are called “caracoles”?", 0, None)]),
                        ('10_keila_b', 8.32, [("That… in the next part.", 0, None)])], None),
]
END = 3.6; t = 0; starts = []
for s in S: starts.append(t); t += s[1]
TOTAL = t + END
ovs = []; title().save('ov/title.png'); ovs.append(('ov/title.png', 0.3, S[0][1] - 0.05))
voices = []
for i, (clip, L, vs, pl) in enumerate(S):
    st = starts[i]
    for wav, at, subs in vs:
        vd = dur(f'{VO}/{wav}.wav'); voices.append((wav, st + at))
        for j, (en, a, b) in enumerate(subs):
            f = f'ov/sub_{wav}_{j}.png'; sub(en).save(f)
            ovs.append((f, st + at + a, st + at + (b if b is not None else vd + 0.2)))
    if pl:
        f = f'ov/place{i}.png'; place(pl).save(f); ovs.append((f, st + 0.3, st + min(L, 4.5)))
endcard().save('ov/end.png'); ovs.append(('ov/end.png', t, TOTAL))
inp = []; fc = []
for i, (clip, L, vs, pl) in enumerate(S):
    inp += ['-i', clip]
    fc.append(f"[{i}:v]trim=0:{L:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{i}]")
n = len(S)
inp += ['-sseof', '-0.1', '-i', S[-1][0]]
fc.append(f"[{n}:v]trim=0:0.05,setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration={END}[vend]")
fc.append(''.join(f'[v{i}]' for i in range(n)) + f'[vend]concat=n={n + 1}:v=1:a=0[base]')
cur = 'base'; k = n + 1
for j, (f, a, b) in enumerate(ovs):
    inp += ['-loop', '1', '-t', f'{TOTAL:.2f}', '-i', f]
    fc.append(f"[{k}:v]format=rgba,fade=in:st={a:.2f}:d=0.2:alpha=1,fade=out:st={max(a, b - 0.2):.2f}:d=0.2:alpha=1[o{j}]")
    fc.append(f"[{cur}][o{j}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[c{j}]"); cur = f'c{j}'; k += 1
fc.append(f"[{cur}]fade=in:st=0:d=0.4,fade=out:st={TOTAL - 0.5:.2f}:d=0.5,format=yuv420p[vout]")
af = []; m = 0
for wav, at in voices:
    inp += ['-i', f'{VO}/{wav}.wav']; ms = int(at * 1000)
    af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.25[a{m}]"); m += 1
# ambiente de agua nativo de Kling en la escena 04 (sin habla)
inp += ['-i', 'raw04.mp4']; ms = int(starts[3] * 1000)
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{S[3][1]:.2f},afade=in:d=0.4,afade=out:st={S[3][1] - 0.6:.2f}:d=0.6,volume=0.35,adelay={ms}|{ms}[a{m}]"); m += 1
inp += ['-i', 'au/m3.mp3']
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOTAL:.2f},volume=0.17,afade=in:d=1,afade=out:st={TOTAL - 2:.2f}:d=2[mus]")
af.append(''.join(f'[a{i}]' for i in range(m)) + f'[mus]amix=inputs={m + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[aout]')
OUT = 'out/Arrecife_Roatan_Parte3_vertical.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', ';'.join(fc + af), '-map', '[vout]', '-map', '[aout]', '-t', f'{TOTAL:.2f}',
                '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-b:v', '900k', '-maxrate', '1000k', '-bufsize', '1800k',
                '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', OUT.replace('.mp4', '_movil.mp4')], check=True)
json.dump(dict(starts=starts, total=TOTAL, voices=voices), open('out/segs3.json', 'w'), indent=0)
print('ok', round(TOTAL, 2))
