# Montaje Kevin y las estatuas · Llegan los garífunas · Parte 2. uso: python3 build.py
import sys, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from spec import *
os.chdir(D)
W, H, FPS = 1080, 1920, 24
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
FM = os.path.join(D, '..', 'hen', 'PermanentMarker.ttf')
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
YEL = (255, 214, 64); INK = (30, 15, 50)
PD = {x[0]: x for x in P}
ORDER = [x[0] for x in P]
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def cv(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def sub(text, y=.075, size=44):
    im = cv(); d = ImageDraw.Draw(im); lines = text.split('\n'); f = ImageFont.truetype(FB, size)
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
def shade(im, h=620):
    g = Image.new('L', (1, h)); [g.putpixel((0, i), int(185 * (i / h) ** 1.4)) for i in range(h)]
    sh = Image.new('RGBA', (W, h), (20, 8, 25, 255)); sh.putalpha(g.resize((W, h))); im.alpha_composite(sh, (0, H - h))
def title():
    im = cv(); shade(im); d = ImageDraw.Draw(im)
    d.text((W / 2, 1500), 'KEVIN Y LAS ESTATUAS', font=ImageFont.truetype(FM, 92), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=INK)
    d.text((W / 2, 1615), 'Llegan los garífunas · Parte 2', font=fit(d, 'Llegan los garífunas · Parte 2', FX, 54), fill=(255, 255, 255), anchor='mm', stroke_width=7, stroke_fill=INK)
    d.text((W / 2, 1700), 'The Garífuna arrive · Part 2', font=ImageFont.truetype(FB, 38), fill=(220, 220, 220), anchor='mm', stroke_width=5, stroke_fill=INK)
    return im
def card(text, y=1730):
    im = cv(); d = ImageDraw.Draw(im); f = fit(d, text, FM, 58, W - 160); w = d.textlength(text, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 32, y - 52, x + w + 32, y + 48), 12, fill=(255, 214, 64, 240), outline=INK, width=5)
    d.text((W / 2, y - 2), text, font=f, fill=INK, anchor='mm')
    return im.rotate(-2, resample=Image.BICUBIC, center=(540, y))
def endcard():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im)
    lw = 620; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); im.alpha_composite(lg, ((W - lw) // 2, 470))
    d.text((W / 2, 860), 'Lengua, danza y música garífuna', font=fit(d, 'Lengua, danza y música garífuna', FM, 70), fill=YEL, anchor='mm')
    d.text((W / 2, 950), 'Patrimonio de la Humanidad · UNESCO', font=ImageFont.truetype(FB, 40), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 1005), 'Garífuna language, dance and music: UNESCO heritage', font=fit(d, 'Garífuna language, dance and music: UNESCO heritage', FB, 32), fill=(200, 200, 200), anchor='mm')
    d.text((W / 2, 1160), 'Próximo episodio: MORAZÁN', font=ImageFont.truetype(FX, 56), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 1230), 'Next episode: Morazán', font=ImageFont.truetype(FB, 38), fill=(46, 190, 186), anchor='mm'); return im
# línea de tiempo
segs = []; t = 0.0
ON = json.load(open('ka/on.json')); os.makedirs('vs', exist_ok=True)
def words(f): return [x for x in json.load(open(f)).get('words', []) if x['type'] == 'word']
for sid in ORDER:
    _, fr, w, line, en, typ, kd, tc = PD[sid]
    src = f'vo/{sid}.wav' if w != '-' else None; cs = 0.0; vd = 0; pre = 0
    if typ == 'lip' and ON.get(sid):
        o, e, _t = ON[sid]; ws = words(f'vo/{sid}.json'); v0, v1 = ws[0]['start'], ws[-1]['end']
        r = min(1.35, max(0.75, (v1 - v0) / max(0.3, e - o)))
        out = f'vs/{sid}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'atrim=start={max(0, v0 - 0.03):.3f},asetpts=PTS-STARTPTS,atempo={r:.4f}', out], check=True)
        src = out; vd = dur(out); cs = max(0.0, o - 0.35); pre = o - cs
        L = max(2.2, pre + vd + 0.5)
    elif src:
        vd = dur(src); pre = 0.6 if sid == 'a' else 0.35; L = max(2.2, pre + vd + 0.5)
    else:
        L = {'h': 3.6, 'k': 3.8}[sid]
    L = min(L, dur(f'clips/{sid}.mp4') - cs + 1.5)
    segs.append(dict(id=sid, start=t, len=L, vo=vd, pre=pre, en=en, tc=tc, cs=cs, src=src)); t += L
END = 5.0; TOTAL = t + END
ovs = []
title().save('ov/title.png'); ovs.append(('ov/title.png', 0.2, 3.6))
for g in segs:
    if g['tc']:
        f = f"ov/card_{g['id']}.png"; card(g['tc'], 1600).save(f); a0 = g['start'] + 0.2
        ovs.append((f, a0, min(g['start'] + g['len'], a0 + 3.0) - 0.05))
    if g['en']:
        f = f"ov/sub_{g['id']}.png"; sub(g['en']).save(f); ovs.append((f, g['start'] + g['pre'], g['start'] + g['pre'] + g['vo'] + 0.2))
endcard().save('ov/end.png'); ovs.append(('ov/end.png', t, TOTAL))
inp = []; fc = []
for i, g in enumerate(segs):
    inp += ['-i', f"clips/{g['id']}.mp4"]
    fc.append(f"[{i}:v]tpad=stop_mode=clone:stop_duration=4,trim={g['cs']:.3f}:{g['cs'] + g['len']:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{i}]")
n = len(segs); last = segs[-1]['id']
inp += ['-ss', f"{min(segs[-1]['cs'] + segs[-1]['len'], dur('clips/' + last + '.mp4')) - 0.1:.3f}", '-i', f'clips/{last}.mp4']
fc.append(f"[{n}:v]trim=0:0.05,setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration={END}[vend]")
fc.append(''.join(f'[v{i}]' for i in range(n)) + f'[vend]concat=n={n + 1}:v=1:a=0[base]')
cur = 'base'; k = n + 1
for j, (f, a, b) in enumerate(ovs):
    L = b - a
    inp += ['-loop', '1', '-framerate', str(FPS), '-t', f'{L:.2f}', '-i', f]
    fc.append(f"[{k}:v]format=rgba,fade=in:st=0:d=0.2:alpha=1,fade=out:st={max(0, L - 0.2):.2f}:d=0.2:alpha=1,setpts=PTS+{a:.3f}/TB[o{j}]")
    fc.append(f"[{cur}][o{j}]overlay=0:0:eof_action=pass[c{j}]"); cur = f'c{j}'; k += 1
fc.append(f"[{cur}]fade=in:st=0:d=0.4,fade=out:st={TOTAL - 0.5:.2f}:d=0.5,format=yuv420p[vout]")
ai = []; af = []; m = 0
for g in [x for x in segs if x['src']] + [None]:
    if g is None: break
    ai += ['-i', g['src']]; ms = int((g['start'] + g['pre']) * 1000)
    af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.25[a{m}]"); m += 1
    evs = [('pop', .4, 0.2)] if g['tc'] else []
    for nm, vol, dl in evs:
        ai += ['-i', f'au/{nm}.mp3']; ms = int((g['start'] + dl) * 1000)
        af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[a{m}]"); m += 1
ai += ['-i', 'au/m.mp3']
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOTAL:.2f},volume=0.30,afade=in:d=1,afade=out:st={TOTAL - 2.5:.2f}:d=2.5[mus]")
af.append(''.join(f'[a{i}]' for i in range(m)) + f'[mus]amix=inputs={m + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[aout]')
OUT = 'out/Garifunas_Parte2_vertical.mp4'
cmd = ['ffmpeg', '-v', 'error', '-y'] + inp + ai + ['-filter_complex', ';'.join(fc + af), '-map', '[vout]', '-map', '[aout]',
       '-t', f'{TOTAL:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT]
subprocess.run(cmd, check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-b:v', '1000k', '-maxrate', '1300k', '-bufsize', '2000k',
                '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', OUT.replace('.mp4', '_movil.mp4')], check=True)
json.dump(segs, open('out/segs.json', 'w'), indent=0)
print('total', round(TOTAL, 2))
