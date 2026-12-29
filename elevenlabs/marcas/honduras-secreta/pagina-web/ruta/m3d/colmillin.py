"""Colmillín: malla por anillos + plumas una por una + texturas proyectadas desde ref/colmillin.webp.
Se modela en píxeles de la hoja de vistas (y=672 es el suelo) y se escala a metros."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import mapas as mp_
import cv2
from scipy.ndimage import gaussian_filter, gaussian_filter1d, binary_erosion, binary_dilation, binary_fill_holes
H = os.path.dirname(os.path.abspath(__file__)); S = 1.25 / 640; OUT = sys.argv[1] if len(sys.argv) > 1 else 'colmillin.glb'
img = np.array(Image.open(H + '/ref/colmillin.webp').convert('RGB')).astype(float)
def P(x, y, zside): return V(x, 672 - y, 690 - zside)          # x lateral (+ = derecha del ave), y de la hoja, x de la vista lateral
AT = 1024; atlas = np.zeros((AT, AT, 3)) + 128
def R(x0, y0, x1, y1, m=1.5): return ((x0+m)/AT, (y0+m)/AT, (x1-m)/AT, (y1-m)/AT)
UB = R(0, 0, 640, 512); SB = Mesh(); M = Mesh(); rig = Rig(); WK = 1.62       # WK: tamaño de las alas

# ---------------- esqueleto ----------------
B = rig.bone
B('root', (0, 0, 0)); B('board', (0, -.07/S, 0), 'root'); B('hips', P(0, 545, 650), 'root'); B('chest', P(0, 440, 680), 'hips'); B('neck', P(0, 325, 692), 'chest'); B('head', P(0, 275, 694), 'neck')
B('jaw', P(0, 225, 778), 'head'); B('hat', P(0, 118, 698), 'head')
R0 = 39.; EY = {s: P(68*s, 180, 756) for s in (1, -1)}; nm = {1: 'r', -1: 'l'}
for s in (1, -1): B('lid_' + nm[s], EY[s], 'head'); B('lidb_' + nm[s], EY[s], 'head'); B('eye_' + nm[s], EY[s], 'head'); B('pupil_' + nm[s], EY[s] + R0*nrm(V(.36*s, 0, -.93)), 'eye_' + nm[s])
SH = V(100, 322, 22); AR = [SH, SH + V(88, 6, 16)*WK, SH + V(186, 4, -6)*WK, SH + V(262, 0, 10)*WK]
mir = lambda p, s: V(p[0]*s, p[1], p[2])
for s in (1, -1):
    w = 'wing_' + nm[s]; B(w, mir(AR[0], s), 'chest'); B(w+'_2', mir(AR[1], s), w); B(w+'_3', mir(AR[2], s), w+'_2')
    B(w+'_t', mir(AR[0]*.55+AR[1]*.45, s), w); B(w+'_s1', mir(AR[1]*.75+AR[2]*.25, s), w+'_2'); B(w+'_s2', mir(AR[1]*.25+AR[2]*.75, s), w+'_2')
    for i in range(4): B(w+'_p%d' % (i+1), mir(AR[2]*(1-i/3)+AR[3]*(i/3), s), w+'_3')
TB = P(0, 545, 545); TD = nrm(V(0, -.56, .83))
B('tail', TB, 'hips'); B('tail_2', TB+TD*120, 'tail'); B('tail_3', TB+TD*245, 'tail_2')
for s in (1, -1): B('tail_f'+nm[s], TB+TD*10, 'tail')
LG = {}
for s in (1, -1):
    n = 'leg_' + nm[s]; LG[s] = [P(58*s, 545, 655), P(62*s, 606, 648), P(63*s, 652, 664)]
    B(n, LG[s][0], 'hips'); B(n+'_2', LG[s][1], n); B(n+'_foot', LG[s][2], n+'_2'); B(n+'_toes', LG[s][2]+V(0, -9, -26), n+'_foot')

# ---------------- cuerpo ----------------
bgc = np.median(img[:60, :60].reshape(-1, 3), 0); sat = np.abs(img - bgc).max(-1)
mask = (sat > 26); mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))) > 0; mask = binary_fill_holes(mask)
def ext(y, x0, x1): c = np.where(mask[y, x0:x1])[0]; return (x0+c[0], x0+c[-1]) if len(c) else (0, 0)
ys_ = np.arange(97, 588); hwf = np.array([(ext(y, 100, 440)[1]-ext(y, 100, 440)[0])/2 for y in ys_]); hwf = gaussian_filter1d(hwf, 5)
YK = [93, 100, 115, 130, 150, 180, 210, 240, 270, 290, 310, 325, 350, 400, 450, 500, 540, 560, 575, 590]
bk = (YK, [728, 690, 655, 640, 620, 605, 600, 598, 597, 596, 597, 600, 592, 578, 560, 545, 528, 535, 565, 640])
fr = (YK, [745, 775, 803, 815, 816, 800, 789, 781, 779, 785, 790, 788, 802, 806, 800, 775, 742, 722, 700, 650])
def hw(y): return float(np.interp(y, [92, 97, 104], [4, 30, 62])) if y < 104 else (float(np.interp(y, ys_, hwf)) if y < 540 else float(cr([539, 560, 575, 590], [np.interp(539, ys_, hwf), 98, 74, 6], y)))
NA = 28; YS = 298; HR = np.array([93, 97, 104, 115, 130, 145, 160, 175, 190, 205, 220, 235, 250, 266, 282, 298]); rows = np.array([298, 311, 318, 328, 342, 360, 385, 412, 440, 468, 495, 520, 542, 560, 575, 585, 590])
def perfil(y): return float(cr([90, 262, 296, 322, 352, 385, 430, 490, 540, 590], [1, 1, .84, .86, 1.04, 1.10, 1.02, .93, .92, .95], y))   # cuello marcado, hombros anchos, cintura
def surf(th, y, out=0.):
    """th=0 atrás, pi=frente; punto de la superficie"""
    b, f, w = cr(*bk, y), cr(*fr, y), hw(y)*perfil(y); b += float(cr([90, 268, 300, 325, 365, 410, 480, 590], [0, 0, 26, 20, -8, -10, 4, 0], y)); e = .86; c, sn_ = np.cos(th), np.sin(th)
    q = abs(abs((th % (2*pi)) - pi)); out = out + 7.5*np.exp(-((y-243)/24)**2 - ((q-.82)/.36)**2) - 2*np.exp(-((y-181)/26)**2 - ((q-.80)/.30)**2)      # cachete lleno y cuenca del ojo
    x = (w + out) * np.sign(sn_) * abs(sn_)**e; z = ((f-b)/2 + out) * np.sign(c) * abs(c)**e; return P(x, y, (b+f)/2 - z)
def buv(th, y): return V(UB[0] + (UB[2]-UB[0]) * (th/(2*pi)), UB[1] + (UB[3]-UB[1]) * (y-93)/497)
def bw(y):
    """pesos del torso por altura"""
    ks = [('head', 275), ('neck', 322), ('chest', 430), ('hips', 545)]
    if y <= 275: return {'head': 1.}
    for (a, ya), (b, yb) in zip(ks, ks[1:]):
        if y <= yb: t = np.clip((y-ya)/(yb-ya), 0, 1); t = t*t*(3-2*t); return {a: 1-t, b: t}
    return {'hips': 1.}
ths = np.linspace(0, 2*pi, NA + 1); Pg = [[surf(t, y) for t in ths] for y in rows]; v, _, f = grid(Pg); uv = np.array([buv(t, y) for y in rows for t in ths])
f = orient(v, f, np.array([P(0, y, (cr(*bk, y)+cr(*fr, y))/2) for y in rows])); M.add(v, uv, f, [bw(y) for y in rows for _ in ths])
def hu(th): a = np.clip(np.asarray(th, float), 0, 2*pi)-pi; q = np.abs(a)/(pi/2); return .5 + np.sign(a)*np.where(q < 1, .375*q, .375+.125*(q-1))
def huv(th, y): return V(float(hu(th))*.997+.0015, (2 + (y-93)/(YS-93)*570)/AT)                                                 # la cabeza lleva su propia textura
tH = np.concatenate([np.linspace(0, pi/2, 7)[:-1], np.linspace(pi/2, 1.5*pi, 25), np.linspace(1.5*pi, 2*pi, 7)[1:]]); v, _, f = grid([[surf(t, y) for t in tH] for y in HR]); f = orient(v, f, np.array([P(0, y, (cr(*bk, y)+cr(*fr, y))/2) for y in HR])); M.add(v, np.array([huv(t, y) for y in HR for t in tH]), f, [bw(y) for y in HR for _ in tH], mat=1)
# textura del cuerpo: mezcla de frente, lado y espalda según hacia dónde mira cada punto
def prep(x0, x1, er=4):
    m = np.zeros(mask.shape, bool); m[:, x0:x1] = mask[:, x0:x1]; m = binary_erosion(m, iterations=er); return bleed(img, m)
F_, L_, K_ = prep(100, 440), prep(420, 880), prep(920, 1230)
Yi, Xi = np.mgrid[0:img.shape[0], 0:img.shape[1]]                                 # borra los ojos pintados: ahí va el ojo de verdad
for A_, cx, cy, rx_, ry_ in ((F_, 204, 180, 29, 29), (L_, 747, 181, 38, 33)):
    q = np.clip((1.25 - np.hypot((Xi-cx)/rx_, (Yi-cy)/ry_))/.2, 0, 1)[..., None]; A_[:] = A_*(1-q) + V(238, 214, 206)*q
yy, xx = np.mgrid[0:512, 0:640]; th = (xx+.5)/640*2*pi; y = 93 + (yy+.5)/512*497
gth = np.linspace(0, 2*pi, 121); gy = np.linspace(93, 590, 140); G = np.array([[surf(a, b) for a in gth] for b in gy]); dth = np.gradient(G, axis=1); dy = np.gradient(G, axis=0); Ng = nrm(np.cross(dy, dth))
if Ng[60, 0, 2] < 0: Ng = -Ng
mp = lambda A: sample(A, th/(2*pi)*120, (y-93)/497*139); Px, Nn = mp(G), nrm(mp(Ng))
fy = 672 - Px[..., 1]; wf = np.clip(-Nn[..., 2], 0, 1)**2.2; wb = np.clip(Nn[..., 2], 0, 1)**2.2; ws = np.clip(np.abs(Nn[..., 0]) - .12, 0, 1)**2.2*1.1 + 1e-4
face = np.clip(1 - np.abs(fy-200)/95, 0, 1) * (Nn[..., 2] < .1); wf = wf * (1 + 5*face)
c = (sample(F_, 270 - np.abs(Px[..., 0]), fy)*wf[..., None] + sample(K_, 1075 + Px[..., 0], fy)*wb[..., None] + sample(L_, 690 - Px[..., 2], fy)*ws[..., None]) / (wf+wb+ws)[..., None]
rb = np.clip((y-452-14*np.sin(th*9)-10*np.sin(th*23+y*.1))/62, 0, 1)*np.clip((1.25-np.minimum(th, 2*pi-th))/.45, 0, 1); lum = c.mean(-1, keepdims=True); blue = lum/105*V(66, 132, 182); c = c*(1-rb[..., None]*.93) + blue*rb[..., None]*.93
atlas[0:512, 0:640] = c*(1 - .45*np.clip((y-128)/-20, 0, 1)[..., None])

def place(vv, pos, grow, up):
    g = nrm(grow); u = nrm(np.asarray(up, float) - g*(np.asarray(up, float) @ g)); s = np.cross(u, g); return np.asarray(pos) + vv @ np.array([s, u, g])
# plumitas sueltas sobre el cuerpo (gola, pecho, espalda): rompen la silueta y toman el color de debajo
rng = np.random.default_rng(3)
def tuft(th0, y0, L, W, lift, seg=3, tile=None):
    p, q = surf(th0, y0), surf(th0, y0 + 6); n = nrm(surf(th0, y0, 8) - p); g = nrm(nrm(q - p) + n*lift); vv, _, ff = leaf(L, W, seg, bend=.12, cup=.25, tip=.2, base=.75); r = max(60., hw(y0))
    uvv = [buv(np.clip(th0 + lv[0]/r, 0, 2*pi), min(y0 + 4 + lv[2]*.9, 588)) for lv in leaf(L, W, seg)[0]]; uvv = uvv if tile is None else leaf(L, W, seg, uv0=tile)[1]; M.add(place(vv, p + n, g, n), uvv, ff, bw(y0 + 8))
for r_, (y0, n, L, W, lift) in enumerate([(272, 17, 44, 23, .26), (292, 19, 42, 22, .32), (345, 13, 38, 22, .16), (382, 13, 40, 23, .14), (425, 13, 42, 24, .13), (470, 12, 42, 24, .14), (512, 11, 44, 24, .2)]):
    for i in range(n):
        a = 2*pi*(i + .5*(r_ % 2))/n
        if y0 < 280 and abs(a-pi) < .75: continue          # deja libre la barbilla
        if y0 > 280 and min(a, 2*pi-a) < 1.75: continue      # la espalda lleva plumas enteras, más abajo
        tuft(a, y0 + rng.uniform(-4, 4), L*rng.uniform(.9, 1.1), W, lift, 5 if y0 < 350 else 4, None if y0 > 300 else R(576 if (i*7 + r_) % 3 else 512, 868, 640 if (i*7 + r_) % 3 else 576, 1024, 2.5))

# ---------------- pico ----------------
def loft(st, k, uv0, bone):
    """st: (arriba(x,y), abajo(x,y), medio ancho) en la vista lateral"""
    st = np.array([[*a, *b, h] for a, b, h in st], float); t = np.linspace(0, len(st)-1, (len(st)-1)*2 + 1); st = cr(np.arange(len(st)), st, t); G = []
    for x1, y1, x2, y2, h in st:
        c = P(0, (y1+y2)/2, (x1+x2)/2); u = P(0, y1, x1) - c; G.append([c + u*np.cos(a) + V(h*np.sin(a), 0, 0) for a in np.linspace(-pi, pi, k+1)])
    v, uv, f = grid(G, uv0); M.add(v, uv, orient(v, f, np.array([np.mean(g[:-1], 0) for g in G])), bone)
PU = [((806, 147), (790, 200), 37), ((826, 147), (797, 214), 44), ((846, 151), (806, 228), 45), ((864, 164), (820, 240), 42), ((878, 188), (836, 250), 36), ((884, 217), (846, 259), 28), ((881, 248), (850, 270), 18), ((869, 276), (852, 283), 8.5), ((855, 291), (853, 290), 1)]
PJ = [((772, 208), (770, 284), 50), ((790, 216), (781, 294), 57), ((808, 228), (799, 297), 57), ((824, 240), (817, 294), 50), ((838, 250), (834, 285), 37), ((848, 257), (846, 272), 21), ((852, 262), (852, 265), 3)]
def pico(st, lift, nt, na):
    st = np.array([[*a, *b, h] for a, b, h in st], float); st = cr(np.arange(len(st)), st, np.linspace(0, len(st)-1, nt)); G = []
    for x1, y1, x2, y2, h in st:
        c = P(0, (y1+y2)/2, (x1+x2)/2); u = P(0, y1, x1) - c; G.append([c + u*(np.cos(a) if not lift else (np.cos(a) if np.cos(a) < 0 else np.cos(a)**1.6)) + V(h*np.sign(np.sin(a))*abs(np.sin(a))**.86, lift*h/57*abs(np.sin(a))**3, 0) for a in np.linspace(-pi, pi, na)])
    return np.array(G)
UP, UJ = (0, 580, 500, 850), (512, 580, 1012, 850)                                      # pico de arriba y de abajo en la textura de la cara
for st, lf_, box, bn, nt in ((PU, 0, UP, 'head', 17), (PJ, 30, UJ, 'jaw', 13)):
    G = pico(st, lf_, nt, 19); v, uv, f = grid(G, R(*box)); M.add(v, uv, orient(v, f, np.array([np.mean(g[:-1], 0) for g in G])), bn, mat=1)
v, uv, f = ball(P(0, 246, 796), (25, 9, 30), 8, 5, R(996, 484, 1020, 508)); M.add(v, uv, f, 'jaw')
nz = gaussian_filter(rng.normal(size=(128, 192)), (9, 1.5)); nz /= nz.std()
atlas[480:512, 992:1024] = V(226, 120, 118)

# ---------------- ojos ----------------
e = np.mgrid[0:128, 0:128]; rr = np.hypot(e[0]-63.5, e[1]-63.5)/64; aa = np.arctan2(e[0]-63.5, e[1]-63.5)   # vista plana: radio = ángulo/90°
eye = np.zeros((128, 128, 3)) + V(250, 246, 240); eye *= (1-.25*np.clip((rr-.55)/.45, 0, 1))[..., None]
fib = gaussian_filter(rng.normal(size=128*3), 1.2)[((aa+pi)/(2*pi)*383).astype(int)]; ir = rr < .50; iris = V(188, 104, 20) + (fib*40)[..., None] + (np.clip((e[0]-64)/40, -.4, 1)*34)[..., None]
eye = np.where(ir[..., None], iris*(1-.62*np.clip((rr-.41)/.09, 0, 1))[..., None], eye); pup_ = np.where((rr < .90)[..., None], V(14, 10, 9), V(120, 74, 22))
hl = np.exp(-(((e[1]-40)/21)**2 + ((e[0]-38)/21)**2)**4)[..., None]; h2 = .55*np.exp(-(((e[1]-88)/11)**2 + ((e[0]-90)/11)**2)**2)[..., None]; pup_ = pup_*(1-hl) + 255*hl; pup_ = pup_*(1-h2) + 255*h2
EYT = eye; atlas[384:512, 768:800] = V(214, 178, 172); atlas[384:512, 768:800] *= (1-.10*np.clip(np.sin(np.arange(128)/128*2*pi*5), 0, 1))[:, None, None]; atlas[496:512, 768:800] = V(96, 58, 56)
for s in (1, -1):
    d = nrm(V(.36*s, .0, -.93)); r0 = R0; Zc = d; Xc = nrm(np.cross((0, 1, 0), Zc)); Yc = np.cross(Zc, Xc); G = []; U = []
    for a in np.linspace(0, 1, 9)*pi*.62:
        for b in np.linspace(0, 2*pi, 23): G.append(EY[s] + r0*(Zc*np.cos(a) + np.sin(a)*(Xc*np.cos(b) + Yc*np.sin(b)))); q = min(a/(pi/2), .98); U.append(((82 - np.cos(b)*q*78)/AT, (938 - np.sin(b)*q*78)/AT))
    G = np.array(G); _, _, f = grid(G.reshape(9, 23, 3)); M.add(G, U, orient(G, f, EY[s][None]), 'eye_'+nm[s], n=nrm(G-EY[s]), mat=1)
    G = [EY[s] + d*(r0+1.0)]; U = [(246/AT, 938/AT)]                               # pupila: casquete propio, crece y se encoge con la emoción
    for a_ in (.18, .35, .52):
        for b in np.linspace(0, 2*pi, 15)[:-1]: G.append(EY[s] + d*.8 + (r0+.1)*(d*np.cos(a_) + np.sin(a_)*(Xc*np.cos(b) + Yc*np.sin(b)))); U.append(((246 - np.cos(b)*76*a_/.52)/AT, (938 - np.sin(b)*76*a_/.52)/AT))
    G = np.array(G); f = [(0, 1+i, 1+(i+1) % 14) for i in range(14)] + [t for q in (0, 1) for i in range(14) for t in ((1+q*14+i, 15+q*14+i, 15+q*14+(i+1) % 14), (1+q*14+i, 15+q*14+(i+1) % 14, 1+q*14+(i+1) % 14))]; M.add(G, U, orient(G, np.array(f), EY[s][None]), 'pupil_'+nm[s], n=nrm(G-EY[s]), mat=1)
    # párpado: media cáscara que descansa arriba y atrás; al girar en -X cierra
    pole = nrm(V(.25*s, .30, .92)); Xc = nrm(np.cross((0, 1, 0), pole)); Yc = np.cross(pole, Xc); G = np.array([[EY[s] + (r0+3.8)*(pole*np.cos(a) + np.sin(a)*(Xc*np.cos(b)+Yc*np.sin(b))) for b in np.linspace(0, 2*pi, 23)] for a in np.linspace(.35, 1, 5)*pi*.53])
    v, uv, f = grid(G, R(332, 860, 416, 1020, 3)); M.add(v, uv, orient(v, f, EY[s][None]), 'lid_'+nm[s], mat=1)
    pole = nrm(V(.25*s, -.20, .95)); Xc = nrm(np.cross((0, 1, 0), pole)); Yc = np.cross(pole, Xc); G = np.array([[EY[s] + (r0+3.2)*(pole*np.cos(a) + np.sin(a)*(Xc*np.cos(b)+Yc*np.sin(b))) for b in np.linspace(0, 2*pi, 23)] for a in np.linspace(.5, 1, 4)*pi*.53]); v, uv, f = grid(G, R(332, 860, 416, 985, 3)); M.add(v, uv, orient(v, f, EY[s][None]), 'lidb_'+nm[s], mat=1)

# ---------------- plumas del atlas ----------------
pl = np.array(Image.open(H + '/ref/plumas.webp').convert('RGB')).astype(float)
def strip(x0, x1, y0, y1, gain=(1, 1, 1), tint=None, k=0.):
    a = pl[y0:y1, x0:x1]; m = (a.min(-1) < 222) & ((a.max(-1)-a.min(-1)) > 40); L = []; Rr = []
    for r in range(y1-y0): c = np.where(m[r])[0]; L.append(c[0] if len(c) else 0); Rr.append(c[-1] if len(c) else x1-x0-1)
    L, Rr = gaussian_filter1d(np.array(L, float), 6)+4, gaussian_filter1d(np.array(Rr, float), 6)-4; cc = bleed(a, binary_erosion(m, iterations=2)); hh = y1-y0
    t = (np.arange(256)+.5)/256; rw = (1-t)*(hh-1); u = (np.arange(64)+.5)/64; Yc = np.repeat(rw[:, None], 64, 1); Xc = np.interp(rw, np.arange(hh), L)[:, None]*(1-u) + np.interp(rw, np.arange(hh), Rr)[:, None]*u
    o = sample(cc, Xc, Yc)*np.array(gain)
    if tint is not None: o = o*(1-k) + (o.mean(-1, keepdims=True)/o.mean())*np.array(tint, float)*k
    o *= (.62 + .38*np.clip(t/.45, 0, 1))[:, None, None]; ed = np.abs(u-.5)*2; o *= (1 - .38*np.clip((ed-.78)/.22, 0, 1)**1.5)[None, :, None]; o *= (1 + .16*np.exp(-((t-.95)/.05)**2))[:, None, None]
    return np.clip(o, 0, 255)
FT = {}
for i, (n, a) in enumerate({'blue': (37, 160, 44, 540, (1.05, 1.15, 1.08), (36, 84, 152), .55), 'bluegreen': (358, 485, 194, 575, (1, 1.1, 1.1), (44, 104, 142), .5), 'yellow': (515, 655, 290, 575, (1.0, .97, .85)), 'red': (692, 832, 272, 585, (1.0, .82, .78)), 'redtail': (1058, 1152, 44, 560, (1.22, 1.0, .95), (212, 44, 32), .45), 'bluetail': (1206, 1302, 44, 560, (.55, .8, 1.02))}.items()):
    atlas[0:256, 640+64*i:704+64*i] = strip(*a); FT[n] = R(640+64*i, 0, 704+64*i, 256, 2.5)

# colores nuevos de pluma: rabadilla celeste, rojo hondo y cola larga con punta azul
def put_f(n, x, y, a): atlas_f.append((n, x, y, cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (64, 156), interpolation=cv2.INTER_AREA))); FT[n] = R(x, y, x+64, y+156, 2.5)
atlas_f = []; rd = strip(692, 832, 272, 585, (1.0, .82, .78)); bl = strip(358, 485, 194, 575, (1.15, 1.2, 1.2), (96, 160, 204), .72); lt = strip(1058, 1152, 44, 560, (1.02, .86, .84), (178, 38, 30), .5); bt = strip(37, 160, 44, 540, (1.05, 1.15, 1.08), (40, 96, 168), .6)
t_ = np.linspace(0, 1, 256)[:, None, None]; put_f('rump', 448, 868, bl); put_f('hondo', 512, 868, rd*V(.80, .74, .78)); FT['ceja'] = R(704, 936, 768, 1024, 2.5); put_f('vivo', 576, 868, rd*V(1.02, .84, .84)); k_ = np.clip((t_-.80+.05*np.abs(np.linspace(-1, 1, 64))[None, :, None])/.14, 0, 1); put_f('larga', 640, 868, lt*(1-k_)+bt*k_)
def pluma(kind, th0, y0, L, W, lift, bend=.10):
    p, q = surf(th0, y0), surf(th0, y0+6); n = nrm(surf(th0, y0, 8)-p); g = nrm(nrm(q-p)+n*lift); vv, uu, ff = leaf(L, W, 3, bend=bend, cup=.30, tip=.35, base=.7, uv0=FT[kind]); M.add(place(vv, p+n*1.5, g, n), uu, ff, bw(y0+10))
for r_, (y0, n_, L, W, lift) in enumerate([(298, 9, 40, 19, .46), (320, 9, 46, 21, .36), (344, 10, 54, 24, .26), (370, 10, 58, 26, .20), (398, 10, 60, 27, .17), (426, 10, 60, 27, .16), (454, 9, 60, 27, .17), (482, 9, 58, 26, .2), (508, 8, 56, 25, .24), (530, 7, 54, 24, .3)]):
    for i in range(n_):
        a = np.interp(i+.5*(r_ % 2)*(1 if i < n_-1 else .0), [0, n_-1], [-1.75, 1.75])+rng.uniform(-.04, .04); u_ = rng.random(); side = abs(a) > 1.25
        kd = ('rump' if y0 > 470 or (y0 > 440 and u_ < .5) else 'hondo' if u_ < .34 else 'vivo' if u_ > .66 else 'red') if not (side and y0 > 440) else ('hondo' if u_ < .5 else 'red'); pluma(kd, a % (2*pi), y0+rng.uniform(-4, 4), L*rng.uniform(.92, 1.12), W, lift*rng.uniform(.8, 1.3))
# ---------------- cejas de pluma ----------------
BN = {}
for s in (1, -1):
    y0 = 134; th_ = min(np.linspace(pi*.5, pi, 200), key=lambda a: abs(abs(surf(a, y0)[0])-66)); th_ = th_ if surf(th_, y0)[0]*s > 0 else 2*pi-th_; p0 = surf(th_, y0); n0 = nrm(surf(th_, y0, 8)-p0); BN[s] = n0; tg = nrm(np.cross(n0, V(0, 1, 0))); tg = tg*(1 if tg[0]*s > 0 else -1); B('brow_'+nm[s], p0, 'head')
    for L, W, an_, off in ((38, 5.5, -4, 6), (30, 4.8, 9, 5.5), (28, 4.4, -13, 5)):
        g = nrm(tg*np.cos(np.radians(an_)) + V(0, 1, 0)*np.sin(np.radians(an_)) - n0*.05); vv, uu, ff = leaf(L, W, 4, bend=.16, cup=.3, tip=.5, base=.8, uv0=FT['ceja']); M.add(place(vv, p0 - tg*27 + n0*off, g, n0), uu, ff, 'brow_'+nm[s])
# ---------------- alas ----------------
def arm(t):
    """punto a lo largo del hueso del ala; t 0..3"""
    i = min(int(t), 2); return AR[i]*(1-(t-i)) + AR[i+1]*(t-i)
def feather(kind, L, W, pos, ang, lift, roll, seg, w, s, up=1, bend=.10):
    """ang: 0=hacia atrás, 90=hacia la punta del ala"""
    vv, uu, ff = leaf(L*WK, W*WK, seg, bend=bend*up, cup=.22*up, tip=.55, base=.55, uv0=FT[kind], up=up); vv = vv @ rz(np.radians(roll)).T; vv = vv @ ry(np.radians(ang)).T + pos + V(0, lift, 0); vv[:, 0] *= s
    M.add(vv, uu, ff[:, ::-1] if s < 0 else ff, w)
def fw(t, s):
    """peso de plumas según su lugar en el brazo"""
    w = 'wing_'+nm[s]; ks = [(.3, '_t'), (1.25, '_s1'), (1.85, '_s2'), (2.08, '_p1'), (2.35, '_p2'), (2.65, '_p3'), (2.95, '_p4')]
    if t <= ks[0][0]: return {w+ks[0][1]: 1}
    for (a, na), (b, nb) in zip(ks, ks[1:]):
        if t <= b: k = (t-a)/(b-a); return {w+na: 1-k, w+nb: k}
    return {w+ks[-1][1]: 1}
def aw(t, s):
    w = 'wing_'+nm[s]; k0, k1 = np.clip((t-.8)/.4, 0, 1), np.clip((t-1.85)/.3, 0, 1); q = .5*(t < .05); return {'chest': q, w: 1-k0-q, w+'_2': k0*(1-k1), w+'_3': k1}
mixw = lambda a, b, k: {n: a.get(n, 0)*(1-k)+b.get(n, 0)*k for n in set(a) | set(b)}
def ang(t): return float(cr([0, 1, 1.9, 2.1, 2.5, 3], [-6, 2, 10, 19, 53, 88], t))
for s in (1, -1):
    ts = np.linspace(0, 3, 10); v, uv, f = tube([arm(t)+V(0, 0, 4) for t in ts], [(24-5.4*t, 21-5*t) for t in ts], 8, (FT['red'][0], .10, FT['red'][2], .22)); v[:, 0] *= s; w = [aw(ts[min(max(i-1, 0), 9)], s) for i in range(12) for _ in range(9)]; M.add(v, uv, f[:, ::-1] if s < 0 else f, w)
    for t in np.linspace(.12, 1.98, 12): feather('blue', cr([0, 1, 2], [118, 150, 168], t), 18, arm(t)+V(0, 0, 4), ang(t), -1.2, 9, 4, fw(t, s), s)
    for i, t in enumerate(np.linspace(2.04, 3, 10)): feather('blue', cr([2, 2.5, 3], [170, 226, 214], t), cr([2, 2.3, 3], [16.5, 13.5, 11.5], t), arm(t), ang(t), -1.2-(i*.5), 9, 6, fw(t, s), s, bend=.05)
    for t in np.linspace(.15, 2.95, 13): feather('bluegreen', cr([0, 1, 2, 3], [84, 96, 98, 92], t), 17, arm(t), ang(t), 6, 8, 3, mixw(aw(t, s), fw(t, s), .75), s, bend=.16)
    for t in np.linspace(.1, 2.62, 12): feather('yellow', cr([0, 1, 2, 3], [66, 80, 76, 58], t), 16.5, arm(t), ang(t), 12, 8, 3, mixw(aw(t, s), fw(t, s), .55), s, bend=.2)
    for t in np.linspace(.0, 2.5, 12): feather('red', cr([0, 1, 2, 3], [40, 42, 40, 30], t), 15, arm(t), ang(t)*.9, 18-2*t, 6, 3, mixw(aw(t, s), fw(t, s), .3), s, bend=.3)
    for t in np.linspace(.05, 2.7, 13): feather('red', cr([0, 1, 2, 3], [34, 32, 30, 24], t), 14, arm(t)+V(0, 0, -11), ang(t)*.8, 21-3.6*t, 5, 2, aw(t, s), s, bend=.35)
    for t in np.linspace(.1, 2.8, 9): feather('red', cr([0, 1, 2, 3], [58, 66, 62, 44], t), 21, arm(t), ang(t), -12+2*t, -7, 2, mixw(aw(t, s), fw(t, s), .55), s, up=-1, bend=-.05)

    for y0, dx, L in ((352, 1.05, 52), (372, 1.2, 56), (352, .72, 50), (376, .85, 54), (346, 1.45, 46)):   # escapulares: unen el ala con el cuerpo
        tuft(dx if s > 0 else 2*pi-dx, y0, L, 23, .1)
# ---------------- cola ----------------
def tailw(d, side):
    a, b = np.clip((d-60)/120, 0, 1), np.clip((d-185)/120, 0, 1); w = {'tail': (1-a), 'tail_2': a*(1-b), 'tail_3': b}; k = .55*min(1, abs(side)/3)
    n = 'tail_f' + ('r' if side > 0 else 'l'); return {**{q: x*(1-k) for q, x in w.items()}, n: k} if side else w
TU = nrm(V(0, .83, .56))
def tfeather(kind, L, W, fan, lift, side, seg=6, back=0., up=1):
    vv, uu, ff = leaf(L, W, seg, bend=.05*up, cup=.2*up, tip=.6, base=.5, uv0=FT[kind], up=up); vv = vv @ rz(np.radians(-side*2.5)).T @ ry(np.radians(fan)).T; d = vv[:, 2].copy(); M.add(place(vv, TB - TD*back + TU*lift + V(side*3.2, 0, 0), TD, TU), uu, ff, [tailw(x, side) for x in d])
for sd in (-5, 5, -4, 4, -3, 3): tfeather({5: 'rump', 4: 'bluetail', 3: 'blue'}[abs(sd)], {5: 150, 4: 200, 3: 252}[abs(sd)], 15, sd*4.3, 8-abs(sd)*2.0, sd, 7)
for sd in (-2, 2, -1, 1): tfeather('larga', {2: 318, 1: 372}[abs(sd)], 15.5, sd*2.9, 8-abs(sd)*2.0, sd, 8)
tfeather('larga', 412, 16, 0, 9.5, 0, 9)
for sd in (-2, 2, -1, 1, 0): tfeather('rump', 96-abs(sd)*8, 21, sd*9, 14-abs(sd)*1.4, sd, 3, 12)
for sd in (-1, 1): tfeather('red', 80, 20, sd*8, -4, sd, 3, 8, -1)

# ---------------- patas ----------------
UL = R(800, 384, 992, 512, 3); leg = sample(img, *np.meshgrid(np.linspace(655, 735, 192), np.linspace(652, 667, 128))); leg = leg*.45 + V(112, 104, 102)*.62
leg *= (.86 + .14*np.cos(np.arange(128)/128*2*pi*11))[:, None, None]; atlas[384:512, 800:992] = leg; atlas[448:480, 992:1024] = V(50, 46, 46); atlas[384:448, 992:1024] = V(118, 110, 106)
CL = R(994, 450, 1022, 478)
for s in (1, -1):
    n = 'leg_'+nm[s]; h, k, a = LG[s]
    C = [h+V(-8*s, 26, 0), h, h+V(2*s, -30, 2), k+V(0, 4, 1), k+V(0, -8, 0)]; Rr = [(34, 44), (44, 54), (40, 45), (27, 29), (15, 16)]; v, uv, f = tube(C, Rr, 10, (0, 0, 1, 1), up=(0, 0, 1)); uv = [buv(.35+u_[0]*1.7 if s > 0 else 2*pi-.35-u_[0]*1.7, 455 + u_[1]*110) for u_ in uv]
    M.add(v, uv, f, [mixw({'hips': 1}, {n: 1}, np.clip((h[1]+22-p[1])/34, 0, 1)) for p in v])
    for i in range(7):
        an = 2*pi*i/7; d = V(np.sin(an), 0, np.cos(an)); vv, _, ff = leaf(30, 15, 2, bend=.15, cup=.25, tip=.2, base=.8); uu = [buv(.8 if s > 0 else 2*pi-.8, 520+q[2]) for q in vv]; M.add(place(vv, k+V(0, 16, 1)+d*24, V(0, -1, 0)+d*-.12, d), uu, ff, n)
    v, uv, f = tube([k+V(0, 4, 0), k*.5+a*.5+V(0, 0, 2), a, a+V(0, -8, -3)], [12, 10.5, 12, 11], 8, UL); M.add(v, uv, f, [mixw({n+'_2': 1}, {n+'_foot': 1}, np.clip((a[1]+10-p[1])/14, 0, 1)) for p in v])
    for da, L in ((-30, 46), (2, 54), (34, 46), (198, 34)):
        d = ry(np.radians(-da*s)) @ V(0, 0, -1); pts = [a+V(0, -6, 0), a+d*L*.4+V(0, -7, 0), a+d*L*.75+V(0, -11, 0), a+d*L+V(0, -13, 0)]; v, uv, f = tube(pts, [10, 9.2, 8.3, 6.5], 6, UL); M.add(v, uv, f, [mixw({n+'_foot': 1}, {n+'_toes': 1}, np.clip((((p-a) @ d)-20)/14, 0, 1)) if da < 90 else {n+'_foot': 1} for p in v])
        v, uv, f = tube([a+d*(L-3)+V(0, -12, 0), a+d*(L+8)+V(0, -11.5, 0), a+d*(L+17)+V(0, -19, 0)], [5.5, 4.2, .6], 5, CL, cap=False); M.add(v, uv, f, n+('_toes' if da < 90 else '_foot'))

# ---------------- sombrero ----------------
HK = 32; HC = rig.pos['hat']; tilt = rx(np.radians(7)); yy, xx = np.mgrid[0:512, 0:1024]
wv = gaussian_filter(rng.normal(size=(512, 1024)), .7)*8 + (np.sin(xx*pi/2+.6)*np.sin(yy*pi/2+.6))*9 + gaussian_filter(rng.normal(size=(512, 1024)), (.6, 5))*22 + gaussian_filter(rng.normal(size=(512, 1024)), (5, .6))*22 + gaussian_filter(rng.normal(size=(512, 1024)), 26)*150; cl = V(208, 184, 142) + wv[..., None]
hat = cl.copy()
def stitch(y, x0=0, x1=768):
    hat[y+2:y+4, x0:x1] *= .82; hat[y, x0:x1] *= .80; d = (np.arange(x0, x1) % 9) < 6; hat[y-1:y+1, x0:x1][:, d] = hat[y-1:y+1, x0:x1][:, d]*.4 + V(236, 224, 196)*.6
hat[0:192, 0:768] *= (1.05 - .2*np.linspace(0, 1, 192)**3)[:, None, None]; stitch(24); stitch(150)
hat[178:192, 0:768] *= np.linspace(.9, .62, 14)[:, None, None]; hat[192:206, 0:768] *= np.linspace(.66, .95, 14)[:, None, None]
for q in (222, 240, 258, 276, 294, 312, 328): stitch(q)
for q in (192, 576):                                                            # costuras y ojales a los lados
    hat[24:186, q-1:q+1] *= .7; hat[24:186, q+2:q+4] *= 1.06
    for ox in (-26, 26): rr2 = np.hypot(xx-(q+ox), yy-62); hat[(rr2 < 8)] = V(150, 134, 104); hat[(rr2 < 4)] = V(64, 54, 42)
hat[0:256, 768:1024] = cl[0:256, 768:1024]*(1.02-.10*(np.hypot(xx[0:256, 768:1024]-896, yy[0:256, 768:1024]-128)/128)[..., None]**2); hat[126:128, 768:1024] *= .8
hat[340:352, 0:768] = cl[340:352, 0:768]*.9; hat[256:512, 768:1024] = cl[256:512, 768:1024]*.66                                                   # forro bajo el ala
# parche con el logo oficial
PW, PH = 476, 156; pt = np.zeros((PH, PW, 3)) + V(240, 230, 206) + gaussian_filter(rng.normal(size=(PH, PW)), .8)[..., None]*5; lg = Image.open(H + '/../../../logo_honduras_secreta_oficial.png').convert('RGBA'); sc = min((PW-26)/lg.width, (PH-18)/lg.height); lg = np.array(lg.resize((int(lg.width*sc), int(lg.height*sc)), Image.LANCZOS)).astype(float); a = lg[..., 3:]/255; lg[..., :3] = bleed(lg[..., :3], a[..., 0] > .5); a = np.clip(np.maximum(a, gaussian_filter(a, (1.0, 1.0, 0))*1.9), 0, 1); lm = lg[..., :3].mean(-1, keepdims=True); lg[..., :3] = (lm+(lg[..., :3]-lm)*1.25)*np.clip(1.25-lm/330, .55, 1); x0, y0 = (PW-lg.shape[1])//2, (PH-lg.shape[0])//2; pt[y0:y0+lg.shape[0], x0:x0+lg.shape[1]] = pt[y0:y0+lg.shape[0], x0:x0+lg.shape[1]]*(1-a) + lg[..., :3]*a
for i in (5, 6): pt[i, ::1] *= .8; pt[-i-1] *= .8; pt[:, i] *= .8; pt[:, -i-1] *= .8
pt[:3] *= .8; pt[-3:] *= .7; pt[:, :3] *= .8; pt[:, -3:] *= .8; PT = pt; atlas[512:1024] = np.clip(hat, 0, 255)
for n_, x_, y_, a_ in atlas_f: atlas[y_:y_+156, x_:x_+64] = a_
atlas[936:1024, 704:768] = cv2.resize(np.clip(rd*V(.90, .62, .6), 0, 255).astype(np.uint8), (64, 88), interpolation=cv2.INTER_AREA); PUT = pup_
ripple = lambda a: 1 + .018*np.sin(3*a+1) + .012*np.sin(5*a+2)
def hp(r, y, a, fz=1.05): return HC + tilt @ V(r*np.sin(a)*ripple(a), y, r*np.cos(a)*fz*ripple(a))
def up_(v, f, s): return f if np.median(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])[:, 1])*s > 0 else f[:, ::-1]
an = np.linspace(0, 2*pi, HK+1)
crown = [(62, 95), (76, 89.5), (85, 78), (90.5, 58), (95, 30), (98, 4)]; G = np.array([[hp(r, y, a) for a in an] for r, y in crown]); v, uv, f = grid(G, R(0, 512, 768, 704)); SB.add(v, uv, orient(v, f, np.array([HC+tilt@V(0, y*.6, 0) for _, y in crown])), 'hat')
top = [(0, 99.5), (36, 98.5), (62, 95)]; G = np.array([[hp(r, y, a) for a in an] for r, y in top]); v, _, f = grid(G); uv = np.array([((896+r/62*122*np.sin(a))/AT, (640+r/62*122*np.cos(a))/AT) for r, _ in top for a in an]); SB.add(v, uv, up_(v, f, 1), 'hat')
def brim(r, u, a):                                                                       # menos caída al frente
    fr_ = max(0, -np.cos(a)); drop = 38*(1-.72*fr_**1.5) + 4*np.sin(2*a+.6); return hp(98+(r-98)*(1+.03*fr_), 4 - drop*u**1.25, a)
br = [(98, 0), (112, .25), (128, .56), (143, .84), (152, 1.)]; G = np.array([[brim(r, u, a) for a in an] for r, u in br]); v, uv, f = grid(G, R(0, 704, 768, 852)); SB.add(v, uv, up_(v, f, 1), 'hat')
G = np.array([[brim(r, u, a)-V(0, d, 0) for a in an] for r, u, d in ((152, 1, 0), (153, 1, 2), (152, 1, 4), (92, -.1, 3))]) if False else np.array([[brim(r, u, a)-V(0, d, 0) for a in an] for r, u, d in ((152, 1, 0), (153, 1, 2), (152, 1, 4), (98, 0, 4))]); v, uv, f = grid(G, R(770, 770, 1022, 1022)); SB.add(v, uv, up_(v, f, -1), 'hat')
pa = np.linspace(-.56, .56, 9); G = np.array([[hp(np.interp(y, [4, 30, 58, 78], [98, 95, 90.5, 85])+2.2, y, pi+q) for q in pa] for y in np.linspace(69, 21, 4)]); v, uv, f = grid(G, R(424, 862, 900, 1018, .5)); f = f if np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]])[2] < 0 else f[:, ::-1]; SB.add(v, uv, f, 'hat', mat=1)
G = np.array([[hp(np.interp(y, [4, 30, 58, 78], [98, 95, 90.5, 85])+2.2, y, q*1.4) for q in pa] for y in np.linspace(80, 13, 4)]); v, uv, f = grid(G, R(424, 862, 900, 1018, .5)); f = f if np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]])[2] > 0 else f[:, ::-1]; SB.add(v, uv, f, 'hat', mat=1)     # logo atrás: casi siempre se le ve de espalda

SB.v = list(np.array(SB.v)*S)
M.v = list(np.array(M.v)*S)
for b in rig.pos: rig.pos[b] = rig.pos[b]*S
rig.brow = BN
def cabeza():
    """textura propia de la cabeza (1024): piel, plumas y pico proyectados desde ref/cabeza.webp; ojos, pupilas, párpados y logo a mayor tamaño"""
    im = np.array(Image.open(H + '/ref/cabeza.webp').convert('RGB')).astype(float); E = 1.5; ox, oy = 90, 60; k = .557              # E: píxeles por unidad del dibujo a media resolución
    ox, oy = 90*1., 60*1.; HH, WW = im.shape[:2]; yi, xi = np.mgrid[0:HH, 0:WW]; dx, dy = xi/E+ox, yi/E+oy                        # coordenadas del dibujo (1360×765)
    def poly(p): m = np.zeros((HH, WW), np.uint8); cv2.fillPoly(m, [np.round((np.array(p, float)-[ox, oy])*E).astype(np.int32)], 1); return m > 0
    bgm = np.abs(im - np.median(im[:40, :40].reshape(-1, 3), 0)).max(-1) > 24; bgm = binary_erosion(binary_fill_holes(bgm), iterations=4)
    lum = im.mean(-1); st = im.max(-1)-im.min(-1); redm = np.clip((st-95)/50, 0, 1)[..., None]
    crown = V(*np.median(im[(dy > 120) & (dy < 200) & (dx > 300) & (dx < 450)], 0)); bod = V(*np.median(atlas[20:200, 200:440].reshape(-1, 3), 0)) if 0 else V(176, 34, 28); im = im*(1-redm) + im*np.clip(V(198, 40, 30)/crown, .5, 1.1)*redm
    bf = poly([(285, 262), (318, 226), (432, 226), (466, 262), (484, 370), (480, 430), (444, 486), (375, 512), (306, 486), (268, 430), (266, 360)]); bs = poly([(1108, 262), (1140, 226), (1190, 228), (1256, 300), (1256, 420), (1192, 508), (1056, 504), (1040, 460), (1052, 376), (1086, 315)])
    ey = (np.hypot((dx-235)/52, (dy-291)/66) < 1) | (np.hypot((dx-512)/52, (dy-291)/66) < 1) | (np.hypot((dx-1015)/66, (dy-287)/66) < 1)
    hol = bf | bs | ey; skin = bleed(im, bgm & ~binary_dilation(hol, iterations=5)); hm = gaussian_filter(hol.astype(float), 5)[..., None]; skin = skin*(1-.8*hm) + V(240, 208, 198)*.8*hm; dark = (bf | bs) & (lum < 100) & (st < 34); jaw = bleed(im, binary_erosion(dark, iterations=3)); bk_ = bleed(im, (bf | bs) & bgm & ~binary_erosion(np.zeros_like(bf)))
    fro = lambda A, p: sample(A, (375 - np.abs(p[..., 0])/k - ox)*E, (293 + (672-p[..., 1]-180)/k - oy)*E); lad = lambda A, p: sample(A, (1015 + (690-p[..., 2]-757)/k - ox)*E, (293 + (672-p[..., 1]-180)/k - oy)*E)
    out = np.zeros((AT, AT, 3)) + 128
    # piel y plumas de la cabeza
    U_ = ((np.arange(AT)+.5)/AT-.0015)/.997; tg = np.linspace(0, 2*pi, 2001); tt = np.interp(U_, hu(tg), tg); yy_ = 93 + (np.arange(578)+.5-2)/570*(YS-93); g1 = np.linspace(-.02, 2*pi+.02, 181); g2 = np.linspace(85, 306, 90)
    G = np.array([[surf(a, b) for a in g1] for b in g2]); N_ = nrm(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))); N_ = -N_ if N_[45, 0, 2] < 0 else N_; TT, YY = np.meshgrid(tt, yy_); mp = lambda A: sample(A, (TT-g1[0])/(g1[-1]-g1[0])*180, (YY-85)/221*89); p, n = mp(G), nrm(mp(N_))
    a_ = np.abs(TT-pi); wf = np.clip((1.02-a_)/.30, 0, 1); wf = wf*wf*(3-2*wf); wk = np.clip((a_-2.0)/.6, 0, 1); old = sample(atlas, TT/(2*pi)*639, np.clip((YY-93)/497*511, 0, 510)); c = fro(skin, p)*wf[..., None] + lad(skin, p)*(1-wf)[..., None]
    c = c*(1-wk)[..., None] + old*wk[..., None]; q = np.clip((YY-276)/20, 0, 1)[..., None]; c = c*(1-q) + old*q
    bl_ = .30*np.exp(-((YY-236)/15)**2 - ((a_-.98)/.24)**2)[..., None]; c = c*(1-bl_) + V(240, 120, 104)*bl_                       # rubor
    skc = np.clip((c.min(-1)-78)/30, 0, 1)[..., None]                                       # solo piel, no plumas
    for s in (1, -1):                                                                       # piel limpia y clara sobre el ojo: sin arrugas que parezcan ceño
        e_ = p-EY[s]; ar = np.exp(-((e_[..., 0]*s-(-12))/50)**4 - ((e_[..., 1]-26)/34)**4)[..., None]; c = c*(1-.94*ar*skc) + V(246, 222, 212)*.94*ar*skc
    for s in (1, -1):                                                                       # sombra suave alrededor del ojo
        d = np.linalg.norm(p-EY[s], axis=-1)/R0; c = c*(1-.15*np.exp(-((d-1.0)/.10)**2))[..., None]
    out[:578] = c
    for st_, lf_, (x0, y0, x1, y1), A, up in ((PU, 0, UP, bk_, 1), (PJ, 30, UJ, jaw, 0)):
        w_, h_ = x1-x0, y1-y0; G = pico(st_, lf_, h_, w_); C_ = G[:, :-1].mean(1)[:, None]; N_ = nrm(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))); N_ = N_*np.sign(np.sum(N_*(G-C_), -1).mean()); wf = np.clip(-N_[..., 2]+.10, 0, 1)**3; ws = np.clip(np.abs(N_[..., 0]), 0, 1)**3+1e-4
        c = (fro(A, G)*wf[..., None] + lad(A, G)*ws[..., None])/(wf+ws)[..., None]; a = np.linspace(-pi, pi, w_)[None]; ins = np.clip(((-np.cos(a) if up else np.cos(a))-.45)/.2, 0, 1)[..., None]; c = c*(1-ins) + (V(96, 52, 50) if up else V(74, 40, 42))*ins
        if up: c = c*V(1.0, .955, .87)
        if up:                                                                              # cera rosada con sus narices
            Xq, Yq = np.meshgrid(np.linspace(0, 1, w_), np.linspace(0, 1, h_)); ce = np.clip((.175-.05*np.cos((Xq-.5)*2*pi*2)-Yq)/.035, 0, 1)[..., None]*(1-ins); c = c*(1-ce) + V(238, 200, 190)*(1-.10*np.clip((Yq-.06)/.1, 0, 1))[..., None]*ce
            for sx in (.425, .575): q = ((Xq-sx)/.022)**2 + ((Yq-.115)/.034)**2; c = c*(1-.80*np.exp(-q**2))[..., None] + V(255, 226, 218)*(.35*np.exp(-(np.sqrt(q)-1.7)**2/.12))[..., None]
        else: l_ = c.mean(-1, keepdims=True); c = np.where(ins > .5, c, V(78, 75, 80)*np.clip(l_/np.median(l_), .72, 1.7))
        out[y0:y1, x0:x1] = c
    out[856:1024, 0:166] = cv2.resize(np.clip(EYT, 0, 255).astype(np.uint8), (166, 168), interpolation=cv2.INTER_CUBIC); out[856:1024, 164:330] = cv2.resize(np.clip(PUT, 0, 255).astype(np.uint8), (166, 168), interpolation=cv2.INTER_CUBIC)
    t = np.linspace(0, 1, 168)[:, None, None]; out[856:1024, 330:420] = V(240, 208, 200)*(1-.07*np.clip((np.sin(t*2*pi*4))-.3, 0, 1)); out[1008:1024, 330:420] = V(112, 76, 70); out[856:, 424:] = PT[1, 1]; out[862:862+PH, 424:424+PW] = PT
    r = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); r.save(OUT.replace('.glb', '_cara.png')); return r
if __name__ == '__main__':
    import colmillin_anim as A
    lu = atlas[:512].mean(-1, keepdims=True); rn = np.random.default_rng(9); lo = sum(gaussian_filter(rn.normal(size=(AT, AT)), s_, mode='wrap')*s_*k_ for s_, k_ in ((22, 1.6), (6, .9), (1.4, .35))); lo = np.clip(1+lo*.055, .78, 1.2)[..., None]; atlas[:512] = (lu+(atlas[:512]-lu)*.86)*V(.95, .97, .97)*np.where(np.mgrid[0:512, 0:AT][1][..., None] < 1024, lo[:512], 1)
    msk = (atlas[384:512, 640:800]*0+1); atlas[868:, 448:704] = (atlas[868:, 448:704]*.9+8)*lo[868:, 448:704]
    TILES = [(0, 640+64*i, 256) for i in range(6)]+[(868, 448+64*i, 156) for i in range(4)]
    for y_, x_, h_ in TILES: atlas[y_:y_+h_, x_:x_+64] *= (1+.10*(mp_.barbas(h_, 64, 46*h_//256)-.35))[..., None]              # raquis y barbas también en el color
    cara = cabeza(); ca = np.array(cara).astype(float)
    # ---- relieve y rugosidad del cuerpo y del sombrero ----
    h = mp_.alto(atlas, 6.); h[512:868] *= 1.0; h[0:512, 0:640] *= 1.5
    for y_, x_, h_ in TILES: h[y_:y_+h_, x_:x_+64] = mp_.barbas(h_, 64, 46*h_//256)*1.1
    gr = gaussian_filter(np.random.default_rng(4).normal(size=(AT, AT)), 9); gr /= gr.std(); rg = np.full((AT, AT), .60)+.05*gr
    for y_, x_, h_ in TILES: b_ = mp_.barbas(h_, 64, 46*h_//256); rg[y_:y_+h_, x_:x_+64] = .50-.07*b_+.04*gr[y_:y_+h_, x_:x_+64]
    rg[384:512, 800:1024] = .62; rg[448:480, 992:1024] = .30; rg[480:512, 992:1024] = .25; rg[512:868] = .93; rg[868:, 0:440] = .9; rg[936:1024, 704:768] = .7
    # ---- cabeza: piel, pico con reflejo, ojo húmedo ----
    hc = mp_.alto(ca, 6.); hc[:578] *= 1.5; hc[:578] *= np.where((ca[:578].min(-1) > 105), .35, 1); hc[580:850] = gaussian_filter(np.random.default_rng(6).normal(size=(270, AT)), (14, 1.0))*1.3+mp_.alto(ca, 5)[580:850]*.35; hc[852:, :424] = 0; hc[852:, 424:] *= .8
    st = ca.max(-1)-ca.min(-1); rc = np.where(st > 95, .52, .58)+.04*gr; rc = gaussian_filter(rc, 1.5); rc[580:850, :500] = .27+.05*gr[580:850, :500]; rc[580:850, 512:] = .34+.05*gr[580:850, 512:]; rc[852:, :330] = .05; rc[852:, 330:424] = .42; rc[852:, 424:] = .85
    NB, NC = mp_.normal(h, 1.5), mp_.normal(hc, 1.5); OB, OC = mp_.orm(rg), mp_.orm(rc)
    for m_, o_ in zip((M, SB), mp_.sombra([M, SB])):
        if m_ is M: q_ = np.linalg.norm(np.array(M.v)-np.where(np.array(M.v)[:, :1] > 0, EY[1], EY[-1])*S, axis=1)/(R0*S); o_ = np.where(q_ < 1.9, 1-(1-o_)*.35, o_)        # alrededor del ojo, casi sin sombra: mirada despejada
        o_ = o_[:, None]; m_.c = o_ + (1-o_)*V(.16, .05, .03)*.6          # sombra propia cálida bajo el ala del sombrero, cuello y alas
    im = Image.fromarray(np.clip(atlas, 0, 255).astype(np.uint8)); im.save(OUT.replace('.glb', '_atlas.png'))
    def mt_(n, i, k, sh): return {'name': n, 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorTexture': {'index': i}, 'metallicRoughnessTexture': {'index': i+4}, 'metallicFactor': 0, 'roughnessFactor': 1}, 'normalTexture': {'index': i+2, 'scale': k}, **({'extensions': {'KHR_materials_sheen': {'sheenColorFactor': sh, 'sheenRoughnessFactor': .4}}} if sh else {})}
    MT = [mt_('colmillin', 0, .9, [.10, .06, .045]), mt_('colmillin_cara', 1, .7, None)]
    print({**glb(OUT, [('colmillin', M, 0), ('sombrero', SB, 0)], [im, cara, NB, NC, OB, OC], rig, A.clips(rig), 90, MT), 'mojado': {'color': .74, 'roughness': .45, 'normal': .6, 'sheen': 0, 'secar_s': 7}, 'nota': 'Mojado: al salir del agua poner en los materiales de colmillin color=.74 (gris), roughness=.45, normalScale x.6 y sheen=0, y volver a 1/1/1 en unos 7 s (los mapas hacen el resto; ver mojado). El sombrero es una malla aparte llamada sombrero: ocultarla (visible=false) para poner otro sombrero_*.glb colgado del hueso hat en la posición 0. Colgar tabla.glb del hueso board (posición 0): se inclina y cae con la animación. En vuelo la lleva en las patas; ocultarla si no se quiere. Una sola vez: jump 1.0 s, land .8, take_off 1.4 (termina donde empieza fly), fall_water 1.4 (termina bajo el agua), climb_board 2.4 (empieza en el agua), look_back 2.4, win 3.0. fall_water y climb_board traen su propio arco y su hundimiento: el motor debe dejar p.y en el nivel del agua.'})
