"""Hoja de aprobación de los personajes de La Mosquitia (cuadros fijos).  Uso: hoja_mos.py carpeta_de_cuadros salida.jpg"""
# Cuadros en el flujo gTp0eagm71kCARoy9U9N: pip4=ATn7UFnbPa3ytobwn45o ps=YO7f0d0Rt27xez55LmVE pa=JOxavnGyHGXvaechhf0F cor2=0kSnCPFoPybmU8abMnMs cora=6JUFupgx6vOuislQUYzb cs=wEmz8aA15yzZGEJGS3YG
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recorta_mag import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T, SAL = sys.argv[1:3]; W = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../borrador'); Q = 1000
def cut(n): return recorta_m(cv2.resize(cv2.imread(f'{T}/{n}.jpg'), (Q, Q), interpolation=cv2.INTER_AREA))
def pil(r): return Image.fromarray((np.clip(r, 0, 1)*255+.5).astype(np.uint8)[..., [2, 1, 0, 3]])
def junta(r, d): # Moski pegado a Colmillín
    n, l, s, _ = cv2.connectedComponentsWithStats((r[..., 3] > .3).astype(np.uint8)); b = [i for i in range(1, n) if s[i, 4] > 9000 and s[i, 0] > 500]
    if not b: return pil(r)
    m = cv2.dilate(np.isin(l, b).astype(np.uint8), np.ones((9, 9))).astype(np.float32); a, c = r.copy(), r.copy(); c[..., 3] *= m; a[..., 3] *= 1-m; o = Image.new('RGBA', (Q, Q)); o.alpha_composite(pil(c), (0, 0)) if not d else o.paste(pil(c), (-d, 0)); o.alpha_composite(pil(a)); return o
def capa(con, sin): # Apawsa = lo que cambia entre con y sin
    d = np.abs(con[..., :3]*con[..., 3:]-sin[..., :3]*sin[..., 3:]).max(2)+np.abs(con[..., 3]-sin[..., 3]); m = np.zeros((Q, Q), np.uint8); m[130:450, 440:560] = d[130:450, 440:560] > .10; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9))); n, l, s, _ = cv2.connectedComponentsWithStats(m); m = (l == 1+np.argmax(s[1:, 4])).astype(np.float32); r = con.copy(); r[..., 3] *= cv2.GaussianBlur(m, (0, 0), 1); return r
def gris(r, k): r = r.copy(); g = r[..., :3] @ np.array([.114, .587, .299]); r[..., :3] = r[..., :3]*(1-k)+g[..., None]*k*.95; return r
pc, ps, pa = cut('pip4'), cut('ps'), cut('pa'); ap = capa(pc, ps); base = pil(ps); A = base.copy(); A.alpha_composite(pil(ap)); G = base.copy(); G.alpha_composite(pil(gris(ap, 1))); M = base.copy(); M.alpha_composite(pil(gris(ap, .55)))
C, S, B = junta(cut('cor2'), 58), pil(cut('cs')), junta(cut('cora'), 40); P = pil(pa); X = pil(ap)
UP, UC = 1.1/500, .00223 # metros por pixel de cuadro (en 1000)
f = lambda t, b=0: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), t)
an, H1, H2 = 2400, 560, 1000; H = Image.new('RGB', (an, 150+(H1+70)*2+H2+150), (14, 24, 26)); d = ImageDraw.Draw(H); d.text((40, 28), 'La Mosquitia: personajes para jugar', font=f(46, 1), fill=(245, 200, 90)); d.text((40, 90), 'Cuadros fijos para aprobar. Todavía nada está animado.', font=f(28), fill=(215, 225, 220))
def panel(x, y, w, im, zona, t):
    p = Image.new('RGBA', (w, H1), (70, 92, 84, 255)); c = im.crop(zona); b = c.getbbox(); c = c.crop((b[0], 0, b[2], c.height)); k = min((w-30)/c.width, (H1-30)/c.height); c = c.resize((int(c.width*k), int(c.height*k)), Image.LANCZOS); p.alpha_composite(c, ((w-c.width)//2, (H1-c.height)//2)); H.paste(p.convert('RGB'), (x, y)); d.text((x+6, y+H1+10), t, font=f(25, 1), fill=(240, 240, 235))
zp, zc = (225, 140, 890, 940), (120, 230, 860, 850); y = 145; w = 560
for i, (im, t) in enumerate(((A, '1. En el pipante'), (P, '2. Todos se agachan'), (M, '3. Apawsa perdiendo color'), (G, '4. Apawsa apagado'))): panel(40+i*(w+27), y, w, im, zp, t)
y += H1+70
for i, (im, z, t) in enumerate(((C, zc, '5. Corriendo con Moski'), (B, zc, '6. Agachados'), (S, (110, 200, 880, 800), '7. Saltando'), (base, zp, '8. Apawsa va aparte'))): panel(40+i*(w+27), y, w, im, z, t)
y += H1+80; d.text((40, y), 'Así se ven en el lugar, al tamaño del juego', font=f(30, 1), fill=(245, 200, 90)); y += 50
def escena(x, id_, t, im, u, pie, tit, agua=1):
    j = json.load(open(f'{W}/data/ruta_real/{id_}.json')); v = j['video']; v = v if isinstance(v, str) else v.get('alto') or list(v.values())[0]; ruta = next((q for q in (W+'/'+v, W+'/vid/ruta_real/'+v, W+'/vid/ruta/'+v) if os.path.exists(q)), None)
    c = cv2.VideoCapture(ruta); c.set(1, int(t*j['fps'])); ok, fr = c.read(); assert ok, (id_, v, ruta); fr = fr[:round(fr.shape[0]*j['vc']), :round(fr.shape[1]*j['pu'])]; fr = cv2.resize(fr, (int(fr.shape[1]*1536/fr.shape[0]), 1536), interpolation=cv2.INTER_CUBIC); fo = Image.fromarray(fr[..., ::-1]).convert('RGBA'); yh = j['yh'][int(t*j['fps'])]; yh = yh*1536 if yh < 2 else yh; y0 = yh+j['f']*j['H']/6.4; k = u*j['f']/6.4; q = max(8, int(Q*k)); s = im.resize((q, q), Image.LANCZOS); x0 = int(fo.width/2-pie[0]*k); yy = int(y0-pie[1]*k)
    if agua: r = s.transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(2)); r.putalpha(r.getchannel('A').point(lambda z: int(z*.32))); fo.alpha_composite(r, (x0, int(y0-(Q-pie[1])*k)))
    e = Image.new('RGBA', fo.size); ImageDraw.Draw(e).ellipse((fo.width/2-95, y0-14, fo.width/2+95, y0+16), fill=(0, 0, 0, 110)); fo.alpha_composite(e.filter(ImageFilter.GaussianBlur(9)))
    if agua: a = np.array(s).astype(np.float32); yv = np.arange(q)[:, None]; a[..., 3] *= np.clip((pie[1]*k+4-yv)/4, 0, 1); s = Image.fromarray(a.astype(np.uint8))
    fo.alpha_composite(s, (x0, yy)); L = Image.fromarray((np.array(fo.convert('RGB')))); L.thumbnail((an, H2), Image.LANCZOS); L = L.crop((0, 0, L.width, L.height)); H.paste(L, (x, y)); d.text((x+4, y+H2+10), tit, font=f(25, 1), fill=(240, 240, 235)); return L.width
x = 40; g = 26
for a in (('mos_rio', 3, A, UP, (497, 890), 'Río alto'), ('mos_garganta', 3, P, UP, (497, 890), 'Garganta, agachados'), ('mos_laguna', 3, G, UP, (497, 890), 'Laguna, Apawsa sin color'), ('mos_sabana', 3, C, UC, (440, 770), 'Sabana, con Moski', 0)): x += escena(x, *a)+g
H.save(SAL, quality=90); print(H.size, x)
