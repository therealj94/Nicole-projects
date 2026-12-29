"""Tiburón del capítulo 1: esculpido con la boca ABIERTA (el hueso `jaw` la cierra), encías, dientes, lengua, ojos con párpado y aletas que flexionan.
Pintado por posición: lomo gris azulado, panza blanca, branquias y encías."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from organico import *
from colmillin_anim import Q, Rq, X_, Y_, Z_
OUT = sys.argv[1]; AT, BS = 1024, 768; rng = np.random.default_rng(4)
SEC = np.array([(-1.44, .060, .020, .015), (-1.40, .125, -.045, .10), (-1.32, .190, -.115, .185), (-1.18, .275, -.215, .275), (-1.0, .350, -.305, .355), (-.78, .425, -.385, .420), (-.5, .490, -.440, .468), (-.2, .510, -.455, .475), (.1, .465, -.425, .420), (.4, .365, -.345, .315), (.7, .245, -.230, .195), (.95, .160, -.125, .105), (1.12, .120, -.060, .066), (1.24, .100, -.020, .040), (1.30, .07, .01, .012)])
prof = lambda z: [np.interp(z, zz, pp) for pp in PR]; zz = np.linspace(-1.44, 1.30, 400); PR = [cr(SEC[:, 0], SEC[:, i], zz) for i in (1, 2, 3)]
def body(P):
    """distancia aproximada al cuerpo con la boca cerrada"""
    z = P[..., 2]; t, b, w = prof(z); c, h = (t+b)/2, np.maximum((t-b)/2, .004); w = np.maximum(w, .004); X, Y = np.abs(P[..., 0])/w, np.abs(P[..., 1]-c)/h; e = 2.15; r = (X**e+Y**e+1e-12)**(1/e); d = (r-1)*np.minimum(w, h); return np.maximum(d, np.maximum(-1.44-z, z-1.30))
HG = V(0, -.075, -.70); OPEN = 40.; Rj = rx(np.radians(-OPEN))            # bisagra y apertura de reposo (la mandíbula baja)
cl = lambda P: (P-HG) @ Rj+HG                                            # abierto -> posición con la boca cerrada
ML = lambda z: -.075-.055*np.clip((-.70-z)/.6, 0, 1.2)                    # línea de la boca
smin = lambda a, b, k: (lambda h: b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k, 0, 1))
def ell(P, c, r): l = P-V(*c); k0 = np.linalg.norm(l/V(*r), axis=-1); return (k0-1)*min(r)
def field(P):
    A = body(P); PA = np.abs(P[..., 0]); sP = np.stack([PA, P[..., 1], P[..., 2]], -1)
    A = smin(A, ell(sP, (.235, .262, -1.06), (.085, .040, .14)), .05)                                    # ceja
    q = cl(P); J = body(q); up = np.maximum(A, np.where(P[..., 2] < HG[2], ML(P[..., 2])-P[..., 1], -1)); lo = np.maximum(J, np.maximum(q[..., 1]-ML(q[..., 2]), q[..., 2]-HG[2]-.03))
    f = smin(up, lo, .035)
    cu = np.maximum(A+.060, P[..., 1]-(ML(P[..., 2])+.115)); cu = np.maximum(cu, P[..., 2]-HG[2]+.02); cj = np.maximum(J+.055, np.maximum(ML(q[..., 2])-.085-q[..., 1], q[..., 2]-HG[2]))
    f = np.maximum(f, -cu); f = np.maximum(f, -cj); return np.maximum(f, -ell(P, (0, -.13, -.64), (.27, .115, .20)))
from skimage.measure import marching_cubes
vox = .0125; ax = [np.arange(-.56, .57, vox), np.arange(-.80, .62, vox), np.arange(-1.50, 1.36, vox)]; F = np.zeros([len(a) for a in ax], np.float32); Y, Z = np.meshgrid(ax[1], ax[2], indexing='ij')
for i, x in enumerate(ax[0]): F[i] = field(np.stack([np.full_like(Y, x), Y, Z], -1))
F = gaussian_filter(F, .7); v, f, _, _ = marching_cubes(F, 0); v = v*vox+V(*[a[0] for a in ax]); v, f, uv, n = blender(v, f, 3100, 1, island=.008, angle=60)
# ---------- pintura ----------
mk, at = raster(BS, uv, f, v); q = cl(at); an = np.degrees(np.arctan2(-(at[..., 1]-HG[1]), -(at[..., 2]-HG[2])))              # ángulo bajo la línea de la boca
isj = (an > OPEN*.5) & (an < 150) & (at[..., 2] < HG[2]+.05); pc = np.where(isj[..., None], q, at); d = np.where(isj, body(q), body(at)); z, y, x = pc[..., 2], pc[..., 1], pc[..., 0]; t, b, w = prof(z); cc = (t+b)/2
def ns(s, k=1., sz=(BS, BS)): g = gaussian_filter(rng.normal(size=sz), s); return g/g.std()*k
def n3(P, f0, seed=0):
    """ruido continuo en el espacio: sin costuras entre islas"""
    r = np.random.default_rng(seed); o = 0
    for _ in range(14): k = r.normal(size=3)*f0; o = o+np.sin(P @ k+r.uniform(0, 6.28))
    return o/np.sqrt(7)
lom = V(74, 96, 112); lom2 = V(108, 128, 138); pan = V(236, 236, 230); hh = (y-b)/np.maximum(t-b, .01); col = lom*(1-np.clip((.95-hh)/.55, 0, 1)[..., None])+lom2*np.clip((.95-hh)/.55, 0, 1)[..., None]; col = col*(1+.055*n3(pc, 9, 1)+.045*n3(pc, 26, 2)+.03*n3(pc, 70, 3))[..., None]
sp = np.clip((n3(pc, 34, 5)-1.55)/.4, 0, 1)*(hh > .6); col = col*(1-.16*sp[..., None])
lim = .44+.034*n3(pc, 5, 6)+.008*n3(pc, 17, 7)-.10*np.clip((z-.2)/.8, 0, 1)+.05*np.exp(-((z+1.1)/.2)**2); k = np.clip((lim-hh)/.055+.5, 0, 1); k = (k*k*(3-2*k))[..., None]; col = col*(1-k)+pan*(1+.02*n3(pc, 20, 8))[..., None]*k
for i in range(5):                                                       # branquias: raya honda con filo claro
    z0 = -.60+.075*i; yy = (y+.02)/(.19-.012*i); g = (z-z0-.035*yy**2+.02*yy)/.0085; m = np.clip(1.15-np.abs(yy), 0, .15)/.15*(np.abs(x) > .1); col = col*(1-(.78*np.exp(-g**2)*m)[..., None]); g2 = (z-z0-.035*yy**2+.02*yy-.017)/.010; col = col+(26*np.exp(-g2**2)*m)[..., None]
for zz_, yy_, a_ in ((-1.30, .055, 1), ): col = col*(1-(.8*np.exp(-(((z-zz_)/.017)**2+((y-yy_)/.010)**2)))[..., None])          # nariz
for a0, b0, L in (((-.05, .33), (.20, .22), .006), ((-.02, .27), (.17, .17), .005), ((-1.12, .19), (-1.02, .10), .005)):   # cicatrices de guerra, solo a un lado
    A_, B_ = V(*a0), V(*b0); P2 = np.stack([z, y], -1); tt = np.clip(((P2-A_) @ (B_-A_))/((B_-A_) @ (B_-A_)), 0, 1); dd = np.linalg.norm(P2-A_-tt[..., None]*(B_-A_), axis=-1); s = (np.exp(-(dd/L)**2)*(x > 0))[..., None]; col = col*(1-.7*s)+V(196, 200, 200)*.7*s
dp = np.clip((-d-.014)/.012, 0, 1)*((z < HG[2]+.22) & ((np.abs(y+.1) < .25) | ((d < -.03) & (y > -.46)))); lip = np.clip((-d-.004)/.010, 0, 1)*(np.abs(y-ML(z)) < .05)*(z < HG[2]); gum = V(222, 116, 116)*(1+.05*n3(pc, 40, 9))[..., None]; hon = np.clip((-d-.06)/.10, 0, 1)[..., None]; bo = gum*(1-hon)+V(120, 34, 42)*hon; tr = np.clip((at[..., 2]-HG[2]+.10)/.16, 0, 1)[..., None]; bo = bo*(1-tr)+V(46, 10, 16)*tr
col = col*(1-.35*lip[..., None]); col = col*(1-dp[..., None])+bo*dp[..., None]; atlas = np.zeros((AT, AT, 3))+100; atlas[:BS, :BS] = bleed(col, mk)
M = Mesh(); rig = Rig(); B = rig.bone; ce = lambda z_: V(0, (np.interp(z_, SEC[:, 0], SEC[:, 1])+np.interp(z_, SEC[:, 0], SEC[:, 2]))/2, z_)
B('root', (0, 0, 0)); B('body', ce(-.15), 'root'); B('head', ce(-.52), 'body'); B('jaw', HG, 'head'); B('tail', ce(.25), 'body'); B('tail_2', ce(.65), 'tail'); B('tail_3', ce(1.0), 'tail_2'); B('fluke', ce(1.18), 'tail_3'); B('dorsal', V(0, .62, .04), 'body')
def bw(p):
    X = np.interp(p[2], [-.72, -.30, .06, .42, .52, .78, .88, 1.10], [0, 1, 1, 2, 2, 3, 3, 4]); N_ = ['head', 'body', 'tail', 'tail_2', 'tail_3']; i = int(min(X, 3.999)); return {N_[i]: 1-(X-i), N_[i+1]: X-i}
ss = lambda x_: (lambda c: c*c*(3-2*c))(np.clip(x_, 0, 1)); W = []
for p in v:
    a = np.degrees(np.arctan2(-(p[1]-HG[1]), -(p[2]-HG[2]))); r = np.hypot(p[1]-HG[1], p[2]-HG[2]); j = float(ss((a-9)/20)*(1-ss((a-80)/50))*ss((r-.02)/.12)) if p[2] < HG[2]+.45 else 0.; w_ = bw(p); W.append({**{k_: x_*(1-j) for k_, x_ in w_.items()}, 'jaw': j})
M.add(v, uv*BS/AT, f, W, n=n); print('cuerpo', len(f), file=sys.stderr)
def R(x0, y0, x1, y1, m=3): return ((x0+m)/AT, (y0+m)/AT, (x1-m)/AT, (y1-m)/AT)
# ---------- aletas ----------
gy, gx = np.mgrid[0:128, 0:256]/V(127, 255)[:, None, None]; ray = np.sin((gy*9+gx*gx*2)*pi*2)*.5+.5                       # x: de la raíz a la punta · y: del filo de ataque al de salida
base = (lom2*.55+lom*.45)*(1+.05*ns(6, 1, (128, 256))+.035*ns(1.2, 1, (128, 256)))[..., None]*(1-.10*ray*gy)[..., None]; tp = np.clip((gx-.62-.12*gy)/.3, 0, 1)[..., None]; fi = base*(1-tp*.42); fi *= (1+.22*np.exp(-(gy/.05)**2))[..., None]*(1-.22*np.clip((gy-.85)/.15, 0, 1))[..., None]; atlas[BS:BS+128, 0:256] = fi
fb_ = V(228, 230, 226)*(1+.03*ns(5, 1, (128, 256)))[..., None]*(1-.08*ray*gy)[..., None]; tq = np.clip((gx-.74-.10*gy)/.14, 0, 1)[..., None]; fb_ = fb_*(1-tq)+lom*.72*tq; atlas[BS:BS+128, 256:512] = fb_; UA, UBj = R(0, BS, 256, BS+128), R(256, BS, 512, BS+128)
def foil(o, U, Vz, le, te, span, th, wf, under=UA, ns_=7, curl=0.):
    """o: raíz; U: hacia la punta; Vz: hacia atrás; le/te: filos según el avance 0..1"""
    N_ = nrm(np.cross(U, Vz)); G = []; Q_ = []; w_ = []; tt = 1-(1-np.linspace(0, 1, ns_))**1.35; ch = np.array([0, .06, .30, .65, 1.])
    for t_ in tt:
        a, b_ = cr([0, .33, .66, .88, 1], le, t_), cr([0, .33, .66, .88, 1], te, t_); h = th*(1-t_*.86)*np.array([0, .62, 1, .55, 0]); base_ = o+U*span*t_+N_*curl*span*t_*t_
        for sd, idx in ((1, range(5)), (-1, range(4, -1, -1))):
            for i in idx: G.append(base_+Vz*(a+(b_-a)*ch[i])+N_*h[i]*sd); u_ = UA if sd > 0 else under; Q_.append((u_[0]+(u_[2]-u_[0])*t_, u_[1]+(u_[3]-u_[1])*ch[i])); w_.append(wf(t_))
    G = np.array(G); f_ = []; k_ = 10
    for r_ in range(ns_-1):
        for i in range(k_):
            if i in (4, 9): continue
            a_, b2, c_, d_ = r_*k_+i, r_*k_+i+1, (r_+1)*k_+i+1, (r_+1)*k_+i; f_ += [(a_, b2, c_), (a_, c_, d_)]
    f_ = np.array(f_); C_ = np.cross(G[f_[:, 1]]-G[f_[:, 0]], G[f_[:, 2]]-G[f_[:, 0]]) @ N_; up = np.array([(t[0] % k_) < 5 for t in f_]); s_ = (C_*np.where(up, 1, -1)).sum(); M.add(G, Q_, f_ if s_ > 0 else f_[:, ::-1], w_)
mixw = lambda a, b_, k_: {a: 1-float(k_), b_: float(k_)}
foil(V(0, .44, 0), V(0, 1, 0), V(0, 0, 1), [-.36, -.17, .02, .15, .27], [.26, .20, .20, .25, .31], .50, .050, lambda t_: mixw('body', 'dorsal', ss((t_-.15)/.5)))
foil(V(0, .205, 0), V(0, 1, .1), V(0, 0, 1), [.66, .72, .77, .81, .85], [.84, .84, .86, .89, .92], .13, .016, lambda t_: {'tail_2': 1.}, ns_=4); foil(V(0, -.19, 0), V(0, -1, .1), V(0, 0, 1), [.68, .74, .79, .83, .86], [.84, .85, .87, .90, .92], .12, .015, lambda t_: {'tail_2': 1.}, ns_=4)
foil(V(0, .05, 0), nrm(V(0, 1, .12)), V(0, 0, 1), [1.06, 1.20, 1.34, 1.44, 1.52], [1.26, 1.36, 1.46, 1.54, 1.585], .74, .034, lambda t_: mixw('tail_3', 'fluke', ss((t_-.05)/.4)), ns_=8); foil(V(0, .02, 0), nrm(V(0, -1, .10)), V(0, 0, 1), [1.06, 1.16, 1.27, 1.35, 1.42], [1.24, 1.29, 1.37, 1.43, 1.47], .46, .030, lambda t_: mixw('tail_3', 'fluke', ss((t_-.05)/.4)), ns_=6)
for s, k in ((1, 'r'), (-1, 'l')):
    o = V(.37*s, -.24, -.18); U = nrm(V(.86*s, -.42, .10)); B('fin_'+k, o, 'body'); B('fin_'+k+'_2', o+U*.42, 'fin_'+k); foil(o-U*.04, U, nrm(V(.05*s, .10, 1)), [-.24, -.10, .08, .22, .34], [.20, .17, .24, .32, .39], .92, .040, lambda t_, k=k: {'body': .5, 'fin_'+k: .5} if t_ < .02 else mixw('fin_'+k, 'fin_'+k+'_2', ss((t_-.28)/.42)), under=UBj, ns_=8)
    o = V(.13*s, -.27, .52); U = nrm(V(.6*s, -.62, .3)); foil(o, U, V(0, 0, 1), [-.13, -.07, -.01, .04, .08], [.10, .09, .10, .11, .12], .24, .018, lambda t_: {'tail': .5, 'tail_2': .5}, under=UBj, ns_=4)
# ---------- dientes, lengua, ojos ----------
atlas[BS:BS+64, 512:640] = V(250, 246, 232)*(1-.16*np.linspace(1, 0, 64)[:, None, None]**3); UT = R(512, BS, 640, BS+64); atlas[BS+64:BS+128, 512:640] = V(228, 108, 118)*(1+.06*ns(2, 1, (64, 128)))[..., None]*(1-.30*np.exp(-((np.arange(64)-32)/4.)**2))[:, None, None]; UL = R(512, BS+64, 640, BS+128)
def borde(ins):
    """contorno de la boca (cerrada) metido `ins` hacia adentro"""
    L = []
    for z_ in np.linspace(HG[2]-.03, -1.42, 400):
        t_, b_, w_ = prof(z_); c_, h_ = (t_+b_)/2, (t_-b_)/2; k_ = 1-(abs(ML(z_)-c_)/h_)**2.15 if h_ > 0 else -1
        if k_ > 0 and ML(z_) > b_: L.append((w_*k_**(1/2.15), ML(z_), z_))
    L = np.array(L); L = np.concatenate([L, (L*V(-1, 1, 1))[::-1]]); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; return (lambda u: np.array([np.interp(u*s_[-1], s_, L[:, i]) for i in range(3)])), s_[-1]
ctr = V(0, 0, -.86)
for jaw, N_, hT, ins in ((0, 23, .105, .034), (1, 20, .082, .040)):
    fn, LT = borde(0)
    for i in range(N_):
        u = (i+.5+.0*jaw)/N_; p = fn(u); a, c_ = fn(min(u+.004, 1)), fn(max(u-.004, 0)); tg = nrm(a-c_); inn = nrm(V(*(ctr-p))*V(1, 0, 1)); inn = nrm(inn-tg*(inn @ tg)); edge = min(1, .5+1.9*min(u, 1-u)*2); h_ = hT*edge*rng.uniform(.86, 1.12); wd = LT/N_*.47; dn = V(0, 1 if jaw else -1, 0); p = p+inn*ins-dn*.016
        tip = p+dn*h_+inn*h_*.24+tg*rng.uniform(-.006, .006); vv = np.array([p-tg*wd-inn*.002, p-inn*.014, p+tg*wd-inn*.002, p+inn*.013, p+dn*h_*.55-tg*wd*.62+inn*h_*.08, p+dn*h_*.55+tg*wd*.62+inn*h_*.08, tip]); ff = np.array([(0, 1, 4), (1, 5, 4), (1, 2, 5), (4, 5, 6), (2, 3, 5), (3, 0, 4), (3, 4, 6), (3, 6, 5)]); uu = [(UT[0]+(UT[2]-UT[0])*a_, UT[1]+(UT[3]-UT[1])*b_) for a_, b_ in ((0, 0), (.5, 0), (1, 0), (.5, 0), (.2, .55), (.8, .55), (.5, 1))]
        if jaw: vv = (vv-HG) @ Rj.T+HG
        M.add(vv, uu, orient(vv, ff, vv.mean(0)[None]), 'jaw' if jaw else 'head')
C_ = [(np.array(c)-HG) @ Rj.T+HG for c in ((0, -.20, -.70), (0, -.17, -.86), (0, -.165, -1.02), (0, -.185, -1.13))]; vv, uu, ff = tube(C_, [(.12, .030), (.135, .036), (.115, .032), (.055, .018)], 8, UL); M.add(vv, uu, ff, 'jaw')
e = np.mgrid[0:128, 0:128]; rr = np.hypot(e[0]-63.5, e[1]-63.5)/64; aa = np.arctan2(e[0]-63.5, e[1]-63.5); eye = np.zeros((128, 128, 3))+V(248, 246, 238); fib = gaussian_filter(rng.normal(size=384), 1.1)[((aa+pi)/(2*pi)*383).astype(int)]; eye = np.where((rr < .56)[..., None], V(226, 172, 52)+(fib*46)[..., None], eye); eye = np.where(((rr > .50) & (rr < .58))[..., None], V(60, 44, 24), eye); eye = np.where((rr < .24)[..., None], V(10, 10, 12), eye)
hl = np.exp(-(((e[1]-48)/9)**2+((e[0]-46)/9)**2)**2)[..., None]; eye = eye*(1-hl)+255*hl; atlas[BS+128:BS+256, 0:128] = eye; atlas[BS+128:BS+192, 128:192] = lom*.80; ELID = R(128, BS+128, 192, BS+192)
for s, k in ((1, 'r'), (-1, 'l')):
    z_ = -1.075; y_ = .150; t_, b_, w_ = prof(z_); xs = w_*(1-(abs(y_-(t_+b_)/2)/((t_-b_)/2))**2.15)**(1/2.15); c = V((xs-.022)*s, y_, z_); B('eye_'+k, c, 'head'); B('lid_'+k, c, 'head'); r0 = .076; d = nrm(V(.90*s, .05, -.42)); Xc = nrm(np.cross((0, 1, 0), d)); Yc = np.cross(d, Xc); G = []; U_ = []
    for a in np.linspace(0, 1, 7)*pi*.60:
        for b2 in np.linspace(0, 2*pi, 13): G.append(c+r0*(d*np.cos(a)+np.sin(a)*(Xc*np.cos(b2)+Yc*np.sin(b2)))); q_ = min(a/(pi/2), .98); U_.append((64/AT-np.cos(b2)*q_*62/AT, (BS+192)/AT-np.sin(b2)*q_*62/AT))
    G = np.array(G); _, _, ff = grid(G.reshape(7, 13, 3)); M.add(G, U_, orient(G, ff, c[None]), 'eye_'+k, n=nrm(G-c))
    pole = nrm(V(.45*s, .95, .1)); Xc = nrm(np.cross((0, 0, 1), pole)); Yc = np.cross(pole, Xc); G = np.array([[c+(r0+.006)*(pole*np.cos(a)+np.sin(a)*(Xc*np.cos(b2)+Yc*np.sin(b2))) for b2 in np.linspace(0, 2*pi, 13)] for a in np.linspace(.02, 1, 5)*pi*.44]); vv, uu, ff = grid(G, ELID); M.add(vv, uu, orient(vv, ff, c[None]), 'lid_'+k)
# ---------- animaciones ----------
mir = lambda q_, s: q_ if s > 0 else V(q_[0], -q_[1], -q_[2], q_[3])
def pose(p, sw=1., n_=1, jaw=.12, bend=0., roll=0., pit=0., yaw=0., hx=0., hy=0., fin=0., finp=0., flex=0., lid=0., ey=(0, 0), tr=(0, 0, 0)):
    """jaw: 0 cerrada, 1 abierta (1.15 = desencajada) · bend: + arquea el lomo (cabeza y cola arriba)"""
    P = {'body': (Q(Rq(Y_, yaw+3*sw*sn(p, .25, n_)), Rq(X_, pit), Rq(Z_, roll+2.5*sw*sn(p, .1, n_))), V(*tr)), 'head': Q(Rq(Y_, hy+5*sw*sn(p, .42, n_)), Rq(X_, hx+bend*.45)), 'jaw': Rq(X_, OPEN*(1-jaw)), 'tail': Q(Rq(Y_, 8*sw*sn(p, 0, n_)), Rq(X_, -bend*.30)), 'tail_2': Q(Rq(Y_, 13*sw*sn(p, -.13, n_)), Rq(X_, -bend*.40)), 'tail_3': Q(Rq(Y_, 17*sw*sn(p, -.26, n_)), Rq(X_, -bend*.45)), 'fluke': Q(Rq(Y_, 20*sw*sn(p, -.40, n_)), Rq(X_, -bend*.2)), 'dorsal': Rq(Z_, 5*sw*sn(p, -.1, n_)+roll*.12)}
    for s, k in ((1, 'r'), (-1, 'l')): P['fin_'+k] = mir(Q(Rq(Z_, fin+3*sn(p, .3, n_)), Rq(X_, finp)), s); P['fin_'+k+'_2'] = mir(Rq(Z_, flex+4*sn(p, .15, n_)), s); P['lid_'+k] = mir(Rq(Z_, -62*lid), s); P['eye_'+k] = Q(Rq(Y_, ey[0]), Rq(X_, ey[1]))
    return P
def jump(p):
    """sale con la boca cerrada, la abre de golpe, gira sobre sí, mordisco al aire, y se da cuenta de que falló: manotea y entra de cabeza"""
    j = kf(p, (0, .10), (.06, 0), (.20, 1.0), (.27, 1.16), (.56, 1.06), (.63, 1.14), (.70, 0), (.75, .16), (.80, .02), (.90, .45), (1, .10)); sh = np.exp(-((p-.42)/.13)**2)
    b = kf(p, (0, -8), (.10, -12), (.26, 26), (.50, 16), (.66, -4), (.72, -20), (.86, -26), (1, -8)); ro = kf(p, (0, 0), (.12, 10), (.34, -34), (.54, -42), (.70, -8), (.80, 6), (1, 0)); fl = np.clip((p-.72)/.05, 0, 1)*np.clip((1-p)/.10, 0, 1)
    fi_ = kf(p, (0, -20), (.10, -34), (.26, 34), (.55, 22), (.68, -14), (.74, 10), (1, -20))+36*np.sin(2*pi*p*9)*fl; fx = kf(p, (0, 6), (.10, 18), (.22, -22), (.34, 12), (.55, 8), (.68, 16), (1, 6))-26*np.sin(2*pi*(p*9-.18))*fl
    hx = kf(p, (0, 0), (.08, -8), (.26, 20), (.56, 12), (.66, 18), (.70, -14), (.78, -4), (1, 0))+2.2*np.sin(2*pi*p*13)*sh; hy = 6*np.sin(2*pi*p*5)*sh+kf(p, (0, 0), (.70, 0), (.80, 16), (.90, 10), (1, 0))
    li = kf(p, (0, .30), (.18, -.25), (.56, -.25), (.66, .55), (.70, 1), (.75, -.4), (.93, -.4), (1, .30)); ex = kf(p, (0, 0), (.30, 0), (.40, 12), (.58, 12), (.70, 0), (.78, -16), (.92, -14), (1, 0))
    return pose(p, 1.25, 2, j, b, ro, 0, 0, hx, hy, fi_, -8*np.sin(pi*p), fx, li, (ex, kf(p, (0, 0), (.5, -6), (.72, 0), (.84, -16), (1, 0))))
C = [Clip('swim', 1.6, lambda p: pose(p, 1, 1, .10+.03*sn(p, .2), fin=4*sn(p, .5), flex=5*sn(p, .3), lid=.12)), Clip('jump', 1.75, jump, 40)]
im = Image.fromarray(np.clip(atlas, 0, 255).astype(np.uint8)); im.save(OUT.replace('.glb', '_atlas.png'))
print({**glb(OUT, [('tiburon', M, 0)], [im], rig, C, 90, [{'name': 'tiburon', 'doubleSided': False, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': .5}}]), 'nota': 'La boca de reposo es ABIERTA: siempre debe correr swim o jump. jump dura 1.75 s y trae giro, boca abierta y mordisco; el arco y el cabeceo los pone el motor.'})
