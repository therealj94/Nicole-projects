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
COVER = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/series-2027/rutas-secretas/ref/keila/Piece_of_the_Puzzle_portada.png').convert('RGBA')
def endcard():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im)
    d.text((W / 2, 400), 'CONTINUARÁ…', font=ImageFont.truetype(FM, 110), fill=YEL, anchor='mm')
    d.text((W / 2, 490), 'To be continued…', font=ImageFont.truetype(FB, 40), fill=(230, 230, 230), anchor='mm')
    d.text((W / 2, 580), 'Parte 4: ¿por qué «caracoles»?', font=ImageFont.truetype(FX, 50), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 640), 'Part 4: why "caracoles"?', font=ImageFont.truetype(FB, 36), fill=(46, 190, 186), anchor='mm')
    cw = 330; cv_ = COVER.resize((cw, int(COVER.height * cw / COVER.width)), Image.LANCZOS)
    sh = Image.new('RGBA', (cw + 40, cv_.height + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((20, 20, cw + 20, cv_.height + 20), fill=(0, 0, 0, 150))
    from PIL import ImageFilter; sh = sh.filter(ImageFilter.GaussianBlur(12))
    cx = (W - cw) // 2; cy = 730; im.alpha_composite(sh, (cx - 12, cy - 8)); im.alpha_composite(cv_, (cx, cy))
    y = cy + cv_.height + 60
    d.text((W / 2, y), 'Basado en el libro «Piece of the Puzzle»', font=ImageFont.truetype(FX, 40), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, y + 54), 'de Keila Rochelle Thompson Gough', font=ImageFont.truetype(FB, 38), fill=YEL, anchor='mm')
    d.text((W / 2, y + 104), 'Based on the book by Keila Rochelle Thompson Gough', font=ImageFont.truetype(FB, 30), fill=(46, 190, 186), anchor='mm')
    lw = 300; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); ly = y + 160; im.alpha_composite(lg, ((W - lw) // 2, ly))
    d.text((W / 2, ly + lg.height + 45), '@honduras.secreta', font=ImageFont.truetype(FX, 40), fill=(255, 255, 255), anchor='mm')
    return im
# Re-cronometrado: los tramos donde Kling habla se estiran/encogen a la duración del habla de la voz aprobada
V3 = ('keila', 'samuel')
def isv3(wav): return any(k in wav for k in V3)
def words(wav):
    j = f'{VO}/v3/st_{wav}.json' if isv3(wav) else f'{VO}/st_{wav}.json'
    if not os.path.exists(j): return 0.0, dur(wavpath(wav))
    w = [x for x in json.load(open(j))['words'] if x.get('type') == 'word']; return w[0]['start'], w[-1]['end']
def wavpath(wav): return f'{VO}/v3/{wav}.wav' if isv3(wav) else f'{VO}/{wav}.wav'
def retime(clip, L, segs, out):
    # segs: [(k0, k1, wav)] tramos de habla en el clip de Kling
    pieces = []; t = 0; mp = []
    for k0, k1, wav in segs:
        if k0 > t: pieces.append((t, k0, 1.0))
        s0, s1 = words(wav); r = (s1 - s0) / (k1 - k0)
        if r <= MAXR: pieces.append((k0, k1, r))
        else:  # la boca sigue moviéndose: ida y vuelta del tramo hablado
            need = s1 - s0; seg = (k1 - k0) * MAXR; n = 0
            while need > 1e-3:
                d = min(seg, need); pieces.append((k0, k0 + d / MAXR, MAXR, n % 2 == 1)); need -= d; n += 1
        t = k1
    if t < L: pieces.append((t, L, 1.0))
    pieces = [p if len(p) == 4 else (*p, False) for p in pieces]
    def M(x):
        o = 0
        for a, b, k, rv in pieces:
            if x <= b: return o + (x - a) * k
            o += (b - a) * k
        return o
    fc = [f'[0:v]trim={a:.3f}:{b:.3f},setpts=(PTS-STARTPTS)*{k:.4f}' + (',reverse' if rv else '') + f'[s{i}]' for i, (a, b, k, rv) in enumerate(pieces)]
    fc.append(''.join(f'[s{i}]' for i in range(len(pieces))) + f'concat=n={len(pieces)}:v=1:a=0,fps={FPS}[v]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', clip, '-filter_complex', ';'.join(fc), '-map', '[v]', '-c:v', 'libx264', '-crf', '14', out], check=True)
    return M
MAXR = 1.45
RT = {
 '02': ('logo02_libro.mp4', 10.04, [(0.08, 4.7, '02_samuel_en'), (5.14, 9.58, '02_keila')]),
 '06': ('raw06_libro.mp4', 10.04, [(0.68, 4.9, '06_samuel_en'), (5.16, 6.94, '06_keila')]),
 '10': ('logo10_libro.mp4', 12.04, [(0.16, 4.4, '10_keila'), (4.6, 7.54, '10_samuel_en'), (8.42, 11.14, '10_keila_b')]),
}
MAPS = {}
for sc, (clip, L, segs) in RT.items():
    MAPS[sc] = retime(clip, L, segs, f'rt{sc}.mp4')
def at(sc, k0, wav): return MAPS[sc](k0) - words(wav)[0]
ES = lambda en: en  # marcador
S = [
 ('logo01.mp4', 4.2, [('01_guara', .12, [("That ship? I saw it sail away this morning…", 0, None)])], None),
 ('rt02.mp4', MAPS['02'](10.04), [('02_samuel_en', at('02', .08, '02_samuel_en'), [("¡Hola! Me llamo Samuel y traje a mi sobrina bisnieta del futuro para que traduzca.", 0, None)]),
                        ('02_keila', at('02', 5.14, '02_keila'), [("Hi, I'm Keila.", 0, 1.3), ("I come from the future to tell you my great-grandparents' story.", 1.3, None)])], None),
 ('libro_insert.mp4', 3.0, [], None),
 ('logo03_libro.mp4', 6.8, [('03_kevin', .34, [("What's happening?", 0, None)]), ('03_keila', 1.92, [("Hold on tight: we're going to 1852!", 0, None)])], None),
 ('raw04.mp4', 9.6, [('04_keila', .5, [("Many families had come from the Cayman Islands.", 0, 3.7), ("They grew bananas, coconuts and other tropical fruits,", 3.7, 7.2), ("and shipped them by schooner to New Orleans.", 7.2, None)])], 'Coxen Hole, Roatán · 1852'),
 ('logo05.mp4', 4.6, [('05_guara', .70, [("Look, Kevin! I can stand like a soldier too!", 0, None)])], None),
 ('rt06.mp4', MAPS['06'](10.04) - 0.3, [('06_samuel_en', at('06', .68, '06_samuel_en'), [("Ese día dijeron que las islas eran una colonia inglesa.", 0, 3.2), ("¿Y qué pensó Honduras de eso?", 3.2, None)]),
                       ('06_keila', at('06', 5.16, '06_keila'), [("That they were hers. And she never forgot.", 0, None)])], None),
 ('raw07.mp4', 8.9, [('07_keila', .6, [("Years later, Great Britain and Honduras signed the Wyke–Cruz Treaty.", 0, 5.6), ("The islands were ceded to Honduras.", 5.6, None)])], 'Tratado Wyke–Cruz · 22 de abril de 1861'),
 ('logo08_libro.mp4', 6.0, [('08_keila', .70, [("That day the island changed flags… but the people stayed.", 0, None)])], None),
 ('raw09.mp4', 6.8, [('09_keila', .8, [("“The islands you inhabit have been restored to Honduras, their rightful owner…”", 0, None)])], 'Comayagua · 24 de abril de 1861'),
 ('rt10.mp4', MAPS['10'](12.04), [('10_keila', at('10', .16, '10_keila'), [("Ever since, we are islanders… and we are Hondurans.", 0, None)]),
                        ('10_samuel_en', at('10', 4.6, '10_samuel_en'), [("¿Sabés por qué nos llaman caracoles?", 0, None)]),
                        ('10_keila_b', at('10', 8.42, '10_keila_b'), [("He asks: why do they call us caracoles in the future?", 0, 4.6), ("That… in the next part.", 4.6, None)])], None),
]
S = [(c, max(L, max((a + words(w)[1] + 0.45 for w, a, _ in vs), default=0)), vs, pl) for c, L, vs, pl in S]
END = 5.0; t = 0; starts = []
for s in S: starts.append(t); t += s[1]
TOTAL = t + END
ovs = []; title().save('ov/title.png'); ovs.append(('ov/title.png', 0.3, S[0][1] - 0.05))
voices = []
for i, (clip, L, vs, pl) in enumerate(S):
    st = starts[i]
    for wav, at, subs in vs:
        vd = dur(wavpath(wav)); voices.append((wav, st + at))
        for j, (en, a, b) in enumerate(subs):
            f = f'ov/sub_{wav}_{j}.png'; sub(en).save(f)
            ovs.append((f, st + at + a, st + at + (b if b is not None else vd + 0.2)))
    if pl:
        f = f'ov/place{i}.png'; place(pl).save(f); ovs.append((f, st + 0.3, st + min(L, 4.5)))
endcard().save('ov/end.png'); ovs.append(('ov/end.png', t, TOTAL))
inp = []; fc = []
for i, (clip, L, vs, pl) in enumerate(S):
    inp += ['-i', clip]
    fc.append(f"[{i}:v]tpad=stop_mode=clone:stop_duration=4,trim=0:{L:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{i}]")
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
    inp += ['-i', wavpath(wav)]; ms = int(at * 1000)
    af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.25[a{m}]"); m += 1
# ambiente de agua nativo de Kling en la escena 04 (sin habla)
inp += ['-i', 'raw04.mp4']; I4 = [c for c, *_ in S].index('raw04.mp4'); ms = int(starts[I4] * 1000)
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{S[I4][1]:.2f},afade=in:d=0.4,afade=out:st={S[I4][1] - 0.6:.2f}:d=0.6,volume=0.35,adelay={ms}|{ms}[a{m}]"); m += 1
inp += ['-i', 'au/m3.mp3']
af.append(f"[{k + m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOTAL:.2f},volume=0.17,afade=in:d=1,afade=out:st={TOTAL - 2:.2f}:d=2[mus]")
af.append(''.join(f'[a{i}]' for i in range(m)) + f'[mus]amix=inputs={m + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[aout]')
OUT = 'out/Arrecife_Roatan_Parte3_vertical_v3.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', ';'.join(fc + af), '-map', '[vout]', '-map', '[aout]', '-t', f'{TOTAL:.2f}',
                '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-b:v', '900k', '-maxrate', '1000k', '-bufsize', '1800k',
                '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', OUT.replace('.mp4', '_movil.mp4')], check=True)
json.dump(dict(starts=starts, total=TOTAL, voices=voices), open('out/segs3_v3.json', 'w'), indent=0)
print('ok', round(TOTAL, 2)); print([(w, round(a, 2)) for w, a in voices])
