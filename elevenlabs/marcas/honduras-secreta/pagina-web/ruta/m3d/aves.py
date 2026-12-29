"""Pelícano pardo y garza blanca. Cuerpo posado por formas suaves; las alas abiertas (plumas con transparencia recortada, de ref/aves.webp)
se encogen al posarse, y en vuelo salen y baten. El cuerpo del pelícano se pinta desde ref/pelicano.webp."""
import sys, os
from organico import *
from colmillin_anim import Q, Rq, inv, X_, Y_, Z_
H = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; ID = os.path.basename(OUT).split('.')[0]; PE = ID == 'pelicano'
top = sheet(H+'/ref/aves.webp'); O = Org(); AT = 1024; rig = Rig(); B = rig.bone; nm = {1: 'r', -1: 'l'}
if PE:
    S = .0016; q = lambda px, py, x=0: V(x, 672-py, 250-px)*S; r = S
    B('root', (0, 0, 0)); B('body', q(250, 490), 'root'); B('neck', q(348, 385), 'body'); B('neck_2', q(338, 300), 'neck'); B('head', q(305, 205), 'neck_2'); B('tail', q(150, 565), 'body')
    O.cap('body', q(318, 455), q(205, 520), 80*r, 58*r).cap('body', q(310, 440), q(180, 500), 74*r, 50*r).cap('tail', q(160, 562), q(80, 616), 30*r, 12*r, None, ((0, 1, .62), .45))
    for s in (1, -1): O.cap('body', q(300, 440, 52*s), q(120, 565, 46*s), 46*r, 14*r)
    O.cap('neck', q(352, 385), q(342, 305), 46*r, 31*r, .03).cap('neck_2', q(342, 305), q(300, 225), 31*r, 33*r, .02).ell('head', q(322, 163), (45*r, 47*r, 52*r), None, .02).cap('head', q(285, 140), q(252, 132), 20*r, 5*r, .015)
    O.cap('head', q(350, 198), q(440, 290), 33*r, 22*r, .008).cap('head', q(440, 290), q(508, 366), 22*r, 9*r, .008)
    vox, tris, rough, sig = .0095, 1750, .85, .012; PIT, S2, YS = 35, .0031, 410; SH = lambda s: q(305, 415, 62*s); x0 = 368
    lead = [(360, 378), (400, 372), (440, 366), (480, 347), (520, 343), (570, 349), (620, 364), (668, 372)]; tr = [(360, 460), (405, 476), (440, 472), (480, 464), (520, 455), (570, 448), (620, 444), (668, 442)]; bx = (372, 478, 565)
else:
    q = lambda z, y, x=0: V(x, y, z)
    B('root', (0, 0, 0)); B('body', q(.05, .585), 'root'); B('neck', q(-.10, .63), 'body'); B('neck_2', q(-.20, .74), 'neck'); B('neck_3', q(-.13, .87), 'neck_2'); B('head', q(-.155, .98), 'neck_3'); B('tail', q(.20, .53), 'body')
    O.cap('body', q(-.05, .605), q(.18, .535), .080, .050).cap('tail', q(.16, .535), q(.34, .465), .042, .018, None, ((0, 1, .36), .4)).cap('neck', q(-.09, .625), q(-.20, .735), .050, .029, .03).cap('neck_2', q(-.20, .735), q(-.13, .87), .028, .023, .015).cap('neck_3', q(-.13, .87), q(-.15, .975), .023, .024, .012).ell('head', q(-.178, .985), (.025, .026, .044), None, .012).cap('head', q(-.205, .984), q(-.36, .968), .014, .004, .004)
    for s in (1, -1): O.cap('body', q(-.03, .60, .045*s), q(.24, .505, .03*s), .045, .012, .02)
    vox, tris, rough, sig = .0058, 1500, .8, .008; PIT, S2, YS = 15, .0024, 390; SH = lambda s: q(-.03, .635, .05*s); x0 = 1040
    lead = [(1032, 352), (1080, 350), (1130, 336), (1170, 332), (1210, 336), (1260, 350), (1322, 364)]; tr = [(1032, 462), (1090, 472), (1130, 468), (1170, 458), (1210, 448), (1260, 440), (1322, 428)]; bx = (1040, 1135, 1225)
v, f, uv, n = O.mesh(.022 if PE else .014, vox, tris, 1 if PE else 0); W = O.weights(v, sig); BS = 640
if PE:
    im = sheet(H+'/ref/pelicano.webp'); L_, _ = cutout(im, (50, 95, 530, 690), 16, 3, 0); F_, _ = cutout(im, (550, 95, 795, 690), 16, 3, 0); K_, _ = cutout(im, (950, 95, 1195, 690), 16, 3, 0); py = lambda p: 672-p[..., 1]/S; sx = lambda p: 250-p[..., 2]/S
    fr = lambda p, N_: np.where(py(p) < 385, np.where(sx(p) > 352, .5, 0)*np.clip((sx(p)-352)/20, 0, 1)+(py(p) < 200)*(sx(p) < 352), 1.)            # el pico tapa el cuello en la vista de frente
    tex, mk = bake(BS, v, f, uv, n, [(L_, lambda p: (sx(p), py(p)), (2, 0, 0), 1.), (F_, lambda p: (672-p[..., 0]/S, py(p)), (0, 0, -1), fr), (K_, lambda p: (1071+p[..., 0]/S*.95, py(p)), (0, 0, 1), 1.), (L_, lambda p: (sx(p), py(p)+10), (0, 1, 0), .5), (L_, lambda p: (sx(p), py(p)-10), (0, -1, 0), .5)], 2.4)
else:
    mk, at = raster(BS, uv, f, v); g = np.argmin(np.array(O.d(at.reshape(-1, 3))), 0).reshape(BS, BS); rng = np.random.default_rng(3); no = gaussian_filter(rng.normal(size=(BS, BS)), (5, 1.2)); tex = V(238, 238, 234)*(1+no*.22)[..., None]
    bill = (np.array([p[1] for p in O.p])[g] == 'head') & (at[..., 2] < -.213); tex[bill] = V(226, 168, 48); tex[bill & (at[..., 2] < -.335)] = V(120, 90, 44); tex[(np.hypot(at[..., 2]+.205, at[..., 1]-.988) < .013) & ~bill] = V(190, 186, 92); tex = bleed(tex, mk)
atlas = np.zeros((AT, AT, 4)); atlas[..., 3] = 255; atlas[:BS, :BS, :3] = tex; M = Mesh(); M.add(v, uv*BS/AT, f, W, n=n)
# ---------- alas ----------
cr_ = top[330:485, x0-10:(670 if PE else 1326)]; h, w = cr_.shape[:2]; bg = np.median(np.concatenate([cr_[:3].reshape(-1, 3), cr_[-3:].reshape(-1, 3)]), 0); a = np.abs(cr_-bg).max(-1); a = gaussian_filter(np.clip((a-(14 if PE else 13))/16, 0, 1), .6); core = binary_fill_holes(cv2.morphologyEx((a > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5)))) if not PE else a > .3; core = core if PE else cv2.morphologyEx((a > .3).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))*(np.mgrid[0:h, 0:w][0] < 92); solid = np.maximum(a, core*.9 if not PE else 0); rgb = bleed(cr_, a > .8); WH = 360; ww = 1000
if not PE:                                           # garza: alas dibujadas pluma por pluma, con borde limpio
    Z4 = 5; hh, wh = (485-330)*Z4, w*Z4; can = np.zeros((hh, wh, 3), np.uint8)+232; msk = np.zeros((hh, wh), np.uint8); LEd, TRd = np.array(lead, float), np.array(tr, float); XY = lambda x, y: np.array([(x-(x0-10))*Z4, (y-330)*Z4])
    def pl_(a, b, w0, sh_):
        d = b-a; L_ = np.linalg.norm(d); d = d/L_; n_ = np.array([-d[1], d[0]]); t = np.linspace(0, 1, 26); hw_ = w0*np.minimum(1, .55+t*1.5)*np.sqrt(np.clip(1-np.clip((t-.80)/.20, 0, 1)**2.2, 0, 1)); bow = n_[None]*(np.sin(t*pi)*L_*.035)[:, None]; C = a+d*(t*L_)[:, None]+bow; pol = np.concatenate([C+n_*hw_[:, None], (C-n_*hw_[:, None])[::-1]]).astype(np.int32)
        cv2.fillPoly(can, [pol], tuple(int(x) for x in np.array([244, 244, 240])*sh_), cv2.LINE_AA); cv2.fillPoly(msk, [pol], 255); cv2.polylines(can, [pol], True, tuple(int(x) for x in np.array([206, 210, 212])*sh_), 3, cv2.LINE_AA); cv2.polylines(can, [C[2:-3].astype(np.int32)], False, tuple(int(x) for x in np.array([218, 218, 212])*sh_), 3, cv2.LINE_AA)
    li = lambda A_, x: np.interp(x, A_[:, 0], A_[:, 1]); xe = LEd[-1, 0]
    for i in range(10): u = i/9; xr = 1184+u*92; tx = 1201+(xe-4-1201)*u**.92; pl_(XY(xr, li(LEd, xr)+16), XY(tx, li(TRd, tx)-1-u**2.2*46), (7.6-3.0*u)*Z4, 1)
    for i in range(13): x_ = 1186-i*12.4; pl_(XY(x_-4, li(LEd, x_)+14), XY(x_+7, li(TRd, x_)-4), 9.6*Z4, 1)
    for rw, (f0_, n_) in enumerate(((.62, 21), (.40, 23))):
        for i in range(n_): x_ = xe-26-i*(xe-26-LEd[0, 0])/(n_-1); y0_, y1_ = li(LEd, x_), li(TRd, x_); pl_(XY(x_-3, y0_+7), XY(x_+6, y0_+(y1_-y0_)*f0_*(1 if x_ < 1215 else max(.42, 1-(x_-1215)/90))), 8.2*Z4, 1.02)
    bd = np.concatenate([[XY(x_, li(LEd, x_)+1) for x_ in np.linspace(LEd[0, 0], xe-6, 40)], [XY(x_, li(LEd, x_)+20) for x_ in np.linspace(xe-14, LEd[0, 0], 40)]]).astype(np.int32); cv2.fillPoly(can, [bd], (248, 248, 245), cv2.LINE_AA); cv2.fillPoly(msk, [bd], 255); solid = cv2.resize(msk, (w, h), interpolation=cv2.INTER_AREA)/255.; rgb = None
al = cv2.resize((solid if PE else msk/255.).astype(np.float32), (ww, WH), interpolation=cv2.INTER_CUBIC if PE else cv2.INTER_AREA); atlas[BS+12:BS+12+WH, 12:12+ww, :3] = cv2.resize(np.clip(rgb, 0, 255).astype(np.uint8), (ww, WH), interpolation=cv2.INTER_CUBIC) if PE else cv2.resize(can, (ww, WH), interpolation=cv2.INTER_AREA); atlas[BS:, :, 3] = 0; atlas[BS+12:BS+12+WH, 12:12+ww, 3] = np.clip((al-.5)*3+.5, 0, 1)*255
uvw = lambda x, y: ((12+(x-(x0-10))/w*ww)/AT, (BS+12+(y-330)/h*WH)/AT); xs = np.linspace(lead[0][0], lead[-1][0], 12); LE, TE = np.array(lead, float), np.array(tr, float)
for s in (1, -1):
    k = nm[s]; b0 = SH(s); pos = lambda x: b0+V((x-x0)*S2*s, 0, 0); B('wing_'+k, pos(bx[0]), 'body'); B('wing_'+k+'_2', pos(bx[1]), 'wing_'+k); B('wing_'+k+'_3', pos(bx[2]), 'wing_'+k+'_2'); G = []; U = []; w3 = []
    for x in xs:
        y0, y1 = np.interp(x, LE[:, 0], LE[:, 1]), np.interp(x, TE[:, 0], TE[:, 1]); u = (x-x0)/(xs[-1]-x0)
        for t in np.linspace(0, 1, 5):
            y = y0+(y1-y0)*t; c = .10*S2*(y1-y0)*4*t*(1-t)*(1-.5*u); G.append(b0+V((x-x0)*S2*s, c+.012, (y-YS)*S2)); U.append(uvw(x, y)); e = np.interp(x, [bx[1]-22, bx[1]+22, bx[2]-22, bx[2]+22], [0, 1, 1, 2]); i = int(min(e, 1.999)); nb = ['wing_'+k, 'wing_'+k+'_2', 'wing_'+k+'_3']; w3.append({nb[i]: 1-(e-i), nb[i+1]: e-i})
    G = np.array(G); _, _, ff = grid(G.reshape(len(xs), 5, 3)); up = np.cross(G[ff[9][1]]-G[ff[9][0]], G[ff[9][2]]-G[ff[9][0]])[1] > 0; M.add(G, U, ff if up else ff[:, ::-1], w3)
# ---------- patas, ojos ----------
atlas[0:64, BS:BS+64, :3] = V(66, 60, 58) if PE else V(38, 36, 36); atlas[64:128, BS:BS+64, :3] = V(16, 14, 14); lu = ((BS+8)/AT, 8/AT, (BS+56)/AT, 56/AT); eu = ((BS+8)/AT, 72/AT, (BS+56)/AT, 120/AT)
for s in (1, -1):
    k = nm[s]
    if PE:
        B('leg_'+k, q(245, 585, 50*s), 'body'); B('leg_'+k+'_foot', q(243, 652, 50*s), 'leg_'+k); a, b = q(243, 570, 50*s), q(243, 655, 50*s); vv, uu, ff = tube([a, b], [14*S, 11*S], 6, lu); M.add(vv, uu, ff, 'leg_'+k); c = b+V(0, -.012, 0); pts = [c+V(0, .014, .012)]+[c+V(x*S*s, 0, z*S) for x, z in ((-30, -62), (-8, -72), (0, -92), (22, -80), (48, -62))]; G = np.array(pts+[p-V(0, .012, 0) for p in pts]); ff = [(0, i, i+1) for i in range(1, 5)]; ff = np.array(ff+[tuple(x+6 for x in t[::-1]) for t in ff]); M.add(G, [((lu[0]+lu[2])/2, (lu[1]+lu[3])/2)]*12, ff, 'leg_'+k+'_foot')
        vv, uu, ff = ball(q(343, 163, 38*s), 11*S, 8, 6, eu); M.add(vv, uu, ff, 'head')
    else:
        B('leg_'+k, q(.07, .52, .035*s), 'body'); B('leg_'+k+'_2', q(.09, .29, .035*s), 'leg_'+k); B('leg_'+k+'_foot', q(.06, .02, .035*s), 'leg_'+k+'_2')
        for A, Z, r1, r2, bn in ((q(.07, .56, .035*s), q(.09, .29, .035*s), .016, .0085, ''), (q(.09, .29, .035*s), q(.06, .01, .035*s), .0095, .007, '_2')): vv, uu, ff = tube([A, Z], [r1, r2], 5, lu); M.add(vv, uu, ff, 'leg_'+k+bn)
        for an, l in ((-28, .075), (0, .085), (28, .075), (180, .045)): d = ry(np.radians(an)) @ V(0, 0, -1); vv, uu, ff = tube([q(.06, .008, .035*s), q(.06, .006, .035*s)+d*l], [.006, .003], 4, lu); M.add(vv, uu, ff, 'leg_'+k+'_foot')
        vv, uu, ff = ball(q(-.19, .992, .0235*s), .0065, 6, 5, eu); M.add(vv, uu, ff, 'head')
# ---------- animaciones ----------
def wings(P, up, bq, sc=1., lag=None, tw=0):
    d = 0 if lag is None else lag-up
    for s in (1, -1): P['wing_'+nm[s]] = (Q(inv(bq), Rq(Z_, up*s), Rq(X_, tw)), None, max(sc, 1e-3)); P['wing_'+nm[s]+'_2'] = Rq(Z_, (d*.7-4)*s); P['wing_'+nm[s]+'_3'] = Rq(Z_, (d*1.1-5)*s)
def pose(P, o):
    """o: 0 posado, 1 volando"""
    b = Rq(X_, -PIT*o); P['body'] = b
    if PE: P['neck'] = Rq(X_, 34*o); P['neck_2'] = Rq(X_, 26*o); P['head'] = Rq(X_, 20*o); P['tail'] = Rq(X_, -6*o)
    else: P['neck'] = Rq(X_, 62*o); P['neck_2'] = Rq(X_, -128*o); P['neck_3'] = Rq(X_, 88*o); P['head'] = Rq(X_, -9*o)
    for s in (1, -1):
        if PE: P['leg_'+nm[s]] = Rq(X_, -52*o); P['leg_'+nm[s]+'_foot'] = Rq(X_, -62*o)
        else: P['leg_'+nm[s]] = Rq(X_, -66*o); P['leg_'+nm[s]+'_2'] = Rq(X_, -14*o); P['leg_'+nm[s]+'_foot'] = Rq(X_, -70*o)
    return b
def perch(p):
    P = {}; pose(P, 0); g = kf(p, (0, 0), (.16, 0), (.22, 1), (.46, 1), (.52, -.7), (.78, -.7), (.84, 0), (1, 0)); b = sn(p, 0, 2); P['body'] = E(.8*b, 0, 0); P['neck'] = E(-.8*b, 10*g, 0); P['head'] = E(2*sn(p, .3), 26*g, 4*g); P['tail'] = E(0, 8*sn(p, 0, 12)*np.exp(-((p-.62)/.04)**2), 0); P['neck_2'] = E(1.2*sn(p, .2), 6*g, 0); wings(P, 0, V(0, 0, 0, 1), 1e-3); return P
DF = 1.05 if PE else .92
def fly(p):
    P = {}; b = pose(P, 1); A_ = 30 if PE else 34; up = 16+A_*np.cos(2*pi*p); lag = 16+A_*np.cos(2*pi*(p-.11)); P['body'] = (b, V(0, -.028*np.cos(2*pi*(p-.03)), 0)); wings(P, up, b, 1, lag, 10*sn(p, .02)); P['head'] = qm(P['head'], Rq(X_, 2.5*np.cos(2*pi*(p-.1)))); return P
def take(p):
    P = {}; o = kf(p, (0, 0), (.22, -.22), (.5, .5), (1, 1)); b = pose(P, o); K = ((0, 20), (.22, 62), (.46, -26), (.70, 52), (.90, -6), (1, 46)); P['body'] = (b, V(0, -.05*np.exp(-((p-.2)/.09)**2), 0)); wings(P, kf(p, *K), b, kf(p, (0, .001), (.05, .15), (.2, 1), (1, 1)), kf(max(p-.05, 0), *K)); return P
im = Image.fromarray(np.clip(atlas, 0, 255).astype(np.uint8), 'RGBA'); im.save(OUT.replace('.glb', '_atlas.png'))
print({**glb(OUT, [('malla', M, 0)], [im], rig, [Clip('perch', 6, perch), Clip('take_off', .75, take), Clip('fly', DF, fly)], 86, [{'name': ID, 'doubleSided': True, 'alphaMode': 'MASK', 'alphaCutoff': .5, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': rough}}]), 'nota': 'perch tiene las alas abiertas encogidas; take_off (una vez) termina donde empieza fly.'})
