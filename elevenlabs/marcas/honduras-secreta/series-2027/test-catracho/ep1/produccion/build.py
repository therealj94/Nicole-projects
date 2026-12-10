# Montaje Test catracho #1
import sys, os, subprocess, json
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); sys.path.insert(0, D)
from lib_ov import *
EN = {'c01': "How catracho are you? Count how many of these things you do... and no lying!",
 'c02a': "Don Chepe, where's the remote?",
 'c02b': "Number one: pointing with your lips. Who needs a finger, right?",
 'c03a': "Ay, so sour... but so good!",
 'c03b': "Number two: mango in a bag with salt and spices. If your face scrunched up, it counts double.",
 'c04a': "Not there, kid, that's for visitors!",
 'c04b': "Number three: the living room nobody can use... not even the visitors.",
 'c05': "Number four: honking to say hi, to warn, to complain... and just in case!",
 'c06a': "Doña Tencha, where's Miss Rosa's house?",
 'c06b': "Easy, dear: two blocks down from where the mango tree used to be.",
 'c06c': "Number five: giving directions with places that don't exist anymore.",
 'c07': "One to two: Honduran who wants to be catracho. Three to four: catracho to be. And if you did all five... catracho at heart!",
 'c08': "Tell us in the comments: how many do you do?"}
OFF = json.load(open('offsets.json')) if os.path.exists('offsets.json') else {}
G = 0.35
SEGDEF = [('t01', ['c01'], 'street', .25), ('t02', ['c02a', 'c02b'], 'room', .3), ('t03', ['c03b', 'c03a'], 'street', .2),
          ('t04', ['c04a', 'c04b'], 'crinkle', .5), ('t05', ['c05'], 'street', .2), ('t06', ['c06a', 'c06b', 'c06c'], 'street', .2),
          ('t07', ['c07'], 'confetti', .35), ('t08', ['c08'], 'cheer', .4)]
FIX = {'t01': 6.4}
ITEMS = {'t02': ('#1', 'Señalar con la trompa'), 't03': ('#2', 'Mango en bolsa'), 't04': ('#3', 'La sala de visitas'),
         't05': ('#4', 'Pitar por si acaso'), 't06': ('#5', 'Direcciones catrachas')}
TITLE = ('¿Qué tan', 'catracho sos?'); MUS = 'au/musica.mp3'; OUT = 'out/Test_Catracho_1_vertical.mp4'
XF = {}
END_TXT = ('¿Qué tan catracho sos?', 'How catracho are you?', 'Comentá tu número 👇', 'Comment your number')
def title2():
    im = cv(); d = ImageDraw.Draw(im); y0 = 1380
    d.text((W / 2, y0), 'TEST RÁPIDO', font=ImageFont.truetype(FX, 50), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(30, 15, 50))
    for i, ln in enumerate(TITLE):
        d.text((W / 2, y0 + 110 + 120 * i), ln, font=fit(d, ln, FM, 116), fill=YEL, anchor='mm', stroke_width=11, stroke_fill=(30, 15, 50))
    return im
def badge(num, txt):
    im = cv(); d = ImageDraw.Draw(im); y = 1600
    fn = ImageFont.truetype(FM, 120); ft = fit(d, txt, FX, 58, 760)
    tw = d.textlength(txt, font=ft); nw = d.textlength(num, font=fn); bw = nw + 40 + tw + 70 + 80; x0 = (W - bw) / 2
    d.rounded_rectangle((x0, y - 85, x0 + bw, y + 85), 30, fill=(20, 40, 110, 235), outline=(255, 255, 255), width=5)
    d.text((x0 + 30, y), num, font=fn, fill=YEL, anchor='lm', stroke_width=5, stroke_fill=(20, 15, 40))
    d.text((x0 + 30 + nw + 30, y), txt, font=ft, fill=(255, 255, 255), anchor='lm')
    cx = x0 + bw - 75; d.rounded_rectangle((cx - 38, y - 38, cx + 38, y + 38), 10, fill=(40, 180, 90), outline=(255, 255, 255), width=4)
    d.line([(cx - 20, y + 2), (cx - 5, y + 18), (cx + 22, y - 18)], fill=(255, 255, 255), width=10)
    return im
def results(k):
    im = cv(); d = ImageDraw.Draw(im)
    rows = [('1 – 2', 'Hondureño con ganas', 'de ser catracho', (60, 140, 220)), ('3 – 4', 'Catracho to be', '', (240, 150, 40)), ('5', '¡Catracho', 'de corazón!', (220, 50, 70))]
    y = 1180
    for i, (n, a, b, col) in enumerate(rows[:k]):
        yy = y + i * 230
        d.rounded_rectangle((60, yy, W - 60, yy + 200), 34, fill=col + (240,), outline=(255, 255, 255), width=6)
        d.text((170, yy + 100), n, font=ImageFont.truetype(FM, 84), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(20, 15, 40))
        if b:
            d.text((300, yy + 62), a, font=fit(d, a, FX, 58, 700), fill=(255, 255, 255), anchor='lm')
            d.text((300, yy + 138), b, font=fit(d, b, FX, 58, 700), fill=(255, 255, 255), anchor='lm')
        else:
            d.text((300, yy + 100), a, font=fit(d, a, FX, 66, 700), fill=(255, 255, 255), anchor='lm')
    return im
def endcard2():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im); a, b, c, e = END_TXT
    d.text((W / 2, 700), a, font=fit(d, a, FM, 110), fill=YEL, anchor='mm')
    d.text((W / 2, 810), b, font=ImageFont.truetype(FB, 44), fill=(230, 230, 230), anchor='mm')
    c = 'Comentá tu número'
    d.text((W / 2, 960), c, font=fit(d, c, FX, 64), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 1035), e, font=fit(d, e, FB, 40), fill=(46, 190, 186), anchor='mm')
    lw = 440; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); im.alpha_composite(lg, ((W - lw) // 2, 1230))
    d.text((W / 2, 1230 + lg.height + 60), '@honduras.secreta', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm')
    return im
segs = []; t = 0.0; PRE = 0.3
for sid, vs, sfx, vol in SEGDEF:
    lines = []; x = PRE
    for v in vs:
        x = OFF.get(v, x); vd = dur(f'vo/{v}.wav'); lines.append((v, x, vd)); x += vd + G
    L = max(2.4, FIX.get(sid, 0), x - G + 0.45)
    segs.append(dict(id=sid, start=t, len=L, lines=lines, sfx=sfx, vol=vol)); t += L
END = 4.0; TOTAL = t + END
sg = {g['id']: g for g in segs}; P = 'tc_'
ovs = []; title2().save(f'ov/{P}title.png'); ovs.append((f'ov/{P}title.png', 0.3, 3.4))
EXTRA = []  # (file, abs_time, vol)
for sid, (num, txt) in ITEMS.items():
    g = sg[sid]; nl = [l for l in g['lines'] if l[0].endswith(('b', 'c')) or sid == 't05']
    a = g['start'] + (nl[-1][1] if nl else 0.5)
    if sid == 't03': a = g['start'] + 0.3
    f = f'ov/{P}b_{sid}.png'; badge(num, txt).save(f); ovs.append((f, a, g['start'] + g['len'] - 0.1)); EXTRA.append(('ding', a + 0.05, .45))
g7 = sg['t07']; a7 = g7['start'] + g7['lines'][0][1]
for k, rel in enumerate([0.0, 3.75, 6.45]):
    f = f'ov/{P}res{k + 1}.png'; results(k + 1).save(f)
    ovs.append((f, a7 + rel, (a7 + [3.75, 6.45][k] if k < 2 else g7['start'] + g7['len'])))
    EXTRA.append(('pop', a7 + rel, .45))
EXTRA.append(('drum', g7['start'], .35))
EXTRA.append(('honk', sg['t05']['start'] + 0.2, .6)); EXTRA.append(('chew', sg['t03']['start'] + 0.05, .5)); EXTRA.append(('pop', sg['t02']['start'] + sg['t02']['lines'][0][1] + sg['t02']['lines'][0][2] + 0.1, .4))
for i, g in enumerate(segs[1:], 1): EXTRA.append(('whoosh', g['start'] - 0.15, .3))
for g in segs:
    for i, (v, a, vd) in enumerate(g['lines']):
        e = a + vd + 0.2
        if i + 1 < len(g['lines']): e = min(e, g['lines'][i + 1][1] - 0.02)
        if v == 'c07':
            P3 = [("One to two: Honduran who wants to be catracho.", 0, 3.7), ("Three to four: catracho to be.", 3.7, 6.4), ("And if you did all five... catracho at heart!", 6.4, vd + 0.2)]
            for j, (tx, x0, x1) in enumerate(P3):
                f = f'ov/sub_c07_{j}.png'; sub(tx).save(f); ovs.append((f, g['start'] + a + x0, g['start'] + a + x1))
            continue
        f = f'ov/sub_{v}.png'; sub(EN[v]).save(f); ovs.append((f, g['start'] + a, g['start'] + e))
endcard2().save(f'ov/{P}end.png'); ovs.append((f'ov/{P}end.png', t, TOTAL))
inp = []; fc = []
for i, g in enumerate(segs):
    need = g['len']; cd = dur(f"clips/{g['id']}.mp4"); sp = max(1.0, need / (cd - 0.05))
    inp += ['-i', f"clips/{g['id']}.mp4"]
    fc.append(f"[{i}:v]setpts={sp:.4f}*PTS,tpad=stop_mode=clone:stop_duration=2,trim=0:{need:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{i}]")
n = len(segs); last = segs[-1]
inp += ['-sseof', '-0.15', '-i', f"clips/{last['id']}.mp4"]
fc.append(f"[{n}:v]trim=0:0.05,setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration={END}[vend]")
fc.append(''.join(f'[v{i}]' for i in range(n)) + f"[vend]concat=n={n + 1}:v=1:a=0[base]")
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
for f, a, vol in EXTRA:
    ai += ['-i', f'au/{f}.mp3']; ms = max(0, int(a * 1000))
    af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[a{m}]"); m += 1
ai += ['-i', MUS]
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{TOTAL:.2f},volume='if(lt(t,3.4),0.42,if(gt(t,{t:.2f}),0.45,0.16))':eval=frame,afade=in:d=0.5,afade=out:st={TOTAL - 2.5:.2f}:d=2.5[mus]")
af.append(''.join(f'[a{i}]' for i in range(m)) + f'[mus]amix=inputs={m + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[aout]')
cmd = ['ffmpeg', '-v', 'error', '-y'] + inp + ai + ['-filter_complex', ';'.join(fc + af), '-map', '[vout]', '-map', '[aout]',
       '-t', f'{TOTAL:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT]
subprocess.run(cmd, check=True)
json.dump(segs, open('out/segs.json', 'w'), indent=0)
print('total', round(TOTAL, 2))
