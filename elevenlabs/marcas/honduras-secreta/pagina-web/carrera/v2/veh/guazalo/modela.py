"""Don Guazalo y su chatarra, diseño propio: trompa de barril, tina de lámina parchada, banca de silla, olla de motor con dos escapes y el farol verde de La Chatarra. python modela.py carpeta_trabajo"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..'); from lib_malla import *
SAL = sys.argv[1]; W, HT, FR = 1024, 832, 288; M = Modelo(HU4+['cola1', 'cola2', 'quijada'])
OX, OX2, MA, ZI, OL, TB, FV, VI, HU, RI, NE, RJ = (150, 78, 42), (112, 60, 38), (158, 112, 66), (150, 158, 164), (182, 184, 186), (120, 96, 84), (58, 136, 104), (196, 255, 214), (30, 29, 28), (134, 104, 70), (34, 33, 33), (205, 32, 26)
VE, PEL, CL, RO, PA, CI, OR, BR, LE, DE = (106, 130, 56), (116, 110, 108), (226, 220, 212), (226, 146, 144), (216, 184, 118), (92, 56, 34), (58, 44, 44), (196, 156, 84), (120, 132, 110), (244, 238, 222)
R, RU, ES = .37, [V(.54, .30, -.74), V(.60, .37, .60)], .81
rueda(M, R, .25, .185, HU, RI, 16)
c = 'cuerpo'
M.add(0, torno([(0, .0), (.225, .0), (.262, .015), (.262, .20), (.278, .215), (.262, .23), (.262, .44), (.278, .455), (.262, .47), (.262, .68)], (0, .62, -1.14), (0, 0, 1), 16), OX, c)      # barril
fu = une([caja((0, .57, .13), (.43, .245, .62), .07), caja((0, .60, -.46), (.36, .22, .10), .06)], .06); tina = quita(fu, caja((0, .84, .10), (.375, .40, .53), .06), .01)
M.add(0, malla(tina, (-.5, .28, -.62), (.5, .9, .82), .026, 330, .3), lambda p: OX2, c)
for q, g, k_ in (([(-.44, .81, -.42), (-.44, .82, .70), (.44, .82, .70), (.44, .81, -.42)], .026, TB), ([(-.42, .83, .52), (-.40, 1.10, .60), (.40, 1.10, .60), (.42, .83, .52)], .028, TB)): M.add(0, tubo(q, g, 6, 0), k_, c)
M.add(0, tubo([(-.50, .30, -.74), (.50, .30, -.74)], .035, 6), NE, c); M.add(0, tubo([(-.54, .37, .60), (.54, .37, .60)], .042, 6), NE, c)
M.add(0, tubo([(.40, .33, -.30), (.42, .31, -.74)], .028, 5), TB, c, espejo=True); M.add(0, tubo([(.42, .42, -.72), (.24, .74, -.68)], [.036, .030], 7), RJ, c, espejo=True)              # brazos y resortes
on = lambda s, z0, z1, y0, y1, x: [[V(s*(x+.012*(i % 2)), y, z) for i, z in enumerate(np.linspace(z0, z1, 9))] for y in (y0, y1)]
M.add(0, lamina(on(1, -.34, .22, .40, .74, .432), .010, 80), ZI, c); M.add(0, lamina(on(-1, -.10, .50, .46, .78, .432), .010, 80), ZI, c)      # láminas de zinc, cada lado a su manera
for q in ([(-.456, .77, -.38), (-.456, .72, -.02)], [(-.456, .62, -.38), (-.456, .60, -.06)]): M.add(0, malla(caja((np.array(q[0])+q[1])/2, (.016, .058, .20), .008, rx(.1)), (-.50, .5, -.45), (-.42, .85, .05), .016, 24), MA, c)
M.add(0, malla(caja((.02, .36, -1.20), (.47, .062, .042), .03, rz(.03)), (-.6, .2, -1.3), (.6, .5, -1.1), .024, 40), MA, c); M.add(0, malla(caja((0, .50, .80), (.50, .055, .035), .02), (-.6, .4, .7), (.6, .6, .9), .024, 40), MA, c)
# farol verde, silla de madera, olla y escapes
f_ = V(.0, .985, -.98); M.add(0, torno([(0, -.10), (.075, -.085), (.105, -.01), (.112, .05), (.098, .058)], f_, (0, .05, -1), 12), FV, c); M.add(0, torno([(.102, .045), (.06, .068), (0, .074)], f_, (0, .05, -1), 12), VI, c); M.add(0, tubo([f_-V(0, .02, 0), V(0, .84, -.95)], .026, 5), FV, c)
M.add(0, malla(caja((0, .70, .24), (.27, .035, .21), .02), (-.32, .6, 0), (.32, .78, .5), .024, 36), MA, c)
for y in (.90, 1.0): M.add(0, malla(caja((0, y, .465+.10*(y-.9)), (.27, .036, .018), .01), (-.33, y-.07, .4), (.33, y+.07, .55), .018, 26), MA, c)
M.add(0, tubo([(.23, .70, .44), (.245, 1.07, .49)], .024, 5), MA, c, espejo=True)
o_ = V(.05, .83, .86); M.add(0, torno([(0, 0), (.185, .0), (.215, .03), (.215, .215), (.235, .225), (.235, .245), (.12, .285), (0, .30)], o_, (0, 1, 0), 14), OL, c); M.add(0, tubo([o_+V(-.05, .29, 0), o_+V(-.045, .335, 0), o_+V(.045, .335, 0), o_+V(.05, .29, 0)], .012, 4, 0), NE, c)
for s in (-1, 1): M.add(0, tubo([o_+V(s*.21, .17, -.05), o_+V(s*.28, .19, 0), o_+V(s*.28, .12, 0), o_+V(s*.21, .10, .05)], .012, 4, 0), NE, c)
M.add(0, malla(caja(o_-V(.05, .02, 0), (.32, .02, .20), .01), o_-V(.45, .08, .3), o_+V(.35, .06, .3), .024, 30), OX2, c)
for s in (1,): M.add(0, tubo([(.18, .72, .72), (.38, .74, .76), (.41, .90, .80), (.415, 1.14, .86), (.415, 1.20, .95)], [.040, .042, .042, .050, .058], 8, 9), TB, c, espejo=True)
M.add(0, torno([(0, .0), (.085, .004), (.095, .035), (.105, .036), (.088, -.012), (0, -.014)], (-.470, .57, .20), (-1, 0, 0), 11), OL, c); M.add(0, tubo([(-.47, .67, .20), (-.45, .82, .20)], .010, 4), NE, c)      # comal colgado
for x in (-.36, .36): M.add(0, torno([(.055, -.02), (.055, .02), (.0, .035)], (x, .68, .765), (0, 0, 1), 9), RJ, c)
DI = V(0, .985, -.36); ej = nrm(V(0, .62, .78)); a_ = V(1, 0, 0); b_ = np.cross(ej, a_); RV = .165
M.add(0, tubo([DI+RV*(a_*np.cos(t)+b_*np.sin(t)) for t in np.linspace(0, 2*np.pi, 15)], .018, 5, 0, tapa=False), OX2, 'volante'); M.add(0, tubo([DI-a_*RV, DI+a_*RV], .013, 4), TB, 'volante'); M.add(0, tubo([DI, DI-ej*.34], .020, 5), TB, c)
# ---------- Don Guazalo ----------
HC, NK, CD, TO = V(0, 1.585, -.03), V(0, 1.36, .06), V(0, .86, .22), V(0, 1.00, .20); sh, el = V(.215, 1.245, .07), V(.385, 1.045, -.02); GR = DI+a_*.150+b_*.06; wr = GR+V(.015, .02, .085)
tor = [('cadera', cap((0, .85, .22), (0, .95, .21), .235, .235, ((0, 0, 1), .90))), ('torso', cap((0, 1.02, .18), (0, 1.19, .09), .230, .185, ((0, 0, 1), .88))), ('torso', cap((0, 1.24, .07), (0, 1.36, .04), .150, .120))]
br = [('hombro_d', cap(sh-V(.04, .01, 0), sh+(el-sh)*.95, .100, .080)), ('codo_d', cap(el, wr+(el-wr)*.10, .076, .050))]; bi = [(n[:-1]+'i', espejo(f)) for n, f in br]; chal = une([f for _, f in tor[:2]], .03)
colt = lambda p: CL if (p[2] < .10 and abs(p[0]) < .17) or p[1] > 1.33 else PEL
M.add(2, malla(une([une([f for _, f in tor], .035), *[f for _, f in br+bi]], .02), (-.55, .62, -.45), (.55, 1.52, .55), .018, 540), colt, pesos(M, tor+br+bi))
todo = une([une([f for _, f in tor], .035), br[0][1], bi[0][1]], .02)       # chaleco: cáscara aparte, con escote, sisas y puntas al frente
fuera_ = lambda P: np.maximum.reduce([P[..., 1]-1.315+.25*np.maximum(0, .10-np.abs(P[..., 0]))*(P[..., 2] > .05), .90-.05*np.maximum(0, 1-np.abs(np.abs(P[..., 0])-.09)/.09)*(P[..., 2] < .05)-P[..., 1], np.abs(P[..., 0])-.232-.10*np.maximum(0, 1.10-P[..., 1]), np.where(P[..., 2] < .06, (P[..., 1]-1.13)*.55-np.abs(P[..., 0])+.012, -1)])
M.add(2, malla(quita(lambda P: todo(P)-.030, lambda P: -fuera_(P)), (-.4, .75, -.45), (.4, 1.42, .55), .017, 330, .4), VE, pesos(M, tor))
M.add(2, malla(cap((.13, .80, .16), (.17, .80, -.20), .110, .075), (.0, .66, -.34), (.30, .95, .33), .022, 40), PEL, 'cadera', espejo=True); M.add(2, malla(eli((.18, .80, -.30), (.062, .045, .115)), (.08, .7, -.46), (.28, .9, -.14), .022, 34), RO, 'cadera', espejo=True)
M.add(2, tubo([(-.215, 1.335, .15), (-.150, 1.31, -.115), (0, 1.10, -.115), (.21, .92, -.02)], .018, 4, 7), NE, 'torso')
manos(M, wr, RO)
q1, q2, q3 = V(-.12, .87, .40), V(-.33, 1.01, .66), V(-.56, 1.01, .81); tb = tubo([q1, V(-.24, .98, .53), q2, V(-.45, 1.03, .74), q3, V(-.64, 1.07, .86), V(-.67, 1.19, .88), V(-.62, 1.29, .87)], [.052, .047, .042, .037, .032, .026, .020, .010], 7, 12)
def pc(P): x = np.clip((-P[:, 0]-.22)/.22, 0, 1); return np.full(len(P), M.i['cola1']), np.full(len(P), M.i['cola2']), 1-x, x
M.add(2, tb, RO, pc)
# cabeza: pelaje, orejas, sombrero de junco con gafas; hocico con quijada que se abre
cab = une([eli(HC+V(0, .0, .05), (.205, .215, .215)), eli(HC+V(0, -.080, .02), (.226, .125, .180))], .05); cab = quita(cab, lambda P: P[..., 2]-HC[2]+.01); M.add(2, malla(cab, HC-V(.3, .35, .1), HC+V(.3, .3, .35), .022, 150, .5), PEL, 'cabeza')
oj = lambda c_, r: malla(quita(eli(c_, (r, r, .030)), eli(c_+V(0, 0, -.035), (r*.78, r*.78, .030)), .006), c_-V(.15, .15, .06), c_+V(.15, .15, .06), .012, 90); M.add(2, oj(HC+V(.245, .250, .035), .098), OR, 'cabeza', espejo=True)
yS = HC+V(0, .134, .025); eS = nrm(V(0, 1, .10)); cp = torno([(0, .245), (.10, .250), (.165, .225), (.190, .15), (.208, .035)], yS, eS, 16, 60); M.add(2, cp, PA, 'cabeza'); M.add(2, torno([(.214, .030), (.216, .036), (.206, .066)], yS, eS, 16), CI, 'cabeza')
al = [[yS+eS*(.012+.030*np.cos(2*t)*q**2*1.0-.018*q+dy)+V(np.cos(t)*(.195+.215*q), 0, np.sin(t)*(.195+.195*q)) for q in (0, .5, 1)] for dy in (0,) for t in np.linspace(0, 2*np.pi, 25)]; M.add(2, lamina(al, .014, 70), PA, 'cabeza')
for s in (1,): ce = HC+V(.088, .231, -.205); dr = nrm(V(.10, .30, -1)); M.add(2, torno([(.080, -.03), (.086, .012), (.074, .040), (.064, .034)], ce, dr, 11), BR, 'cabeza', espejo=True); M.add(2, torno([(.068, .030), (.03, .040), (0, .042)], ce, dr, 11), LE, 'cabeza', espejo=True); M.add(2, tubo([ce+V(.07, 0, .02), HC+V(.200, .231, -.06), HC+V(.222, .221, .05)], [.022, .024, .020], 4), CI, 'cabeza', espejo=True)
M.add(2, tubo([HC+V(-.02, .231, -.225), HC+V(.02, .231, -.225)], .018, 5), CI, 'cabeza')
qj = V(0, 1.500, -.13); ma = une([cap(HC+V(0, -.128, -.10), HC+V(0, -.118, -.300), .072, .030, ((0, 1, 0), .62)), eli(HC+V(0, -.150, -.08), (.10, .055, .10))], .03); M.add(2, malla(ma, HC-V(.16, .25, .38), HC+V(.16, 0, .1), .013, 110), lambda p: (176, 72, 74) if p[1] > HC[1]-.108 else CL, 'quijada')
for x, z in ((.034, -.275), (.046, -.225), (.056, -.175)): M.add(2, tubo([HC+V(x, -.112, z), HC+V(x, -.080, z)], [.010, .001], 3), DE, 'quijada', espejo=True)
for x, z, l in ((.040, -.290, .046), (.056, -.235, .024), (.066, -.185, .022)): M.add(2, tubo([HC+V(x, -.092, z), HC+V(x*1.06, -.096-l, z)], [.012, .001], 3), DE, 'cabeza', espejo=True)
ca = une([eli(HC+V(0, .0, .0), (.205, .215, .190)), eli(HC+V(.125, -.095, -.03), (.115, .105, .115)), eli(HC+V(-.125, -.095, -.03), (.115, .105, .115)), cap(HC+V(0, -.030, -.12), HC+V(0, -.062, -.320), .118, .052)], .05); ca = une([ca, eli(HC+V(.088, .030, -.150), (.058, .056, .046)), eli(HC+V(-.088, .030, -.150), (.058, .056, .046))], .03); ca = une([ca, eli(HC+V(0, -.052, -.368), (.047, .040, .036))], .010); ca = quita(ca, lambda P: -(P[..., 2]-HC[2]-.015))
cara(M, malla(ca, HC-V(.32, .36, .46), HC+V(.32, .3, .06), .011, 480, .35), HC, CL, W, HT)
for s, y, dz in ((1, -.055, 0), (1, -.075, .03)): M.add(2, tubo([HC+V(.050, y, -.300+dz), HC+V(.20, y+.03, -.30), HC+V(.30, y+.02+dz, -.25)], [.0035, .0028, .0005], 3, tapa=False), DE, 'cabeza', espejo=True)
M.tabla = [(OX, .80, .25, 'oxido'), (OX2, .84, .2, 'oxido'), (MA, .78, 0, ''), (ZI, .52, .7, ''), (OL, .30, .9, ''), (TB, .58, .55, ''), (FV, .36, .1, ''), (VI, .10, 0, ''), (HU, .9, 0, ''), (RI, .6, .5, ''), (NE, .6, .1, ''), (RJ, .3, 0, ''), (VE, .93, 0, 'tela'), (PEL, .92, 0, 'pelo'), (CL, .9, 0, 'pelo'), (RO, .55, 0, ''), (PA, .85, 0, ''), (CI, .6, 0, ''), (OR, .7, 0, ''), (BR, .32, .85, ''), (LE, .08, .3, ''), (DE, .25, 0, ''), ((176, 72, 74), .4, 0, '')]
print(M.cuenta(), 'con 4 llantas', sum(M.cuenta().values())+3*M.cuenta()[1])
E1 = V(-1, 1, 1); M.boca = lambda P: (P[:, 1] < HC[1]-.02) & (P[:, 2] < HC[2]-.10); sin_ocultos(M, SAL+'/guazalo_vistos.json'); empaqueta(M, W, HT, FR=FR, esc={0: .80, 1: .95, 2: 1.35}); guarda(M, SAL+'/guazalo', dict(W=W, H=HT, FR=FR, R=R, quien='guazalo', lado=.5, ajuste=dict(limpia=[[PA, .5, 0]], frente=-.185, plano=[[DE, (240, 232, 214)]], cara=.96, cuerpo=1.05, piel=.86, ojos=[.17, -.05, .095]), HC=HC.tolist(), ruedas=[[RU[0].tolist(), 'rueda_dd', 1, ES], [(RU[0]*E1).tolist(), 'rueda_di', -1, ES], [RU[1].tolist(), 'rueda_td', 1, 1], [(RU[1]*E1).tolist(), 'rueda_ti', -1, 1]], padre={**PA4, 'cola1': 'cadera', 'cola2': 'cola1', 'quijada': 'cabeza'}, tabla=M.tabla, piv=huesos4(sh, el, wr, CD, TO, NK, DI, RU, dict(cola1=q1, cola2=q2, quijada=qj)), eje=ej.tolist()))
