"""Partes de los carros de carrera: cuatro ruedas con ejes y resortes, asiento, volante, faros, defensas y tubos."""
from chofer import *
def ruedas4(M, xd, zd, xt, zt, rd=.34, wd=.20, rt=.38, wt=.25, rin=('rin', 'rin'), radios=(5, 5), tacos=(15, 15), rr=.56, eje='hierro', res='rojo_res', yb=.52, brazos=True, peso=1.):
    """ruedas derechas modeladas, izquierdas en espejo; ejes, brazos y resortes en el cuerpo"""
    C = 'cuerpo'
    for n, x, z, r, w, i in (('rueda_dd', xd, zd, rd, wd, 0), ('rueda_td', xt, zt, rt, wt, 1)):
        c = V(x, r, z); M.nodo(n, c, C); M.nodo(n[:-1]+'i', c*V(-1, 1, 1), C); rueda(M, n, c, r, w, rin[i], rr, tacos[i], 20, 1, radios[i], peso=peso)
        M.add(C, tubo([(-x+w*.3, r, z), (x-w*.3, r, z)], .026, 8), eje, peso=.6)
        for s in (-1, 1):
            M.add(C, torno([(.062, -.03), (.062, .03)], (s*(x-w*.62), r, z), (1, 0, 0), 12), 'acero', cierra=False)
            if brazos: resorte(M, C, (s*(x-w*.95), r+.02, z), (s*(x-w*.95-.09), yb+.10, z+(.05 if i else -.02)), .042, 5, .010, res); M.add(C, tubo([(s*(x-w*.8), r-.02, z), (s*(x-w-.20), yb-.10, z+(-.34 if i else .30))], .018, 6), 'negro', peso=.6)
    M.add(C, torno([(0, -.09), (.05, -.085), (.095, -.04), (.105, 0), (.095, .04), (.05, .085), (0, .09)], (0, rt, zt), (0, 0, 1), 14), eje, peso=.9)
    M.corr = {**getattr(M, 'corr', {}), 'rueda_dd': V(5, 0, 0), 'rueda_td': V(8, 0, 0)}; return {'rueda_di': ('rueda_dd', True), 'rueda_ti': ('rueda_td', True)}
def volante(M, c, r=.145, incl=.95, mt='cuero_v', aro=.0145):
    """aro inclinado; devuelve dónde van las manos y la dirección del aro"""
    c = V(*c); n = V(0, np.sin(incl), np.cos(incl)); u = V(1, 0, 0); w = np.cross(n, u); P = lambda a, k=1.: c+r*k*(u*np.cos(a)+w*np.sin(a))
    M.add('cuerpo', tubo([P(a) for a in np.linspace(0, 2*pi, 25)], aro, 7), mt, peso=.9)
    for a in (pi/2, pi*7/6, -pi/6): M.add('cuerpo', tubo([c-n*.012, P(a, .5)-n*.008, P(a, .97)], [(.016, .006)]*3, 6), 'acero', peso=.7)
    M.add('cuerpo', torno([(.04, -.02), (.036, .008), (0, .014)], c-n*.012, n, 14), 'negro', cierra=False); M.add('cuerpo', tubo([c-n*.02, c-n*.38], .018, 7), 'hierro', peso=.5); s_ = 1 if w[1] > 0 else -1
    a = .35*s_; m = [P(pi-a), P(a)]; t = [nrm(P(pi-a+.05)-P(pi-a-.05)), nrm(P(a+.05)-P(a-.05))]; return m, t
def asiento(M, c, w=.42, h=.42, incl=.22, m='vinilo', costura=3):
    """butaca: base y respaldo en gajos"""
    c = V(*c); g = w/costura
    for i in range(costura): x = (i-(costura-1)/2)*g; M.add('cuerpo', cojin(c+V(x, -.045, -.03), (g*1.04, .10, .42)), m, peso=.8); M.add('cuerpo', cojin(c+V(x, h/2-.02, .215+np.sin(incl)*h*.42), (g*1.04, h, .09), rx(incl)), m, peso=1.)
def faro(M, c, r=.085, eje=(0, 0, -1), nodo='cuerpo', aro='cromo', luz='claro', prof=.07):
    M.add(nodo, torno([(0, -prof), (r*.55, -prof), (r*.95, -.01), (r*1.10, .012), (r*.98, .026), (r*.90, .012)], c, eje, 18), aro, cierra=False); M.add(nodo, torno([(0, .034), (r*.5, .028), (r*.92, .010)], c, eje, 18), luz, peso=1.3, cierra=False)
def calavera(M, c, r=.042, eje=(0, 0, 1), luz='rojo_luz'):
    M.add('cuerpo', torno([(r*1.25, -.02), (r*1.25, .010), (r*1.02, .014)], c, eje, 14), 'negro', cierra=False); M.add('cuerpo', torno([(0, .032), (r*.6, .028), (r*1.0, .010)], c, eje, 14), luz, peso=1.4, cierra=False)
def tabla(M, c, s, R=np.eye(3), m='tabla', peso=.8, i=None, nodo='cuerpo'):
    """tabla con veta a lo largo: usa una de las cuatro tablas de la foto"""
    s = V(*s); v, f = caja((0, 0, 0), s, b=min(s)*.14); ax = int(s.argmax()); ot = [k for k in range(3) if k != ax]; w = ot[int(np.argmax(s[ot]))]; o = [k for k in ot if k != w][0]; i = np.random.default_rng(int(abs(c[0]*991+c[1]*577+c[2]*313)*100)).integers(4) if i is None else i; q = v[:, w]/s[w]*.86+v[:, o]/max(s[w], 1e-6)*.2; M.add(nodo, (v@R.T+V(*c), f), m, uv=np.stack([v[:, ax]/s[ax]*min(1, s[ax]/s[w]/4.5)+.5, (i+np.clip(q+.5, .03, .97))/4], 1), peso=peso, duro=30)
def tina(M, m, secs, g=.022, panza=.03, **k):
    """carrocería abierta en U. secs: (z, medio ancho abajo, medio ancho arriba, y abajo, y arriba)"""
    G = []
    for z, wb, wt, yb, yt in secs:
        h = yt-yb; q = [(wt, yt), (wt+panza*.5, yt-h*.14), (wt*.55+wb*.45+panza, yb+h*.55), (wb+panza*.6, yb+h*.24), (wb-.02, yb+h*.07), (wb-.08, yb), (wb*.4, yb)]; G.append([V(-x, y, z) for x, y in q]+[V(0, yb, z)]+[V(x, y, z) for x, y in q[::-1]])
    M.add('cuerpo', concha(G, g), m, **{**dict(duro=50), **k}); return np.array(G)
def tapa(M, m, secs, g=.020, n=9, exp=2.2, nodo='cuerpo', **k):
    """capó o cubierta con lomo. secs: (z, medio ancho, y del borde, y del lomo)"""
    G = [[V(x*w, ye+(yc-ye)*(1-abs(x)**exp), z) for x in np.linspace(-1, 1, n)] for z, w, ye, yc in secs]; up = np.cross(np.array(G[1][0])-G[0][0], np.array(G[0][1])-G[0][0])[1]; G = G if up > 0 else G[::-1]; M.add(nodo, concha(G, g), m, **{**dict(duro=50), **k}); return G
def aleta(M, c, r, w, a0, a1, m, n=13, esp=True, nodo='cuerpo', caida=.05, alto=1., **k):
    """guardabarros: arco sobre la llanta. c: centro de la rueda derecha; ángulos desde adelante (0) hacia arriba y atrás"""
    c = V(*c); an = np.radians(np.linspace(a0, a1, n)); sec = [(r*.93, -w*.5), (r, -w*.44), (r+.012, -w*.2), (r+.014, w*.15), (r+.004, w*.42), (r-caida*.5, w*.5), (r-caida, w*.52)]; G = [[c+V(x, q*np.sin(t)*alto, -q*np.cos(t)) for q, x in sec] for t in an]; vf = concha(G, .014); (M.espejo if esp else M.add)(nodo, vf, m, **{**dict(duro=50), **k})
def maderas():
    from sheets import Hojas
    H = Hojas(A=os.environ.get('SRC', TMP+'/src')+'/matA.jpg', B=os.environ.get('SRC', TMP+'/src')+'/matB.jpg')
    def g(n, a): p = os.path.join(TMP, 'ob_'+n+'.png'); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(p); return p
    mat('tabla', img=g('t_pino', H('A', 1, 0)*V(.98, .86, .70)), rug=.72, relieve=.6, var=.14, mugre=.8, polvo=.3, gasto=.25, cgasto=(222, 186, 138)); mat('tabla_v', img=g('t_vieja', H('A', 0, 0)*V(1., .92, .82)), rug=.82, relieve=.7, var=.14, mugre=.8, polvo=.3); mat('tabla_t', img=g('t_turq', H('A', 3, 1)), rug=.65, relieve=.6, var=.08, mugre=.8, polvo=.3)
    mat('yute', img=g('t_yute', H('A', 2, 0)), rug=.95, relieve=.7, polvo=.2); mat('mimbre', img=g('t_mimbre', H('A', 3, 0)), rug=.7, relieve=.8, polvo=.15); mat('mecate', img=g('mec', H('B', 2, 1)), rug=.9, relieve=.8, polvo=.1); mat('hoja', img=g('t_hoja', H('A', 3, 3)*V(.95, 1.05, .8)), rug=.45, relieve=.5, polvo=.1); mat('guineo', img=g('casc', H('A', 1, 2, m=60)), rug=.5, relieve=.3, polvo=.1)
def comunes():
    basicos(); mat('rojo_res', (214, 40, 26), rug=.4, mugre=.5, polvo=.4); cuero('cuero_v', (92, 56, 34)); cuero('vinilo', (70, 37, 26), gasto=.1, var=.1); M = Modelo(); M.nodo('cuerpo'); M.nodo('piloto', (0, .8, 0), 'cuerpo'); M.nodo('cabeza', (0, 1.2, 0), 'piloto'); return M
def saca(nom, M, R, sube=0., pleno=None, lod=None, **k):
    """R: ruedas en espejo"""
    n = sum(len(p['f']) for p in M.p); w = {q: sum(len(p['f']) for p in M.p if p['n'] == q) for q in {p['n'] for p in M.p}}; copias = {q: 1+sum(1 for a in R.values() if a[0] == q) for q in w}
    def reparte(tot, fr):                                       # triángulos por nodo -> razón
        return {q: min(1., fr[q]*tot/copias[q]/w[q]) if q in fr else .3 for q in w}
    r4 = [q for q in w if q.startswith('rueda')]; f_ = {**{q: .30/len(r4) for q in r4}, 'piloto': .20, 'cabeza': .16, 'cuerpo': .34}
    publica(nom, M, W=2048, H=2048, ruedas=R, sube=sube, pleno=pleno or reparte(14800, f_), lod=lod or reparte(4900, {**f_, 'cuerpo': .40, 'cabeza': .15, 'piloto': .17, **{q: .28/len(r4) for q in r4}}), calidad=(76, 56, 66), muestras=int(os.environ.get('MUESTRAS', 14)), **k)
