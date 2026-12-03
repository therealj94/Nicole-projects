# Montaje Hecho en Honduras Final Omoa — uso: python3 build.py 1|2
import sys, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from spec import *
os.chdir(D); os.makedirs('ov', exist_ok=True); os.makedirs('out', exist_ok=True)
PART = sys.argv[1]; P = P1 if PART == '1' else P2
W, H, FPS = 1080, 1920, 24
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
FM = os.path.join(D, '..', 'PermanentMarker.ttf')
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
YEL = (255, 214, 64)
SFX = {'c1': ('sparkle', .3), 'c2': ('page', .3), 'c5': ('waves', .4), 'c7': ('waves', .25), 'c8': ('page', .3), 'c10': ('sparkle', .3), 'c12': ('coins', .3), 'd1': ('wings', .3), 'd2': ('paint', .35), 'd3': ('coins', .3), 'd4': ('coins', .5), 'd5': ('ribbon', .4), 'd6': ('waves', .25), 'd7': ('waves', .2), 'd8': ('glitter', .35), 'd9': ('spyglass', .45), 'd10': ('glitter', .3), 'd11': ('confetti', .45), 'd12': ('waves', .2)}
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def cv(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def sub(text, y=.075, size=44):
    im = cv(); d = ImageDraw.Draw(im); lines = text.split('\n')
    f = ImageFont.truetype(FB, size)
    # partir en 2 líneas si es largo
    if len(lines) == 1 and d.textlength(text, font=f) > 960:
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
    d.text((W / 2, 1420), 'HECHO EN HONDURAS', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(30, 15, 50))
    d.text((W / 2, 1540), TITLE[0], font=fit(d, TITLE[0], FM, 100), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    fs = 84
    while d.textlength(TITLE[1], font=ImageFont.truetype(FM, fs)) > W - 80: fs -= 2
    d.text((W / 2, 1660), TITLE[1], font=ImageFont.truetype(FM, fs), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    t = 'Parte 1 · La idea' if PART == '1' else 'Parte 2 · El taller y el fuerte'
    d.text((W / 2, 1775), t, font=ImageFont.truetype(FX, 50), fill=(255, 255, 255), anchor='mm', stroke_width=7, stroke_fill=(30, 15, 50))
    return im
def place(text, y=1720):
    im = cv(); d = ImageDraw.Draw(im); f = ImageFont.truetype(FM, 56); w = d.textlength(text, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 30, y - 50, x + w + 30, y + 46), 10, fill=(246, 236, 214, 235)); d.text((x, y - 42), text, font=f, fill=(120, 60, 20))
    return im.rotate(-2, resample=Image.BICUBIC, center=(540, y))
def endcard():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im)
    if PART == '1':
        d.text((W / 2, 720), 'CONTINUARÁ…', font=ImageFont.truetype(FM, 120), fill=YEL, anchor='mm')
        d.text((W / 2, 820), 'To be continued…', font=ImageFont.truetype(FB, 44), fill=(230, 230, 230), anchor='mm')
        d.text((W / 2, 980), 'Parte 2: el taller y el fuerte', font=ImageFont.truetype(FX, 58), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, 1050), 'Part 2: the workshop and the fort', font=ImageFont.truetype(FB, 40), fill=(46, 190, 186), anchor='mm')
    else:
        d.text((W / 2, 700), '¡Gracias por acompañarnos!', font=fit(d, '¡Gracias por acompañarnos!', FM, 100), fill=YEL, anchor='mm')
        d.text((W / 2, 800), 'Thank you for joining us!', font=ImageFont.truetype(FB, 44), fill=(230, 230, 230), anchor='mm')
        d.text((W / 2, 960), '¿Cuál traje fue tu favorito?', font=ImageFont.truetype(FX, 52), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, 1030), 'Which costume was your favorite?', font=ImageFont.truetype(FB, 40), fill=(46, 190, 186), anchor='mm')
    lw = 440; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); im.alpha_composite(lg, ((W - lw) // 2, 1230))
    d.text((W / 2, 1230 + lg.height + 60), '@honduras.secreta', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm')
    return im
# línea de tiempo
segs = []; t = 0.0
for s in P:
    sid, w, line, en, scene, typ, refs = s
    cd = dur(f'clips/{sid}.mp4'); vd = dur(f'vo/{sid}.wav') if w != '-' else 0
    pre = 0.35
    L = max(2.4, pre + vd + 0.55) if w != '-' else min(cd - 0.05, 4.2)
    segs.append(dict(id=sid, start=t, len=L, vo=vd, pre=pre, en=en)); t += L
END = 3.6; TOTAL = t + END
# overlays
ovs = []
title().save('ov/title.png'); ovs.append(('ov/title.png', 0.3, segs[0]['len'] - 0.05))
for g in segs:
    if not g['en']: continue
    f = f"ov/sub_{g['id']}.png"; sub(g['en']).save(f); ovs.append((f, g['start'] + g['pre'], g['start'] + g['pre'] + g['vo'] + 0.2))
endcard().save(f'ov/end{PART}.png'); ovs.append((f'ov/end{PART}.png', t, TOTAL))
# video
inp = []; fc = []
for i, g in enumerate(segs):
    inp += ['-i', f"clips/{g['id']}.mp4"]
    fc.append(f"[{i}:v]tpad=stop_mode=clone:stop_duration=3,trim=0:{g['len']:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{i}]")
n = len(segs)
last = segs[-1]['id']
inp += ['-ss', f"{segs[-1]['len'] - 0.1:.3f}", '-i', f'clips/{last}.mp4']
fc.append(f"[{n}:v]trim=0:0.05,setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration={END}[vend]")
fc.append(''.join(f'[v{i}]' for i in range(n)) + f'[vend]concat=n={n + 1}:v=1:a=0[base]')
cur = 'base'; k = n + 1
for j, (f, a, b) in enumerate(ovs):
    inp += ['-loop', '1', '-t', f'{TOTAL:.2f}', '-i', f]
    fc.append(f"[{k}:v]format=rgba,fade=in:st={a:.2f}:d=0.2:alpha=1,fade=out:st={max(a, b - 0.2):.2f}:d=0.2:alpha=1[o{j}]")
    fc.append(f"[{cur}][o{j}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[c{j}]"); cur = f'c{j}'; k += 1
fc.append(f"[{cur}]fade=in:st=0:d=0.4,fade=out:st={TOTAL - 0.5:.2f}:d=0.5,format=yuv420p[vout]")
# audio
ai = []; af = []; m = 0
for g in [g for g in segs if g['vo'] > 0]:
    ai += ['-i', f"vo/{g['id']}.wav"]; ms = int((g['start'] + g['pre']) * 1000)
    af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.25[a{m}]"); m += 1
for g in segs:
    if g['id'] in SFX:
        nm, vol = SFX[g['id']]; ai += ['-i', f'au/{nm}.mp3']; ms = int(g['start'] * 1000)
        af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{g['len'] + 0.3:.2f},afade=in:d=0.2,afade=out:st={max(0.1, g['len'] - 0.2):.2f}:d=0.5,volume={vol},adelay={ms}|{ms}[a{m}]"); m += 1
ai += ['-i', f'au/m{PART}.mp3']
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOTAL:.2f},volume=0.17,afade=in:d=1,afade=out:st={TOTAL - 2:.2f}:d=2[mus]")
af.append(''.join(f'[a{i}]' for i in range(m)) + f'[mus]amix=inputs={m + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[aout]')
cmd = ['ffmpeg', '-v', 'error', '-y'] + inp + ai + ['-filter_complex', ';'.join(fc + af), '-map', '[vout]', '-map', '[aout]',
       '-t', f'{TOTAL:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'out/HechoEnHonduras_Final_Omoa_Parte{PART}_vertical.mp4']
subprocess.run(cmd, check=True)
json.dump(segs, open(f'out/segs{PART}.json', 'w'), indent=0)
print('total', round(TOTAL, 2))
