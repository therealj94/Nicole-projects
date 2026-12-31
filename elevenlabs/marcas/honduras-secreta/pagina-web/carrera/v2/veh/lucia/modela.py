"""Lucía y su busito abierto, diseño propio: tina de dos colores con flores pintadas, defensas de madera, tres faritos y lona enrollada. python modela.py carpeta_trabajo"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..'); from lib_malla import *
SAL = sys.argv[1]; W, HT, FR = 1024, 832, 288; M = Modelo(HU4+['pelo'])
AM, TU, RO, CR, MA, HU, AC, CU, NE, FA, RJ = (236, 178, 52), (40, 160, 158), (226, 108, 110), (240, 230, 206), (150, 100, 58), (30, 29, 28), (152, 154, 154), (124, 66, 44), (34, 33, 33), (250, 244, 220), (205, 32, 26); LO = (214, 74, 96)
CAM, PI, PE, CAS, LEN, JE, TI = (240, 204, 74), (168, 106, 68), (40, 26, 20), (26, 150, 152), (22, 21, 22), (72, 104, 142), (8, 8, 8)
R, RU = .30, [V(.52, .30, -.66), V(.52, .30, .64)]
rueda(M, R, .19, .175, HU, CR, 16)
# tina: caja muy redonda, abierta arriba, con pasos de rueda
dz = V(0, .56, .0); fu = une([caja(dz+V(0, .0, .02), (.60, .27, 1.10), .15), caja(dz+V(0, -.02, -.95), (.52, .20, .22), .16)], .08); den = quita(caja(dz+V(0, .24, .16), (.525, .36, .90), .10), une([hueco_llanta(p, .40, .20) for p in RU], 0)); pas = [hueco_llanta(p, .350, .30) for p in RU]
tina = quita(quita(fu, den, .01), une(pas, 0), .012); ar, ab = corta(malla(tina, (-.7, .2, -1.3), (.7, .92, 1.2), .030, 720, .3), .625); M.add(0, ar, AM, 'cuerpo'); M.add(0, ab, TU, 'cuerpo')
for y, g, c in ((.625, .020, RO), (.805, .026, CR)):       # filete y borde
    e_ = .03 if y > .7 else 0; q = [V(x*(1-e_/.6), y, z*(1-e_)) for x, z in ((-.60, -.70), (-.60, .92), (-.44, 1.115), (.44, 1.115), (.60, .92), (.60, -.70), (.44, -1.06), (-.44, -1.06), (-.60, -.70))]; q = [q[0]]+[p for a, b in zip(q[:-1], q[1:]) for p in ([b] if np.linalg.norm(b-a) < .5 else [(a+b)/2, b])]; M.add(0, tubo(q, g, 5, 0, tapa=False), c, 'cuerpo')
for z in (-1.20, 1.16): M.add(0, malla(caja((0, .335, z), (.56, .055, .035), .02), (-.62, .24, z-.08), (.62, .43, z+.08), .024, 44), MA, 'cuerpo')     # defensas de tabla
for x, r in ((-.36, .078), (.36, .078), (0, .058)): M.add(0, torno([(r*.8, -.05), (r*1.12, .0), (r*.95, .025)], (x, .60, -1.15), (0, 0, -1), 12), AC, 'cuerpo'); M.add(0, torno([(r*.95, .018), (0, .036)], (x, .60, -1.15), (0, 0, -1), 12), FA, 'cuerpo')
for x in (-.44, .44): M.add(0, torno([(.062, -.02), (.062, .02), (.03, .035), (0, .035)], (x, .55, 1.115), (0, 0, 1), 10), RJ, 'cuerpo')
# parabrisas de una pieza, solo el marco, y espejos redondos
M.add(0, tubo([(-.50, .82, -.80), (-.50, 1.18, -.66), (-.38, 1.29, -.62), (.38, 1.29, -.62), (.50, 1.18, -.66), (.50, .82, -.80)], .020, 5, 0), CR, 'cuerpo')
M.add(0, tubo([(-.52, .80, .98), (-.52, 1.20, .96), (-.40, 1.30, .955), (.40, 1.30, .955), (.52, 1.20, .96), (.52, .80, .98)], .020, 5, 0), CR, 'cuerpo'); M.add(0, tubo([(.505, 1.22, -.64), (.52, 1.235, .15), (.515, 1.23, .955)], .016, 5), CR, 'cuerpo', espejo=True); M.add(0, tubo([(.54, .81, .30), (.52, 1.235, .30)], .016, 4), CR, 'cuerpo', espejo=True)     # marcos de ventana del busito, sin techo
M.add(0, tubo([(.50, .98, -.74), (.64, 1.03, -.74)], .010, 4), NE, 'cuerpo', espejo=True); M.add(0, malla(eli((.68, 1.05, -.74), (.062, .062, .022)), (.6, .96, -.8), (.77, 1.14, -.68), .018, 36), CR, 'cuerpo', espejo=True)
# lona de rayas enrollada atrás, canasto con flores, banca y volante
lo = tubo([(-.50, .925, .96), (-.485, .925, .96), (-.16, .925, .975), (.16, .925, .975), (.485, .925, .96), (.50, .925, .96)], [.05, .088, .088, .088, .088, .05], 9); M.add(0, lo, lambda p: LO if int(abs(p[0]+9)*6.2) % 2 else CR, 'cuerpo')
for x in (-.30, .30): M.add(0, tubo([(x, .83, 1.03), (x, .925, 1.066), (x, 1.02, .97), (x, .925, .872)], .012, 4), CU, 'cuerpo')
M.add(0, malla(une([caja((0, .62, .34), (.42, .06, .22), .05), caja((0, .84, .53), (.40, .20, .055), .05)], .03), (-.48, .52, .08), (.48, 1.08, .64), .03, 130), CU, 'cuerpo')
DI = V(0, .95, -.42); ej = nrm(V(0, .62, .78)); a_ = V(1, 0, 0); b_ = np.cross(ej, a_); RV = .165
M.add(0, tubo([DI+RV*(a_*np.cos(t)+b_*np.sin(t)) for t in np.linspace(0, 2*np.pi, 15)], .017, 5, 0, tapa=False), NE, 'volante'); M.add(0, tubo([DI-a_*RV, DI+a_*RV], .013, 4), AC, 'volante'); M.add(0, tubo([DI, DI-ej*.34], .020, 5), NE, 'cuerpo')
# ---------- Lucía ----------
HC, NK, CD, TO = V(0, 1.605, -.01), V(0, 1.31, .055), V(0, .88, .26), V(0, 1.00, .22); sh, el = V(.180, 1.215, .06), V(.345, 1.03, -.05); GR = DI+a_*.150+b_*.06; wr = GR+V(.015, .02, .085)
tor = [('cadera', cap((0, .84, .26), (0, .96, .24), .165, .168, ((0, 0, 1), .84))), ('torso', cap((0, 1.02, .20), (0, 1.18, .09), .170, .155, ((0, 0, 1), .84))), ('torso', cap((0, 1.19, .08), (0, 1.29, .05), .115, .078))]
br = [('hombro_d', cap(sh-V(.03, 0, 0), sh+(el-sh)*.42, .086, .088)), ('hombro_d', cap(sh+(el-sh)*.3, el, .054, .050)), ('codo_d', cap(el, wr, .050, .042))]; bi = [(n[:-1]+'i', espejo(f)) for n, f in br]; ma = une([espejo(br[0][1]), br[0][1], *[f for _, f in tor]], .03)
M.add(2, malla(une([une([f for _, f in tor+[br[0], bi[0]]], .035), *[f for _, f in br[1:]+bi[1:]]], .006), (-.5, .72, -.45), (.5, 1.40, .5), .016, 620), lambda p: CAM if ma(p[None])[0] < .012 else PI, pesos(M, tor+br+bi))
M.add(2, tubo([NK+V(0, -.05, .0), HC+V(0, -.13, .03)], [.066, .060], 8, tapa=False), PI, 'cabeza')
M.add(2, malla(cap((.10, .82, .20), (.13, .80, -.22), .095, .075), (.0, .68, -.34), (.25, .95, .33), .022, 40), JE, 'cadera', espejo=True)
M.add(2, tubo([(-.17, 1.27, .16), (-.115, 1.255, -.055), (0, 1.08, -.005), (.155, .93, .085)], .017, 4, 7), NE, 'torso')           # cinturón de seguridad
manos(M, wr, PI)
# colochos: muchos bultos sobre un volumen grande, abiertos en la cara
rng = np.random.default_rng(7); bu = [eli(HC+V(0, .02, .07), (.300, .300, .270)), eli(HC+V(0, -.14, .10), (.330, .200, .235))]
for i in range(90):
    y = 1-2*(i+.5)/90; t = i*2.39996; q = V(np.sqrt(1-y*y)*np.cos(t), y, np.sqrt(1-y*y)*np.sin(t)); p = q*V(.335, .300, .295)*(1 if y > -.1 else 1.03)+V(0, -.02-.05*(y < 0), .07); r = rng.uniform(.062, .088)
    if p[2] < -.09 and abs(p[0]) < .235 and p[1] < .17: continue
    if p[1] < -.32: continue
    bu.append(eli(HC+p, (r, r, r)))
pelo = quita(une(bu, .014), une([eli(HC+V(0, -.045, -.20), (.215, .235, .26)), cap(HC+V(0, -.2, -.05), HC+V(0, -.5, -.12), .13)], .03), .02)
# casco de media concha con visera corta; los colochos salen por todos lados
cc = HC+V(0, .115, .055); BO = lambda P: P[..., 1]-(cc[1]+.045-.16*(P[..., 2]-cc[2])); pelo = quita(pelo, quita(eli(cc, (.40, .25, .42)), lambda P: BO(P)-.0)) if 0 else quita(pelo, lambda P: np.maximum(eli(cc, (.40, .34, .42))(P), cc[1]+.062-.16*(P[..., 2]-cc[2])-P[..., 1])); P_, N_, F_ = malla(pelo, HC-V(.5, .48, .42), HC+V(.5, .46, .48), .017, 1500, .5); M.add(2, (P_, nrm(N_*.35+nrm(P_-HC-V(0, -.05, .07))*.65), F_), PE, 'pelo')
con = quita(eli(cc, (.330, .270, .335)), lambda P: P[..., 1]-(cc[1]+.045-.16*(P[..., 2]-cc[2]))); con = quita(con, eli(cc-V(0, .03, 0), (.305, .25, .31))); M.add(2, malla(con, cc-V(.4, .1, .42), cc+V(.4, .33, .42), .016, 300, .5), CAS, 'cabeza')
G = [[cc+V(x, .112-.55*x*x-.02*t, -.300-.115*t*(1-(x/.27)**2*.6)+1.25*x*x*(1-.3*t)) for x in np.linspace(-.20, .20, 8)] for t in np.linspace(0, 1, 4)]; M.add(2, lamina(G, .014, 70), CAS, 'cabeza')
M.add(2, tubo([HC+V(.268, .09, .0), HC+V(.215, -.12, -.04), HC+V(.14, -.225, -.09), HC+V(0, -.268, -.13)], .010, 3, 6), NE, 'cabeza', espejo=True)
# lentes grandes
for s in (1,):
    c = HC+V(.100, .000, -.262); q = []
    for t in np.linspace(0, 2*np.pi, 15): x, y = np.sign(np.cos(t))*abs(np.cos(t))**.75*.092, np.sign(np.sin(t))*abs(np.sin(t))**.75*.083; q.append(c+V(x, y, .55*max(0, x)**1.0*.55))
    M.add(2, tubo(q, .0115, 4, 0, tapa=False), LEN, 'cabeza', espejo=True); M.add(2, tubo([c+V(.088, .03, .03), HC+V(.222, .04, -.10), HC+V(.24, .03, .02)], .010, 4), LEN, 'cabeza', espejo=True)
M.add(2, tubo([HC+V(-.014, .012, -.266), HC+V(.014, .012, -.266)], .011, 4), LEN, 'cabeza'); M.add(2, tubo([HC+V(-.05, .070, -.258), HC+V(.05, .070, -.258)], .009, 4), LEN, 'cabeza')
ca = une([eli(HC+V(0, -.02, .0), (.222, .250, .240)), eli(HC+V(0, -.150, -.105), (.128, .100, .118)), eli(HC+V(.108, -.090, -.150), (.078, .068, .072)), eli(HC+V(-.108, -.090, -.150), (.078, .068, .072))], .06)
ca = une([ca, eli(HC+V(.092, .010, -.182), (.064, .066, .054)), eli(HC+V(-.092, .010, -.182), (.064, .066, .054))], .035); ca = une([ca, eli(HC+V(0, -.066, -.240), (.044, .032, .034)), eli(HC+V(0, -.145, -.224), (.072, .036, .022))], .022); ca = quita(ca, lambda P: -(P[..., 2]-HC[2]-.015))
cara(M, malla(ca, HC-V(.32, .36, .36), HC+V(.32, .3, .06), .011, 440, .35), HC, PI, W, HT)
M.tabla = [(AM, .26, 0, 'pintura'), (TU, .28, 0, 'pintura'), (RO, .35, 0, ''), (CR, .40, 0, ''), (MA, .7, 0, ''), (HU, .88, 0, ''), (AC, .35, .85, ''), (CU, .55, 0, ''), (NE, .55, .1, ''), (FA, .10, 0, ''), (RJ, .22, 0, ''), (LO, .9, 0, ''), (CAM, .92, 0, 'tela'), (PI, .58, 0, ''), (PE, .72, 0, 'pelo'), (CAS, .22, 0, 'casco'), (LEN, .25, 0, ''), (JE, .9, 0, ''), (TI, .96, 0, 'tinta')]
print(M.cuenta(), 'con 4 llantas', sum(M.cuenta().values())+3*M.cuenta()[1])
sin_ocultos(M, SAL+'/lucia_vistos.json'); empaqueta(M, W, HT, FR=FR, esc={0: .80, 1: 1.0, 2: 1.35}); guarda(M, SAL+'/lucia', dict(W=W, H=HT, FR=FR, R=R, quien='lucia', ajuste=dict(limpia=[[TU, .45, 7], [PE, .55, 0], [PI, .20, 0, .74], [CAS, .5, 14]], cara=1.04, sat_cara=.90, ojos=[.18, .0, .125]), HC=HC.tolist(), ruedas=[[RU[0].tolist(), 'rueda_dd', 1], [(RU[0]*V(-1, 1, 1)).tolist(), 'rueda_di', -1], [RU[1].tolist(), 'rueda_td', 1], [(RU[1]*V(-1, 1, 1)).tolist(), 'rueda_ti', -1]], padre={**PA4, 'pelo': 'cabeza'}, tabla=M.tabla, piv=huesos4(sh, el, wr, CD, TO, NK, DI, RU, dict(pelo=HC+V(0, .10, .04))), eje=ej.tolist()))
