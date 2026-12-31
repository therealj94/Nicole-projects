"""Camila y su buggy anaranjado de tubos, diseño propio: nariz corta, jaula baja, motor a la vista y cajón de libros y mapas. python modela.py carpeta_trabajo"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..'); from lib_malla import *
SAL = sys.argv[1]; W, HT, FR = 1024, 832, 288; M = Modelo(HU4+['pelo'])
NA, CR, HU, AC, NE, MA, FA, RJ, ZI, LI, CU = (232, 104, 28), (240, 230, 206), (30, 29, 28), (152, 154, 154), (34, 33, 33), (150, 100, 58), (250, 244, 220), (205, 32, 26), (110, 112, 116), (60, 96, 150), (124, 66, 44)
CAM, PI, PE, CAS, LEN, JE, TI = (238, 222, 206), (214, 152, 116), (74, 44, 30), (236, 96, 20), (22, 21, 22), (62, 92, 134), (8, 8, 8)
R, RU = .34, [V(.60, .34, -.76), V(.62, .34, .62)]; c = 'cuerpo'; rueda(M, R, .24, .165, HU, CR, 16)
fu = une([caja((0, .55, -.70), (.30, .10, .42), .09), caja((0, .52, .02), (.44, .17, .56), .10)], .16); den = quita(caja((0, .82, .10), (.36, .38, .48), .08), lambda P: P[..., 1]*0+1); M.add(0, malla(quita(fu, caja((0, .82, .10), (.37, .38, .47), .08), .012), (-.55, .3, -1.2), (.55, .8, .7), .026, 380, .3), NA, c)
M.add(0, guardafango(RU[0], .42, .46, .72, -1.15, .85, 7), NA, c, espejo=True); M.add(0, guardafango(RU[1], .42, .48, .75, -.95, 1.15, 7), NA, c, espejo=True)
for q, g in (([(.42, .66, -.52), (.45, .98, -.40), (.47, 1.06, .10), (.44, 1.10, .60), (.40, .66, .74)], .026), ([(.45, .56, -.52), (.56, .50, -.20), (.56, .50, .20), (.46, .54, .46)], .028)): M.add(0, tubo(q, g, 5, 8), CR, c, espejo=True)
for q in ([(-.45, .98, -.40), (.45, .98, -.40)], [(-.44, 1.10, .60), (.44, 1.10, .60)], [(-.42, .80, .68), (.42, .80, .68)]): M.add(0, tubo(q, .024, 6), CR, c)
M.add(0, tubo([(-.42, .44, -1.02), (-.36, .60, -1.24), (.36, .60, -1.24), (.42, .44, -1.02)], .028, 6, 0), CR, c); M.add(0, tubo([(-.40, .44, -1.08), (.40, .44, -1.08)], .028, 6), CR, c)     # defensa
for z, x in ((-.76, .56), (.62, .58)): M.add(0, tubo([(-x, .34, z), (x, .34, z)], .034, 6), NE, c)
M.add(0, tubo([(.44, .38, -.72), (.28, .70, -.62)], [.036, .030], 7), RJ, c, espejo=True); M.add(0, tubo([(.46, .40, .66), (.34, .86, .60)], [.040, .034], 7), RJ, c, espejo=True)
for x in (-.20, .20): M.add(0, torno([(0, -.075), (.07, -.06), (.098, .0), (.100, .03), (.088, .040)], (x, .74, -1.02), (0, .05, -1), 11), AC, c); M.add(0, torno([(.092, .034), (.05, .052), (0, .056)], (x, .74, -1.02), (0, .05, -1), 11), FA, c)
M.add(0, malla(caja((0, .52, .80), (.20, .13, .16), .04), (-.3, .3, .55), (.3, .75, 1.05), .028, 60), ZI, c); M.add(0, torno([(.13, 0), (.15, .02), (.15, .07), (.06, .09), (0, .09)], (0, .56, .95), (0, 0, 1), 11), AC, c)       # motor y ventilador
M.add(0, tubo([(.18, .50, .80), (.30, .44, .92), (.34, .52, 1.08), (.34, .64, 1.18)], [.030, .034, .038, .046], 7, 6), AC, c, espejo=True)
M.add(0, malla(quita(caja((0, .885, .84), (.30, .095, .16), .015), caja((0, .95, .84), (.275, .10, .135), .01)), (-.36, .74, .62), (.36, 1.02, 1.06), .020, 90), MA, c)
for i, (x, h, k_) in enumerate(((-.20, .15, RJ), (-.13, .17, LI), (-.06, .14, CU), (.01, .16, (70, 120, 84)))): M.add(0, malla(caja((x, .84+h/2, .84), (.030, h/2+.03, .105), .008), (x-.06, .74, .68), (x+.06, 1.12, 1.0), .018, 20), k_, c)
for x, y in ((.12, .98), (.19, 1.00)): M.add(0, tubo([(x, .84, .80), (x+.02, y+.10, .88)], .030, 7), CR, c)       # mapas enrollados
for x in (-.36, .36): M.add(0, torno([(.055, -.02), (.055, .02), (.0, .035)], (x, .70, .70), (0, 0, 1), 9), RJ, c)
M.add(0, malla(une([caja((0, .66, .30), (.26, .05, .20), .04), caja((0, .86, .50), (.25, .20, .05), .05)], .03), (-.36, .55, .04), (.36, 1.12, .62), .028, 90), CU, c)
M.add(0, tubo([(.45, .98, -.40), (.58, 1.04, -.42)], .010, 4), NE, c, espejo=True); M.add(0, torno([(0, -.02), (.06, -.012), (.066, .008), (.0, .016)], (.62, 1.06, -.42), (0, 0, 1), 12), NA, c, espejo=True)
DI = V(0, .95, -.42); ej, wr = volante(M, DI, NE, AC)
HC, NK, CD, TO, sh, el, tor, br, bi = chico(M, wr, CAM, PI, JE, manga=1, meta=520); manos(M, wr, PI)
todo = une([f for _, f in tor], .035); fu_ = lambda P: np.minimum(P[..., 1]-1.045, np.maximum.reduce([P[..., 1]-1.185, np.abs(P[..., 0])-.105-.3*np.maximum(0, 1.10-P[..., 1])]))      # overol: peto adelante y atrás
M.add(2, malla(quita(lambda P: todo(P)-.026, lambda P: -fu_(P)), (-.3, .70, -.2), (.3, 1.30, .5), .016, 190, .4), JE, pesos(M, tor)); M.add(2, tubo([(.085, 1.17, -.075), (.115, 1.285, .0), (.110, 1.295, .10), (.075, 1.18, .235)], .017, 4, 8), JE, 'torso', espejo=True); cinto(M, NE)
# pelo largo y ondulado: melena atrás y dos mechones al frente
L = [eli(HC+V(0, .03, .05), (.262, .262, .245)), eli(HC+V(0, -.16, .13), (.245, .22, .135))]
for x, z, l, f in ((-.20, .13, .50, 0), (-.12, .20, .58, 1), (-.04, .22, .62, 2), (.05, .22, .60, 3), (.13, .20, .56, 4), (.205, .13, .52, 5), (.235, -.02, .50, 6), (-.235, -.02, .52, 7)):
    P = [HC+V(x*(1+.10*t)+.020*np.sin(t*7+f), -.05-l*t, z+.035*np.sin(t*5.5+f*1.3)*(t > .1)) for t in np.linspace(0, 1, 6)]; L += [cap(P[i], P[i+1], .070*(1-.10*i), .070*(1-.10*(i+1))) for i in range(5)]
pelo = quita(une(L, .02), une([eli(HC+V(0, -.055, -.21), (.200, .245, .26)), cap(HC+V(0, -.2, -.05), HC+V(0, -.6, -.10), .125)], .03), .015); cc0 = HC+V(0, .115, .055); pelo = quita(pelo, lambda P: np.maximum(eli(cc0, (.40, .34, .42))(P), cc0[1]+.058-.16*(P[..., 2]-cc0[2])-P[..., 1])); M.add(2, malla(pelo, HC-V(.42, .78, .32), HC+V(.42, .34, .42), .019, 470, .45), PE, 'pelo')
casco(M, HC, CAS, 420, visera=.085, colv=CAS); 
G = lambda x0: [[cc0+V(x, .273*np.sqrt(1-(x/.312)**2)*np.cos(t), .330*np.sqrt(1-(x/.312)**2)*np.sin(t)) for x in (x0-.024, x0+.024)] for t in np.linspace(-1.12, 1.44, 13)]
M.add(2, lamina(G(.062), .008, 80), CR, 'cabeza', espejo=True); correa(M, HC, NE); lentes(M, HC, LEN); cabeza_chico(M, HC, PI, W, HT, orejas=False)
M.tabla = [(NA, .26, 0, 'pintura'), (CR, .38, 0, ''), (HU, .9, 0, ''), (AC, .32, .9, ''), (NE, .55, .1, ''), (MA, .72, 0, ''), (FA, .10, 0, ''), (RJ, .32, 0, ''), (ZI, .5, .7, ''), (LI, .7, 0, ''), (CU, .55, 0, ''), ((70, 120, 84), .7, 0, ''), (CAM, .92, 0, 'tela'), (PI, .58, 0, ''), (PE, .62, 0, 'pelo'), (CAS, .20, 0, 'casco'), (LEN, .25, 0, ''), (JE, .9, 0, 'tela'), (TI, .96, 0, 'tinta')]
fin(M, SAL, 'camila', W, HT, FR, R, RU, HC, huesos4(sh, el, wr, CD, TO, NK, DI, RU, dict(pelo=HC+V(0, .10, .04))), ej, dict(pelo='cabeza'), dict(limpia=[[CAM, .075, 0, .80], [PI, .20, 0, .74]], cara=1.02, sat_cara=.92, ojos=[.18, .0, .115]))
