"""Fauna del agua: tiburón de arrecife, delfín nariz de botella y tortuga verde. Cuerpo por secciones medidas en ref/mar.webp,
aletas gruesas y textura proyectada desde la vista lateral y la superior. Uso: fauna.py salida/tiburon.glb"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from organico import *
from colmillin_anim import Q, Rq, X_, Y_, Z_
if os.path.basename(sys.argv[1]).split('.')[0] in ('pelicano', 'garza'): import aves; sys.exit()
if os.path.basename(sys.argv[1]).split('.')[0] in ('gente_a', 'gente_b', 'pescador', 'gente_a_2', 'gente_b_2'): import gente; sys.exit()
H = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; ID = os.path.basename(OUT).split('.')[0]; img = sheet(H+'/ref/mar.webp')
# secciones: (px, arriba, abajo, medio ancho) · aletas: lista de (px, py, separación del centro)
D = {
 'tiburon': dict(S=.0056, cx=350, cy=140, off=672, ty=136, side=(20, 20, 660, 250), top=(690, 5, 1320, 262), tris=2300, belly=(214, 214, 208), seg=18,
  sec=[(593, 143, 146, 2), (585, 136, 152, 14), (570, 128, 160, 23), (548, 120, 170, 30), (520, 113, 178, 36), (480, 103, 183, 40), (440, 97, 184, 41), (400, 95, 184, 40), (350, 100, 181, 37), (300, 107, 177, 31), (255, 118, 168, 23), (220, 126, 160, 15), (190, 132, 155, 9), (170, 134, 152, 6), (160, 138, 150, 3)],
  fins=[([(408, 98, 0), (396, 84, 0), (380, 62, 0), (363, 47, 0), (357, 58, 0), (355, 78, 0), (344, 102, 0), (375, 112, 0)], 5, 0), ([(240, 123, 0), (226, 111, 0), (216, 110, 0), (214, 118, 0), (204, 130, 0)], 3, 0), ([(238, 163, 0), (224, 176, 0), (209, 176, 0), (212, 165, 0), (205, 155, 0)], 3, 0),
   ([(180, 134, 0), (150, 114, 0), (110, 85, 0), (70, 70, 0), (78, 92, 0), (112, 121, 0), (142, 146, 0), (172, 150, 0)], 4, 0), ([(180, 140, 0), (172, 156, 0), (150, 184, 0), (126, 199, 0), (134, 172, 0), (146, 146, 0)], 4, 0),
   ([(470, 164, 34), (457, 184, 68), (440, 203, 95), (412, 220, 112), (410, 205, 90), (414, 186, 58), (412, 176, 32)], 5, 1), ([(300, 168, 16), (290, 178, 32), (268, 182, 38), (276, 170, 14)], 3, 1)]),
 'delfin': dict(S=.0046, cx=340, cy=385, off=673, ty=378, side=(60, 270, 620, 475), top=(735, 285, 1290, 478), tris=2300, belly=(186, 190, 198), seg=18,
  sec=[(592, 400, 407, 3), (580, 392, 410, 8), (566, 387, 411, 11), (554, 382, 412, 14), (546, 374, 413, 21), (530, 361, 417, 30), (505, 348, 421, 36), (470, 336, 425, 41), (430, 328, 428, 44), (385, 325, 429, 44), (340, 330, 427, 42), (295, 340, 422, 36), (250, 353, 419, 28), (210, 370, 422, 19), (180, 386, 427, 12), (155, 404, 432, 7), (138, 415, 434, 4), (125, 422, 434, 2)],
  fins=[([(384, 330, 0), (362, 313, 0), (338, 293, 0), (307, 286, 0), (316, 302, 0), (318, 318, 0), (304, 342, 0), (345, 345, 0)], 5, 0),
   ([(476, 410, 32), (463, 434, 56), (442, 452, 72), (408, 464, 84), (418, 444, 70), (430, 426, 50), (436, 414, 32)], 5, 1), ([(150, 418, 1), (125, 424, 32), (104, 434, 57), (80, 446, 68), (86, 442, 40), (96, 438, 14), (104, 434, 1)], 4, 1)]),
 'tortuga': dict(S=.0034, cx=330, cy=625, off=667, ty=624, side=(150, 545, 520, 720), top=(865, 495, 1180, 750), tris=2400, belly=(206, 186, 130), seg=18,
  sec=[(504, 600, 607, 2), (498, 590, 614, 9), (485, 585, 618, 15), (468, 586, 619, 16), (452, 589, 620, 13), (440, 595, 621, 12), (430, 597, 624, 14), (429, 595, 630, 22), (422, 584, 638, 44), (405, 575, 645, 62), (375, 570, 652, 73), (335, 568, 656, 74), (295, 572, 655, 66), (255, 582, 650, 47), (225, 598, 640, 27), (205, 615, 630, 9), (199, 620, 625, 2)],
  fins=[([(425, 624, 38), (404, 636, 56), (412, 648, 78), (394, 664, 100), (369, 684, 118), (382, 688, 119), (418, 666, 101), (436, 646, 66), (434, 628, 36)], 5, 1), ([(262, 632, 44), (238, 638, 57), (212, 646, 54), (211, 650, 40), (228, 648, 24), (248, 638, 24)], 4, 1)])}[ID]
S = D['S']; P3 = lambda px, py, x: V(x, D['cy']-py, D['cx']-px)
V_, F_ = [], []
def add(v, f): F_.append(np.asarray(f)+sum(len(a) for a in V_)); V_.append(np.asarray(v, float))
sec = np.array(D['sec'], float); n = 34; t = np.r_[0, np.cumsum(np.hypot(np.diff(sec[:, 0]), np.diff(sec[:, 3])))]; tt = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(t)), t); sc = cr(t, sec, tt)
G = []
for px, a, b, w in sc:
    c, h = (a+b)/2, (b-a)/2; e = 2.0 if ID != 'tortuga' or px > 430 else 2.3
    G.append([P3(px, c - h*np.sign(np.sin(th))*abs(np.sin(th))**(2/e if np.sin(th) > 0 or ID != 'tortuga' else .62), w*np.cos(th)) for th in np.linspace(0, 2*pi, D['seg']+1)])
v, _, f = grid(G); f = orient(v, f, np.array([P3(px, (a+b)/2, 0) for px, a, b, w in sc])); m0, k0 = n, D['seg']+1
rm = np.arange(len(v)); rm[np.arange(n)*k0+k0-1] = np.arange(n)*k0; add(v, rm[f]); tag = [0]*len(v); nb = len(v)
for fi, (pts, th, pair) in enumerate(D['fins']):
    for s in ((1, -1) if pair else (1,)):
        q = np.array([P3(a, b, c*s) for a, b, c in pts]); c = q.mean(0); nn = nrm(np.linalg.svd(q-c)[2][2]); k = len(q); inn = c+(q-c)*.52; v = np.concatenate([q, inn+nn*th, inn-nn*th, [c+nn*th*1.15], [c-nn*th*1.15]]); f = []
        for i in range(k):
            j = (i+1) % k
            for o, sg in ((k, 1), (2*k, -1)): z = [(i, j, o+j), (i, o+j, o+i), (o+i, o+j, 3*k+(0 if sg > 0 else 1))]; f += z if sg > 0 else [a[::-1] for a in z]
        f = np.array(f); f = f if np.cross(v[f[2][1]]-v[f[2][0]], v[f[2][2]]-v[f[2][0]]) @ nn > 0 else f[:, ::-1]; add(v, f); tag += [(fi+1)*(s if pair else 1)]*len(v)
v0 = np.concatenate(V_); f0 = np.concatenate(F_); v, f, uv, nr = blender(v0, f0, 99999, 0, island=.012, angle=60)
A = 512; si, _ = cutout(img, D['side'], 16, 2, 5); tp, _ = cutout(img, D['top'], 16, 2, 5); sx = lambda p: D['cx']-p[..., 2]
fl = np.zeros_like(img)+V(*D['belly']); fl *= (1+gaussian_filter(np.random.default_rng(1).normal(size=img.shape[:2]), 6)*.6)[..., None]
if ID == 'tiburon':                                      # vista de arriba a color del costado y vientre claro
    pass
vw = [(si, lambda p: (sx(p), D['cy']-p[..., 1]), (2, 0, 0), 1.), (tp, lambda p: (sx(p)+D['off'] if ID != 'tortuga' else np.interp(sx(p), [150, 200, 232, 428, 505], [868, 906, 928, 1095, 1163]), D['ty']+np.abs(p[..., 0])), (0, 1, 0), 1.15 if ID != 'tortuga' else 2.2), (fl, lambda p: (sx(p), D['cy']+p[..., 0]), (0, -1, 0), 1.)]
tex, mk = bake(A, v, f, uv, nr, vw, 2.2)
M = Mesh(); from scipy.spatial import cKDTree; tg = np.array(tag)[cKDTree(v0).query(v)[1]]
rig = Rig(); B = rig.bone; zc = lambda px: P3(px, np.interp(px, sec[::-1, 0], ((sec[:, 1]+sec[:, 2])/2)[::-1]), 0); B('root', (0, 0, 0))
CH = {'tiburon': [('body', 400), ('head', 470), ('tail', 330), ('tail_2', 250), ('tail_3', 185)], 'delfin': [('body', 400), ('head', 500), ('tail', 320), ('tail_2', 230), ('tail_3', 160)], 'tortuga': [('body', 330), ('neck', 432), ('head', 455)]}[ID]
for nme, px in CH: B(nme, zc(px), 'root' if nme == 'body' else 'neck' if nme == 'head' and ID == 'tortuga' else 'body' if nme in ('head', 'tail', 'neck') else {'tail_2': 'tail', 'tail_3': 'tail_2'}[nme])
fb = {}
for fi, (pts, th, pair) in enumerate(D['fins']):
    if pair and not (ID == 'delfin' and fi == 2) and not (ID == 'tiburon' and fi == 6):
        for s, a in ((1, 'r'), (-1, 'l')): q = np.array([P3(p[0], p[1], p[2]*s) for p in (pts[0], pts[-1])]); fb[(fi+1)*s] = B(('fin_' if fi == min(i for i, x in enumerate(D['fins']) if x[2]) else 'pata_')+a, q.mean(0), 'body')
WW = []
for p, g in zip(v, tg):
    if g in fb: WW.append({fb[g]: 1.}); continue
    px = D['cx']-p[2]; L = sorted(CH, key=lambda q: q[1]); w = {}
    if ID == 'tortuga': w = {'head': 1.} if px > 462 else {'neck': (px-430)/32, 'head': 0.} if px > 431 else {'body': 1.}; w = {'neck': 1-np.clip((px-446)/14, 0, 1), 'head': np.clip((px-446)/14, 0, 1)} if px > 431 else w
    else:
        ord_ = [('tail_3', 185 if ID == 'tiburon' else 160), ('tail_2', 250 if ID == 'tiburon' else 230), ('tail', 330 if ID == 'tiburon' else 320), ('body', 415), ('head', 515)]; xs = [o[1] for o in ord_]; x = np.interp(px, [xs[0]-34, xs[1]-30, xs[2]-34, xs[3]-10, xs[4]], range(5)) if False else np.interp(px, [xs[0]-25, xs[1]-32, xs[2]-40, xs[3]-10, xs[4]], range(5)); i = int(min(x, 3.999)); w = {ord_[i][0]: 1-(x-i), ord_[i+1][0]: x-i}
    WW.append(w)
M.add(v*S, uv, f, WW, n=nr)
for b in rig.pos: rig.pos[b] = rig.pos[b]*S
C = []
def fins(P, a, b=0, sw=0, nme='fin_'):                   # a: baja/sube · b: gira el filo · sw: barre
    for s, k in ((1, 'r'), (-1, 'l')):
        if nme+k in rig.pos: q = Q(Rq(Y_, sw), Rq(Z_, a), Rq(X_, b)); P[nme+k] = q if s > 0 else V(q[0], -q[1], -q[2], q[3])
if ID == 'tiburon':
    def swim(p, k=1., n=1):
        P = {'body': (Q(Rq(Y_, 4*k*sn(p, .25, n)), Rq(Z_, 3*k*sn(p, .1, n))), V(.02*k*sn(p, 0, n), 0, 0)), 'head': Rq(Y_, 6*k*sn(p, .42, n)), 'tail': Rq(Y_, 9*k*sn(p, 0, n)), 'tail_2': Rq(Y_, 15*k*sn(p, -.13, n)), 'tail_3': Rq(Y_, 22*k*sn(p, -.26, n))}; fins(P, 4*sn(p, .3, n), 0); return P
    C = [Clip('swim', 1.4, swim), Clip('jump', 1.75, lambda p: (lambda P: (fins(P, 16+10*sn(p, 0, 2), 8), P)[1])({**swim(p, 1.7, 2), 'head': Q(Rq(X_, 10*np.sin(pi*p)), Rq(Y_, 9*sn(p, .42, 2)))}))]
if ID == 'delfin':
    def swim(p, k=1., b=0):
        P = {'body': (Rq(X_, 4*k*sn(p, .25)+b*.2), V(0, .03*k*sn(p), 0)), 'head': Rq(X_, 5*k*sn(p, .45)-b*.5), 'tail': Rq(X_, 9*k*sn(p, 0)+b*.5), 'tail_2': Rq(X_, 14*k*sn(p, -.13)+b*.6), 'tail_3': Rq(X_, 22*k*sn(p, -.27)+b*.6)}; fins(P, -5+6*sn(p, .2), 0); return P
    C = [Clip('swim', 1.1, swim), Clip('jump', 1.4, lambda p: swim(p, .8, 16))]
if ID == 'tortuga':
    def swim(p):
        d = kf(p, (0, 24), (.34, -34), (.42, -36), (1, 24)); tw = kf(p, (0, 0), (.12, 16), (.34, 10), (.5, -14), (.85, -8), (1, 0)); P = {'body': (Q(Rq(X_, 3*sn(p, -.12))), V(0, .025*sn(p, -.3), 0)), 'neck': Rq(X_, -3*sn(p, -.05)), 'head': Q(Rq(Y_, 7*sn(p, .1)), Rq(X_, 4*sn(p, -.2)))}; fins(P, d, tw, kf(p, (0, 10), (.34, -14), (1, 10))); fins(P, 8*sn(p, .3), 0, 6*sn(p, .5), 'pata_'); return P
    C = [Clip('swim', 2.6, swim)]
im = Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8)); im.save(OUT.replace('.glb', '_atlas.png'))
print(glb(OUT, [(ID, M, 0)], [im], rig, C, 88, [{'name': ID, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': {'tortuga': .7}.get(ID, .38)}}]))
