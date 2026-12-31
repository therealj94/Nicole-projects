"""Beto y su carrito de tablas, diseño propio: carro casero de Copán con motor de podadora, cajón de asiento, saco de maíz y llanta de defensa. python modela.py carpeta_trabajo"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..'); from lib_malla import *
SAL = sys.argv[1]; W, HT, FR = 1024, 832, 288; M = Modelo(HU4+['trapo'])
MA, MA2, VD, AM, HU, RI, NE, AC, RJ, FA, SA, MZ, CU = (168, 122, 74), (120, 82, 50), (72, 138, 74), (232, 176, 52), (30, 29, 28), (196, 66, 44), (34, 33, 33), (152, 154, 154), (205, 32, 26), (250, 244, 220), (200, 178, 138), (240, 200, 90), (206, 186, 150)
CAM, PI, PE, CAS, JE, TI, TR = (236, 172, 48), (190, 124, 84), (24, 21, 21), (200, 40, 34), (72, 104, 142), (8, 8, 8), (150, 154, 158)
R, RU = .31, [V(.56, .31, -.78), V(.56, .31, .62)]; c = 'cuerpo'; rueda(M, R, .17, .175, HU, RI, 18)
tab = lambda p, h, col, R_=None, e=False: M.add(0, malla(caja(p, h, .012, R_), V(*p)-np.linalg.norm(h)-.03, V(*p)+np.linalg.norm(h)+.03, .024 if max(h) > .25 else .018, 28), col, c, espejo=e)
for i, x in enumerate((-.32, -.11, .10, .31)): tab((x, .40, -.05+.02*(i % 2)), (.098, .022, .98), MA if i % 2 else MA2)     # piso
for y, col in ((.50, MA), (.635, VD), (.77, AM)): tab((.435, y, .06), (.020, .060, .60), col, None, True)
a = .42      # trompa en cuña
for s in (1, -1):
    for y, col in ((.50, MA), (.625, AM)): tab((s*.255, y, -.83), (.020, .058, .36), col, ry(-s*.58))
tab((0, .705, -.78), (.20, .018, .34), VD, rx(-.05)); tab((0, .745, -.50), (.415, .075, .018), MA, rx(-.25)); tab((0, .62, .69), (.44, .19, .020), MA2); tab((0, .60, .725), (.40, .055, .014), AM)
for z in (-.78, .62): M.add(0, tubo([(-.52, .31, z), (.52, .31, z)], .030, 6), NE, c)
M.add(0, tubo([V(.17*np.cos(t), .52+.17*np.sin(t), -1.13) for t in np.linspace(0, 2*np.pi, 15)], .062, 7, 0, tapa=False), HU, c)       # llanta de defensa
M.add(0, tubo([(-.30, .47, -1.02), (.30, .47, -1.02)], .026, 5), NE, c)
for x in (-.27, .27): M.add(0, torno([(0, -.06), (.06, -.05), (.080, .0), (.082, .025), (.070, .034)], (x, .76, -.92), (0, .05, -1), 12), AC, c); M.add(0, torno([(.074, .028), (.04, .044), (0, .047)], (x, .76, -.92), (0, .05, -1), 12), FA, c)
# cajón de asiento, respaldo de tablas, motor, tanque, escape, saco y mazorcas
tab((0, .60, .30), (.26, .14, .20), MA2); tab((0, .755, .29), (.27, .022, .22), RJ)
for x in (-.19, 0, .19): tab((x, .95, .53), (.080, .19, .016), MA if x else VD, rx(.10))
tab((0, 1.03, .555), (.29, .035, .014), MA2, rx(.10))
o_ = V(-.18, .64, .92); M.add(0, malla(caja(o_, (.13, .10, .13), .03), o_-.2, o_+.2, .026, 40), AC, c); M.add(0, torno([(.10, 0), (.125, .02), (.125, .06), (.05, .085), (0, .085)], o_+V(0, .10, 0), (0, 1, 0), 14), RJ, c); M.add(0, tubo([o_+V(-.12, .0, .05), o_+V(-.22, .02, .08), o_+V(-.24, .16, .12)], [.028, .034, .042], 7, 6), AC, c); tab((0, .50, .92), (.44, .020, .20), MA2)
s_ = V(.20, .70, .92); M.add(0, malla(une([eli(s_, (.17, .20, .15)), cap(s_+V(0, .16, 0), s_+V(.01, .27, .01), .05, .085)], .05), s_-.35, s_+.42, .022, 120), SA, c)
for x, z, y in ((-.03, .02, .33), (.05, -.02, .35), (.02, .06, .31)): M.add(0, tubo([s_+V(x*.5, .20, z*.5), s_+V(x, y-.03, z), s_+V(x*1.5, y+.05, z*1.4)], [.030, .032, .008], 6), MZ, c)
M.add(0, tubo([(-.44, .84, .50), (-.46, .90, .30), (-.455, .84, -.10), (-.445, .82, -.40)], .013, 4, 9), CU, c, espejo=True)        # mecate de baranda
for x in (-.34, .34): M.add(0, torno([(.050, -.02), (.050, .02), (.0, .032)], (x, .70, .715), (0, 0, 1), 9), RJ, c)
DI = V(0, .95, -.42); ej, wr = volante(M, DI, NE, MA2)
HC, NK, CD, TO, sh, el, tor, br, bi = chico(M, wr, CAM, PI, JE); manos(M, wr, PI); cinto(M, NE)
G = [[V(.13+x, .90-.20*t, .425+.02*np.sin(x*40)+.04*t) for x in np.linspace(-.06, .06, 5)] for t in np.linspace(0, 1, 5)]; M.add(2, lamina(G, .010, 70), TR, 'trapo')
# casco rojo con pelo negro parado que se asoma adelante y atrás
rng = np.random.default_rng(4); casco(M, HC, CAS, 440, visera=0); cc = HC+V(0, .115, .055)
for i, x in enumerate(np.linspace(-.17, .17, 9)): M.add(2, tubo([HC+V(x, .185, -.215+1.1*x*x), HC+V(x*1.12+.008*(i % 3-1), .135, -.262+1.1*x*x), HC+V(x*1.18+.02*(i % 2-.5), .080-.02*(i % 2), -.262+1.1*x*x)], [.030, .026, .001], 5), PE, 'cabeza')
for i, t in enumerate(np.linspace(.12, np.pi-.12, 13)): d = V(np.cos(t), 0, np.sin(t)); r_ = V(.245, 0, .262); M.add(2, tubo([HC+d*r_+V(0, .10, .035), HC+d*r_*1.02+V(0, -.02, .035), HC+d*r_*(1.03+.05*(i % 2))+V(0, -.155-.03*((i*2) % 3), .03)], [.040, .040, .001], 5), PE, 'cabeza')
M.add(2, malla(quita(eli(HC+V(0, -.01, .03), (.236, .235, .235)), lambda P: P[..., 2]-HC[2]+.0-.35*np.maximum(0, HC[1]-P[..., 1])*0), HC-V(.3, .3, .05), HC+V(.3, .3, .32), .024, 90, .5), PE, 'cabeza')
M.add(2, tubo([cc+V(.285, .035, -.06), cc+V(.30, .055, .0), cc+V(.285, .035, .06)], .012, 4), AM, 'cabeza', espejo=True)
correa(M, HC, NE); cabeza_chico(M, HC, PI, W, HT)
M.tabla = [(MA, .75, 0, ''), (MA2, .8, 0, ''), (VD, .5, 0, 'pintura'), (AM, .45, 0, 'pintura'), (HU, .9, 0, ''), (RI, .4, .2, ''), (NE, .55, .1, ''), (AC, .35, .85, 'oxido'), (RJ, .32, 0, ''), (FA, .10, 0, ''), (SA, .93, 0, 'tela'), (MZ, .5, 0, ''), (CU, .9, 0, ''), (CAM, .92, 0, 'tela'), (PI, .58, 0, ''), (PE, .6, 0, 'pelo'), (CAS, .20, 0, 'casco'), (JE, .9, 0, 'tela'), (TI, .96, 0, 'tinta'), (TR, .95, 0, 'tela')]
fin(M, SAL, 'beto', W, HT, FR, R, RU, HC, huesos4(sh, el, wr, CD, TO, NK, DI, RU, dict(trapo=V(.13, .90, .42))), ej, dict(trapo='cadera'), dict(limpia=[[PI, .20, 0, .74], [CAM, .45, 3]], neutro=[[PE, .5]], cara=1.02, sat_cara=.92, ojos=[.17, .0, .12]))
