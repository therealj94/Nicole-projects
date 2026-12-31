"""Kevin y su moto: diseño propio, liviano desde el inicio. Grupos: 0 moto, 1 llanta, 2 cuerpo, 3 cara. Uso: python modela.py carpeta_trabajo"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..'); from lib_malla import *
SAL = sys.argv[1]; W, HT, FR = 1024, 832, 288
M = Modelo(['raiz', 'moto', 'direccion', 'rueda_del', 'rueda_tra', 'cadera', 'torso', 'cabeza', 'hombro_i', 'codo_i', 'mano_i', 'hombro_d', 'codo_d', 'mano_d', 'abierta'])
AZ, AZS, CR, NE, AC, HU, CU, MZ, JE, PI, PE, GU = (24, 92, 200), (46, 104, 206), (238, 226, 196), (34, 33, 33), (150, 152, 152), (30, 29, 28), (92, 54, 32), (90, 90, 92), (72, 104, 142), (158, 98, 62), (26, 22, 22), (58, 46, 38)
R, ZD, ZT = .365, -.74, .68; T0, F0 = V(0, R, ZT), V(0, R, ZD)
# ---------- llanta (una sola, se repite) : tacos de verdad en la silueta ----------
k = 28; pr = [(.245, -.050), (.325, -.074), (.354, -.036), (.354, .036), (.325, .074), (.245, .050)]; v = []
for j, (r, x) in enumerate(pr):
    for i in range(k): a = i*2*np.pi/k; q = r+(.011 if (i//2+(1 if x > 0 else 0)) % 2 == 0 else -.003)*(1 <= j <= 4); v.append((x, q*np.cos(a), q*np.sin(a)))
f = [t for j in range(len(pr)-1) for i in range(k) for a, b in [(j*k+i, j*k+(i+1) % k)] for t in ((a, b, b+k), (a, b+k, a+k))]; v = np.array(v); f = np.array(f); n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); f = f[:, ::-1] if (n*v[f].mean(1)).sum() < 0 else f
M.add(1, cierra(v, f, 45), HU, 'rueda_tra'); M.add(1, torno([(.250, -.040), (.228, -.034), (.228, .034), (.250, .040)], (0, 0, 0), k=14), (205, 168, 92), 'rueda_tra')
P, N, F = torno([(.250, -.040), (.228, -.034), (.228, .034), (.250, .040)], (0, 0, 0), k=14); M.add(1, (P, -N, F[:, ::-1]), (205, 168, 92), 'rueda_tra')
M.add(1, torno([(.0, -.07), (.045, -.05), (.045, .05), (0, .07)], (0, 0, 0), k=6), AC, 'rueda_tra'); M.add(1, torno([(.11, .052), (.11, .060), (.0, .060)], (0, 0, 0), k=9), AC, 'rueda_tra')
for i in range(8): a = i*2*np.pi/8; s = 1 if i % 2 else -1; M.add(1, tubo([(s*.035, .03*np.cos(a), .03*np.sin(a)), (0, .235*np.cos(a), .235*np.sin(a))], .0075, 3, tapa=False), AC, 'rueda_tra')
# ---------- moto ----------
C, D = 'moto', 'direccion'; B = V(0, 1.02, -.46); dh = nrm(B-F0)
tanque = une([eli((0, .90, -.24), (.135, .115, .20)), eli((0, .885, -.05), (.10, .085, .15))], .06)
M.add(0, malla(tanque, (-.2, .72, -.5), (.2, 1.06, .16), .02, 150), lambda p: CR if abs(p[0]) < .030 else AZ, C)
M.add(0, malla(une([caja((0, .880, .17), (.105, .045, .20), .04), caja((0, .905, .42), (.115, .045, .18), .04)], .05), (-.2, .78, -.1), (.2, 1.0, .68), .02, 90), CU, C)          # asiento
G = [[V(x, .845+.03*np.cos(x*9)+.10*t+.03*np.sin(t*3), .40+.56*t) for x in np.linspace(-.105, .105, 4)*(1-.25*t)] for t in np.linspace(0, 1, 5)]; M.add(0, lamina(G, .014), AZ, C)      # cola
for s in (1,): M.add(0, malla(eli((.115, .72, .27), (.030, .115, .17)), (.06, .56, .06), (.17, .86, .48), .02, 40), CR, C, espejo=True)        # tapa lateral redonda
M.add(0, malla(caja((0, .40, -.06), (.115, .10, .16), .04), (-.16, .26, -.26), (.16, .54, .14), .022, 48), MZ, C)                                                                   # motor
M.add(0, torno([(.09, 0), (.11, .03), (.08, .055), (.11, .08), (.08, .105), (.10, .135), (.06, .19), (0, .19)], (0, .50, -.13), (0, 1, -.35), 8, 30), AC, C)
M.add(0, torno([(.0, .045), (.07, .04), (.085, .0)], (.11, .40, -.02), (1, 0, 0), 9), AC, C, espejo=True)
M.add(0, tubo([(.05, .62, -.26), (.10, .52, -.38), (.14, .36, -.30), (.16, .30, -.02), (.17, .36, .30), (.175, .50, .56)], [.026, .028, .03, .03, .034, .034], 6, 9), (176, 140, 96), C); M.add(0, tubo([(.172, .44, .42), (.18, .56, .74), (.182, .60, .82)], [.045, .056, .040], 8), AC, C)   # escape
for q in ([(.045, .95, -.40), (.10, .60, -.34), (.105, .32, -.18), (.105, .30, .12), (.10, .48, .24), (.095, .82, .30)], [(.045, .92, -.38), (.09, .80, .0), (.095, .82, .30), (.09, .87, .62)]): M.add(0, tubo(q, .017, 4, 7), NE, C, espejo=True)
M.add(0, tubo([(.10, .38, .16), (.105, R, ZT)], .026, 6), AZ, C, espejo=True); M.add(0, tubo([(.115, .42, .60), (.10, .80, .44)], [.028, .034], 6), (200, 60, 40), C, espejo=True)           # brazo y resortes
M.add(0, tubo([(-.20, .335, .03), (.20, .335, .03)], .014, 5), NE, C)                                                                                                                        # estribos
cob = tubo([(-.20, 1.005, .60), (-.19, 1.005, .60), (.19, 1.005, .60), (.20, 1.005, .60)], [.05, .078, .078, .05], 10); M.add(0, cob, lambda p: (176, 34, 30) if int(abs(p[0])*40) % 2 else CR, C)     # cobija lenca enrollada
M.add(0, tubo([(-.145, .915, .60), (.145, .90, .60)], .012, 4), NE, C); M.add(0, malla(caja((0, .938, .955), (.055, .030, .020), .012), (-.09, .88, .92), (.09, .99, 1.0), .012, 20), (210, 30, 24), C)
# dirección: horquilla, manubrio, faro y salpicadera alta
for s in (1,):
    M.add(0, tubo([F0+V(.095, 0, 0), F0+V(.095, 0, 0)+dh*.36, B+V(.095, .02, .0)], [.027, .026, .020], 6), (188, 150, 80), D, espejo=True); M.add(0, torno([(.032, 0), (.042, .03), (.030, .055), (.040, .08), (.022, .12)], F0+V(.095, 0, 0)+dh*.34, dh, 6, 30), NE, D, espejo=True)
for q in (.05, .22): M.add(0, malla(caja(B-dh*q, (.125, .02, .04), .012, rx(.42)), B-dh*q-V(.16, .07, .08), B-dh*q+V(.16, .07, .08), .018, 22), NE, D)
GR = V(.355, 1.135, -.40); M.add(0, tubo([(-.36, 1.135, -.40), (-.24, 1.125, -.43), (-.11, 1.05, -.49), (.11, 1.05, -.49), (.24, 1.125, -.43), (.36, 1.135, -.40)], 0.014, 5, 9), AC, D); M.add(0, tubo([(.27, 1.13, -.42), (.385, 1.137, -.394)], .022, 6), HU, D, espejo=True); M.add(0, tubo([(.25, 1.135, -.455), (.37, 1.13, -.455)], .007, 3), AC, D, espejo=True)
fc = V(0, .93, -.62); M.add(0, torno([(0, -.07), (.06, -.055), (.098, .0), (.104, .05), (.092, .058)], fc, (0, 0, -1), 12), NE, D); M.add(0, torno([(.0, .066), (.05, .062), (.094, .052)], fc, (0, 0, -1), 12), (250, 244, 220), D)
G = [[F0+V(x, (R+.085)*np.sin(t)*1.02+.03*np.cos(x*14), -(R+.085)*np.cos(t)) for x in np.linspace(-.075, .075, 4)] for t in np.radians(np.linspace(38, 128, 7))]; M.add(0, lamina(G, .012), AZ, D); M.add(0, tubo([F0+V(.095, .30, .13), F0+V(.07, .44, .06)], .009, 4), NE, D, espejo=True)
# ---------- Kevin ----------
HC = V(0, 1.735, -.075); NK = V(0, 1.42, -.02); CD = V(0, 1.0, .20); sh, el, wr = V(.195, 1.325, -.015), V(.385, 1.150, -.120), V(.350, 1.165, -.345); hp, kn, an = V(.105, .985, .13), V(.215, .775, -.235), V(.20, .47, .045)
def huesos(pr, k=.022):
    def h(P):
        d = np.stack([f(P) for _, f in pr]); w = np.exp(-np.maximum(d, -.03)/k); L = sorted({n for n, _ in pr}); A = np.stack([w[[i for i, (n, _) in enumerate(pr) if n == b]].max(0) for b in L]); o = np.argsort(-A, 0)[:2]; a = np.take_along_axis(A, o, 0); a /= a.sum(0); I = np.array([M.i[b] for b in L]); return I[o[0]], I[o[1]], a[0], a[1]
    return h
tor = [('cadera', cap(CD+V(0, .02, 0), CD+V(0, .10, -.02), .192, .200, ((0, 0, 1), .84))), ('torso', cap((0, 1.13, .13), (0, 1.29, .02), .200, .176, ((0, 0, 1), .84))), ('torso', cap((0, 1.30, .01), (0, 1.41, -.03), .128, .085)), ('cadera', cap((-.10, 1.02, .19), (.10, 1.02, .19), .125, .125))]
br = [('hombro_d', cap(sh-V(.03, 0, 0), sh+(el-sh)*.95, .106, .088)), ('codo_d', cap(el, wr+(el-wr)*.12, .086, .068)), ('codo_d', cap(wr+(el-wr)*.26, wr+(el-wr)*.13, .068, .074))]; e = V(-1, 1, 1); bi = [(n[:-1]+'i', (lambda f: lambda P: f(P*e))(f)) for n, f in br]
M.add(2, malla(une([f for _, f in tor+br+bi], .035), (-.53, .80, -.42), (.53, 1.54, .46), .018, 540), AZS, huesos(tor+br+bi))
M.add(2, tubo([NK+V(0, -.03, .01), NK+V(0, .06, -.02)], [.096, .084], 8), AZS, 'torso'); M.add(2, tubo([NK+V(0, .0, .0), HC+V(0, -.14, .03)], .070, 8, tapa=False), PI, 'cabeza')
pie = [cap(hp+V(-.02, .0, .06), kn, .108, .088), cap(kn, an, .084, .070)]; M.add(2, malla(une(pie, .03), (.0, .36, -.36), (.34, 1.14, .34), .02, 170), JE, 'cadera', espejo=True)
M.add(2, malla(eli(kn+V(.015, .01, -.055), (.070, .085, .055), rx(-.5)), kn-V(.1, .12, .15), kn+V(.12, .13, .06), .018, 36), NE, 'cadera', espejo=True)
cz = an+V(.004, -.075, -.075); M.add(2, malla(une([cap(an+V(0, -.02, .0), cz+V(0, .02, .05), .066, .066), cap(cz+V(0, -.01, .07), cz+V(.01, -.02, -.10), .062, .058, ((0, 1, 0), .85))], .03), cz-V(.12, .14, .22), cz+V(.12, .19, .2), .018, 100), lambda p: (240, 236, 226) if p[1] < .365 else ((196, 92, 70) if p[2] < -.07 else (74, 160, 150)), 'cadera', espejo=True)
M.add(2, malla(eli(el+V(.045, -.02, .02), (.055, .060, .058)), el-V(.05, .1, .08), el+V(.13, .08, .1), .018, 28), NE, 'codo_d', espejo=True)
# mano enguantada: palma, dedos cerrados y pulgar
u = nrm(GR-wr); mn = une([eli(wr+V(.004, -.005, -.045), (.050, .034, .052)), cap(wr+V(-.034, .012, -.080), wr+V(.040, .012, -.080), .029), cap(wr+V(-.032, -.018, -.088), wr+V(.036, -.018, -.088), .025), cap(wr+V(-.040, .0, -.04), wr+V(-.056, .012, -.085), .020, .017)], .012); M.add(2, malla(mn, wr-V(.12, .09, .15), wr+V(.12, .1, .05), .010, 104), GU, 'mano_d', espejo=True)
# mano izquierda abierta para saludar: aparece solo en el gesto
w = wr*e+V(0, 0, -.03); ab = [eli(w+V(0, .0, -.045), (.050, .026, .050))]+[cap(w+V(x, 0, -.075), w+V(x*1.65, .0, -.075-l), .0155, .013) for x, l in ((-.036, .070), (-.012, .084), (.013, .080), (.037, .062))]+[cap(w+V(.036, 0, -.03), w+V(.088, .0, -.072), .018, .014)]; M.add(2, malla(une(ab, .008), w-V(.12, .06, .20), w+V(.13, .06, .04), .0085, 150), (128, 88, 60), 'abierta', marca=2)
# casco abierto con visera
fuera = eli(HC+V(0, .045, .02), (.308, .318, .345)); dentro = eli(HC+V(0, .02, .0), (.262, .285, .300))
def hueco(P): Q = P-HC; x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; a = np.sqrt((x/.262)**2+((y+.115)/.262)**2)-1; a = np.minimum(a, np.maximum(np.abs(x)-.262, y+.115)/.262); return np.maximum(a*.262, z+.02+.35*np.maximum(0, -.05-y))
abajo = lambda P: P[..., 1]-(HC[1]-.205+.22*np.maximum(P[..., 2]-HC[2], 0)*0)
ran = [cap(HC+V(0, .34, -.150), HC+V(0, .34, .150), .050, .050, ((0, 1, 0), 4)), cap(HC+V(.125, .30, -.115), HC+V(.130, .30, .150), .040, .040, ((0, 1, 0), 4)), cap(HC+V(-.125, .30, -.115), HC+V(-.130, .30, .150), .040, .040, ((0, 1, 0), 4))]      # tres aberturas por donde sale el pelo
cas = quita(quita(quita(quita(fuera, dentro, .010), hueco, .022), abajo, .012), une(ran, 0), .014); visor = lambda P: cas(P)
M.add(2, malla(cas, HC-V(.36, .36, .38), HC+V(.36, .42, .42), 0.0125, 760, .25), lambda p: (30, 80, 190) if fuera(p) > -.012 else (8, 8, 8), 'cabeza')
G = [[HC+V(x, .175+.02*t-1.1*x*x+.0*t, -.285-.17*t*(1-(x/.30)**2*.55)+1.1*x*x*(1-.35*t)) for x in np.linspace(-.215, .215, 10)] for t in np.linspace(0, 1, 4)]; M.add(2, lamina(G, .020, 80), (30, 80, 190), 'cabeza')
rng = np.random.default_rng(9)
for x0, zz, al_ in ((0, np.linspace(-.165, .165, 9), .175), (.128, np.linspace(-.125, .145, 7), .150), (-.128, np.linspace(-.135, .135, 7), .150)):       # picos que salen del casco
    for i, z in enumerate(zz): b = HC+V(x0, .275-.9*x0*x0-.55*z*z, z); l = al_*rng.uniform(.80, 1.12); d_ = nrm(V(x0*1.4+(.34 if i % 2 else -.34)*rng.uniform(.4, 1.0), 1, z*1.6+rng.uniform(-.10, .30))); M.add(2, tubo([b-d_*.05, b+d_*l*.45, b+d_*l+V(rng.uniform(-.018, .018), 0, .034)], [.046, .034, .002], 4), PE, 'cabeza')
M.add(2, malla(eli(HC+V(.300, -.02, .02), (.022, .042, .042)), HC+V(.26, -.08, -.05), HC+V(.34, .05, .09), .014, 18), AC, 'cabeza', espejo=True); M.add(2, tubo([HC+V(.225, -.165, -.02), HC+V(.152, -.240, -.085), HC+V(.0, -.282, -.125)], .011, 3, 5), NE, 'cabeza', espejo=True)
rng = np.random.default_rng(4)
for i, x in enumerate(np.linspace(-.175, .175, 10)): b = HC+V(x, .150-1.2*x*x, -.250+1.0*x*x); M.add(2, tubo([b+V(0, .02, .035), b+V(.012*np.sign(x+.01), -.018, -.012), b+V(.03*np.sign(x+.01), -.046-.020*(i % 2), -.026)], [.036, .034, .004], 4), PE, 'cabeza')              # flequillo en picos
for i, x in enumerate(np.linspace(-.18, .18, 8)): b = HC+V(x, -.185, .235-1.3*x*x); M.add(2, tubo([b+V(0, .06, -.02), b+V(0, -.01, .02), b+V(.02*np.sign(x), -.052-.05*((i*7) % 5)/4, .035+.02*(i % 3))], [.044, .040, .005], 4), PE, 'cabeza')                                              # y en la nuca
# cara: mejillas, nariz, párpados y barbilla; la expresión va en la textura
ca = une([eli(HC+V(0, -.02, .0), (.232, .262, .248)), eli(HC+V(0, -.155, -.115), (.140, .110, .125)), eli(HC+V(.115, -.095, -.155), (.082, .072, .075)), eli(HC+V(-.115, -.095, -.155), (.082, .072, .075))], .06)
ca = une([ca, eli(HC+V(.094, .012, -.190), (.066, .070, .058)), eli(HC+V(-.094, .012, -.190), (.066, .070, .058)), cap(HC+V(-.066, .098, -.232), HC+V(-.140, .088, -.196), .020), cap(HC+V(.066, .098, -.232), HC+V(.140, .088, -.196), .020)], .035); ca = une([ca, eli(HC+V(0, -.062, -.250), (.056, .038, .040)), cap(HC+V(0, .0, -.222), HC+V(0, -.05, -.240), .020, .030), eli(HC+V(0, -.145, -.236), (.082, .040, .024))], .022)
ca = quita(ca, lambda P: np.minimum(-(P[..., 2]-HC[2]-.015)*1., 9)*1.); P, N, F = malla(ca, HC-V(.32, .36, .36), HC+V(.32, .3, .06), .011, 520, .35); m = (N[F].mean(1)[:, 2] < .75); F = F[m]
u_, i_ = np.unique(F, return_inverse=True); P, N, F = P[u_], N[u_], i_.reshape(-1, 3); uv = np.stack([(4+(P[:, 0]-HC[0]+.26)/.52*248)/W, (HT-FR+4+(HC[1]+.29-P[:, 1])/.585*280)/HT], 1); M.add(3, (P, N, F), PI, 'cabeza', uv=uv, marca=1)
TA = [((8, 8, 8), .96, 0, 'tinta'), ((24, 92, 200), .24, 0, 'pintura'), ((46, 104, 206), .92, 0, ''), ((238, 226, 196), .42, 0, ''), ((34, 33, 33), .55, .2, ''), ((150, 152, 152), .38, .85, ''), ((30, 29, 28), .88, 0, ''), ((92, 54, 32), .55, 0, ''), ((90, 90, 92), .46, .75, ''), ((72, 104, 142), .90, 0, ''), ((158, 98, 62), .50, 0, ''), ((26, 22, 22), .74, 0, 'pelo'), ((58, 46, 38), .68, 0, ''), ((205, 168, 92), .32, .85, ''), ((188, 150, 80), .30, .85, ''), ((176, 140, 96), .36, .8, ''), ((200, 60, 40), .35, .1, ''), ((176, 34, 30), .93, 0, ''), ((250, 244, 220), .10, 0, ''), ((30, 80, 190), .20, 0, 'casco'), ((210, 30, 24), .25, 0, ''), ((74, 160, 150), .8, 0, '')]
print(M.cuenta(), 'con dos llantas', sum(M.cuenta().values())+M.cuenta()[1])
sin_ocultos(M, SAL+'/kevin_vistos.json'); empaqueta(M, W, HT, FR=FR, esc={0: .85, 1: .95, 2: 1.35}); guarda(M, SAL+'/kevin', dict(W=W, H=HT, FR=FR, R=R, quien='kevin', corte=1.53, ajuste=dict(neutro=[[(26, 22, 22), .50]], cara=1.10, ojos=[.17, .0, .115]), ruedas=[[T0.tolist(), 'rueda_tra', 1, 1], [F0.tolist(), 'rueda_del', 1, 1]], padre=dict(raiz=None, moto='raiz', direccion='raiz', rueda_del='direccion', rueda_tra='raiz', cadera='moto', torso='cadera', cabeza='torso', hombro_i='torso', codo_i='hombro_i', mano_i='codo_i', hombro_d='torso', codo_d='hombro_d', mano_d='codo_d', abierta='codo_i'), tabla=TA, HC=HC.tolist(), piv={**{k: list(map(float, v)) for k, v in dict(raiz=V(0, 0, 0), moto=V(0, .1, 0), direccion=B, rueda_del=F0, rueda_tra=T0, cadera=CD, torso=V(0, 1.10, .15), cabeza=NK+V(0, .03, 0), hombro_d=sh, codo_d=el, mano_d=wr, abierta=wr*e, hombro_i=sh*e, codo_i=el*e, mano_i=wr*e).items()}}, eje=dh.tolist(), puno=GR.tolist()))
