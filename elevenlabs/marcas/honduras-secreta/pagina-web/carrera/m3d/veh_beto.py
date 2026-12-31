"""Carretón de Beto: tablas, cajón de fruta, motor de bomba de agua y la cubeta con que lava el mototaxi de su papá."""
from chasis import *
limpia(); M = comunes(); maderas(); C = 'cuerpo'; amar = pintura('amarillo', (238, 172, 34)); azul = pintura('azulp', (30, 92, 160)); mat('trapo', (226, 206, 180), rug=.95, relieve=.8, var=.15, polvo=.1); mat('motor', (74, 78, 80), rug=.5, met=.6, var=.2, mugre=.9, polvo=.3, gasto=.4, cgasto=(150, 146, 140)); mat('cobre', (176, 98, 52), rug=.35, met=.9, mugre=.7, polvo=.1); mat('cubeta', (52, 150, 196), rug=.42, var=.08, mugre=.6, polvo=.3, gasto=.3, cgasto=(140, 196, 214)); mat('agua', (150, 196, 206), rug=.06, polvo=0, mugre=.1)
R = ruedas4(M, .60, -.78, .62, .62, .31, .17, .36, .22, rin=('rin_a', 'rin_a'), rr=.60, radios=(6, 6), yb=.46) if mat('rin_a', (226, 60, 40), rug=.4, mugre=.7, polvo=.4, gasto=.5) else 0
# piso de tablas y largueros
for i in range(4): tabla(M, ((i-1.5)*.165, .455, -.12), (.158, .045, 1.95+(.05 if i % 2 else 0)), peso=.9)
for s in (-1, 1): tabla(M, (s*.25, .405, -.10), (.075, .07, 1.9), m='tabla_v', peso=.5)
for z in (-.78, .62): tabla(M, (0, .372, z), (.86, .055, .11), m='tabla_v', peso=.5)
# costados: tablas pintadas, más altas atrás
for s in (-1, 1):
    for y, z0, z1, m in ((.545, -.66, .78, 'tabla_t'), (.68, -.46, .78, 'tabla_t'), (.815, .02, .78, 'tabla')): tabla(M, (s*.345, y, (z0+z1)/2), (.035, .128, z1-z0), m=m, peso=1.2)
    for z in (-.40, .10, .72): tabla(M, (s*.318, .66, z), (.03, .40 if z > 0 else .30, .055), m='tabla_v', peso=.6); tornillos(M, C, [(s*.364, y, z) for y in (.545, .68)+((.815,) if z > 0 else ())], (s, 0, 0), .011)
# trompa: cajón inclinado con faro de lata
for i in range(3): tabla(M, ((i-1)*.20, .60-.0*i, -.72), (.193, .035, .56), rx(-.36), 'tabla_t' if i != 1 else 'tabla', peso=1.2)
for i, y in enumerate((.50,)): tabla(M, (0, y, -.985), (.64, .10, .035), m='tabla', peso=1.1)
for s in (-1, 1): tabla(M, (s*.31, .56, -.72), (.03, .17, .50), m='tabla_t', peso=1.)
faro(M, (0, .665, -.99), .088, (0, .06, -1), aro='cobre', prof=.13); M.add(C, tubo([(0, .50, -.95), (0, .60, -.95)], .02, 6), 'hierro'); M.add(C, tubo([(-.40, .43, -.96), (-.33, .42, -1.10), (0, .42, -1.15), (.33, .42, -1.10), (.40, .43, -.96)], .028, 8, 13), 'hierro', peso=.8)
for s in (-1, 1): M.add(C, tubo([(s*.22, .42, -1.12), (s*.20, .45, -.92)], .018, 6), 'hierro')
for s in (-1, 1): M.add(C, tubo([(s*(.10+.012*i)+.0, .42+.036*np.cos(i*1.5708), -1.146+.036*np.sin(i*1.5708)) for i in range(17)], .010, 5), 'mecate', peso=.6)
# asiento con saco de café y respaldo de cajón
M.add(C, cojin((0, .545, .10), (.50, .13, .46)), 'yute', peso=1., uv=None)
for i in range(3): tabla(M, (0, .66+i*.125, .345+i*.022), (.54, .108, .03), rx(.17), 'tabla', peso=1.2)
for s in (-1, 1): tabla(M, (s*.23, .74, .375), (.05, .46, .035), rx(.17), 'tabla_v', peso=.7)
m, t = volante(M, (0, .83, -.33), .135, .95)
# motor de bomba atrás: aletas, polea, tanque, escape
mc = V(-.10, .66, .60); M.add(C, caja(mc+V(0, -.10, 0), (.26, .12, .26), b=.02), 'motor')
for i in range(6): M.add(C, caja(mc+V(0, -.03+i*.03, 0), (.225-.012*i, .014, .225-.012*i), b=.004), 'motor', peso=.6)
M.add(C, caja(mc+V(0, .06, 0), (.13, .20, .13), b=.01), 'motor', peso=.4); M.add(C, torno([(0, -.10), (.075, -.095), (.09, -.07), (.09, .07), (.075, .095), (0, .10)], mc+V(.0, .215, .0), (1, 0, 0), 16), amar, peso=1.3); M.add(C, torno([(.028, 0), (.028, .022), (0, .026)], mc+V(0, .30, 0), (0, 1, 0), 10), 'cromo', cierra=False)
M.add(C, torno([(0, .0), (.085, 0), (.098, .012), (.098, .03), (.075, .036), (.02, .034), (0, .05)], mc+V(0, .02, .13), (0, 0, 1), 18), azul, peso=1.1, cierra=False); tornillos(M, C, [mc+V(.075*np.cos(a), .02+.075*np.sin(a), .165) for a in np.arange(0, 2*pi, pi/3)], (0, 0, 1), .009)
M.add(C, tubo([mc+V(-.10, .0, .02), mc+V(-.19, .03, .06), mc+V(-.20, .04, .20), mc+V(-.20, .10, .32), mc+V(-.20, .24, .36)], .024, 8, 14), 'cobre'); M.add(C, tubo([mc+V(-.195, .035, .10), mc+V(-.20, .05, .24)], [.044, .044], 10), 'hierro')
# cubeta con trapo y cepillo
bc = V(.19, .485, .66); M.add(C, torno([(0, 0), (.098, 0), (.104, .02), (.128, .215), (.140, .22), (.140, .235), (.122, .235), (.115, .19)], bc, (0, 1, 0), 22), 'cubeta', peso=1.3, cierra=False); M.add(C, torno([(0, .195), (.117, .195)], bc, (0, 1, 0), 18), 'agua', cierra=False, peso=.6)
M.add(C, tubo([bc+V(.135*np.cos(a), .225+.10*np.sin(a)*.4-.0, .135*np.sin(a)*.98) for a in np.linspace(pi*1.02, pi*-.02+0, 11)], .006, 5), 'acero'); q = [[bc+V(x, y+.012*np.sin(x*60), z+.010*np.cos(x*50)) for x in np.linspace(-.07, .06, 6)] for y, z in ((.20, .07), (.245, .115), (.245, .145), (.17, .150), (.08, .146), (.03, .150))]; M.add(C, concha(q, .008), 'trapo', peso=1.2, duro=70)
for s in (-1, 1): calavera(M, (s*.345, .60, .80), .042); M.add(C, tubo([(s*.33, .60, .70), (s*.345, .60, .79)], .012, 5), 'negro')
tabla(M, (0, .535, .80), (.66, .13, .035), m='tabla', peso=1.4); M.add(C, tubo([(-.42, .42, .72), (-.36, .42, .90), (.36, .42, .90), (.42, .42, .72)], .026, 8, 11), 'hierro', peso=.8)
# banderín de caña
M.add(C, tubo([(-.31, .70, .76), (-.33, 1.2, .80), (-.36, 1.62, .88)], [.012, .009, .006], 6), 'tabla', peso=.6); P = [[V(-.36+.02*np.sin(a*5), 1.60-.02*a+b*.10*(1-a), .88+.30*a) for a in np.linspace(0, 1, 8)] for b in (1, .33, -.33, -1)]; M.add(C, concha(P, .004)[:2], azul, peso=1., duro=70)
c_, z = ninio(M, 'beto', (0, .60, .12), m, ((-.12, .53, -.46), (.12, .53, -.46)), dict(camisa=dict(base=(238, 178, 50)), manga='corta', pantalon=dict(base=(66, 98, 142)), pierna='corta', zapato=(58, 56, 60), guante=(96, 60, 38)), eje_m=t, incl=-.10, asi=.02)
def dib(d):
    d.ellipse([92, 92, 292, 292], fill=(244, 238, 220)); d.line([(150, 234), (234, 150)], fill=(30, 92, 160), width=30); d.ellipse([206, 118, 268, 180], fill=(30, 92, 160)); d.ellipse([116, 204, 178, 266], fill=(30, 92, 160)); d.polygon([(236, 118), (268, 118), (268, 150), (244, 142)], fill=(244, 238, 220)); d.polygon([(116, 234), (116, 266), (148, 266), (140, 242)], fill=(244, 238, 220))
casco_(M, 'cabeza', c_, 'beto', (222, 60, 40), (244, 236, 214), dib)
if __name__ == '__main__': saca('veh_beto', M, R)
