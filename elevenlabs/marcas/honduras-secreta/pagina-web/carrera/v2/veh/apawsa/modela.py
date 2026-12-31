"""Apawsa, guara verde de La Mosquitia, en su cayuco con ruedas, diseño propio: tronco labrado con franja verde, guardafangos de hoja y armazón de bambú. Dos alas, sin manos. python modela.py carpeta_trabajo"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..'); from lib_malla import *
SAL = sys.argv[1]; W, HT, FR = 1024, 832, 288; M = Modelo(HU4+['quijada', 'cola1', 'cola2'])
MA, VH, HO, BA, HU, RI, NE, FA, RJ, CU, NJ, CN = (112, 72, 44), (54, 120, 66), (88, 150, 60), (206, 172, 98), (30, 29, 28), (150, 112, 70), (34, 33, 33), (250, 240, 200), (205, 32, 26), (196, 174, 132), (236, 140, 40), (164, 116, 66)
VE, AZ, RO, PC, NG, TU, CO, PT, TI = (92, 156, 44), (32, 92, 148), (206, 36, 30), (238, 220, 206), (44, 40, 42), (206, 178, 142), (98, 62, 38), (92, 78, 74), (8, 8, 8)
R, RU = .34, [V(.60, .34, -.72), V(.60, .34, .66)]; c = 'cuerpo'; rueda(M, R, .23, .175, HU, RI, 16)
bor = lambda P: (.80+.17*np.clip(np.abs(P[..., 2])/1.25, 0, 1.2)**3)-P[..., 1]; cas = quita(eli((0, .84, 0), (.50, .46, 1.36)), bor, .012); cas = quita(cas, quita(eli((0, .88, .02), (.44, .40, 1.18)), lambda P: P[..., 1]-.47)); ar, ab = corta(malla(cas, (-.6, .3, -1.42), (.6, 1.1, 1.42), .032, 460, .3), .70); M.add(0, ar, VH, c); M.add(0, ab, MA, c)
M.add(0, tubo([(0, .92, -1.18), (0, 1.02, -1.32), (0, 1.13, -1.36)], [.075, .055, .035], 7, 5), MA, c)      # proa que sube
B = [V(s*x, .80+.17*(abs(z)/1.25)**3+.012, z) for s, r_ in ((1, 1),) for x, z in ((.05, -1.24), (.24, -1.08), (.40, -.76), (.485, -.30), (.495, .20), (.43, .66), (.26, 1.04), (.05, 1.24))]; M.add(0, tubo(B, .024, 5, 12), BA, c, espejo=True)
hoja = lambda p, L, an, incl: [[V(*p)+V((v)*an*np.sin(np.pi*min(1, max(0, (t*.94+.03)))**.8), -.05*v*v+incl*np.sin(np.pi*t)-.16*(2*t-1)**2*incl*5, (t-.5)*L) for v in np.linspace(-1, 1, 5)] for t in np.linspace(0, 1, 8)]
for w in RU: M.add(0, hojita(hoja(w+V(0, .43, 0), .86, .17, .05)), HO, c, espejo=True)
for z in (-.72, .66): M.add(0, tubo([(-.54, .34, z), (.54, .34, z)], .036, 6), NE, c)
for q, g in (([(-.46, .84, .56), (-.44, 1.10, .62), (.44, 1.10, .62), (.46, .84, .56)], .027), ([(-.50, .52, -1.16), (.50, .52, -1.16)], .034), ([(-.46, .66, -1.10), (.46, .66, -1.10)], .030), ([(-.46, .60, 1.12), (.46, .60, 1.12)], .034)): M.add(0, tubo(q, g, 7, 0), BA, c)
for x in (-.30, .30): M.add(0, tubo([(x, .48, -1.17), (x, .72, -1.09)], .024, 5), BA, c); M.add(0, tubo([(x, 1.10, .62), (x*1.02, .86, 1.00)], .024, 5), BA, c)
for x in (-.22, .22): M.add(0, torno([(0, -.07), (.065, -.055), (.088, .0), (.092, .03), (.080, .040)], (x, .82, -1.10), (0, .05, -1), 13), CN, c); M.add(0, torno([(.084, .034), (.045, .052), (0, .056)], (x, .82, -1.10), (0, .05, -1), 13), FA, c)
M.add(0, tubo([(-.545, .90, -.55), (-.545, .86, .40)], .018, 6), CU, c); M.add(0, malla(eli((-.545, .845, .66), (.018, .075, .27)), (-.60, .74, .3), (-.49, .96, 1.0), .018, 50), CU, c)      # canalete amarrado
ca_ = V(0, .86, .90); M.add(0, torno([(.0, -.13), (.17, -.13), (.22, .02), (.225, .035), (.19, .03)], ca_, (0, 1, 0), 14), CU, c)
for x, z, r_, k_ in ((-.09, .03, .080, NJ), (.07, -.06, .078, NJ), (.08, .09, .075, HO), (-.02, -.10, .072, (240, 200, 70)), (0, .02, .080, NJ)): M.add(0, malla(eli(ca_+V(x, .06+(.05 if x == 0 else 0), z), (r_, r_, r_)), ca_-.3, ca_+.3, .026, 30), k_, c)
M.add(0, malla(une([caja((0, .66, .34), (.28, .05, .20), .04), caja((0, .84, .53), (.27, .17, .045), .04)], .03), (-.4, .52, .06), (.4, 1.08, .64), .028, 80), CN, c)
for x in (-.24, .24): M.add(0, torno([(.050, -.02), (.050, .02), (.0, .032)], (x, .74, 1.13), (0, .1, 1), 9), RJ, c)
DI = V(0, .95, -.42); ej, wr = volante(M, DI, CN, BA)
# ---------- Apawsa ----------
HC, NK, CD, TO = V(0, 1.565, -.01), V(0, 1.32, .06), V(0, .86, .24), V(0, 1.00, .20); sh, el = V(.205, 1.225, .08), V(.395, 1.055, .00)
tor = [('cadera', cap((0, .85, .24), (0, .95, .22), .215, .225, ((0, 0, 1), .90))), ('torso', cap((0, 1.02, .19), (0, 1.18, .11), .222, .195, ((0, 0, 1), .90))), ('torso', cap((0, 1.24, .08), (0, 1.38, .04), .175, .170))]
ap = nrm(np.cross(wr-el, V(0, 1, 0))); br = [('hombro_d', cap(sh-V(.05, .0, 0), sh+(el-sh)*.95, .105, .090, ((.6, .8, .2), .72))), ('codo_d', cap(el, wr+(el-wr)*.12, .088, .062, ((0, 1, .2), .68)))]; bi = [(n[:-1]+'i', espejo(f)) for n, f in br]
M.add(2, malla(une([une([f for _, f in tor], .04), *[f for _, f in br+bi]], .02), (-.58, .60, -.45), (.58, 1.58, .56), .018, 520), VE, pesos(M, tor+br+bi))
def pluma(p, d, l, a, n=V(0, 1, 0), cae=.10):
    p, d = V(*p), nrm(V(*d)); u = nrm(np.cross(n, d)); n = np.cross(d, u); return hojita([[p+d*l*t+u*a*v*np.sin(np.pi*(.16+.80*t))**.7-n*cae*l*t*t-n*.02*abs(v) for v in (-1, 0, 1)] for t in (0, .35, .72, 1)])
da = nrm(wr-el)      # plumas largas del brazo, cuelgan por fuera; puntas que abrazan el volante
for i, t in enumerate(np.linspace(.0, .80, 6)): M.add(2, pluma(el+(wr-el)*t+V(.035, .03, .02), V(.40-.25*t, -.75, .62-.2*t), .27-.03*i, .052, V(1, .2, .2)), AZ if i > 1 else VE, 'codo_d', espejo=True)
for i, t in enumerate((.35, .62, .90)): M.add(2, pluma(sh+(el-sh)*t+V(.03, .04, .07), V(.20, -.62, .70), .25, .060, V(1, .3, .2)), VE, 'hombro_d', espejo=True)
# punta del ala: tres plumas anchas y traslapadas, una sola paleta que se dobla sobre el aro
def paleta(x, an, l, giro, alza):
    q = [V(0, .030, .085), V(0, .050, .020), V(0, .044, -.055), V(0, .012, -.108), V(0, -.050, -.128), V(0, -.105, -.112)]; q = [p+(V(0, 0, 0) if k < 3 else (l-1)*V(0, -.09, .0)*(k-2)/3) for k, p in enumerate(q)]; an_ = [.55, .92, 1.0, .98, .80, .16]
    return hojita([[wr+p+V(x+giro*k/5+u*an*w, alza-.016*u*u, -.004*(1-u*u)) for u in (-1, -.5, 0, .5, 1)] for k, (p, w) in enumerate(zip(q, an_))], 60)
for x, an, l, g, al, k_ in ((-.040, .052, .88, -.012, -.004, VE), (.044, .052, .92, .016, -.002, AZ), (.002, .058, 1.10, .0, .008, AZ)): M.add(2, paleta(x, an, l, g, al), k_, 'mano_d', espejo=True)
wi = wr*E1
for i, an in enumerate((-.62, -.31, 0, .31, .62)): M.add(2, pluma(wi+V(0, .004*(2-abs(i-2)), .03), V(np.sin(an), 0, -np.cos(an)), .27-.05*abs(an), .066, V(0, 1, 0), .06), (AZ if abs(an) > .2 else (70, 130, 60)), 'abierta', marca=2)
M.add(2, malla(cap((.12, .78, .18), (.145, .74, -.10), .100, .062), (.0, .62, -.24), (.28, .92, .32), .024, 40), VE, 'cadera', espejo=True)
for x in (-.045, .0, .045): M.add(2, tubo([(.150, .73, -.10), (.150+x, .725, -.20), (.150+x*1.6, .675, -.27)], [.026, .022, .007], 5), PT, 'cadera', espejo=True)
for i, (x, l, k_) in enumerate(((-.13, .50, AZ), (-.065, .62, RO), (0, .70, RO), (.065, .62, RO), (.13, .50, AZ))): M.add(2, pluma((x*.7, .93+.012*(2-abs(i-2)), .40), (x*1.1, .22, 1), l, .060, V(0, 1, 0), -.10), k_, 'cola1' if i in (0, 4) else 'cola2')
# paño de tuno con nudo atrás y pluma roja
pn = [[V(np.sin(a_)*(.190+.022*q+.03*q*(1-abs(a_)/2.9)), 1.345-.15*q-.17*q*np.exp(-(a_/.55)**2), .055-np.cos(a_)*(.190+.030*q+.045*q*np.exp(-(a_/.7)**2))) for a_ in np.linspace(-2.75, 2.75, 17)] for q in (0, .33, .66, 1)]; M.add(2, lamina(pn, .012, 70), TU, 'torso')
M.add(2, malla(eli((0, 1.31, .265), (.045, .035, .032)), (-.08, 1.24, .2), (.08, 1.38, .32), .016, 26), TU, 'torso')
for s in (-1, 1): M.add(2, pluma((s*.02, 1.30, .275), (s*.75, -.65, .25), .16, .034, V(0, .2, 1)), TU, 'torso')
M.add(2, pluma((.135, 1.27, -.150), (.45, .88, -.10), .24, .036, V(0, 0, -1), .06), RO, 'torso')
# cabeza, casco de coco, pico y cara
cab = quita(une([eli(HC+V(0, .01, .02), (.228, .245, .232)), eli(HC+V(0, -.17, .04), (.190, .15, .185))], .06), lambda P: P[..., 2]-HC[2]+.0-0); M.add(2, malla(cab, HC-V(.3, .4, .08), HC+V(.3, .3, .32), .022, 170, .5), VE, 'cabeza')
for i, x in enumerate((-.05, 0, .05)): M.add(2, pluma(HC+V(x, -.02-.05*(x == 0), .235), (x*3, .15, 1), .12, .034, V(0, 1, 0), .2), VE, 'cabeza')
cc = HC+V(0, .128, .045); con = quita(eli(cc, (.268, .225, .270)), lambda P: P[..., 1]-(cc[1]+.045-.20*(P[..., 2]-cc[2])), .012); con = quita(con, eli(cc-V(0, .03, 0), (.244, .205, .246))); M.add(2, malla(con, cc-V(.36, .1, .36), cc+V(.36, .3, .36), .014, 360, .4), CO, 'cabeza')
M.add(2, tubo([cc+V(np.cos(t)*.262, .045-.20*np.sin(t)*.262, np.sin(t)*.262) for t in np.linspace(0, 2*np.pi, 19)], .014, 4, 0, tapa=False), CU, 'cabeza'); M.add(2, tubo([HC+V(.236, .10, .02), HC+V(.216, -.07, .0), HC+V(.186, -.19, -.02), HC+V(.10, -.285, -.06), HC+V(0, -.300, -.09)], .010, 3, 6), CU, 'cabeza', espejo=True)
pi_ = une([cap(HC+V(0, .030, -.20), HC+V(0, -.010, -.315), .088, .070), cap(HC+V(0, -.010, -.315), HC+V(0, -.120, -.360), .068, .036), cap(HC+V(0, -.120, -.360), HC+V(0, -.175, -.345), .034, .010)], .03); M.add(2, malla(quita(pi_, lambda P: np.where(P[..., 2] > HC[2]-.290, P[..., 1]-HC[1]+.080, .5)), HC-V(.16, .24, .42), HC+V(.16, .16, -.1), .013, 200, .4), NG, 'cabeza')
qj = HC+V(0, -.075, -.16); M.add(2, malla(une([cap(HC+V(0, -.105, -.17), HC+V(0, -.120, -.270), .068, .044), cap(HC+V(0, -.12, -.27), HC+V(0, -.105, -.305), .042, .024)], .02), HC-V(.14, .22, .36), HC+V(.14, 0, -.08), .014, 90, .4), NG, 'quijada')
ca = une([eli(HC+V(0, .0, .0), (.222, .240, .222)), eli(HC+V(0, -.155, -.02), (.180, .130, .165)), eli(HC+V(.112, -.075, -.105), (.095, .095, .090)), eli(HC+V(-.112, -.075, -.105), (.095, .095, .090))], .05); ca = une([ca, eli(HC+V(.112, .030, -.150), (.066, .066, .052)), eli(HC+V(-.112, .030, -.150), (.066, .066, .052))], .03); cara(M, malla(quita(ca, lambda P: -(P[..., 2]-HC[2]-.015)), HC-V(.32, .36, .36), HC+V(.32, .3, .06), .012, 420, .35), HC, VE, W, HT)
M.tabla = [(MA, .78, 0, ''), (VH, .45, 0, 'pintura'), (HO, .5, 0, ''), (BA, .5, 0, ''), (HU, .9, 0, ''), (RI, .7, 0, ''), (NE, .55, .1, ''), (FA, .10, 0, ''), (RJ, .32, 0, ''), (CU, .85, 0, ''), (NJ, .5, 0, ''), (CN, .72, 0, ''), ((240, 200, 70), .5, 0, ''), (VE, .82, 0, 'pelo'), ((70, 130, 60), .8, 0, 'pelo'), (AZ, .75, 0, 'pelo'), (RO, .78, 0, 'pelo'), (NG, .34, 0, ''), (TU, .95, 0, 'tela'), (CO, .55, 0, 'casco'), (PT, .7, 0, '')]
fin(M, SAL, 'apawsa', W, HT, FR, R, RU, HC, huesos4(sh, el, wr, CD, TO, NK, DI, RU, dict(quijada=qj, cola1=V(0, .93, .40), cola2=V(0, .93, .42))), ej, dict(quijada='cabeza', cola1='cadera', cola2='cola1'), dict(limpia=[[HU, .22, 0], [VE, .60, 0], [AZ, .22, 0, .55]], cara=1.0, piel=.80, ojos=[.215, -.05, .10]))
