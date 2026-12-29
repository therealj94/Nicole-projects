"""Gente adulta con ropa diaria: gente_a (mujer garífuna), gente_b (muchacho con sombrero de palma) y pescador (señor de gorra en su cayuco).
Cuerpo por formas suaves medidas en ref/gente.webp y pintado con las vistas de frente y de espalda."""
import sys, os
from organico import *
from colmillin_anim import Q, Rq, inv, X_, Y_, Z_
H = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; NOM = os.path.basename(OUT).split('.')[0]; ID = NOM.replace('_2', ''); VAR = NOM.endswith('_2'); AT, BS = 1024, 768
CF, CB, S = {'gente_a': (140, 351, .00325), 'gente_b': (569, 776, .00335), 'pescador': (991, 1204, .00335)}[ID]
q = lambda x, y, z=0.: V(x, 668-y, z)*S; r = S; nm = {1: 'r', -1: 'l'}; O = Org(); rig = Rig(); B = rig.bone; F_ = V(0, 0, 1)
WO = ID == 'gente_a'; OL = ID == 'pescador'
hipy, kny, ank = (430, 545, 645) if WO else (440, 545, 648)
sh = {'gente_a': (52, 302), 'gente_b': (56, 296), 'pescador': (58, 296)}[ID]; el = {'gente_a': (68, 378), 'gente_b': (71, 372), 'pescador': (74, 380)}[ID]; wr = {'gente_a': (82, 430), 'gente_b': (79, 430), 'pescador': (79, 435)}[ID]; ha = {'gente_a': (85, 462), 'gente_b': (80, 458), 'pescador': (82, 462)}[ID]
B('root', (0, 0, 0)); B('hips', q(0, hipy), 'root'); B('chest', q(0, 385), 'hips'); B('neck', q(0, 272), 'chest'); B('head', q(0, 250), 'neck')
flat = (F_, .62)
TW = 41 if WO else 45; O.cap('chest', q(0, 318), q(0, 392), TW*r, (TW+4)*r, .03, flat).cap('hips', q(0, 392), q(0, 418), 50*r, 53*r, .03, flat)
O.cap('neck', q(0, 290, 2), q(0, 250, -2), 19*r, 15*r, .02)
for s in (1, -1):
    k = nm[s]; B('arm_'+k, q(sh[0]*s, sh[1]), 'chest'); B('arm_'+k+'_2', q(el[0]*s, el[1]), 'arm_'+k); B('hand_'+k, q(wr[0]*s, wr[1]), 'arm_'+k+'_2')
    O.cap('chest', q(18*s, 292), q((sh[0]-8)*s, sh[1]+2), 21*r, 21*r, .03, (F_, .85)); O.cap('arm_'+k, q((sh[0]+1)*s, sh[1]+2), q((el[0]+4)*s, el[1]), 18*r, 13*r, .005); O.cap('arm_'+k+'_2', q((el[0]+4)*s, el[1]), q(wr[0]*s, wr[1]), 13*r, 9*r, .01); O.cap('hand_'+k, q(wr[0]*s, wr[1]), q((wr[0]+1)*s, wr[1]+8), 9*r, 9*r, .006)
    lx = 36 if WO else 29; fx = 38 if WO else 41; B('leg_'+k, q(lx*s*.9, hipy+12), 'hips'); B('leg_'+k+'_2', q((lx+3)*s, kny), 'leg_'+k); B('foot_'+k, q(fx*s*.93, ank), 'leg_'+k+'_2')
    a, b, c, d = {'gente_a': (24, 17, 15, 9), 'gente_b': (31, 27, 18, 11), 'pescador': (32, 26, 26, 22)}[ID]
    O.cap('leg_'+k, q(lx*s*.95, hipy+14), q((lx+3)*s, kny-(20 if ID == 'gente_b' else 0)), a*r, b*r, .015); O.cap('leg_'+k+'_2', q((lx+3)*s, kny-10, 3), q(fx*s*.93, ank-6, 4), c*r, d*r, .006); O.cap('foot_'+k, q(fx*s*.97, 655, 8), q((fx+5)*s, 659, -26), 11*r, 11*r, .012, ((0, 1, 0), .8))
if WO: O.ell('chest', q(0, 340, -16), (40*r, 24*r, 24*r), None, .03)
O.ell('head', q(0, 224, -2), ((31 if OL else 29)*r, 36*r, 34*r), None, .01).ell('head', q(0, 230, -34), (6*r, 8*r, 8*r), None, .01)
if WO: O.ell('head', q(0, 202, 3), (37*r, 33*r, 40*r), rx(-.25), .006)
elif OL: O.ell('head', q(0, 188, 0), (36*r, 20*r, 40*r), rx(.08), .006).cap('head', q(-16, 197, -30), q(16, 197, -30), 14*r, 14*r, .01, ((0, 1, 0), .35))
else: O.cap('head', q(0, 186, 2), q(0, 178, 2), 30*r, 23*r, .008)
v, f, uv, n = O.mesh(.016, .0085, 1500, 1); W = O.weights(v, .014)
for i, w in enumerate(W):                       # bajo la axila cada punto es del brazo o del tronco, nunca de los dos
    if v[i][1] < (668-sh[1]-20)*S and any(b[:3] in ('arm', 'han') for b in w) and any(b in ('chest', 'hips') for b in w): t = max(w, key=w.get)[:3] in ('arm', 'han'); W[i] = {b: x for b, x in w.items() if (b[:3] in ('arm', 'han')) == t}
def recorta(img, bx):
    """como cutout, pero deja libre el hueco entre las piernas"""
    x0, y0, x1, y1 = bx; a = img[y0:y1, x0:x1]; bg = np.median(np.concatenate([a[:60].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]), 0); yy = np.mgrid[y0:y1, x0:x1][0]; sat = a.max(-1)-a.min(-1); m = np.where(yy > 440, (sat > 26) | (a.max(-1) < 95), np.abs(a-bg).max(-1) > 15); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))) > 0; m[:440-y0] = binary_fill_holes(m[:440-y0]); o = img.copy(); o[y0:y1, x0:x1] = bleed(a, binary_erosion(m, iterations=3)); return o, m
im = sheet(H+'/ref/gente.webp'); bxf, bxb = (CF-98, 130, CF+98, 690), (CB-98, 130, CB+98, 690); A_, _ = recorta(im, bxf); K_, _ = recorta(im, bxb); py = lambda p: 668-p[..., 1]/S
rim = lambda p: 1-.0*p[..., 0]
tex, mk = bake(BS, v, f, uv, n, [(A_, lambda p: (CF-p[..., 0]/S, py(p)), (0, 0, -1), lambda p, N: np.where((py(p) > 200) & (py(p) < 254) & (np.abs(p[..., 0]) > 21*S), np.clip((-N[..., 2]-.55)/.25, 0, 1), 1.)), (K_, lambda p: (CB+p[..., 0]/S, py(p)), (0, 0, 1), 1.), (A_, lambda p: (CF-p[..., 0]/S*.92, py(p)), (2, 0, 0), lambda p, N: .25*np.clip(.5-N[..., 2]*2.2, 0, 1)), (K_, lambda p: (CB+p[..., 0]/S*.92, py(p)), (2, 0, 0), lambda p, N: .25*np.clip(.5+N[..., 2]*2.2, 0, 1)), (A_, lambda p: (CF-p[..., 0]/S*.96, py(p)+3), (0, 1, 0), .4), (K_, lambda p: (CB+p[..., 0]/S*.96, py(p)-3), (0, -1, 0), .3)], 2.6)
hsv = cv2.cvtColor(np.clip(tex, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(float); mk_, at = raster(BS, uv, f, v); PY = 668-at[..., 1]/S; HUE, SAT = hsv[..., 0]*2, hsv[..., 1]/255
def tine(I, m, a, k=1.):
    """cambia el color de la ropa conservando pliegues y bordados"""
    m = m.astype(float); m = bleed(np.repeat(m[..., None], 3, -1), mk_)[..., 0] if m.shape == mk_.shape else m; m = gaussian_filter(m, .8)[..., None]; l = I.mean(-1, keepdims=True); ref_ = np.median(l[m[..., 0] > .5]) if (m > .5).any() else 1; return I*(1-m)+np.clip(V(*a)*(l/ref_)**k, 0, 255)*m
az = (HUE > 165) & (HUE < 262) & (SAT > .12); br_ = az & (PY > 400) & (PY < 490) & (np.abs(at[..., 0])/S > 66); tex[br_] = np.median(im[ha[1]-8:ha[1]+2, CF-ha[0]-4:CF-ha[0]+4].reshape(-1, 3), 0); az &= ~br_
if VAR and WO: tex = tine(tex, az & (PY > 395), (190, 72, 58))
if VAR and WO: tex = tine(tex, (PY > 268) & (PY < 425) & (HUE > 30) & (HUE < 62) & (SAT > .45), (62, 158, 150))
if VAR and ID == 'gente_b': tex = tine(tex, (PY > 240) & (PY < 446) & (((HUE > 165) & (HUE < 260)) | (SAT < .22)), (206, 104, 74)); tex = tine(tex, (PY > 420) & (PY < 532) & (SAT < .40) & (np.abs(at[..., 0])/S < 63), (62, 78, 104))
if 1: tex = bleed(tex, mk_)
im_ = im[ha[1]-8:ha[1]+2, CF-ha[0]-4:CF-ha[0]+4].reshape(-1, 3); PIEL = np.median(im_, 0)
atlas = np.zeros((AT, AT, 3))+90; atlas[:BS, :BS] = tex; g_ = gaussian_filter(np.random.default_rng(1).normal(size=(120, 120)), 3); atlas[20:140, 780:900] = PIEL*(1+.05*g_/g_.std()+.10*np.linspace(0, 1, 120)[:, None])[..., None]; UP = (786/AT, 26/AT, 894/AT, 134/AT)
def est(py): return py+.24*np.maximum(0, py-345)                    # brazos a proporción real: la hoja los trae cortos
for i, w in enumerate(W):
    a_ = sum(x for b, x in w.items() if b[:3] in ('arm', 'han'))/max(sum(w.values()), 1e-6); py_ = 668-v[i][1]/S; v[i][1] -= a_*(est(py_)-py_)*S
for k in ('r', 'l'):
    for b in ('arm_'+k+'_2', 'hand_'+k): p_ = rig.pos[b]; p_[1] = (668-est(668-p_[1]/S))*S
def mano(s):
    """palma, cuatro dedos con hueso `dedos` para cerrar el puño y pulgar; palma hacia el cuerpo"""
    k = nm[s]; w0 = rig.pos['hand_'+k]; d = nrm(q(wr[0]*s, est(wr[1]))-q((el[0]+4)*s, est(el[1])))*.55+V(0, -.45, 0); d = nrm(d); pal = nrm(V(-s, 0, 0)-d*(V(-s, 0, 0) @ d)); fw = np.cross(d, pal); fw = fw*(1 if fw[2] < 0 else -1); L = .082 if WO else .092; kn = w0+d*L
    vv, uu, ff = tube([w0-d*.012, w0+d*.018, w0+d*L*.55, kn, kn+d*.006], [(.021, .021), (.026, .019), (.036, .017), (.037, .014), (.030, .010)], 8, UP, up=tuple(pal)); M.add(vv, uu, ff, 'hand_'+k); B('dedos_'+k, kn-d*.006, 'hand_'+k)
    for i, (o, l) in enumerate(((.0275, .064), (.0095, .073), (-.0090, .068), (-.0265, .053))):
        b0 = kn+fw*o-d*.008; pts = [b0, b0+d*l*.5+pal*.003, b0+d*l+pal*.012]; vv, uu, ff = tube(pts, [.0098, .0090, .0066], 5, UP); M.add(vv, uu, ff, 'dedos_'+k)
    b0 = w0+d*.022+fw*.022; t_ = nrm(d*.62+fw*.72+pal*.22); vv, uu, ff = tube([b0, b0+t_*.036, b0+t_*.040+nrm(d+fw*.12+pal*.15)*.030], [.0135, .0110, .0072], 5, UP); M.add(vv, uu, ff, 'hand_'+k)
 
M = Mesh(); parts = []; M.add(v, uv*BS/AT, f, W, n=n)
for s in (1, -1): mano(s)
if WO:                                          # falda con vuelo: cono con pliegues, pintado de frente y de espalda
    sk = lambda I, c0: cv2.resize(np.clip(I[410:606, c0-80:c0+80], 0, 255).astype(np.uint8), (320, 240), interpolation=cv2.INTER_CUBIC); atlas[776:1016, 20:340] = sk(A_, CF); atlas[776:1016, 350:670] = sk(K_, CB)
    if VAR: atlas[776:1016, 20:670] = tine(atlas[776:1016, 20:670], np.ones((240, 650)), (190, 72, 58))
    for sd, x0 in ((-1, 20), (1, 350)):
        G, U, w_ = [], [], []
        for t in np.linspace(0, 1, 6):
            for a in np.linspace(-pi/2, pi/2, 13):
                R_ = np.interp(t, [0, .15, .5, 1], [50, 56, 65, 77])*(1+.05*t*np.sin(a*9+1)); X, Z = R_*np.sin(a), sd*R_*(.70+.06*t)*np.cos(a); G.append(q(X, 412+t*192, Z)); U.append(((x0+160+(-X if sd < 0 else X)*2*.985)/AT, (776+t*238)/AT)); e = .5+.5*np.sin(np.clip(np.sin(a)*1.6, -1, 1)*pi/2); g = .55*t; w_.append({'hips': 1-g, 'leg_r': g*e, 'leg_l': g*(1-e)})
        vv, uu, ff = grid(np.array(G).reshape(6, 13, 3)); a = np.cross(vv[ff[:, 1]]-vv[ff[:, 0]], vv[ff[:, 2]]-vv[ff[:, 0]])[:, 2].sum(); M.add(vv, U, ff if a*sd > 0 else ff[:, ::-1], w_)
# ---------- sombrero de palma: ala aparte ----------
if ID == 'gente_b':
    th = np.linspace(0, 2*pi, 25); G = np.array([[q(0, 193, 2)+V(np.sin(a)*R_*S, (h_+(4 if R_ > 40 else 0)*abs(np.sin(a)))*S, -np.cos(a)*R_*S*.97) for a in th] for R_, h_ in ((29, 5), (42, 1), (52, 0), (52, -3), (29, 1))]); vv, uu, ff = grid(G, (0, 0, 1, 1)); u2 = [((CF-p[0]/S*.98)/1344, (199-(p[1]/S-(668-199))*1.0)/756) for p in vv]
    rng = np.random.default_rng(2); st = V(204, 172, 112)*(1+.10*np.sin(np.arange(200)*.9)[:, None, None])*(1+gaussian_filter(rng.normal(size=(200, 700)), 1.2)*.25)[..., None]; atlas[800:1000, 20:720] = st; uu = np.array(uu)*V(680/AT, 180/AT)+V(30/AT, 810/AT); M.add(vv, uu, ff, 'head')
C_ = {b: V(*rig.p[b]) if hasattr(rig, 'p') and isinstance(rig.p, dict) else None for b in ()}
P0 = {'root': V(0, 0, 0), 'hips': q(0, hipy), 'chest': q(0, 385)}
for s in (1, -1): k = nm[s]; P0['arm_'+k] = rig.pos['arm_'+k]; P0['arm_'+k+'_2'] = rig.pos['arm_'+k+'_2']; P0['hand_'+k] = q((wr[0]+1)*s, est(wr[1]))+V(0, -.075, 0)
CUR = lambda a, s: Rq(Z_, -a*s)                                       # cierra los dedos hacia la palma
def arc(a, b): a, b = nrm(a), nrm(b); c = np.cross(a, b); return nrm(np.append(c, 1+a @ b))
def ik(P, s, tgt, pq, pp, pole):
    """mano s hacia tgt (mundo); pq,pp: giro y posición del pecho"""
    k = nm[s]; A = pp+q2m(pq) @ (P0['arm_'+k]-P0['chest']); u0 = P0['arm_'+k+'_2']-P0['arm_'+k]; l0 = P0['hand_'+k]-P0['arm_'+k+'_2']; a, b = np.linalg.norm(u0), np.linalg.norm(l0); d = tgt-A; L = min(np.linalg.norm(d), (a+b)*.985); e = nrm(d); x = (a*a-b*b+L*L)/(2*L); h = np.sqrt(max(a*a-x*x, 0)); po = nrm(pole-e*(pole @ e)); E_ = e*x+po*h
    q1 = arc(u0, E_); q2 = arc(l0, e*L-E_); P['arm_'+k] = qm(inv(pq), q1); P['arm_'+k+'_2'] = qm(inv(q1), q2)
def base(P, p, amp=1.):
    b = sn(p, 0, 1); P['chest'] = E(.9*b*amp, 0, 0); P['neck'] = E(-.9*b*amp, 0, 0)
    for s in (1, -1): P['arm_'+nm[s]] = E(1.2*b, 0, s*(-9 if not WO else -7)); P['arm_'+nm[s]+'_2'] = E(14, 0, 0); P['dedos_'+nm[s]] = CUR(22+3*sn(p, .2), s)
def idle(p):
    P = {}; base(P, p); w = sn(p, .1); P['hips'] = (E(0, 0, 1.6*w), V(.012*w, -.003, 0)); P['chest'] = E(.9*sn(p), 0, -2.4*w); g = kf(p, (0, 0), (.2, 0), (.32, 1), (.55, 1), (.66, -.6), (.85, -.6), (1, 0)); P['head'] = E(0, 22*g, 2*g)
    for s in (1, -1): P['leg_'+nm[s]] = E(0, 0, -1.6*w)
    return P
def wave(p):
    P = idle(0); t = 2*pi*p; P['chest'] = E(-2, 6, 4+1.5*np.sin(2*t)); P['head'] = E(-3, -4, -5+2*np.sin(2*t)); P['arm_r'] = E(10, 0, 100+5*np.sin(2*t-.4)); P['arm_r_2'] = E(0, 0, 72+22*np.sin(2*t-.9)); P['hand_r'] = Q(E(0, 0, 14*np.sin(2*t-1.4)), Rq(Y_, -80)); P['dedos_r'] = CUR(-6+8*np.sin(2*t-1.8), 1); P['hips'] = (E(0, 0, -1.5), V(-.012, -.003, 0)); return P
def walk(p):
    P = {}; t = 2*pi*p; am = 15 if WO else 25; P['hips'] = (E(-3, 5*np.sin(t), 2*np.sin(t+.6)), V(.012*np.sin(t+.4), -.012+.014*np.cos(2*t), 0)); P['chest'] = E(-1, -10*np.sin(t), -2*np.sin(t+.6)); P['head'] = E(3, 5*np.sin(t), 0)
    for s in (1, -1): a = np.sin(t+(0 if s > 0 else pi)); c = np.cos(t+(0 if s > 0 else pi)); k = nm[s]; P['leg_'+k] = E(am*a+4, 0, 0); P['leg_'+k+'_2'] = E(-6-(28 if WO else 44)*max(0, c)**1.5, 0, 0); P['foot_'+k] = E(8*max(0, a)-10*max(0, -a), 0, 0); P['arm_'+k] = E(-am*.95*a, 0, -8*s); P['arm_'+k+'_2'] = E(16+14*max(0, -a), 0, 0); P['dedos_'+k] = CUR(32, s)
    return P
clips = [Clip('idle', 5, idle), Clip('wave', 2.4, wave), Clip('walk', 1.1, walk)]; nota = 'walk no avanza: lo mueve el motor (~1.2 m/s).'
# ---------- pescador: cayuco y canalete ----------
if OL:
    rng = np.random.default_rng(5); wd = gaussian_filter(rng.normal(size=(232, 500)), (1.3, 38)); wd /= wd.std(); gr = gaussian_filter(rng.normal(size=(232, 500)), 1.); wood = V(134, 98, 66)*(1+.20*wd+.18*gr)[..., None]; ext = wood*.62+V(52, 104, 112)*.42; peel = gaussian_filter(rng.normal(size=(232, 500)), (3, 9)); ext = np.where((peel/peel.std() > 1.1)[..., None], wood*.95, ext); ext[:34] = V(196, 168, 92)*(1+.10*wd[:34])[..., None]; ext[150:] *= .72
    atlas[780:1012, 10:510] = np.clip(ext, 0, 255); atlas[780:1012, 514:1014] = np.clip(wood, 0, 255); ue, ui = (12/AT, 782/AT, 508/AT, 1010/AT), (516/AT, 782/AT, 1012/AT, 1010/AT); L = 4.1; m_ = 13
    def hull(off, bot):
        G = []
        for t in np.linspace(0, 1, m_):
            z = (t-.5)*L*(1 if off == 0 else .965); w_ = max(.375*(1-abs(2*t-1)**2.6), .012)-off; w_ = max(w_, .006); rk = .16*abs(2*t-1)**2.6; top_ = .30+.20*abs(2*t-1)**3; G.append([V(w_*np.sin(a)*(1+.0*a), max(bot+rk, 0)*0+bot+rk+(top_-bot-rk)*(1-np.cos(a)**1 if abs(a) < pi/2 else 1), z) for a in np.linspace(-pi/2, pi/2, 9)])
        return np.array(G)
    A, I = hull(0, -.13), hull(.035, .04)
    B('boat', (0, 0, 0), 'root'); B('paddle', (0, 0, 0), 'root')
    def add(G, u, out):
        vv, uu, ff = grid(G); sw = np.array(uu)[:, ::-1]; e = np.abs(2*sw[:, 1]-1) if abs(sw[:, 1]).max() > 0 else sw[:, 1]; j = np.tile(np.abs(np.linspace(-1, 1, G.shape[1])), G.shape[0]); zz = np.repeat(np.linspace(0, 1, G.shape[0]), G.shape[1]); U = np.stack([u[0]+(u[2]-u[0])*zz, u[1]+(u[3]-u[1])*(1-j)], 1); mid = V(0, .25, 0); a = np.cross(vv[ff[:, 1]]-vv[ff[:, 0]], vv[ff[:, 2]]-vv[ff[:, 0]]); c = vv[ff].mean(1)-mid; c[:, 2] = 0; ff = ff if ((a*c).sum(1).sum() > 0) == out else ff[:, ::-1]; M.add(vv, U, ff, 'boat')
    add(A, ue, True); add(I, ui, False)
    for e in (0, -1):
        G = np.stack([A[:, e], I[:, e]], 1); vv, uu, ff = grid(G); U = np.stack([np.interp(vv[:, 2], [-L/2, L/2], [ui[0], ui[2]]), np.full(len(vv), .775)], 1); a = np.cross(vv[ff[:, 1]]-vv[ff[:, 0]], vv[ff[:, 2]]-vv[ff[:, 0]])[:, 1].sum(); M.add(vv, U, ff if a > 0 else ff[:, ::-1], 'boat')
    for z in (.42, -.95): vv, uu, ff, nb = box(V(0, .20, z), V(.66 if z > 0 else .62, .035, .20), ui); M.add(vv, uu, ff, 'boat', n=nb)
    vv, uu, ff = tube([V(0, 0, 0), V(0, -1.15, 0)], [.017, .017], 6, ui); M.add(vv, uu, ff, 'paddle'); vv, uu, ff = tube([V(-.07, .0, 0), V(.07, .0, 0)], [.018, .018], 5, ui); M.add(vv, uu, ff, 'paddle')
    vv, uu, ff, nb = box(V(0, -1.36, 0), V(.17, .46, .022), ue); M.add(vv, uu, ff, 'paddle', n=nb)
    SEAT = V(0, .30, .40)
    def sit(P, lean, tw, roll=0., hz=0.):
        hq = E(lean*.35, tw*.3, roll); P['hips'] = (hq, SEAT+V(0, .02, hz)-P0['hips']); cq = E(lean*.65, tw*.7, roll*.3); P['chest'] = cq; w = qm(hq, cq); pp = SEAT+V(0, .02, hz)+q2m(hq) @ (P0['chest']-P0['hips'])
        for s in (1, -1): k = nm[s]; P['leg_'+k] = qm(inv(hq), E(76, 0, -7*s)); P['leg_'+k+'_2'] = E(-50, 0, 7*s); P['foot_'+k] = E(-10, 0, 0)
        for s in (1, -1): P['dedos_'+nm[s]] = CUR(84, s)
        return w, pp
    def pad(P, top, low, spin=0.):
        ax = nrm(top-low); P['paddle'] = (qm(arc(V(0, 1, 0), ax), Rq(Y_, spin)), top); return ax
    def row(p):
        P = {}; a = 2*pi*p; dr = kf(p, (0, 0), (.45, 1), (.55, 1.03), (1, 0)); lift = np.sin(pi*np.clip((p-.5)/.46, 0, 1))**1.2 if .5 < p < .96 else 0; lean = -20+22*dr; cw, pp = sit(P, lean, 16-34*dr, -3*np.cos(a), .0)
        low = V(.40+.10*lift, .50+.16*lift, -.40+.55*dr); top = V(.10-.10*lift, 1.02-.10*lift, -.30+.34*dr); ax = pad(P, top, low, 90-70*lift); g = top-ax*.62; ik(P, -1, top, cw, pp, V(-.7, .2, .3)); ik(P, 1, g, cw, pp, V(.8, -.5, .5)); P['neck'] = qm(E(-lean*.35, 0, 0), E(0, -(16-34*dr)*.4, 0)); P['head'] = E(-lean*.35, -(16-34*dr)*.4, 2*np.cos(a)); P['boat'] = E(.5*np.sin(a), 0, 1.4*np.sin(a-.5)); return P
    def quiet(p, wv=0):
        P = {}; b = sn(p); cw, pp = sit(P, -5+1.2*b, 0, .8*sn(p, .2)); lo = V(.52, .56+.006*b, -.12); hi = V(-.42, .60+.006*b, -.10); ax = pad(P, hi, lo, 90); ik(P, -1, hi-ax*.20, cw, pp, V(-.7, -.4, .5)); g = kf(p, (0, 0), (.2, 0), (.32, 1), (.55, 1), (.66, -.7), (.85, -.7), (1, 0)); P['head'] = E(2, (24*g if not wv else -14), 0)
        if wv: t = 4*pi*p; ik(P, 1, pp+V(.40+.09*np.sin(t), .74, -.10), cw, pp, V(.9, -.4, .1)); P['hand_r'] = Q(E(0, 0, 14*np.sin(t-.8)), Rq(Y_, 10)); P['dedos_r'] = CUR(-4, 1)
        else: ik(P, 1, hi-ax*.72, cw, pp, V(.7, -.4, .5))
        P['boat'] = E(.5*sn(p, .1), 0, 1.2*sn(p, .35)); return P
    clips = [Clip('row', 2.4, row), Clip('idle', 5, quiet), Clip('wave', 2.4, lambda p: quiet(p, 1))]; nota = 'incluye su cayuco (bone boat) y canalete; y=0 es la línea de agua, proa hacia -Z.'
lu = atlas[:BS].mean(-1, keepdims=True); atlas[:BS] = lu+(atlas[:BS]-lu)*.92
im = Image.fromarray(np.clip(atlas, 0, 255).astype(np.uint8)); im.save(OUT.replace('.glb', '_atlas.png'))
print({**glb(OUT, [('malla', M, 0)], [im], rig, clips, 86, [{'name': NOM, 'doubleSided': WO, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': .92}}]), 'nota': nota})
