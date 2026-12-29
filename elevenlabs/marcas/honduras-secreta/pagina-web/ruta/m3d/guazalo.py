"""Don Guazalo: cuerpo por formas suaves, chaleco como prenda aparte, sombrero de junco con gafas. Unidades de modelado: píxeles de ref/guaz.webp (y=640 suelo)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from organico import *
import mapas as mp_
H = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; S = 1.15/560; AT = 1024
img = sheet(H+'/ref/guaz.webp')
def P(x, y, z=690): return V(x, 640-y, 690-z)
O = Org()
O.ell('hips', P(0, 520, 668), (104, 92, 96)).ell('hips', P(0, 455, 672), (98, 80, 92)).ell('chest', P(0, 380, 670), (88, 80, 82)).ell('chest', P(0, 322, 666), (74, 48, 62))
O.cap('neck', P(0, 310, 672), P(0, 262, 684), 56, 62)
O.ell('head', P(0, 226, 688), (82, 76, 78)).ell('head', P(0, 262, 718), (62, 40, 50)).cap('head', P(0, 236, 745), P(0, 251, 812), 50, 27).cap('head', P(0, 251, 812), P(0, 253, 846), 26, 13, 6)
nm = {1: 'r', -1: 'l'}
for s in (1, -1):
    a = 'arm_'+nm[s]; O.cap(a, P(66*s, 326, 664), P(118*s, 334, 664), 31, 29).cap(a+'_2', P(118*s, 334, 664), P(182*s, 345, 664), 28, 15).ell(a+'_hand', P(203*s, 347, 666), (20, 9, 15), k=8)
    for i, (dx, dz, L) in enumerate(((14, 15, 24), (22, 5, 30), (22, -5, 29), (16, -14, 24), (-6, 22, 18))): q = P((206+dx*.4)*s, 347, 666+dz*.8); d = nrm(V(dx*s, -.6, -dz*1.0)); O.cap(a+('_dedos' if i in (1, 2, 3) else '_hand'), q, q+d*L, 5.6, 4., 4)
    l = 'leg_'+nm[s]; O.cap(l, P(60*s, 520, 672), P(66*s, 575, 668), 52, 40).cap(l+'_2', P(66*s, 575, 668), P(70*s, 618, 668), 34, 20).ell(l+'_foot', P(76*s, 629, 690), (25, 12, 40), k=10)
    for i in range(5): q = P((62+i*8)*s, 632, 716); O.cap(l+'_foot', q, q+V((i-2)*4*s, -1, -(30-abs(i-1.6)*3)), 7, 5.5, 5)
v, f, uv, n = O.mesh(20, 4.2, 3700); M = Mesh(); W = O.weights(v, 9)
def rayo(o, d):
    """primer punto de la piel desde o en dirección d (para pegar cejas y sonrisa)"""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; e1, e2 = b-a, c-a; h = np.cross(d, e2); k = np.einsum('ij,ij->i', e1, h); k = np.where(np.abs(k) < 1e-9, 1e-9, k); q = o-a; u = np.einsum('ij,ij->i', q, h)/k; r = np.cross(q, e1); w = (r @ d)/k; t = np.einsum('ij,ij->i', e2, r)/k; ok = (u >= 0) & (w >= 0) & (u+w <= 1) & (t > 0); i = np.where(ok)[0][t[ok].argmin()]; return o+d*t[i], nrm(np.cross(e1[i], e2[i]))*(1 if np.cross(e1[i], e2[i]) @ d < 0 else -1)
CB = {s: rayo(P(120*s, 257, 768), V(-1.*s, 0, 0))[0] for s in (1, -1)}                    # comisuras de la boca
for i, p in enumerate(v):                                                  # dedos nítidos: tres se cierran y el índice queda señalando
    for s in (1, -1):
        d_, h_ = 'arm_%s_dedos' % nm[s], 'arm_%s_hand' % nm[s]
        if W[i].get(d_, 0) > .3 and p[0]*s > 206: z_ = -(p[2]-(690-666)); k = np.clip((p[0]*s-206)/10, 0, 1)*(1 if z_ < 10.5 else 0); W[i] = {d_: k+1e-6, h_: 1-k}
for i, p in enumerate(v):
    for s in (1, -1):
        g = np.exp(-(np.linalg.norm(p-CB[s])/19)**2)*W[i].get('head', 0)
        if g > .03: W[i] = {**W[i], 'head': W[i]['head']-g, 'boca_'+nm[s]: g}
im = {}; F_, mF = cutout(img, (10, 100, 535, 665), 11); L_, mL = cutout(img, (430, 100, 880, 665), 11); K_, mK = cutout(img, (815, 100, 1330, 665), 11)
Yi, Xi = np.mgrid[0:img.shape[0], 0:img.shape[1]]                      # tapa los ojos pintados
for A_, cs in ((F_, ((235, 213), (309, 213))), (L_, ((752, 212),))):
    for cx, cy in cs: q = np.clip((1.3-np.hypot(Xi-cx, (Yi-cy)*1.05)/13)/.3, 0, 1)[..., None]; A_[:] = A_*(1-q)+V(66, 54, 48)*q
face = lambda P_, N_: 1 + 7*np.clip((P_[..., 1]-345)/25, 0, 1)*np.clip((-N_[..., 2]-.12)/.3, 0, 1)
tex, mk = bake(640, v, f, uv, n, [(F_, lambda p: (273-p[..., 0], 640-p[..., 1]), (0, 0, -1), face), (K_, lambda p: (1074+p[..., 0], 640-p[..., 1]), (0, 0, 1), 1.), (L_, lambda p: (690-p[..., 2], 640-p[..., 1]), (2, 0, 0), lambda p, N_: .9*(1-(np.abs(p[..., 0]) > 88)*(np.abs(640-p[..., 1]-340) < 55))), (F_, lambda p: (273-p[..., 0], 640-p[..., 1]+14*np.clip((p[..., 1]-40)/40, .1, 1)), (0, 1, 0), .6), (K_, lambda p: (1074+p[..., 0], 654-p[..., 1]), (0, 1, 0), .6), (F_, lambda p: (273-p[..., 0]*.96, 626-p[..., 1]), (0, -1, 0), .5)], 2.4)
atlas = np.zeros((AT, AT, 3)) + 90; atlas[:640, :640] = tex; M.add(v, uv*640/AT, f, W, n=n)
def R(x0, y0, x1, y1, m=1.5): return ((x0+m)/AT, (y0+m)/AT, (x1-m)/AT, (y1-m)/AT)
rng = np.random.default_rng(2); CJ = {s: rayo(P(39*s, 190, 960), V(0, 0, 1.)) for s in (1, -1)}
# --- esqueleto ---
rig = Rig(); B = rig.bone; B('root', (0, 0, 0)); B('hips', P(0, 505, 668), 'root'); B('chest', P(0, 410, 670), 'hips'); B('neck', P(0, 305, 672), 'chest'); B('head', P(0, 262, 684), 'neck'); B('jaw', P(0, 262, 742), 'head'); B('hat', P(0, 176, 676), 'head'); B('tongue', P(0, 268, 765), 'jaw')
for s in (1, -1):
    k = nm[s]; B('ear_'+k, P(74*s, 186, 668), 'head'); B('lid_'+k, P(37*s, 212, 750), 'head'); B('brow_'+k, CJ[s][0], 'head'); B('boca_'+k, CB[s], 'head')
    B('arm_'+k, P(74*s, 326, 664), 'chest'); B('arm_'+k+'_2', P(120*s, 334, 664), 'arm_'+k); B('arm_'+k+'_hand', P(184*s, 345, 664), 'arm_'+k+'_2'); B('arm_'+k+'_dedos', P(209*s, 347, 666), 'arm_'+k+'_hand')
    B('leg_'+k, P(60*s, 530, 670), 'hips'); B('leg_'+k+'_2', P(66*s, 578, 664), 'leg_'+k); B('leg_'+k+'_foot', P(70*s, 618, 670), 'leg_'+k+'_2')
TP = np.array([P(0, y, z) for z, y in ((598, 545), (560, 578), (515, 602), (465, 616), (410, 620), (355, 612), (305, 594))]); pr = 'hips'
for i in range(6): pr = B('tail' if i == 0 else 'tail_%d' % (i+1), TP[i], pr)
# --- cola ---
t = np.linspace(0, 6, 19); C = cr(np.arange(7), TP, t); vv, uu, ff = tube(C, [(17-2.1*x) for x in t], 8, R(640, 0, 704, 512)); tn = ['tail']+['tail_%d' % i for i in range(2, 7)]; ww = []
for i in range(21):
    x = t[min(max(i-1, 0), 18)]; j = min(int(x), 5); a = np.clip((x-j-.5)*1.0, -.5, .5); w = {tn[j]: 1-abs(a)}; o = j+(1 if a > 0 else -1); w[tn[o] if 0 <= o < 6 else ('hips' if o < 0 else tn[5])] = w.get(tn[o] if 0 <= o < 6 else tn[5], 0)+abs(a); ww += [w]*9
M.add(vv, uu, ff, ww); y, x = np.mgrid[0:512, 0:64]; c = V(214, 150, 142) + gaussian_filter(rng.normal(size=(512, 64)), 2)[..., None]*60; c *= (1-.13*(np.sin(y/512*2*pi*34) > .75))[..., None]; c *= (.72+.28*np.clip(y/70, 0, 1))[..., None]; c *= (1-.12*np.cos(x/64*2*pi-pi/2))[..., None]; atlas[:512, 640:704] = c
# --- chaleco (prenda con borde) ---
rw = [(286, 60, 670, 52), (300, 76, 669, 64), (330, 86, 668, 73), (370, 93, 670, 85), (410, 98, 672, 92), (445, 103, 673, 97), (492, 108, 673, 101)]; NT = 28
def vy(th, y):
    fx = abs(((th-pi+pi) % (2*pi))-pi); bot = float(cr([0, .25, .55, 1.1, 1.6, 2.3, pi-.12, pi], [460, 472, 490, 474, 466, 462, 458, 452], fx if True else 0)) ; return min(y, bot) if y < 480 else bot
def vp(th, y, o=0.):
    b = np.array(rw, float); w, z, r_ = [np.interp(y, b[:, 0], b[:, i]) for i in (1, 2, 3)]; return P((w+o)*np.sin(th), y, z + (r_+o)*np.cos(th))          # th=0 frente
ths = np.linspace(0, 2*pi, NT+1); G = np.array([[vp(a, vy(a, y), 2) for a in ths] for y in [r_[0] for r_ in rw]]+[[vp(a, vy(a, 492)-1, -5) for a in ths]]); vv, _, ff = grid(G); ff = orient(vv, ff, np.array([P(0, y, 670) for y in (300, 370, 450)])); uu = np.array([(j/NT, i/(len(G)-1)) for i in range(len(G)) for j in range(NT+1)]); un = R(640, 512, 1024, 768, 2); uu2 = np.stack([un[0]+(un[2]-un[0])*uu[:, 0], un[1]+(un[3]-un[1])*uu[:, 1]], 1); vn = normals(vv, ff)
HM_ = np.array([vy(a, 492) for a in np.linspace(0, 2*pi, 129)])
def rem(p, hem): y = 640-p[..., 1]; h = np.interp(np.arctan2(p[..., 0], -(p[..., 2]-20)) % (2*pi), np.linspace(0, 2*pi, 129), HM_); return np.where(y > 350, 350+(y-350)*(hem-3-350)/(h-350), y)
bk, m2 = bake(384, vv, ff, np.stack([uu[:, 0], uu[:, 1]*256/384], 1), vn, [(F_, lambda p: (273-p[..., 0]*.93, rem(p, np.interp(np.abs(p[..., 0]), [0, 12, 43, 75, 106], [452, 458, 484, 468, 456]))), (0, 0, -1), 1.6), (K_, lambda p: (1074+p[..., 0]*.93, rem(p, np.interp(np.abs(p[..., 0]), [0, 10, 14, 106], [430, 440, 454, 454]))), (0, 0, 1), 1.6), (L_, lambda p: (690-p[..., 2], rem(p, np.interp(690-p[..., 2], [580, 655, 662, 669, 770], [438, 450, 436, 452, 468]))), (2, 0, 0), lambda p, N_: .8*np.clip((330-p[..., 1]*0-np.abs(640-p[..., 1]-345)*0)/330, 0, 1)*(np.hypot(690-p[..., 2]-664, 640-p[..., 1]-345) > 52)+.001)], 2.2)
atlas[512:768, 640:1024] = bk[:256]; q = atlas[512:768, 640:1024]
ww = [{'chest': 1.} if y < 400 else {'chest': 1-min(1, (y-400)/80), 'hips': min(1, (y-400)/80)} for y in [r_[0] for r_ in rw]+[492] for _ in ths]; M.add(vv, uu2, ff, ww)
# --- orejas ---
for s in (1, -1):
    c = P(92*s, 152, 664); Rr = ry(np.radians(-24*s)) @ rz(np.radians(-14*s)); prof = [(0, 7), (16, 5), (28, -1), (32, -6), (30, -1), (16, 11), (0, 13)]; Gp = np.array([[c + Rr @ V(r*np.sin(a), r*1.02*np.cos(a), z) for a in np.linspace(0, 2*pi, 15)] for r, z in prof]); vv, uu, ff = grid(Gp); ff = ff if np.cross(vv[ff[30][1]]-vv[ff[30][0]], vv[ff[30][2]]-vv[ff[30][0]])[2] < 0 else ff[:, ::-1]
    uu = np.array([(.5+.5*min(r, 31.5)/32*np.sin(a)*.96, .5-.5*min(r, 31.5)/32*np.cos(a)*.96) for r, _ in prof for a in np.linspace(0, 2*pi, 15)]); base = [R(704, 0, 768, 64), R(704, 64, 768, 128)]; uu = np.array([(base[int(i//15 >= 4)][0]+(base[0][2]-base[0][0])*u[0], base[int(i//15 >= 4)][1]+(base[0][3]-base[0][1])*u[1]) for i, u in enumerate(uu)]); M.add(vv, uu, ff, 'ear_'+nm[s])
atlas[0:64, 704:768] = cv2.resize(F_[139:197, 324:381], (64, 64)); atlas[64:128, 704:768] = cv2.resize(K_[139:197, 1126:1178], (64, 64)); atlas[0:64, 704:768] = atlas[0:64, 704:768]*1.35+8; atlas[64:128, 704:768] *= 1.15; atlas[640:704, 0:200] = cv2.resize(L_[258:290, 726:826], (200, 64))
e = np.mgrid[0:64, 0:64]; 
# --- ojos y párpados ---
r = np.hypot(e[0]-31.5, e[1]-31.5)/32; ey = np.zeros((64, 64, 3))+V(238, 232, 222); ey = np.where((r < .74)[..., None], V(128, 74, 26), ey); ey = np.where((r < .5)[..., None], V(10, 8, 8), ey); hl = np.exp(-(((e[1]-23)/6)**2+((e[0]-20)/6)**2)**2)[..., None]; atlas[128:192, 704:768] = ey*(1-hl)+255*hl; atlas[192:224, 704:768] = (V(92, 78, 70)*(1+gaussian_filter(rng.normal(size=(32, 64)), (3, .8))*.5)[..., None])*np.where(np.mgrid[0:32, 0:64][0] > 25, .35, 1)[..., None]; atlas[224:256, 704:768] = V(120, 40, 44); atlas[256:288, 704:768] = V(236, 230, 214); atlas[288:320, 704:768] = V(214, 122, 122)
for s in (1, -1):
    c = P(38*s, 213, 749); r0 = 17.; Zc = nrm(V(.42*s, .1, -.9)); Xc = nrm(np.cross((0, 1, 0), Zc)); Yc = np.cross(Zc, Xc); G = []; U = []
    for a in np.linspace(0, 1, 6)*pi*.55:
        for b in np.linspace(0, 2*pi, 13): G.append(c+r0*(Zc*np.cos(a)+np.sin(a)*(Xc*np.cos(b)+Yc*np.sin(b)))); k = min(a/(pi/2), 1); U.append(((736-np.cos(b)*k*31)/AT, (160-np.sin(b)*k*31)/AT))
    G = np.array(G); _, _, ff = grid(G.reshape(6, 13, 3)); M.add(G, U, orient(G, ff, c[None]), 'head', n=nrm(G-c)); pole = nrm(V(.2*s, .5, .85)); Xc = nrm(np.cross((0, 1, 0), pole)); Yc = np.cross(pole, Xc); G = np.array([[c+(r0+1.2)*(pole*np.cos(a)+np.sin(a)*(Xc*np.cos(b)+Yc*np.sin(b))) for b in np.linspace(0, 2*pi, 13)] for a in np.linspace(.03, 1, 6)*pi*.53]); vv, uu, ff = grid(G, R(706, 196, 766, 220)); M.add(vv, uu, orient(vv, ff, c[None]), 'lid_'+nm[s])
# --- cejas, colmillos y sonrisa torcida ---
atlas[770:834, 706:770] = V(64, 52, 46)*(1+gaussian_filter(rng.normal(size=(64, 64)), (6, 1))*2.2)[..., None]; yy, xx = np.mgrid[0:64, 0:192]; dn = np.abs(((xx/192*9) % 1)-.5)*2; bo = np.abs(yy-32)/32; gr = np.where((dn < .86)[..., None], V(240, 232, 208), V(120, 92, 70)); gr = np.where((np.abs(yy-34-2*np.sin(xx/9)) < 2.2)[..., None], V(110, 60, 52), gr); gr = np.where((bo > .74)[..., None], V(74, 34, 36), gr); atlas[840:904, 706:898] = gr
for s in (1, -1):
    p, nn = CJ[s]
    for L, Wd, an_, up in ((44, 6.5, -10, 0), (36, 5.5, 8, 3), (34, 5, -26, -2)):
        g = nrm(V(s*np.cos(np.radians(an_)), -np.sin(np.radians(an_)), 0)); g = nrm(g-nn*(g @ nn)+nn*-.04); vv, _, ff = leaf(L, Wd, 4, bend=.14, cup=.35, tip=.5, base=.8, uv0=R(708, 772, 768, 832)); uu = leaf(L, Wd, 4, uv0=R(708, 772, 768, 832))[1]; sx = np.cross(nn, g); M.add(p-g*19+V(0, up, 0)+nn*7.5+vv @ np.array([sx, nn, g]), uu, ff, 'brow_'+nm[s])
    q = P(13*s, 267, 806); vv, uu, ff = tube([q+V(0, 3, 0), q+V(.6*s, -5, -1), q+V(1.2*s, -11, 1)], [3.4, 2.6, .5], 6, R(712, 262, 760, 282)); M.add(vv, uu, ff, 'head')
s = 1; G = []                                                                 # dientes de la sonrisa torcida: solo salen con el hueso mueca
for k in np.linspace(0, 1, 9):
    z = 818-62*k; y = 264-3*k-17*k**2; hh = 6.2*np.sin(pi*np.clip(.16+.80*k, 0, 1))**.7+.6; row = []
    for q in (1, .33, -.33, -1): p, nn = rayo(P(150, y-q*hh, z), V(-1., 0, 0)); row.append(p+nn*(2.6 if abs(q) < .9 else .8))
    G.append(row)
G = np.array(G).transpose(1, 0, 2); vv, uu, ff = grid(G, R(708, 842, 896, 902)); vn = np.cross(vv[ff[:, 1]]-vv[ff[:, 0]], vv[ff[:, 2]]-vv[ff[:, 0]])[:, 0].mean(); M.add(vv, uu, ff if vn > 0 else ff[:, ::-1], 'mueca'); B('mueca', G.mean((0, 1))-V(12, 0, 0), 'head')
# --- mandíbula y boca ---
vv, uu, ff = tube([P(0, 272, 738), P(0, 279, 775), P(0, 272, 812), P(0, 268, 826)], [(34, 13), (27, 12), (16, 8), (7, 4)], 10, (0, 0, 1, 1)); q = np.stack([(690-vv[:, 2]), 640-vv[:, 1]], 1); uu = np.array([(736/AT, 240/AT) if nn[1] > .35 else ((8+(p[0]-730)*1.8)/AT, (648+(np.clip(p[1], 266, 285)-262)*2)/AT) for p, nn in zip(q, normals(vv, ff))]); M.add(vv, uu, ff, 'jaw')
vv, uu, ff = ball(P(0, 268, 778), (22, 7, 38), 10, 5, R(708, 228, 764, 252)); M.add(vv, uu, ff, 'head'); vv, uu, ff = ball(P(0, 268, 786), (11, 4, 24), 8, 4, R(708, 292, 764, 316)); M.add(vv, uu, ff, 'tongue')
# --- sombrero de junco ---
HC = P(0, 176, 676); tl = rx(np.radians(9)); HK = 28; an = np.linspace(0, 2*pi, HK+1); hp = lambda r, y, a: HC + tl @ V(r*np.sin(a), y, r*1.04*np.cos(a))
def crown(r, y, a): return hp(r*(1-.10*max(0, -np.cos(a))**2*np.clip((y-30)/40, 0, 1)), y - 12*np.exp(-(r*np.sin(a)/18)**2)*np.clip((y-60)/16, 0, 1)*(1 if r < 45 else .3), a)
G = np.array([[crown(r, y, a) for a in an] for r, y in ((80, 2), (76, 26), (71, 54), (62, 74), (40, 82), (0, 80))]); vv, uu, ff = grid(G, R(768, 0, 1024, 128)); ff = orient(vv, ff, np.array([HC, HC+V(0, 50, 0)])); M.add(vv, uu, ff, 'hat')
brim = lambda r, a, d=0: hp(r, 2 + 15*((r-80)/50)**2*abs(np.sin(a))**1.5*.9 - 9*((r-80)/50)*abs(np.cos(a)) + 2.5*np.sin(3*a+1)*((r-80)/50) - d, a)
sg = lambda v, f, s: f if np.median(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])[:, 1])*s > 0 else f[:, ::-1]
G = np.array([[brim(r, a) for a in an] for r in (80, 97, 114, 129)]); vv, uu, ff = grid(G, R(768, 128, 1024, 224)); M.add(vv, uu, sg(vv, ff, 1), 'hat'); G = np.array([[brim(r, a, d) for a in an] for r, d in ((129, 0), (130, 2), (129, 4), (79, 4))]); vv, uu, ff = grid(G, R(768, 130, 1024, 222)); M.add(vv, uu, sg(vv, ff, -1), 'hat')
y, x = np.mgrid[0:256, 0:256]; st = V(216, 184, 126)*(1 + .15*np.sin(x*pi/3)*np.sin(y*pi/3) + .10*np.sin(x*pi/6+y*pi/6) + gaussian_filter(rng.normal(size=(256, 256)), 1.2)*.25 + gaussian_filter(rng.normal(size=(256, 256)), 14)*1.2)[..., None]; st[96:128] = st[96:128]; st[0:26] = V(92, 56, 34)*(1+gaussian_filter(rng.normal(size=(26, 256)), 1.5)*.3)[..., None]; st[24:27] *= .7; st[128:134] *= .7; st[216:224] *= .75; atlas[0:256, 768:1024] = st[::1]
# --- gafas de aviador ---
atlas[320:384, 704:768] = V(150, 108, 58)*(1+.22*np.sin(np.mgrid[0:64, 0:64][0]/64*2*pi))[..., None]; g = np.hypot(e[0]-31.5, e[1]-31.5)/32; gl = V(74, 84, 78)*(1.0+.5*np.clip((e[1]+e[0]-64)/-64, -.4, 1))[..., None]; gl = gl+(np.exp(-(((e[0]+e[1]-44)/5)**2))*90)[..., None]; atlas[384:448, 704:768] = np.where((g < .8)[..., None], gl, V(120, 84, 44)); atlas[448:512, 704:768] = V(84, 52, 32)
for s in (1, -1):
    c = HC + tl @ V(33*s, 30, -83); d = nrm(tl @ V(.32*s, .16, -1)); vv, uu, ff = tube([c-d*4, c+d*9, c+d*15], [28, 29, 25], 14, R(706, 322, 766, 382), cap=False); M.add(vv, uu, ff, 'hat'); xs = nrm(np.cross((0, 1, 0), d)); ys = np.cross(d, xs); vv = np.array([c+d*12.5]+[c+d*12.5+26*(xs*np.cos(a)+ys*np.sin(a)) for a in np.linspace(0, 2*pi, 15)]); ff = np.array([(0, i, i+1) for i in range(1, 15)]); ff = ff if np.cross(vv[1]-vv[0], vv[2]-vv[0]) @ d > 0 else ff[:, ::-1]; uu = [(736/AT, 416/AT)]+[((736+30*np.cos(a))/AT, (416-30*np.sin(a))/AT) for a in np.linspace(0, 2*pi, 15)]; M.add(vv, uu, ff, 'hat')
G = np.array([[crown(80-y*.08, y, a)+ (tl @ V(np.sin(a), 0, np.cos(a)))*2.5 for a in an] for y in (23, 38)]); vv, uu, ff = grid(G, R(706, 450, 766, 510)); M.add(vv, uu, orient(vv, ff, HC[None]), 'hat'); vv, uu, ff = tube([HC+tl@V(-10, 30, -90), HC+tl@V(10, 30, -90)], [5, 5], 6, R(706, 322, 766, 382)); M.add(vv, uu, ff, 'hat')
# logo bordado oficial en el pecho
lg = Image.open(H+'/../../../logo_honduras_secreta_oficial.png').convert('RGBA')
M.v = list(np.array(M.v)*S)
for b in rig.pos: rig.pos[b] = rig.pos[b]*S
if __name__ == '__main__':
    import guazalo_anim as A
    im = Image.fromarray(np.clip(atlas, 0, 255).astype(np.uint8)); im.save(OUT.replace('.glb', '_atlas.png'))
    h = mp_.alto(atlas, 5., .5); h[:640, :640] *= 1.6; gr = gaussian_filter(np.random.default_rng(5).normal(size=(AT, AT)), 8); gr /= gr.std(); rg = np.full((AT, AT), .72)+.05*gr; rg[128:192, 704:768] = .05; h[128:192, 704:768] = 0; rg[320:384, 704:768] = .32; rg[384:448, 704:768] = .07; h[384:448, 704:768] = 0; rg[448:512, 704:768] = .45; rg[224:320, 704:768] = .25; rg[840:904, 706:898] = .2; rg[512:768, 640:1024] = .9; rg[0:256, 768:1024] = .85
    o_ = mp_.sombra([M], .14, 36, .6)[0][:, None]; M.c = o_+(1-o_)*V(.10, .06, .05)*.6
    MT = {'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 2}, 'metallicFactor': 0, 'roughnessFactor': 1}
    print({**glb(OUT, [('guazalo', M, 0)], [im, mp_.normal(h, 1.5), mp_.orm(rg)], rig, A.clips(rig), 86, [{'name': 'guazalo', 'doubleSided': True, 'pbrMetallicRoughness': MT, 'normalTexture': {'index': 1, 'scale': .85}}]), 'nota': 'Villano, sentado como drive: smirk (sonrisa torcida mirando atrás, ciclo), point (señala atrás y se burla, una vez), belly_laugh (carcajada golpeándose la rodilla, ciclo), scare (susto cuando lo alcanzas, una vez y vuelve a drive). De pie: villain (sonrisa torcida frotándose las manos, ciclo). look_back, throw, trip y play_dead son de una vez. throw suelta el objeto al 52 % (hueso arm_r_hand). drive va sentado: poner el origen en el asiento de chatarra (ver su nota).'})
