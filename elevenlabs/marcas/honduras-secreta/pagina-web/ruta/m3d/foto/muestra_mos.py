"""Hoja de estados finales y video de muestra de mos_pipante, mos_apawsa y mos_corre, desde las hojas reales.  Uso: muestra_mos.py carpeta_hojas salida_sin_extension"""
import sys, json, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, SAL = sys.argv[1:3]; W = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../borrador'); J = {k: json.load(open(f'{D}/{k}.json')) for k in ('mos_pipante', 'mos_apawsa', 'mos_corre')}; H = {k: [Image.open(f'{D}/{n}').convert('RGBA') for n in j['hojas']] for k, j in J.items()}
def cel(k, i): h = H[k][i//25]; w = h.width//5; i %= 25; return h.crop((i % 5*w, i//5*w, i % 5*w+w, i//5*w+w))
def bote(i, vida=1): c = cel('mos_pipante', i); a = cel('mos_apawsa', i); a.putalpha(a.getchannel('A').point(lambda z: int(z*vida))); c.alpha_composite(a); return c
f = lambda t: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', t); q = lambda k, e, n: (lambda c: c if isinstance(c, int) else c[0])(J[k]['estados'][e]['cuadros'][n])
S = Image.new('RGB', (2200, 1420), (14, 24, 26)); d = ImageDraw.Draw(S); d.text((36, 22), 'La Mosquitia: estados finales', font=f(42), fill=(245, 200, 90)); w = 530
def pon(k, x, y, c, t, z): p = Image.new('RGBA', (w, w), (70, 98, 88, 255)); p.alpha_composite(c.resize((z, z), Image.LANCZOS), ((w-z)//2, (w-z)//2+(20 if z > w else 0))); S.paste(p.convert('RGB').resize((k, k), Image.LANCZOS), (x, y)); d.text((x+4, y+k+6), t, font=f(20), fill=(240, 240, 235))
P = 'mos_pipante'; C = 'mos_corre'; k = 420
for n, (c, t) in enumerate(((bote(q(P, 'gira', 0)), 'Gira a la izquierda'), (bote(q(P, 'gira', 6)), 'Recto'), (bote(q(P, 'gira', 12)), 'Gira a la derecha'), (bote(q(P, 'salta', 4)), 'Salta'), (bote(q(P, 'agacha', 3)), 'Se agachan todos'), (bote(q(P, 'golpe', 5)), 'Golpe'), (bote(q(P, 'festeja', 4)), 'Festejan'), (bote(q(P, 'gira', 6), 0), 'Apawsa apagado'))): pon(k if n < 5 else 420, 30+(n % 5)*432, 90+(n//5)*456, c, t, 545)
for n, (e, i, t) in enumerate((('gira', 2, 'Corre con Moski'), ('salta', 4, 'Salta'))): pon(420, 30+(3+n)*432, 90+456, cel(C, q(C, e, i)), t, 530)
for n, (e, i, t) in enumerate((('gira', 0, 'Se inclina a la izquierda'), ('gira', 4, 'Se inclina a la derecha'), ('agacha', 3, 'Se agachan'), ('golpe', 1, 'Golpe'), ('festeja', 3, 'Festejan'))): pon(340, 30+n*432, 90+912, cel(C, q(C, e, i)), t, 530)
S.save(SAL+'.jpg', quality=88)
# video: las dos escenas con el lugar real
O = SAL+'.mp4'; ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '540x960', '-r', '24', '-i', '-', '-an', '-c:v', 'libx264', '-crf', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', O], stdin=subprocess.PIPE)
def escena(lug, k, guion):
    j = json.load(open(f'{W}/data/ruta_real/{lug}.json')); V = cv2.VideoCapture(f"{W}/{j['video']['a']}"); m = J[k]; t = 0; ang = 0
    for e, seg, obj, vida in guion:
        te = 0; E = m['estados'][e]
        for _ in range(int(seg*24)):
            ok, fr = V.read()
            if not ok: V.set(1, 0); ok, fr = V.read()
            fr = fr[:round(fr.shape[0]*j['vc']), :round(fr.shape[1]*j['pu'])]; z = 1.7; h0, w0 = fr.shape[:2]; ye = j['yh'][0]; F = j['f']*(h0/1536); hh = h0/1.35; ww = hh*540/960; y1 = h0-hh; x1 = (w0-ww)/2; fr = cv2.resize(fr[int(y1):, int(x1):int(x1+ww)], (540, 960), interpolation=cv2.INTER_LINEAR); fo = Image.fromarray(fr[..., ::-1]).convert('RGBA')
            ang += (obj-ang)*(1-np.exp(-6/24)); x = te*E['fps']
            if 'angulos' in E: A = E['angulos']; c = E['cuadros'][int(np.argmin([abs(a-ang) for a in A]))]; i = c[int(x) % len(c)]
            else: L = E['cuadros']; i = L[min(len(L)-1, int(x))] if E.get('una') else L[int(x) % len(L)]
            s = bote(i, vida) if k == P else cel(k, i); u = 190; n_ = int(m['alto']*u); s = s.resize((n_, n_), Image.LANCZOS); sal = 60*np.sin(np.pi*min(1, te/.62)) if e == 'salta' else 0; px, py = 270+ang*2, 830
            sh = Image.new('RGBA', fo.size); ImageDraw.Draw(sh).ellipse((px-95, py-14, px+95, py+16), fill=(0, 0, 0, 100)); fo.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); fo.alpha_composite(s, (int(px-m['pie'][0]*n_), int(py-m['pie'][1]*n_-sal))); ff.stdin.write(np.asarray(fo.convert('RGB')).tobytes()); te += 1/24
escena('mos_rio', P, (('gira', 1, 0, 1), ('gira', 1.2, -28, 1), ('gira', 1.6, 28, 1), ('gira', .8, 0, 1), ('salta', .65, 0, 1), ('gira', .7, 0, 1), ('agacha', 1.2, 0, 1), ('gira', .7, 0, 1), ('golpe', 1, 0, .6), ('gira', 1, 0, .3), ('gira', 1, 0, 0), ('festeja', 1.5, 0, 1)))
escena('mos_sabana', C, (('gira', 1.6, 0, 1), ('gira', 1.1, -28, 1), ('gira', 1.4, 28, 1), ('gira', .8, 0, 1), ('salta', .65, 0, 1), ('gira', .8, 0, 1), ('agacha', 1.1, 0, 1), ('gira', .8, 0, 1), ('golpe', .6, 0, 1), ('gira', .8, 0, 1), ('festeja', 1.5, 0, 1)))
ff.stdin.close(); ff.wait()
