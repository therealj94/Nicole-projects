"""Mototaxi rojo de Beto. Medido sobre ref/mototaxi.webp (tres vistas): X = px desde el centro, py = alto en la foto, zp = px de la vista de lado.
Metros, frente a -Z, origen en el piso entre las ruedas. Todo va en un esqueleto: ruedas, manubrio, chasis con suspensión, toldo, espejos y salpicaduras."""
from base import *
R_ = sheet(D+'/ref/mototaxi.webp'); kp = R_.shape[1]/2576; S = .00221; ALZA = .24; TAM = 1024
def Yp(py): t = np.clip((770-np.asarray(py, float))/190, 0, 1); return (1178-np.asarray(py, float))*S + ALZA*t*t*(3-2*t)
def W(X, py, zp): return V(X*S, float(Yp(py)), (zp-1290)*S)
A = Atlas(TAM); crop = lambda x0, y0, x1, y1: R_[int(y0*kp):int(y1*kp), int(x0*kp):int(x1*kp)]
REG = {'tras': (80, 745, 688, 1125, 0, 0, 544, 340), 'lado': (866, 396, 1874, 1084, 0, 340, 640, 436), 'fren': (1985, 440, 2445, 1084, 640, 340, 312, 436), 'toldt': (100, 398, 666, 782, 544, 0, 408, 276)}
for n, (x0, y0, x1, y1, ax, ay, w, h) in REG.items():
    A.put(n, crop(x0, y0, x1, y1), ax, ay, w, h, .30, 1.2)
def pj(n, px, py): x0, y0, x1, y1, ax, ay, w, h = REG[n]; return ((ax+np.clip((px-x0)/(x1-x0), .004, .996)*w)/TAM, (ay+np.clip((py-y0)/(y1-y0), .004, .996)*h)/TAM)
# rugosidad: rojo brillante, lona y hule opacos
for n, (x0, y0, x1, y1, ax, ay, w, h) in REG.items():
    q = A.a[ay:ay+h, ax:ax+w]; rojo = gaussian_filter(((q[..., 0]-q[..., 1]) > 70).astype(float), 1.2); A.r[ay:ay+h, ax:ax+w] = .60-.28*rojo; 
    q[...] = q*(1-rojo[..., None])+rojo[..., None]*(q*V(1.0, .62, .60))                    # la foto trae velo gris; el rojo queda más profundo
A.put('rueda', crop(752, 988, 938, 1176), 0, 776, 160, 160, .8, 1.3); q = A.a[776:936, :160]; y, x = np.mgrid[0:160, 0:160]; g = np.hypot(x-79.5, y-79.5)/80; q[...] = np.where((g > .985)[..., None], V(38, 37, 36), q)
A.put('banda', t2(0, 1)*.85, 160, 776, 96, 192, .88, 1.5); A.put('vinilo', (tl(0, 0)-gaussian_filter(tl(0, 0), (60, 60, 0)))*1.1+V(116, 104, 98), 256, 776, 192, 160, .55, .8); A.put('asiento', tl(3, 1)*V(.72, .62, .66), 448, 776, 160, 160, .42, 1.)
A.put('rojo', gaussian_filter(crop(2040, 880, 2130, 960), (3, 3, 0))*V(1.0, .62, .60), 608, 776, 96, 96, .32, .6); A.put('negro', plano(30, 29, 29)+ruido(64, 1.5, 2)[..., None]*3, 608, 872, 64, 64, .62); A.put('cromo', plano(150, 152, 154), 672, 872, 32, 32, .22); A.put('hierro', t2(2, 1)*V(.55, .55, .56)+18, 704, 776, 96, 96, .7); A.put('goma', plano(24, 24, 24)+ruido(64, 1., 7)[..., None]*4, 704, 872, 64, 64, .85)
A.put('faro', crop(2182, 904, 2246, 968), 800, 776, 96, 96, .12); A.put('piso', plano(46, 38, 36)+((np.mgrid[0:64, 0:64][0] % 8) < 4)[..., None]*V(14, 12, 12), 896, 776, 64, 64, .8); A.put('madera', seam(t2(0, 0)[70:180]), 256, 936, 256, 40, .8); A.put('cuerda', cv2.warpAffine(np.clip(t2(3, 1), 0, 255).astype(np.uint8), cv2.getRotationMatrix2D((164, 185), -31, 2.0), (328, 370))[120:250, 20:300], 512, 936, 96, 32, .9); A.put('laton', plano(176, 138, 62), 672, 904, 32, 32, .25); A.put('espejo', np.linspace(1, .55, 32)[:, None, None]*V(196, 206, 210)+np.zeros((32, 32, 3)), 896, 840, 48, 48, .05, 0); A.put('ambar', crop(905, 762, 965, 786), 608, 936, 64, 24, .15); A.put('tubo', plano(26, 26, 28), 952, 0, 64, 64, .35); A.put('tusa', (lambda g: V(214, 182, 122)*(1+.10*np.sin(g*2.1)+.07*np.sin(g*.7+1))[..., None]*np.linspace(.78, 1.12, 64)[:, None, None])(np.mgrid[0:64, 0:64][1]), 952, 64, 64, 64, .75)
for i, c in enumerate(((196, 34, 40), (232, 176, 40), (36, 78, 170))): A.put('lana%d' % i, V(*c)*(1+.16*np.sin((np.mgrid[0:32, 0:32][0]+np.mgrid[0:32, 0:32][1])*1.2))[..., None], 952+i*22, 128, 20, 48, .95)
# ---------- esqueleto ----------
NOTA = 'Esqueleto: girar rueda_f/rueda_r/rueda_l en X (radio .205 m), direccion y manubrio en Y (mismo angulo), chasis para suspension e inclinacion; asiento lleva a cop_colmillin. Clips en bucle: ralenti, manejar (2 vueltas de rueda = 2.58 m por segundo: ajustar timeScale a la velocidad), curva_izq/der, derrape_izq/der. Una vez: salto 1.2 (la altura la pone el motor), choque 1.1, charco .7 (agua de las llantas), bocina 1.0. LIMPIO: ocultar lodo y gotas. MOJADO: mostrar gotas y aplicar mojado a pintura, resto y toldo. LODO: mostrar el nodo lodo y bajar alphaTest del material lodo de 1 (nada) a .28 (embarrado); crece de abajo hacia arriba. luz_faro (hueso) = punto y rumbo -Z para un SpotLight; frenar = emissiveIntensity de luz_cola x8.'
rig = Rig(); b = rig.bone; WF = V(0, .205, (845-1290)*S); WR = V(.565, .205, (1695-1290)*S)
b('raiz', (0, 0, 0)); b('chasis', (0, .42, .25), 'raiz'); b('direccion', WF+V(0, .34, .10), 'raiz'); b('rueda_f', WF, 'direccion'); b('manubrio', (0, .98, -.52), 'chasis'); b('eje', (0, .205, WR[2]), 'raiz')
for s, n in ((1, 'r'), (-1, 'l')): b('rueda_'+n, WR*V(s, 1, 1), 'eje'); b('faldon_'+n, (s*.55, .335, 1.16), 'chasis'); b('espejo_'+n, (s*.50, 1.44, -.62), 'chasis')
b('bocina', (-.47, 1.04, -.40), 'manubrio'); b('toldo', (0, 1.55, .1), 'chasis'); b('toldo_f', (0, 1.8, -.30), 'toldo'); b('toldo_m', (0, 1.88, .15), 'toldo'); b('toldo_t', (0, 1.88, .68), 'toldo'); b('tusas', (.17, 1.115, -.955), 'chasis'); b('trenza_r', (.475, 1.36, -.60), 'chasis'); b('trenza_l', (-.475, 1.36, -.60), 'chasis'); b('puerta', (0, .62, 1.2), 'chasis')
for n, p in (('salp_r', (.565, 0, WR[2]+.05)), ('salp_l', (-.565, 0, WR[2]+.05)), ('salp_f', (0, 0, WF[2]))): b(n, p, 'raiz')
b('asiento', (0, .76, -.13), 'chasis'); b('luz_faro', (0, .56, -1.17), 'chasis')
M = Mesh(); T = Mesh(); PIN, RES, VID, COL, FAR = 0, 1, 2, 3, 4
def placa(m, P, conv, uvf, w, flip=False, mat=0, uvd=None):
    """rejilla de puntos en px -> malla"""
    P = np.asarray(P, float); a, k = P.shape[:2]; v, _, f = grid(np.array([[conv(*p) for p in r] for r in P])); u = np.array([(uvd or uvf)(*p) for r in P for p in r]); f = f[:, ::-1] if flip else f; m.add(v, u, f, w, mat=mat); return v, f
sg = lambda v, f, d: f if np.einsum('ij,j->', np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), V(*d)) > 0 else f[:, ::-1]
def malla(m, G, U, d, w, mat): G = np.asarray(G); v, _, f = grid(G); f = sg(v, f, d); U = np.asarray(U, float).reshape(-1, 2); m.add(v, U, f, w, mat=mat); return v, f
uT = lambda X, py, zp: pj('tras', 383+X, py); uL = lambda X, py, zp: pj('lado', min(zp, 1822), py); uF = lambda X, py, zp: pj('fren', 2215-X, py); uC = lambda X, py, zp: pj('toldt', 383+X, py)
# ---------- caja trasera: laterales, esquinas redondas y tapa del motor ----------
def zt(py): return 1832+3*np.sin((py-768)/267*pi)                   # leve panza
filas = [768, 790, 830, 880, 930, 985, 1010, 1035]; w0 = lambda py: 274+2*np.sin((py-768)/267*pi)
for s in (1, -1):                                                    # esquina: de lado a atrás, radio 26 px
    for a0, a1, uf in ((0, 45, uL), (45, 90, uT)):
        P = [[(s*(w0(py)-26+26*np.cos(np.radians(a))), py, zt(py)-26+26*np.sin(np.radians(a))) for a in np.linspace(a0, a1, 4)] for py in filas]; malla(M, [[W(*p) for p in r] for r in P], [uf(*p) for r in P for p in r], (s, 0, 1), 'chasis', PIN)
xs = np.linspace(-1, 1, 9); P = [[(x*(w0(py)-7.6), py, zt(py)-7.6+7.6*(1-abs(x)**6)) for x in xs] for py in filas]; malla(M, [[W(*p) for p in r] for r in P], [uT(*p) for r in P for p in r], (0, 0, 1), 'chasis', PIN)
# laterales recortados (vista de lado), con canto hacia adentro
LAD = [(1806, 768), (1806, 1035), (1822, 1035), (1814, 985), (1796, 945), (1768, 922), (1728, 911), (1680, 911), (1640, 922), (1606, 945), (1584, 985), (1572, 1035), (1520, 1046), (1345, 1046), (1328, 1062), (1090, 1062), (1062, 1040), (1052, 1022), (1250, 1024), (1270, 1012), (1270, 895), (1312, 893), (1316, 806), (1338, 806), (1342, 960), (1352, 995), (1372, 1008), (1440, 1010), (1466, 992), (1486, 945), (1502, 860), (1514, 812), (1538, 786), (1570, 768)]
LAD = [p for p in LAD if p != (1822, 1035)]; LAD[1] = (1806, 1035); F_ = orejas(LAD)
for s in (1, -1):
    P = np.array([W(s*(274 if zp >= 1312 else 230), py, zp) for zp, py in LAD]); M.add(P, [uL(0, min(py, 1036), zp) for zp, py in LAD], sg(P, F_, (s, 0, 0)), 'chasis', mat=PIN)
    I = P-V(s*.05, 0, 0); n = len(P); M.add(I, [A.sub('rojo', .1, .1, .9, .9)[:2]]*n, sg(I, F_, (-s, 0, 0)), 'chasis', n=np.tile(V(-s, 0, 0), (n, 1)), mat=PIN)
    G = np.array([P[list(range(n))+[0]], I[list(range(n))+[0]]]); v, _, f = grid(G); C_ = P.mean(0); a = A.UV['rojo']; u = np.array([(a[0]+(a[2]-a[0])*(.1+.8*((i*.37) % 1)), a[1]+(a[3]-a[1])*(.2+.5*j)) for j in range(2) for i in range(n+1)]); vv = v[f.ravel()]; M.add(vv, u[f.ravel()], np.arange(len(vv)).reshape(-1, 3), 'chasis', mat=PIN)
    # guardafango abombado
    c = (1695, 1087); an = np.radians(np.linspace(14, 172, 15)); sec = [(98, 271), (100, 287), (112, 297), (138, 293), (166, 283), (176, 271)]
    P = [[(s*X, c[1]-r*np.sin(t), c[0]+r*np.cos(t)*(1.0 if np.cos(t) < 0 else .98)) for r, X in sec] for t in an]; P = [[(X, min(py, 1040), zp) for X, py, zp in r] for r in P]; v, f = malla(M, [[W(*p) for p in r] for r in P], [uL(0, py, zp) for r in P for X, py, zp in r], (s, .6, 0), 'chasis', PIN)
    P = np.array([[W(s*X, c[1]-98*np.sin(t), c[0]+98*np.cos(t)) for X in (286, 180)] for t in an]); malla(M, P, [A.sub('negro', .5, .5)[:2]]*(len(an)*2), (0, -1, 0), 'chasis', RES)
# defensa trasera
caja(M, W(0, 1008, 1850), (1.31, .092, .075), A.sub('rojo', .1, .2, .9, .6), 'chasis', mat=PIN)
P = [[(X, py, 1868.5) for X in np.linspace(-296, 296, 9)] for py in (987, 1029)]; malla(M, [[W(*p) for p in r] for r in P], [uT(*p) for r in P for p in r], (0, 0, 1), 'chasis', PIN)
for s in (1, -1): caja(M, W(s*296, 1008, 1815), (.03, .088, .15), A.sub('rojo', .1, .2, .9, .6), 'chasis', mat=PIN)
# luces de cola en relieve
for s in (1, -1):
    x0, x1 = (156, 202) if s < 0 else (565, 611); X0, X1 = x0-383, x1-383; P = [[(X0+(X1-X0)*a, py, 1834+z*18) for a, z in ((0, 0), (0, .8), (.14, 1), (.86, 1), (1, .8), (1, 0))] for py in (832, 860, 886, 918)]; malla(M, [[W(*p) for p in r] for r in P], [uT(*p) for r in P for p in r], (0, 0, 1), 'chasis', COL)
    for py, d in ((832, 1), (918, -1)): malla(M, [[W(X0, py, 1830), W(X1, py, 1830)], [W(X0, py, 1851), W(X1, py, 1851)]], [uT((X0+X1)/2, 855 if d > 0 else 912, 0)]*4, (0, d, 0), 'chasis', COL)
# bajos: faldones, escape, eje, piso
for s, n in ((1, 'r'), (-1, 'l')): 
    P = [[(X, py, 1816) for X in (s*193, s*298)] for py in (1034, 1118)]; malla(M, [[W(*p) for p in r] for r in P], [A.sub('goma', .2+.5*j, .2+.5*i)[:2] for i in range(2) for j in range(2)], (0, 0, 1), [{'chasis': 1.}]*2+[{'faldon_'+n: 1.}]*2, RES)
    tubo(M, [(s*.12, .30, .92), (s*.50, .21, WR[2])], .024, A.UV['hierro'], [{'eje': 1}]*0 or 'eje', 6, RES); tubo(M, [(s*.40, .24, WR[2]), (s*.40, .55, WR[2]+.03)], .032, A.UV['negro'], 'eje', 7, RES)
tubo(M, [W(-85, 1078, 1770), W(105, 1078, 1770)], .042, A.UV['hierro'], 'chasis', 9, RES); tubo(M, [W(105, 1078, 1770), W(130, 1070, 1790), W(136, 1062, 1835)], .017, A.UV['hierro'], 'chasis', 6, RES)
caja(M, (0, .30, .16), (1.06, .03, 1.15), A.sub('piso'), 'chasis', mat=RES); caja(M, (0, .33, .95), (1.0, .10, .45), A.sub('negro'), 'chasis', mat=RES); caja(M, (0, .31, -.56), (.80, .03, .36), A.sub('piso'), 'chasis', mat=RES); caja(M, (0, .74, 1.0), (1.14, .03, .40), A.sub('rojo', .1, .1, .9, .5), 'chasis', mat=PIN)
# interior: banca trasera baja (para ver a quien maneja), cofre y asiento del chofer
cu = A.UV['asiento']
def cojin(c, s, R=np.eye(3), n=3):
    """cojín abombado"""
    for ax in range(3):
        for d in (1, -1):
            o1, o2 = (ax+1) % 3, (ax+2) % 3; g = np.linspace(-1, 1, 5); P = np.zeros((5, 5, 3))
            for i, a in enumerate(g):
                for j, q in enumerate(g): p = np.zeros(3); p[ax] = d; p[o1] = a; p[o2] = q; p = p/np.linalg.norm(p, 7); P[i, j] = V(*c)+R @ (p*V(*s)/2)
            lg = o1 if s[o1] > s[o2] else o2; u = [(cu[0]+(cu[2]-cu[0])*(.5+.48*(q if lg == o2 else a)), cu[1]+(cu[3]-cu[1])*(.5+.30*(a if lg == o2 else q))) for a in g for q in g]; malla(M, P, u, R @ (np.eye(3)[ax]*d), 'chasis', RES)
cojin((0, .72, .52), (1.02, .15, .40)); cojin((0, .82, .80), (1.02, .22, .12), rx(np.radians(-12))); caja(M, (0, .48, .56), (1.02, .34, .34), A.sub('rojo', .1, .1, .9, .5), 'chasis', mat=PIN)
cojin((0, .705, -.13), (.66, .13, .40)); caja(M, (0, .47, -.13), (.54, .36, .30), A.sub('asiento', .1, .1, .5, .4), 'chasis', mat=RES)
# cajoncito de madera con pedales: así alcanzan las garras
caja(M, (0, .675, -.42), (.40, .028, .15), A.sub('madera', 0, 0, .6, .6), 'chasis', rx(np.radians(6)), RES); caja(M, (0, .50, -.485), (.38, .33, .02), A.sub('madera', 0, 0, 1, 1), 'chasis', mat=RES)
for s in (1, -1): caja(M, (s*.185, .50, -.42), (.022, .33, .13), A.sub('madera', 0, .5, .8, 1), 'chasis', mat=RES); tubo(M, [(s*.105-.045, .70, -.45), (s*.105+.045, .70, -.45)], .013, A.UV['goma'], 'chasis', 6, RES)
tubo(M, [(-.197, .58, -.50), (-.197, .58, -.34), (.197, .58, -.34), (.197, .58, -.50)], .009, A.UV['cuerda'], 'chasis', 5, RES)
# ---------- cabina ----------
ZF = [(1072, 1046), (1050, 996), (1020, 962), (980, 936), (930, 914), (870, 893), (800, 882), (745, 878), (690, 900), (682, 903), (590, 953), (500, 1008), (490, 1014), (455, 1036), (440, 1062)]; WC = [(1072, 128), (1050, 190), (1020, 212), (980, 218), (930, 219), (870, 219), (800, 219), (745, 220), (690, 214), (682, 213), (590, 200), (500, 186), (490, 184), (455, 172), (440, 150)]; ZB = [(1072, 1062), (1050, 1056), (1020, 1052), (745, 1050), (690, 1052), (490, 1070), (455, 1078), (440, 1084)]
it = lambda T_, py: float(np.interp(py, [p[0] for p in T_][::-1], [p[1] for p in T_][::-1]))
def plan(py, t):
    """t -1..1: del borde de atrás de un lado al otro, pasando por el frente"""
    w, zf, zb = it(WC, py), it(ZF, py), it(ZB, py); a = t*pi/2; e = .42 if 500 < py < 690 else .52; return (w*np.sign(t)*abs(np.sin(a))**e, py, zb-(zb-zf)*np.cos(a)**.62 if abs(t) < 1 else zb)
ts = np.array([-1, -.93, -.82, -.68, -.52, -.34, -.16, 0, .16, .34, .52, .68, .82, .93, 1]); fl = [p[0] for p in ZF]; G = np.array([[W(*plan(py, t)) for t in ts] for py in fl]); v, _, f = grid(G); f = orient(v, f, np.array([W(0, py, 1055) for py in fl])); vn = normals(v, f); pl = np.array([plan(py, t) for py in fl for t in ts]); nc = len(ts)
def caras(sel, uf, mat, off=0.):
    q, inv_ = np.unique(f[sel], return_inverse=True)
    if len(q): M.add(v[q]+vn[q]*off, [uf(*pl[i]) for i in q], inv_.reshape(-1, 3), 'chasis', n=vn[q], mat=mat)
fila = np.min(f, 1)//nc; col = np.min(f % nc, 1); vid = (fila >= 9) & (fila <= 10) & (col >= 2) & (col <= 11); lad = (col < 2) | (col > 11)
caras(~vid & ~lad, uF, PIN); caras(~vid & lad, uL, PIN)
def uv_v(X, py, zp): a = A.UV['espejo']; return (a[0]+(a[2]-a[0])*.5, a[1]+(a[3]-a[1])*np.clip((py-490)/200, .05, .95))
caras(vid, uv_v, VID)
q, inv_ = np.unique(f[~vid], return_inverse=True); a = A.UV['negro']; M.add(v[q]-vn[q]*.012, [(.5*(a[0]+a[2]), .5*(a[1]+a[3]))]*len(q), inv_.reshape(-1, 3)[:, ::-1], 'chasis', n=-vn[q], mat=RES)
for s in (0, 1):                                                       # empaque del parabrisas y canto de la cabina
    pass
mar = [plan(682, t) for t in ts[2:13]]+[plan(590, ts[12]), plan(500, ts[12])]+[plan(500, t) for t in ts[2:13][::-1]]+[plan(590, ts[2]), plan(682, ts[2])]; tubo(M, [W(*p)+V(0, 0, -.004) for p in mar], .013, A.UV['goma'], 'chasis', 5, RES, cap=False)
for s in (1, -1): tubo(M, [W(*plan(py, s))-V(s*.006, 0, 0) for py in (1050, 980, 860, 745, 690, 590, 490, 455)], .014, A.UV['goma'], 'chasis', 5, RES); tubo(M, [W(s*90, 684, 905)+V(0, 0, .0), W(s*82, 590, 955), W(s*76, 499, 1008)], .008, A.UV['goma'], 'chasis', 4, RES)
P = [[plan(700, t) for t in ts], [(p[0], 700, 1050) for p in [plan(700, t) for t in ts]]]; malla(M, [[W(*p) for p in r] for r in P], [A.sub('negro', .5, .5)[:2]]*30, (0, 1, 0), 'chasis', RES); P = [[(X, py, 1052-(py > 700)*28) for X in np.linspace(-210, 210, 5)] for py in (700, 760, 800)]; malla(M, [[W(*p) for p in r] for r in P], [A.sub('negro', .3, .3)[:2]]*15, (0, 0, 1), 'chasis', RES)
giro(M, [(0, 0), (.075, 0), (.08, .02), (.065, .03), (0, .03)], W(0, 722, 1040), A.sub('espejo'), 'chasis', (0, .5, 1), 14, RES)
tubo(M, [W(-30, 682, 900)+V(0, .01, -.01), W(52, 590, 948)+V(0, .02, -.012)], .006, A.UV['goma'], 'chasis', 4, RES)
# faro y horquilla
FC = W(0, 934, 800); giro(M, [(.0, 0), (.040, .012), (.066, .055), (.074, .12), (.074, .165), (.068, .172)], FC+V(0, .0, .12), A.sub('negro'), 'direccion', (0, -.04, -1), 14, RES); c_ = FC+V(0, -.006, -.05); a = A.UV['faro']; th = np.linspace(0, 2*pi, 17)
giro(M, [(.066, 0), (.045, .014), (0, .02)], c_, A.UV['faro'], 'direccion', (0, -.04, -1), 16, FAR, disco=True); rig.pos['luz_faro'] = c_
for s in (1, -1): tubo(M, [WF+V(s*.085, 0, 0), WF+V(s*.085, .22, .07), WF+V(s*.05, .36, .11)], .018, A.UV['hierro'], 'direccion', 6, RES)
tubo(M, [WF+V(0, .34, .10), WF+V(0, .50, .16)], .04, A.UV['negro'], 'direccion', 8, RES)
an = np.radians(np.linspace(148, 2, 13)); sec = [(1.0, -.128), (1.10, -.125), (1.19, -.085), (1.225, 0), (1.19, .085), (1.10, .125), (1.0, .128)]; P = np.array([[WF+V(x, .222*r*np.sin(t), .235*r*np.cos(t)*(1 if np.cos(t) > 0 else .95)) for r, x in sec] for t in an]); malla(M, P, [A.sub('rojo', .15+.7*i/12, .1+.8*j/6)[:2] for i in range(13) for j in range(7)], (0, 1, 0), 'direccion', PIN); malla(M, P*.985+WF*.015, [A.sub('negro', .5, .5)[:2]]*(13*7), (0, -1, 0), 'direccion', RES)
P = np.array([[WF+V(x, y_, z_) for x in (-.10, .10)] for y_, z_ in ((.02, .225), (-.11, .265))]); malla(M, P, [A.sub('goma', .5, .5)[:2]]*4, (0, 0, 1), 'direccion', RES)
# ruedas: cara con foto, banda con dibujo
pf = [(.0, .030), (.075, .030), (.105, .048), (.118, .060), (.165, .066), (.190, .058), (.203, .040), (.205, 0), (.203, -.040), (.190, -.058), (.165, -.066), (.118, -.060), (.105, -.048), (.075, -.030), (0, -.030)]; NK = 20
def rueda(c, h):
    c = V(*c); a = A.UV['rueda']; B_ = A.UV['banda']; P = np.array([[c+V(x, r*np.cos(t), r*np.sin(t)) for r, x in pf] for t in np.linspace(0, 2*pi, NK+1)]); v, _, f = grid(P); f = orient(v, f, np.array([c+V(0, .15*np.cos(t), .15*np.sin(t)) for t in np.linspace(0, 2*pi, 25)])); vn = normals(v, f); np_ = len(pf); h_ = f % np_; bd = (h_.min(1) >= 6) & (h_.max(1) <= 8)
    # los discos del centro miran hacia afuera
    fc = v[f].mean(1); nn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); mal = (~bd) & (nn[:, 0]*np.sign(fc[:, 0]-c[0]) < 0); f[mal] = f[mal][:, ::-1]; vn = normals(v, f)
    us = np.array([((a[0]+a[2])/2+(a[2]-a[0])*.492*r/.205*np.sin(2*pi*q/NK), (a[1]+a[3])/2-(a[3]-a[1])*.492*r/.205*np.cos(2*pi*q/NK)) for q in range(NK+1) for r, x in pf]); ub = np.array([(B_[0]+(B_[2]-B_[0])*np.clip(.5+x/.085, 0, 1), B_[1]+(B_[3]-B_[1])*abs((q/NK*4) % 2-1)) for q in range(NK+1) for r, x in pf])
    for s_, uu in ((bd, ub), (~bd, us)): g, i_ = np.unique(f[s_], return_inverse=True); M.add(v[g], uu[g], i_.reshape(-1, 3), h, n=vn[g], mat=RES)
rueda(WF, 'rueda_f'); rueda(WR, 'rueda_r'); rueda(WR*V(-1, 1, 1), 'rueda_l')
# ---------- manubrio, bocina de perilla y espejos ----------
MC = rig.pos['manubrio']; GR = V(.40, 1.02, -.44)
tubo(M, [MC+V(0, -.40, -.14), MC], .022, A.UV['tubo'], 'manubrio', 8, RES)
tubo(M, [GR*V(-1, 1, 1)+V(.02, 0, 0), V(-.24, 1.0, -.50), MC, V(.24, 1.0, -.50), GR-V(.02, 0, 0)], .014, A.UV['tubo'], 'manubrio', 7, RES); giro(M, [(0, -.05), (.07, -.05), (.085, 0), (.06, .045), (0, .05)], MC+V(0, .02, -.03), A.sub('negro'), 'manubrio', (0, 1, .4), 12, RES)
for s in (1, -1):
    a_ = GR*V(s, 1, 1); o = nrm(V(s*.16, .02, .06)); tubo(M, [a_-o*.075, a_-o*.06, a_, a_+o*.06, a_+o*.075], [.022, .019, .020, .019, .024], A.UV['goma'], 'manubrio', 8, RES); tubo(M, [a_-o*.07+V(0, -.004, -.03), a_+V(0, -.012, -.055), a_+o*.05+V(0, -.008, -.05)], .007, A.UV['cromo'], 'manubrio', 5, RES)
giro(M, [(.012, 0), (.014, .10), (.022, .15), (.05, .19), (.056, .195), (.046, .19), (.01, .14)], (-.30, 1.03, -.49), A.sub('laton'), 'manubrio', (0, .06, -1), 12, RES); giro(M, [(0, 0), (.022, .006), (.034, .03), (.030, .06), (.012, .08)], (-.30, 1.03, -.40), A.sub('goma'), 'bocina', (0, .02, -1), 10, RES); rig.pos['bocina'] = V(-.30, 1.03, -.43)
for s, n in ((1, 'r'), (-1, 'l')):
    c = rig.pos['espejo_'+n]; tubo(M, [W(s*212, 600, 1050), c+V(-s*.02, -.10, .02), c], .008, A.UV['tubo'], 'chasis', 5, RES); d = nrm(V(-s*.30, -.04, 1)); giro(M, [(0, -.045), (.045, -.035), (.068, -.004), (.066, .004)], c, A.sub('negro'), 'espejo_'+n, d, 14, RES); giro(M, [(.062, .003), (0, .005)], c, A.UV['espejo'], 'espejo_'+n, d, 14, FAR+1, disco=True)
# ---------- toldo ----------
EST = [(1063, 512, 440, 0), (1130, 508, 430, .1), (1230, 503, 420, .1), (1335, 499, 413, 0), (1440, 500, 408, .1), (1545, 504, 405, 0), (1640, 508, 411, .1), (1712, 512, 420, 0), (1772, 508, 438, 0), (1808, 503, 460, 0), (1814, 502, 484, 0)]
wt = lambda zp: float(np.interp(zp, [1063, 1300, 1600, 1812], [236, 256, 268, 268]))
def seccion(zp, ye, yt, hu, k=17):
    """de un borde al otro: caída de lado, hombro redondo y techo casi plano"""
    w = wt(zp); r = []; H_ = ye-yt
    for a in np.linspace(-1, 1, k):
        b_ = abs(a); 
        if b_ > .74: t = (1-b_)/.26; X = w-t*w*.02; py = ye-t*H_*.36
        else: t = b_/.74*pi/2; X = w*.98*np.sin(t)**.80; py = ye-H_*.36-H_*.64*np.cos(t)**.72
        r.append((np.sign(a)*X, py+hu*30*(1-b_**2)*.5, zp))
    return r
def wtoldo(z, y): return {'toldo': 1.} if y < 1.76 else (lambda a, b_, c: {'toldo': .25, 'toldo_f': .75*a, 'toldo_m': .75*b_, 'toldo_t': .75*c})(*(lambda t: (max(0, 1-2*t), 1-abs(2*t-1), max(0, 2*t-1)))(np.clip((z+.5)/1.45, 0, 1)))
Pt = [seccion(*e) for e in EST]; G = np.array([[W(*p) for p in r] for r in Pt]); v, _, f = grid(G); f = sg(v, f, (0, 1, 0)); vn = normals(v, f); nk = len(Pt[0]); a = A.UV['vinilo']; pp = np.array([p for r in Pt for p in r]); w_ = [wtoldo(p[2], p[1]) for p in v]
lado_ = np.array([np.all(abs(pp[t][:, 0]) > .955*np.array([wt(z) for z in pp[t][:, 2]])) for t in f]); atr = np.min(f, 1)//nk >= 7
fd = lambda x: 1-abs((x % 2)-1)
UU = {0: np.array([(a[0]+(a[2]-a[0])*fd(p[0]*.8+.5), a[1]+(a[3]-a[1])*fd(p[2]*.9+.2)) for p in v]), 1: np.array([uL(*p) for p in pp]), 2: np.array([uC(*p) for p in pp])}
for k_, sel in ((1, lado_ & ~atr), (0, ~lado_ | atr)): q, i_ = np.unique(f[sel], return_inverse=True); T.add(v[q], UU[k_][q], i_.reshape(-1, 3), [w_[i] for i in q], n=vn[q], mat=RES)
T.add(v-vn*.012, UU[0], f[:, ::-1], w_, n=-vn, mat=RES+5)
for i in (3, 5, 7): tubo(T, [p+n_*.003 for p, n_ in zip(G[i], vn.reshape(len(EST), nk, 3)[i])], .006, A.UV['vinilo'], [wtoldo(G[i][min(max(j-1, 0), nk-1) if 0 else min(j, nk-1)][2], G[i][min(j, nk-1)][1]) for j in [0]+list(range(nk))+[nk-1] for _ in range(5)], 4, RES)   # costuras
# postes rojos y travesaños: cabina abierta, para que se vea quien maneja
for s in (1, -1):
    for zp, py in ((1322, 808), (1560, 772), (1796, 772)): tubo(M, [W(s*264, py, zp), W(s*262, 640, zp+1), W(s*254, 508, zp-4)], .0145, A.UV['rojo'], 'chasis', 7, PIN); giro(M, [(.026, 0), (.024, .012), (.015, .016)], W(s*264, py-1, zp), A.sub('rojo'), 'chasis', k=8, mat=PIN)
    tubo(M, [W(s*254, 506, 1090), W(s*256, 502, 1330), W(s*256, 503, 1560), W(s*254, 508, 1800)], .012, A.UV['rojo'], 'chasis', 6, PIN)
for zp in (1322, 1560, 1770): tubo(M, [W(-254, 506, zp-4), W(-222, 474, zp-4), W(-110, 450, zp-4), W(110, 450, zp-4), W(222, 474, zp-4), W(254, 506, zp-4)], .011, A.UV['rojo'], 'chasis', 6, PIN)
# labio enrollado de la caja, con remaches
lab = [(s_*272, 766, z_) for s_, z_ in ((1, 1572), (1, 1700), (1, 1800))]+[(262, 766, 1824), (244, 766, 1832), (0, 766, 1833), (-244, 766, 1832), (-262, 766, 1824)]+[(-272, 766, z_) for z_ in (1800, 1700, 1572)]; tubo(M, [W(*p) for p in lab], .013, A.UV['rojo'], 'chasis', 7, PIN)
for X in np.linspace(-225, 225, 6): giro(M, [(.009, 0), (.007, .005), (0, .007)], W(X, 779, 1834), A.sub('hierro', .4, .4, .6, .6), 'chasis', (0, 0, 1), 6, RES)
# ramo de tusas en el parabrisas y trencita de lana en el espejo
rg = np.random.default_rng(3); TC = rig.pos['tusas']; ej = nrm(V(-.80, -.30, -.25))
for i in range(20):
    l = nrm(-ej+V(*rg.normal(0, .42, 3))*V(1, 1, .55)+V(0, .25, -.15)); L = rg.uniform(.11, .19); up_ = nrm(np.cross(l, V(*rg.normal(size=3)))); sd = np.cross(l, up_); G = np.array([[TC+l*L*t+sd*q*(.020*np.sin(np.pi*min(1, t*.8+.2))**.7)*(1-.0*t)+up_*(.030*t*t*rg.uniform(.9, 1.1)*(-1)**i-.006*(1-abs(q))) for q in (-1, 0, 1)] for t in np.linspace(0, 1, 5)]); v, u, f = grid(G, A.UV['tusa']); T.add(v, u, f, 'tusas', mat=RES)
for i in range(7): o = V(*rg.normal(0, .010, 3)); tubo(T, [TC+o*.5, TC+ej*.06+o*.7, TC+ej*.13+o*1.6], .0065, A.UV['tusa'], 'tusas', 4, RES)
giro(T, [(.026, -.012), (.029, 0), (.026, .012)], TC+ej*.035, A.UV['cuerda'], 'tusas', ej, 8, RES)
for s, n in ((1, 'r'), (-1, 'l')):
    B_ = rig.pos['trenza_'+n]
    for h, nm in enumerate(('lana0', 'lana1', 'lana2')): tubo(T, [B_+V(.011*np.sin(t*2*pi*3+h*2*pi/3), -.21*t, .011*np.sin(2*(t*2*pi*3+h*2*pi/3))*.6) for t in np.linspace(0, 1, 19)], .0085, A.UV[nm], 'trenza_'+n, 5, RES)
    giro(T, [(.014, -.012), (.016, 0), (.014, .012)], B_-V(0, .215, 0), A.UV['cuerda'], 'trenza_'+n, k=7, mat=RES)
    for i in range(9): a_ = i*.7; tubo(T, [B_-V(0, .22, 0), B_+V(.012*np.cos(a_), -.255, .012*np.sin(a_)), B_+V(.020*np.cos(a_), -.29-.01*(i % 3), .020*np.sin(a_))], .004, A.UV['lana%d' % (i % 3)], 'trenza_'+n, 3, RES)
MATN = ['pintura', 'resto', 'vidrio', 'luz_cola', 'luz_faro', 'espejo', 'toldo_dentro']
# ---------- cáscaras: lodo, gotas; abanicos de agua ----------
def cascara(m, sel, off, uvf, alfa, esc=1.):
    v, n, w, f = np.array(m.v), np.array(m.n), m.w, np.array(m.f); s = np.array([sel(v[t].mean(0), n[t].mean(0), m.mat[i], w[t[0]]) for i, t in enumerate(f)]); q, i_ = np.unique(f[s], return_inverse=True); o = Mesh(); o.add(v[q]+n[q]*off, [uvf(v[i], n[i]) for i in q], i_.reshape(-1, 3), [w[i] for i in q], n=n[q]); o.c = np.array([[1, 1, 1, alfa(v[i], n[i])] for i in q]); return o
tri = lambda e: (lambda p, n: (p[2]*e+.31, -p[1]*e) if abs(n[0]) > .6 else (p[0]*e, -p[1]*e) if abs(n[2]) > .55 else (p[0]*e, p[2]*e))
LO = cascara(M, lambda c, n, mt, w: mt in (0, 1, 3) and c[1] < 1.02 and 'chasis' in w | {} and not (abs(c[0]) < .56 and -.98 < c[2] < 1.16 and abs(n[0]) < .8 and c[2] > -.7) , .004, tri(1.7), lambda p, n: np.clip(1.12-1.05*np.clip((p[1]-.30)/.72, 0, 1)**.8, 0, 1))
LO2 = cascara(M, lambda c, n, mt, w: mt in (0, 1) and any(k.startswith(('rueda', 'faldon', 'direccion')) for k in w) and c[1] < .62, .0035, tri(2.1), lambda p, n: .92); b0 = len(LO.v); c0 = LO.c; LO.add(LO2.v, LO2.uv, LO2.f, LO2.w, n=LO2.n); LO.c = np.concatenate([c0, LO2.c])
GO = cascara(T, lambda c, n, mt, w: mt == RES and n[1] > -.2, .003, tri(3.1), lambda p, n: 1.); G2 = cascara(M, lambda c, n, mt, w: mt in (0, 2) and 'chasis' in w and c[1] > .40 and (c[2] > 1.15 or c[2] < -.45 or abs(c[0]) > .57), .003, tri(3.3), lambda p, n: .9); c0 = GO.c; GO.add(G2.v, G2.uv, G2.f, G2.w, n=G2.n); GO.c = np.concatenate([c0, G2.c])
AG = Mesh()
for n, s in (('salp_r', 1), ('salp_l', -1), ('salp_f', 0)):
    c = rig.pos[n]
    for k_, (yaw, op, L, H_) in enumerate(((s*62, 24, .62, .46), (s*28, 34, .52, .34), (s*100, 20, .40, .38)) if s else ((62, 28, .42, .28), (-62, 28, .42, .28))):
        R = ry(np.radians(yaw)); G = np.array([[c+R @ V(x*L*(1+.35*t), H_*t*1.0, .10+np.sin(np.radians(op+40*t))*H_*t*1.3-abs(x)**2*.10) for x in np.linspace(-.6, .6, 7)] for t in np.linspace(0, 1, 5)]); vv, uu, ff = grid(G, (0, .995, 1, .005)); AG.add(vv, uu, ff, n)
# ---------- animación (todas las ruedas dan vueltas enteras; el motor puede mover los huesos a mano) ----------
def clips():
    C = []; rad_ = Rq
    def base(p, vueltas=2, giro_=0., rol=0., cab=0., y=0., vib=1., viento=1., kk=1):
        """giro_: + izquierda (grados de la rueda); rol: inclinación del chasis; cab: cabeceo"""
        P = {}; q = rad_(X_, -360*vueltas*p); bump = lambda h, k: .006*vib*(sn(p, h, 2*kk)+.6*sn(p, h*1.7+.2, 5*kk)); yl, yr, yf = bump(.1, 2), bump(.45, 3), bump(.75, 3)
        P['rueda_f'] = q; P['rueda_r'] = q; P['rueda_l'] = q; P['direccion'] = (rad_(Y_, giro_), V(0, yf*.0, 0)); P['manubrio'] = rad_(Y_, giro_*1.0)
        P['chasis'] = (Q(rad_(X_, cab+.35*vib*sn(p, .3, 2*kk)+.2*vib*sn(p, .1, 5*kk)), rad_(Z_, rol+.5*vib*sn(p, .15, kk)+.3*vib*sn(p, .5, 3*kk))), V(0, y+(yl+yr+yf)*.55, 0)); P['eje'] = rad_(Z_, 0)
        w = viento; P['toldo'] = rad_(Z_, -.25*rol+.4*w*sn(p, .3, 2*kk)); P['toldo_f'] = (rad_(X_, 0), V(0, w*(.010+.007*sn(p, 0, 4*kk)), 0)); P['toldo_m'] = (rad_(Z_, .8*w*sn(p, .2, 3*kk)), V(0, w*(.012+.010*sn(p, -.18, 4*kk)), 0)); P['toldo_t'] = (rad_(X_, 1.2*w*sn(p, .1, 4*kk)), V(0, w*(.008+.013*sn(p, -.36, 4*kk)), 0)); P['tusas'] = Q(rad_(X_, 3*w*sn(p, .4, 5*kk)), rad_(Z_, 3*w*sn(p, .1, 4*kk)))
        for i, n in enumerate(('r', 'l')): P['trenza_'+n] = Q(rad_(X_, -16*w+7*w*sn(p, .2+.3*i, 2*kk)), rad_(Z_, -1.3*rol+5*w*sn(p, .5+.2*i, 3*kk)))
        for i, n in enumerate(('r', 'l')): P['faldon_'+n] = rad_(X_, -(12*w+7*w*sn(p, .2+.4*i, 3*kk))); P['espejo_'+n] = rad_(Y_, 1.2*vib*sn(p, .1+.3*i, 7*kk))
        for n in ('salp_r', 'salp_l', 'salp_f'): P[n] = (V(0, 0, 0, 1), None, .001)
        return P
    def agua(P, t, lados=('salp_r', 'salp_l', 'salp_f'), k=1.):
        """t 0..1 del chapuzón: brota rápido, se abre y cae"""
        s = float(np.clip(t/.22, 0, 1))**.6 if t < .22 else 1.+.25*(t-.22); h = np.sin(np.pi*np.clip(t, 0, 1)**.6)*1.15; 
        for i, n in enumerate(lados): P[n] = (V(0, 0, 0, 1), V(0, -.02*t, .25*t), V(max(s*k, .001), max(h*k*(1-.12*i), .001), max(s*k, .001)))
        return P
    add = lambda n, d, f, fps=24: C.append(Clip(n, d, f, fps))
    add('ralenti', 1.0, lambda p: {**base(p, 0, vib=.45, viento=.25, kk=2), }); add('manejar', 1.0, lambda p: base(p)); add('curva_izq', 1.0, lambda p: base(p, 2, 20, -4.5)); add('curva_der', 1.0, lambda p: base(p, 2, -20, 4.5))
    def derrape(p): P = base(p, 1, -26+4*sn(p, 0, 2), 6.5+1.2*sn(p, .2, 3), -1); return agua(P, (p*2) % 1, ('salp_r', 'salp_l'), .8)
    add('derrape_izq', 1.0, derrape)
    def dder(p): P = base(p, 1, 26+4*sn(p, 0, 2), -6.5+1.2*sn(p, .2, 3), -1); return agua(P, (p*2) % 1, ('salp_r', 'salp_l'), .8)
    add('derrape_der', 1.0, dder)
    def salto(p):                                        # 1.2 s: se clava, sube de trompa, flota, cae y comprime; la altura del salto la pone el motor en el nodo raíz del modelo
        P = base(p, 3, vib=float(kf(p, (0, 1), (.2, .3), (.7, .1), (.8, 1), (1, 1))), viento=float(kf(p, (0, 1), (.3, 1.8), (.7, 1.8), (.85, .6), (1, 1)))); y = float(kf(p, (0, 0), (.10, -.045), (.22, .03), (.40, .045), (.70, .04), (.79, -.075), (.88, .018), (1, 0))); cb = float(kf(p, (0, 0), (.10, -2.5), (.25, 7), (.48, 3), (.70, -5), (.79, 2.5), (.9, -1), (1, 0))); q, t = P['chasis']; P['chasis'] = (Q(q, Rq(X_, cb*.35)), t+V(0, y, 0)); P['raiz'] = Rq(X_, cb*.65)
        ex = float(kf(p, (0, 0), (.18, 0), (.30, -.055), (.70, -.055), (.77, 0), (1, 0))); P['eje'] = (V(0, 0, 0, 1), V(0, ex, 0)); P['direccion'] = (V(0, 0, 0, 1), V(0, ex*.9, 0)); P['toldo_m'] = (P['toldo_m'][0], P['toldo_m'][1]+V(0, float(kf(p, (0, 0), (.25, -.03), (.6, .06), (.79, -.05), (.9, .02), (1, 0))), 0)); 
        if .74 < p < .995: agua(P, (p-.74)/.255, k=1.05)
        return P
    add('salto', 1.2, salto, 30)
    def choque(p):
        P = base(p, 1, float(kf(p, (0, 0), (.1, 18), (.35, -12), (.6, 5), (1, 0)))); b_ = np.exp(-p*4.5); q, t = P['chasis']; P['chasis'] = (Q(q, Rq(X_, -9*b_*np.sin(p*15+.5)*(1 if p > 0 else 0)*min(p/.04, 1)), Rq(Z_, 5*b_*np.sin(p*11)*min(p/.04, 1))), t+V(0, .05*b_*abs(np.sin(p*15))*min(p/.04, 1), 0)); P['trenza_r'] = P['trenza_l'] = Rq(X_, 55*b_*np.sin(p*14)); P['toldo_m'] = (V(0, 0, 0, 1), V(0, .06*b_*np.sin(p*24), 0)); P['espejo_r'] = Rq(Y_, 40*b_*np.sin(p*30)*min(p/.04, 1)); return P
    add('choque', 1.1, choque, 30)
    add('charco', .7, lambda p: agua(base(p, 1), p) if 0 < p < 1 else base(p, 1), 30)
    def bocina(p): P = base(p, 0, vib=.45, viento=.25, kk=2); k = max(0, np.sin(p*4*np.pi))**.5 if p < .5 else 0; P['bocina'] = (V(0, 0, 0, 1), None, V(1-.25*k, 1-.55*k, 1+.1*k)); return P
    add('bocina', 1.0, bocina); return C
if __name__ == '__main__':
    for m, k_ in ((M, .62), (T, .55)): pass
    o1, o2 = mp_.sombra([M, T], .35, 40, .78); M.c = o1[:, None]+(1-o1[:, None])*V(.12, .07, .06)*.5; T.c = o2[:, None]*np.ones(3)
    T.c[np.array([m in (6,) for m in np.zeros(len(T.v))])] = 1
    lod, lon = tex_lodo(); go, gon = tex_gotas(); MT = {'metallicFactor': 0}
    mats = [pbr('pintura', 0, extensions={'KHR_materials_clearcoat': {'clearcoatFactor': .55, 'clearcoatRoughnessFactor': .12}}), pbr('resto', 0),
        {'name': 'vidrio', 'alphaMode': 'BLEND', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': [.55, .62, .64, .22], 'metallicFactor': 0, 'roughnessFactor': .05}},
        {**pbr('luz_cola', 0), 'emissiveTexture': {'index': 0}, 'emissiveFactor': [.16, .05, .03]}, {**pbr('luz_faro', 0), 'emissiveTexture': {'index': 0}, 'emissiveFactor': [1, .95, .82]},
        {'name': 'espejo', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': [.85, .88, .9, 1], 'metallicFactor': 1, 'roughnessFactor': .06}}, {**pbr('toldo_dentro', 0), 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'baseColorFactor': [.38, .36, .35, 1], 'metallicFactor': 0, 'roughnessFactor': .9}},
        {'name': 'lodo', 'alphaMode': 'MASK', 'alphaCutoff': .55, 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 3}, 'metallicFactor': 0, 'roughnessFactor': .55}, 'normalTexture': {'index': 4, 'scale': 1}},
        {'name': 'gotas', 'alphaMode': 'BLEND', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 5}, 'baseColorFactor': [1, 1, 1, .55], 'metallicFactor': 0, 'roughnessFactor': .06}, 'normalTexture': {'index': 6, 'scale': 1.2}},
        {'name': 'agua', 'alphaMode': 'BLEND', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 7}, 'metallicFactor': 0, 'roughnessFactor': .3}}]
    parts = [('mototaxi', M, 0), ('toldo_lona', T, 0), ('lodo', LO, 7), ('gotas', GO, 8), ('salpicadura', AG, 9)]
    print({**glb(OUT, parts, A.tex(1.5)+[lod, lon, go, gon, tex_agua()], rig, clips(), 88, mats), 'mojado': {'color': .80, 'roughness': .42, 'normal': .8, 'clearcoat': 1, 'gotas': True}, 'nota': NOTA})
