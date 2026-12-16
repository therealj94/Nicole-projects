import sys, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 24
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; FX = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
FM = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/hen/PermanentMarker.ttf'
LOGO = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_reconstruido.png').convert('RGBA')
YEL = (255, 214, 64)
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def cv(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def sub(text, y=.905, size=46):
    im = cv(); d = ImageDraw.Draw(im); f = ImageFont.truetype(FB, size); lines = [text]
    if d.textlength(text, font=f) > 1500:
        words = text.split(); best = None
        for i in range(1, len(words)):
            a, b = ' '.join(words[:i]), ' '.join(words[i:]); m = max(d.textlength(a, font=f), d.textlength(b, font=f))
            if best is None or m < best[0]: best = (m, [a, b])
        lines = best[1]
        if best[0] > 1500:
            best3 = None
            for i in range(1, len(words) - 1):
                for j in range(i + 1, len(words)):
                    ls = [' '.join(words[:i]), ' '.join(words[i:j]), ' '.join(words[j:])]; m = max(d.textlength(l, font=f) for l in ls)
                    if best3 is None or m < best3[0]: best3 = (m, ls)
            lines = best3[1]
    while max(d.textlength(l, font=f) for l in lines) > 1700: size -= 2; f = ImageFont.truetype(FB, size)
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
def tag(text, y=110):
    im = cv(); d = ImageDraw.Draw(im); f = fit(d, text, FM, 56, W - 160); w = d.textlength(text, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 30, y - 50, x + w + 30, y + 46), 10, fill=(246, 236, 214, 235)); d.text((x, y - 42), text, font=f, fill=(120, 60, 20))
    return im.rotate(-2, resample=Image.BICUBIC, center=(W/2, y))
def endcard():
    im = Image.new('RGBA', (W, H), (10, 18, 30, 215)); d = ImageDraw.Draw(im)
    d.text((W / 2, 700), '¡Gracias por acompañarnos!', font=fit(d, '¡Gracias por acompañarnos!', FM, 100), fill=YEL, anchor='mm')
    d.text((W / 2, 800), 'Thank you for joining us!', font=ImageFont.truetype(FB, 44), fill=(230, 230, 230), anchor='mm')
    d.text((W / 2, 960), '¿Qué nombre le pondrías a este pueblo?', font=fit(d, '¿Qué nombre le pondrías a este pueblo?', FX, 52), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 1030), 'What name would you give this people?', font=ImageFont.truetype(FB, 40), fill=(46, 190, 186), anchor='mm')
    lw = 440; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); im.alpha_composite(lg, ((W - lw) // 2, 1230))
    d.text((W / 2, 1230 + lg.height + 60), '@honduras.secreta', font=ImageFont.truetype(FX, 44), fill=(255, 255, 255), anchor='mm')
    return im
