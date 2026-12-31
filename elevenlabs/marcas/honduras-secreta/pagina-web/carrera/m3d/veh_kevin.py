"""Moto de Kevin: escrambler de diseño propio, tanque de gota, dos resortes atrás, asiento de cuero y cobija lenca amarrada en la parrilla."""
from chasis import *
limpia(); M = comunes(); C = 'cuerpo'; azul = pintura('azul', (24, 86, 176)); pintura('crema', (240, 228, 200)); mat('motor', (120, 122, 122), rug=.42, met=.8, var=.16, mugre=1., polvo=.35, gasto=.3, cgasto=(170, 168, 160)); mat('fuelle', (30, 29, 29), rug=.8, mugre=.4, polvo=.4); mat('lenca', img=D+'/ref/lenca.webp', rug=.92, polvo=.1, relieve=.6); mat('correa', (104, 62, 34), rug=.6, relieve=.3, mugre=.5); mat('cobre', (182, 106, 58), rug=.32, met=.9, mugre=.7, polvo=.1); mat('rin_m', (196, 150, 70), rug=.34, met=.85, var=.1, mugre=.8, polvo=.4)
ZF, ZR, RD = -.74, .64, .37; F0, T0 = V(0, RD, ZF), V(0, RD, ZR); M.nodo('rueda_d', F0, C); M.nodo('rueda_t', T0, C)
rueda(M, 'rueda_d', F0, RD, .155, 'rin_m', .68, 18, 24, 0, 9); rueda(M, 'rueda_t', T0, RD, .185, 'rin_m', .64, 17, 24, 0, 9); M.corr = {'rueda_d': V(5, 0, 0), 'rueda_t': V(8, 0, 0)}
for c in (F0, T0):                                                      # disco y mazas
    M.add(C, torno([(.075, -.006), (.128, -.006), (.128, .006), (.075, .006)], c+V(-.088, 0, 0), (1, 0, 0), 20), 'acero', cierra=False); M.add(C, tubo([c+V(-.13, 0, 0), c+V(.13, 0, 0)], .017, 8), 'acero')
# horquilla con fuelles
ej = V(0, 1.06, -.42); d = nrm(ej-F0)
for s in (-1, 1):
    x = V(s*.115, 0, 0); M.add(C, tubo([F0+x, F0+x+d*.30], .027, 9), 'motor'); M.add(C, tubo([F0+x+d*.28, ej+x+d*.02], .020, 9), 'cromo')
    for i in range(7): M.add(C, torno([(.024, -.014), (.038, 0), (.024, .014)], F0+x+d*(.32+i*.027), d, 10), 'fuelle', cierra=False, peso=.6)
for q in (.10, .02): p = ej-d*q; M.add(C, caja(p, (.29, .032, .075), rx(.45), .012), 'negro')
M.add(C, tubo([ej-d*.16, ej+d*.02], .035, 10), azul)
aleta(M, F0, RD+.035, .17, 50, 146, azul, esp=False, caida=.04, peso=1.2); M.add(C, tubo([F0+V(-.105, .12, .05), F0+V(-.09, .30, .24), F0+V(.09, .30, .24), F0+V(.105, .12, .05)], .010, 5), 'negro')
# faro con rejilla
fc = ej+V(0, -.09, -.15); faro(M, fc, .098, (0, -.05, -1), aro='negro', prof=.09)
for s in (-1, 1): M.add(C, tubo([fc+V(s*.09, 0, -.01), ej+V(s*.11, -.07, 0)], .010, 5), 'negro'); calavera(M, fc+V(s*.17, .0, .06), .028, (0, 0, -1), 'ambar'); M.add(C, tubo([fc+V(s*.17, 0, .08), ej+V(s*.10, -.09, .02)], .008, 5), 'negro')
for k in (-.045, 0, .045): M.add(C, tubo([fc+V(k*2, .098*np.cos(k*14), -.02), fc+V(k*2, 0, -.062), fc+V(k*2, -.098*np.cos(k*14), -.02)], .005, 4), 'negro', peso=.5)
# chasis doble cuna
B = V(0, 1.0, -.37)
for s in (-1, 1):
    x = V(s*.10, 0, 0); M.add(C, tubo([B-V(0, .12, 0)+x*.3, V(s*.12, .60, -.30), V(s*.13, .33, -.20), V(s*.13, .30, .12), V(s*.12, .44, .26), V(s*.12, .82, .30)], .018, 7, 18), 'negro', peso=.8); M.add(C, tubo([B+x*.3, V(s*.11, .84, .02), V(s*.12, .82, .30), V(s*.13, .86, .78)], .018, 7, 14), 'negro', peso=.8)
    M.add(C, tubo([V(s*.105, .40, .20), T0+V(s*.105, 0, 0)], .024, 7), azul); resorte(M, C, T0+V(s*.125, .02, -.02), V(s*.13, .80, .48), .040, 7, .009, 'crema')
    M.add(C, tubo([V(s*.10, .33, .10), V(s*.24, .33, .10)], .013, 6), 'acero'); M.add(C, torno([(.022, -.055), (.022, .055)], V(s*.235, .335, .10), (1, 0, 0), 9), 'hule', cierra=False)
    M.add(C, placa([(-.14, .0), (.10, -.02), (.13, .13), (-.05, .17), (-.13, .11)], .022, (s*.150, .60, .26), (0, 0, 1), (0, 1, 0), .008), azul, peso=1.4); M.add(C, torno([(0, .0), (.055, 0), (.06, .004), (0, .010)], (s*.162, .675, .265), (s, 0, 0), 18), 'crema', peso=1.3, cierra=False)
# tanque
def sec(z, w, h, y): return [V(w*np.sign(np.cos(a))*abs(np.cos(a))**.8, y+h*np.sin(a)*(1 if np.sin(a) > 0 else .55), z) for a in np.linspace(0, 2*pi, 20, endpoint=False)]
tq = [(-.385, .03, .03, .985), (-.37, .085, .075, .985), (-.30, .135, .115, .975), (-.20, .158, .135, .965), (-.08, .150, .125, .945), (.04, .118, .095, .915), (.11, .085, .060, .895), (.125, .03, .03, .89)]; M.add(C, anillos([sec(*q) for q in tq]), azul, peso=1.6, duro=70)
for s in (-1, 1): g = [[V(s*(float(np.interp(z, [a[0] for a in tq], [a[1] for a in tq]))*np.cos(a)**.8+.0035), float(np.interp(z, [a[0] for a in tq], [a[3] for a in tq]))+float(np.interp(z, [a[0] for a in tq], [a[2] for a in tq]))*np.sin(a), z) for a in (.10+.10*t, .32+.1*t, .52-.14*t)] for t, z in zip(np.linspace(0, 1, 9), np.linspace(-.33, .06, 9))]; M.add(C, rejilla(g), 'crema', cierra=False, hacia=(s, .5, 0), peso=1.4, duro=80); M.add(C, cojin((s*.142, .945, .0), (.03, .10, .16)), 'cuero_v', peso=.8)
M.add(C, torno([(.036, -.01), (.036, .012), (.028, .02), (0, .022)], (0, 1.092, -.20), (0, 1, 0), 14), 'cromo', cierra=False)
# motor: cárter, cilindro con aletas, escape alto
M.add(C, torno([(0, -.115), (.10, -.112), (.125, -.09), (.125, .09), (.10, .112), (0, .115)], (0, .43, .08), (1, 0, 0), 20), 'motor', peso=1.1); M.add(C, caja((0, .43, -.05), (.20, .20, .20), b=.03), 'motor')
for s in (-1, 1): M.add(C, torno([(.092, 0), (.092, .012), (.075, .024), (0, .030)], (s*.112, .43, .08), (s, 0, 0), 18), 'cromo', cierra=False); tornillos(M, C, [(s*.125, .43+.082*np.sin(a), .08+.082*np.cos(a)) for a in np.arange(0, 2*pi, pi/3)], (s, 0, 0), .009)
R_ = rx(-.22)
for i in range(9): M.add(C, caja(V(0, .555+i*.028, -.065-i*.006), (.215-.008*(i > 6), .013, .205), R_, .005), 'motor', peso=.6)
M.add(C, caja((0, .66, -.085), (.13, .26, .13), R_, .01), 'motor', peso=.4); M.add(C, caja((0, .82, -.115), (.16, .045, .15), R_, .012), 'motor')
M.add(C, tubo([(.05, .74, -.19), (.07, .72, -.30), (.17, .62, -.30), (.19, .56, -.12), (.19, .60, .10), (.195, .66, .26)], .024, 9, 20), 'cobre', peso=1.); M.add(C, tubo([(.195, .655, .24), (.20, .69, .34), (.205, .78, .66), (.206, .79, .70)], [.026, .050, .052, .036], 14, 8), 'cromo', peso=1.2); M.add(C, torno([(.030, 0), (0, -.03)], (.206, .792, .705), (0, .25, 1), 10), 'negro', cierra=False)
P = [[V(.205+.056*np.cos(a), .735+(z-.5)*.27+.056*np.sin(a), z) for a in np.linspace(-1.1, 1.25, 7)] for z in np.linspace(.36, .60, 6)]; M.add(C, concha(P[::-1], .005), 'negro', peso=.8)
# asiento, cola, parrilla y cobija
M.add(C, cojin((0, .925, .30), (.24, .105, .50), rx(.03), 8, 3.6), 'cuero_v', peso=1.5)
for z in np.linspace(.12, .48, 6): M.add(C, tubo([V(-.112, .945, z), V(-.06, .977, z), V(0, .981, z), V(.06, .977, z), V(.112, .945, z)], .0045, 4), 'correa', peso=.4)
aleta(M, T0, RD+.055, .20, 66, 168, azul, esp=False, caida=.05, peso=1.4); M.add(C, tubo([(-.115, .90, .52), (-.12, .925, .62), (-.12, .925, .86), (0, .925, .90), (.12, .925, .86), (.12, .925, .62), (.115, .90, .52)], .012, 6, 21), 'negro')
for z in (.64, .74, .84): M.add(C, tubo([(-.12, .925, z), (.12, .925, z)], .009, 5), 'negro', peso=.6)
bz = V(0, 1.010, .745); rl = 30; g = [[bz+V(x, (.076+.012*t/(2*pi)+.004*np.sin(x*25))*np.sin(t), (.076+.012*t/(2*pi))*np.cos(t)) for t in np.linspace(0, 2*pi, 19)] for x in np.linspace(-.24, .24, 9)]; v, f, _ = rejilla(g); M.add(C, (v, f), 'lenca', uv=np.array([(j/18*.9, i/8) for i in range(9) for j in range(19)]), cierra=False, duro=80, peso=1.8, hacia=None)
a_ = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); 
if np.einsum('ij,ij->', a_, (v[f].mean(1)-bz)*V(0, 1, 1)) < 0: M.p[-1]['f'] = f[:, ::-1]
for s in (-1, 1):
    M.add(C, torno([(0, .004), (.03, .006), (.034, 0), (.055, .006), (.060, 0), (.080, .004), (.082, -.02)], bz+V(s*.24, 0, 0), (s, 0, 0), 16), 'lenca', uv=None, cierra=False, peso=1.); M.add(C, tubo([bz+V(s*.13, .094*np.sin(a), .094*np.cos(a)) for a in np.linspace(0, 2*pi, 17)], [(.014, .006)]*17, 6), 'correa', peso=.9); M.add(C, caja(bz+V(s*.13, .03, .094), (.036, .036, .010), b=.003), 'cromo')
calavera(M, (0, .80, 1.0), .050); M.add(C, tubo([(0, .84, .86), (0, .80, .99)], .014, 6), 'negro')
for s in (-1, 1): calavera(M, (s*.13, .815, .955), .028, (0, 0, 1), 'ambar'); M.add(C, tubo([(0, .83, .93), (s*.13, .815, .95)], .008, 5), 'negro')
# manubrio ancho, espejo y tablero
hb = ej+d*.06; g_ = [V(s*.33, 1.215, -.30) for s in (-1, 1)]; M.add(C, tubo([g_[0]+V(-.07, 0, .02), g_[0]+V(.05, 0, -.01), hb+V(-.12, .06, .01), hb+V(-.05, .02, 0), hb+V(.05, .02, 0), hb+V(.12, .06, .01), g_[1]+V(-.05, 0, -.01), g_[1]+V(.07, 0, .02)], .013, 7, 22), 'cromo')
for s, p in zip((-1, 1), g_): M.add(C, tubo([p-V(s*.045, 0, -.004), p+V(s*.07, 0, .016)], .019, 8), 'hule', peso=.7); M.add(C, tubo([p+V(-s*.05, -.005, -.02), p+V(0, -.01, -.055), p+V(s*.075, -.01, -.045)], .006, 5), 'cromo', peso=.5); q = p+V(s*.05, .17, .02); M.add(C, tubo([p-V(s*.05, 0, 0), p+V(s*.0, .10, -.01), q], .006, 5), 'negro'); M.add(C, torno([(0, .022), (.030, .02), (.048, 0), (.046, -.008)], q, (0, 0, -1), 14), 'negro', cierra=False); mat('espejo', (214, 226, 232), rug=.05, met=1., var=.03, mugre=.3, polvo=.08); M.add(C, torno([(.044, .0), (0, .002)], q+V(0, 0, .008), (0, 0, 1), 14), 'espejo', cierra=False)
M.add(C, torno([(0, -.03), (.044, -.03), (.046, .01), (.036, .016), (0, .012)], hb+V(0, .05, -.04), (0, .8, .6), 14), 'cromo', cierra=False)
c_, z = ninio(M, 'kevin', (0, 1.0, .22), g_, ((-.20, .42, .07), (.20, .42, .07)), dict(camisa=dict(base=(36, 92, 188)), manga='larga', pantalon=dict(base=(52, 76, 116)), zapato=(48, 120, 104), guante=(38, 40, 46)), eje_m=((1, 0, -.12), (1, 0, .12)), incl=.42, cinto=False, polo_c=(1, .1, .3), polo_r=(.9, .8, -.5), cuello=.0)
for s in (-1, 1): pass
def dib(d):
    d.ellipse([72, 72, 312, 312], fill=(244, 238, 220)); d.ellipse([92, 92, 292, 292], fill=(24, 86, 176))                             # la brújula de Kevin
    for i in range(4): a = i*pi/2; c = 192; P = lambda r, t: (c+r*np.cos(t), c+r*np.sin(t)); d.polygon([P(98, a), P(26, a+pi/4), (c, c)], fill=(250, 190, 40)); d.polygon([P(98, a), P(26, a-pi/4), (c, c)], fill=(232, 120, 30))
    d.ellipse([178, 178, 206, 206], fill=(244, 238, 220))
casco_(M, 'cabeza', c_, 'kevin', (28, 92, 184), (244, 236, 214), dib, visera=2)
if __name__ == '__main__': saca('veh_kevin', M, {})
